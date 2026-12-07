"""The redaction detector's evidence: one invariant, one masked form, two sets.

``orchestration/transcripts.py`` implements Part A section 16.8 ``R-A-03``: one
redaction invariant, the masked form ``key: ***REDACTED***``, a closed key set of
nine names and a closed shape set of eight shapes. This module is that item's
evidence - ``T2b`` of ``docs/plans/acpgen-and-monitor-plan.md`` section 4.8 - and
it is written so that drift reddens it:

- the two closed sets are **read** from the authority, so this module derives the
  key names and the eight shapes from the same text with its own parser and
  compares them with the module under test; a name removed from the authority, a
  ninth name, a reworded shape or a ninth shape each redden a comparison rather
  than pass in silence.
- every name of the closed set is asserted at **capture** and at **read time** on
  every surface that renders a transcript: the CLI pretty path, ``--follow``, the
  MCP tool, the GUI live tail's reset and delta paths, and the read helper.
- each of the eight shapes has a positive fixture and a prose negative, and the
  case tables must cover the closed shape set exactly.
- the masked form is asserted as the **literal** ``***REDACTED***`` on the entry
  points' own output, never by importing the module's constant; a stored
  ``command`` keeps the argv form ``***``; a temp copy that sets the placeholder
  to ``***`` and drops the separator reddens both assertions.
- an argv is asserted by position as well as by shape: every flag spelling of the
  closed key set masks its immediate successor, one prose negative keeps its own
  successor readable, and the record the writer stores for the same argv is
  measured on its own file. The pre-rule detector is not the only control: a temp
  copy of the package with the `redact_argv` call removed leaves the same pair
  readable, so the gate reddens on a **production** regression rather than on a
  test-local copy of the detector.
- the differential against ``achat/monitoring/redact.py`` is one class of bonus
  evidence, never the proof: every property above is asserted without it.
- the two residues of the previous pass are **closed** here, each with the
  primitive that closes it: ``BLK-REDACT-OPEN-KEYS`` by the name-family test
  ``transcripts.is_secret_key``, which full-matches the same derived alternation
  the text stage uses, so ``{"set-cookie": ...}`` masks exactly as
  ``set-cookie: ...`` already did; and ``BLK-REDACT-PROSE-VALUE`` by the
  letters-only rule of ``transcripts.looks_like_credential``, which masks a token
  of eight characters or more that carries a case change past its first letter or
  a four-consonant run - structurally, never by an entropy threshold, which
  measured as unable to separate an English word from a base64 read.

Every asserted property carries a planted-violation control in the same class. The
fixtures are synthetic and **stored**, never captured from a live agent: no ACP
server, no network, no database, no credential.
"""

import ast
import contextlib
import importlib.util
import io
import json
import re
import shutil
import sys
import tempfile
import types
import unittest
import unittest.mock
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

import support.renderer_fixtures as fixtures  # noqa: E402
from achat.monitoring import redact as achat_redact  # noqa: E402
from orchestration import agents, mcp, monitor, transcripts, views  # noqa: E402
from orchestration.state import Store  # noqa: E402

AUTHORITY = REPO_ROOT / "old_spec" / "acpgen_and_monitor.spec"
AUTHORITY_ITEM_HEADING = "**R-A-03 ("

# The literal this module asserts. It is written here on purpose: the entry
# points' output is what is checked, not a constant imported from the module under
# test (`MaskedFormDisciplineTest` proves that discipline with a planted control).
MASKED = "***REDACTED***"
# The form a stored `command` keeps (`agents.mask_command`): the same secret in a
# different field with its own form.
ARGV_MASKED = "***"
WIDTH = transcripts.TRANSCRIPT_WIDTH


def opaque(name):
    """The unmistakable value a planted secret carries under one closed key name."""

    return f"OPAQUE-{name.upper()}-7f3a"


def authority_text():
    """The authority's text, as it stands on disk."""

    return AUTHORITY.read_text(encoding="utf-8")


def authority_redaction_item(text):
    """The authority's ``R-A-03`` item, read with this module's own parser.

    Deliberately not a call into the module under test: what this module asserts
    about that module cannot come from it. The item runs from its heading line to
    the next bullet or heading, so the blank line before the numbered shapes stays
    inside it.
    """

    lines = text.splitlines()
    starts = [index for index, line in enumerate(lines)
              if line.startswith(AUTHORITY_ITEM_HEADING)]
    if len(starts) != 1:
        raise AssertionError(f"the authority must carry one `R-A-03` item, not {len(starts)}")
    end = starts[0]
    while end + 1 < len(lines) and not lines[end + 1].startswith(("- ", "#")):
        end += 1
    return "\n".join(lines[starts[0]:end + 1])


def authority_key_names(text=None):
    """The key names the authority's invariant lists, in the order it lists them."""

    item = authority_redaction_item(authority_text() if text is None else text)
    named = re.search(r"`transcripts\.SECRET_KEYS`:(.+?)\.", item, re.S)
    if named is None:
        raise AssertionError("the invariant no longer names `transcripts.SECRET_KEYS`")
    return tuple(re.findall(r"`([a-z_]+)`", named.group(1)))


def authority_shapes(text=None):
    """The authority's numbered shapes, one whitespace-normalised string each."""

    item = authority_redaction_item(authority_text() if text is None else text)
    chunks = []
    for line in item.splitlines():
        if re.match(r"\d+\. ", line):
            chunks.append([line])
        elif chunks and line.startswith("  "):
            chunks[-1].append(line)  # a shape that wraps onto a continuation line
    return tuple(" ".join(" ".join(chunk).split()) for chunk in chunks)


def claims(shapes, label):
    """How many of the authority's shapes carry one label phrase."""

    return [shape for shape in shapes if label in shape.replace("`", "")]


KEY_NAMES = authority_key_names()
SHAPES = authority_shapes()


def key_records(names=None):
    """One stored record per closed key name, the secret as the payload's first field.

    First, because ``fit()`` clips an ``UPDATE`` line's detail tail at 80 columns: a
    masked field further right would be clipped away and the "no leak" assertion
    would then be unable to fail - the same reason the renderer fixture's sentinel
    sits first.
    """

    return [fixtures.record(seq=index, method="session/update",
                            params={"update": {name: opaque(name), "sessionUpdate": "k"}})
            for index, name in enumerate(KEY_NAMES if names is None else names, start=1)]


def identity(value):
    """The planted violation of a redaction gate: return the value unchanged."""

    return value


def withdrawn_redact(value):
    """The detector as it stood before `T2b`: closed keys only, strings untouched."""

    if isinstance(value, dict):
        return {key: (MASKED if str(key).lower() in KEY_NAMES else withdrawn_redact(item))
                for key, item in value.items()}
    if isinstance(value, list):
        return [withdrawn_redact(item) for item in value]
    return value


def withdrawn_key_masked(name):
    """The key stage before the family test: exact membership on the nine names.

    The open-key residue in one line: `set-cookie` and `client_secret` are not
    strings of `SECRET_KEYS`, so this predicate is False for them and their values
    stayed readable while the same names in a text line were masked.
    """

    return str(name).lower() in KEY_NAMES


