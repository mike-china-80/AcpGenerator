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

What this host cannot measure: the gate interpreter carries no `AF_UNIX`, so
`R-OG-16.1`'s end-to-end action, `16.2`'s mount limb and `16.3`'s five actions
are recorded as owed (`RS-276`, `BLK-AF-UNIX`) rather than claimed, and the
POSIX endpoint halves are measured on the census interpreter only (`RS-277`).

## Verification

Full suite after each increment, on the gate interpreter
(`.venv/Scripts/python.exe` 3.14.10): `-m unittest discover -s tests`, with the
count and the floor in `the run's own checks`. The floor is asserted by
`tests/test_v250_floor.py` (1723 on the gate interpreter, a named skip
elsewhere).

## Known limitations

No feature is implemented yet. Whether each CLI reports its limits without an
interactive terminal has not been verified.
