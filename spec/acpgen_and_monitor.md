# AcpGenerator authority — human-readable mirror (English)

> Derived from spec/acpgen_and_monitor.spec — the .spec file is the single
> authority; this mirror states no rule the .spec does not state.

## What this is

The release authority of the repository (release v2.3.0). One file merges three
parts, each with its own section numbering:

- **Part A** — the local agent control plane: the `orchestration` console
  (create/start/status/show/stop/resume/retry/approve, agent detection and
  control, sandboxes, transcripts, MCP server, monitoring GUI), its module
  layout, guardrails, two-phase tokens, exit codes, and the run-phase rules.
- **Part B** — `acpgen`, the mapping generator: CDC_view metadata discovery to
  Raw Data Vault 2.1 model generation and ODT deployment commands.
- **Part C** — a pointer only: the `achat` monitoring component lives in
  [spec/monitoring.spec](monitoring.spec); Part C carries no behaviour clause of
  its own.

## How to read it

- The header table carries the single `Version` row every reader resolves
  (release version); each part carries a `Component version` row.
- Normative clauses use RFC 2119 keywords and stable IDs (`R-A-nn`, `R-B-nn`);
  every clause pairs with a `*Check:*` acceptance line.
- §0 of the whole file states the approval gate: proposals from the Product
  Designer or Architect never override a clause by themselves.
- Security clause sets are pinned by blob (sha256 + line count in
  `tests/test_spec_blob_pin.py`); a write under `spec/` moves the blob and
  voids verdicts until re-review at the new blob.

## Entry points

- New request? Read `AGENTS.md` first, then Part A §5 (allowed step commands)
  and §16-§19 for the control plane, Part B §5 for the `acpgen` command set.
- Monitoring of `achat`? [spec/monitoring.spec](monitoring.spec) and
  [spec/orchestrator_gui.spec](orchestrator_gui.spec) for the web UI.
- Team workflow and role profiles? [AGENTS.md](../AGENTS.md) "Team workflow"
  and the `agents/` directory.
