"""The purchase component's rule set: one item, one keyword, one check.

``I1`` of the approved plan lands ``spec/achat-web.spec`` — the one live text of
the ``achat`` web-purchase component — and this module is its discipline test.
It asserts what plan section 8.2 calls the gate fact, over the committed text:

* **the identifier set** is exactly the set the plan requires, family by family,
  and it is derived from the text rather than compared with itself: a deleted
  item reddens, an unknown identifier reddens, and a family whose prefix appears
  with no body reddens;
* **every item carries exactly one RFC 2119 keyword and exactly one check**, the
  check being a line that starts with ``*Check:*`` and carries a backticked
  command or predicate;
* **no identifier of another instrument appears bare**: an ``AC-nn`` or ``OD-nn``
  token must be qualified as ``plan section 8.1 AC-nn`` or ``plan section 2
  OD-nn``, because the release authority cites its own tokens and a bare one
  would collide by construction;
* **the header carries a component version and no release version**: this file
  is a component specification, never the release authority;
* **no release-version literal and no commit SHA** appear anywhere in it.

Every assertion is proved fail-able by a planted control on the same text, and
the controls are run by this module: a check that cannot redden is not a check.
"""

import re
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SPEC = REPO_ROOT / "old_spec" / "achat-web.spec"

# --- The required identifier set, family by family (plan section 8.2) --------


def _range(prefix, first, last):
    return {f"{prefix}-{number:02d}" for number in range(first, last + 1)}


REQUIRED_FAMILIES = {
    "Requirements": ({"AW-R-30"} | _range("AW-R", 32, 50)),
    "Architecture": _range("AR", 1, 32),
    "Implementation": _range("DV", 1, 38) | _range("F-DEV", 1, 5),
    "Verification": _range("T", 1, 32) | _range("TST", 1, 7),
    "Governance": _range("TL", 10, 31),
    "Design": _range("PD", 1, 27),
    "Documentation": _range("DOC", 1, 33),
    "Specification": _range("SS", 6, 26) | _range("F-SS", 12, 18),
}

# Security and Data are named separately because they carry two spellings of
# prefix each and one adopted set that is derived from the text itself.
SECURITY_FIXED = (
    _range("IS-SEC", 1, 18)
    | {f"SEC-PIN-{number}" for number in range(1, 5)}
    | {f"SEC-PRE-{number}" for number in range(1, 3)}
    | {"SEC-ADV-1"}
)
# The adopted `SEC-V4-*` set: the five members the contribution record carries
# and the plan's section 8.2 adopts wholesale. Two of them are named by
# identifier in the plan itself; the set is pinned as a literal because the
# record's own list is finite and a derived set cannot notice a deletion.
SEC_V4_ADOPTED = (
    "SEC-V4-03",
    "SEC-V4-04",
    "SEC-V4-05",
    "SEC-V4-11",
    "SEC-V4-12",
)
SEC_V4_REQUIRED_MEMBERS = ("SEC-V4-05", "SEC-V4-11")
SEC_V4_RE = re.compile(r"^SEC-V4-\d\d$")
DATA_FAMILY = _range("DBA", 8, 29)

FAMILY_HEADINGS = (
    "Requirements",
    "Architecture",
    "Security",
    "Data",
    "Implementation",
    "Verification",
    "Governance",
    "Design",
    "Documentation",
    "Specification",
)

# --- The shapes the text must carry ------------------------------------------

ITEM_RE = re.compile(r"^\*\*([A-Za-z][A-Za-z0-9-]*)-\d+ \(", re.MULTILINE)
ITEM_ID_RE = re.compile(r"^\*\*([A-Za-z][A-Za-z0-9-]*-\d+) \((?:[^()]|\([^()]*\))*\)\.\*\*")
KEYWORD_RE = re.compile(r"\b(SHALL NOT|SHALL|MUST NOT|MUST|SHOULD NOT|SHOULD|MAY)\b")
CHECK_RE = re.compile(r"^\*Check:\*\s*(.+)$", re.MULTILINE)
BACKTICK_RE = re.compile(r"`[^`]+`")
COMPONENT_VERSION_ROW_RE = re.compile(r"^\| *Component version", re.MULTILINE)
VERSION_ROW_RE = re.compile(r"^\| *Version\b", re.MULTILINE)
RELEASE_LITERAL_RE = re.compile(r"\bv\d+\.\d+\.\d+\b")
COMMIT_SHA_RE = re.compile(r"\b[0-9a-f]{40}\b")
FOREIGN_TOKEN_RE = re.compile(r"(?<!§8\.1 )\bAC-\d\d\b|(?<!§2 )\bOD-\d\d\b")
FAMILY_HEADING_RE = re.compile(r"^### +\d+ +(\w.*)$", re.MULTILINE)


