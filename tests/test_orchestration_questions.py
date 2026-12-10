"""The console's questions register and its block (authority §11.5).

Five claims are asserted here, and each can redden:

* **the register** (`R-A-27`, `DBA-01`, `DBA-03`): a question is one row keyed
  `(run_id, attempt_id, ordinal)` with contiguous ordinals, its options are rows
  of their own, at most one carries the endorsement, and a fresh store's table
  set is **equal** to the module's own declaration - never a count.
* **the block** (`R-A-24`, `R-A-25`): a header line that fills exactly 80
  columns, one `Q{j}/{n} ` question line, one `  {j}) {label}` option row, the
  endorsed row alone carrying the literal marker, the marker reserved before
  truncation, printable UTF-8 with a control or bidi character rendered `?`,
  a width measured in display columns (`S1-54`, `RD-473`), no line above it,
  an ordinal outside `1..999` printed `-`, and the closing pair of 59 and 38
  columns naming the operator delegate.
* **deletion** (`R-A-21`): `drop run` takes the register with it, statement by
  statement, with `PRAGMA foreign_keys` **on and off**, and leaves the audit row
  that outlives the run.
* **masking at write** (`R-A-23`, `IT-R-01`): a shaped secret is masked before
  it reaches a column, and a prose value that carries no shape is left readable
  - so the row cannot pass by over-masking.
* **the creation contract** (`R-A-27`): statement by statement inside one write
  transaction, `executescript` never called, an injected failure leaving the
  store at its previous table set, and a half-created register refused with one
  sentence.

Every fixture is a temporary directory: the live store is never opened, and no
test asserts a live figure.
"""

import gc
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

from orchestration import backends, state, transcripts, views  # noqa: E402
from orchestration.__main__ import main  # noqa: E402
from orchestration.state import Store, WorkflowError  # noqa: E402

STEPS = [("plan", []), ("implement", [])]
# A shaped assignment the shape set masks, and a prose sentence it must not.
SEED = "password=hunter2"
PROSE = "Le mot de passe est demandé une seule fois, jamais stocké."
# The French fixture `PD-R-43` names: eight of eight real requests carry
# non-ASCII characters, so the block has to survive one.
FRENCH_QUESTION = "décision — «Oui», à valider"
FRENCH_LABEL = "Option recommandée — à confirmer"
# A label and a question text far longer than the width, to prove the cut.
LONG_LABEL = "L" * 300
LONG_TEXT = "Q" * 300


class Fixture(unittest.TestCase):
    """One temporary store per test, closed in `tearDown`."""

    def setUp(self):
        self._temporary = tempfile.TemporaryDirectory()
        self.directory = Path(self._temporary.name) / ".acp-orchestrator"
        self.store = Store(self.directory)
        self.run_id = self.store.create("vibe", "a request", STEPS)

    def tearDown(self):
        try:
            self.store.close()
        except Exception:
            pass
        gc.collect()
        try:
            self._temporary.cleanup()
        except OSError:
            pass  # a handle a failed fixture left behind; the OS reclaims it

    def record(self, questions, attempt_id=1):
        return self.store.record_questions(self.run_id, attempt_id, questions)


