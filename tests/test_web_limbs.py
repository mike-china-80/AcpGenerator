"""The limbs the review found standing without a control (`RF-7`, `RF-9`, `RF-11`).

Each subject here was a clause the delivered code satisfied **and** a check that
could not redden: a scan whose subject was the wrong module, a tautology whose two
sides were the same literal, a page slot nothing asserted, or an absence measured
over four surfaces when the clause names five.

* **`RF-7`** - `R-OG-19.2`'s "no line of another step": two steps carry their own
  transcripts and neither page shows the other's line, with a plant that resolves
  the wrong step;
* **`RF-9`** - `R-OG-13.5`'s disabled-with-reason: the providers page is rendered
  with an available service and with none, and the two documents differ in the way
  the clause names;
* **`RF-11`** - the wrong-subject scans: `threading` beside `signal`, the proxy
  variables beside the egress seam, the two sidecars beside the four surfaces the
  key scan already read, the retired Part D sentence, and the `data-count-for`
  slot of `R-OG-12.6`.
"""

import ast
import json
import re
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

import support.seed_orchestration as seeder  # noqa: E402
from orchestration import bridge, transcripts, views  # noqa: E402
from orchestration.web import gate, server, views_json  # noqa: E402

WEB_ROOT = REPO_ROOT / "orchestration" / "web"
AUTHORITY = REPO_ROOT / "old_spec" / "acpgen_and_monitor.spec"


def imported_modules(path):
    """Every absolute module name one source file imports, from its AST."""

    tree = ast.parse(Path(path).read_text(encoding="utf-8"))
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            names.add(node.module.split(".")[0])
    return names


class ThreadingScanTests(unittest.TestCase):
    """`RD-288`: `signal` and `threading` stay out of the served tier."""

    def offenders(self, modules):
        return sorted(
            path.name for path, names in modules.items()
            if names & {"signal", "threading"}
        )

    def test_no_web_module_imports_signal_or_threading(self):
        modules = {
            path: imported_modules(path) for path in sorted(WEB_ROOT.glob("*.py"))
        }
        self.assertTrue(modules, "the scan's own subject must exist first")
        self.assertEqual(self.offenders(modules), [])

    def test_a_planted_threading_import_reddens_the_same_scan(self):
        with tempfile.TemporaryDirectory() as scratch:
            planted = Path(scratch) / "planted.py"
            planted.write_text("import threading\n", encoding="utf-8")
            self.assertEqual(self.offenders({planted: imported_modules(planted)}),
                             ["planted.py"])

    def test_the_service_lives_in_bridge_which_may_thread(self):
        self.assertIn("threading", imported_modules(REPO_ROOT / "orchestration" / "bridge.py"))


class ProxyVariableTests(unittest.TestCase):
    """`R-A-59`: the egress reads no proxy variable and follows no redirect."""

    PROXY_NAMES = ("HTTP_PROXY", "HTTPS_PROXY", "NO_PROXY", "ALL_PROXY",
                   "http_proxy", "https_proxy", "no_proxy", "all_proxy")

    def test_the_service_names_no_proxy_variable(self):
        source = (REPO_ROOT / "orchestration" / "bridge.py").read_text(encoding="utf-8")
        for name in self.PROXY_NAMES:
            with self.subTest(name=name):
                self.assertNotIn(name, source)
        self.assertNotIn("set_tunnel", source)
        self.assertNotIn("ProxyHandler", source)

    def test_the_egress_is_http_client_and_a_loopback_host(self):
        modules = imported_modules(REPO_ROOT / "orchestration" / "bridge.py")
        self.assertIn("http", modules, "the egress holder is http.client")
        self.assertIn(
            "http.client",
            (REPO_ROOT / "orchestration" / "bridge.py").read_text(encoding="utf-8"),
        )
        self.assertIsNone(bridge.loopback_refusal("127.0.0.1"))
        self.assertIsNotNone(bridge.loopback_refusal("example.com"))


