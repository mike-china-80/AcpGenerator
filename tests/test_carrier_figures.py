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

#: The clauses the v2.5.0 request adds, and how many of each the two files carry:
#: 16 has four, 17 has three, 18 has three, 19 has four and 20 has four.
REQUEST_CLAUSES = 18
CLAUSE_RE = re.compile(r"^- R-OG-(1[6-9]|20)\.\d+ ", re.MULTILINE)
S1_RE = re.compile(r"^\d+\. \*\*(S1-\d\d) ", re.MULTILINE)
REQUIREMENT_RE = re.compile(r"^\*\*(R-A-\d\d) \(", re.MULTILINE)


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
