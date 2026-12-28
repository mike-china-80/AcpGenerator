# Plan of run 6b88cd91ef8c

Written by the orchestration console from the `plan-review` step (passed), phase dev.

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

# Plan of run 6b88cd91ef8c: v2.9.8, fix what the v2.9.7 run still got wrong

Phase `dev`. Branch `task/v2.9.8-6b88cd91ef8c`. This review was read-only because the session is in plan mode. Nothing was written or committed, so the decisions below are recorded in the OUTCOME ("consulted") for the console to write to `docs/tasks/run-6b88cd91ef8c-decisions.md`. That file already exists and holds two plan-step answers. No specialist subagent ran, so every role entry below is a draft with a recorded reservation.

## Review findings against the draft

1. **Blocking defect, now corrected.** `parallel.DENIED_PREFIXES` includes `orchestration/`. `implementation.py` applies it in `_commit_developer_work` (:81) and `merge` (:136), with no exemption for the console's own checkout.
   - `__main__.run_declared_tasks` is the only caller, and it runs in any workspace.
   - The draft's tasks T1, T2, T3, T4, T5, T6 and T9 all owned `orchestration/*.py`, so the console would have refused every one of them, the same failure as the `pins.py` run.
   - The corrected plan declares only files the console merges: `spec/`, `tests/`, `docs/`, `tools/`, `CHANGELOG.md`.
   - For `orchestration/` code, see D-8.
2. The draft's block listed T4 as owning `bridge.py`, which no item touches, and left T2, T4, T5, T6 and T9 owning shared files only "on paper". The corrected block declares exactly what each task writes.
3. T0 owned the decisions file that other steps also append to. The primary thread owns it now, and no task does.
4. UX and UI are not "no impact" for items 2, 3, 5 and 7. The draft's gap is kept, and a flow contract is added in the "Roles" section.
5. Confirmed facts:
   - `AGENT_PROVIDER` lacks `ollama`.
   - The last clause is R-OG-84.
   - `git_environment()` is at `delivery.py:98`.
   - `LAUNCH_ENV_KEYS` is at `bridge.py:222` and must not widen.

## Reconnaissance (kept from the draft, corrected)

**Spec**
- Governing pair: `spec/orchestrator_gui.md` and `spec/orchestrator_gui.fr.md`.
- New clauses start at R-OG-85, after `### 84. The 3D view is a real WebGL2 scene`.
- Clauses amended or related: `### 83` (failed delivery), `### 84`, `### 52` (usage), `### 81` (declared tasks), `### 24` including R-OG-24.8, R-OG-20.3, R-OG-63.4 and R-OG-69.
- The first row of the version table (R-OG-25) must read `v2.9.8` in both files.

**Delivery (item 1)**
- `orchestration/delivery.py:98` `git_environment()` copies `bridge.LAUNCH_ENV_KEYS` and adds `GIT_TERMINAL_PROMPT=0`. On Windows it derives `HOME` through `_windows_home`.
- Add a delivery-only constant, for example `GIT_WINDOWS_ENV_KEYS`.
- `runs.delivery_error` already exists (R-OG-83.2/.3).
- Existing tests: `tests/test_orchestration_delivery.py` and `tests/test_orchestration_delivery_stale.py`.

**Plan gate (item 6)**
- `parallel.denied_paths` (`parallel.py:435`) is the same function the merge uses.
- `__main__.py:554` calls `parallel.validate_plan_coverage`. `tests/test_plan_tasks_validation.py` covers the plan gate.
- The gate calls `parallel.denied_paths` on each task's `files`. That is the same condition as the merge, so the gate refuses `orchestration/pins.py` and every other denied path.

**Usage (item 5)**
- `web/server.py:~2387` `agent_usage_panel` prints "usage not reported".
- `views_json.AGENT_PROVIDER` has no `ollama`.
- One function, `views_json.usage_state(agent, readings)`, serves both pages and returns a value or a reason.

**Retry (item 7)**
- `__main__.py:~204,232-241` has `retry` without `--agent` or `--model`.
- `state.py:~1931` has `audit`.

**Transcripts (item 3)**
- `orchestration/transcripts.py`, plus the step page in `web/server.py` and `web/views_json.py`.

