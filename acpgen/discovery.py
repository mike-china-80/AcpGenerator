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


def source_from_conn(conn_path):
    """Return the live source of one ``conn.yaml`` (its query set is task B-L1b)."""

    return LiveSource(conn_config.ConnConfig.from_mapping(yaml_io.load(conn_path)))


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
        source = source_from_conn(conn_path)
    logger.debug("discover source: %s", _identity(source))
    logger.debug("discover schema: %s", schema)
    if getattr(args, "profile", False):
        logger.debug("--profile is not implemented in this build")
    found = discover_snapshot(source, schema, logger=logger)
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
# Live section. Task B-L1b appends the query set below this line; the driver is
# imported lazily so ``acpgen.discovery`` imports on an install without it.
# ---------------------------------------------------------------------------


def driver():
    """Import ``oracledb`` lazily and return it (the ``db`` extra)."""

    try:
        import oracledb
    except ModuleNotFoundError:
        raise _fail(
            "DISCOVERY_DRIVER_MISSING",
            "the db extra is not installed; run pip install -e '.[db]'",
        ) from None
    return oracledb


class LiveSource:
    """The ``oracledb``-backed source of section 6 (query set: task B-L1b)."""

    def __init__(self, conn_config=None):
        self.conn_config = conn_config

    def identity(self):
        return "oracle"

    def connect(self):
        """Resolve the driver, then refuse: the query set lands with task B-L1b."""

        driver()
        raise errors.AcpgenError(
            "DISCOVERY_LIVE_UNAVAILABLE",
            "live discovery is not implemented in this build",
        )

    def objects(self):
        return self.connect()

    def columns(self, object_name):
        return self.connect()

    def constraints(self, object_name):
        return self.connect()

    def unique_indexes(self, object_name):
        return self.connect()

    def lineage(self, object_name):
        return self.connect()

    def row_counts(self):
        return self.connect()

    def active_tables(self):
        return self.connect()
