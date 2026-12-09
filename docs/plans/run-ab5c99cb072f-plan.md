# Plan of run ab5c99cb072f

Written by the orchestration console from the `plan-review` step (passed), phase dev.

## Request

release v2.7.0
Implement spec/orchestrator_gui.md section 23 (R-OG-23.1 to R-OG-23.8): the implement step
runs independent tasks in parallel.
Build on the delivered code: fix and extend it, do not rewrite it.
The plan declares, per task, an identifier, its dependencies and the files it owns; the
console computes the waves and runs each wave concurrently, one developer agent per task,
in its own worktree and sub-branch, up to --max-parallel N (default 20, 1 = sequential).
Merge one task at a time with --no-ff; a conflict goes to the Project Lead agent; a failed
task blocks only its dependents; resume runs only tasks not merged.
Show the tasks on the run page, with no inert control and no horizontal scrollbar.
Implement section 24 (R-OG-24.1 to R-OG-24.7): --project PATH, the projects allow-list, the project's
profile overrides and its VERSION file, so the console can work on another git repository.
Implement section 25 (R-OG-25): the release version and the blob pin come from spec/orchestrator_gui.md and
spec/orchestrator_gui.fr.md, no longer from old_spec/acpgen_and_monitor.spec (update pins.py, delivery.py,
AGENTS.md, README.md and the tests). R-OG-24.8: never write any console file into a target project.
Implement section 26 (R-OG-26): each developer runs its task's checks in its own worktree, the test command takes
--jobs N (sharded, isolated state), tester and ITSO reviews start in parallel, and one full-suite gate runs
after the last merge.
Implement section 27 (R-OG-27): every time the pages show is in the viewer's system time zone, through one
formatter; stored values stay UTC.
Implement section 28 (R-OG-28): no placeholder line in the readable transcript, one line per tool call that
follows its status, repeated lines counted.
Implement section 29 (R-OG-29): a "Deliver at the end" checkbox in the launch window, checked by default, that
drops --no-deliver from the spawned argv (amends R-OG-11.3); every gate of the command line still applies.
Implement section 30 (R-OG-30): UTF-8 is the standard at every boundary, the ASCII fold of R-A-24 is withdrawn
everywhere (S1 item, re-pin), unsafe characters show as '?', widths are per code point.
Implement section 31 (R-OG-31): the launch page has nothing disabled for lack of proof; the typed request works,
each model field is a choice among the available models read on load, with a single default entry otherwise.
Implement section 32 (R-OG-32): a `claude` agent kind (the CLI is at ~/.local/bin/claude in WSL), driven through a
non-interactive interface, with its models (for example claude-haiku-5-5) in the combo box of each step.
Implement section 33 (R-OG-33): agents/ux_analyst.md and agents/ui_designer.md are already written on this branch,
do not rewrite them; delete agents/product_designer.md and wire the two roles everywhere the eleven were counted.
The ux_analyst writes docs/design/flows/ for 'launch a run' and 'follow a run and act on it', then the ui_designer
delivers the launch page specimen, redline sheet and copy deck before the page is built.
Cover it offline with stub backends and a scratch repository, with the two plants of R-OG-23.8.
Raise the version to v2.7.0 in the authority with an S1 item, re-pin, and re-run the spec gate.
Split into increments if useful; this run delivers every one of them.
Work on branch task/orchestrator-gui-v2.7.0 and leave the worktree committed.

## Plan

# Revised plan: release v2.7.0 (R-OG-23 to R-OG-33)

Branch: `task/orchestrator-gui-v2.7.0`. Phase `dev`, so nothing blocks (`agents/team_lead.md` rule 10). This step ran in plan mode, so nothing is committed and the decisions file is not written. The implement step writes `docs/tasks/run-ab5c99cb072f-decisions.md`, commits with the Claude trailer, and leaves the worktree committed.

## 0. Review of the draft and what changed

