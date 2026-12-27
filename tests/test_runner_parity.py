"""Runner parity: ``unittest`` and ``pytest`` see the same suite.

``unittest`` has no ``--collect-only``, so its side is the loader of
:mod:`support.collection` (same start directory, same ``test_*.py`` pattern) and
``pytest`` runs in a subprocess with ``--collect-only``. The two id shapes are
normalised to one form before comparison::

    pytest   tests/test_suite_size.py::CollectionIntegrityTests::test_min_tests_floor
    unittest test_suite_size.CollectionIntegrityTests.test_min_tests_floor
             -> tests/test_suite_size.py::CollectionIntegrityTests::test_min_tests_floor

The mapping is ``<module>.<Class>.<method>`` -> ``tests/<module>.py::<Class>::<method>``,
which is pytest's default (``prepend`` import mode) shape for a ``tests/`` tree
without ``__init__.py``.
"""

import importlib.util
import os
import site
import subprocess
import sys
import unittest

import support.collection as collection

REPO_ROOT = collection.REPO_ROOT
TESTS_DIR = collection.TESTS_DIR
PYTEST_ARGS = ["-q", "-p", "no:cacheprovider", "--collect-only", "tests"]
TIMEOUT_SECONDS = 300


def _unittest_ids():
    """The unittest loader's ids, normalised to the pytest shape."""

    normalised = set()
    for identifier in collection.collected_items():
        module, class_name, method = identifier.rsplit(".", 2)
        normalised.add(f"tests/{module}.py::{class_name}::{method}")
    return normalised


def _child_env():
    """The environment of the pytest child, with this interpreter's user site.

    The suite names an empty ``HOME``, from which a child would derive an empty
    user site and lose a ``pytest`` installed there. ``site`` read the real one
    at start-up.
    """

    env = os.environ.copy()
    if site.ENABLE_USER_SITE:
        env["PYTHONUSERBASE"] = site.getuserbase()
    return env


def _run_pytest():
    return subprocess.run(
        [sys.executable, "-B", "-m", "pytest", *PYTEST_ARGS],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        timeout=TIMEOUT_SECONDS,
        env=_child_env(),
    )


def _pytest_ids(stdout):
    """The node ids pytest collected, one per reported line."""

    found = set()
    for line in stdout.splitlines():
        text = line.strip()
        if text.startswith("tests/") and "::" in text and "[" not in text:
            found.add(text)
    return found


class RunnerParityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if importlib.util.find_spec("pytest") is None:
            raise unittest.SkipTest(
                "pytest is not installed in this interpreter; install it with "
                "pip install -e '.[test]'"
            )
        cls.result = _run_pytest()

    def test_pytest_collects_without_error(self):
        self.assertEqual(
            self.result.returncode,
            0,
            f"pytest --collect-only failed: {self.result.stderr.strip()[-800:]}",
        )

    def test_same_module_set_and_item_count(self):
        pytest_ids = _pytest_ids(self.result.stdout)
        self.assertTrue(pytest_ids, "pytest collected nothing")
        unittest_ids = _unittest_ids()
        self.assertEqual(
            {identifier.split("::")[0] for identifier in unittest_ids},
            {identifier.split("::")[0] for identifier in pytest_ids},
            "both runners must collect the same module set",
        )
        self.assertEqual(
            len(unittest_ids),
            len(pytest_ids),
            "both runners must collect the same number of items",
        )
        self.assertEqual(unittest_ids, pytest_ids)


if __name__ == "__main__":
    unittest.main()
