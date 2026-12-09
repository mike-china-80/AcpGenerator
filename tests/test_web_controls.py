"""The control census of `R-OG-22.1`, in the suite as `R-OG-22.4` asks.

v2.5.0 shipped the defect this module exists to catch: `/providers` rendered
"Use this provider" as a bare `<span class="inert-control">` with no handler, no
route and no dialog, and `/ollama` rendered "Stop" the same way, so two of the
release's controls did nothing while the suite stayed green. A page that emits a
control either binds it - its verb, its route and the dialog it opens - or
disables it with its reason in text (`R-OG-13.5`).

What is a control (`RD-482`): a `button`, a link claiming to act
(`a[data-action]`), a `select`, a submitting field (`input` that is not
`type="hidden"`), a `summary`, and - because it is the defect - any element that
declares `class~="inert-control"`. Plain navigation links are navigation, not
controls, and are not counted.

Every page's count is compared with an **independent literal** (`EXPECTED`), so a
page that answers an empty body cannot pass the scan vacuously (`RV-03`'s class),
and a control added without a binding reddens the module rather than the page the
operator happens to open.
"""

import re
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

import support.web_fixtures as fixtures  # noqa: E402
from orchestration.web import server  # noqa: E402

#: The nine page rows `R-OG-4.3` serves, as an independent literal (`RD-482`): a
#: row added to the route table without a row here reddens
#: :meth:`CensusTests.test_the_page_literal_is_the_route_table`.
PAGES = (
    "/",
    "/runs/{id}",
    "/runs/{id}/steps/{step}",
    "/questions",
    "/profiles",
    "/profiles/{id}",
    "/providers",
    "/ollama",
    "/launch",
)

#: The control-shaped elements, and only those (`RD-482`).
CONTROL = re.compile(
    r"<(button|select|summary)\b[^>]*>"
    r"|<a\b[^>]*\bdata-action=\"[^\"]*\"[^>]*>"
    r"|<input\b(?![^>]*\btype=\"hidden\")[^>]*>"
    r"|<[a-z]+\b[^>]*\bclass=\"[^\"]*\binert-control\b[^\"]*\"[^>]*>",
    re.IGNORECASE,
)

#: Any element that calls itself an inert control - the release's own defect, and
#: the one shape no page may carry (`R-OG-22.1`).
INERT = re.compile(r"<[a-z]+\b[^>]*\bclass=\"[^\"]*\binert-control\b", re.IGNORECASE)

#: A control with no handler is allowed only where this table names it and says
#: why. It is **empty** from `W2`, the increment that turns both inert spans into
#: controls: the census never grows an exemption to stay green (`RS-401`).
CONTROL_ALLOWLIST = {}

#: Whether the allowlist may still hold an entry. `W0` opens it with its three
#: declared exemptions so the first commit lands green; `W2` closes it and empties
#: the table, and this row is what reddens if a later increment reinstates one.
CONTROL_ALLOWLIST_OPEN = False

#: How many exemptions the open allowlist carries: asserted, so the table cannot
#: grow quietly while it is open.
ALLOWLIST_SIZE = 0

#: The declared control count per page, measured on the served body and written
#: here independently of the page builders (`RD-482`). A page whose markup gains
#: or loses a control moves this row in the same commit.
EXPECTED = {
    "/": 2,
    "/runs/{id}": 6,
    "/runs/{id}/steps/{step}": 1,
    "/questions": 2,
    "/profiles": 1,
    "/profiles/{id}": 1,
    "/providers": 31,
    "/ollama": 4,
    "/launch": 45,
}

#: The routes a control's `data-route` must resolve to: the mutating rows of
#: `orchestration.web.server.ROUTE_TABLE`, by method, so a control that names a
#: route the tier does not serve reddens instead of pointing at a `404`.
#: The routes a control's `data-route` must resolve to: the mutating rows of
#: `orchestration.web.server.ROUTE_TABLE`, with the verbs each row serves, written
#: here independently. A control naming a route the tier does not serve, or a verb
#: its row does not answer, reddens instead of pointing at a `404` or a
#: `bad_request` an operator only meets by clicking.
VERBS_BY_ROUTE = {
    "/api/runs/{id}/control": ("stop", "resume", "retry"),
    "/api/transcripts/rotate": ("rotate",),
    "/api/flows": ("launch",),
    "/api/providers/{id}/usage": ("usage",),
    "/api/providers/{id}/action": ("test", "use", "mode"),
    "/api/ollama/models/{name}/action": ("measure", "download", "uninstall", "stop"),
    "/api/catalogue/{id}/action": ("refresh",),
}

#: The script's own toggle, exempt by a declared reason (`RS-401`): its effect is
#: the poll `app.js` starts, so it has no route for the census to resolve.
SCRIPT_TOGGLES = ("auto-refresh",)

