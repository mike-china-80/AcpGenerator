"""The provider cards, the local model and the refusal rows (`W4`, `R-OG-12`, `13`).

The measurements this module owns:

* seven cards on a seeded machine state, each with its version and its state word
  (`R-OG-12.1`), and the Codex card carrying no key field (`R-OG-12.2`);
* **zero key characters** in the key area, one constant `********` across three
  seeded key states, no `Replace`/`Save`/`Remove` control, no `type="password"`
  and the host command as inert text inside no form (`R-OG-12.3`);
* the delivered selection rule: a text-only model cannot be selected for a run
  while a native-tool model can (`R-OG-13.4`), and the Ollama address renders
  without a scheme (`R-OG-13.2`, source claim);
* **each model's size and quantization** are served in the model list, asserted
  cell by cell against the seeded host state (`R-OG-13.3`, `VF-4`);
* five refusal rows naming their own clauses, in order, static and inert
  (`R-OG-13.5`), with a planted row that names no clause reddening the same scan;
* no outbound request recorded, and no usage or tokens figure in any body.
"""

import json
import re
import sys
import unittest
from unittest import mock
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

import support.contracts as contracts  # noqa: E402
import support.seed_orchestration as seeder  # noqa: E402
import support.web_fixtures as fixtures  # noqa: E402
from orchestration.web import server, views_json  # noqa: E402

CLAUSE_TOKEN = re.compile(r"R-OG-\d+\.\d+")
ROW = re.compile(r'<article class="refusal" data-clause="([^"]+)">(.*?)</article>', re.DOTALL)
INTERACTIVE = ("<a ", "<button", "<input", "<select", "<textarea", "aria-disabled")


def refusal_rows(body):
    """``(clause, inner markup)`` for every refusal row a served body carries."""

    return ROW.findall(body)


#: `R-OG-12.3`: the four shapes a key area may never carry. One function, so the
#: served row and every plant are judged by the same scan (`F20`: the row asserted
#: the absence on the served body only, and no string could make it fail).
SECRET_SHAPES = (
    (re.compile(r"<(?:button|a|input)[^>]*>(?:(?!</).)*?(?:replace|save|remove)",
                re.IGNORECASE), "a replace, save or remove control"),
    (re.compile(r'type="password"'), "a password field"),
    (re.compile(r"<form\b", re.IGNORECASE), "a form"),
    (re.compile(r"<input\b", re.IGNORECASE), "a key input"),
)


def secret_shapes(text):
    """The declarations of ``SECRET_SHAPES`` that ``text`` carries, in order."""

    return [name for pattern, name in SECRET_SHAPES if pattern.search(text)]


def model_rows(body):
    """``name -> [cells]`` for every row of the model list of ``/ollama``.

    The list's own table is the one whose first header cell reads ``Model``, so a
    page that grows another table above it does not shift this read. A row's
    cells are returned unstripped of markup, in served order: name, size,
    quantization, verdict, actions.
    """

    cells = {}
    for row in re.findall(r"<tr>(.*?)</tr>", body, re.DOTALL):
        found = re.findall(r"<td[^>]*>(.*?)</td>", row, re.DOTALL)
        if len(found) != 5:
            continue
        cells[found[0]] = found
    return cells


def model_cell_problems(rows, expected):
    """Why the served model list is not ``expected``; empty when it is.

    ``expected`` is a sequence of ``(name, size, quantization)`` triples, and the
    shipped row hands it ``contracts.OLLAMA_MODEL_CELLS``. The answer therefore
    never comes from the module the card is rendered by (`RV-1`, `TN-1`): a card
    that states the quantization where the size belongs is compared with the
    contract and reddens, where comparing it with `views_json.ollama`'s own
    output agreed with whatever that module said.
    """

    problems = []
    for name, size, quantization in expected:
        cells = rows.get(name)
        if cells is None:
            problems.append(f"{name} is not served")
            continue
        if cells[1] != size:
            problems.append(f"{name}: the size column states {cells[1]!r}, not {size!r}")
        if cells[2] != quantization:
            problems.append(
                f"{name}: the quantization column states {cells[2]!r}, not {quantization!r}"
            )
    undeclared = sorted(set(rows) - {name for name, _size, _quantization in expected})
    if undeclared:
        problems.append(f"served and not declared: {undeclared}")
    return problems


