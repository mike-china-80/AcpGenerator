"""Every carrier figure has one home, one command, one revision (`R-A-53`, `L1`).

A release document that states a number its own artefact contradicts is the most
repeated defect of the earlier runs: four runs over five timings, "three" where
the same page says five, `172/167` against `169/164`. The rule that prevents it
is mechanical - a figure is a **row here**, the row names the command that
regenerates it, and a changed digit reddens this module.

The rows this landing can already regenerate are written at `P0`; one row per
increment joins as that increment lands (`RD-287`). A row that cannot regenerate
its figure is not written as a figure: it carries its `BLK-` identifier instead.
"""

import hashlib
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
from orchestration import delivery, pins  # noqa: E402

AUTHORITY = REPO_ROOT / delivery.AUTHORITY_SPEC_PATH
WORKING_SPEC = REPO_ROOT / "spec" / "orchestrator_gui.md"
MIRROR = REPO_ROOT / "spec" / "orchestrator_gui.fr.md"
RELEASE_DOCUMENT = REPO_ROOT / "docs" / "releases" / "v2.5.0.md"

#: The clauses the v2.5.0 request adds, and how many of each the two files carry:
#: 16 has four, 17 has three, 18 has three, 19 has four and 20 has four.
REQUEST_CLAUSES = 18
CLAUSE_RE = re.compile(r"^- R-OG-(1[6-9]|20)\.\d+ ", re.MULTILINE)
S1_RE = re.compile(r"^\d+\. \*\*(S1-\d\d) ", re.MULTILINE)
REQUIREMENT_RE = re.compile(r"^\*\*(R-A-\d\d) \(", re.MULTILINE)

#: The release document's own verification table, and the figure pairs in it:
#: `` `test_spec_truthup` 44 `` is one row of it, and `RF-12` is what a table
#: states that no command regenerates.
VERIFICATION = re.compile(r"^## Verification results\n(.*?)(?=^## )", re.MULTILINE | re.DOTALL)
FIGURE_PAIR = re.compile(r"`(test_[a-z0-9_]+)` (\d+)")


def release_figures(text=None):
    """The module counts the release document states, as `{module: count}`."""

    text = RELEASE_DOCUMENT.read_text(encoding="utf-8") if text is None else text
    section = VERIFICATION.search(text)
    if section is None:
        return {}
    figures = {}
    for row in section.group(1).splitlines():
        if not row.startswith("|"):
            continue
        for name, count in FIGURE_PAIR.findall(row):
            figures[name] = int(count)
    return figures


def collected(module):
    """The tests the runner collects from `module`, counted without running them."""

    return unittest.TestLoader().loadTestsFromNames([f"tests.{module}"]).countTestCases()


class AuthorityFigureTests(unittest.TestCase):
    """The authority's own pair, and the two ranges the amendment moved."""

    def setUp(self):
        self.text = AUTHORITY.read_text(encoding="utf-8")

    def test_the_byte_count_and_line_count_are_the_pin(self):
        data = AUTHORITY.read_bytes()
        self.assertEqual(hashlib.sha256(data).hexdigest(), pins.AUTHORITY_SHA256)
        self.assertEqual(len(data.decode("utf-8").splitlines()), pins.AUTHORITY_LINE_COUNT)

    def test_the_amendment_record_ends_at_the_declared_marker(self):
        markers = S1_RE.findall(self.text)
        self.assertTrue(markers, "the record must carry markers, or the check is vacuous")
        self.assertEqual(markers[-1], f"S1-{contracts.LAST_S1_ITEM:02d}")
        self.assertEqual(len(markers), len(set(markers)), "an item marker is stated once")
        self.assertEqual(markers, [f"S1-{number:02d}" for number in range(1, contracts.LAST_S1_ITEM + 1)])

    def test_the_last_requirement_identifier_is_the_declared_one(self):
        found = sorted(set(REQUIREMENT_RE.findall(self.text)))
        self.assertTrue(found, "the authority must carry requirement items")
        self.assertEqual(found[-1], contracts.LAST_REQUIREMENT)

    def test_a_changed_digit_reddens_the_pair(self):
        # The paired control: the same comparison against a blob one byte longer
        # is a different blob, so the equality above is not a tautology.
        data = AUTHORITY.read_bytes() + b"\n"
        self.assertNotEqual(hashlib.sha256(data).hexdigest(), pins.AUTHORITY_SHA256)
        self.assertNotEqual(
            len(data.decode("utf-8").splitlines()), pins.AUTHORITY_LINE_COUNT
        )


class UsageSurfaceFigureTests(unittest.TestCase):
    """The usage surface's two closed sets, read from the modules and compared.

    `RD-279`: the expected value is the literal in `tests/support/contracts.py`,
    never a value read out of the module under test. A card, a window or a verb
    widened in one place and not the other reddens here.
    """

    def test_the_provider_and_window_sets_are_the_contract_s(self):
        from orchestration import bridge
        from orchestration.web import views_json

        self.assertEqual(tuple(contracts.PROVIDERS), bridge.PROVIDERS)
        self.assertEqual(tuple(contracts.PROVIDERS), views_json.PROVIDER_SLUGS)
        self.assertEqual(tuple(contracts.USAGE_WINDOWS), bridge.USAGE_WINDOWS)
        self.assertEqual(tuple(contracts.USAGE_WINDOWS), views_json.USAGE_WINDOWS)

    def test_the_model_verbs_and_the_loopback_address_are_the_contract_s(self):
        from orchestration import bridge

        self.assertEqual(tuple(contracts.OLLAMA_MODEL_VERBS), bridge.OLLAMA_MODEL_VERBS)
        self.assertEqual(
            tuple(contracts.OLLAMA_ADDRESS), (bridge.OLLAMA_HOST, bridge.OLLAMA_PORT)
        )

    def test_the_mutating_set_is_the_bridge_s_actions_and_the_route_rows(self):
        from orchestration import bridge
        from orchestration.web import server

        self.assertEqual(tuple(contracts.MUTATING_ACTIONS), bridge.ACTIONS)
        self.assertEqual(
            len([row for row in server.ROUTE_TABLE if "POST" in row[1]]),
            len(contracts.MUTATING_ACTIONS),
        )

    def test_a_widened_set_reddens_the_comparison(self):
        self.assertNotEqual(
            tuple(contracts.PROVIDERS) + ("oracle",), tuple(contracts.PROVIDERS)
        )


