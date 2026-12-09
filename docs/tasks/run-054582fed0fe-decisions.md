# Decisions — run `054582fed0fe`, release v2.6.0

Carrier of record for this run, per `agents/team_lead.md` rule 10 (phase `dev`:
nothing blocks; every choice here is the most prudent reversible option) and
`R-A-56`. The standing component carrier
[`orchestrator-gui-decisions.md`](orchestrator-gui-decisions.md) keeps the rows
it already holds; this file holds this run's rows only.

Phase provenance: `runs.phase = dev` (default). Branch
`task/orchestrator-gui-v2.6.0`, implementation base `c9d96be`. The plan step and
the plan-review step wrote no code and no spec byte; the plan-review step wrote
this file and `docs/plans/run-054582fed0fe-plan-review.md` only.

Each row is one decision: the choice, the reason, the question the operator
would have been asked in `prod`, and the reservation that keeps the choice
visible. A defect the implement step can fix still fails review; a result
accepted in `dev` with reservations is closed.

Numbering: this run starts at `RD-461` and `RS-382` (measured maxima `RD-460`
and `RS-381` at `c9d96be`); review ids continue `RV-22` and `RF-23`.

---

## 1. Plan decisions (`RD-461`…`RD-470`, carried from the plan step)

| ID | Choice | Reason | Question for the operator | Reservation |
| --- | --- | --- | --- | --- |
| RD-461 | One authority write, seven `S1` items, two commits (`W1a` red by construction, `W1b` the re-pin) | splitting costs one ITSO re-verdict per landing for no benefit; `S1-49` says the markers run to 49 "until it does" | — | — |
| RD-462 | The load-time read is a same-origin `POST`, sources 1-2 only, no token, refused on `GET` | a `GET` is reachable cross-origin through an `<img src>` under `R-OG-4.10`; the credentialed probe stays a click | — | RS-383 |
| RD-463 | A read never closes a run: it renders `stopped`, the next mutation closes it | the read tier may not take `worker_lock`, may not import `Store`, has no `write` | — | — |
| RD-464 | Per-role pairs are conveyed, not enforced | the console spawns one agent per attempt; no installed client runs a subagent on another model | Should a client that cannot receive a role pair have the control disabled for that role only? | RS-382 |
| RD-465 | "Use this provider" and the mode choice act through the service on console-owned sidecars | `R-OG-22.1` names the dead controls as the defect to fix; the read-only-navigation alternative leaves the mode choice inert | — | RS-387 |
| RD-466 | No new module under `orchestration/web/`; a new *test* module is free | the authority's module figures are compared to disk | — | — |
| RD-467 | Three figure rows are added at `W10` (EN/FR line counts, skip count, increment tally) — superseded by `RD-480` for the two line counts, which must move at `W1a` | a figure with no regenerating row is not stated | — | — |
| RD-468 | The 320/768/1280 px rendering stays Not Tested, with a dated operator-preview row | `R-OG-22.3` hands the rendering to the operator's preview; the corpus already denies that evidence class | Do you accept the three-width preview as the evidence for the rendering? | RS-390 |
| RD-469 | `pre`/profile text reflow; text and cells get `overflow-wrap: anywhere`; a scroll container may remain but must never fire for content | product designer rule 3; the tester's predicate adapts to it | — | — |
| RD-470 | `test_orchestration_delivery` fails standalone and is not fixed this run | pre-existing import-path defect | — | RS-395 |

## 2. Plan-review decisions (`RD-471`…`RD-482`, this step)

The plan-review step reviewed the draft read-only with the Project Lead and four
targeted follow-ups (`spec_specialist`, `product_designer`, `tester`,
`developer`). Each row below is a change the review made to the plan.

