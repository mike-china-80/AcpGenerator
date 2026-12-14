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