I re-read the draft against the specification (§23, §24, §25, §26, §33), the code and the `agents/` directory. I checked these facts:

- The `v2.7.0` row is already the first row of the version table in `spec/orchestrator_gui.md`.
- Commit 8151689 and its merges already delivered the `claude` kind and `tests/test_orchestration_claude.py`, so D-4 stands.
- `agents/ux_analyst.md` and `agents/ui_designer.md` exist next to `agents/product_designer.md`.
- The only `product_designer` references in code are `orchestration/backends.py:172` and `orchestration/web/views_json.py:184`.
- `pins.py` still pins `old_spec/acpgen_and_monitor.spec`.
- No `test` or `--jobs` command exists yet, so D-3 is a real decision.

Eight amendments to the draft:

| # | Amendment | Reason |
|---|---|---|
| A1 | Ownership overlaps are now serialized. The draft ran I2, I3, I4, I1 and I8 as independent although they share `transcripts.py`, `web/server.py`, `views_json.py`, `__main__.py`, `AGENTS.md` and `README.md`. The corrected dependencies are in §3. | R-OG-23.1 and its own D-2 forbid concurrent owners of one file. |
| A2 | I1 is split in two. I1a is the design work (`docs/design/flows/`, `build/previews/`) and has no dependency. I1b is the role wiring and depends on I0. | The designers' output must exist before I8 builds the page (R-OG-33.4). I1a's files are disjoint from everything else. |
| A3 | The plan carries the `acp-tasks` block (D-1) for every increment, so the console can parse it. | R-OG-23.1 says the plan declares id, dependencies and files. |
| A4 | I0 is explicit that the spec pair already holds the v2.7.0 row and the §23-§33 text. I0 measures and pins the **current** pair. It writes no spec text unless a specialist finding is pinned (the standing "pin findings" rule). It writes the `S1-` item for the R-A-24 withdrawal and the `Component version` row in `old_spec/`. | The draft implied a spec rewrite. |
| A5 | The old pin on `old_spec/acpgen_and_monitor.spec` is retired, not kept as a second pin. The new test reads the two `spec/orchestrator_gui*.md` files. | R-OG-25.2. |
| A6 | The R-OG-31.5 census and the R-OG-22.4 census are extended, not recreated. The census test has a row for every control, with success, refusal and disabled reason. | "Fix and extend, do not rewrite." |
| A7 | RS-P1 stays open as a reservation. This plan review also read the files itself and did not dispatch the specialists. See §7. | Honest record. |
| A8 | No increment is deferred. Every one of I0 to I10 is delivered in this run, in the order of §3. | The step requires all increments. |

## 1. Role contributions

The statements are from the read-only review. RS-P1 notes that no role ran as a separate agent.

| Role | Contribution |
|---|---|
| team_lead | Orders the increments (§3). This run implements sequentially, because parallel implement cannot dogfood its own build. D-5 gives terminal `resume` for the first delivery. |
| analyst | No open question. The defaults are fixed (`--max-parallel` 20, "Deliver at the end" checked, 3 themes in `dev`). The one real ambiguity is where the test command lives (D-3). |
| architect | Run-scoped worktrees, one merge lock, a task table in the store. A project resolver is injected into `delivery.py` and `state.py`. One shared time formatter. |
| spec_specialist | Sole writer under `spec/` and `old_spec/`. Writes the two `S1-` items (version authority move, R-A-24 fold withdrawal), changes the `Version` row to `Component version`, re-pins and re-runs the spec gate. |
| dba_dwh_specialist | A `tasks` table, a `shards` table and `runs` columns (`max_parallel`, `project`, `deliver`), added by migration with the existing schema-version refusal limbs. No warehouse or pipeline impact. |
| itso | Denylist before each merge and commit (R-OG-24.8). Refusal of symlinks and `..` (R-OG-24.3). Minimal environment for the claude child (R-OG-32.4). Control, format and bidi characters shown as `?` (R-OG-30.3). The verdict is re-issued at the pair of blobs, and a withheld verdict is a reservation in `dev` (RS-P2). |
| developer | Extends `run_steps`, `execute_step`, `delivery.py`, `state.py`, `web/server.py` and `views_json.py`. Rewrites nothing. |
| tester | The checks of §5, the two R-OG-23.8 plants, the two R-OG-26.5 plants, the three R-OG-24.7 plants, and the census. Reverts each fix in a copy and requires red. |
| documentalist | The task note, the release document, the CHANGELOG, README, `docs/team-workflow.md` (twelve roles) and the end-of-run authority text with re-pin. |
| ux_analyst / ui_designer | **Impact: yes.** The launch page and the run page change, so the recorded finding matches the scope. They replace the `product_designer` consultation in the planning prompt. The two profiles are not rewritten. The ux_analyst goes first, then the ui_designer, both before I8. |