def withdrawn_looks_like_credential(token):
    """The credential guard before the letters-only rule: quoted, digit, punctuation.

    Withdrawn on purpose: it is the guard that leaves a letters-only base64 read
    readable (`BLK-REDACT-PROSE-VALUE`), so a positive fixture that passes under it
    proves nothing about the rule this module asserts.
    """

    text = str(token).strip()
    if len(text) >= 2 and text[0] == text[-1] and text[0] in "\"'":
        return True
    return any(character.isdigit() or character in transcripts.CREDENTIAL_PUNCTUATION
               for character in text)


def stop_at_once(_seconds):
    """End `--follow`'s polling loop on its first tick."""

    raise KeyboardInterrupt


class _WorkspaceCase(unittest.TestCase):
    """One workspace, two stored attempts, and the model each surface needs."""

    entries = None

    def setUp(self):
        self.root = fixtures.scratch_directory(self, "redaction-")
        self.stored = fixtures.seeded_run(self.root, self.entries if self.entries
                                          is not None else key_records())
        # A second attempt, stored empty: the delta path needs its own file, or the
        # reset load would consume the records the delta is meant to prove.
        self.stream = fixtures.seeded_run(self.root, [])

    def store(self):
        store = Store(self.stored["directory"])
        self.addCleanup(store.close)
        return store

    def model(self):
        model = monitor.MonitorModel(self.stored["directory"], autostart=False)
        self.addCleanup(model.stop)
        return model

    def request(self, fixture):
        return {"mode": "run", "run": fixture["run"], "step": fixture["step"],
                "attempt": fixture["attempt"]}

    def drain(self, model):
        messages = []
        while True:
            try:
                messages.append(model._tail_out.get_nowait())
            except Exception:
                return messages

    def follow_first_window(self):
        """The first window `transcript --follow` prints, before it starts polling."""

        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            with self.assertRaises(KeyboardInterrupt):
                views.follow_transcript(self.store(), self.stored["run"], self.stored["step"],
                                        None, None, width=WIDTH, poll=0.01,
                                        sleep=stop_at_once)
        return buffer.getvalue().splitlines()[1:]

    def tail_reset_lines(self):
        """The GUI live tail's reset load, as the pane receives it."""

        model = self.model()
        model._refresh_tail(self.store(), self.request(self.stored), [])
        resets = [message for message in self.drain(model) if message["kind"] == "reset"]
        self.assertEqual(len(resets), 1, "a fresh tail must open with exactly one reset")
        return resets[0]["lines"]

    def tail_delta_lines(self):
        """The GUI live tail's delta path: an empty attempt, then the records appended."""

        model = self.model()
        model._refresh_tail(self.store(), self.request(self.stream), [])
        resets = [message for message in self.drain(model) if message["kind"] == "reset"]
        self.assertEqual(len(resets), 1)
        with self.stream["path"].open("a", encoding="utf-8") as handle:
            handle.write(fixtures.jsonl(self.entries if self.entries is not None
                                        else key_records()))
        model._refresh_tail(self.store(), self.request(self.stream), [])
        appended = [message for message in self.drain(model) if message["kind"] == "append"]
        self.assertTrue(appended, "the delta path emitted no append message")
        return [line for message in appended for line in message["lines"]]

    def surface_lines(self):
        """Every read surface, as `name -> lines` with each surface's header dropped."""

        store = self.store()
        result = mcp._call_tool(str(self.root), "orchestration_transcript",
                                {"run": self.stored["run"], "step": self.stored["step"]})
        self.assertFalse(result["isError"])
        return {
            "the CLI pretty path": views.transcript_text(
                store, self.stored["run"], self.stored["step"], None, False, None,
                width=WIDTH).splitlines()[1:],
            "transcript --follow": self.follow_first_window(),
            "the MCP orchestration_transcript tool":
                result["content"][0]["text"].splitlines()[1:],
            "the GUI live tail reset": self.tail_reset_lines(),
            "the GUI live tail delta": self.tail_delta_lines(),
            "the delta read helper":
                transcripts.read_lines_from(self.stored["path"], 0)[0].splitlines(),
        }

    def captured_lines(self, names=None):
        """What the capture path stores for one record per closed key name."""

        fixture = fixtures.seeded_run(fixtures.scratch_directory(self, "redaction-capture-"), [])
        writer = transcripts.TranscriptWriter(fixture["path"])
        for record in key_records(names):
            writer.capture("in", json.dumps(record))
        return fixture["path"].read_text(encoding="utf-8").splitlines()


