# Agent selection drives the run and transcript selection (Part A v1.13 amendment, next version)

Specification: [spec/acpgen_and_monitor.spec (Part A)](../../old_spec/acpgen_and_monitor.spec)
v1.13 amendment — §16.9.1 (new bullet), §16.9.4 ("one selection drives all
panes"), §13 increments row.

Before v1.13, selecting an agent on the left only filled the agent detail area;
the Runs tab run and the Transcript tab selectors stayed on whatever the user
had picked manually, so the step (plan, plan-review, …) did not follow the
selected process and the live tail kept tailing a stale transcript.

## Changes

- `orchestration/monitor.py`: new `MonitorModel._follow_selected_agent(store,
  rows, agent_id, force=False)`. For a selected `console-run` row with a
  `run_id` it sets `selected_run` (Runs tab) and the transcript request
  `{mode: "run", run, step, attempt}`, where the step comes from
  `store.attempt(attempt_id).step`, falling back to the run's
  `current_attempt` step when the attempt is unknown. Called with
  `force=True` from the `select_agent` task (selection change) and with
  `force=False` on every poll tick — the non-forced call is a no-op while
  run+attempt already match, so it re-applies only when the linked attempt
  advances (new step) and never overrides a manual transcript choice made
  within the same attempt. External/unmanaged rows and rows without `run_id`
  change nothing; failures are swallowed (best-effort, selection never breaks).
- `orchestration/monitoring_gui.py`: `tick()` echoes the model state into the
  widgets — `runs_tree.selection_set(selected_run)` and the Transcript
  combobox vars (`mode`/`run`/`step`/`attempt`, or `source`/`thread` in
  external mode). User edits are pushed to the model first, so this echo is a
  no-op for them and only materializes the agent-driven follow.
- `tests/test_orchestration_monitor_follow.py` (new): 8 tests with a stub
  store — console-run follow (run + run/step/attempt request), external and
  unknown rows changing nothing, attempt step winning over a stale user
  step, no-force idempotence (manual step kept within the same attempt),
  re-follow on attempt advance, fallback to `current_attempt` step, and rows
  without `run_id`.

## Try it

```bash
python -m orchestration agent-monitoring
```

Select a managed `console-run` agent on the left: the Runs tab selects its
run, the Transcript tab switches to `run` with that run's current
step/attempt, and the "Live tail" pane tails that attempt. Move the run to
another step and re-select the agent (or wait for the attempt to advance):
the selectors follow. Selecting an external `process-scan` row changes nothing.

## Verification

- `cd tests && ../.venv/Scripts/python.exe -B -m unittest discover -s . -p "test_*.py" -t .`
  — 956 tests; the only failure is the pre-existing, environment-dependent
  `test_acpgen_suggest.RunSuggestTests.test_the_refusal_is_coded_in_process`
  (fails identically with a pristine `orchestration/`, tty-detection artifact
  of this shell; the module does not import `orchestration`).

## Known limitations

- The follow keys on `attempt_id`: while the same attempt runs, a manually
  picked step/attempt in the Transcript tab is kept (by design, v1.13).
- The GUI echo is view-side only; headless tests cover the model logic, not
  the Tk widgets (display-guarded smoke test unchanged, §16.6).
