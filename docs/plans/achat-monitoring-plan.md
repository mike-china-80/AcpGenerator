# Proposed plan — `achat` monitoring layer (`spec/monitoring.spec`)

| Key | Value |
| --- | --- |
| Status | **Reviewed plan, revision 2 — awaiting operator approval.** No implementation authorized. |
| Request | `spec/monitoring.spec` (the spec is the request and defines its scope), plus the referenced `spec/achat-web-cli.spec` and `docs/monitoring.md` |
| Worktree | `/mnt/c/DEV/AcpGenerator`, branch `task/acpgen-v2.3.0`, `HEAD` `cd3191a`; `git status --porcelain -uall` empty; `origin/main` = `71d4fa8 initial`; branch has no upstream, 10 commits ahead |
| Supersedes | Revision 1 (`a7b85e0`), reviewed at `93739a0` while the `spec/acpgen.spec` task was still dirty. That task committed during this review (`cd3191a`), so revision 1's base premise, gap attributions and baseline numbers are superseded (§9) |
| Prepared by | Primary thread dispatching the Project Lead's assignments. Nested delegation is unavailable in this environment, so every consultation ran as a generic subagent given the role ID, the worktree and the exact `agents/<id>.md` path |
| Consultations | 4 waves, all 9 roles, all read-only. A `team_lead` routing (gap register, assignments); B1 `analyst`, `architect`, `itso` in parallel; B2 `developer`, `tester`, `product_designer` in parallel; C `dba_dwh_specialist`, `documentalist` in parallel; D `team_lead` reconciliation. **No role unavailable, no role reported no impact** (§7) |
| Precedent | `docs/plans/acpgen-rebuild-plan.md` (same console, same review shape) |

## 1. Verdict

**Approve-with-changes.** The architecture, the twelve-verb surface, the duplicate-not-refactor stance and the six-increment shape survive re-verification. Revision 1 is not approvable because three of its premises are false and fifteen further gaps appeared or became visible (G9–G23):

| Gap | Status at `cd3191a` | Owner | Closing evidence |
| --- | --- | --- | --- |
| G1 plan written against `origin/main` | **open as a delivery gap** (base half closed) | `team_lead` | `git ls-remote --symref origin HEAD` → `refs/heads/main`; `git ls-tree --name-only origin/main` has no `tests/`, no `acpgen/` |
| G2 `tests/__init__.py` in the draft | **closed** — standing constraint only | `tester` | `tests/__init__.py` and `tests/conftest.py` absent; forbidden by `tests/test_suite_size.py:18` |
| G3 new test module importing `achat` breaks the allowlist | **open** | `architect` ruling, `developer` edit | `tests/test_suite_size.py:80` still `allowed \|= {"support", "acpgen", "orchestration"}` |
| G4 "pytest is absent" | **closed, and revision 1's numbers are stale** | `tester` | pytest 9.2.0 on both interpreters; see §6 baselines |
| G5 `.gitignore:16` does not ignore `.achat-cli/` | **open** | `itso` | `git check-ignore -v .achat-cli/x` → rc 1, no rule |
| G6 typer adapter obsolete | **open** — documented deviation | `architect` | `find_spec('typer')` → `None` both; `tests/test_acpgen_packaging.py:181-189` forbids the string |
| G7 no `achat`-owned scan root | **open** | `developer`, `tester` | `tests/test_static_scans.py:17-19` scans `acpgen/` and `orchestration/` only |
| G8 `docs/monitoring.md:128-129` "false pytest rows" | **closed — no such fix** | `documentalist` | both rows are true today |
| **G9 integration target is empty** | **open, blocking delivery** | `team_lead`, operator | `orchestration/delivery.py:136` resolves `main` = `71d4fa8`, which holds none of the gates this plan depends on |
| **G10 base precondition drift** | **closed for the base, live for any dirty tree** | `team_lead`, `tester` | revision 1 measured a worktree that mutated 19 → 22 → 0 dirty entries during the review; base is now `cd3191a` |
| **G11 L0-ownership conflict** | **open, governance** | operator (OD-3) | `docs/plans/acpgen-rebuild-plan.md:58` claims `.gitignore` and `tests/test_suite_size.py`; `:105` states the floor exists so later tasks never edit an L0 file; `docs/tasks/L4.md:118` records L4 honouring it |
| **G12 transcript stem** | **open, resolved by ruling** | `architect` (A7) | `spec:12` names `<tentative>`; `orchestration/transcripts.py:67-76` stems on the global id |
| **G13 archive naming** | **open, resolved by ruling** | `architect` (A7) | `spec:29` says `.jsonl.N.gz`; `transcripts.py:242-251` emits a bare `.jsonl.gz` first **and refills gaps** |
| **G14 "rapports générés"** | **open** | analyst, `documentalist` | `spec:11` names three content classes of `.achat-cli/`; no section 3–8 verb produces or reads a report |
| **G15 log location** | **open, resolved by ruling** | `architect` (D-b) | `spec:11` (all console state under `.achat-cli/`, `:7` counts logs as state) vs `spec:39` ("dans le répertoire de travail") |
| **G16 four shared mutable files** | **open, coordination** | `team_lead`, `documentalist` | `CHANGELOG.md` `[Unreleased]`, `docs/README.md`, `README.md`, `.gitignore:16`, `tests/test_suite_size.py:80` |
| **G17 `attempts.id` is reused** | **open** — strengthens A7 | `dba_dwh_specialist` | `grep -n AUTOINCREMENT orchestration/state.py` → no match; ids `[1,2,3]` → delete 3 → insert → `3` again |
| **G18 read paths that write or hide data** | **open** | `architect` (A5), `dba_dwh_specialist` | `views.py:23-32` `status_lines(recover=True)` writes; `:84`, `:106` default to `steps.current_attempt`, so after a retry existing transcripts are denied |
| **G19 archive/rotation precedent defects** | **open** | `developer`, `dba_dwh_specialist` | `transcripts.py:246-251` refills gaps; `:269` bare-stem skip is fail-open and, with per-step ordinals, cross-run wrong; `:279-288` `.tmp` is 0644 with no `finally` unlink |
| **G20 permissions cannot be enforced by chmod once** | **open, blocking the claims** | `itso` | SQLite creates `state.sqlite3` **and** `state.sqlite3-journal` at 0644, journal recreated per transaction; 9p/NTFS report 0666/0777 after a 0600 chmod; `orchestration/state.py:29` lock file is 0644 |
| **G21 hot journal bricks every reader** | **open, operational** | `dba_dwh_specialist` | a killed writer leaves `-journal`; `mode=ro` fails `SQLITE_READONLY_ROLLBACK` (776) and never clears it |
| **G22 `/mnt/c` is case-insensitive** | **open, silent data collision** | `developer`, `tester` | steps `Fetch` and `fetch` share one transcript directory on the default mount; invisible on `/tmp` |
| **G23 `rotate-transcripts` mutates** | **open, resolved by ruling** | ITSO precedence | `spec:7` requires separate confirmation for any mutation; `spec:34` enumerates only `{stop,resume,retry}` |

