

# Acp mapping generator for data transform

## references

https://docs.oracle.com/en/database/data-integration/data-transforms/using/python-api-oracle-data-transforms1.html

## need

We need to be able to create Row datavault schema from our CDC_view (view implemented to ease the capture between actives and history tables as they are extracted by goldengate ) layer into the RDV schema of our dwh.

We weed also populated them using micro batches (first time it will be init load)

## Quick start on Windows

Use Python 3.11 or later. Open PowerShell at the repository root and create a
virtual environment.

```powershell
py -3 -m venv .venv
```

### Install from source

Use an editable install when you want changes to the checkout to take effect the
next time you run `acpgen`.

```powershell
.\.venv\Scripts\python.exe -m pip install -e .
```

### Build and install a wheel

Use this option to build an installable package. The wheel filename carries the
version `acpgen.__version__` declares, which the packaging test ties to the
Part B `Component version` row of `old_spec/acpgen_and_monitor.spec`, so the
commands below use a wildcard instead of a fixed filename. If your shell passes
the pattern through unchanged, list `build\wheels\` and install the
`acpgen-*.whl` file it contains.

```powershell
.\.venv\Scripts\python.exe -m pip wheel --no-deps --wheel-dir .\build\wheels .
.\.venv\Scripts\python.exe -m pip install .\build\wheels\acpgen-*.whl
```

### Launch the commands

```powershell
.\.venv\Scripts\acpgen.exe --help
.\.venv\Scripts\python.exe -m orchestration --help
```

Use [ACP metadata and selection](#acp-metadata-and-selection) for the commands
that discover a source schema and select tables or views. For ACP workflow runs
through the console, activate the virtual environment in that terminal so the
console can find `acpgen.exe` on `PATH`.

```powershell
.\.venv\Scripts\Activate.ps1
```

### Run tests

Install the test extra to run the complete test suite.

```powershell
.\.venv\Scripts\python.exe -m pip install -e '.[test]'
.\.venv\Scripts\python.exe -m pytest
```

The orchestration console and its own tests use only the Python standard library.

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests
```

## ACP metadata and selection

Create a local `conn.yaml` for the read-only source connection. Set the named password
environment variable in the shell used to run discovery.

```yaml
source:
  dsn: host:1521/service
  user: ACPGEN_READ
  password_env: ACPGEN_SRC_PWD
  active_tables:
    CUSTOMER_V: CDC_SOURCE.CUSTOMER
```

The optional `source.active_tables` mapping uses exact dictionary identifiers. For a
view with multiple base tables, the mapping identifies the active table as
`OWNER.TABLE` or `[owner, table]`. When the active table cannot be determined,
discovery keeps the lineage and source metadata in the snapshot and emits a warning.

```powershell
.\.venv\Scripts\acpgen.exe discover --conn conn.yaml --schema CDC_VIEW
.\.venv\Scripts\acpgen.exe select --interactive
.\.venv\Scripts\acpgen.exe select --file selection.yaml
.\.venv\Scripts\acpgen.exe select --file selection.yaml --interactive
```

`discover` writes `metadata/CDC_VIEW.json`. Add `--profile` to measure
candidate columns and key combinations. Profiling scans the full object by default.
To request Oracle sampling, set `profile.sample_percent` in `conn.yaml` to a
percentage from 0.000001 up to but excluding 100. Oracle can reject sampling for
some views, including CDC views that combine active and history tables. In that
case, remove the sampling setting to run full profiling. Pass
`--verbose` before the command for console diagnostics. The application also logs
to `acpgen.log`.

`select` reads the snapshot offline and saves selections to `acp_model.yaml`. It
uses the current model's source schema or the only available snapshot: the
snapshot is the one named by `source.schema` in `acp_model.yaml`, or the only
file in `metadata/`. When `metadata/` holds several snapshots and the model
names none, `select` refuses with
`Error: 2 snapshots in metadata/; name one in acp_model.yaml`, exit 1.
In `selection.yaml`, an omitted `include` matches everything. An empty
`include` list matches nothing. `exclude` takes precedence, and the console can
adjust the file's preselection. Without a terminal, `--interactive` refuses with
one `Error: ` line before reading any input.

