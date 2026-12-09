"""The design deliverables: derivative artifacts, evidence classes, no claim.

Plan task ``T10a``, acceptance check section 4.12 and condition ``C13``. The
artifacts under ``docs/design/`` are derivative of the release authority: each
one names the single authority heading it derives from, states no key binding or
state string the authority does not state, and marks every checklist row with
one evidence class instead of a conformance result.

What is asserted here, and what a planted violation proves:

* **surfaces** - exactly six ``surface:`` markers, one per named surface, and
  only on the six intent pages. A seventh marker, or a marker on another page,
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
  {``measured``, ``proxy``, ``blocked (<CODE>)``}; the page carries the 55
  criterion rows it declares; the six blocked subjects read
  ``blocked (BLK-WEB-RENDER)`` and nothing else; no conformance word appears on
  a line carrying a blocked token; and every ``measured`` row names a
  measurement id declared on the page. A criterion row added or dropped reddens
  the count.

* **the surface's own verdict table** - ``CHECKLIST_HEADER`` has no surface
  column and the six blocked subjects are criterion-keyed globally, so the
  shipped monitoring surface carries its own scenario-to-verdict table on
  ``agent-monitoring.md``. Every row of that table carries one permitted token,
  every rendered subject of it reads ``blocked (BLK-WEB-RENDER)`` and nothing
  else, and every ``measured`` row of it names an id the page declares. A
  rendered subject that starts reading ``measured`` reddens.
* **the questions block** - ``questions-block.md`` records one console block, so
  it carries no ``surface:`` marker and its locator is section 11.5. The three
  templates live in the interaction guidelines, and the guide is held to the
  clause's own literals there: the marker, the question prefix, the budget
  formula, the closing line and the empty register's sentence. A paraphrase of
  any of them reddens.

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
AUTHORITY = REPO_ROOT / "old_spec" / "acpgen_and_monitor.spec"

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

# The six operator-facing surfaces, and the page that carries each one.
SURFACE_PAGES = {
    "select-prompt.md": "select-prompt",
    "generate-summary.md": "generate-summary",
    "generate-refusals.md": "generate-refusals",
    "gui-root.md": "gui-root",
    "gui-about.md": "gui-about",
    "agent-monitoring.md": "agent-monitoring",
}

COMPONENT_PAGE = "component-inventory.md"
GUIDELINE_PAGE = "interaction-guidelines.md"
CHECKLIST_PAGE = "wcag-2-2-aa-checklist.md"

# The record that draws the console, and the eight documents it draws - one box
# per served page route (`R-OG-20.1`, `RV-2`). Written here independently of the
# page, so a figure that is deleted, or that renames a document, reddens the set.
CONSOLE_PAGE = "orchestrator-console.md"
WIREFRAME_DOCUMENTS = (
    "/",
    "/runs/{id}",
    "/questions",
    "/profiles",
    "/launch",
    "/profiles/{id}",
    "/ollama",
    "/providers",
)

# The first fence of the record, and a document label inside it: a route at the
# start of a line or after the drawing's two-column gap, never an `href=` value.
FENCE_RE = re.compile(r"^```[a-z]*\n(.*?)^```", re.MULTILINE | re.DOTALL)
WIREFRAME_LABEL_RE = re.compile(r"(?:^|\s)(/[\w/{}]*)(?=\s{2,}|\s*$)")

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
    "agent-monitoring.md": "`T1c`",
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
        "recommended-marker",
        "option-row",
        "question-block",
        "model-combo-box",
        # The seven components of the orchestrator web console (`W7`, v2.4.0,
        # `RD-86`): the substrate is widened in the commit that creates the need,
        # so a page component that ships with no row here reddens.
        "refresh-toggle",
        "live-region",
        "refusal-row",
        "provider-card",
        "pin-banner",
        "confirmation-dialog",
        "web-empty-state",
        # The three components `I2b` of v2.5.0 ships (`RD-290`): the recorded
        # usage gauge of `R-OG-12.4`/`17.3`, and the two control families of
        # `R-OG-12.6`, `13.3` and `13.5`. The set is widened in the commit that
        # creates the need, so a control that ships with no row here reddens.
        "usage-gauge",
        "provider-action",
        "model-action",
        # The two components `I2b` ships that the corpus recorded nowhere
        # (`VF-5`, `RS-334`): the estimate paragraph `R-OG-12.5` renders in place
        # of a gauge, and the `Disabled: <reason>` sentence `R-OG-13.5` puts
        # beside a control that cannot act.
        "usage-estimate",
        "disabled-control",
        # The two components `I3` of v2.5.0 ships (`RD-290`): the readable
        # transcript of `R-OG-19.2`/`19.3` and the plan document of `R-OG-19.4`.
        "transcript-block",
        "plan-document",
        # The five components `I5` of v2.5.0 ships (`RD-290`): the launch surface
        # of `R-OG-20.1`, its five pickers and their default, the availability
        # sentences of `R-OG-20.4`, and the per-attempt pair `I4b` displays for
        # `R-OG-20.3`.
        "choice-column",
        "launch-form",
        "step-picker",
        "apply-to-all",
        "availability-list",
        # The one component `I6` of v2.5.0 ships: the eleven-option theme picker
        # of `R-OG-18.1` and `18.2`.
        "theme-picker",
        # The two components the v2.6.0 increments ship (`W6`, `W7`): the run
        # page's own pair table of `R-OG-20.7` and the closed "Models per role"
        # section of `R-OG-20.6`. The set is widened in the commit that creates
        # the need, so a page component that ships with no row here reddens.
        "role-pairs",
        "role-model-section",
    }
)

CHECKLIST_HEADER = ("sc", "criterion", "level", "verdict", "evidence")
VERDICT_INDEX = CHECKLIST_HEADER.index("verdict")
VERDICT_TOKEN_RE = re.compile(r"blocked \([A-Z][A-Z0-9-]+\)|measured|proxy")
PERMITTED_VERDICT_RE = re.compile(r"^(?:measured|proxy|blocked \([A-Z][A-Z0-9-]+\))$")
BLOCKED_TOKEN = "blocked (BLK-WEB-RENDER)"
MEASUREMENT_HEADER = ("id", "command", "observed")
MEASUREMENT_RE = re.compile(r"\bM\d{1,2}\b")

# The page's own scope section states it: "One row per success criterion of WCAG
# 2.2 at level A or AA: 55 rows". The count was measured by inspection and
# asserted nowhere, so it is pinned here (`RV-09`), and a planted criterion row
# reddens it. The `n/a` row carrying browser-side rebinding is not a criterion
# row, which is why the count selects on a digit-leading script column rather
# than on the table's length.
CRITERION_ROW_COUNT = 55
CRITERION_SC_RE = re.compile(r"^\d")

# The shipped monitoring surface carries its own scenario-to-verdict table: the
# checklist header has no surface column and the six blocked subjects below are
# criterion-keyed globally, so one page cannot answer for a second surface.
# ``SURFACE_HEADER`` is that table's header, and ``SURFACE_RENDERED`` names the
# subjects no in-process capture can reach - each of them reads
# ``blocked (BLK-WEB-RENDER)`` and nothing else. A rendered subject that starts
# reading ``measured`` reddens.
SURFACE_PAGE = "agent-monitoring.md"
SURFACE_HEADER = ("subject", "what is rendered", "verdict", "evidence")
SURFACE_VERDICT_INDEX = SURFACE_HEADER.index("verdict")
SURFACE_EVIDENCE_INDEX = SURFACE_HEADER.index("evidence")
SURFACE_RENDERED = (
    "contrast (1.4.3)",
    "non-text contrast (1.4.11)",
    "200 percent text (1.4.4)",
    "focus visibility (2.4.7)",
    "screen-reader traversal (4.1.2)",
    "target size (2.5.8)",
    "hover and press rendering",
    "the live tail's painted lines",
)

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

# The five sentences the console's only script writes when a provider, model or
# launch action answers, quoted with the trailing space each carries in
# `app.js`: the error tone of a web action (`VF-5`, `RS-334`). The guide must
# quote every one of them, so an action answer that changes its wording reddens
# here and a guide that drops a row reddens too.
SCRIPT_PATH = REPO_ROOT / "orchestration" / "web" / "assets" / "app.js"
WEB_ACTION_SENTENCES = (
    "The provider action answered ",
    "The model action answered ",
    "The launch answered ",
    "The action could not act: ",
    "The launch could not act: ",
)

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


def as_built_pages(root=DESIGN_ROOT):
    """The as-built pages on disk, by file name.

    Measured here rather than imported from `test_design_asbuilt`: a test module
    may import the standard library and a first-party package, never a sibling
    test module (`tests/test_suite_size.py`), so the registry this class asserts
    is the directory's own, not the other module's tuple.
    """

    return sorted(path.name for path in (Path(root) / "as-built").glob("*.md") if path.is_file())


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


def wireframe_documents(root=DESIGN_ROOT):
    """The document labels the console record draws, read from its first fence.

    A drawing is the record's only statement of which documents the console
    serves, so it is read rather than trusted: a box deleted from the fence takes
    its document out of the set (`RV-2`).
    """

    text = read_text(Path(root) / CONSOLE_PAGE)
    fences = FENCE_RE.findall(text)
    if not fences:
        raise AssertionError(f"{CONSOLE_PAGE} must draw its wireframes in a fence")
    labels = set()
    for line in fences[0].splitlines():
        labels.update(match.group(1) for match in WIREFRAME_LABEL_RE.finditer(line))
    return labels


def served_page_routes():
    """The page routes the console serves, from its own route table.

    Resolved against `orchestration.web.server.ROUTE_TABLE` rather than against a
    second prose list, so a wireframe naming a document the build does not serve
    reddens here instead of shipping as a drawing of nothing.
    """

    from orchestration.web import server

    return {
        path
        for path, methods, kind, _content_type in server.ROUTE_TABLE
        if "GET" in methods and kind.startswith("page")
    }


class SurfaceMarkerTests(unittest.TestCase):
    def test_exactly_six_markers_name_the_six_surfaces(self):
        markers = surface_markers()
        self.assertEqual(
            len(markers),
            6,
            "docs/design/ carries exactly six surface: markers, one per surface",
        )
        self.assertEqual(
            {name for _page, name in markers},
            set(SURFACE_PAGES.values()),
            "the six markers name the six declared surfaces",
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

    def test_a_planted_seventh_marker_reddens_the_count_and_the_set(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = copy_design(temporary)
            self.assertEqual(len(surface_markers(root)), 6, "baseline before planting")
            with (root / "gui-root.md").open("a", encoding="utf-8") as handle:
                handle.write("\nsurface: extra-panel\n")
            planted = surface_markers(root)
            self.assertEqual(len(planted), 7, "a seventh marker must redden the count")
            self.assertNotEqual(
                {name for _page, name in planted},
                set(SURFACE_PAGES.values()),
                "a seventh surface must redden the set equality",
            )

    def test_a_planted_marker_on_another_page_reddens_the_set(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = copy_design(temporary)
            baseline = surface_markers(root)
            self.assertEqual(len(baseline), 6, "baseline before planting")
            as_built = root / "as-built"
            as_built.mkdir(exist_ok=True)  # T10b may already have created it
            (as_built / "planted-surface.md").write_text(
                "# as-built\n\nsurface: gui-root\n", encoding="utf-8"
            )
            markers = surface_markers(root)
            self.assertEqual(
                len(markers),
                len(baseline) + 1,
                "surface: is reserved for the six intent pages; an as-built page "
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

    def test_every_web_action_sentence_is_quoted_verbatim(self):
        """`VF-5`, `RS-334`: the error tone of a web action, in both directions.

        The five sentences are the script's own, so this row reads them back out
        of `app.js` before it reads the guide: a wording that drifts in the
        script reddens, and a guide that stops quoting one reddens as well.
        """

        script = read_text(SCRIPT_PATH)
        self.assertTrue(script, "the script must be readable before this compares")
        for sentence in WEB_ACTION_SENTENCES:
            with self.subTest(sentence=sentence):
                self.assertIn(sentence, script, "the script still writes this sentence")
        guide = read_text(DESIGN_ROOT / GUIDELINE_PAGE)
        missing = [sentence for sentence in WEB_ACTION_SENTENCES if sentence not in guide]
        self.assertEqual(
            missing, [], "every web action sentence is quoted verbatim in the guide"
        )

    def test_a_dropped_web_action_row_reddens_the_same_check(self):
        # The paired control: the guide with the launch refusal's row removed.
        with tempfile.TemporaryDirectory() as temporary:
            root = copy_design(temporary)
            page = root / GUIDELINE_PAGE
            rewrite(page, "The launch could not act: ", "<redacted for the control>")
            guide = read_text(page)
            missing = [s for s in WEB_ACTION_SENTENCES if s not in guide]
            self.assertEqual(missing, ["The launch could not act: "])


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

    def _criterion_rows(self, root=DESIGN_ROOT):
        """The criterion rows of the checklist; the `n/a` rebinding row is not one."""

        return [row for row in self._rows(root) if CRITERION_SC_RE.match(row[0])]

    def test_the_checklist_carries_the_declared_criterion_rows(self):
        self.assertEqual(
            len(self._criterion_rows()),
            CRITERION_ROW_COUNT,
            "the page declares 55 criterion rows; one added or dropped reddens here",
        )
        # The control: the `4.1.1` row the page deliberately omits, planted back,
        # moves the count, so the equality above reads the table and not a literal.
        with tempfile.TemporaryDirectory() as temporary:
            root = copy_design(temporary)
            rewrite(
                root / CHECKLIST_PAGE,
                "\n\n## 4. What this page is not",
                "\n| 4.1.1 | Parsing | A | proxy | WCAG 2.2 removed this criterion, "
                "so this row is a plant |\n\n## 4. What this page is not",
            )
            self.assertEqual(
                len(self._criterion_rows(root)),
                CRITERION_ROW_COUNT + 1,
                "a criterion row the page does not carry must redden the count",
            )
            self.assertIn("4.1.1", [row[0] for row in self._criterion_rows(root)])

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


class SurfaceVerdictTableTests(unittest.TestCase):
    """The shipped monitoring surface answers for itself, not by the checklist.

    ``CHECKLIST_HEADER`` has no surface column and the six ``BLOCKED_SUBJECTS``
    are criterion-keyed globally, so a page that reads the checklist header
    cannot record a second surface's evidence. ``agent-monitoring.md`` therefore
    carries its own scenario-to-verdict table, and this class asserts it with
    the same three evidence classes, the same registered block code and the same
    planted-violation discipline as the checklist checks.
    """

    def _rows(self, root=DESIGN_ROOT):
        rows = table_rows(read_text(Path(root) / SURFACE_PAGE), SURFACE_HEADER)
        self.assertTrue(rows, "the surface verdict table must be found")
        for row in rows:
            self.assertEqual(
                len(row),
                len(SURFACE_HEADER),
                f"a surface row carries one cell per column: {row[:1]}",
            )
        return rows

    def _measurements(self, root=DESIGN_ROOT):
        rows = table_rows(read_text(Path(root) / SURFACE_PAGE), MEASUREMENT_HEADER)
        self.assertTrue(rows, "the page must declare its measurement ids")
        return {row[0] for row in rows}

    def _uncited_measured(self, root=DESIGN_ROOT):
        declared = self._measurements(root)
        uncited = []
        for row in self._rows(root):
            if row[SURFACE_VERDICT_INDEX] != "measured":
                continue
            cited = set(MEASUREMENT_RE.findall(row[SURFACE_EVIDENCE_INDEX]))
            if not cited or not cited <= declared:
                uncited.append(row[0])
        return uncited

    def test_every_row_carries_exactly_one_permitted_verdict_token(self):
        for row in self._rows():
            with self.subTest(subject=row[0]):
                tokens = VERDICT_TOKEN_RE.findall(" | ".join(row))
                self.assertEqual(
                    len(tokens), 1, f"one verdict token per row, found {tokens}"
                )
                self.assertTrue(
                    PERMITTED_VERDICT_RE.match(row[SURFACE_VERDICT_INDEX]),
                    f"the verdict cell is one permitted token: {row[SURFACE_VERDICT_INDEX]!r}",
                )

    def test_every_rendered_subject_is_pinned_to_the_registered_code(self):
        verdicts = {row[0]: row[SURFACE_VERDICT_INDEX] for row in self._rows()}
        for subject in SURFACE_RENDERED:
            with self.subTest(subject=subject):
                self.assertIn(subject, verdicts, f"{subject} must have its own row")
                self.assertEqual(
                    verdicts[subject],
                    BLOCKED_TOKEN,
                    f"{subject} is a rendered subject and may carry nothing else",
                )

    def test_the_page_declares_at_least_one_measured_row_and_one_proxy_row(self):
        verdicts = [row[SURFACE_VERDICT_INDEX] for row in self._rows()]
        self.assertIn("measured", verdicts, "the capture must be recorded as evidence")
        self.assertIn("proxy", verdicts, "a structural stand-in is a proxy, not a claim")

    def test_every_measured_row_names_a_declared_measurement(self):
        self.assertTrue(self._measurements(), "the measurement ids must be declared")
        self.assertEqual(
            self._uncited_measured(),
            [],
            "every measured row of the surface table names a declared measurement",
        )

    def test_a_planted_measured_rendered_row_reddens(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = copy_design(temporary)
            page = root / SURFACE_PAGE
            rewrite(
                page,
                "| screen-reader traversal (4.1.2) | the name, role and value an "
                "assistive technology announces | blocked (BLK-WEB-RENDER) |",
                "| screen-reader traversal (4.1.2) | the name, role and value an "
                "assistive technology announces | measured |",
            )
            verdicts = {row[0]: row[SURFACE_VERDICT_INDEX] for row in self._rows(root)}
            self.assertEqual(
                verdicts["screen-reader traversal (4.1.2)"],
                "measured",
                "the planting must change the verdict cell",
            )
            self.assertNotEqual(
                verdicts["screen-reader traversal (4.1.2)"],
                BLOCKED_TOKEN,
                "a rendered subject that stops reading blocked must redden the pin",
            )

    def test_a_planted_measured_row_without_a_measurement_reddens(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = copy_design(temporary)
            page = root / SURFACE_PAGE
            rewrite(
                page,
                "| window and pane structure |",
                "| window and pane structure (uncited) |",
            )
            rewrite(
                page,
                "| the title, the minimum size, the panes, the tabs and the action "
                "strip as built | measured | M14 prints the title,",
                "| the title, the minimum size, the panes, the tabs and the action "
                "strip as built | measured | the capture prints the title,",
            )
            self.assertEqual(
                self._uncited_measured(root),
                ["window and pane structure (uncited)"],
                "a measured row with no declared measurement must redden",
            )

    def test_a_planted_conformance_word_on_a_blocked_row_reddens(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = copy_design(temporary)
            page = root / SURFACE_PAGE
            rewrite(
                page,
                "| contrast (1.4.3) | the contrast of every label and pane surface "
                "| blocked (BLK-WEB-RENDER) |",
                "| contrast (1.4.3) | the contrast of every label and pane surface "
                "| blocked (BLK-WEB-RENDER) | measured on the host, so the row is met |",
            )
            conflicts = conformance_conflicts(read_text(page))
            self.assertTrue(
                conflicts, "a conformance word on a blocked line must redden the scan"
            )
            self.assertEqual(
                conformance_conflicts(read_text(DESIGN_ROOT / SURFACE_PAGE)),
                [],
            )


class QuestionsBlockTests(unittest.TestCase):
    """The questions block's registration: templates in the guide, rows in the set.

    ``questions-block.md`` is a record of one console block, not an intent page
    for a surface, so it carries no ``surface:`` marker and its locator is
    section 11.5. The three templates live in the interaction guidelines, and
    this class holds the guide to the clause's own literals: the marker, the
    question prefix, the budget formula, the closing line and the empty
    register's sentence. A guide that stops quoting one of them reddens.
    """

    BLOCK_SECTION = "### 3.4 "
    BLOCK_LITERALS = (
        " (recommended)",
        "Q{j}/{n} ",
        "80 - len(prefix) - 14",
        "Answer through the operator_delegate in the primary thread; nothing is"
        " answered from this command.",
        "No open questions for RUN.",
    )

    def _flattened_section(self, root=DESIGN_ROOT):
        text = read_text(Path(root) / GUIDELINE_PAGE)
        return WHITESPACE_RE.sub(" ", section(text, self.BLOCK_SECTION))

    def test_the_guide_draws_the_block_with_the_clause_literals(self):
        flattened = self._flattened_section()
        for literal in self.BLOCK_LITERALS:
            with self.subTest(literal=literal):
                self.assertIn(
                    literal,
                    flattened,
                    "the guide quotes the clause's own literal, not a paraphrase",
                )

    def test_the_guide_draws_three_fenced_templates(self):
        text = read_text(DESIGN_ROOT / GUIDELINE_PAGE)
        block = section(text, self.BLOCK_SECTION)
        self.assertEqual(
            block.count("```text"),
            3,
            "three templates: the header, the question line and the option rows",
        )

    def test_the_block_page_carries_no_surface_marker_and_resolves_once(self):
        page = DESIGN_ROOT / "questions-block.md"
        self.assertEqual(
            markers_of(page), [], "a surface: marker is reserved for intent pages"
        )
        found = locators(read_text(page))
        self.assertEqual(len(found), 1, "one locator, and it is section 11.5")
        self.assertEqual(resolve(found[0], authority_headings()), 1)

    def test_the_three_block_components_are_declared(self):
        for name in ("recommended-marker", "option-row", "question-block"):
            with self.subTest(component=name):
                self.assertIn(
                    name,
                    COMPONENT_NAMES,
                    "the block's components are declared, not invented in prose",
                )

    def test_a_planted_paraphrase_of_the_marker_reddens(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = copy_design(temporary)
            page = root / GUIDELINE_PAGE
            text = read_text(page)
            self.assertIn("(recommended)", text, "baseline before planting")
            Path(page).write_text(
                text.replace("(recommended)", "[recommended]"), encoding="utf-8"
            )
            flattened = self._flattened_section(root)
            missing = [
                literal for literal in self.BLOCK_LITERALS if literal not in flattened
            ]
            self.assertEqual(
                missing,
                [" (recommended)"],
                "a paraphrased marker must redden the literal check",
            )


class RegistryTests(unittest.TestCase):
    """The three registries: one entry per surface, and the counts the plan moves.

    The three dicts are the only machine-readable list of what this directory
    covers, so their sizes are asserted rather than left to prose: a surface that
    lands without its entry, or an entry that names a page nobody wrote, reddens
    here as well as in the checks above.
    """

    def test_the_three_registries_carry_the_declared_sizes(self):
        self.assertEqual(
            len(SURFACE_PAGES), 6, "six intent pages, one per operator-facing surface"
        )
        self.assertEqual(
            len(as_built_pages()), 9, "nine as-built pages, one marker each"
        )
        self.assertEqual(
            len(SHIPPED_SURFACES), 4, "four of the six surfaces ship today"
        )

    def test_every_registered_page_is_a_written_page(self):
        for page_name in SURFACE_PAGES:
            with self.subTest(page=page_name):
                self.assertTrue(
                    (DESIGN_ROOT / page_name).is_file(), f"{page_name} must exist"
                )
        for page_name in as_built_pages():
            with self.subTest(page=f"as-built/{page_name}"):
                self.assertTrue(
                    (DESIGN_ROOT / "as-built" / page_name).is_file(),
                    f"as-built/{page_name} must exist",
                )

    def test_every_pinned_and_recorded_page_is_a_declared_surface(self):
        self.assertEqual(
            sorted(set(SHIPPED_SURFACES) - set(SURFACE_PAGES)),
            [],
            "a pin on a page no registry declares is a dead claim",
        )
        # The index, the renderer record and the launch surface are as-built pages
        # without an intent page of their own, and they are excluded by name
        # rather than by pattern, so a new page cannot dodge the check by looking
        # like one. The launch surface answers for `R-OG-20.1` of
        # `spec/orchestrator_gui.md`, which is the request document and not one of
        # the authority's six operator-facing surfaces (`VF-6`, `RS-335`).
        self.assertEqual(
            sorted(
                set(as_built_pages())
                - set(SURFACE_PAGES)
                - {"index.md", "transcript-renderer.md", "launch-surface.md"}
            ),
            [],
            "every other as-built page answers for a declared surface",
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


class WireframeTests(unittest.TestCase):
    """`RV-2`, `TN-2`: the eight drawings are declared, resolved and regenerated.

    The plan's `I5` cell names the `/launch` wireframe as a deliverable. It
    shipped, and nothing regenerated it: cutting twenty lines out of
    `orchestrator-console.md` left the corpus green, the same "declared, not
    guarded" class as `VF-5`/`VF-6`. The set is read from the fence, compared with
    this module's own tuple, and resolved against the route table the console
    serves.
    """

    def setUp(self):
        self.drawn = wireframe_documents()
        self.served = served_page_routes()

    def test_the_eight_documents_of_the_record_are_drawn(self):
        self.assertEqual(
            sorted(self.drawn),
            sorted(WIREFRAME_DOCUMENTS),
            "one drawing per served document, and no drawing for a document nobody serves",
        )

    def test_every_drawn_document_is_a_route_the_console_serves(self):
        self.assertTrue(self.served, "the route table must be read before it is compared")
        self.assertEqual(
            sorted(self.drawn - self.served),
            [],
            "a wireframe naming a route the build does not serve draws nothing",
        )

    def test_a_deleted_wireframe_reddens_the_set(self):
        # The paired control, the review's own plant: the `/launch` figure is cut
        # out of a copy of the record and the set loses that document alone.
        with tempfile.TemporaryDirectory() as temporary:
            root = copy_design(temporary)
            page = root / CONSOLE_PAGE
            text = read_text(page)
            start = text.index("\n/launch ")
            end = text.index("\n/profiles/{id}")
            self.assertLess(start, end, "the cut must stay inside the fence")
            Path(page).write_text(text[:start] + text[end:], encoding="utf-8")
            planted = wireframe_documents(root)
        self.assertNotIn("/launch", planted)
        self.assertEqual(set(WIREFRAME_DOCUMENTS) - planted, {"/launch"})
        self.assertNotEqual(sorted(planted), sorted(WIREFRAME_DOCUMENTS))


if __name__ == "__main__":
    unittest.main()