## 2. Scope

**In.** Run state in a git-ignored `.achat-cli/` state root (SQLite, rollback journal, `synchronous=FULL`, `busy_timeout` 15000 for writers and 250 for `--watch`, `umask 077` open, `mode=ro` + `query_only` readers); redacted JSONL transcripts at the per-step ordinal stem with write-and-read redaction; a live `achat.log` in the state root with `--verbose` routing; gzip rotation to `.jsonl.1.gz` with gaps never reused; the three-state permission probe; the twelve verbs of sections 3, 4, 6 and 7; two-phase single-use control tokens; and the section 8 tests.

Twelve verbs, and no others: `runs list`, `status RUN_ID`, `status RUN_ID --watch`, `show RUN_ID ETAPE`, `transcript RUN_ID [--raw] [--last N]`, `stop RUN_ID`, `resume RUN_ID`, `retry RUN_ID ETAPE`, `rotate-transcripts [--max-bytes N] [--dry-run]`, `issue-token RUN_ID {stop,resume,retry} [--etape ETAPE] [--ttl 300]`, `monitor [--interval SECONDES]`, `mcp`.

**Out, refused.** The LLM loop and its providers, scraping and offers, the static HTML report (`spec/achat-web-cli.spec` sections 5, 7, 8, 13), report *generation* (only the reserved path, §5), any network listener, signalling foreign processes, Oracle or RDV access, a purge or retention verb, a stored attempt-ordinal column, WAL, and a `STRICT` schema.

## 3. Enabling changes and their owners

| Change | Owner | Exact target |
| --- | --- | --- |
| New `achat` package: `achat/__init__.py` (**mandatory** — the derived allowlist only admits packages carrying `__init__.py`), `achat/cli.py`, `achat/__main__.py`, `achat/errors.py`, `achat/monitoring/*` | `architect` design, `developer` code | new |
| New `tests/test_achat_*.py` in the shared `tests/` tree; **no `tests/__init__.py`**, no second start directory, no module-level `import tkinter`, re-entrant modules | `tester` | new |
| Derived first-party allowlist: replace the literal at `tests/test_suite_size.py:80` with a set derived inline from `collection.REPO_ROOT`/`TESTS_DIR` package directories, and rename the block to `test_suite_imports_only_stdlib_and_first_party_packages` | `developer`, verified by `tester` (OD-3) | one file, ≤12 lines; `tests/support/*` untouched |
| `.gitignore:16` `achat-cli/` → unanchored `.achat-cli/`; no other line (`:15 *.log` and `:23 /build/` already cover the log and the preview bundle) | `itso` (OD-3) | one line |
| `pyproject.toml`: `include = ["acpgen*", "achat*"]` and `achat = "achat.cli:main"`; **no typer, no new dependency** | `architect`, `developer` (OD-6) | two added lines |
| `tests/test_achat_static_scans.py` as the `achat`-owned AST scan root | `developer`, `tester` (G7) | new |
| `docs/tasks/achat-monitoring.md`, `docs/achat-monitoring.md`, index and changelog **proposals** | `documentalist` | new / proposal only |

