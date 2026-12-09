# Plan of run ab5c99cb072f

Written by the orchestration console from the `plan` step (passed), phase dev.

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

# Plan: release v2.7.0 (R-OG-23 to R-OG-33)

Branch: `task/orchestrator-gui-v2.7.0`. Phase: `dev`, so nothing blocks (`agents/team_lead.md` rule 10). Planning is read-only, so this plan commits nothing. Implement commits on the task branch with the Claude trailer, and decisions go to `docs/tasks/run-ab5c99cb072f-decisions.md`.

## 0. Role consultations

The primary thread read the specification (§23 to §33, version row `v2.7.0` at line 123), the code, the profiles and the notes. No subagent was dispatched: plan mode allows only read-only exploration, and one pass over the whole repository covered the scope. This is a **gap against the AGENTS.md "every specialist" rule** and is recorded as reservation **RS-P1**. Owner: Project Lead. Reopen condition: first reviewed re-plan, when each role below is dispatched with the profile path and `AGENTS.md` and confirms or amends its row.

| Role | Input (from the read) |
|---|---|
| team_lead | Orders the increments. Parallel implement cannot dogfood its own build, so this run implements sequentially. R-OG-23 is built first so later increments can use it. |
| analyst | The request carries no open question. The defaults are fixed (`--max-parallel` 20, "Deliver at the end" checked, 3 themes in `dev`). The one real ambiguity is where the "test command" with `--jobs` lives (see D-3), since none exists today. |
| architect | Run-scoped worktrees, one merge lock and a task table in the store (R-OG-23.6). A project resolver (`--project`, allow-list, store under `.acp-orchestrator/projects/<id>/`) is injected into `delivery.py` and `state.py`, replacing their workspace argument. A single `console_time` JS formatter serves every page. |
| spec_specialist | The single writer under `spec/` and `old_spec/`. Folds findings, writes the two `S1-` items (version authority move, R-A-24 fold withdrawal), changes the `Version` row in `old_spec/acpgen_and_monitor.spec` to `Component version`, and re-pins. |
| dba_dwh_specialist | Impact: the store gains a `tasks` table (run, task, status, worktree, sub-branch, agent, elapsed) and `runs` columns (`max_parallel`, `project`, `deliver`). Needs a migration with the existing schema-version refusal limbs. No warehouse or pipeline impact. |
| itso | R-OG-24.8 (a denylist checked before every merge and commit), R-OG-24.3 (symlink and `..` refusal), the minimal environment for the claude child (R-OG-32.4), and UTF-8 control-character rendering as `?` (R-OG-30.3). ITSO verdict is re-issued at the new pair of blobs and **withheld is recorded as a reservation, not a block** in `dev`. |
| developer | Feasible as sequenced in §3. Extend `run_steps`, `execute_step`, `delivery.py`, `state.py`, `web/server.py` and `views_json.py`. Do not rewrite. |
| tester | Acceptance checks per section (§5), the two R-OG-23.8 plants, and the census of the launch page (R-OG-31.5). |
| documentalist | `docs/tasks/orchestrator-gui-v2.7.0.md`, `docs/releases/v2.7.0.md`, CHANGELOG, README and `docs/team-workflow.md` (twelve roles), and end-of-run authority documentation with re-pin. |
| ux_analyst / ui_designer | **Impact: yes** (launch page and run page). This replaces the `product_designer` consultation in the planning prompt (`orchestration/backends.py:172`). Both profiles already exist and are not rewritten. The analyst goes first (I1), then the designer. |

## 1. Lessons from earlier reviews

Each class names the rule and the check that prevents it from the first increment.

1. **Carrier figures drift from the tree** (test counts, "Ran N", skips, census rows, line numbers).
   - Rule: no number is typed into a note or release document; each is regenerated by a row. Cite by heading, never by line.
   - Check: a carrier-figure test re-measures every stated figure. The gate figure is taken from the final full run, never borrowed from an earlier one.
