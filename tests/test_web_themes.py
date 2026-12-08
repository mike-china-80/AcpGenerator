"""Ten themes, each holding its contrast (`R-OG-18.1`..`18.3`, `I6`).

The v2.4.0 stylesheet declared one token set and one `prefers-color-scheme` block,
so a single `tokens()` parse was enough and nine themes would have been
unmeasured. This module parses **per block**: every `[data-theme]` rule is read on
its own, its four tokens are compared with the independent literals in
`tests/support/contracts.py`, and every declared pair is computed inside the block
that declares it.

Subjects, each with its control:

* **eleven options, ten themes** (`R-OG-18.1`, `R-OG-18.2`): the picker's values
  equal the contract's, and each named theme has its own block;
* **every block redefines every token** (`RD-290`): a block that inherited a
  token would paint a colour from another theme;
* **every pair reaches its ratio in its own block** (`R-OG-18.3`): a planted
  `#cccccc` in Sand reddens Sand alone, and one planted low-contrast pair per
  theme reddens that theme;
* **the scheme is declared in every block**: the browser paints its own widgets
  from it;
* **no inline style, no inline script, `dataset` only** (`R-OG-18.3`);
* **the system setting is the default and a cleared storage returns to it**
  (`R-OG-18.2`), read from the script's own shape (`RS-264` keeps the painted
  result out of reach).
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

import support.contracts as contracts  # noqa: E402
from orchestration.web import server  # noqa: E402

ASSETS = REPO_ROOT / "orchestration" / "web" / "assets"
CSS = (ASSETS / "app.css").read_text(encoding="utf-8")
SCRIPT = (ASSETS / "app.js").read_text(encoding="utf-8")

MIN_TEXT_RATIO = 4.5
MIN_NON_TEXT_RATIO = 3.0

#: One `[data-theme="…"] { … }` rule, body captured.
THEME_BLOCK = re.compile(r'\[data-theme="([a-z-]+)"\]\s*\{([^}]*)\}', re.MULTILINE)
TOKEN = re.compile(r"--([a-z-]+):\s*(#[0-9a-fA-F]{6})\s*;")
PAIR = re.compile(r"--([a-z-]+) on --([a-z-]+) (text|non-text)")
SCHEME = re.compile(r"color-scheme:\s*([a-z ]+);")


def relative_luminance(colour):
    value = colour.lstrip("#")
    channels = [int(value[index:index + 2], 16) / 255 for index in (0, 2, 4)]
    linear = [
        channel / 12.92 if channel <= 0.03928 else ((channel + 0.055) / 1.055) ** 2.4
        for channel in channels
    ]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def contrast(first, second):
    one, two = relative_luminance(first), relative_luminance(second)
    lighter, darker = max(one, two), min(one, two)
    return (lighter + 0.05) / (darker + 0.05)


def theme_blocks(text=CSS):
    """``{theme: body}`` - one body per `[data-theme]` rule, parsed separately."""

    return {name: body for name, body in THEME_BLOCK.findall(text)}


def block_tokens(body):
    return {name: value for name, value in TOKEN.findall(body)}


def block_pairs(body):
    return PAIR.findall(body)


def failing_pairs(body, floor_text=MIN_TEXT_RATIO, floor_non_text=MIN_NON_TEXT_RATIO):
    """The pairs of one block that do not reach their floor."""

    palette = block_tokens(body)
    failures = []
    for foreground, background, kind in block_pairs(body):
        if foreground not in palette or background not in palette:
            failures.append((foreground, background, "undeclared token"))
            continue
        floor = floor_text if kind == "text" else floor_non_text
        if round(contrast(palette[foreground], palette[background]), 2) < floor:
            failures.append((foreground, background, f"below {floor}"))
    return failures


class ThemeSetTests(unittest.TestCase):
    """`R-OG-18.1`: ten themes, offered on every page."""

    def test_the_picker_offers_the_contract_options(self):
        offered = tuple(value for value, _label in server.THEME_OPTIONS)
        self.assertEqual(offered, contracts.THEME_OPTIONS)
        self.assertEqual(len(offered), 11)
        self.assertEqual(len(set(offered)), 11, "one option per theme, no duplicate")

    def test_every_theme_has_its_own_block(self):
        self.assertEqual(tuple(sorted(theme_blocks())), tuple(sorted(contracts.THEMES)))

    def test_every_block_redefines_every_token(self):
        for name, body in theme_blocks().items():
            with self.subTest(theme=name):
                self.assertEqual(
                    tuple(sorted(block_tokens(body))),
                    tuple(sorted(contracts.THEME_TOKENS)),
                    "a block that inherits a token paints another theme's colour",
                )

    def test_every_block_declares_its_scheme(self):
        for name, body in theme_blocks().items():
            with self.subTest(theme=name):
                found = SCHEME.search(body)
                self.assertIsNotNone(found, "no color-scheme in the block")
                self.assertIn(found.group(1).strip(), ("light", "dark", "light dark"))
        self.assertIn("color-scheme:", CSS.split('/* theme: light (Light) */')[0])

    def test_the_system_block_is_emitted_before_the_ten(self):
        position = CSS.find("prefers-color-scheme")
        self.assertGreater(position, -1)
        self.assertGreater(CSS.find('/* theme: light (Light) */'), position)


class ThemeContrastTests(unittest.TestCase):
    """`R-OG-18.3`: every theme's pairs reach their ratio, in its own block."""

    def test_every_theme_reaches_its_pairs(self):
        for name, body in theme_blocks().items():
            with self.subTest(theme=name):
                self.assertTrue(block_pairs(body), "a block with no declared pair")
                self.assertEqual(failing_pairs(body), [])

    def test_a_planted_grey_reddens_its_own_theme_only(self):
        """The control `L4` asks for: one theme edited, one theme red."""

        blocks = theme_blocks()
        sand = blocks["sand"].replace("--ink: #33291a;", "--ink: #cccccc;")
        self.assertTrue(failing_pairs(sand), "a demoted ink in Sand stayed green")
        self.assertEqual(failing_pairs(blocks["light"]), [], "another theme was touched")

    def test_one_planted_pair_per_theme_reddens_that_theme(self):
        for name, body in theme_blocks().items():
            with self.subTest(theme=name):
                palette = block_tokens(body)
                planted = body.replace(
                    f"--paper: {palette['paper']};", "--paper: #7f7f7f;"
                )
                self.assertTrue(
                    failing_pairs(planted),
                    f"{name} accepts a 7f7f7f paper without reddening",
                )


