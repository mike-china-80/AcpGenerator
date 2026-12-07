"""Metadata acquisition for ``discover`` (spec/acpgen.spec Part B sections 6, 6.1).

This task lands the **offline** half only: the source protocol, the fixture
source, the discovery algorithm and the command. The live ``oracledb`` section is
appended by task B-L1b at the end of this module (see "Live section" below); no
``oracledb`` import happens at module import time, so every command runs on an
install without the ``db`` extra.

The source protocol
===================

A source is any object with these eight methods; :class:`FixtureSource`
implements them from a JSON file of raw data-dictionary rows, and a test injects
its own:

``objects()``
    An iterable of mappings with ``name``, ``kind`` (``VIEW`` or ``TABLE``) and
    ``comment`` - the rows of ``ALL_VIEWS``/``ALL_TABLES``/``ALL_TAB_COMMENTS``.

``columns(object_name)``
    An iterable of :class:`acpgen.snapshot.Column` - ``ALL_TAB_COLUMNS`` plus
    ``ALL_COL_COMMENTS``.

``constraints(object_name)``
    An iterable of :class:`acpgen.snapshot.Constraint` (``PK``, ``UK``, ``FK``)
    of that object, read from ``ALL_CONSTRAINTS``/``ALL_CONS_COLUMNS``.

``unique_indexes(object_name)``
    An iterable of :class:`acpgen.snapshot.UniqueIndex` - ``ALL_INDEXES`` with
    ``ALL_IND_COLUMNS``, uniqueness ``UNIQUE`` only.

``lineage(object_name)``
    A mapping with ``base_tables``: the base tables ``ALL_DEPENDENCIES`` shows
    for a view. Not called for a table.

``row_counts()``
    A mapping ``object name -> int or None`` - ``ALL_TABLES.NUM_ROWS``, ``None``
    when statistics are stale.

``active_tables()``
    The configured ``source.active_tables`` mapping (view or table name ->
    base table name), from ``conn.yaml``.

``identity()``
    A short diagnostic label (``fixture raw_dict.json``), used by ``--verbose``
    only. It never carries an absolute path, a dsn or a user name.

Resolution of the active source (section 6.1, including the two v2.3
amendments)
=========================================================================

- A ``TABLE`` is its own active source: no lineage walk, and its **native**
  constraints and unique indexes are used as-is.
- A ``VIEW`` gets the configured active table when ``active_tables`` names one;
  when that table is outside the visible lineage the command logs a WARNING and
  uses it as-is (amendment 1).
- A ``VIEW`` with no configuration picks the single visible base table, or the
  single base table that is not a history table (``*_HIST``, ``*_HISTORY``,
  ``*_HST``). Anything else stays unresolved and nothing is transposed.
- A configured key that matches no object of the schema fails with ``active_tables
  key <key> is unavailable in schema <schema>`` (amendment 2).

``lineage.resolution`` in the snapshot records which path produced the active
table: ``table``, ``lineage``, ``configured`` or ``unresolved``.

Transposition matches a base-table constraint column to a view column by **name
and data type** (section 9.1 step 2) and keeps the constraint name; an FK keeps
its referenced schema, table and columns.
"""

import json
import os
import re
from collections.abc import Mapping
from pathlib import Path

from . import config as conn_config
from . import errors, log, presentation, snapshot, workspace, yaml_io
from .snapshot import Column, Constraint, Lineage, Snapshot, SnapshotObject, UniqueIndex

METADATA_DIR = "metadata"
SCHEMA_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_$#]{0,29}$")
HISTORY_SUFFIXES = ("_HIST", "_HISTORY", "_HST")
KIND_VIEW = snapshot.OBJECT_VIEW
KIND_TABLE = snapshot.OBJECT_TABLE
CONSTRAINT_TYPES = {"P": "PK", "U": "UK", "R": "FK"}


def _fail(code, message):
    """Return the coded config error of one discovery failure."""

    return errors.ConfigError(code, message)


def _normalize_type(value):
    """Normalize a data type for name+type matching."""

    return " ".join(str(value or "").upper().split())


def _is_history_table(name):
    """True when ``name`` looks like a history table of the ``CDC_view`` layer."""

    text = str(name).upper()
    return any(text.endswith(suffix) for suffix in HISTORY_SUFFIXES)