2. **Checks that cannot redden** (vacuous assertions, subset assertions, plants shipped as deleted files).
   - Rule: every new acceptance row ships with a plant that fails it when the fix is reverted. The two R-OG-23.8 plants, the three R-OG-24.7 plants and the two R-OG-26.5 plants are real tests.
   - Check: the tester reverts each fix in a copy and the row turns red.
3. **Flaky full-suite discovery** (unjoined threads locking the store, shared temporary state, leftover sidecars).
   - Rule: each shard and each parallel task has its own temp dir, store and port 0. Every thread is joined. A refusal path creates no byte.
   - Check: the full suite is green repeatedly, sharded and serial, at one SHA. The temp tree is empty afterwards.
4. **Catalogue and list UI state errors** (R-OG-20.5, R-A-62).
   - Rule: "Apply to all" reloads every changed step's list and retargets its Refresh. A failed read never overwrites a measured catalogue and never disables the form. A child that never answered is not reported with the empty-answer sentence.
   - Check: stub-service tests per limb (R-OG-31.2, 31.3), including the incapable-client limb.
5. **A form field that never reaches the service** (R-OG-21.1 Branch).
   - Rule: every new field (project, max-parallel, deliver) is posted, validated and recorded.
   - Check: a launch test asserts each field in the spawned argv and in the recorded run.
6. **Executable tables and carriers that disagree** (R-OG-12.8, role counts, role labels).
   - Rule: the role list is derived from `agents/*.md` in one place (`web/server.py:2140`, `views_json.py:184`); twelve is asserted, never typed twice.
   - Check: a census test reads the directory and every surface.
7. **Blob pin and verdict binding.**
   - Rule: re-measure at the new blob, the pin commit is separate from the write, and the ITSO verdict is re-issued at the pair of blobs. No earlier verdict carries over.
   - Check: the pin test reads both `spec/orchestrator_gui*.md` files and reddens when either moves.
8. **Absolute or local paths in diagnostics and false "nothing accumulates" claims.**
   - Rule: relative paths in messages. Worktree cleanup is claimed only after measuring it.
   - Check: a leftover-worktree test (merged worktrees are gone, failed ones remain).
9. **Refusal paths that leave side effects.**
   - Rule: a refused `--project` creates no run and no branch. A conflict abort leaves the branch clean.
   - Check: the git state of the scratch repository is byte-compared after each refusal.
10. **Notes that state what the tree denies.**
    - Rule: the documentalist re-reads each claim against the tree. A claim that cannot be reproduced is removed.

## 2. Scope and decisions

Decisions, with the prudent reversible option, each recorded in the decisions file:

| Id | Decision | Reason / question for the operator |
|---|---|---|
| D-1 | The plan's task declaration is a fenced block `acp-tasks` (JSON: `id`, `depends_on`, `files`) in the plan file, parsed by the console. | Machine-readable and a cycle or a task without files is refused naming the task. Question: confirm the format. |
| D-2 | Overlapping owned files are serialized in plan order. A glob counts as overlapping when its prefix overlaps. | Conservative. |
| D-3 | `--jobs` goes on a new `python -m orchestration test` subcommand wrapping `unittest`, sharded by module. | No test command exists today, only `unittest discover`. Question: is this the command meant? |
| D-4 | R-OG-32 is already delivered (commit 8151689, `tests/test_orchestration_claude.py`). I2-style work here is verification and gap-fill only. | "Fix and extend, do not rewrite". |
| D-5 | While R-OG-31 and R-OG-29 are not yet built, the first v2.7.0 delivery is by terminal `resume`, as `notes.md` says. | Reversible. |
| D-6 | ITSO or tester verdicts that are withheld are recorded as reservations with owner and reopen condition. | `dev` rule 10. |

Out of scope: any new provider. Nothing is written into a target project except its own work (R-OG-24.8).

## 3. Increments, order and ownership