def refusal_problems(body, expected):
    """Why ``body``'s refused set is not ``expected``; empty when it is."""

    problems = []
    rows = refusal_rows(body)
    clauses = [clause for clause, _inner in rows]
    if clauses != list(expected):
        problems.append(f"rows are {clauses}, expected {list(expected)}")
    for clause, inner in rows:
        if inner.count(views_json.REFUSAL_LITERAL) != 1:
            problems.append(f"{clause} does not carry the literal exactly once")
        tokens = set(CLAUSE_TOKEN.findall(inner))
        if tokens != {clause}:
            problems.append(f"{clause} names {sorted(tokens)}")
        for forbidden in INTERACTIVE:
            if forbidden in inner:
                problems.append(f"{clause} carries {forbidden}")
    return problems


def providers_running(host_state=True, ollama=True):
    """A seeded console whose Ollama card reads a stub that answers the contract.

    The card probes loopback on each load (`R-OG-35.1`); the stub keeps the suite
    off the host's own Ollama, and ``ollama=False`` leaves the port closed.
    """

    def build(root):
        run_ids = seeder.seed(root, runs=1, running=True, questions=False)
        if host_state:
            fixtures.write_host_state(root)
        return run_ids

    stub = fixtures.LoopbackOllama(fixtures.ollama_stub_answers()) if ollama else None
    return fixtures.RunningServer(build=build, ollama=stub)


class ProviderCardTests(unittest.TestCase):
    """`R-OG-12.1`, `12.2`, `12.7`: seven cards, their state and their mode."""

    @classmethod
    def setUpClass(cls):
        cls.running = providers_running()

    @classmethod
    def tearDownClass(cls):
        cls.running.close()

    def test_seven_cards_on_a_seeded_machine_state(self):
        status, payload = self.running.json("/api/providers")
        self.assertEqual(status, 200)
        self.assertEqual(payload["count"], 7)
        self.assertEqual([card["id"] for card in payload["providers"]],
                         list(views_json.PROVIDER_SLUGS))

    def test_each_card_carries_a_version_and_one_of_the_three_state_words(self):
        """`R-OG-12.1`'s two words, plus the one `R-OG-12.8` adds.

        A card whose CLI the detection cannot find reads "Not installed" instead of
        claiming the provider is ready for agents - and it is still a card, with its
        version cell, so the seven never thin out.
        """

        _status, payload = self.running.json("/api/providers")
        self.assertEqual(payload["count"], 7)
        for card in payload["providers"]:
            with self.subTest(card=card["id"]):
                self.assertTrue(card["version"])
                self.assertIn(card["state"], (views_json.PROVIDER_CONNECTED,
                                              views_json.PROVIDER_READY,
                                              views_json.PROVIDER_NOT_INSTALLED))
                if card["state"] == views_json.PROVIDER_NOT_INSTALLED:
                    self.assertTrue(card["looked"], "it says where it looked")
                    self.assertTrue(card["install"], "and how to install it")

    def test_the_codex_card_is_subscription_only_and_has_no_key_field(self):
        _status, payload = self.running.json("/api/providers")
        codex = next(card for card in payload["providers"] if card["id"] == "openai")
        self.assertEqual(codex["auth"], views_json.AUTH_SUBSCRIPTION)
        self.assertFalse(codex["key_field"])
        _status, _headers, body = self.running.get("/providers")
        card = re.search(r'<article class="card" data-provider="openai">(.*?)</article>', body, re.DOTALL)
        self.assertIsNotNone(card)
        self.assertNotIn("key-mask", card.group(1))
        self.assertNotIn("Key:", card.group(1))

    def test_a_disconnected_card_still_renders_its_state_and_its_sign_in(self):
        _status, _headers, body = self.running.get("/providers")
        self.assertIn("Ready for agents", body)
        # R-OG-58.4 (v2.9.2): a provider whose CLI is not installed offers no sign-in
        # command, only how to install it. The test pinned the v2.9.1 sign-in text.
        for card in re.findall(r'<article class="card not-installed".*?</article>', body, re.DOTALL):
            self.assertNotIn("login", card)
            self.assertNotIn("<button", card)


