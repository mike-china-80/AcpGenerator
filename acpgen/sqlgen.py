"""DDL and load SQL generation (spec/acpgen_and_monitor.spec Part B sections
10.1-10.4 and 11).

Two phases, one DDL group file per non-empty object kind, one load file per
object and a batch reference::

    ddl/00_control.sql     RDV_LOAD_CONTROL (section 10.4), always written
    ddl/10_hubs.sql        one CREATE TABLE per hub, then its ghost row
    ddl/20_links.sql       one CREATE TABLE per link, then its ghost row
    ddl/30_satellites.sql  one CREATE TABLE per satellite, then its ghost row

A group file exists only when the model holds an object of that kind: an empty
group writes no file, so the tree is exactly the artifacts the manifest names.
    load/<OBJECT>.sql      initial load, then the micro-batch delta
    load/run_batch.sql     the ordered reference orchestration of one batch

Every rule of section 10 has exactly one place in this module:

- **hash keys (10.1).** ``STANDARD_HASH`` over the business key normalized as
  ``UPPER(TRIM(NVL(TO_CHAR(col), null_replacement)))``, columns concatenated
  with ``bk_delimiter`` in declared order. A date, timestamp or number column
  gets the pinned format mask and NLS parameter of
  :func:`acpgen.rules.type_mask`, so the expression does not depend on the
  session's date language or numeric characters. ``BLK-NLS-HASH`` records the
  gap: the expression is textually pinned, its behaviour under a real session
  is not proven here.
- **hash and hashdiff types.** ``RAW(32)`` for SHA256, ``RAW(20)`` for SHA1,
  ``RAW(16)`` for MD5.
- **technical columns (10.2).** hub ``HK, BK..., LOAD_DTS, RECORD_SOURCE``;
  link ``HK, HK_<hub>..., LOAD_DTS, RECORD_SOURCE``; standard satellite
  ``HK, LOAD_DTS, HASHDIFF, attributes..., RECORD_SOURCE``. The primary key is
  read from :data:`acpgen.rules.LOAD_RULES` ``key_columns``: a hub and a link
  get ``(HK, LOAD_DTS)`` and a satellite gets ``(HK, LOAD_DTS)`` too, so task
  L4 obtains ``(HK, LOAD_DTS, subsequence...)`` by appending a rule, not by
  editing these templates.
- **hash-key column names.** ``HK_`` plus the object name with its configured
  kind prefix removed: ``HUB_CUSTOMER`` becomes ``HK_CUSTOMER`` and
  ``LNK_ORDER_PRODUCT`` becomes ``HK_ORDER_PRODUCT``. A link or a satellite
  computes its parent's key column from the parent name with the same
  function, so the two sides cannot disagree.
- **ghost records (10.2).** one ghost row per table: hash key of zeros,
  ``LOAD_DTS`` 1900-01-01, ``RECORD_SOURCE`` ``GHOST``. Business-key and
  attribute columns stay NULL on purpose - the ghost row carries no business
  value - and are therefore declared nullable.
- **load patterns (10.3).** INSERT-missing only, no ``MERGE`` anywhere. A hub
  and a link insert the hash keys the target does not hold yet, one row per
  key and per batch: ``first_seen`` groups by the hash key **alone** and
  projects the business key of that key's first appearance through ``KEEP
  (DENSE_RANK FIRST ORDER BY LOAD_DTS, CDC_SCN)``, so two source rows that
  normalize to one hash key can never become two inserted rows. A standard
  satellite inserts **every** changed version of a hash key in the batch: one
  representative per ``(hash key, LOAD_DTS)`` pair, kept when its ``HASHDIFF``
  differs from the version before it in ``(CDC_TS, CDC_SCN)`` order or from
  the latest value already stored, so a batch that updates one key twice keeps
  both versions instead of collapsing them to the last one.
- **initial load and micro-batch (10.4).** one file carries both: statement 1
  is the initial load (the whole view, history included) and statement 2 is
  the delta: rows at or after ``watermark_ts`` minus the overlap **or** rows
  whose ``CDC_SCN`` is beyond ``watermark_scn``, so a late-arriving row with an
  older timestamp is still picked up.
  ``LOAD_DTS`` is the row's ``CDC_TS``, so it is derived deterministically from
  the source and no timestamp is invented. ``CDC_SCN <= :batch_scn`` pins one
  read SCN for the batch.
- **no clock.** No generated statement contains ``SYSDATE`` or
  ``SYSTIMESTAMP``: every timestamp, status and watermark is a bind variable.

Identifiers pass :func:`acpgen.rules.reject` before they enter a statement, data
types come from the metadata snapshot and must match one type pattern, and every
load value is a bind variable. The only literals written here come from the
model's own conventions (delimiter, null replacement, hash algorithm) through
:func:`acpgen.rules.literal`, from the pinned masks of :mod:`acpgen.rules`, and
the constant ``GHOST`` of the ghost row.

No line of a generated artifact exceeds 80 columns: a line that would is a
coded ``GENERATE_LINE_WIDTH`` refusal rather than a silently wrapped one.

**Task L4 - the three further satellite patterns (section 10.2, 10.3).** A
satellite is one object kind with four load patterns, and the pattern is read
from :data:`acpgen.rules.SATELLITE_LOAD_RULES` through its `sql_template`, so a
multi-active, effectivity or record-tracking satellite enters exactly the same
iteration, group file and manifest entry as a standard one:

- **multi-active.** Columns ``HK, LOAD_DTS, <sub-sequence>..., HASHDIFF,
  attributes..., RECORD_SOURCE``, primary key ``(HK, LOAD_DTS,
  <sub-sequence>...)``. The load materialises the **whole set** of a hash key at
  one batch timestamp (``LOAD_DTS`` is the maximum ``CDC_TS`` of that key in the
  batch) and inserts it only when the set of ``(sub-sequence, HASHDIFF)`` pairs
  differs from the set already stored at the key's latest ``LOAD_DTS`` - a
  symmetric difference, so an added, a changed **and** a removed line all count
  as a change. A re-run of an unchanged batch inserts nothing: the set matches
  and every ``(HK, LOAD_DTS, sub-sequence)`` row already exists.
- **effectivity.** Columns ``HK, LOAD_DTS, START_DTS, END_DTS, IS_ACTIVE,
  RECORD_SOURCE``, primary key ``(HK, LOAD_DTS)``. **Pinned semantics
  (plan section 5.4):** insert-only history rows carry ``IS_ACTIVE`` and the
  closed interval - there is no ``UPDATE``, no physical delete and no physical
  ``END_DTS`` on the open row. An appearance inserts ``(START_DTS = CDC_TS,
  END_DTS = NULL, IS_ACTIVE = 'Y')``; a disappearance inserts
  ``(START_DTS = <START_DTS of the open interval>, END_DTS = CDC_TS,
  IS_ACTIVE = 'N')``. The interval is tracked per link hash key, whose first
  declared hub is the driving key; the driving lane is therefore the hash key
  and no driving-key column is stored, because section 10.2 fixes the column
  set.
- **record-tracking.** Columns ``HK, LOAD_DTS, IS_DELETED, RECORD_SOURCE``,
  primary key ``(HK, LOAD_DTS)``. ``IS_DELETED`` is ``'Y'`` when
  ``cdc.operation_column`` holds one of ``cdc.delete_values`` and ``'N'``
  otherwise, so the reappearance of a key after a delete becomes a second row
  with ``'N'``. Both the column name and the values come from the model, read
  through the rule record's ``compare`` - the generator holds no operation column
  name of its own.
- **deletes in the multi-active state.** A row whose operation is a delete value
  is not part of the current set, so it never enters the state read while it
  still marks its hash key as touched: a removed line therefore changes the set.
- **idempotency is physical as well as logical.** Every one of the three
  statements ends with a ``NOT EXISTS`` on the object's full primary key, so a
  re-run of the same batch cannot create a duplicate even if a state comparison
  were to disagree.
- **ghost rows.** A multi-active ghost row carries one zero of the sub-sequence
  column's own family (:func:`acpgen.rules.ghost_value`), an effectivity ghost
  row carries ``START_DTS`` 1900-01-01, ``END_DTS`` NULL and ``IS_ACTIVE``
  ``'N'``, and a record-tracking ghost row carries ``IS_DELETED`` ``'N'`` - all
  pinned constants of the template, never model values.
"""

import re
from dataclasses import dataclass

from . import errors, model, presentation, rules

MAX_LINE = presentation.MAX_LINE

DDL_CONTROL = "ddl/00_control.sql"
DDL_HUBS = "ddl/10_hubs.sql"
DDL_LINKS = "ddl/20_links.sql"
DDL_SATELLITES = "ddl/30_satellites.sql"
LOAD_RUN_BATCH = "load/run_batch.sql"

KIND_CONTROL = "control"
KIND_BATCH = "batch"
BATCH_NAME = "RUN_BATCH"

GROUP_FILES = {
    rules.KIND_HUB: DDL_HUBS,
    rules.KIND_LINK: DDL_LINKS,
    rules.KIND_SATELLITE: DDL_SATELLITES,
}

GROUP_TITLES = {
    rules.KIND_HUB: (
        "one hub table per object, then its ghost row.",
        [
            "A hub is keyed on (hash key, LOAD_DTS), so the insert-only load",
            "of section 10.3 can never create a duplicate hash key.",
            "The ghost row carries the zero hash key and LOAD_DTS 1900-01-01;",
            "business-key columns stay NULL, so they are declared nullable and",
            "the loader never writes a null hash key.",
        ],
    ),
    rules.KIND_LINK: (
        "one link table per object, then its ghost row.",
        [
            "A link is keyed on (hash key, LOAD_DTS); every participating hub",
            "contributes its own hash-key column.",
            "The ghost row carries a zero hash key in every key column.",
        ],
    ),
    rules.KIND_SATELLITE: (
        "one satellite table per object, then its ghost row.",
        [
            "A standard satellite is insert-only and keyed on",
            "(hash key, LOAD_DTS): no physical END_DTS, no update.",
            "The ghost row carries the zero hash key, LOAD_DTS 1900-01-01 and",
            "a zero HASHDIFF; attributes stay NULL.",
        ],
    ),
}

SOURCE_ALIAS = "c"
ROW_ALIAS = "s"
LATEST_ALIAS = "l"
KNOWN_ALIAS = "k"
GHOST_ALIAS = "t"
SELECT_INDENT = "    "
TOP_INDENT = "  "
ZERO_FILL = "00"
COMMENT_PREFIX = "-- "
COLUMN_TYPE_RE = re.compile(r"^[A-Z][A-Z0-9_]*(\([0-9]+(,[0-9]+)?\))?$")
RECORD_SOURCE_PLACEHOLDER = "{table}"

#: The satellite word of one load pattern, in the artifact prologue.
SATELLITE_WORDS = {
    model.SATELLITE_STANDARD: "satellite",
    model.SATELLITE_MULTI_ACTIVE: "multi-active satellite",
    model.SATELLITE_EFFECTIVITY: "effectivity satellite",
    model.SATELLITE_RECORD_TRACKING: "record-tracking satellite",
}

#: The state note of one load pattern, above the binds of its load file.
SATELLITE_STATE_NOTES = {
    model.SATELLITE_STANDARD: (
        "Every changed version of a hash key in the batch is inserted: one",
        "row per (hash key, LOAD_DTS), kept when its HASHDIFF differs from",
        "the version before it in (CDC_TS, CDC_SCN) order or from the",
        "latest value already stored.",
    ),
    model.SATELLITE_MULTI_ACTIVE: (
        "The whole set of a hash key at this batch timestamp is inserted, and",
        "only when that set differs from the set already stored for the key.",
        "LOAD_DTS is the maximum CDC_TS of the key in the batch.",
    ),
    model.SATELLITE_EFFECTIVITY: (
        "Insert-only intervals: an appearance opens a row and a disappearance",
        "closes a copy of the open interval; nothing is updated or deleted.",
        "IS_ACTIVE and the closed interval carry the state, not a physical",
        "END_DTS on the open row.",
    ),
    model.SATELLITE_RECORD_TRACKING: (
        "One row per hash key and change: IS_DELETED is Y on a CDC delete and",
        "N on the reappearance, compared with the latest stored value.",
    ),
}

CASE_INDENT = SELECT_INDENT + "  "
INNER_INDENT = SELECT_INDENT + "  "

#: Task L4: the extra group-file note of a satellite group that holds a
#: multi-active, effectivity or record-tracking satellite. It is appended only
#: when such an object is present, so a standard-only group stays byte-identical
#: to the L3 golden.
SATELLITE_GROUP_NOTES = (
    "Multi-active: (hash key, LOAD_DTS, sub-sequence) is the key, and the",
    "whole set of a key is inserted when that set changed.",
    "Effectivity: insert-only intervals with IS_ACTIVE, START_DTS and",
    "END_DTS; no update and no physical END_DTS on an open row.",
    "Record-tracking: IS_DELETED is Y on a CDC delete, N on reappearance.",
)

