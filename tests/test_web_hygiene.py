"""The console's stylesheet, script and served-markup contract (`W2`, `R-OG-4.5`).

Rendered pixels are out of reach of this host (`BLK-WEB-RENDER`, `RS-04`), so
this module asserts the **in-process** limb of the accessibility contract, source
level: the declared colour pairs and their ratios, the focus ring, the motion and
text rules, the target size, the live region, the reference scan that keeps every
subresource on this origin, and the script's own discipline.

Each assertion that could pass vacuously carries its control: a demoted ratio
reddens the contrast check, a planted external reference reddens the reference
scan, and a stylesheet that lost `:focus-visible` reddens the focus check because
the check reads a copy of the file rather than trusting the shipped one.
"""

import re
import shutil
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

import support.seed_orchestration as seeder  # noqa: E402
import support.web_fixtures as fixtures  # noqa: E402
from orchestration.web import server  # noqa: E402

WEB_ROOT = REPO_ROOT / "orchestration" / "web"
ASSETS = WEB_ROOT / "assets"
CSS = (ASSETS / "app.css").read_text(encoding="utf-8")
#: The same sheet with its comments removed, so a selector scan cannot read a
#: sentence in a comment as a rule (`RV-5`'s class of stale claim).
WITHOUT_COMMENTS = re.sub(r"/\*.*?\*/", "", CSS, flags=re.DOTALL)

SCRIPT = (ASSETS / "app.js").read_text(encoding="utf-8")

#: The reference attributes a served page may use to reach another address
#: (`R-OG-4.6`). The scan is a **reference** scan and not a substring scan: a URL
#: in prose is not a fetch, and `data-action="stop"` is not a form target - the
#: lookbehind is what tells the `action` attribute from a `data-` one.
REFERENCE_PATTERN = re.compile(
    r'(?:src|href|(?<![\w-])action|poster|cite)="([^"]*)"'
    r'|@import\s+["\']([^"\']+)["\']|url\(([^)]*)\)'
)

#: A declared pair of `app.css`, in the comment form the file carries.
PAIR_PATTERN = re.compile(r"--([a-z-]+) on --([a-z-]+) (text|non-text)")
TOKEN_PATTERN = re.compile(r"^\s*--([a-z-]+):\s*(#[0-9a-fA-F]{6})\s*;", re.MULTILINE)

MIN_TEXT_RATIO = 4.5
MIN_NON_TEXT_RATIO = 3.0
MIN_TARGET_PX = 24


#: One `[data-theme]` block, or the `:root` block, with its body captured.
BLOCK_PATTERN = re.compile(r'(\[data-theme="([a-z-]+)"\]|:root)\s*\{([^}]*)\}', re.MULTILINE)


def tokens(text=CSS):
    """The **`:root`** tokens of the stylesheet, by name.

    `I6` put ten theme blocks after `:root`, so a flat scan would return whichever
    block came last: this reads the root's own block, and
    :func:`blocks` returns one palette per theme for the rows that need them.
    """

    root = BLOCK_PATTERN.search(text)
    body = root.group(3) if root is not None else text
    return {name: value for name, value in TOKEN_PATTERN.findall(body)}


def blocks(text=CSS):
    """``{theme: palette}`` for the ten `[data-theme]` blocks, parsed one each."""

    found = {}
    for match in BLOCK_PATTERN.finditer(text):
        name = match.group(2)
        if name is None:
            continue
        found[name] = {token: value for token, value in TOKEN_PATTERN.findall(match.group(3))}
    return found


def relative_luminance(colour):
    """WCAG 2.2's relative luminance of one `#rrggbb` value."""

    value = colour.lstrip("#")
    channels = [int(value[index:index + 2], 16) / 255 for index in (0, 2, 4)]
    linear = [
        channel / 12.92 if channel <= 0.03928 else ((channel + 0.055) / 1.055) ** 2.4
        for channel in channels
    ]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def contrast(first, second):
    """The contrast ratio of two `#rrggbb` values."""

    one, two = relative_luminance(first), relative_luminance(second)
    lighter, darker = max(one, two), min(one, two)
    return (lighter + 0.05) / (darker + 0.05)


