# Plan of run bd2bd1699ae8

Written by the orchestration console from the `plan-review` step (passed), phase dev.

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

# Plan of run bd2bd1699ae8: release v2.9.3 (revised at plan-review)

This review was read-only. I did not rebuild the draft. I spot-checked its facts against the tree and confirmed these:

- Line 123 of `spec/orchestrator_gui.md` is the `v2.9.2` first row.
- The highest S1 item is `S1-64`, so the next is `S1-65`.
- Sections 60 to 66 sit at lines 1930 to 2057, and section 59 starts at about line 1907.
- `agents/` holds 12 profiles.
- `docs/team-workflow.md` has no flow table yet.
- No decisions file exists yet.

## Request
Implement sections 59 to 66 of `spec/orchestrator_gui.md`, and nothing else. Raise the version to v2.9.3 with the next S1 item (`S1-65`), re-pin the pair and re-run the spec gate. Write `docs/releases/v2.9.3.md` and update `CHANGELOG.md`. R-OG-58.6 locks the header look, so every increment leaves the header unchanged. The increments are listed under "Increments" and are all delivered one after another. The operator excluded nothing.

## Reconnaissance

**Spec clauses.** All are in `spec/orchestrator_gui.md`, with the mirror in `spec/orchestrator_gui.fr.md`.
- Sections to implement:
  - `### 59.` consultation
  - `### 60.` the review of the other screens
  - `### 61.` Antigravity (`agy`) as an agent of the console
  - `### 62.` Launch shows what will run by default
  - `### 63.` map of who talks to whom (2D then 3D)
  - `### 64.` who really talked to whom in a run
  - `### 65.` sort the runs by column
  - `### 66.` the version shown in the web page
- Related clauses:
  - R-OG-20 per-step launch
  - R-OG-25 version table
  - R-OG-40 model recorded on the attempt
  - R-OG-47.4 no external library
  - R-OG-50 and R-OG-52.1 usage limit and bars
  - R-OG-53.2 page files read once at start-up
  - R-OG-54.2 run order
  - R-OG-56 answers
  - R-OG-58.2 and R-OG-58.6
- Pinned pair, from `docs/tasks/spec-v2.9.3.md`:
  - `spec/orchestrator_gui.md`: sha256 `a7080ebd…7345`, 2066 lines.
  - `spec/orchestrator_gui.fr.md`: sha256 `0b1596c6…a621`, 2094 lines.
- Version rows: both files need a new `v2.9.3` first row with `S1-65`.
- Pin code: `orchestration/pins.py` holds `PINS`, `measure`, `verdict` and `pair_verdict`. `orchestration/delivery.py` names `AUTHORITY_SPEC_PATH` and compares the two first rows (R-OG-25).

**Code.**
- `orchestration/web/server.py`:
  - `render_launch_page` (l.1143), `launch_summary` (l.1122), and the "Apply to all five steps" control (l.1258);
  - run page (~l.850) and step page (~l.1048);
  - `footer(aside)` (l.2004);
  - `STATE_FILTERS`, the Runs page, the Ollama page and header state, and the profiles and providers pages.
- `orchestration/web/document.py` (render_document, nav), `views_json.py` (`runs_overview` l.429, `runs`/`runs_data` l.560–566), `reader.py`, `gate.py`.
- `orchestration/web/assets/app.js` (Runs column map ~l.172), `app.css` and `index.html`.
- `orchestration/backends.py`:
  - `AGENT_KINDS = ("vibe","codex","claude")` (l.23);
  - `MODEL_ARGUMENT` (l.39), `CATALOGUE_KINDS` (l.86), `LIGHT_MODEL` (l.392);
  - kind selection (~l.877–925).
