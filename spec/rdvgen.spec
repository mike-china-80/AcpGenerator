# Spec rdvgen — RdvGenerator

| Key         | Value                                              |
|-------------|----------------------------------------------------|
| Version     | v2.2.1            |
| Date        | 2026-12-04                                         |
| Deliverable | Extensions to the `orchestration` console package (Part A) and the `rdvgen` mapping generator (Part B) |

This single spec merges the former `spec/agent-control-plane.spec` (**Part A**)
and `spec/rdv1.spec` (**Part B**). The two functionalities stay separated: each
part keeps its own section numbering (§1–§19), so a bare "§N" reference is
relative to the part it appears in; from outside, qualify as "Part A §6.6" or
"Part B §5".

---

## Part A — Local agent control plane over ACP/MCP (former spec/agent-control-plane.spec, v1.8)


| Key         | Value                                              |
|-------------|----------------------------------------------------|
| Version     | 1.11 (v1.11 amendment: Runs/Threads tab column reordering + vibe-only backend, §16.11; v1.10: backend stderr capture/classification/surfacing, §16.10; v1.9 GUI live-tail amendments: no horizontal overflow, try json json.dumps(json_object, indent=2) to set it more readable, transcript pane auto-scroll, Kill button required) |
| Date        | 2026-12-04                                         |
| Status      | L1-L5 implemented; v1.5/v1.6/v1.7 amendments implemented (released in v1.7.0); v1.8 amendment implemented; v1.9 amendment normative |
| Deliverable | Extensions to the `orchestration` console package  |

v1.1–v1.4 were reviewed read-only by the analyst, architect, dba_dwh_specialist,
itso, developer, tester, documentalist, and designer roles (branch
`task/agent-control-plane`); all verdicts were approve-with-changes and the
required changes are incorporated in those versions. (Renumbering note: the
former §16 "Open questions" is now §17.)

v1.2 amendment (L2/L3 plan, re-reviewed by the same 8 roles): the L3 CLI uses a
flag form (`transcript --external {codex,vibe} --thread ID`) instead of the
v1.1 subcommand form. Rationale: L3 was never released, so there is no
compatibility surface, and the flag form avoids the positional/subparser
collision (`transcript external codex` would otherwise parse as run/step).
Mode misuse exits 2 (argparse), unknown thread/missing files exit 1.

v1.3 amendment (L4, re-reviewed by the same 8 roles): the generic
`AcpTransport`/`AcpClient` split landed in `orchestration/acp.py` (the session
layer keeps the name `Codex` in `backends.py` — no public API change); new
normative section §9 pins the discovery report contract, the managed-agent
interrupt handshake, the two-phase MCP token schema, and transcript rotation.

v1.4 amendment (L5, re-reviewed by the same 8 roles): carve-out of §2 — a **local desktop monitoring
GUI** (`python -m orchestration agent-monitoring`, tkinter, stdlib only) is now in scope as
§16. Web interfaces stay out of scope. The GUI is a read-only view over the
same control plane (scan + registry + runs + transcripts), with on-demand ACP
discovery limited to the §9.2 configured servers, plus the managed-agent
interrupt with an explicit confirmation dialog; no new network listener or
outbound connection beyond the local display transport, no signaling of
processes the console did not start, no credentials.

v1.5 (L5 amendment, re-reviewed by the same 8 roles; all approve-with-changes,
required changes incorporated): the GUI gains a **live tail** of the selected
transcript — selecting a transcript (run/step/attempt or external
source/thread) in the Transcript tab streams its new lines into the **left
pane**, the `tail -f` equivalent (§16.8). Read-only, redacted, poll-driven;
no new surface. Implemented on `task/live-tail`.

v1.6 (UX amendment, implemented): the operator-facing UX is pinned as
functional and simple — selecting an ACP agent shows what runs underneath
(process subtree, §16.9.1); transcripts are readable `tail -f`-style both in
the GUI (§16.8) and on the CLI with `transcript --follow` (§5.2, §8); kill and
prune are explicit actions (Interrupt for managed agents, on-demand Prune
registry button, §16.9.3); and generation launched from a spec file is
incremental and resumes from existing local state (§18).

v1.7 (implemented): **dev sandboxes over ACP** (§19) — the console creates
isolated git worktrees under `build/worktrees/<name>/` and runs one managed
ACP agent in each, registered as a `console-run` row in the console's own
registry, with the full §10 guardrail chain (interrupt yes, signal never),
§5.1 transcript capture, and the §16.9 UX (subtree on selection, tail-able
transcripts). Reviewed read-only by the ITSO role: approve-with-changes; the
four observations (minimal spawn env OBS-1, removal-time containment re-check
OBS-2, Windows permission caveat OBS-3, shared OS identity / `sandboxes`
table location OBS-4) are incorporated in §19.

v1.8 amendment (operator decision): **`agents kill`** — process termination is
now in scope as an explicit operator action (§6.6, §9.3a), for managed *and*
external registered agents, guarded by the same pid-reuse defense as
`interrupt`. The read-only guarantee of `agents.py` is unchanged; the kill
lives in `control.py`. The GUI action strip gains a Kill button next to
Interrupt and Prune (§16.9.3).

v1.9 amendment (operator request): three GUI live-tail/transcript amendments
are normative — (1) the live-tail and transcript text panes must **never
overflow horizontally**: no horizontal scrollbar, no `wrap="none"` +
`xscrollcommand`; long lines wrap (`wrap="word"`) and every line stays fully
visible without sideways scrolling (§16.8 widget rule amended below); (2) the
**Transcript tab pretty pane** must also advance its scrollbar with new
entries — same `following` semantics as the live tail: while the user is at
the bottom, new appended lines auto-scroll (`yview_moveto(1.0)`); if the user
has scrolled up, the view pauses and shows the same `paused — scrolled up`
indicator, resuming on scroll-to-bottom; (3) the **Kill button** of §16.9.3 is
a required element of the action strip (Interrupt, Kill, Prune), not optional.

---

## 1. Goal

Give the operator a single local control plane over the agent network on the
machine:

1. **See** every running agent process (Codex App Server, `codex-acp`,
   `vibe-acp`, ACP runtimes, other known agent CLIs) with pid, parent, command,
   start time and workspace when known;
2. **Explore transcripts** of agent sessions — both the turns driven by this
   console (full ACP message capture) and, later, the on-disk transcripts of
   agents the console does not drive (Codex rollouts, Vibe session logs),
   read-only;
3. **Control** the agent network through ACP (interrupt, resume, list threads)
   with guardrails: control actions apply only to agents the console itself
   started, never to processes detected externally, and never without explicit
   operator confirmation;
4. expose all of the above as **MCP tools** so any MCP host (Mistral Vibe,
   JetBrains Air, Claude Desktop, …) can drive the same control plane.

## 2. Scope

### In scope

- The existing `orchestration` package (Python standard library only — this
  constraint also covers the future L2 MCP server, which is hand-rolled
  newline-delimited JSON-RPC 2.0 over stdio, no `mcp` package), its sqlite
  state under `.rdv-orchestrator/`, and new console commands.
- ACP (Agent Client Protocol) over stdio JSON-RPC: the console is the client,
  agent runtimes (`codex app-server --stdio`, `codex-acp`, `vibe-acp`) are the
  servers.
- MCP over stdio: `python -m orchestration mcp` (L2), including the v1.7 dev
  sandbox tools — read-only `orchestration_sandboxes_list` plus the mutating
  `orchestration_sandbox_create`/`_run`/`_stop`/`_remove`, which follow the
  normative §9.4 one-time-token gate (refused without a token issued by a
  separate `issue-token --sandbox NAME` invocation).
- Read-only detection of running agent processes on the local machine
  (read-only **with respect to detected processes**; the only writes are to the
  local registry).
- Read-only reading of on-disk agent transcripts (L3).
- Dev sandboxes: console-created git worktrees under `build/worktrees/` running
  one managed ACP agent each (§19, v1.7).

### Out of scope

- Any direct Oracle access or credential handling (see `AGENTS.md`).
- Killing or signaling processes **outside the registry pid-reuse guard**.
  `agents.py` (detection/registry) and the L5 `monitor.py`/`gui.py` modules
  must never import `signal` or call `os.kill` (enforced by static tests);
  the only process-terminating path is `control.kill` (§6.6), reachable solely
  via the explicit `agents kill AGENT_ID` invocation / GUI Kill button after
  the live pid is verified against the registered kind and masked command.
- A web interface, and any interface other than the L5 local desktop
  monitoring GUI (§16): a tkinter (stdlib-only) view over the same control
  plane, local to the operator's machine, **no sockets, no network listener**.
- The CLI itself stays terminal-only: plain ASCII, no ANSI escapes.
- Remote machines; localhost only.
- Modifying the behavior of the existing `codex`/`rdv` run lifecycle beyond
  adding transcript capture and worker-agent registration.
- Changing the workspace guard: all commands, including `agents` and
  `transcript`, still require `AGENTS.md` at the current directory. The registry
  is therefore per-workspace (`.rdv-orchestrator/` under the repo root), not a
  machine-global store; machine-wide visibility comes from the live process
  scan, not from merging other repos' registries.

## 3. Glossary

| Term | Definition |
|------|------------|
| ACP | Agent Client Protocol: JSON-RPC 2.0 over stdio between a client (here, the console) and an agent runtime (server). |
| MCP | Model Context Protocol: JSON-RPC 2.0 over stdio between an MCP host and an MCP server exposing tools. |
| Console | The `orchestration` package (`python -m orchestration`). |
| Run | An existing orchestration run (`codex` or `rdv` kind) in `.rdv-orchestrator/state.sqlite3`. |
| Step | A named stage of a run (`plan`, `implement`, …, or an RDV manifest step). |
| Attempt | One execution of a step; rows in the `attempts` table, id is an autoincrement integer. |
| Thread / Turn | ACP server-side conversation and single exchange inside a thread. |
| Agent (process) | A running OS process identified as an agent runtime by its command line. |
| Managed agent | An agent process started and registered by this console (`managed = 1`, `source = 'console-run'`). |
| Unmanaged agent | An agent process detected on the machine but not started by this console. |
| Transcript | The ordered JSONL capture of every JSON-RPC message exchanged during an attempt. |
| Control plane | The `orchestration` package plus its registry, state, and transcripts. |
| Live tail | The append-only, poll-driven view of the newest lines of the selected transcript, shown in the GUI left pane (§16.8). |
| Follow (`--follow`) | The CLI `tail -f` equivalent: print the tail of a transcript, then stream new lines as they are appended (§5.2, §8). |
| Subtree | The descendant processes of an agent (children by ppid, depth-limited), shown when the agent is selected (§16.9.1). |
| Dev sandbox | An isolated git worktree under `build/worktrees/<name>/` in which the console runs one managed ACP agent (§19). |

## 4. Architecture and module layout

```
┌───────────────────────────────┐
│  MCP host (Vibe, Air, ...)    │  north: MCP tools (L2, read-only in L2)
│  python -m orchestration mcp  │
└──────────────┬────────────────┘
               │
┌──────────────▼────────────────┐
│  orchestration control plane  │  orchestration/
│  .rdv-orchestrator/           │  ├── __main__.py      CLI (thin dispatch)
│  (sqlite + JSONL transcripts) │  ├── state.py         runs/steps/attempts + agents registry + tokens
└──────────────┬────────────────┘  ├── acp.py           generic ACP transport/client (L4)
               │  ACP over stdio     ├── backends.py      Codex ACP session (delegates to acp.py) + rdvgen runner
               │  JSON-RPC           ├── control.py       managed-agent interrupt (L4c)
   ┌───────────┼────────────┬──────┴───┐  ├── transcripts.py   capture + explorer + rotation (L4e)
   ▼           ▼            ▼          ▼  ├── agents.py        signatures + detection + discovery (L4b)
 codex       codex-acp    vibe-acp   (other ACP servers)  ├── external.py    L3 readers (codex rollouts, vibe journals)
   ▼           ▼            ▼          ▼  ├── views.py         text renderers shared by CLI and MCP
 codex       codex-acp    vibe-acp   (other ACP servers)  └── mcp.py   L2 MCP server (stdio, L4d tokens)
   ▼           ▼            ▼          ▼
 codex       codex-acp    vibe-acp   (other ACP servers)
 app-server  (Air)        (Air)
```

- The console remains the **ACP client**. Since L4 the generic split lives in
  `acp.py` (`AcpTransport` raw-line tap before `json.loads`, configurable
  timeouts, pluggable server→client request handler; `AcpClient` with an
  `allowed_methods` allowlist); `backends.Codex` delegates to it and keeps its
  public API — the session layer keeps the name `Codex`.
- Process detection and the agent registry are **local and read-only** with
  respect to detected processes.
- Control actions (`stop`, `resume`, `retry`) stay scoped to console runs and
  pass through the guardrails of §10. `stop` already signals only the console's
  own `Popen` child via ACP `turn/interrupt`; process-level ACP control of
  managed agents is L4c (§9.3).

## 5. ACP transcript capture and explorer (L1a)

### 5.1 Capture format

Every JSON-RPC message exchanged with an ACP server is appended as one JSON
line to a per-attempt transcript file:

```
.rdv-orchestrator/transcripts/<run_id>/<step>/<attempt_id>.jsonl
```

The line is the raw message flattened with the envelope:

```json
{"ts": "2026-12-02T08:30:00.123456+00:00", "seq": 7, "dir": "out", "id": 1, "method": "turn/start", "params": {...}}
{"ts": "2026-12-02T08:30:00.123456+00:00", "seq": 8, "dir": "in", "id": 1, "result": {...}}
{"ts": "2026-12-02T08:30:00.123456+00:00", "seq": 9, "dir": "in", "method": "item/completed", "params": {...}}
```

