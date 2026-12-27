"""The Ollama card reads Ollama itself on loopback (`R-OG-35`), offline.

Every check runs against a stub Ollama on a loopback port or against a closed
port; no request leaves loopback and the host's own Ollama is never read.

* **the probe** (`R-OG-35.1`): a stub answering both routes gives the version and
  the models it reports; a closed port gives nothing; a non-loopback host is
  refused before any connection; a probe inside the interval answers from memory;
* **the card** (`R-OG-35.1`, `35.2`, `35.4`): Enabled with the live version and
  models, Disabled with its reason otherwise, `not reported` where nothing is
  measured, `not measured` until a Measure;
* **the actions** (`R-OG-35.3`): enabled while Ollama answers and the write service
  acts, disabled with their reason in text otherwise, and the write service's
  reason wins when both limbs fail (`R-OG-13.5`);
* **the plants** (`R-OG-35.5`): a card that ignores the live models and an action
  enabled while Ollama is closed, each reddening its check.
"""

import re
import sys
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

import support.contracts as contracts  # noqa: E402
import support.web_fixtures as fixtures  # noqa: E402
from orchestration import bridge  # noqa: E402
from orchestration.web import server, views_json  # noqa: E402

#: A live list that no seeded fixture names, so a card reading the seed fails.
LIVE_CELLS = (
    ("gemma:2b-live", "1.6 GB", "Q4_0"),
    ("phi3:mini-live", "2.2 GB", "Q4_K_M"),
)
LIVE_NAMES = [name for name, _size, _quantization in LIVE_CELLS]
AVAILABLE = (server.SERVICE_AVAILABLE, "")
NO_SERVICE = server.SERVICE_DISABLED
CLOSED_REASON = views_json.OLLAMA_CLOSED_REASON


def closed_port():
    return fixtures.closed_loopback_port()


def action_buttons(body):
    """Every model action control of a card, as its opening tag."""

    return re.findall(r'<button type="button" class="action"[^>]*>', body)


def enabled_actions(body):
    return [button for button in action_buttons(body) if "disabled" not in button]


def model_rows(body):
    """``{name: [size, quantization, verdict, actions]}``, the verdict without markup read from the served table."""

    rows = {}
    for row in re.findall(r"<tr>(.*?)</tr>", body, re.DOTALL):
        cells = re.findall(r"<td[^>]*>(.*?)</td>", row, re.DOTALL)
        if len(cells) >= 5:
            rows[cells[0]] = cells[1:3] + [re.sub(r"<[^>]*>", "", cells[3]), cells[4]]
    return rows


def live_rows_match(body, cells):
    """The check of `R-OG-35.2`: one row per reported model, with its size and quantization."""

    rows = model_rows(body)
    return sorted(rows) == sorted(name for name, _s, _q in cells) and all(
        rows[name][0] == size and rows[name][1] == quantization
        for name, size, quantization in cells
    )


def no_action_enabled_while_closed(body):
    """The check of `R-OG-35.3`: while the card reads Disabled, no action is enabled."""

    if "Ollama (Disabled)" not in body:
        return True
    return not enabled_actions(body)


