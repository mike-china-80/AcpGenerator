"""Collection helpers for the suite-size gate: unittest only, no pytest.

The expected module set is derived from disk, the collected set comes from
``unittest``'s own loader with the same start directory and pattern as
``python -m unittest discover -s tests -p 'test_*.py'``, and
:func:`executed_count` runs a module for real so "at least one item" means at
least one *executed* item.

No fixture, no marker, no plugin: this module is imported as
``support.collection`` from every test module and from nothing else.
"""

import io
import unittest
from pathlib import Path

TESTS_DIR = Path(__file__).resolve().parent.parent
REPO_ROOT = TESTS_DIR.parent
PATTERN = "test_*.py"

_RUNNING = set()
_EXECUTED = {}


def expected_modules():
    """The stems of every ``tests/test_*.py`` file present on disk."""

    return {
        path.stem
        for path in sorted(TESTS_DIR.glob(PATTERN))
        if path.is_file() and path.suffix == ".py"
    }


def expected_module_paths():
    """The ``tests/test_*.py`` paths present on disk, sorted."""

    return [path for path in sorted(TESTS_DIR.glob(PATTERN)) if path.is_file()]


def _discover():
    loader = unittest.TestLoader()
    return loader.discover(str(TESTS_DIR), pattern=PATTERN)


def iter_items(suite):
    """Yield every leaf ``TestCase`` of a suite tree."""

    for test in suite:
        if isinstance(test, unittest.TestSuite):
            yield from iter_items(test)
        else:
            yield test


def collected_items():
    """The ``module.Class.method`` ids collected by the unittest loader."""

    return [item.id() for item in iter_items(_discover())]


def collected_modules():
    """The module names of every collected item."""

    return {item.__class__.__module__ for item in iter_items(_discover())}


def item_count():
    """The number of items the unittest loader collects."""

    return len(collected_items())


def _suite_items(module):
    return unittest.TestLoader().loadTestsFromModule(module)


def item_count_of(module):
    """The number of items a loader finds in ``module`` without running them."""

    return sum(1 for _ in iter_items(_suite_items(module)))


def executed_count(module):
    """Run **one** of ``module``'s items through ``unittest`` and return how many ran.

    The question is whether the module's items execute at all, not whether they pass:
    the full run answers that, and running every item here a second time was half of the
    suite's wall time (`R-OG-45.2`, a duplicate). The first collected item stands for the
    module; a module with no item runs nothing and reddens the caller.

    Runs once per module per process (memoised). A module re-entered while it is
    already running (``test_suite_size`` asking about itself) returns its item
    count instead of recursing.
    """

    name = module.__name__
    if name in _EXECUTED:
        return _EXECUTED[name]
    if name in _RUNNING:
        return item_count_of(module)
    _RUNNING.add(name)
    try:
        runner = unittest.TextTestRunner(stream=io.StringIO(), verbosity=0)
        items = list(iter_items(_suite_items(module)))
        result = runner.run(unittest.TestSuite(items[:1]))
        # A skipped class (an optional tool this host does not carry) is an item
        # that ran and said why: the suite stays green on a host without it.
        count = result.testsRun or len(result.skipped)
    finally:
        _RUNNING.discard(name)
    _EXECUTED[name] = count
    return count
