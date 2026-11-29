"""Free map layers with cadastral parcel boundaries, by country and region.

Only services that are free to use (open data, no login, no key) and that
offer the web map projection (EPSG:3857) are listed. Every entry was checked
against the service's own capabilities document; see the comments.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Overlay:
    """One WMS layer that can be shown on top of the map."""

    name: str  # region name in the local language, shown in the selection
    url: str
    layers: str
    # Shown in the map corner. {year} becomes the current year, because several
    # licences ask for the year the data was obtained.
    attribution: str
    min_zoom: int = 0
    version: str = "1.3.0"


# country code -> region key -> layer. A country with one entry is chosen
# directly, without asking for a region.
OVERLAYS: dict[str, dict[str, Overlay]] = {
    "de": {
        # LGL Baden-Württemberg, WMS ALKIS Basis. Free use under dl-de/by-2-0,
        # EPSG:3857, scale 1:100 to 1:50,000 (checked 29.11.2026).
        "bw": Overlay(
            name="Baden-Württemberg",
            url="https://owsproxy.lgl-bw.de/owsproxy/ows/WMS_LGL-BW_ALKIS_Basis_Vertrieb",
            layers="nora:ALKIS_Basis_Vertrieb",
            attribution=(
                'LGL-BW ({year}) <a href="https://www.govdata.de/dl-de/by-2-0">'
                "Datenlizenz Deutschland - Namensnennung - Version 2.0</a>, www.lgl-bw.de"
            ),
            min_zoom=14,
        ),
    },
}

# Older settings stored the layer under another key.
LEGACY_KEYS = {"bw_alkis": "de/bw"}


def get_overlay(key: str) -> Overlay | None:
    """Return the layer stored as "<country>/<region>", or None."""
    key = LEGACY_KEYS.get(key, key)
    country, _, region = key.partition("/")
    return OVERLAYS.get(country, {}).get(region)