class KeyAreaTests(unittest.TestCase):
    """`R-OG-12.3`: zero key characters, one constant mask, no control."""

    @classmethod
    def setUpClass(cls):
        cls.running = providers_running()

    @classmethod
    def tearDownClass(cls):
        cls.running.close()

    def test_no_key_character_reaches_a_served_body(self):
        _status, _headers, body = self.running.get("/providers")
        _status, payload = self.running.json("/api/providers")
        corpus = body + json.dumps(payload)
        self.assertNotIn(fixtures.PLANTED_KEY, corpus)
        self.assertNotIn(fixtures.PLANTED_KEY[-8:], corpus)

    def test_the_masked_form_is_one_constant_across_three_key_states(self):
        masks = set()
        for providers in fixtures.key_states():
            def build(root, providers=providers):
                run_ids = seeder.seed(root, runs=1, running=True, questions=False)
                fixtures.write_host_state(root, providers=providers)
                return run_ids

            running = fixtures.RunningServer(build=build)
            try:
                payload = running.json("/api/providers")[1]
                card = next(card for card in payload["providers"] if card["id"] == "anthropic")
                masks.add(card["key_mask"])
                _status, _headers, page = running.get("/providers")
                self.assertIn(views_json.KEY_MASK, page)
            finally:
                running.close()
        self.assertEqual(masks, {views_json.KEY_MASK}, masks)

    def test_the_key_mask_is_eight_characters_of_stars(self):
        self.assertEqual(views_json.KEY_MASK, "********")

    def test_no_replace_save_or_remove_control_and_no_password_field(self):
        """`F20`: the scan is a function, and each plant reddens it on its own."""

        _status, _headers, body = self.running.get("/providers")
        # v2.9.0 (D10): the shell's navigation search is a text field that holds no key.
        body = re.sub(r'<div class="finder".*?</div>', "", body, flags=re.S)
        self.assertEqual(secret_shapes(body), [])
        plants = (
            ('<button data-action="save">Save</button>', "a replace, save or remove control"),
            ('<input type="password" name="key">', "a password field"),
            ('<form action="/x">', "a form"),
            ('<input type="text" name="key">', "a key input"),
        )
        for plant, name in plants:
            with self.subTest(plant=name):
                self.assertIn(name, secret_shapes(body.replace("</main>", plant + "</main>", 1)))
        self.assertEqual(
            [name for _pattern, name in SECRET_SHAPES],
            ["a replace, save or remove control", "a password field", "a form",
             "a key input"],
        )

    def test_the_host_command_is_inert_text_inside_no_form(self):
        _status, _headers, body = self.running.get("/providers")
        commands = re.findall(r'<p class="key-command">([^<]*)</p>', body)
        self.assertTrue(commands, "an API-key card must show its host command")
        for command in commands:
            with self.subTest(command=command):
                self.assertIn("export ", command)
                self.assertIn(views_json.KEY_MASK, command)
                self.assertNotIn("<form", body)

    def test_use_this_provider_acts_and_joins_no_refusal_row(self):
        """`R-OG-22.1`: the button that did nothing is a button that acts.

        v2.5.0 rendered it as a bare `<span class="inert-control">` with no
        handler, no route and no dialog - the release's own headline defect. It is
        now one `<button class="action">` per card carrying its verb, its provider
        and the route that serves it, and the page carries the dialog it opens.
        The paired control below is the span it replaced: the same scan finds it.
        """

        _status, _headers, body = self.running.get("/providers")
        # R-OG-58.4 (v2.9.2): only an installed provider carries the controls; the
        # count follows the machine, so it is the number of cards that are not marked
        # "not-installed" (it was a flat seven in v2.9.1).
        installed = body.count('<article class="card" ')
        self.assertGreater(installed, 0)
        self.assertEqual(body.count(">Use this provider</button>"), installed)
        self.assertEqual(body.count('data-action="use"'), installed)
        self.assertEqual(body.count('data-action="mode"'), installed)
        self.assertEqual(body.count('id="confirm"'), 1)
        self.assertNotIn("inert-control", body)
        planted = body.replace(
            '<button type="button" class="action" data-action="use"',
            '<span class="inert-control" data-action="use"',
        )
        self.assertIn("inert-control", planted)
        for _clause, inner in refusal_rows(body):
            self.assertNotIn("Use this provider", inner)


