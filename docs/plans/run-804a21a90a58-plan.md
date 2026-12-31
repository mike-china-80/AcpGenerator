# Plan of run 804a21a90a58

Written by the orchestration console from the `plan` step (passed), phase dev.

## Request

Release v2.9.10: close what the v2.9.9 delivery and the montage_beat run showed. Work in phase dev. Nothing blocks in dev: record open decisions in docs/tasks/run-<RUN_ID>-decisions.md and go on. Resume after each usage-limit stop.

Rules for the whole run
- Spec first: the spec_specialist writes one normative clause (RFC 2119 keyword, stable id, *Check:*) per item below, EN and FR, in one landing, folding in L10 to L13 of spec/orchestrator_lessons.md (and its .fr.md mirror), with the blob-pin procedure of AGENTS.md (own pin commit, version row v2.9.10 first in both files). The spec is amended through this GUI run, never by hand.
- No declared task writes orchestration/pins.py or any other path the console never merges from a task. Code under orchestration/ is therefore written on the task branch by the implement turn, not by declared tasks (see D-8 of run 6b88cd91ef8c); say so in the plan.
- RUN THE TESTS (full suite, Windows and WSL) at the final commit and report the real result with host, interpreter and SHA; never claim a test passed that was not run, never cite a run made on an earlier tree. Anything visual is checked in a real browser with tools/shoot.py and by reading the screenshots.
- Do not delete any branch. Keep CHANGELOG.md, docs/tasks/<id>.md and docs/releases/v2.9.10.md up to date.

1. The acp-tasks block: say exactly what it is, once, everywhere (L12)
- Seen: run e3e23116f488 (montage_beat) failed plan-review 24 times with "the acp-tasks block must be a non-empty JSON list": two models (mistral-large-4-0 and sonnet) wrote {"tasks": [...]} and were never told why it was refused. Cause: the instructions that models read (backends.py around lines 481 and 504, agents/developer.md, agents/team_lead.md) say "a fenced acp-tasks JSON block, one entry per task" and give no literal example; the only example sits in the docstring of parallel.py, which no model sees. d5b89c8 made parse_tasks accept the {"tasks": [...]} wrapper and name both shapes in its refusal; the spec still says "list".
- Put ONE literal example of the block (fence, a bare JSON list of two tasks, with id, depends_on, files) in every place a model is told to write it: the plan and plan-review prompts, agents/developer.md, agents/team_lead.md, and a single constant shared by all of them so they cannot drift. Amend the spec clause to say what the parser accepts (a bare list, or {"tasks": [...]} with no other key) and show the example. A test fails if any of those places lacks the example or if the example does not parse.
- The plan-review prompt must tell the reviewer to read the parser's verdict, not to claim it ("validated programmatically" was written without running anything): the console runs parse_tasks and validate_plan_coverage on the plan before the review's result is accepted, and puts the exact refusal in front of the model on the retry. Stop auto-retry after 3 identical failures of a step (L3), "stopped after 3 identical failures", quoting the result. Test with a stub model that keeps writing the wrong shape: one refusal text, then stop at 3, never 24.

2. Usage of every provider, correct everywhere, once and for all (L13)
- Seen repeatedly: "vibe usage not reported", "ollama usage not reported", an empty or contradictory usage on Providers and Launch, codex "100% used" with a reset date that no one could check, and the Vibe card contradicting the client (plan and pay-as-you-go not shown). v2.9.8 added one function and still did not close it. This time prove it on the real clients.
- Inventory every place usage is shown or read and make each call the ONE function (views_json.usage_state or its successor): the Providers page (card and "Details of the report"), the Launch page ("Usage of the agents"), the header, the Runs list, the run page, the Ollama page, the Map, Consult, the JSON routes and the CLI (python -m orchestration agents list or a new "usage" command). A static test lists these places by scanning the code and fails when one formats a usage itself.
- For each of claude, codex, agy, vibe, ollama (and the cards of openrouter, qwen, kimi): read the client's own source on this machine (command, app-server, cache or file), record which source and which client version, and write the real output (masked, no identifier) as a fixture under tests/fixtures/usage/<client>-<version>.txt. Windows and WSL both. Every reading returns one of: a value (used percent, window, reset date, plan name, pay-as-you-go state), or a reason in one sentence ("this client reports no usage", "not installed", "not signed in", "the source could not be read: <which, why>", "older than <time>"). Never an empty line, never "not reported" alone.
- Show the age of every reading and refresh it on Test and on "Read usage"; a reading older than a day says so. A value that exhausts a window ("100% used") shows the reset date in the operator's time zone and what the console does about it (the usage-limit stop of R-OG-37/38).
- Vibe: plan name and pay-as-you-go state beside "Authentication api_key" when both are true. Ollama: the local models, the container state and the context actually served, not a percent.
- Tests: fixtures of each client in each state (reported, none, signed out, unreadable, stale), one served-page test per place above asserting no empty usage anywhere, and screenshots of Providers, Launch, the header and the run page read and described in the task note. Where a client cannot be run here, say "not run" with the reason; never invent a figure.

