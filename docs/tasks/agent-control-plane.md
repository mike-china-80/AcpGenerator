# Agent control plane (L1-L5)

Specification history: this note predates the merge of the two specification
files into spec/acpgen.spec; section numbers are qualified by part where the
mapping is known.

Implementation of [spec/acpgen.spec (Part A)](../../spec/acpgen.spec)
(spec v1.4): ACP transcript capture with a transcript explorer, read-only
detection of running agent processes with a local registry, a stdlib-only MCP
server, external transcript readers, the L4 layer (generic ACP client, server
discovery, managed-agent interrupt, two-phase MCP tokens, transcript rotation),
and the L5 local desktop monitoring GUI. Every increment was reviewed read-only
by all eight roles (analyst, architect, dba_dwh_specialist, itso, developer,
tester, documentalist, designer) before implementation; their required changes
are incorporated in spec v1.1-v1.4.

## Changes

- `orchestration/transcripts.py` (new, L1a; rotation in L4e): per-attempt JSONL
  capture
  (`.acp-orchestrator/transcripts/<run>/<step>/<attempt>.jsonl`) with a flat
  `{ts, seq, dir, ...message}` envelope, recursive redaction of secret-looking
  keys, `0600` files where supported, path-component validation with a
  containment check, and a plain-ASCII pretty renderer
  (`PROMPT`/`AGENT`/`TOOL`/`ERROR`/`STATUS` labels, `->`/`<-` markers).
  L4e adds `rotate_transcripts` (crash-safe gzip archives `.jsonl[.N].gz`,
  never overwriting, running attempts skipped, `--dry-run`) and a
  `read_transcript` fallback to the newest archive.
- `orchestration/acp.py` (new, L4a): generic ACP client. `AcpTransport` spawns
  the server over stdio and taps the raw line before `json.loads` (reader
  thread + queue; close order stdin, wait, kill own child, join, drain).
  `AcpClient` adds id-correlated `request`/`submit`/`receive`, notifications,
  a default `-32601` handler for server-to-client requests, and an
  `allowed_methods` allowlist that raises before anything is sent (the
  `initialized` notification is always permitted).
- `orchestration/backends.py`: the `Codex` client delegates to `acp.py` (public
  API unchanged) and takes an optional transcript writer; capture is
  best-effort and never fails the turn.
- `orchestration/control.py` (new, L4c): `interrupt(store, agent_id)` —
  managed-only gate, refusal of masked commands, pid re-verification against a
  live scan (kind + masked-cmdline equality), structured spawn argv from the
  `agents.endpoint` column, then only `initialize` + `turn/interrupt` on an
  allowlisted session. Never signals a process (static test).
- `orchestration/agents.py` (new, L1b; discovery in L4b; prune in v1.4): ordered
  signature table, pure parsers (`parse_ps_w`, `parse_cim_json`, `/proc`
  iteration), live scan (`iter_processes`, PowerShell CIM on Windows with
  `ps -W` fallback), registry upserts through `Store.write()`, `list_agents`
  as a pure read, `prune_agents` (explicit gone/prune cleanup, §6.5), the
  `require_managed` guardrail seam, argv masking of secret-looking flags,
  `load_servers`/`discover_agents`/`heartbeat_managed` (server config from
  `.acp-orchestrator/acp-servers.json` 0600 plus `--command NAME=ARGV`
  overrides parsed by the backslash-safe `split_argv`). The module never
  imports `signal` or calls `os.kill` (static test).
- `orchestration/state.py`: `agents` table (`pid` natural key, `run_id`/
  `attempt_id` linkage, `managed`/`source`, `endpoint` spawn argv),
  `tokens` table (id = sha256 of the token, action/step/acknowledged/expiry/
  used) with atomic `issue_token`/`consume_token`, `busy_timeout`,
  worker-agent registration (one `console-run` row per run, pid cleared on
  exit), `running_attempt_ids`, `prune_dead_agents`, and `0700`/`0600`
  hardening of the state directory and files.
