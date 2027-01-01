# Orchestrator GUI — working specification (English)

> This file is the working specification of the web interface: a run launched on
> it implements what it says, summary and requirements. It carries the `R-OG-*`
> clauses of Part D of `old_spec/acpgen_and_monitor.spec`, amended here for v2.7.0. The
> console's own rules (Part A) still apply.

## What this is

A web interface over the ACP (agent control plane) run flow and the agent role
profiles in `agents/`. It replaces the earlier idea of a local tkinter window.
This cycle the page and the host-side write service run on the host on loopback
only; the container limb was deferred to the next cycle (R-OG-14.5).

## What you can do with it

### Orchestrator

- **orchestration**: the local agent control plane: the `orchestration` console
  (create/start/status/show/stop/resume/retry/approve, agent detection and
  control, sandboxes, transcripts, MCP server, monitoring GUI), the module
  layout, the guardrails, the two-phase tokens, the exit codes and the run
  phase rules.
- The console never waits on stdin: when a step fails with open operator
  decisions, they are printed (`The agent needs operator decisions …`) and the
  run exits 1 in `prod`; in `dev` nothing blocks and the step runs again. To answer at the keyboard, ask
  for it with `start RUN_ID --stdin`. `create` never asks. A failed step is retried up to
  50 times by default (`--max-retries`).
- The console writes each run's plan to `docs/plans/run-<RUN_ID>-plan.md`
  (R-A-54). A run split into increments continues until none is left and is
  delivered only then (R-A-55).
- `create`, `start <spec-file>` and `sandbox run` carry `--phase {dev,prod}`:
  the phase is recorded at run creation (`runs.phase`, provenance
  `runs.phase_source` — `explicit` with an operand, `default` otherwise,
  default value `dev`) and fixed for the life of the run: `start RUN_ID
  --phase …` on an existing run is refused (`Error: --phase is set when the
  run is created; create a new run to change it.`). It reads `  phase
  <value>` on every `list` row and on line 1 of `status`. `issue-token
  --sandbox NAME sandbox_run` requires `--phase`; any other `issue-token`
  operation forbids it.
- The orchestrator is also integrated into the GUI to be able to trigger a flow
  on the .spec or .md files in French and English

### Monitoring

- **Watch**: the list of runs, the status of each step, the attempt history and
  the redacted transcript with a live tail.
- **Control** (mutating, confirmed): stop, resume and retry.
- **Maintain**: rotate and gzip oversized transcripts.

## Flow and agent profile management

- **Watch the flow**: list of runs, per-step status refreshed every second,
  transcript viewer with live tail, everything redacted (`***REDACTED***`).
- **See pending questions**: the open operator decisions (ODs) and
  clarification questions, each with its numbered options and the
  `recommended` option clearly marked. The page only displays them — answers go
  through the `operator_delegate` in the primary thread.
- **Browse the profiles**: every `agents/*.md` role profile with the quality
  dimension it gates. The surface is read-only: no edit, save, upload or draft
  control (R-OG-7.5).
- **Drive the hub**: a REST API (`/api/hub/*`) so an external hub can read the
  aggregated status, fetch the pending interrogations, and monitor the jobs
  (steps, attempts, retries, elapsed time, decisions register). The hub reads
  only: no served route answers a question and none mints or consumes a token
  (R-OG-6.2, R-OG-10.7), and every hub call is logged and redacted (R-OG-10.5).

## Agent key subscription management

An **AI providers** page lists every agent provider present on the machine.
Local to this machine: your subscriptions and your keys are never shared with
a common project.

- **One card per provider** — Anthropic (Claude Code), Google (Antigravity),
  OpenAI (Codex CLI), Mistral (Vibe CLI), OpenRouter (via OpenCode), Qwen
  Code (Alibaba), Kimi Code (Moonshot AI): a "Use this provider" button, the
  installed version, and a "Connected" or "Ready for agents" state.
