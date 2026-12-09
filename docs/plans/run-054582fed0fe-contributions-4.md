# Contributions to run `054582fed0fe`, validate step

Run `054582fed0fe`, release `v2.6.0`, branch `task/orchestrator-gui-v2.6.0`, head
`5459f11`, phase `dev`. Two generic subagents were dispatched by the `validate`
step, each given its role id, its scope and its exact profile path in this
worktree, and each instructed to read `AGENTS.md` and that profile before acting.
Both were read-only: neither wrote a file and neither changed git state. Their
text is reproduced as delivered; the validate step's own reconciliation is
[`run-054582fed0fe-validate.md`](run-054582fed0fe-validate.md), and the rows it
opened are `RD-540`…`RD-545`, `RS-482`…`RS-488` of
[`../tasks/run-054582fed0fe-decisions.md`](../tasks/run-054582fed0fe-decisions.md).

## tester

Run `054582fed0fe`, branch `task/orchestrator-gui-v2.6.0`, HEAD `5459f11`
(`5459f111c4ac92a6570c234d190ff0f5742f4e2d`), phase `dev`. Host: Linux
6.18.33.2-microsoft-standard-WSL2 over 9p, CPython 3.14.10, sqlite3 3.54.1, no
`pytest`, no Oracle driver. Every command below was run in this session; every
suite row ran read-only in the worktree as `cd /mnt/c/DEV/AcpGenerator &&
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tests.<module> < /dev/null`, and
`git status --porcelain` is empty (`0` lines) before and after, HEAD unmoved.
Plants ran in `git archive HEAD` copies outside the worktree (`/var/tmp/…`,
removed afterwards); the fixture wrote only its ignored `build/tmp/console-fixtures`
tree.

