# Orchestrator GUI — human-readable mirror (English)

> Derived from spec/orchestrator_gui.spec — the .spec file is the single
> authority; this mirror states no rule the .spec does not state.

## What this is

A web interface, served from a Docker container, to manage the ACP (agent
control plane) run flow and the agent role profiles in `agents/`. It replaces
the earlier idea of a local tkinter window.

## What you can do with it

- **Watch the flow**: list of runs, per-step status refreshed every second,
  transcript viewer with live tail, everything redacted (`***REDACTED***`).
- **See pending questions**: the open operator decisions (ODs) and
  clarification questions, each with its numbered options and the
  `recommended` option clearly marked. The page only displays them — answers go
  through the `operator_delegate` in the primary thread.
- **Browse the profiles**: every `agents/*.md` role profile with the quality
  dimension it gates; edit a profile only through a draft pane behind an
  explicit confirmation.
- **Drive the hub**: a REST API (`/api/hub/*`) so an external hub can read the
  aggregated status, fetch the pending interrogations, deliver their answers
  under a single-use hub token, and monitor the jobs (steps, attempts, retries,
  elapsed time, decisions register). Every hub call is audit-logged and
  redacted.

## How it runs

`docker build` from the Dockerfile next to the spec, then `docker run` with the
console state mounted read-only and the port published on loopback only
(`127.0.0.1`). A non-loopback bind is refused. No secret ever enters the image
or its environment. Clean shutdown on SIGTERM.

## Safety rules

Read-only by default. Every mutating action (stop/resume/retry, token issuance,
profile draft write, hub answer) requires a valid two-phase token or an
explicit `confirm: true` in the same request. The interface never kills a
process and never writes under `spec/`.

## Where the rules live

All normative clauses, route tables, requirement IDs (`R-OG-*`) and acceptance
checks are in [spec/orchestrator_gui.spec](orchestrator_gui.spec) (component
v1.2). See also [spec/monitoring.spec](monitoring.spec) for the monitoring
feature set exposed over HTTP, and [AGENTS.md](../AGENTS.md) for the team
workflow and the blob pin.
