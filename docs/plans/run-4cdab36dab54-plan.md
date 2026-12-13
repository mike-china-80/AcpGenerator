# Plan of run 4cdab36dab54

Written by the orchestration console from the `plan` step (passed), phase dev.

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

# Plan: release v2.8.0 (R-OG-38 to R-OG-46)

Run 4cdab36dab54, phase `dev`, read-only plan step. Seven roles were consulted, each through one subagent: `ux_analyst`, `architect`, `developer`, `tester`, `itso`, `spec_specialist` with `documentalist`, and `ui_designer`. They ran in two waves, with the UX analyst's flow contract feeding the UI designer. Nothing was edited or run that changes state. Branch `task/v2.8.0` is clean at `ae26590`, so this plan is not committed from here.

## Context

Sections 38 to 46 are already in the spec on `main` (`ae26590`). The release row is still `v2.7.2`. The release asks for these changes and nothing else:
- a visual refresh of Launch, Runs and Providers;
- a page-wide usage reading;
- the agent and model shown on every step;
- pages that refresh by themselves;
- a stricter UX and UI test with three design rounds;
- a re-measure on CPython 3.14.8 or later and SQLite 3.54.0 or later;
- UTF-8 kept as the standard;
- a shorter suite that passes whoever runs it;
- an idle watchdog for steps.

## Reconnaissance

**Spec** (`spec/orchestrator_gui.md`, French mirror `spec/orchestrator_gui.fr.md`):
- Sections 38 to 46 are at lines 1454 to 1652.
- The version table's first row is at line 123 (`v2.7.2`); the French table starts at line 134.
- The release authority is `AUTHORITY_SPEC_PATH` in `orchestration/delivery.py`, and `spec_release` reads the first row (`R-OG-25`).
- `old_spec/acpgen_and_monitor.spec`: S1-60 is at about line 4319, and S1-61 is the model for the new item.
- `orchestration/__version__` is the component version, is separate (S1-57), and stays unchanged.

**Design inputs:**
- `docs/design/brief.md` and `docs/design/references/R1` to `R4`.
- `docs/design/journeys.json` holds one journey today: launch, `controls_before` current 31, target 12.
- `docs/design/visual-refresh.md` does not exist yet.
- The three newest design notes are `docs/design/{theme-revision,launch-page-redline,visual-brief}.md`.

**Web code:**
- `orchestration/web/server.py` (2418 lines):
  - CSP literal at line 50: `default-src 'none'; script-src 'self'; style-src 'self'`. Inline `style=` is forbidden.
  - `usage_block` at about line 1272 and `usage_window_line` at about line 1199.
  - `not recorded` rendering at lines 503 and 630.
- `orchestration/web/assets/app.js`:
  - `refresh()` at lines 126 to 175 only swaps `[data-state-for]` text.
  - `primeUsage()` at about line 545, called at line 644.
  - The confirm dialog at lines 470 to 500.
  - "not recorded" at line 47.
- `orchestration/web/assets/app.css` has 449 lines and seven colour tokens per theme in ten `[data-theme]` blocks. There are no spacing, radius, type or elevation tokens.
- `orchestration/web/views_json.py`: `run_detail` and `choice_text`.

**Usage and backends:**
- `orchestration/bridge.py`:
  - `STATUS_WINDOW` (about line 332) takes only one `· resets` segment.
  - `PROVIDER_COMMANDS` at about line 212 and `PROVIDER_STATUS_FORMS` (`codex usage` and `vibe usage` are `unverified`).
  - `resolve_reset` (about line 1059) falls back to the real clock and returns `""` on `ZoneInfoNotFoundError`.
  - `probe_usage` at line 1511 splits an unconfirmed load from a confirmed click.
- `orchestration/backends.py`: turn loops with a heartbeat at lines 603 (Codex), 774 (Vibe) and 912 (Claude). `HEARTBEAT_SECONDS = 60` and the text is `still running (Ns elapsed)`.
- `orchestration/state.py`: `_new_attempt` at about line 1263 snapshots `step["agent"]`, which is NULL without `--agent`. This is the cause of `not recorded` in R-OG-40. Columns are added idempotently around lines 615 and 709.
- `orchestration/__main__.py` lines 542 to 560 resolve the agent kind: step, then run, then `default_agent_kind()`.
- `orchestration/sandbox.py:147` strips credential environment variables for spawns.

