"""The launch surface (`R-OG-20.1`, `R-OG-20.2`, `R-OG-20.4`, `I5`).

Five subjects, each with the control that makes it fail-able:

* **one link opens the surface** (`R-OG-20.1`, `RD-276`): one `<a>` with `target`
  and `rel`, no `window.open(`, no `<form>`, no inline handler, CSP untouched;
* **the choices travel with the launch** (`R-OG-20.2`): the service builds the
  child's argv from the five pickers, validated before any spawn, and a refused
  literal creates no child;
* **nothing acts unconfirmed** (`R-OG-8.1`): a launch without `confirm: true` is
  `declined` and spawns nothing;
* **reflow** (`R-OG-20.4`): no `min-width` above a 320px viewport, no pixel
  `width`, and the transcript and plan text wrap - with a planted `min-width:
  90rem` that reddens the same scanner;
* **focus** (`R-OG-20.4`): every control the surface adds takes the visible ring
  the stylesheet declares, at 3:1 on the accent.

The end-to-end limb - a confirmed launch through the socket creating one run and
the window following it - needs `AF_UNIX`, which this interpreter does not carry
(`BLK-AF-UNIX`, `RS-276`), so the served half is measured as one `Error: ` line
and a `503`, and the spawn half is measured against a stub spawn.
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

import support.seed_orchestration as seeder  # noqa: E402
import support.web_fixtures as fixtures  # noqa: E402
from support.listing_stub import refresh_lists  # noqa: E402
from orchestration import bridge  # noqa: E402
from orchestration.web import server, views_json  # noqa: E402

ASSETS = REPO_ROOT / "orchestration" / "web" / "assets"

#: One `min-width` declaration, whatever its unit. A media-query feature, `(min-width: 64rem)`,
#: is no declaration: it applies only from that width (v2.9.2 adds the one-row header at
#: 64rem), so it can never make a 320 px viewport scroll.
MIN_WIDTH = re.compile(r"(?<!\()min-width\s*:\s*([0-9.]+)\s*(px|rem|em|ch)?")
#: One pixel `width` declaration (not `max-width`, not `border-width`).
PIXEL_WIDTH = re.compile(r"(?<![-a-z])width\s*:\s*([0-9.]+)px")
#: One `outline` declaration carrying a width and a colour.
OUTLINE = re.compile(r"outline\s*:\s*([0-9.]+)px\s+solid\s+(var\(--[a-z-]+\)|#[0-9a-f]{6})")


def width_in_px(value, unit):
    """One declaration's length in CSS pixels, assuming a 16px root."""

    number = float(value)
    if unit == "rem" or unit == "em":
        return number * 16
    if unit == "ch":
        return number * 8
    return number


#: One step's block of the launch form, with the agent it names (`F21`).
ONE_STEP = re.compile(
    r'<fieldset class="one-step" id="step-([a-z-]+)" data-agent="([^"]*)">(.*?)'
    r"</fieldset>",
    re.S,
)
#: The model drop-down of one step, and its entries.
ONE_MODEL_LIST = re.compile(r'<select id="model-[a-z-]+"[^>]*>(.*?)</select>', re.S)
ONE_MODEL = re.compile(r'<option value="([^"]+)"(?: selected)?>')
#: The option one step's picker shows as chosen.
ONE_SELECTED = re.compile(r'<option value="([^"]*)" selected>')
#: The step's own Refresh, with the agent and the route it names.
ONE_REFRESH = re.compile(
    r'<button type="button" class="action" data-action="refresh"'
    r' data-scope="catalogue" data-name="([^"]*)"'
    r' data-step="([a-z-]+)" data-route="([^"]*)">'
)
#: The sentence a step shows beside its model field.
ONE_NOTE = re.compile(
    r'<p class="catalogue" data-catalogue-for="([a-z-]+)">([^<]*)</p>'
)

#: What the script must carry so a step's Refresh follows its own picker (`F21`):
#: declared here, so a build that drops the retarget reddens a row rather than a
#: page. The last entry is the call site, which is what a plant removes.
RETARGET_TOKENS = (
    "function retargetCatalogue(step, kind)",
    'button[data-scope="catalogue"][data-step="',
    'button.setAttribute("data-name", kind)',
    'button.setAttribute("data-route", "/api/catalogue/" + kind + "/action")',
    "retargetCatalogue(step, select.value);",
)


def catalogue_bindings(body):
    """``{step: {...}}``: the agent each step's controls name, judged as one tuple.

    One row of it per step: the agent the fieldset declares, the option its picker
    shows as chosen, the models of its own datalist, the sentence beside the field
    and the agent and route of its own Refresh (`F21`).
    """

    notes = dict(ONE_NOTE.findall(body))
    refreshes = {
        step: (name, route) for name, step, route in ONE_REFRESH.findall(body)
    }
    found = {}
    for step, agent, inner in ONE_STEP.findall(body):
        selected = ONE_SELECTED.findall(inner)
        name, route = refreshes.get(step, ("", ""))
        found[step] = {
            "agent": agent,
            "selected": selected[0] if selected else "",
            "models": ONE_MODEL.findall("".join(ONE_MODEL_LIST.findall(inner))),
            "note": notes.get(step, ""),
            "refresh": name,
            "route": route,
        }
    return found


def misdirected(bindings):
    """The steps whose controls name an agent other than the one they show."""

    wrong = []
    for step, row in sorted(bindings.items()):
        expected = f"/api/catalogue/{row['agent']}/action"
        if (
            row["selected"] != row["agent"]
            or row["refresh"] != row["agent"]
            or row["route"] != expected
        ):
            wrong.append(step)
    return wrong


def retarget_missing(source):
    """The tokens the script is missing to keep a step's Refresh in step."""

    return [token for token in RETARGET_TOKENS if token not in source]


#: What the one default must carry so the list follows the agent it writes
#: (`F24`): the reload a script-written value needs, the retarget and the load
#: inside it. The call site is read from `applyToAll`'s own body, not from the file.
RELOAD_TOKENS = (
    "function reloadCatalogue(control)",
    'control.getAttribute("data-catalogue")',
    "retargetCatalogue(step, control.value);",
    "loadCatalogue(step, control.value);",
)


def function_body(source, name):
    """The text of ``function name(…) {…}`` in ``source``, or ``\"\"``.

    A token set read over the whole script cannot tell a call inside `applyToAll`
    from one anywhere else - the shape that kept `F24` green - so the row reads the
    body of the function the control runs. The body is sliced by matching braces
    from the declaration, and no body this module reads carries a brace in a
    string.
    """

    start = source.find(f"function {name}(")
    if start < 0:
        return ""
    opening = source.find("{", start)
    if opening < 0:
        return ""
    depth = 0
    for index in range(opening, len(source)):
        character = source[index]
        if character == "{":
            depth += 1
        elif character == "}":
            depth -= 1
            if depth == 0:
                return source[start:index + 1]
    return ""


def default_reload_gap(source):
    """Why the one default does not keep each step's catalogue in step, or ``[]``.

    Read from `applyToAll`'s own body - the function the control runs - rather than
    from a token anywhere in the file, which is how `F24` stayed green. The plant
    drives this same predicate, so it reddens the way the defect did rather than
    proving only that a string changed.
    """

    # v2.9.3 (R-OG-62.2) changed this predicate: `applyToAll` (which wrote the plan step's pair
    # into every picker at launch) is replaced by `toggleSameModel`, which writes the form's one
    # pair into each per-step picker when `Same model for all steps` is turned off.
    body = function_body(source, "toggleSameModel")
    reload_body = function_body(source, "reloadCatalogue")
    gap = [token for token in RELOAD_TOKENS if token not in source]
    write = "control.value = same || !agent ? control.options[0].value : agent.value;"
    if write not in body:
        gap.append("the default writes no picker")
    if "reloadCatalogue(control);" not in body:
        gap.append("the default reloads no catalogue")
    elif body.index("reloadCatalogue(control);") < body.index(write):
        gap.append("the reload runs before the write")
    if "retargetCatalogue(step, control.value);" not in reload_body:
        gap.append("the step's Refresh is not retargeted")
    if "loadCatalogue(step, control.value);" not in reload_body:
        gap.append("the step's list is not reloaded")
    return gap


