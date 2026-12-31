# Plan of run 804a21a90a58

Written by the orchestration console from the `plan-review` step (passed), phase dev.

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

**Plan review result for run 804a21a90a58.** The draft held up except for one defect the plan gate would have refused, and I corrected it below. Plan mode blocked every write and commit, so nothing is committed. Implement must commit this plan's text and the decisions listed under "Decisions recorded" to `docs/tasks/run-804a21a90a58-decisions.md`.

# Plan for v2.9.10 (run 804a21a90a58, phase dev), reviewed

## Review findings on the draft
- **RV-1, a defect I corrected.** The draft's heading `### Implement-turn work (not declared tasks)` reads as a task-style identifier, because `Implement-turn` contains a hyphen. I ran `parse_tasks`, `plan_increments` and `validate_plan_coverage` on the draft. It failed with `Error: increment Implement-turn is declared in prose but not in the acp-tasks block.` With the heading renamed, as below, the same three calls return the four declared increments and no error. The renamed heading is "Work written by the implement turn, outside the declared tasks".
- **RV-2, a gap I closed.** `tools/shoot.py` and `tests/test_shoot_tool.py` register the owed images, but no declared task owned either file. The implement turn writes both. Neither is under a denied prefix, so there is no merge problem.
- **Confirmed, no change:**
  - `DENIED_PREFIXES` is `AGENTS.md`, `CLAUDE.md`, `agents/`, `.claude/`, `.acp-orchestrator/`, `orchestration/` and `.github/workflows/`.
  - No declared file falls under those prefixes, so `denied_paths` returns an empty list.
  - The decisions file already exists and holds the consultation answers.
- **Role gap, carried over.** The spec_specialist and ui_designer were not consulted by subagent this turn. Both gaps block nothing in dev. They are recorded under "Role contributions".

## Corrections made to the earlier draft
- **C-1, a denied file in a task.** The earlier `P1-profiles` owned `agents/developer.md` and `agents/team_lead.md`. `agents/` is in `DENIED_PREFIXES`, so `unmerged_file_errors` refuses it under R-OG-90.1. The task is dropped, and the implement turn writes both profiles on the task branch.
- **C-2, decision labels read as increments.** `**D-1.**` to `**D-9.**` match `INCREMENT_BOLD_RE`. They are now "Decision 1" and so on.
- **C-3, the plan-review gate already exists.** `__main__.plan_coverage_errors` (about line 544) runs `parse_tasks` and `validate_plan_coverage`, and the step runner uses it at about line 774. The real gaps in item 1 are narrower:
  - The retry prompt must carry the exact refusal back to the model. Implement checks this first.
  - Nothing counts identical failures.
  - The plan-review prompt text must not let the reviewer claim a verdict.
- **C-4, item 5 entry points.** The real code paths are `state.set_step_choice`, `set_step_choice_in_transaction` and `CHOICE_CHANGE_STATUSES = ("failed", "pending")`. They also include the `choose` verb in `bridge.py` (about line 792), which has no `acknowledge_uncertain` field, plus `server.choice_panel` and `app.js`. The retry-side refusal already supports `acknowledge_uncertain`. Implement decides the path for `retry --agent --model` and the page action.
- **C-5, the existing test that item 5 inverts.** `tests/test_step_retry.py::test_a_running_passed_or_uncertain_step_is_refused_and_nothing_changes` asserts the refusal, so item 5 updates it.
- **C-6, the CLI has no usage command.** `agents list` shows no usage, so a new `python -m orchestration usage` command is needed.
- **C-7, the usage inventory is wider than the request listed.** The static scan needs an allowlist.
  - Places that format or read usage outside `usage_state`:
    - `views_json.provider_cards` and `usage_readings`
    - `server.agent_usage_panel` and its window renderer
    - `agents_without_allowance` (calls `reading_summary` and `most_consumed_window`)
    - the Launch readings
    - the browser formatting in `web/assets/app.js` (about lines 1347 to 1382)
    - `bridge.usage_reading` and the `usage` action
  - `transcripts.py` shows token usage, which is a different thing and goes on the allowlist.
  - No header, Runs list, Map or Consult usage display was found in the code. Implement confirms this. If a place shows none, the clause says so. If one exists, it calls the function.
