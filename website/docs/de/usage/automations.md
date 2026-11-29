# Sensoren und Automationen

## Entitäten

Jede Zone wird ein eigenes Gerät mit zwei Entitäten. Die Entitäts-IDs hängen vom Namen der Zone und der Sprache deines Home Assistant ab. Die Beispiele gelten für eine Zone „Grundstück“ auf einem deutschen System.

| Entität | Beispiel | Zustand | Attribute |
|---|---|---|---|
| Belegt | `binary_sensor.grundstuck_belegt` | an, solange mindestens eine beobachtete Person oder ein Gerät drin ist | `entity_ids`: wer drin ist, `zone_id` |
| Personen | `sensor.grundstuck_personen` | wie viele drin sind | |

Dazu kommt pro beobachteter Person oder Gerät ein Sensor am Gerät **Shape Zones**:

| Entität | Beispiel | Zustand | Attribute |
|---|---|---|---|
| Zone | `sensor.shape_zones_jake_zone` | Name der Zone, oder „In keiner Zone“ (`outside`) | `source`, `zones` (alle Zonen), `distance_m`, `reason_code`, `reason` |

`distance_m` ist der Abstand zum Rand der Zone in Metern: negativ drinnen, positiv draußen.

`reason` erklärt in Klartext, warum der Zustand so ist, zum Beispiel *Noch in „Grundstück“: 6 m draußen, aber innerhalb des Toleranz-Rands von 10 m.* `reason_code` ist dasselbe als fester Code für Automationen:

| `reason_code` | Bedeutung |
|---|---|
| `inside` | innerhalb der gezeichneten Form |
| `inside_tolerance` | außerhalb der Form, aber noch im Toleranz-Rand |
| `outside` | in keiner Zone; die Begründung nennt die nächste |
| `no_zones` | noch keine Zonen gezeichnet |
| `no_position` | keine GPS-Position gemeldet, z. B. nur WLAN-Anwesenheit; der Zustand bleibt unverändert |
| `inaccurate` | die Position ist ungenauer als die Grenze; der Zustand bleibt unverändert |

!!! tip "Die genauen Entitäts-IDs finden"
    **Einstellungen → Geräte & Dienste → Shape Zones** öffnen. Das Gerät jeder Zone listet seine Entitäten.

## Ereignisse

Shape Zones löst ein Ereignis aus, wenn eine beobachtete Person oder ein Gerät eine Zone betritt oder verlässt:

- `shape_zones_enter`
- `shape_zones_leave`

Beide enthalten `entity_id` (wer), `zone_id` und `zone_name`.

Beim Start von Home Assistant werden keine Ereignisse ausgelöst. So sieht ein Neustart nicht aus, als wären alle gerade angekommen.

## Beispiel: Auto abschließen, wenn du nicht mehr auf der Arbeit bist

Der Tracker des Autos `device_tracker.auto` wird von Shape Zones beobachtet. Die Zone heißt „Arbeit“.

```yaml
automation:
  - alias: Auto abschließen, wenn ich die Arbeit verlasse
    triggers:
      - trigger: event
        event_type: shape_zones_leave
        event_data:
          entity_id: person.jake
          zone_name: Arbeit
    conditions:
      - condition: state
        entity_id: sensor.shape_zones_auto_zone
        state: Arbeit
    actions:
      - action: lock.lock
        target:
          entity_id: lock.auto
```

## Beispiel: Meldung, wenn jemand im Garten ist

```yaml
automation:
  - alias: Jemand ist im Garten
    triggers:
      - trigger: state
        entity_id: binary_sensor.garten_belegt
        to: "on"
    actions:
      - action: notify.notify
        data:
          message: "Jemand ist im Garten."
```

Beide Beispiele sind Vorlagen. Passe die Entitäts-IDs an dein System an.