class FixtureSource:
    """A source that serves raw data-dictionary rows from one JSON fixture.

    The fixture holds one key per query family - ``objects``, ``columns``,
    ``constraints``, ``indexes``, ``dependencies``, ``active_tables`` - and each
    value is a list of row mappings named after the Oracle data-dictionary
    columns they stand for. This is the offline half of section 15 criterion 1:
    the same code path as a live read, with synthetic rows (``BLK-15.1-live``
    records what only a real schema can prove).
    """

    def __init__(self, path):
        self.path = Path(path)
        self._rows = None

    def identity(self):
        return f"fixture {self.path.name}"

    def _document(self):
        if self._rows is None:
            try:
                raw = self.path.read_bytes()
            except OSError:
                raise _fail(
                    "DISCOVERY_FIXTURE_UNREADABLE", f"{self.path.name} cannot be read"
                ) from None
            try:
                document = json.loads(raw.decode("utf-8"))
            except (UnicodeDecodeError, ValueError):
                raise _fail(
                    "DISCOVERY_FIXTURE_INVALID", f"{self.path.name} is not valid JSON"
                ) from None
            if not isinstance(document, Mapping):
                raise _fail(
                    "DISCOVERY_FIXTURE_INVALID", f"{self.path.name} must hold a mapping"
                )
            self._rows = document
        return self._rows

    def _family(self, name):
        return list(self._document().get(name) or [])

    def _object_rows(self):
        found = []
        for row in self._family("objects"):
            found.append(
                {
                    "name": str(row.get("OBJECT_NAME", "")),
                    "kind": str(row.get("OBJECT_TYPE", "")).upper(),
                    "comment": row.get("COMMENTS"),
                    "row_count": row.get("NUM_ROWS"),
                }
            )
        return found

    def objects(self):
        return [
            {"name": row["name"], "kind": row["kind"], "comment": row["comment"]}
            for row in self._object_rows()
        ]

    def columns(self, object_name):
        wanted = str(object_name).upper()
        found = []
        rows = [
            row
            for row in self._family("columns")
            if str(row.get("TABLE_NAME", "")).upper() == wanted
        ]
        for row in sorted(rows, key=lambda item: int(item.get("COLUMN_ID") or 0)):
            found.append(
                Column(
                    name=str(row.get("COLUMN_NAME", "")),
                    data_type=str(row.get("DATA_TYPE", "")),
                    nullable=str(row.get("NULLABLE", "Y")).upper() == "Y",
                    position=int(row.get("COLUMN_ID") or 0),
                    comment=row.get("COMMENTS"),
                )
            )
        return found

    def constraints(self, object_name):
        wanted = str(object_name).upper()
        grouped = {}
        for row in self._family("constraints"):
            if str(row.get("TABLE_NAME", "")).upper() != wanted:
                continue
            name = str(row.get("CONSTRAINT_NAME", ""))
            entry = grouped.setdefault(
                name,
                {
                    "name": name,
                    "kind": CONSTRAINT_TYPES.get(
                        str(row.get("CONSTRAINT_TYPE", "")).upper(),
                        str(row.get("CONSTRAINT_TYPE", "")),
                    ),
                    "columns": [],
                    "ref_schema": row.get("R_OWNER"),
                    "ref_table": row.get("R_TABLE_NAME"),
                    "ref_columns": [],
                },
            )
            if row.get("COLUMN_NAME"):
                entry["columns"].append(str(row["COLUMN_NAME"]))
            if row.get("R_COLUMN_NAME"):
                entry["ref_columns"].append(str(row["R_COLUMN_NAME"]))
        return [
            Constraint(**entry)
            for entry in sorted(grouped.values(), key=lambda item: item["name"])
        ]

    def unique_indexes(self, object_name):
        wanted = str(object_name).upper()
        grouped = {}
        for row in self._family("indexes"):
            if str(row.get("TABLE_NAME", "")).upper() != wanted:
                continue
            if str(row.get("UNIQUENESS", "")).upper() != "UNIQUE":
                continue
            name = str(row.get("INDEX_NAME", ""))
            entry = grouped.setdefault(name, {"name": name, "columns": []})
            if row.get("COLUMN_NAME"):
                entry["columns"].append(str(row["COLUMN_NAME"]))
        return [
            UniqueIndex(**entry)
            for entry in sorted(grouped.values(), key=lambda item: item["name"])
        ]

    def lineage(self, object_name):
        wanted = str(object_name).upper()
        base_tables = []
        for row in self._family("dependencies"):
            if str(row.get("NAME", "")).upper() != wanted:
                continue
            referenced = row.get("REFERENCED_NAME")
            if referenced and str(referenced) not in base_tables:
                base_tables.append(str(referenced))
        return {"base_tables": base_tables}

    def row_counts(self):
        return {
            row["name"]: None if row["row_count"] is None else int(row["row_count"])
            for row in self._object_rows()
        }

    def active_tables(self):
        return {
            str(row.get("NAME", "")): str(row.get("BASE_TABLE", ""))
            for row in self._family("active_tables")
        }


def _base_types(columns):
    """Return the normalized ``name -> type`` mapping of a base table."""

    return {column.name.upper(): _normalize_type(column.data_type) for column in columns}


def _transposed_items(columns, base_types, items):
    """Keep the constraints/indexes whose every column matches by name and type.

    ``columns`` is the view's column list, ``base_types`` the base table's
    ``name -> type`` mapping, ``items`` the base-table constraints or unique
    indexes. An item survives only when each of its columns exists on the view
    with the same data type; the snapshot order of the item is the base-table
    order.
    """

    view_types = {column.name.upper(): _normalize_type(column.data_type) for column in columns}
    kept = []
    for item in items:
        matched = []
        for name in item.columns:
            key = name.upper()
            if key not in view_types or view_types[key] != base_types.get(key, ""):
                matched = []
                break
            matched.append(name)
        if matched and len(matched) == len(item.columns):
            kept.append((item, tuple(matched)))
    return kept


