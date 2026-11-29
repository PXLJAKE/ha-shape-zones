"""Tests for setting up and unloading the integration."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.shape_zones.const import (
    CONF_MAX_ACCURACY,
    CONF_TRACKERS,
    DEFAULT_MAX_ACCURACY,
    DOMAIN,
)


async def test_setup_and_unload(hass: HomeAssistant) -> None:
    """The entry loads, uses defaults for missing values and unloads cleanly."""
    entry = MockConfigEntry(domain=DOMAIN, data={CONF_TRACKERS: ["person.jake"]})
    entry.add_to_hass(hass)

    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.state is ConfigEntryState.LOADED
    assert entry.runtime_data.settings.trackers == ["person.jake"]
    assert entry.runtime_data.settings.max_accuracy == DEFAULT_MAX_ACCURACY

    assert await hass.config_entries.async_unload(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.state is ConfigEntryState.NOT_LOADED


async def test_options_win_over_data(hass: HomeAssistant) -> None:
    """Values changed in the options replace the original setup values."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={CONF_TRACKERS: ["person.jake"], CONF_MAX_ACCURACY: 100},
        options={CONF_MAX_ACCURACY: 30},
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    assert entry.runtime_data.settings.max_accuracy == 30
