"""The design deliverables: derivative artifacts, evidence classes, no claim.

Plan task ``T10a``, acceptance check section 4.12 and condition ``C13``. The
artifacts under ``docs/design/`` are derivative of the release authority: each
one names the single authority heading it derives from, states no key binding or
state string the authority does not state, and marks every checklist row with
one evidence class instead of a conformance result.

What is asserted here, and what a planted violation proves:

* **surfaces** - exactly five ``surface:`` markers, one per named surface, and
  only on the five intent pages. A sixth marker, or a marker on another page,
  changes the count and reddens. Each page carries the words "design intent",
  and a page whose surface ships names the task that landed it and may not fall
  back to the unshipped label.
* **derivation** - every artifact except the index carries exactly one
  ``Derived from:`` locator, and that locator resolves to exactly one heading of
  ``spec/acpgen_and_monitor.spec``. A second locator, an unknown heading or a
  duplicated heading reddens.
* **components** - the component names of the inventory equal a declared set,
  and none of the seven state cells of a row is empty.
* **tone** - every ``Error: `` template the two console surfaces emit is quoted
  verbatim in the interaction guidelines, so an emitted refusal that the guide
  does not quote reddens.
* **checklist** - every row carries exactly one verdict token from
  {``measured``, ``proxy``, ``blocked (<CODE>)``}; the six blocked subjects read
  ``blocked (BLK-WEB-RENDER)`` and nothing else; no conformance word appears on
  a line carrying a blocked token; and every ``measured`` row names a
  measurement id declared on the page.

* **key map** - the shortcut map's keys for the ``select`` prompt equal the key
  set Part B section 7 freezes. That equality was skipped while ``T1b-1a`` had
  not written the section; it is evaluated now, in both directions, so a key the
  guide binds and the authority omits reddens, and a key the authority freezes
  and the guide drops reddens as well.

Every control below works on a temporary copy of ``docs/design/`` (and, for the
heading resolution, of the authority): the repository tree is never modified.
"""

import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

DESIGN_ROOT = REPO_ROOT / "docs" / "design"
AUTHORITY = REPO_ROOT / "spec" / "acpgen_and_monitor.spec"

# The three console modules whose ``Error: `` templates the tone guide quotes.
CONSOLE_MODULES = (
    REPO_ROOT / "acpgen" / "selection.py",
    REPO_ROOT / "acpgen" / "presentation.py",
    REPO_ROOT / "acpgen" / "generate.py",
)

# The index states no design claim, so it is the one page without a
# ``Derived from:`` locator. It is excluded by name, never by pattern, so a new
# page cannot dodge the check by looking like an index.
INDEX_PAGE = "README.md"

# The five operator-facing surfaces, and the page that carries each one.
SURFACE_PAGES = {
    "select-prompt.md": "select-prompt",
    "generate-summary.md": "generate-summary",
    "generate-refusals.md": "generate-refusals",
    "gui-root.md": "gui-root",
    "gui-about.md": "gui-about",
}

COMPONENT_PAGE = "component-inventory.md"
GUIDELINE_PAGE = "interaction-guidelines.md"
CHECKLIST_PAGE = "wcag-2-2-aa-checklist.md"

SURFACE_MARKER_RE = re.compile(r"^surface:\s*(\S+)\s*$", re.MULTILINE)
DERIVED_RE = re.compile(r"^Derived from:\s*(.+?)\s*$", re.MULTILINE)
HEADING_RE = re.compile(r"^#{1,6} ")
WHITESPACE_RE = re.compile(r"\s+")

# The label every intent page carries, so a reader of one page alone cannot
# mistake it for an as-built record.
INTENT_LABEL = "design intent"

# The pages whose surface ships today, pinned to the task that landed it. They
# may not carry the unshipped label any more: a page claiming that a shipped
# surface is unshipped is a live contradiction, not a stale phrase.
SHIPPED_SURFACES = {
    "select-prompt.md": "`T6`",
    "gui-root.md": "`T5`",
    "gui-about.md": "`T5`",
}
UNSHIPPED_LABEL = "surface not shipped"

# Words that would turn an evidence class into a conformance result.
CONFORMANCE_WORD_RE = re.compile(r"\b(?:met|pass|conforms)\b", re.IGNORECASE)

