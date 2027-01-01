# Changelog

All notable changes to this project are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

> **Not in force:** the component specification `spec/orchestrator_gui.spec` was withdrawn at `bf2a923`; the bullets below are retained as the record of what was decided then, and none of them is a current requirement.

> Read with: `spec/orchestrator_gui.md`, the working specification of the
> orchestrator web interface whose `R-OG-*` clauses land in this release.

### Fixed (v2.9.12)

- Vibe delegations are `agents.spawn` calls, not `task` calls: the role is read from the call's
  title or task, so the map names who was consulted (`R-OG-64.6`).
- A vibe run's delegations are recorded live from its ACP `tool_call`/`tool_call_update`
  notifications of the task tool and backfilled from its ACP-shaped transcripts, so the run
  map, list and analysis say who was really consulted instead of `declared, not reported for
  this run` (`R-OG-100`, `R-OG-64.6`, `R-OG-64.8`).
- The `reported` flag, the reason-sentence cascade and case 5 are keyed off the one declared
  `REPORTING_KINDS` set instead of `claude` alone; only kinds without a reporting channel
  keep the `unreported` marking (`R-OG-64.5`, `R-OG-64.7`).

### Fixed (v2.9.11)

- The map no longer shows every link as `declared, not used` for a run whose agent reports no
  delegation (`R-OG-64.5`).
- The plan prompt names the paths no task may own on the console's own repository (`R-OG-90.1`).
- Review reports under `docs/tasks` no longer block a delivery (`R-OG-98.1`).

### Fixed (v2.9.10, review of run 804a21a90a58)

- The console commits the run's decisions file before delivering, which no longer refuses it as
  uncommitted; another project's failed delivery prints a retry that works there (`R-OG-98.1`).
- On another project, Vibe's plan and review steps can read the console's role profiles; every
  other permission request is still refused (`R-OG-24.4`).
- A plan heading such as `Required-role gaps` is no longer read as an undeclared increment, which
  failed `plan-review` on every attempt (`R-OG-81.2`).
- A target project without a `VERSION` file gets one, committed on the task branch, instead of a
  refused delivery; a refusal about `VERSION` marks the run `delivery failed` (`R-OG-24.5`).
- Vibe's card reads the signed-in plan, its percentage, reset date and pay-as-you-go state: the
  console now names the `cli` entrypoint, without which Vibe answered for an API key. An API plan
  reads `this client reports no usage`, not `the source could not be read` (`R-OG-96.4`).
- A step stops at 3 identical console refusals whatever the model writes under them, counted per
  step (`R-OG-95.4`).
- Usage reads the same everywhere: one reset per window, closed reasons, `Test` reads it, the run
  page shows it (`R-OG-96`).
- A run merged by hand shows the merge that brought it in, keeps its waiting commit on a multi-line
  refusal and counts as completed; a failed release publication stays failed (`R-OG-97.3`).
- An unknown model is refused before an agent and model change (`R-OG-99.1`).

### Security (v2.9.10, run 804a21a90a58)

- Step reports are redacted before the console commits them; the suggested commit command names
  step reports only; the delivered-by-hand git children use the hardened launcher (`R-OG-98.3`,
  `R-OG-97.3`).

### Added (v2.9.10, run 804a21a90a58)

- The `acp-tasks` block is described once, with a literal example (`TASKS_BLOCK_EXAMPLE`) in
  the `plan` and `plan-review` prompts and in `agents/developer.md` and `agents/team_lead.md`;
  the parser accepts a bare list or `{"tasks": [...]}` and names both shapes when it refuses
  (`R-OG-95.1`, `spec/orchestrator_gui.md`, `docs/tasks/v2.9.10.md`).
- The console runs the plan parser and the coverage check before it accepts a plan review, and
  the retry prompt carries the exact refusal (`R-OG-95.2`).
- A run delivered outside the console reads `completed, delivered by hand` (neutral badge) when
  its waiting commit is an ancestor of the default branch (`R-OG-97`).
- An uncertain step may change its agent and model with `--acknowledge-uncertain` or the
  "This step may have partly run" confirmation; the audit row records the acknowledgement
  (`R-OG-99`).
- `tools/read_usage.py` and masked usage fixtures under `tests/fixtures/usage/`
  (`R-OG-96.2`, `R-OG-96.5`).
- Seven test modules for items 1 to 5 (`tests/test_tasks_block_example.py` and six others).
- `python -m orchestration usage [--refresh] [--json]` prints one line per client from the one usage
  function; `tools/shoot.py --scenario v2910` renders the screenshots of items 2, 3 and 5 (phase dev;
  the formal text `old_spec/acpgen_and_monitor.spec` stays a record, the release authority is
  `spec/orchestrator_gui.md`).

### Changed (v2.9.10, run 804a21a90a58)

- Usage comes from one function on every page, route and CLI command, as a value or one of the
  closed one-sentence reasons, with its age, a `stale` marker after a day and the reset date in
  the operator's time zone; Vibe shows its plan and pay-as-you-go state, Ollama its models,
  container state and served context (`R-OG-96`, amends `R-OG-89`).
- A step stops after 3 identical failures, independent of `--max-retries` (`R-OG-95.3`).
- After a passing `review` or `validate` step the console commits that step's report by explicit
  path, and an unclean-tree refusal lists the files, the writing step and the commit command
  (`R-OG-98`).
- `spec/orchestrator_gui.md` and its French mirror carry the `v2.9.10` first row and sections 95
  to 99; the lessons R-OG-L10 to L13 are folded in (phase dev; Part A of
  `old_spec/acpgen_and_monitor.spec` is re-documented at the end of the run, owed).
- The `acp-tasks` example in the spec is no longer indented inside its list item, so it parses as
  written; the pin of the pair moved to the commit that carries it (`orchestration/pins.py`).

### Added (v2.9.9, run 1027f6f3c9ed)

- Attention banner on every polled page when a run's open-question count rises from zero:
  "Run `<id>` waits for your answer — N open question(s)." with an Answer link, a
  session-scoped Dismiss, one live-region announcement, auto-hide on return to zero, and a
  two-tone sound cue gated by the Alerts preferences (`R-OG-92`, `spec/orchestrator_gui.md`,
  `docs/tasks/v2.9.9-attention.md`).
- Alerts card on the Questions page: Screen and Sound toggles for four events (a run waits
  for an answer, a step failed, a run completed, a run needs inspection), each persisted
  through the write service as one owner-only sidecar under the console root (`R-OG-93`,
  `docs/tasks/v2.9.9-alerts.md`).
- Vibe's usage is probed from its own CLI's `/usage` first (measured non-interactive form,
  no stdin; the `-p` form is never used), with `vibe-app-server account/read` as the
  in-source fallback (`R-OG-52.3`, `docs/tasks/v2.9.9-usage-vibe.md`).

### Fixed (v2.9.9, run 1027f6f3c9ed)

- The no-reading sentence no longer claims "the provider's CLI reported no usage
  percentage" — a client whose CLI carries `/usage` (Vibe) is never answered that; the
  all-sources-empty case says `No source gave a usage value for this provider.`, one
  sentence on both the Providers and the Launch page (`R-OG-89.1`).

### Added (v2.9.8, run 6b88cd91ef8c)

- Replay of a whole run on the map page: serial and parallel branches, a time bar, elapsed time, speed
  x1/x4/x16, pause, step forward and back, and the phase and active roles; delegations record an end time
  (`R-OG-86`, `spec/orchestrator_gui.md`, `docs/tasks/v2.9.8-replay.md`).
- The step page paginates transcripts on the server, 50 messages per page, latest attempt first, with a
  confirmed `Show all` (`R-OG-87`).
- The console is proved on another git project end to end, with `docs/using-another-project.md`; the run list
  shows the project (`R-OG-88`).
- `retry <run> <step> --agent A --model M` and a run-page panel change a failed or pending step's agent and
  model, audited (`R-OG-91`).
- A run whose delivery failed reads `completed, delivery failed` with the reason, the waiting commit and the
  retry command (`R-OG-85.2`).

### Fixed (v2.9.8, run 6b88cd91ef8c)

- The delivery git child on Windows gets `USERPROFILE`, `TEMP` and `TMP`; `git ls-remote origin` no longer
  fails with the sentinel-files message (`R-OG-85.1`).
- Usage is never shown empty: a value or a reason; Vibe's `MISTRAL_API_KEY` refusal and Ollama's "reports no
  usage" are said (`R-OG-89`).
- The plan gate refuses a task that owns `orchestration/pins.py` or any file the console never merges
  (`R-OG-90`).
- A second project no longer collides with the first: the run guard and the branch index are per checkout; a
  detached HEAD is refused; a project without `AGENTS.md` gets the console's profile paths (`R-OG-88`).

### Added (v2.9.7, run 54c9b6d78d59)

- The plan step declares its implementation tasks in one `acp-tasks` block (id, depends_on, files);
  plan-review rejects a multi-increment plan that declares neither a block nor the shared serial
  file, with one `Error:` line (`R-OG-81.1`, `R-OG-81.2`, `spec/orchestrator_gui.md`).
- The run page explains serial versus parallel with the exact strings `serial: the plan declares no
  tasks`, `serial: tasks T2 and T3 both own <file>`, `serial: N tasks, at most 1 at once`, or
  `N tasks, at most M at once` (`R-OG-81.4`).
- Serial versus parallel is measured on a stub: 4 tasks x 0.2 s, serial 0.801 s at peak 1,
  parallel 0.201 s at peak 4, speedup 3.99x (`R-OG-81.5`, `docs/tasks/P2-parallel-measure.md`).
- A delegation whose subagent type is not one of the twelve roles is labelled `helper (<type>)`
  instead of `unidentified`; old records read `helper, type not recorded`; role attribution is
  preserved when the prompt names `agents/<id>.md`; helpers never count as role delegations for
  R-OG-77 and never appear as map role rows (`R-OG-82`, `spec/orchestrator_gui.md`).
- A failed delivery marks the run `delivery failed` in the run list and on the run page, and the
  console prints `python -m orchestration deliver --release` plus the waiting commit
  (`R-OG-83`, `spec/orchestrator_gui.md`).
- The 3D view of `/map` is now drawn in plain WebGL2 by the console's own `app.js`, with the SVG
  view kept as the fallback when WebGL2 is unavailable (`R-OG-84.1`); no library, no remote
  asset, no external address, CSP unchanged, works offline (`R-OG-84.2`); the 2D map and the list
  stay authoritative (`R-OG-84.3`). The scene (`R-OG-84.4`): diffuse + specular lighting from one
  world-fixed light, soft floor shadows, shaded tube arcs with capped ends and arrowheads, depth
  fog, atmospheric colour by phase, an axes gizmo labelled `phase`/`role`/`model`, inertial
  rotation with damping, double-click focus and camera fly, `Front view`/`Top view`/`Side view`
  presets beside `Reset the view`, labels that never overlap with leader lines, hover/focus
  highlight, and the used/omitted/failed distinction (ring, faded tube, square, red-tinted tube
  with a cross via `data-failed`). Touch (one finger turns, two fingers pinch-zoom) and keyboard
  per `R-OG-84.5`, `prefers-reduced-motion` respected (`spec/orchestrator_gui.md`,
  `docs/tasks/W2-webgl2-scene.md`).

### Fixed (v2.9.7, run 54c9b6d78d59)

- The delivery git child on Windows derives `HOME` from `USERPROFILE` when `HOME` is absent, so
  git finds the user's `.gitconfig` and credential helper; the child's key set stays exactly the
  closed allowlist plus `GIT_TERMINAL_PROMPT=0`, and a non-zero git exit raises a coded
  `DeliveryError` (`R-OG-83.1`, `R-OG-83.5`, `docs/tasks/G1-delivery-env.md`).
- Review fixes of run 54c9b6d78d59 (`docs/tasks/review-fixes-run-54c9b6d78d59.md`): a run read
  back from its transcripts reads `helper, type not recorded` (D-6); a delivery reason is
  sanitized before it is stored or printed — no raw URL, path or credential (D-12); the manual
  `deliver` retry marks the run on failure and clears the recorded error on success; a recorded
  `subagent_type` is bounded to 64 characters of `[A-Za-z0-9._-]`.
- The auto-refresh poll recomputed the run page's serial/parallel explanation from the state
  directory and patched `serial: the plan declares no tasks` over the string the page served;
  the poll now reads the plan from the console's checkout, the same tree as the page route
  (`R-OG-41.2`, `R-OG-81.4`).
- The Runs page's Failed filter did not match a `delivery failed` run in the browser; the
  script's state list now carries the word the server already counted (`R-OG-83.3`).
- Stale carriers regenerated: the frozen release literals moved to `v2.9.7`, the v2.6.0 census
  note's drifted rows joined the published-figures skip list, and 24 drifted line anchors of
  `docs/design/as-built/launch-surface.md` were re-derived from the tree.
- The carrier updates the R-OG-84.4 camera presets required, applied by the primary thread (OD-8,
  plan gap): the `/map` controls census `EXPECTED["/map"]` 14 → 17 with `SCRIPT_TOGGLES` extended
  by `view-front`, `view-top`, `view-side` (`tests/test_web_controls.py`), and the two stale
  as-built line citations in `docs/design/as-built/launch-surface.md` moved to the preset
  buttons' new lines in `orchestration/web/server.py` (4455 → 4465 and 3941 → 3951)
  (`docs/tasks/W2-webgl2-scene.md`, `docs/tasks/run-54c9b6d78d59-decisions.md`).

### Security (v2.9.7, run 54c9b6d78d59)

- The delivery git child receives only the closed allowlist plus `GIT_TERMINAL_PROMPT=0`; a planted
  credential in the console's environment never reaches the child (`R-OG-83.1`).

### Security

- A step that does not write now refuses every permission request of a `vibe` or `ollama` agent, as `agy` did; a model misled by repository text can no longer run a command during plan, review or validate (v2.9.6, `R-OG-73.9`, `spec/orchestrator_gui.md`).
- A proxy password written without a URL scheme is masked in an update's message.

### Fixed

- The per-role model choices of the Launch page reach the run; they were dropped. An `ollama` run refuses them (`R-OG-73.4`).
- A project can be added while the register is being read on Windows; a write service stopped at once no longer crashes its thread.
- At 390 px the "What will run" box of Launch and the model fields fit the screen; the analysis table no longer breaks words and stacks below 1024 px.
- The list under the map stacks below 1280 px, so the map page no longer scrolls sideways or splits words on a tablet.
- On Python 3.11 with `pytest` in the user site, the two runner-parity tests pass.
- A vibe model cache dated beyond the clock is reported as unreadable instead of raising.
- The console imports on Python 3.11 again: three f-strings of the web pages needed 3.12.
- `tools/shoot.py` captures a page with a query on Windows.
- A typed Launch request over 4 KiB is no longer refused: the page accepts a body of 72 KiB and the host-side service a line of 512 KiB, the request itself staying at most 64 KiB (`R-OG-31.6`, `spec/orchestrator_gui.md`, commit `fd7a823`).
- A vibe or codex run with a chosen model starts again: vibe-acp 3.2.9 and codex app-server 0.177.4 exit on `--model`. The console now sets the model in the vibe session (`session/set_config_option`, else `session/set_model`) and with the codex thread, and a model either client does not know ends the step without a retry (v2.9.6, run 86e31290bc59, OP-3; `R-OG-20.3`, `R-OG-80.4`, `spec/orchestrator_gui.md`).
- A model the stored catalogue does not list no longer fails a run: the console refreshes that catalogue once and judges again, at Launch, `create`, a step's start and Consult; still absent, the step fails once; an impossible refresh starts the step with a warning. Declared tasks now receive the chosen model, a refusal of the model by claude is not retried, and Launch refreshes a list older than 24 hours and says so (v2.9.6, item 9, `R-OG-80`, `spec/orchestrator_gui.md`).
- Launch at phone width: the agent and model fields no longer overflow the screen.
- Ctrl+C or Ctrl+Break on a run now stops it at the current step and is never retried: one `uncertain` attempt, the command that continues the run, exit code 130. A web stop, a turn interrupt and a refused model are not retried either (v2.9.6, item 2, `R-OG-74`, `spec/orchestrator_gui.md`).
- A declared task's turn no longer reads the store from its worker thread, which sqlite refuses.
- The idle watchdog no longer takes a process that was running before the turn (the Windows virtual environment launcher's child, an agent's helper) for a running command, so a silent turn is ended (`R-OG-74.6`).
- `tools/shoot.py` renders phone widths (headless Chrome clamps a window to about 500 px, so the width is emulated) and keeps `?theme=` before a `#` fragment.
- Tests: the database a Windows test left open, the locale decoding of Node's output, and the line anchors of `docs/design/as-built/launch-surface.md` (v2.9.6, item 1).
- Every model field is a real drop-down again listing all the models (Launch, each step, each role, Consult): since v2.9.4 the pre-filled text field offered only the one model it already held, and the role fields had no list (`R-OG-67.3`). "Measure" no longer reports "The action could not act: ok.".
- The Ollama page's model actions send the real model name (`qwen4:35b-a3b`, no longer `qwen4%3A35b-a3b`), and the header says Ollama is enabled on every page.
- The Ollama page's "Measure", "Download" and "Uninstall" work with large models: they no longer give up after 10 seconds, they run in the background while the page shows their state, a delete that answers with an empty body counts as done, and a failure shows what Ollama said.
- A `review` or `validate` step no longer waits for an approval nobody can give: its prompt sends any question to the Project Lead, the console records the question and answer in the run's decisions file, the `OUTCOME` line is required, and a turn that ends with no structured result runs the same step again instead of `implement`.
- The console no longer crashes on a stream record whose `message` is plain text, and imports again on Windows (`fcntl` is loaded only on Linux).
- The web header no longer crushes the project and phase into letter fragments: from 1440 px it takes two clean rows, and the search and theme fields are no longer cut at 390 and 1024 px (`R-OG-58.1`).
- "Show the 3D view" on `/map` (`R-OG-69`) actually shows it: the toggle set the `hidden` property on an `<svg>`, which Chrome does not reflect onto the attribute, so the view never opened; and the `<svg>` itself stayed laid out at full size with overlapping node labels while `hidden`, because an author CSS rule outranked the user-agent's `[hidden]` rule, the same cascade bug already patched once for `.card-consult`/`.card-launch` buttons. Found by rendering `/map` in a real browser, not by the unit suite.

### Added

- The 3D view of `/map` is a three-dimensional graphic: a floor with phases from left to right and roles from back to front, models as height, lit spheres with shadows and drop lines, arches with the 2D end marks, and size, opacity and fog that follow depth. Drag, pinch, wheel (graphic focused or Ctrl), arrows, `+`, `-`, `0` and Esc act; the view is offered below 640 px too. 2D stays the default; playback and filters are kept; no library, no inline style, no request (v2.9.6, item 5, `R-OG-76`, `spec/orchestrator_gui.md`).
- Every omitted step or declared link of a run says why, with its evidence and a link: on the map (list, 2D, 3D) and in a new "Omitted links and steps" table of the run page, from one function. A step page takes `?attempt=N`; `/runs/{id}/evidence/plan` and `/evidence/decisions` show the two files a dev "no impact" line is quoted from. Declared tasks now record their delegations (`R-OG-77`, spec/orchestrator_gui.md).
- "Measure" tells whether a local model can hold a step: after the native tool call it runs one real turn of the `ollama` agent (read a seeded file, end with the outcome), and the Ollama page and every model picker show `can hold a step`, `tools only: its steps are likely to fail`, `Discussions only` or `not measured`. Only `Discussions only` bars a model from a run (page, command line, step start); Consult accepts every model. The `ollama` agent now gets an allowlisted environment and a loopback endpoint only (v2.9.6, item 3, `R-OG-75`, `spec/orchestrator_gui.md`).
- "Test" can update the provider's client: the confirmation names the client, its path and the exact command (`Cancel`, `Test only`, `Update and test`); claude, codex and agy run their own `update`, a uv-installed vibe `uv tool upgrade mistral-vibe`. The updater gets an allowlisted environment, its own process group and 600 seconds; the card shows the version before and after or one masked line. Refused while a run, a consultation or another update is active, and a launch is refused during an update. Every other client start now disables self-updating (v2.9.6, item 8, `R-OG-79`, `spec/orchestrator_gui.md`).
- "Test" on a provider card reads that client's model list, stores it as the agent's catalogue and shows the count and the list; Launch, the step pickers and Consult offer it at once. A failed read names its source and keeps the old list with its date. vibe's default model is the recommended one of its list, and the Mistral card shows the plan and pay-as-you-go state the client reports (v2.9.6, item 7, `R-OG-12.6`, `R-OG-78`, `spec/orchestrator_gui.md`).
- The model lists of vibe and codex are read from the clients' own caches (`~/.vibe/model_catalog_cache.json`, `~/.codex/models_cache.json`), bounded and name-checked; "Refresh models" lists them without starting a client (v2.9.6, items 7 and 9, `R-OG-78.1` to `78.3`, `spec/orchestrator_gui.md`).
- Specification of release v2.9.6 (`R-OG-74` to `R-OG-80`, `spec/orchestrator_gui.md`).
- `tools/shoot.py`: `--extra-js`, `--dump-dom`, `--reduced-motion`, and the page's `window.innerWidth` printed beside each image (v2.9.6, run 86e31290bc59).
- The console's own Ollama container, `acpgen-ollama` (`tools/ollama_container.sh`), with a compressed context cache; the `ollama` agent tells its client the real context length.
- Release `v2.9.5` (`R-OG-73`): a local Ollama model is an agent of the console (`ollama`), in Consult, in Launch and as `create ollama`, driven by `vibe-acp` on its own configuration; nothing leaves the machine.
- A target git project can be added from the Launch page: the console echoes back the resolved local path, refuses a `scheme://` form before resolution, and adds it only on a second, explicit confirmation of that echo; two near-simultaneous additions are serialised so neither is lost (`R-OG-71`).
- A run's page carries an analysis section naming who was invoked in each phase (`R-OG-68`); the `/map` page replays a chosen run's phases in 3D along the same timeline as the declared flow (`R-OG-69`); and every map and the analysis section state, in one shared sentence, why a run's delegation differed from the declared flow (`R-OG-70`).
- A default model per provider and every model field chosen from a list, never free text: Launch's single pair, every per-step picker and Consult's picker alike fill with the chosen agent's provider default and refuse a submitted value outside the measured catalogue plus that default, by name, through one shared refusal path (`R-OG-67`). A link to Consult now appears first in the footer of every page, marked current on `/consult` (`R-OG-72`).
- Release `v2.9.3`, from `spec/orchestrator_gui.md` §59 to §66 (`R-OG-59` to `R-OG-66`), recorded as S1-65 of `old_spec/acpgen_and_monitor.spec`, run in phase `dev`.
  - Consult any model from the console (`/consult`, `orchestration/consult.py`): the list of what leaves the machine is confirmed before anything is sent, the answer is data, and kept findings join the next bug-fix run with their source (`R-OG-59`).
  - `agy` as an agent of the console over ACP, with its models read from the handshake and an allowance warning on Launch (`R-OG-60.1`, `R-OG-61`).
  - Launch shows its defaults and offers one agent and model for all steps (`R-OG-62`).
  - The `Map` page: the flow declared in a table of `docs/team-workflow.md` drawn in 2D with a list, then in 3D (`orchestration/flowmap.py`), and the delegations each run really made, recorded while the run ran or read from its transcripts, laid over it (`orchestration/delegations.py`, `R-OG-63`, `R-OG-64`).
  - Runs sorted by column, newest created first (`R-OG-65`); the version in the footer of every page (`R-OG-66`).
  - A profile is drawn, a run shows its request first, the Ollama page and its header agree, and the run search is on the Runs page only (`R-OG-60.2` to `R-OG-60.4`).
  - `tests/test_consult.py`, `test_orchestration_agy.py`, `test_flowmap.py`, `test_delegations.py`, `test_web_sort.py`, `test_web_launch_defaults.py`, `test_web_review_screens.py`, `test_web_version_footer.py`.
  - Changed: Earlier tests that pinned the older behaviour were changed, each with its reason in `docs/tasks/v2.9.3.md` (the route and control counts, the Download of an installed model, the run search on every page, the one scroll container).