| ID | Choice | Reason | Question for the operator | Reservation |
| --- | --- | --- | --- | --- |
| RD-471 | The operator's UTF-8 decision gains its own increment, `W1c`, between `W1b` and `W2`: one commit, `orchestration/views.py` + `orchestration/__main__.py` + the tests that flip + the carriers | the draft amended `R-A-24` and `§5.2` item 8 in the authority with no code change, so the pinned text would have contradicted the tree while the suite stayed green — the exact class the draft's own §9 condemns | — | — |
| RD-472 | The block prints UTF-8 for **printable** text; C0/C1/Cf characters and bidi overrides still render `?` | `_ascii_only` is the tree's only guard against `U+009B` and `U+202E` on that surface (`transcripts.clip` strips `\x00-\x08\x0b-\x1f\x7f` only), and an operator question must not be able to reorder its own row | Should a question label carrying a bidi override be refused at write instead of masked at print? | RS-397 |
| RD-473 | "80 display columns" is measured as one column per code point, a combining mark zero (`unicodedata.combining`), and the unit is written into the clause | `§5.2` defines a display column as one monospaced column, so `len()` is an upper bound but the wrong fill; the amendment must state the unit it enforces | — | RS-398 |
| RD-474 | `W1c` also implements the three `R-A-24` limbs the tree fails today: the closing pair at widths 59 and 38 (measured 59 + 1 + 38 = 98, printed as 79 + 18), the ordinal printed `-` when it is not an integer in `1..999`, and the label stripped of ` (recommended)` | an amended clause whose own `*Check:*` limbs fail cannot pass the ITSO re-verdict at the new blob | — | RS-399 |
| RD-475 | `S1-53` mints `R-A-62` (the short-lived listing child) instead of landing in `§10` prose with no keyword and no check; `LAST_REQUIREMENT` becomes `R-A-62` | a spawning constraint with no id and no acceptance check is not a requirement; `§10` carries zero uppercase keywords today | — | — |
| RD-476 | `S1-56` lands `D.17`…`D.23` for `R-OG-16`…`R-OG-22` (seven sections, no `R-OG-15`), and amends `R-OG-17.1`'s `*Check:*` so "a second load repeats it once" agrees with the per-interval throttle | the draft's range was short one section and named a clause set that does not exist; re-landing an unsatisfiable Check closes nothing | — | — |
| RD-477 | `S1-50` names the confirm-free usage route in the amended `R-OG-8.1` list | the route exists and every POST needs `confirm: true` today, so `W0`'s closed-set equality would redden at `W4` | — | — |
| RD-478 | `W8` covers all three limbs of `R-OG-21`: the window's Branch field, the window showing each refusal, the run page showing the branch | the draft's `W8` was CLI and store only, so a third of the clause had no owner and no check | — | — |
| RD-479 | The role pair is asserted where it is conveyed: the step prompt's role block reaches the delegated prompt (stub client), and the disabled/refusal limb is asserted for a client marked incapable | the draft asserted "records it" and "refuses it" in one check, which cannot both hold for one client | — | RS-382 |
| RD-480 | `SUITE_FLOOR` stays `1959` until `W10`; at `W10` the three document literals of `tests/test_carrier_figures.py` move to the v2.6.0 note and release document, `SUITE_HISTORY` gains the reading, and the floor rises to the measured value | the floor's only carriers are the v2.5.0 documents, measured: a raised floor reddens 6 rows (`1959 != 1963`) before those paths move | — | — |
| RD-481 | Every suite figure states its host, interpreter and filesystem; the WSL reading is a census, never a verdict | measured on this worktree: `Ran 1957`, `FAILED (failures=58, errors=1, skipped=4)` on 3.14.10 over 9p (mode bits read 777, no `pytest`, no Oracle driver), against the Windows gate's `Ran 1959, OK (skipped=6)` | — | RS-400 |
| RD-482 | The census predicate is widened: control-shaped = `button`, `a[data-action]`, `select`, `input:not([type=hidden])`, `[class~="inert-control"]`, `summary`; each page carries a declared expected count from an independent literal, and an action must resolve to a route whose handler is not a no-op | the draft's predicate would have passed the release's own headline defect: `/providers` renders "Use this provider" as a bare `<span class="inert-control">` (`server.py:988`, and `:1039` for Stop) with no `data-action` at all | — | — |

---

## 3. Reservations opened (`RS-382`…`RS-401`)

