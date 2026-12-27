# Orchestration console

How to run the team workflow with the local console (the `orchestration`
package, Python standard library only) using Python commands from the
repository root. The console drives an ACP agent server (`vibe-acp` by default,
`codex app-server` as fallback) and `acpgen` application steps; it never
commits, pushes, or touches the database itself.

## Prerequisites

- Python 3.11 or later. On Windows, use `.\.venv\Scripts\python.exe` when the
  virtual environment is inactive.
- Agent runs: `vibe-acp` on `PATH` (Mistral Vibe in ACP mode, standard ACP
  protocol over stdio; its credentials come from the launching environment,
  e.g. `MISTRAL_API_KEY`). If `vibe-acp` is absent, the console falls back to
  `codex app-server --stdio`, which requires an authenticated `codex` CLI on
  `PATH` and the project trusted in Codex, so `.codex/config.toml` is loaded.
  The console verifies the "Use the AcpGenerator team workflow" marker before
  starting an ACP session.
- ACP runs: `acpgen` on `PATH` (`acpgen.exe` on Windows), for example after
  `pip install -e .` in the activated virtual environment. ACP runs need only
  `AGENTS.md` at the workspace root; Codex runs additionally require
  `.codex/config.toml`.
- Console state lives in the git-ignored `.acp-orchestrator/` directory.

## Agent workflow (the team workflow)

Before `create`, the primary thread runs the clarification loop with the
`team_lead`, `spec_specialist` and `analyst`: the analyst's multiple-choice
questions go to the operator until the request is clear. The run then starts
as below.

```text
python -m orchestration create vibe "Describe the requested change"
python -m orchestration start RUN_ID
python -m orchestration show RUN_ID plan-review
python -m orchestration approve RUN_ID
python -m orchestration start RUN_ID
```

Replace `RUN_ID` with the ID printed by `create`. The step sequence is `plan`,
`plan-review`, `approval`, `implement`, `review`, `validate`. The console pauses
at `approval`: only the operator approves the reviewed plan. Every step runs
read-only except `implement`, which gets workspace-write access. In a read-only
step, a permission request of `agy`, `vibe` or `ollama` is refused (`R-OG-73.9`).

Ctrl+C or Ctrl+Break stops the run at the current step, is never retried and
prints the command that continues it. On the web page, "Measure" (`/ollama`)
says whether a local model can hold a step, "Test" (`/providers`) reads a
provider's models and can update its client after a confirmation, and a run page
lists under "Omitted links and steps" why each link or step was left out.

- `status RUN_ID --watch` monitors the active step in a second terminal.
- `stop RUN_ID` requests a stop; the active turn is interrupted over ACP
  (`session/cancel` for vibe-acp, `turn/interrupt` for the Codex App Server).
  `resume RUN_ID` continues the same session/thread and inspects partial work
  first. Long turns print a heartbeat line every 60 s so the client connection
  is not cut during silent periods.
- `retry RUN_ID STEP` reruns only the named step in a fresh attempt and
  invalidates downstream results. The step name is **required**
  (`retry RUN_ID plan-review`, not `retry RUN_ID`). Retrying a planning step
  requires a new plan approval. Use `start RUN_ID` to continue after a retry.

Gotcha: `start RUN_ID` refuses to run while a step is `failed` or `uncertain`
("Inspect it before using retry"). The recovery sequence is always:
`show RUN_ID STEP` → `retry RUN_ID STEP [--acknowledge-uncertain]` →
`start RUN_ID`. `--acknowledge-uncertain` is only needed when the step is
`uncertain` (partial work to inspect), not when it is plain `failed`.

