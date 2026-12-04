
# Vibe ACP as the default agent backend (task note)

The orchestration console no longer depends on the Codex CLI: agent runs now
drive **`vibe-acp`** (Mistral Vibe in ACP mode, standard ACP protocol v1 over
stdio) by default, with `codex app-server --stdio` kept as a fallback when
`vibe-acp` is not on `PATH`. Motivation: on this machine the only model
credential is Vibe's (`MISTRAL_API_KEY`, OS keyring), so `codex app-server`
failed with 401 on `wss://api.openai.com/v1/responses`; `vibe-acp` uses the
launching environment's credentials directly.

## Changes

- `orchestration/backends.py`: new `VibeAcp` session layer with the same
  interface as `Codex` — `initialize` (protocolVersion 1), `session/new` (or
  `session/load` to resume a stored session id), `session/set_mode`
  `accept-edits` on the write step, `session/prompt` with streamed
  `agent_message_chunk` updates, `session/cancel` for stop (30 s deadline),
  structured `{"ok", "summary"}` outcome parsed from the final message (with
  last-JSON-object fallback), heartbeat line every `HEARTBEAT_SECONDS` (60 s)
  during silent prompts. `agent_server_command(kind)` / `default_agent_kind()`
  pick `vibe-acp` first, then codex.
- `orchestration/__main__.py`: `execute_step` selects the backend via
  `default_agent_kind()` and runs the generic `agent.start_or_resume/run`
  interface; the stored context id is the ACP session id.
- `orchestration/agents.py`: `agents discover` lists `vibe-acp` as a configured
  server when present.
- `tests/test_agent_control_plane_vibe_acp.py` (new, 7 tests): fake `vibe-acp`
  subprocess (NDJSON JSON-RPC) covering full prompt flow + transcript capture,
  resume via `session/load`, cancel → `stopped`, read-only vs write mode;
  stub-client tests with patched clock for heartbeat and `session/cancel`;
  factory preference tests.
- Docs: `docs/orchestration.md` prerequisites/workflow, `CHANGELOG.md`.

## Verification

- `.\.venv\Scripts\python.exe -B -m unittest discover -s tests` — full suite OK
  (77 tests: 70 previous + 7 new), offline, synthetic fixtures only.
- Protocol probed against the real `vibe-acp` binary (initialize →
  protocolVersion 1, `loadSession: true`; `session/new`, `session/list` OK;
  codex dialect `thread/start` → -32601), which is why the session layer uses
  the standard ACP methods.

## Known limitations

- `session/prompt` has no `outputSchema` in standard ACP, so the structured
  outcome is parsed from the final agent text (pure JSON, or the last JSON
  object embedded in prose).
- Approval prompts from the agent (`session/request_permission`) are refused
  with -32601 by default; the write step avoids them via `accept-edits` mode.
- The spec (`spec/acpgen.spec` Part A, formerly `spec/agent-control-plane.spec`)
  still names the Codex App Server; a spec amendment naming vibe-acp as default
  backend is a follow-up.
