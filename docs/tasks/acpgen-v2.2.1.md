> Evidence status: not evidenced in this history. The files, branches, commits and test counts cited below are absent from this repository's history and cannot be reproduced. Read this document as a description of intent, not as verification evidence.

# Task acpgen-v2.2.1 — residuals of the v2.2 line (T1 code, T2 spec, T3 security)

Specification history: this note predates the merge of the two specification
files into spec/acpgen.spec; section numbers are qualified by part where the
mapping is known.

Implements the approved plan T4 residuals on branch `task/acpgen-residuals`,
against [spec/acpgen.spec](../../spec/acpgen.spec) **Part B v2.2.1**: T1 code
residuals in `acpgen/generate.py`, T2 spec-text fixes, and T3 security pinning
tests.

## What changed (user-visible)

- **INSERT-missing initial load** (`acpgen/generate.py`): the initial-load SQL
  now uses INSERT for keys missing from the target instead of `MERGE`, pinned
  by a negative test.
- **Deterministic hash expressions**: `TO_CHAR` hash inputs are pinned to an
  explicit NLS format so generated load SQL produces stable hashes regardless of
  session NLS settings.
- **Deterministic micro-batch tie-break**: rows sharing the same `CDC_TS`
  watermark are ordered by `CDC_SCN`, making re-runs idempotent and
  reproducible.
- **Configurable watermark overlap**: new `cdc.watermark_overlap_seconds`
  setting controls how far back each micro-batch re-reads to catch late
  arrivals.
- **Single rule table**: one `LOAD_RULES` rule table is now shared by the
  generated SQL and ODT artifacts, so both load paths apply identical rules.
- **Spec text** (`spec/acpgen.spec`): Part B header bumped to v2.2.1; §18
  rewritten per decision D-A (fail-closed `password_env`, interactive prompt
  only on an explicit TTY flag); §19 marked deferred per decision D-B; §17
  resolved-assumption annotations.
- **Security pinning tests**: new `tests/test_acpgen_security.py` asserts the
  GUI binds loopback only and sweeps output for redaction; `--conn` escape
  tests live in `tests/test_acpgen_v23_cli.py`; static no-signal scans and
  token invariants live in `tests/test_agent_control_plane_l4.py`.

## How to try it

```
.\.venv\Scripts\python.exe -m acpgen generate load    # INSERT-missing load, NLS-pinned hashes, CDC_SCN tie-break
.\.venv\Scripts\python.exe -m acpgen generate odt     # ODT artifacts share the LOAD_RULES table
.\.venv\Scripts\python.exe -B -m pytest tests -q      # full offline suite
```

Set `cdc.watermark_overlap_seconds` in `acp_model.yaml` to widen or narrow the
micro-batch overlap window.

## Verification

- `.\.venv\Scripts\python.exe -B -m pytest tests -q` — **226 passed, 2 skipped**
  (display-guarded Tk smoke tests skip headless).
- Offline fixtures only; no Oracle connection, no credentials handled
  (AGENTS.md "Verification").

## Known limitations

- Part B acceptance criteria **§15.6–§15.8 remain Blocked**: no approved test
  environment is available, so they are covered by offline evidence only.
- `pip-audit` could not be run in this environment (no network access); the
  dependency-audit step is recorded as not executed.