Auto-retry loop: `start RUN_ID --max-retries N` re-runs a failed step in-process
up to N times — each previous failure is fed back into the next attempt's prompt
(the correction loop), and a run already sitting on a `failed` step is re-queued
first. An `uncertain` step is only auto-retried with `--acknowledge-uncertain`.
Fix loop: a failed `review` does not re-review the same commit — the console
re-queues `implement` instead (the review findings are fed into the implement
prompt), so the agent corrects the work and `review` runs again on the new
result (`review -> implement -> review -> ...`). The N-retry budget bounds the
whole loop, escalation included.
The default is 50. Example: `python -m orchestration start RUN_ID --max-retries 5`.
In this mode a **passed** `plan-review` is also auto-approved and the run chains
straight into `implement` (approval stays manual without `--max-retries`).

Escalation: when a step has used all N auto-retries and still fails (a problem
the agent cannot solve by retrying alone), the console escalates **once per
step** to the operator (only with `--stdin` on a terminal) — using the agent's own `questions` when present,
otherwise a synthesized guidance question — and runs one final
operator-guided attempt with your answers fed back. Skipping every question
(Enter) aborts the run; otherwise the questions are printed and the run
stops. A step that eventually passes lets the run continue to the end.

Operator decisions inside the loop: when a failed attempt's `OUTCOME` carries a
`"questions": [{"question": "...", "choices": [...]}]` list (decisions that
belong to the operator), **the console never waits for you**: it prints them,
records them and, in `prod`, exits `1`; in `dev` it runs the step again and
the agent decides. Only `start RUN_ID --stdin`, on a terminal,
prompts for each question —
numbered choices when `choices` is given, free text otherwise, Enter to skip —
and feeds the answers into the next attempt's prompt
("Operator answers to the previous attempt's questions").
- `show RUN_ID STEP` prints the attempt history and results; `list` prints all
  run IDs.

## Incremental runs

When the plan is split into increments, `validate` lists the ones still to
deliver and the console goes back to `implement` until the list is empty. The run
is delivered once, after the last increment. A cycle that shortens the list costs
no retry; one that does not costs one against `--max-retries`.

## Forced continuation in dev

In phase `dev`, `review` and `validate` can send the work back twice. The third
refusal in a row is accepted: its findings are appended to the run's decisions
file and the run goes on.

## Lessons from earlier reviews

The `plan` and `plan-review` steps receive what `review` and `validate` refused in
the other runs of this workspace. The plan file then lists the error classes that
apply and the check that prevents each one.

## Delivery (merge, push, release)

