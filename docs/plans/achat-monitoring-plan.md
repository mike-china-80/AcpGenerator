# Proposed plan — `achat` monitoring layer (`spec/monitoring.spec`)

| Key | Value |
| --- | --- |
| Status | **Reviewed plan, final revision — awaiting operator approval.** No implementation authorized. |
| Request | `spec/monitoring.spec` (the spec is the request and defines its scope) |
| Worktree | `/mnt/c/DEV/AcpGenerator`, branch `task/acpgen-v2.3.0`, `HEAD` `80d63ed` at review time; clean index; 23 untracked entries belonging to the in-flight `spec/acpgen.spec` task |
| Prepared by | Primary thread dispatching the Project Lead's assignments. The Project Lead reports nested delegation unavailable in this environment, so every consultation ran from this thread as a generic subagent with its role ID, worktree, scope and `agents/<id>.md` path. |
| Consultations | Planning: 4 waves, 8 roles (`analyst`, `architect`, `developer`, `dba_dwh_specialist`, `itso`, `tester`, `documentalist`, `product_designer`). This review: wave A `team_lead` (gap register G1–G8, four assignments); wave B `architect`, `tester`, `itso`, `product_designer` in parallel; wave C `team_lead` reconciliation. All read-only. **No role unavailable, no role reported no impact.** |
| Precedent | `docs/plans/acpgen-rebuild-plan.md` (same console, same review shape) |

## 1. Verdict on the draft

**Approve-with-changes.** The draft's scope split, module layout and four adjudications survive re-verification: `orchestration/transcripts.py:269` (`path.stem` live-file skip) and `orchestration/state.py:412-415` still justify the global attempt identity, and `.achat-cli/` still fails `git check-ignore`. The draft is not approvable as written because three load-bearing premises are false and two of them block the first increment:

| Gap | Severity | Owner | Closing evidence |
| --- | --- | --- | --- |
| G1 The plan is written against `origin/main`, which is `71d4fa8 initial`: no `tests/`, no `acpgen/`, `.gitignore` without `/build/` | blocking | `team_lead` | `git cat-file -e <base>:tests/test_suite_size.py` succeeds on the chosen base |
| G2 The draft ships `tests/__init__.py`; `tests/test_suite_size.py:23` forbids it (`FORBIDDEN_PATHS`) and asserts its absence | blocking | `tester` | `<py> -m unittest discover -s tests -p 'test_suite_size.py' -k test_no_package_or_conftest_file` → OK, and `tests/__init__.py` absent |
| G3 A new `tests/test_achat_*.py` importing `achat` fails the import-allowlist equality `{support, acpgen, orchestration}` (`tests/test_suite_size.py:78-84`) | blocking | `architect` ruling, `developer` change | one-token edit of that file, then green |
| G4 "pytest is absent" is false: 9.2.0 on both interpreters; the whole suite is green only on the venv | material | `tester` | rows A9/A9b below |
| G5 `.gitignore:16` is `achat-cli/`, so `.achat-cli/` is not ignored | blocking | `itso` | `git check-ignore -v .achat-cli/x` prints a rule |
| G6 The typer adapter is obsolete: `pyproject.toml` declares `ruamel.yaml` only and `acpgen/cli.py` is `argparse` | material | `architect` | `find_spec('typer')` → `None` on both interpreters |
| G7 The draft puts the offline runner inside another task's directory and relies on a scan of `acpgen/` and `orchestration/` only | minor | `developer`, `documentalist` | an achat-owned AST scan module |
| G8 `docs/monitoring.md:128-129` is true today, so "fix the false pytest/unittest rows" is obsolete | minor | `documentalist` | quoted `grep -n pytest docs/monitoring.md`, no diff to that table |

## 2. Scope

**In:** run state (SQLite under `.achat-cli/`), redacted JSONL transcripts and rotation, the nine section 3 subcommands, section 4 two-phase tokens, section 5 logs and exit codes, section 6 tkinter monitor, section 7 stdio MCP server, the documented run-state recording seam for the future `achat` core, and section 8 tests. Twelve verbs: `runs list`, `status`, `status --watch`, `show`, `transcript`, `stop`, `resume`, `retry`, `rotate-transcripts`, `issue-token`, `monitor`, `mcp`.

**Out, refused by the developer and upheld:** the LLM loop, `MistralProvider`/`MockProvider`, scraping and offers, the static HTML report (`spec/achat-web-cli.spec` sections 5, 7, 8, 13), any network listener, signalling foreign processes, Oracle or RDV access.

