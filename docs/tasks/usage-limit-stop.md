# Usage limit stops the run, and never overwrites the plan (R-OG-37)

## What changed

- `orchestration/__main__.py`: a failed step whose result carries the agent's usage-limit
  line stops the run (exit 1), names the line and spends no retry (`R-OG-37.1`).
- `orchestration/delivery.py`: `usage_limit_message` finds that line; `record_plan` writes
  nothing and commits nothing for it (`R-OG-37.2`).
- `spec/orchestrator_gui.md` and `spec/orchestrator_gui.fr.md`: section 37, `R-OG-37.1` to `37.3`.
- The suite no longer depends on the host (agent and provider availability stated by the
  fixtures, sqlite handles closed, a refused symbolic link skips) and its figure tables and
  as-built page were re-anchored.

## Completion of v2.7.2 (run `4ef8aa6dd3b6`)

Tests only, in `tests/test_usage_limit_stop.py`; no console code changed, because every
check passed on the console as it was.

- `R-OG-37.1` through the retry loop (`UsageLimitLoopTest`): `run_steps` drives a stub
  step under `--max-retries 3`. A step answering "You've hit your 5-hour limit · resets
  5:40pm (Europe/Brussels)" ends the run at once with exit status 1, runs once, records one
  attempt, prints the limit line and "Resume the run after the reset", and prints no
  `auto-retry`. A step failing with any other message runs three times under
  `--max-retries 2` and prints `auto-retry 2/2`.
- `R-OG-37.2` on a real `task/*` branch (`PlanOnBranchTest`), in a temporary git
  repository: once through `record_plan`, once through the real `execute_step` with a
  fake backend (a `plan` step returns a plan, then `plan-review` returns the limit notice).
  The plan file is the same byte for byte, `HEAD` does not move, and the worktree is clean.
- `R-OG-37.3`, the two plants (`PlantTest`), each one checking that its check fails with
  `AssertionError`:
  - P1 swaps the `delivery_module` that `run_steps` sees for a proxy whose
    `usage_limit_message` finds nothing. The loop retries the notice and the check fails
    with `4 != 1 : a usage-limit notice must not be retried`.
  - P2 makes `delivery.usage_limit_message` find nothing, so `record_plan` writes the
    notice over the plan. The check fails with "the plan must be left byte for byte".
    The `execute_step` row turns red under the same plant as well.

## How to try it

`python -m unittest tests.test_usage_limit_stop`, then the whole suite.

## Blob pin of the release pair

Written in its own commit after the spec write.

| | before (`6052bae`) | after (`6cebc9c`) |
| --- | --- | --- |
| `spec/orchestrator_gui.md` sha256 | `ce9f912f9160877d7b21eca23b1675e77701bd8f5fe0f721213933e8a92034ec` | `06e47e3e7c05b4cfbe7a1cecec4bcd111693232829494391bbf190ad7fd2cea7` |
| `spec/orchestrator_gui.md` lines | 1427 | 1451 |
| `spec/orchestrator_gui.fr.md` sha256 | `2aeb43ff64299c6b58ff7b6e9575d79b1e9c5ccdae96659ad80e406f5dcf0460` | `79f7feb3465b226ddcb5b7663eb4a889be7dd1a22ffa498d90e7e505f3f2ce0e` |
| `spec/orchestrator_gui.fr.md` lines | 1388 | 1414 |

Both blobs differ from the previous pin. `PINS` in `orchestration/pins.py` is re-pinned.
The specification-gate verdict (ITSO included) must be re-issued at the new blobs before
the next landing.

## Known limitations

- The plants run inside the suite as `PlantTest` and each one checks that its check fails.
  They do not edit `orchestration/`, so a plant that slips past the code it targets is
  caught only while those seams (`main_module.delivery_module`,
  `delivery.usage_limit_message`) remain the ones the console calls.
- The full suite has five failures in `test_web_gauges` and `test_web_usage` (the
  `R-OG-36` usage parser). They fail the same way without this change and are recorded in
  [`run-4ef8aa6dd3b6-decisions.md`](run-4ef8aa6dd3b6-decisions.md).
