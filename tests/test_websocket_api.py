"""Tests for the editor's websocket commands."""

from __future__ import annotations

from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.typing import WebSocketGenerator

from custom_components.shape_zones.const import CONF_TRACKERS, DOMAIN
from custom_components.shape_zones.websocket_api import overlay_config

SQUARE = [[48.7, 9.1], [48.7, 9.102], [48.701, 9.102], [48.701, 9.1]]


async def _setup(hass: HomeAssistant) -> MockConfigEntry:
    entry = MockConfigEntry(domain=DOMAIN, data={CONF_TRACKERS: ["person.jake"]})
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


async def test_crud(hass: HomeAssistant, hass_ws_client: WebSocketGenerator) -> None:
    """The editor can create, list, change and delete zones."""
    await _setup(hass)
    client = await hass_ws_client(hass)

    await client.send_json_auto_id(
        {"type": "shape_zones/zones/create", "name": " Grundstück ", "outer": SQUARE}
    )
    msg = await client.receive_json()
    assert msg["success"]
    zone = msg["result"]
    assert zone["name"] == "Grundstück"
    assert zone["tolerance"] == 10

    await client.send_json_auto_id({"type": "shape_zones/zones/list"})
    msg = await client.receive_json()
    assert [z["id"] for z in msg["result"]] == [zone["id"]]

    await client.send_json_auto_id(
        {"type": "shape_zones/zones/update", "zone_id": zone["id"], "color": "#ff9800"}
    )
    msg = await client.receive_json()
    assert msg["result"]["color"] == "#ff9800"

    await client.send_json_auto_id({"type": "shape_zones/zones/delete", "zone_id": zone["id"]})
    msg = await client.receive_json()
    assert msg["success"]

    for command in ("update", "delete"):
        await client.send_json_auto_id(
            {"type": f"shape_zones/zones/{command}", "zone_id": zone["id"]}
        )
        msg = await client.receive_json()
        assert msg["error"]["code"] == "not_found"


async def test_invalid_shape_message(
    hass: HomeAssistant, hass_ws_client: WebSocketGenerator
) -> None:
    """A crossed shape returns a readable error the editor can show."""
    await _setup(hass)
    client = await hass_ws_client(hass)
    crossed = [SQUARE[0], SQUARE[2], SQUARE[1], SQUARE[3]]
    await client.send_json_auto_id(
        {"type": "shape_zones/zones/create", "name": "X", "outer": crossed}
    )
    msg = await client.receive_json()
    assert msg["error"]["code"] == "invalid_shape_self_intersecting"
    assert "überkreuzen" in msg["error"]["message"]

    await client.send_json_auto_id(
        {"type": "shape_zones/zones/create", "name": "X", "outer": SQUARE}
    )
    zone_id = (await client.receive_json())["result"]["id"]
    await client.send_json_auto_id(
        {"type": "shape_zones/zones/update", "zone_id": zone_id, "outer": crossed}
    )
    msg = await client.receive_json()
    assert msg["error"]["code"] == "invalid_shape_self_intersecting"


async def test_schema_rejects_bad_input(
    hass: HomeAssistant, hass_ws_client: WebSocketGenerator
) -> None:
    """Bad colours, missing names or too few points never reach the store."""
    await _setup(hass)
    client = await hass_ws_client(hass)
    for payload in (
        {"name": "X", "outer": SQUARE, "color": "red"},
        {"outer": SQUARE},
        {"name": "X", "outer": SQUARE[:2]},
        {"name": "X", "outer": SQUARE, "tolerance": 500},
    ):
        await client.send_json_auto_id({"type": "shape_zones/zones/create", **payload})
        msg = await client.receive_json()
        assert msg["error"]["code"] == "invalid_format"


