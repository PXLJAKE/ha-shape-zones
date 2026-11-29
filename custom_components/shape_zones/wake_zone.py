"""Optional round "wake-up zone" in Home Assistant for every new shape zone.

Phones can only watch circles. The Home Assistant app sends a fresh position
when the phone enters or leaves a normal (circular) Home Assistant zone. A
circle around each shape zone therefore makes sure the phone reports in when
it gets close, and Shape Zones then decides precisely using the real shape.

No circle is created when an existing zone (for example "Home") already
covers the whole area, because the phone already wakes up there, and an
extra smaller zone would change what the person's state shows.
"""

from __future__ import annotations

import logging
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.collection import ItemNotFound
from homeassistant.util.location import distance

from .store import Zone, ZoneStore

_LOGGER = logging.getLogger(__name__)

ZONE_DOMAIN = "zone"

# Extra room around the shape, so the phone reports a little before it
# reaches the edge (GPS jitter, the tolerance margin, walking speed).
EXTRA_RADIUS_M = 50
MIN_RADIUS_M = 100


def circle_for(zone: Zone) -> tuple[float, float, float]:
    """Centre and radius (metres) of a circle around the whole zone."""
    lats = [p[0] for p in zone.outer]
    lons = [p[1] for p in zone.outer]
    lat = (min(lats) + max(lats)) / 2
    lon = (min(lons) + max(lons)) / 2
    farthest = max(distance(lat, lon, p[0], p[1]) or 0 for p in zone.outer)
    radius = max(MIN_RADIUS_M, farthest + zone.tolerance + EXTRA_RADIUS_M)
    return round(lat, 6), round(lon, 6), float(round(radius))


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


def _fields(zone: Zone) -> dict[str, object]:
    lat, lon, radius = circle_for(zone)
    return {
        "name": f"{zone.name} (Shape Zones)",
        "latitude": lat,
        "longitude": lon,
        "radius": radius,
        "icon": zone.icon,
        "passive": False,
    }


def _collection(hass: HomeAssistant) -> Any:
    """The storage collection of Home Assistant's zones.

    Home Assistant keeps it under ``hass.data["zone"]``: directly up to
    2026.x, inside a ``ZoneData`` object (``.storage_collection``) in newer
    versions. The constant names changed too, so neither is imported.
    """
    data = hass.data.get(ZONE_DOMAIN)
    return getattr(data, "storage_collection", data)


async def async_create(hass: HomeAssistant, store: ZoneStore, zone: Zone) -> None:
    """Create the circle for a new zone unless an existing zone covers it."""
    fields = _fields(zone)
    if covering := _covered(hass, fields["latitude"], fields["longitude"], fields["radius"]):
        _LOGGER.debug("No wake-up zone for %s: %s already covers it", zone.name, covering)
        return
    item = await _collection(hass).async_create_item(fields)
    store.async_update(zone.id, wake_zone_id=item["id"])


async def async_update(hass: HomeAssistant, store: ZoneStore, zone: Zone) -> None:
    """Move and resize the circle after the shape changed."""
    if not zone.wake_zone_id:
        return
    try:
        await _collection(hass).async_update_item(zone.wake_zone_id, _fields(zone))
    except ItemNotFound:
        # Deleted by the user in Home Assistant: respect that, do not recreate.
        store.async_update(zone.id, wake_zone_id=None)


async def async_delete(hass: HomeAssistant, zone: Zone) -> None:
    """Remove the circle together with its shape zone."""
    if not zone.wake_zone_id:
        return
    if (collection := _collection(hass)) is None:
        return
    try:
        await collection.async_delete_item(zone.wake_zone_id)
    except ItemNotFound:
        _LOGGER.debug("Wake-up zone of %s was already removed", zone.name)
