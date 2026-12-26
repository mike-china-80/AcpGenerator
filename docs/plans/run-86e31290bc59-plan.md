# Plan of run 86e31290bc59

Written by the orchestration console from the `plan-review` step (passed), phase dev.

## Request

Release v2.9.6: finish what v2.9.4 and v2.9.5 left open. Work in phase dev. This request may loop across several usage-limit stops: resume after each one and carry on until every item below is done or proven impossible. Nothing blocks in dev: record open decisions in docs/tasks/run-<RUN_ID>-decisions.md and go on.

Rules for the whole run
- Spec first: the spec_specialist writes the new clauses (R-OG-74 and following) in spec/orchestrator_gui.md AND spec/orchestrator_gui.fr.md, then the pin procedure of AGENTS.md (own commit, re-pin orchestration/pins.py, version row v2.9.6 first in both tables).
- This time RUN THE TESTS: the full suite, on Windows and from WSL. Report the real result of each run. Never claim a test passed that was not run.
- Anything visual or scripted (3D view, drop-downs, header, Ollama page) is verified in a real browser with tools/shoot.py and by reading the screenshots, not only by unit tests: the 3D toggle and the model fields both passed their unit tests and were broken in Chrome.
- Do not delete any branch. Keep CHANGELOG.md, docs/tasks/<id>.md and docs/releases/v2.9.6.md up to date.

