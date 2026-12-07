"""The ``achat_web`` purchase component: offline, fixture-only, gate-terminated.

Fifteen declared modules (plan section 5, rule ``AR-20``), and no action module
under any name: the purchase stops at gate 2, which records an authorisation and
executes nothing (``DEV-WEB-1``, ``BLK-WEB-PAY``).

Increment ``I2a`` lands the frozen contract only - the two key sets, the nine
step names, the exit surface, the parser and the declared-module literal. The
pipeline, the extractors and the report land in later increments, so no module
here reaches a transport and ``--help`` is the only surface this increment ships.
"""

__version__ = "0.1.0"

LOGGER_NAME = "achat_web"