#: The state note of a hub or a link load file, above its binds (defect DB-3).
KEY_STATE_NOTES = (
    "The batch keeps one row per hash key, the first appearance first.",
)

#: Defect DB-3: the arbitration note that precedes ``first_seen`` inside the
#: statement of a hub or a link. Both failure branches of grouping by the
#: business key are named, because that is what makes the hash-key-only
#: grouping a rule rather than a style.
FIRST_SEEN_NOTES = (
    "-- one row per hash key: the business key of that row is the value of the",
    "-- key's first appearance, ordered by LOAD_DTS and then by the SCN.",
    "-- Grouping by the business key as well would give one hash key two rows:",
    "-- the target's (hash key, LOAD_DTS) key then refuses the second row with",
    "-- ORA-00001 when the two timestamps are equal, and accepts a duplicate",
    "-- hash key when they differ. KEEP (DENSE_RANK FIRST) is what keeps the",
    "-- projection single-valued without that second grouping column.",
)

#: Defect DB-19: the column that carries the HASHDIFF of the version before the
#: current one inside one batch, so a repeated value is not inserted twice.
PREVIOUS_HASHDIFF = "PREV_HASHDIFF"

#: Defect DB-20: a standard satellite stores ``HK, LOAD_DTS, HASHDIFF,
#: attributes..., RECORD_SOURCE``, and a ``HASHDIFF`` over no attribute is a
#: constant. The refusal names the object, so the model can be corrected.
SATELLITE_NO_ATTRIBUTE = "SATELLITE_NO_ATTRIBUTE"
SATELLITE_NO_ATTRIBUTE_TEXT = (
    "acp_model.yaml: satellite {name} has no attribute column"
)

#: Defect DB-23: a PIT carries one ``(HK_<sat>, LOAD_DTS_<sat>)`` pair per
#: satellite, which cannot address the several rows one hash key holds in a
#: multi-active satellite. The refusal names both objects.
PIT_MULTI_ACTIVE = "PIT_MULTI_ACTIVE"
PIT_MULTI_ACTIVE_TEXT = "acp_model.yaml: multi-active {satellite} in pit {pit}"


def refusals(current):
    """Return the coded refusals of one model as ``(code, message)`` pairs.

    One list, two surfaces: :mod:`acpgen.validate` reports the first pair as its
    own coded ``Error: `` line and :mod:`acpgen.generate` raises it, so a model
    the generator cannot build fails identically on both commands instead of
    validating clean and generating a wrong artifact.

    Args:
        current: the loaded :class:`acpgen.model.Model`.

    Returns:
        A list of ``(code, message)`` pairs in model order; empty when the
        generator can build every selected object.
    """

    found = []
    for table in current.tables:
        if not table.selected:
            continue
        for satellite in table.satellites:
            if (
                str(satellite.type) == model.SATELLITE_STANDARD
                and not list(satellite.columns)
            ):
                found.append(
                    (
                        SATELLITE_NO_ATTRIBUTE,
                        SATELLITE_NO_ATTRIBUTE_TEXT.format(name=satellite.name),
                    )
                )
    multi_active = {
        str(satellite.name)
        for table in current.tables
        for satellite in table.satellites
        if str(satellite.type) == model.SATELLITE_MULTI_ACTIVE
    }
    for pit in current.pits:
        for name in pit.satellites:
            if str(name) in multi_active:
                found.append(
                    (
                        PIT_MULTI_ACTIVE,
                        PIT_MULTI_ACTIVE_TEXT.format(satellite=name, pit=pit.name),
                    )
                )
    return found


def _fail(code, message):
    """Return the coded generation error of one refusal."""

    return errors.GenerationError(code, message)


@dataclass(frozen=True)
class Item:
    """One manifest object: the artifact that carries it and its phase."""

    kind: str
    name: str
    phase: str
    artifact: str


@dataclass(frozen=True)
class _Object:
    """One DV object of the model, with the table that declares it."""

    kind: str
    name: str
    table: object
    body: object


def _target(current):
    """Return the allowlisted RDV schema name of the model."""

    name = str(current.target.rdv_schema or "").strip()
    if not name:
        raise _fail("GENERATE_SCHEMA_MISSING", "target.rdv_schema is missing")
    return rules.reject(name, "target.rdv_schema")


def source_schema(current):
    """Return the allowlisted source schema name of the model."""

    name = str(current.source.schema or "").strip()
    if not name:
        raise _fail("GENERATE_SCHEMA_MISSING", "source.schema is missing")
    return rules.reject(name, "source.schema")


def change_ts_column(current):
    """Return the allowlisted change timestamp column of the CDC block."""

    name = str(current.cdc.change_ts_column or "").strip()
    if not name:
        raise _fail("GENERATE_CDC_MISSING", "cdc.change_ts_column is missing")
    return rules.reject(name, "cdc.change_ts_column")


def scn_column(current):
    """Return the source SCN column: the ``*SCN`` convention entry, else CDC_SCN."""

    for name in current.cdc.excluded_from_hashdiff:
        if str(name).upper().endswith("SCN"):
            return rules.reject(str(name), "the SCN column")
    return rules.SCN_COLUMN


def operation_column(current):
    """Return the allowlisted CDC operation column of the model (task L4)."""

    name = str(current.cdc.operation_column or "").strip()
    if not name:
        raise _fail("GENERATE_CDC_MISSING", "cdc.operation_column is missing")
    return rules.reject(name, "cdc.operation_column")


def delete_values(current):
    """Return the ``IN (...)`` list of the CDC delete values (task L4)."""

    return rules.delete_literals(current.cdc.delete_values)


def satellite_type(item):
    """Return the satellite type of one object, refusing a non-satellite."""

    if item.kind != rules.KIND_SATELLITE:
        raise _fail("GENERATE_RULE_MISSING", f"{item.name} is not a satellite")
    return str(item.body.type)


def satellite_rule(item):
    """Return the load rule of one satellite, through the shared rule table."""

    return rules.rule_for_satellite(satellite_type(item))


def hk_column(name, conventions):
    """Return the hash-key column of one object: ``HUB_CUSTOMER`` -> ``HK_CUSTOMER``."""

    text = str(name)
    prefixes = getattr(conventions, "prefixes", None) or {}
    candidates = sorted(
        {str(value) for value in prefixes.values() if str(value)},
        key=len,
        reverse=True,
    )
    for prefix in candidates:
        if text.startswith(prefix) and len(text) > len(prefix):
            return rules.HK_PREFIX + text[len(prefix):]
    return rules.HK_PREFIX + text


def hash_type(conventions):
    """Return the ``RAW(n)`` type of one hash column."""

    algorithm = str(conventions.hash_algorithm or "").strip().upper()
    return f"RAW({rules.hash_bytes(algorithm)})"


def objects(current):
    """Return every generated DV object in execution order, duplicates refused."""

    found = []
    for table in current.tables:
        if not table.selected:
            continue
        for hub in table.hubs:
            found.append(_Object(rules.KIND_HUB, hub.name, table, hub))
        for link in table.links:
            found.append(_Object(rules.KIND_LINK, link.name, table, link))
        for satellite in table.satellites:
            kind = rules.kind_of_satellite(satellite.type)
            found.append(_Object(kind, satellite.name, table, satellite))
    seen = set()
    for item in found:
        if item.name in seen:
            raise _fail(
                "GENERATE_OBJECT_DUPLICATE",
                f"{item.name} is declared twice in the model",
            )
        seen.add(item.name)
    order = {kind: index for index, kind in enumerate(rules.KIND_ORDER)}
    satellite_rank = {
        name: index for index, name in enumerate(rules.SATELLITE_LOAD_RULES)
    }

    def _rank(item):
        """Sort key: object kind, then the load pattern, then the name.

        Section 10.4 orders a batch hubs -> links -> satellites ->
        effectivity/record-tracking, and every satellite is one object kind, so
        the *pattern* order of the rule table carries that last step.
        """

        if item.kind == rules.KIND_SATELLITE:
            return (order[item.kind], satellite_rank[satellite_type(item)], item.name)
        return (order[item.kind], 0, item.name)

    return sorted(found, key=_rank)


def _snapshot_object(found, table_name):
    """Return the snapshot object of one source table, or raise."""

    item = found.find(table_name)
    if item is None:
        raise _fail(
            "GENERATE_TABLE_MISSING", f"{table_name} is not in the metadata snapshot"
        )
    return item


def column_type(found, table_name, column):
    """Return the allowlisted data type of one source column, or raise."""

    item = _snapshot_object(found, table_name)
    wanted = str(column).upper()
    for candidate in item.columns:
        if str(candidate.name).upper() == wanted:
            text = str(candidate.data_type).upper().strip()
            if not COLUMN_TYPE_RE.match(text):
                raise _fail(
                    "GENERATE_COLUMN_TYPE",
                    f"{table_name}.{column} has an unusable data type: {text}",
                )
            return text
    raise _fail(
        "GENERATE_COLUMN_MISSING",
        f"{table_name}.{column} is not a column of the snapshot",
    )


def _column_names(found, table_name, columns):
    """Return the allowlisted identifiers of ``columns`` of one snapshot table."""

    return [rules.reject(str(name), "a column") for name in columns]


def _types(found, table_name, columns):
    """Return the snapshot data type of every column, in the same order."""

    return [column_type(found, table_name, column) for column in columns]


def _checked(lines, where="an artifact"):
    """Return the artifact text, refusing a non-ASCII or over-wide line."""

    for number, line in enumerate(lines, 1):
        if len(line) > MAX_LINE:
            raise _fail(
                "GENERATE_LINE_WIDTH",
                f"{where} line {number} exceeds {MAX_LINE} columns",
            )
        for character in line:
            if not 0x20 <= ord(character) <= 0x7E:
                raise _fail(
                    "GENERATE_NON_ASCII",
                    f"{where} line {number} is not plain ASCII",
                )
    return "\n".join(lines) + "\n"


def _document(blocks, where="an artifact"):
    """Join line blocks with one blank line and validate the result."""

    lines = []
    for index, block in enumerate(blocks):
        if index:
            lines.append("")
        lines.extend(block)
    return _checked(lines, where)


def _prologue(title, notes):
    """Return the comment block that opens one artifact body."""

    room = MAX_LINE - len(COMMENT_PREFIX)
    lines = [COMMENT_PREFIX + rules.comment_text(title, room)]
    lines.extend(COMMENT_PREFIX + rules.comment_text(note, room) for note in notes)
    return lines


def _wrapped(names, indent, suffix="", limit=MAX_LINE):
    """Return ``names`` comma-separated across lines, none over ``limit``."""

    lines = []
    current = ""
    for index, name in enumerate(names):
        piece = str(name) + ("," if index < len(names) - 1 else "")
        if not current:
            current = indent + piece
            continue
        candidate = current + " " + piece
        if len(candidate) > limit:
            lines.append(current)
            current = indent + piece
        else:
            current = candidate
    if current.strip():
        lines.append(current + suffix)
    return lines


def _select_list(items):
    """Return the lines of a SELECT list, a comma on all but the last item."""

    lines = []
    for index, block in enumerate(items):
        current = list(block)
        if index < len(items) - 1:
            current[-1] = current[-1] + ","
        lines.extend(current)
    return lines


def _keep_first(alias, column, scn):
    """Return the lines that project one column of the first row of a key.

    ``KEEP (DENSE_RANK FIRST ORDER BY LOAD_DTS, CDC_SCN)`` is the aggregate
    suffix of section 10.3: the column comes from the single row that ranks
    first, so the projection stays single-valued while the key is grouped on its
    hash key alone (defect DB-3). ``MIN`` is only the aggregate the syntax
    demands: it applies to the rows already tied on both tie-break columns of
    one hash key, so what it returns is that key's first-appearance value.
    """

    return [
        f"{SELECT_INDENT}MIN({alias}.{column}) KEEP (DENSE_RANK FIRST ORDER BY"
        f" {alias}.{rules.LOAD_DTS_COLUMN},",
        f"{CASE_INDENT}{alias}.{scn}) AS {column}",
    ]


def _normalized(alias, column, data_type, null_literal):
    """Return the lines of one normalized column of a hash expression."""

    head = f"UPPER(TRIM(NVL(TO_CHAR({alias}.{column}"
    mask = rules.type_mask(data_type)
    if mask is None:
        return [f"{head}), {null_literal})))"]
    text_mask, nls = mask
    return [
        f"{head},",
        f"'{text_mask}',",
        f"'{nls}'), {null_literal})))",
    ]