async def test_only_admins_can_change(
    hass: HomeAssistant, hass_ws_client: WebSocketGenerator, hass_read_only_access_token: str
) -> None:
    """Normal users may look at zones but not change them."""
    await _setup(hass)
    client = await hass_ws_client(hass, hass_read_only_access_token)
    await client.send_json_auto_id({"type": "shape_zones/zones/list"})
    assert (await client.receive_json())["success"]
    await client.send_json_auto_id(
        {"type": "shape_zones/zones/create", "name": "X", "outer": SQUARE}
    )
    assert (await client.receive_json())["error"]["code"] == "unauthorized"


async def test_not_loaded(hass: HomeAssistant, hass_ws_client: WebSocketGenerator) -> None:
    """After unloading, commands answer with a clear error instead of crashing."""
    entry = await _setup(hass)
    client = await hass_ws_client(hass)
    await client.send_json_auto_id(
        {"type": "shape_zones/zones/create", "name": "X", "outer": SQUARE}
    )
    zone_id = (await client.receive_json())["result"]["id"]
    assert await hass.config_entries.async_unload(entry.entry_id)

    for payload in (
        {"type": "shape_zones/zones/list"},
        {"type": "shape_zones/zones/create", "name": "X", "outer": SQUARE},
        {"type": "shape_zones/zones/update", "zone_id": zone_id},
        {"type": "shape_zones/zones/delete", "zone_id": zone_id},
        {"type": "shape_zones/settings"},
    ):
        await client.send_json_auto_id(payload)
        assert (await client.receive_json())["error"]["code"] == "not_loaded"

    # Setting up again must not register the commands twice.
    assert await hass.config_entries.async_setup(entry.entry_id)


async def test_zones_survive_reload(
    hass: HomeAssistant, hass_ws_client: WebSocketGenerator
) -> None:
    """Changing the options reloads the integration; a fresh zone must not be lost."""
    entry = await _setup(hass)
    client = await hass_ws_client(hass)
    await client.send_json_auto_id(
        {"type": "shape_zones/zones/create", "name": "Neu", "outer": SQUARE}
    )
    assert (await client.receive_json())["success"]

    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()

    await client.send_json_auto_id({"type": "shape_zones/zones/list"})
    assert [z["name"] for z in (await client.receive_json())["result"]] == ["Neu"]


async def test_import_preview_and_export(
    hass: HomeAssistant, hass_ws_client: WebSocketGenerator
) -> None:
    """The editor can preview a file and export all zones."""
    await _setup(hass)
    client = await hass_ws_client(hass)
    geojson = (
        '{"type":"Polygon","coordinates":[[[9.1,48.7],[9.102,48.7],[9.102,48.701],[9.1,48.7]]]}'
    )
    await client.send_json_auto_id({"type": "shape_zones/zones/import_preview", "content": geojson})
    msg = await client.receive_json()
    assert msg["success"]
    assert len(msg["result"]["zones"]) == 1
    assert hass.data[DOMAIN].zones == []  # preview only, nothing saved

    await client.send_json_auto_id(
        {"type": "shape_zones/zones/import_preview", "content": "kaputt"}
    )
    assert (await client.receive_json())["error"]["code"] == "invalid_file"

    await client.send_json_auto_id(
        {"type": "shape_zones/zones/create", "name": "Hof", "outer": SQUARE}
    )
    await client.receive_json()
    await client.send_json_auto_id({"type": "shape_zones/zones/export"})
    result = (await client.receive_json())["result"]
    assert result["features"][0]["properties"]["name"] == "Hof"


async def test_export_not_loaded(hass: HomeAssistant, hass_ws_client: WebSocketGenerator) -> None:
    """Export answers clearly when the integration is not loaded."""
    entry = await _setup(hass)
    client = await hass_ws_client(hass)
    assert await hass.config_entries.async_unload(entry.entry_id)
    await client.send_json_auto_id({"type": "shape_zones/zones/export"})
    assert (await client.receive_json())["error"]["code"] == "not_loaded"


