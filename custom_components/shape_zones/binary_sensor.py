"""Binary sensors: is somebody in the zone?"""

from __future__ import annotations

from typing import Any

from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import ShapeZonesConfigEntry
from .entity import ZoneEntity, async_setup_zone_entities
from .store import Zone


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ShapeZonesConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up one occupancy sensor per zone."""
    async_setup_zone_entities(
        hass, entry, async_add_entities, lambda zone: [ZoneOccupiedSensor(entry, zone)]
    )


class ZoneOccupiedSensor(ZoneEntity, BinarySensorEntity):
    """On while at least one followed person or device is inside."""

    _attr_device_class = BinarySensorDeviceClass.OCCUPANCY

    def __init__(self, entry: ShapeZonesConfigEntry, zone: Zone) -> None:
        """Create the sensor."""
        super().__init__(entry, zone, "occupied")

    @property
    def is_on(self) -> bool:
        """Return True if somebody is inside."""
        return bool(self._data.tracker.people_in(self._zone_id))

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Who is inside."""
        return {
            "entity_ids": self._data.tracker.people_in(self._zone_id),
            # Lets the dashboard card find the sensor that belongs to a zone.
            "zone_id": self._zone_id,
        }
