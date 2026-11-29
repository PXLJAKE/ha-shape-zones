"""Optional round "wake-up zones" in Home Assistant for every new shape zone.

Phones can only watch circles. The Home Assistant app sends a fresh position
when the phone enters or leaves a normal (circular) Home Assistant zone. A
few circles around each shape zone therefore make sure the phone reports in
when it gets close, and Shape Zones then decides precisely using the real
shape.

A long zone gets up to three smaller circles along its length instead of one
huge circle. Smaller circles hug the shape more closely, so the phone wakes
up nearer to the zone and notices leaving it sooner.

No circle is created where an existing zone (for example "Home") already
covers it, because the phone already wakes up there, and an extra smaller
zone would change what the person's state shows.

Home Assistant has no public Python API for creating zones. The circles are
therefore created through the zone integration's own storage collection,
which is an internal part of Home Assistant and has already changed between
releases. Every access is guarded: if the collection is missing or behaves
differently, the circles are skipped with a warning in the log, and saving
the shape zone itself always works.
"""

from __future__ import annotations

import logging
import math
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.collection import ItemNotFound
from homeassistant.util.location import distance

from .store import Zone, ZoneStore

_LOGGER = logging.getLogger(__name__)

ZONE_DOMAIN = "zone"

# Extra room around the shape, so the phone reports a little before it
# reaches the edge (GPS jitter, the tolerance margin, walking speed).
EXTRA_RADIUS_M = 30
# Phones notice small circles badly, so no circle is smaller than this.
MIN_RADIUS_M = 100
# At most this many circles per shape zone (iPhones watch only 20 zones).
MAX_CIRCLES = 3

_M_PER_DEG_LAT = 111_320.0

type Circle = tuple[float, float, float]


def _to_plane(points: list[list[float]]) -> tuple[list[tuple[float, float]], float, float]:
    """Flat x/y metres around the first point; good enough for a few km."""
    lat0, lon0 = points[0]
    k = math.cos(math.radians(lat0)) * _M_PER_DEG_LAT
    return [((lon - lon0) * k, (lat - lat0) * _M_PER_DEG_LAT) for lat, lon in points], lat0, lon0


def _from_plane(x: float, y: float, lat0: float, lon0: float) -> tuple[float, float]:
    k = math.cos(math.radians(lat0)) * _M_PER_DEG_LAT
    return lat0 + y / _M_PER_DEG_LAT, lon0 + x / k


def _circle_around(points: list[list[float]], tolerance: float) -> Circle:
    """Circle around the middle of the points' bounding box."""
    lats = [p[0] for p in points]
    lons = [p[1] for p in points]
    lat = (min(lats) + max(lats)) / 2
    lon = (min(lons) + max(lons)) / 2
    farthest = max(distance(lat, lon, p[0], p[1]) or 0 for p in points)
    radius = max(MIN_RADIUS_M, farthest + tolerance + EXTRA_RADIUS_M)
    return round(lat, 6), round(lon, 6), float(round(radius))