- **C-8, the lesson clauses are already drafted.** `spec/orchestrator_lessons.md` already carries R-OG-L10.x to L13.x, and the French mirror carries the matching L-sections. `P0-spec` folds those into R-OG-95 to R-OG-99. It does not write them from scratch.

## Reconnaissance
**Spec.** `spec/orchestrator_gui.md` and `.fr.md` form the pair. The highest clause is `### 94`, and the version table's first row is `v2.9.9`.
- Clauses to amend: `### 81` (R-OG-81.1/.2), `### 89` (usage never empty), `### 85` (delivery state), `### 83`, `### 91` (R-OG-91.2), `### 90`, and the usage-limit stop R-OG-37/38.
- New clauses: R-OG-95 to R-OG-99, one per item.
- Lessons: `spec/orchestrator_lessons.md` and `.fr.md` hold L10 to L13 with draft clauses.

**Item 1.**
- Prompts and profiles:
  - `backends.py` at about line 481 (plan prompt) and about lines 504 to 508 (plan-review prompt).
  - `agents/developer.md:29` and `agents/team_lead.md:23` (rule 13).
- `parallel.py`:
  - `TASKS_BLOCK_RE` (44)
  - `parse_tasks` (91, with its refusal naming both shapes)
  - `plan_increments` (160)
  - `validate_plan_coverage` (223)
  - `DENIED_PREFIXES` (454)
  - `unmerged_file_errors` (203)
- Console gate: `__main__.plan_coverage_errors` (about 544), called at about 774, with the `Error:` line placed at the front of `result`.
- Retry loop: `__main__.py` about 1144 to 1250 (`retries_used`, `max_retries`, `store.retry`). `server.py:841` also calls `parse_tasks`, for display only.

**Item 2.**
- `views_json.usage_state` is at 1557. `reading_summary`, `most_consumed_window`, `usage_reason`, `NO_USAGE_CLIENTS` and `UNREADABLE_USAGE` sit beside it. The other places are in C-7.
- Tests to extend: `tests/test_usage_state.py`, `tests/test_web_usage.py`, `tests/test_web_usage_page.py` and `tests/test_usage_limit_stop.py`.
- Fixtures: `tests/fixtures/usage/` already holds agy, claude, codex and vibe variants.
- Screenshots: `tools/shoot.py`. `tests/test_shoot_tool.py` enforces owed images (R-OG-38.3/.6).

**Item 3.**
- `views.py` (`DELIVERY_FAILED_STATE`, about 207 and 257)
- `state.py` (about 712 and 1584)
- `__main__.py` (about 1331 and 1448)
- `delivery.deliver` (799)

**Item 4.**
- `delivery.py` refusals on `git status --porcelain` (about 305 and 817).
- `implementation._commit_developer_work` (71) is for developer work only, so there is nothing to reuse for reports.
- New commit point: the step runner, after a passed `review` or `validate` step.

**Item 5.** The code paths are in C-4.

**Facts every step needs.**
- Branch `task/v2.9.10`; default branch `main`.
- `orchestration/` and `agents/` are never merged from a declared task (D-8 of run 6b88cd91ef8c).
- Test commands:
  - Windows: `.\.venv\Scripts\python.exe -m pytest` and `-m unittest discover -s tests`.
  - WSL: `/home/mike/venvs/AcpGenrator/bin/python3 -m pytest` and `-m unittest discover -s tests`.
  - The `.venv` in the repo is Windows-only.
  - Each result is recorded with host, interpreter and `git rev-parse HEAD`.

