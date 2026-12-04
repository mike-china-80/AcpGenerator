
# Git and ACP best practices

Reference for how this project works with git and drives agents over the Agent
Client Protocol (ACP, newline-delimited JSON-RPC 2.0 over stdio). The binding
rules live in [AGENTS.md](../AGENTS.md) ("Task branches and releases", "Git
hygiene and long-run practices"); this page is the fuller reference.

## Git workflow

| Situation | Rule |
| --- | --- |
| Starting a task | `task/<id>` branch from the current `origin/master`, one branch per task, recorded with its worktree. |
| Local work | Commit small, verified increments on the task branch. Push early and often (`git push -u origin task/<id>`); a commit that is not pushed does not exist. |
| Remote branches | Created when the work must be shared: review, CI, or pickup by another agent/machine. Never force-push a shared branch (`--force-with-lease` only on your own task branch). |
| Merging to `master` | Never push `master` directly. Fetch + merge latest `origin/master` into the task branch, tester and ITSO independently approve the synchronized commit, then merge the approved commit into the clean `master` checkout with `--no-ff` and push. One integration at a time. |
| Merge style | Merge commits (`--no-ff`) on `master`: every integration is an explicit merge node, so the commit graph (`git log --graph`, IDE Log view) shows how each task branch joins `master`. Fast-forward leaves no merge node, which makes IDE logs look like unmerged parallel lanes. Never rewrite or rebase published history. Resolve conflicts on the task branch before integration. |
| Branch cleanup | Do not delete merged task branches without an explicit decision. Merged branches are ancestors of `master` (`git branch --merged master` lists them). Cleanup is a separate, explicit step. |
| Version branches | At each agreed, verified version: branch `vX.Y.Z` at the published commit (plus `docs/releases/vX.Y.Z.md`) and tag `vX.Y.Z`. Once authorized, **push the branch and tag to `origin`** so the release line is persisted remotely and survives local worktree deletion. Hotfixes for a version line go on its `vX.Y.Z` branch via review, then are merged back to `master`. |

## ACP (Agent Client Protocol) practices

The orchestrator talks to agent runtimes (`codex app-server --stdio`, …) through
`orchestration/acp.py` (`AcpTransport` + `AcpClient`) and `orchestration/backends.py`
(`Codex` session layer). The rules below are implemented there and covered by the
offline tests in `tests/test_agent_control_plane*.py`.

- **Transport**: one agent process per client over stdio; id-correlated requests;
  the client answers `-32601` for unknown server→client methods; `protocolVersion`
  negotiated in `initialize`.
- **Allowlist**: the client enforces an `allowed_methods` allowlist and raises
  *before anything is sent*; `initialize`/`initialized` are always permitted.
- **Sessions and resume**: thread/turn ids are recorded per attempt
  (`store.record_context`), so a stopped run resumes the same thread
  (`thread/resume` with `excludeTurns`) instead of restarting from scratch.
- **Silence kills connections**: a long turn prints a heartbeat line every
  `HEARTBEAT_SECONDS` (60 s) on stdout (`backends.py`), because clients cut
  connections that produce no output for ~12 minutes (e.g. the 720 s
  `JsonRpcException`). Keep long work chunked and always emitting output.
- **Cancellation**: `stopped` → `turn/interrupt` is submitted immediately, with a
  30 s deadline; the turn outcome `interrupted` maps to a resumable `stopped`
  state. Never signal the agent process itself.
- **Permissions**: the orchestrator requests with `approvalPolicy: "never"` and
  `sandbox` read-only or workspace-write; it never auto-approves destructive
  operations, and credentials/tokens never reach the agent (redacted transcripts
  only, `transcripts.py`).
- **Capture**: every raw JSON-RPC line is captured per attempt under
  `.acp-orchestrator/transcripts/<run>/<step>/<attempt>.jsonl`, redacted and
  0600, so any run can be replayed/explored (`transcript` command, monitoring GUI).
- **Structured outcome**: each turn must end with a JSON `{"ok": bool,
  "summary": str}` agent message (`OUTCOME_SCHEMA`); anything else is a `failed`
  step, and `uncertain` is reserved for interruptions mid-step.
- **Errors**: protocol errors are returned as structured JSON-RPC errors or
  `WorkflowError`; the stdio loop never crashes on a malformed message.

## Related

- [AGENTS.md](../AGENTS.md) — binding workflow rules.
- [Team workflow per client](team-workflow.md) — roles and delegation per AI client.
- [Orchestration console](orchestration.md) — driving runs with `python -m orchestration`.
- [Command-line monitoring](monitoring.md) — runs, agents, transcripts, GUI.
