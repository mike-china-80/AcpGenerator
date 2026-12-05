# Proposed plan — `achat` monitoring layer (`spec/monitoring.spec`)

| Key | Value |
| --- | --- |
| Status | **Reviewed plan, revision 3 — awaiting operator approval.** No implementation authorized. |
| Request | `spec/monitoring.spec` (the spec is the request and defines its scope), plus the referenced `spec/achat-web-cli.spec` and `docs/monitoring.md` |
| Base of record | **`cd3191a`**, immutable cut point for the task branch. Every measurement below comes from a `git archive` extraction of that commit |
| Verification anchor | The synchronized commit on `task/acpgen-v2.3.0` after task L5 lands. Its SHA is recorded **then**, never pre-written; R1–R39 are re-run and re-pinned there |
| Worktree at review time | `/mnt/c/DEV/AcpGenerator`, branch `task/acpgen-v2.3.0`, `HEAD` `130e2d0`. **The tree is dirty and mutating**: five entries belong to a concurrent session implementing task L5 (`acpgen/generate.py`, `acpgen/manifest.py`, `acpgen/deploy.py`, `acpgen/odt_api.py`, `acpgen/odtgen.py`). No measurement is taken from it. `origin/main` = `71d4fa8 initial`, which holds no `tests/`, no `acpgen/` and none of the L0 gates; the branch has no upstream and is 11 commits ahead |
| Supersedes | Revisions 1 (`a7b85e0`) and 2 (`130e2d0`). Revision 2's own base premise, row labelling, E0 scope and baseline count did not survive re-measurement (§9) |
| Prepared by | Primary thread dispatching the Project Lead's assignments. Nested delegation is unavailable in this environment, so every consultation ran as a generic subagent given the role ID, the worktree and the exact `agents/<id>.md` path |
| Consultations | 4 waves, all 9 roles, all read-only. A `team_lead` routing; B1 `tester`, `developer`, `architect`, `itso`, `dba_dwh_specialist` in parallel; B2 `analyst`, `product_designer`, `documentalist` in parallel; C `team_lead` reconciliation. **No role unavailable, no role reported no impact** (§7) |
| Precedent | `docs/plans/acpgen-rebuild-plan.md` (same console, same review shape) |

## 1. Verdict

**Approve-with-changes, and revision 2 was not approvable as written.** The architecture, the twelve-verb surface, the duplicate-not-refactor stance and the six-increment shape survive a third reading. What did not survive: a check matrix whose gap rows are mislabelled, an increment (E0) whose acceptance rows cannot pass at its own commit, a permission claim measured on the wrong filesystem, a rotation query that protects the wrong file, and twelve operator-visible strings with no specification. Twenty-five further gaps were found (G24–G48). All are closed here by ruling, by a new acceptance row, or by escalation into the six operator decisions of §10.

### 1.1 New gaps this revision

