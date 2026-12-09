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
| `I7` release record and the third write | `old_spec/…spec` (`S1-48`), `orchestration/pins.py` (re-pin), `docker`-free figures: `docs/releases/v2.5.0.md`, `spec/orchestrator_gui.md` and its mirror (the amendment set), `CHANGELOG.md`, this note, `docs/design/component-inventory.md`, `tests/support/contracts.py`, `tests/test_carrier_figures.py` | spec gate green at `2d27b805…f192`/4702; `pins.verdict()` = `pinned`; `test_carrier_figures` **23** (`Ran 23`, `OK`) regenerates every module count the release document states, holds the two version rows to `contracts.LAST_S1_ITEM`, and — since the validation of this release — re-reads the authority's own module-list pair, 24 beside 7 (`RF-20`, `contracts.AUTHORITY_MODULE_COUNT` / `AUTHORITY_WEB_MODULE_COUNT` / `AUTHORITY_OUTSIDE_MODULE_COUNT`), and holds the register's twenty-one finding ids to this note's and the release record's (`VF-3`, `contracts.REVIEW_FINDINGS = 21`); the design corpus closes at `COMPONENT_NAMES` **thirty-nine** and `AS_BUILT_PAGES` **nine** (`VF-5`, `VF-6`); the foot of this note carries the figures and the 3.11.16 per-module census |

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

### The validation of `v2.5.0`: four increments returned, six findings closed here (`L17`)

The validate step ran read-only at `e88590f` and returned four of the ten
increments. Nothing it accepted is re-failed here (`RD-351`), and the six
blocking findings it returned (`VF-1`…`VF-6`) are re-run at this tree rather than
taken on report (`L17`).

**Eleven test rows were added and no product code changed.** Per file, the row
count before this landing is the `def test_` count of `git show HEAD:<file>`
parsed by `ast`, and the count after is the number `-m unittest` collects:

| File | What this landing does to it | `def test_` rows (before → after) |
| --- | --- | --- |
| `tests/test_carrier_figures.py` | `ModuleListFigureTests` (4 rows) for `RF-20`, `FindingIdSetTests` (3 rows) for `VF-3` | 16 → 23 (**+7**) |
| `tests/test_web_providers.py` | `ModelListValueTests` (2 rows): every model's size and quantization cell (`VF-4`) | 30 → 32 (**+2**) |
| `tests/test_design_checklist.py` | `ToneGuideTests` (2 rows): the five web-action sentences, both directions (`VF-5`) | 47 → 49 (**+2**) |
| `tests/test_web_service.py` | the launch row's subset assertion becomes set equality (`RF-21`, `VF-1`) | 74 → 74 (re-aimed, not added) |
| `tests/test_design_asbuilt.py` | the marker row is renamed and `AS_BUILT_PAGES` widened to nine (`VF-6`) | 28 → 28 (renamed, not added) |
| `tests/support/contracts.py` | `AUTHORITY_MODULE_COUNT` 24, `AUTHORITY_WEB_MODULE_COUNT` 7, `AUTHORITY_OUTSIDE_MODULE_COUNT` 17, `REVIEW_FINDINGS` 21, `SUITE_FLOOR` 1930 → 1941 | none (constants) |
| `tests/test_v250_floor.py` | `FLOOR = 1941`, the release figure restated beside it | 3 → 3 |

| Increment | Verdict of the validate step | The finding it returned | Carried as |
| --- | --- | --- | --- |
| `P0` | accepted (`RD-314`), **unchanged** | — | — |
| `I1` | accepted with reservations (`RD-327`), **unchanged** | — | `RS-276`, `RS-277`, `RS-313` |
| `I2a` | **not met** (`RD-352`) | the launched child's environment was guarded by a subset assertion, so `_environment()` could drop an allowlisted name in silence | `VF-1` = `RF-21`, `RS-330` |
| `I2b` | **not met** (`RD-354`) | the model list's size and quantization were served and unasserted; the corpus carried three `I2b` components where the plan names five | `VF-4` = `RS-333`, `VF-5` = `RS-334` |
| `I3` | accepted with reservations (`RD-328`), **unchanged** | — | `RS-281` |
| `I4a` | accepted with reservations (`RD-345`), **unchanged** | — | `RS-295`, `RS-303`, `RS-319` |
| `I4b` | accepted (`RD-345`), **unchanged** | — | — |
| `I5` | **not met** (`RD-355`) | no `/launch` wireframe and no as-built page for the launch surface or the themes | `VF-6` = `RS-335` |
| `I6` | accepted with reservations (`RD-356`), **unchanged** | the contrast expectation is parsed out of the served stylesheet; the pair count is a `>= 3` floor | `RS-336`, `RS-337` |
| `I7` | **not met** (`RD-353`) | `S1-48` promised a module-list re-read that no row performed, and the register, this note and the release record did not carry the same finding ids | `VF-2` = `RF-20`, `VF-3` = `RS-332` |

Each row below states the finding, the reproduction re-run here with the command
that collected it, and the reading at this commit.

| Id | Increment | Finding | Reproduction re-run here | Reading at this commit |
| --- | --- | --- | --- | --- |
| `RF-21` (= `VF-1`) | `I2a` | the launched child's environment was compared with `⊆`, so a name `_environment()` stopped copying stayed green | `./.venv/Scripts/python.exe -m unittest tests.test_web_service`, then the same command with the plant applied from a wrapper script | `Ran 74`, `OK`. The row now asserts **set equality** — `set(bridge.LAUNCH_ENV_KEYS) == set(contracts.LAUNCH_ENV_KEYS)` and `set(stub.kwargs["env"]) == set(contracts.LAUNCH_ENV_KEYS) & set(os.environ)` (`tests/test_web_service.py:1108-1111`). **The plant reddens it**: `bridge._environment` replaced by `lambda: {k: v for k, v in original().items() if k != "PATH"}` gives `Ran 74`, `FAILED (failures=1)`, one row — `LaunchTests.test_the_recorded_argv_cwd_stdin_and_environment` — with `AssertionError: Items in the second set but not the first: 'PATH'` |
| `RF-20` (= `VF-2`) | `I7` authority text | `S1-48` states that `tests/test_carrier_figures.py` "re-reads the pair" of figures, and no row of that file read either | `grep -n "orchestration/web" tests/test_carrier_figures.py`, then `./.venv/Scripts/python.exe -m unittest tests.test_carrier_figures` | the grep answered no match at `e88590f` and answers four lines here — the new row's comment (`:60`), its pattern `WEB_MODULE_LINE_RE` (`:62`), its docstring (`:172`) and its plant (`:206`). `Ran 23`, `OK`: `ModuleListFigureTests` (4 rows) re-reads the committed list — 24 module lines, of which 7 are under `orchestration/web/` and 17 outside — compares them with `contracts.AUTHORITY_MODULE_COUNT` / `AUTHORITY_WEB_MODULE_COUNT` / `AUTHORITY_OUTSIDE_MODULE_COUNT`, compares the seven with the files on disk, and lowers both figures by one when its plant removes `orchestration/web/document.py` from a copy of the text. The two counts re-derived here are `grep -c '^orchestration/' old_spec/acpgen_and_monitor.spec` = **24** and `grep -c '^orchestration/web/.*\.py'` = **7** |
| `VF-3` (= `RS-332`) | `I7` this note and the release record | `grep -o "RF-[0-9]*"` read 21 / 19 / 6 ids over the register, this note and the release record, so `RF-20` and `RF-21` had no row in the two documents they block | the same three greps, before and after this landing, then `./.venv/Scripts/python.exe -m unittest tests.test_carrier_figures` | 21 / 19 / 6 before, **21 / 21 / 21** after: `RF-1`…`RF-21` in each document, once each. `FindingIdSetTests` (3 rows) compares each document's set with the register's in both directions against `contracts.REVIEW_FINDINGS = 21`, and its plant drops this note's `RF-20` row and reddens the same equality without touching the shipped text |
| `VF-4` (= `RS-333`) | `I2b` | the model list renders each model's size and quantization and no row read either, so a wrong size stayed green | `./.venv/Scripts/python.exe -m unittest tests.test_web_providers`, then the altered-card plant on the first row alone | `Ran 32`, `OK`. `ModelListValueTests` (2 rows) asserts each seeded model's size and quantization cell by cell against `views_json.ollama(fixtures.host_state())`; its second row substitutes the served size for `9.9 GB`. **The external plant reddens the first row**: the second render's card altered to `9.9 GB` gives `Ran 1`, `FAILED (failures=1)`, `AssertionError: '9.9 GB' != '4.7 GB'` on the subtest `model='llama3:8b-instruct'` |
| `VF-5` (= `RS-334`) | `I2b` design corpus | the corpus recorded three `I2b` components where the plan names five, and carried no `Error: ` tone row for a web action | `./.venv/Scripts/python.exe -m unittest tests.test_design_checklist tests.test_design_asbuilt`, then `len(tests.test_design_checklist.COMPONENT_NAMES)` | `Ran 77`, `OK` (49 + 28); `COMPONENT_NAMES` counts **thirty-nine** names. `usage-estimate` and `disabled-control` are in `docs/design/component-inventory.md` (its §2 reads "The thirty-nine components"), `docs/design/README.md` states "the inventory's declared set of thirty-nine", the test module's `COMPONENT_NAMES` holds 39 and the machine check compares the two, `docs/design/interaction-guidelines.md` §6.1 ("The error tone of a web action") quotes the five web-action sentences, and `ToneGuideTests` asserts them in both directions with a dropped-row plant |
| `VF-6` (= `RS-335`) | `I5` design corpus | the plan names a `/launch` wireframe and an as-built page for the launch surface and the themes; the corpus held neither | the same module pair as `VF-5`, then `git status --porcelain docs/design/` and `len(tests.test_design_asbuilt.AS_BUILT_PAGES)` | `Ran 77`, `OK`; the five modified pages are `README.md`, `as-built/index.md`, `component-inventory.md`, `interaction-guidelines.md` and `orchestrator-console.md` (its **eighth** wireframe, `/launch`, with its `launch` row), and the one new page is `as-built/launch-surface.md` (the launch surface and the theme picker, no fence, a measurement table). `AS_BUILT_PAGES` counts **nine** pages |

