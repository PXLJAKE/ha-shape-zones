"""Tests for reading GeoJSON/KML and writing GeoJSON."""

from __future__ import annotations

import json

import pytest

from custom_components.shape_zones.importer import ZoneFileError, parse, to_geojson
from custom_components.shape_zones.store import Zone

RING_LONLAT = [[9.1, 48.7], [9.102, 48.7], [9.102, 48.701], [9.1, 48.701], [9.1, 48.7]]
HOLE_LONLAT = [[9.1005, 48.7002], [9.101, 48.7002], [9.101, 48.7006], [9.1005, 48.7002]]


def test_geojson_feature_collection() -> None:
    """Polygons, multipolygons and holes are read; points are skipped with a reason."""
    data = {
        "type": "FeatureCollection",
        "features": [
            {
                "type": "Feature",
                "properties": {"name": "Hof"},
                "geometry": {"type": "Polygon", "coordinates": [RING_LONLAT, HOLE_LONLAT]},
            },
            {
                "type": "Feature",
                "properties": {"title": "Wald"},
                "geometry": {"type": "MultiPolygon", "coordinates": [[RING_LONLAT], [RING_LONLAT]]},
            },
            {
                "type": "Feature",
                "properties": {},
                "geometry": {"type": "Point", "coordinates": [9.1, 48.7]},
            },
            {
                "type": "Feature",
                "properties": {},
                "geometry": {"type": "Polygon", "coordinates": [RING_LONLAT[:2]]},
            },
            {
                "type": "Feature",
                "properties": {},
                "geometry": {"type": "Polygon", "coordinates": [[["x"]]]},
            },
            {
                "type": "Feature",
                "properties": {},
                "geometry": {"type": "Polygon", "coordinates": ["abc"]},
            },
            "nonsense",
        ],
    }
    result = parse(json.dumps(data))
    assert [z["name"] for z in result.zones] == ["Hof", "Wald 1", "Wald 2"]
    hof = result.zones[0]
    assert hof["outer"][0] == [48.7, 9.1]  # turned into lat/lon
    assert len(hof["outer"]) == 4  # closing point removed
    assert len(hof["holes"]) == 1
    assert [s["name"] for s in result.skipped] == ["Zone 3", "Zone 4", "Zone 5", "Zone 6"]
    assert "Punkt" in result.skipped[0]["reason"]


def test_geojson_single_feature_and_bare_geometry() -> None:
    """A single Feature or a bare geometry also works."""
    feature = {
        "type": "Feature",
        "properties": None,
        "geometry": {"type": "Polygon", "coordinates": [RING_LONLAT]},
    }
    assert parse(json.dumps(feature)).zones[0]["name"] == "Zone 1"
    bare = {"type": "Polygon", "coordinates": [RING_LONLAT]}
    assert len(parse(json.dumps(bare)).zones) == 1


KML = """<?xml version="1.0" encoding="UTF-8"?>
<kml xmlns="http://www.opengis.net/kml/2.2"><Document>
<Placemark><name>Grundstück</name><Polygon>
 <outerBoundaryIs><LinearRing><coordinates>
  9.1,48.7,0 9.102,48.7,0 9.102,48.701,0 9.1,48.701,0 9.1,48.7,0
 </coordinates></LinearRing></outerBoundaryIs>
 <innerBoundaryIs><LinearRing><coordinates>
  9.1005,48.7002 9.101,48.7002 9.101,48.7006 9.1005,48.7002
 </coordinates></LinearRing></innerBoundaryIs>
</Polygon></Placemark>
<Placemark><name>Briefkasten</name><Point><coordinates>9.1,48.7</coordinates></Point></Placemark>
<Placemark><MultiGeometry>
 <Polygon><outerBoundaryIs><LinearRing><coordinates>9.1,48.7 9.102,48.7 9.102,48.701</coordinates></LinearRing></outerBoundaryIs></Polygon>
 <Polygon><outerBoundaryIs><LinearRing><coordinates> </coordinates></LinearRing></outerBoundaryIs></Polygon>
</MultiGeometry></Placemark>
</Document></kml>"""


def test_kml() -> None:
    """KML from Google My Maps / Google Earth is read, including holes."""
    result = parse(KML, "zonen.kml")
    assert [z["name"] for z in result.zones] == ["Grundstück", "Zone 3 1"]
    assert result.zones[0]["outer"][0] == [48.7, 9.1]
    assert len(result.zones[0]["holes"]) == 1
    assert {s["name"] for s in result.skipped} == {"Briefkasten", "Zone 3 2"}


@pytest.mark.parametrize(
    "text",
    [
        "not json",
        json.dumps({"foo": 1}),
        json.dumps({"type": "FeatureCollection", "features": []}),
        "<kml><broken",
        '<?xml version="1.0"?><!DOCTYPE kml [<!ENTITY a "aaaa">]><kml>&a;</kml>',
        "x" * 2_000_001,
    ],
)
def test_unusable_files(text: str) -> None:
    """Broken, empty, oversized or DTD-containing files are refused with a message."""
    with pytest.raises(ZoneFileError) as err:
        parse(text)
    assert str(err.value)


def test_too_many_zones() -> None:
    """Huge collections are capped to protect small devices."""
    feature = {
        "type": "Feature",
        "properties": {},
        "geometry": {"type": "Polygon", "coordinates": [RING_LONLAT]},
    }
    result = parse(json.dumps({"type": "FeatureCollection", "features": [feature] * 105}))
    assert len(result.zones) == 100
    assert len(result.skipped) == 5


def test_export_roundtrip() -> None:
    """Exported GeoJSON can be imported again unchanged."""
    zone = Zone(id="a", name="Hof", outer=[[48.7, 9.1], [48.7, 9.102], [48.701, 9.102]], holes=[])
    exported = to_geojson([zone])
    ring = exported["features"][0]["geometry"]["coordinates"][0]
    assert ring[0] == ring[-1]
    again = parse(json.dumps(exported)).zones[0]
    assert again["name"] == "Hof"
    assert again["outer"] == zone.outer