The console delivers finished work itself — it commits only the run plan, `docs/plans/run-<RUN_ID>-plan.md` (the agent
commits on the `task/*` branch with the Mistral Vibe trailer), but when a run
completes on a `task/*` branch, `start` automatically merges the branch into
the repository's default branch (`main` here, resolved as described in
[AGENTS.md](../AGENTS.md#task-branches-and-releases)) with a `--no-ff` merge
commit in a temporary worktree, pushes that branch, verifies the published
commit with `ls-remote`, and — when the run request contains `release vX.Y.Z` —
creates the `vX.Y.Z` branch and annotated tag at the published commit and
pushes both. After a verified push, the local checkout is synced too: checkout
of the default branch plus `merge --ff-only` of its remote-tracking ref
(best-effort — a local sync failure never fails the delivery). Use
`start RUN_ID --no-deliver` to skip delivery. The same delivery is available manually:

```text
python -m orchestration deliver [--release] [--no-push]  # version read from the authority
```

Delivery refuses a dirty worktree (commit on the task branch first) and a
non-`task/*` branch, and fails the `start` if the push cannot be verified.
The merge source is the **local** task branch: delivery pushes it first, and a
refused push stops the delivery before anything is merged or released.

## The run entry phase (v1.17)

A run records the phase it was created under, and the phase is fixed for the life
of the run: `dev` records that the Project Lead may bypass a non-critical issue to
prove the concept (rule 8 of [agents/team_lead.md](../agents/team_lead.md)), `prod`
records that no bypass is taken. **The phase gates no step** - `plan`,
`plan-review`, `approval`, `implement`, `review` and `validate` run in the same
order in both phases - and it never changes what a step may write.

```text
python -m orchestration create vibe "Describe the requested change" --phase dev
python -m orchestration start RUN_ID
python -m orchestration status RUN_ID          # line 1: "phase dev (default)" when no operand was given
```

- **The flag is on `create` (all three kinds), on `sandbox run` and on
  `issue-token`, and it carries no parser default.** With no `--phase` the run
  records `phase dev` **and** `phase_source default`; with `--phase dev` it records
  `phase dev` **and** `explicit`, because an explicit `dev` and an absent operand
  are different acts. Nothing infers a choice from a value.
- **`start RUN_ID --phase …` refuses**, by design and by flag presence:
  `Error: --phase is set when the run is created; create a new run to change it.`
  (exit 1, one line). An out-of-set operand is refused earlier with
  `Error: --phase must be dev or prod.` (exit 2), before any store is opened.
- **A `sandbox_run` token binds the phase.** `issue-token --sandbox NAME
  sandbox_run --phase prod` stores it in the token, the MCP tool
  `orchestration_sandbox_run` requires a matching `phase`, and a mismatch is
  refused with `Error: --phase does not match the token issued for this sandbox
  run.` and **spends** the token - a two-value guess cannot be retried on the same
  token.
- **Where it renders.** `list` prints the bare value on every row; line 1 of
  `status` prints it with `(default)` or `(unrecorded)` when the run did not choose
  it. An out-of-set value prints `unknown`, an absent (empty) value prints `-`, and
  a stored value is never echoed. The GUI status pane inherits the same text and
  the Runs tab gains no column.
- **The store migrates itself once**: `runs` gains `phase` and `phase_source` on
  the first open of an older `.acp-orchestrator/state.sqlite3`, inside one
  transaction, and pre-existing rows read `phase dev` with `unrecorded`.
- **Two limits worth knowing before relying on it.** The domain is not enforced at
  rest, and a stored `explicit` proves no act: a direct `UPDATE` can forge the
  provenance, and `tokens.used = 1` cannot prove what ran. Rule 8's reservation
  record is a record an operator writes, not a control the console enforces.

Spec: [spec/acpgen_and_monitor.spec (Part A)](../old_spec/acpgen_and_monitor.spec)
§11.2, `R-A-12` to `R-A-14`.

## Generating from a specification file## Open operator questions (v2.3.0)

When a step ends with open operator decisions, the console writes them to the
run's questions register and prints the block of
[spec/acpgen_and_monitor.spec (Part A)](../old_spec/acpgen_and_monitor.spec) §11.5.
The verb reads that register back, so the questions survive the terminal that
showed them.

```text
python -m orchestration questions RUN_ID
```

- **One block, 80 columns.** A constant header, one `Q{j}/{n} ` line per question,
  one `  {j}) {label}` row per option, the endorsed row alone carrying
  ` (recommended)`, and one closing line: the answer is given through the
  `operator_delegate` in the primary thread, never from this command.
- **The console never reads standard input unless `--stdin` is given.** The decisions are
  printed, the run exits `1`, and `questions RUN_ID` reads them again
  (`R-A-20`).
- **The register is not a second log.** It is deleted with its run, statement by
  statement in the drop's own transaction (`R-A-21`); only the `audit` row
  outlives it. A `sandboxes` row names its run without a foreign key, so the same
  transaction clears that reference: the row survives, `run_id` becomes `NULL`,
  and `sandbox_for_run` stops resolving a dropped run. The register is created by the store's own migration, statement by
  statement, never by a script-mode call (`R-A-27`).

## Generating from a specification file

Per [AGENTS.md](../AGENTS.md), a request can be a path to a file in `./spec/`.
To launch the team workflow on the agent control plane specification:

```text
python -m orchestration create vibe "spec/acpgen_and_monitor.spec (Part A)"
python -m orchestration start RUN_ID
python -m orchestration show RUN_ID plan-review
python -m orchestration approve RUN_ID
python -m orchestration start RUN_ID
```

Generation is incremental and resumes from existing local state
([spec/acpgen_and_monitor.spec (Part A)](../old_spec/acpgen_and_monitor.spec) §18):
`list` shows the runs already present in `.acp-orchestrator/`, `start RUN_ID`
resumes the existing ACP thread instead of spawning a new one, attempts and
transcripts append to the existing history, and both the GUI's live tail (v1.5,
spec §16.8) and the CLI's `transcript --follow` stream the selected transcript
`tail -f`-style. `--follow` is run mode only (it is refused with `--raw` and
with `--external`).