- `orchestration/agents.py` (ACP server table ~l.345), `acp.py`, `state.py`, `transcripts.py`, `monitor.py`.
- `orchestration/state.py`: `list_runs` is `ORDER BY created, id` (l.1031). New tables (delegations, consultations) need additive migrations that open older stores without loss.
- Tests:
  - support modules: `tests/support/{seed_orchestration,web_fixtures,renderer_fixtures,hermetic}.py`;
  - web: `tests/test_web_launch.py`, `test_web_pages.py`, `test_web_routes.py`, `test_web_mission_control.py`, `test_web_ollama.py`, `test_web_profiles.py`;
  - spec and carrier guards: `test_spec_blob_pin.py`, `test_spec_authority.py`, `test_release_docs.py`, `test_carrier_figures.py`, `test_suite_size.py`.
- Tooling: `tools/shoot.py` renders pages to PNG. Fixtures are in `tests/fixtures/`.

**Documents.**
- `docs/design/v2.9.3-gemini-review.md` is the source of section 60.
- `docs/team-workflow.md` has no flow table; section 63.1 adds it.
- Carriers: `docs/releases/v2.9.3.md` (to write), `docs/tasks/<id>.md` per increment, `CHANGELOG.md` under `## [Unreleased]`, and the pattern of `docs/tasks/spec-v2.9.3.md`.

**Facts later steps need.**
- `agy acp` answers `initialize` and `session/new` with the account signed in. Only that handshake may be measured, with no prompt. Everything else uses stub ACP agents.
- Never bind port 8765. Serve from WSL on a free port from a copy of the repository.
- Stub ACP fixtures follow the existing pattern in `tests/support`.

## Increments
Each increment is tryable on its own. Each has its own commit on `task/v2.9.3` and a section in its `docs/tasks/` note. The order is the operator's, except that 66 comes first (D1).

| # | Section | Deliverable | Owner |
|---|---|---|---|
| I0 | 66 | Version in the footer of every page, plus the spec bump (`v2.9.3`, `S1-65`) and the re-pin | developer; spec_specialist |
| I1 | 65 | Runs sorted by column, newest created first | developer |
| I2 | 62 | Launch defaults and one agent and model for all steps | developer; ux_analyst, ui_designer |
| I3 | 61 | `agy` as an agent kind over ACP | developer; itso |
| I4 | 59 | Consultation of any model from the console | developer; itso |
| I5 | 60 | Retained Gemini review points | developer; ui_designer |
| I6 | 63.1–63.3 | Flow table in `docs/team-workflow.md` and the 2D map | documentalist (table), developer |
| I7 | 64 | Recorded delegations over the declared flow | developer; dba_dwh_specialist |
| I8 | 63.4 | 3D view, last | developer; ui_designer |
| I9 | all | Release document, changelog, final re-pin, spec gate, end-of-run Part A | documentalist; spec_specialist |

**I0, section 66**
- Read the first row of the version table once at start-up, like the page files (R-OG-53.2). Render `Version vX.Y.Z` in `footer()` on every page: run, step, questions, providers, Ollama, Map.
- When the row cannot be read, render `Version unknown` and still start.
- Spec work:
  - Add the `v2.9.3` first row with `S1-65` to both files. The two first rows must match (R-OG-25).
  - Record `git rev-parse HEAD`, sha256 and `wc -l` of each file before and after, from `pins.measure`.
  - Write the pin in its own commit, then re-pin `PINS` and re-run the spec gate.
  - Re-anchor citations by heading.
- Checks:
  - Every served page shows the first-row version.
  - A fixture with no version table shows `Version unknown` and the console starts.
  - The header markup is byte-identical (R-OG-58.6), compared before and after.

**I1, section 65**
- Default order is `created DESC` whatever the state (amends R-OG-54.2). `list_runs` stays. The ordering is done in `views_json.runs` and `app.js`.
- Every column with a value sorts: State, Run, Request, Step, Agent, Blocked by, Created, Duration.
  - Order is ascending then descending, by click, Enter and Space.
  - The header carries a direction word or shape and `aria-sort`.
  - Created and Duration sort by value, State by urgency, empty values last.
