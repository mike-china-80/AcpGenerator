"""``deploy`` (task L5): the offline dry run and the child-spawn contract.

What this module proves, offline and without a credential:

- **section 15.8a.** ``deploy --dry-run`` builds its ordered plan from
  ``manifest.json`` plus ``out/odt/``, verifies every recorded ``sha256`` against
  the file on disk, prints the plan in deployment order with one summary line
  last, and succeeds in a workspace that has **no ``conn.yaml``**;
- it is side-effect free: it writes nothing (not ``out/``, not ``acpgen.log``),
  imports no ODT client, constructs none and spawns no child; two runs print
  byte-identical output, and ``TERM``, ``NO_COLOR`` and ``COLUMNS`` do not change
  it;
- a manifest or artifact ``sha256`` mismatch refuses with exit 1 **and prints no
  plan at all**, because the plan is built and verified before the first line;
- an empty tree prints an explicit empty state, never a bare header;
- the **refusal order** of the real deployment is containment, then existence,
  then permission, then the ``odt`` section, then ``password_env``, then the
  client seam, then exactly one child;
- that child is ``sys.executable <out/odt/deploy.py>`` with an argv list, no
  shell, the payload on stdin as JSON and an explicit environment allowlist, and
  no credential is echoed: the per-run sentinel appears in no argv, payload,
  console stream or log file.

**Blocked, not proven here:** section 15.8b - the objects actually created or
updated in an ODT instance - is ``BLK-ODT-07``. No child process is ever started
by this module: every real-deployment path patches :func:`acpgen.deploy.spawn`.
"""

import argparse
import ast
import contextlib
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

from acpgen import cli, deploy, errors, generate, log, manifest, odt_api  # noqa: E402
from acpgen import workspace  # noqa: E402

METADATA = TESTS_DIR / "fixtures" / "metadata" / "CDC_VIEW.json"
COMMITTED_MODEL = TESTS_DIR / "fixtures" / "models" / "acp_model.yaml"

CONN = "conn.yaml"
DRY = ("deploy", "--dry-run")
# Task L6 supersedes these counts: the committed model declares one PIT, so the
# ODT plan of that model carries one more step and one more verified artifact.
PLAN_HEADER = "Plan from out/manifest.json: entry point odt/deploy.py, 9 ODT steps."
TABLE_HEADERS = "ORDER  STEP                        ARTIFACT"
PLAN_ROWS = (
    "1      ENTITIES                    odt/entities.py",
    "2      HUB_CUSTOMER                odt/dataflows/HUB_CUSTOMER.py",
    "3      LNK_ORDER_PRODUCT           odt/dataflows/LNK_ORDER_PRODUCT.py",
    "4      SAT_CUSTOMER_CDC            odt/dataflows/SAT_CUSTOMER_CDC.py",
    "5      MSAT_ORDER_PRODUCT_LINE     odt/dataflows/MSAT_ORDER_PRODUCT_LINE.py",
    "6      ESAT_ORDER_PRODUCT          odt/dataflows/ESAT_ORDER_PRODUCT.py",
    "7      RTS_CUSTOMER                odt/dataflows/RTS_CUSTOMER.py",
    "8      PIT_CUSTOMER                odt/dataflows/PIT_CUSTOMER.py",
    "9      WORKFLOW                    odt/workflow.py",
)
PLAN_SUMMARY = "Dry run: 9 ODT steps, 10 artifacts verified, nothing written."
EMPTY_STATE = "No ODT artifact to deploy."
DEPLOYED = "Deployed 9 ODT steps from out/odt/."

CONN_TEXT = (
    "source:\n"
    "  dsn: host:1521/service\n"
    "  user: ACPGEN_READ\n"
    "  password_env: ACPGEN_SRC_PWD\n"
    "odt:\n"
    "  url: https://odt.example\n"
    "  user: ACPGEN_ODT\n"
    "  password_env: ACPGEN_ODT_PWD\n"
)
CONN_WITHOUT_ODT = (
    "source:\n"
    "  dsn: host:1521/service\n"
    "  user: ACPGEN_READ\n"
    "  password_env: ACPGEN_SRC_PWD\n"
)
ODT_PASSWORD_ENV = "ACPGEN_ODT_PWD"
SENTINEL = "s3nt1nel-0f9a-value"