## Role contributions
- **spec_specialist:** not run as a subagent this turn (gap, blocks nothing in dev). Its work is `P0-spec`, with the lessons drafts already present.
- **developer:** consulted. Contributed C-3, C-4, C-6, C-7 and the commit-point findings for item 4.
- **tester:** consulted. Contributed the checks listed under "Checks".
- **itso:** consulted. Contributed the masking rules and the console-commit and retry-action rules under "Security conditions".
- **ux_analyst:** consulted. Contributed the flow contract under "UX flow contract".
- **ui_designer:** not run, because it follows the UX flow contract. It is recorded as "to consume the contract at implement". These are wording and placement changes on existing cards, with no new component. Reopen if the screenshots show a layout problem. This gap blocks nothing in dev.
- **documentalist:** `P3-docs` owns the notes. Its review comes at the end of the run.
- **analyst:** no impact, because the request is fully specified.
- **architect:** no impact. There is no new component. The one-function rule reuses `usage_state`, and the identical-failure count is local to the retry loop.
- **dba_dwh_specialist:** no impact. There is no schema change. "Delivered by hand" is derived from git, and the audit row reuses the existing table.

The UX and UI contributions match the task scope. Items 2, 3 and 5 change visible wording, badges and a confirmation dialog, so the UX flow contract applies. Items 1 and 4 change no interface.

## Lessons from earlier reviews
| Class of error (earlier runs) | Rule | Acceptance check, from the first increment |
|---|---|---|
| Contradictory or unrun test records (54c9b6d78d59, 86e31290bc59) | Report only runs made at the final SHA, with host, interpreter and SHA. Write "not run" with the reason otherwise. Diagnose a failure's cause before recording it. | The task note's test table comes from the final run, and the release note cites the same numbers. |
| Clause implemented but never reached from a served surface (f62ad1aaa483, 54c9b6d78d59) | Every clause has a served-page or CLI test. | One served test per clause, in a table in the task note. |
| Drifting carrier figures and line citations (0f551bf6afd1, b4123a8825d5) | Cite by heading, never by line. A test recomputes the counts. | The carrier test fails when a count is stale. |
| Vacuous checks that cannot fail (174c396c2829, b4123a8825d5) | Each check ships with a plant that reddens it. | The note lists each plant and the red observed. |
| A check reads its expectation from the code under test | Expected strings come from the spec. | Item 1's test parses the spec's literal block as well as the constant. |
| Unclean tree and blocked delivery (L10, L11) | Console-owned commits are asserted by test. | A stub review step: clean tree, delivery succeeds. |
| Usage-limit notice returned as a plan (f62ad1aaa483) | Resume after each stop and commit before stopping. | The R-OG-37 tests stay green. |
| A task owns a file the console never merges (v2.9.7) | Run `unmerged_file_errors` on this plan. | Declared files avoid `orchestration/`, `agents/` and `AGENTS.md`. |
| A plan heading that reads as an undeclared increment (RV-1) | No heading or bold lead may start with a hyphenated or digit-bearing token unless a task declares it. | `validate_plan_coverage` on this plan returns no error. |

## Decisions
- **Decision 1 (identical failures).** The count compares the normalized result text, with paths and timestamps stripped. At 3 the step stops with "stopped after 3 identical failures: <quoted result>". A different text resets the count. The check sits in the step-runner retry loop in `__main__.py`, beside `retries_used`, and in the web and bridge retry path if one exists. It is independent of `--max-retries`.
- **Decision 2 (shared constant).** `TASKS_BLOCK_EXAMPLE` lives in `orchestration/parallel.py`. It is a fence with a bare list of two tasks with `id`, `depends_on` and `files`.
  - The plan and plan-review prompts import it. The two profiles carry its text verbatim, written by implement. The spec carries the same block.
  - A test checks all four places plus the spec block, and parses the example with `parse_tasks`. It also asserts that `{"tasks": [...], "x": 1}` is refused.
