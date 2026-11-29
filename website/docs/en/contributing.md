# Contributing

Bug reports, ideas and pull requests are welcome in the [repository on GitHub](https://github.com/PXLJAKE/ha-shape-zones).

## Report a problem

Open an [issue](https://github.com/PXLJAKE/ha-shape-zones/issues) and include:

- your Home Assistant version and the Shape Zones version
- what you expected and what happened
- the `reason` attribute of the zone sensor, if it is about a person in the wrong zone
- the log entry, if there is one

## Suggest a parcel layer

If your region offers a free WMS service with parcel boundaries, please open an issue with the address, the layer name and the licence.

## Development

You need Python 3.13.

```bash
pip install -r requirements_test.txt
ruff check . && ruff format --check . && pytest
```

The integration is in `custom_components/shape_zones/`, the editor and the card in its `frontend/` folder.

Please send changes as a pull request. Every pull request is checked automatically: the HACS validation, hassfest, ruff and the tests.

## Work on this website

The sources of this website are in the folder `website/` of the repository, with the pages in `website/docs/en/` and `website/docs/de/`. Please change both languages together.

```bash
cd website
pip install --require-hashes -r requirements.txt
mkdocs serve
```

`./build.sh` builds the site the way it is published.

## Licence

Shape Zones is published under the [Apache-2.0 licence](https://github.com/PXLJAKE/ha-shape-zones/blob/main/LICENSE).
