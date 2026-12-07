"""Default-branch resolution in ``orchestration/delivery.py``.

Spec Part A section 11.1 amendment S1-16: delivery resolves the integration
branch through the chain *explicit argument*, ``git ls-remote --symref origin
HEAD``, ``git symbolic-ref refs/remotes/origin/HEAD``, then a coded
``DeliveryError`` - there is no branch-name literal and no silent default. The
same chain must deliver correctly on a clone whose default branch is ``main``
**and** on one whose default branch is ``master``.

Everything here is in memory: an injected ``git_fn`` answers every call, no real
repository is touched, no network call is made and no credential is read. The
only side effect is the temporary directory ``tempfile.mkdtemp`` creates for the
delivery worktree, which each test removes again.
"""

import ast
import re
import shutil
import unittest
from pathlib import Path

from orchestration import delivery

REPO_ROOT = Path(__file__).resolve().parent.parent
DELIVERY_PATH = REPO_ROOT / "orchestration" / "delivery.py"
SPEC_PATH = REPO_ROOT / "old_spec" / "acpgen_and_monitor.spec"

TASK_BRANCH = "task/acpgen-v2.3.0"
MERGED_SHA = "3f8a1c4d9e2b7a05c6d1e8f4b9a07c3d5e2f1a6b"
SHORT_SHA = MERGED_SHA[:8]
FIRST_BRANCH = "main"
SECOND_BRANCH = "master"
EXPLICIT_BRANCH = "integration"
RELEASE_TOKEN = "v2.3.0"

FORBIDDEN_BRANCH_WORDS = frozenset({FIRST_BRANCH, SECOND_BRANCH})
RESOLVER_FUNCTION = "resolve_integration_branch"
READ_ONLY_ARGV0 = {"branch", "status", "ls-remote", "symbolic-ref"}


class FakeResult:
    """The shape of a ``subprocess`` result: returncode, stdout, stderr."""

    def __init__(self, returncode=0, stdout="", stderr=""):
        self.returncode = returncode
        self.stdout = stdout
        self.stderr = stderr


class FakeGit:
    """An in-memory ``git``: records every argv and answers from a table."""

    DEFAULT_ANSWERS = {
        ("branch", "--show-current"): FakeResult(0, TASK_BRANCH + "\n"),
        ("status", "--porcelain"): FakeResult(0, ""),
        ("fetch", "origin"): FakeResult(0, ""),
        ("rev-parse", "HEAD"): FakeResult(0, MERGED_SHA + "\n"),
        ("rev-parse", "--short", "HEAD"): FakeResult(0, SHORT_SHA + "\n"),
    }

    def __init__(self, answers=None, raise_oserror=()):
        self.answers = dict(self.DEFAULT_ANSWERS)
        self.answers.update(answers or {})
        self.raise_oserror = set(raise_oserror)
        self.calls = []

    def __call__(self, workspace, *args, check=True):
        argv = tuple(args)
        self.calls.append(argv)
        if argv in self.raise_oserror:
            raise OSError("git: executable not found")
        result = self.answers.get(argv, FakeResult())
        if check and result.returncode != 0:
            raise delivery.DeliveryError(
                f"git {' '.join(argv)} failed: {result.stderr.strip()}"
            )
        return result

    def argvs(self):
        """Every recorded argv, in call order."""

        return list(self.calls)

    def commands(self, *prefix):
        """The recorded argvs starting with ``prefix``."""

        return [argv for argv in self.calls if argv[: len(prefix)] == prefix]


def _symref_output(name):
    """`git ls-remote --symref origin HEAD` output for a remote on ``name``."""

    return f"ref: refs/heads/{name}\tHEAD\n{MERGED_SHA}\tHEAD\n"


def _ls_remote_verify(name):
    """`git ls-remote origin <name>` output for a published ``name``."""

    return f"{MERGED_SHA}\trefs/heads/{name}\n"


def _merge_argv(ref):
    """The ``--no-ff`` merge argv delivery runs in the temporary worktree."""

    return ("merge", "--no-ff", ref, "-m", delivery.MERGE_MESSAGE.format(branch=TASK_BRANCH))


