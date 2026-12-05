# Hands-on review of the shipped surfaces

**Review record, `T10b` of the approved plan.** This page is the reviewer's own
executed run of the five operator-facing surfaces plus the transcript renderer,
at `0794e92`, with the commands, the observed output, the viewport widths, the
self-guided usability pass and one disposition per friction point. It is not a
conformance statement and it claims no accessibility conformance.

Derived from: ## 15. Acceptance criteria

## 1. What was reviewed, and at which pin

| Item | Value | How it was measured |
| --- | --- | --- |
| Commit reviewed | `0794e929fe391c53577b5df56d1fb17097f61234` | `git rev-parse HEAD` |
| Authority blob of that commit | sha256 `7176ab295f5ee80e14349ba0385a5b586d7c6da5b5581a4c71590ce7334d8b94`, **2907** lines | `git show HEAD:spec/acpgen_and_monitor.spec \| sha256sum`, `\| wc -l` |
| Authority blob on disk during the review | sha256 `e8068dad09d1312fb50922de23d964c8bf1f22cebd9560b7f806a9d6a8468134`, **2947** lines | `sha256sum spec/acpgen_and_monitor.spec`, `wc -l` |
| Does the disk blob move what this review cites? | it is **another writer's uncommitted write**, so no citation here rests on it; every anchor is a heading of the reviewed blob | `git diff --stat spec/acpgen_and_monitor.spec` |
| Host | `Windows-11-10.0.26300-SP0`, win64, default umask `0022` | `platform.platform()` |
| Interpreter | CPython **3.14.7**, the repository venv: `.venv/Scripts/python.exe` from the repository root, `../.venv/Scripts/python.exe` from `tests/` | `.venv/Scripts/python.exe -V` |
| Working tree during the review | other writers are live on disjoint files; this record touches `docs/design/as-built/`, `docs/design/demo/`, `docs/design/review.md` and `tests/test_design_asbuilt.py` only | `git status --porcelain` |

The five surfaces and the renderer, as shipped:

| Surface | Shipped by | As-built page |
| --- | --- | --- |
| the `select` prompt | `T6` (`6f8a69c`) | `as-built/select-prompt.md` |
| the `generate` summary | `T4`+`T7` (`30482db`) | `as-built/generate-summary.md` |
| the two `generate` refusals | `T4`+`T7` (`30482db`) | `as-built/generate-refusals.md` |
| GUI `/` | `T5` (`8f7dca8`) | `as-built/gui-root.md` |
| GUI `/about` | `T5` (`8f7dca8`) | `as-built/gui-about.md` |
| the transcript renderer at four surfaces | `T2` (`9ebf554`) | `as-built/transcript-renderer.md` |

`T8` (`0794e92`) added no surface: `git show --stat --oneline 0794e92` is
`docs/tasks/hub-key-uniqueness.md` and `tests/test_acpgen_hub_uniqueness.py`
and nothing else, so no as-built page exists for it and none is invented.

## 2. The demo: the one command that reproduces every captured byte

```console
$ .venv/Scripts/python.exe docs/design/demo/demo.py
demo: captured 17 files in <temp>\acpgen-demo-out-<random>   (path elided)
demo: validate/generate refusal parity: identical
demo: four renderer surfaces at width 80: byte-identical
diff against docs/design/demo/expected: empty
widths, as the operator reads them:
  ... (one line per captured file, §3)
$ echo $?
0
```

**Exit code `0`, and the recursive diff is empty.** Kept for a hand diff:

```console
$ .venv/Scripts/python.exe docs/design/demo/demo.py --keep build/previews/design/demo
$ diff -r build/previews/design/demo docs/design/demo/expected ; echo "diff exit=$?"
diff exit=0
```

The demo writes only inside a temporary workspace and captures sys.stdin through
an in-process typing handle: no `conn.yaml`, no database, no socket, no child
process, no live session. Its input is inline in the script (`MODEL`,
`MODEL_PROMPT`, the two defective models, `SNAPSHOT`, `RECORDS`), so the run is
reproducible from the repository alone.

**The control that shows this check can fail:** one byte appended to one
expected file reddens the diff and the exit code, and restoring the byte clears
it again:

```console
$ cp docs/design/demo/expected/12-render-transcript.txt build/previews/design/12-backup.txt
$ printf 'x' >> docs/design/demo/expected/12-render-transcript.txt
$ .venv/Scripts/python.exe docs/design/demo/demo.py ; echo "exit=$?"
diff against docs/design/demo/expected: NOT EMPTY
  differs:    12-render-transcript.txt
exit=1
$ cp build/previews/design/12-backup.txt docs/design/demo/expected/12-render-transcript.txt
$ .venv/Scripts/python.exe docs/design/demo/demo.py ; echo "exit=$?"
diff against docs/design/demo/expected: empty
exit=0
```

## 3. The viewport widths: 80, 120 and 200 columns

Three methods, because a console width can be measured three ways and only the
first one is about the program.

**(a) The program is width-independent, and that is a norm, not an accident.**
Section 5.2 item 7 requires command output byte-identical at `COLUMNS=80` and
`COLUMNS=200`, and the help formatter is pinned at width 80. Measured:

```console
$ COLUMNS=80  .venv/Scripts/python.exe docs/design/demo/demo.py --keep build/previews/design/w80  --tree-only
$ COLUMNS=120 .venv/Scripts/python.exe docs/design/demo/demo.py --keep build/previews/design/w120 --tree-only
$ COLUMNS=200 .venv/Scripts/python.exe docs/design/demo/demo.py --keep build/previews/design/w200 --tree-only
$ diff -r build/previews/design/w80 build/previews/design/w120 ; echo "80 vs 120: $?"
80 vs 120: 0
$ diff -r build/previews/design/w80 build/previews/design/w200 ; echo "80 vs 200: $?"
80 vs 200: 0
```

**(b) The planted control for (a).** A formatter that reads `COLUMNS` would give
different bytes at different widths; the default `argparse` formatter does, and
the pinned `_HelpFormatter` does not:

```console
$ .venv/Scripts/python.exe build/previews/design/control_width.py
default 40 f5d210a78c62 80 a75b6d724963 200 824d93ee5605
pinned  40 a75b6d724963 80 a75b6d724963 200 a75b6d724963
```

Three distinct digests for the default formatter and one for the pinned one, so
the observation of (a) can fail and does fail for a formatter that reads the
environment. The script is twenty throwaway lines in the git-ignored
`build/previews/design/`: it builds one `ArgumentParser` with one long option
whose help text is longer than 40 columns, once with `argparse.HelpFormatter` and
once with `acpgen.cli._HelpFormatter`, sets `COLUMNS` to `40`, `80` and `200` in
turn and prints the first twelve hex digits of the `sha256` of
`parser.format_help()` - nothing else, so it is reproducible from that sentence.
The help page itself, on the shipped parser:

```console
$ for w in 40 80 200; do COLUMNS=$w .venv/Scripts/python.exe -m acpgen --help > help-$w.txt; done
$ sha256sum help-40.txt help-80.txt help-200.txt
3978e59bce5fb287efbe457b3028a3bee78358ef4bdf12344e75b97693b371d3  help-40.txt
3978e59bce5fb287efbe457b3028a3bee78358ef4bdf12344e75b97693b371d3  help-80.txt
3978e59bce5fb287efbe457b3028a3bee78358ef4bdf12344e75b97693b371d3  help-200.txt
```

**(c) What an operator actually sees at each width.** Because the bytes do not
change, the only visible difference is where the reader's terminal wraps a line
that is longer than the window. The demo prints, per captured file, the widest
line and the number of physical lines at each width:

| Captured file | Widest line | Lines at 80 | Lines at 120 | Lines at 200 |
| --- | --- | --- | --- | --- |
| `01-select-prompt.txt` | 63 | 49 | 49 | 49 |
| `02-select-filter-empty.txt` | 63 | 32 | 32 | 32 |
| `03-select-persisted.txt` | 38 | 4 | 4 | 4 |
| `04-select-refusal.err` | 66 | 1 | 1 | 1 |
| `05-generate-tree.txt` | 61 | 20 | 20 | 20 |
| `06-out-tree.txt` | 39 | 21 | 21 | 21 |
| `07`-`08` (satellite refusal, both commands) | 79 | 1 | 1 | 1 |
| `09`-`10` (PIT refusal, both commands) | 80 | 1 | 1 | 1 |
| `11-refusal-model-missing.err` | 33 | 1 | 1 | 1 |
| `12-render-transcript.txt` | 108 | 8 | 6 | 6 |
| `13-render-follow.txt` | 108 | 8 | 6 | 6 |
| `14-render-external.txt` | 108 | 8 | 6 | 6 |
| `15-gui-root.html` | 132 | 24 | 22 | 21 |
| `16-gui-about.html` | 54 | 19 | 19 | 19 |