class Completed:
    """A stand-in for ``subprocess.CompletedProcess``."""

    def __init__(self, returncode=0, stdout=b"", stderr=b""):
        self.returncode = returncode
        self.stdout = stdout
        self.stderr = stderr


class SpawnRecorder:
    """The patched spawn seam: records one call and returns ``result``."""

    def __init__(self, result=None):
        self.calls = []
        self.result = Completed() if result is None else result

    def __call__(self, argv, payload, environment, cwd):
        self.calls.append(
            {"argv": argv, "payload": payload, "env": environment, "cwd": cwd}
        )
        return self.result


class DeployTestCase(unittest.TestCase):
    """A temporary workspace with the committed snapshot, model and no conn.yaml."""

    target = "odt"

    def setUp(self):
        self._directory = tempfile.TemporaryDirectory()
        self.root = Path(self._directory.name)
        self._cwd = Path.cwd()
        (self.root / "metadata").mkdir()
        shutil.copyfile(METADATA, self.root / "metadata" / "CDC_VIEW.json")
        shutil.copyfile(COMMITTED_MODEL, self.root / "acp_model.yaml")
        with contextlib.redirect_stdout(io.StringIO()):
            generate.run_generate(
                argparse.Namespace(
                    command="generate", target=self.target, out="out", verbose=False
                ),
                workspace_root=self.root,
                log_path=self.root / "acpgen.log",
            )
        log.reset()
        self.log_path = self.root / "acpgen.log"
        if self.log_path.exists():
            self.log_path.unlink()

    def tearDown(self):
        log.reset()
        os.chdir(self._cwd)
        self._directory.cleanup()

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def run_cli(self, argv, environ=None):
        os.chdir(self.root)
        out = io.StringIO()
        err = io.StringIO()
        try:
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                if environ is None:
                    code = cli.main(argv)
                else:
                    with mock.patch.dict(os.environ, environ, clear=False):
                        code = cli.main(argv)
        finally:
            log.reset()
        return code, out.getvalue(), err.getvalue()

    def snapshot(self):
        """Every file of the workspace with its bytes, for a side-effect check."""

        return {
            path.relative_to(self.root).as_posix(): path.read_bytes()
            for path in sorted(self.root.rglob("*"))
            if path.is_file()
        }

    def dry(self):
        return self.run_cli(list(DRY))