- **Two authentication modes**:
  - **Subscription**: no key field — the Codex CLI is "subscription only", it
    takes no API key.
  - **API key**: the key area holds no key character and no control — a
    constant masked form (`********`) and, as inert text, the host command that
    sets the key. The key stays on this machine, in a file reserved for your
    account (or in the CLI's config file); it is never re-displayed nor shared
    with a project, and no secret enters the container (R-OG-12.3, R-OG-4.3).
- **Usage tracking**: percentage consumed and reset date (session,
  `weekly_all`, 7-day window, monthly subscription); an exhausted quota
  shows the refusal date and the timestamp of the CLI's last call; when the
  provider publishes no percentage (Antigravity), the hub's own measurement:
  tokens consumed in the current window, estimate drawn from exhausted
  windows, with the run detail.
- **"Test" button**: the number of detected models (0 models when nothing is
  connected).
- **Not-yet-connected agents** (Qwen Code, Kimi Code): connect them in a WSL
  terminal with your own provider CLIs (or a host-side helper script named
  `./host_bridge/agent_clis_setup.sh` if you keep one on the host — this
  repository does not carry it, so its absence is a host-side prerequisite and
  not a missing deliverable), or directly with `qwen`, then
  `kimi login --region global`; once connected, the hub can use them like the
  others. For Kimi, the Kimi for Coding subscription (kimi.com) is not read
  here; API-key mode would show the Moonshot balance.
- **Ollama (local model)**: an "Enabled" card — image
  `ollama/ollama:0.40.21`, running version, NVIDIA GPU, "Stop" button, and
  the OpenAI-compatible API at `http://127.0.0.1:11434/v1` (loopback only:
  Ollama has no authentication; stopping keeps the models). Model list with
  size and quantization; "Measure" probes native tools (native tool call →
  the model can run an agent run; text answer → Discussions only),
  "Download" / "Uninstall" give back or restore its gigabytes. Its models
  serve Discussions and, with measured native tools, agent runs via
  OpenCode — slower and less capable than an online model, for simple tasks
  only.

**New in v2.5.** The five provider controls refused before now act (R-OG-12.4
to 12.6, 13.3, 13.4), the page's actions work on this host (R-OG-16), usage is
read as R-OG-17 says, and ten themes are offered (R-OG-18). A run page shows
its steps, the readable transcript of each one and the plan (R-OG-19). A launch
window picks an agent and a model per step (R-OG-20).

## Version and changelog

| Version | Date | Change |
| --- | --- | --- |
| `v2.9.12` | 2027-01-01 | The request of release v2.9.12: the delegations of a vibe run are recorded live from its ACP notifications and backfilled from its ACP-shaped transcripts, and reported on every served surface — 2D map, 3D view, list and run analysis (R-OG-100, R-OG-64.6, R-OG-64.7, R-OG-64.8); the `reported` flag, the sentence cascade and case 5 are keyed off the one declared `REPORTING_KINDS` set instead of `claude` alone (R-OG-64.5, R-OG-68.6, R-OG-70.5, R-OG-77.2, R-OG-82.6, R-OG-86.4). |
| `v2.9.11` | 2027-01-01 | Fixes found by using v2.9.10: Vibe usage is read with the signed-in plan (R-OG-96.4), a missing `VERSION` file is created (R-OG-24.5), a hyphenated heading is not an increment (R-OG-81.2), read-only steps may read the role profiles (R-OG-24.4), and the decisions file never blocks a delivery (R-OG-98.1). |
| `v2.9.10` | 2026-12-31 | The request of release v2.9.10: the `acp-tasks` block is described once with a literal example, the plan-review gate runs the parser and a step stops after 3 identical failures (R-OG-95, amends R-OG-81), usage comes from one function with a value or a closed reason everywhere (R-OG-96, amends R-OG-89), a delivery done by hand is recorded (R-OG-97, amends R-OG-85), a read-only step never blocks the delivery (R-OG-98, amends R-OG-83), and an uncertain step may change its model with acknowledgement (R-OG-99, amends R-OG-91.2). |
| `v2.9.9` | 2026-12-31 | The request of release v2.9.9: Vibe's usage is read from its own CLI's `/usage` in the measured non-interactive form first, with the app server's `account/read` as the in-source fallback, and the no-reading sentence no longer blames the CLI when it carries `/usage` (amends R-OG-52.3, R-OG-89.1), the polled pages carry an attention banner when a run's open-question count rises from zero (R-OG-92), and a per-event Alerts card sets screen and sound for each of four events (R-OG-93); the WaveMascot-fork mascot personas and remote Telegram-style actions are deliberately not ported (R-OG-94). |
| `v2.9.8` | 2026-12-28 | The request of release v2.9.8: the delivery git child gets the Windows variables git needs and a run whose delivery failed reads `completed, delivery failed` (R-OG-85), Play replays the whole run in the 3D view (R-OG-86), a step page paginates its transcripts on the server (R-OG-87), the console is proven on another git project (R-OG-88), usage is never shown empty (R-OG-89), a plan never gives a task a file the console does not merge (R-OG-90), and the agent and model of a step that has not run can be changed by an audited command (R-OG-91). Amends R-OG-20.3, 29.2, 52, 57, 63.4, 69, 81 and 83. |
| `v2.9.7` | 2026-12-28 | The request of release v2.9.7: the plan declares its tasks in an `acp-tasks` block and plan-review rejects a multi-increment plan that declares neither a block nor the shared serial file (R-OG-81), a helper delegation is labelled `helper (<type>)` instead of `unidentified` (R-OG-82), a failed delivery marks the run `delivery failed` and prints the retry command and waiting commit (R-OG-83), and the 3D view is a real WebGL2 scene with the SVG view as fallback (R-OG-84). Amends R-OG-19.4, 23.1, 29.2, 57, 63.4, 64.1, 68, 76 and 77. |
| `v2.9.6` | 2026-12-27 | The request of release v2.9.6: an operator interrupt stops the run and is never retried (R-OG-74), "Measure" tells whether a local model can hold a step (R-OG-75), the 3D view is a three-dimensional graphic (R-OG-76), each omitted step or link says why, with its evidence (R-OG-77), "Test" reads and stores every provider's models and usage (R-OG-78) and can update the client (R-OG-79), and a model the stored catalogue does not know no longer fails a run before a refresh (R-OG-80). Amends R-OG-8.1, 12.6, 13.4, 20.5, 35.2, 46.1, 63.4, 67.1, 67.3, 69.2, 69.7, 70.1, 70.2, 70.3, 73 and 73.2. The review adds R-OG-73.9: a step that does not write refuses every permission request of an ACP client. |
| `v2.9.5` | 2026-12-17 | The operator's request after v2.9.4: a model of this machine's Ollama is an agent of the console, in Consult and in runs, and the Ollama page's model actions act on large models (R-OG-73). |
| `v2.9.4` | 2026-12-17 | The request of release v2.9.4: the default model of the chosen provider, and every model chosen from a list (R-OG-67), the analysis of a run showing who was invoked (R-OG-68), the 3D view replaying a real run against the declared flow (R-OG-69), a reading of why a run differed from the declared flow (R-OG-70), choosing and adding a target git project from the Launch page (R-OG-71), and Consult's model list and a Consult link in the menu of every page (R-OG-72). The header is unchanged (R-OG-58.6). |
| `v2.9.3` | 2026-12-16 | The request of release v2.9.3: consult any model from the console and keep what is retained for the next specification (R-OG-59), the retained points of the Gemini review of the other screens (R-OG-60), `agy` as an agent of the console over ACP (R-OG-61), a Launch page that shows its defaults and offers one agent and model for all steps (R-OG-62), the map of who talks to whom in which phase, in 2D then 3D (R-OG-63), the record of who really talked to whom in each run (R-OG-64), the runs sorted by column with the newest created first (R-OG-65) and the version shown in the footer of every page (R-OG-66). The amendment of this release is `S1-65` of `old_spec/acpgen_and_monitor.spec`. |
| `v2.9.2` | 2026-12-14 | The request of release v2.9.2: the Runs page shows the runs and no question (R-OG-54), the Questions page holds open questions only (R-OG-55), a question is answered from the page and the answers launch a bug-fix run (R-OG-56, amending the rule that nothing is answered from the page), a run is marked failed (R-OG-57), and the retained points of the Gemini review of the Runs and Providers pages (R-OG-58). The amendment of this release is `S1-64` of `old_spec/acpgen_and_monitor.spec`. |
| `v2.9.1` | 2026-12-14 | The request of release v2.9.1: the theme picker moves to the header of every page (R-OG-51), usage bars for Claude, Antigravity, Codex and Vibe with an Auto-refresh on the Providers page (R-OG-52, amending R-OG-39), and one console per port with a page that matches its server (R-OG-53). The amendment of this release is `S1-63` of `old_spec/acpgen_and_monitor.spec`. |
| `v2.9.0` | 2026-12-14 | The request of release v2.9.0: one mission-control identity for the whole console, a persistent navigation and one design system revised in place (R-OG-47), a Runs page that opens on the state of the environment with an Agent Activity Map, a run page, a Launch page and four pages redesigned in the same language (R-OG-48), an independent design critic and quality assurance (R-OG-49) and a run that resumes by itself after a usage limit (R-OG-50, amending R-OG-37.1). The amendment of this release is `S1-62` of `old_spec/acpgen_and_monitor.spec`. |
| `v2.8.0` | 2026-12-13 | The request of release v2.8.0: a visual refresh of the Launch, Runs and Providers pages that the operator can judge (R-OG-38), the usage of the Providers page read for the whole page on each load and drawn as bars (R-OG-39), the agent and model of every step (R-OG-40), pages that refresh by themselves (R-OG-41), a stricter test of UX and UI with at least three design rounds (R-OG-42), the interpreter advisory re-measured on CPython 3.14.8 or later with SQLite 3.54.0 or later (R-OG-43), UTF-8 kept as the standard (R-OG-44), a shorter test suite that passes whoever runs it (R-OG-45) and a step that waits and does nothing ended and retried (R-OG-46). The amendment of this release is `S1-61` of `old_spec/acpgen_and_monitor.spec`. |
| `v2.7.2` | 2026-12-10 | A correction of release v2.7.1: a step that reports a usage limit stops the run without spending a retry and never overwrites the plan (R-OG-37), the planning prompts carry the cost rules, and the visual brief, the render tool and the task budgets of R-OG-38 are specified for the next refresh. The amendment of this release is `S1-60` of `old_spec/acpgen_and_monitor.spec`. |
| `v2.7.1` | 2026-12-10 | The request of release v2.7.1: a revision of the themes (R-OG-34), a usable Ollama card (R-OG-35) and usage gauges that read (R-OG-36). The ten themes are measured, every failing pair is repaired, the tokens are defined once, the page gets a favicon, and candidate themes (some drawn from the project's context) are offered for the operator to adopt. Nothing else changes: no route other than the favicon route of `R-OG-34.5`, and no control other than the theme picker and the Ollama card's. The amendment of this release is `S1-59` of `old_spec/acpgen_and_monitor.spec`. |
| `v2.7.0` | 2026-12-09 | The request of release v2.7.0: the implementation step runs independent tasks in parallel, one developer agent per task in its own worktree and sub-branch, up to a per-run limit (default 20), merged one at a time into the task branch with the Project Lead resolving conflicts (R-OG-23), and a run can target another registered git project, with the console's profiles overridable and the version read from the project's `VERSION` file (R-OG-24), the version authority moves to this specification (R-OG-25) and verification is faster: checks per task, a sharded suite and parallel reviews (R-OG-26), and every time the pages show is in the viewer's system time zone (R-OG-27) and the readable transcript shows no placeholder line (R-OG-28), and the launch window can deliver at the end, by default (R-OG-29), UTF-8 is the standard everywhere (R-OG-30), and the launch page has nothing disabled for lack of proof (R-OG-31), Claude can run steps as an agent (R-OG-32), and two design specialists, a UX analyst and a UI designer, replace the product designer (R-OG-33). The release authority moves to this file with the amendment `S1-57` of `old_spec/acpgen_and_monitor.spec`, and the UTF-8 standard without any ASCII fold is written with `S1-58` (`R-OG-25`, `R-OG-30`). |
| `v2.6.0` | 2026-12-09 | The request of release v2.6.0: each model field is a combo box fed by the agent's own catalogue (R-OG-20.5), a collapsed section gives any role its own agent and model (R-OG-20.6, R-OG-20.7), every new request begins by creating its task branch (R-OG-21), controls that work and pages that fit (R-OG-22, `S1-56`), the usage read runs on each load of the Providers page (R-OG-17.1), Claude is always listed (R-OG-12.8) and a stop request always closes the run (R-OG-16.5). The product designer profile is rewritten by the operator's authorisation. |
| `v2.5.0` | 2026-12-08 | The request of release v2.5.0: the page's actions work on this host (R-OG-16), usage is read from the provider CLI first (R-OG-17), "Test" and the Ollama model actions act (R-OG-12.4-12.6, R-OG-13.3-13.5), ten themes are offered (R-OG-18), a run page shows its steps, a readable transcript and its plan (R-OG-19), and a launch window picks an agent and a model per step (R-OG-20). The authority's amendment set is `S1-42` to `S1-48`, in three writes: `S1-42` to `S1-46` at the first increment, `S1-47` when `orchestration/web/document.py` landed, and `S1-48` at the end; the working text also states that a step is a row of the run's `steps` and a phase is the run's own `dev` or `prod`. |
| `v2.4.0` | 2026-12-06 | The component's first served cycle: the loopback page, the read views, the host-side write service and the three executable actions. |

## How it runs

This cycle the page and the host-side write service run on the host on loopback
only (`127.0.0.1`), and a non-loopback bind is refused. Every read opens the
console state read-only; the one write service is the only writable opener
(R-OG-14.1, R-OG-14.4). No secret enters a response, a log line, an audit row
or a tracked file (R-OG-8.7).

The container limb — `docker build` from the Dockerfile next to the spec,
`docker run` with the console state mounted read-only and the port published on
loopback only, and the clean shutdown on SIGTERM — was deferred to the next
cycle, which reopens with a digest-pinned image and its vulnerability-scan
record (R-OG-14.5).

## Decisions of the operator for this release

Answered on 2026-12-09 for the open questions of runs `4bd0ee82e6c9` and
`30ab5bcbe71e`. These are decisions, not requirements: the run applies them and
records every amendment it makes.

- **CISA KEV** (`4bd0ee82e6c9`, Q1): answered in this specification instead of by
  a manual consultation. The gap stays recorded, and it reopens at the next
  release or as soon as one of the identifiers is listed. No ACP behaviour
  changes.
- **CPython 3.14.7** (`4bd0ee82e6c9` Q2, `30ab5bcbe71e` Q2): carried. The Windows
  interpreter is 3.14.10, which carries both fixes. WSL still runs `python`
  3.11.16 and `python3.14` 3.14.4, unchanged.
- **Run completion inferred from absent rows** (`4bd0ee82e6c9` Q3): left as is.
  The finding stays recorded with the developer as its owner; no guard this
  release.
- **SQLite 3.50.4** (`4bd0ee82e6c9` Q4): upgrade to 3.54.0 or later, then
  re-measure. This is a host action of the operator: install an interpreter that
  bundles it, and `python -c "import sqlite3; print(sqlite3.sqlite_version)"`
  states the version. The console is not changed for it.
- **Accents** (`4bd0ee82e6c9` Q5): the questions block prints UTF-8, so French
  accents show. The run amends section 5.2 item 8 and `R-A-24` of the authority
  with an `S1` item.
- **Approval of an earlier plan** (`4bd0ee82e6c9`): not applicable, that plan was
  delivered in `v2.4.0`.
- **Container half** (`30ab5bcbe71e` Q1): carried. Out of the cycle: UI and service
  on the host, loopback only (`RS-01`).
- **Degraded-store opt-in** (`30ab5bcbe71e` Q3): carried. Kept as the ITSO admits
  it: host only, off by default, one WARNING line, refused off loopback.

## Requirements

Each `R-OG-*` clause carries its acceptance check. Section numbers below are
this file's; "Part A" and "Part B" name parts of
`old_spec/acpgen_and_monitor.spec`, cited for the console's own rules.

### 2. Scope

**In scope.**

- The `orchestration` console seen from the web: runs, steps, phase, open
  decisions, and the launch of a flow on a `.spec` or `.md` file written in
  French or English (R-OG-11).
- The run monitoring features exposed over HTTP (R-OG-5).
- The agent profiles of `agents/`, read-only (R-OG-7).
- The hub REST reads (R-OG-10).
- The AI providers page with subscriptions and usage; the key area holds no key
  character and no control (R-OG-12).
- The local Ollama model (R-OG-13).
- The served store access and the host-side write service that carry every read
  and the three executable actions (R-OG-14).

**Out of scope.**

- Docker traffic monitoring and inspection for Ollama: refused, because a second
  control would spend the single mutating action of the local surface
  (`docs/tasks/orchestrator-gui.md`).
- A question log written under `docs/`: open decisions live in the console's
  questions register.
- Direct writes under `spec/` from the UI.
- Any payment, cart or live e-commerce action.
- Key characters and the `Replace`, `Save` and `Remove` controls of the provider
  card: the key area holds zero key characters and no control (R-OG-12.3).
- Served token issuance and consumption, and the hub answer route: no served
  surface mints a token or answers a question (R-OG-10.7, R-OG-6.2).
- Profile editing: no key discipline makes a gatekeeping text web-writable
  (R-OG-7.5).
- The image, the compose file, the healthcheck and the SIGTERM limb: deferred to
  the next cycle with their reopen condition (R-OG-14.5).

#### 2.1 Withdrawn ids (v2.1)

These four ids ask nothing in force. Their row states what each one asked, why
it is withdrawn, and where the capability lives now. Their numbers are never
reused: a live id and a withdrawn id together form one dense sequence per
section, so a citation of one of them always resolves to this table.

| Id | What it asked | Why withdrawn | Where the capability lives now |
| --- | --- | --- | --- |
| `R-OG-5.5` | `POST /api/tokens` minted a single-use token for `stop`, `resume` or `retry`, storing only its sha256 | no served surface may mint a token | minted, held and spent by the host-side write service (R-OG-14.3) |
| `R-OG-5.6` | `POST /api/runs/<id>/stop`, `/resume` and `/retry` acted only with a valid, unused, unexpired token | the route only consumed the token withdrawn above | run control behind the same token discipline of the service (R-OG-14.3, R-OG-8.1) |
| `R-OG-7.3` | a profile edit through a draft pane and an explicit confirmation | no key discipline makes a gatekeeping text web-writable | the profile surface is read-only; profile edits stay in the repository (R-OG-7.5) |
| `R-OG-10.3` | `POST /api/hub/questions/<id>/answer` accepted an answer with a single-use hub token | no served surface may mint a token, and the `answered` limb belongs to no surface | answers stay with the `operator_delegate` in the primary thread (R-OG-6.2, R-OG-10.7) |

### 3. Glossary

- **ACP**: agent control plane, the `orchestration` console (`docs/orchestration.md`).
- **Run**: one tracked execution with named steps.
- **OD**: operator decision, a multiple-choice question posed to the operator.
- **Profile**: one role definition file `agents/<id>.md`.
- **Recommended option**: the OD option marked `recommended`.
- **Provider**: a vendor whose agent CLI can run on this machine.
- **Loopback bind**: the listen address `127.0.0.1`.
- **Read-only opener**: the one access path that opens the console state with
  `mode=ro` and never writes (R-OG-14.4).
- **Store gate**: the start-time verdict on the console state, `ENFORCED`,
  `DEGRADED` or `UNMEASURED` (R-OG-4.9).
- **Host-side write service**: the one process that opens the console state for
  writing, reached on its declared local socket (R-OG-14.1).
- **Service token**: the single-use value the write service mints for one run
  control action, holds and spends; it is never rendered (R-OG-14.3).
- **Refused in this build**: contracted here, not delivered this cycle, rendered
  as one `not in this build` row naming its clause (R-OG-13.5).

### 4. Platform constraints (R-OG-4)

- R-OG-4.1 The component SHALL ship as a Docker image built with `docker build`
  from a `Dockerfile` next to this spec: `FROM python:3.14-slim`, a non-root
  user, the application copied read-only, a `HEALTHCHECK` on the loopback status
  route. The image is deferred with R-OG-14.5 (`BLK-IMAGE-PULL`). *Check:* the
  build succeeds and the healthcheck turns healthy.
- R-OG-4.2 The port SHALL be published on `127.0.0.1` only; a non-loopback bind
  SHALL be refused with one `Error: ` line and exit 1, without echoing the
  value. The publication half of this clause is deferred with R-OG-14.5. *Check:*
  `ORCHESTRATOR_GUI_BIND=0.0.0.0` is refused at exit 1 with one `Error: ` line
  and no socket, while the paired loopback start opens its listener.
- R-OG-4.3 The console state SHALL be mounted read-only, and no secret SHALL
  enter the container: not the image, not its environment, not a request it
  serves. The container half of this clause is deferred with R-OG-14.5; its
  opener limb is R-OG-4.7. *Check:* `docker inspect` shows no secret, and a
  planted provider key is found nowhere in the container.
- R-OG-4.4 The server SHALL shut down cleanly on SIGTERM. This life cycle limb is
  deferred with R-OG-14.5 (`BLK-SIGTERM`). *Check:* `docker stop` exits 0 within
  the grace period.
- R-OG-4.5 The UI SHALL meet WCAG 2.2 AA: keyboard-operable, no meaning by color
  alone, focus visible. Rendered pixels are out of reach of this host
  (`BLK-WEB-RENDER`); the in-process limb is asserted. *Check:* a keyboard-only
  pass is recorded in the task note, and the in-process accessibility test
  asserts one `aria-live` region, one `<button aria-pressed>` control, visible
  focus styles and one `<h1>` per page.
- R-OG-4.6 Pages SHALL be static HTML plus minimal same-origin JavaScript, with
  no external URL and no CDN. *Check:* a rendered page loads nothing from a
  non-loopback address, and its markup carries no `https?://` occurrence outside
  a comment, while the paired page carrying one external `<script src>` reddens
  the same scan.
- R-OG-4.7 The read tier SHALL open the console state through one read-only
  opener: a `file:` URI opened with `mode=ro`, `PRAGMA query_only=1` on every
  connection, `busy_timeout` 250 ms, no creation of a missing file, no lock file
  and no recovery, and the store's `application_id` verified before the first
  query. *Check:* on a seeded root the opener opens with `query_only` at `1` and
  a `CREATE TABLE` on it raises `OperationalError`; a root without
  `state.sqlite3` and a store whose `application_id` differs are each refused
  with one `Error: ` line; and the gate corpus (hot journal, unstamped store, a
  concurrent writer past `busy_timeout`, an absent file) fails closed.
- R-OG-4.8 The host SHALL serve every page and every asset from its own origin
  only: no external URL, no CDN, no remote font, and no `<script src>`,
  `<link href>` or `@import` outside the bound loopback authority. The container
  limb of this clause is deferred with R-OG-14.5 (`BLK-IMAGE-PULL`). *Check:* a
  crawl of every served page resolves every subresource URL to the bound
  loopback authority and finds zero `https?://` occurrence outside a comment,
  and the paired page carrying one external `<script src>` makes the same crawl
  fail.
- R-OG-4.9 The start SHALL take a store gate with three verdicts, `ENFORCED`,
  `DEGRADED` and `UNMEASURED`, and SHALL order presence before the verdict: the
  store is found first, measured second, never the reverse. The gate SHALL fail
  closed. `ORCHESTRATOR_GUI_ALLOW_DEGRADED_STORE` SHALL admit the literal `1`
  and nothing else, and SHALL lift `DEGRADED` only. A refusal SHALL happen
  before the bind and SHALL write exactly one `WARNING` line. *Check:* four legs
  on one seeded root: an `UNMEASURED` store with the opt-in at `1` exits `1`,
  writes no `WARNING` and opens no socket; a `DEGRADED` store with the opt-in
  unset exits `1`; a `DEGRADED` store with the opt-in at `1` exits `0`, writes
  exactly one `WARNING` and serves; a planted `ENFORCED` verdict exits `0` with
  zero `WARNING`.
- R-OG-4.10 Every request SHALL carry a `Host` header equal to the bound loopback
  authority; an absent, foreign or foreign-port `Host` SHALL be refused before
  routing. `Origin`, when present, SHALL equal the page's own origin, and SHALL
  be required on every method other than `GET` and `HEAD`. A wrong method on a
  known path SHALL answer `405` with the `Allow` set of that path's own method
  set. Every connection SHALL carry a read timeout and a header-size cap. The
  container limb of this clause is deferred with R-OG-14.5
  (`BLK-IMAGE-PULL`). *Check:* a `Host` naming another port answers `403` before
  routing; a `POST` on a `GET`-only path answers `405` whose `Allow` equals that
  path's declared method set, and answers `403` when `Origin` is withheld; an
  absent `Origin` on `GET /` answers `200`; a header block past the cap answers
  `400` or `431` with no traceback; and a connection that sends nothing is
  closed at the timeout.

### 5. Monitoring over HTTP (R-OG-5)

Read routes are GET and have no side effect (R-OG-5.10). Every read route is
served through the read-only opener of R-OG-14.4.

- R-OG-5.1 `GET /api/runs` SHALL list every run with id, kind, intention, phase
  and creation date. *Check:* rows match the console state.
- R-OG-5.2 `GET /api/runs/{id}` SHALL return the status of the run and of each
  step, refreshed client-side every second. *Check:* fields match the console state.
- R-OG-5.3 `GET /api/runs/{id}/steps/{step}` SHALL return the attempt history of
  one step. *Check:* attempts match the console state.
- R-OG-5.4 `GET /api/runs/{id}/transcript?raw=&last=` SHALL return the redacted
  transcript with a live tail. *Check:* a planted secret
  renders `***REDACTED***`, also under `raw`, and the same body carries a benign
  marker so the absence cannot pass on an empty response.
- R-OG-5.7 `POST /api/transcripts/rotate?max_bytes=&dry_run=` SHALL gzip
  oversized transcripts, under the discipline of
  R-OG-14.2. *Check:* a dry run at `max_bytes` `1` leaves every transcript
  byte-identical, and the paired live rotation gzips the oversized file.
- R-OG-5.8 `GET /api/mcp/{runs_list|status|show|transcript}` SHALL mirror the
  read-only MCP tools with the same redaction (R-OG-14.4). *Check:* the four
  slugs answer `200` and the ten non-mirrored tool names answer `404`, with one
  of those names proven present in `TOOLS`.
- R-OG-5.9 The REST reads SHALL serve machine consumers the same rows the console
  verbs print: every id set and every count SHALL equal the console verb's on
  the same seeded root. Each call SHALL write exactly one masked line to stderr.
  A read SHALL write no `audit` row. *Check:* `GET /api/runs`,
  `GET /api/hub/questions` and `GET /api/hub/jobs` return the id sets and counts
  of the console's run list, its questions register and its step history; one
  stderr line appears per call; the `audit` row count is identical before and
  after; and no served body matches `[0-9a-f]{64}`.
- R-OG-5.10 Every read route SHALL have no side effect: one crawl over every
  served read route SHALL leave the store, the transcripts and the `.lock` set
  byte-identical. *Check:* the `sha256` of the seeded store, the `sha256` of
  every transcript and the sorted set of `.lock` names are identical before and
  after the crawl, while the paired `recover=True` read of the same run creates
  one `.lock` and changes the store `sha256` on a copy of that root.

### 6. Flow and open questions (R-OG-6)

- R-OG-6.1 The main page SHALL show the run list, each step's status refreshed
  every second, and every open OD and clarification question with its numbered
  options and the `recommended` one clearly marked. *Check:* a seeded OD carries
  the marker on exactly one option.
- R-OG-6.2 The page SHALL NOT answer a question: answers go through the
  `operator_delegate` in the primary thread, and no served route answers one
  (R-OG-10.7). *Check:* no page carries an answer control and no route accepts
  an answer.
- R-OG-6.3 `GET /api/od-report` SHALL render the OD follow-up report read-only.
  *Check:* one row per OD entry.
- R-OG-6.4 Open questions SHALL be read from the console's questions register
  (Part A §11.5), which a run fills when it stops on them without reading
  stdin (`R-A-20`), and the run phase SHALL be the one recorded at creation for
  `dev` or `prod` (Part A §11.2). *Check:* the page and `orchestration
  questions RUN_ID` list the same questions, and both carry the phase the run
  was created with.
- R-OG-6.5 The run phase SHALL be shown as recorded by the console (Part A
  §11.2), and SHALL NOT be editable. *Check:* the value matches `status` line 1,
  and the page carries no control that would set it.

### 7. Agent profiles (R-OG-7)

- R-OG-7.1 `GET /api/profiles` SHALL list every `agents/*.md` profile with the
  quality dimension it gates. *Check:* the id set equals the files.
- R-OG-7.2 `GET /api/profiles/{id}` SHALL return the profile's full text.
  *Check:* body equals the file.
- R-OG-7.4 If the authority blob pin moved on disk, the UI SHALL show `pin:
  moved (re-pin required)` read-only. *Check:* a perturbed copy of the authority
  file renders it, and the unperturbed file renders no banner.
- R-OG-7.5 The profile surface SHALL be read-only: no route SHALL serve `POST`,
  `PUT`, `PATCH` or `DELETE` under `/api/profiles`, and no page or asset SHALL
  carry an edit, save, upload or draft control. *Check:* every non-safe method
  under `/api/profiles` answers `405` with its `Allow` set, `POST
  /api/profiles/developer` answers `405`, and a full page walk leaves the
  `sha256` of every `agents/*.md` byte-identical with `git status --porcelain --
  agents/` empty.

### 8. Security and guardrails (R-OG-8)

- R-OG-8.1 Every mutating or outbound action SHALL go through the host-side write
  service of §14 after an explicit confirmation: run control (R-OG-14.3),
  transcript rotation (R-OG-14.2), flow launch (R-OG-11.3), usage reading and
  "Test" at a provider (R-OG-17), and the model actions (R-OG-13.3, R-OG-13.4).
  *Check:* each is refused when the token is withheld and when the confirmation
  is declined, and acts exactly once when both are given.
  Amended in v2.9.6: a client update is such an action (R-OG-79). The automatic
  catalogue refresh of R-OG-80.6 goes through the write service and is the one exception to the
  confirmation.
- R-OG-8.2 The UI SHALL never initiate a process kill or an autonomous stop.
  *Check:* a scan of `orchestration/web/` finds zero `os.kill`, `signal.` and
  `control.` call, and the same scan finds a planted `os.kill(` in a copy of one
  of those modules.
- R-OG-8.3 Transcripts SHALL be redacted at write and at read, with permissions
  `0600`; the mode limb is blocked on this host (`BLK-POSIX-MODE`) and is never
  claimed green. *Check:* planted secrets appear in no response, and a planted
  `os.stat_result` with a widened mode makes the refusal check redden.
- R-OG-8.4 Error responses SHALL carry no local path, credential or environment
  value. *Check:* a forced error is one sanitized `Error: ` line.
- R-OG-8.5 State-changing routes SHALL require same-origin requests. *Check:* a
  `POST` carrying a valid service token and a foreign `Origin` answers `403`,
  and the same `POST` with the page's own `Origin` acts.
- R-OG-8.6 When the host-side write service of §14 is absent, every mutating
  route SHALL answer `503`, write one sanitized `Error: ` line (R-OG-8.4), and
  leave the store byte-identical. *Check:* with the socket absent each mutating
  route answers `503`, exactly one `Error: ` line is written per call, and the
  store `sha256` is unchanged; with the service listening on the same socket the
  same route answers other than `503`.
- R-OG-8.7 No key character and no suffix of length 4 or more SHALL appear in any
  response, log line, audit row, store byte or tracked file, and not one of the
  nine provider key names SHALL be tracked by git. *Check:* a scan over the
  crawl corpus, stderr, the `audit` rows, the store bytes and `git ls-files`
  finds no suffix of length 4 or more of a planted key and no tracked path
  carrying one of the nine key names, while the paired planted key in a served
  body is found, and `git check-ignore` confirms the key file is ignored.

### 9. Logs and exit codes (R-OG-9)

- R-OG-9.1 The server SHALL log to stdout at INFO, DEBUG with
  `ORCHESTRATOR_GUI_VERBOSE=1`, and WARNING and above on stderr. Exactly three
  environment names SHALL be read: `ORCHESTRATOR_GUI_BIND` (R-OG-4.2),
  `ORCHESTRATOR_GUI_ALLOW_DEGRADED_STORE` (R-OG-4.9) and
  `ORCHESTRATOR_GUI_VERBOSE`, each admitting the literal `1` only, each misuse a
  usage error before the bind. *Check:* a refused mutation writes one WARNING
  line, `ORCHESTRATOR_GUI_VERBOSE=2` exits `1` with one `Error: ` line before
  the bind, and a planted fourth environment name changes no served value.
- R-OG-9.2 Exit code SHALL be `0` on clean shutdown and `1` with a sanitized
  `Error: ` line on bind refusal or missing state mount. *Check:* a start without
  the mount exits 1.

### 10. Hub REST API (R-OG-10)

- R-OG-10.1 `GET /api/hub/status` SHALL return the aggregated status of the
  project. *Check:* counts match the console.
- R-OG-10.2 `GET /api/hub/questions` SHALL return every pending question with its
  options and the `recommended` one marked. *Check:* a seeded OD appears whole.
- R-OG-10.4 `GET /api/hub/jobs` SHALL return, per run, steps, attempts, retries,
  elapsed time and the decisions register. *Check:* it matches `status`/`show`.
- R-OG-10.5 Every hub call SHALL be logged to the process log with its secrets
  masked; a hub read SHALL write no `audit` row (R-OG-14.1). *Check:* a crawl of
  the hub reads writes one masked line per call to the process log, and no line,
  body or audit row holds a planted secret.
- R-OG-10.6 No hub route SHALL mutate: the only mutating routes of the served
  surface are the actions listed in R-OG-8.1. *Check:* every hub route is a
  read, the route table's mutating entries are exactly those of R-OG-8.1, and
  every other method on a hub path answers `405` with its `Allow` set.
- R-OG-10.7 Every hub read SHALL be a GET, and no served route SHALL mint or
  consume a hub token. *Check:* the route table's hub entries are `GET` only, a
  scan of `orchestration/web/` finds no token mint and no token spend while the
  same scan finds the service's own mint in its module, `POST /api/hub/tokens`
  and `POST /api/tokens` answer `404`, and `GET /api/hub/status` answers `200`
  on a seeded root.

### 11. Flow launch (R-OG-11)

- R-OG-11.1 The UI SHALL let the operator launch a flow on a `.spec` or `.md`
  file of `spec/`, written in French or English, after confirmation. *Check:* one
  run is created from the chosen file's content; a declined confirmation creates
  none.
- R-OG-11.2 A launched run SHALL follow the console's rules: no read of stdin
  (`R-A-20`), the `--max-retries` default of 50, and a phase `dev` or `prod`
  chosen at creation (Part A §11.2). *Check:* the created run matches `start
  <spec-file>` from the terminal.
- R-OG-11.3 The launch SHALL spawn the child `[sys.executable, "-m",
  "orchestration", "start", <absolute path>, "--phase", <dev or prod>,
  "--no-deliver"]` with `cwd` the workspace, `stdin` `DEVNULL`, a minimal
  environment, and `stdout` drained to EOF; the request SHALL NOT wait on the
  child. *Check:* a stub interpreter records exactly that argv, that `cwd`,
  `DEVNULL` and the minimal environment key set, the run id is read from the
  first `stdout` line, the request returns before the child exits, and a
  declined confirmation records no spawn.
- R-OG-11.4 A path outside `spec/` SHALL be refused: one `Error: ` line and no
  run. *Check:* a relative path with a `..` segment, an absolute path outside
  `spec/` and a symlink resolving outside `spec/` each write one sanitized
  `Error: ` line with the `runs` count unchanged, and the paired
  `spec/orchestrator_gui.md` creates exactly one run.

### 12. AI providers (R-OG-12) and local model (R-OG-13)

Everything on this page is local to this machine: subscriptions and keys SHALL
NOT be shared with a common project.

- R-OG-12.1 The page SHALL show one card per provider: Anthropic (Claude Code),
  Google (Antigravity), OpenAI (Codex CLI), Mistral (Vibe CLI), OpenRouter
  (through OpenCode), Qwen Code (Alibaba) and Kimi Code (Moonshot AI), each with
  a "Use this provider" button, the installed version and the state "Connected"
  or "Ready for agents". *Check:* seven cards on a seeded machine state.
- R-OG-12.2 A card SHALL offer subscription mode, with no key field, or API key
  mode. Codex CLI SHALL be subscription only. *Check:* the Codex card has no key
  field.
- R-OG-12.3 In API key mode the card SHALL carry no key control. The key area
  SHALL hold zero key characters, a constant masked form `********` identical
  for every seeded key state, and SHALL offer no `Replace`, `Save` or `Remove`
  control; the host command that sets the key SHALL appear as inert text with no
  form target (ITSO ruling). *Check:* a scan of every served page and asset finds
  zero key characters in the key area, one constant masked form across every
  seeded key state, no control matching `/replace|save|remove/i` and no
  `type="password"` field, and the host command present as text inside no form.
- R-OG-12.4 Each provider card SHALL show a usage gauge with the percentage used
  and its reset (session, `weekly_all`, 7-day window, monthly subscription), the
  source it was read from and the time of the reading; an exhausted quota SHALL
  show the refusal date. *Check:* seeded readings render the gauge, its text
  value, source and time for every window.
- R-OG-12.5 Where a provider publishes no percentage, the card SHALL show the
  hub's own measure (tokens used in the current window, an estimate drawn from
  exhausted windows, the runs behind it), labelled as an estimate. *Check:* a
  seeded provider without a percentage renders the three values and the label.
- R-OG-12.6 A "Test" button SHALL report the number of models detected, through
  the write service. *Check:* a stub provider answering three models renders `3`;
  an unreachable one renders its state and one sanitized `Error: ` line.
  Amended in v2.9.6 by R-OG-78: "Test" also reads the models and stores them.
- R-OG-12.7 For an agent not yet connected (Qwen Code, Kimi Code), the page SHALL
  show how to sign in from a WSL terminal: `qwen`, then `kimi login --region
  global`, or the optional host script `./host_bridge/agent_clis_setup.sh`, which
  this repository does not carry and which is a host prerequisite. The Kimi for
  Coding subscription is not read; API key mode shows the Moonshot balance.
  *Check:* the instructions render for a disconnected card.
- R-OG-13.1 The Ollama card SHALL show whether it is enabled, the image
  `ollama/ollama:0.40.21`, the started version, the NVIDIA GPU and a "Stop"
  button. Stopping SHALL keep the models; that limb needs a live container and is
  deferred with R-OG-14.5. *Check:* the card renders its state from seeded host
  state, and the model list is identical before and after a stop request.
- R-OG-13.2 The OpenAI-compatible API SHALL listen on
  `http://127.0.0.1:11434/v1` only, because Ollama has no authentication.
  *Check:* the port is not reachable on another address.
- R-OG-13.3 The card SHALL list models with size and quantization, with
  "Measure", "Download" and "Uninstall" that act after a confirmation naming the
  model and, for "Download", the size in gigabytes; a download SHALL show its
  progress. *Check:* against a stub Ollama each action happens once after
  confirmation, none after a refusal, and the list reflects the result.
- R-OG-13.4 "Measure" SHALL probe native tool calls: a model that answers with a
  native tool call MAY serve agent runs through OpenCode; one that answers in
  text SHALL be limited to Discussions. *Check:* a stub answering with a tool
  call and one answering in text give the two verdicts, and the text-only model
  cannot be selected for a run.
  Amended in v2.9.6 by R-OG-75: the OpenCode route and the two-verdict rule are superseded.
  Only "Discussions only" bars a model from a run.
- R-OG-13.5 A control that cannot act on this host SHALL render disabled with the
  reason in text, and SHALL NOT look usable. *Check:* with the write service
  unreachable every action control is disabled and states why, and none of
  R-OG-12.4, 12.5, 12.6, 13.3 or 13.4 renders a `not in this build` row.


### 13. Open points (decided at v2.1)

1. **Write path. DECIDED.** Launching a flow, rotating a transcript and
   controlling a run write on the host, while R-OG-4.3 mounts the state
   read-only. The decision is the host-side write service of §14 (`D-02`,
   `D-05`): one service opens the store for writing, no page and no route does,
   and the secret exclusion of R-OG-4.3 stands.
2. **Authority. DECIDED.** Part A section 2 admits no web surface and no network
   listener. That is amended through the approval gate at Part A section 22, in
   `T2` of this cycle, which carries this component's minimum clauses.
3. **Key hint. DECIDED.** Showing the last characters of a key is refused. The
   key area carries zero key characters and no key control (`D-04`, R-OG-12.3).

### 14. Served store access and the host-side write service

Every read goes through the read-only opener of R-OG-14.4; every write goes
through the one host-side write service of R-OG-14.1, reached on its declared
local socket, and no route opens the console state for writing. R-OG-14.1 to
R-OG-14.3 state the service, R-OG-14.4 the access path every read uses, and
R-OG-14.5 the limb this cycle does not carry.

- R-OG-14.1 One host-side write service SHALL be the only writable opener of the
  console state: one `Store` per mutation inside a `try`/`finally`, under
  `worker_lock(run_id)`, with no signal sent and no `os.kill` call. The `audit`
  table SHALL be written only inside a mutation transaction of that service,
  together with the mutation and the token spend; a hub read SHALL log to the
  process log only (R-OG-10.5). *Check:* a static scan of `orchestration/web/`
  finds zero `Store(` open, zero `worker_lock`, zero `os.kill` and zero
  `signal.` call, one mutation records one `Store` open and one
  `worker_lock(run_id)` with the `finally` releasing it, an injected failure
  leaves neither the audit row nor the mutation nor the spent token, and the
  paired successful mutation leaves all three.
- R-OG-14.2 Transcript rotation SHALL be a mutation of that service: the dry run
  SHALL be the default and SHALL move no byte, the call SHALL answer `409` while
  `Store.running_attempt_ids()` is non-empty and SHALL NOT key that refusal on
  `runs.paused`, a rotated transcript SHALL still read, a second rotation SHALL
  NOT overwrite an existing archive, and no route SHALL delete or prune a
  transcript. *Check:* a dry run at `max_bytes` `1` leaves every transcript
  byte-identical; with one `running` attempt seeded the call answers `409` and
  with none it rotates; the rotated transcript still serves its text; a second
  rotation on the same stem creates a distinct archive; a planted symlink path
  answers `404`; and the route table carries no delete and no prune route.
- R-OG-14.3 Run control SHALL go through the console's token discipline: the
  service SHALL mint the single-use token, hold it and spend it, and no token
  SHALL be rendered, logged or returned to a page. *Check:* stop, resume and
  retry each act once with a fresh token and are refused with no token, an
  expired token and a reused one; a scan of every served body, page, asset and
  of the process log finds no token value; and the same call with the token
  withheld is refused.
- R-OG-14.4 Every read SHALL use one read-only opener that exposes exactly the
  nine names `directory`, `run`, `list_runs`, `steps`, `current`, `history`,
  `attempt`, `questions` and `list_agents`, plus `transcript_path`; `lock`,
  `recover` and `write` SHALL raise `WorkflowError`; every call SHALL pass
  `recover=False`; and no module under `orchestration/web/` SHALL import
  `state.Store`. *Check:* the opener's public attribute set equals those ten
  names and no other, `lock()`, `recover()` and `write()` each raise
  `WorkflowError`, a scan of `orchestration/web/**.py` finds zero `state.Store`
  import and zero `recover=True`, and the paired
  `views.status_lines(store, run_id, recover=True)` control creates one `.lock`
  on a copy of the seeded root.
- R-OG-14.5 The container limb of this component SHALL be deferred to the next
  cycle: R-OG-4.1, the container half of R-OG-4.3, R-OG-4.4, the publication
  half of R-OG-4.2, the container limbs of R-OG-4.8 and R-OG-4.10, and the
  container limbs of this section. The UI and the write service run on the host
  on loopback only. The limb SHALL reopen with a digest-pinned image and its
  vulnerability-scan record, and nothing in this cycle SHALL claim it
  (`BLK-IMAGE-PULL`, `BLK-SIGTERM`, `RS-01`). *Check:* no check in this text runs
  `docker build`, `docker stop`, `docker inspect` or an image pull, and each of
  the clauses named here is recorded as deferred with its reopen condition in
  the cycle's register.

### 15. Tests (no auth, no external network)

- Each check above runs offline, on a seeded store and synthetic provider data:
  `tests/support/seed_orchestration.py` drives `orchestration.state.Store`,
  stamps `application_id`, seeds one `running` attempt and writes a stub
  `AGENTS.md` where a console verb is compared. No browser, no image, no network
  call.
- Every assertion that could pass vacuously carries a paired control: the
  `recover=True` read creates one `.lock` on a copy, a planted external
  `<script src>` reddens the crawl, a planted symlink answers `404`, a withheld
  token refuses the same call, a planted `ENFORCED` verdict runs with zero
  `WARNING`, and a planted refusal row that names no clause reddens R-OG-13.5.
- Refusals: absent, expired and reused service token; cross-origin POST on a
  mutating route; non-loopback bind; a path outside `spec/`; a foreign `Host`; a
  wrong method with its `Allow` set; a store that fails the gate.
- Redaction at write and at read, `0600` permissions, the rotation dry run, and
  the key-absence scan over responses, log lines, audit rows, store bytes and
  tracked files.
- No authentication is offered: one operator, loopback only. No request leaves
  the machine, and no test opens the live `.acp-orchestrator/` read-write.

### 16. Actions that work on this host (R-OG-16)

- R-OG-16.1 `python -m orchestration web` SHALL start the write service itself, so
  one command serves the page and its actions. *Check:* after that one command a
  confirmed action succeeds with no second process started by the operator.
- R-OG-16.2 The service socket SHALL live on a file system that supports it, in a
  directory only the operator can open, never under a Windows mount such as
  `/mnt/c`. *Check:* with the workspace under a mount that refuses `AF_UNIX`, the
  service binds and "Stop" succeeds from the page.
- R-OG-16.3 "Stop", "Resume", "Retry", rotation and flow launch SHALL act on the
  real console state from the page, and the page SHALL show the outcome and the
  new run state; "Stop" SHALL also close a run left `running` with no worker.
  *Check:* an end-to-end test drives each from the served route on a real socket
  and reads the state back.
- R-OG-16.4 A console command run from another operating system on the same
  checkout (Windows beside WSL) SHALL NOT declare a live worker dead nor pause
  its run. *Check:* a `status` whose worker was recorded by the other system
  leaves the attempt `running`.

### 17. Reading usage (R-OG-17)

- R-OG-17.1 The first source of a gauge SHALL be what the provider's own CLI
  reports in its status command (`/status`, or `/usage` where that is the one that
  gives the limits), obtained without an interactive terminal; next the data the
  CLI keeps on this machine; last the provider's documented interface. The builder
  SHALL verify each form against the installed CLI version and record, per
  provider, which one works. The first two sources SHALL run automatically each
  time the Providers page is loaded or refreshed, once per provider, in parallel,
  with a time limit, showing the last reading and its time while they run; there
  is no timer. The third source, which uses a credential to call the provider
  directly, SHALL run only on an explicit confirmed click. *Check:* a stub CLI
  status report renders its percentages and reset dates after a page load with no
  click; two loads inside the declared interval spawn once per provider and render
  the stored reading with its time, while two loads apart spawn twice; no timer
  fires; the third source makes no call without a click.
- R-OG-17.2 A credential used for that call SHALL be the one already configured on
  this machine, used by the write service only, and SHALL NOT appear in a page,
  response, log, audit row or tracked file; tests use synthetic credentials.
  *Check:* the scan of R-OG-8.7 over a run with a planted credential finds none.
- R-OG-17.3 Where neither source gives a value, the card SHALL say so with the
  reason and SHALL NOT draw a gauge or invent a number. *Check:* a provider with
  no source renders the reason and no gauge element.

### 18. Themes (R-OG-18)

- R-OG-18.1 The page SHALL offer ten themes, selectable from every page: Light,
  Dark, Light high contrast, Dark high contrast, Sand, Slate, Forest, Ocean, Plum
  and Ember. *Check:* ten options, each changing the colour tokens.
- R-OG-18.2 The choice SHALL persist in the browser; with none made, the page
  SHALL follow the system's light or dark setting. *Check:* a reload keeps the
  theme, and cleared storage follows the system.
- R-OG-18.3 Every theme SHALL meet WCAG 2.2 AA contrast for text, controls, focus
  ring and gauges, with no external asset and no inline style or script. *Check:*
  the computed contrast pairs pass for all ten, and a planted low-contrast pair
  fails.

### 19. Run steps and readable transcript (R-OG-19)

A **step** here is one row of the run's `steps` table - plan, plan-review,
approval, implement, review, validate, in the order the console records them -
and a **phase** is the run's own `phase` column, `dev` or `prod`.

- R-OG-19.1 A run page SHALL show its steps in order (plan, plan-review,
  approval, implement, review, validate), each with its state, attempt count and
  duration, the current one marked, in text and not by colour only. *Check:* a
  seeded run with mixed states renders the six steps with the stored values.
- R-OG-19.2 Selecting a step, or one of its attempts, SHALL open the transcript
  of that action only, readable by a person: in time order, saying who speaks
  (agent, tool, console), the agent's messages as running text (chunks joined),
  each tool call on one line with its outcome and an expandable detail, thoughts
  collapsed, errors highlighted, no raw JSON; the raw view stays one click away.
  *Check:* a message sent in three chunks renders as one paragraph, no JSON brace
  appears, and no line of another step is present.
- R-OG-19.3 The view of a running step SHALL follow it live, and secrets are
  masked as in R-OG-5.4. *Check:* an appended record appears without a reload, and
  a planted secret is masked in both views.
- R-OG-19.4 The run page SHALL let the operator read the run's plan, the file the
  console writes at `docs/plans/run-<RUN_ID>-plan.md` (R-A-54), formatted as a
  document (headings, lists, tables) from the plan step onwards; while there is
  none the page SHALL say so. Secrets are masked and no HTML of the file is
  executed. *Check:* a seeded plan renders its headings and a table; a run without
  one says so; a planted tag renders as text.

### 20. Launch window and an agent and model per step (R-OG-20)

- R-OG-20.1 A "New run" button SHALL open a separate browser window with the launch
  form (a spec file of R-OG-11 or a typed request, the phase `dev` or `prod`, an
  agent and a model for each step). After the confirmed launch the same window
  SHALL follow the run: its steps, transcripts and plan (R-OG-19). *Check:* the
  button
  opens one window, a confirmed launch creates one run, and the window shows it.
- R-OG-20.2 The form SHALL let the operator choose, for each of plan, plan-review,
  implement, review and validate, an agent and a model, for example a large model
  to plan and a fast one (such as a GLM "flash" model) to implement, with one
  "apply to all" default. The agent and model controls are the ones of
  R-OG-20.5. *Check:* two different choices are both recorded.
- R-OG-20.3 The console SHALL accept the same choice from the command line, store
  it with the run, use it for every attempt of that step, including after a
  resume or retry, and show on the run page which agent and model produced each
  attempt. *Check:* with stub agents each step receives its own model, and a
  retried step keeps it.
- R-OG-20.4 Only agents and models usable on this machine SHALL be selectable; the
  others render disabled with the reason (R-OG-13.5). An agent reached only
  through another client (OpenRouter models through OpenCode over ACP, local
  models with native tools, R-OG-13.4) SHALL be supported by the console when that
  client is installed. The builder SHALL verify against the installed versions how
  each agent lists and selects a model. A choice that stops being available SHALL
  fail the step with a message naming it, never fall back silently to another
  model. *Check:* an unavailable model cannot be selected, and a vanished one
  fails with its name.
- R-OG-20.5 Each model field SHALL be a combo box: a list with type-ahead
  filtering whose entries are the models the chosen agent offers on this machine,
  read by the host-side service from that agent's own catalogue (its
  configuration or its listing command), shown with the time of the reading and a
  "Refresh" control. Changing the agent SHALL reload the list. The field SHALL
  accept no value outside the list. When an agent's catalogue cannot be read, the
  field SHALL say why and offer only that agent's default model. The measured
  catalogue replaces the "catalogue is not measured" reason of the previous
  release. *Check:* a stub agent with three models fills the combo box with three
  entries, typing filters them, a value outside the list is refused, and an agent
  with an unreadable catalogue shows its reason and its default only.
  Amended in v2.9.6 by R-OG-80: a model absent from the stored catalogue is judged again after
  a refresh before it is refused.
