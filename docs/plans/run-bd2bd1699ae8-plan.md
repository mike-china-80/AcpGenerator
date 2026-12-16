# Plan of run bd2bd1699ae8

Written by the orchestration console from the `plan` step (passed), phase dev.

## Request

release v2.9.3
Implement spec/orchestrator_gui.md section 59 (R-OG-59.1 to R-OG-59.4): consult any model from the console and put what is kept into the next specification; section 60 (R-OG-60.1 to R-OG-60.4): the retained points of docs/design/v2.9.3-gemini-review.md; section 61 (R-OG-61.1 to R-OG-61.5): agy as an agent of the console over ACP; section 62 (R-OG-62.1 to R-OG-62.4): the Launch page shows the defaults and offers one agent and model for all steps; section 63 (R-OG-63.1 to R-OG-63.4): the map of who talks to whom in which phase, read from the flow declared in docs/team-workflow.md, in 2D then 3D; section 64 (R-OG-64.1 to R-OG-64.4): record who really talked to whom in each run and show it over the declared flow; section 65 (R-OG-65.1 to R-OG-65.3): sort the runs by column, newest created first by default; section 66 (R-OG-66.1 to R-OG-66.2): show the version in the footer of every page, in the first increment; and nothing else. R-OG-58.6 locks the look of the header: keep it.
Split the work in increments that can each be tried, sections 65 and 62 first, then 61, 59, 60, then 63 in 2D, 64, and the 3D view of 63 last.
Test offline with stub agents. Send nothing to a model to test the consultation; the handshake of agy acp (initialize, session/new) may be measured, with no prompt.
Change the tests that pin the earlier behaviour where a correction needs it, with the reason recorded.
Check each changed page on a console served from WSL from a copy of the repository on a free port (never 8765, which the operator's console holds) and open the PNGs.
Raise the version to v2.9.3 in spec/orchestrator_gui.md and spec/orchestrator_gui.fr.md with the next S1 item, re-pin, and re-run the spec gate. Write docs/releases/v2.9.3.md and update CHANGELOG.md.
Work on the task branch the console creates and leave the worktree committed.

## Plan

# Plan: release v2.9.3

I did reconnaissance only. This pass was read-only and I spawned no specialist subagents. Each role's input below comes from my reading of the spec and the code, not from a consultation. I wrote nothing and made no commit. The decisions file `docs/tasks/run-bd2bd1699ae8-decisions.md` is not created yet; the first implement commit creates it (Decisions section below).

## Context

The operator asks for sections 59–66 of `spec/orchestrator_gui.md`, and nothing else. The sections add:

- consultation of any model from the console (59);
- the retained Gemini review points (60);
- `agy` as an ACP agent (61);
- Launch defaults (62);
- a flow map, 2D then 3D (63);
- a record of real delegations per run (64);
- sortable runs (65);
- the version in the footer (66).

The version rises to v2.9.3. R-OG-58.6 locks the header look, so every increment leaves the header unchanged.

## Reconnaissance

**Spec clauses** (`spec/orchestrator_gui.md`, headings `### 59.` to `### 66.`, lines 1907–2066; the French mirror is `spec/orchestrator_gui.fr.md`, 2094 lines)
- Also relevant: R-OG-20 (per-step launch), R-OG-25 (version table), R-OG-40 (model recorded on the attempt), R-OG-47.4 (no external library), R-OG-50 and R-OG-52.1 (usage limit and bars), R-OG-53.2 (page files read once at start-up), R-OG-54.2 (run order), R-OG-56 (answers), R-OG-58.2 and R-OG-58.6.
- Pinned pair, `docs/tasks/spec-v2.9.3.md`: `spec/orchestrator_gui.md` sha256 `a7080ebd…7345`, 2066 lines. `spec/orchestrator_gui.fr.md` sha256 `0b1596c6…a621`, 2094 lines.
- The first row of the version table (line 123) is `v2.9.2`. Both files need a new `v2.9.3` first row. The highest S1 item is `S1-64`, so the next is `S1-65`.
- `orchestration/pins.py` holds `PINS`, `measure`, `verdict` and `pair_verdict`. `orchestration/delivery.py` names `AUTHORITY_SPEC_PATH` and compares the two first rows (R-OG-25).

**Code**
- `orchestration/web/server.py` (3151 lines):
  - `render_launch_page` (l.1143), `launch_summary` (l.1122), and the "Apply to all five steps" control (l.1258);
  - run page (~l.850) and step page (~l.1048);
  - `footer(aside)` (l.2004);
  - `STATE_FILTERS` and the Runs page;
  - the Ollama page (~l.1988) and the header Ollama state;
  - profiles and providers pages.
- `orchestration/web/document.py` (render_document, nav), `views_json.py` (`runs_overview` l.429, `runs`/`runs_data` l.560–566), `reader.py`, `gate.py`.
- `orchestration/web/assets/app.js`, `app.css` and `index.html`. `app.js` ~l.172 holds the Runs column map (`created`, `duration`).
- `orchestration/backends.py`:
  - `AGENT_KINDS = ("vibe","codex","claude")` (l.23);
  - `MODEL_ARGUMENT` (l.39), `CATALOGUE_KINDS` (l.86), `LIGHT_MODEL` (l.392);
  - kind selection (~l.877–925).
- `orchestration/agents.py` (ACP server table, ~l.345), `acp.py`, `state.py`, `transcripts.py` and `monitor.py`.
- `orchestration/state.py`: `list_runs` is `ORDER BY created, id` (l.1031). Any new table (delegations, consultations) needs a migration that opens older stores without loss.
- Tests and support: `tests/support/{seed_orchestration,web_fixtures,renderer_fixtures,hermetic}.py`, `tests/test_web_launch.py`, `test_web_pages.py`, `test_web_routes.py`, `test_web_mission_control.py`, `test_web_ollama.py`, `test_web_profiles.py`, `test_spec_blob_pin.py`, `test_spec_authority.py`, `test_release_docs.py`, `test_carrier_figures.py`, `test_suite_size.py`.
- Tooling: `tools/shoot.py` renders pages to PNG. Fixtures are in `tests/fixtures/`.

**Documents**
- `docs/design/v2.9.3-gemini-review.md` is the source of section 60.
- `docs/team-workflow.md` has no flow table yet; section 63.1 adds it.
- Release carriers: `docs/releases/v2.9.3.md` (to write), `docs/tasks/<id>.md` per increment, `CHANGELOG.md` under `## [Unreleased]`, and the prior pattern in `docs/tasks/spec-v2.9.3.md`.

**Facts later steps need**
- Per R-OG-61, `agy acp` (1.5.30) answers `initialize` and `session/new` with the account signed in. Only the handshake may be measured, with no prompt. Everything else uses stub ACP agents.
- Never bind port 8765. Serve from WSL on a free port from a copy of the repository.
- Stub fixtures must follow the existing ACP stub pattern in `tests/support`.

## Increments

Order, with owners and dependencies. Each increment is tryable on its own, has its own commit on `task/v2.9.3`, and has a note section in `docs/tasks/`.

| # | Section | Deliverable | Owner |
|---|---|---|---|
| I0 | 66 | Version in the footer of every page (first increment, per the request), plus the spec version bump and re-pin. | developer; spec_specialist for the spec |
| I1 | 65 | Runs sorted by Created, newest first, with column sorting. | developer |
| I2 | 62 | Launch defaults and one agent/model for all steps. | developer; ux_analyst, ui_designer |
| I3 | 61 | `agy` as an agent kind over ACP. | developer; itso |
| I4 | 59 | Consultation of any model from the console. | developer; itso |
| I5 | 60 | Retained Gemini points. | developer; ui_designer |
| I6 | 63.1–63.3 | Flow table in `docs/team-workflow.md` and the 2D map. | documentalist (table), developer |
| I7 | 64 | Recorded delegations over the declared flow. | developer; dba_dwh_specialist (store) |
| I8 | 63.4 | 3D view, delivered last. | developer; ui_designer |
| I9 | all | `docs/releases/v2.9.3.md`, `CHANGELOG.md`, final re-pin, spec gate. | documentalist; spec_specialist |

The request lists 65 and 62 first, but I put 66 in I0 because R-OG-66 says "in the first increment". The footer change is small and independent, so it does not delay 65 or 62. I0 includes the first re-pin.

**I0, section 66**
- Read the first row of the version table once at start-up, like the page files (R-OG-53.2). Render `Version vX.Y.Z` in `footer()`, on every page including the run, step, questions and providers pages.
- When it cannot be read, render `Version unknown` and still start.
- Spec work in the same increment:
  - Add the `v2.9.3` first row to `spec/orchestrator_gui.md` and `spec/orchestrator_gui.fr.md` with `S1-65`.
  - Record `git rev-parse HEAD`, the sha256 and `wc -l` of each file before and after.
  - Write the pin in its own commit and re-pin `PINS`.
  - Re-run the spec gate.
- Note that this write voids the earlier verdict. The ITSO verdict is re-issued at the new blob and is recorded as withheld in dev (decisions file).
- Acceptance checks:
  - Every served page shows the version of the first row.
  - A fixture with no version table shows `Version unknown` and the console still starts.
  - The header bytes are unchanged (R-OG-58.6): a test compares the header markup before and after.

**I1, section 65**
- Default order is `created DESC`, whatever the state (amends R-OG-54.2). `list_runs` stays; the ordering happens in `views_json.runs` and in `app.js`.
- Sort every column with a value (State, Run, Request, Step, Agent, Blocked by, Created, Duration):
  - ascending, then descending, with Enter and Space on the header;
  - a direction word or shape in the header, and `aria-sort`;
  - Created and Duration sort by value, State by urgency, empty values last.
- The sort persists through the filters and Auto-refresh, and a new run takes its place in it. At 390 px a sort control replaces the missing headers.
- Acceptance checks:
  - Seeded runs of mixed states are served newest first.
  - `59 min 20 s` sorts before `1 h 5 min`.
  - A run added under a page sorted by Duration appears in its place.
- Existing tests that pin the earlier order (R-OG-54.2) change, each with the reason recorded in the note.

**I2, section 62**
- One `Agent and model` selector in the main part of the form, before `Advanced`, shown as `claude · sonnet (default)`.
- Other defaults visible without opening `Advanced`: spec file, phase, developers at once, delivery, derived branch.
- `Same model for all steps` on: no per-step selectors, and the pair goes to every step. Off: the per-step selectors appear with their starting values. On again: they hide and their values drop.
- `What will run` names the pair per step, grouped when equal (`all five steps: claude · sonnet`). A model the agent picks itself is said so. It never shows a count of choices or "the defaults of each step". One `Launch a run` heading.
- This replaces the `Apply to all five steps` control at l.1258 and the "6 choices set" summary at l.1122.
- Acceptance checks: one selector with the toggle on; the summary equals the pairs the run records; one title heading.

**I3, section 61**
- Add `agy` to `AGENT_KINDS`, `MODEL_ARGUMENT`, `CATALOGUE_KINDS` and the ACP server table, plus `create agy`, role and step selection, and the Launch page.
- Models and thinking levels come from the session, never written in code. The served model is recorded on the attempt (R-OG-40).
- Read-only steps use the `plan` mode. Permission requests follow the rules already applied to the other ACP agents. `auto` is never the default.
- A store that predates the kind is migrated without loss.
- Missing sign-in and exhausted quota are reported as such, with one synthetic fixture each. The usage limit follows R-OG-50. `agy` appears in "Usage of the agents" with a bar per window, its reset and the R-OG-58.2 warnings.
- Acceptance checks: a stub ACP server runs the steps of a run under `agy`; the catalogue holds the models the stub lists; a command asked in a read-only step is refused; an older store opens; the Launch page shows the `agy` bar.
- Handshake measurement (`initialize`, `session/new`) only, never a prompt. The result goes in the note.

**I4, section 59**
- A consultation page and a store table, with an agent, a model, a question and a selection of what is shown (page renders or repository files).
- Before sending, list what leaves the machine and to which provider, and require confirmation.
- Run over ACP where the agent offers it (`agy acp`, `vibe-acp`, `codex-acp`), else its headless mode. A permission request is shown with its exact command and refused unless the operator allows it. No write in the checkout.
- Keep the answer with its agent, model, time and what was shown. List its findings; the operator keeps, drops or edits each. Kept findings join the next specification with the R-OG-56 answers, each with its source, through the same launch button. Nothing in an answer is executed.
- Acceptance checks:
  - Nothing is sent without confirmation, and the list equals what the stub received.
  - A stub that asks to run a command is refused and the consultation still ends.
  - A stub answer of three findings lets two be kept, and the launched file holds exactly those two.
- No real model is called. All tests use stubs.

**I5, section 60**
- Launch: `Advanced` before the summary and launch control; name the exact agent, model, branch and delivery; warn when an agent has no allowance left.
- Profile and run pages: a profile is rendered with its name as title and a link back, and a run shows its request before its steps.
- Ollama: the header and its page show the same state, an installed model offers no `Download`, `Uninstall` is marked destructive, and no `R-OG-` id shows.
- Phone: tabs on one scrolling row, and the run search only on Runs.
- Acceptance checks:
  - Served order and values, and a 100% stub that raises the warning.
  - A profile page has no `**`, and the request comes before the first step.
  - With a stub Ollama the two states agree and the page has no `R-OG-`.
  - Renders at 390 px, and the field is absent from the other pages.
- It touches the same Launch code as I2, so it runs after I2 and I3, as the operator ordered.

**I6, section 63.1–63.3**
- `docs/team-workflow.md` gets one table with phase, from, to and kind. Kinds: consults, assigns, answers, approves, rejects back. It states only what `AGENTS.md` and `agents/` already say.
- A new module (for example `orchestration/flowmap.py`) parses the table at start-up. The map is never read from a list in code.
- A `Map` nav link on the line of Runs, Launch, Questions, Profiles, Providers and Ollama. The header look is unchanged.
- The 2D map has phases left to right and roles top to bottom, kind by word and shape as well as colour, filters by phase and role, and a list view used at 390 px and by keyboard. It states that it is the declared flow, and marks the current phase on a run page.
- Acceptance checks:
  - Every role named is a profile, the primary thread or the operator, and every `agents/` role appears.
  - A plant naming an unknown role reddens a check.
  - A row added to the table appears on the map.
  - The list holds one line per row.

**I7, section 64**
- Record each reported delegation: run, phase, delegator, target role, time, and outcome (answered, failed or never answered). No text is stored; an unknown role is `unidentified`. This needs a store migration.
- The map overlays the recorded links on the declared ones in three marked classes: declared and used, declared and not used, used and not declared. With no run chosen it shows the declared flow and says so.
- Older runs are filled from transcripts where present, marked `read from the transcript`. Three cases get three distinct sentences. An empty map never means "nobody was consulted".
- Acceptance checks:
  - A stub stream with two delegations gives two records and none of their text.
  - A seeded run shows all three classes.
  - A plant that draws a link no record or declaration holds fails the suite.

**I8, section 63.4**
- A 3D view beside the 2D one, with 2D the default. It uses no external library (R-OG-47.4) and stands still under `prefers-reduced-motion`. Turn, zoom and back-to-front controls; a node opens its 2D description. Time, role and model are the axes.
- Acceptance check: 2D and 3D hold the same nodes and links. It is delivered only after the 2D map and the delegation record pass their checks.

**I9, release**
- Write `docs/releases/v2.9.3.md` and update `CHANGELOG.md` (Added, Changed, with the originating spec named).
- Final re-pin with the full procedure, and the spec gate re-run. Also the end-of-run authority documentation required by AGENTS.md, in `old_spec/acpgen_and_monitor.spec` Part A, with `PINS` re-pinned.
- Run the full suite and record the count and skips.

## Verification, for every changed page

- Offline stub agents only. No prompt goes to a model. `agy acp` gets the handshake only.
- Copy the repository to a temp directory in WSL and serve the console from the copy on a free port. Never use 8765.
- Render each changed page with `tools/shoot.py` at desktop and 390 px. Open the PNGs and record what they show in the increment's note.
- Run the full test suite at each increment. Where a test pins the earlier behaviour, change it and record the reason in the note.
- Re-measure the pin sha256 and line count after every `spec/` write.

## Lessons from earlier reviews

These classes of error refused earlier runs. Each rule and check applies from I0.

1. **Carrier figures that do not reproduce.** Earlier runs failed on counts and citations in notes: test counts, census rows, "Ran N", skip counts and line citations.
   - *Rule:* every number or `file:line` in a note, release record or changelog is regenerated by a check row, not typed by hand.
   - *Check:* `tests/test_carrier_figures.py`, `test_release_docs.py` and `test_suite_size.py` get a row for each new figure, and a plant that changes the figure must redden it.
2. **Blob pin and re-pin errors.** Examples: the pin table recording the old blob as the new one, and a stale gate count.
   - *Rule:* follow the re-pin procedure to the letter, and measure the pin on the committed text.
   - *Check:* `test_spec_blob_pin.py` and `test_spec_authority.py` pass at the new blob, and the note's table is produced from `pins.measure`.
3. **Vacuous or narrowed checks.** Examples: checks that cannot fail, a subset assertion standing for a closed set, plants that stay green when reverted.
   - *Rule:* every acceptance check has a plant that reddens it, run red-first, and no narrowing of an existing assertion without a recorded reason.
   - *Check:* each increment's note lists the red-first result per check.
4. **Check-only coverage leaving a real defect.** Examples: a refusal path that still wrote a byte, a path-leaking traceback, a store opened and not refused.
   - *Rule:* new store tables and routes refuse safely with no status-less answers and no local paths in output.
   - *Check:* a drifted-schema or older store opens or refuses with a status line and no traceback. The new migrations are tested with a pre-v2.9.3 store.
5. **Flaky full-suite runs.** Earlier runs reported "green" on one run and red on others.
   - *Rule:* new tests use no real ports, clocks or shared temp state; servers bind to port 0.
   - *Check:* three consecutive full discovers at the same SHA are green before an increment is called done.
6. **Self-contradicting statements.** Examples: a note counting the same runs two ways, or stating "opens" where its table says "carries".
   - *Rule:* write each fact once in a note and reference it.
   - *Check:* the documentalist reads each note against its own table before the commit.
7. **Path and identity leaks in output.** Examples: absolute account paths and bare account names in records.
   - *Rule:* synthetic, redacted examples only.
   - *Check:* the redaction census scan covers the new documents.

## Decisions and role input

**Decisions** (to be written to `docs/tasks/run-bd2bd1699ae8-decisions.md` at the first implement commit; nothing blocks in dev):
- D1: 66 goes in I0 because R-OG-66 says "first increment". 65 and 62 follow immediately. *Question for the operator:* keep this?
- D2: `Version unknown` shows when the table cannot be read.
- D3: the spec pair is re-pinned and the gate re-run after the bump; the ITSO verdict is issued and withheld at the new blob, as a reservation (owner: itso; reopen on the next blob change).
- D4: delegation records store no text (R-OG-64.1); a consultation answer is stored data and never executed.
- D5: the 3D view ships last, behind the 2D map's checks.

**Role input** (derived from the spec, not from dispatched subagents):
- **Analyst:** the section 59–66 acceptance checks above. No open questions remain; the clarification loop closes empty.
- **Architect:** new modules `flowmap.py` and a consultation module. A shared ACP client path for `agy`, with no per-kind duplicates.
- **Spec specialist:** the version bump, `S1-65`, the pin and the French mirror. Spec-gate sequencing as in I0 and I9.
- **DBA/DWH specialist:** impact limited to the SQLite store (delegation, consultation and `agy`-kind migrations). Migrations are additive with no loss. No DWH pipeline.
- **ITSO:** consultation confirmation, the no-write rule, permission refusal, answers as data, and the `agy` auth and quota paths. The verdict is withheld at the new blob (D3).
- **Developer:** feasible in the increments above. I2 and I5 share the Launch code. I7 depends on I6.
- **Tester:** the check lists above, with plants, three consecutive green discovers, and page PNGs.
- **Documentalist:** the flow table, the task notes, `docs/releases/v2.9.3.md`, the changelog and the end-of-run Part A update.
- **UX analyst:** consulted for I2, I5, I6 and I8, first in its own wave. The flow contract covers the Launch form, the sort control, the Map list and the 3D view.
- **UI designer:** after the UX analyst, for the footer version, the sort indicators, the Map, the 3D view and the 390 px layouts. R-OG-58.6 keeps the header.

**Gaps:**
- No specialist subagent was dispatched in this read-only pass; the implement step dispatches the owners named above.
- Nothing was written or committed in this pass, so the decisions file does not exist yet.