Read of that table:

- **At 80 columns** every console line of the prompt, the `generate` table, the
  tree listing and the five refusal lines fits, so those three surfaces look
  the same at all three widths. Exactly two renderer lines wrap: the `TOOL` line
  (94 columns) and the `USAGE` line (108). Two GUI source lines wrap, and the
  browser, not this build, decides where.
- **At 120 columns** nothing wraps anywhere; the console surfaces keep their
  left-aligned blocks and the 64-column prompt grid and the 69-column generate
  grid do not grow to fill the window. That is the intent page's claim and it is
  what the bytes show.
- **At 200 columns** the reading is identical to 120: the same three tables at
  their declared widths, the same summary lines, the same two refusal lines. A
  wide terminal gains whitespace on the right and nothing else.
- **No real terminal was resized.** Every command above wrote to a pipe, and the
  surfaces do not read `COLUMNS`, so a physical window cannot change what they
  print. The evidence at each width is therefore the captured bytes plus the
  fold in this table, never a photograph of a terminal. A driven real terminal
  stays `BLK-TTY-INTERACTIVE` / `NT-TTY-SELECT` for the prompt, and the absence
  of a driver here is stated rather than papered over.

## 4. The commands run, and what they printed

Every command below ran on the host and interpreter of §1. A workspace means a
temporary directory holding one inline `acp_model.yaml` and one inline
`metadata/CDC_VIEW.json` from the demo; every other command ran from the
repository root.

| # | Command | Observed | Exit |
| --- | --- | --- | --- |
| 1 | `.venv/Scripts/python.exe docs/design/demo/demo.py` | 17 files captured, parity identical, renderer identical, empty diff | `0` |
| 2 | `acpgen select --interactive` (typing stdin `Tab`, `Down`, `Tab`, `Enter`) | four frames, then `3 object listed, 2 selected, 1 new, 1 changed.` | `0` |
| 3 | the same with `ZZ` then end of input | two empty-filter frames, then `No selection written.` and the summary line | `0` |
| 4 | `acpgen select --interactive` with a non-terminal stdin | `Error: this command needs a terminal; run it without --interactive`, zero bytes read | `1` |
| 5 | `acpgen generate --target all` | the 20-line table, `Generated 17 files in out for 1 hub, 1 link, 2 satellites.` | `0` |
| 6 | `acpgen generate` twice, same workspace | both tables and both `out/manifest.json` byte-identical | `0` |
| 7 | `acpgen validate` on the clean model | `acp_model.yaml is consistent: 2 tables, 1 hub, 2 satellites, 0 pits.` | `0` |
| 8 | `acpgen validate` on the `DB-20` model, then `generate` on it | both print `Error: acp_model.yaml: satellite SAT_ORDER_PRODUCT_LINE has no attribute column` | `1`, `1` |
| 9 | `acpgen validate` on the `DB-23` model, then `generate` on it | both print `Error: acp_model.yaml: multi-active MSAT_CUSTOMER_EMAIL in pit PIT_CUSTOMER_MAIL` | `1`, `1` |
| 10 | `acpgen generate --target all` with no model | `Error: acp_model.yaml is missing.`, no `out/` created | `1` |
| 11 | `acpgen deploy --dry-run` on the `all` tree | `Plan from out/manifest.json: entry point odt/deploy.py, 6 ODT steps.` then `Dry run: 6 ODT steps, 17 artifacts verified, nothing written.` | `0` |
| 12 | `acpgen gui --port 99999` | `Error: --port must be between 1 and 65535; got 99999` | `2` |
| 13 | `acpgen gui --help` | the four options, `--port INT  loopback port on 127.0.0.1`, no default shown | `0` |
| 14 | `acpgen --version` | `acpgen 2.3.0` | `0` |
| 15 | live loopback probe (`gui.create_server(0)`, `urllib`), then `shutdown()` | `GET /` 200 / 692 bytes; `GET /about` 200 / 353 bytes; unknown path 404 / `404`; no token 403 / `403`; `POST /` 405 with `Allow: GET, HEAD`; five security headers, no `Server`, no `X-Powered-By`; after stop `fileno() == -1` and the connect is refused | `0` |

