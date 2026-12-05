"""The two-phase token channel end to end (``R30``) and the surface it sits in (``R35``).

The invariant: a valid single-use token is the whole authorisation, on a
terminal and off it. The mutation applies, the run state moves to ``stopping``,
stdout carries the confirmation and nothing else, and no ``confirm`` audit line
is written - the audit belongs to the ``D-1`` challenge, which a token
bypasses. The command line advertises the twelve verbs and no others, the
module form is the same surface, and an unknown verb is misuse (exit code 2)
rather than a failure.

Read verbs and the token pair run in-process against a temporary state root from
``tests/support/seed.py``. The terminal variant needs a real pseudo-terminal and
is skipped on the venv interpreter; the installed console script is asserted
where it resolves, which is that same venv.
"""

import contextlib
import io
import os
from pathlib import Path
import shutil
import subprocess
import sys
import unittest

import support.seed as seed
import support.tty_confirm as tty_confirm
from achat import cli, errors
from achat.monitoring import state

REPO_ROOT = Path(__file__).resolve().parent.parent
PTY_SKIP = tty_confirm.unavailable_reason()
SUBCOMMANDS = (
    "runs",
    "status",
    "show",
    "transcript",
    "stop",
    "resume",
    "retry",
    "rotate-transcripts",
    "issue-token",
    "monitor",
    "mcp",
)
FORBIDDEN = ("purge", "report", "interrupt", "seed", "reset", "export")
TOKEN_PREFIX = "Token: "
AUDIT_PREFIX = "WARNING: confirm"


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


def issue(argv, root):
    """Issue a token through the CLI and return its printed value."""

    code, out, err = invoke(argv, root)
    if code != errors.EXIT_OK:
        raise AssertionError(f"issue-token failed: {code} {out!r} {err!r}")
    for line in out.splitlines():
        if line.startswith(TOKEN_PREFIX):
            return line[len(TOKEN_PREFIX):]
    raise AssertionError(f"no token on stdout: {out!r}")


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


def step_status(root, run_id):
    """The stored status of every step of a run, read-only."""

    with state.ReadStore(state.database_path(root)) as store:
        return {row["name"]: row["status"] for row in store.steps(run_id)}


def stopped(root, run_id):
    """The stored stop flag of a run, read-only."""

    with state.ReadStore(state.database_path(root)) as store:
        return int(store.run(run_id)["stopped"])


def audit_lines(text):
    """The ``D-1`` audit lines of one rendered stream."""

    return [line for line in text.replace("\r\n", "\n").splitlines() if line.startswith(AUDIT_PREFIX)]


def choices(help_text):
    """The subcommand names of an ``argparse`` help text."""

    for line in help_text.splitlines():
        if "{" in line and "}" in line:
            inside = line[line.index("{") + 1:line.index("}")]
            return {name.strip() for name in inside.split(",") if name.strip()}
    return set()


def console_script():
    """The installed ``achat`` console script, or ``None`` when it is absent."""

    beside = Path(sys.executable).parent / ("achat.exe" if os.name == "nt" else "achat")
    if beside.is_file():
        return beside
    found = shutil.which("achat")
    return Path(found) if found else None


