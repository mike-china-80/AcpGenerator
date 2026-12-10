"""The task branch of `R-OG-21`: created first, refused cleanly, shown.

Three limbs, and each one is asserted where it acts:

* **the creation** (`R-OG-21.1`): the branch is created from the resolved
  default's tip **before** the run exists, a name derived from the request, an
  explicit name replacing it, and a taken name suffixed with the run id while
  every existing branch stays where it was;
* **the refusals** (`R-OG-21.2`): a dirty tree, another run on this checkout and
  an unreachable `origin` each raise one sentence and leave the branch list, the
  run count and every child after the refusal untouched - the refusal is asserted
  by the calls that did **not** happen, so a refusal that fetched anyway reddens;
* **the branch of a run** (`R-OG-21.1`, `R-OG-21.3`): stored with the run, refused
  twice on one branch, refused on a resume from another checkout naming both, and
  rendered on the run page.

Every `git` call goes through a **stub** that records its argv and answers from a
script (:class:`StubGit`), so the module never touches this worktree's own
repository and no test asserts a live branch.
"""

import contextlib
import gc
import io
import json
import os
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

import support.seed_orchestration as seeder  # noqa: E402
import support.web_fixtures as fixtures  # noqa: E402
from orchestration import __main__ as console  # noqa: E402
from orchestration import bridge, delivery, state  # noqa: E402
from orchestration.state import Store, WorkflowError  # noqa: E402

STEPS = [("plan", []), ("implement", [])]

#: The default branch the stub's `ls-remote --symref` names, and its tip.
DEFAULT_BRANCH = "main"
TIP = "0f1e2d3c4b5a69788796a5b4c3d2e1f00a1b2c3d"

#: A refusal that names a path is a refusal an operator cannot act on: a Windows
#: drive, a POSIX absolute path or a home directory each reddens every refusal row.
PATH_SHAPED = re.compile(r"/mnt/|/home/|[A-Za-z]:\\\\|/tmp/")


class StubGit:
    """A `git` answering from a script, recording every argv it was given.

    ``existing`` is the set of branch names that already exist locally or on
    `origin`; ``fails`` names the verbs whose call answers non-zero, so a refusal
    can be planted at the fetch and nowhere else.
    """

    def __init__(self, existing=(), fails=(), dirty=False, branch=DEFAULT_BRANCH,
                 inside=True, refuses=()):
        self.existing = set(existing)
        self.fails = set(fails)
        self.refuses = set(refuses)
        self.dirty = dirty
        self.branch = branch
        self.inside = inside
        self.calls = []

    def __call__(self, workspace, *args, check=True):
        self.calls.append(args)
        stdout, code = "", 0
        verb = args[0] if args else ""
        if verb == "status":
            stdout = " M docs/tasks/x.md\n" if self.dirty else ""
        elif verb == "check-ref-format":
            # `R-A-61`: the clause's own child. Its verdict is scripted, so a name
            # this build's predicate admits can still be refused by `git` itself.
            code = 1 if args[-1] in self.refuses else 0
            stdout = args[-1] if code == 0 else ""
        elif verb == "branch" and args[1:] == ("--show-current",):
            stdout = self.branch
        elif verb == "rev-parse" and args[1:] == ("--is-inside-work-tree",):
            stdout = "true" if self.inside else "false"
            code = 0 if self.inside else 128
        elif verb == "ls-remote":
            stdout = f"ref: refs/heads/{DEFAULT_BRANCH}\tHEAD\n"
        elif verb == "fetch":
            code = 1 if "fetch" in self.fails else 0
        elif verb == "rev-parse" and args[1:3] == ("--verify", "--quiet"):
            ref = args[3]
            name = ref.split("refs/heads/")[-1].split("refs/remotes/origin/")[-1]
            code = 0 if name in self.existing else 1
        elif verb == "rev-parse":
            code = 0 if "origin/" in args[1] else 1
            stdout = TIP if code == 0 else ""
        elif verb == "checkout":
            stdout = "Switched to a new branch\n"
        result = type("Result", (), {})()
        result.stdout, result.stderr, result.returncode = stdout, "", code
        if check and code != 0:
            raise delivery.DeliveryError(f"git {' '.join(args)} failed")
        return result

    def verbs(self):
        return [call[0] for call in self.calls]

    def checkouts(self):
        return [call for call in self.calls if call[0] == "checkout"]


