"""The release authority's content and identifier assignment: one closed label set.

``T1b-1`` is the landing that makes the authority's text true where it was
measurable instead of merely asserted. It does four kinds of work, and each has
its own check below:

* **one closed label set** (``C1``): the eleven labels of section 5.2, exactly one
  shape per label, the malformed stderr token reconciled with section 16.10, the
  ``-`` rule for an absent field, the ``--:--:--`` rule for a missing timestamp,
  the ``RAW`` label defined, and the superseded two-argument tool shape quoted
  exactly once in the whole file - in the clause that withdraws it;
* **one identifier per normative block** (``C2``): the renderer is ``v1.15`` and
  section 16.12 keeps its own token, so the token that names the renderer before
  this landing survives on a declared set of lines and no others;
* **requirement IDs, one RFC 2119 keyword and one acceptance check inside every
  amended block** (``C3``, ``C10``), with the document-wide retrofit recorded out
  of scope in Part A section 2;
* **the redaction invariant and its two closed sets** (``C4``), stated once so
  this module can read the nine key names out of the authority and compare them
  with the code's own constant;
* **the Part C pointer and the translated component spec** (``C6``), the
  citation sweep (``C7``), and the increment register with the corrected
  ``tests/`` sentence (``C8``).

Every check is a predicate over a file's text, so a planted-violation control can
mutate a temporary copy and require the same predicate to turn red. A check that
cannot redden is not a check.
"""

import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

from orchestration import delivery, transcripts  # noqa: E402

SPEC_DIR = REPO_ROOT / "old_spec"
AUTHORITY = SPEC_DIR / "acpgen_and_monitor.spec"
MONITORING = SPEC_DIR / "monitoring.spec"

# The commit the byte-identity record and the tracked-tree numeral are pinned to:
# the parent of the commit that carries the record (spec Part A, `S1-20`).
PINNED_COMMIT = "fed055d"

# RFC 2119 keywords, longest alternative first so "SHALL NOT" counts once.
KEYWORD_RE = re.compile(r"MUST NOT|SHALL NOT|SHOULD NOT|MUST|SHALL|SHOULD|MAY\b")
REQUIREMENT_RE = re.compile(r"^\*\*(R-A-\d\d) \(", re.MULTILINE)
CHECK_MARKER = "*Check:*"
# The `S1` item markers of Part A's amendment record: a numbered list item that
# opens with the identifier. `R-A-10`'s check names these markers and no longer
# claims a decision token per item (that obligation is registered unmet).
S1_MARKER_RE = re.compile(r"^\d+\. \*\*(S1-\d\d) ", re.MULTILINE)

# The closed label set of section 5.2 `R-A-01`, extracted from the table's first
# column. Written here as the expectation, never as a second live statement: the
# comparison is what makes the authority's list the norm.
EXPECTED_LABELS = (
    "PROMPT",
    "AGENT",
    "THOUGHT",
    "TOOL",
    "PERMISSION",
    "USAGE",
    "STATUS",
    "UPDATE",
    "ERROR",
    "WARN",
    "RAW",
)

# The heading that opens the web component, the last part of the authority.
PART_D = "## Part D — The orchestrator web component"

# The four words the Part C pointer must not use (plan C6).
PART_C_FORBIDDEN = ("removed", "legacy", "superseded", "informational")

# The blocks this landing amends, each anchored by the heading that opens it, and
# the number of requirements it must carry. `T1b-1` writes the requirements; the
# ownership table of the plan is what fixes the list.
AMENDED_BLOCKS = (
    ("### 5.2 Explorer command", 1),
    ("### 16.8 Live tail of the selected transcript", 2),
    ("### 16.12 Version embedding", 1),
    ("## 13. Increments", 1),
    ("## 12. Tests (offline, synthetic fixtures only)", 1),
    ("## 15. References", 1),
    ("## Part C — Programme monitoring", 1),
    ("## v2.3.0 amendments (S1)", 1),
    # Added by `T1b-1a`, which owns Part B section 7's select text: the block
    # gains one requirement id, one keyword and one acceptance check.
    ("## 7. Table selection (`select`)", 1),
    # Added by the `v1.17` declaration: the run entry phase, its provenance and
    # the migration contract, and the two accepted risks (`R-A-12`..`R-A-14`).
    ("### 11.2 Run entry phase (v1.17 — normative)", 3),
    # Added by the v2.3.0 release cut (`L2`): the post-implementation
    # recommendation register of §11.3 and its one keyed requirement `R-A-15`.
    ("### 11.3 Post-implementation recommendation register (normative)", 1),
    # Added by the orchestrator-GUI re-entry landing (`I2a`): the console's
    # questions, its mask and its writer identity. Ten ids since the remediation
    # plan's act A (`S1-27`) mints `R-A-39`..`R-A-41` here. The count is a
    # non-vacuity condition, never a red: an absent block raises on the heading
    # lookup first.
    ("### 11.5 Console questions, masking and writer identity (normative)", 10),
    # Added by the same landing's second write (`I7`): the end-of-run
    # documentation `AGENTS.md` owes - the flow, the eleven profiles and the
    # console - four ids. The heading is Part A's, and the lookup takes the
    # first match in the file, so Part B's `## 20` is never read here.
    ("## 20. The ACP flow, the eleven profiles and the console", 4),
    # Added by the remediation plan's act A (`S1-27`): Part A's security review
    # record and the release gate, five ids. The heading sits in Part A, before
    # `## Part B`, so the part letter the pin declares is `A`.
    ("## 21. Security review record and the release gate (normative)", 5),
    # `S1-33`: the console writes the run plan file, one id.
    ("### 11.6 Run plan file (normative)", 1),
    # `S1-34`: a split run continues to its last increment, one id.
    ("### 11.7 Incremental delivery (normative)", 1),
    # `S1-38`: forced continuation in dev, one id.
    ("### 11.8 Forced continuation in dev (normative)", 1),
    # `S1-39`: earlier findings at planning, one id.
    ("### 11.9 Earlier findings at planning (normative)", 1),
)

