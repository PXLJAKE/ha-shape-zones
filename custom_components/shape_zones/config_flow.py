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
    CONF_WAKE_ZONE,
    DEFAULT_MAX_ACCURACY,
    DEFAULT_SIDEBAR,
    DEFAULT_WAKE_ZONE,
    DOMAIN,
    MAX_MAX_ACCURACY,
    MIN_MAX_ACCURACY,
    OVERLAY_CUSTOM,
    OVERLAY_NONE,
    TRACKER_DOMAINS,
)
from .overlays import LEGACY_KEYS, OVERLAYS


def _schema(
    trackers: list[str], max_accuracy: int, sidebar: bool, wake: bool = DEFAULT_WAKE_ZONE
) -> vol.Schema:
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
            vol.Required(CONF_WAKE_ZONE, default=wake): selector.BooleanSelector(),
        }
    )


CONF_OVERLAY_COUNTRY = "overlay_country"
CONF_OVERLAY_REGION = "overlay_region"


def _country_of(overlay: str) -> str:
    """The country part of a stored layer key, or none/custom."""
    overlay = LEGACY_KEYS.get(overlay, overlay)
    if overlay in (OVERLAY_NONE, OVERLAY_CUSTOM):
        return overlay
    country = overlay.partition("/")[0]
    return country if country in OVERLAYS else OVERLAY_NONE


def _country_selector() -> selector.SelectSelector:
    return selector.SelectSelector(
        selector.SelectSelectorConfig(
            options=[OVERLAY_NONE, *sorted(OVERLAYS), OVERLAY_CUSTOM],
            translation_key=CONF_OVERLAY_COUNTRY,
            mode=selector.SelectSelectorMode.DROPDOWN,
        )
    )


def _clean(user_input: dict[str, Any]) -> dict[str, Any]:
    """Normalise the form values (numbers come back as float)."""
    return {
        CONF_TRACKERS: list(dict.fromkeys(user_input[CONF_TRACKERS])),
        CONF_MAX_ACCURACY: int(user_input[CONF_MAX_ACCURACY]),
        CONF_SIDEBAR: bool(user_input.get(CONF_SIDEBAR, DEFAULT_SIDEBAR)),
        CONF_WAKE_ZONE: bool(user_input.get(CONF_WAKE_ZONE, DEFAULT_WAKE_ZONE)),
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
    """Change the settings later.

    The extra map layer is chosen in steps: first the country, then (where a
    country has several) the region, or an own WMS address.
    """

    def __init__(self) -> None:
        """Remember the first page while the layer is being chosen."""
        self._data: dict[str, Any] = {}

    @property
    def _current(self) -> dict[str, Any]:
        return {**self.config_entry.data, **self.config_entry.options}

    def _finish(self, overlay: str, url: str = "", layers: str = "") -> ConfigFlowResult:
        return self.async_create_entry(
            data={
                **self._data,
                CONF_OVERLAY: overlay,
                CONF_OVERLAY_URL: url,
                CONF_OVERLAY_LAYERS: layers,
            }
        )

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Show the same form as during setup, plus the country for the extra layer."""
        errors: dict[str, str] = {}
        current = self._current
        country = _country_of(current.get(CONF_OVERLAY, OVERLAY_NONE))
        if user_input is not None:
            self._data = _clean(user_input)
            country = user_input.get(CONF_OVERLAY_COUNTRY, OVERLAY_NONE)
            if not self._data[CONF_TRACKERS]:
                errors[CONF_TRACKERS] = "no_trackers"
            elif country == OVERLAY_CUSTOM:
                return await self.async_step_overlay_custom()
            elif country in OVERLAYS:
                regions = OVERLAYS[country]
                if len(regions) == 1:
                    return self._finish(f"{country}/{next(iter(regions))}")
                self._country = country
                return await self.async_step_overlay_region()
            else:
                return self._finish(OVERLAY_NONE)
            current = {**current, **user_input}

        schema = _schema(
            current.get(CONF_TRACKERS, []),
            int(current.get(CONF_MAX_ACCURACY, DEFAULT_MAX_ACCURACY)),
            bool(current.get(CONF_SIDEBAR, DEFAULT_SIDEBAR)),
            bool(current.get(CONF_WAKE_ZONE, DEFAULT_WAKE_ZONE)),
        ).extend({vol.Required(CONF_OVERLAY_COUNTRY, default=country): _country_selector()})
        return self.async_show_form(step_id="init", data_schema=schema, errors=errors)

    async def async_step_overlay_region(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Pick the region (e.g. the German state) whose parcel map is shown."""
        regions = OVERLAYS[self._country]
        if user_input is not None:
            return self._finish(f"{self._country}/{user_input[CONF_OVERLAY_REGION]}")

        stored = LEGACY_KEYS.get(self._current.get(CONF_OVERLAY, ""), "")
        stored = stored or self._current.get(CONF_OVERLAY, "")
        region = stored.partition("/")[2] if stored.startswith(f"{self._country}/") else ""
        options = [
            selector.SelectOptionDict(value=key, label=layer.name)
            for key, layer in sorted(regions.items(), key=lambda item: item[1].name)
        ]
        schema = vol.Schema(
            {
                vol.Required(
                    CONF_OVERLAY_REGION, default=region or options[0]["value"]
                ): selector.SelectSelector(
                    selector.SelectSelectorConfig(
                        options=options, mode=selector.SelectSelectorMode.DROPDOWN
                    )
                )
            }
        )
        return self.async_show_form(step_id="overlay_region", data_schema=schema)

    async def async_step_overlay_custom(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Enter the address and layer names of an own WMS service."""
        errors: dict[str, str] = {}
        current = self._current
        url = current.get(CONF_OVERLAY_URL, "")
        layers = current.get(CONF_OVERLAY_LAYERS, "")
        if user_input is not None:
            url = (user_input.get(CONF_OVERLAY_URL) or "").strip()
            layers = (user_input.get(CONF_OVERLAY_LAYERS) or "").strip()
            if url.startswith(("https://", "http://")) and layers:
                return self._finish(OVERLAY_CUSTOM, url, layers)
            errors["base"] = "overlay_incomplete"

        schema = vol.Schema(
            {
                vol.Required(CONF_OVERLAY_URL, description={"suggested_value": url}): (
                    selector.TextSelector(
                        selector.TextSelectorConfig(type=selector.TextSelectorType.URL)
                    )
                ),
                vol.Required(CONF_OVERLAY_LAYERS, description={"suggested_value": layers}): (
                    selector.TextSelector()
                ),
            }
        )
        return self.async_show_form(step_id="overlay_custom", data_schema=schema, errors=errors)
