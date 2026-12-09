# Contributions — run `054582fed0fe`, review of the fourth attempt

Delivered by two generic subagents, each given its role id, its scope and its
exact profile path in this worktree, each instructed to read `AGENTS.md` and that
profile before acting. Both read-only: neither wrote a file in the repository and
neither changed git state. Reproduced as delivered, with one redaction policy: no
operator home path or username appears in this carrier (`IT-07`, `RS-476`).

Object under review: branch `task/orchestrator-gui-v2.6.0`, base `c9d96be`,
head `09037c0`. Host of every reading: Linux over 9p
(`6.18.33.2-microsoft-standard-WSL2`), CPython `3.14.10`, `sqlite3` 3.54.1. The
review step's own reconciliation is in
[`run-054582fed0fe-review-4.md`](run-054582fed0fe-review-4.md); the task-note
owner folds the material below into
[`docs/tasks/orchestrator-gui-v2.6.0.md`](../tasks/orchestrator-gui-v2.6.0.md).

---

# Tester contribution — fourth attempt, head `09037c0`

Independent, read-only verification of `09037c0` (`git rev-parse HEAD` →
`09037c035ec831528b925e460bfa3df103de6e88`, branch `task/orchestrator-gui-v2.6.0`,
`git status --porcelain` empty before and after this session; no file under the
worktree was created, modified or deleted, and no git state was changed). Every
plant ran on a copy outside the worktree (`git archive HEAD` into a scratch tree,
and `git clone --no-hardlinks` for the rows that read git history). Host of every
figure below: Linux over 9p (`6.18.33.2-microsoft-standard-WSL2`), CPython
**3.14.10**, `sqlite3` 3.54.1, no `pytest`, no Oracle driver, mode bits read
`777`.

## Verdict

**Pass with reservations.** All three findings are really fixed and each of the
rows the note names reddens when its fix is removed — seven code and document
plants and six census plants were run. The four increments the validation left
owing evidence (`W4`, `W5`, `W8`, `W10`) are now met or met in part. All 45 census
rows of the note are arithmetically and literally true at this head, and no module
regressed against base `c9d96be`.

Reservations (none blocks a `dev` landing under `agents/team_lead.md` rule 10;
each is a finding with an owner):

1. **`F21`'s script limb is asserted by a text scan, not by execution.**
   `test_the_script_keeps_a_step_s_refresh_on_that_step_s_agent`
   (`tests/test_web_launch.py:588`) greps `app.js` for five tokens
   (`RETARGET_TOKENS`, `:84-90`). A build whose `retargetCatalogue` writes the
   right attributes but computes the wrong kind stays green. No JS engine is
   available here (`RS-484`), so this is a limit, not a defect — but the note's
   phrase "the row that proves it" over-claims for that limb.
2. **The census of `R-OG-22.1` (`test_web_controls`) still cannot catch a control
   acting on the wrong entity** — the very shape of `F21`. Proven: with every
   step's picker rendering `codex` selected while its datalist, reading time and
   Refresh stay `vibe`, `tests.test_web_controls` is **19 `OK`** and only
   `test_web_launch` reddens (`['implement', 'plan', 'review', 'validate']`). The
   release's guard is a separate row, not the census; `R-OG-22.4`'s Check does not
   cover it.
3. **The census binds a control by attributes the script never reads.**
   `data-route` appears in `app.js` only where `retargetCatalogue` *writes* it
   (`orchestration/web/assets/app.js:552`); every POST is built from
   `data-name`/`data-scope`, which the census never compares with the entity the
   surrounding region shows. This is the structural cause of reservations 2 and 4.
4. **A control that loses its click handler is invisible on `/ollama`.** The
   handler is bound by `class="action"` (`app.js:445-456`); the census counts
   `data-action`+`data-route`. Planting `class="act"` on the model verbs
   (`orchestration/web/server.py:726`) leaves **106 rows green**
   (`test_web_controls` 19, `test_web_limbs` 14, `test_web_pages` 39,
   `test_web_providers` 34, `test_web_usage` 63, `test_web_routes` 34). On
   `/providers` one row catches the same plant (`test_web_providers.KeyAreaTests`),
   on `/ollama` nothing does.
5. **`W10`'s two set-equality checks are not implemented for this release's
   carriers.** The note names `F1`…`F23` (23 ids), the register 23, `CHANGELOG` 19,
   the release document **7** (`F1`, `F11`, `F12`, `F20`…`F23`);
   `FindingIdSetTests` compares only the v2.5.0 trio
   (`tests/test_carrier_figures.py:309-320`, justified by `RD-505`). No row
   regenerates the increment tally either: `git rev-list --count c9d96be..HEAD` =
   **26** commits against nine rows in the note's table.
6. **`R-OG-17.1`'s "record, per provider, which one works" is recorded as "none"**
   — the seven-row table exists but no provider CLI was executed (`RD-512`):
   source 1 is "not run" or "unverified" for all seven, source 2 absent for all
   seven, source 3 "declined at load". The table is honest and its reopen
   condition is `RS-444`; the clause's verification sentence is nonetheless
   satisfied by a declaration.
7. **The census's control-shape set omits `textarea`.** `/launch` serves one
   (`<textarea id="launch-request" disabled>`, disabled with its reason,
   `RS-268`), so `R-OG-22.1` is satisfied on the live page — but a new textarea
   would be invisible to the census.
8. **`SUITE_FLOOR` stayed at `1959` and `SUITE_HISTORY` gained no reading**
   (`tests/support/contracts.py:83`, `:93`), against the plan's `W10` Check — by
   the third review's own instruction (§7 point 4), and stated as a debt in the
   note (`RS-409`, `RD-495`). The gate-interpreter verdict is **owed**; this
   contribution does not supply it.

## `F21`, `F22`, `F23` re-decided

Each plant was applied to a copy; the command is the module the note names;
"before" is the same command on the unplanted copy (seven modules, `Ran 276`,
`OK`).

