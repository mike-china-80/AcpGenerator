# AGENTS.md

Instructions for agents (Claude Code, Codex, etc.) working on this repository.

## Project

**AcpGenerator**: Oracle Data Transforms (Python API) mapping generator used to build and load the **Raw Data Vault (RDV)** schema of the DWH from the `CDC_view` layer (views unifying active and history tables extracted by GoldenGate).

- Initial load, then micro-batches.
- Reference: https://docs.oracle.com/en/database/data-integration/data-transforms/using/python-api-oracle-data-transforms1.html
- Local Python environment: `.venv/`.

## Autonomy

- The agent has full control of the project: it may create, modify and organize code, documentation and repository structure to fulfil the request.
- Outward-facing or hard-to-reverse actions (commit, push, deleting files not created by the agent) follow the rules in the sections below.

## Team workflow

Use these instructions in every AI client. The primary thread communicates with
the user and obtains approvals. Load the shared role profile before acting on a
delegated assignment.

| Role | Shared profile |
| --- | --- |
| Project Lead | [team_lead](agents/team_lead.md) |
| Functional Analyst | [analyst](agents/analyst.md) |
| Architect | [architect](agents/architect.md) |
| Spec Specialist | [spec_specialist](agents/spec_specialist.md) |
| DBA/DWH Specialist | [dba_dwh_specialist](agents/dba_dwh_specialist.md) |
| ITSO | [itso](agents/itso.md) |
| Developer | [developer](agents/developer.md) |
| Tester | [tester](agents/tester.md) |
| Documentalist | [documentalist](agents/documentalist.md) |
| Product Designer | [product_designer](agents/product_designer.md) |
| Operator Delegate | [operator_delegate](agents/operator_delegate.md) |