# The Part A version-history trail, which is not a numbered section: R-A-06 lives
# inside it, next to the v1.14 governance amendment it repairs.
TRAIL_START = "Note - Part A version history."
TRAIL_END = "## 1. Goal"

# The eleven `achat` verbs of the translated component spec (plan section 4.4).
ACHAT_VERBS = (
    "achat runs list",
    "achat status RUN_ID",
    "achat show RUN_ID STEP",
    "achat transcript RUN_ID",
    "achat stop RUN_ID",
    "achat resume RUN_ID",
    "achat retry RUN_ID STEP",
    "achat rotate-transcripts",
    "achat issue-token",
    "achat monitor",
    "achat mcp",
)

# Characters that only a French sentence carries here; the translation must not
# keep one, and a stray accent is the cheapest way to notice that a clause was
# left untranslated.
FRENCH_CHARS = "àâçéèêëîïôùûüœÀÂÇÉÈÊËÎÏÔÙÛÜŒ"
FRENCH_WORDS = (" le ", " les ", " des ", " est ", " pour ", " sans ", " aucun ")


def _text(path):
    return Path(path).read_text(encoding="utf-8")


def _lines(text):
    return text.splitlines()


def _heading_level(line):
    if not line.startswith("#"):
        return None
    return len(line) - len(line.lstrip("#"))


def _section(text, startswith):
    """The lines of the section opened by the heading that starts with ``startswith``.

    The section ends at the next heading of the same or a higher level, so a
    level-3 section never swallows the level-2 section that follows it.
    """

    lines = _lines(text)
    start = None
    for index, line in enumerate(lines):
        if line.startswith(startswith):
            start = index
            break
    if start is None:
        raise AssertionError(f"no heading starts with {startswith!r}")
    level = _heading_level(lines[start])
    end = len(lines)
    for index in range(start + 1, len(lines)):
        other = _heading_level(lines[index])
        if other is not None and other <= level:
            end = index
            break
    return lines[start:end]


def _block(text, startswith):
    return "\n".join(_section(text, startswith))


def _region(text, startswith, endswith):
    """The lines from ``startswith`` (inclusive) to ``endswith`` (exclusive)."""

    lines = _lines(text)
    try:
        start = next(i for i, line in enumerate(lines) if line.startswith(startswith))
        end = next(i for i, line in enumerate(lines) if i > start and line.startswith(endswith))
    except StopIteration as error:  # pragma: no cover - a broken anchor is a red test
        raise AssertionError(f"region {startswith!r} .. {endswith!r} not found") from error
    return "\n".join(lines[start:end])


def label_set(text):
    """The labels of the section 5.2 table, in the order the table lists them."""

    body = _section(text, "### 5.2 Explorer command")
    labels = []
    inside = False
    for line in body:
        if line.startswith("| Label | Shape |"):
            inside = True
            continue
        if not inside:
            continue
        if line.startswith("| ---"):
            continue
        if not line.startswith("| `"):
            break
        labels.append(line.split("|")[1].strip().strip("`"))
    return tuple(labels)


def tool_shape_occurrences(text):
    """``(line number, line)`` for every line carrying the withdrawn tool shape."""

    return [
        (number, line)
        for number, line in enumerate(_lines(text), start=1)
        if "TOOL <" in line
    ]


def requirement_ids(text):
    """``(id, block heading, keyword count, check count)`` per amended block."""

    report = []
    for heading, declared in AMENDED_BLOCKS:
        body = _block(text, heading)
        found = REQUIREMENT_RE.findall(body)
        report.append(
            (
                heading,
                tuple(found),
                declared,
                len(KEYWORD_RE.findall(body)),
                body.count(CHECK_MARKER),
            )
        )
    return report


def v112_carriers(text):
    """The lines that still name ``v1.12``, classified by their declared carrier."""

    carriers = []
    trail = _region(text, TRAIL_START, TRAIL_END)
    for number, line in enumerate(_lines(text), start=1):
        if "v1.12" not in line:
            continue
        if line.startswith("### 16.12 "):
            carriers.append((number, "section-16.12-heading"))
        elif line.startswith("| v1.12 |"):
            carriers.append((number, "section-13-row"))
        elif line in _lines(trail):
            carriers.append((number, "trail-rename-record"))
        else:
            carriers.append((number, "undeclared"))
    return carriers


def held_key_names(text):
    """The key names the authority's redaction invariant lists, in order."""

    body = _block(text, "### 16.8 Live tail of the selected transcript")
    match = re.search(r"`transcripts\.SECRET_KEYS`:(.+?)\.", body, re.S)
    if match is None:
        raise AssertionError("the invariant names transcripts.SECRET_KEYS and its list")
    return tuple(re.findall(r"`([a-z_]+)`", match.group(1)))


def forbidden_words_in_part_c(text):
    """The forbidden words present in the Part C section, with their counts."""

    body = _block(text, "## Part C — Programme monitoring").lower()
    return {word: body.count(word) for word in PART_C_FORBIDDEN if word in body}


