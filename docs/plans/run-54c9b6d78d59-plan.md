# Plan of run 54c9b6d78d59

Written by the orchestration console from the `plan-review` step (passed), phase dev.

## Request

Release v2.9.7: fix what the v2.9.6 run showed. Work in phase dev. Nothing blocks in dev: record open decisions in docs/tasks/run-<RUN_ID>-decisions.md and go on. Resume after each usage-limit stop.

Rules for the whole run
- Spec first (R-OG-81 and following, EN and FR, own pin commit, version row v2.9.7 first), as in AGENTS.md.
- RUN THE TESTS (full suite, Windows and WSL) and report the real result; never claim a test passed that was not run. Anything visual is checked in a real browser with tools/shoot.py and by reading the screenshots.
- Do not delete any branch. Keep CHANGELOG.md, docs/tasks/<id>.md and docs/releases/v2.9.7.md up to date.

1. Implementation never ran in parallel
- Seen in run 86e31290bc59: the plan said "One developer writes at a time" and contained no acp-tasks block, so the console ran implement as one claude attempt (26 min, developers called one after another). The console only parallelises a plan that declares its tasks in an acp-tasks block with the files each task owns (parallel.parse_tasks).
- The plan step and the plan-review step must say, for the increments of a plan: which ones own disjoint files and can run at once (declared in an acp-tasks block with id, depends_on, files), and which ones share a file and must be serial, naming the shared file. Update the plan prompt, agents/team_lead.md and agents/developer.md, and make plan-review reject a plan with several increments that declares neither a block nor the shared file that forces serial work.
- The run page says why implement was serial or parallel: "serial: the plan declares no tasks", "serial: tasks T2 and T3 both own <file>", or "N tasks, at most M at once". Spec clause, tests with plans of each kind, a screenshot of each.
- Measure and record, in the task note, how long a run of this size takes serial and parallel on a stub, so the gain is known.

2. "unidentified" delegations
- The analysis table shows 20 delegations with the role "unidentified". The transcripts show why: the team lead calls generic helpers (subagent_type general-purpose, Explore or claude) that name no role file, so delegations.identify finds no role.
- Show such a delegation as "helper (<subagent_type>)" instead of "unidentified", keep the subagent type in the record (the type only, nothing of the prompt), and say on the page what a helper is: a generic agent doing exploration or work for the team lead, not one of the twelve roles. Runs recorded before this release read "helper, type not recorded".
- Where the prompt names a role file (agents/<id>.md) or the description a role, keep attributing it to that role. The flow table and the omission reasons (R-OG-77) must not count a helper as the delegation of any role. Test with the three subagent types and an old record; screenshot of the table.

3. Delivery failed after "Run completed"
- At the end of run 86e31290bc59 the console printed "git push origin task/... failed: Access to the path 'C:\Windows\system-commandline-sentinel-files' is denied. could not read Username for 'https://github.com'". The run was marked completed, nothing was merged, and the operator had to merge by hand.
- Find why the git child of delivery has no credentials (its environment, its working directory, the credential helper) and fix it without passing any secret, token or password through the console and without a shell string. A delivery that fails must leave the run marked "delivery failed", say so in the run list and on the run page, and print the exact command to retry (python -m orchestration deliver --release) and which commit is waiting. Spec clause, test with a stub git that refuses the push, ITSO review of the environment the git child gets.

4. A better 3D view
- The v2.9.6 view is still not convincing. Rework it until it reads as a real 3D scene: real lighting on the spheres (diffuse and specular, one light that does not turn with the scene), soft shadows on the floor, arcs drawn as tubes with shading and a clear start and end, depth fog, atmospheric colour by phase, axes gizmo with the labels phase, role, model, smooth inertial rotation with damping, double-click to focus a node and fly the camera to it, camera presets (front, top, side, reset), labels that never overlap (leader lines), highlight of the node and its arcs on hover or focus, a clear difference between used, omitted and failed.
- Use plain WebGL2 written in the console's own script, with the SVG view kept as the fallback when WebGL is missing, and the 2D map and the list authoritative (R-OG-63.4). No library, no remote asset, CSP unchanged, works offline, prefers-reduced-motion respected, usable on a phone with touch (one finger turns, two fingers zoom), reachable by keyboard.
- Check it in a real browser at 390, 1024 and 1440 px, light and dark, read every screenshot and describe it in the task note; try real drag, wheel and touch through CDP and mark what was not tested.

