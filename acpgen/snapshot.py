"""The metadata snapshot of spec/acpgen.spec Part B sections 6 and 6.1.

One versionable JSON document, ``metadata/<schema>.json``, holding everything
``discover`` learns about a source schema. Every later command works offline
from this file, so its format is a contract:

- ``snapshot_version``, ``schema``, ``objects[]``;
- per object ``name, kind, comment, row_count, columns[], constraints[],
  unique_indexes[], lineage{active_table, base_tables[], resolution}``;
- **ordering is part of the format**: objects sorted by ``(kind, name)``,
  columns by ``position``, constraints and unique indexes by ``name``. The
  dataclasses sort themselves in ``__post_init__``, so a snapshot built in any
  order serialises to the same bytes.

Determinism: :meth:`Snapshot.to_json_bytes` sorts mapping keys, indents by two,
stays ASCII and ends with one newline, so two writes of the same snapshot are
byte-identical and the whole file is diffable in review.

A snapshot is a workspace input file, so a malformed one raises
:class:`acpgen.errors.ConfigError` (exit code 1) with a ``SNAPSHOT_*`` code -
the same family ``acpgen.config`` uses for a malformed ``conn.yaml``.

This module also owns :func:`atomic_write_bytes`, the package's one atomic
writer (temp file in the target directory, then ``os.replace``); ``acpgen.yaml_io``
reuses it instead of writing a second copy.
"""

import json
import os
import tempfile
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path

from . import errors

SNAPSHOT_VERSION = 1
OBJECT_TABLE = "TABLE"
OBJECT_VIEW = "VIEW"
OBJECT_KINDS = (OBJECT_TABLE, OBJECT_VIEW)

CONSTRAINT_PK = "PK"
CONSTRAINT_UK = "UK"
CONSTRAINT_FK = "FK"
CONSTRAINT_KINDS = (CONSTRAINT_PK, CONSTRAINT_UK, CONSTRAINT_FK)

RESOLUTION_TABLE = "table"
RESOLUTION_LINEAGE = "lineage"
RESOLUTION_CONFIGURED = "configured"
RESOLUTION_UNRESOLVED = "unresolved"
LINEAGE_RESOLUTIONS = (
    RESOLUTION_TABLE,
    RESOLUTION_LINEAGE,
    RESOLUTION_CONFIGURED,
    RESOLUTION_UNRESOLVED,
)

JSON_INDENT = 2
TEMPORARY_SUFFIX = ".tmp"


def _fail(code, message):
    """Return the coded config error of one snapshot violation."""

    return errors.ConfigError(code, message)


def _as_mapping(value, what):
    if not isinstance(value, Mapping):
        raise _fail("SNAPSHOT_MALFORMED", f"{what} must be a JSON object")
    return value


def _as_text(value, what, allow_empty=False):
    if not isinstance(value, str):
        raise _fail("SNAPSHOT_MALFORMED", f"{what} must be a string")
    text = value
    if not allow_empty and not text.strip():
        raise _fail("SNAPSHOT_MALFORMED", f"{what} must not be empty")
    return text


def _as_optional_text(value, what):
    if value is None:
        return None
    return _as_text(value, what, allow_empty=True)


def _as_bool(value, what):
    if isinstance(value, bool):
        return value
    raise _fail("SNAPSHOT_MALFORMED", f"{what} must be true or false")


def _as_int(value, what):
    if isinstance(value, bool) or not isinstance(value, int):
        raise _fail("SNAPSHOT_MALFORMED", f"{what} must be an integer")
    return value


def _as_optional_int(value, what):
    if value is None:
        return None
    return _as_int(value, what)


def _as_list(value, what):
    if value is None:
        return ()
    if isinstance(value, (str, bytes)) or not isinstance(value, (list, tuple)):
        raise _fail("SNAPSHOT_MALFORMED", f"{what} must be a list")
    return tuple(value)


def _as_text_tuple(value, what):
    return tuple(_as_text(item, what) for item in _as_list(value, what))


