"""The ``D-1`` confirmation challenge and the gate that precedes every store.

Three invariants, each one a way the control channel can go wrong:

- on a terminal, ``--confirm`` echoes the scope *before* it reads the answer,
  ``YES`` applies the mutation with exactly one audit ``WARNING: confirm`` line,
  and the run state is still untouched at the moment the answer is written - the
  pty harness reads to the prompt, snapshots the store read-only and only then
  answers, which is why ``script -qec`` (pre-fed stdin, answer echoed first)
  cannot stand in for it;
- anything other than ``YES`` cancels with one byte-identical refusal per verb
  and exit code 1, and a non-interactive stdin is refused with exit code 2
  *before* any store is constructed, so an absent ``ACHAT_STATE_DIR`` is never
  created (``R44``);
- off a terminal the single-use token applies ``resume`` and ``retry``, and a
  retry appends an attempt so the ordinal increments while every downstream
  result is invalidated.

The terminal rows are skipped where no pseudo-terminal exists (the venv
interpreter); the rest runs in-process or in a child process against temporary
state roots from ``tests/support/seed.py``. Nothing is written into the
repository.
"""

import contextlib
import io
import logging
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import support.seed as seed
import support.tty_confirm as tty_confirm
from achat import LOGGER_NAME, cli, errors
from achat.monitoring import record, state, tokens

REPO_ROOT = Path(__file__).resolve().parent.parent
PTY_SKIP = tty_confirm.unavailable_reason()
CONFIRM = "YES\n"
CANCELS = ("no\n", "\n")
TTY_REQUIRED = "ERROR: --confirm needs an interactive terminal\n"
ROTATION_REFUSES = "ERROR: rotate-transcripts refuses --confirm: rotation destroys the audit trail"


@contextlib.contextmanager
def _state_root(root):
    """Point ``ACHAT_STATE_DIR`` at one temporary root for one invocation."""

    previous = os.environ.get(state.STATE_DIR_VARIABLE)
    os.environ[state.STATE_DIR_VARIABLE] = str(root)
    try:
        yield
    finally:
        if previous is None:
            os.environ.pop(state.STATE_DIR_VARIABLE, None)
        else:
            os.environ[state.STATE_DIR_VARIABLE] = previous


def invoke(argv, root):
    """Run the CLI in-process; return ``(exit code, stdout, stderr)``."""

    out, err = io.StringIO(), io.StringIO()
    with _state_root(root), contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = cli.main(list(argv))
        except SystemExit as stopped:  # argparse's own usage path
            code = stopped.code
    return code, out.getvalue(), err.getvalue()


@contextlib.contextmanager
def non_interactive_stdin():
    """The row's ``</dev/null`` stdin, on both interpreters.

    POSIX gets ``/dev/null`` itself. On win32 the NUL character device makes
    ``sys.stdin.isatty()`` true, so the portable equivalent is an empty regular
    file: the same "there is nothing to read, and this is not a terminal"
    situation, without the device quirk. The quirk itself is observed and
    reported, not asserted: a Windows parent that hands a child NUL directly
    will see the challenge open instead of a usage refusal.
    """

    if os.name != "nt":
        yield subprocess.DEVNULL
        return
    handle = tempfile.TemporaryFile()
    try:
        handle.write(b"")
        handle.flush()
        handle.seek(0)
        yield handle
    finally:
        handle.close()


def child(argv, root):
    """Run ``-m achat`` in a child process against one state root."""

    environment = dict(os.environ)
    environment[state.STATE_DIR_VARIABLE] = str(root)
    environment["PYTHONDONTWRITEBYTECODE"] = "1"
    with non_interactive_stdin() as handle:
        return subprocess.run(
            [sys.executable, "-B", "-m", "achat", *argv],
            cwd=str(REPO_ROOT),
            env=environment,
            stdin=handle,
            capture_output=True,
            text=True,
            timeout=120,
        )


def terminal_env(root):
    """The environment a pty child receives: bytecode off, one state root."""

    return dict(os.environ, PYTHONDONTWRITEBYTECODE="1", ACHAT_STATE_DIR=str(root))


def issue(root, run_id, action, step=None):
    """Issue a control token through the CLI and return its printed value."""

    argv = ["issue-token", run_id, action]
    if step is not None:
        argv.extend(["--etape", step])
    code, out, err = invoke(argv, root)
    if code != errors.EXIT_OK:
        raise AssertionError(f"issue-token failed: {code} {out!r} {err!r}")
    for line in out.splitlines():
        if line.startswith("Token: "):
            return line[len("Token: "):]
    raise AssertionError(f"no token on stdout: {out!r}")


