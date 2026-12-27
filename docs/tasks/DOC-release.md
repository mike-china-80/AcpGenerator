# DOC-release — version documentation for v2.9.7 (run 54c9b6d78d59)

Run 54c9b6d78d59, release v2.9.7, phase dev. Increment DOC-release of the approved plan
(`docs/plans/run-54c9b6d78d59-plan.md`). Owner: Documentalist. Depends on `S0-spec` and
`VERIFY-full-suite` per the plan. File ownership for this task: `CHANGELOG.md`,
`docs/releases/v2.9.7.md`, `docs/tasks/DOC-release.md` — nothing else was touched, and nothing
was committed or pushed. Tree the results below were measured on: branch `task/v2.9.7`, HEAD
`dc55005db3f634985d41638bec60d2ee08bed483` plus the uncommitted W2 changes and this task's doc
edits.

## What changed and why

Implement step 3 delivered increment W2-webgl2-scene (item 4, the WebGL2 3D view, R-OG-84) and
closed OD-6 (see `docs/tasks/run-54c9b6d78d59-decisions.md`, "Implement step 3"). The version
documentation still described item 4 as deferred, so this task corrected it.

### `CHANGELOG.md`

- Added one bullet under `## [Unreleased]` → `### Added (v2.9.7, run 54c9b6d78d59)` recording the
  delivered WebGL2 3D view: plain WebGL2 from the console's own `app.js` with the SVG view as
  fallback (R-OG-84.1); no library, no remote asset, no external address, CSP unchanged, offline
  (R-OG-84.2); 2D map and list authoritative (R-OG-84.3); the R-OG-84.4 scene features (world-fixed
  diffuse + specular lighting, soft floor shadows, shaded tube arcs, depth fog, phase colour, axes
  gizmo labelled `phase`/`role`/`model`, inertial rotation, double-click focus and fly,
  front/top/side/reset presets, non-overlapping labels with leader lines, hover/focus highlight,
  used/omitted/failed distinction); touch and keyboard per R-OG-84.5. Cites
  `spec/orchestrator_gui.md` and `docs/tasks/W2-webgl2-scene.md` like the neighbouring bullets.
- Added one line under `### Fixed (v2.9.7, run 54c9b6d78d59)` recording the carrier updates the
  R-OG-84.4 camera presets applied, applied by the primary thread (OD-8, plan gap): the `/map`
  controls census `EXPECTED["/map"]` 14 → 17 with `SCRIPT_TOGGLES` extended by `view-front`,
  `view-top`, `view-side` (`tests/test_web_controls.py`), and the two stale as-built line citations
  in `docs/design/as-built/launch-surface.md` moved to the preset buttons' new lines in
  `orchestration/web/server.py` (4455 → 4465 and 3941 → 3951).
- Honest scope note: the CHANGELOG itself carried no explicit deferral sentence for item 4 — its
  v2.9.7 sections simply omitted item 4. The false "NOT DELIVERED / deferred (OD-6)" wording lived
  in `docs/releases/v2.9.7.md`. The CHANGELOG gap is closed by the new bullet.
- Wording constraint discovered while editing: `tests/test_carrier_figures.py`
  (`AnchorCountTests`) compares the `path:line` anchor counts stated in
  `docs/tasks/run-054582fed0fe-decisions.md` (a v2.6.0-era register outside this task's ownership)
  with the anchors measured in `CHANGELOG.md`. The first wording of the Fixed bullet cited the
  as-built lines in the `server.py:NNNN` shape, which added two anchors (19 → 21) and reddened
  that row. The bullet was reworded to name the lines without the `path:line` shape, keeping the
  register's stated count true; the register itself was not edited (out of ownership). **Follow-up
  for the register's owner**: any future edit that adds `path:line` anchors to `CHANGELOG.md`
  must regenerate that register row.

### `docs/releases/v2.9.7.md`

- Section `### 4. A better 3D view (R-OG-84)` rewritten from "NOT DELIVERED in this session" to
  delivered: what the scene now is (R-OG-84.1–84.5), where the evidence lives
  (`docs/tasks/W2-webgl2-scene.md`, screenshots in `build/shots/w2/`), and the honest limits
  (SwiftShader software GL in headless Chromium on WSL; no hardware GPU, non-Chromium browsers or
  physical phones tested; synthetic CDP touch; `tools/shoot.py` default flags give no WebGL2 on
  this host, so its own captures show the SVG fallback).
- `## Verification`: added that item 4's browser checks were captured at 390, 1024 and 1440 px,
  light and dark, and read (evidence in the W2 note), and that real drag, wheel, one-finger and
  two-finger touch were tried through CDP with results recorded there. The older sentence "Real
  drag, wheel and touch through CDP were not tested" is now scoped to items 1–3, which is what the
  review-fixes session covered. Also noted that item 4's own full-suite runs on both hosts are
  recorded in the W2 note.
- `## Limitations`: removed the "Item 4 (WebGL2 3D view) is not delivered" bullet; scoped the CDP
  limitation to items 1–3; added W2's own limits (SwiftShader software-GL browser evidence;
  frame-rate-dependent inertia; an undeclared link whose only record failed shows as undeclared
  with the outcome in its description text). Every other section untouched; all links kept
  resolvable.

### `docs/tasks/DOC-release.md` (this note)

