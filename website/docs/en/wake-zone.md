# Phones and the wake-up zone

## Why phones need a circle

The Home Assistant companion app does not send its position all the time, that would empty the battery. The phone's operating system can only watch **circles** and wakes the app when you cross one. It knows nothing about the outline you drew in Shape Zones.

Shape Zones itself does not need a circle. It uses every position the app sends. But if your shaped zone lies far away from all circular zones, the phone may simply not send a position while you are there.

## The wake-up zone

With the option **Create a round wake-up zone for new zones** (see [Configuration](configuration.md)), Shape Zones creates a normal Home Assistant zone around every **newly drawn** zone:

- It is called like your zone plus "(Shape Zones)", for example *Work (Shape Zones)*.
- It covers the whole zone plus the tolerance margin plus 50 m, and has a radius of at least 100 m.
- When you change the zone, the circle moves with it. When you delete the zone, or Shape Zones itself, the circle is deleted too.
- When the zone already lies completely inside an existing zone, for example **Home**, no circle is created.

Zones that existed before you switched the option on get no circle. Delete and draw them again, or create a circle yourself under **Settings → Areas, labels & zones → Zones**.

## Can I delete the circle?

Yes. It is a normal zone. Shape Zones does not create it again for this zone. Your shaped zone keeps working, only the phone may report less often there.

## Does it change how my person is shown?

The circle is a normal zone, so your person shows it as the location while you are inside it, for example "Work (Shape Zones)" instead of "Away". Shape Zones' own sensors do not depend on it.

!!! note "Open: not measured on real phones"
    How often a phone sends its position depends on the phone, the app settings and the operating system. How much the wake-up zone helps has not been measured yet.