## 4. Increments

`<py>` means the venv interpreter `./.venv/Scripts/python.exe` (3.14.7 win32) or `/usr/bin/python3.11` (3.11.16), as the row specifies. Venv rows always pass `-B` and forward environment variables through `WSLENV` (§6).

| Inc | User-visible outcome | Owner | Files | Depends on | Acceptance rows |
| --- | --- | --- | --- | --- | --- |
| E0 | Nothing visible: the enabling one-liners land as their own commit | `developer` | `tests/test_suite_size.py:80`, `.gitignore:16`, `pyproject.toml` | base `cd3191a` | G4, G6, R1 |
| I1 | A run store exists and `runs list` answers truthfully | `developer` | `achat/__init__.py`, `monitoring/state.py`, `monitoring/record.py`, `achat/__main__.py`, `tests/test_achat_state.py`, `tests/test_achat_layering.py` | E0 | R1, R2, R3, R4, R24, R26 |
| I2 | Transcripts are captured, redacted, permission-checked and rotated; a capture failure never fails the run | `developer` | `monitoring/redact.py`, `monitoring/transcripts.py`, `achat/errors.py`, `tests/test_achat_redaction.py`, `test_achat_permissions.py` | I1 | R5, R6, R7, R8, R9, R10 |
| I3 | An operator can watch and inspect a run: `status`, `status --watch`, `show`, `transcript` | `developer` | `monitoring/views.py`, `monitoring/monitor.py`, `achat/cli.py`, `test_achat_exitcodes.py`, `test_achat_tail.py` | I2 | R11, R12, R13, R14, R15, R25 |
| I4 | Control is gated: `issue-token`, `stop`, `resume`, `retry`, and `rotate-transcripts` behind the two-phase channels | `developer` | `monitoring/tokens.py`, `monitor.py`, `test_achat_tokens.py`, `test_achat_token_surface.py` | I3 | R16, R17, R18 |
| I5 | A model host reads runs over MCP and is refused every ungated mutation | `developer` | `monitoring/mcp.py`, `test_achat_mcp.py` | I4 | R19, R20, R27 |
| I6 | A local read-only monitoring window, keyboard operable | `developer` | `monitoring/gui.py` (tkinter-free view-model + thin view), `test_achat_gui_headless.py` | I3, I4 | R21, R22 |
| Docs | The delivered behaviour is documented with captured evidence | `documentalist` | `docs/tasks/achat-monitoring.md`, `docs/achat-monitoring.md`, index and changelog proposals | each increment | R23 |

**First preview: end of I3** — `runs list`, `status [--watch]`, `show`, `transcript` over real runs, pinned to a task commit SHA exercised from a separate linked worktree; a supplementary bundle may sit under the already-ignored `build/previews/achat-monitoring/`. Seeding is a test fixture, never a product verb: the twelve verbs stay twelve.

`record.py` is the only module that opens a read-write connection. `state.py` owns the schema and the `Store`/`store_factory`. `views.py`, `monitor.py`, `mcp.py` and `gui.py` read only through `ReadStore`, and `tests/test_achat_layering.py` asserts those four import no `sqlite3` and contain no write SQL.

## 5. Rulings

Rulings are final for this plan. Where a ruling overrides a revision 1 statement or a specialist's dissent, §9 names what was superseded.

