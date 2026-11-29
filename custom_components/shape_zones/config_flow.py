"""Setup assistant (config flow) for Shape Zones."""

from __future__ import annotations

from typing import Any

from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
)
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import selector
import voluptuous as vol

from .const import (
    CONF_MAX_ACCURACY,
    CONF_OVERLAY,
    CONF_OVERLAY_LAYERS,
    CONF_OVERLAY_URL,
    CONF_SIDEBAR,
    CONF_TRACKERS,
    DEFAULT_MAX_ACCURACY,
    DEFAULT_SIDEBAR,
    DOMAIN,
    MAX_MAX_ACCURACY,
    MIN_MAX_ACCURACY,
    OVERLAY_CUSTOM,
    OVERLAY_NONE,
    OVERLAY_PRESETS,
    TRACKER_DOMAINS,
)


def _schema(trackers: list[str], max_accuracy: int, sidebar: bool) -> vol.Schema:
    """Build the form used by both the setup assistant and the options."""
    return vol.Schema(
        {
            vol.Required(CONF_TRACKERS, default=trackers): selector.EntitySelector(
                selector.EntitySelectorConfig(domain=list(TRACKER_DOMAINS), multiple=True)
            ),
            vol.Required(CONF_MAX_ACCURACY, default=max_accuracy): selector.NumberSelector(
                selector.NumberSelectorConfig(
                    min=MIN_MAX_ACCURACY,
                    max=MAX_MAX_ACCURACY,
                    step=10,
                    unit_of_measurement="m",
                    mode=selector.NumberSelectorMode.BOX,
                )
            ),
            vol.Required(CONF_SIDEBAR, default=sidebar): selector.BooleanSelector(),
        }
    )


def _overlay_schema(overlay: str, url: str, layers: str) -> dict[Any, Any]:
    """Extra map layer fields, only offered in the options."""
    return {
        vol.Required(CONF_OVERLAY, default=overlay): selector.SelectSelector(
            selector.SelectSelectorConfig(
                options=[OVERLAY_NONE, *OVERLAY_PRESETS, OVERLAY_CUSTOM],
                translation_key=CONF_OVERLAY,
                mode=selector.SelectSelectorMode.DROPDOWN,
            )
        ),
        vol.Optional(CONF_OVERLAY_URL, description={"suggested_value": url}): (
            selector.TextSelector(selector.TextSelectorConfig(type=selector.TextSelectorType.URL))
        ),
        vol.Optional(CONF_OVERLAY_LAYERS, description={"suggested_value": layers}): (
            selector.TextSelector()
        ),
    }


def _clean_overlay(user_input: dict[str, Any]) -> tuple[dict[str, Any], dict[str, str]]:
    """Normalise the extra layer fields and check the own address."""
    overlay = user_input.get(CONF_OVERLAY, OVERLAY_NONE)
    url = (user_input.get(CONF_OVERLAY_URL) or "").strip()
    layers = (user_input.get(CONF_OVERLAY_LAYERS) or "").strip()
    errors: dict[str, str] = {}
    if overlay == OVERLAY_CUSTOM and (not url.startswith(("https://", "http://")) or not layers):
        errors[CONF_OVERLAY_URL] = "overlay_incomplete"
    data = {CONF_OVERLAY: overlay, CONF_OVERLAY_URL: url, CONF_OVERLAY_LAYERS: layers}
    return data, errors


def _clean(user_input: dict[str, Any]) -> dict[str, Any]:
    """Normalise the form values (numbers come back as float)."""
    return {
        CONF_TRACKERS: list(dict.fromkeys(user_input[CONF_TRACKERS])),
        CONF_MAX_ACCURACY: int(user_input[CONF_MAX_ACCURACY]),
        CONF_SIDEBAR: bool(user_input.get(CONF_SIDEBAR, DEFAULT_SIDEBAR)),
    }


def _default_trackers(hass: HomeAssistant) -> list[str]:
    """Suggest every person, because that is what most people want."""
    return sorted(hass.states.async_entity_ids("person"))


class ShapeZonesConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle the setup assistant."""

    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Ask which people or devices should be followed."""
        errors: dict[str, str] = {}
        if user_input is not None:
            data = _clean(user_input)
            if not data[CONF_TRACKERS]:
                errors[CONF_TRACKERS] = "no_trackers"
            else:
                return self.async_create_entry(title="Shape Zones", data=data)

        return self.async_show_form(
            step_id="user",
            data_schema=_schema(
                _default_trackers(self.hass), DEFAULT_MAX_ACCURACY, DEFAULT_SIDEBAR
            ),
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> ShapeZonesOptionsFlow:
        """Return the options flow."""
        return ShapeZonesOptionsFlow()


class ShapeZonesOptionsFlow(OptionsFlow):
    """Change the settings later."""

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Show the same form as during setup, filled with the current values."""
        errors: dict[str, str] = {}
        current = {**self.config_entry.data, **self.config_entry.options}
        if user_input is not None:
            data = _clean(user_input)
            overlay, errors = _clean_overlay(user_input)
            if not data[CONF_TRACKERS]:
                errors[CONF_TRACKERS] = "no_trackers"
            if not errors:
                return self.async_create_entry(data={**data, **overlay})
            current = {**current, **user_input}

        schema = _schema(
            current.get(CONF_TRACKERS, []),
            int(current.get(CONF_MAX_ACCURACY, DEFAULT_MAX_ACCURACY)),
            bool(current.get(CONF_SIDEBAR, DEFAULT_SIDEBAR)),
        ).extend(
            _overlay_schema(
                current.get(CONF_OVERLAY, OVERLAY_NONE),
                current.get(CONF_OVERLAY_URL, ""),
                current.get(CONF_OVERLAY_LAYERS, ""),
            )
        )
        return self.async_show_form(step_id="init", data_schema=schema, errors=errors)
