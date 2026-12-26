# Plan of run 86e31290bc59

Written by the orchestration console from the `plan` step (passed), phase dev.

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

Plan mode was on for this step, so I ran no tests, committed nothing and did not write the decisions file. The implement step writes the decisions listed below before anything else. The only file I wrote is the harness copy of this plan.

# Plan: release v2.9.6 (run 86e31290bc59, phase dev)

## Context
v2.9.6 finishes what v2.9.4 and v2.9.5 left open:
- failing tests and a missing independent review;
- Ctrl+C burning the retry budget;
- an Ollama "Measure" that is too weak;
- content never ported from old branches;
- a flat "3D" map and a generic omission reason;
- stale provider catalogues, and clients that change under the console;
- runs failing on a model the stored catalogue does not know.

The outcome is the nine items delivered or explained, the suite run on Windows and WSL, and v2.9.6 on `main` with `--no-ff`.

## Reconnaissance

### Spec (`spec/orchestrator_gui.md`, mirror `.fr.md`; the last section is 73)
- **Actions, providers, Ollama:** "### 8" R-OG-8.1 and 8.4; "### 12" R-OG-12.6 (Test), R-OG-13.3 and 13.4 (Ollama actions, Measure).
- **Models and retries:** R-OG-20.3 to 20.5 (model choice and refusal); R-OG-31.2 and 31.6; R-OG-46 (retries, idle limit); R-OG-50 (usage limit).
- **Map, models, Ollama agent:** "### 63" R-OG-63.4; "### 67" R-OG-67.1, 67.3, 67.5; "### 69" R-OG-69.1 to 69.8; "### 70" R-OG-70.1 to 70.4; "### 73" R-OG-73.1 to 73.8.
- **Pins:** `orchestration/pins.py` (`PINNED_COMMIT` fd7a823; EN 2252 lines, FR 2294). The version row goes first in both "## Version and changelog" tables.

### Code
- **Steps and retries:**
  - `orchestration/__main__.py`: `execute_step` (about lines 568-706; `KeyboardInterrupt` becomes "uncertain" at 705), retry loop in `run_steps` (about 936-1026), `run_declared_tasks` (542), top-level `KeyboardInterrupt` → 130 (about 1403).
  - Also `state.py` `_retry` (about 1730), and `parallel.py` and `implementation.py` for the waves.
- **Models:**
  - `backends.py`: `model_selection_refusal` (60), `catalogue_models` (126), `select_model` (139), `parse_outcome` (512).
  - Step check: `__main__.py` 613-627.
  - `bridge.py`: `catalogue_refusal` (924), `launch` (972), `agent_catalogue` (2537), `listing_reading` (2311), `_agy_listing_reading` (2450), `_claude_listing_reading` (2487), `AGENT_MODEL_COMMANDS` and `AGENT_MODEL_FILES` (345-361), `PROVIDER_DEFAULT_MODEL` (263), `provider_action` (2699).
  - `consult.py` about 145; `views_json.py`: `default_model` (1445), `model_choices` (1464).
- **Usage and plan:** `bridge.py` `usage_reading` (1969) and `parse_vibe` (1529, which reads only `usagePercentage` and `resetAt`).
- **Ollama:**
  - `bridge.py`: `model_action` (2852-2916), `_record_model` (2805), verdict literals (411-412).
  - `views_json.py`: 139-140, `ollama()` (1700-1777), `selectable_for_run` (1780, called only by tests).
  - The Ollama page is in `web/server.py` (about 2470-2600); `OllamaAcp` is in `backends.py` (about 1186).
- **Map:**
  - `web/server.py`: `analysis_block` (1053, called at 862), `overlay_flow` (2692), `DIFFERENCE_SENTENCES` and `explain_difference` (2738-2792), `map_svg` (2872), `map_3d` (2984), `map_3d_controls` (3055), `render_map_page` (3110), `_map_page` (3868).
  - `assets/app.js` about 2363-2560 (`drawScene`, about 2538, re-appends nodes).
  - `assets/app.css` about 1928-1937 (the 40rem rule hides 3D).
  - The CSP is at `server.py` 47-62 and stays unchanged.
