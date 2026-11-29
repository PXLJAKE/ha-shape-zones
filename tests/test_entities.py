"""Tests for zone membership, entities, events and the reasons."""

from __future__ import annotations

import math

from homeassistant.core import Event, HomeAssistant
from homeassistant.helpers import device_registry as dr, entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_capture_events

from custom_components.shape_zones.const import (
    CONF_MAX_ACCURACY,
    CONF_TRACKERS,
    DOMAIN,
    EVENT_ENTER,
    EVENT_LEAVE,
)
from custom_components.shape_zones.store import ZoneStore

LAT, LON = 48.7, 9.1
D_LAT = 100 / 111_195
D_LON = 100 / (111_195 * math.cos(math.radians(LAT)))
SQUARE = [[LAT, LON], [LAT, LON + D_LON], [LAT + D_LAT, LON + D_LON], [LAT + D_LAT, LON]]
CENTER = (LAT + D_LAT / 2, LON + D_LON / 2)
FIVE_M_OUT = (CENTER[0], LON + D_LON * 1.05)
FAR_OUT = (CENTER[0], LON + D_LON * 2)

OCCUPIED = "binary_sensor.grundstuck_occupied"
COUNT = "sensor.grundstuck_people"
JAKE = "sensor.shape_zones_jake_zone"


def _move(hass: HomeAssistant, lat: float, lon: float, accuracy: float = 5) -> None:
    hass.states.async_set(
        "person.jake",
        "not_home",
        {"latitude": lat, "longitude": lon, "gps_accuracy": accuracy, "friendly_name": "Jake"},
    )


