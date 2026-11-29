"""Websocket commands used by the zone editor."""

from __future__ import annotations

from typing import Any

from homeassistant.components import websocket_api
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import config_validation as cv
from homeassistant.util import dt as dt_util
import voluptuous as vol

from . import wake_zone
from .const import (
    CONF_OVERLAY,
    CONF_OVERLAY_LAYERS,
    CONF_OVERLAY_URL,
    DOMAIN,
    MAX_TOLERANCE,
    OVERLAY_CUSTOM,
    OVERLAY_NONE,
)
from .geometry import ShapeError
from .importer import ZoneFileError, parse, to_geojson
from .overlays import LEGACY_KEYS, OVERLAYS, get_overlay
from .store import ZoneStore

POINT = vol.All(vol.ExactSequence([vol.Coerce(float), vol.Coerce(float)]), list)
RING = vol.All([POINT], vol.Length(min=3))
COLOR = vol.Match(r"^#[0-9a-fA-F]{6}$")

ZONE_FIELDS = {
    vol.Optional("name"): vol.All(cv.string, vol.Strip, vol.Length(min=1, max=50)),
    vol.Optional("outer"): RING,
    vol.Optional("holes"): [RING],
    vol.Optional("icon"): cv.icon,
    vol.Optional("color"): COLOR,
    vol.Optional("tolerance"): vol.All(vol.Coerce(float), vol.Range(min=0, max=MAX_TOLERANCE)),
    vol.Optional("request_position"): cv.boolean,
}


@callback
def async_register(hass: HomeAssistant) -> None:
    """Register the commands once per Home Assistant start."""
    websocket_api.async_register_command(hass, ws_list)
    websocket_api.async_register_command(hass, ws_create)
    websocket_api.async_register_command(hass, ws_update)
    websocket_api.async_register_command(hass, ws_delete)
    websocket_api.async_register_command(hass, ws_import_preview)
    websocket_api.async_register_command(hass, ws_export)
    websocket_api.async_register_command(hass, ws_settings)
    websocket_api.async_register_command(hass, ws_set_overlay)


def _store(hass: HomeAssistant) -> ZoneStore | None:
    return hass.data.get(DOMAIN)


def _wake_zones_enabled(hass: HomeAssistant) -> bool:
    entries = hass.config_entries.async_loaded_entries(DOMAIN)
    return bool(entries) and entries[0].runtime_data.settings.wake_zone


