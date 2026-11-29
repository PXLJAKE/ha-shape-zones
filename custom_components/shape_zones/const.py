"""Constants for Shape Zones."""

from __future__ import annotations

from typing import Final

DOMAIN: Final = "shape_zones"

# Which person / device_tracker entities are followed.
CONF_TRACKERS: Final = "trackers"

# Positions with a worse GPS accuracy (in metres) than this are ignored,
# so that a single bad fix cannot throw somebody out of a zone.
CONF_MAX_ACCURACY: Final = "max_accuracy"
DEFAULT_MAX_ACCURACY: Final = 100
MIN_MAX_ACCURACY: Final = 10
MAX_MAX_ACCURACY: Final = 1000

TRACKER_DOMAINS: Final = ("person", "device_tracker")

# Show the editor in the sidebar. When off, it is still reachable from the
# integration's devices ("Open" link) and later from the dashboard card.
CONF_SIDEBAR: Final = "show_in_sidebar"
DEFAULT_SIDEBAR: Final = True
PANEL_URL: Final = "shape-zones"

# Leaving a zone only counts once somebody is this far (metres) outside its
# edge. This stops "in, out, in" flickering when standing at the fence.
DEFAULT_TOLERANCE: Final = 10
MAX_TOLERANCE: Final = 100

EVENT_ENTER: Final = f"{DOMAIN}_enter"
EVENT_LEAVE: Final = f"{DOMAIN}_leave"
SIGNAL_ZONES_CHANGED: Final = f"{DOMAIN}_zones_changed"
STATE_OUTSIDE: Final = "outside"

# Optional extra map layer (WMS), e.g. cadastral parcel boundaries. Shown on
# top of the map in the editor and on the card. "custom" uses the URL and
# layer names entered by the user.
CONF_OVERLAY: Final = "overlay"
CONF_OVERLAY_URL: Final = "overlay_url"
CONF_OVERLAY_LAYERS: Final = "overlay_layers"
OVERLAY_NONE: Final = "none"
OVERLAY_CUSTOM: Final = "custom"
# Free open-data services, checked against their GetCapabilities.
# {year} is replaced with the current year, as the licence asks for the year
# the data was obtained.
OVERLAY_PRESETS: Final[dict[str, dict[str, str | int]]] = {
    "bw_alkis": {
        "url": "https://owsproxy.lgl-bw.de/owsproxy/ows/WMS_LGL-BW_ALKIS_Basis_Vertrieb",
        "layers": "nora:ALKIS_Basis_Vertrieb",
        "attribution": (
            'LGL-BW ({year}) <a href="https://www.govdata.de/dl-de/by-2-0">'
            "Datenlizenz Deutschland - Namensnennung - Version 2.0</a>, www.lgl-bw.de"
        ),
        # The service only draws between 1:100 and 1:50,000.
        "min_zoom": 14,
    },
}
