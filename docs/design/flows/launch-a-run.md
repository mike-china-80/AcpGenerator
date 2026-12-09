# Flow: launch a run

Derived from: ## 22. The console's web surface and its two declared listeners (normative)

Owner: `ux_analyst` (`agents/ux_analyst.md`). Requirement: `spec/orchestrator_gui.md`
R-OG-33.2 and R-OG-31. Scope: the launch window of the console page (`/launch`).

## Goal

A person starts one run, from a typed request or from a spec file, on the console's
own checkout or on a listed target project, with the agent and model of each step,
and chooses whether the run delivers when it completes. The person then lands on
the run page (see [follow-a-run-and-act.md](follow-a-run-and-act.md)).

## Steps

```mermaid
flowchart TD
  A[Open Launch] --> B{Request source}
  B -->|typed request| C[Type the request]
  B -->|spec file| D[Give the spec file under spec/]
  C --> E[Choose project, phase, branch]
  D --> E
  E --> F[Set developers at once, Deliver at the end]
  F --> G[Choose agent and model per step, optional]
  G --> H[Launch]
  H --> I{Service answers}
  I -->|ok| J[Run page opens and follows the run]
  I -->|refused| K[One line names the field; no run is created]
  K --> E
```

## Current and proposed path

| Step | Current (v2.6.0 page) | Proposed (v2.7.0, this flow) | Change |
| --- | --- | --- | --- |
| Request source | Spec file only; the typed request is disabled | Typed request is enabled and launched as its own run; an empty one uses the spec file | Removes a dead field (R-OG-31.1) |
| Target | Always the console checkout | Project selector fed by the allow-list, default "The console's own checkout" | Adds one optional selector (R-OG-24.1, 24.3) |
| Developers at once | Not offered | Numeric field, empty means the default (20) | Adds one optional field (R-OG-23.2) |
| Delivery | Always suppressed by the launch argv | "Deliver at the end" checkbox, checked by default | Adds one checkbox (R-OG-29) |
| Agent and model per step | Pickers per step, model read from the catalogue | Unchanged in shape; a catalogue that cannot be read shows its reason and a working Refresh | No new control (R-OG-31.2) |
| Launch | Enabled | Enabled; refused values are named in one line, and the form keeps every value typed | Refusals name the field (R-OG-31.3) |

## Decisions the flow records

- The launch control is never disabled for lack of proof. It is disabled only when
  neither a spec file nor a typed request is given, and then the reason is text on
  the page (R-OG-31.3).
- The project selector never accepts a free path: the choices are the allow-list
  (R-OG-24.3).
- Unchecking "Deliver at the end" adds `--no-deliver` to the launch and nothing
  else; every gate of the command line still applies (R-OG-29).

## Acceptance checks of the flow

- A typed request launches a run; an empty request launches the spec file.
- An unlisted project and a developer count of `0`, `-3` or text are each refused
  by name, and no child process is started.
- The recorded argv has no `--no-deliver` by default and has it when unchecked.