class DryRunTests(DeployTestCase):
    """Section 15.8a: the plan and the integrity check, offline."""

    def test_the_dry_run_succeeds_without_a_conn_yaml(self):
        self.assertFalse((self.root / CONN).exists())
        code, out, err = self.dry()
        self.assertEqual(code, 0)
        self.assertEqual(err, "")
        self.assertTrue(out.startswith(PLAN_HEADER + "\n"), out)

    def test_the_plan_lists_the_steps_in_deployment_order(self):
        code, out, _ = self.dry()
        self.assertEqual(code, 0)
        self.assertEqual(
            out.splitlines(),
            [PLAN_HEADER, TABLE_HEADERS] + list(PLAN_ROWS) + [PLAN_SUMMARY],
        )

    def test_the_summary_line_is_the_last_one(self):
        _, out, _ = self.dry()
        self.assertEqual(out.splitlines()[-1], PLAN_SUMMARY)
        self.assertEqual(out.count(PLAN_SUMMARY), 1)

    def test_the_dry_run_writes_nothing(self):
        before = self.snapshot()
        self.dry()
        self.assertEqual(self.snapshot(), before)
        self.assertFalse(self.log_path.exists(), "a dry run must not create acpgen.log")

    def test_two_dry_runs_print_the_same_bytes(self):
        _, first, _ = self.dry()
        _, second, _ = self.dry()
        self.assertEqual(first, second)

    def test_the_environment_and_the_width_do_not_change_the_output(self):
        _, reference, _ = self.dry()
        for changes in (
            {"TERM": "dumb"},
            {"NO_COLOR": "1"},
            {"COLUMNS": "80"},
            {"COLUMNS": "200"},
            {"TERM": "dumb", "NO_COLOR": "1", "COLUMNS": "40"},
        ):
            with self.subTest(environ=changes):
                with mock.patch.dict(os.environ, changes, clear=False):
                    _, out, _ = self.run_cli(list(DRY))
                self.assertEqual(out, reference)

    def test_no_line_exceeds_eighty_columns_and_all_are_ascii(self):
        _, out, _ = self.dry()
        for line in out.splitlines():
            with self.subTest(line=line[:20]):
                self.assertLessEqual(len(line), 80)
                self.assertTrue(all(0x20 <= ord(char) <= 0x7E for char in line))
        self.assertNotIn("\x1b", out)

    def test_the_dry_run_reports_a_long_step_with_ascii_truncation_only(self):
        text = COMMITTED_MODEL.read_text(encoding="utf-8")
        self.write(
            "acp_model.yaml",
            text.replace("name: RTS_CUSTOMER", "name: RTS_CUSTOMER_" + "A" * 18),
        )
        with contextlib.redirect_stdout(io.StringIO()):
            generate.run_generate(
                argparse.Namespace(
                    command="generate", target="odt", out="out", verbose=False
                ),
                workspace_root=self.root,
                log_path=self.log_path,
            )
        log.reset()
        code, out, err = self.dry()
        self.assertEqual(code, 0)
        self.assertEqual(err, "")
        self.assertIn("...", out)
        for line in out.splitlines():
            self.assertLessEqual(len(line), 80)

    def test_the_dry_run_spawns_no_child_and_imports_no_client(self):
        recorder = SpawnRecorder()

        def refused(*args, **kwargs):
            raise AssertionError("the dry run must not construct an ODT client")

        with mock.patch.object(deploy, "spawn", recorder), mock.patch.object(
            odt_api, "require_client", refused
        ), mock.patch.object(odt_api, "default_client", refused):
            code, _, err = self.dry()
        self.assertEqual(code, 0)
        self.assertEqual(err, "")
        self.assertEqual(recorder.calls, [])

    def test_the_dry_run_covers_every_recorded_artifact(self):
        code, out, _ = self.dry()
        document = json.loads(
            (self.root / "out" / "manifest.json").read_text("ascii")
        )
        self.assertEqual(len(document["objects"]), 10)
        self.assertIn("10 artifacts verified", out)