| Item | Ruling |
| --- | --- |
| Transcript stem (G12, G17) | The stem is the **per-step ordinal**, derived by `ROW_NUMBER() OVER (PARTITION BY run_id, step ORDER BY id)`, with no stored column. `attempts.id` stays the SQLite key only. Grounds: `spec:12` names `<tentative>` and `attempts.id` is reused after a `DELETE` (no `AUTOINCREMENT` in `orchestration/state.py`). The writer computes the ordinal inside the same `BEGIN IMMEDIATE` that inserts the row. |
| One visible number | Every operator-facing surface prints the ordinal (`Attempt n` as a block heading, `attempt n` inline in the compact status row). No surface prints `attempts.id`. |
| Attempt state source | Attempt counts and defaults come from the `attempts` table, never from `steps.current_attempt` (`orchestration/views.py:84,:106` deny transcripts that exist after a retry). `--attempt` accepts the ordinal. |
| Archive naming (G13, G19) | The first archive is `<ordinal>.jsonl.1.gz`; `N` is `max(existing)+1`; a gap is never refilled; the archive is written completely before truncation; `.tmp` is created `0600` and unlinked on any `BaseException`. Never a bare `.jsonl.gz`; a foreign bare archive is reported as skipped and never touched. |
| Rotation running set (G19) | Keyed by `(run, step, ordinal)` from `SELECT … ROW_NUMBER() … WHERE status='running'`, never a bare stem and never an empty default. Rotation takes the per-run lock non-blocking and reports a held lock as a skip with its reason. |
| Journal and durability | Rollback journal, `synchronous=FULL`, `busy_timeout=15000` for writers and `250` for `--watch` (a 5 s stall per frame is unacceptable). The open is wrapped in `os.umask(0o077)` so `state.sqlite3`, its `-journal`, the transcripts, the archives, `achat.log` and `<run_id>.lock` are all created `0600`. WAL stays refused — because its escapes are long-lived per connection, not because the rollback journal has none. |
| Reader boundary (G18) | New `ReadStore(mode=ro, query_only=ON, busy_timeout=…)`, URI-quoted state path. Readers never create the directory, never call `recover`, and never write. A pre-`stat` distinguishes missing (→ `No runs.`, rc 0) from mode `000` or a zero-byte file (→ `ERROR: `, rc 1). |
| Store identity | `PRAGMA application_id` = `0x41434854` and `PRAGMA user_version` = 1 are written by the store and are a **refusal** gate for readers (0 → not our store; > known → refuse), never a migration trigger. `PRAGMA quick_check` must return `ok`. |
| Hot journal (G21) | A read-only open of a dirty database fails `SQLITE_READONLY_ROLLBACK`. Read verbs may perform one bounded **recovery open** (no application SQL, logged at WARNING, disclosed in the reference page) and then read. |
| Permissions (G20) | Probe by `stat`, never by trusting `chmod`: a probe file is created `O_EXCL`, chmod'd `0600`/`0700` and read back. `ENFORCED` (files `0600`, dirs `0700`, `& 0o077 == 0`) is observable only on a real POSIX filesystem; `DEGRADED` emits **exactly one** `WARNING: ` per invocation, rc 0, and surfaces as a `Permissions:` field in `status` and once in the watch header; `ACHAT_REQUIRE_0600=1` promotes `DEGRADED` to `ERROR: ` rc 1; a raising chmod, a symlinked state root or an incomplete probe hard-fails. On `win32` the verdict is `DEGRADED` by definition. `DEGRADED` is never silent. |
| Log location (G15) | `achat.log` lives in the state root. `spec:11` and `:7` make all console state live under `.achat-cli/`; `:39` governs the file's name, level and stream routing. Recorded as an explicit interpretation in OD-9 and in the task note, so the operator can overrule it without reopening the plan. |
| Log routing | Two handlers, one formatter, one `logging.Filter` applying the redactor: file at DEBUG when `--verbose` else INFO; console at DEBUG when `--verbose` else WARNING. The failure line names the log with a slash-free pointer. |
| `rotate-transcripts` (G23) | Gated by a two-phase token scoped to the invocation; `--dry-run` stays free. Refusals byte-identical to the other refusals. |
| Token gate | Single gate `tokens.require(store, run_id, action, step, token, tty, confirm)`. `--etape` is mandatory for `retry` and refused as meaningless for `stop`/`resume`; a token issued for one step never authorises another. `--ttl` must be a positive integer (rc 2 otherwise), `secrets.token_urlsafe(32)`, only the sha256 stored. Off a TTY and for every MCP mutation the token is mandatory; on a TTY `--confirm` is the confirmation only under OD-1. The GUI modal is not a confirmation. |
| Refusal shape | CLI: `ERROR: <verb> not applied: no valid, unused, unexpired operator token.` plus one `Next: ` line, rc 1, ≤80 columns, no token echo, no path, byte-identical for absent, empty, unknown, expired, reused and wrong-scope tokens. MCP: the same first sentence inside `isError: true`, with a host-appropriate next step. |
| MCP contract | `token` stays an optional schema property so a refusal is `isError: true` rather than `-32602`; enforcement lives in the handler and returns before any `Store(...)` construction. `-32602` only for unknown tool, non-object arguments or enum violation; `-32601` unknown method; `-32700` parse; `-32603` a fixed generic text that never interpolates the exception. Frames are capped at 1 MiB with an explicit oversize refusal, and `RecursionError`/`MemoryError` are caught around decode. |
| Redaction | One module, `achat/monitoring/redact.py`: `REDACTED = "***REDACTED***"` exists nowhere else under `achat/`. Key list is a superset of `orchestration/transcripts.py:20`; free-text patterns cover `password=hunter2` style assignments, `Bearer `, JWT `eyJ…`, URL userinfo, `sk-…` and `ghp_`/`github_pat_` prefixed tokens. Applied at write (transcript keys and payload, both log handlers, and the intention **before** persistence) and re-applied at read on every path — `transcript`, `transcript --raw`, `show`, `runs list`, MCP, GUI tail, rotation report. Control characters are stripped at the single render boundary only, one `?` per run of non-printables. |
| Path safety (G22) | `SAFE_COMPONENT` rejects `.`, `..`, a leading non-alphanumeric, more than 64 characters, a trailing dot or space, colons and Windows device names (`CON`, `NUL`, `AUX`, `COM1`, `LPT1`), with `resolve()` containment as the second gate. Step names are casefold-unique at `create()`, because the default mount is case-insensitive. |
| `runs list` | Prints id, kind, **intention** and creation time (`spec:21`; `orchestration/views.py:17-20` omits the intention — the defect is fixed here, not copied). |
| `show`, rotate, `--interval` | `show` wraps at 80 columns with a 2-space hanging indent, prints `Transcript: <state-root-relative POSIX path>` or `Transcript: not captured`, and never clips. Rotation reports POSIX-separated state-root-relative paths, labels every skip by reason and states that `--dry-run` wrote nothing. `--interval` accepts a finite float in `(0, 3600]`, otherwise rc 2. |
| GUI | tkinter-free view-model plus a thin view, so the cap, elision, rotation reset, redaction at read, key mapping, modal default and focus order are provable headlessly. No heading-click sorting: mouse-only sorting fails the accessibility target. Status is carried by text tokens, never colour alone. |
| `reports/` (G14) | `.achat-cli/reports/` is a reserved name, documented and asserted absent after every verb. Nothing creates or reads it in this task; the static report of `spec/achat-web-cli.spec` will be its only writer. |
| Seeding | A test helper under `tests/support/` driving the real store module, never raw SQL, never a product verb and never visible in `achat --help`. |
| Retention | No purge verb; `.achat-cli/` grows without expiry and `achat.log` is the unbounded item. The manual procedure is documented: per-run `transcripts/<run>/` removal, truncate the log, never delete an individual `.gz` (it refills a gap), never touch `state.sqlite3` while a run is active. |

