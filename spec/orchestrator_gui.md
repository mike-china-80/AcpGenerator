# Orchestrator GUI — human-readable mirror (English)

> **Not in force:** this mirror is not the authority. The component text it mirrors, Part D of `old_spec/acpgen_and_monitor.spec`, is **revision v2.1**, a draft not in force.
>
> Derived from Part D of `old_spec/acpgen_and_monitor.spec` — that part is the single authority; this mirror states no rule it does not state.
>
> History: the text of versions v1.0 to v1.2 was withdrawn from `spec/` at `bf2a923`. It was restored at v2.0 and is now at v2.1, still a draft, not in force.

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

- **Watch**: `achat runs list`, `achat status RUN_ID [--watch]`,
  `achat show RUN_ID STEP`, `achat transcript RUN_ID [--raw] [--last N]`.
- **Control** (mutating, token-gated): `achat issue-token RUN_ID
  {stop,resume,retry}` then `achat stop|resume|retry RUN_ID --token …`. Without
  a valid, unused, unexpired token the action is refused.
- **Maintain**: `achat rotate-transcripts [--max-bytes N] [--dry-run]` gzips
  oversized transcripts.
- **GUI**: `achat monitor` — local tkinter window (read-only polling, live
  tail, WSL/SSH-X11/native Windows, modal `default="no"` for the
  only mutating action).
- **MCP**: `mcp` — stdio JSON-RPC server, read-only tools
  (`runs_list`, `status`, `show`, `transcript`); mutating tools need a token.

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

**Not in this build.** Five provider controls are refused this cycle and
render one `not in this build` row naming their clause: the usage percentages
(R-OG-12.4), the hub's own measurement (R-OG-12.5), the "Test" button
(R-OG-12.6), "Measure" / "Download" / "Uninstall" (R-OG-13.3) and the native
tool-call probe (R-OG-13.4). The rule that renders them is R-OG-13.5; the
clauses stay in the component text.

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

## Where the rules live

All normative clauses, route tables, requirement IDs (`R-OG-*`) and acceptance
checks are in Part D of [acpgen_and_monitor.spec](../old_spec/acpgen_and_monitor.spec), revision
v2.1, a draft not in force. The rest of that file is the governing authority, and
[AGENTS.md](../AGENTS.md) carries the project build team workflow and the blob
pin. The monitoring.spec GUI is not built.