def circles_for(zone: Zone) -> list[Circle]:
    """One to three circles that together cover the whole zone.

    The shape is measured along its longest direction. If it is much longer
    than wide, it is cut into equal slices across that direction and every
    slice gets its own circle. Each circle encloses all points of the
    outline that fall into its slice, so the circles cover the whole shape.
    """
    single = _circle_around(zone.outer, zone.tolerance)
    if single[2] <= MIN_RADIUS_M:
        return [single]

    plane, lat0, lon0 = _to_plane(zone.outer)
    # Longest direction: between the two corners that are farthest apart.
    a, b = max(
        ((p, q) for i, p in enumerate(plane) for q in plane[i + 1 :]),
        key=lambda pq: math.dist(pq[0], pq[1]),
    )
    length = math.dist(a, b)
    ux, uy = (b[0] - a[0]) / length, (b[1] - a[1]) / length
    along = [(x - a[0]) * ux + (y - a[1]) * uy for x, y in plane]
    across = [-(x - a[0]) * uy + (y - a[1]) * ux for x, y in plane]
    width = max(max(across) - min(across), 1.0)
    count = max(1, min(MAX_CIRCLES, round(length / width)))
    if count == 1:
        return [single]

    start, end = min(along), max(along)
    step = (end - start) / count
    edges = list(zip(range(len(plane)), [*range(1, len(plane)), 0], strict=True))
    circles: list[Circle] = []
    for n in range(count):
        low, high = start + n * step, start + (n + 1) * step
        points: list[list[float]] = []
        for i, j in edges:
            ti, tj = along[i], along[j]
            # Clip the edge i->j to the slice low..high.
            # An edge exactly across the direction gets a tiny slope.
            span = (tj - ti) or 1e-9
            lo, hi = sorted(((low - ti) / span, (high - ti) / span))
            t0, t1 = max(0.0, lo), min(1.0, hi)
            if t0 > t1:
                continue
            for t in (t0, t1):
                x = plane[i][0] + (plane[j][0] - plane[i][0]) * t
                y = plane[i][1] + (plane[j][1] - plane[i][1]) * t
                points.append(list(_from_plane(x, y, lat0, lon0)))
        circles.append(_circle_around(points, zone.tolerance))
    return circles


def circle_for(zone: Zone) -> Circle:
    """A single circle around the whole zone."""
    return _circle_around(zone.outer, zone.tolerance)


def _covered(hass: HomeAssistant, lat: float, lon: float, radius: float) -> str | None:
    """Return the entity id of an active zone that already contains the circle."""
    for state in hass.states.async_all("zone"):
        attrs = state.attributes
        if attrs.get("passive") or "latitude" not in attrs or "radius" not in attrs:
            continue
        gap = distance(lat, lon, attrs["latitude"], attrs["longitude"]) or 0
        if gap + radius <= attrs["radius"]:
            return state.entity_id
    return None


def _fields(zone: Zone, circle: Circle, number: int, total: int) -> dict[str, object]:
    lat, lon, radius = circle
    label = zone.name if total == 1 else f"{zone.name} {number}/{total}"
    return {
        "name": f"{label} (Shape Zones)",
        "latitude": lat,
        "longitude": lon,
        "radius": radius,
        "icon": zone.icon,
        "passive": False,
    }


_COLLECTION_METHODS = ("async_create_item", "async_update_item", "async_delete_item")


def _collection(hass: HomeAssistant) -> Any:
    """The storage collection of Home Assistant's zones, or None.

    Home Assistant keeps it under ``hass.data["zone"]``: directly up to
    2026.x, inside a ``ZoneData`` object (``.storage_collection``) in newer
    versions. The constant names changed too, so neither is imported. This
    is not a public API: if it is missing or looks different, None is
    returned and the circles are skipped.
    """
    data = hass.data.get(ZONE_DOMAIN)
    collection = getattr(data, "storage_collection", data)
    if collection is None or not all(
        callable(getattr(collection, name, None)) for name in _COLLECTION_METHODS
    ):
        return None
    return collection


def _skip(zone: Zone, what: str, err: Exception | None = None) -> None:
    """Log why the circles of a zone were left alone."""
    reason = f"{type(err).__name__}: {err}" if err else "zone storage not found"
    _LOGGER.warning(
        "Could not %s the round wake-up zones of %s (%s). The shape zone itself is saved. "
        "The wake-up zones use an internal part of Home Assistant that may have changed "
        "in this version; please report it at "
        "https://github.com/PXLJAKE/ha-shape-zones/issues",
        what,
        zone.name,
        reason,
    )