Done means: all items delivered or explained, the full suite green on Windows and WSL (or each failure named with its cause), the screenshots of items 1, 2 and 4 read and described in the task note, v2.9.7 integrated into main with --no-ff, and the release note written. If delivery fails again, say so plainly and print the command to run.

## Plan

I'll start by reading the draft plan and its Reconnaissance section.Let me check for run-specific contribution files and the decisions file.The draft plan and decisions file are in place. Now I'll verify the Reconnaissance claims against the actual code before finalizing the review.Reconnaissance verified against the tree: pin hashes and line counts match, spec headings exist, no WebGL in `app.js` yet, `WIDTHS` lacks 390, and there is no `delivery failed` state. Now I'll dispatch the Project Lead consultation as required for this review step.The Project Lead review is complete: the plan is accepted with two corrections — (1) the "RUN THE TESTS full suite" rule needs a declared owner task, and (2) W1's acceptance must explicitly require a screenshot per explanation kind. I verified the Reconnaissance against the tree (pin hashes, line counts, spec headings, no WebGL yet, no 390 px width, no `delivery failed` state all match). No files were modified; the revised plan below is what the console saves.

# Plan of run 54c9b6d78d59 — release v2.9.7 (phase dev) — revised at plan-review

## Request

Release v2.9.7: fix what the v2.9.6 run showed.

1. Implementation never ran in parallel: the plan and plan-review steps must declare and verify an `acp-tasks` block, plan-review must reject a multi-increment plan that declares neither a block nor the shared file forcing serial work, the run page must explain serial versus parallel, and serial versus parallel must be measured on a stub.
2. "unidentified" delegations must become `helper (<subagent_type>)`; old records read `helper, type not recorded`; helpers never count as a role delegation for R-OG-77.
3. A failed delivery must mark the run `delivery failed`, show it in the run list and run page, and print `python -m orchestration deliver --release` plus the waiting commit.
4. The 3D view must become a real WebGL2 scene in the console's own script, with the SVG view as fallback, 2D map and list authoritative, no library, no remote asset, CSP unchanged, offline, touch and keyboard usable.

Phase `dev`: nothing blocks. Open decisions are recorded in `docs/tasks/run-54c9b6d78d59-decisions.md`. The run resumes after each usage-limit stop.

## Context

The v2.9.6 run showed four concrete gaps:

- the plan said "one developer at a time" and contained no `acp-tasks` block, so the console ran implement as one serial attempt;
- generic helper subagents were recorded as `unidentified`;
- the delivery git child failed after "Run completed", the run stayed `completed`, and nothing was merged;
- the 3D view is still an SVG perspective projection, not a convincing 3D scene.

The current spec authority is `spec/orchestrator_gui.md` with mirror `spec/orchestrator_gui.fr.md`. The first version row is still `v2.9.6`; the new first row must be `v2.9.7` in both files. The current pin is `PINNED_COMMIT = a9eefe20be8a1d1ac0d5888a2758d23a2b6bb97b` with:

- `spec/orchestrator_gui.md`: sha256 `5ce2b8607da61da9d20a80cd01dbc804d7cf7c24efef924f5303576729cfec16`, 2513 lines;
- `spec/orchestrator_gui.fr.md`: sha256 `5d4e2403d5f1a7566acb8d65dc8e42ccaed2eda9ca4a53b8e05cd85586f8993d`, 2582 lines.

(Verified at plan-review against the working tree: hashes and line counts reproduce.)

## Reconnaissance

### Spec clauses

File: `spec/orchestrator_gui.md` and `spec/orchestrator_gui.fr.md`.

- `### 23. Parallel implementation (R-OG-23)` — R-OG-23.1 to 23.8: plan task declaration, waves, worktrees, merges, task state, run-page task list.
- `### 29. Delivery from the launch window (R-OG-29)` — R-OG-29.1 to 29.3: delivery gates and failure behaviour.
- `### 54. The Runs page shows runs (R-OG-54)` and `### 57. Mark a run failed (R-OG-57)` — run list state and failed-run state.
- `### 63. Who talks to whom, and in which phase: a map in 2D then 3D (R-OG-63)` — R-OG-63.1 to 63.4, including 2D authority and 3D fallback.
- `### 64. Who really talked to whom in a run (R-OG-64)` — R-OG-64.1 to 64.4, delegation records and `unidentified`.
- `### 68. The analysis of a run: who was invoked (R-OG-68)` — analysis table and the three source cases.
- `### 69. The 3D view replays a run and the declared flow (R-OG-69)` — playback kept.
- `### 70. Why a run differed from the declared flow (R-OG-70)` — one sentence per renderer.
- `### 76. The 3D view is a three-dimensional graphic (R-OG-76)` — current SVG 3D contract and input rules.
- `### 77. Why a step or a link was left out (R-OG-77)` — omission reasons and evidence.
- `## Version and changelog` — first row must become `v2.9.7` in both mirrors.

