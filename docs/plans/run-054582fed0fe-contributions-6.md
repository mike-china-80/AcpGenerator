# The independent contributions to run `054582fed0fe`, fifth attempt

Two generic subagents were dispatched by the `review` step of run
`054582fed0fe` at head `05d4156`, each given its role id, its scope and its exact
profile path in this worktree, and each instructed to read `AGENTS.md` and that
profile before acting. Both ran read-only: neither wrote a file in the repository
and neither changed git state (`git status --porcelain` empty before and after).

| Role | Profile | Verdict |
| --- | --- | --- |
| `tester` | [`agents/tester.md`](../../agents/tester.md) | pass with reservations, on behaviour |
| `itso` | [`agents/itso.md`](../../agents/itso.md) | withheld, thirteen reservations |

The two documents below are reproduced **as delivered**, in the order they
arrived. The review's own reconciliation with them, and the two places where this
step does not follow them, are stated in
[`run-054582fed0fe-review-5.md`](run-054582fed0fe-review-5.md) §5 and §6.

---

## 1. `tester` — as delivered

# Tester contribution - run 054582fed0fe, review of the fifth attempt

Verified commit `05d4156` (`fix(release): the one default reloads, one tally in three carriers, the clause-wise attribution (F24..F27)`) in `/mnt/c/DEV/AcpGenerator`, branch `task/orchestrator-gui-v2.6.0`, diff `38d058f..05d4156` (8 files, +539/-54), and against the merge base `c9d96be`. Interpreter CPython 3.14.10, Linux over 9p, no `pytest`, no Oracle driver, no `acpgen` package installed in this interpreter, no browser.

Nothing under `/mnt/c/DEV/AcpGenerator` was written, edited, deleted or made to change state (`git status --porcelain` empty before and after, `git rev-parse HEAD` = `05d4156…` both times). Every plant ran in a clone outside the worktree.

---

## (a) Verdict

**Pass with reservations — on behaviour.** F24, F25, F26 and F27 are materially closed: each historical defect, restored in a clone, reddens the row the note names, and each fix's removal reddens it too. No module gained a red row relative to `c9d96be`. Five reservations remain (d), and one figure a carrier states does not regenerate (e).

### The ten targeted modules, measured in the worktree

`cd /mnt/c/DEV/AcpGenerator && PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tests.<module>`

| Module | Ran | failures | errors | skipped | Result line |
| --- | --- | --- | --- | --- | --- |
| `tests.test_carrier_figures` | 49 | 0 | 0 | 0 | `OK` |
| `tests.test_web_launch` | 56 | 0 | 0 | 0 | `OK` |
| `tests.test_design_asbuilt` | 36 | 0 | 0 | 0 | `OK` |
| `tests.test_web_controls` | 19 | 0 | 0 | 0 | `OK` |
| `tests.test_web_hygiene` | 48 | 0 | 0 | 0 | `OK` |
| `tests.test_web_provider_verbs` | 18 | 0 | 0 | 0 | `OK` |
| `tests.test_web_usage` | 63 | 0 | 0 | 0 | `OK` |
| `tests.test_orchestration_choices` | 33 | 0 | 0 | 0 | `OK` |
| `tests.test_orchestration_task_branch` | 34 | 0 | 0 | 0 | `OK` |
| `tests.test_orchestration_questions` | 45 | 0 | 0 | 0 | `OK` |
| **Total** | **401** | **0** | **0** | **0** | all `OK` |

### Item 5 — what the W5 row proves, and what it cannot

`tests/test_web_launch.py:482` `ApplyToAllTests.test_the_default_reloads_each_step_s_own_catalogue` reads `applyToAll`'s **own body** (`function_body(source, "applyToAll")`, `tests/test_web_launch.py:161`) and asserts that `reloadCatalogue(control);` sits inside it, after `control.value = pair[0].value;`, and that `reloadCatalogue` itself calls `retargetCatalogue(step, control.value);` and `loadCatalogue(step, control.value);` (`orchestration/web/assets/app.js:299-331`).

- **It proves:** the write of the plan's agent into the four other pickers is followed, per control, by a catalogue reload and a Refresh retarget, and that this call cannot be satisfied by a declaration living elsewhere in the file (`default_reload_gap`, `tests/test_web_launch.py:174`).
- **It cannot prove:** that a browser fires the checkbox/launch click, that each `/api/catalogue/<agent>` answer carries that agent's own models, that the datalist renders, that reading time and Refresh agree on screen, or anything about layout. It is a source-shape predicate over the shipped script.
- **What I did beyond the row:** executed the shipped functions verbatim (sliced by brace matching, `new Function(...)`) against a stub DOM (`/tmp/f24-harness.js`, later `/home/mike/tester-scratch`): with `05d4156` `applyToAll()` issues **5** `/api/catalogue/claude` reads, retargets **5 of 5** Refresh buttons to `/api/catalogue/claude/action`, and fills **5 datalists × 2 options**; with `38d058f` the same harness reports **0** reads, **0** retargets (all five still `/api/catalogue/codex/action | data-name=codex`) and **0** options — the defect as behaviour, not as a string. The gesture path and the rendering remain **Not Tested**: no browser on this host.

---

## (b) Every plant I ran

All clones outside the worktree: first `/tmp/tester-rv5` (checkout `05d4156`); that directory was reaped by the host mid-review (see R7), so plants from P2 onward ran in `/home/mike/tester-scratch/rv5-head` (`05d4156`) and `/home/mike/tester-scratch/rv5-base` (`c9d96be`). Each plant was restored with `git checkout 05d4156 -- <path>`; `git status --porcelain` was empty between plants.

