"""The component version: one string, three declarations, no derivation.

``T1b-3`` is the agreement test the authority's ``C11`` condition requires now
that ``T1b-2`` wrote the coupling rule. Three places state the component version,
and this module reads all three and compares the derived strings:

* the Part A header table's ``Component version`` cell, located as the row that
  carries the ``(Part A`` annotation - the authority holds one such row per part,
  so the row count stays asserted at two and the annotation picks the row - and
  required to sit inside the block the Part A heading opens, so a row that drifted
  into another part's text is not read as this part's declaration;
* the literal embedded in section ``16.12``, located **by heading** and read out
  of the block that heading opens, so a line elsewhere in the file carrying the
  same assignment shape cannot stand in for it;
* ``orchestration/__init__.py``'s module-level ``__version__``, read with
  :func:`ast.parse` - parsed, never imported and never pattern-matched.

The comparison is :func:`disagreements`, a pure function over two texts. Three
planted-violation meta tests copy a text into :mod:`tempfile` and move one
declaration at a time; three more attack the locators, and each of those must
redden on **cardinality or scope** rather than on a first match that happens to
carry the right value - a duplicated section heading, a second ``Component
version`` row, and a row moved out of the part block its heading opens.

**What this module may not do.** It never asks the release reader of
``orchestration/delivery.py`` for a number: an agreement test that derived the
value instead of reading the declaration would prove nothing about the
declaration, and ``V5`` forbids a test that equates the component to the
*release*. It also carries no version numeral of its own - a value typed here
would be a fourth declaration, and the next bump would have to edit the test that
is supposed to catch the bump. Both prohibitions are self-scans over this file's
own source, and each has a positive control: a temp copy of this module carrying
a planted numeral, one of them split across adjacent literals so only the parsed
constant shows it, and a temp copy carrying a planted read of the release reader.
A check that cannot redden is not a check.
"""

import ast
import re
import shutil
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
AUTHORITY = REPO_ROOT / "old_spec" / "acpgen_and_monitor.spec"
MODULE = REPO_ROOT / "orchestration" / "__init__.py"

# The header row key, the two annotations that tell the two rows apart, and the
# number of rows the authority must keep: one per part, no more, no fewer.
COMPONENT_KEY = "Component version"
PART_A_ANNOTATION = "(Part A"
PART_B_ANNOTATION = "(Part B"
ROW_CARDINALITY = 2

# The heading that opens each part of the file, matched by its own level so the
# block it opens ends at the next heading of that level or higher - which is the
# part's preamble, where its header table sits.
PART_HEADING_RE = re.compile(r"^(#{1,6})\s+Part (A|B)\b")

# The heading that owns the embedded literal, matched by its section number at
# the start of a heading line; ANY_HEADING_RE is what closes the block again.
SECTION_HEADING_RE = re.compile(r"^(#{1,6})\s+16\.12(?=\s|$)")
ANY_HEADING_RE = re.compile(r"^(#{1,6})\s")
ROW_PREFIX_RE = re.compile(r"^\|\s*" + COMPONENT_KEY + r"\s*\|")

# The embedded form as the authority writes it: an attribute assigned a quoted
# literal inside the block. The attribute name is also the module's own.
MODULE_ATTRIBUTE = "__version__"
EMBEDDED_LITERAL_RE = re.compile(r'__version__\s*=\s*"([^"]+)"')

# A version numeral: three dot-separated digit groups, not part of a longer one.
NUMERAL_RE = re.compile(r"(?<![\d.])\d+\.\d+\.\d+(?![\d.])")

# The identifiers this module must never name. Both are assembled from parts, so
# the guard carries neither token and can scan its own source honestly.
FORBIDDEN_READER_NAME = "spec" + "_release"
FORBIDDEN_TOKEN_NAME = "RELEASE" + "_TOKEN"
DELIVERY_MODULE = "delivery"
ORCHESTRATION_PACKAGE = "orchestration"

# The three source labels: one per declaration, used in every finding this module
# produces so a red names the declaration that moved.
PART_A_LABEL = "Part A `Component version` cell"
EMBEDDED_LABEL = "section 16.12 embedded literal"
MODULE_LABEL = "orchestration/__init__.py `__version__`"


