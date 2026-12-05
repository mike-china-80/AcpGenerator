# Spec acpgen2 — Agent-Centric Project Generator (ACP Generator v2)

| Key         | Value                                              |
|-------------|----------------------------------------------------|
| Version     | v1.0.0                                             |
| Date        | 2026-12-05                                         |
| Deliverable | A new generator (`acpgenv2`) that turns any user request into a reviewed, approved, implemented and validated deliverable by orchestrating the existing agent roles through a fixed pipeline. |

---

## 1. Goal

Give the operator a single command that takes a raw user request (free text or a
file path) and drives it through a **fixed, role-gated pipeline** until a
validated result is delivered:

```
request → spec → analysis → plan → plan review → approval → implementation → review → validate
```

Every stage is owned by a specific agent role from `agents/`. No stage may be
skipped, and no role may act outside its gate.

## 2. Roles

The generator reuses the existing role profiles in `agents/` and adds **one new
role**:

| Role ID | Profile file | Responsibility in the pipeline |
|---------|-------------|--------------------------------|
| `team_lead` | `agents/team_lead.md` | Pipeline owner. Receives every request, delegates, reconciles, approves transitions. |
| `spec_specialist` | `agents/spec_specialist.md` **(new)** | Turns the raw request into a structured, unambiguous specification file under `spec/`. |
| `architect` | `agents/architect.md` | Analysis wave: architecture, interfaces, integration patterns, Data Vault design. |
| `product_designer` | `agents/product_designer.md` | Analysis wave: UX/UI, accessibility, CLI presentation, user flows. |
| `dba_dwh_specialist` | `agents/dba_dwh_specialist.md` | Analysis wave: data models, pipelines, orchestration, performance, data quality. |
| `itso` | `agents/itso.md` | Analysis wave: security, dependencies, secrets, compliance, operational controls. |
| `developer` | `agents/developer.md` | Implementation phase: writes code/config according to the approved plan. |
| `tester` | `agents/tester.md` | Validation phase: independent verification against acceptance criteria. |
| `documentalist` | `agents/documentalist.md` | Documentation: task notes, release docs, changelog. |

### 2.1 New role — `spec_specialist` (`agents/spec_specialist.md`)

The spec specialist is the **only** role allowed to write a `spec/*.spec` file
from a raw request. Its profile must be created with the same structure as the
other profiles:

- **Mission**: read the raw request, ask clarifying questions through the
  primary thread when the request is ambiguous, and produce a complete,
  self-contained specification file under `spec/` following the repository
  spec format (header table, goal, scope, glossary, normative sections,
  increments, references).
- **Read-only except for `spec/`**: the spec specialist may create or update
  one spec file per request and nothing else.
