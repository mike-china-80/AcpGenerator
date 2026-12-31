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
def expected_count(pattern, body):
    """The literal of the page, plus 3 per installed provider on `/providers`."""

    extra = 3 * body.count('<article class="card" ') if pattern == "/providers" else 0
    return EXPECTED[pattern] + extra


PAGES = (
    "/",
    "/runs/{id}",
    "/runs/{id}/steps/{step}",
    "/runs/{id}/evidence/{name}",
    "/questions",
    "/profiles",
    "/profiles/{id}",
    "/providers",
    "/ollama",
    "/launch",
    "/consult",
    "/consult/{id}",
    "/map",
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
    # v2.9.0 (R-OG-47.3): the persistent navigation carries one search field on every
    # page, so each count below is the v2.8.0 count plus that one control. The census
    # keeps its meaning: nothing else moved on these pages except where a line says so.
    # The Runs page adds its two filter controls (R-OG-48.1: a search and a filter by state).
    # v2.9.2 changed three rows (each is a count the page's own markup moves):
    # `/` 6 -> 14: the four state figures are filter buttons (R-OG-54.3), the two seeded
    # unfinished runs carry `Mark failed` (R-OG-57.1) and the page carries the one
    # confirmation dialog's two buttons; `/runs/{id}` 7 -> 8: its own `Mark failed`;
    # `/questions` 3 -> 10: per seeded question its options, `Save answer` and, for the
    # next bug-fix run, `Launch bug-fix run` and the dialog's two buttons (R-OG-56).
    # v2.9.3 (R-OG-65.2): `/` 14 -> 23: the eight sortable column headers are buttons and the
    # phone's sort picker is one select.
    # v2.9.3 (R-OG-60.4): the run search is on the Runs page only, so every other page loses
    # the one search field of the navigation: -1 on each row below.
    "/": 23,
    # v2.9.8 (R-OG-91.1): the panel that changes a failed or pending step's agent and model adds its
    # step, agent and model fields and its one button (7 -> 11).
    "/runs/{id}": 11,
    # v2.9.8 (R-OG-87.1): the step page carries the confirmation dialog of "show all" (1 -> 3).
    "/runs/{id}/steps/{step}": 3,
    # v2.9.6 (R-OG-77.5): a run's plan or decisions file, read-only: the theme picker alone.
    "/runs/{id}/evidence/{name}": 1,
    # v2.9.9 (R-OG-93.1): the Alerts card adds its eight toggles (four events x screen/sound).
    "/questions": 17,
    "/profiles": 1,
    "/profiles/{id}": 1,
    # R-OG-39.1: one "Read usage" for the page replaces the seven of the cards.
    # R-OG-52.5: the Auto-refresh toggle joins the page (26 + 1).
    # R-OG-58.4 (v2.9.2): the base of the page, 6; every installed provider adds 3
    # (Use, mode, Test) and a not-installed one adds none. 27 was the v2.9.1 literal
    # for seven installed providers; `expected_count` adds the installed ones.
    # v2.9.6 (R-OG-79.2): the dialog of this page adds its "Test only" button (5 -> 6).
    "/providers": 6,
    # v2.9.3 (R-OG-60.3/60.4): -1 search, +2 for the name field and the one Download.
    "/ollama": 6,
    # R-OG-31.5: the census of the launch page (the role section adds one selector
    # and one model field for each of the twelve profiles, R-OG-33.1).
    # v2.8.0: the closed "Advanced" section adds its one `<summary>` (R-OG-38.1).
    # v2.9.3 (R-OG-62.1): the form's one agent select, its model field and its Refresh join: 56.
    # v2.9.4 (R-OG-71.1): adding a target project joins Advanced - the path field, "List this
    # path" and "Add this project" (55 -> 58).
    "/launch": 58,
    # v2.9.3 (R-OG-59): the form (agent, model, six page boxes, the command box, plan, Send and
    # the dialog's two buttons, the theme and the search) is 15; a consultation with two
    # findings has Keep, Drop and Save text each (6) and the page's two navigation controls.
    # v2.9.3 (R-OG-63.3): the run, phase and role filters, the theme picker and the ten buttons of the 3D view.
    # v2.9.7 (R-OG-84.4): the three camera presets (front, top, side) join the 3D view's controls: 14 -> 17.
    "/map": 17,
    "/consult": 14,
    "/consult/{id}": 7,
}