The figures this landing moves, each beside the command that collected it:

| Figure | Command that collected it | Reading at this commit |
| --- | --- | --- |
| The gate, with its floor | `./.venv/Scripts/python.exe -m unittest discover -s tests`; `scan_test_methods(Path("tests"))`; `contracts.SUITE_FLOOR`; `tests/test_v250_floor.FLOOR` | `Ran 1953`, `OK (skipped=6)`, exit 0 (row below); the census reads **1953 over 70 modules**, and the three floor readings agree — 1953 = 1953 = the runner's `Ran` |
| The eleven added rows | the `def test_` count of `git show HEAD:<file>` parsed by `ast`, beside `-m unittest tests.<module>` | `test_carrier_figures` 16 → 23, `test_design_checklist` 47 → 49, `test_web_providers` 30 → 32 (table above) |
| The changed per-module counts | `./.venv/Scripts/python.exe -m unittest tests.<module>`, one module per invocation | `test_carrier_figures` **27**, `test_web_providers` **34**, `test_web_service` **74**, `test_design_checklist` **52**, `test_design_asbuilt` **31** |
| The specification gate | `./.venv/Scripts/python.exe -m unittest tests.test_release_docs tests.test_spec_truthup tests.test_spec_blob_pin`, then `tests.test_spec_authority` | 21 + 44 + 23 and 6, all `OK`; unchanged by this landing |
| The two closed-set literals of this landing | `len(tests.test_design_checklist.COMPONENT_NAMES)`, `tests.support.contracts.REVIEW_FINDINGS` | **39** component names, **21** review findings |
| The authority blob | `git show HEAD:old_spec/acpgen_and_monitor.spec \| sha256sum` and `\| wc -l`; `pins.verdict()` | `2d27b805…f192` / **4702** lines, `pinned`, pin at `9d3c7fb` — **the blob did not move this landing**, so the ITSO verdict at it stays issued and withheld (`RD-347`) and blocks nothing in `dev` |

### The review at `72b1cb0`: four returned defects, closed here (`RV-1`…`RV-4`, `L17`)

The review re-ran the six closures at `72b1cb0`, kept `VF-1`, `VF-2`, `VF-3` and
`VF-5` closed, and returned four defects the implement step can fix (`L16`,
`RD-374`). Each is re-run at this tree with the command that collected it, and
each fix carries a plant that reddens the **shipped** row, not only a copy of it.
**Twelve `def test_` rows were added and no product code changed:** the only files
this landing writes are the six test files and `tests/support/contracts.py`, two
design pages, this note, the release record, `CHANGELOG.md` and the register.
Every reading in this section is that landing's, taken at `a0b55f8`; the figures
this note states at HEAD are the ones the verification section below records.

| File | What this landing does to it | `def test_` rows (before → after) |
| --- | --- | --- |
| `tests/test_web_providers.py` | `model_cell_problems()` compares the card with `contracts.OLLAMA_MODEL_CELLS`, and the swapped-cell plant drives that same comparison (`RV-1`) | 32 → 34 (**+2**) |
| `tests/test_carrier_figures.py` | `GateFigureTests` (4 rows): the two documents' discover figure, the ladder each may state, the floor the highest must be, and the lowered-figure plant (`RV-3`) | 23 → 27 (**+4**) |
| `tests/test_design_checklist.py` | `WireframeTests` (3 rows): the eight drawings of the record, their resolution against `server.ROUTE_TABLE`, and the deleted-`/launch` plant (`RV-2`) | 49 → 52 (**+3**) |
| `tests/test_design_asbuilt.py` | `IndexRowTests` (3 rows): the index's nine rows, the marker each row states, and the deleted-row plant (`RV-2`) | 28 → 31 (**+3**) |
| `tests/support/contracts.py` | `OLLAMA_MODEL_CELLS`, `SUITE_HISTORY`, `SUITE_CENSUS`, and `SUITE_FLOOR` 1941 → 1953 | none (constants) |
| `tests/test_v250_floor.py` | the floor's independent literal raised `1953` (`self.assertEqual(FLOOR, 1953, …)` at `:84`, beside `FLOOR = contracts.SUITE_FLOOR` at `:54`), and "the ten tests" corrected to "the twelve" (`RV-4`) | 3 → 3 (one literal, one word) |

| Id | Increment | Finding | Reproduction re-run here | Reading at this commit |
| --- | --- | --- | --- | --- |
| `RV-1` (= `VF-4`, `TN-1`) | `I2b` | the served size and quantization were compared with `views_json.ollama(...)`'s own output, so a card stating the quantization in the size column stayed green | `./.venv/Scripts/python.exe -m unittest tests.test_web_providers`, then the same command with `views_json.ollama`'s two keys read from each other's field in place, and restored | `Ran 34`, `OK`. The expectation is `contracts.OLLAMA_MODEL_CELLS` — `("llama3:8b-instruct", "4.7 GB", "Q4_K_M")` and `("mistral:7b-text", "4.1 GB", "Q4_0")` — compared with the seeded fixture by one row and with the served table by another, both through the `model_cell_problems()` the plant drives. **The plant reddens the shipped row**: `Ran 34`, `FAILED (failures=3)`, `AssertionError: Lists differ: ["llama3:8b-instruct: the size column states 'Q4_K_M', not '4.7 GB'", …] != []` on `test_each_model_renders_its_size_and_its_quantization` |
| `RV-2` (= `VF-6`, `TN-2`) | `I5` | the `/launch` wireframe and the as-built index row were guarded by no row | `./.venv/Scripts/python.exe -m unittest tests.test_design_checklist tests.test_design_asbuilt`, then the two plants in place and restored: the `/launch` box deleted from the record, the `launch-surface.md` row deleted from the index | `Ran 83`, `OK` (52 + 31). `WireframeTests` reads the record's first fence, compares the eight labels with its own tuple and resolves every one against the page rows of `server.ROUTE_TABLE`; `IndexRowTests` compares the index's nine rows and their markers with `AS_BUILT_PAGES`. **Both plants redden a shipped row**: the deleted box gives `Ran 52`, `FAILED (failures=1, errors=1)` on `test_the_eight_documents_of_the_record_are_drawn` with `'/launch'` missing from the set, and the deleted index row gives `Ran 31`, `FAILED (failures=2)` on `test_the_index_introduces_exactly_the_nine_pages` |
| `RV-3` (= `TN-3`) | `I7` | the gate figure was regenerated by no row in this note or in the release record | `./.venv/Scripts/python.exe -m unittest tests.test_carrier_figures`, then the review's own plant — the figure lowered in both documents — and restored | `Ran 27`, `OK`. `GateFigureTests` reads every four-figure `Ran` reading of both documents, holds each to `contracts.SUITE_HISTORY` plus the floor and the census, and requires each document's highest reading to be `contracts.SUITE_FLOOR`. **The plant reddens it**: `Ran 1953` → `Ran 1930` in both documents gives `Ran 27`, `FAILED (failures=4)` — `test_the_current_figure_of_both_documents_is_the_floor` and the plant row each failing for each document |
| `RV-4` (= `RS-327`, `TN-5`) | `I7` carrier | this module said `1930` came "with the **ten** tests those closures add", where the delta is twelve | `grep -n "the twelve" docs/tasks/run-0f551bf6afd1-decisions.md` beside the `def test_` census of `git show 792f1e1:tests/` and of the tree that followed it | `RD-348` states the twelve, and the AST census agrees: `1930 − 1918 = 12`. The sentence now reads "the twelve tests those closures add", beside both docstring paragraphs rewritten to state 1941 and 1953 (`9 +/7 −` over three hunks, `RV-6`), and `Ran 3`, `OK` |