Command 15 is the only one that opens a socket, and it is a loopback listener on
a system-assigned port inside the review process, closed before the command
returns: it is not an ACP session, a database or a network call. Its transcript
is `build/previews/design/probe_gui.py` (git-ignored) and is re-runnable as
written.

## 5. The self-guided usability pass

Three journeys, walked as a first-time operator without reading the
documentation first.

**J1 - "I have a model and a snapshot; give me everything."**
`acpgen generate --target all` printed the twenty-line table and the summary
line first time, exit `0`. Two hesitations: the count in `Generated 17 files`
does not match the 21 lines of the sorted tree listing, because three of them
are directories (read: the table lists files; the tree listing shows both); and
three `ARTIFACT` cells end in `...`, so the operator must read the `OBJECT`
column to know which file is which (finding `FR-12`).

**J2 - "Show me what the model would change."**
`acpgen select --interactive` opened on the frame of
`as-built/select-prompt.md` §2 and stated its own keys, so no documentation was
needed. Two hesitations: after four keystrokes the terminal held 49 lines,
because a frame is appended and never repainted (finding `FR-7`); and the last
line reads `3 object listed`, which reads wrong for a count above one (finding
`FR-10`).

**J3 - "What is this build, and where is the About page?"**
`acpgen --version` printed `acpgen 2.3.0`, `acpgen gui --port 8734` printed the
URL and the stop hint, and `/` served the document of `as-built/gui-root.md` §2.
One real hesitation: following the `About this application` link answers `403`
with the body `403` and nothing else, because the run token is not in the link
(V9 forbids it). The page's last paragraph says to append the token, so the way
out is on the page the operator came from, not on the refusal (finding `FR-9`).

## 6. One disposition per friction point