| Finding | Fixed? | Plant ran (in a copy, never the worktree) | Command | Before | After |
| --- | --- | --- | --- | --- | --- |
| **`F21`** (`R-OG-20.5`, `W5`) — the Refresh measures the first agent | **Yes**, both limbs | (a) `orchestration/web/server.py:816` `kind = views_json.step_agent(step, chosen.get(step), agents=agents)` → `kind = agents[0][0] if agents else ""` (the `5459f11` form) | `python3 -m unittest tests.test_web_launch < /dev/null` | `Ran 55`, `OK` | `Ran 55`, `FAILED (failures=1)` — `test_web_launch.py:570` `AssertionError: 'vibe' != 'codex'` (`second["agent"]`) |
| | | (b) delete the line `        retargetCatalogue(step, select.value);` from `orchestration/web/assets/app.js:560` | same | `Ran 55`, `OK` | `FAILED (failures=1)` — `retarget_missing` returns `['retargetCatalogue(step, select.value);']` |
| **`F22` (a)** (`F16`, plan §9 row 3) — the shipped resolver was hidden by a module-wide patch | **Yes** | `orchestration/bridge.py:1491-1492` → `return name` | `python3 -m unittest tests.test_web_usage < /dev/null` | `Ran 63`, `OK` | `Ran 63`, `FAILED (failures=4)`: the three new `ShippedResolverTests` plus the pre-existing shadowing row. The third review measured **one** row at `5459f11` |
| | | same plant | `python3 -m unittest tests.test_orchestration_task_branch < /dev/null` | `Ran 34`, `OK` | `Ran 34`, `OK` — `GitChildTests` still patches `delivery.spawnable_executable`, so the `git` limb is proven by two rows together (`ShippedResolverTests` + `test_the_executable_that_runs_is_the_resolved_one`, `:495-517`), not by `GitChildTests` alone |
| **`F22` (b)** (`F17`) — the as-built figures were asserted twice, re-derived never | **Yes** | `docs/design/as-built/launch-surface.md:35` `` `744:def render_launch_page(…` `` → `` `670:…` ``; `:51` `` `Ran 74 tests` `` → `` `Ran 29 tests` `` | `python3 -m unittest tests.test_design_asbuilt < /dev/null` | `Ran 36`, `OK` | `Ran 36`, `FAILED (failures=2)`: `FigureClaimTests.test_every_line_an_as_built_page_cites_carries_what_it_quotes` and `…test_every_runner_count_is_what_the_runner_collects` (`['test_web_launch','test_web_controls'], 29, 74`) |
| **`F22` (c)** (`F19`) — the two corrected carrier sentences were unguarded | **Yes** | `docs/releases/v2.6.0.md:120` `never \`test_web_choices\`` → `` in `test_web_choices` ``; the note's `test_orchestration_delivery` row → `passes standalone` | `python3 -m unittest tests.test_carrier_figures < /dev/null` | `Ran 45`, `OK` | `FAILED (failures=3)`: the delivery-row row, the attribution row and the plant row. `tests.test_release_docs` stays `Ran 24`, `OK` — the guard is in `test_carrier_figures`, exactly as the note says |
| **`F22` (d)** — the register's four anchor counts | **Yes** | the register's `31 / 10 / 18 / 17` → `45 / 8 / 15 / 15` (the figures the third review falsified) | `python3 -m unittest tests.test_carrier_figures < /dev/null` | `Ran 45`, `OK` | `FAILED (failures=1)` — `AnchorCountTests`: `[45, 8, 15, 15] != [31, 10, 18, 17]` |
| **`F23`** (`R-A-62`, `R-OG-20.5`) — one sentence for two listing outcomes | **Yes** | `bridge.py:1547` `return None, None, LISTING_TIMEOUT` → `LISTING_FAILED`, and the sentence map's `LISTING_TIMEOUT` → `REFUSAL_LISTING_EMPTY` (the `5459f11` semantics) | `python3 -m unittest tests.test_web_launch < /dev/null` | `Ran 55`, `OK` | `FAILED (failures=1)` — `ListingChildTests.test_a_child_that_never_answers_keeps_the_previous_catalogue` compares the two sentences |

Anchors re-read rather than trusted: `server.py:816` is the `step_agent` call and
`:848` the `data-route` line of the same loop; `views_json.py:436`
`def step_agent`; `app.js:541` `function retargetCatalogue(step, kind) {`;
`bridge.py:1404-1405` the two new constants, `:1414-1425`
`REFUSAL_LISTING_NOT_STARTED`, `:1599-1606` the outcome→sentence map. All resolve
to what the note says.

**Measured caveat on `F21`'s predicate.** Under plant (a) the row reddens at
`:570`, *after* `assertEqual(misdirected(bindings), [], …)` at `:566` has
**passed**: a page where all five pickers render the first agent is
self-consistent, so `misdirected` — the census-like predicate — sees nothing. The
row's guard is the injected `step_agents={"plan-review": "codex"}`
(`test_web_launch.py:562`) and the value assertions that follow it. That is why
the separate `CatalogueTests` row catches what the census cannot.

## Increment acceptance

