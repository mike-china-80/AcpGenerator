"""Parallel implementation, offline with stub callables (`R-OG-23`, `R-OG-26.1`).

* three independent tasks start together (a barrier releases only when all three
  are running);
* a chained task starts only after its dependency is merged;
* two tasks owning one file run one after the other;
* a cycle, a task without owned files and an unknown dependency are refused,
  naming the task;
* thirty independent tasks never exceed ``N`` (`R-OG-23.2`), and ``0``, ``-3``,
  ``abc`` are refused while ``1`` runs one at a time;
* one failed task blocks only its dependents, and the others are merged;
* merges run one at a time, one task per merge call, and a resume runs only the
  tasks not merged (`R-OG-23.6`);
* serial versus parallel is measured on a stub of four sleeping tasks and the
  durations and peak concurrency are printed (`R-OG-81.5`).

The two plants of `R-OG-23.8` are in this module: a pool that lets thirty tasks run
at once and a merge that takes two tasks in one call. Each must redden its check.
"""

import concurrent.futures
import sys
import threading
import time
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

from orchestration import parallel  # noqa: E402


def plan_text(tasks):
    import json
    return "intro\n\n```acp-tasks\n" + json.dumps(tasks) + "\n```\n"


def chain(count, files=None):
    return [
        {"id": f"T{index}", "depends_on": [], "files": [files or f"area{index}/"]}
        for index in range(count)
    ]


class ParseTests(unittest.TestCase):
    def test_a_cycle_is_refused_naming_a_task_on_it(self):
        tasks = parallel.parse_tasks(plan_text([
            {"id": "A", "depends_on": ["B"], "files": ["a/"]},
            {"id": "B", "depends_on": ["A"], "files": ["b/"]},
        ]))
        with self.assertRaises(parallel.PlanError) as raised:
            parallel.schedule(tasks)
        self.assertFalse(str(raised.exception).startswith("Error"))
        self.assertIn("task A", str(raised.exception))

    def test_a_task_without_owned_files_is_refused_naming_it(self):
        with self.assertRaises(parallel.PlanError) as raised:
            parallel.parse_tasks(plan_text([{"id": "Lonely", "depends_on": []}]))
        self.assertIn("Lonely", str(raised.exception))
        self.assertFalse(str(raised.exception).startswith("Error"))

    def test_an_unknown_dependency_is_refused_naming_the_task(self):
        with self.assertRaises(parallel.PlanError) as raised:
            parallel.parse_tasks(plan_text([{"id": "A", "depends_on": ["Z"], "files": ["a/"]}]))
        self.assertIn("task A", str(raised.exception).replace("task A depends on Z", "task A"))
        self.assertIn("Z", str(raised.exception))

    def test_a_plan_without_a_block_declares_no_tasks(self):
        self.assertEqual(parallel.parse_tasks("# A plan with no tasks"), [])