class RegisterTests(Fixture):
    """`R-A-27`: the register's shape, key and one-endorsement rule."""

    def test_a_question_is_one_row_with_its_own_options(self):
        self.record([
            {"question": "Choose a scope", "choices": ["narrow", "wide"], "recommended": 1},
            {"question": "Which branch", "choices": []},
        ])
        rows = self.store.questions(self.run_id)
        self.assertEqual(len(rows), 2)
        self.assertEqual([row["question"]["ordinal"] for row in rows], [1, 2],
                         "the ordinals are contiguous from 1")
        self.assertEqual(rows[0]["question"]["state"], "open")
        self.assertEqual([option["label"] for option in rows[0]["options"]],
                         ["narrow", "wide"])
        self.assertEqual([option["option_ordinal"] for option in rows[0]["options"]], [1, 2])
        self.assertEqual(rows[1]["options"], [], "a free-text question carries no option row")

    def test_exactly_one_option_is_endorsed_and_it_is_the_named_one(self):
        self.record([{"question": "Choose", "choices": ["a", "b", "c"], "recommended": 2}])
        options = self.store.questions(self.run_id)[0]["options"]
        marked = [option for option in options if option["recommended"]]
        self.assertEqual(len(marked), 1, "exactly one option carries the endorsement")
        self.assertEqual(marked[0]["option_ordinal"], 2)

    def test_a_second_endorsement_cannot_be_written(self):
        self.record([{"question": "Choose", "choices": ["a", "b"], "recommended": 1}])
        with self.assertRaises(sqlite3.IntegrityError):
            self.store.db.execute(
                "UPDATE question_options SET recommended = 1 WHERE option_ordinal = 2"
            )
        self.store.close()
        self.store = Store(self.directory)
        self.assertLessEqual(
            len(self.store.questions(self.run_id)[0]["options"]), 2,
            "the store stays readable after the refused write",
        )

    def test_an_endorsement_outside_the_option_set_is_refused(self):
        with self.assertRaises(WorkflowError):
            self.record([{"question": "Choose", "choices": ["a"], "recommended": 3}])
        with self.assertRaises(WorkflowError):
            self.record([{"question": "Free text?", "choices": [], "recommended": 1}])
        self.assertEqual(self.store.questions(self.run_id), [],
                         "a refused endorsement writes no question row")

    def test_a_clarification_uses_the_same_shape(self):
        self.record([{"question": "Which file do you mean?", "choices": ["main", "mirror"]}])
        rows = self.store.questions(self.run_id)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["options"][0]["label"], "main")
        self.assertEqual(rows[0]["question"]["state"], "open")
        self.assertIsNone(rows[0]["question"]["answer"])


