"""The documentation carriers agree with the authority and with each other (`C3`).

The plan's `AC-27` is the load-bearing check: the two accepted risks are carried
field-wise equal in the authority (`spec/acpgen_and_monitor.spec`, section 11.2),
the release document and the closure note, with one ceiling and one residual
item count, and `SE-1` is a **verbatim quote** plus a separately labelled
registration row. That is asserted as real field equality, not as a fuzzy
"mentions" test: the three tables are compared cell by cell.

The rest of the module is the documentation half of the landing: the closure
note's thirteen sections (`AC-12`), the `N-5` registration and its two anchors
(`AC-5`), the `N-6` consequence (`AC-6`), `IT-3`'s single state token (`AC-9`),
the two claims the landing falsifies, and the governance sentences of `AC-32`.

A documentation test is a predicate over file text: each class names what makes
it red.
"""

import re
import subprocess
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

from orchestration import delivery, pins  # noqa: E402

# The formal text that carries the SE-1 and SE-2 field tables (`S1-57`: the release
# version moved to spec/orchestrator_gui.md; these tables did not move with it).
AUTHORITY = REPO_ROOT / pins.LEGACY_AUTHORITY_PATH
RELEASE = REPO_ROOT / "docs" / "releases" / "v2.3.0.md"
NOTE = REPO_ROOT / "docs" / "tasks" / "acpgen-v2.3.0-closure.md"
TASK_NOTE = REPO_ROOT / "docs" / "tasks" / "acpgen-v2.3.0.md"
MONITORING = REPO_ROOT / "docs" / "monitoring.md"
CHANGELOG = REPO_ROOT / "CHANGELOG.md"

RISK_FIELDS = (
    "Subject",
    "Residual scope",
    "Owner",
    "Expiry (UTC)",
    "Expiry, earlier event",
    "Reopen trigger",
)

CEILING = "2027-03-06T00:00:00Z"
# The paragraph the authority carries and the other two quote unmodified.
SE1_QUOTE = "**Accepted risk SE-1.** With `--verbose`, the operator's terminal may show the"


def text(path):
    return Path(path).read_text(encoding="utf-8")


def region(block, start, stop):
    """The text between ``start`` (inclusive) and the next ``stop``."""

    assert start in block, f"anchor {start!r} not found"
    tail = block.split(start, 1)[1]
    return start + tail.split(stop, 1)[0] if stop in tail else start + tail


def field_table(block, start, stop):
    """``{field: content}`` for a two-column table inside one region."""

    body = region(block, start, stop)
    rows = {}
    for line in body.splitlines():
        if not line.startswith("| "):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) != 2:
            continue
        for field in RISK_FIELDS:
            if cells[0].startswith(field):
                rows[field] = cells[1]
    return rows


def around(block, anchor, before=400, after=700):
    index = block.index(anchor)
    return block[max(0, index - before):index + after]


class RiskCarrierTests(unittest.TestCase):
    """`AC-27`: three carriers, six fields each, one ceiling, one item count."""

    def test_se2_is_field_wise_equal_in_the_three_carriers(self):
        authority = field_table(text(AUTHORITY), "**`SE-2`, six fields.**",
                                "**`SE-1`, six fields.**")
        release = field_table(text(RELEASE), "**6.1 `SE-2`, six fields.**",
                              "**6.2 `SE-1`, six fields")
        note = field_table(text(NOTE), "### 12.1 `SE-2`, six fields",
                           "### 12.2 `SE-1`")
        for label, table in (("authority", authority), ("release", release), ("note", note)):
            self.assertEqual(sorted(table), sorted(RISK_FIELDS),
                             f"{label} is missing a field: {sorted(table)}")
        self.assertEqual(release, authority)
        self.assertEqual(note, authority)

    def test_se1_is_carried_as_a_quote_plus_a_registration_row(self):
        for label, block in (("authority", text(AUTHORITY)), ("release", text(RELEASE)),
                             ("note", text(NOTE))):
            with self.subTest(carrier=label):
                self.assertIn(SE1_QUOTE, block)
        release = field_table(text(RELEASE), "**The registration row, separately labelled:**",
                              "## 7.")
        note = field_table(text(NOTE), "### 12.2 `SE-1`, carried for the first time", "## 13.")
        authority = field_table(text(AUTHORITY), "**`SE-1`, six fields.**",
                                "The phase gates no step")
        self.assertEqual(sorted(release), sorted(RISK_FIELDS))
        self.assertEqual(release, authority)
        self.assertEqual(note, authority)

    def test_the_identifier_sets_are_equal(self):
        pattern = re.compile(r"\bSE-\d\b")
        sets = {name: set(pattern.findall(text(path)))
                for name, path in (("authority", AUTHORITY), ("release", RELEASE),
                                   ("note", NOTE))}
        self.assertEqual(sets["authority"], {"SE-1", "SE-2"})
        self.assertEqual(sets["release"], sets["authority"])
        self.assertEqual(sets["note"], sets["authority"])

    def test_the_ceiling_and_the_item_counts_are_one_value(self):
        release = text(RELEASE)
        note = text(NOTE)
        for label, block in (("release", release), ("note", note)):
            with self.subTest(carrier=label):
                self.assertGreaterEqual(block.count(CEILING), 2,
                                        "both risks carry the one ceiling")
                self.assertIn("(8 items)", block)
                self.assertIn("(2 items)", block)

    def test_the_release_version_did_not_move(self):
        """The release of this run is the first row of the authority's version table."""

        self.assertEqual(delivery.spec_release(str(REPO_ROOT)), "v2.9.11")


