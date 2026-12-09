"""The as-built record: nine pages, traced fences, and a review with its fields.

Plan task ``T10b``, acceptance check section 4.12 and condition ``C13``. This
module asserts the properties **this task's own record** claims, so that a
record cannot drift into prose nobody can fail:

* **markers** - exactly nine ``as-built:`` markers, one per page, each naming
  its own page. ``surface:`` is reserved for the six intent pages of ``T10a`` and
  ``T1c`` and is counted by ``tests/test_design_checklist.py``, so a marker of
  that shape under ``docs/design/as-built/`` reddens here as well.
* **derivation** - every page under ``docs/design/as-built/`` carries exactly one
  ``Derived from:`` locator, and that locator resolves to exactly one heading of
  ``spec/acpgen_and_monitor.spec``. The rule of condition ``C13`` therefore binds
  the as-built pages too, and not only the intent pages.
* **fences** - every non-blank line inside a ``text`` or ``console`` fence of an
  as-built page is byte-identical to a line of a declared source: a file of
  ``docs/design/demo/expected/`` (guarded by the demo's recursive diff) or one of
  the five task notes that own the surfaces. A wireframe nobody can re-derive is
  not evidence, and a fence the code cannot reproduce is a second source of truth.
* **the review record** - ``docs/design/review.md`` carries the fields the plan
  requires: the commit, the authority blob's sha256 and line count, the three
  viewport widths 80, 120 and 200, at least one command with its observed output,
  and one permitted disposition per friction point.

Every assertion has a planted-violation control that must redden it, and each
control works on a temporary copy: the repository tree is never modified.
"""

import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
for _entry in (REPO_ROOT,):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

DESIGN_ROOT = REPO_ROOT / "docs" / "design"
AS_BUILT_ROOT = DESIGN_ROOT / "as-built"
DEMO_ROOT = DESIGN_ROOT / "demo"
EXPECTED_ROOT = DEMO_ROOT / "expected"
REVIEW_PAGE = DESIGN_ROOT / "review.md"
AUTHORITY = REPO_ROOT / "old_spec" / "acpgen_and_monitor.spec"

# The nine pages, and the ``as-built:`` marker each one carries. A tenth page
# without a marker, or a marker naming another page, reddens.
AS_BUILT_PAGES = {
    "index.md": "index",
    "agent-monitoring.md": "agent-monitoring",
    "select-prompt.md": "select-prompt",
    "generate-summary.md": "generate-summary",
    "generate-refusals.md": "generate-refusals",
    "gui-root.md": "gui-root",
    "gui-about.md": "gui-about",
    "transcript-renderer.md": "transcript-renderer",
    # The launch surface and the theme picker, recorded after they landed
    # (`VF-6`, `RS-335`): the surface `R-OG-20.1` opens and the eleven-option
    # picker `R-OG-18.1` adds.
    "launch-surface.md": "launch-surface",
}

# The five task notes that own the surfaces, plus the renderer note. A fence may
# quote any of them; the demo's committed capture is the other declared source.
SOURCE_NOTES = (
    REPO_ROOT / "docs" / "tasks" / "select-interactive.md",
    REPO_ROOT / "docs" / "tasks" / "generate-target-all.md",
    REPO_ROOT / "docs" / "tasks" / "sql-golden-defects.md",
    REPO_ROOT / "docs" / "tasks" / "L7.md",
    REPO_ROOT / "docs" / "tasks" / "transcript-renderer.md",
)

# The monitoring record is the one page whose evidence is an in-process capture
# of the shipped window rather than a quoted console or document. It carries no
# fence at all, and every rendered or traversal subject of it stays denied by the
# registered block code. The measurement ids it cites are declared on its intent
# page, so a record cannot mint an id of its own.
MONITORING_PAGE = "agent-monitoring.md"
MONITORING_INTENT_PAGE = DESIGN_ROOT / MONITORING_PAGE
MEASUREMENT_HEADER = ("id", "command", "observed")
BLOCKED_TOKEN = "blocked (BLK-WEB-RENDER)"
VERDICT_CELL_RE = re.compile(r"^(?:measured|proxy|blocked \([A-Z][A-Z0-9-]+\))$")
MEASUREMENT_RE = re.compile(r"\bM\d{1,2}\b")
AS_BUILT_RENDERED = (
    "contrast (1.4.3)",
    "non-text contrast (1.4.11)",
    "200 percent text (1.4.4)",
    "focus visibility (2.4.7)",
    "screen-reader traversal (4.1.2)",
    "target size (2.5.8)",
    "hover and press rendering",
    "the live tail's painted lines",
    "the modal's rendered form",
)

