# Privacy and resources

## What stays at home

- Zones, positions and sensors stay in your Home Assistant. The zones are stored in `/config/.storage/`.
- Shape Zones has no account, no cloud and no statistics.
- The editor and the card are part of the integration. Only the map library Leaflet is included as a file, nothing is loaded from a CDN.

## What the browser loads from outside

The map pictures have to come from somewhere. Your **browser** (not Home Assistant) loads them from:

| What | From where | When |
|---|---|---|
| Street map | Home Assistant's own map service (Home Assistant 2026.10 or newer), otherwise CARTO | always, unless satellite is chosen |
| Satellite image | Esri World Imagery | when **Satellite** is chosen |
| Parcel boundaries | the service of the region you chose | only when switched on, see [Parcel boundaries](parcels.md) |

These services see the IP address of your browser and which part of the map you look at, like with every online map. They do not see who is in which zone.

## Who can do what

- The editor and all changes to zones: **administrators only**.
- The card and the sensors: everybody who can see them in Home Assistant.

## Resources

- **No polling.** Shape Zones only calculates when Home Assistant reports a new state of a followed person or device, or when a zone changes.
- **Simple maths.** Checking a position against a zone is a quick calculation, even for zones with many corners. Positions far away from a zone are ruled out with a rectangle check first.
- **Few writes.** The zone sensors keep the long reason text out of the history, so the database does not grow with every position.
- **No extra packages.** Shape Zones only uses what Home Assistant brings along.
