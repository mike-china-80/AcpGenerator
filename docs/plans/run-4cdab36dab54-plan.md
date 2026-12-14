# Plan of run 4cdab36dab54

Written by the orchestration console from the `plan-review` step (passed), phase dev.

## Request

release v2.8.0
Implement spec/orchestrator_gui.md section 38 (R-OG-38.1 to R-OG-38.6): a visual refresh of the Launch, Runs and Providers pages; and section 39 (R-OG-39.1 to R-OG-39.7): the usage of the Providers page; and section 40 (R-OG-40.1 and R-OG-40.2): the agent and model of every step; and section 41 (R-OG-41.1 to R-OG-41.4): the refresh of the pages; and section 42 (R-OG-42.1 to R-OG-42.4): a stricter test of UX and UI and at least three design rounds; and section 43 (R-OG-43.1 to R-OG-43.4, SQLite 3.54.0 or later included): measure again on CPython 3.14.8 or later and re-issue the ITSO verdict; and section 44 (R-OG-44.1): UTF-8 stays the standard; and section 45 (R-OG-45.1 to R-OG-45.4): a shorter test suite that passes whoever runs it; and section 46 (R-OG-46.1 to R-OG-46.4): no step waits without working; and nothing else.
For R-OG-39.4, measure the real usage output of each installed provider yourself; do not ask the operator for it.
Read docs/design/brief.md first; name the reference or the brief line each decision follows.
The ui_designer follows R1 (AgentOS, dark green) for the look; the ux_analyst studies R2 to R4 for how a run of agents is shown and read, and proposes the run page as a graph of its steps (one node per step with its agent, model and state, the selected node's details in a side panel).
The ux_analyst adds to docs/design/journeys.json the budget of each daily task of the brief (see which run needs me; launch a run; read why a step failed; check my allowance and my agents), with current measured and a target, and the ui_designer designs from that contract.
Define the tokens once, apply one visual language to the three pages (cards, status chips, one primary action per card, the Launch button visible without scrolling at 1024 px), keep the ten themes at WCAG 2.2 AA.
Propose the dark-green theme agentos, the brief's first candidate, in build/previews/themes/: offered, not adopted, the picker keeps its ten themes.
Every design is rendered with python tools/shoot.py at the five widths, the PNGs are opened and looked at by the signing role, and at least three render-critique-fix rounds are recorded in docs/design/visual-refresh.md.
Lower the launch task's controls_before towards its target without raising any other task; tests/test_web_journeys.py must stay green.
Cover it with the two plants of R-OG-38.6 and the two of R-OG-39.6 and the one of R-OG-40.2 and the one of R-OG-41.4. Raise the version to v2.8.0 in spec/orchestrator_gui.md and spec/orchestrator_gui.fr.md with the S1 item S1-61, re-pin, and re-run the spec gate.
Work on the task branch the console creates and leave the worktree committed.

## Plan

I've reviewed the draft against spec sections 38 to 46 and `orchestration/pins.py`. I'm returning the corrected plan below. Plan mode is active, so nothing was edited or committed, and the decisions file is created at implement.

# Plan of run 4cdab36dab54: release v2.8.0 (R-OG-38 to R-OG-46), reviewed

Phase `dev`, plan-review step. The branch is `task/v2.8.0`, clean at `036fe6c`. Sections 38 to 46 are already in the spec on `main`. The release row is still `v2.7.2` (first row of the version table, `spec/orchestrator_gui.md` line 123).

## Corrections made in review

1. **I0 pin (wrong in the draft).** The draft said the Part A write and the version write must happen before one pin. `PINS` in `orchestration/pins.py` holds only `orchestrator_gui.md` and `orchestrator_gui.fr.md`. `old_spec/acpgen_and_monitor.spec` is not pinned.
   - The pair is written once, in I0, and pinned once, in its own commit.
   - The Part A authority text (I9) and S1-61 move no pin. They are checked by the carrier and authority tests.
   - If any later step writes the pair, the pin table is re-measured and the spec gate re-run.
2. **D6 (test vs R-OG-45.4).** A strict `sqlite_version >= 3.54.0` test would be permanently red on the Windows `.venv` (3.50.4). That contradicts "green whoever runs it" (R-OG-45.4), and the plan cannot fix the host from WSL.
   - The floor check becomes a pure function `interpreter_floor(version_info, sqlite_version_info)`.
   - It is tested with faked versions, including a plant that reddens below the floor.
   - The live-host assertion reports a skip that names RS-W1 on a below-floor interpreter, and fails nowhere else.
   - R-OG-43.4 stays an open reservation for the operator, recorded with the measured 3.50.4.
3. **D2 (no operator question).** In `dev` nothing may be asked. The prudent reversible option is now a decision:
   - Run only forms that call no model.
   - Never run a metered `claude -p /usage`.
   - The question moves to the decisions file as a non-blocking note.
4. **D5, D6 and D2 are not operator questions.** They are recorded decisions with a reopen condition. The OUTCOME carries no questions.
5. **R-OG-38.3 versus R-OG-42.3.** Spec 38.3 asks for two rounds and 42.3 for three, the last one answering the tester. The plan keeps three. The signing role's PNG review is checked as one line per PNG.
6. **I6 budgets.** The new journeys enter `journeys.json` at the value measured before the refresh and must not rise. Only the launch task is required to go down, towards 12. The others have targets and are lowered only where free.

## Reconnaissance

**Spec**
- Sections 38 to 46 are at lines 1454 to 1652 of `spec/orchestrator_gui.md`. The French mirror starts its version table at line 134.
- The release authority is `AUTHORITY_SPEC_PATH` in `orchestration/delivery.py`. The first version row is read by `spec_release` (R-OG-25), and both mirrors must carry the same row.
- `PINNED_COMMIT` (`129b9dd…`) and `PINS` in `orchestration/pins.py` give the current blobs:
  - EN: `7ab137b1…`, 1652 lines.
  - FR: `2b7c8cde…`, 1632 lines.
- `old_spec/acpgen_and_monitor.spec` holds S1-60 at about line 4319, which is the model for S1-61. It carries no version row.
- `orchestration.__version__` is separate (S1-57) and stays unchanged.

**Design inputs**
- `docs/design/brief.md` and `docs/design/references/R1` to `R4`.
- `docs/design/journeys.json` holds one journey: launch, `controls_before` current 31, target 12.
- `docs/design/visual-refresh.md` does not exist yet.
- The newest design notes are `theme-revision`, `launch-page-redline` and `visual-brief`.

**Web code**
- `orchestration/web/server.py` (2418 lines):
  - The CSP literal at line 50 is `default-src 'none'; script-src 'self'; style-src 'self'`. Inline `style=` is forbidden.
  - `usage_block` is at about line 1272, `usage_window_line` at about 1199.
  - `not recorded` renders at lines 503 and 630.
- `orchestration/web/assets/app.js`:
  - `refresh()` (lines 126 to 175) only swaps `[data-state-for]` text.
  - `primeUsage()` is at about line 545 and is called at line 644.
  - The confirm dialog is at lines 470 to 500. "not recorded" is at line 47.
- `orchestration/web/assets/app.css` (449 lines) has seven colour tokens per theme in ten `[data-theme]` blocks. It has no spacing, radius, type or elevation tokens.
- `orchestration/web/views_json.py` holds `run_detail` and `choice_text`.

**Usage and backends**
- `orchestration/bridge.py`:
  - `STATUS_WINDOW` (about line 332) accepts one `· resets` segment.
  - `PROVIDER_COMMANDS` is at about line 212. `PROVIDER_STATUS_FORMS` marks `codex usage` and `vibe usage` as `unverified`.
  - `resolve_reset` (about line 1059) falls back to the real clock and returns `""` on `ZoneInfoNotFoundError`.
  - `probe_usage` (line 1511) splits an unconfirmed load from a confirmed click.
- `orchestration/backends.py`: the turn loops with a heartbeat are at lines 603 (Codex), 774 (Vibe) and 912 (Claude). `HEARTBEAT_SECONDS = 60`.
- `orchestration/state.py`: `_new_attempt` (about line 1263) snapshots `step["agent"]`, which is NULL without `--agent`. That is the cause of `not recorded`. Columns are added idempotently around lines 615 and 709.
- `orchestration/__main__.py` lines 542 to 560 resolve the agent kind: step, then run, then `default_agent_kind()`.
- `orchestration/sandbox.py:147` strips credential environment variables for spawns.

**Tests and tools**
- `tests/test_web_journeys.py`: `ControlCounter` counts enabled `a`, `button`, `input`, `select` and `textarea` before the first element carrying the primary marker. `body()` renders only `/launch` today.
- `tests/test_web_themes.py` parses six-digit hex tokens and a "contrast pairs" comment.
- `tests/test_web_gauges.py`, `tests/test_web_usage.py` and `tests/test_shoot_tool.py` exist.
- `tools/shoot.py` writes to `build/shots`, honours only `dark`, has a fixed 1600 px height and no run-page default, and imports `tests/support/web_fixtures`.
- Count-pinning tests that a removal moves:
  - `SUITE_FLOOR = 1959` (`tests/support/contracts.py:85`) and `LIVE_SUITE_FLOOR = 1230` (line 90), used by `tests/test_v250_floor.py`.
  - `tests/test_carrier_figures.py`: `Ran 1959`, the floor quotes, and the census table at `census_figures`.
  - `LAST_S1_ITEM = 60` (`contracts.py:136`).
- Version assertions to move to `v2.8.0`:
  - `tests/test_orchestration_phase_migration.py:298`
  - `tests/test_release_docs.py:142`
  - `RELEASE_TOKEN` at `tests/test_orchestration_delivery.py:34`
  - the `v2.7.2` row lookup at `tests/test_carrier_figures.py:740`, which must name S1-61

**Host facts measured by the consultations**
- WSL: CPython 3.14.10, SQLite 3.54.1.
- Windows `.venv`: CPython 3.14.10 (its `pyvenv.cfg` says 3.14.7) and SQLite 3.50.4. That fails R-OG-43.4.
- Installed provider CLIs: `claude`, `codex` and `vibe` in `~/.local/bin`. `ollama` and `gemini` are absent.
- In WSL, `test_web_usage` and `test_web_gauges` pass (84 tests). The five R-OG-39.7 failures all end with `reset_at == ""`.
  - Suspected cause: no `tzdata` on Windows.
  - This is a diagnosis, not a measurement. I1 measures it first.
- Suspected causes of the 30-versus-5 difference (R-OG-45.4):
  - `LAUNCH_ENV_KEYS & os.environ` read at `test_web_usage.py:269,276` and `test_web_service.py:1158`;
  - expectations built from `os.environ` at `test_orchestration_sandbox.py:457,463`;
  - tests that call real CLIs when `spawn=None`;
  - `shutil.which` use across the suite;
  - the real clock when `now=None`.

## Roles and their contribution

The `ux_analyst` and `ui_designer` contributions match the scope. Sections 38 and 42 touch a visual interface and a user flow, so both were consulted, the UX analyst first and the UI designer consuming its contract.

| Role | Contribution | Impact |
| --- | --- | --- |
| `analyst` | The request's open questions are closed by the operator's text and spec sections 38 to 46. | No impact, no subagent |
| `dba_dwh_specialist` | One additive `attempts` column and no data pipeline. The architect covers the schema. | No impact, no subagent |
| `ux_analyst` | Studied R2 to R4. Proposes the run page as an ordered list of step nodes: number (R4), name, status chip with a word, agent and model (R2, R3), attempts and duration. The selected node (`aria-pressed`, outlined per R2) fills a side panel, placed under the graph at 768 px and below. Built as list items, not a canvas. Links are CSS only. Polling swaps text only. Wording is "step", "agent", "model", "waiting for you". Supplies the `journeys.json` budgets below. Four renderers are needed in `test_web_journeys`. | Yes |
| `ui_designer` | Follows R1. Adds a second `:root` token group: spacing 4/8/12/16/24/32, radius 4/8/12, type ratio 1.25 from 16 px, three elevations, and status-tint tokens per theme, each with its own contrast pair. Pattern per page: card with at most one filled button, pill chip with word and dot, right-aligned label-value rows, large figures. Launch at 1024 px keeps request, phase and the Launch button visible, with the per-step agent and model pairs and the options in a closed `<details>` "Advanced". Usage bars use `<meter>`. Proposes `agentos` (below). | Yes |
| `architect` | `attempts.agent` column (D4), `ActivityClock` design, `run_detail` as the single serializer. | Yes |
| `developer` | The five-failure diagnosis, the I1 to I9 split and file ownership. | Yes |
| `tester` | The plants, the R-OG-42.1 report format and the count-pinning tests. | Yes |
| `itso` | SEC-39a to f, SEC-43a to c, SEC-44a to b and SEC-46a to d. Verdict re-issued at the new blob. | Yes |
| `spec_specialist` | The version bump, S1-61 and the re-pin procedure. | Yes |
| `documentalist` | The task note, release document, changelog, carrier figures and Part A authority text. | Yes |

**`journeys.json` budgets (UX analyst, measured by `/tmp/ux_measure.py`)**

| Task | Page and primary action | Current | Target |
| --- | --- | --- | --- |
| see which run needs me | `/`, first run link | 10 | 4, via a "Waiting for you" strip first in `main` |
| launch a run | `/launch`, `data-action=launch` | 31 | 12 |
| read why a step failed | `/runs/{id}`, the failed step's link | 9 plus its position (9 to 14) | 10, via a first-focus "failed step" link |
| check allowance and agents | `/providers`, Read usage | unmeasured, measured at I6 start | 10 (one page-wide control) |

Every page starts with 9 chrome controls (skip link, 6 nav links, theme select, Auto-refresh).

**`agentos` theme.** Offered only: it goes to `build/previews/themes/agentos.css` and the picker keeps its ten themes.

| Token | Value |
| --- | --- |
| `--paper` | `#0b120e` |
| `--ink` | `#e6efe9` |
| `--rule` | `#5f8a70` |
| `--accent` | `#3ddc84` |
| second surface | `#111b15` |
| warn | `#f0a04b` |
| fault | `#ff7b72` |

Contrast is checked with the existing `contrast()`:
- At 4.5: ink on paper, ink on surface, accent on paper, paper on accent, muted label on surface, chip ink on tint.
- At 3: rule, focus and meter-track on paper.

## Decisions (recorded in `docs/tasks/run-4cdab36dab54-decisions.md` by the first implement commit)

Each row gives the choice, the reason and a non-blocking question for the operator. Reservations carry an owner and a reopen condition.

| ID | Choice | Reason | Question for the operator |
| --- | --- | --- | --- |
| D1 | Usage bars use `<meter>` with fixed classes. The CSP is unchanged. | The CSP forbids `style="width:N%"` (SEC-39f). Brief "Scale" and R1 "Numbers". | None |
| D2 | For R-OG-39.4, run only forms that call no model (`--help`, an explicit usage subcommand, or a read-only disk source), through the sandboxed `spawn`. Never run a metered `claude -p /usage`. A provider with no free form keeps R-OG-36.5. | A metered call may spend quota. | Authorise one metered `/usage` call per provider? Non-blocking. |
| D3 | The auto-read on load never sends `confirm`. The page-wide control sends it only on its own confirmed click. | R-OG-17.1, SEC-39a, SEC-39b. | None |
| D4 | The agent is recorded on the attempt at creation (`attempts.agent`, idempotent `ALTER TABLE`) and `model_resolved` is kept. Old rows stay `not recorded`. | The agent is NULL at `_new_attempt` without `--agent`. | None |
| D5 | Idle limit 300 s, set by a CLI flag and one new environment key. It is a validated integer with a lower and an upper bound. 0 or a negative value is refused. The retry count is capped and the end is audited. | R-OG-46.1, SEC-46b to d. | A different default? |
| D6 | R-OG-43.4 on the Windows `.venv`: the floor logic is a pure function tested with faked versions, and the live assertion skips with a message naming RS-W1 below the floor. The measured 3.50.4 and its cause (the interpreter's own `DLLs/sqlite3.dll`) are recorded. Reservation RS-W1, owner the operator, reopens when a CPython build with SQLite 3.54 or later is installed. | The DLL cannot be replaced from WSL. A permanently red live test would contradict R-OG-45.4. | Which CPython build for Windows? Non-blocking. |
| D7 | R-OG-39.7 and R-OG-45.4 are fixed in one hermetic test base: cleared environment, fake PATH, frozen `now`, and a `spawn` that fails loudly when real. `tzdata; sys_platform == "win32"` goes into `pyproject.toml`, `requirements.txt` and `requirements.lock`, if I1 measures that cause. | The two clauses share a cause. | None |
| D8 | `SUITE_FLOOR` stays the historical v2.5.0 figure. `LIVE_SUITE_FLOOR` and the census table move to measured figures regenerated by a row, never typed. | Removals in I8 move the counts. | None |
| D9 | `tools/shoot.py` is fixed first: `--out`, a `data-theme` wrapper so `agentos` can be shot, a full-height capture and a run-page default. | The UI designer found these defects. | None |
| D10 | Three design rounds, not two. | R-OG-42.3 over R-OG-38.3. | None |

## Increments

Each increment is one task on `task/v2.8.0`, with sub-branches where files are disjoint. Each lands with its plants and offline checks.

- **I0, spec and pin gate.** Owner: `spec_specialist`.
  - Add the `v2.8.0` first row to both mirrors with S1-61.
  - Add S1-61 to `old_spec/acpgen_and_monitor.spec`.
  - Move `LAST_S1_ITEM` to 61 and the three version assertions to `v2.8.0`.
  - Re-pin `PINS` and `PINNED_COMMIT` in `orchestration/pins.py` in its own commit.
  - Record before and after in the task note: `git rev-parse HEAD`, sha256 and line counts of both files, and whether the blob differs.
  - Re-run the spec gate and re-issue the ITSO verdict at the new blob.
  - The gate is `test_spec_blob_pin`, `test_spec_authority`, `test_spec_truthup`, `test_carrier_figures` and `test_release_docs`.
- **I1, determinism and parser.** Owner: `developer`, files `bridge.py`, `pyproject.toml`, `requirements*` and `tests/support`.
  - First measure the five failures and the 30-versus-5 cause:
    - run under `env -i`;
    - run under `TZ=Pacific/Kiritimati` and `TZ=America/Los_Angeles`;
    - run with node and git hidden;
    - run with the clock after 2027-01-01.
  - Record the cause.
  - Fix them in the hermetic base (D7).
  - Extend `STATUS_WINDOW` with an optional middle segment before `resets` (R-OG-39.5).
  - Add a `PROVIDER_PARSERS` table, with D2's measured forms (R-OG-39.4).
  - Keep the R-OG-36.3 notice fixtures.
- **I2, agent and model (R-OG-40).** Owner: `developer`, files `state.py`, `__main__.py` and `views_json.py`.
  - Record the agent per D4.
  - Show the step's model, else the model the agent reports, else `model not reported`.
  - Plant: drop the run's agent from the attempt.
- **I3, usage page (R-OG-39).** Owner: `developer`, files `server.py`, `app.js` and CSS.
  - One page-wide control and none per card.
  - `primeUsage` reads every provider on each load and updates the cards without a reload.
  - Bars use `<meter>`.
  - Plants: a second "Read usage" control, and a load that no longer reads.
- **I4, refresh (R-OG-41).** Owner: `developer`, files `app.js` and `views_json.py`. It follows I3, because both edit `server.py` and `app.js`.
  - The task note lists, per page, each value shown and how it is refreshed.
  - `run_detail` is the single serializer.
  - The poll patches `data-field` cells (status, attempts, duration, start, agent, model, tasks, transcript) and inserts run-list rows for new ids, including runs created from the command line.
  - Text-only patching keeps focus and scroll.
  - A failed poll keeps the last values.
  - A reload reads the store per request.
  - Plant: one run-page value left out of the refresh.
- **I5, watchdog (R-OG-46).** Owner: `developer`, file `backends.py`. It runs in parallel with I2.
  - An `ActivityClock` is touched by any message from the agent or its subagents and by any live child of the console's own turn process. It is shared by the three loops.
  - A new `IdleTimeout` ends the turn as `failed`. Its reason passes the masker and is fed to the next attempt.
  - The heartbeat becomes `still running … last activity 4m12s ago (waiting on subagent)`, with a throttled `attempts.last_activity` for the run page.
  - Kill the process tree on expiry.
  - Prompt rule for R-OG-46.3 in the delivery prompts and `agents/*.md`, enforced by a stub test.
  - Plant: remove the limit.
  - Stubs: one that waits forever is ended and retried, and one running a long command is not.
  - Stub for an interrupted subagent.
- **I6, visual refresh (R-OG-38, R-OG-42).** Owners: `ux_analyst`, then `ui_designer`, then `developer`.
  - The `ux_analyst` writes the budgets into `journeys.json` first. The `ui_designer` designs from that contract.
  - Tokens defined once. Cards, chips and one primary action per card on Launch, Runs (list and run page as a graph with a side panel) and Providers.
  - The needs-me strip and the failed-step link are added.
  - The Launch button is visible without scrolling at 1024 px, with the extras in "Advanced".
  - Lower the launch `controls_before` towards 12 without raising any other task.
  - `test_web_journeys.py` stays green with new renderers for the run page, Providers and the list.
  - Fix `tools/shoot.py` per D9. Render every page at 320, 768, 1024, 1440 and 2560 in a light and a dark theme.
  - `agentos` goes to `build/previews/themes/`.
  - All ten themes keep AA, including the tint tokens.
  - Plants: twenty extra controls before the primary action, a missing page image, a dead control and an overflow (R-OG-42.2).
  - R-OG-42.4 writes each role's duties into `agents/tester.md`, `agents/ux_analyst.md` and `agents/ui_designer.md`.
  - `docs/design/visual-refresh.md` records at least three rounds (D10):
    - Round 1: tokens, cards and chips on `/`, Launch and the run page.
    - Round 2: the Providers bars, the side panel at 768 px and below, and the 320 px overflow.
    - Round 3: the tester's findings.
    - Each round records, per page, what was weak, what changed, and the before and after PNG under `build/previews/design/<round>/`.
    - Each decision names the reference or brief line it follows.
  - The signing role opens every PNG and records one critique line each.
  - The tester's report has one line per page, width, control, task and state. Defects go back to the developer in the same run.
- **I7, UTF-8 (R-OG-44).**
  - Audit every `subprocess`, `Popen` and `text=True` call, plus file reads and writes, for a missing `encoding`.
  - Check: a usage report and a request holding `·`, accents and CJK render unchanged under `LC_ALL=C` and `PYTHONUTF8=0`.
  - HTTP responses declare `charset=utf-8`.
- **I8, shorter suite (R-OG-45).** Owner: `tester` or `developer`. It runs last, because pruning needs the plants of I2 to I6.
  - Measure before and after on the same host and interpreter: `Ran N` and wall time at `--jobs 1` and `--jobs 4`, with the slowest tests named.
  - Find duplicates by AST hash and a requirement-to-test map.
  - Remove only duplicates, withdrawn behaviour and unused fixtures.
  - The note lists each removal with its reason and the remaining test. No plant required by the spec is removed.
  - Re-point the floors and census by row (D8), with a plant that deletes one test and reddens the census.
  - `--jobs N` still works.
- **I9, interpreters and documents (R-OG-43).**
  - Record `sys.version` and `sqlite3.sqlite_version` for each interpreter.
  - Re-measure the full suite, the guard set and `sqlite3` on 3.14.8 or later, with each command and its result.
  - The ITSO re-issues the R-A-36 table with both CVE identifiers, source URL and date, at the new blob. The advisory fix status is fetched from published sources, because the consultation did not verify it. An identifier still in range stays blocking, and the run signs no acceptance.
  - Documentation:
    - `docs/tasks/<id>.md` per task, with the user-visible changes, how to try them, evidence and limits.
    - `docs/releases/v2.8.0.md`, with the heading "Verification results".
    - The Part A authority documentation in `old_spec/acpgen_and_monitor.spec` (ACP flow, twelve roles, console).
    - `docs/design/README.md` links.
    - A `CHANGELOG.md` `[Unreleased]` entry with Added, Changed and Fixed, citing R-OG-38 to 46.
  - Every test count, `Ran N` and carrier figure is generated by a `test_carrier_figures` row, never typed.

**Order.** I0, I1, then I2 and I5 in parallel, then I3 and I4, then I6, I7 and I8 together, then I9. I3 and I4 are serialised because both edit `server.py` and `app.js`.

## Acceptance checks

| Clause | Check | Plant that reddens it |
| --- | --- | --- |
| R-OG-38.1, 38.5 | Each token is defined once. The three pages use them and none is in the browser default look. The 320 px render has no overflow. All ten themes pass the contrast pairs. | A page left in the default look; an overflow |
| R-OG-38.3, 42.3 | PNGs exist for every page and width. Three recorded rounds hold before and after images. | A removed page image (R-OG-38.6) |
| R-OG-38.4 | `tests/test_web_journeys.py` is green. Launch is below 31 and no other task is raised. | Twenty extra controls before the primary action (R-OG-38.6) |
| R-OG-39.1, 39.2, 39.3, 39.5 | The page has exactly one "Read usage" control. One load renders each provider's reading. There is one `<meter>` per window. The `Current session: 25% used · 32m of 5h · resets Dec 14, 1am (Europe/Brussels)` line renders a 25% bar with its reset. | A second control; a load that no longer reads (R-OG-39.6) |
| R-OG-39.4 | One synthetic fixture per provider in the measured form renders the values it states and no other. | None beyond the fixtures |
| R-OG-39.7 | The five tests pass with the clock before and after a New Year, in a hermetic base, with and without `tzdata`. | None beyond the five |
| R-OG-40.1, 40.2 | A stub run with no `--agent` and no `--model` shows its agent on every attempted step, running and passed. | Dropping the run's agent from the attempt |
| R-OG-41.1 to 41.4 | A store changed under a loaded page shows within two polls. A reload shows the new value. Focus and scroll do not move. The task note has the per-page table. | One run-page value left out of the refresh |
| R-OG-42.1, 42.2 | The tester's report has one line per page, width, control, task and state. Each daily task is walked from its page. | A dead control; an overflow |
| R-OG-42.4 | Each of the three profiles states its own duties. | None |
| R-OG-43.1 to 43.4 | Both interpreters are recorded, with none below 3.14.8 and the SQLite floor reported (RS-W1 for Windows). The table has both CVEs with source and date. | The pure floor function fails below the floors |
| R-OG-44.1 | A report and a request with `·`, accents and CJK render unchanged under `LC_ALL=C` and `PYTHONUTF8=0`. | A call with no `encoding` |
| R-OG-45.1 to 45.4 | Count and wall time before and after, with the after lower. `--jobs` works. The same green result from developer, tester, operator and `env -i`. | One deleted test reddens the census |
| R-OG-46.1 to 46.4 | A stub that waits is ended and retried. A stub running a long command is not. The heartbeat and run page show the age of the last activity. An interrupted subagent leads to a restart or a recorded gap. | Removing the limit |

**Security checks (ITSO), applied from the first increment**
- SEC-39a to f: no confirm without a click, zero interface calls on load, spawns only through the sandboxed `spawn`, fixed disk sources, throttle kept, CSP unchanged.
- SEC-ESC: every provider label, notice, reset, agent and model enters through `textContent`.
- SEC-46a to d: the process tree is killed, the limit is bounded, and the recorded reason is masked.
- SEC-44a and b: the encoding and charset checks.

## Lessons from earlier reviews

These are records of classes of error. Each applies here, and the rule and check below prevent it from the first increment.

1. **Carrier figures that drift** (runs 0f551bf6afd1 and b4123a8825d5: `Ran 1959`, census rows, "two vs three" counts, stale line citations, RV-3/RV-5/RV-7/RV-9/RV-14 to RV-17).
   - Rule: no test count, `Ran N`, skip count, census row or `:line` citation is typed in a note or release document. Cite by heading.
   - Check: a `test_carrier_figures` row regenerates each figure, and a plant that changes one reddens it.
2. **Checks that cannot redden** (F22, F26, RV-1, RV-2, RG-03 "vacuous control").
   - Rule: every new claim has a plant that makes it fail, and a test reads its expected values from the spec rather than from the module constant.
   - Check: for each plant in the table, the tester reverts the fix in a copy and records that the check reddens. I8 pruning keeps the plants.
3. **A refresh or action that blanks or drops a reply** (F21, F24, R-OG-20.5, R-A-62).
   - Rule: an update never replaces a measured value with an empty one. A change of the agent reloads what depends on it.
   - Check: a failed poll keeps the last values and shows "Last update HH:MM, retrying". A failed usage read does not blank a card.
4. **A control with no effect** (the launch Branch field that never reached the service, R-OG-21.1).
   - Rule: every control added or kept is activated end to end.
   - Check: the R-OG-42.1 report row per control states the service or store effect.
5. **Evidence borrowed from another run or another blob** (a borrowed `Ran 1959`, a verdict at an old blob, a pin table with the previous pin).
   - Rule: every figure is measured on the commit it states, and the blob-pin procedure runs after every write to the pair.
   - Check: the pin table is re-measured at the final commit, and the ITSO verdict is re-issued at that blob.
6. **A gate that is not reliably green** (b4123a8825d5: red in some full discovers, an unjoined thread locking the store).
   - Rule: the full suite is run more than once.
   - Check: at least three consecutive green full discovers at the final SHA, one concurrent pair, and `--jobs 1` and `--jobs 4`.
7. **Tests that depend on the host** (the five usage tests, 30 vs 5 failures).
   - Rule: no test reads the date, time zone, agent-session environment or installed tools.
   - Check: the `env -i`, TZ, hidden-tools and after-New-Year run (R-OG-45.4).
8. **Design signed without looking** (the premise of R-OG-38.3).
   - Rule: the signing role opens every PNG.
   - Check: `visual-refresh.md` lists each PNG viewed with a critique line, and a missing image reddens the suite.
9. **Records that contradict the tree** (RD tallies against the note and release document, F25, RG-56, RG-61/62).
   - Rule: one writer per figure, and tallies derive from the register.
   - Check: a row compares the note, the release document and the decisions file.
10. **Count-pinning tests broken by removal** (I8).
    - Rule: removals move the floors in the same commit.
    - Check: `test_v250_floor` and `test_carrier_figures` stay green after I8, and the census plant reddens.
11. **Subprocess and environment leakage** (children spawning a bare PATH name, credentials inherited, absolute account paths printed).
    - Rule: every provider read and CLI form is measured through the sandboxed `spawn` with credential variables stripped, and recorded outputs are redacted.
    - Check: the R-OG-8.7 scan finds no planted credential or personal path in the note's recorded outputs.
12. **A refused path that still writes, and untrusted text reaching markup** (RG-01, RG-16).
    - Rule: the read-only usage load never writes. Provider text enters the page only through `textContent`.
    - Check: a load against a read-only store changes no byte, and a planted `<script>` label renders as text.

## Verification

- Full suite: `python -m unittest discover -s tests`, and `python -m orchestration test --jobs 1` and `--jobs 4`, in WSL and on the Windows `.venv`. The Windows run reports RS-W1 as a skip, not a failure.
- `python tools/shoot.py` for the three pages at five widths in a light and a dark theme. Every PNG is opened.
- The I0 spec gate tests.
- Before finishing:
  - verify that only authorised files changed;
  - display the summary, the checks, the files, the target branch and the message;
  - end with the "Commit and push / Commit only / Keep changes local" question as the last element.

## Gaps and reservations (not blocking in `dev`)

- **Available roles:** all consulted roles were available, and no role is missing.
- **RS-W1:** the Windows `.venv` loads SQLite 3.50.4. Owner is the operator. It reopens when a CPython build with SQLite 3.54 or later is installed.
- **CVE fix status:** `CVE-2026-19445` and `CVE-2026-19553` in 3.14.8 are not verified by the consultation. The ITSO fetches the status at re-issue, and the run signs no acceptance.
- **tzdata diagnosis:** the cause of the five failures is not measured on Windows, since the consultation ran only in WSL. I1 measures it first.
- **Unverified provider forms:** `codex usage` and `vibe usage` are `unverified` (D2). A provider with no free form keeps R-OG-36.5.
- **Non-blocking notes for the operator**, recorded in the decisions file: D2 (a metered `/usage` call), D5 (the default idle limit) and D6 (which Windows CPython). No question is returned.
- **No file was modified in this step.** Plan mode forbids writes, so the corrected plan is returned here for the console to save and no commit was made. The decisions file `docs/tasks/run-4cdab36dab54-decisions.md` is created and committed by the first implement step.
