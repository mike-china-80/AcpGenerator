"""The frozen load-rule table of spec/acpgen.spec Part B sections 10.3 and 11.

One record per object kind, keyed by kind, with exactly seven fields:

    strategy, key_columns, compare, ordering, overlap, sql_template,
    odt_template

`sqlgen` iterates this table to build the load SQL of one object and `odtgen`
(task L5) iterates the same table to build the matching ODT data flow, so the
SQL and the ODT logic can never drift apart (section 11: "the SQL in `load/`
and the ODT data flow logic implement the same rules").

**The shape is frozen at task L3.** Task L4 appends the multi-active,
effectivity and record-tracking sections to `LOAD_RULES`, `KIND_ORDER`,
`SATELLITE_RULES` and to `sqlgen`; it adds no field, renames no field and
reorders nothing, so L4 is append-only on this module. A satellite type that is
not mapped in `SATELLITE_RULES` is refused with a coded
``GENERATE_RULE_MISSING`` instead of being generated with another kind's rules.

This module also owns the shared technical vocabulary the generators need -
the hash-key and technical column names, the hash sizes, the ghost record, the
control table, the pinned NLS format masks, and the **one** identifier allowlist
with its rejector used by `sqlgen`, `manifest` and (task L5) `odtgen`. It is a
leaf module: it imports `acpgen.errors`, `acpgen.model` and
`acpgen.presentation` only.
"""

import re
from dataclasses import dataclass

from . import errors, model, presentation

KIND_HUB = "hub"
KIND_LINK = "link"
KIND_SATELLITE = "satellite"

STRATEGY_INSERT_MISSING = "insert_missing"

COMPARE_HASH_KEY = "hash_key"
COMPARE_HASHDIFF = "hashdiff"

ORDER_CHANGE_TS = "change_ts"
ORDER_SCN = "scn"

PHASE_DDL = "ddl"
PHASE_LOAD = "load"
PHASES = (PHASE_DDL, PHASE_LOAD)

HK_PREFIX = "HK_"
HASHDIFF_COLUMN = "HASHDIFF"
LOAD_DTS_COLUMN = "LOAD_DTS"
RECORD_SOURCE_COLUMN = "RECORD_SOURCE"
CONSTRAINT_PREFIX = "PK_"

LOAD_DTS_TYPE = "TIMESTAMP(6)"
RECORD_SOURCE_TYPE = "VARCHAR2(100)"

HASH_BYTES = {"MD5": 16, "SHA1": 20, "SHA256": 32}
HASH_ALGORITHM_ORDER = ("MD5", "SHA1", "SHA256")
DEFAULT_HASH_ALGORITHM = "SHA256"

GHOST_LOAD_DTS = "TIMESTAMP '1900-01-01 00:00:00'"
GHOST_RECORD_SOURCE = "GHOST"

CONTROL_TABLE = "RDV_LOAD_CONTROL"
CONTROL_PHASE_INIT = "INIT"
CONTROL_PHASE_DELTA = "DELTA"
CONTROL_STATUS_RUNNING = "RUNNING"
CONTROL_STATUS_DONE = "DONE"
CONTROL_STATUS_FAILED = "FAILED"
OVERLAP_SECONDS = 60
SCN_COLUMN = "CDC_SCN"

TIMESTAMP_MASK = "YYYY-MM-DD HH24:MI:SS"
TIMESTAMP_NLS = "NLS_DATE_LANGUAGE=ENGLISH"
NUMBER_MASK = "FM9999999999999999999990.99999999999999999999"
NUMBER_NLS = "NLS_NUMERIC_CHARACTERS=''.,''"
TYPE_MASKS = (
    (("DATE", "TIMESTAMP"), (TIMESTAMP_MASK, TIMESTAMP_NLS)),
    (("NUMBER", "FLOAT", "BINARY_DOUBLE", "BINARY_FLOAT"), (NUMBER_MASK, NUMBER_NLS)),
)

IDENTIFIER_RE = re.compile(r"^[A-Z][A-Z0-9_]{0,127}$")
IDENTIFIER_PREVIEW = 24


@dataclass(frozen=True)
class LoadRule:
    """One load rule: how one object kind is inserted, keyed and ordered."""

    strategy: str
    key_columns: tuple
    compare: str
    ordering: tuple
    overlap: bool
    sql_template: str
    odt_template: str