def resolve_active_table(name, base_tables, configured=None, logger=None):
    """Return ``(active_table, resolution)`` for one object of the schema."""

    visible = [str(item) for item in base_tables]
    if configured:
        if str(configured) not in visible and logger is not None:
            logger.warning(
                "%s: active table %s is outside the visible lineage; using it",
                name,
                configured,
            )
        return str(configured), snapshot.RESOLUTION_CONFIGURED
    if not visible:
        if logger is not None:
            logger.debug("%s: no visible base table; nothing to transpose", name)
        return None, snapshot.RESOLUTION_UNRESOLVED
    if len(visible) == 1:
        return visible[0], snapshot.RESOLUTION_LINEAGE
    active = [item for item in visible if not _is_history_table(item)]
    if len(active) == 1:
        return active[0], snapshot.RESOLUTION_LINEAGE
    if logger is not None:
        logger.debug(
            "%s: ambiguous lineage (%d base tables); nothing to transpose",
            name,
            len(visible),
        )
    return None, snapshot.RESOLUTION_UNRESOLVED


def discover_snapshot(source, schema, logger=None):
    """Build the :class:`acpgen.snapshot.Snapshot` of ``schema`` from ``source``."""

    schema_name = str(schema or "").strip()
    if not SCHEMA_RE.match(schema_name):
        raise _fail(
            "DISCOVERY_SCHEMA_INVALID", f"schema {schema_name!r} is not a valid name"
        )
    configured = dict(source.active_tables() or {})
    rows = sorted(
        list(source.objects()),
        key=lambda row: (str(row.get("kind", "")).upper(), str(row.get("name", ""))),
    )
    known = {str(row.get("name", "")) for row in rows}
    for key in sorted(configured):
        if key not in known:
            raise _fail(
                "DISCOVERY_ACTIVE_TABLE_UNAVAILABLE",
                f"active_tables key {key} is unavailable in schema {schema_name}",
            )
    counts = dict(source.row_counts() or {})
    objects = []
    for row in rows:
        name = str(row.get("name", ""))
        kind = str(row.get("kind", "")).upper()
        visible = []
        constraints = []
        indexes = []
        if kind == KIND_TABLE:
            active, resolution = name, snapshot.RESOLUTION_TABLE
            constraints = list(source.constraints(name))
            indexes = list(source.unique_indexes(name))
        elif kind == KIND_VIEW:
            visible = list(source.lineage(name).get("base_tables") or [])
            active, resolution = resolve_active_table(
                name, visible, configured.get(name), logger
            )
            if active is not None:
                base_types = _base_types(list(source.columns(active)))
                columns_of_view = list(source.columns(name))
                constraints = [
                    Constraint(
                        name=item.name,
                        kind=item.kind,
                        columns=matched,
                        ref_schema=item.ref_schema,
                        ref_table=item.ref_table,
                        ref_columns=item.ref_columns,
                    )
                    for item, matched in _transposed_items(
                        columns_of_view, base_types, source.constraints(active)
                    )
                ]
                indexes = [
                    UniqueIndex(name=item.name, columns=matched)
                    for item, matched in _transposed_items(
                        columns_of_view, base_types, source.unique_indexes(active)
                    )
                ]
        else:
            raise _fail(
                "DISCOVERY_OBJECT_KIND", f"object {name} has an unknown kind: {kind}"
            )
        objects.append(
            SnapshotObject(
                name=name,
                kind=kind,
                comment=row.get("comment"),
                row_count=counts.get(name),
                columns=tuple(source.columns(name)),
                constraints=tuple(constraints),
                unique_indexes=tuple(indexes),
                lineage=Lineage(
                    active_table=active,
                    base_tables=tuple(visible),
                    resolution=resolution,
                ),
            )
        )
    return Snapshot(
        snapshot_version=snapshot.SNAPSHOT_VERSION,
        schema=schema_name,
        objects=objects,
    )


def _workspace(value):
    """Return a :class:`acpgen.workspace.Workspace` for ``value`` (default: cwd)."""

    if isinstance(value, workspace.Workspace):
        return value
    return workspace.Workspace(os.getcwd() if value is None else value)


def _schema(value):
    """Validate the ``--schema`` argument and return it."""

    text = str(value or "").strip()
    if not text:
        raise errors.UsageError("DISCOVERY_SCHEMA_REQUIRED", "discover needs --schema")
    if not SCHEMA_RE.match(text):
        raise _fail("DISCOVERY_SCHEMA_INVALID", f"schema {text!r} is not a valid name")
    return text


def _identity(source):
    """Return the diagnostic label of ``source`` without opening anything."""

    getter = getattr(source, "identity", None)
    if getter is None:
        return source.__class__.__name__
    return str(getter())


