"""``diff``: the drift between ``metadata/<schema>.json`` and ``acp_model.yaml``.

Section 8 of Part B keeps ``acp_model.yaml`` as the single source of truth for
generation and section 5 gives this command one job: report the gap between the
metadata snapshot and the model. The command **reads only** - it writes no file,
opens no connection, reads no credential and prints no timestamp - so its exit
status is the whole message: ``0`` clean, ``1`` drift, ``2`` misuse (argparse).

**The report (section 5.2 items 11 and 12).** Every finding is one line of the
fixed shape

    + OBJECT FIELD REASON

with the marker in column 1, the object in columns 3 to 38, the field in columns
40 to 49 and the reason phrase from column 51. That field order - *marker,
object, field, reason* - never changes inside a report, and
:func:`acpgen.presentation.drift` is the single renderer, so the widths live
here and the rule lives there. The marker says what kind of drift was found:

===========================  ==========================================
``+``                        the metadata holds it, the model does not
``-``                        the model names it, the metadata does not
``~``                        both hold it and they disagree
===========================  ==========================================

The exact mapping, for every object the model selects:

====================================================================  =======  ====================  ====================================
Drift                                                                  Marker   ``object``            ``field``
====================================================================  =======  ====================  ====================================
the selected table is not an object of the snapshot                    ``-``    ``<TABLE>``           ``table``
a column the model names is not a column of that snapshot object       ``-``    ``<TABLE>.<COLUMN>``  ``column``
a snapshot column the model names nowhere and that is not a CDC        ``+``    ``<TABLE>.<COLUMN>``  ``column``
technical column
a business-key, link or sub-sequence column the snapshot declares       ``~``    ``<TABLE>.<COLUMN>``  ``nullable``
nullable
a modelled column whose snapshot type the generator refuses            ``~``    ``<TABLE>.<COLUMN>``  ``data_type``
(``^[A-Z][A-Z0-9_]*(\\([0-9]+(,[0-9]+)?\\))?$``, the allowlist of
:mod:`acpgen.rules`)
====================================================================  =======  ====================  ====================================

A snapshot object that no table of the model names is a **selection choice** of
``select`` and is therefore not reported: ``diff`` reports what the model claims
against what the metadata holds, never the size of the source schema. A model
that holds no selected table has nothing to compare and is clean.

**Findings are sorted** by object, then field, then marker, so two runs print
the same bytes; the report ends with exactly one summary line
(``No drift.``, or ``Drift: <n>.``), and the exit status is returned
**after** the whole report is on stdout - a caller always has the full report
(plan decision OD-13 a).

**The console seam.** The frozen ``orchestration/backends.py`` (``run_acp``)
turns a non-zero exit into the step status ``failed`` and the line

    acpgen exited with code 1. Check for partial effects.

That status means *drift was found*, not that this command left anything behind:
``diff`` has no write path at all. `docs/tasks/L6.md` quotes the line and says
so.

``diff`` takes no option (the parser is frozen at task L0), so ``acpgen diff
--anything`` is argparse misuse: the verbatim ``usage:``/``acpgen: error:`` pair
and exit 2.
"""

import os
from dataclasses import dataclass

from . import errors, log, model, presentation, rules, snapshot, workspace

MODEL_FILE = model.MODEL_FILE
METADATA_DIR = "metadata"

MARKER_ADDED = "+"
MARKER_REMOVED = "-"
MARKER_CHANGED = "~"
MARKERS = (MARKER_ADDED, MARKER_REMOVED, MARKER_CHANGED)

FIELD_TABLE = "table"
FIELD_COLUMN = "column"
FIELD_NULLABLE = "nullable"
FIELD_DATA_TYPE = "data_type"

REASON_TABLE_MISSING = "not a snapshot table"
REASON_COLUMN_MISSING = "not a snapshot column"
REASON_COLUMN_UNMODELLED = "column is not modelled"
REASON_KEY_NULLABLE = "key column is nullable"
REASON_TYPE_REFUSED = "not an allowlisted type"

#: The fixed report columns of section 5.2 item 11 (marker, object, field,
#: reason), in display columns. One space separates two fields.
MARKER_WIDTH = 1
OBJECT_WIDTH = 36
FIELD_WIDTH = 10
REASON_WIDTH = (
    presentation.MAX_LINE
    - (MARKER_WIDTH + OBJECT_WIDTH + FIELD_WIDTH + 3)
)

CLEAN_STATE = "No drift."
SUMMARY = "Drift: {count}."


def _fail(code, message):
    """Return the coded config error of one refusal."""

    return errors.ConfigError(code, message)


@dataclass(frozen=True)
class Finding:
    """One drift line: the marker, the object, the field and the reason."""

    marker: str
    object: str
    field: str
    reason: str

    def ordering(self):
        """The deterministic sort key of one finding."""

        return (self.object, self.field, self.marker, self.reason)


def _workspace(value):
    """Return a :class:`acpgen.workspace.Workspace` for ``value`` (default: cwd)."""

    if isinstance(value, workspace.Workspace):
        return value
    return workspace.Workspace(os.getcwd() if value is None else value)


def _schema(current):
    """Return the allowlisted source schema name of the model."""

    name = str(current.source.schema or "").strip()
    if not name:
        raise _fail("DIFF_SCHEMA_MISSING", "source.schema is missing")
    return rules.reject(name, "source.schema")


def _selected(current):
    """Return the selected tables of the model, in document order."""

    return [table for table in current.tables if table.selected]


