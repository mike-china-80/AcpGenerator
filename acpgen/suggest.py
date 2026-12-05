"""Suggestion scoring, the single write path and the interactive menu (Part B 9).

Four things live here, in the order section 9 states them:

- :class:`ScoreWeights`, the **one** table of numbers of section 9.2, with
  :func:`max_score` deriving the maximum positive weight sum from it. Nothing
  else in the package holds a score constant, so changing a weight changes the
  scores, the bands and the denominators together;
- :func:`suggest`, the proposal builder of sections 9.1 to 9.6, returning
  :class:`Proposal` records in the processing order: business keys and hubs
  across every selected object first, then links, then satellites (standard,
  multi-active, effectivity, record tracking), then the PIT of a hub with two
  satellites or more, then the Bridge of a chain of two consecutive links or
  more (section 9.3, task L6);
- :func:`commit`, the **only** function of the application that applies a
  decision to ``acp_model.yaml``. It reads the document through
  :mod:`acpgen.yaml_io` (so comments, key order and quoting survive), refuses an
  entry whose ``origin`` is ``user``, re-validates the document against
  :mod:`acpgen.model` and writes it atomically;
- :func:`review`, the interactive menu of section 9.7, driven by an injected
  ``answers`` iterator so the six choices are testable in-process (plan decision
  PD-1: there is no scripted-input CLI option and no CLI option is added here).

Bands are fractions of the maximum positive weight sum: ``>= 0.70`` high,
``>= 0.40`` medium, below that low. The fraction is computed exactly (as a
:class:`fractions.Fraction` of the two-decimal values) before it reaches
:func:`acpgen.presentation.band`, so the two edges are inclusive even when the
division is not exact in binary floating point.

Determinism: tables are processed in the order of ``acpgen_model.yaml``, columns
in ``position`` order, candidate key sets in a fixed order, and every tie is
broken on a name, so two runs on the same inputs return the same proposals and
write the same bytes. No timestamp, no clock, no randomness.

Scoring rules this module adds to section 9.2 (documented because section 9.2
lists signals, not arithmetic):

- a candidate business key is scored as the cumulative sum of its columns'
  signals, so the highest-scoring *combination* wins (section 9.2);
- a candidate set that contains a ``LINE_NO``/``SEQ``/``RANK``/``TYPE``-like
  column keeps that column as the proposed **sub-sequence** and scores the whole
  set (section 9.3, multi-active row);
- a satellite inherits its parent's classification confidence and says so in its
  one signal, because section 9.5 makes a satellite's columns - not its
  confidence - the thing it adds;
- a link proposed only because a column matches another hub's business key
  (section 9.4) is scored with that column's score clamped into the reduced band
  ``0.40`` to ``0.60``;
- a PIT inherits the hub's confidence and names the satellite count that
  triggered it (section 9.3, last but one row);
- ``tables[].confidence`` is the primary proposal's score expressed as the
  fraction of the maximum, rounded to two decimals.
"""

import math
import os
import sys
from dataclasses import dataclass, field
from fractions import Fraction
from pathlib import Path

from . import errors, log, model, presentation, selection, snapshot, workspace, yaml_io

MODEL_FILE = model.MODEL_FILE

#: The maximum positive weight sum used as the score denominator (1.35 with the
#: default table: 0.50 + 0.35 + 0.15 + 0.05 + 0.30).
SIGNAL_FIELDS = (
    "transposed_pk",
    "transposed_uk",
    "name_pattern",
    "not_null",
    "profiling_unique",
    "technical_penalty",
)

LABEL_PK = "base table PK"
LABEL_UK = "unique index"
LABEL_PATTERN = "name matches"
LABEL_NOT_NULL = "NOT NULL column"
LABEL_PROFILING = "profiling uniqueness"
LABEL_TECHNICAL = "CDC technical column"

OBJECT_HUB = "hub"
OBJECT_LINK = "link"
OBJECT_SATELLITE = "satellite"
OBJECT_PIT = "pit"
#: Task L6 appends the Bridge kind of section 9.3, last in the processing order.
OBJECT_BRIDGE = "bridge"
OBJECT_KINDS = (
    OBJECT_HUB,
    OBJECT_LINK,
    OBJECT_SATELLITE,
    OBJECT_PIT,
    OBJECT_BRIDGE,
)

#: The processing order of section 9.6: business keys and hubs, then links, then
#: satellites, then PIT and Bridge. Sorting on it is stable, so the document
#: order of the source objects survives inside one phase.
PHASE_RANK = {
    OBJECT_HUB: 0,
    OBJECT_LINK: 1,
    OBJECT_SATELLITE: 2,
    OBJECT_PIT: 3,
    OBJECT_BRIDGE: 4,
}

CLASSIFICATION_HUB = "own BK with attributes"
CLASSIFICATION_HUB_WEAK = "own BK, uniqueness unconfirmed"
CLASSIFICATION_LINK_ONLY_FK = "BK made only of FKs"
CLASSIFICATION_LINK_ENTITY_FK = "FK to another entity"
CLASSIFICATION_LINK_MATCHING = "column matches another hub BK"
CLASSIFICATION_MULTI_ACTIVE = "BK plus sub-sequence unique"
CLASSIFICATION_SMALL_TABLE = "small code table"
CLASSIFICATION_STANDARD_SAT = "standard satellite"
CLASSIFICATION_MULTI_ACTIVE_SAT = "multi-active satellite"
CLASSIFICATION_EFFECTIVITY_SAT = "effectivity satellite"
CLASSIFICATION_RECORD_TRACKING_SAT = "record-tracking satellite"
CLASSIFICATION_PIT = "hub with two satellites or more"
#: Task L6, section 9.3 last row: reported with a low score and never written by
#: a suggestion, so the classification says so in words (section 5.2 item 14).
CLASSIFICATION_BRIDGE = "consecutive link chain (disabled by default)"

BK_NAME_SUFFIXES = ("_NO", "_NR", "_CODE", "_KEY", "_ID")
BK_NAME_EXACT = ("ID",)
SURROGATE_SUFFIXES = ("_SEQ", "_SEQNO", "_SEQ_NO", "_SID")
SURROGATE_EXACT = ("ROWID", "ROW_ID")
SUBSEQUENCE_SUFFIXES = (
    "LINE_NO",
    "LINE_NR",
    "LINE_NUM",
    "LINE_ID",
    "_SEQ",
    "_SEQ_NO",
    "_SEQ_NR",
    "_RANK",
    "_TYPE",
    "_SUB_NO",
)
SUBSEQUENCE_EXACT = ("SEQ", "SEQ_NO", "SEQ_NR", "RANK", "TYPE", "LINE_NO", "LINE_NR")

SMALL_TABLE_ROWS = 500
SMALL_TABLE_MIN_COLUMNS = 2
SMALL_TABLE_MAX_COLUMNS = 4
FEW_ATTRIBUTES = 2
MAX_ALTERNATIVES = 3
MAX_PROMPTS = 3
POSTPONE_LIMIT = 1