def component_rows(spec_text):
    """The ``Component version`` rows of ``spec_text`` as ``(line, value cell)``."""

    rows = []
    for number, line in enumerate(spec_text.splitlines(), start=1):
        if not ROW_PREFIX_RE.match(line):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        rows.append((number, cells[1] if len(cells) > 1 else ""))
    return rows


def part_header_blocks(spec_text):
    """The 1-based first and last line of the header block each part heading opens.

    The block runs from the part heading to the next heading of the same or a
    higher level, so it is the part's preamble - the block that carries the
    header table with the ``Component version`` row, and nothing after it.
    """

    lines = spec_text.splitlines()
    blocks = {}
    for index, line in enumerate(lines):
        heading = PART_HEADING_RE.match(line)
        if not heading:
            continue
        level = len(heading.group(1))
        last = len(lines)
        for later in range(index + 1, len(lines)):
            other = ANY_HEADING_RE.match(lines[later])
            if other and len(other.group(1)) <= level:
                last = later
                break
        blocks.setdefault(heading.group(2), []).append((index + 1, last))
    return blocks


def part_a_component_token(spec_text):
    """The Part A cell's first token, plus every locator problem found on the way.

    Returns ``(token or None, problems)``. The row is **not** the first row with
    the key: the authority carries one such row per part, so the locator counts
    the rows, requires exactly one carrier per annotation, requires that carrier
    to sit inside the block the part's own heading opens, and only then reads the
    cell of the ``(Part A`` row.
    """

    problems = []
    rows = component_rows(spec_text)
    if len(rows) != ROW_CARDINALITY:
        problems.append(
            f"{PART_A_LABEL}: expected {ROW_CARDINALITY} `{COMPONENT_KEY}` rows "
            f"in the authority, found {len(rows)} at lines "
            f"{[number for number, _ in rows]}"
        )
    carriers = {}
    for annotation in (PART_A_ANNOTATION, PART_B_ANNOTATION):
        found = [(number, cell) for number, cell in rows if annotation in cell]
        carriers[annotation] = found
        if len(found) != 1:
            problems.append(
                f"{PART_A_LABEL}: expected exactly one `{COMPONENT_KEY}` row "
                f"annotated `{annotation}`, found {len(found)} at lines "
                f"{[number for number, _ in found]}"
            )
    blocks = part_header_blocks(spec_text)
    for part, annotation in (("A", PART_A_ANNOTATION), ("B", PART_B_ANNOTATION)):
        spans = blocks.get(part, [])
        if len(spans) != 1:
            problems.append(
                f"{PART_A_LABEL}: expected exactly one heading opening Part "
                f"{part}'s header block, found {len(spans)} at lines "
                f"{[first for first, _ in spans]}"
            )
            continue
        first, last = spans[0]
        inside = [
            (number, cell) for number, cell in rows if first <= number <= last
        ]
        if len(inside) != 1:
            problems.append(
                f"{PART_A_LABEL}: expected exactly one `{COMPONENT_KEY}` row "
                f"inside the block Part {part}'s heading opens (lines {first}-"
                f"{last}), found {len(inside)} at lines "
                f"{[number for number, _ in inside]}"
            )
        elif annotation not in inside[0][1]:
            problems.append(
                f"{PART_A_LABEL}: the row inside Part {part}'s header block is not "
                f"annotated `{annotation}`"
            )
    annotated = carriers[PART_A_ANNOTATION]
    if len(annotated) != 1:
        return None, problems
    number, cell = annotated[0]
    tokens = cell.split()
    if not tokens:
        problems.append(f"{PART_A_LABEL}: the cell at line {number} is empty")
        return None, problems
    return tokens[0], problems


