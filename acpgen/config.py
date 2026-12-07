"""``conn.yaml`` parsing and secret-handling rules (spec Part B sections 13, 14).

This module never imports a third-party package: the YAML reader lives in
``acpgen/yaml_io.py`` (task B-L1a) and hands a plain mapping to
:meth:`ConnConfig.from_mapping`. It never reads ``conn.yaml`` at import time, it
never logs, and it keeps environment-variable **names** only: a password value
is never stored, echoed or formatted into a message.

The rules it encodes:

- unknown keys are refused, so a typo cannot silently disable a setting;
- a missing or empty ``password_env`` variable fails closed, without prompting
  and without echoing the variable's value;
- file permissions are reported as an enum (``OK``,
  ``REFUSED_WORLD_READABLE``, ``UNSUPPORTED_PLATFORM``) so a POSIX-only check is
  never assumed on another platform (``BLK-POSIX-MODE-01/02``).

Why ``source.active_tables`` lives here (task B-L1b)
===================================================

Section 6.1 makes ``source.active_tables`` part of ``conn.yaml`` and section 7 of
the README documents it, but a strict reader that refuses unknown keys would
reject every such file. Task B-L1b therefore adds the one capability the live
``discover`` path needs - an **optional** ``source.active_tables`` mapping of
``object -> active table`` - with the same strict validation as every other
key. It holds identifiers only, never a credential, and it is normalised to a
sorted plain ``dict`` so two reads of one file compare equal.
"""

import os
from collections.abc import Mapping
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional

from . import errors

CONFIG_NAME = "conn.yaml"

TOP_LEVEL_KEYS = ("source", "odt")
SOURCE_KEYS = ("dsn", "user", "password_env")
SOURCE_OPTIONAL_KEYS = ("active_tables",)
ODT_KEYS = ("url", "user", "password_env")
QUALIFIER = "."


def _fail(code, message):
    """Return the coded config error of one malformed value."""

    return errors.ConfigError(code, message)


def _active_table_value(key, item):
    """Return the bare table name of one ``active_tables`` entry.

    An entry is either ``TABLE``, ``OWNER.TABLE`` or ``[OWNER, TABLE]``: the
    snapshot names base tables without their owner (``ALL_DEPENDENCIES`` gives
    ``REFERENCED_NAME``), so the qualified forms are reduced to the table part
    and a quoted identifier loses its quotes.
    """

    if isinstance(item, str):
        text = item.strip()
    elif isinstance(item, (list, tuple)) and len(item) == 2:
        if not all(isinstance(part, str) for part in item):
            raise _fail(
                "CONFIG_INVALID_TYPE",
                f"{CONFIG_NAME} key source.active_tables.{key} must name a table",
            )
        text = str(item[1]).strip()
    else:
        raise _fail(
            "CONFIG_INVALID_TYPE",
            f"{CONFIG_NAME} key source.active_tables.{key} must be a string",
        )
    if not text:
        raise _fail(
            "CONFIG_EMPTY_VALUE",
            f"{CONFIG_NAME} key source.active_tables.{key} is empty",
        )
    if QUALIFIER in text:
        text = text.rsplit(QUALIFIER, 1)[1].strip()
    text = text.strip('"').strip()
    if not text:
        raise _fail(
            "CONFIG_EMPTY_VALUE",
            f"{CONFIG_NAME} key source.active_tables.{key} is empty",
        )
    return text


def _active_tables(value):
    """Validate the optional ``source.active_tables`` mapping and sort it."""

    if value is None:
        return {}
    if not isinstance(value, Mapping):
        raise _fail(
            "CONFIG_INVALID_TYPE",
            f"{CONFIG_NAME} key source.active_tables must be a mapping",
        )
    entries = {}
    for key, item in value.items():
        if not isinstance(key, str) or not key.strip():
            raise _fail(
                "CONFIG_INVALID_TYPE",
                f"{CONFIG_NAME} key source.active_tables has an empty key",
            )
        name = key.strip()
        entries[name] = _active_table_value(name, item)
    return dict(sorted(entries.items()))


@dataclass(frozen=True)
class ConnSource:
    """The read-only source connection: values, the variable name, active tables."""

    dsn: str
    user: str
    password_env: str
    active_tables: Mapping = field(default_factory=dict)

    def __post_init__(self):
        object.__setattr__(self, "active_tables", _active_tables(self.active_tables))


@dataclass(frozen=True)
class ConnOdt:
    """The Oracle Data Transforms instance: values plus the password variable name."""

    url: str
    user: str
    password_env: str