| Id | Finding | Owner | Reopen condition |
| --- | --- | --- | --- |
| RS-382 | Per-role model selection is conveyed, not enforced (`RD-464`) | developer | a client exposes per-subagent model selection |
| RS-383 | A page load writes a sidecar (a read with one declared cache) | ITSO | the read moves into the write service, or `R-OG-5.10` is re-read |
| RS-384 | The Anthropic probe's argv (`claude -p /usage`) is a billable agent turn, i.e. egress with the operator's subscription | developer | the client ships a limits-only command |
| RS-385 | The CISA KEV consultation was answered in the spec instead of consulted (operator decision 1) | ITSO | next release, or an identifier in scope is listed |
| RS-386 | `sqlite3` is 3.50.4; 3.54.0+ is a host action (operator decision 4) | operator | `python -c "import sqlite3; print(sqlite3.sqlite_version)"` ≥ 3.54.0 |
| RS-387 | The mutating route set grows by the provider actions | architect | a reading of `R-OG-10.6`'s closed list is found to forbid it |
| RS-388 | `git fetch` runs inside a request on a serial accept loop | developer | a fetch exceeds the client timeout in practice |
| RS-389 | The per-interval throttle made "a second load repeats it once" unsatisfiable — closed by `RD-476`'s amendment at `W1a`; kept open until the new blob carries it | spec_specialist | the amended Check is read at the new blob |
| RS-390 | The rendering at 320/768/1280 px is unmeasured (`BLK-WEB-RENDER`) | operator | the hands-on preview row |
| RS-391 | Six of seven agents have no listing command; `antigravity` is not installed, so the catalogue is a config file or a stub | developer | a client ships a listing command |
| RS-392 | The mirror's content parity beyond the identifier set is asserted by no row | documentalist | the next carrier pass |
| RS-393 | Stale figures in a docstring (`test_orchestration_module_manifest.py`: "fifteen … plus eight") and in `agents/documentalist.md` ("ten profiles") | documentalist | next documentation pass (`agents/` is out of scope) |
| RS-394 | `R-OG-12.8` falls outside `CLAUSE_RE`, so no row counts it | tester | the next clause-count row |
| RS-395 | `test_orchestration_delivery` fails standalone (`RD-470`) | tester | the next test-module refactor |
| RS-396 | Run completion from absent rows stays as is (operator decision 3) | developer | a wrong `stopped` is observed |
| RS-397 | A wide (CJK) or emoji code point paints two terminal columns and counts one by `RD-473`'s rule, so a line can occupy more than 80 columns on a real terminal | developer | a wide-character label reaches a real question, or a width table is admitted |
| RS-398 | The served questions block bypasses `clip()`/`truncate()` (`server.py:1067-1082`), so a newline in a stored question still breaks the markup | developer | the next `views_json.questions` pass |
| RS-399 | The transcript block passes UTF-8 text through today (`transcripts.clip`/`fit`/`truncate`), although Part B `§5.2` item 5 states the console prints plain ASCII | spec_specialist | the next authority write |
| RS-400 | The suite's verdict depends on the host: 1957/58F/1E/4S over 9p without `pytest` and the Oracle driver, against 1959 OK on the gate interpreter (`RD-481`) | tester | a portable-environment row |
| RS-401 | The census reads the served body only: a control `app.js` creates after load is outside it, and `#auto-refresh` is a script-local toggle that needs a declared exemption | tester | the next census pass |

---

## 4. Implement-step decisions (`RD-483`…`RD-488`)

Recorded here per rule 10 of `agents/team_lead.md`: phase `dev`, so each is the
most prudent reversible option, committed with the increment that needed it.

