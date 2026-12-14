"""The run entry phase: domain, provenance, rendering, refusals, token binding.

Part A section 11.2 of the authority is the norm this module measures
(`R-A-12`, `R-A-13`, `R-A-14`). Every class below maps to a check the plan
names, and every check has a control that reddens when the property is removed:

* `AC-16` / `AC-16b` - the phase comes from the act, never from an argparse
  default, at every creation site (three CLI paths, `sandbox run`, the MCP tool);
* `AC-17` - the five refusals, one channel each, none echoing its operand;
* `AC-18` - one help constant across the six actions that carry the flag;
* `AC-21` / `AC-22` - one domain tuple, no resolver, provenance recorded;
* `AC-23` / `AC-14` - the five rendered states at their declared widths, the
  marker on `status` line 1 only, and the same text over MCP;
* `AC-24` - the self-referential CHECK and the at-rest acceptance of `staging`;
* `AC-26` - the token-bound operand, including the spend on a mismatch;
* `AC-30` - one pinned formatter and six width-independent help pages.

Nothing here asserts a timestamp or a uuid: the fixture's `run_id` is read back
from the store, never typed.
"""

import contextlib
import io
import os
import re
import subprocess
import sys
import tempfile
import unittest
import shutil
import sqlite3
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

import support  # noqa: F401  (the hermetic base, `R-OG-45.4`)
import orchestration.__main__ as main_module  # noqa: E402
from orchestration import mcp, state, views  # noqa: E402
from orchestration.state import (  # noqa: E402
    DEFAULT_PHASE, DEFAULT_PHASE_SOURCE, PHASES, PHASE_SOURCES, Store, WorkflowError,
)

AGENT_STEPS = ("plan", "plan-review", "approval", "implement")


def workspace():
    root = Path(tempfile.mkdtemp(prefix="phase-"))
    (root / "AGENTS.md").write_text("# agents\n", encoding="utf-8")
    return root


def run_cli(argv, root):
    """`main()` with the three streams captured: (code, stdout, stderr)."""

    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = main_module.main(argv, workspace=root)
    return code, out.getvalue(), err.getvalue()


class PhaseDomainTests(unittest.TestCase):
    """`AC-21`: one domain tuple, one metavar, no resolver function."""

    def test_the_domain_is_declared_once(self):
        source = (REPO_ROOT / "orchestration" / "state.py").read_text(encoding="utf-8")
        self.assertEqual(source.count("PHASES = ("), 1)
        self.assertEqual(source.count(f'DEFAULT_PHASE = PHASES[0]'), 1)
        self.assertEqual(source.count("resolve_phase"), 0)
        self.assertEqual(PHASES, ("dev", "prod"))
        self.assertEqual(DEFAULT_PHASE, PHASES[0])
        self.assertEqual(DEFAULT_PHASE_SOURCE, PHASE_SOURCES[2])

    def test_the_metavar_is_derived_from_the_tuple(self):
        self.assertEqual(main_module.PHASE_METAVAR, "{" + ",".join(PHASES) + "}")
        cli = main_module.parser()
        action = next(a for a in cli._actions if a.dest == "action")
        codex = action.choices["create"]._actions[-1].choices["codex"]
        phase = next(a for a in codex._actions if a.dest == "phase")
        self.assertEqual(phase.metavar, main_module.PHASE_METAVAR)
        self.assertEqual(phase.default, None)

    def test_the_ddl_default_follows_the_constant(self):
        root = workspace()
        self.addCleanup(shutil.rmtree, root, True)
        original = state.DEFAULT_PHASE
        state.DEFAULT_PHASE = "prod"
        self.addCleanup(setattr, state, "DEFAULT_PHASE", original)
        fresh = Store(root / "fresh")
        self.addCleanup(fresh.close)
        rows = {row[1]: tuple(row) for row in fresh.db.execute("PRAGMA table_info(runs)")}
        self.assertEqual(rows["phase"][4], "'prod'")
        # The legacy path interpolates the same constant.
        legacy = root / "legacy"
        legacy.mkdir()
        db = sqlite3.connect(legacy / "state.sqlite3")
        db.executescript(
            "CREATE TABLE runs (id TEXT PRIMARY KEY, kind TEXT NOT NULL,"
            " request TEXT NOT NULL, created TEXT NOT NULL,"
            " paused INTEGER NOT NULL DEFAULT 0, request_hash TEXT);"
            " INSERT INTO runs (id, kind, request, created)"
            " VALUES ('aaaaaaaaaaaa','codex','r','2026-01-01T00:00:00+00:00');"
        )
        db.commit()
        db.close()
        migrated = Store(legacy)
        self.addCleanup(migrated.close)
        rows = {row[1]: tuple(row) for row in migrated.db.execute("PRAGMA table_info(runs)")}
        self.assertEqual(rows["phase"][4], "'prod'")