def section_16_12_literal(spec_text):
    """The literal embedded in section 16.12, located by its heading.

    Returns ``(literal or None, problems)``. The heading is matched by number, not
    by position, and the literal is read only inside the block that heading opens
    and the next heading of the same or a higher level closes. A second heading
    reddens the cardinality check instead of being resolved by first match.
    """

    problems = []
    lines = spec_text.splitlines()
    headings = [
        (index, len(match.group(1)))
        for index, line in enumerate(lines)
        if (match := SECTION_HEADING_RE.match(line))
    ]
    if len(headings) != 1:
        problems.append(
            f"{EMBEDDED_LABEL}: expected exactly one heading for section 16.12, "
            f"found {len(headings)} at lines "
            f"{[index + 1 for index, _ in headings]}"
        )
        return None, problems
    index, level = headings[0]
    block = []
    for line in lines[index + 1:]:
        match = ANY_HEADING_RE.match(line)
        if match and len(match.group(1)) <= level:
            break
        block.append(line)
    literals = [
        match.group(1)
        for line in block
        for match in EMBEDDED_LITERAL_RE.finditer(line)
    ]
    if len(literals) != 1:
        problems.append(
            f"{EMBEDDED_LABEL}: expected exactly one `{MODULE_ATTRIBUTE}` literal "
            f"in the block the section 16.12 heading opens, found {len(literals)}"
        )
        return None, problems
    return literals[0], problems


def module_version(module_text):
    """The module-level ``__version__`` string literal of ``module_text``, via AST.

    Returns ``(literal or None, problems)``. Comments, docstrings and other text
    carrying the assignment shape are invisible here because the text is parsed,
    and an implicitly concatenated literal is joined by the parser before it is
    read.
    """

    problems = []
    try:
        tree = ast.parse(module_text)
    except SyntaxError as error:
        problems.append(f"{MODULE_LABEL}: the text is not parseable ({error.msg})")
        return None, problems
    assignments = []
    for node in tree.body:
        if isinstance(node, ast.Assign):
            targets, value = node.targets, node.value
        elif isinstance(node, ast.AnnAssign) and node.value is not None:
            targets, value = [node.target], node.value
        else:
            continue
        if not any(
            isinstance(target, ast.Name) and target.id == MODULE_ATTRIBUTE
            for target in targets
        ):
            continue
        if isinstance(value, ast.Constant) and isinstance(value.value, str):
            assignments.append((node.lineno, value.value))
        else:
            problems.append(
                f"{MODULE_LABEL}: the assignment at line {node.lineno} is not a "
                "string literal, so the single source of truth is not readable"
            )
    if len(assignments) != 1:
        problems.append(
            f"{MODULE_LABEL}: expected exactly one module-level "
            f"`{MODULE_ATTRIBUTE}` assignment, found {len(assignments)} at lines "
            f"{[number for number, _ in assignments]}"
        )
        return None, problems
    return assignments[0][1], problems


def disagreements(spec_text, module_text):
    """Every way the three component-version declarations fail to agree.

    An empty list is agreement, and agreement is only reachable when all three
    locators resolved uniquely: a text without an anchor is reported as a finding
    of its own rather than skipped, so a decapitated spec cannot read as
    agreement. Otherwise every pair that differs contributes one finding naming
    both declarations and both values.
    """

    findings = []
    readings = []
    for label, (value, problems) in (
        (PART_A_LABEL, part_a_component_token(spec_text)),
        (EMBEDDED_LABEL, section_16_12_literal(spec_text)),
        (MODULE_LABEL, module_version(module_text)),
    ):
        findings.extend(problems)
        readings.append((label, value))
    for index, (label, value) in enumerate(readings):
        if value is None:
            continue
        for other_label, other in readings[index + 1:]:
            if other is None or other == value:
                continue
            findings.append(
                f"{label} reads {value!r} but {other_label} reads {other!r}"
            )
    return findings


def numeral_literals_in_text(source):
    """Every version numeral written in ``source`` as contiguous text."""

    return [match.group(0) for match in NUMERAL_RE.finditer(source)]


def numeral_literals_in_constants(source):
    """Every version numeral carried by a string constant of ``source``.

    The parser folds adjacent literals into one constant, so a numeral split
    across two of them is found here and nowhere in the raw text.
    """

    found = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            found.extend(
                match.group(0) for match in NUMERAL_RE.finditer(node.value)
            )
    return found


def numeral_literals(source):
    """Both numeral scans, deduplicated: what this module may never carry."""

    return sorted(
        set(numeral_literals_in_text(source))
        | set(numeral_literals_in_constants(source))
    )