- **Delegations:**
  - `delegations.py`: table `delegations` with run_id, phase, delegator, target, started, outcome (`answered`, `failed` or `never answered`) and source. Only `claude` reports delegations.
  - `steps` and `attempts` are in `state.py` 560-580. Nothing reads the decisions file today.
- **Routes:** table at `server.py` about 80-130. Write actions need `confirm: true` and an Origin header.

### Facts later steps need
- **Hosts.** The operator's console runs in WSL. Clients in `/home/mike/.local/bin`: claude 2.1.341, vibe 3.2.9 (uv tool), codex 0.177.4, agy 1.6.4. Windows has only claude.
- **Test interpreters.**
  - Windows: `.venv\Scripts\python.exe` (3.14.7).
  - WSL: `~/.venvs/acpgen/bin/python` (3.14.10, no pytest, so use unittest). The system `python3` 3.11.16 is the floor check.
  - Browsers: Chrome 158 on Windows, `chromium` in WSL.
- **Watchdog cause.** On Windows the venv launcher starts the real interpreter as a child. `Watched._child_running` (`backends.py` 348) counts it as a running command, so a waiting agent is never ended. This is a production defect too. It explains 3 of the 4 idle-watchdog failures; the fourth (one `TurnTests`) is not identified.
- **sqlite failure.** `tests/test_web_v292.py:213` passes `reader.ReadOnlyStore(...)` inline and never closes it (Windows only).
- **Ctrl+C.** In run f62ad1aaa483, attempts 380 to 428 ran in one process (claude, WSL), each with a new session and ending "uncertain". With attempt 379 they used exactly 50 retries. The store does not say whether there was one signal or many.
- **Vibe catalogue.** `~/.vibe/model_catalog_cache.json` is `{credential-hash: {stored_at_timestamp, payload: {models: [{id, label, aliases, capabilities, max_context_length, recommended}]}}}`. WSL has two entries with 7 models; `mistral-large-4-0` is recommended.
- **Vibe account.** `account.plan {kind,name,title}` and `account.budget {usagePercentage, resetAt, paygEnabled, windows}`. This comes from vibe's source; a fixture should confirm the wire names.
- **Other catalogues.**
  - codex: `~/.codex/models_cache.json` (`models[].slug`, `visibility` is `list` or `hide`). `AGENT_MODEL_FILES` points at a `config.json` that does not exist.
  - agy: an `agy acp` session, or `agy models` (`id<TAB>label`).
  - claude: the existing listing.
- **Update commands.** `claude update`, `codex update`, `agy update`. `vibe update` prompts.
- **Guard tests.**
  - `v2.9.5` is hard-coded at `tests/test_release_docs.py:142`, `test_orchestration_phase_migration.py:298` and `test_orchestration_delivery.py:34`.
  - EN and FR need the same `R-OG` id set, and an id cited in code or tests must exist in EN.
  - A new `orchestration/*.py` module changes declared counts and `old_spec`, so add none.
  - `test_web_map3d_player.py:120` asserts the 640 px rule, `test_delegation_reason.py` asserts the sentences, and `test_design_asbuilt` anchors `server.py` lines.
  - Tests are flat `tests/test_*.py`, unittest, standard library only.

## Lessons from earlier reviews

