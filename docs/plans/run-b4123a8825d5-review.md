# Review of run b4123a8825d5

Step `review`, phase `dev`. Reviewed commit **`1cc2ec0`** on
`task/orchestrator-gui-v2.4.0` (nine implement commits `1ca7bd9..1cc2ec0`),
worktree clean before and after every measurement.

Plan of record: [`run-b4123a8825d5-plan.md`](run-b4123a8825d5-plan.md), revision 2.
Register of decisions and reservations:
[`../tasks/run-b4123a8825d5-decisions.md`](../tasks/run-b4123a8825d5-decisions.md).
Request: [`spec/orchestrator_gui.md`](../../spec/orchestrator_gui.md).

## 1. Verdicts

| Role | Verdict | Basis |
| --- | --- | --- |
| `tester` (independent) | **pass with findings** | gate, floor, skip census, per-module counts, guard set and the validate checklist reproduce; four minor evidence defects |
| `itso` (independent) | **fail** | one `SHALL` violation (`R-OG-14.2`, rotation default), one dependency finding, two missing-evidence limbs |
| Project Lead (this record) | **fail** | five defects and two documentation defects returned to the developer; the increments themselves are otherwise present and demonstrated |

Phase `dev`, so nothing here stops the step (`agents/team_lead.md` rule 10): every
open item is either a defect returned to the developer on this branch or a
reservation with an owner and a reopen condition. A defect the implement step can
fix still fails the review, which is why the verdict is `fail`.

## 2. What was executed (measured, project driver)

`cd tests && ../.venv/Scripts/python.exe -B -m unittest discover -s . -p 'test_*.py'`
on CPython 3.14.10 / `sqlite3` 3.50.4 / `os.name == "nt"`.

| # | Command | Observed |
| --- | --- | --- |
| 1 | full discover | `Ran 1931 tests in 128.731s`, `OK (skipped=11)`, exit 0 — floor 1860 met |
| 2 | the twelve-module guard set | `Ran 196 tests`, `OK`, `skipped=0` |
| 3 | the eight new modules, one run each | 24 / 43 / 28 / 37 / 24 / 29 / 45 / 38 = **268**, all `OK` — the note's Annex table exactly |
| 4 | `discover -v`, skip lines only | 11 skipped = 6 PTY (`test_achat_confirm`, `test_achat_token_surface`) + 5 Windows-interpreter (`test_achat_exitcodes`, `test_achat_state`) |
| 5 | `git status --porcelain` before and after 1–3 | empty both times |
| 6 | `git show HEAD:old_spec/acpgen_and_monitor.spec \| sha256sum` / `wc -l` | `1f721272…5420`, 4572 lines |
| 7 | `sha256sum spec/orchestrator_gui.md` / `wc -l` | `efceb487…c49ea`, 626 lines — both unchanged, no re-pin owed |
| 8 | `git grep -n docker -- tests/ orchestration/web/` | 0 |
| 9 | `git grep -n 'HTTPConnection(' -- tests/` | 5 sites, all loopback (`127.0.0.1` or `gui.HOST_ADDRESS`) |
| 10 | served pages through `tests/support/web_fixtures.py` on a seeded root | `/providers` → 5 `data-clause` rows in the order `12.4`, `12.5`, `12.6`, `13.3`, `13.4`, `not in this build` ×5, zero `https?://`; `/` → one `R-OG-14.5` row, the `Auto-refresh` toggle, one `aria-live="polite"` region; `/ollama` → the literal `127.0.0.1:11434/v1` and no `://`; `/profiles` → 11 rows |
| 11 | design substrate | 55 criterion rows, one `BLK-*` code (`BLK-WEB-RENDER`), no conformance word beside it, the registry row and the `docs/README.md` index row present |

The tester re-measured 1–3 independently (its run 1 of the full discover failed
inside `test_orchestration_delivery_stale`; runs 2 and 3 were green, and the ITSO
saw the same single failure once — recorded as `RS-122`). The ITSO re-measured the
wire behaviour independently: `200` with no `Origin` on `GET /`, `404` on
`POST /api/tokens` and `POST /api/hub/tokens` with the page's own `Origin`, `403`
on a foreign or absent `Origin`, `405` with its own `Allow` on a wrong method,
`414` / `431` / `501` / `505` / `400` on the library-generated statuses — each
carrying the five headers and no `Server:` line.

