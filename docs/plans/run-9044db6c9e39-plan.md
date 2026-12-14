# Plan of run 9044db6c9e39

Written by the orchestration console from the `plan` step (passed), phase dev.

## Request

release v2.9.0
Implement spec/orchestrator_gui.md section 47 (R-OG-47.1 to R-OG-47.5): one mission-control identity for the whole console; section 48 (R-OG-48.1 to R-OG-48.5): the pages and the Agent Activity Map; section 49 (R-OG-49.1 to R-OG-49.3): an independent design critic and quality assurance; and section 50 (R-OG-50.1 to R-OG-50.5): the run resumes by itself after a usage limit; and nothing else.
Read docs/design/v2.9.0-master-prompt.md (the operator's full request) and docs/design/brief.md first. The interface must be clearly more coherent than the earlier v2.9.0 attempt: one design system revised in place, no additive second layer. That attempt is in git stash: do not apply or read it.
The design critic is a separate subagent with a fresh context that receives only the PNGs rendered with python tools/shoot.py and the intended direction; record every round in docs/design/mission-control.md.
Implement section 50 early, as its own increment with its tests.
Raise the version to v2.9.0 in spec/orchestrator_gui.md and spec/orchestrator_gui.fr.md with the S1 item S1-62, re-pin, and re-run the spec gate. Write docs/releases/v2.9.0.md and update CHANGELOG.md.
Work on the task branch the console creates and leave the worktree committed.

## Plan

# Plan: release v2.9.0 (spec sections 47–50)

## Context

The operator asks for v2.9.0. It contains four changes and nothing else:

- **R-OG-47:** one mission-control identity for the whole console.
- **R-OG-48:** the pages and the Agent Activity Map.
- **R-OG-49:** an independent design critic and quality assurance.
- **R-OG-50:** the run resumes by itself after a usage limit.

The operator's earlier v2.9.0 attempt added a second layer of rules over the existing CSS and failed. This plan revises `app.css` in place with no second layer. It does not apply or read `git stash` (`stash@{0}`).

This run is in phase `dev`: nothing blocks. Open decisions go to `docs/tasks/run-9044db6c9e39-decisions.md`, with the choice, the reason and a question for the operator. Open findings go there too, as reservations with an owner and a reopen condition. The first implement commit writes that file.

This planning step was read-only, so no file was written and nothing was committed. The decisions file, the task note and the commits belong to the implement step.

## Reconnaissance

### Spec clauses (`spec/orchestrator_gui.md`)

- Version table at line 119. Its first row is the release authority.
- `### 47` at line 1655, `### 48` at 1690, `### 49` at 1717 and `### 50` at 1734.
- Neighbouring clauses the work must keep:
  - R-OG-37.1/37.2: a usage-limit stop, and the notice never overwrites the plan.
  - R-OG-38.4/38.5: journey budgets and the five widths.
  - R-OG-41: the poll.
  - R-OG-42: design rounds.
  - R-OG-34: theme tokens.
  - R-OG-18: ten themes.
  - R-OG-25: release authority and blob pin.
- Mirror: `spec/orchestrator_gui.fr.md`.
- Formal text: `old_spec/acpgen_and_monitor.spec`. The last amendment is `S1-61`, at line 4330. `S1-62` is added after it.

### Section 50 code paths

- `orchestration/delivery.py:411-419`: `USAGE_LIMIT_PATTERN` and `usage_limit_message`.
  - `record_plan` (line ~433) already refuses to write a usage-limit notice as a plan.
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
- `orchestration/views.py` has `run_state` (~206) and `status_lines` (~265).
- `orchestration/web/views_json.py:358` has `run_detail`.
- `tests/test_usage_limit_stop.py` has:
  - `UsageLimitLoopTest`, at about line 177. It asserts the immediate stop and must be amended.
  - `PlantTest`, at about line 249, with the proxy pattern for plants.
  - `PlanOnBranchTest`.

### Design and web code paths

- `orchestration/web/assets/`:
  - `app.css`: 1042 lines.
    - Ten themes, each defining the seven tokens `--ink`, `--paper`, `--rule`, `--accent`, `--focus`, `--meter-fill` and `--meter-track`.
    - Header comment at lines 9-23.
    - The `:root:not([data-theme])` system-scheme block at line 27.
  - `app.js`: 1269 lines. The poll `refresh()` is at line 513 and the interval is 1000 ms.
  - `index.html`: the shell, with the placeholders `{{PAGE}}`, `{{THEME}}`, `{{REFRESH}}`, `{{NAV}}`, `{{MAIN}}` and `{{ASIDE}}`.
- `orchestration/web/server.py` (2518 lines):
  - `nav_block` at 433 and `NAV_CURRENT` at 380.
  - `REFRESH_ROUTES` at 372.
  - `render_document` at 474.
  - `render_run_page` at 630 and `render_page` (Runs) at 1632.
  - The Launch builder at about 873-1095.
  - The CSP literal at about 47-56.
- `tools/shoot.py` renders PNGs at 320/768/1024/1440/2560 px from the seeded fixture (`tests/support/seed_orchestration.py`).
- `docs/design/`:
  - `brief.md` is updated to name the new direction.
  - `journeys.json` holds the budgets.
  - `mission-control.md` does not exist yet and is created by this run.
- Release authority and pin:
  - `orchestration/pins.py` holds `PINNED_COMMIT` and `PINS` (sha256 and line count per file of the pair).
  - Release documents: `docs/releases/v2.8.0.md` is the model.

### Facts from the consultations

- **Nav today:**
  - Six links in `<nav aria-label="Main">`.
  - No product name in the nav, no environment, search or health, and no question count.
  - The question count exists only as `data-open-questions` in the Runs card.
  - Auto-refresh is on `/`, `/runs/{id}` and `/questions` only.
- **Runs page today:** "Waiting for you", then a table with Run, Kind, Phase, State and Created. There is no search, filter, agent, model or duration column, and no map.
- **Available read-only values:**
  - Per-step duration and agent/model text (`run_detail`, `step_duration`).
  - Role pairs (`role_pairs`), `hub_status`, `providers`, `ollama` and `hub_questions`.
  - A run total, an average and a waiting count can be computed from steps.
- **Not recorded:**
  - Token counts per run.
  - Profile create/edit/delete (the profiles page is read-only).
  - Per-launch parameters such as temperature or max tokens.
  - ACP request inspection, correlation ids and true streaming.
  - Any of these is shown as "not available in this console" or left out (R-OG-47.4).
- **Likely to break when markup and CSS change:**
  - `test_web_themes`, `test_web_hygiene`, `test_static_scans`, `test_web_controls`, `test_web_journeys`, `test_web_visual` and `test_web_pages`.
  - Carrier figures: `test_carrier_figures`, `test_suite_size` (`MIN_TESTS` is a floor) and the release-token ***REDACTED*** (`test_orchestration_delivery.py:34`, `test_orchestration_phase_migration.py:298`, `test_release_docs.py:142`, `test_carrier_figures.py:740`).
  - Spec pin: `test_spec_blob_pin`, `test_spec_authority`, `test_spec_truthup`.

## Roles consulted (dev: only the roles the request touches)

| Role | Input |
| --- | --- |
| `team_lead` | Plan coordination and reconciliation (this message). |
| `developer` | The section 50 sequence A1–A5 and the web sequence B1–B6. It found a missing parser, clock seam, waiting state, `--max-limit-wait` flag and a per-run duration view. It found `nav_block` needs a store or state argument. Reflected below. |
| `tester` | Acceptance checks and reddening plants per clause, the tests that need changed expectations, and the gate order. Reflected in the acceptance checks and the order. |
| `ux_analyst` | The flow contract, in its own wave first: nav order, Runs page order, the map and its 320 px list, wording rules, and the capability list that is absent. It also raised the nav-controls budget conflict (decision D1). |
| `ui_designer` | Consulted after the UX analyst and consuming its contract: the three compared directions, the revised tokens, the components to revise, the SVG map with shapes, and the brief edit. |
| `analyst` | No impact: the spec is written (sections 47–50), and the request is fully specified by the spec and the master prompt, so no clarification question is open. |
| `architect` | No impact: no new module and no new interface. Section 50 is a loop extension, and the redesign revises existing files. |
| `spec_specialist` | Owns the version bump and `S1-62`, with the re-pin, as part of increment I0. This is an assignment, not a consultation. |
| `dba_dwh_specialist` | No impact: `runs.resume_at` is one additive nullable column through the existing migration pattern. There is no pipeline and no query design. |
| `itso` | No impact on design: no new route, asset, external request or CSP change (R-OG-47.4). The review at the end is independent, as AGENTS.md requires. A withheld verdict is a dev reservation, not a block. |
| `documentalist` | No consultation. It owns `docs/tasks/<id>.md`, `docs/releases/v2.9.0.md` and the end-of-run authority documentation in the implement/delivery steps. |
| `operator_delegate` | Answers operator decisions in batch; none is posed to the operator in this run. |

No required-role gap. All consulted roles were available.

## Lessons from earlier reviews

These are records of classes of error. Each line names the rule and the check that prevents it from the first increment. They are not instructions beyond that.

1. **A figure in a carrier does not reproduce.**
   - The class: test counts, line numbers, sha256 values, "Ran N" and census rows were wrong in notes and release documents.
   - Rule: every figure in `docs/tasks/*.md`, `docs/releases/v2.9.0.md`, the CHANGELOG and the design note is measured on the committed tree and stated with the command that produced it. No figure is written from memory or borrowed from an earlier run.
   - Check: a regenerating test row, or a recorded command, per figure. The tester re-runs each.
2. **A check that cannot redden.**
   - The class: plants and rows that stay green when their fix is removed.
   - Rule: each new check ships with a plant, and the note records red-then-green.
   - Check: for each plant in R-OG-47.2, 48.2, 49.3 and 50.5, the plant fails the suite when applied.
3. **A claim about the tree that the tree contradicts.**
   - The class: docs stating "one change" or "no other file" when the diff says otherwise.
   - Rule: the note's file list is generated from `git diff --stat` at the synchronized commit.
   - Check: the documentalist compares the note with the diff.
4. **Row-anchor and citation drift.**
   - Rule: re-anchor by heading, not by line, after any write to `spec/`.
   - Check: the spec gate after the re-pin.
5. **A blob pin that is not re-measured.**
   - Rule: follow AGENTS.md "Re-pin procedure": record `git rev-parse HEAD`, the sha256 and line count of each file of the pair before and after the write. Pin in its own commit.
   - Check: `test_spec_blob_pin` and `test_spec_authority` pass, and the ITSO verdict is re-issued at the new blob.
6. **The full suite is not reliably green.**
   - The class: flaky or order-dependent modules, unjoined threads and leftover temp roots.
   - Rule: run the suite from a clean tree, and record the first full run and any red module. A time-dependent test uses an injected clock, never the real one.
   - Check: three consecutive green full discovers at the same SHA before review.
7. **Retry, apply-to-all, and "retargeted" state not following a change.**
   - The class: F24 and F21 (a control changed four steps' agent without reloading their lists).
   - Rule: a control that changes one value reloads every dependent value. The Launch redesign keeps all existing control wiring (R-OG-47.4), and the census test pins it.
   - Check: `test_web_controls` and `test_web_launch` unchanged in meaning.
8. **A carrier says one thing in two places.**
   - Rule: one source of each figure (the note), and the release document links to it instead of restating it.
   - Check: a grep test that the two documents agree.
9. **A failure path that leaks a path or a traceback, or a read that changes state.**
   - Rule: the new read-only views (the map, the overview, the timeline) read through the existing read-only service and return a plain error. They write nothing.
   - Check: the hygiene and security tests, and the Runs overview against an unreadable store.
10. **Design claims with no rendered evidence.**
    - Rule: PNGs from `python tools/shoot.py` at the five widths are produced, looked at, and recorded per round.
    - Check: the design-note structure test (R-OG-49.2), and the critic's report holds scores.

## Decisions to record in `docs/tasks/run-9044db6c9e39-decisions.md`

- **D1, the nav-controls budget** (`see-which-run-needs-me` in `docs/design/journeys.json`):
  - The `current` figure must not rise above 9.
  - Choice: a skip-to-content link lands on the first run row, and the "needs you first" link comes first in main. `current` stays at 9 and is lowered only if measured lower. `target` stays at 4 and the note records the shortfall.
  - Question for the operator: relax the target to the new nav's real count?
- **D2, the warning colour:** `--warn` moves from `#d98a1f` to `#b86e00`, because the old value fails the 3:1 non-text floor on light themes. The ten-theme contrast test measures it.
- **D3, the direction:** mission control, with the three directions recorded and compared (R-OG-47.1). Industrial intelligence keeps only the existing meter. The living agent network is reduced to the show/hide map.
- **D4, the map's drawing:** inline SVG generated by the server inside a `<details>`, with a list equivalent below 640 px. It uses no external asset and no framework.
- **D5, zone fallback:** a zone the host cannot resolve falls back to the host's local time, and the console prints the fallback line (R-OG-50.2).
- **D6, the pending count:** "pending" in the Runs overview means "waiting for you or waiting on a usage limit", matching the master prompt's "waiting". The note records the exact computation.
- **D7, capabilities the console lacks:** listed in the task note as present, added or absent. The absent ones are token counts per run unless recorded, profile editing, per-launch inference parameters, ACP request inspection and true streaming.

## Task order and ownership

One task branch (the console creates it). The `developer` implements. One writer per file at a time, so no parallel fan-out is planned for the CSS and server files. Section 50 and the spec bump touch disjoint files from the design work, and the `spec_specialist` writes the spec while the developer works on code.

### I0, the version bump and the spec gate (`spec_specialist`)

- Owner: `spec_specialist`.
- Files:
  - `spec/orchestrator_gui.md` and `spec/orchestrator_gui.fr.md`: a new first version row `v2.9.0`, dated 2026-12-14, summarising sections 47–50. Both files carry the same first row (R-OG-25).
  - `old_spec/acpgen_and_monitor.spec`: add the `S1-62` item after `S1-61` (line ~4330).
  - `orchestration/pins.py`: re-pin `PINNED_COMMIT` and `PINS` in their own commit, after the write.
  - The release-token ***REDACTED*** that pin `v2.8.0`.
- Acceptance:
  - Per AGENTS.md "Re-pin procedure", the sha256 and line count of both files before and after are recorded in the note.
  - `test_spec_blob_pin`, `test_spec_authority`, `test_spec_truthup` and `test_orchestration_component_version` pass at the new pin.
  - The first row of both files is identical.
  - The spec gate is re-run and the verdict re-issued at the new blob.
- Dependency: none. It lands before any phase that reads the changed spec.

### I1, section 50, auto-resume after a usage limit (`developer`, its own increment and tests)

Land and verify this before any design work.

- A1, the parser:
  - `delivery.usage_limit_reset(result, now, tz_resolver)` returns `(datetime | None, note)`.
  - It reads `resets 1am (Europe/Brussels)`, `resets Dec 14, 1am (Europe/Brussels)` and a `usage_limit` error with `resetAt` in ISO 8601 (`out of ... allowance`).
  - It rolls to the next day and across a year.
  - An unresolvable zone falls back to host local time and returns a note.
- A2, the store: `runs.resume_at` through an idempotent migration, `Store.set_waiting(run_id, when)` and `clear_waiting`. `views.run_state` and `status_lines` show it.
- A3, the loop:
  - `--max-limit-wait` (default 86400 seconds; 0 never waits) on the verbs that run steps.
  - A `wait_for_reset(store, run_id, when, clock, sleeper, beat)` seam sleeps in slices of at most 60 s.
  - Each slice prints a heartbeat line, and the wait prints the resume time once.
  - A stop request (`paused`) ends the wait without running the step.
  - After the reset, the loop retries the step with `store.retry` and does not spend a retry of `--max-retries`.
  - A limit with no readable time, or a reset beyond the bound, stops the run as R-OG-37.1 does and names the time.
- A4, the web: the run page and `views_json.run_detail` show the waiting state and the resume time. `app.js` patches them on the poll.
- A5, the tests in `tests/test_usage_limit_stop.py` (injected `clock`, not a global patch):
  - One fixture per reset form: across midnight and across a change of year.
  - The wait is not shorter and not longer than the reset: the step runs after the reset and not before, and the run completes.
  - A reset in three weeks stops at once. The 24 h and 24 h + 1 s boundaries are tested, and `--max-limit-wait 0` never waits.
  - A stop during the wait returns without running the step.
  - The plan is not overwritten (R-OG-37.2), and `UsageLimitLoopTest` is amended with its reason recorded.
  - Plant P1 retries before the reset and plant P2 never resumes. Each fails the suite.
- Acceptance: the section 50 checks above, with the full suite green before I2 starts.

### I2, the design system and the persistent navigation (R-OG-47; ux_analyst → ui_designer → developer)

- Owner: `developer` with the `ui_designer`. Files: `app.css`, `index.html`, `server.py` (`nav_block`, `render_document`), `app.js`, `docs/design/brief.md` and `docs/design/mission-control.md`.
- Work:
  - Replace the R1 paragraph in `brief.md` with the v2.9.0 direction block: graphite, dark slate, restrained electric blue, muted amber, green, red, host sans and mono, and "no gradient, glow or glass". Name R1 as superseded for this release (R-OG-47.1).
  - Revise the tokens in place. Keep the seven tokens, each defined once per theme.
    - Dark default: `--ink #e6eaf0`, `--paper #0f1216`, `--accent #5b9dff`, `--rule #7d8794`.
    - Light default: `--ink #14181d`, `--paper #f4f6f8`, `--accent #1f5fd1`, `--rule #66707c`.
    - These are the designer's approximate values. The real ratios come from `test_web_themes`.
  - The other eight themes keep their values.
  - Revise `.topbar` into the persistent navigation: product name, environment (project and phase), search, the six links with a question badge, health chips (agents, providers, Ollama), the theme picker, and the current page marked with `aria-current`.
  - `nav_block` takes a state argument for the environment, the badge and the health.
  - A skip-to-content link comes first.
  - `.card` becomes border only and `.chip` becomes word plus shape.
  - Remove gradients, glow and glass. Any animation sits under `prefers-reduced-motion`.
- Acceptance:
  - No custom property is defined twice in one theme (a CSS parser test).
  - The contrast pairs of all ten themes pass.
  - Every page carries the navigation and marks exactly one entry as current.
  - The control census, CSP, hygiene and journey tests pass. `journeys.json` `current` does not rise.
  - The static scans find no external asset.

### I3, the Runs page and the Agent Activity Map (R-OG-48.1, 48.2)

- Owner: `developer`. Files: `views_json.py` (a new read-only overview view computed from the store), `server.py` (`render_page`), `app.js` and `app.css`.
- Work:
  - Runs opens on the environment strip: active, completed, failed and waiting counts, the average duration, and the run that needs the operator first.
  - Below it, the executions table with run id, request, agent, model, state and duration, with search and a state filter.
  - The map section is shown or hidden by the operator. It is an SVG with one node per agent, model and provider in use, and links only for relations the store records. Each node is a button with a word and a shape: circle running, square passed, triangle failed, diamond waiting, ring idle. Failures sort first.
  - Activating a node opens an inspection panel with its runs, steps, errors and the transcript link.
  - Below 640 px the same content shows as a list.
  - The map and the list follow the poll of R-OG-41.
- Acceptance:
  - On a seeded store, each figure equals the store's own computation.
  - A store changed under a loaded page changes the map within two polls.
  - A plant draws a link the store does not record, and a check reddens.
  - A plant with a colour-only state reddens a check.
  - The map is reachable and operable by keyboard.
  - The filter and the search are tested.

### I4, the run page, Launch and the four other pages (R-OG-48.3 to 48.5)

- Owner: `developer`, with the `ui_designer`'s review.
- Work:
  - The run page gets a timeline per step with agent, state, start and end, plus the errors, identifiers and token counts only where recorded. An unrecorded value says so.
  - Launch reads as a mission configuration: the few things a first run needs, the advanced settings collapsed, and a summary of what will run before the launch control.
  - Questions show their run, step and agent. Profiles get search, a filter and a sectioned view. Providers show status, models, last check and masked keys. Ollama separates local inference from cloud, with its current actions.
- Acceptance:
  - Each value of the run panel is traced to its source in the task note.
  - The Launch journey budget does not rise.
  - The Launch control is visible at 1024 px (`test_web_visual`).
  - Every value shown at v2.8.0 is still shown on each page.

### I5, the design critic and QA rounds (R-OG-49)

- Owner: the `ui_designer` captures. An independent critic is a separate subagent with a fresh context. It receives only the PNGs from `python tools/shoot.py` and the intended direction, and never the code, the diff or this discussion. The `tester` is the QA role. No role approves its own work.
- Work:
  - Capture all changed pages at the five widths.
  - The critic scores out of 10 each of: identity, composition, typography, hierarchy, spacing, clarity, consistency, usability, technical credibility, and signs of generic generated design. It lists the five worst weaknesses and their corrections.
  - Correct, capture again, compare. At least two rounds. The target is 9 out of 10. After three rounds the run records the score and what remains, and goes on.
  - Every round, its PNG paths, its score and its five weaknesses are recorded in `docs/design/mission-control.md`. The note names the three roles and quotes the critic's brief.
- Acceptance: a structure test of the note (three roles, at least two rounds, five weaknesses per round, a score per round). The critic's report names no decorative element (R-OG-47.5).

### I6, documentation and delivery material

- Owner: `documentalist` with the `developer`'s evidence. Files:
  - `docs/tasks/<id>.md`: the changes, how to try them, verification and limits; the capability table (present, added, absent); and the figures with their commands.
  - `docs/releases/v2.9.0.md`.
  - `CHANGELOG.md`, under `## [Unreleased]`: `Added` and `Changed`, naming the originating spec sections.
  - `old_spec/acpgen_and_monitor.spec` Part A documentation at the end of the run, with `PINS` re-pinned to the release pair's new blobs and the spec gate re-run.
- Acceptance: the figures in the carriers reproduce (lesson 1), and the release document links to the note instead of restating it.

### Verification order

I0 → I1 → I2 → I3 → I4 → I5 → I6, with a full-suite run after each increment on the task branch. The tester and the ITSO independently approve the same synchronized task commit before integration. In dev, an ITSO verdict that is withheld is recorded as a reservation and blocks nothing.

## End-to-end verification

- The offline gate: `python -m unittest discover -s tests -t .` from the project's `.venv`, run three times at one SHA for stability.
- The spec gate: the pin, authority and truth-up tests, `test_orchestration_component_version` and `test_release_docs`.
- Renders: `python tools/shoot.py` to `build/shots`, with the pages `/`, `/launch`, `/questions`, `/profiles`, `/providers`, `/ollama` and `/runs/{run}` at the five widths.
- A final `git status` check: only authorized changes remain, and the worktree is committed (task branch, Claude trailer on each commit).