class ProbeTests(unittest.TestCase):
    """`R-OG-35.1`: the loopback probe reads version and models, and nothing else."""

    @classmethod
    def setUpClass(cls):
        cls.stub = fixtures.LoopbackOllama(
            fixtures.ollama_stub_answers(LIVE_CELLS, version="0.9.9")
        )

    @classmethod
    def tearDownClass(cls):
        cls.stub.close()

    def test_a_stub_answering_both_routes_gives_its_version_and_models(self):
        probe = bridge.ollama_probe(port=self.stub.port, now=1000.0, interval=0)
        self.assertEqual(probe["version"], "0.9.9")
        self.assertEqual(
            [(m["name"], m["size"], m["quantization"]) for m in probe["models"]],
            [("gemma:2b-live", "1.6 GB", "Q4_0"), ("phi3:mini-live", "2.2 GB", "Q4_K_M")],
        )
        paths = [path for _method, path, _body in self.stub.requests]
        self.assertIn("/api/version", paths)
        self.assertIn("/api/tags", paths)

    def test_a_closed_port_gives_no_answer(self):
        self.assertIsNone(bridge.ollama_probe(port=closed_port(), now=2000.0, interval=0))

    def test_a_host_off_loopback_is_refused_before_any_connection(self):
        with mock.patch.object(
            bridge.http.client, "HTTPConnection",
            side_effect=AssertionError("a probe left loopback"),
        ):
            self.assertIsNone(bridge.ollama_probe(host="192.0.2.7", port=11434))

    def test_a_probe_inside_the_interval_answers_from_memory(self):
        stub = fixtures.LoopbackOllama(fixtures.ollama_stub_answers(LIVE_CELLS))
        port = stub.port
        first = bridge.ollama_probe(port=port, now=3000.0, interval=10)
        stub.close()
        again = bridge.ollama_probe(port=port, now=3005.0, interval=10)
        later = bridge.ollama_probe(port=port, now=3020.0, interval=10)
        self.assertIsNotNone(first)
        self.assertEqual(again, first, "a burst of loads makes no new connection")
        self.assertIsNone(later, "after the interval the endpoint is asked again")

    def test_a_reply_without_a_version_is_no_answer(self):
        stub = fixtures.LoopbackOllama({"/api/version": {"status": "up"}})
        try:
            self.assertIsNone(bridge.ollama_probe(port=stub.port, now=4000.0, interval=0))
        finally:
            stub.close()


class CardTests(unittest.TestCase):
    """`R-OG-35.1`, `35.2`, `35.4`: the card states what is measured, and nothing else."""

    @classmethod
    def setUpClass(cls):
        cls.root_directory = fixtures.new_root()
        cls.root = cls.root_directory / "state"
        cls.root.mkdir(parents=True)
        fixtures.write_host_state(cls.root)
        cls.snapshot = fixtures.host_state()
        cls.live = fixtures.contract_probe(LIVE_CELLS, version="0.9.9")

    def render(self, probe=None, service=AVAILABLE, measured=None):
        return server.render_ollama_page(
            self.snapshot, measured or {}, "127.0.0.1:1", "ENFORCED",
            service=service, probe=probe,
        )

    def test_answering_reads_enabled_with_the_reported_version_and_models(self):
        body = self.render(probe=self.live)
        self.assertIn("<h2>Ollama (Enabled)</h2>", body)
        self.assertIn("Ollama version 0.9.9.", body)
        self.assertTrue(live_rows_match(body, LIVE_CELLS))

    def test_each_row_reads_not_measured_until_a_measure_lands(self):
        body = self.render(probe=self.live)
        for name in LIVE_NAMES:
            self.assertEqual(model_rows(body)[name][2], "not measured")

    def test_a_measured_verdict_appears_on_its_own_row_only(self):
        measured = {"gemma:2b-live": {"native_tools": True,
                                      "structured_outcome": True,
                                      "state": "present"}}
        body = self.render(probe=self.live, measured=measured)
        rows = model_rows(body)
        self.assertEqual(rows["gemma:2b-live"][2], views_json.VERDICT_STEP)
        self.assertEqual(rows["phi3:mini-live"][2], "not measured")

    def test_a_closed_port_reads_disabled_with_its_reason_in_text(self):
        body = self.render(probe=None)
        self.assertIn("<h2>Ollama (Disabled)</h2>", body)
        self.assertIn(f"Disabled: {CLOSED_REASON}", body)
        self.assertIn("Ollama version not reported.", body)

    def test_closed_with_nothing_recorded_says_no_model_reported(self):
        empty = fixtures.host_state(ollama=dict(fixtures.HOST_OLLAMA, models=[]))
        body = server.render_ollama_page(empty, {}, "127.0.0.1:1", "ENFORCED", probe=None)
        self.assertIn("No model reported.", body)

    def test_the_image_and_gpu_read_not_reported_with_a_native_stub(self):
        body = self.render(probe=self.live)
        self.assertIn("Image not reported, GPU not reported.", body)
        self.assertNotIn("ollama/ollama", body)
        self.assertNotIn("RTX 4090", body, "the seeded GPU is not a measurement")

    def test_the_card_states_no_provider_key_or_external_address(self):
        body = self.render(probe=self.live)
        self.assertNotIn("://", body)
        self.assertIn("127.0.0.1:11434/v1", body)


