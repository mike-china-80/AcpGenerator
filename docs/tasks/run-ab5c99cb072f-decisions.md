# Decisions of run ab5c99cb072f (release v2.7.0)

Written by the implement step (phase `dev`, nothing blocks). Each entry gives the
choice, the reason and the question for the operator. Open findings are recorded as
reservations with an owner and a reopen condition. Answers the operator writes here
are binding.

## Branch

- **D-B1 Branch.** The request names `task/orchestrator-gui-v2.7.0`. The worktree of
  this step is on `task/v2.7.0`, whose history already contains that branch's head
  (`0696718`, `e0848c1`). The work is committed on `task/v2.7.0`.
  Reason: it is the branch this worktree holds; no branch is created or moved.
  Question: keep `task/v2.7.0` as the implementation branch, or rename it?

## Authority (R-OG-25, plan increment I0)

- **D-A1 Release authority.** The release version is the first row of the version
  table of `spec/orchestrator_gui.md`, mirrored by `spec/orchestrator_gui.fr.md`.
  `delivery.check_authority_mirror` stops the delivery before any merge when the two
  disagree or a file has no `vX.Y.Z` first row, and names both files.
  Reason: R-OG-25.1 and the request.
- **D-A2 Pin of the pair.** `orchestration/pins.py` pins each file of the pair
  (`PINS`, sha256 and line count). The pin moves in its own commit, after the write.
- **D-A3 The old authority keeps its text, not its pin.** `old_spec/acpgen_and_monitor.spec`
  is no longer the version authority and its blob is no longer pinned (plan A5).
  Its text is still read for the masked key set of `R-A-03` and for the security
  heading set. Reason: the redaction set is derived from it, and removing those
  checks would drop the security coverage. Question: confirm that the security
  clause set stays read as text from the old file, pending the ITSO review.
- **D-A4 S1 items.** `S1-57` (version authority and pin move) and `S1-58` (UTF-8
  standard, ASCII fold withdrawn) are written in the old authority. The v2.7.0 rows
  of both spec files name them (a spec write, so the pair is re-pinned).

## Reservations

- **RS-A1 Header row of the old authority.** R-OG-25.3 says the old file "declares a
  Component version row like every other formal spec". The old header carried a
  `Version` row, which is removed. No `Component version` header row replaces it,
  because the component-version reader expects exactly one row per Part (A and B)
  and its agreement test would otherwise change meaning. Owner: spec_specialist.
  Reopen: the next spec write under `old_spec/`, or the operator's answer to this
  question: add the header row and widen the component-version reader to three rows?
- **RS-A2 ITSO verdict and spec gate at the new pair.** The spec gate and the ITSO
  verdict are owed at the new blobs of the pair. The implement step cannot issue
  either; the spec gate is the test suite's authority tests, and they are green
  only after the re-pin. Owner: ITSO and spec_specialist. Reopen: the pair is
  re-reviewed. It blocks nothing in `dev`.
- **RS-A3 Part B component version.** Part B's cell reads "derived from the release
  version, §20 V1". The release moved to v2.7.0 while the `acpgen` component kept
  2.6.0. Owner: Project Lead. Reopen: the next release that changes `acpgen`.

## Parallel implementation (R-OG-23)

- **D-C1: sub-branch namespace `task/<run-id>/<task>`.** Choice: the run id, not the task branch name. Reason: git cannot hold both `task/v2.7.0` and `task/v2.7.0/<task>` (ref hierarchy conflict), so the spec's `task/<id>/<task>` cannot be created under the task branch `task/v2.7.0`. Question for the operator: accept the run-id namespace, or name another prefix? Reopen if a different prefix is ordered.
- **D-C2: task status writes from the coordinating thread only.** Choice: workers run developer turns; every store write goes through an observer called in the coordinator. Reason: an SQLite connection belongs to the thread that opened it.
- **D-C3: merge order is completion order.** Choice: each task merges with `--no-ff` as it completes, one merge at a time. Reason: R-OG-23.4 requires one merge at a time, not plan order. Consequence: which task of two conflicting tasks hits the conflict varies between runs; the decision text names the conflicting task.
- **D-C4: the step result names every failed task with its reason**, and lists blocked tasks separately (R-OG-23.5).
- **D-C5: wave computation.** The engine derives waves from the declared `files` and `depends_on`; the plan's hand-written waves table (reservation RS-P2) is not read. Reopen if the plan's table is ordered to be authoritative.