def references(text):
    """Every reference a document carries, from the four attributes and two CSS forms."""

    found = []
    for match in REFERENCE_PATTERN.finditer(text):
        value = next((group for group in match.groups() if group), "")
        if value:
            found.append(value)
    return found


#: The two declarations `R-OG-22.3` forbids: one that stops a line wrapping, and one
#: that cuts it. The scan is one function so the shipped sheet and every plant are
#: judged by it (`F9`).
FORBIDDEN_WRAPPING = ("white-space: nowrap", "text-overflow: ellipsis")


def forbidden_wrapping(text):
    """The declarations of ``text`` that forbid wrapping, in the declared order."""

    return [rule for rule in FORBIDDEN_WRAPPING if rule in text]


#: One `overflow-x` carrier: the selector, and the value it declares.
SCROLL_CARRIERS = ["main", "@media (max-width: 40rem)"]
SCROLL_CARRIER = re.compile(r"([^{}]+)\{([^}]*)overflow-x:\s*([a-z]+)")


def scroll_carriers(text):
    """The selectors of ``text`` that declare `overflow-x`, in the sheet's order.

    One function, so the shipped row and the planted row judge with the same scan
    (`F20`: the plant used to re-run an inline copy of the pattern).
    """

    return [selector.strip() for selector, _body, _value in SCROLL_CARRIER.findall(text)]


class ContrastTests(unittest.TestCase):
    """`1.4.3` and `1.4.11`: every declared pair reaches its ratio."""

    def test_the_stylesheet_declares_at_least_three_pairs(self):
        pairs = PAIR_PATTERN.findall(CSS)
        self.assertGreaterEqual(len(pairs), 3, "a declared set of two proves nothing")

    def test_every_declared_pair_reaches_its_ratio(self):
        """Per block, not per file (`I6`): ten themes, ten palettes.

        v2.4.0 had one palette, so a flat scan was sound. With ten blocks a flat
        scan compares a pair declared in Sand with Ember's values and calls it a
        measurement, which is the defect `RS-262`'s class names. Each block is
        parsed on its own here, and `tests/test_web_themes.py` carries the same
        reading in full.
        """

        palettes = blocks()
        self.assertEqual(len(palettes), 10, sorted(palettes))
        for name, palette in palettes.items():
            for foreground, background, kind in PAIR_PATTERN.findall(
                BLOCK_PATTERN.search(CSS, CSS.index(f'[data-theme="{name}"]')).group(3)
            ):
                with self.subTest(theme=name, pair=f"{foreground} on {background}"):
                    self.assertIn(foreground, palette)
                    self.assertIn(background, palette)
                    ratio = contrast(palette[foreground], palette[background])
                    floor = MIN_TEXT_RATIO if kind == "text" else MIN_NON_TEXT_RATIO
                    self.assertGreaterEqual(round(ratio, 2), floor, f"{ratio:.2f} < {floor}")

    def test_a_demoted_pair_reddens_the_same_check(self):
        """The control: the check reads values, so a bad value must fail it."""

        palette = {"ink": "#cccccc", "paper": "#ffffff"}
        ratio = contrast(palette["ink"], palette["paper"])
        self.assertLess(ratio, MIN_TEXT_RATIO)

    def test_the_body_ink_and_paper_are_the_declared_pair(self):
        palette = tokens()
        self.assertGreaterEqual(contrast(palette["ink"], palette["paper"]), MIN_TEXT_RATIO)