- **Decision 3 (plan-review gate).** The existing `plan_coverage_errors` gate stays. The review prompt tells the reviewer that the console's parser verdict decides and that it must not claim "validated". The retry prompt carries the exact refusal.
- **Decision 4 (usage scan).** A static test scans `orchestration/**/*.py` and `web/assets/app.js` for usage formatting outside the one function. The allowlist is the function itself plus token-usage code in `transcripts.py`.
- **Decision 5 (reading content).** `reading_summary` gains `age` and `stale`. The reset date is shown in the operator's time zone. An exhausted window says what the console does under R-OG-37/38. Vibe and Ollama carry their own content. Every failure uses one of the closed reasons. A new `usage` command prints the same function's output.
- **Decision 6 (real client readings).** Read on this machine, Windows and WSL, through a masking writer. The writer is an allowlist (percent, window, rounded reset, plan class, version, state), not a redaction regex. A client that cannot run here gets a fixture "not run: <reason>", and no figure is invented.
- **Decision 7 (delivered by hand).** A run in "delivery failed" whose waiting commit is an ancestor of `main` reads "completed, delivered by hand" with the merge commit. This uses `git merge-base --is-ancestor`, never a run-supplied value. A successful `deliver` clears the failed mark.
- **Decision 8 (console report commit).** After a passed read-only step, the console commits only that step's report path. The path is an explicit list, the run id is validated as hex, and no `git add -A` is used. A refused delivery lists the files, the writing step and the one commit command.
- **Decision 9 (uncertain step).** Both the `choose` and retry paths accept an uncertain step when the operator acknowledges. The audit row records the acknowledgement. The page action keeps its confirmation and same-origin check.
- **Open decisions, defaulted.** None blocks. The spec amendment of R-OG-91.2 lands first.

## Security conditions (ITSO)
- Fixtures contain no account ids, emails, org names, tokens, absolute home paths, session ids, exact timestamps or reset identifiers.
- Captures are never committed raw. Add `*.raw` and `build/` to `.gitignore`.
- Client caches are opened read-only, and no client command that refreshes a token is run.
- A test scans `tests/fixtures/usage/` for email, `sk-`, `Bearer`, `/home/`, `/Users/`, a UUID and an exact ISO timestamp, with a planted leak that reddens it.
- A human reads the fixtures before the first commit.
- The retry action never auto-acknowledges. It is refused for an unknown model or a step that is not uncertain.
- The ITSO verdict at the new blob is withheld in dev. It is a reservation owned by itso, to reopen before the next landing.

## UX flow contract
- **Usage reading (same wording everywhere):** `73% used · 5h window · resets Fri 3 Jan 14:00 (Europe/Paris) · read 12 min ago`.
  - Older than a day: `stale, read 2 days ago`, with the Read usage button beside it.
  - At 100%: `Limit reached. The console stops this run and resumes at 14:00.`
  - No value: one sentence such as `Not signed in` or `This client reports no usage`. Never a blank.
  - Vibe: `Authentication api_key · plan Pro · pay-as-you-go on`.
- **Delivered by hand:** a neutral badge (not red) in the list and on the run page, `completed, delivered by hand`. The detail line reads `merged as <short sha> outside the console`.
- **Uncertain retry:**
  - The dialog is titled `This step may have partly run`.
  - Its body says that files or commits may already exist and that retrying with <agent/model> will not undo them.
  - A required checkbox reads `I accept partial effects`, and the confirm button stays disabled until it is checked.
  - Cancel has the default focus.
  - The CLI prints the same text and requires `--acknowledge-uncertain`.

## Checks
- **Item 1:**
  - The example is in all places and parses.
  - A stub model that keeps writing the wrong shape gets one refusal text, a retry at 1 and 2, and a stop at 3, never 24.
  - A different failure resets the count.
  - `{"tasks": [...], "x": 1}` is refused.