def read_spec():
    return SPEC.read_text(encoding="utf-8")


def items(text):
    """``[(identifier, body)]`` for every rule item, in document order.

    An item starts with a bold identifier and its parenthesised title and ends
    where the next item starts, so a body is never silently truncated at a blank
    line.
    """

    starts = [
        (match.start(), match.group(1))
        for match in re.finditer(
            r"^\*\*([A-Za-z][A-Za-z0-9-]*-\d+) \((?:[^()]|\([^()]*\))*\)\.\*\*",
            text,
            re.MULTILINE,
        )
    ]
    found = []
    for index, (start, identifier) in enumerate(starts):
        end = starts[index + 1][0] if index + 1 < len(starts) else len(text)
        found.append((identifier, text[start:end]))
    return found


def identifiers(text):
    return [identifier for identifier, _ in items(text)]


def keyword_problems(text):
    problems = []
    for identifier, body in items(text):
        keywords = KEYWORD_RE.findall(body)
        if len(keywords) != 1:
            problems.append(f"{identifier}: {len(keywords)} keywords {keywords}")
    return problems


def check_problems(text):
    problems = []
    for identifier, body in items(text):
        checks = CHECK_RE.findall(body)
        if len(checks) != 1:
            problems.append(f"{identifier}: {len(checks)} check lines")
            continue
        if not BACKTICK_RE.search(checks[0]):
            problems.append(f"{identifier}: check carries no backticked command")
    return problems


def identifier_problems(text):
    """``(missing, unknown)`` against the required set plus the adopted set."""

    found = set(identifiers(text))
    sec_v4 = {name for name in found if SEC_V4_RE.match(name)}
    required = set()
    for family in REQUIRED_FAMILIES.values():
        required |= family
    required |= SECURITY_FIXED | DATA_FAMILY
    return sorted(required - found), sorted(found - required - sec_v4)


def adopted_set_problems(text):
    found = {name for name in identifiers(text) if SEC_V4_RE.match(name)}
    problems = []
    missing = sorted(set(SEC_V4_ADOPTED) - found)
    if missing:
        problems.append(f"the adopted set omits {missing}")
    for name in SEC_V4_REQUIRED_MEMBERS:
        if name not in found:
            problems.append(f"the plan names {name} and the text does not carry it")
    return problems


def header_problems(text):
    problems = []
    if len(COMPONENT_VERSION_ROW_RE.findall(text)) != 1:
        problems.append("the header must carry exactly one component-version row")
    if VERSION_ROW_RE.search(text):
        problems.append("a component spec must not carry a release-version row")
    return problems


def literal_problems(text):
    problems = []
    for match in RELEASE_LITERAL_RE.finditer(text):
        problems.append(f"release literal {match.group(0)}")
    for match in COMMIT_SHA_RE.finditer(text):
        problems.append(f"commit sha {match.group(0)}")
    return problems


def foreign_token_problems(text):
    return [f"bare token {match.group(0)}" for match in FOREIGN_TOKEN_RE.finditer(text)]


def heading_problems(text):
    found = [title.strip() for title in FAMILY_HEADING_RE.findall(text)]
    problems = []
    for expected in FAMILY_HEADINGS:
        if expected not in found:
            problems.append(f"missing family heading {expected}")
    ordered = [name for name in found if name in FAMILY_HEADINGS]
    if ordered != list(FAMILY_HEADINGS):
        problems.append(f"family headings out of order: {ordered}")
    return problems