## 6. Acceptance checks

Measured baselines, pinned to a commit and an interpreter, from a clean `git archive` extraction:

| SHA | Interpreter | Command | Observed |
| --- | --- | --- | --- |
| `cd3191a` (base) | venv 3.14.7 | `-B -m unittest discover -s tests` | `Ran 523 tests` / `OK (skipped=1)` |
| `cd3191a` | `/usr/bin/python3.11` | `-m unittest discover -s tests` | `FAILED (failures=3, errors=22, skipped=2)`; every error is `No module named ruamel`, and the 3 failures are the disk-set equality and runner-parity items those missing imports break |
| `93739a0` (parent, reference only) | venv / 3.11 | same | `Ran 407 tests` / `OK (skipped=1)`; `failures=3, errors=16` |

A red suite passes review only when every `FAIL:`/`ERROR:` id is mapped to a named non-monitoring task at that SHA. The whole 3.11 suite is **not** a target: the `ruamel` errors are pre-existing. The matrix is owned by the `tester`; `itso` personally re-runs the permission, token, redaction, MCP-cap and scan rows on the synchronized commit. A row is `PASS` only with command, interpreter, SHA, expected and observed; `PARTIAL` must name its missing fraction.

Interpreter contract: venv rows run as `./.venv/Scripts/python.exe -B …` with `WSLENV=ACHAT_STATE_DIR:ACHAT_REQUIRE_0600` (that interpreter receives no arbitrary variable from WSL without `WSLENV` and does not forward `PYTHONDONTWRITEBYTECODE`); `ACHAT_STATE_DIR` for venv rows is repo-relative, never `/tmp` (which the venv reinterprets as `C:\tmp`). 3.11 rows use `$(mktemp -d)` under tmpfs.