class ReleaseClaimTests(unittest.TestCase):
    """The two claims this landing falsifies are gone, and the phase is present."""

    def setUp(self):
        self.release = text(RELEASE)

    def test_the_no_migration_claim_is_reversed(self):
        self.assertNotIn("No state migration", self.release)
        self.assertIn("phase_source", self.release)

    def test_the_no_new_options_claim_is_reversed(self):
        self.assertNotIn("No new CLI options", self.release)
        self.assertIn("--phase", self.release)

    def test_both_risks_have_their_own_section(self):
        self.assertIn("`SE-2`, six fields", self.release)
        self.assertIn("`SE-1`, six fields", self.release)


class ClosureNoteTests(unittest.TestCase):
    """`AC-12`: the note carries its thirteen sections, in the declared order."""

    def setUp(self):
        self.note = text(NOTE)

    def test_the_thirteen_sections_are_present_in_order(self):
        headings = re.findall(r"^## (\d+)\. ", self.note, re.MULTILINE)
        self.assertEqual(headings, [str(number) for number in range(1, 14)])

    def test_every_named_obligation_appears(self):
        for token in ("N-5", "N-6", "N-11", "IT-3", "R-A-14", "SE-1", "SE-2"):
            with self.subTest(token=token):
                self.assertIn(token, self.note)

    def test_the_landing_commits_are_named(self):
        for commit in ("6aa8b8c", "dd6ee4f", "5ce5d71", "5abb1a1", "ae47dbb", "4cef299"):
            with self.subTest(commit=commit):
                self.assertIn(commit, self.note)


class RegistrationTests(unittest.TestCase):
    """`AC-5`, `AC-6` and `AC-9`: the registered fields and single state tokens."""

    def setUp(self):
        self.release = text(RELEASE)
        self.note = text(NOTE)
        self.task_note = text(TASK_NOTE)

    def test_n5_carries_its_three_fields_in_both_carriers(self):
        for label, block in (("release", self.release), ("note", self.note)):
            with self.subTest(carrier=label):
                for field in ("Scope:", "Expiry (UTC):", "Reopen trigger:"):
                    self.assertIn(field, block)
                for spelling in ("--pwd", "-P", "/password"):
                    self.assertIn(spelling, block)

    def test_n5_anchored_paragraphs_carry_no_residue_word(self):
        anchors = ("**One scope of the closed set", "form, so a flag spelling outside it")
        for anchor in anchors:
            with self.subTest(anchor=anchor[:32]):
                window = around(self.release, anchor)
                self.assertNotIn("residue", window)

    def test_n6_consequence_is_in_both_documents(self):
        for path in (MONITORING, TASK_NOTE):
            with self.subTest(document=path.name):
                self.assertIn("prove what ran", text(path))

    def test_it3_carries_one_state_token(self):
        row = next(line for line in self.task_note.splitlines() if line.startswith("| **IT-3**"))
        self.assertIn("re-accepted for `v2.3.0`", row)
        self.assertNotIn("**open**", row)
        self.assertIn("trigger", row.lower())


