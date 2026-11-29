"""Storage for the drawn zones.

Zones are kept in Home Assistant's own storage helper. Writing only happens
when a zone is saved in the editor (bundled with a short delay), never on a
position update, which keeps SD cards healthy.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import asdict, dataclass, field
from typing import Any
import uuid

from homeassistant.core import CALLBACK_TYPE, HomeAssistant, callback
from homeassistant.helpers.storage import Store

from .const import DEFAULT_TOLERANCE, DOMAIN
from .geometry import Shape

STORAGE_VERSION = 1
STORAGE_KEY = f"{DOMAIN}.zones"
SAVE_DELAY = 1


@dataclass(slots=True)
class Zone:
    """One drawn zone."""

    id: str
    name: str
    outer: list[list[float]]
    holes: list[list[list[float]]] = field(default_factory=list)
    icon: str = "mdi:vector-polygon"
    color: str = "#03a9f4"
    tolerance: float = DEFAULT_TOLERANCE
    # Ids of the round Home Assistant zones created for this zone (0 to 3).
    wake_zone_ids: list[str] = field(default_factory=list)
    # Ask the phone for its position a few times when somebody arrives
    # near this zone but is not inside yet (see arrival.py).
    request_position: bool = True
    shape: Shape = field(init=False, repr=False, compare=False)

    def __post_init__(self) -> None:
        """Validate the geometry; raises ShapeError with a readable reason."""
        self.shape = Shape.from_points(self.outer, self.holes)

    def as_dict(self) -> dict[str, Any]:
        """Return the zone as plain data (without the computed shape)."""
        data = asdict(self)
        data.pop("shape")
        data["area_m2"] = round(self.shape.area_m2)
        return data


class ZoneStore:
    """Load, change and save zones, and tell listeners about changes."""

    def __init__(self, hass: HomeAssistant) -> None:
        """Create the store."""
        self._store: Store[dict[str, Any]] = Store(hass, STORAGE_VERSION, STORAGE_KEY)
        self._zones: dict[str, Zone] = {}
        self._listeners: list[Callable[[], None]] = []

    async def async_load(self) -> None:
        """Load zones from disk. Broken entries are skipped, not fatal."""
        data = await self._store.async_load() or {}
        for raw in data.get("zones", []):
            # Up to 0.2: a single circle was stored as "wake_zone_id".
            if "wake_zone_id" in raw:
                old = raw.pop("wake_zone_id")
                raw.setdefault("wake_zone_ids", [old] if old else [])
            try:
                zone = Zone(**raw)
            except (TypeError, ValueError):
                continue
            self._zones[zone.id] = zone

    @property
    def zones(self) -> list[Zone]:
        """All zones, sorted by name."""
        return sorted(self._zones.values(), key=lambda z: z.name.casefold())

    def get(self, zone_id: str) -> Zone | None:
        """Return one zone."""
        return self._zones.get(zone_id)

    @callback
    def async_create(self, **values: Any) -> Zone:
        """Add a new zone."""
        zone = Zone(id=uuid.uuid4().hex, **values)
        self._zones[zone.id] = zone
        self._changed()
        return zone

    @callback
    def async_update(self, zone_id: str, **values: Any) -> Zone:
        """Change an existing zone. Raises KeyError if it does not exist."""
        current = self._zones[zone_id].as_dict()
        current.pop("area_m2")
        current.update(values)
        zone = Zone(**current)
        self._zones[zone_id] = zone
        self._changed()
        return zone

    @callback
    def async_delete(self, zone_id: str) -> None:
        """Remove a zone. Raises KeyError if it does not exist."""
        del self._zones[zone_id]
        self._changed()

    @callback
    def async_add_listener(self, listener: Callable[[], None]) -> CALLBACK_TYPE:
        """Call ``listener`` after every change; returns a function to stop."""
        self._listeners.append(listener)
        return lambda: self._listeners.remove(listener)

    async def async_flush(self) -> None:
        """Write pending changes now (used when the integration is unloaded)."""
        await self._store.async_save(self._data_to_save())

    async def async_remove(self) -> None:
        """Delete all zones and the file (used when the integration is deleted)."""
        self._zones.clear()
        await self._store.async_remove()

    @callback
    def _changed(self) -> None:
        self._store.async_delay_save(self._data_to_save, SAVE_DELAY)
        for listener in list(self._listeners):
            listener()

    @callback
    def _data_to_save(self) -> dict[str, Any]:
        zones = []
        for zone in self._zones.values():
            data = zone.as_dict()
            data.pop("area_m2")
            zones.append(data)
        return {"zones": zones}
