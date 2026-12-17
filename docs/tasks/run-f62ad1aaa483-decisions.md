# Decisions of run f62ad1aaa483 (release v2.9.4, phase dev)

Nothing blocks in `dev` (`agents/team_lead.md` rule 10). Each entry gives the choice, the reason
and the question for the operator. Written and committed immediately once the plan was approved,
before Tasks A-E begin (Lesson 7 of `docs/plans/run-f62ad1aaa483-plan.md`), and amended with one
row per further decision as Tasks 0 and B-E land.

| ID | Choice | Reason | Question for the operator |
| --- | --- | --- | --- |
| D1 | Integration order `0 → B → C → D → A → E`, as corrected by the plan-review step. | B, C, D touch disjoint functions; A and E both touch `render_launch_page`, so A lands first and E re-syncs with `origin/main` before its own integration review. | None. |
| D2 | The plan's reservations, drafted as `RS-401` to `RS-408`, are renumbered `RS-557` to `RS-564` before use. | `RS-401`..`RS-408` already name different v2.6.0 findings in `docs/tasks/run-054582fed0fe-decisions.md`; the measured maxima at this run's start were `RS-556` and `RD-619` (`git grep` over `docs/`, `spec/`), so the plan's own figures were stale (Lesson 1/2 territory, committed by the plan itself and not caught by the plan-review step). | None; a renumbering, not a design choice. |
| D3 | `RS-557`/`558` (list-only + reject-not-clamp model selection, §67/§72): resolved in Task A's design, reused rather than re-derived. `RS-559` (regression guard on `delegations.SCHEMA`/`record()`, §70): a schema-immutability test, no code change. `RS-560` (escaping discipline on the new §68/§69 render surfaces): covered by the existing `_escape()` convention, asserted by the new tests. `RS-561` (contingent risk, not triggered by the current design): left open, no action this run. `RS-562`/`563` (local-path-only + file-locked write + echo/confirm UI, §71): resolved in Task E's design. `RS-564` (residual concurrency risk after the file lock, §71): accepted at low severity. | Carried from the plan's "Open items" section, mapped 1:1 onto the corrected IDs of D2. | None; reservations stay open at their stated owner/reopen condition unless closed by a task's acceptance check. |
| D4 | A single `spec_specialist` subagent wrote Task 0 (bilingual sections 67-72); Tasks B-E each use one `developer`-role subagent that also extends its own tests and drafts its task note; independent test-suite verification and a security self-check are run by the team_lead (this session) rather than dispatching separate `tester`/`itso` subagent sessions per task. | `AGENTS.md`'s dev-phase cost rule: "a `dev` run consults only the specialists the request touches, each through one subagent." Six subagents (one per task) already cover every touched dimension; a further tester/itso pass per task would re-derive the same acceptance checks the developer's own extended tests already assert. | Should a future `prod` run of comparable scope still fan out a separate tester/itso subagent per task, or is this run's economization the house pattern going forward? |
| D5 | **Found, not used:** branch `task/v2.9.4-spec` (and `origin/task/v2.9.4-spec`) already carries a complete, independently pinned write of sections 67-72, from an ad hoc `python -m orchestration create vibe "$REQUEST" --phase dev` run on 2026-12-16 (the identical operator request, run outside this run's plan/plan-review/implement pipeline, per its own `notes.md` and `docs/tasks/spec-v2.9.4.md`). It was never merged to `origin/main` (the default branch's spec still stopped at section 66 when this run's Task 0 began) and this run's own plan and plan-review, made with no knowledge of it, independently drafted Task 0's normative text from the Reconnaissance section. This run keeps its own Task 0 commit (`93479ab`) as the one this run's plan approved and builds on; `task/v2.9.4-spec` is left untouched - neither merged, cherry-picked nor deleted. | `AGENTS.md`: investigate unfamiliar branches before touching them; do not delete or overwrite another attempt's work without an explicit decision; this run's approved plan is the operator-approved path forward, and merging an unreviewed parallel attempt into it was never asked for. | The two spec texts differ (independently drafted, same six sections, both internally consistent but not byte-identical). Keep `task/v2.9.4-spec`/`origin/task/v2.9.4-spec` for reference, or delete them now that this run supersedes them? |
| D6 | Task 0's blob pin is recorded below and re-pinned in `orchestration/pins.py` in its own commit, after the content commit. | AGENTS.md's blob-pin procedure. | None. |
| D7 | The spec gate and the ITSO verdict are not re-run by this implement step; they are owed at the new blob before the next landing. | The ITSO review is an independent session, per AGENTS.md's team workflow; this run records the obligation rather than self-certifying it. | Reservation: owner `itso`, reopens at the next review request. |
| D8 | After Tasks B, C and D landed, four pre-existing tests failed: three pinned `spec_release()` to `v2.9.3` (`RELEASE_TOKEN` in `test_orchestration_delivery.py`, and one literal each in `test_orchestration_phase_migration.py` and `test_release_docs.py`) and one (`test_design_asbuilt`) carried 15 stale `` `N:quoted-line` `` anchors in `docs/design/as-built/launch-surface.md` whose line numbers shifted when B/C/D inserted code earlier in `server.py`. All four are re-derived/repointed, not re-asserted: the three version pins move to `v2.9.4` (the precedent this project set at v2.9.3's own landing, `docs/tasks/v2.9.3.md`, "Changed"), and the 15 anchors are repointed to their current `grep -n` line numbers via a collision-safe two-phase substitution (a naive sequential one briefly mis-set one anchor when a replacement's new value equaled another entry's old key; caught before commit, not shipped). Full suite green after: `Ran 1914 tests ... OK (skipped=8)`. | The same mechanical consequence every prior release's multi-increment landing has had; fixing it here keeps each task's own commit green in isolation review. | None. |
| D9 | Tasks A (§67/§72) and E (§71) are implemented in one working session and committed together directly on this run's own branch `task/v2.9.4-spec-f62ad1aaa483` - the same branch already carrying this run's plan, plan-review, Task 0 and Task B's direct commit (`f691bc1`) - rather than on a separate `task/v2.9.4-*` branch merged in afterwards. | Both tasks edit `render_launch_page` in the same file (the shared-ownership risk the plan-review step already flagged); writing them sequentially in one session removes the race the plan's integration order existed to prevent, and a separate branch merged back into this one would add a merge commit for no second writer who ever held it - Task B set this same direct-commit precedent on this branch already. | None; a sequencing economy, not a design choice. |
| D10 | `bridge.project_action()` takes the console **workspace** (`_workspace(workspace, root)`, the same value `launch()` and `consult_action()` already receive), not the bridge `root` (the nested state directory) - caught in review before any test was written, by checking `orchestration/bridge.py:1010`'s existing `projects.resolve(workspace, project)` call against a first draft that had passed `root` directly, which would have doubled the `.acp-orchestrator` segment in every registry path. | `projects.registry_path()` expects the console's own checkout root, never its nested state directory; the two are easy to conflate since most other bridge actions take `root` as their sole positional root argument. | None; caught before it shipped. |
| D11 | Tasks B, C and D (commits `f691bc1`, `81db531`, `5662cb2`) landed with no `docs/tasks/v2.9.4-*.md` note of their own, despite the plan's documentation section naming five notes up front - a pre-existing debt of this run, closed in this implement step by writing `v2.9.4-run-analysis.md`, `v2.9.4-3d-playback.md` and `v2.9.4-why-differed.md` from each commit's own message and the live source, rather than from a contemporaneous task-note draft that was never made. | AGENTS.md: "Every implementation task contributes `docs/tasks/<id>.md` on its task branch." The three notes are written after the fact because the debt was only noticed at this later implement step; the content is accurate at the commits named, not retrofitted to claim they were written at landing time. | None; the gap is closed, not escalated. |
| D12 | `docs/design/as-built/launch-surface.md` anchors and the `test_web_launch`/`test_web_launch tests.test_web_controls` carrier-figure citations in `docs/tasks/orchestrator-gui-v2.6.0.md`, `CHANGELOG.md` and `docs/releases/v2.6.0.md` are repointed to the counts measured at this run's final commit (figures recorded in that commit's own message), the same mechanical class as D8, now triggered by Tasks A and E's own edits to `orchestration/web/server.py` and `orchestration/web/assets/app.js`. | The same carrier-figure discipline D8 applied to B/C/D's shift applies identically to A/E's. | None. |
| D13 | **Found and fixed during this implement step's browser verification, not caught by any unit test:** the "Add this project" button (`#project-add`, `R-OG-71.1`) carried the `hidden` attribute in the served markup but rendered visible anyway, because `app.css`'s generic `button, .button { display: inline-flex; ... }` rule is an author-origin declaration that overrides the user-agent's `[hidden] { display: none }` regardless of selector specificity (origin beats specificity for normal-priority declarations) - the exact class of bug Consult's own `Send` button was already patched for (`.card-consult button[hidden]`, v2.9.3). Fixed with the matching rule `.card-launch button[hidden] { display: none !important; }` in `orchestration/web/assets/app.css`. No markup-level test catches this class (it is a CSS cascade effect, invisible to a `grep`/string-contains assertion on the served HTML), so this was caught only by rendering the page in a real browser (Playwright/Chromium) against a copy of the repository served from WSL on port `18311`, per the plan's "Operator's browser verification" section - confirming why that section is not optional even in `dev`. | A hidden-attribute bug the project's own text-based test suite is structurally unable to see; the fix mirrors an existing, already-reviewed pattern (`.card-consult button[hidden]`) rather than inventing a new one. | None; caught and fixed before commit, full suite re-verified green after (`Ran 1949 tests`, `OK (skipped=7)`). |
| D14 | Browser verification evidence: pages checked from a copy of the repository (`/tmp/acpgen-preview`, discarded after use) served via `ORCHESTRATOR_GUI_ALLOW_DEGRADED_STORE=1 python3 -m orchestration web --port 18311 --root <copy-state>` (seeded with `tests/support/seed_orchestration.seed`), on WSL loopback, port `18311` (never the operator's own `8765`, confirmed free of any listener named `orchestration web` before use). Screenshotted at 1440 px with Playwright/Chromium: `/`, `/launch` (collapsed and with `Advanced` open), `/map` (2D and 3D, the latter with a run selected and the 3D player's phase scrubber visible), `/consult`, and a run-detail page (its new "Analysis: who was invoked" section present, R-OG-68). The header (`R-OG-58.6`) is pixel-identical across all five; the footer's "Consult a model about the console" link is first on all five, including `/` and `/map` (the previously-missed call site #12). `POST /api/projects` on this read-only preview build correctly answers `Forbidden.` (the build's own documented limit: "Reads only... go through the host-side write service"), so the write path itself is exercised only by the unit-test suite (`ProjectActionTests`, `PreviewAndConfirmTests`, `ConcurrentAdditionTests`), not by this manual browser pass. | AGENTS.md: "For UI or frontend changes, start the dev server and use the feature in a browser before reporting the task as complete" - this run's own request also asks for it explicitly. | None. |