| Clause | Status | Evidence (command → output) | Gap |
| --- | --- | --- | --- |
| **R-OG-22.1** (W2) controls act or are disabled with reason | **met with a gap** | `tests.test_web_controls` → `Ran 19 tests … OK`; `tests.test_web_provider_verbs` → `Ran 18 tests … OK`; `tests.test_web_pages` → `Ran 39 tests … OK`; served `/launch` census measured from the live fixture: `button 8, select 18, input(non-hidden) 19, summary 1, a[data-action] 0, inert-control 0` = 46, exactly `EXPECTED["/launch"]`; `data-name` values on that page = `['vibe']` only. Census has teeth both ways: a **shipped** dead button (`server.py:920` + `<button>Do nothing</button>`) → `Ran 19 tests … FAILED (failures=3)`; a bound-but-mis-targeted Refresh (below) → stays green | **defect (a) confirmed**: the five "Refresh models" buttons act on the console's **first** agent, not the step's chosen one, and the census cannot see it. No click is executed anywhere (no JS engine on this host), so the clause's "clicked against a stub service … changes the page as expected" half is asserted on the service, never on the page |
| **R-OG-22.2** (W2) a failed action shows its outcome | **met with a gap** | `tests.test_web_provider_verbs.RefusalTests.test_a_request_with_no_store_answers_one_sanitised_sentence` (one line, no path) and `…test_the_script_never_returns_silently_on_a_missing_dialog` (`app.js` `if (!dialog) {` branch announces); `tests.test_web_usage.DisabledControlTests` rows (`Ran 55 … OK`) assert 21 action buttons reported `disabled` with `server.REFUSAL_NO_SERVICE` in the served body, and `app.js:380-423`, `:466-499`, `:355` all end in `announce([...])` / `text(slot, …)` | The check's own sentence — "with the service unreachable **every click** shows a visible message" — is verified by reading the script, not by driving a click. Not observable on this host |
| **R-OG-17.1** (W4) gauges fed by the CLI status, on each load | **met with a gap** | `tests.test_web_usage` → `Ran 55 tests … OK`: `AutomaticReadTests` (`two_loads_inside_the_interval_spawn_once_per_provider`, `two_loads_apart_spawn_twice`, `a_failing_cli_is_throttled_too`, `the_credentialed_source_makes_no_call_without_a_click`, `a_confirmed_click_is_not_throttled`, `the_two_automatic_sources_are_the_two_the_clause_names`), `SourceOrderTests`, `DeadlineBandTests`, `ProbeEnvironmentTests`, `ProtocolTests.test_an_unconfirmed_usage_read_is_admitted_and_spawns_once`. Measured sequencing with a stub child: `first render: <meter count = 0`; `load-time read: code = ok spawned = True windows = 4`; `second render: <meter count = 3`, `carries a percentage: True` | Two Check limbs are not measured: (i) "a stub CLI status report **renders its percentages and reset dates after a page load** with no click" — the two halves exist (service read from a stub; render from a stored sidecar) but nothing joins them, and by inspection the first load only rewrites the note (`app.js:466-499` writes `Read at … from …`), so the numbers reach the page on the **next** load; (ii) "**no timer fires**" has no row at all (the only `setInterval` assertion is `test_web_hygiene.py:352`, about `announce`). `test_web_usage.PageLoadTests` proves a *render* spawns nothing, not that no timer exists |
| **R-OG-21.1** (W8) a task branch before the first step | **met with a gap** | `tests.test_orchestration_task_branch` → `Ran 32 tests … OK`: `BranchCreationTests.test_a_release_request_creates_its_own_branch_from_the_default_tip`, `…an_explicit_name_replaces_the_derived_one`, `…a_taken_name_gains_the_run_id_and_no_branch_moves`, `…a_request_with_no_words_still_gets_a_name`, `…the_clause_s_own_child_runs_before_the_fetch_and_the_creation`; `LaunchFieldTests.test_the_launch_page_carries_a_labelled_branch_field`, `…the_field_s_value_reaches_the_service_request`. Row has teeth: `checkout -b branch base` → `"HEAD"` reddens it (`FAILED (failures=1)`) | **The wiring is unmeasured.** Neutering `orchestration/__main__.py:627` `begin_task_branch` with `return None` — the console then *never* creates the branch — leaves `test_orchestration_task_branch` + `test_orchestration_phase` + `test_web_launch` green (`Ran 115 tests … OK`), and 20 further `orchestration_*` modules green. No test calls `begin_task_branch` (grep: only `__main__.py:909` and `:936`), and **no test does `git init`**, so "a launch on a stub repository" is a stub *git object*, never a launcher |
| **R-OG-21.2** (W8) three refusals, one `Error: ` line, no run, no branch | **met** | `RefusalTests.test_a_dirty_tree_refuses_before_any_fetch`, `…another_run_on_the_checkout_refuses`, `…two_creations_on_one_checkout_admit_one`, `…an_unreachable_origin_refuses_and_creates_no_branch`, `…every_refusal_names_no_path`; window limb: `LaunchFieldTests.test_the_window_shows_the_sentence_the_command_line_prints` (`status 400`, body `error` == `bridge.REFUSAL_BRANCH`) and `…the_same_sentence_is_what_the_service_answers`. Plant: dirty-tree refusal removed (`delivery.py:239`) → `Ran 32 tests … FAILED (failures=2, errors=1)` | The window limb is asserted through a mocked `orchestration.web.client.request` reply, not through a real service and a real child; the console's own `Error: ` line is not driven end to end |
| **R-OG-21.3** (W8) resume stays on the run's own branch | **met** | `RunBranchTests.test_a_resume_from_another_branch_is_refused_naming_both`, `…a_resume_on_its_own_branch_is_admitted`, `…a_run_written_before_the_column_is_not_refused_for_it`; `RunPageTests.test_the_page_shows_the_branch_of_a_run_that_began_on_one`, `…a_run_with_no_branch_reads_not_recorded` — all inside the same green `Ran 32 … OK` | None found on the behaviour; the "names both" assertion is satisfied by inspecting the sentence, and `check_run_branch` is reached from `__main__.py:645-650` by the same untested wiring as 21.1 |
| **R-OG-16.5** (W9) a stop request never stays pending | **met** | `tests.test_web_routes` → `Ran 34 tests … OK`: `StopNeverPendingTests.test_a_paused_run_whose_worker_is_gone_reads_stopped` (and the read writes nothing — sha256 of `state.sqlite3` unchanged), `…whose_worker_still_beats_reads_stop_requested`, `…a_stop_on_a_workerless_run_closes_it_in_the_same_request` (one audit row, `paused = 1`), `…the_page_shows_the_same_word_the_console_prints`. Plant: `if not worker_is_live(...)` → `if False` in `orchestration/views.py:245` → `FAILED (failures=1)`, `'stop requested' != 'stopped'` | The "closed `stopped` in the same request" row asserts the stored step status and the pause, not the derived word; the word is proved by the neighbouring row, i.e. by inference, not by one joined assertion. `worker_is_live`'s own predicate is not planted separately |
| **R-OG-12.8** (W9) seven cards always, Claude Code included | **met** | `DetectionTests.test_seven_cards_render_with_an_empty_path_and_no_installed_cli` (`body.count('class="card"') == 7`, `Providers (7)`, `Not installed`, `looked in`, no `<meter`), `…a_stub_only_under_local_bin_is_detected`, `…a_card_never_disappears_for_lack_of_a_cli`; `test_web_providers.py:179` asserts each absent card's `install` sentence. Plants: `PROVIDER_SLUGS` minus `anthropic` → `AssertionError: 6 != 7`; `~/.local/bin` removed from `detect_cli` → `'' != '…/.local/bin/claude'`. Both in `tests.test_web_routes` (`Ran 34`) | Minor: "how to install it" is asserted on the card dict (`views_json`), not in the served HTML; "keeps its usage area honest" rides on the `R-OG-17.3` rows |