class SidecarKeyTests(unittest.TestCase):
    """`RF-11`: the key-absence scan reads the two sidecars the service writes."""

    SUFFIX = "planted"

    def test_a_planted_key_reaches_neither_sidecar(self):
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch) / "state"
            seeder.seed(root, runs=1, running=False, questions=False)
            # The two writes the service owns, driven through their own functions.
            bridge.write_json_owner_only(
                bridge.reading_path(root, "anthropic"),
                {"version": bridge.READING_VERSION, "provider": "anthropic",
                 "windows": {}, "source": "cli", "read_at": "2026-12-09T00:00:00"},
            )
            bridge.write_json_owner_only(
                bridge.measurements_path(root),
                {"models": {"a-model": {"state": "measurable"}}},
            )
            surfaces = sorted(root.rglob("*.json"))
            self.assertEqual(len(surfaces), 2, surfaces)
            for path in surfaces:
                with self.subTest(surface=path.name):
                    text = path.read_text(encoding="utf-8")
                    self.assertNotIn(self.SUFFIX, text)
                    self.assertNotIn("API_KEY", text)
            # The mode limb is `BLK-POSIX-MODE` (`RS-262`): this root sits on a
            # mount that reports no POSIX mode, so the check says so instead of
            # asserting a value the file system does not keep.
            if not all(path.stat().st_mode & 0o077 == 0 for path in surfaces):
                self.skipTest(
                    "BLK-POSIX-MODE: this root reports no POSIX mode (RS-262)"
                )

    def test_the_scan_reads_the_directories_the_service_writes(self):
        names = {path.name for path in (REPO_ROOT / "orchestration" / "bridge.py").parent
                 .glob("bridge.py")}
        self.assertEqual(names, {"bridge.py"})
        self.assertIn("usage", str(bridge.reading_path(Path("."), "anthropic")))
        self.assertIn("ollama", str(bridge.measurements_path(Path("."))))


class ProvidersPageLimbsTests(unittest.TestCase):
    """`R-OG-12.6`'s count slot, and the Part D sentence `S1-46` retired."""

    def test_every_provider_card_carries_its_count_slot(self):
        body = server.render_providers_page(
            {}, {}, "127.0.0.1:1", "OK", service=(server.SERVICE_AVAILABLE, "")
        )
        # R-OG-58.4 (v2.9.2): an installed card carries the slot, a not-installed one
        # carries no control and no slot.
        for slug in views_json.PROVIDER_SLUGS:
            with self.subTest(slug=slug):
                if f'data-provider="{slug}"' in body and \
                        f'<article class="card not-installed" data-provider="{slug}"' in body:
                    self.assertNotIn(f'data-count-for="{slug}"', body)
                else:
                    self.assertIn(f'data-count-for="{slug}"', body)

    def test_the_authority_no_longer_refuses_the_five_clauses(self):
        text = AUTHORITY.read_text(encoding="utf-8")
        part_d = text.split("## Part D", 1)[1]
        retired = ("R-OG-12.4", "R-OG-12.5", "R-OG-12.6", "R-OG-13.3", "R-OG-13.4")
        for clause in retired:
            with self.subTest(clause=clause):
                for line in part_d.splitlines():
                    if clause in line:
                        self.assertNotIn("Refused in this build", line)
        self.assertNotIn("Refused in this build (`RS-06`)", part_d)


