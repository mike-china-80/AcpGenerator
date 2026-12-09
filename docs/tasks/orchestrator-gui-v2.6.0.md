# Task: orchestrator GUI v2.6.0

## User-visible changes

Preparation only. The [working specification](../../spec/orchestrator_gui.md)
asks for a model combo box fed by each agent's catalogue and an optional model per
role (R-OG-20.5 to R-OG-20.7), a task branch created before the first step of
every new request (R-OG-21), controls that work on every page, an automatic usage
reading on each load of the Providers page, and pages with no horizontal
scrollbar (R-OG-22, R-OG-17.1). The release version is `v2.6.0`. The run launched
from the block in [notes.md](../../notes.md) implements it.

## Governance landings

Three role profiles are changed on the operator's own authorisation of
2026-12-09, each in its own commit: `agents/product_designer.md` (runnable,
measured results, the existing baseline first, deliverables sized to the change,
a generic-interface check) and `agents/tester.md` (section 1b: a census of every
control and a paired plant, no dead control) and `agents/team_lead.md` (rule 6: the
pre-check of operator decisions is a gate; a decision that carries a recommended option
from the architect, the ITSO, the product designer or the spec_specialist is auto-resolved).

## Authority blob pin

| | `HEAD` | sha256 | lines |
| --- | --- | --- | --- |
| Earlier pin | `9d3c7fb` | `2d27b80575d835c31dd1a175b23653b12498ddcb90a58a8d5e5c7cf8331df192` | 4702 |
| New pin | `1264d59` | `6bb59f0ad9bcd112d4c2e3d49e4a47c17d3a8933d11c2d72a2e1a20649a60bf4` | 4709 |

The blob differs, so the specification gate and the ITSO verdict are owed at the new blob before the next landing.

## Known limitations

No feature is implemented yet. The Providers buttons are known to do nothing in
`v2.5.0`; their cause is for the run to find. The rendering of R-OG-22.3 cannot be
measured without a browser here and is left to the operator's preview.