- Release `v2.9.2`, from `spec/orchestrator_gui.md` §54 to §58 (`R-OG-54` to `R-OG-58`), recorded as S1-64 of `old_spec/acpgen_and_monitor.spec`, run in phase `dev`.
  - Runs page: runs first, no question, ordered running or waiting, failed, completed, durations as `4 h 42 min`, each overview figure filters (`R-OG-54`).
  - Questions page: open questions only, grouped by run, numbered once (`R-OG-55`); answers from the page and `Launch bug-fix run`, which writes `spec/bugfix/<date>-<id>.md` on the new run's task branch (`R-OG-56`).
  - `fail RUN_ID` and a Mark failed button on the Runs and run pages (`R-OG-57`).
  - One-row header from 1024 px, usage levels with words (`high usage`, `almost exhausted`, `exhausted`), install-only not-installed provider cards, one card in use (`R-OG-58`).
  - `tests/test_web_v292.py`; earlier tests that pinned the old markup were changed (reasons in `docs/tasks/v2.9.2.md`).
- Release `v2.9.1`, from `spec/orchestrator_gui.md` §51 to §53 (`R-OG-51` to `R-OG-53`), recorded as S1-63 of `old_spec/acpgen_and_monitor.spec`, run in phase `dev`.
  - The theme picker is in the header of every page, no longer in the footer (`R-OG-51`).
  - Usage bars for Claude, Antigravity (`agy -p "/usage"`), Codex (`account/rateLimits/read` of `codex app-server`) and Vibe (`account/read` of `vibe-app-server`), none of them a model call; every percentage on Providers and Launch has its bar and its reset, the other lines a CLI prints are collapsed after the bars, and the Providers page carries Auto-refresh with a 30-second gate (`R-OG-52`).
  - `web` refuses to start when something already answers on its port, a running console serves the template and assets it started with and never a page with an unreplaced `{{` slot, and the no-AF_UNIX reason says to start the console from WSL (`R-OG-53`).
  - `tests/test_web_v291.py`, with a plant for each check, and the measured usage forms in `tests/fixtures/usage/`.
- Release `v2.9.0`, from `spec/orchestrator_gui.md` §47 to §50 (`R-OG-47` to `R-OG-50`), recorded as S1-62 of `old_spec/acpgen_and_monitor.spec`, run in phase `dev`.
  - One mission-control design system revised in place (`orchestration/web/assets/app.css`, one stylesheet, no additive layer): persistent navigation with a search, the environment and health in the header, a state shown as a word plus a shape (`R-OG-47`).
  - The Runs page: an overview strip, the "Waiting for you" card, an executions table with request, agent, model and duration, a console-wide `?q=` search, and the Agent Activity Map with a list below 640 px; the run page gains an "Ended" column and an Inspection card; Launch gains a "What will run" summary (`R-OG-48`).
  - An independent design critique recorded round by round in `docs/design/mission-control.md`, and its structure test (`R-OG-49`).
  - The run waits for a usage-limit reset and resumes by itself: `--max-limit-wait` (default 86400 s, 0 never waits), the `resume_at` column, the "waiting for usage limit" state (`R-OG-50`).
- Release `v2.8.0`, from `spec/orchestrator_gui.md` §38 to §46 (`R-OG-38` to `R-OG-46`), recorded as S1-61 of `spec/acpgen_and_monitor.spec`, run in phase `dev`:
  - One visual language for Launch, Runs and Providers (tokens, cards, status chips, numbered step
    nodes, "Waiting for you", failed-step link), the journey budgets of four daily tasks, and
    `tests/test_web_visual.py` with its plants (`R-OG-38`, `R-OG-42`).
  - One page-wide "Read usage", measured provider forms, bars per window (`R-OG-39`); the agent and
    model of every attempt (`R-OG-40`); refresh of every page value (`R-OG-41`).
  - `tests/support/interpreter.py`, the floor of `R-OG-43` as a pure function, tested with faked versions.
  - An idle watchdog for agent turns (`R-OG-46`).
  - The offered theme `agentos` in `build/previews/themes/` (not adopted).

### Changed

- `docs/design/journeys.json`: each `current` budget rose by one control, the theme picker now before every primary action (`R-OG-51.2`), and the Providers task by one more for its Auto-refresh toggle (`R-OG-52.5`). The Launch usage moved from option text to a panel of bars (`R-OG-52.4`).
- Child text pipes decode as UTF-8 (`R-OG-44.1`); the suite runs one item per module for the
  "executes at least one item" check instead of every test twice, halving its wall time (`R-OG-45`).
- `tzdata` is a Windows dependency so reset zones resolve (`R-OG-39.7`).

### Changed

- `spec/orchestrator_gui.md` and its French mirror: section 39 (`R-OG-39`), usage on the
  Providers page, added to the v2.8.0 request of `notes.md`.
- The same files: section 40 (`R-OG-40`), a step that shows `not recorded` for its agent and
  model.
- The same files: section 41 (`R-OG-41`), verification of the refresh of the pages.
- The same files: section 42 (`R-OG-42`), a stricter UX and UI test and three design rounds.
- The same files: section 43 (`R-OG-43`), the interpreter advisory measured again.
- The same files: section 44 (`R-OG-44`), UTF-8 kept by every change of the release.
- The same files: section 45 (`R-OG-45`), review of the suite for duplicates and legacy tests.
- The same files: section 46 (`R-OG-46`), a step that waits without working is ended and
  retried.

- Release `v2.7.2` completed, from `spec/orchestrator_gui.md` §37: offline tests now cover
  `R-OG-37.1` through the retry loop of `run_steps` with a stub step, and `R-OG-37.2` on a
  real `task/*` branch through `record_plan` and `execute_step`. The two plants of
  `R-OG-37.3` (retry on a usage-limit notice, notice overwrites the plan) each turn a check
  red (`tests/test_usage_limit_stop.py`). No console code changed.
- `notes.md`: launch request for the v2.7.2 completion (`R-OG-37.3`) and corrected
  v2.8.0 request (`R-OG-38`).

### Added

- Release `v2.7.1`, from `spec/orchestrator_gui.md` §34 to §36 (`R-OG-34` to `R-OG-36`):
  - Candidate themes (`R-OG-34.4`): `console`, `graphite` and `rose`, offered in
    `build/previews/themes/` with a specimen at five widths and a favicon each. They are
    not adopted; the picker keeps its ten themes until the operator names one.
  - Favicon on every page (`R-OG-34.5`): one `rel="icon"` SVG, a 16/32 px `favicon.ico`
    fallback and a 180 px touch icon, served from `/favicon/<name>` (a closed list of three).
  - Ollama card reads Ollama on loopback (`R-OG-35.1`): the version and the models
    `/api/version` and `/api/tags` report, with a bounded wait and no other address.
    While it answers, Measure, Download and Uninstall are enabled; while it does not,
    they are disabled with the reason in text. The GPU reads `not reported`.
  - Usage gauges read the CLI's own wording (`R-OG-36.1`): `Current session: 7% used ·
    resets Dec 10, 6:20am (Europe/Brussels)` and any `Current week (...)` line, the reset
    placed by its named zone and shown in the viewer's zone, and a line that is not a
    window shown as a notice (the sign-in warning, `R-OG-36.3`).
  - The CLI version is read with `--version` and shown on the card, `not reported` when
    the CLI answers nothing (`R-OG-36.4`).
  - The launch window shows, beside each agent, the most consumed window of its stored
    reading (`R-OG-36.6`): `claude - Current week (all models): 27% used`, a warning in
    text at 80 percent or more, and `usage not reported` where there is no reading.
- Offline tests for `v2.7.1`: a stub Ollama on loopback, a synthetic `/usage` report and
  the planted checks of `R-OG-34.7`, `R-OG-35.5` and `R-OG-36.7` (`tests/test_web_themes.py`,
  `tests/test_web_ollama.py`, `tests/test_web_gauges.py`).

- Release `v2.7.0`, from `spec/orchestrator_gui.md` §23 to §33 (`R-OG-23` to `R-OG-33`):
  - Parallel implementation (`R-OG-23`): declared tasks (`acp-tasks`) run in their own
    worktrees and sub-branches, up to `--max-parallel` (default 20), merged one at a
    time with `--no-ff`; a conflict goes to the Project Lead; a failed task blocks only
    its dependents; a resume runs only the unmerged tasks; the run page lists the tasks.
  - Target projects (`R-OG-24`): `--project PATH` and `projects add|list|remove`, an
    allow-list in the console store, per-role profile overrides, the target's `VERSION`
    file, and a denylist of console paths checked before each merge and commit.
  - Sharded tests (`R-OG-26`): `python -m orchestration test --jobs N`, one temporary
    directory, store and port 0 per shard; one full-suite gate after the last merge,
    blocking in `prod` and recorded in `dev`.
  - Launch window (`R-OG-29`, `R-OG-31`): "Deliver at the end" checked by default, the
    typed request enabled, a project selector and a developers-at-once field.
  - Design deliverables (`R-OG-33`): flow analyses for "launch a run" and "follow a run
    and act on it" under `docs/design/flows/`, and the launch page redline and copy deck.
- Specification of Claude as an agent that runs steps (`R-OG-32`, `spec/orchestrator_gui.md` and its French
  mirror): a `claude` agent kind driven through a non-interactive interface, its models from its own catalogue.
- Release `v2.6.0`, from [the working specification](spec/orchestrator_gui.md):
  - A task branch per request (`R-OG-21`, `R-A-61`): `delivery.create_task_branch`
    creates `task/<id>` from the fetched `origin/<default>` before the run exists,
    suffixes a taken name with the run id, refuses a dirty tree, another running
    run and an unreachable `origin` with one line each and no partial effect,
    validates the name before any child runs, and the run records `branch`,
    `branch_source` and `checkout`. `--branch` and the launch page's Branch field
    feed the same path, a resume from another branch is refused naming both, and
    the run page shows the branch.
  - One short-lived listing child per agent and per load (`R-A-62`).
- Specification of parallel implementation (v2.7.0, `spec/orchestrator_gui.md`, `.fr.md`, R-OG-23):
  independent tasks run concurrently in their own worktrees, up to `--max-parallel` (default 20),
  merged one at a time with the Project Lead resolving conflicts.
- Specification of a target project (v2.7.0, R-OG-24): `--project`, an allow-list of projects, the console's
  profiles overridable by the project, and the release version read from its `VERSION` file.
- Specification of the version authority (v2.7.0, R-OG-25): the release version and the blob pin move to
  `spec/orchestrator_gui.md` and its French mirror; and R-OG-24.8, the console never deploys an ACP into a
  target project (its state and worktrees stay in its own store).
- Specification of faster verification (v2.7.0, R-OG-26): checks per task in parallel, a suite sharded with
  `--jobs N`, parallel tester and ITSO reviews, and one full-suite gate on the integrated branch.
- Specification of times in the system's time zone (v2.7.0, R-OG-27): the pages show every time in the
  viewer's zone through one formatter, while stored values stay UTC.
- Specification of a readable transcript without placeholders (v2.7.0, R-OG-28): no "renders in the raw
  view only" line, one line per tool call that follows its status, repeats counted.
- Specification of delivery from the launch window (v2.7.0, R-OG-29): a "Deliver at the end" box, checked by
  default, amends R-OG-11.3; no gate is lowered.
- Specification of UTF-8 as the standard (v2.7.0, R-OG-30): explicit UTF-8 at every boundary, the ASCII fold
  withdrawn everywhere, control and bidi characters shown as `?`, widths measured per code point.
- Specification of a launch page with nothing disabled for lack of proof (v2.7.0, R-OG-31): the typed request is
  enabled, each model field is a choice among the available models read on load, with a single default entry
  when a catalogue cannot be read.
- Specification of Claude as an agent that runs steps (v2.7.0, R-OG-32): a `claude` agent kind driven through a
  documented non-interactive interface, its models from its own catalogue, the guardrails of the other agents.
- Two design specialists (v2.7.0, R-OG-33): the profiles `agents/ux_analyst.md` (flow analysis, counted and cited from
  the application) and `agents/ui_designer.md` (measured mockups, specimens, tokens, states) replace the product designer;
  the run wires them and writes the flow analyses and the launch page specimen.
- Candidate themes (v2.7.0, R-OG-33.5): the UI designer always starts an app design with CSS themes, 3 in `dev` and 6
  in `prod`, one third of them project themes drawn from the project's context; the request's number prevails, and each
  theme comes with a favicon (SVG with a dark variant, ICO, touch icon).
- The launch surface of `R-OG-20.1`/`20.2` (`I5`): `/launch`, one page row reached
  by one `<a id="new-run" target="_blank" rel="noopener">` on the run list, carries
  a labelled `<fieldset>` for the flow (spec file, phase, and a typed request that
  renders disabled with its reason) and a `fieldset#step-picker` with one labelled
  agent picker and model field for each of plan, plan-review, implement, review and
  validate plus an `apply-to-all` default. The confirmed launch posts to the
  existing `/api/flows` row and the window follows the run it created; no `<form>`,
  no `window.open(`, and the CSP is untouched (`R-A-59`, `RD-276`).
- The agent and the model a step runs with (`R-OG-20.2`, `R-OG-20.3`, `I4a`/`I4b`):
  `steps.agent`/`steps.model` beside the per-attempt snapshot, one additive
  migration for the four columns, `--agent`, `--model` and a repeatable
  `--choice STEP:AGENT:MODEL` on `create` and `start`, and the run page's own cell
  naming each attempt's pair or `not recorded` for a run written before it.
- Ten themes (`R-OG-18.1`-`18.3`, `I6`): Light, Dark, Light high contrast, Dark
  high contrast, Sand, Slate, Forest, Ocean, Plum and Ember, each a
  `[data-theme]` block redefining all four tokens and its own `color-scheme`, with
  the system's setting as the default and the choice remembered; every block's
  four declared pairs clear 4.5:1 (text) and 3:1 (non-text).
- `state.Heartbeat`: the writer `R-OG-16.4` was missing, beating once per
  `HEARTBEAT_SECONDS` on its own connection while a step attempt runs.
- Six test modules: `test_orchestration_choices`, `test_orchestration_heartbeat`,
  `test_web_choices`, `test_web_launch`, `test_web_themes` and `test_web_limbs`,
  each with its paired plant; `tests/support/contracts.py` gains the theme, launch
  and agent sets as independent literals (`RD-279`).

- The orchestrator console of `spec/orchestrator_gui.md`, whose `R-OG-*` clauses
  amend `spec/acpgen_and_monitor.spec` Part D, delivered in phase `dev` of run
  `b4123a8825d5`: seven documents served
  from one template (`/`, `/runs/{id}`, `/questions`, `/profiles`,
  `/profiles/{id}`, `/providers`, `/ollama`), fourteen read routes behind one
  read-only opener, an auto-refresh toggle that polls once a second while it is
  pressed, and a live region written on state changes only.
- `orchestration/web/views_json.py`: every served projection, JSON and escaped
  HTML, from a received opener and never from one it opens itself.
- `orchestration/bridge.py`: the host-side write service — one `Store` per
  mutation under the run's own lock, the single-use token minted under that lock
  and spent inside the transaction that carries a run-control mutation and its
  audit row (so a failure rolls all three back), rotation with a
  lock-free dry run and `O_EXCL` archives, and flow launch with the clause's own
  argv, `cwd`, `DEVNULL` and minimal environment.
- `orchestration/web/client.py`: the connector, which connects and never mints,
  holds or spends a token.
- Three mutating rows (`POST /api/runs/{id}/control`, `POST /api/transcripts/
  rotate`, `POST /api/flows`), each refused without an explicit confirmation and
  each answering `503` with one sanitised `Error: ` line when the service is
  absent.
- Five `not in this build` rows naming `R-OG-12.4`, `12.5`, `12.6`, `13.3` and
  `13.4`, and the `R-OG-14.5` row for the deferred container limb.
- `views.run_state()`: the state word and the current step decided once, so the
  page and the console verb cannot disagree.

### Changed

- Theme tokens (`R-OG-34.3`): seven tokens (`--ink`, `--paper`, `--rule`, `--accent`,
  `--focus`, `--meter-fill`, `--meter-track`), defined once in each theme block; the
  `:root` and light blocks are one block. Measured on the ten themes, every pair already
  reached WCAG 2.2 AA, so no colour changed.
- The Providers card's version is the CLI's own `--version`, not a seeded value
  (`R-OG-36.4`); the usage sidecar is `READING_VERSION` 2 (a v2.7.0 reading is not read).
- The model list of the Ollama card is the one Ollama reports; while it does not answer,
  the recorded rows stay visible, disabled, and say so (`R-OG-35.3`).

- The release version comes from the first row of the version table of
  `spec/orchestrator_gui.md` and its French mirror, no longer from
  `old_spec/acpgen_and_monitor.spec` (`R-OG-25`); the blob pin binds the pair.
- Text is UTF-8 at every boundary, and the ASCII fold of `R-A-24` is withdrawn
  (`R-OG-30`, `S1-58`); unsafe characters show as `?`, widths are per code point.
- Times on the pages are shown in the viewer's system zone through one formatter, and
  stored values stay UTC (`R-OG-27`).
- The readable transcript has no placeholder line; each tool call is one line that
  follows its status, and repeated lines are counted (`R-OG-28`).
- The launch window no longer suppresses delivery by default (`R-OG-11.3` amended by `R-OG-29`).
- The roles of `agents/` are twelve: `ux_analyst` and `ui_designer` replace the
  single `product_designer` (`R-OG-33`).

### Removed

- `agents/product_designer.md`, replaced by `agents/ux_analyst.md` and `agents/ui_designer.md` (`R-OG-33.1`).
- The ASCII fold of `R-A-24` (`S1-58`).
- The `Version` row of `old_spec/acpgen_and_monitor.spec`; the authority moved to `spec/orchestrator_gui.md` (`S1-57`).

- The rule that forbade agents to connect to Oracle, run live queries or handle
  database credentials (`AGENTS.md`, `README.md`, the tester and DBA profiles):
  the Oracle generator is out of scope.

### Fixed

- `tools/shoot.py` renders the console's pages to PNG at the five reference widths with the host's Chrome or Edge; `docs/design/brief.md`, `docs/design/journeys.json` and `tests/test_web_journeys.py` give the UX and UI roles a visual brief and a task budget (`R-OG-38`), and their profiles now require the brief to be read and the render to be looked at.
- The usage parser read a wording the Claude CLI does not print, so no gauge was drawn on
  this host (`R-OG-36.1`). A percentage over 100 is now shown as text instead of being
  dropped (`R-OG-36.2`).
- A selectable model requires a live answer from Ollama; a recorded model cannot be
  selected for a run while Ollama is closed (`R-OG-13.4`).
- The console stops, without spending a retry, when an agent reports a usage limit ("You've hit your 5-hour limit"), and names the reset time. It used to retry about every two seconds until the retry budget was gone. A usage-limit notice also no longer overwrites the run's plan file, which had forced later plan-review turns to rebuild the plan.
- The plan and plan-review prompts cost less: the review reads the recorded plan and its "Reconnaissance" section instead of exploring again, exploration subagents run on a light model (`haiku` for claude, `glm-4.7-flash` for vibe), a `dev` run consults only the roles the request touches (`AGENTS.md`, "Cost in `dev`"), an accepted plan is updated rather than redone, and a `claude` step is told up front that `ExitPlanMode` and `AskUserQuestion` do not exist.
- A `claude` step that spawns background subagents no longer fails with "did not return a structured result": the console takes the last result of the stream when an earlier one carries no verdict.
- The launch window no longer reports "The launch could not act: ok": the server now forwards the `run` and `phase` of the launch reply. The approval step reads "decision, no agent" instead of "not recorded".
- The eleven defects the `v2.6.0` review returned are closed (`F1`…`F11`), each
  with the row that reproduces it: the served launch refuses a posted model
  outside the agent's measured catalogue with `400` naming it (`R-OG-20.5`); the
  catalogue's listing child resolves to an absolute executable, records its exit
  status and never overwrites a measurement with a failed child's output
  (`R-A-62`); `git check-ref-format --branch` runs as `R-A-61` names it, the four
  branch-name shapes git refuses are refused before any child, and the concurrency
  limb is two real creations; every provider-card verb now has an acceptance row
  through the write service (`tests/test_web_provider_verbs.py`, eighteen rows);
  the per-provider record of the three usage forms is measured and published; the
  `v2.5.0` note and release record are restored byte for byte and this release's
  counts live in its own carriers; the floor is stated as `Ran 1959`, last measured
  at `v2.5.0`, with this release's verdict owed rather than borrowed; the control
  census is one function its plants run through, and its declared verb table is
  compared with the route table both ways; the catalogue kind is checked against a
  closed set on the read and the write path; and a row asserts both out-of-scope
  role profiles are unchanged.
- The questions block prints printable UTF-8 instead of `?` on every accent, and
  still masks the characters that can reorder a row (`R-A-24`, `S1-54`); its width
  is measured in display columns, its closing pair is the clause's two lines of 59
  and 38, an ordinal outside `1..999` prints `-`, and a label carrying the marker's
  own text prints it once. `python -m orchestration questions` and the interactive
  prompt write the block as UTF-8 themselves, so a `cp1252` console no longer
  raises on the first accent.
- The Providers page's controls act (`R-OG-22.1`, `R-OG-22.2`) and the pages fit
  (`R-OG-22.3`); the usage read runs on every load (`R-OG-17.1`, `S1-50`); a stop
  never stays pending (`R-OG-16.5`, `S1-55`); the seven provider cards are always
  listed (`R-OG-12.8`); each model field is a combo box over a measured catalogue
  (`R-OG-20.5`); any role carries its own pair (`R-OG-20.6`, `R-OG-20.7`).
- The four increments the validation of `v2.5.0` returned are closed **without a
  product-code change**: its six blocking findings, `VF-1`…`VF-6`, are closed in
  eleven test rows, in the task note and in the release record — the two documents
  the findings block. The launched child's environment is compared
  with **set equality** instead of `⊆`, so an allowlisted name `_environment()`
  stops copying reddens that row instead of passing in silence (`VF-1`); the
  authority's own module-list pair is re-read from the committed text — 24 module
  lines, 7 of them under `orchestration/web/` and 17 outside — and the register's
  twenty-one finding ids are held equal in the register, the task note and the
  release record (`VF-2`, `VF-3`); every model's size and quantization cell is
  asserted against the seeded host state (`VF-4`); and the component inventory
  records the two missing `I2b` components, `usage-estimate` and
  `disabled-control`, with `COMPONENT_NAMES` at thirty-nine (`VF-5`). Eleven test
  rows were added — `tests/test_carrier_figures.py` 16 → 23,
  `tests/test_design_checklist.py` 47 → 49, `tests/test_web_providers.py` 30 → 32
  — and the floor `tests/test_v250_floor.py` asserts rose from 1930 to 1941 in
  the same commit. Source: `spec/orchestrator_gui.md`, the working specification
  of the orchestrator web interface whose `R-OG-*` clauses land in this release.
- The launch surface has its design record (`VF-6`):
  `docs/design/as-built/launch-surface.md` states what `GET /launch` and the
  eleven-option theme picker do, from a measurement table of commands run in this
  worktree and with no fence;
  `docs/design/orchestrator-console.md` gains the eighth wireframe, `/launch`,
  with its own page row; `docs/design/interaction-guidelines.md` §6.1 quotes the
  five sentences of a web action's error tone in both directions; and the two
  indexes name the new page, so `AS_BUILT_PAGES` is nine.
