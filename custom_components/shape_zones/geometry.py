"""Small, dependency-free geometry for Shape Zones.

Everything works on a local flat map around the zone (metres east/north of
its centre). For zones up to a few kilometres this is accurate to well below
the precision of any GPS, and it is much lighter than pulling in Shapely.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field
import math

EARTH_RADIUS_M = 6_371_008.8
MAX_POINTS = 2_000
MAX_SPAN_M = 50_000

type LatLon = tuple[float, float]
type XY = tuple[float, float]


class ShapeError(ValueError):
    """Raised when a shape cannot be used. The message is meant for humans."""

    def __init__(self, reason: str, message: str) -> None:
        """Store a machine-readable reason next to the human message."""
        super().__init__(message)
        self.reason = reason


def _clean_ring(points: Sequence[Sequence[float]]) -> list[LatLon]:
    """Validate a ring of (lat, lon) points and drop a repeated last point."""
    ring: list[LatLon] = []
    for point in points:
        if len(point) < 2:
            raise ShapeError("invalid_point", "Ein Punkt hat keine zwei Koordinaten.")
        lat, lon = float(point[0]), float(point[1])
        if not (math.isfinite(lat) and math.isfinite(lon)):
            raise ShapeError("invalid_point", "Ein Punkt hat keine gültige Zahl.")
        if not (-90 <= lat <= 90 and -180 <= lon <= 180):
            raise ShapeError("invalid_point", "Ein Punkt liegt außerhalb der Erde.")
        if not ring or ring[-1] != (lat, lon):
            ring.append((lat, lon))
    if len(ring) > 1 and ring[0] == ring[-1]:
        ring.pop()
    if len(ring) < 3:
        raise ShapeError("too_few_points", "Eine Fläche braucht mindestens drei Ecken.")
    return ring


def _segments_cross(a: XY, b: XY, c: XY, d: XY) -> bool:
    """Return True if segment a-b properly crosses segment c-d."""

    def orient(p: XY, q: XY, r: XY) -> float:
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])

    d1, d2 = orient(c, d, a), orient(c, d, b)
    d3, d4 = orient(a, b, c), orient(a, b, d)
    return ((d1 > 0) != (d2 > 0)) and ((d3 > 0) != (d4 > 0)) and 0 not in (d1, d2, d3, d4)


def _self_intersects(ring: Sequence[XY]) -> bool:
    """Check whether any two non-neighbouring edges of a ring cross."""
    n = len(ring)
    for i in range(n):
        a, b = ring[i], ring[(i + 1) % n]
        for j in range(i + 2, n):
            if i == 0 and j == n - 1:
                continue  # these two edges share the first point
            if _segments_cross(a, b, ring[j], ring[(j + 1) % n]):
                return True
    return False


def _ring_area(ring: Sequence[XY]) -> float:
    """Area of a ring in square metres (shoelace formula)."""
    total = 0.0
    n = len(ring)
    for i in range(n):
        x1, y1 = ring[i]
        x2, y2 = ring[(i + 1) % n]
        total += x1 * y2 - x2 * y1
    return abs(total) / 2


def _inside_ring(x: float, y: float, ring: Sequence[XY]) -> bool:
    """Ray casting: count how often a line to the right crosses the ring."""
    inside = False
    n = len(ring)
    j = n - 1
    for i in range(n):
        xi, yi = ring[i]
        xj, yj = ring[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            inside = not inside
        j = i
    return inside


def _distance_to_ring(x: float, y: float, ring: Sequence[XY]) -> float:
    """Shortest distance from a point to the edges of a ring, in metres."""
    best = math.inf
    n = len(ring)
    for i in range(n):
        ax, ay = ring[i]
        bx, by = ring[(i + 1) % n]
        dx, dy = bx - ax, by - ay
        length_sq = dx * dx + dy * dy
        t = (
            0.0
            if length_sq == 0
            else max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / length_sq))
        )
        best = min(best, math.hypot(x - (ax + t * dx), y - (ay + t * dy)))
    return best


@dataclass(frozen=True, slots=True)
class Shape:
    """A polygon with optional holes, ready for fast checks."""

    outer: tuple[LatLon, ...]
    holes: tuple[tuple[LatLon, ...], ...] = ()
    _origin: LatLon = field(init=False, repr=False, compare=False)
    _scale_x: float = field(init=False, repr=False, compare=False)
    _outer_xy: tuple[XY, ...] = field(init=False, repr=False, compare=False)
    _holes_xy: tuple[tuple[XY, ...], ...] = field(init=False, repr=False, compare=False)
    _bbox: tuple[float, float, float, float] = field(init=False, repr=False, compare=False)

    @classmethod
    def from_points(
        cls,
        outer: Sequence[Sequence[float]],
        holes: Sequence[Sequence[Sequence[float]]] = (),
    ) -> Shape:
        """Build and validate a shape from (lat, lon) points."""
        outer_ring = _clean_ring(outer)
        hole_rings = [_clean_ring(hole) for hole in holes]
        if len(outer_ring) + sum(len(h) for h in hole_rings) > MAX_POINTS:
            raise ShapeError(
                "too_many_points", f"Eine Zone darf höchstens {MAX_POINTS} Ecken haben."
            )
        return cls(tuple(outer_ring), tuple(tuple(h) for h in hole_rings))

    def __post_init__(self) -> None:
        """Project to metres once, so every later check is cheap."""
        lat0 = sum(p[0] for p in self.outer) / len(self.outer)
        lon0 = sum(p[1] for p in self.outer) / len(self.outer)
        if max(p[1] for p in self.outer) - min(p[1] for p in self.outer) > 180:
            raise ShapeError(
                "crosses_dateline", "Zonen über die Datumsgrenze werden nicht unterstützt."
            )
        scale_x = math.cos(math.radians(lat0))
        object.__setattr__(self, "_origin", (lat0, lon0))
        object.__setattr__(self, "_scale_x", scale_x)
        outer_xy = tuple(self._project(lat, lon) for lat, lon in self.outer)
        holes_xy = tuple(tuple(self._project(lat, lon) for lat, lon in h) for h in self.holes)
        xs = [p[0] for p in outer_xy]
        ys = [p[1] for p in outer_xy]
        if max(xs) - min(xs) > MAX_SPAN_M or max(ys) - min(ys) > MAX_SPAN_M:
            raise ShapeError("too_large", "Eine Zone darf höchstens 50 km groß sein.")
        for ring in (outer_xy, *holes_xy):
            if _self_intersects(ring):
                raise ShapeError("self_intersecting", "Die Ränder der Zone überkreuzen sich.")
            if _ring_area(ring) < 1:
                raise ShapeError("no_area", "Die Zone hat keine Fläche.")
        for hole in holes_xy:
            if not all(_inside_ring(x, y, outer_xy) for x, y in hole):
                raise ShapeError("hole_outside", "Ein Loch liegt nicht innerhalb der Zone.")
        object.__setattr__(self, "_outer_xy", outer_xy)
        object.__setattr__(self, "_holes_xy", holes_xy)
        object.__setattr__(self, "_bbox", (min(xs), min(ys), max(xs), max(ys)))

    def _project(self, lat: float, lon: float) -> XY:
        """Convert (lat, lon) to metres east/north of the zone centre."""
        lat0, lon0 = self._origin
        x = math.radians(lon - lon0) * EARTH_RADIUS_M * self._scale_x
        y = math.radians(lat - lat0) * EARTH_RADIUS_M
        return (x, y)

    @property
    def area_m2(self) -> float:
        """Size of the zone in square metres (holes subtracted)."""
        return _ring_area(self._outer_xy) - sum(_ring_area(h) for h in self._holes_xy)

    def contains(self, lat: float, lon: float) -> bool:
        """Return True if the point lies inside the zone (and not in a hole)."""
        x, y = self._project(lat, lon)
        min_x, min_y, max_x, max_y = self._bbox
        if not (min_x <= x <= max_x and min_y <= y <= max_y):
            return False
        if not _inside_ring(x, y, self._outer_xy):
            return False
        return not any(_inside_ring(x, y, hole) for hole in self._holes_xy)

    def distance_to_edge(self, lat: float, lon: float) -> float:
        """Shortest distance from the point to any edge of the zone, in metres."""
        x, y = self._project(lat, lon)
        return min(_distance_to_ring(x, y, ring) for ring in (self._outer_xy, *self._holes_xy))

    def signed_distance(self, lat: float, lon: float) -> float:
        """Distance to the edge: negative inside the zone, positive outside."""
        distance = self.distance_to_edge(lat, lon)
        return -distance if self.contains(lat, lon) else distance

    def decide(self, lat: float, lon: float, was_inside: bool, tolerance_m: float) -> bool:
        """Decide inside/outside with a tolerance margin against flickering.

        Entering counts as soon as the point is inside. Leaving only counts
        once the point is more than ``tolerance_m`` outside the edge.
        """
        signed = self.signed_distance(lat, lon)
        if signed <= 0:
            return True
        return was_inside and signed <= tolerance_m