@dataclass(frozen=True)
class Column:
    """One column of one object, as ``ALL_TAB_COLUMNS``/``ALL_COL_COMMENTS`` give it."""

    name: str
    data_type: str
    nullable: bool = True
    position: int = 0
    comment: str = None

    def __post_init__(self):
        if not str(self.name or "").strip():
            raise _fail("SNAPSHOT_COLUMN_NAME", "a column needs a name")
        if not str(self.data_type or "").strip():
            raise _fail(
                "SNAPSHOT_COLUMN_TYPE", f"column {self.name} has no data type"
            )
        object.__setattr__(self, "nullable", bool(self.nullable))
        object.__setattr__(self, "position", int(self.position))

    def to_dict(self):
        return {
            "name": self.name,
            "data_type": self.data_type,
            "nullable": self.nullable,
            "position": self.position,
            "comment": self.comment,
        }

    @classmethod
    def from_dict(cls, value):
        mapping = _as_mapping(value, "a column")
        return cls(
            name=_as_text(mapping.get("name"), "a column name"),
            data_type=_as_text(mapping.get("data_type"), "a column data type"),
            nullable=_as_bool(mapping.get("nullable", True), "column nullable"),
            position=_as_int(mapping.get("position", 0), "column position"),
            comment=_as_optional_text(mapping.get("comment"), "a column comment"),
        )


@dataclass(frozen=True)
class Constraint:
    """A PK, UK or FK of a base table, transposed onto a view when it applies."""

    name: str
    kind: str
    columns: tuple = field(default_factory=tuple)
    ref_schema: str = None
    ref_table: str = None
    ref_columns: tuple = field(default_factory=tuple)

    def __post_init__(self):
        if not str(self.name or "").strip():
            raise _fail("SNAPSHOT_CONSTRAINT_NAME", "a constraint needs a name")
        kind = str(self.kind or "").strip().upper()
        if kind not in CONSTRAINT_KINDS:
            raise _fail(
                "SNAPSHOT_CONSTRAINT_KIND",
                f"constraint {self.name} has an unknown kind: {self.kind}",
            )
        object.__setattr__(self, "kind", kind)
        object.__setattr__(self, "columns", _as_text_tuple(self.columns, "constraint columns"))
        object.__setattr__(
            self, "ref_columns", _as_text_tuple(self.ref_columns, "referenced columns")
        )

    def to_dict(self):
        return {
            "name": self.name,
            "kind": self.kind,
            "columns": list(self.columns),
            "ref_schema": self.ref_schema,
            "ref_table": self.ref_table,
            "ref_columns": list(self.ref_columns),
        }

    @classmethod
    def from_dict(cls, value):
        mapping = _as_mapping(value, "a constraint")
        return cls(
            name=_as_text(mapping.get("name"), "a constraint name"),
            kind=_as_text(mapping.get("kind"), "a constraint kind"),
            columns=_as_text_tuple(mapping.get("columns"), "constraint columns"),
            ref_schema=_as_optional_text(mapping.get("ref_schema"), "ref_schema"),
            ref_table=_as_optional_text(mapping.get("ref_table"), "ref_table"),
            ref_columns=_as_text_tuple(mapping.get("ref_columns"), "ref_columns"),
        )


@dataclass(frozen=True)
class UniqueIndex:
    """A unique index of a base table, transposed onto a view when it applies."""

    name: str
    columns: tuple = field(default_factory=tuple)

    def __post_init__(self):
        if not str(self.name or "").strip():
            raise _fail("SNAPSHOT_INDEX_NAME", "a unique index needs a name")
        object.__setattr__(self, "columns", _as_text_tuple(self.columns, "index columns"))

    def to_dict(self):
        return {"name": self.name, "columns": list(self.columns)}

    @classmethod
    def from_dict(cls, value):
        mapping = _as_mapping(value, "a unique index")
        return cls(
            name=_as_text(mapping.get("name"), "a unique index name"),
            columns=_as_text_tuple(mapping.get("columns"), "index columns"),
        )