LOAD_RULES = {
    KIND_HUB: LoadRule(
        strategy=STRATEGY_INSERT_MISSING,
        key_columns=("hash_key", "load_dts"),
        compare=COMPARE_HASH_KEY,
        ordering=(ORDER_CHANGE_TS, ORDER_SCN),
        overlap=True,
        sql_template="hub_insert_missing",
        odt_template="odt/dataflows/hub.py",
    ),
    KIND_LINK: LoadRule(
        strategy=STRATEGY_INSERT_MISSING,
        key_columns=("hash_key", "load_dts"),
        compare=COMPARE_HASH_KEY,
        ordering=(ORDER_CHANGE_TS, ORDER_SCN),
        overlap=True,
        sql_template="link_insert_missing",
        odt_template="odt/dataflows/link.py",
    ),
    KIND_SATELLITE: LoadRule(
        strategy=STRATEGY_INSERT_MISSING,
        key_columns=("hash_key", "load_dts"),
        compare=COMPARE_HASHDIFF,
        ordering=(ORDER_CHANGE_TS, ORDER_SCN),
        overlap=True,
        sql_template="satellite_insert_missing",
        odt_template="odt/dataflows/satellite.py",
    ),
}

KIND_ORDER = (KIND_HUB, KIND_LINK, KIND_SATELLITE)

RULE_FIELDS = (
    "strategy",
    "key_columns",
    "compare",
    "ordering",
    "overlap",
    "sql_template",
    "odt_template",
)

SATELLITE_RULES = {model.SATELLITE_STANDARD: KIND_SATELLITE}


def rule_for(kind):
    """Return the :class:`LoadRule` of ``kind``, or raise a coded refusal."""

    try:
        return LOAD_RULES[str(kind)]
    except KeyError:
        raise errors.GenerationError(
            "GENERATE_RULE_MISSING", f"no load rule for object kind {kind}"
        ) from None


def rule_for_satellite(satellite_type):
    """Return the :class:`LoadRule` of one satellite type, or raise."""

    kind = SATELLITE_RULES.get(str(satellite_type))
    if kind is None:
        raise errors.GenerationError(
            "GENERATE_RULE_MISSING",
            f"no load rule for satellite type {satellite_type}",
        )
    return LOAD_RULES[kind]


def kind_of_satellite(satellite_type):
    """Return the rule kind that covers ``satellite_type``, or raise."""

    kind = SATELLITE_RULES.get(str(satellite_type))
    if kind is None:
        raise errors.GenerationError(
            "GENERATE_RULE_MISSING",
            f"no load rule for satellite type {satellite_type}",
        )
    return kind


def hash_bytes(algorithm):
    """Return the byte width of one hash algorithm, or raise."""

    size = HASH_BYTES.get(str(algorithm))
    if size is None:
        raise errors.GenerationError(
            "GENERATE_HASH_ALGORITHM",
            f"unknown hash algorithm {algorithm}; expected one of "
            + ", ".join(HASH_ALGORITHM_ORDER),
        )
    return size


def type_mask(data_type):
    """Return the pinned ``(mask, nls_parameter)`` of one data type, or ``None``.

    A character type needs no mask; a date, timestamp or number type gets one,
    so the hash never depends on the session's date language or numeric
    characters (``BLK-NLS-HASH``).
    """

    upper = str(data_type or "").upper()
    for prefixes, mask in TYPE_MASKS:
        for prefix in prefixes:
            if upper.startswith(prefix):
                return mask
    return None


def reject(identifier, what="identifier"):
    """Return ``identifier`` when it matches the allowlist, or raise.

    One pattern and one rejector for the whole package: `sqlgen` calls it
    before placing a name in SQL, `manifest` before recording one, and
    `odtgen` (task L5) before emitting Python. A name that does not match is a
    coded refusal, never a quoting attempt: there is no escape routine, so an
    injection cannot be "repaired" into something that still parses.
    """

    text = str(identifier)
    if not IDENTIFIER_RE.match(text):
        preview = presentation.sanitize(text[:IDENTIFIER_PREVIEW])
        raise errors.GenerationError(
            "GENERATE_IDENTIFIER",
            f"{what} is not an allowlisted Oracle identifier: {preview}",
        )
    return text


def literal(text, what="value"):
    """Return a single-quoted SQL string literal, or raise.

    Used for the two conventions that are part of a hash expression rather than
    a bindable parameter (the business-key delimiter and the null replacement).
    Single quotes are doubled; a control character, a non-ASCII character or an
    empty value is refused.
    """

    value = str(text)
    if not value:
        raise _fail_literal(what, "is empty")
    for character in value:
        code = ord(character)
        if code < 0x20 or code == 0x7F:
            raise _fail_literal(what, "holds a control character")
        if code > 0x7E:
            raise _fail_literal(what, "is not plain ASCII")
    return "'" + value.replace("'", "''") + "'"


def _fail_literal(what, problem):
    return errors.GenerationError(
        "GENERATE_LITERAL", f"{what} {problem} and cannot enter generated SQL"
    )


def comment_text(text, width=None):
    """Return ``text`` safe for a SQL comment: one ASCII line, no line break."""

    cleaned = "".join(
        character if 0x20 <= ord(character) <= 0x7E else "?" for character in str(text)
    )
    if width is None:
        return cleaned
    return presentation.truncate(cleaned, int(width))
