# Task agent-control-plane-v1.10-v1.11 — Part A v1.10/v1.11 monitoring GUI amendments

Implements the normative v1.10/v1.11 amendments of `spec/rdvgen.spec` Part A
(§16.10 backend stderr diagnostics, §16.11 Runs/Threads sorting + vibe-only
backend) on branch `task/agent-control-plane-v1.10-v1.11`, per the approved
revised plan.

## What changed

- `orchestration/transcripts.py`
  - `classify_stderr(line)`: ERROR/FATAL → `error`, WARN → `warn`, known-noise
    patterns (`unrecognized`/`deprecated`, e.g. unrecognized configuration
    settings) → `warn`, everything else → `info`.
  - `redact_text(text)`: masks secret-looking flag values (`--token=...`,
    `--api-key=...`, …) in raw non-JSON text.
  - `TranscriptWriter.capture_stderr(level, line)`: appends classified stderr
    records (`dir: "stderr"`) to the run transcript, redacted, 0600.
- `orchestration/acp.py` — `AcpTransport` now spawns the backend with
  `stderr=PIPE` and drains it on a dedicated reader thread, so a full pipe can
  never block the backend and no line is lost. Each line is classified, kept in
  `transport.diagnostics`, and appended to the run transcript when one is
  attached.
- `orchestration/monitor.py` — the snapshot gains a `diagnostics` field: stderr
  records read from the tailed transcript are surfaced there (cap 50, newest
  last, re-redacted at read time); the external-source defaults are now `vibe`.
- `orchestration/monitoring_gui.py`
  - §16.10 display format: stderr records render in the live-tail pane as
    `HH:MM:SS <- <classified message>` (prefix `ERROR `/`WARN ` for those
    levels), newest at the bottom, with the same cap/`... truncated ...` marker.
  - §16.11: the Runs tab (`id`, `kind`, `created`, `paused`) and Threads tab
    (`name`, `ok`, `threads`, `error`) headings are clickable sorters via a
    shared `make_sorter` factory — first click ascending, second click toggles
    descending, numeric columns (`pid`, `threads`) sort numerically, others
    lexicographically case-insensitive; display-only (`tree.move`), never a
    store write and never changing refresh order.
  - §16.11: user-facing GUI text is vibe-only (transcript source selector
    defaults to and offers only `vibe`).
- `orchestration/agents.py` — the default configured server set
  (`acp-servers.json`) is the Vibe ACP server only; no codex entry.
- `tests/test_agent_control_plane_l5.py` — new `L5V110V111Test` with a
  vibe-named `FAKE_STDERR_SERVER` emitting an ERROR line, a WARN
  "unrecognized configuration settings" line and an INFO line carrying a
  `--token=` secret: asserts capture/classification/transcription, no dropped
  lines under a 5000-line stderr flood, redacted snapshot diagnostics, sortable
  Runs/Threads headings, and no `codex` string in GUI text or configured
  servers.

## How to try it

```
.\.venv\Scripts\python.exe -m unittest discover -s tests   # offline, green
.\.venv\Scripts\python.exe -m orchestration agent-monitoring
```

In the GUI, click any Runs/Threads column heading to sort (click again to
reverse); backend stderr lines appear in the live-tail pane as
`HH:MM:SS <- ERROR ...` style diagnostics.

## Verification

- `python -m unittest discover` in `tests/`: 179 tests, OK (2 display-dependent
  skips), including the five new v1.10/v1.11 tests.

## Known limitations

- The real `vibe-acp` binary remains out of scope for offline tests; its stderr
  contract (capture/classify/surface, no drops, redaction) is pinned by the
  synthetic fixture.