@dataclass(frozen=True)
class ConnConfig:
    """A parsed ``conn.yaml``: an environment-variable name, never a value."""

    source: ConnSource
    odt: Optional[ConnOdt] = None

    @classmethod
    def from_mapping(cls, mapping):
        """Validate ``mapping`` strictly and build the configuration."""

        if not isinstance(mapping, Mapping):
            raise errors.ConfigError(
                "CONFIG_INVALID_TYPE", f"{CONFIG_NAME} must contain a mapping"
            )
        unknown = [str(key) for key in mapping if key not in TOP_LEVEL_KEYS]
        if unknown:
            raise errors.ConfigError(
                "CONFIG_UNKNOWN_KEY",
                f"{CONFIG_NAME} has an unknown top-level key: {sorted(unknown)[0]}",
            )
        if "source" not in mapping:
            raise errors.ConfigError(
                "CONFIG_MISSING_KEY", f"{CONFIG_NAME} has no source section"
            )
        source = ConnSource(
            **_section(
                mapping["source"],
                "source",
                SOURCE_KEYS,
                optional={name: _active_tables for name in SOURCE_OPTIONAL_KEYS},
            )
        )
        odt = None
        if "odt" in mapping and mapping["odt"] is not None:
            odt = ConnOdt(**_section(mapping["odt"], "odt", ODT_KEYS))
        return cls(source=source, odt=odt)

    def password_env_names(self):
        """Return ``(section, variable name)`` pairs in a stable order."""

        pairs = [("source", self.source.password_env)]
        if self.odt is not None:
            pairs.append(("odt", self.odt.password_env))
        return tuple(pairs)


def _section(value, name, keys, optional=None):
    optional = {} if optional is None else dict(optional)
    if not isinstance(value, Mapping):
        raise errors.ConfigError(
            "CONFIG_INVALID_TYPE", f"{CONFIG_NAME} section {name} must be a mapping"
        )
    unknown = [str(key) for key in value if key not in keys and key not in optional]
    if unknown:
        raise errors.ConfigError(
            "CONFIG_UNKNOWN_KEY",
            f"{CONFIG_NAME} section {name} has an unknown key: {sorted(unknown)[0]}",
        )
    fields = {}
    for key in keys:
        if key not in value:
            raise errors.ConfigError(
                "CONFIG_MISSING_KEY", f"{CONFIG_NAME} section {name} has no {key}"
            )
        item = value[key]
        if not isinstance(item, str):
            raise errors.ConfigError(
                "CONFIG_INVALID_TYPE",
                f"{CONFIG_NAME} key {name}.{key} must be a string",
            )
        if not item.strip():
            raise errors.ConfigError(
                "CONFIG_EMPTY_VALUE", f"{CONFIG_NAME} key {name}.{key} is empty"
            )
        fields[key] = item
    for key, normalizer in optional.items():
        if key in value:
            fields[key] = normalizer(value[key])
    return fields


def require_password_env(config, environ=None):
    """Fail closed unless every ``password_env`` variable is set and non-empty.

    ``config`` is a :class:`ConnConfig` or the mapping it is built from. The
    message names the variable and never carries its value; nothing is prompted.
    """

    if isinstance(config, Mapping):
        config = ConnConfig.from_mapping(config)
    if not isinstance(config, ConnConfig):
        raise errors.ConfigError(
            "CONFIG_INVALID_TYPE", "a connection configuration is required"
        )
    source = os.environ if environ is None else environ
    for section, name in config.password_env_names():
        if name not in source:
            raise errors.CredentialError(
                "CREDENTIAL_ENV_MISSING",
                f"environment variable {name} is not set ({section}.password_env)",
            )
        value = source[name]
        if not isinstance(value, str) or not value.strip():
            raise errors.CredentialError(
                "CREDENTIAL_ENV_EMPTY",
                f"environment variable {name} is empty ({section}.password_env)",
            )
    return config.password_env_names()


class FileMode(Enum):
    """The permission verdict of one credentials file."""

    OK = "OK"
    REFUSED_WORLD_READABLE = "REFUSED_WORLD_READABLE"
    UNSUPPORTED_PLATFORM = "UNSUPPORTED_PLATFORM"


GROUP_OR_OTHER_READ = 0o044


def file_mode_ok(path, st_mode=None, platform=None):
    """Return the permission verdict for ``path`` without assuming POSIX.

    ``st_mode`` and ``platform`` may be injected, so the POSIX branch is provable
    on a Windows host (``BLK-POSIX-MODE-01/02``).
    """

    name = os.name if platform is None else str(platform)
    if name != "posix":
        return FileMode.UNSUPPORTED_PLATFORM
    mode = st_mode
    if mode is None:
        try:
            mode = os.stat(path).st_mode
        except OSError:
            raise errors.ConfigError(
                "CONFIG_FILE_UNREADABLE", "cannot read the mode of the credentials file"
            ) from None
    if int(mode) & GROUP_OR_OTHER_READ:
        return FileMode.REFUSED_WORLD_READABLE
    return FileMode.OK
