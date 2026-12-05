"""The structural model of ``acp_model.yaml`` (spec/acpgen.spec Part B section 8).

One dataclass per YAML node, the exact key names of section 8 in
:meth:`to_mapping` and in :meth:`from_mapping`, and a default for every field so
a hand-edited file stays loadable. The file itself is read and written only
through :mod:`acpgen.yaml_io`, so comments and ordering survive a change.

This module owns **structure**: the shape of the document, the satellite type
enum, a satellite parent that names a hub or a link of the same table, and
duplicate object names. It owns no schema-level validation - business-key
consistency across the sources of one hub, columns that do not exist in the
snapshot and unknown parents at the *model* level belong to
``acpgen/validate.py`` (task L2), and no rule here duplicates it.

:meth:`Model.get_table` is the only lookup helper: a name the model does not hold
is a coded :class:`acpgen.errors.ModelError`, never a silent ``None``.

Two writers exist for ``acp_model.yaml`` in the whole application: this module
(for a whole-document save) behind :mod:`acpgen.selection` and
:mod:`acpgen.suggest`, both through :mod:`acpgen.yaml_io`.
"""

import hashlib
from dataclasses import dataclass, field
from pathlib import Path

from . import errors, yaml_io

MODEL_VERSION = 1
MODEL_FILE = "acp_model.yaml"

SATELLITE_STANDARD = "standard"
SATELLITE_MULTI_ACTIVE = "multi_active"
SATELLITE_EFFECTIVITY = "effectivity"
SATELLITE_RECORD_TRACKING = "record_tracking"
SATELLITE_TYPES = (
    SATELLITE_STANDARD,
    SATELLITE_MULTI_ACTIVE,
    SATELLITE_EFFECTIVITY,
    SATELLITE_RECORD_TRACKING,
)

ORIGIN_SUGGESTED = "suggested"
ORIGIN_USER = "user"
ORIGINS = (ORIGIN_SUGGESTED, ORIGIN_USER)

HASH_ALGORITHMS = ("MD5", "SHA1", "SHA256")

DEFAULT_NORMALIZE = ("TRIM", "UPPER")
DEFAULT_DELETE_VALUES = ("D",)
DEFAULT_EXCLUDED_FROM_HASHDIFF = ("CDC_TS", "CDC_OP", "CDC_SCN")
DEFAULT_PREFIXES = {
    "hub": "HUB_",
    "link": "LNK_",
    "sat": "SAT_",
    "msat": "MSAT_",
    "esat": "ESAT_",
    "rtsat": "RTS_",
    "pit": "PIT_",
    "bridge": "BRG_",
}


def _fail(code, message):
    """Return the coded model error of one structural violation."""

    return errors.ModelError(code, message)


def _text(value, default, path):
    if value is None:
        return default
    if not isinstance(value, str):
        raise _fail("MODEL_FIELD_TYPE", f"{path} must be a string")
    return value


def _name(value, path):
    text = _text(value, "", path)
    if not text.strip():
        raise _fail("MODEL_OBJECT_NAME", f"{path} needs a name")
    return text


def _flag(value, default, path):
    if value is None:
        return default
    if not isinstance(value, bool):
        raise _fail("MODEL_FIELD_TYPE", f"{path} must be true or false")
    return value


def _number(value, default, path):
    if value is None:
        return default
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise _fail("MODEL_FIELD_TYPE", f"{path} must be a number")
    return float(value)


def _texts(value, path):
    if value is None:
        return []
    if isinstance(value, (str, bytes)) or not isinstance(value, (list, tuple)):
        raise _fail("MODEL_FIELD_TYPE", f"{path} must be a list of names")
    result = []
    for item in value:
        text = _text(item, "", path)
        if not text.strip():
            raise _fail("MODEL_FIELD_TYPE", f"{path} holds an empty name")
        result.append(text)
    return result


def _mapping(value, path):
    if value is None:
        return {}
    if not isinstance(value, dict):
        raise _fail("MODEL_FIELD_TYPE", f"{path} must be a mapping")
    return value


def _sequence(value, path):
    if value is None:
        return []
    if isinstance(value, (str, bytes)) or not isinstance(value, (list, tuple)):
        raise _fail("MODEL_FIELD_TYPE", f"{path} must be a list")
    return list(value)