| Increment | Clause | Verdict | Evidence measured | Gap |
| --- | --- | --- | --- | --- |
| `W4` | `R-OG-17.1`, `R-A-62` | **met** | the two limbs the validation named now have rows and both redden: plant `views_json.usage_readings` to drop `windows` → `JoinedRenderTests` reddens (7 sub-test failures) while `Ran 63`; plant `window.setInterval(primeUsage, 60000)` inside `primeUsage` (`app.js:467`) → `NoTimerTests.test_the_read_runs_once_per_load_and_no_timer` reddens and its paired control reddens too. Route `POST`-only and the seven-row form table are green (`test_web_usage` 63 `OK`) | the form table's content is "none works here" (reservation 6); the no-timer limb is a source scan |
| `W5` | `R-OG-20.5`, `R-A-62` | **met** | `F21` and `F23` closed with reddening plants; `test_web_launch` 55 `OK`, `test_web_controls` 19 `OK`, `test_web_usage` 63 `OK`. Served `/launch`: five datalists each carrying its own step's agent, five pickers with `selected` on that agent, five Refresh buttons naming it | the retarget limb is text-only (reservation 1); **the review adds `F24` on the "apply to all" control, which this scope did not cover** |
| `W8` | `R-OG-21.1`…`21.3`, `R-A-61` | **met** | plant `orchestration/__main__.py:626` (`begin_task_branch`) → `if True: return None` → `Ran 34`, `FAILED (failures=1)`: `ConsoleWiringTests.test_a_launch_creates_its_branch_through_the_console_s_own_call` (`0 != 1`). The validation measured 115 rows of three modules green under the same mutation | the console's call is proven on a stub git object; no row runs `git init` (unchanged) |
| `W10` | carriers, plan §9 rows 1/3/13 | **met in part** | "How to try them" exists and its four commands run as stated: 74 / 5 / 2 / 105 rows, all `OK`. The decision tally exists: 1 applied, 3 carried, 3 recorded, 1 not applicable — its arithmetic on the eight decisions is right. Every census digit regenerates (change `test_web_usage \| 63 OK` → `64 OK` → `CensusTableFigureTests` reddens, `63 != 64`). The pin is `2bdbf77`, sha256 `9e9abeb0…190116`, 4993 lines, identical on disk; `test_spec_blob_pin` 23 `OK` | id-set equality and the increment tally are not rows and do not hold (reservation 5); the floor did not move (reservation 8); the gate-interpreter verdict is owed. **The review adds `F25` (the register's tally contradicts the note) and `F26` (the attribution row cannot redden for its defect)** |

Supporting readings re-measured: `test_v250_floor` 3 `OK` with `SUITE_FLOOR =
1959`; `test_spec_truthup` 44, `test_spec_authority` 6,
`test_orchestration_module_manifest` 7, `test_release_docs` 24, all `OK`;
`cd tests && python3 -m unittest test_static_scans` → `Ran 16`, `OK`; the note's
claim that `test_orchestration_delivery` fails as a bare module is true
(`ModuleNotFoundError: No module named 'orchestration'`).

## The control census

Read from the **served** markup, not from the builder: a console root seeded with
the suite's own seeder plus host fixtures and two catalogue sidecars (`vibe` →
`vibe-large-1`, `vibe-fast-2` at `2026-12-09T10:00:00Z`; `codex` → `gpt-5`,
`gpt-5-mini` at `2026-12-09T11:30:00Z`), served by
`python3 -m orchestration web --root … --port 8099` and fetched with `curl`.
Control counts on that served body, with the suite's own pattern: `/launch`
**46**, `/providers` **31**, `/runs/{id}` **6**, `/` 2 — the first three equal
`EXPECTED` in `tests/test_web_controls.py:82-92`. Served `/providers` carries
**7** cards, **0** `inert-control`, **0** `type="password"`, **1**
`<dialog id="confirm">`; `/launch` carries **1** `<details>` and no `open`.

| Page | Control (id / selector) | Handler | Route | Visible effect | Verdict |
| --- | --- | --- | --- | --- | --- |
| /launch | `select#theme` | `change` → `applyTheme` | none (local) | `data-theme` on `<html>` + `localStorage` | bound |
| /launch | `input#launch-spec`, `select#launch-phase`, `input#launch-branch` | read by `launchFlow` into the POST body | `/api/flows` | one run created, window follows it | bound (labelled fields) |
| /launch | `input#apply-to-all` (checkbox) | `applyToAll()` (`:295`, called `:338`) | in-page | the first step's pair is copied to the five pickers | bound — **but see `F24`: it changes four agents without reloading their lists** |
| /launch | `textarea#launch-request` **disabled** + "Disabled: … (RS-268)" | none | none | none (disabled with reason) | bound by disabling — **not in the census shape set** (reservation 7) |
| /launch | `select#agent-<step>` ×5 | `change` → `retargetCatalogue` then `loadCatalogue` (`:556-561`) | `GET /api/catalogue/<kind>` | that step's datalist and reading time are refilled | bound; served default `vibe` |
| /launch | `input#model-<step>` ×5 (`list="models-<step>"`) | `stepChoices()` | `/api/flows` | the typed model reaches the run | bound |
| /launch | `button[data-action=refresh]` ×5 | `click` → `openConfirm` → `confirm-accept` → `applyAction` | POST `/api/catalogue/<data-name>/action` | the step's list, the live region and the reading time change | bound; all five served as `data-name="vibe"` = the picker's own `selected` |
| /launch | `summary` of `#role-models` | native disclosure; `data-role-count` updated | none | the section opens, the count moves | bound |
| /launch | `select#role-agent-<role>` + `input#role-model-<role>` ×11 roles | `input`/`change` → `updateRoleCount`; `roleChoices()` | `/api/flows` | the count moves; the pair is posted | bound |
| /launch | `button[data-action=launch]` | `openConfirm` → `launchFlow` | `/api/flows` | one run, `#launch-result` filled | bound |
| /launch | `#confirm-cancel`, `#confirm-accept` | `closeConfirm` / `applyAction` | the pending action's route | dialog closes, action sent or dropped | bound (declared dialog pair) |
| /providers | `button[data-action=use]` ×7 | `openConfirm` → `applyAction` → `reportProvider` | POST `/api/providers/<slug>/action` | `data-selected-for` slot and the live region change | bound |
| /providers | `select#mode-<slug>` ×7 (`class="action"`) | `change` → `openConfirm` unless unchanged | POST `/api/providers/<slug>/action` `{verb:"mode"}` | `data-mode-for` slot; `openai`'s is **disabled** with its reason | bound; disabled-with-reason on `openai` |
| /providers | `button[data-action=usage]` ×7 | `openConfirm` → `applyAction` (suffix `/usage`) | POST `/api/providers/<slug>/usage` | `data-usage-for` slot states the read or its reason | bound |
| /providers | `button[data-action=test]` ×7 | `openConfirm` → `applyAction` → `reportProvider` | POST `/api/providers/<slug>/action` | `data-count-for` slot shows the model count | bound |
| /runs/{id} | `button#auto-refresh` | `click` → `start()`/`stop()` | none (poll) | the run list refreshes every `POLL_MS` | bound, exempt by `SCRIPT_TOGGLES` |
| /runs/{id} | `button[data-action=stop]`, `[data-action=resume]` | `openConfirm` → `applyAction` | POST `/api/runs/<id>/control` | the run's state word and the live region change | bound |

**Paired plants, all on copies.** The census catches the two shapes it was built
for and does **not** catch the two shapes `F21` belongs to:

