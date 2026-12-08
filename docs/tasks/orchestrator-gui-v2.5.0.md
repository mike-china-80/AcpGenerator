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

## Verification

Full suite after the removal and this pin: see the run's own checks. The count
drops with the withdrawn tests.

## Known limitations

No feature is implemented yet. Whether each CLI reports its limits without an
interactive terminal has not been verified.