@dataclass(frozen=True)
class Lineage:
    """The active source of an object plus the base tables the walk could see."""

    active_table: str = None
    base_tables: tuple = field(default_factory=tuple)
    resolution: str = RESOLUTION_UNRESOLVED

    def __post_init__(self):
        resolution = str(self.resolution or "").strip()
        if resolution not in LINEAGE_RESOLUTIONS:
            raise _fail(
                "SNAPSHOT_LINEAGE_RESOLUTION",
                f"unknown lineage resolution: {self.resolution}",
            )
        object.__setattr__(self, "resolution", resolution)
        object.__setattr__(
            self, "base_tables", _as_text_tuple(self.base_tables, "base tables")
        )
        active = self.active_table
        if active is not None and not str(active).strip():
            object.__setattr__(self, "active_table", None)

    def to_dict(self):
        return {
            "active_table": self.active_table,
            "base_tables": list(self.base_tables),
            "resolution": self.resolution,
        }

    @classmethod
    def from_dict(cls, value):
        mapping = _as_mapping(value, "lineage")
        return cls(
            active_table=_as_optional_text(mapping.get("active_table"), "active_table"),
            base_tables=_as_text_tuple(mapping.get("base_tables"), "base_tables"),
            resolution=_as_text(mapping.get("resolution", RESOLUTION_UNRESOLVED), "resolution"),
        )


@dataclass(frozen=True)
class SnapshotObject:
    """One view or table of the source schema, with its transposed constraints."""

    name: str
    kind: str
    comment: str = None
    row_count: int = None
    columns: tuple = field(default_factory=tuple)
    constraints: tuple = field(default_factory=tuple)
    unique_indexes: tuple = field(default_factory=tuple)
    lineage: Lineage = field(default_factory=Lineage)

    def __post_init__(self):
        if not str(self.name or "").strip():
            raise _fail("SNAPSHOT_OBJECT_NAME_MISSING", "an object needs a name")
        kind = str(self.kind or "").strip().upper()
        if kind not in OBJECT_KINDS:
            raise _fail(
                "SNAPSHOT_OBJECT_KIND",
                f"object {self.name} has an unknown kind: {self.kind}",
            )
        object.__setattr__(self, "kind", kind)
        object.__setattr__(
            self, "columns", tuple(sorted(self.columns, key=lambda item: item.position))
        )
        object.__setattr__(
            self,
            "constraints",
            tuple(sorted(self.constraints, key=lambda item: item.name)),
        )
        object.__setattr__(
            self,
            "unique_indexes",
            tuple(sorted(self.unique_indexes, key=lambda item: item.name)),
        )
        if not isinstance(self.lineage, Lineage):
            object.__setattr__(self, "lineage", Lineage.from_dict(self.lineage))

    def column_names(self):
        """The column names in ``position`` order."""

        return tuple(column.name for column in self.columns)

    def to_dict(self):
        return {
            "name": self.name,
            "kind": self.kind,
            "comment": self.comment,
            "row_count": self.row_count,
            "columns": [column.to_dict() for column in self.columns],
            "constraints": [item.to_dict() for item in self.constraints],
            "unique_indexes": [item.to_dict() for item in self.unique_indexes],
            "lineage": self.lineage.to_dict(),
        }

    @classmethod
    def from_dict(cls, value):
        mapping = _as_mapping(value, "an object")
        if mapping.get("name") is None:
            raise _fail("SNAPSHOT_OBJECT_NAME_MISSING", "an object has no name")
        return cls(
            name=_as_text(mapping.get("name"), "an object name", allow_empty=True),
            kind=_as_text(mapping.get("kind"), "an object kind"),
            comment=_as_optional_text(mapping.get("comment"), "an object comment"),
            row_count=_as_optional_int(mapping.get("row_count"), "row_count"),
            columns=tuple(Column.from_dict(item) for item in _as_list(mapping.get("columns"), "columns")),
            constraints=tuple(
                Constraint.from_dict(item)
                for item in _as_list(mapping.get("constraints"), "constraints")
            ),
            unique_indexes=tuple(
                UniqueIndex.from_dict(item)
                for item in _as_list(mapping.get("unique_indexes"), "unique_indexes")
            ),
            lineage=Lineage.from_dict(mapping.get("lineage") or {}),
        )


