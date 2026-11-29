# Changelog

Maßgeblich ist [CHANGELOG.md](https://github.com/PXLJAKE/ha-shape-zones/blob/main/CHANGELOG.md) im Repository (auf Englisch). Die Versionen stehen auf der [Release-Seite](https://github.com/PXLJAKE/ha-shape-zones/releases).

## 0.3.1

- Die Weck-Kreise sind robuster: Ändert ein Home-Assistant-Update den internen Teil, über den sie angelegt werden, lässt Shape Zones die Kreise weg und warnt im Log, statt beim Speichern abzubrechen.

## 0.3.0

- Shape Zones fragt 30, 60 und 120 Sekunden, nachdem du in die Nähe einer Zone kommst, nach deiner Position. So wird das Ankommen schnell erkannt. Schalter pro Zone, standardmäßig an.
- Neue Aktion „Position jetzt abfragen“ für Automationen.
- Lange Zonen bekommen bis zu drei Weck-Kreise, der Editor zeigt sie als gestrichelte Ringe.

## 0.2.1

- Echte Screenshots aus Home Assistant im README und auf dieser Website. Flurstücksgrenzen Hamburg auf einer echten Karte geprüft. An der Integration selbst ändert sich nichts.

## 0.2.0

- Die Flurstücksgrenzen wählst du jetzt im Editor, links unter den Zonen, und sie erscheinen sofort. Im Konfigurieren-Dialog sind sie nicht mehr.

## 0.1.2

- Beim Löschen von Shape Zones werden jetzt auch die Zonen und runden Weck-Zonen gelöscht. Vorher waren die Zonen nach erneutem Hinzufügen wieder da.

## 0.1.1

- Behoben: Shape Zones startete auf neueren Home-Assistant-Versionen nicht und ließ sich deshalb weder konfigurieren noch löschen.

## 0.1.0

Erste stabile Version. Sie enthält alles aus den vier Vorabversionen:

- Zonen-Editor in der Seitenleiste mit Straßenkarte und Satellitenbild, Ecken zum Ziehen, Hinzufügen und Löschen.
- Toleranz-Rand pro Zone, als hellerer Streifen auf der Karte sichtbar.
- Belegt- und Personen-Sensor pro Zone, ein Zonen-Sensor pro Person mit Abstand und Begründung in Klartext.
- Ereignisse `shape_zones_enter` und `shape_zones_leave`.
- Import aus GeoJSON und KML, Export als GeoJSON.
- Dashboard-Karte mit visuellem Editor.
- Amtliche Flurstücksgrenzen für zwölf Bundesländer, Österreich, Belgien und die Niederlande, oder eine eigene WMS-Ebene.
- Optionale runde Weck-Zone für neue Zonen.
- Dieselbe Straßenkarte wie in den Karten von Home Assistant (ab Home Assistant 2026.10), dunkel im dunklen Modus.
- Deutsch und Englisch.
