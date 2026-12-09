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
| `I4b` page fields and per-attempt display | `orchestration/web/views_json.py` (`choice_text`, `NOT_RECORDED`, the fields), `server.py` (the run page's `data-choice-for` cell and the transcript page's `Produced by:` line), `tests/test_web_choices.py` | `test_web_choices` 7: the stored pair renders, a v2.4.0-shaped root says `not recorded` and still answers `200`, the API carries both |
| `I5` launch surface | `server.py` (`/launch`, `render_launch_page`, `new_run_link`, `THEME`/`NAV` rows), `app.js` (`stepChoices`, `applyToAll`, `launchFlow`, `location.assign`), `app.css` (fieldset, focus ring, wrap), `bridge.py` (`launch` carries `--choice`), `__main__.py` (`start`'s three options), `views_json.py` (`launch_steps/agents/models`), `tests/test_web_launch.py`, `tests/test_web_pages.py` (the matrix and the control row) | `test_web_launch` 17: one link with `target`/`rel`, no `<form>`, no `window.open(`, five labelled pickers, apply-to-all, one child per confirmed launch, none unconfirmed, a refused literal spawns nothing, reflow and focus at source |
| `I6` ten themes | `orchestration/web/assets/app.css` (ten `[data-theme]` blocks + the system block), `server.py` (`THEME_OPTIONS`, `theme_block`), `app.js` (the picker, `dataset` only), `tests/test_web_themes.py`, `tests/test_web_hygiene.py` (per-block parser), `tests/support/contracts.py` | `test_web_themes` 12: eleven options, ten blocks each redefining all four tokens and its scheme, every pair in its own block, a planted `#cccccc` in Sand reddens Sand only, one planted pair per theme reddens it |
| `I7` release record and the third write | `old_spec/…spec` (`S1-48`), `orchestration/pins.py` (re-pin), `docker`-free figures: `docs/releases/v2.5.0.md`, `CHANGELOG.md`, this note, `docs/design/component-inventory.md`, `tests/support/contracts.py` | spec gate green at `2d27b805…f192`/4702; `pins.verdict()` = `pinned`; the foot of this note carries the figures |

### The four `I1` defects, closed by re-running their reproductions (`L17`)

| Id | Reproduction the review recorded | Command re-run here | Reading at this commit |
| --- | --- | --- | --- |
| `RF-1` | `bridge.serve_in_thread(root).start()` with no stop/join fails the temp-dir cleanup 3 in 6; the row that reddens is `test_web_server.StartupTests.test_the_bind_plants_intercept_the_class_that_opens_the_socket` | `.venv/Scripts/python.exe -m unittest tests.test_web_runtime tests.test_web_server` | `Ran 55`, `OK`. The new control drives `main()` with `serve` replaced and asserts the page's thread is not alive; **the plant reddens it**: removing `main()`'s `finally` gives `AssertionError: True is not false : the page left its service thread running (RF-1)` |
| `RF-2` | POSIX: A binds → B refused → `stop(B)` → endpoint gone → C binds a second writer | `.venv/Scripts/python.exe -m unittest tests.test_web_runtime.ServiceThreadTests` | `OK`. `stop()` unlinks only when `bound`; the planted unconditional unlink gives `AssertionError: False is not true : a service that never bound removed another's endpoint`. The three-console transcript is `BLK-AF-UNIX` on this interpreter (`RS-276`) and runs where the family exists |
| `RF-3` | `build_server` returned a page while `service.error` was set a moment later | same command | `OK`. `start()` waits on `ready`; the plant (`pass  # no wait`) reddens three rows including `test_start_answers_with_the_bind_outcome_settled` |
| `RF-4` | `grep -rn "\.heartbeat(" --include=*.py . \| grep -v ^./tests/` → empty | same command, then the scan again | the scan now answers `state.py` and `__main__.py`. `run_steps` beats around each attempt; removing the `with Heartbeat(...)` block gives `AssertionError: unexpectedly None : no beat was started for the step` |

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

## Verification

Full suite after each landing, on the gate interpreter
(`.venv/Scripts/python.exe` 3.14.10): `-m unittest discover -s tests`.

| Landing | Gate reading (3.14.10) |
| --- | --- |
| `P0` + `I1` (`4d1a297`) | `Ran 1723 … OK`, exit 0 — **the pre-landing baseline**, corrected per `RF-6`; the post-landing tree carried 1752 test methods by the same AST scan |
| `I2a`/`I2b` (`2093c85`) | `Ran 1802 … OK`, exit 0 |
| `I3` (`e01112d` + re-pin `6541d59`) | `Ran 1834 … OK`, exit 0, 180.5 s measured once (196.0 s at the review's rerun — the band is 180–196 s and it is a band, not a bound) |
| `I1` repair + `I4a` + `I4b` + `I5` + `I6` (`ae528fa`, with the two test re-aims of the closing commit) | `Ran 1918 … OK (skipped=6)`, exit 0, **183.5 s** — the floor asserted by `tests/test_v250_floor.py` (`FLOOR = SUITE_FLOOR = 1918`), with a deleted test reddening it. A second full run of the same tree is recorded below: the `RF-1` red the review reproduced does not return |
| `I7` (`9d3c7fb` write, `c2c7476` re-pin) | spec gate green at the new blob; `pins.verdict()` = `pinned` |

Two consecutive full runs of this tree, both green:
`Ran 1918 … OK (skipped=6)`, exit 0, **183.5 s** and **191.8 s**. That is the
`RF-1` class answered by measurement rather than by a claim: the review saw two of
two red at `c41d77c`, and this tree answers two of two green with the same
command, because no exit from `main()` leaves the service thread running
(`RS-290`'s reopen condition is three consecutive clean runs at one reviewed SHA;
two are recorded here and the third belongs to the review).

Three gate rows, and only one of them is a verdict: 3.14.10 full discover (the
green), the 3.11.16 census with its per-module table (below), and the targeted
module runs for clause readings. The census is never a verdict (`RD-293`,
`RS-271`).

### The 3.11.16 census

`/usr/bin/python3 -m unittest discover -s tests` collects fewer modules (the
`ruamel` peers are absent) and its 17 import errors are environment, not code.
It is recorded as a census: `Ran 1083`, `FAILED (failures=21, errors=34)` at
`cfc31a7` in 163.0 s. The words "not a regression" are **withdrawn** until a
parent-commit comparison exists; the per-module cause table remains owed to
`I7`'s owner and is `RS-271`'s reopen condition.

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
- The ITSO verdict at the `S1-48` blob is **owed** and re-issued in the review
  phase (`RS-275`); no earlier verdict carries over.