# The seventeen captured files the demo writes and diffs.
EXPECTED_FILES = (
    "00-exit-codes.txt",
    "01-select-prompt.txt",
    "02-select-filter-empty.txt",
    "03-select-persisted.txt",
    "04-select-refusal.err",
    "05-generate-tree.txt",
    "06-out-tree.txt",
    "07-refusal-satellite-no-attribute.validate.err",
    "08-refusal-satellite-no-attribute.generate.err",
    "09-refusal-pit-multi-active.validate.err",
    "10-refusal-pit-multi-active.generate.err",
    "11-refusal-model-missing.err",
    "12-render-transcript.txt",
    "13-render-follow.txt",
    "14-render-external.txt",
    "15-gui-root.html",
    "16-gui-about.html",
)

AS_BUILT_MARKER_RE = re.compile(r"^as-built:\s*(\S+)\s*$", re.MULTILINE)
SURFACE_MARKER_RE = re.compile(r"^surface:\s*(\S+)\s*$", re.MULTILINE)
DERIVED_RE = re.compile(r"^Derived from:\s*(.+?)\s*$", re.MULTILINE)
HEADING_RE = re.compile(r"^#{1,6} ")
WHITESPACE_RE = re.compile(r"\s+")
FENCE_RE = re.compile(r"^```(\w*)\s*$")

# A friction row's disposition cell: one permitted word, and a code that names
# the decision. ``deferred`` without an owner would be an unfinished record.
DISPOSITION_RE = re.compile(r"^(accepted|fixed|deferred)\b")
DISPOSITION_CODE_RE = re.compile(r"ASB-(?:ACCEPT|DEFER|FIXED)-[A-Z0-9-]+-\d{2}")
DISPOSITION_WORDS = ("accepted", "fixed", "deferred")

# The fields the plan requires of the review record.
REQUIRED_REVIEW_PHRASES = (
    "git rev-parse HEAD",
    "sha256",
    "2907",
    "80",
    "120",
    "200",
    "exit code",
    "self-guided usability pass",
)
SHA256_RE = re.compile(r"\b[0-9a-f]{64}\b")
WIDTHS = ("80", "120", "200")


def read_text(path):
    """Return the text of ``path`` decoded as UTF-8."""

    return Path(path).read_text(encoding="utf-8")


def write_text(path, text):
    """Write ``text`` to ``path`` as UTF-8 with LF line endings."""

    Path(path).write_text(text, encoding="utf-8", newline="")


def pages_of(root):
    """Every markdown page under ``root``, sorted."""

    return sorted(path for path in Path(root).rglob("*.md") if path.is_file())


def markers_of(root=AS_BUILT_ROOT):
    """Every ``as-built:`` marker under ``root`` as ``(page name, value)``."""

    found = []
    for path in pages_of(root):
        for value in AS_BUILT_MARKER_RE.findall(read_text(path)):
            found.append((path.name, value))
    return found


def surface_markers_of(root=AS_BUILT_ROOT):
    """Every ``surface:`` marker under ``root``, which must be none."""

    return [
        (path.name, value)
        for path in pages_of(root)
        for value in SURFACE_MARKER_RE.findall(read_text(path))
    ]


def fences(text):
    """The body of every fenced block of ``text``, as a list of line lists."""

    blocks = []
    current = None
    for line in text.splitlines():
        match = FENCE_RE.match(line)
        if match:
            if current is None:
                current = []
            else:
                blocks.append(current)
                current = None
            continue
        if current is not None:
            current.append(line)
    if current is not None:
        raise AssertionError("an unterminated fence must not pass silently")
    return blocks


def fence_lines(text):
    """Every non-blank line of every fence of ``text``, in order."""

    return [line for block in fences(text) for line in block if line.strip()]


def declared_source_lines():
    """Every line of every declared source, as one set."""

    lines = set()
    for path in SOURCE_NOTES:
        lines.update(read_text(path).splitlines())
    for name in EXPECTED_FILES:
        lines.update(read_text(EXPECTED_ROOT / name).splitlines())
    return lines


