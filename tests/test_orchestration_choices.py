"""The agent and model a step runs with (`R-OG-20.2`, `R-OG-20.3`, `R-A-60`, `I4a`).

Six subjects, each with the control that makes it fail-able:

* **two choices are both stored** (`R-OG-20.2`): a run created with one pair to plan
  and another to implement keeps both, read back from the store;
* **an attempt snapshots the pair it was created with** (`R-OG-20.3`): a retry
  creates a new attempt carrying the same pair, and an attempt that predates the
  columns answers `not recorded` rather than borrowing a later choice;
* **the pair reaches the command** (`R-OG-20.3`): the step's model appears in the
  backend's argv through the one seam, and the seam is the only place it can;
* **a choice is one literal** (`R-A-60`): `a;b`, `$(id)`, `a b`, `-x`, `../m` are
  refused before a run exists;
* **a model the agent cannot be told to use fails the step naming it**
  (`R-OG-20.4`), never falls back;
* **the migration is additive** (`RD-274`): a fresh store carries the four columns,
  a v2.4.0-shaped one gains them once, a half-migration is refused with one
  sentence, and the read tier writes nothing.
"""

import hashlib
import io
import json
import sqlite3
import sys
import warnings
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

import support.seed_orchestration as seeder  # noqa: E402
import orchestration.__main__ as main_module  # noqa: E402
from orchestration import backends, state  # noqa: E402

STEPS = [("plan", []), ("implement", [])]

#: The five literals `R-A-60` forbids, each for its own reason.
FORBIDDEN = ("a;b", "$(id)", "a b", "-x", "../m")


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def execute(root, statement, parameters=()):
    connection = sqlite3.connect(Path(root) / "state.sqlite3")
    try:
        connection.execute(statement, parameters)
        connection.commit()
    finally:
        connection.close()


class ChoiceStorageTests(unittest.TestCase):
    """`R-OG-20.2`: the choice is stored with the run."""

    def setUp(self):
        self.scratch = tempfile.TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        self.root = Path(self.scratch.name) / "state"
        self.store = state.Store(self.root)
        self.addCleanup(self.store.close)

    def steps(self, run_id):
        return {row["name"]: row for row in self.store.steps(run_id)}

    def test_two_different_choices_are_both_recorded(self):
        run_id = self.store.create("vibe", "a request", STEPS, choices={
            "plan": ("vibe", "large-model"),
            "implement": ("codex", "fast-model"),
        })
        steps = self.steps(run_id)
        self.assertEqual((steps["plan"]["agent"], steps["plan"]["model"]),
                         ("vibe", "large-model"))
        self.assertEqual((steps["implement"]["agent"], steps["implement"]["model"]),
                         ("codex", "fast-model"))

    def test_a_step_without_a_choice_records_nothing(self):
        run_id = self.store.create("vibe", "a request", STEPS)
        steps = self.steps(run_id)
        self.assertIsNone(steps["plan"]["agent"])
        self.assertIsNone(steps["plan"]["model"])

    def test_the_command_line_form_applies_to_every_step(self):
        args = types.SimpleNamespace(agent="vibe", model="one-model", choice=[])
        choices = main_module.run_choices(args, [name for name, _ in STEPS])
        self.assertEqual(choices, {"plan": ("vibe", "one-model"),
                                   "implement": ("vibe", "one-model")})

    def test_the_per_step_override_keeps_the_default_it_does_not_name(self):
        args = types.SimpleNamespace(
            agent="vibe", model="fast", choice=["implement::slow"]
        )
        choices = main_module.run_choices(args, [name for name, _ in STEPS])
        self.assertEqual(choices["plan"], ("vibe", "fast"))
        self.assertEqual(choices["implement"], ("vibe", "slow"))

    def test_an_unknown_step_is_refused_before_a_run_exists(self):
        args = types.SimpleNamespace(agent=None, model="m", choice=["review::x"])
        with self.assertRaises(state.WorkflowError):
            main_module.run_choices(args, [name for name, _ in STEPS])
        self.assertEqual(self.store.list_runs(), [])