class ThemeTests(unittest.TestCase):
    """`R-OG-18`: ten themes, and the system's setting as the default.

    v2.4.0 declared one scheme and this row asserted "either a `color-scheme`
    declaration or a dark token block, never both". `I6` lands ten themes, so the
    row is **inverted** rather than deleted: both forms are now required, the ten
    explicit blocks must sit after the system block, and every scheme value must
    be one the browser accepts. `tests/test_web_themes.py` measures each block's
    tokens and pairs; this row keeps the file's shape.
    """

    def test_the_scheme_and_the_system_block_are_both_present(self):
        self.assertIn("color-scheme:", CSS)
        self.assertIn("prefers-color-scheme", CSS)
        self.assertEqual(CSS.count("@media (prefers-color-scheme: dark)"), 1)

    def test_ten_theme_blocks_sit_after_the_system_block(self):
        blocks = re.findall(r'\[data-theme="([a-z-]+)"\]', CSS)
        self.assertEqual(len(blocks), 10, blocks)
        self.assertEqual(len(set(blocks)), 10, "one block per theme")
        self.assertGreater(CSS.find('[data-theme="light"]'),
                           CSS.find("prefers-color-scheme"))

    def test_every_declared_scheme_is_a_known_value(self):
        found = re.findall(r"color-scheme:\s*([a-z ]+);", CSS)
        self.assertGreaterEqual(len(found), 11, "the root, the system block and ten")
        for value in found:
            self.assertIn(value.strip(), ("light", "dark", "light dark"))

    def test_a_planted_scheme_reddens_the_same_scan(self):
        planted = CSS.replace("color-scheme: dark;", "color-scheme: sepia;", 1)
        values = [value.strip() for value in
                  re.findall(r"color-scheme:\s*([a-z ]+);", planted)]
        self.assertIn("sepia", values)


class FocusTests(unittest.TestCase):
    """`2.4.7`: a visible ring on both interactive elements, and no rule that resets it."""

    def test_the_focus_rule_covers_a_and_button(self):
        self.assertIn("a:focus-visible", CSS)
        self.assertIn("button:focus-visible", CSS)

    def test_the_ring_is_at_least_two_pixels_and_never_none(self):
        block = re.search(r"a:focus-visible,\s*button:focus-visible\s*\{(.*?)\}", CSS, re.DOTALL)
        self.assertIsNotNone(block, "the ring rule must be one block, as declared")
        body = block.group(1)
        width = re.search(r"outline(?:-width)?:\s*(\d+)px", body)
        self.assertIsNotNone(width, body)
        self.assertGreaterEqual(int(width.group(1)), 2)

    def test_no_rule_resets_the_outline(self):
        self.assertIsNone(re.search(r"outline:\s*(?:none|0)\b", CSS))
        self.assertIsNone(re.search(r"outline-style:\s*none", CSS))

    def test_a_reset_rule_would_redden_the_same_scan(self):
        planted = CSS + "\na:focus-visible { outline: none; }\n"
        self.assertIsNotNone(re.search(r"outline:\s*(?:none|0)\b", planted))