class ProvenanceTests(unittest.TestCase):
    """`AC-22`: provenance comes from the act, never from a value comparison."""

    def setUp(self):
        self.root = workspace()
        self.addCleanup(shutil.rmtree, self.root, True)
        self.store = Store(self.root / ".acp-orchestrator")
        self.addCleanup(self.store.close)

    def test_no_operand_records_the_declared_default(self):
        run_id = self.store.create("codex", "req", [("plan", [])])
        run = self.store.run(run_id)
        self.assertEqual((run["phase"], run["phase_source"]), (DEFAULT_PHASE, "default"))

    def test_an_operand_records_an_explicit_choice(self):
        for value in PHASES:
            with self.subTest(phase=value):
                run_id = self.store.create("codex", f"req {value}", [("plan", [])], phase=value)
                run = self.store.run(run_id)
                self.assertEqual((run["phase"], run["phase_source"]), (value, "explicit"))

    def test_the_signature_default_is_none(self):
        import inspect

        parameter = inspect.signature(Store.create).parameters["phase"]
        self.assertIsNone(parameter.default)

    def test_a_legacy_row_reads_unrecorded(self):
        run_id = self.store.create("codex", "req", [("plan", [])])
        self.store.db.execute("UPDATE runs SET phase_source = ? WHERE id = ?",
                              (DEFAULT_PHASE_SOURCE, run_id))
        self.store.db.commit()
        self.assertEqual(self.store.run(run_id)["phase_source"], "unrecorded")


