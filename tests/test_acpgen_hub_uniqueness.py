"""`DB-16` (task `T8`): what the generated SQL enforces about hub and link keys.

The ruling and its evidence live in ``docs/tasks/hub-key-uniqueness.md``; this
module is the part of it that can redden.

What is asserted here:

* the **key list** of every committed hub and link DDL golden - the hash key
  then ``LOAD_DTS``, one ``PRIMARY KEY`` per table - and the satellite keys the
  ruling deliberately leaves alone;
* that **no** golden ``.sql`` carries a ``UNIQUE`` token, so the emitted DDL
  enforces the *pair* ``(HK, LOAD_DTS)`` and never the hash key alone;
* the **hash-key-only guard** of the load SQL: ``GROUP BY <alias>.<hk>`` and the
  ``WHERE NOT EXISTS (... WHERE t.<hk> = f.<hk>)`` anti-join, whose predicate
  names the hash key and nothing else;
* the ``### 10.3 Load patterns`` rule of the authority, located **by heading**,
  plus the sentence the note quotes from it;
* the ``## 15. Acceptance criteria`` item 6 sentence that the note records as a
  contradiction with section 10.3, also located by heading;
* the note's four fields - decision, measured premise, golden consequences,
  reopen condition - and the **quotations** it makes, compared against the
  goldens themselves, so a note that claims a uniqueness the code lacks cannot
  pass.

What is **not** claimed: nothing here executes generated SQL and nothing here
speaks for a database. ``BLK-ORACLE-05`` and ``BLK-ORACLE-06`` stand, and the
absence of a ``UNIQUE`` constraint is a statement about the text, not about a
load.

A check that cannot fail is not a check, so each asserted property is paired
with a planted-violation control over a ``tempfile`` copy: a single-column key,
an added ``UNIQUE`` constraint, a ``LOAD_DTS``-bearing guard, a second grouping
column, a note quoting a key the code does not emit, and a note that drops its
non-claim sentence must each redden the assertion it belongs to.
"""

import re
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent

GOLDEN = TESTS_DIR / "fixtures" / "golden"
AUTHORITY = REPO_ROOT / "old_spec" / "acpgen_and_monitor.spec"
NOTE = REPO_ROOT / "docs" / "tasks" / "hub-key-uniqueness.md"

HUB_DDL = (
    GOLDEN / "ddl" / "10_hubs.sql",
    GOLDEN / "satellites" / "ddl" / "10_hubs.sql",
)
LINK_DDL = (
    GOLDEN / "link" / "ddl" / "20_links.sql",
    GOLDEN / "satellites" / "ddl" / "20_links.sql",
)
HUB_LOAD = (
    GOLDEN / "load" / "HUB_CUSTOMER.sql",
    GOLDEN / "satellites" / "load" / "HUB_CUSTOMER.sql",
)
LINK_LOAD = (
    GOLDEN / "link" / "load" / "LNK_ORDER_PRODUCT.sql",
    GOLDEN / "satellites" / "load" / "LNK_ORDER_PRODUCT.sql",
)

# The key list the generator emits today, per file and per table. `T4`
# regenerated every golden at `30482db` and moved neither entry - the same
# measurement at `HEAD^` gives the same statements - so the numbers below are the
# emitted state, not a fingerprint of one commit. `PK_HUB_CUSTOMER` is the hash
# key then `LOAD_DTS`; so is `PK_LNK_ORDER_PRODUCT`, on the link's own hash key.
HUB_KEYS = {"PK_HUB_CUSTOMER": ("HK_CUSTOMER", "LOAD_DTS")}
LINK_KEYS = {"PK_LNK_ORDER_PRODUCT": ("HK_ORDER_PRODUCT", "LOAD_DTS")}

EXPECTED_KEYS = {
    "ddl/10_hubs.sql": HUB_KEYS,
    "satellites/ddl/10_hubs.sql": HUB_KEYS,
    "link/ddl/20_links.sql": LINK_KEYS,
    "satellites/ddl/20_links.sql": LINK_KEYS,
}