def snapshotter(root, run_id):
    """A read-only snapshot callable for the pty harness.

    It runs while the child waits for the answer, so it must not write: a
    ``ReadStore`` opens ``mode=ro`` and never recovers, locks or migrates.
    """

    def take():
        with state.ReadStore(state.database_path(root)) as store:
            rows = store.status_rows(run_id)
            return (
                int(store.run(run_id)["stopped"]),
                tuple((row["step"], row["step_status"], row["attempt_status"]) for row in rows),
            )

    return take


def observed(root, run_id):
    """The same snapshot after the child exited."""

    return snapshotter(root, run_id)()


def lines_starting(text, prefix):
    """The lines of one rendered stream that begin with ``prefix``."""

    normalised = text.replace("\r\n", "\n")
    return [line for line in normalised.splitlines() if line.startswith(prefix)]


def dismissed(text):
    """The rendered stderr lines, without the mount's permission warnings.

    A mutating verb first reads the state root's modes (``R36``) and warns when
    the filesystem does not enforce owner-only access; that line belongs to the
    permission row, not to the channel contract this module proves.
    """

    normalised = text.replace("\r\n", "\n")
    return [
        line
        for line in normalised.splitlines()
        if line and not line.startswith("WARNING: permissions")
    ]


def content_pin(root):
    """Bytes of every database and transcript file, ignoring log and locks."""

    pinned = {}
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        name = path.relative_to(root).as_posix()
        if name == state.LOG_NAME or name.endswith(state.LOCK_SUFFIX):
            continue
        pinned[name] = path.read_bytes()
    return pinned


class ConfirmationOnATerminalTests(unittest.TestCase):
    """``R30a`` and ``R30c``: the scope is echoed first, then the answer counts."""

    @unittest.skipIf(PTY_SKIP is not None, PTY_SKIP or "")
    def test_yes_applies_the_stop_after_the_scope_was_echoed(self):
        root = seed.new_root()
        run_id = seed.seed_run(root)
        seed.seed_attempt(root, run_id, "Fetch", status="running")

        session = tty_confirm.run(
            ["stop", run_id, "--confirm"],
            env=terminal_env(root),
            answer=CONFIRM,
            on_prompt=snapshotter(root, run_id),
        )

        self.assertEqual(session.exit_code, errors.EXIT_OK, session.output)
        self.assertIn(f"Scope: stop {run_id}", session.before_answer)
        self.assertNotIn("YES", session.before_answer)
        self.assertEqual(
            session.snapshot,
            (
                0,
                (
                    ("Fetch", "running", "running"),
                    ("Parse", "pending", None),
                    ("Checkout", "pending", None),
                ),
            ),
        )
        self.assertIn("Stop requested.", session.output)
        audit = lines_starting(session.output, "WARNING: confirm")
        self.assertEqual(len(audit), 1, session.output)
        self.assertIn(f"confirm stop {run_id}", audit[0])
        self.assertEqual(
            observed(root, run_id),
            (
                1,
                (
                    ("Fetch", "stopping", "stopping"),
                    ("Parse", "pending", None),
                    ("Checkout", "pending", None),
                ),
            ),
        )

    @unittest.skipIf(PTY_SKIP is not None, PTY_SKIP or "")
    def test_yes_applies_a_retry_and_audits_the_ordinal_it_created(self):
        """The review found this path committing the retry and then dying."""

        root = seed.new_root()
        run_id = seed.seed_run(root)
        seed.seed_attempt(root, run_id, "Parse", status="passed", result="done")
        before = observed(root, run_id)

        session = tty_confirm.run(
            ["retry", run_id, "Parse", "--confirm"],
            env=terminal_env(root),
            answer=CONFIRM,
            on_prompt=snapshotter(root, run_id),
        )

        self.assertEqual(session.exit_code, errors.EXIT_OK, session.output)
        self.assertIn(f"Scope: retry {run_id} Parse", session.before_answer)
        self.assertEqual(session.snapshot, before, "nothing is applied before the answer")
        self.assertEqual(lines_starting(session.output, "ERROR: "), [])
        self.assertIn("Retry scheduled.", session.output)
        audit = lines_starting(session.output, "WARNING: confirm")
        self.assertEqual(len(audit), 1, session.output)
        self.assertEqual(audit[0], f"WARNING: confirm retry {run_id} Parse 2")
        with state.ReadStore(state.database_path(root)) as store:
            self.assertEqual(
                [row["status"] for row in store.attempts(run_id, "Parse")],
                ["passed", "pending"],
                "the retry row is durable and no third attempt was created",
            )

    @unittest.skipIf(PTY_SKIP is not None, PTY_SKIP or "")
    def test_a_negative_or_empty_answer_cancels_identically_for_every_verb(self):
        refusals = set()
        for verb in ("stop", "resume", "retry"):
            for answer in CANCELS:
                with self.subTest(verb=verb, answer=answer.strip() or "empty"):
                    root = seed.new_root()
                    run_id = seed.seed_run(root)
                    seed.seed_attempt(root, run_id, "Fetch", status="running")
                    argv = [verb, run_id, "--confirm"]
                    if verb == "retry":
                        argv.insert(2, "Parse")
                    before = snapshotter(root, run_id)()

                    session = tty_confirm.run(
                        argv,
                        env=terminal_env(root),
                        answer=answer,
                        on_prompt=snapshotter(root, run_id),
                    )

                    self.assertEqual(session.exit_code, errors.EXIT_FAILURE, session.output)
                    self.assertIn("Scope: ", session.before_answer)
                    failures = lines_starting(session.output, "ERROR: ")
                    self.assertEqual(len(failures), 1, session.output)
                    self.assertEqual(
                        failures[0],
                        f"ERROR: {verb} not applied: no confirmation was given.",
                    )
                    refusals.add(failures[0].split(" not applied: ", 1)[1])
                    self.assertEqual(lines_starting(session.output, "WARNING: confirm"), [])
                    self.assertEqual(observed(root, run_id), before)
        self.assertEqual(refusals, {"no confirmation was given."})


