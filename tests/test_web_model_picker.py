"""One model list across all three pickers (`R-OG-67`, `R-OG-72.1`).

Launch's single pair, a per-step picker and Consult's picker share one default per
provider (`views_json.default_model`, `R-OG-67.1`/`R-OG-67.2`), one list to choose
from - the measured catalogue together with that default, never empty
(`views_json.model_choices`, `R-OG-67.3`) - and one refusal path and message shape
when a submitted value is outside it, never a silent clamp (`R-OG-67.4`, `R-OG-72.1`).
"""

import sys
import tempfile
import re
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
from support.listing_stub import refresh_lists  # noqa: E402
from orchestration import backends, bridge, consult  # noqa: E402
from orchestration.state import WorkflowError  # noqa: E402
from orchestration.web import server, views_json  # noqa: E402


def fake_spawn():
    """A stub spawn answering one run id, so a launch that is not refused completes."""

    import io

    class Child:
        def __init__(self):
            self.stdout = io.BytesIO(b"run-from-the-child\n")
            self.returncode = 0

        def wait(self):
            return 0

    calls = []

    def spawn(argv, **kwargs):
        calls.append((argv, kwargs))
        return Child()

    return spawn, calls


class ProviderDefaultTests(unittest.TestCase):
    """`R-OG-67.1`: the seven providers each resolve to exactly one default model."""

    def test_the_seven_providers_each_name_one_default(self):
        for provider in bridge.PROVIDERS:
            with self.subTest(provider=provider):
                default = bridge.provider_default_model(provider)
                self.assertIsInstance(default, str)
                self.assertTrue(default, f"{provider} has no default model")

    def test_each_of_the_four_agent_kinds_resolves_its_providers_default(self):
        """`R-OG-67.2`: the agent-to-provider map already used for the usage cards."""

        # `ollama` has no provider: its default is the first installed model (`R-OG-73.2`).
        for kind in (k for k in backends.AGENT_KINDS if k != "ollama"):
            with self.subTest(kind=kind):
                provider = views_json.AGENT_PROVIDER.get(kind)
                self.assertIsNotNone(provider, f"{kind} has no provider mapping")
                expected = bridge.provider_default_model(provider)
                self.assertEqual(views_json.default_model(kind), expected)
                self.assertTrue(expected)


class CataloguePayloadDefaultTests(unittest.TestCase):
    """`GET /api/catalogue/{kind}` carries the default every picker fills on change."""

    @classmethod
    def setUpClass(cls):
        cls.running = fixtures.RunningServer(runs=1, running=False, questions=False)

    @classmethod
    def tearDownClass(cls):
        cls.running.close()

    def test_every_agent_kind_s_payload_names_its_providers_default(self):
        for kind in backends.AGENT_KINDS:
            with self.subTest(kind=kind):
                status, payload = self.running.json(f"/api/catalogue/{kind}")
                self.assertEqual(status, 200)
                self.assertEqual(payload["default"], views_json.default_model(kind))
                self.assertTrue(payload["default"])


class PickerDefaultFillTests(unittest.TestCase):
    """`R-OG-67.2`: the model field is filled with the chosen agent's provider default.

    On Launch's single pair, every per-step picker and Consult's picker alike.
    """

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name) / "state"
        self.root.mkdir()
        # Availability is measured on the host; pin it so every agent kind is pickable
        # on any machine this suite runs on.
        patch = mock.patch.object(
            backends, "agent_server_command", lambda kind: f"/usr/bin/{kind}"
        )
        patch.start()
        self.addCleanup(patch.stop)

    def test_launch_s_single_pair_fills_with_the_default_agent_s_default(self):
        body = server.render_launch_page("127.0.0.1:1", "OK", root=self.root)
        default_kind = views_json.step_agent(None, None, agents=views_json.launch_agents())
        expected = views_json.default_model(default_kind)
        self.assertIn(
            f'<option value="{expected}" selected>',
            body,
        )

    def test_each_per_step_picker_fills_with_its_own_chosen_agent_s_default(self):
        steps = views_json.launch_steps()
        step_agents = dict(zip(steps, backends.AGENT_KINDS))
        self.assertEqual(len(step_agents), len(backends.AGENT_KINDS),
                         "one step per agent kind, so all four are exercised")
        body = server.render_launch_page(
            "127.0.0.1:1", "OK", root=self.root, step_agents=step_agents
        )
        for step, kind in step_agents.items():
            with self.subTest(step=step, kind=kind):
                expected = views_json.default_model(kind)
                field = body.split(f'<select id="model-{step}"', 1)[1].split("</select>", 1)[0]
                self.assertRegex(field, f'<option value="{re.escape(expected)}"[^>]* selected>')

    def test_consults_picker_fills_with_the_default_agent_s_default(self):
        """`R-OG-72.1`: Consult follows `R-OG-67.2` exactly like Launch's pickers."""

        from orchestration.web import reader

        # A run stamps the application id a `ReadOnlyStore` requires (`state.Store`).
        seeder.seed(self.root, runs=1, running=False, questions=False)
        store = reader.ReadOnlyStore(self.root)
        try:
            body = server.render_consult_page(store, "127.0.0.1:1", "OK", root=self.root)
        finally:
            store.close()
        default_kind = views_json.step_agent(None, None, agents=views_json.launch_agents())
        expected = views_json.default_model(default_kind)
        field = body.split('<select id="consult-model"', 1)[1].split("</select>", 1)[0]
        self.assertIn(f'<option value="{expected}" selected>', field)


