"""Read zones from GeoJSON or KML files, and write GeoJSON.

Only polygons are taken; points and lines are skipped with a note. The XML
reader refuses DTDs/entities, so a malicious KML file cannot blow up memory
or reach out to other files.
"""

from __future__ import annotations

from dataclasses import dataclass, field
import json
from typing import Any
from xml.etree import ElementTree as ET

from .geometry import Shape, ShapeError
from .store import Zone

MAX_IMPORT_BYTES = 2_000_000
MAX_IMPORT_ZONES = 100


class ZoneFileError(ValueError):
    """The whole file cannot be used; the message is meant for humans."""


@dataclass(slots=True)
class ImportResult:
    """Zones that can be added, and why others were skipped."""

    zones: list[dict[str, Any]] = field(default_factory=list)
    skipped: list[dict[str, str]] = field(default_factory=list)

    def add(self, name: str, outer: list[list[float]], holes: list[list[list[float]]]) -> None:
        """Validate and keep one polygon."""
        if len(self.zones) >= MAX_IMPORT_ZONES:
            self.skipped.append({"name": name, "reason": f"Mehr als {MAX_IMPORT_ZONES} Zonen."})
            return
        try:
            shape = Shape.from_points(outer, holes)
        except ShapeError as err:
            self.skipped.append({"name": name, "reason": str(err)})
            return
        self.zones.append(
            {
                "name": name[:50] or "Zone",
                "outer": [list(p) for p in shape.outer],
                "holes": [[list(p) for p in h] for h in shape.holes],
                "area_m2": round(shape.area_m2),
            }
        )


def parse(text: str, filename: str = "") -> ImportResult:
    """Detect the format and read all polygons."""
    if len(text.encode()) > MAX_IMPORT_BYTES:
        raise ZoneFileError("Die Datei ist zu groß (höchstens 2 MB).")
    stripped = text.lstrip()
    if stripped.startswith("<") or filename.lower().endswith(".kml"):
        result = _parse_kml(stripped)
    else:
        result = _parse_geojson(stripped)
    if not result.zones and not result.skipped:
        raise ZoneFileError("In der Datei wurden keine Flächen gefunden.")
    return result


def _lonlat_ring(ring: Any) -> list[list[float]]:
    if not isinstance(ring, list):
        raise TypeError
    return [[float(p[1]), float(p[0])] for p in ring]


def _parse_geojson(text: str) -> ImportResult:
    try:
        data = json.loads(text)
    except ValueError as err:
        raise ZoneFileError("Die Datei ist weder gültiges GeoJSON noch KML.") from err

    result = ImportResult()
    if isinstance(data, dict) and data.get("type") == "FeatureCollection":
        features = data.get("features") or []
    elif isinstance(data, dict) and data.get("type") == "Feature":
        features = [data]
    elif isinstance(data, dict) and "coordinates" in data:
        features = [{"type": "Feature", "properties": {}, "geometry": data}]
    else:
        raise ZoneFileError("Die Datei ist weder gültiges GeoJSON noch KML.")

    for index, feature in enumerate(features, start=1):
        if not isinstance(feature, dict):
            continue
        props = feature.get("properties") or {}
        name = str(props.get("name") or props.get("title") or props.get("Name") or f"Zone {index}")
        geometry = feature.get("geometry") or {}
        kind = geometry.get("type")
        if kind == "Polygon":
            polygons = [geometry.get("coordinates")]
        elif kind == "MultiPolygon":
            polygons = geometry.get("coordinates") or []
        else:
            result.skipped.append({"name": name, "reason": "Keine Fläche (nur Punkt oder Linie)."})
            continue
        for part, rings in enumerate(polygons, start=1):
            part_name = name if len(polygons) == 1 else f"{name} {part}"
            try:
                outer = _lonlat_ring(rings[0])
                holes = [_lonlat_ring(r) for r in rings[1:]]
            except (TypeError, IndexError, ValueError):
                result.skipped.append({"name": part_name, "reason": "Koordinaten sind ungültig."})
                continue
            result.add(part_name, outer, holes)
    return result


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _child(element: ET.Element, name: str) -> ET.Element | None:
    return next((c for c in element if _local(c.tag) == name), None)


def _kml_ring(element: ET.Element | None) -> list[list[float]]:
    coords = None
    if element is not None:
        coords = next((e for e in element.iter() if _local(e.tag) == "coordinates"), None)
    if coords is None or not (coords.text or "").strip():
        raise ValueError
    points = []
    for chunk in coords.text.split():
        lon, lat, *_ = chunk.split(",")
        points.append([float(lat), float(lon)])
    return points


def _parse_kml(text: str) -> ImportResult:
    upper = text[:4096].upper()
    if "<!DOCTYPE" in upper or "<!ENTITY" in upper:
        raise ZoneFileError("Die KML-Datei enthält nicht erlaubte Bestandteile (DTD).")
    try:
        root = ET.fromstring(text)
    except ET.ParseError as err:
        raise ZoneFileError("Die KML-Datei ist beschädigt.") from err

    result = ImportResult()
    for index, placemark in enumerate(
        (e for e in root.iter() if _local(e.tag) == "Placemark"), start=1
    ):
        name_el = _child(placemark, "name")
        name = (name_el.text or "").strip() if name_el is not None else ""
        name = name or f"Zone {index}"
        polygons = [e for e in placemark.iter() if _local(e.tag) == "Polygon"]
        if not polygons:
            result.skipped.append({"name": name, "reason": "Keine Fläche (nur Punkt oder Linie)."})
            continue
        for part, polygon in enumerate(polygons, start=1):
            part_name = name if len(polygons) == 1 else f"{name} {part}"
            try:
                outer = _kml_ring(_child(polygon, "outerBoundaryIs"))
                holes = [_kml_ring(c) for c in polygon if _local(c.tag) == "innerBoundaryIs"]
            except ValueError:
                result.skipped.append({"name": part_name, "reason": "Koordinaten sind ungültig."})
                continue
            result.add(part_name, outer, holes)
    return result


def to_geojson(zones: list[Zone]) -> dict[str, Any]:
    """All zones as a GeoJSON FeatureCollection (closed rings, lon/lat)."""

    def ring(points: list[list[float]]) -> list[list[float]]:
        coords = [[p[1], p[0]] for p in points]
        return [*coords, coords[0]]

    return {
        "type": "FeatureCollection",
        "features": [
            {
                "type": "Feature",
                "properties": {
                    "name": zone.name,
                    "color": zone.color,
                    "icon": zone.icon,
                    "tolerance": zone.tolerance,
                },
                "geometry": {
                    "type": "Polygon",
                    "coordinates": [ring(zone.outer), *(ring(h) for h in zone.holes)],
                },
            }
            for zone in zones
        ],
    }
