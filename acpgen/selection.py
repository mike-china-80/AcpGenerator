"""Table selection for ``select`` (spec/acpgen.spec Part B sections 5.2 and 7).

Two modes of section 7, plus the presentation contract of section 5.2:

- **File mode** (``--file selection.yaml``): ``include`` and ``exclude`` lists of
  glob patterns are matched against the object names of the metadata snapshot,
  and the result is persisted in ``acp_model.yaml`` as ``tables[].selected``.
- **Console mode** (``--interactive``): the filterable multi-select list of
  section 7. It is *not* implemented in this build: without a terminal the
  command prints one ``Error: `` line, exits 1 and reads **zero** bytes from
  stdin (:func:`acpgen.presentation.require_tty`); with a terminal it reports
  the same one-line refusal. ``select`` without ``--file`` prints the current
  state of the snapshot and writes nothing (``BLK-TTY-INTERACTIVE`` records the
  human-runnable gap).

Output (section 5.2): one fixed-width table with the columns ``name``,
``columns``, ``rows`` and ``status``; ``-`` means an unknown row count
(``ALL_TABLES.NUM_ROWS`` is stale); the status words are exactly ``new``,
``already-modelled`` and ``changed``; an empty listing prints the sentence
``No object to select.``; and exactly one deterministic summary line comes last.

``--kind view|table|all`` (default ``all``) narrows both the listing and the
selection to one object kind of section 6.1.

Writers of ``acp_model.yaml``
=============================

Exactly two modules write that file in the whole application: **this one** and
``acpgen/suggest.py`` (task L2, ``commit(decision)``). Both go through
:mod:`acpgen.yaml_io`, so comments, key order and quoting of a hand-edited model
survive; neither rewrites the document from a dataclass. Nothing else may write
it, and ``origin: user`` entries are never overwritten here - selection changes
``tables[].selected`` only.
"""

import fnmatch
import os
from pathlib import Path

from . import errors, log, model, presentation, snapshot, workspace, yaml_io

METADATA_DIR = "metadata"
MODEL_FILE = model.MODEL_FILE

STATUS_NEW = "new"
STATUS_MODELLED = "already-modelled"
STATUS_CHANGED = "changed"

HEADERS = ("name", "columns", "rows", "status")
WIDTHS = (26, 7, 8, 17)
KIND_ALL = "all"
KINDS = ("view", "table", KIND_ALL)

SELECTION_KEYS = ("include", "exclude")
EMPTY_LISTING = "No object to select."


def _fail(code, message):
    """Return the coded config error of one selection failure."""

    return errors.ConfigError(code, message)


def _workspace(value):
    """Return a :class:`acpgen.workspace.Workspace` for ``value`` (default: cwd)."""

    if isinstance(value, workspace.Workspace):
        return value
    return workspace.Workspace(os.getcwd() if value is None else value)


def _patterns(value, key):
    """Validate one ``include``/``exclude`` list and return its upper-cased patterns."""

    if value is None:
        return []
    if isinstance(value, (str, bytes)) or not isinstance(value, (list, tuple)):
        raise _fail(
            "SELECTION_PATTERN_INVALID", f"selection key {key} must be a list of patterns"
        )
    patterns = []
    for item in value:
        if not isinstance(item, str) or not item.strip():
            raise _fail(
                "SELECTION_PATTERN_INVALID", f"selection key {key} holds an empty pattern"
            )
        patterns.append(item.strip().upper())
    return patterns


def load_selection(path):
    """Read a ``selection.yaml`` and return its ``(include, exclude)`` patterns."""

    document = yaml_io.load(path)
    unknown = [str(key) for key in document if str(key) not in SELECTION_KEYS]
    if unknown:
        raise _fail(
            "SELECTION_UNKNOWN_KEY",
            f"selection file has an unknown key: {sorted(unknown)[0]}",
        )
    return (
        _patterns(document.get("include"), "include"),
        _patterns(document.get("exclude"), "exclude"),
    )


def matches(name, include, exclude):
    """True when ``name`` matches an include pattern and no exclude pattern."""

    text = str(name).upper()
    if include and not any(fnmatch.fnmatchcase(text, pattern) for pattern in include):
        return False
    return not any(fnmatch.fnmatchcase(text, pattern) for pattern in exclude)


def _model_document(base):
    """Return the ``acp_model.yaml`` document of the workspace, or ``None``."""

    if not base.exists(MODEL_FILE):
        return None
    return yaml_io.load(base.resolve(MODEL_FILE))


def _model_schema(document):
    """Return ``source.schema`` of a model document, or ``None`` when it is empty."""

    if not document:
        return None
    source = document.get("source") or {}
    if not isinstance(source, dict):
        return None
    schema = source.get("schema")
    if schema is None:
        return None
    return str(schema).strip() or None


def _snapshot_path(base, schema):
    """Return the metadata snapshot to read: the named one, or the only one."""

    if schema:
        relative = f"{METADATA_DIR}/{schema}.json"
        target = base.resolve(relative)
        if not target.is_file():
            raise _fail(
                "SELECTION_SNAPSHOT_MISSING",
                f"{relative} is missing; run acpgen discover first",
            )
        return target
    directory = base.resolve(METADATA_DIR)
    candidates = sorted(path for path in directory.glob("*.json") if path.is_file())
    if not candidates:
        raise _fail(
            "SELECTION_SNAPSHOT_MISSING",
            "no metadata snapshot; run acpgen discover first",
        )
    if len(candidates) > 1:
        raise _fail(
            "SELECTION_SNAPSHOT_AMBIGUOUS",
            f"{len(candidates)} snapshots in {METADATA_DIR}/; name one in {MODEL_FILE}",
        )
    return candidates[0]


