"""``suggest`` (task L2): scoring, the single write path and the interactive menu.

Section 9 of ``spec/acpgen.spec``, offline: the weight table is the single source
of every number, the band edges are inclusive at ``0.70`` and ``0.40``, the
classification table of section 9.3 is covered case by case, the proposals come
back in the processing order of section 9.6, ``commit`` is the only writer and
never touches an ``origin: user`` entry, and the section 9.7 menu is driven by an
injected ``answers`` iterator (plan decision PD-1: no CLI option is added).

Every console block below is pinned byte for byte, and nothing here connects to a
database: the source is the committed synthetic snapshot and, for the
classification cases, a snapshot built in-process.
"""

import argparse
import contextlib
import io
import os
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

from acpgen import cli, errors, log, model, presentation, snapshot, suggest, yaml_io  # noqa: E402

METADATA_FIXTURES = TESTS_DIR / "fixtures" / "metadata"
MODEL_FIXTURES = TESTS_DIR / "fixtures" / "models"
GOLDEN = METADATA_FIXTURES / "CDC_VIEW.json"
MODEL_FIXTURE = MODEL_FIXTURES / "acp_model.yaml"

EMPTY_MODEL = """version: 1
source:
  schema: CDC_VIEW
tables:
  # The customer view comes first on purpose: a writer must never re-sort it.
  - name: CUSTOMER_V
    selected: true
    origin: suggested
    hubs: []
    links: []
    satellites: []
  - name: ORDER_LINE_V
    selected: true
    origin: suggested
    hubs: []
    links: []
    satellites: []
"""

ONE_VIEW_MODEL = """version: 1
source:
  schema: CDC_VIEW
tables:
  # One view: the menu asks exactly one question per run.
  - name: CUSTOMER_V
    selected: true
    origin: suggested
    hubs: []
    links: []
    satellites: []
"""

CUSTOMER_BLOCK = (    "CUSTOMER_V\n"
    "  hub        HUB_CUSTOMER            0.70 points of 1.35  medium\n"
    "    base table PK                    0.50\n"
    "    name matches *_NO                0.15\n"
    "    NOT NULL column                  0.05\n"
    "    alternative EMAIL                0.35\n"
    "  satellite  SAT_CUSTOMER            0.70 points of 1.35  medium\n"
    "    from HUB_CUSTOMER                0.70\n"
    "  satellite  RTS_CUSTOMER            0.70 points of 1.35  medium\n"
    "    from HUB_CUSTOMER                0.70\n"
    "  pit        PIT_CUSTOMER            0.70 points of 1.35  medium\n"
    "    HUB_CUSTOMER with 2 satellites   0.70\n"
)

ORDER_LINE_BLOCK = (
    "ORDER_LINE_V\n"
    "  link       LNK_ORDER_LINE          1.10 points of 1.35  high\n"
    "    unique index                     0.70\n"
    "    name matches *_NO                0.30\n"
    "    NOT NULL column                  0.10\n"
    "    alternative LINE_NO              0.55\n"
    "    alternative ORDER_NO             0.55\n"
    "    alternative CUSTOMER_NO          0.20\n"
    "  satellite  ESAT_ORDER_LINE         1.10 points of 1.35  high\n"
    "    from LNK_ORDER_LINE              1.10\n"
    "  satellite  MSAT_ORDER_LINE         1.10 points of 1.35  high\n"
    "    from LNK_ORDER_LINE              1.10\n"
    "  satellite  RTS_ORDER_LINE          1.10 points of 1.35  high\n"
    "    from LNK_ORDER_LINE              1.10\n"
)

PINNED_RUN = (
    CUSTOMER_BLOCK
    + ORDER_LINE_BLOCK
    + "8 proposals, 2 tables scored, 2 entries written.\n"
)


class _SentinelStdin(io.StringIO):
    """A stdin that counts reads and raises if a command touches it."""

    def __init__(self, tty):
        super().__init__("SHOULD NOT BE READ")
        self._tty = tty
        self.reads = 0

    def isatty(self):
        return self._tty

    def read(self, *args, **kwargs):
        self.reads += 1
        raise AssertionError("stdin must not be read")

    def readline(self, *args, **kwargs):
        self.reads += 1
        raise AssertionError("stdin must not be read")


def _args(**kwargs):
    values = dict(command="suggest", interactive=False, table=None, verbose=False)
    values.update(kwargs)
    return argparse.Namespace(**values)


def _column(name, data_type="VARCHAR2(10)", nullable=False, position=1):
    return snapshot.Column(
        name=name, data_type=data_type, nullable=nullable, position=position
    )


def _columns(*specs):
    found = []
    for index, item in enumerate(specs, start=1):
        name, data_type, nullable = item
        found.append(_column(name, data_type, nullable, index))
    return tuple(found)


def _constraint(name, kind, columns, ref_table=None, ref_columns=()):
    return snapshot.Constraint(
        name=name,
        kind=kind,
        columns=tuple(columns),
        ref_schema="CDC_VIEW" if ref_table else None,
        ref_table=ref_table,
        ref_columns=tuple(ref_columns),
    )


def _object(name, columns, constraints=(), indexes=(), row_count=None, kind="VIEW"):
    return snapshot.SnapshotObject(
        name=name,
        kind=kind,
        row_count=row_count,
        columns=tuple(columns),
        constraints=tuple(constraints),
        unique_indexes=tuple(indexes),
        lineage=snapshot.Lineage(
            active_table=name, base_tables=(), resolution=snapshot.RESOLUTION_TABLE
        ),
    )


def _found(*objects):
    return snapshot.Snapshot(schema="CDC_VIEW", objects=tuple(objects))


def _model(names, cdc=None):
    tables = [
        model.Table(name=name, selected=True, origin=model.ORIGIN_SUGGESTED)
        for name in names
    ]
    return model.Model(source=model.Source(schema="CDC_VIEW"), tables=tables)


def _kinds(proposals):
    return [proposal.object_kind for proposal in proposals]


def _by_table(proposals, table):
    return [proposal for proposal in proposals if proposal.table == table]


