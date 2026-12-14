"""The provider card's verbs, one row each, through the write service (`R-OG-22.1`).

`F5` of the v2.6.0 review: the release's first priority had no acceptance test.
`bridge.provider_choice` - the write path behind "Use this provider" and the mode
choice - was referenced by no row at all, and the control census asserts that a
control **names** a resolvable route, not that its handler acts. This module is
that missing evidence: every verb of the card goes through
:func:`orchestration.bridge.handle` - the service's own dispatch, not a helper -
and each row reads back the four things a click changes:

* the **request**: the verb, the provider and the confirmation the protocol asks
  for, asserted by the reply's code and the one sentence a refusal carries;
* the **sidecar**: the console-owned selection and mode files under the state
  root, written owner-only and never a provider CLI's own configuration;
* the **audit row**: exactly one per applied choice, and none for a refusal or a
  read;
* the **card**: the served slot the script fills (`data-selected-for`,
  `data-mode-for`, `data-count-for`), with the projection that fills it.

The paired controls are the refusals: a subscription-only CLI's key mode, an
unknown mode, an unknown provider, an unconfirmed request and a root with no
store each answer one sanitised sentence and write nothing, so a row that passed
on any of them would redden here.
"""

import json
import re
import sqlite3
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
from orchestration import bridge  # noqa: E402
from orchestration.web import server, views_json  # noqa: E402

ASSETS = REPO_ROOT / "orchestration" / "web" / "assets"
#: A refusal that names a path is a refusal an operator cannot act on.
PATH_SHAPED = re.compile(r"/mnt/|/home/|[A-Za-z]:\\\\|/tmp/")


def resolved(name="", **_kwargs):
    """The absolute executable a stub child stands behind (`R-A-62`, `F16`).

    `sys.executable` is the one absolute regular file every host of this suite has,
    so a row that drives a stub child never depends on which provider CLI this
    machine happens to carry.
    """

    return sys.executable


_RESOLVER = None


def setUpModule():
    """`F16`: every child this module drives goes through the resolved path."""

    global _RESOLVER
    _RESOLVER = mock.patch.object(bridge, "spawnable_executable", resolved)
    _RESOLVER.start()


def tearDownModule():
    _RESOLVER.stop()


class StubSpawn:
    """A `Popen` answering one canned report and recording its argv."""

    def __init__(self, output=b"", status=0, error=None):
        self.output = output
        self.status = status
        self.error = error
        self.calls = []

    def __call__(self, argv, **kwargs):
        self.calls.append((argv, kwargs))
        if self.error is not None:
            raise self.error
        stub = self

        class Child:
            returncode = stub.status

            def communicate(self, timeout=None):
                return stub.output, b""

        return Child()


class ProviderVerbFixture(unittest.TestCase):
    """One seeded console root, and the four readings every row asserts."""

    def setUp(self):
        self.scratch = tempfile.TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        self.root = Path(self.scratch.name) / "state"
        seeder.seed(self.root, runs=1, running=False, questions=False)
        self.workspace = Path(self.scratch.name)

    def ask(self, **request):
        request.setdefault("action", "provider")
        request.setdefault("confirm", True)
        return bridge.handle(self.root, request, workspace=self.workspace)

    def audit_actions(self):
        connection = sqlite3.connect(self.root / "state.sqlite3")
        try:
            return [row[0] for row in connection.execute("SELECT action FROM audit")]
        finally:
            connection.close()

    def choices(self):
        return views_json.provider_choices(self.root)

    def card(self, slug):
        projection = views_json.providers({"providers": {}}, {}, self.choices())
        return [card for card in projection["providers"] if card["id"] == slug][0]

    def body(self):
        """The served page as this root's own choices render it, not a default."""

        return server.render_providers_page(
            {"providers": {}}, {}, "127.0.0.1:1", "ENFORCED", choices=self.choices()
        )