## 3. Enabling changes and their owners

| Change | Owner |
| --- | --- |
| New `achat/` package: `achat/cli.py` (argparse, `PROG = "achat"`, `main(argv=None) -> int`, codes 0/1/2/130 mirroring `acpgen/cli.py:25,299-300` and `acpgen/errors.py:22-25`), `achat/__main__.py`, `achat/monitoring/*` | `architect` design, `developer` code |
| New `tests/test_achat_*.py` in the shared `tests/` tree, helpers in `tests/support/`; **no `tests/__init__.py`**, no second start directory | `tester` |
| `tests/test_suite_size.py`: replace `allowed |= {"support", "acpgen", "orchestration"}` with a derived first-party set, and rename the test to `test_suite_imports_only_stdlib_support_and_first_party_packages` | `developer`, verified by `tester` |
| `.gitignore` line 16 `achat-cli/` → `.achat-cli/` (only line; `*.log` and `/build/` already cover the rest) | `itso` |
| `pyproject.toml`: `include = ["achat*"]` and `achat = "achat.cli:main"`; **no typer** | `architect` |
| `docs/tasks/achat-monitoring.md`, `docs/achat-monitoring.md`, index rows, `CHANGELOG.md` | `documentalist` |

## 4. Increments

`<py>` is `/usr/bin/python3.11` (3.11.16, no tkinter, pytest 9.2.0) or `./.venv/Scripts/python.exe` (3.14.7 win32, tkinter, pytest 9.2.0). There is no `wsl` command and no `sqlite3` binary here.

| Inc | User-visible outcome | Owner | Files (`achat/monitoring/` unless noted) | Depends | Acceptance check |
| --- | --- | --- | --- | --- | --- |
| I1 | A run store exists and `runs list` answers truthfully | `developer` | `state.py`, `record.py`, `../__main__.py`, `tests/test_achat_state.py`, `tests/support/achat_runner.py`, allowlist edit, `.gitignore` line 16 | base commit | A2-1, A7, A7b, A8; `<py> -m achat runs list` → `No runs.` |
| I2 | Transcripts are captured, redacted and rotated; file modes are enforced or reported | `developer` | `transcripts.py`, `errors.py`, `tests/test_achat_redaction.py`, `test_achat_permissions.py` | I1 | A1, A2-1..A2-5, A3, A3b |
| I3 | An operator can watch and inspect a run: `status`, `status --watch`, `show`, `transcript` | `developer` | `views.py`, `monitor.py`, `../cli.py`, `test_achat_tail.py`, `test_achat_exitcodes.py` | I2 | A5, A5b, A5c, A5d, A6, A6b, A15 |
| I4 | Control is gated: `issue-token`, `stop`, `resume`, `retry` behind the section 4 channels | `developer` | `tokens.py`, `monitor.py`, `test_achat_tokens.py`, `test_achat_token_surface.py` | I3 | A4, A4b, A13, A13b, A13c |
| I5 | A model host can read runs over MCP and is refused every ungated mutation | `developer` | `mcp.py`, `test_achat_mcp.py` | I4 | unknown tool → `-32602`; tokenless `stop` → `isError: true`; no tkinter import |
| I6 | A local read-only monitoring window, keyboard operable | `developer` | `gui.py`, `test_achat_gui_headless.py` | I3, I4 | `env -u DISPLAY <py> -m achat monitor` → rc 1, `Error: …` |
| Docs | The delivered behaviour is documented with captured evidence | `documentalist` | `docs/tasks/achat-monitoring.md`, `docs/achat-monitoring.md`, `docs/README.md`, `README.md`, `CHANGELOG.md` | each increment | A11 |

**First preview: end of I3** — `runs list`, `status [--watch]`, `show`, `transcript` over real runs. Identity is a fixed task-commit SHA exercised from a separate linked test worktree at that SHA; a supplementary bundle may sit under the already-ignored `build/previews/achat-monitoring/`. Test steps and expected results per verb are captured in the task note in the documentalist's evidence-block form. `Store(directory)`, `ACHAT_STATE_DIR`, `Clock` and `Sleep` are declared in I1 before any dependent code; seeding is a test fixture, never a product verb (section 3 lists none).

## 5. Rulings

