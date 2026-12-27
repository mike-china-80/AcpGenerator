# W1-run-page-explain — run-page serial/parallel explanation

Owner: Developer (primary thread). Depends on P1-plan-gate (logical; code-independent).

## What changed

- `orchestration/web/server.py`:
  - Added `explain_tasks_serial_parallel(workspace, run, run_id)` — reads the run's plan
    file, parses its `acp-tasks` block with `parallel.parse_tasks`, computes the schedule
    with `parallel.schedule`, and returns one of the four exact strings of R-OG-81.4.
  - `run_payload` now accepts `workspace=None` and includes `tasks_explanation` in the JSON.
  - `tasks_block` now accepts `explanation=None` and renders it as
    `<p data-field="tasks-explanation">` above the table.
  - `render_run_page` passes `resolved_workspace` to `run_payload` and the explanation to
    `tasks_block`.
  - `projection` passes `context.root` as workspace to `run_payload` for the poll.
  - Added `parallel` to the module imports.
- `orchestration/web/assets/app.js`:
  - `patchTasks(tasks, explanation)` now also patches the `[data-field="tasks-explanation"]`
    element, creating it after the `<h2>` when the server did not serve one.
  - Call site passes `payload.tasks_explanation`.
- `tests/test_run_page_tasks.py`: added 6 tests covering all four explanation kinds, the
  served HTML, and the JSON payload.

## The four exact strings (R-OG-81.4)

| Condition | String |
|---|---|
| No plan file or no `acp-tasks` block | `serial: the plan declares no tasks` |
| Two tasks own overlapping files | `serial: tasks T1 and T2 both own <file>` |
| `max_parallel` is 1 | `serial: N tasks, at most 1 at once` |
| Otherwise | `N tasks, at most M at once` |

Priority: no-tasks first, then limit=1, then shared-file detection, then parallel.

## Verification

- `~/.venvs/acpgen/bin/python -m unittest tests.test_run_page_tasks -v` — 10 tests, OK
  (WSL, Python 3.14.10).
- `~/.venvs/acpgen/bin/python -m unittest tests.test_web_read_api tests.test_run_page_tasks
  tests.test_web_map3d_player tests.test_static_scans` — 78 tests, OK.
- A regression was caught and fixed during development: `resolved_workspace` was used before
  its definition in `render_run_page`, causing an `UnboundLocalError` that the crawl test
  surfaced as a 503. Fixed by moving the definition above the `run_payload` call.

## Known limitations

- Browser screenshots of each explanation kind (R-OG-81.4 acceptance) are owned by
  VERIFY-full-suite, not by this task.
- The explanation reads the plan file from the workspace; a run whose plan file was deleted
  after the fact reads `serial: the plan declares no tasks`.

## Addendum — implement step 2 (review fixes)

- The auto-refresh poll recomputed the explanation from the state directory and patched
  `serial: the plan declares no tasks` over the page's string; `projection` now reads the plan
  from the console's checkout, the same tree as the page route (`R-OG-41.2`). Found by reading
  the first browser screenshot pass; `ServedExplanationTests` is the red-first regression test.
- One screenshot per explanation kind was captured in a real browser (390/1024/1440 px, light and
  dark), read and described in `docs/tasks/review-fixes-run-54c9b6d78d59.md`.
