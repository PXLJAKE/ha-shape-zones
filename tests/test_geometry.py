"""Tests for the geometry core."""

from __future__ import annotations

import math

import pytest

from custom_components.shape_zones.geometry import MAX_POINTS, Shape, ShapeError

# A 100 m x 100 m square near Stuttgart (1e-3 deg lat ~ 111 m).
LAT, LON = 48.7, 9.1
D_LAT = 100 / 111_195
D_LON = 100 / (111_195 * math.cos(math.radians(LAT + D_LAT / 2)))
SQUARE = [(LAT, LON), (LAT, LON + D_LON), (LAT + D_LAT, LON + D_LON), (LAT + D_LAT, LON)]
CENTER = (LAT + D_LAT / 2, LON + D_LON / 2)

# An L-shaped plot: the classic case a circle cannot cover.
L_SHAPE = [
    (LAT, LON),
    (LAT, LON + 2 * D_LON),
    (LAT + D_LAT / 2, LON + 2 * D_LON),
    (LAT + D_LAT / 2, LON + D_LON / 2),
    (LAT + 2 * D_LAT, LON + D_LON / 2),
    (LAT + 2 * D_LAT, LON),
]


def test_square_area_and_contains() -> None:
    """A square of 100 m has about 10 000 m² and contains its centre."""
    shape = Shape.from_points(SQUARE)
    assert shape.area_m2 == pytest.approx(10_000, rel=0.01)
    assert shape.contains(*CENTER)
    assert not shape.contains(LAT - D_LAT, LON)


def test_closed_ring_and_duplicates_are_accepted() -> None:
    """GeoJSON repeats the first point at the end; double clicks repeat points."""
    shape = Shape.from_points([SQUARE[0], SQUARE[0], *SQUARE[1:], SQUARE[0]])
    assert len(shape.outer) == 4


def test_l_shape_inner_corner_is_outside() -> None:
    """The cut-out corner of an L is outside, although a circle would include it."""
    shape = Shape.from_points(L_SHAPE)
    assert shape.contains(LAT + D_LAT / 4, LON + 1.5 * D_LON)
    assert shape.contains(LAT + 1.5 * D_LAT, LON + D_LON / 4)
    assert not shape.contains(LAT + 1.5 * D_LAT, LON + 1.5 * D_LON)


def test_distance_to_edge() -> None:
    """The centre is 50 m from the edge, a point 20 m outside is 20 m away."""
    shape = Shape.from_points(SQUARE)
    assert shape.distance_to_edge(*CENTER) == pytest.approx(50, rel=0.02)
    outside = (CENTER[0], LON + D_LON * 1.2)
    assert shape.signed_distance(*outside) == pytest.approx(20, rel=0.02)
    assert shape.signed_distance(*CENTER) < 0


def test_hole() -> None:
    """A hole (e.g. the neighbour's garden) is not part of the zone."""
    hole = [
        (LAT + D_LAT * 0.4, LON + D_LON * 0.4),
        (LAT + D_LAT * 0.4, LON + D_LON * 0.6),
        (LAT + D_LAT * 0.6, LON + D_LON * 0.6),
        (LAT + D_LAT * 0.6, LON + D_LON * 0.4),
    ]
    shape = Shape.from_points(SQUARE, [hole])
    assert not shape.contains(*CENTER)
    assert shape.contains(LAT + D_LAT * 0.1, LON + D_LON * 0.1)
    assert shape.area_m2 == pytest.approx(10_000 - 400, rel=0.02)
    assert shape.distance_to_edge(*CENTER) == pytest.approx(10, rel=0.05)


def test_decide_with_tolerance() -> None:
    """Leaving needs the tolerance margin, entering does not."""
    shape = Shape.from_points(SQUARE)
    near_outside = (CENTER[0], LON + D_LON * 1.05)  # 5 m outside
    far_outside = (CENTER[0], LON + D_LON * 1.2)  # 20 m outside
    assert shape.decide(*CENTER, was_inside=False, tolerance_m=10)
    assert shape.decide(*near_outside, was_inside=True, tolerance_m=10)
    assert not shape.decide(*near_outside, was_inside=False, tolerance_m=10)
    assert not shape.decide(*far_outside, was_inside=True, tolerance_m=10)


@pytest.mark.parametrize(
    ("points", "holes", "reason"),
    [
        (SQUARE[:2], [], "too_few_points"),
        ([(LAT, LON), (LAT,)], [], "invalid_point"),
        ([(91, 0), (0, 1), (1, 1)], [], "invalid_point"),
        ([(math.nan, 0), (0, 1), (1, 1)], [], "invalid_point"),
        ([SQUARE[0], SQUARE[2], SQUARE[1], SQUARE[3]], [], "self_intersecting"),
        ([(LAT, LON), (LAT, LON + D_LON), (LAT, LON + 2 * D_LON)], [], "no_area"),
        ([(0, 0), (0, 1), (1, 1)], [], "too_large"),
        ([(0, 179.9999), (0, -179.9999), (0.0001, -179.9999)], [], "crosses_dateline"),
        (
            SQUARE,
            [[(LAT - 0.01, LON), (LAT - 0.01, LON + 0.0001), (LAT - 0.0099, LON)]],
            "hole_outside",
        ),
    ],
)
def test_invalid_shapes(points, holes, reason) -> None:
    """Broken shapes are refused with a reason and a German message."""
    with pytest.raises(ShapeError) as err:
        Shape.from_points(points, holes)
    assert err.value.reason == reason
    assert str(err.value)


def test_too_many_points() -> None:
    """Huge imports are refused to protect small devices."""
    circle = [
        (
            LAT + 0.001 * math.sin(2 * math.pi * i / (MAX_POINTS + 1)),
            LON + 0.001 * math.cos(2 * math.pi * i / (MAX_POINTS + 1)),
        )
        for i in range(MAX_POINTS + 1)
    ]
    with pytest.raises(ShapeError) as err:
        Shape.from_points(circle)
    assert err.value.reason == "too_many_points"


def test_check_is_fast() -> None:
    """A 500-corner zone is checked well under a millisecond on average."""
    import time

    ring = [
        (
            LAT + 0.002 * math.sin(2 * math.pi * i / 500),
            LON + 0.003 * math.cos(2 * math.pi * i / 500),
        )
        for i in range(500)
    ]
    shape = Shape.from_points(ring)
    start = time.perf_counter()
    for _ in range(1_000):
        shape.contains(LAT, LON)
    assert (time.perf_counter() - start) / 1_000 < 0.001