def _concatenated(parts, indent, delimiter, tail):
    """Return ``part1 || '<delimiter>' || part2 ...`` with ``tail`` after the last."""

    lines = []
    for index, part in enumerate(parts):
        for position, text in enumerate(part):
            if position:
                lead = indent + "  "
            elif index:
                lead = indent + "|| "
            else:
                lead = indent
            suffix = ""
            if position == len(part) - 1:
                suffix = tail if index == len(parts) - 1 else f" || {delimiter}"
            lines.append(lead + text + suffix)
    return lines


def _hash_item(alias, columns, types, conventions, out_name, indent):
    """Return ``STANDARD_HASH(...) AS <out_name>`` lines for one column list."""

    algorithm = rules.literal(
        str(conventions.hash_algorithm or "").strip().upper(), "hash_algorithm"
    )
    if not columns:
        return [
            f"{indent}STANDARD_HASH('', {algorithm})",
            f"{indent}  AS {out_name}",
        ]
    null_literal = rules.literal(conventions.null_replacement, "null_replacement")
    delimiter = rules.literal(conventions.bk_delimiter, "bk_delimiter")
    parts = [
        _normalized(alias, column, types[index], null_literal)
        for index, column in enumerate(columns)
    ]
    lines = [f"{indent}STANDARD_HASH("]
    lines.extend(_concatenated(parts, indent + "  ", delimiter, f", {algorithm})"))
    lines.append(f"{indent}  AS {out_name}")
    return lines


def _zero_hash(conventions):
    """Return the ``HEXTORAW`` expression of an all-zero hash of the model's width."""

    size = rules.hash_bytes(str(conventions.hash_algorithm or "").strip().upper())
    return f"HEXTORAW(RPAD('{ZERO_FILL}', {size * 2}, '{ZERO_FILL}'))"


def _key_columns(rule, hk, subsequence=()):
    """Return the primary-key column names one load rule demands, in order.

    ``subsequence`` is the L4 hook: a rule that names the ``subsequence`` token
    (the multi-active satellite of section 10.2) expands it to the satellite's
    own sub-sequence columns, so L4 appends a rule instead of reshaping this
    function. At this increment no rule names it, and naming it without a
    sub-sequence is a coded refusal rather than a silent ``(HK, LOAD_DTS)``.
    """

    names = {
        "hash_key": hk,
        "load_dts": rules.LOAD_DTS_COLUMN,
        "subsequence": tuple(subsequence),
    }
    columns = []
    for key in rule.key_columns:
        if key not in names:
            raise _fail("GENERATE_RULE_MISSING", f"unknown key column token: {key}")
        value = names[key]
        if key == "subsequence":
            if not value:
                raise _fail(
                    "GENERATE_SUBSEQUENCE_MISSING",
                    "a rule keyed on a sub-sequence needs one",
                )
            columns.extend(value)
            continue
        columns.append(value)
    return columns


def _table_columns(kind, item, current, found, conventions):
    """Return ``(columns, types)`` of one CREATE TABLE, in section 10.2 order."""

    key_type = hash_type(conventions)
    columns = []
    types = []
    if kind == rules.KIND_HUB:
        hk = hk_column(item.name, conventions)
        business = _column_names(found, item.table.name, item.body.business_key)
        if not business:
            raise _fail(
                "GENERATE_BUSINESS_KEY_MISSING",
                f"hub {item.name} declares no business key",
            )
        columns.append(hk)
        types.append(key_type)
        columns.extend(business)
        types.extend(_types(found, item.table.name, business))
        columns.append(rules.LOAD_DTS_COLUMN)
        types.append(rules.LOAD_DTS_TYPE)
    elif kind == rules.KIND_LINK:
        hk = hk_column(item.name, conventions)
        owners = list(item.body.hubs)
        if len(owners) < 2:
            raise _fail(
                "GENERATE_LINK_HUBS", f"link {item.name} must join two hubs or more"
            )
        columns.append(hk)
        types.append(key_type)
        for owner in owners:
            owner_columns = _column_names(found, item.table.name, owner.columns)
            if not owner_columns:
                raise _fail(
                    "GENERATE_LINK_HUBS",
                    f"link {item.name} joins hub {owner.hub} without columns",
                )
            columns.append(hk_column(owner.hub, conventions))
            types.append(key_type)
        columns.append(rules.LOAD_DTS_COLUMN)
        types.append(rules.LOAD_DTS_TYPE)
    else:
        columns, types = _satellite_columns(item, current, found, conventions)
    columns.append(rules.RECORD_SOURCE_COLUMN)
    types.append(rules.RECORD_SOURCE_TYPE)
    seen = set()
    for name in columns:
        if name in seen:
            raise _fail(
                "GENERATE_COLUMN_COLLISION",
                f"{item.name} declares column {name} twice",
            )
        seen.add(name)
        rules.reject(name, f"a column of {item.name}")
    return columns, types


def _subsequence_columns(item, found):
    """Return the allowlisted sub-sequence columns of one multi-active satellite."""

    names = _column_names(found, item.table.name, item.body.subsequence)
    if not names:
        raise _fail(
            "GENERATE_SUBSEQUENCE_MISSING",
            f"multi-active satellite {item.name} declares no sub-sequence",
        )
    return names


def _satellite_parent(item, conventions):
    """Return the hash-key column of one satellite's parent, or raise."""

    parent = str(item.body.parent or "")
    if not parent:
        raise _fail("GENERATE_PARENT_UNKNOWN", f"satellite {item.name} names no parent")
    return hk_column(parent, conventions)


def _satellite_columns(item, current, found, conventions):
    """Return ``(columns, types)`` of one satellite table, before RECORD_SOURCE.

    The pattern is read from the load rule of the satellite type, so a new shape
    is added by appending a rule and a builder - never by letting one satellite
    type borrow another's columns.
    """

    template = satellite_rule(item).sql_template
    key_type = hash_type(conventions)
    hk = _satellite_parent(item, conventions)
    columns = [hk]
    types = [key_type]
    columns.append(rules.LOAD_DTS_COLUMN)
    types.append(rules.LOAD_DTS_TYPE)
    attributes = _column_names(found, item.table.name, item.body.columns)
    if template == rules.SQL_TEMPLATE_MULTI_ACTIVE:
        subsequence = _subsequence_columns(item, found)
        columns.extend(subsequence)
        types.extend(_types(found, item.table.name, subsequence))
        columns.append(rules.HASHDIFF_COLUMN)
        types.append(key_type)
        columns.extend(attributes)
        types.extend(_types(found, item.table.name, attributes))
    elif template == rules.SQL_TEMPLATE_EFFECTIVITY:
        columns.extend(
            [
                rules.START_DTS_COLUMN,
                rules.END_DTS_COLUMN,
                rules.IS_ACTIVE_COLUMN,
            ]
        )
        types.extend([rules.LOAD_DTS_TYPE, rules.LOAD_DTS_TYPE, rules.FLAG_TYPE])
    elif template == rules.SQL_TEMPLATE_RECORD_TRACKING:
        columns.append(rules.IS_DELETED_COLUMN)
        types.append(rules.FLAG_TYPE)
    elif template == rules.SQL_TEMPLATE_SATELLITE:
        columns.append(rules.HASHDIFF_COLUMN)
        types.append(key_type)
        columns.extend(attributes)
        types.extend(_types(found, item.table.name, attributes))
    else:
        raise _fail(
            "GENERATE_RULE_MISSING",
            f"no satellite template for {item.name}: {template}",
        )
    return columns, types


def _satellite_key(item, found):
    """Return the sub-sequence part of one satellite's primary key, if any."""

    if satellite_rule(item).sql_template == rules.SQL_TEMPLATE_MULTI_ACTIVE:
        return _subsequence_columns(item, found)
    return []


def _ghost_values(item, found):
    """Return the pinned ghost-row value of every column task L4 adds."""

    template = satellite_rule(item).sql_template
    if template == rules.SQL_TEMPLATE_MULTI_ACTIVE:
        values = {}
        for name in _subsequence_columns(item, found):
            values[name] = rules.ghost_value(
                column_type(found, item.table.name, name)
            )
        return values
    if template == rules.SQL_TEMPLATE_EFFECTIVITY:
        return {
            rules.START_DTS_COLUMN: rules.GHOST_LOAD_DTS,
            rules.IS_ACTIVE_COLUMN: rules.GHOST_FLAG,
        }
    if template == rules.SQL_TEMPLATE_RECORD_TRACKING:
        return {rules.IS_DELETED_COLUMN: rules.GHOST_FLAG}
    return {}


def _required_columns(columns):
    """Return the technical columns declared NOT NULL."""

    required = {rules.HASHDIFF_COLUMN, rules.LOAD_DTS_COLUMN, rules.RECORD_SOURCE_COLUMN}
    required.update(rules.REQUIRED_FLAG_COLUMNS)
    # Task L6: the snapshot column of a PIT or a Bridge is part of its key, so
    # it is declared NOT NULL like the hash keys. No RDV object carries one.
    required.add(SNAPSHOT_DTS_COLUMN)
    return {
        name
        for name in columns
        if name in required or name.startswith(rules.HK_PREFIX)
    }


def _primary_key_lines(name, key):
    """Return the PRIMARY KEY clause of one table, wrapped when it is too wide."""

    constraint = rules.CONSTRAINT_PREFIX + name
    head = f"  CONSTRAINT {constraint} PRIMARY KEY ("
    line = head + ", ".join(key) + ")"
    if len(line) <= MAX_LINE:
        return [line]
    return [head] + _wrapped(key, SELECT_INDENT, suffix=")")


def _create_table(schema, name, columns, types, key):
    """Return the lines of one CREATE TABLE statement."""

    required = _required_columns(columns)
    lines = [f"CREATE TABLE {schema}.{name} ("]
    for index, column in enumerate(columns):
        nullability = " NOT NULL" if column in required else ""
        lines.append(f"  {column} {types[index]}{nullability},")
    lines.extend(_primary_key_lines(name, key))
    lines.append(");")
    return lines


def _ghost(schema, name, columns, key, zero, values=None):
    """Return the lines of the ghost-row INSERT of one object.

    ``values`` overrides the rendered value of a named column: task L4 pins the
    ghost value of a sub-sequence column, of ``START_DTS``, of ``IS_ACTIVE`` and
    of ``IS_DELETED``; every other column keeps the L3 convention.
    """

    overrides = dict(values or {})
    rendered = []
    for column in columns:
        if column in overrides:
            rendered.append(overrides[column])
        elif column.startswith(rules.HK_PREFIX) or column == rules.HASHDIFF_COLUMN:
            rendered.append(zero)
        elif column == rules.LOAD_DTS_COLUMN:
            rendered.append(rules.GHOST_LOAD_DTS)
        elif column == rules.RECORD_SOURCE_COLUMN:
            rendered.append("'" + rules.GHOST_RECORD_SOURCE + "'")
        else:
            rendered.append("NULL")
    lines = [f"INSERT INTO {schema}.{name} ("]
    lines.extend(_wrapped(columns, TOP_INDENT, suffix=")"))
    lines.append("SELECT")
    lines.extend(
        _select_list(
            [
                [f"{TOP_INDENT}{rendered[index]} AS {column}"]
                for index, column in enumerate(columns)
            ]
        )
    )
    lines.append("FROM dual")
    lines.append("WHERE NOT EXISTS (")
    lines.append(f"  SELECT 1 FROM {schema}.{name} {GHOST_ALIAS}")
    position = columns.index(key[0])
    lines.append(f"  WHERE {GHOST_ALIAS}.{key[0]} = {rendered[position]}")
    lines.append(");")
    return lines


def _group_ddl(current, found, kind, members):
    """Return the whole text of one DDL group file."""

    schema = _target(current)
    conventions = current.conventions
    title, notes = GROUP_TITLES[kind]
    if kind == rules.KIND_SATELLITE and any(
        satellite_type(item) != model.SATELLITE_STANDARD for item in members
    ):
        notes = list(notes) + list(SATELLITE_GROUP_NOTES)
    blocks = [_prologue(f"{GROUP_FILES[kind]}: {title}", notes)]
    if not members:
        raise _fail("GENERATE_GROUP_EMPTY", f"the {kind} group holds no object")
    zero = _zero_hash(conventions)
    for item in members:
        columns, types = _table_columns(kind, item, current, found, conventions)
        if kind == rules.KIND_SATELLITE:
            rule = satellite_rule(item)
            key = _key_columns(rule, columns[0], _satellite_key(item, found))
            values = _ghost_values(item, found)
        else:
            rule = rules.rule_for(kind)
            key = _key_columns(rule, columns[0])
            values = {}
        blocks.append(_create_table(schema, item.name, columns, types, key))
        blocks.append(_ghost(schema, item.name, columns, key, zero, values))
    return _document(blocks, GROUP_FILES[kind])


