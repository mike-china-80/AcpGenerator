"""The About line on both surfaces, asserted against the composed string (`C1`).

`D-14` fixes the assertion shape: the constructor line is not compared with a
second literal that happens to agree today, it is **composed** - `acpgen.gui`
labels the string `orchestration.monitoring_gui` carries - and the authority's
two normative blocks are each read for exactly one backticked span and compared
with that composed line. Three things can then redden independently:

* the authority's block drifts from the code (either block, one span each);
* the two surfaces stop agreeing on the label/value split;
* `about_text` stops ending on the labelled line.

`AC-2` is the control: a temp copy of the package whose `CONSTRUCTOR` is the old
literal must fail the same comparison. A check that cannot redden is not a check.

The module is Tk-free on purpose: `about_text` is a pure function, so the About
dialog's text is asserted without a display.
"""

import re
import shutil
import sys
import tempfile
import types
import unittest
import importlib.util
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

from acpgen import gui as acpgen_gui  # noqa: E402
from orchestration import delivery, monitoring_gui  # noqa: E402

AUTHORITY = REPO_ROOT / delivery.AUTHORITY_SPEC_PATH

# A backticked span that opens with the label; the label is part of the value in
# `acpgen.gui` and part of the composition in `orchestration.monitoring_gui`.
CONSTRUCTOR_SPAN_RE = re.compile(r"`(Constructor: [^`]+)`")

# The label each surface composes around the shared value.
LABEL = "Constructor: "


def _lines(text):
    return text.splitlines()


def _heading_level(line):
    if not line.startswith("#"):
        return None
    return len(line) - len(line.lstrip("#"))


def _section(text, startswith, stop_level):
    """The lines of the block opened by ``startswith``, up to ``stop_level``."""

    lines = _lines(text)
    try:
        start = next(i for i, line in enumerate(lines) if line.startswith(startswith))
    except StopIteration as error:  # pragma: no cover - a moved anchor is red
        raise AssertionError(f"no heading starts with {startswith!r}") from error
    end = len(lines)
    for index in range(start + 1, len(lines)):
        level = _heading_level(lines[index])
        if level is not None and level <= stop_level:
            end = index
            break
    return lines[start:end]


def _item(text, marker):
    """The lines of one bulleted item, from ``marker`` to the next sibling item."""

    lines = _lines(text)
    try:
        start = next(i for i, line in enumerate(lines) if line.startswith(marker))
    except StopIteration as error:  # pragma: no cover - a moved item is red
        raise AssertionError(f"no item starts with {marker!r}") from error
    end = len(lines)
    for index in range(start + 1, len(lines)):
        if lines[index].startswith("- **V"):
            end = index
            break
    return lines[start:end]


def constructor_spans(lines):
    """Every backticked ``Constructor: …`` span in a block, in file order."""

    return [
        match
        for line in lines
        for match in CONSTRUCTOR_SPAN_RE.findall(line)
    ]


def load_monitoring_gui(root):
    """Import ``<root>/orchestration/monitoring_gui.py`` as a module of a copy.

    The package name is synthetic so the copy cannot shadow the installed
    package, and its ``__path__`` is the copy's directory so the module's one
    relative import resolves inside the copy.
    """

    package_name = "mutant_" + re.sub(r"\W", "_", root.name)
    package = types.ModuleType(package_name)
    package.__path__ = [str(root / "orchestration")]
    sys.modules[package_name] = package
    spec = importlib.util.spec_from_file_location(
        f"{package_name}.monitoring_gui", root / "orchestration" / "monitoring_gui.py"
    )
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class AuthorityConstructorLineTests(unittest.TestCase):
    """`AC-1`: one span per normative block, composed rather than compared."""

    def setUp(self):
        self.text = AUTHORITY.read_text(encoding="utf-8")

    def test_section_16_12_carries_exactly_one_constructor_span(self):
        spans = constructor_spans(_section(self.text, "### 16.12 Version embedding", 3))
        self.assertEqual(len(spans), 1, spans)
        self.assertEqual(spans[0], acpgen_gui.CONSTRUCTOR_LINE)

    def test_the_v12_item_carries_exactly_one_constructor_span(self):
        spans = constructor_spans(_item(self.text, "- **V12"))
        self.assertEqual(len(spans), 1, spans)
        self.assertEqual(spans[0], acpgen_gui.CONSTRUCTOR_LINE)

    def test_the_two_surfaces_compose_the_line_the_same_way(self):
        self.assertEqual(
            acpgen_gui.CONSTRUCTOR_LINE, LABEL + monitoring_gui.CONSTRUCTOR
        )
        self.assertEqual(acpgen_gui.CONSTRUCTOR_LINE.count(LABEL), 1)

    def test_about_text_ends_on_the_composed_line(self):
        text = monitoring_gui.about_text("1.17.0")
        self.assertEqual(text.splitlines()[-1], acpgen_gui.CONSTRUCTOR_LINE)
        self.assertIn("Version 1.17.0", text.splitlines())
        self.assertEqual(monitoring_gui.about_text("1.17.0"), text, "a pure function")


class MutantConstructorControlTests(unittest.TestCase):
    """`AC-2`: the old literal in a temp copy must fail the same comparison."""

    def setUp(self):
        root = Path(tempfile.mkdtemp(prefix="about-mutant-"))
        self.addCleanup(shutil.rmtree, root, True)
        shutil.copytree(REPO_ROOT / "orchestration", root / "orchestration")
        # The copy carries its own `spec/`: `transcripts` resolves the redaction
        # authority from the package's parent directory, and the copy must import.
        (root / "old_spec").mkdir()
        shutil.copy(AUTHORITY, root / "old_spec" / AUTHORITY.name)
        self.root = root

    def _mutate(self, value):
        path = self.root / "orchestration" / "monitoring_gui.py"
        source = path.read_text(encoding="utf-8")
        planted = re.sub(
            r'^CONSTRUCTOR = ".*"$',
            f'CONSTRUCTOR = "{value}"',
            source,
            count=1,
            flags=re.M,
        )
        self.assertNotEqual(planted, source, "the constructor constant moved")
        path.write_text(planted, encoding="utf-8", newline="\n")
        return load_monitoring_gui(self.root)

    def test_the_old_literal_breaks_the_composition(self):
        mutant = self._mutate("MC config")
        self.assertNotEqual(
            acpgen_gui.CONSTRUCTOR_LINE, LABEL + mutant.CONSTRUCTOR
        )
        self.assertNotEqual(
            mutant.about_text("1.17.0").splitlines()[-1],
            acpgen_gui.CONSTRUCTOR_LINE,
        )

    def test_the_unmutated_copy_still_agrees(self):
        module = load_monitoring_gui(self.root)
        self.assertEqual(LABEL + module.CONSTRUCTOR, acpgen_gui.CONSTRUCTOR_LINE)


if __name__ == "__main__":
    unittest.main()