- **Gatekeeping**: a spec is approved only when it is unambiguous, complete,
  traceable to the original request, and consistent with existing specs (the
  most recent spec wins on conflict, per the team lead's decision rules).
- **Escalation**: ambiguities that change the outcome are escalated to the
  primary thread before writing; conflicts with existing specs are documented
  and routed to the team lead.

## 3. Pipeline (normative)

Every request follows this exact sequence. The team lead is the sole
orchestrator: it dispatches each stage to the owning role and collects the
result before moving on.

```
┌─────────────┐     ┌─────────────────┐     ┌──────────────────────────────┐
│   REQUEST   │────▶│  spec_specialist │────▶│  spec/<name>.spec written     │
│ (user input)│     │                  │     │  (returned to team_lead)      │
└─────────────┘     └─────────────────┘     └──────────────┬───────────────┘
                                                           │
                     ┌─────────────────────────────────────┘
                     ▼
┌─────────────────────────────────────────────────────────────────────────┐
│  ANALYSIS WAVE (team_lead dispatches in parallel to):                   │
│  • architect          — architecture & data vault design review          │
│  • product_designer   — UX / accessibility / CLI presentation review     │
│  • dba_dwh_specialist — data model, pipeline, performance, quality       │
│  • itso               — security, dependencies, secrets, compliance      │
│  All four must complete before the team lead proceeds (no partial       │
│  analysis). Findings are reconciled by the team lead.                   │
└─────────────────────────────────────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────┐     ┌──────────────┐     ┌───────────┐     ┌──────────────────┐
│  PLAN           │────▶│ PLAN REVIEW  │────▶│ APPROVAL  │────▶│ IMPLEMENTATION   │
│ (team_lead      │     │ (all analysis│     │ (user via │     │ (developer on    │
│  drafts plan)   │     │  roles re-   │     │  primary  │     │  task branch)    │
└─────────────────┘     │  review it)  │     │  thread)  │     └──────────────────┘
                        └──────────────┘     └───────────┘              │
                                                                        ▼
                                               ┌──────────────┐     ┌──────────┐
                                               │    REVIEW    │────▶│ VALIDATE │
                                               │ (tester +    │     │ (tester  │
                                               │  itso on the │     │  final   │
                                               │  sync commit)│     │  commit) │
                                               └──────────────┘     └──────────┘
```

### Spec gate at every stage boundary (normative)

Before **any** stage begins (intake, specification, analysis, plan, plan
review, approval, implementation, review, validate), the team lead checks
whether any file under `spec/` changed since that stage last ran (git
diff/status on `spec/`, or the per-stage spec hashes recorded in the run
state). **If any spec was modified, the stage must begin with a mandatory
pass through the spec_specialist**: re-read the changed spec(s), confirm they
are complete, unambiguous and consistent (most recent spec wins on conflict),
update them if needed, and record the verdict (files reviewed, hashes,
verdict) in the run state so `show RUN_ID STAGE` displays it. No stage may
proceed on stale or unreviewed specs; a stage that started before a spec
change is invalid and must be re-run once the gate has passed.

### Stage 1 — Request intake (team_lead)

- The pipeline **always starts at the team lead**. No other role receives the
  raw request directly.
- The team lead reads the request, identifies the deliverable type, and
  dispatches to the spec specialist with the full request text and any
  referenced files.

### Stage 2 — Specification (spec_specialist)

- The spec specialist produces `spec/<name>.spec` from the request.
- Once the spec is written, control **returns to the team lead**.
- The team lead verifies the spec is complete and unambiguous before
  proceeding. If not, it sends it back to the spec specialist with feedback
  (loop until accepted).

### Stage 3 — Analysis wave (team_lead dispatches to 4 roles)

- The team lead sends the spec to **four roles in parallel**:
  - `architect`
  - `product_designer`
  - `dba_dwh_specialist`
  - `itso`
- Each role performs a **read-only analysis** of the spec and returns findings.
- **All four analyses must complete** before the team lead proceeds. The team
  lead never returns a partial result while any analysis is in progress.
- The team lead reconciles the findings using its strict decision rules
  (architect first, then ITSO, then product designer, then most-recent-spec).

### Stage 4 — Plan (team_lead)

- The team lead drafts a concrete execution plan from the spec and the
  reconciled analysis findings.
- The plan lists: scope, task owners, dependencies, acceptance criteria,
  increments, preview artifacts, and review requirements.

### Stage 5 — Plan review

- The team lead submits the plan for review to the analysis roles
  (architect, product_designer, dba_dwh_specialist, itso) plus developer,
  tester, and documentalist as applicable.
- All reviewers must approve (or approve-with-changes that are incorporated)
  before the plan goes to approval.

### Stage 6 — Approval (user / primary thread)

- The reviewed plan is presented to the user through the primary thread.
- **Explicit user approval is required** before implementation begins.
- No implementation work starts without this approval.

### Stage 7 — Implementation (developer)

- The developer implements the approved plan on a `task/<id>` branch.
- The developer works only within the assigned scope and file ownership.
- When rejected by any review function, the developer addresses findings on
  the same branch and requests another review cycle.

### Stage 8 — Review

- Once implementation is complete, the team lead coordinates independent
  review by the **tester** and **itso** against the same synchronized commit
  SHA.
- The documentalist reviews and approves the task documentation.
- All blocking findings must be resolved before validation.

### Stage 9 — Validate (tester)

- The tester independently verifies every acceptance criterion against the
  final commit.
- Verification status per criterion: Pass / Fail / Blocked / Not Tested /
  Partial, with evidence.
- Only when all criteria are verified and no blocking findings remain does the
  pipeline complete.

## 4. State and artifacts

- Each pipeline run gets a run ID and persists its state under
  `.acp-orchestrator/` (same store as the existing orchestration console).
- **State schema (normative).** The sqlite store (`.acp-orchestrator/state.sqlite3`,
  `0600`, directory `0700`) has `PRAGMA foreign_keys = ON` and at least the
  tables `runs`, `steps`, `attempts`, `tokens`, `agents`. Note the deliberate
  **circular reference**: `steps.current_attempt REFERENCES attempts(id)` and
  `attempts.(run_id, step) REFERENCES steps(run_id, name)`. Any deletion order
  must respect it (see `drop` below) or the FK check aborts the transaction.
- **Run lifecycle is resumable (normative).** `start RUN_ID` runs pending steps
  up to the next stop/failure/approval and resumes from the first unfinished
  step — it never restarts completed steps from zero. Each new execution of a
  step increments its attempt counter (`attempt N`); an interrupted step is
  marked `uncertain` with the note "The worker was interrupted. Check for
  partial work before retrying."
- **`drop RUN_ID` (normative deletion order).** Deleting a run must succeed
  despite the circular FK. Inside one `BEGIN IMMEDIATE` write transaction:
  1. refuse if any attempt of the run is `running` (stop it first);
  2. `UPDATE agents SET run_id = NULL, attempt_id = NULL WHERE run_id = ?`;
  3. `DELETE FROM tokens WHERE run_id = ?`;
  4. `UPDATE steps SET current_attempt = NULL WHERE run_id = ?` — **must happen
     before deleting attempts**, otherwise `FOREIGN KEY constraint failed`;
  5. `DELETE FROM attempts WHERE run_id = ?`;
  6. `DELETE FROM steps WHERE run_id = ?`;
  7. `DELETE FROM runs WHERE id = ?`.
  A regression test must assert that dropping a run with attempts and a set
  `current_attempt` succeeds and leaves no orphan rows in any table.
- Per-stage artifacts:
  - Spec file: `spec/<name>.spec`
  - Analysis findings: recorded in the run state and in `docs/tasks/<id>.md`
  - Plan: recorded in the run state
  - Implementation: `task/<id>` branch with commits
  - Validation evidence: recorded by the tester against the commit SHA
- The generator itself produces no code outside `spec/`, the run state, and
  the task branch — it orchestrates the roles, it does not write project code.

## 5. CLI surface

```
python -m acpgen2 start "<request text>" [--spec PATH] [--max-retries N]
python -m acpgen2 status RUN_ID [--watch]
python -m acpgen2 show RUN_ID STAGE
python -m acpgen2 drop RUN_ID
```

- `start` creates a new run, begins at Stage 1 (team lead intake), and drives
  the pipeline. `--spec PATH` seeds the request from an existing spec file.
- `status` shows the current stage and per-stage status of a run.
- `show RUN_ID STAGE` prints the detailed output of one stage (spec content,
  analysis findings, plan, review verdicts, validation results).
- `drop RUN_ID` deletes the run with its steps, attempts and tokens, following
  the FK-safe deletion order of §4 (steps.current_attempt nulled before
  attempts are deleted). Refuses while an attempt is running.

## 6. Guardrails

1. **Team lead is the entry point.** No stage may be invoked directly from the
   CLI; the pipeline always starts at the team lead.
2. **No stage skipping.** Each stage must complete (or be explicitly waived by
   the user through the primary thread) before the next begins.
3. **All analyses before plan.** The team lead must collect all four analysis
   results (architect, product_designer, dba_dwh_specialist, itso) before
   drafting the plan.
4. **Explicit approval before implementation.** The user must approve the
   reviewed plan through the primary thread.
5. **Independent validation.** The tester validates against the exact commit
   SHA reviewed by itso; any commit change requires revalidation.
6. **No credentials, no secrets.** All roles follow AGENTS.md: never connect
   to production databases, never handle credentials, redact secrets in all
   artifacts.
7. **The ACP itself never kills a process.** No autonomous, heuristic, or
   background path in the generator may terminate a process. `interrupt`/
   `stop`/`kill` exist only as explicit, separate **operator** gestures
   (separate CLI invocation, one-time token, or modal dialog defaulting to
   "No"), and never target a process the console did not start. Before any
   process-level action, a fresh live scan must prove the registered pid still
   runs the registered kind and masked command (pid-reuse defense). Detection
   and registry modules remain strictly read-only toward detected processes;
   the single terminating path is the operator-invoked kill, structurally
   separated from the agent's autonomous loop.

## 7. Increments

| Increment | Content | Status |
|-----------|---------|--------|
| L1 | Pipeline skeleton: team_lead → spec_specialist → spec written → back to team_lead | planned |
| L2 | Analysis wave: team_lead dispatches to architect, product_designer, dba_dwh_specialist, itso in parallel; all must complete | planned |
| L3 | Plan → plan review → user approval gate | planned |
| L4 | Implementation by developer on task branch → review (tester + itso) → validate (tester) | planned |
| L5 | CLI surface (`start`, `status`, `show`, `drop`) and run state persistence | planned |
| L5.1 | Resumable runs (resume from first unfinished step, attempt counter, `uncertain` on interrupt) and FK-safe `drop` deletion order (steps.current_attempt nulled before attempts) with a regression test | backported from orchestration fix |

## 8. References

- [AGENTS.md](../AGENTS.md) — repository instructions, team workflow, role gatekeeping.
- [agents/team_lead.md](../agents/team_lead.md) — pipeline owner profile.
- [agents/architect.md](../agents/architect.md) — analysis wave role.
- [agents/product_designer.md](../agents/product_designer.md) — analysis wave role.
- [agents/dba_dwh_specialist.md](../agents/dba_dwh_specialist.md) — analysis wave role.
- [agents/itso.md](../agents/itso.md) — analysis wave role.
- [agents/developer.md](../agents/developer.md) — implementation role.
- [agents/tester.md](../agents/tester.md) — validation role.
- [agents/documentalist.md](../agents/documentalist.md) — documentation role.
