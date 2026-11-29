# Installation

## Requirements

- Home Assistant **2026.2** or newer.
- For the same street map as Home Assistant's own maps: Home Assistant **2026.10** or newer. Older versions show a free CARTO map instead.
- People or devices that report a GPS position, for example the Home Assistant companion app on a phone.

## Install with HACS

The quickest way is this button. It opens Shape Zones in your HACS:

[![Open in HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=PXLJAKE&repository=ha-shape-zones&category=integration)

Or by hand:

1. Open HACS, then **⋮ → Custom repositories** in the top right corner.
2. Add `https://github.com/PXLJAKE/ha-shape-zones` with the type **Integration**.
3. Install **Shape Zones** and restart Home Assistant.

## Set up

1. Go to **Settings → Devices & services → Add integration** and choose **Shape Zones**.
2. Choose the **people and devices** Shape Zones should follow. Pick people where you can: Home Assistant then uses the best device of that person automatically.
3. Keep the other values and press **Submit**. They are explained in [Configuration](configuration.md).

**Shape Zones** now appears in the sidebar. Only administrators see the editor.

## Install by hand

Download `shape_zones.zip` from the [latest release](https://github.com/PXLJAKE/ha-shape-zones/releases), unpack it to `/config/custom_components/shape_zones/` and restart Home Assistant. Then continue with [Set up](#set-up).

## Remove

1. **Settings → Devices & services → Shape Zones → ⋮ → Delete.**
2. Uninstall Shape Zones in HACS and restart Home Assistant.

Deleting Shape Zones also deletes all zones you drew and the round wake-up zones it created. If you add Shape Zones again later, it starts empty. Export your zones first if you want to keep them (see [Import and export](usage/editor.md#import-and-export)).
