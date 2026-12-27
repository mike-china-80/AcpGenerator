# G1 — Delivery git child environment audit + stub git tests (R-OG-83.1, R-OG-83.5)

| Key | Value |
| --- | --- |
| Task | G1-delivery-env of run `54c9b6d78d59` (release v2.9.7, item 3) |
| Owner | developer; `itso` reviews the git child environment (`R-OG-83.5`) |
| Branch | `task/v2.9.7` |
| Spec clauses | `R-OG-83.1` (closed allowlist + `GIT_TERMINAL_PROMPT=0`, no secret/token/password/shell string), `R-OG-83.5` (stub git that refuses the push in tests) in [`spec/orchestrator_gui.md`](../spec/orchestrator_gui.md) §83 |
| Files | `orchestration/delivery.py`, `tests/test_orchestration_delivery.py`, this note |
| Scope | Offline. No network call, no real push, no credential read; the stub git lives in a temporary directory |

## 1. Audit findings (`R-OG-83.1`)

`git_environment()` in `orchestration/delivery.py` builds the child environment
as `{name: source[name] for name in LAUNCH_ENV_KEYS if name in source}` plus
`GIT_TERMINAL_PROMPT=0`, where `LAUNCH_ENV_KEYS = ("PATH", "SYSTEMROOT",
"PYTHONPATH", "HOME", "LANG")` lives in `orchestration/bridge.py` (line 222,
owned by another task — not modified here). Verified:

- **Closed allowlist, no copy of the process environment.** Only the five
  named keys can reach the child; `GITHUB_TOKEN`, `ANTHROPIC_API_KEY`,
  `GIT_PASSWORD`, `GIT_ASKPASS`, `SSH_ASKPASS` and every other process
  variable are excluded by construction, not by filtering.
- **No shell string.** `default_git` spawns `[executable, "-C", workspace,
  *args]` with `subprocess.run` (no `shell=True`), `stdin=DEVNULL`, and an
  absolute executable resolved by `bridge.spawnable_executable` (`R-A-62`/
  `F16`), so no shell fragment and no checkout-local `git` can run.
- **`GIT_TERMINAL_PROMPT=0` is the right marker.** It disables only the
  interactive terminal prompt; credential helpers keep working, which is what
  should authenticate the push. It was already present and is retained.
