
# Git and ACP best practices (task note)

Codifies the development best practices discussed with the user before the next
run: git branch/push/merge/version rules and ACP run practices. Reference page:
[docs/git-acp-practices.md](../git-acp-practices.md); binding summary in
[AGENTS.md](../../AGENTS.md) ("Git hygiene and long-run practices").

## Changes

- `orchestration/backends.py`: long turns now print a heartbeat line
  (`turn <id>: still running (Ns elapsed)`) every `HEARTBEAT_SECONDS` (60 s) on
  stdout, so a client with a no-output timeout (~12 min, the 720 s
  `JsonRpcException` seen in the IDE) does not cut the connection mid-turn.
  Interrupt handling (`turn/interrupt` + 30 s deadline) is unchanged.
- `AGENTS.md`: new section "Git hygiene and long-run practices" — push task
  branches early/often, no force-push on shared branches, `master` integrated
  with `--no-ff` merge commits (visible merge nodes in the graph; fast-forward
  made IDE logs look like unmerged parallel lanes), no automatic deletion of
  merged task branches, version branches `vX.Y.Z` pushed to `origin` (branch +
  tag) once authorized so they persist remotely, and the heartbeat rule for
  long turns.
- `docs/git-acp-practices.md` (new): full reference — git workflow table
  (task branch from `origin/master`, remote branch when sharing, protected
  `--no-ff`-merged `master`, explicit-only cleanup, version branches + tags on
  the remote with hotfix flow) and ACP practices (stdio transport + allowlist,
  session resume via recorded thread/turn ids, heartbeat against no-output
  timeouts, cancellation via `turn/interrupt`, `approvalPolicy: "never"`,
  redacted per-attempt transcripts, structured `{"ok", "summary"}` outcome).
- `docs/README.md`: index entry. `CHANGELOG.md`: Unreleased entries.
- `tests/test_agent_control_plane_heartbeat.py` (new): stub-client tests with a
  patched clock — a silent 12 s turn emits heartbeats at 5 s and 10 s then
  completes; the interrupt path still submits `turn/interrupt` and maps to
  `stopped`.

## Verification

- `.\.venv\Scripts\python.exe -B -m unittest discover -s tests` — full suite OK
  (72 tests: 70 previous + 2 heartbeat), offline, synthetic fixtures only.

## Known limitations

- The heartbeat keeps the *console* output alive; a GUI/IDE client that measures
  inactivity differently may still need its own keepalive — the 60 s cadence is
  the contract, tunable via `HEARTBEAT_SECONDS`.
- Version-branch pushing to `origin` still requires explicit user authorization
  per release, per AGENTS.md.
