# S0-spec — spec and pins (v2.9.8)

Owner: Spec Specialist (implemented by the primary thread). Depends on nothing.
Run 276aac106298, phase dev. Branch `task/276aac106298/S0-spec`, worktree
`.acp-orchestrator/projects/2bc2b95565632db4/worktrees/276aac106298/S0-spec`.

Owned files: `spec/orchestrator_gui.md`, `spec/orchestrator_gui.fr.md`,
`orchestration/pins.py`, `docs/tasks/S0-spec-v2.9.8.md`. No other file was
modified.

## What changed

One spec write on EN + FR mirror in the same landing, then the pin in its own
commit.

- `spec/orchestrator_gui.md` (EN) and `spec/orchestrator_gui.fr.md` (FR):
  - Version table first row `v2.9.8` dated 2026-12-27 (the real landing date of
    this write) on both files; the rows match (R-OG-25).
  - New §85 (R-OG-85.1-85.10, whole-run time-based playback on the 3D view, the
    2D map and the list; serial vs parallel told apart by word+shape+colour with
    a join bar, always-visible legend, six-width screenshot set). Amends
    R-OG-69.2, 69.3, 69.5, 69.7, 69.8.
  - New §86 (R-OG-86.1-86.13, server-side transcript pagination: attempts latest
    first, pages of 50 JSONL records, opt-in paged JSON shape with the whole-text
    shape kept for the MCP mirror, cut after read-time redaction, offset-delta
    live follow, per-message anchors resolved server-side, show-all direct ≤200 /
    dialog above / `disabled` with reason above the §86 cap of 2000 messages).
    Amends R-OG-5.3, 5.4, 8.3, 19.2, 19.3 and 77.5.
  - New §87 (R-OG-87.1-87.8, project named on every page: served `project` field,
    Runs list label, run-page `Project:` line with three honest cases, registry-fed
    selector, refusals at registration and branch creation, one active run per
    project with different projects concurrent). Amends R-OG-24.1 to 24.4, adds
    R-OG-24.9 and R-OG-71.3.
  - §83 amended: R-OG-83.1 replaced (delivery-only Windows git child environment:
    USERPROFILE/TEMP/TMP always, LOCALAPPDATA/APPDATA/ProgramData only when the
    one-by-one measurement proves GCM needs them, `bridge.LAUNCH_ENV_KEYS`
    untouched, allowlist closed, never a token/GIT_ASKPASS/shell string);
    R-OG-83.2/83.3 amended (exact state word `completed, delivery failed` via the
    single `views.run_state` decision point, masked message masked at write AND at
    read, waiting commit persisted as `runs.delivery_waiting_commit`, exact retry
    command `python -m orchestration deliver --release` with `Run from: <path>`,
    ripple rule for every state-word consumer); R-OG-83.4 amendment note (D4);
    R-OG-83.6 added (the red-on-v2.9.7 test, planted-Windows-env assertion as the
    designated red carrier, ruling R5); R-OG-83.7/83.8/83.9 added (triangle chip +
    exact-match `data-status` selector; run-page `.attention` detail block vs
    ≤200-char list excerpt; same-landing update of all state-word comparisons).
  - All 34 ui_designer finding IDs are pinned: 83.6-83.9, 85.1-85.10, 86.1-86.13,
    87.1-87.8 (team_lead Q3 pin-ALL). The EN and FR files carry the identical
    `R-OG-x.y` identifier set (420 ids each, verified by
    `tests.test_carrier_figures.WorkingSpecFigureTests`).
- `orchestration/pins.py`: re-pinned to the new blobs in its own commit on top of
  the spec write (PINS + PINNED_COMMIT).

## Blob-pin record

| File | Before sha256 | Before lines | After sha256 | After lines |
|---|---|---|---|---|
| `spec/orchestrator_gui.md` | `3b1e57a0…0d09d9` | 2602 | `ac98b964…59cd8e` | 2854 |
| `spec/orchestrator_gui.fr.md` | `63ba5741…4aff2` | 2680 | `2af6f54b…e45ebb3` | 2959 |

- Before HEAD: `38b2b2c1fce51b47196f63cd98b1386890f75af0`.
- Spec write commit: `7161df65ed41f3beccaafef0800c2d7775b5018d` (the committed
  blobs were re-measured with `git show <rev>:<path> | sha256sum` and match the
  on-disk measurements exactly).
