# Flow: follow a run and act on it

Derived from: ## 22. The console's web surface and its two declared listeners (normative)

Owner: `ux_analyst` (`agents/ux_analyst.md`). Requirement: `spec/orchestrator_gui.md`
R-OG-33.2, R-OG-23.7, R-OG-26.4, R-OG-24.4. Scope: the run page (`/runs/{id}`).

## Goal

A person follows one run: its steps, the tasks of its implement step with their
state and durations, the agent that each role used and where its profile came
from, and the questions and controls the run offers. The person acts on it
(approve, stop, resume, retry) only through the controls that work.

## Steps

```mermaid
flowchart TD
  A[Open the run page] --> B[Read the step list and the current step]
  B --> C{Implement step declares tasks?}
  C -->|no| E[Read the transcript of the step]
  C -->|yes| D[Read the task rows: state, agent, duration, shard]
  D --> E
  E --> F{Question or plan review waiting?}
  F -->|yes| G[Answer the question or approve the plan]
  F -->|no| H{Run stopped or failed?}
  H -->|failed| I[Retry the step or resume]
  H -->|running| J[Stop at a step boundary]
  G --> B
  I --> B
  J --> B
```

## What the page shows for a task row

| Column | Meaning | Source |
| --- | --- | --- |
| Task | Identifier from the plan's `acp-tasks` block | Plan file |
| State | `queued`, `running`, `done`, `merged`, `failed` or `blocked`, with the reason of a failure | Store |
| Agent | Agent kind of the developer | Store |
| Duration | Elapsed time of the task's checks, shown with its start and end in the viewer's time zone | Store (UTC), formatted in the browser (R-OG-27) |
| Shard | Duration of each test shard of the full-suite gate, when that gate ran | Store |
| Role source | `project` or `console` for each role's profile | Run record (R-OG-24.4) |

The rows are read-only. A row offers no button; the only actions are the run's
own controls, and each of them either works or says why it does not.

## Decisions the flow records

- No task row is inert: a row either links to its transcript or shows its reason
  as text (R-OG-22.1).
- The page has no horizontal scrollbar from 320 px; a wide table folds into a
  stacked list under that width.
- Times are read from stored UTC values and shown in the viewer's system zone
  through one formatter (R-OG-27).

## Acceptance checks of the flow

- A served stub run lists every task with a state, and every task and shard with a
  duration.
- A failed task names its reason on its row, and the step message lists the
  blocked tasks.
- The page at 320 px has no horizontal scrollbar.
