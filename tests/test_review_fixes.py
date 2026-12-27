"""Fixes of the v2.9.6 review: ACP permissions, per-role pairs, masking, the project register."""

import io
import os
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]

from orchestration import backends, bridge, projects, state

OPTIONS = [{"optionId": "yes", "kind": "allow_once"}, {"optionId": "no", "kind": "reject_once"}]


class Sent:
    def __init__(self):
        self.messages = []

    def send(self, message):
        self.messages.append(message)


class PermissionTests(unittest.TestCase):
    """`R-OG-73.9`: a step that does not write refuses every permission request."""

    def answer(self, cls, write, options=OPTIONS):
        agent = cls.__new__(cls)
        sent = Sent()
        agent.client = types.SimpleNamespace(transport=sent)
        if write is not None:
            agent.write = write
        agent._answer_server_request({"id": 7, "method": "session/request_permission",
                                      "params": {"options": options}})
        return sent.messages[0]["result"]["outcome"]

    def test_a_read_only_step_takes_the_reject_option(self):
        for cls in (backends.VibeAcp, backends.OllamaAcp, backends.AgyAcp):
            with self.subTest(cls.__name__):
                self.assertEqual(self.answer(cls, False), {"outcome": "selected", "optionId": "no"})
                self.assertEqual(self.answer(cls, None), {"outcome": "selected", "optionId": "no"})
                self.assertEqual(self.answer(cls, False, OPTIONS[:1]), {"outcome": "cancelled"})

    def test_the_implement_step_accepts(self):
        for cls in (backends.VibeAcp, backends.OllamaAcp, backends.AgyAcp):
            with self.subTest(cls.__name__):
                self.assertEqual(self.answer(cls, True), {"outcome": "selected", "optionId": "yes"})

    def test_the_step_sets_the_mode_it_answers_by(self):
        for write in (False, True):
            agent = backends.VibeAcp.__new__(backends.VibeAcp)
            agent.client = mock.Mock()
            agent.client.request.return_value = {"sessionId": "s"}
            agent.workspace = Path(".")
            agent._set_session_model = lambda session: None
            agent.start_or_resume(None, write)
            self.assertIs(agent.write, write)


class LocalRolePairTests(unittest.TestCase):
    """`R-OG-73.4`: an ollama run takes no per-role model."""

    def test_the_store_refuses_the_pair_and_keeps_no_run(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        store = state.Store(Path(directory.name) / "state")
        self.addCleanup(store.close)
        for kind, choices in (("ollama", None), ("vibe", {"plan": ("ollama", "m")})):
            with self.subTest(kind), self.assertRaisesRegex(state.WorkflowError, "no per-role"):
                store.create(kind, "r", [("plan", [])], choices=choices,
                             role_choices={"developer": ("vibe", "devstral")},
                             roles=("developer",))
        self.assertEqual(store.db.execute("SELECT COUNT(*) FROM runs").fetchone()[0], 0)


class LaunchRoleTests(unittest.TestCase):
    """`R-OG-20.6`: a role's pair chosen on Launch reaches the run."""

    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.workspace = Path(scratch.name)
        for folder, name in (("spec", "flow.md"), ("agents", "developer.md")):
            (self.workspace / folder).mkdir()
            (self.workspace / folder / name).write_text("# x\n", encoding="utf-8")

    def test_the_child_receives_the_role_option(self):
        calls = []

        def spawn(argv, **kwargs):
            calls.append(argv)
            return types.SimpleNamespace(stdout=io.BytesIO(b"run-id\n"), returncode=0,
                                         wait=lambda: 0)

        with mock.patch.object(bridge, "catalogue_refusal", return_value=""):
            reply = bridge.launch(
                self.workspace / "state",
                {"spec": "spec/flow.md", "roles": {"developer": {"agent": "claude", "model": "m"}}},
                self.workspace, spawn=spawn)
        self.assertEqual(reply["code"], bridge.OK, reply)
        argv = calls[0]
        self.assertEqual(argv[argv.index("--role") + 1], "developer:claude:m")


class MaskTests(unittest.TestCase):
    """`R-OG-79.7`: an updater's line shows no proxy password, scheme or not."""

    def test_credentials_are_masked_with_and_without_a_scheme(self):
        for line in ("cannot reach http://bob:hunter2@proxy:3128", "proxy bob:hunter2@proxy:3128",
                     "proxy bob:hun@hunter2@proxy.local",
                     "proxy bob:hunter2@10.0.0.1", "proxy bob:hunter2@10.0.0.1/x.",
                     "proxy bob:hunter2@1.proxy.example", "proxy bob:hunter2@[::1]:3128"):
            with self.subTest(line):
                self.assertNotIn("hunter2", bridge.update_message(line))

    def test_an_address_without_a_password_is_kept(self):
        for line in ("run: npm i pkg@1.2.3", "installed npm:claude-code@2.0.1", "now npm:claude-code@2.0.1."):
            with self.subTest(line):
                self.assertEqual(bridge.update_message(line), line)


class RegisterTests(unittest.TestCase):
    """`R-OG-71.2`: a reader holding the register does not fail a save."""

    def test_a_refused_replace_is_tried_again(self):
        with tempfile.TemporaryDirectory() as directory:
            real, refused = os.replace, []

            def once(source, target):
                if not refused:
                    refused.append(True)
                    raise PermissionError("in use")
                real(source, target)

            with mock.patch.object(projects.os, "replace", once):
                projects._save(directory, ["a"])
            self.assertEqual(projects.load(directory), ["a"])


class ShootNameTests(unittest.TestCase):
    """A page with a query gets a file name every host accepts."""

    def test_a_query_page_has_a_legal_file_name(self):
        sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
        import shoot

        self.assertEqual(shoot.file_name("/map?run={run}#3d", "dark", 390),
                         "map-run={run}#3d-dark-390.png")
        self.assertEqual(shoot.file_name("/", "system", 768), "runs-system-768.png")


if __name__ == "__main__":
    unittest.main()