#: What `fillCatalogue` must carry so the model field tracks the chosen agent's own
#: provider default on every change (`R-OG-67.2`): the field it writes and the write
#: itself. The plant removes the write, which is the defect a field that never
#: tracked the chosen agent would have.
FILL_DEFAULT_TOKENS = ('fillModels(field, payload);', 'var chosen = payload.default || "";',
                      'field.value = role ? "" : chosen;')


def fill_default_gap(source):
    """Why `fillCatalogue` does not fill the model field from `payload.default`, or ``[]``.

    Read from `fillCatalogue`'s own body, the way `default_reload_gap` reads
    `toggleSameModel`'s - so the plant drives the same predicate the defect would.
    """

    body = function_body(source, "fillCatalogue") + function_body(source, "fillModels")
    return [token for token in FILL_DEFAULT_TOKENS if token not in body]


class LaunchLinkTests(unittest.TestCase):
    """`R-OG-20.1`: one link, one browsing context, no script in the gesture."""

    def test_the_run_list_carries_the_link(self):
        markup = server.new_run_link()
        self.assertEqual(markup.count("<a "), 1)
        self.assertIn('target="_blank"', markup)
        self.assertIn('rel="noopener"', markup)
        self.assertIn('href="/launch"', markup)
        self.assertIn('id="new-run"', markup)
        self.assertNotIn("<form", markup)
        self.assertNotIn("onclick", markup)

    def test_the_page_is_a_route_and_the_script_never_opens_a_window(self):
        patterns = [row[0] for row in server.ROUTE_TABLE if row[2].startswith("page")]
        self.assertIn("/launch", patterns)
        script = (ASSETS / "app.js").read_text(encoding="utf-8")
        self.assertNotIn("window.open(", script)
        self.assertNotIn(".open(", script)
        # The launched run is followed by this context, not by a second window.
        self.assertIn('window.location.assign("/runs/"', script)

    def test_the_csp_is_untouched_and_admits_the_page_assets(self):
        self.assertIn("form-action 'none'", server.CSP_LITERAL)
        self.assertEqual(server.CSP_LITERAL.count("script-src"), 1)


class LaunchSpawnTests(unittest.TestCase):
    """`R-OG-20.2`/`20.3`: the five choices reach the child's argv, validated."""

    def setUp(self):
        self.scratch = __import__("tempfile").TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        self.workspace = Path(self.scratch.name)
        (self.workspace / "spec").mkdir()
        (self.workspace / "spec" / "flow.md").write_text("# flow\n", encoding="utf-8")
        self.root = self.workspace / "state"
        seeder.seed(self.root, runs=1, running=False, questions=False)
        # `R-OG-80.1`: a name outside the list is refused after a refresh that does not list it.
        refresh_lists(self, "listed-only")

    def spawn(self, reply):
        """A stub spawn answering ``reply`` on its first stdout line."""

        import io

        class Child:
            def __init__(self):
                self.stdout = io.BytesIO(b"run-from-the-child\n")
                self.returncode = 0

            def wait(self):
                return 0

        calls = []

        def fake(argv, **kwargs):
            calls.append((argv, kwargs))
            return Child()

        return fake, calls

    def test_the_pickers_become_one_flag_per_step(self):
        # `R-OG-67.3`: with no catalogue measured, each model must be its agent's
        # provider's default - the one choice an unmeasured picker always accepts.
        fake, calls = self.spawn(None)
        reply = bridge.handle(self.root, {
            "action": "launch", "confirm": True, "spec": "spec/flow.md", "phase": "dev",
            "choices": {
                "plan": {"agent": "vibe", "model": "mistral-large-latest"},
                "implement": {"agent": "codex", "model": "gpt-5.1-codex"},
            },
        }, workspace=self.workspace, spawn=fake)
        self.assertEqual(reply["code"], bridge.OK, reply)
        argv = calls[0][0]
        self.assertIn("--choice", argv)
        self.assertIn("plan:vibe:mistral-large-latest", argv)
        self.assertIn("implement:codex:gpt-5.1-codex", argv)
        self.assertNotIn("review::", argv, "a step with no choice is not passed at all")

    def test_a_refused_literal_creates_no_child(self):
        fake, calls = self.spawn(None)
        for value in ("a;b", "$(id)", "a b", "-x", "../m"):
            with self.subTest(value=value):
                reply = bridge.handle(self.root, {
                    "action": "launch", "confirm": True, "spec": "spec/flow.md",
                    "choices": {"plan": {"agent": "vibe", "model": value}},
                }, workspace=self.workspace, spawn=fake)
                self.assertEqual(reply["code"], bridge.BAD_REQUEST)
        self.assertEqual(calls, [], "a refused choice spawned nothing")

    def write_catalogue(self, kind, models):
        """One measured catalogue under this root, in the store's own layout."""

        from orchestration import backends

        path = backends.catalogue_path(self.root, kind)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            bridge.json.dumps({
                "version": backends.CATALOGUE_VERSION,
                "kind": kind,
                "read_at": "2026-12-09T10:00:00Z",
                "source": "listing command",
                "models": list(models),
                "exit_status": 0,
                "reason": "",
            }),
            encoding="utf-8",
        )

    def runs_count(self):
        from orchestration.state import Store

        store = Store(self.root)
        try:
            return len(store.list_runs())
        finally:
            store.close()

    def test_a_posted_model_outside_the_catalogue_answers_400_and_creates_no_run(self):
        """`R-OG-20.5`: a datalist is not a constraint, so the launch refuses the value.

        `F1`: the refusal exists at the launch and not only in the helper a form
        would call, the sentence names the model, and no child and no run exist
        after it.
        """

        self.write_catalogue("vibe", ["large-1"])
        before = self.runs_count()
        fake, calls = self.spawn(None)
        reply = bridge.handle(self.root, {
            "action": "launch", "confirm": True, "spec": "spec/flow.md",
            "choices": {"plan": {"agent": "vibe", "model": "flash-9"}},
        }, workspace=self.workspace, spawn=fake)
        self.assertEqual(reply["code"], bridge.BAD_REQUEST, reply)
        self.assertIn("flash-9", reply["reason"])
        self.assertEqual(len(reply["reason"].splitlines()), 1)
        self.assertEqual(calls, [], "a refused model spawned nothing")
        self.assertEqual(self.runs_count(), before, "and created no run")

    def test_a_posted_model_inside_the_catalogue_is_admitted(self):
        # The paired control for the row above: the same request, one measured
        # model, reaches the child.
        self.write_catalogue("vibe", ["large-1"])
        fake, calls = self.spawn(None)
        reply = bridge.handle(self.root, {
            "action": "launch", "confirm": True, "spec": "spec/flow.md",
            "choices": {"plan": {"agent": "vibe", "model": "large-1"}},
        }, workspace=self.workspace, spawn=fake)
        self.assertEqual(reply["code"], bridge.OK, reply)
        self.assertIn("plan:vibe:large-1", calls[0][0])

    def test_a_role_s_posted_model_outside_the_catalogue_is_refused_too(self):
        """`R-OG-20.7`: a role's pair takes the same path as a step's (`F1`)."""

        self.write_catalogue("codex", ["gpt-5"])
        (self.workspace / "agents").mkdir(exist_ok=True)
        (self.workspace / "agents" / "ui_designer.md").write_text(
            "# UI Designer\n", encoding="utf-8"
        )
        fake, calls = self.spawn(None)
        reply = bridge.handle(self.root, {
            "action": "launch", "confirm": True, "spec": "spec/flow.md",
            "roles": {"ui_designer": {"agent": "codex", "model": "gpt-9"}},
        }, workspace=self.workspace, spawn=fake)
        self.assertEqual(reply["code"], bridge.BAD_REQUEST, reply)
        self.assertIn("gpt-9", reply["reason"])
        self.assertEqual(calls, [])

    def test_an_unmeasured_catalogue_still_accepts_the_providers_default(self):
        # `RS-265`: *not measured* is never *nothing available* - but `R-OG-67.3` makes the
        # provider's default the one choice an unmeasured catalogue always accepts, not
        # every arbitrary name (see the next test).
        fake, calls = self.spawn(None)
        reply = bridge.handle(self.root, {
            "action": "launch", "confirm": True, "spec": "spec/flow.md",
            "choices": {"plan": {"agent": "vibe", "model": "mistral-large-latest"}},
        }, workspace=self.workspace, spawn=fake)
        self.assertEqual(reply["code"], bridge.OK, reply)
        self.assertEqual(len(calls), 1)

    def test_an_unmeasured_catalogue_refuses_a_name_outside_the_default(self):
        """`R-OG-67.3`: the list is never empty, so a name outside it is refused by name."""

        fake, calls = self.spawn(None)
        reply = bridge.handle(self.root, {
            "action": "launch", "confirm": True, "spec": "spec/flow.md",
            "choices": {"plan": {"agent": "vibe", "model": "unmeasured-1"}},
        }, workspace=self.workspace, spawn=fake)
        self.assertEqual(reply["code"], bridge.BAD_REQUEST, reply)
        self.assertIn("unmeasured-1", reply["reason"])
        self.assertEqual(calls, [])

    def test_an_unconfirmed_launch_spawns_nothing(self):
        fake, calls = self.spawn(None)
        reply = bridge.handle(self.root, {
            "action": "launch", "spec": "spec/flow.md",
        }, workspace=self.workspace, spawn=fake)
        self.assertEqual(reply["code"], bridge.DECLINED)
        self.assertEqual(calls, [])

    def test_one_confirmed_launch_creates_one_child(self):
        fake, calls = self.spawn(None)
        reply = bridge.handle(self.root, {
            "action": "launch", "confirm": True, "spec": "spec/flow.md",
        }, workspace=self.workspace, spawn=fake)
        self.assertEqual(reply["code"], bridge.OK)
        self.assertEqual(reply["run"], "run-from-the-child")
        self.assertEqual(len(calls), 1, "exactly one child for one gesture")