KIND_WIDTH = 11
NAME_WIDTH = 24
LABEL_WIDTH = 33
ALTERNATIVE_LABEL_WIDTH = 21

EMPTY_STATE = "No selected table."
PROTECTED_LINE = "  origin user, kept."
ACCEPTED_LINE = "  accepted"
EDIT_LINE = "  accepted, origin user"
SKIPPED_LINE = "  skipped"
POSTPONED_LINE = "  postponed"

ACCEPT = "accept"
EDIT_BK = "edit_bk"
EDIT_CLASSIFICATION = "edit_classification"
EDIT_SATELLITES = "edit_satellites"
SKIP = "skip"
POSTPONE = "postpone"
WRITE_ACTIONS = (ACCEPT, EDIT_BK, EDIT_CLASSIFICATION, EDIT_SATELLITES)
CHOICES = (
    (ACCEPT, "Accept"),
    (EDIT_BK, "Edit BK"),
    (EDIT_CLASSIFICATION, "Edit classification"),
    (EDIT_SATELLITES, "Edit satellites"),
    (SKIP, "Skip view"),
    (POSTPONE, "Postpone"),
)
MENU_LINES = (
    "  [1] Accept   [2] Edit BK   [3] Edit classification",
    "  [4] Edit satellites   [5] Skip view   [6] Postpone",
)
CHOICE_PROMPT = "  choice [1-6]:"
BK_PROMPT = "  business key columns, comma separated:"
CLASSIFICATION_PROMPT = "  classification (standard, multi_active, effectivity,"
CLASSIFICATION_PROMPT_2 = "  record_tracking, none):"
SATELLITES_PROMPT = "  satellite columns, comma separated (- for none):"
INVALID_CHOICE = "  not a choice; try 1-6"
INVALID_ANSWER = "  not a valid answer; try again"
NO_SATELLITE = "  no satellite to edit; choose again"
EDITED_CLASSIFICATIONS = (
    model.SATELLITE_STANDARD,
    model.SATELLITE_MULTI_ACTIVE,
    model.SATELLITE_EFFECTIVITY,
    model.SATELLITE_RECORD_TRACKING,
    "none",
)


def _fail(code, message):
    """Return the coded model error of one suggestion failure."""

    return errors.ModelError(code, message)


def _round(value):
    """Round a score to six decimals, so sums compare and print identically."""

    return float(round(float(value), 6))


@dataclass(frozen=True)
class ScoreWeights:
    """The single source of every score number of section 9.2."""

    transposed_pk: float = 0.50
    transposed_uk: float = 0.35
    name_pattern: float = 0.15
    not_null: float = 0.05
    profiling_unique: float = 0.30
    technical_penalty: float = -0.50
    link_floor: float = 0.40
    link_ceiling: float = 0.60


DEFAULT_SCORE_WEIGHTS = ScoreWeights()


def max_score(weights=DEFAULT_SCORE_WEIGHTS):
    """Return the maximum positive weight sum of ``weights`` (``1.35`` by default)."""

    return _round(sum(max(0.0, float(getattr(weights, name))) for name in SIGNAL_FIELDS))


def _fraction(score, maximum):
    """Return ``score / maximum`` exactly, from the two-decimal values."""

    top = Fraction(str(_round(score)))
    bottom = Fraction(str(_round(maximum)))
    if bottom <= 0:
        raise errors.PresentationError(
            "SUGGEST_SCORE_MAXIMUM", "the score maximum must be positive"
        )
    return top / bottom


def band_for(score, maximum):
    """Return ``high`` (>= 0.70), ``medium`` (>= 0.40) or ``low`` for a score."""

    return presentation.band(float(_fraction(score, maximum)))


def confidence_of(score, maximum):
    """Return the ``tables[].confidence`` value: the fraction, two decimals."""

    return round(float(_fraction(score, maximum)), 2)


def name_pattern_of(name):
    """Return the business-key name pattern of ``name``, or ``None``."""

    text = str(name or "").upper()
    if text in BK_NAME_EXACT:
        return text
    for suffix in BK_NAME_SUFFIXES:
        if text.endswith(suffix):
            return "*" + suffix
    return None


def entity_of(name):
    """Return the entity name a key column names: ``ORDER_NO`` -> ``ORDER``."""

    text = str(name or "").upper()
    for suffix in BK_NAME_SUFFIXES:
        if text.endswith(suffix) and len(text) > len(suffix):
            return text[: -len(suffix)]
    return text


def is_subsequence_like(name):
    """True when ``name`` looks like the ``LINE_NO``-family sub-sequence column."""

    text = str(name or "").upper()
    if text in SUBSEQUENCE_EXACT:
        return True
    return any(text.endswith(suffix) for suffix in SUBSEQUENCE_SUFFIXES)


def is_surrogate(name):
    """True when ``name`` is a known technical surrogate (``ROWID``, ``*_SEQ``)."""

    text = str(name or "").upper()
    if text in SURROGATE_EXACT:
        return True
    return any(text.endswith(suffix) for suffix in SURROGATE_SUFFIXES)


def _normalized_type(value):
    return " ".join(str(value or "").upper().split())


def _base_name(name):
    """Return the object name without its trailing ``_V``."""

    text = str(name or "").upper()
    return text[:-2] if text.endswith("_V") and len(text) > 2 else text


def cdc_columns(cdc):
    """Return the upper-cased CDC technical column names of a model ``cdc`` block."""

    names = {cdc.change_ts_column, cdc.operation_column}
    names.update(cdc.excluded_from_hashdiff)
    return frozenset(str(name).upper() for name in names if str(name or "").strip())


def _signal_rank(label):
    """Return the fixed display order of one signal label."""

    if label == LABEL_PK:
        return 0
    if label == LABEL_UK:
        return 1
    if str(label).startswith(LABEL_PATTERN):
        return 2
    if label == LABEL_NOT_NULL:
        return 3
    if label == LABEL_PROFILING:
        return 4
    if label == LABEL_TECHNICAL:
        return 5
    return 6


def merge_signals(pairs):
    """Sum equal labels and return the pairs in the fixed signal order."""

    totals = {}
    for label, weight in pairs:
        totals[label] = _round(totals.get(label, 0.0) + float(weight))
    return tuple(
        (label, totals[label])
        for label in sorted(totals, key=lambda item: (_signal_rank(item), item))
    )


@dataclass(frozen=True)
class Proposal:
    """One scored proposal, the shape of the plan's "Suggestion result" row."""

    table: str
    object_kind: str
    classification: str
    score: float
    max_score: float
    band: str
    signals: tuple = ()
    alternatives: tuple = ()
    payload: dict = field(default_factory=dict)

    def __post_init__(self):
        if self.object_kind not in OBJECT_KINDS:
            raise _fail(
                "SUGGEST_OBJECT_KIND",
                f"proposal of {self.table} has an unknown object kind: {self.object_kind}",
            )
        object.__setattr__(self, "score", _round(self.score))
        object.__setattr__(self, "max_score", _round(self.max_score))
        object.__setattr__(self, "signals", tuple(tuple(item) for item in self.signals))
        object.__setattr__(
            self, "alternatives", tuple(tuple(item) for item in self.alternatives)
        )

    def object_name(self):
        """Return the name of the single Data Vault object this proposal carries."""

        for key in ("hubs", "links", "satellites", "pits", "bridges"):
            for item in self.payload.get(key) or ():
                return str(item.get("name") or "")
        return ""

    def to_mapping(self):
        """Return a plain mapping of this proposal (used to compare two runs)."""

        return {
            "table": self.table,
            "object_kind": self.object_kind,
            "classification": self.classification,
            "score": self.score,
            "max_score": self.max_score,
            "band": self.band,
            "signals": [list(item) for item in self.signals],
            "alternatives": [list(item) for item in self.alternatives],
            "payload": self.payload,
        }