def delivery_imports(source):
    """Every import in ``source`` that reaches the release reader's module."""

    found = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.ImportFrom):
            if (node.module or "").split(".")[0] != ORCHESTRATION_PACKAGE:
                continue
            if any(alias.name == DELIVERY_MODULE for alias in node.names):
                found.append(ast.unparse(node))
        elif isinstance(node, ast.Import):
            if any(
                alias.name == DELIVERY_MODULE
                or alias.name.endswith("." + DELIVERY_MODULE)
                for alias in node.names
            ):
                found.append(ast.unparse(node))
    return found


def release_reads(source):
    """Every read of the release reader or the release token in ``source``.

    Four shapes, because four shapes would otherwise slip through: a bare name, an
    attribute, an imported name, and a string constant - the last one so a
    ``getattr`` on a literal cannot borrow the reader's name unseen.
    """

    names = (FORBIDDEN_READER_NAME, FORBIDDEN_TOKEN_NAME)
    found = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Name) and node.id in names:
            found.append(node.id)
        elif isinstance(node, ast.Attribute) and node.attr in names:
            found.append(ast.unparse(node))
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            for alias in node.names:
                if alias.name in names:
                    found.append(ast.unparse(node))
        elif isinstance(node, ast.Constant) and isinstance(node.value, str):
            if any(name in node.value for name in names):
                found.append(node.value)
    return found


def this_module_source():
    """This file's own source text, which both self-scans read."""

    return Path(__file__).resolve().read_text(encoding="utf-8")


def component_token():
    """The Part A token of the authority this file sits beside, or a failure.

    The controls of this module plant a violation in a copy of the tree, where the
    locator may legitimately refuse to resolve; the refusal is then reported here
    rather than surfacing later as an attribute error on ``None``.
    """

    token, problems = part_a_component_token(AUTHORITY.read_text(encoding="utf-8"))
    if token is None or problems:
        raise AssertionError(f"the Part A locator did not resolve: {problems}")
    return token


def embedded_literal():
    """The section 16.12 literal of this file's authority, or a failure."""

    literal, problems = section_16_12_literal(AUTHORITY.read_text(encoding="utf-8"))
    if literal is None or problems:
        raise AssertionError(f"the section 16.12 locator did not resolve: {problems}")
    return literal


def planted_copy(testcase, planted):
    """A temp copy of this module with ``planted`` appended, read back from disk."""

    root = Path(tempfile.mkdtemp(prefix="component-version-self-"))
    testcase.addCleanup(shutil.rmtree, root, True)
    copy = root / Path(__file__).name
    copy.write_text(this_module_source() + planted, encoding="utf-8", newline="\n")
    return copy.read_text(encoding="utf-8")


def bumped(numeral):
    """A numeral that differs from ``numeral``, computed so no literal is typed.

    A typed alternative would be a fourth declaration of the value under test, so
    the head of the numeral is incremented instead and the rest is kept.
    """

    head, separator, rest = numeral.partition(".")
    if not separator or not rest or not head.isdigit():
        raise AssertionError(f"{numeral!r} is not a dot-separated numeral")
    return f"{int(head) + 1}{separator}{rest}"


def replace_once(testcase, text, needle, replacement):
    """``text`` with its single ``needle`` replaced, or a hard failure.

    The count is asserted because a plant that silently matched nothing would
    leave the control green for the wrong reason.
    """

    testcase.assertEqual(
        text.count(needle), 1, f"the plant needs exactly one occurrence of {needle!r}"
    )
    return text.replace(needle, replacement, 1)