class ReflowTests(unittest.TestCase):
    """`R-OG-20.4`: the narrow layout is the browser's, measured at source."""

    def setUp(self):
        self.stylesheet = (ASSETS / "app.css").read_text(encoding="utf-8")

    def offending(self, text):
        found = []
        for value, unit in MIN_WIDTH.findall(text):
            if width_in_px(value, unit or "px") > 320:
                found.append(value + (unit or "px"))
        return found

    def test_no_min_width_exceeds_a_320px_viewport(self):
        self.assertEqual(self.offending(self.stylesheet), [])

    def test_a_planted_wide_minimum_reddens_the_same_scan(self):
        planted = self.stylesheet + "\n.planted {\n  min-width: 90rem;\n}\n"
        self.assertTrue(self.offending(planted), "the scan cannot see a wide minimum")
        self.assertIn("90rem", self.offending(planted))

    def test_no_pixel_width_is_declared(self):
        self.assertEqual(PIXEL_WIDTH.findall(self.stylesheet), [])

    def test_the_transcript_and_the_plan_wrap(self):
        for selector in (".transcript", "section.plan"):
            self.assertIn(selector, self.stylesheet)
        block = self.stylesheet.split(".transcript,", 1)[1].split("}", 1)[0]
        self.assertIn("overflow-wrap: anywhere", block)

    def test_the_table_scrolls_inside_main_and_a_pre_wraps(self):
        """`R-OG-22.3`: `main` is the one scroll container, and a `pre` wraps.

        v2.5.0 made `pre` a second scroll container, so a profile's long line
        scrolled its own block instead of wrapping; `W3` of v2.6.0 moves it.
        """

        # v2.9.0: `main` also carries its padding, so the rule is read as a block (R-OG-47.2).
        self.assertRegex(self.stylesheet, r"\nmain \{[^}]*\n  overflow-x: auto;\n\}")
        self.assertNotIn("pre {\n  overflow-x: auto;\n}", self.stylesheet)
        self.assertIn("white-space: pre-wrap", self.stylesheet)


class FocusTests(unittest.TestCase):
    """`R-OG-20.4`: every control the surface adds takes the visible ring."""

    def test_the_ring_is_at_least_two_pixels_on_the_accent(self):
        stylesheet = (ASSETS / "app.css").read_text(encoding="utf-8")
        outlines = OUTLINE.findall(stylesheet)
        self.assertTrue(outlines)
        for width, colour in outlines:
            self.assertGreaterEqual(float(width), 2.0)
            self.assertEqual(colour, "var(--focus)")
        # v2.9.0 (R-OG-47.1): the light default's accent is the restrained electric blue.
        self.assertIn("#1f5fd1", stylesheet, "the accent the ring resolves to")

    def test_every_new_control_is_named_in_the_focus_rule(self):
        stylesheet = (ASSETS / "app.css").read_text(encoding="utf-8")
        rule = stylesheet.split("input:focus-visible,", 1)[1].split("{", 1)[0]
        for selector in ("textarea:focus-visible", "select:focus-visible",
                         "button:focus-visible", "a:focus-visible"):
            self.assertIn(selector, rule)
        self.assertIn("outline-offset", stylesheet)