COMPONENT_HEADER = (
    "component",
    "shipped",
    "default",
    "hover",
    "focus",
    "active",
    "disabled",
    "error",
    "loading",
)
STATE_COLUMNS = COMPONENT_HEADER[2:]

COMPONENT_NAMES = frozenset(
    {
        "table",
        "header-row",
        "row",
        "cell-null",
        "status-word",
        "summary-line",
        "empty-state",
        "error-line",
        "finding-row",
        "filter-field",
        "selection-marker",
        "key-hint",
        "page-title",
        "nav-link",
        "about-entry",
        "refusal-body",
    }
)

CHECKLIST_HEADER = ("sc", "criterion", "level", "verdict", "evidence")
VERDICT_INDEX = CHECKLIST_HEADER.index("verdict")
VERDICT_TOKEN_RE = re.compile(r"blocked \([A-Z][A-Z0-9-]+\)|measured|proxy")
PERMITTED_VERDICT_RE = re.compile(r"^(?:measured|proxy|blocked \([A-Z][A-Z0-9-]+\))$")
BLOCKED_TOKEN = "blocked (BLK-WEB-RENDER)"
MEASUREMENT_HEADER = ("id", "command", "observed")
MEASUREMENT_RE = re.compile(r"\bM\d{1,2}\b")

# The six subjects BLK-WEB-RENDER denies, and the row that carries each one.
# Screen-reader traversal sits on 4.1.2, the criterion of the accessible name,
# role and value; browser-side rebinding is not a WCAG criterion at all and is
# carried by the row the authority's own section 20.3 names it in.
BLOCKED_SUBJECTS = {
    "1.4.3": "contrast",
    "1.4.11": "non-text contrast",
    "1.4.4": "200 percent text",
    "1.4.10": "320 px reflow",
    "4.1.2": "screen-reader traversal",
    "n/a": "browser-side rebinding",
}

# The whole phrases the checklist must state about its own evidence classes.
EVIDENCE_CLASS_PHRASES = (
    "evidence classes",
    "not a conformance score",
    "not claimed",
)

ERROR_CALL_RE = re.compile(
    r'(?:raise errors\.\w+Error\(|_fail\()\s*"([A-Z][A-Z0-9_]+)"\s*,\s*'
    r'(f?"(?:[^"\\]|\\.)*")'
)
SURFACE_ERROR_CODE_RE = re.compile(r"^(?:SELECTION_|INTERACTIVE_|GENERATE_)")
TEMPLATE_QUOTE_FLOOR = 10

# The key map of Part B section 7, as the checklist reads it: the heading that
# opens the block, the header of its key table, and the backticked key tokens.
SECTION_7_HEADING = "## 7. Table selection"
KEY_MAP_HEADER = ("key", "effect in the prompt")
SHORTCUT_HEADER = ("key or gesture", "surface", "effect", "status")
PROMPT_SURFACE = "the `select` prompt"
KEY_TOKEN_RE = re.compile(r"`([^`]+)`")


def read_text(path):
    """Return the text of ``path`` decoded as UTF-8."""

    return Path(path).read_text(encoding="utf-8")


def design_pages(root=DESIGN_ROOT):
    """Every markdown page under ``root``, sorted, as absolute paths."""

    return sorted(path for path in Path(root).rglob("*.md") if path.is_file())


def surface_markers(root=DESIGN_ROOT):
    """Every ``surface:`` marker under ``root`` as ``(page name, marker value)``."""

    found = []
    for path in design_pages(root):
        for value in SURFACE_MARKER_RE.findall(read_text(path)):
            found.append((path.name, value))
    return found


def markers_of(page):
    """The ``surface:`` marker values of one page, in order."""

    return SURFACE_MARKER_RE.findall(read_text(page))


def locators(text):
    """The ``Derived from:`` locators of one page's text, in order."""

    return DERIVED_RE.findall(text)


def normalise_heading(text):
    """Normalise a heading for comparison: inline backticks dropped, spaces collapsed.

    The locator of a design artifact is the authority heading with its inline
    backticks removed, so that a heading carrying code (`## 7. Table selection
    (`select`)`) can be cited on one markdown line without nesting code spans.
    """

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