def _ref_targets(argvs):
    """The ``(sources, targets)`` branch names an argv list mentions as refs.

    ``origin/<name>`` and ``refs/...`` fields are sources, ``HEAD:<name>``
    pushes are targets; nothing else in an argv (paths, shas, messages) is
    considered, so a temporary directory name can never be mistaken for a
    branch.
    """

    sources, targets = set(), set()
    for argv in argvs:
        for field in argv:
            if field.startswith("origin/"):
                sources.add(field[len("origin/"):])
            elif field.startswith("HEAD:"):
                targets.add(field[len("HEAD:"):])
            elif field.startswith("refs/heads/") or field.startswith("refs/tags/"):
                targets.add(field)
    return sources, targets


def _discard_temp_worktree(fake):
    """Remove the directory ``tempfile.mkdtemp`` created for the worktree."""

    for argv in fake.commands("worktree", "add"):
        if len(argv) > 2:
            shutil.rmtree(argv[2], ignore_errors=True)


def _deliver(fake, **kwargs):
    """Run ``deliver`` against ``fake``; return ``(sha, log lines)``."""

    lines = []
    try:
        sha = delivery.deliver(REPO_ROOT, git_fn=fake, log=lines.append, **kwargs)
    finally:
        _discard_temp_worktree(fake)
    return sha, lines


def _deliver_error(case, fake, **kwargs):
    """Run ``deliver`` against ``fake``; return ``(DeliveryError, log lines)``."""

    lines = []
    try:
        with case.assertRaises(delivery.DeliveryError) as caught:
            delivery.deliver(REPO_ROOT, git_fn=fake, log=lines.append, **kwargs)
    finally:
        _discard_temp_worktree(fake)
    return caught.exception, lines


def _words(tree):
    """Every identifier and string word reachable from an AST node."""

    words = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            words.update(re.findall(r"[A-Za-z0-9_]+", node.value))
        elif isinstance(node, ast.Name):
            words.add(node.id)
        elif isinstance(node, ast.Attribute):
            words.add(node.attr)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            words.add(node.name)
            words.update(argument.arg for argument in node.args.args)
            words.update(argument.arg for argument in node.args.kwonlyargs)
        elif isinstance(node, ast.keyword) and node.arg:
            words.add(node.arg)
    return words


class ResolvedBranchDeliveryTests(unittest.TestCase):
    def _assert_delivered_on(self, name):
        fake = FakeGit(
            {
                delivery.LS_REMOTE_SYMREF: FakeResult(0, _symref_output(name)),
                ("ls-remote", "origin", name): FakeResult(0, _ls_remote_verify(name)),
            }
        )
        sha, lines = _deliver(fake)

        self.assertEqual(sha, MERGED_SHA)
        # 1. the branch was resolved from the probe, not from a literal
        self.assertIn(
            f"delivery: integration branch {name} (from git ls-remote --symref origin HEAD)",
            lines,
        )
        self.assertIn(("ls-remote", "--symref", "origin", "HEAD"), fake.argvs())
        self.assertNotIn(delivery.SYMBOLIC_REF_REMOTE_HEAD, fake.argvs())
        # 2. the temporary worktree starts at the resolved branch
        worktrees = fake.commands("worktree", "add")
        self.assertEqual(len(worktrees), 1)
        self.assertEqual(worktrees[0][3], f"origin/{name}")
        # 3. the --no-ff merge lands in that worktree
        self.assertIn(_merge_argv(f"origin/{TASK_BRANCH}"), fake.argvs())
        # 4. the only push goes to the resolved branch
        self.assertEqual([argv[2] for argv in fake.commands("push")], [f"HEAD:{name}"])
        # 5. the publication is verified against the resolved branch
        self.assertIn(("ls-remote", "origin", name), fake.argvs())
        self.assertIn(f"delivery: {name} pushed and verified at {SHORT_SHA}", lines)
        # 6. the local checkout follows the same branch
        self.assertIn(("checkout", name), fake.argvs())
        self.assertIn(("merge", "--ff-only", f"origin/{name}"), fake.argvs())
        # 7. the worktree is always removed and the run reports one branch
        self.assertEqual(len(fake.commands("worktree", "remove")), 1)
        self.assertEqual(
            lines[-1], f"delivery: {TASK_BRANCH} delivered to {name} ({SHORT_SHA})"
        )
        # 8. no other branch name appears as a ref source or target
        sources, targets = _ref_targets(fake.argvs())
        self.assertEqual(targets, {name})
        self.assertEqual(sources, {TASK_BRANCH, name})

    def test_ls_remote_symref_resolves_first_default_branch(self):
        self._assert_delivered_on(FIRST_BRANCH)

    def test_ls_remote_symref_resolves_second_default_branch(self):
        self._assert_delivered_on(SECOND_BRANCH)