### Files and functions

- `orchestration/parallel.py`: `TASKS_BLOCK_RE`, `parse_tasks`, `schedule`, `overlaps`, `run_waves`, `parse_max_parallel`.
- `orchestration/__main__.py`: `declared_tasks`, `run_declared_tasks`, the implement branch of `execute_step`, the automatic delivery block around lines 1247–1262, and the `deliver` command around lines 1331–1342.
- `orchestration/backends.py`: `STEP_TASKS` plan and plan-review prompts around lines 460–520; `SUBAGENT_TOOLS` around line 300.
- `orchestration/delegations.py`: `UNIDENTIFIED`, `identify`, `Tracker`, `record`, `rows`, `from_transcripts`.
- `orchestration/delivery.py`: `git_environment`, `default_git`, `deliver`, `DeliveryError` codes.
- `orchestration/state.py`: `runs` DDL and additive migrations, `task_put`, `drop_run`.
- `orchestration/views.py`: `run_state`; `orchestration/web/views_json.py`: state urgency and failed-state tuples.
- `orchestration/web/server.py`: `tasks_block`, `analysis_block`, `overlay_flow`, `explain_difference`, `map_3d`, `map_3d_controls`, `render_run_page`, run-list state rendering.
- `orchestration/web/assets/app.js`: the 3D closure around lines 2654–3296, playback, pointer, wheel, keyboard input.
- `orchestration/web/assets/app.css`: 3D stage, touch action, narrow layout, reduced motion.
- `tools/shoot.py`: `WIDTHS = (320, 768, 1024, 1440, 2560)`, CDP screenshot tool.
- Tests: `tests/test_parallel_implement.py`, `tests/test_implement_parallel_repo.py`, `tests/test_run_page_tasks.py`, `tests/test_delegations.py`, `tests/test_delegation_reason.py`, `tests/test_omission_reasons.py`, `tests/test_orchestration_delivery.py`, `tests/test_orchestration_state.py`, `tests/test_web_map3d_player.py`, `tests/test_static_scans.py`, `tests/test_shoot_tool.py`, `tests/test_spec_blob_pin.py`, `tests/test_spec_authority.py`.

### Facts later steps need

- The current 3D view is SVG; there is no canvas or WebGL code (verified at plan-review: no `webgl`/`canvas` in `app.js`).
- The `delegations` table has no `subagent_type` column; `identify()` falls back to prompt and description text before recording `unidentified`.
- The delivery git child receives only the allowlist `PATH`, `SYSTEMROOT`, `PYTHONPATH`, `HOME`, `LANG` plus `GIT_TERMINAL_PROMPT=0`; it uses `-C <workspace>` and has no `cwd=` argument; credential helpers are not explicitly disabled.
- An automatic delivery failure prints `delivery: ...` and exits 1 without marking the run.
- `views.run_state` derives the state word; there is no `delivery failed` state.
- Only Claude currently reports delegations; other backends report none.
- `tools/shoot.py` does not list 390 px in its default widths; 390 px can be added through CDP emulation or a width flag (`--widths` exists).
- No tests or browser checks were run during this plan step.

## Lessons from earlier reviews

