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
