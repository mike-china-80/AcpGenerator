# Plan of run 9044db6c9e39

Written by the orchestration console from the `plan-review` step (passed), phase dev.

## Request

release v2.9.0
Implement spec/orchestrator_gui.md section 47 (R-OG-47.1 to R-OG-47.5): one mission-control identity for the whole console; section 48 (R-OG-48.1 to R-OG-48.5): the pages and the Agent Activity Map; section 49 (R-OG-49.1 to R-OG-49.3): an independent design critic and quality assurance; and section 50 (R-OG-50.1 to R-OG-50.5): the run resumes by itself after a usage limit; and nothing else.
Read docs/design/v2.9.0-master-prompt.md (the operator's full request) and docs/design/brief.md first. The interface must be clearly more coherent than the earlier v2.9.0 attempt: one design system revised in place, no additive second layer. That attempt is in git stash: do not apply or read it.
The design critic is a separate subagent with a fresh context that receives only the PNGs rendered with python tools/shoot.py and the intended direction; record every round in docs/design/mission-control.md.
Implement section 50 early, as its own increment with its tests.
Raise the version to v2.9.0 in spec/orchestrator_gui.md and spec/orchestrator_gui.fr.md with the S1 item S1-62, re-pin, and re-run the spec gate. Write docs/releases/v2.9.0.md and update CHANGELOG.md.
Work on the task branch the console creates and leave the worktree committed.

## Plan

# Plan for v2.9.0 (spec sections 47 to 50), reviewed

I reviewed the draft in `docs/plans/run-9044db6c9e39-plan.md` and kept its structure. I checked it against the tree.

- The spec headings sit at the lines the draft names: `### 47` at 1655, `### 48` at 1690, `### 49` at 1717 and `### 50` at 1734. `S1-61` is at line 4330 of `old_spec/acpgen_and_monitor.spec`.
- `docs/design/` holds `brief.md`, `journeys.json` and `v2.9.0-master-prompt.md`. It also holds `spec-v2.9.0.md` and `visual-brief.md`, which the draft did not name. `mission-control.md` does not exist yet.
- `git stash` still holds `stash@{0}`, the earlier attempt. It is not applied and not read.
- The section 50 text agrees with the draft's I1.

Corrections to the draft:

1. Reconnaissance now names `docs/design/spec-v2.9.0.md` and `docs/design/visual-brief.md`. I1 and I2 read them before they explore.
2. The first implement commit writes `docs/tasks/run-9044db6c9e39-decisions.md`, with D1 to D7 and the reservations. This planning step is read-only, so nothing was written or committed here.
3. I0 must land before any later increment reads the changed spec. The re-pin is its own commit, after the write it pins.

## Context

The operator asks for v2.9.0, with four changes and nothing else:

- **R-OG-47:** one mission-control identity for the whole console.
- **R-OG-48:** the pages and the Agent Activity Map.
- **R-OG-49:** an independent design critic and quality assurance.
- **R-OG-50:** the run resumes by itself after a usage limit.

The earlier v2.9.0 attempt added a second layer over the existing CSS and failed. This run revises `app.css` in place, with one design system and no second layer.

This run is in phase `dev`: nothing blocks (`agents/team_lead.md` rule 10). Open decisions and findings, security included, go to `docs/tasks/run-9044db6c9e39-decisions.md` with the choice, the reason, the question for the operator, and an owner and reopen condition for each reservation.

## Reconnaissance

### Spec clauses (`spec/orchestrator_gui.md`)

- The version table is at line 119. Its first row is the release authority (`R-OG-25`).
- The new sections are `### 47`, `### 48`, `### 49` and `### 50`, at the lines above.
- Neighbouring clauses the work must keep:
  - R-OG-37.1 and 37.2: a usage-limit stop, and the notice never overwrites the plan.
  - R-OG-38.4 and 38.5: journey budgets and the five widths.
  - R-OG-41: the poll.
  - R-OG-42: design rounds.
  - R-OG-34: theme tokens.
  - R-OG-18: ten themes.
  - R-OG-25: release authority and blob pin.
- The French mirror is `spec/orchestrator_gui.fr.md`.
- The formal text is `old_spec/acpgen_and_monitor.spec`, which has no `Version` row. `S1-62` is added after `S1-61`.

### Section 50 code paths

- `orchestration/delivery.py:411-419` holds `USAGE_LIMIT_PATTERN` and `usage_limit_message`. `record_plan` (about line 433) already refuses to write a usage-limit notice as a plan.
- `orchestration/__main__.py`:
  - The `run_steps` loop starts around line 800.
  - The usage-limit stop is at 848-857. It returns 1 and spends no retry.
  - `--max-retries` is declared at line 215.
  - `Heartbeat(store.directory, attempt_id)` wraps only a running step, at about line 823.
  - Stop is read from `store.run(run_id)["paused"]`.
  - `time.sleep` is already used near line 356.
  - The `status` verb is handled around line 1145.
- `orchestration/state.py`:
  - `Store.stop` is at line 1194 and `resume` at 1243.
  - Migrations are the idempotent `_migrate_*` family (lines 595-810).
  - The `tokens` table holds auth tokens, not usage.
- `orchestration/views.py` has `run_state` (about 206) and `status_lines` (about 265).
- `orchestration/web/views_json.py:358` has `run_detail`.
- `tests/test_usage_limit_stop.py`:
  - `UsageLimitLoopTest` (about line 177) asserts the immediate stop and must be amended, with its reason recorded.
  - `PlantTest` (about 249) has the proxy pattern for plants.
  - `PlanOnBranchTest` is the third class.

### Design and web code paths

- `orchestration/web/assets/app.css` has 1042 lines.
  - Ten themes, each defining the seven tokens `--ink`, `--paper`, `--rule`, `--accent`, `--focus`, `--meter-fill` and `--meter-track`.
  - Header comment at lines 9-23.
  - `:root:not([data-theme])` system-scheme block at line 27.
- `app.js` has 1269 lines. The poll `refresh()` is at line 513, on a 1000 ms interval.
- `index.html` is the shell, with the placeholders `{{PAGE}}`, `{{THEME}}`, `{{REFRESH}}`, `{{NAV}}`, `{{MAIN}}` and `{{ASIDE}}`.
- `orchestration/web/server.py` (2518 lines):
  - `nav_block` at 433 and `NAV_CURRENT` at 380.
  - `REFRESH_ROUTES` at 372.
  - `render_document` at 474.
  - `render_run_page` at 630 and `render_page` (Runs) at 1632.
  - The Launch builder at about 873-1095.
  - The CSP literal at about 47-56.
- `tools/shoot.py` renders PNGs at 320, 768, 1024, 1440 and 2560 px from the seeded fixture `tests/support/seed_orchestration.py`.
- `docs/design/`:
  - `brief.md` is edited to name the new direction.
  - `journeys.json` holds the budgets.
  - `mission-control.md` is created by this run.
- `orchestration/pins.py` holds `PINNED_COMMIT` and `PINS`. `docs/releases/v2.8.0.md` is the model for the release document.

### Facts from the consultations

- **Nav today:**
  - Six links in `<nav aria-label="Main">`.
  - No product name, environment, search or health in the nav, and no question count. The count exists only as `data-open-questions` in the Runs card.
  - Auto-refresh is on `/`, `/runs/{id}` and `/questions` only.
- **Runs page today:** "Waiting for you", then a table of Run, Kind, Phase, State and Created. It has no search, filter, agent, model or duration column, and no map.
- **Read-only values available:**
  - Per-step duration and agent and model text (`run_detail`, `step_duration`).
  - `role_pairs`, `hub_status`, `providers`, `ollama` and `hub_questions`.
  - A run total, an average and a waiting count, computed from steps.
- **Not recorded:** token counts per run, profile create/edit/delete, per-launch parameters such as temperature or max tokens, ACP request inspection, correlation ids and true streaming. Each is shown as "not available in this console" or left out (R-OG-47.4).
- **Likely to break when markup and CSS change:**
  - Web tests: `test_web_themes`, `test_web_hygiene`, `test_static_scans`, `test_web_controls`, `test_web_journeys`, `test_web_visual` and `test_web_pages`.
  - Carrier figures: `test_carrier_figures`, `test_suite_size` (`MIN_TESTS` is a floor) and the release-token ***REDACTED*** (`test_orchestration_delivery.py:34`, `test_orchestration_phase_migration.py:298`, `test_release_docs.py:142`, `test_carrier_figures.py:740`).
  - Spec pin: `test_spec_blob_pin`, `test_spec_authority` and `test_spec_truthup`.

## Roles: contribution, no impact, or unavailability

| Role | Contribution or reason for no impact |
| --- | --- |
| `team_lead` | Coordination and reconciliation (this message). |
| `developer` | Consulted. Sequence A1-A5 for section 50 and B1-B6 for the web. It found five missing pieces: a reset parser, a clock seam, a waiting state, the `--max-limit-wait` flag and a per-run duration view. It also found that `nav_block` needs a state argument. |
| `tester` | Consulted. Acceptance checks and reddening plants per clause, the tests whose expectations change, and the gate order. |
| `ux_analyst` | Consulted first, in its own wave. Nav order, Runs page order, the map and its 320 px list, wording rules, and the list of capabilities the console lacks. It raised the nav-controls budget conflict (D1). Matches the scope, because the task changes a visual interface. |
| `ui_designer` | Consulted after the UX analyst, consuming its flow contract. Three compared directions, revised tokens, components to revise, the SVG map with shapes, and the `brief.md` edit. Matches the scope. |
| `analyst` | No impact. The spec (sections 47-50) and the master prompt fully specify the request, and no clarification question is open. |
| `architect` | No impact. No new module and no new interface. Section 50 extends an existing loop, and the redesign revises existing files. |
| `spec_specialist` | Owns I0, the version bump and `S1-62`, with the re-pin. This is an assignment, not a consultation. |
| `dba_dwh_specialist` | No impact. `runs.resume_at` is one nullable column added through the existing idempotent migration. There is no pipeline or query design. |
| `itso` | No impact on design. There is no new route, asset, external request or CSP change (R-OG-47.4). It reviews independently at the end. A withheld verdict is a dev reservation and blocks nothing. |
| `documentalist` | No consultation. It owns `docs/tasks/<id>.md`, `docs/releases/v2.9.0.md` and the end-of-run authority documentation. |
| `operator_delegate` | No operator decision is posed in this run. |

No required role is unavailable.

## Lessons from earlier reviews

These are records of error classes. Each names the rule and the acceptance check that prevents it from the first increment.

1. **A carrier figure that does not reproduce.** This covers test counts, line numbers, sha256 values, "Ran N" and census rows in notes and release documents.
   - Rule: every figure in `docs/tasks/*.md`, `docs/releases/v2.9.0.md`, the CHANGELOG and the design note is measured on the committed tree and printed with the command that produced it. None is written from memory or borrowed from an earlier run.
   - Check: a regenerating test row or a recorded command per figure, which the tester re-runs.
2. **A check that cannot redden.** Plants and rows stay green when their fix is removed.
   - Rule: each new check ships with a plant, and the note records red then green.
   - Check: the plants named in R-OG-47.2, 48.2, 49.3 and 50.5 each fail the suite when applied.
3. **A claim the tree contradicts.** Examples are "one change" or "no other file" when the diff says otherwise.
   - Rule: the note's file list is generated from `git diff --stat` at the synchronized commit.
   - Check: the documentalist compares the note with the diff.
4. **Row-anchor and citation drift.**
   - Rule: re-anchor by heading, not by line, after any write to `spec/`.
   - Check: the spec gate after the re-pin.
5. **A blob pin that is not re-measured.**
   - Rule: follow the AGENTS.md re-pin procedure. Record `git rev-parse HEAD`, and the sha256 and line count of each file of the pair before and after the write. The pin is its own commit.
   - Check: `test_spec_blob_pin` and `test_spec_authority` pass, and the ITSO verdict is re-issued at the new blob.
6. **A full suite that is not reliably green.** Earlier causes were flaky modules, unjoined threads and leftover temp roots.
   - Rule: run from a clean tree, record the first full run and any red module, and use an injected clock for time-dependent tests, never the real one.
   - Check: three consecutive green full discovers at one SHA before review.
7. **A control that changes a value without reloading its dependents** (F21, F24, R-OG-20.5).
   - Rule: the Launch redesign keeps every existing control wiring (R-OG-47.4), and the control census pins it.
   - Check: `test_web_controls` and `test_web_launch` keep their meaning.
8. **A figure stated in two places.**
   - Rule: the task note is the single source of each figure, and the release document links to it.
   - Check: a grep test that the two documents agree.
9. **A failure path that leaks a path or traceback, or a read that changes state.**
   - Rule: the new views (map, overview, timeline) read through the existing read-only service, return a plain error and write nothing.
   - Check: the hygiene and security tests, plus the Runs overview against an unreadable store.
10. **A design claim with no rendered evidence.**
    - Rule: produce PNGs with `python tools/shoot.py` at the five widths, look at them, and record them per round.
    - Check: the design-note structure test (R-OG-49.2), and the critic's report holds scores.

## Decisions to record in `docs/tasks/run-9044db6c9e39-decisions.md`

- **D1, nav-controls budget** (`see-which-run-needs-me` in `journeys.json`).
  - Choice: the `current` figure does not rise above 9. A skip-to-content link lands on the first run row, and the "needs you first" link comes first in main. `current` is lowered only if measured lower. `target` stays at 4, and the note records the shortfall.
  - Question for the operator: relax the target to the new nav's real count?
- **D2, warning colour.** `--warn` moves from `#d98a1f` to `#b86e00`, because the old value fails the 3:1 non-text floor on light themes. The ten-theme contrast test measures it.
- **D3, direction.** Mission control, with the three directions recorded and compared (R-OG-47.1). "Industrial intelligence" keeps only the existing meter. "Living agent network" is reduced to the show/hide map.
- **D4, map drawing.** Inline SVG generated by the server inside a `<details>`, with a list equivalent below 640 px. No external asset and no framework.
- **D5, zone fallback.** A zone the host cannot resolve falls back to the host's local time, and the console prints the fallback line (R-OG-50.2).
- **D6, "pending" in the Runs overview.** It means waiting for the operator or waiting on a usage limit. The note records the exact computation.
- **D7, absent capabilities.** The note lists each as present, added or absent. Absent: token counts per run unless recorded, profile editing, per-launch inference parameters, ACP request inspection and true streaming.

Reservation: an ITSO verdict withheld at a new blob. Owner: `itso`. Reopen condition: the next blob re-pin.

## Task order and ownership

There is one task branch, created by the console. The `developer` implements. One writer owns a file at a time, so there is no parallel fan-out on the CSS and server files. The spec bump touches different files from the code, so the `spec_specialist` can work in parallel with I1.

### I0: version bump, `S1-62`, re-pin, spec gate (`spec_specialist`)

- Files:
  - `spec/orchestrator_gui.md` and `spec/orchestrator_gui.fr.md`: a new first version row `v2.9.0`, dated 2026-12-14, summarising sections 47-50. Both files carry the same first row (R-OG-25).
  - `old_spec/acpgen_and_monitor.spec`: `S1-62` added after `S1-61`.
  - `orchestration/pins.py`: `PINNED_COMMIT` and `PINS` re-pinned in their own commit, after the write.
  - The release-token ***REDACTED*** that pin `v2.8.0`.
- Acceptance:
  - The task note records the sha256 and line count of both files before and after.
  - `test_spec_blob_pin`, `test_spec_authority`, `test_spec_truthup` and `test_orchestration_component_version` pass at the new pin.
  - The first row of both files is identical.
  - The spec gate is re-run and its verdict re-issued at the new blob.
- Dependency: none. It lands before any phase that reads the changed spec.

### I1: section 50, auto-resume after a usage limit (`developer`, own increment, own tests)

I1 is landed and verified before any design work.

- A1, parser:
  - `delivery.usage_limit_reset(result, now, tz_resolver)` returns `(datetime | None, note)`.
  - It reads `resets 1am (Europe/Brussels)`, `resets Dec 14, 1am (Europe/Brussels)` and a `usage_limit` error with `resetAt` in ISO 8601.
  - It rolls to the next day and across a year.
  - An unresolvable zone falls back to host local time and returns a note.
- A2, store: `runs.resume_at` through an idempotent migration, plus `Store.set_waiting(run_id, when)` and `clear_waiting`. `views.run_state` and `status_lines` show the waiting state.
- A3, loop:
  - `--max-limit-wait` (default 86400 seconds; 0 never waits) on the verbs that run steps.
  - A `wait_for_reset(store, run_id, when, clock, sleeper, beat)` seam sleeps in slices of at most 60 s, prints a heartbeat per slice and prints the resume time once.
  - A stop request (`paused`) ends the wait without running the step.
  - After the reset the loop retries with `store.retry` and spends no `--max-retries`.
  - A limit with no readable time, or a reset beyond the bound, stops the run as R-OG-37.1 does and names the time.
- A4, web: the run page and `views_json.run_detail` show the waiting state and the resume time. `app.js` patches them on the poll.
- A5, tests in `tests/test_usage_limit_stop.py`, with an injected `clock`:
  - One fixture per reset form, across midnight and across a change of year.
  - The step runs after the reset and not before, and the run completes.
  - A reset in three weeks stops at once. The 24 h and 24 h + 1 s boundaries are tested, and `--max-limit-wait 0` never waits.
  - A stop during the wait returns without running the step.
  - The plan is not overwritten (R-OG-37.2), and `UsageLimitLoopTest` is amended with its reason recorded.
  - Plant P1 retries before the reset and plant P2 never resumes. Each fails the suite.
- Acceptance: all of the above, with the full suite green before I2 starts.

### I2: design system and persistent navigation (R-OG-47; `ux_analyst`, then `ui_designer`, then `developer`)

- Files: `app.css`, `index.html`, `server.py` (`nav_block`, `render_document`), `app.js`, `docs/design/brief.md`, `docs/design/mission-control.md`.
- Work:
  - Replace the R1 paragraph in `brief.md` with the v2.9.0 direction block. It names graphite, dark slate, restrained electric blue, muted amber, green, red, host sans and mono, and "no gradient, glow or glass". R1 is named as superseded for this release (R-OG-47.1).
  - Revise the tokens in place. Keep the seven tokens, each defined once per theme.
    - Dark default: `--ink #e6eaf0`, `--paper #0f1216`, `--accent #5b9dff`, `--rule #7d8794`.
    - Light default: `--ink #14181d`, `--paper #f4f6f8`, `--accent #1f5fd1`, `--rule #66707c`.
    - These are the designer's approximate values. The real ratios come from `test_web_themes`.
    - The other eight themes keep their values.
  - Revise `.topbar` into the persistent navigation. It carries the product name, environment (project and phase), search, the six links with a question badge, health chips (agents, providers, Ollama) and the theme picker. The current page is marked with `aria-current`.
  - `nav_block` takes a state argument for the environment, the badge and the health.
  - A skip-to-content link comes first.
  - `.card` becomes border only and `.chip` becomes word plus shape.
  - Remove gradients, glow and glass. Any animation sits under `prefers-reduced-motion`.
- Acceptance:
  - No custom property is defined twice in one theme (a CSS parser test).
  - The contrast pairs of all ten themes pass.
  - Every page carries the navigation and marks exactly one entry as current.
  - The control census, CSP, hygiene and journey tests pass, and `journeys.json` `current` does not rise.
  - The static scans find no external asset.

### I3: Runs page and Agent Activity Map (R-OG-48.1, 48.2)

- Files: `views_json.py` (a new read-only overview view computed from the store), `server.py` (`render_page`), `app.js`, `app.css`.
- Work:
  - Runs opens on the environment strip: active, completed, failed and waiting counts, the average duration, and the run that needs the operator first.
  - Below it, the executions table with run id, request, agent, model, state and duration, with search and a state filter.
  - The map section is shown or hidden by the operator. It is an SVG with one node per agent, model and provider in use, and links only for relations the store records.
  - Each node is a button with a word and a shape: circle for running, square for passed, triangle for failed, diamond for waiting, ring for idle. Failures sort first.
  - Activating a node opens an inspection panel with its runs, steps, errors and the transcript link.
  - Below 640 px the same content shows as a list.
  - The map and the list follow the poll of R-OG-41.
- Acceptance:
  - On a seeded store, each figure equals the store's own computation.
  - A store changed under a loaded page changes the map within two polls.
  - A plant that draws a link the store does not record reddens a check.
  - A plant with a colour-only state reddens a check.
  - The map is reachable and operable by keyboard.
  - The filter and the search are tested.

### I4: run page, Launch and the four other pages (R-OG-48.3 to 48.5)

- Owner: `developer`, with the `ui_designer` reviewing.
- Work:
  - The run page gets a timeline per step with agent, state, start and end. It shows errors, identifiers and token counts only where recorded, and says so where a value is not recorded.
  - Launch reads as a mission configuration: the few things a first run needs, advanced settings collapsed, and a summary of what will run before the launch control.
  - Questions show their run, step and agent.
  - Profiles get search, a filter and a sectioned view.
  - Providers show status, models, last check and masked keys.
  - Ollama separates local inference from cloud, with its current actions.
- Acceptance:
  - Each value of the run panel is traced to its source in the task note.
  - The Launch journey budget does not rise.
  - The Launch control is visible at 1024 px (`test_web_visual`).
  - Every value shown at v2.8.0 is still shown on each page.

### I5: independent design critic and QA rounds (R-OG-49)

- The `ui_designer` captures. The critic is a separate subagent with a fresh context. It receives only the PNGs from `python tools/shoot.py` and the intended direction, never the code, the diff or this discussion. The `tester` is the QA role. No role approves its own work.
- Work:
  - Capture all changed pages at the five widths.
  - The critic scores each of these out of 10: identity, composition, typography, hierarchy, spacing, clarity, consistency, usability, technical credibility, and signs of generic generated design. It lists the five worst weaknesses and their corrections.
  - Correct, capture again and compare. At least two rounds. The target is 9 out of 10. After three rounds the run records the score and what remains, and goes on.
  - Each round's PNG paths, score and five weaknesses are recorded in `docs/design/mission-control.md`. The note names the three roles and quotes the critic's brief.
- Acceptance:
  - A structure test of the note: three roles, at least two rounds, five weaknesses and a score per round.
  - The critic's report names no decorative element (R-OG-47.5).

### I6: documentation and delivery material (`documentalist`, with the `developer`'s evidence)

- Files:
  - `docs/tasks/<id>.md`: changes, how to try them, verification and limits, the capability table (present, added, absent), and each figure with its command.
  - `docs/releases/v2.9.0.md`.
  - `CHANGELOG.md`, under `## [Unreleased]`: `Added` and `Changed`, naming the originating spec sections.
  - `old_spec/acpgen_and_monitor.spec` Part A at the end of the run: `PINS` re-pinned to the release pair's new blobs, and the spec gate re-run.
- Acceptance: the carrier figures reproduce (lesson 1), and the release document links to the note instead of restating it.

### Verification order

I0, I1, I2, I3, I4, I5, I6, with a full-suite run after each increment on the task branch. The tester and the ITSO independently approve the same synchronized task commit. In dev, a withheld ITSO verdict is recorded as a reservation and blocks nothing. All seven increments are delivered in this run, one after another.

## End-to-end verification

- Offline gate: `python -m unittest discover -s tests -t .` from `.venv`, run three times at one SHA for stability.
- Spec gate: the pin, authority and truth-up tests, `test_orchestration_component_version` and `test_release_docs`.
- Renders: `python tools/shoot.py` to `build/shots`, for `/`, `/launch`, `/questions`, `/profiles`, `/providers`, `/ollama` and `/runs/{run}` at the five widths.
- Final `git status`: only authorized changes remain, and the worktree is committed on the task branch with the Claude trailer on each commit.

## What the operator decides or authorizes

Nothing blocks. The only open question is D1: whether to relax the nav-controls `target` of 4 to the new navigation's real count. It is recorded in the decisions file and does not stop the run.