3. L10: a delivery done outside the console is recorded
- A delivery completed by `deliver` or any other path clears "completed, delivery failed"; a run in that state whose waiting commit is already merged reads "completed, delivered by hand" with the merge commit. Seen on run 1027f6f3c9ed (v2.9.9): it was merged and tagged by hand and still read "delivery failed". Tests with seeded runs, screenshots of the list and of the run page.

4. L11: a read-only step never leaves the delivery blocked
- The console commits the review and validate report files (docs/plans/run-<id>-review.md, -validate.md) on the task branch after the step passes, because those steps run read-only with git denied; seen on run 1027f6f3c9ed where the delivery was refused for those two untracked files. An unclean tree at delivery lists the files, the step that wrote each and the one command that commits them. Test with a stub review step that writes its report and cannot commit: the tree is clean and the delivery succeeds.

5. A step that is uncertain can change its model
- Seen: to move run e3e23116f488 from mistral to sonnet the operator had to mark the whole run failed first, because retry --agent --model refuses an uncertain step. Allow an uncertain step to change its agent and model through the same audited, confirmed command and page action, provided the operator acknowledges partial effects (--acknowledge-uncertain). Test and screenshot of the confirmation.

Done means: all items delivered or explained, each with its clause; the full suite green on Windows and WSL at the final SHA (or each failure named with its cause); the screenshots of items 2, 3 and 5 read and described in the task note; the real usage fixtures of item 2 committed and described; v2.9.10 integrated into main with --no-ff by the console (or, if delivery fails again, the exact command printed); and the release note written.

## Plan

# Plan: release v2.9.10 (run 804a21a90a58, phase dev)

I made no file changes and no commit, because plan mode forbids writes. I wrote no decisions file: its content is the "Decisions" section below, which implement commits as `docs/tasks/run-804a21a90a58-decisions.md`.

## Reconnaissance

I read the code with grep, directly and without subagents. See "Role inputs" for the effect on consultations.

**Spec.** `spec/orchestrator_gui.md` and `spec/orchestrator_gui.fr.md` (the pair) hold the clauses. The highest is `### 94 … (R-OG-94)`, and the release table's first row is `v2.9.9`.
- Clauses to amend:
  - `### 81` (R-OG-81.1/.2): the acp-tasks block.
  - `### 89` (R-OG-89.1): usage never empty.
  - `### 85` (R-OG-85.2): "completed, delivery failed".
  - `### 83`: delivery.
  - `### 91` (R-OG-91.2): step agent and model change.
  - `### 37`: usage-limit stop (R-OG-37/38, R-OG-50).
- New clauses: R-OG-95 to R-OG-99, one per item.
- Lessons L10 to L13 are in `spec/orchestrator_lessons.md` and `spec/orchestrator_lessons.fr.md`.

**Item 1.**
- `orchestration/backends.py:481` (plan prompt) and `:504` (plan-review prompt) both say "one entry per task" and give no literal example.
- `agents/developer.md:29` and `agents/team_lead.md:23` (rule 13) do the same.
- `orchestration/parallel.py` holds the only example, in its docstring (lines 4 to 18).
- `parallel.py` also holds `TASKS_BLOCK_RE` (line 44), `parse_tasks` (line 91, with the refusal at line 111) and `validate_plan_coverage` (line 223).
- Commit d5b89c8 already makes `parse_tasks` accept the `{"tasks": [...]}` wrapper.
- No auto-retry cap exists for identical failures. Retries are driven from `orchestration/__main__.py` (around lines 1021 to 1130, 1219) and `state.py` (`retry`, `_retry`).

