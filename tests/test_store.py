"""Tests for the zone storage."""

from __future__ import annotations

from typing import Any

from freezegun.api import FrozenDateTimeFactory
from homeassistant.core import HomeAssistant
import pytest
from pytest_homeassistant_custom_component.common import async_fire_time_changed

from custom_components.shape_zones.geometry import ShapeError
from custom_components.shape_zones.store import STORAGE_KEY, ZoneStore

SQUARE = [[48.7, 9.1], [48.7, 9.102], [48.701, 9.102], [48.701, 9.1]]


async def test_create_update_delete_and_save(
    hass: HomeAssistant, hass_storage: dict[str, Any], freezer: FrozenDateTimeFactory
) -> None:
    """Changes are kept in memory at once and written to disk shortly after."""
    store = ZoneStore(hass)
    await store.async_load()
    calls: list[None] = []
    unsub = store.async_add_listener(lambda: calls.append(None))

    zone = store.async_create(name="Grundstück", outer=SQUARE)
    assert store.get(zone.id) is zone
    assert zone.as_dict()["area_m2"] > 0
    assert STORAGE_KEY not in hass_storage  # not written yet, bundled with a delay

    freezer.tick(2)
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    saved = hass_storage[STORAGE_KEY]["data"]["zones"]
    assert saved[0]["name"] == "Grundstück"
    assert "area_m2" not in saved[0]

    updated = store.async_update(zone.id, name="Hof", tolerance=20)
    assert updated.name == "Hof"
    assert updated.outer == SQUARE
    store.async_delete(zone.id)
    assert store.zones == []
    assert len(calls) == 3

    unsub()
    store.async_create(name="B", outer=SQUARE)
    assert len(calls) == 3


async def test_sorted_by_name(hass: HomeAssistant) -> None:
    """Zones are listed alphabetically, ignoring case."""
    store = ZoneStore(hass)
    store.async_create(name="b", outer=SQUARE)
    store.async_create(name="A", outer=SQUARE)
    assert [z.name for z in store.zones] == ["A", "b"]


async def test_invalid_shape_is_refused(hass: HomeAssistant) -> None:
    """A broken shape never ends up in the store."""
    store = ZoneStore(hass)
    with pytest.raises(ShapeError):
        store.async_create(name="X", outer=SQUARE[:2])
    zone = store.async_create(name="X", outer=SQUARE)
    with pytest.raises(ShapeError):
        store.async_update(zone.id, outer=SQUARE[:2])
    assert store.get(zone.id).outer == SQUARE
    with pytest.raises(KeyError):
        store.async_update("missing", name="Y")
    with pytest.raises(KeyError):
        store.async_delete("missing")


async def test_load_skips_broken_entries(hass: HomeAssistant, hass_storage: dict[str, Any]) -> None:
    """One damaged zone on disk does not break the others."""
    hass_storage[STORAGE_KEY] = {
        "version": 1,
        "key": STORAGE_KEY,
        "data": {
            "zones": [
                {"id": "a", "name": "Gut", "outer": SQUARE},
                {"id": "b", "name": "Kaputt", "outer": SQUARE[:2]},
                {"id": "c", "unknown": True},
            ]
        },
    }
    store = ZoneStore(hass)
    await store.async_load()
    assert [z.id for z in store.zones] == ["a"]


async def test_old_single_wake_zone_is_converted(
    hass: HomeAssistant, hass_storage: dict[str, Any]
) -> None:
    """Zones saved by 0.2 with one ``wake_zone_id`` keep their circle."""
    hass_storage[STORAGE_KEY] = {
        "version": 1,
        "key": STORAGE_KEY,
        "data": {
            "zones": [
                {"id": "a", "name": "A", "outer": SQUARE, "wake_zone_id": "circle"},
                {"id": "b", "name": "B", "outer": SQUARE, "wake_zone_id": None},
            ]
        },
    }
    store = ZoneStore(hass)
    await store.async_load()
    assert store.get("a").wake_zone_ids == ["circle"]
    assert store.get("b").wake_zone_ids == []
    assert store.get("a").request_position is True