- `orchestration/monitor.py` (new, L5): headless `MonitorModel` for the GUI.
  One serial worker thread owns the single `Store` (sqlite thread affinity);
  `snapshot()` is a lock-guarded deep-copied dict that never raises and keeps
  the last good snapshot plus `error` fields; the poll is read-only
  (`list_agents`, runs, pure-read status, transcript); `discover` and
  `interrupt` run on demand through the same worker; snapshots never expose
  `endpoint` or token values and carry an `interruptible` flag per row.
- `orchestration/gui.py` (new, L5): thin tkinter view (imports only tkinter +
  `monitor`, static layering test): agent Treeview updated in place (selection
  preserved), Threads/Runs/Transcript tabs rendering through the shared
  `views.py` renderers, status bar, Interrupt button enabled only for
  interruptible rows behind a modal `default="no"` `askyesno` dialog, F5/Ctrl+I
  bindings, min size 1024x640, TkFixedFont transcript pane. No display or no
  tkinter -> `Error: …` exit 1, no traceback.
- `orchestration/__main__.py`: new commands `transcript` (run mode L1, external
  mode L3), `agents detect|list|prune` (L1/v1.4), `agents discover|interrupt`
  (L4), `issue-token` (L4d), `rotate-transcripts` (L4e), `gui [--interval]`
  (L5, dispatched after the `AGENTS.md` guard and before the shared CLI store),
  `mcp` (L2); `execute_step` wires the transcript writer and registers the
  spawned App Server as a managed agent with its spawn argv.
- `orchestration/views.py` (new, L2): text renderers shared by the CLI, the MCP
  server and the GUI (`runs_text`, `status_lines` with `recover=False` for the
  read-only GUI poll, `history_text`, `transcript_text`, `external_text`,
  `detect_text`, `prune_text`, `agents_list_text`, plus L4 `discover_text`/
  `rotate_text`).
- `orchestration/mcp.py` (new, L2; tokens in L4d): stdlib-only stdio MCP server
  (`serve(workspace, stdin, stdout)`). Protocol edges: `-32700` parse error,
  `-32600` invalid request, `-32002` before `initialize`, `-32601` unknown
  method, `-32602` unknown tool / invalid arguments, `-32603` per-message
  isolation, notifications never answered, EOF exit 0, stdout carries only
  protocol frames, one `Store` opened and closed per `tools/call`. Six
  read-only tools; `orchestration_stop`/`resume`/`retry` refuse without a
  valid one-time `token` and apply atomically with one.
- `orchestration/external.py` (new, L3): reader registry for Codex rollouts
  (index-driven, exact `rollout-*-<id>.jsonl` suffix, containment-checked)
  and Vibe `unified/<id>/journal/*.jsonl`; `--thread` validated before any
  filesystem access; undecodable lines skipped; output redacted at read time
  (including `--raw`); home root via `ACP_AGENT_HOME` (shared
  `default_home()` with `agents.known_endpoints`).

## Try it

From the repository root, with the project venv active:

```powershell
.\.venv\Scripts\python.exe -B -m orchestration gui --interval 2
.\.venv\Scripts\python.exe -B -m orchestration agents detect
.\.venv\Scripts\python.exe -B -m orchestration agents list
.\.venv\Scripts\python.exe -B -m orchestration agents prune --json
.\.venv\Scripts\python.exe -B -m orchestration agents discover --json --command "demo=python path\to\any_acp_server.py"
.\.venv\Scripts\python.exe -B -m orchestration create codex "Describe the change"
.\.venv\Scripts\python.exe -B -m orchestration start RUN_ID
.\.venv\Scripts\python.exe -B -m orchestration agents interrupt AGENT_ID   # managed console-run row only
.\.venv\Scripts\python.exe -B -m orchestration transcript RUN_ID plan
.\.venv\Scripts\python.exe -B -m orchestration transcript --external codex --thread THREAD_ID --last 5
.\.venv\Scripts\python.exe -B -m orchestration issue-token RUN_ID stop
.\.venv\Scripts\python.exe -B -m orchestration rotate-transcripts --dry-run
.\.venv\Scripts\python.exe -B -m orchestration mcp    # then speak newline-delimited JSON-RPC 2.0 on stdin
```