class DebtCarrierTests(unittest.TestCase):
    """`AC-19`: `DB-16` is carried by both records, with an owner and a reopen condition.

    The debt is a loader invariant, not a DDL constraint: the generated hub and
    link DDL enforces the pair key, and one row per hash key is held by the
    loader's `first_seen` grouping and its hash-key-only anti-join. A record that
    names the code and stops - no owner, no trigger - is a mention, not a
    carrier, and reddens here; so does a carrier that loses the row entirely,
    which is why both records are read rather than one.
    """

    CODE = "`DB-16`"
    OWNER = "dba_dwh_specialist"
    REOPEN_ANCHOR = "any landing that changes the generated hub or link DDL"

    def _carrier_rows(self, block):
        """The register rows of ``block`` whose first cell is the debt code.

        The code opens the row, so a landing row that merely mentions the debt
        while listing what it carried is not read as the carrier.
        """

        opening = "| " + self.CODE + " |"
        return [line for line in block.splitlines() if line.startswith(opening)]

    def test_db16_is_carried_by_both_records_with_an_owner_and_a_reopen_condition(self):
        for label, block in (("release", text(RELEASE)), ("note", text(NOTE))):
            with self.subTest(carrier=label):
                rows = self._carrier_rows(block)
                self.assertEqual(
                    len(rows), 1, f"{label} carries exactly one `DB-16` row: {rows}"
                )
                cells = [cell.strip() for cell in rows[0].strip().strip("|").split("|")]
                self.assertGreaterEqual(
                    len(cells), 4, f"{label} owes an owner cell and a reopen-condition cell"
                )
                self.assertIn(
                    self.OWNER, rows[0], f"{label} names the accountable role of the debt"
                )
                self.assertIn(
                    self.REOPEN_ANCHOR.lower(), cells[-1].lower(),
                    f"{label} closes the row with a reopen condition, not a word",
                )
                self.assertIn(
                    "hash-key", cells[-1], f"{label} names the invariant the trigger measures"
                )


class GovernanceLandingTests(unittest.TestCase):
    """`AC-32`: the two governance sentences are asserted, not assumed."""

    def test_the_designer_profile_states_every_screen_size(self):
        self.assertIn("Five reference sizes", text(REPO_ROOT / "agents" / "ui_designer.md"))

    def test_the_lead_profile_states_the_reservation_precondition(self):
        lead = text(REPO_ROOT / "agents" / "team_lead.md")
        self.assertGreaterEqual(lead.count("reservation"), 1)
        self.assertIn("SE-2", lead)


class ProfileOutOfScopeTests(unittest.TestCase):
    """`F11`: the two profiles the request places out of scope stay out of scope.

    The v2.6.0 request says `agents/product_designer.md` and `agents/tester.md` are
    already rewritten on this branch and are not to be touched, and the plan claims
    a check asserts it - no check existed. One row now reads the committed text of
    both files at `git`, not the working copy, and names the one exception the
    review recorded: `eafc0f4`, another client's commit inside the range, which
    rewrote `agents/tester.md`'s Oracle sentence (`RD-498`, `RS-433`).
    """

    #: The implementation base of v2.6.0: `product_designer.md` is unchanged since.
    BASE = "c9d96be"
    #: The commit that last wrote `agents/tester.md`: the recorded exception.
    TESTER_EXCEPTION = "eafc0f4"

    def blob(self, revision, path):
        """The committed text of ``path`` at ``revision``, or ``None``."""

        try:
            result = subprocess.run(
                ["git", "show", f"{revision}:{path}"],
                cwd=str(REPO_ROOT), capture_output=True, timeout=60,
            )
        except (OSError, subprocess.SubprocessError):
            return None
        if result.returncode != 0:
            return None
        return result.stdout.decode("utf-8", "replace")

    def test_the_designer_profile_is_the_one_the_branch_inherited(self):
        """`R-OG-33.1`: the v2.6.0 product designer profile is deleted, and the two
        profiles that replace it are the ones the operator authorised."""

        self.assertFalse((REPO_ROOT / "agents" / "product_designer.md").exists(),
                         "agents/product_designer.md is deleted by R-OG-33.1")
        self.assertTrue((REPO_ROOT / "agents" / "ux_analyst.md").is_file())
        self.assertTrue((REPO_ROOT / "agents" / "ui_designer.md").is_file())

    def test_the_tester_profile_carries_no_change_after_the_recorded_one(self):
        committed = self.blob(self.TESTER_EXCEPTION, "agents/tester.md")
        if committed is None:
            self.skipTest("this checkout carries no git history to compare with")
        self.assertIn("no dead control", committed, "the recorded exception is the row's")
        current = text(REPO_ROOT / "agents/tester.md")
        # R-OG-42.4 (v2.8.0) adds the UX and UI duties after the recorded text: the
        # recorded text itself stays a prefix and the new section is asserted.
        self.assertTrue(
            current.startswith(committed.rstrip("\n")),
            "no commit after eafc0f4 may rewrite agents/tester.md (RD-498, RS-433); "
            "R-OG-42.4 only appends",
        )
        self.assertIn("R-OG-42.1", current)

    def test_the_exception_is_not_the_base_and_names_its_scope(self):
        """`F20`: the paired control compares **one path at two revisions**.

        Comparing two different files could not redden: the two rows above compare
        a file with itself, so the control has to prove that the *revisions* differ
        for the path it pins - `agents/tester.md` at the base against the same file
        at the recorded exception - and that a revision this checkout does not carry
        answers nothing, which is what makes both rows skip rather than pass.
        """

        base = self.blob(self.BASE, "agents/tester.md")
        exception = self.blob(self.TESTER_EXCEPTION, "agents/tester.md")
        if base is None or exception is None:
            self.skipTest("this checkout carries no git history to compare with")
        self.assertNotEqual(base, exception,
                            "the same path differs at the two revisions")
        self.assertNotEqual(self.blob(self.BASE, "agents/ui_designer.md"),
                            self.blob(self.BASE, "agents/tester.md"),
                            "and the two profiles are not one file")
        self.assertIsNone(self.blob("0" * 40, "agents/tester.md"),
                          "an unknown revision answers nothing, and the rows skip on it")


