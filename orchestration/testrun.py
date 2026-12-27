"""The console's test command with ``--jobs N`` (`R-OG-26.2`, `R-OG-26.5`).

The test modules of ``tests/`` are split over ``N`` worker processes (shards). Each
shard has its own temporary directory, its own store directory inside it, and port
0 for any socket it opens, so no two shards share state. ``--jobs 1`` runs the same
modules in one process and prints the serial report.

A shard that fails, crashes or prints no report fails the run, and the merged
report names it. Plans are validated before anything starts: two shards that would
share a temporary or store directory, a module that lands in two shards, or a
module that is dropped, are refused (`R-OG-26.5`).

Standard library only, UTF-8 at every boundary (`R-OG-30`).
"""

import concurrent.futures
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass, field
from pathlib import Path

from .control import INTERRUPT

#: The console's repository root, from which ``tests/`` is found.
REPOSITORY = Path(__file__).resolve().parent.parent
TESTS = REPOSITORY / "tests"
#: The default ceiling of the default number of shards (`R-OG-26.2`).
DEFAULT_JOBS_CAP = 8
RAN_RE = re.compile(r"^Ran (\d+) tests? in ([\d.]+)s", re.M)
RESULT_RE = re.compile(r"^(OK|FAILED)\b(.*)$", re.M)


class TestPlanError(ValueError):
    """A plan that would share state or drop or repeat a module (`R-OG-26.5`)."""


def parse_jobs(value):
    """``--jobs`` as a positive integer; anything else is refused with one line."""

    try:
        number = int(str(value).strip(), 10)
    except (TypeError, ValueError):
        raise TestPlanError("--jobs must be a positive integer.") from None
    if number < 1:
        raise TestPlanError("--jobs must be a positive integer.")
    return number


def default_jobs():
    """The number of CPUs, capped at 8 (`R-OG-26.2`)."""

    return max(1, min(os.cpu_count() or 1, DEFAULT_JOBS_CAP))


def discover_modules(tests=TESTS):
    """The test modules of ``tests/``, by module name, sorted (the same set ``discover`` runs)."""

    return sorted(path.stem for path in Path(tests).glob("test*.py"))


@dataclass
class Shard:
    """One worker: its modules, and the only temporary directory and store it may use."""

    index: int
    modules: list
    temporary: str = ""
    store: str = ""
    port: int = 0


@dataclass
class ShardReport:
    shard: int
    modules: list
    returncode: int | None
    tests: int = 0
    seconds: float = 0.0
    result: str = ""
    failed: bool = True
    reason: str = ""
    output: str = ""
    extra: dict = field(default_factory=dict)


def plan_shards(modules, jobs):
    """Split ``modules`` over ``jobs`` shards, round-robin over the sorted names (`R-OG-26.2`).

    Refuses a plan in which a module is dropped or repeated, or two shards share a
    store directory (`R-OG-26.5`). The directories themselves are made by the caller.
    """

    if jobs < 1:
        raise TestPlanError("--jobs must be a positive integer.")
    jobs = min(jobs, max(1, len(modules)))
    shards = [Shard(index=position, modules=list(modules[position::jobs])) for position in range(jobs)]
    seen = [module for shard in shards for module in shard.modules]
    if sorted(seen) != sorted(modules):
        raise TestPlanError("the shards do not cover the test modules exactly once.")
    return shards


def prepare(shards, root):
    """Give each shard its own temporary directory and store, and port 0 (`R-OG-26.2`).

    Refuses the plan when two shards would share a temporary or a store directory
    (`R-OG-26.5`), before any directory is made for the shared one.
    """

    for shard in shards:
        shard.temporary = str(Path(root) / f"shard-{shard.index}")
        shard.store = str(Path(shard.temporary) / "store")
        shard.port = 0
    temporaries = [shard.temporary for shard in shards]
    stores = [shard.store for shard in shards]
    if len(set(temporaries)) != len(temporaries) or len(set(stores)) != len(stores):
        raise TestPlanError("two shards would share one temporary or store directory.")
    for shard in shards:
        Path(shard.store).mkdir(parents=True, exist_ok=True)
    return shards


def merge(reports, expected):
    """One report from the shard reports; ``expected`` is the module list of the whole run.

    The run fails when a shard failed, crashed or is missing, or when a module of
    ``expected`` is not in any shard report (`R-OG-26.2`).
    """

    covered = [module for report in reports for module in report.modules]
    missing = sorted(set(expected) - set(covered))
    extra = sorted({name for name in covered if covered.count(name) > 1})
    tests = sum(report.tests for report in reports)
    failed = [report for report in reports if report.failed]
    ok = not failed and not missing and not extra and tests > 0
    return {
        "ok": ok, "tests": tests, "shards": len(reports), "missing": missing, "repeated": extra,
        "failed": [report.shard for report in failed],
    }