| Class of error | Rule applied here | Acceptance check from the first increment |
|---|---|---|
| A function is unit-tested but no surface calls it | Each clause is proved on the served page or CLI | Every feature test asserts on rendered HTML, a route reply, or CLI output |
| Work is judged with tests and browser never run | An unrun check is "not run" | Each result states host, interpreter, command, and SHA |
| Findings are lost to plan mode, a usage limit, or a missing OUTCOME | Increments can be resumed and are recorded | Commit and push each increment; the task note lists what is done; findings go in the decisions file; the last line is `OUTCOME` |
| A check cannot fail | Red first | Each new test is run on the pre-change code and the failure recorded |
| Figures, line numbers, or blobs do not reproduce | No hand-copied figure | Figures carry their command and SHA; cite headings; one place per figure |
| Notes claim what the code does not do | The documentalist checks each claim | A claim-to-test list before the final review |
| Flaky gate: unjoined threads, open stores, leftover files | Join and close everything | Full suite twice per host at the final SHA |
| Unbounded child process or request | Total deadline, kill the whole tree | A hanging stub with a grandchild leaves no process |
| A refusal writes something, or leaks a path or traceback | A refusal changes nothing | File snapshot before and after; sentinel secrets absent |
| An assertion is weakened to pass | Expectations change only when wrong | Each change is justified in the task note |
| The pin moves together with the write | The pin has its own commit | `test_spec_blob_pin` passes after it |
| Carrier figures go stale: counts, line numbers, skip lists | Regenerate from the tree | Every figure is reproduced by review and carries its command and SHA |
| The plan says "serial" but declares no `acp-tasks` block | The plan declares a block or the shared serial file | plan-review rejects a multi-increment plan that declares neither |
| A delivery failure is not persisted | The run is marked `delivery failed` | Run list and run page show it; retry command and waiting commit are printed |
| A helper is labelled `unidentified` | Additive `subagent_type` column; label `helper (<type>)` | Three subagent types and an old record are tested; helpers are not counted as role delegations |
| The 3D view is not a real 3D scene | WebGL2 primary, SVG fallback | Browser screenshots at 390/1024/1440 px, light and dark, read and described |

## Specialist contributions

| Role | Contribution |
|---|---|
| Project Lead (`team_lead`) | Coordination note, reconciliation of the ten material conflicts, and the plan-review consultation recorded in this step (mapping, consistency, UX/UI fit, no required-role gap; two corrections applied below) |
| Functional Analyst (`analyst`) | Functional requirements, open questions, recommended options, acceptance criteria |
| Architect (`architect`) | Design note: plan-review gate, helper labelling, delivery state, WebGL2 renderer split |
| Spec Specialist (`spec_specialist`) | Framing and proposed clauses R-OG-81 to R-OG-84, EN/FR parity, pin procedure |
| DBA/DWH Specialist (`dba_dwh_specialist`) | Additive schema recommendations: `delegations.subagent_type`, `runs.delivery_error`, task timing columns; `drop_run` finding |
| ITSO (`itso`) | Security controls for git child environment, delivery failure messages, helper labelling, WebGL2 CSP/offline |
| Developer (`developer`) | Implementation feasibility, increments, file ownership, acp-tasks block |
| Tester (`tester`) | Acceptance checks AC-1.1 to AC-4.8, browser and CDP verification strategy |
| Documentalist (`documentalist`) | Plan file, decisions file, task notes, CHANGELOG, release note structure |
| UX Analyst (`ux_analyst`) | UX flow contract, exact wording, terminology map — in scope: items 1, 2 and 4 change page wording and labels |
| UI Designer (`ui_designer`) | Visual and interaction contract for the WebGL2 scene and run-page wording — in scope: item 4 is a visual deliverable, consulted after the UX flow contract |
| Operator Delegate (`operator_delegate`) | No impact: no operator decision without an endorsed recommended option remains; all recorded answers are rule-determined |

No required-role gap. UX/UI fit confirmed at plan-review: items 1, 2 and 4 touch user interaction or visuals, so `ux_analyst` then `ui_designer` were correctly consulted; only `operator_delegate` is no-impact, with reason.

## Material decisions and decisions to record

| ID | Decision | Reason |
|---|---|---|
| D-1 | Role attribution wins over the ITSO subagent-type-only restriction | The request explicitly requires keeping role attribution when the prompt names `agents/<id>.md` or the description names a role |
| D-2 | Delivery failure is stored in an additive `runs.delivery_error` column; the run derives and shows `delivery failed` | The request explicitly requires the run to be marked `delivery failed` in the run list and run page |
| D-3 | Helper storage uses an additive nullable `delegations.subagent_type` column with `target='helper'`; the label is derived at read time | Keeps `target` clean and queryable; old rows read `helper, type not recorded` |
| D-4 | plan-review rejects when several increments are declared only in prose and the `acp-tasks` block does not cover each increment or the shared serial file is not named | Matches the request wording |
| D-5 | Shared serial files are the actual shared files (`server.py`, `app.js`, `state.py`, `delivery.py`, `__main__.py`); `CHANGELOG.md` is owned solely by the documentation task | A root `CHANGELOG.md` shared by every task would serialize the whole plan |
| D-6 | Old transcript-reconstructed records read `helper, type not recorded` | The request explicitly says runs recorded before this release read that |
| D-7 | Helpers appear only in the analysis table and the omission table, never as pseudo-role rows on the 2D or 3D maps | R-OG-63.2: the map reads from the declared role flow table; helpers are not roles |
| D-8 | When the limit is 1, the page reads `serial: N tasks, at most 1 at once` | UX recommendation; keeps the `serial:` prefix consistent |
| D-9 | Browser checks capture the requested 390, 1024, and 1440 px in light and dark, plus the standing 320, 768, 1024, 1440, 2560 set where the tool allows | Superset of the request; any width the tool cannot capture is marked "not tested" |
| D-10 | The dark scheme respects the existing theme tokens; no new palette | The request asks for light and dark checks within the existing themes |
| D-11 | WebGL2 renders on the main thread from the server-rendered SVG data; the SVG remains the accessibility layer and the fallback | CSP unchanged; no worker or OffscreenCanvas |
| D-12 | Delivery failure messages are coded and sanitized; raw git stderr, paths, remote URLs, and credentials are never stored | ITSO control; fail closed |