@dataclass(frozen=True)
class KeyCandidate:
    """One scored candidate business key: its columns, sub-sequence and score."""

    columns: tuple
    subsequence: tuple
    members: tuple
    score: float
    signals: tuple

    def label(self):
        """Return the ``A+B`` label of the candidate, sub-sequence included."""

        return "+".join(self.members)


def column_signals(column, weights, pk_columns, uk_columns, cdc_names, profiling=None):
    """Return ``(score, signals)`` of one column, per the table of section 9.2."""

    name = str(column.name).upper()
    pairs = []
    if name in pk_columns:
        pairs.append((LABEL_PK, weights.transposed_pk))
    if name in uk_columns:
        pairs.append((LABEL_UK, weights.transposed_uk))
    pattern = name_pattern_of(name)
    if pattern:
        pairs.append((f"{LABEL_PATTERN} {pattern}", weights.name_pattern))
    if not column.nullable:
        pairs.append((LABEL_NOT_NULL, weights.not_null))
    if profiling is not None and profiling.get(name):
        pairs.append((LABEL_PROFILING, weights.profiling_unique))
    if name in cdc_names or is_surrogate(name):
        pairs.append((LABEL_TECHNICAL, weights.technical_penalty))
    return _round(sum(weight for _, weight in pairs)), tuple(pairs)


def key_candidates(obj, cdc, weights=DEFAULT_SCORE_WEIGHTS, profiling=None):
    """Return the scored business-key candidates of one object, best first."""

    cdc_names = cdc_columns(cdc)
    columns = list(obj.columns)
    by_name = {str(column.name).upper(): column for column in columns}
    pk_columns = set()
    uk_columns = set()
    sets = []
    for constraint in obj.constraints:
        names = tuple(str(item).upper() for item in constraint.columns)
        if constraint.kind == snapshot.CONSTRAINT_PK:
            pk_columns.update(names)
            sets.append(names)
        elif constraint.kind == snapshot.CONSTRAINT_UK:
            uk_columns.update(names)
            sets.append(names)
    for index in obj.unique_indexes:
        names = tuple(str(item).upper() for item in index.columns)
        uk_columns.update(names)
        sets.append(names)
    for column in columns:
        sets.append((str(column.name).upper(),))
    seen = set()
    candidates = []
    for names in sets:
        members = tuple(name for name in names if name in by_name)
        if not members:
            continue
        key = frozenset(members)
        if key in seen:
            continue
        seen.add(key)
        subsequence = tuple(name for name in members if is_subsequence_like(name))
        if subsequence and len(subsequence) < len(members):
            kept = tuple(name for name in members if name not in subsequence)
        else:
            kept = members
            subsequence = ()
        pairs = []
        total = 0.0
        for name in members:
            score, signals = column_signals(
                by_name[name], weights, pk_columns, uk_columns, cdc_names, profiling
            )
            total += score
            pairs.extend(signals)
        candidates.append(
            KeyCandidate(
                columns=kept,
                subsequence=subsequence,
                members=members,
                score=_round(total),
                signals=merge_signals(pairs),
            )
        )
    candidates.sort(key=lambda item: (-item.score, len(item.members), item.members))
    return candidates


def _unique_sets(obj):
    """Return the frozensets of columns the source declares unique."""

    found = set()
    for constraint in obj.constraints:
        if constraint.kind in (snapshot.CONSTRAINT_PK, snapshot.CONSTRAINT_UK):
            found.add(frozenset(str(item).upper() for item in constraint.columns))
    for index in obj.unique_indexes:
        found.add(frozenset(str(item).upper() for item in index.columns))
    return found


def _foreign_keys(obj):
    """Return the ``column -> referenced table`` mapping of one object's FKs."""

    found = {}
    for constraint in obj.constraints:
        if constraint.kind != snapshot.CONSTRAINT_FK:
            continue
        target = str(constraint.ref_table or "").upper()
        for name in constraint.columns:
            found.setdefault(str(name).upper(), target)
    return found


def _technical(name, cdc_names):
    return name in cdc_names or is_surrogate(name)


def _object_prefixes(conventions):
    """Return the naming prefixes of the model, with the section 8 defaults."""

    prefixes = dict(model.DEFAULT_PREFIXES)
    for key, value in dict(conventions.prefixes or {}).items():
        prefixes[str(key)] = str(value)
    return prefixes


def _prefix(prefixes, key):
    return str(prefixes.get(key) or model.DEFAULT_PREFIXES[key])


@dataclass(frozen=True)
class _Context:
    """Everything the classifier needs, without the ``model`` name shadowing."""

    weights: ScoreWeights
    maximum: float
    cdc: object
    cdc_names: frozenset
    prefixes: dict
    profiling: object
    hub_index: dict


@dataclass(frozen=True)
class _Primary:
    """The primary classification of one object: kind, names and key facts."""

    kind: str
    classification: str
    candidate: KeyCandidate
    participants: tuple
    signals: tuple
    score: float


def _hub_name(prefixes, entity):
    return _prefix(prefixes, "hub") + str(entity).upper()


def _link_name(prefixes, table):
    return _prefix(prefixes, "link") + _base_name(table)


def _satellite_name(prefixes, kind, table):
    return _prefix(prefixes, kind) + _base_name(table)


def _pit_name(prefixes, hub):
    hub_prefix = _prefix(prefixes, "hub")
    text = str(hub)
    if text.upper().startswith(hub_prefix.upper()):
        text = text[len(hub_prefix):]
    return _prefix(prefixes, "pit") + text.upper()


def _attributes(obj, candidate, foreign, cdc_names):
    """Return the descriptive columns of section 9.5, in position order."""

    excluded = set(candidate.columns) | set(candidate.subsequence)
    return [
        str(column.name)
        for column in obj.columns
        if str(column.name).upper() not in excluded
        and str(column.name).upper() not in cdc_names
        and not is_surrogate(str(column.name).upper())
        and str(column.name).upper() not in foreign
    ]


def _modelled_columns(obj, cdc_names):
    return [
        column
        for column in obj.columns
        if not _technical(str(column.name).upper(), cdc_names)
    ]


def _own_hub(context, candidate):
    """Return the hub name of the candidate's own key columns."""

    for name in candidate.columns:
        entity = entity_of(name)
        if entity and entity != name.upper():
            return _hub_name(context.prefixes, entity)
    return _hub_name(context.prefixes, candidate.columns[0])


