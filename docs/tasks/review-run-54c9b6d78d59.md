# Review — run 54c9b6d78d59, step `review`, release v2.9.7

Commit under review: `8718455` (branch `task/v2.9.7`, HEAD). Diff: `origin/main...HEAD`, 34 files,
+2470/−85. Phase **dev**. Mode: read-only review of the diff — no file under review was modified.

Independent reviews were delegated to generic subagents with the shared role profiles:
`agents/tester.md` (acceptance verification) and `agents/itso.md` (security review). Both read
`AGENTS.md` and their role file before acting. This note carries their verification contributions
for the task-note owner, plus the primary thread's own diff review.

## Execution limitation (affects every pass claim)

The approval callback of this review environment denies **all interpreter execution**
(`python`, `python.exe`, even `git rev-parse`); read-only commands (`ls`, `cat`, `grep`,
`sha256sum`, `git log/diff/status`) are allowed. The primary thread and both subagents hit the
same denial. **No test was executed by anyone in this review step.** All pass claims therefore
rest on the implement session's recorded evidence in `docs/tasks/VERIFY-full-suite.md` and the
task notes. What the reviewer could verify independently:

- The claimed test **counts** match static counts of `def test_` methods: 247 across the 14 WSL
  modules, 179 across the 11 Windows modules (corroborates the counts, not the pass status).
- The spec blob pins reproduce: `sha256sum`/`wc -l` of both spec files at HEAD equal `PINS` in
  `orchestration/pins.py` (EN `3b1e57a0…d09d9`/2602, FR `63ba5741…aff2`/2680);
  `PINNED_COMMIT = d582746…`, the spec write, with the pin in its own commit `2ff47d1`.
- Both spec mirrors carry `v2.9.7` as the first version row (EN line 123, FR line 134).

## Tester contribution (acceptance verification, condensed)

Per-increment acceptance status against the approved plan
(`docs/plans/run-54c9b6d78d59-plan.md`) and spec clauses R-OG-81…84, all verified **statically**
(execution blocked):

| Increment | Status | Note |
| --- | --- | --- |
| S0-spec | Pass (static) | Clauses EN+FR, version rows, pin match, separate pin commit |
| P1-plan-gate | Pass (static) | `validate_plan_coverage`, `plan_coverage_errors` hook, prompts and role profiles updated; refusal tests present |
| P2-parallel-measure | Pass (static) | `MeasureTests` prints both figures; note holds 0.801 s / 0.201 s, 3.99x; figures not re-runnable here |
| G1-delivery-env | Pass (static) | Closed allowlist + `GIT_TERMINAL_PROMPT=0`, no shell string, planted-credential and stub-refusal tests present |
| W1-run-page-explain | Partial | Four exact R-OG-81.4 strings present and asserted; screenshot per kind not captured |
| D1-helper-labels | Partial | Labels, migration, role attribution verified; R-OG-82.4/82.5 surface tests missing (B2) |
| G2-delivery-state | Partial | Additive column, state word, retry print verified; R-OG-83.3 web test missing (B2); manual retry does not clear (R-a) |
| VERIFY-full-suite | **Contradicted (B1)** | Windows claim conflicts with OD-7 and the release note |
| DOC-release | Partial | Notes exist; registers disagree on the Windows claim (B1) |
| W2-webgl2-scene | Deferred (OD-6) | Not a finding per the assignment |

## ITSO contribution (security review, condensed)

Verdict for commit `8718455`, phase dev: **no blocking findings.** Controls checked with evidence:

- Git child environment (R-OG-83.1): closed allowlist `("PATH","SYSTEMROOT","PYTHONPATH","HOME","LANG")`
  plus `GIT_TERMINAL_PROMPT=0`; Windows `HOME` derived from the *value* of `USERPROFILE` only;
  argv-list spawn, no `shell=True` anywhere in the diff; planted-credential tests present.
- Helper labelling (R-OG-82): only the tool call's own `subagent_type` is stored, nothing of the
  prompt (canary tests assert it); display is HTML-escaped; `app.js` uses `textContent` only.
- Secret scan of all 34 changed files: clean (only synthetic fixtures).
- CSP unchanged; no remote asset or external address added; no new dependencies (stdlib only).
- Spec blob pins re-verified independently (match `PINS`).

ITSO reservations (recorded in the decisions file): **R-1** raw git stderr stored in
`runs.delivery_error` vs plan decision D-12 (Medium); **R-2** §1 vulnerability-intelligence
consultation could not reach primary sources from this environment (Low, procedural — the diff
adds no dependency); **R-3** `subagent_type` persisted without length/charset bound (Low,
defense-in-depth). The R-OG-83.5 ITSO verdict on the git child environment required by the spec
is **satisfied by this review step** (the ITSO report above); it was previously unrecorded.

