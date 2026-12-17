# Task: orchestrator GUI v2.6.0

## User-visible changes

The [working specification](../../spec/orchestrator_gui.md) asks for a model
combo box fed by each agent's catalogue and an optional model per role
(R-OG-20.5 to R-OG-20.7), a task branch created before the first step of every new
request (R-OG-21), controls that work on every page, an automatic usage reading on
each load of the Providers page, and pages with no horizontal scrollbar (R-OG-22,
R-OG-17.1). The release version is `v2.6.0`. This run implements it on branch
`task/orchestrator-gui-v2.6.0`, base `c9d96be`, phase `dev`
(`agents/team_lead.md` rule 10: nothing blocks, so every open point is a
reservation in [`run-054582fed0fe-decisions.md`](run-054582fed0fe-decisions.md)).

## Governance landings

Three role profiles were rewritten on the operator's own authorisation of
2026-12-09, in one commit that **precedes this branch's base**: `3f29e34`
(`agents/product_designer.md`: runnable, measured results, the existing baseline
first, a generic-interface check; `agents/tester.md`: section 1b, a census of
every control and a paired plant; `agents/team_lead.md`: rule 6, the pre-check of
operator decisions is a gate). This release inherits them and writes neither file
(`F11`): the one profile change inside the range is `eafc0f4`, another client's
commit which rewrote `agents/tester.md`'s and `agents/dba_dwh_specialist.md`'s
Oracle sentence at 14:50, mid-run - recorded, not reverted (`RD-498`, `RS-433`),
and bounded by the row `tests/test_release_docs.ProfileOutOfScopeTests`.

## What this run delivers