def _participants(context, obj, candidate, foreign):
    """Return the link participants: the key's own entity plus every FK column.

    Columns are read in source order, so the participant list is deterministic;
    several columns of one hub merge into one participant.
    """

    merged = {}
    order = []
    for column in obj.columns:
        name = str(column.name).upper()
        if name in candidate.subsequence:
            continue
        target = foreign.get(name)
        if name in candidate.columns:
            hub = (
                _hub_name(context.prefixes, target)
                if target
                else _hub_name(context.prefixes, entity_of(name))
            )
        elif target:
            hub = _hub_name(context.prefixes, target)
        else:
            continue
        if hub not in merged:
            merged[hub] = {"hub": hub, "columns": []}
            order.append(hub)
        merged[hub]["columns"].append(str(column.name))
    return tuple(merged[hub] for hub in order)


def _exists_deletes(context, obj):
    """True when the object carries the CDC operation column with delete values."""

    if not list(getattr(context.cdc, "delete_values") or ()):
        return False
    operation = str(getattr(context.cdc, "operation_column", "") or "").upper()
    if not operation:
        return False
    return any(str(column.name).upper() == operation for column in obj.columns)


def _classify(context, obj, candidate, foreign):
    """Return the :class:`_Primary` of one object, per the table of section 9.3."""

    modelled = _modelled_columns(obj, context.cdc_names)
    unique = _unique_sets(obj)
    key_fk = [name for name in candidate.columns if name in foreign]
    key_own = [name for name in candidate.columns if name not in foreign]
    outside = sorted(name for name in foreign if name not in candidate.members)
    sequence_unique = bool(candidate.subsequence) and frozenset(
        candidate.members
    ) in unique
    if (
        obj.row_count is not None
        and obj.row_count <= SMALL_TABLE_ROWS
        and SMALL_TABLE_MIN_COLUMNS <= len(modelled) <= SMALL_TABLE_MAX_COLUMNS
    ):
        return _Primary(
            kind=OBJECT_HUB,
            classification=CLASSIFICATION_SMALL_TABLE,
            candidate=candidate,
            participants=(),
            signals=candidate.signals,
            score=candidate.score,
        )
    if key_fk and not key_own:
        return _Primary(
            kind=OBJECT_LINK,
            classification=CLASSIFICATION_LINK_ONLY_FK,
            candidate=candidate,
            participants=_participants(context, obj, candidate, foreign),
            signals=candidate.signals,
            score=candidate.score,
        )
    if outside:
        return _Primary(
            kind=OBJECT_LINK,
            classification=CLASSIFICATION_LINK_ENTITY_FK,
            candidate=candidate,
            participants=_participants(context, obj, candidate, foreign),
            signals=candidate.signals,
            score=candidate.score,
        )
    if frozenset(candidate.columns) in unique:
        return _Primary(
            kind=OBJECT_HUB,
            classification=CLASSIFICATION_HUB,
            candidate=candidate,
            participants=(),
            signals=candidate.signals,
            score=candidate.score,
        )
    if sequence_unique:
        return _Primary(
            kind=OBJECT_HUB,
            classification=CLASSIFICATION_MULTI_ACTIVE,
            candidate=candidate,
            participants=(),
            signals=candidate.signals,
            score=candidate.score,
        )
    return _Primary(
        kind=OBJECT_HUB,
        classification=CLASSIFICATION_HUB_WEAK,
        candidate=candidate,
        participants=(),
        signals=candidate.signals,
        score=candidate.score,
    )


def _matching_hub(context, obj, candidate, foreign):
    """Return ``(column, hub)`` of the section 9.4 signal, or ``None``."""

    excluded = set(candidate.members) | set(foreign)
    for column in obj.columns:
        name = str(column.name).upper()
        if name in excluded or _technical(name, context.cdc_names):
            continue
        hub = context.hub_index.get((name, _normalized_type(column.data_type)))
        if hub:
            return str(column.name), column, hub
    return None


def _reduced_link_score(context, column):
    """Clamp a matched column's score into the reduced link band (9.4)."""

    score, _ = column_signals(
        column, context.weights, frozenset(), frozenset(), context.cdc_names
    )
    return _round(
        min(
            float(context.weights.link_ceiling),
            max(float(context.weights.link_floor), score),
        )
    )


def _satellite_payload(context, obj, table, parent, kind, subsequence, columns):
    return {
        "name": _satellite_name(context.prefixes, kind, table),
        "parent": parent,
        "type": _satellite_type(kind),
        "subsequence": list(subsequence),
        "columns": list(columns),
    }


def _satellite_type(kind):
    return {
        "sat": model.SATELLITE_STANDARD,
        "msat": model.SATELLITE_MULTI_ACTIVE,
        "esat": model.SATELLITE_EFFECTIVITY,
        "rtsat": model.SATELLITE_RECORD_TRACKING,
    }[kind]


def _satellite_classification(kind):
    return {
        "sat": CLASSIFICATION_STANDARD_SAT,
        "msat": CLASSIFICATION_MULTI_ACTIVE_SAT,
        "esat": CLASSIFICATION_EFFECTIVITY_SAT,
        "rtsat": CLASSIFICATION_RECORD_TRACKING_SAT,
    }[kind]


def _satellite_proposal(context, table, parent_name, kind, score, satellite):
    """Return one satellite :class:`Proposal` inherited from its parent."""

    value = _round(score)
    return Proposal(
        table=table,
        object_kind=OBJECT_SATELLITE,
        classification=_satellite_classification(kind),
        score=value,
        max_score=context.maximum,
        band=band_for(value, context.maximum),
        signals=((f"from {parent_name}", value),),
        alternatives=(),
        payload={"satellites": [dict(satellite)]},
    )


def _satellites_of(context, obj, table, parent_name, primary, attributes):
    """Return the satellite payloads of one object, per sections 9.3 and 9.5."""

    found = []
    candidate = primary.candidate
    if primary.kind == OBJECT_LINK:
        entry = _satellite_payload(
            context, obj, table, parent_name, "esat", (), ()
        )
        found.append(("esat", entry))
    if candidate.subsequence:
        entry = _satellite_payload(
            context,
            obj,
            table,
            parent_name,
            "msat",
            candidate.subsequence,
            attributes,
        )
        found.append(("msat", entry))
    elif attributes:
        entry = _satellite_payload(
            context, obj, table, parent_name, "sat", (), attributes
        )
        found.append(("sat", entry))
    if _exists_deletes(context, obj):
        found.append(
            (
                "rtsat",
                _satellite_payload(context, obj, table, parent_name, "rtsat", (), ()),
            )
        )
    return found