Expected: `gui` opens the monitoring window — agent list refreshed every 2 s
(read-only), Threads tab listing the configured ACP servers after "Refresh
threads", Runs tab with the selected run's status, Transcript tab rendering the
same text as the CLI; the Interrupt button is enabled only on managed running
rows and asks for confirmation (default No). `agents detect` lists the running
agent processes of the machine (marked `external`, never signaled); after a
Codex run, the App Server worker appears as a `managed` `console-run` row;
`agents interrupt` refuses unmanaged agents and dead or reused pids;
`issue-token` prints a one-time token that the mutating MCP tools accept exactly
once; `rotate-transcripts --dry-run` reports what would be rotated without
writing.

## Verification

- `.\.venv\Scripts\python.exe -B -m unittest discover -s tests` — 70 tests OK
  (11 pre-existing + L1/L2/L3 + L4 in `tests/test_agent_control_plane*.py` +
  13 L5/prune tests in `tests/test_agent_control_plane_l5.py`; 80 with the
  v1.5 live-tail tests in `tests/test_agent_control_plane_l5_tail.py`, see
  [live-tail.md](live-tail.md)), all offline with
  synthetic fixtures: extended fake App Server, `ps -W`/CIM JSON fixtures,
  guardrail refusals, detection with `os.kill`/`subprocess.Popen` patched to
  raise, a synthetic in-process MCP host, a fixture home via `ACP_AGENT_HOME`,
  the L4 fake ACP server subprocess recording received methods, and for L5 the
  headless `MonitorModel` (snapshot determinism/ordering, deep-copy isolation,
  renderer equality with `views.*`, pure-read poll, snapshot allowlist, thread
  affinity, contention backoff, store-construction failure), the interrupt
  happy path + every refusal, static no-signal/no-socket/no-Tcl-injection scans,
  CLI parse/guard/headless-error paths, and a display-guarded Tk smoke test.
- Live smoke on this machine: `gui --interval 1` opened the window and stayed up
  (clean stop); `agents discover --command fake=...` listed threads from the
  real `codex app-server --stdio` and a fake server; `issue-token` +
  `tools/call orchestration_stop` over piped stdio refused without a token and
  applied with one; `agents prune --json` ran clean in a scratch workspace.

## Known limitations

- Real MCP hosts were not exercised: the server is verified with a synthetic
  in-process JSON-RPC host; newline-delimited framing only, LSP-style
  `Content-Length` hosts are out of scope.
- Captured ACP item shapes are verified against synthetic fixtures only;
  conformance with the real `codex app-server --stdio` schema is an integration
  check outside offline coverage.
- The GUI's real `mainloop`, HiDPI/multi-monitor layout and screen-reader
  behavior are not verifiable offline; the Tk smoke test builds the view and
  never enters `mainloop`. Screen-reader support is explicitly out of scope for
  L5 (uneven tkinter support), recorded in spec §16.4.
- Transcript redaction is pattern-based and best-effort; residual secret shapes
  are documented in the spec (guardrails section).
- Live process detection was exercised on Windows (PowerShell CIM); the POSIX
  `/proc` path is covered by parser fixtures only.
- The registry is per-workspace (`.acp-orchestrator/` under the repo root);
  machine-wide visibility comes from the live scan in `agents detect/list`.
- Vibe `active/.registry` session correlation remains deferred (spec open
  questions); the L3 readers use the `unified/` layout.

For an agreed version, the Documentalist will curate this note into
`docs/releases/vX.Y.Z.md`.

[Orchestration console](../orchestration.md) — [command-line monitoring](../monitoring.md)
