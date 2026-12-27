""""Test" can update the client (`R-OG-79`), with stub updaters only: no real updater runs."""

import json
import os
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from orchestration import acp, bridge, control, state  # noqa: E402
from orchestration.web import server  # noqa: E402

#: One stub updater, run by this interpreter: ``argv[1]`` says what it does, ``argv[2]`` where.
STUB = """
import json, os, subprocess, sys, time
mode, home = sys.argv[1], sys.argv[2]
def note(name, text):
    with open(os.path.join(home, name), "w", encoding="utf-8") as handle:
        handle.write(text)
note("environment.json", json.dumps({"env": dict(os.environ), "cwd": os.getcwd(),
                                     "stdin": sys.stdin.read()}))
if mode == "done":
    note("version", "3.2.9")
elif mode == "fail":
    print("downloading")
    print("\\x1b[31mnetwork down via http://user:hunter2@proxy.example "
          "sk-ant-api03-" + "a" * 40 + "\\x1b[0m")
    sys.exit(3)
elif mode == "hang":
    child = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
    note("grandchild", str(child.pid))
    time.sleep(60)
elif mode == "slow":
    while not os.path.exists(os.path.join(home, "go")):
        time.sleep(0.05)
"""


def alive(pid):
    """Whether the process still runs (a zombie does not)."""

    if os.name == "nt":
        listed = subprocess.run(["tasklist", "/NH", "/FI", f"PID eq {pid}"], capture_output=True,
                                text=True, check=False)
        return str(pid) in listed.stdout
    try:
        stat = Path(f"/proc/{pid}/stat").read_text(encoding="utf-8")
    except OSError:
        return False
    return stat.rsplit(")", 1)[1].split()[0] != "Z"