- The review's four returned defects are closed in the same branch (`RV-1`…`RV-4`),
  still without a product-code change: the model list's size and quantization are
  compared with the seeded pair in `tests/support/contracts.py` instead of with the
  card that renders them, so a card stating the quantization in the size column
  reddens (`RV-1`); the eight drawings of `docs/design/orchestrator-console.md` are
  held to a declared tuple and resolved against the route table, and the nine rows
  of `docs/design/as-built/index.md` to `AS_BUILT_PAGES`, so a deleted wireframe or
  index row reddens (`RV-2`); the task note's and this record's discover figure is
  regenerated by `GateFigureTests` against `contracts.SUITE_FLOOR` (`RV-3`); and
  the floor module states the twelve tests its named landing added rather than ten
  (`RV-4`). Twelve test rows were added — `tests/test_web_providers.py` 32 → 34,
  `tests/test_carrier_figures.py` 23 → 27, `tests/test_design_checklist.py`
  49 → 52, `tests/test_design_asbuilt.py` 28 → 31 — and the floor rose from 1941
  to 1953 in the same commit.
- The second review's two carrier defects are closed, still without a
  product-code change (`RV-5`, `RV-6`): the task note's 3.11.16 census table
  stated four readings its modules had already lost — 23 / 28 / 49 / 32 where the
  modules carry 27 / 31 / 52 / 34 at `a0b55f8` — and no row regenerated it, so
  `tests/test_carrier_figures.CensusTableFigureTests` now parses every
  `` | `test_x` | N OK | `` row and compares it with the module's own `def test_`
  census, which reddens on the tester's `999 OK` plant; the four rows are
  corrected and name the value each held at `72b1cb0`; and the two sentences the
  tree contradicted (the note's "no other word of that module changed" and its
  `FLOOR = 1953` quote) now state the `9 +/7 −` over three hunks and the pair
  `FLOOR = contracts.SUITE_FLOOR` beside `self.assertEqual(FLOOR, 1955, …)`, both
  named by declaration rather than by line (`RV-9`). Two test rows were added —
  `tests/test_carrier_figures.py` 27 → 29 —
  and the floor rose from 1953 to **1955** in the same commit, with both
  documents' highest `Ran` reading held to it. Source: `spec/orchestrator_gui.md`,
  the working specification of the orchestrator web interface whose `R-OG-*`
  clauses land in this release.
- The second validation's three carrier defects are closed, still without a
  product-code change (`RV-7`, `RV-8`, `RV-9`): the pre-correction census
  readings are the `72b1cb0` figures and `27 / 31 / 52 / 34` the `a0b55f8` ones,
  named in all ten sites; the floor is cited by its declarations
  (`FLOOR = contracts.SUITE_FLOOR` beside `self.assertEqual(FLOOR, 1959, …)`) in
  the six sites that had cited `:54`/`:84`, and `FloorCitationTests` reads both
  back from `tests/test_v250_floor.py` and plants `RV-6`'s stale quote;
  `CitationAnchorTests` resolves every `module.py:NN` anchor the note, this
  record, the register and this file state against the module it names; and the
  three contradicted sentences now say two samples, name the note's own `RV-4`
  row rather than a register row that never carried that sentence, and describe
  what the census table does. Four test rows were added —
  `tests/test_carrier_figures.py` 29 → 33 — and the floor rose from 1955 to
  **1959** in the same commit.
- The close-out review's four returned defects are closed in the documents, with
  no product-code change and no test row added (`RV-10`…`RV-13`, phase `dev`):
  the census paragraph states `test_carrier_figures` 29 at `3e0beb8` — the `ast`
  census the runner collects, not the 31 `grep -c` prints over two lines that
  mention `def test_` in prose — and this landing's 33 beside it; the sentence
  that said the six failure rows carry no `BLK-` id now states what they carry,
  a reading beside the `RS-` id that owns the cause and a `BLK-` id too where
  the cause is a limb this host cannot measure, which three POSIX mode rows are;
  the collecting command named in the task note and the run register is that
  `ast` census (`RV-12`); and the two statements the landing itself falsified are
  dated and corrected — the `grep` that "answers nothing" answers three lines
  inside `tests/test_carrier_figures.py`'s own docstrings from `dbe9226` on, and
  the register no longer describes a transcript as dropped that the note keeps
  and verifies (`RV-13`). The floor stays **1959**, and the class's two remaining
  limits are carried as `RS-364` and `RS-366`.
- The fifth review's one returned defect is closed in the task note alone
  (`RV-14`, phase `dev`): the closing paragraph said the landing that closed the
  fourth review *opened* the two reservation rows `RS-364` and `RS-366`, where
  the note's own reservation table, the register's §3p (`RD-422`, `RD-423`) and
  `RD-427` all place the opening with that review and the carriage with this
  landing. The word is corrected to **carries**, the register's own wording; no
  other sentence, figure, set or row moved, no test row was added, so the floor
  stays **1959**, and the authority blob is unchanged at `2d27b805…f192` / 4702
  with `pins.verdict()` = `pinned` at pin `9d3c7fb`.
- The run page's step table declares one header per cell (`I4b`, `RF-14`): the
  `data-choice-for` column that names each attempt's pair now sits under
  `Agent and model`, so six cells stand under six `<th scope="col">` headers
  instead of five, and `tests/test_web_pages.py` asserts header/cell parity on
  every served table, reddens when the header is struck, and resolves every
  `<label for>` to a control identifier (`RF-19`, `RS-308`, `RS-310`).
- The release record's verification table regenerates (`I7`, `RF-12`): the
  specification gate row read 45/12 where the tree collects 44/11, and no row of
  `tests/test_carrier_figures.py` re-read them. That module now parses
  `docs/releases/v2.5.0.md`'s verification table and compares every module count
  with what the runner collects, so a changed digit reddens it (`RS-309`).
- The task note's `I1` rows state what their commands print (`RF-13`, `RF-18`):
  `Ran 69` for the runtime and server modules, and one production `.heartbeat(`
  line at `orchestration/state.py:1279` with its `with Heartbeat(...)` caller at
  `orchestration/__main__.py:562`.
- The request document and its mirror name the amendment set the run actually
  wrote (`RF-16`): the `v2.5.0` row reads `S1-42` to `S1-48` in three writes in
  both languages, and `tests/test_carrier_figures.py` holds the row to
  `contracts.LAST_S1_ITEM` (`RS-312`).
- One command serves the page and its actions without leaving a thread behind
  (`R-OG-16`, `I1`): `main()` stops and joins the page's write service in a
  `finally`, a `ServiceThread` that never bound removes no endpoint byte - so a
  console refused at the bind no longer deletes the incumbent's socket - and
  `start()` settles the bind outcome before it returns, so a page is never served
  while the refusal is still being written.
- The authority's list figure, corrected where it is stated twice: the web surface
  adds seven modules, not nine (`S1-48`, `RF-10`), with the regeneration command
  beside each statement.
- The two served controls the second `v2.6.0` review found dead (`F12`, `F13`, phase
  `dev`): the launch page's Branch field now reaches the service — the tier
  forwards `branch` on the launch row at `orchestration/web/server.py:1946-1947`, so a
  name typed in the window creates the run `--branch` creates (`R-OG-21.1`) — and
  the "Refresh models" reply carries the measured `catalogue` and the `kind` it
  belongs to (`orchestration/web/server.py:1971-1972`), so the click fills that step's
  model list and its reading time instead of blanking both (`R-OG-20.5`). Rows:
  `tests/test_orchestration_task_branch.py` (the request the tier sends, its
  no-branch control, the sentence the window shows and the service's own answer)
  and `tests/test_web_launch.py:574` (the reply's list and time). Source:
  `spec/orchestrator_gui.md`, the working specification whose `R-OG-*` clauses land
  in this release.
- A catalogue read that fails no longer erases a measurement (`F14`, `R-A-62`,
  phase `dev`): `bridge.listing_reading` answers `(models, exit_status, outcome)`
  with seven outcomes — `LISTING_NO_COMMAND`, `LISTING_UNRESOLVED`,
  `LISTING_FAILED`, `LISTING_TIMEOUT`, `LISTING_EMPTY`, `LISTING_STATUS` and
  `LISTING_ANSWERED` — and
  `bridge.agent_catalogue` keeps the stored catalogue with its reading time
  (`orchestration/bridge.py:1606`, built by `_kept_catalogue` at `:1627`), so a child that never
  answered, an absent executable, a non-zero status and an answer naming no model
  all leave the previous list standing and record why, writing no byte. An agent whose listing genuinely names no
  model cannot erase a previous reading either (`RS-461`, `RD-526`). Rows:
  `tests/test_web_launch.ListingChildTests`, four of them, one per failure shape.
- A client that cannot run a role on another model has that role disabled with its
  reason, and the command line refuses the pair (`F15`, `R-OG-20.7`, phase `dev`):
  `state.ROLE_PAIR_CAPABLE` (`orchestration/state.py:97`) names the one proxy this
  tree measures — a client whose own command line selects a model —
  `state.role_pair_refusal()` (`:104`) states the reason,
  `resolve_role_choices` refuses the pair rather than ignoring it, and the launch
  form renders that client's option and the role's model field disabled beside one
  sentence. Rows: `tests/test_web_launch.RoleSectionTests`
  (`test_a_client_that_cannot_receive_a_pair_has_the_role_disabled`) and
  `tests/test_orchestration_choices.RoleChoiceTests` (the predicate and one error
  line through `main()`). The pairing stays **conveyed, not enforced** (`RS-382`),
  and no vendor was verified per installed client (`RS-462`).
- Every child of the tier is spawned by its resolved absolute path, and `git`
  receives a closed environment (`F16`, `R-A-62`, plan `W4`, phase `dev`): one
  resolver, `bridge.spawnable_executable` (`orchestration/bridge.py:1480`), names
  an executable this build may run for the usage probe, the model verbs and
  `delivery`'s `git`; an unresolvable child is refused in one sentence with no
  spawn, and a file named like a client sitting in the operator's own checkout is
  no longer executed on a confirm-free page load. `git` gets the console's
  allowlist plus `GIT_TERMINAL_PROMPT=0` (`orchestration/delivery.py:66`), so an
  inherited `GIT_AUTHOR_*`, `GIT_SSH_COMMAND` or credential helper is not handed to
  it (`RS-463`). Rows: `tests/test_web_usage.ProbeEnvironmentTests` (three),
  `ProviderActionTests.test_an_unresolvable_cli_is_refused_before_any_spawn`, and
  `tests/test_orchestration_task_branch.GitChildTests` (three).
- One literal names each provider's executable (`F18`, `R-OG-12.8`, phase `dev`):
  `views_json.PROVIDER_EXECUTABLES` (`orchestration/web/views_json.py:205`) is the
  one list, `PROVIDER_CLI_NAMES` and `PROVIDER_ALIASES` derive from it, and
  `bridge`'s status and model command tables take `argv[0]` from it, so the Google
  card detects `agy` and its "Test" spawns `agy` instead of `antigravity` — an
  executable no vendor ships. Row:
  `tests/test_web_usage.ClosedSetTests.test_the_three_tables_name_one_executable_per_client`,
  one executable per client in both directions.
- Two carrier claims the tree denied are corrected, and ten rows that could not
  redden now can (`F19`, `F20`, plan `W10` and §9 rows 3–5, phase `dev`): the task
  note states the invocation `test_orchestration_delivery` passes under
  (`python3 -m unittest tests.test_orchestration_delivery`, eleven tests, `OK`) and
  that it fails as a bare module, so `RS-395` stays open; the release document
  attributes `R-OG-20.7` to `tests/test_orchestration_choices.py` and
  `tests/test_web_launch.py`'s `RoleSectionTests` rather than to `test_web_choices`;
  and the ten rows each run the shipped function on a plant handed to it — the
  allowlist control, the out-of-scope profile control at one path and two
  revisions, the census row that now reads the verdict word, the picker row's two
  declared halves, the card change on the projection and on the rendered sentence,
  the one scroll scan, the behaviour-first permission row, the per-document
  citation anchor and the four `secret_shapes` plants (`tests/test_web_controls.py`,
  `tests/test_release_docs.py:325`, `tests/test_carrier_figures.py:807`,
  `tests/test_web_launch.py:505`, `tests/test_web_provider_verbs.py`,
  `tests/test_web_hygiene.py`, `tests/test_web_providers.py:60`). The seven-row
  usage-form table is regenerated from `bridge`'s own tables by
  `tests/test_carrier_figures.UsageFormTableTests`, one row per card in the card
  order (`RD-531`).

- The three defects the third `v2.6.0` review found (`F21`…`F23`, phase `dev`): the
  model list, its reading time and "Refresh models" of every step named the form's
  **first** agent rather than the agent that step shows, so a step set to another
  agent was filled with the wrong catalogue (`views_json.step_agent`, one
  resolution per step at `orchestration/web/server.py:816`, and `retargetCatalogue`
  in `orchestration/web/assets/app.js:557`); a listing child that never answered,
  one that could not be started and one that answered no model all took the
  "answered no model" sentence, so a timeout said the agent had answered
  (`orchestration/bridge.py:1404-1425` names the seven outcomes and `:1599-1606`
  gives each its own sentence); and rows that certified fixes without being able to
  redden — the shipped resolver behind a module-wide patch, the as-built record's
  figures, the console's own branch call and this release's four anchor counts
  (`F22`, `RS-481`). Rows: `tests/test_web_launch.py` `CatalogueTests` and
  `ListingChildTests`, `tests/test_web_usage.ShippedResolverTests`,
  `tests/test_orchestration_task_branch.ConsoleWiringTests`,
  `tests/test_design_asbuilt.FigureClaimTests`,
  `tests/test_carrier_figures.AttributionTests` and `AnchorCountTests`. Source:
  `spec/orchestrator_gui.md`, `run-054582fed0fe-review-3.md`.
- The two limbs of `R-OG-17.1` that were proved by their parts only: the read a page
  load starts is the reading the page renders (`tests/test_web_usage.JoinedRenderTests`)
  and no timer fires (`tests/test_web_usage.NoTimerTests`, with a planted
  `setInterval` reddening the same scan).
- The three defects the fourth `v2.6.0` review found (`F24`…`F26`, phase `dev`):
  "Apply to all five steps" wrote an agent into four pickers from a script, which
  fires no `change`, so those steps kept the previous agent's model list, reading
  time and Refresh - the wrong-catalogue state `F21` had removed, reached by the
  one control that changes an agent without the picker (`reloadCatalogue` in
  `orchestration/web/assets/app.js:299`, called from `applyToAll` at `:308`); the
  run register restated the plan's promised tally of the operator's decisions
  rather than the one the carriers state
  (`docs/tasks/run-054582fed0fe-decisions.md:621`); and the attribution row that
  closed `F19` scanned a line for the word "never", so the defect it certifies
  passed beside the same line's denial (`tests/test_carrier_figures.py:914`,
  `:950`). Rows: `tests/test_web_launch.py`
  `ApplyToAllTests.test_the_default_reloads_each_step_s_own_catalogue` - which
  reads the default's own body - and
  `tests/test_carrier_figures.DecisionTallyTests` and `AttributionTests`, whose
  plants restore the plan's tally and the historical attribution with its denial
  intact. Source: `spec/orchestrator_gui.md`, `run-054582fed0fe-review-4.md`.

### Changed

- The design corpus moved with the build (`F17`, plan `W5`…`W7`, phase `dev`):
  `docs/design/as-built/launch-surface.md` is re-measured against this release —
  `render_launch_page` at `orchestration/web/server.py:744`, the picker group at
  `:854`, the phase select at `:908` and the answer node at `:935`, where the record
  carried `:670`, `:722`, `:744` and `:767`, and its served half now prints
  `Ran 83` for `python3 -m unittest tests.test_web_launch tests.test_web_controls`;
  every figure of that record is read back from the tree by
  `tests/test_design_asbuilt.FigureClaimTests`, which reddens on a moved line or a
  count the runner does not collect (`F22`);
  `docs/design/component-inventory.md` gains the run page's `role-pairs` table and
  the closed "Models per role" section as two component rows, 40 → **42**, with
  `COMPONENT_NAMES` (`tests/test_design_checklist.py:155`) 40 → **42**; and
  `docs/design/interaction-guidelines.md`'s focus and target sentences now name
  `summary`, the control of that section (`R-OG-20.6`). The five `app.js` line
  numbers §6.1 still quotes for the web-action sentences are carried as `RS-464`
  (`RD-529`). Source: `spec/orchestrator_gui.md`, the working specification whose
  `R-OG-*` clauses land in this release.
- Release version `v2.6.0` (`S1-49`); the web component's working specification asks for
  a model combo box fed by each agent's catalogue, an optional model per role, and
  a task branch created before the first step of every new request.
- The product designer profile asks for runnable, measured results, starts from the
  existing design baseline, sizes the deliverables to the change, and rejects
  generic-looking interfaces.
- The tester profile requires a census of every interface control, a paired plant, and no
  dead control before an interface is approved.
- The team lead resolves by itself every operator decision that carries a recommended option
  from the architect, the ITSO, the product designer or the spec_specialist, and records a
  defect when one reaches the operator anyway.
- Release version `v2.5.0`; the working specification of the web interface asks
  for working actions, usage readings and ten themes (`S1-40`), then run phases,
  readable transcripts, the run plan and a launch window with a model per phase.
- The run page reads as a story (`I3`, `R-OG-19`): its steps in the console's own
  order with attempt count and a duration that says `not finished` rather than
  `0`, the current step marked in text, a page per step carrying the transcript
  of that action only - the agent's chunks joined into one paragraph, a tool call
  on one line with its outcome and an expandable detail, thoughts collapsed,
  errors highlighted and no raw JSON - the run's plan rendered from
  `docs/plans/run-<RUN_ID>-plan.md` as a document, and the live tail appending a
  record without a reload. `orchestration/web/document.py` is the one renderer:
  it imports `html` and nothing else, emits no link and no inline style, and a
  planted tag in a plan or a transcript arrives as text (`S1-47`).
- The specification gate's reading at the re-pinned blob: the authority moved from
  `6020f2fd…eed9`/4674 to `2d27b805…f192`/4702 at `9d3c7fb`, the pin moved in its
  own commit, and the ITSO verdict at that blob is owed, never carried over
  (`S1-48`, `RS-275`).
- The provider cards' usage half and their controls (`I2a`/`I2b`, `R-OG-17`,
  `R-OG-12.4`-`12.6`, `R-OG-13.3`-`13.5`): a reading is taken from the provider's
  own CLI status command first, from the data the CLI keeps on this machine next
  and from a loopback-only documented interface last, written owner-only under
  `<root>/usage/<provider>.json` and masked at read. Each card renders its
  windows with a native `<meter>`, its source and the time of the reading, states
  an exhausted window's refusal date, and states the hub's own estimate where the
  provider publishes no percentage. "Read usage" and "Test" act on a confirmed
  click, Measure, Download and Uninstall act once against the local model
  interface on `127.0.0.1:11434`, and the five `not in this build` rows of
  v2.4.0 are retired: a control the write service cannot reach renders disabled
  with its reason instead (`S1-46`).
- The planning steps receive what earlier runs were refused for in `review` and
  `validate` (`R-A-57`).
- A `dev` run no longer loops on a refused check: the third `review` or `validate`
  refusal in a row is accepted and recorded as a reservation (`R-A-56`).

- The served tier's `ROUTE_TABLE` is a pattern table: placeholders compile once
  into anchored segment classes, the path is never percent-decoded, a known path
  with a foreign method answers `405` with its own `Allow`, and the process log
  records the matched route template rather than the request target.
- The read tier's connection is private, so `R-OG-14.4`'s public set is the ten
  names plus `lock`, `recover`, `write` and `close`.
- `state.py` gains `audit()`, `consume_token_in_transaction()` and
  `token_prefix()`: the audit row joins the caller's transaction and the token
  spend is no longer opened by a second nested transaction.
- Every response the tier writes carries the five headers, including the
  library's own `send_error` statuses, a request line that carries no
  version — or the retired `HTTP/0.9`, which parses the same way — is answered
  `400` with the same five headers instead of the library's bare body, a request
  line whose header block the library refuses is answered `431` the same way, and
  every request line the tier receives gets exactly one response. Source:
  `spec/orchestrator_gui.md`, phase `dev` of run
  `b4123a8825d5`, which amends `spec/acpgen_and_monitor.spec` Part D.
- Release version `v2.4.0`; `spec/orchestrator_gui.md` and its French
  version carry every `R-OG-*` clause and are the working specification of the
  web interface (`S1-37`).
- Release version `v2.3.2` (`S1-36`).
- A run split into increments no longer completes after the first one: the
  console goes back to `implement` while `validate` lists increments still to
  deliver (`R-A-55`).
- The orchestration console writes the plan of each run to
  `docs/plans/run-<RUN_ID>-plan.md` after the `plan` and `plan-review` steps and
  commits that file alone on the task branch (`R-A-54`).
- The orchestrator web component specification is now Part D of
  `old_spec/acpgen_and_monitor.spec` (`S1-32`), with the same `R-OG-*` ids and
  the same standing (draft, not in force). The separate component file under
  `spec/` is removed; its two readable mirrors point to Part D.
- Every file of `spec/` except `orchestrator_gui.*` moved to `old_spec/`
  (source: operator request), contents unchanged. The release authority is
  still in force, now read from `old_spec/acpgen_and_monitor.spec`.

- **Nothing blocks in a `dev` run** (source: operator decision;
  `spec/acpgen_and_monitor.spec` `S1-29`): open decisions and findings, security
  included, are recorded as reservations in `docs/tasks/run-<RUN_ID>-decisions.md`
  and stop neither a step nor a delivery. `prod` is unchanged.
- `spec/orchestrator_gui.spec` is restored as v2.0, a draft not in force, rewritten
  from `spec/orchestrator_gui.fr.md` (source: operator request): flow launch, AI
  providers, local Ollama model and open points. `AGENTS.md` names its owners.
- `orchestration start --max-retries` defaults to **50** instead of 3 (source:
  operator request; `spec/acpgen_and_monitor.spec` `S1-28`).
- **The v2.4.0 carriers describe the tree they ship on, not the one before the merge** (source:
  `spec/orchestrator_gui.md`, phase `dev` of run `b4123a8825d5`): the console merged
  `task/dev-force-continue` into the task branch (`e669edf`, `S1-38`, `R-A-56`), which moved the
  release authority to `950124c7…86e2` / **4589** lines — re-pinned in `b338210`, so
  `pins.verdict()` reads `pinned` — and added four items. The task note, the release document and
  the run's register now state the merged tree: `Ran 2016 tests`, `OK (skipped=11)`, exit 0 in three
  full discovers at this tree, and
  `0` trees, `0` files and `0` bytes left under `build/tmp/console-fixtures` after the run, with
  `2012 + 4 = 2016` accounted for by `test_orchestration_dev_force`. Each earlier round keeps the
  figure it measured at its own commit. No increment moves, no clause changes bucket, and the
  eight verification modules stay at 320 items (`RD-249`…`RD-253`); the ITSO verdict is owed at
  the new authority blob (`RS-234`).

### Fixed

- **The console's store precondition now refuses an abandoned sidecar and a forged
  store before any open, one predicate over three tiers** (source:
  `spec/orchestrator_gui.md` `R-OG-4.7`, `R-OG-4.10` and `R-OG-14.1`, phase `dev` of
  run `b4123a8825d5`): a root carrying a non-empty `-journal`, `-wal` or `-shm`
  sidecar, or carrying a `runs` table that is not the console's own column set, is
  refused instead of opened, so no tier writes the 32 768-byte wal-index a stale
  `-wal` used to provoke and a one-statement forgery stays at 8 192 bytes and one
  table instead of being initialised. `gate.measure` applies the same predicate as
  the opener and the write service, so a stamped, forged, WAL or stale-`-wal` root is
  refused before the bind rather than answered `503` per read (`RD-147`, `RD-148`,
  `RD-151`, `RG-16`…`RG-22`).
