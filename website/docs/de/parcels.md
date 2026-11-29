# Flurstücksgrenzen

Damit du dein Grundstück genau nachzeichnen kannst, blendet Shape Zones auf Wunsch die amtlichen Flurstücksgrenzen (Liegenschaftskataster) über der Karte ein. Die Daten kommen als Open Data direkt vom Vermessungsamt. Shape Zones speichert nichts davon.

## Einschalten

1. **Shape Zones** in der Seitenleiste öffnen.
2. Links unter der Zonenliste bei **Flurstücksgrenzen** deine Region wählen. Die Liste ist nach Ländern sortiert.

Die Grenzen erscheinen sofort, ohne Neustart. Im Editor und auf der Karte schaltet der Knopf **Zusatzebene** sie ein und aus. Sie erscheinen erst, wenn du weit genug hineinzoomst. Wie weit, hängt vom Dienst ab, siehe Tabelle.

![Echte Flurstücksgrenzen in Hamburg auf der Straßenkarte](../assets/parcels-hamburg-karte.jpg)

![Dieselbe Stelle auf dem Satellitenbild](../assets/parcels-hamburg-satellit.jpg)

![Auf dem Handy](../assets/parcels-hamburg-handy.png){ width="300" }

*Echte Bilder aus Home Assistant: Hamburg-Eppendorf mit den amtlichen Flurstücksgrenzen (Freie und Hansestadt Hamburg, Landesbetrieb Geoinformation und Vermessung, dl-de/by-2-0).*

## Verfügbare Regionen

Alle Dienste wurden anhand ihrer eigenen Dienstbeschreibung geprüft. Auf einer echten Karte gesehen wurden die Grenzen bisher für Baden-Württemberg und Hamburg.

| Land | Region | Anbieter | Lizenz | Sichtbar ab Zoom |
|---|---|---|---|---|
| Deutschland | Baden-Württemberg | LGL-BW | dl-de/by-2-0 | 14 |
| Deutschland | Bayern | Bayerische Vermessungsverwaltung | CC BY 4.0 | 17 |
| Deutschland | Berlin | Geoportal Berlin | dl-de/zero-2-0 | 15 |
| Deutschland | Brandenburg | GeoBasis-DE/LGB | dl-de/by-2-0 | 16 |
| Deutschland | Bremen | Landesamt GeoInformation Bremen | CC BY 4.0 | 15 |
| Deutschland | Hamburg | LGV Hamburg | dl-de/by-2-0 | 15 |
| Deutschland | Niedersachsen | LGLN | CC BY 4.0 | 17 |
| Deutschland | Nordrhein-Westfalen | Geobasis NRW | dl-de/zero-2-0 | 17 |
| Deutschland | Rheinland-Pfalz | LVermGeo RP | dl-de/by-2-0 | 17 |
| Deutschland | Saarland | LVGL Saarland | dl-de/by-2-0 | 16 |
| Deutschland | Sachsen | GeoSN | dl-de/by-2-0 | 15 |
| Deutschland | Sachsen-Anhalt | LVermGeo ST | dl-de/by-2-0 | 15 |
| Österreich | ganzes Land | BEV | CC BY 4.0 | 14 |
| Belgien | ganzes Land | FOD Financiën / SPF Finances | CC BY 4.0 | 16 |
| Belgien | Flandern | Digitaal Vlaanderen | siehe Anbieter | 17 |
| Belgien | Wallonien | SPW | siehe Anbieter | 15 |
| Niederlande | ganzes Land | Kadaster / PDOK | siehe Anbieter | 17 |

Den vorgeschriebenen Quellenvermerk jedes Anbieters zeigt die Karte unten an, solange die Ebene eingeschaltet ist.

!!! note "Offen: fehlende Regionen"
    Noch nicht dabei sind Hessen, Thüringen, Mecklenburg-Vorpommern und Schleswig-Holstein, weil sich kein freier Dienst bestätigen ließ. Die Schweiz fehlt, weil ihr Dienst die Zahl der Anfragen begrenzt, Spanien, weil sein Dienst keine Kartenkacheln liefert. Andere Länder wurden noch nicht geprüft. Kennst du einen freien WMS-Dienst für deine Region, [melde ihn gern](https://github.com/PXLJAKE/ha-shape-zones/issues).

## Eigene WMS-Ebene

Für andere Regionen am Ende der Liste **Eigene WMS-Ebene** wählen, Folgendes eintragen und **Speichern**:

- **WMS-Adresse**: beginnt mit `https://`, ohne den Teil ab `?`.
- **Layer-Namen**: Name des Layers aus dem Dienst, mehrere mit Komma getrennt.

Der Dienst muss die Projektion EPSG:3857 anbieten. Die WMS-Adresse und die Layer-Namen findest du meist im Geoportal deines Landes unter „Dienste“ oder „Download“.