```yaml
include:
  - CUSTOMER_V
  - "ORDER_*"
exclude:
  - "*_TMP_V"
```

## Team workflow

Start a new session from the repository root with the project trusted. Ask the
assistant to follow `AGENTS.md` and describe the change or give the specification
path. Each role has one shared profile in `agents/` at the repository root.

| Client | Project entry point |
| --- | --- |
| Codex | `.codex/config.toml` instructs Codex to follow `AGENTS.md`. |
| Claude Code | `CLAUDE.md` imports `AGENTS.md`. |
| Mistral Vibe | `AGENTS.md` |
| Google Antigravity (`agy`) | `AGENTS.md` |

Give a generic subagent the role ID and the exact profile path, such as
`agents/tester.md`, from its assigned worktree. It reads the profile and
`AGENTS.md` before starting. Use separate specialist sessions for independent
reviews if generic delegation is unavailable. To change a role, edit its Markdown
file in `agents/`. [Shared roles and workflow](AGENTS.md#team-workflow)

See [Team workflow per client](docs/team-workflow.md) for per-client entry
points, trust steps, and delegation details.

Planning starts with focused, read-only input from every available specialist.
The Project Lead prefers successive waves and can run independent reviews in
parallel within a wave. The plan records each role's contribution, reason for no
impact, or availability gap. Plan review reuses those contributions and follows
up on material gaps before the primary thread presents the plan for your explicit
approval. Material changes to the plan require another review and approval.

The Project Lead consults the UX Analyst, then the UI Designer, for user-facing
interaction, terminal presentation, or visual deliverables. The UX Analyst sets the
flow contract (tasks, flows, states and wording, counted from the application as it
is); the UI Designer sets the visual and interaction criteria (measured specimens,
tokens, states and accessibility) from that contract.
[UX Analyst profile](agents/ux_analyst.md) and [UI Designer profile](agents/ui_designer.md)

The analyst plans early testable increments. The Project Lead shares each usable
preview and its test steps. You can try the preview while the team continues
approved work. Preview links identify a fixed commit or local artifact. For a
console run, the operator can open the preview separately while implementation
runs. Local preview artifacts go under `build/previews/`.

Each task contributes a Markdown note in `docs/tasks/` with the changes, how to
try them, and what was verified. The Documentalist reviews these notes and curates
the useful material into `docs/releases/vX.Y.Z.md`. Version documentation can
include Mermaid diagrams and is integrated before the version branch is created.
[Documentation workflow](AGENTS.md#documentation)

After implementation, the primary thread reviews the diff against the approved
scope. The Project Lead coordinates independent verification and reports outcomes,
durations, calls, retries, errors, and usage when observable. Token-based cost
estimates require recorded usage and supplied rates. The final report links each
criterion to evidence or explains the gap. [Shared workflow](AGENTS.md#team-workflow)

Each implementation task starts on a branch from the repository's default
branch (`main` here). The tester and ITSO approve the same commit after it
incorporates the latest state of that branch. Corrections stay on the task
branch. After integration and global verification, the Project Lead creates the
local `vX.Y.Z` branch at the verified commit on the default branch. The default
branch is resolved, never assumed: an explicit branch argument, then
`git ls-remote --symref origin HEAD`, then
`symbolic-ref refs/remotes/origin/HEAD`, then a coded `DeliveryError`. The
console operator handles Git operations for console runs.
[Task branches and releases](AGENTS.md#task-branches-and-releases)

## Workflow console

Run the console from the repository root with Python 3.11 or later. On Windows, use `.\.venv\Scripts\python.exe` in place of `python` if the virtual environment is inactive. Vibe runs (the default) require `vibe-acp` on `PATH`; Codex runs require an authenticated Codex CLI on `PATH`, a trusted project, and `.codex/config.toml` at the repository root. ACP runs require only `AGENTS.md` at the repository root and `acpgen` on `PATH` (`acpgen.exe` on Windows).

ACP manifest steps may only invoke the `acpgen` commands defined in
[spec/acpgen_and_monitor.spec (Part B)](old_spec/acpgen_and_monitor.spec) section 5
and allowlisted by the console: `discover`, `select`, `suggest`, `validate`,
`generate`, `deploy`, `diff`. The eighth command of that section, `gui`, is not
a console step: it serves a loopback-only web front end and the operator
launches it (see [command-line monitoring](docs/monitoring.md)).

All eight commands are registered in the CLI, and all eight resolve to a real
handler in this release, so none answers with the CLI's fallback line
`Error: <cmd> is not implemented in this build`; the fallback remains for a
handler module that is absent, and a manifest step that named one would fail
cleanly instead of producing partial output.

```text
python -m orchestration create vibe "Describe the requested change"
python -m orchestration start RUN_ID
python -m orchestration show RUN_ID plan-review
python -m orchestration approve RUN_ID
python -m orchestration start RUN_ID
```

Replace `RUN_ID` with the ID printed by `create`. The Codex sequence is `plan`, `plan-review`, `approval`, `implement`, `review`, and `validate`. The console pauses at approval. Only the implementation step has workspace write access.

In a second terminal, use `status RUN_ID --watch` to monitor the active step and `stop RUN_ID` to request a stop. Codex is interrupted through its App Server. Ctrl+C (or Ctrl+Break) in the console's own terminal stops the run at the current step, is never retried and prints the command that continues it. `resume RUN_ID` continues a stopped Codex step in its existing thread. `retry RUN_ID STEP` runs only the named step in a fresh attempt and invalidates downstream results. Retrying either planning step requires a new plan approval. Use `start RUN_ID` to continue after a retry. These controls preserve any filesystem changes already made.

For ACP, save an ordered manifest and use `create acp path/to/manifest.json`, then
`start RUN_ID`. A manifest contains named `acpgen` invocations with each argument
in a separate string. For example, with a local snapshot and a selection file:

```json
{
  "steps": [
    {"name": "select-source-objects", "args": ["select", "--file", "selection.yaml"]}
  ]
}
```

An ACP stop takes effect at the next step boundary. The application finishes the active command and records its result. `resume` starts from the first unfinished step after a clean stop. Before retrying an unsuccessful ACP command or any uncertain attempt, inspect possible partial effects and use `retry RUN_ID STEP --acknowledge-uncertain`. The console does not roll back changes. ACP commands receive their connection settings through the application. Keep credentials out of manifests and requests.

Use `list` to find run IDs and `show RUN_ID STEP` to inspect the attempt history. Every ACP message exchanged with the Codex App Server is captured as a redacted JSONL transcript per attempt under `.acp-orchestrator/transcripts/`; inspect it with `transcript RUN_ID STEP [--attempt N] [--raw] [--last N]`. The `agents detect [--json]` and `agents list` commands read-only list the agent processes running on the machine (Codex App Server, `codex-acp`, `vibe-acp`, ACP runtimes) in a per-workspace registry; detected agents are never signaled, and control stays limited to runs the console started. `transcript --external {codex,vibe} [--thread ID]` reads the on-disk transcripts of agents the console does not drive, and `python -m orchestration mcp` exposes read-only tools over MCP (mutating tools need a one-time token from `issue-token RUN_ID {stop,resume,retry}`; without it they are refused — use the CLI). `agents discover [--command NAME=ARGV]` lists the threads of the configured ACP servers (`initialize` + `thread/list` only), `agents interrupt AGENT_ID` interrupts a managed console-run agent through ACP (never a signal), and `rotate-transcripts [--max-bytes N] [--dry-run]` gzips large transcripts while skipping running attempts. See [spec/acpgen_and_monitor.spec (Part A)](old_spec/acpgen_and_monitor.spec).
The console stores state under the ignored `.acp-orchestrator/` directory. The
console contract can be tested locally with synthetic commands using
`python -m unittest discover -s tests`.

See [Orchestration console](docs/orchestration.md) for the complete guide and
[command-line monitoring](docs/monitoring.md) for the full list of monitoring
commands (`list`, `status --watch`, `show`, `stop`, `resume`, `retry`, `agents …`,
`transcript …`, `agent-monitoring`). `python -m orchestration agent-monitoring` opens the local desktop
monitoring window (tkinter) over the same control plane, including the
managed-agent interrupt behind a confirmation dialog and a live tail
(`tail -f` equivalent) of the selected transcript.