| # | Defect / revert | Commit state | Exact command | Observed result |
| --- | --- | --- | --- | --- |
| P1a | `F24` historical: `app.js` as shipped before the fix | `git checkout 38d058f -- orchestration/web/assets/app.js` | `python3 -m unittest tests.test_web_launch` | `Ran 56 tests` — `FAILED (failures=1)`, `ApplyToAllTests.test_the_default_reloads_each_step_s_own_catalogue`: `Lists differ: ['function reloadCatalogue(control)', … 'the default reloads no catalogue', "the step's Refresh is not retargeted", "the step's list is not reloaded"] != [] : the one default keeps every step's catalogue in step` |
| P1b | `F24` minimal: the reload call removed from `applyToAll` | `perl -0pi -e 's/\n            reloadCatalogue\(control\);//' orchestration/web/assets/app.js` | `python3 -m unittest tests.test_web_launch.ApplyToAllTests` | `Ran 4 tests` — `FAILED (failures=1)`, `Lists differ: ['the default reloads no catalogue'] != [] : the one default keeps every step's catalogue in step` |
| P1c | the step's Refresh retarget removed | `perl -0pi -e 's/\n    retargetCatalogue\(step, control\.value\);//' …/app.js` | same | `Ran 4 tests` — `FAILED (failures=1)`, `['retargetCatalogue(step, control.value);', "the step's Refresh is not retargeted"] != []` |
| P1d | the list reload removed | `perl -0pi -e 's/\n    loadCatalogue\(step, control\.value\);//' …/app.js` | same | `Ran 4 tests` — `FAILED (failures=1)`, `['loadCatalogue(step, control.value);', "the step's list is not reloaded"] != []` |
| P1e | reload moved **before** the write | reordering the two statements in `applyToAll` | same | `Ran 4 tests` — `FAILED (failures=1)`, `['the reload runs before the write'] != []` |
| P2 | `F25` historical: `RD-552` back to the plan's figure | `perl -0pi -e "s/the note tallies the operator's eight decisions \*\*1 applied, 3 carried, 3 recorded, 1 not applicable\*\*/…tallied **5 applied \/ 3 recorded**/" docs/tasks/run-054582fed0fe-decisions.md` | `python3 -m unittest tests.test_carrier_figures.DecisionTallyTests` | `Ran 2 tests` — `FAILED (failures=2)`: `AssertionError: unexpectedly None : the register restates that tally` (`tests/test_carrier_figures.py:1071`) and `AssertionError: … : the plant must change the register` (`:1085`) |
| P3a | `F26` historical: `R-OG-20.7` attributed to `test_web_choices`, **denial intact** | `perl -0pi -e 's/the \`RoleChoiceTests\` of \`test_orchestration_choices\`/the \`RoleChoiceTests\` of \`test_web_choices\`/' docs/releases/v2.6.0.md` | `python3 -m unittest tests.test_carrier_figures.AttributionTests` | `Ran 3 tests` — `FAILED (failures=2)`: `test_no_carrier_attributes_a_role_row_to_a_module_without_one (document='v2.6.0.md')` → `Lists differ: ['the role-pair rows of \`R-OG-20.7\` are th…row'] != []` |
| P3b | same defect in the note | `perl -0pi -e 's/\`tests\/test_orchestration_choices\.py\` and/\`tests\/test_web_choices.py\` and/' docs/tasks/orchestrator-gui-v2.6.0.md` | same | `Ran 3 tests` — `FAILED (failures=2)`: `document='orchestrator-gui-v2.6.0.md'` → `Lists differ: ["(b) The release document attributes \`R-O…row"] != []` |
| **P3c** | **the same defect judged by the pre-fix module** (`38d058f`) | `git checkout 38d058f -- tests/test_carrier_figures.py`, release doc planted as P3a | `python3 -m unittest tests.test_carrier_figures.AttributionTests` | **`Ran 3 tests in 0.001s` — `OK`**: the defect passed under the row that certified it, exactly as `F26` states; the fixed module (P3a) reddens |
| P4a | `F27` historical: a carrier prints `Ran 74` | `perl -0pi -e 's/\`Ran 75\` for/\`Ran 74\` for/' docs/tasks/orchestrator-gui-v2.6.0.md` | `python3 -m unittest tests.test_carrier_figures.RecordedRunnerFigureTests` | `Ran 2 tests` — `FAILED (failures=2)`: `AssertionError: 74 != 75 : orchestrator-gui-v2.6.0.md states 74 for ('test_web_launch', 'test_web_controls')` |
| P4b | the same in `CHANGELOG` | `perl -0pi -e 's/\`Ran 75\` for/\`Ran 74\` for/' CHANGELOG.md` | same | `Ran 2 tests` — `FAILED (failures=1)`: `AssertionError: 74 != 75 : CHANGELOG.md states 74 for ('test_web_launch', 'test_web_controls')` |
| P4c | the as-built record prints the old count | `perl -0pi -e 's/\`Ran 75 tests\`/\`Ran 74 tests\`/' docs/design/as-built/launch-surface.md` | `python3 -m unittest tests.test_design_asbuilt` | `Ran 36 tests` — `FAILED (failures=1)`: `Lists differ: [('launch-surface.md', ['test_web_launch', 'test_web_controls'], 74, 75)] != []` |
| P5 | a control added to `/launch` with no binding (`R-OG-22.1`/`22.4` census) | inserted `'<p><button type="button" class="ghost">Ghost</button></p>'` at `orchestration/web/server.py:857` | `python3 -m unittest tests.test_web_controls` | `Ran 19 tests` — `FAILED (failures=3)`: `47 != 46 : /launch serves 47 controls …`; `/launch: <button type="button" class="ghost"> does nothing and says nothing`; `Lists differ: ['<button type="button" class="ghost">Ghost'] != []` |
| P6 | the launch's catalogue admission neutered (`R-OG-20.5` "no value outside the list") | `perl -0pi -e 's/    refusal = catalogue_refusal\(root, choices, role_choices\)/    refusal = ""/' orchestration/bridge.py` | `python3 -m unittest tests.test_web_launch` | `Ran 56 tests` — `FAILED (failures=2)`: `AssertionError: 'ok' != 'bad_request'` on `test_a_posted_model_outside_the_catalogue_answers_400_and_creates_no_run` and `…test_a_role_s_posted_model_outside_the_catalogue_is_refused_too` |
| P7 | behavioural execution of the shipped script (stub DOM, no browser) | `node /tmp/f24-harness.js <app.js>` | see (a): `05d4156` 5 reads / 5 retargets / 5×2 options; `38d058f` 0 / 0 / 0; call-removed plant 0/0/0; retarget-removed plant 5 reads / 0 retargets |
| P8 | probe of the new `F26` predicate on constructed carrier text | `python3 /home/mike/tester-scratch/probe-f26.py` | the `F26` shape is flagged; a **module named before the clause id** (`"`test_web_choices` also closes `R-OG-20.7` here"`) is **not** flagged — see R2 |

### Item 3 — base `c9d96be` comparison and structural changes

`cd /home/mike/tester-scratch/rv5-base && PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests < /dev/null` → `Ran 1957 tests in 138.511s`, `FAILED (failures=59, errors=1, skipped=5)`.
Same command at `05d4156` → `Ran 2144 tests in 149.037s`, `FAILED (failures=59, errors=1, skipped=5)`.

Per-module reds are **identical** at both commits: `test_acpgen_discovery_live` 24, `test_web_gate` 10, `test_web_security` 8, `test_acpgen_deploy_dryrun` 8+1 error, `test_web_server` 3, `test_orchestration_sandbox` 3, `test_web_service` 1, `test_web_runtime` 1, `test_suite_size` 1. The two sorted failure lists differ in exactly one line — a random run id inside a subtest label (`path='/api/runs/b1e681f6c54e/control'` vs `a030958938b3`) — and are byte-identical after masking 12-hex ids (`diff` → `IDENTICAL-MODULO-RUN-ID`). **No module gained a failure relative to the merge base.**

Declared test names that changed between `c9d96be` and `05d4156` (renames, all with changed behaviour; no row deleted without a replacement):