CDC_TAIL = (
    ("CDC_TS", "TIMESTAMP(6)", False),
    ("CDC_OP", "CHAR(1)", False),
)


class SuggestTestCase(unittest.TestCase):
    """A temporary workspace holding the committed snapshot, and a clean logger."""

    def setUp(self):
        self._directory = tempfile.TemporaryDirectory()
        self.root = Path(self._directory.name)
        self._cwd = Path.cwd()
        (self.root / "metadata").mkdir()
        shutil.copyfile(GOLDEN, self.root / "metadata" / "CDC_VIEW.json")

    def tearDown(self):
        log.reset()
        os.chdir(self._cwd)
        self._directory.cleanup()

    def write(self, name, text):
        path = self.root / name
        path.write_text(text, encoding="utf-8")
        return path

    def run_suggest(self, args, answers=None, stdin=None):
        out = io.StringIO()
        sentinel = stdin if stdin is not None else _SentinelStdin(tty=answers is not None)
        original = sys.stdin
        sys.stdin = sentinel
        try:
            with contextlib.redirect_stdout(out):
                code = suggest.run_suggest(
                    args,
                    workspace_root=self.root,
                    log_path=self.root / "acpgen.log",
                    answers=answers,
                )
        finally:
            sys.stdin = original
        return code, out.getvalue(), sentinel

    def run_cli(self, argv, stdin=None):
        os.chdir(self.root)
        out = io.StringIO()
        err = io.StringIO()
        sentinel = stdin if stdin is not None else _SentinelStdin(tty=False)
        original = sys.stdin
        sys.stdin = sentinel
        try:
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                code = cli.main(argv)
        finally:
            sys.stdin = original
            log.reset()
        return code, out.getvalue(), err.getvalue(), sentinel

    def document(self):
        return yaml_io.load(self.root / "acp_model.yaml")


class WeightTableTests(unittest.TestCase):
    def test_the_default_table_holds_the_numbers_of_the_spec(self):
        weights = suggest.DEFAULT_SCORE_WEIGHTS
        self.assertEqual(weights.transposed_pk, 0.50)
        self.assertEqual(weights.transposed_uk, 0.35)
        self.assertEqual(weights.name_pattern, 0.15)
        self.assertEqual(weights.not_null, 0.05)
        self.assertEqual(weights.profiling_unique, 0.30)
        self.assertEqual(weights.technical_penalty, -0.50)
        self.assertEqual(weights.link_floor, 0.40)
        self.assertEqual(weights.link_ceiling, 0.60)

    def test_the_maximum_is_the_sum_of_the_positive_weights(self):
        self.assertEqual(suggest.max_score(), 1.35)
        lighter = suggest.ScoreWeights(
            transposed_pk=0.70,
            transposed_uk=0.30,
            name_pattern=0.0,
            not_null=0.0,
            profiling_unique=0.0,
        )
        self.assertEqual(suggest.max_score(lighter), 1.00)

    def test_the_penalty_and_the_link_band_stay_out_of_the_maximum(self):
        penalty_only = suggest.ScoreWeights(
            transposed_pk=0.0,
            transposed_uk=0.0,
            name_pattern=0.0,
            not_null=0.0,
            profiling_unique=0.0,
            technical_penalty=-0.90,
            link_floor=0.10,
            link_ceiling=0.20,
        )
        self.assertEqual(suggest.max_score(penalty_only), 0.0)

    def test_the_band_edges_are_inclusive(self):
        self.assertEqual(suggest.band_for(0.70, 1.00), "high")
        self.assertEqual(suggest.band_for(0.40, 1.00), "medium")
        self.assertEqual(suggest.band_for(0.6999, 1.00), "medium")
        self.assertEqual(suggest.band_for(0.3999, 1.00), "low")
        self.assertEqual(suggest.band_for(0.0, 1.00), "low")

    def test_the_band_edges_are_inclusive_over_the_real_maximum(self):
        self.assertEqual(suggest.band_for(0.945, 1.35), "high")
        self.assertEqual(suggest.band_for(0.54, 1.35), "medium")
        self.assertEqual(suggest.band_for(0.5399, 1.35), "low")
        self.assertEqual(suggest.band_for(1.35, 1.35), "high")

    def test_the_band_delegates_to_the_presentation_helper(self):
        for value in (0.0, 0.39, 0.40, 0.55, 0.70, 1.0):
            with self.subTest(value=value):
                self.assertEqual(suggest.band_for(value, 1.0), presentation.band(value))

    def test_a_score_above_the_denominator_is_truncated_nowhere(self):
        self.assertEqual(suggest.confidence_of(0.70, 1.35), 0.52)
        self.assertEqual(suggest.confidence_of(1.35, 1.35), 1.0)

    def test_an_empty_denominator_is_refused(self):
        with self.assertRaises(errors.PresentationError):
            suggest.band_for(0.0, 0.0)