| Class of error | Rule | Check from the first increment |
|---|---|---|
| A function is unit-tested but no surface calls it (`explain_difference`; today `selectable_for_run`) | Each clause is proved on the served page or CLI | Every feature test asserts on rendered HTML, a route reply or CLI output |
| Work is judged with tests and browser never run | An unrun check is "not run" | Each result states host, interpreter, command and SHA |
| A turn is lost to a usage limit or a missing OUTCOME | Increments can be resumed | Commit and push each increment; the task note lists what is done; the last line is OUTCOME |
| A check cannot fail | Red first | Each new test is run against the pre-change code and the failure recorded |
| Stated counts, line numbers or blobs do not reproduce | No hand-copied figure | Figures only with their command and SHA; cite headings; one place per figure |
| Notes or release claims contradict the code | Documentalist checks each claim | A claim-to-test list before L10 |
| Flaky gate: unjoined threads, open stores, leftover temp files | Join and close everything | Full suite run twice per host at the final SHA |
| Unbounded child process or request | Total deadline, kill the whole tree | A hanging stub with a grandchild leaves no process |
| A refusal writes something, or leaks a path or traceback | A refusal changes nothing | File snapshot before and after; sentinel secrets absent from output |
| An assertion is weakened to pass | Expectations change only when wrong | Each changed expectation is justified in the task note |
| The pin moves together with the write | The pin has its own commit | `test_spec_blob_pin` passes after the pin commit |

## Spec clauses (L0, spec_specialist, EN and FR, each with a *Check:*)

| New | Content | Amends |
|---|---|---|
| R-OG-74 | An operator interrupt stops the run at that step and is never retried, whatever the flags; a crash keeps its retries | R-OG-46.1 |
| R-OG-75 | Two-probe Measure, three verdicts plus "not measured", run eligibility | 13.4, 35.2, section 73 intro, 73.2 |
| R-OG-76 | 3D rendering, input, accessibility, offline, usable below 640 px | 63.4, 69.7 |
| R-OG-77 | Omission cases, precedence, evidence and link | 70.1, 70.3 (still no new field or column; may read run records and files) |
| R-OG-78 | Test reads and stores catalogues; vibe cache; default is the recommended model; plan and pay-as-you-go | 12.6, 67.1, 67.3 |
| R-OG-79 | Client update: closed command table, confirmation, limits | 8.1 |
| R-OG-80 | Unknown model: refresh then judge; a refusal is not retried; Launch refreshes a catalogue older than 24 h by a POST from the page script, never on GET | 20.5, 67.3, 8.1 (stated exemption from confirmation) |

**Security rules to pin (ITSO-296-01 to 11):**
- **01, 02:**
  - The update command comes from a server-side table, with no request data and no shell.
  - An update is refused while a run or consultation is active or another update runs.
  - Launch is refused during an update.
- **03, 04:**
  - The updater gets an allowlisted environment: `PATH` with absolute entries, `HOME`, `LANG`, `SYSTEMROOT`, proxy and CA variables. No `PYTHONPATH`, keys or tokens.
  - Its working directory is the home directory.
  - It runs off the request thread, in its own process group, with stdin closed and a 600 s limit, then terminate and kill the group.
  - A timeout reports "may be incomplete" and is not retried.
- **05, 06:**
  - No raw updater output is stored or shown, only a masked, bounded line, plus an audit row.
  - Client readers open fixed files only, with a size limit, and names must match `CHOICE_PATTERN`.
  - Credential files are never read and no identity field is shown.
- **07, 08:**
  - No GET starts a client.
  - Automatic refresh uses listing commands only, one at a time per agent, with a time limit.
  - A failure keeps the old file and widens nothing.
- **09:** the `OllamaAcp` environment carries no provider key, and the endpoint stays on loopback.
- **10, 11:**
  - The CSP is unchanged and no library is added.
  - Only this run's decisions and plan files can be read, contained in their folder, size-capped, masked and escaped.

## Increments
One developer writes at a time on `task/v2.9.6-86e31290bc59` and pushes each increment. Order: L0, L1, L2, L4a, L3, L4, L5, L6, L7, L8, L9, L10. L4a is the vibe catalogue reader, which L3 needs.

**L0. Spec and pins.**
- Write the clauses and the `v2.9.6` rows, commit, then re-pin in a separate commit.
- Move the three `v2.9.5` literals and re-run the spec gate. `__version__` stays 1.17.0.
- *Check:* pin, EN/FR parity and release tests pass.