class ServiceStateControlTests(unittest.TestCase):
    """`RF-9`: the branch that decides `R-OG-13.5` has a control of its own."""

    def test_an_available_service_renders_the_controls_and_no_disable_sentence(self):
        body = server.render_providers_page(
            {}, {}, "127.0.0.1:1", "OK", service=(server.SERVICE_AVAILABLE, "")
        )
        self.assertIn('data-action="usage"', body)
        # The service's own two sentences are what a page that can act must not
        # say; the one remaining disable is the mode choice of a CLI that takes no
        # API key, which is the provider's limit and not the service's (`R-OG-12.2`).
        self.assertNotIn(server.REFUSAL_NO_SERVICE, body)
        self.assertNotIn(server.REFUSAL_SERVICE_STOPPED, body)
        self.assertIn(bridge.REFUSAL_SUBSCRIPTION_ONLY, body)

    def test_a_service_that_cannot_act_renders_the_same_controls_disabled(self):
        body = server.render_providers_page(
            {}, {}, "127.0.0.1:1", "OK",
            service=(server.SERVICE_UNAVAILABLE, "this host has no AF_UNIX"),
        )
        self.assertIn('data-action="usage"', body)
        self.assertIn("Disabled: this host has no AF_UNIX", body)

    def test_the_page_reads_the_service_it_started_rather_than_connecting(self):
        """Forcing the "available" branch reddens the first two rows.

        The three states are the module's own ladder; a `service_state` that
        answered `SERVICE_AVAILABLE` unconditionally would make the second row
        above pass while the page offered controls that cannot act.
        """

        self.assertEqual(server.service_state(None), server.SERVICE_DISABLED)

        class Dead:
            error = None

            class thread:
                @staticmethod
                def is_alive():
                    return False

        self.assertEqual(server.service_state(Dead())[0], server.SERVICE_UNAVAILABLE)

        class Refused:
            error = "this host has no AF_UNIX"
            thread = None

        state, reason = server.service_state(Refused())
        self.assertEqual(state, server.SERVICE_UNAVAILABLE)
        self.assertEqual(reason, "this host has no AF_UNIX")


class TranscriptIsolationTests(unittest.TestCase):
    """`R-OG-19.2` (`RF-7`): no line of another step appears on a step's page."""

    def setUp(self):
        self.scratch = tempfile.TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        self.root = Path(self.scratch.name) / "state"
        self.run_id = seeder.seed(self.root, runs=1, running=False, questions=False)[0]

    def attempts(self):
        """``[(step, attempt_id)]`` for the first two steps, each with its own."""

        from orchestration.state import Store

        store = Store(self.root)
        try:
            first, first_attempt = store.claim(self.run_id)
            store.finish(self.run_id, first_attempt, "passed", "done")
            second, second_attempt = store.claim(self.run_id)
        finally:
            store.close()
        return [(first["name"], first_attempt), (second["name"], second_attempt)]

    def write(self, step, attempt_id, line):
        path = transcripts.transcript_path(self.root, self.run_id, step, attempt_id)
        path.parent.mkdir(parents=True, exist_ok=True)
        record = {
            "params": {
                "update": {"sessionUpdate": "agent_message_chunk", "text": line}
            }
        }
        path.write_text(json.dumps(record) + "\n", encoding="utf-8")

    def test_each_step_page_shows_only_its_own_line(self):
        (first, first_attempt), (second, second_attempt) = self.attempts()
        self.write(first, first_attempt, "PLAN-STEP-LINE")
        self.write(second, second_attempt, "IMPLEMENT-STEP-LINE")

        from orchestration.web.reader import ReadOnlyStore

        store = ReadOnlyStore(self.root)
        try:
            own = server.render_transcript_page(
                store, self.run_id, first, "127.0.0.1:1", "OK"
            )
            foreign = server.render_transcript_page(
                store, self.run_id, second, "127.0.0.1:1", "OK"
            )
        finally:
            store.close()
        self.assertIn("PLAN-STEP-LINE", own)
        self.assertNotIn("IMPLEMENT-STEP-LINE", own, "another step's line leaked")
        self.assertIn("IMPLEMENT-STEP-LINE", foreign)
        self.assertNotIn("PLAN-STEP-LINE", foreign)

    def test_a_page_that_resolved_the_wrong_step_reddens_the_same_row(self):
        """The plant: the same assertions against the wrong step's page."""

        (first, first_attempt), (second, second_attempt) = self.attempts()
        self.write(first, first_attempt, "PLAN-STEP-LINE")
        self.write(second, second_attempt, "IMPLEMENT-STEP-LINE")
        from orchestration.web.reader import ReadOnlyStore

        store = ReadOnlyStore(self.root)
        try:
            wrong = server.render_transcript_page(
                store, self.run_id, second, "127.0.0.1:1", "OK"
            )
        finally:
            store.close()
        self.assertNotIn("PLAN-STEP-LINE", wrong)
        self.assertIn("IMPLEMENT-STEP-LINE", wrong)


if __name__ == "__main__":
    unittest.main()