## 2. Lessons from earlier reviews

Each class has its rule and the acceptance check that prevents it from the first increment.

1. **Carrier figures drift from the tree** (test counts, "Ran N", skips, census rows, line numbers).
   - Rule: no number is typed into a note or release document. Each is regenerated by a row. Cite by heading, never by line.
   - Check: the carrier-figure test re-measures every stated figure. The gate figure comes from the final full run, never from an earlier one.
2. **Checks that cannot redden** (vacuous or subset assertions, plants shipped as deleted files).
   - Rule: every new row ships with a plant that fails it when the fix is reverted.
   - Check: the plants of R-OG-23.8, R-OG-24.7 and R-OG-26.5 are real tests, and the tester reverts each fix in a copy.
3. **Flaky full-suite discovery** (unjoined threads locking the store, shared temporary state, leftover sidecars).
   - Rule: each shard and each parallel task has its own temporary directory, store and port 0. Every thread is joined. A refusal path creates no byte.
   - Check: the full suite is green repeatedly, sharded and serial, at one SHA, and the temporary tree is empty afterwards.
4. **Catalogue and list state errors** (R-OG-20.5, R-A-62).
   - Rule: "Apply to all" reloads every changed step's list and retargets its Refresh. A failed read never overwrites a measured catalogue and never disables the form. A child that never answered is not reported as an empty answer.
   - Check: stub-service tests for each limb of R-OG-31.2 and 31.3, including the incapable-client limb.
5. **A field that never reaches the service** (the old Branch field).
   - Rule: project, max-parallel and deliver are posted, validated and recorded.
   - Check: a launch test asserts each field in the spawned argv and in the recorded run.
6. **Executable tables and carriers that disagree** (role counts, role labels).
   - Rule: the role list is derived from `agents/*.md` in one place. Twelve is asserted, never typed twice.
   - Check: a census test reads the directory and every surface.
7. **Blob pin and verdict binding.**
   - Rule: re-measure at the new blobs, keep the pin commit separate from the write, re-issue the ITSO verdict at the pair.
   - Check: the pin test reddens when either `spec/orchestrator_gui*.md` file moves.
8. **Absolute paths in diagnostics and false "nothing accumulates" claims.**
   - Rule: messages use relative paths. Cleanup is claimed only after measurement.
   - Check: a leftover-worktree test (merged worktrees are gone, failed ones remain) and a temporary-tree-empty check.
9. **Refusal paths with side effects.**
   - Rule: a refused `--project`, `--max-parallel` or plan creates no run, no branch and no byte. A conflict abort leaves the branch clean.
   - Check: the scratch repository's git state is byte-compared after each refusal.
10. **Notes that state what the tree denies.**
    - Rule: the documentalist re-reads each claim against the tree, and a claim that cannot be reproduced is removed.
    - Check: the release-document test.

## 3. Decisions and increments

### Decisions

Each is recorded in the decisions file with its choice, reason and question for the operator.