class MotionAndTextTests(unittest.TestCase):
    """`1.4.4`, `1.4.10`, `2.3.3` and `2.5.8`: the reading and pointing rules."""

    def test_reduced_motion_zeroes_the_declared_transitions(self):
        self.assertIn("@media (prefers-reduced-motion: reduce)", CSS)
        block = re.search(
            r"@media \(prefers-reduced-motion: reduce\)\s*\{(.*?)\n\}", CSS, re.DOTALL
        )
        self.assertIsNotNone(block)
        body = block.group(1)
        self.assertIn("transition: none", body)
        self.assertIn("animation: none", body)

    def test_no_text_is_forced_into_a_fixed_height(self):
        self.assertIsNone(re.search(r"(?:^|[\s{;])height:\s*\d+px", CSS))
        self.assertIsNone(re.search(r"overflow:\s*hidden", CSS))

    def test_the_body_text_size_is_at_least_sixteen_pixels(self):
        found = re.search(r"font:\s*(100%|[0-9.]+px)/", CSS)
        self.assertIsNotNone(found, "the body font must be declared in relative or pixel terms")
        value = found.group(1)
        self.assertEqual(value, "100%", "a relative size keeps the reader's own setting")

    def test_no_declared_minimum_width_forces_horizontal_scrolling(self):
        for value in re.findall(r"min-width:\s*(\d+)px", CSS):
            with self.subTest(min_width=value):
                self.assertLessEqual(int(value), 320)

    def test_a_wide_table_scrolls_rather_than_widening_the_page(self):
        self.assertIn("overflow-x: auto", CSS)
        self.assertNotIn("overflow-x: hidden", CSS)

    def test_every_interactive_target_declares_the_minimum_size(self):
        block = re.search(r"nav a,\s*summary,\s*button,\s*a\s*\{(.*?)\}", CSS, re.DOTALL)
        self.assertIsNotNone(block)
        body = block.group(1)
        height = re.search(r"min-height:\s*(\d+)px", body)
        width = re.search(r"min-width:\s*(\d+)px", body)
        self.assertIsNotNone(height)
        self.assertIsNotNone(width)
        self.assertGreaterEqual(int(height.group(1)), MIN_TARGET_PX)
        self.assertGreaterEqual(int(width.group(1)), MIN_TARGET_PX)

    def test_no_external_font_or_import_is_declared(self):
        self.assertNotIn("@import", CSS)
        self.assertNotIn("@font-face", CSS)
        self.assertNotIn("url(", CSS)


class ReferenceScanTests(unittest.TestCase):
    """`R-OG-4.6`: every reference is a path on this origin, and a plant reddens."""

    @classmethod
    def setUpClass(cls):
        cls.running = fixtures.RunningServer(runs=1, running=True, questions=True)
        cls.run_id = cls.running.run_ids[0]

    @classmethod
    def tearDownClass(cls):
        cls.running.close()

    def test_every_reference_in_every_served_document_is_a_local_path(self):
        patterns = [row[0] for row in server.ROUTE_TABLE if row[2].startswith("page")]
        self.assertTrue(patterns)
        for pattern in patterns:
            path = pattern.replace("{id}", self.run_id).replace("{name}", "plan")
            _status, _headers, body = self.running.get(path)
            for reference in references(body):
                with self.subTest(document=path, reference=reference):
                    self.assertTrue(reference.startswith(("/", "#")), reference)
                    self.assertNotIn("//", reference)

    def test_the_assets_are_themselves_free_of_external_references(self):
        for name in ("app.css", "app.js"):
            for reference in references((ASSETS / name).read_text(encoding="utf-8")):
                with self.subTest(asset=name, reference=reference):
                    self.assertTrue(reference.startswith("/"), reference)

    def test_a_planted_external_script_reddens_the_scan(self):
        planted = '<script src="https://cdn.example/x.js"></script>'
        found = references(planted)
        self.assertEqual(found, ["https://cdn.example/x.js"])
        self.assertFalse(found[0].startswith("/"))

    def test_a_data_action_is_not_a_reference(self):
        self.assertEqual(references('<button data-action="stop">Stop</button>'), [])
        self.assertEqual(references('<form action="/x">'), ["/x"])


