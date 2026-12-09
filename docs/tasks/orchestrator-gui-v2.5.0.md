# Task: orchestrator GUI v2.5.0

## User-visible changes

The orchestrator console of [the working
specification](../../spec/orchestrator_gui.md), delivered in the operator's
priority order on top of `v2.4.0`:

- **one command, working actions** (`R-OG-16`): `python -m orchestration web`
  serves the page and starts the write service in its own process; `Stop`,
  `Resume`, `Retry`, rotation and launch act on the real run through one
  confirmed gesture, and a running step attempt keeps a heartbeat.
- **usage and provider controls** (`R-OG-17`, `R-OG-12.4`–`12.6`,
  `R-OG-13.3`–`13.5`): each card states its windows, its source and the time of
  the reading, and its controls act once confirmed; a control the service cannot
  reach is disabled with its reason.
- **a run as a story** (`R-OG-19`): six steps with attempt count and duration, a
  readable transcript page per step, the run's plan, and a live tail.
- **an agent and a model per step** (`R-OG-20`): a launch surface with five
  labelled pickers and one apply-to-all default, the same choice on the command
  line, the pair recorded on every attempt and shown on the run page, and a model
  the agent cannot run failing by name instead of being substituted.
- **ten themes** (`R-OG-18`): Light, Dark, two high-contrast variants, Sand,
  Slate, Forest, Ocean, Plum and Ember — chosen once, remembered, following the
  system until a choice is made.

The release version is `v2.5.0`; the version document is
[`docs/releases/v2.5.0.md`](../releases/v2.5.0.md).

## Authority blob pin

Measured with `git show <rev>:old_spec/acpgen_and_monitor.spec | sha256sum` and
`wc -l` on the **committed** text, as `AGENTS.md`'s re-pin procedure asks. One
correction against the earlier table in this note (`RF-5`): the row that read
"New pin" carried the **v2.4.0** blob and no row existed for the `S1-47` write.
Both are recorded here.

| Write | `HEAD` | sha256 | lines |
| --- | --- | --- | --- |
| v2.4.0 pin (before this run) | `c0f48f4` | `7e5988f415e5727be3d1d0b2d05c54e20497009ac2316eb4aa982f8f80adf94c` | 4554 |
| This run, `P0` — `S1-42`…`S1-46` | `7a30598` | `e3c5db54d5577dd4473f3c4b21356bd78c8318a4df2c15c3ecf69fa53575461a` | 4662 |
| This run, `I3` — `S1-47` | `6541d59` | `6020f2fdb20cef9d616e62aba7f8941bff3a0c41f7e4b12a4edb6b43cb9eeed9` | 4674 |
| This run, `I7` — `S1-48` (new pin) | `9d3c7fb` | `2d27b80575d835c31dd1a175b23653b12498ddcb90a58a8d5e5c7cf8331df192` | 4702 |

*The authority blob moved from `6020f2fd…eed9`/4674 to `2d27b805…f192`/4702 at
`9d3c7fb`; the specification gate is re-run and its verdict re-issued at the new
blob, and the ITSO verdict must be re-issued at the new blob before the next
landing.*

Each pin lands in its own commit and touches `orchestration/pins.py` alone
(`7a30598`, `6541d59`, `c2c7476`); `pins.verdict()` reads `pinned`, and every
citation in flight was re-anchored by heading rather than by line.

## Delivered in this run

