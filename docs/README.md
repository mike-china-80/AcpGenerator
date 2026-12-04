# AcpGenerator documentation

Entry point of the project documentation. Start with [README.md](../README.md)
for the project overview and install, and with [AGENTS.md](../AGENTS.md) for the
rules that AI agents follow in this repository.

| Page | What it covers |
| --- | --- |
| [README.md](../README.md) | Project overview, virtual environment, `acpgen` commands, team workflow quick start, workflow console quick reference. |
| [AGENTS.md](../AGENTS.md) | Agent instructions: autonomy, team workflow policy, language, verification, out-of-scope decisions, task branches and releases, commit and push. |
| [spec/acpgen.spec (Part B)](../spec/acpgen.spec) | Specification of the `acpgen` console application (CDC_view metadata to Raw Data Vault 2.1 model, generation, ODT deployment). |
| [Team workflow per client](team-workflow.md) | How to use the team workflow from each AI client: Codex, Claude Code, Mistral Vibe, Google Antigravity, generic subagents; role gatekeeping model; model selection per client. |
| [Git and ACP best practices](git-acp-practices.md) | Git branch/push/merge rules (task branches, fast-forward master, persisted `vX.Y.Z` version branches on the remote) and ACP run practices (allowlist, resume, heartbeat, cancellation, capture). |
| [Orchestration console](orchestration.md) | How to drive the team workflow with the `python -m orchestration` commands and ACP manifests. |
| [Command-line monitoring](monitoring.md) | Reference of all monitoring commands: runs (`list`/`status --watch`/`show`/…), agent control plane (`agents`, `transcript`, `rotate-transcripts`, `mcp`, `issue-token`), `acpgen --verbose` and `acpgen.log`, test commands. |
| [tasks/](tasks/) | Per-task notes `docs/tasks/<id>.md`: user-visible changes, how to try them, verification evidence, known limitations. |
| `docs/releases/` | Version documents `docs/releases/vX.Y.Z.md`, written by the Documentalist at each agreed version. |