## 3. Defects returned to the developer

| # | Sev | Defect | Evidence | Fix |
| --- | --- | --- | --- | --- |
| `RV-01` | major | **Rotation's default is a live rotation.** `R-OG-14.2`: "the dry run SHALL be the default and SHALL move no byte". `bridge.rotate` defaults `dry_run` to `False`, and the served row forwards the field only when the body carries it, so a bare `POST /api/transcripts/rotate` with `confirm` truncates every oversized transcript | `orchestration/bridge.py:324`; `orchestration/web/server.py:939-941`; the ITSO measured a 282-byte transcript truncated to 0 with `{"action":"rotate","max_bytes":1,"confirm":true}` | `dry_run = request.get("dry_run", True)` with a boolean check, and a check that a call **omitting** `dry_run` leaves every transcript byte-identical and reports `dry_run: true`. The clause's own `*Check:*` tests the dry run, never the default, which is why it is green today |
| `RV-02` | minor | **The declared route shape of `R-OG-5.7` is not honoured.** The clause names `POST /api/transcripts/rotate?max_bytes=&dry_run=`; the served row ignores the query string and reads both fields from a JSON body only, so the plan's own `W6` preview (`curl -X POST ".../api/transcripts/rotate?max_bytes=1&dry_run=1"`) declines instead of rendering the dry run. No test exercises the query form | `orchestration/web/server.py:939-941` (body only, `params` carries path segments); `tests/test_web_security.py:511` posts a body; `docs/plans/run-b4123a8825d5-plan.md:§7` row 7 | Read the query as a fallback for the two named parameters (the clause's shape), or state the body-only form as the delivered shape in the note and in a reservation. The second option is recorded as `RS-114`; the first is one small change |
| `RV-03` | minor | **A route-table check asserts a floor where it claims a closed set.** `test_the_route_table_is_a_closed_set_of_twelve_reads_and_three_writes` asserts `assertGreaterEqual(len(reads), 14)` over a table holding **23** read rows, while `R-OG-10.6` asks for the closed set | `tests/test_web_security.py:152-157`; `orchestration/web/server.py:75-101` | `assertEqual(len(reads), 23)` and rename the test to what it measures |
| `RV-04` | minor | **Two assertions were narrowed in the rewrite.** `assertNotIn("<script", …)` became `assertNotIn("<script>alert", …)`, and `assertNotIn("style=", …)` became `assertNotIn(" style=", …)` | `tests/test_web_server.py:566`; `tests/test_web_pages.py:161`; `tests/test_web_server.py:232` | Restore the broader literals — the page's one script is already asserted positively, so the broad form costs nothing |
| `RV-05` | minor | **`R-OG-9.1`'s first check limb is unimplemented and unrecorded.** The clause's check asks that "a refused mutation writes one `WARNING` line"; a refused mutation writes one `Error: ` line (`R-OG-8.4`, `R-OG-8.6`) and one `read …` line, and no test names a `WARNING` on that path. The register's six spec defects (`RS-100`) do not carry it | `orchestration/web/server.py:946-951`; `git grep -n WARNING -- tests/` → no hit outside `test_achat_*`; `RS-100` | Record it as a seventh spec defect (`RS-113`), because writing a `WARNING` line would break the one-`Error: `-line discipline `R-OG-8.4`/`R-OG-8.6` impose. The clause body's "`WARNING` and above on stderr" limb holds |
| `RV-06` | minor | **`CHANGELOG.md` carries two `### Changed` headings** under `## [Unreleased]` (Keep a Changelog admits one block per category) | `CHANGELOG.md:47` and `:59` | One `### Changed` block; the release-version bullets fold into it |
| `RV-07` | minor | **Two citations are wrong in committed carriers.** `bridge.handle` cites `RS-96` for the token limb while the register records `RS-98`; the register's closing note cites "`run-b4123a8825d5-plan.md` … at line 518" in a file of 397 lines (the absolute path is at line 35) | `orchestration/bridge.py:224`; `docs/tasks/run-b4123a8825d5-decisions.md:221` | Correct both; the register's own duplicate `### 2.3` heading is renumbered in the same commit |

## 4. Missing evidence

