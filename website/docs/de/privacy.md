# Datenschutz und Ressourcen

## Was zu Hause bleibt

- Zonen, Positionen und Sensoren bleiben in deinem Home Assistant. Die Zonen liegen in `/config/.storage/`.
- Shape Zones hat kein Konto, keine Cloud und keine Statistik.
- Editor und Karte gehören zur Integration. Nur die Kartenbibliothek Leaflet liegt als Datei bei, nichts wird von einem CDN geladen.

## Was der Browser von außen lädt

Die Kartenbilder müssen irgendwoher kommen. Dein **Browser** (nicht Home Assistant) lädt sie von:

| Was | Woher | Wann |
|---|---|---|
| Straßenkarte | Kartendienst von Home Assistant selbst (Home Assistant 2026.10 oder neuer), sonst CARTO | immer, außer Satellit ist gewählt |
| Satellitenbild | Esri World Imagery | wenn **Satellit** gewählt ist |
| Flurstücksgrenzen | Dienst der gewählten Region | nur wenn eingeschaltet, siehe [Flurstücksgrenzen](parcels.md) |

Diese Dienste sehen die IP-Adresse deines Browsers und welchen Kartenausschnitt du ansiehst, wie bei jeder Online-Karte. Sie sehen nicht, wer in welcher Zone ist.

## Wer was darf

- Editor und jede Änderung an Zonen: **nur Admins**.
- Karte und Sensoren: alle, die sie in Home Assistant sehen dürfen.

## Ressourcen

- **Keine Abfragen im Hintergrund.** Shape Zones rechnet nur, wenn Home Assistant einen neuen Zustand einer beobachteten Person oder eines Geräts meldet oder eine Zone sich ändert.
- **Einfache Rechnung.** Eine Position gegen eine Zone zu prüfen geht schnell, auch bei vielen Ecken. Positionen weit weg werden vorher mit einem einfachen Rechteck-Test aussortiert.
- **Wenig Schreiben.** Die Zonen-Sensoren halten den langen Begründungstext aus dem Verlauf heraus, damit die Datenbank nicht mit jeder Position wächst.
- **Keine Zusatzpakete.** Shape Zones nutzt nur, was Home Assistant mitbringt.