class ActionTests(unittest.TestCase):
    """`R-OG-35.3`: enabled while Ollama answers, disabled with the reason otherwise."""

    @classmethod
    def setUpClass(cls):
        cls.root = fixtures.new_root() / "state"
        cls.root.mkdir(parents=True)
        fixtures.write_host_state(cls.root)
        cls.snapshot = fixtures.host_state()
        cls.live = fixtures.contract_probe(LIVE_CELLS, version="0.9.9")

    def render(self, probe, service=AVAILABLE):
        return server.render_ollama_page(
            self.snapshot, {}, "127.0.0.1:1", "ENFORCED", service=service, probe=probe,
        )

    def test_the_three_actions_are_enabled_while_ollama_answers(self):
        """v2.9.3 (R-OG-60.3) changed this test: a model Ollama reports is installed, so its row
        offers Measure and Uninstall and no Download (4 for two models); the one Download is the
        field that names a model that is not installed yet (5 in all)."""

        body = self.render(self.live)
        self.assertEqual(len(action_buttons(body)), 5, "two per listed model and one download")
        self.assertEqual(len(enabled_actions(body)), 5)
        for label in ("Measure", "Download", "Uninstall"):
            self.assertIn(f">{label}</button>", body)
        self.assertEqual(body.count('data-action="download"'), 1, "no installed model offers it")
        self.assertEqual(body.count('data-destructive="true"'), 2, "Uninstall is marked destructive")
        self.assertIn("deletes the model", body)
        self.assertNotIn("R-OG-", body, "no requirement id is shown to the operator")

    def test_the_header_and_the_page_say_the_same_state(self):
        """R-OG-60.3: the header's Ollama item is the page's own state."""

        for probe, state in ((self.live, "Enabled"), (None, "Disabled")):
            with self.subTest(state=state):
                body = self.render(probe)
                self.assertIn(f"<h2>Ollama ({state})</h2>", body)
                health = re.search(r'<ul class="health".*?</ul>', body, re.S).group(0)
                self.assertIn(f"Ollama {state.lower()}", health)

    def test_a_planted_header_that_keeps_the_recorded_count_disagrees(self):
        body = self.render(None)
        planted = body.replace("Ollama disabled", "Ollama 2 models recorded")
        health = re.search(r'<ul class="health".*?</ul>', planted, re.S).group(0)
        self.assertNotIn("Ollama disabled", health, "the plant is the defect the check names")

    def test_with_ollama_closed_every_action_is_disabled_and_says_why(self):
        body = self.render(None)
        # Models recorded earlier and not reported keep all three actions (6), plus the field's.
        self.assertEqual(len(action_buttons(body)), 7, "the recorded models stay visible")
        self.assertEqual(enabled_actions(body), [])
        self.assertIn(f"Disabled: {CLOSED_REASON}", body)

    def test_the_write_service_reason_wins_when_both_limbs_fail(self):
        body = self.render(None, service=NO_SERVICE)
        self.assertIn(server.REFUSAL_NO_SERVICE, body)
        self.assertEqual(enabled_actions(body), [])

    def test_a_missing_write_service_disables_actions_even_while_ollama_answers(self):
        body = self.render(self.live, service=NO_SERVICE)
        self.assertEqual(enabled_actions(body), [])
        self.assertIn(server.REFUSAL_NO_SERVICE, body)

    def test_the_stop_control_stays_disabled_with_its_reason(self):
        body = self.render(self.live)
        self.assertEqual(body.count('<button type="button" data-action="stop"'), 1)
        self.assertRegex(body, r'data-action="stop"[^>]*disabled')
        self.assertIn("needs a live", body)