class BranchCreationTests(unittest.TestCase):
    """`R-OG-21.1`: the branch exists before the first step, from the right tip."""

    def test_a_release_request_creates_its_own_branch_from_the_default_tip(self):
        git = StubGit()
        record = delivery.create_task_branch(
            Path("/tmp/checkout"), "release v2.6.0, implement the spec", git_fn=git,
        )
        self.assertEqual(record["branch"], "task/v2.6.0")
        self.assertEqual(record["branch_source"], "derived")
        self.assertEqual(record["integration"], DEFAULT_BRANCH)
        self.assertEqual(record["tip"], TIP)
        self.assertEqual(git.checkouts(), [("checkout", "-b", "task/v2.6.0",
                                            f"origin/{DEFAULT_BRANCH}")],
                         "the branch comes from origin/<default>, not from HEAD")
        self.assertIn("fetch", git.verbs(), "the tip is the fetched one")
        self.assertLess(git.verbs().index("status"), git.verbs().index("fetch"),
                        "the refusals are decided before the fetch")

    def test_an_explicit_name_replaces_the_derived_one(self):
        git = StubGit()
        record = delivery.create_task_branch(
            Path("/tmp/checkout"), "release v2.6.0", name="task/mine", git_fn=git,
        )
        self.assertEqual(record["branch"], "task/mine")
        self.assertEqual(record["branch_source"], "explicit")
        self.assertEqual(git.checkouts()[0][2], "task/mine")

    def test_a_taken_name_gains_the_run_id_and_no_branch_moves(self):
        git = StubGit(existing={"task/v2.6.0"})
        record = delivery.create_task_branch(
            Path("/tmp/checkout"), "release v2.6.0", run_id="abcdef123456", git_fn=git,
        )
        self.assertEqual(record["branch"], "task/v2.6.0-abcdef123456")
        self.assertEqual(record["branch_source"], "suffixed")
        for verb in ("branch", "branch -f", "push", "update-ref", "branch -m"):
            self.assertNotIn(verb, git.verbs(), "an existing branch is never moved")

    def test_a_request_with_no_words_still_gets_a_name(self):
        self.assertEqual(delivery.derive_branch_name("", "abcdef123456"),
                         "task/abcdef123456")
        self.assertEqual(delivery.derive_branch_name("Implement  the thing!", None),
                         "task/implement-the-thing")

    def test_the_clause_s_own_child_runs_before_the_fetch_and_the_creation(self):
        """`R-A-61`, `F4`: `git check-ref-format --branch` is what the clause names.

        The child is asked before the fetch and before `checkout -b`, so its verdict
        is a refusal that leaves the branch list and the run count untouched.
        """

        git = StubGit()
        delivery.create_task_branch(Path("/tmp/checkout"), "release v2.6.0",
                                    name="task/mine", git_fn=git)
        verbs = git.verbs()
        self.assertIn("check-ref-format", verbs, "the clause's child is run")
        self.assertLess(verbs.index("check-ref-format"), verbs.index("fetch"))
        self.assertLess(verbs.index("check-ref-format"), verbs.index("checkout"))
        checked = [call for call in git.calls if call[0] == "check-ref-format"]
        self.assertEqual(checked, [("check-ref-format", "--branch", "task/mine")])

    def test_a_name_the_clause_s_child_refuses_is_refused_before_any_fetch(self):
        # The paired control for the row above: a verdict this build's predicate
        # cannot see (`task/mine` is a legal shape) still refuses, with one sentence
        # and no fetch.
        git = StubGit(refuses={"task/mine"})
        with self.assertRaises(delivery.DeliveryError) as caught:
            delivery.create_task_branch(Path("/tmp/checkout"), "release v2.6.0",
                                        name="task/mine", git_fn=git)
        self.assertEqual(str(caught.exception), delivery.REFUSAL_BRANCH_NAME)
        self.assertEqual(git.checkouts(), [])
        self.assertNotIn("fetch", git.verbs())

    def test_the_four_shapes_git_refuses_are_refused_before_any_child(self):
        """`F4`: `task/a.`, `task/a//b` and `task/a/.b` are refused by the predicate.

        `F4` measured all three reaching `git checkout -b`, where the refusal became
        the child's stderr. They are refused by this module's own predicate now, so
        no `git` child of any kind runs.
        """

        for name in ("task/a.", "task/a//b", "task/a/.b", "task/a.lock", "-x", "a b",
                     "a..b", "$(id)", "a/", "x.lock"):
            with self.subTest(name=name):
                git = StubGit()
                with self.assertRaises(delivery.DeliveryError) as caught:
                    delivery.create_task_branch(Path("/tmp/checkout"),
                                                "release v2.6.0", name=name,
                                                git_fn=git)
                self.assertEqual(str(caught.exception), delivery.REFUSAL_BRANCH_NAME)
                self.assertEqual(
                    [call for call in git.calls
                     if call[0] in ("check-ref-format", "fetch", "checkout")],
                    [], "no git child of any kind ran",
                )


