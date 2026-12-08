# Task: orchestrator GUI v2.5.0

## User-visible changes

Preparation only. The [working specification](../../spec/orchestrator_gui.md) now
asks for page actions that work on this host (R-OG-16), usage gauges read from
each CLI's status command first (R-OG-17), "Test" and the Ollama model actions
(R-OG-12, R-OG-13), ten themes (R-OG-18), and run phases, readable
transcripts and the run plan (R-OG-19), and a launch window with an agent and
model per phase (R-OG-20). One component is withdrawn with its code,
tests, specifications and every mention (`S1-41`); git history keeps the earlier
commits. The release version is `v2.5.0`.
The run launched from the block in [notes.md](../../notes.md) implements it.

## Authority blob pin

| | `HEAD` | sha256 | lines |
| --- | --- | --- | --- |
| Previous pin | `045643f` | `a01dee043df33297177df1098cb055e24161eecbc83b1fb97fd71bd6a94abf25` | 4605 |
| Earlier pin | `678e674` | `b62f4f9b1ab674c37d52845c4e02f23fb0d232b74e0c507fa2a4127f109cc777` | 4609 |
| v2.4.0 pin | `c0f48f4` | `7e5988f415e5727be3d1d0b2d05c54e20497009ac2316eb4aa982f8f80adf94c` | 4554 |
| This run's amendment write (P0) | `d1a4e73` | `e3c5db54d5577dd4473f3c4b21356bd78c8318a4df2c15c3ecf69fa53575461a` | 4662 |
| New pin | `c0f48f4` | `7e5988f415e5727be3d1d0b2d05c54e20497009ac2316eb4aa982f8f80adf94c` | 4554 |

The blob differs, so the specification gate and the ITSO verdict are owed at the
new blob before the next landing.

## Delivered in this run

| Increment | Files | Checks |
| --- | --- | --- |
| `P0` amendment write | `old_spec/acpgen_and_monitor.spec` (`S1-42`..`S1-46`), `spec/orchestrator_gui.md` and its French mirror, `orchestration/pins.py`, `tests/support/contracts.py`, `tests/test_v250_floor.py`, `tests/test_carrier_figures.py`, `tests/test_spec_truthup.py` | `pins.verdict()` = `pinned`; `test_spec_truthup`, `test_spec_blob_pin`, `test_spec_authority`, `test_release_docs`, `test_static_scans`, `test_carrier_figures`, `test_v250_floor` |
| `I1` one command, one service | `orchestration/bridge.py` (`bind_listener`, `ServiceThread`, `serve_in_thread`, `peer_refusal`, the endpoint scheme), `orchestration/web/server.py` (`build_server(start_service=…)`, `stop_service`), `orchestration/state.py` (`owner`/`heartbeat`, `_migrate_scope`, the veto in `recover` and `stop`), `tests/test_web_runtime.py` | `tests/test_web_runtime.py` (19 tests, 3 host skips); the served-tier suites unchanged |
| `I2a`/`I2b` usage and the provider controls | `orchestration/bridge.py` (the status parser, the three sources, the reading sidecar, the reading and model sidecars, `usage`/`provider`/`model` actions, the loopback guard), `orchestration/web/views_json.py` (reading and measurement accessors, the usage estimate, the measured scope), `orchestration/web/server.py` (three mutating rows, the gauge, the estimate, the disabled-with-reason controls, `service_state`), `orchestration/web/assets/{app.js,app.css}`, `docs/design/{component-inventory,interaction-guidelines,orchestrator-console}.md`, `tests/test_web_usage.py`, the re-aimed pins of `tests/test_web_{providers,pages,security,hygiene,service}.py`, `tests/test_design_checklist.py`, `tests/support/contracts.py`, `tests/test_carrier_figures.py` | `tests/test_web_usage.py` (45 tests, 1 host skip); full discover `Ran 1802 ... OK` on 3.14.10 |
| `I3` the run page, its transcript and its plan | `orchestration/web/document.py` (new: the pure renderer), `orchestration/web/views_json.py` (`AGENT_STEP_ORDER`, `step_duration`, `plan_text`, the ordered `run_detail`), `orchestration/web/server.py` (`/runs/{id}/steps/{step}`, `step_rows`, `plan_block`, `render_transcript_page`, `server.workspace`), `orchestration/web/assets/app.js` (the live tail), `old_spec/acpgen_and_monitor.spec` (`S1-47`, the list at twenty-four files), `orchestration/pins.py`, `docs/design/component-inventory.md`, `tests/test_web_transcript.py`, the re-aimed pins of `tests/test_web_{pages,read_api,security}.py`, `tests/test_orchestration_module_manifest.py`, `tests/test_spec_truthup.py`, `tests/support/contracts.py` | `tests/test_web_transcript.py` (32 tests); `test_spec_blob_pin`, `test_spec_authority`, `test_carrier_figures`, `test_orchestration_module_manifest` green at `pins.verdict()` = `pinned` |

What this host cannot measure: the gate interpreter carries no `AF_UNIX`, so
`R-OG-16.1`'s end-to-end action, `16.2`'s mount limb and `16.3`'s five actions
are recorded as owed (`RS-276`, `BLK-AF-UNIX`) rather than claimed, and the
POSIX endpoint halves are measured on the census interpreter only (`RS-277`).
The five provider status commands, the on-disk data paths and the local model's
pull have not been run against installed CLIs or a live Ollama (`RS-265`,
`RS-278`, `RS-266`), and the painted gauge, the disabled-button appearance and
the confirmation dialog stay `BLK-WEB-RENDER` (`RS-264`).

## Verification

Full suite after each increment, on the gate interpreter
(`.venv/Scripts/python.exe` 3.14.10): `-m unittest discover -s tests`. The gate
readings this run, each re-run after the increment it covers:

| Landing | Gate reading (3.14.10) |
| --- | --- |
| `P0` + `I1` (`4d1a297`) | `Ran 1723 ... OK`, exit 0 |
| `I2a`/`I2b` (`2093c85`) | `Ran 1802 ... OK`, exit 0 |
| `I3` (`e01112d` + re-pin) | `Ran 1834 ... OK`, exit 0, 180.5 s |

The floor is asserted by `tests/test_v250_floor.py` — `FLOOR = 1834` on the gate
interpreter, a named skip elsewhere (`BLK-GATE-CENSUS`, `RS-271`). The census
interpreter (3.11.16) is a census and never a verdict (`RD-293`).

## Known limitations

The agent and model per step (`R-OG-20`), the launch surface (`R-OG-20.1`,
`20.4`), the ten themes (`R-OG-18`) and the release record are **not**
implemented yet: they are the increments `I4a` to `I7`, and
[the run's decisions](run-0f551bf6afd1-decisions.md#3a-what-this-attempt-did-not-deliver)
lists them so the next attempt starts from a list.

Whether each CLI reports its limits without an interactive terminal has not been
verified (`RS-265`), the on-disk data paths the probe tries are provisional
(`RS-278`), a model download's progress is not measured (`RS-266`), the painted
gauge, disabled-button appearance, opened confirmation, collapsed transcript
detail and appended record stay `BLK-WEB-RENDER` (`RS-264`, `RS-281`), and the
ITSO verdict at the `S1-47` blob is owed, not taken (`RS-275`).
