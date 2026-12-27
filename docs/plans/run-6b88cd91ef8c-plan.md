# Plan of run 6b88cd91ef8c

Written by the orchestration console from the `plan` step (passed), phase dev.

## Request

Release v2.9.8: fix what the v2.9.7 run still got wrong. Work in phase dev. Nothing blocks in dev: record open decisions in docs/tasks/run-<RUN_ID>-decisions.md and go on. Resume after each usage-limit stop.

Rules for the whole run
- Spec first (R-OG-85 and following, EN and FR, own pin commit, version row v2.9.8 first), as in AGENTS.md.
- The spec_specialist writes, in the same landing and in EN and FR, one normative clause (RFC 2119 keyword, stable id, *Check:*) for EVERY item below, items 5, 6 and 7 included: R-OG-xx.1 "a task never owns a file the console does not merge, and the plan gate refuses it by name before approval" (item 6), R-OG-xx.2 "the agent and model of a step that has not run can be changed by an audited, confirmed command and page action, never by editing the store" (item 7), and R-OG-xx.3 "usage is never shown empty: it is a value or a reason" (item 5). The spec is amended through the GUI run itself, with the blob-pin procedure, never by hand.
- RUN THE TESTS (full suite, Windows and WSL) at the final commit and report the real result with host, interpreter and SHA; never claim a test passed that was not run, and never cite a run made on an earlier tree. Anything visual is checked in a real browser with tools/shoot.py and by reading the screenshots.
- Do not make any declared task write orchestration/pins.py (or any other file the console never merges from a task, see implementation.py): the re-pin is its own commit after the spec landing. The v2.9.8 run failed 17 times on exactly this: its S0-spec task owned pins.py and the console refused the merge.
- Do not delete any branch. Keep CHANGELOG.md, docs/tasks/<id>.md and docs/releases/v2.9.8.md up to date.

1. Delivery failed again (cause measured, fix it for real)
- v2.9.7 added git_environment() to orchestration/delivery.py, but the delivery still fails on Windows: "fatal: Access to the path 'C:\Windows\system-commandline-sentinel-files' is denied. fatal: could not read Username for 'https://github.com'". Reproduced with git_environment() as it stands: `git push --dry-run origin main` fails; the same push succeeds once USERPROFILE (or TEMP and TMP) is added to the child environment. The allowlist (bridge.LAUNCH_ENV_KEYS = HOME, LANG, PATH, PYTHONPATH, SYSTEMROOT) gives Git Credential Manager no profile and no temporary folder, so it falls back to C:\Windows.
- Give the git child of delivery the non-secret ***REDACTED*** Windows git needs (USERPROFILE, TEMP, TMP, and what else the measurement shows is needed: test LOCALAPPDATA, APPDATA, ProgramData one by one), only on Windows, derived from the process environment, never a token, never GIT_ASKPASS, never a shell string. Keep the allowlist closed and say in the spec which variables and why. A test must fail on the v2.9.7 code: build the child environment, run a real `git push --dry-run` against a local bare repository and a real `git ls-remote` of origin when the network is on (skipped, and said so, when it is off), and assert the sentinel message never appears.
- A run that completes but whose delivery fails must NOT read "completed": it reads "completed, delivery failed" in the list and on the run page, with the failing git message (masked), the commit waiting and the exact command to retry. Run the delivery of this very release through the console and say in the task note whether it worked; if it did not, print the reason and the command.

2. 3D view: Play must show the whole flow, serial and parallel
- Today, in the 3D view, Play only ever shows the phase being studied. It must replay the run: phases in order, each step lit while it runs, steps that ran in parallel lit together (use the recorded start and end times of the attempts and of the delegations), serial ones one after the other, with a time bar, the elapsed time, a speed control (x1, x4, x16), pause, step forward and back, and the phase name and the roles active at that moment. The 2D map and the list keep the same playback and stay authoritative (R-OG-63.4, R-OG-69).
- Improve the design again: readable at a glance, a clear difference between serial and parallel work (parallel branches drawn side by side with a join point), colour by status (running, passed, failed, omitted, uncertain) that never relies on colour alone, labels for the phases and roles always visible, a legend, a calmer background, consistent with the light and dark themes and the other pages. Keep the buttons (zoom, views, reset, earlier/later phase, play). WebGL2 with the SVG fallback stays; offline, no library, CSP unchanged, reduced motion respected, usable on a phone, keyboard reachable.
- Seed runs for a serial case, a parallel case and a failed case; a test per case on the served data; screenshots at 390, 1024 and 1440 px, light and dark, read and described in the task note; real drag, wheel, touch and Play through CDP, and say what was not tested.