| Plant | Census (`tests.test_web_controls`) | The row that does catch it |
| --- | --- | --- |
| a `<span class="inert-control">` appended to the served `/providers` body | **red**, 4 rows (count `32 != 31`, the span scan, two of the module's own plants) | — |
| a `<button class="action" data-action="use">` with no `data-route`, inside every `/launch` step legend | **red**, naming it: `names no route` | — |
| **wrong entity**: every step's picker renders `codex` selected while the datalist, reading time, `data-agent` and Refresh stay the step's agent | **GREEN — `Ran 19`, `OK`** | `tests.test_web_launch` `FAILED (failures=1)`: `misdirected → ['implement','plan','review','validate']` |
| **handler lost, attributes intact**: every provider/model button loses `class="action"` | **GREEN — `Ran 19`, `OK`**; `test_web_provider_verbs` 18 `OK` | `tests.test_web_providers` `FAILED (failures=1)` (`KeyAreaTests`) |
| **handler lost, attributes intact, `/ollama` only** | **GREEN — `Ran 19`, `OK`** | **none**: `test_web_limbs` 14, `test_web_pages` 39, `test_web_providers` 34, `test_web_usage` 63, `test_web_routes` 34 all `OK` |

So: **the census does not catch a control acting on the wrong entity, and this
attempt did not make it able to.** What changed is that a *separate* row
(`CatalogueTests`) now does, driven by a seam (`step_agents`) that production
never passes — the served page is self-consistent only because the picker's
default *is* the first agent. `R-OG-22.4`'s Check ("fails when a control is added
without a handler, a route or a reason") is implemented as an attribute check;
`data-route` is not the operand the script reads, and `class="action"` — the
actual binding — is checked by no census row.

## Figures re-measured

One process per module, from the repository root:
`python3 -m unittest tests.<module> < /dev/null`. The note's table has 45 rows; all
45 were re-run and compared mechanically. **No row differs — number or verdict
word.** Total of the 45 rows: **1123**.

| `test_acpgen_hub_uniqueness` 29 | `test_acpgen_snapshot` 24 | `test_carrier_figures` 45 | `test_design_asbuilt` 36 | `test_design_checklist` 52 |
| `test_orchestration_choices` 33 | `test_orchestration_component_version` 20 | `test_orchestration_delivery` 11 | `test_orchestration_delivery_stale` 2 | `test_orchestration_dev_force` 4 |
| `test_orchestration_heartbeat` 5 | `test_orchestration_increments` 4 | `test_orchestration_lessons` 3 | `test_orchestration_module_manifest` 7 | `test_orchestration_monitor_follow` 8 |
| `test_orchestration_monitoring_gui` 6 | `test_orchestration_no_stdin` 7 | `test_orchestration_phase` 32 | `test_orchestration_phase_migration` 20 | `test_orchestration_plan_file` 4 |
| `test_orchestration_questions` 45 | `test_orchestration_redaction` 42 | `test_orchestration_state` 17 | `test_orchestration_task_branch` 34 | `test_orchestration_transcripts` 63 |
| `test_release_docs` 24 | `test_spec_authority` 6 | `test_spec_blob_pin` 23 | `test_spec_truthup` 44 | `test_v250_floor` 3 |
| `test_web_choices` 7 | `test_web_controls` 19 | `test_web_hygiene` 48 | `test_web_launch` 55 | `test_web_limbs` 14 |
| `test_web_pages` 39 | `test_web_profiles` 24 | `test_web_provider_verbs` 18 | `test_web_providers` 34 | `test_web_read_api` 45 |
| `test_web_reader` 26 | `test_web_routes` 34 | `test_web_themes` 12 | `test_web_transcript` 32 | `test_web_usage` 63 |

| Figure | The note states | Measured | Module / command | Verdict |
| --- | --- | --- | --- | --- |
| the 45 census rows | 45 numbers, each `OK` | 45 numbers, each `OK` (1123 total) | one process per module | **match** |
| the five module deltas | +4, +8, +5, +5, +2 | 55−51, 63−55, 45−40, 36−31, 34−32 = **+24** | the same runs against the validation's §6 | **match** |
| whole discovery (census, never a verdict) | `Ran 2139`, `FAILED (failures=58, errors=1, skipped=4)`, 242.8 s | `Ran 2139`, `FAILED (failures=58, errors=1, skipped=4)`, **265.7 s** | `python3 -m unittest discover -s tests < /dev/null` | **match** (duration is a sample) |
| discovery delta over the validation | +24 rows, same red profile | 2139 − 2115 = 24; `58/1/4` both | as above | **match** |
| the gate interpreter's floor | `Ran 1959`, `OK (skipped=6)`; `SUITE_FLOOR` 1959 | `tests/support/contracts.py:83` = 1959; `test_v250_floor` 3 `OK` | `python3 -m unittest tests.test_v250_floor` | **unverifiable here** — Not Tested |
| the carriers' anchors | note 31, release 10, `CHANGELOG` 18, register 17 | 31 / 10 / 18 / 17 | the suite's own pattern per document | **match** |
| the authority's pin | `2bdbf77`, `9e9abeb0…190116`, 4993 lines, identical on disk | identical | `git show … \| sha256sum`, `wc -l` | **match** |
| the stylesheet | 0 `nowrap`, 0 `ellipsis`, 1 `overflow-x` (`main`), 4 `overflow-wrap: anywhere` | 0 / 0 / 1 / 4 | `grep -c` on `app.css` | **match** |
| the served `/launch` | five Refresh buttons, five datalists, one `<details>` with no `open`, `#launch-branch` present | 46 controls, 5+5, `<details>` 1, `open` 0, `#launch-branch` present | `curl :8099/launch` on a seeded root | **match**; every step's button now names its own agent |
| the census table's own regeneration | "every counted row below is regenerated by a row of its own" | plant `test_web_usage \| 63 OK` → `64 OK` reddens `CensusTableFigureTests` (`63 != 64`) | `python3 -m unittest tests.test_carrier_figures` | **match** |

No test is cited by the note under a name that does not exist: the three modules
it adds are on disk at the counts stated, and the 45-row table covers 45 of the
tree's **73** modules — exactly the "28 it does not name" the note declares.

## Regressions

- **No verdict regression.** The same 42 modules of the note's table that exist at
  base are `OK` at base and `OK` at head (joined readings: no module differs).
  Three modules did not exist at base (`test_orchestration_task_branch`,
  `test_web_controls`, `test_web_provider_verbs`) and are green.
- **No row deleted without a renamed successor.** Row counts rose in ten modules
  and fell in none. Five test names disappeared since base, each with an explicit
  successor and each flip declared in the plan:
  `test_a_french_fixture_renders_ascii_and_keeps_its_marker` →
  `…renders_utf8_and_keeps_its_marker` (`W1c`, `S1-54`);
  `test_a_wide_table_and_a_pre_scroll_inside_main` →
  `test_the_table_scrolls_inside_main_and_a_pre_wraps` (`RD-469`);
  `test_a_reading_with_no_value_writes_no_byte` →
  `…writes_no_reading_and_stamps_the_read`;
  `test_the_argv_is_the_provider_status_command_itself` →
  `test_the_argv_is_the_resolved_executable_and_the_status_command`;
  `test_an_unconfirmed_usage_probe_is_declined_and_spawns_nothing` →
  `test_an_unconfirmed_usage_read_is_admitted_and_spawns_once` (`S1-50`).
- **No assertion weakened** in the two renames read in full: the usage-admission
  row still asserts `ok`, exactly one child and the sidecar's owner-only mode; the
  no-value row still asserts the reading file is absent and adds the stamp's key
  set.
- `test_web_security` reddens 8 rows on this host **identically at base and at
  head** (measured in a clean clone: `Ran 55`, `FAILED (failures=8)`), so the
  mutating-route guards are host-limited, not regressed.

## Not Tested

- **No JS engine, no browser.** `retargetCatalogue`, `fillCatalogue`,
  `primeUsage`, `openConfirm`/`applyAction`, `applyToAll`, `updateRoleCount` were
  verified by reading `app.js` and by the rows that scan its source; no click was
  executed. `R-OG-22.2`'s "with the service stopped every click shows one
  sanitised sentence" is verified on the service side and on the script text,
  never by driving a click (`RS-484`).
- **Rendering at 320 / 768 / 1280 px** (`R-OG-22.3`'s rendering limb, `RD-468`,
  `RS-390`): not measured. Only the stylesheet declarations were scanned.
- **The gate interpreter's verdict and its floor** (Windows/NTFS): not available
  in this session. `Ran 1959` and `SUITE_FLOOR = 1959` are taken from the tree,
  not measured (`RS-409`, `RD-495`).
- **No Oracle driver, no live store, no live provider CLI.** The seven-row usage
  table's "which form works" is re-read, not re-measured; no provider CLI was
  executed (nor should one be: `RS-384`).
- **The 59 red rows of the discovery** are the nine host-limited families. One
  family was confirmed at base and at head (`test_web_security`, 8 rows); all 59
  were not re-classified.
- **Security review** (`R-OG-8.7`, credentials, `R-OG-17.2`) belongs to the ITSO;
  only the absence of a `type="password"` field and of key characters on the four
  served pages fetched was re-read.

---

# ITSO contribution — fourth attempt, head `09037c0`

Phase **dev**. `git rev-parse HEAD` → `09037c035ec831528b925e460bfa3df103de6e88`,
`git status --porcelain` empty on entry and on exit. Fix under review
`git diff 5459f11..HEAD` → 18 files, of which 3 are `orchestration/`, 5 `tests/`,
8 `docs/`, and **no byte under `spec/` or `old_spec/`**. Release
`git diff --stat c9d96be..HEAD` → 63 files, +11024/−616. Host of every reading:
Linux over 9p, `python3` 3.14.10, `sqlite3` 3.54.1. Nothing in the worktree was
created, modified or deleted, and no state-changing git command was run.

## Verdict

**Withheld — withhold with reservations.** In `dev` this blocks no step and no
delivery (`agents/team_lead.md` rule 10; `agents/itso.md` §3 last paragraph), so it
is recorded as reservations with owners and reopen conditions, at the severity and
with the evidence they would carry in `prod`. Nothing in the *fix commit itself*
is the reason: `09037c0` introduces no new spawn, no new subprocess, no new file
write, no new argv, no new environment, no new route, no new reply field and no
new unescaped interpolation. The verdict is withheld for six reasons, one of which
is new and outside the diff:

1. **A Critical advisory pair is in scope at the exact artefact in this tree** and
   is fixed by no byte in the tree: `pip` 26.2.1 vendors `certifi` **2026.6.17**
   (`.venv/Lib/site-packages/pip/_vendor/vendor.txt`), which is inside
   `>= 2019.03.09, < 2026.10.18` of `GHSA-6q48-6c7w-9gw2` / `CVE-2026-144304`
   (Critical) and inside `pip < 26.2.2` of `CVE-2026-133949` (PSF, `CWE-295`). The
   compromised root the advisory names is present in the shipped bundle:
   `pip/_vendor/certifi/cacert.pem:2037-2039` = `emSign ECC Root CA - G3`.
   **Neither identifier appears in the tree's own consultation record**
   (`docs/dependency-advisories.md` §0–§8, passes of 2026-12-05/06/07) although
   both were published 2026-11-20 and 2026-10-20.
2. The two Medium reservations of the third attempt are **unchanged, not closed**:
   `_spawnable`'s writability limb returns `True` for every regular file where
   `os.name == "nt"` (`bridge.py:1472-1473`), and the resolver names an absolute
   path and then execs **by path** (`bridge.py:1480-1491` → `:1530-1544`,
   `:1136-1152`, `delivery.py:332-345`, `sandbox.py:167-175`).
3. The sidecar write primitive is **unchanged**: `write_json_owner_only` still
   writes through a fixed `.tmp` name without `O_EXCL`/`O_NOFOLLOW`
   (`bridge.py:1225-1233`), and its `chmod` is inert on the 9p mount the default
   root lives on.
4. One Medium with **no published fix** is in scope and cannot be closed by a
   version bump: `CVE-2026-145817`, setuptools through 84.2.1, installed 84.2.1.
   It is held non-exploitable with evidence (below), which is the burden a Medium
   carries — but it stays visible.
5. **§1's source set is still incomplete**: the CISA KEV catalog was refused at
   both official endpoints this session. An unconsulted source is **not** a clean
   source, so no "no KEV entry in scope" claim is made.
6. The **privacy residue** of the third attempt stands: the second attempt's
   contributions carrier still names the operator's username in a home path.

Two things the tree asserts are **confirmed** independently and are not
reservations: the **authority blob pin** is exactly what the pin module names —
`git show 2bdbf77:old_spec/acpgen_and_monitor.spec | sha256sum` →
`9e9abeb0293596afdc914b4c06a7671f1161342d77f1babf4658deba33190116`, `… | wc -l` →
`4993`, on-disk at HEAD identical, and `pins.verdict()` → `pinned`; and **no
commit after `2bdbf77` wrote under `spec/` or `old_spec/`**
(`git log --oneline 2bdbf77..HEAD -- spec/ old_spec/` → empty). So the pin is
**not** re-voided, and **the ITSO verdict is owed at that blob** — this
contribution *is* that verdict, and it is withheld. `RS-466` therefore stays open
with the same measurement and the same conclusion.

## The vulnerability consultation

Session window **2026-12-09T17:45:25Z → 17:51:01Z**, UTC. Each source's band is
stated, as the third attempt's record did.

| Source | URL / feed | Query or scope | Consulted at | Result |
| --- | --- | --- | --- | --- |
| NVD / CVE | `https://nvd.nist.gov/vuln/detail/CVE-2025-71176` | per-CVE page for the one identifier of the closure that names a locked distribution | 17:47Z | readable: **6.8 MEDIUM**, `CVSS:3.1/AV:L/AC:L/PR:N/UI:N/S:C/C:L/I:L/A:L`, affected `0 <= 9.0.2` → locked `pytest 9.2.0` **not affected** |
| NVD / CVE (API) | `https://services.nvd.nist.gov/rest/json/cves/2.0?keywordSearch=pygments` | API 2.0 keyword channel | 17:45Z | **refused** ("does not allow automated access") — **gap** |
| NVD / CVE (per-CVE) | `…/CVE-2026-133949`, `…/CVE-2026-145817`, `…/CVE-2018-20225` | first-party severity for the in-scope identifiers | 17:48Z–17:49Z | body returned with **no readable record fields** — **partial gap**; severity taken from the GitHub-reviewed record and labelled as such |
| OSV | `https://osv.dev/list?ecosystem=PyPI&q=<distribution>` ×13, and `https://api.osv.dev/v1/vulns/<id>` ×41 | every direct and transitive distribution of both locks, at the locked version | 17:45:25Z–17:49Z | per-package table below |
| GitHub Advisory Database | `https://github.com/advisories?query=setuptools`, `…/GHSA-6q48-6c7w-9gw2` | the front page and the one Critical record | 17:47Z–17:50Z | **reachable this session**: setuptools "20 advisories", first row `Setuptools through 84.2.1 … Moderate Unreviewed`; the certifi record reads "Critical severity, GitHub Reviewed, `>= 2019.03.09, < 2026.10.18`, patched `2026.10.18`" |
| CISA KEV | `https://www.cisa.gov/…/known_exploited_vulnerabilities.json`, `https://www.cisa.gov/known-exploited-vulnerabilities-catalog` | catalog membership for every in-scope identifier | 17:47Z | **refused at both official endpoints** — **gap**, no membership claim (`IT-10`) |
| Vendor: Oracle | `https://www.oracle.com/security-alerts/` | CPU / Security Alerts for anything naming the `db` closure or `oracledb` | 17:48Z | read, no entry names `oracledb` 4.0.2 or its four transitives |
| Vendor: PSF / PyPA | the record behind `CVE-2026-133949`, `https://pypi.org/pypi/pip/json`, `…/setuptools/json`, `https://docs.python.org/3/library/shutil.html` | fix availability and the documented platform behaviour behind `IT-05` | 17:49Z–17:51Z | `pip` latest = **26.3** (so `26.2.2+` exists; the lock pins `26.2.1`); `setuptools` latest = **84.2.1** (no fix for `CVE-2026-145817`); `shutil.which` doc: on Windows the current directory *may* be prepended per `NeedCurrentDirectoryForExePathW` |
| EPSS | `https://api.first.org/data/v1/epss?cve=<id>` ×6 | per identifier, scores dated 2026-12-09 | 17:49Z | `CVE-2026-144304` `0.00350` (pct `0.306`), `CVE-2026-133949` `0.00581` (pct `0.494`), `CVE-2026-145817` `0.00212` (pct `0.121`), `CVE-2018-20225` `0.01780` (pct `0.792`), `CVE-2025-71176` `0.00154` (pct `0.046`) |

**A methodological finding this session produced.** The package-list channel of OSV
(`/list?q=pip`) does **not** return `CVE-2026-133949`: that record comes from
`cvelistV5` with no `affected` package stanza, so a sweep driven by package names
cannot see it. It was recovered from the tree's own earlier record and verified
first-party against `https://api.osv.dev/v1/vulns/CVE-2026-133949`. Consequence:
every "0 advisories for <distribution>" sentence in a package-sweep consultation is
a statement about **packaged** records only. That is the defect `R-A-63` below
pins.

## Dependency audit

Declared (`pyproject.toml:8-19`), locked (`requirements.lock`,
`requirements-db.lock`), installed (measured from `.venv/Lib/site-packages`).

| Distribution | Declared | Locked | Installed | Drift / applicability at the locked version |
| --- | --- | --- | --- | --- |
| `ruamel.yaml` | `>=0.18,<0.20` | `0.19.1` | `0.19.1` | none; OSV: **0** records |
| `pytest` | `>=8,<10` (extra `test`) | `9.2.0` | `9.2.0` | `CVE-2025-71176` fixed `9.0.3` → **not affected** |
| `pluggy` / `iniconfig` / `packaging` / `Pygments` / `colorama` | transitive | `1.7.0` / `2.3.1` / `26.4` / `2.21.0` / `0.4.6` | identical | Pygments: 10 records, highest fixed `2.20.0` (`CVE-2026-4539`, LOW) → `2.21.0` **not affected**; the others **0**; colorama's hit is the different distribution `colorama-py` |
| `pip` | not declared; pinned because it is in the measured environment | `26.2.1` | `26.2.1` | **in scope: `CVE-2026-133949`** (`pip < 26.2.2`); the six GHSA/PYSEC pip records (`fixed` ≤ `26.2.0`) are **not** applicable |
| **`certifi`** (vendored inside `pip`) | **nowhere** | **not pinned, not listed** | `2026.6.17` | **drift + in scope: `CVE-2026-144304` / `GHSA-6q48-6c7w-9gw2`, Critical**, affected `< 2026.10.18`; `emSign ECC Root CA - G3` present at `cacert.pem:2037-2039` |
| `setuptools` | `>=84.1.0` (build-system) | **absent** | `84.2.1` | **drift: build tool unpinned** (`IT-13`); `CVE-2026-145817` "through 84.2.1", no fix → in range |
| `oracledb` | `>=3,<5` (extra `db`) | `4.0.2` | **not installed** | OSV: **0** records; **evidence gap** — the `db` closure is pinned and hashed but unmeasured on this host |
| `cryptography` / `cffi` / `pycparser` / `typing_extensions` | transitive of `oracledb` | `51.0.1` / `2.1.1` / `3.12` / `4.16.0` | not installed | cryptography: 16 records, **every** `fixed` ≤ `50.0.0` → `51.0.1` **not affected**; cffi's hits are `curl-cffi`; pycparser and `typing_extensions`: **0** |
| CPython | `>=3.11` | — | 3.14.10 this session; the tree's record says 3.14.7 | drift between the record's host and the measure — informational |

Hash integrity is real: `grep -c -- "--hash=sha256:"` → **9** and **5**; no
shipped module imports `pip`, `ssl`, or names an `https://` endpoint, so the
runtime exposure of the certifi finding is **install-time only**. The documented
install path is the hash-gated one (`requirements.txt`), which is the mitigation
the `CVE-2026-133949` record itself names; the **un**mitigated path is a
resolve-from-index install where no hash binds the wheel.

## What I verified sound

1. **One resolver for the four children it claims** — `spawnable_executable` is
   the only source of an executable at the listing child, the usage probe, the
   delivery `git` and the sandbox `git`; unresolved names are refused **before**
   any spawn (measured: `/usr/bin/git` and `''`).
2. **`git`'s closed environment drops a secret** — `git_environment` is the
   allowlist plus `GIT_TERMINAL_PROMPT=0`; an injected `AWS_SECRET_ACCESS_KEY` is
   not in the child's environment; `stdin=DEVNULL` makes a would-be prompt fail
   rather than hang.
3. **`S1-50`'s credential-free read** — unconfirmed requests are admitted for
   `usage` only and forcibly drop the interface source, so the credentialed path
   is unreachable without a click; the only file source is a closed set of seven
   `<HOME>/…/usage.json` paths; the route is `POST`-only; the read is throttled to
   one per provider per window.
4. **`R-A-62`'s outcomes and the byte that is not written** — seven constants;
   five of them route to `_kept_catalogue`, which returns the stored catalogue
   unchanged but for `reason`/`exit_status` and writes **no** byte. `F23`'s split
   is real: the timeout branch and the spawn failure are separate `except`
   clauses with their own sentences.
5. **The catalogue kind is a closed set at three layers** — the store's path
   constructor, the web projection and the action, behind a one-segment route
   placeholder. Measured: a traversal kind raises `ValueError` at the store and
   answers `None` at the bridge.
6. **The branch name from user input cannot reach `git` as an operand** — the
   refusable-name predicate runs before any child, then
   `git check-ref-format --branch`; the name is a separate argv element and a
   leading dash is refused. Measured across five shapes.
7. **The CSRF / rebinding posture of the mutating routes** — loopback bind only,
   `Host` equal to the bound authority, `Origin` matched for every non-`GET`
   method with an absent `Origin` refused on `POST`, both checks before routing;
   no cookies and no ambient credentials ride.
8. **Escaping of every provider and agent string, including this attempt's new
   attributes** — one escaper, applied to `data-agent`, the per-step option set,
   `data-name`, `data-route` and the pre-existing provider controls; the CSP is
   set on every answer with `form-action 'none'` and no inline script.
9. **`S1-54`'s masking keeps the dangerous half and loses only the ASCII fold** —
   the bidi override, a C1 control and a zero-width joiner are masked; an accent
   survives.
10. **This attempt's own script surface writes no markup** — `retargetCatalogue`
    uses `setAttribute` only; the catalogue `POST` and `GET` both encode their
    operand; no fetch reads `data-route`.
11. **No secret, token, private key or credential in either diff or in the new
    carriers** — the pattern sweep over the fix commit is empty, and its hits over
    the release range are the *prose* of earlier scans. The new carriers and the
    note's tables carry no username and no home directory.
12. **The new tests touch nothing outside their own temporary directories** —
    every write in the fix's test diff is under `tempfile.TemporaryDirectory()`,
    and the stub executable is written and resolved, never executed.

## Reservations

`IT-01`…`IT-07` are the third attempt's, re-measured at `09037c0` and unchanged
(the review step records them as `RS-469`…`RS-475`). `IT-08`…`IT-13` are new.

| id | Reservation | Severity | Owner | Reopen condition |
| --- | --- | --- | --- | --- |
| IT-01 | `_spawnable`'s writability limb returns `True` for every regular file where `os.name == "nt"`, so the resolver's permission guard is inert on the platform the console ships on | **Medium** | developer | the next release, or the first non-Windows deployment |
| IT-02 | The resolver names an absolute path and execs **by path**: a stat-then-exec window remains and no `st_dev`/`st_ino` is re-checked after spawn; `executable_path` also always searches `~/.local/bin`, `/usr/local/bin`, `/opt/homebrew/bin` | **Medium** | developer + operator | any change to `executable_path`'s directory list |
| IT-03 | `write_json_owner_only` writes through a fixed `<name>.json.tmp` without `O_EXCL`/`O_NOFOLLOW` and then replaces the target, so a pre-planted symlink is followed; its `chmod` is swallowed and inert on the 9p mount the default root lives on | **Medium** | developer | the next release |
| IT-04 | A child's whole stdout is buffered with no byte cap, and no cap bounds the number or length of catalogue `models` before they are written | Low | developer | the next release |
| IT-05 | Four spawn seams stay outside the resolver (`shutil.which` for the client probes and `powershell`, literal `["ps","-W"]` and `["taskkill", …]`), and on Windows `shutil.which` may prepend the **current directory** — the very seam `F16` closed for the other tiers | Low | developer + architect | the next release; any Windows deployment of the agent child |
| IT-06 | The sandbox `git` seam passes a minimal environment and no `GIT_TERMINAL_PROMPT`, so it diverges from the delivery seam; both inherit `HOME`, so `~/.gitconfig` credential helpers and `core.sshCommand` still execute a program — the environment is closed, the **configuration is trusted input** | Low | developer | any new `git` child |
| IT-07 | The second attempt's contributions carrier carries the operator's username in an absolute home path; one other carrier is covered by `RS-458` only | Low (privacy) | documentalist | the next carrier pass |
| **IT-08** | **`CVE-2026-144304` / `GHSA-6q48-6c7w-9gw2` (Critical) and `CVE-2026-133949` are in scope at the exact artefact in this tree**: `pip 26.2.1` vendors `certifi 2026.6.17`, inside `< 2026.10.18`, and the bundle carries the named root. Mitigated on the documented `--require-hashes` path and nil at runtime, **not** mitigated on a resolve-from-index install. Remediation: move the lock to `pip >= 26.2.2` and re-hash. **Neither identifier is in the tree's consultation record** though both were published before its passes | **Critical** | developer (lock) + itso (verdict) | the lock moves; and immediately in `prod` |
| **IT-09** | `CVE-2026-145817` — setuptools **through 84.2.1**, no fixed version published, installed **84.2.1**. Held **non-exploitable with evidence**: no `MANIFEST.in`/`setup.cfg`/`setup.py`, no `exclude` declaration in `pyproject.toml`, **0** non-ASCII tracked paths and **0** combining-mark paths, and no publish path in the tree. The exploit needs an author exclusion pattern *and* an NFD-named path — this tree has neither | **Medium** | developer | a published fix version; or the first artifact published from this tree |
| **IT-10** | **The consultation gap is unchanged**: the CISA KEV catalog was refused at both official endpoints this session; §1 forbids reading that as clean. The consequence is bounded — every other in-scope identifier is fixed below its locked version or demonstrated non-exploitable — but membership for the three identifiers is **not** excluded, and a KEV entry would escalate immediately under §3 | **Medium** (evidence gap) | itso + operator | any review where a KEV endpoint answers, or a first-party KEV export is supplied |
| **IT-11** | The unconfirmed `usage` read can spawn up to seven CLI children per window, and its throttle stamp is written **after** the reading, so two concurrent loads both spawn; a burst of `/providers` loads is a bounded but real fan-out | Low | developer | the next release that touches the probe |
| **IT-12** | `retargetCatalogue` composes `data-route` without `encodeURIComponent` while the sibling `GET` and the `POST` both encode; inert today because no fetch reads `data-route` and the server re-validates the kind | Low (hygiene) | developer | a fetch ever reads `data-route` |
| **IT-13** | Drift: the build requirement `setuptools>=84.1.0` is pinned in **no** lock while the resolved tool is installed, so the build tool's exact identity is un-evidenced — and it is the tool `IT-09` concerns | Low | developer | the next lock regeneration |

## Normative wording for the `spec_specialist`

Four rules, one per blocking-class finding, in the authority's own voice. Minting
them adds to the clause set of the authority, so **folding them in moves the blob
and voids this verdict** (`AGENTS.md`, "Standing blob-pin rule"): the pin must be
re-measured, `tests/test_spec_blob_pin.py` re-pinned, and the ITSO verdict
re-issued at the **new** blob.

- **`R-A-63` — the audited closure includes what a distribution vendors, and the
  consultation's completeness is stated in its own terms.**
  *"The dependency audit SHALL enumerate, in addition to the distributions of
  every lock file, (a) each distribution that a locked distribution vendors inside
  its own tree, with the version its vendoring record names, and (b) the
  certificates and trust anchors a tool in the closure carries, and it SHALL
  state, for each source consulted, which identifiers that source's channel is
  structurally unable to return. A consultation whose channel is a package-name
  search SHALL NOT be reported as having answered for a distribution that appears
  in no record's affected stanza."*
  *Check:* a row per vendored distribution and per trust anchor with the file and
  line of the version record; a sentence naming the structural blind spot; and a
  planted record that a package sweep cannot return, which the row that claims
  completeness must name.
- **`R-A-64` — an advisory naming a locked version is disposed of at the landing
  that reads it, and an unreachable source is recorded as an escalation, not as a
  pass.**
  *"A review SHALL dispose of every advisory whose affected range contains a
  version this tree locks or installs, by resolution, by evidence of
  non-exploitability, or by a time-bound risk acceptance naming the owner — and
  SHALL record the disposition beside the identifier. Where a mandated source
  cannot be reached, the review SHALL NOT state or imply that the source carries
  no entry for any identifier, and in phase `prod` the verdict SHALL be withheld
  until the source answers."*
  *Check:* for each identifier, a row naming its affected range, the locked or
  installed version, the disposition token and the evidence; and a row per
  unreachable source that names it `unreachable` and forbids the phrase "no KEV
  entry" — a planted `unreachable` row with a "no entry" sentence beside it must
  be rejected by the carrier's own scan.
- **`R-A-65` — a child runs the file that was checked, on both platforms.**
  *"A child the console spawns SHALL execute the file whose identity was verified,
  and that verification SHALL be effective on the platform the build ships on: on
  POSIX by comparing the `st_dev` and `st_ino` of the resolved file against the
  file actually started, or by starting it from a verified descriptor; on `nt` by
  an ACL or ownership check that is not a no-op. A check that returns the same
  verdict for every file on the shipping platform SHALL be removed or replaced,
  and SHALL NOT be described as a permission guard."*
  *Check:* a row that resolves a writable-by-others file and observes the refusal
  **on the platform the record names as the shipping host**, a row that swaps the
  file between the check and the spawn and observes the refusal (POSIX), and a row
  that fails when the `nt` limb is replaced by `return True` — the plant must
  redden.
- **`R-A-66` — a sidecar is written exclusively, and an owner-only claim is not
  made where the filesystem cannot carry it.**
  *"A sidecar write SHALL create its temporary file exclusively and without
  following a symbolic link (`O_EXCL` and `O_NOFOLLOW`, or a unique name from the
  platform's temporary-file API), SHALL replace the target only from that file,
  and SHALL fail closed when the containing directory's mode is group- or
  other-accessible after the mode is applied. A surface SHALL NOT describe a file
  as owner-only on a filesystem that does not enforce the mode it sets."*
  *Check:* a plant at `<name>.json.tmp` that is a symbolic link to a file outside
  the directory, which the write must refuse and leave untouched; a directory
  whose mode cannot be narrowed, which must produce the refusal rather than a
  silent write; and the sentence that describes the file's protection must name
  the enforcing condition.

**Nothing above is an approval.** `RS-466` is unchanged in substance: the verdict
owed at `2bdbf77` (`9e9abeb0…190116`, 4993 lines) is *this* verdict, and it is
withheld with the thirteen reservations above.
