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

# Create a round Home Assistant zone around every new shape zone, so phones
# (which can only watch circles) report their position when they get close.
CONF_WAKE_ZONE: Final = "wake_zone"
DEFAULT_WAKE_ZONE: Final = False

# Leaving a zone only counts once somebody is this far (metres) outside its
# edge. This stops "in, out, in" flickering when standing at the fence.
DEFAULT_TOLERANCE: Final = 10
MAX_TOLERANCE: Final = 100

# Action that asks the phones of people/devices for a fresh position.
SERVICE_REQUEST_POSITION: Final = "request_position"

EVENT_ENTER: Final = f"{DOMAIN}_enter"
EVENT_LEAVE: Final = f"{DOMAIN}_leave"
SIGNAL_ZONES_CHANGED: Final = f"{DOMAIN}_zones_changed"
STATE_OUTSIDE: Final = "outside"

# Optional extra map layer (WMS), e.g. cadastral parcel boundaries. Shown on
# top of the map in the editor and on the card. Stored as "<country>/<region>"
# (see overlays.py), "none", or "custom" with the URL and layer names entered
# by the user.
CONF_OVERLAY: Final = "overlay"
CONF_OVERLAY_URL: Final = "overlay_url"
CONF_OVERLAY_LAYERS: Final = "overlay_layers"
OVERLAY_NONE: Final = "none"
OVERLAY_CUSTOM: Final = "custom"
