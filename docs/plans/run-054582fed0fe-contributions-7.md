# Contributions to the second validation of run `054582fed0fe`

Reproduced as delivered by the two generic subagents the `validate` step
dispatched, each given its role id, its scope and its exact profile path in this
worktree, and each instructed to read `AGENTS.md` and that profile before acting.
Both were read-only: neither wrote a file in the repository and neither changed
git state. Operator-absolute paths are stated home-relative (`~`); no credential
and no secret appears in either report.

**Object.** Branch `task/orchestrator-gui-v2.6.0`, head `6bc9f7f`, code head
`05d4156`, base `c9d96be`. Host: Linux over 9p
(`6.18.33.2-microsoft-standard-WSL2`), CPython `3.14.10` (`python3` resolves to
`~/.venvs/acpgen/bin/python3`), `sqlite3` 3.54.1, no `pytest`, no Oracle driver.

---

## 1. `tester` (`agents/tester.md`)

**Per criterion, as measured.**

| Criterion | Status | Evidence |
| --- | --- | --- |
| `R-OG-22.1` / `22.4` control census | **met** | `tests.test_web_controls` `Ran 19, OK`; independent serve of the nine pages through `RunningServer(runs=2, running=True, questions=True)`: counts equal `EXPECTED` (`/` 2, `/runs/{id}` 6, `…/steps/{step}` 1, `/questions` 2, `/profiles` 1, `/profiles/{id}` 1, `/providers` 31, `/ollama` 4, `/launch` 46), `unbound_controls` 0, `inert_controls` 0, `dialog id="confirm"` 1 on `/providers`, `/ollama`, `/runs/{id}`, `/launch`, `type="password"` 0 on all nine; allowlist `{}` with `CONTROL_ALLOWLIST_OPEN = False`, `ALLOWLIST_SIZE = 0`; click limb `tests.test_web_provider_verbs` `Ran 18, OK` |
| `R-OG-22.3` wrapping | **met** (rendering out of scope) | `tests.test_web_hygiene.WrapAndReflowTests` `Ran 6, OK`, module `Ran 48, OK`; `app.css` 451 lines: `nowrap` 0, `text-overflow` 0, `overflow-x` carriers `["main"]`, one `min-width: 24px`, wrap rules present at `:358-361` and `:387-394` |
| `R-OG-17.1` automatic read | **met** | `JoinedRenderTests` `Ran 2, OK`, `NoTimerTests` `Ran 3, OK`, module `Ran 63, OK`; live: `GET /api/providers/anthropic/usage` → `405` with `Allow: POST`, an unconfirmed same-origin `POST` admitted, a cross-origin one refused; `primeUsage()` called once, `setInterval`/`setTimeout`/`requestAnimationFrame` 0 in the read, no `http-equiv` |
| `R-OG-20.5` / `R-A-62` | **met** | `CatalogueTests` 17, `ApplyToAllTests` 4, `ListingChildTests` 10, `LaunchSpawnTests` 8, all `OK`; served `/launch` 12 047 B: 5 `<input list>`, 5 `<datalist>`, 5 Refresh, 45 options; posted `flash-9` against a measured `["large-1"]` → `bad_request`, one sentence naming the model, 0 children, runs 1 → 1; three distinct list-less sentences; four rows assert a failed read keeps the previous catalogue |
| `R-OG-20.6` / `20.7` | **met in part** | `RoleSectionTests` 7 `OK`, `RoleChoiceTests` 12 `OK`; `/launch` carries one `<details>` with no `open`; `/runs/{id}` carries one `table.role-pairs` with 2 rows under the step table; `python3 -m orchestration start … --role developer:claude:sonnet` → `rc=1`, exactly one `Error: ` line, `select count(*) from runs` → 0. **Gap `D1` below**; and no shipped client is incapable (`ROLE_PAIR_CAPABLE == ("vibe","codex") == AGENT_KINDS`), so the disabled limb is proven against a mocked client |
| `R-OG-21` | **met** | `tests.test_orchestration_task_branch` `Ran 34, OK`; real creation on a stub repository: `branch=task/v2.6.0`, `branch_source=derived`, `tip == origin/main`, `main` unmoved, `HEAD` on the new branch; a taken name → `task/v2.6.0-ffeeddccbbaa`, no branch moved; dirty-tree and unreachable-origin refusals leave `git branch --list` identical; a resume from `main` refused naming both; four name shapes refused while `origin` was unreachable, so the name verdict precedes the fetch; served `id="launch-branch"`; the run page's `class="branch"` |
| `R-OG-16.5` / `12.8` | **met** | `StopNeverPendingTests` `Ran 4, OK`; a paused run with a 2000-01-01 heartbeat renders `stopped` with the store's `sha256` unchanged by the read; with `PATH=""` the page renders 7 `class="card"`, `Providers (7)`, 6 "Not installed", 0 `<meter>`; a stub only in `~/.local/bin` is detected |
| `R-A-24` / `S1-54` | **met** | `tests.test_orchestration_questions` `Ran 45, OK`; `display_columns("e\u0301"*2)` 2 (len 4), `display_columns("é"*3)` 3; `U+009B`, `U+202E`, `\x07`, `U+2066` → `?`; closing pair 59 and 38, joined 98; `_ordinal` → `["-","7","999","-","-","-","-"]`; a decomposed 200-code-point French label yields six lines whose maximum display width is 80 while the maximum `len` is 138 |
| The gate modules | **met in part** | `test_spec_blob_pin` 23, `test_spec_truthup` 44, `test_carrier_figures` 49, `test_v250_floor` 3, `test_release_docs` 24, `test_orchestration_module_manifest` 7, `test_spec_authority` 6 — all `OK`. `test_static_scans` imported as `tests.test_static_scans` fails with `ModuleNotFoundError: support`; under the invocation the carriers state (`cd tests && python3 -m unittest test_static_scans`) it is green. The file is byte-identical at the base and no commit of this run touches it |
| The census and the pin | **met** | discovery `Ran 2144`, `FAILED (failures=58, errors=1, skipped=4)`, `exit=1`, the base's signature at +187 collected items with no red row in the six verified modules or in the gate modules; pin `2bdbf77`, `9e9abeb0…0116`, 4993 lines, `pins.verdict()` = `pinned`; `SUITE_FLOOR` 1959, `LAST_S1_ITEM` 56, `LAST_REQUIREMENT` `R-A-62` |