class ChoiceValidationTests(unittest.TestCase):
    """`R-A-60`: the value goes on a command line, so it is one literal."""

    def setUp(self):
        self.scratch = tempfile.TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        self.root = Path(self.scratch.name) / "state"
        self.store = state.Store(self.root)
        self.addCleanup(self.store.close)

    def test_each_forbidden_literal_is_refused_and_creates_no_run(self):
        for value in FORBIDDEN:
            with self.subTest(value=value):
                with self.assertRaises(state.WorkflowError) as caught:
                    self.store.create("vibe", "a request", STEPS,
                                      choices={"plan": ("vibe", value)})
                self.assertEqual(str(caught.exception), state.CHOICE_REFUSAL)
        self.assertEqual(self.store.list_runs(), [], "a refused value creates no run")

    def test_a_forbidden_agent_is_refused_too(self):
        with self.assertRaises(state.WorkflowError):
            self.store.create("vibe", "a request", STEPS,
                              choices={"plan": ("vibe; rm -rf", None)})

    def test_an_ordinary_name_is_accepted(self):
        run_id = self.store.create("vibe", "a request", STEPS,
                                   choices={"plan": ("vibe", "glm-4.6-flash")})
        row = {step["name"]: step for step in self.store.steps(run_id)}["plan"]
        self.assertEqual(row["model"], "glm-4.6-flash")
        self.assertEqual(state.validate_choice("openrouter/qwen-2.5@fast"), "openrouter/qwen-2.5@fast")


class AttemptSnapshotTests(unittest.TestCase):
    """`R-OG-20.3`: every attempt says what produced it, and a retry keeps it."""

    def setUp(self):
        self.scratch = tempfile.TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        self.root = Path(self.scratch.name) / "state"
        self.store = state.Store(self.root)
        self.addCleanup(self.store.close)
        self.run_id = self.store.create("vibe", "a request", STEPS, choices={
            "plan": ("vibe", "large-model"),
            "implement": ("codex", "fast-model"),
        })

    def test_the_attempt_carries_the_steps_pair(self):
        claimed = self.store.claim(self.run_id)
        self.assertIsNotNone(claimed)
        _step, attempt_id = claimed
        attempt = self.store.attempt(attempt_id)
        self.assertEqual((attempt["agent"], attempt["model"]), ("vibe", "large-model"))

    def test_a_retried_step_keeps_its_pair(self):
        _step, first = self.store.claim(self.run_id)
        self.store.finish(self.run_id, first, "failed", "no")
        self.store.retry(self.run_id, "plan", True)
        _step, second = self.store.claim(self.run_id)
        self.assertNotEqual(first, second, "a retry is a new attempt")
        attempt = self.store.attempt(second)
        self.assertEqual((attempt["agent"], attempt["model"]), ("vibe", "large-model"))

    def test_an_attempt_that_predates_the_columns_says_not_recorded(self):
        _step, attempt_id = self.store.claim(self.run_id)
        execute(self.root, "UPDATE attempts SET agent = NULL, model = NULL WHERE id = ?",
                (attempt_id,))
        attempt = self.store.attempt(attempt_id)
        self.assertIsNone(attempt["agent"], "absent, never borrowed from the step")
        self.assertIsNone(attempt["model"])


