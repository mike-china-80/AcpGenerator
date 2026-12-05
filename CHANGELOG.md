# Changelog

All notable changes to this project are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Added

- Human-readable transcript rendering (source: `spec/acpgen_and_monitor.spec`,
  Part A v1.12 amendment, next version): `session/update` payloads (tool calls,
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

### Changed

- Operator decisions (OD) are pre-checked by the Project Lead before being posed to the operator (source: `agents/team_lead.md`, Strict Decision Rules, rule 6): an OD fully determined by an active rule (the precedence list, `agents/` role profiles, `AGENTS.md`, the governing spec) is auto-resolved and recorded in the run state and the spec's OD annotation as `auto` with the determining rule cited, without prompting. An OD carrying a role-endorsed "recommended" option (Architect or ITSO recommendation, or a team_lead / spec_specialist ruling) is also auto-resolved by always following the recommended option, recorded as `auto (recommended, <role>)`; only ODs that neither a rule nor an endorsed recommendation resolves are asked. An OD is never posed with a "recommended" option that violates an active rule (an ITSO zero-tolerance finding is accepted as-is, never informally excepted).
- Integration policy is default-branch aware. `AGENTS.md` (task branches and
  releases, git hygiene, commit and push) no longer mandates `master`: the
  integration target is the repository's default branch (`main` here), resolved
  as explicit branch argument, then `git ls-remote --symref origin HEAD`, then
  `git symbolic-ref refs/remotes/origin/HEAD`, then a coded `DeliveryError`,
  matching the contract of `orchestration/delivery.py`. `merge --no-ff`, push
  and verification are unchanged, and the approval rules are untouched.
  Source: `spec/acpgen.spec` (M0 documentation truth-up, plan revision v3).

### Fixed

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
- `docs/monitoring.md`: documents `python -m orchestration --version`,
  `agents kill AGENT_ID`, the five `sandbox` commands, `acpgen --version` and
  `acpgen gui` (loopback-only, not a console step), and its agent-control
  table is a single table again.
  Source: `spec/acpgen.spec` (M0 documentation truth-up, plan revision v3).
- Consistency sweep of the same defect class (task M0 follow-up): `README.md`
  ("Team workflow" paragraph), `docs/README.md` (git best-practices row,
  previously "fast-forward master"), `docs/orchestration.md` (delivery
  section), `docs/team-workflow.md` (sub-sub-task integration bullet) and the
  `docs/monitoring.md` `deliver` row no longer name `master`; they use the
  default-branch wording of `AGENTS.md`. `docs/orchestration.md` and
  `docs/team-workflow.md` also stop claiming that only `discover` and `select`
  are implemented, and the `deliver` row now records that `--release` takes no
  argument (version read from the `spec/acpgen.spec` header, Part A §11.1).
  Source: `spec/acpgen.spec` (M0 documentation truth-up, plan revision v3).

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

- `docs/monitoring.md`: reference of all command-line monitoring commands —
  orchestration runs, agent control plane (`agents detect/list/discover/interrupt`,
  `transcript`, `rotate-transcripts`, `mcp`, `issue-token`), `acpgen --verbose`
  / `acpgen.log`, and test commands — linked from the documentation index and
  `README.md`. Cites `spec/acpgen.spec (Part A)`.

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
