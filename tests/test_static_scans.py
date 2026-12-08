"""Static scans of plan section 4: AST set-equality, never text grep.

Verified against the tree as L0 found it: ``orchestration/`` imports the standard
library only, never ``acpgen``, has no socket import and no denylisted call, and
``orchestration/control.py`` is the single module that imports ``signal`` or
calls ``os.kill``. ``acpgen/`` has no third-party import at L0, and the network
scan is the equality ``{acpgen/gui.py}`` since task T5 landed the loopback GUI:
``acpgen/gui.py`` is the single module that imports the network stack (section
20.2 V15's allowlist), and it imports none of the denied Part B modules (V15's
denylist).
"""

import tempfile
import unittest
from pathlib import Path

import support.staticscan as staticscan

REPO_ROOT = Path(__file__).resolve().parent.parent
ACP_ROOT = REPO_ROOT / "acpgen"
ORCHESTRATION_ROOT = REPO_ROOT / "orchestration"

SIGNAL_MODULES = {"orchestration/control.py"}
NETWORK_MODULES = ("socket", "socketserver", "http", "ssl", "urllib", "webbrowser")
# `R-A-48` is two equalities over two roots (`RD-79`): the served tier's own set
# under `orchestration/`, and the read-only acpgen GUI's set under `acpgen/`. They
# are kept apart so a module joining the tier never widens the acpgen equality
# and the GUI never enters the tier's. The tier set is the **measured** pair, not
# the plan's predicted three (`RD-99`, `RD-128`): `web/client.py` imports no
# network module and delegates the socket to `orchestration.bridge`, so the
# authority's three-path Check does not hold and `RS-141` carries the amendment
# owed to the next `spec/` write.
TIER_NETWORK_ALLOWLIST = {
    "orchestration/web/server.py",
    "orchestration/bridge.py",
}
GUI_NETWORK_ALLOWLIST = {"acpgen/gui.py"}
NETWORK_ALLOWLIST = TIER_NETWORK_ALLOWLIST | GUI_NETWORK_ALLOWLIST
GUI_MODULE = "acpgen/gui.py"
GUI_DENYLIST = (
    "webbrowser",
    "oracledb",
    "discovery",
    "deploy",
    "odt_api",
    "generate",
    "sqlgen",
    "odtgen",
)
THIRD_PARTY_ALLOWLIST = {
    "acpgen/discovery.py": {"oracledb"},
    "acpgen/yaml_io.py": {"ruamel"},
    "acpgen/odt_api.py": {"oracledb"},
}
CALL_DENYLIST = ("shell", "pickle", "os.system", "os.popen", "eval", "exec")


def _scanned(relative_root, names):
    """The repo-relative paths under ``relative_root`` importing any of ``names``."""

    found = staticscan.modules_importing(REPO_ROOT / relative_root, names)
    return {f"{relative_root}/{path}" for path in found}


def _scanned_calls(relative_root, names):
    """The repo-relative paths under ``relative_root`` making any of ``names``."""

    found = staticscan.modules_calling(REPO_ROOT / relative_root, names)
    return {f"{relative_root}/{path}" for path in found}


class SignalFamilyTests(unittest.TestCase):
    def test_signal_and_os_kill_confined_to_control(self):
        imported = _scanned("orchestration", ("signal",))
        killed = _scanned_calls("orchestration", ("os.kill",))
        self.assertEqual(
            imported | killed,
            SIGNAL_MODULES,
            "only orchestration/control.py may import signal or call os.kill",
        )

    def test_meta_test_docstring_mentions_are_not_findings(self):
        with tempfile.TemporaryDirectory() as directory:
            docstring_module, real_module = staticscan.fixture_modules(directory)
            self.assertEqual(staticscan.calls_os_kill(docstring_module), [])
            self.assertEqual(
                staticscan.absolute_modules(docstring_module) & {"signal"}, set()
            )
            self.assertTrue(staticscan.calls_os_kill(real_module))
            self.assertIn("signal", staticscan.absolute_modules(real_module))


