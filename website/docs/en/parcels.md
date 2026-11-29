# Parcel boundaries

To trace your property exactly, Shape Zones can show the official parcel boundaries (cadastre) over the map. The data comes directly from the surveying offices as open data. Shape Zones stores none of it.

## Switch it on

1. Open **Shape Zones** in the sidebar.
2. On the left, below the list of zones, choose your region under **Parcel boundaries**. The list is grouped by country.

The boundaries show at once, no restart needed. In the editor and on the card the button **Overlay** switches the layer on and off. The boundaries only appear when you zoom in far enough. How far depends on the service, see the table.

![Real parcel boundaries in Hamburg on the street map](../assets/parcels-hamburg-karte.jpg)

![The same place on the satellite image](../assets/parcels-hamburg-satellit.jpg)

![On a phone](../assets/parcels-hamburg-handy.png){ width="300" }

*Real screenshots from Home Assistant: Hamburg-Eppendorf with the official parcel boundaries (Freie und Hansestadt Hamburg, Landesbetrieb Geoinformation und Vermessung, dl-de/by-2-0).*

## Available regions

All services were checked against their own capabilities description. The boundaries were seen on a real map for Baden-Württemberg and Hamburg so far.

| Country | Region | Provider | Licence | Visible from zoom |
|---|---|---|---|---|
| Germany | Baden-Württemberg | LGL-BW | dl-de/by-2-0 | 14 |
| Germany | Bayern | Bayerische Vermessungsverwaltung | CC BY 4.0 | 17 |
| Germany | Berlin | Geoportal Berlin | dl-de/zero-2-0 | 15 |
| Germany | Brandenburg | GeoBasis-DE/LGB | dl-de/by-2-0 | 16 |
| Germany | Bremen | Landesamt GeoInformation Bremen | CC BY 4.0 | 15 |
| Germany | Hamburg | LGV Hamburg | dl-de/by-2-0 | 15 |
| Germany | Niedersachsen | LGLN | CC BY 4.0 | 17 |
| Germany | Nordrhein-Westfalen | Geobasis NRW | dl-de/zero-2-0 | 17 |
| Germany | Rheinland-Pfalz | LVermGeo RP | dl-de/by-2-0 | 17 |
| Germany | Saarland | LVGL Saarland | dl-de/by-2-0 | 16 |
| Germany | Sachsen | GeoSN | dl-de/by-2-0 | 15 |
| Germany | Sachsen-Anhalt | LVermGeo ST | dl-de/by-2-0 | 15 |
| Austria | whole country | BEV | CC BY 4.0 | 14 |
| Belgium | whole country | FOD Financiën / SPF Finances | CC BY 4.0 | 16 |
| Belgium | Flanders | Digitaal Vlaanderen | see provider | 17 |
| Belgium | Wallonia | SPW | see provider | 15 |
| Netherlands | whole country | Kadaster / PDOK | see provider | 17 |

The required credit of each provider is shown at the bottom of the map while the layer is on.

!!! note "Open: missing regions"
    Not included yet: Hessen, Thüringen, Mecklenburg-Vorpommern and Schleswig-Holstein, because no free service could be confirmed. Switzerland is left out because its service limits the number of requests, Spain because its service does not deliver map tiles. Other countries were not checked yet. If you know a free WMS service for your region, please [open an issue](https://github.com/PXLJAKE/ha-shape-zones/issues).

## Your own WMS layer

For other regions choose **Own WMS layer** at the end of the list, enter the following and press **Save**:

- **WMS address**: starts with `https://`, without the part from `?` on.
- **Layer names**: the name of the layer in the service, several separated by commas.

The service must offer the projection EPSG:3857. Your geoportal usually lists the WMS address and the layer names under "Dienste", "Services" or "Download".