class AgreementTests(unittest.TestCase):
    """The three declarations in this tree, and the readers that resolve them."""

    def test_the_three_sources_agree_in_this_tree(self):
        findings = disagreements(
            AUTHORITY.read_text(encoding="utf-8"), MODULE.read_text(encoding="utf-8")
        )

        self.assertEqual(findings, [])

    def test_the_authority_keeps_one_component_version_row_per_part(self):
        spec_text = AUTHORITY.read_text(encoding="utf-8")
        rows = component_rows(spec_text)
        blocks = part_header_blocks(spec_text)

        self.assertEqual(len(rows), ROW_CARDINALITY)
        for annotation in (PART_A_ANNOTATION, PART_B_ANNOTATION):
            carriers = [cell for _, cell in rows if annotation in cell]
            self.assertEqual(len(carriers), 1, f"one row annotated `{annotation}`")
        part_b_cell = next(cell for _, cell in rows if PART_B_ANNOTATION in cell)
        self.assertNotIn(
            PART_A_ANNOTATION,
            part_b_cell,
            "a row carrying both annotations would make the Part A locator ambiguous",
        )
        for part in ("A", "B"):
            with self.subTest(part=part):
                self.assertEqual(len(blocks.get(part, [])), 1)
                first, last = blocks[part][0]
                inside = [
                    cell
                    for number, cell in rows
                    if first <= number <= last
                ]
                self.assertEqual(
                    len(inside),
                    1,
                    f"exactly one row inside Part {part}'s header block",
                )

    def test_the_part_a_locator_reads_the_first_token_of_the_annotated_cell(self):
        spec_text = AUTHORITY.read_text(encoding="utf-8")

        token, problems = part_a_component_token(spec_text)

        self.assertEqual(problems, [])
        self.assertIsNotNone(token)
        self.assertTrue(
            NUMERAL_RE.fullmatch(token), f"{token!r} is not a version numeral"
        )
        cells = [
            cell
            for _, cell in component_rows(spec_text)
            if PART_A_ANNOTATION in cell
        ]
        self.assertTrue(cells[0].startswith(token + " "), "the token opens the cell")
        self.assertIn(PART_A_ANNOTATION, cells[0])

    def test_the_section_locator_reads_by_heading_not_by_line_position(self):
        spec_text = AUTHORITY.read_text(encoding="utf-8")
        literal, problems = section_16_12_literal(spec_text)
        self.assertEqual(problems, [])

        padded = "Padding line that opens no heading.\n" * 500 + spec_text

        self.assertEqual(section_16_12_literal(padded), (literal, []))

    def test_the_section_locator_ignores_an_earlier_decoy_literal(self):
        spec_text = AUTHORITY.read_text(encoding="utf-8")
        literal = embedded_literal()
        lines = spec_text.splitlines()
        heading = next(
            index for index, line in enumerate(lines) if SECTION_HEADING_RE.match(line)
        )
        decoy = f'    the attribute reads {MODULE_ATTRIBUTE} = "{bumped(literal)}"'

        planted = "\n".join(lines[:heading] + [decoy] + lines[heading:])

        self.assertIn(bumped(literal), planted)
        self.assertEqual(section_16_12_literal(planted), (literal, []))

    def test_the_module_reader_parses_and_ignores_a_commented_decoy(self):
        module_text = MODULE.read_text(encoding="utf-8")
        token, problems = module_version(module_text)
        self.assertEqual(problems, [])

        decoy = f'# {MODULE_ATTRIBUTE} = "{bumped(token)}"'
        planted = replace_once(
            self,
            module_text,
            f'{MODULE_ATTRIBUTE} = "{token}"',
            f'{decoy}\n{MODULE_ATTRIBUTE} = "{token}"',
        )

        self.assertIn(decoy, planted)
        self.assertEqual(module_version(planted), (token, []))

    def test_the_module_reader_joins_an_implicitly_concatenated_literal(self):
        module_text = MODULE.read_text(encoding="utf-8")
        token, _ = module_version(module_text)
        head, separator, rest = token.partition(".")

        planted = replace_once(
            self,
            module_text,
            f'{MODULE_ATTRIBUTE} = "{token}"',
            f'{MODULE_ATTRIBUTE} = "{head}" "{separator}{rest}"',
        )

        self.assertNotIn(
            token, numeral_literals_in_text(planted), "the plant is split in the text"
        )
        self.assertEqual(module_version(planted), (token, []))

    def test_a_missing_anchor_reddens_instead_of_reading_as_agreement(self):
        spec_text = AUTHORITY.read_text(encoding="utf-8")
        module_text = MODULE.read_text(encoding="utf-8")
        token, _ = part_a_component_token(spec_text)
        literal, _ = section_16_12_literal(spec_text)
        self.assertEqual(token, literal)

        rows = component_rows(spec_text)
        part_a_line = next(
            number for number, cell in rows if PART_A_ANNOTATION in cell
        )
        without_row = "\n".join(
            line
            for index, line in enumerate(spec_text.splitlines(), start=1)
            if index != part_a_line
        )
        heading = next(
            index
            for index, line in enumerate(spec_text.splitlines())
            if SECTION_HEADING_RE.match(line)
        )
        lines = spec_text.splitlines()
        without_heading = "\n".join(lines[:heading] + lines[heading + 1:])

        controls = {
            "no Part A row": (without_row, module_text),
            "no section heading": (without_heading, module_text),
            "no module literal": (
                spec_text,
                replace_once(
                    self,
                    module_text,
                    f'{MODULE_ATTRIBUTE} = "{token}"',
                    f'component_version = "{token}"',
                ),
            ),
        }
        for name, (mutant_spec, mutant_module) in controls.items():
            with self.subTest(control=name):
                findings = disagreements(mutant_spec, mutant_module)
                self.assertNotEqual(findings, [])
                self.assertTrue(
                    any("expected" in finding for finding in findings),
                    f"{name}: the red must come from a locator, not from a value",
                )