## Open at this point (reservations, dev phase)

- **RS-C1: increments not delivered in this run.** Not yet implemented: I6 projects (R-OG-24), I7 `test --jobs N` (R-OG-26.2), I8 launch page (R-OG-29, R-OG-31, R-OG-23.2 field, run page rows), I9 claude agent verification (R-OG-32), I1a design deliverables (R-OG-33; `docs/design/flows/`, `build/previews/`), I10 task note, release note, CHANGELOG entries, pin of the final spec. Owner: Project Lead. Reopen condition: the next implement step on this branch.
- **RS-C2: the ITSO verdict is withheld** and the spec gate is not re-run by a spec_specialist (RS-A2 from earlier). Owner: ITSO and spec_specialist. Reopen condition: any landing on the pair.
- **D-C6: the three v2.7.0 modules are named in the legacy list.** `textsafe.py`, `parallel.py` and `implementation.py` join `old_spec/acpgen_and_monitor.spec` §4 (twenty-seven files). Not a new `S1` item: the carrier tests require the spec pair's release row to name the last `S1` item, and a pair write would void the pin. Reopen when the pair is re-pinned.
- **D-C7: `state.py` imports `parallel` inside `Store.create`.** Reason: the planted-copy test helper loads `state.py` alone and relies on a standard-library-only module.
- **RS-C3: failing tests the run leaves open (dev, recorded not blocking).** Owner: Documentalist for the first two, Developer for the third. (a) `test_design_asbuilt` cites 17 lines of web files this run changed (`server.py`, `document.py`, `app.js`); the as-built page must be re-quoted. (b) `test_carrier_figures` release-document figures read `docs/releases/v2.6.0.md`; repoint to `v2.7.0.md` with regenerated counts in I10. (c) The engine's integration tests pass; the full suite still differs from the baseline only by (a) and (b).

## Second implement pass (increments I6, I7, I8, I1a, I9, I10)

This pass follows the first one. It supersedes RS-C1 for the increments listed here.
RS-C1 still stands for what is not delivered below.

- **D-P1 Projects (R-OG-24).** Choice: the allow-list lives in `.acp-orchestrator/projects.json`
  in the console; a refused path writes no byte; a run records its project and resume uses
  the recorded path. Worktrees move to `<store>/projects/<key>/worktrees/`, never into the
  target. Reason: R-OG-24.2 and 24.8. Question for the operator: accept the `projects.json`
  file name and the `projects/<key>` layout (a hash of the resolved path)?
- **D-P2 Symbolic links (R-OG-24.3).** Choice: any path whose resolved form differs from its
  absolute form is refused, including a listed directory reached through a link on this host.
  Reason: the stricter reading is reversible. Question: accept the stricter reading?
- **D-P3 Profile source (R-OG-24.4).** Choice: a developer turn names the profile path and its
  source (`project` or `console`) in its prompt. The run does not yet record the source, and the
  page does not show it. Reservation RS-P3: owner Developer; reopen: the next run-page change.
- **D-T1 Sharded tests (R-OG-26.2).** Choice: `python -m orchestration test --jobs N`, round-robin
  shards over the sorted modules, `TMPDIR`, store and `ACP_TEST_PORT=0` per shard. Default
  `min(CPUs, 8)`. The full-suite gate of the implement step uses the same runner over the project's
  own `tests/`. Question: accept the round-robin split, or prefer a balanced split by duration?
- **D-G1 Full-suite gate (R-OG-26.3).** Choice: the gate runs once after the last merge and blocks
  only in `prod`; in `dev` a red result is recorded in the run's decisions file. Reason: this
  host carries environment failures (RS-D1), and `dev` must not block. Question: confirm that a
  red gate in `prod` fails the step.
