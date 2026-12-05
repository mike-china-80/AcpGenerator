"""The release authority: one file, one path constant, one ``Version`` row.

``T1a`` commit 1 repoints :func:`orchestration.delivery.spec_release` at the
release authority through the single module constant ``AUTHORITY_SPEC_PATH``;
commit 2 retires the superseded ``spec/acpgen.spec`` and enables the uniqueness
assertion below.

What is asserted here:

* the path constant names the authority, and the authority is the file the
  reader opens - a temporary tree carrying a decoy ``Version`` row in another
  spec file must not change the answer;
* the reader returns ``None`` when the authority carries no ``Version`` row, and
  when the authority is absent (no fallback to another file, no guess);
* **after the retirement**, exactly one file under ``spec/`` carries a
  ``Version`` row and it is the file ``spec_release`` resolves.

The last item is proved fail-able by a planted-violation meta test: it copies
``spec/`` into a temporary tree, plants a second ``Version`` row - in a second
file and, separately, inside the authority itself - and requires the control to
report the violation. A check that cannot redden is not a check.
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

from orchestration import delivery  # noqa: E402

SPEC_DIR = REPO_ROOT / "spec"

# The authority, written here the way the acceptance check writes it: a path
# under `spec/`, no token, no line number (spec Part A section 20 V1/V4).
AUTHORITY_RELATIVE = Path("spec") / "acpgen_and_monitor.spec"

# The uniqueness pattern of T1a's acceptance check, `grep -rl '^| *Version' spec/`,
# in Python: the row must begin the line, so a `Component version` header cannot
# match it.
VERSION_ROW_RE = re.compile(r"^\| *Version")

# The header row as the authority writes it today, replaced by fixture variants.
VERSION_ROW = re.compile(r"^\| *Version\b.*$", re.MULTILINE)


def _version_rows(spec_dir):
    """Every ``| Version`` row under ``spec_dir`` as ``(repo-relative path, line)``."""

    rows = []
    for path in sorted(Path(spec_dir).rglob("*")):
        if not path.is_file():
            continue
        relative = path.relative_to(Path(spec_dir).parent).as_posix()
        for number, line in enumerate(
            path.read_text(encoding="utf-8").splitlines(), start=1
        ):
            if VERSION_ROW_RE.match(line):
                rows.append((relative, number))
    return rows


def _carrying_files(spec_dir):
    """The repo-relative paths under ``spec_dir`` carrying a ``Version`` row."""

    return sorted({path for path, _ in _version_rows(spec_dir)})


def _authority_only_copy(spec_dir, workspace):
    """Copy ``spec_dir`` into ``workspace/spec`` and keep one ``Version`` carrier.

    The copy models the post-retirement tree in both commits: the retirement is
    what removes the second carrier, and a test that depended on its own commit
    position would pass for the wrong reason.
    """

    target = workspace / "spec"
    shutil.copytree(spec_dir, target)
    for name in _carrying_files(target):
        if Path(name) != AUTHORITY_RELATIVE:
            (workspace / name).unlink()
    return target


def _rewrite_version_row(path, replacement):
    """Replace the single ``Version`` row of ``path``; return the new text."""

    text = path.read_text(encoding="utf-8")
    rewritten, count = VERSION_ROW.subn(replacement, text, count=1)
    if count != 1:
        raise AssertionError(f"{path} carries no Version row to rewrite")
    path.write_text(rewritten, encoding="utf-8")
    return rewritten


class AuthorityResolutionTests(unittest.TestCase):
    def test_the_path_constant_names_the_release_authority(self):
        self.assertEqual(delivery.AUTHORITY_SPEC_PATH, AUTHORITY_RELATIVE)
        self.assertTrue(
            (REPO_ROOT / delivery.AUTHORITY_SPEC_PATH).is_file(),
            "the constant must resolve to a file in this tree",
        )

    def test_spec_release_reads_the_authority_and_not_another_spec_file(self):
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary)
            spec_dir = _authority_only_copy(SPEC_DIR, workspace)
            authority = workspace / delivery.AUTHORITY_SPEC_PATH
            planted = _rewrite_version_row(authority, "| Version | v9.9.9 |")
            self.assertIn("v9.9.9", planted)
            (spec_dir / "decoy.spec").write_text(
                "| Version | v1.1.1 |\n", encoding="utf-8"
            )

            self.assertEqual(delivery.spec_release(workspace), "v9.9.9")

    def test_spec_release_returns_none_when_the_version_row_is_absent(self):
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary)
            _authority_only_copy(SPEC_DIR, workspace)
            authority = workspace / delivery.AUTHORITY_SPEC_PATH
            rewritten = _rewrite_version_row(authority, "| Release | v2.3.0 |")
            self.assertNotIn("| Version", rewritten)

            self.assertIsNone(delivery.spec_release(workspace))

    def test_spec_release_returns_none_when_the_authority_is_absent(self):
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary)
            spec_dir = _authority_only_copy(SPEC_DIR, workspace)
            (spec_dir / delivery.AUTHORITY_SPEC_PATH.name).unlink()
            (spec_dir / "decoy.spec").write_text(
                "| Version | v1.1.1 |\n", encoding="utf-8"
            )

            self.assertIsNone(delivery.spec_release(workspace))


class AuthorityUniquenessTests(unittest.TestCase):
    @unittest.skip("enabled by the retirement commit: spec/acpgen.spec still carries a Version row")
    def test_exactly_one_file_under_spec_carries_a_version_row(self):
        carrying = _carrying_files(SPEC_DIR)
        self.assertEqual(
            carrying,
            [delivery.AUTHORITY_SPEC_PATH.as_posix()],
            "exactly one file under spec/ may carry a Version row, and it must be "
            "the file spec_release resolves",
        )
        self.assertEqual(len(_version_rows(SPEC_DIR)), 1, "that file carries one row")

        text = (REPO_ROOT / carrying[0]).read_text(encoding="utf-8")
        matches = list(delivery.SPEC_VERSION_RE.finditer(text))
        self.assertEqual(
            len(matches), 1, "exactly one row of the authority matches the pattern"
        )
        self.assertEqual(f"v{matches[0].group(1)}", delivery.spec_release(REPO_ROOT))

    def test_a_planted_second_version_row_reddens_the_uniqueness_control(self):
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary)
            spec_dir = _authority_only_copy(SPEC_DIR, workspace)
            self.assertEqual(
                _carrying_files(spec_dir),
                [AUTHORITY_RELATIVE.as_posix()],
                "baseline: one carrier before the planting",
            )

            (spec_dir / "decoy.spec").write_text(
                "| Version | v9.9.9 |\n", encoding="utf-8"
            )
            self.assertNotEqual(
                _carrying_files(spec_dir),
                [AUTHORITY_RELATIVE.as_posix()],
                "a second file carrying a Version row must redden the file-set control",
            )

            (spec_dir / "decoy.spec").unlink()
            authority = workspace / AUTHORITY_RELATIVE
            authority.write_text(
                authority.read_text(encoding="utf-8") + "\n| Version | v9.9.9 |\n",
                encoding="utf-8",
            )
            self.assertEqual(
                len(_version_rows(spec_dir)),
                2,
                "a second row inside the authority must redden the row-count control",
            )


if __name__ == "__main__":
    unittest.main()