### The three reported defects, independently confirmed or refuted

| Defect | Verdict | Measured evidence |
| --- | --- | --- |
| **(a)** the five "Refresh models" buttons carry `data-name="vibe"` and route `/api/catalogue/vibe/action` whatever the step | **Confirmed** | `server.render_launch_page("authority","verdict",service=None,root=None,roles=())` prints five identical buttons; the only per-step value is `data-step`: `… data-scope="catalogue" data-name="vibe" data-step="plan" … data-route="/api/catalogue/vibe/action">Refresh models`, and the same line for `plan-review`, `implement`, `review`, `validate`. Served `/launch` body: `data-name` values = `['vibe']`, `data-route` values = `['/api/catalogue/vibe/action', '/api/flows']`, while each step's `select` offers `vibe` **and** `codex` (`<option value="codex">codex</option>`). Cause: `orchestration/web/server.py:803` `kind = agents[0][0] if agents else ""` inside the per-step loop, used at `:831` and `:833`; the click then fetches from `pending.name` (`assets/app.js:380-383`) and fills **that step's** datalist (`:392 fillCatalogue(pending.step, …)`), so a step set to `codex` receives vibe's models and vibe's reading time. Planted proof that nothing guards it: hard-coding `data-name="claude"` / `data-route="/api/catalogue/claude/action"` at `server.py:831,833` → `tests.test_web_controls tests.test_web_launch` `Ran 70 tests … OK`. This violates `R-OG-20.5` (W5) and is the census blind spot of `R-OG-22.1`: `/api/catalogue/{id}/action` resolves whatever the `id`. Already registered as `F21`/`RS-477` |
| **(b)** a listing child that never answered is reported with `REFUSAL_LISTING_EMPTY`, the "answered no model" sentence | **Confirmed** | `orchestration/bridge.py:1573-1583`: `subprocess.TimeoutExpired` → `listing_reading` returns `LISTING_FAILED`, and the `else:` at `:1582` assigns `REFUSAL_LISTING_EMPTY`. Probe (stub child whose `communicate` raises `TimeoutExpired`, `kind="opencode"`, the only kind with a listing command — `AGENT_MODEL_COMMANDS = {"opencode": ("opencode", "models")}`): `listing_reading -> (None, None, 'read failed')`, then `agent_catalogue(...)` → `reason: The agent's listing command answered no model, so no catalogue was written and the last reading stands.`, `exit_status: None`, `models: []`, `== REFUSAL_LISTING_EMPTY : True`. The sentence is false for a child that never answered; `REFUSAL_LISTING_FAILED` exists but is reachable only through `LISTING_STATUS`. Already registered as `F23`/`RS-479` |
| **(c)** `docs/design/as-built/launch-surface.md` figures stay green when falsified | **Confirmed** | Three figures falsified in a copy (`744:def render_launch_page` → `7444:`, `833: f' data-route=` → `8888:`, `` `Ran 70 tests in 3.241s` `` → `` `Ran 700 tests in 32.41s` ``), then `tests.test_design_asbuilt tests.test_design_checklist tests.test_carrier_figures` → `Ran 123 tests in 0.399s … OK (skipped=2)` (pristine copy: same `Ran 123 … OK (skipped=2)`). Those are the **only** two modules that read `docs/design` (grep of `tests/`), and `test_carrier_figures` guards the release note, this note, the register and `CHANGELOG`, not the as-built pages. The page's own row is also substantively wrong: it records `data-name="<kind>"` as the observed shape where the measurement is `vibe` on all five. Already registered as `F17`/`F22`/`RS-478` |