class BranchResolutionChainTests(unittest.TestCase):
    def test_explicit_branch_argument_wins_over_ls_remote(self):
        fake = FakeGit(
            {
                # a decoy answer the explicit argument must override
                delivery.LS_REMOTE_SYMREF: FakeResult(0, _symref_output(FIRST_BRANCH)),
                ("ls-remote", "origin", EXPLICIT_BRANCH): FakeResult(
                    0, _ls_remote_verify(EXPLICIT_BRANCH)
                ),
            }
        )
        sha, lines = _deliver(fake, branch=EXPLICIT_BRANCH)

        self.assertEqual(sha, MERGED_SHA)
        self.assertIn(
            f"delivery: integration branch {EXPLICIT_BRANCH} (explicit argument)", lines
        )
        self.assertNotIn(delivery.LS_REMOTE_SYMREF, fake.argvs())
        self.assertNotIn(delivery.SYMBOLIC_REF_REMOTE_HEAD, fake.argvs())
        self.assertEqual(
            [argv[2] for argv in fake.commands("push")], [f"HEAD:{EXPLICIT_BRANCH}"]
        )
        self.assertIn(("ls-remote", "origin", EXPLICIT_BRANCH), fake.argvs())
        self.assertEqual(
            fake.commands("worktree", "add")[0][3], f"origin/{EXPLICIT_BRANCH}"
        )

    def test_symbolic_ref_used_when_ls_remote_names_no_branch(self):
        spellings = (
            f"refs/remotes/origin/{SECOND_BRANCH}",  # long form
            f"origin/{SECOND_BRANCH}",  # --short form
        )
        for spelling in spellings:
            with self.subTest(spelling=spelling):
                fake = FakeGit(
                    {
                        # a detached remote HEAD: a sha line and no "ref:" line
                        delivery.LS_REMOTE_SYMREF: FakeResult(0, f"{MERGED_SHA}\tHEAD\n"),
                        delivery.SYMBOLIC_REF_REMOTE_HEAD: FakeResult(0, spelling + "\n"),
                        ("ls-remote", "origin", SECOND_BRANCH): FakeResult(
                            0, _ls_remote_verify(SECOND_BRANCH)
                        ),
                    }
                )
                sha, lines = _deliver(fake)

                self.assertEqual(sha, MERGED_SHA)
                self.assertIn(
                    ("symbolic-ref", "--short", "refs/remotes/origin/HEAD"),
                    fake.argvs(),
                )
                self.assertIn(
                    f"delivery: integration branch {SECOND_BRANCH} "
                    f"(from git symbolic-ref --short refs/remotes/origin/HEAD)",
                    lines,
                )
                self.assertEqual(
                    [argv[2] for argv in fake.commands("push")],
                    [f"HEAD:{SECOND_BRANCH}"],
                )
                self.assertIn(("ls-remote", "origin", SECOND_BRANCH), fake.argvs())

    def test_unresolvable_branch_fails_closed_and_changes_nothing(self):
        cases = {
            "no ref line, symbolic-ref refuses": {
                delivery.LS_REMOTE_SYMREF: FakeResult(0, f"{MERGED_SHA}\tHEAD\n"),
                delivery.SYMBOLIC_REF_REMOTE_HEAD: FakeResult(
                    1, "", "fatal: ref refs/remotes/origin/HEAD is not a symbolic ref\n"
                ),
            },
            "git missing": {},
        }
        for label, answers in cases.items():
            with self.subTest(case=label):
                fake = FakeGit(
                    answers,
                    raise_oserror=() if answers else (
                        delivery.LS_REMOTE_SYMREF,
                        delivery.SYMBOLIC_REF_REMOTE_HEAD,
                    ),
                )
                error, lines = _deliver_error(self, fake)

                self.assertIn(delivery.BRANCH_UNRESOLVED, str(error))
                self.assertIn("ls-remote --symref origin HEAD", str(error))
                self.assertIn("symbolic-ref --short refs/remotes/origin/HEAD", str(error))
                self.assertEqual(lines, [], "a resolution failure logs nothing")
                # only the read-only pre-flight ran, and only once
                self.assertEqual(
                    fake.argvs(),
                    [("branch", "--show-current"), ("status", "--porcelain")]
                    + [
                        probe
                        for probe in (
                            delivery.LS_REMOTE_SYMREF,
                            delivery.SYMBOLIC_REF_REMOTE_HEAD,
                        )
                    ],
                )
                self.assertEqual(fake.commands("fetch"), [])
                self.assertEqual(fake.commands("worktree"), [])
                self.assertEqual(fake.commands("merge"), [])
                self.assertEqual(fake.commands("push"), [])
                self.assertEqual(fake.commands("tag"), [])
                for argv in fake.argvs():
                    self.assertIn(argv[0], READ_ONLY_ARGV0)