## Scope, task order and ownership

The plan declares one `acp-tasks` block. Tasks with disjoint files may run in parallel; tasks sharing a file are serialized in dependency order.

```acp-tasks
[
n  {\"id\": \"S0-spec\", \"depends_on\": [], \"files\": [\"spec/orchestrator_gui.md\", \"spec/orchestrator_gui.fr.md\", \"orchestration/pins.py\", \"tests/test_spec_blob_pin.py\", \"docs/tasks/S0-spec.md\"]},\n  {\"id\": \"P1-plan-gate\", \"depends_on\": [\"S0-spec\"], \"files\": [\"orchestration/parallel.py\", \"orchestration/backends.py\", \"orchestration/__main__.py\", \"agents/team_lead.md\", \"agents/developer.md\", \"tests/test_plan_tasks_validation.py\", \"docs/tasks/P1-plan-gate.md\"]},\n  {\"id\": \"P2-parallel-measure\", \"depends_on\": [\"S0-spec\"], \"files\": [\"tests/test_parallel_implement.py\", \"docs/tasks/P2-parallel-measure.md\"]},\n  {\"id\": \"G1-delivery-env\", \"depends_on\": [\"S0-spec\"], \"files\": [\"orchestration/delivery.py\", \"tests/test_orchestration_delivery.py\", \"docs/tasks/G1-delivery-env.md\"]},\n  {\"id\": \"W1-run-page-explain\", \"depends_on\": [\"P1-plan-gate\"], \"files\": [\"orchestration/web/server.py\", \"orchestration/web/views_json.py\", \"orchestration/web/assets/app.js\", \"tests/test_run_page_tasks.py\", \"docs/tasks/W1-run-page-explain.md\"]},\n  {\"id\": \"D1-helper-labels\", \"depends_on\": [\"W1-run-page-explain\"], \"files\": [\"orchestration/delegations.py\", \"orchestration/state.py\", \"orchestration/web/server.py\", \"orchestration/web/views_json.py\", \"tests/test_delegations.py\", \"tests/test_delegation_reason.py\", \"docs/tasks/D1-helper-labels.md\"]},\n  {\"id\": \"W2-webgl2-scene\", \"depends_on\": [\"W1-run-page-explain\", \"D1-helper-labels\"], \"files\": [\"orchestration/web/assets/app.js\", \"orchestration/web/assets/app.css\", \"orchestration/web/server.py\", \"tests/test_web_map3d_player.py\", \"tests/test_static_scans.py\", \"docs/tasks/W2-webgl2-scene.md\"]},\n  {\"id\": \"G2-delivery-state\", \"depends_on\": [\"P1-plan-gate\", \"G1-delivery-env\", \"D1-helper-labels\"], \"files\": [\"orchestration/state.py\", \"orchestration/__main__.py\", \"orchestration/delivery.py\", \"orchestration/web/reader.py\", \"orchestration/web/views_json.py\", \"tests/test_orchestration_state.py\", \"tests/test_orchestration_delivery.py\", \"docs/tasks/G2-delivery-state.md\"]},\n  {\"id\": \"VERIFY-full-suite\", \"depends_on\": [\"P1-plan-gate\", \"P2-parallel-measure\", \"G1-delivery-env\", \"W1-run-page-explain\", \"D1-helper-labels\", \"W2-webgl2-scene\", \"G2-delivery-state\"], \"files\": [\"docs/tasks/VERIFY-full-suite.md\"]},\n  {\"id\": \"DOC-release\", \"depends_on\": [\"S0-spec\", \"VERIFY-full-suite\"], \"files\": [\"CHANGELOG.md\", \"docs/releases/v2.9.7.md\", \"docs/tasks/DOC-release.md\"]}\n]\n```

