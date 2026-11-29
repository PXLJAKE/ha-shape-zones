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