async def _setup(hass: HomeAssistant) -> tuple[MockConfigEntry, ZoneStore]:
    await hass.config.async_update(language="en")
    _move(hass, *FAR_OUT)
    entry = MockConfigEntry(
        domain=DOMAIN, data={CONF_TRACKERS: ["person.jake"], CONF_MAX_ACCURACY: 100}
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    store: ZoneStore = hass.data[DOMAIN]
    return entry, store


async def test_no_zones_yet(hass: HomeAssistant) -> None:
    """Without zones the person sensor explains that there are none."""
    await _setup(hass)
    state = hass.states.get(JAKE)
    assert state.state == "outside"
    assert state.attributes["reason_code"] == "no_zones"


async def test_enter_leave_with_tolerance(hass: HomeAssistant) -> None:
    """Entering is immediate, leaving needs the margin, events are fired."""
    _, store = await _setup(hass)
    enter: list[Event] = async_capture_events(hass, EVENT_ENTER)
    leave: list[Event] = async_capture_events(hass, EVENT_LEAVE)
    zone = store.async_create(name="Grundstück", outer=SQUARE, tolerance=10)
    await hass.async_block_till_done()

    assert hass.states.get(OCCUPIED).state == "off"
    assert hass.states.get(COUNT).state == "0"
    assert hass.states.get(JAKE).attributes["reason_code"] == "outside"
    assert "Grundstück" in hass.states.get(JAKE).attributes["reason"]

    _move(hass, *CENTER)
    await hass.async_block_till_done()
    assert hass.states.get(OCCUPIED).state == "on"
    assert hass.states.get(OCCUPIED).attributes["entity_ids"] == ["person.jake"]
    assert hass.states.get(OCCUPIED).attributes["zone_id"] == zone.id
    assert hass.states.get(COUNT).state == "1"
    jake = hass.states.get(JAKE)
    assert jake.state == "Grundstück"
    assert jake.attributes["reason_code"] == "inside"
    assert jake.attributes["distance_m"] < 0
    assert [e.data for e in enter] == [
        {"entity_id": "person.jake", "zone_id": zone.id, "zone_name": "Grundstück"}
    ]

    _move(hass, *FIVE_M_OUT)
    await hass.async_block_till_done()
    assert hass.states.get(OCCUPIED).state == "on"
    assert hass.states.get(JAKE).attributes["reason_code"] == "inside_tolerance"
    assert not leave

    _move(hass, *FAR_OUT)
    await hass.async_block_till_done()
    assert hass.states.get(OCCUPIED).state == "off"
    assert len(leave) == 1


async def test_inaccurate_and_missing_position(hass: HomeAssistant) -> None:
    """Bad fixes and Wi-Fi-only presence keep the last known zone."""
    _, store = await _setup(hass)
    store.async_create(name="Grundstück", outer=SQUARE)
    _move(hass, *CENTER)
    await hass.async_block_till_done()

    _move(hass, *FAR_OUT, accuracy=300)
    await hass.async_block_till_done()
    jake = hass.states.get(JAKE)
    assert jake.state == "Grundstück"
    assert jake.attributes["reason_code"] == "inaccurate"
    assert "300" in jake.attributes["reason"]

    hass.states.async_set("person.jake", "home", {"friendly_name": "Jake"})
    await hass.async_block_till_done()
    jake = hass.states.get(JAKE)
    assert jake.state == "Grundstück"
    assert jake.attributes["reason_code"] == "no_position"


async def test_smallest_zone_wins(hass: HomeAssistant) -> None:
    """In overlapping zones the person sensor shows the smallest one."""
    _, store = await _setup(hass)
    big = [
        [LAT - D_LAT, LON - D_LON],
        [LAT - D_LAT, LON + 2 * D_LON],
        [LAT + 2 * D_LAT, LON + 2 * D_LON],
        [LAT + 2 * D_LAT, LON - D_LON],
    ]
    store.async_create(name="Dorf", outer=big)
    store.async_create(name="Grundstück", outer=SQUARE)
    _move(hass, *CENTER)
    await hass.async_block_till_done()
    jake = hass.states.get(JAKE)
    assert jake.state == "Grundstück"
    assert jake.attributes["zones"] == ["Dorf", "Grundstück"]


async def test_rename_and_delete_zone(hass: HomeAssistant) -> None:
    """Renaming updates the device; deleting removes entities and device."""
    _, store = await _setup(hass)
    zone = store.async_create(name="Grundstück", outer=SQUARE)
    await hass.async_block_till_done()
    dev_reg = dr.async_get(hass)
    ent_reg = er.async_get(hass)
    assert ent_reg.async_get(OCCUPIED)

    store.async_update(zone.id, name="Hof")
    await hass.async_block_till_done()
    assert dev_reg.async_get_device(identifiers={(DOMAIN, zone.id)}).name == "Hof"

    store.async_delete(zone.id)
    await hass.async_block_till_done()
    assert ent_reg.async_get(OCCUPIED) is None
    assert ent_reg.async_get(COUNT) is None
    assert dev_reg.async_get_device(identifiers={(DOMAIN, zone.id)}) is None


async def test_german_reason(hass: HomeAssistant) -> None:
    """With Home Assistant set to German the reason is German."""
    _, store = await _setup(hass)
    await hass.config.async_update(language="de")
    store.async_create(name="Grundstück", outer=SQUARE)
    await hass.async_block_till_done()
    assert hass.states.get(JAKE).attributes["reason"].startswith("In keiner Zone")


async def test_existing_zones_and_unknown_tracker_on_start(hass: HomeAssistant) -> None:
    """Zones saved earlier get entities at start; a missing tracker still works."""
    await hass.config.async_update(language="en")
    _move(hass, *CENTER)
    store = ZoneStore(hass)
    store.async_create(name="Grundstück", outer=SQUARE)
    await store.async_flush()

    entry = MockConfigEntry(
        domain=DOMAIN, data={CONF_TRACKERS: ["person.jake", "device_tracker.old_phone"]}
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert hass.states.get(OCCUPIED).state == "on"
    old = hass.states.get("sensor.shape_zones_old_phone_zone")
    assert old.attributes["reason_code"] == "no_position"