| Id | Decision |
|---|---|
| D-1 | The task declaration is a fenced `acp-tasks` JSON block (`id`, `depends_on`, `files`) in the plan file. A cycle or a task without files is refused naming the task. |
| D-2 | Overlapping owned files are serialized in plan order. A glob overlaps when its prefix overlaps. |
| D-3 | `--jobs` lives on a new `python -m orchestration test` subcommand wrapping `unittest`, sharded by module. |
| D-4 | R-OG-32 is already delivered (8151689). I9 verifies and fills gaps only. |
| D-5 | The first v2.7.0 delivery is by terminal `resume`, until R-OG-29 and R-OG-31 are built. |
| D-6 | Withheld tester or ITSO verdicts are reservations with owner and reopen condition. |

Out of scope: any new provider. Nothing is written into a target project except its own work (R-OG-24.8).

### Increments

These are the declared tasks. I1b and I2 to I8 are serialized wherever files overlap, so the corrected waves are:

| Wave | Tasks |
|---|---|
| W1 | I0, I1a, I9 |
| W2 | I1b |
| W3 | I2 |
| W4 | I3, I4 |
| W5 | I5 |
| W6 | I6 |
| W7 | I7 |
| W8 | I8 |
| W9 | I10 |

I3 and I4 share a wave because I3 owns `web/` and `views_json.py` and I4 owns `transcripts.py`, and their files are disjoint once I2 is merged.

| Id | Depends on | Owner | Files owned | Content |
|---|---|---|---|---|
| **I0** | none | spec_specialist, then developer | `old_spec/acpgen_and_monitor.spec`, `orchestration/pins.py`, `tests/test_spec_blob_pin.py`, `AGENTS.md` ("Language", "Specification custodianship"), `README.md` | R-OG-25. `AUTHORITY_PATH` names `spec/orchestrator_gui.md`. The pins cover the pair. The `Version` row in `old_spec/` becomes `Component version`. R-OG-30.2 and 30.5: the `S1-` item withdrawing the R-A-24 fold, and the UTF-8 standard in `AGENTS.md`. The re-pin and the spec-gate re-run go in a separate commit. |
| **I1a** | none | ux_analyst, then ui_designer | `docs/design/flows/*`, `build/previews/*`, the design note | R-OG-33.2 to 33.5. Flow analyses for "launch a run" and "follow a run and act on it", with current and proposed counts. Then the launch-page specimen, redline sheet and copy deck at 320, 768, 1024, 1440 and 2560 px, and 3 theme candidates in `dev`. |
| **I9** | none | developer | `orchestration/agents.py`, `tests/test_orchestration_claude.py` | R-OG-32 verification and gap-fill: offered when the CLI is at `~/.local/bin/claude`, interface recorded, models from its own catalogue (for example `claude-haiku-5-5`), a vanished model fails naming it, stdin closed with a minimal environment, stop and masking. |
| **I1b** | I0 | developer | `agents/product_designer.md` (delete), `AGENTS.md` role table, `docs/team-workflow.md`, `README.md`, `agents/team_lead.md`, `orchestration/backends.py`, role lists in `web/views_json.py` and `web/server.py` | Twelve roles everywhere, with `UX` and `UI` gate labels. The planning prompt names both roles in order. The coverage-table test (R-OG-33.3). The two profile files are not rewritten. |
| **I2** | I1b | developer | `orchestration/transcripts.py`, `orchestration/__main__.py` output helpers, response headers in `web/server.py`, a static-scan test | R-OG-30: explicit `encoding` everywhere, `charset=utf-8`, no fold function, unsafe characters shown as `?`, widths per code point. |
| **I3** | I2 | developer | `orchestration/web/assets`, time handling in `web/views_json.py` | R-OG-27: one `formatTime` and one `formatDuration`, UTC stored, an unparseable value shown as stored. |
| **I4** | I2 | developer | `orchestration/transcripts.py` renderer | R-OG-28: no placeholder line, one line per tool call following its status, "not finished", repeat counts, a closing line counting technical records. The raw view is unchanged. |
| **I5** | I0, I2 | developer | `orchestration/state.py`, `__main__.py`, `delivery.py`, new `orchestration/parallel.py` | R-OG-23 engine: parser, waves, a pool capped at `--max-parallel`, per-task worktree and sub-branch, one serialized `--no-ff` merge, Project Lead on conflict, `failed` and `blocked`, resume of the unmerged only, heartbeat prefixed with the task id. R-OG-26.1 checks in the worktree. R-OG-26.3 parallel tester and ITSO reviews, and one full-suite gate after the last merge. |
| **I6** | I5 | developer | new `orchestration/projects.py`, `delivery.py`, `state.py`, `__main__.py` | R-OG-24: `--project PATH`, `projects add/list/remove`, the allow-list, refusal of symlinks and `..`, the store under `.acp-orchestrator/projects/<id>/`, profile overrides, the `VERSION` file, and the R-OG-24.8 denylist before every merge and commit. R-OG-25.1: delivery reads the version from `spec/orchestrator_gui.md` and checks the mirror. |
| **I7** | I6 | developer | the `test` subcommand and its runner | R-OG-26.2: `--jobs N` (default CPUs capped at 8), shards with their own temporary directory, store and port 0, a merged report, and a crashed or missing shard fails the run. |
| **I8** | I1a, I3, I6, I7 | developer | `orchestration/web/server.py`, `views_json.py`, assets | R-OG-31 launch page, R-OG-29 "Deliver at the end", R-OG-23.2 and 24.1 fields, and the run-page rows for tasks, durations, shards and role sources (R-OG-23.7, 26.4, 24.4), with no inert control and no horizontal scroll from 320 px. The page follows the I1a specimen. |
| **I10** | all | documentalist, tester, itso | `docs/tasks/orchestrator-gui-v2.7.0.md`, `docs/releases/v2.7.0.md`, `CHANGELOG.md`, `docs/README.md`, end-of-run authority text | Notes, release document with Mermaid diagrams of the scheduler and the merge flow, changelog under `[Unreleased]`, end-of-run authority documentation and the final re-pin. |

