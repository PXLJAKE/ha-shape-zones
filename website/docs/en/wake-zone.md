# How Shape Zones knows where you are

This page explains when your phone sends a position at all, what the round wake-up circles have to do with it, and how Shape Zones helps when you arrive.

## Two separate things

1. **When a position arrives.** The Home Assistant app on the phone decides that, not Shape Zones.
2. **What Shape Zones does with a position.** Every position is a point with an accuracy. Shape Zones checks this point against all drawn shapes at once. It does not poll; it only calculates when a point arrives.

When zones lie inside each other, for example "Front door" inside "Property", you are in both at the front door. Both occupancy sensors are on. The person's zone sensor shows the smallest zone, "Front door". In the garden only "Property" is occupied.

## How often does a phone send its position?

The app does not send its position all the time, that would empty the battery. Measured on an iPhone with the Home Assistant app:

| Situation | Time between two positions |
|---|---|
| daytime, phone in a pocket | about every 15 minutes |
| phone lying still, for example at night | several hours |
| phone in use | sometimes every minute |
| entering or leaving a **circle** | at once |

The accuracy was mostly between 8 and 22 m. Many updates contained exactly the same position as the one before, so the iPhone had not measured again.

Android phones can do more: the app has a high accuracy mode that can be limited to one zone. The iPhone has no such mode.

## Why circles?

iPhone and Android can only watch **circles** on their own. When you enter or leave a circle, the operating system wakes the app, and the app sends your position at once. The phone knows nothing about the outline you drew in Shape Zones.

## The wake-up circles

With the option **Create round wake-up zones for new zones** (see [Settings](configuration.md)) Shape Zones creates normal Home Assistant zones around every **newly drawn** zone:

- **Compact zones** get one circle, for example *Garden (Shape Zones)*.
- **Long zones** get up to three circles in a row, for example *Property 1/3 (Shape Zones)* to *3/3*. The shape is cut into equal pieces along its longest direction, and each circle encloses its piece.
- Each circle is as big as its piece plus the tolerance margin plus 30 m, but at least 100 m. Phones notice smaller circles badly.
- In the editor the circles are shown as **dashed rings** around the zone.
- Where an existing zone, for example **Home**, already covers a circle completely, it is not created.
- When you change the shape, the circles follow. One circle can become three and the other way round. Deleting the zone or Shape Zones itself also deletes the circles.

**An example:** a plot is 300 m long and 50 m wide. A single circle would need a radius of about 200 m, and the phone would wake up far away from the plot. Three circles of about 100 m hug the shape much more closely. When you drive away, you are out of all circles sooner, and "away" comes faster.

![Two example zones with their wake-up circles](../assets/wake-circles-en.png)

*Real image from Home Assistant: the long "Grundstück" (blue, 280 × 40 m) gets three wake-up circles of 100 m radius each, the compact "Garten" (green) gets one. The editor shows the circles as dashed rings. Example zones in Hamburg-Eppendorf, parcel boundaries: Freie und Hansestadt Hamburg, Landesbetrieb Geoinformation und Vermessung, dl-de/by-2-0.*

Zones that existed before switching the option on get no circles. Delete and redraw them, or create circles yourself under **Settings → Areas, labels & zones → Zones**.

## Asking for the position on arrival

Entering a circle sends one position, but usually you are not inside the shape yet. Until the phone sends the next one on its own, 15 minutes can pass. So Shape Zones asks:

1. You enter a wake-up circle. The app sends your position at once (second 0).
2. If you are not inside the shape yet, Shape Zones asks the app for a fresh position **after 30, 60 and 120 seconds**.
3. It stops early as soon as you are inside a zone with asking switched on, or have left the circles again.

This happens once per person and arrival, even when several zones overlap. Only after leaving the circles again can a new arrival start. Drawing zones or restarting never starts asking.

Asking uses the `request_location_update` command of the Home Assistant app. It is a silent push message, works on iPhone and Android and costs hardly any battery.

Every zone has the switch **Ask for the position on arrival** in the editor. It is on unless you change it. Switch it off for small zones inside a bigger one, for example "Front door" inside "Property": for arriving, being in "Property" is enough.

!!! note "Requirement"
    Asking only works for people or devices backed by the Home Assistant app. Nothing happens for other trackers, for example Wi-Fi presence.

## Leaving

When you leave a circle, the app sends your position at once. It lies outside the circle and therefore outside the shape, so Shape Zones marks you as "outside" at the same moment. The phone usually notices leaving only when you are a bit beyond the edge. That takes a few seconds up to a few minutes.

If you only walk from the property to the street and stay inside the circle, Shape Zones notices with the next regular position.

## Ask for the position now

For automations there is the action **Shape Zones: Ask for the position now** (`shape_zones.request_position`). It asks the app of the chosen people for a fresh position at once. That helps before an important decision, for example when somebody rings the bell:

```yaml
actions:
  - action: shape_zones.request_position
    data:
      entity_id: person.jake
  - delay: "00:00:10"
  - condition: state
    entity_id: binary_sensor.front_door_occupied
    state: "on"
  - action: lock.unlock
    target:
      entity_id: lock.front_door
```

!!! warning "Do not open doors on GPS alone"
    A phone position can be off by 20 m or more. Use a zone only as **one** condition for a door, together with something reliable: ringing the bell, a button in the app, the phone in your own Wi-Fi, or an NFC tag.

## How many zones does a phone watch?

- **iPhone:** at most 20 circles per app. The Home Assistant app picks the 20 zones closest to you with every new position. So you can have 40 zones all over the country; far away ones become active when you get near. A zone with a radius below 100 m counts three times. Source: [forum answer by an app developer](https://community.home-assistant.io/t/ios-tracking-20-zone-limit/333335).
- **Android:** the first 100 zones. Source: [companion app documentation](https://companion.home-assistant.io/docs/core/location/).

That is why Shape Zones creates at most three circles per zone.

## What if Home Assistant changes its zones?

Home Assistant has no official interface for an add-on to create zones. Shape Zones therefore creates the wake-up circles through an internal part of the zone integration. It has changed between Home Assistant versions before and may change again.

Shape Zones checks this every time it creates, changes or deletes a circle. If something does not fit, it simply leaves the circles out and writes a warning to the log. Your drawn zone is still saved and keeps working; only the phone is not woken up near it. Please report the warning as an [issue](https://github.com/PXLJAKE/ha-shape-zones/issues) so it can be adapted.

## Can I delete the circle?

Yes, they are normal zones. If you delete one of a zone's circles, Shape Zones removes the others at the next change of that zone and creates no new ones for it. Your zone keeps working; the phone may just report less often there.

## Does this change my person?

The circles are normal zones. Your person therefore shows them as the location while you are inside, for example "Work (Shape Zones)" instead of "Away". The Shape Zones sensors do not depend on it.