- R-OG-20.6 Under the five steps, a section "Models per role", **closed by
  default** and reachable from the keyboard, SHALL let the operator give any of
  the roles of `agents/` its own agent and model, for example a GLM model for the
  product designer and a large one for the architect. A role left blank uses the
  choice of the step, which falls back to the "apply to all" default. The choice
  for a role applies wherever that role is consulted in the run, in every step.
  No choice is required: a launch with the section closed and untouched is a
  complete launch. *Check:* the section is closed on load, a launch without
  opening it records no role choice, two roles with different pairs are both
  recorded, and a blank role takes the step's pair.
- R-OG-20.7 The console SHALL accept the choice per role on the command line,
  store it with the run, run each delegated role with its own pair, and show on
  the run page the pair each role used. Where an agent client cannot run a role on
  a model other than its session's (the builder verifies this for each client
  installed), the controls of that role SHALL render disabled with the reason, and
  the console SHALL refuse a command-line choice for it with one `Error: ` line
  and never ignore it. *Check:* with stub clients a role choice reaches the
  delegated role, and for a client that cannot, the form is disabled and the
  command line refuses.

### 21. A task branch for every new request (R-OG-21)

- R-OG-21.1 Every new request, launched from the window or from the command line,
  SHALL begin by creating its task branch, before the first step: the console
  fetches `origin`, creates `task/<id>` from the latest `origin/<default>` (the
  default branch resolved as in `AGENTS.md`, "Integration branch"), checks it out
  in its checkout and records the branch with the run. `<id>` is derived from the
  request (its release token, else a short slug); a name that already exists
  locally or on `origin` gets the run id as a suffix, and no existing branch is
  reused or moved. An explicit name, from `--branch` or from a "Branch" field,
  replaces the derived one. *Check:* a launch on a stub repository creates the
  branch from the default branch's tip before `plan` starts, records it, suffixes
  a taken name and leaves every existing branch where it was.
- R-OG-21.2 The creation SHALL refuse, with one `Error: ` line, no run and no
  branch created, when the working tree has uncommitted changes, when another run
  is `running` on the same checkout, or when `origin` cannot be reached; the
  window SHALL show the refusal. *Check:* each of the three conditions leaves no
  run and no branch and prints one line.
- R-OG-21.3 A resume or a retry stays on the run's own branch; when the checkout
  is on another branch the console SHALL refuse and name both. The run page shows
  the branch. *Check:* a resume from another branch is refused naming both, and
  the page shows the recorded branch.

### 22. Controls that work, and pages that fit (R-OG-22)

- R-OG-22.1 Every control of every page (button, acting link, selector, submitting
  field) SHALL have an effect: it acts with a visible outcome (a state change, a
  message, a navigation) or it is disabled with its reason in text (R-OG-13.5). The
  buttons of the Providers page ("Use this provider", the mode choice, "Test",
  "Refresh", the model actions) do nothing today and are fixed first. *Check:* the
  controls are listed from the served HTML of every page, and each is bound to a
  declared handler and route or is disabled with a reason; a planted inert control
  reddens the list; each provider-card button, clicked against a stub service,
  sends the expected request and changes the page as expected.
- R-OG-22.2 An action that fails SHALL show its outcome on the page (the sanitized
  `Error: ` line, or the reason the write service is unavailable) and SHALL never
  fail silently. *Check:* with the service unreachable every click shows a visible
  message and none is silent.
- R-OG-22.3 Every page SHALL be free of a horizontal scrollbar from 320 CSS px up,
  the rendered agent profiles included: long lines, code blocks and tables of a
  profile wrap or reflow inside the viewport and are never cut. *Check:* the page
  styles carry the wrapping rules for text, preformatted blocks and tables, no
  content rule fixes a width wider than the viewport or forbids wrapping, and a
  planted `white-space: nowrap` on profile text reddens the check. The rendering
  itself is verified by the operator's hands-on preview at the five sizes 320, 768, 1024, 1440 and 2560 px.
- R-OG-22.4 The tester's census of R-OG-22.1 SHALL be part of the suite: it runs
  with the rest and fails when a control is added without a handler, a route or a
  reason. *Check:* adding a button without any of the three reddens the suite.
- R-OG-16.5 A stop request SHALL never stay pending. Stopping a run that no worker
  holds SHALL close it as `stopped` in the same request, and a run found in "stop
  requested" whose worker is gone SHALL be closed as `stopped` on the next read,
  so the page never shows "stop requested" for a run that nothing will stop.
  *Check:* a seeded `running` run with no worker is `stopped` after one Stop; a
  seeded "stop requested" run with a dead worker reads `stopped`; a run with a live
  worker still shows "stop requested" until that worker stops.
- R-OG-12.8 The seven cards of R-OG-12.1 SHALL always be listed, Claude Code
  included, whether or not the provider's CLI is found; one that is not found
  reads "Not installed", says where it was looked for and how to install it, and
  keeps its usage area honest (R-OG-17.3). The detection SHALL look in the PATH of
  the service's own environment and in the standard install directories of the
  user (such as `~/.local/bin`), because the service does not run in an
  interactive shell. *Check:* with no CLI present seven cards render; a stub CLI
  found only under `~/.local/bin` is detected as installed; a card never
  disappears for lack of a CLI.

### 23. Parallel implementation (R-OG-23)

- R-OG-23.1 The plan SHALL declare, for every implementation task, its identifier,
  the tasks it depends on and the files it owns. The console SHALL compute from it
  the waves of tasks with no unmet dependency and SHALL run the tasks of a wave
  concurrently, one developer agent per task, up to the limit of R-OG-23.2. Two
  tasks whose owned files overlap SHALL never run at the same time (they are
  serialized in plan order); a plan with a dependency cycle or a task without owned
  files SHALL be refused with one `Error: ` line naming the task. *Check:* on a
  stub backend a plan of three independent tasks starts all three together, a
  chained task starts only after its dependency is merged, two tasks owning the same
  file run one after the other, and a cycle is refused.
- R-OG-23.2 The number of developers working at once SHALL be a per-run parameter,
  `--max-parallel N` on the command line and a "Parallel developers" field in the
  launch window (inside the collapsed section of R-OG-20.6), default **20**. `N` is
  an integer of at least 1; `1` gives the sequential behaviour of v2.6.0. A value
  that is not such an integer SHALL be refused with one `Error: ` line, no run
  created. The value is recorded with the run and shown on its page. *Check:* the
  default is 20; the number of simultaneously running tasks never exceeds `N` on a
  plan of 30 independent tasks; `0`, `-3` and `abc` are refused; `1` runs the tasks
  one at a time.
- R-OG-23.3 Every task SHALL run in its own git worktree, under
  `.acp-orchestrator/worktrees/<run>/<task>`, on its own sub-branch
  `task/<id>/<task>` created from the tip of the run's task branch (R-OG-21). No
  agent writes to the main checkout, fan-out is one level deep (a task agent does
  not delegate further) and each agent reads `AGENTS.md` and its role profile from
  its worktree. *Check:* each task's worktree and sub-branch exist while it runs,
  the main checkout's working tree is unchanged by a task, and a stub agent that
  asks to delegate is refused.
- R-OG-23.4 When a task ends successfully the console SHALL merge its sub-branch
  into the task branch, one merge at a time, with `--no-ff`. When a merge
  conflicts, the console SHALL hand the conflict to the Project Lead agent, which
  resolves it in the task branch; the resolution and the files concerned are
  recorded in the run's decisions file. When the Project Lead cannot resolve it,
  the task is marked `failed` and the merge is aborted, leaving the task branch
  clean. *Check:* two stub tasks that edit the same line produce a conflict that
  reaches the Project Lead stub; a resolution is committed and recorded; a refusal
  marks the task `failed` and leaves no conflict marker in the task branch.
- R-OG-23.5 A failed task SHALL stop only the tasks that depend on it (marked
  `blocked`); independent tasks continue and finish. The step ends as failed, and
  its message lists every `failed` and `blocked` task. *Check:* in a plan where one
  of three independent tasks fails, the other two are merged, a dependent of the
  failed one is `blocked`, and the step reads failed with the three named.
- R-OG-23.6 The run's state SHALL record, per task, its status (`queued`,
  `running`, `done`, `merged`, `failed`, `blocked`), its worktree, its sub-branch
  and its agent. A resume, or `start` with `--acknowledge-uncertain`, SHALL run
  only the tasks that are not `merged`; a merged task is never run again. The
  worktree of a merged task is removed, that of a failed task is kept for
  inspection. *Check:* a run interrupted with two merged and two running tasks
  resumes by running the two unfinished ones only; merged worktrees are gone,
  failed ones remain.
- R-OG-23.7 The run page SHALL list the tasks with their status, agent and
  worktree and show the limit of R-OG-23.2; the list is read-only and obeys
  R-OG-22.1 and R-OG-22.3 (no inert control, no horizontal scrollbar from 320 CSS
  px). A turn of any task prints the heartbeat line of `AGENTS.md`, prefixed with
  its task identifier. *Check:* the served page lists the stub plan's tasks with
  their states and the limit, and the census of R-OG-22.4 stays green.
- R-OG-23.8 The behaviour SHALL be covered offline, with stub backends and a
  scratch repository, and SHALL not require any provider. The suite SHALL include a
  plant that raises the concurrency above `N` and one that merges two tasks
  together, each reddening a check. *Check:* both plants fail the suite.

### 24. Another project as the target (R-OG-24)

- R-OG-24.1 A run SHALL be able to work on another git repository, the **target
  project**: `--project PATH` at creation on the command line and a "Project"
  field in the launch window (inside the collapsed section of R-OG-20.6); without
  it the target is the console's own checkout, as before. The path SHALL be an
  existing git repository with a clean working tree and an `origin` that can be
  reached; otherwise the creation is refused with one `Error: ` line, no run and no
  branch created. *Check:* a scratch repository is accepted; a plain folder, a
  dirty repository and a repository without `origin` are each refused with one
  line and leave nothing behind.
- R-OG-24.2 The run's workspace SHALL be the target project, and the console
  SHALL keep its own files out of it: the run's state, its logs and its worktrees
  (R-OG-23) live in the console's own store (`.acp-orchestrator/projects/<id>/`),
  never inside the target. What the run writes in the target is the project's own
  work only: the task branch (R-OG-21), the commits of the developers' changes and
  the `docs/` files of R-OG-24.6. The project path is recorded with the run; a
  resume or a retry started from any folder uses the recorded path and is refused,
  naming it, when that path is no longer a git repository. *Check:* a run on a stub
  project leaves the console's checkout byte-identical and the target's working
  tree free of any `.acp-orchestrator/` content; a resume from another folder acts
  on the project; a removed project is refused naming the path.
- R-OG-24.3 Only registered projects SHALL be accepted. The console keeps a list
  of allowed projects: `projects add PATH`, `projects list` and `projects remove
  PATH` on the command line, and the window offers that list in a selector, never
  a free path. A path that is not listed, that is a symbolic link leaving its own
  location, or that contains `..` SHALL be refused with one `Error: ` line. *Check:*
  an unlisted path, a symbolic link out of a listed one and a path with `..` are
  each refused; a listed one is accepted.
- R-OG-24.4 The role profiles SHALL come from the console's own `agents/` and
  `AGENTS.md`, and the target project MAY override them: a file `agents/<id>.md`
  or an `AGENTS.md` at the project's root wins over the console's copy for that
  role or file. The run records, per role, which source it used and the run page
  shows it. *Check:* with no override every role reads the console's profile; a
  project `agents/tester.md` replaces only the tester's; the page names the source
  of each role. A step that does not write SHALL still allow, once per request, a file
  read of the console's own `AGENTS.md` and `agents/*.md`, and nothing else outside
  its worktree. *Check:* that read is allowed; a shell command, another file and a
  path that climbs out of `agents/` are refused.
- R-OG-24.5 For a target project other than the console's own, the release version
  SHALL be read from a `VERSION` file at the project's root (`vX.Y.Z` or `X.Y.Z`),
  and a malformed file SHALL stop the delivery before any merge with a coded error
  naming the file. A missing file SHALL be created and committed alone on the task
  branch before the merge, its version taken from the request's `release vX.Y.Z`,
  else the branch name, else the patch after the highest `vX.Y.Z` tag, else
  `v0.1.0`. The authority of R-OG-25, its blob pin and the
  specification gate apply to the console's own repository only and are never
  required of a target project. *Check:* a project with `VERSION` delivers that
  version; a project without it gets the file, in each of the four cases; one with
  `latest` stops before the merge; the pin
  test is unchanged for the console's repository.
- R-OG-24.6 The task note, the plan and the release note of a run on a target
  project SHALL be written in that project, under `docs/tasks/`, `docs/plans/` and
  `docs/releases/`, created when missing, and never in the console's repository;
  the delivery resolves the default branch from the target's own `origin` as in
  `AGENTS.md`, "Integration branch", and never touches another repository. *Check:*
  a run on a stub project writes the three files there, merges into that project's
  default branch and leaves the console's repository untouched.
- R-OG-24.7 The behaviour SHALL be covered offline with scratch repositories and
  stub backends. The suite SHALL include a plant that writes into the console's
  own checkout during a run on a target project, and one that accepts a path
  outside the list, and one that lets a developer stub write a console file into
  the target (R-OG-24.8), each reddening a check. *Check:* the three plants fail
  the suite.
- R-OG-24.8 The console SHALL never provide a way to deploy an ACP into a target
  project. Nothing of the console, installed or generated, is ever written to the
  project's repository: not `agents/` (role profiles are read from the console, or
  from the project's own overrides, which the console only reads and never
  writes), not `AGENTS.md`, `CLAUDE.md`, `.claude/`, `.acp-orchestrator/`,
  `orchestration/`, hooks, CI workflow files, launch scripts or configuration of
  the console. There is no verb, option, button or prompt that installs, copies or
  commits them, and the profiles reach the agents through the prompt and a
  read-only path. Before every merge and every delivery commit the console SHALL
  check the diff against this list of paths and, on a match, refuse the merge,
  mark the task `failed` and name the path. *Check:* after a run on a stub project,
  the target's history and working tree contain no path of the list and none of
  the console's files; a developer stub that writes `AGENTS.md`, `agents/x.md` or
  `.github/workflows/acp.yml` fails its task naming the path; no console verb or
  served control carries an install, copy or deploy action (the census of
  R-OG-22.4 lists none).

### 25. The version authority (R-OG-25)

- R-OG-25.1 The release version of the console's own repository SHALL be read from
  the first row of the version table of `spec/orchestrator_gui.md`
  (`vX.Y.Z`), and `AUTHORITY_SPEC_PATH` (`orchestration/pins.py`,
  `orchestration/delivery.py`) SHALL name that file. The delivery reads no other
  file for the version. The mirror `spec/orchestrator_gui.fr.md` SHALL carry the
  same version in its first row; a difference stops the delivery before any merge
  with a coded error naming both files. *Check:* the version read is the first row
  of `spec/orchestrator_gui.md`; a mirror with another version, or a table without
  a `vX.Y.Z` first row, stops the delivery naming the files.
