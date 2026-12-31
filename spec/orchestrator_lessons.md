# Orchestrator — lessons learned (draft of the next specification, English)

> **Status: draft.** This file is the *request* of the next release (`v2.9.X`, where X
> follows the first row of the version table of `spec/orchestrator_gui.md`). It is not
> part of the blob-pinned pair. The `spec_specialist` folds each clause below into
> `spec/orchestrator_gui.md` and its French mirror `spec/orchestrator_gui.fr.md`
> through the approval gate and the blob-pin procedure of `AGENTS.md`; the ids here are
> **provisional** (the next free number after the last clause of the pair is used when
> folding). A run launched on this file implements what it says.
>
> Origin: the runs `86e31290bc59` (v2.9.6), `54c9b6d78d59` (v2.9.7), `276aac106298`,
> `87115e2aecea` and `6b88cd91ef8c` (v2.9.8). Its mirror is `spec/orchestrator_lessons.fr.md`.

## Summary

The console is operated from the GUI. Nine lessons of three recent releases are turned
into rules: who runs a run, where it lives, when a failure stops being retried, how a
step's model is changed, how a plan is checked, how clients and catalogues age, how a
delivery ends, how a request is traced, and how the GUI explains a run.

## L1. A run is started, followed and recovered from the GUI (R-OG-L1)

- R-OG-L1.1 The run page and the Runs list SHALL show, for every run that is running,
  whether a worker is alive: process id, host, start, last heartbeat, and the word
  "alive" or "gone". *Check:* a stub worker that exits leaves the run readable as "no
  worker is running this run since <time>".
- R-OG-L1.2 A run state "needs inspection" SHALL always carry its reason and the one
  action to take (Resume, or Retry with the acknowledgement of partial effects).
  *Check:* no served page carries "needs inspection" without both.
- R-OG-L1.3 A launch or a Resume from the GUI SHALL start its worker detached from the
  page and from any terminal, on the host that owns the run. A worker started from a
  terminal SHALL be shown as such: "started from a terminal; it stops when the terminal
  closes". *Check:* a worker started from a stub terminal is labelled; one started by the
  service is not.

## L2. A run belongs to one host (R-OG-L2)

- R-OG-L2.1 The store SHALL record, for each run, the host (Windows, or the WSL
  distribution) and the interpreter that created it and its worktrees.
- R-OG-L2.2 Starting, resuming or retrying a run from another host SHALL be refused
  before any step, with the reason and the host to use, and SHALL change nothing. The
  run page SHALL name its host. *Check:* a store recording a WSL host refuses a start
  that claims Windows, and the refusal names WSL.

## L3. A failure is never retried blindly (R-OG-L3)

- R-OG-L3.1 After 3 consecutive failures of one step with the same result text,
  automatic retry SHALL stop; the step reads "stopped after 3 identical failures", quotes
  the result, and names the likely causes and the fix. `--max-retries` stays the upper
  bound. *Check:* identical failures stop at 3; different failures continue to the bound.
- R-OG-L3.2 A refusal that cannot change between attempts (a refused model, a file the
  console never merges, a host mismatch) SHALL NOT be retried at all. *Check:* each of
  the three ends the step at the first attempt.

## L4. The agent and model of a step can be changed before it runs (R-OG-L4)

- R-OG-L4.1 A step that is failed, stopped, uncertain or pending SHALL accept a new
  agent and model through `python -m orchestration retry <run> <step> --agent A --model M`
  and through the run page (a confirmation that names the old and the new pair). It
  SHALL be refused while the step runs. Each change SHALL be recorded in the audit table
  with both pairs. *Check:* every state is allowed or refused as stated; the store is
  never edited by hand. (If a release already delivered this, verify it end to end.)

## L5. A plan is checked before it is approved (R-OG-L5)

- R-OG-L5.1 The plan gate SHALL refuse an `acp-tasks` block that gives a task a file the
  console never merges, two tasks one file without a dependency, or a task no file, and
  each refusal SHALL name the task and the file. Plan-review SHALL read the same
  function. *Check:* three seeded plans are refused with those reasons; a sound plan
  passes.