Each role is the gatekeeper for one quality dimension (requirements,
architecture, specification, security, data, UX, implementation, verification,
documentation, delivery); see
[Role gatekeeping](docs/team-workflow.md#role-gatekeeping).

Each role has one definition in `agents/`. Give a generic subagent the role ID,
worktree, scope, and exact profile path. The subagent reads this file and
`agents/<id>.md` from the assigned worktree before acting.

When the Project Lead delegates a sub-task to a specialist, the specialist
first drafts a plan for that sub-task and sends it to the primary thread; once
approved, the specialist becomes the **sub-task lead** for that sub-task. A
sub-task lead may delegate **independent** sub-sub-tasks — disjoint file
ownership, no ordering dependency, no shared mutable state — to other agents
running the same role profile, in parallel where the client supports it, each
writing sub-sub-task in its own worktree on its own sub-branch of the task
branch. Fan-out is one level deep (sub-sub-task agents do not delegate
further), sub-sub-tasks stay within the approved sub-task plan, and the
sub-task lead integrates the results into one synchronized commit and stays
accountable for the sub-task's acceptance checks. Every spawned agent inherits
the global rules (no credentials, no control-plane tokens, no secrets in
external requests). See
[docs/team-workflow.md](docs/team-workflow.md#sub-task-lead).

See [the documentation index](docs/README.md),
[docs/team-workflow.md](docs/team-workflow.md) for the per-client usage guide
(Codex, Claude Code, Mistral Vibe, Google Antigravity, generic subagents), and
[the workflow console](README.md#workflow-console).

If the client limits delegation to the primary thread, that thread dispatches
the Project Lead's assignments. If the client lacks generic delegation, use a
separate authorized specialist session with the same shared profile. Record
unavailable roles and their impact. If implementation depends on an unavailable
role, ask the user whether to proceed with the available roles. The tester and
ITSO conduct their required integration reviews in independent sessions.

- **Nothing blocks in `dev`** (`agents/team_lead.md` rule 10): in a `dev` run,
  open decisions and findings, security included, are recorded in
  `docs/tasks/run-<RUN_ID>-decisions.md` and block neither a step nor the
  integration, including the approvals required under "Task branches and
  releases". `prod` keeps every gate.
- Operator decisions (OD-*) are answered in batch by the `operator_delegate`,
  which always takes the option marked **recommended**
  (`agents/operator_delegate.md`). The Project Lead compiles the OD follow-up
  report marked "determine before next run" and hands it at the end of the
  cycle to the `spec_specialist`, who folds the decided modifications into the
  governing spec under the blob-pin procedure below.

### Clarification loop

Before any planning or spec work, the Project Lead runs a clarification loop
with the Functional Analyst:

1. The primary thread hands the raw request to the Project Lead.
2. The Project Lead consults the `spec_specialist` once, read-only, to frame
   the request (deliverable type, affected components, governing spec) and
   gets the framing back.
3. The Project Lead assigns the request to the `analyst`, who lists every
   question the request leaves open. Each question is posed as a
   **multiple-choice** question for the operator: numbered options with a
   concrete description each, plus one free-text option.
4. While the analyst has questions, the Project Lead forwards the question
   list to the user (operator), returns the answers to the analyst, and asks
   the analyst whether any clarification is still missing. Repeat until the
   analyst has no open question.
5. Only then does the normal process start, spec first (`spec_specialist`
   writes the spec under `spec/`), then the planning phases below.

### Planning

- Read the applicable repository instructions, the full request, and any referenced specification in read-only mode.
- For every plan that proposes project changes, the Project Lead coordinates a focused, read-only review by every available specialist: `analyst`, `architect`, `spec_specialist`, `dba_dwh_specialist`, `itso`, `developer`, `tester`, and `documentalist`. Prefer successive waves. Run independent reviews in parallel within a wave when capacity allows. Use findings from earlier waves to focus later assignments.
- Consult `product_designer` when the task affects user interaction, a visual interface, terminal presentation, or a visual deliverable. Record no design impact for work that changes internal behavior only.
- Ask the analyst to prioritize small, end-to-end increments that people can run and test early. Plan several testable previews where the scope allows. Specify the user outcome, owner, dependencies, acceptance checks, preview location or artifact, test steps, and expected result for each increment.
- The Project Lead reconciles the draft against the specialist findings and records each role's contribution, reason for no impact, or availability gap. Reuse completed consultations during review and follow up on material gaps. Present scope, task owners, dependencies, acceptance checks, and open decisions to the user.
- **Pin findings into the requirements before review.** Every consulted specialist (analyst, architect, dba_dwh_specialist, itso, developer, tester, documentalist, product_designer) must deliver each blocking finding with its normative rule wording (RFC 2119 keyword, stable ID, acceptance check) to the `spec_specialist`, who folds it into the governing spec through the approval gate (most recent spec wins) **before** the reviewed plan is submitted. The spec gate (`agents/team_lead.md` rule 11) then forces a spec_specialist pass before any phase runs on the changed spec, so implementation reads the pinned rule as a requirement instead of rediscovering the error at review. This is the general rule; `agents/itso.md` §6 is its security instance.
- Obtain the user's explicit approval of the reviewed plan before assigning implementation or changing state. For a material revision, review it and obtain approval before carrying out the affected work. Continue independent work already covered by the approved plan.

### Implementation and previews

- The Project Lead assigns approved implementation to the developer and gives concurrent writers disjoint file ownership. Each task uses its own branch. Keep simultaneous writers in separate task worktrees.
- Share each preview as soon as it is usable. Identify a fixed task commit with a separate test worktree or a versioned local artifact. Provide the path or commit, test commands or steps, expected result, and known limits. Use an approved test environment when required. Keep local preview artifacts under `build/previews/`.
- Continue approved development while people try the previews and provide feedback. Address in-scope findings on the existing task branch. Review material changes to the plan and obtain approval for the affected work.
- Have the tester verify the agreed acceptance criteria independently. Have the ITSO review security independently. Record the evidence, results, and any gaps. Use the checks below and the task integration rules for delivery.

### Documentation

- Every implementation task contributes `docs/tasks/<id>.md` on its task branch. Record the user-visible changes, how to try them, the available verification evidence, and known limitations. Use repository-relative links and synthetic or redacted examples.
- The Project Lead assigns one writer per task note. Specialists supply their findings and test evidence. The Documentalist reviews the note and prepares it for integration with the task. Include the reviewed note in the synchronized commit submitted to the tester and ITSO. Continue independent approved work while documentation is reviewed.
- For an agreed version, the Documentalist selects useful material from the task notes and writes `docs/releases/vX.Y.Z.md`. Include usage guidance, links to relevant work, verification results, and known limitations. Use fenced Mermaid diagrams where they clarify the documentation. Integrate the version document before final verification and creation of the version branch.
- **End-of-run authority documentation.** At the end of each run, the Documentalist documents in `old_spec/acpgen_and_monitor.spec` (Part A) the ACP flow (intake, clarification loop, phase sequence), the eleven `agents/` role profiles with their descriptions (`operator_delegate` among them), the orchestrator console, and the monitoring pointer — following the blob-pin procedure below: re-pin the constants in `tests/test_spec_blob_pin.py` to the new blob, re-run the spec gate, and note that the ITSO verdict must be re-issued at the new blob before the next landing. See `agents/documentalist.md`, "End-of-run authority documentation".

### Specification custodianship and the blob pin

- **One release authority.** The release version is read from one specification
  file, named once by the module constant `AUTHORITY_SPEC_PATH` in
  `orchestration/delivery.py`. Today that file is
  `old_spec/acpgen_and_monitor.spec`. Every other file under `spec/` declares a
  `Component version` row and never a `Version` row, so exactly one file in
  `spec/` can answer the version question.
- **Part C ownership.** Part C of the release authority (the `achat` monitoring
  component, whose normative home is `old_spec/monitoring.spec`) has one accountable
  owner: the **developer**, accountable for its content and for the agreement
  between that content and the code. The **ITSO** is the redaction reviewer for
  its security clauses. Neither role settles a clause of the other's dimension
  without the other's review.
- **Component-spec ownership.** Every file under `spec/` that carries a
  `Component version` row and no `Version` row gets exactly one accountable
  owner — content by the **developer**, security redaction by the **itso**,
  verdict by the **spec_specialist** — and the owner is named here by path:
  `old_spec/monitoring.spec` (Part C) and `old_spec/achat-web.spec` (the `achat`
  web-purchase component). `spec/orchestrator_gui.spec` (the orchestrator web
  UI, a draft not in force) is named on the same terms. A component spec MUST NOT carry a `Version` row, MUST
  NOT be named by `AUTHORITY_SPEC_PATH`, and MUST be reviewed by a role other
  than its only writer. A file that carries a `Component version` row and that
  no line above names reopens the question — that is what the ownership
  predicate of `tests/test_web_ownership.py` measures — and a file that carries
  neither row is not in the set at all.
- **Standing blob-pin rule.** A specification verdict binds to a **blob**, not to
  a commit, a branch or a worktree. A write that touches the security clause set
  of the authority voids the ITSO verdict until the set is re-reviewed at the
  **new** blob; no earlier verdict, review result or acceptance check carries
  over to it.
- **Re-pin procedure.** Before and after any write under `spec/`, the writer
  records in the task note: `git rev-parse HEAD`, the sha256 and the line count
  of `old_spec/acpgen_and_monitor.spec` measured on the committed or on-disk text
  (`sha256sum` over `git show <rev>:old_spec/acpgen_and_monitor.spec`, and
  `wc -l`), and whether the blob differs from the previous pin. When it differs,
  the specification gate is re-run and its verdict re-issued at the new blob
  before the next landing, and every citation in flight is re-anchored by
  heading rather than by line.

## Language

- All generated content must be in **English**: specs (`./spec/`), code, comments, messages, documentation, `CHANGELOG.md`, commit messages and generated artifacts.
- The conversation with the user may stay in French.
- Exception: the human-readable spec mirrors maintained by the `spec_specialist` (`spec/<name>.md` in English, `spec/<name>.fr.md` in French) are bilingual — the agent network accepts either language. The formal specs (`spec/*.spec`) remain English-only.

## Web requests

- All web requests (search, documentation lookup, page downloads) are always allowed, without prior confirmation.
- Never include personal or project-internal data (names, emails, identifiers, secrets, internal schemas) in requests sent to external services.

## Requests via specification file

- A request may be a path to a file in `./spec/` (e.g. `./spec/hub-loader.md`).
- In that case, read the whole file: it is the request and defines its scope. Also read the files it references.
- If the spec is ambiguous or contradictory on a point that changes the outcome, ask through the interactive question tool before implementing that point.

## Changelog

- Maintain `CHANGELOG.md` ([Keep a Changelog](https://keepachangelog.com/en/1.1.0/) format).
- Every change adds an entry under `## [Unreleased]`, in the matching category: `Added`, `Changed`, `Fixed`, `Removed`, `Deprecated`, `Security`.
- Mention the originating spec when the request comes from `./spec/`.

## Verification

- Prefer reading and side-effect-free checks.
- Agents must never connect directly to Oracle, issue live queries, or retrieve or handle database credentials. Use synthetic fixtures for offline tests. Run approved database-backed integration tests through the application's supported entry points in a test environment. The application manages its own connection and credentials.
- Do not bypass these restrictions with a command, tool, generator or script execution that would modify protected files.
- Before finishing, verify that only authorized changes were made and briefly state the changes, or state that no file was modified.

## Out-of-scope decisions

- If a check reveals an anomaly whose fix falls outside the requested scope, briefly present the finding and its impact, then ask the user what to do through the interactive question tool. Offer suitable choices, for example "Fix now", "Handle separately" or "Leave as is". Continue the already authorized work and wait for the answer before applying the fix in question. If the interactive tool is unavailable, ask the same question with the choices in the conversation.

## Task branches and releases

**Integration branch.** Integration happens on the repository's **default
branch** (`main` in this repository), never on a branch name written from
memory. The default branch is resolved in this order, with no silent fallback
and no guessed name:

1. an explicit branch argument;
2. `git ls-remote --symref origin HEAD`;
3. `git symbolic-ref refs/remotes/origin/HEAD`;
4. otherwise a coded `DeliveryError` that names the sources tried.

`orchestration/delivery.py` implements exactly this order. The steps below
write "the default branch" and `origin/<default>` for that reason: a repository
whose default branch is `main` and one whose default branch is `master` follow
the same instructions.

1. Start each approved implementation task on `task/<id>` from the current `origin/<default>`. Use the same branch for all attempts at that task. The Project Lead records the branch and worktree for each task.
2. Before integration review, fetch the latest `origin/<default>` and merge it into the task branch. The tester and ITSO independently approve the same synchronized task commit. When either rejects it, correct the task on its existing branch and verify the corrected commit.
3. The primary thread or console operator coordinates one Git integration at a time. Once the two reviews approve the synchronized commit, update the clean default-branch checkout, merge the approved commit into it with `--no-ff` (a visible merge commit keeps the task branch in the graph — fast-forward leaves no trace and IDE logs then look like unmerged parallel lanes), and push the default branch. Verify the published commit. If the remote default branch advances before the push, synchronize the task branch again and obtain fresh approvals for the new commit before retrying an ordinary push.
4. After all tasks and the version document are published on the default branch and the global work is verified, the Project Lead creates a local branch named `vX.Y.Z` at the verified published commit containing `docs/releases/vX.Y.Z.md`. Use the version agreed for the global work. If that branch already points to the verified commit, record it as already created. If it points elsewhere, raise the naming conflict for a decision. Obtain authorization for any remote publication of the version branch.

## Git hygiene and long-run practices

- Push each task branch early and often: `git push -u origin task/<id>` after the first verified commit and after each later one. A commit that is not pushed does not exist.
- Never force-push a shared branch; `--force-with-lease` only on your own task branch. The default branch is merged with `--no-ff` and never rebased or rewritten, per the procedure above.
- Do not delete merged task branches without an explicit decision. Merged branches remain ancestors of the default branch (`git branch --merged` with the default branch as its argument lists them); deleting them is a separate, explicit cleanup step, never automatic.
- Version branches are persisted on the remote: once the version is authorized for publication, push the `vX.Y.Z` branch (and the `vX.Y.Z` tag) to `origin` so the release line survives locally-deleted worktrees. Until then, keep the branch local.
- Long agent turns must not go silent: `orchestration.backends` prints a heartbeat line every `HEARTBEAT_SECONDS` (60 s) during a turn, because clients cut connections that produce no output for ~12 minutes. Interrupt stays available at any time via `turn/interrupt`.
- The full reference is [docs/git-acp-practices.md](docs/git-acp-practices.md): ACP client/agent practices and the git branch/push/merge/version rules.

## Commit and push

- At the end of each verified change, first display the summary of the result, the checks, the files to include, the target branch and a commit message suited to the diff and the repository conventions.
- Use the task integration procedure when the approved plan includes that delivery. Integration pushes go to the default branch resolved by that procedure, never to a branch name assumed from memory. Push integration only after both independent approvals and the required checks.
- If the next step has not already been requested, then display the interactive question with three choices: "Commit and push", "Commit only" or "Keep changes local". The question must be the last element displayed before the user's answer. Keep the turn open so the choices remain accessible. After the answer, perform the chosen action, then display the result. If the interactive tool is unavailable, end the summary with the same question and the same choices in the conversation.
