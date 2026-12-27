"""The sandbox spawn environment: default-deny allowlist, run-scoped display grant.

`T2c` (plan §3, §4.8) closes three things that were prose before it, and the
containment guard those three route through carries its own refusals:

* **the allowlist is handed to the spawn, not reported.** The evidence is the
  child's own environment: a real child is started through the console's own
  transport with a sentinel variable set in the parent, the child writes its
  environment down, and the assertion is **set equality** - the child's keys are
  exactly `sandbox.ENV_ALLOWLIST` (intersected with the parent) union the run's
  display grant. A child that inherited the full environment fails the same
  predicate, and that defect is planted here to prove the predicate is
  sensitive;
* **the grant is run-scoped** (`OD-17`, spec §19.1): `sandbox run --display`
  records it against the run id, the start call site hands it, and the store
  deletes it when the run ends. `tests/test_orchestration_state.py` owns the
  store's half of that lifecycle; this module owns the seams that pass it on -
  both `sandbox_run` callers (the CLI and the MCP tool) and `execute_step`;
* **the display refusal is defined** (ITSO `IT-5`): a `:N` value is a local unix
  socket, the three loopback forms are forwarded displays the grant carries,
  any other host is refused, a malformed value is refused, the refusal never
  repeats the value, and it reaches the console as one `Error: ` line with exit
  `1` (spec §5.2 item 16);
* **the containment guard refuses** (`OBS-2`, spec §19.1): `resolve_contained`
  rejects a path outside `build/worktrees/` and a path that resolves elsewhere,
  and an escaping managed sandbox row fails the step at `execute_step`'s start
  call site before any backend is constructed. The symlink branch is reached by
  patching `os.path.realpath` in the sandbox module's namespace: this host grants
  no symlink privilege, and the branch is one comparison of two strings.

Honest limits, stated where the checks are: the child is a Python fixture, not
`vibe-acp` or `codex app-server`; no real X server, no real `ssh -X` session and
no real Wayland compositor exist here, so the matrix is asserted on the
classifier and on the grant it builds, never on a rendered window.
"""

import contextlib
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

import support  # noqa: F401  (the hermetic base, `R-OG-45.4`)
from orchestration.acp import NO_SELF_UPDATE  # noqa: E402
from orchestration import __main__ as main_module  # noqa: E402
from orchestration import mcp, sandbox  # noqa: E402
from orchestration.backends import AGENT_STEPS, Codex  # noqa: E402
from orchestration.state import Store, WorkflowError  # noqa: E402

AUTHORITY = REPO_ROOT / "old_spec" / "acpgen_and_monitor.spec"
SANDBOX_SECTION = "## 19. Dev sandboxes over ACP"
ALLOWLIST_OPEN = "The normative allowlist (`sandbox.ENV_ALLOWLIST`) is exactly:"
ALLOWLIST_CLOSE = "any other variable to it is a defect"
SENTINEL = "ACP_SANDBOX_LEAK_SENTINEL"
CHILD_SCRIPT = (
    "import json, os, sys\n"
    "with open(sys.argv[1], 'w', encoding='utf-8') as handle:\n"
    "    json.dump(dict(os.environ), handle)\n"
)

# The same child, recording its own working directory: the evidence for §19.1's
# `cwd` sentence, measured on the child rather than on the value handed to it.
CWD_CHILD_SCRIPT = (
    "import os, sys\n"
    "with open(sys.argv[1], 'w', encoding='utf-8') as handle:\n"
    "    handle.write(os.getcwd())\n"
)
# A distinctive value for the "never echoed" checks: a host, a port and a
# user-ish prefix, so a refusal that leaked any part of it is visible.
REMOTE_DISPLAY = "evil.example.invalid:5555"
# The two refusals `sandbox.resolve_contained` raises (spec §19.1, OBS-2). Written
# here as the operator-facing sentences rather than read back out of the module:
# the guard's own wording is part of what the checks below measure.
SYMLINK_REFUSAL = "The sandbox path involves a symlink."
ESCAPE_REFUSAL = "The sandbox path escapes build/worktrees/."