class UseVerbTests(ProviderVerbFixture):
    """`R-OG-22.1`: "Use this provider" acts, once, and the card says so."""

    def test_use_stores_the_selection_with_one_audit_row(self):
        reply = self.ask(provider="anthropic", verb="use")
        self.assertEqual(reply["code"], bridge.OK, reply)
        self.assertEqual(reply["selected"], "anthropic")
        stored = json.loads(
            views_json.selection_path(self.root).read_text(encoding="utf-8")
        )
        self.assertEqual(stored["provider"], "anthropic")
        self.assertEqual(stored["version"], views_json.PROVIDER_CHOICE_VERSION)
        self.assertEqual(self.audit_actions(), ["provider:use"], "one row, one choice")

    def test_the_card_changes_and_the_page_carries_one_slot_per_card(self):
        """`F20`: the change is asserted on the projection, the slot on the page.

        The slot is where the script writes an answer, so a row claiming the slot
        carries the value could not fail. What this row proves is the projection's
        own change - the state the served page renders - and the declared number of
        slots: one per card, seven, no more and no fewer.
        """

        self.assertEqual(self.card("anthropic")["selected"], False)
        self.assertEqual(self.ask(provider="anthropic", verb="use")["code"], bridge.OK)
        self.assertEqual(self.card("anthropic")["selected"], True)
        self.assertEqual(self.card("openai")["selected"], False)
        page = self.body()
        installed = page.count('<article class="card" ')  # R-OG-58.4: not-installed cards have no slot
        self.assertEqual(page.count("data-selected-for="), installed, "one slot per card")
        self.assertEqual(page.count("data-mode-for="), installed,
                         "the mode slot is the script's own datum")

    def test_a_second_choice_replaces_the_first_and_adds_one_row_per_choice(self):
        self.ask(provider="anthropic", verb="use")
        self.ask(provider="openai", verb="use")
        self.assertEqual(self.choices()["provider"], "openai")
        self.assertEqual(self.audit_actions(), ["provider:use", "provider:use"],
                         "one row per applied choice, and the earlier card unsets")
        self.assertEqual(self.card("anthropic")["selected"], False)

    def test_use_without_a_confirmation_writes_nothing(self):
        reply = self.ask(provider="anthropic", verb="use", confirm=False)
        self.assertEqual(reply["code"], bridge.DECLINED)
        self.assertEqual(self.audit_actions(), [])
        self.assertFalse(views_json.selection_path(self.root).exists())


class ModeVerbTests(ProviderVerbFixture):
    """`R-OG-12.2`, `R-OG-22.1`: the mode choice is stored, or refused with its reason."""

    def test_the_key_mode_is_stored_with_one_audit_row_and_moves_the_card(self):
        reply = self.ask(provider="anthropic", verb="mode", mode="api_key")
        self.assertEqual(reply["code"], bridge.OK, reply)
        self.assertEqual(reply["mode"], "api_key")
        stored = json.loads(
            views_json.choice_path(self.root, "anthropic").read_text(encoding="utf-8")
        )
        self.assertEqual(stored["mode"], "api_key")
        self.assertEqual(self.audit_actions(), ["provider:mode"])
        self.assertEqual(self.card("anthropic")["auth"], "api_key")
        self.assertIn("Authentication api_key.", self.body())

    def test_the_subscription_mode_is_stored_too(self):
        """`F20`: the served page renders the change, not only the projection."""

        before = self.body()
        self.assertEqual(
            self.ask(provider="anthropic", verb="mode", mode="subscription")["code"],
            bridge.OK,
        )
        self.assertEqual(self.card("anthropic")["auth"], "subscription")
        self.assertEqual(len(self.audit_actions()), 1)
        after = self.body()
        self.assertNotEqual(before, after, "the served card renders the stored mode")
        self.assertIn("Authentication subscription.", after)
        self.assertIn("Authentication api_key.", before)

    def test_a_subscription_only_cli_refuses_the_key_mode(self):
        reply = self.ask(provider="openai", verb="mode", mode="api_key")
        self.assertEqual(reply["code"], bridge.DECLINED)
        self.assertEqual(reply["reason"], bridge.REFUSAL_SUBSCRIPTION_ONLY)
        self.assertEqual(self.audit_actions(), [], "a refusal writes no row")
        self.assertFalse(views_json.choice_path(self.root, "openai").exists())
        self.assertEqual(self.card("openai")["auth"], "subscription")

    def test_an_unknown_mode_is_refused_with_one_sentence(self):
        reply = self.ask(provider="anthropic", verb="mode", mode="oauth")
        self.assertEqual(reply["code"], bridge.BAD_REQUEST)
        self.assertEqual(reply["reason"], bridge.REFUSAL_NO_MODE)
        self.assertEqual(len(reply["reason"].splitlines()), 1)
        self.assertEqual(self.audit_actions(), [])

    def test_the_mode_is_never_written_into_a_provider_s_own_file(self):
        before = {path for path in Path(self.root).rglob("*") if path.is_file()}
        self.ask(provider="anthropic", verb="mode", mode="api_key")
        written = {path for path in Path(self.root).rglob("*") if path.is_file()} - before
        self.assertTrue(written, "the choice is stored somewhere")
        for path in written:
            with self.subTest(path=path.name):
                self.assertEqual(path.relative_to(self.root).parts[0],
                                 views_json.PROVIDER_CHOICE_DIRECTORY)