def _proposals_for(context, obj, primary, attributes, table):
    """Return the proposals of one object, in processing order."""

    candidate = primary.candidate
    proposals = []
    hub_name = None
    link_name = None
    if primary.kind == OBJECT_HUB:
        hub_name = _own_hub(context, candidate)
        proposals.append(
            Proposal(
                table=table,
                object_kind=OBJECT_HUB,
                classification=primary.classification,
                score=primary.score,
                max_score=context.maximum,
                band=band_for(primary.score, context.maximum),
                signals=primary.signals,
                alternatives=_alternatives(obj, context, candidate),
                payload={
                    "hubs": [
                        {"name": hub_name, "business_key": list(candidate.columns)}
                    ]
                },
            )
        )
    else:
        link_name = _link_name(context.prefixes, table)
        proposals.append(
            Proposal(
                table=table,
                object_kind=OBJECT_LINK,
                classification=primary.classification,
                score=primary.score,
                max_score=context.maximum,
                band=band_for(primary.score, context.maximum),
                signals=primary.signals,
                alternatives=_alternatives(obj, context, candidate),
                payload={"links": [{"name": link_name, "hubs": list(primary.participants)}]},
            )
        )
    parent_name = hub_name or link_name
    for kind, entry in _satellites_of(
        context, obj, table, parent_name, primary, attributes
    ):
        proposals.append(
            _satellite_proposal(
                context, table, parent_name, kind, primary.score, entry
            )
        )
    return proposals


def _alternatives(obj, context, candidate):
    """Return the other positive candidate keys, best first, capped."""

    found = []
    for other in key_candidates(obj, context.cdc, context.weights, context.profiling):
        if other.members == candidate.members or other.score <= 0:
            continue
        found.append((other.label(), other.score))
        if len(found) >= MAX_ALTERNATIVES:
            break
    return tuple(found)


def _pit_proposals(context, proposals):
    """Return one PIT proposal per hub that carries two satellites or more."""

    order = []
    satellites = {}
    hubs = {}
    for proposal in proposals:
        if proposal.object_kind == OBJECT_HUB:
            name = proposal.object_name()
            hubs[name] = proposal
            order.append(name)
            satellites.setdefault(name, [])
        elif proposal.object_kind == OBJECT_SATELLITE:
            parent = str(proposal.payload["satellites"][0].get("parent") or "")
            if parent:
                satellites.setdefault(parent, []).append(proposal)
    found = []
    seen = set()
    for name in order:
        members = satellites.get(name) or []
        if len(members) < 2 or name in seen:
            continue
        seen.add(name)
        hub = hubs[name]
        pit_name = _pit_name(context.prefixes, name)
        found.append(
            Proposal(
                table=hub.table,
                object_kind=OBJECT_PIT,
                classification=CLASSIFICATION_PIT,
                score=hub.score,
                max_score=context.maximum,
                band=band_for(hub.score, context.maximum),
                signals=((f"{name} with {len(members)} satellites", hub.score),),
                alternatives=(),
                payload={
                    "pits": [
                        {
                            "name": pit_name,
                            "hub": name,
                            "satellites": [
                                item.object_name() for item in members
                            ],
                            "snapshot": "daily",
                        }
                    ]
                },
            )
        )
    return found


def _hub_index(context, found, tables):
    """Return ``(column, type) -> hub name`` of the hubs identified in pass one."""

    index = {}
    for table in tables:
        obj = found.find(table.name)
        if obj is None:
            continue
        candidates = key_candidates(obj, context.cdc, context.weights, context.profiling)
        if not candidates or candidates[0].score <= 0:
            continue
        candidate = candidates[0]
        foreign = _foreign_keys(obj)
        if all(name in foreign for name in candidate.columns):
            continue
        hub = _own_hub(context, candidate)
        types = {str(column.name).upper(): column for column in obj.columns}
        for name in candidate.columns:
            column = types.get(name)
            if column is None:
                continue
            index.setdefault((name, _normalized_type(column.data_type)), hub)
    return index


def suggest(model, snapshot, weights=DEFAULT_SCORE_WEIGHTS, profiling=None):
    """Return the proposals of every selected table, in the order of section 9.6.

    ``model`` is an :class:`acpgen.model.Model` and ``snapshot`` the
    :class:`acpgen.snapshot.Snapshot` of the same schema - the two parameter names
    of the plan's "Suggestion result" row. They shadow the module names inside
    this function, so the body reaches the helpers, never the modules.

    ``profiling`` is the optional ``column -> bool`` uniqueness map of
    ``--profile``. It is dormant here: no profiling data exists offline, so the
    ``+0.30`` signal never fires unless a caller injects a map.
    """

    tables = [table for table in model.tables if table.selected]
    base_context = _Context(
        weights=weights,
        maximum=max_score(weights),
        cdc=model.cdc,
        cdc_names=cdc_columns(model.cdc),
        prefixes=_object_prefixes(model.conventions),
        profiling=profiling,
        hub_index={},
    )
    context = _Context(
        weights=base_context.weights,
        maximum=base_context.maximum,
        cdc=base_context.cdc,
        cdc_names=base_context.cdc_names,
        prefixes=base_context.prefixes,
        profiling=base_context.profiling,
        hub_index=_hub_index(base_context, snapshot, tables),
    )
    plans = []
    for table in tables:
        obj = snapshot.find(table.name)
        if obj is None:
            raise _fail(
                "SUGGEST_TABLE_UNAVAILABLE",
                f"{table.name} is not an object of the metadata snapshot",
            )
        candidates = key_candidates(obj, context.cdc, context.weights, context.profiling)
        if not candidates or candidates[0].score <= 0:
            continue
        candidate = candidates[0]
        foreign = _foreign_keys(obj)
        primary = _classify(context, obj, candidate, foreign)
        attributes = _attributes(obj, candidate, foreign, context.cdc_names)
        matched = None
        if primary.kind == OBJECT_HUB and primary.classification != CLASSIFICATION_SMALL_TABLE:
            matched = _matching_hub(context, obj, candidate, foreign)
        if matched is not None:
            column_name, column, hub = matched
            score = _reduced_link_score(context, column)
            participants = [
                {"hub": hub, "columns": [column_name.upper()]},
            ]
            own = [name for name in candidate.columns if name not in foreign]
            if own:
                participants.append(
                    {
                        "hub": _hub_name(context.prefixes, entity_of(own[0])),
                        "columns": own,
                    }
                )
            link_name = _link_name(context.prefixes, table.name)
            signal = (f"column matches the BK of {hub}", score)
            proposal = Proposal(
                table=table.name,
                object_kind=OBJECT_LINK,
                classification=CLASSIFICATION_LINK_MATCHING,
                score=score,
                max_score=context.maximum,
                band=band_for(score, context.maximum),
                signals=(signal,),
                alternatives=_alternatives(obj, context, candidate),
                payload={"links": [{"name": link_name, "hubs": participants}]},
            )
            plans.append(proposal)
            satellites = _satellites_of(
                context,
                obj,
                table.name,
                link_name,
                _Primary(
                    kind=OBJECT_LINK,
                    classification=CLASSIFICATION_LINK_MATCHING,
                    candidate=candidate,
                    participants=tuple(participants),
                    signals=(signal,),
                    score=score,
                ),
                attributes,
            )
            for kind, entry in satellites:
                plans.append(
                    _satellite_proposal(
                        context, table.name, link_name, kind, score, entry
                    )
                )
            continue
        plans.extend(_proposals_for(context, obj, primary, attributes, table.name))
    plans.extend(_pit_proposals(context, plans))
    plans.extend(_bridge_proposals(context, plans))
    plans.sort(key=lambda item: PHASE_RANK[item.object_kind])
    return plans