class RefusalTests(unittest.TestCase):
    """`R-OG-21.2`: one sentence, no run, no branch, nothing after the refusal."""

    def refuse(self, git, **kwargs):
        with self.assertRaises(delivery.DeliveryError) as caught:
            delivery.create_task_branch(Path("/tmp/checkout"), "release v2.6.0",
                                        git_fn=git, **kwargs)
        return str(caught.exception)

    def test_a_dirty_tree_refuses_before_any_fetch(self):
        git = StubGit(dirty=True)
        sentence = self.refuse(git)
        self.assertEqual(sentence, delivery.REFUSAL_UNCOMMITTED)
        self.assertEqual(git.checkouts(), [])
        self.assertNotIn("fetch", git.verbs())

    def test_another_run_on_the_checkout_refuses(self):
        git = StubGit()
        sentence = self.refuse(git, running_fn=lambda: True)
        self.assertEqual(sentence, delivery.REFUSAL_RUNNING)
        self.assertEqual(git.checkouts(), [])
        self.assertNotIn("fetch", git.verbs())

    def test_two_creations_on_one_checkout_admit_one(self):
        """`R-OG-21.2`, `F4`: the concurrency limb is measured by two creations.

        `F4` found the row proved by a stub flag (`running_fn=lambda: True`), which
        cannot tell one creation from two. Here the predicate is the console's own -
        :func:`orchestration.__main__.another_run_in_progress` over a real store - so
        the first request creates its branch while its run is `running`, and the
        second is refused by the state the first one left behind, with a second
        `git` child of neither kind.
        """

        from orchestration.__main__ import another_run_in_progress

        with tempfile.TemporaryDirectory() as directory:
            store = Store(Path(directory) / ".acp-orchestrator")
            try:
                request = "release v2.6.0, implement the spec"
                first_git = StubGit()
                running = lambda: another_run_in_progress(store)  # noqa: E731
                self.assertFalse(running(), "an empty store holds no checkout")
                first = delivery.create_task_branch(
                    Path("/tmp/checkout"), request, run_id="abcdef123456",
                    git_fn=first_git, running_fn=running,
                )
                self.assertEqual(first["branch"], "task/v2.6.0")
                run_id = store.create("vibe", request, STEPS, branch=first["branch"],
                                      branch_source=first["branch_source"],
                                      checkout="/tmp/checkout", run_id="abcdef123456")
                _step, attempt = store.claim(run_id)
                self.assertTrue(running(), "the first request's run is running now")
                second_git = StubGit()
                with self.assertRaises(delivery.DeliveryError) as caught:
                    delivery.create_task_branch(
                        Path("/tmp/checkout"), "another request", run_id="123456abcdef",
                        git_fn=second_git, running_fn=running,
                    )
                self.assertEqual(str(caught.exception), delivery.REFUSAL_RUNNING)
                self.assertEqual(
                    [call for call in second_git.calls
                     if call[0] in ("check-ref-format", "fetch", "checkout")],
                    [], "the refused creation ran no child",
                )
                store.finish(run_id, attempt, "ok", "{}")
                self.assertFalse(running(), "the checkout is free once the run ends")
                third_git = StubGit()
                third = delivery.create_task_branch(
                    Path("/tmp/checkout"), "another request", run_id="123456abcdef",
                    git_fn=third_git, running_fn=running,
                )
                self.assertEqual(third["branch"], "task/another-request")
            finally:
                store.close()

    def test_an_unreachable_origin_refuses_and_creates_no_branch(self):
        git = StubGit(fails={"fetch"})
        sentence = self.refuse(git)
        self.assertEqual(sentence, delivery.REFUSAL_ORIGIN)
        self.assertEqual(git.checkouts(), [])
        self.assertNotIn("-b", [part for call in git.calls for part in call])

    def test_a_name_a_child_would_refuse_is_refused_before_the_child(self):
        for name in ("-x", "a b", "a..b", "$(id)", "a/", "x.lock"):
            with self.subTest(name=name):
                git = StubGit()
                sentence = self.refuse(git, name=name)
                self.assertEqual(sentence, delivery.REFUSAL_BRANCH_NAME)
                self.assertEqual(git.checkouts(), [], "no child ran")
                self.assertNotIn("fetch", git.verbs())

    def test_every_refusal_names_no_path(self):
        for git, kwargs in (
            (StubGit(dirty=True), {}),
            (StubGit(), {"running_fn": lambda: True}),
            (StubGit(fails={"fetch"}), {}),
            (StubGit(), {"name": "a b"}),
        ):
            with self.subTest(kwargs=kwargs):
                sentence = self.refuse(git, **kwargs)
                self.assertIsNone(PATH_SHAPED.search(sentence), sentence)
                self.assertEqual(len(sentence.splitlines()), 1, "one line, one cause")