class WorkingSpecFigureTests(unittest.TestCase):
    """The request's clause set, and the mirror that must carry the same one."""

    def setUp(self):
        self.english = WORKING_SPEC.read_text(encoding="utf-8")
        self.french = MIRROR.read_text(encoding="utf-8")

    def test_the_request_clauses_are_all_present(self):
        self.assertEqual(len(CLAUSE_RE.findall(self.english)), REQUEST_CLAUSES)
        self.assertEqual(len(CLAUSE_RE.findall(self.french)), REQUEST_CLAUSES)

    def test_the_mirror_carries_the_same_identifier_set(self):
        english = sorted(set(re.findall(r"R-OG-\d+\.\d+", self.english)))
        french = sorted(set(re.findall(r"R-OG-\d+\.\d+", self.french)))
        self.assertTrue(english, "the identifier set must be non-empty first")
        self.assertEqual(english, french, "the two files carry one identifier set")

    def test_a_dropped_clause_reddens_the_count(self):
        # The paired control: drop one clause from a copy and both the count and
        # the identifier-set equality against the mirror redden.
        dropped = self.english.replace("- R-OG-20.4 ", "- ", 1)
        self.assertNotEqual(dropped, self.english, "the plant must change the text")
        self.assertNotEqual(len(CLAUSE_RE.findall(dropped)), REQUEST_CLAUSES)
        self.assertNotEqual(
            sorted(set(re.findall(r"R-OG-\d+\.\d+", dropped))),
            sorted(set(re.findall(r"R-OG-\d+\.\d+", self.french))),
        )

    def test_both_version_rows_name_the_run_s_last_amendment(self):
        """`RF-16`, `RS-312`: the request names the last write, not a superseded set.

        The v2.5.0 row said `S1-42` to `S1-46` in both languages after the run had
        written `S1-47` and `S1-48`, so the document that defines the scope named
        an amendment set the tree had outgrown.
        """

        last = f"S1-{contracts.LAST_S1_ITEM:02d}"
        for name, text in (
            ("spec/orchestrator_gui.md", self.english),
            ("spec/orchestrator_gui.fr.md", self.french),
        ):
            with self.subTest(file=name):
                row = [line for line in text.splitlines() if line.startswith("| `v2.5.0`")]
                self.assertEqual(len(row), 1, "one version row per file")
                self.assertIn("`S1-42`", row[0])
                self.assertIn(f"`{last}`", row[0])

    def test_a_row_naming_a_superseded_set_reddens_the_same_check(self):
        # The paired control: the pre-`RF-16` sentence is the red row, rebuilt by
        # cutting the three-writes clause out of the shipped one.
        row = [line for line in self.english.splitlines() if line.startswith("| `v2.5.0`")][0]
        stale = re.sub(r"`S1-42` to `S1-48`[^;]*;", "`S1-42` to `S1-46`;", row, count=1)
        self.assertNotEqual(stale, row, "the plant must change the row")
        self.assertNotIn(f"`S1-{contracts.LAST_S1_ITEM:02d}`", stale)


class ReleaseDocumentFigureTests(unittest.TestCase):
    """`RF-12`, `RS-309`: every figure of the release document regenerates here.

    The release record claimed `test_spec_truthup` **45** and
    `test_carrier_figures` **12** where the tree ran 44 and 11, and no row of this
    module regenerated either, so the record could not redden on its own table.
    The expected value is never read from the document in order to be compared
    with the document: the runner collects the module and the document must agree.
    """

    def test_every_module_the_release_document_names_is_collected_at_that_count(self):
        figures = release_figures()
        self.assertGreaterEqual(
            len(figures), 13, "the table must be read before its figures are compared"
        )
        for module, stated in sorted(figures.items()):
            with self.subTest(module=module):
                self.assertGreater(stated, 0)
                self.assertEqual(
                    collected(module), stated, f"docs/releases/v2.5.0.md states {stated}"
                )

    def test_a_changed_digit_in_the_release_document_reddens_the_row(self):
        # The paired control: the shipped 44 becomes the review's 45 and the
        # comparison above fails on that one module alone.
        text = RELEASE_DOCUMENT.read_text(encoding="utf-8")
        self.assertIn("`test_spec_truthup` 44", text)
        planted = text.replace("`test_spec_truthup` 44", "`test_spec_truthup` 45", 1)
        self.assertNotEqual(planted, text, "the plant must change the text")
        figures = release_figures(planted)
        self.assertEqual(figures["test_spec_truthup"], 45)
        self.assertNotEqual(collected("test_spec_truthup"), figures["test_spec_truthup"])

    def test_the_document_states_no_module_this_tree_does_not_collect(self):
        for module in sorted(release_figures()):
            with self.subTest(module=module):
                self.assertTrue(
                    (TESTS_DIR / f"{module}.py").is_file(), "a figure for a module that is gone"
                )