class PlantedViolationTests(unittest.TestCase):
    """One source moves at a time; the agreement must redden every time."""

    def setUp(self):
        self.spec_text = AUTHORITY.read_text(encoding="utf-8")
        self.module_text = MODULE.read_text(encoding="utf-8")
        self.token = component_token()
        self.bumped = bumped(self.token)
        self.assertEqual(disagreements(self.spec_text, self.module_text), [])

    def test_a_part_a_cell_bumped_alone_reddens_the_agreement(self):
        rows = component_rows(self.spec_text)
        part_a_line = next(
            number for number, cell in rows if PART_A_ANNOTATION in cell
        )
        lines = self.spec_text.splitlines()
        lines[part_a_line - 1] = replace_once(
            self, lines[part_a_line - 1], self.token, self.bumped
        )

        findings = disagreements("\n".join(lines), self.module_text)

        self.assertEqual(len(findings), 2, findings)
        for finding in findings:
            self.assertIn(PART_A_LABEL, finding)
            self.assertIn(self.bumped, finding)

    def test_a_module_bumped_alone_reddens_the_agreement(self):
        mutated = replace_once(
            self,
            self.module_text,
            f'{MODULE_ATTRIBUTE} = "{self.token}"',
            f'{MODULE_ATTRIBUTE} = "{self.bumped}"',
        )

        findings = disagreements(self.spec_text, mutated)

        self.assertEqual(len(findings), 2, findings)
        for finding in findings:
            self.assertIn(MODULE_LABEL, finding)
            self.assertIn(self.bumped, finding)

    def test_a_section_literal_bumped_alone_reddens_the_agreement(self):
        mutated = replace_once(
            self,
            self.spec_text,
            f'{MODULE_ATTRIBUTE} = "{self.token}"',
            f'{MODULE_ATTRIBUTE} = "{self.bumped}"',
        )

        findings = disagreements(mutated, self.module_text)

        self.assertEqual(len(findings), 2, findings)
        for finding in findings:
            self.assertIn(EMBEDDED_LABEL, finding)
            self.assertIn(self.bumped, finding)

    def test_a_duplicated_heading_reddens_on_locator_cardinality(self):
        lines = self.spec_text.splitlines()
        heading = next(
            index for index, line in enumerate(lines) if SECTION_HEADING_RE.match(line)
        )
        planted = "\n".join(
            lines[: heading + 1] + [lines[heading]] + lines[heading + 1:]
        )
        self.assertEqual(len(section_16_12_literal(planted)[1]), 1)

        findings = disagreements(planted, self.module_text)

        self.assertEqual(len(findings), 1, findings)
        self.assertIn("expected exactly one heading for section 16.12", findings[0])
        self.assertIn("found 2", findings[0])

    def test_a_second_component_row_reddens_on_locator_cardinality(self):
        rows = component_rows(self.spec_text)
        part_a_line = next(
            number for number, cell in rows if PART_A_ANNOTATION in cell
        )
        part_a_row = self.spec_text.splitlines()[part_a_line - 1]
        planted = self.spec_text + "\n" + part_a_row + "\n"

        doubled = [
            cell for _, cell in component_rows(planted) if PART_A_ANNOTATION in cell
        ]
        self.assertEqual(len(doubled), 2)
        self.assertEqual(
            len({cell.split()[0] for cell in doubled}),
            1,
            "the planted row carries the same numeral, so only cardinality can redden",
        )

        findings = disagreements(planted, self.module_text)

        self.assertEqual(len(findings), 2, findings)
        self.assertIn(f"expected {ROW_CARDINALITY}", findings[0])
        self.assertIn("found 3", findings[0])
        self.assertIn(f"annotated `{PART_A_ANNOTATION}`", findings[1])
        self.assertIn("found 2", findings[1])

    def test_a_row_moved_out_of_its_part_block_reddens_the_heading_scope(self):
        rows = component_rows(self.spec_text)
        part_a_line = next(
            number for number, cell in rows if PART_A_ANNOTATION in cell
        )
        lines = self.spec_text.splitlines()
        moved = lines[part_a_line - 1]
        without = lines[: part_a_line - 1] + lines[part_a_line:]
        planted = "\n".join(without + [moved]) + "\n"

        counts = [
            len([cell for _, cell in component_rows(planted) if annotation in cell])
            for annotation in (PART_A_ANNOTATION, PART_B_ANNOTATION)
        ]
        self.assertEqual(counts, [1, 1], "the row count and the annotations are intact")
        first, last = part_header_blocks(planted)["A"][0]
        inside = [
            number
            for number, _ in component_rows(planted)
            if first <= number <= last
        ]
        self.assertEqual(
            inside,
            [],
            "the only planted defect is that Part A's block no longer holds a row",
        )

        findings = disagreements(planted, self.module_text)

        self.assertEqual(len(findings), 1, findings)
        self.assertIn("inside the block Part A's heading opens", findings[0])


