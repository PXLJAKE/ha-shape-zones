# FAQ

## Brauche ich noch normale Home-Assistant-Zonen?

Für Shape Zones nicht. Jede gezeichnete Zone gilt für alle Personen und Geräte, die du in den [Einstellungen](configuration.md) gewählt hast. Die Zone **Zuhause** bleibt, Home Assistant braucht sie. Eine runde Zone kann dem Handy helfen, seine Position zu schicken, siehe [So erkennt Shape Zones, wo du bist](wake-zone.md).

## Soll ich die Person oder das Gerät wählen?

Wenn möglich die Person. Home Assistant nimmt dann selbst das beste Gerät dieser Person. Ein Gerät wählst du, wenn es keine Person ist, zum Beispiel ein GPS-Tracker im Auto.

## Darf ich die Zone löschen, die Shape Zones in Home Assistant angelegt hat?

Ja, siehe [Darf ich den Kreis löschen?](wake-zone.md#darf-ich-den-kreis-loschen)

## Warum bleibt jemand „drin“, obwohl er knapp hinter dem Zaun steht?

Das ist der Toleranz-Rand. Verlassen zählt erst, wenn jemand weiter draußen ist als der Rand. Das Attribut `reason` des Zonen-Sensors sagt das auch, zum Beispiel *Noch in „Grundstück“: 6 m draußen, aber innerhalb des Toleranz-Rands von 10 m.* Im [Editor](usage/editor.md#toleranz-rand) kannst du den Rand kleiner machen.

## Warum ändert sich der Zonen-Sensor nicht?

Schau ins Attribut `reason`. Meist ist die Position zu ungenau, oder das Gerät meldet gar keine GPS-Position (zum Beispiel nur WLAN-Anwesenheit). In beiden Fällen bleibt der Zustand absichtlich, wie er war.

## Läuft es mit Home Assistant Container oder Core?

Ja. Shape Zones ist eine Integration, kein Add-on, und läuft deshalb auf jeder Installationsart.

## Geht es ohne Internet?

Die Berechnung ja. Die Karte im Editor und im Dashboard braucht Internet, weil die Kartenbilder von Kartendiensten kommen.