**L1. Failing tests (item 1).**
- Record the baseline on both hosts first.
- Watchdog, fixed in production: exclude the descendants already present when the turn's first record arrives. Add a test that a command started later still counts, and cover a stub that emits no record.
- sqlite: add `addCleanup(store.close)` in the test.
- Reproduce the fourth failure and fix its own cause.
- *Check:* the five named tests pass on both hosts.

**L2. Ctrl+C (item 2).**
- Add one "terminal outcome" concept (operator interrupt, model refused): a `str` subclass with a reason, returned by `execute_step`. `run_steps` handles it right after `store.finish`, with no retry, usage wait, increment chaining or escalation.
- `run_steps` installs a SIGINT/SIGBREAK latch (the handler sets an Event, then raises). The latch decides: a child that dies first with `OSError` is still an interrupt. Wait about 0.5 s on the latch before any auto-retry.
- Check the latch between attempts, in `ask_operator`, in the usage wait, at parallel waves and merges, and in delivery (stop between git operations).
- A second Ctrl+C forces exit. Agents get no new process group.
- The console exits 130, records the attempt once, and `resume` or `retry` restarts that step.
- Reproduce first with a stub and `--max-retries 50 --acknowledge-uncertain`: raise; call the handler then raise `OSError`; declared tasks. Also send one real SIGINT to a stub-backed console in WSL. Record whether one signal can cause many attempts; if it does not reproduce, say so.
- *Check:* an interrupt gives exactly one attempt (fails today); a crashing stub still retries to the limit.

**L4a and L3. Unknown model (item 9).**
- One `model_refusal(root, kind, model)` used by Launch, create, step start and Consult.
- It judges the stored catalogue plus the provider default. If the model is absent, it refreshes once within a time limit and judges again. Ollama uses the live list.
- The reason names the catalogue, date, source and any refresh error. A step refusal is a terminal outcome.
- The Launch page marks stale lists with `data-stale`; `app.js` POSTs once per kind, keeps the chosen model and says what happened.
- *Check:* stale then fresh passes; absent after refresh fails once; refresh impossible fails once; `GET /launch` starts nothing.

**L4. Test and usage (item 7).**
- "Test" calls `agent_catalogue(refresh=True)` for claude, vibe, codex and agy (live list for ollama). The count equals the list length, and "Details of the report" lists every model with the recommended one marked. Providers without an agent keep today's count.
- A failed read names the source and reason, keeps the old list with its date, and is not reported as success.
- Vibe: use the newest cache entry and choose by id, without offering aliases. The default is the first `recommended` model, else the table entry if listed, else the first; the table alone applies only when there is no catalogue.
- Card: plan name, pay-as-you-go on or off, and "Authentication: api_key" beside the plan; "not reported" when absent.
- *Check:* synthetic 3.2.2 and 3.2.9 fixtures; oversized, malformed and bad-name caches; screenshots of the card and of Launch after a Test.

**L5. Client update on Test (item 8).**
- Command table: `claude update`, `codex update`, `agy update`. For vibe, `uv tool upgrade mistral-vibe` only when it is a uv tool install, else "run `vibe update` in a terminal". The spec records why.
- Dialog: "Update and test", "Test only", "Cancel" (focused), naming the exact command and resolved path per client. Never from a page load or "Read usage".
- Run on a daemon thread using the model-action `activity` pattern, fixing its check-then-set race.
- Show the version before and after, or the client's masked message when it fails or has nothing to update. Then re-read models and usage.
- *Check, with stub clients only:* done, nothing to update, failure, timeout with a grandchild, run in progress, no command, environment. No real updater is run in verification.

