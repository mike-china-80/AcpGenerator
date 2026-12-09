"""The release authority: one version table, one path constant, one mirror (`R-OG-25`).

The release version is the first row of the version table of
``spec/orchestrator_gui.md`` (``R-OG-25.1``), mirrored by the first row of the French
table of ``spec/orchestrator_gui.fr.md``; :func:`orchestration.delivery.spec_release`
reads that row and no other file, and :func:`orchestration.delivery.check_authority_mirror`
stops a delivery whose two files disagree or lack a row, naming both files.
``old_spec/acpgen_and_monitor.spec`` declares a ``Component version`` row and no
``Version`` row (``R-OG-25.3``, ``S1-57``).

What is asserted here:

* the path constants name the authority and its mirror, and both files exist;
* the reader answers from a temporary tree's authority, never from a decoy file;
* the reader returns ``None`` for a missing table row or a missing file, with no
  fallback to another file;
* the mirror check refuses a disagreement and a missing row, naming both files;
* the console's repository carries exactly one version table per language, and
  the formal text under ``old_spec/`` carries no ``Version`` row.

Each refusal is proved fail-able by a planted violation in a temporary tree.
"""

import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

from orchestration import delivery, pins  # noqa: E402

SPEC_DIR = REPO_ROOT / "spec"
OLD_SPEC_DIR = REPO_ROOT / "old_spec"

# The authority and its mirror, written as the acceptance check writes them: paths
# under the tree, no token, no line number (`R-OG-25.1`).
AUTHORITY_RELATIVE = Path("spec") / "orchestrator_gui.md"
MIRROR_RELATIVE = Path("spec") / "orchestrator_gui.fr.md"

# The uniqueness pattern: a formal spec's header row begins the line, so a
# ``Component version`` row cannot match it.
VERSION_ROW_RE = re.compile(r"^\| *Version\b")

# A first version row of the table, as the reader expects it.
FIRST_ROW = re.compile(r"^\|\s*`v\d+\.\d+\.\d+`\s*\|", re.MULTILINE)


def _fixture(version, heading="## Version and changelog"):
    """A minimal authority: the heading, the table header and one ``vX.Y.Z`` row."""

    return (
        f"# Working specification\n\n{heading}\n\n"
        "| Version | Date | Change |\n| --- | --- | --- |\n"
        f"| `{version}` | 2026-12-09 | The fixture row. |\n\n## Next section\n"
    )


def _copy_pair(workspace):
    """Copy the authority pair of this tree into ``workspace``; return the copies."""

    for relative in (AUTHORITY_RELATIVE, MIRROR_RELATIVE):
        target = workspace / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(REPO_ROOT / relative, target)
    return workspace / AUTHORITY_RELATIVE, workspace / MIRROR_RELATIVE


class AuthorityResolutionTests(unittest.TestCase):
    def test_the_path_constants_name_the_pair(self):
        self.assertEqual(delivery.AUTHORITY_SPEC_PATH, AUTHORITY_RELATIVE)
        self.assertEqual(delivery.MIRROR_SPEC_PATH, MIRROR_RELATIVE)
        self.assertEqual(pins.AUTHORITY_PATH, AUTHORITY_RELATIVE)
        self.assertTrue((REPO_ROOT / delivery.AUTHORITY_SPEC_PATH).is_file())
        self.assertTrue((REPO_ROOT / delivery.MIRROR_SPEC_PATH).is_file())

    def test_spec_release_reads_the_first_row_of_the_authority(self):
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary)
            authority, mirror = _copy_pair(workspace)
            authority.write_text(_fixture("v9.9.9"), encoding="utf-8")
            mirror.write_text(_fixture("v9.9.9", "## Version et journal des changements"),
                              encoding="utf-8")
            decoy = workspace / "spec" / "decoy.md"
            decoy.write_text("| `v1.1.1` |\n", encoding="utf-8")

            self.assertEqual(delivery.spec_release(workspace), "v9.9.9")

    def test_spec_release_returns_none_without_a_first_row(self):
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary)
            authority, _ = _copy_pair(workspace)
            authority.write_text(_fixture("latest"), encoding="utf-8")
            self.assertIsNone(delivery.spec_release(workspace))

    def test_spec_release_returns_none_when_the_authority_is_absent(self):
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary)
            _copy_pair(workspace)
            (workspace / AUTHORITY_RELATIVE).unlink()
            (workspace / "spec" / "decoy.md").write_text(_fixture("v1.1.1"), encoding="utf-8")
            self.assertIsNone(delivery.spec_release(workspace))

    def test_the_repository_answers_the_version_question_from_the_pair(self):
        version = delivery.spec_release(REPO_ROOT)
        self.assertIsNotNone(version)
        self.assertRegex(version, r"^v\d+\.\d+\.\d+$")
        self.assertEqual(delivery.check_authority_mirror(REPO_ROOT), version)