def parent_environment(**overrides):
    """A synthetic console environment: the allowlist, a sentinel, a display."""
    environ = {
        "PATH": os.environ.get("PATH", ""),
        "HOME": "/home/operator",
        "SYSTEMROOT": os.environ.get("SYSTEMROOT", "C:\\Windows"),
        "SYSTEMDRIVE": os.environ.get("SYSTEMDRIVE", "C:"),
        SENTINEL: "leak-me",
        "DISPLAY": ":0",
        "XAUTHORITY": "/home/operator/.Xauthority",
        "ODT_PASSWORD": "hunter2",
    }
    environ.update(overrides)
    return environ


def child_environment(env):
    """Start a real child with ``env`` and return the environment it reports.

    The child is reached through the console's own backend class, so the path
    under test is `execute_step` -> backend -> `AcpTransport` -> `Popen`, and the
    fixture is the child's record of its own environment rather than a list the
    console printed.
    """
    directory = Path(tempfile.mkdtemp(prefix="child-env-"))
    recorded = directory / "env.json"
    command = [sys.executable, "-c", CHILD_SCRIPT, str(recorded)]
    try:
        with Codex(Path.cwd(), command=command, env=env) as agent:
            agent.process.wait(timeout=60)
        reported = json.loads(recorded.read_text(encoding="utf-8"))
    finally:
        shutil.rmtree(directory, ignore_errors=True)
    # The interpreter itself adds `LC_CTYPE` to a child started in the C locale
    # (PEP 538), a host-locale fact the console did not hand it (`R-OG-45.4`).
    if "LC_CTYPE" not in (env or {}):
        reported.pop("LC_CTYPE", None)
    return reported


def sandbox_section(text):
    """The lines of the authority's Part A §19, from its heading to the next one."""
    lines = text.splitlines()
    start = next(
        index for index, line in enumerate(lines) if line.startswith(SANDBOX_SECTION)
    )
    end = next(
        index for index in range(start + 1, len(lines)) if lines[index].startswith("## ")
    )
    return "\n".join(lines[start:end])


def allowlist_sentence(section):
    """The static allowlist sentence of §19.1: what may be inherited."""
    opening = section.index(ALLOWLIST_OPEN)
    closing = section.index(ALLOWLIST_CLOSE, opening)
    return section[opening:closing]


def allowlist_display_names(section):
    """The display variables the allowlist sentence still names."""
    sentence = allowlist_sentence(section)
    return {name for name in sandbox.DISPLAY_VARIABLES if name in sentence}


def states(section, phrase):
    """True when ``phrase`` occurs in ``section``, whatever its line wrapping.

    The authority is wrapped prose, so a phrase that spans a line break must not
    make a text assertion fail for a reason that has nothing to do with its
    meaning. Both sides are whitespace-collapsed before the comparison.
    """
    return " ".join(phrase.split()) in " ".join(section.split())


class ChildEnvironmentTests(unittest.TestCase):
    """The allowlist is handed to the spawn: the child's own keys are the evidence."""

    def test_child_environment_without_a_grant(self):
        parent = parent_environment()
        env = sandbox.spawn_env(None, parent)
        child = child_environment(env)
        # `R-OG-79.6`: every client start also switches the client's self-update off.
        expected = {name for name in parent if name in sandbox.ENV_ALLOWLIST} | set(NO_SELF_UPDATE)
        self.assertEqual(
            set(child), expected, "the child must inherit the allowlist and nothing else"
        )
        self.assertIn("PATH", child)
        self.assertNotIn(SENTINEL, child)
        self.assertNotIn("DISPLAY", child)
        self.assertNotIn("XAUTHORITY", child)
        self.assertNotIn("ODT_PASSWORD", child)

    def test_child_environment_with_a_grant(self):
        parent = parent_environment()
        grant = sandbox.display_grant(parent)
        self.assertEqual(
            grant, {"DISPLAY": ":0", "XAUTHORITY": "/home/operator/.Xauthority"}
        )
        child = child_environment(sandbox.spawn_env(grant, parent))
        expected = ({name for name in parent if name in sandbox.ENV_ALLOWLIST} | set(grant)
                    | set(NO_SELF_UPDATE))
        self.assertEqual(
            set(child),
            expected,
            "the child's keys must be the allowlist union the granted set",
        )
        self.assertEqual(child["DISPLAY"], ":0")
        self.assertEqual(child["XAUTHORITY"], "/home/operator/.Xauthority")
        self.assertIn("PATH", child)
        self.assertNotIn(SENTINEL, child)

    def test_the_equality_rejects_a_child_that_inherited_everything(self):
        """Planted violation: full inheritance is exactly what the assertion refuses."""
        parent = parent_environment()
        child = child_environment(dict(parent))
        expected = {name for name in parent if name in sandbox.ENV_ALLOWLIST}
        self.assertNotEqual(
            set(child),
            expected,
            "a child that inherited the console's environment must fail the same check",
        )
        self.assertIn(SENTINEL, child)


