# Team workflow per client

How to use the AcpGenerator team workflow from each supported AI client. The
normative policy lives in [AGENTS.md](../AGENTS.md) ("Team workflow"); this
page is the usage guide. Before that sequence, a clarification loop runs: the
Project Lead frames the request with the `spec_specialist`, then the `analyst`
poses every open question to the operator as multiple-choice questions (via the
Project Lead) until the analyst has none. The workflow sequence then starts as
before: plan, plan-review, explicit user approval, implement, review, validate.

## Canonical model

- One shared profile per role in `agents/` at the repository root: `team_lead`,
  `analyst`, `architect`, `spec_specialist`, `dba_dwh_specialist`, `itso`,
  `developer`, `tester`, `documentalist`, `product_designer`,
  `operator_delegate`.
- No per-client copies of the profiles are kept in the repository: `agents/`
  holds the only profiles, one `agents/<id>.md` per role, and no client
  configuration (`.codex/`, `.claude/`, `.vibe/`) carries a copy. The rule is
  enforced by review against [AGENTS.md](../AGENTS.md) ("Team workflow") and
  against this canonical list; no test asserts it today. To change a role, edit
  only its `agents/<id>.md` file.
- Delegation recipe, identical in every client: give the subagent the role ID,
  the worktree, the scope, and the exact profile path `agents/<id>.md`. The
  subagent reads `AGENTS.md` and that profile from the assigned worktree before
  acting.
- If the client cannot delegate, use a separate authorized specialist session
  with the same shared profile. Record unavailable roles and their impact; if
  implementation depends on an unavailable role, ask the user whether to
  proceed with the available roles. The tester and ITSO conduct their required
  integration reviews in independent sessions.

## Sub-task lead

When the Project Lead delegates a sub-task to a specialist:

1. **Plan first.** The specialist drafts a plan for the sub-task — user
   outcome, owner per step, dependencies, acceptance checks, preview artifact
   (or an explicit "no preview applies" note), test steps, expected result, and
   the files owned, with traceability to the acceptance checks of the
   user-approved parent plan — and sends it to the primary thread. A plan that
   stays within the user-approved parent plan is approved by the Project Lead
   in the primary thread, including coordination of the read-only specialist
   review of that plan; any deviation in scope, acceptance criteria, or files
   owned is a material revision and requires explicit user approval via the
   primary thread. Once approved, the specialist is the **sub-task lead**.
2. **Same-role fan-out.** The sub-task lead may delegate **independent**
   sub-sub-tasks to other agents running the same role profile
   (`agents/<id>.md`), in parallel where the client supports concurrent
   children — the goal is to run independent sub-sub-tasks in parallel where
   possible. Independence means: disjoint file ownership, no ordering
   dependency, no shared mutable state. Each *writing* sub-sub-task runs in
   its own worktree on its own sub-branch of the task branch (only read-only
   sub-sub-tasks may share the assigned worktree); shared files
   (`CHANGELOG.md`, `docs/tasks/<id>.md`) are written only by the sub-task
   lead, who records each child's branch/worktree for the Project Lead. Fan-out
   is **one level deep**: sub-sub-task agents do not delegate further (Codex
   `max_depth = 2` caps the chain at primary → sub-task lead → sub-sub-task;
   where a client lacks nested delegation, the primary thread dispatches the
   sub-sub-tasks). Sub-sub-tasks stay within the approved sub-task plan;
   cross-role needs are requested from the Project Lead as new sub-tasks,
   never shadow-delegated to another profile. Before fan-out, the sub-task
   lead fixes shared cross-cutting conventions (e.g. ACP model conventions)
   in one owned file; sub-sub-tasks may consume but not redefine them.
   Database-backed sub-sub-tasks are not parallelizable against a shared
   target: they are serialized through the sub-task lead, or run in parallel
   only against separate per-sub-sub-task target schemas in the approved test
   environment, through the application's supported entry points. Every
   spawned agent inherits the global rules: never read, handle, or exfiltrate
   `conn.yaml`, `.acp-orchestrator/` state, or control-plane tokens; never run
   `issue-token` or the token-gated mutating MCP tools; `.acp-orchestrator/`
   is read-only for sub-sub-task agents; no secrets and no other
   sub-sub-task's scope in prompts, transcripts, or external web requests.
