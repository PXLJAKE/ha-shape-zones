"""Tests for the editor page."""

from __future__ import annotations

from homeassistant.components.frontend import DATA_EXTRA_MODULE_URL
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr
from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.typing import ClientSessionGenerator

from custom_components.shape_zones.const import CONF_SIDEBAR, CONF_TRACKERS, DOMAIN, PANEL_URL

SQUARE = [[48.7, 9.1], [48.7, 9.102], [48.701, 9.102], [48.701, 9.1]]


async def _setup(hass: HomeAssistant, **options) -> MockConfigEntry:
    entry = MockConfigEntry(domain=DOMAIN, data={CONF_TRACKERS: ["person.jake"]}, options=options)
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


async def test_panel_registered_and_files_served(
    hass: HomeAssistant, hass_client: ClientSessionGenerator
) -> None:
    """The editor appears in the sidebar (admins only) and its files load."""
    entry = await _setup(hass)
    panel = hass.data["frontend_panels"][PANEL_URL]
    assert panel.sidebar_title == "Shape Zones"
    assert panel.require_admin
    module_url = panel.config["_panel_custom"]["module_url"]
    assert "?v=" in module_url

    card_urls = [u for u in hass.data[DATA_EXTRA_MODULE_URL].urls if "shape-zones-card" in u]
    assert len(card_urls) == 1

    client = await hass_client()
    for path in (module_url, card_urls[0], "/shape_zones_static/leaflet/leaflet.js"):
        response = await client.get(path)
        assert response.status == 200

    assert await hass.config_entries.async_unload(entry.entry_id)
    await hass.async_block_till_done()
    assert PANEL_URL not in hass.data["frontend_panels"]
    assert not [u for u in hass.data[DATA_EXTRA_MODULE_URL].urls if "shape-zones-card" in u]

    # Loading again must not try to register the static files twice.
    assert await hass.config_entries.async_setup(entry.entry_id)


async def test_panel_hidden_from_sidebar(hass: HomeAssistant) -> None:
    """With the option off the page exists but has no sidebar entry."""
    await _setup(hass, **{CONF_SIDEBAR: False})
    panel = hass.data["frontend_panels"][PANEL_URL]
    assert panel.sidebar_title is None


async def test_devices_link_to_editor(hass: HomeAssistant) -> None:
    """Zone devices open the editor directly at their zone."""
    entry = await _setup(hass)
    zone = hass.data[DOMAIN].async_create(name="Grundstück", outer=SQUARE)
    await hass.async_block_till_done()
    dev_reg = dr.async_get(hass)
    device = dev_reg.async_get_device(identifiers={(DOMAIN, zone.id)})
    assert device.configuration_url == f"homeassistant://{PANEL_URL}?zone={zone.id}"
    main = dev_reg.async_get_device(identifiers={(DOMAIN, entry.entry_id)})
    assert main.configuration_url == f"homeassistant://{PANEL_URL}"