class Console(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(directory.cleanup)
        base = Path(directory.name)
        self.home, self.root = base / "home", base / "state"
        self.home.mkdir()
        store = state.Store(self.root)
        with store.write():  # stamps the identity the write service checks
            pass
        store.close()
        (self.home / "stub.py").write_text(STUB, encoding="utf-8")
        (self.home / "version").write_text("3.2.2", encoding="utf-8")
        self.read = []
        self.patch(bridge, "cli_version",
                   lambda slug, **_: (self.home / "version").read_text(encoding="utf-8"))
        self.patch(bridge, "test_models", lambda root, slug, **_: self.read.append("models"))
        self.patch(bridge, "probe_usage", lambda root, request, **_: self.read.append("usage"))
        self.addCleanup(self.finish)

    def patch(self, target, name, value):
        patcher = mock.patch.object(target, name, value)
        patcher.start()
        self.addCleanup(patcher.stop)

    def offer(self, mode):
        argv = (sys.executable, str(self.home / "stub.py"), mode, str(self.home))
        self.patch(bridge, "client_update",
                   lambda slug, **_: bridge.ClientUpdate("claude", "/opt/claude", argv, ""))

    def update(self, **extra):
        return bridge.start_client_update(self.root, "anthropic", home=self.home, **extra)

    def finish(self):
        (self.home / "go").write_text("", encoding="utf-8")  # releases a waiting stub
        for thread in threading.enumerate():
            if thread.name == bridge.UPDATE_THREAD_NAME:
                thread.join(60)
                self.assertFalse(thread.is_alive())

    def result(self):
        self.finish()
        record = bridge.read_update(self.root, "anthropic")
        self.assertEqual(record["state"], "done")
        return record["result"]

    def audits(self):
        store = state.Store(self.root)
        try:
            return [(row["action"], row["outcome"]) for row in
                    store.db.execute("SELECT action, outcome FROM audit")]
        finally:
            store.close()


class TestResults(Console):
    def test_done_says_both_versions_and_reads_again(self):
        self.offer("done")
        self.assertEqual(self.update(), {"code": bridge.OK, "provider": "anthropic"})
        self.assertEqual(self.result(), "Updated: 3.2.2 to 3.2.9.")
        self.assertEqual(self.read, ["models", "usage"])
        self.assertEqual(self.audits(), [("provider:update", bridge.OK)])
        self.assertFalse(state.client_update_running(self.root))

    def test_nothing_to_update(self):
        self.offer("nothing")
        self.update()
        self.assertEqual(self.result(), "Nothing to update: 3.2.2.")

    def test_a_failure_shows_one_masked_line_and_stores_no_output(self):
        self.offer("fail")
        self.update()
        result = self.result()
        self.assertTrue(result.startswith("Update failed: ?") or result.startswith(
            "Update failed: network down"), result)
        self.assertIn("network down via http://***@proxy.example", result)
        for secret in ("hunter2", "a" * 40, "downloading", "\x1b"):
            self.assertNotIn(secret, result)
        stored = b"".join(path.read_bytes() for path in self.root.rglob("*") if path.is_file())
        self.assertNotIn(b"downloading", stored)
        self.assertNotIn(b"hunter2", stored)
        self.assertEqual(self.read, ["models", "usage"])
        self.assertEqual(self.audits(), [("provider:update", bridge.NO_VALUE)])

    def test_a_silent_failure_names_the_status(self):
        self.assertEqual(bridge.update_result(2, "\n", "1.0.0", "1.0.0"),
                         "Update failed: the client exited with status 2.")
        self.assertEqual(bridge.update_result(0, "", "1.0.0", ""),
                         "Update failed: the version could not be read after the update.")

    def test_a_hung_updater_and_its_grandchild_are_killed(self):
        self.offer("hang")
        self.update(timeout=4)
        self.assertEqual(self.result(), bridge.RESULT_UPDATE_TIMEOUT)
        pid = int((self.home / "grandchild").read_text(encoding="utf-8"))
        deadline = time.monotonic() + 10
        while alive(pid) and time.monotonic() < deadline:
            time.sleep(0.1)
        self.assertFalse(alive(pid), "the grandchild still runs")
        self.assertEqual(self.read, ["models", "usage"])

    def test_the_updater_gets_the_allowlist_the_home_and_no_input(self):
        self.offer("nothing")
        planted = {"PYTHONPATH": "x", "ANTHROPIC_API_KEY": "sk-planted", "GH_TOKEN": "t",
                   "HTTPS_PROXY": "http://127.0.0.1:9", "SSL_CERT_FILE": "c.pem",
                   "PATH": os.pathsep.join(["relative", str(self.home)])}
        with mock.patch.dict(os.environ, planted):
            self.update()
            self.result()
        seen = json.loads((self.home / "environment.json").read_text(encoding="utf-8"))
        # An interpreter child may add its own locale or Windows entries; none of ours.
        for name in ("PYTHONPATH", "ANTHROPIC_API_KEY", "GH_TOKEN",
                     "DISABLE_AUTOUPDATER", "AGY_CLI_DISABLE_AUTO_UPDATE"):
            self.assertNotIn(name, seen["env"])
        self.assertEqual(seen["env"]["HTTPS_PROXY"], "http://127.0.0.1:9")
        self.assertEqual(seen["env"]["SSL_CERT_FILE"], "c.pem")
        self.assertEqual(seen["env"]["PATH"], str(self.home))
        self.assertEqual(Path(seen["cwd"]).resolve(), self.home.resolve())
        self.assertEqual(seen["stdin"], "")
        allowed = {key.upper() for key in control.UPDATE_ENV_KEYS}
        self.assertLessEqual(set(control.updater_environment(planted)), allowed | set(
            control.UPDATE_ENV_KEYS))


class TestRefusals(Console):
    def refused(self):
        self.offer("done")
        reply = self.update()
        self.assertEqual(reply, {"code": bridge.DECLINED, "reason": state.REFUSAL_UPDATE_ACTIVE})
        self.assertIsNone(bridge.read_update(self.root, "anthropic"))
        self.assertFalse((self.home / "environment.json").exists())

    def seeded_run(self):
        store = state.Store(self.root)
        run_id = store.create("claude", "a request", [("plan", [])])
        self.addCleanup(store.close)
        return store, run_id

    def test_a_run_whose_worker_holds_its_lock(self):
        store, run_id = self.seeded_run()
        with store.lock(run_id):
            self.refused()
        self.assertFalse(state.client_update_running(self.root))

    def test_a_running_attempt_with_a_fresh_heartbeat(self):
        store, run_id = self.seeded_run()
        store.claim(run_id)
        self.refused()

    def test_a_consultation_stored_or_running(self):
        from orchestration import consult

        store = state.Store(self.root)
        self.addCleanup(store.close)
        consult.ensure_schema(store.db)
        with store.db:
            store.db.execute(
                "INSERT INTO consultations (id, created, agent, model, question, shown,"
                " allow_commands) VALUES ('c0ffee', ?, 'claude', '', 'q', '[]', 0)",
                (state.now(),))
        self.refused()
        with store.db:
            store.db.execute("UPDATE consultations SET created = '2000-01-01T00:00:00+00:00'")
        self.assertFalse(state.work_is_active(self.root))
        with store.consultation_lock("c0ffee"):
            self.refused()

    def test_two_requests_start_one_update_and_a_launch_waits(self):
        self.offer("slow")
        self.assertEqual(self.update()["code"], bridge.OK)
        self.assertEqual(self.update()["reason"], state.REFUSAL_UPDATE_ACTIVE)
        before = sorted(str(path) for path in self.root.parent.rglob("*"))
        launched = bridge.handle(
            self.root, {"action": "launch", "confirm": True, "request": "x"},
            spawn=lambda *a, **k: self.fail("a run was started"))
        self.assertEqual(launched, {"code": bridge.DECLINED,
                                    "reason": state.REFUSAL_LAUNCH_DURING_UPDATE})
        sent = bridge.handle(self.root, {"action": "consult", "verb": "send", "confirm": True},
                             spawn=lambda *a, **k: self.fail("a consultation was started"))
        self.assertEqual(sent["reason"], state.REFUSAL_LAUNCH_DURING_UPDATE)
        with self.assertRaisesRegex(state.WorkflowError, "Launch is refused"):
            state.refuse_during_client_update(self.root)
        self.assertEqual([path for path in before if "requests" in path], [])
        (self.home / "go").write_text("", encoding="utf-8")
        self.result()
        state.refuse_during_client_update(self.root)

    def test_the_command_line_refuses_to_start_during_an_update(self):
        workspace = self.root.parent
        console = workspace / ".acp-orchestrator"
        (workspace / "AGENTS.md").write_text("# agents\n", encoding="utf-8")
        state.Store(console).close()
        release = state.reserve_client_update(console)
        self.addCleanup(release)
        done = subprocess.run(
            [sys.executable, "-m", "orchestration", "create", "claude", "a request"],
            cwd=str(workspace), env=dict(os.environ, PYTHONPATH=str(REPO_ROOT)),
            capture_output=True, text=True, check=False)
        self.assertEqual(done.returncode, 1, done.stdout)
        self.assertIn(state.REFUSAL_LAUNCH_DURING_UPDATE, done.stderr)
        store = state.Store(console)
        self.addCleanup(store.close)
        self.assertEqual(store.db.execute("SELECT COUNT(*) FROM runs").fetchone()[0], 0)

    def test_a_page_load_starts_no_client_during_an_update(self):
        mock.patch.stopall()
        release = state.reserve_client_update(self.root)
        self.addCleanup(release)
        reply = bridge.probe_usage(self.root, {"provider": "anthropic"},
                                   spawn=lambda *a, **k: self.fail("a client was started"))
        self.assertFalse(reply["spawned"])

    def test_a_service_that_stopped_leaves_no_running_record(self):
        bridge._write_update(self.root, "anthropic", "running", "Updating.")
        bridge.close_interrupted_updates(self.root)
        self.assertEqual(bridge.read_update(self.root, "anthropic")["result"],
                         "Update failed: The console stopped before the update ended.")


class TestCommandTable(unittest.TestCase):
    """What each card offers; nothing is started."""

    def offered(self, slug, names, home=None):
        return bridge.client_update(slug, resolve=names.get, home=home)

    def test_claude_codex_and_agy_use_their_own_update_command(self):
        for slug, name in (("anthropic", "claude"), ("openai", "codex"), ("google", "agy")):
            update = self.offered(slug, {name: f"/opt/{name}"})
            self.assertEqual(update.argv, (f"/opt/{name}", "update"))

    def test_vibe_is_upgraded_by_uv_only_for_a_posix_uv_tool_install(self):
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            tool = home.joinpath(*bridge.VIBE_TOOL_DIRECTORY, "bin", "vibe")
            tool.parent.mkdir(parents=True)
            tool.write_text("", encoding="utf-8")
            uv_tool = self.offered("mistral", {"vibe": str(tool), "uv": "/opt/uv"}, home)
            other = self.offered("mistral", {"vibe": str(home / "vibe"), "uv": "/opt/uv"}, home)
        if os.name == "nt":
            self.assertEqual((uv_tool.argv, uv_tool.note), ((), bridge.NOTE_VIBE_BY_HAND))
        else:
            self.assertEqual(uv_tool.argv, ("/opt/uv", "tool", "upgrade", "mistral-vibe"))
        self.assertEqual((other.argv, other.note), ((), bridge.NOTE_VIBE_BY_HAND))

    def test_a_client_with_no_command_says_so_and_a_missing_one_offers_nothing(self):
        for slug, name in (("openrouter", "opencode"), ("qwen", "qwen"), ("kimi", "kimi")):
            update = self.offered(slug, {name: f"/opt/{name}"})
            self.assertEqual((update.argv, update.note), ((), bridge.NOTE_NO_UPDATE))
        self.assertEqual(self.offered("anthropic", {}).path, "")

    def test_the_action_refuses_a_client_with_no_command_and_ignores_request_data(self):
        with tempfile.TemporaryDirectory() as directory:
            reply = bridge.provider_action(
                Path(directory), {"provider": "qwen", "verb": "update", "argv": ["rm", "-rf"]},
                resolve=lambda name: f"/opt/{name}")
        self.assertEqual(reply, {"code": bridge.DECLINED, "reason": bridge.NOTE_NO_UPDATE})

    def test_every_other_client_start_switches_self_update_off(self):
        env = acp.client_environment({"PATH": "p"})
        self.assertEqual(env, {"PATH": "p", "AGY_CLI_DISABLE_AUTO_UPDATE": "1",
                               "DISABLE_AUTOUPDATER": "1"})
        seen = []

        def spawn(argv, **kwargs):
            seen.append(kwargs["env"])
            raise OSError("not started")

        bridge.cli_version("anthropic", spawn=spawn, resolve=lambda name: "/opt/claude")
        bridge.listing_models("claude", spawn=spawn, resolve=lambda name: sys.executable)
        bridge._RpcChild(["x"], spawn, 1)
        transport = acp.AcpTransport(".", [sys.executable, "-c",
                                           "import os, json; print(json.dumps({'v': os.environ"
                                           ".get('DISABLE_AUTOUPDATER')}))"], env=None)
        with transport:
            self.assertEqual(transport.incoming.get(timeout=30), {"v": "1"})
        self.assertEqual(len(seen), 3)
        for env in seen:
            self.assertEqual((env["DISABLE_AUTOUPDATER"], env["AGY_CLI_DISABLE_AUTO_UPDATE"]),
                             ("1", "1"))


class TestCard(unittest.TestCase):
    def page(self, updates):
        snapshot = {"providers": {slug: {"installed": True} for slug in bridge.PROVIDERS}}
        return server.render_providers_page(snapshot, {}, "127.0.0.1:1", "ENFORCED",
                                            updates=updates)

    def test_the_button_carries_the_client_path_and_command_and_the_dialog_the_order(self):
        body = self.page({
            "anthropic": (bridge.ClientUpdate("claude", "/opt/claude",
                                              ("/opt/claude", "update"), ""),
                          {"state": "running", "result": "Updating.", "at": ""}),
            "qwen": (bridge.ClientUpdate("qwen", "/opt/qwen", (), bridge.NOTE_NO_UPDATE), None),
        })
        self.assertIn('data-client="claude" data-path="/opt/claude" '
                      'data-command="/opt/claude update"', body)
        self.assertIn(f'<p class="update-note">{bridge.NOTE_NO_UPDATE}</p>', body)
        self.assertIn('data-update-result="anthropic" data-update-busy>Updating.</p>', body)
        order = [body.index(f'id="confirm-{name}"') for name in ("cancel", "alt", "accept")]
        self.assertEqual(order, sorted(order))


if __name__ == "__main__":
    unittest.main()