def control_ddl(current):
    """Return the text of ``ddl/00_control.sql``."""

    schema = _target(current)
    blocks = [
        _prologue(
            f"{rules.CONTROL_TABLE}: one row per object and load phase.",
            [
                "Columns: OBJECT_NAME, LOAD_PHASE, BATCH_NO, LAST_CDC_TS,",
                "LAST_CDC_SCN, OVERLAP_SECONDS, BATCH_SCN, STATUS, STARTED_DTS,",
                "ENDED_DTS, ROW_COUNT.",
                "LOAD_PHASE is INIT or DELTA; STATUS is RUNNING, DONE or FAILED.",
                "Every timestamp and status is a bind variable: this file holds",
                "no SYSDATE and no SYSTIMESTAMP.",
            ],
        ),
        [
            f"CREATE TABLE {schema}.{rules.CONTROL_TABLE} (",
            "  OBJECT_NAME VARCHAR2(128) NOT NULL,",
            "  LOAD_PHASE VARCHAR2(8) NOT NULL,",
            "  BATCH_NO NUMBER(19) NOT NULL,",
            "  LAST_CDC_TS TIMESTAMP(6),",
            "  LAST_CDC_SCN NUMBER(19),",
            "  OVERLAP_SECONDS NUMBER(10) NOT NULL,",
            "  BATCH_SCN NUMBER(19),",
            "  STATUS VARCHAR2(8) NOT NULL,",
            "  STARTED_DTS TIMESTAMP(6) NOT NULL,",
            "  ENDED_DTS TIMESTAMP(6),",
            "  ROW_COUNT NUMBER(19),",
            f"  CONSTRAINT {rules.CONSTRAINT_PREFIX}{rules.CONTROL_TABLE}"
            " PRIMARY KEY (OBJECT_NAME, LOAD_PHASE)",
            ");",
        ],
    ]
    return _document(blocks, DDL_CONTROL)


def _record_source(current, table_name, budget):
    """Return the record-source value of one source table, as comment text."""

    pattern = str(current.source.record_source_pattern or "")
    text = pattern.replace(RECORD_SOURCE_PLACEHOLDER, str(table_name))
    if "{" in text or "}" in text or not text.strip():
        raise _fail(
            "GENERATE_RECORD_SOURCE",
            "source.record_source_pattern must hold {table} and nothing else",
        )
    return rules.comment_text(text, budget)


def _window(current, delta):
    """Return the WHERE lines of the source read of one statement."""

    scn = scn_column(current)
    change_ts = change_ts_column(current)
    lines = [f"  WHERE {SOURCE_ALIAS}.{scn} <= :batch_scn"]
    if delta:
        lines.extend(
            [
                f"    AND ({SOURCE_ALIAS}.{change_ts} >= :watermark_ts",
                "      - NUMTODSINTERVAL(:overlap_seconds, 'SECOND')",
                f"      OR {SOURCE_ALIAS}.{scn} > :watermark_scn)",
            ]
        )
    return lines


def _bind_notes(current, item, state_note):
    """Return the comment lines that document the bind variables of one file."""

    change_ts = change_ts_column(current)
    scn = scn_column(current)
    prefix = "  :record_source VARCHAR2(100), bound to "
    record_source = _record_source(
        current, item.table.name, MAX_LINE - len(COMMENT_PREFIX) - len(prefix)
    )
    notes = [
        "Binds, and every load value is a bind; no model value is a literal:",
        "  :batch_scn NUMBER(19), the SCN pinned once for the whole batch;",
        "  :watermark_ts TIMESTAMP(6), LAST_CDC_TS of the control row;",
        "  :watermark_scn NUMBER(19), LAST_CDC_SCN, the tie-break;",
        f"  :overlap_seconds NUMBER(10), {rules.OVERLAP_SECONDS} by default;",
        f"{prefix}{record_source}.",
        f"Rows are ordered by {change_ts}, then {scn}.",
    ]
    if isinstance(state_note, str):
        notes.append(state_note)
    else:
        notes.extend(state_note)
    return notes


def _source_from(current, table_name):
    """Return the FROM line of the source read of one table."""

    schema = source_schema(current)
    table = rules.reject(str(table_name), "a table name")
    return f"  FROM {schema}.{table} {SOURCE_ALIAS}"


def _insert_head(schema, name, columns):
    """Return the ``INSERT INTO ... ( columns )`` lines of one statement."""

    lines = [f"INSERT INTO {schema}.{name} ("]
    lines.extend(_wrapped(columns, TOP_INDENT, suffix=")"))
    return lines


def _parent_columns(current, item):
    """Return the business-key columns a satellite hashes for its parent."""

    for table in current.tables:
        for hub in table.hubs:
            if hub.name == item.body.parent:
                return list(hub.business_key)
        for link in table.links:
            if link.name == item.body.parent:
                names = []
                for owner in link.hubs:
                    names.extend(owner.columns)
                return names
    raise _fail(
        "GENERATE_PARENT_UNKNOWN",
        f"satellite {item.name} names no hub or link of the model",
    )


def _hub_statement(current, item, found, delta):
    """Return one hub or link statement: insert the missing hash keys."""

    schema = _target(current)
    conventions = current.conventions
    kind = item.kind
    hk = hk_column(item.name, conventions)
    columns, _ = _table_columns(kind, item, current, found, conventions)
    hash_columns = []
    hash_types = []
    owners = []
    business = []
    if kind == rules.KIND_HUB:
        business = _column_names(found, item.table.name, item.body.business_key)
        hash_columns = business
        hash_types = _types(found, item.table.name, business)
    else:
        for owner in item.body.hubs:
            names = _column_names(found, item.table.name, owner.columns)
            if not names:
                raise _fail(
                    "GENERATE_LINK_HUBS",
                    f"link {item.name} joins hub {owner.hub} without columns",
                )
            hash_columns.extend(names)
            hash_types.extend(_types(found, item.table.name, names))
            owners.append((hk_column(owner.hub, conventions), names))
    lines = _insert_head(schema, item.name, columns)
    lines.append("WITH src AS (")
    lines.append("  SELECT")
    select = [_hash_item(SOURCE_ALIAS, hash_columns, hash_types, conventions, hk,
                         SELECT_INDENT)]
    for owner_key, names in owners:
        select.append(
            _hash_item(
                SOURCE_ALIAS,
                names,
                _types(found, item.table.name, names),
                conventions,
                owner_key,
                SELECT_INDENT,
            )
        )
    for name in business:
        select.append([f"{SELECT_INDENT}{SOURCE_ALIAS}.{name} AS {name}"])
    select.append(
        [f"{SELECT_INDENT}{SOURCE_ALIAS}.{change_ts_column(current)}"
         f" AS {rules.LOAD_DTS_COLUMN}"]
    )
    select.append(
        [f"{SELECT_INDENT}{SOURCE_ALIAS}.{scn_column(current)}"
         f" AS {scn_column(current)}"]
    )
    lines.extend(_select_list(select))
    lines.append(_source_from(current, item.table.name))
    lines.extend(_window(current, delta))
    lines.append("),")
    lines.extend(FIRST_SEEN_NOTES)
    lines.append("first_seen AS (")
    lines.append("  SELECT")
    # Defect DB-1: the projected columns are names, never the ``(key, columns)``
    # pair the owner list carries, so no tuple repr reaches the statement.
    projected = list(business) + [owner_key for owner_key, _ in owners]
    parts = [[f"{SELECT_INDENT}{ROW_ALIAS}.{hk}"]]
    for name in projected:
        parts.append(_keep_first(ROW_ALIAS, name, scn_column(current)))
    parts.append(
        [f"{SELECT_INDENT}MIN({ROW_ALIAS}.{rules.LOAD_DTS_COLUMN})"
         f" AS {rules.LOAD_DTS_COLUMN}"]
    )
    lines.extend(_select_list(parts))
    lines.append(f"  FROM src {ROW_ALIAS}")
    lines.append(f"  GROUP BY {ROW_ALIAS}.{hk}")
    lines.append(")")
    lines.append("SELECT")
    output = [f"f.{name}" for name in [hk] + projected]
    output.append(f"f.{rules.LOAD_DTS_COLUMN}")
    output.append(":record_source")
    lines.extend(_wrapped(output, TOP_INDENT))
    lines.append("FROM first_seen f")
    lines.append("WHERE NOT EXISTS (")
    lines.append(f"  SELECT 1 FROM {schema}.{item.name} {GHOST_ALIAS}")
    lines.append(f"  WHERE {GHOST_ALIAS}.{hk} = f.{hk}")
    lines.append(");")
    return lines


def _satellite_statement(current, item, found, delta):
    """Return one standard-satellite statement: insert a changed HASHDIFF."""

    schema = _target(current)
    conventions = current.conventions
    hk = hk_column(item.body.parent, conventions)
    columns, _ = _table_columns(
        rules.KIND_SATELLITE, item, current, found, conventions
    )
    attributes = _column_names(found, item.table.name, item.body.columns)
    parent_columns = _parent_columns(current, item)
    change_ts = change_ts_column(current)
    scn = scn_column(current)
    lines = _insert_head(schema, item.name, columns)
    lines.append("WITH src AS (")
    lines.append("  SELECT")
    select = [
        _hash_item(
            SOURCE_ALIAS,
            parent_columns,
            _types(found, item.table.name, parent_columns),
            conventions,
            hk,
            SELECT_INDENT,
        ),
        _hash_item(
            SOURCE_ALIAS,
            attributes,
            _types(found, item.table.name, attributes),
            conventions,
            rules.HASHDIFF_COLUMN,
            SELECT_INDENT,
        ),
        [f"{SELECT_INDENT}{SOURCE_ALIAS}.{change_ts} AS {rules.LOAD_DTS_COLUMN}"],
        [f"{SELECT_INDENT}{SOURCE_ALIAS}.{scn} AS {scn}"],
    ]
    for name in attributes:
        select.append([f"{SELECT_INDENT}{SOURCE_ALIAS}.{name} AS {name}"])
    lines.extend(_select_list(select))
    lines.append(_source_from(current, item.table.name))
    lines.extend(_window(current, delta))
    lines.append("),")
    carried = [hk, rules.LOAD_DTS_COLUMN, rules.HASHDIFF_COLUMN] + attributes
    ranked = [hk, rules.LOAD_DTS_COLUMN, scn, rules.HASHDIFF_COLUMN] + attributes
    lines.append("candidates AS (")
    lines.append("  SELECT")
    lines.extend(
        _wrapped(
            [f"{ROW_ALIAS}.{name}" for name in ranked],
            SELECT_INDENT,
            suffix=",",
            limit=MAX_LINE - 1,
        )
    )
    # Defect DB-19: one representative per (hash key, LOAD_DTS) pair, so a hash
    # key that changed several times inside one batch keeps every version
    # instead of collapsing to the last one.
    lines.append("    ROW_NUMBER() OVER (")
    lines.append(
        f"      PARTITION BY {ROW_ALIAS}.{hk},"
        f" {ROW_ALIAS}.{rules.LOAD_DTS_COLUMN}"
    )
    lines.append(f"      ORDER BY {ROW_ALIAS}.{change_ts}, {ROW_ALIAS}.{scn}) AS RN")
    lines.append(f"  FROM src {ROW_ALIAS}")
    lines.append("),")
    lines.append("versions AS (")
    lines.append("  SELECT")
    lines.extend(
        _wrapped(
            [f"v.{name}" for name in ranked],
            SELECT_INDENT,
            suffix=",",
            limit=MAX_LINE - 1,
        )
    )
    lines.append(f"    LAG(v.{rules.HASHDIFF_COLUMN}) OVER (")
    lines.append(f"      PARTITION BY v.{hk}")
    lines.append(f"      ORDER BY v.{rules.LOAD_DTS_COLUMN}, v.{scn})"
                 f" AS {PREVIOUS_HASHDIFF}")
    lines.append("  FROM candidates v")
    lines.append("  WHERE v.RN = 1")
    lines.append("),")
    lines.append("known AS (")
    lines.append(f"  SELECT {KNOWN_ALIAS}.{hk}, {KNOWN_ALIAS}.{rules.HASHDIFF_COLUMN}")
    lines.append(f"  FROM {schema}.{item.name} {KNOWN_ALIAS}")
    lines.append("  JOIN (")
    lines.append(
        f"    SELECT u.{hk}, MAX(u.{rules.LOAD_DTS_COLUMN})"
        f" AS {rules.LOAD_DTS_COLUMN}"
    )
    lines.append(f"    FROM {schema}.{item.name} u")
    lines.append(f"    GROUP BY u.{hk}")
    lines.append("  ) m")
    lines.append(f"    ON m.{hk} = {KNOWN_ALIAS}.{hk}")
    lines.append(
        f"    AND m.{rules.LOAD_DTS_COLUMN} = {KNOWN_ALIAS}.{rules.LOAD_DTS_COLUMN}"
    )
    lines.append(")")
    lines.append("SELECT")
    output = [f"{LATEST_ALIAS}.{name}" for name in carried]
    output.append(":record_source")
    lines.extend(_wrapped(output, TOP_INDENT))
    lines.append(f"FROM versions {LATEST_ALIAS}")
    lines.append(f"LEFT JOIN known {KNOWN_ALIAS}")
    lines.append(f"  ON {KNOWN_ALIAS}.{hk} = {LATEST_ALIAS}.{hk}")
    lines.append("WHERE (")
    lines.append(f"  {LATEST_ALIAS}.{PREVIOUS_HASHDIFF} IS NULL")
    lines.append(f"  AND ({KNOWN_ALIAS}.{hk} IS NULL")
    lines.append(
        f"    OR {KNOWN_ALIAS}.{rules.HASHDIFF_COLUMN}"
        f" <> {LATEST_ALIAS}.{rules.HASHDIFF_COLUMN}))"
    )
    lines.append(f"  OR ({LATEST_ALIAS}.{PREVIOUS_HASHDIFF} IS NOT NULL")
    lines.append(
        f"    AND {LATEST_ALIAS}.{PREVIOUS_HASHDIFF}"
        f" <> {LATEST_ALIAS}.{rules.HASHDIFF_COLUMN});"
    )
    return lines


