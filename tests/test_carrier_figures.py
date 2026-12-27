"""Every carrier figure has one home, one command, one revision (`R-A-53`, `L1`).

A release document that states a number its own artefact contradicts is the most
repeated defect of the earlier runs: four runs over five timings, "three" where
the same page says five, `172/167` against `169/164`. The rule that prevents it
is mechanical - a figure is a **row here**, the row names the command that
regenerates it, and a changed digit reddens this module.

The rows this landing can already regenerate are written at `P0`; one row per
increment joins as that increment lands (`RD-287`). A row that cannot regenerate
its figure is not written as a figure: it carries its `BLK-` identifier instead.

`S1-48`'s own paragraph promises that this module re-reads the authority's
module-list pair, the twenty-four beside the seven (`VF-2`): :class:`ModuleListFigureTests`
is that row, and it compares the committed list with an independent pair of
literals in `tests/support/contracts.py` (`RD-279`).
"""

import hashlib
import ast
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

import support.contracts as contracts  # noqa: E402
from orchestration import bridge, delivery, pins  # noqa: E402

# The formal text whose S1 and requirement markers are counted (`S1-57`); the
# release pair's blob is measured by its own pin below.
AUTHORITY = REPO_ROOT / pins.LEGACY_AUTHORITY_PATH
RELEASE_PAIR = REPO_ROOT / pins.AUTHORITY_PATH
WORKING_SPEC = REPO_ROOT / "spec" / "orchestrator_gui.md"
MIRROR = REPO_ROOT / "spec" / "orchestrator_gui.fr.md"

#: **This release's** carriers (`F7`, `RD-505`): the three documents whose figures
#: regenerate here. The v2.5.0 note and release record keep their own figures -
#: restored to the ones they were published with - and their own review's finding
#: rows; a figure this branch changed belongs in a v2.6.0 carrier, not in the
#: record of a shipped release.
RELEASE_DOCUMENT = REPO_ROOT / "docs" / "releases" / "v2.6.0.md"
NOTE_DOCUMENT = REPO_ROOT / "docs" / "tasks" / "orchestrator-gui-v2.6.0.md"
REGISTER = REPO_ROOT / "docs" / "tasks" / "run-054582fed0fe-decisions.md"

#: The v2.5.0 carriers: the review register that carries `RF-1`…`RF-21`, and the
#: two documents that must state every one of them. That review's findings are its
#: own record, so the id-set rows read these and never this release's documents.
V250_REGISTER = REPO_ROOT / "docs" / "tasks" / "run-0f551bf6afd1-decisions.md"
V250_NOTE = REPO_ROOT / "docs" / "tasks" / "orchestrator-gui-v2.5.0.md"
V250_RELEASE = REPO_ROOT / "docs" / "releases" / "v2.5.0.md"

CHANGELOG = REPO_ROOT / "CHANGELOG.md"
FLOOR_MODULE = TESTS_DIR / "test_v250_floor.py"

#: One `path:line` anchor, in the shape every carrier states it (`F22` limb (d)).
ANCHOR_COUNT_RE = re.compile(r"[\w/]+\.py:(?:\d+)(?:-\d+)?")
#: The register's own sentence, in the one shape it is written: the four counts,
#: named in the order the documents are. `AnchorCountTests` regenerates them, so a
#: carrier edit that moves one reddens a row instead of leaving a stale figure in
#: the table that certifies the anchor work (`RS-481`, `RD-542`).
REGISTER_ANCHOR_ROW = re.compile(
    r"the note (\d+) `path:line` anchors, the release document (\d+), "
    r"`CHANGELOG` (\d+), this register (\d+)"
)
#: The four carriers, in the order the register's sentence names them.
ANCHOR_DOCUMENTS = (NOTE_DOCUMENT, RELEASE_DOCUMENT, CHANGELOG, REGISTER)
#: The fewest anchors a carrier may state: read against the documents themselves,
#: so an unreadable document cannot make the equality hold vacuously.
ANCHOR_FLOOR = 8

#: The separators an attribution is judged across: a table cell, a clause, a
#: sentence. A **line** is not one of them, and that is `F26`: the corrected
#: sentence and the second attempt's defect share one (`RS-493`).
CLAUSE_SPLIT = re.compile(r"[;|\n]|\.\s")
#: A module a carrier names: `test_web_choices`, `tests/test_web_launch.py:1120`.
MODULE_MENTION = re.compile(r"`(?:[\w/]*/)?(test_[a-z0-9_]+)(?:\.py)?(?::[\d-]+)?`")
#: The markdown emphasis around the word that governs a mention.
EMPHASIS = re.compile(r"[*`_]+")
#: A negation at the end of the text before a module mention: `never`, `never to`,
#: `rather than`, `not`. A mention after one of these is denied, not attributed.
NEGATION = re.compile(r"(?:never(?:\s+(?:to|in|on))?|rather than(?:\s+to)?|not)$")
#: A parenthesised clause list right after a module mention - the release
#: document's table shape, where the module attributes exactly those clauses.
CLAUSE_LIST = re.compile(r"^\s*\(([^)]*)\)")

#: The note's total line of the operator-decision tally (`F25`): one shape, the
#: four outcomes named in the order the note states them.
NOTE_TALLY = re.compile(
    r"That is \*\*(\d+) applied, (\d+) carried, (\d+) recorded, (\d+) not applicable\*\*"
)
#: The release document's sentence of the same tally, in words.
RELEASE_TALLY = re.compile(
    r"tallied (\w+) applied in code, (\w+) carried, (\w+) recorded with an owner "
    r"and (\w+) not applicable"
)
#: The register's `RD-552` cell, which restated the plan's figure instead (`F25`).
REGISTER_TALLY = re.compile(
    r"the note tallies the operator's eight decisions \*\*(\d+) applied, (\d+) carried, "
    r"(\d+) recorded, (\d+) not applicable\*\*"
)
#: The words a tally may be written in, so one figure can be read from both forms.
NUMBER_WORDS = {
    "no": 0, "one": 1, "two": 2, "three": 3, "four": 4,
    "five": 5, "six": 6, "seven": 7, "eight": 8,
}

#: One finding identifier of the review register (`RF-1` … `RF-21`).
FINDING_RE = re.compile(r"\bRF-\d+\b")


def finding_number(identifier):
    """The ordinal of a finding id, so ``RF-2`` sorts before ``RF-10``."""

    return int(identifier.split("-")[1])


