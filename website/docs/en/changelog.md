# Changelog

The authoritative list is [CHANGELOG.md](https://github.com/PXLJAKE/ha-shape-zones/blob/main/CHANGELOG.md) in the repository. Releases are published on the [releases page](https://github.com/PXLJAKE/ha-shape-zones/releases).

## 0.3.1

- Safer wake-up circles: if a Home Assistant update changes the internal part they are created through, Shape Zones skips the circles and logs a warning instead of failing to save.

## 0.3.0

- Shape Zones asks the phone for its position 30, 60 and 120 seconds after you get near a zone, so arriving is noticed quickly. Switch per zone, on by default.
- New action "Ask for the position now" for automations.
- Long zones get up to three wake-up circles; the editor shows them as dashed rings.

## 0.2.1

- Real screenshots from Home Assistant in the README and on this website. Hamburg parcel boundaries checked on a real map. No change to the integration itself.

## 0.2.0

- The parcel boundaries are now chosen in the editor, on the left below the zones, and show at once. They are no longer in the Configure dialog.

## 0.1.2

- Deleting Shape Zones now also deletes its zones and round wake-up zones. Before, the zones came back when Shape Zones was added again.

## 0.1.1

- Fixed: Shape Zones did not start on newer Home Assistant versions, and could therefore not be configured or deleted.

## 0.1.0

First stable version. It contains everything from the four preview versions:

- Zone editor in the sidebar with street map and satellite image, corners to drag, add and delete.
- Tolerance margin per zone, visible as a lighter band on the map.
- Occupancy and people sensors per zone, a zone sensor per person with distance and a plain-language reason.
- Events `shape_zones_enter` and `shape_zones_leave`.
- Import from GeoJSON and KML, export as GeoJSON.
- Dashboard card with visual editor.
- Official parcel boundaries for twelve German states, Austria, Belgium and the Netherlands, or your own WMS layer.
- Optional round wake-up zone for new zones.
- The same street map as Home Assistant's own maps (Home Assistant 2026.10 or newer), dark in dark mode.
- German and English.