class RenderGrammarTests(unittest.TestCase):
    """`AC-23` and `AC-14`: five states, declared widths, marker on line 1 only."""

    def setUp(self):
        self.root = workspace()
        self.addCleanup(shutil.rmtree, self.root, True)
        self.store = Store(self.root / ".acp-orchestrator")
        self.addCleanup(self.store.close)
        # The declared fixture: a codex run whose state word is the longest,
        # `awaiting approval` (17), because the approval step is current.
        self.run_id = self.store.create("codex", "req", [("approval", [])])
        self.assertEqual(len(self.run_id), 12)
        self.assertEqual(len(self.store.run(self.run_id)["created"]), 25)

    def _state(self, phase, source):
        self.store.db.execute("UPDATE runs SET phase = ?, phase_source = ? WHERE id = ?",
                              (phase, source, self.run_id))
        self.store.db.commit()

    def _lines(self):
        run_line = views.runs_text(self.store).splitlines()[0]
        return run_line, views.status_lines(self.store, self.run_id, recover=False)[0]

    def test_the_five_states_render_at_their_declared_widths(self):
        cases = (
            # phase, source, runs token, runs width, status width
            ("dev", "explicit", "phase dev", 57, 49),
            ("prod", "explicit", "phase prod", 58, 50),
            ("dev", "default", "phase dev", 57, 59),
            ("dev", "unrecorded", "phase dev", 57, 62),
            ("staging", "explicit", "phase unknown", 61, 53),
        )
        for phase, source, token, runs_width, status_width in cases:
            with self.subTest(phase=phase, source=source):
                self._state(phase, source)
                run_line, status_line = self._lines()
                self.assertTrue(run_line.endswith(token), run_line)
                self.assertIn(f"  {token}", status_line)
                self.assertEqual(len(run_line), runs_width)
                self.assertEqual(len(status_line), status_width)
                self.assertLessEqual(len(status_line), 62, "the phase-bearing bound")

    def test_the_marker_is_on_status_line_one_only(self):
        self._state("dev", "default")
        run_line, status_line = self._lines()
        self.assertEqual(run_line, f"{self.run_id}  codex  "
                                   f"{self.store.run(self.run_id)['created']}  phase dev")
        self.assertTrue(status_line.endswith("  phase dev (default)"), status_line)

    def test_an_explicit_choice_carries_no_marker(self):
        self._state("prod", "explicit")
        _, status_line = self._lines()
        self.assertNotIn("(explicit)", status_line)
        self.assertTrue(status_line.endswith("  phase prod"), status_line)

    def test_an_empty_value_prints_the_absent_token(self):
        self._state("", "explicit")
        run_line, status_line = self._lines()
        self.assertTrue(run_line.endswith("  phase -"), run_line)
        self.assertEqual(len(run_line), 55)
        self.assertEqual(len(status_line), 47)
        self.assertEqual(views.phase_label(None), "-")

    def test_a_forged_value_is_never_echoed(self):
        for forged in ("staging", "d" * 200, "ev\nil", "prod "):
            with self.subTest(value=forged[:12]):
                self._state(forged, "explicit")
                run_line, status_line = self._lines()
                self.assertEqual(len(views.runs_text(self.store).splitlines()), 1)
                self.assertNotIn(forged, run_line)
                self.assertNotIn(forged, status_line)
                self.assertIn("phase unknown", run_line)

    def test_the_mcp_tools_print_the_same_text(self):
        self._state("dev", "default")
        status = mcp._call_tool(str(self.root), "orchestration_status", {"run": self.run_id})
        self.assertEqual(status["content"][0]["text"],
                         "\n".join(views.status_lines(self.store, self.run_id)))
        listing = mcp._call_tool(str(self.root), "orchestration_list_runs", {})
        self.assertEqual(listing["content"][0]["text"], views.runs_text(self.store))

    def test_a_200_byte_value_adds_no_line(self):
        self._state("dev", "default")
        before = views.status_lines(self.store, self.run_id, recover=False)
        self._state("z" * 200, "explicit")
        after = views.status_lines(self.store, self.run_id, recover=False)
        self.assertEqual(len(before), len(after))


class RefusalTests(unittest.TestCase):
    """`AC-17`: five refusals, one channel each, none echoing its operand."""

    def setUp(self):
        self.root = workspace()
        self.addCleanup(shutil.rmtree, self.root, True)

    def test_the_membership_refusal_is_one_line_and_exit_two(self):
        code, out, err = run_cli(["create", "codex", "req", "--phase", "staging"], self.root)
        self.assertEqual(code, 2)
        self.assertEqual(out, "")
        self.assertEqual(err, "Error: --phase must be dev or prod.\n")
        self.assertEqual(len(err.strip()), 35)
        self.assertFalse((self.root / ".acp-orchestrator").exists())

    def test_a_200_byte_operand_is_not_echoed(self):
        code, out, err = run_cli(["create", "vibe", "req", "--phase", "q" * 200], self.root)
        self.assertEqual(code, 2)
        self.assertEqual(err, "Error: --phase must be dev or prod.\n")

    def test_the_fixed_phase_refusal_triggers_on_presence(self):
        for value in ("prod", "dev"):
            with self.subTest(phase=value):
                code, out, err = run_cli(
                    ["start", "0123456789ab", "--phase", value], self.root
                )
                self.assertEqual(code, 1)
                self.assertEqual(out, "")
                self.assertEqual(
                    err,
                    "Error: --phase is set when the run is created; "
                    "create a new run to change it.\n",
                )
                self.assertFalse((self.root / ".acp-orchestrator").exists())

    def test_the_operand_is_required_for_sandbox_run_and_forbidden_otherwise(self):
        for argv in (["issue-token", "--sandbox", "s", "sandbox_run"],
                     ["issue-token", "--sandbox", "s", "stop", "--phase", "prod"]):
            with self.subTest(argv=argv[2]):
                code, out, err = run_cli(argv, self.root)
                self.assertEqual(code, 2)
                self.assertEqual(
                    err,
                    "Error: --phase is required for sandbox_run and forbidden otherwise.\n",
                )
                self.assertFalse((self.root / ".acp-orchestrator").exists())

    def test_the_store_refusal_is_fixed_and_never_echoes(self):
        store = Store(self.root / ".acp-orchestrator")
        self.addCleanup(store.close)
        with self.assertRaises(WorkflowError) as caught:
            store.create("codex", "req", [("plan", [])], phase="staging")
        self.assertEqual(str(caught.exception), "phase must be dev or prod.")
        source = (REPO_ROOT / "orchestration" / "state.py").read_text(encoding="utf-8")
        self.assertNotIn("Unknown phase", source)