def read(path):
    """The text of ``path``, decoded as UTF-8."""

    return Path(path).read_text(encoding="utf-8")


#: The clauses the v2.5.0 request adds, and how many of each the two files carry:
#: 16 has four, 17 has three, 18 has three, 19 has four and 20 has four.
REQUEST_CLAUSES = 29
CLAUSE_RE = re.compile(r"^- R-OG-(1[6-9]|2[0-2])\.\d+ ", re.MULTILINE)
S1_RE = re.compile(r"^\d+\. \*\*(S1-\d\d) ", re.MULTILINE)
REQUIREMENT_RE = re.compile(r"^\*\*(R-A-\d\d) \(", re.MULTILINE)

#: One module path per line, and the web surface's subset of them: the pair
#: `S1-48` regenerates with `grep -c '^orchestration/'` beside
#: `grep -c '^orchestration/web/*.py'` (`VF-2`).
MODULE_LINE_RE = re.compile(r"^orchestration/[\w/]+\.py$", re.MULTILINE)
WEB_MODULE_LINE_RE = re.compile(r"^orchestration/web/[\w/]+\.py$", re.MULTILINE)

#: The release document's own verification table, and the figure pairs in it:
#: `` `test_spec_truthup` 44 `` is one row of it, and `RF-12` is what a table
#: states that no command regenerates.
VERIFICATION = re.compile(r"^## Verification results\n(.*?)(?=^## )", re.MULTILINE | re.DOTALL)
FIGURE_PAIR = re.compile(r"`(test_[a-z0-9_]+)` (\d+)")

#: The note's 3.11.16 census section, and one row of its table:
#: ``| `test_carrier_figures` | 27 OK | collects and passes | n/a |`` (`RV-5`).
CENSUS_SECTION = re.compile(
    r"^### The [0-9.]+ census\n(.*?)(?=^## )", re.MULTILINE | re.DOTALL
)
#: `F20`: a row's count **and** the verdict word it prints. The row used to read the
#: count alone, so a record that said `FAILED` satisfied it.
CENSUS_ROW = re.compile(
    r"^\| `(test_[a-z0-9_]+)` \| (\d+) (OK|FAILED)[^|]*\|", re.MULTILINE
)

# v2.7.0 deleted the Oracle generator and its tests on purpose. The shipped v2.5.0 records keep
# what they published (`ShippedRecordTests` holds them byte for byte), so the readings below
# skip the modules that were removed and compare the two modules whose count changed with the
# figure the record published. v2.7.1 changed three web modules on purpose (themes, the Ollama
# card and the usage gauges, `R-OG-34` to `R-OG-36`), so the v2.6.0 record keeps the figures it
# published for them and no census row is re-stated. v2.9.6 (OP-3) added the command-line cases
# of the model choice to `test_orchestration_choices`. v2.9.7 added the delivery git-child and
# delivery-state cases to `test_orchestration_delivery` and `test_orchestration_state`
# (R-OG-83, G1/G2 and the review fixes), so the v2.6.0 record keeps the figures it published
# for them and no census row is re-stated.
REMOVED_BY_V270_PREFIX = "test_acpgen_"
PUBLISHED_BEFORE_V270 = {
    "test_orchestration_delivery": 11,
    "test_orchestration_state": 17,
    "test_design_checklist": 52,
    "test_orchestration_choices": 33,
    "test_static_scans": 16,
    "test_web_providers": 34,
    "test_web_themes": 12,
    "test_web_usage": 63,
    "test_orchestration_phase_migration": 20,
    "test_orchestration_task_branch": 34,
    "test_spec_authority": 6,
    "test_spec_truthup": 44,
    "test_web_choices": 7,
}


def removed_on_purpose(module):
    return module.startswith(REMOVED_BY_V270_PREFIX)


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


def census_figures(text=None):
    """The module counts the note's 3.11.16 census table states, as `{module: count}`."""

    text = NOTE_DOCUMENT.read_text(encoding="utf-8") if text is None else text
    section = CENSUS_SECTION.search(text)
    if section is None:
        return {}
    return {
        name: int(count)
        for name, count, _status in CENSUS_ROW.findall(section.group(1))
    }


def census_verdicts(text=None):
    """The verdict word each row of the census table prints, as `{module: word}`.

    `F20`: the count alone is not the claim - the column beside it says the module
    **passed**, and a red module used to satisfy its row.
    """

    text = NOTE_DOCUMENT.read_text(encoding="utf-8") if text is None else text
    section = CENSUS_SECTION.search(text)
    if section is None:
        return {}
    return {
        name: status
        for name, _count, status in CENSUS_ROW.findall(section.group(1))
    }


def census_of(module):
    """The `def test_` definitions `tests/<module>.py` carries, counted without importing it."""

    tree = ast.parse((TESTS_DIR / f"{module}.py").read_text(encoding="utf-8"))
    return sum(
        1
        for node in ast.walk(tree)
        if isinstance(node, ast.FunctionDef) and node.name.startswith("test_")
    )


def collected(module):
    """The tests the runner collects from `module`, counted without running them."""

    return unittest.TestLoader().loadTestsFromNames([f"tests.{module}"]).countTestCases()


class AuthorityFigureTests(unittest.TestCase):
    """The authority's own pair, and the two ranges the amendment moved."""

    def setUp(self):
        self.text = AUTHORITY.read_text(encoding="utf-8")

    def test_the_byte_count_and_line_count_are_the_pin(self):
        data = RELEASE_PAIR.read_bytes()
        sha256, lines = pins.PINS[RELEASE_PAIR.name]
        self.assertEqual(hashlib.sha256(data).hexdigest(), sha256)
        self.assertEqual(len(data.decode("utf-8").splitlines()), lines)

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
        data = RELEASE_PAIR.read_bytes() + b"\n"
        sha256, lines = pins.PINS[RELEASE_PAIR.name]
        self.assertNotEqual(hashlib.sha256(data).hexdigest(), sha256)
        self.assertNotEqual(len(data.decode("utf-8").splitlines()), lines)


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


