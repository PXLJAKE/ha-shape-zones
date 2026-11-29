# Zonen zeichnen

Öffne **Shape Zones** in der Seitenleiste. Hast du den Eintrag ausgeschaltet, nimm den Link **Öffnen** bei einem der Shape-Zones-Geräte unter **Einstellungen → Geräte & Dienste → Shape Zones**.

![Die Übersicht mit zwei Zonen](../../assets/overview-de.png)

## Neue Zone zeichnen

1. **Neue Zone** antippen.
2. Die Ecken auf der Karte nacheinander antippen. Es braucht mindestens drei. **Rückgängig** entfernt die letzte Ecke.
3. **Fertig** antippen.
4. Der Zone einen **Namen** geben, wenn du magst auch eine Farbe und ein Symbol.
5. **Speichern**.

Oben rechts wechselst du zwischen **Karte** und **Satellit**. Auf dem Satellitenbild sind Zäune und Hecken oft besser zu sehen.

## Zone ändern

Die Zone in der Liste oder auf der Karte antippen.

- **Ecke verschieben:** ziehen.
- **Ecke hinzufügen:** einen der kleinen Punkte in der Mitte einer Kante ziehen oder antippen.
- **Ecke löschen:** antippen, dann **Ecke löschen**.
- **Zone löschen:** **Löschen**, dann bestätigen.

![Eine Zone bearbeiten](../../assets/editor-de.png)

## Toleranz-Rand

Positionen springen ein wenig, auch wenn man still steht. Ohne Rand wäre jemand am Zaun drin, draußen, wieder drin.

Der Toleranz-Rand verhindert das: **Betreten** zählt, sobald die Position innerhalb der gezeichneten Form liegt. **Verlassen** zählt erst, wenn sie mehr als den Rand außerhalb liegt. Der hellere Streifen um die Zone auf der Karte zeigt genau diesen Bereich. Er passt sich beim Bearbeiten an den Schieberegler und die Ecken an.

Standard sind 10 m, höchstens 100 m.

## Überlappende Zonen

Zonen dürfen sich überlappen, zum Beispiel „Grundstück“ und darin „Garten“. Eine Person ist dann in beiden Zonen. Die Belegt-Sensoren beider Zonen sind an. Der Zonen-Sensor der Person zeigt die **kleinste** Zone, weil sie am genauesten ist.

## Import und Export

- **Importieren** liest eine GeoJSON- oder KML-Datei, zum Beispiel aus Google My Maps oder Google Earth. Du siehst, was gefunden und was übersprungen wurde. Gespeichert wird erst mit **Alle übernehmen**. Eine Datei darf bis zu 2 MB groß sein und bis zu 100 Flächen enthalten.
- **Exportieren** lädt alle Zonen als eine GeoJSON-Datei herunter, zum Beispiel als Sicherung oder für ein anderes Home Assistant.

## Grenzen

- Bis zu 2.000 Ecken pro Zone, Löcher eingerechnet.
- Eine Zone darf höchstens 50 km breit und hoch sein.
