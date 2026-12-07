"""Table selection for ``select`` (spec/acpgen_and_monitor.spec Part B 5.2, 7).

The two modes of section 7, plus the presentation contract of section 5.2:

- **File mode** (``--file selection.yaml``): ``include`` and ``exclude`` lists of
  glob patterns are matched against the object names of the metadata snapshot,
  and the result is persisted in ``acp_model.yaml`` as ``tables[].selected``.
- **Console mode** (``--interactive``): the filterable multi-select list of
  section 7, ``R-A-11``, over the same four columns as the listing. It accepts
  exactly the seven keys of that block's map (:data:`acpgen.presentation.PROMPT_KEYS`),
  prints the header row of that block as its literal, and draws every status
  from the three words below and from no fourth word. A start without a terminal
  is §5.2 item 16: one ``Error: `` line from
  :func:`acpgen.presentation.require_tty`, exit 1, **zero** bytes read
  (``BLK-TTY-INTERACTIVE`` records the real-terminal gap that leaves open).
- **Both modes combined**: the file pre-selects and the console adjusts. Only
  ``Enter`` writes; ``Esc`` leaves ``acp_model.yaml`` untouched.

Output (section 5.2): one fixed-width table with the columns ``name``,
``columns``, ``rows`` and ``status``; ``-`` means an unknown row count
(``ALL_TABLES.NUM_ROWS`` is stale); the status words are exactly ``new``,
``already-modelled`` and ``changed``; an empty listing prints the sentence
``No object to select.`` and an empty *filter* prints ``No object matches this
pattern.`` (the two empty states of ``R-A-11``, because the operator acts
differently on each); and exactly one deterministic summary line comes last.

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
import sys
import textwrap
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

# The two empty states of ``R-A-11``. They are one sentence each on purpose: the
# operator acts on an empty snapshot and on an empty filter differently, so a
# single sentence would hide which of the two happened. ``EMPTY_LISTING`` also
# covers the listing emptied by ``--kind``, which is the same state.
EMPTY_LISTING = "No object to select."
EMPTY_FILTER = "No object matches this pattern."

# The prompt band of section 7, in the reading order of the design intent
# (``docs/design/select-prompt.md``): pattern, counter, table, selection, keys.
PATTERN_LABEL = "pattern: "
SELECTED_LABEL = "selected ({count}): "
NOTHING = "none"
NOT_WRITTEN = "No selection written."
PROMPT_KEY_LINES = (
    "keys: text narrows, Backspace deletes, Up and Down move",
    "Tab selects or deselects the row under the cursor",
    "Enter writes acp_model.yaml, Esc cancels.",
)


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


def _matched(objects, include, exclude):
    """Return the names of ``objects`` the ``include``/``exclude`` patterns select."""

    return {found.name for found in objects if matches(found.name, include, exclude)}


def _apply(document, schema, objects, selected_names):
    """Set ``tables[].selected`` from ``selected_names`` and return its record.

    ``document`` is the loaded model or ``None``; a ``None`` is replaced by the
    default document of ``schema``, which is what a first ``select`` writes.
    Existing entries keep their position, their comments and their ``origin``;
    only ``selected`` changes. A selected object without an entry is appended in
    snapshot order, so the result stays deterministic. The return value is the
    ``(document, names selected among objects)`` pair.
    """

    if document is None:
        document = model.Model(source=model.Source(schema=schema)).to_mapping()
    tables = document.get("tables")
    if tables is None:
        tables = []
        document["tables"] = tables
    written = {found.name for found in objects if found.name in selected_names}
    existing = _entries(document)
    for found in objects:
        entry = existing.get(found.name)
        if entry is None:
            if found.name not in written:
                continue
            tables.append(_empty_entry(found.name))
            continue
        entry["selected"] = found.name in written
    return document, written


def _line(text):
    """Return ``text`` as one console line, within the width budget of item 8."""

    return presentation.assert_line(
        presentation.truncate(str(text), presentation.MAX_LINE)
    )


def _visible(rows, pattern):
    """Return the rows whose name carries ``pattern``, case-insensitively.

    This is the narrow-the-listing rule of the ``text`` key in section 7: an
    empty pattern keeps every row, so clearing the pattern widens the listing
    back without a second binding.
    """

    text = str(pattern).upper()
    if not text:
        return list(rows)
    return [row for row in rows if text in row[0].upper()]


def _band(label, names):
    """Return the selection band: the label, then the names in words, wrapped.

    The selection is stated in words rather than drawn as a marker glyph,
    because section 5.2 item 14 forbids a meaning carried by a glyph alone, and
    because the header row of ``R-A-11`` is a literal that starts at the first
    column: a leading marker cell would leave the header above no column.
    """

    if not names:
        return [presentation.assert_line(f"{label}{NOTHING}")]
    text = ", ".join(str(name) for name in names)
    wrapped = textwrap.wrap(text, width=presentation.MAX_LINE - len(label))
    indent = " " * len(label)
    lines = [label + wrapped[0]]
    lines.extend(indent + line for line in wrapped[1:])
    return [presentation.assert_line(line) for line in lines]


def _frame(rows, pattern, visible, cursor, selected):
    """Return the lines of one prompt frame: pattern, counter, table, band, keys.

    A frame is appended, never repainted in place: section 5.2 item 5 forbids the
    escape byte that an in-place redraw would need.
    """

    matching = len(visible)
    if matching:
        counter = (
            f"{matching} of {len(rows)} rows match; "
            f"row {cursor + 1} is {visible[cursor][0]}."
        )
    else:
        counter = f"{matching} of {len(rows)} rows match."
    lines = [_line(f"{PATTERN_LABEL}{pattern}".rstrip()), _line(counter), ""]
    if matching:
        lines.extend(presentation.table(HEADERS, visible, widths=WIDTHS))
    else:
        lines.append(presentation.assert_line(EMPTY_FILTER))
    lines.append("")
    chosen = [row[0] for row in rows if row[0] in selected]
    lines.extend(_band(SELECTED_LABEL.format(count=len(chosen)), chosen))
    lines.extend(PROMPT_KEY_LINES)
    return lines


def _answer_token(value):
    """Return the driver token of one ``answers`` entry; ``""`` means end of input."""

    text = str(value)
    if not text:
        return ""
    return presentation.key_token(text)


def _reader(answers, stream=None):
    """Return a zero-argument key reader from ``answers`` or from ``stream``.

    ``answers`` is the injectable seam of the prompt (plan decision PD-1: no CLI
    option is added): an iterable of key names or byte sequences, the same shape
    ``acpgen.suggest`` drives its menu with. Without it the prompt reads the
    terminal, one keystroke at a time.
    """

    if answers is None:
        handle = sys.stdin if stream is None else stream
        return lambda: presentation.read_key(handle)
    items = iter(answers)
    return lambda: _answer_token(next(items, ""))


def _prompt(rows, selected, read):
    """Run the console prompt of section 7 and return the chosen names, or ``None``.

    ``rows`` are the four-column rows of the listing in snapshot order,
    ``selected`` the names the model or the selection file already pre-selects,
    and ``read`` a zero-argument reader of one key token. ``None`` means the
    prompt was cancelled - by ``Esc``, or by the end of the key stream - so the
    caller writes nothing. A key the closed map does not name does nothing.
    """

    pattern = ""
    cursor = 0
    chosen = set(selected)
    while True:
        visible = _visible(rows, pattern)
        cursor = min(cursor, max(len(visible) - 1, 0))
        presentation.emit_lines(_frame(rows, pattern, visible, cursor, chosen))
        token = read()
        if token in ("", presentation.KEY_ESC):
            return None
        if token is None:
            continue
        if token == presentation.KEY_ENTER:
            return chosen
        if token == presentation.KEY_TAB:
            if visible:
                name = visible[cursor][0]
                if name in chosen:
                    chosen.discard(name)
                else:
                    chosen.add(name)
        elif token == presentation.KEY_UP:
            cursor = max(cursor - 1, 0)
        elif token == presentation.KEY_DOWN:
            cursor = min(cursor + 1, max(len(visible) - 1, 0))
        elif token == presentation.KEY_BACKSPACE:
            pattern = pattern[:-1]
            cursor = 0
        else:
            # The remaining token of the closed map is the printable character
            # of the ``text`` key: it narrows the listing.
            pattern += token
            cursor = 0


def run_select(args, workspace_root=None, log_path=None, answers=None):
    """Run ``select`` and return the exit code of section 5.

    ``answers`` is the injectable key stream of the console prompt; it is
    ignored unless ``--interactive`` is set.
    """

    base = _workspace(workspace_root)
    interactive = bool(getattr(args, "interactive", False))
    presentation.require_tty(interactive)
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
    stored_names = {
        item.name
        for item in objects
        if (entries.get(item.name) or {}).get("selected") is True
    }
    if interactive:
        if rows:
            seed_names = (
                _matched(objects, include, exclude) if selection_name else stored_names
            )
            chosen = _prompt(rows, seed_names, _reader(answers))
            if chosen is None:
                presentation.emit(NOT_WRITTEN)
                selected_names = stored_names
            else:
                document, selected_names = _apply(
                    document, found.schema, objects, chosen
                )
                yaml_io.dump(document, base.resolve(MODEL_FILE))
        else:
            presentation.emit(EMPTY_LISTING)
            selected_names = set()
    else:
        if selection_name:
            document, selected_names = _apply(
                document, found.schema, objects, _matched(objects, include, exclude)
            )
            yaml_io.dump(document, base.resolve(MODEL_FILE))
        else:
            selected_names = stored_names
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