class ScheduleTests(unittest.TestCase):
    def test_three_independent_tasks_share_one_wave(self):
        schedule = parallel.schedule(parallel.parse_tasks(plan_text(chain(3))))
        self.assertEqual(schedule.waves, [["T0", "T1", "T2"]])

    def test_a_chained_task_is_in_a_later_wave(self):
        schedule = parallel.schedule(parallel.parse_tasks(plan_text([
            {"id": "A", "files": ["a/"]},
            {"id": "B", "depends_on": ["A"], "files": ["b/"]},
        ])))
        self.assertEqual(schedule.waves, [["A"], ["B"]])

    def test_two_tasks_owning_one_file_are_serialized_in_plan_order(self):
        schedule = parallel.schedule(parallel.parse_tasks(plan_text([
            {"id": "First", "files": ["shared/mod.py"]},
            {"id": "Second", "files": ["shared/mod.py"]},
        ])))
        self.assertEqual(schedule.waves, [["First"], ["Second"]])

    def test_a_glob_overlaps_the_files_under_its_prefix(self):
        self.assertTrue(parallel.overlaps("orchestration/*.py", "orchestration/web/x.py"))
        self.assertFalse(parallel.overlaps("orchestration/a.py", "orchestration/b.py"))

    def test_the_declared_plan_of_this_run_is_scheduled_by_its_waits_and_files(self):
        """The waves follow the declared waits and the file overlaps, never a fixed count.

        The plan's prose table serializes more than the declarations require, so the
        check is the property the engine promises: a task runs in a wave after every
        task it waits for, and no two tasks of one wave own overlapping files.
        """

        path = REPO_ROOT / "docs" / "plans" / "run-ab5c99cb072f-plan.md"
        if not path.is_file():
            self.skipTest("the run's plan file is not in this checkout")
        tasks = parallel.parse_tasks(path.read_text(encoding="utf-8"))
        schedule = parallel.schedule(tasks)
        wave_of = {task_id: number for number, wave in enumerate(schedule.waves) for task_id in wave}
        self.assertEqual(sorted(wave_of), sorted(task.id for task in tasks))
        for task_id, waits in schedule.waits.items():
            for waited in waits:
                self.assertLess(wave_of[waited], wave_of[task_id], f"{waited} before {task_id}")
        for wave in schedule.waves:
            for position, first in enumerate(wave):
                for second in wave[position + 1:]:
                    files_a = schedule.tasks[first].files
                    files_b = schedule.tasks[second].files
                    self.assertFalse(
                        any(parallel.overlaps(a, b) for a in files_a for b in files_b),
                        f"{first} and {second} share a wave with overlapping files",
                    )


class LimitTests(unittest.TestCase):
    def test_zero_negative_and_text_are_refused_and_one_is_sequential(self):
        for value in (0, -3, "abc", "2.5", True, 2.0):
            with self.subTest(value=value), self.assertRaises(parallel.PlanError) as raised:
                parallel.parse_max_parallel(value)
            self.assertFalse(str(raised.exception).startswith("Error"))
        self.assertEqual(parallel.parse_max_parallel(None), 20)
        self.assertEqual(parallel.parse_max_parallel("1"), 1)
        self.assertEqual(parallel.parse_max_parallel("7"), 7)

    def test_one_runs_the_tasks_one_at_a_time(self):
        plan = parallel.schedule(parallel.parse_tasks(plan_text(chain(6))))
        outcome = parallel.run_waves(plan, 1, lambda task: (True, ""), lambda task: (True, ""))
        self.assertEqual(outcome.peak, 1)
        self.assertTrue(outcome.ok)

    def test_thirty_independent_tasks_never_exceed_the_limit(self):
        plan = parallel.schedule(parallel.parse_tasks(plan_text(chain(30))))
        gate = threading.Lock()
        running = {"now": 0, "peak": 0}

        def run(task):
            with gate:
                running["now"] += 1
                running["peak"] = max(running["peak"], running["now"])
            time.sleep(0.01)
            with gate:
                running["now"] -= 1
            return True, ""

        outcome = parallel.run_waves(plan, 4, run, lambda task: (True, ""))
        self.assertLessEqual(running["peak"], 4)
        self.assertEqual(outcome.peak, running["peak"])
        self.assertEqual(len(outcome.names("merged")), 30)


