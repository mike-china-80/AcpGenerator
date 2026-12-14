# Sections 39 to 46 of the v2.8.0 request

The operator's additions to the v2.8.0 request, written into both files of the release pair:
usage on the Providers page (39), the agent and model of every step (40), refresh (41), UX and UI
testing (42), the interpreter and SQLite advisory (43), UTF-8 (44), a shorter and stable suite (45)
and no step that waits without working (46). The version row is not raised: the v2.8.0 run does it.

## Blob pin of the release pair

Written in its own commit after the spec write (`git rev-parse HEAD`: `129b9dd28d40a10610882f37be7c041187bb1b87`).

| | before | after |
| --- | --- | --- |
| `spec/orchestrator_gui.md` | `c7bae7887e9e51d4b42ae9919838c2370176764a06c5099fe2a9a5a973f052d9` 1486 lines | `7ab137b177f59d7c21a652a8016a8b630a4fee6cc7588ea15e9a440b1eb9dcfc` 1652 lines |
| `spec/orchestrator_gui.fr.md` | `09ba246ae8acc45502b7ac6cd672d798e488fef8fbdbff5b8bd30350bd4846dd` 1453 lines | `2b7c8cdec7783a434e6d9c6c65eeac1c179a920edac3612185e43b0176d653ce` 1632 lines |

Both blobs differ from the previous pin. The specification gate and the ITSO verdict must be
re-issued at the new blobs before the next landing.

## Re-pin at v2.8.0 (run 4cdab36dab54, I0)

The version row `v2.8.0` and `S1-61` are written in commit `c84e8da29ad1d8fb203b3750e341eeb2d4f5973e`. The pin is written in its own commit after it.

| File | Before | After (at `c84e8da`) | Blob differs |
| --- | --- | --- | --- |
| `spec/orchestrator_gui.md` | `7ab137b1…` 1652 lines | `8efec9deab7b6be9613cb730d077485bd1538e99fc5741ae366b3bd9b53c6b39` 1653 lines | yes |
| `spec/orchestrator_gui.fr.md` | `2b7c8cde…` 1632 lines | `1a48386279509d4754709671150a345b40162775711b166ccbbe00552215ea01` 1633 lines | yes |

The spec gate (`test_spec_blob_pin`, `test_spec_authority`, `test_spec_truthup`, `test_carrier_figures`, `test_release_docs`) is re-run at the new blob; the ITSO verdict is re-issued at it (see the release document, "Verification results").
