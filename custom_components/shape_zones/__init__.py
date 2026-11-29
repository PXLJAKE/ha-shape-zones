"""Shape Zones: zones of any shape for Home Assistant."""

from __future__ import annotations

from dataclasses import dataclass

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .const import CONF_MAX_ACCURACY, CONF_TRACKERS, DEFAULT_MAX_ACCURACY


@dataclass(slots=True)
class ShapeZonesSettings:
    """Settings chosen in the setup assistant or the options."""

    trackers: list[str]
    max_accuracy: int


type ShapeZonesConfigEntry = ConfigEntry[ShapeZonesSettings]


def settings_from_entry(entry: ConfigEntry) -> ShapeZonesSettings:
    """Read the settings, options win over the original setup data."""
    merged = {**entry.data, **entry.options}
    return ShapeZonesSettings(
        trackers=list(merged.get(CONF_TRACKERS, [])),
        max_accuracy=int(merged.get(CONF_MAX_ACCURACY, DEFAULT_MAX_ACCURACY)),
    )


async def async_setup_entry(hass: HomeAssistant, entry: ShapeZonesConfigEntry) -> bool:
    """Set up Shape Zones from a config entry."""
    entry.runtime_data = settings_from_entry(entry)
    entry.async_on_unload(entry.add_update_listener(_async_update_listener))
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ShapeZonesConfigEntry) -> bool:
    """Unload a config entry."""
    return True


async def _async_update_listener(hass: HomeAssistant, entry: ShapeZonesConfigEntry) -> None:
    """Reload when the options change, so new settings apply at once."""
    await hass.config_entries.async_reload(entry.entry_id)