class IntegrityTests(DeployTestCase):
    """A manifest or artifact mismatch refuses with exit 1 and prints no plan."""

    def test_a_corrupted_odt_artifact_refuses_without_a_plan(self):
        self.write("out/odt/dataflows/HUB_CUSTOMER.py", "# tampered\n")
        code, out, err = self.dry()
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertEqual(
            err,
            "Error: out/odt/dataflows/HUB_CUSTOMER.py does not match its recorded"
            " sha256\n",
        )

    def test_a_missing_artifact_refuses_without_a_plan(self):
        (self.root / "out" / "odt" / "workflow.py").unlink()
        code, out, err = self.dry()
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertIn("out/odt/workflow.py is missing", err)

    def test_a_corrupted_sql_artifact_of_a_two_phase_tree_refuses(self):
        self.write("acp_model.yaml", COMMITTED_MODEL.read_text(encoding="utf-8"))
        with contextlib.redirect_stdout(io.StringIO()):
            generate.run_generate(
                argparse.Namespace(
                    command="generate", target="all", out="sql", verbose=False
                ),
                workspace_root=self.root,
                log_path=self.log_path,
            )
        log.reset()
        (self.root / "sql" / "ddl" / "00_control.sql").write_text("-- tampered\n")
        os.chdir(self.root)
        out = io.StringIO()
        err = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            base = workspace.Workspace(self.root)
            with self.assertRaises(errors.DeployError) as raised:
                deploy.dry_run(base, "sql")
        self.assertEqual(raised.exception.code, "DEPLOY_ARTIFACT_MISMATCH")
        self.assertIn("sql/ddl/00_control.sql", raised.exception.message)
        self.assertEqual(out.getvalue(), "")

    def test_a_missing_manifest_refuses_with_one_line(self):
        (self.root / "out" / "manifest.json").unlink()
        code, out, err = self.dry()
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertEqual(
            err, "Error: out/manifest.json is missing; run acpgen generate first\n"
        )

    def test_a_manifest_that_is_not_json_refuses(self):
        self.write("out/manifest.json", "{not json\n")
        code, out, err = self.dry()
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertIn("is not an ASCII JSON document", err)

    def test_a_manifest_without_the_acpgen_header_refuses(self):
        document = json.loads((self.root / "out" / "manifest.json").read_text("ascii"))
        document["header"] = "generated elsewhere"
        self.write("out/manifest.json", json.dumps(document))
        code, out, err = self.dry()
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertIn("does not carry the acpgen header", err)

    def test_a_manifest_with_a_missing_key_refuses(self):
        document = json.loads((self.root / "out" / "manifest.json").read_text("ascii"))
        del document["model_sha256"]
        self.write("out/manifest.json", json.dumps(document))
        code, out, err = self.dry()
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertIn("has no model_sha256", err)

    def test_a_manifest_whose_sha256_is_not_a_digest_refuses(self):
        document = json.loads((self.root / "out" / "manifest.json").read_text("ascii"))
        document["objects"][0]["sha256"] = "0" * 63
        self.write("out/manifest.json", json.dumps(document))
        code, out, err = self.dry()
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertIn("is not a digest", err)

    def test_a_manifest_naming_a_path_outside_out_refuses(self):
        for artifact in ("../secret.py", "odt/../../x.py", "/etc/passwd", "C:/x.py"):
            with self.subTest(artifact=artifact):
                document = json.loads(
                    (self.root / "out" / "manifest.json").read_text("ascii")
                )
                document["objects"][0]["artifact"] = artifact
                self.write("out/manifest.json", json.dumps(document))
                code, out, err = self.dry()
                self.assertEqual(code, 1)
                self.assertEqual(out, "")
                self.assertTrue(
                    "outside out/" in err or "refused character" in err, err
                )

    def test_an_unknown_manifest_kind_refuses(self):
        document = json.loads((self.root / "out" / "manifest.json").read_text("ascii"))
        document["objects"][0]["kind"] = "sequence"
        self.write("out/manifest.json", json.dumps(document))
        code, out, err = self.dry()
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertIn("has an unknown kind", err)


class EmptyStateTests(DeployTestCase):
    """Nothing to deploy prints an explicit sentence, never a bare header."""

    target = "ddl"

    def test_a_tree_without_odt_artifacts_prints_the_empty_state(self):
        code, out, err = self.dry()
        self.assertEqual(code, 0)
        self.assertEqual(err, "")
        self.assertEqual(
            out.splitlines(),
            [
                EMPTY_STATE,
                "Dry run: 0 ODT steps, 8 artifacts verified, nothing written.",
            ],
        )


