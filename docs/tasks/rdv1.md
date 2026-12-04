# Task rdv1 — CDC_view → Raw Data Vault 2.1 mapping generator

Implements `spec/rdv1.spec` v2.1 (revised plan v2, tasks T1–T7 over increments L1–L7).

## What changed

- `rdvgen/model.py` — load/persist `rdv_model.yaml` with ruamel (comments and
  ordering preserved) and `validate` consistency checks: duplicate names,
  unknown parents/hubs, BK consistency across hub feeders, multi-active
  subsequence requirement, PIT satellite references, and — against the
  `metadata/<schema>.json` snapshot (spec §15.5) — non-existent columns in hub
  business keys, link hub references, satellite columns and sub-sequences, and
  tables absent from the snapshot. `rdvgen validate` and `generate` both load
  the snapshot and pass the known columns to `validate_model`.
- `rdvgen/suggest.py` — suggestion algorithm (§9): transposed PK/UK scoring,
  name-pattern and NOT NULL signals, technical-column penalty, profiling bonus,
  link detection by BK name matching (§9.4), CDC-delete record-tracking
  satellites, PII split proposal, PIT proposal for hubs with ≥ 2 satellites.
  `origin: user` entries are never overwritten (§8).
- `rdvgen/generate.py` — deterministic `generate --target ddl|load|odt|all`:
  control table + hub/link/satellite/PIT/Bridge DDL (ghost records included),
  parameterized load SQL (init + micro-batch via `RDV_LOAD_CONTROL`),
  ODT `entities.py`, per-object data flows, `workflow.py`, `deploy.py`, and a
  credential-free `manifest.json` carrying the model hash.
- `rdvgen/deploy.py` — `deploy --dry-run` lists objects without writes; a real
  run requires the ODT Python API and fails closed otherwise. Manifest is
  checked to never contain credentials.
- `rdvgen/diff.py` — `diff` reports new/removed/changed/unchanged objects
  against the metadata snapshot.
- `rdvgen/gui.py` — T7 loopback-only web front-end (127.0.0.1) over the CLI
  core: model view, validate, generate, diff.
- `rdvgen/__main__.py` — `python -m rdvgen` entry point.
- CLI commands added: `suggest`, `validate`, `generate`, `deploy`, `diff`, `gui`.

## How to try

Offline, from a workspace with `metadata/<schema>.json` and `rdv_model.yaml`:

```
rdvgen suggest && rdvgen validate && rdvgen generate --target all
rdvgen deploy --dry-run && rdvgen diff
rdvgen gui        # http://127.0.0.1:8734
```

## Verification

- `tests/acceptance/test_rdvgen_model.py` — offline fixtures covering
  suggest → validate → generate → deploy --dry-run → diff, `origin: user`
  preservation, invalid-model rejection, a no-credentials manifest check,
  §15.5 non-existent-column detection (unit and CLI level, fixing tester
  finding F1), and offline reference-pattern evidence for §15.6/§15.7/§15.8:
  control-table + ghost-record DDL, watermark-based init/micro-batch load SQL,
  and the dry-run deploy object list (finding F2).
- Full suite: `pytest tests` — 193 passed, 2 skipped.
- CLI smoke run of all new commands against a synthetic snapshot succeeded.

## Known limitations

- Database-backed paths (`discover` against Oracle, live `deploy`, and the
  executed-DDL / executed-load halves of §15.6/§15.7) require an approved test
  environment and were not exercised here; only offline fixtures and approved
  application entry points were used (AGENTS.md "Verification"). The offline
  evidence above covers the generatable/reference halves of those criteria.
- Generated load SQL for links/satellites is the parameterized reference form;
  the ODT data flows implement the same §10 rules.
- GUI is intentionally minimal (stdlib `http.server`, loopback only).