class ClassificationTests(unittest.TestCase):
    """One method per row of the section 9.3 table."""

    def test_own_business_key_with_attributes_proposes_a_hub_and_a_satellite(self):
        found = _found(
            _object(
                "CUSTOMER_V",
                _columns(
                    ("CUSTOMER_NO", "VARCHAR2(10)", False),
                    ("FIRST_NAME", "VARCHAR2(60)", True),
                    *CDC_TAIL,
                ),
                constraints=[_constraint("PK_CUSTOMER", "PK", ["CUSTOMER_NO"])],
                row_count=1200,
            )
        )
        proposals = suggest.suggest(_model(["CUSTOMER_V"]), found)
        hub = proposals[0]
        self.assertEqual(hub.object_kind, suggest.OBJECT_HUB)
        self.assertEqual(hub.classification, suggest.CLASSIFICATION_HUB)
        self.assertEqual(hub.payload["hubs"][0]["name"], "HUB_CUSTOMER")
        self.assertEqual(hub.payload["hubs"][0]["business_key"], ["CUSTOMER_NO"])
        self.assertEqual(hub.score, 0.70)
        self.assertEqual(hub.max_score, 1.35)
        self.assertEqual(hub.band, "medium")
        satellites = [
            item.payload["satellites"][0] for item in proposals if item.object_kind == "satellite"
        ]
        self.assertEqual(satellites[0]["name"], "SAT_CUSTOMER")
        self.assertEqual(satellites[0]["type"], model.SATELLITE_STANDARD)
        self.assertEqual(satellites[0]["columns"], ["FIRST_NAME"])

    def test_a_business_key_made_only_of_foreign_keys_proposes_a_link(self):
        found = _found(
            _object(
                "CUSTOMER_ADDRESS_V",
                _columns(
                    ("CUSTOMER_NO", "VARCHAR2(10)", False),
                    ("REGION", "VARCHAR2(20)", True),
                    *CDC_TAIL,
                ),
                constraints=[
                    _constraint(
                        "FK_ADDRESS_CUSTOMER",
                        "FK",
                        ["CUSTOMER_NO"],
                        ref_table="CUSTOMER",
                        ref_columns=["CUSTOMER_NO"],
                    )
                ],
                row_count=3000,
            )
        )
        proposals = suggest.suggest(_model(["CUSTOMER_ADDRESS_V"]), found)
        link = proposals[0]
        self.assertEqual(link.object_kind, suggest.OBJECT_LINK)
        self.assertEqual(link.classification, suggest.CLASSIFICATION_LINK_ONLY_FK)
        self.assertEqual(link.payload["links"][0]["name"], "LNK_CUSTOMER_ADDRESS")
        self.assertEqual(
            link.payload["links"][0]["hubs"],
            [{"hub": "HUB_CUSTOMER", "columns": ["CUSTOMER_NO"]}],
        )

    def test_a_foreign_key_inside_an_entity_view_proposes_a_link_and_effectivity(self):
        found = _found(
            _object(
                "CUSTOMER_V",
                _columns(
                    ("CUSTOMER_NO", "VARCHAR2(10)", False),
                    ("STORE_CODE", "VARCHAR2(8)", True),
                    ("FIRST_NAME", "VARCHAR2(60)", True),
                    *CDC_TAIL,
                ),
                constraints=[
                    _constraint("PK_CUSTOMER", "PK", ["CUSTOMER_NO"]),
                    _constraint(
                        "FK_CUSTOMER_STORE",
                        "FK",
                        ["STORE_CODE"],
                        ref_table="STORE",
                        ref_columns=["STORE_CODE"],
                    ),
                ],
                row_count=1200,
            )
        )
        proposals = suggest.suggest(_model(["CUSTOMER_V"]), found)
        link = proposals[0]
        self.assertEqual(link.object_kind, suggest.OBJECT_LINK)
        self.assertEqual(link.classification, suggest.CLASSIFICATION_LINK_ENTITY_FK)
        self.assertEqual(
            [item["hub"] for item in link.payload["links"][0]["hubs"]],
            ["HUB_CUSTOMER", "HUB_STORE"],
        )
        types = [
            item.payload["satellites"][0]["type"]
            for item in proposals
            if item.object_kind == "satellite"
        ]
        self.assertIn(model.SATELLITE_EFFECTIVITY, types)

    def test_a_sub_sequence_column_unique_with_the_key_proposes_a_multi_active(self):
        found = _found(
            _object(
                "SALES_LINE_V",
                _columns(
                    ("ORDER_NO", "VARCHAR2(12)", False),
                    ("LINE_NO", "NUMBER(4)", False),
                    ("AMOUNT", "NUMBER(9,2)", True),
                    *CDC_TAIL,
                ),
                indexes=[snapshot.UniqueIndex(name="UX_LINE", columns=("ORDER_NO", "LINE_NO"))],
                row_count=9000,
            )
        )
        proposals = suggest.suggest(_model(["SALES_LINE_V"]), found)
        hub = proposals[0]
        self.assertEqual(hub.object_kind, suggest.OBJECT_HUB)
        self.assertEqual(hub.classification, suggest.CLASSIFICATION_MULTI_ACTIVE)
        self.assertEqual(hub.payload["hubs"][0]["business_key"], ["ORDER_NO"])
        multi = [
            item.payload["satellites"][0]
            for item in proposals
            if item.object_kind == "satellite"
            and item.payload["satellites"][0]["type"] == model.SATELLITE_MULTI_ACTIVE
        ]
        self.assertEqual(len(multi), 1)
        self.assertEqual(multi[0]["subsequence"], ["LINE_NO"])
        self.assertEqual(multi[0]["columns"], ["AMOUNT"])

    def test_a_small_code_table_proposes_a_hub_and_a_satellite(self):
        found = _found(
            _object(
                "COUNTRY_V",
                _columns(
                    ("COUNTRY_CODE", "VARCHAR2(3)", False),
                    ("COUNTRY_NAME", "VARCHAR2(40)", True),
                    *CDC_TAIL,
                ),
                row_count=20,
            )
        )
        proposals = suggest.suggest(_model(["COUNTRY_V"]), found)
        self.assertEqual(proposals[0].classification, suggest.CLASSIFICATION_SMALL_TABLE)
        self.assertEqual(proposals[0].payload["hubs"][0]["name"], "HUB_COUNTRY")

    def test_a_view_with_cdc_deletes_proposes_a_record_tracking_satellite(self):
        found = _found(
            _object(
                "CUSTOMER_V",
                _columns(
                    ("CUSTOMER_NO", "VARCHAR2(10)", False),
                    ("FIRST_NAME", "VARCHAR2(60)", True),
                    *CDC_TAIL,
                ),
                constraints=[_constraint("PK_CUSTOMER", "PK", ["CUSTOMER_NO"])],
                row_count=1200,
            )
        )
        proposals = suggest.suggest(_model(["CUSTOMER_V"]), found)
        types = [
            item.payload["satellites"][0]["type"]
            for item in proposals
            if item.object_kind == "satellite"
        ]
        self.assertIn(model.SATELLITE_RECORD_TRACKING, types)

    def test_a_view_without_the_operation_column_proposes_no_record_tracking(self):
        found = _found(
            _object(
                "CUSTOMER_V",
                _columns(
                    ("CUSTOMER_NO", "VARCHAR2(10)", False),
                    ("FIRST_NAME", "VARCHAR2(60)", True),
                    ("CDC_TS", "TIMESTAMP(6)", False),
                ),
                constraints=[_constraint("PK_CUSTOMER", "PK", ["CUSTOMER_NO"])],
                row_count=1200,
            )
        )
        proposals = suggest.suggest(_model(["CUSTOMER_V"]), found)
        types = [
            item.payload["satellites"][0]["type"]
            for item in proposals
            if item.object_kind == "satellite"
        ]
        self.assertNotIn(model.SATELLITE_RECORD_TRACKING, types)

    def test_a_hub_with_two_satellites_proposes_a_pit(self):
        found = _found(
            _object(
                "CUSTOMER_V",
                _columns(
                    ("CUSTOMER_NO", "VARCHAR2(10)", False),
                    ("FIRST_NAME", "VARCHAR2(60)", True),
                    *CDC_TAIL,
                ),
                constraints=[_constraint("PK_CUSTOMER", "PK", ["CUSTOMER_NO"])],
                row_count=1200,
            )
        )
        proposals = suggest.suggest(_model(["CUSTOMER_V"]), found)
        pits = [item for item in proposals if item.object_kind == suggest.OBJECT_PIT]
        self.assertEqual(len(pits), 1)
        self.assertEqual(pits[0].classification, suggest.CLASSIFICATION_PIT)
        self.assertEqual(pits[0].payload["pits"][0]["name"], "PIT_CUSTOMER")
        self.assertEqual(pits[0].payload["pits"][0]["hub"], "HUB_CUSTOMER")
        self.assertEqual(
            pits[0].payload["pits"][0]["satellites"], ["SAT_CUSTOMER", "RTS_CUSTOMER"]
        )

    def test_a_hub_with_one_satellite_proposes_no_pit(self):
        found = _found(
            _object(
                "CUSTOMER_V",
                _columns(
                    ("CUSTOMER_NO", "VARCHAR2(10)", False),
                    ("FIRST_NAME", "VARCHAR2(60)", True),
                    ("CDC_TS", "TIMESTAMP(6)", False),
                ),
                constraints=[_constraint("PK_CUSTOMER", "PK", ["CUSTOMER_NO"])],
                row_count=1200,
            )
        )
        proposals = suggest.suggest(_model(["CUSTOMER_V"]), found)
        self.assertEqual(
            [item for item in proposals if item.object_kind == suggest.OBJECT_PIT], []
        )

    def test_a_column_matching_another_hub_bk_proposes_a_link_in_the_reduced_band(self):
        found = _found(
            _object(
                "CUSTOMER_V",
                _columns(
                    ("CUSTOMER_NO", "VARCHAR2(10)", False),
                    ("FIRST_NAME", "VARCHAR2(60)", True),
                    *CDC_TAIL,
                ),
                constraints=[_constraint("PK_CUSTOMER", "PK", ["CUSTOMER_NO"])],
                row_count=1200,
            ),
            _object(
                "ORDER_V",
                _columns(
                    ("ORDER_NO", "VARCHAR2(12)", False),
                    ("CUSTOMER_NO", "VARCHAR2(10)", False),
                    ("STATUS", "CHAR(1)", True),
                    *CDC_TAIL,
                ),
                constraints=[_constraint("PK_ORDER", "PK", ["ORDER_NO"])],
                row_count=5000,
            ),
        )
        proposals = suggest.suggest(_model(["CUSTOMER_V", "ORDER_V"]), found)
        link = _by_table(proposals, "ORDER_V")[0]
        self.assertEqual(link.object_kind, suggest.OBJECT_LINK)
        self.assertEqual(link.classification, suggest.CLASSIFICATION_LINK_MATCHING)
        self.assertGreaterEqual(link.score, suggest.DEFAULT_SCORE_WEIGHTS.link_floor)
        self.assertLessEqual(link.score, suggest.DEFAULT_SCORE_WEIGHTS.link_ceiling)
        self.assertEqual(link.score, 0.40)
        self.assertEqual(
            link.payload["links"][0]["hubs"][0],
            {"hub": "HUB_CUSTOMER", "columns": ["CUSTOMER_NO"]},
        )
        self.assertEqual(len(link.signals), 1)
        self.assertIn("HUB_CUSTOMER", link.signals[0][0])

    def test_a_matching_column_of_the_same_table_is_not_a_link_signal(self):
        found = _found(
            _object(
                "CUSTOMER_V",
                _columns(
                    ("CUSTOMER_NO", "VARCHAR2(10)", False),
                    ("FIRST_NAME", "VARCHAR2(60)", True),
                    *CDC_TAIL,
                ),
                constraints=[_constraint("PK_CUSTOMER", "PK", ["CUSTOMER_NO"])],
                row_count=1200,
            )
        )
        proposals = suggest.suggest(_model(["CUSTOMER_V"]), found)
        self.assertEqual(proposals[0].object_kind, suggest.OBJECT_HUB)

    def test_the_profiling_weight_stays_dormant_without_profiling_data(self):
        found = _found(
            _object(
                "COUNTRY_V",
                _columns(
                    ("COUNTRY_CODE", "VARCHAR2(3)", False),
                    ("COUNTRY_NAME", "VARCHAR2(40)", True),
                    *CDC_TAIL,
                ),
                row_count=20,
            )
        )
        plain = suggest.suggest(_model(["COUNTRY_V"]), found)[0]
        self.assertNotIn(
            suggest.LABEL_PROFILING, [label for label, _ in plain.signals]
        )
        profiled = suggest.suggest(
            _model(["COUNTRY_V"]), found, profiling={"COUNTRY_CODE": True}
        )[0]
        self.assertIn(
            suggest.LABEL_PROFILING, [label for label, _ in profiled.signals]
        )
        self.assertEqual(profiled.score, plain.score + 0.30)

    def test_a_technical_column_is_penalised_and_never_the_key(self):
        found = _found(
            _object(
                "AUDIT_V",
                _columns(
                    ("AUDIT_SEQ", "NUMBER(19)", False),
                    *CDC_TAIL,
                ),
                row_count=10,
            )
        )
        proposals = suggest.suggest(_model(["AUDIT_V"]), found)
        self.assertEqual(proposals, [])

    def test_a_view_absent_from_the_snapshot_is_a_coded_error(self):
        found = _found(
            _object(
                "COUNTRY_V",
                _columns(("COUNTRY_CODE", "VARCHAR2(3)", False)),
                row_count=20,
            )
        )
        with self.assertRaises(errors.AcpgenError) as raised:
            suggest.suggest(_model(["MISSING_V"]), found)
        self.assertEqual(raised.exception.code, "SUGGEST_TABLE_UNAVAILABLE")

    def test_selected_false_tables_are_not_scored(self):
        found = _found(
            _object(
                "COUNTRY_V",
                _columns(("COUNTRY_CODE", "VARCHAR2(3)", False)),
                row_count=20,
            )
        )
        document = model.Model(
            source=model.Source(schema="CDC_VIEW"),
            tables=[model.Table(name="COUNTRY_V", selected=False)],
        )
        self.assertEqual(suggest.suggest(document, found), [])