def _wanted(hass: HomeAssistant, zone: Zone, own: set[str]) -> list[dict[str, object]]:
    """Fields of the circles that are needed (not covered by another zone)."""
    circles = circles_for(zone)
    wanted = []
    for number, circle in enumerate(circles, start=1):
        covering = _covered(hass, *circle)
        if covering and covering not in own:
            _LOGGER.debug("No wake-up circle for %s: %s covers it", zone.name, covering)
            continue
        wanted.append(_fields(zone, circle, number, len(circles)))
    return wanted


def _own_entities(hass: HomeAssistant, zone: Zone) -> set[str]:
    """Entity ids of the circles this zone already has (they never count as cover)."""
    registry = er.async_get(hass)
    return {
        entity_id
        for item_id in zone.wake_zone_ids
        if (entity_id := registry.async_get_entity_id(ZONE_DOMAIN, ZONE_DOMAIN, item_id))
    }


async def async_create(hass: HomeAssistant, store: ZoneStore, zone: Zone) -> None:
    """Create the circles for a new zone, leaving out covered ones."""
    if (collection := _collection(hass)) is None:
        _skip(zone, "create")
        return
    ids: list[str] = []
    try:
        for fields in _wanted(hass, zone, set()):
            ids.append((await collection.async_create_item(fields))["id"])
    except Exception as err:  # internal API: never break the save
        _skip(zone, "create", err)
    if ids:
        store.async_update(zone.id, wake_zone_ids=ids)


async def async_update(hass: HomeAssistant, store: ZoneStore, zone: Zone) -> None:
    """Move, resize, add or remove circles after the shape changed."""
    if not zone.wake_zone_ids:
        return
    if (collection := _collection(hass)) is None:
        _skip(zone, "update")
        return
    wanted = _wanted(hass, zone, _own_entities(hass, zone))
    ids = list(zone.wake_zone_ids)
    try:
        for item_id, fields in zip(ids, wanted, strict=False):
            await collection.async_update_item(item_id, fields)
    except ItemNotFound:
        # The user deleted a circle in Home Assistant: respect that and
        # stop managing circles for this zone.
        await async_delete(hass, zone)
        store.async_update(zone.id, wake_zone_ids=[])
        return
    except Exception as err:  # internal API: never break the save
        _skip(zone, "update", err)
        return
    try:
        for item_id in ids[len(wanted) :]:
            await _delete_item(collection, item_id, zone)
        ids = ids[: len(wanted)]
        for fields in wanted[len(ids) :]:
            ids.append((await collection.async_create_item(fields))["id"])
    except Exception as err:  # internal API: never break the save
        _skip(zone, "update", err)
    if ids != zone.wake_zone_ids:
        store.async_update(zone.id, wake_zone_ids=ids)


async def _delete_item(collection: Any, item_id: str, zone: Zone) -> None:
    try:
        await collection.async_delete_item(item_id)
    except ItemNotFound:
        _LOGGER.debug("A wake-up circle of %s was already removed", zone.name)


async def async_delete(hass: HomeAssistant, zone: Zone) -> None:
    """Remove the circles together with their shape zone."""
    if not zone.wake_zone_ids:
        return
    if (collection := _collection(hass)) is None:
        _skip(zone, "delete")
        return
    try:
        for item_id in zone.wake_zone_ids:
            await _delete_item(collection, item_id, zone)
    except Exception as err:  # internal API: never break the delete
        _skip(zone, "delete", err)


def current_circles(hass: HomeAssistant, zone: Zone) -> list[list[float]]:
    """Latitude, longitude and radius of the circles that exist right now."""
    circles = []
    for entity_id in sorted(_own_entities(hass, zone)):
        if (state := hass.states.get(entity_id)) is None:
            continue
        attrs = state.attributes
        circles.append([attrs["latitude"], attrs["longitude"], attrs["radius"]])
    return circles


def near(zone: Zone, lat: float, lon: float) -> bool:
    """Whether a position lies inside one of the zone's wake-up circles."""
    return any(
        (distance(lat, lon, c_lat, c_lon) or 0) <= radius
        for c_lat, c_lon, radius in circles_for(zone)
    )
