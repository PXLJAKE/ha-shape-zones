"""Tests for the setup assistant and the options."""

from __future__ import annotations

from homeassistant.config_entries import SOURCE_USER
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.shape_zones.const import (
    CONF_MAX_ACCURACY,
    CONF_SIDEBAR,
    CONF_TRACKERS,
    DOMAIN,
)


async def test_user_flow_creates_entry(hass: HomeAssistant) -> None:
    """A user picks people and gets one entry."""
    hass.states.async_set("person.jake", "home")

    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "user"

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {CONF_TRACKERS: ["person.jake", "person.jake"], CONF_MAX_ACCURACY: 80.0},
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "Shape Zones"
    assert result["data"] == {
        CONF_TRACKERS: ["person.jake"],
        CONF_MAX_ACCURACY: 80,
        CONF_SIDEBAR: True,
    }


async def test_user_flow_needs_a_tracker(hass: HomeAssistant) -> None:
    """An empty selection shows an understandable error."""
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_TRACKERS: [], CONF_MAX_ACCURACY: 100}
    )
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {CONF_TRACKERS: "no_trackers"}


async def test_only_one_instance(hass: HomeAssistant) -> None:
    """Shape Zones can only be set up once."""
    MockConfigEntry(domain=DOMAIN, data={CONF_TRACKERS: ["person.jake"]}).add_to_hass(hass)
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "single_instance_allowed"


async def test_options_flow(hass: HomeAssistant) -> None:
    """Settings can be changed later and are applied after a reload."""
    entry = MockConfigEntry(
        domain=DOMAIN, data={CONF_TRACKERS: ["person.jake"], CONF_MAX_ACCURACY: 100}
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert result["type"] is FlowResultType.FORM

    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {CONF_TRACKERS: ["device_tracker.car"], CONF_MAX_ACCURACY: 50}
    )
    await hass.async_block_till_done()
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert entry.runtime_data.settings.trackers == ["device_tracker.car"]
    assert entry.runtime_data.settings.max_accuracy == 50


async def test_options_flow_needs_a_tracker(hass: HomeAssistant) -> None:
    """The options also refuse an empty selection."""
    entry = MockConfigEntry(domain=DOMAIN, data={CONF_TRACKERS: ["person.jake"]})
    entry.add_to_hass(hass)
    result = await hass.config_entries.options.async_init(entry.entry_id)
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {CONF_TRACKERS: [], CONF_MAX_ACCURACY: 100}
    )
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {CONF_TRACKERS: "no_trackers"}


async def test_options_flow_overlay(hass: HomeAssistant) -> None:
    """An extra map layer can be chosen; an own layer needs address and name."""
    entry = MockConfigEntry(domain=DOMAIN, data={CONF_TRACKERS: ["person.jake"]})
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    result = await hass.config_entries.options.async_init(entry.entry_id)
    result = await hass.config_entries.options.async_configure(
        result["flow_id"],
        {CONF_TRACKERS: ["person.jake"], CONF_MAX_ACCURACY: 100, "overlay": "custom"},
    )
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"overlay_url": "overlay_incomplete"}

    result = await hass.config_entries.options.async_configure(
        result["flow_id"],
        {
            CONF_TRACKERS: ["person.jake"],
            CONF_MAX_ACCURACY: 100,
            "overlay": "custom",
            "overlay_url": " https://example.org/wms ",
            "overlay_layers": "parcels",
        },
    )
    await hass.async_block_till_done()
    assert result["type"] is FlowResultType.CREATE_ENTRY
    settings = entry.runtime_data.settings
    assert (settings.overlay, settings.overlay_url, settings.overlay_layers) == (
        "custom",
        "https://example.org/wms",
        "parcels",
    )
