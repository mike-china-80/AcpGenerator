# Sections 59 to 65 of the v2.9.3 request

Consult any model (59), retained Gemini points (60), agy over ACP (61), Launch defaults (62),
the flow map (63), real delegations per run (64), sorting of the runs (65), and the locked header
(R-OG-58.6), and the version in the footer (66). The version row is not raised: the v2.9.3 run does it.

## Blob pin of the release pair

Written in its own commit after the spec write (`5f6369f7d7dd876aac4729c69c83e602ba7203b5`).

| File | Before | After |
| --- | --- | --- |
| `spec/orchestrator_gui.md` | `ca7cda33b00d1c96222f198438d447901cd71eb2fd002fdb1f3eaa15ad054a79` 1896 lines | `a7080ebd22b1bd13488146f8ee2a208eef6b771331005f41f7f1a57f4c477345` 2066 lines |
| `spec/orchestrator_gui.fr.md` | `001d651e9ca9ff8806e804eb2121b91bc00aac71c0644a6907f67b122cf153a4` 1909 lines | `0b1596c60d227d3236942408617401d0fee909da2c71ae0f1c3009318fb2a621` 2094 lines |

Both blobs differ from the previous pin. The specification gate and the ITSO verdict must be
re-issued at the new blobs before the next landing.