class RunBranchTests(unittest.TestCase):
    """`R-OG-21.1`, `R-OG-21.3`: the run records its branch, once."""

    def setUp(self):
        self._temporary = tempfile.TemporaryDirectory()
        self.store = Store(Path(self._temporary.name) / ".acp-orchestrator")

    def tearDown(self):
        try:
            self.store.close()
        except Exception:
            pass
        gc.collect()
        try:
            self._temporary.cleanup()
        except OSError:
            pass

    def test_a_run_records_the_branch_its_provenance_and_its_checkout(self):
        run_id = self.store.create(
            "vibe", "a request", STEPS, branch="task/v2.6.0",
            branch_source="derived", checkout="/tmp/checkout",
            run_id="abcdef123456",
        )
        self.assertEqual(run_id, "abcdef123456")
        row = self.store.run(run_id)
        self.assertEqual((row["branch"], row["branch_source"], row["checkout"]),
                         ("task/v2.6.0", "derived", "/tmp/checkout"))

    def test_a_run_begins_with_no_branch_and_reads_none(self):
        run_id = self.store.create("vibe", "a request", STEPS)
        row = self.store.run(run_id)
        self.assertIsNone(row["branch"])
        self.assertIsNone(row["branch_source"])
        self.assertIsNone(row["checkout"])

    def test_a_second_run_on_one_branch_is_refused_with_one_sentence(self):
        self.store.create("vibe", "first", STEPS, branch="task/one",
                          branch_source="derived", checkout="/tmp/checkout")
        with self.assertRaises(WorkflowError) as caught:
            self.store.create("vibe", "second", STEPS, branch="task/one",
                              branch_source="derived", checkout="/tmp/checkout")
        self.assertIn("one branch carries one run", str(caught.exception))
        self.assertEqual(len(self.store.list_runs()), 1, "no second run was written")

    def test_a_forged_name_or_source_creates_no_run(self):
        for branch, source in (("task/../etc", "derived"), ("task/one", "invented"),
                               ("task/a b", "derived")):
            with self.subTest(branch=branch):
                with self.assertRaises(WorkflowError):
                    self.store.create("vibe", "a request", STEPS, branch=branch,
                                      branch_source=source, checkout="/tmp/checkout")
        self.assertEqual(self.store.list_runs(), [])

    def test_a_preminted_id_is_validated_before_it_is_a_file_name(self):
        for run_id in ("../../etc", "ABCDEF123456", "abc"):
            with self.subTest(run_id=run_id):
                with self.assertRaises(WorkflowError):
                    self.store.create("vibe", "a request", STEPS, run_id=run_id)
        self.assertEqual(self.store.list_runs(), [])

    def test_a_resume_from_another_branch_is_refused_naming_both(self):
        run_id = self.store.create("vibe", "a request", STEPS, branch="task/mine",
                                   branch_source="derived", checkout="/tmp/checkout")
        run = self.store.run(run_id)
        with self.assertRaises(delivery.DeliveryError) as caught:
            delivery.check_run_branch(Path("/tmp/checkout"), run,
                                      git_fn=StubGit(branch="master"))
        sentence = str(caught.exception)
        self.assertIn("task/mine", sentence)
        self.assertIn("master", sentence)
        self.assertIsNone(PATH_SHAPED.search(sentence), sentence)

    def test_a_resume_on_its_own_branch_is_admitted(self):
        run_id = self.store.create("vibe", "a request", STEPS, branch="task/mine",
                                   branch_source="derived", checkout="/tmp/checkout")
        self.assertIsNone(delivery.check_run_branch(
            Path("/tmp/checkout"), self.store.run(run_id),
            git_fn=StubGit(branch="task/mine")))

    def test_a_run_written_before_the_column_is_not_refused_for_it(self):
        row = {"id": "abcdef123456"}
        self.assertIsNone(delivery.check_run_branch(
            Path("/tmp/checkout"), row, git_fn=StubGit(branch="master")))

    def test_the_columns_are_one_group_and_the_migration_is_idempotent(self):
        import sqlite3
        directory = Path(self._temporary.name) / ".acp-orchestrator"

        def snapshot():
            connection = sqlite3.connect(directory / "state.sqlite3")
            try:
                columns = [row[1] for row in connection.execute("PRAGMA table_info(runs)")]
                indexes = [row[0] for row in connection.execute(
                    "SELECT name FROM sqlite_master WHERE type = 'index' AND name = 'runs_branch'")]
                return columns, indexes
            finally:
                connection.close()

        columns, indexes = snapshot()
        self.assertTrue(set(state.BRANCH_COLUMNS) <= set(columns))
        self.assertEqual(indexes, ["runs_branch"],
                         "one branch carries one run, held by the store")
        second = Store(directory)
        try:
            self.assertEqual(snapshot(), (columns, indexes),
                             "a second open adds no column and no index")
        finally:
            second.close()

    def test_a_half_migrated_store_is_refused_with_one_sentence(self):
        import sqlite3
        directory = Path(self._temporary.name) / "half"
        directory.mkdir(parents=True, exist_ok=True)
        connection = sqlite3.connect(directory / "state.sqlite3")
        connection.execute(
            "CREATE TABLE runs (id TEXT PRIMARY KEY, kind TEXT NOT NULL,"
            " request TEXT NOT NULL, created TEXT NOT NULL,"
            " paused INTEGER NOT NULL DEFAULT 0, phase TEXT NOT NULL DEFAULT 'dev',"
            " phase_source TEXT NOT NULL DEFAULT 'default', request_hash TEXT,"
            " role_choices TEXT, branch TEXT)"
        )
        connection.commit()
        connection.close()
        with self.assertRaises(WorkflowError) as caught:
            Store(directory)
        self.assertIn("part of the run branch columns", str(caught.exception))
        self.assertIsNone(PATH_SHAPED.search(str(caught.exception)))