#: An agent server over stdio that behaves as the installed clients do: it exits on `--model`
#: (vibe-acp 3.2.9, codex app-server 0.177.4), records every request and takes a model in the
#: session. ``old`` answers "Method not found" to `session/set_config_option`.
STUB_SERVER = """
import json, sys
log, mode = sys.argv[1], sys.argv[2]
if "--model" in sys.argv:
    sys.exit("error: unrecognized arguments: --model")
for line in sys.stdin:
    request = json.loads(line)
    method, params = request.get("method"), request.get("params") or {}
    with open(log, "a", encoding="utf-8") as handle:
        handle.write(json.dumps([method, params]) + chr(10))
    if "id" not in request:
        continue
    reply = {"id": request["id"], "result": {}}
    if method == "session/new":
        reply["result"] = {"sessionId": "s1"}
    elif method == "config/read":
        reply["result"] = {"config": {"developer_instructions": "Use the AcpGenerator team workflow"}}
    elif method in ("thread/start", "thread/resume"):
        reply["result"] = {"thread": {"id": "t1"}}
    elif method == "session/set_config_option" and mode == "old":
        reply = {"id": request["id"], "error": {"code": -32601, "message": "Method not found"}}
    elif method in ("session/set_config_option", "session/set_model") and \
            "gone" in (params.get("value") or params.get("modelId")):
        reply = {"id": request["id"],
                 "error": {"code": -32602, "message": "Unknown model: gone. Available: fast"}}
    elif method == "turn/start":
        reply["result"] = {"turn": {"id": "u1"}}
    print(json.dumps(reply), flush=True)
    if method == "turn/start":
        error = {"message": "The 'gone' model is not supported.", "codexErrorInfo": "modelNotFound"}
        print(json.dumps({"method": "turn/completed", "params": {
            "threadId": "t1", "turn": {"id": "u1", "status": "failed", "error": error}}}), flush=True)
"""


