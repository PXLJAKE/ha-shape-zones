"""The zone editor page in the sidebar."""

from __future__ import annotations

from pathlib import Path

from homeassistant.components import frontend, panel_custom
from homeassistant.components.http import StaticPathConfig
from homeassistant.core import HomeAssistant

from .const import DOMAIN, PANEL_URL

STATIC_URL = f"/{DOMAIN}_static"
FRONTEND_DIR = Path(__file__).parent / "frontend"
_STATIC_REGISTERED = f"{DOMAIN}_static_registered"
_CARD_REGISTERED = f"{DOMAIN}_card_registered"


async def async_register_panel(hass: HomeAssistant, version: str, show_in_sidebar: bool) -> None:
    """Serve the editor files and register the editor page (admins only).

    Without a sidebar title the page still exists, it is just not listed.
    """
    if not hass.data.get(_STATIC_REGISTERED):
        await hass.http.async_register_static_paths(
            [StaticPathConfig(STATIC_URL, str(FRONTEND_DIR), cache_headers=True)]
        )
        hass.data[_STATIC_REGISTERED] = True

    # The dashboard card is loaded on every dashboard automatically,
    # so nobody has to add it as a resource by hand.
    card_url = f"{STATIC_URL}/shape-zones-card.js?v={version}"
    frontend.add_extra_js_url(hass, card_url)
    hass.data[_CARD_REGISTERED] = card_url

    await panel_custom.async_register_panel(
        hass,
        frontend_url_path=PANEL_URL,
        webcomponent_name="shape-zones-panel",
        sidebar_title="Shape Zones" if show_in_sidebar else None,
        sidebar_icon="mdi:vector-polygon" if show_in_sidebar else None,
        # The version in the URL makes browsers load new files after an update.
        module_url=f"{STATIC_URL}/shape-zones-panel.js?v={version}",
        config={"static_url": STATIC_URL, "version": version},
        require_admin=True,
    )


def async_remove_panel(hass: HomeAssistant) -> None:
    """Remove the editor page and the dashboard card."""
    frontend.async_remove_panel(hass, PANEL_URL)
    if card_url := hass.data.pop(_CARD_REGISTERED, None):
        frontend.remove_extra_js_url(hass, card_url)
