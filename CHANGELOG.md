# Changelog

## 0.3.1 – safer wake-up circles

### Fixed

- The round wake-up zones use an internal part of Home Assistant's zone integration (there is no public API for creating zones). If it is missing or behaves differently after a Home Assistant update, Shape Zones now skips the circles and logs a warning when creating, changing or deleting a zone, instead of failing to save it. Thanks to @frenck for the review.

### Documentation

- README and the page "How Shape Zones knows where you are" explain that the wake-up option relies on Home Assistant internals.

## 0.3.0 – faster arrival

First stable version with the changes from 0.3.0-beta.1 and 0.3.0-beta.2 below: asking the phone for its position on arrival, the action "Ask for the position now", up to three wake-up circles per zone, dashed rings in the editor, and the new page "How Shape Zones knows where you are". Tested on a real iPhone: the fresh position arrives within seconds.

## 0.3.0-beta.2 – small fix

### Fixed

- No more error in the browser log ("drawImage … width or height of 0") when the Shape Zones page is open in the background while another page is shown.

### Changed

- The dashed wake-up rings in the editor are a little thicker and lightly filled, so they are easier to see on the map and on satellite images.

### Documentation

- Real screenshot of the wake-up circles (three for a long zone, one for a compact zone) on the "How Shape Zones knows where you are" page and in the README.

## 0.3.0-beta.1 – faster arrival

### Added

- Asking for the position on arrival: when somebody enters a wake-up circle but is not inside the shape yet, Shape Zones asks the Home Assistant app for a fresh position after 30, 60 and 120 seconds. It stops as soon as the person is inside or has left the circles. A switch per zone in the editor, on by default.
- Action `shape_zones.request_position` ("Ask for the position now") for automations, for example before opening a door.
- Long zones get up to three wake-up circles along their length instead of one huge circle. The circles hug the shape more closely, so phones wake up nearer to the zone and notice leaving sooner.
- The editor shows the wake-up circles as dashed rings.

### Changed

- The extra room around wake-up circles is 30 m instead of 50 m (still at least 100 m radius).
- Existing single circles are kept and are split into several circles the next time the zone is changed.

## 0.2.1 – real screenshots

### Documentation

- README and documentation website now show only real screenshots from Home Assistant: editor, street map and satellite image with the Hamburg parcel boundaries, phone and dashboard card.
- Hamburg parcel boundaries checked on a real map.

No change to the integration itself.

## 0.2.0 – parcel map chosen in the editor

### Changed

- The parcel boundaries are chosen in the editor, on the left below the list of zones, grouped by country. The choice applies at once, without reloading Shape Zones. Own WMS layers are entered there too.
- The parcel map is no longer part of the Configure dialog. An existing choice is kept.

## 0.1.2 – clean removal

### Fixed

- Deleting Shape Zones under Devices & services now also deletes its zones and the round wake-up zones it created. Before, the zones were kept and came back when Shape Zones was added again.

## 0.1.1 – fix for newer Home Assistant versions

### Fixed

- Shape Zones did not start on newer Home Assistant versions ("cannot import name 'DATA_ZONE_STORAGE_COLLECTION'"). Because it could not load, it could also not be configured or deleted. The round wake-up zones now find Home Assistant's zones in both the old and the new place.

## 0.1.0 – first stable version

Everything from the four preview versions, now as a regular release for the HACS default list. No functional changes since 0.1.0-beta.4.

### Added

- README in German and English with current screenshots.
- Documentation website (English and German). Every stable release carries it as `shape-zones-docs-<version>.zip`.

## 0.1.0-beta.4 – parcel maps for more regions, round wake-up zones (pre-release)

### Added

- Parcel boundaries for many more regions, chosen in two steps (first the country, then the region where needed). All are free open-data services, checked against their own capabilities:
  - Germany: Baden-Württemberg, Bayern, Berlin, Brandenburg, Bremen, Hamburg, Niedersachsen, Nordrhein-Westfalen, Rheinland-Pfalz, Saarland, Sachsen, Sachsen-Anhalt.
  - Austria, Belgium (whole country, Flanders, Wallonia), Netherlands.
  - Any other WMS via "Own WMS layer".
- Option "Create a round wake-up zone for new zones": phones can only watch circles, so Shape Zones can create a normal Home Assistant zone around each newly drawn zone. Nothing is created when an existing zone (e.g. Home) already covers it. The circle moves with the zone and is removed with it.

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