class ApplyToAllTests(unittest.TestCase):
    """`R-OG-20.2`: one default that writes all five pickers."""

    def test_the_script_writes_every_picker(self):
        script = (ASSETS / "app.js").read_text(encoding="utf-8")
        # v2.9.3 (R-OG-62.2): the toggle replaces `applyToAll`; the launch reads one pair.
        self.assertIn("function toggleSameModel()", script)
        self.assertIn('picker.querySelectorAll("[data-choice]")', script)
        self.assertIn('sameBox.addEventListener("change", toggleSameModel);', script)
        self.assertNotIn("applyToAll", script)

    def test_the_page_carries_the_one_default_control(self):
        body = server.render_launch_page("127.0.0.1:1", "OK")
        self.assertEqual(body.count('id="apply-to-all"'), 1)
        self.assertEqual(body.count('data-choice="agent"'), 5)
        self.assertEqual(body.count('data-choice="model"'), 5)

    def test_the_default_reloads_each_step_s_own_catalogue(self):
        """`F24`: the write keeps that step's list, time and Refresh on the agent.

        A programmatic `.value` fires no `change`, so the picker's own listener
        never runs and four steps keep the previous agent's list - the state `F21`
        was returned for, reached without the picker. The reload must sit inside
        `applyToAll()`, after the write, and the plant removes the call the way the
        second attempt's version lacked it and drives the same predicate.
        """

        script = (ASSETS / "app.js").read_text(encoding="utf-8")
        self.assertEqual(default_reload_gap(script), [],
                         "the one default keeps every step's catalogue in step")
        # The plant: the call removed from the default, which is the defect.
        planted = script.replace("          reloadCatalogue(control);\n", "")
        self.assertNotEqual(planted, script, "the plant removed the call")
        self.assertIn("the default reloads no catalogue", default_reload_gap(planted))
        # And the second plant: the list reloaded, the step's Refresh left behind.
        retargeted = script.replace("    retargetCatalogue(step, control.value);\n", "")
        self.assertNotEqual(retargeted, script, "the plant removed the retarget")
        self.assertIn("the step's Refresh is not retargeted",
                      default_reload_gap(retargeted))

    def test_a_picker_without_a_reason_is_not_disabled(self):
        """`F20`: both halves are declared, so this row cannot depend on the host.

        The paired control is the surface's own rule: a picker is disabled only when
        it says why. Both bodies are rendered from a declared agent list - one
        unable to act with its reason, one able - so a machine that happens to carry
        an agent installs nothing into the result. `render_launch_page` reads each
        step's catalogue through `views_json.catalogue` (`R-OG-67.2`/`R-OG-67.3`),
        not through the long-dead `launch_models` this test used to mock.
        """

        import tempfile

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "state"
            root.mkdir()
            unreadable = {
                "kind": "vibe", "measured": False, "models": [], "source": "",
                "read_at": "", "reason": "this agent's catalogue could not be read",
                "default": "mistral-large-latest",
            }
            with mock.patch(
                "orchestration.web.views_json.launch_agents",
                return_value=[("vibe", False, "the vibe executable is not on PATH")],
            ), mock.patch(
                "orchestration.web.views_json.catalogue", return_value=unreadable,
            ):
                blocked = server.render_launch_page("127.0.0.1:1", "OK", root=root)
            self.assertIn("disabled", blocked, "an agent that cannot act says so")
            self.assertIn("the vibe executable is not on PATH", blocked)
            # The apostrophe is escaped (`_escape`), so the substring checked stays after it.
            self.assertIn("catalogue could not be read", blocked)

            readable = {
                "kind": "vibe", "measured": True, "models": ["measured-model"],
                "source": "listing command", "read_at": "2026-12-09T10:00:00Z",
                "reason": "", "default": "mistral-large-latest",
            }
            with mock.patch(
                "orchestration.web.views_json.launch_agents",
                return_value=[("vibe", True, "")],
            ), mock.patch(
                "orchestration.web.views_json.catalogue", return_value=readable,
            ):
                shown = server.render_launch_page("127.0.0.1:1", "OK", root=root)
            self.assertNotIn('data-choice="model" disabled', shown)
            self.assertIn("measured-model", shown)
            self.assertEqual(shown.count("data-choice=\"agent\""), 5)
            self.assertNotIn("data-choice=\"agent\" disabled", shown)


class DefaultFillOnChangeTests(unittest.TestCase):
    """`R-OG-67.2`: choosing an agent fills its model field with its provider's default.

    On Launch's single pair, every per-step picker and Consult's picker alike - the
    one `fillCatalogue` every `select[data-catalogue]` change handler calls
    (`loadCatalogue`), so one script change covers all three.
    """

    def test_fill_catalogue_writes_the_field_from_the_payload_s_default(self):
        script = (ASSETS / "app.js").read_text(encoding="utf-8")
        self.assertEqual(fill_default_gap(script), [],
                         "fillCatalogue does not fill the model field from payload.default")

    def test_a_planted_removal_of_the_write_reddens_the_same_check(self):
        script = (ASSETS / "app.js").read_text(encoding="utf-8")
        planted = script.replace(
            '    field.value = role ? "" : chosen;\n',
            "",
        )
        self.assertNotEqual(planted, script, "the plant removed the write")
        self.assertIn('field.value = role ? "" : chosen;', fill_default_gap(planted))


#: What `addProject` must carry so a successful add reaches the Launch page's own
#: picker (`R-OG-71.1`) without a reload: the reply's own path and the element it writes.
PROJECT_ADD_TOKENS = ('reply.project', 'select.appendChild(option)')


def project_add_gap(source):
    """Why a successful `addProject` leaves the picker unchanged, or ``[]``.

    Read from `addProject`'s own body, the way `fill_default_gap` reads
    `fillCatalogue`'s - so the plant drives the same predicate the defect would.
    """

    body = function_body(source, "addProject")
    return [token for token in PROJECT_ADD_TOKENS if token not in body]


class AddProjectScriptTests(unittest.TestCase):
    """`R-OG-71.1`: a project added from the Launch page joins its own picker."""

    def test_a_successful_add_writes_the_launch_picker_from_the_reply(self):
        script = (ASSETS / "app.js").read_text(encoding="utf-8")
        self.assertEqual(project_add_gap(script), [],
                         "addProject does not write the launch-project picker from the reply")

    def test_a_planted_removal_of_the_picker_write_reddens_the_same_check(self):
        script = (ASSETS / "app.js").read_text(encoding="utf-8")
        planted = script.replace(
            '        var select = document.getElementById("launch-project");\n'
            '        if (select && !select.querySelector(\'option[value="\' + reply.project + \'"]\')) {\n'
            '          var option = element("option", "", reply.project);\n'
            '          option.setAttribute("value", reply.project);\n'
            '          select.appendChild(option);\n'
            '        }\n',
            "",
        )
        self.assertNotEqual(planted, script, "the plant removed the picker update")
        self.assertIn('select.appendChild(option)', project_add_gap(planted))


class ProjectRefusalDisplayTests(unittest.TestCase):
    """`R-OG-71.1`: a refusal's own sentence reaches the page, not a generic one.

    The wire reply of a refused mutation carries `error` (`server.py`'s
    `_serve_mutation`, which never sends a `reason` key), so reading `reply.reason`
    - the shape Consult's own pre-existing `consultResult` calls already carry,
    copied into this new code - always reads `undefined` and falls back to the
    generic sentence, silently dropping the specific refusal `R-OG-71.1` requires
    ("naming the refusal") for the one case this section adds: a `scheme://` path.
    """

    def test_a_preview_refusal_reads_the_wire_s_own_error_key(self):
        script = (ASSETS / "app.js").read_text(encoding="utf-8")
        body = function_body(script, "showProjectPreview")
        self.assertIn("reply.error", body)
        self.assertNotIn("reply.reason", body)

    def test_an_add_refusal_reads_the_wire_s_own_error_key(self):
        script = (ASSETS / "app.js").read_text(encoding="utf-8")
        body = function_body(script, "addProject")
        self.assertIn("reply.error", body)
        self.assertNotIn("reply.reason", body)

    def test_the_undelivered_key_reddens_both_checks(self):
        # Red-first plant: the shape this code actually shipped with, before the fix.
        script = (ASSETS / "app.js").read_text(encoding="utf-8")
        planted = script.replace(
            'projectResult(reply.error || "The path could not be listed.");',
            'projectResult(reply.reason || "The path could not be listed.");',
        ).replace(
            'projectResult(reply.error || "The project was refused.");',
            'projectResult(reply.reason || "The project was refused.");',
        )
        self.assertNotEqual(planted, script, "the plant must change the script")
        self.assertIn("reply.reason", function_body(planted, "showProjectPreview"))
        self.assertIn("reply.reason", function_body(planted, "addProject"))


