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

from orchestration import delivery, monitoring_gui, pins  # noqa: E402

AUTHORITY = REPO_ROOT / pins.LEGACY_AUTHORITY_PATH

# A backticked span that opens with the label; the label is part of the value in
# `acpgen.gui` and part of the composition in `orchestration.monitoring_gui`.
CONSTRUCTOR_SPAN_RE = re.compile(r"`(Constructor: [^`]+)`")

# The label each surface composes around the shared value.
LABEL = "Constructor: "

# The constructor line both surfaces print. The Oracle generator that used to carry the other
# copy is deleted, so the line is declared here and the authority is compared with it.
CONSTRUCTOR_LINE = LABEL + "FPS Mobility and Transports - DBBI"

# How many times a copy's import is attempted before its failure is believed. The finder
# decides that a sibling exists from one `stat` of the copy's directory and one of the
# sibling itself, and a fresh `FileFinder` starts with `_path_mtime = -1`: an OS refusal
# there leaves the cache empty and reports a sibling the copy carries as missing - the
# `RG-21` red, one full-discover run in three. A refusal that outlives every attempt is a
# broken box rather than a flake, and it must redden.
IMPORT_ATTEMPTS = 3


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


def synthetic_package_name(root):
    """The throwaway package name a copy at ``root`` is imported under."""

    return "mutant_" + re.sub(r"\W", "_", root.name)


def forget_copy(root):
    """Drop every trace of a copy's synthetic package, its scan cache included.

    A load leaves the package, its sibling and the ``FileFinder`` that resolved the
    sibling in the interpreter; the next copy must not meet them, and a finished
    item must not grow ``sys.modules`` by one entry per load.
    """

    package_name = synthetic_package_name(root)
    importlib.invalidate_caches()
    sys.path_importer_cache.pop(str(root / "orchestration"), None)
    for name in [
        key
        for key in sys.modules
        if key == package_name or key.startswith(package_name + ".")
    ]:
        del sys.modules[name]


def _exec_monitoring_gui(root, package_name):
    """Import ``<root>/orchestration/monitoring_gui.py`` under ``package_name``."""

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


def load_monitoring_gui(root):
    """Import ``<root>/orchestration/monitoring_gui.py`` as a module of a copy.

    The package name is synthetic so the copy cannot shadow the installed
    package, and its ``__path__`` is the copy's directory so the module's one
    relative import resolves inside the copy.

    That relative import is resolved by a listing of the copy's directory, a ``stat``
    of that directory and a ``stat`` of the sibling, all of a package created a moment
    earlier, and a single OS refusal of any of them reports a sibling the copy carries
    as missing (`RG-21`). A failed attempt is therefore forgotten, finder included, and
    retried, so a transient refusal cannot decide the item; a copy that genuinely lacks
    the sibling fails every attempt and the last error is raised.
    """

    package_name = synthetic_package_name(root)
    last_error = None
    for _ in range(IMPORT_ATTEMPTS):
        try:
            return _exec_monitoring_gui(root, package_name)
        except ImportError as error:
            last_error = error
            forget_copy(root)
    raise last_error


class AuthorityConstructorLineTests(unittest.TestCase):
    """`AC-1`: one span per normative block, composed rather than compared."""

    def setUp(self):
        self.text = AUTHORITY.read_text(encoding="utf-8")

    def test_section_16_12_carries_exactly_one_constructor_span(self):
        spans = constructor_spans(_section(self.text, "### 16.12 Version embedding", 3))
        self.assertEqual(len(spans), 1, spans)
        self.assertEqual(spans[0], CONSTRUCTOR_LINE)

    def test_the_v12_item_carries_exactly_one_constructor_span(self):
        spans = constructor_spans(_item(self.text, "- **V12"))
        self.assertEqual(len(spans), 1, spans)
        self.assertEqual(spans[0], CONSTRUCTOR_LINE)

    def test_the_two_surfaces_compose_the_line_the_same_way(self):
        self.assertEqual(
            CONSTRUCTOR_LINE, LABEL + monitoring_gui.CONSTRUCTOR
        )
        self.assertEqual(CONSTRUCTOR_LINE.count(LABEL), 1)

    def test_about_text_ends_on_the_composed_line(self):
        text = monitoring_gui.about_text("1.17.0")
        self.assertEqual(text.splitlines()[-1], CONSTRUCTOR_LINE)
        self.assertIn("Version 1.17.0", text.splitlines())
        self.assertEqual(monitoring_gui.about_text("1.17.0"), text, "a pure function")


class MutantConstructorControlTests(unittest.TestCase):
    """`AC-2`: the old literal in a temp copy must fail the same comparison."""

    def setUp(self):
        root = Path(tempfile.mkdtemp(prefix="about-mutant-"))
        self.addCleanup(shutil.rmtree, root, True)
        self.addCleanup(forget_copy, root)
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
            CONSTRUCTOR_LINE, LABEL + mutant.CONSTRUCTOR
        )
        self.assertNotEqual(
            mutant.about_text("1.17.0").splitlines()[-1],
            CONSTRUCTOR_LINE,
        )

    def test_the_unmutated_copy_still_agrees(self):
        module = load_monitoring_gui(self.root)
        self.assertEqual(LABEL + module.CONSTRUCTOR, CONSTRUCTOR_LINE)


if __name__ == "__main__":
    unittest.main()