class GitChildTests(unittest.TestCase):
    """`R-A-62`/`F16`: the delivery's `git` child is absolute and closes its env.

    The one spawn `delivery` runs on every launch fetched from the operator's
    checkout with the whole process environment. It now goes through the resolver
    every other child goes through, and receives the console's allowlist plus
    `GIT_TERMINAL_PROMPT` - so a token in this process is never handed to it.
    """

    def test_the_child_environment_is_the_allowlist_plus_the_prompt_marker(self):
        planted = {"PATH": "/bin", "HOME": "/home/x", "ANTHROPIC_API_KEY": "sk-planted"}
        environment = delivery.git_environment(planted)
        self.assertEqual(
            environment, {"PATH": "/bin", "HOME": "/home/x", "GIT_TERMINAL_PROMPT": "0"}
        )
        self.assertNotIn("ANTHROPIC_API_KEY", environment)
        self.assertEqual(
            set(environment) - {"GIT_TERMINAL_PROMPT"},
            set(planted) & set(delivery.LAUNCH_ENV_KEYS),
        )

    def test_a_machine_with_no_git_is_refused_in_one_sentence(self):
        with mock.patch.object(delivery, "spawnable_executable", lambda name, **kwargs: ""):
            with self.assertRaises(delivery.DeliveryError) as caught:
                delivery.default_git(REPO_ROOT, "status", "--porcelain")
        self.assertEqual(str(caught.exception), delivery.REFUSAL_NO_GIT)
        self.assertIsNone(PATH_SHAPED.search(str(caught.exception)),
                          "a refusal names no path")

    def test_the_executable_that_runs_is_the_resolved_one(self):
        seen = {}

        def fake_run(argv, **kwargs):
            seen["argv"] = argv
            seen.update(kwargs)

            class Result:
                returncode = 0
                stdout = ""
                stderr = ""

            return Result()

        with mock.patch.dict(os.environ, {"ANTHROPIC_API_KEY": "sk-planted"}), \
                mock.patch.object(
                    delivery, "spawnable_executable", lambda name, **kwargs: "/opt/bin/git"
                ), \
                mock.patch.object(delivery.subprocess, "run", fake_run):
            delivery.default_git(REPO_ROOT, "rev-parse", "--abbrev-ref", "HEAD")
        self.assertEqual(seen["argv"][0], "/opt/bin/git", "the bare name never reaches it")
        self.assertNotIn("ANTHROPIC_API_KEY", seen["env"])
        self.assertEqual(seen["env"]["GIT_TERMINAL_PROMPT"], "0")
        self.assertEqual(seen["stdin"], delivery.subprocess.DEVNULL)