The figures this landing moves, each beside the command that collected it:

| Figure | Command that collected it | Reading at this commit |
| --- | --- | --- |
| The gate, with its floor | `./.venv/Scripts/python.exe -m unittest discover -s tests`; `scan_test_methods(Path("tests"))`; `contracts.SUITE_FLOOR`; `tests/test_v250_floor.FLOOR` | `Ran 1953`, `OK (skipped=6)`, exit 0 (row below); the census reads **1953 over 70 modules**, the same 70 modules the previous landing carried |
| The twelve added rows, per file | the `def test_` count of `git show HEAD:<file>` parsed by `ast`, beside `-m unittest tests.<module>` | `test_web_providers` 32 → 34, `test_carrier_figures` 23 → 27, `test_design_checklist` 49 → 52, `test_design_asbuilt` 28 → 31 (table above) |
| The two closed-set literals of this landing | `tests.support.contracts.OLLAMA_MODEL_CELLS`, `tests.support.contracts.SUITE_HISTORY` | two seeded models with their size and quantization, and the ladder of recorded gate readings that ends at the floor (`1953` at that landing, `1955` after this one, `SUITE_CENSUS` beside them) |
| The gate-figure control | `./.venv/Scripts/python.exe -m unittest tests.test_carrier_figures.GateFigureTests` | `Ran 4`, `OK`; the two documents' highest reading was `contracts.SUITE_FLOOR` = **1953** at that landing, and is **1955** at this one |
| The authority blob | `git show HEAD:old_spec/acpgen_and_monitor.spec \| sha256sum` and `\| wc -l`; `pins.verdict()` | `2d27b805…f192` / **4702** lines, `pinned`, pin at `9d3c7fb` — **the blob did not move this landing**, so the ITSO verdict at it stays issued and withheld (`RD-347`) and blocks nothing in `dev` |

### The second review at `a0b55f8`: two carrier defects, closed here (`RV-5`, `RV-6`, `L17`)

The second review re-judged the four increments it had returned at `72b1cb0`,
closed `RV-1`…`RV-4`, accepted `I2b` (`RD-381`) and `I5` (`RD-382`) and returned
two carrier defects inside `I7`'s acceptance cell (`RD-383`). Its note is
[`docs/plans/run-0f551bf6afd1-review-2.md`](../plans/run-0f551bf6afd1-review-2.md),
committed at `e6658f8`; both findings are one-row fixes, so this landing closes
them. **Two `def test_` rows were added and no product code changed:** the only
files this landing writes are `tests/test_carrier_figures.py`,
`tests/support/contracts.py`, `tests/test_v250_floor.py`, this note, the release
record, `CHANGELOG.md` and the register.