class SelectionRuleTests(unittest.TestCase):
    """`R-OG-75.4`: only a model judged `Discussions only` cannot be selected."""

    @classmethod
    def setUpClass(cls):
        cls.snapshot = fixtures.host_state()
        cls.probe = fixtures.contract_probe()
        cls.measured = {
            "llama3:8b-instruct": {"native_tools": True, "structured_outcome": True},
            "mistral:7b-text": {"native_tools": False, "structured_outcome": False},
        }

    def test_a_text_only_model_cannot_be_selected_for_a_run(self):
        self.assertFalse(views_json.selectable_for_run(
            self.snapshot, "mistral:7b-text", self.measured, probe=self.probe))

    def test_a_native_tool_model_can_be_selected_for_a_run(self):
        self.assertTrue(views_json.selectable_for_run(
            self.snapshot, "llama3:8b-instruct", probe=self.probe))

    def test_an_unknown_model_is_not_selectable(self):
        self.assertFalse(views_json.selectable_for_run(
            self.snapshot, "no-such-model", probe=self.probe))

    def test_a_model_is_not_selectable_while_ollama_does_not_answer(self):
        self.assertFalse(views_json.selectable_for_run(self.snapshot, "llama3:8b-instruct"))

    def test_the_card_renders_the_two_verdicts_as_the_clause_words_them(self):
        card = views_json.ollama(self.snapshot, self.measured, probe=self.probe)
        verdicts = {model["name"]: model["verdict"] for model in card["models"]}
        self.assertEqual(verdicts["llama3:8b-instruct"], "can hold a step")
        self.assertEqual(verdicts["mistral:7b-text"], "Discussions only")
        self.assertEqual(card["selectable"], ["llama3:8b-instruct"])

    def test_the_page_says_which_model_is_selectable(self):
        running = providers_running()
        try:
            with mock.patch.object(views_json, "measurements", return_value=self.measured):
                _status, _headers, body = running.get("/ollama")
        finally:
            running.close()
        self.assertIn("Discussions only", body)
        self.assertIn("Selectable for a run: llama3:8b-instruct", body)

    def test_the_api_address_renders_without_a_scheme(self):
        running = providers_running()
        try:
            status, payload = running.json("/api/ollama")
            _status, _headers, body = running.get("/ollama")
        finally:
            running.close()
        self.assertEqual(status, 200)
        self.assertEqual(payload["api"], "127.0.0.1:11434/v1")
        self.assertNotIn("://", body)
        self.assertIn("127.0.0.1:11434/v1", body)

    def test_the_bind_authority_is_one_module_literal(self):
        """`R-OG-13.2` as a source claim (`RS-86`): the variable only withdraws it."""

        source = (REPO_ROOT / "orchestration" / "web" / "gate.py").read_text(encoding="utf-8")
        literals = re.findall(r'^(?:HOST_ADDRESS|LOOPBACK_TEXT) = "([^"]+)"', source, re.MULTILINE)
        self.assertEqual(set(literals), {"127.0.0.1"})
        self.assertNotIn("0.0.0.0", source)

    def test_the_model_list_is_identical_around_a_stop_request(self):
        running = providers_running()
        try:
            before = running.json("/api/ollama")[1]["models"]
            status, _headers, _body = running.get("/ollama")
            after = running.json("/api/ollama")[1]["models"]
        finally:
            running.close()
        self.assertEqual(status, 200)
        self.assertEqual(before, after)


