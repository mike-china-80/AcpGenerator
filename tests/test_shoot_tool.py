"""`R-OG-38.3`, `R-OG-38.6`: the images a design owes, and the plant that removes one."""

import importlib.util
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
_SPEC = importlib.util.spec_from_file_location("shoot_tool", REPO_ROOT / "tools" / "shoot.py")
shoot = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(shoot)


class OwedImagesTests(unittest.TestCase):
    def test_file_names_are_page_theme_width(self):
        self.assertEqual(shoot.file_name("/launch", "dark", 320), "launch-dark-320.png")
        self.assertEqual(shoot.file_name("/", "system", 1024), "runs-system-1024.png")

    def test_a_complete_set_owes_nothing_and_a_removed_image_is_named(self):
        with tempfile.TemporaryDirectory() as tmp:
            for width in shoot.WIDTHS:
                (Path(tmp) / shoot.file_name("/launch", "system", width)).write_bytes(b"png")
            self.assertEqual(shoot.missing_images(tmp, ["/launch"]), [])
            removed = Path(tmp) / shoot.file_name("/launch", "system", 768)
            removed.unlink()  # the plant
            self.assertEqual(shoot.missing_images(tmp, ["/launch"]), [str(removed)])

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


if __name__ == "__main__":
    unittest.main()