- R-OG-25.2 The blob pin of `AGENTS.md` ("Specification custodianship and the blob
  pin") SHALL bind to the blobs of `spec/orchestrator_gui.md` and
  `spec/orchestrator_gui.fr.md`: `orchestration/pins.py` pins both, and a write to
  either one follows the re-pin procedure and voids the ITSO verdict until the pair
  is re-reviewed at the new blobs. *Check:* the pin test reads the two files and
  reddens when either changes without a re-pin.
- R-OG-25.3 `old_spec/acpgen_and_monitor.spec` SHALL no longer carry a `Version`
  row: it declares a `Component version` row like every other formal spec, so that
  exactly one file under `spec/` (R-OG-25.1) answers the version question, and the
  delivery never reads it for the version. `AGENTS.md` and `README.md` SHALL name
  the new authority. *Check:* a search of the authority constant, of `AGENTS.md`
  and of `README.md` finds `spec/orchestrator_gui.md` and no `Version` row in
  `old_spec/`.

### 26. Faster verification (R-OG-26)

- R-OG-26.1 A developer agent SHALL run the acceptance checks of its own task in
  its own worktree (R-OG-23.3) before the task reports done, concurrently with the
  other tasks and within the limit of R-OG-23.2; a task whose checks fail is not
  `done` and is not merged. *Check:* on a stub backend two tasks run their checks
  at the same time, and a task whose stub check fails is marked `failed` and is not
  merged.
- R-OG-26.2 The console's test command SHALL accept `--jobs N` and shard the test
  modules over `N` worker processes, default the number of CPUs capped at 8; `1`
  gives today's serial run. Each worker SHALL use its own temporary directory,
  store and port (port 0), so no two share state. The shards' results are merged
  into one report; a failing, crashed or missing shard fails the run. *Check:* the
  union of the shards' tests equals the serial set, no test runs twice, `--jobs 1`
  prints the serial report, and a shard that crashes reddens the run.
- R-OG-26.3 The independent reviews of the same synchronized commit (the tester's
  and the ITSO's, `AGENTS.md`, "Task branches and releases") SHALL be started in
  parallel, each with its own agent and verdict. After the last merge of a run the
  full suite SHALL run once on the integrated task branch, sharded as in R-OG-26.2,
  and this run is the gate: the per-task checks of R-OG-26.1 never replace it.
  *Check:* both reviews of a stub commit are running at the same time; a plan whose
  tasks all passed their own checks still runs the full suite once before review
  and fails there when the integrated branch is red.
- R-OG-26.4 The elapsed time of each task's checks and of each shard SHALL be
  recorded and shown on the run page beside the tasks of R-OG-23.7, read-only, with
  no inert control. *Check:* the served page of a stub run shows a duration for
  every task and every shard.
- R-OG-26.5 The behaviour SHALL be covered offline. The suite SHALL include a plant
  that drops a shard without failing the run and one that makes two shards share
  one store directory, each reddening a check. *Check:* both plants fail the suite.

### 27. Times in the system's time (R-OG-27)

- R-OG-27.1 Every date and time the pages show (the steps table, the attempt
  start and end, the transcript lines, the usage readings, the monitoring rows and
  the raw view) SHALL be shown in the time zone of the viewer's system, as the
  browser reports it, never in UTC by default. The stored values stay UTC and
  unchanged. A time is shown as `YYYY-MM-DD HH:MM:SS` with the zone's offset
  (for example `+01:00`) on the same line or in its `title`; a missing time reads
  "not recorded". *Check:* with a browser zone of `Europe/Zurich` the served page
  renders a stored `2026-12-09T14:14:28+00:00` as `15:14:28 +01:00`, and with the
  zone `UTC` as `14:14:28 +00:00`; no stored string of the `...+00:00` form is
  shown as it is.
- R-OG-27.2 One formatting function SHALL serve every page, so two pages never show
  the same instant differently, and an unparseable value SHALL be shown as it
  is stored, never as `Invalid Date`. The zone SHALL come from the browser at
  render time and the server SHALL not guess it. *Check:* a planted second
  formatter, or an `Invalid Date`, reddens the check; the same instant on two pages
  reads the same.
- R-OG-27.3 The elapsed durations (R-OG-26.4) and the intervals between two times
  SHALL be computed from the stored UTC values, so a change of zone or of daylight
  saving time never alters a duration. *Check:* the same stored pair gives the same
  duration under two zones, across a daylight-saving change.

### 28. A readable transcript without placeholders (R-OG-28)

- R-OG-28.1 The readable view of a transcript (R-OG-19) SHALL never show the
  line "an update this page renders in the raw view only" in place of content.
  Each record the renderer does not turn into text SHALL be handled in one of two
  ways: a record that carries information for the reader (a plan, a status, a mode
  or a usage figure) is rendered as a short readable line, and a purely technical
  record (advertised commands, configuration echoes, empty chunks) is left out of
  the readable view and counted in one closing line, "N technical records are in
  the raw view". *Check:* a transcript holding every update kind the stored runs
  contain renders without the placeholder sentence; a plan update shows its items;
  the closing line gives the exact count of omitted records; the raw view still
  lists them all.
- R-OG-28.2 A tool call SHALL appear as one line whose status follows the call
  (`pending`, `in_progress`, `completed`, `failed`): the later updates of the same
  call identifier replace the status of that line and never add a line, so
  "Waiting for background work - in_progress" is replaced by its outcome when it
  ends. A call still `in_progress` when the attempt ended reads "not finished".
  *Check:* a call with three updates gives one line carrying the last status; a
  call never completed reads "not finished" once the attempt has ended.
- R-OG-28.3 Consecutive lines of identical text and speaker SHALL be shown once
  with a repeat count. *Check:* five identical lines render as one line with
  "x5", and two lines that differ stay two lines.

### 29. Delivery from the launch window (R-OG-29)

- R-OG-29.1 The launch form SHALL carry a "Deliver at the end" checkbox, **checked
  by default**. Checked, the launch starts the run without `--no-deliver`, so the
  run delivers on completion as the command-line `start` does (merge into the
  default branch, push, release branch and tag, `AGENTS.md`, "Task branches and
  releases"). Unchecked, it starts with `--no-deliver`. This amends R-OG-11.3, whose
  argv carried `--no-deliver` always. The confirmation shows the choice in words
  ("This run will deliver to `main` when it completes" or "This run will not
  deliver"), and the run page shows it. *Check:* a stub interpreter records the
  argv without `--no-deliver` for the default form and with it when the box is
  unchecked; the confirmation text names each case; a declined confirmation records
  no spawn.
- R-OG-29.2 Delivery from the window SHALL obey every gate of the command line: in
  phase `prod` it waits for the approvals and the tester and ITSO verdicts, in
  phase `dev` it records the open decisions and goes on, and a delivery that cannot
  complete (a dirty default-branch checkout, a rejected push, a version conflict)
  stops with its reason shown on the run page, with nothing half-merged. The box
  never lowers a gate. *Check:* in phase `prod` with a missing verdict the stub run
  does not deliver; in phase `dev` it does; a rejected push leaves the default
  branch unchanged and shows the reason.
- R-OG-29.3 Delivery of a run on a target project (R-OG-24) goes to that project's
  default branch, and the box SHALL be shown with the project's name beside it, so
  the operator sees which repository will receive the merge. *Check:* the form
  names the selected project next to the box.

### 30. UTF-8 is the standard (R-OG-30)

- R-OG-30.1 Every text the console, the pages, the transcripts, the logs, the store
  and the files it writes produce or read SHALL be UTF-8, declared at every
  boundary and never left to the host's locale: the standard streams, every file
  opened for text (with an explicit `encoding`), the child processes' pipes, the
  text columns of the store and every HTTP response (`Content-Type` with
  `charset=utf-8`). A console whose locale says `cp1252`, `latin-1` or `C` SHALL
  print the same bytes as one whose locale says UTF-8. *Check:* under a `cp1252`
  stream and a `C` locale a French line with accents, a ligature, a non-Latin word
  and an emoji prints as the same UTF-8 bytes; a static scan of `orchestration/`
  finds no text-mode `open()` without `encoding` and no response without the
  charset; a planted one reddens the scan.
- R-OG-30.2 No output SHALL fold text to ASCII. The fold that `R-A-24` applied to
  the questions block is withdrawn everywhere, not for that block only: accents,
  ligatures, non-Latin scripts and emoji are printed as they are, in the console,
  in the pages and in the logs. The authority SHALL record the withdrawal as an
  `S1-` item and R-A-24's in-module check SHALL assert the printed text, not its
  folded form. *Check:* the questions block, a step message and a transcript line
  printed with accents are byte-identical to their source; no function named for
  folding remains in `orchestration/`.
- R-OG-30.3 Printable text only SHALL reach a terminal or a page as itself.
  Control characters (C0 and C1, except the line feed and the tab), format
  characters (category `Cf`) and bidirectional overrides and isolates SHALL render
  as a visible `?` and never as the character, so a stored line cannot move the
  cursor, hide text or reorder it. *Check:* a line holding an escape sequence, a
  right-to-left override and a zero-width joiner prints each as `?`, and the
  neighbouring printable text is unchanged.
- R-OG-30.4 Where the console wraps text to 80 display columns, the width SHALL be
  measured one column per code point, with a combining mark counting zero, so an
  accented word, in precomposed or decomposed form, occupies the same width.
  *Check:* `é` as one code point and as `e` followed by a combining acute both
  measure one column, and a line of 80 such characters is not wrapped.
- R-OG-30.5 The standard SHALL be written once, in `AGENTS.md` ("Language") and in
  the authority, and a clause of the specifications that limits output to ASCII
  SHALL be amended with an `S1-` item. *Check:* a search of `AGENTS.md` and of the
  authority finds the standard and no clause that prescribes an ASCII fold.

### 31. A launch page with nothing disabled for lack of proof (R-OG-31)

- R-OG-31.1 The launch page SHALL be fully functional: no control is disabled
  because a feature is "not proven yet" or "not measured yet". The **typed request**
  field is enabled and a confirmed launch of a typed request creates one run through
  the host-side service, exactly as the launch of a spec file does (R-OG-11). This
  withdraws the disabled limb of `RS-268`. *Check:* with a stub service a typed
  request launched from the page creates one run whose request is that text; the
  served page carries no "Disabled:" sentence for it.
- R-OG-31.2 Each model field SHALL be a choice among the models that are available
  for the chosen agent (R-OG-20.5), never an empty, disabled field. When the page
  loads, the host-side service SHALL read each agent's catalogue by itself, without
  waiting for a click, and fill the lists. An agent whose catalogue cannot be read
  offers exactly one entry, "Agent default (not listed)", selected, and shows the
  reason in text beside a working "Refresh" control; the agent's default model is
  then used and recorded. *Check:* on load the stub service is asked for the
  catalogue of every offered agent; a stub agent with a catalogue of three models
  lists the three; a stub agent with no readable catalogue shows the single default
  entry and a reason, and the field is enabled.
- R-OG-31.3 "Apply to all steps" SHALL set the agent and the model of every step in
  one action, and each step's own selection SHALL stay changeable afterwards. The
  recorded run carries the agent and the model of each step as shown. *Check:* one
  "apply" changes the five steps; changing one step afterwards changes only that one;
  the created run records the five choices.
- R-OG-31.4 From a freshly loaded page, a launch with every field left at its default
  and a spec file or a typed request given SHALL succeed, with the launch control
  enabled as soon as one of the two is given. *Check:* on a stub service a launch
  with defaults creates a run, and the launch control is disabled only while neither
  a spec file nor a request is given, with that reason in text.
- R-OG-31.5 The tester's census of the launch page SHALL exercise every control of it
  (R-OG-22.1, R-OG-22.4): flow, phase, typed request, "Apply to all", the five agent
  selectors, the five model fields, the role section (R-OG-20.6), the parallel
  limit (R-OG-23.2), the project selector (R-OG-24.1), "Deliver at the end"
  (R-OG-29.1) and "Launch", each with its success, its refusal and its disabled
  reason. *Check:* the census lists those controls from the served markup and
  reddens when one is inert or disabled without a reason.

- R-OG-31.6 The limits on the size of a typed request SHALL agree along the whole
  path: the page accepts a launch body of at least 72 KiB, the host-side service
  accepts a request line of at least 512 KiB (the line is ASCII-escaped, so one
  character can take six bytes), and the typed request itself stays at most 64 KiB
  (R-OG-31.1). A typed request within 64 KiB SHALL never be refused for the size of
  the body or of the line, and a longer one SHALL be refused with the reason naming
  64 KiB. *Check:* with a stub service a typed request of about 9,000 characters,
  and one of 64 KiB made of accented letters, create a run; one of 64 KiB plus one
  byte is refused with that reason.

### 32. Claude as an agent that runs steps (R-OG-32)

- R-OG-32.1 `claude` SHALL be an agent kind beside `vibe` and `codex`: a run, a step
  or a role (R-OG-20) can name it, `create` and the launch window accept it, and it is
  offered only when the Claude Code CLI is found (R-OG-12.8, including
  `~/.local/bin`). A step that names it runs it; none falls back silently to another
  agent. *Check:* with a stub `claude` executable on the path the kind is offered and a
  stub run executes its step with it; without one it is listed "Not installed" with its
  reason (R-OG-13.5) and a run that names it is refused with one `Error: ` line.
- R-OG-32.2 The console SHALL drive Claude only through a documented non-interactive
  interface: an ACP adapter when one is installed, otherwise the CLI's headless
  streaming mode, never its interactive terminal. The builder SHALL verify against the
  installed version which of the two it offers and how it lists and selects a model
  (as R-OG-20 requires for the other agents), and the run records the interface
  used. *Check:* the stub covers both interfaces; the recorded interface of an attempt
  is shown on the run page.
- R-OG-32.3 The models of the `claude` agent SHALL be the ones its own catalogue
  lists on this machine (R-OG-20.5), among them `claude-haiku-5-5`,
  `claude-sonnet-5-5`, `claude-opus-5-5` and `claude-fable-5-2` when the account
  offers them, so a step or a role can be given, for example, Haiku 5.5 to
  review and a larger model to plan. A model that is no longer listed fails the step
  naming it (R-OG-20). *Check:* a stub catalogue of three models fills the combo
  box; a vanished model fails the step with its name.
- R-OG-32.4 The guardrails of the other agents SHALL hold unchanged: no read of stdin
  (R-A-20), writes confined to the run's workspace or worktree (R-OG-23.3,
  R-OG-24.2), the transcript captured and masked (R-A-03), the heartbeat line
  (`AGENTS.md`, "Git hygiene"), an interrupt that stops the turn (R-OG-16.5), and no
  credential read, stored or forwarded by the console: the CLI uses the operator's
  own sign-in. *Check:* the stub child is started with stdin closed and a minimal
  environment carrying no token; a stop request interrupts it; its transcript is
  masked.
- R-OG-32.5 The behaviour SHALL be covered offline with stub executables and no
  network. *Check:* the suite carries the checks of R-OG-32.1 to 32.4 with no real
  `claude` and no account.

### 33. Two design specialists instead of one (R-OG-33)

- R-OG-33.1 The `product_designer` role SHALL be replaced by two roles with their own
  profiles: `ux_analyst` (`agents/ux_analyst.md`, the flow dimension: tasks, flows,
  states and wording, counted and cited from the application as it is) and
  `ui_designer` (`agents/ui_designer.md`, the visual, interaction and accessibility
  dimension: measured mockups, specimens, tokens and states). Both profiles are
  written by the operator's authorisation at the start of this release and are not
  rewritten by the run; `agents/product_designer.md` SHALL be deleted. The roles
  become twelve everywhere the eleven were counted: the role table of `AGENTS.md`,
  `docs/team-workflow.md`, `README.md`, the Profiles page and its gate labels
  (`UX` and `UI`, R-OG-7), the role section of the launch window (R-OG-20.6), the
  prompts of `orchestration/backends.py`, the rules of `agents/team_lead.md`, and
  the count of profiles in the authority (with its re-pin and the spec gate).
  *Check:* `agents/` carries `ux_analyst.md` and `ui_designer.md` and no
  `product_designer.md`; a search finds no `product_designer` outside the history
  under `docs/`; the Profiles page lists twelve roles and the launch window offers
  each; the suite's profile count reads twelve.
- R-OG-33.2 The planning rule SHALL consult both roles when a task affects user
  interaction, a visual interface, terminal presentation or a visual deliverable, in
  two waves: the `ux_analyst` first, whose flow contract the `ui_designer` then
  consumes. Each pins its blocking findings into the requirements through the
  `spec_specialist` like every other specialist (`AGENTS.md`, "Planning"). The
  recommendation of either, when an operator decision with a recommended option
  reaches the pre-check, is followed without posing it (`agents/team_lead.md`, rule
  6). *Check:* the planning prompt names both roles and their order; a stub plan
  with an interface change records two contributions, or two "no impact" findings.
- R-OG-33.3 The deliverables SHALL have fixed places: the flow analysis under
  `docs/design/flows/<task>.md`, the specimens and screenshots under
  `build/previews/`, and the coverage table (each state of the flow's inventory
  against the mock that shows it) in the design note. A design with an empty cell
  in the coverage table SHALL not be approved. *Check:* a test reads the coverage
  table of each design note and reddens on an empty cell.
- R-OG-33.4 This run SHALL put the two roles to work on the page it builds: the
  `ux_analyst` writes the flow analysis of the task "launch a run" and of the task
  "follow a run and act on it" from the served pages, with the counts, the
  state inventory and the friction log, and the `ui_designer` delivers the specimen,
  the redline sheet and the copy deck of the launch page, which R-OG-31 and R-OG-23
  to R-OG-29 then implement. *Check:* `docs/design/flows/` holds both analyses with
  a current and a proposed count, and `build/previews/` holds the specimen at
  the five sizes 320, 768, 1024, 1440 and 2560 px.
- R-OG-33.5 To start the design of an application, the `ui_designer` SHALL always
  create candidate CSS themes: **3 in a `dev` run and 6 in a `prod` run**. These
  defaults SHALL NOT be lowered by the role, and a number of themes stated in the
  request SHALL prevail over them. One third of the themes (1 of 3, 2 of 6, rounded
  up, at least 1) SHALL be project themes, drawn from the project's context
  (README, product name and domain, existing palette, logo, terminology, audience)
  with a short rationale naming the context items used; the others are neutral
  themes that differ clearly from each other. Each theme SHALL meet the contrast
  rules of the profile in light and dark and come with a specimen at the five sizes
  and a favicon in the theme's palette (an SVG source with a dark-scheme variant,
  `favicon.ico` at 16 and 32 px, and a 180 px touch icon); the chosen theme's
  favicon SHALL be the one the pages link.
  *Check:* `build/previews/themes/` holds 3 theme files in a `dev` run and 6 in a
  `prod` run (or the number the request states), and the design note lists which ones are project themes with their
  rationale.

### 34. Theme revision (R-OG-34)

This release changes the themes of the web interface, the Ollama card of
section 35 and the usage gauges of section 36, and nothing else.

- R-OG-34.1 The release SHALL be limited to the themes, the Ollama card and the
  usage gauges: the colour tokens of `orchestration/web/assets/app.css`, the theme
  picker, the favicon, the design documents, R-OG-35 and R-OG-36. No route other than the favicon route
  `/favicon/<name>` of R-OG-34.5, no behaviour, no control other than the picker and the Ollama card's, and no requirement outside R-OG-13,
  R-OG-17, R-OG-18, this section, R-OG-35 and R-OG-36 changes. *Check:* the control census
  (R-OG-22.4) of every page is unchanged but for the picker's options and the Ollama card's, and no
  module outside `orchestration/web/`, `orchestration/bridge.py` and their tests is
  modified.
- R-OG-34.2 The revision SHALL start with a measurement. For each of the ten themes
  of R-OG-18.1 the `ui_designer` SHALL record the computed contrast of every
  text, control, focus-ring and gauge pair, and render the launch page, the run
  page and the questions page at 320, 768, 1024, 1440 and 2560 CSS px, in
  `docs/design/` and `build/previews/`. A pair under WCAG 2.2 AA SHALL be repaired
  and shown before and after. *Check:* the design note holds the table of ten
  themes with measured values, and a planted low-contrast pair fails the suite.
- R-OG-34.3 Each token SHALL be defined once and each theme SHALL redefine only
  tokens, never a selector or a rule. A theme that lacks a token SHALL fail a
  check. Light and dark themes of one family SHALL keep the same hue and
  hierarchy, and the ten themes SHALL differ clearly from each other. *Check:* a
  test lists the tokens of the root block and finds each of them in each of the ten
  themes; a planted missing token fails it.
- R-OG-34.4 The `ui_designer` SHALL propose candidate themes as in R-OG-33.5, 3 in
  a `dev` run and 6 in a `prod` run unless the request states another number, one
  third of them project themes drawn from the project's context, each with its
  specimen at the five sizes. The candidates SHALL be offered, not adopted: the
  picker carries the ten themes of R-OG-18.1 until the operator names a candidate
  to adopt in the decisions file, and an adopted candidate becomes the eleventh
  option, with every pair of R-OG-34.2 measured. *Check:* `build/previews/themes/`
  holds the candidate files, the design note lists the project themes with their
  rationale, and the picker count equals ten plus the adopted candidates.
- R-OG-34.5 Every page SHALL link one favicon: an SVG source that stays legible on
  a dark tab bar, with the `favicon.ico` fallback (16 and 32 px) and a 180 px touch
  icon, all served from the console's own assets, with no external asset. The icon
  SHALL be legible at 16 px. *Check:* every served page carries one
  `<link rel="icon">`, the files are served with their type, and the 16 px render
  is in the design note.
- R-OG-34.6 R-OG-18.2 SHALL keep holding: the choice persists in the browser and,
  with none made, the page follows the system. R-OG-18.3 SHALL hold for every
  theme: no inline style, no inline script, no external asset. *Check:* the checks
  of R-OG-18 pass unchanged for the ten themes and for any adopted candidate.
- R-OG-34.7 The behaviour SHALL be covered offline and SHALL not require any
  provider. The suite SHALL include a plant that lowers one contrast pair and one
  that removes one token from one theme, each reddening a check. *Check:* both
  plants fail the suite.

### 35. A usable Ollama card (R-OG-35)

The card of R-OG-13 assumes an Ollama started as a container: on a host where
Ollama runs natively and answers on `127.0.0.1:11434` it renders "Disabled", no
version and "No model measured", and none of its actions can be used. This section
makes the card read Ollama itself.

- R-OG-35.1 On each load of the Ollama page the console SHALL ask the Ollama that
  answers on `127.0.0.1:11434` for its version (`/api/version`) and its models
  (`/api/tags`), with a bounded timeout and no address other than loopback, whether
  it was started as a container or natively. When it answers the card SHALL read
  "Enabled" with the version Ollama reported. When it does not answer the card
  SHALL read "Disabled" with the reason in text and SHALL send nothing elsewhere.
  *Check:* a stub Ollama on a loopback port answering both routes gives an enabled
  card with its version; a closed port gives a disabled card with its reason; no
  request leaves loopback.
- R-OG-35.2 The model list SHALL be the list Ollama reports: name, size and
  quantization taken from its reply, each model shown even if never measured. The
  verdict of R-OG-13.4 SHALL be shown beside a model once measured and "not
  measured" before. *Check:* a stub reply of two models renders two rows with their
  size and quantization and "not measured"; after "Measure" the verdict appears on
  its row only.
  Amended in v2.9.6: the verdicts are those of R-OG-75.
- R-OG-35.3 While Ollama answers, "Measure", "Download" and "Uninstall" SHALL be
  enabled and SHALL act after the confirmation of R-OG-13.3, and the list SHALL be
  read again after each action. They SHALL be disabled with their reason in text
  only while Ollama does not answer (R-OG-13.5). "Stop" SHALL stay disabled, with
  its reason, when the console does not manage a container. *Check:* against a
  stub each action happens once after a confirmation and none after a refusal,
  the list reflects the result, and with the stub closed every action is disabled
  and states why.
- R-OG-35.4 The image and the GPU lines SHALL show what is measured and
  `not reported` otherwise, never a bare dash or an image the host does not run.
  *Check:* with a native stub the image and the GPU lines read `not reported`.
- R-OG-35.5 The behaviour SHALL be covered offline with a stub Ollama and no
  network. The suite SHALL include a plant that makes the card ignore the models
  Ollama reports and one that enables an action while Ollama does not answer, each
  reddening a check. *Check:* both plants fail the suite.

### 36. Usage gauges that read what the CLI reports (R-OG-36)

The Providers page of R-OG-17 draws no gauge on this host: the Anthropic card says
"No usage reading recorded" and every card shows `version -`, although the
installed Claude Code CLI answers `claude -p "/usage"` with its own report (measured
on 2.1.341): `Current session: 7% used · resets Dec 10, 6:20am (Europe/Brussels)`
and `Current week (all models): 27% used · resets Dec 14, 2am (Europe/Brussels)`,
preceded by a warning line on the end of the sign-in. The parser of R-OG-17.1 reads
another wording, so it finds no window.

- R-OG-36.1 The usage reading of a provider SHALL parse the wording its own CLI
  prints, not a wording the console would prefer. For Claude Code that is one window
  per line `<label>: <N>% used` followed by a separator (`·` or `;`) and
  `resets <date and time> (<zone name>)`; the label is shown as the CLI states it
  (`Current session`, `Current week (all models)` and any other `Current week (...)`
  line). A reset time carries no year and no offset, so it SHALL be placed by the
  named zone and shown in the viewer's system time zone (R-OG-27); one that cannot
  be placed SHALL be shown as the CLI wrote it. *Check:* the synthetic report above
  renders two gauges with 7 and 27 percent and their two reset times, a third
  `Current week (...)` line renders a third gauge, and a line the parser cannot read
  is shown as text and never dropped.
- R-OG-36.2 A gauge SHALL show its percentage and its label in text beside the bar,
  expose the bar with `role="meter"` and its value, and never carry the value by
  colour alone. A value over 100 or under 0 SHALL draw no bar and show the
  sentence as text. The bar SHALL fit from 320 CSS px with no horizontal
  scrollbar, in every theme with the contrast of R-OG-18.3. *Check:* the served card
  carries one meter per window with its value, a planted `140%` draws no bar, and
  the contrast pairs of the gauge pass for every theme.
- R-OG-36.3 A line of the report that is not a window (a warning on the end of the
  sign-in, a note that the figures are approximate) SHALL be shown on the card as a
  notice in text, so the operator sees that the sign-in ends in a few days.
  *Check:* the synthetic warning line renders on the card and no gauge is drawn
  from it.
- R-OG-36.4 The card SHALL show the version its CLI reports with `--version`, read
  with the same bounded child as the status, and `not reported` where the CLI
  answers nothing, never a bare dash. *Check:* a stub CLI answering `2.1.341`
  renders it, and a silent one renders `not reported`.
- R-OG-36.5 A provider whose CLI carries no usage command SHALL keep the sentence
  of R-OG-17.3 with its reason and no gauge, and no number SHALL be invented.
  *Check:* a stub with no usage command renders the reason and no meter.
- R-OG-36.6 The launch window SHALL show, beside each agent it offers, the usage
  percentage of the most consumed window that agent's reading carries (R-OG-36.1),
  in text with its label, for example `Current week (all models):
  27% used`. At or above 80 percent the line SHALL carry a warning in text and the
  launch SHALL stay possible; an agent with no reading shows `usage not reported`
  and no number. The reading is the one stored by the Providers page and a load of
  the launch window SHALL NOT start a child of its own. *Check:* a stored reading of
  7 and 27 percent shows 27 beside its agent, a stored 85 shows the warning and
  leaves Launch enabled, an agent with no reading shows `usage not reported`, and a
  load of the launch window spawns nothing.
- R-OG-36.7 The behaviour SHALL be covered offline with a synthetic report and no
  provider. The suite SHALL include a plant that makes the parser drop one window
  and one that draws a gauge for a value the report did not give, each reddening a
  check. *Check:* both plants fail the suite.

### 37. Usage limits and the plan record (R-OG-37)

A run of release v2.7.1 spent its five-hour allowance and kept going: the agent's
answer "You've hit your 5-hour limit · resets 5:40pm (Europe/Brussels)" counted as an
ordinary failure, so the retry loop relaunched the step about every two seconds until
its budget was gone, and each failure wrote that sentence over the run's plan file, so
the next review had to rebuild a plan that already existed.

- R-OG-37.1 A step whose result states that the agent's usage limit is reached (a
  line `You've hit your <window> limit` with the reset time the agent gives) SHALL
  stop the run with exit status 1, SHALL name that line and tell the operator to resume
  after the reset, and SHALL NOT spend a retry of `--max-retries`. *Check:* a stub
  step answering that line ends the run at once with its retry count unchanged, and a
  failing step with any other message still retries.
- R-OG-37.2 A usage-limit notice SHALL NOT be written as the run's plan
  (`docs/plans/run-<id>-plan.md`) and SHALL NOT create a commit: the plan already
  recorded is left byte for byte as it was. *Check:* after a `plan` step returned a
  plan, a later step returning the limit notice leaves the file unchanged and the
  branch with no new commit.
- R-OG-37.3 The behaviour SHALL be covered offline, with no agent. The suite SHALL
  include a plant that makes the console retry on a usage-limit notice and one that
  lets the notice overwrite the plan, each reddening a check. *Check:* both plants fail
  the suite.

### 38. A visual refresh the operator can judge (R-OG-38)

The pages of the console render with the browser's own defaults: the launch form is a
column of unstyled fields with its button below the fold, a run is a line of text, and
two reviewers signed the design without anyone having looked at a rendered page. The
request of v2.7.1 forbade any change beyond the contrast of the themes, so the roles could
not do better. This section lets a request ask for a refresh and says how it is judged.

- R-OG-38.1 A request MAY ask for a visual refresh of named pages; the "nothing else
  changes" of an earlier release does not bind it. A refresh SHALL define one visual
  language in tokens (a 4/8 px spacing scale, one radius scale, at most three elevation
  levels, status chips that carry a word) and apply it to every page it names. *Check:*
  the stylesheet defines each token once and the named pages use them, with no page left
  in the browser's default look.
- R-OG-38.2 Design work SHALL start from `docs/design/brief.md`, and each decision SHALL
  name the reference or the line of the brief it follows. A role that departs from the
  brief SHALL say so and wait for the operator. *Check:* the design note cites the brief
  for each decision.
- R-OG-38.3 A design SHALL be signed only with the PNG of each changed page at 320, 768,
  1024, 1440 and 2560 CSS px produced by `python tools/shoot.py`, opened and looked at by
  the signing role, with at least two recorded rounds of render, critique and fix. *Check:*
  the images exist for every changed page and width, and the note records the two rounds.
- R-OG-38.4 Each top task SHALL have a budget in `docs/design/journeys.json`: the
  controls met before its primary action, `current` and `target`. The count SHALL NOT
  rise above `current`, and a refresh SHALL lower it towards `target`. *Check:*
  `tests/test_web_journeys.py` passes, and a page planted with twenty more controls
  before the primary action fails it.
- R-OG-38.5 A refresh SHALL keep WCAG 2.2 AA in all ten themes (R-OG-18.3, R-OG-34) and
  the five widths with no horizontal scrollbar. *Check:* the contrast pairs of every theme
  pass and the 320 px render has no horizontal overflow.
- R-OG-38.6 The behaviour SHALL be covered offline. The suite SHALL include a plant that
  raises a task's control count above its budget and one that removes a page's image,
  each reddening a check. *Check:* both plants fail the suite.

### 39. Usage on the Providers page (R-OG-39)

The page reads the usage of Claude Code correctly and reads the other providers wrong. It
offers one "Read usage" button per card, and the operator wants one for the page, a reading
that happens by itself on each load, and a percentage bar for each usage window.

- R-OG-39.1 The Providers page SHALL offer one "Read usage" control for the whole page and
  none per provider card. It SHALL read every provider. A source that uses a credential keeps
  the confirmed click of R-OG-17.1. *Check:* the served page carries exactly one such control,
  and one activation reads each provider once.
- R-OG-39.2 Every load or reload of the page SHALL read the usage of every provider with no
  click, and the cards SHALL show the new reading when it arrives, without a second reload.
  *Check:* with stub CLIs, one page load renders each provider's reading.
- R-OG-39.3 Each usage window SHALL be drawn as a horizontal bar filled to its percentage,
  with its label, the percentage and the reset in text (R-OG-36.2). *Check:* one bar per
  window, and the rendered PNG of the page shows the fill at 320 and 1440 px.
- R-OG-39.4 The builder SHALL run, for each provider installed on the host, the command or
  read the source that reports its usage, record the real output form in the task note with
  personal data removed, and make the reading match it. The operator is not asked for these
  outputs. A provider with no readable usage keeps R-OG-36.5: its reason, no bar, no number.
  *Check:* one synthetic fixture per provider, in the measured form, renders the values it
  states and no other.
- R-OG-39.5 The reading of Claude Code SHALL keep working, including a window line that
  carries further segments between the percentage and the reset, such as
  `Current session: 25% used · 32m of 5h · resets Dec 14, 1am (Europe/Brussels)`. *Check:*
  that line renders a bar at 25 percent with its reset time.
- R-OG-39.6 The behaviour SHALL be covered offline. The suite SHALL include a plant that adds
  a second "Read usage" control and one that stops the reading on load, each reddening a
  check. *Check:* both plants fail the suite.
- R-OG-39.7 The five tests of the usage reading that fail on `main` (reservation R1 of
  `docs/tasks/run-4ef8aa6dd3b6-decisions.md`, in `tests/test_web_gauges.py` and
  `tests/test_web_usage.py`) SHALL pass again, their cause corrected in the parser or in the
  test, and no result SHALL depend on the date or the time zone of the host. *Check:* the five
  pass with the clock set before and after a change of year.

### 40. The agent and model of every step (R-OG-40)

A run created from the command line without `--agent` and `--model` shows `not recorded` in the
"Agent and model" column of its steps (seen on run `4ef8aa6dd3b6`, a `claude` run), although the
console knows which agent ran each step.

- R-OG-40.1 Every attempt SHALL record and show the agent that ran it: the step's own choice,
  else the agent of the run. A model chosen for the step SHALL be shown; with none chosen, the
  model the agent reports serving SHALL be shown, and `model not reported` where it reports
  none. `not recorded` remains only for attempts stored before this rule. *Check:* a stub run
  created with no `--agent` and no `--model` shows its agent on every attempted step, running
  and passed.
- R-OG-40.2 The behaviour SHALL be covered offline, with a plant that drops the run's agent
  from the attempt and reddens a check. *Check:* the plant fails the suite.

### 41. Refresh of the pages (R-OG-41)

The operator asks for the refresh of the pages to be checked, and corrected where it fails.

- R-OG-41.1 The builder SHALL verify, on a running console, what each page updates by itself
  and what it leaves stale, record the result per page in the task note, and correct every
  stale value. *Check:* the note lists each page, each value shown and how it is refreshed.
- R-OG-41.2 With `Auto-refresh` pressed, the run list, a run page and the questions page SHALL
  show every change without a reload (R-OG-6.1): a new run, including one created from the
  command line, and each step's status, attempts, duration, start, agent and model, tasks and
  transcript. A refresh moves neither focus nor scroll position. *Check:* a store changed
  under a loaded page is shown within two polls.
- R-OG-41.3 A reload of any page SHALL show the current state of the store, never an earlier
  one. *Check:* a change followed by a reload renders the new value.
- R-OG-41.4 The behaviour SHALL be covered offline, with a plant that leaves one value of the
  run page out of the refresh and reddens a check. *Check:* the plant fails the suite.

### 42. A stricter test of UX and UI, and a better result (R-OG-42)

The operator wants the tester to be more demanding on UX and UI, and both to be better than
what a first pass produces.

- R-OG-42.1 For a change to a page, the tester SHALL judge the running console itself, not
  only the suite: open the PNG of each page at the five widths of R-OG-38.3 in a light and a
  dark theme, activate every control and record what it did, walk each daily task of
  `docs/design/brief.md` from its page, and check the empty, loading, error and long-text
  states, keyboard use and visible focus. *Check:* the test report holds one line per page,
  width, control, task and state, each with its result.
- R-OG-42.2 The tester SHALL reject on any of these: a control that does nothing or gives no
  visible answer, clipped or overlapping content, a horizontal scrollbar, a page or control
  left in the browser's default look, a value shown stale or wrong, a task over its budget, or
  a departure from the brief with no operator decision. In `dev` the defect goes back to the
  developer for correction before the run ends; it is not only recorded. *Check:* a planted
  dead control and a planted overflow are each rejected.
- R-OG-42.3 The `ux_analyst` and the `ui_designer` SHALL go beyond the two rounds of
  R-OG-38.3: at least three, the last one answering the tester's findings. Each records, per
  page, what was weak, what changed and the before and after PNG. *Check:* the design note
  holds the three rounds and both images for every changed page.
- R-OG-42.4 These duties SHALL be written in `agents/tester.md`, `agents/ux_analyst.md` and
  `agents/ui_designer.md`. *Check:* each profile states its own.

### 43. The interpreter advisory (R-OG-43)

An earlier plan recorded that CPython `3.14.7` carried `CVE-2026-19445` (9.2) and
`CVE-2026-19553` (7.6), corrected in `3.14.8`, and that `R-A-36` blocked any landing. The
operator's answer is to move to `3.14.8`, measure again and re-issue the verdicts. Both
interpreters of this host (Windows `.venv` and WSL) measured `3.14.10` on 2026-12-13, so the
version to install is already passed.

- R-OG-43.1 The run SHALL use CPython `3.14.8` or later and SHALL record the version and the
  `sqlite3` version of each interpreter it runs. *Check:* the task note states both.
- R-OG-43.2 It SHALL measure again, on that interpreter, the full suite, the guard set and
  `sqlite3`. *Check:* the note carries each command and its result.
- R-OG-43.3 The `itso` SHALL re-issue its verdict and the advisory table of `R-A-36` for the
  measured versions, at the new blob of the release pair, confirming from the published advisories that the two identifiers are
  corrected in them. An identifier still in range stays blocking until the operator signs an
  acceptance; the run signs none. *Check:* the table names both identifiers with their source
  and date.
- R-OG-43.4 Every interpreter that runs the console or its suite SHALL load SQLite `3.54.0` or
  later, and the suite SHALL be measured again on it. Measured on 2026-12-13: WSL loads
  `3.54.1`; the Windows `.venv` loads `3.50.4` and is the one to upgrade. *Check:* the note
  gives `sqlite3.sqlite_version` for each interpreter, none below `3.54.0`.

### 44. UTF-8 stays the standard (R-OG-44)

- R-OG-44.1 UTF-8 is the standard (R-OG-30) and every change of this release SHALL keep it: the
  usage readings, the reports and the pages declare their encoding at each boundary, on the
  Windows host as in WSL, and `·`, accents and non-Latin text are shown unchanged. A place found
  to rely on the host locale SHALL be corrected. *Check:* a usage report and a request holding
  such characters render unchanged under a non-UTF-8 host locale.

### 45. A shorter test suite (R-OG-45)

The operator finds the tests too long: they carry duplicates and checks of behaviour that no
longer exists.

- R-OG-45.1 The builder SHALL review the whole suite and remove or merge duplicate tests, tests
  of withdrawn or legacy behaviour, and fixtures nothing uses. It records each removal with its
  reason and, for a duplicate, the test that still covers it. *Check:* the task note lists them.
- R-OG-45.2 No requirement in force SHALL lose its check, and no plant required by this
  specification SHALL be removed. *Check:* each removed test's requirement names a remaining
  test, or is shown to be withdrawn.
- R-OG-45.3 The full suite SHALL be measured before and after on the same host, with its number
  of tests and its wall time, and the slowest tests named and shortened where no coverage is
  lost. The time after SHALL be lower, and `--jobs N` (R-OG-26) SHALL still work. *Check:* the
  note gives both measures.
- R-OG-45.4 The implementation of the tests carries an error to correct: in run
  `4ef8aa6dd3b6` the full suite run by the tester failed 30 checks on the old tree and 26 on
  the new one, while the developer's run reported 5. The builder SHALL find why the result
  differs from one run to another and correct it, in the tests or in the code, so that the
  full suite passes with no failure and no error whoever runs it: developer, tester or
  operator, in WSL and on Windows. A test SHALL NOT depend on the date, the time zone, the
  environment variables of an agent session or the tools installed on the host. *Check:* the
  note gives the cause and the same green result from each of these runs.

### 46. A step that waits and does nothing (R-OG-46)

In run `4ef8aa6dd3b6` the review agent waited more than 25 minutes for the report of a tester
subagent that had been interrupted. No process worked, and the console printed `still running`
every minute.

- R-OG-46.1 The console SHALL tell work from waiting: a turn with no new record of the agent or
  of its subagents and no running child command for 5 minutes (a limit the operator can
  change) SHALL be ended and the step retried, with the reason recorded and fed to the next
  attempt. A long command that is still running is work and is not ended. *Check:* a stub agent
  that waits for ever is ended at the limit and retried; a stub running a long command is not.
  Amended in v2.9.6 by R-OG-74.6: processes that already run when the turn starts do not count
  as a running child command.
- R-OG-46.2 The heartbeat line and the run page SHALL say what the step is doing and the time
  since its last activity, never only `still running`. *Check:* both show the age of the last
  activity.
- R-OG-46.3 A subagent that is interrupted or ends without a report SHALL be reported to the
  agent that waits for it, which starts it again or concludes without it and says so. An agent
  SHALL NOT sleep on a timer in place of that report. *Check:* a stub interrupted subagent
  leads to a restart or a recorded gap, not to a wait.
- R-OG-46.4 The behaviour SHALL be covered offline, with a plant that removes the limit and
  reddens a check. *Check:* the plant fails the suite.

### 47. Mission control: one identity for the whole console (R-OG-47)

The operator asks in v2.9.0 for a product with a recognisable identity, mission control crossed
with industrial instrumentation. The full request is `docs/design/v2.9.0-master-prompt.md`; this
section and sections 48 to 50 are what the run implements. The interface SHALL be clearly more
coherent than the earlier attempt at v2.9.0, which added a second layer of rules over the
existing ones and is not reused.

- R-OG-47.1 For this release the direction of the request supersedes the look of reference R1 of
  `docs/design/brief.md`: graphite background, dark slate surfaces, a restrained electric blue
  accent, muted amber for attention, green for success, red for failure, a technical sans-serif
  and a monospace for identifiers, logs and payloads, from fonts of the host. The brief SHALL be
  updated to say so. Before the choice the designer SHALL compare three directions (mission
  control, industrial intelligence, living agent network) and record them in the design note.
  *Check:* the note holds the three and the choice, and the brief names the new direction.
- R-OG-47.2 There SHALL be one design system: the tokens and components of `app.css` are
  revised in place, each defined once, and no page or layer redefines them. The ten themes, the
  five widths and WCAG 2.2 AA stay (R-OG-18, R-OG-34, R-OG-38.5); the new identity is the default
  look, dark and light. *Check:* no custom property is defined twice for one theme, and the
  contrast pairs of every theme pass.
- R-OG-47.3 A persistent navigation SHALL offer Runs, Launch, Questions, Profiles, Providers and
  Ollama with the product name, the environment (project and phase), a search over what the
  console holds, the health of agents, providers and Ollama, and a count of the questions that
  wait; the current page is unmistakable. *Check:* every page carries it and marks itself.
- R-OG-47.4 The redesign SHALL keep the existing routes, data, controls, confirmations, content
  security policy and poll, with no external asset, font or script and no JavaScript framework.
  It MAY add read-only values computed from the store. A capability of the request that the
  console does not have SHALL NOT be simulated: it is shown as unavailable or left out, and
  listed with its reason in the task note. No mock value is shown as real. *Check:* the control
  census still passes and the note lists each capability of the request as present, added or
  absent.
- R-OG-47.5 Cards, borders and shadows SHALL be used only where they separate ideas; no gradient,
  glow, glass or animation without a meaning, and motion honours `prefers-reduced-motion`.
  *Check:* the critic's report of R-OG-49 names no decorative element.

### 48. The pages of mission control (R-OG-48)

- R-OG-48.1 The Runs page SHALL open on the state of the whole environment: active, completed,
  failed and waiting runs, the average duration, and the run that needs the operator first; then
  the executions with run id, request, agent, model, state and duration, with search and a filter
  by state. *Check:* on a seeded store each figure equals the store's.
- R-OG-48.2 The Runs page SHALL offer an Agent Activity Map that the operator can show or hide:
  one node per agent, model and provider in use, links only for relations the store records,
  state shown by a word and a shape as well as a colour, failures visible. Activating a node
  opens an inspection panel with its runs, steps, errors and the link to the transcript. The map
  SHALL follow the poll of R-OG-41, be usable by keyboard and give the same content as a list at
  320 px. *Check:* a store changed under a loaded page changes the map within two polls, and a
  plant that draws a link the store does not record reddens a check.
- R-OG-48.3 A run's page SHALL let the operator inspect its timeline, the agent's activity and
  messages, errors, the identifiers and, where the store or the transcript records them, token
  counts. A value that is not recorded says so. *Check:* each value of the panel is traced to its
  source in the task note.
- R-OG-48.4 Launch SHALL read as the configuration of a mission: the few things a first run
  needs, the advanced settings the console supports collapsed, and a summary of what will run
  before the launch control, which stays visible at 1024 px. *Check:* the journey budget of
  R-OG-38.4 does not rise.
- R-OG-48.5 Questions, Profiles, Providers and Ollama SHALL be redesigned in the same language on
  what they do today: questions with their run, step and agent beside them; profiles with search
  and filter and a sectioned view; providers with status, models and last check, keys masked;
  Ollama with server state, models, sizes and the actions it has, local inference distinct from
  cloud. *Check:* every value shown before this release is still shown.

### 49. Independent design criticism and quality assurance (R-OG-49)

- R-OG-49.1 Three separate roles SHALL carry the work: the designer and developer who build, a
  design critic in a fresh context who sees only the rendered PNGs and the intended direction,
  never the code or the earlier discussion, and the tester as quality assurance (R-OG-42.1). No
  role approves its own work. *Check:* the design note names the three and quotes the critic's
  brief.
- R-OG-49.2 There SHALL be at least two rounds: capture, critique (score out of 10 on identity,
  composition, typography, hierarchy, spacing, clarity, consistency, usability, technical
  credibility and signs of generic generated design; the five worst weaknesses and their
  corrections), correction, new capture, comparison. The target is 9 out of 10; after three
  rounds the run records the score and what remains and goes on. *Check:* the note holds each
  round with its PNGs, its score and its five weaknesses.
- R-OG-49.3 The redesign SHALL be covered offline: the existing page, control, journey, hygiene
  and contrast tests stay green or are changed with the reason recorded, and new tests cover the
  map, the filter and the inspection panel. *Check:* the full suite passes.

### 50. Resume by itself after a usage limit (R-OG-50)

On 2026-12-13 a run of v2.8.0 met "You've hit your 5-hour limit · resets 1am (Europe/Brussels)",
stopped as R-OG-37.1 asks, and nobody resumed it at 1am. This section amends R-OG-37.1.

- R-OG-50.1 When a step reports a usage limit with a time of reset, the console SHALL wait until
  that time and run the step again by itself, spending no retry of `--max-retries`. It SHALL
  print the time it will resume and keep its heartbeat while it waits. *Check:* with a fake clock
  and a stub agent, the step runs again after the reset and not before, and the run completes.
- R-OG-50.2 It SHALL read the reset forms the agents give: `resets 1am (Europe/Brussels)`,
  `resets Dec 14, 1am (Europe/Brussels)` and a `usage_limit` error carrying `resetAt` in ISO
  8601 (`out of ... allowance`). A named zone the host cannot resolve falls back to the host's
  local time, and the console says so. A limit with no readable time stops the run as R-OG-37.1
  describes. *Check:* one synthetic fixture per form, across midnight and a change of year.
- R-OG-50.3 A reset further than a bound SHALL stop the run and name the time instead of
  waiting. The bound is 24 hours by default, set by `--max-limit-wait` (seconds; 0 never waits).
  *Check:* a reset in three weeks stops the run at once.
- R-OG-50.4 The waiting state and the resume time SHALL be shown by `status` and on the run page,
  and a stop request ends the wait. R-OG-37.2 stays: the notice never overwrites the plan.
  *Check:* both show the time, and a stop during the wait returns without running the step.
- R-OG-50.5 The behaviour SHALL be covered offline, with a plant that retries before the reset
  and one that never resumes, each reddening a check. *Check:* both plants fail the suite.

### 51. The theme picker at the top (R-OG-51)

The operator, looking at v2.9.0, finds the theme picker at the foot of every page.

- R-OG-51.1 The theme picker SHALL be in the header of every page, visible without scrolling at
  320, 768, 1024, 1440 and 2560 CSS px, and no longer in the footer. *Check:* on every page the
  picker comes before the main content, and a plant that moves it to the footer reddens a check.
- R-OG-51.2 The budgets of R-OG-38.4 MAY rise by the one control this move adds before each
  primary action, and no more, with the reason recorded. *Check:* `tests/test_web_journeys.py`
  passes with the new figures.

### 52. Usage bars for every provider, refreshed (R-OG-52)

Measured on 2026-12-14 on the console served from WSL: only Claude Code draws bars. `agy` prints
`Gemini Models<TAB>Weekly Limit Remaining<TAB>100%<TAB>2026-12-21T15:25:09Z`, shown as raw text.
`codex` is never read although `codex app-server` answers `account/rateLimits/read`
(`usedPercent`, `windowDurationMins`, `resetsAt`) with no model call. Vibe reports a monthly
allowance (`usage_percentage`, `reset_at`) through `account/read` of `vibe-app-server`, which
asks for a session first. The Providers page has no Auto-refresh. This section amends R-OG-39.

- R-OG-52.1 Antigravity SHALL be read from `agy -p "/usage"`: each line becomes a window with
  `100 - remaining` as its percentage used, its label and its reset. *Check:* the measured line
  draws a bar at 0 percent with its reset, and a line at 25 percent remaining draws 75.
- R-OG-52.2 Codex SHALL be read from `account/rateLimits/read` of `codex app-server`, one window
  per limit given, labelled by its duration. *Check:* a stub answering `usedPercent` 100 and
  `windowDurationMins` 43200 draws a full bar labelled for the month, with its reset.
- R-OG-52.3 Vibe SHALL be read from its own CLI's `/usage` first, in the measured non-interactive
  form, then from the allowance its app server's `account/read` reports as the in-source
  fallback. Measured on 3.2.9: `vibe /usage` without a terminal answers "Interactive mode needs
  a terminal" and prints no usage, and `vibe -p "/usage"` is never used because the word would
  be read as a prompt and spend a model call, so the CLI probe runs the `/usage` word with no
  stdin and the app server remains the source that reports the allowance. No read of any
  provider calls a model or spends allowance: where Vibe cannot be read so, its card says why.
  The run records the measured form. *Check:* one synthetic fixture in the measured form, and a
  stub-spawn test asserting the exact argv with `stdin=DEVNULL`.
- R-OG-52.4 Wherever the console shows a usage percentage (Providers and Launch) it SHALL draw a
  bar with the percentage and the reset in text. A provider with no readable usage keeps
  R-OG-36.5: its reason, no bar. *Check:* no percentage of usage is served without its bar.
- R-OG-52.5 The Providers page SHALL carry the Auto-refresh control of R-OG-6.1. While pressed it
  reads again, from the sources a load may use (R-OG-17.1) and no more often than every 30
  seconds, and updates bars, reset and time of reading without a reload. *Check:* a stub whose
  percentage changes is shown under a loaded page, and released it is not.
- R-OG-52.6 A card SHALL show its bars first. The other lines a CLI prints are collapsed, and
  times are written as the other times of the console are, never raw ISO text. *Check:* the
  served card holds the notices in a collapsed block after its bars.

### 53. One console on a port, and a page that matches its server (R-OG-53)

On 2026-12-14 a console started the day before from Windows still listened on `127.0.0.1:8765`
beside the one the operator started from WSL. The browser reached the old one: "Read usage"
disabled (`this host has no AF_UNIX`), a stored reading a day old, and `{{ENV}} {{HEALTH}}
{{FINDER}}` in the header, the old code filling the new template read from disk.

- R-OG-53.1 `web` SHALL refuse to start when something already answers on its port, including a
  console reached through the WSL loopback forwarding, and SHALL name the port and say to stop
  the other or choose another. *Check:* with a listener on the port the command exits non-zero
  with that sentence.
- R-OG-53.2 A running console SHALL NOT mix its code with a newer template or asset: it serves
  the ones it started with, or says it must be restarted. No served page holds an unreplaced
  placeholder. *Check:* a template changed under a running server serves no `{{`.
- R-OG-53.3 On a host with no AF_UNIX the disabled reason SHALL say what to do: start the console
  from WSL. *Check:* the served sentence names WSL.
- R-OG-53.4 The behaviour of sections 51 to 53 SHALL be covered offline. Tests that pin the
  earlier markup or behaviour MAY be changed, each with its reason in the task note; a correction
  is not dropped because a test pins the defect. *Check:* the full suite passes.

### 54. The Runs page shows runs (R-OG-54)

The operator takes the questions off the Runs page. On 2026-12-14 that page listed nine questions
and not one run.

- R-OG-54.1 The Runs page and a run's page SHALL NOT list questions or their choices. A run that
  waits shows one line with the number of its open questions and a link to them on the Questions
  page. *Check:* on a store with open questions neither page holds a question's text.
- R-OG-54.2 The Runs page SHALL show the runs themselves high on the page: those running or
  waiting first, then failed, then completed, newest first in each, each with its state, its
  request in a few words and its id, its current or last step and agent, what blocks it, and its
  time and duration. *Check:* the seeded runs are served in that order with those values.
- R-OG-54.3 Each state figure of the overview SHALL filter the list, and durations are written in
  hours, minutes and seconds, never as a bare number of seconds. The page is titled `Runs`.
  *Check:* activating `Failed` leaves the failed runs only, and 16959 seconds reads `4 h 42 min`.

### 55. The Questions page holds what is still open (R-OG-55)

- R-OG-55.1 The Questions page SHALL list open questions only. An answered or withdrawn question
  is no longer shown there or counted; its record stays in the store and in the documents that
  took it (specification, run decisions, task notes). *Check:* answering one removes it from the
  page and lowers the count by one, and its record remains.
- R-OG-55.2 Questions SHALL be grouped under their run, each numbered once: a `Q1` already in the
  text is not written twice. *Check:* no served question starts `Q1 Q1`.

### 56. Answer from the page, then launch the bug-fix run (R-OG-56)

This section amends the rule that nothing is answered from the Questions page.

- R-OG-56.1 The operator SHALL answer a question on the page by choosing one of its choices or
  writing a text, as many questions as they wish; the others stay open. An answer is recorded
  with its time and `operator`, goes through the host-side write service with the confirmations
  and secret masking of the other writes, and may be changed or removed until it is launched.
  *Check:* of three questions, two answered leave one open and two pending answers.
- R-OG-56.2 Each answer SHALL be added to the next bug-fix specification, which the page shows:
  for each, the run, the question, the choice and the text. Answering writes no file in the
  checkout, so it never blocks a run or a delivery. *Check:* the checkout stays clean after an
  answer.
- R-OG-56.3 With at least one pending answer the page SHALL offer one `Launch bug-fix run`
  button. It writes those answers to a new file `spec/bugfix/<date>-<id>.md`, commits it on the
  new run's task branch, never on the default branch directly, and starts the run through the
  existing launch. An answer launched once is not launched again. The button says why when the
  launch is refused (another run on the checkout, uncommitted changes), and the answers stay
  pending. *Check:* one activation creates one run whose specification holds exactly the pending
  answers, and a refused launch keeps them.

### 57. Mark a run failed (R-OG-57)

A run nobody will finish stays `waiting` for ever and holds the operator's attention.

- R-OG-57.1 The operator SHALL mark a run failed from the Runs page, its own page and the command
  line (`fail RUN_ID`), after a confirmation that names the run. *Check:* each of the three marks
  the run.
- R-OG-57.2 A run marked failed SHALL be counted and shown as failed, never waiting or running,
  and its open questions are withdrawn. A run with a live attempt is refused and asked to stop
  first. `retry` remains possible. *Check:* after the mark the waiting count and the open
  questions no longer include that run.

### 58. The review of the Runs and Providers pages (R-OG-58)

The operator asked Gemini to review the pages; the report is
`docs/design/v2.9.2-gemini-review.md` (Runs 3/10, Runs on a phone 2/10, Providers 4/10). The
items below are retained; the others are not asked.

- R-OG-58.1 The header SHALL take one row from 1024 to 1439 px and two rows from 1440 px (R-OG-58.6),
  the theme picker compact inside it (R-OG-51), and at 390 px no more than a third of the first screen. *Check:* the renders at both
  widths.
- R-OG-58.6 The look of the header is locked as delivered on `main` at `b247c35`, and no release
  SHALL change it without a request of the operator that names the header. From 1024 to 1439 px one
  row: brand, search, theme, views. From 1440 px two rows: brand, environment, health, search and
  theme, then the views. At 390 px the views wrap under the fields. At no width is a word split, a
  text cut or an element drawn over another, and the environment stays one line
  `project X · phase Y`. The only link added is `Map` (R-OG-63.3), last on the line of the views; to keep one row from 1024 px
  the spacing between items may shrink, never the words. *Check:* renders at 390, 1024, 1280, 1440,
  1707 and 2560 px look as before the release, and an automated test fails when the environment
  line becomes a flex container or a header link other than `Map` is added.
- R-OG-58.2 A usage window at 95 percent or more SHALL be drawn in the failure colour and say
  `exhausted` or `almost exhausted` in words, one at 80 percent or more in the attention colour.
  *Check:* bars at 50, 80 and 100 percent differ by word and colour.
- R-OG-58.3 A provider that is not installed SHALL show its install command and no `Use this
  provider`, authentication or key control; the provider in use is marked as such. *Check:* a
  card not installed holds no such control, and one card only is marked in use.
- R-OG-58.4 Nothing SHALL be clipped at 320 px. *Check:* the 320 px renders of the changed pages.
- R-OG-58.5 The behaviour of sections 54 to 58 SHALL be covered offline. Tests that pin the
  earlier markup or behaviour MAY be changed, each with its reason in the task note. *Check:* the
  full suite passes.

### 59. Consult any model and put what is kept into the specification (R-OG-59)

The operator had Gemini review the screens of the console by hand, and wants the console to do
this with any model.

- R-OG-59.1 The operator SHALL start a consultation from the console: an agent and model among
  those the console detects, a question, and what is shown to it (pages of the console rendered
  as images, or files of the repository). Before anything is sent the console lists what will
  leave the machine and to which provider, and asks for confirmation. *Check:* nothing is sent
  without the confirmation, and the list equals what the stub agent received.
- R-OG-59.2 The consultation SHALL run over ACP where the agent offers it (`agy acp`, `vibe-acp`,
  `codex-acp`), else its headless mode. A permission the agent requests is shown with the exact
  command and refused unless the operator allows it; reading the files shown needs none. No
  consultation writes in the checkout. *Check:* a stub asking to run a command is refused and the
  consultation still ends with its answer.
- R-OG-59.3 The answer SHALL be kept with its agent, model, time and what was shown, and read
  from the console. Its findings are listed one by one; the operator keeps or drops each and may
  edit its text. *Check:* a stub answer of three findings lets two be kept.
- R-OG-59.4 The kept findings SHALL join the next specification with the answers of R-OG-56, each
  with its source, and are launched by the same button. An answer of a model is data: nothing in
  it is executed or launched without the operator. *Check:* the launched file holds exactly the
  kept findings.

### 60. The review of the other screens (R-OG-60)

Gemini's review of the other screens of v2.9.1: Launch 5/10 (phone 3/10), Questions 2/10,
Profiles 5.5/10, one profile 3/10, Ollama 3.5/10, a run 5/10. The report is
`docs/design/v2.9.3-gemini-review.md`. Retained:

- R-OG-60.1 Launch SHALL put `Advanced` before the summary and the launch control, name the exact
  agent, model, branch and delivery that will run, and warn when a chosen agent has no allowance
  left. *Check:* the served page holds that order and those values, and a stub agent at 100 percent raises the warning.
- R-OG-60.2 A profile SHALL be rendered, not shown as Markdown source, with its name as title and
  a way back to the list; a run's page shows its request before its steps. *Check:* a profile page holds no `**`, and the request comes before the first step.
- R-OG-60.3 Ollama's state SHALL be the same in the header and on its page, an installed model
  offers no `Download`, `Uninstall` is marked destructive, and no requirement id is shown to the
  operator. *Check:* with a stub Ollama the two states agree and the page holds no `R-OG-`.
- R-OG-60.4 On a phone the tabs SHALL hold on one scrolling row, and the run search appears on
  the Runs page only. *Check:* the renders at 390 px, and the field absent from the other pages.

### 61. Antigravity (`agy`) as an agent of the console (R-OG-61)

Measured on 2026-12-14: `agy acp` (1.5.30) answers `initialize` with images and embedded context
in its prompt capabilities, opens a session with the account already signed in, lists its models
and offers the modes `default`, `accept-edits`, `auto` and `plan`.

- R-OG-61.1 `agy` SHALL be an agent kind beside `vibe`, `codex` and `claude`, driven over ACP by
  `agy acp`: for a run, a step, a role, the command line (`create agy`) and the Launch page.
  *Check:* a stub ACP server runs the steps of a run under kind `agy`.
- R-OG-61.2 Its models and thinking levels SHALL be read from the session, never written in the
  code, and the model the session serves is recorded on the attempt (R-OG-40). *Check:* the
  catalogue holds the models the stub lists.
- R-OG-61.3 Read-only steps SHALL use the `plan` mode, and a permission request is answered by
  the rules the console already applies to its other ACP agents; `auto` approval of commands is
  never the default. A store that predates this kind is migrated without loss. *Check:* a
  command asked in a read-only step is refused; an older store opens and keeps its runs.
- R-OG-61.4 A missing sign-in or an exhausted quota SHALL be reported as such, and the usage
  limit follows R-OG-50. *Check:* one synthetic fixture for each.
- R-OG-61.5 `agy` SHALL appear in `Usage of the agents` on the Launch page beside the other
  agents, with a bar per window of its reading (R-OG-52.1), its reset and the warnings of
  R-OG-58.2. *Check:* with a stub reading, the served Launch page shows the bar of `agy`.

### 62. Launch shows what will run by default (R-OG-62)

On the Launch page the operator cannot see the defaults: the summary says `6 choices set`, and
`Apply to all five steps` leaves every per-step selector in place. This section amends R-OG-20
and R-OG-60.1.

- R-OG-62.1 The agent and model of the run SHALL be chosen once, in the main part of the form,
  before `Advanced`, already filled with the default and naming it, for example
  `claude · sonnet (default)`. Every other field with a default shows its value (spec file,
  phase, developers at once, delivery, the branch the console would derive). *Check:* the served
  page names each default without opening `Advanced`.
- R-OG-62.2 All steps use that pair by default and no per-step selector is shown: there is one
  choice. Turning `Same model for all steps` off reveals the per-step selectors, each showing the
  value it starts from; turning it on again hides them and drops their values. *Check:* with it
  on, the form holds one agent and model selector and the launch gives that pair to every step.
- R-OG-62.3 `What will run` SHALL name the agent and model of each step, grouped when they are
  the same (`all five steps: claude · sonnet`), and never a count of choices or `the defaults of
  each step`. A model the agent chooses itself is said so, with the agent's name. *Check:* for a
  default launch and for one with a step changed, the summary names the pairs the run records.
- R-OG-62.4 The page SHALL carry its title `Launch a run` once. *Check:* the served page holds
  one such heading.

### 63. Who talks to whom, and in which phase: a map in 2D then 3D (R-OG-63)

The operator wants to see the flow of consultation and decision between the agents. What is said
is not wanted: who talks to whom, in which phase. The flow is already described in the Markdown
of the repository (`AGENTS.md` "Team workflow", `docs/team-workflow.md`, the profiles of
`agents/`); the map is drawn from that description, not from transcripts.

- R-OG-63.1 The flow SHALL be declared once, as a table in `docs/team-workflow.md`: phase, from,
  to, and the kind of link (consults, assigns, answers, approves, rejects back). The phases are
  the clarification loop, the framing, then the console's steps and delivery; the ends of a link
  are the roles of `agents/`, the primary thread and the operator. The table states what the
  present text of `AGENTS.md` and the profiles says, and adds no rule. *Check:* every role named
  is a profile or one of those two, every role of `agents/` appears, and a plant naming an
  unknown role reddens a check.
- R-OG-63.2 The console SHALL read the map from that table, never from a list written in the
  code, and SHALL say that it is the declared flow, not a record of who talked in a run. *Check:*
  a row added to the table appears on the map.
- R-OG-63.3 A 2D map SHALL show the phases left to right and the roles top to bottom, the kind of
  each link by a word or a shape as well as a colour, and filter by phase and by role. It is a
  page of the navigation, with a `Map` link on the line of `Runs`, `Launch`, `Questions`, `Profiles`,
  `Providers` and `Ollama` (R-OG-58.6), and on a run's page the current phase of that run is marked. The same
  content SHALL be given as a list, used at 390 px and by keyboard. *Check:* the list holds one
  line per row of the table.
- R-OG-63.4 A 3D view of the same data SHALL then be offered beside the 2D one, which stays the
  default: time, role and, where the run records it, the model as the depth; turn, zoom, back to
  front view, and a node opens what the 2D map says of it. It is drawn with no external library
  (R-OG-47.4), stands still with `prefers-reduced-motion`, and is delivered only after the 2D map
  passes its checks. *Check:* 2D and 3D hold the same nodes and links.
  Amended in v2.9.6 by R-OG-76: the 3D view is offered below 640 px too, on request, and 2D
  stays the default.

### 64. Who really talked to whom in a run (R-OG-64)

The operator wants the declared flow of section 63 and also what happened. Measured on
2026-12-14 on the last 60 captured transcripts: 36 delegation calls, each naming the role it
went to (developer, tester, itso, ux_analyst and others). This section amends R-OG-63.2.

- R-OG-64.1 While a step runs, the console SHALL record each delegation the agent reports: the
  run, the phase, who delegated, the role it went to, the time and whether it answered, failed or
  never answered. What was said is not recorded in it. A role the console cannot tell is recorded
  as `unidentified`. *Check:* a stub stream with two delegations gives two records and none of
  their text.
- R-OG-64.2 The 2D and 3D maps SHALL show, for a chosen run and on that run's page, the recorded
  links over the declared ones, telling apart by a word and a shape: declared and used, declared
  and not used, used and not declared. With no run chosen the map is the declared flow and says
  so. *Check:* a seeded run holding one link of each kind shows the three.
- R-OG-64.3 A run that predates this section SHALL be filled from its transcripts where they are
  still present, marked `read from the transcript`. Where they are not, or where an agent reports
  no delegation, the map says which; an empty map never stands for `nobody was consulted`.
  *Check:* the three cases show three different sentences.
- R-OG-64.4 The behaviour SHALL be covered offline, with a plant that draws a link no record and
  no declaration holds, and reddens a check. *Check:* the plant fails the suite.
- R-OG-64.5 When the chosen run reports no delegation (an agent that does not report them, or no
  record and no transcript), a declared link SHALL read `declared, not reported for this run`, with
  its own shape and no fading, and SHALL NOT read `declared, not used`. *Check:* a stub run with no
  report has no `unused` link; a run with records keeps the three markings.
  Amended in v2.9.12 by R-OG-100: for a run whose agent kind is in `REPORTING_KINDS` (R-OG-100.1),
  `declared, not reported for this run` SHALL be read only when no delegation record was recovered
  at all, live (R-OG-64.6) or from the transcript (R-OG-64.8); a reporting kind never gets the
  `does not report delegations` reading of R-OG-77.2 case 5.
- R-OG-64.6 While a vibe step runs, the console SHALL record each delegation from the ACP
  `session/update` `tool_call` and `tool_call_update` notifications of the `task` tool, with a
  `session/request_permission` carrying the same `toolCallId` as a fallback start: the run, the
  phase, who delegated, the role it went to, the time and the outcome, where a `completed` status
  maps to answered, a `failed` status to failed, a refused permission to failed, and a call still
  open at the end of the step to never answered. No prompt, `rawInput` or result text SHALL be
  stored (R-OG-100.4). *Check:* a stub ACP session emitting an answered, a failed and an
  open call gives three records with the mapped outcomes and none of their text.
  A vibe delegation is an `agents.spawn` call (`_meta.tool_name`, `kind` `think`, `rawInput.agent`
  `generic`), read like a `task` call, live and backfilled. Its role is the longest role id made of
  whole words of the title `Starting <name>` (`-` read as `_`), else the first `agents/<id>.md` the
  task names, else a helper. Its `completed` status says the subagent was started, which the record
  reads as answered. *Check:* a spawn titled `Starting review-team-lead` records `team_lead`.
- R-OG-64.7 The delegation tracker SHALL be wired for every agent kind in `REPORTING_KINDS`
  (R-OG-100.1), not only for `claude`: each wiring site SHALL read the one declared set, so the
  tracker and the `reported` flag of R-OG-70.5 never disagree. *Check:* a seeded vibe run records
  its delegations exactly like a seeded claude run.
- R-OG-64.8 A run that predates live vibe recording SHALL be backfilled from its ACP-shaped
  transcript lines (`dir` `in` tool calls plus `dir` `out` permission results), emitting records
  with `source='transcript'`, idempotently keyed on the ACP `toolCallId` (R-OG-100.8), skipping
  unparseable lines (R-OG-100.6). *Check:* a seeded vibe transcript yields the same records as the
  live path, and a second read adds none.

### 65. Sort the runs by column (R-OG-65)

This section amends the order of R-OG-54.2: the operator wants the newest run first.

- R-OG-65.1 The runs SHALL be listed by `Created`, newest first, by default, whatever their
  state. *Check:* seeded runs of mixed states are served in that order.
- R-OG-65.2 Every column that holds a value (State, Run, Request, Step, Agent, Blocked by,
  Created, Duration) SHALL sort the list when its header is activated, ascending then descending,
  with the keyboard too; the header of the sorted column says its direction in a word or a shape.
  Created and Duration sort by their value, not their text, State by urgency, and a row with no
  value comes last. *Check:* a duration of `59 min 20 s` sorts before `1 h 5 min`.
- R-OG-65.3 The chosen sort SHALL stay through the filters and the Auto-refresh, a new run taking
  its place in it, and be offered at 390 px where there are no column headers. *Check:* a run
  added under a loaded page sorted by Duration appears in its place.

### 66. The version shown in the web page (R-OG-66)

The operator wants to see which version the console runs.

- R-OG-66.1 Every page of the console SHALL show in its footer the release version of the code that
  serves it, as `Version vX.Y.Z`, read from the first row of the version table (R-OG-25) once, at
  start-up, like the page files (R-OG-53.2). The header is not changed (R-OG-58.6). *Check:* the
  served pages show the version of the first row.
- R-OG-66.2 When the version cannot be read, the footer SHALL say `Version unknown` and the console
  still starts. *Check:* a fixture with no version table.

### 67. A default model for the chosen provider, and every model chosen from a list (R-OG-67)

Every model field of the console (Launch's single pair, a per-step picker, Consult's picker) is
today a free-text field beside its agent `<select>`: nothing stops a typo or an invented name from
reaching a run. The operator asks for a default that follows the provider, and a model that is
always chosen from a list.

- R-OG-67.1 Each of the seven providers (R-OG-12) SHALL have one default model, declared once in
  the code as a table keyed on the provider, never duplicated per page. *Check:* the seven
  providers each resolve to exactly one default model, read from that one table.
  Amended in v2.9.6 by R-OG-78.5: for vibe, the catalogue's recommended model comes before the
  table.
- R-OG-67.2 When the operator chooses an agent, its model field SHALL be filled with the default
  model of that agent's provider, through the agent-to-provider map already used for the usage
  cards (R-OG-17). This applies to Launch's single pair, every per-step picker, and Consult's
  picker alike. *Check:* choosing each of the four agent kinds fills the model field with its
  provider's default, on all three pickers.
- R-OG-67.3 Every model field SHALL offer only the models the console can name for that agent: the
  measured catalogue when one was read (R-OG-20.5), together with the provider's default model,
  so the field is never empty when nothing was measured. A value outside that list SHALL be
  refused at submission, never silently replaced by the default or clamped to the nearest known
  name. *Check:* a submitted value absent from the list is refused and the run does not start; the
  provider's default model is always a valid choice even with no measured catalogue.
  Amended in v2.9.6 by R-OG-80: a value outside the list is refused only after the refresh of
  R-OG-80.1, and an impossible refresh does not refuse (R-OG-80.3).
- R-OG-67.4 The refusal of R-OG-67.3 SHALL name the field and the value it refused, and SHALL
  apply the same way to Launch, the per-step pickers and Consult: one validation, not three.
  *Check:* the three surfaces share one refusal path and one message shape.
- R-OG-67.5 A model name the console stores after reading a provider's catalogue SHALL be checked
  against the same syntax already enforced on an operator-typed choice (R-OG-20), before it is
  written, so a catalogue read can never introduce a name a hand-typed choice could not. *Check:* a
  stub catalogue entry with a disallowed character is rejected before it is stored.

### 68. The analysis of a run: who was invoked (R-OG-68)

A run's page shows the declared role pairs (R-OG-40) but not which role actually delegated to
which, in that one run. The operator wants that record read on the run's own page, beside the
pairs it already shows.

- R-OG-68.1 A run's page SHALL carry an analysis section, stacked below the role-pairs block, with
  an in-page link to jump to it; no tab control is used for it. *Check:* the served run page holds
  the section and the jump link, in that order.
- R-OG-68.2 The section SHALL list, for that run, every delegation recorded by R-OG-64.1: phase,
  who delegated, the role it went to, when it started, and its outcome and source. *Check:* a run
  seeded with three delegations shows three rows with those five fields.
- R-OG-68.3 A run with no recorded delegation but readable transcripts SHALL show the rows
  reconstructed from them, marked `read from the transcript` (R-OG-64.3), with its own sentence,
  distinct from R-OG-68.4 and R-OG-68.5. *Check:* a transcript-only run shows that sentence and no
  other of the three.
- R-OG-68.4 A run with no recorded delegation and no readable transcript SHALL show a sentence
  saying no source exists for this run, distinct from R-OG-68.3 and R-OG-68.5; it SHALL NOT be
  confused with R-OG-64.3's rule that an empty map never stands for "nobody was consulted".
  *Check:* a run with neither source shows that sentence and no row.
- R-OG-68.5 A run with a recorded source but zero delegations (a step that consulted nobody) SHALL
  show a third sentence, saying this run recorded delegations and none were made, distinct from
  R-OG-68.3 and R-OG-68.4. *Check:* the three sentences of R-OG-68.3, R-OG-68.4 and R-OG-68.5 are
  pairwise distinct text.
- R-OG-68.6 In the analysis of a run, the `reported` reading SHALL be keyed off
  `REPORTING_KINDS` (R-OG-100.1), not off `kind == "claude"`: a vibe run with records SHALL show
  them (R-OG-68.2), a vibe run with a readable transcript SHALL show the transcript rows
  (R-OG-68.3), and a vibe run with neither SHALL show R-OG-68.4 or R-OG-68.5, never the case-5
  sentence of R-OG-77.2. *Check:* a seeded vibe run takes each of the three sentences, and a
  seeded codex run keeps the case-5 sentence.

### 69. The 3D view replays a run and the declared flow (R-OG-69)

The 2D and 3D maps of R-OG-63 and R-OG-64 draw one static picture of the declared flow, the
recorded flow, or both together. The operator wants to watch a run unfold over time on the 3D
view.

- R-OG-69.1 The 3D view SHALL offer a playback control, beside its existing turn/zoom/view
  controls (R-OG-63.4), only where a run is chosen (R-OG-64.2). *Check:* the control is present on
  a run's 3D map and absent from the declared-only 3D map.
- R-OG-69.2 Playback SHALL move along the existing phase axis (R-OG-63.4's time depth), one phase
  at a time, forward or back, and SHALL also be scrubbed directly to a chosen phase. *Check:* the
  control exposes the current phase, moves it one step per activation, and a direct scrub jumps to
  the phase asked.
  Amended in v2.9.6 by R-OG-76.1: the phase axis runs from left to right, not in depth.
- R-OG-69.3 A link recorded before or at the current phase of playback SHALL be drawn; one recorded
  after it SHALL NOT be drawn yet. *Check:* scrubbing to an earlier phase hides a link recorded
  only at a later phase.
- R-OG-69.4 The declared-versus-recorded overlay of R-OG-64.2 (declared and used, declared and not
  used, used and not declared) SHALL stay legible throughout playback: the three kinds remain
  told apart by word and shape at every phase shown. *Check:* each phase of a seeded run keeps the
  three markings distinct.
- R-OG-69.5 Playback SHALL offer a play/pause control that advances one phase per fixed interval
  while playing. *Check:* starting play advances the phase without further input; pausing stops
  it.
- R-OG-69.6 Playback SHALL respect `prefers-reduced-motion` the same way the existing 3D view does
  (R-OG-63.4): camera motion between phases is skipped, the view jumps directly to the chosen
  phase. *Check:* with the preference set, no intermediate camera frame is drawn between two
  phases.
- R-OG-69.7 Playback SHALL apply only to the 3D view: the 2D map and list (R-OG-63.3) are not
  required to offer it, and the existing sub-640 px rule that hides the 3D view (R-OG-63.4) is
  unchanged by this section. *Check:* at 390 px the 3D view and its playback control stay hidden.
  Amended in v2.9.6 by R-OG-76.6: the rule that hides the 3D view below 640 px is superseded,
  and so is the check above. At 390 px the 3D view and its playback are offered on request.
- R-OG-69.8 The behaviour of this section SHALL be covered offline, with a seeded run of at least
  three phases driven through play, pause and a direct scrub. *Check:* the suite covers all three
  actions without a live browser.

### 70. Why a run differed from the declared flow (R-OG-70)

R-OG-64.2 marks a link as declared-and-used, declared-and-not-used, or used-and-not-declared, but
says nothing of why. The operator wants a reading of that difference, not only its marking.

- R-OG-70.1 Each marking of R-OG-64.2 SHALL resolve to one sentence out of a fixed set, explaining
  the difference in that marking's own terms (for example: the declared link was not used because
  the step it belongs to did not run; a used-and-not-declared link happened because the agent
  reported a delegation the flow table does not list). *Check:* every marking kind produced by a
  seeded run resolves to a sentence from the fixed set.
  Amended in v2.9.6 by R-OG-77: the sentences of an omission are those of R-OG-77.2.
- R-OG-70.2 A link whose recorded outcome and source give the console nothing to reason from SHALL
  resolve to a stated sentence of its own, `no recorded reason`, never left blank and never
  confused with one of the sentences of R-OG-70.1. *Check:* a link seeded with no usable outcome or
  source shows that sentence.
  Amended in v2.9.6 by R-OG-77.2: the sentence of case 7 supersedes `no recorded reason`.
- R-OG-70.3 This section SHALL add no field to the delegation record (R-OG-64.1) and no column to
  its storage: every sentence is derived at read time from the marking, the outcome and the source
  the record already carries. *Check:* the delegation record's stored fields are unchanged by this
  section.
  Amended in v2.9.6 by R-OG-77: no column is added, and the reason MAY also be read from the run
  records, the transcripts and the run's decisions and plan files.
- R-OG-70.4 The sentence of R-OG-70.1 or R-OG-70.2 SHALL be the same whichever map renders it (2D,
  3D, or the analysis section of R-OG-68): one function derives it, not one per renderer. *Check:*
  a single seeded link shows the identical sentence on both a 2D render and the analysis section.
- R-OG-70.5 The `reported` flag that drives the sentence cascade and the `unreported` marking SHALL
  be keyed off the one declared `REPORTING_KINDS` set (R-OG-100.1), read at the one flag site, in
  the same commit as the tracker wiring of R-OG-64.7; a kind outside the set SHALL keep the
  `declared, not reported for this run` marking and case 5 of R-OG-77.2. *Check:* a vibe run with
  records shows zero `unreported` rows; a codex run keeps them.

### 71. Choose and add a target git project from the Launch page (R-OG-71)

A run can already target another registered git project (R-OG-24), but a project is added to the
register outside the console. The operator wants to add one from the Launch page.

- R-OG-71.1 The Launch page SHALL offer a control to add a target git project by its local path:
  the console echoes back the path it resolved before adding it, and the project is only added on
  a second, explicit confirmation of that echo. A path given as a URL or any other
  `scheme://` form SHALL be refused before resolution, naming the refusal; only a local path is
  accepted. *Check:* a local path is echoed then added only after confirmation; a `scheme://` value
  is refused before the echo is shown.
- R-OG-71.2 Two additions submitted for the same moment SHALL NOT corrupt or lose either one: the
  register's read-modify-write SHALL be serialised so each addition is read, merged and saved in
  turn. *Check:* two near-simultaneous additions both end up registered, and the register parses
  as well-formed after both.

### 72. Consult's model list, and Consult in the menu (R-OG-72)

Consult (R-OG-59) picks its model from a free-text field today, and the Consult link lives only
inside the Launch page's body text. The operator wants Consult's model held to the same list as
every other picker (R-OG-67), and a link to Consult offered from the menu of every page.

- R-OG-72.1 Consult's model field SHALL follow R-OG-67.2 and R-OG-67.3 exactly like Launch's and
  the per-step pickers: filled with its provider's default, limited to the measured catalogue plus
  that default, and refused, not clamped, outside that list. *Check:* Consult's picker is covered
  by the same parametrized check as the other two pickers.
- R-OG-72.2 A link to Consult SHALL appear in the footer of every page, first among the footer's
  other contents, marked as the current page on `/consult`. This is the footer (R-OG-66.1's
  `{{ASIDE}}`), never the header navigation: R-OG-58.6 locks the header's links to `Map` alone, and
  this placement is required by that lock, not a style choice. *Check:* every served page's footer
  holds the Consult link before its other contents, and the header of every page is unchanged from
  R-OG-58.6.

### 73. The local model as an agent of the console (R-OG-73)

This section replaces the route through OpenCode of R-OG-13.4 for local models: they are driven by
`vibe-acp`, already an agent of the console.

Amended in v2.9.6 by R-OG-75: the measurement of a local model, its verdicts and the agent's
environment.

- R-OG-73.1 `ollama` SHALL be an agent of the console, in Consult, in Launch and on the command line.
  It SHALL run the Vibe ACP client on a configuration of its own, one per model, whose only provider
  is Ollama on loopback; the operator's Vibe settings and keys SHALL be neither read nor changed.
  *Check:* the written configuration names the model and the loopback address, and no other provider.
- R-OG-73.2 Its model list SHALL be the models Ollama reports installed, without a Refresh; with no
  model chosen the first one is taken, and a model not installed SHALL fail the step by name.
  *Check:* a stub list gives the pickers' names and the refusal.
  Amended in v2.9.6: a model judged "Discussions only" cannot be selected for a run (R-OG-75.4),
  and a model not installed ends the step without a retry (R-OG-74.3).
- R-OG-73.3 A consultation of `ollama` SHALL say that what is shown stays on this machine, and the
  web tools of the client SHALL be disabled. *Check:* the confirmation sentence and the written
  configuration.
- R-OG-73.4 An `ollama` run SHALL work one developer at a time and SHALL take no per-role model.
  *Check:* a plan declaring several tasks runs them one by one.
- R-OG-73.5 "Measure", "Download" and "Uninstall" SHALL answer at once and run on; the page SHALL
  show the running state, then the result or the reason it failed, in Ollama's own words. The model
  name SHALL reach Ollama as written, `:` included. *Check:* a stub answering late, and an encoded
  name posted to the route.
- R-OG-73.6 The header of every page SHALL say "enabled" while Ollama answers. *Check:* a page other
  than the Ollama page, with a stub answering.
- R-OG-73.7 The console SHALL create its own Ollama container, `acpgen-ollama`, with
  `tools/ollama_container.sh`: a pinned image, the models in a volume that survives it, the port on
  loopback only, one request at a time and a compressed context cache. *Check:* the script names the
  image, the volume and `127.0.0.1:11434`.
- R-OG-73.8 The agent SHALL give its client the context length Ollama serves the model with.
  *Check:* the written configuration carries it.
- R-OG-73.9 In a step that does not write, a client driven over ACP SHALL answer every
  `session/request_permission` with a reject option, or with a cancelled outcome when none is
  offered. Only the implement step, its declared tasks and their conflict turns MAY accept. *Check:*
  a stub request is refused outside the implement step and accepted in it.

### 74. An operator interrupt is never retried (R-OG-74)

Source: request of release v2.9.6, item 2. Attempts 380 to 428 of one run were 49 attempts
ending `worker was interrupted` within about 25 seconds. This section amends section 46.

- R-OG-74.1 Ctrl+C or Ctrl+Break (SIGINT, SIGBREAK) on a run SHALL stop the run at the current
  step and SHALL NOT be retried, whatever `--max-retries` and `--acknowledge-uncertain` say. No
  usage wait, increment chaining, escalation, later task or delivery operation SHALL start after
  it. The signal decides, even when a child process dies first with another error. *Check:* with a
  stub child, `--max-retries 50 --acknowledge-uncertain` and one interrupt, the step holds exactly
  one attempt and the exit code is 130; the same holds for a parallel wave and for declared tasks.
- R-OG-74.2 The console SHALL print, at once: `Interrupt received: stopping at step <step> (attempt
  <n>) and recording it. Press Ctrl+C again after 2 seconds to force exit.` Once recorded it SHALL
  print: `<step>: interrupted by the operator (attempt <n>). Not retried. Check for partial work,
  then run: python -m orchestration retry <RUN_ID> <step> --acknowledge-uncertain`, then exit 130.
  It SHALL NOT offer `resume`. Between steps it SHALL print `Interrupted before step <step>. To
  continue: python -m orchestration start <RUN_ID>`. In a usage wait, or after a failed or uncertain
  attempt, it SHALL print `Interrupted at step <step>. To continue: python -m orchestration retry
  <RUN_ID> <step>`, with `--acknowledge-uncertain` after an uncertain attempt only. *Check:* each of
  the three situations prints its line, and the printed command continues the seeded run.
- R-OG-74.3 A stop asked on the web page, a turn interrupt of an agent client and a refused model
  (R-OG-80.4) SHALL end the step without a retry too. *Check:* each gives exactly one attempt.
- R-OG-74.4 A further signal within 2 seconds of the first SHALL be ignored, and the record of the
  attempt SHALL NOT be cut short by it. A later one SHALL force exit, try to record, and print
  `Forced exit: attempt <n> may not be recorded. Check: python -m orchestration status <RUN_ID>`.
  *Check:* a burst of signals gives one record; a signal after 2 seconds gives the forced line.
- R-OG-74.5 The attempt SHALL be recorded as `uncertain`, and the run page SHALL say `Interrupted by
  the operator at step <step>; not retried. Check for partial work before retrying.` A consultation
  interrupted by SIGINT SHALL be recorded as `failed`. Ctrl+Break on a consultation is not handled.
  *Check:* the served run page holds the sentence.
- R-OG-74.6 A crash and an idle end (R-OG-46.1) SHALL keep their retries. The idle limit SHALL
  take the set of descendant processes after the handshake and before the prompt (Codex, Vibe) or
  at `system/init` (claude). Those processes SHALL NOT count as a running command. A process
  started later SHALL count. When the turn brings no record, no child SHALL count. *Check:* a
  crash and a silent stub are retried up to the limit; a command started during the turn is not
  ended; a launcher child that runs before the prompt does not keep a silent stub alive.

### 75. What a local model can do (R-OG-75)

Source: request of release v2.9.6, item 3. A model passed "Measure" and then failed its plan step
8 times: it called tools and ended the turn with an empty message. This section amends R-OG-13.4,
R-OG-35.2 and section 73.

- R-OG-75.1 "Measure" SHALL first probe a native tool call. A model that makes none SHALL be judged
  `Discussions only`, and no second probe runs. *Check:* a stub answering in text gets that
  verdict.
- R-OG-75.2 For a model that passes, "Measure" SHALL run one real turn of the `ollama` agent in a
  scratch folder holding one seeded file, read-only, with a time limit. The prompt asks the model
  to read the file and to end with `OUTCOME: {"ok": true, "summary": "<token>"}`. A tool call
  followed by a final message that the console's outcome reader accepts with the token SHALL give
  `can hold a step`. Every other result, a timeout included, SHALL give `tools only: its steps are
  likely to fail`. A probe that could not run SHALL give `not measured`. *Check:* a stub ACP server
  gives each of the three results, and a missing client gives `not measured`.
- R-OG-75.3 The Ollama page and the model pickers SHALL show the verdict in those words. A picker
  option reads `<name> — <verdict>` and its value stays the bare model name. The warning of `tools
  only` SHALL show under the field. A record made before this release SHALL read `not measured`.
  *Check:* the served pages show each verdict and the submitted value has no suffix.
- R-OG-75.4 Only `Discussions only` SHALL bar a model from a run: at creation on the page and the
  command line, and at step start, by one function, without a retry. Its option is disabled in run
  pickers only. Consult SHALL accept every installed model. *Check:* the route and the command line
  refuse it and write nothing; `tools only` and `not measured` are accepted.
- R-OG-75.5 The environment of the `ollama` agent SHALL carry no provider key, and its endpoint
  SHALL be a loopback address. *Check:* a planted key is absent from the child's environment, and
  a non-loopback endpoint is refused.

### 76. The 3D view is a three-dimensional graphic (R-OG-76)

Source: request of release v2.9.6, item 5. This section amends R-OG-63.4 and R-OG-69.7.

- R-OG-76.1 The 3D view SHALL be drawn in SVG with a perspective projection over the three axes
  (phase, role, model), with no library and no inline style. A far node SHALL be smaller, more
  transparent and closer to the paper colour than a near one, and so SHALL a far arc. The phases run
  from left to right on the floor, the roles from back to front on the floor, and the model is the
  height. This supersedes "the model as the depth" of R-OG-63.4. *Check:* two seeded nodes at
  different depths differ in radius, opacity and colour. Two nodes of phases with different models
  differ in height.
- R-OG-76.2 A node SHALL be drawn as a shaded sphere (radial gradient) with a floor shadow and a
  drop line to a floor grid. An arc SHALL be a curve in three dimensions, drawn far to near, and
  SHALL keep the end marks of the 2D map. *Check:* a screenshot after a turn shows curved arcs.
- R-OG-76.3 A label SHALL be at least 12 px with a halo of the paper colour and SHALL never be
  faded. Of two overlapping labels one is hidden; the label of the focused node always shows.
  *Check:* a screenshot shows no overlapping labels.
- R-OG-76.4 A drag of 6 px or more SHALL turn the view. The wheel SHALL zoom only when the graphic
  is focused or Ctrl is held. The arrow keys, `+`, `-`, `0` and Esc SHALL act, the buttons SHALL be
  at least 44 px, and a vertical touch swipe SHALL still scroll the page. *Check:* each input acts
  in a real browser, or the report states which was not tested.
- R-OG-76.5 With `prefers-reduced-motion` the view SHALL move without a tween. The filters and the
  playback of R-OG-69 SHALL be kept. The 2D map and the list SHALL stay the default and the
  authoritative view. *Check:* 2D, list and 3D hold the same nodes and links.
- R-OG-76.6 The 3D view SHALL be usable at 390, 1024 and 1440 px without sideways scroll, and SHALL
  be offered below 640 px on request. *Check:* screenshots at the three widths.
- R-OG-76.7 The view SHALL work offline, request nothing outside the console, and leave the content
  security policy unchanged. *Check:* no external address appears in the served page or script,
  and the policy header is the previous one.

### 77. Why a step or a link was left out (R-OG-77)

Source: request of release v2.9.6, item 6. This section amends R-OG-70.1 and R-OG-70.3.

- R-OG-77.1 One function SHALL return, for each omitted step or link, its sentence, its evidence
  (step, attempt, file, line) and a link. The 2D list, the title of each 2D arrow, the 3D detail and
  the run analysis section SHALL use it. The section SHALL hold a table `Omitted links and steps`
  with the columns `Item`, `Phase`, `Why`, `Evidence`, and SHALL say `Nothing was left out.` when
  empty. *Check:* a seeded case shows the identical sentence on the three surfaces.
- R-OG-77.2 The first case that applies SHALL be told, in this order:
  1. `The step <step> was never reached: the run <stopped|failed|is still running> at <step>.`
  2. `The delegation to <role> was made but failed (<outcome>).` or `The delegation to <role> was
     made but never answered.`
  3. `Phase dev: <role> was not consulted: "<recorded line>".`
  4. `Nothing was recorded for this attempt.`
  5. `The agent <agent> does not report delegations.`
  6. `The step <step> passed with no delegation reported.`
  7. `No recorded reason: this run's own records give nothing to read this difference from.`

  Case 6 applies when no delegation to <role> was recorded, even if the step reported others; the
  evidence says how many. For an "answers", "approves" or "rejects back" link, <role> is the role
  the link starts from.

  A phase that is not a console step (framing, clarification, approval, delivery) reads `The phase
  <phase> is not a console step: the console records no delegation for it.` A link whose records
  all failed SHALL NOT be marked as used without that failure. *Check:* one seeded run per case.
  Amended in v2.9.12 by R-OG-100: case 5 SHALL apply only to a run whose agent kind is outside
  `REPORTING_KINDS` (R-OG-100.1); a run of a reporting kind with no recovered record gets the
  `declared, not reported for this run` marking (R-OG-64.5) and its none-reported sentence,
  never case 5.
- R-OG-77.3 Case 4 SHALL apply only when the run has no delegation record, the step has no
  transcript and the attempt started before the store's first recorded delegation. Declared tasks
  SHALL record delegations like a step. *Check:* a newer run without records does not get case 4.
- R-OG-77.4 The "no impact" line SHALL be quoted as its evidence page shows it (masked), cut after
  500 characters and then followed by `...`, only from a line holding both the exact role id and `no
  impact`, in the decisions or plan file of that run, in that run's project. A file that is gone
  SHALL read `evidence no longer present`, with no link. *Check:* a line naming another role or a
  longer role id is not quoted.
- R-OG-77.5 `?attempt=N` on a step's page SHALL show that attempt. `GET
  /runs/{id}/evidence/plan` and `/evidence/decisions` SHALL show the file with an anchor `L<n>` per
  line. These routes SHALL read those two files of that run only, contained in the project,
  size-capped, masked and escaped. *Check:* a hostile line is inert text, and a symbolic link or a
  `..` path is refused.

### 78. "Test" reads the models and the usage of each provider (R-OG-78)

Source: request of release v2.9.6, item 7. This section amends R-OG-12.6 and R-OG-67.

- R-OG-78.1 "Test" SHALL read the models through the client's own source and SHALL store them as
  that agent's catalogue, as "Refresh models" does: claude and agy by their listing, vibe from
  `~/.vibe/model_catalog_cache.json`, codex from `~/.codex/models_cache.json` (entries of
  visibility `list`), opencode by `opencode models`, qwen and kimi only from a file that names
  models. No unverified `models` command SHALL be started. *Check:* one fixture per source.
- R-OG-78.2 A reader SHALL open fixed files only, SHALL bound their size, and SHALL accept only
  names of the syntax of R-OG-67.5. It SHALL NOT read a credential file and SHALL show no identity
  field. *Check:* missing, oversized, malformed and bad-name sources give a named failure.
- R-OG-78.3 For vibe the newest cache entry (`stored_at_timestamp`) SHALL be read, a model SHALL be
  offered by its id and its aliases SHALL NOT be offered twice. The source and its date SHALL be
  shown. *Check:* fixtures of the outputs of vibe 3.2.2 and 3.2.9.
- R-OG-78.4 The card SHALL say `<n> models detected.`, `<n>` being the length of the stored list,
  which "Details of the report" lists. Launch, the step pickers and Consult SHALL offer that list
  after one "Test". A failed read SHALL name the source and the reason, keep the old list with its
  date and not count as a success. openrouter SHALL say `No agent of this console uses this list.`
  qwen and kimi SHALL say `Not installed`, or `no agent; no verified model source; nothing
  stored`. *Check:* count, list and pickers agree on a stub.
- R-OG-78.5 The default model of vibe SHALL be the first model marked recommended, else the table
  entry when the catalogue lists it, else the first of the catalogue. The table alone applies only
  without a catalogue. The recommended model reads `(recommended)`. *Check:* the three cases.
- R-OG-78.6 The Mistral card SHALL show `Authentication: api_key.` (or its mode) together with
  `Plan: <title>.` and `Pay-as-you-go: on.` or `Pay-as-you-go: off.` when `vibe-app-server` reports
  them, and `not reported` otherwise. No other card shows a `Plan:` or `Pay-as-you-go:` line.
  *Check:* a fixture with a plan and one without.

### 79. "Test" can update the client (R-OG-79)

Source: request of release v2.9.6, item 8. This section amends R-OG-8.1.

- R-OG-79.1 The update commands SHALL come from a table on the server, with no request data and no
  shell: `claude update`, `codex update`, `agy update`; vibe `uv tool upgrade mistral-vibe` for a
  POSIX uv tool install only, else the card says to run `vibe update` in a terminal; opencode, qwen
  and kimi the client's own update command when it is installed and has one, else `This client has
  no update command.` `vibe update` itself is not run: it prompts and has no flag that answers yes;
  accepting it runs the `uv` command above. *Check:* request data changes no argument.
- R-OG-79.2 A confirmation SHALL name the client, its path and the exact command, and SHALL offer,
  in this order, `Cancel` (focused), `Test only`, `Update and test`. No page load, "Read usage" or
  other action SHALL update a client. *Check:* a stub client runs only after `Update and test`.
  Without an update command, the confirmation SHALL say why and SHALL offer `Cancel` and `Test only`
  only.
- R-OG-79.3 An update SHALL be refused while a run, a consultation or another update is active:
  `An update is refused while a run, a consultation or another update is active.` A launch during
  an update SHALL be refused: `Launch is refused while a client update is running.` The check and
  the reservation SHALL be one step. *Check:* two concurrent requests start one update.
- R-OG-79.4 The updater SHALL get only `PATH` (absolute entries), `HOME`, `LANG`, `SYSTEMROOT` and
  the proxy and certificate variables: no `PYTHONPATH`, key or token. It SHALL run in the home
  directory, off the request thread, in its own process group, with standard input closed.
  *Check:* a stub prints its environment and folder.
- R-OG-79.5 After 600 seconds the updater SHALL be terminated, then its process group killed. The
  result SHALL read `The update did not finish within 600 seconds and may be incomplete.` and SHALL
  NOT be retried. *Check:* a stub with a grandchild leaves no process.
- R-OG-79.6 Every other start of a client SHALL set `AGY_CLI_DISABLE_AUTO_UPDATE=1` and
  `DISABLE_AUTOUPDATER=1`. *Check:* a stub client sees both.
- R-OG-79.7 The result SHALL read `Updated: <before> to <after>.`, `Nothing to update:
  <version>.` or `Update failed: <message>`, where `<message>` is one masked, bounded line of the
  client. No raw updater output SHALL be stored or shown; the action SHALL write one audit row.
  Then the console SHALL read the models and the usage again. *Check:* stubs for done, nothing to
  update and failure.

### 80. A model the catalogue does not know (R-OG-80)

Source: request of release v2.9.6, item 9. A run failed at its first step, 10 attempts in 1
second, because a 16-day-old catalogue did not list its model. This section amends R-OG-20.5,
R-OG-67.3 and R-OG-8.1.

- R-OG-80.1 One function SHALL judge a model at Launch, `create` on the command line, step start
  (declared tasks and their conflict turn included) and Consult creation. It judges the stored
  catalogue plus the provider default. When the model is absent it SHALL refresh that catalogue
  once, within a time limit, and judge again. Consult checks at creation only. *Check:* a stale
  stub catalogue followed by a fresh one passes.
- R-OG-80.2 A model still absent after a successful refresh SHALL end the step once: `The model
  <model> is not in the <agent> catalogue (source <source>, read <date>).` *Check:* one attempt.
- R-OG-80.3 When the refresh is impossible, the step SHALL start and the console SHALL print:
  `Warning: the catalogue of <agent> (source <source>, read <date>) does not list <model> and could
  not be refreshed: <error>. The step starts.` *Check:* a stub whose refresh fails.
  Consult then accepts the model and prints no warning.
- R-OG-80.4 A refusal of the model by the client SHALL end the step without a retry, whatever
  `--max-retries` says. A client wording the console cannot verify is recorded as a reservation.
  *Check:* a fixture of each verified wording gives one attempt.
- R-OG-80.5 A refresh SHALL use listing sources only (R-OG-78.1), one at a time per agent, within
  a time limit. A failed refresh SHALL keep the old list and widen nothing. No `GET` SHALL start a
  client. *Check:* serving `GET /launch` starts no process.
- R-OG-80.6 When Launch shows a list older than 24 hours, its script SHALL send one `POST` per
  agent through the write service, without a confirmation, keep the chosen model and say `The model
  list of <agent> was older than 24 hours and was refreshed.` or `The model list of <agent> is
  older than 24 hours and could not be refreshed: <error>. It shows the list of <date>.` *Check:*
  a seeded stale list gives one request and one of the two sentences.

### 81. The plan declares its tasks and the run page explains serial or parallel (R-OG-81)

Source: request of release v2.9.7, item 1. A run of v2.9.6 said "one developer at a time" in prose
and declared no `acp-tasks` block, so the console ran implement as one serial attempt. This section
amends R-OG-19.4 and R-OG-23.1.

- R-OG-81.1 The `plan` step SHALL write exactly one `acp-tasks` block declaring every
  implementation task with `id`, `depends_on`, and owned `files`. *Check:* a stub plan step
  produces a block `parallel.parse_tasks` reads back with the same tasks.
- R-OG-81.2 The `plan-review` step SHALL validate the block and SHALL reject a plan with several
  increments that declares neither the block nor the shared serial file, with one `Error:` line.
  An increment in prose is a heading or bold lead whose first word carries a digit; a hyphenated
  word alone (`Required-role`) SHALL NOT count as one.
  *Check:* a multi-increment prose-only plan is refused; a plan with a block or a named shared
  file passes; a plan with a block and a `Required-role gaps` heading passes.
- R-OG-81.3 A shared file SHALL force serial work; overlapping owned files are serialized in plan
  order. *Check:* a stub plan with two tasks owning one file runs serially even with `N > 1`.
- R-OG-81.4 The run page SHALL explain serial versus parallel with the exact strings
  `serial: the plan declares no tasks`, `serial: tasks T2 and T3 both own <file>`,
  `serial: N tasks, at most 1 at once`, or `N tasks, at most M at once`. *Check:* seeded runs of
  each kind show the exact string; one screenshot per kind.
- R-OG-81.5 Serial versus parallel SHALL be measured on a stub and recorded in the task note with
  duration and peak concurrency. *Check:* the task note holds both measured figures.

### 82. A helper delegation is labelled, not "unidentified" (R-OG-82)

Source: request of release v2.9.7, item 2. The analysis table of a v2.9.6 run showed 20 delegations
with the role "unidentified": the team lead called generic helpers that name no role file. This
section amends R-OG-64.1 and R-OG-68.

- R-OG-82.1 A delegation whose `subagent_type` is not a role id SHALL be stored as
  `target='helper'` with the type in an additive `subagent_type` column and displayed as
  `helper (<subagent_type>)`. *Check:* a stub stream with a generic helper renders
  `helper (<type>)`.
- R-OG-82.2 A record stored before this release, or with no recorded type, SHALL read
  `helper, type not recorded`. *Check:* a seeded legacy record renders that sentence.
- R-OG-82.3 Where the prompt names `agents/<id>.md` or the description names a role, the
  delegation SHALL stay attributed to that role. *Check:* a prompt naming `agents/tester.md`
  records `tester`, never a helper label.
- R-OG-82.4 A helper SHALL never count as a role delegation for R-OG-77 and SHALL appear only in
  the analysis table and omission table, not as a map role row. *Check:* a run whose only
  delegation is a helper still yields the R-OG-77.2 sentence for the expected role.
- R-OG-82.5 The page SHALL explain that a helper is a generic subagent, not one of the twelve
  roles. *Check:* the explanatory sentence is served.
- R-OG-82.6 The helper labelling of R-OG-82.1–82.4 SHALL apply unchanged to vibe-sourced records,
  live (R-OG-64.6) or backfilled (R-OG-64.8): an agent the console cannot attribute to a role
  SHALL be stored as `target='helper'` with `subagent_type=None`, rendered
  `helper, type not recorded` (R-OG-100.7), and SHALL never count as a role delegation
  (R-OG-82.4). *Check:* a vibe record naming no role renders `helper, type not recorded` and the
  expected role keeps its R-OG-77.2 sentence.

### 83. A failed delivery marks the run and says how to retry (R-OG-83)

Source: request of release v2.9.7, item 3. At the end of a v2.9.6 run the delivery git child had
no credentials, the push failed, the run was marked completed, and nothing was merged. This section
amends R-OG-29.2 and R-OG-57.

- R-OG-83.1 The delivery git child SHALL receive exactly the closed allowlist plus
  `GIT_TERMINAL_PROMPT=0` and SHALL NOT receive any secret, token, password, or shell string.
  *Check:* a stub child prints its environment; no credential is present.
- R-OG-83.2 A failed delivery SHALL mark the run `delivery failed` through an additive
  `runs.delivery_error` column. *Check:* a stub delivery that fails leaves the run in state
  `delivery failed`.
- R-OG-83.3 The Runs page and the run page SHALL show `delivery failed`. *Check:* a seeded
  `delivery failed` run renders in the list and on its page.
- R-OG-83.4 The console SHALL print `python -m orchestration deliver --release` plus the waiting
  commit. *Check:* the printed lines name the command and the waiting commit.
- R-OG-83.5 A stub git that refuses the push SHALL be used in tests; the ITSO SHALL review the git
  child environment. *Check:* the stub refusal test and ITSO verdict are recorded.

### 84. The 3D view is a real WebGL2 scene (R-OG-84)

Source: request of release v2.9.7, item 4. The v2.9.6 view was still an SVG perspective
projection, not a convincing 3D scene. This section amends R-OG-63.4 and R-OG-76.

- R-OG-84.1 The 3D view SHALL be drawn in plain WebGL2 from the console's own same-origin script,
  with the SVG view as fallback when WebGL2 is unavailable. *Check:* with WebGL2 disabled the
  fallback draws the same nodes and links.
- R-OG-84.2 The 3D view SHALL use no library, no remote asset, no external address, an unchanged
  CSP, and SHALL work offline. *Check:* a scan finds no external address; the CSP header is
  unchanged.
- R-OG-84.3 The 2D map and the list SHALL stay authoritative; the 3D view SHALL NOT be the only
  place a relation appears. *Check:* 2D, list, and 3D hold the same nodes and links.
- R-OG-84.4 The scene SHALL provide diffuse and specular lighting with one world-fixed light, soft
  floor shadows, shaded tube arcs with clear start and end, depth fog, atmospheric colour by phase,
  an axes gizmo labelled `phase`, `role`, `model`, inertial rotation with damping, double-click
  focus and camera fly, camera presets, labels that never overlap with leader lines, hover or focus
  highlight, and a clear used/omitted/failed distinction. *Check:* each feature is visible in a
  real browser screenshot and described in the task note.
- R-OG-84.5 The view SHALL respect `prefers-reduced-motion`, be usable on touch with one finger
  turning and two fingers zooming, and be reachable by keyboard. *Check:* real drag, wheel, and
  touch are tried through CDP; anything not tested is marked "not tested".
- R-OG-84.6 The view SHALL be checked in a real browser at 390, 1024, and 1440 px, light and dark,
  without sideways scroll. *Check:* screenshots at the three widths are read and described in the
  task note.

### 85. The delivery git child and the delivery state (R-OG-85)

Source: request of release v2.9.8, item 1. The v2.9.7 child still failed on Windows with
`Access to the path 'C:\Windows\system-commandline-sentinel-files' is denied` then `could not
read Username`: with no profile and no temporary folder, Git Credential Manager fell back to
`C:\Windows`. Measured with `git push --dry-run origin main` and the v2.9.7 environment: it fails;
adding `USERPROFILE` alone, `TEMP` alone or `TMP` alone makes it reach the remote; adding
`LOCALAPPDATA`, `APPDATA` or `ProgramData` alone does not change the failure. This section amends
R-OG-83.1.

- R-OG-85.1 On Windows only, the delivery git child SHALL receive, besides the closed allowlist
  and `GIT_TERMINAL_PROMPT=0`, exactly `USERPROFILE`, `TEMP` and `TMP`, copied from the process
  environment when set (the profile so the credential helper finds its home, the temporary folder
  so it does not fall back to `C:\Windows`). It SHALL NOT receive any other variable, any token,
  any `GIT_ASKPASS` or any shell string, and the allowlist SHALL stay closed. *Check:* the child
  environment on Windows holds those three and nothing else beyond the allowlist; a real
  `git push --dry-run` against a local bare repository never prints
  `system-commandline-sentinel-files`; a real `git ls-remote origin` runs when the network is on
  and is skipped, saying so, when it is off; the test fails on the v2.9.7 environment.
- R-OG-85.2 A run that completed but whose delivery failed SHALL read `completed, delivery failed`
  (not `completed`) in the run list and on the run page, a label over the stored `delivery failed`
  state with no new column, with the failing git message (masked), the commit waiting and the exact
  command to retry. *Check:* a seeded run shows the label in the list and on its page.

### 86. Play replays the whole run in the 3D view (R-OG-86)

Source: request of release v2.9.8, item 2. Play only ever showed the phase being studied. This
section amends R-OG-63.4 and R-OG-84.

- R-OG-86.1 Play SHALL replay the run from the recorded start and end times of the attempts and of
  the delegations: phases in order, each step lit while it runs, steps that ran in parallel lit
  together, serial ones one after the other, with a time bar, the elapsed time, a speed control
  (x1, x4, x16), pause, step forward and back, and the phase name and the roles active at that
  moment. *Check:* served data of a seeded serial run, parallel run and failed run give the
  expected frames; Play, pause, speed and step are driven in a real browser.
- R-OG-86.2 Serial and parallel work SHALL differ by shape: parallel branches are drawn side by
  side with a join point, and a status (running, passed, failed, omitted, uncertain) SHALL never
  rely on colour alone (a shape and a label too). *Check:* a screenshot of each case is read and
  described.
- R-OG-86.3 The view SHALL show the phase and role labels always, a legend, a calm background
  consistent with the light and dark themes, and SHALL keep the buttons (zoom, views, reset,
  earlier and later phase, play), WebGL2 with the SVG fallback, no library, an unchanged CSP,
  reduced motion, a phone layout and keyboard reach. The 2D map and the list stay authoritative
  (R-OG-63.4, R-OG-69). *Check:* screenshots at 390, 1024 and 1440 px, light and dark, are read;
  real drag, wheel, touch and Play are tried through CDP; anything not tested is marked "not
  tested".
- R-OG-86.4 Play SHALL replay the delegations recorded for a vibe run — live (R-OG-64.6) or
  backfilled from the transcript (R-OG-64.8) — on the same timeline as the attempts, reading the
  delegation records' end times. *Check:* a seeded vibe run's playback lights a link recorded at
  its phase.

### 87. A step page paginates its transcripts (R-OG-87)

Source: request of release v2.9.8, item 3. The page of one step printed every attempt's transcript
at once.

- R-OG-87.1 The step page SHALL show the latest attempt first and a short list of the others
  (number, status, start, duration), SHALL load one attempt at a time, and within an attempt SHALL
  cut the messages into pages of 50 on the server, with Previous, Next, a page number and `n
  messages`; the browser SHALL NOT receive a whole large transcript. A "show all" SHALL ask first
  when the attempt holds more than 500 messages. *Check:* seeded transcripts of 5, 50, 51 and 5000
  messages give 1, 1, 2 and 100 pages, the first and last message of each page are the expected
  ones, no message is lost or repeated; the size of the reply is measured before and after.
- R-OG-87.2 The deep links to an attempt and to a message, the masking of secrets, the escaping and
  the phone layout SHALL be kept. *Check:* a link to a message on page 3 opens page 3; a seeded
  secret is masked and a seeded tag is escaped; a screenshot of each state is read.

### 88. The console works on another git project (R-OG-88)

Source: request of release v2.9.8, item 4. This section amends R-OG-24.

- R-OG-88.1 A run on a project added with `python -m orchestration projects add` SHALL go from
  the page (Project selector) or the command line (`--project`) through plan, review, approval,
  implement, review, validate and delivery up to the merge on that project's default branch and the
  push to its origin. *Check:* a synthetic repository with a local bare origin completes a run with
  a stub agent from both entries.
- R-OG-88.2 The task branch SHALL be created in the target project and never in the console's
  checkout; plans, decisions, requests and transcripts SHALL go where this specification says;
  a project without `AGENTS.md` or `agents/` SHALL still get the console's role profiles; the
  default branch SHALL be resolved there (`main` or `master`). *Check:* one test per line.
- R-OG-88.3 A dirty tree, a missing origin, a detached HEAD and a project outside the allow-list
  SHALL be refused with a clear reason and SHALL change nothing; two projects SHALL be able to have
  runs at once; the run list and the pages SHALL say which project each run belongs to; Windows and
  WSL paths SHALL both work. *Check:* one test per line, any line that cannot be run here is named
  "not run" with the reason.
- R-OG-88.4 `docs/using-another-project.md` SHALL state how to add a project, what the console
  creates in it, what it never touches, how to launch, deliver and clean up, and the known limits.
  *Check:* the file exists and each topic has a heading.

### 89. Usage is never shown empty (R-OG-89)

Source: request of release v2.9.8, item 5. The Providers and Launch pages showed `usage not
reported` for agents (vibe, ollama) whose client does report one. This section amends R-OG-52.

- R-OG-89.1 Usage SHALL never be shown empty: it is a value or a reason, produced by one function
  that both the Providers page and the Launch page call, with the same sentence on both; where the
  client reports none the sentence says `this client reports no usage`, and where the report cannot
  be read it says so. Where no source gave a value at all, the sentence SHALL say
  `No source gave a usage value for this provider.` and SHALL NOT claim that the provider's CLI
  reported no usage percentage, because a client whose CLI carries `/usage` does report one
  (amended by v2.9.9, R-OG-52.3). *Check:* fixtures of each client's usage output (reported, not
  reported, unreadable) give a value or a reason; both served pages carry the same sentence; the old
  sentence appears on no served page; a screenshot of both pages is read.

### 90. A task never owns a file the console does not merge (R-OG-90)

Source: request of release v2.9.8, item 6. The v2.9.7 run failed 17 times because a declared task
owned `orchestration/pins.py`, which the merge denies. This section amends R-OG-81.

- R-OG-90.1 A task SHALL NOT own a file the console does not merge, and the plan gate SHALL refuse
  an `acp-tasks` block that does, naming the task and the file, before approval. *Check:* a plan
  declaring `orchestration/pins.py` is refused by name; a plan without it is accepted.
- R-OG-90.2 The plan gate and the merge SHALL apply one denial list, the same function, to every
  workspace; code the console itself needs lands outside declared tasks. *Check:* the gate and the
  merge call the same function.

### 91. The agent and model of a step can be changed (R-OG-91)

Source: request of release v2.9.8, item 7. A run started with an unusable model could only be
repaired by editing the store. This section amends R-OG-20.3.

- R-OG-91.1 The agent and model of a step that has not run SHALL be changeable by
  `python -m orchestration retry <run> <step> --agent A --model M` and by the same action on the
  run page, which asks for a confirmation naming the pair, and never by editing the store; each
  change SHALL be recorded in the audit table with the old and the new pair. *Check:* the command
  changes the pair and one audit row holds both pairs; the page confirmation names the pair.
- R-OG-91.2 The change SHALL be allowed only for a step that is failed, stopped or pending, never
  while it runs. *Check:* each state is allowed or refused with a clear reason that changes nothing.

### 92. The attention banner on polled pages (R-OG-92)

Source: request of release v2.9.9, first limb - the WaveMascot forks' "needs you" alert, ported
within `R-OG-6.2`/`R-OG-10.7` (no new route, no egress, no decoration that carries no
information). This section is new in v2.9.9.

- R-OG-92.1 Every polled page SHALL carry one client-side attention banner, hidden in the served
  markup, shown when a run's open-question count rises from zero to N: "Run `<id>` waits for your
  answer — N open question(s)." with a link to that run's questions on the Questions page and a
  Dismiss button scoped to the browser session. *Check:* the served body of each polled page
  carries the one hidden banner container; a page without it reddens.
- R-OG-92.2 The banner SHALL be announced once through the existing `#live` region, SHALL auto-hide
  when the count returns to zero, and SHALL stay dismissed until the next rise; a run row with open
  questions SHALL carry `data-attention`. *Check:* the script's banner contract (rise, dismiss,
  auto-hide, live-region sentence) is asserted from its source, and the run-row chip is fed by
  the poll; a planted missing announce reddens.