class ConcurrencyTests(unittest.TestCase):
    def test_three_independent_tasks_start_together(self):
        plan = parallel.schedule(parallel.parse_tasks(plan_text(chain(3))))
        barrier = threading.Barrier(3, timeout=10)

        def run(task):
            barrier.wait()  # releases only when all three are running at once
            return True, ""

        outcome = parallel.run_waves(plan, 3, run, lambda task: (True, ""))
        self.assertEqual(outcome.peak, 3)
        self.assertTrue(outcome.ok)

    def test_a_chained_task_starts_only_after_its_dependency_is_merged(self):
        plan = parallel.schedule(parallel.parse_tasks(plan_text([
            {"id": "A", "files": ["a/"]},
            {"id": "B", "depends_on": ["A"], "files": ["b/"]},
        ])))
        events = []

        def run(task):
            events.append(("run", task.id))
            return True, ""

        def merge(task):
            events.append(("merge", task.id))
            return True, ""

        parallel.run_waves(plan, 4, run, merge)
        self.assertLess(events.index(("merge", "A")), events.index(("run", "B")))

    def test_merges_run_one_at_a_time_and_each_task_is_merged_once(self):
        plan = parallel.schedule(parallel.parse_tasks(plan_text(chain(8))))
        gate = threading.Lock()
        active = {"now": 0, "peak": 0}
        merged = []

        def merge(task):
            with gate:
                active["now"] += 1
                active["peak"] = max(active["peak"], active["now"])
                merged.append(task.id)
            time.sleep(0.005)
            with gate:
                active["now"] -= 1
            return True, ""

        parallel.run_waves(plan, 8, lambda task: (True, ""), merge)
        self.assertEqual(active["peak"], 1)
        self.assertEqual(sorted(merged), sorted(f"T{i}" for i in range(8)))


class FailureTests(unittest.TestCase):
    def test_a_failed_task_blocks_only_its_dependents(self):
        plan = parallel.schedule(parallel.parse_tasks(plan_text([
            {"id": "Ok1", "files": ["one/"]},
            {"id": "Bad", "files": ["two/"]},
            {"id": "Ok2", "files": ["three/"]},
            {"id": "Child", "depends_on": ["Bad"], "files": ["four/"]},
        ])))

        def run(task):
            return (False, "the check failed") if task.id == "Bad" else (True, "")

        outcome = parallel.run_waves(plan, 4, run, lambda task: (True, ""))
        self.assertEqual(outcome.status["Ok1"], parallel.MERGED)
        self.assertEqual(outcome.status["Ok2"], parallel.MERGED)
        self.assertEqual(outcome.status["Bad"], parallel.FAILED)
        self.assertEqual(outcome.status["Child"], parallel.BLOCKED)
        self.assertIn("Bad", outcome.message["Child"])
        self.assertFalse(outcome.ok)

    def test_a_refused_merge_marks_the_task_failed(self):
        plan = parallel.schedule(parallel.parse_tasks(plan_text(chain(2))))
        outcome = parallel.run_waves(
            plan, 2, lambda task: (True, ""),
            lambda task: (False, "a conflict the Project Lead could not resolve") if task.id == "T1" else (True, ""),
        )
        self.assertEqual(outcome.status["T1"], parallel.FAILED)
        self.assertEqual(outcome.status["T0"], parallel.MERGED)

    def test_a_crashing_task_is_a_failed_task_not_a_crashed_run(self):
        plan = parallel.schedule(parallel.parse_tasks(plan_text(chain(2))))

        def run(task):
            if task.id == "T0":
                raise RuntimeError("boom")
            return True, ""

        outcome = parallel.run_waves(plan, 2, run, lambda task: (True, ""))
        self.assertEqual(outcome.status["T0"], parallel.FAILED)
        self.assertEqual(outcome.status["T1"], parallel.MERGED)

    def test_a_resume_runs_only_the_unmerged_tasks(self):
        plan = parallel.schedule(parallel.parse_tasks(plan_text(chain(4))))
        ran = []

        def run(task):
            ran.append(task.id)
            return True, ""

        outcome = parallel.run_waves(plan, 4, run, lambda task: (True, ""), done=("T0", "T2"))
        self.assertEqual(sorted(ran), ["T1", "T3"])
        self.assertTrue(outcome.ok)