### Not tested

- **No rendering and no click**: no browser, no JS engine on this host, so no page
  control was activated, no layout was observed, and `R-OG-22.3`'s viewport widths
  (320/768/1280 px) were out of scope. `R-OG-22.1`'s "clicked … changes the page as
  expected" and `R-OG-22.2`'s "every click shows a visible message" remain
  source-level only.
- **No discover-level census in this session**: I ran modules by name (19, 18, 55,
  32, 34, 34, 39, 123, 70 rows, all `OK`) and did not read `python3 -m unittest
  discover -s tests`; the release verdict at the gate interpreter stays owed, and
  the register's `Ran 2115 / 58 F + 1 E + 4 S` reading is not mine and is not
  re-asserted here.
- **A pre-existing host-dependent red**: `tests.test_orchestration_sandbox` →
  `FAILED (failures=3)` in a pristine `git archive HEAD` copy as well (`LC_CTYPE`
  in the child's environment, `['DISPLAY','WAYLAND_DISPLAY'] != ['DISPLAY']`), so
  it is ambient, not a regression of this head. I did not investigate it further.
- **W5 and W10 were not re-verified**, per the assignment; the Refresh defect and
  the as-built record are reported only as the three named defects.
- Not exercised: the real `AF_UNIX` write service end to end (`R-OG-16.2`, absent
  on this host), any credential-backed interface call (`R-OG-17.1` third source,
  by rule), a real `git` checkout (no test does `git init`), `R-OG-21.1`'s
  individual rows beyond the `checkout -b` base plant, and `R-OG-16.5`'s Stop path
  (the read path was planted, the mutation path was not).

### Reservations I would open

1. **`R-OG-21.1` wiring is unguarded** (new; first measurement of this class in
   this session). A console that never creates the task branch keeps 115 tests of
   three modules green. Until a row drives `start`/`create` through
   `begin_task_branch` (a real repository in a temporary copy, or a stubbed
   `create_task_branch` seam asserted from `__main__`), the clause's Check is
   satisfied by its parts and not by the whole. Suggested owner: developer; owner
   of the record: tester.
2. **`R-OG-17.1`, first-load rendering and "no timer fires"** (new). The joined
   limb (stub CLI report → percentages visible after one load with no click) and
   the timer limb have no row; the measured sequencing shows the numbers appear on
   the second render. Either a row joins them (a served-HTML plus script contract)
   or the Check states the two-load behaviour. Suggested owner: developer, with
   analyst confirmation of the reading of the Check.
3. **`R-OG-22.1`'s census is a binding census, not a targeting census** (extends
   `RS-477`). It cannot distinguish which entity a bound control names: a
   wrong-agent, hard-coded Refresh stays green. Any clause that says a control
   acts "as expected" needs the census to compare the control's operand with the
   page state it belongs to, or the finding returns at the next release.
