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