#: The routes a control's `data-route` must resolve to: the mutating rows of
#: `orchestration.web.server.ROUTE_TABLE`, with the verbs each row serves, written
#: here independently. A control naming a route the tier does not serve, or a verb
#: its row does not answer, reddens instead of pointing at a `404` or a
#: `bad_request` an operator only meets by clicking. `RouteSetTests` compares this
#: table with the route table in both directions (`F9`).
VERBS_BY_ROUTE = {
    # v2.9.2: `fail` (R-OG-57.1), `answer` and `unanswer` (R-OG-56.1) are control verbs.
    "/api/runs/{id}/control": ("stop", "resume", "retry", "fail", "answer", "unanswer", "choose"),
    "/api/transcripts/rotate": ("rotate",),
    # v2.9.2: the bug-fix launch is the existing launch with `bugfix: true` (R-OG-56.3).
    "/api/flows": ("launch", "bugfix"),
    "/api/providers/{id}/usage": ("usage",),
    "/api/providers/{id}/action": ("test", "use", "mode"),
    "/api/ollama/models/{name}/action": ("measure", "download", "uninstall", "stop"),
    "/api/catalogue/{id}/action": ("refresh",),
    # v2.9.3 (R-OG-59): list what leaves, send it once confirmed, keep or drop one finding.
    "/api/consult": ("plan", "send", "finding"),
    # v2.9.4 (R-OG-71.1): echo the resolved path, then add it once that echo is confirmed.
    "/api/projects": ("preview", "add"),
    # v2.9.9 (R-OG-93.2): one Alerts-card toggle persists the sidecar through the service.
    "/api/alerts": ("toggle",),
}

#: The script's own toggles, exempt by a declared reason (`RS-401`): the effect of each is
#: script-side, so it has no route for the census to resolve. `auto-refresh` starts the
#: poll; v2.9.2 adds the four state figures of the Runs page, which filter the list the
#: page already holds (`R-OG-54.3`).
#: v2.9.3 (R-OG-65.2) adds the eight sort buttons of the Runs headers, which reorder the list
#: the page already holds.
SCRIPT_TOGGLES = ("auto-refresh", "filter-active", "filter-completed", "filter-failed",
                  "filter-waiting", "sort-state", "sort-run", "sort-request", "sort-step",
                  "sort-agent", "sort-blocker", "sort-created", "sort-duration",
                  # v2.9.3 (R-OG-63.4): the 3D view's own controls act on the drawing in the page.
                  "view-3d", "view-2d", "turn-left", "turn-right", "tilt-up", "tilt-down",
                  "zoom-in", "zoom-out", "view-back", "view-reset",
                  # v2.9.7 (R-OG-84.4): the camera presets act on the drawing too.
                  "view-front", "view-top", "view-side")

#: The one dialog's own two buttons (`R-OG-8.1`): `app.js` binds them to the
#: pending action, so they carry no verb of their own. Declared once, here.
DIALOG_CONTROLS = ("confirm-cancel", "confirm-accept", "confirm-alt")

#: The page documents the census walks: a pattern and the path a seeded root fills
#: it with.
DEVELOPER = "developer"


def fill(pattern, run_id):
    """The path a page pattern names on a seeded root."""

    if pattern == "/consult/{id}":
        return "/consult/c0ffee000001"
    if pattern.startswith("/profiles/"):
        return pattern.replace("{id}", DEVELOPER)
    return pattern.replace("{id}", run_id).replace("{step}", "plan").replace("{name}", "plan")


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