class RealDeployTests(DeployTestCase):
    """The refusal order and the one-child contract, with the spawn patched."""

    def setUp(self):
        super().setUp()
        self.write(CONN, CONN_TEXT)
        self.environ = {ODT_PASSWORD_ENV: SENTINEL}

    def run_deploy(self, recorder=None, environ=None, available=True):
        recorder = SpawnRecorder() if recorder is None else recorder
        values = {ODT_PASSWORD_ENV: ""} if environ is None else environ
        os.chdir(self.root)
        out = io.StringIO()
        err = io.StringIO()
        try:
            with mock.patch.dict(os.environ, values, clear=False), mock.patch.object(
                deploy, "spawn", recorder
            ), mock.patch.object(
                odt_api, "available", return_value=available
            ), contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                if environ is None:
                    os.environ[ODT_PASSWORD_ENV] = SENTINEL
                code = cli.main(["deploy"])
        finally:
            log.reset()
        return code, out.getvalue(), err.getvalue(), recorder

    def test_containment_is_checked_before_the_file_is_opened(self):
        def refused(*args, **kwargs):
            raise errors.WorkspaceError(
                "WORKSPACE_SYMLINK_ESCAPE", "the path resolves outside the workspace"
            )

        recorder = SpawnRecorder()
        os.chdir(self.root)
        out = io.StringIO()
        err = io.StringIO()
        try:
            with mock.patch.object(deploy, "spawn", recorder), mock.patch.object(
                workspace.Workspace, "resolve_conn", refused
            ), contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                code = cli.main(["deploy"])
        finally:
            log.reset()
        self.assertEqual(code, 1)
        self.assertEqual(out.getvalue(), "")
        self.assertTrue(err.getvalue().startswith("Error: "), err.getvalue())
        self.assertEqual(recorder.calls, [])

    def test_a_missing_conn_yaml_is_refused_first(self):
        (self.root / CONN).unlink()
        code, out, err, recorder = self.run_deploy()
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertEqual(err, "Error: conn.yaml is missing.\n")
        self.assertEqual(recorder.calls, [])

    def test_a_group_readable_conn_yaml_is_refused(self):
        recorder = SpawnRecorder()
        os.chdir(self.root)
        out = io.StringIO()
        err = io.StringIO()
        try:
            with mock.patch.object(deploy, "spawn", recorder), mock.patch.object(
                deploy.conn_config,
                "file_mode_ok",
                return_value=deploy.conn_config.FileMode.REFUSED_WORLD_READABLE,
            ), contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                code = cli.main(["deploy"])
        finally:
            log.reset()
        self.assertEqual(code, 1)
        self.assertEqual(out.getvalue(), "")
        self.assertIn("restrict it to 0600", err.getvalue())
        self.assertEqual(recorder.calls, [])

    def test_a_conn_yaml_without_odt_section_is_refused(self):
        self.write(CONN, CONN_WITHOUT_ODT)
        code, out, err, recorder = self.run_deploy()
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertEqual(err, "Error: conn.yaml has no odt section\n")
        self.assertEqual(recorder.calls, [])

    def test_a_missing_password_env_is_refused_without_echoing(self):
        code, out, err, recorder = self.run_deploy(environ={})
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertEqual(
            err,
            f"Error: environment variable {ODT_PASSWORD_ENV} is not set"
            " (odt.password_env)\n",
        )
        self.assertEqual(recorder.calls, [])

    def test_an_absent_client_is_refused_before_a_child_starts(self):
        code, out, err, recorder = self.run_deploy(available=False)
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertIn("oracledb is not installed", err)
        self.assertEqual(recorder.calls, [])

    def test_a_missing_odt_tree_is_refused(self):
        shutil.rmtree(self.root / "out")
        code, out, err, recorder = self.run_deploy()
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertIn("out/manifest.json is missing", err)
        self.assertEqual(recorder.calls, [])

    def test_exactly_one_child_receives_an_argv_list_and_a_json_payload(self):
        code, out, err, recorder = self.run_deploy()
        self.assertEqual(code, 0)
        self.assertEqual(err, "")
        self.assertEqual(out, DEPLOYED + "\n")
        self.assertEqual(len(recorder.calls), 1)
        call = recorder.calls[0]
        self.assertEqual(
            call["argv"],
            [sys.executable, str(self.root / "out" / "odt" / "deploy.py")],
        )
        self.assertIsInstance(call["argv"], list)
        self.assertTrue(all(isinstance(part, str) for part in call["argv"]))
        self.assertEqual(Path(call["cwd"]), self.root)
        request = json.loads(call["payload"].decode("ascii"))
        self.assertEqual(
            sorted(request), ["acpgen_version", "out", "tree"]
        )
        self.assertEqual(request["out"], "out")
        self.assertEqual(len(request["tree"]), 10)

    def test_the_child_environment_is_an_explicit_allowlist(self):
        _, _, _, recorder = self.run_deploy()
        environment = recorder.calls[0]["env"]
        self.assertIsInstance(environment, dict)
        self.assertLessEqual(
            set(environment), set(deploy.ENV_ALLOWLIST) | {ODT_PASSWORD_ENV}
        )
        self.assertEqual(environment[ODT_PASSWORD_ENV], SENTINEL)
        self.assertIn("PATH", environment)
        for name in os.environ:
            if name in deploy.ENV_ALLOWLIST or name == ODT_PASSWORD_ENV:
                continue
            with self.subTest(name=name):
                self.assertNotIn(name, environment)

    def test_no_credential_is_echoed_anywhere(self):
        code, out, err, recorder = self.run_deploy()
        self.assertEqual(code, 0)
        call = recorder.calls[0]
        for blob in (
            out,
            err,
            " ".join(call["argv"]),
            call["payload"].decode("ascii"),
        ):
            with self.subTest(blob=blob[:24]):
                self.assertNotIn(SENTINEL, blob)
        logged = self.log_path.read_text(encoding="utf-8")
        self.assertNotIn(SENTINEL, logged)
        self.assertNotIn("host:1521/service", logged)

    def test_a_failing_child_is_reported_with_its_code(self):
        recorder = SpawnRecorder(
            Completed(returncode=2, stdout=b"", stderr=b"ODT refused\n")
        )
        code, out, err, _ = self.run_deploy(recorder=recorder)
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertEqual(
            err, "Error: the ODT deploy script exited with code 2\n"
        )
        self.assertNotIn(SENTINEL, err)
        self.assertNotIn(SENTINEL, self.log_path.read_text(encoding="utf-8"))

    def test_the_plan_is_verified_before_the_child_starts(self):
        self.write("out/odt/dataflows/HUB_CUSTOMER.py", "# tampered\n")
        code, out, err, recorder = self.run_deploy()
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertIn("does not match its recorded sha256", err)
        self.assertEqual(recorder.calls, [])