Task identifiers below are the plan's own, using the format of D-1. Writers have disjoint files. The ownership column is the contract.

| Id | Depends on | Owner | Files owned | Content |
|---|---|---|---|---|
| **I0** | none | spec_specialist, then developer | `spec/orchestrator_gui*.md` (only if the pinned findings need it), `old_spec/acpgen_and_monitor.spec`, `orchestration/pins.py`, `tests/test_spec_blob_pin.py`, `AGENTS.md` "Language" and "Specification custodianship", `README.md` | R-OG-25. `AUTHORITY_PATH` names `spec/orchestrator_gui.md`; pins cover the pair; the `Version` row becomes `Component version` in `old_spec/`. R-OG-30.2 and 30.5: the S1 item withdrawing the R-A-24 fold, and the UTF-8 standard in `AGENTS.md`. Version row `v2.7.0`. Re-pin and re-run the spec gate in a separate commit. |
| **I1** | none | ux_analyst, then ui_designer, with developer for the role wiring | `agents/product_designer.md` (delete), `AGENTS.md` role table, `docs/team-workflow.md`, `README.md`, `orchestration/backends.py` prompt, `orchestration/web/views_json.py` and `server.py` role lists, `agents/team_lead.md`, `docs/design/flows/*`, `build/previews/*`, and the design note | R-OG-33. Twelve roles everywhere, with `UX` and `UI` gate labels. Planning prompt names both roles in order. Flow analyses for "launch a run" and "follow a run and act on it" with current and proposed counts. The specimen, redline sheet and copy deck at 320, 768, 1024, 1440 and 2560 px. Theme candidates: 3 in `dev` (R-OG-33.5). A coverage-table test (R-OG-33.3). The two profile files are not rewritten. |
| **I2** | I0 | developer | `orchestration/transcripts.py`, `orchestration/__main__.py` output helpers, `orchestration/web/server.py` response headers, a static-scan test | R-OG-30: explicit `encoding` everywhere, `charset=utf-8`, no fold function, control, format and bidi characters shown as `?`, widths per code point. |
| **I3** | none | developer | `orchestration/web/` page JS and `views_json.py` time handling | R-OG-27: one formatter in the browser's zone, UTC stored, unparseable value shown as stored, durations from UTC. |
| **I4** | none | developer | `orchestration/transcripts.py` renderer | R-OG-28: no placeholder line, one line per tool call that follows its status, "not finished", repeat counts, a closing line counting technical records. Raw view unchanged. |
| **I5** | I0 | developer | `orchestration/state.py`, `__main__.py`, `delivery.py`, new `orchestration/parallel.py` | R-OG-23 engine: task declaration parser, waves, a worker pool capped at `--max-parallel` (default 20), per-task worktree and sub-branch, serialized `--no-ff` merge, Project Lead on conflict, failed and blocked states, resume of the unmerged only, heartbeat prefixed with the task id. R-OG-26.1: each developer runs its task's checks in its worktree. R-OG-26.3 parallel tester and ITSO reviews, and a full-suite gate after the last merge. |
| **I6** | I5 | developer | `orchestration/projects.py` (new), `delivery.py`, `state.py`, `__main__.py` | R-OG-24: `--project PATH`, `projects add/list/remove`, the allow-list, symlink and `..` refusal, the console store under `.acp-orchestrator/projects/<id>/`, profile overrides, the `VERSION` file, task note, plan and release note written in the target, and the R-OG-24.8 denylist checked before every merge and commit. R-OG-25.1: delivery reads the version from `spec/orchestrator_gui.md`, and the mirror must match. |
| **I7** | I5 | developer | the `test` subcommand and its runner | R-OG-26.2: `--jobs N` (default CPUs capped at 8), module shards with their own temp dir, store and port 0, merged report, a crashed or missing shard fails the run. |
| **I8** | I1, I5, I6 | developer | `orchestration/web/server.py`, `views_json.py`, assets | R-OG-31 launch page: typed request enabled, models read on load, single default entry, "Apply to all" reloads lists. R-OG-29 "Deliver at the end" (checked, drops `--no-deliver`, with the project name beside it). R-OG-23.2 and 24.1 fields in the collapsed section. R-OG-23.7, 26.4 and 24.4 run-page rows: tasks, durations, role sources, with no inert control and no horizontal scroll from 320 px. R-OG-31.5 census. |
| **I9** | none | developer | `orchestration/agents.py`, `tests/test_orchestration_claude.py` | R-OG-32: verify and extend what 8151689 delivered. Offered when the CLI is at `~/.local/bin`, interface recorded, models from its own catalogue (for example `claude-haiku-5-5`), vanished model fails naming it, stdin closed with a minimal environment. |
| **I10** | all | documentalist, tester, itso | `docs/tasks/orchestrator-gui-v2.7.0.md`, `docs/releases/v2.7.0.md`, `CHANGELOG.md`, `docs/README.md`, end-of-run authority text | Notes, release document, changelog under `[Unreleased]`, end-of-run authority documentation and the final re-pin. |

