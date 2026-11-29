# Drawing zones

Open **Shape Zones** in the sidebar. If you switched the sidebar entry off, use the **Open** link on one of the Shape Zones devices under **Settings → Devices & services → Shape Zones**.

![The overview with two zones](../../assets/overview-en.png)

## Draw a new zone

1. Press **New zone**.
2. Tap the corners on the map one after another. You need at least three. **Undo** removes the last corner.
3. Press **Done**.
4. Give the zone a **name**, and if you like a colour and an icon.
5. Press **Save**.

Switch between **Map** and **Satellite** in the top right corner. The satellite image often shows fences and hedges better.

## Change a zone

Tap the zone in the list or on the map.

- **Move a corner:** drag it.
- **Add a corner:** drag or tap one of the small dots in the middle of an edge.
- **Delete a corner:** tap it, then **Delete corner**.
- **Delete the zone:** **Delete**, then confirm.

![Editing a zone](../../assets/editor-en.png)

## Tolerance margin

Positions jump a little, even when you stand still. Without a margin, somebody at the fence would be reported inside, outside, inside again.

The tolerance margin fixes that: **entering** counts as soon as the position is inside the drawn outline. **Leaving** only counts once the position is more than the margin outside. The lighter band around the zone on the map shows exactly this area. It follows the slider and the corners while you edit.

The default is 10 m, the maximum 100 m.

## Overlapping zones

Zones may overlap, for example "Property" and "Garden" inside it. A person is then in both zones. The occupancy sensors of both zones are on. The zone sensor of the person shows the **smallest** zone, because it is the most specific one.

## Import and export

- **Import** reads a GeoJSON or KML file, for example from Google My Maps or Google Earth. You see what was found and what was skipped. Nothing is saved until you press **Add all**. A file may be up to 2 MB with up to 100 areas.
- **Export** downloads all zones as one GeoJSON file, for example as a backup or to move them to another Home Assistant.

## Limits

- Up to 2,000 corners per zone, holes included.
- A zone may be at most 50 km wide and high.