# The two keys as one map: what the note must quote, and nothing else.
RULED_KEYS = dict(HUB_KEYS, **LINK_KEYS)

# A `UNIQUE` *declaration* - named after `CONSTRAINT`, or inline on a column.
# The note discusses the token in prose on purpose, so the scan is on the
# declaration shapes and not on the word.
UNIQUE_DECLARATION_RE = re.compile(
    r"CONSTRAINT\s+[A-Z][A-Z0-9_]*\s+UNIQUE\b|VARCHAR2\s*\(\s*[0-9]+\s*\)\s+UNIQUE\b"
)

# The satellite keys are out of `DB-16`'s scope on purpose: insert-only
# historization is what a composite key exists for there, and the multi-active
# satellite extends it with its sub-sequence column. Pinned so that "fixing"
# `DB-16` by rewriting every key reddens instead of passing.
SATELLITE_KEYS = {
    "PK_SAT_CUSTOMER_CDC": ("HK_CUSTOMER", "LOAD_DTS"),
    "PK_SAT_ORDER_PRODUCT_LINE": ("HK_ORDER_PRODUCT", "LOAD_DTS"),
    "PK_MSAT_ORDER_PRODUCT_LINE": ("HK_ORDER_PRODUCT", "LOAD_DTS", "LINE_NO"),
    "PK_ESAT_ORDER_PRODUCT": ("HK_ORDER_PRODUCT", "LOAD_DTS"),
    "PK_RTS_CUSTOMER": ("HK_CUSTOMER", "LOAD_DTS"),
}

CONSTRAINT_RE = re.compile(
    r"CONSTRAINT\s+([A-Z][A-Z0-9_]*)\s+PRIMARY\s+KEY\s*\(([^)]*)\)", re.S
)
RULED_KEY_RE = re.compile(r"^PK_(?:HUB|LNK)_[A-Z0-9_]+$")
CREATE_TABLE_RE = re.compile(r"^CREATE TABLE ", re.M)

HUB_PREDICATE = "WHERE t.HK_CUSTOMER = f.HK_CUSTOMER"
LINK_PREDICATE = "WHERE t.HK_ORDER_PRODUCT = f.HK_ORDER_PRODUCT"

# The four fields the note must carry, by heading, each exactly once.
NOTE_FIELDS = (
    "Decision",
    "Measured premise",
    "Golden consequences",
    "Reopen condition",
)

# The sentence the note must carry, because it is the claim this task exists to
# withhold: the DDL does not enforce the identity, and this release must not say
# it does. A note that drops it is asserting the uniqueness by omission.
NON_CLAIM = "does not enforce either identity today"


def _text(path):
    return Path(path).read_text(encoding="utf-8")


def keys(text):
    """Every ``PRIMARY KEY`` constraint of ``text``, as ``name -> column tuple``.

    A dict is the assertion: a table that gained a **second** primary key reddens
    on its size, and a table that widened or narrowed its key reddens on its
    tuple, without either direction needing a count to be typed.
    """

    return {
        name: tuple(part.strip() for part in columns.split(",") if part.strip())
        for name, columns in CONSTRAINT_RE.findall(text)
    }


def unique_tokens(text):
    """The number of ``UNIQUE`` tokens of ``text``, named or not."""

    return len(re.findall(r"\bUNIQUE\b", text))


def unique_declarations(text):
    """The number of ``UNIQUE`` *constraints* of ``text``, named or inline."""

    return len(UNIQUE_DECLARATION_RE.findall(text))


def anti_joins(text):
    """``(target, predicate lines)`` of every ``NOT EXISTS`` hash-key guard.

    The predicate is collected line by line, so a guard that grows a second
    line - ``AND t.LOAD_DTS = f.LOAD_DTS`` - reddens on its tuple rather than
    slipping past a single-line match.
    """

    found = []
    lines = text.splitlines()
    index = 0
    while index < len(lines):
        head = lines[index]
        nxt = lines[index + 1] if index + 1 < len(lines) else ""
        if head == "WHERE NOT EXISTS (" and nxt.startswith("  SELECT 1 FROM "):
            target = nxt[len("  SELECT 1 FROM ") :].split()[0]
            predicates = []
            index += 2
            while index < len(lines) and lines[index] != ");":
                predicates.append(lines[index].strip())
                index += 1
            found.append((target, tuple(predicates)))
        index += 1
    return found


