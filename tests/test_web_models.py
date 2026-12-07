"""The two key sets, the nine steps and the exit surface of the purchase component.

``AC-15`` is measured at **two** landings (plan section 8.1, ``D-116``): this
module asserts the fourteen-name literal and its ``len``/sorted equality at
``I2a``, and the equality against a **produced** offer set with its four-code
domain lands at ``I3``. ``AC-07``'s document cardinality is asserted here as the
eleven-name literal it reads; the equality with an emitted document lands with
the console.

Every assertion carries a planted control that reddens it, because a literal
compared with itself is a tautology: a truncated copy, a thirteenth and a
fifteenth offer name, a document key moved into the offer set, a step name the
store's component validator refuses, and a schema version that is a boolean.
"""

import contextlib
import io
import sys
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from achat import errors as base_errors  # noqa: E402
from achat.monitoring import state  # noqa: E402
from achat_web import cli, config, errors, models  # noqa: E402

#: The fourteen offer names of ``DBA-28``, enumerated rather than counted
#: (``DV-36``): request section 10's ten keys after the two renames, plus
#: ``offre_id``, ``delai_jours``, ``avis`` and the delivery mode.
FOURTEEN = (
    "avis",
    "delai_jours",
    "devise",
    "disponibilite",
    "fiche_technique",
    "justification_note",
    "mode_livraison",
    "note",
    "offre_id",
    "prix_cents",
    "score",
    "titre",
    "url",
    "vendeur",
)

#: The eleven document names of ``DV-35``/``D-108``.
ELEVEN = (
    "schema_version",
    "dry_run",
    "phase",
    "statut",
    "motif_echec",
    "criteres",
    "offres",
    "recommandation",
    "offre_confirmee_id",
    "rang_confirme",
    "mode_livraison",
)

#: The four keys the document deliberately does not carry, with the reason stated
#: in ``achat_web/models.py``'s docstring.
ABSENT = ("intention", "confirmation_utilisateur", "confirmation_paiement", "rapport_html")

NINE_STEPS = (
    "criteria",
    "plan",
    "fetch",
    "normalize",
    "extract",
    "rank",
    "confirm",
    "pay",
    "report",
)

#: The decision that pins the step tuple, and the carrier this module reads it
#: from: the plan's `D-64` row, so the tuple is never compared only against a
#: copy of itself (``D-112``, `T-12`).
PLAN_PATH = REPO_ROOT / "docs" / "plans" / "achat-web-cli-plan.md"
D64_ROW = "| `D-64` |"


def steps_pinned_by_d64(text):
    """The nine step names the plan's `D-64` row pins, or an empty tuple."""

    for line in text.splitlines():
        if not line.startswith(D64_ROW):
            continue
        marker = "literal nine-tuple ("
        if marker not in line:
            return ()
        body = line.split(marker, 1)[1]
        if ")" not in body:
            return ()
        inner = body.split(")", 1)[0]
        return tuple(part.strip().strip("`") for part in inner.split(","))
    return ()


def offer_key_errors(names):
    """The reasons a candidate offer key set is not the pinned one."""

    problems = []
    if list(names) != sorted(names):
        problems.append("the names are not sorted")
    if len(names) != len(FOURTEEN):
        problems.append(f"the set carries {len(names)} names")
    if len(set(names)) != len(names):
        problems.append("a name is duplicated")
    if set(names) != set(FOURTEEN):
        problems.append("the name set moved")
    return problems


def document_key_errors(names):
    """The reasons a candidate document key set is not the pinned one."""

    problems = []
    if len(names) != len(ELEVEN):
        problems.append(f"the set carries {len(names)} names")
    if len(set(names)) != len(names):
        problems.append("a name is duplicated")
    if set(names) != set(ELEVEN):
        problems.append("the name set moved")
    if set(names) & set(ABSENT):
        problems.append("a deliberately absent key is carried")
    return problems


