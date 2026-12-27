"""The model lists read from the clients' own files (`R-OG-78.1` to `78.3`), on synthetic files."""

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from orchestration import bridge  # noqa: E402
from orchestration.web import views_json  # noqa: E402

SECRET = "sentinel-identity-4711"


def vibe_model(name, recommended=False, aliases=()):
    return {"id": name, "label": name.title(), "aliases": list(aliases), "capabilities": [],
            "max_context_length": 1000, "recommended": recommended}


def vibe_cache(*entries):
    """The layout vibe 3.2.9 writes: ``{credential hash: {stored_at_timestamp, payload}}``."""

    return {
        f"{index:064x}": {"stored_at_timestamp": stamp, "payload": {"models": models}}
        for index, (stamp, models) in enumerate(entries)
    }


#: An older entry (as after vibe 3.2.2) beside the newer one (vibe 3.2.9).
VIBE = vibe_cache(
    (1_700_000_000, [vibe_model("mistral-large-latest")]),
    (1_798_000_000, [
        vibe_model("mistral-large-4-0", True, ["mistral-large-4"]),
        vibe_model("zai-glm-5-3", False, ["glm-5-3"]),
        vibe_model("mistral-large-4-0"),
        vibe_model("bad name; rm -rf"),
        {"label": "no id"},
    ]),
)

CODEX = {
    "fetched_at": "2026-12-27T01:00:00.123456Z", "identity": SECRET,
    "models": [{"slug": "gpt-6-luna", "visibility": "list"},
               {"slug": "gpt-reserve", "visibility": "hide"},
               {"slug": "../x", "visibility": "list"}],
}


class Home(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.home = Path(directory.name) / "home"
        self.root = Path(directory.name) / "state"

    def write(self, kind, content):
        path = self.home.joinpath(*bridge.AGENT_MODEL_FILES[kind])
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content if isinstance(content, str) else json.dumps(content),
                        encoding="utf-8")
        return path


class ReaderTests(Home):
    def test_vibe_reads_the_newest_entry_by_id_without_aliases(self):
        self.write("vibe", VIBE)
        reading = bridge.read_model_file("vibe", self.home)
        self.assertEqual(reading.failure, "")
        self.assertEqual(reading.models, ["mistral-large-4-0", "zai-glm-5-3"])
        self.assertEqual(reading.recommended, ["mistral-large-4-0"])
        self.assertIn("~/.vibe/model_catalog_cache.json", reading.source)
        self.assertIn("2026-12-23", reading.source)

    def test_vibe_322_single_entry(self):
        self.write("vibe", vibe_cache((1_700_000_000, [vibe_model("mistral-large-latest")])))
        self.assertEqual(bridge.read_model_file("vibe", self.home).models, ["mistral-large-latest"])

    def test_codex_reads_the_listed_slugs_and_no_identity(self):
        self.write("codex", CODEX)
        reading = bridge.read_model_file("codex", self.home)
        self.assertEqual(reading.models, ["gpt-6-luna"])
        self.assertIn("2026-12-27", reading.source)
        self.assertNotIn(SECRET, repr(reading))

    def test_qwen_and_kimi_read_a_file_that_names_models(self):
        for kind in ("qwen", "kimi"):
            with self.subTest(kind=kind):
                self.write(kind, {"models": ["one-1", {"id": "two-2"}]})
                self.assertEqual(bridge.read_model_file(kind, self.home).models,
                                 ["one-1", "two-2"])

    def test_every_bad_source_is_a_named_failure(self):
        cases = {
            "missing": None,
            "oversized": " " * (bridge.MODEL_FILE_LIMIT + 1),
            "malformed": "{not json",
            "bad names": {"models": [{"slug": "a b", "visibility": "list"}]},
            "wrong shape": [1, 2],
        }
        for label, content in cases.items():
            with self.subTest(label):
                path = self.home.joinpath(*bridge.AGENT_MODEL_FILES["codex"])
                if path.exists():
                    path.unlink()
                if content is not None:
                    self.write("codex", content)
                reading = bridge.read_model_file("codex", self.home)
                self.assertEqual(reading.models, [])
                self.assertIn("~/.codex/models_cache.json", reading.failure)

    def test_no_credential_file_is_a_source(self):
        names = {parts[-1] for parts in bridge.AGENT_MODEL_FILES.values()}
        self.assertFalse(names & {"auth.json", ".credentials.json", ".env", "api_key_scope.json"})


class CatalogueRouteTests(Home):
    """What the catalogue action stores is what the page route answers."""

    def refresh(self, kind, **kwargs):
        with mock.patch.object(Path, "home", return_value=self.home):
            return bridge.catalogue_action(self.root, {"kind": kind}, **kwargs)

    def test_refresh_of_vibe_and_codex_spawns_nothing_and_serves_the_list(self):
        self.write("vibe", VIBE)
        self.write("codex", CODEX)
        with mock.patch.object(bridge.subprocess, "Popen", side_effect=AssertionError("spawn")):
            for kind, expected in (("vibe", ["mistral-large-4-0", "zai-glm-5-3"]),
                                   ("codex", ["gpt-6-luna"])):
                self.refresh(kind)
                served = views_json.catalogue(self.root, kind)
                self.assertEqual(served["models"], expected)
                self.assertTrue(served["measured"])
                self.assertIn("~/.", served["source"])

    def test_an_unreadable_source_keeps_the_list_and_names_itself(self):
        path = self.write("vibe", VIBE)
        first = self.refresh("vibe")["catalogue"]
        path.write_text("{", encoding="utf-8")
        second = self.refresh("vibe")["catalogue"]
        self.assertEqual(second["models"], first["models"])
        self.assertEqual(second["read_at"], first["read_at"])
        self.assertIn("~/.vibe/model_catalog_cache.json", second["reason"])


if __name__ == "__main__":
    unittest.main()