#: The elements this census judges one by one: the four shapes that act, the
#: `summary` of a disclosure, and the release's own defect shape.
ONE_BY_ONE = re.compile(
    r"<(button|select|input|summary|a)\b[^>]*>", re.IGNORECASE
)
#: Any element that calls itself inert, whatever its tag: the shape v2.5.0 shipped.
INERT_ELEMENT = re.compile(
    r"<([a-z]+)\b[^>]*\bclass=\"[^\"]*\binert-control\b[^\"]*\"[^>]*>", re.IGNORECASE
)


def _candidates(body):
    """``[(start, tag, markup)]`` for every element the census must judge, in order."""

    found = []
    for match in ONE_BY_ONE.finditer(body):
        found.append((match.start(), match.group(1).lower(), match.group(0)))
    for match in INERT_ELEMENT.finditer(body):
        found.append((match.start(), match.group(1).lower(), match.group(0)))
    return sorted(found)


def _label(body, start):
    """The text between one element's start and the next tag, so a plant is named."""

    following = body.find("<", start + 1)
    return body[start:following if following != -1 else len(body)]


def unbound_controls(body, allowlist=None):
    """Every control of one body that neither acts nor says why it cannot (`R-OG-22.1`).

    This is the census **itself**, as one function: the served rows and the planted
    rows both run it, so a plant cannot pass by being counted without being judged
    (`F9`). A control is bound when it carries a verb resolving to a declared route
    that serves that verb, when it is the script's own toggle or one of the dialog's
    two buttons, when it is a labelled field of a form, or when it is `disabled`
    with `Disabled: ` in text beside it.

    ``allowlist`` is the exemption set this call consults - the declared one by
    default. It only ever silences the sentence an inert control earns; the count
    is the caller's, so no exemption can hide a control from
    :func:`controls` (`F20`).
    """

    exempt = CONTROL_ALLOWLIST if allowlist is None else allowlist
    found = []
    labelled = set(re.findall(r'<label[^>]*\bfor="([^"]+)"', body))
    for start, tag, markup in _candidates(body):
        found_attributes = attributes(markup)
        if "inert-control" in found_attributes.get("class", ""):
            label = re.sub(r"<[^>]*>", "", _label(body, start)).strip()
            if f"inert:{label}" in exempt:
                continue
            found.append(_label(body, start))
            continue
        if found_attributes.get("type") == "hidden":
            continue
        if tag == "a" and "data-action" not in found_attributes:
            continue
        if "data-action" in found_attributes:
            route = found_attributes.get("data-route")
            declared = matching_route(route) if route else None
            if declared is None or found_attributes["data-action"] not in VERBS_BY_ROUTE[declared]:
                found.append(_label(body, start))
            continue
        if tag == "summary":
            # A disclosure's summary is bound by the section it opens, and it says
            # which one: an empty summary is the shape this census refuses.
            end = body.find("</summary>", start)
            label = body[start:end] if end != -1 else ""
            if re.sub(r"<[^>]*>", "", label).strip():
                continue
            found.append(_label(body, start))
            continue
        if tag == "button":
            if (found_attributes.get("id") in SCRIPT_TOGGLES
                    or found_attributes.get("id") in DIALOG_CONTROLS):
                continue
            if disabled_with_reason(body, markup):
                continue
            found.append(_label(body, start))
            continue
        if disabled_with_reason(body, markup):
            continue
        if found_attributes.get("id") in labelled:
            continue
        found.append(_label(body, start))
    return found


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
                    measured[pattern], expected_count(pattern, body),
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
        """`F9`: the plant is handed to the census, not only to the counter.

        Counting was all this row did, so a planted button could pass by being
        counted and never judged. It now goes through :func:`unbound_controls` - the
        function the served rows run - and is named there.
        """

        body = self.body("/providers")
        planted = body.replace("</main>", "<button>Do nothing</button></main>", 1)
        self.assertIn("<button>Do nothing</button>", planted)
        self.assertGreater(len(controls(planted)), expected_count("/providers", body))
        self.assertEqual(unbound_controls(body), [], "the shipped page is bound")
        named = unbound_controls(planted)
        self.assertEqual(len(named), 1, named)
        self.assertIn("Do nothing", named[0])

    def test_a_planted_inert_control_reddens_the_span_scan(self):
        body = self.body("/providers")
        planted = body.replace(
            "</main>", '<span class="inert-control">Stop now</span></main>', 1
        )
        self.assertEqual(len(inert_controls(planted)), len(inert_controls(body)) + 1)
        self.assertNotIn("inert:Stop now", CONTROL_ALLOWLIST)
        named = unbound_controls(planted)
        self.assertEqual(len(named), 1, named)
        self.assertIn("Stop now", named[0])

    def test_a_planted_dead_route_reddens_the_census(self):
        # The third plant: a button that carries a verb and a route no row serves.
        body = self.body("/providers")
        planted = body.replace(
            "</main>",
            '<button data-action="use" data-route="/api/providers/anthropic/nothing">'
            "</button></main>",
            1,
        )
        named = unbound_controls(planted)
        self.assertEqual(len(named), 1, named)
        self.assertIn("/api/providers/anthropic/nothing", named[0])

    def test_no_page_carries_an_unbound_control(self):
        """`R-OG-22.4`: the census runs over every page, one function, one verdict."""

        for pattern in PAGES:
            with self.subTest(page=pattern):
                body = self.body(pattern)
                self.assertGreaterEqual(len(controls(body)), expected_count(pattern, body),
                                        "an empty body cannot pass")
                self.assertEqual(unbound_controls(body), [])

    def test_reinstating_one_allowlist_entry_reddens_without_touching_the_census(self):
        """The paired control for the exemption set: it cannot hide a dead control.

        An entry only ever names one declared shape. Handed to the census itself, it
        silences the sentence that shape earns - and the count still exceeds the
        declared figure, because the count is read by a caller the table cannot
        reach. Before `F20` this row asserted its own literal and could not fail.
        """

        body = self.body("/providers")
        dead = '<span class="inert-control">Ghost</span>'
        planted = body.replace("</main>", dead + "</main>", 1)
        self.assertEqual(len(unbound_controls(planted)), 1, "unexempted, it is named")
        self.assertIn("Ghost", unbound_controls(planted)[0])
        reinstated = dict(CONTROL_ALLOWLIST, **{"inert:Ghost": "not a reason"})
        self.assertEqual(
            unbound_controls(planted, allowlist=reinstated), [],
            "the exemption silences the sentence",
        )
        self.assertEqual(inert_controls(planted), inert_controls(body) + [INERT.findall(dead)[0]])
        self.assertGreater(
            len(controls(planted)), expected_count("/providers", body),
            "and the count still reddens: an exemption hides no control",
        )