**Item 2.**
- `views_json.usage_state` is at `orchestration/web/views_json.py:1557`, with `reading_summary`, `most_consumed_window`, `usage_reason`, `NO_USAGE_CLIENTS` and `UNREADABLE_USAGE`.
- Callers I found: `orchestration/web/server.py:2638` (Providers) and `:3073` (Ollama).
- Other places that show or read usage must be found by the scan test: header, Runs list, run page, Map, Consult, JSON routes, `__main__` `agents list`.
- Existing tests: `tests/test_usage_state.py`, `test_web_usage.py`, `test_web_usage_page.py`.
- Existing fixtures: `tests/fixtures/usage/` (agy, claude, codex and vibe variants) and `tests/fixtures/vibe/`.
- `tools/shoot.py` takes the screenshots.

**Item 3.**
- `orchestration/views.py:207` (`DELIVERY_FAILED_STATE`) and `:257`.
- `orchestration/state.py:712` and `:1584` store the delivery failure.
- `orchestration/__main__.py:1331` and `:1448` print "delivery failed".
- `orchestration/delivery.py` `deliver()` is at line 799.

**Item 4.**
- `delivery.py:305` and `:817` refuse on `git status --porcelain` output.
- The review and validate steps run read-only with git denied (`backends.py` around line 859).
- Their reports are `docs/plans/run-<id>-review.md` and `-validate.md`.

**Item 5.**
- `state.py:1894` to `1903` (R-OG-91.2) lists the statuses whose agent and model may change, and uncertain is not among them.
- The command side is `__main__.py:241` to `245` (retry `--agent` and `--model`) and `:1112` to `1131`.
- The bridge side is `bridge.py:792` and `:815` (`acknowledge_uncertain`).
- The web side is `server.py:1511` (confirmation).

**Delivery facts.**
- `orchestration/pins.py` and everything else under `orchestration/` are never merged from a declared task. They are written on the task branch by the implement turn (D-8 of run 6b88cd91ef8c).
- The branch is `task/v2.9.10` and the default branch is `main`.

## Role inputs

In phase dev I consult only the roles the request touches.
- **Planned subagents.** The Project Lead would normally run each of these through one subagent. I did not spawn them, so these are not subagent verdicts.
  - `spec_specialist`: clauses and pins.
  - `developer`: feasibility.
  - `tester`: checks.
  - `itso`: client sources and masking.
  - `documentalist`: notes.
  - `ux_analyst` and `ui_designer`: items 2, 3 and 5 change visible surfaces.
- **No-impact records.**
  - `analyst`: the request is fully specified and needs no clarification. Item 1 of the "Decisions" section (the free-text agent kind) covers what could have been asked.
  - `architect`: no new component; the one-function rule reuses `usage_state`.
  - `dba_dwh_specialist`: no schema change planned. A "delivered by hand" run is derived from git, and the audit row reuses the existing table.
- **ITSO checks.**
  - Fixtures carry no identifiers, account names, emails or tokens, and are masked before commit.
  - Reading client caches stays read-only.
  - The retry command keeps its confirmation.
- Specialist input is recorded as "to collect at implement" in the task note. This is a gap and it blocks nothing in dev.

## Lessons from earlier reviews

| Class of error (earlier runs) | Rule | Acceptance check, from the first increment |
|---|---|---|
| Contradictory or unrun test records (54c9b6d78d59, 86e31290bc59) | Report only runs made at the final SHA, with host, interpreter and SHA; "not run" with the reason otherwise. Diagnose a failure's cause before recording it (hermetic HOME hid pytest). | The task note's test table is regenerated by a row from the final run, and the release note cites the same numbers. |
| Clause implemented but never reached from a served surface (f62ad1aaa483, 54c9b6d78d59) | Every clause has a served-page or CLI test, not only a unit test. | Per-clause test table with one served test per clause. |
| Carrier figures and line citations drifting (0f551bf6afd1, b4123a8825d5) | Cite by heading, not by line. Counts in notes are regenerated by a test row. | A carrier test recomputes counts and fails when they are stale. |
| Vacuous checks that cannot fail (174c396c2829, b4123a8825d5) | Each new check ships with a plant (a revert) that reddens it. | Each task's note lists the plant and the observed red. |
| Check that reads its expectation from the code under test | Expected strings come from the spec, never from the module constant. | Item 1's example test parses the spec's literal block, not only the constant. |
| Unclean tree and delivery blocked (L10, L11) | Console-owned commits are asserted by test. | Stub review step: clean tree and successful delivery. |
| Usage-limit notice as a plan, no structured result (f62ad1aaa483) | Resume after each usage-limit stop. Commit before stopping. | Existing R-OG-37 tests stay green. |