**Eleven plants**, one per priority clause, in a copy outside the repository,
restored byte-identical afterwards:

| # | Clause | Reverted | Result |
| --- | --- | --- | --- |
| `P1` | `R-OG-22.1`/`22.4` | `action_control("use", …)` → `<span class="inert-control">` | **RED**, 12 failures |
| `P2` | `R-OG-22.3` | `pre { white-space: pre-wrap }` → `nowrap` | **RED**, 3 failures |
| `P2b` | `R-OG-22.3` | `table` gains `min-width: 900px` | **RED** |
| `P3` | `R-OG-17.1` | the v2.5.0 admission (`confirm` required for `usage`) | **RED**, 8 failures |
| `P4` | `R-OG-20.5`/`R-A-62` | `catalogue_refusal` → `""` | **RED**, 2 failures |
| `P5` | `R-OG-20.6` | `<details …>` gains `open` after its other attributes | **GREEN, 169 rows OK** — `D1` |
| `P6` | `R-OG-20.7` | the run page's role-pair block → `""` | **RED** |
| `P7` | `R-OG-21` | `_ref_format_admits` → `return True` | **RED**, 2 failures |
| `P8` | `R-OG-16.5` | the stale-worker branch removed | **RED** |
| `P9` | `R-OG-12.8` | `PROVIDER_SLUGS` loses `"kimi"` | **RED**, 6 failures |
| `P10` | `R-A-24` | `display_columns` → `len` | **RED**, 2 failures |

**New defect `D1`.** `tests/test_web_launch.py:1173` asserts
`assertNotIn("<details open", body)` — one literal spelling. The shipped tag is
`<details class="role-models" id="role-models">`, so the natural spelling
`… id="role-models" open>` contains no `"<details open"`; with it planted,
`test_web_launch` + `test_web_controls` + `test_web_pages` + `test_web_hygiene` +
`test_web_choices` run `Ran 169`, `OK`. `W7`'s own `*Check:*` already reads
"`grep -c '<details'` → 1 with no `open`", so the row must judge the matched tag.
No reservation covers this shape (`RS-402`…`RS-532` checked).

**Not verified, and why.** The 320/768/1280 px rendering (no browser,
`RS-526`); the gate interpreter's verdict (not reachable, `RS-400`); a live
incapable client (none in this build, `RS-462`); vendor-measured catalogues for
six of seven agents (`RS-391`) and per-role enforcement (`RS-382`), both out of
scope.

---