def untraced_fences(root=AS_BUILT_ROOT):
    """Every fence line of ``root``'s pages that no declared source carries."""

    declared = declared_source_lines()
    missing = []
    for path in pages_of(root):
        for line in fence_lines(read_text(path)):
            if line not in declared:
                missing.append(f"{path.name}: {line}")
    return missing


def normalise_heading(text):
    """Normalise a heading: inline backticks dropped, whitespace collapsed."""

    return WHITESPACE_RE.sub(" ", str(text).replace("`", "")).strip()


def authority_headings(path=AUTHORITY):
    """Every heading line of ``path``, normalised."""

    return [
        normalise_heading(line)
        for line in read_text(path).splitlines()
        if HEADING_RE.match(line)
    ]


def resolve(locator, headings):
    """How many headings ``locator`` resolves to (the check wants exactly one)."""

    wanted = normalise_heading(locator)
    return sum(1 for heading in headings if heading == wanted)


def split_row(line):
    """The cells of one markdown table row."""

    text = line.strip()
    if text.startswith("|"):
        text = text[1:]
    if text.endswith("|"):
        text = text[:-1]
    return [cell.strip() for cell in text.split("|")]


def table_rows(text, header):
    """The body rows of the first table of ``text`` whose header equals ``header``.

    The comparison is case-insensitive on the header only, so a capitalised
    table header still resolves. An absent table returns an empty list, which
    every caller asserts against first: a check that finds no table must redden
    rather than pass over nothing.
    """

    lines = text.splitlines()
    wanted = [cell.lower() for cell in header]
    for index, line in enumerate(lines):
        if not line.strip().startswith("|"):
            continue
        if [cell.lower() for cell in split_row(line)] != wanted:
            continue
        body = []
        for follow in lines[index + 1:]:
            if not follow.strip().startswith("|"):
                break
            cells = split_row(follow)
            if cells and set("".join(cells)) <= set("-: "):
                continue  # the alignment row under the header
            body.append(cells)
        return body
    return []


def friction_rows(text):
    """The rows of the friction table of the review record.

    The table is the one whose header begins with the ``Id`` column, so the
    record may grow other tables above or below it without breaking this read.
    """

    lines = text.splitlines()
    for index, line in enumerate(lines):
        if not line.strip().startswith("|"):
            continue
        if split_row(line)[:1] != ["Id"]:
            continue
        rows = []
        for follow in lines[index + 1:]:
            if not follow.strip().startswith("|"):
                break
            cells = split_row(follow)
            if cells and set("".join(cells)) <= set("-: "):
                continue
            rows.append(cells)
        return rows
    return []


def dispositions(text):
    """``(id, disposition, code)`` for every friction row of the record."""

    found = []
    for row in friction_rows(text):
        identifier = row[0].strip("`")
        joined = " | ".join(row)
        word = next(
            (entry for entry in DISPOSITION_WORDS
             if re.search(rf"\*\*{entry}\*\*", joined)), None
        )
        code = DISPOSITION_CODE_RE.search(joined)
        found.append((identifier, word, code.group(0) if code else None))
    return found


def copy_tree(source, workspace, name):
    """Copy ``source`` to ``workspace/name`` and return the copy."""

    target = Path(workspace) / name
    shutil.copytree(source, target)
    return target


def index_rows(text):
    """``page name -> marker`` for every row of the index's own page table.

    The table is the one whose first header cell reads ``As-built page``, so the
    index may grow other tables around it without shifting this read. An absent
    table returns an empty mapping, which the caller asserts against first: a
    check that finds no table must redden rather than pass over nothing.
    """

    lines = text.splitlines()
    for position, line in enumerate(lines):
        if not line.strip().startswith("|"):
            continue
        if split_row(line)[:1] != ["As-built page"]:
            continue
        rows = {}
        for follow in lines[position + 1:]:
            if not follow.strip().startswith("|"):
                break
            cells = split_row(follow)
            if cells and set("".join(cells)) <= set("-: "):
                continue
            rows[cells[0].strip("`")] = cells[1].strip("`")
        return rows
    return {}