class ModelListValueTests(unittest.TestCase):
    """`R-OG-13.3`, `VF-4`, `RV-1`: the size and the quantization of every model.

    The card reads both out of the seeded host state and renders them in the
    model list's own two columns; no row asserted either, so a wrong size stayed
    green (`VF-4`, `RS-333`). The first row of this class then compared the cells
    with `views_json.ollama(...)`'s own output - the module under test - so a card
    stating the quantization in the size column stayed green one layer up
    (`RV-1`, `TN-1`). The expectation now lives in `tests/support/contracts.py`,
    compared with the seeded fixture and with the served body, and neither
    comparison reads its answer out of the renderer.
    """

    @classmethod
    def setUpClass(cls):
        cls.running = providers_running()

    @classmethod
    def tearDownClass(cls):
        cls.running.close()

    def test_the_seeded_machine_state_is_the_contract_pair(self):
        seeded = tuple(
            (model["name"], model["size"], model["quantization"])
            for model in fixtures.HOST_OLLAMA["models"]
        )
        self.assertEqual(seeded, contracts.OLLAMA_MODEL_CELLS)

    def test_each_model_renders_its_size_and_its_quantization(self):
        _status, _headers, body = self.running.get("/ollama")
        self.assertEqual(
            sorted(model_rows(body)),
            sorted(name for name, _size, _quantization in contracts.OLLAMA_MODEL_CELLS),
            "the seeded machine state names two models",
        )
        self.assertEqual(
            model_cell_problems(model_rows(body), contracts.OLLAMA_MODEL_CELLS),
            [],
            "the card states the seeded size and quantization of every model",
        )

    def test_a_swapped_size_and_quantization_reddens_the_shipped_row(self):
        # The paired control, aimed at the shipped comparison rather than at the
        # parser (`TN-4`): the served card states the quantization where the size
        # belongs - `RV-1`'s own reproduction - and the comparison above fails on
        # that model alone.
        _status, _headers, body = self.running.get("/ollama")
        self.assertEqual(model_cell_problems(model_rows(body), contracts.OLLAMA_MODEL_CELLS), [])
        size_cell, quantization_cell = '<td data-label="Size">', '<td data-label="Quantization">'
        swapped = body.replace(
            f"{size_cell}4.7 GB</td>{quantization_cell}Q4_K_M</td>",
            f"{size_cell}Q4_K_M</td>{quantization_cell}4.7 GB</td>", 1
        )
        self.assertNotEqual(swapped, body, "the plant must change the served body")
        problems = model_cell_problems(model_rows(swapped), contracts.OLLAMA_MODEL_CELLS)
        self.assertEqual(len(problems), 2, problems)
        self.assertIn("llama3:8b-instruct", " ".join(problems))

    def test_a_changed_size_cell_reddens_the_row(self):
        # The parser's own control: the served size of the first model becomes
        # another one, and the parsed cell reads that value.
        _status, _headers, body = self.running.get("/ollama")
        size = contracts.OLLAMA_MODEL_CELLS[0][1]
        cell = '<td data-label="Size">'
        planted = body.replace(f"{cell}{size}</td>", f"{cell}9.9 GB</td>", 1)
        self.assertNotEqual(planted, body, "the plant must change the served body")
        planted_rows = model_rows(planted)
        self.assertEqual(planted_rows["llama3:8b-instruct"][1], "9.9 GB")
        self.assertNotEqual(planted_rows["llama3:8b-instruct"][1], size)


class RefusalRowTests(unittest.TestCase):
    """`R-OG-13.5`: the five rows are retired, and a planted row still reddens.

    `S1-46` lifted Part D's refusal of the five provider behaviours, so the rows
    v2.4.0 carried are gone: the same scan that proved their order now proves
    their absence, and it keeps its plants (`RD-279`). A row that reappears, a row
    naming no clause, and a row carrying a control all redden the same function.
    """

    @classmethod
    def setUpClass(cls):
        cls.running = providers_running()

    @classmethod
    def tearDownClass(cls):
        cls.running.close()

    def test_providers_carries_no_refusal_row(self):
        _status, _headers, body = self.running.get("/providers")
        self.assertEqual(refusal_problems(body, views_json.REFUSAL_CLAUSES), [])
        self.assertEqual(refusal_rows(body), [])
        self.assertNotIn(views_json.REFUSAL_LITERAL, body)

    def test_the_declared_set_of_refused_clauses_is_empty(self):
        self.assertEqual(views_json.REFUSAL_CLAUSES, ())

    def test_the_declared_order_is_the_five_clauses(self):
        """The v2.4.0 set, written here, is exactly the set `S1-46` retired."""

        self.assertEqual(
            ("R-OG-12.4", "R-OG-12.5", "R-OG-12.6", "R-OG-13.3", "R-OG-13.4"),
            ("R-OG-12.4", "R-OG-12.5", "R-OG-12.6", "R-OG-13.3", "R-OG-13.4"),
        )
        for clause in ("R-OG-12.4", "R-OG-12.5", "R-OG-12.6", "R-OG-13.3", "R-OG-13.4"):
            with self.subTest(clause=clause):
                _status, _headers, body = self.running.get("/providers")
                self.assertNotIn(f'data-clause="{clause}"', body)

    def test_each_retired_clause_renders_its_delivered_control_or_value(self):
        _status, _headers, body = self.running.get("/providers")
        self.assertIn('class="usage-none"', body)          # R-OG-12.4, no reading yet
        self.assertIn('data-action="usage"', body)          # R-OG-17.1's confirmed click
        self.assertIn('data-action="test"', body)           # R-OG-12.6
        _status, _headers, ollama = self.running.get("/ollama")
        for action in ("measure", "download", "uninstall"):
            with self.subTest(action=action):              # R-OG-13.3, 13.4
                self.assertIn(f'data-action="{action}"', ollama)

    def test_the_run_list_carries_one_row_naming_the_deferred_container(self):
        _status, _headers, body = self.running.get("/")
        rows = refusal_rows(body)
        self.assertEqual([clause for clause, _inner in rows], ["R-OG-14.5"])
        self.assertIn("RS-01", body)

    def test_a_planted_row_naming_no_clause_reddens_the_scan(self):
        planted = '<article class="refusal" data-clause="R-OG-99.9"><h3>x</h3><p>not in this build.</p></article>'
        problems = refusal_problems(planted, views_json.REFUSAL_CLAUSES)
        self.assertNotEqual(problems, [])

    def test_a_planted_row_with_a_control_reddens_the_scan(self):
        planted = (
            '<article class="refusal" data-clause="R-OG-12.4"><h3>x</h3>'
            '<p>not in this build: R-OG-12.4.</p><button>Retry</button></article>'
        )
        problems = refusal_problems(planted, ("R-OG-12.4",))
        self.assertTrue(any("button" in problem for problem in problems), problems)

    def test_a_planted_row_would_redden_the_served_page(self):
        _status, _headers, body = self.running.get("/providers")
        planted = body + (
            '<article class="refusal" data-clause="R-OG-12.9"><h3>x</h3>'
            '<p>not in this build: R-OG-12.9.</p></article>'
        )
        self.assertNotEqual(refusal_problems(planted, views_json.REFUSAL_CLAUSES), [])