class ProcessingOrderTests(unittest.TestCase):
    def setUp(self):
        self.found = _found(
            _object(
                "CUSTOMER_V",
                _columns(
                    ("CUSTOMER_NO", "VARCHAR2(10)", False),
                    ("FIRST_NAME", "VARCHAR2(60)", True),
                    *CDC_TAIL,
                ),
                constraints=[_constraint("PK_CUSTOMER", "PK", ["CUSTOMER_NO"])],
                row_count=1200,
            ),
            _object(
                "ORDER_LINE_V",
                _columns(
                    ("ORDER_NO", "VARCHAR2(12)", False),
                    ("PRODUCT_CODE", "VARCHAR2(20)", False),
                    ("QUANTITY", "NUMBER(9,2)", True),
                    *CDC_TAIL,
                ),
                constraints=[
                    _constraint(
                        "FK_LINE_PRODUCT",
                        "FK",
                        ["PRODUCT_CODE"],
                        ref_table="PRODUCT",
                        ref_columns=["PRODUCT_CODE"],
                    )
                ],
                row_count=9000,
            ),
        )

    def test_hubs_and_links_come_before_satellites_and_pit_last(self):
        proposals = suggest.suggest(
            _model(["CUSTOMER_V", "ORDER_LINE_V"]), self.found
        )
        kinds = _kinds(proposals)
        first_satellite = kinds.index(suggest.OBJECT_SATELLITE)
        first_pit = kinds.index(suggest.OBJECT_PIT)
        self.assertEqual(kinds[:first_satellite], [suggest.OBJECT_HUB, suggest.OBJECT_LINK])
        self.assertEqual(
            [kind for kind in kinds[first_satellite:first_pit]], [suggest.OBJECT_SATELLITE] * (first_pit - first_satellite)
        )
        self.assertEqual(kinds[first_pit:], [suggest.OBJECT_PIT])

    def test_two_runs_are_identical(self):
        first = suggest.suggest(_model(["CUSTOMER_V", "ORDER_LINE_V"]), self.found)
        second = suggest.suggest(_model(["CUSTOMER_V", "ORDER_LINE_V"]), self.found)
        self.assertEqual(
            [item.to_mapping() for item in first],
            [item.to_mapping() for item in second],
        )

    def test_the_order_follows_the_document_and_not_a_dictionary(self):
        forward = suggest.suggest(_model(["CUSTOMER_V", "ORDER_LINE_V"]), self.found)
        backward = suggest.suggest(_model(["ORDER_LINE_V", "CUSTOMER_V"]), self.found)
        self.assertEqual(
            [item.table for item in forward if item.object_kind == "hub"],
            ["CUSTOMER_V"],
        )
        self.assertEqual(
            [item.table for item in backward if item.object_kind == "link"],
            ["ORDER_LINE_V"],
        )
        self.assertEqual(
            [item.table for item in forward if item.object_kind == "satellite"][0],
            "CUSTOMER_V",
        )
        self.assertEqual(
            [item.table for item in backward if item.object_kind == "satellite"][0],
            "ORDER_LINE_V",
        )

    def test_every_signal_sum_equals_the_score(self):
        for proposal in suggest.suggest(
            _model(["CUSTOMER_V", "ORDER_LINE_V"]), self.found
        ):
            with self.subTest(name=proposal.object_name()):
                total = round(sum(weight for _, weight in proposal.signals), 6)
                self.assertEqual(total, proposal.score)


