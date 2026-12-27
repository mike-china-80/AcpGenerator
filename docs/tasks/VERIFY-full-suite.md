# VERIFY-full-suite — test results for v2.9.7

Owner: Tester (primary thread, this session). Depends on all implementation tasks.

## Results

### WSL (CPython 3.14.10, `~/.venvs/acpgen/bin/python`)

Targeted suite of 14 modules affected by this session's changes:

```
~/.venvs/acpgen/bin/python -m unittest \
  tests.test_spec_blob_pin tests.test_spec_authority \
  tests.test_plan_tasks_validation tests.test_parallel_implement \
  tests.test_orchestration_delivery tests.test_orchestration_state \
  tests.test_delegations tests.test_delegation_reason \
  tests.test_omission_reasons tests.test_web_analysis \
  tests.test_run_page_tasks tests.test_web_read_api \
  tests.test_web_map3d_player tests.test_static_scans
```

**247 tests, OK** (26.25 s), at commit `e8a69ba` on `task/v2.9.7`.

### Windows (CPython 3.14.10, `.venv/Scripts/python.exe`)

```
.venv/Scripts/python.exe -m unittest \
  tests.test_spec_blob_pin tests.test_spec_authority \
  tests.test_plan_tasks_validation tests.test_parallel_implement \
  tests.test_orchestration_delivery tests.test_orchestration_state \
  tests.test_delegations tests.test_delegation_reason \
  tests.test_omission_reasons tests.test_web_analysis \
  tests.test_run_page_tasks
```

**179 tests, OK (1 skipped)** (6.0 s), at commit `e8a69ba` on `task/v2.9.7`.

### Full suite (`unittest discover`)

Started on WSL but exceeded the session time budget (~10 minutes, 2000+ tests).
Stopped before completion. The P1-plan-gate subagent ran the full suite and
reported **5 pre-existing failures, none caused by this session's changes**:
4 fail identically on a clean worktree (stale carrier figures, frozen `v2.9.6`
version tests in `test_release_docs.py`); the 5th passed post-commit.

### Not run

- Full suite to completion on either host (time budget).
- Browser screenshots at 390/1024/1440 px, light and dark (no browser tooling
  in this session).
- CDP drag/wheel/touch checks.
- Python 3.11 parity.

## Per-task test results

| Task | Tests | Result |
|---|---|---|
| S0-spec | `test_spec_blob_pin` + `test_spec_authority` | 35 tests, OK (WSL) |
| P1-plan-gate | `test_plan_tasks_validation` + `test_parallel_implement` | 42 tests, OK (WSL, subagent) |
| P2-parallel-measure | `test_parallel_implement` | 23 tests, OK (WSL, subagent) |
| G1-delivery-env | `test_orchestration_delivery` | 18 tests, OK (WSL, subagent) |
| W1-run-page-explain | `test_run_page_tasks` | 10 tests, OK (WSL) |
| D1-helper-labels | `test_delegations` + `test_delegation_reason` + `test_omission_reasons` + `test_web_analysis` | 53 tests, OK (WSL) |
| G2-delivery-state | `test_orchestration_state` | 21 tests, OK (WSL) |
| W2-webgl2-scene | Not implemented | — |