class TestVerbTests(ProviderVerbFixture):
    """`R-OG-12.6`: "Test" reports the count, and one sentence when nothing answers."""

    def test_three_models_answer_three_and_write_no_choice(self):
        spawn = StubSpawn(b"opus\nsonnet\nhaiku\n", 0)
        reply = bridge.handle(
            self.root,
            {"action": "provider", "provider": "anthropic", "verb": "test", "confirm": True},
            workspace=self.workspace, spawn=spawn,
        )
        self.assertEqual(reply["code"], bridge.OK, reply)
        self.assertEqual(reply["count"], 3)
        command = list(bridge.PROVIDER_MODEL_COMMANDS["anthropic"])
        self.assertEqual(
            spawn.calls[0][0], [sys.executable] + command[1:],
            "`F16`: the resolved executable, then the command's own operands",
        )
        self.assertEqual(self.audit_actions(), [], "a read writes no row")
        self.assertFalse(views_json.selection_path(self.root).exists())

    def test_a_missing_cli_answers_no_value_with_one_sentence(self):
        spawn = StubSpawn(error=OSError("absent"))
        reply = bridge.handle(
            self.root,
            {"action": "provider", "provider": "anthropic", "verb": "test", "confirm": True},
            workspace=self.workspace, spawn=spawn,
        )
        self.assertEqual(reply["code"], bridge.NO_VALUE)
        self.assertEqual(reply["reason"], bridge.REFUSAL_NO_PROVIDER_CLI)
        self.assertEqual(len(reply["reason"].splitlines()), 1)
        self.assertIsNone(PATH_SHAPED.search(reply["reason"]))

    def test_the_page_carries_the_count_slot_the_script_fills(self):
        page = server.render_providers_page({"providers": {}}, {}, "127.0.0.1:1", "ENFORCED")
        # R-OG-58.4 (v2.9.2): a not-installed card carries no slot (it has no Test).
        for slug in bridge.PROVIDERS:
            with self.subTest(slug=slug):
                if f'<article class="card not-installed" data-provider="{slug}"' in page:
                    self.assertNotIn(f'data-count-for="{slug}"', page)
                else:
                    self.assertIn(f'data-count-for="{slug}"', page)


class RefusalTests(ProviderVerbFixture):
    """`R-OG-22.1`, `R-OG-22.2`: a refusal is one sentence, and the service says why."""

    def test_an_unknown_provider_is_refused(self):
        reply = self.ask(provider="oracle", verb="use")
        self.assertEqual(reply["code"], bridge.BAD_REQUEST)
        self.assertEqual(reply["reason"], "Unknown provider.")

    def test_an_unknown_verb_is_refused(self):
        reply = self.ask(provider="anthropic", verb="delete")
        self.assertEqual(reply["code"], bridge.BAD_REQUEST)
        self.assertEqual(reply["reason"], "Unknown provider action.")

    def test_a_request_with_no_store_answers_one_sanitised_sentence(self):
        """`R-OG-22.2`'s other half: the write service is not there."""

        with tempfile.TemporaryDirectory() as directory:
            absent = Path(directory) / "no-store"
            reply = bridge.handle(
                absent, {"action": "provider", "provider": "anthropic", "verb": "use",
                         "confirm": True},
            )
            self.assertEqual(reply["code"], bridge.NO_STATE)
            self.assertEqual(len(reply["reason"].splitlines()), 1)
            self.assertIsNone(PATH_SHAPED.search(reply["reason"]), reply["reason"])
            self.assertFalse((absent / "state.sqlite3").exists(),
                             "a refused request creates no state")

    def test_the_script_never_returns_silently_on_a_missing_dialog(self):
        """`R-OG-22.2`: every control's failure path is one sentence on the page."""

        script = (ASSETS / "app.js").read_text(encoding="utf-8")
        self.assertIn("function reportProvider", script)
        for slot in ("data-selected-for", "data-mode-for", "data-count-for"):
            with self.subTest(slot=slot):
                self.assertIn(slot, script)
        block = script.split("if (!dialog) {", 1)
        self.assertEqual(len(block), 2, "the missing dialog is a branch of its own")
        self.assertIn("announce([", block[1].split("}", 1)[0],
                      "the branch announces instead of returning")


class CatalogueRefreshTests(ProviderVerbFixture):
    """`R-OG-20.5`: "Refresh" measures through the same service, with no audit row."""

    def test_refresh_measures_one_agent_and_writes_its_sidecar(self):
        from orchestration import backends

        executable = Path(self.scratch.name) / "opencode"
        executable.write_text("#!/bin/sh\n", encoding="utf-8")
        executable.chmod(0o755)
        spawn = StubSpawn(b"m1\nm2\nm3\n", 0)
        reply = bridge.catalogue_action(
            self.root, {"kind": "opencode", "verb": "refresh"}, spawn=spawn,
            resolve=lambda name: str(executable),
        )
        self.assertEqual(reply["code"], bridge.OK, reply)
        self.assertEqual(reply["catalogue"]["models"], ["m1", "m2", "m3"])
        stored = backends.read_catalogue(self.root, "opencode")
        self.assertEqual(stored["models"], ["m1", "m2", "m3"])
        self.assertEqual(self.audit_actions(), [])

    def test_refresh_of_an_agent_outside_the_closed_set_is_refused(self):
        reply = bridge.catalogue_action(self.root, {"kind": "../../x", "verb": "refresh"})
        self.assertEqual(reply["code"], bridge.BAD_REQUEST)
        self.assertEqual(reply["reason"], "Unknown agent.")


if __name__ == "__main__":
    unittest.main()
