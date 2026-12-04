# Task: agent control plane v1.6 UX + v1.7 dev sandboxes

Specification history: this note predates the merge of the two specification
files into spec/acpgen.spec; section numbers are qualified by part where the
mapping is known.

Implements the two remaining spec-only drafts of `spec/acpgen.spec` Part A (formerly
`spec/agent-control-plane.spec`) on branch `task/agent-control-plane-v1.6-v1.7`.

## What changed

- v1.6 CLI: `transcript RUN_ID STEP --follow` — prints the last 10 lines (or
  `--last N`), then streams new complete lines every second, redacted at read
  time; torn lines held back; truncation/rotation reloads the window; Ctrl+C
  exits 130; `--follow` + `--raw` is argparse misuse (exit 2).
- v1.6 GUI: selecting an agent shows a detail pane (selected process, parent
  chain, depth<=3 cycle-safe subtree with masked commands, linked run/thread
  when active) computed from the live scan with zero registry writes (§16.9.1);
  "Prune registry" button runs §6.5 prune exactly once per click, never from
  the poll (§16.9.3).
- v1.6 §18: `create` for a request that already has a local run reports the
  existing RUN_ID(s) and asks resume vs fresh; non-interactive default is a
  fresh run. Identity key: `runs.request_hash` (sha256 of kind+request).
- v1.7: `orchestration/sandbox.py` with `sandbox create/list/run/stop/remove`,
  a `sandboxes` table in the console workspace Store, injectable git seam,
  minimal allowlisted spawn env (PATH, HOME, SYSTEMROOT/SYSTEMDRIVE, TEMP/TMP,
  USERPROFILE, APPDATA, LOCALAPPDATA, COMSPEC, PATHEXT), removal-time
  containment re-check with symlink rejection, `--force` never skipping the
  running-turn check. `agents prune` also reclaims orphaned sandbox rows.
  MCP (v1.7, per approved plan answer 3): read-only `orchestration_sandboxes_list` plus the
  mutating `orchestration_sandbox_create`/`_run`/`_stop`/`_remove`, which follow the normative
  §9.4 one-time-token gate — refused without a token, applied only with a token issued by a
  separate `issue-token --sandbox NAME sandbox_<action>` CLI invocation (only the sha256 hash is
  stored; consumption is atomic and fail-closed single-use). The §2 carve-out spec edit bringing
  these tools into scope is included in `spec/acpgen.spec` (Part A §2).

## How to try

```
.venv/Scripts/python -m unittest discover -s tests
.venv/Scripts/python -m orchestration transcript RUN_ID STEP --follow
.venv/Scripts/python -m orchestration sandbox create dev1
.venv/Scripts/python -m orchestration sandbox list
```

## Verification

Full offline suite: 154 tests OK (2 symlink tests skipped on Windows hosts
without the symlink privilege). New: `tests/test_agent_control_plane_l6.py`,
`tests/test_agent_control_plane_l7.py`.

## Known limitations

- Symlink-refusal tests skip where the OS denies symlink creation.
- Sandbox spawn isolation is code-tree only, not credential isolation (OBS-4).
- Windows ACLs, not POSIX modes, are the real access control on Windows (OBS-3).
