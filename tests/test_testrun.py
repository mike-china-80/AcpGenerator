"""The sharded test command (`R-OG-26.2`, `R-OG-26.5`), offline on a synthetic suite.

The end-to-end checks run real worker processes over a three-module synthetic
``tests`` directory. The plants reddens each rule: a dropped shard, a crashed shard,
two shards that would share one store, and a repeated module.
"""

import shutil
import tempfile
import unittest
from pathlib import Path

from orchestration import testrun

PASSING = "import unittest\n\nclass T(unittest.TestCase):\n    def test_one(self):\n        self.assertTrue(True)\n"
PASSING_TWO = PASSING + "    def test_two(self):\n        self.assertEqual(1, 1)\n"
CRASHING = "import os\n\nos._exit(3)\n"


class Synthetic(unittest.TestCase):
    def setUp(self):
        self.directory = Path(tempfile.mkdtemp(prefix="acp-testrun-"))
        self.addCleanup(shutil.rmtree, self.directory, True)
        self.tests = self.directory / "tests"
        self.tests.mkdir()
        (self.tests / "test_alpha.py").write_text(PASSING_TWO, encoding="utf-8")
        (self.tests / "test_beta.py").write_text(PASSING, encoding="utf-8")
        (self.tests / "test_gamma.py").write_text(PASSING, encoding="utf-8")

    def quiet(self, _text):
        pass


class ArgumentTests(unittest.TestCase):
    def test_a_positive_jobs_value_is_accepted(self):
        self.assertEqual(testrun.parse_jobs("4"), 4)
        self.assertEqual(testrun.parse_jobs("1"), 1)

    def test_zero_minus_three_and_text_are_refused(self):
        for value in ("0", "-3", "abc", ""):
            with self.subTest(value=value), self.assertRaisesRegex(testrun.TestPlanError, "positive integer"):
                testrun.parse_jobs(value)

    def test_the_default_is_the_cpus_capped_at_eight(self):
        self.assertTrue(1 <= testrun.default_jobs() <= testrun.DEFAULT_JOBS_CAP)


class PlanTests(Synthetic):
    def test_the_union_of_the_shards_is_the_serial_set_with_no_module_twice(self):
        modules = testrun.discover_modules(self.tests)
        for jobs in (1, 2, 3, 8):
            with self.subTest(jobs=jobs):
                shards = testrun.plan_shards(modules, jobs)
                flat = [module for shard in shards for module in shard.modules]
                self.assertEqual(sorted(flat), sorted(modules))
                self.assertEqual(len(flat), len(set(flat)))

    def test_two_shards_that_would_share_a_store_are_refused(self):
        """Plant (`R-OG-26.5`): two shards that name one directory are refused by `prepare`."""

        shards = testrun.plan_shards(testrun.discover_modules(self.tests), 2)
        shards[1].index = shards[0].index  # both shards now name the same temporary directory
        root = self.directory / "root"
        root.mkdir()
        with self.assertRaisesRegex(testrun.TestPlanError, "share one"):
            testrun.prepare(shards, root)
        self.assertEqual(list(root.iterdir()), [], "a refused plan makes no directory")


class MergeTests(Synthetic):
    def report(self, shard, modules, tests, failed=False):
        return testrun.ShardReport(shard=shard, modules=modules, returncode=1 if failed else 0,
                                   tests=tests, result="FAILED" if failed else "OK", failed=failed)

    def test_a_clean_merge_is_ok_and_counts_every_test(self):
        merged = testrun.merge([self.report(0, ["test_a"], 2), self.report(1, ["test_b"], 1)],
                               ["test_a", "test_b"])
        self.assertTrue(merged["ok"])
        self.assertEqual(merged["tests"], 3)

    def test_plant_a_dropped_shard_reddens_the_run(self):
        """Plant (`R-OG-26.5`): a shard that never reports is missing, and the run fails."""

        merged = testrun.merge([self.report(0, ["test_a"], 2)], ["test_a", "test_b"])
        self.assertFalse(merged["ok"])
        self.assertEqual(merged["missing"], ["test_b"])

    def test_a_crashed_shard_fails_the_run(self):
        merged = testrun.merge([self.report(0, ["test_a"], 0, failed=True), self.report(1, ["test_b"], 1)],
                               ["test_a", "test_b"])
        self.assertFalse(merged["ok"])
        self.assertEqual(merged["failed"], [0])

    def test_a_repeated_module_fails_the_run(self):
        merged = testrun.merge([self.report(0, ["test_a"], 2), self.report(1, ["test_a"], 2)], ["test_a"])
        self.assertFalse(merged["ok"])
        self.assertEqual(merged["repeated"], ["test_a"])


