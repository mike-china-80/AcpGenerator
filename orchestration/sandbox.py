"""Dev sandboxes over ACP (spec section 19, v1.7).

A dev sandbox is a git worktree under build/worktrees/<name>/ in which the
console runs one managed ACP agent. All state lives in the console workspace's
own Store; `git` goes through an injectable seam so tests never run real
`git worktree` commands. This module never imports signal, never calls
os.kill, and opens no socket (static tests).
"""

import json
import os
from pathlib import Path
import re
import subprocess

from . import agents as agents_module
from .backends import AGENT_STEPS, agent_server_command, default_agent_kind
from .state import Store, WorkflowError

NAME_RE = re.compile(r"^[A-Za-z0-9._-]+$")
# ITSO OBS-1 (operator decision D2): the only variables a sandbox child may
# inherit from the console's environment.
ENV_ALLOWLIST = (
    "PATH", "HOME", "SYSTEMROOT", "SYSTEMDRIVE", "TEMP", "TMP",
    "USERPROFILE", "APPDATA", "LOCALAPPDATA", "COMSPEC", "PATHEXT",
    "DISPLAY", "WAYLAND_DISPLAY", "XAUTHORITY",  # X11/Wayland forwarding (WSL/WSLg, ssh -X)
)


def validate_name(name):
    if not NAME_RE.match(name or "") or name in (".", ".."):
        raise WorkflowError(
            f"Invalid sandbox name {name!r}: use [A-Za-z0-9._-] and not '..'."
        )


def sandboxes_root(workspace) -> Path:
    return Path(workspace) / "build" / "worktrees"


def resolve_contained(workspace, path) -> Path:
    """Containment check under build/worktrees/ with symlinks rejected (OBS-2)."""
    root = sandboxes_root(workspace).resolve()
    absolute = Path(os.path.abspath(path))
    real = Path(os.path.realpath(absolute))
    if real != absolute:
        raise WorkflowError("The sandbox path involves a symlink.")
    if root not in real.parents:
        raise WorkflowError("The sandbox path escapes build/worktrees/.")
    return real


def minimal_env(environ=None):
    """The allowlisted spawn environment (OBS-1): never the full os.environ."""
    environ = os.environ if environ is None else environ
    return {key: value for key, value in environ.items() if key in ENV_ALLOWLIST}


def default_git(args, cwd):
    """Thin injectable git seam: the only place real `git` is invoked."""
    result = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        raise WorkflowError(f"git {' '.join(args)} failed: {result.stderr.strip()}")
    return result.stdout


def sandbox_create(store, workspace, name, base=None, git=default_git):
    validate_name(name)
    root = sandboxes_root(workspace)
    root.mkdir(parents=True, exist_ok=True)
    path = root / name
    if path.exists() or path.is_symlink():
        raise WorkflowError(f"Path already exists: {path}")
    ref = base or "HEAD"
    git(["worktree", "add", str(path), ref], cwd=workspace)
    resolve_contained(workspace, path)  # re-check after creation
    store.add_sandbox(name, path, ref)
    return store.get_sandbox(name)


def sandbox_list(store, scan=None):
    """Sandboxes merged with live agent rows; read-only, created desc."""
    rows = agents_module.list_agents(store, scan=scan)
    out = []
    for sandbox in store.list_sandboxes():
        agent = next((a for a in rows if a["id"] == sandbox["agent_id"]), None)
        out.append({**sandbox, "agent": agent})
    return out


def sandbox_run(store, workspace, name, request, env=None, git=default_git):
    """Spawn the configured ACP server in the sandbox as one managed agent run.

    The child gets cwd = the sandbox path and the minimal allowlisted env
    (OBS-1); the agent row is written to the console's own registry with
    workspace = the sandbox path; transcripts stay under the console's
    .acp-orchestrator/.
    """
    sandbox = store.get_sandbox(name)
    if sandbox is None:
        raise WorkflowError(f"Unknown sandbox {name!r}.")
    path = resolve_contained(workspace, sandbox["path"])
    if not request.strip():
        raise WorkflowError("Provide the sandbox task request.")
    kind = default_agent_kind() or "codex"
    command = agent_server_command(kind)
    if command is None:
        raise WorkflowError("No ACP agent server on PATH (vibe-acp or codex app-server).")
    run_id = store.create(kind, request, [(step, []) for step in AGENT_STEPS])
    child_env = minimal_env() if env is None else env
    # Register the managed row up front (pid filled by the runner); one row per
    # sandbox agent, in the console's own registry.
    agent_id = store.register_worker_agent(
        run_id, None, None, agents_module.mask_command(" ".join(command)),
        endpoint=json.dumps(command), kind=kind,
        workspace=str(path),
    )
    store.set_sandbox_agent(name, agent_id, run_id)
    return {"sandbox": store.get_sandbox(name), "run_id": run_id,
            "agent_id": agent_id, "command": command, "env_keys": sorted(child_env)}


def sandbox_stop(store, workspace, name, scan=None):
    """Exactly `agents interrupt` on the sandbox's managed row (spec §9.3)."""
    from . import control
    sandbox = store.get_sandbox(name)
    if sandbox is None:
        raise WorkflowError(f"Unknown sandbox {name!r}.")
    if not sandbox["agent_id"]:
        raise WorkflowError(f"Sandbox {name!r} has no managed agent row.")
    return control.interrupt(store, sandbox["agent_id"], scan=scan)


def sandbox_remove(store, workspace, name, force=False, scan=None, git=default_git):
    """Remove a console-created sandbox worktree (destructive local action).

    Re-resolves and containment-checks the stored path at removal time with
    symlinks rejected (OBS-2). Refuses sandboxes whose agent still has a
    running turn; --force only skips the worktree-dirty check, never the
    running-turn check. The registry row is left for `agents prune` (§6.5).
    """
    sandbox = store.get_sandbox(name)
    if sandbox is None:
        raise WorkflowError(f"Unknown sandbox {name!r}.")
    path = resolve_contained(workspace, sandbox["path"])  # OBS-2 re-check
    if sandbox["agent_id"]:
        row = next((a for a in agents_module.list_agents(store, scan=scan)
                    if a["id"] == sandbox["agent_id"]), None)
        if row is not None and row.get("running"):
            raise WorkflowError(
                f"Sandbox {name!r} still has a running agent turn; "
                "run 'sandbox stop' first. --force never skips this check."
            )
    if not force:
        result = git(["-C", str(path), "status", "--porcelain"], cwd=workspace)
        if result.strip():
            raise WorkflowError(
                f"Worktree {path} is dirty; use --force to remove it anyway."
            )
    git(["worktree", "remove", str(path)] + (["--force"] if force else []), cwd=workspace)
    return {"removed": name, "path": str(path)}


def sandbox_text(store, scan=None):
    """Plain-ASCII rendering shared by the CLI and the MCP read-only tool."""
    rows = sandbox_list(store, scan=scan)
    if not rows:
        return "No sandboxes."
    lines = []
    for row in rows:
        agent = row.get("agent") or {}
        state = "running" if agent.get("running") else "no agent"
        lines.append(
            f"{row['name']}  base {row.get('base') or '—'}  created {row['created']}  "
            f"agent {row.get('agent_id') or '—'} ({state})  run {row.get('run_id') or '—'}  "
            f"path {row['path']}"
        )
    return "\n".join(lines)