def _latest_row(alias, partition, ordering):
    """Return the ``ROW_NUMBER()`` lines that keep the latest row of one key."""

    keys = ", ".join(f"{alias}.{name} DESC" for name in ordering)
    groups = ", ".join(f"{alias}.{name}" for name in partition)
    return [
        "    ROW_NUMBER() OVER (",
        f"      PARTITION BY {groups}",
        f"      ORDER BY {keys}) AS RN",
    ]


def _latest_cte(name, schema, table, hk, carried):
    """Return the CTE lines that read the latest row of every stored hash key."""

    items = [hk] + [item for item in carried if item != hk]
    lines = [f"{name} AS (", "  SELECT"]
    lines.extend(_wrapped([f"{KNOWN_ALIAS}.{item}" for item in items], SELECT_INDENT))
    lines.append(f"  FROM {schema}.{table} {KNOWN_ALIAS}")
    lines.append("  JOIN (")
    lines.append(
        f"    SELECT u.{hk}, MAX(u.{rules.LOAD_DTS_COLUMN})"
        f" AS {rules.LOAD_DTS_COLUMN}"
    )
    lines.append(f"    FROM {schema}.{table} u")
    lines.append(f"    GROUP BY u.{hk}")
    lines.append("  ) m")
    lines.append(f"    ON m.{hk} = {KNOWN_ALIAS}.{hk}")
    lines.append(
        f"    AND m.{rules.LOAD_DTS_COLUMN} = {KNOWN_ALIAS}.{rules.LOAD_DTS_COLUMN}"
    )
    lines.append(")")
    return lines


def _multi_active_statement(current, item, found, delta):
    """Return one multi-active statement: insert the whole changed set.

    The set of one hash key is the set of its ``(sub-sequence, HASHDIFF)`` pairs
    as of ``:batch_scn``; it is materialised at the key's maximum ``CDC_TS`` of
    the batch and inserted only when it differs - in either direction - from the
    set already stored at the key's latest ``LOAD_DTS``.
    """

    schema = _target(current)
    conventions = current.conventions
    hk = hk_column(item.body.parent, conventions)
    columns, _ = _table_columns(
        rules.KIND_SATELLITE, item, current, found, conventions
    )
    subsequence = _subsequence_columns(item, found)
    attributes = _column_names(found, item.table.name, item.body.columns)
    parent_columns = _parent_columns(current, item)
    change_ts = change_ts_column(current)
    scn = scn_column(current)
    operation = operation_column(current)
    deletes = delete_values(current)
    keyed = [hk] + subsequence
    carried = [hk] + subsequence + [rules.HASHDIFF_COLUMN] + attributes
    member = subsequence + [rules.HASHDIFF_COLUMN]
    ordering = (change_ts, scn)
    lines = _insert_head(schema, item.name, columns)
    lines.append("WITH batch AS (")
    lines.append("  SELECT")
    select = [
        _hash_item(
            SOURCE_ALIAS,
            parent_columns,
            _types(found, item.table.name, parent_columns),
            conventions,
            hk,
            SELECT_INDENT,
        ),
        _hash_item(
            SOURCE_ALIAS,
            attributes,
            _types(found, item.table.name, attributes),
            conventions,
            rules.HASHDIFF_COLUMN,
            SELECT_INDENT,
        ),
    ]
    for name in subsequence + [change_ts, scn]:
        select.append([f"{SELECT_INDENT}{SOURCE_ALIAS}.{name} AS {name}"])
    lines.extend(_select_list(select))
    lines.append(_source_from(current, item.table.name))
    lines.extend(_window(current, delta))
    lines.append("),")
    lines.append("touched AS (")
    lines.append("  SELECT")
    lines.append(f"    b.{hk},")
    lines.append(f"    MAX(b.{change_ts}) AS {rules.LOAD_DTS_COLUMN}")
    lines.append("  FROM batch b")
    lines.append(f"  GROUP BY b.{hk}")
    lines.append("),")
    lines.append("state AS (")
    lines.append("  SELECT")
    lines.extend(_wrapped([f"v.{name}" for name in carried], SELECT_INDENT))
    lines[-1] = lines[-1] + ","
    lines.extend(_latest_row("v", keyed, ordering))
    lines.append("  FROM (")
    lines.append("    SELECT")
    select = [
        _hash_item(
            SOURCE_ALIAS,
            parent_columns,
            _types(found, item.table.name, parent_columns),
            conventions,
            hk,
            INNER_INDENT,
        ),
        _hash_item(
            SOURCE_ALIAS,
            attributes,
            _types(found, item.table.name, attributes),
            conventions,
            rules.HASHDIFF_COLUMN,
            INNER_INDENT,
        ),
    ]
    for name in subsequence + [change_ts, scn]:
        select.append([f"{INNER_INDENT}{SOURCE_ALIAS}.{name} AS {name}"])
    lines.extend(_select_list(select))
    lines.append(SELECT_INDENT + _source_from(current, item.table.name).strip())
    lines.append(f"{SELECT_INDENT}WHERE {SOURCE_ALIAS}.{scn} <= :batch_scn")
    lines.append(
        f"{SELECT_INDENT}  AND {SOURCE_ALIAS}.{operation}"
        f" NOT IN {deletes}"
    )
    lines.append("  ) v")
    lines.append("  WHERE EXISTS (")
    lines.append("    SELECT 1 FROM touched t")
    lines.append(f"    WHERE t.{hk} = v.{hk})")
    lines.append("),")
    lines.append("latest_state AS (")
    lines.append("  SELECT")
    lines.extend(_wrapped([f"v.{name}" for name in carried], SELECT_INDENT))
    lines.append("  FROM state v")
    lines.append("  WHERE v.RN = 1")
    lines.append("),")
    lines.extend(_latest_cte("current_state", schema, item.name, hk, member))
    lines[-1] = lines[-1] + ","
    lines.append("set_changed AS (")
    lines.append("  SELECT")
    lines.append(f"    v.{hk}")
    lines.append("  FROM latest_state v")
    lines.append(f"  LEFT JOIN current_state {KNOWN_ALIAS}")
    lines.append(f"    ON {KNOWN_ALIAS}.{hk} = v.{hk}")
    for name in member:
        lines.append(f"    AND {KNOWN_ALIAS}.{name} = v.{name}")
    lines.append(f"  WHERE {KNOWN_ALIAS}.{hk} IS NULL")
    lines.append("  UNION")
    lines.append("  SELECT")
    lines.append(f"    {KNOWN_ALIAS}.{hk}")
    lines.append(f"  FROM current_state {KNOWN_ALIAS}")
    lines.append("  JOIN touched t")
    lines.append(f"    ON t.{hk} = {KNOWN_ALIAS}.{hk}")
    lines.append("  LEFT JOIN latest_state v")
    lines.append(f"    ON v.{hk} = {KNOWN_ALIAS}.{hk}")
    for name in member:
        lines.append(f"    AND v.{name} = {KNOWN_ALIAS}.{name}")
    lines.append(f"  WHERE v.{hk} IS NULL")
    lines.append(")")
    lines.append("SELECT")
    output = [f"v.{name}" for name in carried]
    output.insert(1, f"t.{rules.LOAD_DTS_COLUMN}")
    output.append(":record_source")
    lines.extend(_wrapped(output, TOP_INDENT))
    lines.append("FROM latest_state v")
    lines.append("JOIN touched t")
    lines.append(f"  ON t.{hk} = v.{hk}")
    lines.append("JOIN set_changed c")
    lines.append(f"  ON c.{hk} = v.{hk}")
    lines.append("WHERE NOT EXISTS (")
    lines.append(f"  SELECT 1 FROM {schema}.{item.name} d")
    lines.append(f"  WHERE d.{hk} = v.{hk}")
    lines.append(f"    AND d.{rules.LOAD_DTS_COLUMN} = t.{rules.LOAD_DTS_COLUMN}")
    for name in subsequence:
        lines.append(f"    AND d.{name} = v.{name}")
    lines.append(");")
    return lines


def _effectivity_statement(current, item, found, delta):
    """Return one effectivity statement: insert-only interval open and close.

    Pinned semantics of plan section 5.4: a row is never updated and a
    ``END_DTS`` is never written onto an existing row. ``IS_ACTIVE`` and the
    interval of the latest row of a hash key carry the state, an appearance
    inserts an open row and a disappearance inserts a closed copy of it.
    """

    schema = _target(current)
    conventions = current.conventions
    hk = hk_column(item.body.parent, conventions)
    columns, _ = _table_columns(
        rules.KIND_SATELLITE, item, current, found, conventions
    )
    parent_columns = _parent_columns(current, item)
    change_ts = change_ts_column(current)
    scn = scn_column(current)
    operation = operation_column(current)
    deletes = delete_values(current)
    dts = rules.LOAD_DTS_COLUMN
    active = rules.IS_ACTIVE_COLUMN
    start = rules.START_DTS_COLUMN
    end = rules.END_DTS_COLUMN
    lines = _insert_head(schema, item.name, columns)
    lines.append("WITH batch AS (")
    lines.append("  SELECT")
    select = [
        _hash_item(
            SOURCE_ALIAS,
            parent_columns,
            _types(found, item.table.name, parent_columns),
            conventions,
            hk,
            SELECT_INDENT,
        ),
        [f"{SELECT_INDENT}{SOURCE_ALIAS}.{change_ts} AS {change_ts}"],
        [f"{SELECT_INDENT}{SOURCE_ALIAS}.{scn} AS {scn}"],
        [
            f"{SELECT_INDENT}CASE WHEN {SOURCE_ALIAS}.{operation} IN {deletes}",
            f"{CASE_INDENT}THEN {rules.FLAG_NO} ELSE {rules.FLAG_YES} END",
            f"{CASE_INDENT}AS {active}",
        ],
    ]
    lines.extend(_select_list(select))
    lines.append(_source_from(current, item.table.name))
    lines.extend(_window(current, delta))
    lines.append("),")
    lines.append("latest AS (")
    lines.append("  SELECT")
    lines.append(f"    b.{hk}, b.{change_ts}, b.{active},")
    lines.extend(_latest_row("b", [hk], (change_ts, scn)))
    lines.append("  FROM batch b")
    lines.append("),")
    lines.append("event AS (")
    lines.append("  SELECT")
    lines.append(f"    l.{hk}, l.{change_ts}, l.{active}")
    lines.append("  FROM latest l")
    lines.append("  WHERE l.RN = 1")
    lines.append("),")
    lines.extend(_latest_cte("current", schema, item.name, hk, [start, active]))
    lines[-1] = lines[-1] + ","
    lines.append("candidates AS (")
    lines.append("  SELECT")
    lines.append(f"    e.{hk} AS {hk},")
    lines.append(f"    e.{change_ts} AS {dts},")
    lines.append(f"    e.{change_ts} AS {start},")
    lines.append(f"    CAST(NULL AS {rules.LOAD_DTS_TYPE}) AS {end},")
    lines.append(f"    {rules.FLAG_YES} AS {active}")
    lines.append("  FROM event e")
    lines.append(f"  LEFT JOIN current {KNOWN_ALIAS}")
    lines.append(f"    ON {KNOWN_ALIAS}.{hk} = e.{hk}")
    lines.append(f"  WHERE e.{active} = {rules.FLAG_YES}")
    lines.append(f"    AND ({KNOWN_ALIAS}.{hk} IS NULL")
    lines.append(f"      OR {KNOWN_ALIAS}.{active} = {rules.FLAG_NO})")
    lines.append("  UNION ALL")
    lines.append("  SELECT")
    lines.append(f"    e.{hk}, e.{change_ts} AS {dts},")
    lines.append(
        f"    {KNOWN_ALIAS}.{start}, e.{change_ts} AS {end},"
        f" {rules.FLAG_NO} AS {active}"
    )
    lines.append("  FROM event e")
    lines.append(f"  JOIN current {KNOWN_ALIAS}")
    lines.append(f"    ON {KNOWN_ALIAS}.{hk} = e.{hk}")
    lines.append(f"  WHERE e.{active} = {rules.FLAG_NO}")
    lines.append(f"    AND {KNOWN_ALIAS}.{active} = {rules.FLAG_YES}")
    lines.append(")")
    lines.append("SELECT")
    output = [
        f"v.{hk}",
        f"v.{dts}",
        f"v.{start}",
        f"v.{end}",
        f"v.{active}",
        ":record_source",
    ]
    lines.extend(_wrapped(output, TOP_INDENT))
    lines.append("FROM candidates v")
    lines.append("WHERE NOT EXISTS (")
    lines.append(f"  SELECT 1 FROM {schema}.{item.name} t")
    lines.append(f"  WHERE t.{hk} = v.{hk}")
    lines.append(f"    AND t.{dts} = v.{dts});")
    return lines