class CatalogueTests(unittest.TestCase):
    """`R-OG-20.5`: the model field is a combo box over a measured catalogue.

    The list comes from the agent's own catalogue - its listing command or the
    configuration it keeps on this machine - and never from a list a builder typed.
    One agent with three models fills three entries, a second agent's catalogue is
    a different list, an agent whose catalogue could not be read states the reason
    and offers only its default, and a model outside the list is refused by name.
    """

    def setUp(self):
        import tempfile

        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name) / "state"
        self.root.mkdir()
        # Availability is measured on the host; the rows below assume every agent is
        # installed, so the first one pickable is the first one listed on any machine.
        from orchestration import backends

        patch = mock.patch.object(
            backends, "agent_server_command", lambda kind: f"/usr/bin/{kind}"
        )
        patch.start()
        self.addCleanup(patch.stop)

    def tearDown(self):
        self.directory.cleanup()

    def write(self, kind, models, source="listing command", read_at="2026-12-09T10:00:00Z"):
        from orchestration import backends

        path = backends.catalogue_path(self.root, kind)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            bridge.json.dumps({
                "version": backends.CATALOGUE_VERSION,
                "kind": kind,
                "read_at": read_at,
                "source": source,
                "models": models,
                "reason": "" if models else bridge.REFUSAL_NO_CATALOGUE,
            }),
            encoding="utf-8",
        )

    def test_the_refresh_reply_carries_the_measured_list_and_its_time(self):
        """`F13`: the served answer to "Refresh models" is what the page renders.

        The click's reply must carry `catalogue`, and `kind` with it, because the
        page fills the step's list from `reply.catalogue` - a tier that forwards the
        status and drops the list leaves the click blanking the very list it was
        meant to fill. The paired control is a service reply with no `catalogue`:
        then no such key travels at all, so a page never reads a guessed value.
        """

        running = fixtures.RunningServer(runs=1, running=False, questions=False)
        measured = {
            "version": 1, "kind": "vibe", "read_at": "2026-12-09T10:00:00Z",
            "source": "listing command", "models": ["large-1", "fast-2"],
            "exit_status": 0, "reason": "",
        }
        headers = {"Origin": running.origin, "Content-Type": "application/json"}
        body = bridge.json.dumps({"verb": "refresh", "confirm": True})
        try:
            with mock.patch(
                "orchestration.web.client.request",
                return_value={"code": bridge.OK, "kind": "vibe", "catalogue": measured},
            ):
                status, _headers, answer = running.request(
                    "POST", "/api/catalogue/vibe/action", headers=headers, body=body
                )
            self.assertEqual(status, 200, answer)
            payload = bridge.json.loads(answer)
            self.assertEqual(payload["catalogue"]["models"], ["large-1", "fast-2"])
            self.assertEqual(payload["catalogue"]["read_at"], "2026-12-09T10:00:00Z")
            self.assertEqual(payload["kind"], "vibe", "the page knows which list it got")
            with mock.patch(
                "orchestration.web.client.request",
                return_value={"code": bridge.OK},
            ):
                status, _headers, answer = running.request(
                    "POST", "/api/catalogue/vibe/action", headers=headers, body=body
                )
        finally:
            running.close()
        self.assertEqual(status, 200, answer)
        self.assertNotIn("catalogue", bridge.json.loads(answer))

    def test_a_measured_catalogue_fills_the_combo_box_and_shows_its_time(self):
        self.write("vibe", ["large-1", "fast-2", "flash-3"])
        body = server.render_launch_page("127.0.0.1:1", "OK", root=self.root)
        for model in ("large-1", "fast-2", "flash-3"):
            with self.subTest(model=model):
                # `R-OG-78.5`: with a vibe catalogue and no table entry in it, the first is chosen.
                chosen = " selected" if model == "large-1" else ""
                self.assertIn(f'<option value="{model}"{chosen}>{model}</option>', body)
        self.assertIn("2026-12-09T10:00:00Z", body, "the reading states its time")
        self.assertEqual(body.count('<select id="model-'), 6, "one list per step and the form's own")

    def test_a_second_agent_s_catalogue_is_a_different_list(self):
        self.write("vibe", ["large-1", "fast-2", "flash-3"])
        self.write("codex", ["gpt-5", "gpt-5-mini"])
        first = server.render_launch_page("127.0.0.1:1", "OK", root=self.root)
        self.assertNotIn("gpt-5", first, "the form lists the chosen agent's models")
        from orchestration.web import views_json

        swapped = views_json.catalogue(self.root, "codex")
        self.assertEqual(swapped["models"], ["gpt-5", "gpt-5-mini"])
        self.assertIn('data-catalogue="plan"', first, "the field reloads on change")

    def test_each_step_names_its_own_agent_and_no_step_the_first_one(self):
        """`F21`: the Refresh of a step measures **that step's** agent.

        Two agents with distinct catalogues, the second step set to the second
        agent: that step's datalist, its reading time and its Refresh are `codex`'s,
        and the four others stay the first pickable agent's. The paired control
        hands the *served* body one step's controls pointing at another agent -
        the defect as a string - and the same predicate reports it.
        """

        self.write("vibe", ["large-1", "fast-2"], read_at="2026-12-09T10:00:00Z")
        self.write("codex", ["gpt-5", "gpt-5-mini"], read_at="2026-12-09T11:30:00Z")
        body = server.render_launch_page(
            "127.0.0.1:1", "OK", root=self.root,
            step_agents={"plan-review": "codex"},
        )
        bindings = catalogue_bindings(body)
        self.assertEqual(sorted(bindings), sorted(views_json.launch_steps()),
                         "one row per step")
        self.assertEqual(misdirected(bindings), [],
                         "every step's controls name the agent it shows")
        second = bindings["plan-review"]
        self.assertEqual(second["agent"], "codex")
        # `R-OG-67.3`: the list is the measured catalogue together with the provider's
        # default (`openai`'s `gpt-5.1-codex`), appended since it is not already measured.
        self.assertEqual(second["models"], ["gpt-5", "gpt-5-mini", "gpt-5.1-codex"])
        self.assertIn("2026-12-09T11:30:00Z", second["note"],
                      "the reading time is that agent's own")
        self.assertEqual(second["route"], "/api/catalogue/codex/action")
        first = bindings["plan"]
        self.assertEqual(first["agent"], "vibe")
        # `R-OG-78.5`: vibe's catalogue carries its own default, so the table entry is not added.
        self.assertEqual(first["models"], ["large-1", "fast-2"])
        self.assertIn("2026-12-09T10:00:00Z", first["note"])
        self.assertEqual(len({row["agent"] for row in bindings.values()}), 2,
                         "the two agents the form offers are both in use")
        self.assertEqual(body.count(">Refresh models"), 6, "one Refresh per step and the form's own")
        # The plant: the same body with the second step's Refresh and datalist
        # pointed at the first agent - the defect `F21` records, as a string.
        planted = (
            body.replace('data-name="codex" data-step="plan-review"',
                         'data-name="vibe" data-step="plan-review"')
                .replace('data-route="/api/catalogue/codex/action"',
                         'data-route="/api/catalogue/vibe/action"')
        )
        self.assertNotEqual(planted, body, "the plant changed the body")
        self.assertEqual(misdirected(catalogue_bindings(planted)), ["plan-review"],
                         "the row reddens when a step names another agent")

    def test_the_script_keeps_a_step_s_refresh_on_that_step_s_agent(self):
        """`F21`, the second limb: the click after a change measures the new agent.

        The served markup is the precondition; the script is what keeps it true
        when a person changes the picker, and the paired control is the same source
        with the call site removed - a plant built from a string, not from an edit.
        """

        source = (ASSETS / "app.js").read_text(encoding="utf-8")
        self.assertEqual(retarget_missing(source), [],
                         "the script retargets the step's Refresh")
        planted = source.replace("        retargetCatalogue(step, select.value);\n", "")
        self.assertNotEqual(planted, source, "the plant removed the call site")
        self.assertIn("retargetCatalogue(step, select.value);",
                      retarget_missing(planted))

    def test_an_unreadable_catalogue_states_its_reason(self):
        body = server.render_launch_page("127.0.0.1:1", "OK", root=self.root)
        self.assertIn("model catalogue could not be read on this machine", body)
        # `R-OG-67.3`: the field is never empty of valid choices - an unreadable catalogue
        # still offers the agent's provider's default (`vibe` is the first pickable agent
        # here, so `mistral`'s default).
        self.assertIn(
            '<option value="mistral-large-latest" selected>mistral-large-latest</option></select>',
            body)

    def test_a_model_outside_the_measured_list_is_refused_by_name(self):
        from orchestration import backends

        self.write("vibe", ["large-1"])
        available = backends.catalogue_models(self.root, "vibe")
        self.assertEqual(available, ["large-1"])
        _argv, refusal = backends.select_model("vibe", "flash-9", available=available)
        self.assertIsNotNone(refusal, "a datalist is not a constraint")
        self.assertIn("flash-9", refusal)
        self.assertIsNone(backends.select_model("vibe", "large-1", available=available)[1])

    def test_an_unmeasured_catalogue_refuses_no_choice(self):
        from orchestration import backends

        self.assertIsNone(backends.catalogue_models(self.root, "vibe"))
        self.assertIsNone(backends.select_model("vibe", "anything", available=None)[1])

    def stub_executable(self, mode=0o755):
        """A real, absolute, executable file for the listing child to resolve to."""

        import os
        import tempfile as temp

        directory = temp.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        path = Path(directory.name) / ("opencode.exe" if os.name == "nt" else "opencode")
        path.write_text("#!/bin/sh\n", encoding="utf-8")
        path.chmod(mode)
        return str(path)

    def test_only_the_one_verified_listing_command_is_spawned(self):
        """`R-A-62`: the one listing command, spawned by its absolute path.

        The argv's first word is the resolved executable and not the bare name: a
        bare name is whatever `PATH` says when the service runs, and the service is
        not the operator's interactive shell.
        """

        calls = []
        executable = self.stub_executable()

        class Stub:
            returncode = 0

            def __init__(self, *args, **kwargs):
                calls.append((args[0], kwargs))

            def communicate(self, timeout=None):
                return b"m1\nm2\n", b""

        self.assertIsNone(bridge.listing_models("qwen", spawn=Stub))
        self.assertIsNone(bridge.listing_models("codex", spawn=Stub))
        self.assertEqual(calls, [], "no subcommand that this host does not have")
        self.assertEqual(
            bridge.listing_models("opencode", spawn=Stub, resolve=lambda name: executable),
            ["m1", "m2"],
        )
        self.assertEqual(calls[0][0], [executable, "models"], "the absolute path, not PATH")
        self.assertIs(calls[0][1]["stdin"], bridge.subprocess.DEVNULL)
        self.assertNotIn("shell", calls[0][1])

    def test_an_unresolvable_listing_command_is_not_spawned(self):
        # `R-A-62`'s paired control: no absolute executable, no child at all.
        calls = []

        class Stub:
            def __init__(self, *args, **kwargs):
                calls.append(args)

        self.assertIsNone(
            bridge.listing_models("opencode", spawn=Stub, resolve=lambda name: "")
        )
        self.assertEqual(calls, [], "an unresolved name never reaches a spawn")

    def test_a_group_or_other_writable_executable_is_refused(self):
        """`F20`: the behaviour is asserted first, so a broken helper cannot mask it.

        The row used to assert the private helper before the behaviour, so a
        regression in `_spawnable` reddened here as an `AttributeError` about a
        helper and never as "the listing child ran an executable this user's group
        can rewrite".
        """

        import os

        if os.name == "nt":
            self.skipTest("nt reports one mode for every file (BLK-POSIX-MODE)")
        writable = self.stub_executable(mode=0o775)
        self.assertIsNone(
            bridge.listing_models("opencode", spawn=lambda *a, **k: None,
                                  resolve=lambda name: writable),
            "a group-writable executable is not spawnable",
        )
        self.assertTrue(bridge._spawnable(self.stub_executable()))

    def test_the_resolver_finds_the_first_match_on_the_service_path(self):
        """`R-A-62`, `F3`: the search itself is a row, and a shadowing stub wins.

        `executable_path` is what turns a bare name into the absolute executable the
        clause names. A directory earlier on `PATH` that carries the same name is
        the shadowing case: the first match is taken, and nothing later on the path
        is consulted.
        """

        import os
        import tempfile

        first = tempfile.TemporaryDirectory()
        second = tempfile.TemporaryDirectory()
        self.addCleanup(first.cleanup)
        self.addCleanup(second.cleanup)
        name = "opencode.exe" if os.name == "nt" else "opencode"
        shadow = Path(first.name) / name
        shadow.write_text("#!/bin/sh\n", encoding="utf-8")
        shadow.chmod(0o755)
        (Path(second.name) / name).write_text("#!/bin/sh\n", encoding="utf-8")
        environ = {"PATH": os.pathsep.join([first.name, second.name])}
        self.assertEqual(
            bridge.executable_path(name, environ=environ, home=first.name),
            str(shadow),
        )
        self.assertEqual(
            bridge.executable_path(name, environ={"PATH": second.name}, home=first.name),
            str(Path(second.name) / name),
        )
        self.assertEqual(
            bridge.executable_path("acpgen-no-such-cli", environ=environ, home=first.name), ""
        )

    def test_the_resolver_searches_the_user_s_install_directory(self):
        # The service never sees a shell profile: `~/.local/bin` is searched
        # explicitly, which is where every CLI on this host actually lives.
        import os
        import tempfile

        home = tempfile.TemporaryDirectory()
        self.addCleanup(home.cleanup)
        name = "acpgen-stub-cli.exe" if os.name == "nt" else "acpgen-stub-cli"
        target = Path(home.name) / ".local" / "bin" / name
        target.parent.mkdir(parents=True)
        target.write_text("#!/bin/sh\n", encoding="utf-8")
        target.chmod(0o755)
        self.assertEqual(
            bridge.executable_path(name, environ={"PATH": ""}, home=home.name), str(target)
        )

    def test_a_relative_path_entry_is_not_searched(self):
        """`A-1`: a relative `PATH` entry resolves against the operator's checkout."""

        import os
        import tempfile

        home = tempfile.TemporaryDirectory()
        self.addCleanup(home.cleanup)
        relative = Path(home.name) / "bin"
        relative.mkdir()
        name = "acpgen-relative-cli.exe" if os.name == "nt" else "acpgen-relative-cli"
        (relative / name).write_text("#!/bin/sh\n", encoding="utf-8")
        here = os.getcwd()
        try:
            os.chdir(home.name)
            self.assertEqual(
                bridge.executable_path(name, environ={"PATH": "bin"}, home=home.name), "",
                "a relative entry is skipped, so nothing resolves against the cwd",
            )
        finally:
            os.chdir(here)
        self.assertEqual(
            bridge.executable_path(name, environ={"PATH": str(relative)}, home=home.name),
            str(relative / name),
            "the same directory by its absolute path is searched",
        )

    def test_an_unknown_catalogue_kind_answers_one_fixed_sentence(self):
        """`A-4`: the refusal echoes no operand, on either tier."""

        from orchestration.web import views_json

        for kind in ("../../etc/passwd", "oracle", ""):
            with self.subTest(kind=kind):
                reply = bridge.catalogue_action(self.root, {"kind": kind})
                self.assertEqual(reply["reason"], bridge.REFUSAL_UNKNOWN_AGENT)
                self.assertNotIn("passwd", reply["reason"])
                with self.assertRaises(ValueError) as caught:
                    views_json.catalogue(self.root, kind)
                self.assertEqual(str(caught.exception), bridge.REFUSAL_UNKNOWN_AGENT)

    def test_a_directory_is_not_an_executable(self):
        import tempfile as temp

        directory = temp.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.assertFalse(bridge._spawnable(directory.name))
        self.assertFalse(bridge._spawnable("/nonexistent/acpgen-no-such-file"))

    def test_the_configuration_form_reads_a_file_and_never_executes(self):
        import json
        import tempfile as temp

        with temp.TemporaryDirectory() as home:
            target = Path(home) / ".qwen" / "settings.json"
            target.parent.mkdir(parents=True)
            target.write_text(json.dumps({"models": ["cfg-1", {"id": "cfg-2"}]}), encoding="utf-8")
            with mock.patch.object(bridge.subprocess, "Popen", side_effect=AssertionError("spawn")):
                reading = bridge.read_model_file("qwen", home)
            self.assertEqual(reading.models, ["cfg-1", "cfg-2"])
        self.assertEqual(bridge.read_model_file("qwen", "/nonexistent-home").models, [])


