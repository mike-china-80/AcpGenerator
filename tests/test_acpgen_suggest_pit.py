"""The PIT and Bridge proposals of `suggest` (Part B 9.3, 9.6; task L6).

The PIT proposal ("Hub with >= 2 satellites -> PIT proposed") landed with task
L2; this module covers it again next to the Bridge proposal this task adds
("Frequently traversed link chain (>= 2 consecutive links) -> Bridge proposed,
low score, disabled by default") and pins the score block of one model as a
golden run:

- a golden run: the whole block of the committed Business Vault model is
  byte-for-byte `tests/fixtures/golden/bv/suggest.txt`, two runs are identical
  and every line keeps two decimals, the `points of max` denominator and the
  `high`/`medium`/`low` band word (section 5.2 item 10);
- the PIT is proposed for a hub with two satellites and not for one satellite;
- the Bridge is proposed for a chain of two consecutive links, carries the
  weaker link's score capped at 39 % of the maximum (so the band is `low` by
  construction), is named `BRG_<connector entity>` and names the chain's hubs
  and links in order;
- no chain (one link, or two links that share no hub) proposes no Bridge;
- the processing order of section 9.6 is hubs, links, satellites, then PIT and
  Bridge;
- **disabled by default**: a full `suggest` run writes no `bridges:` block into
  `acp_model.yaml`, `ViewPlan.bodies()` carries no bridge, and a hand-authored
  Bridge stays untouched.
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

from acpgen import log, model, presentation, snapshot, suggest, yaml_io  # noqa: E402

BV = TESTS_DIR / "fixtures" / "golden" / "bv"
BV_MODEL = BV / "acp_model.yaml"
BV_METADATA = BV / "metadata" / "CDC_VIEW.json"
BLOCK_GOLDEN = BV / "suggest.txt"
COMMITTED_MODEL = TESTS_DIR / "fixtures" / "models" / "acp_model.yaml"
COMMITTED_METADATA = TESTS_DIR / "fixtures" / "metadata" / "CDC_VIEW.json"

MAXIMUM = 1.35


def _model(tables, pits=(), bridges=()):
    """Return a :class:`acpgen.model.Model` holding ``tables`` selected."""

    return model.Model.from_mapping(
        {
            "version": 1,
            "source": {"schema": "CDC_VIEW"},
            "target": {"rdv_schema": "RDV", "bv_schema": "BV"},
            "tables": [
                {"name": name, "selected": True, "origin": "suggested"}
                for name in tables
            ],
            "pits": list(pits),
            "bridges": list(bridges),
        }
    )


class BlockTests(unittest.TestCase):
    """The golden run of the committed Business Vault model."""

    def setUp(self):
        self.current = model.load_model(BV_MODEL)
        self.found = snapshot.Snapshot.load(BV_METADATA)
        self.proposals = suggest.suggest(self.current, self.found)

    def test_the_score_block_is_the_committed_golden(self):
        block = suggest.block_lines(self.proposals)
        self.assertEqual(
            "\n".join(block) + "\n", BLOCK_GOLDEN.read_text(encoding="ascii")
        )

    def test_two_runs_print_the_same_block(self):
        again = suggest.suggest(model.load_model(BV_MODEL), self.found)
        self.assertEqual(suggest.block_lines(again), suggest.block_lines(self.proposals))
        self.assertEqual(
            [item.to_mapping() for item in again],
            [item.to_mapping() for item in self.proposals],
        )

    def test_every_line_is_narrow_and_plain_ascii(self):
        for line in suggest.block_lines(self.proposals):
            with self.subTest(line=line[:40]):
                self.assertLessEqual(len(line), presentation.MAX_LINE)
                self.assertEqual(line, line.encode("ascii", "ignore").decode())

    def test_every_proposal_prints_two_decimals_the_denominator_and_the_band(self):
        for proposal in self.proposals:
            with self.subTest(name=proposal.object_name()):
                line = suggest.proposal_line(proposal)
                self.assertIn(
                    presentation.score(proposal.score, proposal.max_score), line
                )
                self.assertIn(
                    f"  {proposal.score:.2f} points of"
                    f" {proposal.max_score:.2f}  {proposal.band}",
                    line,
                )

    def test_the_processing_order_is_hubs_links_satellites_pit_bridge(self):
        ranks = [suggest.PHASE_RANK[item.object_kind] for item in self.proposals]
        self.assertEqual(ranks, sorted(ranks))
        kinds = [item.object_kind for item in self.proposals]
        self.assertEqual(kinds[-2:], [suggest.OBJECT_PIT, suggest.OBJECT_BRIDGE])
        self.assertEqual(suggest.PHASE_RANK[suggest.OBJECT_BRIDGE], 4)


class PitTests(unittest.TestCase):
    """The PIT proposal of section 9.3, unchanged by this task."""

    def setUp(self):
        self.current = model.load_model(BV_MODEL)
        self.found = snapshot.Snapshot.load(BV_METADATA)

    def pivot(self):
        return [
            item
            for item in suggest.suggest(self.current, self.found)
            if item.object_kind == suggest.OBJECT_PIT
        ]

    def test_a_hub_with_two_satellites_proposes_one_pit(self):
        found = self.pivot()
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0].classification, suggest.CLASSIFICATION_PIT)
        self.assertEqual(found[0].payload["pits"][0]["name"], "PIT_CUSTOMER")
        self.assertEqual(found[0].payload["pits"][0]["hub"], "HUB_CUSTOMER")
        self.assertEqual(len(found[0].payload["pits"][0]["satellites"]), 2)

    def test_the_pit_inherits_the_confidence_of_its_hub(self):
        found = self.pivot()[0]
        self.assertEqual(found.max_score, MAXIMUM)
        self.assertEqual(found.score, 0.70)
        self.assertEqual(found.band, "medium")
        self.assertEqual(found.signals[0][0], "HUB_CUSTOMER with 2 satellites")

    def test_a_hub_with_one_satellite_proposes_no_pit(self):
        current = model.load_model(COMMITTED_MODEL)
        inner = snapshot.Snapshot.load(COMMITTED_METADATA)
        table = inner.find("CUSTOMER_V")
        trimmed = snapshot.SnapshotObject(
            name=table.name,
            kind=table.kind,
            comment=table.comment,
            row_count=table.row_count,
            columns=tuple(
                column for column in table.columns if column.name != "CDC_OP"
            ),
            constraints=table.constraints,
            unique_indexes=table.unique_indexes,
            lineage=table.lineage,
        )
        document = snapshot.Snapshot(
            schema=inner.schema,
            objects=tuple(
                trimmed if item.name == table.name else item for item in inner.objects
            ),
        )
        proposals = suggest.suggest(current, document)
        self.assertEqual(
            [
                item
                for item in proposals
                if item.object_kind == suggest.OBJECT_PIT
            ],
            [],
        )


class BridgeTests(unittest.TestCase):
    """The Bridge proposal of section 9.3, last row."""

    def setUp(self):
        self.current = model.load_model(BV_MODEL)
        self.found = snapshot.Snapshot.load(BV_METADATA)

    def bridges(self, current=None, found=None):
        proposals = suggest.suggest(current or self.current, found or self.found)
        return [
            item for item in proposals if item.object_kind == suggest.OBJECT_BRIDGE
        ]

    def test_two_consecutive_links_propose_one_bridge(self):
        found = self.bridges()
        self.assertEqual(len(found), 1)
        bridge = found[0].payload["bridges"][0]
        self.assertEqual(bridge["name"], "BRG_PRODUCT")
        self.assertEqual(bridge["hubs"], ["HUB_CUSTOMER", "HUB_PRODUCT", "HUB_SUPPLIER"])
        self.assertEqual(
            bridge["links"], ["LNK_ORDER_LINE", "LNK_ORDER_PRODUCT"]
        )
        self.assertEqual(bridge["snapshot"], "daily")

    def test_the_bridge_is_proposed_at_the_low_band_of_the_specification(self):
        found = self.bridges()[0]
        self.assertEqual(found.classification, suggest.CLASSIFICATION_BRIDGE)
        self.assertEqual(found.band, "low")
        self.assertEqual(found.max_score, MAXIMUM)
        self.assertEqual(found.score, 0.52)
        self.assertLess(
            suggest._fraction(found.score, found.max_score),
            presentation.BAND_MEDIUM,
        )
        line = suggest.proposal_line(found)
        self.assertIn("0.52 points of 1.35", line)
        self.assertTrue(line.endswith("low"))

    def test_the_cap_keeps_the_band_low_for_any_positive_maximum(self):
        for maximum in (0.05, 0.5, 1.0, 1.35, 2.7):
            with self.subTest(maximum=maximum):
                chain = {
                    "links": [
                        ("A", ["H1", "H2"], suggest.Proposal(
                            table="T", object_kind=suggest.OBJECT_LINK,
                            classification="x", score=maximum, max_score=maximum,
                            band="low",
                        )),
                        ("B", ["H2", "H3"], suggest.Proposal(
                            table="T", object_kind=suggest.OBJECT_LINK,
                            classification="x", score=maximum, max_score=maximum,
                            band="low",
                        )),
                    ],
                    "hubs": ["H1", "H2", "H3"],
                }
                score = suggest._bridge_score(chain, maximum)
                self.assertLess(
                    suggest._fraction(score, maximum),
                    suggest.presentation.BAND_MEDIUM,
                )

    def test_the_bridge_takes_the_weaker_link_when_it_is_already_low(self):
        chain = {
            "links": [
                ("A", ["H1", "H2"], suggest.Proposal(
                    table="T", object_kind=suggest.OBJECT_LINK,
                    classification="x", score=0.20, max_score=MAXIMUM,
                    band="low",
                )),
                ("B", ["H2", "H3"], suggest.Proposal(
                    table="T", object_kind=suggest.OBJECT_LINK,
                    classification="x", score=1.10, max_score=MAXIMUM,
                    band="high",
                )),
            ],
            "hubs": ["H1", "H2", "H3"],
        }
        self.assertEqual(suggest._bridge_score(chain, MAXIMUM), 0.20)

    def test_the_bridge_is_named_after_the_connector_hub(self):
        bridge = self.bridges()[0].payload["bridges"][0]
        self.assertEqual(bridge["name"], "BRG_PRODUCT")
        self.assertEqual(
            suggest._bridge_name(suggest._object_prefixes(self.current.conventions),
                                 "HUB_PRODUCT"),
            "BRG_PRODUCT",
        )

    def test_one_link_alone_proposes_no_bridge(self):
        current = model.load_model(COMMITTED_MODEL)
        found = snapshot.Snapshot.load(COMMITTED_METADATA)
        self.assertEqual(self.bridges(current, found), [])

    def test_two_links_without_a_shared_hub_propose_no_bridge(self):
        proposals = [
            suggest.Proposal(
                table="A_V",
                object_kind=suggest.OBJECT_LINK,
                classification=suggest.CLASSIFICATION_LINK_ONLY_FK,
                score=0.70,
                max_score=MAXIMUM,
                band="medium",
                payload={
                    "links": [
                        {
                            "name": "LNK_A",
                            "hubs": [
                                {"hub": "HUB_ONE", "columns": ["ONE_NO"]},
                                {"hub": "HUB_TWO", "columns": ["TWO_NO"]},
                            ],
                        }
                    ]
                },
            ),
            suggest.Proposal(
                table="B_V",
                object_kind=suggest.OBJECT_LINK,
                classification=suggest.CLASSIFICATION_LINK_ONLY_FK,
                score=0.70,
                max_score=MAXIMUM,
                band="medium",
                payload={
                    "links": [
                        {
                            "name": "LNK_B",
                            "hubs": [
                                {"hub": "HUB_THREE", "columns": ["THREE_NO"]},
                                {"hub": "HUB_FOUR", "columns": ["FOUR_NO"]},
                            ],
                        }
                    ]
                },
            ),
        ]
        context = suggest._Context(
            weights=suggest.DEFAULT_SCORE_WEIGHTS,
            maximum=MAXIMUM,
            cdc=self.current.cdc,
            cdc_names=suggest.cdc_columns(self.current.cdc),
            prefixes=suggest._object_prefixes(self.current.conventions),
            profiling=None,
            hub_index={},
        )
        self.assertEqual(suggest._bridge_proposals(context, proposals), [])

    def test_three_consecutive_links_form_one_chain(self):
        proposals = []
        for index, hubs in enumerate(
            (("HUB_A", "HUB_B"), ("HUB_B", "HUB_C"), ("HUB_C", "HUB_D"))
        ):
            proposals.append(
                suggest.Proposal(
                    table=f"T{index}_V",
                    object_kind=suggest.OBJECT_LINK,
                    classification=suggest.CLASSIFICATION_LINK_ONLY_FK,
                    score=0.70,
                    max_score=MAXIMUM,
                    band="medium",
                    payload={
                        "links": [
                            {
                                "name": f"LNK_{index}",
                                "hubs": [
                                    {"hub": hubs[0], "columns": ["A_NO"]},
                                    {"hub": hubs[1], "columns": ["B_NO"]},
                                ],
                            }
                        ]
                    },
                )
            )
        context = suggest._Context(
            weights=suggest.DEFAULT_SCORE_WEIGHTS,
            maximum=MAXIMUM,
            cdc=self.current.cdc,
            cdc_names=suggest.cdc_columns(self.current.cdc),
            prefixes=suggest._object_prefixes(self.current.conventions),
            profiling=None,
            hub_index={},
        )
        found = suggest._bridge_proposals(context, proposals)
        self.assertEqual(len(found), 1)
        bridge = found[0].payload["bridges"][0]
        self.assertEqual(bridge["links"], ["LNK_0", "LNK_1", "LNK_2"])
        self.assertEqual(
            bridge["hubs"], ["HUB_A", "HUB_B", "HUB_C", "HUB_D"]
        )
        self.assertEqual(found[0].signals[0][0], "chain of 3 links")


class DisabledByDefaultTests(unittest.TestCase):
    """A suggestion never writes a Bridge: `bridges:` stays hand-authored."""

    def setUp(self):
        self._directory = tempfile.TemporaryDirectory()
        self.root = Path(self._directory.name)
        self._cwd = Path.cwd()
        (self.root / "metadata").mkdir()
        shutil.copyfile(BV_METADATA, self.root / "metadata" / "CDC_VIEW.json")
        shutil.copyfile(BV_MODEL, self.root / "acp_model.yaml")

    def tearDown(self):
        log.reset()
        os.chdir(self._cwd)
        self._directory.cleanup()

    def run_suggest(self):
        stream = io.StringIO()
        os.chdir(self.root)
        try:
            with contextlib.redirect_stdout(stream):
                code = suggest.run_suggest(
                    argparse.Namespace(
                        command="suggest",
                        interactive=False,
                        table=None,
                        verbose=False,
                    ),
                    workspace_root=self.root,
                    log_path=self.root / "acpgen.log",
                )
        finally:
            log.reset()
        return code, stream.getvalue()

    def test_a_full_run_writes_no_bridge_block_into_the_model(self):
        before = yaml_io.load(self.root / "acp_model.yaml").get("bridges")
        code, out = self.run_suggest()
        self.assertEqual(code, 0)
        self.assertIn("BRG_PRODUCT", out)
        after = yaml_io.load(self.root / "acp_model.yaml").get("bridges")
        self.assertEqual(after, before)
        self.assertEqual(after, [{"name": "BRG_PRODUCT", "hubs": ["HUB_PRODUCT"],
                                  "links": ["LNK_ORDER_LINE", "LNK_ORDER_PRODUCT"],
                                  "snapshot": "daily"}])

    def test_the_plan_bodies_carry_no_bridge(self):
        current = model.load_model(BV_MODEL)
        found = snapshot.Snapshot.load(BV_METADATA)
        proposals = suggest.suggest(current, found)
        complete = suggest.plans_of(proposals, current)
        without = suggest.plans_of(
            [item for item in proposals if item.object_kind != suggest.OBJECT_BRIDGE],
            current,
        )
        self.assertEqual(
            [plan.bodies() for plan in complete],
            [plan.bodies() for plan in without],
        )

    def test_a_bridge_proposal_never_reaches_the_commit_path(self):
        current = model.load_model(BV_MODEL)
        found = snapshot.Snapshot.load(BV_METADATA)
        proposals = suggest.suggest(current, found)
        bridge = [
            item for item in proposals if item.object_kind == suggest.OBJECT_BRIDGE
        ][0]
        plan = suggest.plans_of([bridge], current)[0]
        hubs, links, satellites, pits = plan.bodies()
        self.assertEqual((hubs, links, satellites, pits), ([], [], [], []))
        self.assertEqual(bridge.object_name(), "BRG_PRODUCT")


if __name__ == "__main__":
    unittest.main()