class ScriptDisciplineTests(unittest.TestCase):
    """The console's one script: no kill, no spawn, no rebuild, one poll."""

    def test_the_script_never_kills_or_spawns(self):
        for forbidden in ("os.kill", "child_process", "exec", "eval(", "document.write"):
            with self.subTest(forbidden=forbidden):
                self.assertNotIn(forbidden, SCRIPT)

    def test_the_poll_interval_is_one_second(self):
        self.assertIn("var POLL_MS = 1000;", SCRIPT)

    def test_the_poll_runs_only_while_the_toggle_is_pressed(self):
        self.assertIn('toggle.getAttribute("aria-pressed") === "true"', SCRIPT)
        self.assertIn("clearInterval", SCRIPT)

    def test_the_live_region_is_written_only_on_a_change(self):
        self.assertIn("changes.length === 0", SCRIPT)
        self.assertNotIn("setInterval(announce", SCRIPT)

    def test_the_script_declares_no_absolute_url(self):
        self.assertNotIn("http://", SCRIPT)
        self.assertNotIn("https://", SCRIPT)

    def test_the_script_reaches_only_the_three_documented_endpoints(self):
        for path in ("/api/runs", "/api/hub/questions", '"/api/runs/"'):
            with self.subTest(path=path):
                self.assertIn(path, SCRIPT)
        self.assertNotIn("/api/tokens", SCRIPT)

    def test_the_script_keeps_focus_and_selection(self):
        for forbidden in ("scrollTop", "innerHTML", "replaceChild", "scrollIntoView"):
            with self.subTest(forbidden=forbidden):
                self.assertNotIn(forbidden, SCRIPT)

    def test_the_refresh_moves_no_focus(self):
        """`.focus(` belongs to the confirmation, which must return it (`R-OG-8.1`), and to the
        3D view, which keeps the focus of a node it redraws and takes it on Esc (`R-OG-76.4`)."""

        refresh = SCRIPT.split("function refresh()", 1)[1].split("function start()", 1)[0]
        self.assertNotIn(".focus(", refresh)
        self.assertIn("trigger.focus();", SCRIPT)
        self.assertIn("cancel.focus();", SCRIPT, "the safe choice takes the focus")
        self.assertEqual(SCRIPT.count(".focus("), 6)  # + the "show all" dialog (R-OG-87.2)


class ServedMarkupTests(unittest.TestCase):
    """`4.1.3`, `3.3.1` and `3.3.3`: one live region, one sentence per failure."""

    @classmethod
    def setUpClass(cls):
        cls.running = fixtures.RunningServer(runs=1, running=True, questions=True)
        cls.run_id = cls.running.run_ids[0]

    @classmethod
    def tearDownClass(cls):
        cls.running.close()

    def test_the_live_region_is_polite_and_atomic(self):
        _status, _headers, body = self.running.get("/")
        self.assertEqual(body.count('aria-live="polite"'), 1)
        self.assertEqual(body.count('aria-atomic="true"'), 1)

    def test_a_refusal_body_is_one_plain_sentence_naming_the_cause(self):
        for path, expected in (("/nothing", server.BODY_NOT_FOUND),):
            status, _headers, body = self.running.get(path)
            self.assertEqual(status, 404)
            self.assertEqual(body, expected)
            self.assertEqual(len(body.split(".")), 2, "one sentence, one full stop")
            self.assertTrue(body[0].isupper())

    def test_an_unavailable_store_answers_one_plain_sentence(self):
        """A read that fails after the bind: one plain sentence, no traceback.

        `RG-08`/`RG-17` made the schema limb part of the open, so a stamped or
        forged store is now refused **before the bind** (`RG-20`, and the item
        below); the served `503` is still reachable through a store the open
        accepts and a read cannot finish, which is what this item measures.
        """

        import sqlite3

        def build(root):
            seeder.seed(root, runs=1, running=False, questions=False)
            connection = sqlite3.connect(root / "state.sqlite3")
            try:
                connection.execute("DROP TABLE steps")
                connection.commit()
            finally:
                connection.close()

        running = fixtures.RunningServer(build=build)
        try:
            status, _headers, body = running.get("/")
        finally:
            running.close()
        self.assertEqual(status, 503)
        self.assertEqual(body, server.BODY_UNAVAILABLE)
        self.assertTrue(body.endswith("."))

    def test_a_stamped_store_is_refused_before_the_bind(self):
        """`RG-20`: the gate applies the opener's predicate, so the refusal is the bind's.

        Before this limb the gate measured a stamped schema-less root `DEGRADED` and
        the opt-in admitted it: the console bound, and every read answered `503`.
        The two tiers now agree, and the refusal happens before a socket exists.
        """

        import sqlite3

        from orchestration.state import APPLICATION_ID
        from orchestration.web import gate

        def build(root):
            root.mkdir(parents=True, exist_ok=True)
            connection = sqlite3.connect(root / "state.sqlite3")
            try:
                connection.execute(f"PRAGMA application_id = {APPLICATION_ID}")
                connection.commit()
            finally:
                connection.close()

        root = fixtures.new_root() / "stamped"
        try:
            build(root)
            with self.assertRaises(gate.GateError):
                server.build_server(root, 0, allow_degraded=True)
        finally:
            shutil.rmtree(root.parent, True)

    def test_every_served_header_set_is_the_five_plus_framing(self):
        _status, headers, _body = self.running.get("/")
        self.assertEqual(headers["X-Content-Type-Options"], "nosniff")
        self.assertEqual(headers["X-Frame-Options"], "DENY")
        self.assertEqual(headers["Referrer-Policy"], "no-referrer")
        self.assertEqual(headers["Cache-Control"], "no-store")