Thirteen increments, in the operator's priority order, the eleven findings the
review of the first attempt returned, the nine the review of the second
attempt returned at `936eadc` (`F12`…`F20`, [section 4 of that
review](../plans/run-054582fed0fe-review-2.md) and the section "This attempt:
F12…F20" below), and the three the third review returned at `1bf8b33` (`F21`…`F23`,
[that review](../plans/run-054582fed0fe-review-3.md) and the section "The third
review: F21…F23" below). Each increment is one commit on the branch and states the
clause it closes; the second attempt **fixed** what the first review measured and
the third what the second measured, so no increment is renumbered and no behaviour
already accepted moves. The fourth attempt closes the three findings of the third
review and completes the four increments the validation left owing evidence -
`W4`, `W5`, `W8` and `W10` - without adding one. The fifth attempt closes the three
findings of the fourth review (`F24`…`F26`, [that
review](../plans/run-054582fed0fe-review-4.md) and the section "The fourth review:
F24…F26" below) and re-states every figure they move, without adding an increment.

| # | Increment | Clause | State |
| --- | --- | --- | --- |
| `W0` | Control census in the suite | `R-OG-22.4` | delivered, and its three plants now run the census function itself (`F9`) |
| `W2` | The provider cards' controls act | `R-OG-22.1`, `22.2` | delivered, and every verb has an acceptance row (`test_web_provider_verbs`, `F5`) |
| `W3` | Wrapping and reflow | `R-OG-22.3` | delivered, the planted `nowrap` now going through the scan (`F9`) |
| `W4` | Automatic usage read | `R-OG-17.1` | delivered, and the per-provider form record is written (`F6`); every child of the read resolves through one resolver (`F16`, and its own row is `test_web_usage.ShippedResolverTests`, which drives the shipped function rather than the module-wide patch); the read a load starts is the reading the page renders (`test_web_usage.JoinedRenderTests`) and no timer fires (`test_web_usage.NoTimerTests`) |
| `W5` | Measured catalogue and combo box | `R-OG-20.5`, `R-A-62` | delivered: the posted value is refused at the launch (`F1`), the child's exit status is recorded (`F2`) and it is spawned by its absolute path (`F3`); the served Refresh reply carries the measured list (`F13`) and a failed read keeps the previous catalogue (`F14`); every step's model list, reading time and Refresh name **that step's** agent (`F21`, `test_web_launch.CatalogueTests.test_each_step_names_its_own_agent_and_no_step_the_first_one`), the one default reloads that list and retargets that Refresh on every step it writes (`F24`, `test_web_launch.ApplyToAllTests.test_the_default_reloads_each_step_s_own_catalogue`), and each list-less outcome states its own sentence (`F23`, `test_web_launch.ListingChildTests.test_every_listing_outcome_carries_its_own_sentence`) |
| `W6` | A role's own pair, recorded and shown | `R-OG-20.7` | delivered, the client that cannot receive a pair included (`F15`) |
| `W7` | The closed "Models per role" section | `R-OG-20.6` | delivered, and the design corpus carries its two component rows (`F17`) |
| `W9` | Stop never pending; every card explains itself | `R-OG-16.5`, `12.8` | delivered, and the three executable tables name one executable per client (`F18`) |
| `W8` | A task branch per request | `R-OG-21`, `R-A-61` | delivered: `git check-ref-format --branch` runs as the clause names it (`F4`), the concurrency limb is two real creations, the window's Branch field reaches the service (`F12`), and **the console's own call** is driven from `main()` against a stub repository (`test_orchestration_task_branch.ConsoleWiringTests`, `F22`'s third limb) |
| `W1a` | The authority write | `S1-50`…`S1-56`, `R-A-61`, `R-A-62` | delivered |
| `W1b` | Re-pin | the pin pair | delivered; `pins.verdict()` = `pinned` |
| `W1c` | The UTF-8 questions block | `R-A-24`, `S1-54` | delivered |
| `W10` | Carriers and the gate | this note, the release record, `CHANGELOG`, the register | delivered: the `v2.5.0` record is restored, this release's counts live in its own carriers and the floor is stated as the floor (`F7`, `F8`); both carriers now carry resolving anchors, the census prints the verdict word beside the count, and the seven-row usage table is regenerated from the tree (`F19`, `F20`); the as-built record's figures are read back from the tree (`F17`, `tests/test_design_asbuilt.FigureClaimTests`), the two carrier claims `F19` corrected have a row (`tests/test_carrier_figures.AttributionTests`, which reads the clause beside the module since `F26`), the four anchor counts are **regenerated** rather than restated (`tests/test_carrier_figures.AnchorCountTests`), the operator-decision tally is one figure in all three carriers (`tests/test_carrier_figures.DecisionTallyTests`, `F25`), and this note carries "How to try them" and the operator-decision tally below |

## The findings of the first attempt, and the row that closes each

The review of this branch at `85eed1b` returned eleven defects, each one an
instance of a class the plan's own §9 names (`F1`…`F11` of
[the review](../plans/run-054582fed0fe-review.md)). None was a closed decision, an
advisory or a withheld verdict, so each is fixed here rather than accepted.

| Finding | Clause | The fix, and the row that proves it |
| --- | --- | --- |
| `F1` | `R-OG-20.5`, `D.19` | `bridge.launch` refuses a posted pair against the measured catalogue with `400` naming the model and no child and no run; `test_web_launch.LaunchSpawnTests` (three rows, one for a role pair, one unmeasured-catalogue control) |
| `F2` | `R-A-62` | the listing child's `returncode` is recorded as `exit_status`, and a non-zero exit writes no list and keeps the previous catalogue; `test_web_launch.ListingChildTests` |
| `F3` | `R-A-62` | the child is resolved to an absolute executable (regular file, no group/other write bit) and spawned by it; the same class, three rows and a `nt` skip for the POSIX mode limb |
| `F4` | `R-A-61` | `git check-ref-format --branch` runs before the fetch, the predicate refuses `task/a.`, `task/a//b` and `task/a/.b` before any child, and the concurrency row is two real creations over a store; `test_orchestration_task_branch` (four rows) |
| `F5` | `R-OG-22.1`, `22.2` | eighteen rows through `bridge.handle` asserting the request, the sidecar, the single `audit` row and the card, plus the service-absent sentence: `tests/test_web_provider_verbs.py` |
| `F6` | `R-OG-17.1` | the per-provider record of the three forms, measured here, one row per card, in this note and in the release document |
| `F7` | plan `W10` | the `v2.5.0` note and release record are restored byte for byte, this release's counts are the `v2.6.0` carriers, and `test_carrier_figures.ShippedRecordTests` reads both files back from `c9d96be` |
| `F8` | plan `W10` | the floor is `Ran 1959`, last measured at `v2.5.0`; this release's verdict is **owed**, stated as owed in both carriers and in the register - no borrowed `Ran` |
| `F9` | `R-OG-22.4` | the census is one function (`unbound_controls`), the plants are handed to it, `VERBS_BY_ROUTE` is compared with the route table both ways, and the planted `nowrap` runs the scan |
| `F10` | `R-OG-20.5` | the catalogue kind is checked against the closed set `backends.CATALOGUE_KINDS` on the read and the write path, with a planted `..\..\` kind answering `400` |
| `F11` | plan §1 | a row asserts both out-of-scope profiles are unchanged, with `eafc0f4` named as the recorded exception (`RD-498`): `test_release_docs.ProfileOutOfScopeTests` |

## Authority blob pin

| | `HEAD` | sha256 | lines |
| --- | --- | --- | --- |
| Earlier pin | `9d3c7fb` | `2d27b80575d835c31dd1a175b23653b12498ddcb90a58a8d5e5c7cf8331df192` | 4702 |
| The `S1-49` pin | `1264d59` | `6bb59f0ad9bcd112d4c2e3d49e4a47c17d3a8933d11c2d72a2e1a20649a60bf4` | 4709 |
| This release's write (`S1-50`…`S1-56`) | `2bdbf77` | `9e9abeb0293596afdc914b4c06a7671f1161342d77f1babf4658deba33190116` | 4993 |
| This release's pin (`W1b`) | `orchestration/pins.py` names `2bdbf77` and the blob above | — | — |

The blob differs from the `S1-49` pin, so the specification gate and the ITSO
verdict are owed at the new blob before the next landing; no earlier verdict
carries over to it. The pin was measured with `git show 2bdbf77:old_spec/
acpgen_and_monitor.spec | sha256sum` and `| wc -l`, on the committed text and
never on the disk.

## The census of this run

This host is Linux over 9p with CPython **3.14.10**, no `pytest` and no Oracle
driver, and mode bits that read `777` whatever a file says. The discover-level
reading of this worktree is **a census, never a verdict** (`RD-481`, `RS-400`);
the verdict is the gate interpreter's, and it is **owed** for this release.

**What this table covers** (`RD-514`, closing `RS-436`): the modules the `v2.5.0`
census read, plus the one this release adds (`test_web_provider_verbs`). It is not
the whole tree - `tests/` carries **73** modules, and the 28 this table does not
name are the acpgen and host families, whose readings belong to the whole-suite
discovery recorded in [the register](run-054582fed0fe-decisions.md)'s §14 - so no
row here claims to be the tree's.

Per module, one process each (`python3 -m unittest tests.<module> < /dev/null`),
because a discover-level number answers one figure for two different causes.
**Every counted row below is regenerated by a row of its own**
(`tests/test_carrier_figures.CensusTableFigureTests`, `RV-5`): it parses each
``| `test_x` | N OK |`` row, compares `N` with the module's own `def test_` census
**and** with what the runner collects, and reads the verdict word beside the count
(`census_verdicts()`, `F20`), so a changed digit or a module that prints `FAILED`
reddens instead of drifting.

### The 3.14.10 census

| Module | reading | Cause | Id |
| --- | --- | --- | --- |
| `test_acpgen_hub_uniqueness` | 29 OK | collects and passes | n/a |
| `test_acpgen_snapshot` | 24 OK | collects and passes | n/a |
| `test_carrier_figures` | 49 OK | `+4` for the verdict word the census row now reads, the per-document anchor row and the regenerated usage table (`F20`); `+5` in the fourth attempt for the anchor-count row and the two `F19` attribution rows; `+4` in this attempt for the operator-decision tally row (`F25`) and the row that compares a carrier's `Ran N` with the runner (`F27`), the per-clause attribution being a rewrite of `AttributionTests` and adding no row (`F26`) | n/a |
| `test_design_asbuilt` | 36 OK | collects and passes; `+5` in this attempt for `FigureClaimTests`, which reads every `path:line` and every `Ran N` of the as-built record back (`F17`, `F22`) | n/a |
| `test_design_checklist` | 52 OK | collects and passes | n/a |
| `test_orchestration_choices` | 33 OK | `+2` for `R-OG-20.7`'s incapable client, at the predicate and at the command line (`F15`) | n/a |
| `test_orchestration_component_version` | 20 OK | collects and passes | n/a |
| `test_orchestration_delivery` | 11 OK | collects and passes under its package name (`python3 -m unittest tests.test_orchestration_delivery`); as a bare module (`cd tests && python3 -m unittest test_orchestration_delivery`) it fails with `ImportError` on `orchestration`, so `RS-395` stays open (`F19`) | n/a |
| `test_orchestration_delivery_stale` | 2 OK | collects and passes | n/a |
| `test_orchestration_dev_force` | 4 OK | collects and passes | n/a |
| `test_orchestration_heartbeat` | 5 OK | collects and passes | n/a |
| `test_orchestration_increments` | 4 OK | collects and passes | n/a |
| `test_orchestration_lessons` | 3 OK | collects and passes | n/a |
| `test_orchestration_module_manifest` | 7 OK | collects and passes | n/a |
| `test_orchestration_monitor_follow` | 8 OK | collects and passes | n/a |
| `test_orchestration_monitoring_gui` | 6 OK | collects and passes | n/a |
| `test_orchestration_no_stdin` | 7 OK | collects and passes | n/a |
| `test_orchestration_phase` | 32 OK | collects and passes | n/a |
| `test_orchestration_phase_migration` | 20 OK | collects and passes | n/a |
| `test_orchestration_plan_file` | 4 OK | collects and passes | n/a |
| `test_orchestration_questions` | 45 OK | collects and passes | n/a |
| `test_orchestration_redaction` | 42 OK | collects and passes | n/a |
| `test_orchestration_state` | 17 OK | collects and passes | n/a |
| `test_orchestration_task_branch` | 34 OK | `+10` for `R-A-61`'s child and its two-creation row (`F4`) and for the served Branch field with the `git` child's environment (`F12`, `F16`); `+2` in this attempt for `ConsoleWiringTests`, the console's own call driven from `main()` (`F22`) | n/a |
| `test_orchestration_transcripts` | 63 OK | collects and passes | n/a |
| `test_release_docs` | 24 OK | `+3` for the out-of-scope profile rows (`F11`) | n/a |
| `test_spec_authority` | 6 OK | collects and passes | n/a |
| `test_spec_blob_pin` | 23 OK | collects and passes | n/a |
| `test_spec_truthup` | 44 OK | collects and passes | n/a |
| `test_v250_floor` | 3 OK | collects and passes | n/a |
| `test_web_choices` | 7 OK | collects and passes | n/a |
| `test_web_controls` | 19 OK | `+6` for the one census function and its plants (`F9`) | n/a |
| `test_web_hygiene` | 48 OK | collects and passes; the planted `nowrap` now runs the scan (`F9`) | n/a |
| `test_web_launch` | 64 OK | `+6` for the combo box's rows, the refusal by name and the four listing-child outcomes; `+4` in the fourth attempt for the per-step catalogue pair and the two `F23` sentence rows; `+1` in this attempt for the one default, which reloads the list and retargets the Refresh of every step it writes (`F24`); net `+8` at v2.9.4's default-model-and-project landing (`R-OG-67`, `R-OG-71`): one renamed to assert the provider default is accepted rather than refused, and eight new for reject-not-clamp across the three pickers, the catalogue payload's own default, and the add-project echo/confirm flow | n/a |
| `test_web_limbs` | 14 OK | collects and passes | n/a |
| `test_web_pages` | 39 OK | collects and passes | n/a |
| `test_web_profiles` | 24 OK | collects and passes | n/a |
| `test_web_provider_verbs` | 18 OK | the census of `R-OG-22.1`'s verbs, added by this attempt (`F5`) | n/a |
| `test_web_providers` | 34 OK | collects and passes | n/a |
| `test_web_read_api` | 45 OK | `+1` for the served `400` on a catalogue kind (`F10`) | n/a |
| `test_web_reader` | 26 OK | collects and passes | n/a |
| `test_web_routes` | 34 OK | collects and passes | n/a |
| `test_web_themes` | 12 OK | collects and passes | n/a |
| `test_web_transcript` | 32 OK | collects and passes | n/a |
| `test_web_usage` | 63 OK | `+4` for the automatic read, its throttle and its two sources; `+8` in this attempt for the joined render, the no-timer scan and the shipped resolver (`F22`) | n/a |

The **floor** is `Ran 1959`, `OK (skipped=6)`: the reading the `v2.5.0` gate printed
for `-m unittest discover -s tests` **on the gate interpreter** - Windows 11 over
NTFS (`C:\`), CPython **3.14.10**, three samples of 228.742 s, 200.420 s and
202.667 s, each a sample and none a bound. The host of every other figure above is
this one - **Linux over 9p** (`6.18.33.2-microsoft-standard-WSL2`), CPython
**3.14.10**, `sqlite3` 3.54.1, no `pytest`, no Oracle driver, mode bits reading
`777` whatever a file says - and every one of them is a command of this note: the
census rows are `python3 -m unittest tests.<module> < /dev/null`, one process per
module, and the floor is the literal re-read by
`python3 -m unittest tests.test_v250_floor`. **This release's verdict at the gate
interpreter is owed** - it has not been read there, and this document borrows no
figure for it (`F8`, `RD-495`, `RS-409`). The floor module
carries the figure as `FLOOR = contracts.SUITE_FLOOR` beside
`self.assertEqual(FLOOR, 1959, "the floor is the release's own count")` - quoted
by its declarations rather than by a line number (`RV-9`).

This worktree is Linux over 9p with CPython 3.14.10, no `pytest` and no Oracle
driver: its discover-level reading is **a census, never a verdict** (`RD-481`,
`RS-400`), and the reading is recorded in this run's register
([`run-054582fed0fe-decisions.md`](run-054582fed0fe-decisions.md)) rather than
stated here as a release figure.

## This attempt: F12…F20

The review of the second attempt returned **nine** blocking findings against
`936eadc` ([its §4](../plans/run-054582fed0fe-review-2.md)). All nine are fixed in
commit `c11037e`. Six of them carried a row that reddens when its fix is removed;
`F16`, `F17` and `F19` carried a **claim** rather than a row, which is what `F22`
of the third review measured, so this attempt adds the row to each of those three
and the sentence each row proves is the narrowed one it now states.

| Finding | Clause, plan | The defect, in one sentence | The fix | The row that proves it |
| --- | --- | --- | --- | --- |
| `F12` | `R-OG-21.1`, `W8` | the launch row dropped the Branch field at the served tier, so `21.1`'s "or from a Branch field" limb acted on nothing. | `orchestration/web/server.py:1946-1947` forwards `branch` (`request["branch"] = payload.get("branch")`), so the field feeds the operand `--branch` feeds. | `tests/test_orchestration_task_branch.py:553` `LaunchFieldTests.test_the_field_s_value_reaches_the_service_request` - the request the tier sends, with a no-branch control - plus `:594` `test_the_window_shows_the_sentence_the_command_line_prints` and `:616` `test_the_same_sentence_is_what_the_service_answers` |
| `F13` | `R-OG-20.5`, `W5` | the served answer to "Refresh models" carried no `catalogue`, so the click blanked the list and its reading time instead of filling them. | the reply's fixed key list forwards `catalogue` and `kind` beside the six keys it already carried (`orchestration/web/server.py:1971-1972`). | `tests/test_web_launch.py:574` `CatalogueTests.test_the_refresh_reply_carries_the_measured_list_and_its_time` |
| `F14` | `R-A-62`, `F2`, `W5` | a read that failed without a status was indistinguishable from "no listing command", so it wrote an empty catalogue over a measurement and every model the field still offered was refused afterwards. | `listing_reading` answers `(models, exit_status, outcome)`, and `agent_catalogue` keeps the stored measurement through `_kept_catalogue` (`orchestration/bridge.py:1627`, called at `:1606`). | `tests/test_web_launch.py:1014` `ListingChildTests.test_a_child_that_never_answers_keeps_the_previous_catalogue`, `:955` `test_an_absent_executable_keeps_the_previous_catalogue`, `:969` `test_an_answer_with_no_model_keeps_the_previous_catalogue`, `:982` `test_a_kind_with_no_listing_command_does_not_erase_a_measurement` |
| `F15` | `R-OG-20.7`, `W6`, `RD-479` | the client that cannot run a role on another model had neither code nor row, so the clause's disabled limb was asserted nowhere. | `orchestration/state.py:97` carries `ROLE_PAIR_CAPABLE`, `:104` `role_pair_refusal()`, `:378` refuses such a pair in `resolve_role_choices`, and the launch form renders the incapable client's option and that role's model field disabled with **one** reason sentence. | form limb `tests/test_web_launch.py:1209` `RoleSectionTests.test_a_client_that_cannot_receive_a_pair_has_the_role_disabled`; command line `tests/test_orchestration_choices.py:371` `RoleChoiceTests.test_a_client_that_cannot_receive_a_pair_is_refused_not_ignored` and `:391` `test_the_command_line_refuses_that_pair_in_one_error_line`, driven through `main()` |
| `F16` | plan `W4`, `R-A-62` | the usage probe, "Test" and `git` still spawned bare `PATH` names, and `git` was handed the whole environment. | one resolver, `orchestration/bridge.py:1480` `spawnable_executable`, for every child of the tier - the probe at `:1139` and the provider action at `:1747` - and `git` at `orchestration/delivery.py:332` through the same resolver with the closed environment of `:66` `git_environment()`. | `tests/test_web_usage.py:232` `ProbeEnvironmentTests.test_the_argv_is_the_resolved_executable_and_the_status_command`, `:242` `test_an_unresolvable_command_spawns_nothing`, `:250` `test_a_file_named_like_the_client_beside_the_service_is_not_run`, `:451` `ProviderActionTests.test_an_unresolvable_cli_is_refused_before_any_spawn`; `tests/test_orchestration_task_branch.py` `GitChildTests`; and, added for `F22`, `tests/test_web_usage.ShippedResolverTests` - the **shipped** `spawnable_executable` read back from a stub executable, which the module-wide patch above had hidden - a bare name resolved to its absolute file, an unknown name to nothing, and a group-writable file refused |
| `F17` | plan `W5`…`W7` | the design corpus had not moved, and its own commands refuted it. | the as-built record, the component inventory, `COMPONENT_NAMES` and two guidance sentences move in the same commit (figures below). | `tests/test_design_asbuilt.py` `DerivationTests` and the fence trace, and `tests/test_design_checklist.py:753` `test_component_names_equal_the_declared_set`; and, added for `F22`, `FigureClaimTests` - every `path:line` anchor and every `Ran N` the as-built record states, read back from the tree and from the runner, with a line moved forty on and a count cut as its plants |
| `F18` | `R-OG-12.8`, `RD-517` | `PROVIDER_MODEL_COMMANDS["google"]` spawned `antigravity` while the card detected `agy`, so the card read "installed" and its "Test" spawned nothing. | one literal, `orchestration/web/views_json.py:205` `PROVIDER_EXECUTABLES`; `PROVIDER_CLI_NAMES` at `:221` and `PROVIDER_ALIASES` derive from it, and `bridge`'s two argv tables take `argv[0]` from it. | `tests/test_web_usage.py:1091` `ClosedSetTests.test_the_three_tables_name_one_executable_per_client` |
| `F19` | plan `W10`, §9 row 13 | two carriers stated what the tree denies: the census row claimed `test_orchestration_delivery` "passes standalone", and the release record attributed `R-OG-20.7` to a module with no role row. | both sentences are corrected **in the carriers, not in the code** (`RD-532`), and each carrier now states an anchor that resolves. | `tests/test_carrier_figures.py:564` `CitationAnchorTests.test_each_document_cites_at_least_one_anchor`, this note's own census row below, and, added for `F22`, `AttributionTests` - the delivery module's row states the invocation that passes, and no carrier pairs `R-OG-20.7` with a module carrying no role row |
| `F20` | plan §9 rows 3-5 | ten rows of the class `F9` was meant to close could not fail for what they claimed. | one paired control each, its plant handed to the **shipped** function, never an inline copy (`RD-531`). | `tests/test_web_controls.py:474` (the allowlist control now runs `unbound_controls(planted, allowlist=…)`), `tests/test_web_hygiene.py:134` `scroll_carriers` in one scan, `tests/test_web_launch.py:505` `test_a_picker_without_a_reason_is_not_disabled` (both halves declared, not host-dependent), `tests/test_web_provider_verbs.py:151` (the card change on the projection **and** on the rendered sentence), `tests/test_web_providers.py:60` `secret_shapes` with four plants, `tests/test_release_docs.py:325` (one path at two revisions), and `tests/test_carrier_figures.py:807` beside `:571` (the verdict word, the per-document anchor, the seven-row usage table) |

**`F14`'s outcome split, widened by `F23`.** `listing_reading` names seven
outcomes - `LISTING_NO_COMMAND`, `LISTING_UNRESOLVED`, `LISTING_FAILED`,
`LISTING_TIMEOUT`, `LISTING_EMPTY`, `LISTING_STATUS` and `LISTING_ANSWERED` - and
the outcome, never the mere absence of a list, decides: a non-zero status, a child
that could not be started, one that never answered, an unresolvable executable and
an answer naming no model all keep the stored measurement **with its reading
time** and record why, writing no byte; only a listing that answered, or the
agent's own configuration file, writes a catalogue. The three list-less failures
now say three different things, which is `F23`'s whole point: a timeout is not an
answer. An agent that genuinely lists zero models therefore cannot erase a
previous reading either: that is the reading of `R-A-62` this build chose, and it
is the reopen condition of `RS-461` (`RD-526`).

**`F15`'s capability, and the reservation it keeps.** The one proxy this tree
measures is a client whose own command line selects a model
(`orchestration/state.py:97`: `vibe` and `codex`), one literal compared with the
installed set in both directions; the pairing is still **conveyed, not enforced**
(`RS-382`), and the disabled limb is the honest half of `R-OG-20.7`'s Check, not
an enforcement. No vendor was verified per installed client (`RS-462`, `RD-527`).

**`F16`: every child absolute, and `git` in a closed environment.** The probe, the
model verbs and `git` no longer resolve through `PATH` at spawn time: one resolver
names an executable this build may run, an unresolvable child is refused with one
sentence and no spawn, and a file named like a client sitting in the operator's
own checkout is not executed on a confirm-free load. `git` receives the console's
own allowlist plus `GIT_TERMINAL_PROMPT=0` (`orchestration/delivery.py:66`), so a
`GIT_AUTHOR_*`, a `GIT_SSH_COMMAND` or a credential helper in the parent's
environment is not handed to it (`RS-463`).

**`F17`: the corpus move, with its figures.** `docs/design/as-built/launch-surface.md`
is re-measured against this build: `render_launch_page` at
`orchestration/web/server.py:744`, the picker group `id="step-picker"` at `:854`,
`id="launch-phase"` at `:908` and `id="launch-result"` at `:935`, where the record
had `:670`, `:722`, `:744` and `:767`; its shipped half now prints `Ran 83` for
`python3 -m unittest tests.test_web_launch tests.test_web_controls`, where the row
it replaced printed a figure for a different module pair
(`tests.test_web_launch tests.test_web_themes`) that the increments have since
outgrown. `docs/design/component-inventory.md` gains `role-pairs` (`:84`)
and `role-model-section` (`:85`), 40 rows → **42**, and `COMPONENT_NAMES`
(`tests/test_design_checklist.py:155`) 40 → **42** - 39 at the base `c9d96be` -
and `docs/design/interaction-guidelines.md`'s focus and target sentences now name
`summary`, the control of `R-OG-20.6`'s section. `docs/design/interaction-guidelines.md`
§6.1 still quotes five stale `app.js` line numbers, a class of the same family
outside the two sentences the finding names: carried as `RS-464` (`RD-529`).

**`F18`'s single literal.** `orchestration/web/views_json.py:205` holds one
executable per provider; the detection names (`:221`) and the aliases derive from
it, and `orchestration/bridge.py`'s two argv tables index it rather than restating
it. The Google card therefore detects `agy` and its "Test" spawns `agy`, and a
fourth table cannot be left behind because there is no fourth list to move.

**`F19`'s two corrections.** (a) This note's census row for
`test_orchestration_delivery` no longer says it "passes standalone": it passes as
`python3 -m unittest tests.test_orchestration_delivery` (**Ran 11**, `OK`) and
fails as `cd tests && python3 -m unittest test_orchestration_delivery`, which
raises `ImportError: No module named 'orchestration'` in one collected test, so
`RS-395` stays open (`RD-470`, `RD-532`). (b) The release document attributes
`R-OG-20.7` to `tests/test_orchestration_choices.py` and
`tests/test_web_launch.py`'s `RoleSectionTests`, the two modules that carry its
rows, and never to `test_web_choices`, which carries no role row. The suite figure
of both carriers keeps the provenance it is read on: `Ran 1959` is the gate
interpreter's own reading, and every other figure here is a command of this note
on the host named above.

**`F20`'s ten rows, and the two figures that had none.** Each named row now runs
the shipped function on a plant it hands in, so a mutant reddens it; the census
row reads the verdict word as well as the count (`census_verdicts()`), so a
`FAILED` module cannot satisfy an `OK` row; the citation sweep is per document as
well as aggregate, which is what the anchors above satisfy; and the seven-row
usage table is regenerated from `bridge`'s own tables by
`tests/test_carrier_figures.py:607` `UsageFormTableTests`, one row per card in the
card order (`RD-531`).

## The third review: F21…F23

The review of the third attempt at `1bf8b33` returned three defects
([§4 of that review](../plans/run-054582fed0fe-review-3.md)), and the validation of
the release confirmed them and added what they left out: two `Check` limbs proved
by their parts only, and three of this release's own row claims that did not
redden. All three are fixed in this attempt, each with the row that goes red when
its fix is removed, and the four increments whose evidence the validation left
owing (`W4`, `W5`, `W8`, `W10`) are completed rather than renumbered.

| Finding | Clause, plan | The defect, in one sentence | The fix | The row that proves it |
| --- | --- | --- | --- | --- |
| `F21` | `R-OG-20.5`, `W5` | the five "Refresh models" buttons and the five datalists all named the form's **first** agent, so a step set to another agent showed and re-measured the wrong catalogue. | `views_json.step_agent()` resolves the agent one step shows, `render_launch_page` derives each step's catalogue, reading time, `data-agent`, `data-name` and `data-route` from it (`orchestration/web/server.py:816-848`), and `app.js`'s `retargetCatalogue()` keeps the button on the agent a person picks (`assets/app.js:557`). | `tests/test_web_launch.py` `CatalogueTests.test_each_step_names_its_own_agent_and_no_step_the_first_one` - two sidecars, the second step set to the second agent, that step's list, time and route asserted as its own, and the defect planted as a string - and `test_the_script_keeps_a_step_s_refresh_on_that_step_s_agent` |
| `F22` | plan `W4`, `W8`, `W10`, §9 rows 1 and 3 | nine rows certified fixes none of them could redden: the shipped resolver was hidden behind a module-wide patch, the as-built record's figures were asserted twice and re-derived never, the console's own `begin_task_branch` was referenced by no test, and the register's four anchor counts were three figures the documents did not carry. | a row per claim, each driving the shipped function or the console entry point on a fixture: `ShippedResolverTests` (the resolver as it ships), `ConsoleWiringTests` (`main()` on a stub repository), `FigureClaimTests` (every `path:line` and `Ran N` of the as-built record read back from the tree), `AttributionTests`, `AnchorCountTests` (the register's four counts regenerated). | the five classes named left; each carries a plant of the shape that survived before, and the anchor row is regenerated from the four documents rather than restated |
| `F23` | `R-A-62`, `R-OG-20.5`, `W5` | a listing child that never answered, one that could not be started, and one that answered with no model all took the "answered no model" sentence, so the field said the agent had answered when it had not. | `listing_reading` answers seven outcomes, the three list-less ones of them distinct (`bridge.py:1404-1405`, `:1414-1425`), and `agent_catalogue` maps each to its own sentence (`:1599-1606`): `REFUSAL_LISTING_NOT_STARTED`, `REFUSAL_LISTING_TIMEOUT`, `REFUSAL_LISTING_EMPTY`. | `tests/test_web_launch.py` `ListingChildTests.test_every_listing_outcome_carries_its_own_sentence` (one row per sentence, no two equal) and `test_a_child_that_cannot_be_started_is_not_an_empty_answer_either`; the timeout row asserts the timeout sentence and **not** the empty one |

**`R-OG-17.1`'s two unjoined limbs.** The clause's `Check` is one sentence about
two halves, and each half had rows while the join had none: the read answered
windows, and the page rendered a sidecar the test had written itself. A load's own
read is now rendered by the page (`tests/test_web_usage.JoinedRenderTests`), with
the paired control a read that found no value; and "a page load, not a timer" is
asserted on the script and on the served markup, with a planted `setInterval`
inside the read's function reddening the same scan
(`tests/test_web_usage.NoTimerTests`). No timer is added and the run list's own
poll is untouched - it is a different surface, declared exempt in
`tests/test_web_controls.py`.

## The fourth review: F24…F26

The review of the fourth attempt at `09037c0` returned three defects
([§4 of that review](../plans/run-054582fed0fe-review-4.md)), each fixable inside
the approved plan and each an instance of a class the plan's §9 names: a control
that changes an agent without reloading what depends on it, a figure one carrier
states and two deny, and a row that cannot redden for the defect it certifies. All
three are fixed here, each with its own row, and no increment is added or
renumbered.

| Finding | Clause, plan | The defect, in one sentence | The fix | The row that proves it |
| --- | --- | --- | --- | --- |
| `F24` | `R-OG-20.5`, `W5` | "Apply to all five steps" wrote an agent into four pickers with a script, which fires no `change`, so those steps kept the previous agent's datalist, reading time and Refresh - the state `F21` was returned for, reached by the one control that changes an agent without the picker. | `app.js`'s `reloadCatalogue()` retargets the step's Refresh and reloads that agent's sidecar, and `applyToAll()` calls it for every agent it writes (`assets/app.js:299`, `:308`). | `tests/test_web_launch.py` `ApplyToAllTests.test_the_default_reloads_each_step_s_own_catalogue` reads the body of `applyToAll()` - not the whole script, which is how this survived - asserts the reload follows the write, and reddens when the call is removed. |
| `F25` | `W10` | `RD-552` restated the approved plan's `W10` figure, "5 applied / 3 recorded", as though it described the delivered note, while the note and the release document both classify the operator's eight decisions one applied, three carried, three recorded and one not applicable. | the register's cell states the note's four-way tally and names the plan's pair as the figure the note **departs from**, with the reason (`docs/tasks/run-054582fed0fe-decisions.md:621`). | `tests/test_carrier_figures.py` `DecisionTallyTests.test_the_three_carriers_state_one_tally` reads all three carriers - the note's digits, the release document's words, the register's digits - and compares them per outcome; its plant restores the plan's pair. |
| `F26` | `F22` (c), `W10` | `AttributionTests` scanned a **line** for the word "never", and the release document's corrected sentence and the second attempt's defect share one: restoring the wrong attribution left the row green. | the scan judges the clause beside the module: an attribution is a module followed by a parenthesised clause list holding the id, or a module named after the id, and a mention a negation governs is the only exempt one (`tests/test_carrier_figures.py:914` for the attribution, `:950` for the scan). | the same class's plant now restores the historical attribution **with** its denial intact, on both documents that state the correction, and reddens. |

The figures this change moves are re-stated in the same commit: the two module
counts of the census below (`test_web_launch` 61, `test_carrier_figures` 49), the
same two in the release document, the as-built record's `Ran 75 tests` - and the
two carriers that quote it, the third instance of that class being one the
documentalist found and `tests/test_carrier_figures.RecordedRunnerFigureTests` now
reads (`F27`) - its `app.js` anchors, and the four anchor counts of §22.
`SUITE_FLOOR` stays at `1959` until the gate interpreter prints a new reading
(`RD-495`, `RS-409`), so no figure here is a verdict this host cannot print.

**The two independent roles.** The `tester` re-ran every check and planted each of
the three defects in a copy - the reload call removed from the default, the
attribution moved with its denial intact, the register's old tally restored - and
reported **pass with reservations**: the reload fires at the launch gesture and
reads rather than measures (`RS-512`, `RS-518`), the attribution scan reads only a
backticked module (`RS-513`, `RS-519`), no row regenerates the increment tally
(`RS-515`), and the host reaped its own `/tmp` scratch mid-run (`RS-520`). It also
showed that the two in-row plants only mutated a local string, which `RD-574`
closes: they now drive the same predicate the shipped assertion uses. The
`documentalist` found one blocking contradiction - this note and `CHANGELOG`
printed `Ran 74` for the record's shipped half where the record and the runner say
75 - plus the release document's build count and this note's census cause; all
three are corrected, and the class is closed by `RecordedRunnerFigureTests`
(`RD-575`, `F27`).

## How to try them

Every command below runs from the repository root of this branch, needs no
credential and opens no live store; the fixture root is the suite's own seeder.

```bash
# The served half, in process: nine pages, the control census, the launch form.
python3 -m unittest tests.test_web_controls tests.test_web_launch

# The automatic read: one load's read rendered by the page, and no timer.
python3 -m unittest tests.test_web_usage.JoinedRenderTests tests.test_web_usage.NoTimerTests

# The task branch of a request, through the console's own call.
python3 -m unittest tests.test_orchestration_task_branch.ConsoleWiringTests

# The carriers and the figures they state.
python3 -m unittest tests.test_carrier_figures tests.test_design_asbuilt tests.test_release_docs
```

To look at the pages themselves, seed a fixture root and serve it on loopback:

```bash
python3 -c "import sys; sys.path.insert(0, 'tests'); import support.seed_orchestration as s; s.seed('/tmp/acp-state', runs=1, running=False, questions=False)"
python3 -m orchestration web --root /tmp/acp-state --port 8099
```

Then open `http://127.0.0.1:8099/launch` for the five pickers (change a step's
agent: that step's model list and reading time follow it), `/providers` for the
seven cards, their gauges and the read a load starts, and a run's page for the
recorded branch and the `Models per role` table. The write service is the
console's own; the pages render read-only without it, with every mutating control
disabled and its reason in text (`R-OG-13.5`).

## The operator's decisions, tallied

The operator answered eight questions for this release, in the block "Decisions of
the operator for this release" of [`spec/orchestrator_gui.md`](../../spec/orchestrator_gui.md).
They are **decisions, not requirements**, so the tally below states what became of
each rather than counting them as delivered clauses: one is applied in code, three
are carried exactly as the operator left them, three are recorded with an owner,
and one is not applicable. The separate question - what the release's *request*
asks for - is the thirteen increments of the table above, not these eight.

| Decision | What became of it |
| --- | --- |
| Accents (`4bd0ee82e6c9` Q5: the questions block prints UTF-8) | **applied in code**: `W1c` implements `S1-54` - printable text in UTF-8, `C0`/`C1`/`Cf` and bidi characters still masked, 80 display columns |
| CPython 3.14.7 (`4bd0ee82e6c9` Q2, `30ab5bcbe71e` Q2) | **carried**: the gate interpreter is 3.14.10 and carries both fixes; no change was made for it |
| Degraded-store opt-in (`30ab5bcbe71e` Q3) | **carried**: host only, off by default, one `WARNING` line, refused off loopback - the state this release inherits |
| Container half (`30ab5bcbe71e` Q1) | **carried, out of the cycle**: `R-OG-14.5` and `RS-01`; no container limb is delivered |
| CISA KEV (`4bd0ee82e6c9` Q1) | **recorded with an owner**: answered in the specification instead of by a consultation; the gap stays open and reopens at the next release |
| Run completion inferred from absent rows (`4bd0ee82e6c9` Q3) | **recorded with an owner**: left as it stands, finding kept with the developer, no guard this release |
| SQLite 3.50.4 (`4bd0ee82e6c9` Q4) | **recorded, an operator host action**: upgrade to 3.54.0 or later and re-measure; the console is not changed, and this host reads 3.54.1 |
| Approval of an earlier plan (`4bd0ee82e6c9`) | **not applicable**: that plan was delivered in `v2.4.0` |

That is **1 applied, 3 carried, 3 recorded, 1 not applicable** - eight decisions,
each with the place it landed.

## Known limitations

- The rendering at 320, 768 and 1280 px is **not measured** here: `R-OG-22.3`'s
  rendering limb is the operator's hands-on preview (`RD-468`, `RS-390`), and the
  suite asserts only that no stylesheet rule forbids the wrapping that preview
  would look for.
- Six of the seven agents have no listing command on this host, so their model
  catalogue is read from the configuration file or states its reason (`RS-391`).
- Per-role model choice is **conveyed**, not enforced: the console spawns one
  agent per attempt, and no installed client runs a subagent on another model
  (`RS-382`).
- The usage read writes one sidecar on a page load: a read with one declared
  cache (`RS-383`), owned by the ITSO.
- The release's own verdict at the gate interpreter is **owed**: the floor stays
  `Ran 1959`, the reading `v2.5.0` printed there, because this host's own reading
  is a census and a floor raised to it would publish a count the gate never
  printed (`RD-495`, `RS-409`, `F8`). The carrier literals now name **this**
  release's note and record (`RD-505`), and the `v2.5.0` pair is restored to the
  figures it was published with.
- The checkout-scoped lock the plan of `R-OG-21` named is the console's own
  "another run is running" refusal, not a file held for the run's life
  (`RD-492`, `RS-410`), and a launch outside a git repository records no branch
  (`RD-491`, `RS-411`).
- Part D's `D.22`/`D.23` state the boundary of `R-OG-18`/`R-OG-19` instead of
  transcribing them, so those sections still live in the working text only
  (`RD-496`, `RS-413`).
- The ITSO verdict is **owed** at the `S1-50`…`S1-56` blob (`2bdbf77`,
  `9e9abeb0…190116`, 4993 lines): the `S1-48` verdict does not carry over
  (`RS-414`).
- The provider verbs are asserted against the stub service and the rendered card,
  never against a browser (`RS-412`).
- The three usage forms gave no value for any of the seven providers on this host,
  so no card draws a gauge (`RD-512`, `RS-444`).
- `PROVIDER_MODEL_COMMANDS` still carries seven rows: six name subcommands no
  installed client documents here, and "Test" answers their state rather than a
  count (`RD-513`, `RS-441`). The **name** each row spawns is now one literal
  (`F18`); the number of rows is unchanged.
- The incapable-client limb of `R-OG-20.7` is decided by the one proxy this tree
  measures - a client whose command line selects a model - and no vendor was
  verified per installed client (`RS-462`); the pair stays conveyed, not enforced
  (`RS-382`).
- `docs/design/interaction-guidelines.md` §6.1 still quotes five `app.js` line
  numbers the increments moved: the same class as `F17`, outside the two
  sentences the finding names, carried as `RS-464` for the next carrier pass that
  touches that section.
- The two served `F12`/`F13` rows drive the real route with
  `orchestration.web.client.request` patched, so what they prove is the tier's own
  request and reply shaping, not a socket round trip (`RS-465`, `RS-276`).

## The three usage forms, measured per provider (`R-OG-17.1`, `F6`)

One row per card, whether or not the provider is installed. Source 1 is the
provider's own status command, source 2 the data its CLI keeps on this machine,
source 3 its documented interface; measured on 2026-12-09 with the service's own
predicates (`bridge.cli_reading`, `bridge.disk_reading`, `views_json.detect_cli`).
**No provider CLI was executed for this table**: the status command of
`anthropic` is a billable turn (`RS-384`, `IT-05`) and the other six are
subcommands no installed client documents here, so running them would spend or
invent (`RD-512`).

| Provider | CLI found | Source 1: status command | Source 2: data on this machine | Source 3: interface | The form that worked |
| --- | --- | --- | --- | --- | --- |
| Anthropic (Claude Code) | `~/.local/bin/claude` | not run: `claude -p /usage` is a billable turn | `~/.claude/usage.json` absent | declined at load | none; the card states its reason, draws no gauge |
| Google (Antigravity) | `~/.local/bin/agy` | `agy -p /usage` (re-measured 2026-12-14, v2.9.1: no model call) | `~/.antigravity/usage.json` absent | declined at load | none |
| OpenAI (Codex) | `~/.local/bin/codex` | `codex app-server`, `account/rateLimits/read` (re-measured 2026-12-14, v2.9.1: no model call) | `~/.codex/usage.json` absent | declined at load | none |
| Mistral (Vibe) | `~/.local/bin/vibe`, `~/.local/bin/vibe-app-server` | `vibe-app-server`, `account/read` (re-measured 2026-12-14, v2.9.1: no model call) | `~/.vibe/usage.json` absent | declined at load | none |
| OpenRouter (OpenCode) | `~/.nvm/versions/…/bin/opencode` | `unverified`: `opencode usage` is no documented subcommand here | `~/.local/share/opencode/usage.json` absent | declined at load | none |
| Qwen Code | `~/.nvm/versions/…/bin/qwen` | `unverified`: `qwen usage` is no documented subcommand here | `~/.qwen/usage.json` absent | declined at load | none |
| Kimi Code | `~/.nvm/versions/…/bin/kimi` | `unverified`: `kimi usage` is no documented subcommand here | `~/.kimi/usage.json` absent | declined at load | none |

The card renders the source that answered and its time (`R-OG-12.4`); with no
source it states the reason and draws no gauge (`R-OG-17.3`). That is the state
of this host, recorded rather than papered over, and the reopen condition of
`RS-444`.

## The commits of this release

| Increment | Commit | What it closes |
| --- | --- | --- |
| `W0`…`W9` (first attempt) | `8c7d2d0`…`6fdb8a1` | the census, the controls, the wrapping, the usage read, the catalogue, the role pair, the closed section, the stop and the cards |
| `W1c` | `4300a75` | `R-A-24`'s four UTF-8 and display-column limbs |
| `W8` | `e0f4ba9` | `R-OG-21.1`…`21.3`, `R-A-61`, the `runs` branch group |
| `W1a` | `2bdbf77` | `S1-50`…`S1-56`, `R-A-61`, `R-A-62`, Part D's `D.17`…`D.23` |
| `W1b` | `fcd8cc5` | the pin at the new blob |
| `W10` | `85eed1b` | this note, the register, `docs/releases/v2.6.0.md`, `CHANGELOG` |
| `W4`, `W5`, `W10` re-delivered (second attempt) | `936eadc` | `F1`…`F11` of the first review, each with its row; the restored `v2.5.0` record; this note's census, findings and usage tables |
| `W4`…`W8`, `W10` re-delivered (third attempt) | `c11037e` | `F12`…`F20` of the second review, each with its row: the served Branch field, the Refresh reply, the five listing outcomes, the incapable-client limb, one resolver for every child with `git`'s closed environment, the design corpus move, the single executable literal, the two corrected carrier claims and the ten rows that now redden |
| `W4`, `W5`, `W8`, `W10` completed (fourth attempt) | the head of `task/orchestrator-gui-v2.6.0` after this landing, one commit by design (`RD-557`) | `F21`…`F23` of the third review - the per-step catalogue Refresh and datalist, one sentence per listing outcome, and the rows that now redden for the shipped resolver, the as-built figures, the attribution and the four anchor counts - plus `R-OG-17.1`'s joined render and no-timer limbs, `R-OG-21.1`'s console wiring, "How to try them" and the operator-decision tally |
| `W5`, `W10` completed (fifth attempt) | one commit on `task/orchestrator-gui-v2.6.0`, the head that carries this note | `F24`…`F26` of the fourth review - the one default's reload and retarget, the operator-decision tally as one figure in three carriers, and the per-clause attribution scan - with the module counts, the as-built figures and the four anchor counts re-stated in the same commit |