- **The console's inbound-body deadline now bounds a peer that keeps sending, and a
  body it did not read is no longer forwarded** (source: `spec/orchestrator_gui.md`
  `R-OG-4.7`…`R-OG-4.12`, phase `dev` of run `b4123a8825d5`): the remaining budget is
  recomputed before **every** socket read, one `read1` per pass, so a drip of one byte
  per interval can no longer hold the single serving thread — measured 1.47 s for a
  concurrent `GET /` where it was 9.13 s, and 5.0 s with the pre-fix per-call read
  planted back. A mutating row whose declared body outlives the budget answers `400`
  with its sentence and hands the service nothing, instead of forwarding `{}` (which
  flipped `confirm` to `false` and dropped `max_bytes`), and the declared remainder is
  consumed under a separate fixed close allowance so the answer survives the close — kept
  to 1.7 s, lost from 1.8 s — rather than being lost to a reset. A buffer the timeout spent
  is reopened, since this host refuses further reads on it (`RG-23`, `RG-24`, `RG-31`).
- **A residual `-shm` is named for what it is: derived, disposable state, not an
  unfinished transaction** (source: `spec/orchestrator_gui.md` `R-OG-4.9`, phase `dev`
  of run `b4123a8825d5`): the three sidecars now carry one cause each —
  `hot-journal` for `-journal`, `unfinished-wal` for `-wal` and `stale-wal-index` for
  `-shm` — at the gate, the read-only opener and the write service, so a healthy store
  beside a lone 32 768-byte wal-index is no longer reported as carrying a journal it
  cannot hold. The refusal itself is unchanged and stays the operator's to re-take
  (`RG-25`, `RG-28`).
- **The host-side write service could initialise the console state it was asked to
  change** (source: `spec/orchestrator_gui.md` `R-OG-14.2` and `R-OG-14.1`, phase `dev`
  of run `b4123a8825d5`): `bridge.rotate` and `bridge.run_control` opened a writable
  `Store` before deciding anything, and `Store.__init__` creates the directory,
  `state.sqlite3` and the schema - so a **dry run** wrote a file and a mistyped
  `--root` created a fresh console state instead of refusing. The service now refuses
  a root whose store is absent, zero bytes, junk, a directory, a symlink or foreign
  before opening a store or binding its endpoint, and the precondition reads the
  console's `application_id` rather than testing that the file exists, so a zero-byte
  or foreign `state.sqlite3` is refused instead of re-initialised; the new protocol
  code `no_state` is answered `503` by the served tier.
- **A confirmed rotation could truncate a transcript without being asked to**
  (source: `spec/orchestrator_gui.md` `R-OG-14.2`, phase `dev` of run
  `b4123a8825d5`): `bridge.rotate` defaulted `dry_run` to `False`, so
  `POST /api/transcripts/rotate` with `confirm` and no `dry_run` emptied every
  oversized transcript. The dry run is now the default: a call that omits the
  field moves no byte, writes no archive and reports `dry_run: true`, and a
  `dry_run` that is not a boolean is a `bad_request` rather than a truthiness
  guess.
- **The rotate row now accepts the query shape its clause declares**
  (`R-OG-5.7`): `POST /api/transcripts/rotate?max_bytes=&dry_run=` reaches the
  service instead of declining, the JSON body stays admitted for the page's own
  call, and a request naming neither leaves the service's default — the dry run —
  in force.
- **Two assertions that had been narrowed measure their subject again**: the
  route-table check asserts the closed set of `R-OG-10.6` — 23 read rows and 26
  rows in all — instead of a floor of 14 over 23 rows, and the served pages'
  markup scan is broader again: `style=` verbatim, an identity of exactly one
  `<script` (the same-origin `app.js` element `R-OG-4.6` requires) and no inline
  `<script>`, in place of the narrowed `<script>alert` and ` style=` literals.
- **Delivery could leave a run's commits behind** (source: operator report;
  `spec/acpgen_and_monitor.spec` §11.1, `S1-31`): it merged `origin/<branch>`, so
  unpushed commits were neither merged nor released, yet the run read as
  delivered. The local task branch is now pushed, then merged.
- **The console no longer waits on stdin** (source: operator request;
  `spec/acpgen_and_monitor.spec` `R-A-20`, §18, `S1-28`): `orchestration start`
  prints open operator decisions and exits 1 unless `--stdin` is given on a
  terminal; the `--no-stdin` flag is removed; `create` no longer asks whether to resume; the `acpgen` application
  step and delivery's `git` calls get no stdin. See
  `docs/tasks/console-never-waits-stdin.md`.
- **The suite's own console fixture could fail a full discover under load, and three
  failure sentences named the wrong cause** (source: `spec/orchestrator_gui.md`, phase
  `dev` of run `b4123a8825d5`, `RG-41`…`RG-44`): `tests/support/web_fixtures.connect`
  retries a refused store open three times and re-raises the last failure with the path,
  the interpreter and whether the file and its directory exist at that instant, so the
  red that two of six full discovers produced at `35567bb` no longer fails the run and an
  occurrence the retry does not absorb names itself (`RD-194`). The two stalled-body
  items' failure messages branch on what the client read — the reset, the tail landing
  inside the one-second budget, or a plant that kept its answer — and a new item measures
  the early-tail mode at a local 0.6 s pause instead of recording that no shipped pause
  reaches it (`RD-195`, `RD-196`); an empty request line is pinned as one `400` carrying
  the five headers, which is the premise the `send_error` normalisation was chosen on
  (`RD-197`).
- **The suite's console fixture no longer keeps its roots in the directory an actor
  outside the process deletes, and it leaves nothing behind** (source:
  `spec/orchestrator_gui.md`, phase `dev` of run `b4123a8825d5`, `RG-51`, `RG-55`):
  thirteen full discovers at
  `96597d6` across three sessions gave ten green and three red, every red at
  `web_fixtures.snapshot` → `connect` with the seeded root **absent**, and a full discover
  left ~236 roots and 22 MB in the system temporary directory with no retention rule.
  `tests/support/web_fixtures.new_root` now creates every served root inside a tree this
  process owns (`build/tmp/console-fixtures/<pid>-<token>/`, untracked), a root whose
  directory disappears is seeded again before the next attempt
  (`restore_when_absent`), and the process sweeps its own tree when the interpreter exits
  (`PROCESS_ROOTS`, `sweep_process_roots`, `sweep_tree`) — a sweep that cannot reach a
  concurrent session's roots. The window item pins a literal 1.0 s floor instead of the
  0.10 s comparison a 0.101 s window satisfied (`RG-54`, `RD-215`). Measured at this code:
  five full discovers, the first two launched as a concurrent pair, `Ran 2009 tests`,
  `OK (skipped=11)`, and `0` entries left in the fixture tree (`RD-212`, `RD-216`).
- **The suite's console fixture now removes the tree it made even when a store handle is
  still open, and says so when it cannot** (source: `spec/orchestrator_gui.md`, phase `dev`
  of run `b4123a8825d5`, `RG-56`…`RG-60`): the exit sweep was conditional and silent — a
  `sqlite3` connection still holding `state.sqlite3` made `shutil.rmtree` refuse, and
  `ignore_errors=True` turned that refusal into a no-op on the **whole** tree, measured by
  the twelfth review in 2 of 7 full discovers (7 193 982 B, then 10 208 638 B). The sweep
  now closes the store handles the fixtures opened before it asks the file system to
  remove anything, retries three times, and records a tree it still could not remove with
  its entry and byte count and prints it at exit, so a residue is named instead of
  swallowed; the exit item's child leaves a live handle behind, which is the shape the
  item is the control for. A restorer that refuses no longer replaces the named store
  refusal: the restore and the open are one `try`, so the last failure is re-raised with
  `file_stat=`, `directory_stat=` and the attempts sentence (`RG-59`). The carriers state
  the run count once, as **five** for the code they measure, and the red-first row for the
  previous round's items names the plant each item has (`RG-56`, `RG-57`), and one bare
  local account name is redacted from the carriers that carried it (`RG-60`). Measured:
  five full discovers at this code, `Ran 2011 tests`, `OK (skipped=11)`, exit 0, and `0`
  trees, `0` files and `0` bytes left under `build/tmp/console-fixtures` after each of
  them (`RD-225`…`RD-230`).
- **The survivor line names a tree and not a path, and the carriers count one run set and
  one pattern** (source: `spec/orchestrator_gui.md`, phase `dev` of run `b4123a8825d5`,
  `RG-61`…`RG-66`): `web_fixtures._survivor_label` prints a tree inside the fixture tree
  relative to it and any other tree by its own directory name, so a residue left in the system
  temporary directory no longer prints the local account name, and one new item proves both
  limbs red first (`RG-64`). The carriers agree with the runs they describe: the register's
  gate section opens on the five full discovers it measured and prints the counting rule
  beside its census, the release's Limitations reads **five** and scopes its accumulation
  claim to the console roots — naming, in its own bullet, the `deliver-stale-*` family that
  still writes in that directory (`RS-230`) — and the account-name pattern is quoted with the
  placeholder `<user>_` in all three places that state its census, so the stated three
  occurrences in two files is what the command returns (`RG-61`…`RG-63`, `RG-65`). Measured:
  one full discover at this commit, `Ran 2012 tests`, `OK (skipped=11)`, exit 0, and `0`
  trees, `0` files and `0` bytes under `build/tmp/console-fixtures` after it (`RD-242`…`RD-248`).

### Added

- **The second implementation review of act A: the withdrawal is right, the
  record's cells are not** (source: `spec/acpgen_and_monitor.spec`, act A of the
  orchestrator-GUI remediation plan, `R-5`):
  `docs/plans/orchestrator-gui-remediation-act-a-review-2.md` records the
  read-only review over `5b4e5b0..e16bc7e` with two fresh independent
  contributions, the `tester`'s (`TEST-PASS` on act A's declared criteria,
  `T-01`…`T-11`) and the `itso`'s (`ITSO-WITHHELD` at blob `58cd2caf…`/3733,
  `SEC-A-24` blocking, `SEC-A-25`…`SEC-A-30`). The step reproduces every figure
  the range claims — guard set `Ran 189, OK`, full suite `Ran 1566, OK
  (skipped=11)`, the per-module census `28/12/46/28/21/54`, parity `34 == 34`,
  the six `SE-2` fields equal in all three carriers, and the withdrawal's
  byte-identical restoration of the cell at `5b4e5b0`. What blocks now was
  created by the withdrawal itself: the `SE-2` record's cells still assert the
  re-issue its own narrative says was withdrawn, in all three carriers, so the
  table alone reads as a live acceptance to `2027-02-06`; and `R-A-34`, one of
  the twelve texts act A lands, carries an own-`*Check:*` that reads false at
  this blob because the consultation record it obliges, with its `REFUSED` rows
  and its in-range table, is absent. Five record figures no longer reproduce and
  are named, and closing the blocking finding collides with two greps of a
  component spec outside act A's path set. No gate is lifted: the spec gate, the
  design gate and the ITSO verdict are owed at `58cd2caf…`/3733, act B stays
  held, and no verdict of this review carries over to any later blob.

- **The implementation review of act A, and what it withholds** (source:
  `spec/acpgen_and_monitor.spec`, act A of the orchestrator-GUI remediation
  plan, `R-5`): `docs/plans/orchestrator-gui-remediation-act-a-review.md`
  records the review over `5b4e5b0..f8572b6` with two independent contributions,
  the `tester`'s (`TEST-PASS` on act A's declared criteria, `F1`…`F7`) and the
  `itso`'s (`ITSO-WITHHELD` at blob `fd7cd8ad…`/3728, `SEC-A-01` blocking,
  `SEC-A-18`…`SEC-A-23`).

- **The authority pins the questions block's form, the register's semantics and
  the security release gate** (source: `spec/acpgen_and_monitor.spec`, act A of
  the orchestrator-GUI remediation plan, recorded as `S1-27`). One blob carries
  twelve texts: four amendments — `R-A-20`'s refusal limb (the decisions block
  prints whether or not the register write succeeds, so a stored decision is
  never a hidden one), `R-A-24`'s enumerated character fold, ordinal totality
  rule, marker immunity and two-line closing pair, `R-A-27`'s per-object
  presence read, and `R-A-32`'s token predicate — and eight mints: `R-A-34` to
  `R-A-38` in the new Part A section 21 (the consultation record and its
  `WITHHELD` default, a disclosure's preconditions, the landing gate an
  in-range advisory imposes, the bounded `audit.token_prefix`, and the at-rest
  census a landing owes), and `R-A-39` to `R-A-41` in section 11.5 (a recorded
  answer is not rewritten, the register is replaced as a set, and the block
  prints the attempt the step holds). No code changes here: the clauses precede
  the increments that implement them. `A1` writes the text and `A2` re-pins
  `tests/test_spec_blob_pin.py`; `DECLARED_HEADINGS` moves from eight authority
  locators to nine with its heading in the same blob, the id walk reaches
  `R-A-41`, the `S1` range reaches `27`, and the parity predicates read 34
  items and 34 keywords. Doc carriers: `docs/releases/v2.3.0.md` §6.1 and
  `docs/tasks/acpgen-v2.3.0-closure.md` §12.1; the two `spec/orchestrator_gui*`
  mirrors name their absent helper script as a host-side prerequisite.

- The **plan-review step's fourth attempt** on that proposed plan
  (`docs/plans/orchestrator-gui-remediation-plan.md`, **revision v4**,
  superseding v3 without rewriting it), prepared read-only and again **not
  approved**. Eleven independent re-rules of v3 — `team_lead`, `analyst`,
  `spec_specialist`, `itso`, `product_designer`, `tester`, `architect`,
  `developer`, `dba_dwh_specialist`, `documentalist`, `operator_delegate`, in
  four waves with every role available — all returned a refusal, and v4 pays
  them: `docs/plans/orchestrator-gui-remediation-contributions.md` Part 3 holds
  each session's verdict **and the blob it binds**, and §0.5.3 registers every
  finding with its disposition.
- **Approval is now two acts and the authority write comes first** (`D-22`).
  Act A authorises `R-5` alone — the twelve texts, the `SE-2` re-issue and the
  re-pin — as commits `A1`/`A2`; act B approves `C1`…`C10` against the blob act
  A pins. `AGENTS.md`'s pin-before-review rule now holds **by construction**,
  and **`OD-11` is deleted rather than answered**: with the lawful order
  adopted there is no departure left to authorise.
- **All twelve texts are printed** in §3.2.1 — eight mints in full, four
  amendments as verbatim insertions — because under act A the write is the
  object of approval: v3 printed three and deferred nine to a commit, and its
  three matched the parity predicate `^\*\*(R-A-\d\d) \(` **zero** times
  thanks to a bullet and a code span. Rule `W-2` states what "printed" means.
- The **registry of this cycle's own errors** is now measured rather than
  asserted: §0.1's census is generated by the script printed in §0.1.1 and
  declares its unit, keying rule, exclusion rule and delimiter;
  `AC-R32` counts the twelve texts; `§6.3` gains the commit at which each
  text's `*Check:*` becomes payable; and `AC-R34` measures the `SE-2` re-issue
  as a **state** — a UTC expiry inside `(A2, 2027-03-06T00:00:00Z)`, the
  operator as signatory, and no artefact calling it live or discharged.
- Four clauses are **buildable as printed**, not merely stated: `R-A-27` reads
  its presence **at the open, before the migration is decided**; `R-A-39` mints
  one guard trigger and says plainly that it is a backstop over insert-shaped
  rewrites only; `R-A-37` binds its **first producer** and has a today-limb that
  can fail; `R-A-34` defines the consultation set, gives the record a home and
  lifts a `REFUSED` source only.
- **Corrections to v3's own claims**, each measured: "the trigger fires either
  way" is withdrawn (the re-issuing landing is consumed); §8.2's "19 distinct
  code points" is 14; the §2.5 census sums to 20; `R-8` **is** impact-free and
  `R-3` is material, so §7.3 reads 6/4/1; `D-01`…`D-24` and `AC-R01`…`AC-R34`
  are declared with `AC-R20a`/`-R20b`; `AC-R19` no longer expects "revision v2";
  and `SE-2`'s expired event is attributed to `af15a06`, the write that fired it.
- The step re-ran its checks rather than citing them: guard set `Ran 189, OK`,
  full suite `Ran 1566, OK (skipped=11)`, authority `c607f6d6…`/3498 at
  `PINNED_COMMIT` `5668747`, and `git diff 04d0c09..dab9164 -- spec/` empty.

- The **plan-review step's** revision of that proposed plan
  (`docs/plans/orchestrator-gui-remediation-plan.md`, **revision v3**,
  superseding v2 without rewriting it), prepared read-only and again **not
  approved**. Ten independent re-rules of v2 — `team_lead`, `analyst`,
  `spec_specialist`, `product_designer`, `tester`, `documentalist`,
  `architect`, `developer`, `dba_dwh_specialist`, `operator_delegate`, in three
  waves with every role available — all returned `REJECT`, and v3 answers their
  mechanical findings: §0.1's delta table is now **generated from the cell diff**
  rather than asserted (v2 named four of the fourteen changed acceptance rows,
  and three sessions measuring the same diff produced three totals); the three
  new-section texts carry **one RFC 2119 keyword each**, because v2's reprint of
  them read 38 keywords against 34 requirement items and could not have pinned;
  `R-A-27` becomes a **fourth amendment**, so the migration's per-object presence
  read is stated in a clause instead of prose, and the partial-register refusal
  stays a tables-only predicate so it cannot refuse the live population;
  `R-A-20`'s section is corrected to `### 11.5` and `### 11.5` grows `7 → 10`,
  not `11`; the new section's title is printed with its forbidden locator
  prefixes; the content reading of `SE-2` is made consistent with
  `DECLARED_HEADINGS` (8 → 9); both previews are rebuilt around **two tracked
  fixtures** with owners, because neither of v2's could be run — `main()` refuses
  without `<cwd>/AGENTS.md` and opens `<cwd>/.acp-orchestrator`, so the seeded
  root refused and the repository root hit the live store; `AC-R02`'s operand,
  which did not exist, is replaced by two suites that do; the gate record gains
  its **two instances** (the review phase, written in the contributions record,
  and the approval phase as `C0`); and the at-rest inventory is corrected,
  including `attempts.result`, an unmasked corpus at rest.
