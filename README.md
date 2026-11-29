# Shape Zones

[![HACS Custom](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://hacs.xyz/)
[![Release](https://img.shields.io/github/v/release/PXLJAKE/ha-shape-zones)](https://github.com/PXLJAKE/ha-shape-zones/releases)
[![Validate](https://github.com/PXLJAKE/ha-shape-zones/actions/workflows/validate.yml/badge.svg)](https://github.com/PXLJAKE/ha-shape-zones/actions/workflows/validate.yml)

<img src="custom_components/shape_zones/brand/icon.png" width="96" align="right" alt="Shape Zones">

**Zonen in beliebiger Form für Home Assistant.**
Zonen in Home Assistant sind Kreise. Ein langes Grundstück, ein Hof, der Garten hinter dem Haus oder ein Firmengelände sind es selten. Mit Shape Zones zeichnest du die echte Form auf der Karte, und Home Assistant sagt dir, wer drin ist.

*English below.*

![Der Zonen-Editor](docs/editor-de.png)

<sub>Echte Bilder aus Home Assistant mit zwei Beispielzonen in Hamburg-Eppendorf und den amtlichen Flurstücksgrenzen (Freie und Hansestadt Hamburg, Landesbetrieb Geoinformation und Vermessung, dl-de/by-2-0).</sub>

## Was Shape Zones kann

- **Zonen-Editor in der Seitenleiste:** Ecken auf Karte oder Satellitenbild antippen, an die richtige Stelle ziehen, später Ecken hinzufügen oder löschen.
- **Toleranz-Rand pro Zone,** damit jemand am Zaun nicht ständig rein und raus springt. Der Rand ist als hellerer Streifen um die Zone zu sehen.
- **Sensoren:** pro Zone „Belegt“ (wer drin ist) und „Personen“ (wie viele), pro Person die aktuelle Zone mit Abstand zum Rand und einer **Begründung in Klartext**, z. B. *Noch in „Grundstück“: 6 m draußen, aber innerhalb des Toleranz-Rands von 10 m.*
- **Ereignisse** `shape_zones_enter` und `shape_zones_leave` mit `entity_id`, `zone_id` und `zone_name`.
- **Import** aus GeoJSON und KML (Google My Maps, Google Earth) mit Vorschau, **Export** als GeoJSON.
- **Dashboard-Karte** mit visuellem Editor, wird automatisch geladen.
- **Amtliche Flurstücksgrenzen** als Kartenebene für zwölf Bundesländer, Österreich, Belgien und die Niederlande, oder ein eigener WMS-Dienst.
- **Runde Weck-Kreise (optional):** Handys können nur Kreise überwachen. Shape Zones legt auf Wunsch um jede neue Zone normale runde Zonen an, bei langen Zonen bis zu drei hintereinander, damit die Handy-App in der Nähe ihre Position meldet.
- **Nachfragen beim Ankommen:** Bist du in der Nähe, aber noch nicht drin, bittet Shape Zones die Home-Assistant-App nach 30, 60 und 120 Sekunden um eine frische Position. Dazu kommt die Aktion **Position jetzt abfragen** für Automationen.

![Übersicht auf der Straßenkarte](docs/overview-de.png)

![Übersicht auf dem Satellitenbild](docs/satellite-de.png)

<img src="docs/phone-de.png" width="260" alt="Auf dem Handy"> <img src="docs/card-de.png" width="320" alt="Dashboard-Karte">

![Weck-Kreise: drei für die lange Zone, einer für die kompakte](docs/wake-circles-de.png)

## Sparsam und sicher (auch auf dem Raspberry Pi)

- **Keine Abfragen im Hintergrund.** Gerechnet wird nur, wenn Home Assistant eine neue Position einer ausgewählten Person meldet oder du eine Zone änderst.
- **Keine Zusatzpakete,** nichts von einem CDN. Die Kartenbibliothek liegt bei.
- **Nur Admins** können Zonen ändern.
- Von außen lädt nur dein Browser die Kartenbilder (Kartendienst von Home Assistant bzw. CARTO, Esri für Satellit, die gewählte Flurstücks-Ebene).

## Installation über HACS

[![In HACS öffnen](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=PXLJAKE&repository=ha-shape-zones&category=integration)

Oder von Hand:

1. HACS öffnen, oben rechts **⋮ → Benutzerdefinierte Repositories**.
2. `https://github.com/PXLJAKE/ha-shape-zones` als Typ **Integration** hinzufügen.
3. **Shape Zones** installieren und Home Assistant neu starten.
4. **Einstellungen → Geräte & Dienste → Integration hinzufügen → Shape Zones** und die Personen wählen, die beobachtet werden sollen.

Danach erscheint **Shape Zones** in der Seitenleiste. Voraussetzung ist Home Assistant 2026.2, für dieselbe Straßenkarte wie in Home Assistant 2026.10.

## Einstellungen

Später änderbar unter **Einstellungen → Geräte & Dienste → Shape Zones → Konfigurieren**.

| Option | Standard | Wofür |
|---|---|---|
| Personen und Geräte | – | Shape Zones prüft nur diese. Wenn möglich Personen wählen. |
| Positionen ignorieren, die ungenauer sind als | 100 m | Ein einzelner ungenauer Ausreißer wirft niemanden aus einer Zone. |
| Editor in der Seitenleiste anzeigen | an | Aus: Editor über „Öffnen“ bei den Shape-Zones-Geräten. |
| Runde Weck-Zonen für neue Zonen anlegen | aus | Siehe oben. Hinweis: Home Assistant hat keine offizielle Schnittstelle, über die Erweiterungen Zonen anlegen können. Diese Option nutzt deshalb einen internen Teil der Zonen-Integration, der sich mit einem Home-Assistant-Update ändern kann. Passiert das, werden die Kreise übersprungen und im Log steht eine Warnung. Deine gezeichneten Zonen funktionieren weiter. |

Die Flurstücksgrenzen wählst du direkt im Editor, links unter der Zonenliste.

## Entitäten

| Entität | Beispiel | Inhalt |
|---|---|---|
| Belegt (pro Zone) | `binary_sensor.grundstuck_belegt` | an, wenn jemand drin ist; Attribut `entity_ids` |
| Personen (pro Zone) | `sensor.grundstuck_personen` | Anzahl |
| Zone (pro Person) | `sensor.shape_zones_jake_zone` | kleinste Zone oder „In keiner Zone“; Attribute `zones`, `distance_m`, `reason`, `reason_code` |

## Dokumentation

Die ausführliche Anleitung mit Beispiel-Automationen, der Liste aller Flurstücks-Dienste mit Lizenzen, FAQ und Fehlersuche liegt in [`website/docs/de/`](website/docs/de/index.md). Sie wird mit jedem Release auch als fertige Website (`shape-zones-docs-<version>.zip`) angehängt.

Lizenz: [Apache-2.0](LICENSE)

---

## English

**Zones of any shape for Home Assistant.**
Home Assistant zones are circles. A long plot of land, a farm, a garden behind the house or a company site rarely is. With Shape Zones you draw the real outline on a map, and Home Assistant tells you who is inside.

![The zone editor](docs/editor-en.png)

<sub>Real screenshots from Home Assistant with two example zones in Hamburg-Eppendorf and the official parcel boundaries (Freie und Hansestadt Hamburg, Landesbetrieb Geoinformation und Vermessung, dl-de/by-2-0).</sub>

### Features

- **Zone editor in the sidebar:** tap the corners on the map or satellite image, drag them into place, add or delete corners later.
- **Tolerance margin per zone,** so somebody at the fence does not flicker in and out. It is shown as a lighter band around the zone.
- **Sensors:** per zone "Occupied" (who is inside) and "People" (how many), per person the current zone with the distance to the edge and a **plain-language reason**.
- **Events** `shape_zones_enter` and `shape_zones_leave` with `entity_id`, `zone_id` and `zone_name`.
- **Import** from GeoJSON and KML with preview, **export** as GeoJSON.
- **Dashboard card** with visual editor, loaded automatically.
- **Official parcel boundaries** as a map layer for twelve German states, Austria, Belgium and the Netherlands, or your own WMS service.
- **Round wake-up circles (optional):** phones can only watch circles. Shape Zones can create normal round zones around each new zone, up to three along a long zone, so the phone app reports its position when you come near.
- **Asking on arrival:** when you are near but not inside yet, Shape Zones asks the Home Assistant app for a fresh position after 30, 60 and 120 seconds. Plus the action **Ask for the position now** for automations.

![Overview on the street map](docs/overview-en.png)

![Overview on the satellite image](docs/satellite-en.png)

![Wake-up circles: three for the long zone, one for the compact zone](docs/wake-circles-en.png)

### Light and private

No polling, no extra packages, nothing from a CDN. Only administrators can change zones. Only your browser loads map pictures from outside (Home Assistant's map service or CARTO, Esri for satellite, the parcel layer you chose).

### Installation with HACS

[![Open in HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=PXLJAKE&repository=ha-shape-zones&category=integration)

Or by hand: HACS → **⋮ → Custom repositories** → add `https://github.com/PXLJAKE/ha-shape-zones` as **Integration**, install **Shape Zones**, restart, then **Settings → Devices & services → Add integration → Shape Zones** and choose the people to follow. Requires Home Assistant 2026.2, and 2026.10 for the same street map as Home Assistant's own maps.

### Settings

| Option | Default | What it does |
|---|---|---|
| People and devices | – | Shape Zones only checks these. Choose people where you can. |
| Ignore positions less accurate than | 100 m | A single inaccurate fix does not throw anybody out of a zone. |
| Show the editor in the sidebar | on | When off, open the editor with "Open" on the Shape Zones devices. |
| Create round wake-up zones for new zones | off | See above. Note: Home Assistant has no official interface for add-ons to create zones. This option therefore uses an internal part of the zone integration, which can change with a Home Assistant update. If that happens, the circles are skipped with a warning in the log. Your drawn zones keep working. |

The parcel boundaries are chosen directly in the editor, on the left below the list of zones.

### Entities

| Entity | Example (English system, zone "Property") | Content |
|---|---|---|
| Occupied (per zone) | `binary_sensor.property_occupied` | on while somebody is inside; attribute `entity_ids` |
| People (per zone) | `sensor.property_people` | count |
| Zone (per person) | `sensor.shape_zones_jake_zone` | smallest zone or "Not in a zone"; attributes `zones`, `distance_m`, `reason`, `reason_code` |

### Documentation

The full guide with automation examples, the list of all parcel services with their licences, FAQ and troubleshooting is in [`website/docs/en/`](website/docs/en/index.md). Every release also carries it as a ready website (`shape-zones-docs-<version>.zip`).

Licence: [Apache-2.0](LICENSE)
