"""Tests for the optional round wake-up zones."""

from __future__ import annotations

from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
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
    assert len(zone["wake_zone_ids"]) == 1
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
    assert (await client.receive_json())["result"]["wake_zone_ids"] == []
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
    assert (await client.receive_json())["result"]["wake_zone_ids"] == []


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
    await wake_zone._collection(hass).async_delete_item(zone["wake_zone_ids"][0])

    await client.send_json_auto_id(
        {"type": "shape_zones/zones/update", "zone_id": zone["id"], "outer": BIG}
    )
    assert (await client.receive_json())["result"]["wake_zone_ids"] == []

    # Delete a zone whose stored circle is already gone.
    await client.send_json_auto_id(
        {"type": "shape_zones/zones/create", "name": "Wiese", "outer": SQUARE}
    )
    other = (await client.receive_json())["result"]
    await wake_zone._collection(hass).async_delete_item(other["wake_zone_ids"][0])
    await client.send_json_auto_id({"type": "shape_zones/zones/delete", "zone_id": other["id"]})
    assert (await client.receive_json())["success"]


def test_circle_has_a_minimum_size() -> None:
    """Tiny zones still get a circle the phone can reliably notice."""
    tiny = [[48.7, 9.1], [48.7, 9.1001], [48.7001, 9.1001]]
    _lat, _lon, radius = circle_for(Zone(id="x", name="x", outer=tiny, tolerance=0))
    assert radius == 100
    _lat, _lon, radius = circle_for(Zone(id="y", name="y", outer=BIG))
    assert radius > 800


class _Collection:
    """Stand-in with the methods Shape Zones uses."""

    async def async_create_item(self, fields):
        return {"id": "x"}

    async def async_update_item(self, item_id, fields):
        return fields

    async def async_delete_item(self, item_id):
        return None


async def test_collection_newer_home_assistant(hass: HomeAssistant) -> None:
    """Newer Home Assistant keeps the collection inside a ZoneData object."""

    class ZoneData:
        storage_collection = _Collection()

    hass.data["zone"] = ZoneData()
    assert wake_zone._collection(hass) is ZoneData.storage_collection


async def test_unexpected_collection_is_ignored(hass: HomeAssistant) -> None:
    """Something that does not look like the zone collection is not used."""
    hass.data["zone"] = object()
    assert wake_zone._collection(hass) is None


class _Broken(_Collection):
    """A collection whose methods changed in a future Home Assistant."""

    async def async_create_item(self, fields):
        raise TypeError("unexpected keyword")

    async def async_update_item(self, item_id, fields):
        raise TypeError("unexpected keyword")

    async def async_delete_item(self, item_id):
        raise TypeError("unexpected keyword")


async def test_saving_works_without_zone_storage(
    hass: HomeAssistant, hass_ws_client: WebSocketGenerator, caplog
) -> None:
    """Create, change and delete still work when the zone storage is gone."""
    await _setup(hass)
    hass.data.pop("zone")
    client = await hass_ws_client(hass)
    await client.send_json_auto_id(
        {"type": "shape_zones/zones/create", "name": "Garten", "outer": SQUARE}
    )
    msg = await client.receive_json()
    assert msg["success"]
    assert msg["result"]["wake_zone_ids"] == []
    assert "Could not create the round wake-up zones of Garten" in caplog.text

    zone = Zone(id="a", name="A", outer=SQUARE, wake_zone_ids=["x"])
    store = hass.config_entries.async_entries(DOMAIN)[0].runtime_data.store
    await wake_zone.async_update(hass, store, zone)
    assert "Could not update" in caplog.text
    await wake_zone.async_delete(hass, zone)
    assert "Could not delete" in caplog.text