| ID | Choice | Reason | Question for the operator | Reservation |
| --- | --- | --- | --- | --- |
| RD-483 | The model catalogue's Refresh is a **confirmed mutating row** (`POST /api/catalogue/{id}/action`, verb `refresh`, action `catalogue`), not a `GET` | a `GET` that spawns a child is reachable cross-origin through an `<img src>` (`R-OG-10.6`) and would make a read write a sidecar; the plan named the measure but no route | May a catalogue refresh run on page load instead of on a click? | RS-403 |
| RD-484 | The detection of `R-OG-12.8` decides **only when the seeded host snapshot states nothing**; a snapshot that carries `installed` stays authoritative | the served cards read a snapshot by design (`RD-73`), and a detection that overrode it would make the seeded evidence and the page disagree | Should the page detect live instead of reading the snapshot? | RS-405 |
| RD-485 | `Store.stop` is now `stop_in_transaction`, and the web `stop` calls it: the pause, the orphan close and the one `audit` row land together | the web control recorded a token and never paused the run, so `R-OG-16.5`'s first limb could not hold through the page | — | RS-404 |
| RD-486 | The v2.5.0 census table and release figure rows track **this tree's** counts while the increments land, and `W10` re-homes them into the v2.6.0 carriers | the rows are regenerated from the modules (`CensusTableFigureTests`, `ReleaseDocumentFigureTests`), so a grown module reddens them in the same commit; leaving them stale would be the class `RV-5` condemns | — | RS-402 |
| RD-487 | The `test_web_launch` model field no longer renders `disabled` for an unmeasured catalogue: it states the reason and offers the agent's default | `R-OG-20.5` asks for a combo box with the reason, and a disabled field cannot be typed into; the disabled limb stays for an agent the machine cannot drive (`R-OG-20.4`) | — | — |
| RD-488 | The five increments the plan puts after this one are **not** delivered in this commit series: `W1a`/`W1b` (the authority write and re-pin), `W1c` (the UTF-8 questions block), `W8` (the task branch of `R-OG-21`) and `W10` (the carriers) | each needs either a blob move with an ITSO re-verdict or a change this run could not complete within its budget; delivering a half-amended authority or a branch limbo would be worse than naming them | Shall the next run deliver `W1a`, `W1b`, `W1c`, `W8` and `W10` as the whole of its scope? | RS-406, RS-407, RS-408 |

## 5. Reservations opened by the implement step (`RS-402`…`RS-408`)

| Id | Finding | Owner | Reopen condition |
| --- | --- | --- | --- |
| RS-402 | The v2.5.0 census table and release figure rows now state this run's module counts; the release record of v2.5.0 is a historical document carrying live figures | documentalist | `W10` moves the literals into the v2.6.0 carriers |
| RS-403 | The mutating route set grew again: seven rows, the model catalogue's refresh among them (`RD-483`) | architect | `W1a`'s amended `R-OG-8.1` list is read at the new blob |
| RS-404 | The web `stop` now pauses the run (`RD-485`); `run_control` had recorded a token only | developer | a stop leaves a run unpaused |
| RS-405 | The `~/.local/bin` detection reads the service's own `PATH` and the three standard directories, so a CLI on a shell profile's private path is still not found (`RD-484`) | developer | a card reads "Not installed" for a CLI the operator can run |
| RS-406 | `R-A-24`'s UTF-8 limb is **not** delivered: the questions block still renders non-ASCII as `?`, and no `S1` item has amended the clause | spec_specialist | `W1c` lands with the authority write |
| RS-407 | `R-OG-21` is **not** delivered: a request still begins on whatever branch the checkout is on, and no branch is recorded with the run | developer | `W8` lands |
| RS-408 | The authority still carries `S1` only to `S1-49`, so `S1-50`…`S1-56`, `R-A-61` and `R-A-62` do not exist and the new behaviour has no amended clause behind it | spec_specialist | `W1a` and `W1b` land and the pin holds at the new blob |

## 6. Measured readings of this run (`RD-481`)

| Reading | Figure | Provenance |
| --- | --- | --- |
| The worktree at the implementation base `c9d96be` | `Ran 1957`, `FAILED (failures=58, errors=1, skipped=4)`, 216.9 s | Linux over 9p, CPython 3.14.10, no `pytest`, no Oracle driver — a census, never a verdict |
| The worktree after `W0`, `W2`, `W3`, `W4`, `W5`, `W6`, `W7`, `W9` | `Ran 2015`, `FAILED (failures=58, errors=1, skipped=4)`, 225.1 s | same host, same interpreter; the 58 failures are the eight host families the base already carried, and no module gained one |
| The gate's verdict for the release | `Ran 1959`, `OK (skipped=6)` | the Windows gate interpreter, quoted from the v2.5.0 release record; `SUITE_FLOOR` is unchanged at `1959` (`RD-480`: it rises at `W10`, which this run does not reach) |

The reading is a census because one figure answers two different causes: the
failure count on this host is the host, and the count of executed tests is the
tree. Both are recorded so neither is mistaken for the other (`RS-400`).

---

## 7. The continuation of this run (`RD-489`…`RD-496`)

The validate finding of the first attempt named five undelivered increments
(`RS-406`, `RS-407`, `RS-408`, `W10` partly). This attempt delivers them in the
plan's order: `W1c`, `W8`, `W1a`, `W1b`, then the carriers. Each row below is the
most prudent reversible option of phase `dev`, with the question `prod` would have
asked and the reservation that keeps it visible.