## Example

```text
# 0. Activate the environment and create the run from the request.
cd C:\DEV\AcpGenerator
.\.venv\Scripts\Activate.ps1

# 1. Create the run. A "release vX.Y.Z" marker in the request makes delivery
#    cut that version; without one, the version is read from the release
#    authority's Version row.
python -m orchestration create vibe "spec/acpgen_and_monitor.spec (Part A)"
# RUN_ID is printed
RUN_ID

# 2. Run: the agent writes the plan on the task branch.
# On a failure: Error: Check for partial effects, then use retry with --acknowledge-uncertain.
python -m orchestration start RUN_ID [--acknowledge-uncertain]

# 3. Release: --release takes no argument. The branch and the annotated tag are
#    created at the published commit, with the version read from the authority.
python -m orchestration deliver --release
```

## ACP manifests

Save an ordered manifest and run it:

```json
{
  "steps": [
    {"name": "select-source-objects", "args": ["select", "--file", "selection.yaml"]}
  ]
}
```

```text
python -m orchestration create acp path/to/manifest.json
python -m orchestration start RUN_ID
```

- Allowed step commands are the [spec/acpgen_and_monitor.spec (Part B)](../old_spec/acpgen_and_monitor.spec) section 5
  set: `discover`, `select`, `suggest`, `validate`, `generate`, `deploy`,
  `diff`. All eight commands of that section are registered in the CLI, and all
  eight resolve to a real handler in this build; the CLI's fallback line
  `Error: <cmd> is not implemented in this build` answers only a handler module
  that is absent, so a step that named one would fail cleanly instead of
  producing partial output. The eighth command, `gui`, is loopback-only and is
  not a console step.
- Arguments are passed to `acpgen` as separate strings, without a shell. A step
  passes only on exit code 0, once its effects are durable. An ACP stop takes
  effect at the next step boundary.
- Before retrying a failed or uncertain step, inspect possible partial effects
  (`status`, `show`) and use `retry RUN_ID STEP --acknowledge-uncertain`. The
  console does not roll back changes.
- Run database-backed commands such as `deploy` only against an approved test
  environment, through the application entry points. Keep credentials out of
  manifests and requests; the application reads them from `conn.yaml` and the
  environment variables it names.

## Transcripts and agent detection

Every JSON-RPC message exchanged with the ACP agent server (`vibe-acp` by default, Codex App Server fallback) is captured as a
redacted, best-effort JSONL transcript per attempt under
`.acp-orchestrator/transcripts/<run>/<step>/<attempt>.jsonl` (the closed key set
is masked to `key: ***REDACTED***` and a shape pass masks a token-shaped value; a
capture failure never fails the turn). Explore it with:

```text
python -m orchestration transcript RUN_ID STEP [--attempt N] [--raw] [--last N]
```

Pretty mode renders one line per record, under one label of the closed set
(`PROMPT`, `AGENT`, `THOUGHT`, `TOOL`, `PERMISSION`, `USAGE`, `STATUS`, `UPDATE`,
`ERROR`, `WARN`, `RAW`); a record whose kind the set does not name takes
`UPDATE`. `--raw` prints the stored lines. Lines are fitted to 80 columns
without dropping a timestamp, a label, a status word or an id, and a line over
80 columns exists only when it carries one of those tokens. `--follow` streams
the selection live (run mode only). Unknown run/step/attempt, pending steps, and
ACP steps without an ACP session exit non-zero.

