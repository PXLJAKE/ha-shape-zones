# Installation

## Voraussetzungen

- Home Assistant **2026.2** oder neuer.
- Für dieselbe Straßenkarte wie in den Karten von Home Assistant: Home Assistant **2026.10** oder neuer. Ältere Versionen zeigen stattdessen eine freie Karte von CARTO.
- Personen oder Geräte, die eine GPS-Position melden, zum Beispiel die Home-Assistant-App auf dem Handy.

## Installation über HACS

Am schnellsten geht es mit diesem Knopf. Er öffnet Shape Zones direkt in deinem HACS:

[![In HACS öffnen](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=PXLJAKE&repository=ha-shape-zones&category=integration)

Oder von Hand:

1. HACS öffnen, oben rechts **⋮ → Benutzerdefinierte Repositories**.
2. `https://github.com/PXLJAKE/ha-shape-zones` als Typ **Integration** hinzufügen.
3. **Shape Zones** installieren und Home Assistant neu starten.

## Einrichten

1. **Einstellungen → Geräte & Dienste → Integration hinzufügen** und **Shape Zones** wählen.
2. Die **Personen und Geräte** wählen, die Shape Zones beobachten soll. Wähle wenn möglich Personen: Home Assistant nimmt dann automatisch das beste Gerät dieser Person.
3. Die anderen Werte lassen und auf **Absenden** klicken. Sie sind unter [Einstellungen](configuration.md) erklärt.

Jetzt erscheint **Shape Zones** in der Seitenleiste. Den Editor sehen nur Admins.

## Von Hand installieren

`shape_zones.zip` aus dem [neuesten Release](https://github.com/PXLJAKE/ha-shape-zones/releases) herunterladen, nach `/config/custom_components/shape_zones/` entpacken und Home Assistant neu starten. Dann weiter mit [Einrichten](#einrichten).

## Entfernen

1. **Einstellungen → Geräte & Dienste → Shape Zones → ⋮ → Löschen.**
2. Shape Zones in HACS deinstallieren und Home Assistant neu starten.

Beim Löschen von Shape Zones werden auch alle gezeichneten Zonen und die runden Weck-Zonen gelöscht, die Shape Zones angelegt hat. Fügst du Shape Zones später wieder hinzu, beginnt es leer. Willst du die Zonen behalten, exportiere sie vorher (siehe [Import und Export](usage/editor.md#import-und-export)).