def source_from_conn(conn_path, conn_name=None, schema=None, logger=None, environ=None):
    """Return the live source of one ``conn.yaml`` (task B-L1b).

    The file mode, the strict configuration, the credential-free DSN guard and
    the ``password_env`` resolution all happen here, in that order, before the
    driver is imported or a connection is attempted.
    """

    return _live_source(
        conn_path,
        conn_name=conn_name,
        schema=schema,
        logger=logger,
        environ=environ,
    )


def run_discover(args, source=None, workspace_root=None, log_path=None):
    """Run ``discover``: read the source, then write ``metadata/<schema>.json``.

    ``source`` is the offline seam: a test injects a :class:`FixtureSource`, and
    ``None`` means the live path of task B-L1b. The ``--conn`` argument is
    containment-checked through :meth:`acpgen.workspace.Workspace.resolve_conn`
    **before** any file is opened, in both modes.
    """

    base = _workspace(workspace_root)
    schema = _schema(getattr(args, "schema", None))
    conn_name = getattr(args, "conn", None)
    conn_path = base.resolve_conn(conn_name)
    logger = log.get_logger(bool(getattr(args, "verbose", False)), path=log_path)
    if source is None:
        if not conn_path.is_file():
            raise _fail(
                "DISCOVERY_CONN_MISSING",
                f"{Path(str(conn_name)).name} is missing.",
            )
        source = source_from_conn(
            conn_path, conn_name=conn_name, schema=schema, logger=logger
        )
    logger.debug("discover source: %s", _identity(source))
    logger.debug("discover schema: %s", schema)
    if getattr(args, "profile", False):
        logger.debug("--profile is not implemented in this build")
    found = _discover_with_diagnostics(source, schema, logger)
    base.ensure_dir(METADATA_DIR)
    relative = f"{METADATA_DIR}/{schema}.json"
    found.save(base.resolve(relative))
    views = sum(1 for item in found.objects if item.kind == KIND_VIEW)
    tables = sum(1 for item in found.objects if item.kind == KIND_TABLE)
    columns = sum(len(item.columns) for item in found.objects)
    presentation.emit_summary(
        f"schema {schema}: {views} view, {tables} table, {columns} columns -> {relative}"
    )
    return errors.EXIT_OK


# ---------------------------------------------------------------------------
# Live section (task B-L1b). The query set of spec Part B section 6, the
# ``oracledb`` driver behind an injectable source, the credential-free DSN
# guard and the VERBOSE-DIAG contract (sections 5.1, 14, 14.1). The driver is
# imported lazily, so ``acpgen.discovery`` imports on an install without the
# ``db`` extra and no connection is ever created at import time.
# ---------------------------------------------------------------------------

DRIVER_MISSING_CODE = "DISCOVERY_DRIVER_MISSING"
DRIVER_BROKEN_CODE = "DISCOVERY_DRIVER_BROKEN"
DRIVER_MISSING_MESSAGE = (
    "oracledb is not installed; install acpgen[db] to run live discovery"
)
DRIVER_BROKEN_MESSAGE = (
    "oracledb cannot be loaded; install acpgen[db] to run live discovery"
)

DSN_CODE = "CREDENTIAL_IN_DSN"
CONNECT_CODE = "DISCOVERY_CONNECT_FAILED"
QUERY_CODE = "DISCOVERY_QUERY_FAILED"
READ_ONLY_CODE = "DISCOVERY_NOT_READ_ONLY"
UNCONFIGURED_CODE = "DISCOVERY_SOURCE_UNCONFIGURED"
SCHEMA_CODE = "DISCOVERY_SCHEMA_REQUIRED"
FILE_MODE_CODE = "CONFIG_FILE_MODE_REFUSED"

MAX_LINEAGE_DEPTH = 8
ORA_CODE_RE = re.compile(r"ORA-\d{5}")
READ_ONLY_KEYWORDS = re.compile(
    r"\b(INSERT|UPDATE|DELETE|MERGE|CREATE|ALTER|DROP|TRUNCATE)\b",
    re.IGNORECASE,
)
LENGTH_TYPES = ("CHAR", "VARCHAR2", "NCHAR", "NVARCHAR2", "RAW")
NUMBER_TYPES = ("NUMBER", "DECIMAL", "NUMERIC", "FLOAT")
DSN_CREDENTIAL_MARKERS = (
    ("password=", "a PASSWORD= clause"),
    ("pwd=", "a PWD= clause"),
)

QUERY_OBJECTS = (
    "SELECT v.VIEW_NAME AS OBJECT_NAME, 'VIEW' AS OBJECT_KIND,"
    "       c.COMMENTS AS COMMENTS"
    "  FROM ALL_VIEWS v"
    "  LEFT JOIN ALL_TAB_COMMENTS c"
    "    ON c.OWNER = v.OWNER AND c.TABLE_NAME = v.VIEW_NAME"
    " WHERE v.OWNER = :owner"
    " UNION ALL"
    " SELECT t.TABLE_NAME AS OBJECT_NAME, 'TABLE' AS OBJECT_KIND,"
    "        c.COMMENTS AS COMMENTS"
    "   FROM ALL_TABLES t"
    "   LEFT JOIN ALL_TAB_COMMENTS c"
    "     ON c.OWNER = t.OWNER AND c.TABLE_NAME = t.TABLE_NAME"
    "  WHERE t.OWNER = :owner"
    "  ORDER BY 2, 1"
)