def tracked_test_paths(commit=PINNED_COMMIT):
    """The tracked paths under ``tests/`` at ``commit``, or ``None`` without git."""

    try:
        completed = subprocess.run(
            ["git", "ls-tree", "-r", "--name-only", commit, "--", "tests"],
            cwd=str(REPO_ROOT),
            capture_output=True,
            text=True,
            timeout=60,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if completed.returncode != 0:
        return None
    return [line for line in completed.stdout.splitlines() if line.strip()]


class ClosedLabelSetTests(unittest.TestCase):
    """C1: one closed label set, one shape per label, one withdrawn shape."""

    def setUp(self):
        self.text = _text(AUTHORITY)

    def test_the_label_set_is_the_eleven_declared_labels(self):
        self.assertEqual(label_set(self.text), EXPECTED_LABELS)

    def test_every_label_carries_one_shape(self):
        body = _section(self.text, "### 5.2 Explorer command")
        rows = [line for line in body if line.startswith("| `")]
        self.assertEqual(len(rows), len(EXPECTED_LABELS))
        for row in rows:
            # A cell may carry an escaped pipe (`ok=<true\|false>`), so split on
            # the unescaped separators only.
            cells = [cell.strip() for cell in re.split(r"(?<!\\)\|", row)]
            self.assertEqual(len(cells), 5, f"a three-column row: {row}")
            self.assertTrue(cells[2], f"the label {cells[1]} carries no shape")
            self.assertTrue(cells[3], f"the label {cells[1]} names no producer")

    def test_the_withdrawn_tool_shape_occurs_once_inside_its_own_clause(self):
        occurrences = tool_shape_occurrences(self.text)
        self.assertEqual(
            len(occurrences), 1, f"the withdrawn shape occurs on {occurrences}"
        )
        number, line = occurrences[0]
        body = _section(self.text, "### 5.2 Explorer command")
        self.assertIn(line, body, "the single quotation sits in section 5.2")
        following = "\n".join(_lines(self.text)[number - 1 : number + 3])
        self.assertIn("superseded", following, "the clause withdraws the shape")

    def test_the_malformed_stderr_token_is_gone_and_section_16_10_is_cited(self):
        self.assertNotIn("[ERROR |WARN", self.text)
        body = _block(self.text, "### 5.2 Explorer command")
        self.assertIn("`ERROR ` for `error`", body)
        self.assertIn("`WARN ` for `warn`", body)
        self.assertIn("§16.10", body)

    def test_deleting_the_supersession_clause_reddens_the_single_quotation(self):
        clause = (
            "The two-argument tool shape of earlier revisions, `TOOL <name>\n"
            "  <args>`, is superseded: this item quotes it once, here, and no render path\n"
            "  emits it - the item path emits the `TOOL` shape above."
        )
        self.assertIn(clause, self.text, "the anchor is the supersession clause")
        planted = self.text.replace(clause, "No older shape is quoted here.", 1)
        self.assertEqual(len(tool_shape_occurrences(self.text)), 1)
        self.assertEqual(len(tool_shape_occurrences(planted)), 0)

    def test_absent_field_and_missing_timestamp_rules_are_stated(self):
        body = _block(self.text, "### 5.2 Explorer command")
        self.assertIn("print `-` for an absent field", body)
        self.assertIn("`--:--:--`", body)

    def test_raw_is_a_defined_label(self):
        body = _block(self.text, "### 5.2 Explorer command")
        self.assertIn("`RAW <clipped text>`", body)
        self.assertIn("cannot parse as JSON", body)

    def test_a_twelfth_label_reddens_the_set_equality(self):
        planted = self.text.replace(
            "| `RAW` | `RAW <clipped text>` | a stored line that is not JSON |",
            "| `RAW` | `RAW <clipped text>` | a stored line that is not JSON |\n"
            "| `NOTE` | `NOTE <text>` | nothing |",
            1,
        )
        self.assertNotEqual(planted, self.text, "the planting must change the text")
        self.assertNotEqual(label_set(planted), EXPECTED_LABELS)

    def test_a_second_quotation_of_the_withdrawn_shape_reddens_the_count(self):
        planted = self.text + "\nA renderer emits `TOOL <name> <args>` today.\n"
        self.assertEqual(len(tool_shape_occurrences(planted)), 2)


class IdentifierAssignmentTests(unittest.TestCase):
    """C2: one identifier per normative block, measured as an occurrence set."""

    def setUp(self):
        self.text = _text(AUTHORITY)

    def test_the_renderer_is_v115_and_section_16_12_keeps_its_token(self):
        self.assertTrue(_section(self.text, "### 16.12 Version embedding")[0].endswith("— normative)"))
        self.assertIn("v1.12", _section(self.text, "### 16.12 Version embedding")[0])
        rows = [
            line
            for line in _section(self.text, "## 13. Increments")
            if line.startswith("| v1.15 |")
        ]
        self.assertEqual(len(rows), 1, "exactly one v1.15 row")
        self.assertIn("session/update", rows[0], "the v1.15 row quotes the renderer block")
        self.assertIn("§5.2", rows[0])
        self.assertIn("§16.8", rows[0])

    def test_the_token_that_named_the_renderer_survives_on_its_declared_lines_only(self):
        carriers = v112_carriers(self.text)
        self.assertEqual(
            sorted(kind for _number, kind in carriers),
            ["section-13-row", "section-16.12-heading", "trail-rename-record"],
            f"undeclared carriers: {carriers}",
        )

    def test_a_stray_token_reddens_the_occurrence_set(self):
        planted = self.text.replace(
            "### 5.2 Explorer command",
            "### 5.2 Explorer command (v1.12)",
            1,
        )
        self.assertEqual(len(v112_carriers(self.text)), 3)
        kinds = [kind for _number, kind in v112_carriers(planted)]
        self.assertIn("undeclared", kinds)

    def test_the_status_row_names_both_namespaces(self):
        row = next(
            line for line in _lines(self.text) if line.startswith("| Status")
        )
        self.assertIn("S1", row, "the S1 item namespace is named")
        self.assertIn("v1.15", row, "the v1.x namespace is named")
        self.assertIn("v1.14", row, "the governance amendment is named")

    def test_the_register_carries_one_row_per_delivered_identifier(self):
        rows = [
            line.split("|")[1].strip()
            for line in _section(self.text, "## 13. Increments")
            if line.startswith("| ")
        ]
        identifiers = [row for row in rows if row and row not in ("Increment", "---")]
        self.assertEqual(
            identifiers,
            [
                "L1a",
                "L1b",
                "L2",
                "L3",
                "L4",
                "L5",
                "v1.6",
                "v1.7",
                "v1.8",
                "v1.9",
                "v1.10",
                "v1.11",
                "v1.12",
                "v1.13",
                "v1.14",
                "v1.15",
                "v1.17",
            ],
        )


class RequirementDisciplineTests(unittest.TestCase):
    """C3 and C10: an ID, one RFC 2119 keyword and one check per amended block."""

    def setUp(self):
        self.text = _text(AUTHORITY)

    def test_each_amended_block_carries_its_declared_requirements(self):
        for heading, found, declared, _keywords, _checks in requirement_ids(self.text):
            self.assertEqual(
                len(found), declared, f"{heading} carries {found} requirements"
            )
            self.assertEqual(
                len(set(found)), len(found), f"{heading} repeats a requirement id"
            )

    def test_one_keyword_and_one_check_per_requirement(self):
        for heading, found, _declared, keywords, checks in requirement_ids(self.text):
            self.assertEqual(
                keywords, len(found), f"{heading} has {keywords} keywords for {found}"
            )
            self.assertEqual(
                checks, len(found), f"{heading} has {checks} checks for {found}"
            )

    def test_the_requirement_ids_are_the_set_this_landing_declares(self):
        # `I2a` mints seven ids and holds `R-A-22` with `R-A-28`/`R-A-29` for the
        # landing that implements the reader; the tuple registers what has
        # **landed**, and the plan's hold table registers what is held.
        ids = sorted(REQUIREMENT_RE.findall(self.text))
        declared = [f"R-A-{number:02d}" for number in range(1, 16)]
        declared += [f"R-A-{number:02d}" for number in (20, 21, 23, 24, 25, 26, 27)]
        declared += [f"R-A-{number:02d}" for number in (30, 31, 32, 33)]
        # The remediation plan's act A (`S1-27`): four amendments carried by
        # existing ids, and eight mints - `R-A-34`..`-38` in the new section 21
        # and `R-A-39`..`-41` in section 11.5.
        declared += [f"R-A-{number:02d}" for number in range(34, 42)]
        # The console GUI's component v2.1 landing (`T2a-1`, `S1-30`): twelve mints
        # in the new section 22, `R-A-42`..`-53`, one web surface and its two
        # declared listeners.
        declared += [f"R-A-{number:02d}" for number in range(42, 58)]
        self.assertEqual(ids, declared)
        for held in ("R-A-22", "R-A-28", "R-A-29"):
            self.assertNotIn(held, ids, "a held id is not a landed id")

    def test_no_uppercase_keyword_lives_outside_a_requirement_item(self):
        # Part D is the folded component text: its keywords belong to `R-OG-*`
        # items, measured by `WebComponentPartTests`.
        keywords = len(KEYWORD_RE.findall(self.text.split(PART_D)[0]))
        items = len(REQUIREMENT_RE.findall(self.text))
        self.assertEqual(
            keywords,
            items,
            "every uppercase RFC 2119 keyword belongs to exactly one requirement item",
        )

    def test_the_trail_repairs_the_governance_amendment(self):
        trail = _region(self.text, TRAIL_START, TRAIL_END)
        self.assertIn("**R-A-06", trail)
        self.assertIn("no component capability", trail)
        self.assertIn("v1.14", trail)

    def test_the_s1_items_are_asserted_as_markers_and_can_redden(self):
        expected = [f"S1-{number:02d}" for number in range(1, 40)]
        self.assertEqual(S1_MARKER_RE.findall(self.text), expected)
        gap = self.text.replace("21. **S1-21 ", "21. **S1-24 ", 1)
        self.assertNotEqual(S1_MARKER_RE.findall(gap), expected)
        duplicate = self.text.replace("22. **S1-22 ", "22. **S1-21 ", 1)
        self.assertNotEqual(S1_MARKER_RE.findall(duplicate), expected)

    def test_the_profile_table_lists_exactly_the_profiles_on_disk(self):
        """`AC-30`: Part A section 20's profile set equals `ls agents/*.md`."""

        def names_of(text):
            body = _block(text, "## 20. The ACP flow, the eleven profiles and the console")
            rows = [line for line in _lines(body) if line.startswith("| `")]
            return rows, {line.split("|")[1].strip().strip("`") for line in rows}

        rows, names = names_of(self.text)
        stems = {path.stem for path in (REPO_ROOT / "agents").glob("*.md")}
        self.assertTrue(stems, "the directory must carry profiles, or the check is vacuous")
        self.assertEqual(len(rows), len(names), "one row per profile, no duplicate")
        self.assertEqual(names, stems, "the table lists exactly the profiles in `agents/`")
        planted, planted_names = names_of(self.text.replace("| `tester` |", "| `testerx` |", 1))
        self.assertEqual(len(planted), len(rows), "the plant changes no row count")
        self.assertNotEqual(planted_names, stems, "a renamed row must redden the set")

    def test_the_flow_names_its_seven_stages_once_each_in_order(self):
        """`R-A-30`'s check: the stage markers are read, not named by the check."""

        stages = ("intake", "clarification", "specification", "planning",
                  "implementation", "verification", "delivery")

        def positions(text):
            body = _block(text, "## 20. The ACP flow, the eleven profiles and the console")
            return [body.index(f"**{name}**") if f"**{name}**" in body else -1
                    for name in stages], body

        found, body = positions(self.text)
        for name in stages:
            with self.subTest(stage=name):
                self.assertEqual(body.count(f"**{name}**"), 1, "once each, as a marker")
                self.assertNotEqual(found[stages.index(name)], -1, "and present at all")
        self.assertEqual(found, sorted(found),
                         "the seven stages appear in the declared order, not merely present")
        dropped = self.text.replace("**verification**", "**checks**", 1)
        self.assertEqual(positions(dropped)[0][5], -1, "a dropped stage reddens")
        # A re-ordering plant: the order limb must redden, so the claim is measured
        # rather than asserted. `delivery` is moved in front of `intake`.
        reordered = self.text.replace("**delivery**", "**movable**", 1)
        reordered = reordered.replace("**intake**", "**delivery**", 1)
        reordered = reordered.replace("**movable**", "**intake**", 1)
        self.assertNotEqual(positions(reordered)[0], sorted(positions(reordered)[0]),
                            "a swapped pair of stages must redden the order limb")
        self.assertNotIn(
            "clarification loop", self.text,
            "no check may name a phrase whose only occurrence is the check line itself",
        )

    def test_the_part_a_twenty_section_state_no_unmeasured_claim(self):
        body = _block(self.text, "## 20. The ACP flow, the eleven profiles and the console")
        for needle in ("80 columns", "every second", "WCAG", "conforms"):
            with self.subTest(needle=needle):
                self.assertNotIn(needle, body)
        self.assertIn("R-A-24", body, "the block is cited, never re-specified")
        self.assertIn("R-A-25", body)

    def test_the_retrofit_is_recorded_out_of_scope(self):
        body = _block(self.text, "### Out of scope")
        self.assertIn("out", body)
        self.assertIn("of scope for this revision", body)
        self.assertIn("retrofit", body)

    def test_a_removed_check_marker_reddens_the_parity(self):
        marker = "*Check:* the first column above carries one row per `L1a` to `L5`"
        self.assertIn(marker, self.text, "the anchor is the register's own check")
        planted = self.text.replace(marker, "The register carries", 1)
        before = sum(entry[4] for entry in requirement_ids(self.text))
        after = sum(entry[4] for entry in requirement_ids(planted))
        self.assertGreater(before, after)


class PostImplementationRegisterTests(unittest.TestCase):
    """`S1-24` and `R-A-15`: the register's shape, and the front matter's pointer.

    Two claims, each of which reddens when the change it asserts is reverted.

    The register (§11.3) carries its six field rows, exactly one
    ``| Acceptance check |`` row, and it sits after section 11.2's closing prose
    and before section 12. The front matter names that register, no longer names
    "the increment register of the part it concerns", and carries no ``*Check:*``
    line of its own.

    Five further claims serve `plan section 8.1 AC-29`, which reads the region
    between the ``### 11.3`` heading and the first ``## 12.`` line: that region
    holds no ``CR-nn`` item and therefore no item ``Evidence`` cell, no
    ``| Residual scope`` row and no ``| Expiry, earlier event`` row, and no
    ``DEV-WEB-`` identifier. The ``### 11.4`` pointer heading occurs once, names
    ``spec/achat-web.spec`` and carries no keyword of ``KEYWORD_RE``. Each claim
    reddens on a planted control: a duplicated heading, an injected ``SHALL`` in
    the pointer, a planted ``CR-01`` block, the ``Reopen trigger`` row swapped
    for a ``Residual scope`` row, and a planted ``DEV-WEB-1``.

    The last claim serves `plan section 8.1 AC-21`'s retirement element in the
    shape the released text carries: the front-matter clause survives as the
    register's pointer, and the self-quoting ``*Check:*`` line it used to print
    is gone. The release cut decided that shape at `7ff8e79`; a count to zero
    would revert a landed decision of another request, so the element is
    asserted where it is observable and both counts redden on a planting.
    """

    HEADING = "### 11.3 Post-implementation recommendation register (normative)"
    FIELDS = (
        "Subject",
        "Owner",
        "Acceptance check",
        "Expiry (UTC)",
        "Reopen trigger",
        "Evidence",
    )
    # The last sentence of section 11.2's closing prose, and the heading that
    # closes the region on the other side: the register is pinned between them.
    CLOSING_PROSE = "this block claims no bypass prevention."
    SECTION_NEXT = "## 12. Tests (offline, synthetic fixtures only)"
    # The front matter runs from the header table to the merge note.
    FRONT_MATTER_END = "This single spec merges the two former specifications:"
    POINTER = "post-implementation recommendation register of §11.3"
    WITHDRAWN = "in the increment register of the part it concerns"
    # The `### 11.4` pointer heading and the live text it names: the component
    # specification the authority delegates to, stated as a heading and a path.
    HEADING_14 = "### 11.4 Component specification of the purchase component"
    COMPONENT_TEXT = "spec/achat-web.spec"
    # The region `AC-29` reads: the §11.3 heading to the first `## 12.` line.
    REGION_START = "### 11.3 "
    REGION_END = "## 12."
    # One consigned item of the register, keyed `CR-nn`. The register opens
    # empty, so this pattern matches nothing until a landing consigns one.
    CR_ITEM_RE = re.compile(r"CR-\d\d")
    # Inside the region, the register's own field definition is the one row whose
    # first column is `Evidence`; a consigned item would add one row per item.
    EVIDENCE_ROW = "| Evidence | The path of the review note"
    REOPEN_ROW = "| Reopen trigger | The event that reopens a closed recommendation"
    # The retired clause's own opening line, kept by the release cut as the
    # register's pointer, and the self-quoting `*Check:*` line that cut deleted:
    # the pattern printed its own occurrence, so the line could never hold.
    CLAUSE = "**DEV environment — recommendations after implementation.**"
    RETIRED_CHECK = (
        "*Check:* `grep -c 'DEV environment — recommendations after "
        "implementation' spec/acpgen_and_monitor.spec`"
    )

    def setUp(self):
        self.text = _text(AUTHORITY)

    def register(self, text):
        """The lines of the §11.3 block; a missing heading is a red test."""

        return _block(text, self.HEADING)

    def front_matter(self, text):
        """The lines above the merge note: the clause the cut re-pointed."""

        return text.split(self.FRONT_MATTER_END, 1)[0]

    def test_the_register_carries_its_six_fields_and_its_place(self):
        rows = self.register(self.text).splitlines()
        for field in self.FIELDS:
            self.assertEqual(
                len([line for line in rows if line.startswith(f"| {field} |")]),
                1,
                f"the register carries one {field!r} row and no more",
            )
        self.assertEqual(
            len([line for line in rows if line.startswith("| Acceptance check |")]),
            1,
            "the register carries exactly one `Acceptance check` row",
        )
        lines = _lines(self.text)
        start = lines.index(self.HEADING)
        closing = [
            number
            for number, line in enumerate(lines[:start])
            if line.startswith(self.CLOSING_PROSE)
        ]
        self.assertEqual(len(closing), 1, "section 11.2 states that prose once")
        self.assertLess(closing[0], start, "the register follows section 11.2's prose")
        following = [
            number
            for number, line in enumerate(lines)
            if number > start and line.startswith(self.SECTION_NEXT)
        ]
        self.assertEqual(len(following), 1, "section 12 opens once after the register")
        self.assertLess(start, following[0], "the register precedes section 12")

    def test_the_front_matter_points_at_the_register_and_carries_no_check(self):
        front = self.front_matter(self.text)
        self.assertIn(self.POINTER, front, "the front matter names the §11.3 register")
        self.assertIn("`R-A-15`", front, "the front matter names the item that keys it")
        self.assertNotIn(self.WITHDRAWN, front, "the old phrase is gone from the clause")
        self.assertNotIn(CHECK_MARKER, front, "the front matter carries no check line")

    def region(self, text):
        """The `### 11.3` .. `## 12.` region, which now also holds `### 11.4`."""

        return _region(text, self.REGION_START, self.REGION_END)

    def pointer(self, text):
        """The `### 11.4` section; a missing heading is a red test."""

        return _block(text, self.HEADING_14)

    def test_the_two_numbered_headings_are_written_once_each(self):
        rows = _lines(self.text)
        self.assertEqual(
            [line for line in rows if line.startswith(self.HEADING_14)],
            [self.HEADING_14],
            "`### 11.4` is written once, as a heading and nothing else",
        )
        self.assertEqual(self.text.count(self.HEADING_14), 1)
        self.assertEqual(self.text.count(self.REGION_START), 1)
        self.assertEqual(
            len([line for line in rows if re.match(r"^### 11\.", line)]),
            9,
            "nine numbered headings under section 11",
        )
        doubled = self.text.replace(
            self.HEADING_14, f"{self.HEADING_14}\n\n{self.HEADING_14}", 1
        )
        self.assertEqual(doubled.count(self.HEADING_14), 2)
        repeated = self.text.replace(
            self.SECTION_NEXT, f"{self.HEADING}\n\n{self.SECTION_NEXT}", 1
        )
        self.assertEqual(repeated.count(self.REGION_START), 2)

    def test_the_pointer_names_the_component_text_and_carries_no_keyword(self):
        block = self.pointer(self.text)
        self.assertIn(self.COMPONENT_TEXT, block, "the pointer names the live text")
        self.assertNotIn(
            "spec/monitoring.spec", block, "the pointer names no second text"
        )
        self.assertEqual(
            KEYWORD_RE.findall(block),
            [],
            "the pointer states a destination, never an obligation",
        )
        forged = self.text.replace(
            "stated here.", "stated here and MUST be kept current.", 1
        )
        self.assertNotEqual(forged, self.text, "the planting must change the text")
        self.assertEqual(KEYWORD_RE.findall(self.pointer(forged)), ["MUST"])
        renamed = self.text.replace(self.COMPONENT_TEXT, "spec/achat-web.md", 1)
        self.assertNotIn(self.COMPONENT_TEXT, self.pointer(renamed))

    def test_the_register_opens_empty_with_no_item_and_no_evidence_cell(self):
        region = self.region(self.text)
        items = self.CR_ITEM_RE.findall(region)
        self.assertEqual(items, [], "the register opens with no consigned item")
        evidence = [
            line for line in _lines(region) if line.startswith(self.EVIDENCE_ROW)
        ]
        self.assertEqual(
            len(evidence),
            1,
            "the region carries the register's own field definition and no item cell",
        )
        self.assertEqual(
            len(evidence) - 1,
            len(items),
            "one `Evidence` row per consigned item, and the register holds none",
        )
        planted = self.text.replace(
            self.EVIDENCE_ROW,
            f"{self.EVIDENCE_ROW}\n\nA `CR-01` item is consigned here:\n\n"
            "| Field | Content |\n| --- | --- |\n"
            "| Evidence | The path of the review note that closes `CR-01`. |",
            1,
        )
        self.assertNotEqual(planted, self.text, "the planting must change the text")
        planted_region = self.region(planted)
        self.assertEqual(set(self.CR_ITEM_RE.findall(planted_region)), {"CR-01"})
        self.assertNotEqual(
            len(
                [
                    line
                    for line in _lines(planted_region)
                    if line.startswith(self.EVIDENCE_ROW)
                ]
            ),
            1,
            "a consigned item adds an `Evidence` row, so the empty count reddens",
        )

    def test_the_region_carries_no_risk_register_field_row(self):
        rows = _lines(self.region(self.text))
        self.assertEqual(
            [line for line in rows if line.startswith("| Residual scope")],
            [],
            "the consignment copies neither `SE-2` cell",
        )
        self.assertEqual(
            [line for line in rows if line.startswith("| Expiry, earlier event")], []
        )
        swapped = self.text.replace(
            self.REOPEN_ROW,
            "| Residual scope (2 items)" + self.REOPEN_ROW[len("| Reopen trigger |") :],
            1,
        )
        self.assertNotEqual(swapped, self.text, "the planting must change the text")
        self.assertEqual(
            len(
                [
                    line
                    for line in _lines(self.region(swapped))
                    if line.startswith("| Residual scope")
                ]
            ),
            1,
            "a swapped field name reddens the shape claim",
        )

    def test_the_deviation_identifier_appears_nowhere_in_the_region(self):
        self.assertNotIn("DEV-WEB-", self.region(self.text))
        planted = self.text.replace(
            self.EVIDENCE_ROW,
            f"{self.EVIDENCE_ROW}\n\n`DEV-WEB-1` is named here.",
            1,
        )
        self.assertNotEqual(planted, self.text, "the planting must change the text")
        self.assertIn("DEV-WEB-", self.region(planted))

    def test_the_retired_clause_survives_only_as_the_register_pointer(self):
        self.assertEqual(
            self.text.count(self.CLAUSE),
            1,
            "one clause, in the place and the shape the release cut landed",
        )
        self.assertEqual(
            self.text.count(self.RETIRED_CHECK),
            0,
            "the self-quoting check line is retired, not restored",
        )
        self.assertIn(
            self.POINTER,
            self.front_matter(self.text),
            "the surviving clause is the register's pointer",
        )
        doubled = self.text.replace(
            self.CLAUSE, f"{self.CLAUSE}\n\n{self.CLAUSE}", 1
        )
        self.assertNotEqual(doubled, self.text, "the planting must change the text")
        self.assertEqual(doubled.count(self.CLAUSE), 2, "a second clause reddens")
        restored = self.text.replace(
            self.FRONT_MATTER_END,
            f"{self.RETIRED_CHECK} → 1.\n\n{self.FRONT_MATTER_END}",
            1,
        )
        self.assertNotEqual(restored, self.text, "the planting must change the text")
        self.assertIn(
            self.RETIRED_CHECK,
            self.front_matter(restored),
            "a restored check line reddens the retirement claim",
        )


class RedactionInvariantTests(unittest.TestCase):
    """C4: one invariant, one masked form, two closed sets read out of the text."""

    def setUp(self):
        self.text = _text(AUTHORITY)

    def test_the_key_set_is_the_code_constant(self):
        listed = held_key_names(self.text)
        self.assertEqual(len(listed), 9, listed)
        self.assertEqual(listed, tuple(transcripts.SECRET_KEYS))

    def test_the_shape_set_is_eight_shapes(self):
        body = _block(self.text, "### 16.8 Live tail of the selected transcript")
        shapes = [
            line for line in body.splitlines() if re.match(r"^\d+\. ", line)
        ]
        self.assertEqual(len(shapes), 8, shapes)
        self.assertIn("achat/monitoring/redact.py", body)

    def test_the_invariant_spans_the_reset_and_the_delta_paths(self):
        body = _block(self.text, "### 16.8 Live tail of the selected transcript")
        self.assertIn("`R-A-03`", body)
        self.assertIn("reset", body)
        self.assertIn("delta", body)
        self.assertIn("`key: ***REDACTED***`", body)

    def test_a_missing_key_reddens_the_comparison(self):
        planted = self.text.replace(", `cookie`", "", 1)
        self.assertNotEqual(planted, self.text, "the planting must change the text")
        listed = held_key_names(planted)
        self.assertEqual(len(listed), 8, listed)
        self.assertNotEqual(listed, tuple(transcripts.SECRET_KEYS))


class PartCPointerTests(unittest.TestCase):
    """C6: an imperative pointer, one heading, four words kept out."""

    def setUp(self):
        self.text = _text(AUTHORITY)

    def test_exactly_one_part_c_heading(self):
        headings = [
            line for line in _lines(self.text) if line.startswith("## Part C — ")
        ]
        self.assertEqual(len(headings), 1, headings)

    def test_the_pointer_is_imperative_and_keeps_the_forbidden_words_out(self):
        body = _block(self.text, "## Part C — Programme monitoring")
        self.assertEqual(forbidden_words_in_part_c(self.text), {})
        first = next(
            line
            for line in body.splitlines()[1:]
            if line.strip()
        )
        self.assertTrue(
            first.startswith("Read ") or first.startswith("Read the"),
            f"the pointer opens with an imperative: {first!r}",
        )
        self.assertIn("spec/monitoring.spec", body)

    def test_a_forbidden_word_reddens_the_pointer_check(self):
        heading = "## Part C — Programme monitoring"
        planted = self.text.replace(
            heading, heading + "\n\nThe legacy copy is kept for reference.", 1
        )
        self.assertEqual(forbidden_words_in_part_c(planted), {"legacy": 1})

    def test_the_component_text_left_this_file(self):
        self.assertNotIn("Règle de priorité", self.text)
        self.assertNotIn("achat issue-token", self.text)
        self.assertNotIn("acheter", self.text)

    def test_the_s1_record_carries_its_five_elements(self):
        body = _block(self.text, "## v2.3.0 amendments (S1)")
        record = body[body.index("**S1-20") :]
        record = record[: record.index("Two consequences worth stating once")]
        self.assertIn("S1-20", record, "the id")
        self.assertIn("Q1 = A", record, "the answer")
        self.assertIn(PINNED_COMMIT, record, "the commit")
        self.assertIn("byte-identical at", record, "the byte-identity claim")
        self.assertIn("Expiry", record, "the expiry")
        self.assertIn("v1.16", record, "the identifier the extraction carries")
        self.assertIn("7cd2307b998067815fc87375fbfa96252416363891ff12151d0360f933cfe576", record)


class WebComponentPartTests(unittest.TestCase):
    """`S1-32`: the web component lives in Part D and in no file of its own."""

    def setUp(self):
        self.part = _block(_text(AUTHORITY), PART_D)

    def test_every_og_item_carries_its_check(self):
        items = re.split(r"^(?=- R-OG-)|^(?=##)", self.part, flags=re.M)
        items = [item for item in items if item.startswith("- R-OG-")]
        self.assertGreater(len(items), 60)
        ids = [item.split()[1] for item in items]
        self.assertEqual(len(set(ids)), len(ids), "an id is stated once")
        self.assertEqual([i for i in items if "*Check:*" not in i], [])

    def test_the_component_has_no_file_of_its_own(self):
        self.assertEqual(list(REPO_ROOT.glob("*spec/orchestrator_gui.spec")), [])


class TranslatedComponentSpecTests(unittest.TestCase):
    """C6: the component spec is English, keeps every rule, and stays out of the seam."""

    def setUp(self):
        self.text = _text(MONITORING)

    def test_the_header_names_a_component_version_and_no_version_row(self):
        rows = [
            line for line in _lines(self.text) if re.match(r"^\| *Version", line)
        ]
        self.assertEqual(rows, [], "a Component version row never matches the pattern")
        self.assertIn("| Component version |", self.text)

    def test_exactly_one_row_under_spec_matches_the_release_pattern(self):
        matches = []
        for path in sorted(SPEC_DIR.rglob("*")):
            if not path.is_file():
                continue
            for found in delivery.SPEC_VERSION_RE.finditer(_text(path)):
                matches.append((path.name, found.group(1)))
        self.assertEqual(matches, [(AUTHORITY.name, "2.4.0")])

    def test_a_planted_version_row_reddens_the_uniqueness(self):
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary)
            copy = workspace / "monitoring.spec"
            copy.write_text(self.text + "\n| Version | v9.9.9 |\n", encoding="utf-8")
            text = _text(copy)
            self.assertEqual(
                [found.group(1) for found in delivery.SPEC_VERSION_RE.finditer(text)],
                ["9.9.9"],
            )

    def test_every_rule_of_the_component_survives_in_english(self):
        for verb in ACHAT_VERBS:
            self.assertIn(verb, self.text, f"the {verb!r} verb is missing")
        self.assertIn("`achat status RUN_ID --watch`", self.text)
        self.assertIn("Permissions `0600` on the transcript files", self.text)
        self.assertIn("Exit code `0` on success", self.text)
        self.assertIn("`ERROR: …`", self.text)
        self.assertIn("`isError: true`", self.text)
        self.assertIn("`***REDACTED***`", self.text)
        self.assertIn("`default=\"no\"`", self.text)
        self.assertIn("two-phase token", self.text)

    def test_section_zero_inverts_the_proposal_rule(self):
        body = _block(self.text, "## 0. ")
        self.assertIn("SHALL NOT override", body)
        self.assertIn("approval gate", body)
        self.assertNotIn("priorité", body)

    def test_no_french_sentence_survives(self):
        for character in FRENCH_CHARS:
            self.assertNotIn(character, self.text, f"{character!r} is not English")
        lowered = self.text.lower()
        for word in FRENCH_WORDS:
            self.assertNotIn(word, lowered, f"{word!r} is not English")

    def test_the_two_phase_token_rules_and_the_refusal_are_stated(self):
        self.assertIn("single-use token", self.text)
        self.assertIn("valid, unused and unexpired", self.text)
        self.assertIn("refused and point back to the CLI", self.text)


