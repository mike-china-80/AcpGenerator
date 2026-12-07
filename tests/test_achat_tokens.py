"""Token issuance, the refusal shape and the rotation gate (``R16``, ``R17``, ``R18``).

The invariant: a control token is printed once, only its sha256 is persisted,
and every way of presenting a token that is absent, empty, unknown, expired,
reused or out of scope produces the *same* single ``ERROR: `` line at exit code
1 - never a token echo, never a path, never a second line. Misuse of the
issuing syntax is exit code 2 with no token on stdout, and rotation is free
only as ``--dry-run``, which writes nothing.

Every case runs the CLI in-process through ``achat.cli.main`` against its own
temporary state root built by ``tests/support/seed.py``; nothing is written into
the repository. ``SystemExit`` is captured because ``argparse`` exits by itself
on a malformed command line, and the recorded code is the process code.
"""

import contextlib
import io
import os
import unittest
from unittest import mock

import support.seed as seed
from achat import cli, errors
from achat.monitoring import record, state, tokens, transcripts

TOKEN_PREFIX = "Token: "
REFUSAL = "ERROR: stop not applied: no valid, unused, unexpired operator token."
ROTATION_REFUSAL = (
    "ERROR: rotate-transcripts not applied: no valid, unused, unexpired operator token."
)
COLUMNS = 80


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


def read_tokens(root, run_id):
    """The token rows of a run, read through the read-only store."""

    with state.ReadStore(state.database_path(root)) as store:
        return [dict(row) for row in store.tokens(run_id)]


def database_bytes(root):
    """The raw bytes of the state database, to prove what was persisted."""

    return state.database_path(root).read_bytes()


def pin(root):
    """The entry set and bytes of every file under ``root``."""

    pinned = {}
    for path in sorted(root.rglob("*")):
        if path.is_file():
            pinned[path.relative_to(root).as_posix()] = path.read_bytes()
    return pinned


def housekeeping(name):
    """The log and the per-run lock file: touched by any verb, never content."""

    return name == state.LOG_NAME or name.endswith(state.LOCK_SUFFIX)


def dismissed(text):
    """The rendered stderr lines, without the mount's permission warnings.

    A mutating verb first reads the state root's modes (``R36``) and warns when
    the filesystem does not enforce owner-only access; that line belongs to the
    permission row, not to the token contract this module proves.
    """

    normalised = text.replace("\r\n", "\n")
    return [
        line
        for line in normalised.splitlines()
        if line and not line.startswith("WARNING: permissions")
    ]


class IssueTokenTests(unittest.TestCase):
    """``issue-token`` prints the value once and persists its digest alone."""

    def setUp(self):
        self.root = seed.new_root()
        self.run = seed.seed_run(self.root)

    def test_issued_token_prints_four_lines_and_stores_only_its_digest(self):
        code, out, err = invoke(
            ("issue-token", self.run, "retry", "--etape", "Parse", "--ttl", "1"), self.root
        )
        self.assertEqual(code, errors.EXIT_OK)
        self.assertEqual(dismissed(err), [])
        lines = out.splitlines()
        self.assertEqual(len(lines), 4)
        self.assertTrue(lines[0].startswith(TOKEN_PREFIX))
        token = lines[0][len(TOKEN_PREFIX):]
        self.assertEqual(lines[1], f"Scope: retry {self.run} Parse")
        self.assertEqual(lines[2], "Expires: in 1s")
        self.assertEqual(lines[3], f"Next: retry {self.run} Parse --token {token}")

        rows = read_tokens(self.root, self.run)
        self.assertEqual([row["id"] for row in rows], [tokens.digest(token)])
        self.assertNotIn(token, [row["id"] for row in rows])
        stored = database_bytes(self.root)
        self.assertNotIn(token.encode("utf-8"), stored)
        self.assertIn(tokens.digest(token).encode("ascii"), stored)
        self.assertEqual(rows[0]["action"], "retry")
        self.assertEqual(rows[0]["step"], "Parse")
        self.assertEqual(rows[0]["used"], 0)

    def test_an_issued_token_never_starts_with_a_dash(self):
        """``--token <value>`` must work exactly as ``Next:`` prints it."""

        with mock.patch.object(
            tokens.secrets, "token_urlsafe", side_effect=["-dash-leading", "plain-value"]
        ):
            code, out, err = invoke(("issue-token", self.run, "stop"), self.root)
        self.assertEqual(code, errors.EXIT_OK)
        self.assertEqual(dismissed(err), [])
        token = out.splitlines()[0][len(TOKEN_PREFIX):]
        self.assertEqual(token, "plain-value")
        self.assertEqual(read_tokens(self.root, self.run)[0]["id"], tokens.digest(token))

    def test_the_regeneration_is_bounded_and_still_dash_free(self):
        """A generator that always returns a dash must terminate, not spin."""

        with mock.patch.object(tokens.secrets, "token_urlsafe", return_value="-always-dash"):
            code, out, err = invoke(("issue-token", self.run, "stop"), self.root)
        self.assertEqual(code, errors.EXIT_OK)
        self.assertEqual(dismissed(err), [])
        token = out.splitlines()[0][len(TOKEN_PREFIX):]
        self.assertFalse(token.startswith("-"))
        self.assertTrue(token)

    def test_retry_without_etape_is_misuse(self):
        code, out, err = invoke(("issue-token", self.run, "retry"), self.root)
        self.assertEqual(code, errors.EXIT_USAGE)
        self.assertEqual(out, "")
        self.assertEqual(dismissed(err), ["ERROR: retry needs --etape"])
        self.assertEqual(read_tokens(self.root, self.run), [])

    def test_etape_is_meaningless_for_stop(self):
        code, out, err = invoke(
            ("issue-token", self.run, "stop", "--etape", "E2"), self.root
        )
        self.assertEqual(code, errors.EXIT_USAGE)
        self.assertEqual(out, "")
        self.assertEqual(dismissed(err), ["ERROR: --etape is meaningless for stop"])
        self.assertEqual(read_tokens(self.root, self.run), [])

    def test_ttl_must_be_a_positive_integer(self):
        for ttl in ("0", "-5"):
            with self.subTest(ttl=ttl):
                code, out, err = invoke(
                    ("issue-token", self.run, "retry", "--etape", "Parse", "--ttl", ttl),
                    self.root,
                )
                self.assertEqual(code, errors.EXIT_USAGE)
                self.assertEqual(out, "")
                self.assertNotIn(TOKEN_PREFIX, out)
                self.assertEqual(dismissed(err), ["ERROR: --ttl must be a positive integer"])
        self.assertEqual(read_tokens(self.root, self.run), [])

    def test_ttl_one_is_accepted(self):
        code, out, err = invoke(
            ("issue-token", self.run, "retry", "--etape", "Parse", "--ttl", "1"), self.root
        )
        self.assertEqual(code, errors.EXIT_OK)
        self.assertEqual(dismissed(err), [])
        self.assertIn("Expires: in 1s\n", out)
        self.assertEqual(len(read_tokens(self.root, self.run)), 1)