4. **The as-built row misstates its own subject** (documentation, extends
   `RS-478`): `docs/design/as-built/launch-surface.md` records `data-name="<kind>"`
   where the build emits `vibe` five times. Fixing the code (F21) without
   re-measuring that row would leave a record that cannot be re-derived.
5. **Carriers**: the three figures above are unchecked by construction; if `W10`
   claims carrier figures are regenerable, the as-built pages are outside that
   claim and the claim should say so.

**Verdict for this step**: the acceptance checks of `R-OG-22.2`, `R-OG-21.2`,
`R-OG-21.3`, `R-OG-16.5` and `R-OG-12.8` are verified with the gaps listed;
`R-OG-22.1`, `R-OG-17.1` and `R-OG-21.1` are verified in part. I withhold a
testing approval of the interface until the five "Refresh models" buttons act on
their step's agent (defect (a)) and the two unguarded clauses above carry a row
that reddens. All three reported defects are confirmed as defects, not refuted;
per `AGENTS.md` ("nothing blocks in `dev`") they are recorded here and in the run
register, which already numbers them `RS-477`, `RS-479` and `RS-478`.

## documentalist

Run `054582fed0fe`, worktree `/mnt/c/DEV/AcpGenerator`, branch
`task/orchestrator-gui-v2.6.0`, HEAD `5459f111c4ac92a6570c234d190ff0f5742f4e2d`,
phase `dev`. Read-only: no file written, edited or committed;
`git status --porcelain` empty before and after every command. Judged against
`docs/plans/run-054582fed0fe-plan.md` §1 (lines 38–42), §2 (44–64), §5 `W10`
(line 126), §9 (165–184).