- R-OG-92.3 The banner's sound, when enabled, SHALL be a two-tone WebAudio cue gated by the Alerts
  card's Sound toggle for the question event, with no new asset and no inline script, so
  `CSP_LITERAL` stays byte-identical. *Check:* `CSP_LITERAL` is asserted unchanged and no new asset
  is served.

### 93. The per-event Alerts card (R-OG-93)

Source: request of release v2.9.9, first limb - the forks' per-event screen/sound switches, ported
as screen and sound only (remote channels are declined, R-OG-94). New in v2.9.9.

- R-OG-93.1 The Questions page SHALL carry an Alerts card naming four events - a run waits for an
  answer, a step failed, a run completed, a run needs inspection - each with a Screen and a Sound
  `aria-pressed` toggle button. *Check:* the served card holds exactly the eight toggles with their
  labels and pressed states, and the control census row moves in the same commit.
- R-OG-93.2 Each toggle SHALL act through the write service, which persists the preferences as one
  owner-only JSON sidecar under the console root (0700/0600, `write_json_owner_only`), served
  read-only; when the page started no write service each toggle SHALL be disabled with its reason.
  *Check:* a toggle POST writes the sidecar with mode 0600, the served card reads it back, and the
  no-service page disables with its reason.
- R-OG-93.3 The preferences SHALL be honoured at event time: with Screen off the event shows no
  banner, with Sound off the event emits no cue. *Check:* a stub event with sound off emits nothing,
  and the honoured-at-event path is asserted from the script's contract.

