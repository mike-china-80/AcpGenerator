"""Consistency check of ``acp_model.yaml`` (spec Part B sections 5.2 and 15.5).

Four defect classes, each with a stable code, are reported as fixed-width
findings on stdout::

    ERROR BK_INCONSISTENT  HUB_CUSTOMER: CUSTOMER_NO is VARCHAR2(10) in ...
    ERROR COLUMN_UNKNOWN   CUSTOMER_V.EMAIL is not a source column
    ERROR OBJECT_DUPLICATE HUB_CUSTOMER is declared as hub and satellite
    ERROR PARENT_UNKNOWN   PIT_CUSTOMER names hub HUB_MISSING

- ``BK_INCONSISTENT`` - a hub fed by several sources whose business keys differ
  in column list, column order or column type/length (section 8's first rule);
- ``COLUMN_UNKNOWN`` - a column the model refers to that the metadata snapshot of
  that source object does not hold;
- ``PARENT_UNKNOWN`` - a PIT whose hub or satellite the model does not declare
  (the loader refuses a satellite parent that is not a hub or link of its own
  table, so that case is never a second wording here);
- ``OBJECT_DUPLICATE`` - one name declared for two object kinds.

**Two shapes the generator cannot build are refused, not reported** (defects
``DB-20`` and ``DB-23``): a standard satellite with no attribute column, and a
PIT over a multi-active satellite. Both come from
:func:`acpgen.sqlgen.refusals`, and both surfaces refuse with the same code, the
same message and the same ``Error: `` line - ``validate`` here and ``generate``
in :func:`acpgen.generate.refuse_unbuildable` - so a model that validates cannot
later generate a wrong artifact, and a model that generates never validated
clean. A refusal is a coded error of the ``Error: `` stream, not a finding row,
because the command has nothing to report beyond the refusal itself.

What this module deliberately does **not** re-check: the structural rules
:mod:`acpgen.model` already refuses at load time (unknown satellite type, an
unknown version, a satellite naming no parent of its own table, a duplicated
link/satellite/PIT/bridge name, a duplicated table). Those surface as one coded
``Error: `` line from the loader, so a finding is never a second wording of
them.

``validate`` is fully offline: it reads ``acp_model.yaml`` and, when it is
present, ``metadata/<schema>.json``. It opens no database, imports no driver and
needs no credential; without a snapshot the column and business-key-type checks
say so in one sentence instead of guessing.

Output (section 5.2 item 4 and item 9): every finding is one line whose ``ERROR``
token sits in the same fixed column, findings are sorted by code then message so
two runs are byte-identical, and exactly one summary line comes last. A clean
model prints one explicit sentence and exits 0; findings exit 1.
"""

import os

from . import (
    errors,
    log,
    model,
    presentation,
    selection,
    snapshot,
    sqlgen,
    workspace,
    yaml_io,
)

MODEL_FILE = model.MODEL_FILE

BK_INCONSISTENT = "BK_INCONSISTENT"
COLUMN_UNKNOWN = "COLUMN_UNKNOWN"
OBJECT_DUPLICATE = "OBJECT_DUPLICATE"
PARENT_UNKNOWN = "PARENT_UNKNOWN"

TOKEN = presentation.ERROR_TOKEN
NO_SNAPSHOT = "No metadata snapshot; column types are not checked."
CONSISTENT = "{model} is consistent: {tables}, {hubs}, {satellites}, {pits}."


def _fail(code, message):
    """Return the coded model error of one validation failure."""

    return errors.ModelError(code, message)


def _workspace(value):
    """Return a :class:`acpgen.workspace.Workspace` for ``value`` (default: cwd)."""

    if isinstance(value, workspace.Workspace):
        return value
    return workspace.Workspace(os.getcwd() if value is None else value)


def _plural(count, word, plural=None):
    """Return ``<count> <word>`` with the plural form when ``count`` is not one."""

    if count == 1:
        return f"{count} {word}"
    return f"{count} {plural if plural else word + 's'}"


def _normalized_type(value):
    return " ".join(str(value or "").upper().split())


def _columns_text(columns):
    return "+".join(str(item) for item in columns) if columns else "-"


class _Facts:
    """The read-only facts a check needs: the model, the snapshot and its types."""

    def __init__(self, current, found):
        self.current = current
        self.found = found
        self.hubs = {}
        self.names = {}
        self.satellites = set()
        for table in current.tables:
            for hub in table.hubs:
                self.hubs.setdefault(hub.name, []).append((table.name, hub))
                self.names.setdefault(hub.name, []).append(("hub", table.name))
            for link in table.links:
                self.names.setdefault(link.name, []).append(("link", table.name))
            for satellite in table.satellites:
                self.satellites.add(satellite.name)
                self.names.setdefault(satellite.name, []).append(
                    ("satellite", table.name)
                )
        for pit in current.pits:
            self.names.setdefault(pit.name, []).append(("pit", "-"))
        for bridge in current.bridges:
            self.names.setdefault(bridge.name, []).append(("bridge", "-"))

    def type_of(self, table_name, column):
        """Return the snapshot data type of one column, or ``None``."""

        if self.found is None:
            return None
        obj = self.found.find(table_name)
        if obj is None:
            return None
        wanted = str(column).upper()
        for item in obj.columns:
            if str(item.name).upper() == wanted:
                return _normalized_type(item.data_type)
        return None

    def knows_column(self, table_name, column):
        """True when the snapshot object of ``table_name`` holds ``column``."""

        if self.found is None:
            return True
        obj = self.found.find(table_name)
        if obj is None:
            return True
        wanted = str(column).upper()
        return any(str(item.name).upper() == wanted for item in obj.columns)


