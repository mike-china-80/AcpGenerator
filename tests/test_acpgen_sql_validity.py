"""Generator validity: SQL token shape, the two coded refusals, the T7 tree.

This module is the acceptance layer tasks ``T4`` and ``T7`` add, and every check
in it can fail:

- **the token shape of every generated ``.sql``** (defects ``DB-1`` and
  ``DB-3``): no ``.`` followed by ``(``, no ``[`` and no ``]``, and no bare
  ``None``/``True``/``False``, scanned over the artifacts of every committed
  golden model, not over one sample. A planted violation proves the scanner is
  not a no-op;
- **the two coded refusals** (``DB-20``, ``DB-23``): an attribute-less standard
  satellite and a PIT over a multi-active satellite are refused by ``validate``
  and by ``generate`` with the same code, the same message and the same single
  ``Error: `` line. Two controls: the same model without the defect validates
  and generates, and each refusal names the object, so neither one is a blanket
  refusal;
- **the ``first_seen`` arbitration** (``DB-3``): a hub and a link group by the
  hash key alone and project the business key through ``KEEP (DENSE_RANK FIRST
  ORDER BY LOAD_DTS, CDC_SCN)``; both failure branches are stated in the
  artifact;
- **the three phases of one run** (``T7``): ``out/ddl``, ``out/load`` and
  ``out/odt`` exist, ``manifest.json`` names the three phases, the summary count
  is ``len(tree)`` - derived, not pinned - and ``deploy --dry-run`` reports ODT
  steps for that tree while an explicit ``--target ddl`` tree keeps
  ``No ODT artifact to deploy.``;
- **the golden recompute** (``T4``): every committed ``manifest.json`` entry is
  recomputed from the bytes on disk and every committed golden equals a fresh
  generation, set by set; the regenerator's round trip reports no change; the
  multi-active load file is untouched by the satellite repair.

**What this module does not prove** (the honest limits, restated in
``docs/tasks/sql-golden-defects.md``): nothing here executes SQL. There is no
Oracle schema (``BLK-ORACLE-05``, ``BLK-ORACLE-06``) and no ODT instance
(``BLK-ODT-07``), so a generated artifact is proven to parse-shaped text and to
be byte-stable, never to load. ``BLK-NLS-HASH`` still bounds the hash
expression.
"""

import argparse
import contextlib
import hashlib
import io
import json
import os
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

import support.goldens as goldens  # noqa: E402
from acpgen import cli, deploy, generate, log, manifest, model, odtgen  # noqa: E402
from acpgen import presentation, rules, sqlgen, workspace, yaml_io  # noqa: E402

GOLDEN = TESTS_DIR / "fixtures" / "golden"
METADATA = TESTS_DIR / "fixtures" / "metadata" / "CDC_VIEW.json"
SATELLITES_MODEL = GOLDEN / "satellites" / "acp_model.yaml"
SAT = "SAT_CUSTOMER_CDC"
MSAT = "MSAT_ORDER_PRODUCT_LINE"
MULTI_ACTIVE_SATELLITE = "MSAT_CUSTOMER_EMAIL"
PIT_NAME = "PIT_CUSTOMER_MAIL"
MANIFEST = manifest.MANIFEST_NAME
OUT = "out"
PHASES = (rules.PHASE_DDL, rules.PHASE_LOAD, odtgen.PHASE_ODT)

ERROR_PREFIX = presentation.ERROR_PREFIX
NO_ODT = "No ODT artifact to deploy."

#: The token shapes of a leaked Python repr or literal (defects DB-1 and DB-3).
TOKEN_SHAPES = (
    (". followed by (", re.compile(r"\.\(")),
    ("[", re.compile(r"\[")),
    ("]", re.compile(r"\]")),
    ("None", re.compile(r"(?<![\w'\"])None(?![\w'\"])")),
    ("True", re.compile(r"(?<![\w'\"])True(?![\w'\"])")),
    ("False", re.compile(r"(?<![\w'\"])False(?![\w'\"])")),
)

STRING_LITERAL = re.compile(r"'(?:[^']|'')*'")


def scan_sql(text):
    """Return the violations of the token-shape rule in one ``.sql`` text.

    String literals and comment tails are removed first: a literal is data the
    generator is allowed to write, and a ``--`` comment cannot break a parse.
    Everything else is scanned as code, which is where a leaked tuple or a bare
    Python literal would sit.

    Args:
        text: the artifact text.

    Returns:
        A list of ``(line_number, shape, line)`` tuples, empty when the text is
        clean.
    """

    found = []
    for number, line in enumerate(str(text).splitlines(), 1):
        code = STRING_LITERAL.sub("''", line)
        code = code.split("--", 1)[0]
        for shape, pattern in TOKEN_SHAPES:
            if pattern.search(code):
                found.append((number, shape, line))
    return found