- The sort persists through the filters and Auto-refresh, and a new run lands in its place. At 390 px a sort control replaces the hidden headers.
- Checks:
  - Mixed-state seeds are served newest first.
  - `59 min 20 s` sorts before `1 h 5 min`.
  - A run added under a Duration-sorted page appears in its place.
- Tests pinning the R-OG-54.2 order change, each with its reason in the note.

**I2, section 62**
- One `Agent and model` selector in the main part of the form, before `Advanced`, shown as `claude · sonnet (default)`.
- The other defaults show without opening `Advanced`: spec file, phase, developers at once, delivery and derived branch.
- `Same model for all steps` on: no per-step selectors, and the pair goes to every step. Off: per-step selectors appear with their starting values. On again: they hide and their values drop.
- `What will run` names the pair per step, grouped when equal (`all five steps: claude · sonnet`). A model the agent picks itself is said so. It never shows a count of choices. One `Launch a run` heading.
- This replaces the l.1258 control and the l.1122 "choices set" summary.
- Checks: one selector with the toggle on; the summary equals the pairs the run records; one title heading.

**I3, section 61**
- Add `agy` to `AGENT_KINDS`, `MODEL_ARGUMENT`, `CATALOGUE_KINDS` and the ACP server table. Add `create agy`, role and step selection, and the Launch page.
- Models and thinking levels come from the session, never from code. The served model is recorded on the attempt (R-OG-40). Read-only steps use the `plan` mode. `auto` is never the default. Permission requests follow the rules already applied to the other ACP agents.
- Missing sign-in and exhausted quota are reported as such, with one synthetic fixture each. The usage limit follows R-OG-50. `agy` shows in "Usage of the agents" with a bar per window, its reset and the R-OG-58.2 warnings.
- A store that predates the kind opens without loss.
- Checks:
  - A stub ACP server runs the steps of a run under `agy`.
  - The catalogue holds what the stub lists.
  - A command asked in a read-only step is refused.
  - An older store opens.
  - The Launch page shows the `agy` bar.
- Handshake only (`initialize`, `session/new`), never a prompt. The result goes in the note.

**I4, section 59**
- Add a consultation page and a store table. A consultation holds an agent, a model, a question and a selection of what is shown (page renders or repository files).
- Before sending, list what leaves the machine and to which provider, and require confirmation.
- Run over ACP where offered (`agy acp`, `vibe-acp`, `codex-acp`), else headless. A permission request is shown with its exact command and refused unless the operator allows it. No write in the checkout.
- Keep the answer with its agent, model, time and what was shown. List its findings; the operator keeps, drops or edits each. Kept findings join the next specification with the R-OG-56 answers, each with its source, through the same launch button. An answer is data and is never executed.
- Checks:
  - Nothing is sent without confirmation, and the list equals what the stub received.
  - A stub that asks to run a command is refused and the consultation still ends.
  - Three stub findings with two kept give a launched file holding exactly those two.
- No real model is called; every test uses stubs.

**I5, section 60**
- Launch:
  - `Advanced` comes before the summary and launch control.
  - The summary names the exact agent, model, branch and delivery.
  - A warning shows when an agent has no allowance left.
- Profile and run pages: the profile shows its name as title with a link back. The run shows its request before its steps.
- Ollama: the header and the page show the same state. An installed model offers no `Download`. `Uninstall` is marked destructive. No `R-OG-` id shows.
- Phone: tabs on one scrolling row. The run search shows only on Runs.
- Checks:
  - Served order and values, and a 100% stub that raises the warning.
  - The profile page has no `**`, and the request comes before the first step.
  - With a stub Ollama the two states agree and the page has no `R-OG-`.
  - The 390 px render holds, and the search field is absent from the other pages.
- It follows I2 and I3 because it touches the same Launch code.

