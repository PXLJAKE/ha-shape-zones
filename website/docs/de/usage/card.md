# Dashboard-Karte

Shape Zones lädt seine Karte selbst. Du musst keine Ressource hinzufügen.

![Die Dashboard-Karte](../../assets/card-de.png)

## Karte hinzufügen

1. Ein Dashboard öffnen und auf **Bearbeiten** tippen.
2. **Karte hinzufügen**, dann nach **Shape Zones** suchen.
3. Optionen wählen und speichern.

## Optionen

| Option | Standard | Wofür |
|---|---|---|
| `title` | keiner | Überschrift über der Karte |
| `height` | 300 | Kartenhöhe in Pixeln (120 bis 1000) |
| `show_list` | true | Liste der Zonen unter der Karte, mit wer drin ist |
| `satellite` | false | Satellitenbild statt Straßenkarte |

In YAML:

```yaml
type: custom:shape-zones-card
title: Zonen
height: 300
show_list: true
satellite: false
```

Die Karte zeigt die Zonen mit ihrem Toleranz-Rand, die beobachteten Personen als runde Markierungen und, wenn eingeschaltet, die [Flurstücksgrenzen](../parcels.md). Admins sehen zusätzlich den Link **Bearbeiten**, der den Editor öffnet. Alle, die das Dashboard sehen, sehen die Karte, Zonen ändern können nur Admins.