Disposition vocabulary: **accepted** (a deliberate shipped property, with the
reason), **fixed** (corrected inside this task's own files), **deferred** (real,
out of this task's ownership; the owner is named). Codes `FR-n` are stable and
the as-built pages cross-reference them.

| Id | Surface | Observation, with its evidence | Disposition | Owner of the fix |
| --- | --- | --- | --- | --- |
| `FR-1` | `docs/design/interaction-guidelines.md`, §3.3 | the tone guide quotes `SELECTION_INTERACTIVE_UNAVAILABLE` (`Error: the interactive selector is not implemented in this build`) as an emitted template, and `select-prompt.md` §1 lists the same line as a live refusal; `grep -rn "interactive selector is not implemented" acpgen/` returns nothing, because `T6` removed it | **deferred**, code `ASB-DEFER-STALE-SELECT-01`: the corpus is at `0794e92`, the code is not | the `T10a` correction writer (worktree already shows the row removed, uncommitted) |
| `FR-2` | `docs/design/select-prompt.md`, §2 and §3 | the sketch's anatomy table promises a leading `selection-marker` cell whose characters `T1b-1a` freezes, and three states ("filtering", "no row matches", "cancelled") are marked not shipped; the shipped prompt has no marker cell, states the cursor and the selection in words outside the table, and all three states are reachable | **deferred**, code `ASB-DEFER-STALE-MARKER-02` | the `T10a` correction writer |
| `FR-3` | `docs/design/gui-root.md`, `gui-about.md` | both record the surface as not shipped, `acpgen gui` as refusing (`Error: gui is not implemented in this build`, their `M9`) and `acpgen/gui.py` as absent; the command serves two pages and the module is 439 lines | **deferred**, code `ASB-DEFER-STALE-GUI-03` | the `T10a` correction writer |
| `FR-4` | `docs/design/generate-refusals.md`, `generate-summary.md` | the refusals page names R1 (missing model) and R2 (missing snapshot) as "the two `generate` refusals" and states that `T4`/`T7`'s copy is not written; the plan's `T10a` row pairs this surface with the two refusals `T4` delivered, and the summary page still says `--target all` has not closed. **Which pair the plan means is a question for the Lead**, not for this page | **deferred**, code `ASB-DEFER-STALE-REFUSAL-04`; both pairs are recorded in `as-built/generate-refusals.md` so nothing is lost | the `T10a` correction writer, and the Lead on the naming |
| `FR-5` | `docs/design/component-inventory.md` | seven components are marked `no` in the `Shipped` column - four for `T5` and three for `T6` - and one of them, `selection-marker`, describes a leading marker cell that never shipped | **deferred**, code `ASB-DEFER-STALE-INVENTORY-05` | the `T10a` correction writer |
| `FR-6` | `docs/design/wcag-2-2-aa-checklist.md` | measurement `M9` records `Error: gui is not implemented in this build` as the state of the command, and six rows say an assertion "lands with `T5`" or is "pending `T1b-1a`"; both have landed. The six blocked subjects and the verdict tokens are unaffected | **deferred**, code `ASB-DEFER-STALE-CHECKLIST-06` | the `T10a` correction writer |
| `FR-7` | the `select` prompt | a frame is appended per keystroke, so the four-keystroke demo run prints 49 lines (63 columns at the widest) and the header row and the key footer repeat in every frame | **deferred**, code `ASB-DEFER-FRAME-WEIGHT-07`: an in-place repaint needs the ESC byte that section 5.2 item 5 forbids, so a fix is a norm change (a narrower frame, or one band repainted), not a code change | the Lead, with `spec_specialist`, if the weight is judged too high; otherwise this is the accepted cost of plain ASCII |
| `FR-8` | the transcript renderer | the `USAGE` line is 108 columns at width 80 and wraps at 80, and 120 and 200 show it whole | **accepted**, code `ASB-ACCEPT-USAGE-WIDTH-08`: the field names of `USAGE` are preserved tokens, `fit` never drops a preserved token, and the frozen format table declares that a line over the budget exists only when it carries one | none: it is the declared shape |
| `FR-9` | GUI `/` → `/about` | following the one navigation link answers `403` with the four-byte body `403`; the operator must append the printed token by hand, and the instruction is on `/`, not on the refusal | **deferred**, code `ASB-DEFER-ABOUT-LINK-09`: V9 forbids a token in a rendered page or a link containing one, and V13 fixes the generic refusal body; a click-through needs an authority change first | the Lead / `spec_specialist` (the authority), not this task |
| `FR-10` | `select` summary line | `3 object listed, 0 selected, 3 new, 0 changed.` does not pluralize, while `generate` prints `1 file` / `2 files` through `_plural`; two console surfaces of one product differ | **deferred**, code `ASB-DEFER-SUMMARY-PLURAL-10`: `acpgen/selection.py`'s template is pinned by the committed selection tests, and section 5.2 item 9 does not require a plural rule, so the fix is a copy change with re-pinned assertions | whoever next touches `selection.run_select`'s summary line; recorded here so it is not lost |
| `FR-11` | `acpgen gui --help` | the default port `8734` is not printed | **accepted**, code `ASB-ACCEPT-HELP-DEFAULT-11`: no option of the frozen parser prints its default, the bound port is printed at startup, and changing one help line would break the family's consistency | none |
| `FR-12` | the `generate` table | three `ARTIFACT` cells are clipped with `...` (`load/SAT_ORDER_PRODUCT_LINE...`, `odt/dataflows/LNK_ORDER_PRO...`, `odt/dataflows/SAT_CUSTOMER_...`), so the operator reads the `OBJECT` column to identify the file | **deferred**, code `ASB-DEFER-ARTIFACT-CLIP-12`, with a measured fix: the declared widths are 5 / 30 / 30 (69 columns of the 80 budget), and the longest artifact path of the demo tree is 38 characters, so `ARTIFACT = 40` renders every row whole at 79 columns. A code change in `acpgen/generate.py` with re-pinned table assertions | the `developer`, next time `generate.py`'s presentation is open |
| `FR-13` | `tests/test_design_checklist.py` | at `0794e92` the module requires the literal words "design intent" and "not shipped" in every intent page, so the five pages cannot be corrected to say the surface shipped without reddening it: the check and the record contradict each other | **deferred**, code `ASB-DEFER-CHECK-VS-RECORD-13`: a check change, and the check is another writer's file | the `T10a`/`T10b` check owner (the worktree shows the assertion being replaced, uncommitted) |
| `FR-14` | `docs/tasks/transcript-renderer.md` | the note's status sheet reads `product_designer **pending**`, `tester **pending**`, `itso **pending**`; this review is that design review, and only the note's owner may update the sheet | **deferred**, code `ASB-DEFER-RENDERER-SHEET-14`: the design review is discharged by this record and `as-built/transcript-renderer.md`, the sheet is not this task's file | the `developer` (`T2`'s owner), with the two other reviewers |
| `FR-15` | this task's demo | the first draft drove the prompt on the model that already declared every object, so one frame carried `already-modelled` only and the `new` and `changed` words of the frozen vocabulary never appeared; the demo now uses a model whose satellite names a column the snapshot no longer holds and a snapshot with a third object no entry names | **fixed**, code `ASB-FIXED-STATUS-BAND-15`: `docs/design/demo/demo.py`, `MODEL_PROMPT` and the third snapshot object | this task |
| `FR-16` | this task's demo | the first `DB-23` fixture was refused earlier and differently: `Error: satellite MSAT_CUSTOMER_EMAIL has an unknown type: multi-active`, because the model spelling is `multi_active`; the fixture now reaches the intended refusal | **fixed**, code `ASB-FIXED-DB23-SPELLING-16`: `docs/design/demo/demo.py`, `MODEL_PIT_MULTI_ACTIVE` | this task |

