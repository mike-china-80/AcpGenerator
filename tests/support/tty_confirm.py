"""A pseudo-terminal harness for the ``D-1`` confirmation challenge.

``R30a`` asserts an *ordering*, not just an outcome: the CLI prints
``Scope: <verb> <run>`` and only then reads the answer. ``script -qec`` cannot
prove it, because it pre-feeds stdin and the terminal echoes the answer before
the prompt, which makes the ordering vacuous. A real pseudo-terminal can: this
harness reads output until the prompt appears, calls the caller's snapshot
**before** writing the answer, and only then answers.

The harness is POSIX only. On Windows (``os.name == 'nt'``) or on an
interpreter without ``pty``, :func:`unavailable_reason` names the cause and the
calling test module skips; the venv interpreter cannot run it, 3.11 can.
Nothing here writes into the repository: the child runs with ``-B`` and
``PYTHONDONTWRITEBYTECODE=1`` from the repository root and takes its state root
from the caller's environment, which is always a temporary directory.
"""

import os
from pathlib import Path
import subprocess
import sys
import time
from typing import NamedTuple

REPO_ROOT = Path(__file__).resolve().parents[2]
PROMPT = "Scope: "
CONFIRM = "YES\n"
READ_TIMEOUT_SECONDS = 20.0
POLL_SECONDS = 0.02
CHUNK_BYTES = 4096


class Session(NamedTuple):
    """One pty invocation: merged output, the pre-answer state and the exit code.

    ``output`` holds stdout and stderr interleaved, because both share the
    pseudo-terminal; a caller counts a ``WARNING: `` line by its prefix.
    ``before_answer`` is exactly what was readable before the answer was
    written, so an assertion on it proves the ordering. ``snapshot`` is whatever
    the caller's snapshot callable returned at that same moment, or ``None``
    when no snapshot was requested.
    """

    output: str
    snapshot: object
    exit_code: int
    before_answer: str


class Invocation(NamedTuple):
    """One invocation with a terminal on stdout and ``/dev/null`` on stdin."""

    output: str
    exit_code: int


def unavailable_reason():
    """Why the harness cannot run here, or ``None`` when it can."""

    if os.name == "nt":
        return "the pty harness needs a POSIX pseudo-terminal"
    try:
        import fcntl  # noqa: F401 - required by pty.fork and termios ioctls
        import pty  # noqa: F401
        import termios  # noqa: F401
    except ImportError:
        return "the pty harness needs the pty, fcntl and termios modules"
    return None


def command(argv):
    """The argv of the module, run by the interpreter running the test."""

    return [sys.executable, "-B", "-m", "achat", *argv]


def _environment(env):
    """The child environment, with bytecode writing disabled."""

    environment = dict(os.environ if env is None else env)
    environment["PYTHONDONTWRITEBYTECODE"] = "1"
    return environment


def _read_once(handle, seconds):
    """What is readable within ``seconds``, ``""`` at end of file, ``None`` if idle."""

    import select

    ready, _, _ = select.select([handle], [], [], seconds)
    if not ready:
        return None
    try:
        raw = os.read(handle, CHUNK_BYTES)
    except OSError:  # EIO: the slave side is gone, which is an end of file here
        return ""
    if not raw:
        return ""
    return raw.decode("utf-8", "replace")


def _spawn(argv, env, cwd, terminal_stdin):
    """Start the CLI on a fresh pty; return ``(master, process)``."""

    import pty

    master, slave = pty.openpty()
    try:
        process = subprocess.Popen(
            command(argv),
            stdin=slave if terminal_stdin else subprocess.DEVNULL,
            stdout=slave,
            stderr=slave,
            cwd=str(REPO_ROOT if cwd is None else cwd),
            env=_environment(env),
            close_fds=True,
            start_new_session=True,
        )
    finally:
        os.close(slave)
    return master, process


def _collect(handle, process, deadline, on_prompt=None, answer=None, prompt=PROMPT):
    """Read to the prompt, answer once, then read to the end of the output."""

    output = ""
    before_answer = ""
    snapshot = None
    answered = prompt is None
    while True:
        chunk = _read_once(handle, POLL_SECONDS)
        if chunk is None:
            if process.poll() is not None:
                return output, before_answer, snapshot
            if time.monotonic() >= deadline:
                raise RuntimeError(f"the CLI did not finish in time; output so far: {output!r}")
            continue
        if chunk == "":
            return output, before_answer, snapshot
        output += chunk
        if not answered and prompt in output:
            before_answer = output
            snapshot = None if on_prompt is None else on_prompt()
            os.write(handle, (CONFIRM if answer is None else answer).encode("utf-8"))
            answered = True


def _finish(process, deadline):
    """The child's exit code, or a timeout that never leaves a live process."""

    try:
        return process.wait(timeout=max(deadline - time.monotonic(), 1.0))
    finally:
        if process.poll() is None:
            process.kill()
            process.wait(timeout=5.0)


def run(
    argv,
    env=None,
    cwd=None,
    answer=CONFIRM,
    prompt=PROMPT,
    on_prompt=None,
    timeout=READ_TIMEOUT_SECONDS,
):
    """Run the CLI on a pty, read to the prompt, snapshot, then answer.

    ``on_prompt`` is called once, after the prompt was read and before the
    answer is written; its return value becomes ``Session.snapshot``. Passing
    ``prompt=None`` means "no prompt is expected": the harness never writes an
    answer and only collects the output, which is how a verb that refuses
    before it can ask is observed on a terminal.
    """

    reason = unavailable_reason()
    if reason is not None:
        raise RuntimeError(reason)
    master, process = _spawn(argv, env, cwd, terminal_stdin=True)
    deadline = time.monotonic() + timeout
    try:
        output, before_answer, snapshot = _collect(
            master, process, deadline, on_prompt=on_prompt, answer=answer, prompt=prompt
        )
        exit_code = _finish(process, deadline)
    finally:
        os.close(master)
    return Session(output, snapshot, exit_code, before_answer)


def run_with_tty_stdout(argv, env=None, cwd=None, timeout=READ_TIMEOUT_SECONDS):
    """Run with a terminal on stdout and ``/dev/null`` on stdin (``R30b``).

    A terminal on the output side must not be enough: the gate reads stdin.
    """

    reason = unavailable_reason()
    if reason is not None:
        raise RuntimeError(reason)
    master, process = _spawn(argv, env, cwd, terminal_stdin=False)
    deadline = time.monotonic() + timeout
    try:
        output, _before, _snapshot = _collect(master, process, deadline, prompt=None)
        exit_code = _finish(process, deadline)
    finally:
        os.close(master)
    return Invocation(output, exit_code)