async def test_saving_works_when_zone_storage_changed(
    hass: HomeAssistant, hass_ws_client: WebSocketGenerator, caplog
) -> None:
    """A collection that raises unexpected errors never breaks the save."""
    await _setup(hass)
    client = await hass_ws_client(hass)
    await client.send_json_auto_id(
        {"type": "shape_zones/zones/create", "name": "Garten", "outer": SQUARE}
    )
    zone = (await client.receive_json())["result"]
    assert len(zone["wake_zone_ids"]) == 1

    hass.data["zone"] = _Broken()
    await client.send_json_auto_id(
        {"type": "shape_zones/zones/update", "zone_id": zone["id"], "outer": BIG}
    )
    assert (await client.receive_json())["success"]
    assert "Could not update" in caplog.text

    await client.send_json_auto_id(
        {"type": "shape_zones/zones/create", "name": "Hof", "outer": BIG}
    )
    msg = await client.receive_json()
    assert msg["success"]
    assert msg["result"]["wake_zone_ids"] == []

    await client.send_json_auto_id({"type": "shape_zones/zones/delete", "zone_id": zone["id"]})
    assert (await client.receive_json())["success"]
    assert "Could not delete" in caplog.text


async def test_surplus_circle_fails_to_go(hass: HomeAssistant, caplog) -> None:
    """An error while removing a surplus circle is logged, not raised."""
    await _setup(hass)

    class _NoDelete(_Collection):
        async def async_delete_item(self, item_id):
            raise TypeError("unexpected keyword")

    hass.data["zone"] = _NoDelete()
    store = hass.config_entries.async_entries(DOMAIN)[0].runtime_data.store
    zone = store.async_create(name="Garten", outer=SQUARE)
    zone = store.async_update(zone.id, wake_zone_ids=["a", "b"])
    await wake_zone.async_update(hass, store, zone)
    assert "Could not update" in caplog.text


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
    zone = Zone(id="a", name="A", outer=SQUARE, wake_zone_ids=["x"])
    await wake_zone.async_delete(hass, zone)


# About 300 m long (west-east) and 50 m wide, like a long plot of land.
LONG = [[48.7, 9.1], [48.7, 9.104083], [48.700449, 9.104083], [48.700449, 9.1]]


def test_long_zone_gets_three_smaller_circles() -> None:
    """A long zone is covered by three circles instead of one huge one."""
    zone = Zone(id="l", name="Lang", outer=LONG, tolerance=5)
    circles = wake_zone.circles_for(zone)
    assert len(circles) == 3
    single = circle_for(zone)
    assert all(radius < single[2] for _lat, _lon, radius in circles)
    # Every corner and points along the middle line are covered.
    probes = [*LONG] + [[48.7002245, 9.1 + 0.004083 * i / 20] for i in range(21)]
    for lat, lon in probes:
        assert wake_zone.near(zone, lat, lon), (lat, lon)
    assert not wake_zone.near(zone, 48.71, 9.1)


def test_slanted_and_l_shaped_zones_are_covered() -> None:
    """Coverage also holds for a diagonal L-shaped outline."""
    shape = [
        [48.7, 9.1],
        [48.7015, 9.106],
        [48.7019, 9.1059],
        [48.7008, 9.1018],
        [48.7012, 9.1016],
        [48.7009, 9.1003],
    ]
    zone = Zone(id="s", name="Schräg", outer=shape, tolerance=0)
    circles = wake_zone.circles_for(zone)
    assert 1 < len(circles) <= 3
    for lat, lon in shape:
        assert wake_zone.near(zone, lat, lon)
    # Points on every edge.
    for (a_lat, a_lon), (b_lat, b_lon) in zip(shape, [*shape[1:], shape[0]], strict=True):
        for t in (0.25, 0.5, 0.75):
            assert wake_zone.near(zone, a_lat + (b_lat - a_lat) * t, a_lon + (b_lon - a_lon) * t)


def test_square_keeps_one_circle() -> None:
    """Compact shapes keep a single circle."""
    assert len(wake_zone.circles_for(Zone(id="q", name="Q", outer=BIG))) == 1


