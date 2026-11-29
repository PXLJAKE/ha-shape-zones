# Handys und die Weck-Zone

## Warum Handys einen Kreis brauchen

Die Home-Assistant-App schickt ihre Position nicht ständig, das würde den Akku leeren. Das Betriebssystem des Handys kann nur **Kreise** überwachen und weckt die App, wenn du einen überquerst. Von der Form, die du in Shape Zones gezeichnet hast, weiß es nichts.

Shape Zones selbst braucht keinen Kreis. Es nimmt jede Position, die die App schickt. Liegt deine Zone aber weit weg von allen runden Zonen, schickt das Handy dort unter Umständen einfach keine Position.

## Die Weck-Zone

Mit der Option **Runde Weck-Zone für neue Zonen anlegen** (siehe [Einstellungen](configuration.md)) legt Shape Zones um jede **neu gezeichnete** Zone eine normale Home-Assistant-Zone an:

- Sie heißt wie deine Zone plus „(Shape Zones)“, zum Beispiel *Arbeit (Shape Zones)*.
- Sie umfasst die ganze Zone plus Toleranz-Rand plus 50 m und hat mindestens 100 m Radius.
- Änderst du die Zone, wandert der Kreis mit. Löschst du die Zone oder Shape Zones selbst, wird auch der Kreis gelöscht.
- Liegt die Zone schon ganz in einer bestehenden Zone, zum Beispiel **Zuhause**, wird kein Kreis angelegt.

Zonen, die es schon vor dem Einschalten gab, bekommen keinen Kreis. Lösche sie und zeichne sie neu, oder lege selbst einen Kreis unter **Einstellungen → Bereiche, Labels & Zonen → Zonen** an.

## Darf ich den Kreis löschen?

Ja. Er ist eine normale Zone. Shape Zones legt ihn für diese Zone nicht neu an. Deine Zone funktioniert weiter, nur meldet das Handy dort vielleicht seltener.

## Ändert sich dadurch meine Person?

Der Kreis ist eine normale Zone. Deine Person zeigt ihn deshalb als Ort an, solange du drin bist, zum Beispiel „Arbeit (Shape Zones)“ statt „Abwesend“. Die Sensoren von Shape Zones hängen nicht davon ab.

!!! note "Offen: nicht auf echten Handys gemessen"
    Wie oft ein Handy seine Position schickt, hängt vom Handy, den App-Einstellungen und dem Betriebssystem ab. Wie viel die Weck-Zone hilft, wurde noch nicht gemessen.