class ServedCardTests(unittest.TestCase):
    """The page as served: the live card, and a card that follows the stub."""

    def test_the_served_card_reads_the_stub_and_follows_it_across_loads(self):
        stub = fixtures.LoopbackOllama(fixtures.ollama_stub_answers(LIVE_CELLS, version="0.9.9"))
        running = fixtures.RunningServer(runs=1, ollama=stub)
        try:
            with mock.patch.object(bridge, "OLLAMA_PROBE_INTERVAL_SECONDS", 0):
                _status, _headers, first = running.get("/ollama")
                self.assertIn("<h2>Ollama (Enabled)</h2>", first)
                self.assertTrue(live_rows_match(first, LIVE_CELLS))
                # The same console, Ollama gone: the endpoint now answers nothing.
                running.server.ollama_endpoint = ("127.0.0.1", closed_port())
                _status, _headers, second = running.get("/ollama")
        finally:
            running.close()
        self.assertIn("<h2>Ollama (Disabled)</h2>", second)
        self.assertEqual(enabled_actions(second), [])

    def test_the_json_card_carries_the_same_answer(self):
        stub = fixtures.LoopbackOllama(fixtures.ollama_stub_answers(LIVE_CELLS, version="0.9.9"))
        running = fixtures.RunningServer(runs=1, ollama=stub)
        try:
            status, payload = running.json("/api/ollama")
        finally:
            running.close()
        self.assertEqual(status, 200)
        self.assertTrue(payload["enabled"])
        self.assertEqual(payload["version"], "0.9.9")
        self.assertEqual([model["name"] for model in payload["models"]], LIVE_NAMES)


class PlantTests(unittest.TestCase):
    """`R-OG-35.5`: each plant reddens its own check, and the suite sees it."""

    @classmethod
    def setUpClass(cls):
        cls.root = fixtures.new_root() / "state"
        cls.root.mkdir(parents=True)
        fixtures.write_host_state(cls.root)
        cls.snapshot = fixtures.host_state()
        cls.live = fixtures.contract_probe(LIVE_CELLS, version="0.9.9")

    def test_plant_one_a_card_that_ignores_the_live_models_reddens_the_check(self):
        """The control: the honest card passes, and the planted card reads the seed."""

        honest = server.render_ollama_page(
            self.snapshot, {}, "127.0.0.1:1", "ENFORCED", service=AVAILABLE, probe=self.live,
        )
        self.assertTrue(live_rows_match(honest, LIVE_CELLS))
        # The plant: the card is rendered as if Ollama had not been asked, so the
        # recorded (seeded) rows stand where the live list should be.
        planted = server.render_ollama_page(
            self.snapshot, {}, "127.0.0.1:1", "ENFORCED", service=AVAILABLE, probe=None,
        )
        self.assertFalse(live_rows_match(planted, LIVE_CELLS), "the plant must redden")
        self.assertEqual(sorted(model_rows(planted)), ["llama3:8b-instruct", "mistral:7b-text"])

    def test_plant_two_an_action_enabled_while_ollama_is_closed_reddens_the_check(self):
        """The control: the honest closed card has no enabled action."""

        honest = server.render_ollama_page(
            self.snapshot, {}, "127.0.0.1:1", "ENFORCED", service=AVAILABLE, probe=None,
        )
        self.assertTrue(no_action_enabled_while_closed(honest))
        # The plant: the gate ignores Ollama, so the write service alone decides.
        with mock.patch.object(server, "ollama_gate", lambda service, card: service):
            planted = server.render_ollama_page(
                self.snapshot, {}, "127.0.0.1:1", "ENFORCED", service=AVAILABLE, probe=None,
            )
        self.assertGreater(len(enabled_actions(planted)), 0, "the plant must enable one")
        self.assertFalse(no_action_enabled_while_closed(planted), "the plant must redden")


if __name__ == "__main__":
    unittest.main()
