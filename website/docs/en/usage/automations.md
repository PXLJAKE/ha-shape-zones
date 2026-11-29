# Sensors and automations

## Entities

Every zone becomes its own device with two entities. The entity ids depend on the name of the zone and the language of your Home Assistant. The examples are for a zone called "Property" on an English system.

| Entity | Example | State | Attributes |
|---|---|---|---|
| Occupancy | `binary_sensor.property_occupied` | on while at least one followed person or device is inside | `entity_ids`: who is inside, `zone_id` |
| People | `sensor.property_people` | how many are inside | |

In addition, there is one sensor per followed person or device on the device **Shape Zones**:

| Entity | Example | State | Attributes |
|---|---|---|---|
| Zone | `sensor.shape_zones_jake_zone` | name of the zone, or "Not in a zone" (`outside`) | `source`, `zones` (all zones), `distance_m`, `reason_code`, `reason` |

`distance_m` is the distance to the edge of the zone in metres: negative inside, positive outside.

`reason` explains in plain words why the state is what it is, for example *Still in "Property": 6 m outside, but within the 10 m margin.* `reason_code` is the same as a stable code for automations:

| `reason_code` | Meaning |
|---|---|
| `inside` | inside the drawn outline |
| `inside_tolerance` | outside the outline, but still within the margin |
| `outside` | in no zone; the reason names the nearest one |
| `no_zones` | no zones drawn yet |
| `no_position` | no GPS position reported, for example Wi-Fi presence only; the state stays unchanged |
| `inaccurate` | the position is less accurate than the limit; the state stays unchanged |

!!! tip "Find the exact entity ids"
    Open **Settings → Devices & services → Shape Zones**. The device of each zone lists its entities.

## Events

Shape Zones fires an event when a followed person or device enters or leaves a zone:

- `shape_zones_enter`
- `shape_zones_leave`

Both carry `entity_id` (who), `zone_id` and `zone_name`.

No events are fired when Home Assistant starts. That way a restart does not look like everybody just arrived.

## Example: lock the car when you are not at work

The car tracker `device_tracker.car` is followed by Shape Zones. The zone is called "Work".

```yaml
automation:
  - alias: Lock the car when I leave work
    triggers:
      - trigger: event
        event_type: shape_zones_leave
        event_data:
          entity_id: person.jake
          zone_name: Work
    conditions:
      - condition: state
        entity_id: sensor.shape_zones_car_zone
        state: Work
    actions:
      - action: lock.lock
        target:
          entity_id: lock.car
```

## Example: notify when somebody is in the garden

```yaml
automation:
  - alias: Somebody is in the garden
    triggers:
      - trigger: state
        entity_id: binary_sensor.garden_occupied
        to: "on"
    actions:
      - action: notify.notify
        data:
          message: "Somebody is in the garden."
```

Both examples are templates. Adapt the entity ids to your system.