- **Item 2:**
  - The scan has a planted place that reddens it.
  - A fixture of each client in each state (reported, none, signed out, unreadable, stale).
  - One served-page test per place in the census, derived from the routes and templates.
  - Tests for the CLI `usage` command (exit code, stdout and stderr) and the JSON routes.
  - A stale age, a reset date in the operator's time zone, and the 100% case.
  - The fixture-masking scan with its plant.
  - Screenshots of Providers, Launch, the header and the run page, read and described.
- **Item 3:**
  - A real temporary git repo with merged, not-merged and missing-commit cases.
  - A run-supplied value is ignored.
  - The list, the run page, the CLI and the JSON route are all checked.
  - Screenshots of the list and the run page.
- **Item 4:**
  - A stub review step that writes its report and cannot commit: the tree is clean and delivery succeeds.
  - Only the report files are committed.
  - The unclean-tree message when the console cannot commit.
- **Item 5:**
  - `test_step_retry.py` is updated: uncertain without the flag is still refused, a running step is still refused, a live attempt still blocks, and the audit row records the acknowledgement.
  - An argparse test through `python -m orchestration`: exit code, stderr text, and `--help` listing the flag.
  - A served confirmation test and a screenshot.
- **Screenshots:** register every new view in `tools/shoot.py`'s owed-image list, so that a missing image fails `tests/test_shoot_tool.py`.
- **Plan gate:** `parse_tasks` and `validate_plan_coverage` on this plan return the four tasks and no error. I ran this and it passed.
- **Full suite:** Windows and WSL at the final SHA, with the real result and host, interpreter and SHA. A failure is named with its cause. No run on an earlier tree is cited.

## Increments and tasks
Declared tasks own only files that a task merge carries. All code under `orchestration/`, the two `agents/` profiles, `orchestration/pins.py`, `tools/shoot.py`, `tests/test_shoot_tool.py` and `.gitignore` are written on `task/v2.9.10` by the implement turn (D-8 of run 6b88cd91ef8c). No declared task writes `orchestration/`, `agents/` or `AGENTS.md`.

```acp-tasks
[
  {"id": "P0-spec", "depends_on": [], "files": ["spec/orchestrator_gui.md", "spec/orchestrator_gui.fr.md", "spec/orchestrator_lessons.md", "spec/orchestrator_lessons.fr.md"]},
  {"id": "P1-usage-fixtures", "depends_on": ["P0-spec"], "files": ["tools/read_usage.py", "tests/fixtures/usage/"]},
  {"id": "P2-tests", "depends_on": ["P0-spec", "P1-usage-fixtures"], "files": ["tests/test_tasks_block_example.py", "tests/test_identical_failures.py", "tests/test_usage_everywhere.py", "tests/test_delivered_by_hand.py", "tests/test_readonly_report_commit.py", "tests/test_uncertain_retry.py", "tests/test_step_retry.py"]},
  {"id": "P3-docs", "depends_on": ["P2-tests"], "files": ["CHANGELOG.md", "docs/tasks/v2.9.10.md", "docs/releases/v2.9.10.md"]}
]
```

### P0-spec: one clause per item, EN and FR, one landing
- The `spec_specialist` writes these clauses. Each carries an RFC 2119 keyword, a stable id and a *Check:*. They fold in the R-OG-L10 to L13 drafts already in the lessons file.
  - R-OG-95: the acp-tasks block. It accepts a bare list or `{"tasks": [...]}` with no other key, shows the literal example, has the console run the parser before accepting a review, and stops at 3 identical failures. Amends R-OG-81.
  - R-OG-96: usage everywhere through one function, closed reasons, age, reset date, Vibe and Ollama content. Amends R-OG-89.
  - R-OG-97: delivered by hand. Amends R-OG-85.
  - R-OG-98: a read-only step never blocks delivery. Amends R-OG-83.
  - R-OG-99: an uncertain step may change its model with acknowledgement. Amends R-OG-91.2.