QUERY_ROW_COUNTS = (
    "SELECT TABLE_NAME, NUM_ROWS"
    "  FROM ALL_TABLES"
    " WHERE OWNER = :owner"
    " ORDER BY TABLE_NAME"
)

QUERY_COLUMNS = (
    "SELECT c.COLUMN_NAME, c.DATA_TYPE, c.DATA_LENGTH, c.CHAR_LENGTH,"
    "       c.CHAR_USED, c.DATA_PRECISION, c.DATA_SCALE, c.NULLABLE,"
    "       c.COLUMN_ID, m.COMMENTS"
    "  FROM ALL_TAB_COLUMNS c"
    "  LEFT JOIN ALL_COL_COMMENTS m"
    "    ON m.OWNER = c.OWNER AND m.TABLE_NAME = c.TABLE_NAME"
    "   AND m.COLUMN_NAME = c.COLUMN_NAME"
    " WHERE c.OWNER = :owner AND c.TABLE_NAME = :name"
    " ORDER BY c.COLUMN_ID"
)

QUERY_CONSTRAINTS = (
    "SELECT k.CONSTRAINT_NAME, k.CONSTRAINT_TYPE, c.COLUMN_NAME,"
    "       k.R_OWNER, k.R_TABLE_NAME, r.COLUMN_NAME AS R_COLUMN_NAME"
    "  FROM ALL_CONSTRAINTS k"
    "  JOIN ALL_CONS_COLUMNS c"
    "    ON c.OWNER = k.OWNER AND c.CONSTRAINT_NAME = k.CONSTRAINT_NAME"
    "  LEFT JOIN ALL_CONS_COLUMNS r"
    "    ON r.OWNER = k.R_OWNER AND r.CONSTRAINT_NAME = k.R_CONSTRAINT_NAME"
    "   AND r.POSITION = c.POSITION"
    " WHERE k.OWNER = :owner AND k.TABLE_NAME = :name"
    "   AND k.CONSTRAINT_TYPE IN ('P', 'U', 'R')"
    " ORDER BY k.CONSTRAINT_NAME, c.POSITION"
)

QUERY_UNIQUE_INDEXES = (
    "SELECT i.INDEX_NAME, i.UNIQUENESS, c.COLUMN_NAME, c.COLUMN_POSITION"
    "  FROM ALL_INDEXES i"
    "  JOIN ALL_IND_COLUMNS c"
    "    ON c.INDEX_OWNER = i.OWNER AND c.INDEX_NAME = i.INDEX_NAME"
    " WHERE i.TABLE_OWNER = :owner AND i.TABLE_NAME = :name"
    "   AND i.UNIQUENESS = 'UNIQUE'"
    "   AND c.COLUMN_NAME IS NOT NULL"
    " ORDER BY i.INDEX_NAME, c.COLUMN_POSITION"
)

QUERY_DEPENDENCIES = (
    "SELECT REFERENCED_OWNER, REFERENCED_NAME, REFERENCED_TYPE"
    "  FROM ALL_DEPENDENCIES"
    " WHERE OWNER = :owner AND NAME = :name"
    " ORDER BY REFERENCED_TYPE, REFERENCED_NAME"
)

QUERY_SET = (
    ("objects", QUERY_OBJECTS),
    ("row_counts", QUERY_ROW_COUNTS),
    ("columns", QUERY_COLUMNS),
    ("constraints", QUERY_CONSTRAINTS),
    ("unique_indexes", QUERY_UNIQUE_INDEXES),
    ("lineage", QUERY_DEPENDENCIES),
)

DICTIONARY_VIEWS = (
    "ALL_VIEWS",
    "ALL_TABLES",
    "ALL_TAB_COMMENTS",
    "ALL_TAB_COLUMNS",
    "ALL_COL_COMMENTS",
    "ALL_DEPENDENCIES",
    "ALL_CONSTRAINTS",
    "ALL_CONS_COLUMNS",
    "ALL_INDEXES",
    "ALL_IND_COLUMNS",
)


def driver():
    """Import ``oracledb`` lazily and return it (the ``db`` extra).

    An install without the extra reports one coded line naming the extra, never
    an ``ImportError`` text and never a traceback.
    """

    try:
        import oracledb
    except ModuleNotFoundError:
        raise errors.AcpgenError(DRIVER_MISSING_CODE, DRIVER_MISSING_MESSAGE) from None
    except ImportError:
        raise errors.AcpgenError(DRIVER_BROKEN_CODE, DRIVER_BROKEN_MESSAGE) from None
    return oracledb