3. The detail of a step must paginate its transcripts
- The page of one step of a run prints every attempt's transcript at once, which is far too long. Show the latest attempt first and a short list of the other attempts (number, status, start, duration); load one attempt at a time, and within an attempt show the messages by pages (for example 50 per page, with Previous, Next, a page number and "n messages") and a "show all" that asks first when the attempt is large. The server cuts the pages; the browser never receives a whole big transcript. Keep the deep links to an attempt and to a message, the masking of secrets, the escaping, and the layout on a phone.
- Spec clause, tests with a seeded transcript of 5, 50, 51 and 5000 messages (page counts, first and last message of each page, no message lost or repeated), a measurement of the size of the reply before and after, a screenshot of each state.

4. Use the orchestrator on another git repository, and prove it
- I want to run the console on a different git project and have it work end to end. Verify it for real, then fix what breaks: create a throwaway git repository with a local bare repository as its origin (synthetic files only), add it with `python -m orchestration projects add`, launch a run on it from the web page (Project selector) and from the command line (--project) with a stub agent, and go through plan, review, approval, implement, review, validate and delivery up to the merge on that project's default branch and its push to the local bare origin.
- Check on that run, and record the result of each line in the task note: the task branch is created in the target project and never in the console's checkout; the plans, decisions, requests and transcripts go where the spec says and none leaks into the target's history unless it is meant to; a project without AGENTS.md or agents/ still gets the role profiles of the console (the earlier run on /mnt/c/DEV/gameapp had none and its plan failed); the default branch is resolved there (main or master); a dirty tree, a missing origin, a detached HEAD and a project outside the allow-list are refused with a clear reason that changes nothing; two projects can have runs at once; the run list and the pages say which project each run belongs to; Windows paths and WSL paths (/mnt/c/...) both work.
- Write docs/using-another-project.md (English): how to add a project, what the console creates in it, what it never touches, how to launch, deliver and clean up, and the known limits. Tests for each check above with synthetic repositories; any check that cannot be run here is named "not run" with the reason.

5. Usage shown empty on the Providers and Launch pages
- Both pages show "usage not reported" (or an empty usage) for some agents (seen: vibe and ollama) even when the client does report one. Find, for each agent, where its usage is read and why it comes back empty, fix it, and where the client truly reports none say so with the reason ("this client reports no usage") instead of leaving it empty. Same sentence on both pages, from one function. Spec clause (see the rules). Test with fixtures of each client's usage output (reported, not reported, unreadable); screenshot of both pages.

6. A plan must not give a task a file the console never merges
- Plan-review (and the plan gate in code) must refuse an acp-tasks block whose task owns orchestration/pins.py or any other path implementation.py denies, naming the task and the file, before approval, so the run cannot burn its retries on it. Spec clause (see the rules) and a test with a plan that declares such a file.

7. A step whose agent or model cannot be changed after creation
- The agent and model of a step are fixed when the run is created (R-OG-20.3), so a run started with an unusable model (seen: mistral-5-0-nano, "Vibe did not return a structured result" on every attempt) can only be changed by editing the store. Give the operator a supported way: "python -m orchestration retry <run> <step> --agent A --model M" (and the same on the run page, with the confirmation naming the pair), allowed only for a step that is failed, stopped or pending and never while it runs, recorded in the audit table with the old and new pair. Spec clause, tests, screenshot.

Done means: all items delivered or explained, the full suite green on Windows and WSL at the final SHA (or each failure named with its cause), screenshots of items 2, 3, 5 and 7 read and described in the task note, the proof of item 4 recorded, v2.9.8 integrated into main with --no-ff by the console (or, if delivery fails again, the exact command printed), and the release note written.