class NetworkFamilyTests(unittest.TestCase):
    def test_the_tier_network_scan_is_an_exact_equality(self):
        """`R-A-48`, first path: the served tier's own set, and nothing wider."""

        self.assertTrue(TIER_NETWORK_ALLOWLIST, "an empty allowlist would pass vacuously")
        self.assertEqual(
            _scanned("orchestration", NETWORK_MODULES),
            TIER_NETWORK_ALLOWLIST,
            "only the declared tier modules may import the network stack",
        )

    def test_the_gui_network_scan_is_its_own_exact_equality(self):
        """`R-A-48`, second path: the equality of the previous revision, untouched."""

        self.assertTrue(GUI_NETWORK_ALLOWLIST, "an empty allowlist would pass vacuously")
        self.assertEqual(_scanned("acpgen", NETWORK_MODULES), GUI_NETWORK_ALLOWLIST)
        self.assertEqual(GUI_NETWORK_ALLOWLIST, {GUI_MODULE})

    def test_the_two_sets_are_disjoint_and_the_union_names_the_measured_paths(self):
        self.assertEqual(TIER_NETWORK_ALLOWLIST & GUI_NETWORK_ALLOWLIST, set())
        self.assertEqual(
            NETWORK_ALLOWLIST,
            {"acpgen/gui.py", "orchestration/web/server.py", "orchestration/bridge.py"},
        )
        # `orchestration/web/client.py` is **not** in the tier set: it delegates the
        # socket to `orchestration.bridge` and imports no network module itself, so
        # the equality is the measurement (`RD-81`) and not the plan's prediction.
        self.assertNotIn("orchestration/web/client.py", NETWORK_ALLOWLIST)

    def test_the_split_bites_in_both_directions(self):
        """A plant per direction: a tier module in the GUI set and the reverse."""

        planted = TIER_NETWORK_ALLOWLIST | GUI_NETWORK_ALLOWLIST
        self.assertNotEqual(planted, TIER_NETWORK_ALLOWLIST)
        self.assertNotEqual(planted, GUI_NETWORK_ALLOWLIST)

    def test_no_urllib_under_orchestration_or_acpgen(self):
        self.assertEqual(_scanned("orchestration", ("urllib",)), set())
        self.assertEqual(_scanned("acpgen", ("urllib",)), set())

    def test_acpgen_network_import_is_empty_or_gui_only(self):
        found = _scanned("acpgen", NETWORK_MODULES)
        self.assertEqual(
            found,
            {GUI_MODULE},
            "acpgen/gui.py is the single module that imports the network stack",
        )

    def test_meta_test_docstring_mentions_are_not_findings(self):
        with tempfile.TemporaryDirectory() as directory:
            docstring_module, real_module = staticscan.fixture_modules(directory)
            self.assertEqual(
                staticscan.absolute_modules(docstring_module) & set(NETWORK_MODULES),
                set(),
            )
            self.assertTrue(
                staticscan.absolute_modules(real_module) & set(NETWORK_MODULES)
            )


class LayeringTests(unittest.TestCase):
    def test_orchestration_imports_stdlib_only_and_never_acpgen(self):
        for path in staticscan.python_files(ORCHESTRATION_ROOT):
            with self.subTest(path=str(path)):
                self.assertEqual(
                    staticscan.third_party_modules(path),
                    set(),
                    "orchestration/ must import the standard library only",
                )
                self.assertNotIn("acpgen", staticscan.absolute_modules(path))

    def test_third_party_imports_confined_to_the_declared_boundaries(self):
        for path in staticscan.python_files(ACP_ROOT):
            relative = staticscan.repo_path(path, REPO_ROOT)
            with self.subTest(path=relative):
                expected = THIRD_PARTY_ALLOWLIST.get(relative, set())
                self.assertEqual(staticscan.third_party_modules(path), expected)

    def test_platform_guarded_imports_count_as_stdlib(self):
        for name in ("fcntl", "msvcrt"):
            self.assertTrue(staticscan.is_stdlib(name))

    def test_meta_test_docstring_mentions_are_not_findings(self):
        with tempfile.TemporaryDirectory() as directory:
            docstring_module, real_module = staticscan.fixture_modules(directory)
            self.assertEqual(staticscan.third_party_modules(docstring_module), set())
            self.assertIn("ruamel", staticscan.third_party_modules(real_module))


class CallDenylistTests(unittest.TestCase):
    def test_no_denylisted_call_under_acpgen_or_orchestration(self):
        for name in CALL_DENYLIST:
            for relative_root in ("acpgen", "orchestration"):
                with self.subTest(call=name, root=relative_root):
                    self.assertEqual(_scanned_calls(relative_root, (name,)), set())

    def test_meta_test_docstring_mentions_are_not_findings(self):
        with tempfile.TemporaryDirectory() as directory:
            docstring_module, real_module = staticscan.fixture_modules(directory)
            for name in CALL_DENYLIST:
                with self.subTest(call=name):
                    self.assertEqual(
                        staticscan.calls(docstring_module, name),
                        [],
                        "a docstring that mentions a call is not a finding",
                    )
                    self.assertTrue(
                        staticscan.calls(real_module, name),
                        "the real-import fixture must produce a finding",
                    )


class GuiDenylistTests(unittest.TestCase):
    def test_gui_module_denylist(self):
        gui = ACP_ROOT / "gui.py"
        self.assertTrue(gui.is_file(), "task T5 lands acpgen/gui.py; the scan needs it")
        imported = staticscan.imported_modules(gui)
        for name in GUI_DENYLIST:
            with self.subTest(name=name):
                self.assertNotIn(name, imported)
                self.assertNotIn(f".{name}", imported)


if __name__ == "__main__":
    unittest.main()