- **D-L1 Launch fields (R-OG-29, R-OG-31.1).** Choice: the typed request is written under
  `<store>/requests/` and launched through `start <file>`; the Deliver checkbox adds `--no-deliver`
  only when unchecked; the project and developers-at-once fields are validated before any child.
  Reason: no new verb, and every value is refused by name before a spawn. Question: confirm the
  typed request should be stored under the console store, not in the project.
- **D-S1 Shared temporary state (found by sharding).** The phase-migration test gave a `Store` the
  system temporary directory as its store, so its cleanup removed that directory. It now uses its
  own directory. Recorded because the same defect would also hit a serial run.
- **D-C6 (amended).** `orchestration/projects.py` and `orchestration/testrun.py` join the legacy
  module list (twenty-nine files); the manifest and carrier constants moved with it. The legacy file
  carries no pin (D-A3), so this is not a pair write.
- **D-I1a Design deliverables.** The flow analyses are in `docs/design/flows/`. The redline and copy
  deck are in `docs/design/`. The specimens and three theme candidates are local under `build/previews/`
  (gitignored). They were written by the implement step, not by a dispatched `ux_analyst` or `ui_designer`
  (RS-P1). Question: accept the specimens as the design record, or dispatch the two roles to review them?
- **D-B2 Attribution.** The commit trailer is `Co-Authored-By: Claude Haiku 5.5 <noreply@anthropic.com>`,
  as the session's attribution rule sets it, not the `Claude <noreply@anthropic.com>` form of the step.

### Reservations (dev, nothing blocks)

- **RS-P3** per-role profile source is not recorded or shown (R-OG-24.4). Owner: Developer.
- **RS-P4** run-page durations per task and per shard (R-OG-23.7, R-OG-26.4) and the per-task
  heartbeat prefix are not built; the page lists the tasks, state, agent, worktree and limit.
  Owner: Developer. Reopen: the next run-page change.
- **RS-P5** a resume from a folder outside the console checkout is refused by the `AGENTS.md`
  guard (R-OG-24.2 "from any folder"). Owner: Project Lead. Reopen: a decision on a console root
  option.
- **RS-P6** the non-implement steps cite `AGENTS.md` relative to the worktree; a target without one
  gets the console's copy only through the developer prompt (R-OG-24.4). Owner: Developer.
- **RS-P7** the Deliver confirmation does not name each case (R-OG-29). Owner: Developer.
- **RS-P8** the developers' own checks are run by the developer prompt in its worktree (R-OG-26.1);
  the console does not re-run a task's checks itself. Owner: Developer.
- **RS-P9** the model fields keep the datalist of the v2.6.0 page (R-OG-31.2); the "single default
  entry" limb is not separately tested. Owner: Developer.
- **RS-C3 (open)** the release-document figure test still reads `docs/releases/v2.6.0.md` and
  `docs/tasks/orchestrator-gui-v2.6.0.md`. The v2.7.0 carriers exist; repointing the constants and
  regenerating their figures is the Documentalist's task. Owner: Documentalist.
- **RS-D1 Full suite on this host.** The baseline at the start of this pass had 32 failures, all
  environmental (WSL file modes on `/mnt/c`, `/run/user` sockets, WAL sidecars, census figures). The
  full-suite gate therefore reports red here. In `dev` it blocks nothing (D-G1). Owner: Developer
  and ITSO. Reopen: a run on a host where the suite is green.
- **RS-C2 (unchanged).** The ITSO verdict is withheld at the pinned blobs; the spec gate is green
  (`tests/test_spec_blob_pin.py`, `tests/test_spec_authority.py`) but no spec_specialist re-issued
  it. The pin did not move in this pass (`git diff a1dd277 HEAD -- spec/` is empty).

### Measured at the commit of this pass (RS-D1 figures)

`python -m orchestration test --jobs 4` ran 1485 tests over four shards (round-robin, 16 and 15
modules). The failing names are the same 32 as the baseline of this host (RS-D1); none is new. The
serial command `--jobs 1` is covered by the synthetic runner tests, not by a full serial run in this
pass. Temporary shard directories are removed after the run (measured: none left under the system
temporary directory).