```acp-tasks
[
 {"id":"I0","depends_on":[],"files":["old_spec/acpgen_and_monitor.spec","orchestration/pins.py","tests/test_spec_blob_pin.py","AGENTS.md","README.md"]},
 {"id":"I1a","depends_on":[],"files":["docs/design/flows/","build/previews/"]},
 {"id":"I9","depends_on":[],"files":["orchestration/agents.py","tests/test_orchestration_claude.py"]},
 {"id":"I1b","depends_on":["I0"],"files":["agents/product_designer.md","docs/team-workflow.md","agents/team_lead.md","orchestration/backends.py","orchestration/web/views_json.py","orchestration/web/server.py"]},
 {"id":"I2","depends_on":["I1b"],"files":["orchestration/transcripts.py","orchestration/__main__.py","orchestration/web/server.py"]},
 {"id":"I3","depends_on":["I2"],"files":["orchestration/web/assets/","orchestration/web/views_json.py"]},
 {"id":"I4","depends_on":["I2"],"files":["orchestration/transcripts.py"]},
 {"id":"I5","depends_on":["I0","I2"],"files":["orchestration/state.py","orchestration/__main__.py","orchestration/delivery.py","orchestration/parallel.py"]},
 {"id":"I6","depends_on":["I5"],"files":["orchestration/projects.py","orchestration/delivery.py","orchestration/state.py","orchestration/__main__.py"]},
 {"id":"I7","depends_on":["I6"],"files":["orchestration/__main__.py","orchestration/testrun.py"]},
 {"id":"I8","depends_on":["I1a","I3","I6","I7"],"files":["orchestration/web/server.py","orchestration/web/views_json.py","orchestration/web/assets/"]},
 {"id":"I10","depends_on":["I0","I1a","I1b","I2","I3","I4","I5","I6","I7","I8","I9"],"files":["docs/tasks/","docs/releases/","CHANGELOG.md","docs/README.md"]}
]
```