Order: I0, I1 and I9 start together. I2, I3 and I4 follow I0 and run as independent small tasks. I5 then I6 and I7, then I8, then I10. The launch page is built only after the ui_designer's specimen exists (R-OG-33.4).

## 4. Interfaces and state (architect and dba notes)

- `tasks` table: `run_id`, `task`, `status` (`queued`, `running`, `done`, `merged`, `failed`, `blocked`), `worktree`, `branch`, `agent`, `checks_seconds`. Added by migration. The existing schema-version refusal limbs are kept.
- `runs` gains `max_parallel`, `project`, `deliver`. Shard timings go in a `shards` table.
- Worktree path is `.acp-orchestrator/worktrees/<run>/<task>`, sub-branch `task/<id>/<task>`. Both are inside the console store for target projects (R-OG-24.2).
- One merge lock. The merge denylist (`AGENTS.md`, `agents/`, `CLAUDE.md`, `.claude/`, `.acp-orchestrator/`, `orchestration/`, `.github/workflows/`, hooks, scripts) is checked on the diff of each sub-branch and of each delivery commit.
- Project Lead conflict hand-off reuses the existing agent backend. The resolution and files are appended to the run's decisions file.
- Pages: a single `formatTime(iso)` and a `formatDuration(a,b)` in the shared asset; server-rendered values are UTC strings with a `data-utc` attribute.

## 5. Acceptance checks (all offline: stub backends, scratch repositories)

- **R-OG-23:**
  - Three independent tasks start together.
  - A chained task starts after its dependency's merge.
  - Two tasks owning the same file run one after the other.
  - A cycle or a task without files is refused naming the task.
  - Thirty tasks never exceed `N`.
  - `0`, `-3` and `abc` are refused, and `1` is sequential.
  - A conflict reaches the Project Lead stub, and a refusal leaves the branch clean.
  - One failed task blocks only its dependents.
  - A resume runs only the unmerged tasks; merged worktrees are gone and failed ones remain.
  - Plants: raising concurrency above `N`, and merging two tasks together. Both redden the suite.
- **R-OG-24:**
  - A scratch repository is accepted. A plain folder, a dirty repository, one without `origin`, an unlisted path, a symlink out, and `..` are each refused with one line and no leftovers.
  - A resume from another folder acts on the project.
  - Delivery reads `VERSION`, and `latest` or a missing file stops before the merge.
  - The three notes land in the target and the console checkout is byte-identical.
  - Plants: a console write into the target, an unlisted path accepted, and a developer stub writing `AGENTS.md`, `agents/x.md` or `.github/workflows/acp.yml` (the task fails naming the path).
