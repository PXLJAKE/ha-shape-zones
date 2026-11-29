"""Sanity checks for the built-in map layers."""

from __future__ import annotations

from custom_components.shape_zones.overlays import OVERLAYS, get_overlay


def test_all_layers_are_well_formed() -> None:
    """Every entry has a secure address without query, a layer and a credit line."""
    for country, regions in OVERLAYS.items():
        assert regions, country
        for key, layer in regions.items():
            assert layer.url.startswith("https://"), key
            assert "?" not in layer.url, key
            assert layer.layers and layer.name and layer.attribution, key
            assert 0 <= layer.min_zoom <= 19, key
            layer.attribution.format(year=2026)  # placeholders must be valid


def test_lookup_and_legacy_key() -> None:
    """Stored keys are found, the old key still works, unknown ones are None."""
    assert get_overlay("de/by").name == "Bayern"
    assert get_overlay("bw_alkis").name == "Baden-Württemberg"
    assert get_overlay("de/xx") is None
    assert get_overlay("none") is None