| Id | Increment | Finding | What closes it | Reading at this commit |
| --- | --- | --- | --- | --- |
| `RV-5` (= tester's `TN-1`) | `I7` census and per-module figures | four 3.11.16 rows stated readings the tree contradicted — 23 / 28 / 49 / 32 where the modules carry 27 / 31 / 52 / 34 — the paragraph above them still said they "were re-read at this landing", and no row regenerated the note's census or per-module figures, because `ReleaseDocumentFigureTests` reads the release record and its `FIGURE_PAIR` needs a space after the backticked module, so `` \| `test_x` \| 23 OK \| `` could not match | `tests/test_carrier_figures.CensusTableFigureTests` parses each `` \| `test_x` \| N OK \| `` row of the note's census table and compares `N` with the module's own `def test_` census, and the paragraph and the four rows now state what the tree carries, with the value each held at `72b1cb0` | `Ran 29`, `OK` at that landing (`33` after this landing's four rows); the tester's plant — `999 OK` on the two rows it named — reddens the shipped row: `FAILED (failures=2)` |
| `RV-6` (= tester's `TN-2`, `TN-3`) | `I7` carrier | two sentences the tree contradicts: this note's `RV-4` row (`:196`) said "no other word of that module changed", and this note's landing row quoted "`FLOOR = 1953`" where the module reads `FLOOR = contracts.SUITE_FLOOR` (the review cited the first at `docs/tasks/run-0f551bf6afd1-decisions.md:745`, an empty line there; the sentence is in this file) | that row now states the module moved `9 +/7 −` in three hunks (both docstring paragraphs rewritten), and this note's landing row names the independent literal `self.assertEqual(FLOOR, 1955, …)` beside the assignment `FLOOR = contracts.SUITE_FLOOR`, both cited by declaration rather than by line (`RV-9`) | `git diff --numstat 656f2f3 a0b55f8 -- tests/test_v250_floor.py` → `9 7`; `git show a0b55f8:tests/test_v250_floor.py | grep -n "FLOOR"` → `54:FLOOR = contracts.SUITE_FLOOR` and `84:        self.assertEqual(FLOOR, 1953, …)`, the transcript this landing's row first got wrong (`RV-9`) |

The review's own readings, recorded here for the note's owner: the full gate at
`a0b55f8` read `Ran 1953`, `OK (skipped=6)`, exit 0 in **199.259 s** (one sample,
`RS-349`), the AST census **1953 over 70 modules**, and the four 3.11.16 module
rows `27 / 31 / 52 / 34` — the figures this landing corrects, plus the two test
rows it adds, which move `test_carrier_figures` to **29** and the floor to **1955**.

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
| This landing: the validation's four returned increments and their six findings (`VF-1`…`VF-6`) — `tests/test_carrier_figures.py`, `tests/test_design_checklist.py`, `tests/test_web_providers.py`, `tests/test_web_service.py`, `tests/test_design_asbuilt.py`, `tests/support/contracts.py`, `tests/test_v250_floor.py`, `docs/design/**` (five pages and one new page), this note, the release record, `docs/README.md`, `CHANGELOG.md` | `Ran 1941 … OK (skipped=6)`, exit 0, four samples of the same command on the Windows interpreter — **193.3 s**, **195.5 s**, **196.9 s** and **197.3 s**, a range of 193.3–197.3 s with no bound claimed (`L6`). The floor rose from 1930 to 1941 in `contracts.SUITE_FLOOR` and in `test_v250_floor.py`'s own literal (`FLOOR = 1941`), which equals the AST census of `def test_` on disk — 1941 over 70 modules by `scan_test_methods(Path("tests"))` — so the eleven rows this landing adds cannot be deleted silently. **No product code changed** |
| This landing: the review's four returned defects (`RV-1`…`RV-4`) — the six test files of the table above, `tests/support/contracts.py`, `docs/design/orchestrator-console.md` §5, `docs/design/as-built/index.md` §2, this note, the release record, `CHANGELOG.md`, the register | `Ran 1953 … OK (skipped=6)`, exit 0, two samples of the same command on the Windows interpreter, both taken before this sentence was written — **221.6 s** and **202.9 s**, a spread of 18.7 s with no bound claimed (`L6`). The floor rose from 1941 to 1953 in `contracts.SUITE_FLOOR` and in `test_v250_floor.py`'s independent literal (`self.assertEqual(FLOOR, 1953, …)` at `:84`, beside `FLOOR = contracts.SUITE_FLOOR` at `:54`), which equals the AST census of `def test_` on disk — 1953 over 70 modules by `scan_test_methods(Path("tests"))` — so the twelve rows this landing adds cannot be deleted silently. **No product code changed** |
| This landing: the second review's two carrier defects (`RV-5`, `RV-6`) — `tests/test_carrier_figures.py`, `tests/support/contracts.py`, `tests/test_v250_floor.py`, this note, the release record, `CHANGELOG.md`, the register | `Ran 1955 … OK (skipped=6)`, exit 0, two samples of the same command on the Windows interpreter, **202.5 s** and **197.6 s**, a spread of 4.9 s with no bound claimed (`L6`), both taken before this sentence was written. The floor rose from 1953 to 1955 in `contracts.SUITE_FLOOR` and in `test_v250_floor.py`'s independent literal (`self.assertEqual(FLOOR, 1955, …)`, named by declaration beside `FLOOR = contracts.SUITE_FLOOR` so that a paragraph inserted above them cannot stale the citation, `RV-9`), which equals the AST census of `def test_` on disk — 1955 over 70 modules by `scan_test_methods(Path("tests"))` — so the two rows this landing adds cannot be deleted silently, and both documents' highest `Ran` reading is that floor. **No product code changed** |
| This landing, `dbe9226`: the second validation's three carrier defects (`RV-7`, `RV-8`, `RV-9`) — `tests/test_carrier_figures.py`, `tests/support/contracts.py`, `tests/test_v250_floor.py`, this note, the release record, `CHANGELOG.md`, the register | `Ran 1959 … OK (skipped=6)`, exit 0, three samples of the same command on the Windows interpreter, **228.742 s**, **200.420 s** and **202.667 s**, a range of 200.420–228.742 s with no bound claimed (`L6`), all taken before this sentence was written. The floor rose from 1955 to **1959** in `contracts.SUITE_FLOOR` and in `test_v250_floor.py`'s independent literal (`self.assertEqual(FLOOR, 1959, …)` beside `FLOOR = contracts.SUITE_FLOOR`, both named by declaration, `RV-9`), which equals the AST census of `def test_` on disk — 1959 over 70 modules by `scan_test_methods(Path("tests"))` — so the four rows this landing adds cannot be deleted silently. **No product code changed** |
| This landing: the close-out review four returned defects (`RV-10` to `RV-13`) — this note, `docs/releases/v2.5.0.md`, `CHANGELOG.md`, the register | `Ran 1959 … OK (skipped=6)`, exit 0, **two** samples of the same command, both taken before this sentence was written and recorded with their durations in §3q of the register rather than restated here (`L6`, `RS-362`). The floor stays at **1959**, unchanged, because this landing adds no test row (`RD-394`): the AST census of `def test_` on disk still reads 1959 over 70 modules by `scan_test_methods(Path("tests"))` and equals `contracts.SUITE_FLOOR`. **No product code changed** |

Two consecutive full runs of the `db8d04b` tree, both green:
`Ran 1918 … OK (skipped=6)`, exit 0, **183.5 s** and **191.8 s**. That is the
`RF-1` class answered by measurement rather than by a claim: the review saw two of
two red at `c41d77c`, and that tree answered two of two green with the same
command, because no exit from `main()` leaves the service thread running
(`RS-290`'s reopen condition is three consecutive clean runs at one reviewed SHA;
two are recorded for `db8d04b` and the third belongs to the review). The second
review's landing answers one full run (`Ran 1930 … OK (skipped=6)`, exit 0,
183.1 s) and this landing four (`Ran 1941 … OK (skipped=6)`, exit 0, 193.3 s,
195.5 s, 196.9 s and 197.3 s).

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
a discover-level number answers one figure for two different causes. **Every
counted row of the table below is regenerated by a row of its own**
(`tests/test_carrier_figures.CensusTableFigureTests`, `RV-5`): it parses each
``| `test_x` | N OK |`` row and compares `N` with the module's own `def test_`
census, so a changed digit reddens instead of drifting. The four rows the second
review returned stale were re-read in the worktree whose parent is `e6658f8`,
at `3e0beb8`, and read `test_carrier_figures` **29** (23 at `72b1cb0`, 27 at
`a0b55f8`), `test_design_asbuilt` **31** (28 at `72b1cb0`),
`test_design_checklist` **52** (49 at `72b1cb0`) and `test_web_providers` **34**
(32 at `72b1cb0`); this landing reads `test_carrier_figures` **33**, the four
rows of `RV-7` to `RV-9` added to that 29, which is the figure its own census
row below states;
`test_web_service` reads `Ran 74`, `FAILED (failures=1)`, the same endpoint row
(`RS-267`). A row whose figure this note does not measure carries its `BLK-`
identifier instead of a number, and a row it does measure states its reading
with the reservation that owns the cause (`RV-8`(c): the six failure rows each
state their own reading, `failures=N`, beside the `RS-` id that owns the cause,
and beside a `BLK-` id too where the cause is a limb this host cannot measure —
which is what `test_web_gate`, `test_web_runtime` and `test_web_server` carry,
the three POSIX mode rows; `L8`: an evidence row enumerates exactly what it
measured). The four families:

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
| `test_carrier_figures` | 33 OK | collects and passes (`RV-5`: 23 at `72b1cb0`, 27 at `a0b55f8`, 29 at `3e0beb8`; `CensusTableFigureTests` regenerates this row) | n/a |
| `test_design_asbuilt` | 31 OK | collects and passes (`RV-5`: 28 at `72b1cb0`; `CensusTableFigureTests` regenerates this row) | n/a |
| `test_design_checklist` | 52 OK | collects and passes (`RV-5`: 49 at `72b1cb0`; `CensusTableFigureTests` regenerates this row) | n/a |
| `test_orchestration_choices` | 31 OK | collects and passes | n/a |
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
| `test_web_hygiene` | 48 OK | collects and passes | n/a |
| `test_web_launch` | 30 OK | collects and passes | n/a |
| `test_web_limbs` | 14 OK | collects and passes | n/a |
| `test_web_pages` | 39 OK | collects and passes | n/a |
| `test_web_profiles` | 24 OK | collects and passes | n/a |
| `test_web_providers` | 34 OK | collects and passes (`RV-5`: 32 at `72b1cb0`; `CensusTableFigureTests` regenerates this row) | n/a |
| `test_web_read_api` | 44 OK | collects and passes | n/a |
| `test_web_reader` | 26 OK | collects and passes | n/a |
| `test_web_routes` | 27 OK | collects and passes | n/a |
| `test_web_runtime` | failures=1, skipped=3 | 1 failure: the open-to-others runtime directory cannot be planted under this umask, so the refusal is not raised | `RS-262`, `BLK-POSIX-MODE` |
| `test_web_security` | failures=8 | 8 failures in two classes: the mode rows read `ENFORCED`, and the three `503` refusal rows measure a server whose service binds on this interpreter | `RS-262`, `RS-276`, `RS-313` |
| `test_web_server` | failures=2 | 2 failures: a held store is removed and a socket is constructed for a refused store - both mode limbs | `RS-262`, `BLK-POSIX-MODE` |
| `test_web_service` | failures=1 | 1 failure: the row expects the `nt` fallback endpoint, but `XDG_RUNTIME_DIR` is set so the endpoint sits in `/run/user/1000/acpgen-orchestrator/` | `RS-267` |
| `test_web_themes` | 12 OK | collects and passes | n/a |
| `test_web_transcript` | 32 OK | collects and passes | n/a |
| `test_web_usage` | 51 OK | collects and passes | n/a |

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
- The launch answer has no live region: `p#launch-result` is a plain paragraph
  (`orchestration/web/server.py:767`), so a refused launch writes its one
  sentence into a node no screen reader announces. `#live` exists on the three
  polling routes alone (`REFRESH_ROUTES`), and no test asserts the announcement
  (`RS-338`).

### Reservations this landing opens or leaves open

| Reservation | Statement | Owner | Reopen condition | Run-state row |
| --- | --- | --- | --- | --- |
| the launch answer is announced to nobody | `#launch-result` on `/launch` carries no `aria-live`, so a refused launch writes its sentence into a node no screen reader announces (`orchestration/web/server.py:767`); the design corpus draws the node as `p#launch-result (no live)` rather than claiming a region the markup does not carry | the owner of `orchestration/web/` | the node gains `aria-live="polite"`, **or** the page gains a live region that holds it, **and** a test asserts that (none does today) | `RS-338`, opened by this landing and carried in the run-state register at `docs/tasks/run-0f551bf6afd1-decisions.md` §3h (`RD-365`, which also asks whether the paragraph gains the attribute or the page gains a region — recommended: the attribute, one line, one test) |
| the theme contrast pair set | unchanged by this landing: the pairs a theme is judged on are parsed out of the served stylesheet, and the pair count is a `>= 3` floor where `R-OG-18.3` names four subjects | developer + tester (`RD-356`) | the pair set has an independent literal in `tests/support/contracts.py`, **and** the count is derived per theme from the clause's own subjects, so a removed pair reddens that theme alone | `RS-336`, `RS-337`, exactly as the validation recorded them |
| three `..._reddens_...` rows are self-plants | `test_a_changed_size_cell_reddens_the_row`, `test_a_changed_figure_reddens_the_pair` and `test_a_dropped_row_reddens_the_equality` prove the parser and the comparison inside the module that owns them; the evidence that the shipped rows redden is the shell plants of §"The review at `72b1cb0`" (`TN-4`) | tester | a plant is claimed as a plant of the shipped row without reverting the shipped line at a reviewed SHA | `RS-347`, opened by this landing with `RD-380` |
| the console's key map says nothing about `/launch` | `docs/design/interaction-guidelines.md:300` describes the browser's tab order over the skip link, the navigation, the toggle and the page's own controls; the five pickers of `/launch` and their own order are not described, and the plan's `I5` cell names a key map (`RD-380`) | product_designer | a manual pass over a preview, or a keyboard row for `/launch`, recorded in the same guide | `RS-348`, opened by this landing |
| the gate timing is a sample | the review read 210.220 s and the tester 212.459 s, against the `193.3–197.3 s` band this note records; no bound exists, and this landing's two samples are recorded beside them (`L6`) | tester | a bound stated with its samples and measured range | `RS-349`, carried from `RS-325` |
| no row reads a document's citation | the eleven `RV-7` lines and the six `RV-9` lines are green in every suite, and `grep -rn "a0b55f8\|72b1cb0\|:54\b\|:84\b" tests/` answered nothing at `8577345`, where this statement was written, while at this landing it answers **three lines** — `:378`, `:380` and `:418` of `tests/test_carrier_figures.py`, all three inside that module's own docstrings, `FloorCitationTests`' and `CitationAnchorTests`', and none inside a row; no row reads a duration either, and four consecutive rounds have returned nine carrier defects of this one class | tester + note owner + register owner | one row resolves each `:NN` anchor a document cites for a named module against that module, **or** the documents name declarations instead of line numbers and state the commit a reading belongs to beside it | `RS-361`, opened by the second validation (§"The second validation of `v2.5.0` at `8577345`") — **closed at this landing**: the claim is dated to `8577345` and the three lines this tree answers are stated. What still carries the gap is `RS-364` (the citation rows read the document, not the site) and `RS-366` (no row reads a prose figure) |
| the citation rows read the document, not the site | `FloorCitationTests` is a whole-document containment check, so a stale form restored at one site keeps the row green while any second occurrence of it survives in the same document, and `CitationAnchorTests` reads an anchor's **existence** and never its content, so `tests/test_v250_floor.py:NN` passes whether or not it holds the declaration it is cited for (the tester's plants C and F both stay green) | tester + note owner | a row asserts the declaration quote **per site**, **or** no document carries a line citation for `tests/test_v250_floor.py` in a current-tense sentence, **and** one anchor is resolved to the content it must name | `RS-364`, opened by the close-out review (§"The close-out review four returned defects, closed at this landing") |
| no row reads a prose figure | the census rows, the `Ran` rows, the declarations and the anchors are read by a row, and a figure stated in a sentence is read by none — every figure returned in four rounds lived in a paragraph, which is why `RV-10` reached four green suites before a reviewer re-derived it | tester + note owner | one row reads each prose figure a landing states, **or** the documents stop stating a figure outside a table a row parses | `RS-366`, opened by the close-out review (§"The close-out review four returned defects, closed at this landing") |

## The second validation of `v2.5.0` at `8577345`: nine increments stand, `I7` returned

Validated read-only at `85773451d01705ff8fa75e48ce3459b626966526`, phase `dev`,
gate interpreter `.venv/Scripts/python.exe` 3.14.10, census `/usr/bin/python3`
3.11.16; `git status --porcelain` empty before and after. No specification moved
since the previous validate (`git diff --name-only e88590f HEAD -- spec/
old_spec/` empty), so the phase ran on the same blob — `2d27b805…f192` / 4702,
`pins.verdict()` = `pinned`, pin `9d3c7fb` — and the gate suites answered
`Ran 126`, `OK`.

| Increment | Status | Evidence at `8577345` | Gap |
| --- | --- | --- | --- |
| `P0` | met | `test_spec_truthup` 44 green at the pinned blob; `S1-42`…`S1-46` in the authority | — |
| `I1` | met with reservations | `test_web_runtime` 23 (`4` skips) + `test_web_server` 46; `ServiceThread` `start`/`stop`, `Heartbeat` with its caller | `RS-276`, `RS-277`, `RS-313` |
| `I2a` | met | `tests/test_web_service.py:1108-1111` asserts set equality both ways (`VF-1` closed); `test_web_service` 74, `test_web_usage` 45 (`1` skip) | `RS-330` |
| `I2b` | met with reservations | `contracts.OLLAMA_MODEL_CELLS`; `test_web_providers` 34, `test_design_checklist` 52 (`VF-4`, `VF-5` closed) | `RS-333`, `RS-336`, `RS-337` |
| `I3` | met with reservations | `test_web_transcript` 32; `orchestration/web/document.py` | `RS-281` |
| `I4a` | met with reservations | `test_orchestration_choices` 21; `CHOICE_COLUMNS`, `validate_choice`, `resolve_choices`, the half-migration refusal | `RS-295`, `RS-303`, `RS-319` |
| `I4b` | met | `test_web_choices` 7, `test_web_pages` 39; six headers over six cells, every `<label for>` resolved | — |
| `I5` | met with reservations | `test_web_launch` 17; `docs/design/as-built/launch-surface.md` and `AS_BUILT_PAGES` nine (`VF-6` closed) | `RS-338`, `RS-348` |
| `I6` | met with reservations | `test_web_themes` 12, `test_web_hygiene` 42; ten `[data-theme]` blocks | `RS-336`, `RS-337` |
| `I7` | **not met** | the figures regenerate — gate `Ran 1955`, `OK (skipped=6)`, exit 0 in 200.122 s; the twelve increment suites collect `17 / 12 / 7 / 39 / 21 / 5 / 14 / 23 / 34 / 74 / 52 / 31`; the pin table equals `pins.py`; the census table's 42 counted rows equal their modules — but the corrections ship `RV-7`, `RV-8` and `RV-9` | `RV-7`, `RV-8`, `RV-9`; `RS-357`, `RS-358`, `RS-360`, `RS-361` |

The version document, [`docs/releases/v2.5.0.md`](../releases/v2.5.0.md), carries
the approved scope: its gate row reads 1955, its specification-gate row
`44 / 23 / 6 / 29 / 16 / 21`, its increment row the twelve readings above, and
every one of those was re-collected here and matches. Two of the three returned
defects are inside it — the floor citation (`RV-9`, `:95`) and the register
attribution (`RV-8`(b), `:124-125`) — and its `RV-5` row is accurate and stays.
This note carries all three: `:222`, `:281-282`, `:322`…`:324`, `:360` and
`CHANGELOG.md:116` for `RV-7`; `:223` and `:246` for `RV-9` (with a quoted `grep`
transcript that reproduces at no commit); `:246`, `:285-286` for `RV-8`.

Reproductions re-run here rather than taken on report (`L17`): the four modules
read `23 / 28 / 49 / 32` at `72b1cb0` and `27 / 31 / 52 / 34` at `a0b55f8`; the
floor reads `:57`/`:87` at HEAD and `:54`/`:84` at `a0b55f8`; the three sentences
are contradicted by `:245`'s own "two samples", by `git log -S"no other word"`
answering only from `e6658f8`, and by three of the census table's six failure
rows. The `tester` reproduced all three with its own `ast` censuses and added
`note:222` and the register's `:857` / `:885` to the `RV-7` site list, and the
register's `:799` / `RD-392` contradiction to `RV-8`(b). `RS-324` closes: the
release document now
names the skipped limbs in a row of their own. The decisions and reservations of
this step are `RD-403`…`RD-409` and `RS-361` in
[the register](run-0f551bf6afd1-decisions.md).

## The three carrier defects of the second validation, closed at this landing

`I7` was returned on `RV-7`, `RV-8` and `RV-9`, three carrier defects of the class
this release has returned four rounds in a row: a document stating a figure, a
commit or a line that its own artefact contradicts. Each is corrected here, and
the two that a reader could not have checked by hand are now read by a row.

| Finding | Command re-run in this worktree | Reading |
| --- | --- | --- |
| `RV-7`, the pre-correction census readings | the `ast` census of `git show <rev>:tests/<module>.py` — class-level `def test_`, the count `unittest` collects and `census_of` reads on disk — for the four modules | `72b1cb0` → **23 / 28 / 49 / 32**; `a0b55f8` → **27 / 31 / 52 / 34**; `3e0beb8` → **29 / 31 / 52 / 34**; this landing → **33 / 31 / 52 / 34**. The ten sites now name the commit each value belongs to, and `27` is stated as the `a0b55f8` figure, which is the reading `test_carrier_figures` carried there — `grep -c 'def test_'` over the same text reads **31** at `3e0beb8` and **35** here, because two lines of `tests/test_carrier_figures.py` mention `def test_` inside prose, so it counts two lines that define nothing |
| `RV-8`, three contradicted sentences | `sed -n '246p'` of this note; `git show a0b55f8:docs/tasks/orchestrator-gui-v2.5.0.md \| grep -n "no other word"`; the census table's own six failure rows | (a) the two timings are called **two samples**; (b) the corrected sentences are attributed to this note's `RV-4` row and its `FLOOR = 1953` quote, where they lived, not to a register row that never carried them; (c) the paragraph now states what the table does — a row the note does not measure carries its `BLK-` id, and a row it measures states its reading with the reservation that owns the cause, which is what `test_orchestration_sandbox` (`failures=3`, `RS-271`) is |
| `RV-9`, the floor cited at `:54`/`:84` | `grep -n "FLOOR" tests/test_v250_floor.py`; `git show 3e0beb8:tests/test_v250_floor.py \| grep -n "FLOOR = \|self.assertEqual(FLOOR,"` | at this landing the declarations read `:61` and `:91`; they read `:57`/`:87` at `3e0beb8` and `:54`/`:84` at `a0b55f8`, and every move was a paragraph above them. The six current-tense sites now name `FLOOR = contracts.SUITE_FLOOR` and `self.assertEqual(FLOOR, 1959, …)` and no line, so the next paragraph cannot stale them |

Two of those sites are read by a row from this landing on, and the second row
answers the class `RS-361` opened:

- `tests/test_carrier_figures.FloorCitationTests` reads the floor's two
  declarations back from `tests/test_v250_floor.py` — the expected text is the
  module's, never the document's — and holds this note and the release record to
  them. Its plant replaces the quoted assignment with `RV-6`'s `FLOOR = 1953` and
  the quoted number with a floor the tree no longer asserts, and both fail the
  comparison on the planted document alone.
- `tests/test_carrier_figures.CitationAnchorTests` resolves every
  `` module.py:NN `` anchor this note, the release record, the register and
  `CHANGELOG.md` state against the module it names: the file must exist, both ends
  of a `NN-MM` range must be inside it, and the range must not run backwards. Its
  plant moves the note's `tests/test_web_service.py:1108-1111` anchor past that
  module's last line, and the row reddens on the planted anchor alone.

What the second row reads is an anchor's **existence**, not its meaning: `:54`
existed and held `GATE_INTERPRETER = "3.14"`, which is why the floor's own sites
are held to their declarations as well (`RS-361`). No row reads a duration, and
none bounds one (`RS-362`); the bare `:NN` anchors, which name no module, are
outside the row's scope by construction (`RS-363`).

Readings taken here rather than taken on report (`L17`): the full gate `Ran
1959`, `OK (skipped=6)`, exit 0; the AST census **1959 over 70 modules**; the
specification gate `Ran 143`, `OK` (`44 + 23 + 6 + 33 + 16 + 21`); the twelve
increment suites at the counts recorded above, and the one module this landing
changes, `test_carrier_figures`, at 33; the blob
unchanged at `2d27b805…f192` / 4702 with `pins.verdict()` = `pinned`, so no
specification moved and no verdict is re-issued. The decisions and reservations
of this landing are `RD-410`…`RD-416`, `RS-362` and `RS-363`, with `RS-358` and
`RS-361` closed, in [the register](run-0f551bf6afd1-decisions.md).

## The close-out review four returned defects, closed at this landing

Review 4 ([`docs/plans/run-0f551bf6afd1-review-4.md`](../plans/run-0f551bf6afd1-review-4.md))
re-ran this landing's three closures at `dbe9226` and returned two blocking
findings (`RV-10`, `RV-11`) and two low ones (`RV-12`, `RV-13`) against this
note and the register. Only `I7` is re-opened: `P0`, `I1`, `I2a`, `I2b`, `I3`,
`I4a`, `I4b`, `I5` and `I6` keep the verdicts they hold, and nothing they were
accepted on moved.

| Finding | Reproduction re-run here | Reading at this tree |
| --- | --- | --- |
| `RV-10`, the census paragraph stated `test_carrier_figures` **31** for `3e0beb8` | `grep -n "review returned stale" docs/tasks/orchestrator-gui-v2.5.0.md`, then the `ast` census of `git show 3e0beb8:tests/test_carrier_figures.py` | **29** class-level `def test_` methods at `3e0beb8` — the count `unittest` collects and the count the same paragraph's parenthetical states — and **33** at this tree, which is the figure the module's own census row states. `31` was `grep -c`'s reading of the same text; the paragraph now states 29 at `3e0beb8` with that commit named, and 33 for this landing because the four rows of `RV-7` to `RV-9` add to it |
| `RV-11`, the sentence said the six failure rows carry "not a `BLK-` id" | `grep -n "BLK-POSIX-MODE" docs/tasks/orchestrator-gui-v2.5.0.md` beside the six `failures=` rows of the census table | three of the six carry `RS-262` **and** `BLK-POSIX-MODE` — `test_web_gate`, `test_web_runtime` and `test_web_server`, the POSIX mode rows — and the other three carry only `RS-` ids (`test_orchestration_sandbox` `RS-271`, `test_web_security` `RS-262`/`RS-276`/`RS-313`, `test_web_service` `RS-267`). The sentence now states a reading, the `RS-` id that owns the cause, and a `BLK-` id where the cause is a limb this host cannot measure |
| `RV-12`, the `RV-7` row named a collecting command that does not print its own figures | the `ast` census of `git show <rev>:tests/<module>.py` for the four modules, beside `git show <rev>:tests/test_carrier_figures.py \| grep -c 'def test_'` over the same text | census `23 / 28 / 49 / 32` at `72b1cb0`, `27 / 31 / 52 / 34` at `a0b55f8`, `29 / 31 / 52 / 34` at `3e0beb8`, `33 / 31 / 52 / 34` at `dbe9226` and here; the grep answers **31** at `3e0beb8` and **35** here, two lines that mention `def test_` in prose being counted as definitions. The row now names the `ast` census and says why the grep over-counts |
| `RV-13`, the reservation row said a `grep` over `tests/` "answers nothing" | `grep -rn "a0b55f8\|72b1cb0\|:54\b\|:84\b" tests/` | it answered nothing at `8577345`, where the statement was written, and answers **three lines** here — `:378`, `:380` and `:418` of `tests/test_carrier_figures.py`, all inside that module's docstrings and none inside a row. The row now dates the claim, states the three lines, marks `RS-361` closed and carries the gap as `RS-364` and `RS-366` |

Readings taken here rather than taken on report (`L17`): the full gate `Ran 1959`,
`OK (skipped=6)`, exit 0 — two samples of the same command, recorded with their durations in §3q of
[the register](run-0f551bf6afd1-decisions.md) and not restated here (`L6`,
`RS-362`); the AST census **1959 over 70 modules**, which equals `FLOOR` and
`contracts.SUITE_FLOOR`; the specification gate `Ran 143`, `OK` (`44 + 23 + 6 +
33 + 16 + 21`); `test_carrier_figures` `Ran 33`, `OK` on both interpreters; and
the authority blob unchanged at `2d27b805…f192` / 4702 with `pins.verdict()` =
`pinned` at pin `9d3c7fb`, so no specification moved and no verdict is
re-issued. This landing adds no test row, so the floor stays at **1959**
(`RD-394`), and no product code changed. The two reservation rows it carries,
`RS-364` and `RS-366`, are carried in the same register.

## Review 5's fresh attribution, closed at this landing

Review 5 ([`docs/plans/run-0f551bf6afd1-review-5.md`](../plans/run-0f551bf6afd1-review-5.md))
re-ran the four closures at `3771385` and found each of them sound. It returned
one sentence — the closing paragraph of the section above — as `RV-14`, **low**
and counted blocking by class (`L1`, `L16`). `I7` is re-opened on that sentence
alone: `P0`, `I1`, `I2a`, `I2b`, `I3`, `I4a`, `I4b`, `I5` and `I6` keep the
verdicts they hold, and nothing they were accepted on moved.

| Finding | Reproduction re-run here | Reading at this tree |
| --- | --- | --- |
| `RV-14`, the paragraph said this landing **opens** `RS-364` and `RS-366` | `grep -n "The two reservation rows" docs/tasks/orchestrator-gui-v2.5.0.md`, then the two ids in this note's reservation table and in the register | the opening is the close-out review's and the carriage is this landing's, as three artefacts agree: this note's table ends both rows "`RS-364`, opened by the close-out review" and "`RS-366`, opened by the close-out review" (`:417`, `:418`), register §3p opens both (`RD-422`, `RD-423`) under its heading "Reservations opened or closed by this step", and `RD-427` states that they are "carried from this step". The paragraph now reads "The two reservation rows it carries, `RS-364` and `RS-366`, are carried in the same register" — the review's own first wording for the fix |

Readings taken here rather than taken on report (`L17`): the full gate `Ran
1959`, `OK (skipped=6)`, exit 0 — one sample, with its duration in §3s of
[the register](run-0f551bf6afd1-decisions.md) and not restated here (`L6`,
`RS-362`); the AST census **1959 over 70 modules**, equal to `FLOOR` and
`contracts.SUITE_FLOOR`, with `SUITE_HISTORY` unmoved; the specification gate
`Ran 143`, `OK` (`44 + 23 + 6 + 33 + 16 + 21`) after this landing's own four
documents were written, not before; `test_carrier_figures` `Ran 33`, `OK` on
both interpreters, and `test_v250_floor` `Ran 3`, `OK (skipped=1)` on the census
interpreter; the finding-id sets `RF-1`…`RF-21` still 21 / 21 / 21 across this
note, the register and the release record; and the authority blob unchanged at
`2d27b805…f192` / 4702 with `pins.verdict()` = `pinned` at pin `9d3c7fb`, so no
specification moved and no verdict is re-issued. This landing adds no test row,
so the floor stays at **1959** (`RD-394`); it writes no product, `spec/`,
`old_spec/`, `agents/` or test byte. The sweep the class invites is **not**
taken (`RD-439`): the dated sentences this fifth round leaves looking stale —
`:417`'s "four consecutive rounds … nine carrier defects" and `:470`'s "four
rounds in a row" — are left exactly as they stand and flagged to this note's
owner, because they are records of the rounds they were written in. The
decisions and reservations of this step are `RD-440`…`RD-446` in
[the register](run-0f551bf6afd1-decisions.md).

## The third validation of `v2.5.0` at `f25d33f`: ten increments carry evidence, `I7` carries three reservations

Validated read-only at `f25d33f368c4fad991bcdb38cd7caae0d311ceb7`, phase `dev`,
gate interpreter `.venv/Scripts/python.exe` 3.14.10 and census
`/usr/bin/python3` 3.11.16; `git status --porcelain` empty before and after, and
this step writes no product, `spec/`, `old_spec/`, `agents/` or test byte.

**The specification gate of this phase (`agents/team_lead.md` rule 11).** Nothing
under `spec/` or `old_spec/` moved since review 6 — `git diff --name-only
8f723d7 HEAD -- spec/ old_spec/` answers nothing — so this phase ran on the blob
review 6 read: `2d27b805…f192` / **4702**, `pins.verdict()` = `pinned` at
`9d3c7fb`. It began with a `spec_specialist` pass in its own session anyway: the
specialist re-read `spec/orchestrator_gui.md` (81 declared ids), its mirror (the
same 81 ids; the `diff` of the two sets empty), the authority's `S1-42`…`S1-48`
and the pin procedure, and confirmed that each of the twenty-four asked-for
clauses is in force in exactly one file, that none is stated nowhere, and that
none is still refused by Part D. Its two findings are the new reservations
`RS-376` and `RS-377`; the gate suites below are green at that blob.

| Reading taken at this step | Command | Value |
| --- | --- | --- |
| the gate | `-m unittest discover -s tests` | `Ran 1959`, `OK (skipped=6)`, exit 0 — two samples of the same command, **202.867 s** before this step's two documents were written and **201.380 s** after them, no bound claimed (`L6`, `RS-362`) |
| the three floor readings | `scan_test_methods(Path("tests"))` by `ast`; `contracts.SUITE_FLOOR`; the floor module's two declarations | **1959 over 70 modules** = `SUITE_FLOOR = 1959` = `FLOOR = contracts.SUITE_FLOOR` beside `self.assertEqual(FLOOR, 1959, …)` |
| the twelve increment suites, one invocation | `-m unittest` over `test_web_launch`, `test_web_themes`, `test_web_choices`, `test_web_pages`, `test_orchestration_choices`, `test_orchestration_heartbeat`, `test_web_limbs`, `test_web_runtime`, `test_web_providers`, `test_web_service`, `test_design_checklist`, `test_design_asbuilt` | `Ran 329`, `OK (skipped=5)` = 17 + 12 + 7 + 39 + 21 + 5 + 14 + 23 + 34 + 74 + 52 + 31, the twelve figures the release record states, each also read by the `ast` census |
| the specification gate | the six modules `RD-297` names, one invocation | `Ran 143`, `OK` = 44 + 23 + 6 + 33 + 16 + 21 |
| the carrier module, both interpreters | `tests.test_carrier_figures` on 3.14.10 and on 3.11.16; `tests.test_v250_floor` on 3.11.16 | `Ran 33`, `OK` · `Ran 33`, `OK` · `Ran 3`, `OK (skipped=1)` |
| the two runtime modules beside them | `tests.test_web_server` and `tests.test_web_hygiene` | `Ran 88`, `OK` = 46 + 42 |
| five census rows, one module per process on 3.11.16 | `/usr/bin/python3 -m unittest tests.<module>` | `test_design_asbuilt` 31, `test_design_checklist` 52, `test_web_providers` 34, `test_web_transcript` 32, `test_web_usage` 45 — each equal to its tabled row |
| the six skipped limbs, enumerated | `-m unittest -v` over the three modules that skip | **4** `test_web_runtime` + **1** `test_web_limbs` + **1** `test_web_usage` = the gate's `skipped=6` |
| the authority blob and the pin | `git show HEAD:old_spec/acpgen_and_monitor.spec \| sha256sum` and `\| wc -l`; `pins.measure()`, `pins.verdict()` | `2d27b805…f192` / **4702**, `pinned` at `9d3c7fb`; the four rows of the pin table above reproduce commit by commit, and each pin commit touches `orchestration/pins.py` alone |
| the finding-id sets | `grep -oE "\bRF-[0-9]+\b"` and `\bRV-[0-9]+\b` over this note, the register and the release record | `RF-1`…`RF-21` in each, 21 / 21 / 21; `RV-1`…`RV-14` in the note and in the release record, `RV-1`…`RV-17` in the register |
| the closed sets the increments are judged on | `tests/support/contracts.py` | `MUTATING_ACTIONS` six rows, `THEME_OPTIONS` eleven, `OLLAMA_MODEL_CELLS` two seeded pairs, `AUTHORITY_MODULE_COUNT` 24 |
| the design corpus | `len(test_design_checklist.COMPONENT_NAMES)`, `len(test_design_asbuilt.AS_BUILT_PAGES)`, `grep -c '\[data-theme="' orchestration/web/assets/app.css` | **39** component names, **9** as-built pages, **10** theme blocks |

### The ten increments, one row each

Each row is this step's own reading at `f25d33f`; the evidence names the row that
would redden if the increment were removed, and the gap names the reservation
that owns what cannot be measured here.

| Increment | Status | Evidence at this commit | Gap |
| --- | --- | --- | --- |
| `P0` | **met** | `S1-42`…`S1-48` present once each in the authority (the amendment record's own dense sequence, `S1-48` last, held to `contracts.LAST_S1_ITEM`); `test_spec_truthup` 44, `test_spec_blob_pin` 23, `test_spec_authority` 6, all green; every pin commit touches `orchestration/pins.py` alone | — |
| `I1` | **met with reservations** | `test_web_runtime` 23 (`4` skips) and `test_web_server` 46 inside the readings above; `server.py:1831` is `service.start()`, `service.stop()` and its `join` sit in `main()`'s `finally`, and `with Heartbeat(store.directory, attempt_id)` is `orchestration/__main__.py:562` — the one production caller of `state.Heartbeat` | `RS-276`, `RS-277`, `RS-313`, `BLK-AF-UNIX`: `R-OG-16.1`'s end-to-end limb, `16.2`'s mount limb and `16.3`'s five actions are owed, not claimed, on a host without `AF_UNIX` |
| `I2a` | **met** | `test_web_service` 74 and `test_web_usage` 45 (`1` skip) green; `tests/test_web_service.py:1108-1111` compares the launched child's environment with **set equality** in both directions against `contracts.LAUNCH_ENV_KEYS`, so the `⊆` that `RF-21` returned is gone at source | `RS-330`; no provider CLI was run here (`RS-265`, `RS-278`), so the probe rows are stub readings |
| `I2b` | **met with reservations** | `test_web_providers` 34 and `test_design_checklist` 52 green; the size and quantization expectation is `contracts.OLLAMA_MODEL_CELLS`'s own two pairs, never the card that renders them | `RS-336`, `RS-337` (the pair set is a floor), `RS-264`, `RS-266`, `BLK-WEB-RENDER` |
| `I3` | **met with reservations** | `test_web_transcript` 32 green; `orchestration/web/document.py` exists, imports `html` alone, and §4 of the authority lists twenty-four modules of which seven are the web surface | `RS-281`: the live tail is asserted in process, never in a browser |
| `I4a` | **met with reservations** | `test_orchestration_choices` 21 green: two pairs stored, the pair kept across a retry, the five refused literals, the vanished model failing by name, the half-migration refused | `RS-295`, `RS-303`, `RS-319` |
| `I4b` | **met** | `test_web_choices` 7 and `test_web_pages` 39 green: six headers over six cells on every step row and over the empty state, every `<label for>` resolved, a v2.4.0-shaped root rendering `not recorded` and still answering | — |
| `I5` | **met with reservations** | `test_web_launch` 17 green; the corpus closes at **39** component names and **9** as-built pages, the eighth wireframe being `/launch`, and `docs/design/as-built/launch-surface.md` exists | `RS-338` (`#launch-result` carries no live region), `RS-348` (the key map says nothing about `/launch`), `RS-272`, `RS-264` |
| `I6` | **met with reservations** | `test_web_themes` 12 and `test_web_hygiene` 42 green; `THEME_OPTIONS` is eleven in both the contract and `server.py:387`, and the stylesheet carries ten `[data-theme="` blocks beside the system block | `RS-336`, `RS-337` |
| `I7` | **met with reservations** | the figures regenerate — `Ran 143` at the specification gate, the twelve increment counts, the pin table against `pins.py`, `RF-1`…`RF-21` equal in three documents — and the release record carries every clause group the plan delivers | `RV-15`, `RV-16`, `RV-17` stand at this commit (below). The console accepted review 6 in `dev` with reservations at `5e260e8`, so this step does not re-fail them (`agents/team_lead.md` rule 10, `RD-456`); each is one edit for the next implement pass |

### What the version document and this note carry

`docs/releases/v2.5.0.md` states every clause group the request names —
`R-OG-16`, `R-OG-17` with `R-OG-12.4`–`12.6` and `R-OG-13.3`–`13.5`, `R-OG-19`,
`R-OG-20` and `R-OG-18` — and its verification table's figures are the ones this
step collected: the four-figure gate reading, the specification gate's six
counts, the twelve increment counts, the pin at `9d3c7fb` and the blob at
`2d27b805…f192` / 4702. Its closed-set literals are those of the tree: 24 / 7 /
17 modules, 11 themes, six mutating rows, 39 component names, 9 as-built pages,
21 review findings.

| Evidence the approved scope asks for | Where it is | Reading at this commit |
| --- | --- | --- |
| a row per increment | this note's "Delivered in this run" table | nine rows for ten increments — `I2a` and `I2b` share one because they landed in one commit (`RD-305`) |
| the per-increment figures | the release record's "Increment suites" row | the twelve readings reproduce exactly, and their sum is the `Ran 329` of the one invocation above |
| the skipped limbs, named apart from the rows that pass | the release record's "Suite limbs" row | five of the six are named there, and all six are enumerated in this note's reading table; `RS-381` and `RV-17` own the gap |
| the blob's move, stated with its two figures | this note's "Authority blob pin" table | four rows, four reproductions; the owed sentence sits at `:45` of this note and nowhere else (`RS-380`) |
| the increments the release record does not name | `grep -c "I4a\|I6" docs/releases/v2.5.0.md` | **0**: the record carries both increments' outcomes and names neither increment (`RS-379`) |

### The three carrier defects of `I7`, re-derived here rather than taken on report (`L17`)

| Finding | Reproduction re-run here | Reading at `f25d33f` | What reads it |
| --- | --- | --- | --- |
| `RV-15` | `grep -n "opened by the close-out review" docs/tasks/orchestrator-gui-v2.5.0.md` | the two rows end at **`:418`** and **`:419`**, while the `RV-14` row cites `:417`/`:418`, the release record cites `:417-418` and the register carries both forms — three documents, still standing | no row: `CitationAnchorTests` resolves anchors a `.py` module carries, never a document's own line pointer (`RS-363`, `RS-364`) |
| `RV-16` | `sed -n '66p'` of this note beside `-m unittest tests.test_carrier_figures` | the `I7` cell states `test_carrier_figures` **23** (`Ran 23`), the module reads **33** and this note's census row states **33**; `ast` reads 23 at `72b1cb0` only, so the cell names no commit | no row: `GateFigureTests` reads `Ran NNNN` four-figure readings, and a three-figure cell is outside `ReleaseDocumentFigureTests`'s `## Verification results` table (`RS-366`) |
| `RV-17` | `-m unittest -v` over the three skipping modules | the release record's suite-limbs row names five of the six; the sixth is `test_web_usage.SidecarTests.test_the_reading_is_owner_only` (`BLK-POSIX-MODE`). Measured extension: three of the four `test_web_runtime` skips are the absent runtime root (`RS-267`) and the mode limb (`RS-262`), not `AF_UNIX` | no row: `CENSUS_ROW` matches passing census rows only, so no `skipped=` limb is read (`RS-370`) |

The six skipped limbs, each with its own cause, as the gate reports them:

| Module | Limb | Reason as printed | In the release record's row? |
| --- | --- | --- | --- |
| `test_web_runtime` | `EndpointSchemeTests.test_a_host_with_a_runtime_root_puts_the_endpoint_outside_the_workspace` | no runtime root on this host (`nt`) — `RS-267` | counted in "four", cause not stated |
| `test_web_runtime` | `EndpointSchemeTests.test_a_runtime_directory_open_to_others_is_refused` | no runtime root on this host — `RS-262` | counted in "four", cause not stated |
| `test_web_runtime` | `EndpointSchemeTests.test_the_endpoint_name_is_the_resolved_root_digest` | no runtime root on this host (`nt`) — `RS-267` | counted in "four", cause not stated |
| `test_web_runtime` | `ServiceThreadTests.test_a_refused_console_leaves_the_incumbent_listening` | no `AF_UNIX` on this interpreter — `BLK-AF-UNIX` | yes |
| `test_web_limbs` | `SidecarKeyTests.test_a_planted_key_reaches_neither_sidecar` | no POSIX mode on this root — `RS-262` | yes |
| `test_web_usage` | `SidecarTests.test_the_reading_is_owner_only` | no POSIX mode on this host — `BLK-POSIX-MODE` | no (`RV-17`) |

### What this validation does not do

It fixes nothing: a validation is read-only toward the product, the tests, the
specification and the documents it judges, so the three edits `RD-447`…`RD-449`
hand to implement stay with implement. It adds no test row, so the floor stays
**1959**; it moves no blob, so the ITSO verdict at `2d27b805…f192` / 4702 stands
as issued and withheld (`RD-331`); it records no secret. Its decisions are
`RD-455`…`RD-460` and the reservations it opens are `RS-376`…`RS-381`, in
[the register](run-0f551bf6afd1-decisions.md) §3u. Every increment the plan
scoped has landed, so the run's remaining list is empty (`RD-457`).