| Item | Ruling |
| --- | --- |
| Journal mode | Rollback journal, `synchronous=FULL`, `busy_timeout=5000`. WAL refused: `-wal`/`-shm` escape the `0600` chmod (`spec/acpgen.spec:1062-1063`). Readers use `mode=ro` + `query_only`. |
| Attempt identity | Global `attempts.id` is the `.jsonl` stem; "tentative n/N" derived with `ROW_NUMBER()` (`orchestration/transcripts.py:269`, `state.py:412-415`). |
| Base branch | `task/achat-monitoring` cut from a commit on the `task/acpgen-v2.3.0` lineage that already contains `tests/` — that is, after the in-flight task commits its untracked entries. `origin/main` is refused as a base: it is `71d4fa8 initial` and holds none of the gates this plan depends on. |
| Import allowlist | One-token derived edit of `tests/test_suite_size.py` (section 3). Refused: a literal `"achat"` append (re-breaks for the next package); an achat-local scan (cannot retract an L0 assertion). Recorded as an authorised L0 amendment with owner notice. |
| CLI boundary and exit codes | `argparse`, `main(argv=None) -> int`, codes `0/1/2/130`. Code `2` (argparse misuse) **extends** section 5, which governs success and failure outcomes; documented in the task note and checked by A5d. |
| Permissions | Capability probe at store init: `ENFORCED` (files `0600`, dirs `0700`), `DEGRADED` (chmod is a no-op on the mount: exactly one `WARNING:` line naming the exposure, rc 0, flag surfaced by `status`), hard-fail when `chmod` raises. `ACHAT_REQUIRE_0600=1` promotes `DEGRADED` to hard-fail. |
| Error prefix | `ERROR: ` on CLI stderr (section 5), `Error: ` in GUI and MCP (sections 6, 7), one shared sanitizer, static text plus exception class only, traceback only in `achat.log`. |
| Log routing | Two handlers, one formatter: file `.achat-cli/achat.log` at INFO (DEBUG with `--verbose`), stderr at WARNING (INFO with `--verbose`); the failure line names the log with a slash-free pointer. |
| Token gate | Mandatory for every MCP mutation and every CLI mutation off a TTY; on a TTY `--confirm` is the section 4 confirmation **only if OD-1 is approved verbatim**. The GUI modal is not a confirmation. |
| Transcript scope | Whole run, steps by ordinal then attempt; `--last N` (20) limits timeline entries; `--raw` prints the stored JSONL, redacted. |
| Redaction | Free-text values redacted at write and re-checked at read, including `--raw`, MCP and tail; the intention is redacted before persistence. |
| `runs list` | Prints id, kind, **intention** and creation time (section 3; `orchestration/views.py:17-20` omits the intention — defect fixed here, not copied). |
| `show`, rotate, `--interval` | `show` wraps at 80 columns with a 2-space hanging indent and never clips (folds at 20 lines on a TTY with a `--full` marker); `rotate-transcripts` reports state-dir-relative paths, labels skipped files by reason and states that `--dry-run` wrote nothing; `--interval` accepts a finite float in `(0, 3600]`, otherwise rc 2. |
| GUI | No heading-click sorting: mouse-only sorting is outside section 6 and would fail the accessibility target. Status is carried by text tokens, never colour alone. |
| Retention | No purge verb is delivered; `.achat-cli/` grows without expiry. Recorded as a specification gap with the manual `rm -rf .achat-cli/` procedure. |

## 6. Acceptance checks

Matrix owned by the `tester`; the `tester` re-runs every row on the synchronized commit and the `itso` personally verifies A2, A4, A12, A14. `S=$(mktemp -d)`, `ACHAT_STATE_DIR=$S`, outside every worktree. A row is `PASS` only with command, interpreter, expected and observed; `PARTIAL` must name its missing fraction.

