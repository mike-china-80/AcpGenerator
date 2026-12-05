"""``ruamel.yaml`` round-trip access to ``acp_model.yaml`` (spec Part B section 8).

This is the **only** module of the package that imports ``ruamel``: the model is
hand-editable, so the reader must keep comments, key order, quoting and blank
lines while the application changes a few values. Everything else imports
``acpgen.yaml_io`` and receives a ``CommentedMap``.

Rules, in code:

- round-trip mode (``typ="rt"``) with ``preserve_quotes`` and a fixed block
  indentation, so a load/dump cycle of an already-formatted file is byte-stable;
- ``allow_duplicate_keys = False``: a duplicated key is refused instead of
  silently keeping the last value (``YAML_DUPLICATE_KEY``);
- a size cap (:data:`MAX_BYTES`) and a depth cap (:data:`MAX_DEPTH`) before and
  after parsing, so a pathological file cannot exhaust the process
  (``YAML_TOO_LARGE``, ``YAML_TOO_DEEP``);
- a parse failure becomes ``YAML_PARSE_ERROR`` with a one-line ASCII detail -
  never a raw traceback;
- writes go through :func:`acpgen.snapshot.atomic_write_bytes`, the package's one
  atomic writer: a reader sees the previous file or the new one, never a
  half-written model.

A malformed YAML input is a workspace-input failure, so it raises
:class:`acpgen.errors.ConfigError` (exit code 1).
"""

import io
from pathlib import Path

from ruamel.yaml import YAML
from ruamel.yaml.constructor import DuplicateKeyError
from ruamel.yaml.error import YAMLError

from . import errors, presentation
from .snapshot import atomic_write_bytes

MAX_BYTES = 1024 * 1024
MAX_DEPTH = 32

ENCODING = "utf-8"
MAPPING_INDENT = 2
SEQUENCE_INDENT = 4
SEQUENCE_OFFSET = 2
LINE_WIDTH = 4096


def _fail(code, message):
    """Return the coded config error of one YAML violation."""

    return errors.ConfigError(code, message)


def _reader():
    """Return a configured round-trip YAML instance."""

    yaml = YAML(typ="rt")
    yaml.allow_duplicate_keys = False
    yaml.preserve_quotes = True
    yaml.width = LINE_WIDTH
    yaml.indent(
        mapping=MAPPING_INDENT,
        sequence=SEQUENCE_INDENT,
        offset=SEQUENCE_OFFSET,
    )
    return yaml


def _detail(exc):
    """Return a one-line ASCII description of a YAML failure."""

    problem = getattr(exc, "problem", None) or str(exc) or exc.__class__.__name__
    return presentation.sanitize(problem)


def _check_depth(value, depth=1):
    """Refuse a document nested deeper than :data:`MAX_DEPTH`."""

    if depth > MAX_DEPTH:
        raise _fail(
            "YAML_TOO_DEEP", f"the document nests deeper than {MAX_DEPTH} levels"
        )
    if isinstance(value, dict):
        for item in value.values():
            _check_depth(item, depth + 1)
    elif isinstance(value, (list, tuple)):
        for item in value:
            _check_depth(item, depth + 1)


def load(path):
    """Read ``path`` and return its ``CommentedMap``, comments and order intact."""

    target = Path(path)
    try:
        size = target.stat().st_size
    except OSError:
        raise _fail("YAML_UNREADABLE", f"{target.name} cannot be read") from None
    if size > MAX_BYTES:
        raise _fail(
            "YAML_TOO_LARGE",
            f"{target.name} is larger than {MAX_BYTES} bytes",
        )
    try:
        raw = target.read_bytes()
    except OSError:
        raise _fail("YAML_UNREADABLE", f"{target.name} cannot be read") from None
    try:
        document = _reader().load(raw)
    except DuplicateKeyError:
        raise _fail(
            "YAML_DUPLICATE_KEY", f"{target.name} repeats a mapping key"
        ) from None
    except YAMLError as exc:
        raise _fail(
            "YAML_PARSE_ERROR", f"{target.name} is not valid YAML: {_detail(exc)}"
        ) from None
    if document is None:
        raise _fail("YAML_EMPTY", f"{target.name} is empty")
    if not isinstance(document, dict):
        raise _fail("YAML_NOT_A_MAPPING", f"{target.name} must hold a mapping")
    _check_depth(document)
    return document


def to_bytes(data):
    """Return the YAML bytes of ``data`` with the package's formatting."""

    stream = io.StringIO()
    _reader().dump(data, stream)
    return stream.getvalue().encode(ENCODING)


def dump(data, path):
    """Write ``data`` to ``path`` atomically and return the path."""

    target = Path(path)
    atomic_write_bytes(target, to_bytes(data))
    return target