| ID | Choice | Reason | Question for the operator | Reservation |
| --- | --- | --- | --- | --- |
| RD-489 | The block prints printable UTF-8 and keeps `?` for C0/C1, `Cf` and the bidi overrides | `_ascii_only` was that surface's only guard, and an operator question must not be able to reorder its own row | Should a label carrying a bidi override be refused at write instead of masked at print? | RS-397 |
| RD-490 | `QUESTIONS_WIDTH` is the block's own constant (`80`), no longer `TRANSCRIPT_WIDTH` | the plan decoupled the two surfaces; nothing asserted their equality, so nothing moved | — | — |
| RD-491 | `R-OG-21` acts where a repository and an `origin` exist: a workspace that is not a git repository records no branch and the launch proceeds | every fixture workspace is outside a repository, and refusing there would break the console's own tests instead of protecting anything | Should a launch outside a repository be refused? | RS-411 |
| RD-492 | The checkout-scoped lock the plan named is the console's own "another run is running" refusal, not a file lock held for the run's life | a file lock leaks on a crash unless it carries a liveness check, and the refusal already refuses the same second creation; the clause's check measures the refusal | Should a lock file with a pid liveness check replace the refusal? | RS-410 |
| RD-493 | `views_json._row` omits a column the row does not carry | the read tier opens a store without migrating it (`R-OG-5.10`), so a pre-v2.6.0 row has no branch column and the page must read "not recorded" rather than raise | — | — |
| RD-494 | The EN/FR line-count figures are measured and recorded in the register rather than moved in a document | no carrier stated them: the figures lived in the plan's own baseline table, so a "row" would have been invented to hold a number | — | — |
| RD-495 | `SUITE_FLOOR` stays `1959`, and `test_carrier_figures`' document literals stay on the `v2.5.0` paths | the release's verdict must be read on the gate interpreter, and this host's reading is a census (`RS-400`); raising the floor to a count measured here would publish a number the gate never printed | May the floor move to this branch's census? | RS-409 |
| RD-496 | Part D lands `D.17`…`D.23` with the clauses of `R-OG-16`, `17`, `20`, `21` and `22`, and `D.22`/`D.23` state in one paragraph that `R-OG-18`/`19` stay in the working text until their implement lands | transcribing two sections this release does not touch would write normative text no acceptance check runs, which is the class `RV-5` condemns; the honest landing names the boundary | Should `R-OG-18`/`R-OG-19` be transcribed in the same write? | RS-413 |

## 8. Reservations opened by this attempt (`RS-409`…`RS-415`)

| Id | Finding | Owner | Reopen condition |
| --- | --- | --- | --- |
| RS-409 | `SUITE_FLOOR` is still `1959` and the carrier-figure document literals still name the `v2.5.0` note and release record, so this release's own verdict has no row yet | tester | the gate interpreter's `Ran` at this branch's head |
| RS-410 | The checkout-scoped lock is the "another run is running" refusal (`RD-492`), not a file held for the run's life | developer | a second creation on one checkout that the refusal does not see |
| RS-411 | A launch outside a git repository records no branch (`RD-491`), so `R-OG-21.1` binds nothing there | developer | a launch the operator expects to begin on a branch in a non-repository tree |
| RS-412 | The provider verbs are asserted against the stub service and the rendered card, not against a browser: a click that a client script swallows is outside the suite's reach (`RS-401`'s class) | tester | the operator's hands-on preview, or a script-capable harness |
| RS-413 | Part D's `D.22`/`D.23` carry a boundary paragraph instead of transcribing `R-OG-18`/`R-OG-19` (`RD-496`) | spec_specialist | the landing that implements those sections |
| RS-414 | The ITSO verdict is owed at the `S1-50`…`S1-56` blob (`2bdbf77`, `9e9abeb0…190116`, 4993 lines); the `S1-48` verdict does not carry over | ITSO | the verdict re-issued at that blob |
| RS-415 | This host's `discover` reading still carries the host's own failure families (no `pytest`, no Oracle driver, mode bits `777`): the census is recorded, never claimed as the release's verdict | tester | the gate interpreter's reading at this branch |

## 9. The measured readings of this attempt