| Question | Finding | Evidence |
| --- | --- | --- |
| (1) Does the task note record every increment `W0`…`W10` with the clause it closes, and state how to try the changes and the known limitations? | **Partly.** 13 of 13 increments are tabulated, each with a Clause and a State cell (13 increment rows, plus 8 commit rows that also begin `\| \`W`). Known limitations: **14** bullets, `docs/tasks/orchestrator-gui-v2.6.0.md:276–324`. **No "how to try" path**: the note carries **0** runnable console invocations (`grep` for `python -m orchestration`/`--port`/`seed_orchestration` finds nothing; the only `python3 -m` lines are unittest commands). | `docs/tasks/orchestrator-gui-v2.6.0.md:42–53` (table: `W0`, `W2`, `W3`, `W4`, `W5`, `W6`, `W7`, `W9`, `W8`, `W1a`, `W1b`, `W1c`, `W10`); `AGENTS.md:125` — "Record the user-visible changes, how to try them, the available verification evidence, and known limitations"; `docs/README.md:17` repeats "user-visible changes, how to try them, verification evidence, known limitations". The release document does have the missing runbook: `docs/releases/v2.6.0.md:81–107` (`## How to use it`, four commands). |
| (2) Does `docs/releases/v2.6.0.md` carry the scope, the verification results, the upgrade note and the known limitations, and name the review findings `F1`…`F20`? | **Yes for the four required sections; findings are named only as two ranges.** Scope: 8 bullets covering every in-scope clause of plan §1. Verification: a 5-row table, of which the release's own verdict is `owed` and the 320/768/1280 px rendering is `Not Tested`. Upgrade note: all four `runs` columns, additive, idempotent, no schema-version carrier moved, an existing run reads no branch — the plan's four elements verbatim. Known limitations: **8** bullets. Findings: **4** of `F1`…`F20` appear as individual ids (`F1`, `F11`, `F12`, `F20`), the other 16 only inside `F1`…`F11` / `F12`…`F20`; the release carries **0** per-finding rows, the note carries **20**. | `docs/releases/v2.6.0.md:3–59` (scope), `:111–121` (verification; row at `:115` "The release's verdict at the gate interpreter \| **owed**"), `:205–215` (upgrade note), `:216–237` (limitations), `:49–56` and `:63–72` (the two ranges); per-finding traceability only in `docs/tasks/orchestrator-gui-v2.6.0.md:60–74` and `:193–203`. |
| (3) Does the carrier set still describe the tree truthfully now that the third review returned `F21`, `F22`, `F23`? | **No.** 13 sentences in the four carriers are made false (list below), plus one in the design corpus the release cites as re-measured. Neither the note nor the release mentions the third review at all: **0** occurrences of `F21`, `F22`, `F23` in `docs/releases/v2.6.0.md` and in `docs/tasks/orchestrator-gui-v2.6.0.md`; the note says only that "the third **fixes** what the second measured", and the release's sole delivery statement is `Prepared, not delivered`. `F22`'s count limb is measured: note **29**, release **8**, `CHANGELOG` **17**, register **13** anchors (`[\w/]+\.py:(?:\d+)(?:-\d+)?`), against the register's `45 / 8 / 15 / 15`; 67 anchors over the four documents, **0** unresolved. | `docs/tasks/orchestrator-gui-v2.6.0.md:40–41`, `docs/releases/v2.6.0.md:240`; `docs/plans/run-054582fed0fe-review-3.md:137–139` (`F21`, `F22`, `F23`); `orchestration/web/server.py:803`; `orchestration/bridge.py:1579–1583` and the constant at `:1410–1413`; `tests/test_carrier_figures.py:469`, `:472–473`. |
| (4) Does `CHANGELOG.md` carry the release under `[Unreleased]` in the right categories, and mention the third attempt? | **Under `[Unreleased]`, yes; categories yes; the third attempt is not named.** One `## [Unreleased]` heading (`:7`) holds the whole file (`0` other `## [` headings). The `v2.6.0` material sits in `### Added` (`:14–19`), `### Removed` (`:79–81`), `### Fixed` (`:85–311`) and `### Changed` (`:312–331`). The third attempt's work is recorded (`F12`…`F20` bullets at `:237–311`) but **`"third attempt"` appears 0 times**, and `F21`/`F22`/`F23` **0** times. | `CHANGELOG.md:7`, `:14`, `:77`, `:83`, `:312`; measured with `wc -l` and `git show c9d96be:CHANGELOG.md`. |
| (5) Which mandatory evidence for the approved scope is still missing? | The list below: 9 items, of which 4 are the third review's own blockers and 2 are plan `W10` rows that do not exist. The console-owned delivery steps (merge, push, tag, version branch) are pending, not missing. | `docs/plans/run-054582fed0fe-plan.md:126`, `:165–184`; `docs/tasks/run-054582fed0fe-decisions.md:474–510`. |

### Sentences the three open defects falsify

**`F21` — the catalogue Refresh measures the first agent (`orchestration/web/server.py:803`)**

1. `docs/releases/v2.6.0.md:23–26`: "**each model field is a combo box over a
   measured catalogue** (`R-OG-20.5`): the list is the agent's own reading, the
   field shows when it was read and why it could not be, changing the agent
   reloads that agent's list, and a posted value outside the list fails naming the
   model (`R-A-62`);" — the list is `agents[0]`'s for every step.
