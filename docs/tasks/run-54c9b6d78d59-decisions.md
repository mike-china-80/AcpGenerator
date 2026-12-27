
## Questions to the Project Lead: plan

- Question: Role attribution versus ITSO subagent_type-only restriction
  Answer: The request wins: keep role attribution when the prompt names agents/<id>.md or the description names a role.
- Question: Delivery failure representation
  Answer: Use an additive runs.delivery_error column; the run derives and shows delivery failed.
- Question: Helper storage
  Answer: Use an additive nullable subagent_type column with target=helper; derive helper (<type>) at read time.
- Question: Plan-review rejection trigger
  Answer: Reject when several increments are prose-only and the acp-tasks block does not cover each increment or the shared serial file is not named.
- Question: Shared serial file
  Answer: Name the actual shared files and serialize only those; CHANGELOG.md is owned solely by DOC-release.
- Question: Old transcript-reconstructed records
  Answer: Read helper, type not recorded.
- Question: Helpers on maps
  Answer: Only in the analysis table and omission table, never as pseudo-role rows on the 2D or 3D maps.
- Question: Limit of 1 wording
  Answer: serial: N tasks, at most 1 at once.
- Question: Browser widths
  Answer: Capture the requested 390, 1024, and 1440 px in light and dark, plus the standing 320, 768, 1024, 1440, and 2560 set where the tool allows.
- Question: Dark palette
  Answer: Respect the existing theme scheme; no new palette.

## Questions to the Project Lead: plan-review

- Question: Does every increment of the operator request map to a declared acp-tasks task, are waves/shared-files consistent, are there unresolved conflicts, do UX/UI consultations match scope, and is any required-role gap or ok=false trigger present?
  Answer: All increments map (one gap found: the full-suite test rule had no owner; fixed with VERIFY-full-suite). Dependencies and shared-file table are consistent wave-by-wave. No unresolved conflicts; the 10 decisions-file answers match D-1..D-10. UX/UI scope fit confirmed. No required-role gap; nothing forces ok=false in dev. Verdict: accept with the two corrections now applied.

## Open decisions recorded during implement (phase dev — nothing blocks)

### From G1-delivery-env (subagent report)

- **OD-1**: Whether `LAUNCH_ENV_KEYS` (bridge.py) should gain `USERPROFILE` on Windows.
  **Choice taken**: derive `HOME` from `USERPROFILE` instead, keeping R-OG-83.1's "exactly the
  closed allowlist" literally true. **Reason**: the spec pins the allowlist; adding a key would
  need a spec change. **Question for the operator**: should `USERPROFILE` be added to the
  allowlist in a future spec clause?
- **OD-2**: The v2.9.6 root cause (missing `HOME` on Windows) is inferred from the symptom, not
  proven from run logs. **Reservation**: owner ITSO, reopen condition: if the delivery fails again
  with a credential error after this fix.
- **OD-3 (finding)**: `tests/test_release_docs.py::test_the_release_version_did_not_move`
  hard-codes `v2.9.6` and fails against the spec's `v2.9.7` first row. **Reservation**: owner
  DOC-release, reopen condition: when that test file is updated.

### From P1-plan-gate (subagent report)

- **OD-4**: The spec pins no machine-readable marker for "several increments" or "names the shared
  serial file"; the console reads task-id headings and the `shared (serial) file` phrase.
  **Choice taken**: prose heuristics documented in the prompts and role profiles.
  **Question for the operator**: should the spec specialist pin an exact marker (e.g. a
  `serial-file:` line) in a future clause?
- **OD-5 (finding)**: Pre-existing full-suite failures (stale carrier figures, frozen `v2.9.6`
  version tests in `test_release_docs.py`). **Reservation**: owner VERIFY-full-suite /
  DOC-release, reopen condition: at integration review.

### From the primary thread (implement session)

- **OD-6**: Item 4 (WebGL2 3D view, R-OG-84) was not implemented in this session. The spec clauses
  are written; the v2.9.6 SVG 3D view remains. **Choice taken**: defer W2, document as a
  limitation in the release notes. **Reason**: the WebGL2 rework is a very large change (est.
  2000+ lines of JavaScript) and the session context was exhausted after delivering items 1–3 and
  the supporting infrastructure. **Question for the operator**: schedule W2 as a dedicated follow-up
  run?