class ModuleListFigureTests(unittest.TestCase):
    """`S1-48`, `VF-2`, `RS-331`: the authority's own module-list pair, 24 beside 7.

    The amendment states that this module "re-reads the pair" - the twenty-four
    module lines of the list in Part A section 4 and the seven of them that live
    under `orchestration/web/` - and no row of it read either figure, so the
    sentence promised a control that did not exist. Both are re-derived here from
    the committed list, compared with the contract's own literals, and proved
    fail-able against a copy of the text.
    """

    def setUp(self):
        self.text = AUTHORITY.read_text(encoding="utf-8")
        self.lines = MODULE_LINE_RE.findall(self.text)
        self.web = WEB_MODULE_LINE_RE.findall(self.text)

    def test_the_list_carries_the_declared_number_of_modules(self):
        self.assertEqual(len(self.lines), contracts.AUTHORITY_MODULE_COUNT, self.lines)
        self.assertEqual(len(set(self.lines)), len(self.lines), "a module is listed once")

    def test_seven_of_them_are_the_web_surface(self):
        self.assertEqual(len(self.web), contracts.AUTHORITY_WEB_MODULE_COUNT, self.web)
        self.assertEqual(
            len(self.lines) - len(self.web),
            contracts.AUTHORITY_OUTSIDE_MODULE_COUNT,
            "twenty-five outside the web surface plus those seven make the thirty-two",
        )

    def test_the_web_seven_are_the_modules_the_surface_carries(self):
        on_disk = sorted(
            path.relative_to(REPO_ROOT).as_posix()
            for path in (REPO_ROOT / "orchestration" / "web").glob("*.py")
        )
        self.assertTrue(on_disk, "the web surface must carry files before this compares")
        self.assertEqual(sorted(self.web), on_disk)

    def test_a_changed_figure_reddens_the_pair(self):
        # The paired control: one module line removed from a copy of the text
        # lowers both figures, so neither equality is a tautology.
        planted = self.text.replace("orchestration/web/document.py\n", "", 1)
        self.assertNotEqual(planted, self.text, "the plant must change the text")
        self.assertEqual(
            len(MODULE_LINE_RE.findall(planted)), contracts.AUTHORITY_MODULE_COUNT - 1
        )
        self.assertEqual(
            len(WEB_MODULE_LINE_RE.findall(planted)),
            contracts.AUTHORITY_WEB_MODULE_COUNT - 1,
        )


class FindingIdSetTests(unittest.TestCase):
    """`VF-3`, `RS-332`: the register, the note and the release hold one id set.

    `I7`'s own criterion asks the three documents to carry the register's finding
    ids in each direction. The register held `RF-1`…`RF-21`, the note
    `RF-1`…`RF-19` and the release six of them, so the two findings that decided
    `I2a`'s and `I7`'s own status had no row in the documents they block. One
    command now reads all three.

    `F7` (`RD-505`): the three documents are the **v2.5.0** carriers of that review.
    This release's finding ids are `F1`…`F11` of its own review, and they are read
    by `tests/test_release_docs.py` and the register; a v2.6.0 note that had to
    restate `RF-1`…`RF-21` would be publishing another release's review.
    """

    def readings(self):
        """``document -> {RF-n}``, the register first."""
        return {
            path.name: set(FINDING_RE.findall(path.read_text(encoding="utf-8")))
            for path in (V250_REGISTER, V250_NOTE, V250_RELEASE)
        }

    def test_the_register_carries_every_finding_of_the_review(self):
        register = self.readings()[V250_REGISTER.name]
        self.assertEqual(
            sorted(register, key=finding_number),
            [f"RF-{number}" for number in range(1, contracts.REVIEW_FINDINGS + 1)],
            "the register carries RF-1 to RF-21, once each",
        )

    def test_every_document_states_the_register_s_id_set(self):
        register = self.readings()[V250_REGISTER.name]
        for name, found in self.readings().items():
            with self.subTest(document=name):
                self.assertEqual(
                    sorted(found, key=finding_number),
                    sorted(register, key=finding_number),
                    f"{name} states the register's finding ids, both ways",
                )

    def test_a_dropped_row_reddens_the_equality(self):
        # The paired control: the note without its `RF-20` row is one id short,
        # which is exactly the state this class was written for.
        register = self.readings()[V250_REGISTER.name]
        planted = set(FINDING_RE.findall(V250_NOTE.read_text(encoding="utf-8")))
        planted.discard("RF-20")
        self.assertNotEqual(
            sorted(planted, key=finding_number), sorted(register, key=finding_number)
        )
        self.assertNotIn("RF-20", planted)


class GateFigureTests(unittest.TestCase):
    """`RV-3`, `TN-3`: the two documents' own discover figure regenerates here.

    `I7`'s cell asks every figure row to be regenerated by its named command, and
    :class:`ReleaseDocumentFigureTests` could only read backticked
    ``test_<module> <n>`` pairs: the `Ran 1941` of the note and of the release
    record - the figure the whole release is judged by - was regenerated by no
    row, so lowering it in both documents left the suite green. A document may
    state this release's ladder, the floor and the census; the highest figure it
    states must be the floor the tree carries.
    """

    #: The gate's report, as a document states it: `Ran 1941`.
    DISCOVER_FIGURE = re.compile(r"\bRan (\d{4})\b")

    def readings(self):
        """``document name -> the sorted four-figure readings it states``."""

        return {
            path.name: sorted(
                {int(count) for count in self.DISCOVER_FIGURE.findall(read(path))}
            )
            for path in (NOTE_DOCUMENT, RELEASE_DOCUMENT)
        }

    def test_both_documents_state_the_gate_figure(self):
        for name, found in self.readings().items():
            with self.subTest(document=name):
                self.assertTrue(found, f"{name} must state the figure the gate printed")

    def test_every_figure_a_document_states_is_one_this_release_recorded(self):
        allowed = set(contracts.SUITE_HISTORY) | {contracts.SUITE_FLOOR, contracts.SUITE_CENSUS}
        for name, found in self.readings().items():
            with self.subTest(document=name):
                self.assertEqual(
                    [reading for reading in found if reading not in allowed],
                    [],
                    f"{name} states a reading no landing of this release records",
                )

    def test_the_current_figure_of_both_documents_is_the_floor(self):
        for name, found in self.readings().items():
            with self.subTest(document=name):
                self.assertEqual(
                    max(found),
                    contracts.SUITE_FLOOR,
                    f"{name}'s highest reading is the floor the tree asserts",
                )

    def test_a_lowered_gate_figure_reddens_both_rows(self):
        # The paired control: the review's own plant - `Ran 1941` becomes
        # `Ran 1930` in the note and in the release record - lowers each
        # document's highest reading below the floor.
        for path in (NOTE_DOCUMENT, RELEASE_DOCUMENT):
            with self.subTest(document=path.name):
                text = read(path)
                self.assertIn(f"Ran {contracts.SUITE_FLOOR}", text)
                planted = text.replace(f"Ran {contracts.SUITE_FLOOR}", "Ran 1930")
                self.assertNotEqual(planted, text, "the plant must change the document")
                found = {int(count) for count in self.DISCOVER_FIGURE.findall(planted)}
                self.assertNotEqual(max(found), contracts.SUITE_FLOOR)


