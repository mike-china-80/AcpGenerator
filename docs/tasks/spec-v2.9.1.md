# Sections 51 to 53 of the v2.9.1 request

The operator's v2.9.1 request: the theme picker at the top (51), usage bars for every provider with
Auto-refresh on the Providers page (52), one console per port (53). The version row is not raised:
the v2.9.1 run does it.

## Blob pin of the release pair

Written in its own commit after the spec write (`d09de561214f4b6e2cf3037dedefef9b845046d5`).

| File | Before | After |
| --- | --- | --- |
| `spec/orchestrator_gui.md` | `cbe2f11603f3ef95717a20aacf28eab26b0e229f136523d0a060465b2f3673f0` 1756 lines | `8cb8d5bc3e4d9220daf6bcdd266e53a8f332c21eeb41ea8817a2e48b63e43ad4` 1816 lines |
| `spec/orchestrator_gui.fr.md` | `229e8ba950d070a2af60793218da30fe1ff076d3b79f6a9c8ade5545abf60444` 1750 lines | `bf440305e9bac19db12e62c4aeb3498ee1f1ab010c0b9f4349bc4774d89c83a2` 1819 lines |

Both blobs differ from the previous pin. The specification gate and the ITSO verdict must be
re-issued at the new blobs before the next landing.

## Re-pin for the v2.9.1 release write (`S1-63`)

`git rev-parse HEAD` before the write: `3fef48e780268a4f4230bb27a301168984250a33`. The write
(version row `v2.9.1` in both files, `S1-63` in `old_spec/acpgen_and_monitor.spec`) is commit
`7742d08825e1bb8d68707776de0b4e7b21fe8dc4`; the pin is in the commit that follows it. The first row
of the two files is the same `v2.9.1` row (`R-OG-25`).

| File | Before | After |
| --- | --- | --- |
| `spec/orchestrator_gui.md` | `8cb8d5bc3e4d9220daf6bcdd266e53a8f332c21eeb41ea8817a2e48b63e43ad4` 1816 lines | `1a6cb123b37345aaf551faeee6c3f4fff0ef6095e5f265637ad94cd874087dbf` 1817 lines |
| `spec/orchestrator_gui.fr.md` | `bf440305e9bac19db12e62c4aeb3498ee1f1ab010c0b9f4349bc4774d89c83a2` 1819 lines | `4c2c1ab970c4efa0ad8bea2a12e8beb9421cafa8473cf46db4a374ba5165f521` 1820 lines |

Both blobs differ from the previous pin. Regenerate with
`git show 7742d08825e1bb8d68707776de0b4e7b21fe8dc4:spec/orchestrator_gui.md | sha256sum` and `wc -l`
(the same for the `.fr.md` file). The specification gate (`tests/test_spec_blob_pin.py`,
`tests/test_spec_authority.py`) is re-run at the new blobs; the ITSO verdict must be re-issued at
them before the next landing (reservation in `docs/tasks/run-c3519a584202-decisions.md`, RD-5).