I4 and I3 are disjoint after I2 (I3 does not touch `transcripts.py`). I2 and I4 both own `transcripts.py`, which is why I4 depends on I2.

## 4. Interfaces and state

- **`tasks` table:** `run_id`, `task`, `status` (`queued`, `running`, `done`, `merged`, `failed`, `blocked`), `worktree`, `branch`, `agent`, `checks_seconds`. Added by migration, keeping the schema-version refusal limbs.
- **`runs` columns:** `max_parallel`, `project`, `deliver`. A `shards` table holds shard timings.
- **Worktree and sub-branch:** worktree at `.acp-orchestrator/worktrees/<run>/<task>`, sub-branch `task/<id>/<task>`.
- **Merge lock and denylist:** one merge lock. The denylist covers `AGENTS.md`, `agents/`, `CLAUDE.md`, `.claude/`, `.acp-orchestrator/`, `orchestration/` and `.github/workflows/`. It is checked on each sub-branch diff and each delivery commit when the target is another project.
- **Conflict hand-off:** reuses the existing agent backend. The resolution and files go into the decisions file.
- **Time formatting:** one `formatTime(iso)` and one `formatDuration(a, b)` in the shared asset. Server values are UTC strings with a `data-utc` attribute.

## 5. Acceptance checks

All checks run offline, with stub backends and scratch repositories.

- **R-OG-23**
  - Three independent tasks start together.
  - A chained task starts after its dependency's merge.
  - Two tasks owning one file run one after the other.
  - A cycle or a task without files is refused naming the task.
  - Thirty tasks never exceed `N`.
  - `0`, `-3` and `abc` are refused, and `1` is sequential.
  - A stub task that asks to delegate is refused.
  - A conflict reaches the Project Lead stub, and a refusal leaves no conflict marker.
  - One failed task blocks only its dependents, and the step message lists them.
  - A resume runs only unmerged tasks, merged worktrees are gone and failed ones remain.
  - The served run page lists the tasks and the limit.
  - **Plants:** concurrency above `N`, and merging two tasks together. Both redden.
- **R-OG-24**
  - A scratch repository is accepted.
  - A plain folder, a dirty repository, no `origin`, an unlisted path, a symlink out and `..` are each refused with one line and no leftovers.
  - A resume from another folder acts on the project.
  - Delivery reads `VERSION`, and `latest` or a missing file stops before the merge.
  - The notes land in the target and the console checkout is byte-identical.
  - **Plants:** a console write into the target, an unlisted path accepted, and a developer stub writing `AGENTS.md`, `agents/x.md` or `.github/workflows/acp.yml`.
- **R-OG-25**
  - The version is the first row of `spec/orchestrator_gui.md`.
  - A mirror mismatch or a table without a `vX.Y.Z` row stops delivery naming both files.
  - The pin test reddens when either file moves.
  - No `Version` row remains in `old_spec/`.
  - `AGENTS.md` and `README.md` name the new authority.
- **R-OG-26**
  - Two tasks' checks overlap in time, and a failing check means the task is not merged.
  - `--jobs`: the union of shards equals the serial set with no test twice. `--jobs 1` gives the serial report. A crashed shard reddens the run.
  - Tester and ITSO reviews of one commit run at once.
  - The full suite runs once after the last merge, and an integrated red branch fails there.
  - The page shows a duration per task and per shard.
  - **Plants:** a dropped shard, and two shards sharing a store.
- **R-OG-27**
  - `2026-12-09T14:14:28+00:00` shows as `15:14:28 +01:00` in `Europe/Zurich` and as `14:14:28 +00:00` in `UTC`.
  - No `Invalid Date` appears, and an unparseable value shows as stored.
  - Two pages agree on one instant.
  - A duration is identical under two zones across a DST change.
