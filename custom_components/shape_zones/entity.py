"""Shared helpers for the Shape Zones entities."""

from __future__ import annotations

from collections.abc import Callable

from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import device_registry as dr, entity_registry as er
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity import Entity
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import ShapeZonesConfigEntry
from .const import DOMAIN, PANEL_URL
from .store import Zone


def zone_device(zone: Zone) -> DeviceInfo:
    """One device per zone, so its entities are grouped like a normal device."""
    return DeviceInfo(
        identifiers={(DOMAIN, zone.id)},
        name=zone.name,
        manufacturer="Shape Zones",
        model="Zone",
        entry_type=DeviceEntryType.SERVICE,
        # Shows an "Open" link on the device page that opens the editor here.
        configuration_url=f"homeassistant://{PANEL_URL}?zone={zone.id}",
    )


class ZoneEntity(Entity):
    """Base for entities that belong to one zone."""

    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(self, entry: ShapeZonesConfigEntry, zone: Zone, key: str) -> None:
        """Bind the entity to its zone."""
        self._data = entry.runtime_data
        self._zone_id = zone.id
        self._attr_unique_id = f"{zone.id}_{key}"
        self._attr_translation_key = key
        self._attr_device_info = zone_device(zone)

    async def async_added_to_hass(self) -> None:
        """Update when membership changes."""
        self.async_on_remove(self._data.tracker.async_add_listener(self.async_write_ha_state))


@callback
def async_setup_zone_entities(
    hass: HomeAssistant,
    entry: ShapeZonesConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
    factory: Callable[[Zone], list[Entity]],
) -> None:
    """Add entities for every zone now, and for new zones later.

    Entities of deleted zones are removed from the entity registry, and the
    zone's device disappears once its last entity is gone.
    """
    store = entry.runtime_data.store
    known: dict[str, list[Entity]] = {}

    @callback
    def sync() -> None:
        current = {zone.id: zone for zone in store.zones}
        new = [zone for zone_id, zone in current.items() if zone_id not in known]
        for zone in new:
            known[zone.id] = factory(zone)
        if new:
            async_add_entities([entity for zone in new for entity in known[zone.id]])

        ent_reg = er.async_get(hass)
        dev_reg = dr.async_get(hass)
        for zone_id in [z for z in known if z not in current]:
            for entity in known.pop(zone_id):
                if entity.entity_id and ent_reg.async_get(entity.entity_id):
                    ent_reg.async_remove(entity.entity_id)
            if (device := dev_reg.async_get_device(identifiers={(DOMAIN, zone_id)})) and not (
                er.async_entries_for_device(ent_reg, device.id, include_disabled_entities=True)
            ):
                dev_reg.async_remove_device(device.id)

        # Renamed zones: keep the device name in step with the zone name.
        for zone in current.values():
            if (device := dev_reg.async_get_device(identifiers={(DOMAIN, zone.id)})) and (
                device.name != zone.name
            ):
                dev_reg.async_update_device(device.id, name=zone.name)

    sync()
    entry.async_on_unload(store.async_add_listener(sync))
