# Web component spec folded into the authority, and a plan file per run

## Changes

- The text of the orchestrator web component is now Part D of
  `old_spec/acpgen_and_monitor.spec` (`S1-32`). `spec/orchestrator_gui.spec` is
  removed; `git show f774306:spec/orchestrator_gui.spec` still reads it. The
  `R-OG-*` ids and the standing (draft, not in force) are unchanged. The two
  mirrors stay under `spec/` and point to Part D.
- The console writes `docs/plans/run-<RUN_ID>-plan.md` after the `plan` and
  `plan-review` steps and commits that file alone on a `task/*` branch
  (`R-A-54`, section 11.6, `S1-33`).

## How to try it

Start a run on a `task/*` branch and open the file named by the
`plan: plan written to ...` line.

## Verification

`tests/test_orchestration_plan_file.py` covers `R-A-54` with real `git` in a
temporary directory. No agent run was started, so the file has not been seen
with a real agent's message.

## Blob pin

| Measure | Value |
| --- | --- |
| `HEAD` before the write | `f7743061842e89b54b0bbdc0e0a01244f0156464` |
| New sha256 | `0221b3228fb820f3e5f1d868ff08317327aa41dab4482917c25eedc1b3effaa5` |
| New line count | 4541 |
| Differs from the previous pin | yes |

No specification or ITSO verdict has been issued at this blob.

## Known limits

- The release version stays `v2.3.1`, which is already tagged: a delivery that
  cuts a release needs a new version first.
- Part C of the authority still links `../spec/monitoring.spec`, a path that
  moved to `old_spec/` before this task.

## Incremental runs

While the `OUTCOME:` of `validate` lists `remaining` increments, the console goes
back to `implement` and does not deliver (`R-A-55`, section 11.7, `S1-34`).
`tests/test_orchestration_increments.py` covers it with a scripted agent step; no
real agent run was started. The console relies on the agent listing what remains:
a `validate` outcome without that list completes the run as before.

The blob-pin values above are superseded by the `S1-34` write; the current pin is
in `orchestration/pins.py`.