- `dir` is `out` for client→server, `in` for server→client. Responses carry
  `id` + `result`/`error` (no `method`); requests and notifications carry
  `method` (+`id` for requests).
- `ts` is UTC with microsecond precision; `seq` is a per-writer monotonic
  counter (transport order).
- Capture points: in `Codex._read` on the **raw line before `json.loads`** (a
  malformed line is still recorded), and in `Codex._send` on the serialized
  payload. The writer is guarded by a `threading.Lock` (reader thread and main
  thread both append) and every write is wrapped in `try/except (OSError,
  ValueError)`: **a transcript failure never fails the turn** (best-effort;
  the `approval` gate stays on console state, never on transcripts).
- Redaction: before writing, values of keys matching
  `password|passwd|secret|token|api_key|apikey|authorization|auth` (case
  insensitive) are replaced with `***REDACTED***`, recursively. This is
  best-effort pattern redaction; raw fidelity of non-secret content is kept.
  Transcript files are created with `0600` permissions where the platform
  supports it.
- Path safety: `run_id`, `step`, and `attempt_id` must match
  `[A-Za-z0-9._-]+`; the resolved path is checked for containment under
  `.rdv-orchestrator/transcripts/`. A step name that fails validation (RDV
  manifests accept arbitrary names) gets **no transcript** — capture is
  skipped, the turn is unaffected.

### 5.2 Explorer command

```
python -m orchestration transcript RUN_ID STEP [--attempt N] [--raw] [--last N]
```

- Default attempt: the step's `current_attempt`. `--attempt N` selects another
  attempt from the step's history. A pending step (`current_attempt` NULL) and
  RDV-run steps (no ACP session) are the "no transcript" error path.
- Pretty mode prints a header line `RUN_ID  STEP  attempt N`, then a timeline:
  `HH:MM:SS -> method` / `<- result id=N` / `<- error {...}` with per-item
  labels (`PROMPT`, `AGENT`, `TOOL <name>`, `ERROR`, final `STATUS`), ASCII
  `->`/`<-` direction markers, truncation with ASCII `...` for long texts,
  tolerance for unknown item shapes. The final structured `{ok, summary}`
  agent message renders as `STATUS ok=true` plus the summary.
- `--raw` prints the stored JSONL lines unchanged (i.e. the redacted capture).
- `--last N` limits pretty output to the last N records.
- `--follow` (v1.6) is the terminal `tail -f` equivalent: after
  printing the last 10 lines (or `--last N`), poll the backing file every
  second and print each new complete line as it is appended, redacted at read
  time; a torn trailing line is held back until completed; truncation or
  rotation (file size < last offset, or §9.5 `.gz` rotation) triggers a full
  reload of the last 10 lines; `Ctrl+C` exits 130. `--follow` is incompatible
  with `--raw` (argparse misuse, exit 2) and prints pretty lines only.
- Exit codes follow the existing convention: `1` (`WorkflowError` → `Error: …`
  on stderr) for unknown run/step/attempt or missing transcript; `2` for
  argparse misuse; `130` for `KeyboardInterrupt`. Empty state:
  `No transcript for RUN_ID STEP attempt N.`
- L3 (v1.2) adds the flag form `transcript --external {codex,vibe} [--thread ID]
  [--raw] [--last N]` (see §8). `RUN_ID`/`STEP` become optional positionals;
  exactly one mode must be given — run mode requires both `RUN_ID` and `STEP`
  (and forbids `--external`/`--thread`/`--attempt`), external mode forbids
  `RUN_ID`/`STEP`/`--attempt`. Misuse is argparse-level: usage on stderr, exit
  2. Unknown thread / missing files: `Error: …` on stderr, exit 1. The L1
  invocation `transcript RUN_ID STEP [...]` is unchanged.

## 6. Agent registry and process detection (L1b)

### 6.1 Registry schema (added to `Store.__init__` `executescript`)

```sql
CREATE TABLE IF NOT EXISTS agents (
    id TEXT PRIMARY KEY,                 -- uuid hex, displayed as 12 chars
    kind TEXT NOT NULL,
    pid INTEGER UNIQUE,                  -- natural key; NULL for not-running rows
    ppid INTEGER,
    command TEXT NOT NULL DEFAULT '',
    workspace TEXT,
    endpoint TEXT,
    started TEXT,
    managed INTEGER NOT NULL DEFAULT 0,
    source TEXT NOT NULL,                -- process-scan | console-run
    run_id TEXT,                         -- set for console-run rows
    attempt_id INTEGER,                  -- set for console-run rows
    first_seen TEXT NOT NULL,
    last_seen TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS agents_kind ON agents(kind);
```

- Backward compatible with existing databases (`CREATE TABLE IF NOT EXISTS`).
- All writes go through `Store.write()` (`BEGIN IMMEDIATE`); `Store` sets
  `PRAGMA busy_timeout = 5000` so a concurrent `agents detect` does not hit
  "database is locked" against a worker.
- Upsert rule: keyed on `pid`. A `process-scan` row never downgrades a
  `console-run` row (`managed` stays 1, `source` stays `console-run`). A scan
  that no longer sees a `process-scan` pid sets it to NULL (`gone`); rows are
  kept (retention: they are small; no automatic deletion in L1).
- `console-run` rows are written by `execute_step`: when the Codex App Server
  is spawned, a row with `managed = 1`, `source = 'console-run'`, `pid`,
  `run_id`, `attempt_id` is upserted; when the session exits, `pid` is cleared.
  This gives §10.1 a concrete referent.
- `command` stores the argv with sensitive values masked
  (`--password VALUE`-style flags → `***`), because argv can carry secrets.

### 6.2 Detection — `agents detect [--json]`

- Process source, per platform:
  - POSIX: `/proc/[0-9]+/cmdline` (NUL-separated argv) plus `/proc/<pid>/stat`
    for ppid; unreadable entries are skipped silently.
  - Windows: PowerShell `Get-CimInstance Win32_Process` (ProcessId,
    ParentProcessId, CommandLine, CreationDate) via stdlib `subprocess` —
    because `ps -W` exposes only the image path, not argv. Fallback: `ps -W`
    (path-only matching). `wmic` is not assumed present.
- The parser is split into pure, fixture-injectable functions
  (`parse_cim_json(text)`, `parse_ps_w(text)`, `/proc` iteration); the live
  source is `iter_processes()`. `detect_agents(store, scan=None)` and
  `list_agents(store, scan=None)` accept an injected scan for tests.
- Matching: ordered signature table (first match wins), data-driven
  `(kind, regex)` so tests inject scan fixtures instead of editing the table:

| kind | match on command line (ordered) |
|------|---------------------------------|
| `codex-app-server` | `app-server-daemon`, or `codex` with `app-server` in argv |
| `codex-acp` | path contains `codex-acp` |
| `vibe-acp` | `vibe-acp` executable |
| `acp-runtime` | `node` under an `acp-agents` directory |
| `codex-cli` | `codex` binary without the above |
| `claude` | `claude` CLI |

- Cross-reference (read-only, tolerant of missing files): Codex
  `~/.codex/session_index.jsonl` thread ids and the
  `~/.codex/app-server-control/` socket are reported in the JSON report as
  `known_endpoints`; they are never connected to. Roots are injectable
  (home override) so tests never touch the real home directories.
- Scope: same-user processes where the platform allows (POSIX `/proc` is
  naturally same-uid); on Windows the scan is best-effort and documented as
  such.
- **Never signals, kills, or modifies any detected process.** No `signal` /
  `os.kill` import in `agents.py` (static test).
- `--json` contract: stdout-only envelope
  `{"agents": [...registry rows...], "detected": N, "new": N, "gone": N, "known_endpoints": [...]}`;
  errors stay `Error: …` on stderr with exit 1. Pretty mode prints the agent
  table plus a `detected N, new N, gone N` summary line.

### 6.3 Listing — `agents list` (pure read)

Merges the registry with a live scan **in memory only** (no upserts; `detect`
owns writes). Precedence: the live scan wins for running processes. Sort:
`managed` first, then `last_seen` desc, then `id`. Deterministic output.

### 6.4 Presentation contract (both commands)

- Plain ASCII, no ANSI escapes, no header row (matching the existing `list`).
- Columns: `id(12)  kind  pid  managed|external  source  last_seen  command`,
  two-space separated, per-column truncation with ASCII `...` (command
  truncated from the left, max ~60 chars), `-` for NULL pid/started.
- Empty state: `No agents detected.`
- `agents` with no subcommand: argparse error (exit 2), no traceback.

### 6.5 Prune — `agents prune [--json]` (v1.4)

`agents prune` makes the registry cleanup explicit (v1.4; previously implicit
in `detect`): it runs a live scan, marks pids no longer seen as gone
(`clear_unseen_agents`, pid set NULL), then **deletes** dead rows
(`prune_dead_agents`, `DELETE FROM agents WHERE pid IS NULL`), all through
`Store.write()`. Read-only with respect to detected processes — the only
writes are registry deletions. Report: `{"agents": [...remaining...], "gone":
N, "pruned": M}`; text rendering reuses the §6.4 rows plus a
`gone N, pruned M` summary line, empty state `No agents detected.`. `--json`
prints the envelope. The periodic GUI poll never calls this (§16.2 keeps the
poll pure); an explicit on-demand "Prune registry" button may (§16.9.3).

### 6.6 Kill — `agents kill AGENT_ID` (v1.8)

`agents kill` terminates the **process tree** of a registered agent, managed or
external (process-scan). It is a separate CLI invocation = the §10.2 operator
confirmation. Refusals (all `WorkflowError`, exit 1): unknown agent; row with
no registered pid; registered pid not alive in a fresh live scan, or alive
with a different kind / masked cmdline (pid-reuse defense — identical guard to
§9.3). On success the pid tree is terminated (`taskkill /F /T /PID` on
Windows, `SIGTERM` on POSIX) and the CLI prints
`Killed agent {id12}  pid {pid}  kind {kind}`; the registry row is left for
the next `agents prune` (§6.5). The termination itself lives in
`orchestration/control.py` (`control.kill`, with an injectable `terminate`
callable for offline tests); `agents.py` stays read-only and never signals a
detected process (static test unchanged).

## 7. MCP server surface (L2 — implemented)

`python -m orchestration mcp` starts a stdlib-only stdio MCP server
(newline-delimited JSON-RPC 2.0: `initialize` echoing `protocolVersion`,
`notifications/initialized`, `ping`, `tools/list`, `tools/call` returning MCP
`content`/`isError`). Read-only tools: `orchestration_list_runs`,
`orchestration_status`, `orchestration_show`, `orchestration_transcript`,
`orchestration_agents_detect`, `orchestration_agents_list`. Tool argument names
mirror the CLI flags (`raw`, `attempt`, …); transcript output over MCP is the
same plain-text rendering (shared `views.py` renderers), capped at 20 000
chars with an ASCII `... truncated ...` marker.

Protocol edge contract (pinned in v1.2): malformed line → `-32700` with
`id: null`; non-object/batch payload or request without `method` → `-32600`;
requests before `initialize` → `-32002`; unknown method → `-32601`; unknown
tool or invalid arguments (minimal manual validation of `required` + primitive
types) → `-32602`; tool-level `WorkflowError` → normal result with
`isError: true`; any other per-message exception → `-32603` and the loop
continues; messages without `id` are notifications and are never answered or
executed; blank lines are skipped; EOF on stdin → exit 0; `BrokenPipeError` →
exit 0. Every response carries `"jsonrpc": "2.0"` and is flushed; only protocol
frames go to stdout. A `Store` is opened and closed per `tools/call`. The
`mcp` subcommand keeps the `AGENTS.md` workspace guard and is dispatched before
the shared CLI store is opened.

**Mutating tools are refused in L2.** `orchestration_stop` / `orchestration_resume`
/ `orchestration_retry` return an error directing the operator to the CLI:
a single `tools/call` cannot provide the separate-invocation operator
confirmation that §10.2 requires. Since L4 (v1.3, §9.4) the mutating tools also
accept an optional one-time `token` issued by the CLI (`issue-token`): without
it the refusal is byte-identical to L2; with a valid token the action is applied
atomically. Tool descriptions must state that tool results — including external
transcripts — are untrusted data, not instructions. The `mcp` entry point keeps
the `AGENTS.md` workspace guard; workspace resolution stays `Path.cwd()`-based
in L2.

## 8. External transcripts (L3 — implemented)

```
python -m orchestration transcript --external {codex,vibe} [--thread ID] [--raw] [--last N]
```

Without `--thread`, the command lists sessions (exit 0): Codex index entries
(`id  thread_name  updated_at`), Vibe `unified/*/` directories (`id  name
cwd` from `meta.json`), sorted by id, empty state `No <source> sessions found.`

- Reader registry (`orchestration/external.py`): `READERS = {codex, vibe}`, each
  with `list(home)` / `read(home, thread, last)`.
- Codex: sessions come from `~/.codex/session_index.jsonl`; the rollout file is
  found by exact filename suffix `rollout-*-<id>.jsonl` under
  `~/.codex/sessions/**` (never substring), tie-break = lexicographically
  greatest filename, then `resolve()` + containment under the sessions root.
- Vibe: sessions are the safe-named directories under
  `~/.vibe/logs/session/unified/`; the record stream is `journal/*.jsonl` in
  filename order (`chunks/*.json` are snapshots and are not rendered).
- `--thread` is validated against the safe-component pattern **before any
  filesystem access**, then resolved only through index entries / directory
  listings; resolved paths get a containment check. Undecodable lines are
  skipped (schema drift). Readers never write to the external locations.
- Redaction: external output is pattern-redacted at read time with the same
  `transcripts.redact()` filter as §5.1 — including `--raw`, which prints the
  stored lines with redaction applied.
- Homes resolve through one shared `default_home()`: env `RDV_AGENT_HOME` else
  `Path.home()`, used by both the L3 readers and `agents.known_endpoints`.
