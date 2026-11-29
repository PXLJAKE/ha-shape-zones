# Changelog

## 0.1.0-beta.3 – tolerance margin on the map, parcel boundaries (pre-release)

### Added

- The tolerance margin is now visible on the map: a lighter band in the zone colour with a thin line where leaving counts. It follows the slider and the corners while editing, and also shows on the dashboard card.
- Optional extra map layer in the settings (Configure): parcel boundaries for Baden-Württemberg (LGL, open data, dl-de/by-2-0) or any own WMS layer. It can be switched on and off on the map.

## 0.1.0-beta.2 – fixes from the first test (pre-release)

### Fixed

- The street map showed "API KEY REQUIRED". Shape Zones now uses the same map tiles as Home Assistant's own maps (Home Assistant 2026.10 or newer). Older versions keep the previous map.
- In dark mode the street map is now dark, like Home Assistant's own maps.
- The editor map filled only a thin strip at the top of the page.
- The "Shape Zones" device showed model "unknown" and no logo. It now has a model, and Home Assistant 2026.3 or newer shows the Shape Zones icon.

## 0.1.0-beta.1 – first preview (pre-release)

First version for testing. Not yet in the HACS default list; add the repository as a custom repository in HACS.

### Added

- Setup assistant: choose the people/devices to follow, the GPS accuracy limit and whether the editor shows in the sidebar.
- Zone editor page: draw zones of any shape on a map or satellite image, drag and insert corners, name, colour, icon and tolerance margin.
- Zones open directly from their device page ("Open" link).
- Per zone: occupancy binary sensor (who is inside) and people count sensor, one device per zone.
- Per followed person/device: zone sensor (smallest zone wins) with distance to the edge and a plain-language reason (German/English).
- Events `shape_zones_enter` and `shape_zones_leave`.
- Tolerance margin against flickering at the boundary; inaccurate GPS fixes and positions without coordinates are ignored.
- Import from GeoJSON and KML (Google My Maps/Earth) with preview, export as GeoJSON.
- Dashboard card with visual editor, loaded automatically.