## Plan

# Plan: v2.9.8, fix what the v2.9.7 run still got wrong

Phase `dev`. Run `6b88cd91ef8c`, branch `task/v2.9.8-6b88cd91ef8c`.

This session was in plan mode, so no file was written, nothing was committed, and the decisions file `docs/tasks/run-6b88cd91ef8c-decisions.md` does not exist yet. The first implement step must create it from the "Decisions" section below and commit it.

## Reconnaissance

**Spec**
- Governing pair: `spec/orchestrator_gui.md` and `spec/orchestrator_gui.fr.md`.
- The last clause is `### 84. The 3D view is a real WebGL2 scene (R-OG-84)`, so new clauses start at R-OG-85.
- Sections the new clauses amend:
  - `### 83. A failed delivery marks the run and says how to retry (R-OG-83)`.
  - `### 84` (3D view), `### 52. Usage bars for every provider, refreshed (R-OG-52)`.
  - `### 81. The plan declares its tasks…`.
  - `### 24. Another project as the target (R-OG-24)`, including R-OG-24.8.
  - R-OG-20.3 (the step's agent and model fixed at creation).
  - R-OG-63.4 and R-OG-69 (playback in 2D and the list).
- Form of a clause: `R-OG-xx.n` + RFC 2119 keyword + `*Check:*`.
- The version table's first row is the release authority (R-OG-25) and must read `v2.9.8` in both files.

**Delivery (item 1)**
- `orchestration/delivery.py:98` `git_environment()`:
  - It copies `bridge.LAUNCH_ENV_KEYS` and adds `GIT_TERMINAL_PROMPT=0`.
  - On Windows it also derives `HOME` through `_windows_home`.
  - `LAUNCH_ENV_KEYS = ("PATH","SYSTEMROOT","PYTHONPATH","HOME","LANG")` is at `bridge.py:222` and is also used at `bridge.py:1364`. Do not widen it for other children.
  - Add a separate delivery-only constant, for example `GIT_WINDOWS_ENV_KEYS`, in `delivery.py`.
- `R-OG-83.2` and `R-OG-83.3` already give a `delivery failed` state through `runs.delivery_error`.
- Today a completed run whose delivery failed reads `delivery failed`. Item 1 wants "completed, delivery failed" with the masked git message, the waiting commit and the retry command.
- Existing tests are in `tests/test_orchestration_delivery.py` and `tests/test_orchestration_delivery_stale.py`.

**Plan gate (item 6)**
- `parallel.DENIED_PREFIXES` (`parallel.py:429`) is `AGENTS.md`, `CLAUDE.md`, `agents/`, `.claude/`, `.acp-orchestrator/`, `orchestration/` and `.github/workflows/`. `denied_paths()` is at `parallel.py:435`.
- `implementation.py:62-140` applies it in `_denied_in_diff`, `_commit_developer_work` and `merge`.
- `__main__.py:554` calls `parallel.validate_plan_coverage(text, tasks)`. `validate_plan_tasks` sits near it, and `tests/test_plan_tasks_validation.py` covers it.
- Open measurement for the developer: `orchestration/` is a denied prefix, yet v2.9.7 tasks changed `delivery.py`. Find the exact condition under which the console refuses a merge (target project versus the console's own repo, or sub-branch merges versus a whole-task merge) and put the gate on that same condition.
- `pins.py` is the file the earlier run failed on. Whatever else the measurement shows, the gate SHALL refuse `orchestration/pins.py` for any task.

**Usage (item 5)**
- `web/server.py:2387` `agent_usage_panel` prints `usage not reported` when `views_json.most_consumed_window(reading_summary(...))` is empty.
- `views_json.AGENT_PROVIDER` is `{"claude":"anthropic","vibe":"mistral","codex":"openai","agy":"google"}`. **`ollama` is missing**, so it always reads "not reported".
- vibe maps to `mistral`, and its reading may be absent or have no windows (`NO_READING` at `views_json.py:~1490`).
- The Providers page has its own rendering of the same reading.
- Fix with one function, for example `views_json.usage_state(agent, readings)`, returning a value or a reason: `reported`, `this client reports no usage`, `not read yet`, `unreadable`. Both pages call it.

**Retry (item 7)**
- `__main__.py:204,232-241` already has a `retry` subcommand that starts a new attempt for a step.
- `state.py:1931` has `audit(...)` and `__main__.py:164,494,659` handle the stored agent and model pair (R-OG-20.3).
- `--agent` and `--model` are new, together with the matching run-page action.

**Transcripts (item 3)**
- `orchestration/transcripts.py`, plus the step page in `web/server.py` and `web/views_json.py`.
- Existing deep links to an attempt and to a message must keep working.

**3D view (item 2)**
- `web/assets/app.js` (4241 lines), `app.css`, and the SVG fallback in `server.py`.
- Playback data is `flowmap.py` plus `delegations.py` (recorded start and end times).
- v2.9.7 clauses are R-OG-84.1 to 84.6.

**Other project (item 4)**
- `orchestration/projects.py` and `tests/test_projects.py`.
- The CLI is `python -m orchestration projects add` and `--project`.
- R-OG-24 gives the target-project rules.

**Tools and tests**
- `tools/shoot.py` takes screenshots in a real browser, with `tests/test_shoot_tool.py`.
- Test rules from `docs/`: hermetic HOME, synthetic fixtures, tests under `tests/`.
- Windows and WSL are both required.

## Roles consulted

No specialist subagent ran in this session (plan mode, and no way to approve spawns). That is an availability gap. The primary thread drafted each role's contribution from the reconnaissance, and the review step must treat the contributions below as unreviewed drafts.

| Role | Contribution or reason |
| --- | --- |
| analyst | Seven items turned into testable acceptance checks. No open question blocks (dev). |
| architect | One `usage_state` function; delivery-only env constant; one plan-gate function called by the CLI, the web gate and review; paginated transcripts cut on the server. |
| spec_specialist | Writes R-OG-85 to R-OG-91 (EN and FR), then the re-pin in its own commit (T0). |
| itso | Review the git child's environment (only non-secret ***REDACTED*** variables, no token, no `GIT_ASKPASS`, no shell string), the audit of a retry, the masking of the git message, and the escaping on the paginated pages. |
| developer | Feasibility is fine; the shared-file chain below keeps writers apart. |
| tester | Acceptance checks per task; the full suite on Windows and WSL at the final SHA. |
| documentalist | Task notes, `docs/using-another-project.md`, `docs/releases/v2.9.8.md`, CHANGELOG (owned by T10 only). |
| dba_dwh_specialist | Impact on the store: audit rows plus a possible additive column. No pipeline impact. A light consultation with the developer is enough. |
| ux_analyst and ui_designer | Impact on items 2, 3, 5 and 7. They are a gap in this session: the T6, T5 and T9 notes must record the flow and design decisions made by the developer. |

## Decisions

Each has a reason and a question for the operator. All are reversible.

- **D-1:** The plan gate refuses `orchestration/pins.py` for every task, plus every path `implementation.py` denies under the same condition that the merge uses.
  - Reason: this is the measured failure.
  - Question: should the gate also refuse the whole `orchestration/` prefix?
- **D-2:** On Windows the git child receives `USERPROFILE`, `TEMP`, `TMP`, and (only if measurement shows they are needed) `LOCALAPPDATA`, `APPDATA`, `ProgramData`.
  - Reason: measured on `git push --dry-run`.
  - Question: any other variable?
- **D-3:** The status "completed, delivery failed" is a label over the stored state, with no new column.
  - Question: does the operator want a separate state value?
- **D-4:** Changing a step's agent or model is allowed only for a step that is failed, stopped or pending. It records the old and new pair in `audit`, and the web action requires a confirmation naming the pair.
- **D-5:** The re-pin of `orchestration/pins.py` is a separate commit made by the console or the primary thread after T0 lands. No declared task owns it.
- **D-6:** The default transcript page is 50 messages. "Show all" asks first above 500 messages.
- **D-7:** The final test report names the tested SHA. If a doc-only commit follows, the report says so and the tested SHA is not claimed for it.

## Lessons from earlier reviews

The classes below apply to this request. Each has a rule and an acceptance check from the first increment.

| Class | Rule | Check |
| --- | --- | --- |
| Contradictory or stale test records ("179 OK" against "not run", Ran 1941, counts 45/12 against 44/11) | A figure in a note or release record is written only from a command run on the final tree, with host, interpreter and SHA. Where possible a test regenerates it. | T10 runs the suite on Windows and WSL and writes `docs/tasks/v2.9.8-test-report.md`. A test fails when a figure in the notes differs from the one the test measures. |
| Missing served-surface tests for a clause | Every clause has a test on the served page or data, not only a unit test. | One served-surface test per R-OG-85..91 clause, listed in the T0 table. |
| A function implemented but never called from a surface (`explain_difference`) | Each new function is called from the surface that shows it, and a test reads that surface. | T2, T4, T5, T6 and T9 each have a served-page assertion. |
| Wrong recorded cause of a failure (hermetic HOME hiding pytest) | A cause is written only after reproducing it, with the command. | T1 records the measurement of each Windows variable. |
| Uncaught OSError, traceback naming local paths | Every new CLI path catches errors and prints a masked one-line reason. | T2, T7 (CLI retry) and T8 tests with a forced error. |
| User name or paths in committed files | Examples are synthetic and redacted. | A static scan (`test_static_scans.py`) is extended to the new docs. |
| Vacuous checks that cannot fail | Each new test is shown red against the v2.9.7 tree (a "plant"), and the note says so. | T1 must fail on the v2.9.7 `git_environment`; T3, T4 and T9 likewise. |
| Carrier sentences with wrong line numbers, counts or "three where it is five" | Notes cite headings and named tests, not line numbers. Counts are regenerated by a row. | T10 reviews the notes against the tree. |
| Spec amended by hand, or the verdict not re-issued at the new blob | The spec changes only through T0 with the blob-pin procedure. | The T0 note records `git rev-parse HEAD`, the sha256 and line count of both files, and the re-pin commit. |
| A task owns a file the console never merges (`pins.py`, 17 failures) | No declared task owns `orchestration/pins.py`. | The T3 gate refuses it, and the `acp-tasks` block below has no such file. |
| Usage limit stop | Resume after each stop and keep decisions in the file. | The decisions file is committed first. |

## Tasks

```acp-tasks
[
 {"id":"T0-spec","depends_on":[],"files":["spec/orchestrator_gui.md","spec/orchestrator_gui.fr.md","docs/tasks/v2.9.8-spec.md","docs/tasks/run-6b88cd91ef8c-decisions.md"]},
 {"id":"T1-git-env","depends_on":["T0-spec"],"files":["orchestration/delivery.py","tests/test_delivery_git_env.py","docs/tasks/v2.9.8-git-env.md"]},
 {"id":"T8-other-project","depends_on":["T0-spec"],"files":["orchestration/projects.py","tests/test_another_project.py","docs/using-another-project.md","docs/tasks/v2.9.8-another-project.md"]},
 {"id":"T3-plan-gate","depends_on":["T0-spec"],"files":["orchestration/parallel.py","orchestration/__main__.py","tests/test_plan_gate_denied.py","docs/tasks/v2.9.8-plan-gate.md"]},
 {"id":"T2-delivery-state","depends_on":["T1-git-env","T3-plan-gate"],"files":["orchestration/web/views_json.py","orchestration/web/server.py","tests/test_delivery_state.py","docs/tasks/v2.9.8-delivery-state.md"]},
 {"id":"T4-usage","depends_on":["T2-delivery-state"],"files":["orchestration/bridge.py","tests/test_usage_state.py","tests/fixtures/usage/","docs/tasks/v2.9.8-usage.md"]},
 {"id":"T5-transcript-pages","depends_on":["T4-usage"],"files":["orchestration/transcripts.py","orchestration/web/assets/app.js","orchestration/web/assets/app.css","tests/test_transcript_pages.py","docs/tasks/v2.9.8-transcript-pages.md"]},
 {"id":"T9-step-retry","depends_on":["T5-transcript-pages"],"files":["orchestration/state.py","tests/test_step_retry.py","docs/tasks/v2.9.8-step-retry.md"]},
 {"id":"T6-3d-playback","depends_on":["T9-step-retry"],"files":["orchestration/flowmap.py","orchestration/delegations.py","tests/test_playback_3d.py","tests/fixtures/playback/","docs/tasks/v2.9.8-3d-playback.md"]},
 {"id":"T10-release","depends_on":["T6-3d-playback"],"files":["CHANGELOG.md","docs/releases/v2.9.8.md","docs/tasks/v2.9.8-test-report.md","docs/README.md"]}
]
```

The block gives `app.js`, `app.css`, `server.py` and `views_json.py` to one owner each only on paper. Because T4, T5, T6 and T9 must also touch those files, the shared-files section below fixes their order. The block lists each task's primary files, and later tasks in the chain edit the shared files after the earlier owner has merged, so there are no concurrent writes.

### Shared files that force serial work

- `orchestration/web/server.py`: owned in turn by T2, T4, T5, T9 and T6.
- `orchestration/web/views_json.py`: owned in turn by T2, T4 and T5.
- `orchestration/web/assets/app.js` and `app.css`: owned in turn by T5, T9 and T6.
- `orchestration/__main__.py`: owned in turn by T3, T2 and T9.
- `CHANGELOG.md`: only T10 writes it. Every other task writes its entry text in its own task note.
- `orchestration/pins.py`: no task owns it. The re-pin is its own commit after T0.

Order: T0, then T1 ∥ T3 ∥ T8, then T2, T4, T5, T9, T6, T10. T1, T3 and T8 own disjoint files and may run in parallel.

### T0-spec — spec first (R-OG-85 to R-OG-91, EN and FR)

One normative clause with a stable id, an RFC 2119 keyword and a *Check:* for every item:

- **R-OG-85 (git child environment, delivery state)**
  - 85.1: on Windows the delivery git child SHALL receive `USERPROFILE`, `TEMP`, `TMP` and the measured others, derived from the process environment, and never a token, `GIT_ASKPASS` or a shell string. It names which variables and why.
  - 85.2: a completed run whose delivery failed SHALL read "completed, delivery failed" in the list and on the page, with the masked git message, the waiting commit and the exact retry command.
  - 85.3: the delivery of this release is run through the console and the result is recorded.
- **R-OG-86 (3D playback)**
  - 86.1: Play SHALL replay the run from the recorded times: serial in sequence, parallel together, with a time bar, elapsed time, x1/x4/x16, pause, step forward and back, and the phase and roles active.
  - 86.2: serial and parallel SHALL be distinct by shape and not by colour alone.
  - 86.3: a legend, always-visible labels, light and dark themes, and the keep-list (buttons, WebGL2 with SVG fallback, offline, CSP unchanged, reduced motion, phone, keyboard).
- **R-OG-87 (paginated step transcripts)**
  - 87.1: the server SHALL cut the pages. The latest attempt is first, the others are a short list, and one attempt loads at a time.
  - 87.2: messages are paged (default 50) with Previous, Next, a page number and "n messages". "Show all" asks first when the attempt is large.
  - 87.3: deep links, masking, escaping and the phone layout are kept.
- **R-OG-88 (another project)**
  - 88.1: the console SHALL run end to end on another git repository.
  - 88.2: the refusals (dirty tree, missing origin, detached HEAD, outside the allow-list) change nothing.
  - 88.3: role profiles come from the console.
  - 88.4: the run list names the project.
- **R-OG-89 (usage)**: one function SHALL produce a value or a reason ("this client reports no usage"); the same sentence appears on Launch and Providers.
  - 89.1 is item 5's "usage is never shown empty: it is a value or a reason".
- **R-OG-90 (plan gate)**
  - 90.1: a task never owns a file the console does not merge, and the plan gate refuses it by name before approval.
- **R-OG-91 (step agent and model)**
  - 91.1: the agent and model of a step that has not run can be changed by an audited, confirmed command and page action, never by editing the store.
  - 91.2: it is allowed only for a step that is failed, stopped or pending, and never while it runs.

The French mirror carries the same ids. The version row says `v2.9.8` first in both files.

Procedure:
1. Record `git rev-parse HEAD`, sha256 and line count of each file before and after the write, in `docs/tasks/v2.9.8-spec.md`.
2. Put the pin in its own commit after the write, with no declared task owning `pins.py`.
3. Re-run the spec gate.
4. Create `docs/tasks/run-6b88cd91ef8c-decisions.md` from the Decisions section above.

**Acceptance:** the spec gate is green. A test or script confirms every R-OG-85..91 clause has a *Check:* in both languages.

### T1-git-env — the delivery git child environment

- Measure first, one variable at a time, on Windows: `git push --dry-run origin main` with `USERPROFILE`, `TEMP`+`TMP`, `LOCALAPPDATA`, `APPDATA` and `ProgramData`. Record the commands and results in the task note.
- Add the delivery-only constant. Windows only, derived from the process environment, closed.
- Tests:
  - build the child environment and assert no token or `GIT_ASKPASS` is present;
  - run a real `git push --dry-run` against a local bare repository;
  - run a real `git ls-remote` of origin when the network is on, and skip with a stated reason when it is off;
  - assert the `system-commandline-sentinel-files` message never appears;
  - show the test red against the v2.9.7 `git_environment`.
- **Acceptance:** the tests pass on the new code and fail on the v2.9.7 code. ITSO reviews the environment.

### T3-plan-gate — refuse a file the console never merges (item 6)

- One function in `parallel.py` (for example `console_unmerged_paths(tasks)`), called from `__main__.py` by the plan gate (`validate_plan_coverage` area) and by plan-review. It names the task and the file.
- It refuses `orchestration/pins.py` and every path denied under the merge condition measured in the recon.
- **Acceptance:** a plan declaring `orchestration/pins.py` in an `acp-tasks` block is refused by name before approval. A plan without it is accepted. The test is red on the earlier code.

### T8-other-project — another repository (item 4)

- A test builds a throwaway git repository with a local bare origin (synthetic files only).
- It adds the repository with `python -m orchestration projects add` and starts a run from the CLI (`--project`) with a stub agent. It also runs it from the web page (Project selector) through the served API.
- The run goes through plan, review, approval, implement, review, validate and delivery, to the merge on the target's default branch and the push to the local bare origin.
- The checks to record, one line per check, with "not run" and the reason where it cannot be run here:
  1. the task branch is created in the target, not in the console's checkout;
  2. plans, decisions, requests and transcripts go where the spec says and none leaks into the target's history unless intended;
  3. a project without `AGENTS.md` or `agents/` still gets the console's role profiles;
  4. the default branch is resolved (`main` or `master`);
  5. refusals (dirty tree, missing origin, detached HEAD, outside the allow-list) change nothing and give a clear reason;
  6. two projects can have runs at once;
  7. the run list and pages name the project;
  8. Windows paths and WSL paths (`/mnt/c/...`) both work.
- Fix what breaks, within `projects.py`. If a fix needs a shared file, it is handed to the owner in the chain above and recorded.
- Write `docs/using-another-project.md` (English): add, what the console creates, what it never touches, launch, deliver, clean up, known limits.
- **Acceptance:** all eight checks recorded in `docs/tasks/v2.9.8-another-project.md`, each with its test or a "not run" reason.

### T2-delivery-state — "completed, delivery failed" (item 1, second half)

- `views_json.py` and `server.py`: the label in the Runs list and on the run page, with the masked git message, the waiting commit and the exact retry command.
- `__main__.py`: the CLI prints the same, and an error on the retry path prints a masked one-line reason, with no traceback.
- Run the delivery of this release through the console. The task note says whether it worked. If not, it prints the reason and the command.
- **Acceptance:** a seeded run with a failed delivery shows the label in the list and on its page. A test reads the served data. A screenshot is read and described.

### T4-usage — one function for a value or a reason (item 5)

- Find, for each agent (claude, vibe, codex, agy, ollama), where its usage is read and why it came back empty. The first known cause is that `ollama` has no `AGENT_PROVIDER` entry. Record the other causes found.
- One function in `views_json.py` for both the Launch panel (`agent_usage_panel`) and the Providers page, returning a value or a reason: "this client reports no usage" where the client truly reports none.
- Fixtures of each client's usage output (reported, not reported, unreadable) in `tests/fixtures/usage/`.
- **Acceptance:** both pages show the same sentence for the same state, and no agent is shown empty. A screenshot of both pages is read and described.

### T5-transcript-pages — paginated step transcripts (item 3)

- The server cuts the pages: latest attempt first, a short list of the others (number, status, start, duration), one attempt per load, messages by page of 50 with Previous, Next, page number and "n messages", and a "show all" that asks first when the attempt is large.
- The browser never receives a whole big transcript. Deep links to an attempt and a message, masking, escaping and the phone layout are kept.
- Tests with seeded transcripts of 5, 50, 51 and 5000 messages:
  - page counts, and the first and last message of each page;
  - no message lost or repeated;
  - the size of the reply before and after (measured on the v2.9.7 tree and on the new one).
- A screenshot of each state is read and described.
- **Acceptance:** all of the above, with the measured sizes recorded.

### T9-step-retry — change the agent and model of a step (item 7)

- `python -m orchestration retry <run> <step> --agent A --model M`, and the same on the run page, with a confirmation naming the pair.
- Allowed only for a step that is failed, stopped or pending, and never while it runs.
- Recorded in `audit` with the old and new pair.
- **Acceptance:**
  - tests for each state (allowed and refused);
  - the audit row has the old and new pair;
  - the store is never edited by hand;
  - the CLI prints a masked one-line reason on refusal;
  - a screenshot of the page action and its confirmation is read and described.

### T6-3d-playback — Play shows the whole flow (item 2)

- Play replays the run: phases in order, each step lit while it runs, parallel steps lit together (from the recorded attempt and delegation times), serial ones one after the other.
- Controls: a time bar, elapsed time, x1/x4/x16, pause, step forward and back, and the active phase name and roles.
- Design:
  - parallel branches drawn side by side with a join point;
  - colour by status (running, passed, failed, omitted, uncertain) that never relies on colour alone (shape or label too);
  - phase and role labels always visible, a legend, a calmer background, and light and dark themes consistent with the other pages;
  - the buttons (zoom, views, reset, earlier/later phase, play) are kept.
- WebGL2 with the SVG fallback stays. Offline, no library, CSP unchanged, reduced motion respected, usable on a phone, keyboard reachable. The 2D map and the list keep the same playback and stay authoritative (R-OG-63.4, R-OG-69).
- Seed runs for a serial case, a parallel case and a failed case, with a test per case on the served data (`tests/test_playback_3d.py`).
- Screenshots at 390, 1024 and 1440 px, light and dark, read and described in the task note. Real drag, wheel, touch and Play through CDP; the note says what was not tested.
- **Acceptance:** all of the above.

### T10-release — documentation and the final test run

- Write `CHANGELOG.md` (entries under `## [Unreleased]` from the task notes), `docs/releases/v2.9.8.md`, `docs/README.md` links and `docs/tasks/v2.9.8-test-report.md`.
- Run the full suite on Windows and WSL on the final tree. The test report gives the host, interpreter, SHA, the test count and the result of each run. A failure is named with its cause, and nothing is claimed for a run not made.
- The release note says whether the console's delivery to `main` with `--no-ff` worked. If it failed again, it prints the exact command.
- **Acceptance:** the tested SHA is the one named, no earlier tree is cited, and the documentation is checked against the tree.

## Verification

- Per task, as above; red-first on the v2.9.7 tree for T1, T3, T4 and T9.
- Spec gate after T0 and after the re-pin.
- Real-browser screenshots with `tools/shoot.py` for items 2, 3, 5 and 7, and for the delivery state.
- Full suite on Windows and WSL at the final SHA (T10). Nothing is claimed for a run that was not made.
- Only authorized changes: no branch deleted, `orchestration/pins.py` written only by the re-pin commit.