def _duplicate_findings(facts):
    """One finding per name that two object kinds share."""

    found = []
    for name in sorted(facts.names):
        declarations = facts.names[name]
        kinds = sorted({kind for kind, _ in declarations})
        if len(kinds) > 1:
            found.append(
                (
                    OBJECT_DUPLICATE,
                    f"{name} is declared as {' and '.join(kinds)}",
                )
            )
    return found


def _parent_findings(facts):
    """One finding per PIT parent the model cannot resolve.

    A satellite whose parent is not a hub or link of its own table is refused by
    :class:`acpgen.model.Model` at load time, so it is never reported here.
    """

    found = []
    for pit in facts.current.pits:
        if pit.hub and pit.hub not in facts.hubs:
            found.append(
                (
                    PARENT_UNKNOWN,
                    f"{pit.name} names missing hub {pit.hub}",
                )
            )
        for name in pit.satellites:
            if name not in facts.satellites:
                found.append(
                    (
                        PARENT_UNKNOWN,
                        f"{pit.name} names missing satellite {name}",
                    )
                )
    return found


def _column_findings(facts):
    """One finding per column the model refers to and the snapshot lacks."""

    found = []
    for table in facts.current.tables:
        seen = set()
        for column in table.referenced_columns():
            key = (table.name, str(column).upper())
            if key in seen:
                continue
            seen.add(key)
            if not facts.knows_column(table.name, column):
                found.append(
                    (
                        COLUMN_UNKNOWN,
                        f"{table.name}.{column} is not a column of the snapshot",
                    )
                )
    return found


def _business_key_findings(facts):
    """One finding per business key that differs across the sources of a hub."""

    found = []
    for hub_name in sorted(facts.hubs):
        declarations = facts.hubs[hub_name]
        if len(declarations) < 2:
            continue
        first_table, first_hub = declarations[0]
        for table_name, hub in declarations[1:]:
            if [str(item).upper() for item in hub.business_key] != [
                str(item).upper() for item in first_hub.business_key
            ]:
                found.append(
                    (
                        BK_INCONSISTENT,
                        f"{table_name}/{hub_name}: "
                        f"{_columns_text(hub.business_key)} vs "
                        f"{_columns_text(first_hub.business_key)}",
                    )
                )
                continue
            for column in hub.business_key:
                here = facts.type_of(table_name, column)
                there = facts.type_of(first_table, column)
                if here is None or there is None or here == there:
                    continue
                found.append(
                    (
                        BK_INCONSISTENT,
                        f"{table_name}/{hub_name}.{column}: {here} vs {there}",
                    )
                )
    return found


def findings_of(current, found):
    """Return the sorted ``(code, message)`` findings of one model."""

    facts = _Facts(current, found)
    items = []
    items.extend(_business_key_findings(facts))
    items.extend(_column_findings(facts))
    items.extend(_parent_findings(facts))
    items.extend(_duplicate_findings(facts))
    unique = sorted(set(items))
    return unique


def finding_line(code, message):
    """Return one pinned finding line: the token in the fixed column, then code."""

    room = presentation.MAX_LINE - presentation.TOKEN_WIDTH - 1 - len(code) - 2
    text = presentation.truncate(str(message), max(room, len(presentation.ELLIPSIS)))
    return presentation.finding_row(TOKEN, code, text)


def _summary(findings, current):
    """Return the single summary line of the command."""

    tables = len(current.tables)
    if not findings:
        hubs = sum(len(table.hubs) for table in current.tables)
        satellites = sum(len(table.satellites) for table in current.tables)
        return CONSISTENT.format(
            model=MODEL_FILE,
            tables=_plural(tables, "table"),
            hubs=_plural(hubs, "hub"),
            satellites=_plural(satellites, "satellite"),
            pits=_plural(len(current.pits), "pit"),
        )
    return f"{_plural(len(findings), 'finding')} in {_plural(tables, 'table')}."


def run_validate(args, workspace_root=None, log_path=None):
    """Run ``validate`` and return the exit code of section 5."""

    base = _workspace(workspace_root)
    logger = log.get_logger(bool(getattr(args, "verbose", False)), path=log_path)
    if not base.exists(MODEL_FILE):
        raise _fail("VALIDATE_MODEL_MISSING", f"{MODEL_FILE} is missing.")
    document = yaml_io.load(base.resolve(MODEL_FILE))
    current = model.Model.from_mapping(document)
    refused = sqlgen.refusals(current)
    if refused:
        code, message = refused[0]
        raise _fail(code, message)
    found = None
    try:
        found = snapshot.Snapshot.load(
            selection._snapshot_path(base, current.source.schema or None)
        )
    except errors.AcpgenError:
        found = None
    if found is None:
        logger.debug("validate: no metadata snapshot; skips the column checks")
    findings = findings_of(current, found)
    for code, message in findings:
        presentation.emit(finding_line(code, message))
    if not findings and found is None:
        presentation.emit(NO_SNAPSHOT)
    presentation.emit_summary(_summary(findings, current))
    return errors.EXIT_FAILURE if findings else errors.EXIT_OK