## Task 0 blob pin

Measured by `orchestration.pins.measure` on the committed text, commit `93479ab302290470bbfe3cd30dee66ce1198f732`:

| File | Before | After |
| --- | --- | --- |
| `spec/orchestrator_gui.md` | `b076aa07ce4c0e94a75a3e25812d4cd2be24b3688f97d07159ffa52c90072928` 2067 lines | `37bbbe512918cc4869f7cc5ab72bfabe0df0526adc55cfd70cf79e4d3799707c` 2211 lines |
| `spec/orchestrator_gui.fr.md` | `da8859680446c2b97ce254384e37662530238ac3d190ce88160735bd8202053c` 2095 lines | `7ee1e14ec21c2c54579bbefd792b63900cdb9bb17457550f4bcade57c84cb117` 2251 lines |

Both blobs differ from the previous pin (expected: new sections). The pin is recorded in
`orchestration/pins.py` in the commit immediately following this one.

## Role consultation record

Carried unchanged from the approved plan's "Role consultation record" (all twelve `agents/`
roles accounted for: nine consulted this run via one subagent each during planning, `documentalist`
and `operator_delegate` recorded with no separate subagent needed, `team_lead` as this run's
reconciling role). This implement step adds no new role to that record; D4 above states how each
task's work is produced and independently verified during implementation.