async def test_settings_overlay(hass: HomeAssistant, hass_ws_client: WebSocketGenerator) -> None:
    """The map learns which extra layer to show, with the licence year filled in."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={CONF_TRACKERS: ["person.jake"]},
        options={CONF_TRACKERS: ["person.jake"], "overlay": "bw_alkis"},
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": "shape_zones/settings"})
    overlay = (await client.receive_json())["result"]["overlay"]
    assert overlay["layers"] == "nora:ALKIS_Basis_Vertrieb"
    assert overlay["url"].startswith("https://owsproxy.lgl-bw.de/")
    assert "{year}" not in overlay["attribution"]
    assert str(dt_util.now().year) in overlay["attribution"]


async def test_settings_without_overlay(
    hass: HomeAssistant, hass_ws_client: WebSocketGenerator
) -> None:
    """Without an extra layer the map gets nothing to show."""
    await _setup(hass)
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": "shape_zones/settings"})
    result = (await client.receive_json())["result"]
    assert result["overlay"] is None
    assert result["overlay_key"] == "none"
    assert {"key": "de/bw", "country": "de", "name": "Baden-Württemberg"} in result[
        "overlay_choices"
    ]


def test_overlay_config_variants() -> None:
    """Own layers need an address; unknown presets are ignored."""
    assert overlay_config("custom", "", "a") is None
    assert overlay_config("custom", "https://x/wms", "a,b") == {
        "url": "https://x/wms",
        "layers": "a,b",
        "attribution": "",
        "min_zoom": 0,
        "version": "1.3.0",
    }
    assert overlay_config("de/bw", "", "")["layers"] == "nora:ALKIS_Basis_Vertrieb"
    assert overlay_config("gone", "", "") is None


async def test_choose_overlay_in_editor(
    hass: HomeAssistant, hass_ws_client: WebSocketGenerator
) -> None:
    """The editor sets the parcel map; it applies without reloading the entry."""
    entry = await _setup(hass)
    tracker = entry.runtime_data.tracker
    client = await hass_ws_client(hass)

    await client.send_json_auto_id({"type": "shape_zones/settings/overlay", "overlay": "de/by"})
    result = (await client.receive_json())["result"]
    assert result["overlay"]["url"].startswith("https://geoservices.bayern.de/")
    await hass.async_block_till_done()
    assert entry.runtime_data.settings.overlay == "de/by"
    assert entry.runtime_data.tracker is tracker  # not reloaded

    await client.send_json_auto_id(
        {"type": "shape_zones/settings/overlay", "overlay": "custom", "url": "example.org"}
    )
    assert (await client.receive_json())["error"]["code"] == "overlay_incomplete"

    await client.send_json_auto_id({"type": "shape_zones/settings/overlay", "overlay": "xx/yy"})
    assert (await client.receive_json())["error"]["code"] == "unknown_overlay"

    await client.send_json_auto_id(
        {
            "type": "shape_zones/settings/overlay",
            "overlay": "custom",
            "url": " https://example.org/wms ",
            "layers": " parcels ",
        }
    )
    assert (await client.receive_json())["success"]
    await hass.async_block_till_done()
    settings = entry.runtime_data.settings
    assert (settings.overlay, settings.overlay_url, settings.overlay_layers) == (
        "custom",
        "https://example.org/wms",
        "parcels",
    )

    await client.send_json_auto_id({"type": "shape_zones/settings/overlay", "overlay": "none"})
    assert (await client.receive_json())["result"] == {"overlay": None}


async def test_choose_overlay_admin_only_and_not_loaded(
    hass: HomeAssistant, hass_ws_client: WebSocketGenerator, hass_read_only_access_token: str
) -> None:
    """Only admins choose the map, and only while Shape Zones runs."""
    entry = await _setup(hass)
    client = await hass_ws_client(hass, hass_read_only_access_token)
    await client.send_json_auto_id({"type": "shape_zones/settings/overlay", "overlay": "none"})
    assert (await client.receive_json())["error"]["code"] == "unauthorized"

    assert await hass.config_entries.async_unload(entry.entry_id)
    admin = await hass_ws_client(hass)
    await admin.send_json_auto_id({"type": "shape_zones/settings/overlay", "overlay": "none"})
    assert (await admin.receive_json())["error"]["code"] == "not_loaded"
