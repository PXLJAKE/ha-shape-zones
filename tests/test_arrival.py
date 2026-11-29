"""Tests for asking the phone for its position when somebody arrives."""

from __future__ import annotations

from datetime import timedelta

from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util
import pytest
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    async_fire_time_changed,
    async_mock_service,
)

from custom_components.shape_zones.arrival import notify_services
from custom_components.shape_zones.const import CONF_TRACKERS, DOMAIN

PHONE = "device_tracker.iphone"
# About 300 m long and 50 m wide.
LONG = [[48.7, 9.1], [48.7, 9.104083], [48.700449, 9.104083], [48.700449, 9.1]]
INSIDE = (48.7002, 9.102)
NEAR = (48.7008, 9.102)  # about 40 m north of the zone, inside a circle
FAR = (48.72, 9.102)


def _phone(hass: HomeAssistant) -> list[ServiceCall]:
    """Register a companion app phone and capture its notify calls."""
    app = MockConfigEntry(domain="mobile_app", data={"device_name": "iPhone Jake"})
    app.add_to_hass(hass)
    er.async_get(hass).async_get_or_create(
        "device_tracker", "mobile_app", "iphone", suggested_object_id="iphone", config_entry=app
    )
    return async_mock_service(hass, "notify", "mobile_app_iphone_jake")


async def _move(hass: HomeAssistant, where: tuple[float, float]) -> None:
    hass.states.async_set(
        PHONE, "not_home", {"latitude": where[0], "longitude": where[1], "gps_accuracy": 10}
    )
    await hass.async_block_till_done()


async def _setup(hass: HomeAssistant, request_position: bool = True) -> None:
    entry = MockConfigEntry(domain=DOMAIN, data={CONF_TRACKERS: [PHONE, "person.jake"]})
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    store = hass.data[DOMAIN]
    store.async_create(name="Grundstück", outer=LONG, request_position=request_position)
    await hass.async_block_till_done()


async def _wait(hass: HomeAssistant, seconds: int) -> None:
    async_fire_time_changed(hass, dt_util.utcnow() + timedelta(seconds=seconds))
    await hass.async_block_till_done()


async def test_asks_three_times_while_still_outside(hass: HomeAssistant) -> None:
    """Arriving near the zone asks after 30, 60 and 120 seconds."""
    calls = _phone(hass)
    await _move(hass, FAR)
    await _setup(hass)
    await _move(hass, NEAR)
    await hass.async_block_till_done()
    assert calls == []
    await _wait(hass, 31)
    assert len(calls) == 1
    assert calls[0].data == {"message": "request_location_update"}
    await _wait(hass, 61)
    await _wait(hass, 121)
    assert len(calls) == 3
    # Staying near does not start again.
    await _move(hass, (NEAR[0] + 0.0001, NEAR[1]))
    await _wait(hass, 200)
    assert len(calls) == 3


async def test_stops_when_inside(hass: HomeAssistant) -> None:
    """Once the person is inside, no more questions."""
    calls = _phone(hass)
    await _move(hass, FAR)
    await _setup(hass)
    await _move(hass, NEAR)
    await _wait(hass, 31)
    await _move(hass, INSIDE)
    await _wait(hass, 200)
    assert len(calls) == 1
    # Leaving and coming back near starts a new arrival.
    await _move(hass, FAR)
    await hass.async_block_till_done()
    await _move(hass, NEAR)
    await _wait(hass, 400)
    assert len(calls) == 4


async def test_stops_when_leaving_again(hass: HomeAssistant) -> None:
    """Driving past: leaving the circles cancels the questions."""
    calls = _phone(hass)
    await _move(hass, FAR)
    await _setup(hass)
    await _move(hass, NEAR)
    await hass.async_block_till_done()
    await _move(hass, FAR)
    await _wait(hass, 200)
    assert calls == []


async def test_switched_off_per_zone(hass: HomeAssistant) -> None:
    """Zones with the switch off never ask."""
    calls = _phone(hass)
    await _move(hass, FAR)
    await _setup(hass, request_position=False)
    await _move(hass, NEAR)
    await _wait(hass, 200)
    assert calls == []


async def test_already_near_at_start_and_zone_edits(hass: HomeAssistant) -> None:
    """Restarting or drawing a zone next to somebody does not ask."""
    calls = _phone(hass)
    await _move(hass, NEAR)
    await _setup(hass)
    await _wait(hass, 200)
    assert calls == []


async def test_action_request_position(hass: HomeAssistant) -> None:
    """The action asks phones of people and devices, and explains missing apps."""
    calls = _phone(hass)
    await _setup(hass)
    hass.states.async_set("person.jake", "home", {"device_trackers": [PHONE, "device_tracker.x"]})
    await hass.services.async_call(
        DOMAIN, "request_position", {"entity_id": ["person.jake", PHONE]}, blocking=True
    )
    assert len(calls) == 2

    with pytest.raises(ServiceValidationError):
        await hass.services.async_call(
            DOMAIN, "request_position", {"entity_id": "device_tracker.router"}, blocking=True
        )


async def test_notify_services_edge_cases(
    hass: HomeAssistant, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Unknown people, foreign trackers and removed apps are skipped quietly."""
    registry = er.async_get(hass)
    assert notify_services(hass, "person.nobody") == []
    registry.async_get_or_create("device_tracker", "unifi", "aa", suggested_object_id="aa")
    assert notify_services(hass, "device_tracker.aa") == []
    gone = MockConfigEntry(domain="mobile_app", data={"device_name": "Alt"})
    gone.add_to_hass(hass)
    registry.async_get_or_create(
        "device_tracker", "mobile_app", "old", suggested_object_id="old", config_entry=gone
    )
    # No notify service registered for it.
    assert notify_services(hass, "device_tracker.old") == []
    # The app's config entry is gone.
    monkeypatch.setattr(hass.config_entries, "async_get_entry", lambda _entry_id: None)
    assert notify_services(hass, "device_tracker.old") == []


async def test_unloading_cancels_planned_questions(hass: HomeAssistant) -> None:
    """Nothing is sent after Shape Zones was unloaded."""
    calls = _phone(hass)
    await _move(hass, FAR)
    await _setup(hass)
    await _move(hass, NEAR)
    (entry,) = hass.config_entries.async_entries(DOMAIN)
    assert await hass.config_entries.async_unload(entry.entry_id)
    await _wait(hass, 200)
    assert calls == []