class SpawnContractTests(unittest.TestCase):
    """The process seam itself: argv list, no shell, stdin JSON, env allowlist."""

    def test_the_spawn_call_uses_an_argv_list_and_never_a_shell(self):
        text = (REPO_ROOT / "acpgen" / "deploy.py").read_text(encoding="utf-8")
        tree = ast.parse(text)
        calls = [
            node
            for node in ast.walk(tree)
            if isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and node.func.attr == "run"
            and isinstance(node.func.value, ast.Name)
            and node.func.value.id == "subprocess"
        ]
        self.assertEqual(len(calls), 1)
        call = calls[0]
        arguments = [keyword.arg for keyword in call.keywords]
        self.assertNotIn("shell", arguments)
        self.assertIsInstance(call.args[0], ast.Name)
        self.assertEqual(call.args[0].id, "argv")
        for name in ("input", "cwd", "env"):
            with self.subTest(keyword=name):
                self.assertIn(name, arguments)

    def test_the_spawn_seam_is_the_only_subprocess_user(self):
        for path in sorted((REPO_ROOT / "acpgen").glob("*.py")):
            with self.subTest(module=path.name):
                text = path.read_text(encoding="utf-8")
                if path.name == "deploy.py":
                    self.assertIn("subprocess", text)
                else:
                    self.assertNotIn("subprocess", ast.dump(ast.parse(text)))

    def test_the_deploy_module_holds_no_credential_word(self):
        text = (REPO_ROOT / "acpgen" / "deploy.py").read_text(encoding="utf-8")
        self.assertIn("password_env", text)
        self.assertNotIn("password=", text)


if __name__ == "__main__":
    unittest.main()