class RunPageTests(unittest.TestCase):
    """`R-OG-21.3`: the run page shows the recorded branch, and says so honestly."""

    @classmethod
    def setUpClass(cls):
        def build(root):
            store = Store(root)
            try:
                return [
                    store.create("vibe", "a branched request", STEPS,
                                 branch="task/v2.6.0", branch_source="derived",
                                 checkout="/tmp/checkout"),
                    store.create("codex", "an old request", STEPS),
                ]
            finally:
                store.close()

        cls.server = fixtures.RunningServer(runs=0, build=build, running=False,
                                            questions=False)

    @classmethod
    def tearDownClass(cls):
        cls.server.close()

    def test_the_page_shows_the_branch_of_a_run_that_began_on_one(self):
        _status, _headers, body = self.server.get(f"/runs/{self.server.run_ids[0]}")
        self.assertIn('class="branch"', body)
        self.assertIn("task/v2.6.0", body)
        self.assertIn("(derived)", body)

    def test_a_run_with_no_branch_reads_not_recorded(self):
        _status, _headers, body = self.server.get(f"/runs/{self.server.run_ids[1]}")
        self.assertIn("not recorded", body)
        self.assertNotIn("task/", body)


class LaunchFieldTests(unittest.TestCase):
    """`R-OG-21.1`: the window's Branch field reaches the same path as `--branch`."""

    def test_the_launch_page_carries_a_labelled_branch_field(self):
        server = fixtures.RunningServer(runs=1, running=False, questions=False)
        try:
            _status, _headers, body = server.get("/launch")
        finally:
            server.close()
        self.assertIn('<label for="launch-branch">Branch</label>', body)
        self.assertIn('id="launch-branch"', body)
        self.assertIn("task/&lt;id&gt;", body)

    def test_the_field_s_value_reaches_the_service_request(self):
        """`F12`: the launch row forwards `branch`, or the field acts on nothing.

        The value is asserted on the request the tier **sends** - the boundary the
        defect was at, where `spec`, `phase`, `choices` and `roles` travelled and
        `branch` did not - and the paired control is the same POST without the
        field, which sends no `branch` key at all so the service's derived name
        stays in force.
        """

        server = fixtures.RunningServer(runs=1, running=False, questions=False)
        sent = []

        def answer(root, request):
            sent.append(request)
            return {"code": bridge.OK, "run": "0123456789ab", "phase": "dev"}

        try:
            with mock.patch("orchestration.web.client.request", side_effect=answer):
                status, _headers, _body = server.request(
                    "POST", "/api/flows",
                    headers={"Origin": server.origin, "Content-Type": "application/json"},
                    body=json.dumps({
                        "spec": "spec/flow.md", "phase": "dev", "confirm": True,
                        "branch": "task/release-v2.6.0-models",
                    }),
                )
                self.assertEqual(status, 200)
                status, _headers, _body = server.request(
                    "POST", "/api/flows",
                    headers={"Origin": server.origin, "Content-Type": "application/json"},
                    body=json.dumps({
                        "spec": "spec/flow.md", "phase": "dev", "confirm": True,
                    }),
                )
                self.assertEqual(status, 200)
        finally:
            server.close()
        self.assertEqual(sent[0]["branch"], "task/release-v2.6.0-models")
        self.assertNotIn("branch", sent[1], "an empty field sends no operand")

    def test_the_launch_reply_carries_the_run_and_the_phase(self):
        """The window reads `reply.run`; a server that drops it reports a failed launch."""

        server = fixtures.RunningServer(runs=1, running=False, questions=False)
        try:
            with mock.patch(
                "orchestration.web.client.request",
                return_value={"code": bridge.OK, "run": "0123456789ab", "phase": "dev"},
            ):
                status, _headers, body = server.request(
                    "POST", "/api/flows",
                    headers={"Origin": server.origin, "Content-Type": "application/json"},
                    body=json.dumps({"spec": "spec/flow.md", "phase": "dev", "confirm": True}),
                )
        finally:
            server.close()
        self.assertEqual(status, 200)
        reply = json.loads(body)
        self.assertEqual(reply["run"], "0123456789ab")
        self.assertEqual(reply["phase"], "dev")

    def test_the_window_shows_the_sentence_the_command_line_prints(self):
        """`R-OG-21.2`: one refusal, the same words on both tiers."""

        server = fixtures.RunningServer(runs=1, running=False, questions=False)
        try:
            with mock.patch(
                "orchestration.web.client.request",
                return_value={"code": bridge.BAD_REQUEST, "reason": bridge.REFUSAL_BRANCH},
            ):
                status, _headers, body = server.request(
                    "POST", "/api/flows",
                    headers={"Origin": server.origin, "Content-Type": "application/json"},
                    body=json.dumps({
                        "spec": "spec/flow.md", "phase": "dev", "confirm": True,
                        "branch": "task/a..b",
                    }),
                )
        finally:
            server.close()
        self.assertEqual(status, 400, body)
        self.assertEqual(json.loads(body)["error"], bridge.REFUSAL_BRANCH)

    def test_the_same_sentence_is_what_the_service_answers(self):
        """The paired control: the service's own refusal is that literal."""

        workspace = Path(tempfile.mkdtemp())
        (workspace / "spec").mkdir()
        (workspace / "spec" / "flow.md").write_text("# flow\n", encoding="utf-8")
        root = workspace / "state"
        seeder.seed(root, runs=1, running=False, questions=False)
        reply = bridge.handle(root, {
            "action": "launch", "confirm": True, "spec": "spec/flow.md",
            "phase": "dev", "branch": "task/a..b",
        }, workspace=workspace, spawn=lambda argv, **kwargs: None)
        self.assertEqual(reply["code"], bridge.BAD_REQUEST)
        self.assertEqual(reply["reason"], bridge.REFUSAL_BRANCH)


