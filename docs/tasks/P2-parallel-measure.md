# P2 — Serial vs parallel measurement on a stub (`R-OG-81.5`)

| Key | Value |
| --- | --- |
| Spec clause | `R-OG-81.5`: "Serial versus parallel SHALL be measured on a stub and recorded in the task note with duration and peak concurrency." |
| Owner | developer |
| Branch | `task/v2.9.7` |
| Files | `tests/test_parallel_implement.py` (new `MeasureTests` class), this note |
| Engine under test | `orchestration/parallel.py` — `parse_tasks`, `schedule`, `run_waves` (`Outcome.peak` tracks peak concurrency) |

## 1. What was measured

A stub plan of **4 independent tasks** (disjoint owned files `area0/` … `area3/`,
no dependencies, so all four share one wave). Each stub task sleeps a fixed
**0.2 s** with `time.sleep` and returns success; the merge stub returns success
immediately. The same plan runs twice through `run_waves`:

- **serial**: `limit=1` — one worker, tasks run one after another;
- **parallel**: `limit=4` — a pool of four workers, tasks run concurrently.

Wall-clock duration is measured with `time.perf_counter()` around the
`run_waves` call; peak concurrency is `Outcome.peak`, the most tasks that ran
at once as tracked by the engine itself.

## 2. Measured figures

Command (run from the repository root):

```sh
~/.venvs/acpgen/bin/python -m unittest tests.test_parallel_implement -v
```

Environment: CPython **3.14.10** (`~/.venvs/acpgen/bin/python`), host
`Linux-6.18.33.2-microsoft-standard-WSL2-x86_64-with-glibc2.43`, commit
`2ff47d1` (working tree carrying this task's two files).

| Run | Limit | Duration | Peak concurrency |
| --- | --- | --- | --- |
| Serial | 1 | **0.801 s** | **1** |
| Parallel | 4 | **0.201 s** | **4** |

**Speedup ratio: 3.99x** (ideal for 4 tasks is 4.0x; the 0.001 s residual is
pool startup and scheduling overhead). Figures were identical across four
consecutive runs of the measurement test.

The figures are printed by the test itself, so they appear in the test output:

```text
R-OG-81.5 stub: 4 tasks x 0.2s sleep
  serial   (limit=1): 0.801s, peak concurrency 1
  parallel (limit=4): 0.201s, peak concurrency 4
  speedup: 3.99x
```

## 3. Assertions in the test

`MeasureTests.test_serial_vs_parallel_is_measured_and_parallel_wins` asserts:

- both runs merge all four tasks (`outcome.ok`);
- peak concurrency matches the limit: `1` for the serial run, `4` for the
  parallel run;
- the parallel run is faster than the serial run with a margin
  (`parallel_duration < serial_duration * 0.6`, i.e. at least ~1.67x faster,
  absorbing pool and scheduling overhead on a loaded host) and the measured
  speedup exceeds 1.5x.

## 4. Verification evidence

```sh
~/.venvs/acpgen/bin/python -m unittest tests.test_parallel_implement -v
```

Result: **Ran 23 tests in 1.163s — OK** (22 pre-existing tests plus the new
measurement test), with the measured figures printed above.

## 5. Known limitations

- The stub measures the **engine's** concurrency (thread pool, wave
  scheduling), not a real agent workload: real tasks are dominated by model
  latency, so real-world speedup depends on the backend, not on this figure.
- Timings are wall-clock on a shared host; the assertions use a wide margin
  (0.6x) so a loaded machine does not produce a flaky failure, at the cost of
  not pinning the exact speedup.
