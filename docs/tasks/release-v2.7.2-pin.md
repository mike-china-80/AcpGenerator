# Release v2.7.2: version row and pin

The release `v2.7.2` is the first row of the version table of both specification files
(`R-OG-25`), amended by `S1-60`. It corrects v2.7.1 after its delivery (`066eaac`): the usage-limit
stop (`R-OG-37`), the planning cost rules, and the terms of the visual refresh (`R-OG-38`).

## Blob pin of the release pair

Written in its own commit after the spec write (`167b9d5`; previous pin at `05b50f2`).

| | before | after |
| --- | --- | --- |
| `spec/orchestrator_gui.md` | `4bf393703125…` 1485 lines | `c7bae7887e9e…` 1486 lines |
| `spec/orchestrator_gui.fr.md` | `9256f20ddff0…` 1452 lines | `09ba246ae8ac…` 1453 lines |

Both blobs differ from the previous pin (the only change is the added version row). `PINS` and
`PINNED_COMMIT` in `orchestration/pins.py` are re-pinned. The ITSO verdict must be re-issued at the
new blobs before the next landing.