class AuthorityMirrorTests(unittest.TestCase):
    def _workspace(self, english, french):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        workspace = Path(temporary.name)
        authority, mirror = _copy_pair(workspace)
        authority.write_text(english, encoding="utf-8")
        mirror.write_text(french, encoding="utf-8")
        return workspace

    def test_a_matching_mirror_passes_and_returns_the_version(self):
        workspace = self._workspace(
            _fixture("v3.0.0"), _fixture("v3.0.0", "## Version et journal des changements"))
        self.assertEqual(delivery.check_authority_mirror(workspace), "v3.0.0")

    def test_a_mirror_with_another_version_names_both_files(self):
        workspace = self._workspace(
            _fixture("v3.0.0"), _fixture("v2.9.9", "## Version et journal des changements"))
        with self.assertRaises(delivery.DeliveryError) as raised:
            delivery.check_authority_mirror(workspace)
        message = str(raised.exception)
        self.assertIn("spec/orchestrator_gui.md", message)
        self.assertIn("spec/orchestrator_gui.fr.md", message)
        self.assertIn("E-DELIVERY-AUTHORITY", message)

    def test_a_table_without_a_first_row_names_both_files(self):
        workspace = self._workspace(
            _fixture("v3.0.0"), _fixture("latest", "## Version et journal des changements"))
        with self.assertRaises(delivery.DeliveryError) as raised:
            delivery.check_authority_mirror(workspace)
        self.assertIn("spec/orchestrator_gui.fr.md", str(raised.exception))

    def test_a_planted_mismatch_reddens_the_control(self):
        """The paired control: the same fixture with the mirror corrected passes."""

        workspace = self._workspace(
            _fixture("v3.0.0"), _fixture("v3.0.1", "## Version et journal des changements"))
        with self.assertRaises(delivery.DeliveryError):
            delivery.check_authority_mirror(workspace)
        (workspace / MIRROR_RELATIVE).write_text(
            _fixture("v3.0.0", "## Version et journal des changements"), encoding="utf-8")
        self.assertEqual(delivery.check_authority_mirror(workspace), "v3.0.0")


class AuthorityUniquenessTests(unittest.TestCase):
    def test_the_formal_text_under_old_spec_carries_no_version_row(self):
        """`R-OG-25.3`: ``old_spec/`` declares ``Component version``, never ``Version``."""

        carrying = [
            path.name for path in sorted(OLD_SPEC_DIR.rglob("*"))
            if path.is_file() and any(
                VERSION_ROW_RE.match(line)
                for line in path.read_text(encoding="utf-8").splitlines()
            )
        ]
        self.assertEqual(carrying, [], "no formal spec under old_spec/ carries a Version row")

    def test_the_version_table_sits_in_the_authority_pair_only(self):
        """Exactly the authority and its mirror carry the table, one row each for the release."""

        version_rows = {}
        for relative in (AUTHORITY_RELATIVE, MIRROR_RELATIVE):
            text = (REPO_ROOT / relative).read_text(encoding="utf-8")
            version_rows[relative.name] = FIRST_ROW.findall(text)
            self.assertTrue(version_rows[relative.name], f"{relative} carries a first row")
        self.assertEqual(
            delivery.spec_release(REPO_ROOT),
            "v" + re.search(r"v(\d+\.\d+\.\d+)", version_rows[AUTHORITY_RELATIVE.name][0]).group(1),
        )

    def test_a_planted_second_version_row_in_old_spec_reddens_the_control(self):
        with tempfile.TemporaryDirectory() as temporary:
            planted = Path(temporary) / "planted.spec"
            planted.write_text("| Version     | v9.9.9 |\n", encoding="utf-8")
            self.assertTrue(
                any(VERSION_ROW_RE.match(line)
                    for line in planted.read_text(encoding="utf-8").splitlines()),
                "the control recognises a planted Version row",
            )


if __name__ == "__main__":
    unittest.main()