Sixteen friction points: **twelve deferred** with a named owner - one of them,
`FR-4`, with a question attached for the Lead - **two accepted** with their
reason (`FR-8`, `FR-11`), and **two fixed** inside this task (`FR-15`,
`FR-16`).

## 7. What is a review judgement, and what is a machine assertion

Stated plainly, because the difference is the whole point of this page:

- **Machine assertions**, each with a planted control: the demo's recursive diff
  and its parity and equality comparisons (§2); the `as-built:` marker set; the
  one `Derived from:` locator per page; the byte-identity of every fence line
  with a declared source; the width-independence of the captured bytes and the
  formatter control (§3); and, in the committed suite, the surface properties
  each as-built page names in its own "checked by machine" section.
The module that asserts the field presence of this record and of the seven
`as-built/` pages is `tests/test_design_asbuilt.py`: the marker set, the one
locator per page, the fence trace with its planted control, and the fields of
this page - the commit, the blob's sha256 and line count, the three widths, the
commands, the journeys, and one permitted disposition with its code per finding.
It sits outside `tests/test_design_checklist.py` because that module is the
`T10a`/`T10b` check owner's file, and a check may not be edited by the writer it
constrains.

- **Review judgements**, asserted by nothing and reproduced by nothing: whether
  the five bands of the prompt read well, whether 49 lines for four keystrokes
  is the right weight, whether the clipped artifact cells are acceptable, whether
  the tone of the five refusals is calm, and whether the two pages look balanced.
  Every one of them is a human reading of §2 to §5, and a later reader may
  disagree with any of them without any test changing.
- **Not measured, not claimed**: rendered contrast, fonts, focus-ring visibility,
  hover and press rendering, 200 percent text, 320 px reflow, screen-reader
  traversal and browser-side rebinding. `BLK-WEB-RENDER` denies them, its owner
  is the `product_designer` and its reopen condition has no date. No row of this
  record, and no page under `docs/design/`, marks any of them as satisfied.
- **Not measured, not claimed either**: a driven real terminal. The prompt was
  replayed through the handle-level `isatty` seam, so `BLK-TTY-INTERACTIVE` and
  `NT-TTY-SELECT` stand exactly as they did before this task.

## 8. What the Lead should know

1. **Six stale statements sit in `T10a`'s committed pages** (`FR-1` to `FR-6`).
   They are not edited here, by assignment, and the correction appears to be in
   flight in the worktree. Until it lands, `docs/design/` says a shipped surface
   is not shipped, and this record plus the seven `as-built/` pages are the
   accurate reading.
2. **One check contradicts the record** (`FR-13`): at `0794e92`,
   `tests/test_design_checklist.py` requires the words "not shipped" in every
   intent page. Correcting the pages and keeping the check is impossible; the
   two must land together, and the check is another writer's file.
3. **One question is open on the plan's own wording** (`FR-4`): the `T10a` row
   says "the two `generate` refusals" and `T4` delivered two refusals that are
   not the two the intent page chose. Both pairs are recorded, so no information
   is lost, but the surface's name should be settled once.
4. **A measured, feasible improvement** (`FR-12`): widening the `generate`
   table's `ARTIFACT` column from 30 to 40 removes every clipped path and keeps
   the table at 79 columns, inside the 80-column budget. It is a code change with
   re-pinned assertions, outside this task.
5. **The renderer's design review is discharged** in
   `as-built/transcript-renderer.md` and §4 here, and the note's status sheet
   still reads "pending" (`FR-14`) because the note is the developer's file.
6. **Nothing here claims conformance of any kind.** No WCAG result, no rendered
   behaviour, no real terminal, no database, no ODT instance, no Oracle.