| Row | Command | Expected |
| --- | --- | --- |
| A1 | `<py> -m unittest discover -s tests -p 'test_achat_redaction.py'`; `grep -R hunter2 "$S"` | OK on both; no match |
| A2-1..5 | permissions module; `find "$S" -type f -perm /077`; `stat -c %a` on `.jsonl.1.gz` and `achat.log`; `ACHAT_REQUIRE_0600=1` on a degraded mount | `ENFORCED` real modes, `DEGRADED` one `^WARNING: ` with rc 0 (**PARTIAL at `/mnt/c`**), promotion → `^ERROR: ` rc 1 |
| A3 / A3b | rotation module; gzip header `mtime` | OK; `0`, archive before truncate, `--dry-run` inert |
| A4 / A4b | tokens module; `ACHAT_STATE_DIR=$S <py> -m achat stop RUN1 </dev/null` | OK (absent/expired/reused refused); stderr `^ERROR: `, stdout empty, rc 1 |
| A5 / A5b / A5c / A5d / A15 | exit-codes module; `runs list`; `status NOPE`; `show` with no argument | `^No runs\.$` rc 0; `^ERROR: ` rc 1; no path on stderr; misuse rc 2; `runs list` carries the intention |
| A6 / A6b | `COLUMNS=80` tail module; `awk 'length>80'`; `LC_ALL=C grep '[^ -~]'` | OK (**PARTIAL**: no Tk widget fraction); empty; no match |
| A7 / A7b / A7c | schema and reader modules; `find "$S" -name '*-wal' -o -name '*-shm'` | OK (CHECK enums, `user_version`, `quick_check`, one running attempt, zero-byte refusal); no output; write refused |
| A8 | state-directory module; `git status --porcelain -uall \| wc -l` unchanged; `test ! -e .achat-cli` | OK (seam + injected clock, no repo-local state) |
| A9 | `./.venv/Scripts/python.exe -m unittest discover -s tests` then `-m pytest tests` | `Ran 407 tests` / `OK (skipped=1)`; `406 passed, 1 skipped` |
| A9b | `<py> -m unittest discover -s tests -p 'test_achat_*.py'`; `<py> -m pytest tests/test_achat_*.py` | N > 0 items, `OK` / N passed, on **both** interpreters. The whole suite on 3.11 is not a target: 8 collection errors and 19 problems, all pre-existing `ruamel` imports in the other task's modules |
| A10 | achat-owned AST scan module (no `typer`, `orchestration` or `tkinter` import under `achat/`) | OK on both |
| A11 | documentation module; `grep -Fc 'spec/monitoring.spec' CHANGELOG.md` | OK; ≥ 1 |
| A12 / A12b | `SAFE_COMPONENT` module; `ACHAT_STATE_DIR=$S <py> -m achat show '../../etc' step </dev/null` | OK on both; stdout empty, `^ERROR: `, rc 1, no jsonl created |
| A13 / A13b / A13c | token-surface module; token alone on stdout, scope/expiry/next on stderr, token absent from stderr and from `$S` | OK; refusals byte-identical, ≤ 80 columns, no token echo |
| A14 | intention redacted in `show`, `runs list` and `--raw` | redacted |

Invalid forms that must not appear in the deliverable: a green whole suite claimed on both interpreters; `discover -s tests -t .`; `-m unittest tests.test_<x>`; a glob row whose only expected output is rc 0; a `tests_achat/` start directory; passing `achat` the allowlist by `sys.path`; editing `MIN_TESTS` or the disk-derived equality; committed `.pyc` or `.pytest_cache`.

## 7. Role contributions

| Role | Status | Contribution |
| --- | --- | --- |
| `team_lead` | contributed, 2 turns | routing, gap register G1–G8, four targeted assignments, three adjudications, final reconciliation |
| `analyst` | contributed | minimum run/step/attempt model; section 3 needs a deterministic offline runner, no LLM; appendable steps; twelve verbs enumerated |
| `architect` | contributed | duplicate rather than refactor `orchestration/`; module layout; argparse boundary; derived allowlist; headless boundaries; tkinter isolation |
| `developer` | contributed | feasibility (~7–8 days), six increments with owned files, owned-file discipline; WAL proposal overruled |
| `dba_dwh_specialist` | contributed | schema, global attempt identity, read-only readers, lifecycle; **no Oracle or RDV impact** |
| `itso` | contributed | both blocking findings, `SAFE_COMPONENT` contract, token/sanitizer/permission/MCP controls, three-state permission probe, section 4 authorisation wording |
| `tester` | contributed | interpreter matrix with measured baselines, section 8 module set, determinism, invalid-form list, preview mechanism |
| `documentalist` | contributed | task-note structure, separate reference page, changelog wording, provability rule, evidence-block form |
| `product_designer` | contributed, **design impact confirmed** | terminal contract, watch lifecycle, empty and error states, token stream split, GUI keys/modal/accessibility, degraded path, six gap corrections and refusal shapes |

No role was unavailable and no role reported no impact for this task.

## 8. Product designer scope check

**"Design impact confirmed" is the correct record.** Sections 3, 5, 6 and 7 all change operator-visible output: textual tables and one-line-per-run listings, a once-per-second watch loop that must end with a status line and a clean exit, stream and exit-code behaviour, a token surface split across two streams, a tkinter window with a modal confirmation and keyboard accelerators, and an MCP refusal payload. A "no impact" finding would have been wrong.