| Row | Interpreter | Command | Expected |
| --- | --- | --- | --- |
| G4 | both | `-m unittest discover -s tests -p 'test_suite_size.py'`; `grep -n 'allowed \|=' tests/test_suite_size.py` | OK; no literal set, derivation present, derived set `{acpgen, achat, orchestration, support}` |
| G5 | venv only | `-m unittest discover -s tests -p 'test_runner_parity.py'` | OK (2 items) |
| G6 | both | `git check-ignore -v .achat-cli/x`; `git status --porcelain -uall \| wc -l` | `.gitignore:16:.achat-cli/`; unchanged by every row |
| R1 | both | `ACHAT_STATE_DIR=$S -m achat runs list` with `$S` absent | exactly `No runs.`, rc 0, `$S` still absent |
| R2 | both | `state.sqlite3` chmod `000`, then `runs list`; then a zero-byte `state.sqlite3` | `^ERROR: ` rc 1 in both cases, never `No runs.` |
| R3 | both | `ACHAT_STATE_DIR='/tmp/a#b' … runs list` | reads the true path, not `no such table` |
| R4 | both | `find "$S" -printf '%P %s %T@\n' \| sort \| sha256sum` before and after `runs list`, `status`, `status --watch`, `show`, `transcript` | identical digest |
| R5 | **3.11 only** | seed, run, `stat -c %a` on db, `-journal`, `*.jsonl`, `*.gz`, log, `*.lock`, dirs | `600`/`700`; no file matches `find "$S" -type f -perm /077`; zero `WARNING: ` |
| R6 | venv | same flow under `build/achat-accept/r6`; then `ACHAT_REQUIRE_0600=1` | exactly one `^WARNING: `, rc 0, `status` shows `Permissions: DEGRADED`; then `^ERROR: ` rc 1 |
| R7 | both | step message containing `password=hunter2`; `grep -a -r hunter2 "$S"` | no match; `***REDACTED***` present |
| R8 | both | hand-write an unredacted `.jsonl`; then `transcript --raw`, MCP `transcript`, GUI tail | all three redacted (read-side proof independent of write-side) |
| R9 | both | rotate past threshold twice; delete `.2.gz`; rotate again | `1.jsonl.1.gz`, `.2.gz`, then `.3.gz` (gap not reused); `find "$S" -name '*.jsonl.gz'` (bare form) empty; `--dry-run` writes nothing |
| R10 | both | rotate while a worker holds the run lock | that run skipped with a named reason, no truncation |
| R11 | both | seed `R1/E2` attempts 1 and 2; `show R1 E2`; `ls "$S/transcripts/R1/E2"` | output contains `Attempt 1` and `Attempt 2`; files exactly `1.jsonl 2.jsonl` |
| R12 | both | retry `E2` so `current_attempt` is NULL; `show R1 E2` | attempt history still rendered, no "no attempt yet" |
| R13 | both | `show '../../etc' step`, `` , `.`, `..`, `CON`, `a.`, 65 chars | rc 1 with `^ERROR: ` and no file created, for all eight |
| R14 | both | `status NOPE`; `show` with a missing argument; watch + SIGINT | `^ERROR: ` rc 1; rc 2; rc 130 |
| R15 | both | watch loop with injected clock and sleep | exactly one render per sleep; `achat/` contains no `time.sleep` or `time.monotonic` |
| R16 | both | `issue-token R1 retry` (no `--etape`); `issue-token R1 stop --etape E2`; `--ttl 0`; `--ttl -5` | each `^ERROR: ` rc 2, no token on stdout; `--ttl 1` accepted |
| R17 | both | `stop` with absent, empty, unknown, expired, reused and wrong-scope tokens | stdout empty, one `^ERROR: ` ≤80 columns, rc 1, all six byte-identical, token never echoed |
| R18 | both | `rotate-transcripts` without a token; with `--dry-run` | refused rc 1; `--dry-run` free, rc 0, nothing written |
| R19 | both | MCP: unknown tool; tokenless `stop`; **valid token `stop`** | `-32602`; `isError:true`; positive control succeeds and the mutation applies; `-32603` never carries an exception |
| R20 | both | one MCP frame over 1 MiB, then a valid `runs_list` | one error response, then a normal reply; process alive |
| R21 | venv | `-m achat monitor` with `Tk` forced unimportable | rc 1 with `^Error: ` |
| R22 | both | fixture renders `\x1b`, `\x07`, `\r` | rendered output has no non-printable byte; exactly one `?` per run |
| R23 | both | `grep -Fc 'spec/monitoring.spec' CHANGELOG.md`; `test ! -e "$S/reports"` | ≥1; absent after every verb |
| R24 | both | writer killed inside `BEGIN IMMEDIATE` (`os._exit`), then `status R1` | rc 1, one `^ERROR: `, no traceback, `-journal` not deleted, recovery path logged |
| R25 | both | `create` with steps `Fetch` and `fetch` | refused with a coded error; `/tmp` control shows the filesystem is case-sensitive there |
| R26 | both | delete an attempt row and insert again; then `show` | the ordinal stem is unaffected by id reuse |
| R27 | both | `grep -rn 'import subprocess\|import signal\|os.kill\|taskkill\|import socket\|http.server' achat/` | no match |

Invalid forms that must not appear: a whole suite claimed green on both interpreters; `discover -s tests -t .`; `-m unittest tests.test_<x>`; `state.sqlite3` mtime as the read-only proof; a glob row whose only expectation is rc 0; a `tests_achat/` start directory; `0600` observed from the venv interpreter; `tests/__init__.py`; committed `.pyc` or `.pytest_cache`; `git add -A` in any shared worktree.

**Declared blocked, never "passed":** the interactive GUI window (Tk 9.0 opens a window even with `DISPLAY` unset, so the revision 1 row is withdrawn — PARTIAL, needs a manual checklist on the venv with a display); the TTY `--confirm` path (no operator TTY in automation — PARTIAL pending OD-1); a third-party MCP host (raw stdio JSON-RPC only — PARTIAL); any Oracle-backed row (never).

## 7. Role contributions