`agents detect [--json]` scans the local machine read-only (PowerShell CIM on
Windows, `/proc` on POSIX, `ps -W` fallback) and refreshes the per-workspace
`agents` registry in `.acp-orchestrator/state.sqlite3`; `agents list` merges the
registry with a live scan without writing. Detected processes are classified by
an ordered signature table (`codex-app-server`, `codex-acp`, `vibe-acp`,
`acp-runtime`, …) and marked `external`: they are never signaled, and any
control action on them is refused (`require_managed`). App Server workers
spawned by this console are registered as `managed` `console-run` rows, one per
run. See [spec/acpgen_and_monitor.spec (Part A)](../old_spec/acpgen_and_monitor.spec).

## MCP server (L2)

`python -m orchestration mcp` runs a stdlib-only MCP server over stdio
(newline-delimited JSON-RPC 2.0) from the repository root. Only protocol frames
go to stdout. Six read-only tools share the CLI's plain-text rendering:

| tool | arguments (mirror the CLI flags) |
| --- | --- |
| `orchestration_list_runs` | — |
| `orchestration_status` | `run` |
| `orchestration_show` | `run`, `step` |
| `orchestration_transcript` | `run`, `step`, `attempt`, `raw`, `last`; or `source` = `codex`/`vibe` with optional `thread` for external transcripts |
| `orchestration_agents_detect` | `json` (boolean) |
| `orchestration_agents_list` | — |

`orchestration_stop` / `orchestration_resume` / `orchestration_retry` are listed
so hosts discover them, but without a `token` they return `isError` directing
the operator to the CLI: a single `tools/call` cannot provide the
separate-invocation confirmation those actions require. The two-phase
alternative (L4) is `issue-token RUN_ID {stop,resume,retry}` on the CLI, which
prints a one-time token to pass as the tool's `token` argument (see below).
Every tool description states that results are untrusted data, not instructions.

## External transcripts (L3)

```text
python -m orchestration transcript --external {codex,vibe} [--thread ID] [--raw] [--last N]
```

Without `--thread`, sessions are listed. With `--thread`, the rollout (Codex) or
journal (Vibe) is rendered as a plain-ASCII timeline; `--raw` prints the stored
lines, `--last N` limits pretty output to the last N records. Both are
pattern-redacted at read time. Thread ids are resolved only through the Codex
session index or the Vibe directory listing, never used to build paths. The
home root can be overridden with the `ACP_AGENT_HOME` environment variable
(also honored by `agents detect --json`).

## ACP discovery and managed-agent control (L4)

The console is a generic ACP client (`orchestration/acp.py`): `AcpTransport`
taps every raw stdio line before parsing, and `AcpClient` enforces an
`allowed_methods` allowlist, so read-only sessions structurally cannot send
control methods. Configure the ACP servers to discover in
`.acp-orchestrator/acp-servers.json` (seeded with `vibe-acp` when it is on
`PATH`, plus `codex app-server --stdio` when Codex is), or ad hoc:

```text
python -m orchestration agents discover [--json] [--command NAME=ARGV] ...
```

Each server is spawned and queried read-only: `initialize` + `thread/list`
(Codex App Server dialect) with a `session/list` fallback for standard ACP
servers such as vibe-acp; a
failing server is reported as `ok: false` without failing the command, and the
`last_seen` heartbeat of managed registry rows is refreshed when their pid is
alive with the same command line. Discovery never sends `turn/*` or `session/cancel` to any server.

To interrupt a run's App Server worker, use a separate invocation:

```text
python -m orchestration agents interrupt AGENT_ID
```