The review corrected the planning scope from four to six surfaces. Complete in the recorded contribution: section 3 read verbs, the watch lifecycle (header once, `Run <id> ended: …`, exit 0, Ctrl+C → 130), empty versus error states, the token stream split, section 6's modal `default="no"`, F5/Ctrl+I, the 1000-line cap, elision, rotation reset, minimum size, the `Error: …` degraded path. Added by this review: section 5 log destination and level routing (the draft covered only message prefixes), section 7 rendering of a refusal to a model host, section 3 `show`/`rotate-transcripts`/`transcript` rendering, the missing intention in `runs list`, the refusal sentence shape, and accessibility beyond the two accelerators (status by text not colour, focus order refresh → transcript → stop with a visible ring and a named focus). GUI heading-click sorting is refused.

Refusal shape adopted: CLI stderr, rc 1, byte-identical for absent, expired and reused tokens, at most 80 columns, no token echo, no path — `ERROR: stop not applied: no valid, unused, unexpired operator token.` followed by `Next: achat issue-token RUN-1 stop | achat stop RUN-1 --token-file -`. MCP returns the same first sentence with a host-appropriate next step and `isError: true`.

## 9. Superseded recorded statements

The architect's `origin/main` baseline (refused on measurement); the tester's "ship `tests/__init__.py`" and every `-t .` and `-m unittest tests.test_<x>` row; the tester's literal allowlist append; "pytest is absent" (9.2.0 on both); the dba's `spec/acpgen.spec:956-957` citation (now `1062-1063`); the documentalist's "remove the pytest row" and "`docs/monitoring.md:111` is false" (both rows are true today); draft decisions 5 and 6 (docs rows, base branch); the ITSO hard-fail permissions rule (now three states); "green on both interpreters" for the whole suite.

## 10. Operator decisions

| # | Decision | Default | Blocks | Refused alternatives |
| --- | --- | --- | --- | --- |
| OD-1 | Approve verbatim: "I approve the interpretation that spec/monitoring.spec section 4 bullet 3 is satisfied by two distinct channels: (a) off a TTY, and on every MCP mutation, by a single-use control token from `achat issue-token`; (b) on a TTY only, by an explicit `--confirm` typed by the operator. The GUI modal is expressly not such a confirmation. The spec text is not edited." | approve | I3 mutation verbs, I4, I6 interrupt | MCP-only token; GUI modal as authorisation |
| OD-2 | Base and sequencing: cut `task/achat-monitoring` from a commit containing `tests/`, after the in-flight task commits | as stated | everything | base on `origin/main`; start from the dirty worktree |
| OD-3 | The one-token amendment to the L0-owned `tests/test_suite_size.py` allowlist | approve | I1 test modules | literal `"achat"` append; achat tests outside the shared tree |
| OD-4 | `DEGRADED` permissions at the operator default (`chmod` is a no-op under `/mnt/c`): code still requests `0600`/`0700`, one `WARNING:` names the exposure, `ACHAT_REQUIRE_0600=1` is available | accept, limitation recorded | I2 verdict wording | hard-fail (unusable at the default path); silent 777 |
| OD-5 | Exit code `2` for argument misuse and `130` for Ctrl+C, extending section 5's `0/1` | approve, documented | I3 | forcing misuse into `1` |
| OD-6 | Packaging: add `achat*` to `include` and the `achat` script, no typer (deviation from `spec/achat-web-cli.spec` sections 4 and 13) | approve | install, I3 | adding typer (forces lockfile and L0 test edits) |
| OD-7 | No retention or purge verb in this task; limitation plus the manual purge procedure | ship with the limitation | release note | inventing a verb section 3 does not define |

**No required-role gap remains.** One material decision remains open and only the operator can close it: OD-1. Until it is approved, I3 ships no mutation verb and I4 removes `--confirm`, so the token becomes mandatory on a TTY too and I6 drops the interrupt and its modal.

## 11. Read-only statement

This review created no repository change except this plan document. The consultations ran read-only: `git rev-parse/status/diff/ls-remote/cat-file/show/ls-tree/check-ignore`, `grep`, `sed`, `ls`, `findmnt`, and `-B` test runs with `PYTHONDONTWRITEBYTECODE=1`. `git diff --cached --name-status` is still empty and `git status --porcelain -uall` still lists the same 23 entries belonging to the in-flight `spec/acpgen.spec` task; `.achat-cli/` does not exist. Implementation must start in its own worktree on `task/achat-monitoring` with explicit-path staging, because this worktree is shared with that in-flight task.