### Waves

- Wave 0: `S0-spec`
- Wave 1: `P1-plan-gate`, `P2-parallel-measure`, `G1-delivery-env` in parallel
- Wave 2: `W1-run-page-explain`
- Wave 3: `D1-helper-labels`
- Wave 4: `W2-webgl2-scene` and `G2-delivery-state` in parallel
- Wave 5: `VERIFY-full-suite`
- Wave 6: `DOC-release`

### Shared files that force serial work

| Shared file | Tasks | Consequence |
|---|---|---|
| `orchestration/web/server.py` | `W1`, `D1`, `W2` | Serial: `W1` → `D1` → `W2` |
| `orchestration/web/assets/app.js` | `W1`, `W2` | Serial: `W1` → `W2` |
| `orchestration/web/views_json.py` | `W1`, `D1`, `G2` | Serial: `W1` → `D1` → `G2` |
| `orchestration/state.py` | `D1`, `G2` | Serial: `D1` → `G2` |
| `orchestration/__main__.py` | `P1`, `G2` | Serial: `P1` → `G2` |
| `orchestration/delivery.py` | `G1`, `G2` | Serial: `G1` → `G2` |
| `tests/test_orchestration_delivery.py` | `G1`, `G2` | Serial: `G1` → `G2` |
| `CHANGELOG.md` | `DOC-release` only | Not a shared serial file |

## Spec clauses

New clauses start at R-OG-81. The spec write is `S0-spec`: EN and FR in the same landing, version row `v2.9.7` first in both tables, then a separate pin commit re-pinning `orchestration/pins.py`.

| Id | Content | Amends | Check |
|---|---|---|---|
| R-OG-81.1 | The `plan` step SHALL write exactly one `acp-tasks` block declaring every implementation task with `id`, `depends_on`, and owned `files`. | R-OG-19.4, R-OG-23.1 | A stub plan step produces a block `parallel.parse_tasks` reads back with the same tasks. |
| R-OG-81.2 | The `plan-review` step SHALL validate the block and SHALL reject a plan with several increments that declares neither the block nor the shared serial file, with one `Error:` line. | R-OG-23.1 | A multi-increment prose-only plan is refused; a plan with a block or a named shared file passes. |
| R-OG-81.3 | A shared file SHALL force serial work; overlapping owned files are serialized in plan order. | R-OG-23.1, R-OG-23.2 | A stub plan with two tasks owning one file runs serially even with `N > 1`. |
| R-OG-81.4 | The run page SHALL explain serial versus parallel with the exact strings `serial: the plan declares no tasks`, `serial: tasks T2 and T3 both own <file>`, `serial: N tasks, at most 1 at once`, or `N tasks, at most M at once`. | R-OG-23.7 | Seeded runs of each kind show the exact string; one screenshot per kind. |
| R-OG-81.5 | Serial versus parallel SHALL be measured on a stub and recorded in the task note with duration and peak concurrency. | R-OG-23 new | The task note holds both measured figures. |
| R-OG-82.1 | A delegation whose `subagent_type` is not a role id SHALL be stored as `target='helper'` with the type in an additive `subagent_type` column and displayed as `helper (<subagent_type>)`. | R-OG-64.1 | A stub stream with a generic helper renders `helper (<type>)`. |
| R-OG-82.2 | A record stored before this release, or with no recorded type, SHALL read `helper, type not recorded`. | R-OG-64, R-OG-68 | A seeded legacy record renders that sentence. |
| R-OG-82.3 | Where the prompt names `agents/<id>.md` or the description names a role, the delegation SHALL stay attributed to that role. | R-OG-64.1 | A prompt naming `agents/tester.md` records `tester`, never a helper label. |
| R-OG-82.4 | A helper SHALL never count as a role delegation for R-OG-77 and SHALL appear only in the analysis table and omission table, not as a map role row. | R-OG-70.1, R-OG-77.2, R-OG-63.2 | A run whose only delegation is a helper still yields the R-OG-77.2 sentence for the expected role. |
| R-OG-82.5 | The page SHALL explain that a helper is a generic subagent, not one of the twelve roles. | R-OG-68 | The explanatory sentence is served. |
| R-OG-83.1 | The delivery git child SHALL receive exactly the closed allowlist plus `GIT_TERMINAL_PROMPT=0` and SHALL NOT receive any secret, token, password, or shell string. | R-OG-29.2 | A stub child prints its environment; no credential is present. |
| R-OG-83.2 | A failed delivery SHALL mark the run `delivery failed` through an additive `runs.delivery_error` column. | R-OG-29.2, R-OG-57 | A stub delivery that fails leaves the run in state `delivery failed`. |
| R-OG-83.3 | The Runs page and the run page SHALL show `delivery failed`. | R-OG-54.2 | A seeded `delivery failed` run renders in the list and on its page. |
| R-OG-83.4 | The console SHALL print `python -m orchestration deliver --release` plus the waiting commit. | R-OG-29 new | The printed lines name the command and the waiting commit. |
| R-OG-83.5 | A stub git that refuses the push SHALL be used in tests; the ITSO SHALL review the git child environment. | R-OG-29.2 | The stub refusal test and ITSO verdict are recorded. |
| R-OG-84.1 | The 3D view SHALL be drawn in plain WebGL2 from the console's own same-origin script, with the SVG view as fallback when WebGL2 is unavailable. | R-OG-63.4, R-OG-76.1 | With WebGL2 disabled the fallback draws the same nodes and links. |
| R-OG-84.2 | The 3D view SHALL use no library, no remote asset, no external address, an unchanged CSP, and SHALL work offline. | R-OG-76.7 | A scan finds no external address; the CSP header is unchanged. |
| R-OG-84.3 | The 2D map and the list SHALL stay authoritative; the 3D view SHALL NOT be the only place a relation appears. | R-OG-63.4, R-OG-76.5 | 2D, list, and 3D hold the same nodes and links. |
| R-OG-84.4 | The scene SHALL provide diffuse and specular lighting with one world-fixed light, soft floor shadows, shaded tube arcs with clear start and end, depth fog, atmospheric colour by phase, an axes gizmo labelled `phase`, `role`, `model`, inertial rotation with damping, double-click focus and camera fly, camera presets, labels that never overlap with leader lines, hover or focus highlight, and a clear used/omitted/failed distinction. | R-OG-76.2, R-OG-76.3 | Each feature is visible in a real browser screenshot and described in the task note. |
| R-OG-84.5 | The view SHALL respect `prefers-reduced-motion`, be usable on touch with one finger turning and two fingers zooming, and be reachable by keyboard. | R-OG-76.4 | Real drag, wheel, and touch are tried through CDP; anything not tested is marked "not tested". |
| R-OG-84.6 | The view SHALL be checked in a real browser at 390, 1024, and 1440 px, light and dark, without sideways scroll. | R-OG-76.6 | Screenshots at the three widths are read and described in the task note. |