async def test_circles_follow_a_changing_shape(
    hass: HomeAssistant, hass_ws_client: WebSocketGenerator
) -> None:
    """Making a zone long adds circles, making it compact again removes them."""
    await _setup(hass)
    client = await hass_ws_client(hass)
    await client.send_json_auto_id(
        {"type": "shape_zones/zones/create", "name": "Garten", "outer": LONG}
    )
    zone = (await client.receive_json())["result"]
    assert len(zone["wake_zone_ids"]) == 3
    await hass.async_block_till_done()
    assert sorted(s.name for s in _wake_states(hass)) == [
        "Garten 1/3 (Shape Zones)",
        "Garten 2/3 (Shape Zones)",
        "Garten 3/3 (Shape Zones)",
    ]

    await client.send_json_auto_id(
        {"type": "shape_zones/zones/update", "zone_id": zone["id"], "outer": SQUARE}
    )
    assert len((await client.receive_json())["result"]["wake_zone_ids"]) == 1
    await hass.async_block_till_done()
    assert [s.name for s in _wake_states(hass)] == ["Garten (Shape Zones)"]

    await client.send_json_auto_id(
        {"type": "shape_zones/zones/update", "zone_id": zone["id"], "outer": LONG}
    )
    assert len((await client.receive_json())["result"]["wake_zone_ids"]) == 3
    await hass.async_block_till_done()
    assert len(_wake_states(hass)) == 3

    # A pure rename keeps the circles and only renames them.
    await client.send_json_auto_id(
        {"type": "shape_zones/zones/update", "zone_id": zone["id"], "name": "Wiese"}
    )
    assert len((await client.receive_json())["result"]["wake_zone_ids"]) == 3
    await hass.async_block_till_done()
    assert all(s.name.startswith("Wiese ") for s in _wake_states(hass))


async def test_one_of_several_circles_deleted_by_user(
    hass: HomeAssistant, hass_ws_client: WebSocketGenerator
) -> None:
    """Deleting one circle by hand stops Shape Zones managing that zone's circles."""
    await _setup(hass)
    client = await hass_ws_client(hass)
    await client.send_json_auto_id(
        {"type": "shape_zones/zones/create", "name": "Garten", "outer": LONG}
    )
    zone = (await client.receive_json())["result"]
    await wake_zone._collection(hass).async_delete_item(zone["wake_zone_ids"][0])
    await client.send_json_auto_id(
        {"type": "shape_zones/zones/update", "zone_id": zone["id"], "tolerance": 20}
    )
    assert (await client.receive_json())["result"]["wake_zone_ids"] == []
    await hass.async_block_till_done()
    assert _wake_states(hass) == []


def test_small_zone_has_one_circle() -> None:
    """Zones that fit into the smallest circle are not split."""
    tiny = [[48.7, 9.1], [48.7, 9.1003], [48.70005, 9.1003], [48.70005, 9.1]]
    assert len(wake_zone.circles_for(Zone(id="t", name="t", outer=tiny, tolerance=0))) == 1


async def test_list_shows_the_circles(
    hass: HomeAssistant, hass_ws_client: WebSocketGenerator
) -> None:
    """The editor gets the circles that exist, to draw them as dashed rings."""
    await _setup(hass)
    client = await hass_ws_client(hass)
    await client.send_json_auto_id(
        {"type": "shape_zones/zones/create", "name": "Garten", "outer": LONG}
    )
    zone = (await client.receive_json())["result"]
    await hass.async_block_till_done()
    await client.send_json_auto_id({"type": "shape_zones/zones/list"})
    (listed,) = (await client.receive_json())["result"]
    assert len(listed["wake_circles"]) == 3
    assert all(radius >= 100 for _lat, _lon, radius in listed["wake_circles"])

    # A circle whose zone entity is missing is left out.
    entity_id = er.async_get(hass).async_get_entity_id("zone", "zone", zone["wake_zone_ids"][0])
    hass.states.async_remove(entity_id)
    await client.send_json_auto_id({"type": "shape_zones/zones/list"})
    assert len((await client.receive_json())["result"][0]["wake_circles"]) == 2
