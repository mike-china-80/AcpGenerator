"""The declared flow of consultation and decision (`R-OG-63`).

The flow is declared once, as the table of ``docs/team-workflow.md`` under the heading
:data:`SECTION`. This module reads that table and nothing else: no phase, no role and no link is
written in the code, so a row added to the table appears on the map (`R-OG-63.2`). The only things
the code fixes are the words a link may be (:data:`KINDS`, each drawn by a word and a shape) and the
two ends that are not a profile (:data:`ENDS`).

A table that names a role no profile or end carries, that leaves a role of ``agents/`` out, or that
holds a row of another shape is refused with one sentence (:class:`FlowError`), so a plant naming an
unknown role reddens a check (`R-OG-63.1`).
"""

import re
from pathlib import Path

from .state import WorkflowError

SECTION = "## Flow of consultation and decision"
WORKFLOW_DOC = Path("docs") / "team-workflow.md"
PROFILES_DIR = "agents"

#: The words a link may be. The map gives each a shape as well as a colour.
KINDS = ("consults", "assigns", "answers", "approves", "rejects back")
#: The two ends that are not a profile of ``agents/``: the primary thread and the user.
ENDS = ("primary", "operator")
COLUMNS = ("Phase", "From", "To", "Kind", "Source")

REFUSAL_NO_SECTION = "The workflow document holds no flow table, so there is no map to draw."
REFUSAL_SHAPE = "A row of the flow table does not have its five cells."
REFUSAL_KIND = "A row of the flow table names a kind of link the map does not know."


class FlowError(WorkflowError):
    """The declared flow cannot be read; the message is one fixed sentence plus a name."""


def profile_ids(workspace):
    """The role ids: the stems of the profiles in ``agents/``."""

    folder = Path(workspace) / PROFILES_DIR
    return sorted(path.stem for path in folder.glob("*.md")) if folder.is_dir() else []


def _cells(line):
    return [cell.strip().strip("`").strip() for cell in line.strip().strip("|").split("|")]


def table_lines(text):
    """The rows of the first table under :data:`SECTION`, header and rule excluded."""

    inside, rows = False, []
    for line in text.splitlines():
        if line.strip() == SECTION:
            inside = True
            continue
        if inside and line.startswith("## "):
            break
        if inside and line.lstrip().startswith("|"):
            rows.append(line)
    if len(rows) < 3:
        raise FlowError(REFUSAL_NO_SECTION)
    if tuple(_cells(rows[0])) != COLUMNS:
        raise FlowError(REFUSAL_SHAPE)
    return rows[2:]


def parse(text, roles):
    """The flow as data: ``{"phases", "roles", "rows"}``, or a :class:`FlowError`.

    ``phases`` and ``roles`` are in the order the table first names them, so the map reads the
    table's own order. Every row carries its ``n`` (one-based position), ``phase``, ``from``,
    ``to``, ``kind`` and ``source``.
    """

    known = set(roles) | set(ENDS)
    rows, phases, seen = [], [], []
    for number, line in enumerate(table_lines(text), 1):
        cells = _cells(line)
        if len(cells) != len(COLUMNS) or not all(cells[:4]):
            raise FlowError(REFUSAL_SHAPE)
        phase, origin, target, kind, source = cells
        if kind not in KINDS:
            raise FlowError(REFUSAL_KIND)
        for end in (origin, target):
            if end not in known:
                raise FlowError(f"The flow table names a role that is not a profile: {end}.")
            if end not in seen:
                seen.append(end)
        if origin == target:
            raise FlowError(f"The flow table links a role to itself: {origin}.")
        if phase not in phases:
            phases.append(phase)
        rows.append({"n": number, "phase": phase, "from": origin, "to": target,
                     "kind": kind, "source": source})
    missing = sorted(set(roles) - set(seen))
    if missing:
        raise FlowError("The flow table leaves out a role of agents/: " + ", ".join(missing) + ".")
    return {"phases": phases, "roles": seen, "rows": rows}


def load(workspace):
    """The declared flow of ``workspace``, read from its workflow document."""

    path = Path(workspace) / WORKFLOW_DOC
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        raise FlowError(REFUSAL_NO_SECTION) from None
    return parse(text, profile_ids(workspace))


def sentence(row):
    """One row as one line of words: ``implement: team_lead assigns developer``."""

    return f"{row['phase']}: {row['from']} {row['kind']} {row['to']}"