1. Tests and independent review
- Find the cause of the 4 tests that fail on main without any change of this release and fix them (not the tests' expectations unless they are wrong): test_idle_watchdog (TurnTests x3, PlantTests x1) and test_web_v292 (test_a_number_the_text_carries_is_written_once: an sqlite file still open when the temp folder is removed on Windows). If a failure is only Windows-specific, say so and fix the cause or make the test portable.
- A tester and an ITSO, in separate sessions, review the delivered v2.9.4 and v2.9.5 and this release at the same synchronized commit: tester on the acceptance checks of R-OG-67 to R-OG-73, ITSO on the new surfaces (the ollama agent and its VIBE_HOME configuration, the model actions that now run on a thread, tools/ollama_container.sh, the loopback-only port). Re-issue the specification and ITSO verdicts at the new blobs of the pair. Record findings; fix the blocking ones.

2. Ctrl+C starts dozens of retries (defect to confirm, then fix)
- Seen once: attempts 380 to 428 of a run were 49 "implement" attempts ending "worker was interrupted" within about 25 seconds, with --max-retries 50 --acknowledge-uncertain. Reproduce it with a stub child (SIGINT / KeyboardInterrupt during a step) and find the cause.
- Fix: an interrupt requested by the operator stops the run at that step and is never retried automatically, whatever --max-retries or --acknowledge-uncertain say. A genuine crash keeps its retries. Add a spec clause and a test for both.

3. "Measure" says "agent runs" for a model that cannot hold a plan step
- Today Measure only checks that the model answers a request with a native tool call. qwen3.5:9b passes it, yet its plan steps fail 8 times in a row with "Vibe did not return a structured result": it calls tools, then ends the turn with an empty message.
- Extend Measure to a short second probe: after a tool result the model must end its turn with a final message carrying the OUTCOME line of the console (see backends.parse_outcome). Verdicts: tool calls and final line ("can hold a step"), tool calls only ("tools only: its steps are likely to fail"), neither ("Discussions only"). Show the verdict as such on the Ollama page and in the pickers, and keep the "cannot be selected for a run" rule coherent with R-OG-13.4 (amend it through the spec). Test with stubs for the three outcomes.

4. Bring what is missing from the old branches into main
- task/v2.7.1 (1 commit: notes), task/orchestrator-gui-v2.7.0 (1 commit: about 90 lines on the claude agent, its interface, models and requested versus served model) and task/v2.9.4-spec (13 commits: spec and notes history of v2.9.4). For each: git diff main...<branch>, decide what is still true and not already in main, port only that (docs/design, docs/, notes.md), and list what was left out and why in the task note. Do not merge the branches, do not delete them.

5. The 3D view of the map is not a real 3D graphic
- Today map_3d (orchestration/web/server.py) emits an SVG whose nodes and arcs are projected by a script: flat circles, no depth cue, no lighting. Make the 3D view of /map a convincing 3D graphic: perspective, depth-based size/opacity/fog, nodes drawn as shaded spheres, arcs with a visible third dimension, labels that stay readable, drag to turn, wheel to zoom, the existing controls and the playback of R-OG-69 kept, prefers-reduced-motion respected, usable on a phone, keyboard reachable. It must work offline and without a network request: no CDN, no remote asset. Vendoring a small library is allowed only if its licence is recorded and it is served from the console itself; plain canvas or SVG is preferred. Keep the 2D map and the list authoritative (R-OG-63.4). Check it in a real browser at 390, 1024 and 1440 px.

6. Explain much better why a step or a link was left out
- R-OG-70 gives one generic sentence for a declared link that was not used. The operator needs the real reason for each omission, on the 2D map, the 3D view and the run analysis section, from one function so they never differ (R-OG-70.4).
- Derive the reason from what the console already records, and say which: the step was never reached (the run stopped, failed or is still running at an earlier step); the run is in phase dev, which consults only the specialists the request touches and records the others as "no impact" in docs/tasks/run-<RUN_ID>-decisions.md or the plan (read those lines and quote the recorded reason); the role's step passed with no delegation reported; the agent of the run does not report delegations; the delegation was made but failed (name the outcome); the run predates the record. When nothing can be said, say exactly that.
- Show for every omitted step: the sentence, the evidence (step, attempt, file and line it comes from) and a link to it. Add the clauses, the tests with seeded runs of each case, and a screenshot of each on the run page.

7. The Test button, the model lists and the usage of each provider (Mistral first)
- Seen with Vibe 3.2.9: on the Providers page "Test" answers 0, and Launch offers only mistral-large-latest while the Vibe console lists 7 models. Cause: the console looks for the models of vibe in ~/.vibe/config.json (backends/bridge AGENT_MODEL_FILES) and in a listing command; neither exists any more. Vibe now keeps its catalogue in ~/.vibe/model_catalog_cache.json (id, label, aliases, capabilities, max_context_length, recommended). Read it (read-only, size-bounded, names checked against the same syntax as typed choices, R-OG-67.5) for the catalogue of the vibe agent, for the count of "Test", and for every model in "Details of the report".
- The default model of Mistral (mistral-large-latest) is no longer in that catalogue: take the entry marked recommended (today mistral-large-4-0) and fall back to the table of R-OG-67.1 only when no catalogue exists. A model in the catalogue is chosen by id; its aliases are not offered twice.
- Do the same for every provider: "Test" reads the models through the client's own source (list command, configuration or cache), stores them as that agent's catalogue exactly like "Refresh models", so Launch, the per-step pickers and Consult list them after one Test, and the count shown equals the length of the list. A provider whose source cannot be read says which source and why.
- Usage: Vibe now shows its plan and usage (plan name, "0% used", reset date, "Pay-as-you-go off", agent statistics). Show the plan name and the pay-as-you-go state on the card when vibe-app-server reports them, and make "Authentication api_key" and a subscription plan both visible when both are true, so the card never contradicts the client.
- Seeded fixtures for Vibe 3.2.2 and 3.2.9 outputs; offline tests; screenshot of the card and of Launch after a Test.

8. Update the clients when testing
- "Test" also updates the provider's client, because the clients change their output between versions (vibe went from 3.2.2 to 3.2.9 by itself and its CLI changed). Per provider, a fixed table of the client's own update command (claude update, the codex and agy equivalents, vibe's own update; find each in the installed client and record it in the spec; never a shell string, no network address written by the console, minimal environment, bounded time).
- The confirmation names the exact command for each client before anything runs. After the run show the version before and after, or the client's own message when it fails or has nothing to update. Then re-read the models and the usage with the new version.
- Never update silently, never from a page load, never while a run is running. A client with no update command says so. ITSO review of this surface (it runs installers on the operator's machine). Offline tests with stub clients: update done, nothing to update, failure, run in progress.

9. A model the catalogue does not know must never fail a run
- Seen: run b40d6a500f54 failed at its first step, 10 attempts in 1 second, with "The step's model claude-sonnet-5-5 cannot be selected by the claude agent on this machine": the stored catalogue of claude was 16 days old and did not list it.
- Before a run is created and before each step starts, when the step's model is not in the agent's stored catalogue, the console refreshes that catalogue itself (the same measurement as "Refresh models", bounded in time) and judges the model against the fresh list. Only a model still absent after the refresh fails, with a reason that names the catalogue, its date and its source.
- A refusal of the model is not retried: it ends the step at once, whatever --max-retries says (same rule as item 2). The Launch page also refreshes a catalogue older than a day when it is shown, and says so.
- Spec clause, test with a stub catalogue (stale then fresh; absent after refresh; refresh impossible), and a note in the task file.

Done means: all nine items delivered or explained, the full suite green on Windows and WSL (or each remaining failure named with its cause), screenshots of items 3, 5, 6 and 7 read and described in the task note, the version v2.9.6 integrated into main with --no-ff, and the release note written.

## Plan

# Plan: release v2.9.6 (run 86e31290bc59, phase dev), revised at plan-review

## Context
v2.9.6 finishes what v2.9.4 and v2.9.5 left open:
- failing tests and a missing independent review;
- Ctrl+C burning the retry budget;
- an Ollama "Measure" that is too weak;
- content never ported from old branches;
- a flat "3D" map and a generic omission reason;
- stale or unread provider catalogues, and clients that change under the console;
- runs failing on a model the stored catalogue does not know.

The outcome is all nine items delivered or explained, the full suite run on Windows and WSL, and v2.9.6 on `main` with `--no-ff`. This run delivers every increment and defers none.

## Reconnaissance

### Spec (`spec/orchestrator_gui.md`, mirror `.fr.md`; the last section is 73)
- "### 8" R-OG-8.1 and 8.4. "### 12" R-OG-12.6 (Test), 13.3 and 13.4 (Ollama actions, Measure).
- R-OG-20.3 to 20.5 (model choice and refusal); R-OG-31.2 and 31.6; R-OG-46 (retries, idle limit); R-OG-50 (usage limit).
- "### 63" R-OG-63.4; "### 67" R-OG-67.1, 67.3, 67.5; "### 69" R-OG-69.1 to 69.8; "### 70" R-OG-70.1 to 70.4; "### 73" R-OG-73.1 to 73.8.
- Pins are in `orchestration/pins.py` (`PINNED_COMMIT` fd7a823). The version row goes first in both "## Version and changelog" tables.

### Code (all under `orchestration/`)
- **Steps and retries**
  - `__main__.py`: `execute_step` (568; `KeyboardInterrupt` becomes "uncertain" at 705-706), retry loop in `run_steps` (about 936-1058), `run_declared_tasks` (542), `_task_turn` (521), top-level exit 130 (about 1403).
  - `state.py`: `_resume` 1481 (refuses a failed or uncertain step, and a run that is not paused), `_retry` about 1730.
  - `parallel.py` 248-269 submits a whole wave and does not cancel queued futures. Check `testrun.py`'s shard pool too.
  - `consult.py` 355-378 does not catch `KeyboardInterrupt`.
  - Stops already not retried: web Stop (`paused` becomes `stopped`), Codex `turn/interrupt`, Vibe `session/cancel` (`backends.py` 852-879, 1047).
  - The idle watchdog returns `failed` with no signal (`backends.py` 370-380).
  - `control.py` 80-112: `agents kill` acts from another process.
- **Models**
  - `backends.py`: `model_selection_refusal` 60, `catalogue_models` 126, `select_model` 139, `parse_outcome` 512. agy and Ollama refuse inside the backend (1178, 1286-1292).
  - `__main__.py` 607-627: **declared tasks return before the model check, and `_task_turn` passes no model at all.**
  - `bridge.py`: `catalogue_refusal` 924 (called only from `launch` 982), `AGENT_MODEL_COMMANDS` and `AGENT_MODEL_FILES` 345-361, `PROVIDER_DEFAULT_MODEL` 263, `listing_reading` 2311, `_agy_listing_reading` 2450, `_claude_listing_reading` 2487, `agent_catalogue` 2537, `provider_action` 2699.
  - `consult.py` 147-149 has its own check. CLI `start` has none.
- **Providers**
  - There are seven cards (`bridge.py` 215): anthropic/claude, google/agy, openai/codex, mistral/vibe, openrouter, qwen, kimi. The last three have no agent.
  - `ollama` has no card, only `/ollama`, and its catalogue is the live list.
  - `provider_action` runs `<exe> models` for all seven (254-256, 2718). codex and vibe read that word as a prompt (226-228).
- **Usage:** `bridge.py` `parse_vibe` 1529 (reads only `usagePercentage` and `resetAt`), `usage_reading` 1969.
- **Ollama**
  - `bridge.py`: `_record_model` 2805, `model_action` 2852-2916 (native `/api/chat`), verdict literals 411-412.
  - `views_json.py`: 139, `ollama()` 1700-1777, `selectable_for_run` 1780 (used by tests only).
  - The agent runs `vibe-acp` against `/v1` (`backends.py` 1129-1187).
- **Map**
  - `web/server.py`: `analysis_block` 1053, `overlay_flow` 2692, `DIFFERENCE_SENTENCES` and `explain_difference` 2738-2792, `map_svg` 2872, `map_3d` 2984, `map_3d_controls` 3055, `render_map_page` 3110; CSP at 47-62.
  - `assets/app.js` about 2363-2560; `assets/app.css` 1928-1937 (the 40rem rule hides 3D). `app.css` has no `dialog` rule.
- **Delegations and evidence**
  - `delegations.py` table: run_id, phase, delegator, target, started, outcome, source. Only claude reports. Declared tasks attach no tracker.
  - `/runs/{id}/steps/{step}` shows only the latest attempt (`server.py` 1115). No route serves the plan or decisions files.
  - `views.resolve_transcript_attempt` (`views.py` 411) takes an attempt number.
  - The agent column dates from 12-13 and delegations from 12-16. The store records no upgrade time.

### Facts
- **Hosts.** The operator's console runs in WSL. Clients in `/home/mike/.local/bin`: claude 2.1.341, vibe 3.2.9 (uv tool), codex 0.177.4, agy 1.6.4. opencode, qwen and kimi are not installed. Windows has only claude.
- **Interpreters.** Windows `.venv\Scripts\python.exe` (3.14.7); WSL `~/.venvs/acpgen/bin/python` (3.14.10, unittest); floor `python3` 3.11.16. Browsers: Chrome 158, WSL `chromium`.
- **Watchdog.** On Windows the venv launcher starts the real interpreter as a child, which `Watched._child_running` (`backends.py` 348) counts as a command. This is a production defect. It explains three failures (`TurnTests` x2, `PlantTests` x1).
- **sqlite.** `tests/test_web_v292.py:213` never closes a `reader.ReadOnlyStore`. With the three above this makes the four failures of `docs/releases/v2.9.5.md:30-31`. The request's "TurnTests x3" would make five, so the baseline run decides.
- **Ctrl+C.** Attempts 380-428 of run f62ad1aaa483 each ended "uncertain" in one process. Only `except KeyboardInterrupt` writes that text, so each took its own interrupt. The likely cause, not reproduced, is repeated or held Ctrl+C with each press retried at once.
- **Vibe cache.** `~/.vibe/model_catalog_cache.json` is `{credential-hash: {stored_at_timestamp, payload: {models: [{id, label, aliases, capabilities, max_context_length, recommended}]}}}`; `mistral-large-4-0` is recommended.
- **Vibe account.** `account.plan {kind,name,title}` and `account.budget {usagePercentage, resetAt, paygEnabled, windows}`, read from source; a fixture should confirm them.
- **Other catalogues.** codex: `~/.codex/models_cache.json` (`models[].slug`, `visibility`); its `AGENT_MODEL_FILES` entry names a missing file. agy: `agy acp` or `agy models`. claude: the existing listing.
- **Updaters.** `claude update`, `codex update` and `agy update` exist. `vibe update` prompts and has no yes flag; accepting runs `uv tool upgrade mistral-vibe`. agy can update itself on launch (`AGY_CLI_DISABLE_AUTO_UPDATE`).
- **Guards**
  - `v2.9.5` is hard-coded at `tests/test_release_docs.py:142`, `test_orchestration_phase_migration.py:298` and `test_orchestration_delivery.py:34`.
  - EN and FR need the same `R-OG` id set.
  - A new `orchestration/*.py` module changes declared counts, so add none.
  - `test_web_map3d_player.py:120` asserts the 640 px rule, `test_delegation_reason.py` the sentences, and `test_design_asbuilt` anchors `server.py` lines.
  - Tests are flat `tests/test_*.py`, standard library only.

## Lessons from earlier reviews

| Class of error | Rule | Check from the first increment |
|---|---|---|
| A function is unit-tested but no surface calls it (`explain_difference`; today `selectable_for_run`) | Each clause is proved on the served page or CLI | Every feature test asserts on rendered HTML, a route reply or CLI output |
| Work is judged with tests and browser never run | An unrun check is "not run" | Each result states host, interpreter, command and SHA |
| Findings are lost to plan mode, a usage limit or a missing OUTCOME | Increments can be resumed and are recorded | Commit and push each increment; the task note lists what is done; findings go in the decisions file; the last line is OUTCOME |
| A check cannot fail | Red first | Each new test is run on the pre-change code and the failure recorded |
| Figures, line numbers or blobs do not reproduce | No hand-copied figure | Figures carry their command and SHA; cite headings; one place per figure |
| Notes claim what the code does not do | The documentalist checks each claim | A claim-to-test list before L10 |
| Flaky gate: unjoined threads, open stores, leftover files | Join and close everything | Full suite twice per host at the final SHA |
| Unbounded child process or request | Total deadline, kill the whole tree | A hanging stub with a grandchild leaves no process |
| A refusal writes something, or leaks a path or traceback | A refusal changes nothing | File snapshot before and after; sentinel secrets absent |
| An assertion is weakened to pass | Expectations change only when wrong | Each change is justified in the task note |
| The pin moves together with the write | The pin has its own commit | `test_spec_blob_pin` passes after it |

## Spec clauses (L0; spec_specialist; EN and FR; each with a *Check:* and its labels and sentences)

| New | Content | Amends | ITSO-296 |
|---|---|---|---|
| R-OG-74 | Ctrl+C or Ctrl+Break stops the run at that step and is never retried; web Stop and `turn/interrupt` likewise; a watchdog end and a crash stay retryable; the watchdog baseline rule | 46 | |
| R-OG-75 | Two-probe Measure, three verdicts plus "not measured", eligibility; Ollama agent environment has no provider key, loopback only | 13.4, 35.2, section 73 intro, 73.2 | 09 |
| R-OG-76 | 3D rendering, input, accessibility, offline, usable below 640 px | 63.4, 69.7 | 10 |
| R-OG-77 | Omission cases, precedence, evidence, link, routes | 70.1, 70.3 (no new column; may read run records and files) | 11 |
| R-OG-78 | Test reads and stores catalogues; bounded readers; vibe cache; recommended default; plan and pay-as-you-go | 12.6, 67.1, 67.3 | 05, 06 (readers) |
| R-OG-79 | Client update: closed command table, confirmation, limits, no silent self-update | 8.1 | 01-06 |
| R-OG-80 | Unknown model: refresh then judge; a refusal is not retried; Launch refreshes a catalogue older than 24 h by a script POST, never on GET, exempt from confirmation; Consult checks at creation only | 20.5, 67.3, 8.1 | 07, 08 |

**Security rules to pin**
- **01-02:** update commands come from a server-side table, with no request data and no shell. An update is refused while a run, consultation or other update is active, and Launch is refused during an update.
- **03-04:** the updater environment is allowlisted: `PATH` with absolute entries, `HOME`, `LANG`, `SYSTEMROOT`, proxy and CA variables; no `PYTHONPATH`, keys or tokens.
  - It runs in the home directory, off the request thread, in its own process group, with stdin closed.
  - After 600 s it is terminated, then the group is killed. A timeout says "may be incomplete" and is not retried.
  - Every non-update spawn sets `AGY_CLI_DISABLE_AUTO_UPDATE=1` and `DISABLE_AUTOUPDATER=1`.
- **05-06:** no raw updater output is stored or shown, only a masked, bounded line plus an audit row (existing table). Readers open fixed files only, size-bounded, and names match `CHOICE_PATTERN`. Credential files are never read and no identity field is shown.
- **07-08:** no GET starts a client. Automatic refresh uses listing commands only, one at a time per agent, within a time limit. A failure keeps the old list and widens nothing.
- **09:** the `OllamaAcp` environment carries no provider key, and the endpoint is loopback only.
- **10-11:** the CSP is unchanged and no library is added. Only this run's decisions and plan files are read, contained, size-capped, masked and escaped.

## Increments
One developer writes at a time on `task/v2.9.6-86e31290bc59`, commits and pushes each increment, and updates the task note, CHANGELOG and release note with it. Order is as listed.

| Inc. | Item | Depends on | Preview: how to try, expected |
|---|---|---|---|
| L0 spec and pins | all | none | pin, parity and release tests pass |
| L1 failing tests | 1 | L0 | the failing tests pass on both hosts |
| L1b `shoot.py` | run rules | L0 | screenshot of `/map#3d` with width reported |
| L2 Ctrl+C | 2 | L0 | stub run, Ctrl+C: one attempt, exit 130 |
| L4a readers | 7, 9 | L0 | fixtures read for each provider |
| L3 unknown model | 9 | L2, L4a | stale stub catalogue: run passes |
| L4 Test and usage | 7 | L4a, L1b | Test on `/providers`: count equals the Launch list |
| L5 client update | 8 | L4 | stub client: versions before and after |
| L6 Measure | 3 | L2, L3, L1b | `/ollama` shows the three verdicts |
| L7 omissions | 6 | L1b | seeded run page: each reason with its evidence |
| L8 3D | 5 | L1b | `/map?run={run}#3d` |
| L9 old branches | 4 | L0 | ported and left-out table |
| L10 review and release | 1 | all | verdicts on one SHA |

Owner is the developer, except L0 (spec_specialist), L9 and release documents (documentalist), and L10 reviews (tester, ITSO).

**L0. Spec and pins.**
- Read `run-86e31290bc59-decisions.md` first (operator answers are binding), then append the entries listed at the end of this plan.
- Write the clauses and the `v2.9.6` rows, commit, then re-pin in a separate commit. Record HEAD, sha256 and line counts of both files before and after. Any later `spec/` write repeats this.
- Move the three `v2.9.5` literals and re-run the spec gate. `__version__` stays 1.17.0.
- *Check:* pin, EN/FR parity and release tests pass.

**L1. Failing tests (item 1).**
- Record the baseline on both hosts first. The task note names each failure, its cause and whether it is Windows-only. Fix any further failure the baseline shows.
- Fix the watchdog in production:
  - take the baseline of descendants after the handshake and before the prompt (Codex, Vibe), or at `system/init` (claude);
  - if no record arrives in the turn, children never count;
  - record lazy MCP helpers as a reservation.
- sqlite: `addCleanup(store.close)`.
- *Check:* a silent stub is ended; a command started later still counts; one already running at the first record is covered; the failing tests pass on both hosts.

**L1b. Screenshot tool.** In `tools/shoot.py`, add `--extra-js` (through the existing proxy), `--dump-dom` and reduced motion, and fix `?theme=` being added after `#`. Report `window.innerWidth`; if headless Chrome clamps 390, use standard-library CDP emulation. *Check:* a test of the URL and options, and one screenshot read.

**L2. Ctrl+C (item 2).**
- Add one terminal outcome (operator interrupt, model refused): a `str` subclass with a reason, returned by `execute_step`. `run_steps` handles it after `store.finish`, with no retry, usage wait, increment chaining or escalation.
- Add a SIGINT/SIGBREAK latch in `run_steps` (the handler sets an Event, then raises). The latch decides, so a child dying first with `OSError` is still an interrupt. Wait about 0.5 s on it before any auto-retry.
- Check the latch between attempts, in `ask_operator`, in the usage wait, in delivery (between git operations) and at the start of `parallel.py`'s `tracked`. Use `shutdown(cancel_futures=True)` and check `testrun.py`'s pool the same way.
- Further signals within 2 s are ignored and `store.finish` is shielded. A later signal forces exit and still tries to record.
- CLI lines:
  - At once: `Interrupt received: stopping at step <step> (attempt <n>) and recording it. Press Ctrl+C again after 2 seconds to force exit.`
  - Once recorded: `<step>: interrupted by the operator (attempt <n>). Not retried. Check for partial work, then run: python -m orchestration retry <RUN_ID> <step> --acknowledge-uncertain`, then exit 130. `resume` is not offered.
  - On forced exit: `Forced exit: attempt <n> may not be recorded. Check: python -m orchestration status <RUN_ID>`.
  - Between steps: `Interrupted before step <step>. To continue: python -m orchestration start <RUN_ID>` (verify that `start` continues a pending step). In a usage wait, print the `retry` command without the flag.
- Run page: the attempt is `uncertain`, with "Interrupted by the operator at step <step>; not retried. Check for partial work before retrying."
- An interrupted consultation is marked `failed`. Ctrl+C on the web console's terminal interrupts the runs it launched; record this as intended. `agents kill` is out of scope (reservation).
- Reproduce first with a stub and `--max-retries 50 --acknowledge-uncertain`: a raise, a handler then `OSError`, declared tasks, repeated signals, and one real SIGINT in WSL. If the burst does not reproduce, the note says the cause is not established and lists what was ruled out.
- *Check:* one interrupt gives exactly one attempt (fails today), also through web Stop and `agents interrupt`. A crash and a watchdog end still retry to the limit and do not set the latch.

**L4a. Catalogue readers (items 7 and 9).**
- Sources:
  - vibe: its cache (newest entry, chosen by id, aliases not offered);
  - codex: `models_cache.json` (`visibility: list`);
  - agy and claude: their listings;
  - opencode: `opencode models`;
  - qwen and kimi: only a file that names models.
- Each reader is bounded and name-checked, and returns list, source and date, or a named failure. No unverified `models` command is ever spawned.
- *Check:* one fixture per reader, plus missing, oversized, malformed and bad-name sources.

**L3. Unknown model (item 9).**
- One `model_refusal(root, kind, model)` serves Launch, CLI create, step start and Consult creation.
- Declared tasks: check before the branch and pass the model into `_task_turn`, conflict turn included.
- It judges the stored catalogue plus the provider default. If the model is absent, it refreshes once within a time limit and judges again. Ollama uses the live list.
- Absent after a successful refresh: one terminal failure naming the catalogue, date and source.
- **Refresh impossible:** absence is not established, so stale data does not refuse. The step starts with a warning naming the catalogue, date, source and error.
- A refusal by the client is terminal. Each backend raises `ModelRefused` (a `WorkflowError`), with a fixture of its wording; a wording that cannot be verified is a reservation.
- Launch marks stale lists with `data-stale`. `app.js` POSTs once per kind, keeps the chosen model and says what happened.
- *Check:* stale then fresh passes; absent after refresh fails once; refresh impossible starts with the warning and a client refusal is not retried; a declared task receives the model; `GET /launch` starts nothing; the stale notice is seen in a browser.

**L4. Test and usage (item 7).**
- "Test" calls `agent_catalogue(refresh=True)` for claude, vibe, codex and agy, and stores the result like "Refresh models".
- openrouter stores the `opencode` list and says no agent of this console uses it.
- qwen and kimi show "Not installed", or "no agent; no verified model source; nothing stored". `ollama` has no card.
- The count equals the list length, and "Details of the report" lists every model. A failed read names source and reason, keeps the old list with its date, and is not reported as success.
- vibe default: the first `recommended` model, else the table entry if listed, else the first. The table alone applies only without a catalogue.
- Card: "Plan: <title>." and "Pay-as-you-go: on|off." beside "Authentication: api_key."; "not reported" when absent.
- *Check:* synthetic vibe 3.2.2 and 3.2.9 fixtures; after one Test, Launch, the per-step pickers and Consult list the same models; screenshots of the card and of Launch.

**L5. Client update on Test (item 8).**
- Command table:
  - `claude update`, `codex update`, `agy update`;
  - vibe: `uv tool upgrade mistral-vibe` for a POSIX uv install only (the command its own prompt runs), else "run `vibe update` in a terminal";
  - opencode, qwen, kimi: the client's own command if it is installed and has one, else the card says so.
- The spec records why.
- Never silent, never from a page load or "Read usage", never while a run is running.
- Run it on a daemon thread using the model-action `activity` pattern, fixing its check-then-set race.
- Show the version before and after, or the client's masked message, then re-read models and usage.
- *Check (stub clients only, no real updater):* done, nothing to update, failure, timeout with a grandchild, run in progress, no command, environment; the dialog and result are seen in a browser.

**L6. Measure (item 3).**
- Probe 1 is today's native call. No tool call means "Discussions only".
- Probe 2 runs only if probe 1 passes. It is one real `OllamaAcp` turn in a scratch folder with a seeded file, read-only, with a hard time limit.
  - The prompt: read the file, then end with `OUTCOME: {"ok": true, "summary": "<token>"}`.
  - A tool call and a final message that `parse_outcome` accepts with the token give "can hold a step".
  - Anything else (empty, unparsable, timeout, no tool call) gives "tools only: its steps are likely to fail".
  - No `vibe-acp`, or a probe that could not run, gives "not measured".
- Store `structured_outcome` in `models.json`; old records read "not measured".
- Only "Discussions only" is barred from runs (creation, CLI and step start, through `model_refusal`, terminal). Consult accepts all.
- *Check:* a stub ACP server for the three outcomes; refusal on the route and the CLI; a sentinel key is absent from the child and a non-loopback endpoint is refused; screenshots. Measure `qwen3.5:9b` for real if Ollama is reachable, else "not run".
- Reservation: a short probe does not reproduce a long step prompt.

**L7. Omission reasons (item 6).**
- One function returns sentence, evidence (step, attempt, file, line) and link. It feeds the 2D list and detail, the 3D detail, and an "Omitted links and steps" table in the run analysis, omitted steps included.
- Precedence:
  1. The step was never reached.
  2. The delegation failed or was never answered.
  3. Phase dev with a recorded "no impact" line.
  4. The run predates the record.
  5. The agent does not report delegations.
  6. The step passed with no delegation.
  7. "No recorded reason".
- Report "predates" only when the run has no delegation rows, the step has no transcript and the attempt started before the store's first `source='recorded'` row. Word it "nothing was recorded for this attempt".
- Phases that are not steps (framing, clarification, approval, delivery) get their own wording. Attach the delegation tracker in `_task_turn` for declared tasks.
- A link whose records all failed is classed "used" by `overlay_flow` today; it must show the failure.
- "No impact": quote only a line holding the exact role id and "no impact", from the run's decisions or plan file in the run's project. A missing file reads "evidence no longer present", with no link.
- Routes: `?attempt=N` on the step page, and `GET /runs/{id}/evidence/{plan|decisions}` with `id="L<n>"` lines.
- *Check:* one seeded case per reason, identical on the three surfaces; a hostile quote, a symlink and path traversal are inert; a screenshot of each case on the run page.

**L8. 3D view (item 5).**
- Keep SVG in `map_3d` and `app.js`, with no library and no inline style.
- Projection: `viewBox` from the CSS size; x = phase, y = role, z = model; yaw and pitch; `p = D/(D+z2)` with `D = 3R`; fit at Home and Reset.
- Spheres: one `radialGradient` (highlight at .35/.3, colours from theme variables), radius `clamp(6, 9p, 16)`, 12 px hit circle; floor grid, drop lines and floor shadows.
- Depth: node opacity `1 - 0.25t`; arc width `2.4(1.35 - 0.6t)`, times 1.6 when used. **Fog: far nodes and arcs blend toward the paper colour.**
- Arcs: 3D quadratic Bézier, 24 samples in 6 chunks, sorted far to near with focus restored; the 2D end glyphs stay.
- Labels: 12-13 px with a paper halo, never faded, overlaps hidden, the focused one shown.
- Input: drag (6 px tap threshold); wheel zooms only when focused or with Ctrl; arrows, `+`, `-`, `0`, Esc; 44 px buttons; `touch-action: pan-y` and pinch.
- No tween under reduced motion. Playback and filters are kept.
- Remove the 40rem hide rule and the fill and stroke-width overrides. 2D stays the default and, with the list, authoritative.
- *Check:* at 390, 1024 and 1440: perspective, depth size, opacity and fog, shaded spheres, arcs curved after turning, readable labels, keyboard, playback, reduced motion, no off-console request, no sideways scroll. Test real drag, wheel and touch through CDP, else mark them "not tested".

**UI contract for L4-L7** (reuse tokens and components; wording follows the spec)
- State is a word plus `.chip`: "can hold a step" uses `passed`, "tools only" `waiting`, "Discussions only" and "not measured" `idle`.
- Pickers: the label is `name — <verdict>` and the value stays the bare id. Barred options are `disabled` in run pickers only. The "tools only" warning shows under the select. Replace the OpenCode "Selection rule" text.
- Omissions: an `h3` and a table Item, Phase, Why, Evidence in `.card-analysis`, with descriptive link names and "Nothing was left out." when empty. Detail uses `.inspect`. Drop the opacity on unused list rows and mark them "unused".
- Card rows are plain `<p>`; the report list sits in `details.usage-notes` with "(recommended)" in text; the stale notice sits in `p.catalogue` with `role="status"`.
- The update dialog reuses `#confirm` with a detail list (client, path, command). Order: Cancel (focused), "Test only", "Update and test". Add the missing `dialog` CSS from tokens. The result is a `role="status"` line.
- Below 40rem, the Ollama and omissions tables stack with column labels.

**L9. Old branches (item 4).**
- Port `docs/claude-agent.md`, corrected, and index it: drop the two resolved limits; several `result` events; served model from `modelUsage`; separate catalogue environment; delegation tracking; provider default; item 9 wording.
- Port `docs/design/v2.9.4-request.txt`.
- Leave out the `task/v2.7.1` notes (superseded), and the v2.9.4 spec pair, pins, `spec-v2.9.4.md` and runbook.
- No merge and no deletion.
- *Check:* a ported or left-out row with its reason for every file of each `git diff main...<branch>`; the three branches still exist.

**L10. Review and release.**
- Commit the docs and merge `origin/main`. Tester and ITSO then review one SHA in separate sessions.
- Tester: one row per check of R-OG-67 to 80 (pass, fail or not tested), with the browser for 69.5 and 69.6, real concurrency for 71.2 and a late stub for 73.5.
- ITSO: the ollama agent and `VIBE_HOME`, threaded model actions, `tools/ollama_container.sh`, the loopback port, the update runner and file quoting.
- The spec_specialist and ITSO re-issue their verdicts at the final blobs.
- Fix blocking findings, have both re-approve the new SHA, and record the rest.
- Run the full suite on Windows and WSL at the final SHA; put results, or failing ids with causes, in the task note.
- Implement ends on the task branch. The console merges with `--no-ff`, pushes and creates `v2.9.6`; delivery verifies the merge commit on `main`.

## Documentation
- `docs/tasks/v2.9.6.md`: pins, real test results, the item 9 note, screenshot descriptions for items 3, 5, 6 and 7, the branch table, and calls per model with cost (or "not measurable").
- `docs/releases/v2.9.6.md`: states that v2.9.5 shipped without independent review.
- `CHANGELOG.md` entries under Unreleased, including the missing one for `fd7a823`. Update `README.md` and `docs/orchestration.md`.
- One `S1-66` item in `old_spec/acpgen_and_monitor.spec` covering v2.9.4 to v2.9.6 (flow, twelve roles, console). Then run `test_spec_blob_pin`, `test_spec_truthup`, `test_spec_authority` and `test_orchestration_component_version`.

## Verification
- **Windows:** `.venv\Scripts\python.exe -m unittest discover -s tests -v`
- **WSL:** `wsl -e bash -lc 'cd /mnt/c/DEV/AcpGenerator && ~/.venvs/acpgen/bin/python -m unittest discover -s tests -v'`, then the same with `python3` (3.11.16).
- **Reporting:** run the hosts one after the other on a clean checkout. Report SHA, interpreter, ran, failed, errors, skipped, and each failing id with its cause. `python -m orchestration test` is for iteration only.
- **Browser:**
  - Run `tools/shoot.py` at 320, 390, 768, 1024, 1440 and 2560 px, light and dark, on `/map?run={run}#3d`, the run page, `/providers`, `/launch`, `/ollama` and Consult.
  - Read every screenshot, header included. Inspect drop-downs opened (`--extra-js` sets `size`) or through `--dump-dom`.
  - Check there is no sideways scroll, focus is visible and there is no CSP error.

## Decisions to append to `docs/tasks/run-86e31290bc59-decisions.md`
The eleven planning answers are already there. Add these, each with its reason and a question for the operator:
1. When a catalogue refresh is impossible, start with a warning and do not refuse on stale data.
2. Measure's second probe is a real `vibe-acp` turn.
3. Omission precedence as in L7.
4. A further Ctrl+C within 2 s is ignored.
5. vibe is updated with `uv tool upgrade`, the command its own prompt runs.

Reservations (owner; reopen condition):
- The newest vibe cache entry may belong to another credential (developer; a wrong list is seen).
- v2.9.4 draft differences: role totals, reasons written by the Project Lead, project removal, Consult link in the header, provider-reported default (spec_specialist; operator request).
- No ITSO verdict, vulnerability feed or dependency audit at planning (ITSO; L10).
- Updates install unverified latest code (ITSO; accepted since the operator starts them).
- The `ollama_container.sh` image is pinned by tag and its volume accepts a host path (developer; L10).
- The UI contract has no rendered specimen or computed contrast (ui_designer; L4-L8 screenshots).
- `agents kill` is retried like a crash (architect; operator request).
- Lazy helper processes still count as running commands (developer; a hung turn is seen).
- The short Measure probe may pass a model that fails a long step (developer; such a failure).

## What plan-review checked and changed
- **Checked:** each request item against an increment and a check; clauses against the recorded decisions; order; role records; and, in the code and release note, the declared-task model bypass and the four-failure count.
- **Changed:** added the L4a body and L1b; covered every provider; reordered the omission precedence; defined the refresh-impossible behaviour; tightened the watchdog baseline; added the Ctrl+C waves, repeated signals and messages; made the second Measure probe real; added evidence routes, the ITSO-296 mapping, the review loop and merge ownership.
- **Not done:** no test, server or screenshot was run. Plan mode was on, so no repository file was edited, nothing was committed and the decisions file was not appended (L0 does it). The only file written is the harness copy of this plan.

## Role contributions

| Role | Contribution |
|---|---|
| team_lead | Planning choices; plan-review findings B1-B7 and non-blocking corrections, folded in |
| analyst | Acceptance gaps, order of reasons, increments (planning, reused) |
| architect | Latch and terminal outcome, SVG; follow-up on interrupt paths, precedence, routes, watchdog, model bypasses |
| spec_specialist | Clause map, guard tests, pin steps (reused) |
| itso | ITSO-296-01 to 11 (reused; verdict due at L10) |
| developer | Causes, commands, sources; follow-up on failures, providers, updaters, Measure |
| tester | Run commands, red-first checks, `shoot.py` gaps (reused) |
| documentalist | Branch port list and documents (reused) |
| ux_analyst | Flows for items 3 and 5-9 (reused); follow-up adds item 2 |
| ui_designer | 3D view (reused); follow-up adds items 3, 6, 7, 8 |
| dba_dwh_specialist | No impact: no schema or pipeline change |
| operator_delegate | No impact: no operator-decision block was raised |

No required role is missing and no subagent was interrupted.