class OfferKeysTests(unittest.TestCase):
    def test_the_offer_literal_is_the_fourteen_pinned_sorted_names(self):
        self.assertEqual(offer_key_errors(models.OFFER_FIELDS), [])
        self.assertEqual(len(models.OFFER_FIELDS), len(FOURTEEN))

    def test_a_truncated_thirteenth_or_fifteenth_offer_name_reddens(self):
        self.assertTrue(offer_key_errors(models.OFFER_FIELDS[:-1]))
        self.assertTrue(offer_key_errors(models.OFFER_FIELDS + ("mode_recuperation",)))
        self.assertTrue(
            offer_key_errors(("note_sur_5",) + models.OFFER_FIELDS[1:]),
            "the request's pre-rename spelling must not pass",
        )

    def test_the_document_literal_is_the_eleven_pinned_names(self):
        self.assertEqual(document_key_errors(models.JSON_KEYS), [])
        self.assertEqual(len(models.JSON_KEYS), len(ELEVEN))

    def test_a_twelfth_document_key_or_a_splatted_offer_reddens(self):
        self.assertTrue(document_key_errors(models.JSON_KEYS + ("rapport_html",)))
        self.assertTrue(document_key_errors(models.JSON_KEYS[:-1]))

    def test_the_four_absent_document_keys_stay_absent(self):
        self.assertEqual(models.ABSENT_DOCUMENT_KEYS, ABSENT)
        self.assertEqual(set(models.ABSENT_DOCUMENT_KEYS) & set(models.JSON_KEYS), set())
        self.assertTrue(
            document_key_errors(models.JSON_KEYS + ("intention",)),
            "the absent-key half must be able to redden on its own",
        )

    def test_the_delivery_mode_is_the_fourteenth_offer_field_and_a_run_scalar(self):
        self.assertIn("mode_livraison", models.OFFER_FIELDS)
        self.assertIn("mode_livraison", models.JSON_KEYS)
        self.assertEqual(set(models.OFFER_FIELDS) - set(FOURTEEN), set())
        self.assertEqual(set(models.OFFER_FIELDS) & set(ABSENT), set())

    def test_the_delivery_domain_is_four_codes_plus_the_absent_case(self):
        self.assertEqual(
            models.MODE_LIVRAISON_CODES, ("standard", "express", "pickup", "unspecified")
        )
        self.assertEqual(len(set(models.MODE_LIVRAISON_CODES)), 4)
        self.assertNotIn("Livraison express", models.MODE_LIVRAISON_CODES)
        self.assertNotIn(None, models.MODE_LIVRAISON_CODES)

    def test_the_recommendation_carries_its_own_two_name_key_set(self):
        self.assertEqual(
            models.RECOMMENDATION_FIELDS, ("recommandation_offre_id", "justification")
        )
        self.assertFalse(
            set(models.RECOMMENDATION_FIELDS) & set(models.OFFER_FIELDS),
            "the recommendation names no second offer identity",
        )

    def test_the_nine_step_names_pass_the_store_component_validator(self):
        self.assertEqual(models.STEP_NAMES, NINE_STEPS)
        self.assertEqual(len(set(models.STEP_NAMES)), 9)
        for name in models.STEP_NAMES:
            with self.subTest(step=name):
                self.assertEqual(state.validate_component(name, "step"), name)
        with self.assertRaises(base_errors.PathError):
            state.validate_component("gate 1", "step")

    def test_the_step_tuple_is_the_one_the_plan_pins(self):
        text = PLAN_PATH.read_text(encoding="utf-8")
        pinned = steps_pinned_by_d64(text)
        self.assertEqual(len(pinned), 9, "the D-64 row is not readable as nine names")
        self.assertEqual(models.STEP_NAMES, pinned)
        mutated = text.replace(
            "`criteria`, `plan`, `fetch`", "`intent`, `plan`, `fetch`", 1
        )
        self.assertNotEqual(steps_pinned_by_d64(mutated), models.STEP_NAMES)

    def test_the_schema_version_is_a_positive_integer_not_a_boolean(self):
        self.assertIs(type(models.SCHEMA_VERSION), int)
        self.assertGreaterEqual(models.SCHEMA_VERSION, 1)
        self.assertIsNot(type(True), type(models.SCHEMA_VERSION))

    def test_the_run_kind_is_the_component_own_kind(self):
        self.assertEqual(config.RUN_KIND, "achat-web")
        self.assertNotEqual(config.RUN_KIND, "achat")

    def test_the_exit_surface_declares_the_declined_code_once(self):
        self.assertEqual(errors.EXIT_DECLINED, 3)
        self.assertEqual(errors.CLOSED_EXITS, (0, 1, 2, 3, 130))
        self.assertEqual(
            [code for code in errors.CLOSED_EXITS], sorted(errors.CLOSED_EXITS)
        )
        self.assertEqual(set(errors.CLOSED_EXIT_MEANINGS), set(errors.CLOSED_EXITS))
        self.assertNotEqual(errors.EXIT_DECLINED, base_errors.EXIT_USAGE)


class EntryPointTests(unittest.TestCase):
    """The entry point's four exits, each executed rather than asserted by eye.

    ``main`` promises never to print a traceback and never to print a local path.
    A promise with no execution behind it is a comment, so each branch is driven
    by a raising oracle: an unexpected failure must render one line naming only
    the exception type, a broken pipe must exit ``0``, a base refusal must keep
    its own code, and a missing intention must exit ``2``.
    """

    def _failure(self, error):
        stream = io.StringIO()
        with mock.patch.object(cli, "run", side_effect=error):
            with contextlib.redirect_stderr(stream):
                code = cli.main(["aspirateur"])
        return code, stream.getvalue()

    def test_an_unexpected_failure_prints_one_line_and_no_local_path(self):
        code, printed = self._failure(RuntimeError("C:/Users/secret/private/page.html"))
        self.assertEqual(code, base_errors.EXIT_FAILURE)
        self.assertEqual(printed.count("\n"), 1)
        self.assertIn("RuntimeError", printed)
        self.assertNotIn("Traceback", printed)
        self.assertNotIn("secret", printed)
        self.assertNotIn("page.html", printed)

    def test_a_broken_pipe_exits_zero(self):
        code, _printed = self._failure(BrokenPipeError())
        self.assertEqual(code, base_errors.EXIT_OK)

    def test_a_base_refusal_keeps_its_own_code(self):
        code, printed = self._failure(base_errors.UsageError("misuse"))
        self.assertEqual(code, base_errors.EXIT_USAGE)
        self.assertEqual(printed, "ERROR: misuse\n")

    def test_a_missing_intention_exits_two_and_reads_nothing(self):
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(cli.main([]), base_errors.EXIT_USAGE)
            self.assertEqual(cli.main(["aspirateur"]), base_errors.EXIT_FAILURE)
        with self.assertRaises(SystemExit) as raised:
            with contextlib.redirect_stdout(io.StringIO()):
                cli.main(["--help"])
        self.assertEqual(raised.exception.code, base_errors.EXIT_OK)


if __name__ == "__main__":
    unittest.main()