- **Root-cause candidate for the v2.9.6 failure** ("could not read Username
  for 'https://github.com'"): on Windows the process environment usually has
  no `HOME` (Windows sets `USERPROFILE`), and `USERPROFILE` is not on the
  allowlist either — so the child received **no home directory at all**. Without
  a home, `git` cannot read the user's `.gitconfig`, no credential helper is
  configured, and with terminal prompts disabled the push fails fast with
  exactly that message. (Inference, not proven from the v2.9.6 logs — see
  open decision OD-2.)

## 2. The fix

`orchestration/delivery.py`, `git_environment()`:

- On Windows (`os.name == "nt"`), when `HOME` is absent from the source
  environment, the allowlisted `HOME` is now **derived** from `USERPROFILE`,
  falling back to `HOMEDRIVE`+`HOMEPATH` (new helper `_windows_home`).
  `USERPROFILE` itself is **never passed** — it only supplies the value of the
  allowlisted `HOME` — so the child's key set stays *exactly* the closed
  allowlist plus `GIT_TERMINAL_PROMPT=0`, as `R-OG-83.1` words it.
- An existing `HOME` is never overridden; off Windows nothing changes.
- New stable code `GIT_COMMAND_FAILED = "E-DELIVERY-GIT-COMMAND"`: a `git`
  child that answers non-zero now raises `DeliveryError` carrying that code
  (previously the message had no code), so a failed delivery — including the
  stub's push refusal — is identifiable by code instead of by parsing a
  sentence.

## 3. Tests (`tests/test_orchestration_delivery.py`)

- `GitChildEnvironmentTests` (`R-OG-83.1`): exact allowlist + marker equality
  with planted secrets; a credential planted in `os.environ` (`GITHUB_TOKEN`,
  `GIT_PASSWORD`, `GIT_ASKPASS`, `SSH_ASKPASS`) never appears in
  `git_environment()` — neither as a key nor inside any value; Windows `HOME`
  derivation from `USERPROFILE` and from `HOMEDRIVE`+`HOMEPATH`; an existing
  `HOME` wins; no derivation off Windows.
- `StubGitPushRefusalTests` (`R-OG-83.5`): a real stub git executable (POSIX
  shell script, or a batch file on Windows) is written to a temporary
  directory; `delivery.spawnable_executable` is patched to name it, so
  `deliver()` runs against the **real** `default_git` and the **real**
  `git_environment()`. The stub answers the read-only probes (`branch`,
  `status`, `ls-remote --symref`, `fetch`), refuses every `push` (exit 1,
  "stub: push refused" on stderr), and appends the argv and its whole received
  environment to a log next to itself. The test asserts: `deliver()` raises a
  `DeliveryError` carrying `E-DELIVERY-GIT-COMMAND` and naming the push; nothing
  was merged/pushed/synced; the stub log shows the probes and the refused push
  and no worktree; and — `R-OG-83.1`'s check in the child's own words — the
  log contains `GIT_TERMINAL_PROMPT=0` and neither the planted `GITHUB_TOKEN`
  key nor its value.
- Also fixed a pre-existing failure in this file: `RELEASE_TOKEN` was still
  `v2.9.6` while the authority's version table first row is `v2.9.7` at HEAD
  (commit `2ff47d1`); the constant now reads `v2.9.7`.

## 4. Verification results

Run on the task host (WSL, CPython from `~/.venvs/acpgen`):

| Check | Result |
| --- | --- |
| `~/.venvs/acpgen/bin/python -m unittest tests.test_orchestration_delivery -v` | **18 tests, OK** (11 pre-existing + 7 new; the previously failing version-row test now passes) |
| Neighboring suites touching `delivery.py`: `test_orchestration_task_branch`, `test_orchestration_delivery_stale`, `test_orchestration_dev_force`, `test_orchestration_plan_file`, `test_spec_authority`, `test_spec_blob_pin`, `test_spec_truthup`, `test_usage_limit_stop` | **158 tests, OK** |
| `tests.test_orchestration_monitoring_gui` | **6 tests, OK** |
| Batch stub variant executed manually under `/mnt/c/Windows/System32/cmd.exe` from WSL | `branch` → `task/stub-run` (rc 0), `ls-remote` → ref line with literal tab (rc 0), `push` → rc 1 with `stub: push refused` on stderr; environment log written |
| Pre-existing failure, **not** caused by this task: `tests/test_release_docs.py::RiskCarrierTests::test_the_release_version_did_not_move` expects `v2.9.6` but the spec first row is `v2.9.7` at HEAD | reported as finding OD-3; that file is outside this task's ownership |

## 5. Open decisions (dev phase: recorded, nothing blocked)

These are recorded here because `docs/tasks/run-54c9b6d78d59-decisions.md` is
outside this task's file ownership; the primary thread should transcribe them.

- **OD-1 — Should `LAUNCH_ENV_KEYS` gain `USERPROFILE` on Windows?**
  `LAUNCH_ENV_KEYS` lives in `orchestration/bridge.py` (another task's file)
  and `R-OG-83.1` says the child receives *exactly* the closed allowlist plus
  the marker. This task therefore derives the allowlisted `HOME` from
  `USERPROFILE` instead of passing `USERPROFILE` through. If the spec owner
  prefers `USERPROFILE` on the allowlist itself, that is a `bridge.py` +
  spec change for a later task.
- **OD-2 — The v2.9.6 root cause is inferred, not proven.** The missing-`HOME`
  explanation matches the symptom on a Windows host; if the failed run was
  POSIX with `HOME` set, the cause lies elsewhere (for example no credential
  helper configured for the console user, or a helper that itself needs
  interaction). Operator confirmation requested; the derivation is harmless
  either way.
- **OD-3 — Stale version constant in `tests/test_release_docs.py`.**
  `test_the_release_version_did_not_move` hard-codes `v2.9.6`; the authority's
  first row is `v2.9.7` at HEAD, so the test fails independently of this task.
  Its owner should bump the constant (same fix as this task applied to
  `RELEASE_TOKEN` in `tests/test_orchestration_delivery.py`).

## 6. Known limitations

- The Windows batch stub is exercised by the test suite only on a Windows
  host; on this WSL host it was verified manually under `cmd.exe` (section 4)
  but the automated test ran the POSIX variant.
- The stub records the environment the child received; it does not attempt a
  real authenticated push (no network, no credential — by design).
