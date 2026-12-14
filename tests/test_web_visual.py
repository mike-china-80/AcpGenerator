"""`R-OG-38.1`, `38.3`, `38.5`, `38.6`, `42.2`: the visual language, measured offline.

The tokens are defined once, every page of the refresh uses them, the derived colours keep
WCAG 2.2 AA in all ten themes (recomputed here from the seven declared tokens, the way
`color-mix` mixes in sRGB), and the page images a design owes are listed and checked. The
plants of `R-OG-38.6` (a removed page image) and `R-OG-42.2` (a dead control, an overflow)
each redden their check.
"""

import re
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

import importlib.util  # noqa: E402

import support  # noqa: E402,F401
import support.seed_orchestration as seeder  # noqa: E402
from orchestration import state  # noqa: E402
from orchestration.web import server  # noqa: E402

_SPEC = importlib.util.spec_from_file_location("shoot_tool", REPO_ROOT / "tools" / "shoot.py")
shoot = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(shoot)

_THEMES_SPEC = importlib.util.spec_from_file_location(
    "themes_tool", TESTS_DIR / "test_web_themes.py")
themes = importlib.util.module_from_spec(_THEMES_SPEC)
_THEMES_SPEC.loader.exec_module(themes)
CSS, block_tokens, contrast, theme_blocks = (
    themes.CSS, themes.block_tokens, themes.contrast, themes.theme_blocks)

NOTE = REPO_ROOT / "docs" / "design" / "visual-refresh.md"
APP_JS = (REPO_ROOT / "orchestration" / "web" / "assets" / "app.js").read_text(encoding="utf-8")
TOKENS = ("--sp-1", "--sp-2", "--sp-3", "--sp-4", "--sp-6", "--sp-8", "--radius-1",
          "--radius-2", "--radius-3", "--text-sm", "--text-md", "--text-lg", "--text-xl",
          "--elev-1", "--elev-2", "--elev-3")
# v2.9.0 (R-OG-47.2, D2 of run 9044db6c9e39): the three outcome hues carry a light and a dark
# value (`light-dark` in app.css) and each reaches 3:1 on its own paper, which the amber of
# v2.8.0 (#d98a1f) did not on a light theme. The literals are written here independently.
STATUS_HUES = {
    "light": {"ok": "#17794a", "err": "#c0352e", "warn": "#9a5b00"},
    "dark": {"ok": "#4cc38a", "err": "#ff6b63", "warn": "#e0a43a"},
}