### 94. Fork features deliberately not ported (R-OG-94)

Source: request of release v2.9.9, first limb. The WaveMascot forks also carry mascot persona
styles and Telegram-style remote Allow/Deny; both are declined. New in v2.9.9.

- R-OG-94.1 Mascot personas SHALL NOT be ported: a persona is a decoration that carries no
  information, and the existing header theme picker already covers the styling axis
  (`docs/design/brief.md`). *Check:* no persona control is served on any page.
- R-OG-94.2 No remote Allow/Deny action SHALL be added: non-loopback egress stays refused
  (`REFUSAL_EGRESS`) and the hub stays GET/HEAD-only (R-OG-10.7, R-OG-6.2). *Check:* the route
  table holds no new mutating hub row and the egress refusal is unchanged.

### 95. The acp-tasks block is described once, with a literal example (R-OG-95)

Source: request of release v2.9.10, item 1 (lessons R-OG-L12, R-OG-L3). Run e3e23116f488 failed
`plan-review` 24 times with "the acp-tasks block must be a non-empty JSON list": two models wrote
`{"tasks": [...]}` and were never told why it was refused, because no instruction a model reads
carries an example. This section amends R-OG-81. New in v2.9.10.

- R-OG-95.1 The parser SHALL accept the `acp-tasks` block as a bare JSON list of task objects, or as
  an object with the single key `tasks` holding that list, and SHALL refuse any other key, naming
  both accepted shapes. Every place that tells a model to write the block (the `plan` and
  `plan-review` prompts, `agents/developer.md`, `agents/team_lead.md`) SHALL carry this literal
  example, from one shared constant (`TASKS_BLOCK_EXAMPLE`):

