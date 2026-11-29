"""Sensors: how many are in a zone, and which zone a person is in."""

from __future__ import annotations

from typing import Any

from homeassistant.components.sensor import SensorEntity, SensorStateClass
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import ShapeZonesConfigEntry
from .const import DOMAIN, PANEL_URL, STATE_OUTSIDE
from .entity import ZoneEntity, async_setup_zone_entities
from .store import Zone


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ShapeZonesConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the count sensors per zone and the zone sensor per person."""
    async_setup_zone_entities(
        hass, entry, async_add_entities, lambda zone: [ZoneCountSensor(entry, zone)]
    )
    async_add_entities(
        TrackerZoneSensor(hass, entry, entity_id)
        for entity_id in entry.runtime_data.settings.trackers
    )


class ZoneCountSensor(ZoneEntity, SensorEntity):
    """Number of followed people/devices inside the zone."""

    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(self, entry: ShapeZonesConfigEntry, zone: Zone) -> None:
        """Create the sensor."""
        super().__init__(entry, zone, "count")

    @property
    def native_value(self) -> int:
        """How many are inside."""
        return len(self._data.tracker.people_in(self._zone_id))


class TrackerZoneSensor(SensorEntity):
    """The zone a person or device is in, with a plain-language reason."""

    _attr_should_poll = False
    _attr_has_entity_name = True
    _attr_translation_key = "tracker_zone"
    _unrecorded_attributes = frozenset({"reason", "reason_code", "distance_m"})

    def __init__(self, hass: HomeAssistant, entry: ShapeZonesConfigEntry, entity_id: str) -> None:
        """Create the sensor for one followed entity."""
        self._data = entry.runtime_data
        self._source = entity_id
        state = hass.states.get(entity_id)
        friendly = state.name if state else entity_id.split(".", 1)[1].replace("_", " ").title()
        self._attr_unique_id = f"{entry.entry_id}_{entity_id}_zone"
        self._attr_translation_placeholders = {"name": friendly}
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name="Shape Zones",
            manufacturer="Shape Zones",
            model="Overview",
            entry_type=DeviceEntryType.SERVICE,
            configuration_url=f"homeassistant://{PANEL_URL}",
        )

    async def async_added_to_hass(self) -> None:
        """Update when membership changes."""
        self.async_on_remove(self._data.tracker.async_add_listener(self.async_write_ha_state))

    @property
    def native_value(self) -> str:
        """Name of the (smallest) zone, or ``outside``."""
        zone = self._data.tracker.current_zone(self._source)
        return zone.name if zone else STATE_OUTSIDE

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """All zones, the distance to the edge and why."""
        tracker = self._data.tracker
        state = tracker.states[self._source]
        zones = [z.name for z in tracker.store.zones if z.id in state.zones]
        return {
            "source": self._source,
            "zones": zones,
            "distance_m": state.distance,
            "reason_code": state.reason_code,
            "reason": tracker.reason(self._source),
        }