**I6, section 63.1–63.3**
- `docs/team-workflow.md` gets one table: phase, from, to, kind. The kinds are consults, assigns, answers, approves, rejects back. It states only what `AGENTS.md` and `agents/` already say.
- A new module (for example `orchestration/flowmap.py`) parses the table at start-up. No list in code.
- A `Map` nav link joins the existing line. The header look is unchanged (R-OG-58.6).
- The 2D map has phases left to right and roles top to bottom, with kind shown by word and shape as well as colour. It has filters by phase and role, and a list view for 390 px and the keyboard. It says it is the declared flow, and marks the current phase on a run page.
- Checks:
  - Every named role is a profile, the primary thread or the operator, and all 12 `agents/` roles appear.
  - A plant naming an unknown role reddens a check.
  - A row added to the table appears on the map.
  - The list holds one line per row.

**I7, section 64**
- Record each reported delegation: run, phase, delegator, target role, time, and outcome (answered, failed or never answered). No text is stored. An unknown role is `unidentified`. This needs an additive store migration.
- The map overlays recorded links on declared ones in three marked classes: declared and used, declared and not used, used and not declared. With no run chosen it shows the declared flow and says so.
- Older runs are filled from transcripts where present, marked `read from the transcript`. Three cases get three distinct sentences. An empty map never reads as "nobody was consulted".
- Checks:
  - A stub stream with two delegations gives two records and none of their text.
  - A seeded run shows all three classes.
  - A plant that draws a link no record or declaration holds fails the suite.

**I8, section 63.4**
- A 3D view beside the 2D one, with 2D the default. No external library (R-OG-47.4). It stands still under `prefers-reduced-motion`. Turn, zoom and back-to-front controls; a node opens its 2D description. Time, role and model are the axes.
- Check: 2D and 3D hold the same nodes and links.
- It ships only after the I6 and I7 checks pass.

**I9, release**
- Write `docs/releases/v2.9.3.md` and update `CHANGELOG.md` under `## [Unreleased]` (Added, Changed, naming the originating spec).
- Run the final re-pin by the full procedure and re-run the spec gate.
- Document the ACP flow, the 12 role profiles and the console in `old_spec/acpgen_and_monitor.spec` Part A, then re-pin `PINS`.
- Run the full suite and record the count and skips.

## Verification, for every changed page
- Stub agents only. No prompt goes to a model. `agy acp` gets the handshake only.
- Copy the repository to a temp directory in WSL and serve from the copy on a free port. Never 8765.
- Render each changed page with `tools/shoot.py` at desktop and 390 px. Open the PNGs and record what they show in the increment's note.
- Run the full suite at each increment. Where a test pins the earlier behaviour, change it and record the reason.
- Re-measure the pin sha256 and line count after every `spec/` write.

## Lessons from earlier reviews
These classes refused earlier runs. Each rule and check applies from I0.

1. **Carrier figures that do not reproduce** (counts, "Ran N", skips, census rows, `file:line` citations; these refused runs 0f551bf6afd1 and b4123a8825d5 repeatedly).
   - *Rule:* every number or `file:line` in a note, release record or changelog is regenerated by a check row, never typed by hand, and each figure is stated once.
   - *Check:* `test_carrier_figures.py`, `test_release_docs.py` and `test_suite_size.py` get a row per new figure. A plant that changes the figure must redden it. The figures are re-measured at the final SHA before the commit.
2. **Blob pin and re-pin errors** (old blob recorded as the new pin, stale gate count, a pre-landing count).
   - *Rule:* follow the re-pin procedure to the letter, and take the pin from the committed text.
   - *Check:* `test_spec_blob_pin.py` and `test_spec_authority.py` pass at the new blob, and the note's table is produced from `pins.measure`.
3. **Vacuous or narrowed checks** (checks that cannot fail, a subset assertion standing for a closed set, plants that stay green when reverted).
   - *Rule:* every acceptance check has a plant that reddens it, run red-first, and no assertion is narrowed without a recorded reason.
   - *Check:* each note lists the red-first result per check.