def _heading_level(line):
    if not line.startswith("#"):
        return None
    return len(line) - len(line.lstrip("#"))


def _heading_section(text, prefix):
    """The lines of the section opened by the heading that starts with ``prefix``.

    The section ends at the next heading of the same or a higher level, so a
    level-3 section never swallows the level-2 section that follows it.
    """

    lines = text.splitlines()
    start = None
    for index, line in enumerate(lines):
        if line.startswith(prefix):
            start = index
            break
    if start is None:
        raise AssertionError(f"no heading starts with {prefix!r}")
    level = _heading_level(lines[start])
    end = len(lines)
    for index in range(start + 1, len(lines)):
        other = _heading_level(lines[index])
        if other is not None and other <= level:
            end = index
            break
    return lines[start:end]


def _heading_count(text, prefix):
    return sum(1 for line in text.splitlines() if line.startswith(prefix))


def _numbered_item(lines, number):
    """The lines of the list item ``number`` of a section, with its sub-bullets."""

    start = None
    for index, line in enumerate(lines):
        if line.startswith(f"{number}. "):
            start = index
            break
    if start is None:
        raise AssertionError(f"no list item {number} in the section")
    end = len(lines)
    pattern = re.compile(rf"^{number + 1}\. ")
    for index in range(start + 1, len(lines)):
        if pattern.match(lines[index]):
            end = index
            break
    return lines[start:end]


def _field_name(line):
    """The note's field name of a ``##`` heading, ignoring a leading numeral."""

    match = re.match(r"^##\s+(?:[0-9]+\.\s+)?(.+?)\s*$", line)
    return match.group(1) if match else None


def _field_section(text, field):
    lines = text.splitlines()
    for index, line in enumerate(lines):
        if _field_name(line) == field:
            end = len(lines)
            for later in range(index + 1, len(lines)):
                if lines[later].startswith("# ") or lines[later].startswith("## "):
                    end = later
                    break
            return lines[index + 1 : end]
    raise AssertionError(f"no field heading names {field!r}")


def _field_count(text, field):
    return sum(1 for line in text.splitlines() if _field_name(line) == field)


def assert_key_list(case, text, expected):
    """The assertion the planted controls must redden: exact key map equality."""

    case.assertEqual(keys(text), expected)


def assert_no_unique(case, text):
    case.assertEqual(unique_tokens(text), 0, "a golden declares a UNIQUE token")


def assert_guard(case, text, target, predicate):
    case.assertEqual(
        tuple(anti_joins(text)),
        ((target, (predicate,)), (target, (predicate,))),
        "the guard is not the hash-key-only anti-join in both statements",
    )


def assert_batch_grouping(case, text, group_by, keeps):
    """The batch keeps one row per hash key: group by the hash key alone."""

    case.assertEqual(text.count(group_by), 2, "one grouping per statement")
    case.assertEqual(text.count(group_by + ","), 0, "a second grouping column")
    case.assertEqual(
        text.count("KEEP (DENSE_RANK FIRST ORDER BY s.LOAD_DTS,"),
        keeps,
        "the business key is no longer projected through the first appearance",
    )


def ruled_quotations(text):
    """The hub and link ``PRIMARY KEY`` declarations of a text, as a key map."""

    return {
        name: columns
        for name, columns in keys(text).items()
        if RULED_KEY_RE.match(name)
    }


def assert_quoted_key_list(case, note_text, emitted):
    """The note quotes the emitted key list, and nothing the code lacks."""

    case.assertEqual(ruled_quotations(note_text), emitted)
    case.assertEqual(
        unique_declarations(note_text), 0, "the note declares a UNIQUE constraint"
    )