## Increments and acceptance checks

### S0-spec — spec and pins

Owner: Spec Specialist. Depends on nothing.

- Write R-OG-81 to R-OG-84 in EN and FR.
- Put `v2.9.7` first in both version tables.
- Record HEAD, sha256, and line counts before and after.
- Commit the spec write, then commit the pin separately.
- Acceptance: `test_spec_blob_pin`, `test_spec_authority`, and EN/FR parity tests pass.

### P1-plan-gate — plan and plan-review validation

Owner: Developer. Depends on `S0-spec`.

- Add plan validation in `orchestration/parallel.py` and hook it into the plan and plan-review path.
- Update the plan prompt in `orchestration/backends.py`, `agents/team_lead.md`, and `agents/developer.md`.
- Acceptance: a multi-increment plan with neither an `acp-tasks` block nor a named shared serial file is rejected with one `Error:` line; a plan with a block or a named shared file passes; existing `parse_tasks` refusals are unchanged.

### P2-parallel-measure — serial versus parallel measurement

Owner: Developer. Depends on `S0-spec`.

- Extend the parallel tests with stub tasks that record start and end times.
- Acceptance: the same stub plan measured with `--max-parallel 1` and in parallel records both durations and peak concurrency; the task note holds both figures.

### G1-delivery-env — git child environment

Owner: Developer. Depends on `S0-spec`.

- Audit `orchestration/delivery.py` and `orchestration/bridge.py`.
- Keep the child environment closed; no secret, token, password, or shell string.
- Add a stub git that refuses the push.
- Acceptance: a planted credential in `os.environ` never reaches the child; the stub refusal raises a coded `DeliveryError`; the ITSO reviews the child environment.

### W1-run-page-explain — run-page serial/parallel explanation

Owner: Developer. Depends on `P1-plan-gate`.

- Extend `tasks_block` and the poll in `orchestration/web/server.py`, `orchestration/web/views_json.py`, and `orchestration/web/assets/app.js`.
- Acceptance: seeded runs of each kind show exactly one of the four exact strings; one screenshot per kind is captured with `tools/shoot.py`, read and described in the task note; the table remains read-only and fits 320 px.