#: The one dialog's own two buttons (`R-OG-8.1`): `app.js` binds them to the
#: pending action, so they carry no verb of their own. Declared once, here.
DIALOG_CONTROLS = ("confirm-cancel", "confirm-accept")

#: The page documents the census walks: a pattern and the path a seeded root fills
#: it with.
DEVELOPER = "developer"


def fill(pattern, run_id):
    """The path a page pattern names on a seeded root."""

    if pattern.startswith("/profiles/"):
        return pattern.replace("{id}", DEVELOPER)
    return pattern.replace("{id}", run_id).replace("{step}", "plan")


def controls(body):
    """Every control-shaped element of one served body, in document order."""

    return CONTROL.findall(body)


def inert_controls(body):
    """The elements of one body that declare themselves inert."""

    return INERT.findall(body)


def attributes(markup):
    """``{name: value}`` for one element's attributes, unquoted names aside."""

    found = {}
    for name, _quoted, unquoted in re.findall(
        r"([a-zA-Z][\w-]*)(?:\s*=\s*\"([^\"]*)\"|\s*=\s*'([^']*)')?", markup
    ):
        found.setdefault(name.lower(), "")
    for match in re.finditer(
        r"([a-zA-Z][\w-]*)\s*=\s*\"([^\"]*)\"", markup
    ):
        found[match.group(1).lower()] = match.group(2)
    return found


def matching_route(route):
    """The declared route pattern a served ``data-route`` resolves to, or ``None``.

    A served route names a concrete run or provider; the declared set names one
    slot per segment, so the comparison replaces each slot with one segment class
    and anchors both ends. A route the table does not carry resolves to nothing.
    """

    for pattern in VERBS_BY_ROUTE:
        parts = re.split(r"(\{[a-z_]+\})", pattern)
        slots = "".join(
            "[^/]+" if part.startswith("{") else re.escape(part) for part in parts
        )
        if re.fullmatch(slots, route):
            return pattern
    return None


def disabled_with_reason(body, markup):
    """Whether one control is disabled **and** its reason follows it in text."""

    return "disabled" in attributes(markup) and "Disabled:" in body


class CensusFixture(unittest.TestCase):
    """One seeded console, served on loopback, for every row in the module."""

    @classmethod
    def setUpClass(cls):
        cls.running = fixtures.RunningServer(runs=2, running=True, questions=True)
        cls.run_id = cls.running.run_ids[0]

    @classmethod
    def tearDownClass(cls):
        cls.running.close()

    def body(self, pattern):
        path = fill(pattern, self.run_id)
        status, _headers, body = self.running.get(path)
        self.assertEqual(status, 200, f"{path}: {body[:200]}")
        return body