class DisplayMatrixTests(unittest.TestCase):
    """ITSO `IT-5`: the refusal is defined, case by case, and echoes no value."""

    def test_the_matrix(self):
        cases = {
            ":0": sandbox.LOCAL_DISPLAY,
            ":99": sandbox.LOCAL_DISPLAY,
            "localhost:10": sandbox.FORWARDED_DISPLAY,
            "127.0.0.1:10": sandbox.FORWARDED_DISPLAY,
            "[::1]:10.0": sandbox.FORWARDED_DISPLAY,
            "LOCALHOST:11": sandbox.FORWARDED_DISPLAY,
            ":0.0": sandbox.LOCAL_DISPLAY,
            "localhost:10.0": sandbox.FORWARDED_DISPLAY,
        }
        for value, expected in cases.items():
            with self.subTest(value=value):
                self.assertEqual(sandbox.classify_display(value), expected)

    def test_a_non_local_host_is_refused(self):
        with self.assertRaises(WorkflowError) as caught:
            sandbox.classify_display(REMOTE_DISPLAY)
        self.assertEqual(str(caught.exception), sandbox.REFUSED_DISPLAY)

    def test_a_malformed_value_is_refused(self):
        for value in ("", "host", "localhost:", ":x", "::", "[::1]", "host:1.2.3"):
            with self.subTest(value=value):
                with self.assertRaises(WorkflowError) as caught:
                    sandbox.classify_display(value)
                self.assertEqual(str(caught.exception), sandbox.MALFORMED_DISPLAY)

    def test_the_refusal_repeats_no_part_of_the_value(self):
        for value in (REMOTE_DISPLAY, "10.20.30.40:7"):
            with self.subTest(value=value):
                with self.assertRaises(WorkflowError) as caught:
                    sandbox.classify_display(value)
                message = str(caught.exception)
                self.assertNotIn(value, message)
                for part in value.replace("[", "").replace("]", "").split(":"):
                    if part:
                        self.assertNotIn(part, message, "no part of the value may be echoed")

    def test_the_refusal_is_one_short_line(self):
        for constant in (sandbox.REFUSED_DISPLAY, sandbox.MALFORMED_DISPLAY):
            with self.subTest(constant=constant):
                self.assertNotIn("\n", constant)
                self.assertNotIn("Error: ", constant, "the console adds the prefix")
                self.assertLessEqual(
                    len("Error: " + constant), 80, "spec §5.2 item 8 is a soft 80-column budget"
                )

    def test_a_refused_display_grants_nothing(self):
        with self.assertRaises(WorkflowError):
            sandbox.display_grant(parent_environment(DISPLAY=REMOTE_DISPLAY))