class WritePathTests(SuggestTestCase):
    def test_a_full_run_leaves_an_origin_user_model_byte_identical(self):
        shutil.copyfile(MODEL_FIXTURE, self.root / "acp_model.yaml")
        before = (self.root / "acp_model.yaml").read_bytes()
        code, out, sentinel = self.run_suggest(_args())
        self.assertEqual(code, 0)
        self.assertEqual(sentinel.reads, 0)
        self.assertIn("0 entries written.", out)
        self.assertEqual(before, (self.root / "acp_model.yaml").read_bytes())

    def test_the_cli_run_also_leaves_the_user_model_untouched(self):
        shutil.copyfile(MODEL_FIXTURE, self.root / "acp_model.yaml")
        before = (self.root / "acp_model.yaml").read_bytes()
        code, out, err, _ = self.run_cli(["suggest"])
        self.assertEqual((code, err), (0, ""))
        self.assertEqual(before, (self.root / "acp_model.yaml").read_bytes())

    def test_commit_refuses_an_origin_user_entry(self):
        shutil.copyfile(MODEL_FIXTURE, self.root / "acp_model.yaml")
        before = (self.root / "acp_model.yaml").read_bytes()
        decision = suggest.Decision(
            action=suggest.ACCEPT,
            table="CUSTOMER_V",
            path=self.root / "acp_model.yaml",
            hubs=({"name": "HUB_OTHER", "business_key": ["OTHER_NO"]},),
        )
        with self.assertRaises(errors.AcpgenError) as raised:
            suggest.commit(decision)
        self.assertEqual(raised.exception.code, "SUGGEST_ORIGIN_PROTECTED")
        self.assertEqual(before, (self.root / "acp_model.yaml").read_bytes())

    def test_commit_writes_an_empty_entry_and_keeps_the_file_shape(self):
        self.write("acp_model.yaml", EMPTY_MODEL)
        decision = suggest.Decision(
            action=suggest.ACCEPT,
            table="CUSTOMER_V",
            path=self.root / "acp_model.yaml",
            confidence=0.52,
            hubs=({"name": "HUB_CUSTOMER", "business_key": ["CUSTOMER_NO"]},),
            satellites=(
                {
                    "name": "SAT_CUSTOMER",
                    "parent": "HUB_CUSTOMER",
                    "type": "standard",
                    "subsequence": [],
                    "columns": ["FIRST_NAME"],
                },
            ),
        )
        suggest.commit(decision)
        text = (self.root / "acp_model.yaml").read_text(encoding="utf-8")
        self.assertIn(
            "# The customer view comes first on purpose: a writer must never re-sort it.",
            text,
        )
        self.assertLess(text.index("- name: CUSTOMER_V"), text.index("- name: ORDER_LINE_V"))
        entry = self.document()["tables"][0]
        self.assertEqual(entry["name"], "CUSTOMER_V")
        self.assertEqual(entry["origin"], "suggested")
        self.assertEqual(entry["confidence"], 0.52)
        self.assertEqual(entry["hubs"][0]["business_key"], ["CUSTOMER_NO"])
        self.assertEqual(entry["satellites"][0]["name"], "SAT_CUSTOMER")
        self.assertEqual(self.document()["tables"][1]["satellites"], [])

    def test_commit_upserts_a_pit_in_place(self):
        self.write("acp_model.yaml", EMPTY_MODEL)
        first = suggest.Decision(
            action=suggest.ACCEPT,
            table="CUSTOMER_V",
            path=self.root / "acp_model.yaml",
            pits=({"name": "PIT_CUSTOMER", "hub": "HUB_CUSTOMER", "satellites": ["A"]},),
        )
        second = suggest.Decision(
            action=suggest.ACCEPT,
            table="CUSTOMER_V",
            path=self.root / "acp_model.yaml",
            pits=({"name": "PIT_CUSTOMER", "hub": "HUB_CUSTOMER", "satellites": ["B"]},),
        )
        suggest.commit(first)
        suggest.commit(second)
        pits = self.document()["pits"]
        self.assertEqual(len(pits), 1)
        self.assertEqual(pits[0]["satellites"], ["B"])

    def test_commit_creates_a_missing_entry_after_the_existing_ones(self):
        self.write("acp_model.yaml", EMPTY_MODEL)
        decision = suggest.Decision(
            action=suggest.ACCEPT,
            table="PRODUCT",
            path=self.root / "acp_model.yaml",
            hubs=({"name": "HUB_PRODUCT", "business_key": ["PRODUCT_CODE"]},),
        )
        suggest.commit(decision)
        names = [entry["name"] for entry in self.document()["tables"]]
        self.assertEqual(names, ["CUSTOMER_V", "ORDER_LINE_V", "PRODUCT"])

    def test_commit_refuses_a_document_the_model_rejects(self):
        self.write("acp_model.yaml", EMPTY_MODEL)
        before = (self.root / "acp_model.yaml").read_bytes()
        decision = suggest.Decision(
            action=suggest.ACCEPT,
            table="CUSTOMER_V",
            path=self.root / "acp_model.yaml",
            hubs=({"name": "HUB_CUSTOMER", "business_key": ["CUSTOMER_NO"]},),
            satellites=(
                {
                    "name": "SAT_CUSTOMER",
                    "parent": "HUB_UNKNOWN",
                    "type": "standard",
                    "columns": [],
                },
            ),
        )
        with self.assertRaises(errors.ModelError):
            suggest.commit(decision)
        self.assertEqual(before, (self.root / "acp_model.yaml").read_bytes())

    def test_commit_refuses_an_action_that_writes_nothing(self):
        self.write("acp_model.yaml", EMPTY_MODEL)
        decision = suggest.Decision(
            action=suggest.SKIP, table="CUSTOMER_V", path=self.root / "acp_model.yaml"
        )
        with self.assertRaises(errors.UsageError):
            suggest.commit(decision)

    def test_commit_needs_a_model_file(self):
        with self.assertRaises(errors.UsageError):
            suggest.commit(suggest.Decision(action=suggest.ACCEPT, table="CUSTOMER_V"))

    def test_the_write_leaves_no_temporary_file_behind(self):
        self.write("acp_model.yaml", EMPTY_MODEL)
        decision = suggest.Decision(
            action=suggest.ACCEPT,
            table="CUSTOMER_V",
            path=self.root / "acp_model.yaml",
            hubs=({"name": "HUB_CUSTOMER", "business_key": ["CUSTOMER_NO"]},),
        )
        suggest.commit(decision)
        self.assertEqual(
            sorted(path.name for path in self.root.glob("acp_model.yaml.*")), []
        )

    def test_a_second_run_of_the_cli_rewrites_nothing(self):
        self.write("acp_model.yaml", EMPTY_MODEL)
        code, out, _, _ = self.run_cli(["suggest"])
        self.assertEqual(code, 0)
        self.assertIn("2 entries written.", out)
        before = (self.root / "acp_model.yaml").read_bytes()
        code, out, _, _ = self.run_cli(["suggest"])
        self.assertEqual(code, 0)
        self.assertIn("0 entries written.", out)
        self.assertEqual(before, (self.root / "acp_model.yaml").read_bytes())

    def test_the_written_entry_matches_the_proposal(self):
        self.write("acp_model.yaml", EMPTY_MODEL)
        self.run_cli(["suggest"])
        entry = self.document()["tables"][0]
        self.assertEqual(entry["hubs"], [{"name": "HUB_CUSTOMER", "business_key": ["CUSTOMER_NO"]}])
        self.assertEqual(
            [item["name"] for item in entry["satellites"]],
            ["SAT_CUSTOMER", "RTS_CUSTOMER"],
        )
        self.assertEqual(
            [item["type"] for item in entry["satellites"]],
            ["standard", "record_tracking"],
        )
        self.assertEqual(entry["origin"], "suggested")
        self.assertEqual(self.document()["pits"][0]["name"], "PIT_CUSTOMER")