## 2. `documentalist` (`agents/documentalist.md`)

**Item 1 — coverage of the approved scope: met in part.** Every clause the request
names is stated with its behaviour and an evidence row, in the note and in the
release document; the amendment set is exact against the blob (`S1-50`…`S1-56` at
`old_spec/acpgen_and_monitor.spec:4213-4275`, §11.10 at `:1433`, `R-A-61` at
`:1435`, `R-A-62` at `:1462`, `D.17`…`D.23` at `:4858`…`:4987`); every commit id
either carrier names resolves and matches its subject; `git merge-base
--is-ancestor 3f29e34 c9d96be` is true. Gap: `R-OG-20.6` is named with no evidence
row in either carrier (the row exists), and `R-OG-22.2` appears only as `22.2`.

**Item 2 — the documentation rule: met.** The four headings are present; 12
repository-relative links in the note and 2 in the release resolve, 0 broken. The
four "How to try them" commands, run as written: `Ran 75 OK`, `Ran 5 OK`,
`Ran 2 OK`, `Ran 109 OK`. The seeder command exits 0. The `web` command's parser
surface is as written and was not executed (it binds a port). Gap: the commands
omit the mandatory `< /dev/null`, and the preview seeds `/tmp/acp-state`, which
this host reaps mid-run (`RS-529`).

**Item 3 — figures and their rows: met in part.** The census table is **45 of 45**
rows equal to the runner in count and verdict word, one process per module. Seven
named classes each redden under a plant (`CensusTableFigureTests`,
`ReleaseDocumentFigureTests`, `AnchorCountTests`, `UsageFormTableTests`,
`RecordedRunnerFigureTests`, `DecisionTallyTests`, `AttributionTests`). **Six
figures have no regenerating row**: the release's usage table (`:198`), the
release's `(42 in all …)` (`:207`), the note's two module counts and `Ran 75` in
its review section (`:331-332`), the release's same restatement (`:285`), the
note's `Ran 11` (`:267`), and the release's "seven rows" count itself.

**Item 4 — the operator's eight decisions: met.** The spec block carries eight;
the note, the release document and `RD-552` state the same four-way tally, digit
for digit, and the per-decision mapping matches the block item by item. The
classification is defensible: the spec's own verbs are "carried", "left as is" and
"not applicable", so counting a carried decision as applied would be false.

**Item 5 — the pin record: met.** All four note lines are the committed text
verbatim, the on-disk blob is identical, and `pins.verdict()` = `pinned`.

**Item 6 — anchors: met in part.** 49 `path:line` occurrences, 44 resolve as
written; the five that do not are the four `assets/app.js` citations (`D4`) and
`bridge.py:1404-1405`, which resolves only through the `orchestration/` base the
tests use. Every `Ran N` a carrier prints for a named module list equals the
runner: `Ran 75` for `test_web_launch` + `test_web_controls`, `Ran 11` for
`test_orchestration_delivery`, `Ran 16` for `test_static_scans` under its own
invocation, and the as-built record's `Ran 75`.

**Item 7 — claims against the code: met.** Per-step catalogue (`views_json.py:436`,
`server.py:816-848`, `app.js:299-307`, `:557`); the load's read (`app.js:478-513`,
`server.py:106`, `bridge.py:628`); the branch from the fetched `origin/<default>`
(`delivery.py:248-263`); and `grep -rn inert-control` over shipped code is **zero**.

**Item 8 — earlier records: met.** The `v2.5.0` pair is the text published at
`c9d96be`; an independent check at tag `v2.5.0` found 40 of its 42 rows exact in an
archive copy and the other two exact in a clone (their archive failure was a
`git show` without history), and no figure that was never true of that release.
`docs/README.md:19` indexes `v2.6.0`.

**Defects returned.** `D2` (the release's usage-table provenance), `D3` (the `42
in all` count), `D4` (the four `assets/app.js` citations, invisible to a `.py`-only
sweep), plus the note's own coverage sentence (`:108`), whose 73/45/28 counts are
right but whose characterisation of the 28 is not: three of them
(`test_static_scans`, `test_runner_parity`, `test_suite_size`) are neither an
acpgen family nor red on this host.

**Not verified, and why.** The gate interpreter's verdict (not reachable; both
carriers state it as owed); the three-width rendering (no browser; marked Not
Tested); the provider reads themselves (no CLI gives a value on this host, and
none was executed); the `web` and `start` commands (not executed: one binds a
port, one spawns an agent).
