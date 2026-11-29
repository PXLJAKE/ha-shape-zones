# Shape Zones

**Zonen in beliebiger Form für Home Assistant.**

Zonen in Home Assistant sind Kreise. Ein langes Grundstück, ein Hof, der Garten hinter dem Haus oder ein Firmengelände sind es selten. Mit Shape Zones zeichnest du die echte Form auf der Karte, und Home Assistant sagt dir, wer drin ist.

![Der Zonen-Editor](../assets/editor-de.png)

*Die Bilder sind mit Beispieldaten und eingeschalteter Zusatzebene entstanden. Die Flurstückslinien stammen von einem Beispieldienst und zeigen keine echten Grundstücke. In Home Assistant siehst du darunter die Straßenkarte oder das Satellitenbild und die amtlichen Grenzen deiner Region.*

## Was Shape Zones kann

- **Ein Zonen-Editor** in der Seitenleiste: Ecken auf Karte oder Satellitenbild antippen, an die richtige Stelle ziehen, später Ecken hinzufügen oder löschen.
- **Ein Toleranz-Rand** pro Zone, damit jemand am Zaun nicht ständig rein und raus springt. Der Rand ist als hellerer Streifen um die Zone zu sehen.
- **Sensoren**: pro Zone ein Belegt-Sensor und die Anzahl Personen, pro Person die Zone, in der sie ist, mit Abstand zum Rand und einer Begründung in Klartext.
- **Ereignisse** `shape_zones_enter` und `shape_zones_leave` für Automationen.
- **Import** aus GeoJSON und KML (Google My Maps, Google Earth) und **Export** als GeoJSON.
- **Eine Dashboard-Karte**, die die Zonen zeigt und wer wo ist.
- **Amtliche Flurstücksgrenzen** als zuschaltbare Kartenebene für viele Regionen in Deutschland, Österreich, Belgien und den Niederlanden, oder ein eigener WMS-Dienst.
- **Eine optionale runde Weck-Zone**, damit die Handy-App in der Nähe ihre Position meldet (siehe [Handys und die Weck-Zone](wake-zone.md)).

Deutsch und Englisch, automatisch passend zur Sprache deines Home Assistant.

## Sparsam

Shape Zones fragt nichts regelmäßig ab. Es rechnet nur, wenn Home Assistant eine neue Position einer ausgewählten Person oder eines Geräts meldet oder du eine Zone änderst. Es gibt keine zusätzlichen Python-Pakete. Ein Raspberry Pi reicht. Mehr dazu unter [Datenschutz und Ressourcen](privacy.md).

![Auf dem Handy im dunklen Modus](../assets/phone-dark-de.png){ width="300" }

## Nächste Schritte

1. [Shape Zones installieren](installation.md)
2. [Einstellungen wählen](configuration.md)
3. [Die erste Zone zeichnen](usage/editor.md)