**L6. Measure (item 3).**
- Send a second `/api/chat` after the tool result and judge the final message with `parse_outcome`. Store `structured_outcome` in `models.json`; old or failed probes read "not measured".
- Verdicts: both probes pass = "can hold a step"; tool call only = "tools only: its steps are likely to fail"; no tool call = "Discussions only".
- Only "Discussions only" is refused for a run (creation, CLI and step start, through one function). The others are selectable with their warning, and Consult accepts all.
- Show the verdict on the Ollama page and in picker options, and replace the OpenCode wording.
- *Check:* three stubs; refusal on the route and the CLI; screenshots.

**L7. Omission reasons (item 6).**
- One function returns sentence, evidence (step, attempt, file, line) and link. It feeds the 2D list and detail, the 3D detail, and an "Omitted links and steps" table in the run analysis, omitted steps included.
- Precedence:
  1. The run predates the record (the attempt has no recorded agent).
  2. The step was never reached (stopped, failed or still running earlier).
  3. The agent does not report delegations.
  4. The delegation failed or was never answered.
  5. Phase dev, with a recorded "no impact" line.
  6. The step passed with no delegation.
  7. "No recorded reason".
- A link whose records all failed is classed "used" by `overlay_flow` today; it must show the failure reason.
- "No impact": quote verbatim only a line holding the exact role id and "no impact", from the run's decisions or plan file, escaped, masked and capped. If the file is gone, say "evidence no longer present" with no dead link.
- *Check:* one seeded case per reason, identical on all three surfaces; a hostile quote, a symlink and path traversal are inert; a screenshot of each case on the run page.

