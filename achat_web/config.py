"""The frozen configuration of the purchase component: what it is, what it may be.

``DECLARED_MODULES`` is the one literal of its kind (``AR-20``, ``AR-21``): the
fifteen modules of the component, ``actions`` among the names it does not carry,
because no action surface exists at all - the purchase ends at gate 2, the rail
staying reserved by ``BLK-WEB-PAY`` (``DEV-WEB-1``). The literal is declared here
and nowhere else, and the file-set equality is measured at the greatest landing
that creates a member of the set - so a landing that adds a module moves the
measurement, never this tuple.

The provider is chosen by environment variable and defaults to ``mock`` while no
key is supplied (``D-24``): the whole suite runs without an API key and without a
live call, and real calls stay reserved by ``BLK-WEB-LLM`` until that bound is
re-decided.
"""

#: The run kind the purchase persists under. One run of this kind carries the
#: nine steps of ``models.STEP_NAMES``.
RUN_KIND = "achat-web"

#: The fifteen modules of the component, sorted. ``actions`` is absent by design:
#: the purchase stops at gate 2 and no cart, checkout or adapter exists.
DECLARED_MODULES = (
    "__init__",
    "__main__",
    "cli",
    "config",
    "console",
    "errors",
    "extract",
    "fetch",
    "models",
    "normalize",
    "pipeline",
    "providers",
    "rank",
    "report",
    "sources",
)

#: ``ACHAT_LLM_PROVIDER=mock|mistral``, defaulting to the mock provider until a
#: key is supplied (request section 9).
PROVIDER_VARIABLE = "ACHAT_LLM_PROVIDER"
DEFAULT_PROVIDER = "mock"

#: ``--sources`` defaults to five (request section 6), and the retained set is
#: the top five by rank (``D-18``).
DEFAULT_SOURCES = 5
RETAINED_OFFERS = 5