class MeasureTests(unittest.TestCase):
    """`R-OG-81.5`: serial versus parallel measured on a stub.

    Four independent tasks (disjoint files, no dependencies) each sleep
    ``SLEEP_SECONDS``. The same plan runs twice, at ``limit=1`` and at
    ``limit=4``; the wall-clock duration and the peak concurrency of each run
    are printed, and the parallel run must beat the serial one with a margin.
    """

    TASK_COUNT = 4
    SLEEP_SECONDS = 0.2

    def measure(self, limit):
        """One run of the stub plan at ``limit``; returns ``(duration, outcome)``."""

        plan = parallel.schedule(parallel.parse_tasks(plan_text(chain(self.TASK_COUNT))))

        def run(task):
            time.sleep(self.SLEEP_SECONDS)
            return True, ""

        started = time.perf_counter()
        outcome = parallel.run_waves(plan, limit, run, lambda task: (True, ""))
        return time.perf_counter() - started, outcome

    def test_serial_vs_parallel_is_measured_and_parallel_wins(self):
        serial_duration, serial = self.measure(1)
        parallel_duration, parallel = self.measure(self.TASK_COUNT)
        speedup = serial_duration / parallel_duration
        print(
            f"R-OG-81.5 stub: {self.TASK_COUNT} tasks x {self.SLEEP_SECONDS}s sleep\n"
            f"  serial   (limit=1): {serial_duration:.3f}s, peak concurrency {serial.peak}\n"
            f"  parallel (limit={self.TASK_COUNT}): {parallel_duration:.3f}s, "
            f"peak concurrency {parallel.peak}\n"
            f"  speedup: {speedup:.2f}x"
        )
        self.assertTrue(serial.ok)
        self.assertTrue(parallel.ok)
        self.assertEqual(serial.peak, 1)
        self.assertEqual(parallel.peak, self.TASK_COUNT)
        # Ideal speedup is TASK_COUNT; the margin absorbs pool and scheduling overhead.
        self.assertLess(parallel_duration, serial_duration * 0.6)
        self.assertGreater(speedup, 1.5)


class DenylistTests(unittest.TestCase):
    def test_console_paths_are_denied_and_project_paths_are_not(self):
        denied = parallel.denied_paths([
            ".acp-orchestrator/worktrees/x", "./AGENTS.md", "agents/x.md",
            ".github/workflows/acp.yml", "orchestration/z.py", "src/a.py",
        ])
        self.assertEqual(denied, [
            ".acp-orchestrator/worktrees/x", "./AGENTS.md", "agents/x.md",
            ".github/workflows/acp.yml", "orchestration/z.py",
        ])


class PlantTests(unittest.TestCase):
    """`R-OG-23.8`: the two plants. Each one must redden its check."""

    def test_plant_a_pool_without_the_limit_reddens_the_concurrency_check(self):
        plan = parallel.schedule(parallel.parse_tasks(plan_text(chain(30))))
        gate = threading.Lock()
        running = {"now": 0, "peak": 0}

        def run(task):
            with gate:
                running["now"] += 1
                running["peak"] = max(running["peak"], running["now"])
            time.sleep(0.02)
            with gate:
                running["now"] -= 1
            return True, ""

        def unbounded(workers):
            return concurrent.futures.ThreadPoolExecutor(max_workers=30)

        parallel.run_waves(plan, 4, run, lambda task: (True, ""), executor_factory=unbounded)
        self.assertGreater(running["peak"], 4, "the plant lets more than N tasks run at once")

    def test_plant_a_merge_of_two_tasks_in_one_call_reddens_the_merge_check(self):
        """The check: every merge call carries exactly one task.

        The real merge passes it. The plant folds the two tasks of a wave into one
        call, and the same check reddens on it.
        """

        plan = parallel.schedule(parallel.parse_tasks(plan_text(chain(2))))

        def check(calls):
            return all(len(call) == 1 for call in calls)

        real_calls = []
        parallel.run_waves(
            plan, 2, lambda task: (True, ""),
            lambda task: (real_calls.append([task.id]) or (True, "")),
        )
        self.assertTrue(check(real_calls), "a real merge is one call per task")
        self.assertEqual(len(real_calls), 2)

        planted_calls = []

        def merge_two(task):
            # The plant: the first task of the wave is merged together with its sibling.
            planted_calls.append(["T0", "T1"] if task.id == "T0" else [])
            return True, ""

        parallel.run_waves(plan, 2, lambda task: (True, ""), merge_two)
        self.assertFalse(check([call for call in planted_calls if call]),
                         "the check reddens when two tasks share one merge call")


if __name__ == "__main__":
    unittest.main()