def _record_tracking_statement(current, item, found, delta):
    """Return one record-tracking statement: insert the delete flag change."""

    schema = _target(current)
    conventions = current.conventions
    hk = hk_column(item.body.parent, conventions)
    columns, _ = _table_columns(
        rules.KIND_SATELLITE, item, current, found, conventions
    )
    parent_columns = _parent_columns(current, item)
    change_ts = change_ts_column(current)
    scn = scn_column(current)
    operation = operation_column(current)
    deletes = delete_values(current)
    flag = rules.IS_DELETED_COLUMN
    lines = _insert_head(schema, item.name, columns)
    lines.append("WITH batch AS (")
    lines.append("  SELECT")
    select = [
        _hash_item(
            SOURCE_ALIAS,
            parent_columns,
            _types(found, item.table.name, parent_columns),
            conventions,
            hk,
            SELECT_INDENT,
        ),
        [f"{SELECT_INDENT}{SOURCE_ALIAS}.{change_ts} AS {change_ts}"],
        [f"{SELECT_INDENT}{SOURCE_ALIAS}.{scn} AS {scn}"],
        [
            f"{SELECT_INDENT}CASE WHEN {SOURCE_ALIAS}.{operation} IN {deletes}",
            f"{CASE_INDENT}THEN {rules.FLAG_YES} ELSE {rules.FLAG_NO} END",
            f"{CASE_INDENT}AS {flag}",
        ],
    ]
    lines.extend(_select_list(select))
    lines.append(_source_from(current, item.table.name))
    lines.extend(_window(current, delta))
    lines.append("),")
    lines.append("latest AS (")
    lines.append("  SELECT")
    lines.append(f"    b.{hk}, b.{change_ts}, b.{flag},")
    lines.extend(_latest_row("b", [hk], (change_ts, scn)))
    lines.append("  FROM batch b")
    lines.append("),")
    lines.append("event AS (")
    lines.append("  SELECT")
    lines.append(f"    l.{hk}, l.{change_ts}, l.{flag}")
    lines.append("  FROM latest l")
    lines.append("  WHERE l.RN = 1")
    lines.append("),")
    lines.extend(_latest_cte("current", schema, item.name, hk, [flag]))
    lines.append("SELECT")
    output = [
        f"e.{hk}",
        f"e.{change_ts} AS {rules.LOAD_DTS_COLUMN}",
        f"e.{flag}",
        ":record_source",
    ]
    lines.extend(_wrapped(output, TOP_INDENT))
    lines.append("FROM event e")
    lines.append(f"LEFT JOIN current {KNOWN_ALIAS}")
    lines.append(f"  ON {KNOWN_ALIAS}.{hk} = e.{hk}")
    lines.append("WHERE (")
    lines.append(f"  {KNOWN_ALIAS}.{hk} IS NULL")
    lines.append(f"  OR {KNOWN_ALIAS}.{flag} <> e.{flag})")
    lines.append("  AND NOT EXISTS (")
    lines.append(f"    SELECT 1 FROM {schema}.{item.name} t")
    lines.append(f"    WHERE t.{hk} = e.{hk}")
    lines.append(f"      AND t.{rules.LOAD_DTS_COLUMN} = e.{change_ts});")
    return lines


def _statement(current, found, item, delta):
    """Return the statement lines of one object and one window."""

    if item.kind == rules.KIND_SATELLITE:
        template = satellite_rule(item).sql_template
        if template == rules.SQL_TEMPLATE_MULTI_ACTIVE:
            return _multi_active_statement(current, item, found, delta)
        if template == rules.SQL_TEMPLATE_EFFECTIVITY:
            return _effectivity_statement(current, item, found, delta)
        if template == rules.SQL_TEMPLATE_RECORD_TRACKING:
            return _record_tracking_statement(current, item, found, delta)
        if template != rules.SQL_TEMPLATE_SATELLITE:
            raise _fail(
                "GENERATE_RULE_MISSING",
                f"no load statement for {item.name}: {template}",
            )
        return _satellite_statement(current, item, found, delta)
    return _hub_statement(current, item, found, delta)


def load_file(current, found, item):
    """Return the text of the load file of one object."""

    kind_word = {
        rules.KIND_HUB: "hub",
        rules.KIND_LINK: "link",
        rules.KIND_SATELLITE: "satellite",
    }[item.kind]
    if item.kind == rules.KIND_SATELLITE:
        kind_word = SATELLITE_WORDS[satellite_type(item)]
        state = SATELLITE_STATE_NOTES[satellite_type(item)]
    else:
        state = KEY_STATE_NOTES
    notes = _bind_notes(current, item, state)
    if item.kind == rules.KIND_SATELLITE:
        notes = [f"Parent hash key of {item.body.parent}."] + notes
    blocks = [
        _prologue(f"{item.name} ({kind_word}) from {item.table.name}.", notes),
        ["-- statement 1 of 2: initial load, the whole view, history included."]
        + _statement(current, found, item, delta=False),
        ["-- statement 2 of 2: micro-batch delta, watermark minus the overlap."]
        + _statement(current, found, item, delta=True),
    ]
    return _document(blocks, f"load/{item.name}.sql")


def _run_order(members):
    """Return the comment block that lists the object files in run order."""

    # Task L6 appends the Business Vault steps: the prefix stays byte-identical
    # for a model that declares no PIT and no Bridge.
    lines = ["-- step 4: run the object files in order: hubs, links, satellites"]
    if any(item.kind in BV_KIND_ORDER for item in members):
        lines[-1] = lines[-1] + ","
        lines.append("-- then PIT and Bridge.")
    else:
        lines[-1] = lines[-1] + "."
    if not members:
        lines.append("--   no object in the model.")
        return lines
    width = max(len(item.name) for item in members)
    for index, item in enumerate(members, 1):
        lines.append(f"--   {index}  {item.name.ljust(width)}  {item.artifact}")
    return lines


def batch_file(current, members):
    """Return the text of ``load/run_batch.sql``, the ordered batch reference."""

    schema = _target(current)
    control = f"{schema}.{rules.CONTROL_TABLE}"
    blocks = [
        _prologue(
            "one batch: pin a read SCN, read a watermark, commit it per object.",
            [
                "The caller owns the transaction boundaries and the durability",
                "of the checkpoint: an object's watermark is committed only",
                "once its load is durable.",
                "Binds: :object_name, :load_phase (INIT or DELTA), :batch_no,",
                ":batch_scn, :overlap_seconds, :watermark_ts, :watermark_scn,",
                ":last_cdc_ts, :last_cdc_scn, :row_count, :batch_started_dts,",
                ":batch_ended_dts, :status_running, :status_done,",
                ":status_failed.",
                "No statement of this file reads the clock.",
            ],
        ),
        [
            "-- step 1: pin one read SCN for the whole batch.",
            "SELECT DBMS_FLASHBACK.GET_SYSTEM_CHANGE_NUMBER AS BATCH_SCN",
            "FROM dual;",
        ],
        [
            "-- step 2: read the watermark of every object, once.",
            "SELECT",
            "  c.OBJECT_NAME, c.LOAD_PHASE, c.LAST_CDC_TS, c.LAST_CDC_SCN,",
            "  c.BATCH_SCN, c.STATUS, c.ROW_COUNT",
            f"FROM {control} c",
            "ORDER BY c.OBJECT_NAME, c.LOAD_PHASE;",
        ],
        [
            "-- step 3: open the batch of one object, then lock its control",
            "-- row without waiting.",
            f"INSERT INTO {control} (",
            "  OBJECT_NAME, LOAD_PHASE, BATCH_NO, LAST_CDC_TS, LAST_CDC_SCN,",
            "  OVERLAP_SECONDS, BATCH_SCN, STATUS, STARTED_DTS, ENDED_DTS,",
            "  ROW_COUNT)",
            "SELECT",
            "  :object_name, :load_phase, :batch_no, NULL, NULL,",
            "  :overlap_seconds, :batch_scn, :status_running,",
            "  :batch_started_dts, NULL, NULL",
            "FROM dual",
            "WHERE NOT EXISTS (",
            f"  SELECT 1 FROM {control} t",
            "  WHERE t.OBJECT_NAME = :object_name",
            "    AND t.LOAD_PHASE = :load_phase",
            ");",
            f"UPDATE {control}",
            "SET BATCH_NO = :batch_no,",
            "  BATCH_SCN = :batch_scn,",
            "  STATUS = :status_running,",
            "  STARTED_DTS = :batch_started_dts,",
            "  ENDED_DTS = NULL,",
            "  ROW_COUNT = NULL",
            "WHERE OBJECT_NAME = :object_name",
            "  AND LOAD_PHASE = :load_phase;",
            "SELECT",
            "  c.OBJECT_NAME, c.BATCH_NO, c.STATUS, c.STARTED_DTS",
            f"FROM {control} c",
            "WHERE c.OBJECT_NAME = :object_name",
            "  AND c.LOAD_PHASE = :load_phase",
            "FOR UPDATE NOWAIT;",
        ],
        _run_order(members),
        [
            "-- step 5: commit the watermark of one object once its load is",
            "-- durable.",
            f"UPDATE {control}",
            "SET LAST_CDC_TS = :last_cdc_ts,",
            "  LAST_CDC_SCN = :last_cdc_scn,",
            "  STATUS = :status_done,",
            "  ENDED_DTS = :batch_ended_dts,",
            "  ROW_COUNT = :row_count",
            "WHERE OBJECT_NAME = :object_name",
            "  AND LOAD_PHASE = :load_phase;",
        ],
        [
            "-- operator override: clear a stale RUNNING batch by hand, never",
            "-- from the scheduled workflow.",
            f"UPDATE {control}",
            "SET STATUS = :status_failed,",
            "  ENDED_DTS = :batch_ended_dts",
            "WHERE STATUS = :status_running",
            "  AND OBJECT_NAME = :object_name",
            "  AND LOAD_PHASE = :load_phase;",
        ],
    ]
    return _document(blocks, LOAD_RUN_BATCH)


def build(current, found, phases):
    """Return ``(files, items)``: the artifact bodies and the manifest objects.

    ``files`` maps a workspace-relative artifact path to its body text. The
    ASCII header line of section 11 is added by :mod:`acpgen.generate`, so this
    module never sees the model hash.
    """

    wanted = [phase for phase in rules.PHASES if phase in set(phases)]
    if not wanted:
        raise _fail("GENERATE_TARGET", "no generation phase was requested")
    members = objects(current)
    # Task L6: the Business Vault objects come after every RDV object, so the
    # order is hubs, links, satellites, then PIT and Bridge (sections 9.6, 10.4).
    bv_members = bv_objects(current)
    files = {}
    items = []
    if rules.PHASE_DDL in wanted:
        files[DDL_CONTROL] = control_ddl(current)
        items.append(
            Item(KIND_CONTROL, rules.CONTROL_TABLE, rules.PHASE_DDL, DDL_CONTROL)
        )
        for kind in rules.KIND_ORDER:
            group = [item for item in members if item.kind == kind]
            if not group:
                # A group file is written only when it carries an object, so the
                # tree is exactly the artifacts the manifest names.
                continue
            files[GROUP_FILES[kind]] = _group_ddl(current, found, kind, group)
            for item in group:
                items.append(Item(kind, item.name, rules.PHASE_DDL, GROUP_FILES[kind]))
        if bv_members:
            files[DDL_BV] = bv_group_ddl(current, found)
            for item in bv_members:
                items.append(Item(item.kind, item.name, rules.PHASE_DDL, DDL_BV))
    if rules.PHASE_LOAD in wanted:
        load_items = []
        for item in members:
            path = f"load/{item.name}.sql"
            files[path] = load_file(current, found, item)
            load_items.append(Item(item.kind, item.name, rules.PHASE_LOAD, path))
        for item in bv_members:
            path = f"load/{item.name}.sql"
            files[path] = bv_load_file(current, found, item)
            load_items.append(Item(item.kind, item.name, rules.PHASE_LOAD, path))
        files[LOAD_RUN_BATCH] = batch_file(current, load_items)
        items.extend(load_items)
        items.append(
            Item(KIND_BATCH, BATCH_NAME, rules.PHASE_LOAD, LOAD_RUN_BATCH)
        )
    return files, tuple(items)