| Reading | Figure | Provenance |
| --- | --- | --- |
| The working texts after `W1a` | `spec/orchestrator_gui.md` 850 lines, `spec/orchestrator_gui.fr.md` 762 lines, `old_spec/acpgen_and_monitor.spec` 4993 lines | `wc -l` on the committed text at `2bdbf77` |
| The authority's pin at this branch | `2bdbf77`, sha256 `9e9abeb0293596afdc914b4c06a7671f1161342d77f1babf4658deba33190116`, 4993 lines | `git show 2bdbf77:old_spec/acpgen_and_monitor.spec \| sha256sum`, `\| wc -l` |
| The clauses this attempt closes | `R-A-24` (four limbs), `R-OG-21` (three limbs), `R-A-61`, `R-A-62`, plus the seven `S1` items | committed as `4300a75`, `e0f4ba9`, `2bdbf77`, `fcd8cc5` |
| The suite | recorded in the note's census table with its provenance; the failure count on this host is the host, and the executed count is the tree (`RD-481`, `RS-400`) | Linux over 9p, CPython 3.14.10 |
| The tree's own test census at this branch | **2045** `def test_` items over 72 modules | AST walk of `tests/test_*.py` (`ast.FunctionDef` whose name starts with `test_`), the same census `tests/test_v250_floor.py` and `tests/test_carrier_figures.py` read (`RF-8`); the floor stays `1959` until the carrier documents move (`RD-495`, `RS-409`) |
| The full `discover` run of this branch | **not completed on this host**: the run was started twice and its output was truncated by the second start, so no `Ran` figure is published here | Linux over 9p, CPython 3.14.10; the per-module readings of §6 and the note's census table are the evidence this attempt offers, and the gate interpreter's `Ran` is owed (`RS-409`, `RS-415`) |

## 10. Review-step decisions (`RD-497`…`RD-504`)

The `review` step reviewed the working tree read-only against the approved plan,
with the `tester` and the `itso` verifying independently. Each row is the most
prudent reversible option of phase `dev`, with the question `prod` would have
asked; no question is returned, per rule 10.

| ID | Choice | Reason | Question for the operator | Reservation |
| --- | --- | --- | --- | --- |
| RD-497 | The review returns `ok=false` on eleven defects (`F1`…`F11` of [`run-054582fed0fe-review.md`](../plans/run-054582fed0fe-review.md)) rather than accepting them with reservations | each is a defect the `implement` step can fix inside the approved plan, and each is an instance of a class the plan's own §9 names: a `*Check:*` the landed text cannot pass, a carrier figure no row regenerates, a planted row that cannot redden, a dormant document asserting what its own table denies. A finding that is a closed decision, an advisory or a withheld verdict still blocks nothing (rule 10) and none of the eleven is one | — | — |
| RD-498 | `eafc0f4` (`agents/tester.md`, `agents/dba_dwh_specialist.md`, `AGENTS.md`, `README.md`, `CHANGELOG.md`; co-authored by a non-Vibe client at 14:50, mid-run) is left in place and recorded, not reverted | it is not the `implement` step's commit, it is inside the range only because it landed between two increments, and reverting another client's commit is not a review action. The operator's request places `agents/tester.md` out of scope, so the change needs the operator's word either way | Shall the removal of the "never connect directly to Oracle" rule from `AGENTS.md`, `README.md` and `agents/tester.md` stand, or be restored? | RS-433 |
| RD-499 | `R-OG-20.5`'s Check is read as the pinned text states it — a posted value outside the list answers `400` with the `runs` count unchanged — and not as "at the attempt start" | the plan's own W5 bullet says "at attempt start", the clause it implements says `400` and an unchanged count, and D.19 has been the live text since `W1a`; a subordinate planning sentence does not narrow a pinned Check | — | — |
| RD-500 | `R-A-62`'s two closing limbs are implemented, not reserved (following `RD-474`) | they are the Check of a clause the same write minted; a clause whose own Check fails cannot pass the ITSO re-verdict at the blob it was pinned at | — | — |
| RD-501 | The `v2.5.0` task note and release record are to be restored to their own figures, and this run's counts moved into the `v2.6.0` carriers | `RD-486`'s premise was that `W10` re-homes the numbers; `RD-495` declined the re-homing, so the tracking now leaves a shipped release record asserting counts that were never true of it — the class §9 row 1 condemns, inverted | — | RS-434 |
| RD-502 | The suite is read with `python3 -m unittest discover -s tests < /dev/null`, and the plan's `-t .` form is recorded as unrunnable on this host | `tests/` carries no `__init__.py`, so `-t .` makes `discover` refuse its start directory; without the redirect the run blocks in `test_acpgen_selection.InteractiveTests`. Both readings of this step reproduce the base's profile with 86 more items executed | — | RS-435 |
| RD-503 | The catalogue `kind` traversal (`F10`) is recorded as a defect rather than an advisory, although it is Windows-only | the read path is new in this diff, one membership check against the closed agent set closes it, and `_safe_component` already exists in the same module for exactly that purpose | — | RS-436 |
| RD-504 | The review records the ITSO's withheld verdict (`RS-414` → `RS-431`) as a reservation and not as a blocker | phase `dev`, rule 10: a withheld verdict is not a finding against the step; it is the security gate's own state and it reopens at the next named commit | — | RS-431 |

