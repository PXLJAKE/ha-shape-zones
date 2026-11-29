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
    styles: str = ""


DL_BY = '<a href="https://www.govdata.de/dl-de/by-2-0">dl-de/by-2-0</a>'

# country code -> region key -> layer. A country with one entry is chosen
# directly, without asking for a region.
OVERLAYS: dict[str, dict[str, Overlay]] = {
    # Germany: one service per state (cadastre is a state matter). Not yet
    # included because no free service could be confirmed (29.11.2026):
    # Hessen, Thüringen, Mecklenburg-Vorpommern, Schleswig-Holstein.
    # min_zoom follows each service's own scale limit, so no empty tiles are
    # requested when zoomed out.
    "de": {
        # LGL Baden-Württemberg, WMS ALKIS Basis. dl-de/by-2-0, 1:100-1:50,000.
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
        # Berlin "ALKIS Berlin Flurstücke", parcels only. dl-de/zero-2-0.
        "be": Overlay(
            name="Berlin",
            url="https://gdi.berlin.de/services/wms/alkis_flurstuecke",
            layers="flurstuecke",
            attribution="Geoportal Berlin / ALKIS Berlin, dl-de/zero-2-0",
            min_zoom=15,
        ),
        # LGB Brandenburg "WMS BB ALKIS", parcel layer only. dl-de/by-2-0, up to 1:10,000.
        "bb": Overlay(
            name="Brandenburg",
            url="https://isk.geobasis-bb.de/ows/alkis_wms",
            layers="adv_alkis_flurstuecke",
            attribution=f"&copy; GeoBasis-DE/LGB, {DL_BY}",
            min_zoom=16,
        ),
        # GeoSN "Flurstuecke und Gemarkungen": boundaries + numbers. dl-de/by-2-0.
        "sn": Overlay(
            name="Sachsen",
            url="https://geodienste.sachsen.de/wms_geosn_flurstuecke/guest",
            layers="Flurstueck,Flurstuecksnummer",
            attribution=f"Landesamt für Geobasisinformation Sachsen (GeoSN), {DL_BY}",
            min_zoom=15,
        ),
        # LVermGeo "INSPIRE-WMS ST Flurstücke/Grundstücke ALKIS", outlines only.
        # dl-de/by-2-0 (listed as INSPIRE WMS Open Data), up to 1:20,000.
        "st": Overlay(
            name="Sachsen-Anhalt",
            url="https://geodatenportal.sachsen-anhalt.de/ows_INSPIRE_LVermGeo_ALKIS_CP_WMS",
            layers="CP.CadastralParcel",
            styles="CP.CadastralParcel.OutlinesOnly",
            attribution=f"&copy; GeoBasis-DE / LVermGeo ST, {DL_BY}",
            min_zoom=15,
        ),
        # Geobasis NRW "WMS NW ALKIS GRAU", parcel layer. dl-de/zero-2-0, up to 1:5,501.
        "nw": Overlay(
            name="Nordrhein-Westfalen",
            url="https://www.wms.nrw.de/geobasis/wms_nw_alkis_grau",
            layers="adv_alkis_flurstuecke",
            attribution="Geobasis NRW, dl-de/zero-2-0",
            min_zoom=17,
        ),
        # LDBV "WMS BY ALKIS-Parzellarkarte", black outlines only. CC BY 4.0, up to 1:5,000.
        "by": Overlay(
            name="Bayern",
            url="https://geoservices.bayern.de/od/wms/alkis/v1/parzellarkarte",
            layers="by_alkis_parzellarkarte_umr_schwarz",
            attribution=(
                'Bayerische Vermessungsverwaltung - www.geodaten.bayern.de, <a href="https://'
                'creativecommons.org/licenses/by/4.0/deed.de">CC BY 4.0</a>'
            ),
            min_zoom=17,
        ),
        # LGLN "WMS NI ALKIS" (full map, yellow style). CC BY 4.0, up to 1:5,000.
        "ni": Overlay(
            name="Niedersachsen",
            url="https://opendata.lgln.niedersachsen.de/doorman/noauth/alkis_wms",
            layers="ALKIS",
            styles="Gelb",
            attribution=(
                'LGLN ({year}) <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>'
            ),
            min_zoom=17,
        ),
        # LVermGeo "Liegenschaften RP", parcel layer. dl-de/by-2-0, up to 1:7,500.
        "rp": Overlay(
            name="Rheinland-Pfalz",
            url="https://geo5.service24.rlp.de/wms/liegenschaften_rp.fcgi",
            layers="Flurstueck",
            attribution=f"&copy; GeoBasis-DE / LVermGeoRP{{year}}, {DL_BY}",
            min_zoom=17,
        ),
        # LVGL "INSPIRE-WMS SL Flurstücke", boundaries only. dl-de/by-2-0, up to 1:9,500.
        "sl": Overlay(
            name="Saarland",
            url="https://geoportal.saarland.de/gdi-sl/inspirewms_Flurstuecke_Grundstuecke_ALKIS",
            layers="CP.CadastralParcel",
            styles="CP.CadastralParcel.BoundariesOnly",
            attribution=f"&copy; GeoBasis DE/LVGL-SL ({{year}}), {DL_BY}",
            min_zoom=16,
        ),
        # GeoInformation Bremen "WMS ALKIS - Flurstücke Land Bremen". CC BY 4.0.
        "hb": Overlay(
            name="Bremen",
            url="https://geodienste.bremen.de/wms_flurstuecke",
            layers="flurstuecke",
            attribution=(
                'Landesamt GeoInformation Bremen, <a href="https://creativecommons.org/'
                'licenses/by/4.0/">CC BY 4.0</a>'
            ),
            min_zoom=15,
        ),
        # LGV "WMS INSPIRE HH Flurstücke". dl-de/by-2-0.
        "hh": Overlay(
            name="Hamburg",
            url="https://geodienste.hamburg.de/HH_WMS_INSPIRE_Flurstuecke",
            layers="CP.CadastralParcel",
            attribution=(
                "Freie und Hansestadt Hamburg, Landesbetrieb Geoinformation und Vermessung, "
                f"{DL_BY}"
            ),
            min_zoom=15,
        ),
    },
    # Austria: BEV cadastral map (DKM), parcels. CC BY 4.0.
    "at": {
        "all": Overlay(
            name="Österreich",
            url="https://data.bev.gv.at/geoserver/BEVdataKAT/ows",
            layers="DKM_GST",
            attribution=(
                '&copy; BEV <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>'
            ),
            min_zoom=14,
        ),
    },
    # Belgium: the federal map covers the whole country (incl. Brussels);
    # Flanders and Wallonia offer their own, often more current, maps.
    "be": {
        "all": Overlay(
            name="België / Belgique (FOD Financiën / SPF Finances)",
            url="https://ccff02.minfin.fgov.be/geoservices/arcgis/services/WMS/Cadastral_Layers/MapServer/WmsServer",
            layers="Cadastral_parcel",
            attribution=(
                '&copy; FOD Financiën / SPF Finances <a href="https://creativecommons.org/'
                'licenses/by/4.0/">CC BY 4.0</a>'
            ),
            min_zoom=16,
        ),
        "vlaanderen": Overlay(
            name="Vlaanderen (Adpf)",
            url="https://geo.api.vlaanderen.be/Adpf/wms",
            layers="GrAdpf,LblAdpf",
            attribution="Bron: Grootschalig Referentie Bestand Vlaanderen, Digitaal Vlaanderen",
            min_zoom=17,
        ),
        "wallonie": Overlay(
            name="Wallonie (CADMAP)",
            url="https://geoservices.wallonie.be/arcgis/services/PLAN_REGLEMENT/CADMAP_PARCELLES/MapServer/WMSServer",
            layers="0",
            attribution="&copy; SPW - Service public de Wallonie",
            min_zoom=15,
        ),
    },
    # Netherlands: PDOK Kadastrale Kaart, boundaries + numbers. CC0.
    "nl": {
        "all": Overlay(
            name="Nederland",
            url="https://service.pdok.nl/kadaster/brk-kadastrale-kaart/wms/v5_0",
            layers="KadastraleGrens,Label",
            attribution="Kadaster / PDOK",
            min_zoom=17,
        ),
    },
}

# Checked but not included: Switzerland (geodienste.ch allows only about 10
# requests per minute) and Spain (Catastro forbids tiled requests).

# Older settings stored the layer under another key.
LEGACY_KEYS = {"bw_alkis": "de/bw"}


def get_overlay(key: str) -> Overlay | None:
    """Return the layer stored as "<country>/<region>", or None."""
    key = LEGACY_KEYS.get(key, key)
    country, _, region = key.partition("/")
    return OVERLAYS.get(country, {}).get(region)