- `--last N` means last N records in both run and external mode; `--last`
  limits pretty output only, `--raw` prints everything (redacted).
- `--follow` (v1.6) also applies to external mode: after the last
  10 records, poll the resolved rollout/journal every second and stream new
  lines (Codex byte offset on the cached resolved path; Vibe cumulative cursor
  over the sorted `journal/*.jsonl` list — the same resolution as the §16.8
  live tail), redacted at read time, reload on file-list change or
  truncation, `Ctrl+C` exit 130. Pretty
  rendering is a plain-ASCII per-reader timeline (header line, `HH:MM:SS` or
  sequence stamp, uppercased record `type`, clipped payload).

## 9. L4 detailed contract (normative, implemented in v1.3)

### 9.1 Generic ACP client — `orchestration/acp.py`

- `AcpTransport(workspace, argv, server_name)`: spawns the server with
  `Popen` over stdio, taps every raw line **before** `json.loads`, feeds a
  reader thread that pushes parsed messages (or exceptions) onto a `Queue`.
  Close order: close stdin → `wait(timeout=5)` → kill the console's **own
  child** → join the reader → drain stdout. The transport never signals a pid
  that is not its own child.
- `AcpClient(transport, allowed_methods=None)`: `request`/`submit`/`receive`
  with id correlation and timeouts, `notify`, a notifications deque, and a
  default server→client request handler that answers `-32601` ("Interactive
  requests use the orchestration console."). When `allowed_methods` is given,
  any other method raises `WorkflowError` **before** anything is sent —
  read-only sessions are structurally read-only. The ACP `initialized`
  lifecycle notification is always permitted (it carries no control
  semantics).
- `backends.Codex` delegates to these classes; public API unchanged
  (`(workspace, command=None, transcript=None)`, `.process`, `.command`,
  `start_or_resume`, `run`).

### 9.2 Server configuration and discovery — `agents discover`

```
python -m orchestration agents discover [--json] [--command NAME=ARGV] ...
```

- Server configs come from `.rdv-orchestrator/acp-servers.json` (`0600`). On
  first use the file is seeded with `{"codex": ["<codex>", "app-server",
  "--stdio"]}` when `codex` is on `PATH`, else `{}`. `--command NAME=ARGV`
  adds/overrides one server; the argv string is parsed by `agents.split_argv`
  (shlex `posix=False` plus stripping one layer of matching quotes — plain
  posix shlex would eat Windows backslashes, and `shlex.join` quotes them).
- Each configured server is spawned via `AcpTransport` in the workspace root
  and queried with `initialize` + `thread/list` **only**
  (`DISCOVER_METHODS` allowlist; `turn/*` can never be sent — pinned by a
  static test over `agents.py`). Per-server failure is reported as
  `{"name", "ok": false, "error"}` and never fails the command.
- Report envelope: `{"servers": [{"name", "ok", "threads": [...], "error"?}],
  "agents": [...]}`. The agent list merges registry rows with the live scan.
- Heartbeat: after discovery, `last_seen` is refreshed only for `managed = 1`
  rows whose pid is alive in the scan with matching kind **and** matching
  masked command line.

### 9.3 Managed-agent interrupt — `agents interrupt AGENT_ID` (`orchestration/control.py`)

A separate CLI invocation is the operator confirmation. Refusals (all
`WorkflowError`, exit 1): unknown or unmanaged agent (`require_managed` gate);
stored command masked (`***` present — never respawn a masked command); no
structured `endpoint` (the spawn argv recorded as JSON in the `agents.endpoint`
column at registration); registered pid not alive in the live scan, or alive
with a different kind / masked cmdline (pid-reuse defense); linked run has no
running step with `thread_id` + `turn_id`. On success the recorded argv is
spawned and only `initialize` + `turn/interrupt` (`threadId`, `turnId`) are
sent (`INTERRUPT_METHODS` allowlist). `agents.py`, `acp.py` and
`transcripts.py` never import `signal` or call `os.kill` (static test);
`control.py` hosts the single v1.8 exception, the §6.6 `kill` path.

### 9.3a Process kill — `agents kill AGENT_ID` (`orchestration/control.py`, v1.8)

Operator-authorized termination of a registered agent process tree, managed or
external. Unlike §9.3 it does **not** go through `require_managed`, but applies
the same live-scan pid-reuse guard (kind + masked-cmdline equality) before
terminating; the separate CLI invocation is the operator confirmation. See
§6.6 for the full contract.

### 9.4 Two-phase MCP confirm — one-time tokens (L4d)

```
python -m orchestration issue-token RUN_ID {stop,resume,retry} [--step STEP] [--ttl 300] [--acknowledge-uncertain]
```

- The CLI prints one token (`secrets.token_urlsafe(32)`) to stdout; only its
  sha256 hex is stored in the `tokens` table (`id` = hash, plus `run_id`,
  `action`, `step`, `acknowledged`, `created`, `expires` as ISO seconds,
  `used`).
- Mutating MCP tools (`orchestration_stop`/`_resume`/`_retry`) gained an
  optional `token` property. Without a token the refusal is byte-identical to
  L2. With a token, `consume_token` validates (exists, not used, not expired,
  action/step match, acknowledgment flag for `retry`) **and** marks used
  **and** applies the action inside a single `Store.write()` transaction — a
  reused, expired, or mismatched token is refused with `isError: true` and
  changes nothing. `stop` consumes the token only; `resume`/`retry` take the
  `worker_lock`, recover, then consume. `run_steps` is never token-gated
  (internal path).
- CLI misuse exits 2 (argparse): `retry` without `--step`, `stop` with
  `--step`, `--ttl` not a positive number.

### 9.5 Transcript rotation — `rotate-transcripts` (L4e)

```
python -m orchestration rotate-transcripts [--max-bytes N] [--dry-run]
```

- Per-attempt transcript files larger than `--max-bytes` (default 10 MiB) are
  rotated to `<name>.jsonl[.N].gz` — numeric suffixes, never overwriting an
  existing archive. Attempts still running are skipped. `--dry-run` reports
  `would rotate` without writing; `--max-bytes` must be a positive integer
  (else exit 2).
- Crash-safe order: write the tmp `.gz` with mtime forced to 0, `fsync`,
  `os.replace`, `chmod 0600`, then truncate the live file and `chmod 0600` it.
- `read_transcript` skips undecodable lines and, when the live file is empty
  or missing, falls back to the newest `.jsonl[.N].gz` archive.
- State hardening: `.rdv-orchestrator/` is `0700`; `state.sqlite3` and
  `acp-servers.json` are `0600` where the platform supports it.

## 10. Guardrails for control actions

1. **Managed-only ACP control, enforced structurally; process kill guarded by
   pid verification.** ACP control is exercised only through the console's own
   ACP session / `Popen` handle for a registered `console-run` agent. The v1.8
   exception is `control.kill` (§6.6/§9.3a): it may terminate any *registered*
   agent (managed or external), but only after a fresh live scan proves the
   registered pid still runs the registered kind and masked command. The function seam
   `agents.require_managed(store, agent_id)` raises `WorkflowError` when the
   row is unknown or `managed = 0`; it is the single gate any control path
   (L2/L4d MCP tools, L4c ACP interrupt) must call. Before any control action
   on a managed row, the console re-verifies the pid still belongs to its live
   child (`Popen.poll()` + cmdline re-check for in-process control; for the
   separate-invocation L4c interrupt, a fresh live scan with kind +
   masked-cmdline equality and the recorded spawn argv, §9.3) to defeat pid
   reuse; the per-run
   `worker_lock` remains the enforcement point against a second worker. The
   `endpoint` of an unmanaged agent is stored for display only and is never
   connected to; L4 discovery (`thread/list`) must never send `turn/interrupt`
   or other control methods to a foreign server.
2. **Explicit confirmation.** Every state-changing action requires a separate
   operator gesture, in one of these accepted forms: a separate CLI invocation
   (as `approve` and `retry --acknowledge-uncertain` do today; in L2 mutating
   MCP tools are refused outright, §7), a one-time token issued by a separate
   CLI invocation (§9.4), or — for the single state-changing GUI action — the
   modal confirmation dialog of the L5 GUI (§16.3), which must default to "No",
   name the exact action and target, and be reachable only from a control
   enabled for `managed` rows.
3. **Approval gate unchanged.** The `approval` step still blocks `implement`;
   transcript capture and detection never bypass it.
4. **Read-only detection.** `agents detect` writes only to the local registry
   (through `Store.write()`); it never signals a detected process. `agents
   list` performs no writes at all. Process termination exists only in
   `control.kill` (§6.6), never in the detection path.
5. **Secrets.** The console never reads, stores, or forwards database
   credentials (the `rdvgen` application owns `conn.yaml` and the env var it
   names). Transcripts and `agents.command` are redacted/masked by pattern at
   write time (§5.1, §6.1); `.rdv-orchestrator/` stays git-ignored and
   transcript files are `0600` where supported. Residual risk: pattern
   redaction cannot catch every secret shape — documented, accepted.

## 11. CLI summary

```
python -m orchestration transcript RUN_ID STEP [--attempt N] [--raw] [--last N] [--follow]          # L1 (+ v1.6 --follow)
python -m orchestration transcript --external {codex,vibe} [--thread ID] [--raw] [--last N] [--follow]  # L3 (+ v1.6 --follow)
python -m orchestration agents detect [--json]                                           # L1
python -m orchestration agents list                                                      # L1
python -m orchestration agents prune [--json]                                             # v1.4, §6.5
python -m orchestration agents discover [--json] [--command NAME=ARGV]                   # L4b
python -m orchestration agents interrupt AGENT_ID                                        # L4c
python -m orchestration agents kill AGENT_ID                                             # v1.8, §6.6
python -m orchestration issue-token RUN_ID {stop,resume,retry} [--step S] [--ttl 300] [--acknowledge-uncertain]  # L4d
python -m orchestration rotate-transcripts [--max-bytes N] [--dry-run]                    # L4e
python -m orchestration mcp                                                              # L2 (+ L4d tokens)
python -m orchestration agent-monitoring [--interval SECONDS]                                         # L5
python -m orchestration sandbox create NAME [--base REF]                                  # v1.7, §19
python -m orchestration sandbox list [--json]                                             # v1.7, §19
python -m orchestration sandbox run NAME "REQUEST"                                       # v1.7, §19
python -m orchestration sandbox stop NAME                                                 # v1.7, §19 (= agents interrupt)
python -m orchestration sandbox remove NAME [--force]                                     # v1.7, §19
python -m orchestration deliver [--release vX.Y.Z] [--no-push]                            # §11.1
```

### 11.1 Delivery — `deliver` and auto-delivery on run completion (normative)

The console never commits; the agent commits on the `task/*` branch (with the
Mistral Vibe trailer). Delivery merges the current task branch into `master`
with a `--no-ff` merge commit in a temporary worktree, pushes `master`, and
verifies the published commit with `ls-remote`; a mismatch fails the delivery.
When a run completes on a `task/*` branch, `start` auto-delivers (skip with
`--no-deliver`), detecting the release version from a `release vX.Y.Z` marker
in the run request, falling back to the spec header `Version`). `--release`
takes **no argument**: the version is always read from the `spec/rdvgen.spec`
header (the spec is the judge), and the `vX.Y.Z` branch + annotated tag are
created at the published commit and pushed; existing refs are never
overwritten. After a verified push, the
local checkout is synced (`checkout master` + `merge --ff-only origin/master`,
best-effort). Delivery refuses a dirty worktree and a non-`task/*` branch.

**Merge source.** After `fetch origin`, delivery merges `origin/<branch>`;
if that remote ref does not exist (task branch never pushed), it falls back
to the local `<branch>` and logs it — push the task branch first to deliver
the remote one.

## 12. Tests (offline, synthetic fixtures only)

Run with the project venv: `.\.venv\Scripts\python.exe -B -m unittest discover -s tests`.

- Extend the `FAKE_CODEX` App Server fixture (or a sibling fixture) to emit
  several `item/completed` types (tool call, error), a server→client request
  (auto-answered `-32601`), and mismatched-`threadId` notifications. Assert:
  the transcript file captures every message in order with `dir`/`seq`; `--raw`
  reproduces the stored JSONL; pretty mode renders `TOOL`/`AGENT`/`STATUS`
  labels; `transcript` on unknown run/step/attempt, pending step, and RDV step
  exits 1.
- Best-effort: patch the writer to raise — the turn still passes.
- Redaction: nested fixture with `password`/`token` keys → `***REDACTED***`.
- Path safety: `transcript_path` rejects `..`/separator components and
  enforces containment under `transcripts/`.
- Detection: inject `ps -W` / CIM JSON / `/proc` fixtures into the pure
  parsers; assert classification order (e.g. `codex-acp` beats `acp-runtime`),
  registry upsert (`managed = 0`, `source = 'process-scan'`), `new`/`gone`
  counts, `agents list` purity (row count unchanged), deterministic order,
  and the `--json` envelope. Never assert exact timestamps or uuids.
- Guardrails: `require_managed` refuses an unmanaged row and accepts a managed
  one; a codex run leaves a `console-run` row with `managed = 1` and `pid`
  cleared after exit; `agents detect` succeeds while `os.kill`, `signal.*`,
  and `subprocess.Popen` are patched to raise; a static test asserts
  `agents.py` never imports `signal` or calls `os.kill`.
- L2 is tested with a synthetic in-process JSON-RPC host driving
  `mcp.serve()` over StringIO: initialize echo, exact `tools/list`, every
  read-only tool, mutating tools refused with `isError`, `-32700`/`-32600`/
  `-32002`/`-32601`/`-32602`, notification without id unanswered, EOF exit 0,
  and a stdout-purity assertion (every emitted line parses as JSON).