**3D view (item 2)**
- `web/assets/app.js`, `app.css`, the SVG fallback in `server.py`, `flowmap.py` and `delegations.py`.

**Other project (item 4)**
- `orchestration/projects.py`, `tests/test_projects.py`, and R-OG-24.

**Tools and tests**
- `tools/shoot.py`, hermetic HOME, synthetic fixtures. Windows and WSL are both required.

## Roles

| Role | Contribution or reason |
| --- | --- |
| analyst | Draft: seven items turned into acceptance checks. No question blocks in dev. |
| architect | Draft: one `usage_state`, one delivery-only env constant, one plan-gate function, server-side pages. Flags the `orchestration/` merge denial (D-8). |
| spec_specialist | T0: R-OG-85 to R-OG-91 in EN and FR, then the re-pin commit. |
| itso | Draft: review the git child's environment (no token, no `GIT_ASKPASS`, no shell string), the audit of a retry, masking and escaping. Verdict at the new blob is withheld in dev, which blocks nothing. |
| developer | Draft: feasible, subject to D-8. |
| tester | Acceptance checks per task. Full suite on Windows and WSL at the final SHA. |
| documentalist | Task notes, `docs/using-another-project.md`, the release note, CHANGELOG (T10 only). |
| dba_dwh_specialist | No impact. The audit table exists and no schema or pipeline changes. |
| ux_analyst | **Unavailable (gap, reservation RS-1).** Flow contract by the developer for items 2, 3, 5 and 7. The 3D flow is serial then parallel on one time bar. Transcripts show the latest attempt first, then an attempt list, then message pages. Usage shows a value or a reason. Retry shows a confirmation that names the pair. The tester checks it in the browser. |
| ui_designer | **Unavailable (gap, RS-1).** Design constraints are in T6, T5, T4 and T9. They cover colour plus shape and label, legend, themes, 390/1024/1440 px, and reduced motion. Reopen if a screenshot reads badly. |

## Decisions

