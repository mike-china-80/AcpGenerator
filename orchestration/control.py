"""Agent ACP control (spec section 10.1 + 9.3, L4c; `kill` per operator request).

`interrupt` goes through the require_managed gate, re-verifies the registered
pid against the live process scan (defeating pid reuse), and sends a cancel
request ONLY to the managed agent's own recorded server command —
`turn/interrupt` for the Codex App Server, `session/cancel` for vibe-acp — on
a session whose allowed_methods allowlist structurally forbids anything but
initialize/initialized and that one cancel method.

`kill` is the operator-authorized process termination path: unlike `interrupt`
it also accepts external (process-scan) agents, but applies the same pid-reuse
guard (the live pid must match the registered kind and masked command) before
terminating the process tree. `orchestration/agents.py` itself stays read-only
and never signals a detected process.
"""

import json
import os
import signal
import subprocess

from .acp import AcpClient, AcpTransport
from .agents import classify, mask_command, require_managed, scan_procs
from .state import WorkflowError

INTERRUPT_METHODS = ("initialize", "turn/interrupt", "session/cancel")  # + the "initialized" notification


def interrupt(store, agent_id, scan=None):
    row = require_managed(store, agent_id)
    if row["command"] and "***" in row["command"]:
        raise WorkflowError("Refusing: the stored command is masked and cannot be respawned faithfully.")
    try:
        argv = json.loads(row["endpoint"]) if row["endpoint"] else None
    except ValueError:
        argv = None
    if not isinstance(argv, list) or not argv or not all(isinstance(arg, str) for arg in argv):
        raise WorkflowError("Refusing: no structured server command registered for this agent.")
    live = {proc["pid"]: proc for proc in scan_procs(scan)}
    proc = live.get(row["pid"]) if row["pid"] is not None else None
    if (
        proc is None
        or classify(proc.get("command")) != row["kind"]
        or mask_command(proc.get("command", "")) != row["command"]
    ):
        raise WorkflowError(
            "Refusing: the registered pid is not alive with the registered command (pid reuse?)."
        )
    run_id = row["run_id"]
    if not run_id:
        raise WorkflowError("Refusing: the agent row is not linked to a run.")
    step = store.current(run_id)
    if step is None or step["status"] != "running" or not step["thread_id"]:
        raise WorkflowError(f"Run {run_id} has no running turn to interrupt.")
    is_vibe = row["kind"] == "vibe-acp"
    if not is_vibe and not step["turn_id"]:
        raise WorkflowError(f"Run {run_id} has no running turn to interrupt.")
    with AcpTransport(store.directory.parent, argv, server_name=row["kind"]) as transport:
        methods = ("initialize", "session/cancel") if is_vibe else ("initialize", "turn/interrupt")
        client = AcpClient(transport, allowed_methods=set(methods))
        client.request(
            "initialize", {"clientInfo": {"name": "acp_orchestrator", "version": "1.0.0"}}, timeout=15
        )
        client.notify("initialized")
        if is_vibe:
            # Standard ACP: cancel the running prompt on the stored session id.
            client.request("session/cancel", {"sessionId": step["thread_id"]}, timeout=15)
            return f"Interrupt sent to {row['id'][:12]}  run {run_id}  session {step['thread_id']}"
        client.request(
            "turn/interrupt",
            {"threadId": step["thread_id"], "turnId": step["turn_id"]},
            timeout=15,
        )
    return f"Interrupt sent to {row['id'][:12]}  run {run_id}  turn {step['turn_id']}"


def _terminate_tree(pid):
    """Terminate a process and its children. Windows: taskkill /T; POSIX: SIGTERM."""
    if os.name == "nt":
        subprocess.run(
            ["taskkill", "/F", "/T", "/PID", str(pid)],
            capture_output=True, check=False,
        )
    else:
        os.kill(pid, signal.SIGTERM)


def kill(store, agent_id, scan=None, terminate=None):
    """Terminate a registered agent process tree (managed or external).

    Same pid-reuse guard as `interrupt`: the live pid must still run the
    registered kind and masked command. `terminate` is injectable for tests.
    """
    row = store.get_agent(agent_id)
    if row is None:
        raise WorkflowError(f"Unknown agent {agent_id}.")
    if row["pid"] is None:
        raise WorkflowError(f"Refusing: agent {agent_id} has no registered pid.")
    live = {proc["pid"]: proc for proc in scan_procs(scan)}
    proc = live.get(row["pid"])
    if (
        proc is None
        or classify(proc.get("command")) != row["kind"]
        or mask_command(proc.get("command", "")) != row["command"]
    ):
        raise WorkflowError(
            "Refusing: the registered pid is not alive with the registered command (pid reuse?)."
        )
    (terminate or _terminate_tree)(row["pid"])
    return f"Killed agent {row['id'][:12]}  pid {row['pid']}  kind {row['kind']}"