```acp-tasks
[
  {"id": "T1", "depends_on": [], "files": ["src/a.py", "tests/test_a.py"]},
  {"id": "T2", "depends_on": ["T1"], "files": ["docs/a.md"]}
]
```

  *Check:* a test fails if any of those places lacks the example, if the example differs from this
  block, or if `parse_tasks` does not read it back as two tasks; `{"tasks": [...], "x": 1}` is
  refused.
- R-OG-95.2 The `plan-review` prompt SHALL tell the reviewer that the console's parser verdict
  decides and that the reviewer SHALL NOT claim the plan "validated" on its own word. The console
  SHALL run `parse_tasks` and `validate_plan_coverage` on the plan before it accepts the review's
  result, and SHALL put the exact refusal in front of the model on the retry. *Check:* a stub
  review that writes the wrong shape is refused with the parser's text, and the retry prompt
  carries that text.
- R-OG-95.3 A step SHALL stop after 3 identical failures (the normalized result text, with paths and
  timestamps removed), with `stopped after 3 identical failures: <quoted result>`; a different text
  resets the count, and the stop is independent of `--max-retries`. *Check:* a stub model that keeps
  writing the wrong shape gets one refusal text, retries at 1 and 2, and stops at 3, never 24; a
  different failure resets the count.
- R-OG-95.4 The count SHALL be kept per step, so that a step passing in a fix loop does not reset
  another step's count; when the console wrote the refusal (its leading `Error:` lines), those lines
  alone are the normalized result text. *Check:* the same refusal under reworded prose, and the same
  review refusal across passing `implement` steps, both stop at 3.


