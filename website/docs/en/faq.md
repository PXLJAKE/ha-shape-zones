# FAQ

## Do I still need normal Home Assistant zones?

For Shape Zones, no. Every zone you draw applies to all people and devices you chose in the [settings](configuration.md). Keep the zone **Home**, Home Assistant needs it. A round zone can help the phone report its position, see [How Shape Zones knows where you are](wake-zone.md).

## Should I choose the person or the device?

The person, where you can. Home Assistant then uses the best device of that person by itself. Choose a device when it is not a person, for example a GPS tracker in the car.

## Can I delete the zone that Shape Zones created in Home Assistant?

Yes, see [Can I delete the circle?](wake-zone.md#can-i-delete-the-circle)

## Why does somebody stay "inside" although they are just outside the fence?

That is the tolerance margin. Leaving only counts once somebody is further outside than the margin. The `reason` attribute of the zone sensor says so, for example *Still in "Property": 6 m outside, but within the 10 m margin.* Make the margin smaller in the [editor](usage/editor.md#tolerance-margin) if you want.

## Why does the zone sensor not change?

Look at the `reason` attribute. Most often the position is too inaccurate, or the device reports no GPS position at all (for example only Wi-Fi presence). In both cases the state stays as it was on purpose.

## Does it work with Home Assistant Container or Core?

Yes. Shape Zones is an integration, not an add-on, so it runs on every installation type.

## Does it work offline?

The calculation does. The map in the editor and on the card needs the internet, because the map pictures are loaded from map services.
