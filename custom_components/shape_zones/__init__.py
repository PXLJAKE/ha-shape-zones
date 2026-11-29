"""Shape Zones: zones of any shape for Home Assistant."""

from __future__ import annotations

from dataclasses import dataclass, replace

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.loader import async_get_integration

from . import panel, wake_zone, websocket_api
from .const import (
    CONF_MAX_ACCURACY,
    CONF_OVERLAY,
    CONF_OVERLAY_LAYERS,
    CONF_OVERLAY_URL,
    CONF_SIDEBAR,
    CONF_TRACKERS,
    CONF_WAKE_ZONE,
    DEFAULT_MAX_ACCURACY,
    DEFAULT_SIDEBAR,
    DEFAULT_WAKE_ZONE,
    DOMAIN,
    OVERLAY_NONE,
)
from .store import ZoneStore
from .tracker import ZoneTracker

PLATFORMS: list[Platform] = [Platform.BINARY_SENSOR, Platform.SENSOR]
_WS_REGISTERED = f"{DOMAIN}_ws_registered"


@dataclass(slots=True)
class ShapeZonesSettings:
    """Settings chosen in the setup assistant or the options."""

    trackers: list[str]
    max_accuracy: int
    show_in_sidebar: bool = DEFAULT_SIDEBAR
    wake_zone: bool = DEFAULT_WAKE_ZONE
    overlay: str = OVERLAY_NONE
    overlay_url: str = ""
    overlay_layers: str = ""


@dataclass(slots=True)
class ShapeZonesData:
    """Everything a running Shape Zones entry needs."""

    settings: ShapeZonesSettings
    store: ZoneStore
    tracker: ZoneTracker


type ShapeZonesConfigEntry = ConfigEntry[ShapeZonesData]


def settings_from_entry(entry: ConfigEntry) -> ShapeZonesSettings:
    """Read the settings, options win over the original setup data."""
    merged = {**entry.data, **entry.options}
    return ShapeZonesSettings(
        trackers=list(merged.get(CONF_TRACKERS, [])),
        max_accuracy=int(merged.get(CONF_MAX_ACCURACY, DEFAULT_MAX_ACCURACY)),
        show_in_sidebar=bool(merged.get(CONF_SIDEBAR, DEFAULT_SIDEBAR)),
        wake_zone=bool(merged.get(CONF_WAKE_ZONE, DEFAULT_WAKE_ZONE)),
        overlay=str(merged.get(CONF_OVERLAY, OVERLAY_NONE)),
        overlay_url=str(merged.get(CONF_OVERLAY_URL, "")),
        overlay_layers=str(merged.get(CONF_OVERLAY_LAYERS, "")),
    )


async def async_setup_entry(hass: HomeAssistant, entry: ShapeZonesConfigEntry) -> bool:
    """Set up Shape Zones from a config entry."""
    settings = settings_from_entry(entry)
    store = ZoneStore(hass)
    await store.async_load()
    hass.data[DOMAIN] = store

    tracker = ZoneTracker(hass, store, settings.trackers, settings.max_accuracy)
    entry.runtime_data = ShapeZonesData(settings, store, tracker)

    if not hass.data.get(_WS_REGISTERED):
        websocket_api.async_register(hass)
        hass.data[_WS_REGISTERED] = True

    integration = await async_get_integration(hass, DOMAIN)
    await panel.async_register_panel(hass, str(integration.version), settings.show_in_sidebar)
    entry.async_on_unload(lambda: panel.async_remove_panel(hass))

    tracker.async_start()
    entry.async_on_unload(tracker.async_stop)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(_async_update_listener))
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ShapeZonesConfigEntry) -> bool:
    """Unload a config entry."""
    unloaded = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if (store := hass.data.pop(DOMAIN, None)) is not None:
        await store.async_flush()
    return unloaded


async def async_remove_entry(hass: HomeAssistant, entry: ShapeZonesConfigEntry) -> None:
    """Deleting Shape Zones deletes its zones too.

    Otherwise the zones would come back the next time Shape Zones is added.
    The round wake-up zones Shape Zones created in Home Assistant go as well.
    """
    store = ZoneStore(hass)
    await store.async_load()
    for zone in store.zones:
        await wake_zone.async_delete(hass, zone)
    await store.async_remove()


async def _async_update_listener(hass: HomeAssistant, entry: ShapeZonesConfigEntry) -> None:
    """Apply changed options at once.

    A new parcel map (chosen in the editor) needs no reload; anything else
    reloads the entry.
    """
    new = settings_from_entry(entry)
    old = entry.runtime_data.settings
    same_apart_from_map = replace(
        old, overlay=new.overlay, overlay_url=new.overlay_url, overlay_layers=new.overlay_layers
    )
    if same_apart_from_map == new:
        entry.runtime_data.settings = new
        return
    await hass.config_entries.async_reload(entry.entry_id)