@dataclass
class Hub:
    """One hub fed by one table: a name and its business key, in declared order."""

    name: str = ""
    business_key: list = field(default_factory=list)

    def to_mapping(self):
        return {"name": self.name, "business_key": list(self.business_key)}

    @classmethod
    def from_mapping(cls, value, path):
        mapping = _mapping(value, path)
        return cls(
            name=_name(mapping.get("name"), f"{path}.name"),
            business_key=_texts(mapping.get("business_key"), f"{path}.business_key"),
        )


@dataclass
class LinkHub:
    """One hub of a link: the hub name plus the columns that join it."""

    hub: str = ""
    columns: list = field(default_factory=list)

    def to_mapping(self):
        return {"hub": self.hub, "columns": list(self.columns)}

    @classmethod
    def from_mapping(cls, value, path):
        mapping = _mapping(value, path)
        return cls(
            hub=_name(mapping.get("hub"), f"{path}.hub"),
            columns=_texts(mapping.get("columns"), f"{path}.columns"),
        )


@dataclass
class Link:
    """One link: a name and one entry per hub it connects."""

    name: str = ""
    hubs: list = field(default_factory=list)

    def to_mapping(self):
        return {
            "name": self.name,
            "hubs": [hub.to_mapping() for hub in self.hubs],
        }

    @classmethod
    def from_mapping(cls, value, path):
        mapping = _mapping(value, path)
        owners = _sequence(mapping.get("hubs"), f"{path}.hubs")
        return cls(
            name=_name(mapping.get("name"), f"{path}.name"),
            hubs=[
                LinkHub.from_mapping(item, f"{path}.hubs[{index}]")
                for index, item in enumerate(owners)
            ],
        )

    def hub_names(self):
        return [hub.hub for hub in self.hubs]


@dataclass
class Satellite:
    """One satellite: its parent, its type, its sub-sequence and its attributes."""

    name: str = ""
    parent: str = ""
    type: str = SATELLITE_STANDARD
    subsequence: list = field(default_factory=list)
    columns: list = field(default_factory=list)

    def __post_init__(self):
        kind = str(self.type or "").strip()
        if kind not in SATELLITE_TYPES:
            raise _fail(
                "MODEL_SATELLITE_TYPE",
                f"satellite {self.name} has an unknown type: {self.type}",
            )
        self.type = kind

    def to_mapping(self):
        mapping = {"name": self.name, "parent": self.parent, "type": self.type}
        if self.subsequence:
            mapping["subsequence"] = list(self.subsequence)
        mapping["columns"] = list(self.columns)
        return mapping

    @classmethod
    def from_mapping(cls, value, path):
        mapping = _mapping(value, path)
        return cls(
            name=_name(mapping.get("name"), f"{path}.name"),
            parent=_text(mapping.get("parent"), "", f"{path}.parent"),
            type=_text(mapping.get("type"), SATELLITE_STANDARD, f"{path}.type"),
            subsequence=_texts(mapping.get("subsequence"), f"{path}.subsequence"),
            columns=_texts(mapping.get("columns"), f"{path}.columns"),
        )


