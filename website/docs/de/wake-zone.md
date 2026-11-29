# So erkennt Shape Zones, wo du bist

Diese Seite erklärt, wann dein Handy überhaupt eine Position schickt, was die runden Weck-Kreise damit zu tun haben und wie Shape Zones beim Ankommen nachhilft.

## Zwei getrennte Dinge

1. **Wann eine Position ankommt.** Das entscheidet die Home-Assistant-App auf dem Handy, nicht Shape Zones.
2. **Was Shape Zones mit einer Position macht.** Jede Position ist ein Punkt mit einer Genauigkeit. Shape Zones prüft diesen Punkt gegen alle gezeichneten Formen gleichzeitig. Mehr fragt es nicht ab, es rechnet nur, wenn ein Punkt kommt.

Liegen Zonen ineinander, zum Beispiel „Haustür“ in „Grundstück“, ist man an der Haustür in beiden. Beide Belegt-Sensoren sind dann an. Der Zonen-Sensor der Person zeigt die kleinste Zone, also „Haustür“. Im Garten ist nur „Grundstück“ belegt.

## Wie oft schickt ein Handy seine Position?

Die App schickt ihre Position nicht ständig, das würde den Akku leeren. Gemessen an einem iPhone mit der Home-Assistant-App:

| Situation | Abstand zwischen zwei Positionen |
|---|---|
| tagsüber, Handy in der Tasche | etwa alle 15 Minuten |
| Handy liegt still, zum Beispiel nachts | auch mehrere Stunden |
| Handy wird benutzt | teils jede Minute |
| Betreten oder Verlassen eines **Kreises** | sofort |

Die Genauigkeit lag meist zwischen 8 und 22 m. Viele Updates enthielten exakt dieselbe Position wie das vorige, das iPhone hatte also nicht neu gemessen.

Android-Handys können mehr: In der App gibt es einen Hochgenauigkeitsmodus, den man auf eine Zone beschränken kann. Das iPhone hat keinen solchen Modus.

## Warum Kreise?

iPhone und Android können von sich aus nur **Kreise** überwachen. Betrittst oder verlässt du einen Kreis, weckt das Betriebssystem die App, und die schickt sofort deine Position. Von der Form, die du in Shape Zones gezeichnet hast, weiß das Handy nichts.

## Die Weck-Kreise

Mit der Option **Runde Weck-Zonen für neue Zonen anlegen** (siehe [Einstellungen](configuration.md)) legt Shape Zones um jede **neu gezeichnete** Zone normale Home-Assistant-Zonen an:

- **Kompakte Zonen** bekommen einen Kreis, zum Beispiel *Garten (Shape Zones)*.
- **Lange Zonen** bekommen bis zu drei Kreise hintereinander, zum Beispiel *Grundstück 1/3 (Shape Zones)* bis *3/3*. Dafür wird die Form entlang ihrer längsten Richtung in gleich lange Stücke geteilt. Jeder Kreis umfasst sein Stück.
- Jeder Kreis ist so groß wie sein Stück plus Toleranz-Rand plus 30 m, mindestens aber 100 m. Kleinere Kreise bemerkt ein Handy schlecht.
- Im Editor siehst du die Kreise als **gestrichelte Ringe** um die Zone.
- Wo schon eine bestehende Zone, zum Beispiel **Zuhause**, einen Kreis ganz abdeckt, wird er nicht angelegt.
- Änderst du die Form, wandern die Kreise mit. Aus einem Kreis können drei werden und umgekehrt. Löschst du die Zone oder Shape Zones selbst, werden auch die Kreise gelöscht.

**Ein Beispiel:** Ein Grundstück ist 300 m lang und 50 m breit. Ein einzelner Kreis bräuchte etwa 200 m Radius, und das Handy würde weit vor dem Grundstück geweckt. Drei Kreise mit je etwa 100 m Radius liegen viel enger an. Beim Wegfahren bist du früher aus allen Kreisen draußen, und das „weg“ kommt schneller.

![Zwei Beispielzonen mit ihren Weck-Kreisen](../assets/wake-circles-de.png)

*Echtes Bild aus Home Assistant: Das lange „Grundstück“ (blau, 280 × 40 m) bekommt drei Weck-Kreise mit je 100 m Radius, der kompakte „Garten“ (grün) einen. Die Kreise erscheinen im Editor als gestrichelte Ringe. Beispielzonen in Hamburg-Eppendorf, Flurstücksgrenzen: Freie und Hansestadt Hamburg, Landesbetrieb Geoinformation und Vermessung, dl-de/by-2-0.*

Zonen, die es schon vor dem Einschalten gab, bekommen keine Kreise. Lösche sie und zeichne sie neu, oder lege selbst Kreise unter **Einstellungen → Bereiche, Labels & Zonen → Zonen** an.

## Beim Ankommen nachfragen

Beim Betreten eines Kreises kommt eine Position, aber meist bist du da noch nicht in der Form. Bis das Handy von selbst die nächste schickt, können 15 Minuten vergehen. Deshalb fragt Shape Zones nach:

1. Du betrittst einen Weck-Kreis. Die App schickt sofort deine Position (Sekunde 0).
2. Bist du noch nicht in der Form, bittet Shape Zones die App **nach 30, 60 und 120 Sekunden** um eine frische Position.
3. Es hört früher auf, sobald du in einer Zone mit eingeschaltetem Nachfragen bist oder die Kreise wieder verlassen hast.

Das passiert pro Person und Ankunft nur einmal, auch wenn sich mehrere Zonen überlappen. Erst wenn du die Kreise wieder verlassen hast, kann eine neue Ankunft beginnen. Neu zeichnen oder ein Neustart lösen nie ein Nachfragen aus.

Nachfragen nutzt den Befehl `request_location_update` der Home-Assistant-App. Das ist eine stille Push-Nachricht. Sie funktioniert auf iPhone und Android und kostet kaum Akku.

Jede Zone hat im Editor den Schalter **Beim Ankommen die Position nachfragen**. Er ist an, wenn du nichts änderst. Schalte ihn bei kleinen Zonen innerhalb einer größeren aus. Ein Beispiel ist „Haustür“ in „Grundstück“: Für das Ankommen reicht es, in „Grundstück“ zu sein.

!!! note "Voraussetzung"
    Nachfragen geht nur bei Personen oder Geräten, hinter denen die Home-Assistant-App steckt. Bei anderen Trackern, zum Beispiel WLAN-Anwesenheit, passiert nichts.

## Beim Verlassen

Verlässt du einen Kreis, schickt die App sofort deine Position. Sie liegt dann außerhalb des Kreises und damit auch außerhalb der Form. Shape Zones setzt dich also im selben Moment auf „draußen“. Das Handy merkt das Verlassen meist erst, wenn du ein Stück über den Rand hinaus bist. Das dauert ein paar Sekunden bis wenige Minuten.

Gehst du dagegen nur vom Grundstück auf die Straße und bleibst im Kreis, merkt Shape Zones das erst mit der nächsten normalen Position.

## Position jetzt abfragen

Für Automationen gibt es die Aktion **Shape Zones: Position jetzt abfragen** (`shape_zones.request_position`). Sie bittet die App der gewählten Personen sofort um eine frische Position. Das ist praktisch vor einer wichtigen Entscheidung, zum Beispiel beim Klingeln:

```yaml
actions:
  - action: shape_zones.request_position
    data:
      entity_id: person.jake
  - delay: "00:00:10"
  - condition: state
    entity_id: binary_sensor.haustur_occupied
    state: "on"
  - action: lock.unlock
    target:
      entity_id: lock.haustur
```

!!! warning "Türen nicht nur über GPS öffnen"
    Eine Handy-Position kann 20 m oder mehr danebenliegen. Nimm eine Zone für eine Tür deshalb nur als **eine** Bedingung, zusammen mit etwas Sicherem: Klingeln, ein Knopf in der App, das Handy im eigenen WLAN oder ein NFC-Tag.

## Wie viele Zonen überwacht ein Handy?

- **iPhone:** höchstens 20 Kreise pro App. Die Home-Assistant-App wählt bei jeder neuen Position die 20 Zonen aus, die dir am nächsten sind. Du kannst also auch 40 Zonen über ganz Deutschland verteilt haben, weit entfernte werden aktiv, sobald du in die Nähe kommst. Eine Zone unter 100 m Radius zählt dabei dreifach. Quelle: [Forum-Antwort eines App-Entwicklers](https://community.home-assistant.io/t/ios-tracking-20-zone-limit/333335).
- **Android:** die ersten 100 Zonen. Quelle: [Companion-App-Doku](https://companion.home-assistant.io/docs/core/location/).

Deshalb legt Shape Zones höchstens drei Kreise pro Zone an.

## Was, wenn Home Assistant die Zonen ändert?

Home Assistant hat keine offizielle Schnittstelle, über die eine Erweiterung Zonen anlegen kann. Shape Zones legt die Weck-Kreise deshalb über einen internen Teil der Zonen-Integration an. Der hat sich zwischen Home-Assistant-Versionen schon einmal geändert und kann sich wieder ändern.

Shape Zones prüft das bei jedem Anlegen, Ändern und Löschen. Passt etwas nicht, lässt es die Kreise einfach weg und schreibt eine Warnung ins Log. Deine gezeichnete Zone wird trotzdem gespeichert und funktioniert weiter, nur das Handy wird in der Nähe dann nicht extra geweckt. Melde die Warnung bitte als [Issue](https://github.com/PXLJAKE/ha-shape-zones/issues), dann passe ich das an.

## Darf ich den Kreis löschen?

Ja, es sind normale Zonen. Löschst du einen der Kreise einer Zone, entfernt Shape Zones bei der nächsten Änderung dieser Zone auch die übrigen und legt für sie keine neuen mehr an. Deine Zone funktioniert weiter, nur meldet das Handy dort vielleicht seltener.

## Ändert sich dadurch meine Person?

Die Kreise sind normale Zonen. Deine Person zeigt sie deshalb als Ort an, solange du drin bist, zum Beispiel „Arbeit (Shape Zones)“ statt „Abwesend“. Die Sensoren von Shape Zones hängen nicht davon ab.
