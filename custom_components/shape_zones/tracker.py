"""Decide who is in which zone, and explain why.

Nothing here polls. We only react when Home Assistant reports a new state
for one of the followed people/devices, or when a zone is changed.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field

from homeassistant.const import ATTR_GPS_ACCURACY, ATTR_LATITUDE, ATTR_LONGITUDE
from homeassistant.core import CALLBACK_TYPE, Event, EventStateChangedData, HomeAssistant, callback
from homeassistant.helpers.event import async_track_state_change_event

from .arrival import ArrivalWatcher
from .const import EVENT_ENTER, EVENT_LEAVE
from .store import Zone, ZoneStore

# Stable codes for automations, plus texts in German and English.
REASONS: dict[str, tuple[str, str]] = {
    "inside": (
        "In „{zone}“, {distance} m vom Rand entfernt.",
        "In “{zone}”, {distance} m from the edge.",
    ),
    "inside_tolerance": (
        "Noch in „{zone}“: {distance} m draußen, "
        "aber innerhalb des Toleranz-Rands von {tolerance} m.",
        "Still in “{zone}”: {distance} m outside, but within the {tolerance} m margin.",
    ),
    "outside": (
        "In keiner Zone. Nächste Zone „{zone}“ ist {distance} m entfernt.",
        "Not in any zone. Nearest zone “{zone}” is {distance} m away.",
    ),
    "no_zones": ("Es gibt noch keine Zonen.", "There are no zones yet."),
    "no_position": (
        "Unverändert: Es wird keine GPS-Position gemeldet (z. B. nur WLAN-Anwesenheit).",
        "Unchanged: no GPS position is reported (e.g. Wi-Fi presence only).",
    ),
    "inaccurate": (
        "Unverändert: Die Position ist mit {accuracy} m zu ungenau (Grenze {limit} m).",
        "Unchanged: the position is too inaccurate at {accuracy} m (limit {limit} m).",
    ),
}


@dataclass(slots=True)
class TrackerState:
    """What we currently know about one person or device."""

    entity_id: str
    zones: set[str] = field(default_factory=set)
    reason_code: str = "no_position"
    reason_values: dict[str, object] = field(default_factory=dict)
    distance: float | None = None


class ZoneTracker:
    """Keeps zone membership up to date and fires enter/leave events."""

    def __init__(
        self,
        hass: HomeAssistant,
        store: ZoneStore,
        trackers: list[str],
        max_accuracy: int,
        arrival: ArrivalWatcher | None = None,
    ) -> None:
        """Prepare the tracker; call ``async_start`` to begin."""
        self.hass = hass
        self.arrival = arrival
        self.store = store
        self.max_accuracy = max_accuracy
        self.states: dict[str, TrackerState] = {t: TrackerState(t) for t in trackers}
        self._listeners: list[Callable[[], None]] = []
        self._unsubs: list[CALLBACK_TYPE] = []

    @callback
    def async_start(self) -> None:
        """Evaluate everybody once, then listen for changes."""
        for entity_id in self.states:
            self._evaluate(entity_id, fire_events=False)
        self._unsubs.append(
            async_track_state_change_event(self.hass, list(self.states), self._state_changed)
        )
        self._unsubs.append(self.store.async_add_listener(self._zones_changed))

    @callback
    def async_stop(self) -> None:
        """Stop listening."""
        while self._unsubs:
            self._unsubs.pop()()
        if self.arrival:
            self.arrival.async_stop()

    @callback
    def async_add_listener(self, listener: Callable[[], None]) -> CALLBACK_TYPE:
        """Call ``listener`` whenever membership or reasons change."""
        self._listeners.append(listener)
        return lambda: self._listeners.remove(listener)

    def people_in(self, zone_id: str) -> list[str]:
        """Entity ids currently inside a zone."""
        return sorted(e for e, s in self.states.items() if zone_id in s.zones)

    def reason(self, entity_id: str) -> str:
        """Plain-language explanation in the user's language."""
        state = self.states[entity_id]
        german, english = REASONS[state.reason_code]
        text = german if (self.hass.config.language or "en").startswith("de") else english
        return text.format(**state.reason_values)

    def current_zone(self, entity_id: str) -> Zone | None:
        """The smallest zone the person is in (most specific), if any."""
        zones = [z for z in (self.store.get(i) for i in self.states[entity_id].zones) if z]
        return min(zones, key=lambda z: z.shape.area_m2, default=None)

    @callback
    def _state_changed(self, event: Event[EventStateChangedData]) -> None:
        self._evaluate(event.data["entity_id"], fire_events=True, moved=True)
        self._notify()

    @callback
    def _zones_changed(self) -> None:
        # Forget zones that were deleted, then re-check everybody.
        existing = {z.id for z in self.store.zones}
        for state in self.states.values():
            state.zones &= existing
        for entity_id in self.states:
            self._evaluate(entity_id, fire_events=True)
        self._notify()

    @callback
    def _notify(self) -> None:
        for listener in list(self._listeners):
            listener()

    @callback
    def _evaluate(self, entity_id: str, fire_events: bool, moved: bool = False) -> None:
        tracker = self.states[entity_id]
        state = self.hass.states.get(entity_id)
        attrs = state.attributes if state else {}
        lat, lon = attrs.get(ATTR_LATITUDE), attrs.get(ATTR_LONGITUDE)
        if not isinstance(lat, int | float) or not isinstance(lon, int | float):
            tracker.reason_code, tracker.reason_values = "no_position", {}
            return
        accuracy = attrs.get(ATTR_GPS_ACCURACY) or 0
        if isinstance(accuracy, int | float) and accuracy > self.max_accuracy:
            tracker.reason_code = "inaccurate"
            tracker.reason_values = {"accuracy": round(accuracy), "limit": self.max_accuracy}
            return

        zones = self.store.zones
        if not zones:
            tracker.zones = set()
            tracker.reason_code, tracker.reason_values, tracker.distance = "no_zones", {}, None
            return

        before = set(tracker.zones)
        now: set[str] = set()
        distances: dict[str, float] = {}
        for zone in zones:
            signed = zone.shape.signed_distance(lat, lon)
            distances[zone.id] = signed
            if signed <= 0 or (zone.id in before and signed <= zone.tolerance):
                now.add(zone.id)
        tracker.zones = now
        if self.arrival:
            # Only a real new position may start asking the phone; drawing
            # or changing a zone never does.
            self.arrival.async_position(entity_id, lat, lon, now, start=moved)

        if now:
            # Several overlapping zones: explain the smallest, most specific one.
            zone = min((z for z in zones if z.id in now), key=lambda z: z.shape.area_m2)
            code = "inside" if distances[zone.id] <= 0 else "inside_tolerance"
        else:
            zone = min(zones, key=lambda z: distances[z.id])
            code = "outside"
        signed = distances[zone.id]
        tracker.distance = round(signed, 1)
        tracker.reason_code = code
        tracker.reason_values = {
            "zone": zone.name,
            "distance": round(abs(signed)),
            "tolerance": round(zone.tolerance),
        }

        if fire_events:
            for zone_id in now - before:
                self._fire(EVENT_ENTER, entity_id, zone_id)
            for zone_id in before - now:
                self._fire(EVENT_LEAVE, entity_id, zone_id)

    @callback
    def _fire(self, event_type: str, entity_id: str, zone_id: str) -> None:
        zone = self.store.get(zone_id)
        self.hass.bus.async_fire(
            event_type,
            {"entity_id": entity_id, "zone_id": zone_id, "zone_name": zone.name if zone else None},
        )