def guard_dsn(dsn):
    """Refuse a DSN that carries embedded credentials; never echo the secret.

    Section 14.1 bound 3: the refusal happens before any connection attempt and
    before the ``--verbose`` stream could print the DSN, so a credential-bearing
    DSN is never echoed in full. The message names the offending part only.
    """

    text = str(dsn or "")
    lowered = text.lower()
    for marker, label in DSN_CREDENTIAL_MARKERS:
        if marker in lowered:
            raise errors.ConfigError(
                DSN_CODE, f"source.dsn carries {label}; remove it"
            )
    position = text.find("@")
    while position >= 0:
        if "/" in text[:position]:
            raise errors.ConfigError(
                DSN_CODE,
                "source.dsn carries a user/password before '@'; remove it",
            )
        position = text.find("@", position + 1)
    return text


def oracle_code(text):
    """Return the ``ORA-nnnnn`` code of a driver message, or a neutral phrase."""

    match = ORA_CODE_RE.search(str(text))
    return match.group(0) if match else "an Oracle error"


def display_type(row):
    """Return the data type of one ``ALL_TAB_COLUMNS`` row as a display string.

    ``ALL_TAB_COLUMNS`` gives the bare type plus its length or precision, so the
    snapshot records ``VARCHAR2(10)``, ``NUMBER(19)``, ``NUMBER(9,2)``,
    ``TIMESTAMP(6)`` and ``DATE`` exactly as a ``DESCRIBE`` prints them.
    """

    base = str(row.get("DATA_TYPE") or "").strip().upper()
    if not base:
        return "UNKNOWN"
    if "(" in base:
        return base
    if base in LENGTH_TYPES:
        char_used = str(row.get("CHAR_USED") or "B").upper()
        length = (
            row.get("CHAR_LENGTH")
            if char_used == "C"
            else row.get("DATA_LENGTH")
        )
        if length is None:
            length = row.get("DATA_LENGTH")
        return base if length is None else f"{base}({int(length)})"
    if base in NUMBER_TYPES:
        precision = row.get("DATA_PRECISION")
        scale = row.get("DATA_SCALE")
        if precision is None:
            return base
        if scale in (None, 0):
            return f"{base}({int(precision)})"
        return f"{base}({int(precision)},{int(scale)})"
    return base