def generated_models():
    """The golden sets that produce ``.sql`` artifacts, in declared order."""

    return [
        item
        for item in goldens.GOLDEN_SETS
        if item.target != "odt"
    ]


class WorkspaceTestCase(unittest.TestCase):
    """A temporary workspace with one model and the committed snapshot."""

    model_fixture = SATELLITES_MODEL
    snapshot_fixture = METADATA

    def setUp(self):
        self._directory = tempfile.TemporaryDirectory()
        self.root = Path(self._directory.name)
        self._cwd = Path.cwd()
        (self.root / "metadata").mkdir()
        shutil.copyfile(self.snapshot_fixture, self.root / "metadata" / "CDC_VIEW.json")
        shutil.copyfile(self.model_fixture, self.root / "acp_model.yaml")

    def tearDown(self):
        log.reset()
        os.chdir(self._cwd)
        self._directory.cleanup()

    def args(self, **kwargs):
        values = dict(command="generate", target="all", out=OUT, verbose=False)
        values.update(kwargs)
        return argparse.Namespace(**values)

    def run_generate(self, **kwargs):
        stream = io.StringIO()
        with contextlib.redirect_stdout(stream):
            code = generate.run_generate(
                self.args(**kwargs),
                workspace_root=self.root,
                log_path=self.root / "acpgen.log",
            )
        return code, stream.getvalue()

    def run_cli(self, argv):
        os.chdir(self.root)
        out = io.StringIO()
        err = io.StringIO()
        try:
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                code = cli.main(argv)
        finally:
            log.reset()
        return code, out.getvalue(), err.getvalue()

    def tree(self, name=OUT):
        base = self.root / name
        if not base.exists():
            return {}
        return {
            path.relative_to(base).as_posix(): path.read_bytes()
            for path in sorted(base.rglob("*"))
            if path.is_file()
        }

    def text(self, relative, name=OUT):
        return (self.root / name / relative).read_text(encoding="ascii")

    def document(self):
        """The loaded model mapping of this workspace."""

        return yaml_io.load(self.root / "acp_model.yaml")

    def write_model(self, document):
        yaml_io.dump(document, self.root / "acp_model.yaml")

    def satellite_of(self, document, name):
        """Return the satellite mapping called ``name``, or fail loudly."""

        for table in document["tables"]:
            for satellite in table.get("satellites") or []:
                if str(satellite.get("name")) == name:
                    return satellite
        raise AssertionError(f"{name} is not a satellite of the fixture model")


class TokenShapeTests(WorkspaceTestCase):
    """DB-1 and DB-3: no Python repr and no bare literal in any generated SQL."""

    def test_no_generated_sql_carries_a_leaked_repr_or_literal(self):
        artifacts = 0
        for item in generated_models():
            tree = goldens.generated_tree(item)
            for relative in sorted(tree):
                if not relative.endswith(".sql"):
                    continue
                artifacts += 1
                with self.subTest(set=item.name, artifact=relative):
                    text = tree[relative].decode("ascii")
                    self.assertEqual(scan_sql(text), [])
        self.assertGreaterEqual(artifacts, 10, "the scanner must see every set")

    def test_the_scanner_reddens_on_the_defect_it_was_written_for(self):
        planted = (
            "-- generated by acpgen - do not edit\n"
            "SELECT\n"
            "    s.HK_ORDER_PRODUCT, s.('HK_ORDER', ['ORDER_NO']),\n"
            "    MIN(s.LOAD_DTS) AS LOAD_DTS, None\n"
            "  FROM src s\n"
        )
        shapes = {shape for _, shape, _ in scan_sql(planted)}
        self.assertEqual(shapes, {". followed by (", "[", "]", "None"})
        self.assertEqual(scan_sql("SELECT 1 FROM dual;\n"), [])

    def test_a_literal_or_a_comment_is_not_a_violation(self):
        clean = (
            "-- KEEP (DENSE_RANK FIRST ORDER BY LOAD_DTS) keeps it single-valued.\n"
            "SELECT 'NLS_NUMERIC_CHARACTERS=''.,''' AS mask, 'None' AS word\n"
            "  FROM dual;\n"
        )
        self.assertEqual(scan_sql(clean), [])