def section(text, startswith):
    """The lines of the section opened by the heading that starts with ``startswith``.

    The section ends at the next heading of the same or a higher level, so the
    key map of Part B section 7 is read without the sections around it.
    """

    lines = text.splitlines()
    start = None
    for index, line in enumerate(lines):
        if line.startswith(startswith):
            start = index
            break
    if start is None:
        raise AssertionError(f"no heading starts with {startswith!r}")
    level = len(lines[start]) - len(lines[start].lstrip("#"))
    end = len(lines)
    for index in range(start + 1, len(lines)):
        if not lines[index].startswith("#"):
            continue
        if len(lines[index]) - len(lines[index].lstrip("#")) <= level:
            end = index
            break
    return "\n".join(lines[start:end])


def key_map_keys(text):
    """The keys the authority's Part B section 7 freezes, as a set."""

    rows = table_rows(section(text, SECTION_7_HEADING), KEY_MAP_HEADER)
    if not rows:
        raise AssertionError("the key map of section 7 must be found")
    keys = set()
    for row in rows:
        keys.update(KEY_TOKEN_RE.findall(row[0]))
    return keys


def shortcut_map_keys(text, surface=PROMPT_SURFACE):
    """The keys the interaction guidelines bind on one surface, as a set."""

    rows = table_rows(text, SHORTCUT_HEADER)
    if not rows:
        raise AssertionError("the shortcut map must be found")
    keys = set()
    for row in rows:
        if row[1] != surface:
            continue
        keys.update(KEY_TOKEN_RE.findall(row[0]))
    return keys


def conformance_conflicts(text):
    """Every line of ``text`` that carries a blocked token and a conformance word."""

    conflicts = []
    for number, line in enumerate(text.splitlines(), start=1):
        if BLOCKED_TOKEN not in line:
            continue
        if CONFORMANCE_WORD_RE.search(line):
            conflicts.append(f"line {number}: {line.strip()}")
    return conflicts


def error_templates(modules=CONSOLE_MODULES):
    """Every ``Error: `` message template the console surfaces raise, in order.

    The templates are re-derived from the code on every run, so a message added
    to one of the three modules reddens the tone-guide check until the guide
    quotes it. Only the codes of the two surfaces are taken; a presentation
    contract violation is an assertion failure, not a designed refusal.
    """

    templates = []
    for path in modules:
        for code, literal in ERROR_CALL_RE.findall(read_text(path)):
            if not SURFACE_ERROR_CODE_RE.match(code):
                continue
            text = literal
            if text.startswith("f"):
                text = text[1:]
            templates.append(text[1:-1])
    return templates


def copy_design(workspace):
    """Copy ``docs/design/`` into ``workspace`` and return the copy's root."""

    target = Path(workspace) / "design"
    shutil.copytree(DESIGN_ROOT, target)
    return target


def rewrite(path, old, new):
    """Replace ``old`` by ``new`` in ``path``, requiring exactly one occurrence."""

    text = read_text(path)
    if text.count(old) != 1:
        raise AssertionError(f"{path} carries {text.count(old)} occurrences of {old!r}")
    Path(path).write_text(text.replace(old, new), encoding="utf-8")
    return Path(path)