class HelpTests(unittest.TestCase):
    """`AC-18`: one help constant, one gloss, and no second spelling."""

    SIX = (
        ("create", "vibe"), ("create", "codex"),
        ("start",), ("sandbox", "run"), ("issue-token",),
    )

    def _parser(self, path):
        cli = main_module.parser()
        current = cli
        for name in path:
            action = next(a for a in current._actions if a.dest in ("action", "kind", "sandbox_action"))
            current = action.choices[name]
        return current

    def test_the_six_actions_share_one_help_string(self):
        helps = set()
        for path in self.SIX:
            parser = self._parser(path)
            action = next(a for a in parser._actions if a.dest == "phase")
            helps.add(action.help)
        self.assertEqual(helps, {main_module.PHASE_HELP})
        self.assertIn("dev (default)", main_module.PHASE_HELP)
        self.assertIn("prod", main_module.PHASE_HELP)
        self.assertIn("Refused on an existing run.", main_module.PHASE_HELP)
        self.assertIn("spent", main_module.PHASE_HELP)

    def test_list_and_status_carry_the_gloss(self):
        for path in (("list",), ("status",)):
            with self.subTest(command=path[0]):
                self.assertEqual(self._parser(path).description, main_module.PHASE_GLOSS)
        self.assertIn("phase -", main_module.PHASE_GLOSS)
        self.assertIn("phase unknown", main_module.PHASE_GLOSS)