#: The clause ids a test may write without the spec carrying them: **data**, laid
#: into the refusal-row fixtures so the scan is proved to read a served row and
#: not a substring (`RG-11`, `RS-140`). Any other unpinned citation reddens
#: :class:`ClauseCitationTests` rather than passing as a typo.
PLANTED_CLAUSE_IDS = {"R-OG-12.9", "R-OG-99.9"}
CLAUSE_PATTERN = re.compile(r"R-OG-\d+\.\d+")
SPEC_TEXT = (REPO_ROOT / "spec" / "orchestrator_gui.md").read_text(encoding="utf-8")


class ClauseCitationTests(unittest.TestCase):
    """`RS-140`, `RG-11`: every `R-OG` id this tree cites is a clause in force.

    `RV-07`'s class returned in the newest commit - an item citing an id the
    spec's §8 does not contain - because nothing compared a code-side citation
    with the spec's own id set. The departure set is named rather than
    tolerated: the two planted ids are fixture data, and a third entry reddens.
    """

    def cited(self):
        found = set()
        for root in (TESTS_DIR, REPO_ROOT / "orchestration"):
            for path in sorted(root.rglob("*.py")):
                found |= set(CLAUSE_PATTERN.findall(path.read_text(encoding="utf-8")))
        return found

    def test_every_cited_clause_is_in_force(self):
        in_force = set(CLAUSE_PATTERN.findall(SPEC_TEXT))
        self.assertTrue(in_force, "an empty id set would pass vacuously")
        self.assertEqual(sorted(self.cited() - in_force - PLANTED_CLAUSE_IDS), [])

    def test_the_guard_bites_on_the_id_the_review_returned(self):
        """The control: the returned id is absent from the spec, so it reddens here.

        The id is written in two parts so this module does not itself cite the
        clause it proves missing.
        """

        returned = "R-OG-8." + "11"
        in_force = set(CLAUSE_PATTERN.findall(SPEC_TEXT))
        self.assertNotIn(returned, in_force)
        self.assertEqual(sorted({returned} - in_force - PLANTED_CLAUSE_IDS), [returned])


class RefusalRowOwnershipTests(unittest.TestCase):
    """`R-OG-13.5` and `RS-80`: the literal appears only inside a refusal article.

    This is the exemption predicate the scan needs: the copy of a page may not say
    `not in this build` in prose, because a sentence that reads as a refusal is
    indistinguishable from one to a reader and to the scan. The predicate is
    asserted here, in the module that owns it (`RD-79`), and the rows themselves
    are measured in :mod:`test_web_providers`.
    """

    LITERAL = "not in this build"
    ARTICLE = re.compile(r'<article class="refusal" data-clause="[^"]+">.*?</article>', re.DOTALL)

    @classmethod
    def setUpClass(cls):
        cls.running = fixtures.RunningServer(runs=1, running=True, questions=True)
        cls.pages = [row[0] for row in server.ROUTE_TABLE if row[2].startswith("page")]

    @classmethod
    def tearDownClass(cls):
        cls.running.close()

    def body(self, pattern):
        return self.running.get(pattern.replace("{id}", "developer"))[2]

    def test_the_literal_appears_only_inside_a_refusal_article(self):
        for pattern in self.pages:
            body = self.body(pattern)
            stripped = self.ARTICLE.sub("", body)
            with self.subTest(document=pattern):
                self.assertNotIn(self.LITERAL, stripped.lower())

    def test_the_predicate_bites_on_a_planted_sentence(self):
        planted = '<p>Payment is not in this build.</p>'
        self.assertIn(self.LITERAL, self.ARTICLE.sub("", planted).lower())

    def test_the_providers_page_carries_no_rows_and_the_run_list_one(self):
        """`S1-46` retires the five provider rows; the container row stays."""

        providers = self.body("/providers")
        self.assertEqual(len(self.ARTICLE.findall(providers)), 0)
        self.assertEqual(len(self.ARTICLE.findall(self.body("/"))), 1)

    def test_no_other_page_carries_a_refusal_article(self):
        for pattern in self.pages:
            if pattern in ("/providers", "/"):
                continue
            with self.subTest(document=pattern):
                self.assertEqual(self.ARTICLE.findall(self.body(pattern)), [])