- **`OD-5` is withdrawn** and is replaced by nothing: an operator decision may
  not carry plan approval, because `team_lead` rule 6 would have resolved it
  without the operator, so approval is the console's act alone. Six decisions
  remain — `OD-6`, `OD-7` (signature reserved), `OD-8` (premise corrected:
  `R-9` refuses an absent, truncated or renamed step set, never a fabricated
  one), `OD-9` (mode limb corrected: no restrictive mode is reachable on this
  mount), `OD-10` (re-issue `SE-2`, signature reserved — under this plan's own
  reading it is already **expired**) and `OD-11` (the ordering, because
  `AGENTS.md`'s pin-before-review rule is unmet at this commit). Every finding
  is registered with its disposition; three gate refusals stand and are recorded
  as open, not passed.
- The step re-ran its checks rather than citing them: guard set `Ran 189, OK`,
  full suite `Ran 1566, OK (skipped=11)`.

- A **proposed** remediation plan for the orchestrator GUI re-entry
  (`docs/plans/orchestrator-gui-remediation-plan.md`, **revision v2** of the
  plan step, superseding v1 without rewriting it), prepared read-only and not
  approved: it carries the implementation review's `REJECT` finding by finding,
  records its own v1→v2 delta cell by cell, and proposes one authority write
  carrying eleven texts — eight requirement ids minted (`R-A-34`…`R-A-41`) and
  three clauses amended (`R-A-20`'s failure-path check, `R-A-24`'s closing pair,
  capture normalisation, marker immunity and character fold, `R-A-32`'s
  acceptance check). It schedules eleven increments across twelve commits, with
  one writer per path, eleven task slots and thirty acceptance rows, each with a
  kind per limb and a plant, and it names two previews a person can run from a
  tracked seed. Its five operator decisions are minted `OD-5`…`OD-9` and
  answered in batch by the `operator_delegate` on the recommended option, with
  one signature — the time-bound security acceptance of `OD-7` — reserved to the
  operator; the authority write itself awaits approval. The phase spends one
  blob-pin pair: `C8` moves the text and reddens the pin by design, `C9`
  re-pins it, and the specification gate and the ITSO verdict are owed at the
  new blob, where no verdict currently binds. The authoritative text remains
  `spec/acpgen_and_monitor.spec`, unchanged by this entry.

- The orchestrator GUI re-entry: the eight staged increments `I0`, `I1a`, `I1b`,
  `I1c`, `I2a`, `I3a`, `I3b` and `I7` land in the plan phase that
  `docs/plans/orchestrator-gui-reentry-plan.md` revision v8 approves, and the two
  authority writes that phase pays for enter the governing text: the `### 11.5`
  block with the seven requirement ids `R-A-20`, `-21`, `-23`, `-24`, `-25`,
  `-26` and `-27` — the console's no-stdin rule, the questions register's
  deletion and creation contracts, masking at write, the block's form, the
  unmarked state and the store's identity stamp — and Part A section 20, which
  documents the ACP flow, the eleven role profiles with the dimension each gates,
  the console's own surface and the monitoring pointer. The questions register and
  its console verb `questions` print a run's open operator decisions inside 80
  columns. Four increments are **deferred**, not refused, each by a recorded act
  with one owner: `I2b`, the scope admission, is deferred by `OD-1`'s resolution
  to the status quo (`auto`, `agents/team_lead.md` Governance), owner
  `spec_specialist`; `I4` and `I5` are deferred by the same `OD-1` resolution,
  owner `developer`; `I8` is deferred because no rendering surface lands and its
  re-issue trigger has not fired, owner `itso`; and the hub answer route is
  deferred by the `architect`'s route-set decision `AD-02`, owner `architect`. Two
  elements are **refused**, not deferred: a decision log written under
  `/docs/<spec_name>.spec`, refused by the one-release-authority rule, owner
  `spec_specialist` with the `itso`, and an Ollama control, refused because the
  single state-changing action is already spent, owner `itso`. (source:
  spec/orchestrator_gui.fr.md, the operator request; plan
  docs/plans/orchestrator-gui-reentry-plan.md revision v8; the governing authority
  is spec/acpgen_and_monitor.spec)

- The declared-module literal is fifteen and carries no `actions` module: the
  purchase stops at gate 2.

- The rule set is the plan's section 8.2 list re-derived; the identifiers whose
  bodies came from the contribution record's findings rather than from rule
  wording are named in the task note.

- The orchestrator GUI re-entry plan (source: the operator request whose named
  authority `spec/orchestrator_gui.spec` was withdrawn at `bf2a923`):
  `docs/plans/orchestrator-gui-reentry-plan.md`, with the nine specialist
  contributions in `docs/plans/orchestrator-gui-reentry-contributions.md`. It
  records that the requested surface cannot be implemented under the authority
  in force — Part A §2 excludes a web interface, Part B §20.2 `V7`–`V15` bounds
  the only loopback surface, `orchestration/state.py` cannot be mounted
  read-only, and no question or audit data exists — and it proposes three
  increments that need no authority write plus four that need one. No
  behaviour, specification or test is changed by it.

- The plan-review step re-consulted the Project Lead, the Spec Specialist, the
  ITSO, the Tester and the Product Designer in two waves and revised that plan
  to v4 (source: the same request; plan-review step of the workflow console).
  The review record is `docs/plans/orchestrator-gui-reentry-review.md`. The
  revision schedules the spec-gate pass as a task instead of a status line,
  splits the single authority write into an ungated `### 11.5` clause and a
  gated `§2` amendment, places the listener in a new `orchweb/` package because
  `tests/test_static_scans.py` refuses a network import under `orchestration/`,
  corrects the design-registry arithmetic from six to seven surfaces, records
  three `BLK-*` rows as measurable or not-applicable, and reduces the operator's
  open decisions from seven to four. The ITSO issued a blob-scoped verdict
  admitting the socket-free increments and withholding every listener. No
  behaviour, specification or test is changed by it.

- The plan-review step revised that plan to v6 after eight further consultations
  in two waves — the Project Lead (verdict: revise again), the Product Designer
  (scope check on its own contribution), the Spec Specialist, the Tester, the
  DBA/DWH Specialist, the ITSO, the Developer and the Documentalist (source: the
  same request; plan-review step of the workflow console; record in
  `docs/plans/orchestrator-gui-reentry-review.md` section 8). v6 closes the
  requirement-ID question at seven contiguous `R-A-20`…`R-A-26` clauses, since
  the authority's requirement grammar matches `R-A` only and a foreign prefix
  would redden the keyword parity; admits both header shapes in the read-only
  reader's fingerprint and gives the writer's identity stamp its own clause; adds
  the phase-pragma invariant test to the increment that would redden it; corrects
  four acceptance rows that could not fail or could not pass (the guard suite is
  165 tests, not 163; the locator check named a filter that collects two planted
  negatives; the dead-citation claim now states its scope, with `CHANGELOG.md` a
  record covered by its own row; `I1c` moves four count literals, not three);
  makes the task note single-writer and the wheel list a sequenced slot; and
  poses a fourth operator decision on the world-writable state store, which is
  exposure without any listener, plus a fifth on whether the clause write precedes
  approval. No behaviour, specification or test is changed by it.

- The plan-review step revised that same plan to v7 after ten further
  consultations in two waves and two follow-up turns — the Project Lead
  (verdict: revise again, then seven arbitration rulings), the Product Designer
  (scope check: matches scope, partly applied), the Architect, the Functional
  Analyst, the Spec Specialist, the Tester, the DBA/DWH Specialist, the ITSO,
  the Developer and the Documentalist (source: the same request; plan-review
  step of the workflow console; record in
  `docs/plans/orchestrator-gui-reentry-review.md` section 9). Revision v5, the
  plan step of `cfd6b8a`, whose entry was withheld while a concurrent run held
  this file, is recorded here. v7 settles the reader's surface **path-free** (the
  architect's ruling, no `directory` handed to a page) and mints it as a separate
  clause in the amendment that precedes the page, so the pin no longer freezes a
  contested list; resolves the clause count at eight with the register's
  creation contract as its own requirement; admits three store shapes and a fixed
  statement set in the reader's fingerprint, because the authority's world-writable
  store can carry an object its writer never created; replaces "insertions only"
  and the nine-occurrence changelog expectation with the two invariants that can
  pass (no occurrence line deleted, ten occurrences plus the notice); withdraws
  the packaging expectation, since the package it imports is itself unpackaged;
  splits the accessibility row three ways so that no row asks for a `pass` on a
  subject the release pins blocked; makes the clauses ordered before approval
  rather than a fifth question; strikes the undeliverable state-root move and
  re-poses the store decision; and requires the accepted risk behind the loopback
  surface to be re-issued before anything renders. No behaviour, specification or
  test is changed by it.

- `orchestration start` gains `--no-stdin` (source: operator request on the
  workflow console): the console never reads stdin — when a step fails with
  open operator decisions they are printed (`The agent needs operator
  decisions …`) and the run exits 1, the non-TTY behavior, even in an
  interactive terminal. Guard tests: `tests/test_orchestration_no_stdin.py`.
  Documented in the bilingual GUI mirrors `spec/orchestrator_gui.fr.md` and
  `spec/orchestrator_gui.md`.

- The orchestrator GUI human-readable mirrors (`spec/orchestrator_gui.fr.md`,
  `spec/orchestrator_gui.md`) now describe the **AI providers** page — agent
  subscriptions and API keys: one card per provider (Anthropic, Google,
  OpenAI, Mistral, OpenRouter, Qwen, Kimi), subscription vs API-key modes
  with the key kept on the machine only, usage tracking with reset/exhaustion
  dates, the "Test" button, the not-yet-connected agents and the local Ollama
  card (source: `spec/orchestrator_gui.fr.md`).

- The `v2.3.0` release cut (source: `spec/acpgen_and_monitor.spec`, DEV
  environment; plan `docs/plans/acpgen-v2.3.0-release-cut-plan.md` revision v2):
  the masked form is now one token on every surface - `raw_line` masks before it
  clips, shape 8 masks a provider key glued to a word, `clip()` and `fit()` never
  split the token and the 200-character cap stays exact, and the `--raw` arms of
  `views` and `external` mask their stored line; the build requirement is floored
  at `setuptools>=84.1.0` and asserted as a parsed predicate; one `spec/` write
  pins that norm beside `R-A-03`, adds `R-A-15` with the six-field
  post-implementation recommendation register under `### 11.3`, records `S1-24`
  and re-issues `SE-2` at the blob it writes; the authority blob is re-pinned to
  `ce646b64` / 3298 lines at `7ff8e79`; the `itso` re-read the declared security
  clause set and issued **GRANTED WITH CONDITIONS** at that blob, with five
  conditions carried; and the records stop asserting a granted verdict at a blob
  nobody ships, discharge the renderer's pending design verdict, carry `DB-16`'s
  owner and reopen condition, and carry the at-rest residue of
  `BLK-RAW-UNMASKED` as a six-field acceptance. The phase contract is untouched:
  no run entry, no `--phase` surface and no `runs.phase` column moves. Task note:
  `docs/tasks/acpgen-v2.3.0-release-cut.md`. **Superseded in the same
  `[Unreleased]` block:** the authority was written again at `a0354c3`, so the
  grant issued at `ce646b64…` / 3298 is void and the token at `2df8299c…` / 3304 is
  `WITHHELD` - see the `Security` entry.

- The request file is byte-unchanged, no file under `spec/` is touched and no
  test module is created. Increment `I0b` and every increment after it stay
  blocked by a landed conflict: another request committed `R-A-15` and `###
  11.3` at `7ff8e79` with six register fields that differ from the plan's
  declared set and with `SE-2` re-issued at `2027-03-06T00:00:00Z`, where the
  plan requires `2027-02-06T00:00:00Z`. The routing decision belongs to the
  operator (`REG-14`).

- The revision keeps the settled rulings and repairs their carriers: the
  console's 200-column line is 198 and derived rather than typed, the delivery
  mode gains a per-offer source, four acceptance rows stop outrunning the
  landing that owns them, the gate table sees the one file that moved under
  `spec/`, the release document stops certifying a void verdict, and three
  narrowed request clauses plus one ordering departure become named deviations.
  Six items are returned to the operator: the plan approval, a 28-day shortening
  of an accepted-risk instant, three deviation identifiers with the
  delivery-mode vocabulary, three corrections to two published documents, the
  fixture corpus, and the pin-before-review ordering deviation. A seventh item,
  added when the branch moved under the review, is an ordering decision shared
  with another request: its unstaged write already lands the `R-A-15` register
  this plan's `C1` is specified to create, so this revision states both outcomes
  and re-measures its anchors at `C1`'s own parent instead of assuming it lands
  first.

- Plan-review revision v2 of the orchestrator GUI web console, component v1.2
  (source: `spec/orchestrator_gui.spec`): `docs/plans/orchestrator-gui-plan.md`
  is re-derived after eight read-only seats in three waves, and
  `docs/plans/orchestrator-gui-contributions.md` `§11` records them. The
  revision resolves the seven decisions revision v1 left open — each carried an
  endorsed recommendation, so all seven are `auto (recommended, <role>)` — and
  returns four authorisations to the operator instead: the two `spec/` writes
  and their order, the removal of token minting from the HTTP surface, one
  recorded base-image pull, and a risk acceptance for co-resident container
  read access. It corrects four contradictions in the draft's own repair list
  (the mount amendment re-buried the mount question, the redaction amendment
  exempted `raw`, the audit record had two carriers, the bind contradiction was
  assigned to a hub decision), splits the fold into a pre-submission request
  write and a post-approval authority write, re-cuts two role deliverables, and
  grows the acceptance matrix from 27 to 31 checks — including two rows that
  would have failed a correct implementation. The specification gate stays
  withheld and the ITSO verdict stays withheld with six findings; no
  specification, code, test or design byte was written by this step.
  **Citation corrected:** the `spec/orchestrator_gui.spec` source named above was withdrawn at `bf2a923`; the current authority is `spec/acpgen_and_monitor.spec`, cited by heading.
- Proposed plan for the orchestrator GUI web console, component v1.2 (source:
  `spec/orchestrator_gui.spec`): `docs/plans/orchestrator-gui-plan.md` measures
  the tree at `d0341de`, re-cuts the request's six increments into nine tasks
  led by the interrogation carrier the console does not yet have, records eight
  Project Lead rulings and seven material operator decisions, and orders
  twenty-seven acceptance checks each with a planted control and an explicit
  environment gate. `docs/plans/orchestrator-gui-contributions.md` records the
  ten read-only consultations - Project Lead, analyst, architect,
  spec_specialist, dba_dwh_specialist, itso, developer, tester, documentalist,
  product_designer - every rule body and every `*Check:*` line, and the
  specification gate's withheld verdict with its thirteen amendments. No code,
  test or specification byte was written by this step.
  **Citation corrected:** the `spec/orchestrator_gui.spec` source named above was withdrawn at `bf2a923`; the current authority is `spec/acpgen_and_monitor.spec`, cited by heading.
- Revision v1 of the plan-step records for the DEV release cut of `v2.3.0`
  (source: the release authority `spec/acpgen_and_monitor.spec`):
  `docs/plans/acpgen-v2.3.0-release-cut-plan.md` measures the tree at
  `d0341de`, records the three landings that happened during the step
  (`cfc596d`, `dff359e`, `d0341de`) instead of scheduling them again, collapses
  the authority collision between the two pending plans into one write ruled
  first, and orders eight landings with twenty-two acceptance checks;
  `docs/plans/acpgen-v2.3.0-release-contributions.md` records the Project Lead's
  frame and the nine read-only consultations - analyst, architect,
  spec_specialist, dba_dwh_specialist, itso, developer, tester, documentalist
  and product_designer - each with its stable finding ids, its rule lines and
  its `*Check:*`. It found the shipped authority blob
  `5364a72a…`/3251 uncovered by any security verdict, two live mask leaks, one
  live build-range advisory and five record defects; three items are the
  operator's, and no delivery claim is made before the verdicts are re-issued
  at the new blob.
- Revision v2 of the release-cut plan-step records for `v2.3.0` (source: the
  release authority `spec/acpgen_and_monitor.spec`), reviewed read-only in two
  waves by ten seats at `54903a7`:
  `docs/plans/acpgen-v2.3.0-release-cut-plan.md` hosts `R-A-15` under a real
  `### 11.3` heading so the gate can see it, corrects the write's `*Check:*`
  budget from sixteen to fifteen, withdraws the §12 numeral repair as a defect
  that does not exist, extends the mask fix to `fit()` and to the two `--raw`
  surfaces with the masked form kept whole at the 200-character cap, replaces
  the vacuous build-floor and security-row checks, renumbers the reused closed
  `DB-02` code to `DB-24`, discharges the renderer's pending design verdict in
  the landing that edits the design documents, and folds the `SE-2` re-issuance
  into the single `spec/` write; its contributions record adds the ten review
  returns with their stable ids, rule lines and `*Check:*` lines. The five
  delegated operator decisions are answered in the plan's follow-up report
  (`determine before next run`): withdraw `spec/orchestrator_gui.spec` from
  `spec/`, re-issue `SE-2` at the same ceiling, accept the at-rest residue with
  a bounded formal acceptance, authorise the file withdrawal, and batch future
  decisions through the `operator_delegate`.
- The spec_specialist is the garantor of cross-spec synchronization, with the
  blob-pin procedure
  on every write. `orchestrator_gui.spec` left that set when the `v2.3.0` release
  cut withdrew it (see `### Removed`), so a citation sweep no longer has to adapt
  it.
- Bilingual human-readable spec mirrors (source: `agents/spec_specialist.md` §3
  "Human-readable bilingual mirror", `AGENTS.md` "Language" exception): every
  formal `spec/<name>.spec` gets a maintained `spec/<name>.md` (English) and
  `spec/<name>.fr.md` (French) — derived, banner-marked, heading-anchored, never
  a second source of truth. The spec_specialist formalizes a human spec (EN or
  FR) into an agent spec through the approval gate and regenerates both mirrors
  in the same landing as each `.spec` write.
- A new component spec `spec/orchestrator_gui.spec` (component version v1.0,
  `Component version` row, no `Version` row): a local tkinter GUI to manage the
  ACP run flow (runs, steps, phases, pending ODs with the `recommended` option
  marked, redacted transcript viewer with live tail) and the `agents/` role
  profiles (browser, read-only viewer, draft edit behind a `default="no"`
  modal). Read-only polling, no network listener, WSL/SSH-X11/native-Windows
  display rules, WCAG 2.2 AA keyboard operation, two-phase tokens or modal
  confirmation for every mutating action, and read-only rendering of the
  team_lead's OD follow-up report ("determine before next run") destined to the
  spec_specialist's end-of-cycle spec write.
  **Not in force:** `spec/orchestrator_gui.spec` was withdrawn at `bf2a923`; this bullet records what was decided then and states no current requirement.
- The specification gate stays withheld at the committed authority blob
  `5364a72a…`/3251, and three items remain open to the operator: the
  `SE-2`/`SE-1` re-decision, the cart action of request §2.5/§7.8, and the
  "modifie" half of request §7.7.
- The second review return for the pass-5 closure row and the DEV-environment
  rule (source: `docs/plans/acpgen-v2.3.0-review-plan.md` revision v16 and its
  `acpgen-v2.3.0-dev-contributions.md`): ten read-only consultations at
  `78edab3`, `SE-2`'s expired state moved to the one carrier that exists (a prose
  item below its six unchanged field rows), shape 8's word-boundary anchor
  dropped in favour of a body condition that keeps the repository's own prose
  readable, the external `--raw` branch added to the seven masked surfaces, the
  GUI tail's reader seam preserved by a separate resolution helper, a new landing
  for the build-requirement floor, the vacuous acceptance checks replaced by
  measurable ones, and the operator set cut to two acceptances with the DEV
  release gated on them.

- The plan-review return for the pass-5 closure row and the DEV-environment rule
  (source: `docs/plans/acpgen-v2.3.0-review-plan.md` revision v15 and its
  `acpgen-v2.3.0-dev-contributions.md`): ten read-only consultations and a
  rebuilt acceptance table whose every row names the commit it is measured at
  and the control that reddens, the suite chain corrected so that only the
  specification write is red, a third code defect registered (`C-3`, the tail
  seed race) beside `C-1` and `C-2`, two further record defects (`R-8`,
  `R-9`), the `SE-2` expired state given its row and the re-issuance a
  conditional landing, and finding identifiers namespaced per seat with a rule
  line and a check each. The step writes no `spec/`, code or test byte; the
  specification write belongs to the landing that follows approval.
- The specification gate is withheld at the committed authority blob
  `5364a72a…`/3251, and no purchase increment is cut before the re-pin lands.
- The run entry phase is declared and readable (source: `spec/acpgen_and_monitor.spec`,
  Part A `v1.17`, section 11.2 `R-A-12` to `R-A-14`): `runs.phase_source` records why a
  run holds its phase (`explicit`, `default` or `unrecorded`), `orchestration list` and
  line 1 of `orchestration status` print the `phase <value>` token, and the MCP
  `orchestration_list_runs`/`orchestration_status` tools print the same text. The phase
  gates no step, the domain is not enforced at rest (`DB-08`), and the declared `dev`
  default is bounded by the accepted risk `SE-2` (ceiling `2027-03-06T00:00:00Z`).
- A hash-pinned dependency closure (source: the v2.3.0 implement pass, `K-4` of
  `docs/tasks/acpgen-v2.3.0-review.md` section 7): `requirements.txt` is the real
  input (the two direct requirements of `pyproject.toml`), `requirements.lock` is
  the eight-distribution console and test closure with one `--hash=sha256:` pin per
  distribution, and `requirements-db.lock` is the five-distribution `db` extra
  (`oracledb` and its four transitive distributions). Both install under
  `pip install --require-hashes`, and the lock carries no editable VCS requirement.
  The procedure and every decision are in `docs/tasks/dependency-lock.md`.
- A committed dependency-advisory record (`docs/dependency-advisories.md`): the
  OSV, GitHub Advisory Database and CISA KEV consultation of the pinned closure,
  with source, feed and UTC timestamp per source, one control row per source on a
  version known to carry advisories, and no advisory for the thirteen pinned
  distributions in those three sources. It closes `IT-11`'s evidence and takes no
  security verdict. **Superseded in part by the `Changed` entry above**: the
  record now covers all six mandatory sources, and NVD answers one advisory
  (`CVE-2018-20225`) that the three sources could not.

- Human-readable transcript rendering (source: `spec/acpgen_and_monitor.spec`,
  Part A `v1.15` renderer amendment — reassigned from the duplicate `v1.12` at
  `T1b-1`; §16.12 keeps `v1.12` for version embedding): `session/update` payloads (tool calls,
  tool-call updates, agent thoughts and messages, usage), `session/request_permission`
  and permission `outcome.optionId` results, and §16.10 backend stderr records
  now render as labeled one-liners in the shared pretty renderer
  (`orchestration/transcripts.py::render` plus `render_text_line` /
  `render_text_lines` and `external.render_external_text` for raw tail deltas).
  `orchestration transcript` (pretty and `--follow`), the MCP
  `orchestration_transcript` tool and the monitoring GUI live tail (panel now
  titled "Live tail") all show the same readable, redacted lines instead of raw
  JSONL. Field fallbacks make real vibe-acp shapes render fully: chunk text from
  `text` or `content.text`, permission title from `toolCall.title` →
  `params.title`/`label` → first location path → `kind` → `id=<toolCallId>`,
  bare tool-call updates show `id=<toolCallId>`. Covered by
  `tests/test_orchestration_transcripts.py`.
- Selecting a `console-run` agent in the monitoring GUI now also selects its
  linked run in the Runs tab and drives the Transcript tab selectors
  (mode/run/step/attempt), so the transcript pane and the live tail follow the
  selected process automatically (source: `spec/acpgen_and_monitor.spec`, Part A
  v1.13 amendment, next version). The follow re-applies when the linked attempt
  advances; a manual transcript choice within the same attempt is kept. Covered
  by `tests/test_orchestration_monitor_follow.py`.
- `acpgen gui` is a real command: a stdlib-only HTTP front end bound to
  `127.0.0.1` serving `/` and `/about` and nothing else (source:
  `spec/acpgen_and_monitor.spec`, Part B §20.2 `V7`-`V15`). It prints one URL
  line carrying that run's `secrets.token_hex(16)` value and one stop line; the
  request gate is Host, then method, then token, then path, so an unknown path
  answers 404 only to a correct token and 403 otherwise; `--port` outside
  1-65535 is misuse (exit 2, one `Error: ` line). The command is not a console
  step, and `acpgen/cli.py` needed no edit. Covered by
  `tests/test_acpgen_gui.py`.
- `acpgen select --interactive` is the console mode of selection (source:
  `spec/acpgen_and_monitor.spec`, Part B §7 `R-A-11`): a filterable
  multi-select table with the frozen key map (`text`, `Backspace`, `Up`,
  `Down`, `Tab`, `Enter`, `Esc`), the three status words `new`,
  `already-modelled` and `changed`, two distinct empty sentences and a last
  line `{n} object listed, {m} selected, {k} new, {j} changed.`. Without a
  terminal it refuses with one `Error: ` line before reading any byte. No new
  CLI option. Covered by `tests/test_acpgen_selection.py`; the real-terminal
  proof stays blocked (`BLK-TTY-INTERACTIVE`, `NT-TTY-SELECT`).
- The free-text redaction detector (source: `spec/acpgen_and_monitor.spec`,
  Part A §16.8 `R-A-03`): the closed key set is read out of the authority at
  test time and applied to every string leaf, and a shape pass masks
  `Authorization: Bearer <token>`, a bare scheme, `scheme://user:pass@`, `sk-`,
  `ghp_`, `github_pat_` and `eyJ...` values. The masked form in transcripts is
  `key: ***REDACTED***`; stored `command` values keep the argv form `***`.
  Two residues were registered rather than hidden at the landing — `BLK-REDACT-OPEN-KEYS` (a
  secret under a key outside the closed set is masked only when its value
  carries a shape) and `BLK-REDACT-PROSE-VALUE` (a letters-only value after a
  bare scheme word stays readable) — and **both are closed by code** in the
  `Fixed` and `Security` entries above. Covered by `tests/test_orchestration_redaction.py`.
- Two specification controls: `tests/test_orchestration_component_version.py`
  asserts that the Part A component cell, §16.12's embedded literal and
  `orchestration/__init__.py` agree, and `tests/test_spec_blob_pin.py` pins the
  authority's sha256 and line count and asserts the enumerated security heading
  set by set equality (source: `spec/acpgen_and_monitor.spec`, Part A §20 V5 and
  §16.12). The blob pin is a movement detector, not a security verdict.
- The design deliverables for the five operator-facing surfaces (source:
  `spec/acpgen_and_monitor.spec`, Part B §7 and §20.2 for the two pages that
  have a norm home in it): `docs/design/` carries the intent pages, the
  component inventory with its seven states, the interaction guidelines with
  the key map and the error-message tone guide, and the WCAG 2.2 AA checklist
  whose every row carries one verdict token; `docs/design/as-built/` carries
  the as-built record and `docs/design/demo/` a committed, re-runnable demo with
  its expected output. The artifacts are derivative of the authority, never a
  second source. Asserted by `tests/test_design_checklist.py` and
  `tests/test_design_asbuilt.py`; six checklist subjects stay
  `blocked (BLK-WEB-RENDER)`.
- The aggregate task note `docs/tasks/acpgen-v2.3.0.md` and the version
  document `docs/releases/v2.3.0.md`, with the condition-closure and
  blocked-items tables derived from the plan's condition lists rather than
  typed.

### Changed