**Tests and tools:**
- `tests/test_web_journeys.py`: `ControlCounter` counts enabled `a`, `button`, `input`, `select` and `textarea` before the first element carrying the primary marker. `body()` renders only `/launch` today.
- `tests/test_web_themes.py` parses six-digit hex tokens and a "contrast pairs" comment.
- `tests/test_web_gauges.py`, `tests/test_web_usage.py` and `tests/test_shoot_tool.py`.
- `tools/shoot.py` writes to `build/shots`, honours only `dark`, uses a fixed 1600 px height, has no run-page default, and imports `tests/support/web_fixtures`.
- Count-pinning tests that a removal breaks:
  - `FLOOR == 1959` in `tests/test_v250_floor.py` (`contracts.SUITE_FLOOR`, `tests/support/contracts.py:85`);
  - `LIVE_SUITE_FLOOR = 1230` (`contracts.py:90`);
  - `tests/test_carrier_figures.py`: `Ran 1959` in the v2.5.0 documents, the floor quotes at lines 508 to 531, and the census table at `census_figures`, line 813;
  - `LAST_S1_ITEM = 60` at `contracts.py:136`.
- Version assertions to move to `v2.8.0`: `tests/test_orchestration_phase_migration.py:298`, `tests/test_release_docs.py:142` and `RELEASE_TOKEN` at `tests/test_orchestration_delivery.py:34`.
- The `v2.7.2` row lookup at `tests/test_carrier_figures.py:740` must name S1-61.

**Host facts measured by the consultations:**
- WSL: CPython 3.14.10, SQLite 3.54.1.
- Windows `.venv`: CPython 3.14.10 (its `pyvenv.cfg` says 3.14.7), SQLite 3.50.4. That fails R-OG-43.4.
- Installed provider CLIs: `claude`, `codex` and `vibe` in `~/.local/bin`. `ollama` and `gemini` are absent.
- In WSL, `test_web_usage` and `test_web_gauges` pass (84 tests). The five R-OG-39.7 failures all end with `reset_at == ""`.
  - Suspected cause: no `tzdata` on Windows, because `pyproject` has no dependencies.
  - This is a diagnosis, not a measurement, and the first implement step must measure it.
- Suspected cause of the 30-versus-5 suite difference (R-OG-45.4):
  - `LAUNCH_ENV_KEYS & os.environ` read in tests at `test_web_usage.py:269,276` and `test_web_service.py:1158`;
  - expectations built from `os.environ` at `test_orchestration_sandbox.py:457,463`;
  - tests that call real CLIs when `spawn=None`;
  - `shutil.which` use across the suite;
  - the real clock when `now=None`.
- The measurement script `/tmp/ux_measure.py` gave the budgets below.

## Roles and their input

| Role | Input | Impact |
| --- | --- | --- |
| `analyst` | The request's open questions were closed by the operator's text and spec sections 38 to 46. | No impact, no subagent |
| `dba_dwh_specialist` | One additive column or two on `attempts`, no data pipeline. | No impact, no subagent. The architect covers the schema. |
| `ux_analyst` | See wave 1 below. | Yes |
| `ui_designer` | See wave 2 below. | Yes |
| `architect` | See the increments and the decisions below. | Yes |
| `developer` | The five-failure diagnosis, the I1 to I7 split and file ownership. | Yes |
| `tester` | The plants, the R-OG-42.1 report format and the count-pinning tests. | Yes |
| `itso` | SEC-39a to f, SEC-43a to c, SEC-44a to b and SEC-46a to d. | Yes |
| `spec_specialist` | The version-bump procedure, S1-61 and the re-pin. | Yes |
| `documentalist` | The task note, the release document, the changelog and carrier figures. | Yes |

