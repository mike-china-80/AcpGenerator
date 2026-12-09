# As built - the operator-facing surfaces, recorded after they landed

as-built: index

**As-built record, not design intent.** Seven of these nine pages describe what
the build at `0794e92` actually prints, byte for byte, and each one quotes a
captured file of `docs/design/demo/expected/` or a frozen line of the task note
that owns the surface. The eighth, `agent-monitoring.md`, records the tkinter
monitoring surface that shipped before it: its evidence is an in-process capture,
it quotes no demo file, and `T1c` registers it. The ninth, `launch-surface.md`,
records the launch surface and the eleven-option theme picker of v2.5.0 the same
way - a measurement table of commands that were run, no fence at all, and no
rendered claim anywhere in it. The intent pages of
`docs/design/` (the six `surface:` pages, the component inventory, the
interaction guidelines and the AA checklist) are `T10a`'s and are **not** edited
here; where one of them is now factually stale, the review record
`docs/design/review.md` carries the finding and its disposition instead.

Derived from: ### 5.2 CLI presentation contract (v2.3 — normative)

## 1. The nine pages

| As-built page | `as-built:` marker | Surface it records | Captured by |
| --- | --- | --- | --- |
| `index.md` | `index` | this index; states no surface of its own | n/a |
| `agent-monitoring.md` | `agent-monitoring` | `python -m orchestration agent-monitoring`, the local tkinter monitoring window | an in-process capture, M14 to M17 of `../agent-monitoring.md` §4 |
| `launch-surface.md` | `launch-surface` | `GET /launch` of the orchestrator console, and the eleven-option theme picker every page carries | a measurement table of commands run in this worktree, §1 and §2 of the page |
| `select-prompt.md` | `select-prompt` | `acpgen select --interactive` | `expected/01`, `02`, `03`, `04` |
| `generate-summary.md` | `generate-summary` | `acpgen generate --target all` | `expected/05`, `06` |
| `generate-refusals.md` | `generate-refusals` | the two `T4` refusals, and the missing-model precondition | `expected/07`-`11` |
| `gui-root.md` | `gui-root` | `GET /` of `acpgen gui` | `expected/15` |
| `gui-about.md` | `gui-about` | `GET /about` of `acpgen gui` | `expected/16` |
| `transcript-renderer.md` | `transcript-renderer` | the renderer at its four surfaces | `expected/12`-`14` |

One further subject of the same wave, the hub and link uniqueness ruling of
`T8` (`docs/tasks/hub-key-uniqueness.md`), has **no** as-built page and does
not get one: `T8` changed rule text and added a note and a test, and added no
console line, widget or page. `review.md` §1 records that judgement with
`git show --stat --oneline 0794e92` as its evidence.

## 2. The marker convention

`surface:` is reserved for the six intent pages: `tests/test_design_checklist.py`
counts exactly six of those markers, so a seventh would redden it. A page that
records as-built state therefore carries `as-built: <name>` instead, alone on
its line, one per page. `tests/test_design_asbuilt.py` asserts the nine markers,
the nine page names, and the absence of a `surface:` marker anywhere under
`docs/design/as-built/`. The table in §1 is read the same way (`RV-2`):
`IndexRowTests` compares its nine rows and the marker each row states with
`AS_BUILT_PAGES`, both directions, so deleting a row stops introducing a page in
silence.

## 3. Why a fence line is not designed here

Every non-blank line inside a `text` fence of these pages is byte-identical
to a line of one of two declared sources:

- a file of `docs/design/demo/expected/`, itself guarded by the demo's recursive
  diff, so a rendered string that drifts reddens the demo first and these pages
  second; or
- a frozen line of the task note that owns the surface: `docs/tasks/select-interactive.md`
  (`T6`), `docs/tasks/generate-target-all.md` (`T7`),
  `docs/tasks/sql-golden-defects.md` (`T4`), `docs/tasks/L7.md` (`T5`) and
  `docs/tasks/transcript-renderer.md` (`T2`, whose §4 format table these pages
  read rather than restate).

`tests/test_design_asbuilt.py` asserts that trace, with a planted control that
must redden when one fence character changes. A wireframe that nobody can
re-derive is not evidence, and a fence that the code cannot reproduce is a
second source of truth, which condition `C13` forbids.

`agent-monitoring.md` carries **no** fence at all: its evidence is a capture of
the built window, printed as a measurement table, not a quoted line of a console
or of a served document. `launch-surface.md` carries no fence either, and for the
second of the two reasons: its subject is the served `/launch` document and the
theme picker of v2.5.0, whose bytes the two declared sources do not carry - the
demo's captured tree stops at the v2.3 surfaces and the task note that owns the
increment is not one of the five notes a fence may quote. Its evidence is
therefore the commands themselves, run in this worktree, with the output each one
printed. A page with no fence is inside the rule rather than outside it.

## 4. The demo

    .venv/Scripts/python.exe docs/design/demo/demo.py          # exit 0, empty diff

The demo replays only synthetic input - an inline `acp_model.yaml` and an inline
`metadata/CDC_VIEW.json` - in a temporary directory, and touches no `conn.yaml`,
no database, no socket and no child process. Its run, exit code, diff and width
report are quoted in `review.md` §2.

## 5. What these pages do not claim

- **No WCAG conformance.** No page here states a conformance result, and none
  may: contrast, non-text contrast, 200 percent text, 320 px reflow,
  screen-reader traversal and browser-side rebinding stay denied by
  `BLK-WEB-RENDER`, whose owner is the `product_designer` and whose reopen
  condition has no date. The six blocked subjects are recorded on the checklist
  page of `T10a`, not restated here.
- **No real terminal.** The prompt was driven through the handle-level `isatty`
  seam and a typing stdin, so `BLK-TTY-INTERACTIVE` / `NT-TTY-SELECT` stand: the
  code path is proven, a driven real terminal is not.
- **No rendered browser.** The two pages are recorded as the bytes the routes
  serve. What a browser paints from them is not observable in process.
- **No judgement of taste.** Alignment, spacing, tone and visual balance are the
  reviewer's judgement, stated in `review.md` and not asserted by any test.