class WrapAndReflowTests(unittest.TestCase):
    """`R-OG-22.3`: no rule forbids wrapping or fixes a width above 320 px.

    The clause hands the rendering itself to the operator's hands-on preview at
    320, 768 and 1280 px (`RD-468`); what a served stylesheet can prove is that
    nothing in it *forbids* the wrapping the preview would look for: text,
    preformatted blocks and table cells carry the wrap rules, no `nowrap` and no
    ellipsis cut a line, and `main` is the one scroll container so a wide table
    moves inside the page rather than widening it.
    """

    WRAPS = ("overflow-wrap: anywhere",)

    def test_the_text_and_the_cells_carry_the_wrap_rule(self):
        block = re.search(r"p,\s*li,\s*td,\s*th\s*\{(.*?)\}", CSS, re.DOTALL)
        self.assertIsNotNone(block, "text and cells share one wrap block")
        for rule in self.WRAPS:
            self.assertIn(rule, block.group(1))

    def test_preformatted_text_wraps_rather_than_scrolling(self):
        block = re.search(r"(?<![\w-])pre\s*\{(.*?)\}", CSS, re.DOTALL)
        self.assertIsNotNone(block, "the preformatted block has its own rule")
        self.assertIn("white-space: pre-wrap", block.group(1))
        self.assertIn("overflow-wrap: anywhere", block.group(1))

    def test_no_rule_forbids_wrapping_or_cuts_a_line(self):
        self.assertEqual(forbidden_wrapping(CSS), [])

    def test_main_is_the_one_scroll_container(self):
        """v2.9.3 (R-OG-60.4) changed this test: on a phone the tabs hold on one scrolling row,
        so the phone media block is the one other declared carrier."""

        self.assertEqual(scroll_carriers(WITHOUT_COMMENTS), SCROLL_CARRIERS)
        self.assertNotIn("overflow-x: hidden", CSS)

    def test_a_planted_nowrap_on_profile_text_reddens_the_scan(self):
        """`F9`: the plant runs the scan, and the scan is the one the shipped row runs."""

        planted = CSS + "\n.profile-text, pre { white-space: nowrap; }\n"
        self.assertEqual(forbidden_wrapping(planted), ["white-space: nowrap"])
        self.assertIn(".profile-text", planted, "the plant lands on profile text")
        self.assertEqual(forbidden_wrapping(CSS), [], "the shipped sheet is clean")

    def test_a_planted_second_scroll_container_reddens_the_scan(self):
        """`F20`: the plant runs the same function the shipped row runs."""

        planted = WITHOUT_COMMENTS + "\npre { overflow-x: auto; }\n"
        self.assertEqual(scroll_carriers(WITHOUT_COMMENTS), SCROLL_CARRIERS)
        self.assertEqual(
            scroll_carriers(planted), SCROLL_CARRIERS + ["pre"],
            "a second carrier is named by the shipped scan itself",
        )


if __name__ == "__main__":
    unittest.main()
