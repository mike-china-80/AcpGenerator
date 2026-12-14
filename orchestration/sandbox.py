"""Dev sandboxes over ACP (spec section 19, v1.7).

A dev sandbox is a git worktree under build/worktrees/<name>/ in which the
console runs one managed ACP agent. All state lives in the console workspace's
own Store; `git` goes through an injectable seam so tests never run real
`git worktree` commands. This module never imports signal, never calls
os.kill, and opens no socket (static tests).

The spawn environment is default-deny: `ENV_ALLOWLIST` is the whole static set
and is handed to the child, never merely reported (ITSO OBS-1). The three
display variables are **not** in it - a display reaches a child only through a
run-scoped grant (OD-17) that the console records with the run and deletes when
the run ends, so a run that did not ask for a display gets none and there is no
fallback.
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
# ITSO OBS-1 (operator decision D2): the only variables a sandbox child inherits
# from the console's environment. A display variable is never an entry here: the
# console environment can carry a display the operator did not offer this run,
# and a static entry would hand every sandboxed agent synthetic input, clipboard
# and screen capture (OD-17).
ENV_ALLOWLIST = (
    "PATH", "HOME", "SYSTEMROOT", "SYSTEMDRIVE", "TEMP", "TMP",
    "USERPROFILE", "APPDATA", "LOCALAPPDATA", "COMSPEC", "PATHEXT",
)
# The run-scoped grant set: what `sandbox run --display` may add for one run.
DISPLAY_VARIABLES = ("DISPLAY", "WAYLAND_DISPLAY", "XAUTHORITY")
LOCAL_DISPLAY = "local"
FORWARDED_DISPLAY = "forwarded"
# A forwarded display has to name the local machine: the authority requires
# `ssh -X`/`-Y` to work from a sandboxed run, so loopback TCP is a display this
# console forwards rather than one it refuses.
LOOPBACK_DISPLAY_HOSTS = ("localhost", "127.0.0.1", "[::1]")
# A display number is `N` or `N.M`: `ssh -X` sets `localhost:10.0`, so an
# integer-only rule would refuse the very forwarding the authority requires.
DISPLAY_NUMBER_RE = re.compile(r"^[0-9]+(\.[0-9]+)?$")
# The defined refusal: one line, cause and remedy, never the value - a DISPLAY
# carries a host name, and repeating it would write that name into a log.
REFUSED_DISPLAY = (
    "DISPLAY names a non-local host; unset it or forward one with ssh -X."
)
MALFORMED_DISPLAY = (
    "DISPLAY is malformed; unset it or forward a loopback with ssh -X."
)
GRANT_REFUSAL = (
    "A run grant may carry only DISPLAY, WAYLAND_DISPLAY and XAUTHORITY."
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
    """The allowlisted spawn environment (OBS-1): never the full os.environ.

    No display variable is in the result, whatever the console environment
    carries: the static allowlist is the whole default, and a display is a grant.
    """
    environ = os.environ if environ is None else environ
    return {key: value for key, value in environ.items() if key in ENV_ALLOWLIST}


def classify_display(value):
    """``local`` for a unix-socket display, ``forwarded`` for a loopback one.

    A ``:N`` socket is local; ``localhost:N``, ``127.0.0.1:N`` and ``[::1]:N``
    are forwarded displays, which the console carries only under a grant; any
    other host, and any string that is not ``host:N`` with a display number
    ``N`` or ``N.M``, is refused. Raises :class:`WorkflowError` with one
    cause-and-remedy line that never repeats the value.
    """
    host, separator, number = (value or "").strip().rpartition(":")
    if not separator or not DISPLAY_NUMBER_RE.match(number):
        raise WorkflowError(MALFORMED_DISPLAY)
    if not host:
        return LOCAL_DISPLAY
    if host.lower() in LOOPBACK_DISPLAY_HOSTS:
        return FORWARDED_DISPLAY
    raise WorkflowError(REFUSED_DISPLAY)


def display_grant(environ=None):
    """The run-scoped display grant taken from the console environment (OD-17).

    Returns the variables to hand this one run: ``DISPLAY`` when the console
    carries one this console forwards, ``WAYLAND_DISPLAY`` when it carries one,
    and ``XAUTHORITY`` only together with one of those two. No display and no
    grant is the default and has no fallback: the result is empty.

    Raises :class:`WorkflowError` when the console environment names a display
    this console refuses, before any run exists.

    ``WAYLAND_DISPLAY`` without ``XDG_RUNTIME_DIR`` is a named residue: the
    allowlist has no such variable, so a Wayland client cannot locate its socket
    from a sandboxed run even under the grant (spec section 19.1).
    """
    environ = os.environ if environ is None else environ
    grant = {}
    display = environ.get("DISPLAY")
    if display is not None:
        classify_display(display)  # refused displays raise here, before any row
        grant["DISPLAY"] = display
    wayland = environ.get("WAYLAND_DISPLAY")
    if wayland is not None:
        grant["WAYLAND_DISPLAY"] = wayland
    if grant and environ.get("XAUTHORITY") is not None:
        grant["XAUTHORITY"] = environ["XAUTHORITY"]
    return grant


def spawn_env(grant=None, environ=None):
    """The environment handed to a sandbox child: the allowlist plus the grant.

    ``grant`` is what :meth:`Store.run_env` returned for this run. A name outside
    :data:`DISPLAY_VARIABLES` is refused rather than dropped, so a tampered grant
    row can never become an inherited credential; the message names the variable
    and never its value.
    """
    env = minimal_env(environ)
    for name, value in (grant or {}).items():
        if name not in DISPLAY_VARIABLES:
            raise WorkflowError(GRANT_REFUSAL)
        env[name] = value
    return env


def default_git(args, cwd):
    """Thin injectable git seam: the only place real `git` is invoked.

    `R-A-62`/`F16`: the executable is resolved absolutely through the one resolver
    and the child receives the console's allowlist, so a `git` dropped into a
    sandbox's own directory is never the one that runs and no token in this
    process is handed to it.
    """

    from .bridge import spawnable_executable

    executable = spawnable_executable("git")
    if not executable:
        raise WorkflowError("git is not an absolute executable on this machine.")
    result = subprocess.run(
        [executable, *args], cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace",
        check=False,
        stdin=subprocess.DEVNULL, env=minimal_env(),
    )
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


def sandbox_run(store, workspace, name, request, display=False, phase=None, git=default_git):
    """Start one managed agent run in the sandbox and grant it an environment.

    The run's environment is decided here and handed later, at the spawn: the
    child gets the minimal allowlisted env (OBS-1) plus the run-scoped display
    grant, which this call records against the run id and which is deleted when
    the run ends. ``display`` requests the grant; a display this console refuses
    raises before the run row exists, so a refusal creates nothing.

    ``phase`` is the run entry phase of §11.2: ``None`` means the operator named
    none, so ``create()`` records the declared default with ``default``
    provenance, while a value records the choice as ``explicit``. The MCP path
    passes the phase its one-time token was issued for, and the token is refused
    when the two differ.

    The agent row is written to the console's own registry with workspace = the
    sandbox path; transcripts stay under the console's .acp-orchestrator/.
    """
    sandbox = store.get_sandbox(name)
    if sandbox is None:
        raise WorkflowError(f"Unknown sandbox {name!r}.")
    path = resolve_contained(workspace, sandbox["path"])
    if not request.strip():
        raise WorkflowError("Provide the sandbox task request.")
    grant = display_grant() if display else {}
    kind = default_agent_kind() or "codex"
    command = agent_server_command(kind)
    if command is None:
        raise WorkflowError("No ACP agent server on PATH (vibe-acp or codex app-server).")
    run_id = store.create(kind, request, [(step, []) for step in AGENT_STEPS], phase=phase)
    store.grant_run_env(run_id, grant)
    # Register the managed row up front (pid filled by the runner); one row per
    # sandbox agent, in the console's own registry.
    agent_id = store.register_worker_agent(
        run_id, None, None, agents_module.mask_command(" ".join(command)),
        endpoint=json.dumps(command), kind=kind,
        workspace=str(path),
    )
    store.set_sandbox_agent(name, agent_id, run_id)
    return {"sandbox": store.get_sandbox(name), "run_id": run_id,
            "agent_id": agent_id, "command": command,
            "granted": sorted(grant)}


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