@dataclass(frozen=True)
class Snapshot:
    """The whole ``metadata/<schema>.json`` document, in its sorted order."""

    snapshot_version: int = SNAPSHOT_VERSION
    schema: str = ""
    objects: tuple = field(default_factory=tuple)

    def __post_init__(self):
        version = self.snapshot_version
        if isinstance(version, bool) or not isinstance(version, int):
            raise _fail("SNAPSHOT_MALFORMED", "snapshot_version must be an integer")
        if version != SNAPSHOT_VERSION:
            raise _fail(
                "SNAPSHOT_VERSION_UNKNOWN",
                f"snapshot_version {version} is not supported; expected {SNAPSHOT_VERSION}",
            )
        if not str(self.schema or "").strip():
            raise _fail("SNAPSHOT_SCHEMA_MISSING", "a snapshot needs a schema name")
        ordered = tuple(sorted(self.objects, key=lambda item: (item.kind, item.name)))
        seen = set()
        for item in ordered:
            key = (item.kind, item.name)
            if key in seen:
                raise _fail(
                    "SNAPSHOT_DUPLICATE_OBJECT",
                    f"duplicate object {item.kind} {item.name}",
                )
            seen.add(key)
        object.__setattr__(self, "objects", ordered)

    def find(self, name, kind=None):
        """Return the object named ``name`` (optionally of ``kind``), or ``None``."""

        wanted = None if kind is None else str(kind).strip().upper()
        for item in self.objects:
            if item.name != name:
                continue
            if wanted is not None and item.kind != wanted:
                continue
            return item
        return None

    def to_dict(self):
        return {
            "snapshot_version": self.snapshot_version,
            "schema": self.schema,
            "objects": [item.to_dict() for item in self.objects],
        }

    @classmethod
    def from_dict(cls, value):
        mapping = _as_mapping(value, "a snapshot")
        version = mapping.get("snapshot_version")
        if version is None:
            raise _fail(
                "SNAPSHOT_VERSION_UNKNOWN",
                f"snapshot_version is missing; expected {SNAPSHOT_VERSION}",
            )
        return cls(
            snapshot_version=_as_int(version, "snapshot_version"),
            schema=_as_text(mapping.get("schema"), "a snapshot schema"),
            objects=tuple(
                SnapshotObject.from_dict(item)
                for item in _as_list(mapping.get("objects"), "objects")
            ),
        )

    def to_json_bytes(self):
        """Return the deterministic JSON document of this snapshot."""

        text = json.dumps(
            self.to_dict(),
            indent=JSON_INDENT,
            sort_keys=True,
            ensure_ascii=True,
        )
        return (text + "\n").encode("ascii")

    def save(self, path):
        """Write this snapshot to ``path`` atomically and return the path."""

        target = Path(path)
        atomic_write_bytes(target, self.to_json_bytes())
        return target

    @classmethod
    def load(cls, path):
        """Read ``path`` and return the snapshot it holds, or raise a coded error."""

        target = Path(path)
        try:
            raw = target.read_bytes()
        except OSError:
            raise _fail("SNAPSHOT_UNREADABLE", f"{target.name} cannot be read") from None
        try:
            document = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, ValueError):
            raise _fail(
                "SNAPSHOT_MALFORMED", f"{target.name} is not valid JSON"
            ) from None
        return cls.from_dict(document)


def atomic_write_bytes(path, data):
    """Write ``data`` to ``path`` atomically: a temp sibling, then ``os.replace``.

    The temporary file lives in the target directory, so the replace stays on one
    filesystem and a reader sees either the previous content or the new one.
    """

    target = Path(path)
    directory = target.parent
    directory.mkdir(parents=True, exist_ok=True)
    descriptor, temporary = tempfile.mkstemp(
        prefix=target.name + ".", suffix=TEMPORARY_SUFFIX, dir=str(directory)
    )
    try:
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, target)
    except BaseException:
        try:
            os.unlink(temporary)
        except OSError:
            pass
        raise
    return target
