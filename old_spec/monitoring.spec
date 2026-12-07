# Spec monitoring — monitoring and observability of the `achat` web-purchase CLI

| Key               | Value                                                                 |
|-------------------|-----------------------------------------------------------------------|
| Component version | v1.16 (Part C; independent of the release version, Part A §20 V1)      |
| Date              | 2026-12-04                                                            |
| Deliverable       | Monitoring, control and observability for the `achat` web-purchase CLI |

This document specifies the monitoring programme embedded in the `achat`
web-purchase CLI (`spec/achat-web-cli.spec`). It reuses the patterns of the
project's existing monitoring programme (see [docs/monitoring.md](../docs/monitoring.md))
applied to the executions of the `achat` CLI. It is the single live text of the
`achat` monitoring component; the release authority
(`spec/acpgen_and_monitor.spec`) carries the pointer to it and no copy of it.

## 0. Priority of technical and UX proposals

This document is normative. A proposal from the **Product Designer (UX)** or
from the **Architect** on a client technology or on a UX question (interface,
presentation, accessibility) covered by this document SHALL NOT override a
clause of this document by itself. A proposal enters this text only through the
approval gate of this repository: the specialist states it, the `spec_specialist`
gate reviews the amended blob, and the primary thread approves the change; the
approved wording is then written here, in this file, in the landing that carries
the approval. The amended text becomes the most recent text and therefore the
truth (`AGENTS.md`, "Specification custodianship and the blob pin";
`agents/team_lead.md`, Strict Decision Rules rule 4).

This file holds one live statement of each rule. A proposal that was not
approved changes nothing here, and the retained choices are recorded in the
documentation by the Documentalist.

## 1. Vision

Each execution of the `achat` CLI is a traceable *run*: persisted state,
transcripts of the exchanges with the model, logs, and inspection/control
commands. Monitoring is read-only by default; every mutating action requires a
separate operator confirmation.

## 2. State and storage

- All console state lives in a git-ignored `.achat-cli/` directory at the
  project root: SQLite run state, JSONL transcripts, generated reports.
- Transcripts are stored under `.achat-cli/transcripts/<run>/<step>/<attempt>.jsonl`.
- Transcript writes are best-effort: a capture failure never fails the
  execution.
- Redaction by pattern at write time: `password|token|secret|…` → `***REDACTED***`.
- Permissions `0600` on the transcript files.

## 3. Monitoring subcommands

| Command | Role |
| --- | --- |
| `achat runs list` | Lists every run id with its type, its intention and its creation date. |
| `achat status RUN_ID` | One-shot state of the run and of each step (status, attempt, timestamp). |
| `achat status RUN_ID --watch` | Refreshed every second; use it in a second terminal during a run. |
| `achat show RUN_ID STEP` | History of the attempts of one step: status, timestamps, complete result. |
| `achat transcript RUN_ID [--raw] [--last N]` | Timeline of the run's capture; `--raw` prints the stored redacted JSONL; `--last N` limits the output. |
| `achat stop RUN_ID` | Requests the stop at the next milestone (clean interruption of the LLM agent). |
| `achat resume RUN_ID` | Resumes a stopped run from the first unfinished step. |
| `achat retry RUN_ID STEP` | Runs one step again as a new attempt and invalidates the downstream results. |
| `achat rotate-transcripts [--max-bytes N] [--dry-run]` | Gzips the transcripts that exceed the limit (10 MiB by default) into `.jsonl.N.gz` and truncates the live file; `--dry-run` only reports. |

## 4. Two-phase control tokens

- `achat issue-token RUN_ID {stop,resume,retry} [--etape STEP] [--ttl 300]`
  (the flag keeps its literal spelling): phase 1, prints a single-use token
  whose sha256 is stored.
- The mutating actions (`stop`, `resume`, `retry`) accept the token only if it
  is valid, unused and unexpired.
- Without a token, the mutating actions are refused and point back to the CLI:
  no mutating action is triggered without a separate operator confirmation.

## 5. Logs and exit codes

- `achat.log` file in the working directory (level INFO, DEBUG with
  `--verbose`); the console shows WARNING and above unless `--verbose` is
  given. Git-ignored.
- Exit code `0` on success (durable effects), `1` with a sanitized `ERROR: …`
  message on failure.
- Error messages never contain local paths or credentials.

## 6. Local monitoring GUI (optional)

- `achat monitor [--interval SECONDS]`: local tkinter window (standard library
  only).
- Live list of the runs, status per run, transcript viewer with a live tail
  (`tail -f` equivalent, 1000-line cap, reset on rotation, redaction at read
  time).
- Read-only polling, no network listener, no web interface.
- The only mutating action (interrupting a run managed by the console) sits
  behind a modal confirmation box (`default="no"`).
- WCAG 2.2 AA accessibility target: usable with the keyboard (F5 refreshes,
  Ctrl+I interrupts).
- **Remote execution is mandatory**: the GUI client must be able to run (a)
  under **WSL** (WSLg, `DISPLAY` provided by Windows) and (b) over **SSH with
  X11 forwarding** (`ssh -X` / `ssh -Y`, typically `DISPLAY=localhost:10.0`).
  The client simply uses the `DISPLAY` variable of the environment; it makes no
  assumption of a local display. No embedded X server, no web interface.
- **Native Windows is mandatory**: the GUI client must also run natively on
  Windows (tkinter uses the native Windows display, no `DISPLAY` variable
  required; `SYSTEMROOT`/`SYSTEMDRIVE`/`USERPROFILE`/`APPDATA`/`LOCALAPPDATA`/`COMSPEC`/`PATHEXT`
  are in the sandbox environment allowlist).
- Exit `1` with `Error: …` when tkinter or the display is unavailable
  (`DISPLAY` absent or unreachable under Linux/WSL/SSH, a Windows session with
  no desktop), with no attempt at a network fallback.

## 7. MCP server (optional)

- `achat mcp`: MCP stdio server (JSON-RPC 2.0 newline-delimited, standard
  library only).
- Read-only tools exposed: `runs_list`, `status`, `show`, `transcript`.
- The mutating tools (`stop`/`resume`/`retry`) require a valid two-phase token
  (§4); without a token they are refused with `isError: true` and a pointer back
  to the CLI.

## 8. Tests (no auth, no network)

- Transcript redaction: sensitive patterns replaced by `***REDACTED***`,
  including under `--raw`.
- Permissions `0600` on the transcript files.
- Transcript rotation (gzip plus truncation, `--dry-run`).
- Refusal of the mutating actions without a valid token, and with an expired or
  already-used token.
- Exit codes `0`/`1` and sanitized error messages (no local path, no
  credential).
- Rendering of the monitoring live tail (1000-line cap, reset on rotation).