- The orchestrator GUI re-entry implementation is reviewed read-only against the
  approved plan at `edbadbd`, with one independent `tester` session and one
  independent `itso` session. **Rejected, not ready to integrate:** the
  implementation's counts are true (1566 tests `OK`, guard set 189 `OK`, blob
  `c607f6d6…`/3498, 33 of 35 staged rows green) and three findings block — a
  locked store makes the console lose the operator decisions it is blocked on
  (`R-A-20`'s `SHALL`), two shipped documents carry a malformed heading where
  the new section should start, and the security gate stays `WITHHELD` on three
  disclosed items no role can lift. Two staged rows are Partial rather than
  green, the plan text was edited in five acceptance cells after approval
  without a revision bump, and `R-A-24` is recorded as internally contradictory.
  Record: `docs/plans/orchestrator-gui-reentry-implementation-review.md`. No
  specification, code, test or design byte is written by this step.
- The orchestrator GUI re-entry plan reaches revision v8 without a new authority
  (source: `spec/acpgen_and_monitor.spec`, the release authority, whose blob is
  byte-identical through this step; plan
  `docs/plans/orchestrator-gui-reentry-plan.md` revision v8, plan-review step;
  run phase `dev`). The four operator decisions of revision v7 are recorded and
  none is answered: `OD-1` is `auto` on the status-quo branch, so the web
  surface is **deferred** rather than refused and the eight increments that need
  no new authority are staged; `OD-2` is withdrawn as moot because no listener
  exists; `OD-3` keeps both mirrors repaired and leaves their deletion to the
  operator; `OD-4` becomes a reservation with its own increment, an owner, a
  reopen condition and a hard gate that no listener opens first. Seven read-only
  consultations ran in two waves, and the clause mint of `I2a` shrinks from
  eight to seven identifiers, because a clause whose only carrier is a deferred
  increment cannot be pinned. No file under `spec/`, `tests/`, `docs/design/`
  or any code path was written, and implementation authorisation is not
  granted. Record: `docs/plans/orchestrator-gui-reentry-review.md` section 10.

- The element now reads the two counts the landed text supports — the surviving
  clause at `1` as the register's pointer, the retired self-quoting check line
  at `0` (`1` at `1aaa4e2`) — and `tests/test_spec_truthup.py` pins both with a
  planted control each. No `spec/` byte moves, so the authority blob and the
  verdict owed at it are unchanged.

- `docs/releases/v2.3.0.md` stops asserting a granted security verdict "at the
  blob this version ships": its `Authority` row names the shipped pair, and its
  `Security status` row and section 6 lead-in state that no verdict is in force
  at that blob and that the `itso` re-issue is owed. No `spec/` byte moves and
  no `SE-` cell changes. Task note: `docs/tasks/acpgen-v2.3.0-release-cut.md`
  section 6.1.

- The release document's `Security status` cell stops certifying a verdict this
  write voids, and `tests/test_spec_truthup.py` pins the landed six-field
  register, the new heading and the empty register region. `AC-21`'s retirement
  element is carried as an **owed plan revision** and not repaired — the release
  cut keeps the front-matter clause as the register's pointer, so a count of `0`
  would revert a landed decision of that plan — its landed shape is pinned
  instead by one appended test in `tests/test_spec_truthup.py`, and no byte
  under `spec/` moved in that follow-up.

- The cart step of request §2.5/§7.8 becomes the named deviation `DEV-WEB-1`,
  cited with `BLK-WEB-PAY` and never deleted: V1 ends at gate 2, which records
  an authorisation and executes nothing, so the module set drops to fifteen and
  the payment guard is proven as an absence. Gate 1's intended behaviour is
  stated (confirm rank 1, substitute another retained offer by rank, or abort)
  with one retry and `rc 3` for every refusal. `SE-2` is re-issued at `C1` to
  `2027-02-06T00:00:00Z` and `SE-1` at `I8`, each in three carriers within one
  landing, each naming its issuing landing consumed. `statut` keeps four
  declared words and assigns three, exit `3` gets its single declaration site,
  the report page set is derived at five, and ten acceptance rows are amended
  while the set stays closed at thirty-four.
- No `spec/`, code or test byte is written by this change.
- End-of-run authority documentation (source: `agents/documentalist.md`
  "End-of-run authority documentation", `AGENTS.md` "Documentation"): at the end
  of every run, the Documentalist writes into `spec/acpgen_and_monitor.spec`
  (Part A) one section covering the ACP flow (intake, clarification loop, phase
  sequence), the ten `agents/` role profiles with their descriptions, the
  orchestrator console, and the monitoring pointer — under the standing
  blob-pin rule (re-pin `tests/test_spec_blob_pin.py`, spec gate, ITSO
  re-review at the new blob).
- The Documentalist's task notes and release documents now carry a decisions
  and bypassed-findings register (source: `agents/documentalist.md` "Decisions
  and bypassed findings register"): every `team_lead` decision under the
  Strict Decision Rules (auto-resolved ODs with their determining rule,
  precedence rulings, delivery decisions) and every review finding that was
  bypassed or risk-accepted (owner, reopen condition or expiry, run-state row)
  — a mismatch between the register and the run state is a documentation
  blocking finding.
- `spec/orchestrator_gui.spec` moves to component v1.2 and gains the hub REST
  API (R-OG-10): `GET /api/hub/status` (aggregated project status), `GET
  /api/hub/questions` (pending interrogations — analyst clarification questions
  and ODs — with the `recommended` option marked), `POST
  /api/hub/questions/{id}/answer` (answer delivery under a valid single-use hub
  token, `"recommended"` applies the endorsed option), `GET /api/hub/jobs`
  (per-run job monitoring: steps, attempts, retries, elapsed, register rows),
  all audit-logged (token sha256 prefix only) and redacted.
  **Not in force:** `spec/orchestrator_gui.spec` was withdrawn at `bf2a923`; this bullet records what was decided then and states no current requirement.
- `spec/orchestrator_gui.spec` moves to component v1.1: the local tkinter window
  becomes a **web interface served from a Docker container** (loopback bind by
  default, non-root image, read-only state mount, healthcheck, SIGTERM clean
  shutdown) and gains run monitoring over HTTP (runs/status/show/transcript,
  rotation with dry-run, two-phase tokens for stop/resume/retry, read-only MCP
  JSON routes), plus the ACP flow view, the OD panel with the `recommended`
  option marked, the `agents/` profile browser with confirmed draft edits, and
  the read-only OD follow-up report ("determine before next run").
  **Not in force:** `spec/orchestrator_gui.spec` was withdrawn at `bf2a923`; this bullet records what was decided then and states no current requirement.
- Operator-facing questions are written in French (source: `agents/team_lead.md`
  "Request intake and clarification", rule 6): every clarification question and
  every operator decision (OD-*) the Project Lead forwards to the operator is
  in the operator's conversation language, French; committed artifacts stay in
  English per `AGENTS.md` "Language".
- Operator decisions are answered by delegation (source: new profile
  `agents/operator_delegate.md`, `agents/team_lead.md` "Operator decisions
  (OD) — delegated answering and follow-up report", `agents/spec_specialist.md`
  "End-of-cycle OD report", `AGENTS.md` "Team workflow"): the Project Lead
  batches all open ODs to the `operator_delegate`, which answers each with the
  option marked `recommended` (an OD without one goes back to the real
  operator); the Project Lead compiles the OD follow-up report marked
  "determine before next run" and hands it at the end of the cycle to the
  `spec_specialist`, who folds the decided modifications into the governing
  spec under the blob-pin procedure.
- The team workflow starts with a clarification loop (source: `AGENTS.md`
  "Clarification loop", `agents/team_lead.md` "Request intake and
  clarification", `agents/analyst.md` §0): the Project Lead frames the request
  with the `spec_specialist`, then the `analyst` poses every open question to
  the operator as multiple-choice questions (numbered options plus a free-text
  option, relayed by the Project Lead) until the analyst has none; the normal
  sequence (spec first, then plan, plan-review, approval, implement, review,
  validate) starts only after that loop closes.
- The run entry phase comes from the act, never from a default the parser supplies
  (source: `spec/acpgen_and_monitor.spec`, section 11.2; plan `C2b`): `--phase` loses
  its argparse `choices` and its `dev` default on every action, `sandbox run` and
  `issue-token` gain the flag, a `sandbox_run` token binds the phase it was issued for
  (a mismatch spends the token), and the refusal that echoed the operand is replaced by
  `phase must be dev or prod.`. Help is pinned at 80 columns for the six phase-bearing
  pages, so `--help` no longer follows `COLUMNS` and no line exceeds 80 there.
- The dependency-advisory consultation covers the six sources `agents/itso.md`
  section 1 makes mandatory, and its zero-advisory headline is withdrawn (source:
  `spec/acpgen_and_monitor.spec`, plan section 8's `itso` row; review finding
  `B-1`). `docs/dependency-advisories.md` now carries NVD/CVE (CPE discovery plus
  one version-scoped query per CPE name), GitHub Security Advisories, OSV, the
  CISA KEV catalog, vendor advisories (Oracle, python-oracledb, PSF, PyCA,
  Microsoft MSRC) and EPSS, each with its feed, a UTC timestamp and a control row.
  The answer for the 13 pinned distributions is **one advisory in scope, not
  zero**: `CVE-2018-20225` on `pip` 26.2.1, tagged disputed by `cve@mitre.org`,
  CVSS v3.1 7.8 HIGH, every pip version affected with **no fix version**,
  exploitable only with `--extra-index-url` and only while the requested name is
  absent from the public index; the mitigation it carries is the
  `--require-hashes` gate of both locks, which makes a substituted wheel fail on
  its digest. The ten distributions with no vendor advisory channel are stated as
  a gap, and the record still takes no security verdict.
- Operator decisions (OD) are pre-checked by the Project Lead before being posed to the operator (source: `agents/team_lead.md`, Strict Decision Rules, rule 6): an OD fully determined by an active rule (the precedence list, `agents/` role profiles, `AGENTS.md`, the governing spec) is auto-resolved and recorded in the run state and the spec's OD annotation as `auto` with the determining rule cited, without prompting. An OD carrying a role-endorsed "recommended" option (Architect or ITSO recommendation, or a team_lead / spec_specialist ruling) is also auto-resolved by always following the recommended option, recorded as `auto (recommended, <role>)`; only ODs that neither a rule nor an endorsed recommendation resolves are asked. An OD is never posed with a "recommended" option that violates an active rule (an ITSO zero-tolerance finding is accepted as-is, never informally excepted).
- The Project Lead is delivery-first (agile) (source: `agents/team_lead.md`, Strict Decision Rules, rule 7): the first pass delivers POC 1 and reviews do not systematically refuse a present, demonstrable POC. An error or blocking finding from any team member is never bypassed (resolved, mitigated with evidence, or formally risk-accepted via the primary thread), but delivery is never held hostage: a blocking finding unresolved past the environment threshold (6 h dev, 24 h prod) triggers an intermediate version carrying the finding as a documented reservation (owner + reopen condition), instead of blocking longer.
- The Product Designer must design and verify for all screen sizes, not one practical width (source: `agents/product_designer.md`, §1 principle 9): smallest supported viewport (mobile ≥ 320 px, CLI 80 columns) up to large/ultrawide displays (CLI 200+ columns), relative units and breakpoints, no horizontal overflow at any size; review evidence recorded at multiple sizes (§5).
- The orchestrator run entry carries a `phase` field (`dev` by default; `--phase {dev,prod}` on `create`/`start`; `orchestration/state.py` adds the column idempotently). In `dev` phase the Project Lead may bypass non-critical issues to prove the concept (POC), each bypassed issue still recorded as a reservation (owner + reopen condition); critical and ITSO zero-tolerance findings are never bypassed in any phase, and `prod` allows no bypass (source: `orchestration/state.py`, `orchestration/__main__.py`, `agents/team_lead.md` rule 8). **Superseded in part by the `Changed` entry above (`v1.17`):** `--phase` carries no parser default any more (an absent operand records `default`, an explicit `dev` records `explicit`), `start RUN_ID` refuses the flag instead of accepting it, `sandbox run` and `issue-token` carry it, and the store adds `phase_source` beside `phase` in one transaction - so "adds the column idempotently" now names two columns, and "`dev` by default" is the **declared** default bounded by `SE-2` rather than an argparse default.
- Blocking ITSO findings are pinned into the requirements: each blocking finding ships its normative rule wording (RFC 2119, stable ID, acceptance check), which the spec_specialist folds into the governing spec via the approval gate; the spec gate (team_lead rule 11) then forces a spec_specialist pass before the next phase, so implementation reads the rule as a requirement instead of rediscovering it at review (source: `agents/itso.md` §6, `agents/spec_specialist.md` §2).
- Generalized to all roles: before review, every specialist's blocking findings must be pinned into the governing spec via the spec_specialist (normative RFC 2119 wording, stable ID, acceptance check), and the spec gate forces a spec_specialist pass before the next phase so implementation reads the rule as a requirement (source: `AGENTS.md` Planning, "Pin findings into the requirements before review"; security instance in `agents/itso.md` §6).
- Speed-first generation is a first-class requirement (source: `agents/team_lead.md`, Strict Decision Rules, rule 9): independent steps/consultations run in parallel waves with no artificial delays; the MCP surface must stay responsive under the stress of concurrent generation (read-only, stateless per request); per-step and per-MCP-call latencies are measured and recorded in the run state, and a measured regression is a finding. Speed never overrides security (rule 2).
- Integration policy is default-branch aware. `AGENTS.md` (task branches and
  releases, git hygiene, commit and push) no longer mandates `master`: the
  integration target is the repository's default branch (`main` here), resolved
  as explicit branch argument, then `git ls-remote --symref origin HEAD`, then
  `git symbolic-ref refs/remotes/origin/HEAD`, then a coded `DeliveryError`,
  matching the contract of `orchestration/delivery.py`. `merge --no-ff`, push
  and verification are unchanged, and the approval rules are untouched.
  Source: `spec/acpgen.spec` (M0 documentation truth-up, plan revision v3).
- One release authority (source: `spec/acpgen_and_monitor.spec`, Part A §20 V1,
  V2 and V4). `delivery.spec_release()` resolves
  `spec/acpgen_and_monitor.spec` through the single module constant
  `AUTHORITY_SPEC_PATH`; no reader names a second specification file, and every
  other file under `spec/` declares a `Component version` row that
  `SPEC_VERSION_RE` cannot match, so exactly one file answers the version
  question. The frozen seam clause now freezes the mechanism (the pattern) and
  not the path; the three test path constants and the two operator messages
  were repointed in the same landing. `python -m orchestration deliver
  --release` still takes no argument. Asserted by `tests/test_spec_authority.py`
  with a planted second `Version` row.
- Specification truth-up, content and identifiers (source:
  `spec/acpgen_and_monitor.spec`, Part A §5.2 `R-A-01`, §16.8 and §16.12): one
  closed label set with one shape per label and `TOOL <name>` superseded on both
  render paths; absent fields print `-` and a missing timestamp `--:--:--`; one
  requirement identifier per amended block with one RFC 2119 keyword and one
  acceptance check; the renderer reassigned to `v1.15`; Part A §13 rows for
  `v1.10`, `v1.11`, `v1.14` and `v1.15` keyed by subject. The `v1.12` token now
  has three carriers, each named in the note. Asserted by
  `tests/test_spec_truthup.py`.
- Part C leaves the release authority for its own normative home (source:
  `spec/acpgen_and_monitor.spec`, the `## Part C` pointer; The translation is
  lossless against the removed slice as a one-shot, commit-pinned record; it is
  not a live assertion.
- Part B §7 records the `select` norm before the code that emits it (source:
  `spec/acpgen_and_monitor.spec`, Part B §7 `R-A-11`): the closed key map, the
  header literal, the three status words with one spelling each, the two empty
  sentences, and the width and refusal rules cross-referenced to §5.2 items 8,
  12 and 16 instead of restated. Requirement identifiers only: no version token
  and no §13 row, so a Part B landing cannot breach §20 V1 or V6.
- Code-dependent specification text (source: `spec/acpgen_and_monitor.spec`,
  Part A §5.2, §12, §13, §16.8 and §16.12): the console width rule as a soft
  budget of 80 columns with a preserved-token floor and a three-step clip
  order, the four §5.2 state sentences, the `DB-20` and `DB-23` rule sentences,
  the corrected tracked-`tests/` sentence, and the §12 unmet list that now
  distinguishes delivered from still-unmet.
- The orchestration component moves from `1.11.0` to `1.15.0` (source:
  `spec/acpgen_and_monitor.spec`, Part A header row, §13 and §16.12; the
  coupling rule the same landing writes): the component value is the highest
  delivered capability amendment id, so it moved in one commit with the rule
  that derives it. `python -m orchestration --version` prints
  `python.exe -m orchestration 1.15.0`; the single historical carrier is the
  `S1-02` record, which keeps its quote. **Superseded by `v1.17`:** the value is
  now `1.17.0` (`python.exe -m orchestration 1.17.0`), moved by the run-entry-phase
  amendment under the same coupling rule and recorded in `S1-23`; `S1-02`'s quote
  is untouched.
- One transcript renderer for four surfaces (source:
  `spec/acpgen_and_monitor.spec`, Part A §16.8 `R-A-02`): `views.transcript_text`,
  `transcripts.render`, `render_text_line`, `views.follow_transcript`,
  `external.render_external_text` and the GUI live tail produce byte-identical
  lines for one record set at equal width, and `format_tail_line` is gone. One
  record is one physical line: control bytes, `\n`, `\r` and `\t` are removed or
  collapsed inside `clip()`. A record whose kind the label set does not name
  takes `UPDATE` (it was uppercased before), a missing `USAGE` counter prints
  `-` (it printed `?`), and a tool title that resolves nowhere prints
  `id=<toolCallId>`. Width is one `fit(line, width)` step: 80 columns for
  `transcript`, `--follow` and the MCP tool, the pane's column count for the
  GUI, and no width by default.
- `acpgen generate --target all` writes the whole tree of §11 in one atomic
  publication (source: `spec/acpgen_and_monitor.spec`, Part B §11, §12 and
  §13): `out/ddl`, `out/load` **and** `out/odt`, one report table, one
  `manifest.json` naming the three phases and one `os.replace` publish. `all`
  is also the default, so a plain `generate` produces the three phases, and
  `deploy --dry-run` over that tree plans the ODT steps. The summary count is
  the number of files the tree holds, asserted from the tree rather than pinned
  as a numeral. Nine committed L3/L4 assertions were re-pinned in the same
  commit.
- Governance registration (source: `spec/acpgen_and_monitor.spec`, Part A §20
  V4 read with `agents/`): `spec_specialist` is registered at four sites, in
  `AGENTS.md` (role table and the planning list) and in `docs/team-workflow.md`
  (canonical-model name list and role-gatekeeping table), replacing a bullet
  that cited a test file which does not exist. The Part C ownership line names
  the `developer` as accountable owner and the `itso` as redaction reviewer.
  `AGENTS.md` gains the standing blob-pin rule and the re-pin procedure.

### Fixed

- **The gate record of act A's `D-18` instance now states measured facts**
  (source: `spec/acpgen_and_monitor.spec`, act A of the orchestrator-GUI
  remediation plan, `R-5`; record:
  `docs/tasks/acpgen-v2.3.0-closure.md` §12.3, corrections `F1`, `F4`, `F5` and
  `F6` of
  `docs/plans/orchestrator-gui-remediation-act-a-review.md`). The
  divergent-span census is replaced by one measured over the twelve printed
  texts — a table of sixteen spans, seven on the mint side and nine on the
  amendment side, three of them verbatim at fragment granularity — closing the
  false "nine spans, five verbatim, these four" count (`F1` of the act-A
  review); `R-A-27`'s `*Check:*` cell now reads the punctuation the authority
  carries, commas and "none of them names", with no colons on either side, and
  names the ungrammatical sentence that dropped comma leaves as the
  `spec_specialist`'s to repair (`F4`); the operator row reads **unsigned**,
  because no artefact carries an operator statement naming
  `2027-02-20T00:00:00Z` and the plan's `OD-18` row puts the re-issue being made
  without a new decision of the operator's in the column of acts act A does not
  authorise, so `SE-2` reads `EXPIRED - re-decision required` and `AC-R34`'s
  second and third limbs stay red on four intervening authority writes, limb 5
  green on this record's cells and on nothing else; the three gate verdicts are
  marked as session claims with no `SG-*` or `DG-*` literal in any file but this
  note and no `SEC-A-*` one in more than three (`F6`); the deviation from
  `D-18`'s declared §12.2 is stated with its ground; the `AC-R09` plants and the
  environment of both suite readings are carried as evidence; `closure.md:110`
  no longer reads the `SE-2` acceptance as discharged (`F5`); and the register
  gains the review's blocking `SEC-A-01` plus `F3`, `F7`, `SEC-A-20`,
  `SEC-A-21`, `SEC-A-22`, `SEC-A-23`, `SEC-A-18`, `SEC-A-19` and `F1` with their
  owners, beside a paragraph that says what this pass closes and what it leaves
  open. No byte under `spec/` moves, no finding is paid by a delegate, and no
  gate is called green.

- Three committed regressions in the human-readable mirrors are repaired
  (source: `AGENTS.md`, "Language"; commit `08c61a6`). All
  four mirrors also carried a dead link to `spec/orchestrator_gui.spec`, withdrawn
  from `spec/` at `bf2a923`; it is replaced by a sentence that states the
  withdrawal and points at the mirror that remains. No `.spec` byte moves.

- Redaction closes the two residues the previous build registered as admissible
  (source: `spec/acpgen_and_monitor.spec`, Part A §16.8 `R-A-03`; both closures
  implement what that item already asks for).
  `BLK-REDACT-OPEN-KEYS`: the dict-key stage was an exact-membership test
  (`str(key).lower() in SECRET_KEYS`), so `{"set-cookie": "opaque"}` kept its
  value while `set-cookie: opaque` in **text** was masked. It is now
  `transcripts.is_secret_key()`, a full match of the **same** derived alternation
  the text stage builds from the authority's nine names, so `-` normalises to `_`
  and a prefix is reached: `{"client-secret", "set-cookie", "X-Api-Key",
  "client_secret", "my_client_secret", "proxy-authorization"}` all mask, and
  `{"session", "tableName", "private_key"}` stay readable (no closed name, no
  shape). `BLK-REDACT-PROSE-VALUE`: a letters-only value after a bare scheme word
  stayed readable; `looks_like_credential()` now masks a letters-only token of
  eight characters or more that carries an uppercase letter after position 0 or a
  run of four consecutive consonants, so `Basic dXNlcjpwYXNz` →
  `Basic ***REDACTED***` while `Basic authentication`, `Digest algorithm` and
  `Basic auth` stay readable. The rule is **structural, not a Shannon-entropy
  threshold**, and that is measured: over the same two classes English words land
  at 2.25-3.57 bits and base64 reads at 2.66-3.91, so a threshold masks prose and
  keeps values at random. Evidence:
  `tests/test_orchestration_redaction.py::DictKeyFamilyTest`,
  `::BareSchemeLettersOnlyTest` and `::ClosedResidueTest` (each with its
  withdrawn-rule control), plus the re-scoped key-set agreement in
  `tests/test_spec_blob_pin.py` (`DECOY_NAMES` lost `auth_token` — a closed name
  that now masks by design — and gained `session`). No `spec/` byte changed and
  the reviewed blob did not move; the closure record is
  `docs/tasks/acpgen-v2.3.0.md` sections 4.7 and 5.
- `--raw` prints through the redaction gate (source:
  `spec/acpgen_and_monitor.spec`, Part A §16.8 `R-A-03`):
  `orchestration/views.py`'s raw branch prints
  `json.dumps(redact(entry["record"]))`, so a transcript written **before** the
  argv rule landed no longer shows its secret under `--raw`, and no surface prints
  a line whose fields `redact()` would change. On a file the current writer
  produced `redact()` is idempotent, so `--raw` stays byte-identical to the stored
  JSONL (measured: fresh artifact identical, pre-fix artifact masked). Evidence:
  `tests/test_orchestration_redaction.py::RawSurfaceRedactsTest`.
- A sandbox run's child works in the sandbox worktree (source: the v2.3.0
  implement pass, `K-3`; `spec/acpgen_and_monitor.spec` §19.1): `execute_step`
  resolved `store.sandbox_for_run(run_id)` for the environment only, so the
  child inherited the console workspace as its `cwd` while §19.1 says the
  sandbox path. The start call site now hands the backend
  `sandbox.resolve_contained(workspace, row["path"])` for a sandbox run and the
  console workspace for any other run, with no column added and no specification
  clause amended. Evidence: the seam assertion plus the child's own recorded
  `cwd` through `execute_step`, one sandbox run and one ordinary run
  (`tests/test_orchestration_sandbox.py`).
- The per-run `acpgen gui` token is no longer republished in documentation:
  `docs/tasks/L7.md` printed a run's `secrets.token_hex(16)` value verbatim and
  now prints `<32 hex characters, redacted>`.
- The renderer's identifier in this file is `v1.15`, not `v1.12`: the `v1.12`
  attribution was the duplicate-token reading `T1b-1` repaired, and §16.12 keeps
  `v1.12` for version embedding.
- The plan's `v1.12` occurrence numeral is the measured one: 8 occurrences before
  the rename and **3** after it, not 2 (`docs/plans/acpgen-and-monitor-plan.md`
  §4.4, both the prose and the table row).
- Documentation truth-up (task M0, `docs/tasks/M0.md`): the stale references to
  the merged-away `spec/agent-control-plane.spec` and `spec/acp1.spec` now
  point at `spec/acpgen.spec` with the PART qualification (Part A for the
  control plane, Part B for the mapping generator), and each repaired document
  carries a specification-history line. Files:
  `docs/releases/v1.1.0.md`, `docs/releases/v1.7.0.md`,
  `docs/tasks/agent-control-plane.md`, `docs/tasks/live-tail.md`,
  `docs/tasks/agent-control-plane-v1.6-v1.7.md`, `docs/tasks/acp1.md`,
  `docs/tasks/vibe-acp.md`.
- `README.md`: the wheel install example no longer names the stale
  `acpgen-0.1.0-py3-none-any.whl` but uses a wildcard over the version
  declared in `spec/acpgen.spec`, and the workflow-console section no longer
  claims that only `discover` and `select` are implemented: all eight commands
  are registered and an unlanded one exits 1 with
  `Error: <cmd> is not implemented in this build`.
- `docs/releases/v2.2.1.md`: acceptance criterion 7 is quoted from
  `spec/acpgen.spec` as "yield a compliant RDV" instead of "yield a compliant
  ACP".
- Source: `spec/acpgen.spec` (M0 documentation truth-up, plan revision v3).
- `docs/orchestration.md` and `docs/team-workflow.md` also stop claiming that
  only `discover` and `select` are implemented, and the `deliver` row now
  records that `--release` takes no argument (version read from the
  `spec/acpgen.spec` header, Part A §11.1). Source: `spec/acpgen.spec` (M0
  documentation truth-up, plan revision v3).
- Five generator defects confirmed on the committed goldens before the change
  and fixed in one commit (source: `spec/acpgen_and_monitor.spec`, Part B §10,
  §10.3, §11 and §15.6): `DB-1` a Python tuple repr reached the `first_seen`
  projection of every link load file (12 repr lines per file before, 0 in every
  committed `.sql` after, with the business key projected through
  `KEEP (DENSE_RANK FIRST ORDER BY LOAD_DTS, CDC_SCN)` and the hub and link
  grouped by the hash key alone); `DB-3` and `DB-19` the ordering and dedup
  chain; `DB-20` and `DB-23` are now refused with a coded error naming the
  object from the model path, so `validate` and `generate` fail identically and
  the two refusal strings render through the existing `presentation` tokens
  (`presentation.py` was not edited). The five committed `manifest.json` files
  were regenerated **once**, by a regenerator with `--plan` and `--write` and a
  round-trip test; acceptance is a recompute-on-disk check over every entry, and
  no committed golden file was added or removed. A token-shape scanner asserts
  that no generated `.sql` carries `.` followed by `(`, a `[` or `]`, or a bare
  `None`/`True`/`False`. Covered by `tests/test_acpgen_sql_validity.py`.
- `docs/tasks/L0.md`, `docs/tasks/L3.md`, `docs/tasks/L5.md`,
  `docs/tasks/B-L1a.md`, `docs/tasks/A2.md` and `docs/tasks/S1.md` corrected in
  place where the implementation falsified them: `acpgen/gui.py` is no longer
  absent and the GUI denylist test is no longer skipped; `--target odt` no
  longer refuses and `--target all` is three phases, not two; the `OD-L5-1`
  record states what the later decision closed; `select --interactive` is
  implemented rather than refusing; and the component version reads `1.15.0`,
  not `1.11.0`. Their own historical measurements keep their commit and their
  host, and one dead specification link in `L0.md` was repointed. **Superseded by
  `v1.17`:** the component now reads `1.17.0`, and the design corpus's own
  historical measurements are untouched by that move.

- **The console's read tier is served on loopback, read-only** (source:
  `spec/orchestrator_gui.spec` v2.1, section 14; plan of record
  `docs/plans/orchestrator-gui-v3-plan-review.md`, artefact `L1` = `W1a` +
  `W1b`): `python -m orchestration web --port 0` serves one page over the console
  state on `127.0.0.1` only, behind a store gate that answers `ENFORCED`,
  `DEGRADED` or `UNMEASURED`, fails closed and admits a degraded store only with
  `ORCHESTRATOR_GUI_ALLOW_DEGRADED_STORE=1` (the literal `1`, refused before any
  bind). `python -m orchestration.web.reader --root PATH` prints what the console
  prints, through a `mode=ro`, `query_only` opener that takes no lock and
  recovers nothing. Every response carries exactly five fixed security headers
  and the console's own CSP literal, reads them off a literal set rather than the
  module's own constant, and carries no `Server` banner; `Host` is mandatory,
  `Origin` is checked when present, a non-loopback bind is refused before a
  socket exists, and the page shows each run's recorded phase without any way to
  change it. A store it cannot read - a hot journal, a writer past
  `busy_timeout`, a schema it cannot parse - is refused closed with one fixed
  `503` body and one masked stderr line. See
  `docs/tasks/orchestrator-gui.md`.

### Removed

- One component, with its code, tests, specifications and every mention of it
  (`S1-41`).
- `spec/orchestrator_gui.spec` is **withdrawn from `spec/`** by the `v2.3.0`
  release cut (source: `spec/acpgen_and_monitor.spec`, Part A §2 and Part B
  §20.2 `V7`, `V9`, `V10`; plan decision `D-12`, operator authorisation `Q4` of
  `docs/plans/acpgen-v2.3.0-release-cut-plan.md`). As written, component v1.2
  required a container-served web surface and a network listener, which Part A §2
  forbids, a literal loopback bind and a token in a body against `V7`/`V9`, and a
  read-only state mount (`R-OG-4.3`) against the presence-inference migration of
  `orchestration/state.py`. It is not in force and no surface it described exists
  in this build: it re-enters only through its own normative gate, as a Part A §2
  amendment, and nothing in this cut schedules, builds or tests any part of it.
  Its derived mirrors `spec/orchestrator_gui.md` and `spec/orchestrator_gui.fr.md`
  are not withdrawn here - they belong to the run that maintains them, and they
  are carried as a residual of that run in the release cut's task note. Reason and
  text are recorded in `docs/tasks/acpgen-v2.3.0-release-cut.md`.

- `spec/acpgen.spec` is retired (source: `spec/acpgen_and_monitor.spec`, Part A
  §20 V4; the authority switch above). It is not restored and not recreated:
  the 2489-line merged text stays recoverable from the object store
  (`git cat-file blob 0a51818c...`, also reachable as
  `git show 97924a0:spec/acpgen.spec`) and the 292-line `acpgen2` proposal it
  briefly held stays at `32a998d:spec/acpgen.spec`. The retirement is what makes
  the uniqueness control enforceable: `grep -rl '^| *Version' spec/` returns
  exactly one file. Recorded in `docs/README.md` and
  `docs/tasks/spec-authority.md`; superseded citations are marked in place by
  the correction-notice convention, and the `CHANGELOG.md` occurrences above
  stay as frozen history.

### Security

- **The `SE-2` re-issue is withdrawn rather than made, and the instant a
  recorded decision set stands** (source: `spec/acpgen_and_monitor.spec`, Part A
  `R-A-14`; the remediation plan's §3.1.1 and §9; the act-A review's blocking
  finding `SEC-A-01`). Act A had written `Expiry (UTC)` as
  `2027-02-20T00:00:00Z`. The plan reserves that re-issue to the operator,
  prints no instant of its own, and lists, among the acts approving act A does
  not authorise, that the re-issue be made without a new decision of the
  operator's; no artefact ever carried one. The operator was asked to sign it,
  name another instant inside `(A2, 2027-03-06)`, defer it or withdraw it and
  gave no answer, and a delegate signs no formal acceptance, so the fail-closed
  course was taken at `18774c6`: the cell returns to `2027-02-06T00:00:00Z`,
  byte-identical to its state at `5b4e5b0`, in the three carriers `AC-27`
  compares, with the other five fields untouched. The paragraph under the record
  states the withdrawal and corrects a fact the bullet below records: the firing
  write is `24ccdaf`, not `af15a06` — it is the first authority write after
  `a0354c3` and the one that widens the security clause set by landing `###
  11.5` and its seven clauses, while neither write edits `R-A-12` to `R-A-14`.
  `SE-2` still reads neither live nor discharged, and re-opening it stays the
  operator's own act. Authority blob `58cd2caf…` / 3733 lines; the spec gate,
  the design gate and the ITSO verdict are owed at that blob, the verdict stays
  `WITHHELD`, and plan act B is held, not approved. No id is minted and no
  keyword is added by the write.

- **The accepted risk `SE-2` is re-issued with exactly one field changed, and
  the security clause set widens by one declared heading** (source:
  `spec/acpgen_and_monitor.spec`, Part A §11.2 `R-A-14` and the new §21). The
  acceptance had expired: under the content reading its earlier event (b) fired
  at `af15a06`, the first authority write after the landing that wrote the cell
  (`a0354c3`) touching `R-A-12`..`R-A-14`, so `Expiry (UTC)` moves to
  `2027-02-20T00:00:00Z` — strictly later than the act A landing and strictly
  earlier than `SE-1`'s `2027-03-06T00:00:00Z` ceiling. The other five fields are
  transcribed byte-identically in the three carriers `AC-27` compares (the
  authority, `docs/releases/v2.3.0.md` §6.1 and
  `docs/tasks/acpgen-v2.3.0-closure.md` §12.1), which supersedes the ceiling
  figure recorded in this section's `dev`-default bullet. `SE-2` reads neither
  live nor discharged; its re-issue is the operator's decision and no delegate
  signs one; and the security verdict stays `WITHHELD` at the new blob because
  the consultation set is still incomplete, so no advisory is called closed and
  no consultation clean. **Superseded in part by the `Security` entry above
  (`18774c6`):** the re-issue this bullet records is withdrawn rather than made,
  `Expiry (UTC)` returns to `2027-02-06T00:00:00Z` in the three carriers, and
  the firing write is `24ccdaf`, not `af15a06`.

- The security verdict is re-issued at the blob this version ships, and it is
  `WITHHELD` (source: `spec/acpgen_and_monitor.spec`, the `v2.3.0` release cut;
  `agents/itso.md` §1 and §3). The authority was written again at `a0354c3`, so
  the grant issued at `ce646b64…` / 3298 is void; the `itso` re-read the nine
  declared security headings and the dependency closure at
  `2df8299c…` / 3304, and the token is `WITHHELD` for one reason only — the CISA
  KEV catalog (three official URLs) and the PSF advisory pages (three
  `python.org` paths) were refused at a second pass, and §1 makes an unreached
  source a blocking default. `CVE-2026-145817` (setuptools through `84.2.1`,
  exclusion-pattern bypass, CVSS 4.0 `5.7` / 3.1 `4.7`, `CWE-176`, no fix
  published, no EPSS score) is carried for the first time and dispositioned
  non-exploitable on measurement — no exclusion declaration in the tree, `0`
  non-ASCII tracked paths, no publish path — and left open. The records that
  still bound `ef668c20…` / 3237 as current, and claimed a grant at it, are
  corrected in the same landing, and no record claims a closed advisory or a
  clean consultation. Recorded in `docs/tasks/acpgen-v2.3.0-release-cut.md`
  §7.5-§7.6.

- The shipped `dev` default of the run entry phase is declared rather than
  implicit, and bounded by one accepted risk with an absolute ceiling (source:
  `spec/acpgen_and_monitor.spec`, Part A §11.2 `v1.17` and `R-A-14`): a run created
  with no `--phase` records `phase_source = 'default'`, line 1 of `orchestration
  status` marks it `(default)`, a pre-landing row reads `(unrecorded)`, and the
  acceptance `SE-2` bounds the residual scope at **8** items with
  `Expiry (UTC) 2027-03-06T00:00:00Z` plus three earlier events — the first
  landing whose authority `Version` row is not `v2.3.0`, any `spec/` write
  touching `R-A-12`/`R-A-13`/`R-A-14`, and the first bypass taken with no recorded
  reservation. `SE-2` authorises no bypass act, cures no finding and waives none:
  rule 8's reservation precondition stays normative and unenforced, its only
  carrier is the closure note's per-landing table, and the domain remains
  unenforced at rest (`DB-08`); a stored `explicit` proves no act (`DB-10`), and a
  token spent by a refused phase mismatch is indistinguishable from one consumed
  by a successful call (`DB-18`). The second accepted risk, `SE-1`, is carried in
  `docs/releases/v2.3.0.md` for the first time. Evidence and the pair of blob pins:
  `docs/tasks/acpgen-v2.3.0-closure.md`.
- The closed key set of `R-A-03` is matched as a **name family**, never as a list
  of literals (source: `spec/acpgen_and_monitor.spec`, Part A §16.8 `R-A-03`):
  `transcripts.is_secret_key()` full-matches the same derived alternation the text
  stage builds from the authority's nine names, so a hyphenated or prefixed
  spelling of a closed name masks its value wherever it appears — in a dict key
  exactly as in a line — and a name outside the family masks only when its value
  carries a shape. This closes `BLK-REDACT-OPEN-KEYS`: `{"set-cookie": "opaque"}`
  no longer stays in the clear, and no `spec/` write was needed, because the names
  still come from the item and a widening of the norm still reaches both stages at
  the next import. The scope of the closed set is stated rather than implied: flag
  spellings outside it (`--pwd`, `-P`, `/password`) stay readable, because the
  norm closes nine key names and sanctions only the `--`/`-` form. Evidence:
  `tests/test_orchestration_redaction.py::DictKeyFamilyTest` (with the withdrawn
  exact-membership stage as its control) and `tests/test_spec_blob_pin.py`, which
  now asserts every closed name in its hyphenated and prefixed spellings.
- The argv form of a secret is masked by position (source:
  `spec/acpgen_and_monitor.spec`, Part A §16.8 `R-A-03`, widened in the same
  write as the key set): `transcripts.redact()` masks the element that follows a
  list element that is nothing but a closed key name in flag form (`--password`,
  `-password`, `--password=`, `--db-password`), so an argv carried as a JSON array
  - `{"command": ["deploy", "--password", "hunter2"]}` - is masked in the stored
  JSONL, on `--raw`, on the MCP tool, on `--follow` and in the GUI live tail.
  Before this, the pair carried no shape on either leaf and `hunter2` survived
  every one of those surfaces, with no fixture in `tests/` encoding the shape.
  Evidence: `tests/test_orchestration_redaction.py::ArgvArrayTest`, one fixture
  per flag spelling, one prose negative, and a red-before-green control.
- The closed key set of `R-A-03` is nine names, `cookie` added: `set-cookie: …`
  is now masked in text form on every surface, as plan §4.8 required and the
  eight-name set made unsatisfiable. The key stage was an exact-membership test at
  that landing, so the hyphen-family **dict key** `{"set-cookie": …}` stood as the
  residue `BLK-REDACT-OPEN-KEYS`; the closure pass replaced that stage with a
  name-family full match and the residue is closed (see the `Fixed` and `Security`
  entries above). The spec write
  moves the blob: `authority@39d7620b` → `authority@8fc1bd41`, 3074 → 3079 lines,
  and the pin, its heading set (`### 16.8` enumerated) and the redaction tests
  move with it. No verdict is carried over to the new blob.
- Redaction is one invariant across the reset path and the delta path (source:
  `spec/acpgen_and_monitor.spec`, Part A §16.8 `R-A-03`): `monitor._tail_reset`
  renders `redact(record)` for every element, `views.transcript_text` redacts
  what it reads, and no surface -- CLI pretty path, `--follow`, MCP tool, GUI
  live tail -- prints a line whose fields `redact()` would change. The masked
  form `key: ***REDACTED***` is norm text and is asserted at the entry points.
  Two residues were registered with codes instead of being waived —
  `BLK-REDACT-OPEN-KEYS` and `BLK-REDACT-PROSE-VALUE` — and both are closed by
  code in the `Fixed` entry above.
- Sandbox spawn environments are default-deny (source:
  `spec/acpgen_and_monitor.spec`, Part A §19): `sandbox.spawn_env` hands the
  child the eleven-name allowlist plus a **run-scoped** display grant, never the
  console environment, and the grant travels through the console's own store and
  is deleted when the run ends. The display refusal is defined rather than
  adjective: a `:N` unix socket is local, `localhost:N`, `127.0.0.1:N` and
  `[::1]:N` are forwarded displays that require the grant, any other host is
  refused, and `XAUTHORITY` is granted only together with a display grant. The
  refusal never echoes the value, because a `DISPLAY` can carry a host name.
  Covered by `tests/test_orchestration_sandbox.py` and
  `tests/test_orchestration_state.py` (set equality over
  `child.keys() == ENV_ALLOWLIST | granted`, both granted and ungranted).

### Added

- Documentation conventions in `docs/README.md`: an evidence-status banner
  template for notes whose claims are not reproducible in this history, and a
  specification-history line template for notes written before the two specs
  were merged. The banner is applied to `docs/tasks/acp1.md`,
  `docs/tasks/acpgen-v2.2.md`, `docs/tasks/acpgen-v2.2.1.md`,
  `docs/tasks/acpgen-v1.9-gui.md`, `docs/tasks/acpgen-v1.12-v2.3.md`,
  `docs/releases/v2.1.0.md`, `docs/releases/v2.2.0.md`,
  `docs/releases/v2.2.1.md`; their claims are kept unchanged and marked as
  intent, not evidence.
- Task note `docs/tasks/M0.md`: audit commands with their before/after results,
  per-file change list, banner template text, tester re-run checks and the
  proposed CHANGELOG entry.
  Source: `spec/acpgen.spec` (M0 documentation truth-up, plan revision v3).

### Changed

- The spec header `Version` (`spec/acpgen.spec` top table) is now the single
  source of truth for the release version: `acpgen.__version__` mirrors it
  (test-enforced) and `orchestration deliver --release` no longer takes a
  `vX.Y.Z` argument — the flag reads the version from the spec header
  (`delivery.spec_release`); auto-delivery falls back to it when the run
  request has no `release vX.Y.Z` marker. acpgen bumped to 2.2.1.

### Added

- Version embedding in both apps (`spec/acpgen.spec` §16.12 / §20): the
  `orchestration` console now has `orchestration/__init__.py: __version__`
  (1.11.0), a `--version` CLI flag, and a Help > About dialog in the
  monitoring GUI; `acpgen` aligns `__version__` on the release line (2.2.0),
  gains a `--version` flag, and its web GUI gets an `/about` page. Both About
  surfaces show the constructor line
  `FPS Mobility and Transports - DBBI`.
  Tests: `tests/test_version_embedding.py`.

- acpgen CLI ergonomics (`spec/acpgen.spec` §5.1): `-h` is now accepted at the
  top level and on every subcommand, and `--verbose`/`--no-verbose` is accepted
  both before and after the subcommand (per-command flag wins). The
  `acpgen` console script is reinstalled editable (`pip install -e .`) so it
  no longer runs a stale site-packages copy. `.gitattributes` forces LF
  line endings on commit.

- Spec amendment acpgen Part B v2.3 (`spec/acpgen.spec` §6.1): the
  `source.active_tables` list is the list of CDC **source objects** — a view
  or a table; a table is its own active source and its native constraints and
  unique indexes feed business-key inference in `suggest` (decision D-O).
- `acpgen discover --verbose` now logs at DEBUG level the connection identity
  (dsn/user/password_env name, never the password), the visible schema
  objects, and the raw `oracledb.Error` on failure (`spec/acpgen.spec` §5.1).

- `acpgen discover` no longer fails when a configured active table is outside
  the view's visible base-table lineage: it warns and uses the configured
  table as-is (the configured `active_tables` list is authoritative,
  `spec/acpgen.spec` §6.1 v2.3 amendment). The "unavailable in schema" error
  now only fires for keys matching no object of the schema at all.
- `acpgen --conn` is resolved relative to the workspace and containment-checked:
  absolute paths and `..` escaping the workspace are refused with a non-zero
  exit, so agent-driven runs cannot point at an arbitrary credentials file
  (`spec/acpgen.spec` §5.1). Tests: `tests/test_acpgen_v23_cli.py`.

- Implemented acpgen Part A v1.10/v1.11 (`spec/acpgen.spec` §16.10/§16.11) on
  `task/agent-control-plane-v1.10-v1.11`: ACP backend stderr is captured on a
  reader thread, classified (error/warn/info, config noise = warn), written to
  the run transcript and surfaced in the monitoring GUI snapshot and live-tail
  pane (`HH:MM:SS <- message`); Runs/Threads tab headings are clickable
  display-only sorters; the GUI and the configured server set are vibe-only.
  Tests: `tests/test_agent_control_plane_l5.py` (`L5V110V111Test`).

- Spec amendment acpgen Part A v1.11 (`spec/acpgen.spec` §16.10 display
  format): backend diagnostics render as the main information in the GUI
  live-tail pane, `HH:MM:SS <- message`, newest at the bottom, with the same
  `... truncated ...` cap as the transcript tail.

- Spec amendment acpgen Part A v1.11 (`spec/acpgen.spec` §16.11): the
  monitoring GUI Runs tab (`id`, `kind`, `created`, `paused`) and Threads tab
  get the same clickable sortable column headings as the main agent list
  (display-only reorder), and the backend scope is narrowed to Vibe/vibe-acp —
  all Codex/codex-acp references read as Vibe.

- Spec amendment acpgen Part A v1.10 (`spec/acpgen.spec` §16.10): ACP backend
  stderr must be captured, classified (error/warn/info; known-noise config
  warnings are warn), and surfaced in transcripts and the monitoring GUI,
  with offline tests using a stderr-emitting fake backend — closes the gap
  where real Codex diagnostics (e.g. "unrecognized configuration settings")
  were invisible to the test suite.

- Spec amendment acpgen Part B v2.2 (`spec/acpgen.spec` §6.1): `discover`
  snapshots source **tables** as first-class objects alongside views (each
  object carries a `kind` field), `select` gains `--kind view|table|all`, and
  `source.active_tables` may reference a table as well as a view.

- Implemented the acpgen Part B v2.2 table-discovery delta
  (`spec/acpgen.spec` §6.1) plus operator decisions D-N/D-O: the snapshot
  lists tables and views in one pinned, sorted ordering (name, then kind);
  `source.active_tables` keys are validated kind-matched against the schema
  objects and the "unavailable in schema" error names the offending keys;
  `acpgen select --kind view|table|all` (default `all`) filters the
  selectable pool while other kinds keep their flags; tables use their
  native constraints and unique indexes with no lineage walk or transposition
  (D-O, also applied by `suggest` when scoring table business keys); the
  micro-batch watermark falls back to the configurable
  `cdc.fallback_ts_column` when `cdc.change_ts_column` is absent from a source
  object, failing closed when neither exists (D-N). Tests:
  `tests/acceptance/test_acpgen_discovery.py`,
  `tests/acceptance/test_acpgen_selection.py`,
  `tests/acceptance/test_acpgen_model.py`.

- `orchestration agents kill <id>` (spec agent-control-plane v1.8, §6.6/§9.3a):
  operator-authorized termination of a registered agent process tree, managed
  or external (process-scan). Applies the same pid-reuse guard as `interrupt`
  (live pid must match the registered kind and masked command) before
  terminating. `orchestration/agents.py` stays read-only; the kill lives in
  `orchestration/control.py`. The monitoring GUI gains a "Kill agent" button
  (Ctrl+K) next to Interrupt/Prune, behind a modal `default="no"` dialog
  (§16.9.3). Tests: `tests/test_agent_control_plane_kill.py`.

- Agent-monitoring GUI v1.9 amendments (`spec/acpgen.spec` Part A §16.8/§16.9.2/
  §16.9.3): the live-tail and Transcript pretty panes (and all read-only text
  panes) never overflow horizontally — `wrap="word"`, vertical scrollbar only,
  no horizontal scrollbar or xscroll hook; the Transcript pretty pane
  auto-scrolls with new entries using the same `following` semantics as the
  live tail (`yview_moveto(1.0)` at the bottom, `paused — scrolled up (scroll
  to bottom to resume)` indicator otherwise); the Kill button is a required
  element of the action strip (Interrupt, Kill, Prune). Tests:
  `tests/test_agent_control_plane_l5.py` (v1.9 cases).

- acpgen v2.2.1 residuals (`spec/acpgen.spec` Part B v2.2.1, branch
  `task/acpgen-residuals`): the initial-load SQL uses INSERT for keys missing
  from the target instead of `MERGE` (negative test pinned); `TO_CHAR` hash
  expressions are NLS-pinned for stable hashes; micro-batch rows sharing a
  `CDC_TS` watermark are tie-broken by `CDC_SCN`; new configurable
  `cdc.watermark_overlap_seconds` sets the micro-batch re-read window; a
  single `LOAD_RULES` rule table is shared by the generated SQL and ODT
  artifacts. Tests: `tests/test_acpgen_security.py`,
  `tests/test_acpgen_v23_cli.py`.

### Fixed

- `python -m orchestration deliver` failed with "not something we can merge"
  when the task branch had not been pushed to origin yet: it merged
  `origin/<branch>` unconditionally. It now falls back to the local task
  branch (with a log line) when `origin/<branch>` is absent after fetch
  (`docs/orchestration.md` "Delivery").
  Test: `tests/test_orchestration_delivery.py`
  (`test_deliver_falls_back_to_the_local_branch_when_not_on_origin`).

- `python -m orchestration agent-monitoring` dispatched to the pre-rename
  module name `orchestration.gui`; it now lazily imports
  `orchestration.monitoring_gui`, so the command reaches the GUI (or the clean
  "tkinter is not available" / "No display available" errors) instead of a
  spurious ImportError path. Stale `orchestration.gui` references in
  `tests/test_agent_control_plane_l5.py` updated to `monitoring_gui`.

- Spec Part B text aligned to v2.2.1 (`spec/acpgen.spec`): header bumped to
  v2.2.1, §18 `password_env` handling rewritten per decision D-A (fail-closed,
  interactive prompt only on an explicit TTY flag), §19 marked deferred per
  decision D-B, §17 resolved-assumption annotations added. Security pinning:
  `tests/test_acpgen_security.py` asserts the GUI binds loopback only and
  sweeps output for redaction.

### Changed

- The two specs are merged into a single `spec/acpgen.spec` with two separated
  parts: **Part A** = agent control plane (former `spec/agent-control-plane.spec`
  v1.8), **Part B** = acp1 mapping generator (former `spec/acp1.spec` v2.1).
  Each part keeps its own §1–§19 numbering; cross-part references are qualified
  ("Part A §6.6", "Part B §5"). All doc/code references updated.

- The desktop monitoring command is renamed `gui` → `agent-monitoring`
  (`python -m orchestration agent-monitoring [--interval SECONDS]`); spec,
  docs and tests updated.

- Agent-monitoring GUI: all agent-list columns (`id`, `tag`, `kind`, `pid`,
  `source`, `last_seen`, `running`, `command`) are now sortable by clicking
  the column heading (second click toggles direction; `pid` numeric). Display
  only, no registry writes. Spec: `spec/acpgen.spec` Part A §16.2 (v1.8).

- Spec Part A §16.4 (v1.8): every monitoring-GUI change now requires a
  `product_designer` review covering both functionality (reachable,
  understandable, efficient) and aesthetics (hierarchy, spacing, ttk look)
  before integration.

- `agents/product_designer.md`: the role must now run a **local version** of
  any user-facing deliverable and verify hands-on the logic, user paths,
  visual aspect and controls — including for CLI-only interfaces (real
  commands, exit codes, output readability, states), with evidence recorded.

- `orchestration start --max-retries` fix loop: a failed `review` now re-queues
  `implement` (findings fed back into the implement prompt) instead of re-running
  `review` on the same commit, so the agent corrects the work and the review runs
  again on the new result. The retry budget still bounds the whole loop.
  Tests: `tests/test_orchestration_auto_retry.py`.
- `orchestration create` now reports "operator chose fresh over resume" when the
  resume-vs-fresh prompt is answered interactively (it previously printed
  "non-interactive default" in both cases). Test:
  `tests/test_agent_control_plane_l6.py`.

### Added

- `spec/acpgen.spec (Part B)` v2.1 implementation (plan tasks T1–T7, L1–L7): new `acpgen`
  commands `suggest` (DV 2.1 proposal algorithm with confidence scores, never
  overwriting `origin: user` entries), `validate`, `generate --target
  ddl|load|odt|all` (control table, hub/link/satellite/MSAT/ESAT/RTSAT/PIT/Bridge
  DDL, load SQL, ODT scripts, credential-free `manifest.json`), `deploy
  --dry-run`, `diff`, and a loopback-only `gui` web front-end. Task note:
  `docs/tasks/acp1.md`. Tests: `tests/acceptance/test_acpgen_model.py`.

### Added

- `spec/acpgen.spec (Part A)` v1.6/v1.7 implemented (no longer spec-only):
  CLI `transcript --follow` (tail -f equivalent, pretty lines only, redacted at
  read time, exit 130 on Ctrl+C, incompatible with `--raw`), GUI agent detail
  with depth-limited cycle-safe process subtree and parent chain (§16.9.1, zero
  registry writes), on-demand GUI "Prune registry" button (§16.9.3), §18
  resume-not-duplicate `create` via a `request_hash` identity key with a
  pinned non-interactive-default fresh-run prompt, and v1.7 dev sandboxes
  (`orchestration/sandbox.py`: `sandbox create/list/run/stop/remove`,
  `sandboxes` table, minimal allowlisted spawn env, removal-time containment
  re-check with symlink rejection, `agents prune` reclaims orphaned sandbox
  rows, MCP `orchestration_sandboxes_list` plus the mutating
  `orchestration_sandbox_create`/`_run`/`_stop`/`_remove` gated by the §9.4
  one-time token (`issue-token --sandbox NAME sandbox_<action>`; §2 carve-out
  spec edit). Tests →
  `tests/test_agent_control_plane_l6.py`, `tests/test_agent_control_plane_l7.py`.
- Automatic delivery by the console (`orchestration/delivery.py`): when a
  `start` run completes on a `task/*` branch, the console merges the branch
  into `master` with a `--no-ff` commit (temporary worktree), pushes, verifies
  `origin/master` via `ls-remote`, and cuts the `vX.Y.Z` release branch +
  annotated tag when the request contains `release vX.Y.Z`. Manual equivalent:
  `python -m orchestration deliver [--release vX.Y.Z] [--no-push]`;
  `start --no-deliver` opts out. The console still never commits — step
  prompts now instruct the agent to commit on the task branch with the
  Mistral Vibe trailer. Tests: `tests/test_orchestration_delivery.py`.
- Operator escalation when auto-retries are exhausted: in
  `start RUN_ID --max-retries N`, a step that still fails after all N retries
  escalates once per step to the operator on a TTY (the attempt's `questions`,
  or a synthesized guidance question) and runs one final operator-guided
  attempt with the answers fed back into the prompt; skipping every question
  aborts the run, without a TTY the questions are printed and the run stops.
  A step that eventually passes lets the run continue to the end.
- Auto-chaining in `start RUN_ID --max-retries N`: when the run reaches the
  `approval` step and the last `plan-review` attempt `passed`, the console
  approves it automatically and continues into `implement` instead of
  stopping for a manual `approve`. Without `--max-retries` the approval gate
  is unchanged.
- Operator prompting in the auto-retry loop: an ACP attempt can now end its
  `OUTCOME` with `"questions": [{"question": "...", "choices": [...]}]` when a
  decision belongs to the operator. In `start --max-retries N` on a TTY, the
  console prompts for each question (numbered choices or free text, Enter to
  skip) and injects the answers into the next attempt's prompt; without a TTY
  the questions are printed and the run stops. `orchestration.backends.
  outcome_questions` normalizes the field; `agent.last_questions` carries it
  out of `run()` (`run()` still returns `(status, result)`).
  Tests: `tests/test_orchestration_operator_questions.py`.
- `python -m orchestration start RUN_ID --max-retries N [--acknowledge-uncertain]`:
  in-process auto-retry loop — a failed step is re-attempted up to N times with
  the previous failure fed back into the next prompt (correction loop), and a
  run already sitting on a `failed` step is re-queued first; `uncertain` steps
  require `--acknowledge-uncertain`. Default `N=0` keeps the previous
  stop-on-failure behavior. Covered by `tests/test_orchestration_auto_retry.py`.
- `spec/acpgen.spec (Part A)` v1.7 (implemented, released in v1.7.0): dev sandboxes over
  ACP (§19) — console-created git worktrees under `build/worktrees/`, one
  managed ACP agent each, registered in the console's own registry with the
  full guardrail chain, §5.1 transcripts, and the §16.9 UX reused; lifecycle
  commands `sandbox create/list/run/stop/remove`. ITSO read-only review:
  approve-with-changes — no dedicated git user needed (shared identity +
  Mistral Vibe trailer); observations incorporated (minimal spawn env,
  removal-time path containment re-check, Windows permission caveat, shared
  OS identity note).
- `python -m orchestration create vibe "REQUEST"`: new `vibe` run kind driving
  `vibe-acp` explicitly (the run's kind selects the ACP backend; `create codex`
  and `create acp` are unchanged). Docs examples now use `create vibe`.
- `python -m orchestration drop RUN_ID [--transcripts]`: deletes a run with its
  steps, attempts and tokens (refused while an attempt is running); `--transcripts`
  also removes the run's captured transcript directory. Tests →
  `tests/test_agent_control_plane_vibe_kind.py`.
- Renamed the generic step machinery away from the codex brand (backend-agnostic
  since vibe-acp is the default): `CODEX_STEPS` → `AGENT_STEPS`,
  `CODEX_TASKS` → `STEP_TASKS`, `codex_prompt` → `step_prompt`, status labels
  "Codex thread/turn" → "ACP session/turn". The `Codex` backend class and the
  `create codex` kind keep their name (real Codex App Server fallback).
- Retry correction loop: `step_prompt` now feeds the step's own last
  failed/uncertain attempt back into the prompt ("Previous <step> attempt
  (failed) — correct it in this attempt"), so `retry RUN_ID plan-review`
  tells the agent what to fix instead of rerunning blind. Tests →
  `PromptFeedbackTest`.
- Robust structured-outcome parsing (`backends.parse_outcome`): an explicit
  trailing `OUTCOME: {"ok": ..., "summary": ...}` line is preferred, then the
  whole message as JSON, then the last decodable JSON object carrying
  ok+summary. The step prompt now asks for that final `OUTCOME:` line, so
  vibe-acp turns that answer in prose (e.g. long plan-reviews) no longer fail
  with "did not return a structured result". Used by both the VibeAcp and
  Codex backends. Tests → `ParseOutcomeTest`.
- ACP dialect handling for the vibe-acp backend: `agents discover` falls back
  from `thread/list` (Codex App Server) to `session/list` (standard ACP), and
  `agents interrupt` sends `session/cancel` to vibe-acp workers (instead of
  `turn/interrupt`). Tests → `tests/test_agent_control_plane_dialect.py`.

- `spec/acpgen.spec (Part A)` v1.6 (implemented, released in v1.7.0): UX amendments —
  selecting an ACP agent shows the process subtree running underneath
  (§16.9.1), `transcript --follow` as the CLI `tail -f` equivalent (§5.2/§8),
  kill/prune as explicit GUI actions (Interrupt + on-demand Prune, §16.9.3),
  and incremental, resumable generation from a spec file starting from
  existing local state (§18); launch example added to `docs/orchestration.md`.
- Vibe ACP backend (`orchestration/backends.py`): new `VibeAcp` session layer
  driving `vibe-acp` over stdio with the standard ACP protocol v1
  (`initialize`, `session/new`, `session/prompt` with streaming
  `session/update` chunks, `session/cancel`, `session/load` for resume,
  `session/set_mode` `accept-edits` on the write step). It is now the default
  agent backend when `vibe-acp` is on `PATH` (`codex app-server` remains as
  fallback); `agents discover` lists `vibe-acp` as a configured server. Long
  turns print a heartbeat line every `HEARTBEAT_SECONDS` (60 s).
  Tests → `tests/test_agent_control_plane_vibe_acp.py`.
- v1.5 live tail of `spec/acpgen.spec (Part A)` (normative §16.8): the L5
  monitoring GUI gains a live tail — selecting a transcript (run/step/attempt
  or external source/thread) streams its new lines, the `tail -f` equivalent,
  into the left pane below the transcript list. Incremental byte-offset reads
  (`transcripts.read_transcript_from`, `read_from` in `external`), append-only
  rendering with a 1000-line cap and cumulative elision marker, rotation or
  truncation reset reloading the last 200 lines, torn-line hold-back,
  redaction at read time, poll purity (single `tail_error` field, offset
  unchanged on error), static scans extended to `external.py`; tests →
  `tests/test_agent_control_plane_l5_tail.py`.
- Best practices for git and ACP runs, documented in `docs/git-acp-practices.md`
  and summarized in `AGENTS.md` ("Git hygiene and long-run practices"): push
  task branches early and often, no force-push on shared branches, `master`
  integrated with `--no-ff` merge commits, no automatic deletion of merged task
  branches, and version branches `vX.Y.Z` persisted on the remote (branch +
  tag) once authorized.
- Long-turn heartbeat in `orchestration/backends.py`: a silent ACP turn prints a
  `still running` progress line every `HEARTBEAT_SECONDS` (60 s) so clients
  with a no-output timeout (~12 min, e.g. the 720 s `JsonRpcException`) do not
  cut the connection; interrupt via `turn/interrupt` is unchanged. Tests →
  `tests/test_agent_control_plane_heartbeat.py`.

### Changed

- Integration policy: `master` is now merged with `--no-ff` instead of
  fast-forwarded, so every approved task integration appears as an explicit
  merge commit in the commit graph (`git log --graph`, IDE Log view) instead of
  looking like unmerged parallel lanes. Published history is never rewritten.

- Agent runs no longer require the Codex CLI: the worker agent is `vibe-acp`
  (Mistral Vibe in ACP mode), authenticated through the launching environment
  (e.g. `MISTRAL_API_KEY`); this removes the 401 on `api.openai.com` when no
  OpenAI credential exists on the machine.

- `python -m orchestration agents prune [--json]`: refreshes the agent
  registry against a live process scan, then deletes rows whose pid is gone,
  so `agents list` no longer accumulates `not running` entries. Detected
  processes are never touched (read-only, like `agents detect`).

- L1 of `spec/acpgen.spec (Part A)`: a local agent control plane for the
  orchestration console. The Codex App Server client now captures a redacted,
  best-effort ACP transcript per attempt under
  `.acp-orchestrator/transcripts/<run>/<step>/<attempt>.jsonl`, explored with
  `python -m orchestration transcript RUN_ID STEP [--attempt N] [--raw]
  [--last N]`. New `agents detect [--json]` and `agents list` commands
  read-only detect running agent processes (Codex App Server, `codex-acp`,
  `vibe-acp`, ACP runtimes) and keep a per-workspace registry in
  `.acp-orchestrator/state.sqlite3`; control stays managed-only through the
  `require_managed` guardrail. Standard library only, offline synthetic tests.

- `spec/acpgen.spec (Part A)`: specification of the agent control plane
  (ACP transcript explorer, process detection, agent registry, control
  guardrails, MCP server, external transcript readers, L4 control-plane
  extensions, and the L5 local monitoring GUI; v1.4).

- L2 of `spec/acpgen.spec (Part A)`: `python -m orchestration mcp`, a
  stdlib-only stdio MCP server exposing six read-only tools
  (`orchestration_list_runs`, `orchestration_status`, `orchestration_show`,
  `orchestration_transcript`, `orchestration_agents_detect`,
  `orchestration_agents_list`) with the same plain-text rendering as the CLI;
  `orchestration_stop`/`resume`/`retry` are listed but always refused with
  `isError`, directing the operator to the CLI.

- L3 of `spec/acpgen.spec (Part A)`: read-only external transcript readers
  (`orchestration/external.py`) for Codex rollouts (`~/.codex/sessions/**`,
  resolved via `session_index.jsonl` by exact filename suffix) and Vibe session
  journals (`~/.vibe/logs/session/unified/<id>/journal/*.jsonl`), exposed as
  `transcript --external {codex,vibe} [--thread ID] [--raw] [--last N]` and
  through the MCP `orchestration_transcript` tool; output is pattern-redacted
  at read time; home root is overridable with `ACP_AGENT_HOME`.

- L4 of `spec/acpgen.spec (Part A)`: a generic ACP client in
  `orchestration/acp.py` (`AcpTransport` raw-line tap + `AcpClient` with an
  `allowed_methods` allowlist that structurally forbids control methods on
  read-only sessions; `backends.Codex` delegates to it unchanged), ACP server
  discovery with `agents discover [--json] [--command NAME=ARGV]` (`initialize`
  + `thread/list` only, per-server failures reported, heartbeat of live managed
  rows), managed-agent interrupt with `agents interrupt AGENT_ID`
  (pid re-verification against a live scan, recorded spawn argv, never a
  signal), one-time two-phase confirm tokens for the mutating MCP tools via
  `issue-token RUN_ID {stop,resume,retry} [--step S] [--ttl 300]
  [--acknowledge-uncertain]` (only the sha256 of the token is stored; claim is
  atomic), and gzip rotation of large transcripts with
  `rotate-transcripts [--max-bytes N] [--dry-run]` (running attempts skipped,
  `0600` preserved, `read_transcript` falls back to the archives).

- L5 of `spec/acpgen.spec (Part A)` (spec v1.4): `python -m orchestration
  gui [--interval SECONDS]`, a local desktop monitoring GUI (tkinter, stdlib
  only) over the control plane — `orchestration/monitor.py` holds a headless
  `MonitorModel` whose single worker thread owns the sqlite `Store` (polls are
  read-only, `agents discover` runs on demand only), and `orchestration/gui.py`
  is a thin tkinter view (agent list, Threads/Runs/Transcript tabs, status bar;
  WCAG 2.2 AA target, keyboard-operable). The only state-changing GUI action is
  the managed-agent interrupt behind a modal `default="no"` confirmation dialog
  (`views.status_lines` gained `recover=False` for the read-only poll). No
  network listener, no credentials, no signaling of foreign processes; web
  interfaces remain out of scope. `agents prune [--json]` is now specified
  (spec §6.5). Offline synthetic tests only; 70 tests OK.

- `docs/team-workflow.md`: per-client guide for using the team workflow (Codex,
  Claude Code, Mistral Vibe, Google Antigravity, generic subagents), linked from
  `AGENTS.md` and `README.md`.

- `docs/README.md` (documentation index) and `docs/orchestration.md` (guide for
  running the team workflow with the `python -m orchestration` console commands
  and ACP manifests).

- `docs/team-workflow.md`: "Model selection" section — where each AI client
  (Mistral Vibe, Codex, Claude Code, Google Antigravity) defines its model; the
  repository pins no model.

- Cites `spec/acpgen.spec (Part A)`.

- Add a Designer role for visual direction, user interaction, and accessibility
  on tasks with design impact.
- Add a Documentalist role and Markdown documentation contributions for tasks
  and version deliverables.
- Add ITSO and Functional Analyst profiles to the Codex team.
- L1 of `spec/acpgen.spec (Part B)`: installable `acpgen` CLI, read-only Oracle metadata
  discovery with deterministic JSON snapshots and optional profiling, and offline
  source selection from a file, the console, or both.

- A Python requirements file and PowerShell instructions for creating the virtual environment and running the tests.
- A local Python console to monitor, stop, resume, and retry Codex and ACP workflow steps, with persistent attempt history and explicit Codex plan approval.
- A Codex team workflow with team lead, architect, Oracle DBA, developer, and tester roles, explicit user approval before implementation, and independent verification.
- `AGENTS.md`: agent instructions (autonomy, requests via `./spec/`, changelog, verification, out-of-scope decisions, commit and push).
- `CLAUDE.md`: imports `AGENTS.md`.
- `CHANGELOG.md`: this file.
- `spec/acpgen.spec (Part B)`: specification of the `acpgen` console application (CDC_view metadata → Data Vault 2.1 model, suggestion algorithm, DDL/SQL/ODT generation, ODT deployment).

### Changed

- `spec/acpgen.spec (Part B)` v1.1 (draft): security hardening per the ITSO read-only
  review (approve-with-changes, findings F1–F7, no blocking finding) —
  `conn.yaml` permission rule and fail-closed env-secret behavior, `--conn`
  containment check, logging never contains secrets (`acpgen.log` `0600`),
  ODT credentials read at runtime only and never written into `out/`
  artifacts, test-environment cross-reference. No dedicated git user or
  service identity required.

- `docs/orchestration.md`: new "Keeping the machine awake during long runs"
  section with the Windows `powercfg /change standby-timeout-ac 0` and
  `powercfg /change monitor-timeout-ac 60` tip for unattended monitoring
  sessions (GUI, `status --watch`).

- Renamed the `designer` role to `product_designer` (`agents/product_designer.md`):
  a hybrid UX/UI role combining UX (logic and user paths) and UI (visual aspect
  and controls). Updated all references in `AGENTS.md`, `README.md`,
  `docs/team-workflow.md`, the other role profiles, the orchestration prompts in
  `orchestration/backends.py`, and `tests/test_orchestration.py`.

- L4 of `spec/acpgen.spec (Part A)`: the mutating MCP tools
  (`orchestration_stop`/`resume`/`retry`) now accept an optional one-time
  `token` argument issued by the CLI `issue-token` command; without a token the
  refusal is unchanged (byte-identical to L2), with a valid token the action is
  applied atomically in one transaction.
- Role profiles in `agents/` now carry an explicit gatekeeper governance model:
  each role owns one quality dimension and blocks on unresolved findings, with
  escalation through the primary thread. Documented in `docs/team-workflow.md`
  ("Role gatekeeping").

- Delegate through one shared profile per role using generic subagents.
- Maintain each role description and instructions in a single profile under
  `agents/` and delegate through generic subagents given the role ID and the
  exact profile path. No generated per-client role adapters are kept in the
  repository.
- Share the team workflow and role profiles across Codex, Claude Code, Mistral
  Vibe, and Google Antigravity.
- Integrate approved tasks through individual branches, keep rejected tasks on
  their original branch, and create version branches from verified integration
  commits.
- Deliver early testable previews while approved development continues.
- Gather read-only input from every available specialist before drafting a plan.
  Prefer successive consultation waves and carry role findings into plan review.
- Expand the Oracle DBA role into a DBA/DWH Specialist covering multiple engines,
  Raw Data Vault, and data pipeline orchestration. Refocus the Project Lead on
  delegation, delivery coordination, and reporting observed activity.
- Document PowerShell commands to build, install, and launch the `acpgen` package
  introduced in L1 of `spec/acpgen.spec (Part B)`.
- Require a review before user approval of the Codex plan, followed by a review of the final diff and validation of acceptance evidence before completion.
- Scale Codex specialist involvement to the change and link each acceptance criterion to verification evidence.
- `AGENTS.md`: adds the "Language" section (all generated content in English).
- `spec/acpgen.spec (Part B)`: translated to English.
- `CHANGELOG.md`: translated to English.
- `AGENTS.md`: translated to English.
- `AGENTS.md`: adds the "Web requests" section (always allowed, no personal data).
- `.claude/settings.json`: allows `WebFetch` and `WebSearch` without confirmation.
- `.gitignore`: excludes `.venv/`, `__pycache__/` and `*.pyc`.

### Removed

- Remove generated role adapters and their synchronizer from the repository.

### Fixed

- Orchestration step prompt: require the agent's final message to be exactly one
  JSON object `{"ok": ..., "summary": "..."}` (no prose around it) — the vibe-acp
  backend has no `outputSchema`, so a Markdown-only reply failed the step with
  "did not return a structured result".
- Status view and agent registry no longer label a `vibe` run's worker as
  Codex: `status` prints `Vibe session <id>` for vibe runs (the recorded id is
  the ACP session id), and the console-run registry row gets kind `vibe-acp`.
- Vibe ACP backend: auto-answer `session/request_permission` from the managed
  agent with the first offered option instead of refusing with `-32601`, so a
  permission prompt no longer kills the turn (`plan: uncertain`); other
  interactive server→client requests keep the `-32601` refusal. Tests →
  `tests/test_agent_control_plane_vibe_acp.py`.
- Orchestration console: remove the non-spec `load` entry from the ACP command
  whitelist (`load` is a `generate --target` value, not an `acpgen` command), and
  require `.codex/config.toml` only for Codex runs, not for ACP-only runs.
- `docs/tasks/documentation-and-role-profiles.md`: correct the stale role count
  and offline test counts.

### Security

- Require the ITSO to review package versions and advisories for direct and
  transitive dependencies and withhold security approval for confirmed applicable
  vulnerabilities.
- Prohibit direct Oracle access and database credential handling by agents. Run approved database-backed tests through the application.
