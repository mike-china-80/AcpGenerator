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
  `developer`, `tester`, `documentalist`, `ux_analyst`, `ui_designer`,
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
   Every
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
- Keep credentials out of manifests and requests.

## Flow of consultation and decision

Who talks to whom, in which phase, and in which way. This table is the one declaration of that flow:
the orchestration console draws its `Map` page from it and nothing else, so a row added here appears
on the map. It restates what [AGENTS.md](../AGENTS.md) ("Team workflow", "Clarification loop",
"Planning", "Implementation and previews", "Task branches and releases") and the profiles in
`agents/` already say, and adds no rule. It is the declared flow, not a record of who talked in a run.

- **Phases** are the framing of the request, the clarification loop, then the console's steps
  (`plan`, `plan-review`, `approval`, `implement`, `review`, `validate`) and `delivery`.
- **From** and **To** are a role of `agents/` (by id), `primary` (the primary thread, which talks to the
  user and obtains approvals) or `operator` (the user).
- **Kind** is one of `consults` (asks for a read-only opinion or hands over a finding), `assigns`
  (hands a task), `answers`, `approves` and `rejects back`.

| Phase | From | To | Kind | Source |
| --- | --- | --- | --- | --- |
| framing | primary | team_lead | assigns | AGENTS.md, Clarification loop, step 1 |
| framing | team_lead | spec_specialist | consults | AGENTS.md, Clarification loop, step 2 |
| framing | spec_specialist | team_lead | answers | AGENTS.md, Clarification loop, step 2 |
| clarification | team_lead | analyst | assigns | AGENTS.md, Clarification loop, step 3 |
| clarification | analyst | team_lead | consults | AGENTS.md, Clarification loop, step 3 |
| clarification | team_lead | primary | consults | AGENTS.md, Clarification loop, step 4 |
| clarification | primary | operator | consults | AGENTS.md, Clarification loop, step 4 |
| clarification | operator | primary | answers | AGENTS.md, Clarification loop, step 4 |
| clarification | primary | team_lead | answers | AGENTS.md, Clarification loop, step 4 |
| clarification | team_lead | analyst | answers | AGENTS.md, Clarification loop, step 4 |
| clarification | team_lead | operator_delegate | consults | AGENTS.md, Team workflow (operator decisions) |
| clarification | operator_delegate | team_lead | answers | agents/operator_delegate.md, Rules 1 and 2 |
| plan | team_lead | analyst | assigns | AGENTS.md, Planning (small, testable increments) |
| plan | analyst | team_lead | answers | AGENTS.md, Planning |
| plan | team_lead | ux_analyst | consults | AGENTS.md, Planning (user interaction) |
| plan | team_lead | ui_designer | consults | AGENTS.md, Planning (after the UX analyst) |
| plan-review | team_lead | analyst | consults | AGENTS.md, Planning (review by every specialist) |
| plan-review | team_lead | architect | consults | AGENTS.md, Planning (review by every specialist) |
| plan-review | team_lead | spec_specialist | consults | AGENTS.md, Planning (review by every specialist) |
| plan-review | team_lead | dba_dwh_specialist | consults | AGENTS.md, Planning (review by every specialist) |
| plan-review | team_lead | itso | consults | AGENTS.md, Planning (review by every specialist) |
| plan-review | team_lead | developer | consults | AGENTS.md, Planning (review by every specialist) |
| plan-review | team_lead | tester | consults | AGENTS.md, Planning (review by every specialist) |
| plan-review | team_lead | documentalist | consults | AGENTS.md, Planning (review by every specialist) |
| plan-review | architect | spec_specialist | consults | AGENTS.md, Planning (pin findings into the requirements) |
| plan-review | itso | spec_specialist | consults | AGENTS.md, Planning (pin findings into the requirements) |
| plan-review | tester | spec_specialist | consults | AGENTS.md, Planning (pin findings into the requirements) |
| approval | team_lead | primary | consults | AGENTS.md, Planning (present the reviewed plan) |
| approval | primary | operator | consults | AGENTS.md, Team workflow (the primary thread obtains approvals) |
| approval | operator | primary | approves | AGENTS.md, Planning (explicit approval of the plan) |
| approval | primary | team_lead | approves | AGENTS.md, Planning (explicit approval of the plan) |
| implement | team_lead | developer | assigns | AGENTS.md, Implementation and previews |
| implement | developer | team_lead | answers | AGENTS.md, Implementation and previews |
| implement | team_lead | documentalist | assigns | AGENTS.md, Documentation (one writer per task note) |
| implement | documentalist | team_lead | answers | AGENTS.md, Documentation |
| review | team_lead | tester | assigns | AGENTS.md, Task branches and releases, step 2 |
| review | team_lead | itso | assigns | AGENTS.md, Task branches and releases, step 2 |
| review | tester | team_lead | approves | AGENTS.md, Task branches and releases, step 2 |
| review | itso | team_lead | approves | AGENTS.md, Task branches and releases, step 2 |
| review | tester | team_lead | rejects back | AGENTS.md, Task branches and releases, step 2 |
| review | itso | team_lead | rejects back | AGENTS.md, Task branches and releases, step 2 |
| review | team_lead | developer | assigns | AGENTS.md, Task branches and releases, step 2 (correct the task) |
| validate | team_lead | tester | assigns | AGENTS.md, Task branches and releases, step 4 (global work verified) |
| validate | tester | team_lead | approves | AGENTS.md, Task branches and releases, step 4 |
| delivery | team_lead | documentalist | assigns | AGENTS.md, Documentation (release document) |
| delivery | documentalist | team_lead | answers | AGENTS.md, Documentation (release document) |
| delivery | team_lead | spec_specialist | assigns | AGENTS.md, Team workflow (follow-up report of operator decisions) |
| delivery | team_lead | primary | consults | AGENTS.md, Task branches and releases, step 4 (authorize remote publication) |
| delivery | primary | operator | consults | AGENTS.md, Task branches and releases, step 4 |
| delivery | operator | primary | approves | AGENTS.md, Task branches and releases, step 4 |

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
| [UX Analyst](../agents/ux_analyst.md) | UX (flows, states, wording) |
| [UI Designer](../agents/ui_designer.md) | UI (visual, interaction, accessibility) |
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
