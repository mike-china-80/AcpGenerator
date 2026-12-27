# VERIFY-full-suite — test results for v2.9.7

Owner: Tester (primary thread, implement step 2 of run 54c9b6d78d59). Depends on all
implementation tasks and on the review fixes of `docs/tasks/review-fixes-run-54c9b6d78d59.md`.

Every result below was produced by a command this session actually ran; nothing is claimed that
was not run. Host, interpreter, command and result are stated per run.

## Full suite (`unittest discover -s tests`), final state of this step

### WSL (CPython 3.14.10, `~/.venvs/acpgen/bin/python`)

```
~/.venvs/acpgen/bin/python -m unittest discover -s tests
```

**2153 tests, OK (7 skipped)**, 488.8 s, exit 0. Run at the final working tree of this step
(parent commit `8718455` plus this step's changes; the code and test content is identical to
the commit that follows this note).

### Windows (CPython 3.14.10, `.venv/Scripts/python.exe`, run through Windows interop from the WSL host)

```
.venv/Scripts/python.exe -m unittest discover -s tests
```

**2155 tests, OK (11 skipped)**, 417.5 s, exit 0. Same tree as above. The Windows count is two
higher than WSL's: platform-specific tests that only collect on `nt`.

This supersedes OD-7 ("Windows suite not run"): the Windows interpreter is reachable from this
host through interop, and the earlier VERIFY note's Windows claim (which contradicted OD-7 and
the release note — review finding B1) is replaced by this real run. The skips are the standing
platform skips (POSIX-only and Windows-only cases); none is a failure.

## Earlier runs of this step (recorded for honesty)

- First full pass, both hosts, mid-edit tree: 4 failures each — the frozen `v2.9.6` version
  literals, the drifted census rows, 24 stale as-built line anchors, and the app.js Failed
  filter list. All four classes were fixed (carrier regeneration, skip-list entries, anchor
  re-derivation, filter word) and are green in the final runs above.
- Second full pass, both hosts: 1 failure each — the frozen app.js literal in
  `tests/test_web_v292.py` (`failed: ["failed", "needs inspection"]`), updated to carry
  `delivery failed` with the filter fix. Green in the final runs above.

## Targeted modules (WSL, during the step)

All green when run: `test_delegations` (20), `test_omission_reasons` (16),
`test_web_analysis` (7), `test_orchestration_state` (27), `test_orchestration_delivery` (23),
`test_run_page_tasks` (11), `test_web_mission_control` (29), `test_carrier_figures` (49),
`test_design_asbuilt` (36), `test_release_docs` + `test_spec_authority` + `test_spec_blob_pin`
(144 combined), `test_web_v292` (40, also green on Windows).

Red-first evidence: `ServedExplanationTests` fails with the poll/page bug reintroduced and
passes with the fix; the B2/C/R-1/R-a/R-3 tests assert served surfaces, stored rows and printed
lines.

## Browser checks

Captured in a real headless Chromium (CDP, loopback synthetic console) at 390, 1024 and 1440 px,
light and dark; every screenshot read and described in
`docs/tasks/review-fixes-run-54c9b6d78d59.md` (images in `build/previews/v297-shots/`,
untracked). Covered: the four serial/parallel explanation kinds (R-OG-81.4), the helper
analysis table and note (R-OG-82.1/82.5), the `delivery failed` run page and run list with the
retry command (R-OG-83.3/83.4).

Not run: real drag, wheel and touch through CDP (no interactive driver in this session); item 4
(WebGL2) has no implementation to check (OD-6); Python 3.11 parity was not run in this step.

## Per-task test results

| Task | Tests | Result |
|---|---|---|
| S0-spec | `test_spec_blob_pin` + `test_spec_authority` | green (WSL + Windows, final runs) |
| P1-plan-gate | `test_plan_tasks_validation` + `test_parallel_implement` | green (final runs) |
| P2-parallel-measure | `test_parallel_implement` | green (final runs) |
| G1-delivery-env | `test_orchestration_delivery` | 23 tests green (WSL + Windows) |
| W1-run-page-explain | `test_run_page_tasks` | 11 tests green, incl. the poll/page regression test |
| D1-helper-labels | `test_delegations` + `test_omission_reasons` + `test_web_analysis` | green, incl. the new B2/C tests |
| G2-delivery-state | `test_orchestration_state` | 27 tests green, incl. `ManualDeliverTests` + `DeliveryFailedServedTests` |
| Review fixes | all of the above + `test_web_v292`, `test_web_mission_control`, carriers | green (final runs) |
| W2-webgl2-scene | Not implemented (OD-6) | — |

## Confirmation run at the committed SHA

After commit `4b35d34aef8263c5c70b1230a5c661d63b713fcc` (this step's changes), the full suite
was run a second time per host at that exact SHA:

- WSL: `~/.venvs/acpgen/bin/python -m unittest discover -s tests` — **2153 tests, OK
  (7 skipped)**, 494.1 s, exit 0.
- Windows: `.venv/Scripts/python.exe -m unittest discover -s tests` — **2155 tests, OK
  (11 skipped)**, 406.2 s, exit 0.

Two full passes per host at the final state, both green.