**L8. 3D view (item 5).**
- Keep SVG in `map_3d` and `app.js`, with no library and no inline style.
- Projection: `viewBox` from the CSS size; x = phase, y = role, z = model; yaw ψ and pitch θ; `p = D/(D+z2)` with `D = 3R`; fit computed at Home and Reset.
- Spheres: one `radialGradient` (highlight at .35/.3, theme-token ***REDACTED*** radius `clamp(6, 9p, 16)`, 12 px hit circle; floor grid, drop lines and floor shadows.
- Depth: node opacity `1 - 0.25t`; arc width `2.4·(1.35 - 0.6t)`, ×1.6 when used.
- Arcs: 3D quadratic Bézier, 24 samples in 6 chunks, sorted far to near with focus restored; the 2D end glyphs stay.
- Labels: 12 or 13 px with a paper halo, never faded, overlaps hidden, the focused one always shown.
- Input: drag (6 px tap threshold); wheel zooms only when focused or with Ctrl; arrows, `+`, `-`, `0`, Esc; 44 px buttons; `touch-action: pan-y` and pinch zoom.
- No tween under reduced motion. Playback and filters are kept.
- Remove the 40rem hide rule and the CSS overrides of fill and stroke width. 2D stays the default.
- `tools/shoot.py`: add `--extra-js` (through the existing proxy), `--dump-dom` and a reduced-motion flag, and fix `?theme=` being added after `#`.
- Report `window.innerWidth`. If headless Chrome clamps 390, use standard-library CDP emulation. Test real drag, wheel and touch through CDP, or mark them "not tested".

**L9. Old branches (item 4).**
- Port `docs/claude-agent.md`, corrected, and index it: v2.7.0; drop the two limits since resolved; several `result` events; served model from `modelUsage`; separate catalogue environment; delegation tracking; provider default; item 9 wording.
- Port `docs/design/v2.9.4-request.txt`.
- Leave out the `task/v2.7.1` notes (superseded), and the v2.9.4 spec pair, pins, `spec-v2.9.4.md` and runbook.
- Put a ported/left-out table with reasons in the task note. No merge and no deletion.

**L10. Review and release.**
- Commit the docs first and merge `origin/main`. Tester and ITSO then review one SHA in separate sessions.
- Tester: one row per check of R-OG-67 to 80 (pass, fail or not tested), with the browser for 69.5 and 69.6, real concurrency for 71.2 and a late stub for 73.5.
- ITSO: the ollama agent and `VIBE_HOME`, threaded model actions, `tools/ollama_container.sh`, the loopback port, the update runner and file quoting. Re-issue the verdicts at the new blobs.
- Fix blocking findings, record the rest, then merge into `main` with `--no-ff`.

## Documentation
- `docs/tasks/v2.9.6.md`: pins, real test results, screenshot descriptions for items 3, 5, 6 and 7, and the branch table.
- `docs/releases/v2.9.6.md`: states that v2.9.5 shipped without independent review.
- `CHANGELOG.md`: entries under Unreleased, including the missing one for `fd7a823`.
- `README.md` and `docs/orchestration.md`.
- One `S1-66` item in `old_spec/acpgen_and_monitor.spec` covering v2.9.4 to v2.9.6 (flow, twelve roles, console). Then run `test_spec_blob_pin`, `test_spec_truthup`, `test_spec_authority` and `test_orchestration_component_version`.

## Verification
- **Windows:** `.venv\Scripts\python.exe -m unittest discover -s tests -v`
- **WSL:** `wsl -e bash -lc 'cd /mnt/c/DEV/AcpGenerator && ~/.venvs/acpgen/bin/python -m unittest discover -s tests -v'`, then the same with `python3` (3.11.16).
- **Reporting:** run the hosts one after the other on a clean checkout. Report SHA, interpreter, ran, failed, errors, skipped, and each failing id with its cause. `python -m orchestration test` is for iteration only.
- **Browser:**
  - `tools/shoot.py` at 390, 1024 and 1440, light and dark, on `/map?run={run}#3d`, the run page, `/providers`, `/launch` and `/ollama`; read every screenshot.
  - Check: no sideways scroll, a near sphere is larger, arcs stay curved after turning, no overlapping labels, visible focus, no CSP error.

## Decisions to write in `docs/tasks/run-86e31290bc59-decisions.md` (first act of implement)
These are Project Lead choices, each reversible and open for the operator to change:
1. Only "Discussions only" is barred from runs.
2. vibe is updated with `uv tool upgrade`, not `vibe update`.
3. Test offers "Test only".
4. Wheel zoom needs focus or Ctrl.
5. 3D is allowed below 640 px.
6. "No impact" lines are quoted only on an exact role id match.
7. No `wsl.exe` bridge.
8. The newest vibe cache entry is used. Reservation: it may belong to another credential.
9. The v2.9.4 draft spec is not ported. Reservations: role totals, reasons written by the Project Lead, project removal, Consult link in the header, provider-reported default. Owner spec_specialist; reopen on operator request.
10. `__version__` stays 1.17.0.
11. The watchdog is fixed in production.

**Other reservations:**
- No ITSO verdict was issued at planning, with no vulnerability feed or dependency audit (owner itso; reopen at L10).
- Updates install unverified latest code (accepted, since the operator starts them).
- The `ollama_container.sh` image is pinned by tag and its volume accepts a host path (owner developer).
- The UI design has no rendered specimen (owner ui_designer; reopen at the L8 screenshots).

## Role contributions

| Role | Contribution |
|---|---|
| team_lead | Settled 11 choices; flagged that L3 needs L4's reader, docs come before reviews, and L8 may slip |
| analyst | Acceptance gaps, order of reasons, increment order |
| architect | Interrupt latch, terminal outcome, refresh-then-judge, SVG |
| spec_specialist | Clause map R-OG-74 to 80, guard tests, pin steps |
| itso | ITSO-296-01 to 11 and advisories |
| developer | Test failure causes, client commands, catalogue sources |
| tester | Run commands, red-first checks, `shoot.py` gaps |
| documentalist | Branch port list, documents, version carriers |
| ux_analyst | Flow contract for items 3 and 5 to 9 |
| ui_designer | 3D visual specification |
| dba_dwh_specialist | No impact: no schema or pipeline change (R-OG-70.3 forbids a new column) |
| operator_delegate | No impact at planning: the Project Lead answered and no operator-decision block was raised |

No required role is missing and no subagent was interrupted.