def _entries(document):
    """Return the ``name -> tables[] entry`` mapping of a model document."""

    entries = {}
    for entry in list((document or {}).get("tables") or []):
        if isinstance(entry, dict) and entry.get("name"):
            entries[str(entry["name"])] = entry
    return entries


def _referenced_columns(entry):
    """Every source column one ``tables[]`` entry refers to.

    Read from the raw mapping rather than from ``acpgen.model.Table``: a
    hand-edited entry may be incomplete, and ``select`` must still report a
    status instead of failing the way ``acpgen.validate`` would (task L2).
    """

    names = []
    for hub in list(entry.get("hubs") or []):
        if isinstance(hub, dict):
            names.extend(str(item) for item in list(hub.get("business_key") or []))
    for link in list(entry.get("links") or []):
        if not isinstance(link, dict):
            continue
        for hub in list(link.get("hubs") or []):
            if isinstance(hub, dict):
                names.extend(str(item) for item in list(hub.get("columns") or []))
    for satellite in list(entry.get("satellites") or []):
        if not isinstance(satellite, dict):
            continue
        names.extend(str(item) for item in list(satellite.get("columns") or []))
        names.extend(str(item) for item in list(satellite.get("subsequence") or []))
    return names


def status_of(entry, found):
    """Return the status word of one snapshot object against its model entry."""

    if entry is None:
        return STATUS_NEW
    known = {name.upper() for name in found.column_names()}
    missing = [
        name for name in _referenced_columns(entry) if str(name).upper() not in known
    ]
    return STATUS_CHANGED if missing else STATUS_MODELLED


def _empty_entry(name):
    """Return the fresh ``tables[]`` entry of a newly selected object."""

    return {
        "name": name,
        "selected": True,
        "origin": model.ORIGIN_SUGGESTED,
        "hubs": [],
        "links": [],
        "satellites": [],
    }


def _apply(document, schema, objects, include, exclude):
    """Set ``tables[].selected`` and return ``(document, selected names)``.

    ``document`` is the loaded model or ``None``; a ``None`` is replaced by the
    default document of ``schema``, which is what a first ``select`` writes.
    Existing entries keep their position, their comments and their ``origin``;
    only ``selected`` changes. A matched object without an entry is appended in
    snapshot order, so the result stays deterministic.
    """

    if document is None:
        document = model.Model(source=model.Source(schema=schema)).to_mapping()
    tables = document.get("tables")
    if tables is None:
        tables = []
        document["tables"] = tables
    selected_names = set()
    for found in objects:
        if matches(found.name, include, exclude):
            selected_names.add(found.name)
    existing = _entries(document)
    for found in objects:
        entry = existing.get(found.name)
        if entry is None:
            if found.name not in selected_names:
                continue
            tables.append(_empty_entry(found.name))
            continue
        entry["selected"] = found.name in selected_names
    return document, selected_names


def run_select(args, workspace_root=None, log_path=None):
    """Run ``select`` and return the exit code of section 5."""

    base = _workspace(workspace_root)
    interactive = bool(getattr(args, "interactive", False))
    presentation.require_tty(interactive)
    if interactive:
        raise errors.InteractiveError(
            "SELECTION_INTERACTIVE_UNAVAILABLE",
            "the interactive selector is not implemented in this build",
        )
    kind = str(getattr(args, "kind", None) or KIND_ALL)
    if kind not in KINDS:
        raise errors.UsageError(
            "SELECTION_KIND_INVALID", f"unknown kind {kind}; use view, table or all"
        )
    logger = log.get_logger(bool(getattr(args, "verbose", False)), path=log_path)
    document = _model_document(base)
    schema = _model_schema(document)
    source_path = _snapshot_path(base, schema)
    logger.debug("select snapshot: %s", source_path.name)
    found = snapshot.Snapshot.load(source_path)
    include = []
    exclude = []
    selection_name = getattr(args, "file", None)
    if selection_name:
        selection_path = base.resolve(selection_name)
        if not selection_path.is_file():
            raise _fail(
                "SELECTION_FILE_MISSING", f"{Path(str(selection_name)).name} is missing."
            )
        include, exclude = load_selection(selection_path)
        logger.debug("select file: %s", selection_path.name)
    objects = [
        item
        for item in found.objects
        if kind == KIND_ALL or item.kind.lower() == kind
    ]
    entries = _entries(document)
    rows = []
    for item in objects:
        entry = entries.get(item.name)
        rows.append(
            (
                item.name,
                str(len(item.columns)),
                presentation.NULL if item.row_count is None else str(item.row_count),
                status_of(entry, item),
            )
        )
    if selection_name:
        document, selected_names = _apply(
            document, found.schema, objects, include, exclude
        )
        yaml_io.dump(document, base.resolve(MODEL_FILE))
    else:
        selected_names = {
            item.name
            for item in objects
            if (entries.get(item.name) or {}).get("selected") is True
        }
    if not rows:
        presentation.emit(EMPTY_LISTING)
    else:
        presentation.render_table(HEADERS, rows, widths=WIDTHS)
    new_count = sum(1 for row in rows if row[3] == STATUS_NEW)
    changed_count = sum(1 for row in rows if row[3] == STATUS_CHANGED)
    presentation.emit_summary(
        f"{len(rows)} object listed, {len(selected_names)} selected, "
        f"{new_count} new, {changed_count} changed."
    )
    return errors.EXIT_OK