class RefusalShapeTests(unittest.TestCase):
    """Six token failures, one byte-identical refusal line, exit code 1."""

    def setUp(self):
        self.root = seed.new_root()
        self.run = seed.seed_run(self.root)
        seed.seed_attempt(self.root, self.run, "Fetch", status="running")

    def _issue(self, action, value, step=None, ttl=300):
        """Store the digest of a known token value through the writer."""

        with record.store_factory(self.root) as store:
            store.issue_token(tokens.digest(value), self.run, action, step=step, ttl=ttl)

    def test_absent_empty_unknown_expired_reused_and_wrong_scope_are_identical(self):
        self._issue("stop", "expired-value", ttl=-1)
        self._issue("stop", "reuse-value")
        self._issue("resume", "scope-value")
        self.assertEqual(invoke(("stop", self.run, "--token", "reuse-value"), self.root)[0], 0)

        cases = {
            "absent": ("stop", self.run),
            "empty": ("stop", self.run, "--token", ""),
            "unknown": ("stop", self.run, "--token", "not-a-token"),
            "expired": ("stop", self.run, "--token", "expired-value"),
            "reused": ("stop", self.run, "--token", "reuse-value"),
            "wrong-scope": ("stop", self.run, "--token", "scope-value"),
        }
        observed = {}
        for name, argv in cases.items():
            with self.subTest(case=name):
                code, out, err = invoke(argv, self.root)
                self.assertEqual(code, errors.EXIT_FAILURE)
                self.assertEqual(out, "")
                self.assertEqual(dismissed(err), [REFUSAL])
                for line in dismissed(err):
                    self.assertLessEqual(len(line), COLUMNS)
                observed[name] = "\n".join(dismissed(err))
        self.assertEqual(len(set(observed.values())), 1)

    def test_no_refusal_echoes_the_token(self):
        self._issue("stop", "expired-value", ttl=-1)
        for value in ("expired-value", "not-a-token", "scope-value"):
            with self.subTest(value=value):
                _code, out, err = invoke(("stop", self.run, "--token", value), self.root)
                self.assertNotIn(value, out + err)
                self.assertNotIn(str(self.root), out + err)

    def test_a_wrong_step_scope_is_refused(self):
        self._issue("retry", "step-scoped", step="Parse")
        code, out, err = invoke(
            ("retry", self.run, "Checkout", "--token", "step-scoped"), self.root
        )
        self.assertEqual(code, errors.EXIT_FAILURE)
        self.assertEqual(out, "")
        self.assertEqual(
            dismissed(err),
            ["ERROR: retry not applied: no valid, unused, unexpired operator token."],
        )