class MarkerTests(unittest.TestCase):
    def test_the_nine_pages_carry_one_marker_each_naming_itself(self):
        markers = markers_of()
        self.assertEqual(len(markers), len(AS_BUILT_PAGES), f"one per page: {markers}")
        self.assertEqual(
            dict(markers), {page: AS_BUILT_PAGES[page] for page, _value in markers}
        )
        for page_name, marker in AS_BUILT_PAGES.items():
            with self.subTest(page=page_name):
                page = AS_BUILT_ROOT / page_name
                self.assertTrue(page.is_file(), f"{page_name} must exist")
                self.assertEqual(
                    AS_BUILT_MARKER_RE.findall(read_text(page)),
                    [marker],
                    f"{page_name} carries exactly one as-built: marker, and it names it",
                )

    def test_no_surface_marker_appears_under_as_built(self):
        self.assertEqual(
            surface_markers_of(),
            [],
            "surface: is reserved for the six intent pages of T10a and T1c",
        )

    def test_a_planted_surface_marker_reddens(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = copy_tree(AS_BUILT_ROOT, temporary, "as-built")
            with (root / "gui-root.md").open("a", encoding="utf-8") as handle:
                handle.write("\nsurface: gui-root\n")
            self.assertEqual(len(surface_markers_of(root)), 1)

    def test_a_planted_second_marker_reddens_the_one_per_page_rule(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = copy_tree(AS_BUILT_ROOT, temporary, "as-built")
            with (root / "index.md").open("a", encoding="utf-8") as handle:
                handle.write("\nas-built: extra-page\n")
            values = [value for _page, value in markers_of(root)]
            self.assertEqual(len(values), len(AS_BUILT_PAGES) + 1)
            self.assertIn("extra-page", values)

    def test_a_missing_page_reddens(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = copy_tree(AS_BUILT_ROOT, temporary, "as-built")
            (root / "gui-about.md").unlink()
            pages = {page for page, _marker in markers_of(root)}
            self.assertNotIn("gui-about.md", pages)


class IndexRowTests(unittest.TestCase):
    """`RV-2`, `TN-2`: the index's own table lists the nine pages it introduces.

    The ninth page shipped with a row in `as-built/index.md` and nothing read it:
    deleting the `launch-surface.md` row left this module green, so the index
    could stop introducing a page without a red. The table is now read and compared
    with :data:`AS_BUILT_PAGES`, both directions, marker column included.
    """

    def setUp(self):
        self.rows = index_rows(read_text(AS_BUILT_ROOT / "index.md"))

    def test_the_index_introduces_exactly_the_nine_pages(self):
        self.assertTrue(self.rows, "the index's page table must be found")
        self.assertEqual(sorted(self.rows), sorted(AS_BUILT_PAGES))

    def test_every_row_states_the_marker_its_page_carries(self):
        self.assertTrue(self.rows, "the index's page table must be found")
        for page, marker in sorted(self.rows.items()):
            with self.subTest(page=page):
                self.assertEqual(
                    marker,
                    AS_BUILT_PAGES.get(page),
                    "the index states the marker the page carries, not another one",
                )

    def test_a_deleted_index_row_reddens_the_set(self):
        # The paired control, the review's own plant: the `launch-surface.md` row
        # is deleted from a copy of the index and that page leaves the set.
        with tempfile.TemporaryDirectory() as temporary:
            root = copy_tree(AS_BUILT_ROOT, temporary, "as-built")
            page = root / "index.md"
            text = read_text(page)
            kept = [
                line
                for line in text.splitlines(keepends=True)
                if not line.startswith("| `launch-surface.md` |")
            ]
            self.assertEqual(
                len(kept), len(text.splitlines()) - 1, "exactly one row goes"
            )
            write_text(page, "".join(kept))
            planted = index_rows(read_text(page))
        self.assertNotIn("launch-surface.md", planted)
        self.assertEqual(set(AS_BUILT_PAGES) - set(planted), {"launch-surface.md"})


class DerivationTests(unittest.TestCase):
    def test_every_as_built_page_derives_from_one_authority_heading(self):
        headings = authority_headings()
        self.assertTrue(headings, "the authority must carry headings")
        for page in pages_of(AS_BUILT_ROOT):
            with self.subTest(page=page.name):
                found = DERIVED_RE.findall(read_text(page))
                self.assertEqual(
                    len(found), 1, f"{page.name} carries exactly one Derived from: line"
                )
                self.assertEqual(
                    resolve(found[0], headings),
                    1,
                    f"{page.name} derives from one authority heading: {found[0]!r}",
                )

    def test_the_review_record_derives_from_one_heading_too(self):
        headings = authority_headings()
        found = DERIVED_RE.findall(read_text(REVIEW_PAGE))
        self.assertEqual(len(found), 1, "the review record carries one locator")
        self.assertEqual(resolve(found[0], headings), 1)

    def test_a_planted_unknown_locator_resolves_to_nothing(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = copy_tree(AS_BUILT_ROOT, temporary, "as-built")
            page = root / "gui-root.md"
            text = read_text(page).replace(
                "### 20.2 Loopback GUI control set (V7-V15)",
                "## 20.2 A heading nobody wrote",
            )
            write_text(page, text)
            planted = DERIVED_RE.findall(read_text(page))[0]
            self.assertEqual(resolve(planted, authority_headings()), 0)

    def test_a_planted_second_locator_reddens_the_count(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = copy_tree(AS_BUILT_ROOT, temporary, "as-built")
            page = root / "gui-about.md"
            text = read_text(page)
            self.assertIn("Derived from: ### 20.1 Version authority (V1-V6)", text)
            write_text(
                page,
                text.replace(
                    "Derived from: ### 20.1 Version authority (V1-V6)",
                    "Derived from: ### 20.1 Version authority (V1-V6)\n\n"
                    "Derived from: ### 20.2 Loopback GUI control set (V7-V15)",
                ),
            )
            self.assertEqual(len(DERIVED_RE.findall(read_text(page))), 2)


class FenceTraceTests(unittest.TestCase):
    def test_every_fence_line_of_every_as_built_page_traces_to_a_source(self):
        self.assertTrue(fence_lines(read_text(AS_BUILT_ROOT / "select-prompt.md")),
                        "the pages must carry fences, or this check reads nothing")
        self.assertEqual(
            untraced_fences(),
            [],
            "every fence line is byte-identical to a declared source line",
        )

    def test_the_expected_tree_holds_the_seventeen_captured_files(self):
        names = sorted(path.name for path in EXPECTED_ROOT.iterdir() if path.is_file())
        self.assertEqual(names, sorted(EXPECTED_FILES))
        self.assertEqual(
            [path.name for path in pages_of(DEMO_ROOT)],
            [],
            "the demo directory carries no design page, so no page dodges a check",
        )

    def test_a_planted_fence_character_reddens_the_trace(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = copy_tree(AS_BUILT_ROOT, temporary, "as-built")
            page = root / "generate-summary.md"
            text = read_text(page)
            planted = text.replace(
                "Generated 17 files in out for 1 hub, 1 link, 2 satellites.",
                "Generated 17 files in out for 1 hub, 1 link, 3 satellites.",
                1,
            )
            self.assertNotEqual(planted, text, "the planting must change the text")
            write_text(page, planted)
            self.assertTrue(untraced_fences(root))

    def test_a_planted_expected_byte_is_caught_by_the_demo_not_by_this_test(self):
        """The demo's diff is the guard; this test only proves it has a victim.

        The expected tree is the source the fences quote, so a drift in it must
        reach the demo's recursive diff. That run is the demo's own command; here
        the record only asserts that the two guards are not the same guard: this
        module reads the tree, the demo compares it with a fresh capture.
        """

        demo = DEMO_ROOT / "demo.py"
        text = read_text(demo)
        self.assertIn("differences(target, EXPECTED_ROOT)", text)
        self.assertIn("diff against docs/design/demo/expected", text)


class MonitoringRecordTests(unittest.TestCase):
    """The monitoring record: a capture, no fence, and a blocked rendered set.

    ``docs/design/as-built/agent-monitoring.md`` records a surface whose evidence
    is an in-process capture, so it quotes no console and no served document and
    carries no fence. Its table rows carry the three evidence classes, every
    rendered or traversal subject of it reads exactly ``blocked
    (BLK-WEB-RENDER)``, and a ``measured`` row of it may only cite a measurement
    id its own intent page declares - a record cannot mint an id.
    """

    def _verdicts(self, root=AS_BUILT_ROOT):
        """``subject -> verdict cell`` for every row of the record that has one."""

        verdicts = {}
        for line in read_text(Path(root) / MONITORING_PAGE).splitlines():
            if not line.strip().startswith("|"):
                continue
            cells = split_row(line)
            if not cells or set("".join(cells)) <= set("-: "):
                continue
            if len(cells) >= 2 and VERDICT_CELL_RE.match(cells[-1]) and cells[0]:
                verdicts[cells[0]] = cells[-1]
        return verdicts

    def _declared_measurements(self):
        rows = table_rows(read_text(MONITORING_INTENT_PAGE), MEASUREMENT_HEADER)
        self.assertTrue(rows, "the intent page must declare its measurement ids")
        return {row[0] for row in rows}

    def test_the_record_carries_no_fence_at_all(self):
        self.assertEqual(
            fences(read_text(AS_BUILT_ROOT / MONITORING_PAGE)),
            [],
            "the capture is a measurement table, not a quoted console or document",
        )

    def test_every_rendered_or_traversal_subject_reads_the_registered_code(self):
        verdicts = self._verdicts()
        self.assertTrue(verdicts, "the record must carry its verdict cells")
        for subject in AS_BUILT_RENDERED:
            with self.subTest(subject=subject):
                self.assertIn(subject, verdicts, f"{subject} must have its own row")
                self.assertEqual(
                    verdicts[subject],
                    BLOCKED_TOKEN,
                    f"{subject} may carry nothing but the registered code",
                )

    def test_every_measured_row_cites_a_measurement_its_intent_page_declares(self):
        declared = self._declared_measurements()
        page = read_text(AS_BUILT_ROOT / MONITORING_PAGE)
        cited = set(MEASUREMENT_RE.findall(page))
        self.assertTrue(cited, "the record must cite the capture it rests on")
        self.assertEqual(
            sorted(cited - declared),
            [],
            "every measurement the record cites is declared on the intent page",
        )

    def test_a_planted_measured_rendered_row_reddens(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = copy_tree(AS_BUILT_ROOT, temporary, "as-built")
            page = root / MONITORING_PAGE
            text = read_text(page)
            planted = text.replace(
                "| focus visibility (2.4.7) | the ring is painted by the theme "
                "| blocked (BLK-WEB-RENDER) |",
                "| focus visibility (2.4.7) | the ring is painted by the theme "
                "| measured |",
                1,
            )
            self.assertNotEqual(planted, text, "the planting must change the text")
            write_text(page, planted)
            verdicts = self._verdicts(root)
            self.assertEqual(verdicts["focus visibility (2.4.7)"], "measured")
            self.assertNotEqual(verdicts["focus visibility (2.4.7)"], BLOCKED_TOKEN)

    def test_a_planted_fence_reddens_the_no_fence_rule(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = copy_tree(AS_BUILT_ROOT, temporary, "as-built")
            page = root / MONITORING_PAGE
            with page.open("a", encoding="utf-8") as handle:
                handle.write("\n```text\nnot a captured line\n```\n")
            self.assertTrue(
                fences(read_text(page)),
                "a fence nobody can trace must redden this record's rule",
            )
            self.assertEqual(
                fences(read_text(AS_BUILT_ROOT / MONITORING_PAGE)), [], "baseline"
            )


class ReviewRecordTests(unittest.TestCase):
    def setUp(self):
        self.text = read_text(REVIEW_PAGE)

    def test_the_record_names_the_commit_and_the_blob_it_reviewed(self):
        self.assertIn("0794e929fe391c53577b5df56d1fb17097f61234", self.text)
        digests = SHA256_RE.findall(self.text)
        self.assertIn(
            "7176ab295f5ee80e14349ba0385a5b586d7c6da5b5581a4c71590ce7334d8b94",
            digests,
        )
        self.assertIn("2907", self.text)

    def test_the_record_records_the_three_viewport_widths(self):
        widths_section = self.text.split("## 3.")[1].split("## 4.")[0]
        for width in WIDTHS:
            with self.subTest(width=width):
                self.assertIn(width, widths_section)
        self.assertIn("80 vs 120: 0", widths_section)
        self.assertIn("80 vs 200: 0", widths_section)

    def test_the_record_carries_the_commands_and_the_observed_output(self):
        for phrase in ("git rev-parse HEAD", "exit code", "exit=0", "empty"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, self.text)

    def test_the_record_carries_a_self_guided_usability_pass(self):
        self.assertIn("self-guided usability pass", self.text.lower())
        for journey in ("J1", "J2", "J3"):
            with self.subTest(journey=journey):
                self.assertIn(journey, self.text)

    def test_every_friction_point_carries_one_permitted_disposition_and_a_code(self):
        rows = dispositions(self.text)
        self.assertGreaterEqual(len(rows), 10, "the record must carry its findings")
        for identifier, word, code in rows:
            with self.subTest(finding=identifier):
                self.assertIn(
                    word,
                    DISPOSITION_WORDS,
                    f"{identifier} carries one bolded disposition word",
                )
                self.assertIsNotNone(code, f"{identifier} names its decision code")

    def test_every_finding_cited_by_an_as_built_page_exists_in_the_record(self):
        known = {identifier for identifier, _word, _code in dispositions(self.text)}
        cited = set()
        for page in pages_of(AS_BUILT_ROOT):
            cited.update(re.findall(r"`(FR-\d+)`", read_text(page)))
        self.assertTrue(cited, "the as-built pages must cite the record's findings")
        self.assertEqual(sorted(cited - known), [], "every cited finding exists")

    def test_a_planted_row_without_a_disposition_reddens(self):
        with tempfile.TemporaryDirectory() as temporary:
            page = Path(temporary) / "review.md"
            write_text(
                page,
                self.text.replace(
                    "| **deferred**, code `ASB-DEFER-ABOUT-LINK-09`",
                    "| (undecided)",
                    1,
                ),
            )
            planted = dispositions(read_text(page))
            self.assertTrue(
                [row for row in planted if row[1] is None],
                "a row without a permitted disposition word must redden",
            )

    def test_a_planted_row_without_a_code_reddens(self):
        with tempfile.TemporaryDirectory() as temporary:
            page = Path(temporary) / "review.md"
            write_text(
                page,
                self.text.replace("ASB-ACCEPT-HELP-DEFAULT-11", "ASB-11", 1),
            )
            planted = dispositions(read_text(page))
            self.assertEqual([row for row in planted if row[2] is None][0][0], "FR-11")

    def test_the_record_states_what_is_a_judgement_and_what_is_a_check(self):
        self.assertIn("Machine assertions", self.text)
        self.assertIn("Review judgements", self.text)

    def test_the_record_claims_no_conformance(self):
        lowered = self.text.lower()
        for forbidden in ("wcag 2.2 aa is met", "conformance is demonstrated",
                          "we conform", "passes wcag"):
            with self.subTest(phrase=forbidden):
                self.assertNotIn(forbidden, lowered)


#: One figure an as-built row states about the tree: `` `744:def render_launch_page(…` ``
#: is a line anchor, and `` `Ran 70 tests` `` is a runner's own count (`F17`, `F22`).
LINE_ANCHOR = re.compile(r"`(\d+):([^`]+)`")
RAN_FIGURE = re.compile(r"`Ran (\d+) tests")
#: The file a row measures: the first path its command names, whatever its extension
#: - a page quotes `server.py` and `app.js` the same way, and a stale anchor in the
#: script is as unreadable as one in the module (`F17`).
COMMAND_MODULE = re.compile(r"([\w./-]+\.(?:py|js|css|html))`")


def line_claims(text):
    """``[(module, line, literal)]`` for every line anchor an as-built page states."""

    found = []
    for row in rows_of(text):
        module = COMMAND_MODULE.search(row[1])
        if module is None:
            continue
        for line, literal in LINE_ANCHOR.findall(row[2]):
            found.append((module.group(1), int(line), literal.strip()))
    return found


def ran_claims(text):
    """``[(modules, figure)]`` for every runner count an as-built page states."""

    found = []
    for row in rows_of(text):
        match = RAN_FIGURE.search(row[2])
        if match is None or "unittest" not in row[1]:
            continue
        modules = [name for name in re.findall(r"(test_[a-z0-9_]+)", row[1])]
        found.append((modules, int(match.group(1))))
    return found


def rows_of(text):
    """The ``(subject, command, observed)`` rows of every as-built table."""

    found = []
    for line in text.splitlines():
        if not line.startswith("| ") or line.count("|") < 4:
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) < 3 or cells[0] in ("Subject", "id") or set(cells[0]) == {"-"}:
            continue
        found.append((cells[0], cells[1], " | ".join(cells[2:])))
    return found


def stale_line_claims(text, root=REPO_ROOT):
    """The line claims whose cited line does not carry the cited text."""

    stale = []
    for module, line, literal in line_claims(text):
        path = root / module
        if not path.is_file():
            stale.append((module, line, literal))
            continue
        lines = read_text(path).splitlines()
        if line < 1 or line > len(lines):
            stale.append((module, line, literal))
            continue
        if " ".join(lines[line - 1].split()) != " ".join(literal.split()):
            stale.append((module, line, literal))
    return stale


def wrong_ran_claims(text):
    """The runner counts a page states that the runner does not collect."""

    wrong = []
    for modules, figure in ran_claims(text):
        collected = sum(
            unittest.TestLoader().loadTestsFromNames([f"tests.{module}"]).countTestCases()
            for module in modules
        )
        if collected != figure:
            wrong.append((modules, figure, collected))
    return wrong


class FigureClaimTests(unittest.TestCase):
    """`F17`: an as-built page's own figures are re-derived, not asserted twice.

    The record's "Repairs no code" is only honest while its figures are readable,
    and the third attempt falsified three of them (`744:` naming another line, and
    a `Ran 29` for a runner that collects 70) with every design module green. These
    rows read each page's anchors **back** from the tree and each runner count back
    from the runner, and each carries a plant of the shape that survived before.
    """

    #: The two lists this class compares are long; print them whole when one fails.
    maxDiff = None

    def test_every_line_an_as_built_page_cites_carries_what_it_quotes(self):
        stale = []
        for page in sorted(AS_BUILT_ROOT.glob("*.md")):
            for module, line, literal in stale_line_claims(read_text(page)):
                stale.append((page.name, module, line, literal))
        self.assertEqual(stale, [], "an as-built page quotes a line that is not there")

    def test_the_pages_cite_their_figures_at_all(self):
        """The paired control against a vacuous pass: the reading is not empty.

        Only the launch record quotes line anchors and runner counts, so this row
        asserts **what it read** rather than that every page carries a figure: the
        page it guards must be among the pages read, and the reading must be large
        enough that an empty document could not satisfy the rows above.
        """

        claims = {
            page.name: (line_claims(read_text(page)), ran_claims(read_text(page)))
            for page in sorted(AS_BUILT_ROOT.glob("*.md"))
        }
        measured = sum(len(lines) for lines, _ran in claims.values())
        self.assertGreaterEqual(measured, 20, "the as-built record cites too few lines")
        self.assertTrue(claims["launch-surface.md"][0],
                        "the launch record states no line anchor this row re-derives")
        self.assertTrue(claims["launch-surface.md"][1],
                        "the launch record states no runner count this row re-derives")

    def test_every_runner_count_is_what_the_runner_collects(self):
        wrong = []
        for page in sorted(AS_BUILT_ROOT.glob("*.md")):
            for modules, figure, collected in wrong_ran_claims(read_text(page)):
                wrong.append((page.name, modules, figure, collected))
        self.assertEqual(wrong, [], "an as-built page states a count nothing collects")

    def test_a_moved_line_reddens_the_claim(self):
        text = read_text(AS_BUILT_ROOT / "launch-surface.md")
        page_function = [row for row in line_claims(text) if "def render_launch_page" in row[2]]
        self.assertTrue(page_function, "the page states the page function's own line")
        module, line, literal = page_function[0]
        planted = text.replace(f"`{line}:{literal}`", f"`{line + 40}:{literal}`", 1)
        self.assertNotEqual(planted, text, "the plant moved the anchor")
        self.assertTrue(stale_line_claims(planted),
                        "a line anchor off by forty reddens the row")

    def test_a_wrong_runner_count_reddens_the_claim(self):
        text = read_text(AS_BUILT_ROOT / "launch-surface.md")
        claims = ran_claims(text)
        self.assertTrue(claims, "the page states a runner count")
        modules, figure = claims[0]
        # A figure no runner can collect, and one this plant cannot collide with
        # when the document itself states a small count (`RS-492`'s class).
        planted = text.replace(f"`Ran {figure} tests", f"`Ran {figure + 1000} tests", 1)
        self.assertNotEqual(planted, text, "the plant moved the count")
        self.assertTrue(wrong_ran_claims(planted),
                        "a count the runner does not collect reddens the row")


if __name__ == "__main__":
    unittest.main()
