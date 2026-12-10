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


if __name__ == "__main__":
    unittest.main()