| Role | Status | Contribution |
| --- | --- | --- |
| `team_lead` | contributed, 2 turns | routing and gap register at `93739a0`; three adjudications; reconciliation, OD table, risk ranking |
| `analyst` | contributed | G12–G15 requirements, twelve-verb enumeration, `--etape`/`--ttl` semantics, `reports/` traceability, `rotate-transcripts` conflict (G23). Its global-id stem position is superseded (§9) |
| `architect` | contributed | A7 ordinal ruling, archive naming, log placement, `__init__.py` requirement, derived-allowlist shape, packaging, integration target (G9), reader boundary |
| `dba_dwh_specialist` | contributed | id reuse (G17), `ROW_NUMBER()` derivation, `attempts`-driven views, journal/`-journal` modes, hot journal (G21), store identity pragmas, cross-interpreter safety, retention arithmetic. **No Oracle, RDV, `CDC_view` or GoldenGate impact** |
| `itso` | contributed | `.gitignore` one-liner, MCP token contract and error codes, stat-verified probe with three states, redaction both ways, `SAFE_COMPONENT` hardening, MCP frame cap, `umask 077`, no signal/subprocess/socket, shared-file discipline |
| `developer` | contributed | feasibility (~7.5 days), owned-file table, sequencing on a moving train, `.tmp`/gap/raw-line refusals, reinstall scope, `readline` cap |
| `tester` | contributed | SHA pinning, interpreter split, `-B`/`WSLENV` contract, digest read-only proof, MCP positive control, withdrawn DISPLAY row, blocked-row discipline |
| `documentalist` | contributed | eight-section task note, verbatim disclosures S1–S7, changelog prepend convention, proposals-not-edits, no release doc yet, untouched `docs/monitoring.md:128-129` |
| `product_designer` | contributed, **design impact confirmed** | ordinal as the single visible number, `Transcript:`/`not captured`, `Permissions:` always shown, tkinter-free view-model, verbatim strings, unproven-PARTIAL wording |

No role was unavailable and no role reported no impact. Required-role gaps: none. A gap would be created by a profile returning no analysis, a profile missing from `agents/`, delegated dispatch unavailable for the tester's and ITSO's independent implementation-time reviews, or a new user-visible surface appearing after the designer signed off.

## 8. Product designer scope check

**"Design impact confirmed" remains the correct record.** Sections 3, 5, 6 and 7 of the spec change operator-visible output: tables and one-line-per-run listings, a once-per-second watch loop that must end with a status line and a clean exit, stream and exit-code behaviour, a token surface split across two streams, a tkinter window with a modal confirmation and keyboard accelerators, and an MCP refusal payload. A "no impact" finding would be wrong.

This revision added five rendering requirements beyond revision 1: the ordinal as the only visible attempt number; `Transcript:`/`not captured` per attempt block; `Permissions: ENFORCED`/`DEGRADED` always in `status` and once in the watch header; POSIX-separated state-root-relative paths in rotate output with exactly four skip phrases; and control-character stripping to one `?` at the render boundary. The tkinter-free view-model is a design requirement, not an implementation preference: without it the WCAG 2.2 AA target is unverifiable on an interpreter with no tkinter.

## 9. Superseded recorded statements

From revision 1: its `origin/main` baseline; "global `attempts.id` is the `.jsonl` stem"; `.jsonl.gz` as a first archive; `achat.log` in the state dir stated as settled rather than as an interpretation; the ungated `rotate-transcripts`; "ship `tests/__init__.py`"; every `-t .` and `-m unittest tests.test_<x>` row; the literal allowlist append; "pytest is absent"; `Ran 407 tests` and `522`/six-failure attributions as *the* baseline; "23 untracked entries"; `env -u DISPLAY … rc 1`; `state.sqlite3` chmod-once and the WAL rationale built on it; `find -newer` as the read-only proof; the `spec:1` citation for the mutation rule.

From this review's own draft positions: the **analyst's** global-id stem (superseded by A7, §5), the **analyst's** "`spec:39` governs the log location" (superseded, recorded as an interpretation in OD-9), the **developer's** ungated `rotate-transcripts` (superseded by ITSO precedence), and the **developer's** "one anchor for state and log" objection (moot once the log lives in the state root). The **tester's** withdrawal of the DISPLAY row is accepted, and the **project lead's** 522/six-failure attribution is recorded as an artefact of a worktree that mutated mid-review.

## 10. Operator decisions

Everything below blocks something concrete. Answering **"defaults"** accepts every recommendation as written.