@dataclass(frozen=True)
class Decision:
    """One resolved decision: what to write, where, and under which ``origin``."""

    action: str
    table: str
    path: object = None
    origin: str = model.ORIGIN_SUGGESTED
    confidence: float = None
    hubs: tuple = ()
    links: tuple = ()
    satellites: tuple = ()
    pits: tuple = ()


def _upsert_pits(document, pits):
    """Insert or replace each PIT of ``pits`` in the document, order preserved."""

    current = document.get("pits")
    if current is None:
        current = []
        document["pits"] = current
    for pit in pits:
        name = str(pit.get("name") or "")
        replaced = False
        for index, item in enumerate(current):
            if isinstance(item, dict) and str(item.get("name")) == name:
                current[index] = dict(pit)
                replaced = True
                break
        if not replaced:
            current.append(dict(pit))


def commit(decision):
    """Apply ``decision`` to ``acp_model.yaml``; the only write path of the app.

    The document is read with :mod:`acpgen.yaml_io`, so comments, key order and
    quoting survive; an entry whose ``origin`` is ``user`` is **never** modified
    (coded ``SUGGEST_ORIGIN_PROTECTED``); the resulting document is re-validated
    against :mod:`acpgen.model` **before** the atomic write, so a decision can
    never leave a structurally invalid model behind.
    """

    action = str(decision.action)
    if action not in WRITE_ACTIONS:
        raise errors.UsageError(
            "SUGGEST_ACTION_INVALID", f"{action} is not a decision that writes"
        )
    if decision.path is None:
        raise errors.UsageError(
            "SUGGEST_PATH_MISSING", f"the decision on {decision.table} names no model file"
        )
    path = Path(decision.path)
    document = yaml_io.load(path)
    tables = document.get("tables")
    if tables is None:
        tables = []
        document["tables"] = tables
    entry = None
    for item in tables:
        if isinstance(item, dict) and str(item.get("name")) == str(decision.table):
            entry = item
            break
    if entry is not None and str(entry.get("origin")) == model.ORIGIN_USER:
        raise _fail(
            "SUGGEST_ORIGIN_PROTECTED",
            f"{decision.table} is origin: user and is never modified by a suggestion",
        )
    if entry is None:
        entry = {"name": str(decision.table), "selected": True}
        tables.append(entry)
    if str(decision.origin) not in model.ORIGINS:
        raise errors.UsageError(
            "SUGGEST_ORIGIN_INVALID", f"{decision.origin} is not a valid origin"
        )
    entry["origin"] = str(decision.origin)
    if decision.confidence is not None:
        entry["confidence"] = round(float(decision.confidence), 2)
    entry["hubs"] = [dict(item) for item in decision.hubs]
    entry["links"] = [dict(item) for item in decision.links]
    entry["satellites"] = [dict(item) for item in decision.satellites]
    if decision.pits:
        _upsert_pits(document, decision.pits)
    model.Model.from_mapping(document)
    yaml_io.dump(document, path)


@dataclass
class ViewPlan:
    """Every proposal of one source object, plus the entry a decision writes."""

    table: str
    proposals: list = field(default_factory=list)
    origin: str = model.ORIGIN_SUGGESTED
    protected: bool = False
    filled: bool = False
    confidence: float = None

    def bodies(self):
        """Return ``(hubs, links, satellites, pits)`` as plain mappings."""

        hubs = []
        links = []
        satellites = []
        pits = []
        for proposal in self.proposals:
            hubs.extend(dict(item) for item in proposal.payload.get("hubs") or ())
            links.extend(dict(item) for item in proposal.payload.get("links") or ())
            satellites.extend(
                dict(item) for item in proposal.payload.get("satellites") or ()
            )
            pits.extend(dict(item) for item in proposal.payload.get("pits") or ())
        return hubs, links, satellites, pits


def plans_of(proposals, document):
    """Group ``proposals`` into one :class:`ViewPlan` per source object."""

    entries = {table.name: table for table in document.tables}
    plans = []
    by_name = {}
    for proposal in proposals:
        plan = by_name.get(proposal.table)
        if plan is None:
            entry = entries.get(proposal.table)
            plan = ViewPlan(
                table=proposal.table,
                origin=(entry.origin if entry is not None else model.ORIGIN_SUGGESTED),
                protected=(
                    entry is not None and entry.origin == model.ORIGIN_USER
                ),
                filled=(
                    entry is not None
                    and bool(entry.hubs or entry.links or entry.satellites)
                ),
            )
            by_name[proposal.table] = plan
            plans.append(plan)
        plan.proposals.append(proposal)
        if proposal.object_kind in (OBJECT_HUB, OBJECT_LINK):
            plan.confidence = confidence_of(proposal.score, proposal.max_score)
    return plans


def proposal_line(proposal):
    """Return the pinned score line of one proposal (section 9.7)."""

    name = presentation.truncate(proposal.object_name(), NAME_WIDTH)
    text = (
        f"  {proposal.object_kind:<{KIND_WIDTH}}{name:<{NAME_WIDTH}}"
        f"{presentation.score(proposal.score, proposal.max_score)}"
        f"  {proposal.band}"
    )
    return presentation.assert_line(text)


def signal_line(label, weight):
    """Return one pinned signal line: label, then the weight."""

    shown = presentation.truncate(str(label), LABEL_WIDTH)
    text = f"    {shown:<{LABEL_WIDTH}}{float(weight):.2f}"
    return presentation.assert_line(text)


def alternative_line(label, score):
    """Return one alternative-candidate line."""

    shown = presentation.truncate(str(label), ALTERNATIVE_LABEL_WIDTH)
    text = f"    alternative {shown:<{ALTERNATIVE_LABEL_WIDTH}}{float(score):.2f}"
    return presentation.assert_line(text)


def block_lines(proposals):
    """Return the ASCII score block of one view (section 9.7, section 5.2)."""

    lines = []
    if not proposals:
        return lines
    lines.append(presentation.assert_line(str(proposals[0].table)))
    for proposal in proposals:
        lines.append(proposal_line(proposal))
        for label, weight in proposal.signals:
            lines.append(signal_line(label, weight))
        for label, score in proposal.alternatives:
            lines.append(alternative_line(label, score))
    return lines


@dataclass(frozen=True)
class Outcome:
    """How many views a menu run wrote, skipped, postponed and kept."""

    written: int = 0
    skipped: int = 0
    postponed: int = 0
    kept: int = 0


def _reader(answers):
    """Return a zero-argument answer reader from ``answers`` (callable or iterator)."""

    if answers is None:
        return lambda: sys.stdin.readline()
    if callable(answers):
        return lambda: answers()
    iterator = iter(answers)
    return lambda: next(iterator, "")