- **R-OG-28**
  - The placeholder sentence is absent.
  - A plan update shows its items.
  - A call with three updates gives one line, a never-completed call reads "not finished", and five identical lines read "x5".
  - The closing count is exact and the raw view lists all records.
- **R-OG-29**
  - The argv has no `--no-deliver` by default and has it when unchecked.
  - The confirmation text names each case, and a declined confirmation records no spawn.
  - A missing verdict in `prod` does not deliver, and a rejected push leaves the default branch unchanged.
  - The project name is shown beside the box.
- **R-OG-30**
  - Under a `cp1252` stream and a `C` locale, accents, a ligature, a non-Latin word and an emoji print as the same UTF-8 bytes.
  - A static scan finds no text `open()` without `encoding` and no response without the charset, and a planted one reddens.
  - Escape, RLO and ZWJ show as `?`.
  - Composed and decomposed `é` both measure one column.
  - No fold function remains.
- **R-OG-31**
  - A typed request launches.
  - Each offered agent's catalogue is read on load. A three-model catalogue lists three. An unreadable one shows the single default entry, a reason and a working Refresh.
  - "Apply to all" changes five steps and reloads their lists.
  - The launch control is disabled only while neither a spec file nor a request is given, with the reason in text.
  - The census lists every control with success, refusal and disabled reason.
- **R-OG-32**
  - With a stub `claude` the kind is offered and runs. Without one it reads "Not installed" and a run naming it is refused.
  - Both interfaces are covered, and a three-model catalogue fills the combo.
  - A vanished model fails naming it.
  - The child has stdin closed and no token in its environment, stop interrupts it, and its transcript is masked.
- **R-OG-33**
  - `agents/` holds `ux_analyst.md` and `ui_designer.md` and no `product_designer.md`.
  - No `product_designer` remains outside history under `docs/`.
  - The Profiles page lists twelve roles and the launch window offers each.
  - The planning prompt names both roles in order.
  - The coverage-table test reddens on an empty cell.
  - `docs/design/flows/` holds both analyses, `build/previews/` holds the specimen at five sizes, and `build/previews/themes/` holds 3 themes.
- **Whole run**
  - The spec gate is re-run at the new pair of blobs.
  - The full suite is green at one SHA, sharded and serial.
  - The temporary tree is empty afterwards.
  - No file is written into any target project.

## 6. Documentation

- **Task note:** `docs/tasks/orchestrator-gui-v2.7.0.md`, one writer and reviewed by the documentalist. It carries a pin table with `git rev-parse HEAD`, and the sha256 and line count of each pinned file, with whether the blob changed.
- **Release document:** `docs/releases/v2.7.0.md`, with Mermaid diagrams of the wave scheduler and the merge flow.
- **Changelog:** entries under `[Unreleased]` for Added, Changed, and Removed (`product_designer` and the ASCII fold). They cite `spec/orchestrator_gui.md` §23 to §33.
- **Other updates:** `README.md`, `AGENTS.md`, `docs/team-workflow.md` and `docs/README.md`.
- **Carrier rule:** no figure is typed in a carrier (lesson 1).

## 7. Reservations and what the operator may decide

- **RS-P1:** specialist roles were consulted by reading in the primary thread, not dispatched as agents. Owner: Project Lead. Reopen: first reviewed re-plan, where each role is dispatched with its profile path and confirms or amends its row. This does not block in `dev`.
- **RS-P2:** the ITSO verdict will be issued and likely withheld at the new pair of blobs. Owner: ITSO. Reopen: when the pair is re-reviewed. It blocks nothing in `dev`.
- **Operator may confirm (binding if written in the decisions file):** D-1 (the `acp-tasks` format) and D-3 (the `test` subcommand). If neither is answered, the defaults above apply and are reversible.