class ClosedSetsReadFromTheAuthorityTest(unittest.TestCase):
    """The two closed sets come out of the norm text, not out of a typed list."""

    def test_the_key_set_is_the_authority_list_in_order(self):
        self.assertEqual(len(KEY_NAMES), 9, "the invariant lists nine names")
        self.assertEqual(tuple(transcripts.SECRET_KEYS), KEY_NAMES,
                         "the closed key set must be read from `R-A-03`, in its order")

    def test_the_shape_set_is_the_authoritys_eight_shapes_one_to_one(self):
        self.assertEqual(len(SHAPES), 8, "the invariant lists eight shapes")
        labels = [label for label, _ in transcripts.SECRET_SHAPES]
        self.assertEqual(sorted(labels), sorted(transcripts.SHAPE_LABELS))
        for label, text in transcripts.SECRET_SHAPES:
            with self.subTest(label=label):
                self.assertEqual(len(claims(SHAPES, label)), 1,
                                 "each label must claim exactly one authority shape")
                self.assertIn(text.replace("`", ""), [shape.replace("`", "") for shape in SHAPES])
        # Planted violation: reword one shape past its label and the same one-to-one
        # claim finds no owner for it, which is what the import-time check refuses.
        reworded = [shape.replace("a `bearer` token;", "a `bearer` credential;")
                    for shape in SHAPES]
        self.assertNotEqual(reworded, list(SHAPES), "the planting must change a shape")
        self.assertEqual(len(claims(reworded, "bearer token")), 0)

    def test_a_name_removed_from_the_authority_reddens_the_comparison(self):
        planted = authority_text().replace(", `cookie`", "", 1)
        self.assertNotEqual(planted, authority_text(), "the planting must change the text")
        planted_names = authority_key_names(planted)
        self.assertEqual(len(planted_names), len(KEY_NAMES) - 1)
        self.assertNotEqual(planted_names, tuple(transcripts.SECRET_KEYS))
        # Two independent parsers agree on the planted text, so the comparison this
        # class makes is live rather than a second reading of one regex.
        self.assertEqual(tuple(transcripts.secret_keys_from(planted)), planted_names)

    def test_a_name_added_to_the_authority_reaches_the_detector(self):
        planted = authority_text().replace("`, `cookie`.", "`, `cookie`, `passphrase`.", 1)
        planted_names = transcripts.secret_keys_from(planted)
        self.assertEqual(len(planted_names), len(KEY_NAMES) + 1)
        self.assertNotEqual(tuple(planted_names), tuple(transcripts.SECRET_KEYS))
        # Propagation, measured: the alternation built from the planted list covers
        # the new name, so a widened authority widens the detector at the next
        # import. This is also how `cookie` reached the closed set: the widening the
        # operator ordered for `set-cookie` is one name in the norm, and the
        # detector followed it without a second literal.
        alternation = transcripts.key_alternation(planted_names)
        self.assertTrue(re.search(rf"(?i)(?:{alternation})=", "passphrase=opaque-value"))

    def test_a_reworded_shape_reddens_the_shape_read(self):
        planted = authority_text().replace("3. a `bearer` token;", "3. a `bearer` credential;", 1)
        self.assertNotEqual(planted, authority_text(), "the planting must change the text")
        with self.assertRaises(transcripts.WorkflowError):
            transcripts.shape_set_from(planted)

    def test_a_ninth_shape_reddens_the_shape_read(self):
        text = authority_text()
        planted = re.sub(r"(\n8\. a prefixed provider key[^\n]*)",
                         r"\1\n9. a bare provider key", text, count=1)
        self.assertNotEqual(planted, text, "the planting must add a shape")
        self.assertEqual(len(authority_shapes(planted)), len(SHAPES) + 1)
        with self.assertRaises(transcripts.WorkflowError):
            transcripts.shape_set_from(planted)

    def test_a_duplicated_item_reddens_the_item_locator(self):
        text = authority_text()
        planted = text.replace(AUTHORITY_ITEM_HEADING,
                               "**R-A-03 (duplicate).**\n\n" + AUTHORITY_ITEM_HEADING, 1)
        self.assertNotEqual(planted, text)
        with self.assertRaises(transcripts.WorkflowError):
            transcripts.secret_keys_from(planted)

    def test_an_unreadable_authority_fails_closed(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(transcripts.WorkflowError):
                transcripts._authority_text(Path(directory) / "absent.spec")
        # Control: the same reader returns the norm text for the real path.
        self.assertIn(AUTHORITY_ITEM_HEADING, transcripts._authority_text())

    def test_the_alternation_is_the_closed_set_longest_first(self):
        alternation = transcripts.key_alternation(transcripts.SECRET_KEYS)
        self.assertTrue(_is_longest_first(alternation))
        alternatives = alternation.split("|")
        self.assertEqual(len(alternatives), len(KEY_NAMES))
        for name in KEY_NAMES:
            with self.subTest(name=name):
                self.assertIn(re.escape(name).replace("_", "[_-]?"), alternatives)
        # Planted violation: the shortest-first build is what the rule forbids, and
        # the same predicate rejects it.
        self.assertFalse(_is_longest_first("|".join(sorted(alternatives, key=len))))


def _alternative_lengths(alternation):
    """The name length of each alternative, in pattern order."""

    return [len(part.replace("[_-]?", "_")) for part in alternation.split("|")]


def _is_longest_first(alternation):
    """True when the alternatives are ordered longest name first."""

    lengths = _alternative_lengths(alternation)
    return lengths == sorted(lengths, reverse=True)


class KeySetAtCaptureAndOnEverySurfaceTest(_WorkspaceCase):
    """Every closed name, masked where a record is stored and where it is read."""

    def test_capture_masks_every_name_in_the_closed_set(self):
        lines = self.captured_lines()
        self.assertEqual(len(lines), len(KEY_NAMES))
        for line, name in zip(lines, KEY_NAMES):
            with self.subTest(name=name):
                self.assertIn(f'"{name}": "{MASKED}"', line,
                              "the capture path must mask this closed key's value")
                self.assertNotIn(opaque(name), line, "the capture path stored the secret")
        # Planted violation: with the gate removed the same capture stores the
        # secret, so the assertion above is able to fail.
        with unittest.mock.patch.object(transcripts, "redact", identity):
            planted = "\n".join(self.captured_lines())
        self.assertIn(opaque(KEY_NAMES[0]), planted)
        self.assertNotIn(f'"{KEY_NAMES[0]}": "{MASKED}"', planted)

    def test_every_read_surface_masks_every_name(self):
        for surface, lines in self.surface_lines().items():
            joined = "\n".join(lines)
            self.assertTrue(joined.strip(), f"{surface} produced no line, so it cannot mask")
            self.assertEqual(len(lines), len(KEY_NAMES), surface)
            for name in KEY_NAMES:
                with self.subTest(surface=surface, name=name):
                    self.assertIn(f'"{name}": "{MASKED}"', joined)
                    self.assertNotIn(opaque(name), joined, f"{surface} printed the secret")

    def test_without_the_gate_the_same_assertions_redden(self):
        # Planted violation: every binding of the gate returns its input unchanged,
        # so the two assertions above must fail on the same stored fixture. The
        # bindings are distinct names - `transcripts.redact` recurses through its
        # own global, `views` and `monitor` imported theirs by name.
        with unittest.mock.patch.object(transcripts, "redact", identity), \
                unittest.mock.patch.object(views, "redact", identity), \
                unittest.mock.patch.object(monitor, "redact", identity):
            surfaces = self.surface_lines()
        joined = "\n".join(line for lines in surfaces.values() for line in lines)
        for name in KEY_NAMES:
            with self.subTest(name=name):
                self.assertNotIn(f'"{name}": "{MASKED}"', joined)
        self.assertIn(opaque(KEY_NAMES[0]), joined,
                      "the control must show the secret, or it proves nothing")


class PatternStageTest(unittest.TestCase):
    """The eight shapes: one positive fixture and one prose negative each."""

    def test_every_shape_masks_its_positive_to_the_recorded_form(self):
        for label, text, expected in SHAPE_CASES:
            with self.subTest(shape=label, text=text):
                self.assertIn(label, transcripts.SHAPE_LABELS)
                self.assertEqual(transcripts.redact_text(text), expected)
        # Control: the detector before `T2b` applied no shape to a string leaf (its
        # text pass masked a `--flag value` to `***`, and nothing else), so not one
        # row above can pass on it.
        for label, text, expected in SHAPE_CASES:
            with self.subTest(shape=label, text=text):
                self.assertNotEqual(withdrawn_redact(text), expected)

    def test_every_shape_leaves_its_prose_negative_readable(self):
        for label, text in PROSE_CASES:
            with self.subTest(shape=label, text=text):
                self.assertIn(label, transcripts.SHAPE_LABELS)
                self.assertEqual(transcripts.redact_text(text), text)
        # Control: without the credential guard the bare-scheme rule masks prose, so
        # the negative above is the guard's property, not the input's.
        prose = "Basic authentication is required"
        with unittest.mock.patch.object(transcripts, "looks_like_credential",
                                        lambda _token: True):
            self.assertNotEqual(transcripts.redact_text(prose), prose)

    def test_the_two_tables_cover_the_closed_shape_set(self):
        closed = {label for label, _ in transcripts.SECRET_SHAPES}
        self.assertEqual({label for label, _, _ in SHAPE_CASES}, closed)
        self.assertEqual({label for label, _ in PROSE_CASES}, closed)
        # Planted violation: drop one shape from each table and the coverage fails.
        without_url_info = {label for label, _, _ in SHAPE_CASES if label != "URL user info"}
        self.assertNotEqual(without_url_info, closed)
        self.assertNotEqual({label for label, _ in PROSE_CASES if label != "URL user info"},
                            closed)

    def test_the_pattern_stage_runs_on_every_string_leaf(self):
        record = {"note": "token=opaque-value",
                  "nested": [{"text": "client_secret: opaque-value"}],
                  "count": 2, "flag": True, "password": "opaque-value"}
        masked = transcripts.redact(record)
        self.assertEqual(masked["note"], f"token={MASKED}")
        self.assertEqual(masked["nested"][0]["text"], f"client_secret: {MASKED}")
        self.assertEqual(masked["password"], MASKED)
        self.assertEqual(masked["count"], 2)
        self.assertIs(masked["flag"], True)
        self.assertEqual(
            transcripts.redact("Authorization: Bearer eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxIn0.c2ln"),
            f"Authorization: {MASKED}")
        # Planted violation: the detector before `T2b` left every string leaf alone,
        # so the same record keeps the two free-text secrets.
        withdrawn = withdrawn_redact(record)
        self.assertEqual(withdrawn["note"], "token=opaque-value")
        self.assertEqual(withdrawn["nested"][0]["text"], "client_secret: opaque-value")

    def test_a_header_masks_to_the_end_of_its_line(self):
        for text in ("Authorization: Bearer eyJhbGciOiJIUzI1NiJ9.x.y and then more prose",
                     "Proxy-Authorization: Digest username=\"bob\", response=\"opaque-value\"",
                     "authorization: basic dXNlcjpwYXNz"):
            with self.subTest(text=text):
                masked = transcripts.redact_text(text)
                self.assertIn(MASKED, masked)
                self.assertNotIn("opaque-value", masked)
                self.assertTrue(masked.endswith(MASKED), "the line's tail must not survive")
        # Control: the same header name in prose carries no separator, so it stays.
        self.assertEqual(transcripts.redact_text("the Authorization header is documented"),
                         "the Authorization header is documented")


class DictKeyFamilyTest(unittest.TestCase):
    """A dict key is one leaf, so only the key stage can mask it: it knows the family.

    `R-A-03` closes the key set at nine names, and shape 5 masks those same names
    with a prefix and either separator. The text stage reached `set-cookie: ...`
    already; the key stage tested exact membership, so the same name as a dict key
    kept its value. These fixtures are the two sides of that asymmetry.
    """

    # The names the family test must reach: a hyphen for the separator, an
    # underscore, a case difference, and three prefixed forms - `proxy-authorization`
    # is the authority's own example of one.
    FAMILY_KEYS = ("client-secret", "set-cookie", "X-Api-Key", "client_secret",
                   "my_client_secret", "proxy-authorization")

    # Prose negatives: a word carrying no closed name at its end is not a secret
    # key, so its value stays readable.
    PROSE_KEYS = ("session", "tableName", "method", "update")

    def test_every_name_of_the_family_masks_its_value(self):
        for name in self.FAMILY_KEYS:
            with self.subTest(name=name):
                self.assertEqual(transcripts.redact({name: "opaque"}), {name: MASKED})

    def test_the_key_stage_and_the_text_stage_mask_the_same_family(self):
        # One invariant, not two: the same name masks alike as a dict key and in a
        # line. Before the family test the two stages disagreed on every fixture.
        for name in self.FAMILY_KEYS:
            with self.subTest(name=name):
                self.assertEqual(transcripts.redact_text(f"{name}: opaque"),
                                 f"{name}: {MASKED}")

    def test_a_key_outside_the_family_stays_readable(self):
        for name in self.PROSE_KEYS:
            with self.subTest(name=name):
                self.assertEqual(transcripts.redact({name: "opaque"}), {name: "opaque"})
        # Control: the predicate is what admits them, so the negative is the
        # predicate's property and not the fixture's.
        for name in self.PROSE_KEYS:
            with self.subTest(name=name):
                self.assertFalse(transcripts.is_secret_key(name))

    def test_the_old_exact_membership_test_reddens_on_the_same_fixtures(self):
        for name in self.FAMILY_KEYS:
            with self.subTest(name=name):
                self.assertFalse(withdrawn_key_masked(name),
                                 "the withdrawn rule must not know this name")
                self.assertEqual(withdrawn_redact({name: "opaque"}), {name: "opaque"},
                                 "the withdrawn key stage must leave the value readable")
                self.assertNotEqual(withdrawn_redact({name: "opaque"}), {name: MASKED})


class BareSchemeLettersOnlyTest(unittest.TestCase):
    """Shape 4 on a letters-only value: told apart structurally, never by entropy."""

    # The letters-only read the withdrawn guard left readable, and the padded form
    # that already carried digits and padding.
    POSITIVES = ("Basic dXNlcjpwYXNz", "Basic dXNlcjpwYXNzMQ==")

    # Prose: an English word after a bare scheme word capitalises only its first
    # letter and carries vowel structure, so neither signal fires.
    NEGATIVES = ("Basic authentication", "Digest algorithm", "Basic auth")

    def test_a_letters_only_value_is_masked(self):
        for text in self.POSITIVES:
            with self.subTest(text=text):
                scheme, value = text.split()
                masked = transcripts.redact_text(text)
                self.assertEqual(masked, f"{scheme} {MASKED}")
                self.assertNotIn(value, masked)

    def test_prose_after_a_bare_scheme_word_stays_readable(self):
        for text in self.NEGATIVES:
            with self.subTest(text=text):
                self.assertEqual(transcripts.redact_text(text), text)
        # Control: the same prose reddens when the guard is forced, so the negative
        # is the guard's property rather than the fixture's.
        with unittest.mock.patch.object(transcripts, "looks_like_credential",
                                        lambda _token: True):
            self.assertNotEqual(transcripts.redact_text("Basic authentication"),
                                "Basic authentication")

    def test_the_withdrawn_guard_reddens_on_the_letters_only_positive(self):
        with unittest.mock.patch.object(transcripts, "looks_like_credential",
                                        withdrawn_looks_like_credential):
            self.assertEqual(transcripts.redact_text("Basic dXNlcjpwYXNz"),
                             "Basic dXNlcjpwYXNz",
                             "the withdrawn guard must leave the value readable")
            # ...and it still masks the padded form, so the control isolates the
            # letters-only rule rather than the whole guard.
            self.assertEqual(transcripts.redact_text("Basic dXNlcjpwYXNzMQ=="),
                             f"Basic {MASKED}")

    def test_the_signals_are_structural_and_not_an_entropy_threshold(self):
        # Case mixing past the first letter is one signal: base64 draws on 26 upper
        # and 26 lower letters, so an eight-character read is case-uniform with
        # probability 2**-7, while an English word capitalises only its first
        # letter.
        self.assertTrue(transcripts.looks_like_credential("aBcDeFgHiJo"))
        self.assertFalse(transcripts.looks_like_credential("Adequate"))
        # A run of four consonants is the other: base64's 6-bit groups are
        # vowel-poor, an English word is not. `strengths` is the measured cost of
        # the fail-closed side - eight letters with a five-consonant tail.
        self.assertTrue(transcripts.looks_like_credential("strengths"))
        self.assertFalse(transcripts.looks_like_credential("adequate"))
        # And the value the rule exists for carries both.
        self.assertTrue(transcripts.looks_like_credential("dXNlcjpwYXNz"))
        for word in ("authentication", "algorithm", "auth"):
            with self.subTest(word=word):
                self.assertFalse(transcripts.looks_like_credential(word))


class RawSurfaceRedactsTest(unittest.TestCase):
    """`--raw` prints the stored record through the gate, not as it found it.

    Two claims on one branch: a transcript written *before* the argv and family
    rules landed still carries its secret in its stored record, so `--raw` must mask
    it; and a transcript the current writer produced is already masked, so the same
    branch must stay byte-identical to the stored text.
    """

    def store(self, fixture):
        store = Store(fixture["directory"])
        self.addCleanup(store.close)
        return store

    def pre_fix_run(self):
        """A run whose stored line still carries the secret, written to the file by hand.

        Not through `TranscriptWriter`: the writer masks at capture time, so its
        artifact could not hold the bytes this test measures. `json.dumps` with the
        default separators, one line, newline-terminated - a transcript stored
        before the argv and family rules landed, on disk.
        """

        fixture = fixtures.seeded_run(fixtures.scratch_directory(self, "redaction-raw-"), [])
        record = fixtures.record(
            seq=1, method="session/update",
            params={"update": {"sessionUpdate": "tool_call", "set-cookie": "hunter2",
                               "command": ["deploy", "--password", "hunter2"]}})
        fixture["path"].write_text(json.dumps(record) + "\n", encoding="utf-8", newline="\n")
        return fixture, record

    def test_a_pre_fix_record_is_masked_under_raw(self):
        fixture, record = self.pre_fix_run()
        raw = views.transcript_text(self.store(fixture), fixture["run"], fixture["step"],
                                    None, True, None, width=WIDTH)
        self.assertNotIn("hunter2", raw, "`--raw` printed a secret its record still carries")
        self.assertIn(f'"set-cookie": "{MASKED}"', raw, "the family key's value must mask")
        self.assertIn(f'"--password", "{MASKED}"', raw, "the argv successor must mask")
        # Control: the branch as it stood printed `json.dumps(entry["record"])`, so
        # the same stored record reached stdout with the secret twice and the masked
        # form nowhere. The artifact is what carries it, not the assertion.
        self.assertEqual(json.dumps(record).count("hunter2"), 2,
                         "the pre-fix artifact must carry the secret, or this proves nothing")
        self.assertNotIn(MASKED, json.dumps(record), "the withdrawn branch masks nothing")

    def test_a_fresh_artifact_is_byte_identical_under_raw(self):
        fixture = fixtures.seeded_run(
            fixtures.scratch_directory(self, "redaction-raw-fresh-"), [])
        writer = transcripts.TranscriptWriter(fixture["path"])
        for record in (fixtures.record(
                seq=1, method="session/update",
                params={"update": {"sessionUpdate": "tool_call", "set-cookie": "hunter2",
                                   "command": ["deploy", "--password", "hunter2"]}}),
                fixtures.record(seq=2, dir="stderr", level="warn",
                                payload="token=hunter2")):
            writer.capture("in", json.dumps(record))
        written = fixture["path"].read_text(encoding="utf-8")
        self.assertIn(MASKED, written, "the writer masks at capture")
        self.assertNotIn("hunter2", written, "the durable artifact must not carry it")
        raw = views.transcript_text(self.store(fixture), fixture["run"], fixture["step"],
                                    None, True, None, width=WIDTH)
        self.assertEqual(raw + "\n", written,
                         "`--raw` must stay byte-identical to the stored redacted JSONL")
        # The identity above is a measured property, not an accident of an empty
        # file: the masked fields are present on both sides.
        self.assertIn(f'"set-cookie": "{MASKED}"', raw)
        self.assertIn(f'"--password", "{MASKED}"', raw)


class ArgvArrayTest(_WorkspaceCase):
    """An argv arrives one element per token: a secret flag masks its successor.

    The shape rules see one string at a time, so `["deploy", "--password",
    "hunter2"]` carries no shape on either of its last two leaves: the flag element
    has no value after it to mask and the value element has no key before it. The
    norm's positional rule is what closes the pair, and these fixtures are the
    spellings it must cover.
    """

    # One fixture per flag spelling the closed key set admits: the long form, the
    # single-dash form, the attached separator, and two prefixed family names.
    ARGV_CASES = (
        ("long flag", ["deploy", "--password", "hunter2"]),
        ("single-dash flag", ["deploy", "-password", "hunter2"]),
        ("attached separator", ["deploy", "--password=", "hunter2"]),
        ("prefixed family name", ["deploy", "--db-password", "hunter2"]),
        ("hyphenated closed name", ["deploy", "--api-key", "hunter2"]),
    )

    # A stored message whose tool call carries an argv: the shape the capture path
    # sees, and the one `S-12` measured as absent from this suite.
    entries = [fixtures.record(seq=1, method="session/request_permission",
                               params={"toolCall": {"rawInput": {
                                   "command": ["deploy", "--password", "hunter2"]}}})]

    def test_every_flag_spelling_masks_its_successor(self):
        secret = "hunter2"
        for label, argv in self.ARGV_CASES:
            with self.subTest(spelling=label):
                masked = transcripts.redact(argv)
                self.assertEqual(len(masked), len(argv), "the argv keeps its shape")
                self.assertEqual(masked[:-1], argv[:-1], "the flag itself stays readable")
                self.assertEqual(masked[-1], MASKED, "the successor is the secret")
                self.assertNotIn(secret, json.dumps(masked))
        # Planted violation: the detector as it stood before this rule masks no
        # element of any fixture, so not one row above can pass on it.
        for label, argv in self.ARGV_CASES:
            with self.subTest(spelling=label):
                self.assertEqual(withdrawn_redact(argv), argv,
                                 "the pre-rule detector leaves the pair in the clear")

    def test_a_production_copy_without_the_positional_call_leaves_the_pair_clear(self):
        """`N-4`: the control that can redden on a regression is production code.

        `withdrawn_redact` above is this module's own copy of the pre-rule
        detector: it reddens when *this module* drifts, never when
        `transcripts.redact` loses its positional stage. The mutant is the same
        file with the `redact_argv` call removed, so the gate below reddens on
        exactly that regression.
        """
        mutant = mutant_transcripts_without_the_argv_rule(self)
        # The mutation is surgical, measured first: the key stage and the shape
        # stage still run in the copy, so a single missing stage is what the rows
        # below detect rather than a copy that trails production wholesale.
        self.assertEqual(mutant.redact({"password": "hunter2"}), {"password": MASKED})
        self.assertEqual(mutant.redact_text("--password=hunter2"), f"--password={MASKED}")
        for label, argv in self.ARGV_CASES:
            with self.subTest(spelling=label):
                left_clear = mutant.redact(argv)
                self.assertEqual(len(left_clear), len(argv), "the argv keeps its shape")
                self.assertEqual(left_clear[:-1], argv[:-1], "the flag stays readable")
                self.assertEqual(left_clear[-1], "hunter2",
                                 "the copy without the call leaves the successor readable")
                self.assertEqual(transcripts.redact(argv)[-1], MASKED,
                                 "the module under test masks the same successor")
        # A record, because that is the shape the capture and read paths hand over:
        # the mutation survives the recursion a real transcript goes through.
        record = {"command": ["deploy", "--password", "hunter2"]}
        self.assertIn("hunter2", json.dumps(mutant.redact(record)),
                      "the mutated copy would store and print the secret")
        self.assertNotIn("hunter2", json.dumps(transcripts.redact(record)),
                         "the module under test stores none of it")

    def test_a_pair_inside_one_element_is_masked_by_the_text_stage(self):
        self.assertEqual(transcripts.redact(["--password=hunter2"]),
                         [f"--password={MASKED}"])
        self.assertEqual(transcripts.redact_text("deploy --password hunter2"),
                         f"deploy --password {MASKED}")

    def test_a_prose_negative_keeps_its_successor_readable(self):
        # A closed key name in prose is not a flag: no leading dash, no separator,
        # so the positional rule does not fire and the next element is prose too.
        prose = ["the password field is empty", "rotated quarterly"]
        self.assertEqual(transcripts.redact(prose), prose)
        # And a flag of another name is not a secret flag, so its value stays.
        self.assertEqual(transcripts.redact(["--help", "hunter2"]), ["--help", "hunter2"])
        # Control: the same two lists with a secret flag in front do mask.
        self.assertEqual(transcripts.redact(["--password", "rotated quarterly"])[1], MASKED)

    def test_the_writer_masks_the_array_in_the_durable_artifact(self):
        # The durable artifact: what the writer stores, measured on its own file.
        # `--raw` is byte-identical to that artifact by norm, so this one file is
        # the evidence for both claims: no argv secret is stored, and none is read.
        captured = fixtures.seeded_run(fixtures.scratch_directory(self, "redaction-argv-"), [])
        writer = transcripts.TranscriptWriter(captured["path"])
        for entry in self.entries:
            writer.capture("in", json.dumps(entry))
        stored = captured["path"].read_text(encoding="utf-8")
        self.assertNotIn("hunter2", stored, "the durable artifact must not carry it")
        self.assertIn(MASKED, stored)
        captured_store = Store(captured["directory"])
        self.addCleanup(captured_store.close)
        raw = views.transcript_text(captured_store, captured["run"], captured["step"],
                                    None, True, None, width=WIDTH)
        self.assertNotIn("hunter2", raw, "`--raw` prints the stored redacted JSONL")

    def test_the_read_gate_masks_the_array_on_every_surface(self):
        # A stored record that still carries the secret - the read gate's own
        # input, so a surface that un-masks has nowhere to hide.
        self.assertIn("hunter2", self.stored["path"].read_text(encoding="utf-8"))
        pretty = views.transcript_text(self.store(), self.stored["run"], self.stored["step"],
                                      None, False, None, width=WIDTH)
        self.assertNotIn("hunter2", pretty, "the UPDATE render must not carry it")
        for surface, lines in self.surface_lines().items():
            with self.subTest(surface=surface):
                self.assertNotIn("hunter2", "\n".join(lines))


class MaskedFormAtTheEntryPointsTest(_WorkspaceCase):
    """`key: ***REDACTED***` on the output, `***` on a stored command."""

    # The secret is the payload's first field: `fit()` clips the detail tail at 80
    # columns, so a masked field further right would be clipped away and the
    # assertions below could not fail.
    entries = key_records(["password"])

    def test_the_cli_line_carries_the_norm_literal(self):
        text = views.transcript_text(self.store(), self.stored["run"], self.stored["step"],
                                     None, False, None, width=WIDTH)
        self.assertIn(f'"password": "{MASKED}"', text)
        self.assertNotIn(opaque("password"), text)

    def test_a_free_text_assignment_masks_to_the_norm_literal(self):
        self.assertEqual(transcripts.redact_text("x-api-key: opaque-value"),
                         f"x-api-key: {MASKED}")
        self.assertEqual(transcripts.redact_text("client_secret: opaque-value"),
                         f"client_secret: {MASKED}")
        # The separator is kept as found: an assignment keeps its `=`, a flag keeps
        # the space that separates it from its value.
        self.assertEqual(transcripts.redact_text("client_secret=opaque-value"),
                         f"client_secret={MASKED}")
        self.assertEqual(transcripts.redact_text("--password opaque-value"),
                         f"--password {MASKED}")

    def test_a_stored_command_keeps_the_argv_form(self):
        masked = agents.mask_command("plan --password hunter2 --token abcdef")
        self.assertEqual(masked, f"plan --password {ARGV_MASKED} --token {ARGV_MASKED}")
        self.assertNotIn(MASKED, masked, "a stored command keeps the argv form")
        # The two forms are distinguished rather than one string asserted twice: the
        # same command through the transcript detector carries the norm literal.
        self.assertEqual(transcripts.redact_text("plan --password hunter2 --token abcdef"),
                         f"plan --password {MASKED} --token {MASKED}")

    def test_a_copy_with_the_argv_form_and_no_separator_reddens_both_assertions(self):
        mutant = mutant_transcripts(self)
        assertions = (("x-api-key: opaque-value", f"x-api-key: {MASKED}"),
                      ("--password opaque-value", f"--password {MASKED}"))
        for text, expected in assertions:
            with self.subTest(text=text):
                self.assertNotEqual(mutant.redact_text(text), expected,
                                    "the contorted copy must redden this assertion")
                self.assertEqual(transcripts.redact_text(text), expected,
                                 "and the module under test must satisfy it")


class MaskedFormDisciplineTest(unittest.TestCase):
    """The expected literal is not read back out of the module under test."""

    def test_this_module_reads_no_constant_of_the_module_under_test(self):
        source = Path(__file__).read_text(encoding="utf-8")
        self.assertEqual(module_constant_reads(source), [])
        # Planted violation: the scan must see the import-shaped read.
        self.assertEqual(module_constant_reads("value = transcripts.REDACTED"),
                         ["transcripts.REDACTED"])


MASKED_FORM_NAMES = ("REDACTED", "SHAPE_PATTERNS")

# The three files that define the masked form. `AC-21a` reads the same three with
# a grep; this tuple is the mechanism its "a planted alias reddens" limb needs, so
# a fourth definition cannot land without reddening a test.
MASKED_FORM_DEFINERS = ("acpgen/log.py", "achat/monitoring/redact.py",
                        "orchestration/transcripts.py")


class MaskedFormKnownersTest(unittest.TestCase):
    """One masked form means one set of definitions, and the set is measured."""

    def test_exactly_three_files_define_the_masked_form(self):
        self.assertEqual(sorted(masked_form_definers(REPO_ROOT)),
                         sorted(MASKED_FORM_DEFINERS),
                         "a fourth definition of the masked form must redden this")

    def test_a_planted_alias_reddens_the_set(self):
        root = Path(tempfile.mkdtemp(prefix="redaction-alias-"))
        self.addCleanup(shutil.rmtree, root, True)
        for relative in MASKED_FORM_DEFINERS:
            target = root / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(REPO_ROOT / relative, target)
        self.assertEqual(sorted(masked_form_definers(root)), sorted(MASKED_FORM_DEFINERS))
        (root / "orchestration" / "views.py").write_text(
            'REDACTED = "***REDACTED***"\n', encoding="utf-8", newline="\n")
        self.assertNotEqual(sorted(masked_form_definers(root)),
                            sorted(MASKED_FORM_DEFINERS),
                            "the alias the tester planted must redden the set")


MASKED_FORM_DEFINITION = re.compile(r'^\s*REDACTED\s*=\s*["\']')


def masked_form_definers(root):
    """Every file under the three shipped trees that defines the masked form.

    Relative paths, sorted at the call site. `root` is a parameter so a plant can
    be measured in a temp tree rather than by editing production code.
    """

    found = []
    for tree in ("acpgen", "orchestration", "achat"):
        for path in sorted((Path(root) / tree).rglob("*.py")):
            text = path.read_text(encoding="utf-8", errors="replace")
            if any(MASKED_FORM_DEFINITION.match(line) for line in text.splitlines()):
                found.append(path.relative_to(root).as_posix())
    return found


def module_constant_reads(source):
    """Every read of the masked-form constant or pattern table, as `transcripts.<x>`."""

    found = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Attribute) and node.attr in MASKED_FORM_NAMES:
            found.append(ast.unparse(node))
    return found