| Gap | Finding | Owner | Closed by |
| --- | --- | --- | --- |
| G24 | Nine normative requirements had no acceptance row, including **all three positive mutation paths** (`spec:26,:27,:28`): every I4 row was a refusal | analyst | R28–R33 rows |
| G25 | Two undeclared additions outside the interpretation bundle: `ACHAT_STATE_DIR` (contradicts `spec:11`'s fixed root) and `--attempt` on `show`/`transcript` | analyst | OD-6; §5 ruling on `--attempt` |
| G26 | `--confirm` collapses token phase 1 and phase 2 into one invocation — exactly what `spec:35` and `docs/monitoring.md:89-91` exclude, so it is a **spec amendment**, not an interpretation | analyst | OD-1 |
| G27 | §6 rows `G4`/`G5`/`G6` mislabelled: row `G4` proves G3, row `G5` proves no register gap, row `G6` proves G5, and register G6 (typer) had no row at all | tester | §6 relabelled |
| G28 | The 3.11 baseline was recorded without a count: `Ran 105`, not 523. Eleven modules fail to import on `ruamel`, so they hold 429 items on the venv and **no item of them is executed** | tester | §6.1 |
| G29 | R5 claimed `600/700` observed, but it runs on a tmpfs state root. On the delivered `/mnt/c` 9p mount every file stats `777` and `chmod` is a no-op, so no row measured the delivered root | `itso`, `tester` | R5 relabelled, R36 added |
| G30 | R4's identical-digest proof is unsatisfiable as written: the log handler creates `achat.log` inside the state root on open | `itso` | R4 restated with a pinned file set |
| G31 | The recovery open contradicts §5's "readers never recover", contradicts R24's "journal not deleted", and leaves a crashed worker's attempt `running` forever with no `uncertain` transition | `itso`, `dba_dwh_specialist` | OD-4; R24a/R24b |
| G32 | A disk-derived allowlist redefines first-party as "whatever exists on disk", so a repository directory named after a third-party package turns `import oracledb` green | `itso` | §5 allowlist ruling |
| G33 | G7 needs the full `tests/test_static_scans.py` AST invariant set, not R27's text grep, which aliasing and `__import__('so'+'cket')` evade; it must land **before** the first `achat` module | `itso` | I1 file list, R27 restated |
| G34 | The layering test as specified is undecidable. The precedent has no read-only reader at all, so "no write SQL" must become a method-surface whitelist | `architect` | §5 layering ruling |
| G35 | No acceptance row invoked the `achat` console script, so OD-6's entry point was unproven | `architect` | R35 |
| G36 | Rotation ranks inside a window filtered by `status='running'`, so it ranks only running rows: `{1 passed, 2 running}` yields ordinal 1 and rotation protects `1.jsonl` while truncating the live `2.jsonl` | `dba_dwh_specialist` | §5 rotation ruling, R38 |
| G37 | The ordinal is append-only only. Deleting a **middle** attempt re-attributes the survivor's stem, and the next insert appends onto an orphaned file. R26 deleted a tail attempt, so it passed anyway | `dba_dwh_specialist` | R26 corrected |
| G38 | No index on `attempts(run_id, step, id)`, so every watch frame is `SCAN` + `TEMP B-TREE` on a 9p mount | `dba_dwh_specialist` | §5 schema ruling |
| G39 | The identity gate ignores the persisted `journal_mode` (WAL is sticky, and one stray conversion breaks every `mode=ro` reader); the pragmas are per-connection and non-transactional, and a zero-byte file is a *valid* empty database, so `quick_check` cannot be the emptiness gate | `dba_dwh_specialist` | §5 identity ruling |
| G40 | A reader holding a read transaction blocks the writer's commit (`SQLITE_BUSY`, code 5), and a watch loop that keeps its cursor starves the writer to the 15 s timeout | `dba_dwh_specialist` | §5 concurrency ruling |
| G41 | Ten operator-visible surfaces were unspecified and untested: empty `runs list`, the status step block, the watch header, the transcript timeline and its empty case, `issue-token` success wording, the three mutation success lines, the four rotate skip phrases, help/usage and rc 2 misuse text, the GUI empty state, the MCP next step | `product_designer` | §5 string inventory, R35, R37 |
| G42 | Accessibility: focus **order** is not provable headlessly (it belongs to the thin Tk view, not the view-model), focus visibility and contrast were absent, and nothing stated that Ctrl+I opens the same `default="no"` modal the precedent gates | `product_designer` | §5, declared blocked |
| G43 | The `ERROR:` / `Error:` split is defensible (`spec:40` vs `spec:50`) but undeclared, and no `.py` in the repository emits `ERROR:` while `docs/monitoring.md:104` documents it | `product_designer` | §5 declaration |
| G44 | A separate `docs/achat-monitoring.md` at plan time would document twelve verbs no reader can run | `documentalist` | Deferred to I3 |
| G45 | `docs/monitoring.md` is a fifth shared mutable file, omitted from G16 | `documentalist` | G16 extended |
| G46 | R23 requires a `CHANGELOG.md` edit that §3 forbids on this branch, so it can only pass after integration | `documentalist` | R23 marked post-integration |
| G47 | Both `pyproject.toml` lines are **inert** until a reinstall (the editable finder bakes its mapping at install time), and a `[project.scripts] achat` installed before `achat/cli.py` exists ships a broken executable | `developer` | §4 sequencing |
| G48 | Plan §8 cited sections 3, 5, 6, 7 and dropped 4 while naming a section 4 surface in the next clause | `product_designer` | §8 corrected |

### 1.2 Status of G1–G23

`G1` open as a delivery gap (`OD-5`); `G2` closed, standing constraint; `G3` open, now closed by the §5 allowlist ruling; `G4` closed (pytest 9.2.0 on both interpreters); `G5` open, closed by the `.gitignore` line in E0; `G6` open, documented deviation (`OD-1`-independent); `G7` open, strengthened by G33; `G8` closed, no such fix; `G9` open (`OD-5`); `G10` **reopened this revision** — the tree carries a concurrent task's work, so the base is a commit and never a worktree; `G11` open, demoted to a ruling **with a binding condition** (§5); `G12`, `G13`, `G15`, `G23` closed as rulings, except `G15`, which becomes `OD-3`; `G14` closed as a reservation; `G16` open, extended by G45; `G17`–`G22` open, extended by G36–G42.

## 2. Scope

**In.** Run state in a git-ignored `.achat-cli/` state root (SQLite, rollback journal, `synchronous=FULL`, `busy_timeout` 15000 for writers and 250 for `--watch`, `umask 077` open, `mode=ro` + `query_only` readers with per-query materialization); redacted JSONL transcripts at the per-step ordinal stem with write-and-read redaction; a live `achat.log` in the state root with `--verbose` routing; gzip rotation to `.jsonl.1.gz` with gaps never reused; the three-state permission probe; the twelve verbs of sections 3, 4, 6 and 7; two-phase single-use control tokens; and the section 8 tests.

Twelve verbs, and no others: `runs list`, `status RUN_ID`, `status RUN_ID --watch`, `show RUN_ID ETAPE`, `transcript RUN_ID [--raw] [--last N]`, `stop RUN_ID`, `resume RUN_ID`, `retry RUN_ID ETAPE`, `rotate-transcripts [--max-bytes N] [--dry-run]`, `issue-token RUN_ID {stop,resume,retry} [--etape ETAPE] [--ttl 300]`, `monitor [--interval SECONDES]`, `mcp`.

**Out, refused.** The LLM loop and its providers, scraping and offers, the static HTML report (`spec/achat-web-cli.spec` sections 5, 7, 8, 13), report *generation* (only the reserved path, §5), any network listener, signalling foreign processes, Oracle or RDV access, a purge or retention verb, a stored attempt-ordinal column, WAL, and a `STRICT` schema.

## 3. Enabling changes and their owners

| Change | Owner | Exact target | Lands in |
| --- | --- | --- | --- |
| Derived first-party allowlist: replace the literal at `tests/test_suite_size.py:80` with a set derived from `[tool.setuptools.packages.find] include` in `pyproject.toml` plus `support`; rename to `test_suite_imports_only_stdlib_and_first_party_packages`; a missing or unparseable section fails hard (never a disk fallback) | `developer`, verified by `tester` | one file, ≤14 lines | **E0** |
| `.gitignore:16` `achat-cli/` → unanchored `.achat-cli/`; no other line (`:15 *.log` and `:23 /build/` already cover the log and the preview bundle) | `itso` | one line | **E0** |
| New `achat` package: `achat/__init__.py` (**mandatory** — the derived allowlist admits only packages named by the packaging include), `achat/cli.py`, `achat/__main__.py`, `achat/errors.py`, `achat/monitoring/*` | `architect` design, `developer` code | new | **I1** |
| `pyproject.toml`: `include = ["acpgen*", "achat*"]` and `achat = "achat.cli:main"`; then **one** `pip install -e ".[test]"`. Both lines are inert before the reinstall, and the script must not exist before `achat/cli.py` does | `architect`, `developer` | two added lines | **I1** |
| New `tests/test_achat_*.py` in the shared `tests/` tree; **no `tests/__init__.py`**, no second start directory, no module-level `import tkinter`, re-entrant modules | `tester` | new | **I1+** |
| `tests/test_achat_static_scans.py`: the `achat`-owned AST scan root carrying the **full** invariant set of `tests/test_static_scans.py` — equalities, not greps — with its docstring-immunity and real-import meta-tests | `developer`, `tester` | new, **before the first `achat` module** | **I1** |
| `docs/tasks/achat-monitoring.md` and the changelog/index **proposals**; `docs/achat-monitoring.md` deferred to I3 | `documentalist` | new / proposal only | Docs |

## 4. Increments

`<py>` means the venv interpreter `./.venv/Scripts/python.exe` (3.14.7 win32) or `/usr/bin/python3.11` (3.11.16), as the row specifies. Venv rows always pass `-B` and forward environment variables through `WSLENV` (§6.2).

| Inc | User-visible outcome | Owner | Files | Depends on | Acceptance rows |
| --- | --- | --- | --- | --- | --- |
| **E0** | **Nothing visible — a gate commit, not an increment, and not previewable.** Two one-line enabling edits, provable alone | `developer` | `tests/test_suite_size.py:80`, `.gitignore:16` | base `cd3191a` | G5 row, G32 row, E0-suite row |
| I1 | A run store exists, `runs list` answers truthfully on a seeded store, and `achat` resolves as a console script — **first preview, superseding revision 2's end-of-I3** | `developer` | `achat/__init__.py`, `monitoring/state.py`, `monitoring/record.py`, `achat/__main__.py`, `achat/cli.py` (usage), `pyproject.toml`, `tests/test_achat_state.py`, `tests/test_achat_layering.py`, `tests/test_achat_static_scans.py`, `tests/support/` seeding helper | E0 | R1, R2, R3, R24a, R24b, R26, R28, R34, R35, G32 row |
| I2 | Transcripts are captured, redacted, permission-checked and rotated; a capture failure never fails the run | `developer` | `monitoring/redact.py`, `monitoring/transcripts.py`, `achat/errors.py`, `tests/test_achat_redaction.py`, `test_achat_permissions.py` | I1 | R5, R6, R7, R8, R9, R10, R33, R36, R38 |
| I3 | An operator can watch and inspect a run: `status`, `status --watch`, `show`, `transcript`; **second preview, first linked-worktree bundle** | `developer` | `monitoring/views.py`, `monitoring/monitor.py`, `test_achat_exitcodes.py`, `test_achat_tail.py` | I2 | R11, R12, R13, R14, R15, R25, R29 |
| I4 | Control is gated: `issue-token`, `stop`, `resume`, `retry`, and `rotate-transcripts` behind the two-phase channels | `developer` | `monitoring/tokens.py`, `monitor.py`, `test_achat_tokens.py`, `test_achat_token_surface.py` | I3 | R16, R17, R18, R30, R31, R32 |
| I5 | A model host reads runs over MCP and is refused every ungated mutation | `developer` | `monitoring/mcp.py`, `test_achat_mcp.py` | I4 | R19, R20, R27 |
| I6 | A local read-only monitoring window, keyboard operable | `developer` | `monitoring/gui.py` (tkinter-free view-model + thin view), `test_achat_gui_headless.py` | I3, I4 | R21, R22, R37 |
| Docs | The delivered behaviour is documented with captured evidence | `documentalist` | `docs/tasks/achat-monitoring.md`, `docs/achat-monitoring.md` (from I3), index and changelog proposals | each increment | R23 (**post-integration**) |

Seeding is a test fixture, never a product verb: the twelve verbs stay twelve. `record.py` is the only module that opens a read-write connection; `state.py` owns the schema and the `Store`/`store_factory`; `views.py`, `monitor.py`, `mcp.py` and `gui.py` read only through `ReadStore`. A supplementary preview bundle may sit under the already-ignored `build/previews/achat-monitoring/`.

**Sequencing against task L5.** E0 needs no commit from L5 (its two files are L0-owned and disjoint from L5's set) but must never be built or verified in the shared review worktree. Order: cut `task/achat-monitoring` from `cd3191a` in its own worktree → E0, verified on both interpreters, committed alone → L5 commits untouched on `task/acpgen-v2.3.0` → I1 adds `achat/**` plus the two `pyproject.toml` lines, then one reinstall → I2 onward.

## 5. Rulings

Rulings are final for this plan. Where a ruling overrides a revision 1 or 2 statement or a specialist's dissent, §9 names what was superseded.

| Item | Ruling |
| --- | --- |
| Base and clean tree | The base is `cd3191a` unconditionally, and evidence is measured on `git archive cd3191a`, never on a live worktree. "Clean tree" is a predicate on `task/achat-monitoring`'s own worktree only. The shared worktree may be dirty while another task is in flight. Re-verification happens at the verification anchor, whose SHA is recorded when it exists and never pre-written |
| Transcript stem (G12, G17, G37) | The stem is the **per-step ordinal**, derived by `ROW_NUMBER() OVER (PARTITION BY run_id, step ORDER BY id)`, with no stored column. `attempts.id` stays the SQLite key only. The writer computes the ordinal inside the same `BEGIN IMMEDIATE` that inserts the row. The ordinal is stable only while attempts are append-only; the run lock makes that the rule, and R26 must delete a **middle** attempt to prove it |
| One visible number | Every operator-facing surface prints the ordinal (`Attempt n` as a block heading, `attempt n` inline in the compact status row). No surface prints `attempts.id`, and `--attempt` (an undeclared addition, G25) is renamed `--ordinal` and appears only where §5's string inventory names it |
| Attempt state source | Attempt counts and defaults come from the `attempts` table, never from `steps.current_attempt` (`orchestration/views.py:84,:106` deny transcripts that exist after a retry) |
| Archive naming (G13, G19) | The first archive is `<ordinal>.jsonl.1.gz`; `N` is `max(existing)+1`; a gap is never refilled; the archive is written completely before truncation; `.tmp` is created `0600` and unlinked on any `BaseException`. Never a bare `.jsonl.gz`; a foreign bare archive is reported as skipped and never touched |
| Rotation running set (G19, **G36**) | The window is computed in a **subquery over all attempts of the run**, and the `status='running'` filter is applied **outside** it. Filtering inside the window ranks only running rows and protects the wrong file. Keyed by `(run, step, ordinal)`; never a bare stem, never an empty default. Rotation takes the per-run lock non-blocking and reports a held lock as a skip with its reason |
| Schema (G38, G39) | `CREATE INDEX attempts_step ON attempts(run_id, step, id)` before the first insert, so `status` and `--watch` frames are a covering-index search rather than a scan plus temp B-tree. Identity: `application_id = 0x41434854` and `user_version = 1`, written by the writer at creation, **re-read** by every reader and never migrated; the gate also refuses a persisted `journal_mode` other than `delete`, because WAL is sticky and one stray conversion breaks every `mode=ro` reader. The pragmas are per-connection and non-transactional, so `synchronous` and `busy_timeout` are set on every connection. A zero-byte file is a *valid* empty database, so emptiness is decided by `stat` and the identity gate, never by `quick_check` |
| Journal and durability | Rollback journal, `synchronous=FULL` on every connection, `busy_timeout=15000` for writers and `250` for `--watch`. The open is wrapped in `os.umask(0o077)` so `state.sqlite3`, its `-journal`, the transcripts, the archives, `achat.log` and `<run_id>.lock` are all **requested** `0600`. WAL stays refused |
| Reader boundary (G18, G34, G40) | New `ReadStore(mode=ro, query_only=ON, busy_timeout=…)`, URI-quoted state path. Readers never create the directory, never call recovery, never write. Each query materializes and closes its cursor — never held across a poll — so a watch, GUI or MCP reader cannot starve the writer's commit. The writer retries `SQLITE_BUSY` with bounded backoff; `--watch` and `monitor` treat a busy frame as a skipped frame. A pre-`stat` distinguishes missing (→ `No runs.`, rc 0) from mode `000` or a zero-byte file (→ `ERROR: `, rc 1). The layering test is decidable: the four reader modules import no `sqlite3`, contain no write-SQL literal, and touch no connection attribute outside a whitelisted method surface |
| Hot journal and recovery (G21, **G31**, OD-4) | A read-only open of a dirty database fails `SQLITE_READONLY_ROLLBACK` (776). Recovery is confined to **one function in `record.py`**, reachable only from the store factory: triggered only by 776 on a journal that exists, `mode=rw` and never `rwc`, no directory creation, no schema script, no `recover()` analogue, exactly one hard-coded constant statement with zero interpolation from argv, JSON-RPC or the environment, one attempt, no loop, no writer lock. It closes and re-opens `mode=ro` for the real read, and it refuses — journal preserved, `ERROR: `, rc 1 — if the journal is corrupt or larger than the database. It never creates and never repairs: a failed identity gate refuses rather than migrating. Exactly one `WARNING: ` is emitted, and it is proven unreachable when no journal exists. The recovering verbs are closed at `{runs list, status, show, transcript}` |
| Permissions (G20, G29) | Probe by `stat`, never by trusting `chmod`: a probe file is created `O_EXCL` **in the state root it reports on**, chmod'd `0600`/`0700` and read back. `ENFORCED` (files `0600`, dirs `0700`, `& 0o077 == 0`) is observable only on a real POSIX filesystem; `DEGRADED` emits **exactly one** `WARNING: ` per invocation, rc 0, and surfaces as a `Permissions:` field in `status` and once in the watch header; `ACHAT_REQUIRE_0600=1` promotes `DEGRADED` to `ERROR: ` rc 1; a raising chmod, a symlinked state root or an incomplete probe hard-fails. On `win32` the verdict is `DEGRADED` by definition. `DEGRADED` is never silent, and it states the true consequence: **no POSIX-mode confidentiality** for the state root on the delivered mount, which is also why redaction happens at write and only a sha256 of a token is ever stored. NTFS ACLs are not measured and are not claimed |
| Log location (G15, OD-3) | `achat.log` lives in the state root. `spec:11` and `:7` make all console state live under `.achat-cli/`; `:39` governs the file's name, level and stream routing. Both clauses are normative, so this stays an operator decision, disclosed with its cost: it departs from the precedent the spec claims to copy (`docs/monitoring.md:102`, `acpgen/log.py` → `./acpgen.log`) |
| Log routing | Two handlers, one formatter, one `logging.Filter` applying the redactor: file at DEBUG when `--verbose` else INFO; console at DEBUG when `--verbose` else WARNING. The failure line names the log with a slash-free pointer |
| `rotate-transcripts` (G23) | Gated by a two-phase token scoped to the invocation; `--dry-run` stays free. Refusals byte-identical to the other refusals. Default threshold is exactly `10_485_760` bytes |
| Token gate | Single gate `tokens.require(store, run_id, action, step, token, tty, confirm)`. `--etape` is mandatory for `retry` and refused as meaningless for `stop`/`resume`; a token issued for one step never authorises another. `--ttl` must be a positive integer (rc 2 otherwise), `secrets.token_urlsafe(32)`, only the sha256 stored. Off a TTY and for every MCP mutation the token is mandatory; on a TTY `--confirm` is the confirmation only under OD-1. The GUI modal is not a confirmation |
| Refusal shape | CLI: `ERROR: <verb> not applied: no valid, unused, unexpired operator token.` plus one `Next: ` line, rc 1, ≤80 columns, no token echo, no path, byte-identical for absent, empty, unknown, expired, reused and wrong-scope tokens. MCP: the same first sentence inside `isError: true`, with a host-appropriate next step |
| `Error:` vs `ERROR:` (G43) | `ERROR: ` is the CLI failure prefix of `spec:40`; `Error: ` is the GUI prefix of `spec:50`. Both are literal spec text and both stay. The split is stated once in `docs/achat-monitoring.md`, together with the fact that the duplicated `orchestration/` precedent emits only `Error: ` |
| Visible strings (G41) | `runs list` prints `No runs.` on an **existing empty store as well as an absent root**; the status step block is `  <step>  <status>  attempt <n|->  <timestamp|not started>`; the watch header is `<run>  <kind>  <state>  Permissions: <verdict>  refreshed <HH:MM:SS>  (Ctrl+C to exit)`; `show` prints `Transcript: <state-root-relative POSIX path>` or `Transcript: not captured`; `transcript` prints `No transcript captured.` and, for an unknown run, `No transcripts for run <id>.`; `issue-token` prints `Token: <value>`, `Scope: <verb> <run> [<step>]`, `Expires: in <ttl>s`, `Next: <verb> --token <value>`; the three mutation successes print `Stop requested.`, `Resume requested.`, `Retry scheduled.`; rotation reports POSIX-separated state-root-relative paths and exactly four skip phrases — `skipped: run lock held`, `skipped: not a regular file`, `skipped: outside the transcripts root`, `skipped: below threshold` — and states that `--dry-run` wrote nothing; `achat --help` lists the twelve verbs and no others, and misuse prints a two-line usage with rc 2 |
| MCP contract | `token` stays an optional schema property so a refusal is `isError: true` rather than `-32602`; enforcement lives in the handler and returns before any `Store(...)` construction. `-32602` only for unknown tool, non-object arguments or enum violation; `-32601` unknown method; `-32700` parse; `-32603` a fixed generic text that never interpolates the exception. Frames are capped at 1 MiB with an explicit oversize refusal, and `RecursionError`/`MemoryError` are caught around decode |
| Redaction | One module, `achat/monitoring/redact.py`: `REDACTED = "***REDACTED***"` exists nowhere else under `achat/`. Key list is a superset of `orchestration/transcripts.py:20`; free-text patterns cover `password=hunter2` style assignments, `Bearer `, JWT `eyJ…`, URL userinfo, `sk-…` and `ghp_`/`github_pat_` prefixed tokens. Applied at write (transcript keys and payload, both log handlers, and the intention **before** persistence) and re-applied at read on every path — `transcript`, `transcript --raw`, `show`, `runs list`, MCP, GUI tail, rotation report. Control characters are stripped at the single render boundary only, one `?` per run of non-printables |
| Path safety (G22) | `SAFE_COMPONENT` rejects `.`, `..`, a leading non-alphanumeric, more than 64 characters, a trailing dot or space, colons and Windows device names (`CON`, `NUL`, `AUX`, `COM1`, `LPT1`), with `resolve()` containment as the second gate. Step names are casefold-unique at `create()`, because the default mount is case-insensitive |
| First-party allowlist (G32) | The permitted first-party set is derived from `[tool.setuptools.packages.find] include` in `pyproject.toml` — the same literal the installer uses — plus `support`. A missing or unparseable section fails the test hard. Never derived from on-disk directories: that would make first-party mean whatever exists, and a directory named after a third-party package would turn `import oracledb` green |
| `achat` static scan (G7, G33) | `tests/test_achat_static_scans.py` carries the full AST set-equality invariants of `tests/test_static_scans.py`, never a text grep: the `achat` network-import set is empty, `signal`/`subprocess`/`os.kill`/`os.system` are empty, third-party imports are empty, with a docstring-only fixture yielding zero findings and a real-import fixture yielding at least one. It lands **before** the first `achat` module |
| `runs list` | Prints id, kind, **intention** and creation time (`spec:21`; `orchestration/views.py:17-20` omits the intention — the defect is fixed here, not copied) |
| `show`, rotate, `--interval` | `show` wraps at 80 columns with a 2-space hanging indent and never clips. `--interval` accepts a finite float in `(0, 3600]`, otherwise rc 2 |
| GUI | tkinter-free view-model plus a thin view, so the cap, elision, rotation reset, redaction at read, key mapping, modal default and text-not-colour rule are provable headlessly. **Focus order, focus visibility and contrast are properties of the thin Tk view and are declared blocked**, not claimed (G42). Ctrl+I opens the same `askyesno(default="no")` modal as the precedent (`orchestration/monitoring_gui.py:441-442`), focus lands on No, and Enter/Escape dismiss it — no mouse needed. Status is carried by text tokens, never colour alone |
| `reports/` (G14) | `.achat-cli/reports/` is a reserved name, documented and asserted absent after every verb. Nothing creates or reads it in this task; the static report of `spec/achat-web-cli.spec` will be its only writer |
| Seeding | A test helper under `tests/support/` driving the real store module, never raw SQL, never a product verb and never visible in `achat --help` |
| Retention | No purge verb; `.achat-cli/` grows without expiry and `achat.log` is the unbounded item. The manual procedure is documented: per-run `transcripts/<run>/` removal, truncate the log, never delete an individual `.gz` (it refills a gap), never touch `state.sqlite3` while a run is active |
| L0 amendment (G11) | `.gitignore:16` and `tests/test_suite_size.py:80` are edited as an explicit, disclosed exception to `docs/plans/acpgen-rebuild-plan.md:58,:105`, whose invariant is that later tasks never edit an L0 file. The exception is binding only with both conditions: the derivation must not weaken the allowlist (the ruling above), and the `architect` owes a note in that plan's next revision. Approving this plan approves the exception |

## 6. Acceptance checks

Measured baselines, pinned to a commit and an interpreter, from a clean `git archive` extraction:

| SHA | Interpreter | Command | Observed |
| --- | --- | --- | --- |
| `cd3191a` (base) | venv 3.14.7 | `-B -m unittest discover -s tests` | `Ran 523 tests` / `OK (skipped=1)`, rc 0 |
| `cd3191a` (base) | `/usr/bin/python3.11` | `-m unittest discover -s tests` | **`Ran 105 tests`** / `FAILED (failures=3, errors=22, skipped=2)`, rc 1 |
| verification anchor | both | same | re-run and recorded when the anchor exists |

### 6.1 The 3.11 row is truncation, not parity

Eleven modules fail to import on `/usr/bin/python3.11` (`ModuleNotFoundError: No module named 'ruamel'`), producing 11 `_FailedTest` placeholders plus 11 `test_every_module_executes_at_least_one_item` subtest failures = the 22 errors. Those eleven modules hold **429 items on the venv**; the six importable modules hold 94; `94 + 11 = 105`. **Derived arithmetic, not a per-module observation**: 418 of 523 venv items execute nothing on 3.11. Revision 2 recorded this row without a count, which read as near-parity. The whole 3.11 suite is **not** a target: the `ruamel` errors are pre-existing, and a red suite passes review only when every `FAIL:`/`ERROR:` id is mapped to a named non-monitoring task at that SHA.

A run in the *live* worktree yields 33 failures attributable to the in-flight L5 lane. That number is recorded only to justify the archive-only rule and is **not** a baseline.

Interpreter contract: venv rows run as `./.venv/Scripts/python.exe -B …` with `WSLENV=ACHAT_STATE_DIR:ACHAT_REQUIRE_0600` (that interpreter receives no arbitrary variable from WSL without `WSLENV` and does not forward `PYTHONDONTWRITEBYTECODE`); `ACHAT_STATE_DIR` for venv rows is repo-relative, never `/tmp`, which the venv reinterprets as `C:\tmp`. 3.11 rows use `$(mktemp -d)` under tmpfs.

### 6.2 Matrix

The matrix is owned by the `tester`; `itso` personally re-runs the permission, token, redaction, MCP-cap and scan rows on the synchronized commit. A row is `PASS` only with command, interpreter, SHA, expected and observed; `PARTIAL` must name its missing fraction.

| Row | Interpreter | Command | Expected |
| --- | --- | --- | --- |
| **G3/G32** | both | `-m unittest discover -s tests -p 'test_suite_size.py'`; `grep -n 'allowed |=' tests/test_suite_size.py` | OK; no literal set; derivation reads `packages.find.include`; derived set exactly `{acpgen, orchestration, support}` at E0 and `{acpgen, achat, orchestration, support}` after I1 |
| **parity** | venv only | `-m unittest discover -s tests -p 'test_runner_parity.py'` | `Ran 2 tests` / OK. Restricted to the venv because the 3.11 collection is `ruamel`-truncated (§6.1), **not** because pytest is absent — it is present on both |
| **G5** | both | `git check-ignore -v .achat-cli/x` | `.gitignore:16:.achat-cli/` |
| **G6** | both | `grep -rn 'typer' achat/ pyproject.toml` | no match (documented deviation; the committed gate is `tests/test_acpgen_packaging.py:187-189`) |
| **E0-suite** | venv | `-B -m unittest discover -s tests` at the E0 commit | `Ran 523` / `OK (skipped=1)`, and `git status --porcelain -uall` empty afterwards |
| R1 | both | `ACHAT_STATE_DIR=$S -m achat runs list` with `$S` absent | exactly `No runs.`, rc 0, `$S` still absent |
| R2 | both | `state.sqlite3` chmod `000`, then `runs list`; then a zero-byte `state.sqlite3` | `^ERROR: ` rc 1 in both cases, never `No runs.` |
| R3 | both | `ACHAT_STATE_DIR='/tmp/a#b' … runs list` | reads the true path, not `no such table` |
| R4 | both | pin the compared set: `state.sqlite3`, `-journal`, `transcripts/**` — **excluding `achat.log`**, whose handler creates it on open — digest before and after `runs list`, `status`, `show`, `transcript`, with no hot journal present | identical digest for that set; any journal consumed by a recovery open is the R24a exception |
| R5 | **3.11, tmpfs only** | seed, run, `stat -c %a` on db, `-journal`, `*.jsonl`, `*.gz`, log, `*.lock`, dirs under `$(mktemp -d)` | `600`/`700`; no file matches `-perm /077`; zero `WARNING: `. Proves the implementation **requests** the modes, not that the delivered mount carries them |
| R6 | venv | same flow under `build/achat-accept/r6`; then `ACHAT_REQUIRE_0600=1` | exactly one `^WARNING: `, rc 0, `status` shows `Permissions: DEGRADED`; then `^ERROR: ` rc 1 |
| R7 | both | step message containing `password=hunter2`; `grep -a -r hunter2 "$S"` | no match; `***REDACTED***` present |
| R8 | both | hand-write an unredacted `.jsonl`; then `transcript --raw`, MCP `transcript`, GUI tail | all three redacted (read-side proof independent of write-side) |
| R9 | both | rotate past threshold twice; delete `.2.gz`; rotate again | `1.jsonl.1.gz`, `.2.gz`, then `.3.gz` (gap not reused); no bare `*.jsonl.gz`; `--dry-run` writes nothing |
| R10 | both | rotate while a worker holds the run lock | that run skipped as `skipped: run lock held`, no truncation |
| R11 | both | seed `R1/E2` attempts 1 and 2; `show R1 E2`; `ls "$S/transcripts/R1/E2"` | output contains `Attempt 1` and `Attempt 2`; files exactly `1.jsonl 2.jsonl` |
| R12 | both | retry `E2` so `current_attempt` is NULL; `show R1 E2` | attempt history still rendered, no "no attempt yet" |
| R13 | both | `show '../../etc' step`, `` , `.`, `..`, `CON`, `a.`, 65 chars | rc 1 with `^ERROR: ` and no file created, for all eight |
| R14 | both | `status NOPE`; `show` with a missing argument; watch + SIGINT | `^ERROR: ` rc 1; rc 2; rc 130 |
| R15 | both | watch loop with injected clock and sleep | exactly one render per sleep; `achat/` contains no `time.sleep` or `time.monotonic` |
| R16 | both | `issue-token R1 retry` (no `--etape`); `issue-token R1 stop --etape E2`; `--ttl 0`; `--ttl -5` | each `^ERROR: ` rc 2, no token on stdout; `--ttl 1` accepted and prints `Token: `/`Scope: `/`Expires: `/`Next: ` |
| R17 | both | `stop` with absent, empty, unknown, expired, reused and wrong-scope tokens | stdout empty, one `^ERROR: ` ≤80 columns, rc 1, all six byte-identical, token never echoed |
| R18 | both | `rotate-transcripts` without a token; with `--dry-run` | refused rc 1; `--dry-run` free, rc 0, nothing written |
| R19 | both | MCP: unknown tool; tokenless `stop`; **valid token `stop`** | `-32602`; `isError:true`; positive control succeeds and the mutation applies; `-32603` never carries an exception |
| R20 | both | one MCP frame over 1 MiB, then a valid `runs_list` | one error response, then a normal reply; process alive |
| R21 | venv | `-m achat monitor` with `Tk` forced unimportable | rc 1 with `^Error: ` |
| R22 | both | fixture renders `\x1b`, `\x07`, `\r` | rendered output has no non-printable byte; exactly one `?` per run |
| R23 | **post-integration only** | `grep -Fc 'spec/monitoring.spec' CHANGELOG.md`; `test ! -e "$S/reports"` | ≥1 **after** the changelog proposal is applied by its single writer; absent after every verb. Not assertable on this branch, where §3 forbids the edit |
| R24a | both | writer killed inside `BEGIN IMMEDIATE` (`os._exit`) with a forced spill, so the journal is **hot** (size > 512, magic, non-zero page count); then `status R1` | rc 0, one `^WARNING: ` naming the recovery, no traceback, `-journal` **absent**, pre-crash rows intact. A non-hot journal makes the row vacuous |
| R24b | both | same kill, then `ACHAT_NO_RECOVER=1 status R1` | rc 1, one `^ERROR: `, no traceback, `-journal` **preserved** |
| R25 | both | `create` with steps `Fetch` and `fetch` | refused with a coded error; `/tmp` control shows the filesystem is case-sensitive there |
| R26 | both | **delete a middle attempt** and insert again; then `show` | the ordinal stem is unaffected by id reuse; the survivor keeps its own file and the re-attributed orphan is never appended to |
| R27 | both | `tests/test_achat_static_scans.py` — AST set-equality, not grep | `achat` network imports = ∅, `signal`/`subprocess`/`os.kill`/`os.system` = ∅, third-party imports = ∅; docstring fixture yields zero findings, real-import fixture at least one |
| **R28** | both | seed two runs, then `runs list` | id, kind, **intention** and creation time per run; `No runs.` also on an existing empty store |
| **R29** | both | seed a transcript of 10 records; `transcript R1 E1 --last 3` | exactly 3 records; `--last 0` rc 2 |
| **R30** | both | valid token, then `stop R1` on a TTY and off a TTY | `Stop requested.` rc 0; the run state moves to stopping |
| **R31** | both | `resume R1` with a valid token | resumes at the first unfinished step; `Resume requested.` rc 0 |
| **R32** | both | `retry R1 E2` with a valid token | new attempt row, ordinal increments, downstream results invalidated, `Retry scheduled.` rc 0 |
| **R33** | both | make the transcripts directory unwritable, then run a step | the run does not fail; one `WARNING: `; rc 0 |
| **R34** | both | transcript of exactly `10485760` bytes, then `10485761` | the first is `skipped: below threshold`; the second rotates |
| **R35** | both | the installed `achat --help`; `achat bogus`; `-m achat --help` | the twelve verbs and no others, rc 0; two-line usage rc 2; identical list |
| **R36** | venv | state root on the delivered `/mnt/c` path; then `ACHAT_REQUIRE_0600=1` | exactly one `^WARNING: `, `Permissions: DEGRADED` in `status`; then `^ERROR: ` rc 1 |
| **R37** | both | headless view-model fixture: 1500 lines, a rotation, a control character, Ctrl+I, F5 | cap 1000, reset at rotation, one `?`, the modal opens default No, the key map is exact. Focus order, focus visibility and contrast are **declared blocked** — manual checklist on the venv with a display |
| **R38** | both | seed `{attempt 1 passed, attempt 2 running}`, make `2.jsonl` exceed the threshold, rotate | `2.jsonl` is `skipped: run lock held` or `skipped: below threshold` per its lock state, and `1.jsonl` is the only candidate — the ranking must never return ordinal 1 for attempt 2 |
| **G38** | both | `EXPLAIN QUERY PLAN` of the status query | `SEARCH … USING COVERING INDEX attempts_step`, no `TEMP B-TREE` |

Invalid forms that must not appear: a whole suite claimed green on both interpreters; a 3.11 row without its count; `discover -s tests -t .`; `-m unittest tests.test_<x>`; `state.sqlite3` mtime as the read-only proof; a digest row without a pinned file set; a glob row whose only expectation is rc 0; a `tests_achat/` start directory; `0600` observed on the delivered mount; a first archive named `.jsonl.gz`; a refusal that names a path; `tests/__init__.py`; committed `.pyc` or `.pytest_cache`; `git add -A` in any shared worktree.

**Declared blocked, never "passed":** the interactive GUI window and its focus order, focus visibility and contrast (Tk 9.0 opens a window even with `DISPLAY` unset — PARTIAL, manual checklist on the venv with a display); the TTY `--confirm` path (no operator TTY in automation — PARTIAL pending OD-1); a third-party MCP host (raw stdio JSON-RPC only — PARTIAL); any Oracle-backed row (never).

## 7. Role contributions

| Role | Status | Contribution |
| --- | --- | --- |
| `team_lead` | contributed, 3 turns | routing and gap register; two rounds of adjudication; base split into cut point and verification anchor; the merged G24–G48 register; the six-decision cut; identification of five overclaims in this revision's own draft |
| `analyst` | contributed | G24 (nine requirements with no row, including every positive mutation path), G25 (`ACHAT_STATE_DIR`, `--attempt`), G26 (`--confirm` is a spec amendment); first preview moved to I1; confirmed `spec:29` and the 10 MiB default are satisfied literally |
| `architect` | contributed | base ruling adopted; packaging safety confirmed against the committed gates; layering boundary justified against the precedent's actual defects; `achat.log` placement escalated back to the operator; G34, G35; G48-adjacent |
| `dba_dwh_specialist` | contributed | G36 rotation ranking bug, G37 append-only ordinal and the corrected R26, G38 index, G39 pragma and identity facts, G40 reader/writer contention, G31 post-crash status. **No Oracle, RDV, `CDC_view` or GoldenGate impact** |
| `itso` | contributed | G29 delivered-mount permission truth, G30 digest infeasibility, G31 recovery contradiction and its bound, G32 the allowlist weakening, G33 AST parity instead of grep; the corrected R24a/R24b split |
| `developer` | contributed | G47 (inert `pyproject.toml`, broken script before `cli.py`), E0 shrunk to two lines, the 10-line derivation, invocation-form finding, re-derived estimate (~9.25 d, an estimate) with I6 and I2 as overrun risks |
| `tester` | contributed | G27 row relabelling, G28 the 105-test truncation and its arithmetic, G29 with the mount evidence, R5 restated, R24/R4 corrected, `Ran 523` re-confirmed |
| `documentalist` | contributed | G44 (page deferred to I3), G45 (fifth shared file), G46 (R23 post-integration), base-SHA wording, the changelog entry, the three must-not-copy statements |
| `product_designer` | contributed, **design impact confirmed** | G41 the ten unspecified strings, G42 the accessibility residual and its declared-blocked split, G43 the prefix declaration, G48 the section list; §8 |

No role was unavailable and no role reported no impact. **Required-role gaps: none.** A gap would be created by a profile returning no analysis, a profile missing from `agents/`, delegated dispatch unavailable for the tester's and ITSO's independent implementation-time reviews, or a new user-visible surface appearing after the designer signed off.

## 8. Product designer scope check

**"Design impact confirmed" is the correct record, and "no design impact" would be wrong.** `AGENTS.md` reserves a no-impact finding for work that changes internal behaviour only. This task changes operator-visible output in **spec sections 3, 4, 5, 6 and 7** — revision 3 corrects revision 2, whose defence listed 3, 5, 6 and 7 while its own next clause named the section 4 token surface (G48). The visible surface is: tables and one-line-per-run listings, a once-per-second watch loop that must end with a status line and a clean exit, stream and exit-code behaviour, a token printed on stdout beside refusals on stderr, a tkinter window with a modal confirmation and keyboard accelerators, and an MCP refusal payload.

Revision 3 adds: ten specified strings and empty states (G41); the declared-blocked split for focus order, focus visibility and contrast, which are properties of the thin Tk view rather than the view-model and cannot be proven headlessly (G42); and the `Error:`/`ERROR:` declaration (G43). The tkinter-free view-model is a design requirement, not an implementation preference: without it the WCAG target is unverifiable on an interpreter with no tkinter.

## 9. Superseded recorded statements

**From revision 2.** Its `HEAD cd3191a` cell and empty-`git status` claim (the tree carries a concurrent task's five files); "10 commits ahead" (11); the `G4`/`G5`/`G6` row labels; the 3.11 row without a count; E0's acceptance list and its "increment" framing; `Ran 523` offered as an operative baseline rather than a base-anchor measurement; R5's `600/700` as a delivered-mount claim; R4's undifferentiated digest; R24's "rc 1, journal not deleted"; §5's "readers never call `recover`"; the disk-derived allowlist; "the log lives in the state root" stated as settled rather than as OD-3; the first preview at end of I3; `docs/achat-monitoring.md` at plan time; `--attempt`; the immediate `rotate-transcripts` running set; R26's tail deletion; the claim that E0 and I1 are disjoint from the L5 lane without the reinstall caveat; "seven operator decisions" and then eleven presented as an undifferentiated list.

**From this review's own drafts.** The `team_lead`'s Wave A "base = the commit that lands L5" (withdrawn in Wave C in favour of the architect's split anchors); the `team_lead`'s "close all four OD-9 items" (the log placement returns to the operator); the `developer`'s disk-derived allowlist (superseded by the `itso` finding); the `tester`'s reading of R5 as a permission proof (restated as a probe-capability row); the `product_designer`'s G24/G25 and the `itso`'s G24-G26 numbering (merged into the single G24-G48 register); and this revision's own overclaims, corrected in §5 and §6: "no file confidentiality on drvfs" (it is **no POSIX-mode confidentiality**; NTFS ACLs are unmeasured), "R4 can never yield an identical digest" (unsatisfiable only for a pinned set that includes the log), "418 of 523 never run" (derived arithmetic, not observed per module), "L5's file set is disjoint" (true of the five uncommitted entries only), and "~9.25 days" (an estimate, not a measurement).

## 10. Operator decisions

Six decisions, each with a live alternative. Everything else in this plan — exit codes 2 and 130, packaging without typer, no purge verb, the `reports/` reservation, the ordinal stem, `.jsonl.1.gz`, the rotate token gate, and the conditional L0 amendment — is a **ruling** that approving this plan accepts (G26, G32, G41-G43 remain disclosed beneath them). Answering **"defaults"** accepts every recommendation as written.

| # | Decision | Recommendation | Blocks | Refused alternative |
| --- | --- | --- | --- | --- |
| OD-1 | `spec:35`'s "confirmation opérateur séparée" is satisfied by two channels: a single-use token off a TTY and for every MCP mutation, **and** `--confirm` on a TTY. This collapses token phase 1 and phase 2 into one invocation, so it is a **spec amendment**, not an interpretation; the plan records a numbered deviation and stops presenting the unedited spec as a virtue | approve the amendment and record it | I3 mutations, I4, I5, I6 interrupt | token always, TTY included; GUI modal as authorisation |
| OD-2 | Permissions risk acceptance: on the delivered `/mnt/c` 9p mount, files stat `777` and `chmod` is a no-op, so `DEGRADED` is the only true verdict and it means **no POSIX-mode confidentiality**. Compensated by redaction at write and sha256-only tokens; `ACHAT_REQUIRE_0600=1` promotes the warning to an error | accept, limitation stated | I2 | claiming `0600` on the delivered mount; silent `0666` |
| OD-3 | `achat.log` lives in the state root, against `spec:39`'s "répertoire de travail" and the `acpgen.log` precedent, because `spec:11` and `:7` make all console state live under `.achat-cli/` | approve as interpreted, cost disclosed | I2, I3 | the working-directory literal |
| OD-4 | A read verb may perform **one bounded recovery open** when a hot journal makes `mode=ro` fail, and a crashed worker's attempt is reported as `uncertain` rather than `running` forever. Without it, the only cure for a crash is a token-gated mutation | approve both halves | I1, I3 readers, R24a/R24b | a mutation as the only cure; a permanent `running` |
| OD-5 | Integration target: `origin/main` is `71d4fa8` and holds no `tests/`, no `acpgen/` and none of the L0 gates. Integrate into `task/acpgen-v2.3.0` and defer default-branch integration, **and authorize pushing that branch** to `origin` as a non-default branch | defer integration; authorize the push | delivery, `docs/releases/`, R23 | merging into `origin/main` today |
| OD-6 | `ACHAT_STATE_DIR` is an environment override the spec does not define, and R1-R3, R5, R6 and R25 all presuppose it. Keep it, documented as a test and operator escape hatch, or drop it and re-derive those rows against a fixed root | keep, documented | every state-root row | a fixed root only (re-derives six rows) |

**No required-role gap remains.** Two decisions carry real weight: OD-1, without which I4 ships no mutation verb and I6 loses its interrupt; and OD-3, which decides whether `spec:11` or `spec:39` governs the log. OD-5 is the only outward-facing authorisation requested.

## 11. Risks to accept

| # | Risk | Mitigation | Owner |
| --- | --- | --- | --- |
| 1 | Nothing can be published to `origin/main` yet (G1, G9) | defer integration to the task branch and authorize the branch push (OD-5) | `team_lead` |
| 2 | Permission claims are unprovable on the delivered 9p/NTFS path (G20, G29) | `DEGRADED` by definition, `umask 077`, probe in the state root it reports on, `ACHAT_REQUIRE_0600=1` (OD-2) | `itso` |
| 3 | A hot journal blocks every reader until a read-write open clears it (G21, G31) | bounded recovery open (OD-4), R24a/R24b | `dba_dwh_specialist` |
| 4 | Interactive GUI focus order, visibility and contrast are unproven here | tkinter-free view-model, declared blocked, manual checklist with a display | `tester`, `product_designer` |
| 5 | `achat.log` grows without bound; no retention verb | documented manual purge; never delete an individual `.gz` | `documentalist` |
| 6 | The L0 amendment breaks a stated cross-plan invariant (G11) | the two binding conditions of the §5 ruling: no weakening, plus the architect's note in the rebuild plan | `architect` |
| 7 | Case-insensitive mount collapses `Fetch`/`fetch` (G22) | casefold-unique step validation plus a `/tmp` control row | `developer` |
| 8 | Review-time drift: the shared worktree moved 2 → 4 → 5 dirty entries during this review, all from a concurrent task (G10) | archive-only measurement, a dedicated task worktree, re-pinning at the verification anchor | `team_lead` |
| 9 | Shared mutable files collide with the `acpgen` lane (G16, G45) | proposals not edits; one writer after both merges | `documentalist` |
| 10 | A future `user_version` migration on one interpreter is unreadable on the other (G39) | identity refusal gate ships in I1; never migrate | `dba_dwh_specialist` |
| 11 | I6 overruns: the GUI precedent is monolithic with no view-model seam, so duplication gives no leverage | re-baseline the estimate after I3's preview; I6 is the last increment | `developer` |

## 12. Read-only statement

This revision created no repository change except this plan document. Every consultation ran read-only: `git rev-parse/status/log/show/diff/ls-tree/cat-file/ls-remote/symbolic-ref/check-ignore/diff`, `sed`, `grep`, `ls`, `find`, `findmnt`, and interpreter probes guarded by `PYTHONDONTWRITEBYTECODE=1` or `-B` (pytest with `-p no:cacheprovider`), plus baseline runs on temporary `git archive` extractions that were removed. Synthetic SQLite fixtures were built under `/tmp` only. No Oracle connection, no credentials, no control-plane tokens.

The worktree was **not** clean during this review and this review did not make it so: `acpgen/generate.py`, `acpgen/manifest.py`, `acpgen/deploy.py`, `acpgen/odt_api.py` and `acpgen/odtgen.py` belong to a concurrent session implementing task L5, and they are the reason every measurement here is pinned to `git archive cd3191a`. `.achat-cli/` and `achat/` do not exist. The only working-tree change this revision makes is this plan document. **No implementation is authorized:** I1 may not start until OD-1…OD-6 are answered or accepted as defaults. Implementation then starts in its own worktree on `task/achat-monitoring`, cut from `cd3191a`, with explicit-path staging.