- **R-OG-25:** the version is the first row of `spec/orchestrator_gui.md`. A mirror mismatch or a table without a `vX.Y.Z` row stops delivery naming both files. The pin test reddens when either file moves. A search finds no `Version` row in `old_spec/`.
- **R-OG-26:**
  - Two tasks' checks run at the same time, and a failing check means the task is not merged.
  - `--jobs`: the union of shards equals the serial set with no test twice, `--jobs 1` is the serial report, and a crashed shard reddens the run.
  - Tester and ITSO reviews of one commit run at once.
  - The full suite runs once after the last merge.
  - The page shows a duration per task and per shard.
  - Plants: a dropped shard and two shards sharing a store.
- **R-OG-27:**
  - With the `Europe/Zurich` zone, `2026-12-09T14:14:28+00:00` shows as `15:14:28 +01:00`.
  - With `UTC`, it shows as `14:14:28 +00:00`.
  - No `Invalid Date` appears.
  - Two pages agree on the same instant.
  - A duration is the same under two zones across a DST change.
- **R-OG-28:** the placeholder sentence is absent. A plan update shows its items. The closing line count is exact, and the raw view lists all records. A call with three updates gives one line. A never-completed call reads "not finished". Five identical lines read "x5".
- **R-OG-29:** the argv has no `--no-deliver` by default and has it when unchecked. The confirmation text names each case. A declined confirmation records no spawn. A missing verdict in `prod` does not deliver. A rejected push leaves the default branch unchanged. The project name is shown next to the box.
- **R-OG-30:** under a `cp1252` stream and a `C` locale, accents, a ligature, a non-Latin word and an emoji print as the same UTF-8 bytes. A static scan finds no text `open()` without `encoding` and no response without the charset; a planted one reddens. Escape, RLO and ZWJ show as `?`. `é` composed and decomposed both measure one column. No fold function remains.
- **R-OG-31:** a typed request launches. Every offered agent's catalogue is read on load. A three-model catalogue lists three; an unreadable one shows the single default entry plus a reason and a working Refresh. "Apply to all" changes five steps and reloads their lists. A launch with defaults succeeds. The launch control is disabled only while neither a spec file nor a request is given, with the reason in text. The census lists every control with success, refusal and disabled reason.
- **R-OG-32:** with a stub `claude` the kind is offered and runs. Without one it is "Not installed", and a run naming it is refused. Both interfaces are covered. A three-model catalogue fills the combo. A vanished model fails naming it. The child has stdin closed and no token in its environment, a stop interrupts it, and its transcript is masked.
- **R-OG-33:** `agents/` carries `ux_analyst.md` and `ui_designer.md` and no `product_designer.md`. A search finds no `product_designer` outside history under `docs/`. The Profiles page lists twelve roles and the launch window offers each. The planning prompt names both roles in order. The coverage-table test reddens on an empty cell. `docs/design/flows/` holds both analyses and `build/previews/` holds the specimen at the five sizes. `build/previews/themes/` holds 3 themes.
- **Whole run:** the spec gate is re-run at the new pair of blobs; the full suite is green at one SHA, both sharded and serial; the temp tree is empty afterwards.

## 6. Documentation

- Task note `docs/tasks/orchestrator-gui-v2.7.0.md`: one writer, reviewed by the documentalist, with a pin table (`git rev-parse HEAD`, sha256 and line count of each pinned file, whether the blob changed).
- `docs/releases/v2.7.0.md`, with Mermaid diagrams for the wave scheduler and the merge flow.
- `CHANGELOG.md` entries under `[Unreleased]` (Added, Changed, Removed for `product_designer` and the ASCII fold). Cite `spec/orchestrator_gui.md` §23 to §33.
- Updates to `README.md`, `AGENTS.md`, `docs/team-workflow.md` and `docs/README.md`.

## 7. Open items and reservations

- **RS-P1:** specialists not dispatched in plan mode (see §0).
- **RS-P2:** the ITSO verdict will be withheld at the new blobs. Not a block in `dev`. Owner: ITSO. Reopen: when the pair is re-reviewed.
- Confirm D-1 and D-3 in the decisions file. If the operator writes an answer there, it is binding.