| Module | Before → after |
| --- | --- |
| `test_orchestration_questions.py` | `test_a_french_fixture_renders_ascii_and_keeps_its_marker` → `…_renders_utf8_…` |
| `test_web_launch.py` | `test_a_wide_table_and_a_pre_scroll_inside_main` → `test_the_table_scrolls_inside_main_and_a_pre_wraps` |
| `test_web_providers.py` | `…one_of_the_two_state_words` → `…one_of_the_three_state_words`; `test_use_this_provider_renders_inert_and_joins_no_refusal_row` → `test_use_this_provider_acts_and_joins_no_refusal_row` |
| `test_web_security.py` | `…closed_set_of_twenty_five_reads_and_six_writes` → `…twenty_six_reads_and_seven_writes` |
| `test_web_usage.py` | `test_the_argv_is_the_provider_status_command_itself` → `…the_resolved_executable_and_the_status_command`; `test_a_reading_with_no_value_writes_no_byte` → `test_a_reading_with_no_value_writes_no_reading_and_stamps_the_read`; `test_an_unconfirmed_usage_probe_is_declined_and_spawns_nothing` → `test_an_unconfirmed_usage_read_is_admitted_and_spawns_once` |
| `test_carrier_figures.py` | `+` classes `DecisionTallyTests`, `RecordedRunnerFigureTests`; `+4` rows (2 tally, 2 runner-figure) |
| `test_web_launch.py` | `+1` row `ApplyToAllTests.test_the_default_reloads_each_step_s_own_catalogue` |

Row arithmetic of the whole branch: `+195` test methods, `-8` (the eight renames above), net `+187`; `1957 + 187 = 2144`, which is the `Ran` the tree produces — the fix commit's own contribution is `+5` (`test_web_launch` 55→56, `test_carrier_figures` 45→49, `test_design_asbuilt` 36→36).

---

## (c) Measured figures and provenance

| Figure | Where stated | What I measured | Match |
| --- | --- | --- | --- |
| Census: 45 rows, all matching | `docs/tasks/run-054582fed0fe-decisions.md:784` | `grep -cE '^\| \`test_[a-z0-9_]+\` \| [0-9]+ (OK\|FAILED) \|'` → **45** rows; awk sum → **1128**; `tests.test_carrier_figures` `CensusTableFigureTests` (`:775`) passes, so every row equals `census_of(module)` **and** `collected(module)` **and** prints `OK` | **yes** |
| Discovery `Ran 2144` | register `:786` | `discover -s tests` → `Ran 2144 tests in 149.037s` (and a second, `-v` run: `Ran 2144 tests in 145.101s`) | **yes** |
| Discovery `failures=58`, `skipped=4` | register `:786` | `FAILED (failures=59, errors=1, skipped=5)` on two independent runs; base `c9d96be` also `59/1/5`. The 59th failure is `test_suite_size.CollectionIntegrityTests.test_every_module_executes_at_least_one_item (module='test_runner_parity')`, forced by `setUpClass (test_runner_parity.RunnerParityTests) … skipped "pytest is not installed in this interpreter"`; the 5th skip is `test_acpgen_packaging.PackagingTests.test_distribution_version_matches_the_module … skipped "acpgen is not installed in this interpreter"` (verified: `pytest: False`, `PackageNotFoundError: acpgen`) | **no** — see (e) |
| Discovery `errors=1` | register `:786` | `errors=1` | **yes** |
| Discovery duration `254.534 s` | register `:786` | 149.0 s / 145.1 s (the register itself calls it "one sample, never a bound") | n/a |
| Anchor counts 32 / 11 / 19 / 17 | register `:788` | `grep -oE '[A-Za-z0-9_/]+\.py:[0-9]+(-[0-9]+)?' <doc> \| wc -l` on note / release / `CHANGELOG` / register → **32 / 11 / 19 / 17** | **yes** |
| `SUITE_FLOOR` 1959 | register `:790`, `tests/support/contracts.py:83` | `SUITE_FLOOR = 1959`, `test_v250_floor.py:91` `self.assertEqual(FLOOR, 1959, …)`; the fix commit touches no file under `tests/support/` | **yes**, unchanged |
| Floor verdict `Ran 1959`, `OK (skipped=6)` | note `:171`, release `:116`, register `:790` | not reproducible here: this host has no gate interpreter; measured head is `Ran 2144` with 60 red rows. Carriers state it as **owed** | consistent with "owed" |
| As-built record `Ran 75 tests` | `docs/design/as-built/launch-surface.md:51` | `python3 -m unittest tests.test_web_launch tests.test_web_controls` → `Ran 75 tests in 1.589s`, `OK` | **yes** |
| As-built record `app.js` anchors | same file, §2 and §5 | `grep -n "dataset.theme"` → `674:` and `676:`; `sed -n '344,348p'` → `335` reads `#launch-result`, `345` writes `The launch could not act: `, `347` calls `announce`; `sed -n '22p'` → `live` region | **yes** |
| As-built record `server.py` anchors | same file, §1 | `role_blocked` `803`, ` disabled>` `874`, `Disabled: …` `876`, `id="launch-result"` `935`, `role-pairs` `610`, `THEME_OPTIONS = (` `391`, `{{THEME}}` `index.html:16`, `grep -c 'data-theme="'` → `10` | **yes** |
| `test_web_launch` 56 / `test_carrier_figures` 49 / `test_design_asbuilt` 36 | register `:785` | measured `Ran 56` / `Ran 49` / `Ran 36`, all `OK`; at `38d058f` the modules carried 55 / 45 / 36 | **yes** |
| Operator tally: 1 applied, 3 carried, 3 recorded, 1 not applicable | note `:408`, release `:263-265`, register `RD-552` `:621` | counted the note's own eight-row table (`docs/tasks/orchestrator-gui-v2.6.0.md:396-406`): 1 applied in code, 3 carried, 3 recorded with an owner, 1 not applicable — **8 of 8**; all three carriers agree | **yes** (checked against the table, not only against each other) |

---

## (d) Clause evidence in this tree (item 6)