class OracleSource:
    """The ``oracledb``-backed source of section 6 behind an injectable factory.

    The same eight-method protocol as :class:`FixtureSource`, so
    :func:`discover_snapshot` runs unchanged on a live schema. Rules:

    - **no connection at import time and none at construction time**: the
      connection is opened on first use, through ``factory`` when one is
      injected and through ``oracledb.connect(user=..., password=...,
      dsn=...)`` otherwise, and it is opened **once** for the whole snapshot;
    - **read-only**: every statement comes from :data:`QUERY_SET`, and
      :meth:`_rows` refuses a statement carrying a DDL/DML keyword before it is
      sent (section 14);
    - **deterministic**: rows are ordered in SQL and re-sorted where the
      snapshot order requires it, so two runs of one schema serialise to the
      same bytes;
    - **VERBOSE-DIAG** (section 14.1): the dsn, the user, the ``password_env``
      name, the configured ``active_tables`` keys, the visible objects and the
      raw ``oracledb.Error`` text go to ``logger.debug`` only, which is the
      ``--verbose`` console stream; ``acpgen.log`` is INFO only, and the
      password value is never a message argument.
    """

    def __init__(
        self,
        settings=None,
        schema=None,
        password=None,
        logger=None,
        factory=None,
    ):
        self.settings = settings
        self.schema = None if schema is None else str(schema).strip()
        self._password = password
        self._logger = logger
        self._factory = factory
        self._connection = None
        self._cache = {}

    def identity(self):
        return "oracle " + self._owner() if self.schema else "oracle"

    def _debug(self, message, *args):
        if self._logger is not None:
            self._logger.debug(message, *args)

    def _owner(self):
        owner = str(self.schema or "").strip().upper()
        if not owner:
            raise errors.ConfigError(
                SCHEMA_CODE, "the live source needs a schema name"
            )
        return owner

    def _qualified(self, object_name):
        """Return the ``(owner, table)`` pair of one object or ``OWNER.TABLE``."""

        text = str(object_name or "").strip()
        if "." in text:
            owner, _, table = text.partition(".")
            owner = owner.strip().strip('"').upper()
            return (owner or self._owner()), table.strip().strip('"')
        return self._owner(), text.strip('"')

    def _cached(self, key, builder):
        if key not in self._cache:
            self._cache[key] = builder()
        return self._cache[key]

    def connect(self):
        """Open the one connection of this source and return it."""

        if self._connection is not None:
            return self._connection
        core = self._require_driver()
        if self.settings is None:
            raise errors.ConfigError(
                UNCONFIGURED_CODE,
                "the live source needs a connection configuration",
            )
        source = self.settings.source
        self._debug("discover connection dsn: %s", source.dsn)
        self._debug("discover connection user: %s", source.user)
        self._debug("discover connection password_env: %s", source.password_env)
        keys = sorted(self.active_tables())
        self._debug(
            "discover active_tables keys: %s", ", ".join(keys) if keys else "none"
        )
        try:
            if self._factory is not None:
                self._connection = self._factory(
                    user=source.user, password=self._password, dsn=source.dsn
                )
            else:
                self._connection = core.connect(
                    user=source.user, password=self._password, dsn=source.dsn
                )
        except core.Error as exc:
            raise self._failure(
                CONNECT_CODE, "the connection to the source failed", exc
            ) from None
        return self._connection

    def _require_driver(self):
        """Resolve the driver first: a missing extra is the first coded error."""

        return driver()

    def close(self):
        """Close the connection if one was opened; never raise."""

        connection, self._connection = self._connection, None
        if connection is None:
            return
        closer = getattr(connection, "close", None)
        if closer is None:
            return
        try:
            closer()
        except Exception:
            pass

    def _failure(self, code, what, exc):
        """Log the raw driver text at DEBUG and return the coded error to raise."""

        text = " ".join(str(exc).split())
        self._debug("discover oracledb error: %s", text)
        return errors.AcpgenError(code, f"{what} ({oracle_code(text)})")

    def _rows(self, statement, parameters):
        """Execute one read-only statement and return its rows as mappings."""

        if READ_ONLY_KEYWORDS.search(str(statement)):
            raise errors.AcpgenError(
                READ_ONLY_CODE, "discovery must not change the source"
            )
        core = driver()
        connection = self.connect()
        try:
            cursor = connection.cursor()
        except core.Error as exc:
            raise self._failure(
                QUERY_CODE, "the source cursor could not be opened", exc
            ) from None
        try:
            cursor.execute(statement, dict(parameters))
            names = [str(column[0]).upper() for column in (cursor.description or ())]
            fetched = cursor.fetchall() or ()
            return [dict(zip(names, tuple(row))) for row in fetched]
        except core.Error as exc:
            raise self._failure(QUERY_CODE, "the source query failed", exc) from None
        finally:
            closer = getattr(cursor, "close", None)
            if closer is not None:
                try:
                    closer()
                except core.Error:
                    pass

    def objects(self):
        self._require_driver()

        def build():
            rows = self._rows(QUERY_OBJECTS, {"owner": self._owner()})
            found = [
                {
                    "name": str(row.get("OBJECT_NAME") or "").strip(),
                    "kind": str(row.get("OBJECT_KIND") or "").strip().upper(),
                    "comment": row.get("COMMENTS"),
                }
                for row in rows
                if str(row.get("OBJECT_NAME") or "").strip()
            ]
            for row in found:
                self._debug(
                    "discover schema object: %s (%s)", row["name"], row["kind"]
                )
            return found

        return [dict(row) for row in self._cached("objects", build)]

    def columns(self, object_name):
        self._require_driver()
        owner, table = self._qualified(object_name)

        def build():
            rows = self._rows(QUERY_COLUMNS, {"owner": owner, "name": table})
            return [
                Column(
                    name=str(row.get("COLUMN_NAME") or "").strip(),
                    data_type=display_type(row),
                    nullable=str(row.get("NULLABLE") or "Y").strip().upper() == "Y",
                    position=int(row.get("COLUMN_ID") or 0),
                    comment=row.get("COMMENTS"),
                )
                for row in rows
                if str(row.get("COLUMN_NAME") or "").strip()
            ]

        return list(self._cached(("columns", owner, table), build))

    def constraints(self, object_name):
        self._require_driver()
        owner, table = self._qualified(object_name)

        def build():
            rows = self._rows(QUERY_CONSTRAINTS, {"owner": owner, "name": table})
            grouped = {}
            for row in rows:
                name = str(row.get("CONSTRAINT_NAME") or "").strip()
                if not name:
                    continue
                entry = grouped.setdefault(
                    name,
                    {
                        "name": name,
                        "kind": CONSTRAINT_TYPES.get(
                            str(row.get("CONSTRAINT_TYPE") or "").strip().upper(),
                            str(row.get("CONSTRAINT_TYPE") or ""),
                        ),
                        "columns": [],
                        "ref_schema": row.get("R_OWNER"),
                        "ref_table": row.get("R_TABLE_NAME"),
                        "ref_columns": [],
                    },
                )
                column = str(row.get("COLUMN_NAME") or "").strip()
                if column:
                    entry["columns"].append(column)
                referenced = str(row.get("R_COLUMN_NAME") or "").strip()
                if referenced:
                    entry["ref_columns"].append(referenced)
            return [
                Constraint(**entry)
                for entry in sorted(grouped.values(), key=lambda item: item["name"])
            ]

        return list(self._cached(("constraints", owner, table), build))

    def unique_indexes(self, object_name):
        self._require_driver()
        owner, table = self._qualified(object_name)

        def build():
            rows = self._rows(QUERY_UNIQUE_INDEXES, {"owner": owner, "name": table})
            grouped = {}
            for row in rows:
                if str(row.get("UNIQUENESS") or "").strip().upper() != "UNIQUE":
                    continue
                name = str(row.get("INDEX_NAME") or "").strip()
                if not name:
                    continue
                entry = grouped.setdefault(name, {"name": name, "columns": []})
                column = str(row.get("COLUMN_NAME") or "").strip()
                if column:
                    entry["columns"].append(column)
            return [
                UniqueIndex(**entry)
                for entry in sorted(grouped.values(), key=lambda item: item["name"])
            ]

        return list(self._cached(("unique_indexes", owner, table), build))

    def lineage(self, object_name):
        """Return the base tables of a view, walking nested views recursively.

        The walk is bounded by :data:`MAX_LINEAGE_DEPTH` and protected against a
        cycle: a view already visited is never expanded again, so a schema whose
        dependencies loop terminates instead of hanging.
        """

        self._require_driver()

        def build():
            owner, table = self._qualified(object_name)
            pending = [table]
            visited = {table.upper()}
            found = []
            depth = 0
            while pending and depth < MAX_LINEAGE_DEPTH:
                current = pending.pop(0)
                rows = self._rows(
                    QUERY_DEPENDENCIES, {"owner": owner, "name": current}
                )
                for row in rows:
                    name = str(row.get("REFERENCED_NAME") or "").strip()
                    kind = str(row.get("REFERENCED_TYPE") or "").strip().upper()
                    if not name:
                        continue
                    if kind == KIND_TABLE:
                        if name not in found:
                            found.append(name)
                    elif kind == KIND_VIEW:
                        key = name.upper()
                        if key in visited:
                            self._debug(
                                "discover lineage cycle: %s -> %s", current, name
                            )
                            continue
                        visited.add(key)
                        pending.append(name)
                depth += 1
            if pending:
                self._debug(
                    "discover lineage: %d view(s) left beyond depth %d",
                    len(pending),
                    MAX_LINEAGE_DEPTH,
                )
            return sorted(found)

        return {"base_tables": list(self._cached(("lineage", object_name), build))}

    def row_counts(self):
        self._require_driver()

        def build():
            rows = self._rows(QUERY_ROW_COUNTS, {"owner": self._owner()})
            counts = {}
            for row in rows:
                name = str(row.get("TABLE_NAME") or "").strip()
                if not name:
                    continue
                value = row.get("NUM_ROWS")
                counts[name] = None if value is None else int(value)
            return counts

        return dict(self._cached("row_counts", build))

    def active_tables(self):
        if self.settings is None:
            return {}
        return dict(self.settings.source.active_tables or {})