class GrantContentsTests(unittest.TestCase):
    """Which variables a grant carries, and which it refuses to carry."""

    def test_xauthority_needs_an_explicit_display_grant(self):
        self.assertEqual(
            sandbox.display_grant({"XAUTHORITY": "/home/operator/.Xauthority"}), {}
        )
        self.assertEqual(
            sandbox.display_grant(
                {"XAUTHORITY": "/home/operator/.Xauthority", "WAYLAND_DISPLAY": "wayland-0"}
            ),
            {"WAYLAND_DISPLAY": "wayland-0", "XAUTHORITY": "/home/operator/.Xauthority"},
        )

    def test_no_display_and_no_grant_has_no_fallback(self):
        self.assertEqual(sandbox.display_grant({}), {})
        self.assertEqual(sandbox.spawn_env({}, {"PATH": "/usr/bin"}), {"PATH": "/usr/bin"})

    def test_the_residue_is_named(self):
        """`WAYLAND_DISPLAY` is granted without `XDG_RUNTIME_DIR`, on purpose."""
        grant = sandbox.display_grant({"WAYLAND_DISPLAY": "wayland-0", "XDG_RUNTIME_DIR": "/run"})
        self.assertEqual(grant, {"WAYLAND_DISPLAY": "wayland-0"})
        self.assertNotIn("XDG_RUNTIME_DIR", grant)
        self.assertIn("XDG_RUNTIME_DIR", sandbox_section(AUTHORITY.read_text(encoding="utf-8")))

    def test_no_display_variable_is_a_static_allowlist_entry(self):
        self.assertEqual(set(sandbox.ENV_ALLOWLIST) & set(sandbox.DISPLAY_VARIABLES), set())
        self.assertEqual(
            sandbox.minimal_env({name: "x" for name in sandbox.DISPLAY_VARIABLES}), {}
        )

    def test_a_grant_outside_the_display_set_is_refused(self):
        """Planted violation: a tampered grant row must not become an inheritance."""
        with self.assertRaises(WorkflowError) as caught:
            sandbox.spawn_env({"ODT_PASSWORD": "hunter2"}, {"PATH": "/usr/bin"})
        self.assertEqual(str(caught.exception), sandbox.GRANT_REFUSAL)
        self.assertNotIn("hunter2", str(caught.exception))
        self.assertNotIn("ODT_PASSWORD", str(caught.exception))


class AuthorityTextTests(unittest.TestCase):
    """The §19 amendment: the static entry is struck, the run-scoped grant written."""

    def setUp(self):
        self.text = AUTHORITY.read_text(encoding="utf-8")
        self.section = sandbox_section(self.text)

    def test_the_allowlist_sentence_names_no_display_variable(self):
        self.assertEqual(allowlist_display_names(self.section), set())

    def test_the_predicate_notices_a_planted_static_entry(self):
        """Planted violation: re-insert `DISPLAY` into the sentence and it reddens."""
        planted = self.section.replace(
            ALLOWLIST_CLOSE, "plus `DISPLAY`, `XAUTHORITY`; " + ALLOWLIST_CLOSE, 1
        )
        self.assertNotEqual(planted, self.section)
        self.assertEqual(allowlist_display_names(planted), {"DISPLAY", "XAUTHORITY"})

    def test_the_grant_is_written_where_the_allowlist_was(self):
        for phrase in (
            "The display grant is run-scoped, never an allowlist entry",
            "`run_env`",
            "deletes it when the run ends",
            '`sandbox run NAME "REQUEST" --display`',
            "`XAUTHORITY` is granted only together with an explicit display grant",
            "The allowlist is **handed to the spawn**, not reported",
        ):
            with self.subTest(phrase=phrase):
                self.assertTrue(states(self.section, phrase), phrase)

    def test_the_refusal_is_written(self):
        for phrase in (
            "forwarded displays",
            "any other host is refused",
            "never repeats the value",
            "exits `1` as §5.2 item 16 requires",
            "`N` or `N.M`",
        ):
            with self.subTest(phrase=phrase):
                self.assertTrue(states(self.section, phrase), phrase)

    def test_the_test_sentence_is_written(self):
        for phrase in (
            "the test asserts **set equality**",
            "granted and not granted",
            "sentinel",
            "to be gone when the run ends",
        ):
            with self.subTest(phrase=phrase):
                self.assertTrue(states(self.section, phrase), phrase)