| Clause | Acceptance evidence in this tree | Status |
| --- | --- | --- |
| `R-OG-20.5` combo box, list per agent, its reading time, Refresh, reload on agent change, no value outside the list, unreadable catalogue says why | `tests/test_web_launch.py:537` `CatalogueTests` (fills the box, time, second agent's list is a different list, unreadable says why), `:466` `ApplyToAllTests` incl. the `F24` row, `:325` refusal at the launch (`'ok' != 'bad_request'` under P6), role-model refusal `:…`; `tests/test_web_provider_verbs.py` | **Met**, with the rendering limb Not Tested (R3) |
| `R-OG-20.6` closed "Models per role", reachable, one row per role, optional | `tests/test_web_launch.py:1154` `RoleSectionTests` (`the_section_is_one_closed_details_under_the_five_steps`, `the_summary_carries_the_count_and_the_script_moves_it`, `one_row_per_role_of_the_worktree`, `a_launch_that_names_no_role_sends_no_role_choice`) plus `test_a_client_that_cannot_receive_a_pair_has_the_role_disabled`; storage side `tests/test_orchestration_choices.py:318` `RoleChoiceTests` | **Partial** — the 4th limb of the clause's `Check` ("a blank role takes the step's pair") has no row: a blank pair is skipped at `orchestration/state.py:373-374`, the role block omits the role (`test_a_run_with_no_role_adds_no_block`), and the sentence "uses the step's pair" (`orchestration/web/views_json.py:324`) is read by no row |
| `R-OG-20.7` choice per role on the command line, stored with the run, one `Error: ` line for a client that cannot, disabled with the reason, run page shows the pair, attribution row | `tests/test_orchestration_choices.py:318-500` `RoleChoiceTests` (`a_client_that_cannot_receive_a_pair_is_refused_not_ignored`, `the_command_line_refuses_that_pair_in_one_error_line`, `the_run_page_shows_each_pair_in_its_own_table`, `a_run_with_no_role_renders_no_table`), `test_web_launch.RoleSectionTests` disabled-client row, attribution row `tests/test_carrier_figures.py:995` | **Met** (attribution now clause-wise; residual blind spot R2) |
| `R-OG-21` a task branch per new request | `tests/test_orchestration_task_branch.py` (34 rows: `BranchCreationTests:117`, `RefusalTests:214`, `RunBranchTests:319`, `GitChildTests:449`, `RunPageTests:504`, `LaunchFieldTests:540`, `ConsoleWiringTests:632` incl. `test_neutering_the_wiring_leaves_the_run_with_no_branch`) — `Ran 34`, `OK` | **Met** |
| `R-OG-22.1` every control acts or is disabled with its reason | `tests/test_web_controls.py:291` `CensusTests` (12 rows: declared count, served count, span scan, verb+route, labelled field, button acts, allowlist bounded, three plants), `:484` `RouteSetTests`, `:517` `DeclaredCountTests`; reddens under P5 | **Met** for the served pages; one control's feedback is reservation R4 |
| `R-OG-22.3` no horizontal scrollbar from 320 px, wrapping rules, planted `nowrap` reddens | `tests/test_web_hygiene.py:566` (no rule forbids wrapping or fixes a width above 320 px), `tests/test_web_launch.py:434` (`main` is the one scroll container, a `pre` wraps) | **Partial by design** — the styles are covered; *the rendering itself at 320 / 768 / 1280 px is Not Tested here* and the clause hands it to the operator's preview |

**Increments still owing evidence:** `W4` (Automatic usage read, `R-OG-17.1`) — returned "met in part" by the previous review (`RD-562`): the load's read is asserted at the service tier and its "no timer" limb is a source scan, so no row observes the rendered read; `W3`'s rendering preview (`R-OG-22.3`) at 320/768/1280 px; and `W10`'s floor verdict `Ran 1959`, `OK (skipped=6)`, **owed** at the gate interpreter (this host cannot print it). `W5`, `W8` and `W10`'s carrier halves close with this commit.

---

## (e) Defects and reservations

### Recorded figure defect (not blocking in phase `dev`; violates the tree's own figure rule)

**D1 — the register's discovery profile does not regenerate.** `docs/tasks/run-054582fed0fe-decisions.md:786` states `Ran 2144`, `FAILED (failures=58, errors=1, skipped=4)`. Measured twice at `05d4156`: `Ran 2144`, `FAILED (failures=59, errors=1, skipped=5)`; at the base `c9d96be` the register states `failures=58, errors=1, skipped=4` (`:119`, `:226`, `:391`, `:454`) and I measure `59/1/5`. `Ran 2144` and `errors=1` are exact; the two other digits are not. The cause is this host and is stated in the assignment: no `pytest` skips `test_runner_parity.RunnerParityTests` at `setUpClass`, which makes `test_suite_size.CollectionIntegrityTests.test_every_module_executes_at_least_one_item (module='test_runner_parity')` red (the 59th), and no installed `acpgen` adds the packaging skip (the 5th). The register even says "the 59 red rows" at `:655` while stating `failures=58`. Clause: `R-A-53` / `L1` as the module itself words it (`tests/test_carrier_figures.py:1-14`: "a figure is a row here, the row names the command that regenerates it"). Owner: **documentalist** (author of `RS-521`, which deliberately excludes the register from `RecordedRunnerFigureTests`). Reopen condition: any carrier states a suite profile that no row reads — as here.

### Reservations

| # | Reservation | Owner (`agents/`) | Reopen condition |
| --- | --- | --- | --- |
| R1 | **`F26`'s predicate has one blind shape.** `misleading()` reads an attribution only when the module follows the clause id or sits in a parenthesised clause list (`tests/test_carrier_figures.py:920-948`). Measured (P8): `"`test_web_choices` also closes `R-OG-20.7` here"` → `flagged: []`. The historical shape and its denial are now caught; an attribution whose module precedes the id still passes silently (unsafe direction), while an unlisted negation word (`"contrary to"`) is read as an attribution (false red, safe direction). | developer | a carrier attributes a clause in that shape, or the row is extended to read a mention before the id |
| R2 | **`F24`'s row is a source predicate.** It proves the call and its order in `applyToAll`'s body; it cannot prove the click, the network answer, the datalist or the rendering. I closed the gap as far as this host allows by executing the shipped functions against a stub DOM (P7: 5 reads / 5 retargets / 5×2 options at `05d4156`, 0 / 0 / 0 at `38d058f`), which is still not a browser. | product_designer (preview) / developer (a headless-DOM row) | an operator preview of `/launch`, or a row that drives the script in a DOM |
| R3 | **`R-OG-22.3`'s rendering is Not Tested.** 320 / 768 / 1280 px, long profile text, the served profiles: no browser on this host; `RD-468` records the operator preview as the mechanism. No pass is claimed. | product_designer | the dated operator preview at the three widths |
| R4 | **"Apply to all five steps" has no change listener.** `applyToAll()` runs only from `launchFlow()` (`orchestration/web/assets/app.js:354`, bound at `:380`); ticking the checkbox changes nothing visible until Launch. `R-OG-22.1` asks each control to act "with a visible outcome"; the census exempts a labelled form field (`tests/test_web_controls.py:217`), so no row sees this. | product_designer | a preview of the tick, or a row that the tick repaints the four pickers |
| R5 | **`R-OG-20.6`'s fallback limb is unproved.** A blank role is skipped at `orchestration/state.py:373-374`, the delegated prompt then carries no pair for it (`test_a_run_with_no_role_adds_no_block`), and the page sentence "uses the step's pair" (`orchestration/web/views_json.py:324`) is asserted by no row — so "a blank role takes the step's pair" is stated, not demonstrated. | developer | an acceptance row on a blank role's delegated pair |
| R6 | **The census covers 45 of the 73 test modules** in `tests/`. True as stated ("45 of 45 rows match"), but the 28 modules without a row include every module carrying this host's red rows (`test_web_security`, `test_web_gate`, `test_web_service`, `test_web_runtime`, `test_suite_size`, `test_static_scans`, `test_orchestration_sandbox`, `test_runner_parity`…). A census is not the suite's verdict — the register says so — but no carrier states the covered scope. | documentalist | a carrier states a suite-wide count from that table (`RD-564`'s class) |
| R7 | **Host scratch is reaped mid-run.** `/tmp` was emptied while this review ran (~20:15): my clone `/tmp/tester-rv5`, the harness and the first discovery processes vanished between two commands; I moved to `/home/mike/tester-scratch`. The tree already records the class at `RS-520`/`RG-51`, yet the note's "How to try them" still seeds `/tmp/acp-state`. | developer | any fixture, preview or test that depends on a `/tmp` path surviving a run |
| R8 | **The discovery profile is interpreter-dependent.** No `pytest` → `test_runner_parity` cannot execute → `test_suite_size` red; no installed package → one extra skip. Every whole-suite figure in this run is therefore "this host, this interpreter", never the release's verdict. | developer | a host with `pytest` and the package installed, or a figure stated without its interpreter |

### What does *not* fail acceptance

Restoring each historical defect reddens the named row (P1a, P2, P3a/P3b, P4a/P4c), the pre-fix module stays green under the same plant (**P3c**: `Ran 3 tests … OK`), removing each half of the `F24` fix reddens the corresponding row (P1b–P1e), and the whole-suite red set is identical to the merge base. `F24`, `F25`, `F26` and `F27` are closed as defects on behaviour; the four reservations above (R1–R5) bound what the rows prove, and D1 is a carrier figure, not a behaviour regression — in phase `dev`, rule 10 and `RS-521` keep it open without blocking the step.

---

## 2. `itso` — as delivered

# ITSO contribution - run 054582fed0fe, review of the fifth attempt

| Key | Value |
| --- | --- |
| Role | `itso` (independent gate, read-only) |
| Phase | `dev` |
| Object | `git diff 38d058f..05d4156` (fifth attempt), read in the context of the whole release `git diff c9d96be..05d4156` |
| Reviewed commit | `05d41565402f16bed5aa054c13749211bdb64632` (`task/orchestrator-gui-v2.6.0`) |
| Working tree | clean at the reviewed commit; no file created, modified or deleted by this review |
| Files read in the attempt | `orchestration/web/assets/app.js`, `tests/test_web_launch.py`, `tests/test_carrier_figures.py`, `CHANGELOG.md`, `docs/design/as-built/launch-surface.md`, `docs/releases/v2.6.0.md`, `docs/tasks/orchestrator-gui-v2.6.0.md`, `docs/tasks/run-054582fed0fe-decisions.md` |
| Specification authority | `2bdbf77`, sha256 `9e9abeb0…190116`, 4993 lines, `pins.verdict()` = `pinned`; no byte under `spec/` or `old_spec/` moved in this attempt (`git diff --name-only 38d058f..05d4156` names none) |

## (a) Verdict

**Withheld.**

The fifth attempt introduces no new vulnerability - its two script functions add only escaped, same-origin reads and a `setAttribute`-only retarget, and its three new rows can each redden for the defect they certify - but the verdict is withheld because `IT-08` is still an open Critical on a distribution the lock pins, because two of the six mandatory vulnerability sources (§1 of `agents/itso.md`) were unreachable in this session and are recorded as gaps, and because no earlier verdict carries over to a new commit.

In `dev` this blocks neither the step nor the delivery (`agents/team_lead.md` rule 10, `docs/tasks/run-054582fed0fe-decisions.md:769`); in `prod` the same evidence withholds the release.

## (b) The security properties verified in this attempt

**P1 - No secret enters either diff or the committed documents.** The fifth attempt's added lines carry no credential-shaped token, no `Authorization`/`Bearer` value, no private-key marker, no e-mail address and no operator-absolute path (`git diff 38d058f..05d4156 | grep '^+' | grep -cE '/home/mike|/mnt/c|C:\\Users'` → `0` over all eight files). Across the whole range `c9d96be..05d4156` the added lines match no `sk-…`/`ghp_…`/`github_pat_…`/`AKIA…`/`xox…` shape; the only key-shaped strings in the range are the suite's own synthetic plants (`sk-planted`).

**P2 - The new JS introduces no DOM-based XSS sink.** `orchestration/web/assets/` contains no `innerHTML`, `outerHTML`, `insertAdjacentHTML`, `document.write`, `eval(`, `new Function` or `srcdoc` (grep → 0), and a scanning row forbids four of them from the shipped script (`tests/test_web_hygiene.py:362-366`). Every text write on the new path goes through `text()` → `textContent` (`app.js:27-31`, used by `fillCatalogue` at `:534-537`), and the catalogue list is rebuilt with `createElement("option")` + `appendChild` (`app.js:521-530`) - a model name read from a sidecar is a *value*, never markup. `announce()` writes `textContent` too (`app.js:43`).

**P3 - The route the new code builds is constrained to the catalogue id.** `loadCatalogue` encodes the segment: `window.fetch("/api/catalogue/" + encodeURIComponent(kind), …)` (`app.js:545`). `kind` is a `<select>` value whose options are server-emitted agent names, escaped with `_escape` (`server.py:766-772`, `:834`), and `control.value` of a `<select>` is confined to its options; when the write fails to land on an option the value is `""` and both new functions return early (`app.js:301-303`, `:543-544`). No attacker-controlled value reaches a fetch URL from this attempt.

**P4 - The one unencoded concatenation reaches no fetch and no DOM.** `retargetCatalogue` writes `data-route` by string concatenation (`app.js:568`). That attribute is read by no `fetch` in the script (the only consumers are the markup census, `tests/test_web_launch.py:90`, `:127`), and the click's own URL is `"/api/catalogue/" + encodeURIComponent(pending.name) + "/action"` (`app.js:399`). `setAttribute` does not parse HTML, so the write cannot become markup. This is `IT-12` re-stated, not a new defect.

**P5 - The read tier stays closed-set at three layers.** The route placeholder matches one segment and never a `/` (`server.py:117-135`, row at `:92`); the view rejects a kind outside `CATALOGUE_KINDS` (`views_json.py:494-495`); the store's own path constructor rejects it again before it becomes a file name (`backends.py:87-98`). A `..\\..\\x` kind answers `400`, not a file outside `<root>/catalogue/`; the row is `tests/test_web_read_api.py:196-198`.

**P6 - The GET the new code issues is side-effect free, so the reload widens no attack surface.** `views_json.catalogue` → `bridge.read_catalogue` → `backends.read_catalogue` reads `<root>/catalogue/<kind>.json` and returns `None` (`backends.py:101-112`); the only spawning path is the confirmed mutation `bridge.catalogue_action` (`bridge.py:1650-1664`), reached from `POST /api/catalogue/{id}/action` alone (`server.py:1927-1930`). The five extra requests a "apply to all" now issues per click therefore start no child, write no byte and change no state.

**P7 - The mutating route set is unchanged by this attempt and enumerated in both directions.** `git diff 38d058f..05d4156 -- orchestration/web/server.py` is empty; the whole range adds exactly two catalogue rows (`server.py:92`, `:109`). `tests/test_web_security.py:141-159` lists all seven `POST` rows and asserts the count, so an eighth reddens here before it ships.

**P8 - The CSRF pair and the same-origin policy hold.** `Host` is mandatory and exact (`server.py:1719-1720`); `Origin`, when present, equals the page's own origin and is required on every non-safe method, an absent `Origin` being admissible only on `GET`/`HEAD` (`:1722-1726`); the decision precedes routing (`:2020-2024`), and each early refusal drains the body before it answers (`:764-790`). Rows with plants: `tests/test_web_security.py:775-790` (foreign `Origin` → `403`, no service call, store snapshot identical), `:799-812`, `:1041`, `:1288`.

**P9 - The emitted markup escapes everything the new code names.** `_escape` is `html.escape(value, quote=True)` (`server.py:351`) and is applied to the step, the agent kind, each option label and value, each model and the button's `data-name`/`data-step`/`data-route` (`server.py:830-848`). The new JS reads those escaped attributes; it never re-injects them as HTML.

**P10 - The attempt keeps and strengthens `R-OG-20.5`, it does not weaken it.** The clause requires "Changing the agent SHALL reload the list" (`spec/orchestrator_gui.md:760`); the picker's `change` did so, and the script-written change did not - that was `F24`. The new `reloadCatalogue` closes the gap with one retarget and one load, after the write (`app.js:299-306`, call site `:327` after `:325`), and its only writes are the two `setAttribute` calls (`app.js:567-568`).

**P11 - `R-OG-4.10` holds.** `Host` exact and refused before routing (`server.py:1719-1720`, `:2020-2023`); `Origin` required on non-safe methods (`:1722-1726`); a known path with a foreign method answers `405` with that row's own `Allow` (`:2031-2033`, `allow_header` at `:224`); the header cap answers `431` (`:1711-1716`, `:2018`); every connection carries a read timeout (`CONNECT_TIMEOUT_SECONDS`, `:139`). Rows: `tests/test_web_routes.py:359-379`, `tests/test_web_security.py:775-790`.

**P12 - `R-A-50`/`R-A-51` hold, and the new code needs no relaxation of them.** The CSP value is the pinned literal byte for byte (`server.py:47-50`) and the five headers are set on every response (`:56-62`, `:1728-1736`), with no `Access-Control-`, no `Server` banner. `connect-src 'self'` already admits the catalogue `GET`, so `loadCatalogue` requires no policy change - the attempt neither edits the literal nor the header tuple.

**P13 - `R-A-58` holds for the catalogue surface.** A mutating route accepts a request only with `confirm: true` (`server.py:1899-1902`), the page's Refresh carries it (`app.js:399-402`), and the exception `S1-50` names remains the only confirm-free route (`/api/providers/{id}/usage`, `POST`-only, `tests/test_web_routes.py:352-379`).

**P14 - The new tests add no path, no seam and no privilege.** All three plants operate on in-memory strings and write nothing: `tests/test_web_launch.py:495-505`, `tests/test_carrier_figures.py:997-1020`, `:1076-1096`, `:1137-1150`. Neither test diff adds a socket, a subprocess, a temporary directory or a file write.

**P15 - The rows that close `F24`/`F26`/`F27` can redden for the defect they certify.** `default_reload_gap` reads `applyToAll`'s own body (sliced by matching braces, `tests/test_web_launch.py:154-180`) and compares the order of the write and the reload (`:182-205`); the row plants the removed call *and* the removed retarget and asserts the same predicate reddens (`:495-505`). The `F26` row plants the historical attribution **with its denial intact** on both documents (`tests/test_carrier_figures.py:997-1020`) and the `F25`/`F27` rows move the planted figure through the shipped predicate (`:1076-1096`, `:1137-1150`) - the shape `F22` was returned for is not repeated here.

**P16 - The dependency closure is untouched by this attempt.** `git diff 38d058f..05d4156 -- requirements.lock requirements-db.lock docs/dependency-advisories.md` is empty; no lock moves, no lock re-hash, no new distribution. The findings below therefore describe the release, not this fix.

## (c) The vulnerability-intelligence consultation for this commit

| Source | Feed / URL | Consulted (UTC) | Answer for this closure |
| --- | --- | --- | --- |
| OSV (by identifier) | `https://api.osv.dev/v1/vulns/GHSA-6q48-6c7w-9gw2` | `2026-12-09T19:14:21Z` | **CRITICAL** (CVSS v4 `AV:N/AC:H/.../VC:H/VI:H`), certifi `>= 2019.03.09, < 2026.10.18`, `2026.6.17` **in** the enumerated versions; aliases `CVE-2026-144304`, `PYSEC-2026-4320`; CWE-295 |
| OSV (same record, second identifier) | `https://api.osv.dev/v1/vulns/PYSEC-2026-4320` | `2026-12-09T19:15Z` | identical record - the two names are one advisory, not two |
| OSV (examined and closed) | `https://api.osv.dev/v1/vulns/GHSA-qwm4-qh6w-59xr` | `2026-12-09T19:18Z` | `pip` affected `0` → fixed **26.2.0**; the pinned `26.2.1` is **outside** the range → not a finding |
| NVD / CVE | `…/cves/2.0?cveId=CVE-2018-20225` | `2026-12-09T19:14:31Z` (NVD stamp) | **1**, `vulnStatus Modified`, `disputed`, CVSS v3.1 **7.8 HIGH**, `cpe:2.3:a:pypa:pip:*` with no fix version |
| NVD / CVE | `…/cves/2.0?cveId=CVE-2026-144304` | `2026-12-09T19:14:46Z` (NVD stamp) | **1**, `vulnStatus Received`, published `2026-12-03`, last modified `2026-12-08` |
| NVD version-scoped (control) | `…?virtualMatchString=cpe:2.3:a:certifi:certifi:2026.6.17` | `2026-12-09T19:16Z` | **0** - and that zero is **not a clean bill**: the CVE carries no CPE configuration yet, so the version-scoped channel cannot see it |
| NVD version-scoped (control) | `…?virtualMatchString=cpe:2.3:a:pypa:pip:26.2.1` | `2026-12-09T19:16Z` | **1** (`CVE-2018-20225`), so the same channel discriminates a product it can see from one it cannot |
| EPSS | `https://api.first.org/data/v1/epss?cve=CVE-2026-144304` | `2026-12-09T19:15Z`, scores dated `2026-12-09` | `0.003500`, percentile `0.306210` - low predicted exploitation, which changes priority, not severity |
| Vendor (pip changelog) | `https://pip.pypa.io/en/latest/news/` | `2026-12-09T19:17Z` (search) | a release later than `26.2.1` records "Vendored Libraries: **Upgrade certifi to 2026.10.19**" - a pip wheel carrying the fixed bundle exists |

**Gaps, stated as gaps.** (i) **CISA KEV** could not be read at either endpoint in this session (`cisa.gov/…/known_exploited_vulnerabilities.json`: "the site does not allow automated access or returned no readable content"); no KEV entry is claimed green for `CVE-2026-144304`, `CVE-2018-20225` or `CVE-2025-71176` at this commit. (ii) The **GHSA REST** query channel and the **OSV `/v1/query`** channel were refused in this session, so the twelve other pinned distributions carry the tree's own 2026-12-06 record (`docs/dependency-advisories.md`) and no re-measurement at `05d4156`. (iii) The **vendor channels** (Oracle, python-oracledb, PSF, PyCA, MSRC) were not re-opened; the tree's record stands. An unconsulted source is not a clean source (`agents/itso.md` §1), and each gap is listed as a reservation below.

**The vendored bundle, measured at this commit.** `pip==26.2.1` is a pinned distribution of `requirements.lock` (line 15), so its wheel - and the `certifi` it vendors - travels with the delivered closure, not only with this host's `.venv/`: `.venv/Lib/site-packages/pip/_vendor/vendor.txt:9` reads `certifi==2026.6.17`, and the compromised root is in the bundle at `.venv/Lib/site-packages/pip/_vendor/certifi/cacert.pem:2037-2039` (`CN=emSign ECC Root CA - G3`, label line 2039). **No secret is reproduced here; a public CA label is cited by line only.**

## (d) Reservations

| ID | Severity | Finding and evidence | Owner | Reopen condition |
| --- | --- | --- | --- | --- |
| `IT-08` | **Critical** | `pip` 26.2.1 vendors `certifi` 2026.6.17 (`.venv/Lib/site-packages/pip/_vendor/vendor.txt:9`), inside `GHSA-6q48-6c7w-9gw2` / `CVE-2026-144304` (OSV `2026-12-09T19:14:21Z`), whose fix is `certifi >= 2026.10.19`; the compromised `emSign ECC Root CA - G3` is present in the bundle (`…/certifi/cacert.pem:2037-2039`). Reachability is the install path only: this tree's own code makes no TLS egress (`grep -rn 'import ssl\|requests\|certifi' orchestration/` → 0), and `--require-hashes` (header of `requirements.lock`) defeats artifact substitution but not a first index fetch over a certificate an on-path attacker could mint. **Unchanged by this attempt** (`requirements.lock` untouched). | `developer` (lock) + `itso` (verdict) | the lock pins a pip wheel **whose vendored `certifi` is `>= 2026.10.19`**, both locks re-hashed, and the consultation record states the vendored closure |
| `IT-19` | Medium | `IT-08`'s recorded reopen condition is stated against a **pip** version - "the lock moves to `pip >= 26.2.2`" (`docs/tasks/run-054582fed0fe-decisions.md:701`, `RS-506`) - while the advisory's fix names a **certifi** version. A future pip wheel that satisfies the pip-version condition but vendors an affected certifi would close a Critical on a proxy. The pip changelog consulted above records the upgrade, so the condition is achievable - but it is not the condition the advisory states. | `developer` + `itso` | `RS-506`'s condition is restated against `certifi >= 2026.10.19` as read from the resolved wheel, and the record cites the artifact rather than the tool's version |
| `IT-10` | Medium | The **CISA KEV** catalog was unreachable at both official endpoints, in this session and (by its own statement) in the tree's record, which therefore prints "KEV 0 entries" for a catalog it could not read (`docs/dependency-advisories.md` §0, §4). Per `agents/itso.md` §1 a KEV entry in scope is an immediate blocking finding, and an unconsulted source is a finding in itself. | `documentalist` + `itso` | a dated KEV download (catalog version and UTC stamp) is recorded per release, or the gap is risk-accepted in the primary thread with a time bound |
| `IT-09` | Medium | The unpinned/unsupported build tooling finding stands: the tree's record names no published fix for the `setuptools` Medium, and no lock pins it (`requirements.lock` carries 8 distributions, none of them `setuptools`). Unchanged by this attempt. | `developer` | a lock pins the build closure, or the tool is removed from the path |
| `IT-11` | Medium | The load-time usage read's fan-out and its **post-read** stamp: `USAGE_INTERVAL_SECONDS = 30.0` (`bridge.py:282`) now throttles repeats (applied `:1295`, stamp `:1316`), which **narrows** this reservation - the first load still spawns once per provider in parallel, and a crash between the spawn and the stamp re-spawns on the next load. This attempt neither changes nor closes it. | `developer` | the stamp is written before the read, or the read is bounded per load |
| `IT-01` | Medium | `_spawnable`'s writability limb is inert wherever `os.name == "nt"`, so the permission guard does not hold on the platform the console ships on. Unchanged (`RS-469`). | `developer` | the next release, or the first non-Windows deployment |
| `IT-02` | Medium | A stat-then-exec window remains between the absolute-path resolution and the exec, and the search list is fixed (`RS-470`). Unchanged. | `developer` | any change to `executable_path`'s directory list |
| `IT-03` | Medium | `write_json_owner_only` still writes through a fixed `.tmp` name with `O_WRONLY\|O_CREAT\|O_TRUNC`, no `O_EXCL` and no `O_NOFOLLOW`, then `os.replace` (`bridge.py:1216-1239`), and its `chmod` is swallowed (`:1221-1223`, `:1235-1237`) - inert on the 9p mount the default root lives on. **This attempt does not touch the helper, but the release adds a caller** for the catalogue sidecar (`bridge.py:1623`) and the per-provider reading/stamp sidecars (`:1210`, `:1241`), so the surface this reservation covers grew. | `developer` | `tempfile.mkstemp` or `O_EXCL\|O_NOFOLLOW`, or a fail-closed check on the parent's mode |
| `IT-04` | Low | A child's stdout is buffered with no byte cap, and no cap bounds the number or length of catalogue models (`RS-472`). The new reload makes the *read* tier serve that unbounded list to five datalists instead of one, so the rendering cost of an unbounded catalogue is now paid five times per click. | `developer` | a cap on the child's output and on the catalogue's entries |
| `IT-05` | Low | Four spawn seams stay bare-name (`RS-473`). Unchanged. | `developer` | the next release |
| `IT-06` | Low | The sandbox's `git` seam passes `minimal_env()` and carries no `GIT_TERMINAL_PROMPT`; both seams still let `~/.gitconfig` run a credential helper (`RS-474`, `bridge.py` sandbox seam). Unchanged. | `developer` | any new git child |
| `IT-07` | Low | Operator-absolute paths and the operator's user name in tracked carriers. Across `c9d96be..05d4156` the added lines carry `/mnt/c/DEV/AcpGenerator` on **16** lines and `/home/mike` on **2** (`docs/plans/run-054582fed0fe-contributions-2.md`), the latter being a personal identifier in a tracked file. The fifth attempt's eight files add **0** such lines, so this attempt neither worsens nor repairs it. | `documentalist` | the next carrier pass states relative paths and `~/` |
| `IT-12` | Low | `retargetCatalogue` builds `data-route` by unencoded concatenation (`app.js:568`) and the attempt's own token row pins that exact string as the expected shape (`tests/test_web_launch.py:146-152`). No fetch reads the attribute today (`app.js` consumers: none; census rows only), and `kind` is confined to a `<select>`'s options, so this is a latent seam, not a live injection. | `developer` | the attribute is encoded at write time, or a row asserts every `data-route` value percent-encodes its segment |
| `IT-14` | Medium | The **working text** `spec/orchestrator_gui.md` has not absorbed the authority's amendment: the authority's `R-OG-8.1` names "the catalogue refresh of R-OG-20.5" and requires that "the set of mutating routes the served tier declares equals this clause's list in both directions" (`old_spec/acpgen_and_monitor.spec:4569-4581`), while `spec/orchestrator_gui.md:396-402` names neither the catalogue refresh nor the bidirectional equality, and still measures the obligation by a **token** no route mints (`R-OG-10.7`). The delivered code meets the obligation (`server.py:109`, `:1899-1902`) and the enumeration is enforced by `tests/test_web_security.py:141-159`, but a developer reading the component clause does not learn that an eighth mutation reddens. | `spec_specialist` | the working text's `R-OG-8.1` carries the authority's enumeration and equality sentence, and the gate re-runs at the new blob |
| `IT-15` | Medium | A security-relevant row claims an enumeration it does not perform: `tests/test_web_hygiene.py:357-361` is named "the script reaches only the three documented endpoints" but asserts three substrings present and one absent, while the shipped script reaches eight fetch targets - `/api/runs` (`app.js:84`), `/api/flows` (`:355`), `/api/ollama/models/…` (`:384`), `/api/catalogue/…/action` (`:399`), `/api/providers/…` (`:424`, `:487`), `/api/runs/…/control` (`:440`), `/api/catalogue/…` (`:545`), `/api/runs/…/transcript` (`:629`). The claim was already false at the release base and this attempt adds a second call site to `/api/catalogue/…` without fixing it: the row cannot falsify the property its name states. | `tester` | a row reads every `fetch` target out of the shipped script, compares the set with a declared allowlist, and a planted ninth target reddens it |
| `IT-16` | Low | The `F27` row makes document text an **import operand**: `collected()` resolves `unittest.TestLoader().loadTestsFromNames([f"tests.{module}"])` (`tests/test_carrier_figures.py:215-218`) over module names parsed out of three documents (`RUNNER_FIGURE`, `:1099-1103`, read at `:1127-1135`). The name is regex-constrained to `tests\.[a-z0-9_]+` and importing executes only code already in the tree, so the privilege gained is nil - but the seam means a document edit can change what a test imports, and no row states that bound. | `tester` | the row asserts the module-name set it will import before importing it, or the figures are compared without loading modules |
| `IT-17` | Low | `R-A-62` says the catalogue read "SHALL use one child process per agent and **per load**" (`old_spec/acpgen_and_monitor.spec:1462-1464`), wording that invites a load-time spawn, while `R-A-58` forbids an unconfirmed mutating route and the delivered code reads the stored sidecar on every load and spawns only on the confirmed refresh (`backends.py:101-112`; `bridge.py:1650-1664`). The code chooses the safer reading; the clause should say so, or a later landing can spawn five children from five new `GET`s. | `spec_specialist` | `R-A-62` states that the listing child runs only on the confirmed refresh and a load spawns nothing |
| `IT-18` | Medium | The `agents/itso.md` §6 pin was **not** executed for the fourth review's blocking finding: the authority's last requirement id is `R-A-62` (`tests/support/contracts.py:129`) and no `R-A-63`…`R-A-66` exists in `old_spec/acpgen_and_monitor.spec`, although that review handed four rules over - so the class `IT-08` belongs to is still not written as a requirement, and the next implementation reads nothing about vendored closures at its spec gate. The same applies to `R-A-67` below. | `spec_specialist` + `team_lead` | the proposed rules land through the approval gate, `LAST_REQUIREMENT` moves, and the spec gate re-runs before the next implementation reads the spec |
| `IT-13` | Low | The unpinned build tool of the release (`RS-507`). Unchanged by this attempt. | `developer` | the build closure is pinned |

## (e) What blocks the release, in `dev` terms (advisories, not questions)

- **`A-1` - the verdict is withheld and the release may still proceed in this phase.** Rule 10 of `agents/team_lead.md` and `docs/tasks/run-054582fed0fe-decisions.md:769` (`RS-517`) keep `IT-08` and every reservation above recorded, owned and non-blocking for the step and the delivery. The console merges on the tester's and the ITSO's *recorded* reviews, not on a green one.
- **`A-2` - `IT-08` withholds the release in `prod`, and only a lock move closes it.** No code change in this cycle can: the fix is a `certifi` version carried by the `pip` wheel the lock pins. `RS-506`'s condition should be restated as `IT-19` proposes, so the Critical cannot close on a proxy.
- **`A-3` - the `IT-18` pin is owed before the next landing touches this class.** The wording this review hands to the `spec_specialist`, in the form `agents/itso.md` §6 requires:

> **`R-A-67` (the lock's vendored closure is enumerated and consulted).** Every distribution a lock file pins SHALL be consulted under its own version **and** for every third-party library the pinned wheel vendors, and that subtree SHALL be read from the resolved artifact rather than assumed absent. Where a vendored library falls inside a published advisory's affected range, the lock SHALL NOT be reported clean, and the consultation record SHALL name the identifier, the vendored version and the fixed version. *Check:* the record carries one row per pinned distribution naming each vendored library and its version as read from the pinned artifact; a planted wheel whose vendored library is inside a known range reddens the row that compares the record with the artifact, while a tree with no vendoring stays green.

- **`A-4` - the two `spec/` clarifications owed at the same gate** (`IT-14`, `IT-17`): the working text's `R-OG-8.1` SHALL carry the catalogue refresh and the sentence "the set of mutating routes the served tier declares SHALL equal this clause's list in both directions, so a route added without a clause or a clause without a route reddens"; and `R-A-62` SHALL state that the listing child runs on the confirmed refresh only, a load reading the stored sidecar and spawning nothing.
- **`A-5` - no release-blocking defect was introduced by this attempt.** The two script functions, the three rows and the seven carriers are, on this evidence, security-neutral to supportive: they close `R-OG-20.5`'s reload limb and add no sink, no route, no dependency and no secret. The remaining exposure of this release is the one the fourth review named (`IT-08`), the wider surface the same unsafe writer now covers (`IT-03`), and the two controls that state more than they measure (`IT-15` here, `IT-18` above).