class RejectNotClampTests(unittest.TestCase):
    """`R-OG-67.3`/`R-OG-67.4`/`R-OG-72.1`: one refusal path, three surfaces.

    A value outside the catalogue plus the provider's default is refused by name -
    never silently replaced by the default and never clamped to the nearest known
    name - and the provider's default is always a valid choice even unmeasured.
    """

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.workspace = Path(self.tmp.name) / "repo"
        (self.workspace / "spec").mkdir(parents=True)
        (self.workspace / "spec" / "flow.md").write_text("# flow\n", encoding="utf-8")
        self.root = self.workspace / "state"
        seeder.seed(self.root, runs=1, running=False, questions=False)
        self.consult_request = {
            "agent": "agy", "model": "", "question": "What is unclear?",
            "pages": ["Launch"], "files": [],
        }
        # `R-OG-80.1`: a name outside the list is refused after a refresh that does not list it.
        refresh_lists(self, "listed-only")

    def launch(self, choices):
        spawn, calls = fake_spawn()
        reply = bridge.handle(self.root, {
            "action": "launch", "confirm": True, "spec": "spec/flow.md",
            "choices": choices,
        }, workspace=self.workspace, spawn=spawn)
        return reply, calls

    def test_launch_s_single_pair_refuses_an_outside_value_by_name(self):
        reply, calls = self.launch({"plan": {"agent": "vibe", "model": "not-a-real-model"}})
        self.assertEqual(reply["code"], bridge.BAD_REQUEST, reply)
        self.assertIn("not-a-real-model", reply["reason"])
        self.assertEqual(calls, [], "a refused model spawned nothing")

    def test_launch_s_single_pair_accepts_the_default_with_nothing_measured(self):
        reply, calls = self.launch(
            {"plan": {"agent": "vibe", "model": views_json.default_model("vibe")}}
        )
        self.assertEqual(reply["code"], bridge.OK, reply)
        self.assertEqual(len(calls), 1)

    def test_a_per_step_picker_refuses_an_outside_value_by_name(self):
        reply, calls = self.launch({
            "plan": {"agent": "vibe", "model": views_json.default_model("vibe")},
            "implement": {"agent": "codex", "model": "not-a-real-model"},
        })
        self.assertEqual(reply["code"], bridge.BAD_REQUEST, reply)
        self.assertIn("not-a-real-model", reply["reason"])
        self.assertEqual(calls, [], "a refused model spawned nothing")

    def test_consults_picker_refuses_an_outside_value_by_name(self):
        with self.assertRaises(WorkflowError) as caught:
            consult.plan(
                self.workspace, dict(self.consult_request, model="not-a-real-model"),
                root=self.root,
            )
        self.assertIn("not-a-real-model", str(caught.exception))

    def test_consults_picker_accepts_the_default_with_nothing_measured(self):
        listed = consult.plan(
            self.workspace,
            dict(self.consult_request, model=views_json.default_model("agy")),
            root=self.root,
        )
        self.assertEqual(listed["model"], views_json.default_model("agy"))

    def test_the_three_surfaces_share_one_message_shape(self):
        launch_reply, _calls = self.launch(
            {"plan": {"agent": "vibe", "model": "not-a-real-model"}}
        )
        with self.assertRaises(WorkflowError) as caught:
            consult.plan(
                self.workspace, dict(self.consult_request, agent="vibe", model="not-a-real-model"),
                root=self.root,
            )
        self.assertEqual(launch_reply["reason"], str(caught.exception),
                         "Launch and Consult refuse through the same message shape")


if __name__ == "__main__":
    unittest.main()