def run_shard(shard, timeout=1800, tests=TESTS, root=REPOSITORY):
    """Run one shard's modules in a child process with its own environment (`R-OG-26.2`)."""

    if INTERRUPT.requested:
        return ShardReport(shard=shard.index, modules=shard.modules, returncode=None,
                           reason="interrupted before the shard started")

    environment = dict(os.environ)
    environment.update({
        "TMPDIR": shard.temporary, "TEMP": shard.temporary, "TMP": shard.temporary,
        "ACP_TEST_STORE": shard.store, "ACP_TEST_PORT": str(shard.port),
        "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1",
        "PYTHONPATH": os.pathsep.join([str(root), str(tests)]),
    })
    started = time.monotonic()
    try:
        completed = subprocess.run(
            [sys.executable, "-X", "utf8", "-m", "unittest", *shard.modules],
            cwd=str(root), capture_output=True, text=True, encoding="utf-8",
            errors="replace", env=environment, timeout=timeout,
        )
    except subprocess.TimeoutExpired as exc:
        return ShardReport(shard=shard.index, modules=shard.modules, returncode=None,
                           seconds=time.monotonic() - started, reason="the shard timed out",
                           output=str(exc.stderr or ""))
    seconds = time.monotonic() - started
    text = (completed.stderr or "") + (completed.stdout or "")
    ran = RAN_RE.search(text)
    result = RESULT_RE.search(text)
    report = ShardReport(shard=shard.index, modules=shard.modules, returncode=completed.returncode,
                         seconds=seconds, output=text)
    if ran is None or result is None:
        report.reason = "the shard printed no report (crashed or interrupted)"
        return report
    report.tests = int(ran.group(1))
    report.result = result.group(1)
    report.failed = completed.returncode != 0 or report.result != "OK"
    if report.failed:
        report.reason = f"the shard reported {report.result}"
    return report


def run(jobs, tests=TESTS, log=print, root=REPOSITORY):
    """Run the suite over ``jobs`` shards and return ``(status, merged)``; status is 0 or 1."""

    modules = discover_modules(tests)
    if not modules:
        raise TestPlanError("no test modules were found.")
    shards = plan_shards(modules, jobs)
    root = Path(tempfile.mkdtemp(prefix="acp-tests-"))
    try:
        prepare(shards, root)
        started = time.monotonic()
        with concurrent.futures.ThreadPoolExecutor(max_workers=len(shards)) as pool:
            try:
                reports = list(pool.map(
                    lambda shard: run_shard(shard, tests=Path(tests), root=Path(root)), shards))
            except KeyboardInterrupt:
                pool.shutdown(wait=False, cancel_futures=True)
                raise
        for report in sorted(reports, key=lambda item: item.shard):
            state = report.result or "NO REPORT"
            log(f"shard {report.shard + 1}/{len(shards)}: {len(report.modules)} modules, "
                f"{report.tests} tests, {report.seconds:.1f}s, {state}"
                + (f" ({report.reason})" if report.reason else ""))
        merged = merge(reports, modules)
        merged["seconds"] = time.monotonic() - started
        for report in sorted(reports, key=lambda item: item.shard):
            # Each failing test is named, so the merged report says what failed, not only where.
            for line in report.output.splitlines():
                if line.startswith(("FAIL: ", "ERROR: ")):
                    log(f"  shard {report.shard + 1}: {line}")
        if len(reports) == 1:
            # `--jobs 1` is today's serial run: its own report, as the child printed it.
            log(reports[0].output.rstrip())
    finally:
        shutil.rmtree(root, ignore_errors=True)
    if merged["ok"]:
        log(f"OK: {merged['tests']} tests in {len(shards)} shard(s), {merged['seconds']:.1f}s.")
        return 0, merged
    detail = []
    if merged["failed"]:
        detail.append(f"failed shards {', '.join(str(index + 1) for index in merged['failed'])}")
    if merged["missing"]:
        detail.append("missing modules " + ", ".join(merged["missing"]))
    if merged["repeated"]:
        detail.append("repeated modules " + ", ".join(merged["repeated"]))
    if not merged["tests"]:
        detail.append("no test ran")
    log("FAILED: " + "; ".join(detail) + ".")
    return 1, merged