class ResolutionSourceScanTests(unittest.TestCase):
    def test_no_branch_name_literal_in_the_resolution_path(self):
        tree = ast.parse(DELIVERY_PATH.read_text(encoding="utf-8"))

        self.assertEqual(
            sorted(_words(tree) & FORBIDDEN_BRANCH_WORDS),
            [],
            "orchestration/delivery.py may not name a branch anywhere",
        )

        functions = {
            node.name: node
            for node in tree.body
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        }
        self.assertIn(RESOLVER_FUNCTION, functions)
        resolver_words = _words(functions[RESOLVER_FUNCTION])
        self.assertEqual(sorted(resolver_words & FORBIDDEN_BRANCH_WORDS), [])
        for probe in (delivery.LS_REMOTE_SYMREF, delivery.SYMBOLIC_REF_REMOTE_HEAD):
            self.assertEqual(
                {field for field in probe if field in FORBIDDEN_BRANCH_WORDS}, set()
            )

    def test_spec_version_regex_is_frozen_and_matches_one_row(self):
        self.assertEqual(
            delivery.SPEC_VERSION_RE.pattern,
            r"^\|\s*Version\s*\|\s*v(\d+\.\d+\.\d+)\s*\|",
        )
        self.assertTrue(delivery.SPEC_VERSION_RE.flags & re.IGNORECASE)
        self.assertTrue(delivery.SPEC_VERSION_RE.flags & re.MULTILINE)

        text = SPEC_PATH.read_text(encoding="utf-8")
        matched = [
            line for line in text.splitlines() if delivery.SPEC_VERSION_RE.match(line)
        ]
        self.assertEqual(
            len(matched), 1, "exactly one Version row may carry the release token"
        )
        first_version_row = next(
            line
            for line in text.splitlines()
            if line.replace("|", " ").split()[:1] == ["Version"]
        )
        self.assertEqual(matched[0], first_version_row)
        self.assertEqual(
            delivery.SPEC_VERSION_RE.match(matched[0]).group(1), RELEASE_TOKEN[1:]
        )
        self.assertEqual(delivery.spec_release(REPO_ROOT), RELEASE_TOKEN)
        self.assertIsNone(delivery.spec_release(REPO_ROOT / "missing"))


