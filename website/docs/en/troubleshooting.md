# Troubleshooting

!!! note "Open: experience from real installations"
    Shape Zones is new. The causes below are derived from how the integration works, not yet from many reports. If you run into something that is not listed, please [open an issue](https://github.com/PXLJAKE/ha-shape-zones/issues).

## Shape Zones is missing in the sidebar

- The editor is only shown to **administrators**.
- The integration must be set up under **Settings → Devices & services**. Installing it in HACS alone is not enough.
- Check whether **Show the editor in the sidebar** is off in the [settings](configuration.md). The **Open** link on the Shape Zones devices still works.
- After installing or updating, restart Home Assistant and reload the browser page.

## The map is grey or shows "API KEY REQUIRED"

- Update to the newest Shape Zones version. Versions before 0.1.0-beta.2 used a map that needs a key.
- With Home Assistant older than 2026.10 the CARTO map is used. Check whether your browser or an ad blocker blocks `basemaps.cartocdn.com`.
- Switch to **Satellite** to see whether map pictures load at all.

## The parcel boundaries do not appear

- Zoom in further. Most services only deliver boundaries from a certain zoom, see the [table](parcels.md#available-regions).
- Check whether the **Overlay** button is on.
- Check in the editor, on the left below the zones, whether you chose the region your zones lie in.
- The services belong to the surveying offices and can be down for maintenance.

## A person is never in a zone

- Is the person or device in **People and devices** in the [settings](configuration.md)?
- Does it report a GPS position at all? Look at the attributes `latitude` and `longitude` under **Developer tools → States**.
- Read the `reason` attribute of its zone sensor, see [Sensors and automations](usage/automations.md).

## Events do not arrive

Watch them under **Developer tools → Events**: enter `shape_zones_enter` or `shape_zones_leave` and press **Start listening**. After a restart no events are fired for people who are already inside, that is intended.

## Look into the log

**Settings → System → Logs**, search for `shape_zones`.
