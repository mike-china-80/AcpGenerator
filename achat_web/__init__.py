"""The ``achat_web`` purchase component: offline, fixture-only, gate-terminated.

Every page this component reads arrives through the recorded transport seam, so
no live egress exists on any exercised path and the egress rail stays reserved by
``BLK-WEB-EGRESS`` (plan section 11); the component carries no action module
under any name, because the purchase stops at gate 2, which records an
authorisation and executes nothing - that rail staying reserved by
``BLK-WEB-PAY`` (``DEV-WEB-1``).

Fifteen modules are declared (plan section 5, rule ``AR-20``). Increment ``I2a``
lands the frozen contract only - the two key sets, the nine step names, the exit
surface, the parser and the declared-module literal. The pipeline, the extractors
and the report land in later increments, so ``--help`` is the only surface this
increment ships.
"""

__version__ = "0.1.0"

LOGGER_NAME = "achat_web"
