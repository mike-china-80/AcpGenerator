"""`R-OG-38.3`, `R-OG-38.6`: the images a design owes, and the plant that removes one."""

import contextlib
import http.server
import importlib.util
import os
import subprocess
import sys
import threading
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "tests"))

from support import hermetic  # noqa: E402  (the hermetic base, `R-OG-45.4`)

_SPEC = importlib.util.spec_from_file_location("shoot_tool", REPO_ROOT / "tools" / "shoot.py")
shoot = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(shoot)


def host_browser():
    """The host's browser: the hermetic base hides the home and variables that name it."""

    with mock.patch.dict(os.environ, hermetic.original_environment()):
        return shoot.find_browser()


class OwedImagesTests(unittest.TestCase):
    def test_file_names_are_page_theme_width(self):
        self.assertEqual(shoot.file_name("/launch", "dark", 320), "launch-dark-320.png")
        self.assertEqual(shoot.file_name("/", "system", 1024), "runs-system-1024.png")
        self.assertEqual(shoot.file_name("/map?run={run}#3d", "dark", 390),
                         "map-run={run}#3d-dark-390.png")

    def test_a_complete_set_owes_nothing_and_a_removed_image_is_named(self):
        with tempfile.TemporaryDirectory() as tmp:
            for width in shoot.WIDTHS:
                (Path(tmp) / shoot.file_name("/launch", "system", width)).write_bytes(b"png")
            self.assertEqual(shoot.missing_images(tmp, ["/launch"]), [])
            removed = Path(tmp) / shoot.file_name("/launch", "system", 768)
            removed.unlink()  # the plant
            self.assertEqual(shoot.missing_images(tmp, ["/launch"]), [str(removed)])

    def test_the_v2910_scenario_owes_every_page_at_every_width(self):
        with tempfile.TemporaryDirectory() as tmp:
            owed = shoot.missing_images(tmp, shoot.V2910_PAGES)
            self.assertEqual(len(owed), len(shoot.V2910_PAGES) * len(shoot.WIDTHS))

    def test_the_five_reference_widths_are_the_spec_s(self):
        self.assertEqual(shoot.WIDTHS, (320, 768, 1024, 1440, 2560))

    def test_height_follows_width_unless_overridden_and_palettes_use_the_query(self):
        self.assertGreater(shoot.page_height(320), shoot.page_height(2560))
        self.assertEqual(shoot.page_height(320, 900), 900)
        self.assertEqual(shoot.themed("http://x/launch", "dark"), "http://x/launch")
        self.assertEqual(shoot.themed("http://x/launch", "paper"), "http://x/launch?theme=paper")

    def test_the_proxy_appends_the_offered_theme_to_the_stylesheet(self):
        import http.server
        import threading
        import urllib.request

        class Upstream(http.server.BaseHTTPRequestHandler):
            def do_GET(self):  # noqa: N802
                body = b"a{}"
                self.send_response(200)
                self.send_header("Content-Type", "text/css")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *args):
                pass

        upstream = http.server.HTTPServer(("127.0.0.1", 0), Upstream)
        threading.Thread(target=upstream.serve_forever, daemon=True).start()
        with tempfile.TemporaryDirectory() as tmp:
            css = Path(tmp) / "t.css"
            css.write_text(":root{--x:1}", encoding="utf-8")
            proxy, origin = shoot.start_proxy(f"http://127.0.0.1:{upstream.server_address[1]}", css)
            try:
                body = urllib.request.urlopen(origin + "/app.css").read().decode("utf-8")
            finally:
                proxy.shutdown()
                upstream.shutdown()
        self.assertIn("a{}", body)
        self.assertIn("--x:1", body)

    @unittest.skipUnless(host_browser(), "no Chrome, Edge or Chromium on this host")
    def test_the_command_renders_a_fragment_page_at_phone_width(self):
        with tempfile.TemporaryDirectory() as tmp:
            done = subprocess.run(
                [sys.executable, str(REPO_ROOT / "tools" / "shoot.py"), "--pages", "/map#3d",
                 "--widths", "390", "--themes", "system", "--out", tmp],
                env=hermetic.original_environment(), cwd=str(REPO_ROOT),
                capture_output=True, text=True, encoding="utf-8", timeout=180)
            self.assertEqual(done.returncode, 0, done.stderr[-500:])
            self.assertIn("(window.innerWidth 390)", done.stdout)

    def test_the_theme_query_goes_before_the_fragment(self):
        self.assertEqual(shoot.themed("http://x/map#3d", "paper"), "http://x/map?theme=paper#3d")
        self.assertEqual(shoot.themed("http://x/map?run=r#3d", "paper"),
                         "http://x/map?run=r&theme=paper#3d")

    def test_reduced_motion_and_the_scheme_are_emulated_media(self):
        self.assertEqual(shoot.media_features("dark", True), [
            {"name": "prefers-color-scheme", "value": "dark"},
            {"name": "prefers-reduced-motion", "value": "reduce"}])
        self.assertEqual(shoot.media_features("light", False)[1]["value"], "no-preference")

    @unittest.skipUnless(host_browser(), "no Chrome, Edge or Chromium on this host")
    def test_a_phone_width_is_not_clamped_and_the_dom_is_written(self):
        page = (b"<!doctype html><meta name=viewport content='width=device-width'><body>"
                b"<script src=/app.js></script>")
        script = (b"document.body.dataset.seen = window.innerWidth + ' ' +"
                  b" matchMedia('(prefers-reduced-motion: reduce)').matches;")
        # A browser needs the host's own variables (`LOCALAPPDATA` on Windows) to start at all.
        with mock.patch.dict(os.environ, hermetic.original_environment()), \
                _serving({"/": ("text/html", page), "/app.js": ("text/javascript", b"")}) as upstream, \
                tempfile.TemporaryDirectory() as tmp:
            js = Path(tmp) / "extra.js"
            js.write_bytes(script)
            proxy, origin = shoot.start_proxy(upstream, js_path=js)
            try:
                target = Path(tmp) / "shot.png"
                seen = shoot.shoot(host_browser(), origin + "/", target, 390, "light", 800,
                                   reduced_motion=True, dump_dom=True)
            finally:
                proxy.shutdown()
                proxy.server_close()
            self.assertEqual(seen, 390)
            self.assertTrue(target.read_bytes().startswith(b"\x89PNG"))
            self.assertIn('data-seen="390 true"',
                          target.with_suffix(".html").read_text(encoding="utf-8"))


@contextlib.contextmanager
def _serving(routes):
    """A loopback server of fixed replies; yields its origin."""

    class Upstream(http.server.BaseHTTPRequestHandler):
        def do_GET(self):  # noqa: N802
            kind, body = routes.get(self.path.split("?")[0], ("text/plain", b""))
            self.send_response(200)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            pass

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Upstream)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        yield f"http://127.0.0.1:{server.server_address[1]}"
    finally:
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    unittest.main()