@dataclass
class Table:
    """One source object of the model: its DV objects and its selection state."""

    name: str = ""
    selected: bool = False
    origin: str = ORIGIN_SUGGESTED
    confidence: float = None
    hubs: list = field(default_factory=list)
    links: list = field(default_factory=list)
    satellites: list = field(default_factory=list)

    def __post_init__(self):
        origin = str(self.origin or "").strip()
        if origin not in ORIGINS:
            raise _fail(
                "MODEL_ORIGIN",
                f"table {self.name} has an unknown origin: {self.origin}",
            )
        self.origin = origin

    def to_mapping(self):
        mapping = {"name": self.name, "selected": bool(self.selected)}
        mapping["origin"] = self.origin
        if self.confidence is not None:
            mapping["confidence"] = float(self.confidence)
        mapping["hubs"] = [hub.to_mapping() for hub in self.hubs]
        mapping["links"] = [link.to_mapping() for link in self.links]
        mapping["satellites"] = [sat.to_mapping() for sat in self.satellites]
        return mapping

    @classmethod
    def from_mapping(cls, value, path):
        mapping = _mapping(value, path)
        hubs = _sequence(mapping.get("hubs"), f"{path}.hubs")
        links = _sequence(mapping.get("links"), f"{path}.links")
        satellites = _sequence(mapping.get("satellites"), f"{path}.satellites")
        return cls(
            name=_name(mapping.get("name"), f"{path}.name"),
            selected=_flag(mapping.get("selected"), False, f"{path}.selected"),
            origin=_text(mapping.get("origin"), ORIGIN_SUGGESTED, f"{path}.origin"),
            confidence=_number(mapping.get("confidence"), None, f"{path}.confidence"),
            hubs=[
                Hub.from_mapping(item, f"{path}.hubs[{index}]")
                for index, item in enumerate(hubs)
            ],
            links=[
                Link.from_mapping(item, f"{path}.links[{index}]")
                for index, item in enumerate(links)
            ],
            satellites=[
                Satellite.from_mapping(item, f"{path}.satellites[{index}]")
                for index, item in enumerate(satellites)
            ],
        )

    def parent_names(self):
        """The names a satellite of this table may name as its parent."""

        return [hub.name for hub in self.hubs] + [link.name for link in self.links]

    def referenced_columns(self):
        """Every source column this table's entries refer to, in declared order."""

        names = []
        for hub in self.hubs:
            names.extend(hub.business_key)
        for link in self.links:
            for hub in link.hubs:
                names.extend(hub.columns)
        for satellite in self.satellites:
            names.extend(satellite.columns)
            names.extend(satellite.subsequence)
        return names


@dataclass
class Pit:
    """One point-in-time table over a hub and its satellites."""

    name: str = ""
    hub: str = ""
    satellites: list = field(default_factory=list)
    snapshot: str = "daily"

    def to_mapping(self):
        return {
            "name": self.name,
            "hub": self.hub,
            "satellites": list(self.satellites),
            "snapshot": self.snapshot,
        }

    @classmethod
    def from_mapping(cls, value, path):
        mapping = _mapping(value, path)
        return cls(
            name=_name(mapping.get("name"), f"{path}.name"),
            hub=_text(mapping.get("hub"), "", f"{path}.hub"),
            satellites=_texts(mapping.get("satellites"), f"{path}.satellites"),
            snapshot=_text(mapping.get("snapshot"), "daily", f"{path}.snapshot"),
        )


@dataclass
class Bridge:
    """One bridge over a chain of hubs and links (shaped by task L6)."""

    name: str = ""
    hubs: list = field(default_factory=list)
    links: list = field(default_factory=list)
    snapshot: str = "daily"

    def to_mapping(self):
        return {
            "name": self.name,
            "hubs": list(self.hubs),
            "links": list(self.links),
            "snapshot": self.snapshot,
        }

    @classmethod
    def from_mapping(cls, value, path):
        mapping = _mapping(value, path)
        return cls(
            name=_name(mapping.get("name"), f"{path}.name"),
            hubs=_texts(mapping.get("hubs"), f"{path}.hubs"),
            links=_texts(mapping.get("links"), f"{path}.links"),
            snapshot=_text(mapping.get("snapshot"), "daily", f"{path}.snapshot"),
        )


@dataclass
class Source:
    """The source schema and the record-source pattern of section 8."""

    schema: str = ""
    record_source_pattern: str = "CDC_VIEW.{table}"

    def to_mapping(self):
        return {
            "schema": self.schema,
            "record_source_pattern": self.record_source_pattern,
        }

    @classmethod
    def from_mapping(cls, value, path):
        mapping = _mapping(value, path)
        return cls(
            schema=_text(mapping.get("schema"), "", f"{path}.schema"),
            record_source_pattern=_text(
                mapping.get("record_source_pattern"),
                "CDC_VIEW.{table}",
                f"{path}.record_source_pattern",
            ),
        )


@dataclass
class Target:
    """The RDV and optional BV target schemas."""

    rdv_schema: str = "RDV"
    bv_schema: str = "BV"

    def to_mapping(self):
        return {"rdv_schema": self.rdv_schema, "bv_schema": self.bv_schema}

    @classmethod
    def from_mapping(cls, value, path):
        mapping = _mapping(value, path)
        return cls(
            rdv_schema=_text(mapping.get("rdv_schema"), "RDV", f"{path}.rdv_schema"),
            bv_schema=_text(mapping.get("bv_schema"), "BV", f"{path}.bv_schema"),
        )