class SandboxRunGrantTests(unittest.TestCase):
    """`sandbox_run` records the grant for one run, and a refusal creates nothing."""

    def setUp(self):
        self.workspace = Path(tempfile.mkdtemp(prefix="sandbox-workspace-"))
        self.addCleanup(shutil.rmtree, self.workspace, True)
        (self.workspace / "AGENTS.md").write_text("# fixture\n", encoding="utf-8")
        self.path = self.workspace / "build" / "worktrees" / "sb"
        self.path.mkdir(parents=True)
        self.store = Store(self.workspace / ".acp-orchestrator")
        self.addCleanup(self.store.close)
        self.store.add_sandbox("sb", self.path, "HEAD")

    def _run(self, **kwargs):
        with unittest.mock.patch.object(
            sandbox, "agent_server_command", return_value=["fake-agent", "--stdio"]
        ), unittest.mock.patch.object(sandbox, "default_agent_kind", return_value="codex"):
            return sandbox.sandbox_run(self.store, self.workspace, "sb", "a request", **kwargs)

    def test_the_grant_is_recorded_against_the_run_and_reported(self):
        with unittest.mock.patch.dict(os.environ, {"DISPLAY": ":0"}, clear=False):
            result = self._run(display=True)
        self.assertEqual(result["granted"], ["DISPLAY"])
        self.assertEqual(self.store.run_env(result["run_id"]), {"DISPLAY": ":0"})

    def test_a_run_without_the_request_records_no_grant(self):
        with unittest.mock.patch.dict(os.environ, {"DISPLAY": ":0"}, clear=False):
            result = self._run()
        self.assertEqual(result["granted"], [])
        self.assertEqual(self.store.run_env(result["run_id"]), {})

    def test_the_grant_is_gone_when_the_run_ends(self):
        with unittest.mock.patch.dict(os.environ, {"DISPLAY": ":0"}, clear=False):
            result = self._run(display=True)
        run_id = result["run_id"]
        while (current := self.store.current(run_id)) is not None:
            if current["name"] == "approval":
                self.store.approve(run_id)
                continue
            _step, attempt_id = self.store.claim(run_id)
            self.store.finish(run_id, attempt_id, "passed", "done")
        self.assertEqual(self.store.run_env(run_id), {})

    def test_a_refused_display_starts_no_run(self):
        with unittest.mock.patch.dict(os.environ, {"DISPLAY": REMOTE_DISPLAY}, clear=False):
            with self.assertRaises(WorkflowError):
                self._run(display=True)
        self.assertEqual(self.store.list_runs(), [])
        self.assertIsNone(self.store.get_sandbox("sb")["run_id"])


class StartCallSiteTests(unittest.TestCase):
    """`execute_step` hands the run's grant to the backend, and nothing else does."""

    class RecordingBackend:
        """The backend seam: records the environment it was constructed with."""

        calls = []

        def __init__(self, workspace, command=None, transcript=None, env=None):
            self.workspace = workspace
            self.command = command or ["fake-agent"]
            self.env = env
            self.last_questions = []
            self.process = type("Process", (), {"pid": None})()
            StartCallSiteTests.RecordingBackend.calls.append(self)

        def __enter__(self):
            return self

        def __exit__(self, *_exc):
            return False

        def start_or_resume(self, previous_session, write):
            return "session-1"

        def run(self, session_id, prompt, stopped, record_turn):
            record_turn("turn-1")
            return "passed", "done"

    def setUp(self):
        self.RecordingBackend.calls = []
        self.workspace = Path(tempfile.mkdtemp(prefix="start-site-"))
        self.addCleanup(shutil.rmtree, self.workspace, True)
        self.store = Store(self.workspace / ".acp-orchestrator")
        self.addCleanup(self.store.close)

    def _execute(self, sandbox_row=None, grant=None):
        run_id = self.store.create("codex", "a request", [(name, []) for name in AGENT_STEPS])
        if sandbox_row is not None:
            self.store.add_sandbox(sandbox_row, self.workspace / "build" / "worktrees" / "sb",
                                   "HEAD")
            self.store.set_sandbox_agent(sandbox_row, None, run_id)
        if grant is not None:
            self.store.grant_run_env(run_id, grant)
        step, attempt_id = self.store.claim(run_id)
        with unittest.mock.patch.object(main_module, "Codex", self.RecordingBackend):
            status, _result, _questions = main_module.execute_step(
                self.store, self.workspace, self.store.run(run_id), step, attempt_id
            )
        self.assertEqual(status, "passed")
        return self.RecordingBackend.calls[-1].env

    def test_a_sandbox_run_is_handed_the_allowlist_and_its_grant(self):
        env = self._execute(sandbox_row="sb", grant={"DISPLAY": ":0"})
        expected = {name for name in os.environ if name in sandbox.ENV_ALLOWLIST}
        self.assertEqual(set(env), expected | {"DISPLAY"})
        self.assertEqual(env["DISPLAY"], ":0")

    def test_a_sandbox_run_without_a_grant_is_handed_the_allowlist_only(self):
        env = self._execute(sandbox_row="sb")
        expected = {name for name in os.environ if name in sandbox.ENV_ALLOWLIST}
        self.assertEqual(set(env), expected)
        self.assertNotIn("DISPLAY", env)

    def test_a_run_that_is_not_a_sandbox_run_keeps_the_console_environment(self):
        """Only sandbox runs are default-deny; the console's own runs inherit."""
        env = self._execute()
        self.assertIsNone(env)

    def test_a_sandbox_run_hands_the_backend_the_sandbox_worktree(self):
        """§19.1: the child's `cwd` is the sandbox path, not the console's."""
        self._execute(sandbox_row="sb")
        expected = sandbox.resolve_contained(
            self.workspace, self.workspace / "build" / "worktrees" / "sb")
        self.assertEqual(self.RecordingBackend.calls[-1].workspace, expected)
        self.assertNotEqual(self.RecordingBackend.calls[-1].workspace, self.workspace)

    def test_an_ordinary_run_hands_the_backend_the_console_workspace(self):
        self._execute()
        self.assertEqual(self.RecordingBackend.calls[-1].workspace, self.workspace)