class MenuTests(SuggestTestCase):
    def setUp(self):
        super().setUp()
        self.write("acp_model.yaml", ONE_VIEW_MODEL)

    def drive(self, answers):
        code, out, sentinel = self.run_suggest(
            _args(interactive=True), answers=iter(answers)
        )
        self.assertEqual(sentinel.reads, 0)
        return code, out

    def test_accept_writes_the_entry_immediately(self):
        code, out = self.drive(["1"])
        self.assertEqual(code, 0)
        self.assertIn(suggest.ACCEPTED_LINE, out)
        self.assertTrue(out.rstrip().endswith("postponed."))
        entry = self.document()["tables"][0]
        self.assertEqual(entry["hubs"][0]["name"], "HUB_CUSTOMER")
        self.assertEqual(entry["origin"], "suggested")
        self.assertIn("1 entry written", out)

    def test_edit_bk_replaces_the_business_key_and_sets_origin_user(self):
        code, out = self.drive(["2", "CUSTOMER_ID, EMAIL"])
        self.assertEqual(code, 0)
        self.assertIn(suggest.BK_PROMPT, out)
        self.assertIn(suggest.EDIT_LINE, out)
        entry = self.document()["tables"][0]
        self.assertEqual(entry["hubs"][0]["business_key"], ["CUSTOMER_ID", "EMAIL"])
        self.assertEqual(entry["origin"], "user")

    def test_edit_classification_changes_the_satellite_type(self):
        code, out = self.drive(["3", "multi_active"])
        self.assertEqual(code, 0)
        self.assertIn(suggest.CLASSIFICATION_PROMPT, out)
        entry = self.document()["tables"][0]
        self.assertEqual([item["type"] for item in entry["satellites"]], ["multi_active"])
        self.assertEqual(entry["origin"], "user")

    def test_edit_classification_accepts_none(self):
        code, _ = self.drive(["3", "none"])
        self.assertEqual(code, 0)
        self.assertEqual(self.document()["tables"][0]["satellites"], [])

    def test_edit_satellites_replaces_the_attribute_list(self):
        code, out = self.drive(["4", "FIRST_NAME, EMAIL"])
        self.assertEqual(code, 0)
        self.assertIn(suggest.SATELLITES_PROMPT, out)
        entry = self.document()["tables"][0]
        self.assertEqual(entry["satellites"][0]["columns"], ["FIRST_NAME", "EMAIL"])
        self.assertEqual(entry["origin"], "user")

    def test_skip_writes_nothing(self):
        before = (self.root / "acp_model.yaml").read_bytes()
        code, out = self.drive(["5"])
        self.assertEqual(code, 0)
        self.assertIn(suggest.SKIPPED_LINE, out)
        self.assertEqual(before, (self.root / "acp_model.yaml").read_bytes())
        self.assertIn("0 entries written, 1 skipped, 0 postponed.", out)

    def test_postpone_asks_once_more_and_then_writes(self):
        code, out = self.drive(["6", "1"])
        self.assertEqual(code, 0)
        self.assertEqual(out.count(suggest.POSTPONED_LINE), 1)
        self.assertEqual(out.count("CUSTOMER_V\n"), 2)
        self.assertIn("1 entry written, 0 skipped, 0 postponed.", out)

    def test_a_second_postpone_drops_the_view(self):
        code, out = self.drive(["6", "6"])
        self.assertEqual(code, 0)
        self.assertEqual(out.count(suggest.POSTPONED_LINE), 2)
        self.assertIn("0 entries written, 0 skipped, 1 postponed.", out)
        self.assertEqual(self.document()["tables"][0]["satellites"], [])

    def test_an_exhausted_answer_source_postpones(self):
        code, out = self.drive([])
        self.assertEqual(code, 0)
        self.assertIn("1 postponed.", out)

    def test_an_invalid_choice_is_reported_and_asked_again(self):
        code, out = self.drive(["9", "1"])
        self.assertEqual(code, 0)
        self.assertIn(suggest.INVALID_CHOICE, out)
        self.assertIn(suggest.ACCEPTED_LINE, out)

    def test_a_word_answer_is_accepted(self):
        code, out = self.drive(["skip view"])
        self.assertEqual(code, 0)
        self.assertIn(suggest.SKIPPED_LINE, out)

    def test_a_protected_view_is_reported_and_never_asked(self):
        shutil.copyfile(MODEL_FIXTURE, self.root / "acp_model.yaml")
        code, out = self.drive(["1"])
        self.assertEqual(code, 0)
        self.assertIn(suggest.PROTECTED_LINE, out)
        self.assertNotIn(suggest.CHOICE_PROMPT, out)
        self.assertIn("0 entries written", out)

    def test_the_menu_lines_are_pinned(self):
        _, out = self.drive(["5"])
        for line in suggest.MENU_LINES:
            self.assertIn(line + "\n", out)
        self.assertIn(suggest.CHOICE_PROMPT + "\n", out)


