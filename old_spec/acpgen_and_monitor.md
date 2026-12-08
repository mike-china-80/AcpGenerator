# AcpGenerator authority — human-readable mirror (English)

> Derived from old_spec/acpgen_and_monitor.spec — the .spec file is the single
> authority; this mirror states no rule the .spec does not state.

## What this is

The release authority of the repository (release v2.4.0). One file merges four
parts, each with its own section numbering:

- **Part A** — the local agent control plane: the `orchestration` console
  (create/start/status/show/stop/resume/retry/approve, agent detection and
  control, sandboxes, transcripts, MCP server, monitoring GUI), its module
  layout, guardrails, two-phase tokens, exit codes, and the run-phase rules.
  §11.5 records what a blocked run is asked and how: the questions register,
  its 80-column block, the mask applied at write and at every print, and the
  writer's identity stamp. The console never waits on stdin: only
  `start --stdin` prompts. Nothing
  blocks in a `dev` run. `--max-retries`
  defaults to 50. Section 20 documents the end of a run: the ACP flow,
  the eleven `agents/` profiles with the dimension each gates (including
  `operator_delegate`, which gates none), and the console, whose presentation it
  reaches by citing §11.5 rather than restating it. §11.6: the console writes
  each run's plan to `docs/plans/run-<RUN_ID>-plan.md` after `plan` and
  `plan-review`, and commits that file alone on a `task/*` branch. §11.7: a run
  split into increments continues until `validate` lists none left, and is
  delivered only then; a cycle that does not shorten the list costs a retry.
  §11.8: in `dev`, the third refusal in a row of `review` or `validate` is
  accepted, with its findings recorded as reservations. §11.9: planning receives
  what earlier runs were refused for.
- **Part B** — `acpgen`, the mapping generator: CDC_view metadata discovery to
  Raw Data Vault 2.1 model generation and ODT deployment commands.
- **Part C** — a pointer only: the `achat` monitoring component lives in
  [old_spec/monitoring.spec](monitoring.spec); Part C carries no behaviour clause of
  its own.
- **Part D** — the orchestrator web component (`R-OG-*`), a draft not in
  force.

## How to read it

- The header table carries the single `Version` row every reader resolves
  (release version); each part carries a `Component version` row.
- Normative clauses use RFC 2119 keywords and stable IDs (`R-A-nn`, `R-B-nn`);
  every clause pairs with a `*Check:*` acceptance line.
- §0 of the whole file states the approval gate: proposals from the Product
  Designer or Architect never override a clause by themselves.
- Security clause sets are pinned by blob (sha256 + line count in
  `orchestration/pins.py`); a write to the specification moves the blob and
  voids verdicts until re-review at the new blob.

## Entry points

- New request? Read `AGENTS.md` first, then Part A §5 (allowed step commands)
  and §16-§19 for the control plane, Part B §5 for the `acpgen` command set.
- Monitoring of `achat`? [old_spec/monitoring.spec](monitoring.spec) for the
  component's rules. The orchestrator web component is Part D of
  [acpgen_and_monitor.spec](acpgen_and_monitor.spec), a draft not in force; its
  readable mirrors are [orchestrator_gui.md](../spec/orchestrator_gui.md) and
  [orchestrator_gui.fr.md](../spec/orchestrator_gui.fr.md).
- Team workflow and role profiles? [AGENTS.md](../AGENTS.md) "Team workflow"
  and the `agents/` directory.