- **D-1:** The gate refuses `orchestration/pins.py` plus every path `parallel.denied_paths` denies (the merge's own condition), naming the task and the file.
- **D-2:** On Windows the git child receives `USERPROFILE`, `TEMP` and `TMP`, plus `LOCALAPPDATA`, `APPDATA` and `ProgramData` only if measured as needed. It never receives a token or `GIT_ASKPASS`.
- **D-3:** "completed, delivery failed" is a label over the stored state, with no new column.
- **D-4:** The retry pair change is allowed only for a failed, stopped or pending step. The old and new pair go in `audit`.
- **D-5:** The re-pin of `orchestration/pins.py` is its own commit after T0. No task owns it.
- **D-6:** Transcript page size is 50. "Show all" asks first above 500 messages.
- **D-7:** Test figures are written only from a command run on the final tree, with host, interpreter and SHA.
- **D-8 (new, material):** No declared task can merge `orchestration/` code, in any workspace.
  - Choice: the block declares only mergeable files. Code under `orchestration/` is written on the task branch by the implement step's Project Lead turn, as the `fix(review)` commits of v2.9.7 were. It is not a declared task's file.
  - T3 narrows nothing. It adds R-OG-90.2: the plan gate and the merge SHALL apply the one denial list to every workspace (the console checkout included), and the spec states that code changes for the console itself land outside declared tasks.
  - Question for the operator: should the denial list exempt the console's own checkout, so that declared tasks can carry code?
  - Reopen: if the implement step cannot land code this way, the operator decides the exemption.

## Lessons from earlier reviews

| Class | Rule | Check |
| --- | --- | --- |
| Contradictory or stale test records (179 OK vs not run, Ran 1941, 45/12 vs 44/11) | A figure is written only from a command on the final tree, with host, interpreter and SHA. | T10 runs both hosts and writes the test report. A test compares the figures in the notes with what it measures. |
| Missing served-surface tests (R-OG-82.4/.5/83.3) | Every clause has a test on the served page or data. | One served-surface test per R-OG-85..91 clause, listed in the T0 table. |
| Function never called from a surface (`explain_difference`) | Each new function is called from its surface, and a test reads that surface. | T2, T4, T5, T6 and T9 each assert on the served page. |
| Wrong recorded cause (hermetic HOME hid pytest) | A cause is recorded only after reproducing it, with the command. | T1 records one measurement per Windows variable. |
| Uncaught OSError or traceback with local paths | Every new CLI path prints a masked one-line reason. | Forced-error tests for the T2, T9 and T8 CLI paths. |
| User names or absolute paths in committed files | Examples are synthetic. | `tests/test_static_scans.py` is extended to the new docs. |
| Vacuous checks that cannot fail | Each new test is shown red against the v2.9.7 tree. | T1, T3, T4, T5 and T9 notes record the red run. |
| Carrier sentences with wrong line numbers or counts ("three where it is five") | Notes cite headings and test names, not lines, and counts come from a regenerating row. | T10 reviews the notes against the tree. |
| Spec changed by hand, or the verdict not re-issued at the new blob | The spec changes only through T0 with the blob-pin procedure. | The T0 note records `git rev-parse HEAD`, sha256 and line count of both files, and the re-pin commit. |
| A task owns a file the console never merges (`pins.py`, 17 failures) | No declared task owns `orchestration/pins.py` or any path under `orchestration/` (D-8). | The T3 gate test, and the block below holds no denied path. |
| Usage-limit stops and returned "no structured result" | Decisions are committed first, and the run resumes after each stop. | The decisions file carries D-1 to D-8. |

## Tasks

> Operator ruling (implement runs serial): the console refuses every declared task that owns a path under
> `orchestration/` (D-8), so the task block below is kept as a plan of work only (fence `json`, not `acp-tasks`).
> The implement step is one Project Lead turn that does the work in the order of the block, writing code on the task
> branch and committing after each task.

```json
[
 {"id":"T0-spec","depends_on":[],"files":["spec/orchestrator_gui.md","spec/orchestrator_gui.fr.md","docs/tasks/v2.9.8-spec.md"]},
 {"id":"T1-git-env","depends_on":["T0-spec"],"files":["tests/test_delivery_git_env.py","docs/tasks/v2.9.8-git-env.md"]},
 {"id":"T3-plan-gate","depends_on":["T0-spec"],"files":["tests/test_plan_gate_denied.py","docs/tasks/v2.9.8-plan-gate.md"]},
 {"id":"T8-other-project","depends_on":["T0-spec"],"files":["tests/test_another_project.py","docs/using-another-project.md","docs/tasks/v2.9.8-another-project.md"]},
 {"id":"T2-delivery-state","depends_on":["T1-git-env","T3-plan-gate"],"files":["tests/test_delivery_state.py","docs/tasks/v2.9.8-delivery-state.md"]},
 {"id":"T4-usage","depends_on":["T2-delivery-state"],"files":["tests/test_usage_state.py","tests/fixtures/usage/","docs/tasks/v2.9.8-usage.md"]},
 {"id":"T5-transcript-pages","depends_on":["T4-usage"],"files":["tests/test_transcript_pages.py","docs/tasks/v2.9.8-transcript-pages.md"]},
 {"id":"T9-step-retry","depends_on":["T5-transcript-pages"],"files":["tests/test_step_retry.py","docs/tasks/v2.9.8-step-retry.md"]},
 {"id":"T6-3d-playback","depends_on":["T9-step-retry"],"files":["tests/test_playback_3d.py","tests/fixtures/playback/","docs/tasks/v2.9.8-3d-playback.md"]},
 {"id":"T10-release","depends_on":["T6-3d-playback","T8-other-project"],"files":["CHANGELOG.md","docs/releases/v2.9.8.md","docs/tasks/v2.9.8-test-report.md","docs/README.md"]}
]
```

### Shared files that force serial work

- `tests/test_static_scans.py`: extended by T1, T8 and T10, one after another. The chain is T1, then T8, then T10 (T10 also depends on T8).
- `docs/README.md`: T10 only.
- `CHANGELOG.md`: T10 only. Every other task puts its entry text in its own note.
- `orchestration/web/server.py`, `orchestration/web/views_json.py`, `orchestration/web/assets/app.js`, `orchestration/web/assets/app.css` and `orchestration/__main__.py`: code files edited on the task branch, not declared (D-8). They are edited in the order T2, T4, T5, T9, T6, which is the `depends_on` chain above.
- `orchestration/pins.py`: no task owns it. The re-pin is its own commit after T0.

Order: T0, then T1 ∥ T3 ∥ T8, then T2, T4, T5, T9, T6, T10.

### T0-spec: spec first (R-OG-85 to R-OG-91, EN and FR)

One clause per item, each with an RFC 2119 keyword, a stable id and a *Check:*.

- **R-OG-85** (git child environment and delivery state)
  - 85.1: Windows delivery git child variables, which ones and why, never a token, `GIT_ASKPASS` or a shell string.
  - 85.2: "completed, delivery failed" with the masked git message, the waiting commit and the retry command.
- **R-OG-86** (3D playback)
  - 86.1: replay from recorded times, serial in sequence and parallel together, with time bar, elapsed time, x1/x4/x16, pause, step back and forward, phase and roles.
  - 86.2: serial and parallel differ by shape, join point and label, not by colour alone.
  - 86.3: legend, labels, themes, and the keep-list.
- **R-OG-87** (transcript pages)
  - 87.1: the server cuts the pages. The latest attempt comes first, one attempt loads at a time, and "show all" asks first above 500 messages.
  - 87.2: deep links, masking, escaping and the phone layout are kept.
- **R-OG-88** (another project)
  - 88.1 to 88.4: end to end, refusals change nothing, role profiles from the console, the project is named in the list and pages.
- **R-OG-89.1**: usage is never shown empty. It is a value or a reason, from one function, with the same sentence on Launch and Providers.
- **R-OG-90**
  - 90.1: a task never owns a file the console does not merge, and the plan gate refuses it by name before approval.
  - 90.2: one denial list for the gate and the merge (D-8).
- **R-OG-91**
  - 91.1: the agent and model of a step that has not run can be changed by an audited, confirmed command and page action, never by editing the store.
  - 91.2: only a failed, stopped or pending step, never one that is running.

The French mirror carries the same ids and the same first version row.

Procedure:
1. Record the blob pin (before and after) in `docs/tasks/v2.9.8-spec.md`.
2. The pin is its own commit after the write, outside any task.
3. Re-run the spec gate.

**Acceptance:** the spec gate is green. A test confirms each R-OG-85..91 clause has a *Check:* in both languages.

### T1-git-env: delivery git environment (item 1)

- Measure `git push --dry-run origin main` one variable at a time (`USERPROFILE`, `TEMP`+`TMP`, `LOCALAPPDATA`, `APPDATA`, `ProgramData`), with the commands recorded in the note.
- Code: the delivery-only constant in `delivery.py`, Windows only, derived from the process environment, closed.
- Tests:
  - the child environment contains no token and no `GIT_ASKPASS`;
  - a real `git push --dry-run` against a local bare repository never prints `system-commandline-sentinel-files`;
  - a real `git ls-remote origin` runs when the network is on, and is skipped with a stated reason when it is off;
  - the test is red against the v2.9.7 `git_environment`.
- **Acceptance:** green on the new code, red on v2.9.7, and the ITSO reads the environment.

### T3-plan-gate: refuse unmerged files (item 6)

- Code: one function in `parallel.py` (for example `console_unmerged_paths(tasks)`) that uses `denied_paths`. The plan gate in `__main__.py` and the plan-review path call it. It names the task and the file.
- **Acceptance:** a plan declaring `orchestration/pins.py` in an `acp-tasks` block is refused by name before approval. A plan without it is accepted. The test is red before the change.

### T8-other-project: another repository (item 4)

- A synthetic repository with a local bare origin. `python -m orchestration projects add`. A run from the CLI (`--project`) with a stub agent, and from the web page (Project selector) through the served API.
- The full path: plan, review, approval, implement, review, validate, delivery, merge on the target's default branch, and the push to the bare origin.
- Eight recorded checks, each with its test or "not run" and the reason:
  1. the task branch is created in the target and never in the console's checkout;
  2. plans, decisions, requests and transcripts go where the spec says, with no leak into the target's history;
  3. a project without `AGENTS.md` or `agents/` still gets the console's role profiles;
  4. the default branch is resolved (`main` or `master`);
  5. refusals (dirty tree, missing origin, detached HEAD, outside the allow-list) give a clear reason and change nothing;
  6. two projects can have runs at once;
  7. the run list and pages name the project;
  8. Windows and WSL paths both work. The Windows check is "not run" where the host is WSL only.
- Fixes go in `projects.py` under D-8.
- `docs/using-another-project.md` (English) covers add, what is created, what is never touched, launch, deliver, clean up and the known limits.

### T2-delivery-state: "completed, delivery failed" (item 1, second half)

- Code: label in the run list and on the run page (`views_json.py` and `server.py`). It shows the masked git message, the waiting commit and the exact retry command. The CLI prints the same and a masked one-line error.
- The release's own delivery is run through the console. The task note says whether it worked, or prints the reason and the command.
- **Acceptance:** a seeded run with a failed delivery shows the label in the list and on its page, a test reads the served data, and a screenshot is read and described.

### T4-usage: a value or a reason (item 5)

- Find where each agent's usage is read (claude, vibe, codex, agy, ollama) and why it came back empty. `ollama` has no `AGENT_PROVIDER` entry. Record the other causes found.
- One function, `usage_state`, serves `agent_usage_panel` and the Providers page. Where a client reports none it says "this client reports no usage".
- Fixtures under `tests/fixtures/usage/` cover reported, not reported and unreadable.
- **Acceptance:** both pages show the same sentence, no agent shows empty, and a screenshot of both pages is read.

### T5-transcript-pages: paginated step transcripts (item 3)

- Code: server-side pages in `transcripts.py`. The latest attempt comes first, the others are a short list (number, status, start, duration), one attempt loads at a time, and messages come 50 per page with Previous, Next, a page number and "n messages". "Show all" asks first above 500 messages.
- The deep links, masking, escaping and phone layout are kept.
- Tests with transcripts of 5, 50, 51 and 5000 messages: page counts, first and last message of each page, no message lost or repeated.
- Measure the reply size on the v2.9.7 tree and on the new one.
- A screenshot of each state is read and described.

### T9-step-retry: change a step's agent and model (item 7)

- `python -m orchestration retry <run> <step> --agent A --model M`, and the same page action with a confirmation that names the pair.
- Only for a failed, stopped or pending step, and never while it runs.
- The `audit` row holds the old and new pair, and the CLI prints a masked one-line reason on refusal.
- Tests cover each state, allowed and refused. The screenshot of the page action and its confirmation is read and described.

### T6-3d-playback: Play shows the whole flow (item 2)

- Play replays the run from the recorded attempt and delegation times: phases in order, steps lit while they run, parallel steps lit together and serial ones in sequence. It has a time bar, elapsed time, x1/x4/x16, pause, step back and forward, and the phase and roles active.
- Design: parallel branches side by side with a join point. Status is colour plus shape or label (running, passed, failed, omitted, uncertain). Labels are always visible, there is a legend, the background is calmer, and the themes match the other pages.
- The existing buttons stay. WebGL2 with the SVG fallback stays. Offline, no library, CSP unchanged, reduced motion respected, usable on a phone, keyboard reachable. The 2D map and the list stay authoritative (R-OG-63.4, R-OG-69).
- Seeded serial, parallel and failed runs, with one served-data test per case.
- Screenshots at 390, 1024 and 1440 px, light and dark, are read in the note. Real drag, wheel, touch and Play are driven through CDP, and the note says what was not tested.

### T10-release: documentation and the final run

- Write `CHANGELOG.md`, `docs/releases/v2.9.8.md` and `docs/README.md` links.
- Write `docs/tasks/v2.9.8-test-report.md`. It runs the full suite on Windows and WSL on the final tree and gives host, interpreter, SHA, count and result for each run. A failure is named with its cause.
- The release note says whether the console's delivery to `main` with `--no-ff` worked. If not, it prints the exact command.

## Verification

- Red-first on the v2.9.7 tree for T1, T3, T4, T5 and T9.
- Spec gate after T0 and after the re-pin.
- `tools/shoot.py` screenshots for items 2, 3, 5 and 7 and for the delivery state, read in the notes.
- Full suite on both hosts at the final SHA.
- No branch deleted. `orchestration/pins.py` is written only by the re-pin commit.

## Operator decisions needed

None block in dev. The operator should read D-8 (denial list and code landing), RS-1 (UX and UI roles unavailable) and D-1 (whole `orchestration/` prefix).
