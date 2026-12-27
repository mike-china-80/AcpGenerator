# G2-delivery-state — `delivery failed` state

Owner: Developer (primary thread). Depends on P1-plan-gate, G1-delivery-env, D1-helper-labels.

## What changed

- `orchestration/state.py`:
  - Additive `runs.delivery_error` column (ALTER TABLE migration, R-OG-83.2).
  - `Store.set_delivery_error(run_id, message)` — records a coded, sanitized reason
    (truncated to 500 chars).
  - `Store.clear_delivery_error(run_id)` — clears after a successful retry (R-OG-83.4).
- `orchestration/views.py`:
  - `run_state` returns `delivery failed` when all steps passed but `delivery_error`
    is set (R-OG-83.2, R-OG-83.3).
- `orchestration/web/views_json.py`:
  - `blocker_text` returns "delivery failed; run: python -m orchestration deliver --release".
  - `FAILED_STATES` and `STATE_URGENCY` include `delivery failed`.
- `orchestration/__main__.py`:
  - Automatic delivery block: on `DeliveryError`, calls `store.set_delivery_error()`,
    prints the retry command (`python -m orchestration deliver --release`) and the
    waiting commit (R-OG-83.4). On success, calls `store.clear_delivery_error()`.
- `tests/test_orchestration_state.py`: new `DeliveryErrorTests` class (4 tests).

## Verification

- `~/.venvs/acpgen/bin/python -m unittest tests.test_orchestration_state -v` — 21 tests, OK.
- `~/.venvs/acpgen/bin/python -m unittest tests.test_orchestration_state
  tests.test_web_read_api tests.test_run_page_tasks tests.test_orchestration_delivery`
  — 90 tests, OK (WSL, Python 3.14.10).

## Known limitations

- The manual `deliver` command does not clear a recorded error on success; the
  automatic delivery path (end of `start`) does. A follow-up could wire the manual
  command to look up the run by branch and clear.
- Browser screenshot of the `delivery failed` state in the run list is owned by
  VERIFY-full-suite.
- The ITSO review of the git child environment is owned by G1-delivery-env's task
  note and the integration review.

## Addendum — implement step 2 (review fixes)

- The "coded, sanitized reason" claim is now true: `delivery.sanitize_reason` scrubs remote
  URLs, credential pairs and absolute paths (D-12), applied in `default_git` and again before
  the console stores or prints a reason. Reservation R-1 closed.
- The manual `deliver` command now marks the run on this checkout's task branch when it fails
  (retry command and waiting commit printed) and clears the recorded error on success
  (`Store.run_id_by_branch`). Reservation R-a closed; `ManualDeliverTests` covers both.
- R-OG-83.3's served check exists: `DeliveryFailedServedTests` renders a seeded
  `delivery failed` run in the run list and on the run page. Finding B2(c) closed.