def mutant_package(testcase):
    """A temp copy of the package and its authority, ready to be mutated in place.

    The copy carries its own `spec/` because the detector resolves the authority
    from the package's parent directory - the same rule that makes the copy
    importable. Mutants are file edits of this copy and nothing else: the module
    under test is never patched, so an assertion measured against a mutant is an
    assertion measured against production code that would regress.
    """

    root = Path(tempfile.mkdtemp(prefix="redaction-mutant-"))
    testcase.addCleanup(shutil.rmtree, root, True)
    package = root / "orchestration"
    shutil.copytree(REPO_ROOT / "orchestration", package)
    (root / "old_spec").mkdir()
    shutil.copy(AUTHORITY, root / "old_spec" / AUTHORITY.name)
    return root, package


# The one line `redact()` runs to mask an argv by position. The mutant below
# removes the call and leaves the definition, so the copy still imports.
ARGV_RULE_CALL = "        return redact_argv(value)"


def mutant_transcripts_without_the_argv_rule(testcase):
    """A temp copy whose `redact()` no longer masks an argv by position.

    The control `N-4` asks for: `withdrawn_redact` is a test-local copy of the
    pre-rule detector, so it cannot redden when the production rule regresses,
    while this copy *is* production code with one call removed. The replacement
    recurses into the elements, so the key stage and the shape stage still run on
    every leaf and the only stage missing is the positional one.
    """

    root, package = mutant_package(testcase)
    source = (package / "transcripts.py").read_text(encoding="utf-8")
    testcase.assertIn(ARGV_RULE_CALL, source, "the argv masking call moved")
    planted = source.replace(ARGV_RULE_CALL, "        return [redact(item) for item in value]", 1)
    (package / "transcripts.py").write_text(planted, encoding="utf-8", newline="\n")
    return load_module(root, "transcripts")