### 96. Usage comes from one function, everywhere (R-OG-96)

Source: request of release v2.9.10, item 2 (lesson R-OG-L13). "vibe usage not reported", an empty or
contradictory usage on Providers and Launch, and codex "100% used" with an uncheckable reset date
survived v2.9.8. This section amends R-OG-89. New in v2.9.10.

- R-OG-96.1 Every place that shows or reads a usage SHALL call the one usage function
  (`views_json.usage_state` or its successor): the Providers page (card and details), the Launch
  page, the Ollama page, the run page, the JSON routes and the CLI (`python -m orchestration
  usage`). A place that shows no usage (the header, the Runs list, the Map, Consult, where the
  code shows none) SHALL say so in the task note rather than format one. *Check:* a static scan of
  `orchestration/**/*.py` and `web/assets/app.js` fails when a place formats a usage itself (the
  function and the token-usage code of `transcripts.py` are the allowlist); a planted place reddens
  it; one served-page or CLI test per place.
- R-OG-96.2 A reading SHALL be a value (used percent, window, reset date, plan name, pay-as-you-go
  state) or one of the closed reasons, each one sentence: `this client reports no usage`,
  `not installed`, `not signed in`, `the source could not be read: <which, why>`,
  `older than <time>`; never an empty line and never `not reported` alone. *Check:* fixtures of each
  of claude, codex, agy, vibe and ollama (and the cards of openrouter, qwen and kimi) in each state
  (reported, none, signed out, unreadable, stale), read on this machine under
  `tests/fixtures/usage/<client>-<version>.txt` with the source and client version, or
  `not run: <reason>`; no figure is invented.
- R-OG-96.3 Every reading SHALL show its age and refresh on Test and on "Read usage"; a reading older
  than a day SHALL say `stale`. A value that exhausts a window SHALL show the reset date in the
  operator's time zone and what the console does about it (the usage-limit stop, R-OG-37, R-OG-38).
  *Check:* a stale age, a reset date in a non-UTC zone and the 100% case each read the stated text
  on the served page; a screenshot of Providers, Launch and the run page is read.
- R-OG-96.4 Vibe SHALL show its plan name and pay-as-you-go state beside `Authentication api_key`
  when both are true; Ollama SHALL show its local models, the container state and the context
  actually served, not a percent. The console SHALL name itself to Vibe's app server with the
  `cli` entrypoint, so it reads the credential the operator's own `vibe` uses; an API plan, which
  has no allowance, SHALL read `this client reports no usage`. *Check:* the Vibe fixture reads
  `plan` and `pay-as-you-go`; a stub app server receives the `cli` entrypoint; an API-plan answer
  gives that reason; the Ollama fixture reads the models and the served context.
- R-OG-96.5 A fixture SHALL hold no account id, email, organisation, token, absolute home path,
  session id, exact timestamp or reset identifier; the masking writer is an allowlist. *Check:* a
  scan of `tests/fixtures/usage/` for each of those fails on a planted leak.

### 97. A delivery done by hand is recorded (R-OG-97)

Source: request of release v2.9.10, item 3 (lesson R-OG-L10). Run 1027f6f3c9ed (v2.9.9) was merged
and tagged by hand and still read "delivery failed". This section amends R-OG-85. New in v2.9.10.

- R-OG-97.1 A delivery completed by `deliver` or any other path SHALL clear `completed, delivery
  failed` and its delivery error. *Check:* a seeded failed run, delivered through a stub, no longer
  reads failed in the list, on the run page, in the CLI or in the JSON route.
- R-OG-97.2 A run in `delivery failed` whose waiting commit is an ancestor of the default branch
  SHALL read `completed, delivered by hand`, with the detail `merged as <short sha> outside the
  console`, in a neutral (not red) badge; the console SHALL decide it with `git merge-base
  --is-ancestor` on the repository, never from a value the run supplies. A run whose commit is not
  merged, or whose commit is missing, keeps the failure and its retry command. *Check:* a real
  temporary git repository with merged, not-merged and missing-commit cases; a run-supplied value
  is ignored; a screenshot of the list and of the run page is read.
- R-OG-97.3 Every git child of this derivation SHALL use the console's resolved executable and
  minimal git environment. A delivery whose release publication failed after the merge SHALL keep
  its failure until the release tag and remote branch hold the commit, and a delivery failure with a
  multi-line reason SHALL keep its waiting commit. *Check:* each of the three cases is tested; the
  merge shown is the one that brought the commit in, not a later one.


### 98. A read-only step never blocks the delivery (R-OG-98)

Source: request of release v2.9.10, item 4 (lesson R-OG-L11). Delivery of run 1027f6f3c9ed was
refused for `docs/plans/run-<id>-review.md` and `-validate.md`, untracked because those steps run
read-only with git denied. This section amends R-OG-83. New in v2.9.10.

- R-OG-98.1 After a `review` or `validate` step passes, the console SHALL commit that step's report
  file on the task branch, by an explicit path (the run id validated as hexadecimal; no
  `git add -A`), so that the tree is clean and the delivery does not fail for it. *Check:* a stub
  review step that writes its report and cannot commit leaves a clean tree and a delivery that
  succeeds; only the report files are committed. Before a delivery the console SHALL likewise
  commit the run's `docs/tasks/run-<id>-decisions.md`, and a target project's failed delivery
  SHALL print `start <run>` as the retry. The same holds for every `run-<id>-*.md` file the run left
  under `docs/tasks` or `docs/plans`. *Check:* a modified decisions file and an untracked report are
  committed, and no other file.
- R-OG-98.2 When the tree is still unclean at delivery, the refusal SHALL list the files, name the
  step that wrote each and give the one command that commits them. *Check:* a seeded unclean tree
  prints the files, the steps and the command.
- R-OG-98.3 The console SHALL redact a step report before committing it, on the step's final
  verdict (a `dev` acceptance included). The command of R-OG-98.2 SHALL name step reports only; any
  other file is listed and left to the operator, and the command SHALL NOT be cut. *Check:* a
  planted token is absent from the committed blob; planted hostile names and a `.env` never appear
  in the command.


### 99. An uncertain step may change its model, with acknowledgement (R-OG-99)

Source: request of release v2.9.10, item 5. To move run e3e23116f488 from mistral to sonnet the
operator had to mark the whole run failed, because `retry --agent --model` refuses an uncertain
step. This section amends R-OG-91.2. New in v2.9.10.

- R-OG-99.1 The agent and model of an uncertain step SHALL be changeable through the same audited
  command and the same page action as R-OG-91.1, provided the operator acknowledges partial effects:
  the CLI requires `--acknowledge-uncertain`, and the page confirmation is titled `This step may
  have partly run`, says that files or commits may already exist and are not undone, and enables its
  confirm button only once `I accept partial effects` is checked, with Cancel as the default focus.
  The audit row SHALL record the acknowledgement; the console SHALL NOT acknowledge on the
  operator's behalf, and SHALL refuse an unknown model or a step that is not uncertain. *Check:* an
  uncertain step without the flag is refused and nothing changes; with it the pair changes and one
  audit row holds both pairs and the acknowledgement; a screenshot of the confirmation is read.
- R-OG-99.2 R-OG-91.2 otherwise stands: a running step, a passed step, and a step with a live
  attempt SHALL be refused with a clear reason that changes nothing. *Check:* each state is allowed
  or refused as stated.

### 100. Vibe delegations are recorded and reported (R-OG-100)

Source: request of release v2.9.12. In a vibe run every declared link read `declared, not reported for
this run`, because the delegation tracker was wired only for `claude` and the `reported` flag
hard-coded `kind == "claude"`. This section amends R-OG-64.5, R-OG-68, R-OG-70, R-OG-77.2 and
R-OG-82. New in v2.9.12.

- R-OG-100.1 The console SHALL declare one set `REPORTING_KINDS = ("claude", "vibe")` in one
  place; every site that decides whether a run's agent reports delegations — the tracker wiring of
  R-OG-64.7, the `reported` flag of R-OG-70.5, the sentence cascade, case 5 of R-OG-77.2 and the
  analysis of R-OG-68.6 — SHALL read that one set, and a kind outside the set SHALL keep the
  not-reporting behaviour. *Check:* each of the five sites reads the declared set; adding a third
  kind to the set changes all five, and removing `vibe` reverses them.
- R-OG-100.2 A run whose agent kind is in `REPORTING_KINDS` SHALL have its delegations recorded
  and reported on every served surface — 2D map, 3D view, list and run analysis: a vibe run with
  records SHALL show zero `unreported` rows and the recorded sentence, and a vibe run with no
  recovered record SHALL keep `declared, not reported for this run` with the none-reported
  sentence, never case 5 of R-OG-77.2. *Check:* a seeded vibe run with records and one with an
  empty transcript show the two sentences, and neither shows case 5.
- R-OG-100.3 The reason sentence of a link of a vibe run SHALL be derived by the same one function
  as every other link (R-OG-70.4), byte-identical on the 2D map, the 3D view, the list and the
  analysis, and a transcript-sourced row SHALL be marked `read from the transcript`
  (R-OG-64.3). *Check:* a seeded vibe link shows the identical sentence on the four surfaces with
  the transcript mark.
- R-OG-100.4 No prompt, `rawInput` or result text of a vibe tool call SHALL be stored in a
  delegation record: the role SHALL be resolved only through the same identification function as
  the other kinds, and `subagent_type`, when kept, SHALL be bounded to 64 characters. *Check:* a
  stub session whose tool call carries a sentinel prompt yields a record holding no sentinel
  anywhere.
  Vibe itself delegates through `agents.spawn` calls (R-OG-64.6): their title, and the
  `agents/<id>.md` their task names, are read to resolve the role and are not stored.
- R-OG-100.5 The delegation record schema SHALL NOT change: live vibe records and backfilled ones
  use the existing fields, with `source='transcript'` marking the backfill (R-OG-64.8).
  *Check:* the stored fields of a vibe record are exactly those of a claude record plus the
  source value.
- R-OG-100.6 Unparseable lines of an old ACP transcript SHALL be skipped without aborting the
  backfill and without storing any fragment; a vibe run keeps `declared, not reported for this
  run` only when no record was recovered at all, never case 5. *Check:* a transcript mixing
  corrupt lines with parseable ones yields the parseable records only, and the backfill completes.
- R-OG-100.7 A vibe delegation whose agent cannot be attributed to a role SHALL be stored as
  `target='helper'` with `subagent_type=None`, rendered `helper, type not recorded` (R-OG-82.2), and
  SHALL never count as a role delegation (R-OG-82.4). *Check:* a stub call naming no role renders
  `helper, type not recorded` and the expected role keeps its R-OG-77.2 sentence.
- R-OG-100.8 The backfill of R-OG-64.8 SHALL be idempotent, keyed on the ACP `toolCallId`:
  reading the same transcript twice SHALL add no second record. *Check:* a second read of a
  seeded transcript leaves the record count unchanged.