def floor_declarations():
    """``(assignment, assertion)``: the floor's two declarations, read from the module."""

    lines = read(FLOOR_MODULE).splitlines()
    assignment = next(line.strip() for line in lines if line.strip().startswith("FLOOR = "))
    assertion = next(
        line.strip() for line in lines if line.strip().startswith("self.assertEqual(FLOOR, ")
    )
    return assignment, assertion


class FloorCitationTests(unittest.TestCase):
    """`RV-9`: the floor is cited by its declarations, not by a line number.

    Both documents cited the floor as `:54` and `:84`, and the same landing's two
    rewritten docstring paragraphs moved those declarations to `:57` and `:87`:
    `:54` had become `GATE_INTERPRETER = "3.14"`. A citation is a figure like any
    other, so it is regenerated here from the module that carries it, and the
    expected text is that module's own declaration - never the document's.
    """

    def test_both_documents_quote_the_floor_s_declarations(self):
        assignment, assertion = floor_declarations()
        number = f"self.assertEqual(FLOOR, {contracts.SUITE_FLOOR},"
        self.assertIn(number, assertion, "the module states the floor in that assertion")
        for path in (NOTE_DOCUMENT, RELEASE_DOCUMENT):
            body = read(path)
            with self.subTest(document=path.name):
                self.assertIn(assignment, body, f"{path.name} must quote the assignment")
                self.assertIn(number, body, f"{path.name} must quote the assertion")

    def test_a_stale_floor_quote_reddens_the_row(self):
        # The paired control: `RV-6`'s own stale quote, `FLOOR = 1953`, and a floor
        # the tree no longer asserts. Both fail the comparison above on that
        # document alone.
        assignment, _ = floor_declarations()
        text = read(NOTE_DOCUMENT)
        self.assertIn(assignment, text, "the shipped row must be the one planted")
        planted = text.replace(assignment, "FLOOR = 1953")
        self.assertNotEqual(planted, text, "the plant must change the document")
        self.assertNotIn(assignment, planted)
        number = f"self.assertEqual(FLOOR, {contracts.SUITE_FLOOR},"
        stale = text.replace(number, "self.assertEqual(FLOOR, 1953,")
        self.assertNotEqual(stale, text, "the plant must change the document")
        self.assertNotIn(number, stale, "the comparison above reddens on the planted floor")


class CitationAnchorTests(unittest.TestCase):
    """`RS-361`: every line anchor a document cites resolves in the module it names.

    `RV-7`, `RV-8` and `RV-9` are one class - a document stating a figure, a commit
    or a line that its own artefact contradicts - returned in four consecutive
    rounds. This row reads the other half of that class: a `tests/x.py:1108`
    anchor that a later landing moves out of the module it names. What it reads is
    the anchor's existence, not its meaning: `:54` existed and held the wrong
    declaration, which is why the floor's own two sites are held to their
    declarations by :class:`FloorCitationTests` as well.
    """

    #: A line anchor a document states for a named module: `server.py:767`,
    #: `tests/test_web_service.py:1108-1111`.
    ANCHOR = re.compile(r"\b([\w/]+\.py):(\d+)(?:-(\d+))?")

    #: The documents whose anchors this row resolves.
    DOCUMENTS = (NOTE_DOCUMENT, RELEASE_DOCUMENT, REGISTER, V250_NOTE,
                 V250_RELEASE, V250_REGISTER, CHANGELOG)

    #: Where a bare module name is looked up, in this order, so a name carried by
    #: two directories resolves the same way on every run.
    BASES = (REPO_ROOT, TESTS_DIR, TESTS_DIR / "support", REPO_ROOT / "orchestration",
             REPO_ROOT / "orchestration" / "web", REPO_ROOT / "spec")

    def resolve(self, name):
        """The file a document's anchor names, or ``None``."""

        for base in self.BASES:
            candidate = base / name
            if candidate.is_file():
                return candidate
        found = sorted(REPO_ROOT.rglob(name))
        return found[0] if found else None

    def anchors(self):
        """``[(document, name, first, last)]`` over the four documents."""

        found = []
        for path in self.DOCUMENTS:
            for match in self.ANCHOR.finditer(read(path)):
                name, first, last = match.group(1), int(match.group(2)), match.group(3)
                found.append((path.name, name, first, int(last) if last else first))
        return found

    def test_every_anchor_a_document_cites_is_a_line_its_module_carries(self):
        anchors = self.anchors()
        self.assertGreaterEqual(len(anchors), 40, "the documents must be read first")
        for document, name, first, last in anchors:
            with self.subTest(document=document, anchor=f"{name}:{first}"):
                path = self.resolve(name)
                self.assertIsNotNone(path, f"{document} cites {name}, which this tree lacks")
                lines = len(read(path).splitlines())
                self.assertLessEqual(first, lines, f"{document} cites {name}:{first}, past its end")
                self.assertLessEqual(last, lines, f"{document} cites {name}:{last}, past its end")
                self.assertLessEqual(first, last, f"{document} cites {name}:{first}-{last} backwards")

    def test_each_document_cites_at_least_one_anchor(self):
        """`F20`: the sweep is per document, so a carrier with no anchor reddens.

        The aggregate row only counted anchors over seven documents together, and
        the two `v2.6.0` carriers carried none at all: a stale anchor there could
        not exist because no anchor there existed. Each document now states at
        least one, and the plant strips the note's anchors to redden exactly that.
        """

        by_document = {}
        for document, name, first, _last in self.anchors():
            by_document.setdefault(document, set()).add(f"{name}:{first}")
        for path in self.DOCUMENTS:
            with self.subTest(document=path.name):
                self.assertIn(path.name, by_document,
                              f"{path.name} cites no path:line anchor")
        text = read(NOTE_DOCUMENT)
        stripped = self.ANCHOR.sub("a module", text)
        self.assertNotEqual(stripped, text, "the plant must change the document")
        self.assertEqual(self.ANCHOR.findall(stripped), [],
                         "with no anchor left, the note's own row reddens")

    def test_a_stale_anchor_reddens_the_row(self):
        # The paired control: the note's live anchor in `tests/test_web_service.py`
        # moved past the end of that module reddens this row, and so does a module
        # name the tree does not carry.
        text = read(V250_NOTE)
        self.assertIn("tests/test_web_service.py:1108-1111", text)
        planted = text.replace(
            "tests/test_web_service.py:1108-1111", "tests/test_web_service.py:11088", 1
        )
        self.assertNotEqual(planted, text, "the plant must change the document")
        lines = len(read(TESTS_DIR / "test_web_service.py").splitlines())
        moved = [
            int(one.group(2))
            for one in self.ANCHOR.finditer(planted)
            if one.group(1).endswith("web_service.py")
        ]
        self.assertIn(11088, moved)
        self.assertEqual([anchor for anchor in moved if anchor > lines], [11088])
        self.assertIsNone(self.resolve("test_web_service_gone.py"))