class ChildWorkingDirectoryTests(unittest.TestCase):
    """The child's own `cwd`, recorded by the child, through `execute_step`.

    The seam above proves which path `execute_step` hands over; this class proves
    the backend starts the child in it, so the two halves of §19.1's sentence are
    measured separately and neither can pass on the other's strength alone.
    """

    class CwdRecordingCodex(Codex):
        """The real backend and the real transport; only the session layer is stubbed."""

        recorded = None
        directory = None

        def __init__(self, workspace, command=None, transcript=None, env=None):
            directory = Path(tempfile.mkdtemp(prefix="child-cwd-"))
            type(self).directory = directory
            type(self).recorded = directory / "cwd.txt"
            super().__init__(workspace, command=[sys.executable, "-c", CWD_CHILD_SCRIPT,
                                                 str(type(self).recorded)],
                             transcript=transcript, env=env)

        def start_or_resume(self, previous_session, write):
            return "session-1"

        def run(self, session_id, prompt, stopped, record_turn):
            self.process.wait(timeout=60)
            record_turn("turn-1")
            return "passed", "done"

    def setUp(self):
        self.workspace = Path(tempfile.mkdtemp(prefix="child-cwd-workspace-"))
        self.addCleanup(shutil.rmtree, self.workspace, True)
        self.store = Store(self.workspace / ".acp-orchestrator")
        self.addCleanup(self.store.close)

    def _execute(self, sandbox_name=None):
        run_id = self.store.create("codex", "a request", [(name, []) for name in AGENT_STEPS])
        if sandbox_name is not None:
            worktree = self.workspace / "build" / "worktrees" / sandbox_name
            worktree.mkdir(parents=True, exist_ok=True)  # as `sandbox create` would
            self.store.add_sandbox(sandbox_name, worktree, "HEAD")
            self.store.set_sandbox_agent(sandbox_name, None, run_id)
        step, attempt_id = self.store.claim(run_id)
        with unittest.mock.patch.object(main_module, "Codex", self.CwdRecordingCodex):
            status, result, _questions = main_module.execute_step(
                self.store, self.workspace, self.store.run(run_id), step, attempt_id
            )
        self.assertEqual(status, "passed", result)
        self.addCleanup(shutil.rmtree, self.CwdRecordingCodex.directory, True)
        return Path(self.CwdRecordingCodex.recorded.read_text(encoding="utf-8").strip())

    def test_a_sandbox_run_starts_the_child_in_the_sandbox_worktree(self):
        recorded = self._execute(sandbox_name="sb")
        expected = sandbox.resolve_contained(
            self.workspace, self.workspace / "build" / "worktrees" / "sb")
        self.assertEqual(recorded, Path(expected).resolve())
        self.assertNotEqual(recorded, Path(self.workspace).resolve(),
                            "the console workspace is what the defect used to hand over")

    def test_an_ordinary_run_starts_the_child_in_the_console_workspace(self):
        recorded = self._execute()
        self.assertEqual(recorded, Path(self.workspace).resolve())