# ---------------------------------------------------------------------------
# Task L6 - PIT and Bridge into the Business Vault (sections 10.2, 10.3, 11).
# ---------------------------------------------------------------------------
#
# Appended section: every name below is new, and the only names it takes from
# the body above are helpers that already existed (`_target`, `hk_column`,
# `hash_type`, `_zero_hash`, `_insert_head`, `_wrapped`, `_select_list`,
# `_create_table`, `_ghost`, `_prologue`, `_document`, `_fail`, `objects`).
# Nothing above was rewritten, so a model that holds no PIT and no Bridge still
# yields the exact L3/L4 tree.
#
# **One rule record per Business Vault kind, same seven fields.**
# `rules.LOAD_RULES` is keyed by RDV kind and was frozen at L3/L4, so the two BV
# records live here, in :data:`BV_LOAD_RULES`, as
# :class:`acpgen.rules.LoadRule` values carrying the very same seven fields -
# `strategy, key_columns, compare, ordering, overlap, sql_template,
# odt_template`. `sqlgen` reads them for the DDL and the load SQL, `odtgen`
# reads the same records for the data flow, so the two implementations cannot
# disagree about a BV object (section 11).
#
# **Columns (section 10.2).** A PIT carries `HK_<hub>`, `SNAPSHOT_DTS` and one
# `(HK_<sat>, LOAD_DTS_<sat>)` pair per satellite, in declared order; a Bridge
# carries `SNAPSHOT_DTS`, then the hash key of each declared hub and of each
# declared link, in declared order. `<sat>` is the satellite object name as
# declared - `SAT_CUSTOMER_CDC` gives `HK_SAT_CUSTOMER_CDC` - because the hub
# column already carries the `HK_<hub>` form and stripping the kind prefix
# would collide with it.
#
# **The snapshot calendar.** The BV group file creates `BV_SNAPSHOT_DATES`, the
# snapshot dates table of section 10.3, and an idempotent insert of one date per
# bind: the batch fills the calendar and the generated SQL reads no clock, so no
# statement holds `SYSDATE`/`SYSTIMESTAMP` and no date literal is invented.
#
# **Rebuilt, never merged.** A PIT and a Bridge are rebuilt for the snapshot
# range of the batch (`:snapshot_from_ts` inclusive, `:snapshot_to_ts`
# exclusive) with `INSERT ... SELECT ... WHERE NOT EXISTS`: the insert-only
# posture of section 10.3, no `MERGE`, and the same physical idempotency the L4
# patterns use. Each BV table carries the ghost row of section 10.2: zero hash
# keys and `SNAPSHOT_DTS` 1900-01-01.
#
# **What stays unproven.** `BLK-PIT-BRIDGE`: no Business Vault schema is
# reachable from this environment, so the calendar, the column set, the order
# and the statements are goldens - never an execution.

DDL_BV = "ddl/40_pit_bridge.sql"

KIND_PIT = "pit"
KIND_BRIDGE = "bridge"
BV_KIND_ORDER = (KIND_PIT, KIND_BRIDGE)

BV_WORDS = {
    KIND_PIT: "point-in-time table",
    KIND_BRIDGE: "bridge table",
}

BV_SNAPSHOT_TABLE = "BV_SNAPSHOT_DATES"
SNAPSHOT_DTS_COLUMN = "SNAPSHOT_DTS"
SNAPSHOT_LOAD_DTS_PREFIX = "LOAD_DTS_"

SNAPSHOT_FROM_BIND = "snapshot_from_ts"
SNAPSHOT_TO_BIND = "snapshot_to_ts"
SNAPSHOT_DATE_BIND = "snapshot_dts"
BV_BINDS = (SNAPSHOT_FROM_BIND, SNAPSHOT_TO_BIND)

SQL_TEMPLATE_PIT = "pit_rebuild_snapshot"
SQL_TEMPLATE_BRIDGE = "bridge_rebuild_snapshot"
COMPARE_SNAPSHOT = "snapshot"

HUB_ALIAS = "h"
KEY_ALIAS = "k"
GRID_ALIAS = "g"
LOOKUP_ALIAS = "l"
CHAIN_ALIAS = "c"
SNAPSHOT_ALIAS = "s"
TARGET_ALIAS = "b"
LINK_ALIAS_PREFIX = "l"

#: Task L6: one load rule per Business Vault kind, with the seven frozen fields
#: of :class:`acpgen.rules.LoadRule`. `key_columns` names the tokens the
#: generator expands: `hash_key` becomes the object's own hash columns,
#: `snapshot_dts` becomes the calendar column.
BV_LOAD_RULES = {
    KIND_PIT: rules.LoadRule(
        strategy=rules.STRATEGY_INSERT_MISSING,
        key_columns=("hash_key", "snapshot_dts"),
        compare=COMPARE_SNAPSHOT,
        ordering=(),
        overlap=False,
        sql_template=SQL_TEMPLATE_PIT,
        odt_template="odt/dataflows/pit.py",
    ),
    KIND_BRIDGE: rules.LoadRule(
        strategy=rules.STRATEGY_INSERT_MISSING,
        key_columns=("snapshot_dts", "hash_key"),
        compare=COMPARE_SNAPSHOT,
        ordering=(),
        overlap=False,
        sql_template=SQL_TEMPLATE_BRIDGE,
        odt_template="odt/dataflows/bridge.py",
    ),
}

BV_GROUP_NOTES = (
    "The Business Vault of the model: the snapshot calendar first, then one",
    "PIT table per pit and one Bridge table per bridge.",
    "Columns follow section 10.2: a PIT carries the hub hash key,",
    "SNAPSHOT_DTS and one hash-key and load-timestamp pair per satellite;",
    "a Bridge carries SNAPSHOT_DTS and the hash key of every hub and link",
    "of its chain.",
    "The batch fills the calendar, one bind per date. No statement of this",
    "file reads the clock: no SYSDATE and no SYSTIMESTAMP.",
)


def bv_rule(kind):
    """Return the :class:`acpgen.rules.LoadRule` of one BV kind, or raise."""

    rule = BV_LOAD_RULES.get(str(kind))
    if rule is None:
        raise _fail("GENERATE_RULE_MISSING", f"no load rule for BV kind {kind}")
    return rule


def bv_schema(current):
    """Return the allowlisted Business Vault schema name of the model."""

    name = str(current.target.bv_schema or "").strip()
    if not name:
        raise _fail("GENERATE_SCHEMA_MISSING", "target.bv_schema is missing")
    return rules.reject(name, "target.bv_schema")


def bv_objects(current):
    """Return the PIT then Bridge objects of the model, names allowlisted."""

    found = []
    for pit in current.pits:
        found.append(
            _Object(KIND_PIT, rules.reject(pit.name, "the pit name"), None, pit)
        )
    for bridge in current.bridges:
        found.append(
            _Object(
                KIND_BRIDGE,
                rules.reject(bridge.name, "the bridge name"),
                None,
                bridge,
            )
        )
    seen = set()
    for item in found:
        if item.name in seen:
            raise _fail(
                "GENERATE_OBJECT_DUPLICATE",
                f"{item.name} is declared twice in the model",
            )
        seen.add(item.name)
    return tuple(found)


def _rdv_index(current):
    """Return ``{kind: {name: object}}`` of every generated RDV object."""

    index = {}
    for item in objects(current):
        index.setdefault(item.kind, {})[item.name] = item
    return index


def pit_parts(current, item):
    """Return ``(hub, satellites)`` of one PIT, or raise a coded refusal."""

    index = _rdv_index(current)
    hub_name = str(item.body.hub or "").strip()
    if not hub_name:
        raise _fail("GENERATE_PIT_HUB", f"pit {item.name} names no hub")
    hub = index.get(rules.KIND_HUB, {}).get(hub_name)
    if hub is None:
        raise _fail(
            "GENERATE_PIT_HUB",
            f"pit {item.name} names no hub of the model: {hub_name}",
        )
    satellites = []
    for name in item.body.satellites:
        satellite = index.get(rules.KIND_SATELLITE, {}).get(str(name))
        if satellite is None:
            raise _fail(
                "GENERATE_PIT_SATELLITE",
                f"pit {item.name} names no satellite of the model: {name}",
            )
        if str(satellite.body.parent) != hub_name:
            raise _fail(
                "GENERATE_PIT_SATELLITE",
                f"pit {item.name} names satellite {name} of"
                f" {satellite.body.parent}, not of {hub_name}",
            )
        satellites.append(satellite)
    if not satellites:
        raise _fail(
            "GENERATE_PIT_SATELLITE", f"pit {item.name} names no satellite"
        )
    return hub, tuple(satellites)


def bridge_parts(current, item):
    """Return ``(hubs, links)`` of one Bridge, or raise a coded refusal."""

    index = _rdv_index(current)
    links = []
    for name in item.body.links:
        link = index.get(rules.KIND_LINK, {}).get(str(name))
        if link is None:
            raise _fail(
                "GENERATE_BRIDGE_LINK",
                f"bridge {item.name} names no link of the model: {name}",
            )
        links.append(link)
    if not links:
        raise _fail("GENERATE_BRIDGE_LINK", f"bridge {item.name} names no link")
    for left, right in zip(links, links[1:]):
        shared = [
            name
            for name in left.body.hub_names()
            if name in right.body.hub_names()
        ]
        if not shared:
            raise _fail(
                "GENERATE_BRIDGE_CHAIN",
                f"bridge {item.name} links {left.name} and {right.name} share"
                " no hub, so they are not consecutive",
            )
    carried = []
    for link in links:
        for owner in link.body.hubs:
            if owner.hub not in carried:
                carried.append(owner.hub)
    hubs = []
    for name in item.body.hubs:
        text = str(name)
        if text not in carried:
            raise _fail(
                "GENERATE_BRIDGE_HUB",
                f"bridge {item.name} names hub {text}, which no link of its"
                " chain carries",
            )
        hubs.append(text)
    if not hubs:
        raise _fail("GENERATE_BRIDGE_HUB", f"bridge {item.name} names no hub")
    return tuple(hubs), tuple(links)


def pit_hash_columns(current, item):
    """Return the hash-key columns a PIT's own primary key is built on."""

    hub, _ = pit_parts(current, item)
    return (hk_column(hub.name, current.conventions),)


def bridge_hash_columns(current, item):
    """Return the hash-key columns a Bridge's own primary key is built on."""

    hubs, links = bridge_parts(current, item)
    names = [hk_column(name, current.conventions) for name in hubs]
    names.extend(hk_column(link.name, current.conventions) for link in links)
    return tuple(names)


def bv_key_columns(rule, hash_columns):
    """Return the primary-key columns one BV rule demands, in order."""

    tokens = {
        "hash_key": tuple(hash_columns),
        "snapshot_dts": SNAPSHOT_DTS_COLUMN,
    }
    columns = []
    for token in rule.key_columns:
        if token not in tokens:
            raise _fail("GENERATE_RULE_MISSING", f"unknown key column token: {token}")
        value = tokens[token]
        if token == "hash_key":
            columns.extend(value)
            continue
        columns.append(value)
    return columns


def pit_columns(current, item):
    """Return ``(columns, types)`` of one PIT, in section 10.2 order."""

    hub, satellites = pit_parts(current, item)
    key_type = hash_type(current.conventions)
    columns = [hk_column(hub.name, current.conventions), SNAPSHOT_DTS_COLUMN]
    types = [key_type, rules.LOAD_DTS_TYPE]
    for satellite in satellites:
        columns.append(rules.HK_PREFIX + satellite.name)
        types.append(key_type)
        columns.append(SNAPSHOT_LOAD_DTS_PREFIX + satellite.name)
        types.append(rules.LOAD_DTS_TYPE)
    return columns, types


def bridge_columns(current, item):
    """Return ``(columns, types)`` of one Bridge, in section 10.2 order."""

    hubs, links = bridge_parts(current, item)
    key_type = hash_type(current.conventions)
    columns = [SNAPSHOT_DTS_COLUMN]
    types = [rules.LOAD_DTS_TYPE]
    for name in hubs:
        columns.append(hk_column(name, current.conventions))
        types.append(key_type)
    for link in links:
        columns.append(hk_column(link.name, current.conventions))
        types.append(key_type)
    return columns, types