def mix(first, share, second):
    """``color-mix(in srgb, first share%, second)`` as a hex colour."""

    one = [int(first[i:i + 2], 16) for i in (1, 3, 5)]
    two = [int(second[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(share * a + (1 - share) * b):02x}" for a, b in zip(one, two))


def derived_failures(tokens, scheme="dark"):
    """The derived pairs of one theme that miss their floor, by name.

    ``scheme`` is the block's own `color-scheme`: it picks the light or the dark outcome hues.
    """

    ink, paper, accent = tokens["ink"], tokens["paper"], tokens["accent"]
    surface = mix(ink, 0.05, paper)
    pairs = {
        "ink on surface": (ink, surface),
        "muted on surface": (mix(ink, 0.75, paper), surface),
        "muted on paper": (mix(ink, 0.75, paper), paper),
        "accent on surface": (accent, surface),
    }
    hues = STATUS_HUES["light" if scheme == "light" else "dark"]
    for name, hue in hues.items():
        pairs[f"ink on tint-{name}"] = (ink, mix(hue, 0.16, paper))
    pairs["ink on tint-info"] = (ink, mix(accent, 0.14, paper))
    failed = [name for name, (one, two) in pairs.items() if contrast(one, two) < 4.5]
    # The shape that carries a state is a graphic: 3:1 on the paper (WCAG 2.2 AA 1.4.11).
    failed += [f"{name} on paper" for name, hue in hues.items() if contrast(hue, paper) < 3.0]
    return failed


def dead_controls(markup, script=APP_JS):
    """Buttons that neither carry a `data-action` nor an `id` the script handles."""

    dead = []
    for tag in re.findall(r"<button\b[^>]*>", markup):
        if "data-action=" in tag:
            continue
        found = re.search(r'id="([^"]+)"', tag)
        if not found or found.group(1) not in script:
            dead.append(tag)
    return dead


def overflowing_rules(css):
    """Fixed widths above the narrowest reference width (320 px)."""

    return [m for m in re.findall(r"(?<!max-)(?<!min-)width:\s*(\d+)px", css) if int(m) > 320]


class VisualLanguageTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name) / "state"
        self.root.mkdir()
        seeder.seed(self.root, runs=1, running=True, questions=True)

    def pages(self):
        store = state.Store(self.root)
        try:
            run_id = store.list_runs()[0]["id"]
            return {
                "/": server.render_page(store, "127.0.0.1:1", "OK"),
                "/launch": server.render_launch_page("127.0.0.1:1", "OK", root=self.root),
                "/providers": server.render_providers_page({}, {}, "127.0.0.1:1", "OK"),
                "/runs/{id}": server.render_run_page(store, run_id, "127.0.0.1:1", "OK"),
            }
        finally:
            store.close()

    def test_each_token_is_defined_once(self):
        for token in TOKENS:
            with self.subTest(token=token):
                self.assertEqual(len(re.findall(rf"^\s*{re.escape(token)}:", CSS, re.M)), 1)

    def test_the_scales_are_the_briefs(self):
        for token, value in (("--sp-1", "0.25rem"), ("--sp-2", "0.5rem"), ("--radius-1", "4px"),
                             ("--radius-2", "8px"), ("--radius-3", "12px"), ("--text-lg", "1.25rem")):
            self.assertRegex(CSS, rf"{re.escape(token)}:\s*{re.escape(value)}")
        self.assertEqual(len(re.findall(r"--elev-\d:", CSS)), 3, "at most three elevations")

    def test_every_page_is_cards_under_the_one_top_bar(self):
        for page, body in self.pages().items():
            with self.subTest(page=page):
                self.assertIn('class="topbar"', body)
                self.assertIn('class="card', body)
                self.assertNotIn("style=", body)

    def test_a_state_is_a_word_in_a_chip(self):
        pages = self.pages()
        self.assertIn('data-status="running"', pages["/"])
        self.assertIn('class="chip"', pages["/runs/{id}"])
        self.assertIn(".chip::before", CSS)

    def test_derived_colours_keep_aa_in_all_ten_themes(self):
        blocks = theme_blocks()
        self.assertEqual(len(blocks), 10)
        for name, body in blocks.items():
            with self.subTest(theme=name):
                scheme = themes.SCHEME.search(body).group(1).strip()
                self.assertEqual(derived_failures(block_tokens(body), scheme), [])

    def test_the_outcome_hues_of_the_stylesheet_are_the_measured_ones(self):
        """The literals above are the stylesheet's: a hue edited in one place reddens this row."""

        for name in ("ok", "err", "warn"):
            found = re.search(rf"--{name}:\s*light-dark\((#[0-9a-f]{{6}}),\s*(#[0-9a-f]{{6}})\)", CSS)
            self.assertIsNotNone(found, name)
            self.assertEqual(found.groups(), (STATUS_HUES["light"][name], STATUS_HUES["dark"][name]))

    def test_a_low_contrast_theme_reddens_the_derived_check(self):
        tokens = {"ink": "#777777", "paper": "#808080", "accent": "#7a7a7a"}
        self.assertTrue(derived_failures(tokens))

    def test_the_offered_theme_is_not_adopted(self):
        self.assertNotIn("agentos", CSS)
        self.assertNotIn("agentos", " ".join(label for _v, label in server.THEME_OPTIONS).lower())

    def test_no_control_is_dead_and_no_width_overflows(self):
        for page, body in self.pages().items():
            with self.subTest(page=page):
                self.assertEqual(dead_controls(body), [])
        self.assertEqual(overflowing_rules(CSS), [])

    def test_a_planted_dead_control_and_a_planted_overflow_are_rejected(self):
        self.assertTrue(dead_controls("<main><button type='button'>Nothing</button></main>"))
        self.assertTrue(overflowing_rules(CSS + ".x { width: 900px; }"))

    def test_a_removed_page_image_is_named(self):
        """`R-OG-38.6` plant: one image of the set is removed and the check names it."""

        pages = ("/", "/launch")
        with tempfile.TemporaryDirectory() as out:
            for page in pages:
                for width in shoot.WIDTHS:
                    (Path(out) / shoot.file_name(page, "light", width)).write_bytes(b"png")
            self.assertEqual(shoot.missing_images(out, pages, ("light",)), [])
            victim = Path(out) / shoot.file_name("/launch", "light", 768)
            victim.unlink()
            self.assertEqual(shoot.missing_images(out, pages, ("light",)), [str(victim)])

    def test_the_note_lists_three_rounds_and_every_image_exists_where_they_are_kept(self):
        text = NOTE.read_text(encoding="utf-8")
        for round_ in ("Round 1", "Round 2", "Round 3"):
            self.assertIn(round_, text)
        folder = REPO_ROOT / "build" / "previews" / "design"
        if not (folder / "round3").is_dir():
            self.skipTest("the PNG folder is local (build/ is not versioned) and absent here")
        for round_ in ("round1", "round2", "round3"):
            owed = shoot.missing_images(
                folder / round_, ("/", "/launch", "/providers", "/runs/run"),
                ("light", "dark-high-contrast"))
            self.assertEqual(owed, [], round_)


if __name__ == "__main__":
    unittest.main()