# Task B-L1a introduced the class under this name; the alias keeps the earlier
# test that pins "the live path fails with one coded line" working unchanged.
LiveSource = OracleSource


def _close_source(source):
    """Close a source that supports it; a failure to close is never fatal."""

    closer = getattr(source, "close", None)
    if closer is None:
        return
    try:
        closer()
    except Exception:
        pass


def _log_visible_views(source, logger):
    """VERBOSE-DIAG: name the visible views when an ``active_tables`` key fails."""

    if logger is None:
        return
    try:
        rows = list(source.objects() or [])
    except errors.AcpgenError:
        return
    views = sorted(
        str(row.get("name"))
        for row in rows
        if str(row.get("kind", "")).upper() == KIND_VIEW
    )
    if not views:
        logger.debug("discover visible views: none")
        return
    for name in views:
        logger.debug("discover visible view: %s", name)


def _discover_with_diagnostics(source, schema, logger):
    """Run :func:`discover_snapshot` with the extra diagnostic, then close."""

    try:
        return discover_snapshot(source, schema, logger=logger)
    except errors.AcpgenError as exc:
        if exc.code == "DISCOVERY_ACTIVE_TABLE_UNAVAILABLE":
            _log_visible_views(source, logger)
        raise
    finally:
        _close_source(source)


def _live_source(
    conn_path, conn_name=None, schema=None, logger=None, environ=None, factory=None
):
    """Build the live source of one ``conn.yaml``, failing closed on the way.

    The order is the contract: the caller has already containment-checked the
    path, and this function then checks the file mode, reads the file, validates
    it, refuses a credential-bearing DSN **before connecting**, resolves
    ``password_env`` (non-zero exit, no prompt, no echo) and registers every
    value for redaction before the first diagnostic can be emitted.
    """

    label = Path(str(conn_name if conn_name is not None else conn_path)).name
    verdict = conn_config.file_mode_ok(conn_path)
    if verdict is conn_config.FileMode.REFUSED_WORLD_READABLE:
        raise errors.ConfigError(
            FILE_MODE_CODE,
            f"{label} is group or world readable; restrict it to 0600",
        )
    if logger is not None and verdict is conn_config.FileMode.UNSUPPORTED_PLATFORM:
        logger.debug("credentials file mode is not checked on this platform")
    settings = conn_config.ConnConfig.from_mapping(yaml_io.load(conn_path))
    guard_dsn(settings.source.dsn)
    names = conn_config.require_password_env(settings, environ=environ)
    values = os.environ if environ is None else environ
    for _, name in names:
        log.register_password_env(name)
    for name in sorted({name for _, name in names}):
        value = values.get(name)
        if value:
            log.register_secret(value)
    password = ""
    value = values.get(settings.source.password_env)
    if value:
        password = str(value)
    return OracleSource(
        settings=settings,
        schema=schema,
        password=password,
        logger=logger,
        factory=factory,
    )