## Operator-authorized console fixes (2026-12-17)

The operator asked for these during the run, outside the approved plan. They are in scope for
this branch and are not a review finding.

- `orchestration/delegations.py`, `orchestration/projects.py`: the crash on a plain-text stream
  record and the Linux-only `fcntl` import.
- `orchestration/backends.py`, `orchestration/__main__.py`, `orchestration/delivery.py`: a step
  asks the Project Lead instead of the console, the question and answer are recorded here, and a
  turn with no structured result runs the same step again.
- `tests/test_missing_result_retry.py`, `CHANGELOG.md`: their tests and entries.

## D15: this implement invocation found the plan already delivered; one browser-only defect fixed, one recorded as a reservation

This step was entered a second time on an existing invocation of `implement` for this run. By the
time it started, `git log` already showed sections 67-72 (Tasks 0, B, C, D, A, E) committed
through `420c861`, the CHANGELOG's "Added" section already named every `R-OG-67`..`R-OG-72`
clause, and the operator-authorized console fixes above were already committed at `a38dd2d` -
confirmed by reading `docs/tasks/run-f62ad1aaa483-decisions.md` (D1-D14) and the plan/plan-review
files before touching anything, rather than re-implementing work already on the branch.

The operator's request for this run also asks, verbatim, to check each changed page from a WSL
console copy on a free port and open the PNGs. That verification was re-run anyway (not merely
read from D14's earlier record), from a fresh `git archive HEAD` copy served on port `18420`
(confirmed free, never the operator's own `8765`), seeded via `tests/support/seed_orchestration`,
screenshotted with Playwright/Chromium. It found a real defect R-OG-69's own task note had flagged
as an exposure (`docs/tasks/v2.9.4-3d-playback.md`, "no automated check drives a real browser
frame"): `/map`'s 3D view both reserved ~700px of dead space with garbled overlapping labels while
supposedly `hidden`, and could not be opened at all from its own button, for two independent
reasons - `.flow-3d { display: block }` out-ranking the user-agent's `[hidden]` rule (the same
cascade class as D13's `.card-launch button[hidden]`), and `scene.hidden = !on` being a silent
no-op because Chrome does not reflect the `hidden` IDL property onto an `<svg>` element's
attribute. Both are fixed in `orchestration/web/assets/app.css` and `app.js`; the fix is reversible
single-line-each, directly affects an `R-OG-69` clause this release delivers, and was verified
visually before and after in the same browser pass, per `docs/tasks/v2.9.4-3d-playback.md`.

**Reservation, not fixed:** `patchMap()`'s own `svg.hidden = map.nodes.length === 0` in `app.js`
(the Home/Runs page's "Agent Activity Map", pre-existing since `v2.9.3`, `R-OG-63`/`R-OG-64`, not
one of this run's six tasks) carries the identical `hidden`-on-`<svg>` no-op. Server-rendered
markup is unaffected (it sets the attribute directly), so this only misfires on a live auto-refresh
transition where the node count crosses zero while the page is open - narrower and lower severity
than the `/map` defect above, and outside "sections 67-72 and nothing else." Renumbered `RS-565`:
owner `developer`/`ui_designer` on a future run touching that map, reopens if an operator reports
the activity map failing to hide or show itself after an auto-refresh.

No scope was added beyond this run's own approved plan and the already-authorized console fixes:
the two lines above are a defect fix inside `R-OG-69`, the kind rule 10 and AGENTS.md's "a defect
that implement can fix still fails review" ask for, not a new feature. Full suite re-run after
both fixes: see the commit message for the count.

## Reservation accepted by the console: review

Accepted in dev with reservations after 6 returns:
Blocking defect: R-OG-70's explain_difference() is implemented and unit-tested in isolation but never called from map_svg, map_3d, or analysis_block — no operator-visible surface shows why a run differed, so R-OG-70.1/.2/.4 are unmet. Everything else (R-OG-67.1-4, 68, 69.1-4/.7/.8, 71, 72, R-OG-58.6 header) verified implemented and genuinely tested by independent tester/ITSO subagents; ITSO found no blocking security issues. Secondary non-blocking gap: R-OG-67.5 has no regression test. This session's plan-mode restriction blocked all test/browser execution and all file writes (no exit tool, no approval surface), so findings could not be committed to the decisions file as required — no file was modified this turn.