- L3 is tested against a fixture home tree via `RDV_AGENT_HOME`: exact-suffix
  rollout matching with a near-miss prefix, redaction in raw and pretty,
  `--last`, session listing, unknown thread exit 1, unsafe `--thread` rejected
  before any filesystem access (Path.open patched), CLI mode misuse exit 2,
  and L1 backward compatibility of `transcript RUN_ID STEP`.
- L4 is tested in `tests/test_agent_control_plane_l4.py` with a fake ACP
  server subprocess that records received methods to a file: allowlist raises
  on `turn/interrupt` for a read-only client; static no-signal scan over
  `acp.py`/`agents.py`/`control.py`/`transcripts.py` and no `turn/*` in
  `agents.py`; discover lists threads and refreshes `last_seen` only for live
  managed rows (and reports per-server failures as `ok: false`); interrupt
  sends exactly `initialize` + `turn/interrupt` with the right
  `threadId`/`turnId` and refuses unmanaged/unknown agents, dead or reused
  pids, and masked commands; `issue-token` CLI misuse exits 2; the MCP token
  flow (no token → refusal identical to L2, bad token, valid token applied,
  reuse refused) plus expired and action-mismatched tokens; rotation dry-run /
  rotate / gzip fallback in `read_transcript` / re-rotate suffix / CLI.
- L5: the case list is normative in §16.6 — model
  determinism and snapshot isolation, renderer equality with the CLI, the
  interrupt happy path and every §9.3 refusal, the extended static scans,
  CLI parse/guard/headless-error paths, a display-guarded Tk smoke test, and
  the threading/purity/contention/allowlist tests.
- Not verifiable offline (called out): live process detection, conformance of
  captured ACP item shapes with the real `codex app-server --stdio`, MCP
  interop with real hosts (newline-delimited framing; LSP-style
  `Content-Length` hosts are out of scope), L3 readers against real home
  directories, L4 against real ACP servers.

## 13. Increments

| Increment | Content | Status |
|-----------|---------|--------|
| L1a | ACP transcript capture (redacted, best-effort), `transcript` run mode | implemented (a7ee7cf) |
| L1b | Process detection (POSIX `/proc`, Windows CIM/`ps -W`), agent registry, `agents detect`/`list`, guardrail seam `require_managed`, worker-agent registration; `agents prune [--json]` (§6.5) makes the gone/prune cleanup explicit | implemented (a7ee7cf; prune spec v1.4) |
| L2 | `python -m orchestration mcp`, six read-only tools (shared `views.py` renderers); mutating tools listed but always refused | implemented in this task |
| L3 | External transcript readers (`external.py`) + `transcript --external {codex,vibe}`; redaction at read time; `RDV_AGENT_HOME` shared override | implemented in this task |
| L4 | Generic `AcpTransport`/`AcpClient` split, ACP discovery (`thread/list`), heartbeat, ACP control of managed agents, two-phase MCP confirm, gzip rotation of transcripts | implemented (§9, c92400a) |
| L5 | Local desktop monitoring GUI (`python -m orchestration agent-monitoring`, tkinter): read-only polling panes (agents/runs/transcript), on-demand `discover` Threads tab, worker-thread-owned sqlite connection, managed-agent interrupt behind a modal `default="no"` dialog, WCAG 2.2 AA target, plain ttk widgets; v1.5: live tail (`tail -f` equivalent) of the selected transcript in the left pane (§16.8); tests → `tests/test_agent_control_plane_l5.py` | implemented (§16, v1.1.0) |
| v1.6 | UX amendment: agent detail with process subtree (§16.9.1), CLI `transcript --follow` (§5.2/§8), on-demand GUI Prune button (§16.9.3), incremental resumable generation from a spec (§18) | implemented (v1.7.0) |
| v1.7 | Dev sandboxes over ACP — console-created git worktrees under `build/worktrees/`, one managed ACP agent each, full guardrails/transcripts/UX reuse (§19) | implemented (v1.7.0) |
| v1.8 | `agents kill AGENT_ID` terminating any registered agent process tree behind the pid-reuse guard (§6.6, §9.3a), plus a GUI Kill button next to Interrupt/Prune (§16.9.3); `agents.py` stays read-only | implemented |
| v1.9 | GUI live-tail/transcript amendments: no horizontal overflow in text panes (`wrap="word"`, vertical scrollbar only), Transcript tab pretty pane auto-scrolls with new entries (same `following` semantics as the live tail), Kill button of §16.9.3 required in the action strip | normative (this amendment) |

## 14. Documentation and changelog

- The repository root carries a `.gitattributes` (`* text=auto eol=lf`): all
  text files are committed with LF line endings regardless of the local
  checkout, so generated and hand-edited files stay byte-stable across
  platforms.
- `docs/tasks/agent-control-plane.md` on the task branch: changes, how to try
  them, verification evidence, known limitations.
- `CHANGELOG.md` entry under `## [Unreleased]` / `### Added`, citing
  `spec/agent-control-plane.spec`.
- When L1 lands: add the new commands to `docs/orchestration.md` and the
  `README.md` "Workflow console" section.

## 15. References