def mutant_transcripts(testcase):
    """A temp copy of the package whose masked form is `***` with no separator.

    The plan's contortion (section 4.8): the placeholder becomes the argv form and
    the separator is dropped, so both masked-form assertions must redden.
    """

    root, package = mutant_package(testcase)
    source = (package / "transcripts.py").read_text(encoding="utf-8")
    planted = source.replace(f'REDACTED = "{MASKED}"', f'REDACTED = "{ARGV_MASKED}"', 1)
    testcase.assertNotEqual(planted, source, "the placeholder line moved")
    separated = "    return match.group(1) + match.group(2) + REDACTED"
    testcase.assertIn(separated, planted, "the separator line moved")
    planted = planted.replace(separated, "    return match.group(1) + REDACTED", 1)
    (package / "transcripts.py").write_text(planted, encoding="utf-8", newline="\n")
    return load_module(root, "transcripts")


def load_module(root, name):
    """Import ``<root>/orchestration/<name>.py`` as a fresh module of a fresh package.

    The package name is synthetic so the copy cannot shadow the installed
    `orchestration` package, and its `__path__` is the copy's directory so the
    module's relative imports resolve inside the copy.
    """

    package_name = "mutant_" + re.sub(r"\W", "_", root.name)
    package = types.ModuleType(package_name)
    package.__path__ = [str(root / "orchestration")]
    sys.modules[package_name] = package
    spec = importlib.util.spec_from_file_location(f"{package_name}.{name}",
                                                  root / "orchestration" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class DifferentialAgainstAchatRedactionTest(unittest.TestCase):
    """Bonus evidence: the same corpus through `achat/monitoring/redact.py`.

    The authority calls the shape set "taken from `achat/monitoring/redact.py`", so
    the two implementations are compared. This class is a bonus, never the proof:
    every property is asserted above without it, and no assertion here is what
    makes `T2b` satisfied. Nothing in this module changes `achat`'s behaviour - it
    is read, never patched.
    """

    def test_the_closed_key_set_is_a_subset_of_the_achats(self):
        self.assertEqual(set(transcripts.SECRET_KEYS) - set(achat_redact.SECRET_KEYS), set())
        # Control: the closed set is genuinely narrower, so the subset relation is
        # information rather than a tautology over two equal sets.
        self.assertNotEqual(set(achat_redact.SECRET_KEYS) - set(transcripts.SECRET_KEYS), set())

    def test_both_implementations_mask_every_closed_key_name(self):
        record = {name: opaque(name) for name in KEY_NAMES}
        for module in (transcripts, achat_redact):
            masked = str(module.redact(record))
            for name in KEY_NAMES:
                with self.subTest(module=module.__name__, name=name):
                    self.assertNotIn(opaque(name), masked)

    def test_the_two_implementations_agree_where_the_authority_takes_the_shape(self):
        for text in ACHAT_AGREEMENTS:
            with self.subTest(text=text):
                self.assertEqual(achat_redact.redact_text(text), transcripts.redact_text(text))
                self.assertIn(MASKED, transcripts.redact_text(text))

    def test_the_recorded_divergences_stay_divergent(self):
        # Recorded, not hidden: these are the rows where the transcripts detector
        # masks what `achat`'s patterns leave (its key set has no `client_secret`
        # family and its header rule stops at the scheme word). If one starts to
        # agree, this test reddens and the record in the note is re-measured.
        for text in ACHAT_DIVERGENCES:
            with self.subTest(text=text):
                self.assertNotEqual(achat_redact.redact_text(text), transcripts.redact_text(text))
                self.assertIn(MASKED, transcripts.redact_text(text))


ACHAT_AGREEMENTS = (
    "x-api-key: opaque-value",
    "challenge Basic dXNlcjpwYXNzMQ==",
    "digest username=\"bob\", response=\"opaque-value\"",
    "results: Bearer abc12345xyz",
    "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxIn0.c2ln",
    "clone https://bob:hunter2@example.test/repo.git",
    "key sk-live-9f8c7d6e5b4a here",
    "ghp_16CharsLongToken123",
    "github_pat_11ABCDEFG_abcdefghij",
)

ACHAT_DIVERGENCES = (
    "client_secret=opaque-value",
    "my_client_secret=opaque-value",
    "--password opaque-value",
    "Authorization: Bearer eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxIn0.c2ln",
    "Proxy-Authorization: Digest username=\"bob\", response=\"opaque-value\"",
)


class ClosedResidueTest(unittest.TestCase):
    """The two residues of the previous pass, closed by code and measured closed.

    ``BLK-REDACT-PROSE-VALUE`` and ``BLK-REDACT-OPEN-KEYS`` were registered as
    admissible. Each test below asserts the closure, keeps the prose negative that
    made the residue admissible in the first place, and shows the withdrawn rule
    leaving the same fixture readable - so the closure is what the assertion
    measures, not the fixture.
    """

    def test_blk_redact_prose_value_is_closed_for_a_letters_only_read(self):
        # Closed: a letters-only base64 read is masked by its structure.
        self.assertEqual(transcripts.redact_text("Basic dXNlcjpwYXNz"), f"Basic {MASKED}")
        # The prose that made the residue admissible stays readable.
        self.assertEqual(transcripts.redact_text("Basic authentication is required"),
                         "Basic authentication is required")
        # Control: the withdrawn guard reads the same value and keeps it.
        with unittest.mock.patch.object(transcripts, "looks_like_credential",
                                        withdrawn_looks_like_credential):
            self.assertEqual(transcripts.redact_text("Basic dXNlcjpwYXNz"),
                             "Basic dXNlcjpwYXNz",
                             "the withdrawn guard must leave the value readable")
            self.assertEqual(transcripts.redact_text("Basic dXNlcjpwYXNzMQ=="),
                             f"Basic {MASKED}")

    def test_blk_redact_open_keys_is_closed_for_the_name_family(self):
        # Closed: `cookie` is a closed name, so `set-cookie` and the `client_secret`
        # family mask as dict keys exactly as they already masked in a text line.
        for name in ("set-cookie", "client_secret"):
            with self.subTest(name=name):
                self.assertEqual(transcripts.redact({name: "opaque-value"}),
                                 {name: MASKED})
                # Control: exact membership keeps the same value readable, so this
                # assertion had to redden before the family test.
                self.assertEqual(withdrawn_redact({name: "opaque-value"}),
                                 {name: "opaque-value"})
        # A name the family does not reach is still not a closed key: `private_key`
        # carries no closed name at its end, so only its value's own shape masks it.
        self.assertEqual(transcripts.redact({"private_key": "opaque-value"}),
                         {"private_key": "opaque-value"})
        self.assertEqual(transcripts.redact({"private_key": "token=opaque-value"}),
                         {"private_key": f"token={MASKED}"})
        # Controls: a closed name masks the same value - including `cookie`, the
        # name the earlier widening added - and the text form masks alike.
        self.assertEqual(transcripts.redact({"auth": "opaque-value"}), {"auth": MASKED})
        self.assertEqual(transcripts.redact({"cookie": "opaque-value"}), {"cookie": MASKED})
        self.assertEqual(transcripts.redact_text("set-cookie: opaque-value"),
                         f"set-cookie: {MASKED}")


SHAPE_CASES = (
    # Shape 1: a closed key name, a separator and a scheme word, to end of line.
    ("authorization header",
     'Proxy-Authorization: Digest username="bob", response="opaque-value"',
     f"Proxy-Authorization: {MASKED}"),
    ("authorization header",
     "Authorization: Bearer eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxIn0.c2ln",
     f"Authorization: {MASKED}"),
    # Shape 2: a Digest credential set with no keyword in front of it.
    ("credential set", 'digest username="bob", response="opaque-value"', f"digest {MASKED}"),
    # Shape 3: a bearer token.
    ("bearer token", "results: Bearer abc12345xyz", f"results: Bearer {MASKED}"),
    # Shape 4: a bare scheme word and a credential-shaped value.
    ("bare scheme word", "challenge Basic dXNlcjpwYXNzMQ==", f"challenge Basic {MASKED}"),
    # Shape 5: an assignment on a secret key name - the `=` form, the `:` form, a
    # word-character prefix, the `x-api-key` family and the flag shape.
    ("assignment on a secret key", "client_secret=opaque-value",
     f"client_secret={MASKED}"),
    ("assignment on a secret key", "client_secret: opaque-value",
     f"client_secret: {MASKED}"),
    ("assignment on a secret key", "my_client_secret=opaque-value",
     f"my_client_secret={MASKED}"),
    ("assignment on a secret key", "x-api-key: opaque-value", f"x-api-key: {MASKED}"),
    ("assignment on a secret key", "api-key=opaque-value", f"api-key={MASKED}"),
    ("assignment on a secret key", "--password opaque-value", f"--password {MASKED}"),
    # Shape 6: a JSON Web Token.
    ("JSON Web Token", "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxIn0.c2ln", MASKED),
    # Shape 7: URL user info.
    ("URL user info", "clone https://bob:hunter2@example.test/repo.git",
     f"clone https://{MASKED}@example.test/repo.git"),
    # Shape 8: a prefixed provider key.
    ("prefixed provider key", "key sk-live-9f8c7d6e5b4a here", f"key {MASKED} here"),
    ("prefixed provider key", "ghp_16CharsLongToken123", MASKED),
    ("prefixed provider key", "github_pat_11ABCDEFG_abcdefghij", MASKED),
)

PROSE_CASES = (
    ("authorization header", "the authorization header is documented"),
    ("credential set", "a digest of the file is printed"),
    ("bearer token", "a bearer flow needs no credential"),
    ("bare scheme word", "Basic authentication is required"),
    ("assignment on a secret key", "the password field is empty"),
    ("JSON Web Token", "eyJ is the base64 lead-in of a JWT"),
    ("URL user info", "see https://example.test/info@home for the notes"),
    ("prefixed provider key", "a risk-averse reader keeps the sk- prefix in prose"),
)


if __name__ == "__main__":
    unittest.main()
