# Fehlersuche

!!! note "Offen: Erfahrungen aus echten Installationen"
    Shape Zones ist neu. Die Ursachen unten sind aus der Funktionsweise abgeleitet, noch nicht aus vielen Meldungen. Fehlt etwas, [melde es gern](https://github.com/PXLJAKE/ha-shape-zones/issues).

## Shape Zones fehlt in der Seitenleiste

- Den Editor sehen nur **Admins**.
- Die Integration muss unter **Einstellungen → Geräte & Dienste** eingerichtet sein. Nur in HACS installieren reicht nicht.
- Prüfe, ob **Editor in der Seitenleiste anzeigen** in den [Einstellungen](configuration.md) aus ist. Der Link **Öffnen** bei den Shape-Zones-Geräten geht trotzdem.
- Nach Installation oder Update Home Assistant neu starten und die Seite im Browser neu laden.

## Die Karte ist grau oder zeigt „API KEY REQUIRED“

- Auf die neueste Shape-Zones-Version aktualisieren. Versionen vor 0.1.0-beta.2 nutzten eine Karte, die einen Schlüssel braucht.
- Mit Home Assistant älter als 2026.10 wird die CARTO-Karte genutzt. Prüfe, ob dein Browser oder ein Werbeblocker `basemaps.cartocdn.com` sperrt.
- Auf **Satellit** wechseln, um zu sehen, ob überhaupt Kartenbilder laden.

## Die Flurstücksgrenzen erscheinen nicht

- Weiter hineinzoomen. Die meisten Dienste liefern Grenzen erst ab einer bestimmten Zoomstufe, siehe [Tabelle](parcels.md#verfugbare-regionen).
- Prüfen, ob der Knopf **Zusatzebene** an ist.
- Im Editor links unter den Zonen prüfen, ob die Region gewählt ist, in der deine Zonen liegen.
- Die Dienste gehören den Vermessungsämtern und können wegen Wartung ausfallen.

## Eine Person ist nie in einer Zone

- Ist die Person oder das Gerät bei **Personen und Geräte** in den [Einstellungen](configuration.md) gewählt?
- Meldet sie überhaupt eine GPS-Position? Schau unter **Entwicklerwerkzeuge → Zustände** nach den Attributen `latitude` und `longitude`.
- Lies das Attribut `reason` ihres Zonen-Sensors, siehe [Sensoren und Automationen](usage/automations.md).

## Ereignisse kommen nicht an

Unter **Entwicklerwerkzeuge → Ereignisse** `shape_zones_enter` oder `shape_zones_leave` eintragen und **Lauschen starten**. Nach einem Neustart werden für Personen, die schon drin sind, keine Ereignisse ausgelöst. Das ist Absicht.

## Ins Protokoll schauen

**Einstellungen → System → Protokolle**, nach `shape_zones` suchen.