def _not_loaded(connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    connection.send_error(msg["id"], "not_loaded", "Shape Zones ist nicht eingerichtet.")


def _shape_error(
    connection: websocket_api.ActiveConnection, msg: dict[str, Any], err: ShapeError
) -> None:
    connection.send_error(msg["id"], f"invalid_shape_{err.reason}", str(err))


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/zones/list"})
@callback
def ws_list(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Return all zones."""
    if (store := _store(hass)) is None:
        _not_loaded(connection, msg)
        return
    connection.send_result(
        msg["id"],
        [
            {**zone.as_dict(), "wake_circles": wake_zone.current_circles(hass, zone)}
            for zone in store.zones
        ],
    )


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/zones/create",
        **{
            vol.Required(k.schema) if k.schema in ("name", "outer") else k: v
            for k, v in ZONE_FIELDS.items()
        },
    }
)
@websocket_api.async_response
async def ws_create(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Create a zone."""
    if (store := _store(hass)) is None:
        _not_loaded(connection, msg)
        return
    values = {k: v for k, v in msg.items() if k not in ("id", "type")}
    try:
        zone = store.async_create(**values)
    except ShapeError as err:
        _shape_error(connection, msg, err)
        return
    if _wake_zones_enabled(hass):
        await wake_zone.async_create(hass, store, zone)
        zone = store.get(zone.id) or zone
    connection.send_result(msg["id"], zone.as_dict())


@websocket_api.require_admin
@websocket_api.websocket_command(
    {vol.Required("type"): f"{DOMAIN}/zones/update", vol.Required("zone_id"): str, **ZONE_FIELDS}
)
@websocket_api.async_response
async def ws_update(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Change a zone."""
    if (store := _store(hass)) is None:
        _not_loaded(connection, msg)
        return
    values = {k: v for k, v in msg.items() if k not in ("id", "type", "zone_id")}
    try:
        zone = store.async_update(msg["zone_id"], **values)
    except KeyError:
        connection.send_error(msg["id"], "not_found", "Diese Zone gibt es nicht.")
        return
    except ShapeError as err:
        _shape_error(connection, msg, err)
        return
    await wake_zone.async_update(hass, store, zone)
    zone = store.get(zone.id) or zone
    connection.send_result(msg["id"], zone.as_dict())


@websocket_api.require_admin
@websocket_api.websocket_command(
    {vol.Required("type"): f"{DOMAIN}/zones/delete", vol.Required("zone_id"): str}
)
@websocket_api.async_response
async def ws_delete(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Delete a zone (and its round wake-up zone, if one was created)."""
    if (store := _store(hass)) is None:
        _not_loaded(connection, msg)
        return
    if (zone := store.get(msg["zone_id"])) is None:
        connection.send_error(msg["id"], "not_found", "Diese Zone gibt es nicht.")
        return
    store.async_delete(zone.id)
    await wake_zone.async_delete(hass, zone)
    connection.send_result(msg["id"])


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/zones/import_preview",
        vol.Required("content"): str,
        vol.Optional("filename", default=""): str,
    }
)
@websocket_api.async_response
async def ws_import_preview(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Read a GeoJSON/KML file and return the zones it contains (nothing is saved)."""
    try:
        # Parsing a large file is CPU work: keep it off the event loop.
        result = await hass.async_add_executor_job(parse, msg["content"], msg["filename"])
    except ZoneFileError as err:
        connection.send_error(msg["id"], "invalid_file", str(err))
        return
    connection.send_result(msg["id"], {"zones": result.zones, "skipped": result.skipped})


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/zones/export"})
@callback
def ws_export(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Return all zones as GeoJSON, e.g. as a backup."""
    if (store := _store(hass)) is None:
        _not_loaded(connection, msg)
        return
    connection.send_result(msg["id"], to_geojson(store.zones))


def overlay_config(overlay: str, url: str, layers: str) -> dict[str, Any] | None:
    """Describe the extra map layer for the frontend, or None when there is none."""
    if overlay == OVERLAY_NONE:
        return None
    if overlay == OVERLAY_CUSTOM:
        if not url:
            return None
        return {"url": url, "layers": layers, "attribution": "", "min_zoom": 0, "version": "1.3.0"}
    if (layer := get_overlay(overlay)) is None:
        return None
    return {
        "url": layer.url,
        "layers": layer.layers,
        "attribution": layer.attribution.format(year=dt_util.now().year),
        "min_zoom": layer.min_zoom,
        "version": layer.version,
        "styles": layer.styles,
    }


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/settings"})
@callback
def ws_settings(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Return what the map needs to know about the settings."""
    entries = hass.config_entries.async_loaded_entries(DOMAIN)
    if not entries:
        _not_loaded(connection, msg)
        return
    settings = entries[0].runtime_data.settings
    connection.send_result(
        msg["id"],
        {
            "overlay": overlay_config(
                settings.overlay, settings.overlay_url, settings.overlay_layers
            ),
            # For the choice in the editor: what is set and what can be chosen.
            "overlay_key": LEGACY_KEYS.get(settings.overlay, settings.overlay),
            "overlay_url": settings.overlay_url,
            "overlay_layers": settings.overlay_layers,
            "overlay_choices": [
                {"key": f"{country}/{region}", "country": country, "name": layer.name}
                for country, regions in sorted(OVERLAYS.items())
                for region, layer in sorted(regions.items(), key=lambda item: item[1].name)
            ],
        },
    )


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/settings/overlay",
        vol.Required("overlay"): cv.string,
        vol.Optional("url", default=""): vol.All(cv.string, vol.Strip),
        vol.Optional("layers", default=""): vol.All(cv.string, vol.Strip),
    }
)
@websocket_api.require_admin
@callback
def ws_set_overlay(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Choose the parcel map from the editor. Takes effect without a restart."""
    entries = hass.config_entries.async_loaded_entries(DOMAIN)
    if not entries:
        _not_loaded(connection, msg)
        return
    overlay, url, layers = msg["overlay"], "", ""
    if overlay == OVERLAY_CUSTOM:
        url, layers = msg["url"], msg["layers"]
        if not url.startswith(("https://", "http://")) or not layers:
            connection.send_error(
                msg["id"],
                "overlay_incomplete",
                "Es braucht eine Adresse, die mit https:// beginnt, und einen Layer-Namen.",
            )
            return
    elif overlay != OVERLAY_NONE and get_overlay(overlay) is None:
        connection.send_error(msg["id"], "unknown_overlay", f"Unbekannte Ebene: {overlay}")
        return
    entry = entries[0]
    hass.config_entries.async_update_entry(
        entry,
        options={
            **entry.options,
            CONF_OVERLAY: overlay,
            CONF_OVERLAY_URL: url,
            CONF_OVERLAY_LAYERS: layers,
        },
    )
    connection.send_result(msg["id"], {"overlay": overlay_config(overlay, url, layers)})
