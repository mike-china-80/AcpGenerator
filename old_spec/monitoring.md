# Achat monitoring — human-readable mirror (English)

> Derived from old_spec/monitoring.spec — the .spec file is the single authority;
> this mirror states no rule the .spec does not state.

## What this is

The monitoring programme of the `achat` web-purchase CLI (component v1.16,
Part C of the release authority). Every execution of the `achat` CLI is a
traceable run: persisted state, redacted transcripts, logs, and
inspection/control commands.

## What you can do

- **Watch**: `achat runs list`, `achat status RUN_ID [--watch]`,
  `achat show RUN_ID STEP`, `achat transcript RUN_ID [--raw] [--last N]`.
- **Control** (mutating, token-gated): `achat issue-token RUN_ID
  {stop,resume,retry}` then `achat stop|resume|retry RUN_ID --token …`.
  Without a valid, unused, unexpired token the action is refused.
- **Maintain**: `achat rotate-transcripts [--max-bytes N] [--dry-run]` gzips
  oversized transcripts.
- **GUI**: `achat monitor` — local tkinter window (read-only polling, live
  tail, WCAG 2.2 AA, WSL/SSH-X11/native Windows, modal `default="no"` for the
  only mutating action).
- **MCP**: `achat mcp` — stdio JSON-RPC server, read-only tools
  (`runs_list`, `status`, `show`, `transcript`); mutating tools need a token.

## Safety rules

State lives in the git-ignored `.achat-cli/` (SQLite + JSONL transcripts, `0600`,
redaction by pattern at write time). Monitoring is read-only by default; logs in
`achat.log`; exit `0` on success, `1` with a sanitized `Error: …`.

## Where the rules live

All normative clauses and checks are in [old_spec/monitoring.spec](monitoring.spec).
The orchestrator web component is Part D of
[acpgen_and_monitor.spec](acpgen_and_monitor.spec), a draft not in force; its
readable mirrors are [orchestrator_gui.md](../spec/orchestrator_gui.md) and
[orchestrator_gui.fr.md](../spec/orchestrator_gui.fr.md).