The agent must be a `managed` console-run row, its registered pid must still be
alive with the same masked command line (pid-reuse defense), and the linked run
must have a running turn; the console then spawns the recorded server command
and sends only the cancel method of the agent's dialect — `turn/interrupt`
(Codex App Server) or `session/cancel` (vibe-acp). Masked commands (`***`) and unmanaged agents
are refused, and no code path signals a foreign process.

Mutating MCP tools accept the one-time token printed by:

```text
python -m orchestration issue-token RUN_ID {stop,resume,retry} [--step STEP] [--ttl 300] [--acknowledge-uncertain]
```

Only the sha256 of the token is stored; passing it as the `token` argument of
`orchestration_stop`/`resume`/`retry` validates and consumes it atomically. A
reused, expired, or mismatched token is refused and changes nothing.

## Transcript rotation (L4)

```text
python -m orchestration rotate-transcripts [--max-bytes N] [--dry-run]
```

Transcript files larger than `--max-bytes` (default 10 MiB) are rotated to
`.jsonl[.N].gz` archives (never overwriting an existing archive, `0600`
preserved); attempts still running are skipped and `--dry-run` only reports.
`transcript` reads the newest archive when the live file has been truncated.

## Agent control plane, transcripts, and MCP

Since the agent-control-plane increments (see [spec/acpgen_and_monitor.spec
(Part A)](../old_spec/acpgen_and_monitor.spec)), the console also exposes
monitoring commands: `agents list` / `agents detect [--json]` / `agents discover
[--json]` / `agents interrupt AGENT_ID`, `transcript RUN_ID STEP` and
`transcript --external {codex,vibe}`, `rotate-transcripts`, `issue-token`, and
the stdio MCP server (`python -m orchestration mcp`).

## Monitoring GUI (L5)

```text
python -m orchestration agent-monitoring [--interval SECONDS]
```

Opens a local desktop monitoring window (tkinter, stdlib only) over the same
control plane: a live agent list (managed rows first, masked commands, read-only
poll — the registry is never written by the GUI), a Threads tab refreshed on
demand via `agents discover` (never on the poll timer), a Runs tab with the
selected run's status, and a Transcript viewer that reuses the CLI renderers (20
000-char cap included) plus a **live tail** of the selected transcript in the
left pane (v1.5, the `tail -f` equivalent: append-only incremental reads,
1000-line cap, rotation reset, redaction at read time — spec §16.8). The only
state-changing action is **Interrupt** on a managed console-run row, behind a
modal confirmation dialog that defaults to "No"; run-level
`stop`/`resume`/`retry` stay on the CLI / MCP token path. If tkinter or a
display is missing, the command exits 1 with `Error: …` and no traceback. No
network listener, no credentials, no signaling of foreign processes; snapshots
never expose the spawn argv (`endpoint`) or token hashes.

## Keeping the machine awake during long runs

Long unattended sessions — the monitoring GUI, `status RUN_ID --watch` — are
easier to follow when the machine does not go to sleep mid-run. On Windows,
on AC power:

```powershell
PS C:\> powercfg /change standby-timeout-ac 0
PS C:\> powercfg /change monitor-timeout-ac 60
```

The first command sets the AC standby timeout to 0 (never sleep); the second
keeps the display turning off after 60 minutes, so the screen still powers
down. Both only change the active power plan's AC timeouts — adjust the
values, or revert to your usual standby timeout, when you are done.

## Tests

The console contract is covered by offline synthetic tests:

```powershell
.\.venv\Scripts\python.exe -B -m unittest discover -s tests
```

## Related

- [README.md](../README.md#workflow-console) — console quick reference.
- [Team workflow per client](team-workflow.md) — roles and delegation per AI client.
- [AGENTS.md](../AGENTS.md#team-workflow) — normative workflow policy.
- [spec/acpgen_and_monitor.spec (Part B)](../old_spec/acpgen_and_monitor.spec) — the `acpgen` specification.
