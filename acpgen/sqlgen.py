"""DDL and load SQL generation (spec/acpgen.spec Part B sections 10.1-10.4, 11).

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
  key and per batch. A standard satellite keeps the latest state of each hash
  key in the batch and inserts it only when its ``HASHDIFF`` differs from the
  latest value already stored.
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
"""

import re
from dataclasses import dataclass

from . import errors, presentation, rules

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
    return sorted(found, key=lambda item: (order[item.kind], item.name))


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
        parent = str(item.body.parent or "")
        if not parent:
            raise _fail(
                "GENERATE_PARENT_UNKNOWN", f"satellite {item.name} names no parent"
            )
        columns.append(hk_column(parent, conventions))
        types.append(key_type)
        columns.append(rules.LOAD_DTS_COLUMN)
        types.append(rules.LOAD_DTS_TYPE)
        columns.append(rules.HASHDIFF_COLUMN)
        types.append(key_type)
        attributes = _column_names(found, item.table.name, item.body.columns)
        columns.extend(attributes)
        types.extend(_types(found, item.table.name, attributes))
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


def _required_columns(columns):
    """Return the technical columns declared NOT NULL."""

    required = {rules.HASHDIFF_COLUMN, rules.LOAD_DTS_COLUMN, rules.RECORD_SOURCE_COLUMN}
    return {
        name
        for name in columns
        if name in required or name.startswith(rules.HK_PREFIX)
    }


def _create_table(schema, name, columns, types, key):
    """Return the lines of one CREATE TABLE statement."""

    required = _required_columns(columns)
    lines = [f"CREATE TABLE {schema}.{name} ("]
    for index, column in enumerate(columns):
        nullability = " NOT NULL" if column in required else ""
        lines.append(f"  {column} {types[index]}{nullability},")
    constraint = rules.CONSTRAINT_PREFIX + name
    primary = ", ".join(key)
    lines.append(f"  CONSTRAINT {constraint} PRIMARY KEY ({primary})")
    lines.append(");")
    return lines


def _ghost(schema, name, columns, key, zero):
    """Return the lines of the ghost-row INSERT of one object."""

    rendered = []
    for column in columns:
        if column.startswith(rules.HK_PREFIX) or column == rules.HASHDIFF_COLUMN:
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
    blocks = [_prologue(f"{GROUP_FILES[kind]}: {title}", notes)]
    if not members:
        raise _fail("GENERATE_GROUP_EMPTY", f"the {kind} group holds no object")
    rule = rules.rule_for(kind)
    zero = _zero_hash(conventions)
    for item in members:
        columns, types = _table_columns(kind, item, current, found, conventions)
        key = _key_columns(rule, columns[0])
        blocks.append(_create_table(schema, item.name, columns, types, key))
        blocks.append(_ghost(schema, item.name, columns, key, zero))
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
    lines.append("first_seen AS (")
    lines.append("  SELECT")
    grouped = [hk] + list(business) + list(owners)
    parts = [f"{ROW_ALIAS}.{name}" for name in grouped]
    parts.append(f"MIN({ROW_ALIAS}.{rules.LOAD_DTS_COLUMN}) AS {rules.LOAD_DTS_COLUMN}")
    lines.extend(_wrapped(parts, SELECT_INDENT))
    lines.append(f"  FROM src {ROW_ALIAS}")
    lines.append("  GROUP BY")
    lines.extend(_wrapped([f"{ROW_ALIAS}.{name}" for name in grouped], SELECT_INDENT))
    lines.append(")")
    lines.append("SELECT")
    output = [f"f.{name}" for name in grouped]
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
    lines.append("candidates AS (")
    lines.append("  SELECT")
    carried = [hk, rules.LOAD_DTS_COLUMN, rules.HASHDIFF_COLUMN] + attributes
    lines.extend(_wrapped([f"{ROW_ALIAS}.{name}" for name in carried], SELECT_INDENT))
    lines[-1] = lines[-1] + ","
    rule = rules.rule_for(rules.KIND_SATELLITE)
    ordering = {"change_ts": change_ts, "scn": scn}
    keys = [f"{ROW_ALIAS}.{ordering[key]} DESC" for key in rule.ordering]
    keys.append(f"{ROW_ALIAS}.{rules.HASHDIFF_COLUMN} DESC")
    lines.append("    ROW_NUMBER() OVER (")
    lines.append(f"      PARTITION BY {ROW_ALIAS}.{hk}")
    lines.append(f"      ORDER BY {', '.join(keys)}) AS RN")
    lines.append(f"  FROM src {ROW_ALIAS}")
    lines.append("),")
    lines.append("latest AS (")
    lines.append("  SELECT")
    lines.extend(_wrapped([f"r.{name}" for name in carried], SELECT_INDENT))
    lines.append("  FROM candidates r")
    lines.append("  WHERE r.RN = 1")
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
    lines.append(f"FROM latest {LATEST_ALIAS}")
    lines.append(f"LEFT JOIN known {KNOWN_ALIAS}")
    lines.append(f"  ON {KNOWN_ALIAS}.{hk} = {LATEST_ALIAS}.{hk}")
    lines.append(f"WHERE {KNOWN_ALIAS}.{hk} IS NULL")
    lines.append(
        f"  OR {KNOWN_ALIAS}.{rules.HASHDIFF_COLUMN}"
        f" <> {LATEST_ALIAS}.{rules.HASHDIFF_COLUMN};"
    )
    return lines


def _statement(current, found, item, delta):
    """Return the statement lines of one object and one window."""

    if item.kind == rules.KIND_SATELLITE:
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
        state = (
            "The batch keeps the latest state per hash key, deduped on the",
            "hash key, the timestamp and the SCN.",
        )
    else:
        state = "The batch keeps one row per hash key, first appearance first."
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

    lines = ["-- step 4: run the object files in order: hubs, links, satellites."]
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
    if rules.PHASE_LOAD in wanted:
        load_items = []
        for item in members:
            path = f"load/{item.name}.sql"
            files[path] = load_file(current, found, item)
            load_items.append(Item(item.kind, item.name, rules.PHASE_LOAD, path))
        files[LOAD_RUN_BATCH] = batch_file(current, load_items)
        items.extend(load_items)
        items.append(
            Item(KIND_BATCH, BATCH_NAME, rules.PHASE_LOAD, LOAD_RUN_BATCH)
        )
    return files, tuple(items)