## Scope and decisions

**D-1.** The retry limit counts identical failures, compared by the normalized result text. At 3, the step stops with "stopped after 3 identical failures: <quoted result>". This is separate from `--max-retries`. A different text resets the count. L3.

**D-2.** Item 1's shared constant is `TASKS_BLOCK_EXAMPLE` in `orchestration/parallel.py`. The plan and plan-review prompts and the team_lead and developer profiles all embed it. The profiles are Markdown, so a test asserts that each profile contains the constant text verbatim. The spec carries the same literal block.

**D-3.** Item 1's plan-review gate: the console runs `parse_tasks` and `validate_plan_coverage` on the plan before it accepts the review's result. The exact refusal goes into the retry prompt. The prompt tells the reviewer to read the parser's verdict and not to claim one.

**D-4.** Item 2's inventory is a static test that scans `orchestration/**/*.py` for usage formatting outside `usage_state`. It has an allowlist of the single function.

**D-5.** Item 2's `reading_summary` gains `age` and `stale` (older than 24 hours says so). The reset date is shown in the operator's time zone. A window at 100% also states the R-OG-37/38 behaviour, which is the usage-limit stop and automatic resume.
- Vibe: plan name and pay-as-you-go state shown beside "Authentication api_key".
- Ollama: local models, container state and served context.
- Reading failures use the closed set of reasons from the request.
- A new `python -m orchestration usage` command prints the same function's output.

**D-6.** Item 2's real client output is read on this machine, Windows and WSL.
- `tools/read_usage.py` records the client name, version and source command (masked, no identifier) into `tests/fixtures/usage/<client>-<version>.txt`.
- A client that cannot run here gets a fixture file reading "not run: <reason>". No figure is invented.

**D-7.** Item 3: a run whose delivery failed and whose waiting commit is an ancestor of the default branch reads "completed, delivered by hand", with the merge commit. `deliver` success clears the failed mark.

**D-8.** Item 4: after a read-only step passes, the console commits its report file on the task branch (console-owned, so no agent git). An unclean tree at delivery lists the files, the writing step and the single commit command.

**D-9.** Item 5: `change_step_model` accepts an uncertain step when `--acknowledge-uncertain` is given. The audit row records the acknowledgement. The page confirmation names the partial effects.

**Open decision, recorded and defaulted (prudent and reversible).** "Delivered by hand" is detected through `git merge-base --is-ancestor`, never through a run-supplied value.

## Increments and tasks

Declared tasks own only files that a task merge carries. All `orchestration/` code is written on `task/v2.9.10` by the implement turn, in the order below. Nothing under `orchestration/` is declared.

```acp-tasks
[
  {"id": "P0-spec", "depends_on": [], "files": ["spec/orchestrator_gui.md", "spec/orchestrator_gui.fr.md", "spec/orchestrator_lessons.md", "spec/orchestrator_lessons.fr.md"]},
  {"id": "P1-profiles", "depends_on": ["P0-spec"], "files": ["agents/developer.md", "agents/team_lead.md"]},
  {"id": "P2-usage-fixtures", "depends_on": ["P0-spec"], "files": ["tools/read_usage.py", "tests/fixtures/usage/"]},
  {"id": "P3-tests", "depends_on": ["P1-profiles", "P2-usage-fixtures"], "files": ["tests/test_tasks_block_example.py", "tests/test_identical_failures.py", "tests/test_usage_everywhere.py", "tests/test_delivered_by_hand.py", "tests/test_readonly_report_commit.py", "tests/test_uncertain_retry.py"]},
  {"id": "P4-docs", "depends_on": ["P3-tests"], "files": ["CHANGELOG.md", "docs/tasks/v2.9.10.md", "docs/releases/v2.9.10.md"]}
]
```

