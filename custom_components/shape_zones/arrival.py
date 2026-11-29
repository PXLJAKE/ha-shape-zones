"""Ask the phone for its position a few times when somebody arrives.

Phones only report on their own every few minutes (an iPhone roughly every
15 minutes, sometimes only after hours). When somebody enters the wake-up
circle around a zone, the phone reports once, usually while still outside
the shape. So that the arrival is noticed quickly, Shape Zones then asks the
Home Assistant app for a fresh position 30, 60 and 120 seconds later.

It stops early as soon as the person is inside a zone that has "ask for the
position" switched on, or has left the circles again. It happens at most
once per arrival and person, however many zones overlap.

Asking uses the companion app's ``request_location_update`` notification
command. It is a silent push message, works on iPhone and Android and costs
hardly any battery.
"""

from __future__ import annotations

from collections.abc import Callable
import logging

from homeassistant.core import CALLBACK_TYPE, HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.event import async_call_later
from homeassistant.util import slugify

from . import wake_zone
from .store import ZoneStore

_LOGGER = logging.getLogger(__name__)

# Seconds after entering a wake-up circle at which the phone is asked again.
REQUEST_DELAYS = (30, 60, 120)
REQUEST_MESSAGE = "request_location_update"
MOBILE_APP = "mobile_app"
NOTIFY = "notify"


def notify_services(hass: HomeAssistant, entity_id: str) -> list[str]:
    """Names of the companion app notify services behind a person or tracker."""
    trackers = [entity_id]
    if entity_id.startswith("person.") and (state := hass.states.get(entity_id)):
        trackers = list(state.attributes.get("device_trackers", []))
    registry = er.async_get(hass)
    services: list[str] = []
    for tracker in trackers:
        entry = registry.async_get(tracker)
        if entry is None or entry.platform != MOBILE_APP or not entry.config_entry_id:
            continue
        config_entry = hass.config_entries.async_get_entry(entry.config_entry_id)
        if config_entry is None:
            continue
        name = f"{MOBILE_APP}_{slugify(config_entry.data.get('device_name', ''))}"
        if hass.services.has_service(NOTIFY, name) and name not in services:
            services.append(name)
    return services


async def async_request_position(hass: HomeAssistant, entity_id: str) -> int:
    """Ask the phones of a person or tracker for a fresh position.

    Returns how many phones were asked.
    """
    services = notify_services(hass, entity_id)
    for service in services:
        await hass.services.async_call(NOTIFY, service, {"message": REQUEST_MESSAGE})
    if not services:
        _LOGGER.debug("No Home Assistant app found for %s, cannot ask for a position", entity_id)
    return len(services)


class ArrivalWatcher:
    """Starts the short burst of position requests when somebody arrives."""

    def __init__(self, hass: HomeAssistant, store: ZoneStore) -> None:
        """Prepare the watcher."""
        self.hass = hass
        self.store = store
        # Whether somebody was near or inside a zone at the last position.
        self._nearby: dict[str, bool] = {}
        self._timers: dict[str, list[CALLBACK_TYPE]] = {}

    @callback
    def async_position(
        self, entity_id: str, lat: float, lon: float, inside: set[str], start: bool = True
    ) -> None:
        """Look at a new position; ``inside`` holds the ids of zones it is in."""
        zones = [z for z in self.store.zones if z.request_position]
        if any(z.id in inside for z in zones):
            self._nearby[entity_id] = True
            self._cancel(entity_id)
            return
        near = any(wake_zone.near(z, lat, lon) for z in zones)
        was_nearby = self._nearby.get(entity_id, False)
        self._nearby[entity_id] = near
        if not near:
            self._cancel(entity_id)
        elif start and not was_nearby:
            self._start(entity_id)

    @callback
    def _start(self, entity_id: str) -> None:
        self._cancel(entity_id)
        timers: list[CALLBACK_TYPE] = []
        for number, delay in enumerate(REQUEST_DELAYS, start=1):
            timers.append(async_call_later(self.hass, delay, self._make_request(entity_id, number)))
        self._timers[entity_id] = timers

    def _make_request(self, entity_id: str, number: int) -> Callable[[object], None]:
        @callback
        def _request(_now: object) -> None:
            if number == len(REQUEST_DELAYS):
                self._timers.pop(entity_id, None)
            self.hass.async_create_task(async_request_position(self.hass, entity_id))

        return _request

    @callback
    def _cancel(self, entity_id: str) -> None:
        for cancel in self._timers.pop(entity_id, []):
            cancel()

    @callback
    def async_stop(self) -> None:
        """Cancel everything (on unload)."""
        for entity_id in list(self._timers):
            self._cancel(entity_id)