class InteractiveGateTests(unittest.TestCase):
    """``R30b``, ``R30d`` and ``R44``: the refusal precedes every store."""

    def test_confirm_without_a_terminal_is_refused(self):
        root = seed.new_root()
        run_id = seed.seed_run(root)
        seed.seed_attempt(root, run_id, "Fetch", status="running")
        before = content_pin(root)

        result = child(["stop", run_id, "--confirm"], root)

        self.assertEqual(result.returncode, errors.EXIT_USAGE, result.stderr)
        self.assertEqual(result.stdout, "")
        self.assertEqual(dismissed(result.stderr), [TTY_REQUIRED.rstrip()])
        self.assertNotIn("Scope: ", result.stdout + result.stderr)
        self.assertEqual(content_pin(root), before)
        self.assertEqual(observed(root, run_id)[0], 0)

    def test_an_absent_state_root_is_never_created(self):
        parent = seed.new_root()
        root = parent / "absent"
        result = child(["stop", "R1", "--confirm"], root)
        self.assertEqual(result.returncode, errors.EXIT_USAGE, result.stderr)
        self.assertEqual(dismissed(result.stderr), [TTY_REQUIRED.rstrip()])
        self.assertEqual(result.stdout, "")
        self.assertFalse(root.exists())
        self.assertEqual([entry.name for entry in parent.iterdir()], [])

    @unittest.skipIf(PTY_SKIP is not None, PTY_SKIP or "")
    def test_a_terminal_on_stdout_only_is_not_enough(self):
        root = seed.new_root()
        run_id = seed.seed_run(root)
        seed.seed_attempt(root, run_id, "Fetch", status="running")
        before = content_pin(root)

        invocation = tty_confirm.run_with_tty_stdout(
            ["stop", run_id, "--confirm"], env=terminal_env(root)
        )

        self.assertEqual(invocation.exit_code, errors.EXIT_USAGE, invocation.output)
        self.assertNotIn("Scope: ", invocation.output)
        self.assertEqual(lines_starting(invocation.output, "ERROR: "), [TTY_REQUIRED.rstrip("\n")])
        self.assertEqual(content_pin(root), before)

    def test_rotation_refuses_confirm_through_a_pipe(self):
        root = seed.new_root()
        run_id = seed.seed_run(root)
        seed.seed_attempt(root, run_id, "Fetch", status="passed", transcript=({"m": "x" * 64},))
        before = content_pin(root)

        code, out, err = invoke(("rotate-transcripts", "--confirm"), root)

        self.assertEqual(code, errors.EXIT_USAGE)
        self.assertEqual(out, "")
        self.assertEqual(dismissed(err), [ROTATION_REFUSES])
        self.assertEqual(content_pin(root), before)
        self.assertEqual([path.name for path in root.rglob("*.gz")], [])

    @unittest.skipIf(PTY_SKIP is not None, PTY_SKIP or "")
    def test_rotation_refuses_confirm_on_a_terminal_too(self):
        root = seed.new_root()
        run_id = seed.seed_run(root)
        seed.seed_attempt(root, run_id, "Fetch", status="passed", transcript=({"m": "x" * 64},))
        before = content_pin(root)

        session = tty_confirm.run(
            ["rotate-transcripts", "--confirm"],
            env=terminal_env(root),
            prompt=None,
            answer=None,
        )

        self.assertEqual(session.exit_code, errors.EXIT_USAGE, session.output)
        self.assertEqual(lines_starting(session.output, "ERROR: "), [ROTATION_REFUSES])
        self.assertEqual(content_pin(root), before)
        self.assertEqual([path.name for path in root.rglob("*.gz")], [])