class RunSuggestTests(SuggestTestCase):
    def test_the_pinned_block_and_summary(self):
        self.write("acp_model.yaml", EMPTY_MODEL)
        code, out, sentinel = self.run_suggest(_args())
        self.assertEqual(code, 0)
        self.assertEqual(sentinel.reads, 0)
        self.assertEqual(out, PINNED_RUN)

    def test_the_summary_is_the_only_last_line(self):
        self.write("acp_model.yaml", EMPTY_MODEL)
        _, out, _ = self.run_suggest(_args())
        lines = out.splitlines()
        self.assertTrue(lines[-1].endswith("2 entries written."))
        self.assertEqual(
            [line for line in lines if "entries written" in line], [lines[-1]]
        )

    def test_no_line_is_longer_than_eighty_columns_or_non_ascii(self):
        self.write("acp_model.yaml", EMPTY_MODEL)
        _, out, _ = self.run_suggest(_args())
        for line in out.splitlines():
            with self.subTest(line=line):
                self.assertLessEqual(len(line), 80)
                self.assertEqual(line, line.encode("ascii", "ignore").decode("ascii"))

    def test_the_table_option_narrows_the_report(self):
        self.write("acp_model.yaml", EMPTY_MODEL)
        code, out, _ = self.run_suggest(_args(table=["order_line_v"]))
        self.assertEqual(code, 0)
        self.assertEqual(out, ORDER_LINE_BLOCK + "4 proposals, 1 table scored, 1 entry written.\n")
        self.assertEqual(self.document()["tables"][0]["satellites"], [])

    def test_an_unknown_table_is_a_usage_error(self):
        self.write("acp_model.yaml", EMPTY_MODEL)
        code, out, err, _ = self.run_cli(["suggest", "--table", "NOPE_V"])
        self.assertEqual(code, 2)
        self.assertEqual(out, "")
        self.assertEqual(
            err, "Error: NOPE_V is not a selected table of acp_model.yaml\n"
        )

    def test_no_selected_table_prints_the_empty_state(self):
        self.write(
            "acp_model.yaml",
            "version: 1\nsource:\n  schema: CDC_VIEW\ntables:\n"
            "  - name: CUSTOMER_V\n    selected: false\n",
        )
        code, out, _ = self.run_suggest(_args())
        self.assertEqual(code, 0)
        self.assertEqual(
            out,
            "No selected table.\n"
            "0 proposal, 0 table scored, 0 entry written, 0 skipped, 0 postponed.\n",
        )

    def test_a_missing_model_is_reported(self):
        code, out, err, _ = self.run_cli(["suggest"])
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertEqual(
            err, "Error: acp_model.yaml is missing; run acpgen select first\n"
        )

    def test_a_missing_snapshot_is_reported(self):
        self.write("acp_model.yaml", EMPTY_MODEL)
        (self.root / "metadata" / "CDC_VIEW.json").unlink()
        code, _, err, _ = self.run_cli(["suggest"])
        self.assertEqual(code, 1)
        self.assertIn("Error: ", err)

    def test_interactive_without_a_terminal_reads_zero_bytes(self):
        self.write("acp_model.yaml", EMPTY_MODEL)
        sentinel = _SentinelStdin(tty=False)
        code, out, err, used = self.run_cli(["suggest", "--interactive"], stdin=sentinel)
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertEqual(
            err, "Error: this command needs a terminal; run it without --interactive\n"
        )
        self.assertEqual(used.reads, 0)
        self.assertEqual(
            (self.root / "acp_model.yaml").read_text(encoding="utf-8"), EMPTY_MODEL
        )

    def test_the_refusal_is_coded_in_process(self):
        self.write("acp_model.yaml", EMPTY_MODEL)
        with self.assertRaises(errors.InteractiveError) as raised:
            suggest.run_suggest(
                _args(interactive=True),
                workspace_root=self.root,
                log_path=self.root / "acpgen.log",
            )
        self.assertEqual(raised.exception.code, "INTERACTIVE_TTY_REQUIRED")
        self.assertEqual(raised.exception.exit_code, 1)

    def test_the_frozen_parser_has_no_scripted_input_option(self):
        parser = cli.build_parser()
        for action in parser._subparsers._group_actions:
            for name, subparser in action.choices.items():
                if name != "suggest":
                    continue
                options = {
                    option
                    for item in subparser._actions
                    for option in item.option_strings
                }
                self.assertEqual(options, {"-h", "--help", "--verbose", "--no-verbose",
                                           "--interactive", "--table"})
        code, _, err, _ = self.run_cli(["suggest", "--answers", "a.txt"])
        self.assertEqual(code, 2)
        self.assertIn("unrecognized arguments: --answers", err)

    def test_two_identical_workspaces_produce_identical_output_and_files(self):
        self.write("acp_model.yaml", EMPTY_MODEL)
        first_code, first_out, _, _ = self.run_cli(["suggest"])
        first = (self.root / "acp_model.yaml").read_bytes()
        original = self.root
        other = Path(tempfile.mkdtemp())
        try:
            (other / "metadata").mkdir()
            shutil.copyfile(GOLDEN, other / "metadata" / "CDC_VIEW.json")
            (other / "acp_model.yaml").write_text(EMPTY_MODEL, encoding="utf-8")
            self.root = other
            second_code, second_out, _, _ = self.run_cli(["suggest"])
            second = (other / "acp_model.yaml").read_bytes()
        finally:
            shutil.rmtree(other, ignore_errors=True)
            self.root = original
        self.assertEqual((first_code, first_out), (second_code, second_out))
        self.assertEqual(first, second)