class FirstSeenArbitrationTests(WorkspaceTestCase):
    """DB-3: the business key comes from the first appearance of the hash key."""

    def test_a_hub_and_a_link_group_by_the_hash_key_alone(self):
        cases = (
            (
                goldens.GOLDEN_SETS[0],
                "load/HUB_CUSTOMER.sql",
                "HK_CUSTOMER",
                ("CUSTOMER_NO",),
            ),
            (
                goldens.GOLDEN_SETS[1],
                "load/LNK_ORDER_PRODUCT.sql",
                "HK_ORDER_PRODUCT",
                ("HK_ORDER", "HK_PRODUCT"),
            ),
        )
        for item, relative, hash_key, projected in cases:
            tree = goldens.generated_tree(item)
            text = tree[relative].decode("ascii")
            with self.subTest(artifact=relative):
                self.assertEqual(text.count(f"GROUP BY s.{hash_key}\n"), 2)
                self.assertEqual(text.count("GROUP BY"), 2)
                for name in projected:
                    self.assertIn(
                        f"MIN(s.{name}) KEEP (DENSE_RANK FIRST ORDER BY"
                        " s.LOAD_DTS,",
                        text,
                    )
                self.assertIn("ORA-00001", text)
                self.assertIn("accepts a duplicate", text)

    def test_the_multi_active_load_is_untouched_by_the_satellite_repair(self):
        item = [
            entry for entry in goldens.GOLDEN_SETS
            if entry.name == "satellites"
        ][0]
        tree = goldens.generated_tree(item)
        text = tree[f"load/{MSAT}.sql"].decode("ascii")
        for marker in ("PREV_HASHDIFF", "versions AS (", "LAG("):
            with self.subTest(marker=marker):
                self.assertNotIn(marker, text)
        self.assertIn("ROW_NUMBER() OVER (", text)
        self.assertIn("PARTITION BY v.HK_ORDER_PRODUCT, v.LINE_NO", text)


class RefusalTests(WorkspaceTestCase):
    """DB-20 and DB-23: one code, one message, on both commands."""

    def assert_both_refuse(self, code, message):
        """Both commands print one identical ``Error: `` line and exit 1."""

        validate_code, validate_out, validate_err = self.run_cli(["validate"])
        generate_code, generate_out, generate_err = self.run_cli(
            ["generate", "--target", "all"]
        )
        self.assertEqual(validate_code, 1)
        self.assertEqual(generate_code, 1)
        self.assertEqual(validate_out, "")
        self.assertEqual(generate_out, "")
        self.assertEqual(validate_err, generate_err)
        self.assertEqual(validate_err, f"{ERROR_PREFIX}{message}\n")
        self.assertLessEqual(len(validate_err), presentation.MAX_LINE + 1)
        self.assertEqual(self.tree(), {})

    def test_an_attribute_less_standard_satellite_is_refused_twice(self):
        document = self.document()
        self.satellite_of(document, SAT)["columns"] = []
        self.write_model(document)
        message = f"acp_model.yaml: satellite {SAT} has no attribute column"
        self.assert_both_refuse(sqlgen.SATELLITE_NO_ATTRIBUTE, message)
        current = model.load_model(self.root / "acp_model.yaml")
        self.assertEqual(
            sqlgen.refusals(current), [(sqlgen.SATELLITE_NO_ATTRIBUTE, message)]
        )

    def test_a_pit_over_a_multi_active_satellite_is_refused_twice(self):
        document = self.document()
        table = [
            entry for entry in document["tables"] if entry["name"] == "CUSTOMER_V"
        ][0]
        table["satellites"].append(
            {
                "name": MULTI_ACTIVE_SATELLITE,
                "parent": "HUB_CUSTOMER",
                "type": "multi_active",
                "subsequence": ["EMAIL"],
                "columns": ["EMAIL"],
            }
        )
        document["pits"].append(
            {
                "name": PIT_NAME,
                "hub": "HUB_CUSTOMER",
                "satellites": [MULTI_ACTIVE_SATELLITE],
                "snapshot": "daily",
            }
        )
        self.write_model(document)
        message = (
            f"acp_model.yaml: multi-active {MULTI_ACTIVE_SATELLITE} in pit {PIT_NAME}"
        )
        self.assert_both_refuse(sqlgen.PIT_MULTI_ACTIVE, message)

    def test_the_same_model_without_the_defect_validates_and_generates(self):
        """The planted-violation control: the refusal is not a blanket one."""

        code, out, err = self.run_cli(["validate"])
        self.assertEqual(code, 0)
        self.assertEqual(err, "")
        self.assertIn("is consistent", out)
        code, out, err = self.run_cli(["generate", "--target", "all"])
        self.assertEqual(code, 0)
        self.assertEqual(err, "")
        self.assertIn("Generated", out)