def bv_table_columns(current, item):
    """Return ``(columns, types, key)`` of one BV table, collision-checked."""

    if item.kind == KIND_PIT:
        columns, types = pit_columns(current, item)
        hashes = pit_hash_columns(current, item)
    elif item.kind == KIND_BRIDGE:
        columns, types = bridge_columns(current, item)
        hashes = bridge_hash_columns(current, item)
    else:
        raise _fail("GENERATE_RULE_MISSING", f"{item.name} is not a BV object")
    seen = set()
    for name in columns:
        if name in seen:
            raise _fail(
                "GENERATE_COLUMN_COLLISION",
                f"{item.name} declares column {name} twice",
            )
        seen.add(name)
        rules.reject(name, f"a column of {item.name}")
    return columns, types, bv_key_columns(bv_rule(item.kind), hashes)


def _snapshot_values(columns):
    """Return the pinned ghost value of every snapshot column of one BV table."""

    values = {}
    for name in columns:
        if name == SNAPSHOT_DTS_COLUMN or name.startswith(SNAPSHOT_LOAD_DTS_PREFIX):
            values[name] = rules.GHOST_LOAD_DTS
    return values


def snapshot_calendar(current):
    """Return the lines that create and fill ``BV_SNAPSHOT_DATES``."""

    schema = bv_schema(current)
    table = f"{schema}.{BV_SNAPSHOT_TABLE}"
    return [
        f"CREATE TABLE {table} (",
        f"  {SNAPSHOT_DTS_COLUMN} {rules.LOAD_DTS_TYPE} NOT NULL,",
        f"  CONSTRAINT {rules.CONSTRAINT_PREFIX}{BV_SNAPSHOT_TABLE}"
        f" PRIMARY KEY ({SNAPSHOT_DTS_COLUMN})",
        ");",
        f"INSERT INTO {table} ({SNAPSHOT_DTS_COLUMN})",
        f"SELECT :{SNAPSHOT_DATE_BIND} AS {SNAPSHOT_DTS_COLUMN}",
        "FROM dual",
        "WHERE NOT EXISTS (",
        f"  SELECT 1 FROM {table} d",
        f"  WHERE d.{SNAPSHOT_DTS_COLUMN} = :{SNAPSHOT_DATE_BIND}",
        ");",
    ]


def bv_group_ddl(current, found=None):
    """Return the text of ``ddl/40_pit_bridge.sql``: calendar, PITs, Bridges."""

    schema = bv_schema(current)
    zero = _zero_hash(current.conventions)
    members = bv_objects(current)
    if not members:
        raise _fail("GENERATE_GROUP_EMPTY", "the BV group holds no object")
    calendar = snapshot_calendar(current)
    blocks = [
        _prologue(
            f"{DDL_BV}: the Business Vault - calendar, PIT and Bridge.",
            BV_GROUP_NOTES,
        ),
        calendar[:4],
        calendar[4:],
    ]
    for item in members:
        columns, types, key = bv_table_columns(current, item)
        blocks.append(_create_table(schema, item.name, columns, types, key))
        blocks.append(
            _ghost(schema, item.name, columns, key, zero, _snapshot_values(columns))
        )
    return _document(blocks, DDL_BV)


def _snapshot_cte(current):
    """Return the CTE block that reads the calendar range of the batch."""

    schema = bv_schema(current)
    return [
        "snapshots AS (",
        f"  SELECT {SNAPSHOT_ALIAS}.{SNAPSHOT_DTS_COLUMN}",
        f"  FROM {schema}.{BV_SNAPSHOT_TABLE} {SNAPSHOT_ALIAS}",
        f"  WHERE {SNAPSHOT_ALIAS}.{SNAPSHOT_DTS_COLUMN}"
        f" >= :{SNAPSHOT_FROM_BIND}",
        f"    AND {SNAPSHOT_ALIAS}.{SNAPSHOT_DTS_COLUMN}"
        f" < :{SNAPSHOT_TO_BIND}",
        ")",
    ]


def _not_exists(schema, name, key, references):
    """Return the ``NOT EXISTS`` lines that keep one BV table idempotent."""

    lines = [
        "WHERE NOT EXISTS (",
        f"  SELECT 1 FROM {schema}.{name} {TARGET_ALIAS}",
    ]
    for index, column in enumerate(key):
        lead = "  WHERE" if index == 0 else "    AND"
        lines.append(f"{lead} {TARGET_ALIAS}.{column} = {references[column]}")
    lines.append(");")
    return lines


def pit_statement(current, item):
    """Return the lines of one PIT rebuild over the snapshot range of a batch."""

    schema = bv_schema(current)
    rdv = _target(current)
    conventions = current.conventions
    hub, satellites = pit_parts(current, item)
    hub_key = hk_column(hub.name, conventions)
    columns, _ = pit_columns(current, item)
    zero = _zero_hash(conventions)
    lines = _insert_head(schema, item.name, columns)
    blocks = [
        _snapshot_cte(current),
        [
            "keys AS (",
            "  SELECT",
            f"    {HUB_ALIAS}.{hub_key} AS {hub_key}",
            f"  FROM {rdv}.{hub.name} {HUB_ALIAS}",
            f"  WHERE {HUB_ALIAS}.{hub_key} <> {zero}",
            ")",
        ],
        [
            "grid AS (",
            "  SELECT",
            f"    {KEY_ALIAS}.{hub_key} AS {hub_key},",
            f"    {SNAPSHOT_ALIAS}.{SNAPSHOT_DTS_COLUMN}"
            f" AS {SNAPSHOT_DTS_COLUMN}",
            f"  FROM keys {KEY_ALIAS}",
            f"  CROSS JOIN snapshots {SNAPSHOT_ALIAS}",
            ")",
        ],
    ]
    lookup = ["lookup AS (", "  SELECT"]
    lookup.extend(
        [
            f"    {GRID_ALIAS}.{hub_key} AS {hub_key},",
            f"    {GRID_ALIAS}.{SNAPSHOT_DTS_COLUMN}"
            f" AS {SNAPSHOT_DTS_COLUMN},",
        ]
    )
    for index, satellite in enumerate(satellites):
        load_dts = SNAPSHOT_LOAD_DTS_PREFIX + satellite.name
        lookup.append(
            f"    {GRID_ALIAS}.{hub_key} AS {rules.HK_PREFIX}{satellite.name},"
        )
        lookup.extend(
            [
                "    (",
                f"      SELECT MAX({HUB_ALIAS}.{rules.LOAD_DTS_COLUMN})",
                f"      FROM {rdv}.{satellite.name} {HUB_ALIAS}",
                f"      WHERE {HUB_ALIAS}.{hub_key} = {GRID_ALIAS}.{hub_key}",
                f"        AND {HUB_ALIAS}.{rules.LOAD_DTS_COLUMN}"
                f" <= {GRID_ALIAS}.{SNAPSHOT_DTS_COLUMN}",
            ]
        )
        tail = "," if index < len(satellites) - 1 else ""
        lookup.append(f"    ) AS {load_dts}{tail}")
    lookup.append(f"  FROM grid {GRID_ALIAS}")
    lookup.append(")")
    blocks.append(lookup)
    blocks[0][0] = "WITH " + blocks[0][0]
    lines.extend(_select_list(blocks))
    lines.append("SELECT")
    output = [f"{LOOKUP_ALIAS}.{hub_key}"]
    output.append(f"{LOOKUP_ALIAS}.{SNAPSHOT_DTS_COLUMN}")
    for satellite in satellites:
        output.append(f"{LOOKUP_ALIAS}.{rules.HK_PREFIX}{satellite.name}")
        output.append(f"{LOOKUP_ALIAS}.{SNAPSHOT_LOAD_DTS_PREFIX}{satellite.name}")
    lines.extend(_wrapped(output, TOP_INDENT))
    lines.append(f"FROM lookup {LOOKUP_ALIAS}")
    references = {
        hub_key: f"{LOOKUP_ALIAS}.{hub_key}",
        SNAPSHOT_DTS_COLUMN: f"{LOOKUP_ALIAS}.{SNAPSHOT_DTS_COLUMN}",
    }
    lines.extend(
        _not_exists(
            schema, item.name, bv_key_columns(bv_rule(KIND_PIT), (hub_key,)),
            references,
        )
    )
    return lines


def bridge_statement(current, item):
    """Return the lines of one Bridge rebuild over the snapshot range."""

    schema = bv_schema(current)
    rdv = _target(current)
    conventions = current.conventions
    hubs, links = bridge_parts(current, item)
    hub_keys = [hk_column(name, conventions) for name in hubs]
    link_keys = [hk_column(link.name, conventions) for link in links]
    columns, _ = bridge_columns(current, item)
    zero = _zero_hash(conventions)
    aliases = [f"{LINK_ALIAS_PREFIX}{index}" for index in range(len(links))]
    carriers = {}
    for link, alias in zip(links, aliases):
        for owner in link.body.hubs:
            carriers.setdefault(owner.hub, alias)
    chain = ["chain AS (", "  SELECT"]
    select = []
    for name, key in zip(hubs, hub_keys):
        select.append([f"    {carriers[name]}.{key} AS {key}"])
    for key, alias in zip(link_keys, aliases):
        select.append([f"    {alias}.{key} AS {key}"])
    chain.extend(_select_list(select))
    chain.append(f"  FROM {rdv}.{links[0].name} {aliases[0]}")
    for index in range(1, len(links)):
        left, right = links[index - 1], links[index]
        alias = aliases[index]
        chain.append(f"  JOIN {rdv}.{right.name} {alias}")
        shared = [
            name
            for name in left.body.hub_names()
            if name in right.body.hub_names()
        ]
        for position, name in enumerate(shared):
            lead = "    ON" if position == 0 else "    AND"
            key = hk_column(name, conventions)
            chain.append(f"{lead} {alias}.{key} = {aliases[index - 1]}.{key}")
    chain.append(f"  WHERE {aliases[0]}.{link_keys[0]} <> {zero}")
    for index in range(1, len(links)):
        chain.append(f"    AND {aliases[index]}.{link_keys[index]} <> {zero}")
    chain.append(")")
    lines = _insert_head(schema, item.name, columns)
    blocks = [chain, _snapshot_cte(current)]
    blocks[0][0] = "WITH " + blocks[0][0]
    lines.extend(_select_list(blocks))
    lines.append("SELECT")
    output = [f"{SNAPSHOT_ALIAS}.{SNAPSHOT_DTS_COLUMN}"]
    output.extend(f"{CHAIN_ALIAS}.{key}" for key in hub_keys + link_keys)
    lines.extend(_wrapped(output, TOP_INDENT))
    lines.append(f"FROM chain {CHAIN_ALIAS}")
    lines.append(f"CROSS JOIN snapshots {SNAPSHOT_ALIAS}")
    references = {SNAPSHOT_DTS_COLUMN: f"{SNAPSHOT_ALIAS}.{SNAPSHOT_DTS_COLUMN}"}
    for key in hub_keys + link_keys:
        references[key] = f"{CHAIN_ALIAS}.{key}"
    lines.extend(
        _not_exists(
            schema,
            item.name,
            bv_key_columns(bv_rule(KIND_BRIDGE), tuple(hub_keys + link_keys)),
            references,
        )
    )
    return lines


def bv_statement(current, item):
    """Return the statement lines of one BV object, refusing an unknown kind."""

    if item.kind == KIND_PIT:
        return pit_statement(current, item)
    if item.kind == KIND_BRIDGE:
        return bridge_statement(current, item)
    raise _fail(
        "GENERATE_RULE_MISSING", f"no BV statement for {item.name}: {item.kind}"
    )


def bv_bind_notes(current, item):
    """Return the comment lines that document one BV load file."""

    schema = bv_schema(current)
    notes = [
        f"Written to {schema}.{item.name} (target.bv_schema, section 12).",
        "Binds, and every load value is a bind; no model value is a literal:",
        f"  :{SNAPSHOT_FROM_BIND} TIMESTAMP(6), first snapshot, inclusive;",
        f"  :{SNAPSHOT_TO_BIND} TIMESTAMP(6), last snapshot, exclusive.",
        f"The calendar is {schema}.{BV_SNAPSHOT_TABLE}, filled by the batch.",
        "No SYSDATE and no SYSTIMESTAMP: insert missing only.",
    ]
    if item.kind == KIND_PIT:
        hub, satellites = pit_parts(current, item)
        notes.append("Hub " + hub.name + ".")
        notes.append(
            "Satellites " + ", ".join(item.name for item in satellites) + "."
        )
    else:
        hubs, links = bridge_parts(current, item)
        notes.append("Hubs " + ", ".join(hubs) + ".")
        notes.append("Chain " + ", ".join(link.name for link in links) + ".")
    return notes


def bv_load_file(current, found, item):
    """Return the text of the load file of one PIT or one Bridge."""

    word = BV_WORDS[item.kind]
    blocks = [
        _prologue(
            f"{item.name} ({word}) of the Business Vault.",
            bv_bind_notes(current, item),
        ),
        ["-- one statement: rebuild the snapshot range of the batch."]
        + bv_statement(current, item),
    ]
    return _document(blocks, f"load/{item.name}.sql")
