# Shape Zones

**Zones of any shape for Home Assistant.**

Home Assistant zones are circles. A long plot of land, a farm, a garden behind the house or a company site rarely is. With Shape Zones you draw the real outline on a map, and Home Assistant tells you who is inside.

![The zone editor](../assets/editor-en.png)

*Real screenshots from Home Assistant with two example zones in Hamburg-Eppendorf and the official parcel boundaries (Freie und Hansestadt Hamburg, Landesbetrieb Geoinformation und Vermessung, dl-de/by-2-0).*

## What you get

- **A zone editor** in the sidebar: tap the corners on the map or satellite image, drag them into place, add or delete corners later.
- **A tolerance margin** per zone, so somebody standing at the fence does not flicker in and out. The margin is shown as a lighter band around the zone.
- **Sensors**: per zone an occupancy sensor and a people count, per person the zone they are in, with the distance to the edge and a plain-language reason.
- **Events** `shape_zones_enter` and `shape_zones_leave` for automations.
- **Import** from GeoJSON and KML (Google My Maps, Google Earth) and **export** as GeoJSON.
- **A dashboard card** that shows the zones and who is where.
- **Official parcel boundaries** as an optional map layer for many regions in Germany, Austria, Belgium and the Netherlands, or any WMS service you enter yourself.
- **Optional round wake-up circles** (up to three per zone), so the phone app reports positions when you come near, and **asking for the position on arrival**, so you are recognised as inside quickly (see [How Shape Zones knows where you are](wake-zone.md)).

German and English, chosen automatically from your Home Assistant language.

## Light on resources

Shape Zones does not poll anything. It only calculates when Home Assistant reports a new position for one of the people or devices you chose, or when you change a zone. There are no extra Python packages. It fits a Raspberry Pi. Details are in [Privacy and resources](privacy.md).

## Next steps

1. [Install Shape Zones](installation.md)
2. [Choose the settings](configuration.md)
3. [Draw your first zone](usage/editor.md)