### P0-spec — one clause per item, EN and FR, one landing
- The `spec_specialist` writes these clauses. Each carries an RFC 2119 keyword, a stable id and a *Check:*.
  - R-OG-95: the acp-tasks block (accepts a bare list or `{"tasks": [...]}` with no other key, literal example, console runs the parser before accepting the review result, 3-identical-failure stop). Amends R-OG-81.
  - R-OG-96: usage everywhere through one function, closed reasons, age, reset date, Vibe and Ollama content. Amends R-OG-89.
  - R-OG-97: delivered by hand (L10). Amends R-OG-85.
  - R-OG-98: a read-only step never blocks delivery (L11).
  - R-OG-99: an uncertain step may change its model (L12/L13 cross-references). Amends R-OG-91.
- It folds L10 to L13 into the lessons file and its mirror.
- The version row `v2.9.10` goes first in both files.
- Blob-pin procedure:
  - Pin before and after the write. Record `git rev-parse HEAD`, sha256 and `wc -l` of each file of the pair.
  - Re-pin in its own commit, after the write it pins.
  - The `PINS` change in `orchestration/pins.py` is made by the implement turn, not a task.
- Acceptance: the spec gate passes at the new blobs, and the EN and FR first rows are equal (R-OG-25).

### P1-profiles — the block, once, everywhere (item 1)
- Add `TASKS_BLOCK_EXAMPLE` (fence, a bare list of two tasks with id, depends_on and files) to `orchestration/parallel.py`.
- Embed it in the `plan` and `plan-review` prompts in `backends.py`, and in `agents/developer.md` and `agents/team_lead.md` (this task owns the two Markdown files).
- Acceptance: `tests/test_tasks_block_example.py` fails if any of the four places lacks the example verbatim or if the example does not parse with `parse_tasks`.

### P2-usage-fixtures — real client readings (item 2)
- `tools/read_usage.py` reads claude, codex, agy, vibe and ollama on Windows and WSL, and also the openrouter, qwen and kimi cards.
- Fixtures are `tests/fixtures/usage/<client>-<version>.txt`, masked.
- Acceptance: each fixture states source and version, or "not run: <reason>". A scan finds no identifier, email or token.

### P3-tests — checks (all items)
- `test_tasks_block_example.py`: the four places, plus the spec's block.
- `test_identical_failures.py`: a stub model that keeps writing the wrong shape gets one refusal text, then the stop at 3 identical failures. It never reaches 24.
- `test_usage_everywhere.py`:
  - A static scan fails when a place formats a usage itself.
  - Fixtures of each client in each state (reported, none, signed out, unreadable, stale).
  - One served-page test per place, asserting no empty usage.
- `test_delivered_by_hand.py`: seeded runs, the list and the run page.
- `test_readonly_report_commit.py`: a stub review step that writes its report and cannot commit. The tree is clean and delivery succeeds.
- `test_uncertain_retry.py`: refused without `--acknowledge-uncertain`, accepted with it, one audit row. A served confirmation test.
- Each check ships with a plant that reddens it.

### P4-docs — notes
- `docs/tasks/v2.9.10.md`: user-visible changes, how to try them, evidence, limits. It describes the screenshots (read by the writer) of Providers, Launch, header, run page, delivered-by-hand list, and the uncertain-step confirmation.
- `docs/releases/v2.9.10.md` and `CHANGELOG.md` `[Unreleased]` entries for every item.
- The `documentalist` also updates `old_spec/acpgen_and_monitor.spec` Part A at the end of the run and re-pins `PINS`.

## Shared files that force serial work

- `orchestration/backends.py`: items 1 and 4. The implement turn writes it serially.
- `orchestration/web/views_json.py`, `orchestration/web/server.py`: items 2, 3 and 5.
- `orchestration/state.py`, `orchestration/__main__.py`: items 1, 3 and 5.
- `orchestration/pins.py`: the implement turn only.
- None of these is declared by a task. The implement turn writes them in the order item 1, then 4, then 3, then 5, then 2. The `developer` owns that order.
- `CHANGELOG.md` is owned by `P4-docs` alone.
- `spec/orchestrator_gui.md` and `spec/orchestrator_gui.fr.md` are owned by `P0-spec` alone.

## Verification

- Full suite, Windows and WSL, at the final SHA. Record host, interpreter, SHA and count. A failure is named with its cause and never claimed to pass.
- Screenshots with `tools/shoot.py` in a real browser, read and described in the task note, for items 2, 3 and 5.
- Spec gate green at the new blobs, with the ITSO verdict re-issued after the re-pin. Per dev rule 10 this is a reservation and blocks nothing.
- Delivery: console `--no-ff` merge into `main`. If delivery fails, the note prints the exact command.
- No branch is deleted.
