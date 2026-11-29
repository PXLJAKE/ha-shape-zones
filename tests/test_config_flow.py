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
from custom_components.shape_zones.overlays import OVERLAYS, Overlay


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


async def _open_options(hass: HomeAssistant, overlay: str | None = None):
    options = {CONF_TRACKERS: ["person.jake"]}
    if overlay:
        options["overlay"] = overlay
    entry = MockConfigEntry(domain=DOMAIN, data={CONF_TRACKERS: ["person.jake"]}, options=options)
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry, await hass.config_entries.options.async_init(entry.entry_id)


FIRST_PAGE = {CONF_TRACKERS: ["person.jake"], CONF_MAX_ACCURACY: 100}


async def test_options_overlay_own_wms(hass: HomeAssistant) -> None:
    """An own layer asks for address and layer name and checks both."""
    entry, result = await _open_options(hass)
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {**FIRST_PAGE, "overlay_country": "custom"}
    )
    assert result["step_id"] == "overlay_custom"
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"overlay_url": "example.org", "overlay_layers": "x"}
    )
    assert result["errors"] == {"base": "overlay_incomplete"}
    result = await hass.config_entries.options.async_configure(
        result["flow_id"],
        {"overlay_url": " https://example.org/wms ", "overlay_layers": " parcels "},
    )
    await hass.async_block_till_done()
    assert result["type"] is FlowResultType.CREATE_ENTRY
    settings = entry.runtime_data.settings
    assert (settings.overlay, settings.overlay_url, settings.overlay_layers) == (
        "custom",
        "https://example.org/wms",
        "parcels",
    )


async def test_options_overlay_region(hass: HomeAssistant, monkeypatch) -> None:
    """A country with several regions asks for the region in a second step."""
    two = {
        "a": Overlay(name="Zeta", url="https://a", layers="a", attribution=""),
        "b": Overlay(name="Alpha", url="https://b", layers="b", attribution=""),
    }
    monkeypatch.setitem(OVERLAYS, "xx", two)
    entry, result = await _open_options(hass, "xx/a")
    schema = result["data_schema"].schema
    assert next(k for k in schema if k == "overlay_country").default() == "xx"

    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {**FIRST_PAGE, "overlay_country": "xx"}
    )
    assert result["step_id"] == "overlay_region"
    region = next(k for k in result["data_schema"].schema if k == "overlay_region")
    assert region.default() == "a"
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"overlay_region": "b"}
    )
    await hass.async_block_till_done()
    assert entry.runtime_data.settings.overlay == "xx/b"


async def test_options_overlay_single_region_and_none(hass: HomeAssistant, monkeypatch) -> None:
    """A country with one layer needs no second step; "none" switches it off."""
    monkeypatch.setitem(
        OVERLAYS, "yy", {"all": Overlay(name="Y", url="https://y", layers="y", attribution="")}
    )
    entry, result = await _open_options(hass, "bw_alkis")
    schema = result["data_schema"].schema
    assert next(k for k in schema if k == "overlay_country").default() == "de"
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {**FIRST_PAGE, "overlay_country": "yy"}
    )
    await hass.async_block_till_done()
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert entry.runtime_data.settings.overlay == "yy/all"

    result = await hass.config_entries.options.async_init(entry.entry_id)
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {**FIRST_PAGE, "overlay_country": "none"}
    )
    await hass.async_block_till_done()
    assert entry.runtime_data.settings.overlay == "none"


async def test_options_overlay_unknown_country_is_none(hass: HomeAssistant) -> None:
    """A stored layer that no longer exists shows as "none"."""
    _entry, result = await _open_options(hass, "zz/gone")
    schema = result["data_schema"].schema
    assert next(k for k in schema if k == "overlay_country").default() == "none"