class AuditLineTests(unittest.TestCase):
    """The audit ordinal comes from the writer, on every interpreter.

    The terminal rows above skip where no pty exists; this one pins the same
    seam directly, because the defect was an attribute the writer never had.
    """

    def setUp(self):
        self.root = seed.new_root()
        self.run = seed.seed_run(self.root)
        seed.seed_attempt(self.root, self.run, "Parse", status="passed", result="done")

    def test_the_audit_ordinal_is_the_newest_rank_of_the_step(self):
        with record.store_factory(self.root) as store:
            self.assertEqual(tokens.ordinal_of(store, self.run, "Parse"), 1)
            store.retry(self.run, "Parse")
            self.assertEqual(
                tokens.ordinal_of(store, self.run, "Parse"), 2, "a retry increments the ordinal"
            )

    def test_a_stepless_verb_audits_no_ordinal(self):
        with record.store_factory(self.root) as store:
            self.assertIsNone(tokens.ordinal_of(store, self.run, None))

    def test_every_applied_confirm_writes_exactly_one_audit_line(self):
        handler = logging.Handler()
        self.messages = []
        handler.emit = lambda item: self.messages.append(item.getMessage())
        logger = logging.getLogger(LOGGER_NAME)
        logger.addHandler(handler)
        logger.setLevel(logging.DEBUG)
        self.addCleanup(logger.removeHandler, handler)

        with record.store_factory(self.root) as store:
            tokens.audit("stop", self.run, "Parse", tokens.ordinal_of(store, self.run, "Parse"))
            tokens.audit("resume", self.run)
            store.retry(self.run, "Parse")
            tokens.audit("retry", self.run, "Parse", tokens.ordinal_of(store, self.run, "Parse"))

        self.assertEqual(
            self.messages,
            [
                f"confirm stop {self.run} Parse 1",
                f"confirm resume {self.run} - -",
                f"confirm retry {self.run} Parse 2",
            ],
        )


class TokenChannelTests(unittest.TestCase):
    """``R31`` and ``R32``: the token channel off a terminal, in-process."""

    def setUp(self):
        self.root = seed.new_root()
        self.run = seed.seed_run(self.root)

    def test_resume_with_a_token_clears_the_stop_request(self):
        seed.seed_attempt(self.root, self.run, "Fetch", status="running")
        with record.store_factory(self.root) as store:
            store.request_stop(self.run)
        self.assertEqual(observed(self.root, self.run)[0], 1)

        token = issue(self.root, self.run, "resume")
        code, out, err = invoke(("resume", self.run, "--token", token), self.root)

        self.assertEqual(code, errors.EXIT_OK)
        self.assertEqual(out, "Resume requested.\n")
        self.assertEqual(dismissed(err), [])
        stopped, steps = observed(self.root, self.run)
        self.assertEqual(stopped, 0)
        unfinished = [name for name, status, _attempt in steps if status != "passed"]
        self.assertEqual(unfinished[0], "Fetch")

    def test_retry_with_a_token_adds_an_ordinal_and_invalidates_downstream(self):
        seed.seed_attempt(self.root, self.run, "Fetch", status="passed")
        seed.seed_attempt(self.root, self.run, "Parse", status="passed", result="ok")
        seed.seed_attempt(self.root, self.run, "Checkout", status="passed", result="ok")

        token = issue(self.root, self.run, "retry", step="Parse")
        code, out, err = invoke(("retry", self.run, "Parse", "--token", token), self.root)

        self.assertEqual(code, errors.EXIT_OK)
        self.assertEqual(out, "Retry scheduled.\n")
        self.assertEqual(dismissed(err), [])
        with state.ReadStore(state.database_path(self.root)) as store:
            attempts = [(int(row["ordinal"]), row["status"]) for row in store.attempts(self.run, "Parse")]
            steps = {row["name"]: row["status"] for row in store.steps(self.run)}
            checkout = [row["status"] for row in store.attempts(self.run, "Checkout")]
        self.assertEqual(attempts, [(1, "passed"), (2, "pending")])
        self.assertEqual(steps["Parse"], "pending")
        self.assertEqual(steps["Checkout"], "pending")
        self.assertEqual(steps["Fetch"], "passed")
        self.assertEqual(checkout, ["invalidated"])


if __name__ == "__main__":
    unittest.main()