4. **Unsafe refusal and store paths** (a refusal path that wrote a byte, a path-leaking traceback, a drifted-schema store served with no status line).
   - *Rule:* new tables and routes refuse safely with a status line and no local path in the output. A refusal creates no file.
   - *Check:* a pre-v2.9.3 store and a drifted-schema store open or refuse with a status line and no traceback.
5. **Flaky full-suite runs.**
   - *Rule:* new tests use no real ports, clocks or shared temp state, and servers bind to port 0.
   - *Check:* three consecutive full discovers at one SHA are green before an increment is called done.
6. **Self-contradicting carrier statements** (the same runs counted two ways, "opens" against "carries").
   - *Rule:* write each fact once and reference it.
   - *Check:* the documentalist reads each note against its own table before the commit.
7. **Path and identity leaks.**
   - *Rule:* use synthetic or redacted examples only, with no absolute account paths or bare account names.
   - *Check:* the redaction census covers every new document.
8. **Unlocked markup** (the HTML escaping of new fields, the header).
   - *Rule:* every new field goes through the existing escaper, and the header is locked by R-OG-58.6.
   - *Check:* a markup test with a plant that reddens it, and a header byte-compare in I0 that runs again in every later increment.

## Decisions and role input

**Decisions.** `docs/tasks/run-bd2bd1699ae8-decisions.md` is created by the first implement commit. Nothing blocks in dev.
- D1: 66 goes first because R-OG-66 says "in the first increment", then 65, 62, 61, 59, 60, 63 (2D), 64, 63 (3D). *Question for the operator:* keep 66 ahead of 65 and 62?
- D2: `Version unknown` shows when the table cannot be read.
- D3: the pair is re-pinned and the gate re-run after the bump. The ITSO verdict is issued and withheld at the new blob as a dev reservation (owner: itso; reopens on the next blob change).
- D4: delegation records store no text. A consultation answer is stored data and never executed.
- D5: the 3D view ships last, behind the 2D map's checks.
- D6: when a role is only derived below and not consulted, implement consults it once through one subagent before its increment.

**Role input.** Only the touched roles are consulted in dev. The plan-pass inputs below come from reading the spec and code; no specialist subagent was dispatched.
- **Analyst** (touched): the section 59–66 acceptance checks above. No open question remains.
- **Architect** (touched): new `flowmap.py` and consultation modules. One shared ACP client path for `agy`, with no per-kind duplicates.
- **Spec specialist** (touched): the bump, `S1-65`, the French mirror, the pin and the gate sequence of I0 and I9.
- **DBA/DWH specialist** (touched, store only): additive SQLite migrations for delegations, consultations and the `agy` kind. No DWH pipeline.
- **ITSO** (touched): consultation confirmation and the egress list, no write, permission refusal, answers as data, `agy` auth and quota paths. The verdict is withheld at the new blob (D3).
- **Developer** (touched): feasible as ordered. I2 and I5 share the Launch code. I7 depends on I6.
- **Tester** (touched): the check lists above, with plants, three consecutive green discovers and the page PNGs.
- **Documentalist** (touched): the flow table, the notes, the release document, the changelog and the Part A update.
- **UX analyst** (touched; scope covers Launch, sort control, Map and 3D): its contribution is recorded as derived from the spec. It is consulted first, in its own wave, for I2, I5, I6 and I8. The flow contract covers the Launch form, the sort control at 390 px, the Map list view and the 3D controls.
- **UI designer** (touched): consulted after the UX analyst for the footer version, sort indicators, Map, 3D and the 390 px layouts. The header stays locked.

**Gaps.**
- The UX analyst, UI designer and ITSO inputs are derived, not consulted. This matches the scope, but each is consulted at implement before its increment (D6).
- Nothing was written or committed in this pass. The decisions file does not exist yet.
- The draft plan was already in `docs/plans/`; the console saves this message over it.