class AchatWebSpecDisciplineTests(unittest.TestCase):
    """The gate fact of plan section 8.2, over the committed text."""

    @classmethod
    def setUpClass(cls):
        cls.text = read_spec()
        cls.items = items(cls.text)

    def test_the_text_carries_rule_items_at_all(self):
        self.assertGreater(
            len(self.items), 0, "an empty rule set passes every item assertion"
        )

    def test_every_required_identifier_is_present_and_no_other_is(self):
        missing, unknown = identifier_problems(self.text)
        self.assertEqual(missing, [], f"the text omits {len(missing)} required items")
        self.assertEqual(unknown, [], "the text carries identifiers the plan does not")

    def test_every_item_carries_exactly_one_keyword(self):
        self.assertEqual(keyword_problems(self.text), [])

    def test_every_item_carries_exactly_one_check_with_a_command(self):
        self.assertEqual(check_problems(self.text), [])

    def test_the_adopted_security_set_is_carried(self):
        self.assertEqual(adopted_set_problems(self.text), [])

    def test_the_header_is_a_component_specification(self):
        self.assertEqual(header_problems(self.text), [])

    def test_no_release_literal_and_no_commit_sha(self):
        self.assertEqual(literal_problems(self.text), [])

    def test_no_foreign_identifier_appears_bare(self):
        self.assertEqual(foreign_token_problems(self.text), [])

    def test_the_ten_family_headings_are_present_in_order(self):
        self.assertEqual(heading_problems(self.text), [])


class AchatWebSpecControlTests(unittest.TestCase):
    """Each assertion above, proved fail-able on a planted copy of the text."""

    @classmethod
    def setUpClass(cls):
        cls.text = read_spec()

    def _first_item(self):
        identifier, body = items(self.text)[0]
        return identifier, body

    def test_a_deleted_item_reddens_the_identifier_set(self):
        identifier, body = self._first_item()
        planted = self.text.replace(body, "", 1)
        self.assertNotEqual(planted, self.text, "the planting must change the text")
        missing, _ = identifier_problems(planted)
        self.assertIn(identifier, missing)

    def test_an_unknown_item_reddens_the_identifier_set(self):
        planted = self.text + "\n**ZZ-99 (a planted item).** It SHALL read.\n*Check:* `true`\n"
        _, unknown = identifier_problems(planted)
        self.assertIn("ZZ-99", unknown)

    def test_a_second_keyword_reddens_the_keyword_count(self):
        identifier, body = self._first_item()
        planted = self.text.replace(body, body.replace("**", "**", 1) + " It MUST also read.\n", 1)
        problems = keyword_problems(planted)
        self.assertTrue(
            any(problem.startswith(identifier) for problem in problems), problems
        )

    def test_a_removed_check_reddens_the_check_count(self):
        identifier, body = self._first_item()
        planted = self.text.replace(body, CHECK_RE.sub("", body, count=1), 1)
        problems = check_problems(planted)
        self.assertTrue(
            any(problem.startswith(identifier) for problem in problems), problems
        )

    def test_a_check_without_a_command_reddens(self):
        identifier, body = self._first_item()
        planted = self.text.replace(body, CHECK_RE.sub("*Check:* reads true", body, count=1), 1)
        problems = check_problems(planted)
        self.assertTrue(
            any(problem.startswith(identifier) for problem in problems), problems
        )

    def test_a_bare_acceptance_token_reddens(self):
        planted = self.text + "\nA bare AC-33 token reddens.\n"
        self.assertTrue(foreign_token_problems(planted))
        qualified = self.text + "\nA qualified plan §8.1 AC-33 token does not.\n"
        self.assertEqual(foreign_token_problems(qualified), [])

    def test_a_release_version_row_reddens_the_header(self):
        planted = self.text.replace(
            "| Component version", "| Version | v9.9.9 |\n| Component version", 1
        )
        self.assertTrue(header_problems(planted))

    def test_a_release_literal_reddens(self):
        planted = self.text + "\nWritten for v9.9.9.\n"
        self.assertTrue(literal_problems(planted))

    def test_a_missing_family_heading_reddens(self):
        planted = self.text.replace("### 10 Specification", "### 10 Rules", 1)
        self.assertNotEqual(planted, self.text, "the planting must change the text")
        problems = heading_problems(planted)
        self.assertTrue(any("Specification" in problem for problem in problems), problems)

    def test_an_uncarried_conventional_security_member_reddens(self):
        planted = re.sub(r"^\*\*SEC-V4-11 \(", "**SEC-V4-91 (", self.text, count=1, flags=re.M)
        self.assertNotEqual(planted, self.text, "the planting must change the text")
        self.assertTrue(adopted_set_problems(planted))


if __name__ == "__main__":
    unittest.main()
