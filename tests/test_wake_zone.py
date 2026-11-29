"""Tests for the optional round wake-up zones."""

from __future__ import annotations

from homeassistant.core import HomeAssistant
from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.typing import WebSocketGenerator

from custom_components.shape_zones import wake_zone
from custom_components.shape_zones.const import CONF_TRACKERS, DOMAIN
from custom_components.shape_zones.store import Zone
from custom_components.shape_zones.wake_zone import circle_for

SQUARE = [[48.7, 9.1], [48.7, 9.102], [48.701, 9.102], [48.701, 9.1]]
BIG = [[48.7, 9.1], [48.7, 9.12], [48.71, 9.12], [48.71, 9.1]]


async def _setup(hass: HomeAssistant, wake: bool = True) -> MockConfigEntry:
    entry = MockConfigEntry(domain=DOMAIN, data={CONF_TRACKERS: ["person.jake"], "wake_zone": wake})
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


def _wake_states(hass: HomeAssistant) -> list:
    return [s for s in hass.states.async_all("zone") if "(Shape Zones)" in s.name]


async def test_wake_zone_follows_the_zone(
    hass: HomeAssistant, hass_ws_client: WebSocketGenerator
) -> None:
    """A new zone gets a circle that moves with it and goes away with it."""
    await _setup(hass)
    client = await hass_ws_client(hass)
    await client.send_json_auto_id(
        {"type": "shape_zones/zones/create", "name": "Garten", "outer": SQUARE}
    )
    zone = (await client.receive_json())["result"]
    assert zone["wake_zone_id"]
    await hass.async_block_till_done()
    (state,) = _wake_states(hass)
    assert state.name == "Garten (Shape Zones)"
    small = state.attributes["radius"]

    await client.send_json_auto_id(
        {"type": "shape_zones/zones/update", "zone_id": zone["id"], "outer": BIG}
    )
    assert (await client.receive_json())["success"]
    await hass.async_block_till_done()
    (state,) = _wake_states(hass)
    assert state.attributes["radius"] > small

    await client.send_json_auto_id({"type": "shape_zones/zones/delete", "zone_id": zone["id"]})
    assert (await client.receive_json())["success"]
    await hass.async_block_till_done()
    assert _wake_states(hass) == []


async def test_no_wake_zone_when_switched_off(
    hass: HomeAssistant, hass_ws_client: WebSocketGenerator
) -> None:
    """By default nothing is created in Home Assistant's zones."""
    await _setup(hass, wake=False)
    client = await hass_ws_client(hass)
    await client.send_json_auto_id(
        {"type": "shape_zones/zones/create", "name": "Garten", "outer": SQUARE}
    )
    assert (await client.receive_json())["result"]["wake_zone_id"] is None
    await hass.async_block_till_done()
    assert _wake_states(hass) == []


async def test_existing_zone_covers_it(
    hass: HomeAssistant, hass_ws_client: WebSocketGenerator
) -> None:
    """Inside an existing larger zone (e.g. Home) no extra circle is made."""
    await _setup(hass)
    zones = wake_zone._collection(hass)
    # A passive zone does not wake the phone, so it does not count.
    await zones.async_create_item(
        {"name": "Passiv", "latitude": 48.7005, "longitude": 9.101, "radius": 5000, "passive": True}
    )
    await zones.async_create_item(
        {"name": "Dorf", "latitude": 48.7005, "longitude": 9.101, "radius": 2000}
    )
    await hass.async_block_till_done()
    client = await hass_ws_client(hass)
    await client.send_json_auto_id(
        {"type": "shape_zones/zones/create", "name": "Garten", "outer": SQUARE}
    )
    assert (await client.receive_json())["result"]["wake_zone_id"] is None


async def test_circle_deleted_by_user(
    hass: HomeAssistant, hass_ws_client: WebSocketGenerator
) -> None:
    """A circle the user removed is not brought back, and deleting still works."""
    await _setup(hass)
    client = await hass_ws_client(hass)
    await client.send_json_auto_id(
        {"type": "shape_zones/zones/create", "name": "Garten", "outer": SQUARE}
    )
    zone = (await client.receive_json())["result"]
    await wake_zone._collection(hass).async_delete_item(zone["wake_zone_id"])

    await client.send_json_auto_id(
        {"type": "shape_zones/zones/update", "zone_id": zone["id"], "outer": BIG}
    )
    assert (await client.receive_json())["result"]["wake_zone_id"] is None

    # Delete a zone whose stored circle is already gone.
    await client.send_json_auto_id(
        {"type": "shape_zones/zones/create", "name": "Wiese", "outer": SQUARE}
    )
    other = (await client.receive_json())["result"]
    await wake_zone._collection(hass).async_delete_item(other["wake_zone_id"])
    await client.send_json_auto_id({"type": "shape_zones/zones/delete", "zone_id": other["id"]})
    assert (await client.receive_json())["success"]


def test_circle_has_a_minimum_size() -> None:
    """Tiny zones still get a circle the phone can reliably notice."""
    tiny = [[48.7, 9.1], [48.7, 9.1001], [48.7001, 9.1001]]
    _lat, _lon, radius = circle_for(Zone(id="x", name="x", outer=tiny, tolerance=0))
    assert radius == 100
    _lat, _lon, radius = circle_for(Zone(id="y", name="y", outer=BIG))
    assert radius > 800


async def test_collection_newer_home_assistant(hass: HomeAssistant) -> None:
    """Newer Home Assistant keeps the collection inside a ZoneData object."""

    class ZoneData:
        storage_collection = object()

    data = ZoneData()
    hass.data["zone"] = data
    assert wake_zone._collection(hass) is ZoneData.storage_collection


async def test_deleting_the_entry_removes_everything(
    hass: HomeAssistant, hass_ws_client: WebSocketGenerator
) -> None:
    """Deleting Shape Zones deletes its zones and circles; adding it again starts empty."""
    entry = await _setup(hass)
    client = await hass_ws_client(hass)
    await client.send_json_auto_id(
        {"type": "shape_zones/zones/create", "name": "Garten", "outer": SQUARE}
    )
    assert (await client.receive_json())["success"]
    await hass.async_block_till_done()
    assert len(_wake_states(hass)) == 1

    assert await hass.config_entries.async_remove(entry.entry_id)
    await hass.async_block_till_done()
    assert _wake_states(hass) == []

    await _setup(hass)
    await client.send_json_auto_id({"type": "shape_zones/zones/list"})
    assert (await client.receive_json())["result"] == []


async def test_delete_circle_without_zone_integration(hass: HomeAssistant) -> None:
    """Nothing breaks when Home Assistant's zones are not loaded."""
    zone = Zone(id="a", name="A", outer=SQUARE, wake_zone_id="x")
    await wake_zone.async_delete(hass, zone)