class ListingChildTests(unittest.TestCase):
    """`R-A-62`: the listing child's exit status is recorded, and it never lies.

    A child that exits non-zero answers no catalogue, whatever it printed, so a
    probe that errored cannot erase the last measurement; a child that exits zero
    records its status beside the reading time in the sidecar it writes.
    """

    def setUp(self):
        import tempfile

        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name) / "state"
        self.root.mkdir()
        self.executable = self.real_executable()

    def real_executable(self):
        import os
        import tempfile

        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        path = Path(directory.name) / ("opencode.exe" if os.name == "nt" else "opencode")
        path.write_text("#!/bin/sh\n", encoding="utf-8")
        path.chmod(0o755)
        return str(path)

    def spawn(self, output, status):
        calls = []

        class Child:
            def __init__(self, argv, **kwargs):
                calls.append(argv)
                self.returncode = status

            def communicate(self, timeout=None):
                return output, b""

        return Child, calls

    def resolve(self, name):
        return self.executable

    def stored(self, kind="opencode"):
        from orchestration import backends

        return backends.read_catalogue(self.root, kind)

    def test_a_child_that_exits_zero_records_its_status_with_the_reading(self):
        spawn, calls = self.spawn(b"m1\nm2\n", 0)
        payload = bridge.agent_catalogue(
            self.root, "opencode", refresh=True, spawn=spawn, resolve=self.resolve,
            now="2026-12-09T10:00:00Z",
        )
        self.assertEqual(payload["models"], ["m1", "m2"])
        self.assertEqual(payload["exit_status"], 0)
        self.assertEqual(payload["read_at"], "2026-12-09T10:00:00Z")
        self.assertEqual(self.stored()["exit_status"], 0, "the status reaches the sidecar")
        self.assertEqual(len(calls), 1)

    def test_a_child_that_fails_writes_no_list_over_the_previous_catalogue(self):
        spawn, _calls = self.spawn(b"m1\nm2\n", 0)
        bridge.agent_catalogue(self.root, "opencode", refresh=True, spawn=spawn,
                               resolve=self.resolve, now="2026-12-09T10:00:00Z")
        failing, calls = self.spawn(b"garbage\n", 2)
        payload = bridge.agent_catalogue(self.root, "opencode", refresh=True,
                                         spawn=failing, resolve=self.resolve,
                                         now="2026-12-09T11:00:00Z")
        self.assertEqual(payload["models"], ["m1", "m2"], "the last reading stands")
        self.assertEqual(payload["exit_status"], 2)
        self.assertIn("2", payload["reason"])
        self.assertEqual(len(calls), 1, "one child, one attempt")
        stored = self.stored()
        self.assertEqual(stored["models"], ["m1", "m2"], "the sidecar is not overwritten")
        self.assertEqual(stored["read_at"], "2026-12-09T10:00:00Z",
                         "a failed read moves no reading time")
        self.assertNotIn("garbage", bridge.json.dumps(stored))

    def test_a_failure_with_no_previous_reading_states_its_status(self):
        failing, _calls = self.spawn(b"garbage\n", 3)
        payload = bridge.agent_catalogue(self.root, "opencode", refresh=True,
                                         spawn=failing, resolve=self.resolve)
        self.assertEqual(payload["models"], [])
        self.assertEqual(payload["exit_status"], 3)
        self.assertEqual(payload["source"], bridge.NO_CATALOGUE)
        self.assertIsNone(self.stored(), "nothing was written")

    def measured(self):
        """One measured catalogue to stand on, with its reading time."""

        spawn, _calls = self.spawn(b"m1\nm2\n", 0)
        bridge.agent_catalogue(self.root, "opencode", refresh=True, spawn=spawn,
                               resolve=self.resolve, now="2026-12-09T10:00:00Z")
        return self.stored()

    def test_a_child_that_never_answers_keeps_the_previous_catalogue(self):
        """`F14`: a timeout is a failed read, not "this agent lists nothing"."""

        before = self.measured()

        class Hanging:
            returncode = None

            def __init__(self, argv, **kwargs):
                pass

            def communicate(self, timeout=None):
                raise bridge.subprocess.TimeoutExpired("opencode", timeout)

            def kill(self):
                self.returncode = -9

        payload = bridge.agent_catalogue(
            self.root, "opencode", refresh=True, spawn=Hanging, resolve=self.resolve,
            now="2026-12-09T11:00:00Z",
        )
        self.assertEqual(payload["models"], ["m1", "m2"], "the last reading stands")
        self.assertEqual(payload["read_at"], "2026-12-09T10:00:00Z",
                         "a failed read moves no reading time")
        self.assertEqual(payload["reason"], bridge.REFUSAL_LISTING_TIMEOUT,
                         "a child that never answered says so (`F23`)")
        self.assertNotEqual(payload["reason"], bridge.REFUSAL_LISTING_EMPTY,
                            "a timeout is not an answer")
        self.assertEqual(self.stored(), before, "no byte of the sidecar moved")

    def test_an_absent_executable_keeps_the_previous_catalogue(self):
        """`F14`: an unresolvable command is a failed read, not an empty catalogue."""

        before = self.measured()
        spawn, calls = self.spawn(b"m1\nm2\n", 0)
        payload = bridge.agent_catalogue(
            self.root, "opencode", refresh=True, spawn=spawn,
            resolve=lambda name: "", now="2026-12-09T11:00:00Z",
        )
        self.assertEqual(calls, [], "no executable, so no child")
        self.assertEqual(payload["models"], ["m1", "m2"])
        self.assertEqual(payload["reason"], bridge.REFUSAL_LISTING_UNRESOLVED)
        self.assertEqual(self.stored(), before)

    def test_an_answer_with_no_model_keeps_the_previous_catalogue(self):
        """`F14`: an empty answer is not a measurement of zero models."""

        before = self.measured()
        empty, _calls = self.spawn(b"", 0)
        payload = bridge.agent_catalogue(
            self.root, "opencode", refresh=True, spawn=empty, resolve=self.resolve,
            now="2026-12-09T11:00:00Z",
        )
        self.assertEqual(payload["models"], ["m1", "m2"])
        self.assertEqual(payload["reason"], bridge.REFUSAL_LISTING_EMPTY)
        self.assertEqual(self.stored(), before, "the measurement is not replaced")

    def test_a_kind_with_no_listing_command_does_not_erase_a_measurement(self):
        """`F14`: the three outcomes are told apart - this one is "no command"."""

        self.assertEqual(bridge.listing_reading("qwen")[2], bridge.LISTING_NO_COMMAND)
        self.assertEqual(
            bridge.listing_reading("opencode", spawn=lambda *a, **k: None,
                                   resolve=lambda name: "")[2],
            bridge.LISTING_UNRESOLVED,
        )
        self.assertEqual(
            bridge.listing_reading("opencode", spawn=lambda *a, **k: None,
                                   resolve=lambda name: "/nonexistent/x")[2],
            bridge.LISTING_UNRESOLVED,
        )
        empty, _calls = self.spawn(b"", 0)
        self.assertEqual(
            bridge.listing_reading("opencode", spawn=empty, resolve=self.resolve)[2],
            bridge.LISTING_EMPTY,
        )

    def test_every_listing_outcome_carries_its_own_sentence(self):
        """`F23`: five outcomes, five sentences, and no two of them the same.

        One sentence for two outcomes told the operator an agent had answered when
        it had not. The rows below are asserted one per sentence, against the
        constants themselves: a build that folds two outcomes back into one
        sentence reddens here without any fixture.
        """

        sentences = {
            bridge.LISTING_UNRESOLVED: bridge.REFUSAL_LISTING_UNRESOLVED,
            bridge.LISTING_FAILED: bridge.REFUSAL_LISTING_NOT_STARTED,
            bridge.LISTING_TIMEOUT: bridge.REFUSAL_LISTING_TIMEOUT,
            bridge.LISTING_EMPTY: bridge.REFUSAL_LISTING_EMPTY,
            bridge.LISTING_STATUS: bridge.REFUSAL_LISTING_FAILED.format(status=1),
        }
        self.assertEqual(len(set(sentences.values())), len(sentences),
                         "two outcomes share one sentence")
        self.assertEqual(len({bridge.LISTING_NO_COMMAND, bridge.LISTING_UNRESOLVED,
                              bridge.LISTING_FAILED, bridge.LISTING_TIMEOUT,
                              bridge.LISTING_EMPTY, bridge.LISTING_STATUS,
                              bridge.LISTING_ANSWERED}), 7,
                         "the outcomes are told apart by their own words")
        self.assertIn("did not answer", bridge.REFUSAL_LISTING_TIMEOUT)
        self.assertNotIn("answered no model", bridge.REFUSAL_LISTING_TIMEOUT)
        self.assertIn("answered no model", bridge.REFUSAL_LISTING_EMPTY)

    def test_a_child_that_cannot_be_started_is_not_an_empty_answer_either(self):
        """`F23`: the third list-less reading - a spawn that raised - says it did."""

        before = self.measured()

        def refuses(argv, **kwargs):
            raise OSError("no child")

        payload = bridge.agent_catalogue(
            self.root, "opencode", refresh=True, spawn=refuses, resolve=self.resolve,
            now="2026-12-09T11:00:00Z",
        )
        self.assertEqual(payload["reason"], bridge.REFUSAL_LISTING_NOT_STARTED)
        self.assertEqual(payload["models"], ["m1", "m2"])
        self.assertEqual(self.stored(), before)

    def test_the_kind_is_a_closed_set_on_the_read_and_the_write_path(self):
        """`F10`: a URL segment is not a file name, on either tier."""

        from orchestration import backends
        from orchestration.web import views_json

        for kind in ("..\\..\\x", "../../x", "vibe/../x", "oracle", ""):
            with self.subTest(kind=kind):
                with self.assertRaises(ValueError):
                    backends.catalogue_path(self.root, kind)
                with self.assertRaises(ValueError):
                    views_json.catalogue(self.root, kind)
                reply = bridge.catalogue_action(self.root, {"kind": kind})
                self.assertEqual(reply["code"], bridge.BAD_REQUEST)
                self.assertEqual(reply["reason"], "Unknown agent.")
        self.assertEqual(
            backends.catalogue_path(self.root, "vibe"), self.root / "catalogue" / "vibe.json"
        )