**Wave 1 (UX analyst).** Studied R2 to R4 and measured the served markup.
- The run page is an ordered list of step nodes. Each node shows its number (R4), name, a status chip with a word, agent and model (R2, R3), attempts and duration.
- A selected node (`aria-pressed`, outlined per R2) fills a side panel. The panel sits under the graph at 768 px and below.
- It is built as list items, not a canvas. Links are CSS only and carry no information. Polling swaps text only.
- Wording uses "step", "agent", "model" and "waiting for you", and never "stage" or "job".
- Measured budgets for `docs/design/journeys.json`:

| Task | Page and primary action | Current | Target |
| --- | --- | --- | --- |
| see which run needs me | `/`, first run link | 10 | 4, via a "Waiting for you" strip first in `main` |
| launch a run | `/launch`, `data-action=launch` | 31 | 12 |
| read why a step failed | `/runs/{id}`, the failed step's link | 9 plus its position (9 to 14) | 10, via a first-focus "failed step" link |
| check allowance and agents | `/providers`, Read usage | unmeasured | 10 (one page-wide control) |

- Four renderers are needed in `test_web_journeys`, since nothing covers the run or Providers pages today. The Providers renderer needs a snapshot.
- Every page starts with 9 chrome controls (skip link, 6 nav links, theme select, Auto-refresh).

**Wave 2 (UI designer).** It follows R1, which is the brief's visual reference.
- A second, theme-independent `:root` token group:
  - spacing 4, 8, 12, 16, 24, 32 (brief "Scale");
  - radius 4, 8, 12 (brief "Scale"; R1 "Shape");
  - type ratio 1.25 from 16 px;
  - three elevations (R1 "Surface");
  - status-tint tokens for ok, warn and fault in each theme, each with its own contrast pair.
- Pattern per page:
  - card with title, body and at most one filled button (brief "Structure" and "Primary action");
  - pill chip with a word and a dot (R1 "Shape"; brief "Status");
  - label-value rows right-aligned (R1 "Cards");
  - large figures with unit and delta (R1 "Numbers").
- Launch at 1024 px: request, phase and the Launch button stay visible. The per-step agent and model pairs and the remaining options go into a closed `<details>` "Advanced".
- Usage bars use `<meter>` with `::-webkit-meter-bar` and `::-moz-meter-bar` coloured by `--meter-fill` and `--meter-track`.
- `agentos` goes to `build/previews/themes/agentos.css` and is not adopted:

| Token | Value |
| --- | --- |
| `--paper` | `#0b120e` |
| `--ink` | `#e6efe9` |
| `--rule` | `#5f8a70` |
| `--accent` | `#3ddc84` |
| second surface | `#111b15` |
| warn | `#f0a04b` |
| fault | `#ff7b72` |

- Contrast pairs checked with the existing `contrast()`: ink on paper, ink on surface, accent on paper, paper on accent, muted label on surface and chip ink on tint at 4.5; rule, focus and meter-track on paper at 3.

## Decisions (to be recorded in `docs/tasks/run-4cdab36dab54-decisions.md` at implement)

The file does not exist yet. The first implement commit creates it, with the choice, reason, question for the operator and reservations.