class SelfScanTests(unittest.TestCase):
    """This module carries no numeral of its own and reaches no release reader."""

    def test_no_version_numeral_is_written_in_this_module(self):
        source = this_module_source()

        self.assertEqual(
            numeral_literals(source),
            [],
            "a numeral typed here would be a fourth declaration of the value, in "
            "the file whose job is to catch a bump",
        )

    def test_a_planted_numeral_reddens_the_self_scan(self):
        token = component_token()
        contiguous = f'\nPLANTED = "{token}"\n'

        planted = planted_copy(self, contiguous)

        self.assertEqual(numeral_literals(planted), [token])
        self.assertEqual(numeral_literals_in_text(planted), [token])

    def test_a_numeral_split_across_two_literals_reddens_the_parsed_stage(self):
        token = component_token()
        head, separator, rest = token.partition(".")
        split = f'\nPLANTED = "{head}" "{separator}{rest}"\n'

        planted = planted_copy(self, split)

        self.assertEqual(
            numeral_literals_in_text(planted),
            [],
            "the text stage cannot see a numeral split across two literals",
        )
        self.assertEqual(numeral_literals_in_constants(planted), [token])
        self.assertEqual(numeral_literals(planted), [token])

    def test_no_release_reader_is_named_or_reached_in_this_module(self):
        source = this_module_source()

        self.assertEqual(
            release_reads(source),
            [],
            "the agreement test reads declarations; deriving the release value "
            "would prove nothing about them and would breach V5",
        )
        self.assertEqual(
            delivery_imports(source),
            [],
            "the release reader's module is out of reach for this test",
        )

    def test_a_planted_reader_call_reddens_the_self_scan(self):
        call = (
            f"\nfrom {ORCHESTRATION_PACKAGE} import {DELIVERY_MODULE}\n"
            f"{DELIVERY_MODULE}.{FORBIDDEN_READER_NAME}(ROOT)\n"
        )

        planted = planted_copy(self, call)

        self.assertEqual(delivery_imports(planted), [
            f"from {ORCHESTRATION_PACKAGE} import {DELIVERY_MODULE}"
        ])
        self.assertEqual(release_reads(planted), [
            f"{DELIVERY_MODULE}.{FORBIDDEN_READER_NAME}"
        ])

    def test_a_planted_getattr_on_a_literal_reddens_the_self_scan(self):
        borrowed = (
            f'\nBORROWED = getattr(ROOT, "{FORBIDDEN_READER_NAME}")'
            f' or getattr(ROOT, "{FORBIDDEN_TOKEN_NAME}")\n'
        )

        planted = planted_copy(self, borrowed)

        self.assertEqual(release_reads(planted), [
            FORBIDDEN_READER_NAME,
            FORBIDDEN_TOKEN_NAME,
        ])


if __name__ == "__main__":
    unittest.main()