### D1-helper-labels — helper delegation labels

Owner: Developer. Depends on `W1-run-page-explain`.

- Add the additive `delegations.subagent_type` column and migration.
- Store `target='helper'` with the type; derive `helper (<type>)` at read time.
- Old records read `helper, type not recorded`.
- Helpers appear only in the analysis table and omission table.
- Acceptance: three subagent types and one old record are tested; role attribution is preserved; helpers are not counted for R-OG-77; a screenshot of the analysis table is read and described.

### W2-webgl2-scene — WebGL2 3D view

Owner: Developer. Depends on `W1-run-page-explain` and `D1-helper-labels`.

- Add a WebGL2 renderer in the console's own `app.js`; keep the SVG renderer as fallback.
- Implement lighting, shadows, tube arcs, fog, atmospheric colour, axes gizmo, inertial rotation, double-click focus, camera presets, non-overlapping labels with leader lines, hover/focus highlight, and used/omitted/failed distinction.
- Keep CSP unchanged, offline, touch and keyboard usable, reduced motion respected.
- Acceptance: browser screenshots at 390, 1024, and 1440 px in light and dark are read and described; real drag, wheel, and touch are tried through CDP; anything not tested is marked "not tested".

### G2-delivery-state — `delivery failed` state

Owner: Developer. Depends on `P1-plan-gate`, `G1-delivery-env`, and `D1-helper-labels`.

- Add the additive `runs.delivery_error` column and migration.
- Mark the run `delivery failed` when delivery fails.
- Show it in the run list and run page.
- Print `python -m orchestration deliver --release` and the waiting commit.
- Acceptance: a stub git refusing the push leaves the run in state `delivery failed`; the run list and run page show it; the retry command and waiting commit are printed; a successful retry clears the error.

### VERIFY-full-suite — full test suite on Windows and WSL

Owner: Tester. Depends on all implementation tasks.

- Run the full suite on Windows (`.venv\\Scripts\\python.exe -m unittest discover -s tests -v`) and on WSL (`~/.venvs/acpgen/bin/python -m unittest discover -s tests -v`), plus 3.11 parity where required; run the full suite twice per host at the final SHA.
- Report the real result per host and interpreter with command and SHA; never claim a test passed that was not run; each failure is named with its cause.
- Run the browser checks of items 1, 2 and 4 with `tools/shoot.py` at the requested widths and themes and read every screenshot into the task notes.
- Acceptance: the suite is green on Windows and WSL, or each failure is named with its cause in `docs/tasks/VERIFY-full-suite.md`; every screenshot of items 1, 2 and 4 is read and described.

### DOC-release — documentation

Owner: Documentalist. Depends on `S0-spec` and `VERIFY-full-suite`.

- Write `docs/tasks/run-54c9b6d78d59-decisions.md` with the decisions and reservations.
- Update `CHANGELOG.md` under `## [Unreleased]`.
- Write `docs/releases/v2.9.7.md`.
- Ensure each task note exists and agrees with the decisions file.
- Acceptance: links resolve; registers agree; no secret or personal data appears.

## Verification

No tests or browser checks were run during this plan-review step; the Reconnaissance figures (pin sha256, line counts, version rows, absence of WebGL/390 px/`delivery failed`) were verified read-only against the working tree.

Later verification is owned by `VERIFY-full-suite`:

- Windows: `.venv\\Scripts\\python.exe -m unittest discover -s tests -v`
- WSL: `~/.venvs/acpgen/bin/python -m unittest discover -s tests -v`
- 3.11 parity where required: `python3 -m unittest discover -s tests -v`
- Browser: `python tools/shoot.py` with the requested widths and themes, plus CDP drag, wheel, and touch checks
- Database verification only through approved application entry points

The full suite must be green on Windows and WSL, or each failure must be named with its cause. The screenshots of items 1, 2, and 4 must be read and described in the task note. Integration into `main` uses `--no-ff` only after tester and ITSO approve the same synchronized commit. If delivery fails again, say so plainly and print `python -m orchestration deliver --release`.

## Operator decisions

None. Phase `dev` records the open decisions in `docs/tasks/run-54c9b6d78d59-decisions.md`; the ten recorded operator answers are binding and reconciled above. The operator needs to decide or authorize nothing for this plan to proceed; the only operator-facing authorization in the whole run is the final integration/delivery approval of the synchronized commit on the default branch.
