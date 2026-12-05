"""The achat web-purchase CLI: run state, transcripts and monitoring.

Twelve verbs, no network listener, no third-party dependency. ``achat`` is a
separate distribution entry point and imports nothing from ``acpgen``: the two
programmes share conventions, never code beyond the state root name.
"""

__version__ = "0.1.0"

LOGGER_NAME = "achat"