class PreservationTests(SuggestTestCase):
    def test_a_hand_edited_comment_and_order_survive_a_suggest_write(self):
        self.write(
            "acp_model.yaml",
            "version: 1\n"
            "source:\n"
            "  schema: CDC_VIEW\n"
            "  record_source_pattern: \"CDC_VIEW.{table}\"   # kept\n"
            "tables:\n"
            "  # ORDER_LINE_V is first on purpose.\n"
            "  - name: ORDER_LINE_V\n"
            "    selected: true\n"
            "    origin: suggested        # a hand edit keeps this comment\n"
            "    hubs: []\n"
            "    links: []\n"
            "    satellites: []\n"
            "  - name: CUSTOMER_V\n"
            "    selected: true\n"
            "    origin: suggested\n"
            "    hubs: []\n"
            "    links: []\n"
            "    satellites: []\n",
        )
        code, _, _, _ = self.run_cli(["suggest"])
        self.assertEqual(code, 0)
        text = (self.root / "acp_model.yaml").read_text(encoding="utf-8")
        self.assertIn('record_source_pattern: "CDC_VIEW.{table}"   # kept', text)
        self.assertIn("  # ORDER_LINE_V is first on purpose.", text)
        self.assertIn("# a hand edit keeps this comment", text)
        self.assertLess(text.index("- name: ORDER_LINE_V"), text.index("- name: CUSTOMER_V"))
        self.assertEqual(
            [entry["name"] for entry in self.document()["tables"]],
            ["ORDER_LINE_V", "CUSTOMER_V"],
        )
        self.assertEqual(
            [entry["origin"] for entry in self.document()["tables"]],
            ["suggested", "suggested"],
        )


if __name__ == "__main__":
    unittest.main()