| Increment | Files | Checks |
| --- | --- | --- |
| `P0` amendment write | `old_spec/acpgen_and_monitor.spec` (`S1-42`…`S1-46`), `spec/orchestrator_gui.md` and its French mirror, `orchestration/pins.py`, `tests/support/contracts.py`, `tests/test_v250_floor.py`, `tests/test_carrier_figures.py`, `tests/test_spec_truthup.py` | `pins.verdict()` = `pinned`; `test_spec_truthup`, `test_spec_blob_pin`, `test_spec_authority`, `test_release_docs`, `test_static_scans`, `test_carrier_figures`, `test_v250_floor` |
| `I1` one command, one service — **repaired this attempt** | `orchestration/bridge.py` (`ServiceThread.start/stop`, `bound`, `ready`), `orchestration/web/server.py` (`main()`'s `finally`, `build_server`), `orchestration/state.py` (`Heartbeat`), `orchestration/__main__.py` (the beat around a step), `tests/test_web_runtime.py`, `tests/test_orchestration_heartbeat.py` | `test_web_runtime` 23 (`4` host skips), `test_orchestration_heartbeat` 5 |
| `I2a`/`I2b` usage and the provider controls | `orchestration/bridge.py`, `orchestration/web/{views_json,server}.py`, `orchestration/web/assets/{app.js,app.css}`, `docs/design/**`, `tests/test_web_usage.py`, the re-aimed pins | `test_web_usage` 45 (`1` skip); full discover `Ran 1802 … OK` |
| `I3` the run page, its transcript and its plan | `orchestration/web/document.py` (new), `views_json.py`, `server.py`, `app.js`, `old_spec/…spec` (`S1-47`), `orchestration/pins.py`, `tests/test_web_transcript.py` | `test_web_transcript` 32; the spec gate green at the `S1-47` blob |
| `I4a` storage and console operands of `R-OG-20.2`/`20.3` | `orchestration/state.py` (`CHOICE_COLUMNS`, `_migrate_choices`, `validate_choice`, `resolve_choices`, `create(choices=)`, the attempt snapshot), `orchestration/backends.py` (`AGENT_KINDS`, `LAUNCH_STEPS`, `MODEL_ARGUMENT`, `available_models`, `select_model`), `orchestration/__main__.py` (`--agent`, `--model`, `--choice`, `run_choices`, `_chosen`), `tests/test_orchestration_choices.py` | `test_orchestration_choices` 21: two pairs stored, a retry keeps its pair, `a;b`/`$(id)`/`a b`/`-x`/`../m` refused before a run exists, a vanished model fails by name, half-migration refused, read tier migrates nothing |
| `I4b` page fields and per-attempt display | `orchestration/web/views_json.py` (`choice_text`, `NOT_RECORDED`, the fields), `server.py` (the run page's `data-choice-for` cell, its `Agent and model` header and the transcript page's `Produced by:` line), `docs/design/component-inventory.md`, `tests/test_web_choices.py`, `tests/test_web_pages.py` (`TableParityTests`, `LabelBindingTests`) | `test_web_choices` 7: the stored pair renders, a v2.4.0-shaped root says `not recorded` and still answers `200`, the API carries both; `test_web_pages` 39: six headers over six cells on every step row and over the empty state, a struck header and a short `colspan` each redden the parity rows, and every `<label for>` resolves to a control `id` (`RF-14`, `RF-19`) |
| `I5` launch surface | `server.py` (`/launch`, `render_launch_page`, `new_run_link`, `THEME`/`NAV` rows), `app.js` (`stepChoices`, `applyToAll`, `launchFlow`, `location.assign`), `app.css` (fieldset, focus ring, wrap), `bridge.py` (`launch` carries `--choice`), `__main__.py` (`start`'s three options), `views_json.py` (`launch_steps/agents/models`), `tests/test_web_launch.py`, `tests/test_web_pages.py` (the matrix and the control row) | `test_web_launch` 17: one link with `target`/`rel`, no `<form>`, no `window.open(`, five labelled pickers, apply-to-all, one child per confirmed launch, none unconfirmed, a refused literal spawns nothing, reflow and focus at source |
| `I6` ten themes | `orchestration/web/assets/app.css` (ten `[data-theme]` blocks + the system block), `server.py` (`THEME_OPTIONS`, `theme_block`), `app.js` (the picker, `dataset` only), `tests/test_web_themes.py`, `tests/test_web_hygiene.py` (per-block parser), `tests/support/contracts.py` | `test_web_themes` 12: eleven options, ten blocks each redefining all four tokens and its scheme, every pair in its own block, a planted `#cccccc` in Sand reddens Sand only, one planted pair per theme reddens it |
| `I7` release record and the third write | `old_spec/…spec` (`S1-48`), `orchestration/pins.py` (re-pin), `docker`-free figures: `docs/releases/v2.5.0.md`, `spec/orchestrator_gui.md` and its mirror (the amendment set), `CHANGELOG.md`, this note, `docs/design/component-inventory.md`, `tests/support/contracts.py`, `tests/test_carrier_figures.py` | spec gate green at `2d27b805…f192`/4702; `pins.verdict()` = `pinned`; `test_carrier_figures` 16 regenerates every module count the release document states and holds the two version rows to `contracts.LAST_S1_ITEM`; the foot of this note carries the figures and the 3.11.16 per-module census |

### The four `I1` defects, closed by re-running their reproductions (`L17`)

| Id | Reproduction the review recorded | Command re-run here | Reading at this commit |
| --- | --- | --- | --- |
| `RF-1` | `bridge.serve_in_thread(root).start()` with no stop/join fails the temp-dir cleanup 3 in 6; the row that reddens is `test_web_server.StartupTests.test_the_bind_plants_intercept_the_class_that_opens_the_socket` | `.venv/Scripts/python.exe -m unittest tests.test_web_runtime tests.test_web_server` | `Ran 69`, `OK (skipped=4)`, measured at this commit (`RF-13` corrected the `Ran 55` this row carried: 23 + 46, not 55). The new control drives `main()` with `serve` replaced and asserts the page's thread is not alive; **the plant reddens it**: removing `main()`'s `finally` gives `AssertionError: True is not false : the page left its service thread running (RF-1)` |
| `RF-2` | POSIX: A binds → B refused → `stop(B)` → endpoint gone → C binds a second writer | `.venv/Scripts/python.exe -m unittest tests.test_web_runtime.ServiceThreadTests` | `OK`. `stop()` unlinks only when `bound`; the planted unconditional unlink gives `AssertionError: False is not true : a service that never bound removed another's endpoint`. The three-console transcript is `BLK-AF-UNIX` on this interpreter (`RS-276`) and runs where the family exists |
| `RF-3` | `build_server` returned a page while `service.error` was set a moment later | same command | `OK`. `start()` waits on `ready`; the plant (`pass  # no wait`) reddens three rows including `test_start_answers_with_the_bind_outcome_settled` |
| `RF-4` | `grep -rn "\.heartbeat(" --include=*.py . \| grep -v ^./tests/` → empty | the same scan, then the beat's own caller | the scan answers one production line, `orchestration/state.py:1279` (inside `Heartbeat`), and the caller is `with Heartbeat(store.directory, attempt_id)` at `orchestration/__main__.py:562` — `RF-18` corrected this row's earlier "`state.py` and `__main__.py`", which no `\.heartbeat(` line in `__main__.py` supports. `run_steps` beats around each attempt; removing the `with Heartbeat(...)` block gives `AssertionError: unexpectedly None : no beat was started for the step` |

The carrier findings are closed too: `RF-5` (this pin table), `RF-6` (the gate
table below carries post-landing readings), `RF-8` (`SUITE_FLOOR` and
`test_v250_floor.py` now state that the AST census and the runner agree:
1723/1723 at `762b96e`, 1834/1834 at `c41d77c`), `RF-10` (`S1-48` corrects
"nine" to "seven" in both places, with the regeneration command beside each),
and `RF-7`/`RF-9`/`RF-11` in `tests/test_web_limbs.py` (step isolation with its
plant, the `service_state` ladder with both branches, and the wrong-subject
scans: `threading` beside `signal`, the proxy variables beside the egress holder,
the two sidecars beside the four surfaces, the retired Part D sentence, the
`data-count-for` slot).

### The five blocking findings of the second review, closed the same way (`L17`)

The review of `fa9c445` returned `RF-12`…`RF-16` blocking and `RF-17`…`RF-19` not
blocking. Each blocking row is re-run below at this commit; `RF-18` and `RF-19`
are closed in the same commit because the implement step can fix them (`L16`);
`RF-17` is recorded as `RS-301`, because its text is in the authority's `S1-48`
item and a fourth write inside this run would void the ITSO verdict just issued at
the third blob (`RD-333`).

| Id | Reproduction the review recorded | Command re-run here | Reading at this commit |
| --- | --- | --- | --- |
| `RF-12` | `docs/releases/v2.5.0.md:83` claims `test_spec_truthup` 45 and `test_carrier_figures` 12; the tree runs 44 and 11 and no row regenerates either | `.venv/Scripts/python.exe -m unittest tests.test_spec_truthup tests.test_carrier_figures` | `Ran 60`, `OK` (44 + 16). The record now states 44 and 16, and `ReleaseDocumentFigureTests` parses its verification table, collects every module it names and compares — so the shipped 45 becomes a red row: with `test_spec_truthup` 45 in place the row fails on that key alone |
| `RF-13` | the note's `RF-1` row records `Ran 55` for a command that runs 69 | `.venv/Scripts/python.exe -m unittest tests.test_web_runtime tests.test_web_server` | `Ran 69`, `OK (skipped=4)` — 23 runtime + 46 server; the row now says 69 and names the arithmetic |
| `RF-14` | `render_run_page` emits five `<th scope="col">` and six `<td>` per row | `.venv/Scripts/python.exe -m unittest tests.test_web_pages.TableParityTests` | `OK` (5). The header `Agent and model` is shipped, and the scan reads six headers over six cells on all six step rows and over the empty state's `colspan="6"`; **the plants redden it**: striking that one header from the served bytes leaves `headers=5` against `cells=[6, 6, 6, 6, 6, 6]`, re-striking it from the module reddens three rows, and a `colspan="4"` empty state gives `Lists differ: [4] != [6]` |
| `RF-15` | the note says the per-module table is "below" and then that it "remains owed"; no table exists | `grep -n "per-module" docs/tasks/orchestrator-gui-v2.5.0.md`, then the census below | both sentences now name this section's table, which carries one row per module with its cause and its `BLK-`/`RS-` id; `RS-271`'s reopen condition is met for the census it declared |
| `RF-16` | the request document and its mirror name `S1-42`…`S1-46` while the run wrote `S1-48` | `.venv/Scripts/python.exe -m unittest tests.test_carrier_figures.WorkingSpecFigureTests` | `OK` (5). Both `v2.5.0` rows read `S1-42` to `S1-48` in three writes; the plant rebuilds the superseded row and reddens the same check |
| `RF-18` | the note says the `RF-4` scan "answers `state.py` and `__main__.py`"; the re-run answers one line | `grep -rn "\.heartbeat(" --include=*.py . \| grep -v ^./tests/` | one production line, `orchestration/state.py:1279`, with its caller `with Heartbeat(...)` at `orchestration/__main__.py:562`; the row now states that |
| `RF-19` | re-pointing `for="apply-to-all"` at a missing `id` leaves `test_web_launch` green | `.venv/Scripts/python.exe -m unittest tests.test_web_pages.LabelBindingTests` | `OK` (2). Every `<label for>` on every served document resolves to an `id` the page carries — 23 of them across the nine documents, 15 on `/launch` — and the plant's re-pointed `apply-to-all-x` is caught |

`RF-17` is not closed and is not blocking: `S1-48`'s second regeneration command
reads 0 because `grep -c '^orchestration/web/*.py'` is not an extended pattern.
The figure it guards is right (7 web modules, 24 under `orchestration/`), the
command is not, and correcting it needs the authority to move — which voids the
verdict at the current blob. It stays `RS-301` with its reopen condition.

## Verification

Full suite after each landing, on the gate interpreter
(`.venv/Scripts/python.exe` 3.14.10): `-m unittest discover -s tests`.

| Landing | Gate reading (3.14.10) |
| --- | --- |
| `P0` + `I1` (`4d1a297`) | `Ran 1723 … OK`, exit 0 — **the pre-landing baseline**, corrected per `RF-6`; the post-landing tree carried 1752 test methods by the same AST scan |
| `I2a`/`I2b` (`2093c85`) | `Ran 1802 … OK`, exit 0 |
| `I3` (`e01112d` + re-pin `6541d59`) | `Ran 1834 … OK`, exit 0, 180.5 s measured once (196.0 s at the review's rerun — the band is 180–196 s and it is a band, not a bound) |
| `I1` repair + `I4a` + `I4b` + `I5` + `I6` (`db8d04b`, with the two test re-aims of the closing commit) | `Ran 1918 … OK (skipped=6)`, exit 0, **183.5 s** — the floor asserted by `tests/test_v250_floor.py` (`FLOOR = SUITE_FLOOR = 1918`), with a deleted test reddening it. A second full run of the same tree is recorded below: the `RF-1` red the review reproduced does not return |
| `I7` (`9d3c7fb` write, `c2c7476` re-pin) | spec gate green at the new blob; `pins.verdict()` = `pinned` |
| This attempt: the second review's five blocking findings (`RF-12`…`RF-16`) with `RF-18` and `RF-19` — `server.py`'s header, `tests/test_web_pages.py`, `tests/test_carrier_figures.py`, `tests/support/contracts.py`, `tests/test_v250_floor.py`, this note, the release record, the request document | `Ran 1930 … OK (skipped=6)`, exit 0, **183.1 s** — the floor raised from 1918 to 1930 in `contracts.SUITE_FLOOR` and in `test_v250_floor.py`'s own literal, so the twelve tests this attempt adds cannot be deleted silently; `RF-12`…`RF-16` re-run in the table above |

Two consecutive full runs of the `db8d04b` tree, both green:
`Ran 1918 … OK (skipped=6)`, exit 0, **183.5 s** and **191.8 s**. That is the
`RF-1` class answered by measurement rather than by a claim: the review saw two of
two red at `c41d77c`, and that tree answered two of two green with the same
command, because no exit from `main()` leaves the service thread running
(`RS-290`'s reopen condition is three consecutive clean runs at one reviewed SHA;
two are recorded for `db8d04b` and the third belongs to the review). This
attempt's tree answers one full run: `Ran 1930 … OK (skipped=6)`, exit 0, 183.1 s.

Three gate rows, and only one of them is a verdict: 3.14.10 full discover (the
green), the 3.11.16 census with its per-module table (below), and the targeted
module runs for clause readings. The census is never a verdict (`RD-293`,
`RS-271`).

### The 3.11.16 census

`/usr/bin/python3` **3.11.16** is this host's Linux interpreter while the gate
interpreter is a Windows one, so the two disagree about the socket family, the
umask and the runtime directory. Its reading is therefore a **census, never a
verdict** (`RD-293`, `RS-271`, `BLK-GATE-CENSUS`). At `cfc31a7` the discover-level
run read `Ran 1083`, `FAILED (failures=21, errors=34)` in 163.0 s, and the words
"not a regression" stay **withdrawn** until a parent-commit comparison exists.

At this commit the census is measured **one module per process**
(`/usr/bin/python3 -m unittest tests.<module>`, 70 modules, one row each), because
a discover-level number answers one figure for two different causes:

- 42 modules collect and pass on this interpreter too;
- 17 fail to import for one reason, `ModuleNotFoundError: No module named
  'ruamel'`: the YAML peer is installed in `.venv` only (`RS-271`);
- 5 fail to import `support` **when run by name**; `discover` puts `tests/` on the
  path, so this is an invocation artefact and not a module defect;
- 6 modules carry 25 runtime failures in three host families: the POSIX mode
  limbs (`RS-262`, `BLK-POSIX-MODE`), the endpoint branch by host (`RS-267`), and
  the `503` refusal rows, which measure a server whose service **binds** here
  (`RS-313`, opened by this census).

| Module | 3.11.16 reading | Cause | Id |
| --- | --- | --- | --- |
| `test_acpgen_deploy_dryrun` | import error | fails to import: `ModuleNotFoundError: No module named 'ruamel'` | `RS-271` |
| `test_acpgen_diff` | import error | fails to import: `ModuleNotFoundError: No module named 'ruamel'` | `RS-271` |
| `test_acpgen_discover_fixture` | import error | fails to import: `ModuleNotFoundError: No module named 'ruamel'` | `RS-271` |
| `test_acpgen_discovery_live` | import error | fails to import: `ModuleNotFoundError: No module named 'ruamel'` | `RS-271` |
| `test_acpgen_generate_ddl` | import error | fails to import: `ModuleNotFoundError: No module named 'ruamel'` | `RS-271` |
| `test_acpgen_generate_load` | import error | fails to import: `ModuleNotFoundError: No module named 'ruamel'` | `RS-271` |
| `test_acpgen_gui` | import error | fails to import `support` when run by name - an invocation artefact: `discover` puts `tests/` on the path | `RS-271` |
| `test_acpgen_hub_uniqueness` | 29 OK | collects and passes | n/a |
| `test_acpgen_odt` | import error | fails to import: `ModuleNotFoundError: No module named 'ruamel'` | `RS-271` |
| `test_acpgen_packaging` | import error | fails to import `support` when run by name - an invocation artefact: `discover` puts `tests/` on the path | `RS-271` |
| `test_acpgen_pit_bridge` | import error | fails to import: `ModuleNotFoundError: No module named 'ruamel'` | `RS-271` |
| `test_acpgen_rules_effectivity` | import error | fails to import: `ModuleNotFoundError: No module named 'ruamel'` | `RS-271` |
| `test_acpgen_rules_multi_active` | import error | fails to import: `ModuleNotFoundError: No module named 'ruamel'` | `RS-271` |
| `test_acpgen_rules_record_tracking` | import error | fails to import: `ModuleNotFoundError: No module named 'ruamel'` | `RS-271` |
| `test_acpgen_selection` | import error | fails to import: `ModuleNotFoundError: No module named 'ruamel'` | `RS-271` |
| `test_acpgen_snapshot` | 24 OK | collects and passes | n/a |
| `test_acpgen_sql_validity` | import error | fails to import: `ModuleNotFoundError: No module named 'ruamel'` | `RS-271` |
| `test_acpgen_suggest` | import error | fails to import: `ModuleNotFoundError: No module named 'ruamel'` | `RS-271` |
| `test_acpgen_suggest_pit` | import error | fails to import: `ModuleNotFoundError: No module named 'ruamel'` | `RS-271` |
| `test_acpgen_validate` | import error | fails to import: `ModuleNotFoundError: No module named 'ruamel'` | `RS-271` |
| `test_acpgen_yaml_io` | import error | fails to import: `ModuleNotFoundError: No module named 'ruamel'` | `RS-271` |
| `test_carrier_figures` | 16 OK | collects and passes | n/a |
| `test_design_asbuilt` | 28 OK | collects and passes | n/a |
| `test_design_checklist` | 47 OK | collects and passes | n/a |
| `test_orchestration_choices` | 21 OK | collects and passes | n/a |
| `test_orchestration_component_version` | 20 OK | collects and passes | n/a |
| `test_orchestration_delivery` | 11 OK | collects and passes | n/a |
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
| `test_orchestration_questions` | 39 OK | collects and passes | n/a |
| `test_orchestration_redaction` | 42 OK | collects and passes | n/a |
| `test_orchestration_sandbox` | failures=3 | 3 failures: the child-environment rows read this Linux session's own display variables (`DISPLAY`, `WAYLAND_DISPLAY`) | `RS-271` |
| `test_orchestration_state` | 17 OK | collects and passes | n/a |
| `test_orchestration_transcripts` | 63 OK | collects and passes | n/a |
| `test_release_docs` | 21 OK | collects and passes | n/a |
| `test_runner_parity` | import error | fails to import `support` when run by name - an invocation artefact: `discover` puts `tests/` on the path | `RS-271` |
| `test_spec_authority` | 6 OK | collects and passes | n/a |
| `test_spec_blob_pin` | 23 OK | collects and passes | n/a |
| `test_spec_truthup` | 44 OK | collects and passes | n/a |
| `test_static_scans` | import error | fails to import `support` when run by name - an invocation artefact: `discover` puts `tests/` on the path | `RS-271` |
| `test_suite_size` | import error | fails to import `support` when run by name - an invocation artefact: `discover` puts `tests/` on the path | `RS-271` |
| `test_v250_floor` | 3 OK | collects and passes | n/a |
| `test_web_choices` | 7 OK | collects and passes | n/a |
| `test_web_gate` | failures=10 | 10 failures: the mode rows plant a `0777` root and expect `DEGRADED`; this root reports `0700`, so every row reads `ENFORCED` | `RS-262`, `BLK-POSIX-MODE` |
| `test_web_hygiene` | 42 OK | collects and passes | n/a |
| `test_web_launch` | 17 OK | collects and passes | n/a |
| `test_web_limbs` | 14 OK | collects and passes | n/a |
| `test_web_pages` | 39 OK | collects and passes | n/a |
| `test_web_profiles` | 24 OK | collects and passes | n/a |
| `test_web_providers` | 30 OK | collects and passes | n/a |
| `test_web_read_api` | 44 OK | collects and passes | n/a |
| `test_web_reader` | 26 OK | collects and passes | n/a |
| `test_web_routes` | 24 OK | collects and passes | n/a |
| `test_web_runtime` | failures=1, skipped=3 | 1 failure: the open-to-others runtime directory cannot be planted under this umask, so the refusal is not raised | `RS-262`, `BLK-POSIX-MODE` |
| `test_web_security` | failures=8 | 8 failures in two classes: the mode rows read `ENFORCED`, and the three `503` refusal rows measure a server whose service binds on this interpreter | `RS-262`, `RS-276`, `RS-313` |
| `test_web_server` | failures=2 | 2 failures: a held store is removed and a socket is constructed for a refused store - both mode limbs | `RS-262`, `BLK-POSIX-MODE` |
| `test_web_service` | failures=1 | 1 failure: the row expects the `nt` fallback endpoint, but `XDG_RUNTIME_DIR` is set so the endpoint sits in `/run/user/1000/acpgen-orchestrator/` | `RS-267` |
| `test_web_themes` | 12 OK | collects and passes | n/a |
| `test_web_transcript` | 32 OK | collects and passes | n/a |
| `test_web_usage` | 45 OK | collects and passes | n/a |

## Known limitations

- `AF_UNIX` is absent from the gate interpreter, so `R-OG-16.1`'s end-to-end
  limb, `16.2`'s mount limb and `16.3`'s five actions are owed, not claimed
  (`RS-276`, `BLK-AF-UNIX`); the POSIX endpoint halves are measured on the census
  interpreter only (`RS-277`).
- Painted pixels are out of reach: contrast as painted, the focus ring in ten
  themes, the opened window, the collapsed `<details>` and the appended record
  stay `BLK-WEB-RENDER` (`RS-264`, `RS-272`, `RS-281`).
- No provider CLI was run and no model was pulled here, so `R-OG-17.1`'s three
  sources and the on-disk paths are unmeasured (`RS-265`, `RS-278`, `RS-266`);
  the model pickers therefore render disabled with their reason, and a model the
  agent cannot be told to run fails the step by name (`R-OG-20.4`).
- A typed request renders disabled with its reason (`RS-268`).
- POSIX mode limbs report no mode on this root (`BLK-POSIX-MODE`, `RS-262`).
- The ITSO verdict at the `S1-48` blob is **issued and withheld** (`RD-331`, at
  `fa9c445` / `2d27b805…f192` / 4702): one **Critical** (`RS-296`, the `pip`
  advisory) and one **High** (`RS-297`, the `nt` endpoint) are unmeasured on this
  host. In `dev` a withheld verdict blocks nothing (`agents/team_lead.md` rule 10)
  and no earlier verdict carries over to a later blob.