class SurfaceMarkerTests(unittest.TestCase):
    def test_exactly_five_markers_name_the_five_surfaces(self):
        markers = surface_markers()
        self.assertEqual(
            len(markers),
            5,
            "docs/design/ carries exactly five surface: markers, one per surface",
        )
        self.assertEqual(
            {name for _page, name in markers},
            set(SURFACE_PAGES.values()),
            "the five markers name the five declared surfaces",
        )
        for page_name, expected in SURFACE_PAGES.items():
            with self.subTest(page=page_name):
                page = DESIGN_ROOT / page_name
                self.assertTrue(page.is_file(), f"{page_name} must exist")
                self.assertEqual(
                    markers_of(page),
                    [expected],
                    f"{page_name} carries exactly one marker, and it names it",
                )

    def test_every_intent_page_states_its_design_intent(self):
        for page_name in SURFACE_PAGES:
            with self.subTest(page=page_name):
                self.assertIn(
                    INTENT_LABEL,
                    read_text(DESIGN_ROOT / page_name).lower(),
                    f"{page_name} must label itself 'design intent'",
                )

    def test_a_shipped_surface_is_pinned_and_never_called_unshipped(self):
        for page_name, landing_task in SHIPPED_SURFACES.items():
            with self.subTest(page=page_name):
                text = read_text(DESIGN_ROOT / page_name)
                self.assertIn(
                    landing_task,
                    text,
                    f"{page_name} names the task that landed its surface",
                )
                self.assertIn(
                    "shipped", text.lower(), f"{page_name} states that its surface ships"
                )
                self.assertNotIn(
                    UNSHIPPED_LABEL,
                    text.lower(),
                    f"{page_name} may not claim that a shipped surface is unshipped",
                )

    def test_a_planted_unshipped_label_on_a_shipped_page_reddens(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = copy_design(temporary)
            page = root / "gui-root.md"
            self.assertNotIn(
                UNSHIPPED_LABEL, read_text(page).lower(), "baseline before planting"
            )
            rewrite(
                page,
                "**Design intent, shipped in `T5` (`8f7dca8`).**",
                "**Design intent - surface not shipped.**",
            )
            self.assertIn(
                UNSHIPPED_LABEL,
                read_text(page).lower(),
                "a shipped page that falls back to the unshipped label must redden",
            )

    def test_a_planted_sixth_marker_reddens_the_count_and_the_set(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = copy_design(temporary)
            self.assertEqual(len(surface_markers(root)), 5, "baseline before planting")
            with (root / "gui-root.md").open("a", encoding="utf-8") as handle:
                handle.write("\nsurface: extra-panel\n")
            planted = surface_markers(root)
            self.assertEqual(len(planted), 6, "a sixth marker must redden the count")
            self.assertNotEqual(
                {name for _page, name in planted},
                set(SURFACE_PAGES.values()),
                "a sixth surface must redden the set equality",
            )

    def test_a_planted_marker_on_another_page_reddens_the_set(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = copy_design(temporary)
            baseline = surface_markers(root)
            self.assertEqual(len(baseline), 5, "baseline before planting")
            as_built = root / "as-built"
            as_built.mkdir(exist_ok=True)  # T10b may already have created it
            (as_built / "planted-surface.md").write_text(
                "# as-built\n\nsurface: gui-root\n", encoding="utf-8"
            )
            markers = surface_markers(root)
            self.assertEqual(
                len(markers),
                len(baseline) + 1,
                "surface: is reserved for the five intent pages; an as-built page "
                "carries as-built: instead",
            )
            self.assertEqual(
                [name for _page, name in markers].count("gui-root"),
                2,
                "the planted page duplicates a declared surface name",
            )


class DerivationTests(unittest.TestCase):
    def test_every_artifact_carries_one_locator_resolving_to_one_heading(self):
        headings = authority_headings()
        self.assertTrue(headings, "the authority must carry headings")
        pages = [page for page in design_pages() if page.name != INDEX_PAGE]
        self.assertGreaterEqual(
            len(pages),
            8,
            "a floor, not a total: T10b adds its own as-built pages and its own "
            "review record, and each of those carries one locator too",
        )
        for page in pages:
            with self.subTest(page=page.name):
                found = locators(read_text(page))
                self.assertEqual(
                    len(found), 1, f"{page.name} carries exactly one Derived from: line"
                )
                self.assertEqual(
                    resolve(found[0], headings),
                    1,
                    f"{page.name} derives from one authority heading: {found[0]!r}",
                )

    def test_the_index_carries_no_locator_and_no_marker(self):
        text = read_text(DESIGN_ROOT / INDEX_PAGE)
        self.assertEqual(locators(text), [], "the index states no derivation")
        self.assertEqual(markers_of(DESIGN_ROOT / INDEX_PAGE), [], "and no surface")

    def test_a_planted_second_locator_reddens_the_count(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = copy_design(temporary)
            page = root / "gui-root.md"
            rewrite(
                page,
                "\nDerived from: ### 20.2 Loopback GUI control set (V7-V15)",
                "\nDerived from: ### 20.3 What stays unproven"
                "\n\nDerived from: ### 20.2 Loopback GUI control set (V7-V15)",
            )
            self.assertEqual(
                len(locators(read_text(page))),
                2,
                "two locators must redden the single-locator check",
            )

    def test_a_planted_unknown_locator_resolves_to_nothing(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = copy_design(temporary)
            page = root / "gui-root.md"
            rewrite(page, "### 20.2 Loopback GUI control set (V7-V15)", "## 20.2 A heading nobody wrote")
            planted = locators(read_text(page))[0]
            self.assertEqual(
                resolve(planted, authority_headings()), 0, "an unknown heading resolves to nothing"
            )

    def test_a_planted_duplicate_authority_heading_resolves_to_two(self):
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary)
            spec = workspace / "authority.spec"
            shutil.copyfile(AUTHORITY, spec)
            locator = locators(read_text(DESIGN_ROOT / "generate-refusals.md"))[0]
            self.assertEqual(resolve(locator, authority_headings(spec)), 1, "baseline")
            with spec.open("a", encoding="utf-8") as handle:
                handle.write("\n## 5. CLI commands\n")
            self.assertEqual(
                resolve(locator, authority_headings(spec)),
                2,
                "a duplicated heading must redden the exactly-one resolution",
            )


class ComponentInventoryTests(unittest.TestCase):
    def _rows(self, root=DESIGN_ROOT):
        rows = table_rows(read_text(Path(root) / COMPONENT_PAGE), COMPONENT_HEADER)
        self.assertTrue(rows, "the inventory table must be found")
        for row in rows:
            self.assertEqual(
                len(row),
                len(COMPONENT_HEADER),
                f"a row carries one cell per column: {row[:1]}",
            )
        return rows

    def test_component_names_equal_the_declared_set(self):
        names = [row[0].strip("`") for row in self._rows()]
        self.assertEqual(
            sorted(names),
            sorted(COMPONENT_NAMES),
            "the inventory lists exactly the declared components, once each",
        )

    def test_every_state_cell_is_present_and_not_empty(self):
        rows = self._rows()
        for row in rows:
            for offset, column in enumerate(STATE_COLUMNS):
                with self.subTest(component=row[0], state=column):
                    cell = row[2 + offset]
                    self.assertTrue(
                        cell.strip(),
                        f"{row[0]} must record its {column} state, not leave it blank",
                    )
                    self.assertNotEqual(
                        cell.strip(), "-", f"{row[0]} must record its {column} state in words"
                    )

    def test_a_planted_blank_state_cell_reddens(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = copy_design(temporary)
            page = root / COMPONENT_PAGE
            rewrite(page, "| not applicable (a header is never dimmed) |", "|  |")
            blank = [
                (row[0], cell)
                for row in self._rows(root)
                for cell in row[2:]
                if not cell.strip()
            ]
            self.assertTrue(blank, "an empty state cell must redden the inventory check")

    def test_a_planted_extra_component_reddens_the_set_equality(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = copy_design(temporary)
            page = root / COMPONENT_PAGE
            planted = (
                "| toast | no | a message that fades | not applicable (plain ASCII, no pointer) "
                "| not applicable (no focusable toast) | not applicable (plain ASCII, no pointer) "
                "| not applicable (a toast is never disabled) | not applicable (a toast carries no "
                "error state) | not applicable (a toast is not deferred) |"
            )
            rewrite(
                page,
                "\n\n## 3. Deliberate omissions",
                f"\n{planted}\n\n## 3. Deliberate omissions",
            )
            names = {row[0].strip("`") for row in self._rows(root)}
            self.assertNotEqual(
                names, set(COMPONENT_NAMES), "an undeclared component must redden the set"
            )
            self.assertIn("toast", names)


class ToneGuideTests(unittest.TestCase):
    def test_every_emitted_error_template_is_quoted_verbatim(self):
        templates = error_templates()
        distinct = sorted(set(templates))
        self.assertGreaterEqual(
            len(distinct),
            TEMPLATE_QUOTE_FLOOR,
            "the extraction must find the emitted templates, or the check is vacuous",
        )
        guide = read_text(DESIGN_ROOT / GUIDELINE_PAGE)
        missing = [template for template in distinct if template not in guide]
        self.assertEqual(
            missing,
            [],
            "every Error: template of the two console surfaces is quoted verbatim",
        )

    def test_a_planted_refusal_missing_from_the_guide_reddens(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = copy_design(temporary)
            page = root / GUIDELINE_PAGE
            rewrite(page, "{MODEL_FILE} is missing.", "<redacted for the control>")
            guide = read_text(page)
            missing = [template for template in set(error_templates()) if template not in guide]
            self.assertEqual(
                missing,
                ["{MODEL_FILE} is missing."],
                "a template the guide no longer quotes must redden the check",
            )


class ChecklistTests(unittest.TestCase):
    def _rows(self, root=DESIGN_ROOT):
        rows = table_rows(read_text(Path(root) / CHECKLIST_PAGE), CHECKLIST_HEADER)
        self.assertTrue(rows, "the checklist table must be found")
        for row in rows:
            self.assertEqual(
                len(row),
                len(CHECKLIST_HEADER),
                f"a checklist row carries one cell per column: {row[:1]}",
            )
        return rows

    def _measurements(self, root=DESIGN_ROOT):
        rows = table_rows(read_text(Path(root) / CHECKLIST_PAGE), MEASUREMENT_HEADER)
        self.assertTrue(rows, "the measurement table must be found")
        return {row[0] for row in rows}

    def test_every_row_carries_exactly_one_permitted_verdict_token(self):
        for row in self._rows():
            with self.subTest(sc=row[0]):
                tokens = VERDICT_TOKEN_RE.findall(" | ".join(row))
                self.assertEqual(
                    len(tokens), 1, f"one verdict token per row, found {tokens}"
                )
                self.assertTrue(
                    PERMITTED_VERDICT_RE.match(row[VERDICT_INDEX]),
                    f"the verdict cell is one permitted token: {row[VERDICT_INDEX]!r}",
                )

    def test_the_six_blocked_subjects_are_pinned_to_the_blocked_token(self):
        verdicts = {row[0]: row[VERDICT_INDEX] for row in self._rows()}
        for sc, subject in BLOCKED_SUBJECTS.items():
            with self.subTest(subject=subject):
                self.assertIn(sc, verdicts, f"{subject} must have its own row")
                self.assertEqual(
                    verdicts[sc],
                    BLOCKED_TOKEN,
                    f"{subject} is denied by BLK-WEB-RENDER and may carry nothing else",
                )

    def test_no_conformance_word_sits_beside_a_blocked_token(self):
        for page in design_pages():
            with self.subTest(page=page.name):
                self.assertEqual(
                    conformance_conflicts(read_text(page)),
                    [],
                    f"{page.name} carries no conformance word on a blocked line",
                )

    def _uncited_measured(self, root=DESIGN_ROOT):
        """The ``measured`` rows that name no declared measurement id.

        A row is uncited when it names no id at all, or names one the page does
        not declare: both make the evidence class a label rather than a result.
        """

        declared = self._measurements(root)
        evidence = CHECKLIST_HEADER.index("evidence")
        uncited = []
        for row in self._rows(root):
            if row[VERDICT_INDEX] != "measured":
                continue
            cited = set(MEASUREMENT_RE.findall(row[evidence]))
            if not cited or not cited <= declared:
                uncited.append(row[0])
        return uncited

    def test_every_measured_row_names_a_declared_measurement(self):
        self.assertTrue(self._measurements(), "the measurement ids must be declared")
        self.assertEqual(
            self._uncited_measured(),
            [],
            "every measured row names the command that measured it",
        )

    def test_the_page_states_evidence_classes_and_claims_no_conformance(self):
        text = read_text(DESIGN_ROOT / CHECKLIST_PAGE)
        opening = WHITESPACE_RE.sub(" ", text.split("## 1.")[0]).lower()
        for phrase in EVIDENCE_CLASS_PHRASES:
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, opening, "the heading states its evidence classes")

    def test_a_planted_second_verdict_token_reddens(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = copy_design(temporary)
            page = root / CHECKLIST_PAGE
            rewrite(
                page,
                "| 2.2.1 | Timing Adjustable | A | proxy |",
                "| 2.2.1 | Timing Adjustable | A | proxy, measured |",
            )
            offending = [
                row[0]
                for row in self._rows(root)
                if len(VERDICT_TOKEN_RE.findall(" | ".join(row))) != 1
            ]
            self.assertEqual(
                offending, ["2.2.1"], "a row carrying two tokens must redden the check"
            )

    def test_a_planted_conformance_word_beside_a_blocked_token_reddens(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = copy_design(temporary)
            page = root / CHECKLIST_PAGE
            rewrite(
                page,
                "| 1.4.4 | Resize Text | AA | blocked (BLK-WEB-RENDER) |",
                "| 1.4.4 | Resize Text | AA | blocked (BLK-WEB-RENDER) | this one is met by the layout |",
            )
            self.assertTrue(
                conformance_conflicts(read_text(page)),
                "a conformance word on a blocked line must redden the scan",
            )
            self.assertEqual(conformance_conflicts(read_text(DESIGN_ROOT / CHECKLIST_PAGE)), [])

    def test_a_planted_shipped_claim_on_a_blocked_subject_reddens(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = copy_design(temporary)
            page = root / CHECKLIST_PAGE
            rewrite(
                page,
                "| 1.4.3 | Contrast (Minimum) | AA | blocked (BLK-WEB-RENDER) |",
                "| 1.4.3 | Contrast (Minimum) | AA | proxy |",
            )
            verdicts = {row[0]: row[VERDICT_INDEX] for row in self._rows(root)}
            self.assertNotEqual(
                verdicts["1.4.3"],
                BLOCKED_TOKEN,
                "a blocked subject that stops reading blocked must redden the pin",
            )

    def test_a_planted_measured_row_without_a_measurement_reddens(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = copy_design(temporary)
            page = root / CHECKLIST_PAGE
            rewrite(
                page,
                "the help page exits 0 and is complete without an input device (M2). The pages",
                "the help page exits 0 and is complete without an input device. The pages",
            )
            self.assertEqual(
                self._uncited_measured(root),
                ["2.1.1"],
                "a measured row with no declared measurement must redden",
            )


class KeyMapEqualityTests(unittest.TestCase):
    """C13: the shortcut map's key set equals the key map of Part B section 7.

    The handover of ``T10a`` is discharged here. The row was skipped while
    ``T1b-1a`` had not frozen section 7, because there was no set to compare
    against; now both sides exist and the comparison runs in both directions.
    """

    def setUp(self):
        self.authority = read_text(AUTHORITY)
        self.guide = read_text(DESIGN_ROOT / GUIDELINE_PAGE)

    def test_the_shortcut_map_equals_the_key_set_of_part_b_section_7(self):
        keys = key_map_keys(self.authority)
        self.assertEqual(
            len(keys), 7, f"section 7 freezes seven keys, not {sorted(keys)}"
        )
        self.assertTrue(shortcut_map_keys(self.guide), "the guide binds the prompt")
        self.assertEqual(shortcut_map_keys(self.guide), keys)

    def test_the_guide_binds_every_frozen_key_and_no_other(self):
        rows = [
            row
            for row in table_rows(self.guide, SHORTCUT_HEADER)
            if row[1] == PROMPT_SURFACE
        ]
        self.assertEqual(len(rows), 6, "six prompt rows, one per named gesture")
        covered = set()
        for row in rows:
            covered.update(KEY_TOKEN_RE.findall(row[0]))
        self.assertEqual(covered, key_map_keys(self.authority))

    def test_a_planted_eighth_key_in_the_authority_reddens(self):
        planted = self.authority.replace(
            "| `Esc` | returns without writing `acp_model.yaml` |",
            "| `Esc` | returns without writing `acp_model.yaml` |\n"
            "| `F1` | prints the key hints again |",
            1,
        )
        self.assertNotEqual(planted, self.authority, "the planting must change the text")
        self.assertEqual(key_map_keys(planted) - key_map_keys(self.authority), {"F1"})
        self.assertNotEqual(shortcut_map_keys(self.guide), key_map_keys(planted))

    def test_a_key_the_guide_drops_reddens(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = copy_design(temporary)
            page = root / GUIDELINE_PAGE
            rewrite(page, "| `Down` |", "| `PgDn` |")
            guide = read_text(page)
            self.assertEqual(shortcut_map_keys(guide) - key_map_keys(self.authority), {"PgDn"})
            self.assertNotEqual(shortcut_map_keys(guide), key_map_keys(self.authority))

    def test_a_missing_key_table_reddens_instead_of_passing_over_nothing(self):
        planted = self.authority.replace(SECTION_7_HEADING, "## 7. Renamed section", 1)
        with self.assertRaises(AssertionError):
            key_map_keys(planted)


if __name__ == "__main__":
    unittest.main()
