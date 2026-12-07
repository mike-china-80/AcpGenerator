# Orchestrator GUI — human-readable mirror (English)

> **Not in force:** this mirror is not the authority. The governing text is `spec/acpgen_and_monitor.spec`, and the component it described was withdrawn at `bf2a923`.
>
> Derived from `spec/acpgen_and_monitor.spec` — the governing authority; this mirror states no rule it does not state.

## What this is

A web interface, served from a Docker container, to manage the ACP (agent
control plane) run flow and the agent role profiles in `agents/`. It replaces
the earlier idea of a local tkinter window.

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
  dimension it gates; edit a profile only through a draft pane behind an
  explicit confirmation.
- **Drive the hub**: a REST API (`/api/hub/*`) so an external hub can read the
  aggregated status, fetch the pending interrogations, deliver their answers
  under a single-use hub token, and monitor the jobs (steps, attempts, retries,
  elapsed time, decisions register). Every hub call is audit-logged and
  redacted.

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
  - **API key**: masked field (`…FwAA`) with "Replace key", "Save", "Remove
    key". The key stays on this machine, in a file reserved for your account
    (or in the CLI's config file); it is never re-displayed nor shared with a
    project, and no secret enters the container (R-OG-4.3).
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

## How it runs

`docker build` from the Dockerfile next to the spec, then `docker run` with the
console state mounted read-only and the port published on loopback only
(`127.0.0.1`). A non-loopback bind is refused. No secret ever enters the image
or its environment. Clean shutdown on SIGTERM.

## Where the rules live

All normative clauses, route tables, requirement IDs (`R-OG-*`) and acceptance
checks are in [spec/acpgen_and_monitor.spec](../old_spec/acpgen_and_monitor.spec) and
[AGENTS.md](../AGENTS.md) for the project build team workflow and the blob pin.
The monitoring.spec GUI is not built.