def _choice_of(text):
    """Return the action a menu answer names, or ``None``."""

    value = str(text or "").strip().lower()
    if not value:
        return None
    if value.isdigit():
        index = int(value)
        if 1 <= index <= len(CHOICES):
            return CHOICES[index - 1][0]
        return None
    key = value.replace(" ", "").replace("-", "").replace("_", "")
    for action, label in CHOICES:
        if key == label.lower().replace(" ", ""):
            return action
    return None


def _ask_choice(read, emit):
    """Print the menu and return the chosen action; postpone when unanswered."""

    for _ in range(MAX_PROMPTS):
        for line in MENU_LINES:
            emit(line)
        emit(CHOICE_PROMPT)
        answer = read()
        action = _choice_of(answer)
        if action is not None:
            return action
        emit(INVALID_CHOICE)
        if answer == "":
            break
    return POSTPONE


def _columns_of(text):
    """Return the upper-cased column list of a comma-separated answer."""

    value = str(text or "").strip()
    if not value or value == "-":
        return []
    found = []
    for item in value.split(","):
        name = item.strip().upper()
        if not name:
            continue
        if not name.replace("_", "").replace("$", "").replace("#", "").isalnum():
            return None
        found.append(name)
    return found


@dataclass
class _Working:
    """A mutable copy of one view's decision, edited by the menu."""

    table: str
    hubs: list = field(default_factory=list)
    links: list = field(default_factory=list)
    satellites: list = field(default_factory=list)
    pits: list = field(default_factory=list)
    origin: str = model.ORIGIN_SUGGESTED
    confidence: float = None

    def key_holder(self):
        """Return the ``(mapping, field)`` pair holding the key columns."""

        if self.hubs:
            return self.hubs[0], "business_key"
        if self.links and self.links[0].get("hubs"):
            return self.links[0]["hubs"][0], "columns"
        return None

    def parent_name(self):
        """Return the name a satellite of this view is attached to."""

        if self.hubs:
            return str(self.hubs[0].get("name") or "")
        if self.links:
            return str(self.links[0].get("name") or "")
        return ""

    def primary_satellite(self):
        """Return the satellite the edits change: the first non-effectivity one."""

        for satellite in self.satellites:
            if str(satellite.get("type")) != model.SATELLITE_EFFECTIVITY:
                return satellite
        return self.satellites[0] if self.satellites else None


def _working_of(plan):
    hubs, links, satellites, pits = plan.bodies()
    return _Working(
        table=plan.table,
        hubs=hubs,
        links=links,
        satellites=satellites,
        pits=pits,
        origin=plan.origin,
        confidence=plan.confidence,
    )


def _edit(working, action, read, emit):
    """Apply one edit to ``working``; return True when it changed something."""

    if action == EDIT_BK:
        holder = working.key_holder()
        if holder is None:
            emit(NO_SATELLITE)
            return False
        emit(BK_PROMPT)
        columns = _columns_of(read())
        if not columns:
            emit(INVALID_ANSWER)
            return False
        holder[0][holder[1]] = columns
    elif action == EDIT_CLASSIFICATION:
        target = working.primary_satellite()
        if target is None:
            emit(NO_SATELLITE)
            return False
        emit(CLASSIFICATION_PROMPT)
        emit(CLASSIFICATION_PROMPT_2)
        word = str(read() or "").strip().lower()
        if word not in EDITED_CLASSIFICATIONS:
            emit(INVALID_ANSWER)
            return False
        if word == "none":
            working.satellites = []
        else:
            working.satellites = [target]
            target["type"] = word
            if word != model.SATELLITE_MULTI_ACTIVE:
                target["subsequence"] = []
            if word in (model.SATELLITE_EFFECTIVITY, model.SATELLITE_RECORD_TRACKING):
                target["columns"] = []
    else:
        target = working.primary_satellite()
        if target is None:
            emit(NO_SATELLITE)
            return False
        emit(SATELLITES_PROMPT)
        columns = _columns_of(read())
        if columns is None:
            emit(INVALID_ANSWER)
            return False
        target["columns"] = columns
    working.origin = model.ORIGIN_USER
    return True


def _decision_of(working, path):
    return Decision(
        action=ACCEPT,
        table=working.table,
        path=path,
        origin=working.origin,
        confidence=working.confidence,
        hubs=tuple(working.hubs),
        links=tuple(working.links),
        satellites=tuple(working.satellites),
        pits=tuple(working.pits),
    )


def review(plans, path, answers, emit=presentation.emit):
    """Run the interactive menu of section 9.7 and return the :class:`Outcome`.

    Each accepted decision is written immediately through :func:`commit`, so an
    interrupted session resumes where it stopped. ``answers`` is the injectable
    seam of plan decision PD-1: a callable returning a string, or an iterable of
    strings. Without one the reader is :data:`sys.stdin`.
    """

    read = _reader(answers)
    written = skipped = postponed = kept = 0
    queue = list(plans)
    again = {}
    while queue:
        plan = queue.pop(0)
        for line in block_lines(plan.proposals):
            emit(line)
        if plan.protected:
            emit(PROTECTED_LINE)
            kept += 1
            continue
        action = _ask_choice(read, emit)
        working = _working_of(plan)
        if action == ACCEPT:
            commit(_decision_of(working, path))
            emit(ACCEPTED_LINE)
            written += 1
        elif action in (EDIT_BK, EDIT_CLASSIFICATION, EDIT_SATELLITES):
            if _edit(working, action, read, emit):
                commit(_decision_of(working, path))
                emit(EDIT_LINE)
                written += 1
            else:
                skipped += 1
        elif action == SKIP:
            emit(SKIPPED_LINE)
            skipped += 1
        else:
            count = again.get(plan.table, 0)
            if count < POSTPONE_LIMIT:
                again[plan.table] = count + 1
                emit(POSTPONED_LINE)
                queue.append(plan)
            else:
                emit(POSTPONED_LINE)
                postponed += 1
    return Outcome(written=written, skipped=skipped, postponed=postponed, kept=kept)


def _plural(count, word, plural=None):
    """Return ``<count> <word>`` with the plural form when ``count`` is not one."""

    if count == 1:
        return f"{count} {word}"
    return f"{count} {plural if plural else word + 's'}"


def _workspace(value):
    """Return a :class:`acpgen.workspace.Workspace` for ``value`` (default: cwd)."""

    if isinstance(value, workspace.Workspace):
        return value
    return workspace.Workspace(os.getcwd() if value is None else value)


def _wanted(names, document):
    """Return the requested table names (upper case), or ``None`` for all."""

    if not names:
        return None
    selected = {table.name.upper() for table in document.tables if table.selected}
    wanted = []
    for name in names:
        text = str(name or "").strip().upper()
        if not text:
            raise errors.UsageError("SUGGEST_TABLE_EMPTY", "--table needs a name")
        if text not in selected:
            raise errors.UsageError(
                "SUGGEST_TABLE_UNKNOWN",
                f"{text} is not a selected table of {MODEL_FILE}",
            )
        if text not in wanted:
            wanted.append(text)
    return set(wanted)