class EndToEndTests(Synthetic):
    def test_the_serial_and_the_sharded_runs_find_the_same_tests(self):
        serial_status, serial = testrun.run(1, tests=self.tests, log=self.quiet)
        sharded_status, sharded = testrun.run(3, tests=self.tests, log=self.quiet)
        self.assertEqual((serial_status, sharded_status), (0, 0))
        self.assertEqual(serial["tests"], sharded["tests"])
        self.assertEqual(sharded["tests"], 4)
        self.assertEqual(sharded["shards"], 3)

    def test_a_crashed_module_reddens_the_sharded_run(self):
        """Plant (`R-OG-26.5`): a worker that exits without a report fails the run."""

        (self.tests / "test_gamma.py").write_text(CRASHING, encoding="utf-8")
        status, merged = testrun.run(3, tests=self.tests, log=self.quiet)
        self.assertEqual(status, 1)
        self.assertTrue(merged["failed"])



class FullSuiteGateTests(Synthetic):
    """`R-OG-26.3`: one gate after the last merge; red blocks in prod and is recorded in dev."""

    def workspace(self, passing):
        from orchestration import implementation
        root = self.directory / "project"
        (root / "tests").mkdir(parents=True)
        (root / "tests" / "test_ok.py").write_text(PASSING, encoding="utf-8")
        if not passing:
            (root / "tests" / "test_red.py").write_text(
                "import unittest\n\nclass R(unittest.TestCase):\n"
                "    def test_red(self):\n        self.fail('integrated branch is red')\n",
                encoding="utf-8")
        (root / "docs" / "tasks").mkdir(parents=True)
        return root, implementation

    def run_record(self, phase):
        return {"id": "run-gate", "phase": phase}

    def test_a_green_integrated_branch_passes_the_gate(self):
        root, implementation = self.workspace(passing=True)
        status, text = implementation.full_suite_gate(None, root, self.run_record("dev"), 2, log=self.quiet)
        self.assertEqual(status, "passed")
        self.assertIn("ran once", text)

    def test_a_red_integrated_branch_is_recorded_and_does_not_block_in_dev(self):
        root, implementation = self.workspace(passing=False)
        status, text = implementation.full_suite_gate(None, root, self.run_record("dev"), 2, log=self.quiet)
        self.assertEqual(status, "passed")
        self.assertIn("Recorded as a reservation", text)
        decisions = (root / "docs" / "tasks" / "run-run-gate-decisions.md").read_text(encoding="utf-8")
        self.assertIn("Full-suite gate", decisions)

    def test_plant_a_red_integrated_branch_fails_the_step_in_prod(self):
        """Plant (`R-OG-26.3`): the same red suite reddens the step when the phase is prod."""

        root, implementation = self.workspace(passing=False)
        status, text = implementation.full_suite_gate(None, root, self.run_record("prod"), 2, log=self.quiet)
        self.assertEqual(status, "failed")
        self.assertIn("red on the integrated branch", text)

    def test_a_project_without_tests_has_nothing_to_gate(self):
        from orchestration import implementation
        root = self.directory / "bare"
        root.mkdir()
        status, text = implementation.full_suite_gate(None, root, self.run_record("prod"), 2, log=self.quiet)
        self.assertEqual(status, "passed")
        self.assertIn("nothing to run", text)


if __name__ == "__main__":
    unittest.main()
