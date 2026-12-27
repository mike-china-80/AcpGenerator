"""Generic ACP transport and client: JSON-RPC 2.0 over stdio (spec section 4, L4).

AcpTransport owns the subprocess and the raw-line transcript tap (before
json.loads, best-effort). AcpClient owns request correlation, notifications,
the pluggable server-to-client request handler (default: -32601 refusal), and
an optional allowed_methods allowlist that makes read-only sessions structural
(discovery, managed-agent interrupt). Terminating the console's own spawned
child via its Popen handle in close() is the only permitted termination; this
module never signals a pid by number (no `signal` import, no `os.kill`).
"""

from collections import deque
from datetime import datetime, timezone
import json
import os
from queue import Empty, Queue
import subprocess
from threading import Thread
from time import monotonic

from .state import WorkflowError
from .transcripts import classify_stderr

DEFAULT_TIMEOUT = 45

INTERACTIVE_REFUSAL = {
    "code": -32601,
    "message": "Interactive requests use the orchestration console.",
}


#: No client updates itself behind the operator's back (`R-OG-79.6`).
NO_SELF_UPDATE = {"AGY_CLI_DISABLE_AUTO_UPDATE": "1", "DISABLE_AUTOUPDATER": "1"}


def client_environment(env=None):
    """``env`` (the process environment when ``None``) with every self-update switched off."""

    return {**(os.environ if env is None else env), **NO_SELF_UPDATE}


def refuse_interactive(transport, message):
    """Default server→client request handler: interactive requests belong to
    the orchestration console, not to this headless client."""
    transport.send({"id": message["id"], "error": dict(INTERACTIVE_REFUSAL)})


class AcpTransport:
    """A stdio NDJSON subprocess with a raw-line transcript tap."""

    def __init__(self, workspace, command, transcript=None, server_name="ACP server", env=None):
        self.workspace = workspace
        self.command = command
        self.transcript = transcript
        self.server_name = server_name
        self.env = env  # v1.7 OBS-1: sandbox spawn passes a minimal allowlisted env
        self.incoming = Queue()
        # §16.10 (v1.10): captured backend stderr diagnostics, newest last.
        self.diagnostics = []

    def __enter__(self):
        self.process = subprocess.Popen(
            self.command, cwd=self.workspace, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,  # §16.10: never inherited silently, never lost
            text=True, encoding="utf-8", bufsize=1,
            env=client_environment(self.env),
        )
        self.reader = Thread(target=self._read, daemon=True)
        self.reader.start()
        self.stderr_reader = Thread(target=self._read_stderr, daemon=True)
        self.stderr_reader.start()
        return self

    def __exit__(self, *_):
        try:
            self.process.stdin.close()
        except BrokenPipeError:
            pass
        try:
            self.process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            self.process.kill()  # own child only
            self.process.wait()
        self.reader.join(timeout=1)
        self.stderr_reader.join(timeout=1)
        self.process.stdout.close()
        self.process.stderr.close()

    def _read_stderr(self):
        # §16.10: drain the stderr pipe on this reader thread so a full pipe can
        # never block the backend; every line is classified and captured.
        try:
            for line in self.process.stderr:
                level = classify_stderr(line)
                entry = {
                    "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                    "level": level, "message": line.rstrip("\n"),
                }
                self.diagnostics.append(entry)
                if self.transcript is not None:
                    try:
                        self.transcript.capture_stderr(level, line)
                    except Exception:
                        pass  # Best effort: stderr capture never fails the turn.
        except (OSError, ValueError):
            pass

    def _capture(self, direction, payload):
        if self.transcript is None:
            return
        try:
            self.transcript.capture(direction, payload)
        except Exception:
            pass  # Best effort: transcript capture never fails the turn.

    def _read(self):
        try:
            for line in self.process.stdout:
                self._capture("in", line)
                self.incoming.put(json.loads(line))
        except (OSError, ValueError) as exc:
            self.incoming.put(exc)
        finally:
            self.incoming.put(None)

    def send(self, message):
        payload = json.dumps(message) + "\n"
        self._capture("out", payload)
        try:
            self.process.stdin.write(payload)
            self.process.stdin.flush()
        except BrokenPipeError as exc:
            raise WorkflowError(f"The {self.server_name} closed its input.") from exc

    def receive(self, timeout):
        """Next message from the server; Empty on timeout, WorkflowError on EOF."""
        message = self.incoming.get(timeout=timeout)
        if message is None:
            raise WorkflowError(f"The {self.server_name} closed before a final result.")
        if isinstance(message, Exception):
            raise WorkflowError(f"Invalid {self.server_name} stream: {message}") from message
        return message


class AcpClient:
    """Request/response correlation, notifications, pluggable handlers, allowlist."""

    def __init__(self, transport, allowed_methods=None):
        self.transport = transport
        self.allowed_methods = frozenset(allowed_methods) if allowed_methods is not None else None
        self.next_id = 0
        self.notifications = deque()
        self.on_request_handler = None  # default: refuse with -32601

    def _check(self, method):
        # The ACP "initialized" lifecycle notification is always permitted; it
        # carries no control semantics, so allowlists govern requests only.
        if method == "initialized":
            return
        if self.allowed_methods is not None and method not in self.allowed_methods:
            raise WorkflowError(f"Method {method!r} is not allowed on this ACP session.")

    def notify(self, method, params=None):
        self._check(method)
        self.transport.send({"method": method, "params": params or {}})

    def submit(self, method, params=None):
        """Fire-and-forget request; returns the request id."""
        self._check(method)
        self.next_id += 1
        self.transport.send({"id": self.next_id, "method": method, "params": params or {}})
        return self.next_id

    def receive(self, timeout):
        message = self.transport.receive(timeout)
        if "method" in message and "id" in message:
            self._handle_server_request(message)
            return {}
        return message

    def request(self, method, params=None, timeout=DEFAULT_TIMEOUT):
        request_id = self.submit(method, params)
        deadline = monotonic() + timeout
        while monotonic() < deadline:
            try:
                message = self.receive(deadline - monotonic())
            except Empty:
                break
            if message.get("id") == request_id:
                if "error" in message:
                    raise WorkflowError(f"{method}: {message['error'].get('message', 'request failed')}")
                return message["result"]
            if "method" in message:
                self.notifications.append(message)
        raise WorkflowError(f"Timed out waiting for {method}.")

    def _handle_server_request(self, message):
        if self.on_request_handler is not None:
            self.on_request_handler(message)
            return
        refuse_interactive(self.transport, message)
