# Re-pin at v2.9.0 (run 9044db6c9e39, I0)

The version row `v2.9.0` and `S1-62` are written in commit `9b2c0d061f564f5c57e48227624308d7ac7a8f04`
(parent `f26a8e2cf475d149a9c474146528c6adf08d22dd`). The pin is written in its own commit after it.
Figures measured with `git show <rev>:<file> | sha256sum` and `| wc -l`.

| File | Before | After (at `9b2c0d0`) | Blob differs |
| --- | --- | --- | --- |
| `spec/orchestrator_gui.md` | `82be5a46f0e826e0abfd45bc863bee49acc03c0319fc246261dfee9b5dbea6b8` 1755 lines | `cbe2f11603f3ef95717a20aacf28eab26b0e229f136523d0a060465b2f3673f0` 1756 lines | yes |
| `spec/orchestrator_gui.fr.md` | `502bbe2af88525d68fd121ac84da26893d2d2444caf5edd1ebf72dfdee7100da` 1749 lines | `229e8ba950d070a2af60793218da30fe1ff076d3b79f6a9c8ade5545abf60444` 1750 lines | yes |

Both files carry the same first version row `v2.9.0` (R-OG-25). The specification gate
(`test_spec_blob_pin`, `test_spec_authority`, `test_spec_truthup`, `test_carrier_figures`,
`test_release_docs`) is re-run at the new blob; the ITSO verdict is re-issued at it.