class CommandLineTests(unittest.TestCase):
    """`R-OG-20.3`: the chosen model reaches the agent the way that agent takes it."""

    def open_session(self, backend, model, mode="new", previous=None):
        """(session or thread id, recorded requests) of one handshake against the stub."""

        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        log = Path(scratch.name) / "requests.jsonl"
        command = [sys.executable, "-c", STUB_SERVER, str(log), mode]
        with backend(Path(scratch.name), command=command, model=model) as agent:
            session = agent.start_or_resume(previous, write=True)
        return session, [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()]

    def test_only_claude_names_the_model_on_its_command_line(self):
        self.assertEqual(backends.model_argument("claude", "m1"), ("--model", "m1"))
        for kind in ("vibe", "codex", "agy", "ollama"):
            self.assertEqual(backends.model_argument(kind, "m1"), (), kind)
        self.assertIsNone(backends.model_argument("unknown-agent", "m1"))
        self.assertIsNone(backends.model_argument("vibe", None))

    def test_vibe_takes_the_model_in_the_session(self):
        for previous in (None, "s0"):
            session, requests = self.open_session(backends.VibeAcp, "fast", previous=previous)
            self.assertIn(["session/set_config_option",
                           {"sessionId": session, "configId": "model", "value": "fast"}], requests)

    def test_an_older_vibe_server_takes_it_with_set_model(self):
        _session, requests = self.open_session(backends.VibeAcp, "fast", mode="old")
        self.assertIn(["session/set_model", {"sessionId": "s1", "modelId": "fast"}], requests)

    def test_a_model_vibe_does_not_know_is_refused(self):
        with self.assertRaisesRegex(backends.ModelRefused, "gone"):
            self.open_session(backends.VibeAcp, "gone")

    def test_codex_takes_the_model_with_the_thread(self):
        for previous, method in ((None, "thread/start"), ("t0", "thread/resume")):
            _thread, requests = self.open_session(backends.Codex, "fast", previous=previous)
            self.assertEqual(dict(requests)[method]["model"], "fast")

    def test_a_model_codex_does_not_know_ends_the_turn_as_a_refusal(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        command = [sys.executable, "-c", STUB_SERVER, str(Path(scratch.name) / "log"), "new"]
        with backends.Codex(Path(scratch.name), command=command, model="gone") as agent:
            thread = agent.start_or_resume(None, write=False)
            with self.assertRaisesRegex(backends.ModelRefused, "is not supported"):
                agent.run(thread, "p", stopped=lambda: False, record_turn=lambda _turn: None)

    def test_no_model_sends_none(self):
        _session, requests = self.open_session(backends.VibeAcp, None)
        self.assertNotIn("session/set_config_option", [method for method, _ in requests])
        _thread, requests = self.open_session(backends.Codex, None)
        self.assertNotIn("model", dict(requests)["thread/start"])


class VanishedModelTests(unittest.TestCase):
    """`R-OG-20.4`: a model the agent cannot be told to use fails the step."""

    def setUp(self):
        self.scratch = tempfile.TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        self.root = Path(self.scratch.name) / "state"
        self.store = state.Store(self.root)
        self.addCleanup(self.store.close)

    def run_with(self, agent, model):
        run_id = self.store.create("vibe", "a request", [("plan", [])],
                                   choices={"plan": (agent, model)})
        _step, attempt_id = self.store.claim(run_id)
        run = self.store.run(run_id)
        step = self.store.current(run_id)
        return run, step, attempt_id

    def test_an_unselectable_model_fails_with_its_name_and_runs_nothing(self):
        run, step, attempt_id = self.run_with("vibe", "vanished-model")
        with mock.patch.object(backends, "available_models",
                               return_value=["another-model"]), \
                mock.patch.object(main_module, "VibeAcp") as backend, \
                mock.patch.object(main_module, "Codex") as codex:
            status, result, questions = main_module.execute_step(
                self.store, self.root, run, step, attempt_id
            )
        self.assertEqual(status, "failed")
        self.assertIn("vanished-model", result, "the message names the model")
        self.assertEqual(questions, [])
        backend.assert_not_called()
        codex.assert_not_called()

    def test_a_listed_model_is_run_without_a_refusal(self):
        # The paired control: the same step, with the model the catalogue carries,
        # is not refused - so the check above is about the catalogue, not about
        # refusing every model.
        _argv, refusal = backends.select_model(
            "vibe", "listed-model", available=["listed-model"]
        )
        self.assertIsNone(refusal)
        _argv, refusal = backends.select_model(
            "vibe", "gone-model", available=["listed-model"]
        )
        self.assertIn("gone-model", refusal)

    def test_an_agent_this_console_cannot_drive_fails_with_its_name(self):
        run, step, attempt_id = self.run_with("some-other-agent", None)
        with mock.patch.object(main_module, "VibeAcp") as backend:
            status, result, _questions = main_module.execute_step(
                self.store, self.root, run, step, attempt_id
            )
        self.assertEqual(status, "failed")
        self.assertIn("some-other-agent", result)
        backend.assert_not_called()


class ChoiceMigrationTests(unittest.TestCase):
    """`RD-274`: additive, idempotent, refused when half-present, never read-only."""

    def setUp(self):
        self.scratch = tempfile.TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        self.root = Path(self.scratch.name) / "state"
        self.run_id = seeder.seed(self.root, runs=1, running=False, questions=False)[0]

    def columns(self, table):
        connection = sqlite3.connect(self.root / "state.sqlite3")
        try:
            return {row[1] for row in connection.execute(f"PRAGMA table_info({table})")}
        finally:
            connection.close()

    def drop(self, *names):
        for name in names:
            execute(self.root, f"ALTER TABLE steps DROP COLUMN {name}")
            execute(self.root, f"ALTER TABLE attempts DROP COLUMN {name}")

    def test_a_fresh_store_carries_the_four_columns(self):
        self.assertTrue(set(state.CHOICE_COLUMNS) <= self.columns("steps"))
        self.assertTrue(set(state.CHOICE_COLUMNS) <= self.columns("attempts"))

    def test_a_v240_shaped_root_gains_them_once(self):
        self.drop(*state.CHOICE_COLUMNS)
        store = state.Store(self.root)
        try:
            self.assertTrue(set(state.CHOICE_COLUMNS) <= self.columns("steps"))
            self.assertTrue(set(state.CHOICE_COLUMNS) <= self.columns("attempts"))
        finally:
            store.close()
        before = digest(self.root / "state.sqlite3")
        store = state.Store(self.root)
        try:
            self.assertEqual(before, digest(self.root / "state.sqlite3"), "idempotent")
        finally:
            store.close()

    def test_a_half_migrated_steps_table_is_refused_with_one_sentence(self):
        execute(self.root, "ALTER TABLE steps DROP COLUMN model")
        with self.assertRaises(state.WorkflowError) as caught:
            state.Store(self.root)
        self.assertIn("part of the step agent and model columns",
                      str(caught.exception))

    def test_the_read_tier_migrates_nothing(self):
        self.drop(*state.CHOICE_COLUMNS)
        before = digest(self.root / "state.sqlite3")
        from orchestration.web.reader import ReadOnlyStore

        try:
            ReadOnlyStore(self.root).close()
        except Exception:
            pass
        self.assertEqual(before, digest(self.root / "state.sqlite3"))


class RoleChoiceTests(unittest.TestCase):
    """`R-OG-20.7`: a role's own pair is recorded, conveyed and shown.

    Three limbs, three controls: the store keeps the pair as one JSON object (and
    NULL when no role was named), the delegated prompt carries the record, and the
    run page shows each role's pair in its own table. A role this worktree does not
    carry is refused before a run exists, and a client that cannot run a role on
    another model is refused by the console rather than ignored (`RS-382`).
    """

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name) / "state"
        self.store = state.Store(self.root)

    def tearDown(self):
        self.store.close()
        self.directory.cleanup()

    def create(self, role_choices=None, roles=("architect", "developer", "ui_designer")):
        return self.store.create(
            "vibe", "release v2.6.0", STEPS, phase="dev",
            role_choices=role_choices, roles=roles,
        )

    def test_a_role_pair_is_stored_and_two_different_pairs_both_survive(self):
        run_id = self.create({
            "ui_designer": ("vibe", "glm-flash"),
            "architect": ("codex", "large-1"),
        })
        stored = self.store.run(run_id)["role_choices"]
        self.assertEqual(
            state.json.loads(stored),
            {"architect": ["codex", "large-1"], "ui_designer": ["vibe", "glm-flash"]},
        )

    def test_a_launch_naming_no_role_records_null_and_not_an_empty_object(self):
        run_id = self.create()
        self.assertIsNone(self.store.run(run_id)["role_choices"])

    def test_a_role_this_worktree_does_not_carry_is_refused_before_the_run(self):
        before = len(self.store.list_runs())
        with self.assertRaises(state.WorkflowError) as caught:
            self.create({"head_of_everything": ("vibe", "m")})
        self.assertEqual(str(caught.exception), state.ROLE_CHOICE_REFUSAL)
        self.assertEqual(len(self.store.list_runs()), before, "no run was created")

    def test_a_role_pair_is_one_literal_per_value(self):
        for bad in (("vibe", "a;b"), ("vibe", "$(id)"), ("vibe", "a b"), ("vibe", "../m")):
            with self.subTest(pair=bad):
                with self.assertRaises(state.WorkflowError):
                    self.create({"developer": bad})

    def test_a_client_that_cannot_receive_a_pair_is_refused_not_ignored(self):
        """`R-OG-20.7`'s command-line limb, on its own (`F15`, `RD-479`).

        A client outside `ROLE_PAIR_CAPABLE` cannot run a role on a model other than
        its session's, so the console refuses the choice with one sentence, creates
        no run, and never stores it as if it had been applied. The paired control is
        the same shape on a capable client, which is admitted.
        """

        before = len(self.store.list_runs())
        with self.assertRaises(state.WorkflowError) as caught:
            self.create({"developer": ("qwen", "sonnet")})
        self.assertEqual(str(caught.exception), state.ROLE_PAIR_REFUSAL.format(kind="qwen"))
        self.assertEqual(len(self.store.list_runs()), before, "no run was created")
        run_id = self.create({"developer": ("vibe", "large-1")})
        self.assertEqual(
            state.json.loads(self.store.run(run_id)["role_choices"]),
            {"developer": ["vibe", "large-1"]},
        )

    def test_the_command_line_refuses_that_pair_in_one_error_line(self):
        """The CLI limb: `--role role:qwen:sonnet` prints one `Error: ` line.

        Driven through `main`, not through the resolver, because the clause asks for
        the console's own line: one line, the same sentence the form renders, and no
        run created beside it.
        """

        with tempfile.TemporaryDirectory() as directory:
            workspace = Path(directory)
            (workspace / "AGENTS.md").write_text("# agents\n", encoding="utf-8")
            (workspace / "spec").mkdir()
            (workspace / "spec" / "orchestrator_gui.md").write_text(
                "# flow\n", encoding="utf-8"
            )
            (workspace / "agents").mkdir()
            for role in ("developer", "analyst"):
                (workspace / "agents" / f"{role}.md").write_text(
                    f"# {role}\n", encoding="utf-8"
                )
            stderr = io.StringIO()
            with mock.patch.object(sys, "stderr", stderr), mock.patch.object(
                main_module, "agent_server_command", lambda kind: "/usr/bin/vibe-acp"
            ), warnings.catch_warnings():
                # A connection another test left to the collector warns on this stream
                # whenever the collector runs here; the line asserted is the refusal's.
                warnings.simplefilter("ignore", ResourceWarning)
                code = main_module.main(
                    ["start", "spec/orchestrator_gui.md",
                     "--role", "developer:qwen:sonnet"],
                    workspace=workspace,
                )
            self.assertEqual(code, 1)
            lines = [line for line in stderr.getvalue().splitlines() if line.strip()]
            self.assertEqual(len(lines), 1, lines)
            self.assertEqual(
                lines[0], f"Error: {state.ROLE_PAIR_REFUSAL.format(kind='qwen')}"
            )
            connection = sqlite3.connect(workspace / ".acp-orchestrator" / "state.sqlite3")
            try:
                count = connection.execute("select count(*) from runs").fetchone()[0]
            finally:
                connection.close()
            self.assertEqual(count, 0, "no run row exists beside the refusal")

    def test_the_delegated_prompt_carries_the_role_block(self):
        run_id = self.create({"architect": ("codex", "large-1")})
        run = self.store.run(run_id)
        step = self.store.steps(run_id)[0]
        prompt = backends.step_prompt(self.store, run, step)
        self.assertIn("Models per role", prompt)
        self.assertIn("- architect: agent codex, model large-1", prompt)
        self.assertIn("RS-382", prompt, "the conveyance is stated, not implied")

    def test_a_run_with_no_role_adds_no_block(self):
        run_id = self.create()
        run = self.store.run(run_id)
        step = self.store.steps(run_id)[0]
        self.assertNotIn("Models per role", backends.step_prompt(self.store, run, step))

    def test_the_run_page_shows_each_pair_in_its_own_table(self):
        from orchestration.web import server, views_json

        run_id = self.create({
            "architect": ("codex", "large-1"),
            "ui_designer": ("vibe", "glm-flash"),
        })
        detail = views_json.run_detail(self.store, run_id)
        self.assertEqual(
            [(row["role"], row["agent"], row["model"]) for row in detail["role_pairs"]],
            [("architect", "codex", "large-1"), ("ui_designer", "vibe", "glm-flash")],
        )
        block = server.role_pairs_block(detail)
        self.assertIn('<table class="role-pairs">', block)
        self.assertIn('data-role="architect"', block)
        self.assertIn("the step&#x27;s agent", server.role_pairs_block(
            views_json.run_detail(self.store, self.create({"architect": (None, "m1")}))
        ))

    def test_a_run_with_no_role_renders_no_table(self):
        from orchestration.web import server, views_json

        run_id = self.create()
        self.assertEqual(server.role_pairs_block(views_json.run_detail(self.store, run_id)), "")

    def test_the_migration_is_additive_and_idempotent(self):
        """A store that already carries the column takes no second write."""

        self.store.close()
        probe = state.Store(self.root)
        try:
            columns = {row[1] for row in probe.db.execute("PRAGMA table_info(runs)")}
            self.assertIn(state.ROLE_CHOICE_COLUMN, columns)
        finally:
            probe.close()
        digest_before = digest(self.root / "state.sqlite3")
        reopened = state.Store(self.root)
        try:
            self.assertEqual(digest(self.root / "state.sqlite3"), digest_before)
        finally:
            reopened.close()

    def test_a_database_check_refuses_a_non_json_value(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.store.db.execute(
                "UPDATE runs SET role_choices = 'not json' WHERE id = ?",
                (self.create(),),
            )
            self.store.db.commit()


if __name__ == "__main__":
    unittest.main()