Closes the validate-step reservation "missing `docs/tasks/DOC-release.md`" — recorded in the
decisions file under "Questions to the Project Lead: validate" (reservation owner: documentalist,
close before the version branch or next landing) and under "Implement step 3" ("the missing
`docs/tasks/DOC-release.md` note is written by the DOC-release update of this step").

## Verification run by this task

Commands actually run, in this session, on the tree named above:

1. First combined run, after the CHANGELOG and release-note edits:
   `~/.venvs/acpgen/bin/python -m unittest tests.test_release_docs tests.test_carrier_figures tests.test_spec_blob_pin`
   → **Ran 96 tests — FAILED (failures=1)**:
   `AnchorCountTests.test_the_register_states_the_counts_the_documents_measure` (the CHANGELOG
   `path:line` anchor count moved 19 → 21 because of the first wording of the Fixed bullet; fixed
   by the rewording described above — no test file and no register was edited).
2. Final combined run, after the rewording:
   same command → **Ran 96 tests in 31.6 s — OK, exit 0**.
3. Per-module runs (same interpreter, same tree):
   - `~/.venvs/acpgen/bin/python -m unittest tests.test_release_docs` → **Ran 24 tests — OK**.
   - `~/.venvs/acpgen/bin/python -m unittest tests.test_carrier_figures` → **Ran 49 tests — OK**.
   - `~/.venvs/acpgen/bin/python -m unittest tests.test_spec_blob_pin` → **Ran 23 tests — OK**.
4. Final confirmation run after this note was written: same combined command as (2) → see the
   result recorded at the end of this note.

The full suite was **not** re-run by this task; the suite results for the delivered W2 changes are
the ones recorded in `docs/tasks/W2-webgl2-scene.md` (WSL 2161 tests OK, Windows 2163 tests OK, on
the carrier-fixed tree) and in `docs/tasks/VERIFY-full-suite.md` (items 1–3 state).

## Links

- W2 task note (evidence for every item-4 claim): `docs/tasks/W2-webgl2-scene.md`.
- Decisions file (OD-6 closed, OD-8, reservations W2 leaves open): `docs/tasks/run-54c9b6d78d59-decisions.md`.
- VERIFY note (full-suite results for the items 1–3 state): `docs/tasks/VERIFY-full-suite.md`.
- Plan (DOC-release increment, file ownership): `docs/plans/run-54c9b6d78d59-plan.md`.
- Governing spec clauses: `spec/orchestrator_gui.md` §84 (R-OG-84.1–84.6).

## Decisions and bypassed-findings register (per `agents/documentalist.md`)

- **OD-6** (item 4 deferred, operator question "schedule W2 as a dedicated follow-up run?"):
  **closed by implement step 3** — W2 was delivered in that step, so no follow-up run is needed;
  this task's edits supersede the deferral wording in the CHANGELOG and the release note.
  Run-state row: decisions file, "Implement step 3".
- **OD-8** (plan gap: the plan assigned W2 no ownership of `tests/test_web_controls.py` or
  `docs/design/as-built/launch-surface.md`, yet the presets move both carriers): choice taken by
  the primary thread, which applied exactly those mechanical updates itself; operator question
  (should the plan template assign carrier files to the task that moves them?) remains open.
  Run-state row: decisions file, "Implement step 3"; reflected in the CHANGELOG Fixed line.
- **Validate-step reservation "missing `docs/tasks/DOC-release.md`"** (owner: documentalist;
  reopen/close before the version branch or next landing): **closed by this note**.
- **Reservations W2 leaves open** (owner, reopen condition — decisions file, "Implement step 3"):
  browser evidence is SwiftShader software GL in headless Chromium on WSL, no hardware GPU, no
  Firefox/Safari, no physical phone, synthetic CDP touch only (owner: VERIFY-full-suite; reopen
  when such a host is available); inertia damping is per-frame, frame-rate dependent (owner:
  developer; reopen if the feel is reported wrong); an undeclared link whose only record failed
  shows as undeclared with the outcome in its description text (owner: ux_analyst; reopen if the
  operator wants failed undeclared links marked too); `tools/shoot.py` default flags yield no
  WebGL2 on this host (owner: developer; reopen when the tool gains a GL flag). All four are
  carried into `docs/releases/v2.9.7.md` "Limitations".
- No finding was bypassed by this task and no `team_lead` decision was taken by it; the register
  above agrees with the run state as recorded in the decisions file.

## Known limitations

- Documentation-only task: no code, test, spec or other doc file was modified. The truth of every
  item-4 claim rests on the cited notes (`docs/tasks/W2-webgl2-scene.md`,
  `docs/tasks/VERIFY-full-suite.md`, the decisions file), which this task read but did not
  re-verify by re-running the full suite or the browser checks.
- `build/shots/w2/` and `build/previews/v297-shots/` are gitignored; the links to them resolve on
  this host only, not from a fresh clone.
- The CHANGELOG Fixed bullet names the as-built line moves as plain numbers (4455 → 4465,
  3941 → 3951) rather than `path:line` anchors, to keep the v2.6.0 register's anchor-count row
  true; see the wording-constraint note above.
- No secrets, credentials or personal data appear in the changed files; the final diff was read
  back in full to confirm.

## Final confirmation run (after this note was written)

`~/.venvs/acpgen/bin/python -m unittest tests.test_release_docs tests.test_carrier_figures tests.test_spec_blob_pin`
→ **Ran 96 tests — OK, exit 0** (24 + 49 + 23 per module). Ran twice after the note was written:
35.1 s, then 33.5 s after a wording fix in the CHANGELOG Fixed bullet ("applied, applied" →
"required, applied"); both green.