class HelpWidthTests(unittest.TestCase):
    """`AC-30`: one pinned formatter, six pages byte-identical at 40/80/200."""

    SIX = (("create", "vibe"), ("create", "codex"),
           ("start",), ("sandbox", "run"), ("issue-token",))

    def test_every_parser_is_pinned(self):
        seen = []

        def walk(parser):
            seen.append(parser)
            for action in parser._actions:
                choices = getattr(action, "choices", None)
                if isinstance(choices, dict):
                    for child in choices.values():
                        walk(child)

        walk(main_module.parser())
        self.assertGreater(len(seen), 10)
        for parser in seen:
            self.assertIs(parser.formatter_class, main_module._PinnedFormatter)
        source = (REPO_ROOT / "orchestration" / "__main__.py").read_text(encoding="utf-8")
        self.assertEqual(source.count("formatter_class"), 1)

    def _help(self, argv, columns):
        environment = dict(os.environ, COLUMNS=str(columns))
        result = subprocess.run(
            [sys.executable, "-m", "orchestration", *argv, "--help"],
            capture_output=True, text=True, env=environment, cwd=str(REPO_ROOT),
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def test_the_six_pages_are_width_independent(self):
        for argv in self.SIX:
            with self.subTest(page="-".join(argv)):
                pages = [self._help(argv, columns) for columns in (40, 80, 200)]
                self.assertEqual(pages[0], pages[1])
                self.assertEqual(pages[1], pages[2])
                widest = max(len(line) for line in pages[1].splitlines())
                self.assertLessEqual(widest, 80)


class SandboxOperandTests(unittest.TestCase):
    """`AC-16b` and `AC-26`: the operand at both sites, bound to one token."""

    def setUp(self):
        self.root = workspace()
        self.addCleanup(shutil.rmtree, self.root, True)
        self.store = Store(self.root / ".acp-orchestrator")
        self.addCleanup(self.store.close)
        from orchestration import sandbox

        self.sandbox = sandbox
        self.store.add_sandbox("sb", self.root / "build" / "worktrees" / "sb", "HEAD")

    def _run(self, phase=None):
        recorded = {}

        def fake_create(store, kind, request, steps, phase=None):
            recorded.update(kind=kind, phase=phase)
            return "run-1"

        original = Store.create
        import unittest.mock as mock
        with mock.patch.object(Store, "create", fake_create), \
                mock.patch.object(self.sandbox, "agent_server_command",
                                  lambda kind: ["vibe-acp"]), \
                mock.patch.object(self.sandbox.agents_module, "mask_command", lambda c: c), \
                mock.patch.object(self.sandbox.Store, "grant_run_env",
                                  lambda *a, **k: None), \
                mock.patch.object(self.sandbox.Store, "register_worker_agent",
                                  lambda *a, **k: "agent-1"), \
                mock.patch.object(self.sandbox.Store, "set_sandbox_agent",
                                  lambda *a, **k: None):
            result = self.sandbox.sandbox_run(
                self.store, self.root, "sb", "a request", display=False, phase=phase,
                git=lambda *a, **k: "",
            )
        return recorded, result

    def test_the_cli_backed_site_forwards_the_operand(self):
        recorded, _ = self._run()
        self.assertIsNone(recorded["phase"], "no operand means the declared default")
        recorded, result = self._run(phase="prod")
        self.assertEqual(recorded["phase"], "prod")
        self.assertEqual(result["run_id"], "run-1")

    def test_the_mcp_site_forwards_the_token_phase(self):
        token = self.store.issue_sandbox_token("sb", "sandbox_run", phase="prod")
        with self.assertRaises(WorkflowError) as caught:
            self._run_via_mcp(token, "dev")
        self.assertEqual(str(caught.exception),
                         "--phase does not match the token issued for this sandbox run.")
        used = self.store.db.execute(
            "SELECT used FROM tokens WHERE run_id = 'sandbox:sb'").fetchone()[0]
        self.assertEqual(used, 1, "a mismatched phase spends the token")

    def _run_via_mcp(self, token, phase):
        import unittest.mock as mock
        with mock.patch.object(self.sandbox, "sandbox_run",
                               lambda *a, **k: {"run_id": "run-1", "agent_id": "a",
                                                "granted": []}):
            return mcp._apply_sandbox_mutating(
                str(self.root), "orchestration_sandbox_run",
                {"name": "sb", "request": "a request", "phase": phase, "token": token},
            )

    def test_a_matching_token_is_applied(self):
        token = self.store.issue_sandbox_token("sb", "sandbox_run", phase="prod")
        result = self._run_via_mcp(token, "prod")
        self.assertFalse(result["isError"])
        self.assertIn("run-1", result["content"][0]["text"])


class TokenBindingTests(unittest.TestCase):
    """`AC-26`: the token binds the phase; every other refusal changes nothing."""

    def setUp(self):
        self.root = workspace()
        self.addCleanup(shutil.rmtree, self.root, True)
        self.store = Store(self.root / ".acp-orchestrator")
        self.addCleanup(self.store.close)

    def _used(self, token):
        digest = state.hashlib.sha256(token.encode("utf-8")).hexdigest()
        row = self.store.db.execute("SELECT used FROM tokens WHERE id = ?", (digest,)).fetchone()
        return row["used"]

    def test_the_operand_is_required_and_forbidden_at_the_store(self):
        with self.assertRaises(WorkflowError) as caught:
            self.store.issue_sandbox_token("sb", "sandbox_run")
        self.assertEqual(str(caught.exception), "phase must be dev or prod.")
        with self.assertRaises(WorkflowError):
            self.store.issue_sandbox_token("sb", "sandbox_stop", phase="dev")

    def test_the_bound_value_lives_in_tokens_step(self):
        token = self.store.issue_sandbox_token("sb", "sandbox_run", phase="prod")
        digest = state.hashlib.sha256(token.encode("utf-8")).hexdigest()
        row = self.store.db.execute("SELECT step FROM tokens WHERE id = ?", (digest,)).fetchone()
        self.assertEqual(row["step"], "prod")
        other = self.store.issue_sandbox_token("sb", "sandbox_stop")
        digest = state.hashlib.sha256(other.encode("utf-8")).hexdigest()
        row = self.store.db.execute("SELECT step FROM tokens WHERE id = ?", (digest,)).fetchone()
        self.assertIsNone(row["step"])

    def test_a_mismatch_spends_the_token_and_changes_nothing_else(self):
        token = self.store.issue_sandbox_token("sb", "sandbox_run", phase="prod")
        before = self.store.db.execute("SELECT COUNT(*) FROM tokens").fetchone()[0]
        with self.assertRaises(WorkflowError) as caught:
            self.store.consume_sandbox_token(token, "sandbox_run", "sb", phase="dev")
        self.assertEqual(str(caught.exception),
                         "--phase does not match the token issued for this sandbox run.")
        self.assertEqual(self._used(token), 1)
        self.assertEqual(self.store.db.execute("SELECT COUNT(*) FROM tokens").fetchone()[0],
                         before)
        # The spend is committed, not rolled back: a second presentation is
        # refused as used, and the refusal sentence is the ordinary one.
        with self.assertRaises(WorkflowError) as second:
            self.store.consume_sandbox_token(token, "sandbox_run", "sb", phase="prod")
        self.assertEqual(str(second.exception),
                         "Invalid, expired, used, or mismatched token.")

    def test_a_matching_presentation_is_consumed(self):
        token = self.store.issue_sandbox_token("sb", "sandbox_run", phase="prod")
        summary = self.store.consume_sandbox_token(token, "sandbox_run", "sb", phase="prod")
        self.assertIn("consumed", summary)
        self.assertEqual(self._used(token), 1)

    def test_the_other_refusal_classes_leave_used_unchanged(self):
        wrong_action = self.store.issue_sandbox_token("sb", "sandbox_stop")
        with self.assertRaises(WorkflowError):
            self.store.consume_sandbox_token(wrong_action, "sandbox_run", "sb", phase="dev")
        self.assertEqual(self._used(wrong_action), 0)
        expired = self.store.issue_sandbox_token("sb", "sandbox_run", phase="prod")
        self.store.db.execute("UPDATE tokens SET expires = ? WHERE step = 'prod'",
                              ("2000-01-01T00:00:00+00:00",))
        self.store.db.commit()
        with self.assertRaises(WorkflowError):
            self.store.consume_sandbox_token(expired, "sandbox_run", "sb", phase="prod")
        self.assertEqual(self._used(expired), 0)
        with self.assertRaises(WorkflowError):
            self.store.consume_sandbox_token("not-a-token", "sandbox_run", "sb", phase="dev")

    def test_the_schema_is_required_and_enum_derived(self):
        tool = next(t for t in mcp.TOOLS if t["name"] == "orchestration_sandbox_run")
        schema = tool["inputSchema"]
        self.assertIn("phase", schema["required"])
        self.assertEqual(schema["properties"]["phase"]["enum"], list(PHASES))
        source = (REPO_ROOT / "orchestration" / "mcp.py").read_text(encoding="utf-8")
        self.assertNotIn('["dev", "prod"]', source)
        problem = mcp._validate_arguments(schema, {
            "name": "sb", "request": "a request", "phase": "dev", "bogus": 1,
        })
        self.assertEqual(problem, "Unknown argument 'bogus'.")
        problem = mcp._validate_arguments(schema, {
            "name": "sb", "request": "a request", "phase": "staging",
        })
        self.assertIn("must be one of", problem)


if __name__ == "__main__":
    unittest.main()