| ID | Choice | Reason | Question for the operator |
| --- | --- | --- | --- |
| D1 | Draw usage bars with `<meter>`, with a fixed class set as fallback. Keep the CSP unchanged. | The architect proposed `style="width:N%"`, but the CSP forbids it (ITSO SEC-39f). | None |
| D2 | For R-OG-39.4, run only commands that do not call a model (`--help`, an explicit usage subcommand or a read-only disk source). Spawn them through the sandboxed `spawn`. Do not run `claude -p /usage` or anything that may spend quota. A provider with no free form keeps R-OG-36.5. | `claude -p /usage` may spend quota. | Authorise one metered `/usage` call per provider? |
| D3 | The auto-read on load never sends `confirm`. The page-wide control sends it only on its own confirmed click. | R-OG-17.1, SEC-39a and SEC-39b. | None |
| D4 | The agent is recorded on the attempt when it is created, as `attempts.agent` (idempotent `ALTER TABLE`), and `model_resolved` is kept. Old rows stay `not recorded`. | Architect: the agent is NULL at `_new_attempt` without `--agent`. | None |
| D5 | The idle limit is 300 s, set by a CLI flag and one new environment key. It is a validated integer with a lower and an upper bound. A value of 0 or a negative one is refused. The retry count is capped and the end is audited. | R-OG-46.1, SEC-46b to d. | Different default? |
| D6 | R-OG-43.4 on the Windows `.venv`. Add a test that asserts `sys.version_info >= (3,14,8)` and `sqlite3.sqlite_version_info >= (3,54,0)`. Record the measured 3.50.4 and its cause: the venv uses the interpreter's own `DLLs/sqlite3.dll`. Open reservation RS-W1: the operator installs a CPython build that ships SQLite 3.54 or later. | I cannot replace the DLL from WSL. This is not blocking in `dev`. | Which CPython build for Windows? |
| D7 | R-OG-39.7 and R-OG-45.4 are fixed in one hermetic test base (cleared environment, fake PATH, frozen `now`, a `spawn` that fails loudly when real). `tzdata; sys_platform == "win32"` goes into `pyproject.toml`, `requirements.txt` and `requirements.lock`. | The two clauses share a cause. | None |
| D8 | R-OG-45 floors: keep `SUITE_FLOOR` as the historical v2.5.0 figure. Move `LIVE_SUITE_FLOOR` and the census table to measured figures, regenerated by a row, never typed. | These tests pin counts that removals would move. | None |
| D9 | `tools/shoot.py` is fixed first: `--out`, a `data-theme` wrapper so `agentos` can be shot, a full-height capture and a run-page default. | The UI designer found these defects. | None |

## Increments

Each increment is one task on `task/v2.8.0` (sub-branches where files are disjoint). It lands with plants and its offline checks.

- **I0, spec and pin gate.**
  - Owner: `spec_specialist`.
  - Add the `v2.8.0` first row to both mirrors with S1-61.
  - Add S1-61 to `old_spec/acpgen_and_monitor.spec`.
  - Move `LAST_S1_ITEM` to 61 and the three version assertions to `v2.8.0`.
  - Re-pin `PINS` and `PINNED_COMMIT` in `orchestration/pins.py` in its own commit.
  - Re-run the spec gate and re-issue the ITSO verdict at the new blob.
  - Pin table per the standing rule: `git rev-parse HEAD`, sha256 and line counts of both files, and whether the blob differs.
  - Two spec writes (this one, and the Part A authority documentation by the `documentalist`) must be done before one pin, so one pin covers both.
  - The gate is these tests: `test_spec_blob_pin`, `test_spec_authority`, `test_spec_truthup`, `test_carrier_figures` and `test_release_docs`.
- **I1, determinism and parser.**
  - Owner: `developer`, files `bridge.py`, `pyproject.toml`, `requirements*` and `tests/support`.
  - First measure the five failures and the 30-versus-5 cause with `env -i` and `TZ=Pacific/Kiritimati`/`America/Los_Angeles`, then with node and git hidden, and under a clock after 2027-01-01. Record the cause.
  - Fix them in the hermetic base (D7).
  - Extend `STATUS_WINDOW` with an optional middle segment before `resets` (R-OG-39.5).
  - Add a `PROVIDER_PARSERS` table (R-OG-39.4).
  - Keep the R-OG-36.3 notice fixtures.
- **I2, agent and model (R-OG-40).**
  - Owner: `developer`, files `state.py`, `__main__.py` and `views_json.py`.
  - Record the agent per D4. Show the step's model, else the model the agent reports, else `model not reported`.
  - Plant: drop the run's agent from the attempt.
- **I3, usage page (R-OG-39).**
  - Owner: `developer`, files `server.py`, `app.js` and CSS.
  - One page-wide control and no per-card control. `primeUsage` reads every provider on each load and updates the cards without a reload. Bars use `<meter>`.
  - Plants: a second "Read usage" control, and a load that no longer reads.