class ResolveContainedRefusalTests(unittest.TestCase):
    """The two refusals of `resolve_contained`, the guard the `cwd` fix routes through.

    `ChildWorkingDirectoryTests` proves *which* path the start call site hands the
    child; this class proves the guard that path passes through refuses. The
    symlink branch is reached by patching `os.path.realpath` **inside the sandbox
    module's namespace** instead of creating a symlink: this host grants no
    symlink privilege, and the branch itself is one comparison of two strings, so
    the patch is the deterministic way to reach it.
    """

    def setUp(self):
        self.workspace = Path(tempfile.mkdtemp(prefix="contained-workspace-"))
        self.addCleanup(shutil.rmtree, self.workspace, True)
        self.contained = self.workspace / "build" / "worktrees" / "sb"
        self.contained.mkdir(parents=True)
        self.elsewhere = self.workspace / "elsewhere"
        self.elsewhere.mkdir()

    def test_a_contained_path_is_returned_resolved(self):
        """Positive control: the two refusals below are selective, not a blanket refusal."""
        resolved = sandbox.resolve_contained(self.workspace, self.contained)
        self.assertEqual(resolved, Path(os.path.realpath(self.contained)))
        self.assertEqual(resolved.name, "sb")

    def test_a_path_outside_build_worktrees_is_refused(self):
        cases = {
            "the worktrees parent": self.workspace / "build",
            "a sibling of build/": self.elsewhere,
            "the console workspace": self.workspace,
        }
        for label, path in cases.items():
            with self.subTest(path=label):
                with self.assertRaises(WorkflowError) as caught:
                    sandbox.resolve_contained(self.workspace, path)
                self.assertEqual(str(caught.exception), ESCAPE_REFUSAL)

    def test_a_path_that_resolves_elsewhere_is_refused(self):
        real_realpath = os.path.realpath
        target = str(self.contained)

        def diverted(path, *args, **kwargs):
            """Honest for every path but the sandbox's, which it reports resolved."""
            if str(path) == target:
                return str(self.elsewhere)
            return real_realpath(path, *args, **kwargs)

        with unittest.mock.patch.object(sandbox.os.path, "realpath", diverted):
            with self.assertRaises(WorkflowError) as caught:
                sandbox.resolve_contained(self.workspace, self.contained)
        self.assertEqual(str(caught.exception), SYMLINK_REFUSAL)
        # The patch is what diverted, not a broken fixture: the same call is served
        # once the patch is gone, so the branch above is the symlink comparison.
        self.assertEqual(sandbox.resolve_contained(self.workspace, self.contained),
                         Path(real_realpath(self.contained)))


class StartCallSiteContainmentTests(unittest.TestCase):
    """The refusal leaves `execute_step`'s start call site for a managed sandbox row.

    Reachable without a live agent, a network or a database: the sandbox row is a
    registry row, and the guard runs before the backend is constructed - so a
    `NeverConstructedBackend` is the assertion that nothing was started.
    """

    class NeverConstructedBackend:
        """No backend for a refused sandbox path: constructing one fails the test."""

        def __init__(self, *_args, **_kwargs):
            raise AssertionError("the backend was constructed before the guard refused")

    def setUp(self):
        self.workspace = Path(tempfile.mkdtemp(prefix="contained-start-"))
        self.addCleanup(shutil.rmtree, self.workspace, True)
        self.elsewhere = self.workspace / "elsewhere"
        self.elsewhere.mkdir()
        self.store = Store(self.workspace / ".acp-orchestrator")
        self.addCleanup(self.store.close)

    def _execute(self, sandbox_path):
        run_id = self.store.create("codex", "a request", [(name, []) for name in AGENT_STEPS])
        self.store.add_sandbox("sb", sandbox_path, "HEAD")
        self.store.set_sandbox_agent("sb", None, run_id)
        step, attempt_id = self.store.claim(run_id)
        with unittest.mock.patch.object(main_module, "Codex", self.NeverConstructedBackend):
            return main_module.execute_step(self.store, self.workspace,
                                            self.store.run(run_id), step, attempt_id)

    def test_an_escaping_sandbox_row_fails_the_step_with_the_refusal(self):
        status, result, questions = self._execute(self.elsewhere)
        self.assertEqual(status, "failed")
        self.assertEqual(result, ESCAPE_REFUSAL)
        self.assertEqual(questions, [])