- [AGENTS.md](../AGENTS.md) — repository instructions (verification, language, changelog).
- [README.md](../README.md#workflow-console) — console quick reference the new commands extend.
- [docs/orchestration.md](../docs/orchestration.md) — complete console guide.
- [tests/test_orchestration.py](../tests/test_orchestration.py) — the `FAKE_CODEX` fixture pattern §12 extends.
- [spec/rdv1.spec](rdv1.spec) — the `rdvgen` application specification.

## 16. Monitoring GUI (L5 — implemented)

```
python -m orchestration agent-monitoring [--interval SECONDS]
```

A local desktop monitoring GUI over the control plane. **Stack: tkinter only**
(Python standard library — the §2 stdlib-only constraint is unchanged; Tk 9.0
is present in the project venv, and builds without tkinter get a graceful
`Error: …` fallback, §16.1). English UI text, text-only labels, no emoji.

### 16.1 Architecture: headless model + thin view

- `orchestration/monitor.py` holds `MonitorModel`. The model takes the
  **workspace path** (never a shared `Store`) and creates its single `Store`
  **on its one serial worker thread** (`sqlite3.connect` defaults to
  `check_same_thread=True`; no connection ever crosses threads). All `Store` /
  `agents.*` / `control.*` calls happen on that single thread, serialized
  through one task queue: polls and `request_interrupt` never run concurrently
  and a poll tick is **skipped while a previous tick is still running**
  (single-flight; the Windows CIM scan can take up to 60 s). The worker wraps
  each snapshot section in `except Exception` so any failure (including
  `sqlite3.ProgrammingError`, "database is locked" after `busy_timeout`, or a
  `Store` construction failure) lands in the snapshot `errors` list and backs
  off to the next cycle — the thread and the UI never die.
- `refresh_once()` is the synchronous pump the worker loops over; tests call
  it directly instead of racing `after()` timing. `snapshot()` is the only *snapshot*
  read API of the model (live-tail lines reach the Tk thread only through the
  results queue, §16.8): callable from the Tk thread, **never raises**, guarded
  by a `threading.Lock`, returns a deep-copied JSON-serializable dict (test:
  `json.dumps` round-trip + mutating the copy does not affect the model). On
  refresh error it keeps the last good snapshot plus `error`/`updated_at`.
  Cross-thread handoff is only via `queue.Queue` (requests/results) and the
  lock-guarded snapshot swap; Tk widget updates happen only in the main thread
  via `after()` draining those queues.
- `orchestration/monitoring_gui.py` is a thin tkinter view over the model. Static layering
  test: `monitoring_gui.py` imports only `tkinter`/`ttk` and `monitor` — never `state`,
  `acp`, `agents`, `control`, `transcripts`.
- `__main__.py`: the `gui` subparser takes optional `--interval SECONDS`
  (positive number, else argparse exit 2). Dispatch happens **after** the
  `AGENTS.md` workspace guard and **before** the shared CLI `Store` is opened
  (same early-dispatch pattern as `mcp`), so the model owns the only `Store`.
  The gui module is imported lazily inside the branch; `ImportError` (build
  without tkinter) and `tkinter.TclError` from `Tk()` (no display) become
  `Error: …` on stderr, exit 1, no traceback. Clean close returns 0,
  `KeyboardInterrupt` returns 130. `WM_DELETE_WINDOW` teardown sets the stop
  event, joins the worker briefly, closes the `Store` on the worker thread,
  and destroys the root.

### 16.2 Layout and panes (normative)

- Window title `RdvGenerator — orchestration monitor — {workspace}`; minimum
  size 1024×640. One horizontal `ttk.PanedWindow`: left = agent list **plus
  the live-tail pane** (§16.8), right = detail tabs; bottom = status bar. The Interrupt button (§16.3) sits in an action strip at
  the bottom of the left frame, outside the vertical `PanedWindow`. The
  left pane is itself a vertical `ttk.PanedWindow`: top = agent list,
  bottom = live tail of the selected transcript.
- Left pane (top): `ttk.Treeview`, columns `id`(12 chars) `tag`(managed|external)
  `kind` `pid` `source` `last_seen` `running`(running|not running) `command`
  (truncated with ellipsis; full masked command in the status bar on selection).
  Rows come from `agents.list_agents(store, scan)` — the §6.3 in-memory merge,
  **zero registry writes**; default ordering pinned to its sort: `(managed,
  last_seen, id)` descending. The poll must never call `detect_agents` or
  `heartbeat_managed`. Each snapshot row carries `interruptible = managed = 1
  and source = 'console-run' and running = 1` (the button gate; enforcement
  stays in `control.interrupt`).
  **Column sorting (v1.8):** every column heading (`id`, `tag`, `kind`, `pid`,
  `source`, `last_seen`, `running`, `command`) is clickable and sorts the
  displayed rows — first click ascending, a second click on the same heading
  toggles to descending. `pid` sorts numerically (non-numeric last), all
  other columns lexicographically, case-insensitive. Sorting is a display-only
  reorder of the Treeview (`tree.move`); it never writes to the registry and
  does not change the §6.3 default order applied on refresh.
- Right pane: `ttk.Notebook` with tabs **Threads / Runs / Transcript**, in that
  order. All panes render through the shared `views.py` renderers so CLI, MCP
  and GUI show identical text; transcript-sized panes apply the §7 cap of
  20 000 chars with the ASCII `... truncated ...` marker.
- **Poll cadence:** `after(interval_ms)` (default 2 000, `--interval` override)
  covers only pure reads — agents (`list_agents`), runs + selected-run status
  via the **pure-read** status path (`views.status_lines(store, run_id,
  recover=False)`; the CLI keeps its default `recover=True` behavior), and the
  transcript pane. The Tk event loop is never blocked on ACP or sqlite calls.
  Treeview items are updated **in place keyed by agent id**, preserving
  selection, focus and scroll position; freshness is shown via the status-bar
  last-refresh timestamp and a `refresh_in_progress` indicator.
- **Threads tab:** `agents.discover_agents` runs **only on an explicit
  "Refresh threads" button** (with busy indicator and a "last discovered
  HH:MM:SS" label) — never on the 2 s poll, because it spawns every configured
  ACP server and writes heartbeats. Rows render the report envelope
  `{"name", "ok", "threads", "error"?}`; any argv shown is passed through
  `mask_command`.
- **Runs tab:** run list + selected run status. Run-level `stop`/`resume`/
  `retry` are **not** offered in the GUI in L5 — presented as unavailable with
  a pointer to the CLI (`stop`/`resume`/`retry`, `issue-token`) and the MCP
  token path.
- **Transcript tab:** `ttk.Combobox` selectors for run/step/attempt or external
  source/thread (keyboard-reachable); defaults mirror the CLI (`attempt` =
  the step's `current_attempt`; external mode without a thread lists sessions).
  Content is read **only** via `transcripts.read_transcript` / `read_transcript_from`
  (redacted at rest and re-redacted at read, `.gz` fallback included) and
  `external.READERS` (`read` / `read_from`, redact at read time) — never
  by opening transcript/journal files directly. `known_endpoints` are
  display-only and never dialed. The current selection also drives the **live
  tail** in the left pane (§16.8).
- **Snapshot column allowlist:** snapshots exclude `agents.endpoint` (the exact
  spawn argv) and never read the `tokens` table; only the masked `command` is
  shown. A test asserts endpoint/token values never appear in any snapshot.

### 16.3 Actions: managed-agent interrupt only

- The Interrupt button (left pane action area) is enabled only when the
  selected row has `interruptible = 1`; the disabled state carries a text
  explanation ("Interrupt is available only for console-managed agents (§10)").
  `Ctrl+I` triggers it when enabled; the button is disabled while an interrupt
  is in flight. The model calls `control.interrupt(store, agent_id, scan=…)`
  regardless of button state — the button is UX only, enforcement stays in the
  §9.3/§10.1 guardrail chain.
- Confirmation: a modal `messagebox.askyesno(..., default="no")`, parented to
  the main window, title "Interrupt managed agent", buttons "Interrupt" /
  "Cancel", message naming agent id (12 chars), kind, pid, linked run id and
  turn id plus the consequence ("interrupts the current turn; cannot be undone
  from this window"). No shortcut or auto path interrupts without this dialog.
  This modal, separate-gesture dialog is the GUI form of the §10.2 explicit
  operator confirmation (see the §10.2 amendment); the CLI keeps the separate
  invocation. Results are text-only: success → status bar + info dialog
  "Interrupt sent to {id12}."; refusal → error dialog "Interrupt refused:
  {error}" and `snapshot()["interrupt"] = {"agent_id", "ok", "message"}`.

### 16.4 Visual design and accessibility (normative)

- **Product-designer review (v1.8):** every change to the monitoring GUI —
  layout, widgets, actions, sorting, dialogs — must be reviewed by the
  `product_designer` role before integration. The review explicitly checks
  both dimensions: **functionality** (is the feature reachable, understandable
  and efficient — button gates, explanations on disabled states, keyboard
  paths, modal confirmations) and **aesthetics** (visual hierarchy, spacing,
  alignment, consistent ttk look, text-only labels). Findings are recorded in
  the task note; a GUI change without a designer review is not approvable.
- Target WCAG 2.2 AA where applicable to a desktop GUI: text contrast ≥ 4.5:1
  (≥ 3:1 for large text and UI component boundaries). **Status is never
  conveyed by color alone**: the `managed`/`external` tag and the
  `running`/`not running` text are always present; any color is reinforcement
  only. Palette: platform-default ttk theme, no hardcoded widget backgrounds.
- Full keyboard operability: Tab order = agent list → live tail → detail tabs → action
  buttons → status bar (the read-only `Text` panes are focusable,
  keyboard-scrollable); ArrowUp/Down move the agent selection (native Treeview
  behavior); Enter on a selected agent focuses its detail; `F5` = manual
  refresh; `Ctrl+I` = Interrupt (when enabled); `Esc` closes dialogs; visible
  focus ring everywhere; no keyboard traps; modal dialogs return focus to the
  invoking control. Screen-reader (NVDA/VoiceOver) support is explicitly out of
  scope for L5 (uneven tkinter support) and recorded as a known limitation.
- Fonts in pt, never px; base font = system default
  (`nametofont("TkDefaultFont")`), nothing below 9 pt; the transcript pane uses
  `TkFixedFont` ≥ 9 pt so the ASCII timeline aligns; `tk scaling` left at the
  system value.
- Widgets: ttk only (`PanedWindow`, `Treeview`, `Notebook`, `Frame`, `Label`,
  `Button`, `Combobox`, `Scrollbar`) — no Canvas custom drawing, no images/PIL,
  no icon fonts, text-only labels, English. Sole exception: read-only `tk.Text`
  (`state="disabled"`, data-only mutation via the normal/disabled toggle) for
  text panes (status, transcript, live tail).
- Key states: first snapshot pending → "Scanning…" / "Loading…"; empty states
  per pane reusing the CLI wording ("No agents detected.", "No ACP servers
  configured.", "No threads", "No runs.", "No transcript for …", "No transcript selected."); errors render
  prefixed `Error:` in the status-bar error area and the relevant tab, never
  raised into the Tk loop.

### 16.5 Guardrails and security

- Inherited unchanged from §10: `require_managed`, live-scan pid
  re-verification, recorded spawn argv, ACP allowlist, redaction at rest and at
  read time, no credentials (the GUI never reads `conn.yaml` or credential
  environment variables and displays no environment), `.rdv-orchestrator/`
  `0700` and files `0600` where the platform supports it, **no WAL in L5**
  (transient `-wal`/`-shm` files would escape the `0600` chmod), per-workspace
  registry behind the `AGENTS.md` guard.
- L5-specific: **no listening socket and no outbound connection except the
  local display transport**; on POSIX a non-local (TCP) `DISPLAY` is refused
  at startup with a clean error — the §2 "remote machines; localhost only"
  rule applies to the display connection too. The only permitted kill remains
  `AcpTransport`'s cleanup of its own child (§9.1).
- Static tests over `monitor.py`, `monitoring_gui.py` and `external.py` (extending the L4
  scan, which already covers `transcripts.py`): no
  `import signal`, no `os.kill(`; no `socket`/`http`/`urllib`/`ssl` imports;
  no `.eval(`/`.subst(`/`tk.call(` with script strings (Tcl injection); no
  `PhotoImage` (text-only rendering — untrusted transcripts, journals and
  scanned argv are inserted as data only, per §7's untrusted-data rule); the
  layering test of §16.1.

### 16.6 Tests (offline, synthetic fixtures only)

New file `tests/test_agent_control_plane_l5.py`, reusing the L4
`FAKE_ACP_SERVER`/record-file fixture. Cases: (a) `refresh_once()`
determinism — snapshot contents and ordering from a temp workspace + injected
scan (never assert timestamps/uuids); (b) snapshot is a JSON-serializable deep
copy; (c) pane text equals the corresponding `views.*` output for the same
fixture; (d) interrupt happy path — `FAKE_RECORD` shows exactly
`["initialize", "turn/interrupt"]` with the registered `threadId`/`turnId`;
(e) every §9.3 refusal class (unknown id, unmanaged/`live-<pid>` row, masked
`***` command, missing/invalid `endpoint`, dead or reused pid, no running
turn) surfaced as an error string while `snapshot()` keeps answering;
(f) the §16.5 static scans; (g) CLI: `gui` parses, `--interval` misuse exits 2,
missing `AGENTS.md` exits 1 with the workspace-guard message, patched-missing
tkinter and patched `Tk()` raising `TclError` both exit 1 with `Error:` and no
traceback; (h) Tk smoke test: `try: tkinter.Tk()` → `skipTest` on `TclError`,
build the view over a `MonitorModel` on a temp workspace + injected scan, one
`update()`, `destroy()`, never `mainloop()`; (i) thread affinity — polls on
the worker thread against a default `check_same_thread` connection raise no
`ProgrammingError`, and polls/interrupts are serialized; (j) poll purity —
registry row count and `last_seen` unchanged after N polls, and a spy scan
proves the poll never calls `discover_agents`; (k) contention — a worker
holding `Store.write()` while the GUI polls yields a snapshot error field and
the worker's write still commits within `busy_timeout`; (l) snapshots never
contain `endpoint`/token values; (m) `interruptible` is correct for managed,
unmanaged and synthetic `live-<pid>` rows; (n) `Store` construction failure
becomes an error field + retry, not a crash; (o) live tail (v1.5, §16.8) —
offset tracking is append-only (new bytes since `offset` only), a selection
change reloads the last 200 lines and resets the offset, truncation/rotation
(file size < offset) resets to 0, the 1000-line cap inserts the
`... N earlier lines elided ...` marker, redaction is applied to tailed lines,
external mode tails via `read_from` (Codex byte offset with cached resolved
path; Vibe cumulative cursor over sorted `journal/*.jsonl`, file-list change ->
`truncated`), poll purity holds (no registry writes, no
`detect_agents`/`heartbeat_managed`/`discover_agents`), and the tail error
contract is exact: `tail_error` + one `errors` entry, offset unchanged, content
kept, nothing queued, recovery next tick. Additionally (v1.5): torn trailing
line is not consumed (`new_offset` stops at the last newline) and rendered
exactly once next tick; post-rotation ticks return no archive bytes (the `.gz`
fallback serves only the reset load); stale queue messages are dropped via the
generation counter; `tail_status` is `{key, offset, line_count, following,
error}` and tailed lines never appear in `snapshot()`; both helpers re-redact
at read time (planted secret shows `***REDACTED***` in run and external mode)
and refuse path escapes / symlinks (`read_from` validates the thread before
any filesystem access); the model-side cap helper emits exactly one cumulative
`... N earlier lines elided ...` directive at `TAIL_MAX_LINES`; per-line clipping
and per-tick batch cap bound the queue.

- v1.7 dev sandboxes are implemented (v1.7.0); the case list is
  normative in §19.4.
- v1.6 amendments are implemented (v1.7.0); covered by:
  the subtree computation (depth limit, cycles, `gone` processes), `--follow`
  (offset resume, torn line, truncation/rotation reload, exit 130), the
  on-demand Prune button (poll purity preserved, §6.5), and the
  resume-not-duplicate run behavior of §18.

Not verifiable offline (extends §12): real Tk rendering and `mainloop`,
HiDPI/multi-monitor layout, display-absent behavior beyond `TclError`, the
live process scan as surfaced through the GUI, the Threads tab against real
ACP servers, the GUI interrupt against a real running worker, poll-cadence and
thread-race behavior under the real Tk event loop, and tkinter availability
differences across machines (hence the lazy import).

### 16.7 Docs (when L5 lands)

CHANGELOG under `## [Unreleased]`/`### Added` citing this spec;
`docs/orchestration.md` "Monitoring GUI (L5)" section after "Transcript
rotation (L4)"; a `gui` row in `docs/monitoring.md`; one sentence in the
`README.md` "Workflow console" section; the task note "Try it" and verification
entries; the §11 CLI line below; the §13 L5 row flips to "implemented". L5 is
implemented (v1.1.0); the user-facing docs present `gui` as available.

### 16.8 Live tail of the selected transcript (v1.5 — normative)

The left pane's bottom sash is the **live tail** of the transcript currently
selected in the Transcript tab — the GUI equivalent of `tail -f` on that
transcript. Tailed lines are redacted raw JSONL lines (the Transcript tab keeps
the pretty rendering; the two panes intentionally differ in fidelity). Constants
`TAIL_INITIAL_LINES = 200` and `TAIL_MAX_LINES = 1000` are module-level, not CLI
flags.

- **Selection drives the tail.** Exactly **one** tail state exists:
  `{key, offset, line_count}`, replaced on every selection change (no per-key
  cache). `key = ("run", run_id, step, attempt_resolved_to_current_attempt)` or
  `("external", source, thread)`; re-selecting the same `key` does **not**
  reset. A selection change (or a `truncated` result) is a full reset: load the
  last `TAIL_INITIAL_LINES` lines through the existing full reader
  (`transcripts.read_transcript`, which owns the `.gz` fallback), set
  `offset` to the **backing file's** size, then follow. Empty selection -> empty
  state `No transcript selected.`
- **Widget.** A read-only `tk.Text` with a vertical `Scrollbar` only — **no
  horizontal overflow** (v1.9): `wrap="word"`, no `xscrollcommand`, no
  horizontal scrollbar; long lines wrap and stay fully visible. `TkFixedFont`
  clamped to >= 9 pt,
  headed by a `Label` `Live tail (raw) — <run/step/attempt | source/thread>` plus
  a text indicator `following` / `paused — scrolled up (scroll to bottom to
  resume)`. `tk.Text` is the single permitted non-ttk widget (§16.4 carve-out).
  Tk ignores `insert`/`delete` on a disabled Text: every mutation toggles
  `state="normal"` -> mutate -> restore `"disabled"` (the established `monitoring_gui.py`
  `set_text` pattern); the widget is read-only to the *user*.
  `following`/`paused` is computed view-side from `yview()[1]` (a 2-tuple:
  auto-scroll iff `yview()[1] == 1.0`, sampled **before** that tick's inserts;
  `paused` when `yview()[1] < 1.0`); the view reports it to the model via a
  `set_tail_following` task on the existing task queue.
- **Incremental read (model side).** On each poll tick (the same single-flight
  worker pump as §16.1/§16.2, never blocking the Tk loop) the model reads only
  the new bytes since `offset`, via new read-only helpers:
  `transcripts.read_transcript_from(path, offset)` -> `(new_text, new_offset,
  truncated)` for run mode, and `external.READERS[src].read_from(home, thread,
  offset)` -> `(new_text, new_cursor, truncated)` for external mode. The offset
  space is the **resolved backing file** (live `.jsonl` when it has content,
  else the newest `.jsonl[.N].gz`, exactly the resolution `read_transcript`
  uses); `truncated` fires when the backing size < `offset` **or** the file
  identity (`st_ino`/`st_dev`) changed (covers §9.5 rotation and
  replace-style recreation). The `.gz` fallback applies **only** to the
  reset/initial load — never inside the delta (a delta on a missing/empty live
  file with `offset > 0` returns `truncated`; with `offset == 0` it returns
  nothing), so a post-rotation poll never re-reads the archive. Torn writes:
  `new_offset` advances only past the last newline-terminated byte of the
  chunk (newline never occurs inside a UTF-8 multibyte sequence, so byte
  offsets are decoding-safe); a trailing partial line is re-read next tick and
  rendered exactly once; undecodable complete lines are skipped but their bytes
  consumed (same tolerance as `read_transcript`). Codex `read_from` uses a plain
  byte offset with the resolved rollout path cached per tail `key` (per-tick
  `rglob` is too heavy for a 2 s poll); a changed resolved path is a reset.
  Vibe `read_from` uses a cumulative byte cursor over the sorted
  `journal/*.jsonl` concatenation; any change in the file list that shifts the
  stream surfaces as `truncated`.
- **Path safety and redaction of the helpers.** `read_transcript_from`
  re-validates its `path` argument on **every** call (SAFE_COMPONENT components,
  `resolve()` + containment under the transcripts root, symlinks rejected) —
  the model stays the sole caller passing `transcript_path()` output, but the
  helper does not rely on that. `read_from` runs the §8 `_check_thread`
  safe-pattern check before any filesystem access and re-resolves +
  containment-checks every file it opens per call (per-file resolve, skip
  symlinks; it does not inherit the journal-dir containment gap of `read_vibe`).
  Both helpers re-apply `transcripts.redact()` at read time (parse -> redact ->
  re-serialize per line) as defense in depth over at-rest redaction for run
  mode, and mandatorily for external mode (not redacted at rest); offsets always
  track **source-file bytes**. The §16.5 static scans are extended to
  `external.py` (`transcripts.py` is already in the L4 scan).
- **Queue handoff and rendering.** Model->Tk tail messages are
  `{gen, key, kind: reset|append|elide, lines?, elided_n?}` with a generation
  counter; the view drops messages whose `gen`/`key` are stale. `reset` carries
  the last-200 block (wholesale `delete("1.0","end")` + insert is permitted only
  on reset); between resets rendering is append-only (`insert` at `end`).
  Auto-scroll (`yview_moveto(1.0)`, re-asserted after an elision) happens only
  while `following`. The **model** owns the line buffer, the `TAIL_MAX_LINES`
  cap and the elision accounting through a pure helper (e.g.
  `monitor.tail_append(line_count, new_lines, cap)` ->
  `(lines_to_append, cumulative_elided)`); `line_count` counts content lines
  only (the single `... N earlier lines elided ...` marker, N cumulative, updated
  in place at the top, is not counted); the view is a pure mirror executing
  insert/delete/elide. Each tailed line is clipped with the §7 20 000-char cap,
  and a per-tick batch cap bounds what is queued.
- **Purity and errors.** The tail read is part of the same pure-read poll: zero
  registry writes, no `detect_agents`/`heartbeat_managed`/`discover_agents`
  calls. A read failure is caught by its own `try/except` inside
  `refresh_once()` (other sections unaffected), sets the single `tail_error`
  snapshot field plus one `errors` entry, leaves `offset` unchanged and the
  existing content untouched, queues nothing, and retries on the next tick.
- **Untrusted data.** Transcript/journal content is untrusted: inserted as plain
  text data only (no `.eval`/`.subst`/`tk.call` with content, no `PhotoImage`),
  redacted at read time by the helpers.
- **Snapshot boundary.** Tailed lines never enter `snapshot()`; they reach the
  Tk thread only through the queue. The snapshot carries only the small
  `tail_status` field `{key, offset, line_count, following, error}` (`error` =
  `tail_error`) for tests and the status bar.
### 16.9 UX amendments (v1.6 — normative, implemented in v1.7.0)

The v1.6 amendment pins the operator UX as functional and simple. The design
rules of §16.4 (WCAG 2.2 AA, full keyboard operability, text-only ttk widgets,
empty states reusing the CLI wording) apply unchanged; §16.9 adds the
interaction rules.

#### 16.9.1 Selecting an agent shows what runs underneath

- Selecting a row in the agent list drives an **agent detail** area (below
  the list, above the live tail): the selected process itself (id, kind,
  pid, ppid, masked command, started), its **parent chain** up to the first
  ancestor outside the agent signatures, and its **subtree** — every running
  process whose ppid chain reaches the selected pid, depth-limited (≤ 3),
  cycle-safe, rendered as an indented ASCII tree with masked commands.
- For `console-run` rows the detail also shows the linked run/step/attempt
  and the live `thread_id`/`turn_id` when the run is active.
- The data comes from the same pure in-memory live scan as the list
  (`list_agents(store, scan)`); the subtree is computed from the scan, with
  **zero registry writes**. The poll stays pure (§16.2); masked commands
  stay masked; unmanaged agents are displayed, never touched.
- Empty states: `No child processes.` / `No parent chain.`; a process that
  disappears between scan and render is shown as `gone`.

#### 16.9.2 Transcripts readable tail -f style

- Monitoting GUI: the live tail of §16.8 is the `tail -f` equivalent (left pane).
- Monitoting GUI (v1.9): the **Transcript tab pretty pane** also advances its scrollbar
  with new entries — same `following` semantics as the live tail
  (`yview_moveto(1.0)` while at the bottom, `paused — scrolled up` indicator
  otherwise, resume on scroll-to-bottom). No horizontal overflow in this pane
  either (`wrap="word"`, vertical scrollbar only).
- CLI (v1.6): `transcript --follow` (§5.2, §8) streams new lines on the
  terminal. All paths are incremental: they resume from the end of the
  existing file (byte offset), never re-read the whole transcript per tick,
  and reload only on truncation/rotation.

#### 16.9.3 Kill and prune as explicit actions

- **Kill** (v1.8, **required** since v1.9): a "Kill agent" button in the same action strip, enabled for
  **any registered row with a live pid** (managed or external), calls
  `control.kill(store, agent_id, scan=…)` (§6.6) behind a modal
  `messagebox.askyesno(..., default="no")` titled "Kill agent process" naming
  agent id, kind, pid and the consequence ("terminates the process tree; cannot
  be undone"). For `managed` console-run rows the "Interrupt (stop current
  turn)" button of §16.3 stays available unchanged — Interrupt cancels the ACP
  turn, Kill terminates the process; they are distinct actions.
- **Prune** becomes an explicit on-demand action: a "Prune registry" button
  in the same action strip runs the §6.5 prune exactly once per click and
  reports `gone N, pruned M` in the status bar. It is never called by the
  poll; it writes only to the local registry, never to a detected process.
- Every state-changing action is an explicit user gesture on a button;
  nothing state-changing happens implicitly on a poll tick.

#### 16.9.4 Simplicity rules

- One selection drives all panes: the selected agent drives its detail
  (§16.9.1); the selected transcript drives the live tail (§16.8).
- Minimal chrome: the action strip holds only Interrupt, Kill and Prune;
  run-level stop/resume/retry stay on the CLI/MCP token path with the existing
  pointer.
- No new widgets beyond the §16.4 allowlist; the detail area is a read-only
  `tk.Text` (same carve-out as the live tail).

### 16.10 Backend stderr diagnostics (v1.10 — normative)

A real ACP backend (Codex app server, Vibe) may write diagnostics to its own
stderr — e.g. `codex_app_server: ... unrecognized configuration settings ...`.
The synthetic `FAKE_ACP_SERVER` fixture never emits stderr, so this class of
message was invisible to the §16.6 suite.

- **Capture.** Whenever the console or GUI spawns or talks to a backend, the
  backend's stderr is captured (pipe drained on a reader thread, or appended to
  the run transcript) — never inherited silently and never lost.
- **Classify.** Each captured line is classified: `error` (ERROR/FATAL), `warn`
  (WARN), `info`. Known-noise patterns (unrecognized/deprecated configuration
  settings) are `warn`, not `error`.
- **Surface.** Diagnostics appear in the run transcript and, for the GUI, in the
  snapshot's `errors`/diagnostics area with their classification; poll purity
  and redaction rules of §16.5/§16.8 apply unchanged.
- **Display format (v1.11).** In the GUI, backend diagnostics render in the
  live-tail pane (§16.8) as the **main information**, newest at the bottom:

  ```text
  11:46:35 <- session/update
  11:46:36 <- ERROR codex_app_server: Codex is ignoring 2 unrecognized configuration settings. ...
  ... truncated ...
  ```

  Each line is `HH:MM:SS <- <classified message>` (local time of capture,
  classification prefix for `error`/`warn`); the pane applies the same cap and
  ASCII `... truncated ...` marker as the transcript tail, and redaction at
  read time.
- **Tests (offline).** Extend `tests/test_agent_control_plane_l5.py` with a
  fake backend whose stderr emits an ERROR line, a WARN "unrecognized
  configuration settings" line, and an INFO line: assert all three are
  captured, classified, and surfaced, that no line is dropped when the pipe
  fills, and that the GUI snapshot exposes them without leaking
  `endpoint`/token values. The real binary remains out of scope (§16.6
  "not verifiable offline"), but its stderr contract is now pinned.

### 16.11 Runs/Threads column reordering + vibe-only backend (v1.11 — normative)

- **Column sorting on every pane.** The v1.8 clickable-heading sort of the main
  agent list (§16.2) is extended to the **Runs tab** and the **Threads tab**:
  every column heading of those Treeviews is clickable and sorts the displayed
  rows (first click ascending, second click on the same heading toggles
  descending; numeric columns sort numerically, others lexicographically
  case-insensitive). Runs tab columns: `id`, `kind`, `created`, `paused`.
  Threads tab columns: `name`, `ok`, `threads`, `error`. Sorting is
  display-only (`tree.move`); it never writes to the registry/store and does
  not change default ordering applied on refresh.
- **Backend scope.** This program never runs Codex or codex-acp: every
  Codex/codex-acp reference in this part (spawn argv, `transcript --external
  codex`, config examples, fixtures) is to be read as **Vibe / vibe-acp**. The
  generic `AcpTransport`/`AcpClient` layer (§9.1) stays; only the configured
  server set changes to the Vibe ACP server. Tests keep the synthetic
  `FAKE_ACP_SERVER` but its fixture label/argv use the vibe naming.
- **Tests (offline).** Extend `tests/test_agent_control_plane_l5.py`: (a) Runs
  tab and Threads tab headings sort ascending/descending exactly like the main
  pane, display-only (no store writes, default order restored on refresh);
  (b) no codex/codex-acp string remains in user-facing GUI text or in the
  configured-server fixtures.

### 16.12 Version embedding (v1.12 — normative)

- **Embedded version.** The console package carries a single source of truth,
  `orchestration/__init__.py: __version__ = "1.11.0"`.
- **CLI.** `python -m orchestration --version` prints the program name and
  `__version__` and exits 0 without touching `.rdv-orchestrator/` state.
- **GUI About.** The monitoring GUI (`agent-monitoring`) exposes an **About**
  entry (Help menu) opening a modal dialog with the application name, the
  embedded `__version__`, and the constructor line
  `Constructor: FPS Mobility and Transports - DBBI`.
- **Tests (offline).** `--version` output contains `__version__`; the About
  text builder is a pure function returning version + constructor (no Tk
  needed in tests).

## 17. Open questions

- Should `agents detect` also correlate Vibe sessions from
  `~/.vibe/logs/session/active/.registry`? (answered for L3: the `unified/`
  layout is the session source; `active/.registry` correlation remains
  deferred — no consumer needed it in L4)
- Transcript rotation: answered for L4 — implemented as §9.5 with gzip
  archives, `0600` preserved, running attempts skipped.
- Should `status` trigger an implicit `agents detect`? (deferred; `detect` is
  explicit to keep `status` read-only)

## 18. Incremental, resumable generation from a spec (v1.6 — normative, implemented in v1.7.0)

When the operator points the console at a specification file (per
[AGENTS.md](../AGENTS.md) "Requests via specification file"), for example:

```text
python -m orchestration create codex "spec/agent-control-plane.spec"
```

generation is **incremental and resumes from existing local state**:

1. **Resume, don't duplicate.** `list` shows the runs already present locally;
   `start RUN_ID` on an existing run resumes the same ACP thread through
   `start_or_resume` — the console never spawns a second thread for the same
   run. Re-issuing `create` for a request that already has a local run reports
   the existing RUN_ID(s) and asks the operator whether to resume or start a
   fresh run (separate gesture, §10.2 style).
2. **Append-only history.** Each step attempt appends a row to `attempts` and
   one transcript file per attempt (§5.1); nothing already recorded is
   rewritten — `retry` adds a new attempt and invalidates downstream results
   without deleting history.
3. **Incremental reads.** `transcript --follow` (§5.2) and the Monitoting GUI live tail
   (§16.8) resume from the last byte offset of the existing transcript; the
   §9.5 rotation archives are the fallback, not a re-read.
4. **Incremental artifacts.** `implement` regenerates only the files the
   approved plan changes; existing local files are the baseline and are never
   deleted or regenerated wholesale.
5. **Local state is the source of truth.** All of the above lives in the
   per-workspace `.rdv-orchestrator/` (state + transcripts), so a later
   session on the same workspace picks up exactly where the previous one
   stopped.

## 19. Dev sandboxes over ACP (v1.7 — normative, implemented in v1.7.0)

A **dev sandbox** is an isolated development environment — a git worktree
under `build/worktrees/<name>/` (the AGENTS.md task-worktree convention) —
in which the console spawns one ACP agent as a **managed** `console-run`
row. Sandboxes let parallel specialist work (the 8-role reviews, task
branches) run side by side without touching the main workspace.

### 19.1 Lifecycle and commands

```
python -m orchestration sandbox create NAME [--base REF]   # git worktree add build/worktrees/NAME REF (default: current HEAD)
python -m orchestration sandbox list [--json]              # sandboxes + managed agent row + linked run
python -m orchestration sandbox run NAME "REQUEST"          # spawn the configured ACP server in the sandbox, register the managed row, start a run
python -m orchestration sandbox stop NAME                   # = agents interrupt on the sandbox's managed row (separate invocation, §9.3)
python -m orchestration sandbox remove NAME [--force]       # interrupt first if needed, then git worktree remove
```

- `sandbox create` validates `NAME` against `[A-Za-z0-9._-]+`, refuses an
  existing path, runs `git worktree add`, and records the sandbox in a new
  `sandboxes` table in the **console workspace's own `Store`** (the registry
  of the workspace the console runs in — never the sandbox's)
  (`name` PK, `path`, `base`, `created`, `agent_id`, `run_id`). The resolved
  path is containment-checked under `build/worktrees/`.
- `sandbox run` spawns the ACP server (default: the seeded `codex app-server
  --stdio` of §9.2) with cwd = the sandbox path and a **minimal allowlisted
  environment** (PATH, HOME, and the ACP-required variables only) — the child
  must not inherit the console's full `os.environ`, which can carry the
  credential env var named in `conn.yaml` (ITSO OBS-1). The agent row is
  written to the **console's own registry** with `workspace` = the sandbox
  path, `managed = 1`, `source = 'console-run'`, plus `run_id`/`attempt_id` —
  one row per sandbox agent. Transcript capture (§5.1) is unchanged and stays
  under the console workspace's `.rdv-orchestrator/transcripts/<run>/...`;
  the sandbox's own `.rdv-orchestrator/` (it has `AGENTS.md`) is not used.
- Identity note (ITSO OBS-4): a sandbox agent runs as the **same OS user** as
  the operator and shares `~/.gitconfig`, home-dir files and the environment
  allowlist above — worktree isolation is **code-tree isolation, not
  credential isolation**. No dedicated git user is required: sandbox commits
  use the shared local git identity plus the standard
  `Generated by Mistral Vibe.` / `Co-Authored-By: Mistral Vibe
  <vibe@mistral.ai>` trailer, exactly like every other agent commit.
- `sandbox list` merges the `sandboxes` table with the live agent rows;
  read-only, deterministic order (created desc).
- `sandbox stop` is exactly `agents interrupt AGENT_ID` (§9.3) resolved
  through the sandbox's `agent_id` — separate CLI invocation as the operator
  confirmation, all §9.3 refusals apply.
- `sandbox remove` refuses unknown names, names not recorded in `sandboxes`,
  paths outside `build/worktrees/`, and sandboxes whose agent still has a
  running turn (interrupt first; `--force` only skips the worktree-dirty
  check, never the running-turn check). Removal is a destructive local
  action: separate invocation = the explicit gesture; only console-created
  worktrees are ever removed, arbitrary paths are rejected. The registry row
  is left for `agents prune` (§6.5). At **removal time** (not only at
  registration) the stored path is re-resolved and containment-checked under
  `build/worktrees/` with symlinks rejected, so a moved directory or a
  symlink planted at `build/worktrees/<name>` cannot redirect the deletion
  (ITSO OBS-2).

### 19.2 Guardrails

- Sandbox agents are `managed = 1` rows, so the whole §10 chain applies:
  control only through ACP `turn/interrupt` on the recorded spawn argv, never
  `os.kill`/signal; `control.py`/`agents.py`/`acp.py`/`transcripts.py` keep
  the no-`signal` static scan. The sandbox's processes are the console's own
  children, so §9.1 cleanup of its own child remains the only kill.
- No network listener, no credentials: the sandbox agent talks ACP over
  stdio only. The sandbox worktree inherits the repo's `.gitignore`, so its
  `.rdv-orchestrator/` and `build/previews/` stay untracked.
- `git worktree` operations are local and reversible (`git worktree remove`);
  `sandbox create/remove` never touch the main workspace's working tree.
- Permissions caveat (ITSO OBS-3): the `0700`/`0600` modes of §9.5 are POSIX
  semantics; on Windows the actual access control is the NTFS ACL and POSIX
  modes are not verifiable — keep the "where the platform supports it"
  wording and never claim POSIX modes in docs for Windows hosts.

### 19.3 UX reuse (no new surface)

- Monitoting GUI: sandbox agents appear in the agent list with their `workspace`
  (sandbox path) in the detail area of §16.9.1; selecting one shows the
  §16.9.1 subtree, and its run transcript is tail-able via §16.8 / §5.2
  `--follow`. Interrupt (§16.3) and Prune (§16.9.3) work unchanged.
- CLI: `transcript RUN_ID STEP`, `agents list/detect/prune`, `agents
  interrupt` all work unchanged on sandbox runs.

### 19.4 Tests (offline, synthetic fixtures only)

- `NAME` validation and path containment under `build/worktrees/`; refusal
  to create over an existing path; `sandboxes` table row on create.
- `sandbox run` registers a `managed` `console-run` row with `workspace` =
  sandbox path and captures the §5.1 transcript under the console's
  `.rdv-orchestrator/transcripts/`.
- `sandbox stop` delegates to the §9.3 interrupt with every refusal class.
- `sandbox remove` refuses unknown/foreign paths and running-turn sandboxes;
  `--force` still refuses a running turn; a removed sandbox's row is pruned
  by §6.5; a symlink planted at the registered path makes removal refuse
  (ITSO OBS-2).
- `sandbox run` spawns the fake ACP server with a sentinel env var set in the
  parent; the fixture records the child's environment and the test asserts it
  contains only the allowlisted minimal env (ITSO OBS-1).
- `git` is invoked through a thin injectable seam (like the process scan), so
  tests never run real `git worktree` commands.

---

## Part B — rdv1: CDC_view → Raw Data Vault 2.1 mapping generator (former spec/rdv1.spec, v2.1)


| Key         | Value                                    |
|-------------|------------------------------------------|
| Version     | 2.2.1                                    |
| Date        | 2026-12-04                               |
| Status      | To be validated; v1.1 hardens §5/§12/§13/§14 per the ITSO read-only review (approve-with-changes, findings F1–F7, no blocking finding) |
| Deliverable | Python console application `rdvgen`      |

---

## 1. Goal

Build a console application that:

1. acquires the metadata of a source Oracle schema (the `CDC_view` layer: views unifying active and history tables extracted by GoldenGate);
2. lets the user select, via the console and/or a file, the tables/views to process;
3. proposes, through a **suggestion algorithm**, the target Data Vault 2.1 model (hubs, links, satellites…); the user accepts or corrects these proposals in the console;
4. persists **all choices** in a configuration file that can be edited by hand;
5. generates from that file:
   - the **SQL DDL** of the RDV schema;
   - the **SQL load scripts** (initial load + micro-batch);
   - the **Oracle Data Transforms (ODT) Python scripts** creating data entities, data flows and workflows;
6. can **execute the ODT scripts directly** against the ODT instance.

## 2. Scope

### In scope

- Source: Oracle Database, a `CDC_view` schema (views without PK/FK).
- Target: an Oracle RDV schema (plus an optional Business Vault schema for PIT/Bridge, see §12).
- DV 2.1 objects: Hub, Link, Satellite, Multi-active Satellite, Effectivity Satellite, Record-tracking Satellite, PIT, Bridge.
- Initial load and incremental micro-batches.

### Out of scope (rdv1)

- Business Vault beyond PIT/Bridge (business rules, computed satellites).
- Information marts.
- Graphical / web interface.
- Non-Oracle sources.

## 3. Glossary

| Term | Definition |
|------|------------|
| BK | Business key: business identifier of an entity. |
| HK | Hash key: hash of the (normalized) BK, primary key of the hub. |
| HASHDIFF | Hash of a satellite's descriptive attributes, used to detect changes. |
| LOAD_DTS | Load timestamp into the RDV. |
| RECORD_SOURCE | Source identifier (e.g. `CDC_VIEW.CUSTOMER_V`). |
| Sub-sequence | Column distinguishing several active rows for the same BK (multi-active). |
| Ghost record | "Zero" row (HK = zeros) in hubs/satellites used for PIT joins. |

## 4. Technical stack

- Python ≥ 3.11, packaged with `pyproject.toml`, entry point `rdvgen`.
- Intended libraries:
  - `oracledb` (thin mode): data dictionary reads;
  - `typer`: CLI commands;
  - `questionary` (or `InquirerPy`): interactive selection and validation;
  - `rich`: tables / score display;
  - `pydantic`: configuration file validation;
  - `ruamel.yaml`: YAML read/write **preserving comments and ordering** (manual editing);
  - `jinja2`: SQL and Python generation templates;
  - Oracle Data Transforms Python API: mapping generation and deployment.
- Tests: `pytest`, no database required (metadata fixtures).

## 5. CLI commands

```
rdvgen discover   --conn conn.yaml --schema CDC_VIEW [--profile]   → metadata/<schema>.json
rdvgen select     [--file selection.yaml] [--interactive]          → updates rdv_model.yaml (selected tables)
rdvgen suggest    [--interactive] [--table T ...]                  → DV proposals + validation → rdv_model.yaml
rdvgen validate                                                    → consistency check of rdv_model.yaml
rdvgen generate   [--target ddl|load|odt|all] [--out out/]         → generated files
rdvgen deploy     [--dry-run]                                      → runs the ODT scripts against the ODT instance
rdvgen diff                                                        → gap between current metadata and the model
rdvgen gui        [--port 8734]                                    → loopback-only web front-end
```

All commands are **idempotent** and **deterministic** (same input → same output, stable ordering).

### 5.1 Global options (v2.3 — normative)

- `--version` prints `rdvgen <__version__>` and exits 0 (§20).
- `--verbose` / `--no-verbose` is accepted **both before and after the
  subcommand** (`rdvgen --verbose discover ...` and
  `rdvgen discover ... --verbose` are equivalent); the per-command flag wins
  over the global one. Verbose raises the console log level to DEBUG.
- `-h` and `--help` are both accepted, at the top level and on every
  subcommand (`context_settings={"help_option_names": ["-h", "--help"]}`).
- The `rdvgen` console script must resolve to the working tree (editable
  install, `pip install -e .`); a stale site-packages copy shadows the source.
- With `--verbose`, discovery logs at DEBUG level: the connection identity
  (dsn, user, password_env name — never the password), the configured
  `active_tables` keys, the objects visible in the schema, the visible views
  when an `active_tables` key is missing, and the raw `oracledb.Error` on
  connection/query failure.

- `--conn` is resolved relative to the workspace and containment-checked:
  absolute paths and `..` escaping the workspace are refused (exit ≠ 0), so
  agent-driven runs cannot point the application at an arbitrary credentials
  file. Database-backed commands are executed only in an approved test
  environment, through these application entry points (see
  [AGENTS.md](../AGENTS.md) "Verification").

An RDV workflow can be run through the [workflow console](../README.md#workflow-console). The
console invokes supported `rdvgen` commands as individually named steps, uses their exit status,
and stops between steps. Application entry points own transaction boundaries, connection settings,
and durable load checkpoints. When exposing load commands to the console, use a successful exit
only once the command's effects and checkpoint are durable. A run that lost its worker or a step
that reported an error requires operator inspection before retry.

## 6. Metadata acquisition (`discover`)

Queries on the Oracle data dictionary (`ALL_*`, no DBA privilege required):

| Information | Source |
|-------------|--------|
| Views/tables, comments | `ALL_VIEWS`, `ALL_TABLES`, `ALL_TAB_COMMENTS` |
| Columns, types, nullability, order, comments | `ALL_TAB_COLUMNS`, `ALL_COL_COMMENTS` |
| View → base table lineage | `ALL_DEPENDENCIES` (recursive) |
| Base table constraints (PK, UK, FK) | `ALL_CONSTRAINTS`, `ALL_CONS_COLUMNS` |
| Base table unique indexes | `ALL_INDEXES`, `ALL_IND_COLUMNS` |
| Row counts | `ALL_TABLES.NUM_ROWS` (statistics) |

`--profile` option (opt-in, expensive): for candidate columns, computes `COUNT(DISTINCT)`, null ratio and uniqueness of column combinations, with configurable sampling (`SAMPLE`).

The result is a versionable JSON snapshot (`metadata/<schema>.json`); subsequent commands work offline from this snapshot.

### 6.1 Table discovery (v2.2 — normative)

In addition to views, `discover` snapshots the **tables** of the source schema as
first-class objects: name, comments, columns, constraints (PK, UK, FK), unique
indexes and row counts are captured exactly as for views, and each object in the
snapshot carries a `kind` field (`VIEW` or `TABLE`).

- The snapshot lists tables and views in one stable, sorted ordering; `select`
  can filter and select either kind (`--kind view|table|all`, default `all`).
- `source.active_tables` in `conn.yaml` may reference a **table** as well as a
  view; the key must match an object of the corresponding kind present in the
  schema, otherwise `discover` fails with the existing "unavailable in schema"
  error naming the offending key.
- **v2.3 amendment — source objects, not only views.** The `active_tables`
  list is simply the list of **CDC source objects**: a view *or* a table, the
  distinction is irrelevant for discovery. A view gets the lineage walk and
  transposed constraints; a table is its own active source — no lineage walk,
  and its **native constraints and unique indexes** are used as-is, which lets
  `suggest` infer business-key candidates directly from the table (decision
  D-O). The `kind` of each entry drives the behavior, never the list name.
- **v2.3 amendment — the configured list is authoritative.** When the active
  table configured for a view is outside that view's *visible* base-table
  lineage (e.g. the lineage walk is partial because of grants), `discover`
  does **not** fail: it logs a WARNING and uses the configured table as-is.
  The "unavailable in schema" error remains only for keys that match no object
  of the schema at all.

## 7. Table selection (`select`)

- **Console**: filterable multi-select list (pattern search), showing name, column count, row count, status (new / already modeled / changed).
- **File** `selection.yaml`:

```yaml
include:
  - CUSTOMER_V
  - "ORDER_*"        # glob patterns
exclude:
  - "*_TMP_V"
```

- Both modes can be combined: the file pre-selects, the console adjusts.
- The selection is persisted in `rdv_model.yaml` (`tables[].selected`).

## 8. Configuration file `rdv_model.yaml`

Single source of truth for generation. Editable by hand; checked by `rdvgen validate`.

```yaml
version: 1
source:
  schema: CDC_VIEW
  record_source_pattern: "CDC_VIEW.{table}"
target:
  rdv_schema: RDV
  bv_schema: BV                  # PIT / Bridge
conventions:
  hash_algorithm: SHA256         # MD5 | SHA1 | SHA256
  bk_delimiter: "||"
  null_replacement: "^^"
  normalize: [TRIM, UPPER]
  prefixes: {hub: HUB_, link: LNK_, sat: SAT_, msat: MSAT_, esat: ESAT_, rtsat: RTS_, pit: PIT_, bridge: BRG_}
cdc:                             # technical columns of the CDC_view
  change_ts_column: CDC_TS
  operation_column: CDC_OP       # I / U / D
  delete_values: [D]
  excluded_from_hashdiff: [CDC_TS, CDC_OP, CDC_SCN]

tables:
  - name: CUSTOMER_V
    selected: true
    origin: user                 # suggested | user  (user = never overwritten by a new suggestion)
    confidence: 0.92
    hubs:
      - name: HUB_CUSTOMER
        business_key: [CUSTOMER_NO]
    links: []
    satellites:
      - name: SAT_CUSTOMER_CDC
        parent: HUB_CUSTOMER
        type: standard           # standard | multi_active | effectivity | record_tracking
        columns: [FIRST_NAME, LAST_NAME, BIRTH_DATE, EMAIL]

  - name: ORDER_LINE_V
    selected: true
    origin: suggested
    confidence: 0.71
    hubs: []
    links:
      - name: LNK_ORDER_PRODUCT
        hubs:
          - {hub: HUB_ORDER,   columns: [ORDER_NO]}
          - {hub: HUB_PRODUCT, columns: [PRODUCT_CODE]}
    satellites:
      - name: MSAT_ORDER_PRODUCT_LINE
        parent: LNK_ORDER_PRODUCT
        type: multi_active
        subsequence: [LINE_NO]
        columns: [QUANTITY, UNIT_PRICE]
      - name: ESAT_ORDER_PRODUCT
        parent: LNK_ORDER_PRODUCT
        type: effectivity

pits:
  - name: PIT_CUSTOMER
    hub: HUB_CUSTOMER
    satellites: [SAT_CUSTOMER_CDC]
    snapshot: daily
bridges: []
```

Rules:

- A hub can be fed by several tables (same hub name, BK with the same semantics); `validate` checks BK type/length consistency.
- Any manual change switches the entry to `origin: user` (or the user sets it explicitly).
- Re-running `suggest` **never modifies** an `origin: user` entry; it reports drift (new columns, removed columns) through `rdvgen diff`.

## 9. Suggestion algorithm (`suggest`)

Since the views have no PK or FK, the algorithm combines several signals and assigns a **confidence score** to each proposal.

### 9.1 Transposing base table constraints

1. Resolve view → base table lineage via `ALL_DEPENDENCIES`.
2. Match view columns to base table columns by **name + type** (parsing the view SQL text is not required in rdv1; possible improvement).
3. Transpose base table PK, UK and FK onto the matching view columns.
4. For a view unifying an active and a history table, keep the constraints of the **active** table.

### 9.2 Business key candidates (per view)

Cumulative score (configurable weights):

| Signal | Indicative weight |
|--------|-------------------|
| Transposed base table PK | +0.50 |
| Transposed UK / unique index | +0.35 |
| Name matching a pattern (`*_NO`, `*_NR`, `*_CODE`, `*_KEY`, `*_ID`, `ID`) | +0.15 |
| NOT NULL column | +0.05 |
| Uniqueness confirmed by profiling (if `--profile`) | +0.30 |
| CDC technical column / known technical surrogate (internal `*_SEQ`, `ROWID`…) | −0.50 |

The proposed BK is the highest-scoring combination; alternatives are displayed.

### 9.3 View classification

| Detected case | Proposal |
|---------------|----------|
| Own BK + descriptive attributes | Hub + standard Satellite |
| BK made only of FKs, few or no attributes | Link (+ Effectivity sat); link satellite if attributes |
| FK to another entity inside an "entity" view | Link between both hubs + Effectivity sat |
| BK not unique, but BK + a `LINE_NO`, `SEQ`, `TYPE`, `RANK`-like column unique | Multi-active satellite (proposed sub-sequence) |
| Small code/label table (≤ row threshold, 2–4 columns) | Hub + sat (option: non-historized reference table, to confirm) |
| View with CDC deletes (`operation_column` ∈ `delete_values`) | Record-tracking satellite on the hub/link |
| Hub with ≥ 2 satellites | PIT proposed |
| Frequently traversed link chain (≥ 2 consecutive links) | Bridge proposed (low score, disabled by default) |

### 9.4 Detecting links without transposable FK

When no FK is available: a column of view A whose name and type match the BK of an already identified hub (e.g. `CUSTOMER_NO` in `ORDER_V` ↔ BK of `HUB_CUSTOMER`) is proposed as a link, with a reduced score (≈ 0.4–0.6).

### 9.5 Satellites

- Default: **one satellite per source view and per parent** (hub or link).
- Columns: all columns that are not BK, not FKs used for a link, and not in `cdc.excluded_from_hashdiff`.
- Optional split proposal: sensitive columns (PII detected by name/comment: `EMAIL`, `PHONE`, `NISS`, `IBAN`, `BIRTH*`…) moved to a separate satellite.

### 9.6 Processing order

1. Identify all BKs/hubs (across all selected views).
2. Then links (which reference hubs).
3. Then satellites, effectivity, record-tracking.
4. Then PIT / Bridge.

### 9.7 Interactive validation

For each view, the console shows the proposal (`rich` table with scores) and offers:
`Accept` / `Edit BK` / `Edit classification` / `Edit satellites` / `Skip view` / `Postpone`.
Each decision is written immediately to `rdv_model.yaml` (resumable after interruption).

## 10. Data Vault 2.1 generation rules

### 10.1 Hash keys and hashdiff

- `HK = STANDARD_HASH(<normalized bk>, '<algo>')`; normalization: `UPPER(TRIM(NVL(TO_CHAR(col), null_replacement)))`, columns concatenated with `bk_delimiter` in declared order.
- Link HK: hash of the concatenation of the hubs' normalized BKs, in declared order.
- `HASHDIFF`: same normalization over the satellite columns, in declared order.
- Types: `RAW(32)` for SHA256, `RAW(20)` SHA1, `RAW(16)` MD5.

### 10.2 Technical columns

| Object | Columns |
|--------|---------|
| Hub | `HK_<hub>`, BK…, `LOAD_DTS`, `RECORD_SOURCE` |
| Link | `HK_<link>`, `HK_<hub>`…, `LOAD_DTS`, `RECORD_SOURCE` |
| Satellite | `HK_<parent>`, `LOAD_DTS`, `HASHDIFF`, attributes…, `RECORD_SOURCE` |
| Multi-active sat | + sub-sequence columns in the PK |
| Effectivity sat | `HK_<link>`, `LOAD_DTS`, `START_DTS`, `END_DTS`, `IS_ACTIVE`, `RECORD_SOURCE` |
| Record-tracking sat | `HK_<parent>`, `LOAD_DTS`, `IS_DELETED`, `RECORD_SOURCE` |
| PIT | `HK_<hub>`, `SNAPSHOT_DTS`, (`HK_<sat>`, `LOAD_DTS_<sat>`) per satellite |
| Bridge | `SNAPSHOT_DTS`, HK of each hub/link in the chain |

- Satellites are **insert-only** (no physical `END_DTS`; can be derived in a view).
- Ghost records inserted at creation (HK = zeros, `LOAD_DTS = 1900-01-01`).

### 10.3 Load patterns

| Object | Pattern |
|--------|---------|
| Hub | Insert missing HKs (distinct over the batch). |
| Link | Insert missing link HKs. |
| Satellite | Insert when `HASHDIFF` ≠ latest known `HASHDIFF` for the HK (compared within the batch delta, ordered by `change_ts_column`). |
| Multi-active sat | Insert the full set of rows for the HK when the set (HK + sub-sequence + hashdiff) changed. |
| Effectivity sat | Open/close according to appearance/disappearance of the relationship for the driving key. |
| Record-tracking sat | Insert `IS_DELETED = 'Y'` on a CDC delete operation, `'N'` on reappearance. |
| PIT / Bridge | Rebuilt for the batch `SNAPSHOT_DTS` (snapshot dates table). |

### 10.4 Initial load and micro-batch

- Control table `RDV.RDV_LOAD_CONTROL` (object, last processed `change_ts`, status, timestamps, row count).
- **Initial load**: processes the whole view (history included), ordered by `change_ts_column`.
- **Micro-batch**: `change_ts_column > watermark` (with configurable overlap for safety; idempotency is guaranteed by the insert-only patterns).
- Execution order: hubs → links → satellites → effectivity/record-tracking → PIT/Bridge.

## 11. Generated deliverables (`generate`)

```
out/
  ddl/
    00_control.sql
    10_hubs.sql
    20_links.sql
    30_satellites.sql
    40_pit_bridge.sql
  load/
    <object>.sql              # parameterized MERGE/INSERT (init + delta)
    run_batch.sql             # reference SQL orchestration
  odt/
    entities.py               # import/creation of source and target data entities
    dataflows/<object>.py     # one data flow per RDV object
    workflow.py               # ordered workflow (hubs → links → sats → PIT/Bridge)
    deploy.py                 # entry point run by `rdvgen deploy`
  manifest.json               # object list, source model hash, rdvgen version
```

- Generated files carry a header: "generated by rdvgen — do not edit", with the hash of `rdv_model.yaml`.
- The SQL in `load/` and the ODT data flow logic implement **the same rules** (§10); the SQL also serves as the test reference.

## 12. ODT deployment (`deploy`)

- Runs `out/odt/deploy.py` with the ODT Python API: creates/updates referenced connections, data entities, data flows, workflow.
- `--dry-run`: lists the objects that would be created/modified, without any write call.
- ODT credentials: `odt.url`/`user`/`password_env` are read from `conn.yaml`
  at runtime only; prefer referencing an existing ODT connection by name over
  creating one; generated `out/` artifacts and `manifest.json` (object list,
  model hash, rdvgen version) never contain credentials; `--dry-run` output
  contains no credentials.
- Update behaviour: an existing object with the same name is replaced only if it carries the rdvgen marker; otherwise stop with an error.
- PIT/Bridge: deployed into `target.bv_schema` (Business Vault), per DV 2.1 convention.

## 13. Connections and secrets

`conn.yaml` (not versioned, added to `.gitignore`):

```yaml
source:
  dsn: host:1521/service
  user: RDVGEN_READ
  password_env: RDVGEN_SRC_PWD
odt:
  url: https://<instance>
  user: ...
  password_env: RDVGEN_ODT_PWD
```

No password in files; only through environment variables.

- File permissions: `conn.yaml` must be `0600` (POSIX) or an equivalent
  restrictive ACL; a group/world-readable file triggers a load-time warning
  or refusal.
- Fail closed on secrets: a missing or empty `password_env` variable exits
  non-zero without prompting; the error message and the logs never contain
  the variable's value, and user-facing output does not echo it either.
- The file is read at runtime by the application only; agents never read,
  handle, or transmit its contents (see [AGENTS.md](../AGENTS.md)
  "Verification"). Generated artifacts under `out/` stay versionable and must
  never contain credentials (no dsn/url/user/password keys); a snapshot test
  asserts this.

## 14. Non-functional requirements

- Read-only on the source (no DDL/DML on `CDC_VIEW`).
- Deterministic generation (stable sorting, no timestamp in content except the header).
- Logging (`--verbose`, `rdvgen.log` file): logs and console output never
  contain passwords, environment-variable values, DSNs, or raw driver error
  text (Oracle errors surface as the error code only); `rdvgen.log` is
  created `0600` where the platform supports it.
- Code, messages, documentation and generated artifacts in English.
- Test coverage of the suggestion algorithm and generators (output snapshots).

## 15. Acceptance criteria

1. `discover` produces a complete JSON snapshot of a test schema (columns, lineage, transposed constraints).
2. `select` works with console only, file only, and combined.
3. `suggest` proposes hubs/links/sats/MA/effectivity/record-tracking/PIT with scores; choices are persisted; re-running it modifies no `origin: user` entry.
4. A manual edit of `rdv_model.yaml` (comments included) is preserved after `suggest`.
5. `validate` detects: inconsistent BKs across sources of the same hub, non-existent columns, unknown parent, duplicate names.
6. `generate` produces DDL, load SQL and executable ODT scripts; the DDL runs without error on an empty schema.
7. Initial load then micro-batch on a test dataset yield a compliant RDV (no duplicates, correct history, idempotent re-run).
8. `deploy --dry-run` then `deploy` create the expected ODT objects.

## 16. Proposed increments

| Increment | Content |
|-----------|---------|
| L1 | CLI skeleton, `discover`, JSON snapshot, `select` |
| L2 | `rdv_model.yaml` (pydantic schema, ruamel), `suggest` (hubs/links/sats) + interactive validation, `validate` |
| L3 | `generate ddl` + `generate load` (SQL), control table, init/micro-batch |
| L4 | Multi-active, effectivity, record-tracking |
| L5 | `generate odt` + `deploy` |
| L6 | PIT / Bridge, `diff` |

## 17. Open points / assumptions

| # | Point | Working assumption |
|---|-------|--------------------|
| 1 | Exact names of the `CDC_view` technical columns (timestamp, operation, SCN) | Configurable in `cdc:`; sample values above |
| 2 | Hash algorithm mandated by the DWH | SHA256 |
| 3 | Exact version and capabilities of the ODT Python API (full data flow and workflow creation) | To be verified in L5; fallback: generated SQL executed through an ODT "SQL" data flow or a procedure |
| 4 | Micro-batch frequency and scheduler | Scheduled ODT workflow |
| 5 | Reference tables: hub+sat or non-historized reference table | Hub + sat by default |
| 6 | Existing DWH naming conventions | Prefixes from §8, configurable |
| 7 | BV schema for PIT/Bridge: existing or to be created | `BV`, created by the generated DDL |

Resolved-assumption annotations (v2.2.1): #2 SHA256, #5 hub+sat reference default,
#6 §8 prefixes and #7 `BV` are resolved as stated; #1 is resolved by the configurable
`cdc:` block (§8); #3 is resolved for the generated-SQL path (ODT API deployment is
covered by `deploy --dry-run` offline evidence only — §15.6–§15.8 remain Blocked, no
approved test environment); #4 is resolved as a scheduled ODT workflow.


## 18 password_env handling (rewritten per decision D-A)

§13 fail-closed governs: a missing or empty `password_env` variable exits non-zero
without prompting, and neither logs nor user-facing output ever echo its value.
An interactive prompt for the password is allowed **only** on an explicit
interactive TTY flag; it is never offered in console-driven (non-TTY) runs.

## 19 GenDatavault GUI (deferred per decision D-B)

Deferred and out of scope for v2.2.1: a graphical front-end for rdvgen contradicts
§2 ("Graphical / web interface" out of scope, except the loopback-only `rdvgen gui`
of §5). To be re-proposed in its own spec if still wanted.

## 20 Version embedding (v2.3 — normative)

- **Embedded version.** The spec header `Version` (top table, e.g. `v2.2.1`)
  is the **single source of truth** for the release version; the generated
  `rdvgen/__init__.py: __version__` mirrors it exactly (a test asserts the
  equality). `deliver --release` takes no argument and reads this header.
- **CLI.** `python -m rdvgen --version` prints the program name and
  `__version__` and exits 0 without running any command.
- **GUI About.** The loopback web GUI (`rdvgen/gui.py`) exposes an `/about`
  page (linked in the nav bar) showing the application name, the embedded
  `__version__`, and the constructor line
  `Constructor: FPS Mobility and Transports - DBBI`.
- **Tests (offline).** `--version` output contains `__version__`; the `/about`
  handler renders version + constructor without a live workspace.


## 20