- R-OG-L5.2 The refusal list SHALL be one list for the gate and for the merge, and the
  specification SHALL state whether the console's own checkout is exempt, with the
  reason. *Check:* the test reads the one list.

## L6. Models and clients move under the console (R-OG-L6)

- R-OG-L6.1 Each provider card SHALL show "last checked <time>, client version <v>".
- R-OG-L6.2 The model catalogue, the usage and the update of each installed client SHALL
  be verified on the real clients of the machine, read-only where a real update would
  run, and the task note SHALL list, per client, what was checked and what was not.

## L7. A delivery happens or says exactly why not (R-OG-L7)

- R-OG-L7.1 A run whose delivery failed SHALL read "completed, delivery failed", with
  the masked git message, the waiting commit and the exact command to retry, in the list
  and on the run page.
- R-OG-L7.2 The release SHALL be delivered through the console, and the task note SHALL
  record whether the push, the merge `--no-ff`, the version branch and the tag were made.

## L8. A request is traced (R-OG-L8)

- R-OG-L8.1 The Launch page SHALL show, before the confirmation, the size of the typed
  request and a short fingerprint; the run page SHALL show the fingerprint of the request
  it runs. A request refused for size SHALL name the limit and its value. *Check:*
  requests of 8 KB, 60 KB and 64 KB plus one byte.

## L9. The GUI diagnoses a run (R-OG-L9)

- R-OG-L9.1 The run page and the step page SHALL carry a section "What is happening",
  built by one function from what the console records, read-only, masked and
  size-bounded.