2. `docs/releases/v2.6.0.md:161–164`: "**\"Refresh models\" keeps the list.** The
   served reply now carries the measured catalogue and the kind it belongs to
   (`orchestration/web/server.py:1957`), so the click fills that step's model list
   and its reading time instead of blanking both (`R-OG-20.5`;
   `tests/test_web_launch.py:404`)." — it fills that step with the first agent's
   catalogue and reading time.
3. `CHANGELOG.md:241–243`: "the \"Refresh models\" reply carries the measured
   `catalogue` and the `kind` it belongs to (`orchestration/web/server.py:1957`),
   so the click fills that step's model list and its reading time instead of
   blanking both (`R-OG-20.5`)."
4. `docs/tasks/orchestrator-gui-v2.6.0.md:45`: "| `W5` | Measured catalogue and
   combo box | `R-OG-20.5`, `R-A-62` | delivered: …" — the State word `delivered`
   for an increment the third review records as **fail** (`W5`).
5. (design corpus the release certifies as moved)
   `docs/design/component-inventory.md:83`: "filled from the chosen agent's
   measured catalogue (`R-OG-20.5`): the entries are the models the service read".

**`F22` — three row claims do not redden, and the anchor counts are wrong**

6. `docs/tasks/orchestrator-gui-v2.6.0.md:189–191`: "All nine are fixed in commit
   `c11037e`, and every row below names the test that reddens when its fix is
   removed." — false for `F16`, `F17` and `F19`; the register's own plants table
   reads "`spawnable_executable` → `return name` … `FAILED (failures=1)` - the
   shadowing-stub row only" and "the as-built record back to `670:` and `Ran 29`
   … `test_design_asbuilt` **`OK`** - unguarded (`F22`)".
