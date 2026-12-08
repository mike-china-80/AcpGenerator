"""Component-spec ownership: one owner row per file, and the set is derived.

``I1a`` of the approved plan lands this module with one bullet in ``AGENTS.md``
and this predicate over it. The predicate is the acceptance check itself:

* the component-spec set is **derived** from the enumeration — every file under
  ``old_spec/`` that carries a ``Component version`` row and no ``Version`` row —
  and never typed, so a withdrawal of one file moves the set without amending a
  constant here;
* every derived path is named in the ownership bullet, which is what ``0 unnamed
  component specs`` means;
* a file that carries neither row is not in the set, and a file that carries a
  ``Version`` row is the release authority, not a component.

Each assertion is proved fail-able by a planted control: the derived set is
non-empty first (an empty universe passes every subset test), and each control
mutates a copy of the text or of the tree and requires the predicate to redden.
"""

import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SPEC_DIR = REPO_ROOT / "old_spec"
AGENTS_MD = REPO_ROOT / "AGENTS.md"

# The two header rows, line-anchored on the row label, exactly as the specs
# write them. A `Component version` row cannot match the `Version` pattern,
# because the label is anchored and the words differ.
COMPONENT_VERSION_ROW_RE = re.compile(r"^\| *Component version", re.MULTILINE)
VERSION_ROW_RE = re.compile(r"^\| *Version\b", re.MULTILINE)

# The ownership bullet: its opening marker and the bullet that follows it.
OWNERSHIP_MARKER = "- **Component-spec ownership.**"
BULLET_BOUNDARY_RE = re.compile(r"^- \*\*", re.MULTILINE)

# The three roles the bullet names once and applies to every component spec.
OWNERSHIP_ROLES = ("developer", "itso", "spec_specialist")


def component_specs(spec_dir):
    """The derived set: ``Component version`` row and no ``Version`` row."""

    found = []
    for path in sorted(Path(spec_dir).rglob("*.spec")):
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        if COMPONENT_VERSION_ROW_RE.search(text) and not VERSION_ROW_RE.search(
            text
        ):
            found.append(path.relative_to(Path(spec_dir).parent).as_posix())
    return found


def spec_files(spec_dir):
    """Every file under ``old_spec/``, derived, for the universe-first assertion."""

    return sorted(
        path.relative_to(Path(spec_dir).parent).as_posix()
        for path in Path(spec_dir).rglob("*")
        if path.is_file()
    )


def ownership_bullet(text):
    """The text of the ownership bullet, from its marker to the next bullet."""

    start = text.index(OWNERSHIP_MARKER)
    rest = text[start + len(OWNERSHIP_MARKER) :]
    match = BULLET_BOUNDARY_RE.search(rest)
    return rest if match is None else rest[: match.start()]


def named_specs(bullet):
    """Every ``old_spec/<name>.spec`` path the bullet names."""

    return sorted(set(re.findall(r"old_spec/[\w.-]+\.spec", bullet)))


def unnamed(derived, named):
    return [path for path in derived if path not in named]


class ComponentSpecOwnershipPredicateTests(unittest.TestCase):
    """`AC-24`: 0 unnamed component specs, over a derived set."""

    def setUp(self):
        self.agents = AGENTS_MD.read_text(encoding="utf-8")
        self.bullet = ownership_bullet(self.agents)
        self.derived = component_specs(SPEC_DIR)
        self.named = named_specs(self.bullet)

    def test_the_universe_is_non_empty_before_any_subset_claim(self):
        self.assertGreater(
            len(spec_files(SPEC_DIR)),
            0,
            "an empty old_spec/ passes every subset test vacuously",
        )
        self.assertGreater(
            len(self.derived),
            0,
            "the component-spec set must be derived, and it must not be empty",
        )

    def test_the_predicate_reports_zero_unnamed_component_specs(self):
        self.assertEqual(
            unnamed(self.derived, self.named),
            [],
            f"derived {self.derived}, named {self.named}",
        )

    def test_every_owner_role_is_named_once_for_the_set(self):
        for role in OWNERSHIP_ROLES:
            self.assertIn(
                role,
                self.bullet,
                f"the ownership bullet must name the {role} role",
            )

    def test_the_set_is_derived_and_not_typed(self):
        with tempfile.TemporaryDirectory() as tmp:
            tree = Path(tmp) / "old_spec"
            shutil.copytree(SPEC_DIR, tree)
            derived_before = component_specs(tree)
            (tree / "neither-row.spec").write_text(
                "# A file with neither header row\n", encoding="utf-8"
            )
            self.assertEqual(
                component_specs(tree),
                derived_before,
                "a file carrying neither row is not in the set",
            )
            (tree / "authority-copy.spec").write_text(
                "| Version | v0 |\n| Component version | other |\n",
                encoding="utf-8",
            )
            self.assertEqual(
                component_specs(tree),
                derived_before,
                "a file carrying a Version row is the authority, not a component",
            )
            (tree / "new-component.spec").write_text(
                "| Component version | v0 |\n", encoding="utf-8"
            )
            self.assertEqual(
                component_specs(tree),
                sorted(derived_before + ["old_spec/new-component.spec"]),
                "a new component spec joins the set with no code change",
            )

    def test_deleting_the_part_c_owner_row_reddens(self):
        planted = self.bullet.replace(
            "  `old_spec/monitoring.spec` (Part C) and ", "  ", 1
        )
        self.assertNotEqual(planted, self.bullet, "the planting must change the text")
        self.assertIn(
            "old_spec/monitoring.spec",
            unnamed(["old_spec/monitoring.spec"], named_specs(planted)),
            "an ownerless Part C spec must redden the predicate",
        )

    def test_a_component_spec_outside_the_bullet_reddens(self):
        self.assertIn(
            "old_spec/brand-new.spec",
            unnamed(["old_spec/brand-new.spec"], self.named),
            "a component spec the bullet does not name must redden the predicate",
        )

    def test_the_purchase_spec_is_named_before_it_exists(self):
        self.assertIn(
            "old_spec/achat-web.spec",
            self.named,
            "the bullet names the component spec the next increment lands",
        )

    def test_the_bullet_stops_at_the_next_bullet(self):
        self.assertNotIn(
            "- **",
            self.bullet,
            "the slice must not run past its own bullet into the next one",
        )


if __name__ == "__main__":
    unittest.main()