class ConsoleRefusalTests(unittest.TestCase):
    """The refusal reaches the operator as one `Error: ` line, exit 1 (spec §5.2 item 16)."""

    def setUp(self):
        self.workspace = Path(tempfile.mkdtemp(prefix="refusal-workspace-"))
        self.addCleanup(shutil.rmtree, self.workspace, True)
        (self.workspace / "AGENTS.md").write_text("# fixture\n", encoding="utf-8")
        (self.workspace / "build" / "worktrees" / "sb").mkdir(parents=True)
        self.store = Store(self.workspace / ".acp-orchestrator")
        self.store.add_sandbox("sb", self.workspace / "build" / "worktrees" / "sb", "HEAD")
        self.store.close()

    def test_a_refused_display_prints_one_line_and_exits_one(self):
        stdout = io.StringIO()
        stderr = io.StringIO()
        with unittest.mock.patch.dict(os.environ, {"DISPLAY": REMOTE_DISPLAY}, clear=False):
            with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
                code = main_module.main(
                    ["sandbox", "run", "sb", "a request", "--display"],
                    workspace=self.workspace,
                )
        self.assertEqual(code, 1)
        lines = [line for line in stderr.getvalue().splitlines() if line]
        self.assertEqual(len(lines), 1, stderr.getvalue())
        self.assertTrue(lines[0].startswith("Error: "), lines[0])
        self.assertNotIn(REMOTE_DISPLAY, lines[0])
        self.assertNotIn("evil.example.invalid", lines[0])
        self.assertNotIn("5555", lines[0])
        self.assertEqual(stdout.getvalue(), "", "a refusal prints no result line")

    def test_the_flag_parses_and_defaults_to_deny(self):
        cli = main_module.parser()
        self.assertTrue(
            cli.parse_args(["sandbox", "run", "sb", "a request", "--display"]).display
        )
        self.assertFalse(cli.parse_args(["sandbox", "run", "sb", "a request"]).display)


class McpCallerTests(unittest.TestCase):
    """`mcp.py`'s second `sandbox_run` caller passes the grant request through."""

    def setUp(self):
        self.workspace = Path(tempfile.mkdtemp(prefix="mcp-sandbox-"))
        self.addCleanup(shutil.rmtree, self.workspace, True)

    def _token(self, phase="dev"):
        store = Store(self.workspace / ".acp-orchestrator")
        try:
            return store.issue_sandbox_token("sb", "sandbox_run", phase=phase)
        finally:
            store.close()

    def test_the_flag_reaches_sandbox_run(self):
        recorded = {}

        def fake_run(store, workspace, name, request, display=False, phase=None, git=None):
            recorded.update(name=name, request=request, display=display, phase=phase)
            return {"run_id": "run-1", "agent_id": "agent-1", "granted": ["DISPLAY"]}

        with unittest.mock.patch.object(sandbox, "sandbox_run", fake_run):
            for extra, expected in (({"display": True}, True), ({}, False)):
                with self.subTest(display=expected):
                    arguments = {"name": "sb", "request": "a request", "phase": "dev",
                                 "token": self._token(), **extra}
                    result = mcp._apply_sandbox_mutating(
                        str(self.workspace), "orchestration_sandbox_run", arguments
                    )
                    self.assertFalse(result["isError"])
                    self.assertEqual(recorded["display"], expected)
                    self.assertEqual(recorded["phase"], "dev")

    def test_the_tool_schema_declares_a_boolean(self):
        tool = next(
            entry for entry in mcp.TOOLS if entry["name"] == "orchestration_sandbox_run"
        )
        self.assertEqual(tool["inputSchema"]["properties"]["display"]["type"], "boolean")
        self.assertNotIn("display", tool["inputSchema"]["required"])
        problem = mcp._validate_arguments(tool["inputSchema"], {
            "name": "sb", "request": "a request", "phase": "dev", "display": "yes",
        })
        self.assertEqual(problem, "Argument 'display' must be a boolean.")


if __name__ == "__main__":
    unittest.main()
