# Mitmachen

Fehlermeldungen, Ideen und Pull Requests sind im [Repository auf GitHub](https://github.com/PXLJAKE/ha-shape-zones) willkommen.

## Einen Fehler melden

Eröffne ein [Issue](https://github.com/PXLJAKE/ha-shape-zones/issues) und gib an:

- deine Home-Assistant-Version und die Shape-Zones-Version
- was du erwartet hast und was passiert ist
- das Attribut `reason` des Zonen-Sensors, wenn jemand in der falschen Zone ist
- den Eintrag im Protokoll, falls es einen gibt

## Eine Flurstücks-Ebene vorschlagen

Bietet deine Region einen freien WMS-Dienst mit Flurstücksgrenzen, eröffne gern ein Issue mit Adresse, Layer-Name und Lizenz.

## Entwicklung

Du brauchst Python 3.13.

```bash
pip install -r requirements_test.txt
ruff check . && ruff format --check . && pytest
```

Die Integration liegt in `custom_components/shape_zones/`, Editor und Karte in deren Ordner `frontend/`.

Änderungen bitte als Pull Request. Jeder Pull Request wird automatisch geprüft: HACS-Validierung, hassfest, ruff und die Tests.

## An dieser Website arbeiten

Die Quellen dieser Website liegen im Ordner `website/` des Repositorys, die Seiten in `website/docs/en/` und `website/docs/de/`. Bitte beide Sprachen zusammen ändern.

```bash
cd website
pip install --require-hashes -r requirements.txt
mkdocs serve
```

`./build.sh` baut die Seite so, wie sie veröffentlicht wird.

## Lizenz

Shape Zones steht unter der [Apache-2.0-Lizenz](https://github.com/PXLJAKE/ha-shape-zones/blob/main/LICENSE).
