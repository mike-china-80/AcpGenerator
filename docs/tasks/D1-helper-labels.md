# D1-helper-labels — helper delegation labels

Owner: Developer (primary thread). Depends on W1-run-page-explain.

## What changed

- `orchestration/delegations.py`:
  - Added `HELPER = "helper"` constant. `identify()` now returns `(target, subagent_type)`:
    role attribution wins (subagent_type as role id, then `agents/<id>.md` in prompt, then role
    word in description — R-OG-82.3); when no role is found the target is `helper` and the
    subagent type is kept (R-OG-82.1).
  - Added additive `subagent_type` column via `_ensure_subagent_type_column()` (ALTER TABLE on
    first write; the CREATE TABLE is unchanged). Old stores gain the column on first `record()`.
  - `record()` accepts `subagent_type=None` keyword argument.
  - `rows()` derives a `display` field at read time: role id as itself, `helper (<type>)` when
    a type is recorded, `helper, type not recorded` for legacy `unidentified` rows and helpers
    with no type (R-OG-82.2). Handles both `sqlite3.Row` and plain-tuple connections.
  - `Tracker` carries `subagent_type` through the emit callback (5 args now).
  - Fixed a tuple-order bug: the tool_result handler was emitting `subagent_type` before
    `outcome`; now explicitly unpacks and reorders.
- `orchestration/web/server.py`:
  - Added `_is_helper_record()` — helpers never appear as map role rows (`overlay_flow` skips
    them, R-OG-82.4) and never count as role delegations for R-OG-77 (`explain_omissions`
    filters them).
  - `analysis_block` renders the `display` field for the target column and adds the R-OG-82.5
    explanatory sentence ("A helper is a generic subagent...") when a helper is present.
- Tests updated: `test_delegations.py` (identify tuple, 5-arg emit, new schema column, three
  subagent types, old record, additive migration, helper with no type), `test_delegation_reason.py`
  (record signature now carries `subagent_type`).

## Verification

- `~/.venvs/acpgen/bin/python -m unittest tests.test_delegations tests.test_delegation_reason
  tests.test_omission_reasons tests.test_web_analysis` — 53 tests, OK (WSL, Python 3.14.10).
- Broader regression: 13 test modules including web, delivery, parallel, spec, state — all OK.

## Known limitations

- Browser screenshot of the analysis table with helper labels is owned by VERIFY-full-suite.
- The R-OG-77 omission-reason filtering was verified by the existing omission tests passing;
  a dedicated test for "a run whose only delegation is a helper still yields the R-OG-77.2
  sentence" could be added in a follow-up.

## Addendum — implement step 2 (review fixes)

- `from_transcripts` no longer captures `subagent_type`: a run read back from transcripts reads
  `helper, type not recorded` (D-6), role attribution survives. Finding C closed;
  `TranscriptTests` covers it.
- A recorded `subagent_type` is bounded to 64 characters of `[A-Za-z0-9._-]` (reservation R-3
  closed).
- R-OG-82.4/82.5 served checks exist: `test_a_helper_only_run_still_yields_the_omission_sentence`
  (all four surfaces, no map role row) and `test_a_helper_delegation_is_labelled_and_explained`.
  Finding B2(a)/(b) closed.
