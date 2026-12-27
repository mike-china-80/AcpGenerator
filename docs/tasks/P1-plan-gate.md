# P1 — Plan gate: plan and plan-review validation (`R-OG-81.1`, `R-OG-81.2`)

| Key | Value |
| --- | --- |
| Spec clauses | `R-OG-81.1` (the plan step declares its tasks in one `acp-tasks` block), `R-OG-81.2` (plan-review rejects a multi-increment plan that declares neither a block nor the shared serial file, with one `Error:` line) |
| Owner | developer |
| Branch | `task/v2.9.7` |
| Files | `orchestration/parallel.py`, `orchestration/backends.py`, `orchestration/__main__.py`, `agents/team_lead.md`, `agents/developer.md`, `tests/test_plan_tasks_validation.py` (new), this note |

## 1. What changed

### `orchestration/parallel.py` — the pure validation

- `plan_increments(plan_text)` — the task-style identifiers of the increments a
  plan declares in prose, in order. An increment is a Markdown heading
  (`### P1-plan-gate — ...`) or a bold paragraph lead (`**L0. Spec and pins.**`)
  whose first token starts with a letter and carries a digit or a hyphen
  (`L0`, `L1b`, `P1-plan-gate`, `DOC-release`); the structural headings of a
  plan (`Context`, `Waves`, `Shared files that force serial work`) carry none,
  so they are never read as increments.
- `names_shared_serial_file(plan_text)` — whether the plan names a concrete
  shared file that forces serial work: the phrase `shared file` / `shared
  serial file` must appear with a concrete file (backticked token, path, or
  name with an extension) on the same line or in the lines up to the next
  heading; a negated mention (`no shared file`) names nothing.
- `validate_plan_coverage(plan_text, tasks)` — returns the list of `Error:`
  lines (empty = the plan passes):
  - a block exists (`tasks` from `parse_tasks` non-empty): one `Error:` line per
    prose increment the block does not declare;
  - no block, several increments (2 or more), no named shared serial file: one
    `Error:` line naming the increments and what to declare instead;
  - no block, a single increment, or a named shared serial file: passes (a
    single increment runs serially by nature).

### `orchestration/__main__.py` — the plan-review hook

- `plan_coverage_errors(workspace, run)` reads the plan file `record_plan`
  wrote and returns the `R-OG-81.2` errors; a block `parse_tasks` refuses keeps
  its refusal, reported as one `Error:` line.
- In `execute_step`, after `record_plan` records a `plan-review` result, the
  recorded plan is validated; on failure the step reports `failed` with the
  `Error:` lines followed by the agent's summary. The `plan` step is not
  validated (R-OG-81.1 binds the prompt, R-OG-81.2 binds plan-review).

### `orchestration/backends.py` — the prompts

- `STEP_TASKS["plan"]` now instructs the agent to declare exactly one fenced
  `acp-tasks` JSON block (one entry per task with `id`, `depends_on`, `files`),
  to head each increment's prose section with its task id, and to name every
  shared file that forces serial work in a "Shared files that force serial
  work" section.
- `STEP_TASKS["plan-review"]` now instructs the agent to validate the
  declaration and to reject (ok=false with the reason) a plan with several
  increments that declares neither an `acp-tasks` block nor a named shared
  serial file.

### `agents/team_lead.md`, `agents/developer.md`

- Same guidance: rule 13 of the Project Lead profile ("Declared plan tasks",
  `R-OG-81.1`/`R-OG-81.2`) and the planning-contribution section of the
  Developer profile; both state that prose saying only "one developer at a
  time" is not a declaration.

## 2. Detection heuristics (open decision)

The spec does not fix a machine-readable marker for "several increments in
prose" or for "names the shared serial file", so the console reads them from
the prose with the heuristics above. The prompts and both role profiles now
mandate the formats the heuristics read (task-id headings, the `shared file`
phrase with a concrete file), which keeps the reading deterministic for plans
written under the new prompts. Recorded as an open decision for the run:
whether a future spec clause should pin an exact marker (for example a
`serial-file:` line) instead of the phrase heuristic.

Verified against the recorded plans of this repository:

| Plan file | Increments read | Block | Shared file named | Verdict |
| --- | --- | --- | --- | --- |
| `docs/plans/run-86e31290bc59-plan.md` (v2.9.6, the failure) | 13 (`L0`…`L10`) | none | no | rejected, one `Error:` line |
| `docs/plans/run-54c9b6d78d59-plan.md` (this run) | 10 (the task ids) | yes, covers all | yes | passes |
| `docs/plans/run-ab5c99cb072f-plan.md` | none read | yes | no | passes |

## 3. Tests

Command (from the repository root, CPython 3.14.10, WSL2):

```sh
~/.venvs/acpgen/bin/python -m unittest tests.test_plan_tasks_validation tests.test_parallel_implement -v
```

Result: **42 tests, OK** (19 new in `tests.test_plan_tasks_validation`, 23
existing in `tests.test_parallel_implement`, including the `R-OG-81.5`
measurement test of P2). The new tests cover:

- a multi-increment prose-only plan with no block and no named shared file is
  rejected with exactly one `Error:` line;
- a plan whose block covers every increment passes;
- a plan naming a shared serial file passes;
- a block that leaves an increment uncovered is refused, naming the increment;
- a single-increment plan and a plan without increments pass;
- a negated shared-file mention names nothing;
- the recorded v2.9.6 plan (`run-86e31290bc59-plan.md`) is rejected;
- the `parse_tasks` refusals are unchanged (exact messages asserted: no owned
  files, unknown dependency, duplicate identifier, self-dependency, two blocks,
  cycle via `schedule`, no block);
- the plan-review hook (`plan_coverage_errors`) reports the `Error:` lines of a
  prose-only recorded plan, none for a covered plan, the parse refusal as one
  `Error:` line for a refused block, and nothing for a missing plan file.

Regression sweep (all real results, same interpreter):

```sh
~/.venvs/acpgen/bin/python -m unittest tests.test_orchestration_choices \
  tests.test_orchestration_lessons tests.test_usage_limit_stop \
  tests.test_orchestration_plan_file tests.test_orchestration_increments \
  tests.test_implement_parallel_repo tests.test_operator_interrupt \
  tests.test_unknown_model tests.test_orchestration_dev_force \
  tests.test_missing_result_retry
```

Result: **131 tests, OK**.

Full suite (`unittest discover -s tests`): see section 4.

## 4. Full suite result

Command: `~/.venvs/acpgen/bin/python -m unittest discover -s tests -p "test_*.py"`
(run on the shared task worktree, which also carried other tasks' uncommitted
changes at the time).

Result: **2132 tests run, 5 failures, 7 skipped** — and **none of the 5
failures is caused by this task**:

| Failure | Caused by this task? | Evidence |
| --- | --- | --- |
| `test_carrier_figures` census (`test_orchestration_delivery`, 18 != 11) | No | fails identically on a clean worktree at HEAD (`9b7ec8c`) |
| `test_design_asbuilt` line citations | No | fails identically on a clean worktree at HEAD |
| `test_the_release_authority_still_reads_v230` (expects `v2.9.6`, spec now `v2.9.7`) | No | fails at HEAD: the S0-spec commit moved the version row; the frozen-surface tests are updated by the release documentation task |
| `test_the_release_version_did_not_move` (same) | No | fails at HEAD, same cause |
| `test_git_sees_no_change_under_agents` | Only transiently | it asserts a clean `git status` under `agents/`; it failed while this task's two profile edits were uncommitted and passes once they are committed |

The stale carrier figures (census counts, cited line numbers) are the
"carrier figures go stale" class the run plan's Lessons table assigns to
regeneration from the tree; the VERIFY-full-suite task owns that
regeneration. Recorded here as an open finding for the integration review.

## 5. Known limitations

- The validation runs at `plan-review` only; a `plan` step whose plan is never
  reviewed (operator approves directly) is not validated by the console.
- The increment and shared-file reading is a prose heuristic (section 2); a
  plan that declares its increments in a format the heuristics do not read
  (for example a table only) is read as declaring no increment.
- In phase `dev` the step still fails on a coverage error: `dev_acceptance`
  (rule 10 bypass) applies to `review` and `validate` only, never to
  `plan-review`.