- R-OG-L9.2 For a running step it SHALL give: the worker (L1.1), the session, the time
  since the last activity and what it was, the attempts with their outcome ("7 attempts:
  6 failed on T0-spec, 1 running since 01:23"), the meaning of every "not finished" or
  "not recorded" column, the commits made on the task branch since the step began, the
  files modified and not committed, and what the next step waits for.
- R-OG-L9.3 For a failed or uncertain step it SHALL give the cause chain, each link
  quoting the record it comes from: what failed, which task, the result text, whether the
  task's own transcript shows the work was done and only the structured result is
  missing, whether the failure repeats identically (L3), and the one action that follows.
  When the cause is not established it SHALL say so and name what was ruled out.
- R-OG-L9.4 For a plan with declared tasks it SHALL say why they run serial or parallel,
  which task blocks which, and any task that can never merge (L5).
  *Check (L9):* seeded runs — running, failed with work done, failed with no work, worker
  gone, uncertain — read the same section from the served page, and a screenshot of each
  is read.

## L10. A delivery done outside the console is recorded (R-OG-L10)

*Folded into the working specification in v2.9.10: R-OG-97.1 and R-OG-97.2 (`spec/orchestrator_gui.md`, section 97).*

- R-OG-L10.1 When `python -m orchestration deliver` (or any other path) completes the
  delivery of a run's branch, the run SHALL leave the state "completed, delivery failed"
  and clear its delivery error, so that the list and the run page never say a delivery
  failed after the merge is on the default branch. The console SHALL also check, when it
  shows a run in that state, whether the waiting commit is already an ancestor of
  `origin/<default>`, and say so ("delivered by hand at <time>"). *Check:* a seeded run in
  the failed state whose commit is merged reads "completed, delivered" with the merge
  commit; one whose commit is not merged keeps the failure and its retry command.

## L11. A read-only step never leaves the delivery blocked (R-OG-L11)

*Folded into the working specification in v2.9.10: R-OG-98.1 and R-OG-98.2 (`spec/orchestrator_gui.md`, section 98).*

- R-OG-L11.1 The report files that the `review` and `validate` steps write under
  `docs/plans/` (run-`<id>`-review.md, run-`<id>`-validate.md) SHALL be committed on the
  task branch by the console after the step passes, because those steps run read-only and
  their git is denied. A delivery SHALL NOT fail for them. *Check:* a stub review step
  that writes its report and cannot commit leaves a clean tree and a delivery that
  succeeds.
- R-OG-L11.2 When the tree is still unclean at delivery, the refusal SHALL list the
  files, say which step wrote each, and offer the one command that commits them. *Check:*
  a seeded unclean tree prints the files and the command.

## L12. The task block is described once, with an example (R-OG-L12)

*Folded into the working specification in v2.9.10: R-OG-95.1 to R-OG-95.3 (`spec/orchestrator_gui.md`, section 95).*

- R-OG-L12.1 Every place that tells a model to write the `acp-tasks` block (the plan and
  plan-review prompts, `agents/developer.md`, `agents/team_lead.md`) SHALL carry one
  literal example of it, from a single constant, and the specification SHALL say what
  the parser accepts: a bare JSON list of task objects, or `{"tasks": [ ... ]}` with no
  other key. *Check:* a test fails if a place lacks the example or the example does not
  parse.
- R-OG-L12.2 The console SHALL run the parser and the coverage check on the plan before
  accepting a plan-review result, and the exact refusal SHALL be put before the model on
  the retry. After 3 identical failures the step SHALL stop (R-OG-L3.1). *Check:* a stub
  model that keeps writing the wrong shape gets one refusal text and stops at 3.

## L13. Usage is a value or a reason, from one function, everywhere (R-OG-L13)

*Folded into the working specification in v2.9.10: R-OG-96.1 to R-OG-96.5 (`spec/orchestrator_gui.md`, section 96).*

- R-OG-L13.1 Every place that shows or reads a usage (the Providers page and its
  details, the Launch page, the header, the Runs list, the run page, the Ollama page, the
  Map, Consult, the JSON routes and the CLI) SHALL call the one usage function. *Check:*
  a scan of the code fails when a place formats a usage itself.
- R-OG-L13.2 For each of claude, codex, agy, vibe and ollama the console SHALL read the
  client's own source on the machine, record the source and the client version, and
  return a value (used percent, window, reset date, plan name, pay-as-you-go state) or a
  one-sentence reason ("this client reports no usage", "not installed", "not signed in",
  "the source could not be read: <which, why>", "older than <time>"), never an empty
  line. *Check:* fixtures of each client in each state; a served-page test per place.
- R-OG-L13.3 Every reading SHALL show its age and refresh on Test and on "Read usage"; a
  reading older than a day SHALL say so; an exhausted window SHALL show the reset date in
  the operator's time zone and what the console does about it.

## L14. A developer turn states its OUTCOME format and a missing one is not a lost task (R-OG-L14)

- R-OG-L14.1 Every prompt that asks an agent for an OUTCOME line (developer, conflict
  resolution, every role) SHALL state the exact line, `OUTCOME: {"ok": true, "summary":
  "<one sentence>"}`, with one example, from one shared constant. *Check:* a scan fails
  when a prompt says "OUTCOME" without that constant.
- R-OG-L14.2 When a declared task's turn fails only with "did not return a structured
  result." and its worktree holds changes or commits ahead of the task branch, the
  console SHALL go on to commit, merge and the gates, which decide; with no work it SHALL
  fail the task as before. *Check:* `tests/test_task_outcome_format.py` (free-text
  OUTCOME with work passes; none without work fails; other failures still fail).
- R-OG-L14.3 The task table SHALL show the step's agent, not the run's kind.
  *Evidence:* runs 804a21a90a58 (17 failed attempts, claude) and e3e23116f488 (mistral
  wrote `OUTCOME: P1 complete ...` after correct work).

## Acceptance of the release

Each lesson is delivered or explained with its clause; the section "Lessons learned" of
`docs/team-workflow.md` lists each lesson, its evidence (run, attempt, message) and the
clause that covers it; the full suite is green on Windows and WSL at the final commit;
the screenshots of L1, L2, L3, L4, L8 and L9 are read and described in the task note.