class DeliveryEdgeCaseTests(unittest.TestCase):
    def test_no_push_merges_without_pushing_or_verifying(self):
        fake = FakeGit(
            {delivery.LS_REMOTE_SYMREF: FakeResult(0, _symref_output(FIRST_BRANCH))}
        )
        sha, lines = _deliver(fake, push=False)

        self.assertEqual(sha, MERGED_SHA)
        self.assertIn(_merge_argv(f"origin/{TASK_BRANCH}"), fake.argvs())
        self.assertEqual(fake.commands("push"), [])
        self.assertNotIn(("ls-remote", "origin", FIRST_BRANCH), fake.argvs())
        self.assertEqual(fake.commands("checkout"), [])
        self.assertIn(f"delivery: merged locally at {SHORT_SHA} (--no-push)", lines)
        self.assertEqual(len(fake.commands("worktree", "remove")), 1)

    def test_release_branch_and_tag_created_at_the_merged_commit(self):
        fake = FakeGit(
            {
                delivery.LS_REMOTE_SYMREF: FakeResult(0, _symref_output(FIRST_BRANCH)),
                ("ls-remote", "origin", FIRST_BRANCH): FakeResult(
                    0, _ls_remote_verify(FIRST_BRANCH)
                ),
                ("rev-parse", "--verify", f"refs/heads/{RELEASE_TOKEN}"): FakeResult(
                    1, "", "fatal: Needed a single revision\n"
                ),
                ("rev-parse", "--verify", f"refs/tags/{RELEASE_TOKEN}"): FakeResult(
                    1, "", "fatal: Needed a single revision\n"
                ),
            }
        )
        sha, lines = _deliver(fake, release=RELEASE_TOKEN)

        self.assertEqual(sha, MERGED_SHA)
        self.assertIn(("branch", RELEASE_TOKEN, MERGED_SHA), fake.argvs())
        self.assertIn(
            ("tag", "-a", RELEASE_TOKEN, MERGED_SHA, "-m", f"Release {RELEASE_TOKEN}"),
            fake.argvs(),
        )
        self.assertIn(("push", "origin", f"refs/heads/{RELEASE_TOKEN}"), fake.argvs())
        self.assertIn(("push", "origin", f"refs/tags/{RELEASE_TOKEN}"), fake.argvs())
        self.assertIn(
            f"delivery: release {RELEASE_TOKEN} created at {SHORT_SHA} "
            f"(branch + annotated tag)",
            lines,
        )

    def test_release_refuses_to_overwrite_an_existing_ref(self):
        for existing in (f"refs/heads/{RELEASE_TOKEN}", f"refs/tags/{RELEASE_TOKEN}"):
            with self.subTest(existing=existing):
                answers = {
                    delivery.LS_REMOTE_SYMREF: FakeResult(0, _symref_output(FIRST_BRANCH)),
                    ("ls-remote", "origin", FIRST_BRANCH): FakeResult(
                        0, _ls_remote_verify(FIRST_BRANCH)
                    ),
                    ("rev-parse", "--verify", f"refs/heads/{RELEASE_TOKEN}"): FakeResult(
                        1, "", "fatal: Needed a single revision\n"
                    ),
                    ("rev-parse", "--verify", f"refs/tags/{RELEASE_TOKEN}"): FakeResult(
                        1, "", "fatal: Needed a single revision\n"
                    ),
                }
                answers[("rev-parse", "--verify", existing)] = FakeResult(
                    0, MERGED_SHA + "\n"
                )
                fake = FakeGit(answers)
                error, lines = _deliver_error(self, fake, release=RELEASE_TOKEN)

                self.assertIn("refusing to overwrite", str(error))
                self.assertIn(existing, str(error))
                self.assertEqual(
                    set(fake.commands("branch")), {("branch", "--show-current")}
                )
                self.assertEqual(fake.commands("tag"), [])
                self.assertEqual(
                    [argv for argv in fake.commands("push") if RELEASE_TOKEN in argv[-1]],
                    [],
                )
                self.assertNotIn(
                    f"delivery: release {RELEASE_TOKEN} created at {SHORT_SHA} "
                    f"(branch + annotated tag)",
                    lines,
                )

    def test_missing_remote_task_branch_merges_the_local_branch(self):
        fake = FakeGit(
            {
                delivery.LS_REMOTE_SYMREF: FakeResult(0, _symref_output(SECOND_BRANCH)),
                ("ls-remote", "origin", SECOND_BRANCH): FakeResult(
                    0, _ls_remote_verify(SECOND_BRANCH)
                ),
                ("rev-parse", "--verify", "--quiet", f"origin/{TASK_BRANCH}"): FakeResult(
                    1, "", ""
                ),
            }
        )
        sha, lines = _deliver(fake)

        self.assertEqual(sha, MERGED_SHA)
        self.assertIn(_merge_argv(TASK_BRANCH), fake.argvs())
        self.assertIn(
            f"delivery: origin/{TASK_BRANCH} not found on origin; merging the local "
            f"branch {TASK_BRANCH} (push the task branch first to deliver the remote one)",
            lines,
        )


if __name__ == "__main__":
    unittest.main()