- Pin commit: `75c922cb1baa5469cfca843b698633488725453b` (on top of the spec
  write; PINNED_COMMIT = `7161df65…`).
- Blob differs from previous pin: yes, both files. The specification gate is
  re-run at the new blobs below; the ITSO verdict must be re-issued at the new
  blob before the next landing (owned by a later step, not by this task).

## Verification

Host: WSL2 (Linux 6.18.33.2-microsoft-standard-WSL2 x86_64). Interpreter:
`/home/mike/venvs/AcpGenrator/bin/python3` (Python 3.14.4). All runs at the pin
commit `75c922c` unless stated.

- Specification gate (the task's acceptance check):
  `python3 -m unittest tests.test_spec_blob_pin tests.test_spec_authority`
  — 35 tests, OK. Before the pin commit the same run showed exactly 2 failures
  (the expected pin mismatch on both files of the pair); after the pin commit all
  35 pass.
- Related modules that read the spec pair:
  `tests.test_carrier_figures tests.test_spec_truthup
  tests.test_web_hygiene.ClauseCitationTests` — 96 tests, OK (identifier-set
  equality EN/FR, clause count, citation closure all hold).
- `tests.test_orchestration_delivery tests.test_release_docs
  tests.test_orchestration_phase_migration` — 66 tests, 4 failures, all
  analysed:
  - 3 are the version-literal pattern, expected at a spec write and identical to
    the v2.9.7 landing (at the v2.9.7 spec write commit `d582746` the same
    literals still read `v2.9.6` and were red until commit `4b35d34` moved them):
    `test_the_version_row_pattern_is_frozen_and_matches_the_first_row`
    (`RELEASE_TOKEN = "v2.9.7"` in `tests/test_orchestration_delivery.py`, owned
    by T1-delivery-env), `test_the_release_version_did_not_move`
    (`tests/test_release_docs.py`, T7-docs-release), and
    `test_the_release_authority_still_reads_v230`
    (`tests/test_orchestration_phase_migration.py`, no task owns this file — the
    console should assign the literal move to `v2.9.8` before integration).
  - 1 is pre-existing and independent of this change:
    `test_a_stub_git_that_refuses_the_push_raises_a_coded_error` fails because
    this worktree's path contains `worktrees`, tripping the test's
    `assertNotIn("worktree", log)`; it passes at the baseline commit
    `38b2b2c` in a clean-path worktree (`/tmp/baseline-check`, removed after the
    check) and my commits touch no file it reads (`git diff --stat 38b2b2c HEAD`
    shows only the three owned files).
- The full suite was not run to completion in this sandbox (it exceeds the
  command time budget); the plan reserves the full-suite run (Windows and WSL) for
  the final commit of the whole run, not for S0-spec.

## Decisions recorded by this write

- R4 (show-all behaviour above the D7 threshold): §86.11 pins a direct load at
  ≤200 messages, the `#confirm` dialog above 200 (Cancel first and focused,
  naming the attempt and the count), and the show-all control `disabled` with the
  reason in text above the cap of 2000 messages, so "the browser never receives a
  whole big transcript" holds. The cap value 2000 and the dialog wording are
  owned by §86 as the plan intended; the console should record the R4 decision in
  `docs/tasks/run-276aac106298-decisions.md` (not owned by this task).
- UR-1 (wave-3 ui_designer content recorded by ID only): the merged §85/§86/§87
  clause sets demonstrate the content described by the plan's item 2/3/4 and the
  T3-T6 task texts at this commit; every ui_designer finding ID is either pinned
  as a clause or covered by an amendment note.

## Known limitations and out-of-scope findings

- The specification gate verdict and the ITSO verdict at the new blobs are owned
  by later steps (plan-review of the next run, VERIFY-full-suite), not by this
  task.
- The version-literal tests listed above go red at this commit exactly as they
  did at the v2.9.7 spec write; the literals are moved to `v2.9.8` by the
  implementation wave before integration (T1 owns
  `tests/test_orchestration_delivery.py`).
- Out-of-scope finding for the console: the v2.9.7 version-table row is dated
  2026-12-28 while v2.9.7 actually landed on main on 2026-12-27 (merge commit
  `e05433b`). The v2.9.8 row uses the real landing date 2026-12-27, so the two
  rows are not date-monotonic. The v2.9.7 row was left untouched (minimal diff);
  the console may correct it in a separate decision.