- **I4, refresh (R-OG-41).**
  - Owner: `developer`, files `app.js` and `views_json.py`.
  - Add the verification in the task note: per page, each value shown and how it is refreshed.
  - Make `run_detail` the single serializer. The poll patches `data-field` cells (status, attempts, duration, start, agent, model, tasks, transcript) and inserts run-list rows for new ids, including runs created from the command line. Text-only patching keeps focus and scroll.
  - A reload reads the store per request.
  - Plant: one run-page value left out of the refresh.
- **I5, watchdog (R-OG-46).**
  - Owner: `developer`, file `backends.py`.
  - An `ActivityClock` is touched by any message from the agent or its subagents and by any live child of the console's own turn process. It is shared by the three loops.
  - A new `IdleTimeout` returns `failed` with a reason that passes the masker and is fed to the next attempt.
  - Heartbeat text becomes `still running … last activity 4m12s ago (waiting on subagent)`, with a throttled `attempts.last_activity` for the run page.
  - Kill the process tree on expiry.
  - Prompt rule for R-OG-46.3 in the delivery prompts and `agents/*.md`, enforced by a stub test.
  - Plant: remove the limit. Stubs: one that waits forever is ended and retried; one running a long command is not.
- **I6, visual refresh (R-OG-38, R-OG-42).**
  - Owners: `ux_analyst`, then `ui_designer`, then `developer`.
  - Tokens, cards, chips and one primary action per card on Launch, Runs (list and run page as a graph) and Providers. The needs-me strip and the failed-step link are added.
  - Launch button visible without scrolling at 1024 px, with the extras in "Advanced".
  - Lower the launch `controls_before` towards 12 without raising any other task, and add the other three journeys at their measured numbers.
  - `test_web_journeys.py` stays green with new renderers.
  - Tools: fix `tools/shoot.py` per D9, then render every page at 320, 768, 1024, 1440 and 2560 in a light and a dark theme.
  - `agentos` goes to `build/previews/themes/`.
  - All ten themes keep AA, including the new tint tokens.
  - Plants: twenty extra controls before the primary action, and a missing page image.
  - Profiles: R-OG-42.4 writes the duties into `agents/tester.md`, `agents/ux_analyst.md` and `agents/ui_designer.md`.
  - `docs/design/visual-refresh.md` gets at least three rounds (R-OG-42.3): round 1 tokens, cards and chips on `/`, Launch and the run page; round 2 the Providers bars, the side panel at 768 px and below, and the 320 px overflow; round 3 the tester's findings. Each round holds per page what was weak, what changed, and the before and after PNG under `build/previews/design/<round>/`. Each decision names the reference or brief line.
  - The signing role opens every PNG.
- **I7, UTF-8 (R-OG-44).**
  - Audit every `subprocess`, `Popen` and `text=True` call for a missing `encoding`.
  - Check: a report and a request holding `·`, accents and CJK render unchanged under `LC_ALL=C` and `PYTHONUTF8=0`.
- **I8, shorter suite (R-OG-45).**
  - Owner: `tester` or `developer`, done last, because pruning needs the plants of I2 to I6.
  - Measure before and after on the same host and interpreter: `Ran N` and wall time at `--jobs 1` and `--jobs 4`, with the slowest tests named. Detect duplicates by an AST hash and a requirement-to-test map.
  - Remove duplicates and tests of withdrawn behaviour only. Each removal is listed in the note with its reason and the remaining test, and no plant required by the spec is removed.
  - Re-point the floors and the census by row (D8), with a plant that deletes one test and reddens the census.
  - `--jobs N` must still work.
- **I9, interpreters and documents (R-OG-43).**
  - Record `sys.version` and `sqlite3.sqlite_version` for each interpreter.
  - Re-measure the full suite, the guard set and `sqlite3` on 3.14.8 or later.
  - The ITSO re-issues the R-A-36 table with both CVE identifiers, source URL and date, at the new blob. The advisory fix status must be fetched from published sources (the consultation did not verify it).
  - Documentation: `docs/tasks/<id>.md` per task, `docs/releases/v2.8.0.md` (heading "Verification results" so the carrier test recognises it), the Part A authority documentation (ACP flow, twelve roles, console) and `docs/design/README.md` links.
  - The `CHANGELOG.md` `[Unreleased]` section needs Added, Changed and Fixed entries citing R-OG-38 to 46.
  - Every test count, `Ran N` and carrier figure is generated by a `test_carrier_figures` row, not typed.

