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
| [Git and ACP best practices](git-acp-practices.md) | Git branch/push/merge rules (task branches cut from the default branch, `--no-ff` merge commits into it, persisted `vX.Y.Z` version branches on the remote) and ACP run practices (allowlist, resume, heartbeat, cancellation, capture). |
| [Orchestration console](orchestration.md) | How to drive the team workflow with the `python -m orchestration` commands and ACP manifests. |
| [Command-line monitoring](monitoring.md) | Reference of all monitoring commands: runs (`list`/`status --watch`/`show`/…), agent control plane (`agents`, `transcript`, `rotate-transcripts`, `mcp`, `issue-token`), dev sandboxes (`sandbox create/list/run/stop/remove`), `--version`, `acpgen --verbose` and `acpgen.log`, `acpgen gui`, test commands. |
| [tasks/](tasks/) | Per-task notes `docs/tasks/<id>.md`: user-visible changes, how to try them, verification evidence, known limitations. |
| `docs/releases/` | Version documents `docs/releases/vX.Y.Z.md`, written by the Documentalist at each agreed version. |

## Documentation conventions

### Evidence status banner

Part of the task and release notes kept in this tree describe work whose files,
branches, commits and results are absent from this repository's history. They
stay as history: their claims are not rewritten and not deleted, and the first
element of the document is exactly one blockquote line:

> Evidence status: not evidenced in this history. The files, branches, commits and test counts cited below are absent from this repository's history and cannot be reproduced. Read this document as a description of intent, not as verification evidence.

Rules for the banner: keep it as the first line of the file, before the title;
keep it on one line so that a single `grep "Evidence status"` finds it; do not
reword it per document (if the wording must change, change this template
first). A note that gains reproducible evidence, or that is replaced by a
verified note, no longer needs the banner.

Marked documents: [tasks/acp1.md](tasks/acp1.md),
[tasks/acpgen-v2.2.md](tasks/acpgen-v2.2.md),
[tasks/acpgen-v2.2.1.md](tasks/acpgen-v2.2.1.md),
[tasks/acpgen-v1.9-gui.md](tasks/acpgen-v1.9-gui.md),
[tasks/acpgen-v1.12-v2.3.md](tasks/acpgen-v1.12-v2.3.md),
[releases/v2.1.0.md](releases/v2.1.0.md),
[releases/v2.2.0.md](releases/v2.2.0.md),
[releases/v2.2.1.md](releases/v2.2.1.md).

### Specification history line

Notes written before the two specification files were merged into
`spec/acpgen.spec` carry this sentence next to the banner or at the top of the
body:

> Specification history: this note predates the merge of the two specification files into spec/acpgen.spec; section numbers are qualified by part where the mapping is known.

A section reference in such a note names its part: "Part A §16.8" for the
control plane, "Part B §15.7" for the mapping generator. Each part was a
separate specification file before the merge. Where the mapping to a numbered
section is not established, keep the historical wording and add "(now Part A of
spec/acpgen.spec)" or "(now Part B of spec/acpgen.spec)" instead of inventing a
number.
