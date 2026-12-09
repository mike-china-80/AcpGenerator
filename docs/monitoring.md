# Command-line monitoring reference

Every command available to watch, inspect, and control runs, agents, and
transcripts. Run everything from the repository root. On Windows, use
`.\.venv\Scripts\python.exe` when the virtual environment is inactive.

All console state lives in the git-ignored `.acp-orchestrator/` directory
(SQLite state, per-run lock files, JSONL transcripts, ACP server configs).

## Orchestration runs

| Command | What it shows / does |
| --- | --- |
| `python -m orchestration list` | All run IDs with kind (`vibe` / `codex` / `acp`), creation time and the run entry phase (`  phase dev` / `  phase prod`) as the last field of every row. |
| `python -m orchestration create vibe "REQUEST" [--phase {dev,prod}]` | Creates a vibe-acp run, prints its `RUN_ID` (steps: `plan`, `plan-review`, `approval`, `implement`, `review`, `validate`). `create codex` and `create acp MANIFEST` remain available, each with the same `--phase`. With no `--phase` the run records `phase dev` **and** `phase_source default`; with `--phase` it records `explicit` (section "The run entry phase"). |
| `python -m orchestration drop RUN_ID [--transcripts]` | Deletes a run with its steps, attempts and tokens; refused while an attempt is running. `--transcripts` also deletes the captured transcript directory. |
| `python -m orchestration create acp manifest.json` | Creates an ACP run from a manifest, prints its `RUN_ID`. |
| `python -m orchestration start RUN_ID [--max-retries N] [--acknowledge-uncertain] [--phase {dev,prod}]` | Runs pending steps up to the next stop, failure, or approval; prints each step status live. `--phase` is **refused** here: the phase is fixed when the run is created, so the flag exists only to say so (`Error: --phase is set when the run is created; create a new run to change it.`, exit 1, triggered by the flag's presence). With `--max-retries N`, a failed step is retried in-process up to N times (the previous failure is fed back to the agent each attempt; an `uncertain` step additionally needs `--acknowledge-uncertain`). If the failed attempt's `OUTCOME` has a `questions` list, the console prompts the operator in the terminal (numbered choices / free text, Enter to skip) and feeds the answers into the next attempt; without a TTY the questions are printed and the run stops. In `--max-retries` mode a passed `plan-review` is auto-approved and the run continues into `implement`. When all N retries of a step are exhausted, the console escalates once per step to the operator (the attempt's `questions`, or a synthesized guidance question) and runs one final operator-guided attempt; skipping every question aborts, and without a TTY the run stops with the questions printed. |
| `python -m orchestration status RUN_ID` | One-shot state: line 1 carries the run's state **and** the phase token with its provenance where the phase was not chosen (`phase dev (default)`, `phase dev (unrecorded)`, `phase prod`), then every step with status, attempt, start time, ACP session/turn ID (`awaiting approval`, `stopped`, `needs inspection`, …). The provenance marker prints on line 1 only; `list` prints the bare value. |
| `python -m orchestration status RUN_ID --watch` | Same output refreshed every second; use in a second terminal during a run. |
| `python -m orchestration show RUN_ID STEP` | Attempt history of one step: status, timestamps, thread ID, full result text. |
| `python -m orchestration stop RUN_ID` | Requests a stop at the next step boundary (active turn interrupted via ACP: `session/cancel` for vibe-acp, `turn/interrupt` for the Codex App Server; an ACP step finishes first). If no active worker holds the run's lock (orphaned run), the currently running attempt is finished as `stopped` immediately, so a subsequent `drop RUN_ID` is not blocked. |
| `python -m orchestration resume RUN_ID` | Continues a stopped run from the first unfinished step, same thread. |
| `python -m orchestration retry RUN_ID STEP [--acknowledge-uncertain]` | Reruns one step in a fresh attempt, invalidates downstream results; the STEP name is required. `start RUN_ID` refuses to run while a step is `failed`/`uncertain` — recover with `show RUN_ID STEP` → `retry RUN_ID STEP` → `start RUN_ID`. `--acknowledge-uncertain` is only for `uncertain` steps. |
| `python -m orchestration approve RUN_ID` | Approves the reviewed plan at the `approval` step. |
| `python -m orchestration deliver [--release] [--no-push]` | Merges the current `task/*` branch into the repository's default branch (`--no-ff`, temp worktree), pushes and verifies it via `ls-remote`; `--release` takes **no argument**: the version is read from the `Version` row of the release authority, `spec/acpgen_and_monitor.spec`, resolved through the single module constant `delivery.AUTHORITY_SPEC_PATH` (`delivery.spec_release`), and the `vX.Y.Z` branch + annotated tag are created and pushed at the published commit. Runs automatically when a `start` completes on a task branch (release detected from a `release vX.Y.Z` marker in the request, falling back to the spec header); `start --no-deliver` opts out. |
| `python -m orchestration --version` | Prints the program name and `__version__` (currently `1.17.0`) and exits 0 without running a command. |

Typical monitoring loop while a run is active:

```text
python -m orchestration status RUN_ID --watch      # terminal 2
python -m orchestration show RUN_ID plan-review    # inspect the reviewed plan
python -m orchestration approve RUN_ID             # release implementation
```

## The run entry phase (v1.17)

Every run records the phase it was created under, and that phase is fixed for the
life of the run. `dev` records that the Project Lead may bypass a non-critical
issue to prove the concept (rule 8 of [agents/team_lead.md](../agents/team_lead.md));
`prod` records that no bypass is taken. **The phase gates no step**: the steps and
their order are the same in both phases. Spec:
[spec/acpgen_and_monitor.spec (Part A)](../old_spec/acpgen_and_monitor.spec) §11.2,
`R-A-12` to `R-A-14`.

| Where | What it prints |
| --- | --- |
| `orchestration list`, every row | `  phase dev` / `  phase prod` as the last field, two spaces before the word; a value outside the set prints `  phase unknown`, an absent (empty) value `  phase -` |
| `orchestration status RUN_ID`, line 1 | the same token, **plus** ` (<source>)` when the run did not choose its phase: `phase dev (default)` for a run created with no `--phase`, `phase dev (unrecorded)` for a row that predates the column |
| the MCP tools `orchestration_list_runs` / `orchestration_status` | the same text, byte-identical to the CLI |
| the monitoring GUI's status pane | the same logical text, through the same renderer; the Runs tab gains **no** phase column |
| `orchestration show` | nothing: the phase is not on a step line |

The widest phase-bearing line is **62** columns (status line 1 of a legacy row),
18 columns inside the 80-column budget. A stored value is never echoed: a forged,
newline-bearing or 200-byte value renders `unknown` and changes no line and no
line count.

| Refusal | Literal | Channel |
| --- | --- | --- |
| the operand is out of the set | `Error: --phase must be dev or prod.` | exit 2, before any store is opened |
| the flag is used on an existing run | `Error: --phase is set when the run is created; create a new run to change it.` | exit 1, triggered by the flag's presence |
| a sandbox token is presented with another phase | `Error: --phase does not match the token issued for this sandbox run.` | MCP `isError: true`; the token is spent |
| the operand is missing or surplus for `issue-token` | `Error: --phase is required for sandbox_run and forbidden otherwise.` | exit 2 |
| the store seam rejects the value | `Error: phase must be dev or prod.` | one line, no traceback |

**The store migrates itself, once.** `runs` gains `phase` and `phase_source` in one
`BEGIN IMMEDIATE` entered only when a column is missing, so an existing
`.acp-orchestrator/state.sqlite3` is migrated the first time this build opens it
and a later open executes no `ALTER` and takes no write lock. A file carrying
`phase_source` without `phase` is refused with one line naming the database and
the missing column; the repair path is to restore from a backup, re-create the
file, or drop the orphan column with
`ALTER TABLE runs DROP COLUMN phase_source` and reopen (measured on sqlite 3.50.4;
the two columns are re-added and the row reads `phase dev`, `phase_source
unrecorded`). There is no schema-version marker: every open of a `v2.3.0` database
is a presence-inferred migration.

**What the column cannot do.** A stored `explicit` proves no act and
`tokens.used = 1` cannot prove what ran: a direct `UPDATE` can forge the
provenance, and a token spent by a refused phase mismatch is indistinguishable
from one consumed by a successful call, so neither column may be cited as evidence
of an operator's choice or of an action's execution. The domain is also not
enforced at rest (`UPDATE runs SET phase = 'staging'` is accepted), and rule 8's
reservation record has no machine-readable mechanism in this release: it stays a
record an operator writes, not a control the console enforces.

## Agent control plane (processes and ACP servers)## Open operator questions (v2.3.0)

A step that ends with open operator decisions or clarification questions has them
**persisted**, not merely printed: the run's `questions` verb reads them back, and
the console writes them before it prints them. Spec:
[spec/acpgen_and_monitor.spec (Part A)](../old_spec/acpgen_and_monitor.spec) §11.5,
`R-A-21` and `R-A-23` to `R-A-27`.

```text
python -m orchestration questions RUN_ID
```

The block is a constant header filling exactly 80 columns, one `Q{j}/{n} ` line
per question, one `  {j}) {label}` row per option, the endorsed option - and only
it - carrying the literal ASCII ` (recommended)`, and one closing line naming the
`operator_delegate`, because **nothing is answered from this command**: the answer
is given in the primary thread. An empty register prints
`No open questions for RUN.` and exits `0`.

- **Masked at write.** A question's text and each option's label are stored already
  masked through the one mask of the tree (§16.8, `R-A-03`), so a shaped secret in
  a question never reaches the stored row in the clear, and every printed line
  passes the same form again.
- **Printable UTF-8.** A printable character prints as itself, so a French question
  keeps its accents (`S1-54`, the operator's decision of 2026-12-09); a control,
  format or bidi character still renders `?`, because a question may not be able
  to reorder the row it is printed in. The width is measured in display columns,
  one per code point with a combining mark counting none, and the block fills the
  same 80 columns as before.
- **Deleted with the run.** `orchestration drop RUN_ID` empties the register in the
  same transaction, before the run row. The `audit` table is the one exception:
  it carries no foreign key and outlives the run, because the record that a
  question was asked and answered is evidence about a run that no longer exists.

## Agent control plane (processes and ACP servers)

Detection is read-only with respect to detected processes: it never signals or
kills them. Termination exists only as the explicit `agents kill` command
below, applied to a registered pid; control over a running turn applies only to
agents the console itself started (`managed` rows), always after explicit
operator confirmation.

| Command | What it shows / does |
| --- | --- |
| `python -m orchestration agents list` | Registered agents merged with a live process scan, in memory only (no writes). Managed agents first. |
| `python -m orchestration agents detect [--json]` | Scans local processes (POSIX `/proc`, Windows CIM/`ps -W`), upserts the registry, prints `detected N, new N, gone N`; `--json` prints the full report envelope. |
| `python -m orchestration agents prune [--json]` | Refreshes the registry against a live scan, then deletes rows whose pid is gone; prints `gone N, pruned M`. Detected processes are never touched. |
| `python -m orchestration agent-monitoring [--interval SECONDS]` | Opens the local desktop monitoring GUI (tkinter, stdlib only): live agent list, on-demand Threads tab, Runs tab, Transcript viewer with a live tail of the selected transcript (v1.5, `tail -f` equivalent), and the managed-agent interrupt behind a confirmation dialog. Read-only polling; no network listener; exits 1 with `Error: …` when tkinter or a display is missing. |
| `python -m orchestration agents discover [--json] [--command NAME=ARGV]` | Spawns each configured ACP server (`acp-servers.json`) and queries read-only: `thread/list` (Codex dialect) or `session/list` fallback (vibe-acp). |
| `python -m orchestration agents interrupt AGENT_ID` | Sends the agent's dialect cancel (`session/cancel` for vibe-acp, `turn/interrupt` for Codex) to a **managed** agent only; refuses unmanaged/unknown agents, dead or reused pids, masked commands. |
| `python -m orchestration agents kill AGENT_ID` | Terminates the process tree of a **registered** agent, managed or external (`taskkill /F /T /PID` on Windows, `SIGTERM` on POSIX), after the same pid-reuse checks. Refuses unknown agents, rows with no live pid and masked commands; prints the `Killed agent` report line. Being a separate invocation, it is the operator confirmation; the registry row is left for `agents prune`. |

## Dev sandboxes over ACP (v1.7)

| Command | What it shows / does |
| --- | --- |
| `python -m orchestration sandbox create NAME [--base REF]` | Creates the git worktree `build/worktrees/NAME` (default base: current `HEAD`) after validating `NAME`, refusing an existing path and checking containment; records the sandbox in the console workspace registry. |
| `python -m orchestration sandbox list [--json]` | Lists sandboxes with their managed agent row and linked run; read-only, newest first. |
| `python -m orchestration sandbox run NAME "REQUEST" [--phase {dev,prod}] [--display]` | Spawns the configured ACP server in the sandbox with a **default-deny** environment: the eleven-name allowlist (`sandbox.ENV_ALLOWLIST`) plus the run-scoped display grant, never the console environment. The child's working directory (`cwd`) is the sandbox worktree `build/worktrees/NAME`, so a relative path an agent writes lands inside the worktree; an ordinary console run keeps the console workspace as its `cwd`. Registers a `managed` `console-run` agent row and starts a run, recording the phase it was created under (`--phase`, or `default` when omitted). The grant is deleted when the run ends and is never a static allowlist entry; a display that names a non-local host is refused with one `Error: ` line, exit 1, and the value is not echoed. |
| `python -m orchestration sandbox stop NAME` | Interrupts the sandbox's managed agent through the same ACP path as `agents interrupt`, as a separate invocation that is the operator confirmation. |
| `python -m orchestration sandbox remove NAME [--force]` | Removes the sandbox worktree after re-resolving the path and rejecting symlinks; `--force` skips only the dirty-worktree check, never the running-turn check. Removal is destructive and explicit. |

Sandbox agents are managed rows, so control stays in ACP: never a signal. The
worktree is code-tree isolation, not credential isolation: a sandbox agent
runs as the same OS user as the operator. Spec:
[spec/acpgen_and_monitor.spec (Part A)](../old_spec/acpgen_and_monitor.spec) §19.

## Transcripts

| Command | What it shows / does |
| --- | --- |
| `python -m orchestration transcript RUN_ID STEP [--attempt N] [--raw] [--last N]` | Pretty timeline of one attempt's ACP capture (run mode); `--raw` prints the stored redacted JSONL, and passes every record through `redact()` first, so a file written before a rule landed prints masked too (a fresh artifact is byte-identical to the stored JSONL); `--last N` limits pretty output. |
| `python -m orchestration transcript --external {codex,vibe} [--thread ID] [--raw] [--last N]` | Reads on-disk sessions of agents the console does not drive (Codex rollouts, Vibe journals); without `--thread`, lists sessions. |
| `python -m orchestration rotate-transcripts [--max-bytes N] [--dry-run]` | Gzips transcripts over the size limit (default 10 MiB) to `.jsonl.N.gz` and truncates the live file; `--dry-run` only reports. |

Transcripts are stored under `.acp-orchestrator/transcripts/<run>/<step>/<attempt>.jsonl`,
written best-effort (a capture failure never fails the turn), redacted at capture
**and** at read time, with `0600` permissions. Redaction is one invariant
(Part A §16.8 `R-A-03`): a closed key set read from the authority plus a shape
pass on every string leaf, masked as `key: ***REDACTED***`; a stored `command`
value keeps the argv form `***`. External transcripts are redacted at read time,
including `--raw`. The two residues this page used to register are **closed by
code**: a **dict key** that is a closed key name, in any hyphenated or prefixed
spelling, masks its value (`BLK-REDACT-OPEN-KEYS`), and a letters-only value after
a bare scheme word masks when its structure is a base64 read — eight characters or
more with a case change after position 0 or a run of four consonants — while
English prose stays readable (`BLK-REDACT-PROSE-VALUE`). What remains is the
closed set's own scope, stated rather than left to be discovered: the norm closes
nine **key** names and sanctions the `--`/`-` flag form, so a spelling outside
that set (`--pwd`, `-P`, `/password`) stays readable, and `--raw` now prints
through `redact()` as well, so a transcript written before a rule landed is
masked too while a fresh artifact stays byte-identical to the stored JSONL.

## MCP server and two-phase control tokens

| Command | What it shows / does |
| --- | --- |
| `python -m orchestration mcp` | Runs the stdio MCP server (newline-delimited JSON-RPC 2.0, stdlib only) exposing read-only tools: `orchestration_list_runs`, `orchestration_status`, `orchestration_show`, `orchestration_transcript`, `orchestration_agents_detect`, `orchestration_agents_list`. |
| `python -m orchestration issue-token RUN_ID {stop,resume,retry} [--step STEP] [--ttl 300] [--acknowledge-uncertain] [--phase {dev,prod}]` | Phase 1 of 2: prints a one-time token whose sha256 is stored; the mutating MCP tools (`orchestration_stop`/`_resume`/`_retry`) accept it as an optional `token` argument and apply the action atomically only with a valid, unused, unexpired token. `--phase` is **required** for a `sandbox_run` token and **forbidden** for the other three operations (`Error: --phase is required for sandbox_run and forbidden otherwise.`, exit 2); it binds the phase into the token, and a call presenting another phase is refused and **spends** the token. |

Without a token, mutating MCP tools are refused with `isError: true` and a
pointer to the CLI — a single `tools/call` cannot carry the separate operator
confirmation.

## acpgen application

| Command | What it shows / does |
| --- | --- |
| `acpgen --help` / `acpgen <command> --help` | Command surface and options of all eight commands: `discover`, `select`, `suggest`, `validate`, `generate`, `deploy`, `diff`, `gui`. All eight resolve to a real handler in this build, so none answers with the CLI's fallback line `Error: <cmd> is not implemented in this build` (the fallback stays for a handler module that is absent). |
| `acpgen --version` / `python -m acpgen --version` | Prints `acpgen <__version__>`, the version of the `Component version` row of Part B in `spec/acpgen_and_monitor.spec`, and exits 0 without running a command. |
| `acpgen gui [--port 8734]` | Loopback-only web front end (binds `127.0.0.1`, serves `/` and `/about`), launched by the operator. Prints `Serving http://127.0.0.1:8734/?token=<32 hex characters>` and `Stop it with the interrupt key (Ctrl+C) in this terminal.`; the request gate is Host, then method, then token, then path, and a port outside 1-65535 is misuse (exit 2, one `Error: ` line). **Not a console step**: the ACP command allowlist excludes `gui`, so start it in its own terminal and stop it with Ctrl+C. Opening it needs no database connection. |
| `acpgen --verbose discover --conn conn.yaml --schema CDC_VIEW [--profile]` | `discover` with DEBUG console diagnostics; writes `metadata/CDC_VIEW.json`. |
| `acpgen --verbose select [--file selection.yaml] [--interactive] [--kind {view,table,all}]` | `select` with console diagnostics; writes `acp_model.yaml`. The snapshot is named by `source.schema` in `acp_model.yaml` or is the only file in `metadata/`; there is **no** `--schema` option on `select`, and an ambiguous workspace refuses with `Error: 2 snapshots in metadata/; name one in acp_model.yaml`, exit 1. |
| `acpgen.log` | File log in the working directory (INFO, DEBUG with `--verbose`); console shows WARNING+ unless `--verbose`. Git-ignored. |

Exit codes: `0` on success (effects durable), `1` with a sanitized `Error: …`
line on stderr for a reported failure, `2` for command-line misuse
(`argparse` keeps its own `usage:`/`acpgen: error:` pair) and `130` when
interrupted — the console uses these codes as step status. Error messages never
contain local paths or credentials.

## Local desktop GUI (L5)

`python -m orchestration agent-monitoring [--interval SECONDS]` — a local tkinter monitoring
window over the same control plane: agent list (live scan merged with the
registry, managed first, masked commands), Threads tab refreshed on demand
(`agents discover`, never on the poll), Runs tab with per-run status, and a
Transcript viewer reusing the CLI renderers. The poll is read-only (no registry
writes). The only state-changing action is the Interrupt button on managed
console-run rows, behind a modal `default="no"` confirmation dialog. No network
listener, no credentials, no signaling of foreign processes; WCAG 2.2 AA target
with keyboard operability (F5 refresh, Ctrl+I interrupt). v1.5 adds a **live
tail** of the selected transcript in the left pane (append-only, 1000-line cap,
rotation reset, redaction at read time). Spec:
[spec/acpgen_and_monitor.spec (Part A)](../old_spec/acpgen_and_monitor.spec) §16
incl. §16.8 (v1.5). The console keeps no web interface of its own: the loopback
front end belongs to the application, as `acpgen gui` (Part B §20.2).

## Tests

| Command | What it checks |
| --- | --- |
| `python -m pytest tests` | Full suite (acceptance + orchestration/control-plane tests, synthetic fixtures only; no database). |
| `python -m unittest discover -s tests` | Same suite via unittest, standard library only. |

The acceptance command of this release is run from `tests/`:
`../.venv/Scripts/python.exe -B -m unittest discover -s . -p "test_*.py" -t .`.
Its result is valid on the acceptance host only (win64 CPython 3.14.7); the
figures and the skip set are in
[docs/tasks/acpgen-v2.3.0.md](tasks/acpgen-v2.3.0.md).

## Related

- [Orchestration console](orchestration.md) — full guide with examples and manifests.
- [Documentation index](README.md) — all project documentation.
- [spec/acpgen_and_monitor.spec](../old_spec/acpgen_and_monitor.spec) — the release
  authority: Part A is the control plane and the L5 GUI, Part B is `acpgen`.
- [README.md](../README.md#workflow-console) — console quick reference.
- [Team workflow per client](team-workflow.md) — roles and delegation per AI client.