**Order.** I0, then I1 (so the baseline is trustworthy), then I2 and I5 in parallel, then I3 and I4, then I6, I7 and I8 together, then I9. I2 to I5 touch disjoint files except `server.py` and `app.js` (shared by I3 and I4), so those two are serialised.

## Acceptance checks

| Clause | Check | Plant that reddens it |
| --- | --- | --- |
| R-OG-38.1, 38.5 | Each token defined once; the three pages use them; the 320 px render has no overflow; all ten themes pass the contrast pairs. | Page left in default look; overflow |
| R-OG-38.3, 42.3 | PNGs exist for every page and width; three recorded rounds with before and after images. | Remove a page's image (R-OG-38.6) |
| R-OG-38.4 | `tests/test_web_journeys.py` green; launch below 31, no other task raised. | Twenty extra controls before the primary action |
| R-OG-39.1, 39.2, 39.3, 39.5 | One "Read usage" control; one load renders each provider's reading; one `<meter>` per window; the `Current session: 25% used · 32m of 5h · resets Dec 14, 1am (Europe/Brussels)` line renders a 25 percent bar with its reset. | A second control; a load that no longer reads (R-OG-39.6) |
| R-OG-39.4 | One synthetic fixture per provider in the measured form, which renders the values it states and no other. | None beyond the fixtures |
| R-OG-39.7 | The five tests pass with the clock before and after a New Year, in a hermetic base, with and without `tzdata`. | None beyond the five |
| R-OG-40.1, 40.2 | A stub run with no `--agent` and no `--model` shows its agent on every attempted step, running and passed. | Drop the run's agent from the attempt |
| R-OG-41.1 to 41.4 | A store changed under a loaded page shows in two polls; a reload shows the new value; no focus or scroll move. | One run-page value left out of the refresh |
| R-OG-42.1, 42.2 | Tester line per page, width, control, task and state; each daily task walked from its page; defects go back to the developer before the run ends. | A planted dead control; a planted overflow (R-OG-42.2) |
| R-OG-42.4 | Each of the three profiles states its own duties. | None |
| R-OG-43 | Both interpreters recorded, none below 3.14.8 or SQLite 3.54.0; table with both CVEs, source and date. | Version assertion test fails below the floors |
| R-OG-44.1 | A report and a request with `·`, accents and CJK render unchanged under `LC_ALL=C` and `PYTHONUTF8=0`. | None |
| R-OG-45.3, 45.4 | Count and wall time before and after, after lower, `--jobs` works; same green result from developer, tester, operator and operator's `env -i`, WSL and Windows. | Delete one test, and the census reddens |
| R-OG-46.1 to 46.4 | A stub that waits is ended and retried; a stub running a long command is not; the heartbeat and run page show the age of the last activity; an interrupted subagent leads to a restart or a recorded gap. | Remove the limit |

Security checks come from the `itso` and apply from the first increment:
- SEC-39a to f: no confirm without a click, zero interface calls on load, spawns only through the sandboxed `spawn`, fixed disk sources, throttle kept, CSP unchanged.
- SEC-ESC: every provider label, notice, reset, agent and model enters through `textContent`.
- SEC-46a to d: the process tree is killed, the limit is bounded, and the recorded reason is masked.
- SEC-44a and b: the encoding and charset checks.

## Lessons from earlier reviews

These are records of the classes of error. Each applies to this request, and the rule and check below prevent it from the first increment.

1. **Carrier figures that drift** (runs 0f551bf6afd1 and b4123a8825d5: `Ran 1959` vs counts, census rows, "two vs three" counts, stale line citations).
   - Rule: no test count, `Ran N`, skip count, census row or `:line` citation is typed in a note or release document.
   - Check: a `test_carrier_figures` row regenerates each one, and a plant that changes a figure reddens it. Cite by heading, not by line.