def run_suggest(args, workspace_root=None, log_path=None, answers=None):
    """Run ``suggest``: score the selection, report it, then write decisions."""

    base = _workspace(workspace_root)
    interactive = bool(getattr(args, "interactive", False))
    presentation.require_tty(interactive)
    logger = log.get_logger(bool(getattr(args, "verbose", False)), path=log_path)
    document = selection._model_document(base)
    if document is None:
        raise errors.ConfigError(
            "SUGGEST_MODEL_MISSING",
            f"{MODEL_FILE} is missing; run acpgen select first",
        )
    current = model.Model.from_mapping(document)
    found = snapshot.Snapshot.load(selection._snapshot_path(base, current.source.schema))
    logger.debug("suggest schema: %s", current.source.schema)
    wanted = _wanted(getattr(args, "table", None), current)
    proposals = suggest(current, found)
    plans = plans_of(proposals, current)
    if wanted is not None:
        plans = [plan for plan in plans if plan.table.upper() in wanted]
        proposals = [
            proposal for proposal in proposals if proposal.table.upper() in wanted
        ]
    path = base.resolve(MODEL_FILE)
    if not plans:
        presentation.emit(EMPTY_STATE)
        presentation.emit_summary(
            "0 proposal, 0 table scored, 0 entry written, 0 skipped, 0 postponed."
        )
        return errors.EXIT_OK
    written = 0
    if interactive:
        outcome = review(plans, path, answers, emit=presentation.emit)
        written = outcome.written
        skipped = outcome.skipped
        postponed = outcome.postponed
    else:
        skipped = 0
        postponed = 0
        for plan in plans:
            for line in block_lines(plan.proposals):
                presentation.emit(line)
            if plan.protected or plan.filled:
                continue
            working = _working_of(plan)
            commit(_decision_of(working, path))
            written += 1
    summary = (
        f"{_plural(len(proposals), 'proposal')}, "
        f"{_plural(len(plans), 'table')} scored, "
        f"{_plural(written, 'entry', 'entries')} written"
    )
    if interactive:
        summary += f", {skipped} skipped, {postponed} postponed"
    summary += "."
    presentation.emit_summary(summary)
    return errors.EXIT_OK


# ---------------------------------------------------------------------------
# Task L6 - the Bridge proposal of section 9.3 (last row) and 9.6 (step 4).
# ---------------------------------------------------------------------------
#
# "Frequently traversed link chain (>= 2 consecutive links) -> Bridge proposed
# (low score, disabled by default)." The section's own words drive three
# decisions:
#
# - **consecutive** means *sharing a hub*: two link proposals are consecutive
#   when their hub lists intersect, and a chain grows while the next link
#   proposal in the processing order shares a hub with it. The chain's hub list
#   is the union in first-appearance order, and its **connector** is the first
#   hub carried by two links of the chain - the hub the Bridge is named after
#   (`BRG_<entity>`, the `bridge` prefix of section 8);
# - **low score** is structural, not tuned: the proposal carries the weaker of
#   its links' scores, capped at 39 % of the maximum positive weight sum,
#   truncated to two decimals. The fraction is therefore below the 0.40 medium
#   edge for every weight table whose maximum is at least 0.03, so the `low`
#   band of section 9.2 holds by construction rather than by luck;
# - **disabled by default** is the write path: the proposal is printed in the
#   score block of section 9.7 and its payload carries the `bridges` block of
#   section 8, but neither :meth:`ViewPlan.bodies` nor
#   :func:`commit` reads that key, so no suggestion ever writes a Bridge. A
#   Bridge reaches `acp_model.yaml` through an explicit edit, and `validate` and
#   `generate` then treat it as one more Business Vault object (task L6).

BRIDGE_MIN_LINKS = 2
BRIDGE_CAP_FRACTION = 0.39
BRIDGE_SNAPSHOT = "daily"


def _floor2(value):
    """Return ``value`` truncated (not rounded) to two decimals."""

    return math.floor(float(value) * 100 + 1e-9) / 100.0


def _bridge_name(prefixes, hub):
    """Return ``BRG_<entity>`` of the connector hub of one chain."""

    hub_prefix = _prefix(prefixes, "hub")
    text = str(hub)
    if text.upper().startswith(hub_prefix.upper()):
        text = text[len(hub_prefix) :]
    return _prefix(prefixes, "bridge") + text.upper()


def _link_entries(proposals):
    """Return ``(name, hubs, proposal)`` of every link proposal, in order."""

    found = []
    for proposal in proposals:
        if proposal.object_kind != OBJECT_LINK:
            continue
        entries = proposal.payload.get("links") or ()
        if not entries:
            continue
        link = entries[0]
        hubs = [str(item.get("hub")) for item in link.get("hubs") or ()]
        found.append((str(link.get("name")), hubs, proposal))
    return found


def _link_chains(proposals):
    """Return the chains of consecutive link proposals, in processing order."""

    chains = []
    for name, hubs, proposal in _link_entries(proposals):
        placed = False
        for chain in chains:
            if set(chain["hubs"]) & set(hubs):
                chain["links"].append((name, hubs, proposal))
                for hub in hubs:
                    if hub not in chain["hubs"]:
                        chain["hubs"].append(hub)
                placed = True
                break
        if not placed:
            chains.append({"links": [(name, hubs, proposal)], "hubs": list(hubs)})
    return [chain for chain in chains if len(chain["links"]) >= BRIDGE_MIN_LINKS]


def _connectors(chain):
    """Return the hubs a chain carries more than once, in first-appearance order."""

    counts = {}
    order = []
    for _, hubs, _ in chain["links"]:
        for hub in hubs:
            if hub not in counts:
                counts[hub] = 0
                order.append(hub)
            counts[hub] += 1
    return [hub for hub in order if counts[hub] > 1]


def _bridge_score(chain, maximum):
    """Return the capped low score of one chain: weaker link, then 39 % of max."""

    weakest = min(proposal.score for _, _, proposal in chain["links"])
    return _round(min(float(weakest), _floor2(BRIDGE_CAP_FRACTION * maximum)))


def _bridge_proposals(context, proposals):
    """Return one Bridge proposal per chain of two consecutive links or more."""

    found = []
    for chain in _link_chains(proposals):
        connectors = _connectors(chain)
        if not connectors:
            continue
        connector = connectors[0]
        score = _bridge_score(chain, context.maximum)
        names = [name for name, _, _ in chain["links"]]
        bridge = {
            "name": _bridge_name(context.prefixes, connector),
            "hubs": list(chain["hubs"]),
            "links": names,
            "snapshot": BRIDGE_SNAPSHOT,
        }
        found.append(
            Proposal(
                table=chain["links"][0][2].table,
                object_kind=OBJECT_BRIDGE,
                classification=CLASSIFICATION_BRIDGE,
                score=score,
                max_score=context.maximum,
                band=band_for(score, context.maximum),
                signals=((f"chain of {len(names)} links", score),),
                alternatives=(),
                payload={"bridges": [bridge]},
            )
        )
    return found
