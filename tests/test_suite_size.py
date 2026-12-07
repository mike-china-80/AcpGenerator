"""Collection integrity (plan section 4): one unittest tree, disk-set equality.

``MIN_TESTS`` is a **floor fixed at L0** and never raised by a later task: a floor
lets a later task add tests without editing an L0-owned file, which equality
would force. Every other assertion here is an equality, because it can be.
"""

import ast
import sys
import tomllib
import unittest

import support.collection as collection
import support.staticscan as staticscan

MIN_TESTS = 55

SELF_MODULE = "test_suite_size"
FORBIDDEN_PATHS = ("__init__.py", "conftest.py")

# The first-party set is the packaging include of the installer, never the
# on-disk directories: a directory named after a third-party package would
# otherwise make ``import oracledb`` green. The two entries below are imported
# by the suite and are not packaged.
PACKAGING_INCLUDE = "include"
PACKAGING_SECTION = ("tool", "setuptools", "packages", "find", PACKAGING_INCLUDE)
UNINSTALLED_FIRST_PARTY = {"orchestration", "support"}


def first_party_packages():
    """The packaged first-party packages plus the named uninstalled ones."""

    with (collection.REPO_ROOT / "pyproject.toml").open("rb") as handle:
        section = tomllib.load(handle)
    for key in PACKAGING_SECTION:
        section = section[key]  # A missing section fails hard: no disk fallback.
    if not isinstance(section, list) or not section:
        raise AssertionError("pyproject.toml declares no packaging include")
    return {str(entry).rstrip("*").rstrip(".") for entry in section} | UNINSTALLED_FIRST_PARTY


class CollectionIntegrityTests(unittest.TestCase):
    def test_expected_set_equals_collected_set(self):
        expected = collection.expected_modules()
        collected = collection.collected_modules()
        self.assertTrue(expected, "tests/ must contain at least one test module")
        self.assertEqual(sorted(expected), sorted(collected))

    def test_every_module_executes_at_least_one_item(self):
        for name in sorted(collection.expected_modules()):
            with self.subTest(module=name):
                module = __import__(name)
                if name == SELF_MODULE:
                    # This module's items are executing while this assertion runs;
                    # re-running it here would only recurse into itself.
                    self.assertGreaterEqual(collection.item_count_of(module), 1)
                    continue
                self.assertGreaterEqual(
                    collection.executed_count(module),
                    1,
                    f"{name} executed no test item",
                )

    def test_min_tests_floor(self):
        self.assertGreaterEqual(
            collection.item_count(),
            MIN_TESTS,
            f"the suite must keep at least {MIN_TESTS} collected items",
        )

    def test_no_package_or_conftest_file(self):
        for name in FORBIDDEN_PATHS:
            with self.subTest(name=name):
                self.assertFalse((collection.TESTS_DIR / name).exists())

    def test_no_test_module_imports_pytest_or_defines_a_marker(self):
        for path in collection.expected_module_paths():
            with self.subTest(path=path.name):
                self.assertNotIn("pytest", staticscan.absolute_modules(path))
                tree = staticscan.parse(path)
                for node in ast.walk(tree):
                    if isinstance(node, ast.Assign):
                        for target in node.targets:
                            if isinstance(target, ast.Name):
                                self.assertNotEqual(
                                    target.id,
                                    "pytestmark",
                                    f"{path.name} defines a pytest marker",
                                )
                    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        self.assertFalse(
                            node.name.startswith("pytest_"),
                            f"{path.name} defines a pytest hook",
                        )
                        for decorator in node.decorator_list:
                            name = ast.unparse(decorator)
                            self.assertNotIn("fixture", name)

    def test_suite_imports_only_stdlib_and_first_party_packages(self):
        allowed = set(sys.stdlib_module_names) | set(staticscan.EXTRA_STDLIB)
        allowed |= first_party_packages()
        for path in collection.expected_module_paths():
            with self.subTest(path=path.name):
                extra = staticscan.absolute_modules(path) - allowed
                self.assertEqual(extra, set())
                self.assertFalse(
                    {name for name in staticscan.absolute_modules(path) if name.startswith("test_")},
                    "a test module must not import another test module",
                )


if __name__ == "__main__":
    unittest.main()