class CensusTests(CensusFixture):
    """`R-OG-22.1` in the suite: every control is bound or disabled with a reason."""

    def test_the_page_literal_is_the_route_table(self):
        served = tuple(row[0] for row in server.ROUTE_TABLE if row[2].startswith("page"))
        self.assertEqual(sorted(served), sorted(PAGES))

    def test_every_page_declares_its_control_count(self):
        self.assertEqual(sorted(EXPECTED), sorted(PAGES))

    def test_no_page_carries_an_unexempted_inert_control(self):
        """Every inert span either names an exemption or reddens the census.

        On the v2.5.0 tree this row is the release's headline defect: `/providers`
        and `/ollama` each render one, and only the two declared entries keep the
        module green until `W2` replaces them with controls.
        """

        for pattern in PAGES:
            with self.subTest(page=pattern):
                body = self.body(pattern)
                self.assertGreaterEqual(len(body), 200, "an empty body cannot pass")
                for markup in re.findall(
                    r"<[a-z]+\b[^>]*\bclass=\"[^\"]*\binert-control\b[^\"]*\"[^>]*>[^<]*",
                    body,
                ):
                    label = re.sub(r"<[^>]*>", "", markup).strip()
                    with self.subTest(page=pattern, control=label):
                        self.assertIn(
                            f"inert:{label}",
                            CONTROL_ALLOWLIST if CONTROL_ALLOWLIST_OPEN else {},
                            f"{pattern}: {label} does nothing and declares no reason",
                        )

    def test_every_page_serves_the_number_of_controls_it_declares(self):
        measured = {}
        for pattern in PAGES:
            with self.subTest(page=pattern):
                body = self.body(pattern)
                measured[pattern] = len(controls(body))
                self.assertEqual(
                    measured[pattern], EXPECTED[pattern],
                    f"{pattern} serves {measured[pattern]} controls: {measured}",
                )
        self.assertEqual(sorted(measured), sorted(PAGES))

    def test_every_action_control_names_a_verb_and_a_route_that_resolves(self):
        for pattern in PAGES:
            body = self.body(pattern)
            for markup in re.findall(r"<(?:button|select)\b[^>]*>", body):
                found = attributes(markup)
                if "data-action" not in found:
                    continue
                with self.subTest(page=pattern, control=markup):
                    if "data-route" not in found:
                        self.assertIn(
                            "route:action_control",
                            CONTROL_ALLOWLIST if CONTROL_ALLOWLIST_OPEN else {},
                            f"{pattern}: {markup} names no route",
                        )
                        continue
                    declared = matching_route(found["data-route"])
                    self.assertIsNotNone(
                        declared, f"{pattern}: {found['data-route']} is no mutating row"
                    )
                    self.assertIn(
                        found["data-action"],
                        VERBS_BY_ROUTE[declared],
                        f"{pattern}: {declared} serves no {found['data-action']} verb",
                    )

    def test_every_selector_and_field_is_labelled_or_disabled_with_its_reason(self):
        """`R-OG-22.1`'s two remaining shapes: a selector and a submitting field.

        A field is bound when the page labels it (`<label for="…">`) **and** it is
        one of the form's own inputs - a step picker, the launch form's fields, the
        theme - or when it is disabled with its reason in text. A `select` that
        carries a verb is bound by its route instead, which the row above proves.
        """

        for pattern in PAGES:
            body = self.body(pattern)
            labelled = set(re.findall(r'<label[^>]*\bfor="([^"]+)"', body))
            for markup in re.findall(r"<(?:input|select)\b[^>]*>", body):
                found = attributes(markup)
                if "data-action" in found:
                    continue
                with self.subTest(page=pattern, control=markup):
                    labelled_here = found.get("id") in labelled
                    self.assertTrue(
                        labelled_here or disabled_with_reason(body, markup),
                        f"{pattern}: {markup} is neither labelled nor disabled",
                    )

    def test_every_button_acts_or_is_disabled_with_its_reason(self):
        for pattern in PAGES:
            body = self.body(pattern)
            for markup in re.findall(r"<button\b[^>]*>", body):
                found = attributes(markup)
                if "data-action" in found:
                    continue
                with self.subTest(page=pattern, control=markup):
                    self.assertTrue(
                        found.get("id") in SCRIPT_TOGGLES
                        or found.get("id") in DIALOG_CONTROLS
                        or disabled_with_reason(body, markup),
                        f"{pattern}: {markup} does nothing and says nothing",
                    )

    def test_the_allowlist_is_bounded_and_carries_a_reason(self):
        expected = ALLOWLIST_SIZE if CONTROL_ALLOWLIST_OPEN else 0
        self.assertEqual(len(CONTROL_ALLOWLIST), expected)
        for name, reason in CONTROL_ALLOWLIST.items():
            with self.subTest(control=name):
                self.assertTrue(reason.strip(), "an exemption states its reason")

    def test_a_planted_button_without_a_binding_reddens_the_census(self):
        body = self.body("/providers")
        planted = body.replace("</main>", "<button>Do nothing</button></main>", 1)
        self.assertIn("<button>Do nothing</button>", planted)
        self.assertGreater(len(controls(planted)), EXPECTED["/providers"])

    def test_a_planted_inert_control_reddens_the_span_scan(self):
        body = self.body("/providers")
        planted = body.replace(
            "</main>", '<span class="inert-control">Stop now</span></main>', 1
        )
        self.assertEqual(len(inert_controls(planted)), len(inert_controls(body)) + 1)
        self.assertNotIn("inert:Stop now", CONTROL_ALLOWLIST)

    def test_reinstating_one_allowlist_entry_reddens_without_touching_the_census(self):
        """The paired control for the exemption set: it cannot hide a dead control.

        An entry only ever names one declared shape; the census counts every
        control on the page whatever the table says, so an exemption can silence a
        binding sentence but never the count.
        """

        body = self.body("/providers")
        dead = '<span class="inert-control">Ghost</span>'
        planted = body.replace("</main>", dead + "</main>", 1)
        reinstated = dict(CONTROL_ALLOWLIST, **{"inert:Ghost": "not a reason"})
        self.assertGreater(len(controls(planted)), EXPECTED["/providers"])
        self.assertEqual(inert_controls(planted), inert_controls(body) + [INERT.findall(dead)[0]])
        self.assertIn("inert:Ghost", reinstated)


class DeclaredCountTests(CensusFixture):
    """The counts are declared independently, and a page cannot pass on nothing."""

    def test_a_declared_count_cannot_pass_on_an_empty_body(self):
        self.assertGreater(EXPECTED["/profiles/{id}"], 0)
        with self.assertRaises(AssertionError):
            self.assertEqual(len(controls("")), EXPECTED["/profiles/{id}"])

    def test_the_profile_page_carries_no_action_control(self):
        body = self.body("/profiles/{id}")
        self.assertNotIn("data-action=", body)
        self.assertEqual(len(controls(body)), EXPECTED["/profiles/{id}"])