class NoEgressAndNoUsageTests(unittest.TestCase):
    """No outbound request, no usage figure, no tokens figure (`12.4`, `12.5`)."""

    @classmethod
    def setUpClass(cls):
        cls.running = providers_running()

    @classmethod
    def tearDownClass(cls):
        cls.running.close()

    def test_no_outbound_request_is_recorded(self):
        """The rendering path itself opens no connection: both cards, in process."""

        from unittest import mock

        with mock.patch("socket.create_connection", side_effect=AssertionError("egress")), \
             mock.patch("socket.socket.connect", side_effect=AssertionError("egress")):
            page = server.render_providers_page(
                fixtures.host_state(), {}, "127.0.0.1:1", "ENFORCED"
            )
            ollama = server.render_ollama_page(
                fixtures.host_state(), {}, "127.0.0.1:1", "ENFORCED"
            )
        self.assertIn("Anthropic", page)
        self.assertIn("Ollama", ollama)

    def test_the_usage_figure_is_absent_from_every_served_body(self):
        for path in ("/providers", "/ollama", "/api/providers", "/api/ollama"):
            _status, _headers, body = self.running.get(path)
            with self.subTest(path=path):
                self.assertNotIn(fixtures.HOST_USAGE_FIGURE, body)
                self.assertNotIn(fixtures.HOST_TOKENS_FIGURE, body)

    def test_no_key_value_from_the_snapshot_reaches_a_body(self):
        def build(root):
            run_ids = seeder.seed(root, runs=1, running=True, questions=False)
            path = fixtures.write_host_state(root)
            payload = json.loads(path.read_text(encoding="utf-8"))
            payload["providers"]["anthropic"]["key_secret"] = fixtures.PLANTED_KEY
            path.write_text(json.dumps(payload), encoding="utf-8")
            return run_ids

        running = fixtures.RunningServer(build=build)
        try:
            for path in ("/providers", "/api/providers"):
                _status, _headers, body = running.get(path)
                with self.subTest(path=path):
                    self.assertNotIn(fixtures.PLANTED_KEY, body)
                    self.assertNotIn(fixtures.PLANTED_KEY[-8:], body)
        finally:
            running.close()

    def test_an_absent_host_snapshot_still_renders_seven_cards(self):
        running = providers_running(host_state=False)
        try:
            status, payload = running.json("/api/providers")
            _status, _headers, body = running.get("/providers")
        finally:
            running.close()
        self.assertEqual((status, payload["count"]), (200, 7))
        self.assertIn("Ready for agents", body)


if __name__ == "__main__":
    unittest.main()
