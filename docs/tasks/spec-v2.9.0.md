# Sections 47 to 50 of the v2.9.0 request

The operator's v2.9.0 request (`docs/design/v2.9.0-master-prompt.md`), written into both files of the
release pair: one identity for the console (47), its pages and the Agent Activity Map (48), the
independent design critic and QA (49), and the resume by itself after a usage limit (50, the operator's
report that the 2026-12-13 run never resumed). The version row is not raised: the v2.9.0 run does it.

The uncommitted earlier attempt at v2.9.0 stays in `git stash` and is not reused.

## Blob pin of the release pair

Written in its own commit after the spec write (`216cf0e1b98c2e7dc3ca3aead82f81502f25220e`).

| | before | after |
| --- | --- | --- |
| `spec/orchestrator_gui.md` | `8efec9deab7b6be9613cb730d077485bd1538e99fc5741ae366b3bd9b53c6b39` 1653 lines | `82be5a46f0e826e0abfd45bc863bee49acc03c0319fc246261dfee9b5dbea6b8` 1755 lines |
| `spec/orchestrator_gui.fr.md` | `1a48386279509d4754709671150a345b40162775711b166ccbbe00552215ea01` 1633 lines | `502bbe2af88525d68fd121ac84da26893d2d2444caf5edd1ebf72dfdee7100da` 1749 lines |

Both blobs differ from the previous pin. The specification gate and the ITSO verdict must be
re-issued at the new blobs before the next landing.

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