class TokenScopeBindingTests(unittest.TestCase):
    """A token is bound to the run, the verb and the step it was issued for.

    The review found a token issued for one run applying to another: the run was
    not part of the scope the writer checked. These rows pin the binding, and pin
    that the cross-run refusal is the same single line as every other refusal.
    """

    def setUp(self):
        self.root = seed.new_root()
        self.first = seed.seed_run(self.root)
        self.second = seed.seed_run(self.root)
        with record.store_factory(self.root) as store:
            self.value = tokens.issue(store, self.first, "stop")

    def test_a_token_issued_for_one_run_is_refused_for_another(self):
        code, out, err = invoke(("stop", self.second, "--token", self.value), self.root)
        self.assertEqual(code, errors.EXIT_FAILURE)
        self.assertEqual(out, "")
        self.assertEqual(dismissed(err), [REFUSAL])
        with state.ReadStore(state.database_path(self.root)) as store:
            self.assertEqual(int(store.run(self.second)["stopped"]), 0)
            self.assertEqual(int(store.run(self.first)["stopped"]), 0)
        self.assertEqual([row["used"] for row in read_tokens(self.root, self.first)], [0])

    def test_the_same_token_still_applies_to_its_own_run_once(self):
        code, out, _err = invoke(("stop", self.first, "--token", self.value), self.root)
        self.assertEqual(code, errors.EXIT_OK)
        self.assertEqual(out.splitlines()[-1], "Stop requested.")
        with state.ReadStore(state.database_path(self.root)) as store:
            self.assertEqual(int(store.run(self.first)["stopped"]), 1)
        code, _out, err = invoke(("stop", self.first, "--token", self.value), self.root)
        self.assertEqual(code, errors.EXIT_FAILURE)
        self.assertEqual(dismissed(err), [REFUSAL])

    def test_the_cross_run_refusal_is_byte_identical_to_an_unknown_token(self):
        _code, _out, cross_run = invoke(("stop", self.second, "--token", self.value), self.root)
        _code, _out, unknown = invoke(("stop", self.second, "--token", "not-a-token"), self.root)
        self.assertEqual(dismissed(cross_run), dismissed(unknown))

    def test_a_retry_token_is_bound_to_its_run_and_its_step(self):
        with record.store_factory(self.root) as store:
            scoped = tokens.issue(store, self.first, "retry", step="Parse")
        for argv in (
            ("retry", self.second, "Parse", "--token", scoped),
            ("retry", self.first, "Checkout", "--token", scoped),
        ):
            with self.subTest(argv=argv[:3]):
                code, out, err = invoke(argv, self.root)
                self.assertEqual(code, errors.EXIT_FAILURE)
                self.assertEqual(out, "")
                self.assertEqual(
                    dismissed(err),
                    ["ERROR: retry not applied: no valid, unused, unexpired operator token."],
                )


class ChannelMisuseTests(unittest.TestCase):
    """The two channels are exclusive; mixing them is misuse, not a refusal."""

    def test_token_together_with_confirm_is_misuse(self):
        root = seed.new_root()
        run = seed.seed_run(root)
        code, out, err = invoke(("stop", run, "--token", "T", "--confirm"), root)
        self.assertEqual(code, errors.EXIT_USAGE)
        self.assertEqual(out, "")
        self.assertEqual(dismissed(err), ["ERROR: --token and --confirm cannot be combined"])
        with state.ReadStore(state.database_path(root)) as store:
            self.assertEqual(int(store.run(run)["stopped"]), 0)


class RotationGateTests(unittest.TestCase):
    """``rotate-transcripts`` needs a token, except as a free ``--dry-run``."""

    def setUp(self):
        self.root = seed.new_root()
        self.run = seed.seed_run(self.root)
        seed.seed_attempt(self.root, self.run, "Fetch", status="passed", transcript=({"m": "x" * 64},))

    def test_rotation_without_a_token_is_refused(self):
        code, out, err = invoke(("rotate-transcripts",), self.root)
        self.assertEqual(code, errors.EXIT_FAILURE)
        self.assertEqual(out, "")
        self.assertEqual(dismissed(err), [ROTATION_REFUSAL])
        self.assertEqual([path.name for path in self.root.rglob("*.gz")], [])

    def test_dry_run_needs_no_token_and_writes_nothing(self):
        before = pin(self.root)
        code, out, err = invoke(("rotate-transcripts", "--dry-run", "--max-bytes", "1"), self.root)
        self.assertEqual(code, errors.EXIT_OK)
        self.assertEqual(dismissed(err), [])
        self.assertIn("--dry-run wrote nothing.", out)
        after = pin(self.root)

        content = {name: data for name, data in after.items() if not housekeeping(name)}
        original = {name: data for name, data in before.items() if not housekeeping(name)}
        self.assertEqual(content, original)
        appeared = {name for name in after if name not in before and not housekeeping(name)}
        self.assertEqual(appeared, set())
        self.assertEqual([path.name for path in self.root.rglob("*.gz")], [])
        stored = transcripts.transcript_path(self.root, self.run, "Fetch", 1)
        self.assertTrue(stored.is_file())


if __name__ == "__main__":
    unittest.main()