| # | Decision | Recommendation | Blocks | Refused alternative |
| --- | --- | --- | --- | --- |
| OD-1 | `spec:35` (section 4, third bullet) satisfied by two channels: a single-use token off a TTY and for every MCP mutation; `--confirm` on a TTY only; the GUI modal is expressly not a confirmation; the spec text is unedited | approve verbatim | I3 mutations, I4, I5, I6 interrupt | MCP-only token; GUI modal as authorisation |
| OD-2 | Base is committed `cd3191a` (clean tree, `Ran 523 / OK (skipped=1)` on the venv) | approve — precondition met | everything | the dirty worktree; `origin/main` |
| OD-3 | L0 amendment: `.gitignore:16` and `tests/test_suite_size.py:80`, as an explicit exception to `acpgen-rebuild-plan.md:58,:105` | approve both lines | E0, I1 | literal `"achat"` append; tests outside the shared tree |
| OD-4 | Permissions: `umask 077` open, stat-verified probe, `ENFORCED` only on real POSIX, `DEGRADED` by definition on 9p/win32, `ACHAT_REQUIRE_0600=1` promotes | accept, limitation stated | I2 | chmod-once; silent `0666` |
| OD-5 | Exit codes `2` (misuse) and `130` (Ctrl+C), extending `spec:40`'s `0/1` | approve, documented | I3 | forcing misuse into `1` |
| OD-6 | Packaging: `include = ["achat*"]` and `achat = "achat.cli:main"`, no typer, no new dependency — a documented deviation from `spec/achat-web-cli.spec:27,168` | approve | install, I3 | typer (also breaks a committed test) |
| OD-7 | No retention or purge verb; manual procedure documented; `achat.log` growth named as the unbounded item | ship with the limitation | release note | inventing a verb the spec does not define |
| OD-8 | Integration target (G9): `origin/main` holds no `tests/` or `acpgen/`. Integrate into `task/acpgen-v2.3.0` and defer default-branch integration, or authorise publishing that lineage first | defer; integrate into the task branch | delivery, `docs/releases/` | merging into `origin/main` today |
| OD-9 | Interpretation bundle: ordinal stem (`:12`), `.jsonl.1.gz` first (`:29`), `achat.log` under `.achat-cli/` (`:11` over `:39`), token on `rotate-transcripts` (`:7` over `:34`) | approve as interpreted | I2, I3, I4 | any of the four literals enforced verbatim |
| OD-10 | `reports/`: reserve `.achat-cli/reports/`, assert it absent, declare generation out of scope with a traceability line to `spec:11` | approve | docs, R23 | silent omission; implementing reports |
| OD-11 | Hot journal: allow one bounded recovery open (no application SQL, logged, documented) so read verbs survive a crashed writer | approve | I1, I3 readers | making a token-gated mutation the only cure |

**No required-role gap remains.** Two decisions carry real weight: OD-1, without which I4 ships no mutation verb and I6 loses its interrupt; and OD-9, which contains the four spec interpretations a reader would otherwise have to reverse-engineer from the code.

## 11. Risks to accept

| # | Risk | Mitigation | Owner |
| --- | --- | --- | --- |
| 1 | Nothing can be published to `origin/main` yet (G9) | defer integration to the task branch (OD-8); push `task/acpgen-v2.3.0` to `origin` as a non-default branch with operator authorization | `team_lead` |
| 2 | Permission claims are either unprovable or false on the delivered 9p/NTFS path (G20) | `DEGRADED` by definition, `umask 077`, three-state disclosure, `ACHAT_REQUIRE_0600=1` | `itso` |
| 3 | A hot journal blocks every reader until a read-write open clears it (G21) | bounded recovery open (OD-11) | `dba_dwh_specialist` |
| 4 | Interactive GUI and TTY confirmation are unproven here | tkinter-free view-model, PARTIAL declared, manual checklist on the venv with a display | `tester` |
| 5 | `achat.log` grows without bound; no retention verb (OD-7) | documented manual purge; never delete an individual `.gz` | `documentalist` |
| 6 | The L0 amendment breaks a stated cross-plan invariant (G11) | OD-3 plus a note in the rebuild plan's next revision, by its owner | `architect` |
| 7 | Case-insensitive mount collapses `Fetch`/`fetch` (G22) | casefold-unique step validation plus a `/tmp` control row | `developer` |
| 8 | Review-time drift: the worktree moved 19 → 22 → 0 entries during this review | every number pinned to `cd3191a`; no measurement taken from a dirty tree | `team_lead` |
| 9 | Shared mutable files collide with the `acpgen` task (G16) | proposals, not edits, from this branch; one integration edit after both merges | `documentalist` |
| 10 | A future `user_version` migration on one interpreter is unreadable on the other | `application_id`/`user_version` refusal gate ships in I1 | `dba_dwh_specialist` |

## 12. Read-only statement

This revision created no repository change except this plan document. Every consultation ran read-only: `git rev-parse/status/log/show/ls-tree/cat-file/ls-remote/symbolic-ref/check-ignore/diff`, `sed`, `grep`, `ls`, `find`, `findmnt`, and interpreter probes guarded by `PYTHONDONTWRITEBYTECODE=1` or `-B` (pytest with `-p no:cacheprovider`), plus baseline runs on temporary `git archive` extractions that were removed. No Oracle connection, no credentials, no control-plane tokens.

The consultations left `git diff --cached --name-status` empty and `git status --porcelain -uall` empty at `cd3191a`, and `.achat-cli/` does not exist. The only working-tree change this revision makes is this plan document. **No implementation is authorized:** I1 may not start until OD-1…OD-11 are answered or accepted as defaults, and the base `cd3191a` is recorded on the task branch. Implementation then starts in its own worktree on `task/achat-monitoring`, cut from `cd3191a`, with explicit-path staging.