class _Workspace(unittest.TestCase):
    def workspace(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        return Path(directory.name)

    def planted(self, source, name, transform):
        """A copy of ``source`` under a temporary directory, transformed."""

        text = _text(source)
        replacement = transform(text)
        self.assertNotEqual(replacement, text, "the planted violation changed nothing")
        target = self.workspace() / name
        target.write_text(replacement, encoding="utf-8", newline="\n")
        return target


class GoldenKeyListTests(_Workspace):
    """`DB-16` premise: the emitted key is the pair, never the identity."""

    def test_every_hub_golden_keys_on_the_hash_key_and_load_dts(self):
        for path in HUB_DDL:
            with self.subTest(path=path.relative_to(GOLDEN).as_posix()):
                assert_key_list(self, _text(path), HUB_KEYS)

    def test_every_link_golden_keys_on_the_link_hash_key_and_load_dts(self):
        for path in LINK_DDL:
            with self.subTest(path=path.relative_to(GOLDEN).as_posix()):
                assert_key_list(self, _text(path), LINK_KEYS)

    def test_the_measured_key_list_is_not_empty(self):
        # A vacuous pass would be an empty map agreeing with itself; the four
        # statements above must be found, one per file, in this many files.
        for path in HUB_DDL + LINK_DDL:
            relative = path.relative_to(GOLDEN).as_posix()
            with self.subTest(path=relative):
                self.assertIn(relative, EXPECTED_KEYS)
                self.assertEqual(
                    keys(_text(path)),
                    EXPECTED_KEYS[relative],
                    "the declared map and the file disagree",
                )
                self.assertEqual(len(CONSTRAINT_RE.findall(_text(path))), 1)

    def test_no_golden_declares_a_uniqueness_constraint(self):
        # The tree-wide scan: 28 committed `.sql` files, 18 tables, no `UNIQUE`
        # token anywhere, so no object of any kind carries key uniqueness beyond
        # its primary key.
        sql_files = sorted(GOLDEN.rglob("*.sql"))
        self.assertEqual(len(sql_files), 28)
        tables = 0
        for path in sql_files:
            text = _text(path)
            with self.subTest(path=path.relative_to(GOLDEN).as_posix()):
                assert_no_unique(self, text)
                self.assertEqual(
                    len(keys(text)),
                    len(CREATE_TABLE_RE.findall(text)),
                    "one primary key per table",
                )
            tables += len(CREATE_TABLE_RE.findall(text))
        self.assertEqual(tables, 18)

    def test_the_satellite_keys_keep_the_pair_and_the_subsequence(self):
        # The ruling's carve-out, pinned: insert-only historization needs the
        # composite key, and the multi-active satellite needs its sub-sequence.
        for path in sorted(GOLDEN.rglob("30_satellites.sql")):
            text = _text(path)
            with self.subTest(path=path.relative_to(GOLDEN).as_posix()):
                for name, columns in keys(text).items():
                    self.assertEqual(columns, SATELLITE_KEYS[name])

    def test_a_planted_single_column_key_reddens_the_key_list(self):
        # The DV-correct key this task rules but does not emit: if the goldens
        # had it, the reading of section 15.6 would be the other one.
        planted = self.planted(
            HUB_DDL[0],
            "10_hubs.sql",
            lambda text: text.replace(
                "PRIMARY KEY (HK_CUSTOMER, LOAD_DTS)", "PRIMARY KEY (HK_CUSTOMER)"
            ),
        )
        with self.assertRaises(AssertionError):
            assert_key_list(self, _text(planted), HUB_KEYS)

    def test_a_planted_unique_constraint_reddens_the_tree_scan(self):
        def plant(text):
            return text.replace(
                "  CONSTRAINT PK_HUB_CUSTOMER PRIMARY KEY (HK_CUSTOMER, LOAD_DTS)\n",
                "  CONSTRAINT PK_HUB_CUSTOMER PRIMARY KEY (HK_CUSTOMER, LOAD_DTS),\n"
                "  CONSTRAINT UK_HUB_CUSTOMER UNIQUE (HK_CUSTOMER)\n",
            )

        planted = self.planted(HUB_DDL[0], "10_hubs.sql", plant)
        with self.assertRaises(AssertionError):
            assert_no_unique(self, _text(planted))

    def test_a_planted_unnamed_unique_reddens_the_tree_scan(self):
        # An inline `UNIQUE` on a column carries no `CONSTRAINT` keyword, so the
        # token scan is what catches it - a constraint-name scan would not.
        planted = self.planted(
            HUB_DDL[0],
            "10_hubs.sql",
            lambda text: text.replace(
                "  CUSTOMER_NO VARCHAR2(10),", "  CUSTOMER_NO VARCHAR2(10) UNIQUE,"
            ),
        )
        with self.assertRaises(AssertionError):
            assert_no_unique(self, _text(planted))

    def test_a_planted_second_primary_key_reddens_the_key_list(self):
        # A dict equality, not a count: a table with two keys reddens on size.
        planted = self.planted(
            HUB_DDL[0],
            "10_hubs.sql",
            lambda text: text.replace(
                "PRIMARY KEY (HK_CUSTOMER, LOAD_DTS)",
                "PRIMARY KEY (HK_CUSTOMER, LOAD_DTS), "
                "CONSTRAINT UK2_HUB_CUSTOMER PRIMARY KEY (CUSTOMER_NO)",
            ),
        )
        with self.assertRaises(AssertionError):
            assert_key_list(self, _text(planted), HUB_KEYS)


class HashKeyOnlyGuardTests(_Workspace):
    """`DB-16` premise: hash-key uniqueness is a loader invariant."""

    def test_the_hub_guard_names_the_hash_key_alone(self):
        for path in HUB_LOAD:
            with self.subTest(path=path.relative_to(GOLDEN).as_posix()):
                text = _text(path)
                assert_guard(self, text, "RDV.HUB_CUSTOMER", HUB_PREDICATE)
                for _target, predicates in anti_joins(text):
                    for predicate in predicates:
                        self.assertNotIn("LOAD_DTS", predicate)

    def test_the_link_guard_names_the_link_hash_key_alone(self):
        for path in LINK_LOAD:
            with self.subTest(path=path.relative_to(GOLDEN).as_posix()):
                text = _text(path)
                assert_guard(self, text, "RDV.LNK_ORDER_PRODUCT", LINK_PREDICATE)
                for _target, predicates in anti_joins(text):
                    for predicate in predicates:
                        self.assertNotIn("LOAD_DTS", predicate)

    def test_the_batch_is_single_valued_per_hash_key(self):
        # The other half of the guard: one row per hash key per batch, so the
        # anti-join cannot be handed two rows for one key by the batch itself.
        # One `KEEP` projection per hub business key, two per link (its two
        # owner hub keys), each in both statements: 2 and 4.
        cases = (
            (HUB_LOAD, "GROUP BY s.HK_CUSTOMER", 2),
            (LINK_LOAD, "GROUP BY s.HK_ORDER_PRODUCT", 4),
        )
        for paths, group_by, keeps in cases:
            for path in paths:
                with self.subTest(path=path.relative_to(GOLDEN).as_posix()):
                    assert_batch_grouping(self, _text(path), group_by, keeps)

    def test_a_planted_load_dts_guard_reddens_the_guard(self):
        # The shape that would make the guard a pair-level guard: `AND
        # t.LOAD_DTS = f.LOAD_DTS` refuses a second appearance of a key instead
        # of ignoring it, which is not a hub's rule.
        planted = self.planted(
            HUB_LOAD[0],
            "HUB_CUSTOMER.sql",
            lambda text: text.replace(
                HUB_PREDICATE, HUB_PREDICATE + "\n    AND t.LOAD_DTS = f.LOAD_DTS"
            ),
        )
        with self.assertRaises(AssertionError):
            assert_guard(self, _text(planted), "RDV.HUB_CUSTOMER", HUB_PREDICATE)

    def test_a_planted_second_grouping_column_reddens_the_batch_assertion(self):
        def plant(text):
            self.assertEqual(text.count("GROUP BY s.HK_CUSTOMER\n"), 2)
            return text.replace(
                "GROUP BY s.HK_CUSTOMER\n", "GROUP BY s.HK_CUSTOMER, s.CUSTOMER_NO\n"
            )

        planted = self.planted(HUB_LOAD[0], "HUB_CUSTOMER.sql", plant)
        with self.assertRaises(AssertionError):
            assert_batch_grouping(self, _text(planted), "GROUP BY s.HK_CUSTOMER", 2)


class AuthorityRuleTests(_Workspace):
    """The authority's rule and the note's quotation of it."""

    def test_section_10_3_is_located_by_heading_and_carries_the_two_rows(self):
        text = _text(AUTHORITY)
        self.assertEqual(_heading_count(text, "### 10.3 Load patterns"), 1)
        section = _heading_section(text, "### 10.3 Load patterns")
        joined = "\n".join(section)
        for row in (
            "| Hub | Insert missing HKs (distinct over the batch). |",
            "| Link | Insert missing link HKs. |",
        ):
            with self.subTest(row=row):
                self.assertIn(row, joined)

    def test_the_note_quotes_the_section_10_3_rule(self):
        note = _text(NOTE)
        for sentence in (
            "Insert missing HKs (distinct over the batch)",
            "Insert missing link HKs",
        ):
            with self.subTest(sentence=sentence):
                self.assertIn(sentence, note)

    def test_a_note_that_drops_the_10_3_quotation_reddens(self):
        planted = self.planted(
            NOTE,
            "hub-key-uniqueness.md",
            lambda text: text.replace(
                "| Hub | Insert missing HKs (distinct over the batch). |\n", ""
            ),
        )
        with self.assertRaises(AssertionError):
            self.assertIn(
                "Insert missing HKs (distinct over the batch)", _text(planted)
            )

    def test_section_15_item_6_is_located_by_heading(self):
        # Item 6 is located by heading and by its own annotations, never by its
        # sentence: `T1b-2` owns that sentence and must be able to rewrite it
        # without a red from this task. What is pinned is the block, its code
        # and its owner - the three things the note's §4 relies on.
        text = _text(AUTHORITY)
        self.assertEqual(_heading_count(text, "## 15. Acceptance criteria"), 1)
        section = _heading_section(text, "## 15. Acceptance criteria")
        item = " ".join(" ".join(_numbered_item(section, 6)).split())
        for fragment in (
            "BLK-ORACLE-05",
            "Offline substitute accepted today",
            "Owner: `dba_dwh_specialist`",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, item)

    def test_the_note_records_the_section_15_6_contradiction_and_its_owner(self):
        note = _text(NOTE)
        self.assertIn("`(HK, LOAD_DTS)` uniqueness", note)
        self.assertIn("contradiction", note)
        self.assertIn("T1b-2", note)
        # The note amends neither file: the sentence stays T1b-2's, the DDL T4's.
        self.assertIn("This note edits neither", note)

    def test_the_note_records_why_the_pair_key_exists(self):
        # The pair key is the rebuild plan's idempotency ruling, quoted; a note
        # that presents it as an accident would misattribute the decision, and a
        # note that presents it as the identity would be the claim §1 withholds.
        note = _text(NOTE)
        self.assertIn("`(HK_x, LOAD_DTS)`", note)
        self.assertIn("idempotency claim is false", note)
        self.assertIn("identity is *convention*", note)


class NoteFieldTests(_Workspace):
    """The note's four fields, and the quotations they are allowed to make."""

    def test_the_four_fields_are_present_exactly_once(self):
        note = _text(NOTE)
        for field in NOTE_FIELDS:
            with self.subTest(field=field):
                self.assertEqual(_field_count(note, field), 1)
                body = [line for line in _field_section(note, field) if line.strip()]
                self.assertGreaterEqual(len(body), 3, f"{field} is a heading only")

    def test_a_duplicated_field_heading_reddens_the_four_fields(self):
        # Cardinality, not presence: a second `## Decision` means two live
        # statements of one ruling, which is the defect the S1 preamble bans.
        planted = self.planted(
            NOTE,
            "hub-key-uniqueness.md",
            lambda text: text.replace("## 5. Reopen condition", "## 1. Decision", 1),
        )
        self.assertEqual(_field_count(_text(planted), "Decision"), 2)
        with self.assertRaises(AssertionError):
            self.assertEqual(_field_count(_text(planted), "Decision"), 1)

    def test_the_note_carries_its_non_claim_sentence(self):
        self.assertIn(NON_CLAIM, _text(NOTE))

    def test_a_note_that_drops_its_non_claim_sentence_reddens(self):
        planted = self.planted(
            NOTE,
            "hub-key-uniqueness.md",
            lambda text: text.replace(NON_CLAIM, "enforces the identity"),
        )
        with self.assertRaises(AssertionError):
            self.assertIn(NON_CLAIM, _text(planted))

    def test_a_note_that_drops_the_pair_key_origin_reddens(self):
        # The pair key's origin is quoted, not assumed: dropping the quotation
        # leaves a note that presents the composite key as an accident.
        planted = self.planted(
            NOTE,
            "hub-key-uniqueness.md",
            lambda text: text.replace("idempotency claim is false", "key rule", 1),
        )
        with self.assertRaises(AssertionError):
            self.assertIn("idempotency claim is false", _text(planted))

    def test_the_note_quotes_the_key_list_the_goldens_carry(self):
        # Equality between the note's hub/link quotations and the goldens. A
        # note quoting a key the code does not emit - the single-column key, or
        # a `UNIQUE` beside it - reddens here, which is the "never assert an
        # enforced uniqueness the code lacks" rule made mechanical. The note
        # discusses the `UNIQUE` token in prose on purpose - that is what a
        # ruling about a missing constraint looks like - so the scan is on the
        # declaration shapes, which no quotation may carry.
        emitted = {}
        for path in HUB_DDL + LINK_DDL:
            emitted.update(ruled_quotations(_text(path)))
        self.assertEqual(set(emitted), set(RULED_KEYS))
        assert_quoted_key_list(self, _text(NOTE), emitted)

    def test_a_planted_key_the_code_lacks_reddens_the_note_quotation(self):
        planted = self.planted(
            NOTE,
            "hub-key-uniqueness.md",
            lambda text: text.replace(
                "CONSTRAINT PK_HUB_CUSTOMER PRIMARY KEY (HK_CUSTOMER, LOAD_DTS)",
                "CONSTRAINT PK_HUB_CUSTOMER PRIMARY KEY (HK_CUSTOMER)",
            ),
        )
        with self.assertRaises(AssertionError):
            assert_quoted_key_list(self, _text(planted), RULED_KEYS)

    def test_a_planted_unique_claim_reddens_the_note_scan(self):
        planted = self.planted(
            NOTE,
            "hub-key-uniqueness.md",
            lambda text: text.replace(
                "  CONSTRAINT PK_HUB_CUSTOMER PRIMARY KEY (HK_CUSTOMER, LOAD_DTS)",
                "  CONSTRAINT PK_HUB_CUSTOMER PRIMARY KEY (HK_CUSTOMER, LOAD_DTS)\n"
                "  CONSTRAINT UK_HUB_CUSTOMER UNIQUE (HK_CUSTOMER)",
            ),
        )
        with self.assertRaises(AssertionError):
            assert_quoted_key_list(self, _text(planted), RULED_KEYS)

    def test_the_note_quotes_the_guard_it_describes(self):
        note = _text(NOTE)
        for fragment in (
            HUB_PREDICATE,
            LINK_PREDICATE,
            "GROUP BY s.HK_CUSTOMER",
            "GROUP BY s.HK_ORDER_PRODUCT",
            "ORA-00001",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, note)


if __name__ == "__main__":
    unittest.main()