def count_runs(workspace):
    """How many runs the store of `workspace` holds, with its connection closed again."""

    store = Store(workspace / ".acp-orchestrator")
    try:
        return len(store.list_runs())
    finally:
        store.close()


class ConsoleWiringTests(unittest.TestCase):
    """`R-OG-21.1`: **the console's own call** creates the branch before step one.

    Every other class here proves the module: `delivery.create_task_branch` creates,
    refuses and records. The clause is about the launch, and the launch is
    `__main__.begin_task_branch` reached from `main()`. Neutering that wiring to
    `return None` left 115 rows of three modules green, so "every launch begins by
    creating its branch" was proved by its parts and not by the whole. These rows
    drive `main()` and read the run row back.
    """

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.workspace = Path(self.directory.name)
        (self.workspace / "AGENTS.md").write_text("# fixture\n", encoding="utf-8")
        self.store = Store(self.workspace / ".acp-orchestrator")
        self.addCleanup(self.store.close)

    def launch(self, request="release v2.6.0", begin=None):
        """Run the console's `create` on this fixture and answer (code, row, stub)."""

        calls = []

        class StubDelivery:
            """The git tier, recording what the console asked it for and when."""

            def is_git_repository(self, workspace):
                return True

            def create_task_branch(self, workspace, text, run_id=None, name=None,
                                   running_fn=None):
                calls.append({
                    "request": text,
                    "run_id": run_id,
                    "name": name,
                    "runs_here": count_runs(workspace),
                })
                return {"branch": f"task/{run_id}", "branch_source": "derived"}

        stub = StubDelivery()
        out = io.StringIO()
        patches = [
            mock.patch.object(console, "delivery_module", stub),
            mock.patch.object(console, "agent_server_command",
                              lambda kind: "/usr/bin/vibe-acp"),
        ]
        if begin is not None:
            patches.append(mock.patch.object(console, "begin_task_branch", begin))
        with contextlib.ExitStack() as stack:
            for patch in patches:
                stack.enter_context(patch)
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
                code = console.main(
                    ["create", "vibe", request, "--phase", "dev"],
                    workspace=self.workspace,
                )
        run_id = out.getvalue().strip().splitlines()[-1] if out.getvalue().strip() else ""
        row = self.store.run(run_id) if run_id else None
        return code, row, calls

    def test_a_launch_creates_its_branch_through_the_console_s_own_call(self):
        code, row, calls = self.launch()
        self.assertEqual(code, 0)
        self.assertIsNotNone(row, "the console created no run")
        self.assertEqual(len(calls), 1, "the console asked for exactly one branch")
        self.assertEqual(calls[0]["request"], "release v2.6.0",
                         "the branch is named from the request's own words")
        self.assertTrue(calls[0]["run_id"], "the id is minted before the branch")
        self.assertEqual(calls[0]["runs_here"], 0,
                         "no run row exists when the branch is created")
        self.assertEqual(row["branch"], f"task/{calls[0]['run_id']}",
                         "the run records the branch the console created")
        self.assertEqual(row["branch_source"], "derived")
        self.assertEqual(row["checkout"], str(self.workspace))

    def test_neutering_the_wiring_leaves_the_run_with_no_branch(self):
        """The paired control: with `begin_task_branch` neutered, the row is blank."""

        code, row, calls = self.launch(begin=lambda *args, **kwargs: None)
        self.assertEqual(code, 0)
        self.assertIsNotNone(row)
        self.assertEqual(calls, [], "the neutered wiring reaches no git")
        self.assertIsNone(row["branch"])
        self.assertIsNone(row["branch_source"])
        self.assertIsNone(row["checkout"])


if __name__ == "__main__":
    unittest.main()