class ThemeMechanicsTests(unittest.TestCase):
    """`R-OG-18.2`/`18.3`: remembered, system by default, and no inline anything."""

    def test_the_choice_is_remembered_and_cleared_storage_follows_the_system(self):
        self.assertIn('var THEME_KEY = "acpgen-theme";', SCRIPT)
        self.assertIn("window.localStorage.setItem(THEME_KEY", SCRIPT)
        self.assertIn("window.localStorage.removeItem(THEME_KEY)", SCRIPT)
        self.assertIn('delete document.documentElement.dataset.theme;', SCRIPT)
        self.assertIn('|| "system";', SCRIPT, "the default is the system's own setting")

    def test_the_script_writes_dataset_only(self):
        self.assertIn("document.documentElement.dataset.theme", SCRIPT)
        self.assertNotIn("document.documentElement.style", SCRIPT)
        self.assertNotIn("setAttribute(\"style\"", SCRIPT)

    def test_the_stylesheet_carries_no_inline_style_hook_or_external_asset(self):
        self.assertNotIn("@import", CSS)
        self.assertNotIn("url(", CSS)
        self.assertNotIn("style=", (ASSETS / "index.html").read_text(encoding="utf-8"))

    def test_every_page_carries_one_picker(self):
        body = server.render_document(
            server._template(), "/", "<p>main</p>", "<p>aside</p>"
        )
        self.assertEqual(body.count('id="theme"'), 1)
        self.assertEqual(body.count("<option"), len(contracts.THEME_OPTIONS))


if __name__ == "__main__":
    unittest.main()