3. **Integration and verification.** The sub-task lead defines the
   integration point (how sub-sub-task results compose into a small runnable
   increment/preview), merges the sub-sub-task branches sequentially — one Git
   integration at a time, never directly to the default branch — into **one
   synchronized commit**, runs the acceptance checks per sub-sub-task commit
   (fail fast) and fully re-runs them on the integrated commit, recording
   per-criterion status, method, evidence, and the exact commit SHAs in
   `docs/tasks/<id>.md`, and reports completion to the primary thread. Blocking
   findings (ITSO Critical/High, tester release-blocking) are escalated
   immediately and directly to the primary thread **in parallel with** the
   sub-task lead, which must forward all unresolved findings; the tester and
   ITSO integration reviews of the synchronized commit remain in sessions
   independent of the
   sub-task lead and its children (gatekeeping unchanged — see
   [Role gatekeeping](#role-gatekeeping)). Note: agents spawned inside a client
   session (not by the console) appear as `external` in `agents list` and are
   not controllable from the orchestration console; only console-spawned
   `managed` rows are.

## Codex CLI

- Trust the project so `.codex/config.toml` is loaded: its
  `developer_instructions` tell Codex to follow `AGENTS.md`, and
  `[agents] enabled = true` with `max_depth = 2` allows nested delegation.
- Delegate with a generic subagent using the recipe above, or drive the whole
  workflow through the orchestration console:
  `python -m orchestration create codex "<request>"`. The console runs the
  steps `plan`, `plan-review`, `approval`, `implement`, `review`, `validate`,
  pauses for operator approval, and verifies the project trust marker before
  starting an ACP session.

## Claude Code

- `CLAUDE.md` contains `@AGENTS.md`, so the shared instructions load
  automatically at session start.
- `.claude/settings.json` pre-allows `WebFetch` and `WebSearch`, matching the
  "web requests are always allowed" policy in `AGENTS.md`.
- Delegate with the Task tool using the generic recipe above.

## Mistral Vibe

- `AGENTS.md` at the repository root is loaded automatically.
- Spawn a child agent whose instructions tell it to read `AGENTS.md` and the
  exact `agents/<id>.md` profile in the assigned worktree before acting. This is
  how the Project Lead delegates in this repository.

## Google Antigravity (`agy`)

- Reads `AGENTS.md` natively. Delegate with the generic recipe above.

## Orchestration console and ACP manifests

- `python -m orchestration create acp manifest.json` runs named `acpgen` steps.
  Allowed commands are the
  [spec/acpgen_and_monitor.spec (Part B)](../old_spec/acpgen_and_monitor.spec)
  section 5 set: `discover`, `select`, `suggest`, `validate`, `generate`,
  `deploy`, `diff`. All eight commands of that section are registered in the
  CLI and all eight resolve to a real handler in this build, so none answers
  with `Error: <cmd> is not implemented in this build` (that fallback exists
  for a handler module that is absent, and a step that named one would fail
  cleanly). The eighth command, `gui`, is loopback-only and is not a console
  step.
- ACP runs require only `AGENTS.md` at the workspace root and `acpgen` on
  `PATH`. Codex runs additionally require `.codex/config.toml` and a trusted
  project. See [README.md](../README.md#workflow-console) for the full console
  reference.
- Run database-backed commands such as `deploy` only against an approved test
  environment, through the application entry points. Keep credentials out of
  manifests and requests.

## Role gatekeeping

Each role is the **gatekeeper** for one quality dimension: it does not let
unresolved findings in its dimension pass without review and disposition, and
escalates through the primary thread. The gatekeeping rules are part of each
profile in `agents/` ("Governance and Escalation" section).

| Role | Gatekeeper for |
| --- | --- |
| [Functional Analyst](../agents/analyst.md) | Requirement quality |
| [Architect](../agents/architect.md) | Architecture quality |
| [Spec Specialist](../agents/spec_specialist.md) | Specification quality |
| [ITSO](../agents/itso.md) | Security & compliance |
| [Database & DWH Specialist](../agents/dba_dwh_specialist.md) | Data integrity & platform reliability |
| [Product Designer](../agents/product_designer.md) | UX & UI (product design) |
| [Developer](../agents/developer.md) | Implementation quality |
| [Tester](../agents/tester.md) | Verification & release readiness |
| [Documentalist](../agents/documentalist.md) | Documentation & knowledge management |
| [Project Lead](../agents/team_lead.md) | Delivery governance & coordination |

## Model selection

The repository does not pin a model for any client: there is no `model` or
`active_model` key in `.codex/config.toml`, `.claude/settings.json`, or a
project-local `.vibe/`. Roles and the workflow do not depend on the model; each
client uses its own default or user configuration.

| Client | Where the model is defined | Default when nothing is configured |
| --- | --- | --- |
| Mistral Vibe | `active_model` (alias of a `[[models]]` entry) in `~/.vibe/config.toml`, overridable per project by `.vibe/config.toml` in a trusted folder or by `VIBE_ACTIVE_MODEL`; in-session `/model`; one-shot `vibe --model ALIAS` | Vibe built-in default (currently Mistral Large 4) |
| Codex CLI | `model = "..."` in `~/.codex/config.toml` or the project `.codex/config.toml`; one-shot `codex -m MODEL` | Codex account default |
| Claude Code | `ANTHROPIC_MODEL` environment variable, `--model` flag, or `model` in Claude settings (`~/.claude.json`, `.claude/settings.json`) | Claude Code default |
| Google Antigravity (`agy`) | Model picker in the IDE / agy configuration | IDE default |

In Vibe, subagents spawned with a role profile run on the session's active
model unless the agent profile sets its own `active_model`.

## Related

- [Documentation index](README.md) — entry point to all project documentation.
- [Orchestration console](orchestration.md) — run the team workflow with `python -m orchestration`.
- [AGENTS.md](../AGENTS.md) — shared policy (roles, planning, delivery).
- [README.md](../README.md#team-workflow) — quick start and role table.
- [spec/acpgen_and_monitor.spec](../old_spec/acpgen_and_monitor.spec) — the release
  authority: Part A is the control plane, Part B is `acpgen`.