| # | Claim | Gap | Owner |
| --- | --- | --- | --- |
| `RV-08` | `R-OG-5.10` "one crawl over **every** served read route" | the crawl covers 13 of the 23 read rows: no page, no asset, no `/api/profiles`, `/api/providers`, `/api/ollama` | `tester` |
| `RV-09` | note §10 item 14 "the checklist's 55 rows" | the count is asserted nowhere; `test_design_checklist` asserts structure, the six blocked subjects and the absence of a conformance word | `tester` |
| `RV-10` | note §10 item 15 "a red-first failure line for every guard move" | plan §6.3 lists seven moves; the `W0` golden pin and the `W5` `TIER_NETWORK_ALLOWLIST` gain for `bridge.py` carry no line, and four recorded lines are not §6.3 rows | `documentalist` + `developer` |
| `RV-11` | `R-OG-11.4` "a symlink resolving outside `spec/`" | no reproducer; the plant exists for rotation (`tests/test_web_service.py:493-500`), not for launch | `tester` |
| `RV-12` | `R-OG-8.3` "a planted `os.stat_result` with a widened mode makes the refusal check redden" | the `gate.mode_of` seam is planted; the widened-mode redden is not asserted | `tester` |

## 5. Verified against the plan, clause by clause (spot checks)

Clause → test → status, read or run by this review: `4.5` (focus, live region,
positive-`tabindex` scan) pass; `4.6`/`4.8` (reference scan with a planted external
`<script src>`) pass; `4.9`/`4.10` (gate legs, `Host`/`Origin`, `405` + `Allow`)
pass; `5.1`/`5.2`/`5.3` (differentials against the console verbs) pass; `5.4`
(`***REDACTED***` under both `raw` limbs, benign marker beside it) pass; `5.9`
(one stderr line, no `audit` row, no 64-hex body) pass; `5.10` **partial**
(`RV-08`); `6.1` (the marker on exactly one option, on two documents) pass; `6.2`
(no answer control, no answer route) pass; `7.1`/`7.2`/`7.4`/`7.5` pass; `8.1`
pass with `RS-98`; `8.2` (AST scan with a plant) pass; `8.3` **partial**
(`RV-12`, `BLK-POSIX-MODE`); `8.4`/`8.5`/`8.6`/`8.7` pass; `9.1` **partial**
(`RV-05`); `9.2` pass; `10.1`/`10.2`/`10.4`/`10.5`/`10.6`/`10.7` pass; `11.1`/`11.2`
pass; `11.3` (argv, `cwd`, `DEVNULL`, minimal environment, run id from the first
line) pass; `11.4` **partial** (`RV-11`); `12.1`/`12.2`/`12.3`/`12.7` pass;
`13.1`/`13.2` (source claim) pass; `13.4` (delivered selection rule) pass; `13.5`
(five rows, a planted sixth reddens) pass; `14.1`/`14.2`/`14.3` pass except
`RV-01`/`RV-02`; `14.4` pass with `RS-108`.

Coverage is stated per clause and never as a percentage: 55 behavioural, 5
refusal-rendered, 3 deferred of 63 live clauses (`RS-88`). The five rows above are
evidence gaps inside that 55, not unsupported behaviour claims.

## 6. Not claimed by this review

No browser, rendered pixel, contrast measurement or assistive-technology pass
(`BLK-WEB-RENDER`, `RS-04`); no real `AF_UNIX` bind, so the service-present limb of
`R-OG-8.6` stays mock-level (`RS-72`, `RS-93`); no `0600`/`0700` evidence
(`BLK-POSIX-MODE`, `RS-02`); no container, image, healthcheck or `SIGTERM`
(`R-OG-14.5`, `RS-01`); no live Ollama reachability (`RS-86`); no security
clearance (`RS-14`); no mutation score or coverage percentage (not part of the
plan's gate). The live `.acp-orchestrator/` was never opened; nothing but loopback
was contacted; no Oracle connection was made.

## 7. Reservations opened here

`RS-113`…`RS-124` in
[`../tasks/run-b4123a8825d5-decisions.md`](../tasks/run-b4123a8825d5-decisions.md)
§2.5, each with an owner and a reopen condition. Load-bearing:
`RS-113` (`R-OG-9.1`'s `WARNING` limb), `RS-114` (`R-OG-5.7`'s query shape),
`RS-121` (the bundled SQLite), `RS-122` (the suite's one flaky module).
