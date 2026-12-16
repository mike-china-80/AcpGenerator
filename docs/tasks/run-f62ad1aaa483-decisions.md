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