def _technical(current):
    """Return the upper-cased CDC technical columns of the model."""

    names = {current.cdc.change_ts_column, current.cdc.operation_column}
    names.update(current.cdc.excluded_from_hashdiff)
    return {str(name).upper() for name in names if str(name or "").strip()}


def _key_columns(table):
    """Return the columns the model uses as a key of one table, upper-cased."""

    names = set()
    for hub in table.hubs:
        names.update(str(name).upper() for name in hub.business_key)
    for link in table.links:
        for owner in link.hubs:
            names.update(str(name).upper() for name in owner.columns)
    for satellite in table.satellites:
        names.update(str(name).upper() for name in satellite.subsequence)
    return names


def _type_allowed(data_type):
    """True when the generator accepts one snapshot data type verbatim."""

    text = str(data_type or "").upper().strip()
    if not text:
        return False
    head, _, tail = text.partition("(")
    if not rules.IDENTIFIER_RE.match(head):
        return False
    if not tail:
        return True
    return tail.endswith(")") and all(
        part.isdigit() for part in tail[:-1].split(",")
    )


def _findings_of_table(current, table, found, technical):
    """Return the findings of one selected table and its snapshot object."""

    findings = []
    obj = found.find(table.name)
    if obj is None:
        findings.append(
            Finding(
                marker=MARKER_REMOVED,
                object=table.name,
                field=FIELD_TABLE,
                reason=REASON_TABLE_MISSING,
            )
        )
        return findings
    columns = {str(column.name).upper(): column for column in obj.columns}
    used = {str(name).upper() for name in table.referenced_columns()}
    keys = _key_columns(table)
    for name in sorted(used):
        column = columns.get(name)
        path = f"{table.name}.{name}"
        if column is None:
            findings.append(
                Finding(
                    marker=MARKER_REMOVED,
                    object=path,
                    field=FIELD_COLUMN,
                    reason=REASON_COLUMN_MISSING,
                )
            )
            continue
        if name in keys and bool(column.nullable):
            findings.append(
                Finding(
                    marker=MARKER_CHANGED,
                    object=path,
                    field=FIELD_NULLABLE,
                    reason=REASON_KEY_NULLABLE,
                )
            )
        if not _type_allowed(column.data_type):
            findings.append(
                Finding(
                    marker=MARKER_CHANGED,
                    object=path,
                    field=FIELD_DATA_TYPE,
                    reason=REASON_TYPE_REFUSED,
                )
            )
    for name in sorted(columns):
        if name in used or name in technical:
            continue
        findings.append(
            Finding(
                marker=MARKER_ADDED,
                object=f"{table.name}.{name}",
                field=FIELD_COLUMN,
                reason=REASON_COLUMN_UNMODELLED,
            )
        )
    return findings


def drift(current, found):
    """Return the :class:`Finding` list of one model against one snapshot."""

    technical = _technical(current)
    findings = []
    for table in _selected(current):
        findings.extend(_findings_of_table(current, table, found, technical))
    return tuple(sorted(findings, key=lambda item: item.ordering()))


def line(finding):
    """Return one drift line of the fixed shape of section 5.2 item 11."""

    obj = presentation.truncate(finding.object, OBJECT_WIDTH)
    field = presentation.truncate(finding.field, FIELD_WIDTH)
    reason = presentation.truncate(finding.reason, REASON_WIDTH)
    return presentation.drift(
        finding.marker,
        obj.ljust(OBJECT_WIDTH),
        field.ljust(FIELD_WIDTH),
        reason,
    )


def report_lines(findings):
    """Return the report lines of one finding list, in the pinned order."""

    return [line(finding) for finding in findings]


def drift_summary(count):
    """Return the single deterministic summary line of a drift report."""

    return SUMMARY.format(count=count)


def _snapshot(base, current, logger=None):
    """Return the metadata snapshot of the model's source schema, or refuse."""

    schema = _schema(current)
    relative = f"{METADATA_DIR}/{schema}.json"
    path = base.resolve(relative)
    if not path.is_file():
        raise _fail(
            "DIFF_SNAPSHOT_MISSING",
            f"{relative} is missing; run acpgen discover first",
        )
    found = snapshot.Snapshot.load(path)
    if found.schema != schema:
        raise _fail(
            "DIFF_SNAPSHOT_SCHEMA",
            f"{relative} holds schema {found.schema}, not {schema}",
        )
    if logger is not None:
        logger.debug("diff schema: %s", schema)
    return found


def run_diff(args, workspace_root=None, log_path=None):
    """Run ``diff``: print the full report, then return the exit code.

    The report is complete on stdout **before** the exit status is returned, so
    a drift run always prints every finding (plan decision OD-13 a).
    """

    base = _workspace(workspace_root)
    # A quiet `diff` writes nothing at all - not `out/`, not `acpgen.log`:
    # the log file is opened only when the operator asks for diagnostics.
    logger = None
    if bool(getattr(args, "verbose", False)):
        logger = log.get_logger(True, path=log_path)
    model_path = base.resolve(MODEL_FILE)
    if not model_path.is_file():
        raise _fail(
            "DIFF_MODEL_MISSING", f"{MODEL_FILE} is missing; run acpgen select first"
        )
    current = model.load_model(model_path)
    found = _snapshot(base, current, logger)
    findings = drift(current, found)
    if not findings:
        presentation.emit_summary(CLEAN_STATE)
        return errors.EXIT_OK
    for text in report_lines(findings):
        presentation.emit(text)
    presentation.emit_summary(drift_summary(len(findings)))
    return errors.EXIT_FAILURE