2. **Checks that cannot redden** (F22, F26, RS rows, "vacuous control" findings).
   - Rule: every new claim has a plant that makes it fail.
   - Check: for each plant in the table, the tester reverts the fix in a copy and records that the check reddens. I8 pruning must keep the plants.
3. **A refresh or action that blanks or drops a reply** (F21, R-OG-20.5, "reply dropped so the click blanks the list").
   - Rule: an update never replaces a measured value with an empty one.
   - Check: a failed poll keeps the last values and shows "Last update HH:MM, retrying", and a failed usage read does not blank a card. The poll patches text in place.
4. **A control with no effect** (the launch Branch field that never reached the service).
   - Rule: every control added or kept is activated end to end.
   - Check: the R-OG-42.1 report row per control, with the service or store effect.
5. **Evidence borrowed from another run or another blob** (a borrowed `Ran 1959`; a verdict at an old blob).
   - Rule: every figure is measured on the commit it states, and the blob-pin procedure runs after every spec write.
   - Check: the pin table is re-measured at the final commit, and the ITSO verdict is re-issued at that blob.
6. **A gate that is not reliably green** (b4123a8825d5: red in some full discovers).
   - Rule: the full suite is run more than once.
   - Check: at least three consecutive green full discovers at the final SHA, one concurrent pair, and `--jobs 1` and `--jobs 4`.
7. **Tests that depend on the host** (the five usage tests; 30 vs 5 failures).
   - Rule: no test reads the date, time zone, agent-session environment or installed tools.
   - Check: the `env -i`/TZ/hidden-tools/after-New-Year run (R-OG-45.4a).
8. **Design signed without looking** (the premise of R-OG-38.3).
   - Rule: the signing role opens every PNG.
   - Check: `visual-refresh.md` lists each PNG viewed with a critique line, and a missing image reddens the suite.
9. **Records that contradict the tree** (RD tallies against the note and the release document; stale sentences).
   - Rule: one writer per figure, and tallies derive from the register.
   - Check: a row compares the note, the release document and the decisions file.
10. **Count-pinning tests broken by removal** (I8).
    - Rule: removals move the floors in the same commit.
    - Check: `test_v250_floor` and `test_carrier_figures` stay green after I8, and the census plant reddens.
11. **Subprocess and environment leakage**: children spawning a bare PATH name, or inheriting credentials.
    - Rule: every provider read and CLI form is measured through the sandboxed `spawn` with the credential variables stripped.
    - Check: the R-OG-8.7 scan finds no planted credential in the note's recorded outputs.

## Verification

- Run the full suite with `python -m unittest discover -s tests` and `python -m orchestration test --jobs 1` and `--jobs 4`, in WSL and on the Windows `.venv`. The Windows run is known to be limited by SQLite 3.50.4 (D6).
- Run `python tools/shoot.py` for the three pages at five widths in a light and a dark theme.
- Spec gate tests listed under I0.
- Before finishing: verify that only authorised files changed, and display the summary and the commit-and-push question as the last element.

## Gaps and reservations

- **Available roles:** all consulted roles were available. No role is missing.
- **Reservations (not blocking in `dev`):**
  - RS-W1: the Windows `.venv` loads SQLite 3.50.4. Owner is the operator, who installs a CPython build that ships SQLite 3.54 or later.
  - The advisory fix status of `CVE-2026-19445` and `CVE-2026-19553` in 3.14.8 is not verified by the consultation. The ITSO fetches it at re-issue, and the run signs no acceptance.
  - The `tzdata` diagnosis of the five failures is not measured on Windows, since the consultation ran only in WSL. I1 measures it first.
  - Spawn forms for `codex usage` and `vibe usage` are `unverified` (D2). A provider with no free form keeps R-OG-36.5.
- **Operator questions (non-blocking):** D2 (authorise a metered `/usage` call per provider), D5 (different default idle limit) and D6 (which Windows CPython).
