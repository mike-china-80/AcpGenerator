
# `create vibe` run kind and `drop RUN_ID` (task note)

## Changes

- `orchestration/__main__.py`: `create vibe "REQUEST"` creates a run whose kind
  selects the `VibeAcp` backend explicitly (kind `codex` selects `Codex`;
  `ACP_AGENT_BACKEND` still overrides via `default_agent_kind()` for other
  kinds). Early guard: `create vibe` fails fast when `vibe-acp` is not on PATH.
  New `drop RUN_ID [--transcripts]` command: deletes the run row, its steps,
  attempts and tokens, and clears agent links; refused while an attempt is
  running; `--transcripts` also removes
  `.acp-orchestrator/transcripts/<run_id>/` (run id validated against
  `SAFE_COMPONENT` first).
- `orchestration/state.py`: `Store.drop_run()` with the running-attempt guard.
- Docs: `docs/orchestration.md`, `README.md`, `docs/monitoring.md` examples now
  use `create vibe` and document `drop`.
- `tests/test_agent_control_plane_vibe_kind.py` (new, 7 tests): parser accepts
  `create vibe` / `drop`; `create vibe` + `start` drives the fake vibe-acp
  subprocess end to end; `create codex` unchanged; drop cascade, unknown-run
  failure, running-attempt refusal.

## Verification

- `.\.venv\Scripts\python.exe -B -m unittest discover -s tests` — 96 tests OK
  (89 previous + 7 new), offline, synthetic fixtures only.

## Known limitations

- `drop` is permanent (no trash); transcripts are kept unless `--transcripts`
  is passed.
- Existing runs created with `create codex` keep the codex kind and will use
  the Codex backend; drop and recreate as `vibe` to switch.