class RouteSetTests(unittest.TestCase):
    """`R-OG-8.1`, `F9`: the declared verb table **is** the route table's mutations.

    The census resolved `data-route` against a table no row compared with the tier
    that serves it, so a route added to one and not the other was green. The
    comparison is an equality over the declared routes, in both directions, with a
    planted extra and a planted missing row proving it can redden.
    """

    def mutating(self):
        return sorted({row[0] for row in server.ROUTE_TABLE if "POST" in row[1]})

    def test_the_declared_routes_are_the_served_mutations(self):
        self.assertTrue(self.mutating(), "the route table must be read first")
        self.assertEqual(sorted(VERBS_BY_ROUTE), self.mutating())

    def test_a_planted_extra_route_reddens_the_equality(self):
        planted = dict(VERBS_BY_ROUTE, **{"/api/planted": ("nothing",)})
        self.assertNotEqual(sorted(planted), self.mutating())

    def test_a_planted_missing_route_reddens_the_equality(self):
        planted = {name: verbs for name, verbs in VERBS_BY_ROUTE.items()
                   if name != "/api/flows"}
        self.assertNotEqual(sorted(planted), self.mutating())
        self.assertIn("/api/flows", self.mutating(), "the row is the served one")

    def test_every_declared_route_carries_at_least_one_verb(self):
        for name, verbs in VERBS_BY_ROUTE.items():
            with self.subTest(route=name):
                self.assertTrue(verbs)
                self.assertEqual(len(set(verbs)), len(verbs), "a verb is stated once")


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
