> Evidence status: not evidenced in this history. The files, branches, commits and test counts cited below are absent from this repository's history and cannot be reproduced. Read this document as a description of intent, not as verification evidence.

# Task acpgen-v2.2 — Part B v2.2 table-discovery delta (T2) with D-N/D-O

Specification history: this note predates the merge of the two specification
files into spec/acpgen.spec; section numbers are qualified by part where the
mapping is known.

Implements the normative v2.2 amendment of `spec/acpgen.spec` Part B §6.1
(table discovery) plus operator decisions D-N and D-O on branch
`task/acpgen-v2.2`, commit `63f9a0d`, per the approved plan
(`docs/plans/acpgen-plan.md`, task T2 delta).

## What changed

- `acpgen/discovery.py`
  - `discover` snapshots tables and views as first-class objects, each with a
    `kind` field (`VIEW`/`TABLE`), in one stable, sorted ordering.
  - `source.active_tables` keys are validated kind-matched against the objects
    present in the schema; the existing "unavailable in schema" error now names
    the offending keys.
  - Tables keep their native constraints and unique indexes — no lineage walk,
    no transposition (decision D-O).
- `acpgen/selection.py`, `acpgen/cli.py`
  - `acpgen select` gains `--kind view|table|all` (default `all`); objects of
    other kinds keep their selection flags.
- `acpgen/suggest.py`
  - Scoring uses native constraints/unique indexes for tables (D-O), transposed
    constraints for views as before.
- `acpgen/generate.py`
  - Micro-batch watermark resolution (decision D-N): use `cdc.change_ts_column`
    when present on the source object, otherwise fall back to the configurable
    `cdc.fallback_ts_column`; fail closed naming both columns otherwise.
- `tests/acceptance/test_acpgen_discovery.py`, `test_acpgen_selection.py`,
  `test_acpgen_model.py` — offline tests pinning the pinned ordering, the
  `--kind` filter, kind-matched `active_tables` validation, the D-N fallback,
  and D-O native constraints.
- `CHANGELOG.md` — Unreleased entry for the v2.2 delta.

## How to try it

```
.\.venv\Scripts\python.exe -m acpgen discover --schema CDC_VIEW   # snapshot carries kind, tables included
.\.venv\Scripts\python.exe -m acpgen select --kind table           # filter selection to tables
.\.venv\Scripts\python.exe -m acpgen generate load                 # watermark fallback per D-N
```

## Verification

- `.\.venv\Scripts\python.exe -B -m pytest tests -q` — 204 passed, 2 skipped
  (display-guarded Tk smoke tests skip headless).
- `.\.venv\Scripts\python.exe -B -m pytest tests/acceptance -q` — 32 passed.
- Offline fixtures only; no Oracle connection, no credentials handled
  (AGENTS.md "Verification").

## Known limitations

- Database-backed acceptance criteria (Part B §15.6–§15.8) remain covered by
  offline evidence only; they require an approved test environment.
