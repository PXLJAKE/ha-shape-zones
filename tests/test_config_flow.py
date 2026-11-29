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
        "wake_zone": False,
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


async def test_options_keep_the_parcel_map(hass: HomeAssistant) -> None:
    """The parcel map is chosen in the editor; the options leave it alone."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={CONF_TRACKERS: ["person.jake"]},
        options={CONF_TRACKERS: ["person.jake"], "overlay": "de/bw"},
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert "overlay_country" not in result["data_schema"].schema
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {CONF_TRACKERS: ["person.jake"], CONF_MAX_ACCURACY: 80}
    )
    await hass.async_block_till_done()
    assert entry.runtime_data.settings.overlay == "de/bw"
    assert entry.runtime_data.settings.max_accuracy == 80