@dataclass
class Conventions:
    """Naming prefixes and hash conventions of section 8 and section 10.1."""

    hash_algorithm: str = "SHA256"
    bk_delimiter: str = "||"
    null_replacement: str = "^^"
    normalize: list = field(default_factory=lambda: list(DEFAULT_NORMALIZE))
    prefixes: dict = field(default_factory=lambda: dict(DEFAULT_PREFIXES))

    def to_mapping(self):
        return {
            "hash_algorithm": self.hash_algorithm,
            "bk_delimiter": self.bk_delimiter,
            "null_replacement": self.null_replacement,
            "normalize": list(self.normalize),
            "prefixes": dict(self.prefixes),
        }

    @classmethod
    def from_mapping(cls, value, path):
        mapping = _mapping(value, path)
        prefixes = _mapping(mapping.get("prefixes"), f"{path}.prefixes")
        merged = dict(DEFAULT_PREFIXES)
        for key, item in prefixes.items():
            merged[str(key)] = _text(item, "", f"{path}.prefixes.{key}")
        return cls(
            hash_algorithm=_text(mapping.get("hash_algorithm"), "SHA256", f"{path}.hash_algorithm"),
            bk_delimiter=_text(mapping.get("bk_delimiter"), "||", f"{path}.bk_delimiter"),
            null_replacement=_text(
                mapping.get("null_replacement"), "^^", f"{path}.null_replacement"
            ),
            normalize=_texts(mapping.get("normalize"), f"{path}.normalize")
            or list(DEFAULT_NORMALIZE),
            prefixes=merged,
        )


@dataclass
class Cdc:
    """The CDC technical columns of the source view (section 8, section 10.1)."""

    change_ts_column: str = "CDC_TS"
    operation_column: str = "CDC_OP"
    delete_values: list = field(default_factory=lambda: list(DEFAULT_DELETE_VALUES))
    excluded_from_hashdiff: list = field(
        default_factory=lambda: list(DEFAULT_EXCLUDED_FROM_HASHDIFF)
    )

    def to_mapping(self):
        return {
            "change_ts_column": self.change_ts_column,
            "operation_column": self.operation_column,
            "delete_values": list(self.delete_values),
            "excluded_from_hashdiff": list(self.excluded_from_hashdiff),
        }

    @classmethod
    def from_mapping(cls, value, path):
        mapping = _mapping(value, path)
        return cls(
            change_ts_column=_text(
                mapping.get("change_ts_column"), "CDC_TS", f"{path}.change_ts_column"
            ),
            operation_column=_text(
                mapping.get("operation_column"), "CDC_OP", f"{path}.operation_column"
            ),
            delete_values=_texts(mapping.get("delete_values"), f"{path}.delete_values")
            or list(DEFAULT_DELETE_VALUES),
            excluded_from_hashdiff=_texts(
                mapping.get("excluded_from_hashdiff"), f"{path}.excluded_from_hashdiff"
            )
            or list(DEFAULT_EXCLUDED_FROM_HASHDIFF),
        )