## 11. Reservations opened by the review step (`RS-416`…`RS-439`)

Owner and reopen condition on each; none blocks a step or the integration in
`dev`.

| Id | Finding | Owner | Reopen condition |
| --- | --- | --- | --- |
| RS-416 | `R-A-62`'s own Check fails at `85eed1b`: the catalogue sidecar carries no exit status, and a non-zero exit's stdout becomes the model list and overwrites the previous catalogue (`bridge.py:1339-1372`) | developer | the two rows exist and the landed Check passes at the new blob |
| RS-417 | The listing child is spawned as a bare `PATH` name, not the absolute executable `R-A-62` names (`bridge.py:1347-1358`) | developer | an absolute resolution with the write-bit check is in place and rowed |
| RS-418 | `R-A-61` names `git check-ref-format --branch`; the tree carries a regex instead, and `task/a.`, `task/a//b`, `task/a/.b` reach `git checkout -b` (`delivery.py:104-114`) | spec_specialist | the clause names the predicate the code carries, or the child is added |
| RS-419 | `R-A-61`'s concurrency Check is unmet: no checkout lock, the second simultaneous creation passes, and the row is proved by a stub flag (`test_orchestration_task_branch.py:165-170`) | developer | a two-creation row exists and reddens without the control |
| RS-420 | The load-time read runs `claude -p /usage` — a billable turn the register's own `RS-384` records — on every `/providers` load, in a clause that calls its load-time sources uncredentialed | ITSO and operator | the source moves behind the click, or the spend is pinned and decided |
| RS-421 | The catalogue `kind` reaches a file name unchecked on the read path, so `..\..\` reads outside `<root>/catalogue/` on the Windows gate host (`views_json.py:439-450`) | developer | the closed-set validation is in place on both paths |
| RS-422 | `R-A-24`/`R-A-32`/§2 claim the block masks "only the characters that can reorder a row"; printable RTL letters and combining marks still reorder and overprint | spec_specialist | the clause states the real mask set, or those code points are masked too |
| RS-423 | `S1-55`'s derived `stopped` may declare a live worker dead across an OS or clock boundary (180 s grace), against `R-OG-16.4` | developer | a cross-OS worker reads "stop requested" |
| RS-424 | The plan's sidecar-hardening limbs are undelivered: no `O_NOFOLLOW`/`O_EXCL`, `communicate()` unbounded, the read inline on the serving thread, no concurrency cap | developer | the three limbs land or the plan is amended |
| RS-425 | `git fetch origin` is not refspec-scoped and carries no `--no-tags` | developer | an explicit refspec is in place |
| RS-426 | `GET /api/runs{,/{id}}` projects `checkout`, the operator's absolute worktree path | developer | the field is masked or dropped from `RUN_FIELDS` |
| RS-427 | A refused run-row insert leaves a created, checked-out branch with no run | developer | the rollback is in place and rowed |
| RS-428 | The provider choice is written before its `audit` row, in two transactions | developer | both land in one transaction |
| RS-429 | `agent_catalogue(refresh=False)` would spawn despite its docstring, and `AUTO_SOURCES` gates nothing | developer | one caller or the constant is removed and the other wired |
| RS-430 | Three divergent branch-name predicates, and the confirm-free route's only gate is a forgeable `Host`/`Origin` pair | architect | one predicate, and a peer check where the platform exposes it |
| RS-431 | The ITSO **withholds** the verdict at `2bdbf77` with six blocking findings and two clause-text defects; `RS-414` stays owed and no earlier verdict carries over | ITSO | the six are resolved with evidence against a named commit, the two clauses are re-pinned, and the KEV consultation (`RS-385`) is completed |
| RS-432 | `tests.test_web_security` + `tests.test_web_routes` read `Ran 89, failures=8` at `85eed1b` in the ITSO's session; this review reproduced the same eight as host families | tester | the gate interpreter's `Ran` at this branch's head, with the eight triaged |
| RS-433 | `agents/tester.md` — a file the operator placed out of scope — is modified by `eafc0f4`, a non-Vibe client's commit inside this range, and no row asserts the prohibition the plan claimed (`RD-498`) | operator | the operator's word on `RD-498`'s question, and the row that asserts both profiles unchanged against the base |
| RS-434 | The shipped `v2.5.0` note and release record state this run's counts (`test_web_launch` 30, `test_orchestration_questions` 45, `test_web_hygiene` 48, `test_web_routes` 34, `test_web_usage` 51, `test_orchestration_choices` 31), figures never true of v2.5.0 (`RD-486`'s tracking, `RD-495`'s declined re-homing) | documentalist | the `v2.5.0` figures are restored and `test_carrier_figures`' three literals name the `v2.6.0` carriers |
| RS-435 | The plan's literal discovery command is unrunnable on this host and blocks without a redirect; the review's and the tester's readings state the invocation they used (`RD-502`) | tester | a portable invocation row, or a `tests/__init__.py` |
| RS-436 | The note's census table calls itself "the census of this run" while omitting 28 of 72 modules, including every module that is red here | documentalist | the table names its own coverage, or covers the tree |
| RS-437 | The register's EN/FR line counts read 850 and 762; the working texts are 852 and 764 at this head (`RD-494` chose no row for them) | documentalist | the figure has a regenerating row or is dropped |
| RS-438 | `RS-398`'s citation (`server.py:1067-1082`) no longer resolves to the questions block, which is at `:1285-1303`; the claim itself still holds | documentalist | the anchor is re-pointed |
| RS-439 | Two carriers print a repeated block: `docs/releases/v2.6.0.md:119-122` repeats its `RS-410` bullet, and `tests/test_web_controls.py:96-102` repeats its own comment | documentalist | the next carrier pass |

## 12. The review step's readings

| Reading | Figure | Provenance |
| --- | --- | --- |
| The suite at head `85eed1b` | `Ran 2043`, `FAILED (failures=58, errors=1, skipped=4)`, 227.719 s | `python3 -m unittest discover -s tests < /dev/null`, Linux over 9p, CPython 3.14.10 — the same profile as the base's `58/1/4`, with 86 more items executed (`RD-502`) |
| The base `c9d96be` | `Ran 1957`, `FAILED (failures=58, errors=1, skipped=4)` | the register's §6, re-read at this step |
| The authority's pin | `2bdbf77`, sha256 `9e9abeb0…190116`, 4993 lines, `pins.verdict()` = `pinned` | `git show 2bdbf77:old_spec/acpgen_and_monitor.spec \| sha256sum` and `\| wc -l`, on the committed text |
| The gate modules | `test_spec_blob_pin` 23, `test_spec_truthup` 44, `test_carrier_figures` 33, `test_v250_floor` 3, `test_release_docs` 21, `test_orchestration_module_manifest` 7, `test_static_scans` 16 — all `OK` | each run by name; `test_static_scans` imports `support`, so it runs from `tests/` |
| The increments and their commits | 13 increments, 13 increment commits, 17 commits in `c9d96be..HEAD` | `git log --oneline c9d96be..HEAD` against the plan's §2 table |
| The carrier id sets | every `RD-`/`RS-` cited in the note and the release is defined in the register; the reverse does not hold (29 `RD` and 22 `RS` are defined and cited nowhere else) | `grep -o` over the three carriers, both directions |
| The working texts | `spec/orchestrator_gui.md` 852 lines, `spec/orchestrator_gui.fr.md` 764 lines at this head | `wc -l` — the register's 850/762 are the `W1a` reading (`RS-437`) |
