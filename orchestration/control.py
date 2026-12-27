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

The module also holds what an operator interrupt of a run needs (`R-OG-74`):
the signal latch of the worker process and the step status no retry follows.
"""

from contextlib import contextmanager
import json
import os
import signal
import subprocess
import sys
import threading
import time

from .acp import AcpClient, AcpTransport
from .agents import classify, mask_command, require_managed, scan_procs
from .state import WorkflowError

INTERRUPT_METHODS = ("initialize", "turn/interrupt", "session/cancel")  # + the "initialized" notification

#: Why a step status is terminal (`R-OG-74.1`, `R-OG-74.3`).
OPERATOR_INTERRUPT = "operator interrupt"
OPERATOR_STOP = "operator stop"
MODEL_REFUSED = "model refused"


class TerminalStatus(str):
    """A step status that no retry, usage wait, chaining or escalation follows."""

    def __new__(cls, status, reason):
        terminal = super().__new__(cls, status)
        terminal.reason = reason
        return terminal


class InterruptLatch:
    """Remembers that the operator interrupted this process (`R-OG-74`).

    The handler sets :attr:`requested` and raises ``KeyboardInterrupt`` once, so the
    latch, not the error a dying child raises first, says why a step ended. A plain
    flag, not an ``Event``: a handler that takes a lock the main thread holds hangs.
    """

    #: A further signal inside this window is ignored (`R-OG-74.4`).
    REPEAT_SECONDS = 2.0
    #: How long a failed step waits for a signal its child may have received first.
    SETTLE_SECONDS = 0.5

    def __init__(self, clock=time.monotonic):
        self.clock = clock
        self.requested = False
        self.forced = False
        self._signalled = 0.0
        self._shielded = 0
        self._step = self._attempt = self._run = None

    @contextmanager
    def listening(self, run_id):
        """Install the handler for SIGINT and SIGBREAK for one run, then restore."""

        self.requested = self.forced = False
        self._run = run_id
        numbers = [signal.SIGINT]
        if hasattr(signal, "SIGBREAK"):
            numbers.append(signal.SIGBREAK)
        previous = [(number, signal.signal(number, self.handle)) for number in numbers]
        try:
            yield self
        finally:
            for number, handler in previous:
                signal.signal(number, handler)
            self.requested = False
            self._step = self._attempt = None

    def attempting(self, step, attempt_id):
        """Name the attempt the messages speak of; ``(None, None)`` between steps."""

        self._step, self._attempt = step, attempt_id

    @contextmanager
    def shielded(self):
        """A first signal is noted but raises nothing while a record is written."""

        self._shielded += 1
        try:
            yield
        finally:
            self._shielded -= 1

    def handle(self, _signum=None, _frame=None):
        now = self.clock()
        if self.requested:
            if now - self._signalled < self.REPEAT_SECONDS:
                return
            self.forced = True
            self._signalled = now
            if self._attempt is not None:
                self._say(f"Forced exit: attempt {self._attempt} may not be recorded. Check: "
                          f"python -m orchestration status {self._run}")
            raise KeyboardInterrupt
        self.requested = True
        self._signalled = now
        if self._attempt is not None:
            self._say(f"Interrupt received: stopping at step {self._step} (attempt {self._attempt}) "
                      "and recording it. Press Ctrl+C again after 2 seconds to force exit.")
        if not self._shielded:
            raise KeyboardInterrupt

    @staticmethod
    def _say(line):
        try:
            print(line, flush=True)
        except RuntimeError:  # the signal landed inside a write of the same stream
            os.write(sys.__stdout__.fileno(), (line + "\n").encode("utf-8"))

    def check(self):
        """Raise ``KeyboardInterrupt`` before starting anything after an interrupt."""

        if self.requested:
            raise KeyboardInterrupt

    def settle(self):
        """Wait briefly for a signal that is still on its way; return whether one came."""

        deadline = time.monotonic() + self.SETTLE_SECONDS
        with self.shielded():
            while not self.requested and time.monotonic() < deadline:
                time.sleep(0.05)
        return self.requested


#: The latch of this process: one console process drives one run.
INTERRUPT = InterruptLatch()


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


#: All an updater receives (`R-OG-79.4`): the search path, the home, the language, the
#: Windows system root, and the proxy and certificate settings. No key, no token.
UPDATE_ENV_KEYS = (
    "PATH", "HOME", "LANG", "SYSTEMROOT",
    "HTTP_PROXY", "HTTPS_PROXY", "NO_PROXY", "ALL_PROXY",
    "http_proxy", "https_proxy", "no_proxy", "all_proxy",
    "SSL_CERT_FILE", "SSL_CERT_DIR", "REQUESTS_CA_BUNDLE", "CURL_CA_BUNDLE",
    "NODE_EXTRA_CA_CERTS",
)
#: How much of the end of an updater's output is held in memory, never on disk.
OUTPUT_TAIL_BYTES = 8192
#: The wait between asking an updater to end and killing its group (`R-OG-79.5`).
TERMINATE_GRACE_SECONDS = 5.0


def updater_environment(environ=None, home=None):
    """The environment of one updater: the allowlist, with absolute ``PATH`` entries only."""

    source = os.environ if environ is None else environ
    env = {key: source[key] for key in UPDATE_ENV_KEYS if key in source}
    env["PATH"] = os.pathsep.join(
        entry for entry in env.get("PATH", "").split(os.pathsep) if os.path.isabs(entry))
    env.setdefault("HOME", str(home or os.path.expanduser("~")))
    return env


def _kill_group(child):
    """Kill the updater's whole process group (a tree on Windows)."""

    if os.name == "nt":
        root = os.environ.get("SYSTEMROOT", r"C:\Windows")
        subprocess.run([os.path.join(root, "System32", "taskkill.exe"), "/F", "/T", "/PID",
                        str(child.pid)], stdin=subprocess.DEVNULL, capture_output=True,
                       check=False, timeout=30)
        return
    try:
        os.killpg(child.pid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        pass


def run_bounded(argv, *, env, cwd, timeout, grace=TERMINATE_GRACE_SECONDS):
    """Run ``argv`` in its own process group, stdin closed, for at most ``timeout`` seconds.

    Returns ``(status, tail)``: the exit status, or ``None`` when the time ran out and the
    group was killed, and the last :data:`OUTPUT_TAIL_BYTES` of its merged output.

    Raises:
        OSError: the program could not be started.
    """

    group = ({"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP} if os.name == "nt"
             else {"start_new_session": True})
    child = subprocess.Popen(
        list(argv), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        env=env, cwd=cwd, **group)
    tail = bytearray()

    def drain():
        try:
            while True:
                chunk = child.stdout.read1(4096)
                if not chunk:
                    return
                tail.extend(chunk)
                del tail[:-OUTPUT_TAIL_BYTES]
        except (OSError, ValueError):
            pass

    reader = threading.Thread(target=drain, daemon=True)
    reader.start()
    try:
        status = child.wait(timeout=timeout)
    except subprocess.TimeoutExpired:
        status = None
        # Windows finds the tree through its living parent, so it is not ended first.
        if os.name != "nt":
            child.terminate()
            try:
                child.wait(timeout=grace)
            except subprocess.TimeoutExpired:
                pass
        _kill_group(child)
        child.wait()
    # A process left behind may hold the pipe open; the result does not wait for it.
    reader.join(timeout=2)
    if not reader.is_alive():
        child.stdout.close()
    return status, bytes(tail).decode("utf-8", "replace")