7. `docs/tasks/orchestrator-gui-v2.6.0.md:199` (`F16` row, "the row that proves
   it"): "`tests/test_web_usage.py:229` …, `:239` …, `:247` …, `:448` …;
   `tests/test_orchestration_task_branch.py` `GitChildTests` at `:455`, `:467` and
   `:475`" — only `:247` reddens; the module-wide patch at
   `tests/test_web_usage.py:82–97` keeps the rest green.
8. `docs/tasks/orchestrator-gui-v2.6.0.md:200` (`F17` row): "`DerivationTests` and
   the fence trace, and `test_design_checklist.py:753` …" — restoring
   `670:`/`Ran 29` leaves `test_design_asbuilt` at 31 `OK`.
9. `docs/tasks/orchestrator-gui-v2.6.0.md:202` (`F19` row): "both sentences are
   corrected **in the carriers, not in the code** (`RD-532`), and each carrier now
   states an anchor that resolves. | `tests/test_carrier_figures.py:512` …" —
   reverting both sentences leaves `test_carrier_figures` 40 `OK` and
   `test_release_docs` 24 `OK`; that row proves an anchor exists, not the
   correction.
10. `docs/releases/v2.6.0.md:70`: "Each is fixed and each names its row; the
    section [What the second review changed](#what-the-second-review-changed-f12f20)
    lists them for the reader of this release."
11. `docs/tasks/run-054582fed0fe-decisions.md:462`: "| The carriers' anchors | the
    note 45 `path:line` anchors, the release document 8, `CHANGELOG` 15, this
    register 15 - every one resolves at this head …" — measured `29 / 8 / 17 / 13`.

**`F23` — one sentence for two listing outcomes (`orchestration/bridge.py:1579–1583`)**

12. `docs/releases/v2.6.0.md:165–169`: "**A failed catalogue read no longer erases
    a measurement.** … A failure keeps the previous catalogue **with its reading
    time** and records the reason (`orchestration/bridge.py:1484`, `R-A-62`) …" —
    a child that failed or never answered records "The agent's listing command
    answered no model, so no catalogue was written and the last reading stands."
13. `docs/tasks/orchestrator-gui-v2.6.0.md:207–210`: "a non-zero status, a child
    that never answered, an unresolvable executable and an answer naming no model
    all keep the stored measurement **with its reading time** and record why,
    writing no byte" — the never-answered child does not record why it failed.
14. `CHANGELOG.md:254–257`: "so a child that never answered, an absent executable,
    a non-zero status and an answer naming no model all leave the previous list
    standing and record why, writing no byte (`orchestration/bridge.py:1484`)."

### Missing mandatory evidence for the approved scope

1. **The fixes and rows for `F21`, `F22`, `F23`** (`RD-534`, `RD-535`, `RD-536`;
   `RS-477`, `RS-478`, `RS-479`): no row makes the catalogue Refresh act on its
   step's agent, re-anchors the three claims, or separates the two outcomes.
2. **The release's verdict at the gate interpreter.** Owed in both carriers
   (`docs/releases/v2.6.0.md:115`, `docs/tasks/orchestrator-gui-v2.6.0.md:171–176`).
   The plan's `W10` acceptance row "`SUITE_FLOOR` rising to the measured value" is
   therefore unmet: `tests/support/contracts.py:83` still `SUITE_FLOOR = 1959` and
   `:90` `SUITE_HISTORY` holds no `v2.6.0` reading. Documented as `RD-495`/`RS-409`,
   which makes it a stated debt rather than an unstated one.
3. **The ITSO verdict at the authority blob `2bdbf77`**: owed and withheld
   (`RS-414`, `RS-440`, `RS-466`, `RD-537`).
4. **A tester verdict at the gate interpreter for this release**; the third
   attempt's tester contribution rests on a clone venue (`RD-538`, `RS-480`).
5. **The plan `W10` operator-decision tally (5 applied / 3 recorded).** Absent from
   all four carriers (`grep "5 applied"` → 0 hits), while the operator's block
   itself carries **8** decisions (`spec/orchestrator_gui.md`, eight `- **` items).
6. **A regenerating row for the four anchor counts**, named by `RS-481`.
7. **The third attempt in the two reader-facing carriers**: `F21`/`F22`/`F23`
   appear zero times in `docs/releases/v2.6.0.md` and `CHANGELOG.md`.
8. **"How to try them" in the task note** (`AGENTS.md:125`,
   `docs/README.md:17`).
9. **The documentation index**: `docs/README.md` links every earlier release note
   (`:19` for `v2.5.0`, `:20` for `v2.4.0`) and contains **0** occurrences of
   `v2.6.0`.

Not the documentalist's to produce, and recorded only as delivery state: the
console's `git fetch`/merge of `origin/<default>`, the two independent approvals on
the synchronized commit, the `--no-ff` merge, the push, the `v2.6.0` tag and the
`v2.6.0` version branch.

**Verdict.** I withhold documentation approval for `v2.6.0` at `5459f11`: the
release document is structurally complete and the anchor set resolves in full, but
13 carrier sentences plus one design-corpus sentence are contradicted by the third
review's measured defects, the two reader-facing carriers do not record the review
that is currently blocking the release, and two plan `W10` rows (the verdict/floor
and the operator-decision tally) do not exist.

---

## The validate step's reconciliation

- The tester's two new findings become `RS-485` (`R-OG-17.1`'s unjoined render and
  missing timer row) and `RS-486` (`begin_task_branch` unguarded), and both join
  the returned list as `W4`'s and `W8`'s own acceptance gap (`RD-544`).
- The documentalist's items 1, 5, 6, 7, 8 are `W10`'s acceptance gaps; its items
  2, 3, 4, 9 are declared debts (`RS-409`, `RS-466`, `RS-487`), closed in `dev` by
  rule 10 rather than by a return.
- Its "nine items" count is reconciled to seven `W10` gaps and four debts because
  items 2, 3 and 4 are one withheld verdict each and item 1 is the `W5` return.