class UsageFormTableTests(unittest.TestCase):
    """`F20`: the note's seven-row usage table is regenerated from the tables.

    The note and the release publish "the form that worked" per provider - a figure
    no row reproduced, so a provider added, renamed or re-pointed left it standing.
    One row per card, in the card order, and each row's own cells are compared with
    the command, the data file and the load-time admission this tree declares.
    """

    HEADING = "## The three usage forms, measured per provider"
    ROW = re.compile(r"^\| ([^|]+) \| ([^|]+) \| ([^|]+) \| ([^|]+) \| ([^|]+) \| ([^|]+) \|$",
                     re.MULTILINE)

    def rows(self, text=None):
        """``[[six cells]]`` for the seven data rows of the table, in the card order."""

        text = NOTE_DOCUMENT.read_text(encoding="utf-8") if text is None else text
        start = text.find(self.HEADING)
        self.assertNotEqual(start, -1, "the note must carry the table's own section")
        body = text[start:].split("\n## ", 1)[0]
        found = [cell for cell in self.ROW.findall(body)]
        return [
            list(cells) for cells in found
            if cells[0].strip().lower() != "provider"
            and not all(set(cell.strip()) <= {"-", ":"} for cell in cells)
        ]

    def test_the_table_carries_one_row_per_card_in_the_card_order(self):
        rows = self.rows()
        self.assertEqual(len(rows), len(bridge.PROVIDERS), "one row per card")
        for row, slug in zip(rows, bridge.PROVIDERS):
            with self.subTest(provider=slug):
                command = bridge.PROVIDER_STATUS_COMMANDS[slug]
                data = bridge.PROVIDER_DATA_FILES[slug]
                self.assertIn(command[0], row[2], "the executable the row names")
                self.assertIn(command[-1], row[2], "the operand the row names")
                self.assertIn(data, row[3], "the data file the row names")
                self.assertIn("declined at load", row[4],
                              "`S1-50`: source 3 is declined on a page load")

    def test_a_reordered_row_reddens_the_table(self):
        """The paired control: the order is the card order, not any order."""

        text = NOTE_DOCUMENT.read_text(encoding="utf-8")
        rows = self.rows(text)
        first = "| " + " | ".join(rows[0]) + " |"
        second = "| " + " | ".join(rows[1]) + " |"
        planted = text.replace(first, "\u0000", 1).replace(second, first, 1).replace(
            "\u0000", second, 1
        )
        self.assertNotEqual(planted, text)
        swapped = self.rows(planted)
        self.assertEqual(swapped[0], rows[1], "the plant moved the first two rows")
        self.assertNotEqual(swapped[0][2], rows[0][2])
        self.assertNotEqual(
            bridge.PROVIDER_STATUS_COMMANDS[bridge.PROVIDERS[0]][0],
            rows[1][2].split("`")[1] if "`" in rows[1][2] else rows[1][2],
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

        for name, text in (
            ("spec/orchestrator_gui.md", self.english),
            ("spec/orchestrator_gui.fr.md", self.french),
        ):
            with self.subTest(file=name):
                row = [line for line in text.splitlines() if line.startswith("| `v2.5.0`")]
                self.assertEqual(len(row), 1, "one version row per file")
                self.assertIn("`S1-42`", row[0])
                self.assertIn("`S1-48`", row[0])
                current = [line for line in text.splitlines() if line.startswith("| `v2.9.3`")]
                self.assertEqual(len(current), 1, "one row for the current release")
                # `S1-65` is the item of v2.9.3; `S1-66` records later releases and
                # amends nothing in this row.
                self.assertIn("`S1-65`", current[0])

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
                if module in PUBLISHED_BEFORE_V270:
                    self.assertEqual(stated, PUBLISHED_BEFORE_V270[module])
                    continue
                self.assertEqual(
                    collected(module), stated, f"{RELEASE_DOCUMENT.name} states {stated}"
                )

    def test_a_changed_digit_in_the_release_document_reddens_the_row(self):
        # The paired control: the shipped 44 becomes the review's 45 and the
        # comparison above fails on that one module alone.
        text = RELEASE_DOCUMENT.read_text(encoding="utf-8")
        self.assertIn("`test_spec_truthup` 44", text)
        wrong = collected("test_spec_truthup") + 1
        planted = text.replace("`test_spec_truthup` 44", f"`test_spec_truthup` {wrong}", 1)
        self.assertNotEqual(planted, text, "the plant must change the text")
        figures = release_figures(planted)
        self.assertEqual(figures["test_spec_truthup"], wrong)
        self.assertNotEqual(collected("test_spec_truthup"), figures["test_spec_truthup"])

    def test_the_document_states_no_module_this_tree_does_not_collect(self):
        for module in sorted(release_figures()):
            if removed_on_purpose(module):
                continue
            with self.subTest(module=module):
                self.assertTrue(
                    (TESTS_DIR / f"{module}.py").is_file(), "a figure for a module that is gone"
                )


class CensusTableFigureTests(unittest.TestCase):
    """`RV-5`, `RS-354`: every count of the note's census table is its module's own.

    The note stated four 3.11.16 readings the landing below it had already
    invalidated - `test_carrier_figures` 23 where the module carries 27,
    `test_design_asbuilt` 28 where it carries 31, `test_design_checklist` 49 where
    it carries 52, `test_web_providers` 32 where it carries 34 - and no row read
    that table at all: :class:`ReleaseDocumentFigureTests` reads the release
    record, and its `FIGURE_PAIR` needs a space after the backticked module name,
    so `` | `test_x` | 23 OK | `` could not match. The expected value here is the
    module's own `def test_` census, never the table it is compared with.
    """

    def test_every_count_the_census_table_states_is_its_module_s_census(self):
        figures = census_figures()
        self.assertGreaterEqual(
            len(figures), 40, "the table must be read before its counts are compared"
        )
        verdicts = census_verdicts()
        self.assertEqual(sorted(verdicts), sorted(figures), "one verdict per row")
        for module, stated in sorted(figures.items()):
            if removed_on_purpose(module):
                continue
            with self.subTest(module=module):
                self.assertTrue(
                    (TESTS_DIR / f"{module}.py").is_file(),
                    "a count for a module this tree does not carry",
                )
                self.assertGreater(stated, 0)
                if module in PUBLISHED_BEFORE_V270:
                    self.assertEqual(stated, PUBLISHED_BEFORE_V270[module])
                    self.assertNotEqual(census_of(module), stated, "the module changed on purpose")
                    self.assertEqual(verdicts[module], "OK")
                    continue
                self.assertEqual(
                    census_of(module), stated, f"the census table states {stated}"
                )
                self.assertEqual(
                    collected(module), stated,
                    "the runner collects the number the row states",
                )
                self.assertEqual(
                    verdicts[module], "OK",
                    "`F20`: the row prints the verdict, and a red module cannot",
                )

    def test_a_changed_census_digit_reddens_the_row(self):
        # The paired control: the tester's `999 OK` plant on the two rows it
        # named (`RV-5`), rebuilt on the shipped text, reddens exactly those rows.
        text = NOTE_DOCUMENT.read_text(encoding="utf-8")
        planted = text
        for module in ("test_carrier_figures", "test_web_providers"):
            with self.subTest(module=module):
                stated = census_figures(text)[module]
                old = f"| `{module}` | {stated} OK |"
                self.assertIn(old, planted, "the shipped row must be the one planted")
                planted = planted.replace(old, f"| `{module}` | 999 OK |", 1)
        figures = census_figures(planted)
        for module in ("test_carrier_figures", "test_web_providers"):
            with self.subTest(module=module):
                self.assertEqual(figures[module], 999)
                self.assertNotEqual(census_of(module), figures[module])

    def test_a_changed_verdict_word_reddens_the_row(self):
        """`F20`: the verdict column is read too, so `FAILED` cannot pass as `OK`."""

        text = NOTE_DOCUMENT.read_text(encoding="utf-8")
        module = "test_web_providers"
        stated = census_figures(text)[module]
        old = f"| `{module}` | {stated} OK |"
        self.assertIn(old, text)
        planted = text.replace(old, f"| `{module}` | {stated} FAILED |", 1)
        self.assertEqual(census_verdicts(planted)[module], "FAILED")
        self.assertEqual(census_verdicts(text)[module], "OK")
        self.assertEqual(census_figures(planted)[module], stated,
                         "the count is unchanged: only the verdict moved")


class AnchorCountTests(unittest.TestCase):
    """`F22` limb (d): the four anchor counts are regenerated, not restated.

    The register certified the anchor work with `45` / `8` / `15` / `15` while the
    suite's own pattern measured `29` / `8` / `17` / `13` - three of four wrong in
    the table that certifies the others. A corrected literal would drift on the
    next carrier edit, so the register's row is compared with the documents
    themselves, and the plant is a register stating a count they do not carry.
    """

    def counts(self):
        """``[note, release, changelog, register]`` as the documents measure them."""

        return [len(ANCHOR_COUNT_RE.findall(read(path))) for path in ANCHOR_DOCUMENTS]

    def stated(self, text=None):
        """The four counts the register's own row states, or ``None``."""

        match = REGISTER_ANCHOR_ROW.search(
            read(REGISTER) if text is None else text
        )
        return [int(group) for group in match.groups()] if match else None

    def test_the_register_states_the_counts_the_documents_measure(self):
        counts = self.counts()
        for index, count in enumerate(counts):
            with self.subTest(document=ANCHOR_DOCUMENTS[index].name):
                self.assertGreaterEqual(
                    count, ANCHOR_FLOOR,
                    f"{ANCHOR_DOCUMENTS[index].name} states too few anchors to certify",
                )
        self.assertEqual(self.stated(), counts,
                         "the register's anchor row is not the documents' own count")

    def test_a_planted_count_reddens_the_row(self):
        text = read(REGISTER)
        counts = self.counts()
        planted = REGISTER_ANCHOR_ROW.sub(
            "the note {0} `path:line` anchors, the release document {1}, "
            "`CHANGELOG` {2}, this register {3}".format(
                counts[0] - 16, counts[1], counts[2], counts[3]
            ),
            text,
            count=1,
        )
        self.assertNotEqual(planted, text, "the plant changed the register")
        self.assertNotEqual(self.stated(planted), counts,
                            "a register stating another count passes")


class AttributionTests(unittest.TestCase):
    """`F19`: a carrier attributes a clause to the module that carries its row.

    The second attempt's carriers said `test_orchestration_delivery` "passes
    standalone" - it fails as a bare module - and attributed `R-OG-20.7` to
    `test_web_choices`, which carries no role row. Both sentences were corrected in
    the carriers, and no row read them back: restoring either left the suite green.
    These rows read the attribution the way the census reads a control count.
    """

    #: The modules whose rows close `R-OG-20.7`, and the class of each.
    ROLE_ROW_MODULES = ("test_orchestration_choices", "test_web_launch")
    ROLE_ROW_CLASSES = ("RoleChoiceTests", "RoleSectionTests")

    #: The phrase a carrier may use only of the package-name invocation.
    STANDALONE_PHRASE = "passes standalone"

    def census_row(self, module, text=None):
        """The note's census row for ``module``, or ``\"\"``."""

        pattern = re.compile(r"^\| `" + re.escape(module) + r"` \|.*$", re.MULTILINE)
        match = pattern.search(
            read(NOTE_DOCUMENT) if text is None else text
        )
        return match.group(0) if match else ""

    def attributed_modules(self, clause):
        """The modules a clause **attributes** `R-OG-20.7` to, one per mention.

        Two shapes state an attribution, and only these two are read (`F26`):

        * a module followed by a parenthesised clause list that holds the id - the
          release document's "`test_web_launch` (`R-OG-20.5`, `R-OG-20.7`, …)";
          a list without the id attributes other clauses, as
          "`test_web_controls` (`R-OG-22.1`, `22.4`)" does;
        * a module named **after** the id - "attributes `R-OG-20.7` to
          `tests/test_orchestration_choices.py`", or the corrected "… are the
          `RoleChoiceTests` of `test_orchestration_choices` … never
          `test_web_choices`". A module the clause names before the id is another
          subject, which is the row that describes this very defect.

        A mention a negation governs - "never `test_web_choices`", "rather than to
        it" - is not an attribution, and the entries are per occurrence, so a
        sentence that denies one mention and makes another cannot hide the second.
        """

        found = []
        first_id = clause.find("R-OG-20.7")
        for match in MODULE_MENTION.finditer(clause):
            listed = CLAUSE_LIST.match(clause[match.end():])
            if listed is not None:
                if "R-OG-20.7" in listed.group(1):
                    found.append(match.group(1))
                continue
            if match.start() < first_id:
                continue
            head = " ".join(EMPHASIS.sub(" ", clause[:match.start()]).split())
            if NEGATION.search(head.rstrip(",;: ")):
                continue
            found.append(match.group(1))
        return found

    def misleading(self, text):
        """The clauses that attribute `R-OG-20.7` to a module with no role row.

        Judged per clause, not per line (`F26`): the corrected sentence and the
        second attempt's defect share one line, so a scan for the word "never"
        anywhere on that line passed under the defect it certifies. Inside a clause
        the clause id and each module it names are read together, and only a module
        the clause itself denies is exempt. Line breaks are joined first, so a
        wrapped sentence is judged whole (`RS-493`).
        """

        found = []
        for clause in CLAUSE_SPLIT.split(" ".join(text.split())):
            if "R-OG-20.7" not in clause:
                continue
            if any(
                module not in self.ROLE_ROW_MODULES
                for module in self.attributed_modules(clause)
            ):
                found.append(clause.strip())
        return found

    def test_the_delivery_module_s_row_states_the_invocation_that_passes(self):
        row = self.census_row("test_orchestration_delivery")
        self.assertIn("python3 -m unittest tests.test_orchestration_delivery", row)
        self.assertNotIn(self.STANDALONE_PHRASE, row,
                         "that invocation is what does not pass")
        planted = row.replace(
            "python3 -m unittest tests.test_orchestration_delivery",
            self.STANDALONE_PHRASE,
        )
        self.assertNotEqual(planted, self.census_row("test_orchestration_delivery"))
        self.assertIn(self.STANDALONE_PHRASE, planted,
                      "the plant restores the sentence no carrier may state")

    def test_no_carrier_attributes_a_role_row_to_a_module_without_one(self):
        for path in (NOTE_DOCUMENT, RELEASE_DOCUMENT, CHANGELOG):
            with self.subTest(document=path.name):
                text = read(path)
                self.assertEqual(self.misleading(text), [],
                                 f"{path.name} attributes a role row there")
                for name in self.ROLE_ROW_MODULES:
                    self.assertIn(name, text, f"{path.name} names no role-row module")
        release = read(RELEASE_DOCUMENT)
        for name in self.ROLE_ROW_CLASSES:
            self.assertIn(name, release, f"the release names no {name}")

    def test_a_planted_attribution_reddens_the_scan(self):
        """`F26`: the historical defect, planted **with** its denial intact.

        The second attempt attributed `R-OG-20.7` to `test_web_choices`. The first
        row built for it planted that attribution by *breaking* the sentence's
        trailing "never" clause, which was the one shape a line scan could catch;
        the shape the defect actually took kept the clause. This row plants it
        that way, on both documents that state the correction.
        """

        plants = {
            RELEASE_DOCUMENT: (
                "the `RoleChoiceTests` of `test_orchestration_choices`",
                "the `RoleChoiceTests` of `test_web_choices`",
            ),
            NOTE_DOCUMENT: (
                "`tests/test_orchestration_choices.py` and",
                "`tests/test_web_choices.py` and",
            ),
        }
        for path, (correct, defect) in plants.items():
            with self.subTest(document=path.name):
                text = read(path)
                planted = text.replace(correct, defect, 1)
                self.assertNotEqual(planted, text, "the plant must change the document")
                self.assertEqual(self.misleading(text), [],
                                 "the shipped document must be the one that passes")
                self.assertTrue(
                    self.misleading(planted),
                    f"{path.name}: an attribution beside a denial passes",
                )


def tally_of(pattern, text, words=False):
    """The four outcomes ``pattern`` states in ``text``, or ``None``.

    The text is joined first: the release document wraps its sentence across three
    lines, and a figure a row cannot read is a figure no row regenerates. The
    predicate takes text rather than a path, so a plant hands it planted text and
    the row that certifies the figure is the row the plant drives (`F25`).
    """

    match = pattern.search(" ".join(text.split()))
    if match is None:
        return None
    values = []
    for group in match.groups():
        if words:
            if group not in NUMBER_WORDS:
                return None
            values.append(NUMBER_WORDS[group])
        else:
            values.append(int(group))
    return tuple(values)


class DecisionTallyTests(unittest.TestCase):
    """`F25`: one tally of the operator's decisions, in the three carriers stating it.

    The register's `RD-552` restated the approved plan's `W10` figure - "5 applied
    / 3 recorded" - as though it described the delivered note, while the note and
    the release document both classify the operator's eight decisions as one
    applied, three carried, three recorded with an owner and one not applicable.
    Three carriers, two figures, and no row read them: this row does, per outcome
    and in the order the note states them, so a cell restating another document's
    promise reddens instead of standing beside it.
    """

    def test_the_three_carriers_state_one_tally(self):
        note = tally_of(NOTE_TALLY, read(NOTE_DOCUMENT))
        release = tally_of(RELEASE_TALLY, read(RELEASE_DOCUMENT), words=True)
        register = tally_of(REGISTER_TALLY, read(REGISTER))
        self.assertIsNotNone(note, "the note states its tally in the one shape")
        self.assertIsNotNone(release, "the release document states the same tally")
        self.assertIsNotNone(register, "the register restates that tally")
        self.assertEqual(note, release, "the note and the release document disagree")
        self.assertEqual(note, register, "the register contradicts both carriers")
        self.assertEqual(sum(note), 8, "all eight decisions carry one outcome")

    def test_a_register_restating_another_figure_reddens_the_row(self):
        note = tally_of(NOTE_TALLY, read(NOTE_DOCUMENT))
        text = read(REGISTER)
        planted = REGISTER_TALLY.sub(
            "the note tallies the operator's eight decisions "
            "**5 applied, 3 carried, 0 recorded, 0 not applicable**",
            text,
            count=1,
        )
        self.assertNotEqual(planted, text, "the plant must change the register")
        self.assertNotEqual(
            tally_of(REGISTER_TALLY, planted), note,
            "the plan's figure passes as the note's own",
        )
        # And the note's own figure moved: the comparison is read, not restated.
        moved = read(NOTE_DOCUMENT).replace("That is **1 applied", "That is **2 applied", 1)
        self.assertNotEqual(tally_of(NOTE_TALLY, moved), note,
                            "a note stating another tally passes")


#: A carrier's sentence stating what one runner command collects (`F27`): the
#: `Ran N` a live carrier prints for a named module list, which the as-built record
#: regenerates and no carrier was read against.
RUNNER_FIGURE = re.compile(
    r"`Ran (\d+)`\s+for\s+`?python3 -m unittest "
    r"((?:tests\.[a-z0-9_]+)(?:\s+tests\.[a-z0-9_]+)*)"
)


class RecordedRunnerFigureTests(unittest.TestCase):
    """`F27`: a carrier printing the record's runner count prints the record's own.

    The note and `CHANGELOG` printed `Ran 74` for
    `python3 -m unittest tests.test_web_launch tests.test_web_controls` while the
    runner collected 75: the as-built record had been regenerated by
    :class:`tests.test_design_asbuilt.FigureClaimTests` and the carriers quoting it
    were read by no row - `F19`'s class again, in the attempt that closed it. This
    row reads every `Ran N` a live carrier prints for a named module list and
    compares it with what the runner collects, so the figure cannot drift from its
    artefact. The register is not one of the documents read: it states each
    attempt's own reading, scoped to the revision it was taken at.
    """

    def stated(self, text):
        """``[(count, modules)]`` for every runner figure ``text`` prints."""

        return [
            (int(count), tuple(name.split(".")[-1] for name in modules.split()))
            for count, modules in RUNNER_FIGURE.findall(" ".join(text.split()))
        ]

    def test_every_runner_figure_a_carrier_prints_is_what_the_runner_collects(self):
        found = 0
        for path in (NOTE_DOCUMENT, RELEASE_DOCUMENT, CHANGELOG):
            for count, modules in self.stated(read(path)):
                found += 1
                with self.subTest(document=path.name, modules=modules):
                    self.assertEqual(count, sum(collected(name) for name in modules),
                                     f"{path.name} states {count} for {modules}")
        self.assertGreaterEqual(found, 2, "the carriers must state a figure first")

    def test_a_carrier_stating_the_old_count_reddens_the_row(self):
        text = read(NOTE_DOCUMENT)
        planted = text.replace("`Ran 83`", "`Ran 74`", 1)
        self.assertNotEqual(planted, text, "the plant must change the note")
        shipped = self.stated(text)
        old = self.stated(planted)
        self.assertEqual(len(old), len(shipped), "the plant moved no other figure")
        self.assertNotEqual(old, shipped, "the old figure passes as the record's own")
        self.assertNotEqual(
            old[0][0], sum(collected(name) for name in old[0][1]),
            "the row compares the planted count with the runner too",
        )


class ShippedRecordTests(unittest.TestCase):
    """`F7`: a shipped release record keeps the figures it was published with.

    `W10` of the first attempt rewrote the `v2.5.0` task note and release record
    with this run's counts - `test_web_launch` 30, `test_orchestration_questions`
    45, `test_web_hygiene` 48, `test_web_routes` 34, `test_web_usage` 51,
    `test_orchestration_choices` 31 - figures never true of `v2.5.0`. The two files
    are restored and read back from the commit this branch forked from, so a later
    landing cannot restate them again (`RD-505`).
    """

    #: The implementation base of v2.6.0: the state both documents were published in.
    BASE = "c9d96be"

    def blob(self, path):
        """The committed text of ``path`` at :data:`BASE`, or ``None``."""

        try:
            result = subprocess.run(
                ["git", "show", f"{self.BASE}:{path}"],
                cwd=str(REPO_ROOT), capture_output=True, timeout=60,
            )
        except (OSError, subprocess.SubprocessError):
            return None
        if result.returncode != 0:
            return None
        return result.stdout.decode("utf-8", "replace")

    def test_both_v2_5_0_documents_are_the_ones_that_were_published(self):
        for path in ("docs/tasks/orchestrator-gui-v2.5.0.md", "docs/releases/v2.5.0.md"):
            committed = self.blob(path)
            if committed is None:
                self.skipTest("this checkout carries no git history to compare with")
            with self.subTest(path=path):
                self.assertEqual(read(REPO_ROOT / path), committed,
                                 f"{path} is a shipped record and does not move")

    def test_this_release_s_counts_are_not_in_the_shipped_record(self):
        shipped = read(V250_NOTE) + read(V250_RELEASE)
        for figure in ("`test_web_launch` 30", "`test_web_launch` 41",
                       "`test_web_controls` 19", "`test_web_provider_verbs` 18"):
            with self.subTest(figure=figure):
                self.assertNotIn(figure, shipped,
                                 "this release's counts belong in its own carriers")

    def test_a_planted_count_reddens_the_restoration(self):
        # The paired control: the shipped row with this run's number in it is
        # exactly what `W10` wrote, and it fails the equality above.
        committed = self.blob("docs/tasks/orchestrator-gui-v2.5.0.md")
        if committed is None:
            self.skipTest("this checkout carries no git history to compare with")
        planted = committed.replace("| `test_web_launch` | 17 OK |",
                                    "| `test_web_launch` | 30 OK |", 1)
        self.assertNotEqual(planted, committed, "the plant must change the text")
        self.assertNotEqual(read(V250_NOTE), planted)