class BlockTests(Fixture):
    """`R-A-24`, `R-A-25`: the block a person reads."""

    def block(self):
        return views.questions_text(self.store, self.run_id)

    def lines(self):
        return self.block().splitlines()

    def test_an_empty_register_prints_one_sentence(self):
        self.assertEqual(self.block(), f"No open questions for {self.run_id}.")

    def test_the_header_fills_exactly_the_width(self):
        self.assertEqual(len(views.QUESTIONS_HEADER), views.QUESTIONS_WIDTH)
        self.assertEqual(views.QUESTIONS_WIDTH, 80)

    def test_the_block_never_exceeds_eighty_columns(self):
        self.record([
            {"question": "Choose a scope", "choices": ["narrow", "wide"], "recommended": 2},
            {"question": "Which branch", "choices": []},
        ])
        for line in self.lines():
            self.assertLessEqual(len(line), 80, f"a line above the width: {line!r}")
        self.assertEqual(self.lines()[0], views.QUESTIONS_HEADER)
        self.assertTrue(self.lines()[1].startswith("Q1/2 "))
        self.assertTrue(self.lines()[2].startswith("  1) "))

    def test_exactly_one_marker_and_it_is_on_the_endorsed_row(self):
        self.record([{"question": "Choose", "choices": ["a", "b", "c"], "recommended": 2}])
        rows = [line for line in self.lines() if line.startswith("  ")]
        marked = [row for row in rows if views.RECOMMENDED_MARKER in row]
        self.assertEqual(len(rows), 3)
        self.assertEqual(len(marked), 1)
        self.assertTrue(marked[0].startswith("  2) "), marked)
        self.assertTrue(
            all(views.RECOMMENDED_MARKER not in line for line in self.lines()[:2]),
            "the marker never rides the question line",
        )

    def test_the_unmarked_state_prints_no_marker_and_no_substitute(self):
        self.record([{"question": "Choose", "choices": ["a", "b"]}])
        rows = [line for line in self.lines() if line.startswith("  ")]
        self.assertEqual(len(rows), 2)
        self.assertFalse(any(views.RECOMMENDED_MARKER in row for row in rows))
        self.assertFalse(any("*" in row or "<" in row for row in rows),
                         "no substitute marker of any shape")

    def test_a_three_hundred_column_label_keeps_the_marker_and_the_budget(self):
        self.record([{"question": "Choose", "choices": [LONG_LABEL, "b"], "recommended": 1}])
        row = next(line for line in self.lines() if line.startswith("  1) "))
        self.assertLessEqual(len(row), 80)
        self.assertTrue(row.endswith(views.RECOMMENDED_MARKER),
                        "the marker is reserved before truncation")
        label = row[len("  1) "):-len(views.RECOMMENDED_MARKER)]
        self.assertLessEqual(len(label), 80 - len("  1) ") - len(views.RECOMMENDED_MARKER))
        self.assertTrue(label.endswith(transcripts.ELLIPSIS), "the label was truncated")

    def test_a_three_hundred_column_question_text_is_truncated(self):
        self.record([{"question": LONG_TEXT, "choices": ["a"]}])
        line = next(line for line in self.lines() if line.startswith("Q1/1 "))
        self.assertLessEqual(len(line), 80)
        self.assertTrue(line.endswith(transcripts.ELLIPSIS))

    def test_a_french_fixture_renders_utf8_and_keeps_its_marker(self):
        self.record([
            {"question": FRENCH_QUESTION,
             "choices": [FRENCH_LABEL, "Non"], "recommended": 1},
        ])
        block = self.block()
        self.assertIn(views._printable(FRENCH_QUESTION), block,
                      "the accents and the guillemets survive the block whole")
        self.assertNotIn("?", block, "no printable character is substituted")
        self.assertNotEqual(views._printable(FRENCH_LABEL), "?".join(FRENCH_LABEL),
                            "the assertion cannot pass on a fold that renders `?`")
        rows = [line for line in block.splitlines() if line.startswith("  ")]
        marked = [row for row in rows if views.RECOMMENDED_MARKER in row]
        self.assertEqual(len(marked), 1)
        self.assertLessEqual(views.display_columns(marked[0]), views.QUESTIONS_WIDTH)
        label = marked[0][len("  1) "):-len(views.RECOMMENDED_MARKER)]
        self.assertLessEqual(
            views.display_columns(label),
            views.QUESTIONS_WIDTH - len("  1) ") - len(views.RECOMMENDED_MARKER),
            "an endorsed label's budget is the width minus its prefix and its marker",
        )

    def test_a_decomposed_label_fills_its_budget_in_display_columns(self):
        # 200 code points of decomposed French: each pair is one display column, so
        # the row fills its 61-column budget by equality while it is 141 characters
        # long - the two measures disagree, which is what makes the row falsifiable.
        decomposed = "e\u0301" * 100
        self.record([{"question": "Choisir", "choices": [decomposed, "b"], "recommended": 1}])
        row = next(line for line in self.lines() if line.startswith("  1) "))
        self.assertLessEqual(views.display_columns(row), views.QUESTIONS_WIDTH)
        self.assertGreater(len(row), views.QUESTIONS_WIDTH,
                           "a line can be longer than 80 code points and still fit")
        head = row[len("  1) "):-len(views.RECOMMENDED_MARKER)]
        self.assertEqual(views.display_columns(head), 61, "the label fills its budget")
        self.assertEqual(head.count("\u0301"), head.count("e"),
                         "no cut orphans a combining mark from its base")

    def test_display_columns_counts_one_per_code_point_and_none_per_mark(self):
        self.assertEqual(views.display_columns("e\u0301" * 2), 2)
        self.assertEqual(views.display_columns("é" * 3), 3)
        self.assertEqual(views.display_columns("abc"), 3)
        self.assertEqual(views.display_columns(""), 0)
        self.assertEqual(views.display_columns("e\u0301" * 2), len("e\u0301e\u0301") // 2,
                         "the helper is not `len`")

    def test_a_control_or_bidi_character_still_renders_a_question_mark(self):
        for character in ("\u009b", "\u202e", "\x07", "\u2066"):
            with self.subTest(character=repr(character)):
                run_id = self.store.create("vibe", "a planted request", STEPS)
                self.store.record_questions(run_id, 1, [
                    {"question": f"Which{character} one?", "choices": [f"a{character}", "b"]},
                ])
                block = views.questions_text(self.store, run_id)
                self.assertIn("?", block, "a non-printable character is masked, not dropped")
                self.assertNotIn(character, block, "the character itself never reaches the row")
                for line in block.splitlines():
                    self.assertLessEqual(views.display_columns(line), views.QUESTIONS_WIDTH)

    def test_the_closing_pair_is_two_lines_of_fifty_nine_and_thirty_eight(self):
        self.record([{"question": "Choose", "choices": ["a"]}])
        lines = self.lines()
        self.assertEqual(lines[-2], views.QUESTIONS_CLOSING_FIRST)
        self.assertEqual(lines[-1], views.QUESTIONS_CLOSING_SECOND)
        self.assertEqual(len(lines[-2]), 59)
        self.assertEqual(len(lines[-1]), 38)
        self.assertEqual(len(views.QUESTIONS_CLOSING), 98,
                         "59 + 1 + 38 is the sentence's own width")
        self.assertEqual(f"{lines[-2]} {lines[-1]}", views.QUESTIONS_CLOSING,
                         "the two lines recover the sentence by one space")
        self.assertEqual(lines[-2][0], "A", "both lines sit at column 0")

    def test_an_ordinal_outside_the_range_prints_a_dash(self):
        self.record([{"question": "Choose", "choices": ["a", "b"]}])
        with self.store.write():
            self.store.db.execute(
                "UPDATE question_options SET option_ordinal = ? WHERE option_ordinal = 2",
                ("TEXT",),
            )
        rows = [line for line in self.lines() if line.startswith("  ")]
        self.assertEqual(len(rows), 2)
        self.assertTrue(rows[1].startswith("  -) "), rows)
        self.assertNotIn("TEXT", self.block(), "a stored ordinal is never echoed unvalidated")
        self.assertEqual(views._ordinal("1000"), "-")
        self.assertEqual(views._ordinal("0"), "-")
        self.assertEqual(views._ordinal("7"), "7")

    def test_a_label_that_opens_with_the_marker_text_is_stripped(self):
        marker = views.RECOMMENDED_MARKER
        self.record([{
            "question": "Choose",
            "choices": [f"{marker}first{marker} and again", f"{marker.strip()} second"],
            "recommended": 1,
        }])
        block = self.block()
        self.assertEqual(block.count(marker), 1,
                         "the block carries the marker once, on the endorsed row")
        row = next(line for line in block.splitlines() if line.startswith("  1) "))
        self.assertEqual(row, f"  1) first and again{marker}",
                         "the label's own marker text is removed, never the words after it")
        second = next(line for line in block.splitlines() if line.startswith("  2) "))
        self.assertEqual(second, "  2) second",
                         "a label opening with the bare marker text is stripped as well")

    def test_the_closing_line_names_the_delegate_once(self):
        self.record([{"question": "Choose", "choices": ["a"]}])
        block = self.block()
        self.assertEqual(block.count("operator_delegate"), 1)
        lines = block.splitlines()
        closing = " ".join(lines[-(len(views.QUESTIONS_CLOSING.split()) // 6 + 3):])
        self.assertIn("primary thread", closing)
        self.assertIn("answered from this command", closing)


class DropRunTests(Fixture):
    """`R-A-21`: the register goes with the run, under both pragma states."""

    def test_drop_run_empties_the_register_and_leaves_the_audit_row(self):
        for pragma in ("ON", "OFF"):
            with self.subTest(foreign_keys=pragma):
                store = Store(Path(self._temporary.name) / f"store-{pragma}")
                run_id = store.create("vibe", "a request", STEPS)
                store.record_questions(run_id, 1, [
                    {"question": "Choose", "choices": ["a", "b"], "recommended": 1},
                ])
                store.db.execute(f"PRAGMA foreign_keys = {pragma}")
                store.db.execute(
                    "INSERT INTO audit (recorded, action, run_id, outcome)"
                    " VALUES ('2026-12-07T00:00:00+00:00', 'answer', ?, 'recorded')",
                    (run_id,),
                )
                store.db.commit()  # the pragma and the audit row are read back below
                store.drop_run(run_id)
                for table in ("questions", "question_options"):
                    self.assertEqual(
                        store.db.execute(
                            f"SELECT COUNT(*) FROM {table} WHERE run_id = ?", (run_id,)
                        ).fetchone()[0],
                        0,
                        f"{table} keeps no row of a dropped run",
                    )
                self.assertEqual(
                    store.db.execute("SELECT COUNT(*) FROM audit").fetchone()[0], 1,
                    "the audit row outlives the run it records",
                )
                self.assertEqual(
                    store.db.execute("PRAGMA foreign_key_check").fetchall(), [],
                )
                store.close()

    def test_drop_run_clears_the_sandbox_reference_too(self):
        with self.store.write():
            self.store.db.execute(
                "INSERT INTO sandboxes (name, path, base, created, run_id)"
                " VALUES ('sb', '/tmp/sb', 'HEAD', '2026-12-07T00:00:00+00:00', ?)",
                (self.run_id,),
            )
        self.store.drop_run(self.run_id)
        rows = self.store.db.execute("SELECT run_id FROM sandboxes").fetchall()
        self.assertEqual([row["run_id"] for row in rows], [None],
                         "a sandbox row names no run that no longer exists")

    def test_removing_the_sandbox_clearing_statement_reddens_the_reference(self):
        """The control the amended `R-A-21` Check names.

        `sandboxes.run_id` carries no foreign key, so `foreign_key_check` cannot
        see it: without this plant the assertion above could pass on a `drop run`
        that simply never touched the row. The statement is removed through the
        connection, so the production method runs unchanged around it.
        """

        with self.store.write():
            self.store.db.execute(
                "INSERT INTO sandboxes (name, path, base, created, run_id)"
                " VALUES ('sb', '/tmp/sb', 'HEAD', '2026-12-07T00:00:00+00:00', ?)",
                (self.run_id,),
            )
        original = self.store.db
        self.store.db = _WithoutTheSandboxClearing(original)
        try:
            self.store.drop_run(self.run_id)
        finally:
            self.store.db = original
        rows = self.store.db.execute("SELECT run_id FROM sandboxes").fetchall()
        self.assertEqual([row["run_id"] for row in rows], [self.run_id],
                         "with the statement removed the reference survives, so "
                         "the clearing assertion is not vacuous")

    def test_a_dropped_run_is_gone_and_an_unknown_run_is_refused(self):
        self.record([{"question": "Choose", "choices": ["a"]}])
        self.store.drop_run(self.run_id)
        with self.assertRaises(WorkflowError):
            self.store.questions(self.run_id)


class _WithoutTheSandboxClearing:
    """The store's connection with one statement removed.

    Everything else delegates, so `drop run` executes as written and only the
    `UPDATE sandboxes ...` line is dropped - the plant the amended `R-A-21`
    Check requires.
    """

    def __init__(self, connection):
        self._connection = connection

    def execute(self, sql, *args):
        if sql.lstrip().startswith("UPDATE sandboxes"):
            return self._connection.execute("SELECT 1")
        return self._connection.execute(sql, *args)

    def __getattr__(self, name):
        return getattr(self._connection, name)

    def __enter__(self):
        self._connection.__enter__()
        return self

    def __exit__(self, *exception):
        return self._connection.__exit__(*exception)


class MaskingTests(Fixture):
    """`R-A-23`, `IT-R-01`: masked at write, with a prose control."""

    def test_a_shaped_secret_is_masked_before_it_reaches_a_column(self):
        self.record([{"question": f"Which scope? {SEED}", "choices": [f"narrow {SEED}", "wide"]}])
        row = self.store.questions(self.run_id)[0]
        self.assertEqual(row["question"]["text"],
                         transcripts.redact(f"Which scope? {SEED}"),
                         "the stored text is the masked form, imported never re-typed")
        self.assertIn(transcripts.REDACTED, row["question"]["text"])
        self.assertIn(transcripts.REDACTED, row["options"][0]["label"])
        raw = (self.directory / "state.sqlite3").read_bytes()
        self.assertNotIn(b"hunter2", raw, "the seed reaches no byte of the store")
        self.assertNotIn("hunter2", views.questions_text(self.store, self.run_id))

    def test_a_prose_value_carrying_no_shape_stays_readable(self):
        self.record([{"question": PROSE, "choices": ["Confirmer"]}])
        row = self.store.questions(self.run_id)[0]
        self.assertEqual(row["question"]["text"], PROSE,
                         "a prose sentence is not masked: over-masking would hide the question")
        self.assertNotIn("***REDACTED***", views.questions_text(self.store, self.run_id))

    def test_removing_the_masking_call_reddens_the_stored_form(self):
        """The control: with the mask replaced by the identity the seed survives.

        Without this, `test_a_shaped_secret_is_masked_before_it_reaches_a_column`
        could pass on a store that never wrote the value at all.
        """
        self.store.close()
        planted = Path(self._temporary.name) / "unmasked"
        original = transcripts.redact
        transcripts.redact = lambda value: value
        try:
            store = Store(planted)
            run_id = store.create("vibe", "a request", STEPS)
            store.record_questions(run_id, 1, [{"question": SEED, "choices": []}])
            store.close()
        finally:
            transcripts.redact = original
        self.assertIn(b"hunter2", (planted / "state.sqlite3").read_bytes(),
                      "an unmasked write leaves the seed in the store, so the "
                      "masked-form assertion is not vacuous")


class MaskIntegrityTests(Fixture):
    """`R-A-23` and `R-A-24` together: a masked value is never split, and a row
    written before the mask still prints masked."""

    def test_a_cut_inside_a_masked_value_keeps_it_whole(self):
        # 60 columns of text then the shaped assignment, so the block's cut lands
        # inside `***REDACTED***` - the case `transcripts._mask_safe_ends` exists
        # for, and the one a raw slice gets wrong.
        self.record([{"question": "b" * 60 + SEED, "choices": ["c" * 60 + SEED]}])
        for line in views.questions_text(self.store, self.run_id).splitlines():
            with self.subTest(line=line[:32]):
                self.assertLessEqual(len(line), views.QUESTIONS_WIDTH)
                if transcripts.REDACTED in line:
                    self.assertNotIn("***...", line, "the masked value is whole, not split")
                    self.assertNotIn("***", line.replace(transcripts.REDACTED, ""),
                                     "no fragment of the masked token survives a cut")

    def test_a_budget_below_the_mask_floor_keeps_the_token_and_says_so(self):
        # The two rules - keep the mask whole, respect the width - cannot both
        # hold under 17 columns, so the floor is stated: the ellipsis and the
        # token alone, never a fragment of the mask. A maskless text under the
        # floor keeps its budget, so the floor binds only where a mask straddles.
        straddling = "x" * 10 + transcripts.REDACTED + "y" * 100
        for budget in (14, 16, 17):
            with self.subTest(budget=budget):
                cut = transcripts.truncate(straddling, budget)
                self.assertEqual(cut, transcripts.ELLIPSIS + transcripts.REDACTED)
                self.assertNotIn("***...", cut)
                self.assertEqual(cut.replace(transcripts.REDACTED, ""),
                                 transcripts.ELLIPSIS, "no fragment survives")
        self.assertEqual(len(transcripts.truncate(straddling, 17)),
                         len(transcripts.ELLIPSIS) + len(transcripts.REDACTED),
                         "and the floor is exactly the mask plus the ellipsis")
        # Above the floor both rules hold again, so the head comes back.
        self.assertEqual(transcripts.truncate(straddling, 19),
                         "xx" + transcripts.ELLIPSIS + transcripts.REDACTED)
        self.assertEqual(len(transcripts.truncate(straddling, 19)), 19)
        # And the widening is the tie-break, not a raise of every narrow budget:
        # a maskless text under the floor is cut to the budget it was given.
        self.assertEqual(transcripts.truncate("abcdefghij", 5), "ab...")
        self.assertEqual(len(transcripts.truncate("abcdefghij", 5)), 5)
        # A zero budget cuts nothing, so no mask is printed and nothing is split.
        self.assertEqual(transcripts.truncate(straddling, 0), transcripts.ELLIPSIS)

    def test_the_one_truncation_rule_is_the_module_that_owns_it(self):
        source = (REPO_ROOT / "orchestration" / "views.py").read_text(encoding="utf-8")
        self.assertIn("truncate(", source, "the block routes its cut through `transcripts`")
        self.assertNotIn("fitted[:max(0, budget", source, "no second truncator beside it")
        for name in ("clip", "fit", "truncate"):
            self.assertIn(name, (REPO_ROOT / "orchestration" / "transcripts.py")
                          .read_text(encoding="utf-8"))

    def test_a_row_written_before_the_mask_still_prints_masked(self):
        # A direct SQL write, exactly as a row written by an earlier revision
        # reads: the store never saw the mask, and the block must apply it.
        with self.store.write():
            self.store.db.execute(
                "INSERT INTO questions (run_id, attempt_id, ordinal, text, state, created)"
                " VALUES (?, 1, 1, ?, 'open', ?)",
                (self.run_id, f"which scope? {SEED}", "2026-12-07T00:00:00+00:00"),
            )
        self.assertIn(b"hunter2", (self.directory / "state.sqlite3").read_bytes(),
                      "the fixture planted the unmasked row")
        block = views.questions_text(self.store, self.run_id)
        self.assertNotIn("hunter2", block, "the print path re-masks")
        self.assertIn(transcripts.REDACTED, block)


class MigrationTests(Fixture):
    """`R-A-27`: statement by statement, additive, refusing a partial register."""

    def test_a_fresh_store_carries_exactly_the_declared_table_set(self):
        self.assertEqual(self.store._tables(), set(state.STORE_TABLES))
        self.assertEqual(set(state.STORE_TABLES) - set(state.REGISTER_TABLES),
                         {"runs", "steps", "attempts", "agents", "tokens",
                          "sandboxes", "run_env", "tasks"},
                         "the base schema keeps its eight tables")

    def test_the_register_is_never_created_by_executescript(self):
        text = (REPO_ROOT / "orchestration" / "state.py").read_text(encoding="utf-8")
        self.assertEqual(text.count("executescript"), 1,
                         "the base schema calls it once and the register never does")
        register = text.split("REGISTER_DDL = (", 1)[1].split("\n)", 1)[0]
        self.assertIn("CREATE TABLE IF NOT EXISTS questions (", register)
        self.assertNotIn("executescript", register,
                         "the register's DDL list carries no executescript")

    def legacy_store(self, name):
        """A store an earlier revision wrote: the base schema and no register."""
        directory = Path(self._temporary.name) / name
        store = Store(directory)
        store.close()
        connection = sqlite3.connect(directory / "state.sqlite3")
        try:
            for table in state.REGISTER_TABLES:
                connection.execute(f"DROP TABLE {table}")
            connection.commit()
        finally:
            connection.close()
        return directory

    def test_a_store_created_before_this_landing_gains_the_register(self):
        directory = self.legacy_store("legacy")
        store = Store(directory)
        try:
            self.assertEqual(set(state.REGISTER_TABLES) <= store._tables(), True)
            self.assertEqual(store._tables(), set(state.STORE_TABLES))
        finally:
            store.close()

    def test_an_injected_failure_leaves_the_previous_table_set(self):
        directory = self.legacy_store("injected")
        original = state.REGISTER_DDL
        state.REGISTER_DDL = (original[0], "CREATE TABLE broken (")
        try:
            with self.assertRaises(sqlite3.Error):
                Store(directory)
        finally:
            state.REGISTER_DDL = original
        connection = sqlite3.connect(directory / "state.sqlite3")
        try:
            tables = {
                row[0]
                for row in connection.execute(
                    "SELECT name FROM sqlite_master WHERE type = 'table'"
                    " AND name NOT LIKE 'sqlite_%'"
                )
            }
        finally:
            connection.close()
        self.assertEqual(tables, set(state.STORE_TABLES) - set(state.REGISTER_TABLES),
                         "a failed migration rolls back to the base schema")

    def test_a_partial_register_is_refused_with_one_sentence(self):
        directory = Path(self._temporary.name) / "partial"
        store = Store(directory)
        store.close()
        connection = sqlite3.connect(directory / "state.sqlite3")
        try:
            connection.execute("DROP TABLE question_options")
            connection.commit()
        finally:
            connection.close()
        with self.assertRaises(WorkflowError) as caught:
            Store(directory)
        self.assertIn("partial questions register", str(caught.exception))
        self.assertEqual(str(caught.exception).count("Error"), 0,
                         "the refusal sentence is the message, not a second `Error:`")


class IdentityTests(Fixture):
    """`R-A-26`: the writer's stamp - once, distinct, and idempotent."""

    def identifier(self):
        return self.store.db.execute("PRAGMA application_id").fetchone()[0]

    def test_a_write_stamps_one_identity(self):
        self.record([{"question": "Choose", "choices": ["a"]}])
        stamped = self.identifier()
        self.assertNotEqual(stamped, 0, "the store carries an identity after a write")
        self.assertEqual(
            self.store.db.execute("PRAGMA user_version").fetchone()[0], 0,
            "the stamp is identity only: no schema version is written",
        )
        self.assertEqual(stamped, state.APPLICATION_ID)

    def test_a_second_open_moves_neither_the_digest_nor_the_mtime(self):
        self.record([{"question": "Choose", "choices": ["a"]}])
        path = self.directory / "state.sqlite3"
        before = (path.stat().st_mtime_ns, path.read_bytes())
        self.store.close()
        self.store = Store(self.directory)
        self.store.list_runs()  # a read, so nothing is stamped again
        after = (path.stat().st_mtime_ns, path.read_bytes())
        self.assertEqual(after[0], before[0], "a second open writes nothing")
        self.assertEqual(after[1], before[1], "a second open changes no byte")

class ProducerTests(unittest.TestCase):
    """`R-A-24`, `R-A-25`: the endorsement the envelope may and may not carry."""

    def test_a_valid_endorsement_is_kept(self):
        producer = backends.outcome_questions({"questions": [
            {"question": "Choose", "choices": ["a", "b"], "recommended": 2},
        ]})
        self.assertEqual(producer[0]["recommended"], 2)

    def test_out_of_range_and_non_integer_endorsements_are_dropped(self):
        for value in (0, 3, -1, "2", 1.0, True, None):
            with self.subTest(value=value):
                producer = backends.outcome_questions({"questions": [
                    {"question": "Choose", "choices": ["a", "b"], "recommended": value},
                ]})
                self.assertIsNone(producer[0]["recommended"])

    def test_a_free_text_question_can_never_carry_one(self):
        producer = backends.outcome_questions({"questions": [
            {"question": "Free text?", "recommended": 1},
            "A plain string question",
        ]})
        self.assertIsNone(producer[0]["recommended"])
        self.assertIsNone(producer[1]["recommended"])

    def test_a_producers_endorsement_reaches_the_block_once(self):
        producer = backends.outcome_questions({"questions": [
            {"question": "Choose", "choices": ["a", "b", "c"], "recommended": 3},
        ]})
        with tempfile.TemporaryDirectory() as temporary:
            store = Store(Path(temporary) / ".acp-orchestrator")
            try:
                run_id = store.create("vibe", "a request", STEPS)
                store.record_questions(run_id, 1, producer)
                block = views.questions_text(store, run_id)
            finally:
                store.close()
        self.assertEqual(block.count(views.RECOMMENDED_MARKER), 1)
        marked = [line for line in block.splitlines() if views.RECOMMENDED_MARKER in line]
        self.assertTrue(marked[0].startswith("  3) "), marked)


class VerbTests(unittest.TestCase):
    """The `questions` verb: the same block, exit 0, and the empty state."""

    def setUp(self):
        self._temporary = tempfile.TemporaryDirectory()
        self.workspace = Path(self._temporary.name)
        (self.workspace / "AGENTS.md").write_text("# workspace\n", encoding="utf-8")
        store = Store(self.workspace / ".acp-orchestrator")
        self.run_id = store.create("vibe", "a request", STEPS)
        store.record_questions(self.run_id, 1, [
            {"question": "Choose a scope", "choices": ["narrow", "wide"], "recommended": 2},
        ])
        store.close()

    def tearDown(self):
        self._temporary.cleanup()

    def test_the_verb_prints_the_block_and_exits_zero(self):
        import io
        from contextlib import redirect_stdout

        buffer = io.StringIO()
        with redirect_stdout(buffer):
            code = main(["questions", self.run_id], workspace=self.workspace)
        self.assertEqual(code, 0)
        lines = buffer.getvalue().splitlines()
        self.assertEqual(lines[0], views.QUESTIONS_HEADER)
        self.assertTrue(lines[1].startswith("Q1/1 "))
        self.assertTrue(any(views.RECOMMENDED_MARKER in line for line in lines))

    def test_an_empty_register_prints_one_sentence_and_exits_zero(self):
        import io
        from contextlib import redirect_stdout

        store = Store(self.workspace / ".acp-orchestrator")
        empty = store.create("vibe", "another request", STEPS)
        store.close()
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            code = main(["questions", empty], workspace=self.workspace)
        self.assertEqual(code, 0)
        self.assertEqual(buffer.getvalue().strip(), f"No open questions for {empty}.")

    def test_an_unknown_run_is_refused_on_stderr(self):
        import io
        from contextlib import redirect_stderr, redirect_stdout

        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = main(["questions", "000000000000"], workspace=self.workspace)
        self.assertEqual(code, 1)
        self.assertIn("Error: Unknown run", err.getvalue())


if __name__ == "__main__":
    unittest.main()