class RoleSectionTests(unittest.TestCase):
    """`R-OG-20.6`: "Models per role" is closed, reachable, counted and optional.

    A `<details>` with no `open` under the five steps, whose `<summary>` carries the
    count of roles already set; one row per `agents/*.md` profile; and no choice
    required, so a launch that never opens it records nothing.
    """

    PROFILES = tuple(sorted(path.stem for path in (REPO_ROOT / "agents").glob("*.md")))

    def body(self, roles=None):
        return server.render_launch_page(
            "127.0.0.1:1", "OK", roles=self.PROFILES if roles is None else roles
        )

    def test_the_section_is_one_closed_details_under_the_five_steps(self):
        body = self.body()
        # The "Advanced" card (v2.8.0, R-OG-38.1) is the other closed `<details>`.
        self.assertEqual(body.count('<details class="role-models"'), 1)
        self.assertEqual(body.count("<summary>"), 2)
        self.assertNotIn("<details open", body)
        self.assertIn("Models per role (optional, ", body)
        self.assertGreater(body.index('<details class="role-models"'), body.index("id=\"step-picker\""),
                           "the section sits under the five steps")

    def test_the_summary_carries_the_count_and_the_script_moves_it(self):
        from orchestration.web import document  # noqa: F401  (the page's own module)

        body = self.body()
        self.assertIn('<span data-role-count="0">0</span> set)', body)
        script = (ASSETS / "app.js").read_text(encoding="utf-8")
        self.assertIn("function updateRoleCount", script)
        self.assertIn("[data-role-count]", script)

    def test_one_row_per_role_of_the_worktree(self):
        body = self.body()
        # R-OG-33.1: twelve roles everywhere the eleven were counted.
        self.assertEqual(len(self.PROFILES), 12)
        for role in self.PROFILES:
            with self.subTest(role=role):
                self.assertIn(f'data-role="{role}" data-role-part="agent"', body)
                self.assertIn(f'data-role="{role}" data-role-part="model"', body)
                self.assertIn(f'<label for="role-agent-{role}">', body)

    def test_a_launch_that_names_no_role_sends_no_role_choice(self):
        """The section closed and untouched is a complete launch (the clause's own limb)."""

        body = self.body()
        self.assertEqual(body.count('data-catalogue-model="role-'), len(self.PROFILES))
        script = (ASSETS / "app.js").read_text(encoding="utf-8")
        self.assertIn("roles: roleChoices()", script)
        self.assertIn("if (!roles[role].model)", script)

    def test_no_roles_on_this_machine_renders_no_section(self):
        body = self.body(roles=())
        self.assertEqual(body.count('<details class="role-models"'), 0)

    def test_a_client_that_cannot_receive_a_pair_has_the_role_disabled(self):
        """`R-OG-20.7`'s disabled limb, asserted on the form alone (`F15`).

        A client marked incapable - one whose own command line selects no model -
        keeps its option, disabled, carrying the one reason sentence, and the role's
        model field renders disabled with that same sentence. The paired control is
        the shipped form: with both offered clients capable, no role field is
        disabled, so this row cannot pass on a renderer that disables nothing.
        """

        from orchestration import state

        shipped = self.body()
        self.assertNotIn('data-catalogue-model="role-analyst" disabled', shipped)
        self.assertNotIn("cannot run a role on a model", shipped)
        incapable = [("qwen", True, "")]
        with mock.patch.object(views_json, "launch_agents", return_value=incapable):
            body = server.render_launch_page(
                "127.0.0.1:1", "OK", roles=("analyst",)
            )
        self.assertIn('<option value="qwen" disabled>', body)
        self.assertIn(
            "cannot run a role on a model other than its session", body
        )
        self.assertIn(
            'data-catalogue-model="role-analyst" disabled', body
        )
        self.assertEqual(body.count("<span class=\"reason\">Disabled: The qwen client"),
                         1, "one sentence, on the role's own controls")
        self.assertTrue(state.role_pair_refusal("qwen"))
        self.assertEqual(state.role_pair_refusal("vibe"), "")

    def test_the_summary_is_keyboard_reachable_and_sized(self):
        css = (ASSETS / "app.css").read_text(encoding="utf-8")
        self.assertIn("summary:focus-visible", css)
        block = re.search(r"nav a,\s*summary,\s*button,\s*a\s*\{(.*?)\}", css, re.DOTALL)
        self.assertIsNotNone(block, "the 24 px target rule covers the summary")
        self.assertIn("min-height: 24px", block.group(1))
        planted = css.replace("summary,\nbutton,", "button,")
        self.assertIsNone(
            re.search(r"nav a,\s*summary,\s*button,\s*a\s*\{", planted),
            "removing the summary from the rule reddens the same scan",
        )


if __name__ == "__main__":
    unittest.main()