class TokenChannelTests(unittest.TestCase):
    """A valid token applies the mutation and needs no confirmation."""

    def setUp(self):
        self.root = seed.new_root()
        self.run = seed.seed_run(self.root)
        seed.seed_attempt(self.root, self.run, "Fetch", status="running")

    def test_stop_with_a_valid_token_off_a_terminal(self):
        token = issue(("issue-token", self.run, "stop"), self.root)
        code, out, err = invoke(("stop", self.run, "--token", token), self.root)
        self.assertEqual(code, errors.EXIT_OK)
        self.assertEqual(out, "Stop requested.\n")
        self.assertEqual(dismissed(err), [])
        self.assertEqual(stopped(self.root, self.run), 1)
        self.assertEqual(step_status(self.root, self.run)["Fetch"], "stopping")
        log = (self.root / state.LOG_NAME).read_text(encoding="utf-8")
        self.assertNotIn("confirm", log)

    def test_stop_with_a_valid_token_twice_is_refused(self):
        token = issue(("issue-token", self.run, "stop"), self.root)
        self.assertEqual(invoke(("stop", self.run, "--token", token), self.root)[0], errors.EXIT_OK)
        code, out, err = invoke(("stop", self.run, "--token", token), self.root)
        self.assertEqual(code, errors.EXIT_FAILURE)
        self.assertEqual(out, "")
        self.assertEqual(
            dismissed(err),
            ["ERROR: stop not applied: no valid, unused, unexpired operator token."],
        )

    @unittest.skipIf(PTY_SKIP is not None, PTY_SKIP or "")
    def test_stop_with_a_valid_token_on_a_terminal_never_prompts(self):
        token = issue(("issue-token", self.run, "stop"), self.root)
        session = tty_confirm.run(
            ["stop", self.run, "--token", token],
            env=dict(os.environ, ACHAT_STATE_DIR=str(self.root)),
            prompt=None,
            answer=None,
        )
        self.assertEqual(session.exit_code, errors.EXIT_OK)
        self.assertNotIn("Scope: ", session.output)
        self.assertIn("Stop requested.", session.output)
        self.assertEqual(audit_lines(session.output), [])
        self.assertEqual(step_status(self.root, self.run)["Fetch"], "stopping")


class HelpSurfaceTests(unittest.TestCase):
    """The help names the twelve verbs; nothing else is reachable."""

    def test_the_help_lists_the_twelve_verbs_and_no_others(self):
        root = seed.new_root()
        code, out, err = invoke(("--help",), root)
        self.assertEqual(code, errors.EXIT_OK)
        self.assertEqual(dismissed(err), [])
        self.assertEqual(choices(out), set(SUBCOMMANDS))
        for forbidden in FORBIDDEN:
            with self.subTest(verb=forbidden):
                self.assertNotIn(forbidden, out)
        for verb in SUBCOMMANDS:
            with self.subTest(verb=verb):
                self.assertIn(verb, out)

    def test_an_unknown_verb_is_misuse(self):
        root = seed.new_root()
        code, out, err = invoke(("bogus",), root)
        self.assertEqual(code, errors.EXIT_USAGE)
        self.assertEqual(out, "")
        self.assertTrue(err.startswith("usage: achat"), err)
        self.assertNotIn("Traceback", err)
        reported = [line for line in err.splitlines() if line.startswith("achat: error:")]
        self.assertEqual(len(reported), 1)
        self.assertIn("invalid choice: 'bogus'", reported[0])

    def test_the_module_form_matches_the_installed_script(self):
        script = console_script()
        if script is None:
            self.skipTest("no installed achat console script for this interpreter")
        environment = dict(os.environ)
        environment["PYTHONDONTWRITEBYTECODE"] = "1"
        environment[state.STATE_DIR_VARIABLE] = str(seed.new_root())
        installed = subprocess.run(
            [str(script), "--help"],
            cwd=str(REPO_ROOT),
            env=environment,
            capture_output=True,
            text=True,
            timeout=120,
        )
        module = subprocess.run(
            [sys.executable, "-B", "-m", "achat", "--help"],
            cwd=str(REPO_ROOT),
            env=environment,
            capture_output=True,
            text=True,
            timeout=120,
        )
        self.assertEqual(installed.returncode, errors.EXIT_OK, installed.stderr)
        self.assertEqual(module.returncode, errors.EXIT_OK, module.stderr)
        self.assertEqual(choices(installed.stdout), set(SUBCOMMANDS))
        self.assertEqual(choices(installed.stdout), choices(module.stdout))


if __name__ == "__main__":
    unittest.main()