class ThreePhaseTreeTests(WorkspaceTestCase):
    """T7: one generate writes out/ddl, out/load and out/odt."""

    def test_one_generate_writes_the_three_phases_of_section_eleven(self):
        code, out = self.run_generate()
        self.assertEqual(code, 0)
        tree = self.tree()
        for directory in ("ddl", "load", "odt"):
            with self.subTest(directory=directory):
                self.assertTrue(
                    any(name.startswith(f"{directory}/") for name in tree)
                )
        document = json.loads(self.text(MANIFEST))
        self.assertEqual(
            sorted({entry["phase"] for entry in document["objects"]}),
            sorted(PHASES),
        )
        self.assertEqual(
            document["model_sha256"],
            generate.model_sha256(self.root / "acp_model.yaml"),
        )
        # The report table names the phase of every row, so the three phases of
        # the tree are visible on the console as well as in the manifest.
        for phase in PHASES:
            with self.subTest(phase=phase):
                self.assertIn(f"\n{phase} ", out)

    def test_the_summary_count_is_the_number_of_files_the_tree_holds(self):
        for target in ("all", "ddl", "load", "odt"):
            with self.subTest(target=target):
                if (self.root / OUT).exists():
                    shutil.rmtree(self.root / OUT)
                code, out = self.run_generate(target=target)
                self.assertEqual(code, 0)
                self.assertEqual(
                    out.splitlines()[-1],
                    f"Generated {len(self.tree())} files in {OUT}"
                    f" for 1 hub, 1 link, 4 satellites.",
                )

    def test_every_manifest_entry_recomputes_from_the_file_on_disk(self):
        self.run_generate()
        document = json.loads(self.text(MANIFEST))
        for entry in document["objects"]:
            with self.subTest(artifact=entry["artifact"]):
                data = (self.root / OUT / entry["artifact"]).read_bytes()
                self.assertEqual(
                    hashlib.sha256(data).hexdigest(), entry["sha256"]
                )
        named = {entry["artifact"] for entry in document["objects"]}
        self.assertEqual(sorted(self.tree()), sorted(named | {MANIFEST}))


class DeployContrastTests(WorkspaceTestCase):
    """T7: the all tree plans ODT steps, a ddl tree has none."""

    def dry_run(self, name):
        stream = io.StringIO()
        with contextlib.redirect_stdout(stream):
            code = deploy.dry_run(workspace.Workspace(self.root), name)
        return code, stream.getvalue()

    def test_an_all_tree_plans_odt_steps_and_a_ddl_tree_plans_none(self):
        self.run_generate()
        self.run_generate(target="ddl", out="ddlonly")
        code, out = self.dry_run(OUT)
        self.assertEqual(code, 0)
        self.assertIsNotNone(
            re.search(r"entry point odt/deploy\.py, ([1-9][0-9]*) ODT steps", out),
            out,
        )
        self.assertNotIn(NO_ODT, out)
        code, out = self.dry_run("ddlonly")
        self.assertEqual(code, 0)
        self.assertIn(NO_ODT, out)
        self.assertNotIn("ODT steps.", out.replace(NO_ODT, ""))


class GoldenRecomputeTests(unittest.TestCase):
    """T4: every committed golden is what the generator writes, entry by entry."""

    def test_every_committed_manifest_entry_is_recomputed_on_disk(self):
        for item in goldens.GOLDEN_SETS:
            tree = goldens.generated_tree(item)
            document = json.loads(tree[MANIFEST].decode("ascii"))
            with self.subTest(set=item.name):
                self.assertEqual(list(document), list(manifest.HEADER_KEYS))
                for entry in document["objects"]:
                    self.assertEqual(list(entry), list(manifest.ENTRY_KEYS))
                    data = tree.get(entry["artifact"])
                    self.assertIsNotNone(data, entry["artifact"])
                    self.assertEqual(
                        hashlib.sha256(data).hexdigest(), entry["sha256"]
                    )

    def test_every_committed_golden_equals_a_fresh_generation(self):
        for item in goldens.GOLDEN_SETS:
            tree = goldens.generated_tree(item)
            kept = [relative for relative in sorted(tree) if item.keeps(relative)]
            with self.subTest(set=item.name):
                self.assertTrue(kept, "a golden set that keeps nothing is no set")
                for relative in kept:
                    path = item.root / relative
                    self.assertTrue(path.is_file(), relative)
                    self.assertEqual(path.read_bytes(), tree[relative], relative)

    def test_the_regenerator_round_trip_reports_no_change(self):
        stream = io.StringIO()
        with contextlib.redirect_stdout(stream):
            changed = goldens.run(write=False)
        self.assertEqual(changed, 0, stream.getvalue().splitlines()[-1])

    def test_a_manifest_entry_that_disagrees_is_refused(self):
        """The planted control: the recompute check cannot pass on a lie."""

        item = goldens.GOLDEN_SETS[0]
        tree = goldens.generated_tree(item)
        damaged = dict(tree)
        document = json.loads(tree[MANIFEST].decode("ascii"))
        document["objects"][0]["sha256"] = "0" * 64
        damaged[MANIFEST] = (
            json.dumps(document, indent=manifest.JSON_INDENT) + "\n"
        ).encode("ascii")
        with self.assertRaises(goldens.RegenError):
            goldens.verify_manifest(item, damaged)


if __name__ == "__main__":
    unittest.main()