class CitationSweepTests(unittest.TestCase):
    """C7 and C8: no former-file path, no self-link, no dead link, one measured numeral."""

    def setUp(self):
        self.text = _text(AUTHORITY)

    def test_the_former_file_path_survives_in_the_record_only(self):
        lines = _lines(self.text)
        carriers = [
            (number, line)
            for number, line in enumerate(lines, start=1)
            if "spec/acpgen.spec" in line
        ]
        self.assertEqual(len(carriers), 1, carriers)
        number, _line = carriers[0]
        record = "\n".join(lines[number - 3 : number + 4])
        self.assertIn("S1-19", record, "the only carrier is the rename record")

    def test_the_false_self_identification_and_the_dead_link_are_gone(self):
        self.assertNotIn("[spec/acpgen.spec](acpgen.spec)", self.text)
        self.assertNotIn("](acpgen.spec)", self.text)
        self.assertNotIn("(../tests/test_orchestration.py)", self.text)
        self.assertIn("The former link to that path is retired", self.text)

    def test_every_link_target_in_the_references_resolves(self):
        body = _block(self.text, "## 15. References")
        targets = re.findall(r"\]\(([^)]+)\)", body)
        self.assertTrue(targets, "the section carries at least one link")
        for target in targets:
            path = (AUTHORITY.parent / target.split("#")[0]).resolve()
            self.assertTrue(path.exists(), f"{target} does not resolve to a file")
        retired = [
            line
            for line in body.splitlines()
            if line.startswith("- `tests/test_orchestration.py`")
        ]
        self.assertEqual(len(retired), 1, "the retired path is named once")
        self.assertNotIn("](", retired[0], "a retired path carries no link")

    def test_the_section_12_numeral_matches_the_tracked_tree(self):
        body = _block(self.text, "## 12. Tests (offline, synthetic fixtures only)")
        found = re.search(r"→ (\d+) paths at", body)
        self.assertIsNotNone(found, "the sentence carries its measured numeral")
        tracked = tracked_test_paths()
        if tracked is None:
            self.skipTest("git is not reachable from this interpreter")
        self.assertEqual(int(found.group(1)), len(tracked))
        self.assertIn(PINNED_COMMIT, body)

    def test_the_false_no_tests_tree_sentence_is_gone(self):
        self.assertNotIn("No `tests/` tree is tracked", self.text)


if __name__ == "__main__":
    unittest.main()
