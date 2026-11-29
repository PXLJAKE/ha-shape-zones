# Changelog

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