## Blocking findings (defects implement can still fix)

- **B1 — Contradictory verification records.** `docs/tasks/VERIFY-full-suite.md` (commit `8718455`)
  claims a Windows run: `.venv/Scripts/python.exe -m unittest <11 modules>` → "179 tests, OK
  (1 skipped) (6.0 s), at commit `e8a69ba`". The decisions file **OD-7** (committed at `e8a69ba`)
  states "Windows test suite and browser screenshots were not run (WSL-only environment)", and
  `docs/releases/v2.9.7.md` states "Windows suite: not run in this session". Three committed
  documents cannot all be true; this is the "unrun check presented as run" class the plan's
  Lessons table prohibits. **Fix:** reconcile — either produce the Windows run evidence and update
  OD-7 and the release note, or correct the VERIFY note. Owner: implement + documentalist.
- **B2 — Missing served-surface acceptance tests** for three spec checks, violating the plan's
  pinned lesson "every feature test asserts on rendered HTML, a route reply, or CLI output":
  (a) R-OG-82.4 — no test that a run whose only delegation is a helper still yields the R-OG-77.2
  sentence (`tests/test_omission_reasons.py` has zero helper references — verified);
  (b) R-OG-82.5 — no test that the helper explanatory sentence is served
  (`tests/test_web_analysis.py` has zero helper references — verified);
  (c) R-OG-83.3 — no web test that a seeded `delivery failed` run renders in the run list and on
  the run page ("delivery failed" appears only in `tests/test_orchestration_state.py` — verified).
  The code paths exist and were verified statically; these are coverage gaps. **Fix:** add the
  three surface-level tests. Owner: implement.
- **C — `from_transcripts` deviates from plan decision D-6.** `delegations.from_transcripts`
  feeds old transcripts through the new `Tracker`, which captures `subagent_type` from the old
  tool calls; a run predating delegation recording therefore reconstructs as `helper (<type>)`
  instead of the required `helper, type not recorded` (request item 2 and D-6: "Runs recorded
  before this release read `helper, type not recorded`"). Stored legacy rows
  (`target='unidentified'`) read correctly. **Fix:** do not capture the type on the
  transcript-reconstruction path (or record the deviation as a decision). Owner: implement.
  Low impact: only runs without stored delegation rows.

## Reservations (open findings, recorded in `docs/tasks/run-54c9b6d78d59-decisions.md`)

- **R-1** (ITSO, Medium): raw git stderr is stored in `runs.delivery_error` and printed, not
  sanitized, contrary to D-12; the G2 note's "coded, sanitized reason" claim is inaccurate
  (truncation only). Owner: implement. Reopen: at integration review / before `prod`.
- **R-a**: the manual `deliver` command does not clear a recorded `delivery_error` on success, so
  the printed retry command leaves the run showing `delivery failed` after a successful manual
  retry (self-recorded in the G2 note and release notes). Owner: implement (G2 follow-up).
  Reopen: at integration review.
- **R-b** (OD-7): browser screenshots per explanation kind, analysis table, and all item-4
  browser/CDP checks were not run. Owner: VERIFY-full-suite. Reopen: when browser tooling is
  available.
- **R-d** (OD-3/OD-5): frozen version tests (`tests/test_release_docs.py`,
  `tests/test_orchestration_phase_migration.py`) assert `v2.9.6` against the `v2.9.7` first row.
  Owner: DOC-release. Reopen: at integration review.
- **R-g**: the full suite was not run to completion on either host at the final SHA (the VERIFY
  note records this honestly). Owner: VERIFY-full-suite. Reopen: at integration review.
- **R-2** (ITSO, Low): §1 vulnerability-intelligence consultation gap. Owner: ITSO/primary.
  Reopen: before `prod`.
- **R-3** (ITSO, Low): `subagent_type` persisted unvalidated. Owner: developer. Reopen: when
  bounds are added or the acceptance is documented.

## Minor observations (not findings)

- The explanation renders "1 tasks, at most 4 at once" for N=1 (template literal; cosmetic).
- `overlay_flow`'s docstring still describes an "unidentified" map row although helpers are
  now skipped.
- `explain_tasks_serial_parallel` returns the parallel wording when `parallel.schedule` raises
  `PlanError` (e.g. a cycle) — misleading in that edge case.

## Missing evidence (reported, not hidden)

- No test execution was possible in this review step (approval callback denial); no pass claim
  was independently re-verified by execution.
- Full suite not completed on either host; Windows/WSL claims unreconciled (B1).
- Browser screenshots of items 1, 2 and 4 not captured (OD-7).
- Item 4 (WebGL2) not implemented (OD-6) — an open decision, not a finding.
