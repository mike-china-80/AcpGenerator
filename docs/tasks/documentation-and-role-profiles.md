# Documentation and shared role profiles

## Changes

The role definitions live in `agents/`, one Markdown file per role (nine at this
commit). The
35 generated provider adapters and their synchronizer were removed. For
delegated work, give a generic subagent the role ID, worktree, scope, and the
exact `agents/<id>.md` path. The subagent reads `AGENTS.md` and that role file
from the assigned worktree. Codex retains its project trust check, and Claude
Code loads the shared instructions through `CLAUDE.md`.
[Team workflow](../../AGENTS.md#team-workflow)

Each implementation task contributes a note in `docs/tasks/<id>.md` with
changes, instructions for trying them, verification evidence, and limitations.
The Documentalist reviews the note while independent approved work continues.
The Tester and ITSO review the same synchronized commit containing the note.
[Documentalist role](../../agents/documentalist.md)

For an agreed version, the Documentalist selects useful task material for
`docs/releases/vX.Y.Z.md`. The version document can use fenced Mermaid diagrams.
Integration and final verification precede creation of the version branch.
[Documentation workflow](../../AGENTS.md#documentation)

## Try it

From the project root, ask a generic subagent to read `AGENTS.md` and
`agents/documentalist.md` and identify where the version document belongs.
Expect it to point to `docs/releases/vX.Y.Z.md` and explain when it is integrated.
Run the offline orchestration checks from the project root.

```powershell
py -3 -B -m unittest discover -s tests -p test_orchestration.py
```

## Verification

All 30 offline tests passed, including 11 orchestration tests covering canonical
profiles and the removal of duplicate role files. The Codex CLI accepted the
strict startup configuration. Live delegation in the supported clients remains
unverified.
