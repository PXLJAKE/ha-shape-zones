# Dashboard card

Shape Zones loads its card by itself. You do not have to add a resource.

![The dashboard card](../../assets/card-de.png)

*The screenshot shows a German system.*

## Add the card

1. Open a dashboard and press **Edit**.
2. **Add card**, then search for **Shape Zones**.
3. Choose the options and save.

## Options

| Option | Default | What it does |
|---|---|---|
| `title` | none | Heading above the map |
| `height` | 300 | Height of the map in pixels (120 to 1000) |
| `show_list` | true | List of zones below the map with who is inside |
| `satellite` | false | Satellite image instead of the street map |

In YAML:

```yaml
type: custom:shape-zones-card
title: Zones
height: 300
show_list: true
satellite: false
```

The card shows the zones with their tolerance margin, the followed people as round markers and, if you switched it on, the [parcel boundaries](../parcels.md). Administrators also see an **Edit** link that opens the editor. Everybody who can see the dashboard sees the card, only administrators can change zones.