- The version row `v2.9.10` goes first in both files, and the two first rows are equal (R-OG-25).
- Blob pin:
  - Record `git rev-parse HEAD`, the sha256 and `wc -l` of both files before and after the write.
  - Re-pin in its own commit, after the write it pins.
  - The `PINS` change in `orchestration/pins.py` is made by the implement turn.
- Acceptance: the spec gate passes at the new blobs.

### P1-usage-fixtures: real client readings (item 2)
- `tools/read_usage.py` reads claude, codex, agy, vibe and ollama on Windows and WSL, plus the openrouter, qwen and kimi cards. It writes masked output with the allowlist writer.
- Fixtures are `tests/fixtures/usage/<client>-<version>.txt`. Each states its source and client version, or "not run: <reason>".
- Acceptance: the masking scan passes and its plant reddens it.

### P2-tests: checks for all items
Seven test modules, listed in the task block above, each with a plant that reddens it. They are written red-first, before the code.

### P3-docs: notes
- `docs/tasks/v2.9.10.md` records the user-visible changes, how to try them, the evidence and the limits. It carries the table of served tests and the screenshots, read and described, for items 2, 3 and 5.
- `docs/releases/v2.9.10.md` and the `CHANGELOG.md` `[Unreleased]` entries cover every item.
- The documentalist also updates `old_spec/acpgen_and_monitor.spec` Part A at the end of the run and re-pins.

### Work written by the implement turn, outside the declared tasks
Code is written in this serial order: item 1, then 4, then 3, then 5, then 2. Each step stays on the task branch.
1. Item 1:
   - the `TASKS_BLOCK_EXAMPLE` constant
   - both prompts
   - the two profiles
   - the retry-prompt refusal check
   - the identical-failure stop
2. Item 4: the console report commit and the unclean-tree message.
3. Item 3: the "delivered by hand" derivation in `views.py`, the state, and the list and run page.
4. Item 5: the `choose` and retry paths, `choice_panel` and `app.js`.
5. Item 2:
   - the one function
   - its callers
   - the browser formatter
   - the `usage` command
   - the age and refresh
   - the Vibe and Ollama content
6. Then the final verification.

## Shared files that force serial work
- `orchestration/backends.py`: items 1 and 4.
- `orchestration/web/views_json.py` and `orchestration/web/server.py`: items 2, 3 and 5.
- `orchestration/state.py`, `orchestration/__main__.py` and `orchestration/bridge.py`: items 1, 3, 4 and 5.
- `orchestration/web/assets/app.js`: items 2 and 5.
- `tools/shoot.py` and `tests/test_shoot_tool.py`: items 2, 3 and 5.
- `tests/test_step_retry.py`: item 5 only, owned by `P2-tests`.
- None of the `orchestration/` files is declared by a task. The implement turn writes them serially in the order above.
- `CHANGELOG.md` is owned by `P3-docs` alone. The spec pair is owned by `P0-spec` alone.

## Verification
- Full suite on Windows and WSL at the final SHA, recorded with host, interpreter and SHA.
- Screenshots with `tools/shoot.py` in a real browser, read and described for items 2, 3 and 5.
- Spec gate green at the new blobs. The ITSO verdict is re-issued after the re-pin, and in dev it is a reservation.
- Delivery: a console `--no-ff` merge into `main`. If delivery fails, the note prints the exact command.
- No branch is deleted.

## Decisions recorded (for implement to commit to the decisions file)
- RV-1: renamed the implement-turn heading so the plan gate accepts the plan. Reason: the hyphenated token read as an undeclared increment.
- RV-2: `tools/shoot.py` and `tests/test_shoot_tool.py` are written by the implement turn. Reason: no declared task owns them, and they are not denied paths.
- Reservation, owner spec_specialist: its consultation did not run as a subagent. Reopen if P0-spec's clauses contradict the lessons file.
- Reservation, owner ui_designer: it consumes the UX contract at implement. Reopen if the screenshots show a layout problem.