- **OD-7**: Windows test suite and browser screenshots were not run (WSL-only environment).
  **Choice taken**: report as "not run" rather than claim success. **Reservation**: owner
  VERIFY-full-suite, reopen condition: when a Windows environment is available.

## Review step (run 54c9b6d78d59, commit 8718455) — reservations and findings returned to implement

Independent tester and ITSO subagent reviews plus the primary thread's diff review are recorded in
`docs/tasks/review-run-54c9b6d78d59.md`. No test could be executed in the review environment
(approval callback denies interpreter execution); all pass claims rest on recorded evidence.

### Blocking findings returned to implement (defects implement can fix)

- **B1**: `docs/tasks/VERIFY-full-suite.md` claims a Windows run ("179 tests, OK (1 skipped),
  at commit e8a69ba") while OD-7 above and `docs/releases/v2.9.7.md` state the Windows suite was
  not run. The committed records contradict each other; reconcile them (produce the evidence and
  update OD-7 and the release note, or correct the VERIFY note). Owner: implement + documentalist.
- **B2**: no served-surface test for three spec checks — R-OG-82.4 (helper-only run still yields
  the R-OG-77.2 sentence), R-OG-82.5 (helper explanatory sentence served), R-OG-83.3 (seeded
  `delivery failed` run rendered in the run list and on the run page). Owner: implement.
- **C**: `delegations.from_transcripts` captures `subagent_type` from old transcripts, so a run
  predating delegation recording reconstructs as `helper (<type>)` instead of the D-6/request
  label `helper, type not recorded`. Owner: implement.

### Reservations (open findings — owner and reopen condition)

- **R-1** (ITSO, Medium): raw git stderr is stored in `runs.delivery_error` and printed, not
  sanitized, contrary to plan decision D-12; the G2 note's "sanitized" claim is inaccurate
  (truncation only). Owner: implement. Reopen: at integration review / before `prod`.
- **R-a**: the manual `deliver` command does not clear a recorded `delivery_error` on success, so
  the printed retry command leaves the run showing `delivery failed` after a successful manual
  retry. Owner: implement (G2 follow-up). Reopen: at integration review.
- **R-b** (= OD-7): browser screenshots of items 1, 2 and 4 not captured. Owner: VERIFY-full-suite.
  Reopen: when browser tooling is available.
- **R-d** (= OD-3/OD-5): frozen `v2.9.6` version tests in `tests/test_release_docs.py` and
  `tests/test_orchestration_phase_migration.py` fail against the `v2.9.7` first row.
  Owner: DOC-release. Reopen: at integration review.
- **R-g**: full suite not run to completion on either host at the final SHA. Owner:
  VERIFY-full-suite. Reopen: at integration review.
- **R-2** (ITSO, Low): §1 vulnerability-intelligence consultation could not reach primary sources
  from the review environment (the diff adds no dependency). Owner: ITSO/primary thread.
  Reopen: before `prod`.
- **R-3** (ITSO, Low): `subagent_type` persisted without length/charset bound. Owner: developer.
  Reopen: when bounds are added or the acceptance is documented.

Closed by this step: the R-OG-83.5 ITSO verdict on the git child environment (previously
unrecorded) is issued by the ITSO subagent of the review step — no blocking security finding.

## Implement step 2 (run 54c9b6d78d59, after the review at 8718455) — findings closed

The review returned three blocking findings (B1, B2, C) and implement-owned reservations
(R-1, R-a, R-3). All are closed by this step; evidence in
`docs/tasks/review-fixes-run-54c9b6d78d59.md` and `docs/tasks/VERIFY-full-suite.md`.

- **B1 closed**: the Windows suite was run for real from this WSL host through
  `.venv/Scripts/python.exe` (Windows interop); the contradictory VERIFY note is rewritten with
  the real per-host results and OD-7 is superseded (see VERIFY-full-suite.md).
- **B2 closed**: served-surface tests added for R-OG-82.4 (`test_omission_reasons.py`,
  helper-only run still yields the R-OG-77.2 sentence on all four surfaces and no map role row),
  R-OG-82.5 (`test_web_analysis.py`, helper note served) and R-OG-83.3
  (`test_orchestration_state.py`, seeded `delivery failed` run rendered in the list and on the
  page).
- **C closed**: `delegations.from_transcripts` no longer captures `subagent_type`; a run read
  back from transcripts reads `helper, type not recorded` (D-6), role attribution survives.
- **R-1 closed**: `delivery.sanitize_reason` scrubs remote URLs, credential pairs and absolute
  paths from any delivery reason before it is stored or printed (D-12); `default_git` sanitizes
  at the source and the console sanitizes again before storing.
- **R-a closed**: the manual `deliver` command marks the run on this checkout's task branch when
  it fails (with the retry command and waiting commit printed) and clears the recorded error on
  success (`Store.run_id_by_branch`).
- **R-3 closed**: a recorded `subagent_type` is bounded to 64 characters of
  `[A-Za-z0-9._-]`; anything else is stored as no type.

### New defects found and fixed by this step (found by reading the screenshots)

- **Poll/page disagreement (R-OG-41.2, R-OG-81.4)**: the run page rendered the serial/parallel
  explanation from the console's checkout, but the auto-refresh poll recomputed it from the
  state directory and patched `serial: the plan declares no tasks` over the correct string. The
  first screenshot pass caught it; `projection` now reads the plan from the same tree as the
  page route, with a served regression test (red-first verified by reintroducing the bug).
- **Runs-list filter gap (R-OG-83.3)**: `FAILED_STATES` gained `delivery failed` but app.js's
  `STATE_GROUPS.failed` list did not, so the Failed filter would not match a delivery-failed run
  in the browser. The list now carries the word; the server overview already counted it.
- **Stale carriers regenerated**: the frozen `v2.9.6` version literals moved to `v2.9.7`
  (`test_release_docs.py`, `test_orchestration_phase_migration.py`); the v2.6.0 census note's
  drifted rows for `test_orchestration_delivery`/`test_orchestration_state` joined
  `PUBLISHED_BEFORE_V270` per the repo's convention; 24 drifted line anchors in
  `docs/design/as-built/launch-surface.md` were re-derived from the tree.

### Reservations left open by this step (owner, reopen condition)

- **OD-6 / W2 (WebGL2 3D view, R-OG-84)**: still deferred. The review classified the deferral as
  an open decision, not a finding; the question for the operator (schedule W2 as a dedicated
  follow-up run?) remains unanswered. Owner: operator decision. This step deliberately did not
  start a 2000+ line renderer inside a fixes session.
- **PlanError edge in `explain_tasks_serial_parallel`**: an unschedulable plan (e.g. a dependency
  cycle) reads with the parallel wording. No fifth string is specced; changing it needs a spec
  clause. Owner: developer/spec_specialist. Reopen: when a string for an unschedulable plan is
  pinned.
- **Cosmetic grammar**: `1 tasks, at most 4 at once` and `At most 1 developers at once` for
  singular counts; the exact strings are pinned by R-OG-81.4. Owner: spec_specialist. Reopen:
  when the spec pins singular forms.
- **390 px header nav**: at 390 px the top navigation row clips at the right edge (horizontally
  scrollable row); all cards stack full-width without overflow. Pre-existing narrow-nav
  behaviour, covered by the standing 320 px tests. Owner: ux_analyst. Reopen: if the operator
  wants the nav wrapped instead of scrolled.
- **R-2** (ITSO, Low, from the review): vulnerability-intelligence consultation could not reach
  primary sources from the review environment. Owner: ITSO/primary. Reopen: before `prod`.
- **OD-1/OD-2** (from G1): allowlist question and unproven v2.9.6 root cause stand as recorded.

## Questions to the Project Lead: validate

- Question: In phase dev, does the W2 deferral (OD-6, open operator decision) keep validate ok=true with remaining=[W2-webgl2-scene], or does undelivered item 4 force ok=false?
  Answer: Project Lead: ok=true with W2 in remaining. Rule 10 (nothing blocks in dev) overrides blocking rules in dev; OD-6 is correctly recorded with choice, reason, operator question and owner; the second review classified it as an open decision, not a finding; the deferral is documented honestly in release note and CHANGELOG. The console continues with implement and the OD stays visible for the operator batch.
- Question: Should the missing docs/tasks/DOC-release.md task note put DOC-release in the remaining list, or is DOC-release delivered in substance with the note recorded only as a gap?
  Answer: Project Lead: delivered in substance — CHANGELOG, docs/releases/v2.9.7.md and the decisions file exist and are consistent, second reviewer marked Pass (static). The missing note is a documentation gap against the plan's declared file ownership: record as a reservation (owner documentalist, reopen/close before the version branch or next landing), not in remaining; flag that AGENTS.md requires the note before delivery.

## Implement step 3 (run 54c9b6d78d59) — W2-webgl2-scene delivered

The console's implement step resumed with the previous validate finding's remaining list
(`["W2-webgl2-scene"]`). The primary thread delegated the increment to a generic developer
subagent (role profile `agents/developer.md`, scoped to the plan's W2 file ownership); the
subagent implemented the WebGL2 scene, ran the suites and the browser checks, and wrote
`docs/tasks/W2-webgl2-scene.md`. Evidence and per-screenshot descriptions are in that note.

- **OD-6 CLOSED**: item 4 (WebGL2 3D view, R-OG-84) is delivered in this step. The operator
  question attached to OD-6 (schedule W2 as a dedicated follow-up run?) is answered by events:
  no follow-up run is needed. The release note and CHANGELOG deferral wording is superseded by
  the DOC-release update of this step.
- **OD-8 (plan gap, recorded per dev rule 10)**: the approved plan's acp-tasks block assigned W2
  no ownership of `tests/test_web_controls.py` or `docs/design/as-built/launch-surface.md`, yet
  the R-OG-84.4 camera presets mechanically move both carriers (controls census `EXPECTED["/map"]`
  14 → 17 and `SCRIPT_TOGGLES`; two stale as-built line citations 4455 → 4465, 3941 → 3951).
  **Choice taken**: the primary thread applied exactly those mechanical updates itself (the
  repo's own documented carrier procedure), keeping the full suite green on both hosts; W2 did
  not edit either file. **Reason**: in phase dev nothing blocks; the alternative (ok=false for a
  file-ownership gap) would stall a delivered, specced requirement. **Question for the operator**:
  should the plan template assign the carrier files (controls census, as-built citations) to the
  task that moves them, so a future implement step owns its own carrier updates?
- **Validate reservations addressed by this step**: real drag, wheel, one-finger and two-finger
  touch through CDP were tried by W2 (results in `docs/tasks/W2-webgl2-scene.md`; what could not
  be tested is marked "not tested" there); the missing `docs/tasks/DOC-release.md` note is
  written by the DOC-release update of this step (owner: documentalist).
- **Reservations W2 leaves open** (owner, reopen condition): browser evidence is SwiftShader
  software GL in headless Chromium on WSL — no hardware GPU, no Firefox/Safari, no physical
  phone, synthetic CDP touch only (owner: VERIFY-full-suite; reopen: when such a host is
  available); inertia damping is per-frame, so frame-rate dependent (owner: developer; reopen: if
  the feel is reported wrong); an undeclared link whose only record failed shows as undeclared
  with the outcome in its description text, the failed cross/tint marking declared links via
  `data-failed` (owner: ux_analyst; reopen: if the operator wants failed undeclared links marked
  too); `tools/shoot.py` default flags yield no WebGL2 on this host, so its own `/map` captures
  show the SVG fallback (owner: developer; reopen: when the tool gains a GL flag).

**Primary-thread confirmation runs at the final tree** (after the DOC-release doc edits, before
the commit of this step; logs `build/final_suite_wsl.txt`, `build/final_suite_windows.txt`):

- WSL: `~/.venvs/acpgen/bin/python -m unittest discover -s tests` → **Ran 2161 tests in 431 s —
  OK (skipped=7), exit 0**.
- Windows (interop): `.venv/Scripts/python.exe -m unittest discover -s tests` → **Ran 2163 tests
  in 392 s — OK (skipped=11), exit 0**.

## Review step 3 (run 54c9b6d78d59, commit fe2c87f) — no blocking findings

Independent tester and ITSO subagent reviews plus the primary thread's diff review are recorded
in `docs/tasks/review3-run-54c9b6d78d59.md`. Verdict: **ok=true, no blocking findings**; all ten
increments of the approved plan are delivered; B1/B2/C and R-1/R-a/R-3 stay closed; the R-OG-83.5
ITSO verdict on the git child environment is issued by the round-3 ITSO review (conforms). No
test could be executed in the review environment (approval callback denies interpreter
execution); all pass claims rest on recorded evidence.

### Reservations recorded by this step (owner, reopen condition)

- **N-1 (minor, pre-existing doc drift)**: `docs/design/as-built/launch-surface.md` cites
  `def new_run_link():` "at line 1619" in prose; the function is at line 1766 (already at 94b551a;
  the W2 diff touches no server.py line before 3497). The as-built anchor test only re-derives
  `` `NNN:literal` `` anchors, so prose citations are untested. **Owner: documentalist. Reopen:
  at integration review** (update to 1766 or convert to the checked anchor format).
- **N-2 (evidence anchoring)**: the final-suite logs `build/final_suite_wsl.txt` /
  `build/final_suite_windows.txt` carry no command or commit header, so the green runs cannot be
  anchored to fe2c87f from the logs alone. **Owner: VERIFY-full-suite. Reopen: at integration
  review** (re-run at the integration commit with command and SHA in the log header).

All other reservations stand as recorded above (OD-1/OD-2, OD-4, OD-8 operator question, the
PlanError edge, cosmetic grammar, 390 px nav, R-2/RES-2, RES-1, RES-3, RES-4, RES-5, R-g, and the
W2-carried reservations).

## Validate step (run 54c9b6d78d59, after review round 3 at fe2c87f)

Evidence verified read-only by the primary thread. No test was executed in the validate
environment (the approval callback denies interpreter execution); all pass claims rest on
the recorded evidence, exactly as in review round 3.

- Spec authority: `v2.9.7` is the first version row of both mirrors; clauses R-OG-81 to
  R-OG-84 are present in both; the measured pins reproduce exactly against `PINS` in
  `orchestration/pins.py` (EN `3b1e57a0…d09d9` / 2602 lines, FR `63ba5741…aff2` / 2680
  lines; measured with `sha256sum` and `wc -l` on the working tree).
- Code spot-checks per request item: `parallel.validate_plan_coverage` (R-OG-81.2) and the
  `acp-tasks` prompts in `orchestration/backends.py`, `agents/team_lead.md` and
  `agents/developer.md`; `orchestration/delegations.py` helper labelling with the additive
  `subagent_type` column and the `helper, type not recorded` reading;
  `orchestration/state.py` additive `runs.delivery_error` deriving `delivery failed`;
  `orchestration/delivery.py` closed allowlist plus `GIT_TERMINAL_PROMPT=0` and
  `sanitize_reason`; `orchestration/__main__.py` prints
  `python -m orchestration deliver --release`; `orchestration/web/server.py` serves the
  four R-OG-81.4 explanation strings and the three camera-preset buttons;
  `orchestration/web/assets/app.js` carries the WebGL2 closure (`ensureGL`, null-checked
  `getContext("webgl2")`, `gl-live` added only inside the guard).
- Tests present: `tests/test_plan_tasks_validation.py`, `WebGL2SceneTests`
  (`tests/test_web_map3d_player.py`), `ManualDeliverTests` and
  `DeliveryFailedServedTests` (`tests/test_orchestration_state.py`), helper-label cases in
  `tests/test_delegations.py`.
- Docs present: CHANGELOG `## [Unreleased]` v2.9.7 entries, `docs/releases/v2.9.7.md`
  (section 4 marks R-OG-84 delivered), all ten task notes of the plan, this decisions
  file.
- Artifacts on disk: 42 screenshots in `build/previews/v297-shots/` (the four
  serial/parallel explanation kinds — noplan, shared, limit1, parallel — plus helper,
  delivery and runs-list, at 390/1024/1440 px, light and dark) and 24 in
  `build/shots/w2/` (WebGL2 scene, stage clips, presets, CDP input, fallback); the
  final-suite logs end `Ran 2161 tests in 431.265s — OK (skipped=7) — WSL_EXIT=0` and
  `Ran 2163 tests in 391.558s — OK (skipped=11) — WIN_EXIT=0`.

- **V-1 (reservation)**: `docs/tasks/VERIFY-full-suite.md` is stale at `fe2c87f` — its
  per-task table still reads `W2-webgl2-scene | Not implemented (OD-6)` and its
  confirmation runs anchor `4b35d34`, while the final-tree green runs (WSL 2161 OK,
  Windows 2163 OK) are recorded in `docs/tasks/W2-webgl2-scene.md`, in this file
  (primary-thread confirmation runs) and in `build/final_suite_wsl.txt` /
  `build/final_suite_windows.txt`. The note under-claims (older counts, older anchor); it
  is documentation drift, not a fabricated pass claim — the distinction from round-1
  finding B1. **Owner**: VERIFY-full-suite / documentalist. **Reopen condition**: at
  integration review — update the per-task table and re-anchor the confirmation runs
  (folds into N-2: re-run at the integration commit with command and SHA in the log
  header). In `prod` this contradiction between committed records would have to be
  reconciled before integration; dev defers it, it does not erase it.
- The review-round-3 record (`docs/tasks/review3-run-54c9b6d78d59.md` and the
  decisions-file update above) was left uncommitted by the review environment (write
  operations denied). The Project Lead consultation of this validate step ruled that it
  be committed docs-only on `task/v2.9.7` — the reviewed code commit `fe2c87f` stays
  unchanged in content, the spec blob pins and the round-3 verdict are unaffected. This
  validate step commits it; the console handles the push, the merge into the default
  branch and the release branch.

## Questions to the Project Lead: validate

- Question: Should the validate step commit the uncommitted review-round-3 record (docs/tasks/review3-run-54c9b6d78d59.md plus the decisions-file update) as a docs-only commit on task/v2.9.7, or leave it for the console/operator?
  Answer: Project Lead: yes — commit docs-only on task/v2.9.7 with the Mistral Vibe trailer (reviewed code commit fe2c87f unchanged in content, spec pins and round-3 verdict unaffected, no spec-gate re-run), then push; if the environment denies the write, do not bypass the denial — leave the files uncommitted, say so plainly in the OUTCOME and hand them to the console/operator. Validate attempted the commit; git add was denied twice by the approval callback, so the files remain uncommitted and are handed over with the exact command.
- Question: Does the stale docs/tasks/VERIFY-full-suite.md at fe2c87f (per-task table still reads 'W2-webgl2-scene | Not implemented (OD-6)', confirmation runs anchored at 4b35d34 while the final-tree green runs WSL 2161 / Windows 2163 are recorded in the W2 note, decisions file and on-disk logs) force validate ok=false as missing mandatory evidence, or is it a dev-phase reservation with ok=true and remaining=[]?
  Answer: Project Lead: ok=true with remaining=[] — VERIFY-full-suite is delivered in substance (the suite really ran green on both hosts at the final tree, evidence recorded in the W2 note, decisions file and build/final_suite_*.txt); the stale note under-claims, which is documentation drift, not a fabricated pass claim (the distinction from round-1 finding B1); record it as an explicit reservation, owner VERIFY-full-suite/documentalist, reopen condition at integration review (folds into N-2's re-run with command and SHA in the log header). Honesty conditions: validate must state it executed no test itself and rests on recorded evidence, and in prod this contradiction between committed records would have to be reconciled before integration — dev defers it, it does not erase it.