@dataclass
class Model:
    """The whole ``acp_model.yaml`` document."""

    version: int = MODEL_VERSION
    source: Source = field(default_factory=Source)
    target: Target = field(default_factory=Target)
    conventions: Conventions = field(default_factory=Conventions)
    cdc: Cdc = field(default_factory=Cdc)
    tables: list = field(default_factory=list)
    pits: list = field(default_factory=list)
    bridges: list = field(default_factory=list)

    def __post_init__(self):
        version = self.version
        if isinstance(version, bool) or not isinstance(version, int):
            raise _fail("MODEL_FIELD_TYPE", "version must be an integer")
        if version != MODEL_VERSION:
            raise _fail(
                "MODEL_VERSION_UNKNOWN",
                f"model version {version} is not supported; expected {MODEL_VERSION}",
            )
        self._check_structure()

    def _check_structure(self):
        """Refuse a document whose structure section 8 cannot express."""

        seen_tables = set()
        for table in self.tables:
            if table.name in seen_tables:
                raise _fail("MODEL_DUPLICATE_TABLE", f"duplicate table {table.name}")
            seen_tables.add(table.name)
            parents = table.parent_names()
            seen_hubs = set()
            for hub in table.hubs:
                if hub.name in seen_hubs:
                    raise _fail(
                        "MODEL_DUPLICATE_OBJECT",
                        f"table {table.name} declares hub {hub.name} twice",
                    )
                seen_hubs.add(hub.name)
            for satellite in table.satellites:
                if not satellite.parent.strip():
                    raise _fail(
                        "MODEL_SATELLITE_PARENT",
                        f"satellite {satellite.name} names no parent",
                    )
                if satellite.parent not in parents:
                    raise _fail(
                        "MODEL_SATELLITE_PARENT",
                        f"satellite {satellite.name} names no hub or link of "
                        f"table {table.name}: {satellite.parent}",
                    )
        names = []
        for table in self.tables:
            names.extend(link.name for link in table.links)
            names.extend(sat.name for sat in table.satellites)
        names.extend(pit.name for pit in self.pits)
        names.extend(bridge.name for bridge in self.bridges)
        seen = set()
        for name in names:
            if name in seen:
                raise _fail("MODEL_DUPLICATE_OBJECT", f"duplicate object {name}")
            seen.add(name)

    def table_names(self):
        """The table names of the model, in document order."""

        return [table.name for table in self.tables]

    def get_table(self, name):
        """Return the table named ``name`` or raise a coded error."""

        for table in self.tables:
            if table.name == name:
                return table
        raise _fail("MODEL_TABLE_MISSING", f"the model holds no table named {name}")

    def satellites_of(self, parent):
        """Every satellite whose parent is named ``parent``, in document order."""

        found = []
        for table in self.tables:
            for satellite in table.satellites:
                if satellite.parent == parent:
                    found.append(satellite)
        return found

    def to_mapping(self):
        return {
            "version": self.version,
            "source": self.source.to_mapping(),
            "target": self.target.to_mapping(),
            "conventions": self.conventions.to_mapping(),
            "cdc": self.cdc.to_mapping(),
            "tables": [table.to_mapping() for table in self.tables],
            "pits": [pit.to_mapping() for pit in self.pits],
            "bridges": [bridge.to_mapping() for bridge in self.bridges],
        }

    @classmethod
    def from_mapping(cls, value):
        mapping = _mapping(value, "the model")
        version = mapping.get("version", MODEL_VERSION)
        if isinstance(version, bool) or not isinstance(version, int):
            raise _fail("MODEL_FIELD_TYPE", "version must be an integer")
        tables = _sequence(mapping.get("tables"), "tables")
        pits = _sequence(mapping.get("pits"), "pits")
        bridges = _sequence(mapping.get("bridges"), "bridges")
        return cls(
            version=version,
            source=Source.from_mapping(mapping.get("source"), "source"),
            target=Target.from_mapping(mapping.get("target"), "target"),
            conventions=Conventions.from_mapping(mapping.get("conventions"), "conventions"),
            cdc=Cdc.from_mapping(mapping.get("cdc"), "cdc"),
            tables=[
                Table.from_mapping(item, f"tables[{index}]")
                for index, item in enumerate(tables)
            ],
            pits=[
                Pit.from_mapping(item, f"pits[{index}]") for index, item in enumerate(pits)
            ],
            bridges=[
                Bridge.from_mapping(item, f"bridges[{index}]")
                for index, item in enumerate(bridges)
            ],
        )


def load_model(path):
    """Read ``path`` through :mod:`acpgen.yaml_io` and return the :class:`Model`."""

    return Model.from_mapping(yaml_io.load(path))


def save_model(model, path):
    """Write ``model`` to ``path`` atomically through :mod:`acpgen.yaml_io`."""

    return yaml_io.dump(model.to_mapping(), Path(path))


def model_bytes(model):
    """Return the canonical YAML bytes of ``model``."""

    return yaml_io.to_bytes(model.to_mapping())


def model_sha256(model):
    """Return the hexadecimal SHA-256 of :func:`model_bytes`."""

    return hashlib.sha256(model_bytes(model)).hexdigest()


def get_table(model, name):
    """Module-level alias of :meth:`Model.get_table`."""

    return model.get_table(name)