class ChangelogTests(unittest.TestCase):
    """One line per category, each citing the authority (the plan's three lines)."""

    def setUp(self):
        self.changelog = text(CHANGELOG)
        body = self.changelog.split("## [Unreleased]", 1)[1]
        self.added = body.split("### Added", 1)[1].split("### Changed", 1)[0]
        self.changed = body.split("### Changed", 1)[1].split("### Security", 1)[0]
        self.security = body.split("### Security", 1)[1].split("\n## ", 1)[0]

    def test_added_and_changed_cite_the_authority_and_the_phase(self):
        for label, block in (("Added", self.added), ("Changed", self.changed)):
            with self.subTest(category=label):
                self.assertIn("spec/acpgen_and_monitor.spec", block)
                self.assertIn("phase", block)

    def test_security_carries_the_accepted_risk(self):
        self.assertIn("spec/acpgen_and_monitor.spec", self.security)
        self.assertIn("SE-2", self.security)

    def test_the_notice_and_the_five_markers_pin_the_withdrawal(self):
        """`AC-05`: the record is annotated in place, and no occurrence line is lost.

        The notice is the first non-blank line of the `## [Unreleased]` body, five
        bullets carry exactly one marker line each, every marker names the
        withdrawn path once, and no line the parent commit carried is gone: a
        landing that deletes a record instead of annotating it reddens here, and
        the parent floor of ten lines keeps the presence check from passing on an
        empty set.
        """

        lines = self.changelog.splitlines()
        body = self.changelog.split("## [Unreleased]", 1)[1]
        first = next(line for line in body.splitlines() if line.strip())
        self.assertTrue(first.startswith("> **Not in force:**"), first)

        marker = re.compile(r"^  \*\*(Not in force|Citation corrected):")
        markers = [line for line in lines if marker.match(line)]
        self.assertEqual(len(markers), 5, markers)
        withdrawn = "spec/orchestrator_gui.spec"
        for line in markers:
            with self.subTest(marker=line[:48]):
                self.assertEqual(line.count(withdrawn), 1, line)

        parent = subprocess.run(
            ["git", "show", "e3a06b0:CHANGELOG.md"],
            cwd=str(REPO_ROOT),
            capture_output=True,
            text=True,
            check=True,
        ).stdout
        before = [line.strip() for line in parent.splitlines() if "orchestrator_gui.spec" in line]
        self.assertGreaterEqual(len(before), 10,
                                f"the parent carries ten occurrence lines: {len(before)}")
        after = {line.strip() for line in lines}
        missing = [line for line in before if line not in after]
        self.assertEqual(missing, [], "an occurrence line of the parent was deleted")


if __name__ == "__main__":
    unittest.main()
