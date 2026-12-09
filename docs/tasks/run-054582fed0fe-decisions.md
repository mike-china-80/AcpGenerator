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
| RS-398 | The served questions block bypasses `clip()`/`truncate()` (`server.py:1285-1302`, re-pointed from `:1067-1082` by `RS-438`), so a newline in a stored question still breaks the markup | developer | the next `views_json.questions` pass |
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
| The floor, last measured at `v2.5.0` | `Ran 1959`, `OK (skipped=6)` | the Windows gate interpreter, quoted from the `v2.5.0` release record. It is **the floor and not this release's verdict**: that verdict is owed, and no `Ran` here is borrowed for it (`RD-495`, `RS-409`, `F8`) |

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
| The tree's own test census at this branch | **2091** `def test_` items over **73** modules, re-measured in §13 (`RD-516`) | AST walk of `tests/test_*.py` (`ast.FunctionDef` whose name starts with `test_`), the same census `tests/test_v250_floor.py` and `tests/test_carrier_figures.py` read (`RF-8`); the floor stays `1959` until the gate prints a new one (`RD-495`, `RS-409`). The first attempt's 2045-over-72 was a reading before `test_web_provider_verbs` and its five control rows existed (`N2`) |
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
| The working texts | `spec/orchestrator_gui.md` 852 lines, `spec/orchestrator_gui.fr.md` 764 lines at this head | `wc -l` — **corrected in §13**: `wc -l` prints 850 and 762 at this head, so the `W1a` figures stand (`RS-437`) |

## 13. The implement step of the second attempt (`RD-505`…`RD-515`)

The review of the first attempt returned eleven blocking findings (`F1`…`F11`) and
closed nothing: each is a defect the `implement` step can fix inside the approved
plan. This step fixes them, keeps the thirteen increments and their order, and
returns no question (phase `dev`, `agents/team_lead.md` rule 10).

| ID | Choice | Reason | Question for the operator | Reservation |
| --- | --- | --- | --- | --- |
| RD-505 | `test_carrier_figures`' three document literals move to the `v2.6.0` note, the `v2.6.0` release record and this register; the `v2.5.0` note and release record are restored byte for byte, and a row reads both back from `c9d96be` | a figure must be regenerated by a row, and `W10`'s rewrite left a shipped record asserting counts never true of it (`F7`); a `v2.6.0` carrier that restated `RF-1`…`RF-21` would publish another release's review, so the finding id-set rows keep reading the `v2.5.0` carriers | — | — |
| RD-506 | The listing child's exit status is recorded as `exit_status`; a non-zero exit answers no list, writes nothing and keeps the previous catalogue with the status in its reason | `R-A-62`'s two closing limbs (`F2`); a failing probe must not be able to erase a measurement | — | — |
| RD-507 | The listing child is resolved to an absolute executable (regular file, no group/other write bit) and spawned by that path; the permission limb does not run on `nt` | `R-A-62` names the absolute path (`F3`); `nt` reports one mode for every file, so the limb would refuse every executable and prove nothing (`BLK-POSIX-MODE`) | — | — |
| RD-508 | `bridge.launch` refuses a posted model against the agent's measured catalogue, `400` naming the model, before any child; a pair naming a model and no agent is left to the attempt-start refusal | `R-OG-20.5`'s Check is the posted value, and a datalist is not a constraint (`F1`, `RD-499`); a model with no agent names no catalogue to check it against | — | — |
| RD-509 | The closed set for a catalogue kind is `backends.CATALOGUE_KINDS` = the two agents the console drives plus `opencode`, the one whose listing command is verified | `F10`: a URL segment must be matched against a literal tuple, never interpolated into a file name; the three kinds are the ones this build can actually measure | — | — |
| RD-510 | `F11`'s row asserts `agents/product_designer.md` against `c9d96be` and `agents/tester.md` against `eafc0f4` | `eafc0f4` is another client's commit inside the range and reverting it is not this step's action (`RD-498`); the row still reddens on any later write to either profile | Shall `eafc0f4`'s removal of the Oracle rule stand, or be restored? | RS-433 |
| RD-511 | The census is one function (`unbound_controls`); the planted button, the planted inert span and a planted dead route are all handed to it; `VERBS_BY_ROUTE` gains a both-ways equality against the route table | `F9`: a plant that is only counted cannot redden the judgement, and the declared verb table was compared with nothing | — | — |
| RD-512 | The per-provider record of the three usage forms is measured with the service's own predicates and no provider CLI is executed; the table states that no form gave a value on this host | `claude -p /usage` is a billable turn (`RS-384`, `IT-05`) and the other six subcommands are undocumented here, so running them would spend or invent; `R-OG-17.1` asks for the record, and an honest "none" is the measured one (`F6`) | May a billable status turn be spent to verify source 1? | RS-444 |
| RD-513 | `PROVIDER_MODEL_COMMANDS` keeps its seven rows this attempt; narrowing it is left to the run that measures a listing command per provider | the plan's `W5` sentence asks for one row; the review records the seven as **non-blocking** and inherited from `c9d96be`, and narrowing it would make six cards' "Test" answer a sentence `R-OG-12.6`'s own Check does not contemplate | Should "Test" refuse on six cards until their listing command is measured? | RS-441 |
| RD-514 | The note's census table states its own coverage - the modules this release adds, moves or gates - instead of calling itself the census of the tree | `RS-436`: the table claimed the whole tree and omitted 28 of 72 modules; a table that names its coverage is true, and a full-tree table would state readings this step did not take on the gate host | — | — |
| RD-515 | No second authority write: `S1` stays at `S1-56` and the pin at `2bdbf77` | the two clause-text defects (`RS-420`, `RS-422`) are reservations, not findings; the approved plan places one write and one re-pin in `W1a`/`W1b`, a second write would move the blob after the release carriers are sealed, and the review offers the re-verdict at the same blob as the alternative | — | RS-440 |
| RD-516 | The tree's own test census is recorded as the figure the step measures (**2091** `def test_` items over 73 modules), and the first attempt's 2045/72 is corrected in the same row | a figure no row regenerates is not stated; the AST walk is that row, and `N2` is what a stale cell costs (`RD-514`) | — | — |
| RD-517 | `detect_cli` searches a tuple of executable names per provider, and `google`'s is `("agy", "antigravity")` | `R-OG-12.8` requires a card to read its state from a measurement, and this host's Antigravity client is `agy` - the tree's single name made a connected card read "Not installed" (`N3`, `RS-445`) | Is `agy` the vendor's documented name, or a host-local alias? | RS-445 |

### Reservations opened by this attempt (`RS-440`…`RS-444`)

| Id | Finding | Owner | Reopen condition |
| --- | --- | --- | --- |
| RS-440 | The ITSO verdict at `2bdbf77` is still owed: this step asks for a re-verdict at the new head and records one if it is given, and phase `dev` makes a withheld verdict a reservation, not a blocker (`RD-504`, `RD-515`) | ITSO | a verdict against a named commit, with the KEV consultation (`RS-385`) |
| RS-441 | `PROVIDER_MODEL_COMMANDS` still carries seven rows and "Test" spawns six subcommands that do not exist on this host (`RD-513`) | developer | a measured listing command per provider, or the clause amended |
| RS-442 | `test_suite_size`'s `test_runner_parity` row reads `executed 0` on this host; it is not attributable to this branch's diff and the review recorded the same red at the base's profile | tester | the gate interpreter's reading of the same module |
| RS-443 | The suite is read as `python3 -m unittest discover -s tests < /dev/null`; the plan's `-t .` form refuses its start directory because `tests/` carries no `__init__.py` (`RS-435`, `RD-502`) | tester | a portable invocation row, or a `tests/__init__.py` |
| RS-444 | The three usage forms gave no value for any of the seven providers on this host, so no card shows a percentage (`RD-512`, `R-OG-17.3`) | developer and operator | a measured reading from one of the three forms, or the billable-turn question answered |
| RS-445 | `detect_cli("google")` searched only `antigravity`, which no vendor ships; the installed client is `agy`, so the card read "Not installed" for an installed CLI until this step searched both names (`RD-517`) | product designer | a vendor-documented executable name per provider, checked on the gate host |
| RS-446 | A relative `PATH` entry would resolve the listing executable against the service's working directory (the operator's checkout); the search now takes absolute entries only (`A-1`) | developer | a host whose `PATH` legitimately carries a relative entry |
| RS-447 | The `_spawnable` permission limb is a POSIX rule: `nt` reports one mode for every file, so on the gate host a third party's `0755` binary is accepted (`A-2`, `BLK-POSIX-MODE`) | developer | an owner and permission row on the gate interpreter |
| RS-448 | The ITSO verdict at `2bdbf77` is **withheld** at this build's own commit: `P-2` (`RS-385`) has no KEV, NVD or EPSS reading reachable from this sandbox, and `agents/itso.md` §3 has no "approved with open findings" state (`RS-431`, `RS-440`) | ITSO and operator | a KEV and NVD reading at this commit, or the operator's time-bound acceptance |

### Reservations the review opened and this attempt closes

| Closed | By |
| --- | --- |
| RS-416 (`R-A-62`'s exit-status limb) | `RD-506`, `test_web_launch.ListingChildTests` |
| RS-417 (the bare `PATH` name) | `RD-507`, the same class's resolution rows |
| RS-418 (`git check-ref-format --branch` unnamed by the code) | `RD-511`'s sibling: the child runs before the fetch, `test_orchestration_task_branch` |
| RS-419 (the concurrency limb proved by a stub flag) | two real creations over a store, the same module |
| RS-421 (the catalogue kind unchecked) | `RD-509`, the read, write and served rows |
| RS-434 (the rewritten `v2.5.0` record) | `RD-505`, `test_carrier_figures.ShippedRecordTests` |
| RS-436 (the census table's own coverage) | `RD-514` |
| RS-437 (the EN/FR line counts) | re-measured in this step: `wc -l` prints **850** and **762** on both files at this head, which are the register's figures; the review's 852/764 was the wrong reading, so the register stands and the reservation closes |
| RS-438 (`RS-398`'s stale anchor) | re-pointed in `RS-398`'s own row |
| RS-439 (the two repeated blocks) | both removed in this step's carriers |
| RS-435 / RS-440 / RS-441 | carried as `RS-443`, `RS-440`, `RS-441`; nothing is closed by being renamed |

## 14. The readings of this attempt

| Reading | Figure | Provenance |
| --- | --- | --- |
| The suite, whole discovery, at this attempt's head | `Ran 2093`, `FAILED (failures=58, errors=1, skipped=4)`, 218.0 s (three runs, 3 m 39 s wall) | `python3 -m unittest discover -s tests < /dev/null`, Linux over 9p, CPython 3.14.10 — a **census**, never a verdict. The profile is the base's own `58/1/4` (`Ran 1957`) with **136 more items executed**, so no module gained a red in the diff; the families are the host's (no Oracle driver, no `DISPLAY`, mode bits read `777`, `AF_UNIX` absent, a service that binds). The verdict on the gate interpreter is owed (`RS-409`, `F8`) |
| The modules this step moves | `test_web_controls` 13 → 19, `test_web_launch` 30 → 45, `test_web_read_api` 44 → 45, `test_release_docs` 21 → 24, `test_orchestration_task_branch` 22 → 26, `test_carrier_figures` 33 → 36, `test_web_hygiene` 48 (rows rewritten, none added), `test_web_provider_verbs` 18 (new) | each module's own `Ran`, and the same count from `unittest.TestLoader().loadTestsFromNames` |
| The authority's pin | unchanged: `2bdbf77`, sha256 `9e9abeb0…190116`, 4993 lines, `pins.verdict()` = `pinned` (`RD-515`) | `git show 2bdbf77:old_spec/acpgen_and_monitor.spec \| sha256sum` |
| The three usage forms | no form gave a value for any of the seven providers: source 1 unverified (one billable turn), source 2 absent on this machine, source 3 declined at load | `bridge.cli_reading` (not spawned), `bridge.disk_reading`, `views_json.detect_cli` (`RD-512`) |

## 15. The independent contributions to this attempt

Two generic subagents were dispatched, each given its role id, its scope and its
exact profile path in this worktree, and each instructed to read `AGENTS.md` and
that profile before acting. Both were read-only: neither wrote a file nor changed
git state.

### Tester verification contribution

Independently re-ran the eleven findings: **9 of 11 pass, `F3` partial, `F6` pass
with one contradicted cell.** `F1` (posted value `400`, `runs` unchanged, one
line), `F2` (`exit_status` in the sidecar; a status-2 child leaves the previous
catalogue and the reading time), `F4` (`check-ref-format` before the fetch and the
creation; ten shapes refused with no child; two real creations), `F5` (18 rows),
`F7` (`git diff c9d96be` on the two v2.5.0 files prints nothing), `F8`, `F9`
(every plant reddens in memory), `F10` (served `400` for four kind shapes, `200`
for `vibe`), `F11` all pass. `F3`'s gap - `executable_path` itself had no row -
is closed by three rows in `test_web_launch.ListingChildTests`. Its three new
defects are fixed: `N1` (a row that resolved the host's `opencode` and not its
plant - `catalogue_action` now takes the resolver and the row injects it), `N2`
(the register's `2045`/72 census cell - corrected to the measured `2091`/73,
`RD-516`), `N3` (`detect_cli("google")` searched `antigravity`, which no vendor
ships, while the installed client is `agy` - both names are searched now,
`RD-517`, `RS-445`). Its two minor observations are closed: the F6 tables state
home-relative paths (`P-1`), and the served-kind row asserts `400` rather than
"not 200".

### ITSO security review contribution

**Verdict: withheld, at `2bdbf77`, for this build's commit.** Blob re-measured
unchanged (`9e9abeb0…190116`, 4993 lines), so no re-pin. Two blocking items:
`P-1`, this attempt's new publication of the operator's absolute paths in two
carriers - **fixed in this commit** (both tables now state `~/.local/bin/...`) -
and `P-2`, the unavailability of a KEV, NVD or EPSS reading from this sandbox
(`RS-385`, `RS-448`), which no code change closes. Seven advisories: `A-1` (a
relative `PATH` entry resolves against the checkout - fixed, with a row,
`RS-446`), `A-2` (`nt` has no mode limb - carried, `RS-447`), `A-3` (a
`TimeoutExpired` from the new `git` child escaped as a traceback - fixed,
`SubprocessError` caught), `A-4` (the new refusal echoed the operand - fixed: one
fixed sentence on both tiers, with a row), `A-5` (the sidecar's `.tmp` is still
`O_CREAT|O_TRUNC` - carried, `IT-07`/`RS-424`), `A-6` and `A-7` (both fixed
above). It confirms three things sound: the closed catalogue kind on all three
tiers, the absolute resolution and permission limb, and the exit-status/previous
catalogue discipline; and it finds **no weakening** of `R-OG-8.1`'s closed set,
the confirm rule, or `R-A-58`…`R-A-62`.

### The review step's own contribution, re-read

`F1`…`F11` are the object of the two contributions above; nothing in either one
reopens a closed decision, an advisory or a withheld verdict (`RD-504`). The
withheld ITSO verdict is recorded as `RS-448`, not as a blocker: phase `dev`,
`agents/team_lead.md` rule 10.

## 16. Review-step decisions of the second attempt (`RD-518`…`RD-524`)

The `review` step reviewed head `936eadc` read-only against the approved plan,
with the `tester` and the `itso` verifying independently. Each row is the most
prudent reversible option of phase `dev`, with the question `prod` would have
asked; no question is returned (rule 10).

| ID | Choice | Reason | Question for the operator | Reservation |
| --- | --- | --- | --- | --- |
| RD-518 | The review returns `ok=false` on nine findings, `F12`…`F20` of [`run-054582fed0fe-review-2.md`](../plans/run-054582fed0fe-review-2.md) §4 | each is a defect the `implement` step can fix inside the approved plan, and each is an instance of a class the plan's §9 names: a served control with no effect or a wrong one, a pinned `*Check:*` limb the tree fails, a deliverable the plan names under an increment, a carrier that states something the tree denies, a row that cannot redden. A finding that is a closed decision, an advisory or a withheld verdict still blocks nothing (rule 10) and none of the nine is one | — | — |
| RD-519 | Five reservations already accepted in `dev` are **re-affirmed, not reopened**: `RS-424` (the sidecar hardening), `RS-441` (seven model-command rows), `RS-382` (conveyance, not enforcement), `RS-390` (the rendering) and `RS-409` (the gate verdict) | the standing rule: a result marked accepted in `dev` with reservations is closed, and a later step does not fail for it. The tester reports `RS-424` and `RS-441` as unmet plan checks; both are recorded, neither is raised. `F18` is a different defect in the same table - the *name*, not the number of rows | — | `RS-452`, `RS-453` re-affirmed |
| RD-520 | The ITSO's withheld verdict is recorded as `RS-449`, not as a blocker, and its two Medium code findings are carried as `F16` and `F14` because the `implement` step can fix them | rule 10: a withheld verdict is the security gate's own state and reopens at the next named commit; the findings themselves are defects and are treated as such. The gate is not borrowed to block a step it no longer blocks in `dev` | — | `RS-449` |
| RD-521 | The suite is read as `python3 -m unittest discover -s tests < /dev/null`, and four readings at this head are recorded with their provenance | `tests/` carries no `__init__.py`, so the plan's `-t .` form refuses its start directory (`RS-443`), and without the redirect the run blocks in `test_acpgen_selection.InteractiveTests`. Four readings agree on `Ran 2093` and drift by one row between `58/1/4`, `58/2/4` and `59/1/4`; the row that drifts is host- and order-dependent and green when its module runs alone | — | `RS-457` |
| RD-522 | `F12` and `F13` are blocking **on their class**, not on a missing status word: a served control whose effect never happens, and one whose effect destroys what it was meant to fill | the operator's first priority is "the Providers buttons do nothing"; shipping two more controls that do nothing or the wrong thing, through rows that assert a projection, is the class this release exists to close | — | — |
| RD-523 | `F20`'s ten unfalsifiable rows are **one** finding with one table, each row named with its fix | the class is the plan's §9 rows 3–5, and ten separate findings would read as ten independent mistakes rather than one pattern the first attempt's `F9` did not finish closing | — | — |
| RD-524 | This step writes the register, the review record and the contributions file, and no code and no spec byte; the task note is left to the documentalist | the note is the task-note owner's artifact, and its `§15` already carries the implement step's contributions; the two new records are the material it needs, and writing over its sections in a review step would put two writers on one document | — | — |

## 17. Reservations opened or re-affirmed by this step (`RS-449`…`RS-460`)

Owner and reopen condition on each; none blocks a step or the integration in
`dev`.

| Id | Finding | Owner | Reopen condition |
| --- | --- | --- | --- |
| RS-449 | The ITSO verdict at `2bdbf77` is **withheld** at this build's commit: CISA KEV and the GitHub Advisory Database refused this sandbox at 15:07:25Z, NVD stopped answering after six queries, and NVD, OSV and EPSS **were** reached (scores and stamps in the contribution). One new dependency finding, `CVE-2026-145817` on the admitted `setuptools>=84.1.0` build range, is recorded Low-with-evidence: build-time only, no exclusion configuration in this tree, no fixed release to move to | ITSO and operator | a KEV and GHSA reading at `936eadc`, or a time-bound acceptance through the primary thread; a setuptools release naming the fix |
| RS-450 | `R-A-59` and §2 call the load-time CLI source "uncredentialed" while `claude -p /usage` is a billable, authenticated turn (`bridge.py:207-215`, `:1265-1303`); `bridge.py:617`'s "bounded to the two sources that spend nothing" is false as written (`RS-420`, `IT-05`) | spec_specialist | the source moves behind the click, or `R-A-63` lands, or the spend is decided |
| RS-451 | §2 (`spec:298-300`) and `views.py:102-116`'s docstring still claim the questions block masks "only the characters that can reorder a row"; printable RTL letters and combining marks print as themselves (`RS-422`, `IT-21`) | spec_specialist | `R-A-64` lands and §2 is corrected, or those code points are masked |
| RS-452 | The plan's `W4` sidecar hardening is undelivered: `O_CREAT\|O_TRUNC` on a predictable `.tmp`, `communicate()` unbounded, the read inline with no cap, and the sidecar inside the state root (`RS-424`, `IT-07`…`IT-09`) - re-affirmed, not raised (`RD-519`) | developer | the limbs land or the plan is amended |
| RS-453 | `PROVIDER_MODEL_COMMANDS` still carries seven rows and "Test" spawns six subcommands no installed client documents (`RD-513`, `RS-441`) - re-affirmed, not raised | developer | a measured listing command per provider, or the clause amended |
| RS-454 | A console-side choice's `audit` row records `provider:use` / `provider:mode` with no target and no value, and the schema offers no column to carry them (`IT-24`) | architect and developer | a `target` column enters `audit`, or `R-A-67` lands |
| RS-455 | The launch tier's branch predicate is weaker than `delivery.py`'s (`-x` reaches the child's `argparse` and the caller gets `500`), and `git check-ref-format --branch` runs for explicit names only and fails open on `OSError` (`IT-22`, `IT-23`) | developer | the next `R-A-61` pass |
| RS-456 | The note's census table names 45 of 73 modules, omits every module red on this host, and its `OK` token is compared with a `def test_` count rather than a result (`RS-436`, `F20`) | documentalist and tester | the table names its coverage and its `OK` is measured, or it stops calling itself a census |
| RS-457 | The host's whole-discovery profile drifts by one row between runs (`58/1/4`, `58/2/4`, `59/1/4` at `Ran 2093`); the row that drifts lands in a different module each time and that module is green alone, on a runtime directory that accumulates `AF_UNIX` endpoints | tester | a reading on the gate interpreter, or a portable-environment row |
| RS-458 | One operator-absolute worktree path enters the range: `docs/plans/run-054582fed0fe-plan.md:36` states `/mnt/c/DEV/AcpGenerator` in a measured row (`ITSO`, Low) | documentalist | the next carrier that needs a worktree row states a relative path |
| RS-459 | `sqlite3` on this host is **3.54.1**, which meets `RS-386`'s reopen condition (`≥ 3.54.0`); no code change is needed and none was made | operator | the operand re-measured on the gate host; the reservation closes there |
| RS-460 | Plan `W2`'s three limbs have no row and no code naming them: the card's six zones in their designed order, each confirm sentence asserted verbatim, and focus returning to the trigger (`app.js` returns focus but nothing drives it) | tester | a script-capable harness, or the operator's hands-on preview |

## 18. The readings of this step

| Reading | Figure | Provenance |
| --- | --- | --- |
| Head `936eadc`, the tester's two whole-discovery runs | `Ran 2093`, `FAILED (failures=58, errors=1, skipped=4)`, 242.8 s and 239.3 s | `python3 -m unittest discover -s tests < /dev/null`, Linux over 9p, CPython 3.14.10 |
| Head `936eadc`, this step's two runs | `Ran 2093`, `FAILED (failures=58, errors=2, skipped=4)` 237.3 s; `FAILED (failures=59, errors=1, skipped=4)` 235.8 s | same command, overlapping the tester's; the extra row is host- and order-dependent (`RS-457`) |
| Base `c9d96be` | `Ran 1957`, `FAILED (failures=58, errors=1, skipped=4)` | the register's §14, module-level re-measured from `git archive c9d96be` by the tester |
| The modules the diff moves, together | 153 `OK` (`test_web_launch` 45, `test_web_controls` 19, `test_web_provider_verbs` 18, `test_web_read_api` 45, `test_orchestration_task_branch` 26) and 209 `OK` (`test_web_usage` 51, `test_web_hygiene` 48, `test_web_providers` 34, `test_orchestration_choices` 31, `test_orchestration_questions` 45) | run at this head, this step and the tester |
| The gate modules | 23 + 44 + 36 + 3 + 24 + 7 = 137 `OK` | `test_spec_blob_pin`, `test_spec_truthup`, `test_carrier_figures`, `test_v250_floor`, `test_release_docs`, `test_orchestration_module_manifest` |
| The authority's pin | unchanged: `2bdbf77`, sha256 `9e9abeb0…190116`, 4993 lines, `pins.verdict()` = `pinned`; the fix commit writes no byte under `spec/` or `old_spec/` | `git show 2bdbf77:old_spec/acpgen_and_monitor.spec \| sha256sum` and `\| wc -l`, on the committed text, by both roles |
| The working texts | `spec/orchestrator_gui.md` 850 lines, `spec/orchestrator_gui.fr.md` 762 lines | `wc -l`; the register's §9 figures reproduce and the first review's `RS-437` reading closes |
| The carriers' anchors | the note and the release document carry **0** `path:line` anchors; the register 10, `CHANGELOG` 3 | `grep -oE '[A-Za-z0-9_./-]+\.(py\|md\|spec\|json\|css\|js):[0-9]+'`; `CitationAnchorTests` aggregates over seven documents, so the §9 citation sweep covers neither new carrier (`F20`) |

## 19. The independent contributions to this step

Two generic subagents were dispatched, each given its role id, its scope and its
exact profile path in this worktree, and each instructed to read `AGENTS.md` and
that profile before acting. Both were read-only: neither wrote a file in the
repository, neither changed git state, and both kept their scratch outside the
tree.

| Role | Contribution |
| --- | --- |
| `tester` | The eleven findings re-run against mutants applied independently in a copy of the tree - each reddens; `Ran 2093` twice with the module-level base comparison showing no attributable regression; a hand probe of every plan §5 acceptance check; six new defects (`D-A`…`D-F`, carried as `F12`…`F16`); ten unfalsifiable rows; seven missing-evidence rows; and an explicit Not Tested list (the rendering, the browser behaviours, the gate interpreter, the vendor CLIs) |
| `itso` | The blob re-pin record; the clause set judged item by item against the `S1-49` blob; six code findings (`IT-19`…`IT-24`, three Medium); eight residual risks re-measured; the privacy record (`P-1` closed, no secret in the diff, one worktree path); six things verified sound with their evidence; a consultation record with stamps and one new dependency finding; the **withheld** verdict with four reasons; and five pieces of normative wording (`R-A-63`…`R-A-67`) for the `spec_specialist` |

Both contributions are recorded as delivered in
[`run-054582fed0fe-contributions-2.md`](../plans/run-054582fed0fe-contributions-2.md)
for the task-note owner.

## 20. Implement-step decisions of the third attempt (`RD-525`…`RD-533`)

The review of the second attempt (`RF-23` = `F12`…`F20`) closed `F1`…`F11` and
refused nine findings. This step implements those nine inside the approved plan:
no increment is renumbered, no scope is added, and the review's own rows are the
object. Phase `dev`, `agents/team_lead.md` rule 10: every choice below is the most
prudent reversible option, and none is a question for the operator.

| ID | Choice | Reason | Question for the operator | Reservation |
| --- | --- | --- | --- | --- |
| RD-525 | `F12` and `F13` are fixed at the tier boundary, in `orchestration/web/server.py`, and each gets a **served** row driven through the HTTP route with the service call patched | the value was dropped where the request is built, so a row on `bridge.launch` or on `app.js` could not have seen it; the row asserts the request the tier *sends*, and the plant that removes the forwarding line was run once and reddens it | — | — |
| RD-526 | `F14` separates **five** listing outcomes, and an answer with no model in it counts as a failed read | "no command" and "a read that failed" both answer no list; treating an empty successful answer as a measurement is what let a Refresh blank `['large-1']`, so the prudent reversible choice keeps the previous catalogue and records the reason | Should an agent that genuinely lists zero models be able to erase a previous catalogue? | RS-461 |
| RD-527 | `F15`'s capability is the one proxy this tree measures: a client whose own command line selects a model (`MODEL_ARGUMENT`). One literal, one function, one row asserting the two sets equal in both directions | the clause asks the builder to verify the limb per installed client, which is unavailable here; the pair was and remains **conveyed**, never enforced (`RS-382`), so the disabled limb is the honest half | Should a client that cannot receive a pair be refused, or accepted as conveyed-only? | RS-462 |
| RD-528 | `F16`: one resolver (`spawnable_executable`) for every child of the tier, and `git` receives the console's allowlist plus `GIT_TERMINAL_PROMPT` | the probe ran on every `/providers` load, so a `claude` in the operator's checkout was executable; the closed environment is the shape `R-OG-11.3`/`L13` already require of every other child | Does the delivery need `GIT_AUTHOR_*` or a credential helper in its environment? | RS-463 |
| RD-529 | `F17`: the design corpus moves in the same commit as the code, including two `docs/design/README.md` cells the move falsified | a corpus that its own commands refute is the class `F17` names; the README cells were falsified by the same edit, so leaving them would have created the next finding | — | RS-464 |
| RD-530 | `F18`: `views_json.PROVIDER_EXECUTABLES` is the one literal; detection aliases and both argv tables derive from it; one row asserts the equality per card in both directions | the Google card read "installed" through `agy` while its "Test" spawned `antigravity`; a third table moved alone is the same defect, so the derivation replaces the comparison | — | — |
| RD-531 | `F20`'s ten rows gain one paired control each, and the two figures that had no row (the seven-provider usage table, the per-document citation) gain one | a check that cannot redden is the class the plan's §9 rows 3–5 name; the plants run the **shipped** function, never an inline copy | — | — |
| RD-532 | `F19`'s two false claims are corrected in the carriers, not in the code: the note states the invocation `test_orchestration_delivery` passes under, and the release document attributes `R-OG-20.7` to the two modules that carry its rows | the tree is right and the prose was wrong; `RS-395` stays open because the standalone failure is a pre-existing import-path defect (`RD-470`) | — | RS-395 |
| RD-533 | The suite is re-measured at the new head and every figure states its provenance; `SUITE_FLOOR` stays `1959` and the release's verdict stays **owed** | the gate interpreter is not reachable from this sandbox (`RS-400`), so no new floor may be claimed; a census is labelled a census | — | RS-400 |

## 21. Reservations opened by this step (`RS-461`…`RS-465`)

| Id | Finding | Owner | Reopen condition |
| --- | --- | --- | --- |
| RS-461 | An agent's successful listing that names no model is read as a failed read, so a client whose catalogue is genuinely empty cannot erase a previous reading (`RD-526`) | developer | an agent ships a listing command that answers an empty list on purpose |
| RS-462 | The incapable-client limb is decided by a proxy - a client whose command line selects a model - and no vendor was verified per installed client (`RD-527`) | developer | a client exposes per-subagent model selection, or a vendor documents one |
| RS-463 | The delivery's `git` child receives the console allowlist, so `GIT_AUTHOR_*`, `GIT_SSH_COMMAND` and a credential helper in the parent's environment are not handed to it (`RD-528`) | ITSO | a delivery on a host whose identity lives only in its environment |
| RS-464 | `docs/design/interaction-guidelines.md` §6.1 still quotes five stale `app.js` line numbers for the web-action sentences - the same class as `F17`, outside the two sentences the finding names | documentalist | the next carrier pass that touches that section |
| RS-465 | The two served `F12`/`F13` rows run through the real route with `orchestration.web.client.request` patched, so what they prove is the tier's own request and reply shaping, not a socket round trip (`RS-276`) | tester | the endpoint family this interpreter lacks (`AF_UNIX`) or a browser harness |

## 22. The readings of this step

Every figure states its host, its interpreter and its filesystem (`RD-481`); this
step changed no byte under `spec/` or `old_spec/`, so the pin is the one `W1b`
recorded and no ITSO verdict is re-issued by this step.

| Reading | Figure | Provenance |
| --- | --- | --- |
| The whole discovery at this step's head | `Ran 2115`, `FAILED (failures=58, errors=1, skipped=4)`, 209.3 s | `python3 -m unittest discover -s tests < /dev/null`, Linux over 9p (`6.18.33.2-microsoft-standard-WSL2`), CPython 3.14.10, `sqlite3` 3.54.1 - a **census**, never the release's verdict (`RS-400`) |
| The base `c9d96be` | `Ran 1957`, `FAILED (failures=58, errors=1, skipped=4)` | the register's §14, re-measured module by module from `git archive c9d96be` |
| The head of the second attempt, `936eadc` | `Ran 2093`, `FAILED (failures=58, errors=1, skipped=4)`, 242.8 s and 239.3 s | §18 of this register |
| **The delta** | **+22 rows and no new red**: the 59 red rows are the nine host-limited ones the base carries (no Oracle driver, mode bits read `777`, no `AF_UNIX`, no `DISPLAY`), and no module this step touched is among them | the failing-row list of the census, module by module |
| The gate modules | 23 + 44 + 40 + 3 + 24 + 7 = **141** `OK` | `test_spec_blob_pin` 23, `test_spec_truthup` 44, `test_carrier_figures` 40, `test_v250_floor` 3, `test_release_docs` 24, `test_orchestration_module_manifest` 7, run by name at this head |
| The modules this step moves | `test_carrier_figures` 36 → **40**, `test_orchestration_choices` 31 → **33**, `test_orchestration_task_branch` 26 → **32**, `test_web_launch` 45 → **51**, `test_web_usage` 51 → **55** | `python3 -m unittest tests.<module>`, each `OK`; the same numbers are what `test_carrier_figures` collects, so the carriers cannot state another |
| The modules the F17 pass re-measured | `test_design_asbuilt` 31, `test_design_checklist` 52, `test_web_launch` + `test_web_controls` = 70 (the as-built record stated 29) | `python3 -m unittest`, and the corpus rows themselves |
| The authority's pin | unchanged: `2bdbf77`, sha256 `9e9abeb0…190116`, 4993 lines, `pins.verdict()` = `pinned` | the committed text; this step writes no byte under `spec/` or `old_spec/` |
| The working texts | `spec/orchestrator_gui.md` 850 lines, `spec/orchestrator_gui.fr.md` 762 lines | `wc -l`, unchanged by this step |
| The carriers' anchors | the four counts are **regenerated**, not restated here: `tests/test_carrier_figures.AnchorCountTests` measures them on the four documents and compares them with the register's own regenerated row (§37), so this cell states no count a row does not reproduce (`F22` limb (d), `RS-481`) | `CitationAnchorTests` resolves every anchor and requires at least one per document; `AnchorCountTests` measures the four counts |
| The design corpus | `as-built/launch-surface.md` at `server.py:744/:839/:893/:920` (was `:670/:722/:744/:767`); the inventory 39 → **42** names, `COMPONENT_NAMES` 40 → **42** | the corpus' own commands, `tests.test_design_asbuilt` 31 `OK`, `tests.test_design_checklist` 52 `OK` |

### The one plant this step ran to prove a served row

`F12`'s row was run once against the tree with the forwarding line removed from
`orchestration/web/server.py` (`request["branch"] = payload.get("branch")`): it
reddens as `KeyError: 'branch'`, and the file was restored from a copy taken
before the plant. `F13`'s row was run the same way with `"catalogue"` cut from the
forwarded key tuple: it reddens as `KeyError: 'catalogue'`. Neither plant is
committed; both are named here so the tester can rebuild them (`F20`'s class).

## 23. Review-step decisions of the third attempt (`RD-534`…`RD-539`)

Phase `dev` (`agents/team_lead.md` rule 10): nothing below is a question for the
operator, and none of it is a decision, an advisory or a withheld verdict. The
review returned `F21`…`F23` because each is a **defect the implement step can fix
inside the approved plan**; a defect that implement can fix still fails review
(`agents/team_lead.md` rule 10, and the plan-review note's own sentence).

| ID | Choice | Reason | Question for the operator | Reservation |
| --- | --- | --- | --- | --- |
| RD-534 | `F21` (the catalogue Refresh measures the first agent, not the step's chosen one) is returned as a **blocking** finding, not recorded as a reservation | the defect is `W5`'s own control and the plan's own clause (`R-OG-20.5`); the `22.4` census sees the button as bound because it is, so a reservation would close a clause whose Check passes while its sentence fails | Is "Refresh models" meant to re-read the step's chosen agent, or the console's default agent? | RS-477 |
| RD-535 | `F22` (three row claims of this attempt do not redden for the fix they certify, and §22's anchor counts are not the tree's) is returned as a **blocking** finding with the row-level fix named | the note states that every named row reddens when its fix is removed; four reviews have treated a carrier sentence the tree denies as blocking, and this is the same class one attempt later; the anchor counts are the same class on a figure | — | RS-478 |
| RD-536 | `F23` (a `LISTING_FAILED` child that never answered is reported with the empty-answer sentence) is returned as a **minor** defect to fix in the same pass | `R-A-62` asks the recorded reason to name why, and the card renders that sentence; the fix is one sentence per outcome and one row each | Should a failed read and an agent with genuinely no models read differently on the card? | RS-479 |
| RD-537 | The ITSO verdict stays **withheld** at the pin `2bdbf77`; this step writes no byte under `spec/` or `old_spec/`, so the pin is unchanged and no verdict is re-issued | a verdict binds to a blob (`AGENTS.md`, "Standing blob-pin rule"); re-issuing one at an unchanged blob would invent a review that did not happen | — | RS-466 |
| RD-538 | The tester's clone venue (`/var/tmp/t054582/`) is accepted as the base for the base-vs-head comparison, and every figure states its venue | `git archive` copies cannot run the rows that read history (`test_release_docs` → `git show`), so an archive-only comparison would report a venue artefact as a failure | — | RS-480 |
| RD-539 | The ITSO's three Medium findings (`IT-01`…`IT-03`) are recorded as reservations with owners and reopen conditions, not returned as findings | none is a defect the implement step introduced: `IT-01` is the documented `BLK-POSIX-MODE` limit, `IT-02` is the resolve-then-exec window the plan asked for, `IT-03` is a pre-existing sidecar primitive the range did not touch | — | RS-469 |

## 24. Reservations opened by this step (`RS-466`…`RS-481`)

| Id | Finding | Owner | Reopen condition |
| --- | --- | --- | --- |
| RS-466 | The ITSO verdict is **owed** at the blob `2bdbf77` (`9e9abeb0…190116`, 4993 lines) and is withheld here; no earlier verdict carries over (`RD-537`) | itso | the next `spec/` write, or `prod` |
| RS-467 | `F12`'s note row names three rows; two of them prove the shared refusal sentence of `R-OG-21.2`, not the forwarded field, and stay green under the `F12` plant | documentalist | the next carrier pass that touches that row |
| RS-468 | The `F15` command-line row reddens by hanging (a real run starts, over 60 s) rather than by one assertion | tester | the row is moved behind a spawn stub |
| RS-469 | `_spawnable`'s writability limb returns `True` for every regular file where `os.name == "nt"`, so `F16`'s permission guard is inert on the platform the console ships on (`IT-01`) | developer | the next release, or the first non-Windows deployment |
| RS-470 | The resolver names an absolute path and then execs by path: a stat-then-exec window remains, and `executable_path` always searches `~/.local/bin`, `/usr/local/bin`, `/opt/homebrew/bin` (`IT-02`) | developer | any change to `executable_path`'s directory list |
| RS-471 | `write_json_owner_only` writes through a fixed `.tmp` name without `O_EXCL`/`O_NOFOLLOW`, and its `chmod` is inert on the 9p mount the default root lives on (`IT-03`) | developer | the next release |
| RS-472 | A child's whole stdout is buffered with no byte cap, and no cap bounds the number or length of catalogue models (`IT-04`) | developer | the next release |
| RS-473 | Four spawn seams stay bare-name (`backends.py` agent child, `acpgen`, `powershell`/`ps`, `taskkill`) while the new docstrings say "every child of the tier" (`IT-05`) | developer | the next release |
| RS-474 | The sandbox's `git` seam passes `minimal_env()` and not `git_environment()`, so it carries no `GIT_TERMINAL_PROMPT`; both seams still let `~/.gitconfig` run a credential helper (`IT-06`) | developer | any new git child |
| RS-475 | `docs/plans/run-054582fed0fe-contributions-2.md` carries the operator's home directory twice; `RS-458` covers one other carrier only (`IT-07`) | documentalist | the next carrier pass |
| RS-476 | This step's own contributions carrier redacts the operator's home directory to `~/`; the delivered text is otherwise verbatim | documentalist | the next carrier pass |
| RS-477 | "Refresh models" acts on the console's first agent rather than the step's chosen one (`F21`, `RD-534`); the two-kind paired row does not exist | developer | the row is added |
| RS-478 | Three row claims of the third attempt do not redden for the fix they certify (`F22`, `RD-535`): `F16`'s probe and git rows (module-wide resolver patch), `F17`'s as-built figures, `F19`'s two sentences | developer | the rows are re-anchored |
| RS-479 | A failed read whose child never answered renders the empty-answer sentence (`F23`, `RD-536`) | developer | one sentence per outcome exists |
| RS-480 | The base comparison rests on a clone venue for the three history-dependent modules; an archive-only copy cannot run them (`RD-538`) | tester | a runner that carries history in its copy |
| RS-481 | §22's anchor row states `45` / `8` / `15` / `15` for the note, the release, `CHANGELOG` and this register; the suite's own pattern measures `29` / `8` / `17` / `13`, so three figures are wrong in the table that certifies the anchor work (`F22` limb (d)) | documentalist | a row regenerates the four counts, as the census and the usage table have one |

## 25. The readings of this step

Every figure states its host, its interpreter and its filesystem (`RD-481`); this
step changed no byte under `spec/` or `old_spec/`, so the pin is the one `W1b`
recorded and no ITSO verdict is re-issued by this step.

| Reading | Figure | Provenance |
| --- | --- | --- |
| The whole discovery at this step's head `1bf8b33` | `Ran 2115`, `FAILED (failures=58, errors=1, skipped=4)`, 245.1 s | `python3 -m unittest discover -s tests < /dev/null`, Linux over 9p (`6.18.33.2-microsoft-standard-WSL2`), CPython 3.14.10, `sqlite3` 3.54.1 - a **census**, never the release's verdict (`RS-400`) |
| The second attempt `936eadc` | `Ran 2093`, same `58 F + 1 E + 4 S` | §18 of this register |
| The base `c9d96be` | `Ran 1957`, same `58 F + 1 E + 4 S` | §14 of this register, re-measured module by module |
| **The delta** | **+22 rows, no new red** | the failing-row list, module by module: the 59 red rows are the nine host-limited families and no touched module is among them |
| The gate modules | 23 + 44 + 40 + 3 + 24 + 7 = **141** `OK` | run by name at this head |
| The census table of the note | **45 of 45 rows** equal, count and verdict | `python3 -m unittest tests.<module> < /dev/null`, one process per module; the console re-ran 23, the tester all 45 |
| `test_web_security` + `test_web_gate` + `test_web_server` together | base `Ran 127`, `FAILED (failures=23)`; head `Ran 127`, `FAILED (failures=20)` | the same three modules, same command, base from `git archive c9d96be` - three fewer reds, none added |
| The authority's pin | unchanged: `2bdbf77`, sha256 `9e9abeb0…190116`, 4993 lines, `pins.verdict()` = `pinned` | the committed text, re-measured with `git show` |
| The working texts | `spec/orchestrator_gui.md` 850 lines, `spec/orchestrator_gui.fr.md` 762 lines | `wc -l`, unchanged by this step |
| The carriers' anchors | every `path:line` resolves; the counts are the note **29**, the release **8**, `CHANGELOG` **17**, this register **13** - not the `45`/`8`/`15`/`15` §22 states | the suite's own pattern `[\w/]+\.py:(?:\d+)(?:-\d+)?`, applied to each document at this head; the twelve opened by hand resolve to the sentence they are cited for (`F22` limb (d), `RS-481`) |
| The rendered launch page | five `Refresh models` buttons, each `data-name="vibe"`, `data-route="/api/catalogue/vibe/action"`, beside five agent selects offering `vibe` and `codex` | `server.render_launch_page(...)`, grepped for the button and the selects (`F21`) |

### The seven plants this step ran, in copies outside the worktree

| Plant | Reverts | Result |
| --- | --- | --- |
| `request["branch"] = payload.get("branch")` → `pass` | `F12` | `LaunchFieldTests` `FAILED (errors=1)`, `KeyError: 'branch'` |
| `"catalogue"` cut from the reply key tuple | `F13` | `CatalogueTests` `FAILED (errors=1)` |
| `if outcome in (LISTING_STATUS, LISTING_FAILED, LISTING_UNRESOLVED)` → `(LISTING_STATUS,)` | `F14` | `ListingChildTests` `FAILED (failures=3)` |
| `role_pair_refusal` → always refuse nothing | `F15` | the form row and the resolver row redden; the `main()` row hangs (`RS-468`) |
| `spawnable_executable` → `return name` | `F16` | `ProbeEnvironmentTests` `FAILED (failures=1)` - the shadowing-stub row only |
| `PROVIDER_MODEL_COMMANDS["google"]` → `("antigravity","models")` | `F18` | `test_web_usage` `FAILED (failures=1)` |
| the as-built record back to `670:` and `Ran 29` | `F17` | `test_design_asbuilt` **`OK`** - unguarded (`F22`) |

No plant is committed; each was applied to a `git archive HEAD` copy outside the
repository, and this worktree's `git status --porcelain` was empty before and
after (`F20`'s class, `RD-531`).

## 26. Validate-step decisions (`RD-540`…`RD-545`)

This step validated every approved acceptance criterion against evidence it
measured itself (`docs/plans/run-054582fed0fe-validate.md`), with the `tester` and
`documentalist` profiles consulted read-only. Phase `dev`,
`agents/team_lead.md` rule 10.

| ID | Choice | Reason | Question for the operator | Reservation |
| --- | --- | --- | --- | --- |
| RD-540 | The release **fails validation** for four increments — `W4`, `W5`, `W8`, `W10` — and the console continues with `implement`; it does **not** fail for the owed gate-interpreter verdict, the withheld ITSO verdict, the floor at `Ran 1959` or any open reservation | each of the four has an acceptance criterion whose evidence is a defect a fix inside the plan closes (`F21`, `F23`, the two unjoined `Check`s, `F22`), and "a defect that implement can fix still fails review"; a withheld verdict and an owed figure are closed in `dev` by rule 10 | — | RS-466, RS-409 |
| RD-541 | `F21` is fixed at the render **and** at the action: each step's datalist is its own agent's, and the button's kind is derived from the step's own select at action time; the paired row uses two kinds with distinct catalogues | measured here: the served page carries the first agent's models in all five datalists and `data-name="vibe"` on all five buttons, so the defect is broader than the click path the review named | — | RS-477 |
| RD-542 | `F22`'s three claims are narrowed to what a row proves, and the four anchor counts gain a **regenerating row** rather than a corrected literal | a corrected literal drifts on the next carrier edit, which is the class plan §9 row 1 names; the census and the usage table already show the shape | — | RS-481 |
| RD-543 | This step corrects `F21`'s citation in its own record (`server.py:803-804`, where the review's `:795` resolves to the role-option line) and does not rewrite the review step's carrier | a step may not rewrite another step's record; the corrected anchor travels in the validate record and in the implement row | — | RS-482 |
| RD-544 | The `tester`'s two new findings — the unguarded `begin_task_branch` and `R-OG-17.1`'s unjoined render and missing timer row — join the returned list as `W8`'s and `W4`'s own acceptance gap, not as new increments | both are the plan's own `§5` checks for increments already delivered, and no scope is added | — | RS-485, RS-486 |
| RD-545 | The task note's missing "how to try them" and the operator-decision tally are `W10`'s acceptance items, not a new increment | both are written into `W10` by the reviewed plan and by `AGENTS.md`, so `W10` is re-delivered rather than extended | — | RS-487 |

## 27. Reservations opened by the validate step (`RS-482`…`RS-488`)

| ID | Reservation | Owner | Reopen condition |
| --- | --- | --- | --- |
| RS-482 | The review record's `F21` anchor `orchestration/web/server.py:795` resolves to `role_agents[0][1] if role_agents` at both `1bf8b33` and this head; the finding's line is `:803-804` (the same class as plan §9 row 2) | documentalist | the next carrier pass that sweeps the review records |
| RS-483 | The `R-OG-22.1` census is a **binding** census, not a targeting one: a bound control naming the wrong entity stays green, which is why `F21` survived it | tester | a clause needs "as expected" → the census compares the control's operand with the page state it belongs to |
| RS-484 | `R-OG-22.1`'s "clicked against a stub service" and `R-OG-22.2`'s "every click shows a message" are asserted on the service and on the script, never driven; no JS engine exists on this host | tester | a browser or JS runner in the gate |
| RS-485 | `R-OG-17.1`'s joined limb (a stub CLI's percentages visible after **one** load with no click) and its "no timer fires" limb have no row; the numbers reach the page on the following load | developer | the two rows exist, or the `Check` states the two-load behaviour |
| RS-486 | `R-OG-21.1`'s console wiring is unguarded: `__main__.py:617` `begin_task_branch`, called at `:909` and `:936`, is referenced by no test, and no test runs `git init` | developer | a row drives the console's own call against a stub repository |
| RS-487 | The task note carries no "how to try them" (`AGENTS.md` requires it of the task note) and `docs/README.md` does not index `v2.6.0` | documentalist | `W10`'s carrier pass lands both |
| RS-488 | `test_static_scans` runs only as `cd tests && python3 -m unittest test_static_scans` and offers no package-name invocation; the release's gate table states its 16 `OK` without naming the command (`RS-395`'s class, new module) | documentalist | every gate figure states the command it was read with |

## 28. The readings of this step

Every figure states its host, interpreter and filesystem (`RD-481`). No byte under
`spec/` or `old_spec/` moved, so the pin is the one `W1b` recorded.

| Reading | Figure | Provenance |
| --- | --- | --- |
| The whole discovery at `5459f11` | `Ran 2115`, `FAILED (failures=58, errors=1, skipped=4)`, 239.2 s — no new red against the review's reading at `1bf8b33` | `python3 -m unittest discover -s tests < /dev/null`, Linux over 9p, CPython 3.14.10, `sqlite3` 3.54.1; a **census**, never the release's verdict (`RS-400`) |
| The gate modules | 23 + 44 + 40 + 3 + 24 + 7 + 6 = **147** `OK`, and `test_static_scans` **16** `OK` under its own invocation | run by name at this head |
| The 20 modules of the delivered scope | **651** rows, every module `OK`, each count equal to the note's census | `python3 -m unittest tests.<module>`, one process per module |
| The authority's pin | unchanged: `2bdbf77`, sha256 `9e9abeb0…190116`, 4993 lines, `pins.verdict()` = `pinned` | `git show 2bdbf77:… \| sha256sum` and `\| wc -l`, against `pins.py:31-33` |
| The carriers' anchors | the note **29**, the release **8**, `CHANGELOG` **17**, this register **13**, every one resolving — not the `45`/`8`/`15`/`15` §22 states (`F22`) | the suite's own pattern, applied per document at this head |
| The stylesheet | 0 `nowrap`, 0 `ellipsis`, 1 `overflow-x` carrier (`main`, `auto`), 4 `overflow-wrap: anywhere`, no width above 320 px | `orchestration/web/assets/app.css`, scanned in this step |
| The rendered `/launch` | 5 `Refresh models` buttons each `data-name="vibe"`, 5 datalists carrying vibe's models, 1 `<details>` with no `open`, `id="launch-branch"` present | `server.render_launch_page(...)` in process with two sidecars in a temporary root |

### The three plants this step ran, in copies outside the worktree

| Plant | Reverts | Result |
| --- | --- | --- |
| the as-built record's `670:def render_launch_page` and `Ran 29` | `F17` | `test_design_asbuilt` 31 `OK` — unguarded (`F22`) |
| the note's delivery row and the release's `R-OG-20.7` attribution | `F19` | `test_carrier_figures` 40 `OK` — unguarded (`F22`) |
| `spawnable_executable` → `return name` | `F16` | `test_web_usage` + `test_orchestration_task_branch` `Ran 87`, `FAILED (failures=1)` — one row of six (`F22`) |

No plant is committed; each ran on a `git archive HEAD` copy under `/tmp`, and
this worktree's `git status --porcelain` was empty before and after.

## Reservation accepted by the console: review

Accepted in dev with reservations after 2 returns:
F12..F20 closed as defects (verified by re-reading the rows and by reverting each fix in a copy; census at 2115 with the base's 58F/1E/4S, no regression, pin re-measured at 2bdbf77). Three findings block, all fixable inside the plan: F21 the catalogue Refresh measures the first agent instead of the step's chosen one; F22 three of the attempt's own row claims do not redden when their fix is removed and the register's anchor counts 45/8/15/15 measure 29/8/17/13; F23 a child that never answered is reported with the empty-answer sentence. Tester and ITSO contributions recorded in docs/plans/run-054582fed0fe-contributions-3.md; ITSO verdict withheld with seven reservations. Committed c5d623f.

## 29. Implement-step decisions of the fourth attempt (`RD-546`…`RD-557`)

The console returned this run to `implement` with four increments owing acceptance
evidence, per §1 of the validation record: no scope is added, one defect per
increment is closed, and every residue is a reservation with an owner.

| ID | Decision | Reason | The question `prod` would have asked | Reservation |
| --- | --- | --- | --- | --- |
| RD-546 | `F21` is fixed at the render **and** at the action: `views_json.step_agent()` resolves the agent one step shows, `render_launch_page(step_agents=…)` derives that step's catalogue, reading time, `data-agent`, `data-name` and `data-route` from it, and `app.js`'s `retargetCatalogue()` keeps the button on the agent a person picks | the served body carried the first agent's models in all five datalists, so the defect was wider than the click path the review named; a step whose picker shows `codex` must never offer another agent's list | Should the form remember each step's agent across loads? | RS-489 |
| RD-547 | `step_agents` is a **seam** the handler passes empty, driven by a test, exactly as `create_task_branch(git_fn=…)` is in this module | no page is re-rendered with a decided per-step choice in this cycle, so a caller would be invented; the seam is the shape the plan's own vocabulary already uses | Does the launch form pre-fill from a previous run's choices? | RS-489 |
| RD-548 | `F23` is fixed by splitting the outcome **words**, not by rewriting `R-A-62`: seven outcomes, three distinct sentences for the three list-less failures | the authority names no outcome constant, so the amendment set does not move, the blob stays `2bdbf77`, no re-pin and no ITSO re-verdict is triggered | Should a spawn that raised and a child that never answered read differently too? | RS-491 |
| RD-549 | `F22`'s four claims each gain a row that drives the **shipped** function: `ShippedResolverTests`, `ConsoleWiringTests`, `FigureClaimTests`, `AttributionTests`, `AnchorCountTests` | a claim a row cannot redden is a claim the carriers may not make (plan §9 row 3); each of the four had exactly that shape | none | RS-490, RS-493 |
| RD-550 | The four anchor counts are **regenerated by a row** and §22's cell stops restating them | `RD-542`; a corrected literal drifts on the next carrier edit, which is the class the validation measured | none | RS-481 (closed) |
| RD-551 | The as-built record is re-measured in **full** - fourteen `server.py` anchors, two `app.js` anchors and the `Ran N` figure - because this attempt's own fix moved the render | `F17` was a record whose figures were asserted twice and re-derived never; a partial pass would leave the same class behind, and `FigureClaimTests` now fails on any anchor it cannot read back | Should the record's quoted timings be regenerated too? | RS-492 |
| RD-552 | The task note gains "How to try them" (six runnable commands, no credential, no live store) and the note tallies the operator's eight decisions **1 applied, 3 carried, 3 recorded, 1 not applicable** - the figure the release document states too | `AGENTS.md` requires the note to state how to try the changes, and the plan's `W10` requires the tally; a counted claim is falsifiable, a summary is not. The plan's own wording, `5 applied / 3 recorded`, is the figure the note **departs from**: three of the eight are carried exactly as the operator left them and one - an earlier plan's approval - is not applicable, so the plan's pair could not describe the delivered classification (`F25`) | Is a carried decision "applied" for the release's purposes? | — |
| RD-553 | `W4`'s two limbs are closed by two rows: the read a load starts rendered by the page, and a scan proving no timer sits in the load-path function | `R-OG-17.1`'s `Check` is one sentence about two halves, and each half had rows while the join had none | Should the page re-read on a timer when the tab is idle? | RS-485 (closed) |
| RD-554 | `W8`'s console wiring is closed by `ConsoleWiringTests`, which drives `main()` on a stub repository with a stub delivery module - no `git init`, no network, no child | `begin_task_branch` was referenced by no test, so neutering it left 115 rows green; a stubbed delivery module is the only hermetic way to prove the wiring, and the real child is proved by `GitChildTests` | none | RS-486 (closed) |
| RD-555 | The thirteen increments stand; the four completed ones are **not** renumbered and no new increment is added | `RD-540`'s list is what this step closes; a renumbering would break every carrier that names an increment | none | — |
| RD-556 | `test_carrier_figures`'s release-document failure message names the file it actually read (`RELEASE_DOCUMENT.name`) instead of `v2.5.0` | the message stated a document the row does not read, which is the same class as an anchor that does not resolve | none | — |
| RD-557 | This attempt is **one commit**, not one per increment | the note's census table states each module's count and the carriers' anchors move with it, so a commit per increment would leave three commits stating figures their own tree contradicts - plan §2's cross-cutting rule outranks the per-increment grain here, and the four increments stay four claims in one landing | Should each increment be its own commit even when their figures interlock? | RS-495 |

## 30. Reservations opened, closed or re-affirmed by this step (`RS-489`…`RS-497`)

| ID | Reservation | Owner | Reopen condition |
| --- | --- | --- | --- |
| RS-489 | `render_launch_page`'s `step_agents` seam is passed empty by the handler: only a test drives a per-step selection, so the served page names the first pickable agent for all five steps (`RD-547`) | developer | the form pre-fills from a decided selection |
| RS-490 | The two-kind catalogue pair proves the served render and the script's retarget tokens; no JS engine drives the click, so "the click measures the new agent" is source-level (`RS-484`'s class) | tester | a browser or JS runner in the gate |
| RS-491 | A spawn `OSError` and an `OSError` raised by `communicate` both answer `REFUSAL_LISTING_NOT_STARTED`; only the first is literally "could not be started" | developer | the next release that touches `listing_reading` |
| RS-492 | The as-built pages' `Ran N` figures are regenerated per module by `FigureClaimTests`; the timings quoted beside them (`in 3.241s`) are not | documentalist | a row reads the timing too |
| RS-493 | `AttributionTests` reads attribution per line: a carrier that wraps the clause `R-OG-20.7` and a module name onto separate lines would escape it | documentalist | the carriers stop keeping one clause per line |
| RS-494 | This step read its own modules and the seven gate modules by name; its full `discover`-level figure is a census on this host, not the release's verdict (`RS-400`, `RS-409`) | tester | the gate interpreter prints the release's verdict |
| RS-495 | `RS-477`, `RS-478`, `RS-479`, `RS-481`, `RS-485`, `RS-486` and `RS-487` are **closed by this step** and recorded here rather than erased: each names the row that now reddens | developer | a later landing removes the row |
| RS-496 | `docs/README.md` indexed every earlier release; it now indexes `v2.6.0` too, which is `RS-487`'s second half | documentalist | the next release note lands without its index row |
| RS-497 | `ConsoleWiringTests` drives `main()` with a `StubDelivery` double: `is_git_repository` answers `True` and `create_task_branch` returns a record, so the wiring is proved and the creation itself is not run from `main()` - no test does `git init`, per `RS-486`'s own reading | tester | a test repository a launcher may create a branch in |

## 31. The readings of this step

Every figure states its host, interpreter and filesystem (`RD-481`): Linux over 9p
(`6.18.33.2-microsoft-standard-WSL2`), CPython `3.14.10`, `sqlite3` 3.54.1, no
`pytest`, no Oracle driver. No byte under `spec/` or `old_spec/` moved in this
step, so the pin is the one `W1b` recorded.

| Reading | Figure | Provenance |
| --- | --- | --- |
| The modules this step moves | `test_web_launch` 51 → **55**, `test_web_usage` 55 → **63**, `test_orchestration_task_branch` 32 → **34**, `test_design_asbuilt` 31 → **36**, `test_carrier_figures` 40 → **45** | `python3 -m unittest tests.<module>`, each `OK`, and the same numbers are what the note's census table states, which `CensusTableFigureTests` reads back |
| The carriers' anchors | the note carried 31 `path:line` anchors, the release document 10, `CHANGELOG` 18 and this register 17 at `09037c0`, every one resolving - regenerated by `tests/test_carrier_figures.AnchorCountTests` | the suite's own pattern, applied per document at this head |
| The as-built record | fourteen `server.py` line anchors, two `app.js` ones and the `Ran 74 tests` figure re-measured at `09037c0`, where the runner collected 74; `tests/test_design_asbuilt` 36 `OK` | `FigureClaimTests`, which reads each anchor back from the tree |
| The authority's pin | unchanged: `2bdbf77`, sha256 `9e9abeb0…190116`, 4993 lines, `pins.verdict()` = `pinned` | no write under `spec/` or `old_spec/` in this step |
| The whole discovery after this step | `Ran 2139`, `FAILED (failures=58, errors=1, skipped=4)`, 242.8 s - **+24 rows over the validation's 2115 and no new red**: the 59 red rows are the same nine host-limited families, and no module this step touched is among them | `python3 -m unittest discover -s tests < /dev/null`, Linux over 9p, CPython 3.14.10, `sqlite3` 3.54.1 - a **census**, never the release's verdict (`RS-494`) |

### The plants this step ran, in this worktree, restored from a copy

| Plant | Reverts | Result |
| --- | --- | --- |
| `server.py`'s per-step kind back to the form's first agent | `F21` | `test_web_launch.CatalogueTests` `Ran 17`, `FAILED (failures=1)` - the two-kind row |
| `spawnable_executable` → `return name` | `F16`, `F22` | `test_web_usage.ShippedResolverTests` `Ran 3`, `FAILED (failures=3)` - the shipped resolver's own rows |
| a `path:line` anchor moved forty on, and a `Ran N` cut | `F17` | `FigureClaimTests`' two plant rows redden inside the module |
| `retargetCatalogue(step, select.value);` removed | `F21`'s script limb | the token scan reddens |
| a `setInterval` planted inside `primeUsage`'s function | `R-OG-17.1`'s no-timer limb | `NoTimerTests` reddens on the same scan |
| `begin_task_branch` neutered to `return None` | `R-OG-21.1`'s wiring | `ConsoleWiringTests`' control row reddens, and the console's own row asserts the branch it records |

## 32. Review-step decisions of the fourth attempt (`RD-558`…`RD-566`)

The console returned this run to `review` with the fix commit `09037c0`. Phase
`dev`, `agents/team_lead.md` rule 10: an open decision, a withheld verdict, a
security advisory and an advisory block nothing, are recorded here with an owner
and a reopen condition, and are **not** returned. A defect the `implement` step
can fix inside the approved plan is returned. The record is
[`docs/plans/run-054582fed0fe-review-4.md`](../plans/run-054582fed0fe-review-4.md).

| ID | Decision | Reason | The question `prod` would have asked | Reservation |
| --- | --- | --- | --- | --- |
| RD-558 | `F21`, `F22`'s limbs (a), (b) and (d) and `F23` are **closed as defects**, and each was decided by removing the fix in a copy and watching its row go red | the tests are the tree's, not the finding's own words: nine of the ten plants this step ran redden the row the note names, and the tenth is `F26` itself | none | — |
| RD-559 | `F24` — the "Apply to all five steps" control changes four steps' agent without reloading their lists or retargeting their Refresh — is returned as a **blocking** finding | `R-OG-20.5` says "Changing the agent SHALL reload the list", and this is the one control that changes an agent without the picker's listener; after a refused launch the page keeps four datalists belonging to the previous agent, which is `F21`'s class on another control | none | RS-498 |
| RD-560 | `F25` — `RD-552` states the operator's eight decisions as "5 applied / 3 recorded" while the note and the release document state "1 applied, 3 carried, 3 recorded, 1 not applicable" — is returned as a **blocking** finding, fixed in one cell | two carriers agree and one does not, which is the class `F19` and `F22` were returned for; the approved plan's own `W10` carries the "5 applied / 3 recorded" figure, so the register must either state the delivered tally or name the plan's figure as the one the note departs from, with the reason | none | — |
| RD-561 | `F26` — `AttributionTests`' `F19` limb cannot redden for the attribution it certifies, because the exemption word `never` sits on the same line as the attribution row — is returned as a **blocking** finding | measured: restoring the historical defect (`R-OG-20.7` attributed to `test_web_choices`) on that line leaves the class `Ran 3`, `OK`, so the note's sentence "no carrier pairs `R-OG-20.7` with a module carrying no role row" is not what the row proves; this is `F22`'s class reproduced in the row that closed it | none | RS-499 |
| RD-562 | The four increments the validation returned are judged `W4` **met in part**, `W5` **not met in full** (`F24`), `W8` **met**, `W10` **not met** (`F25`, `F26`) | `W4`'s two limbs now have rows that redden, but the join is asserted at the service tier and the no-timer limb is a source scan; `W8`'s console call reddens under its plant; `W10`'s carriers still assert what another carrier denies | none | RS-500, RS-503 |
| RD-563 | The ITSO's withheld verdict, its new `IT-08` (Critical: a vendored `certifi` inside the locked `pip`, inside a published advisory's range, absent from the tree's consultation record) and its eleven other reservations are **recorded**, not returned | phase `dev` and rule 10, and the operator's instruction for this release; `IT-08` is fixed by a lock move outside this cycle's code and reopens when the lock moves | In `prod`: withhold the verdict and move the lock before the next landing? | RS-506, RS-507, RS-508 |
| RD-564 | The commit message's figure "822 rows OK over 27 modules" is recorded as a **reservation**, not returned as a finding | the note's census table covers 45 modules and sums to 1123 rows at this head, so the figure states a scope no carrier defines; a commit message is immutable history and no code change corrects it, which is not a defect the `implement` step can fix | none | RS-505 |
| RD-565 | This step wrote its own record, the two roles' contributions carrier and this register, and **nothing else**: no code, no test, no carrier figure and no byte under `spec/` or `old_spec/` | the review step is read-only against the tree, as every earlier review of this run was; a figure a carrier must change belongs to the `implement` step, not to the step that measured it | none | — |
| RD-566 | **No question is returned to the operator** | phase `dev`, rule 10, and no decision in this step belongs to the operator: each finding names its fix, each reservation names its owner | none | — |

## 33. Reservations opened or re-affirmed by the review step (`RS-498`…`RS-510`)

| ID | Reservation | Owner | Reopen condition |
| --- | --- | --- | --- |
| RS-498 | `applyToAll` copies the first step's agent into all five pickers and fires no change event, so four steps' datalists, reading times and Refresh targets keep the previous agent (`F24`) | developer | the control reloads and retargets each step, with a row that reddens when that call is removed |
| RS-499 | `AttributionTests`' `misleading()` skips any line carrying `never`, and the release document's attribution row and its exemption clause share one line (`F26`); this is `RS-493`'s hazard in the form the carriers actually take | tester | the scan judges the clause beside the module rather than a forbidden pair on a line |
| RS-500 | `F21`'s script limb is asserted by a token scan over `app.js`, not by execution; a `retargetCatalogue` writing the right attributes and computing the wrong kind stays green (`RS-484`'s class) | tester | a JS runner or a browser in the gate |
| RS-501 | The `R-OG-22.1` census binds a control by attributes the script never reads: `data-route` is written by `app.js` and read by no fetch, and `class="action"` — the real click binding — is compared by no census row | tester | a census row compares the bound attribute with the handler the script binds |
| RS-502 | A control that loses its `class="action"` is invisible on `/ollama`: 106 rows of six modules stay green under the plant, where `/providers` catches the same shape in one row | tester | an `/ollama` row of the `KeyAreaTests` shape |
| RS-503 | `W10`'s two set-equality checks are not implemented for this release's carriers (the finding-id sets diverge, 23 / 23 / 19 / 7) and no row regenerates the increment tally against the branch's 26 commits | documentalist + developer | the id-set and tally rows are extended to this release's carriers |
| RS-504 | The census's control-shape set omits `textarea`; the one the launch page serves is disabled with its reason, so `R-OG-22.1` holds on the live page, and a new textarea would be invisible | tester | a textarea is added to the census's shapes |
| RS-505 | The commit message of `09037c0` states "822 rows OK over 27 modules"; the note's census table covers 45 modules and 1123 rows, and no 27-module subset this step could construct equals 822 (`RD-564`) | developer | a later landing states its own scope beside its figure |
| RS-506 | `IT-08` re-affirmed as the review's reading: `pip` 26.2.1 vendors `certifi` 2026.6.17, inside `GHSA-6q48-6c7w-9gw2`'s range and `pip < 26.2.2`, mitigated only on the hash-gated install path | developer (lock) + itso (verdict) | the lock moves to `pip >= 26.2.2` and is re-hashed |
| RS-507 | `IT-09`, `IT-10`, `IT-11`, `IT-12` and `IT-13` re-affirmed: the setuptools Medium with no published fix, the CISA KEV gap at both official endpoints, the usage read's fan-out and post-read stamp, the unencoded `data-route`, and the unpinned build tool | developer + itso | each names its own condition in the contributions carrier |
| RS-508 | The tree's consultation record states "one advisory in scope" and "KEV 0 entries" for a catalog it could not reach, and names neither of the two identifiers published before its passes — the carrier claim `R-A-63` and `R-A-64` exist to forbid | documentalist + itso | the record is regenerated with the vendored closure and the gap stated |
| RS-509 | `render_launch_page` computes `measured` from the available agents and then reuses the name for each step's catalogue, so the "Disabled: no agent executable was found" note is decided by the last step's reading; pre-existing, and reachable only where the function is called without a root, since the served route always passes one | developer | the route ever renders the page without a store root |
| RS-510 | `IT-01`…`IT-07`, `RS-469`…`RS-475`, `RS-482`…`RS-484` and `RS-489`…`RS-497` are re-affirmed unchanged at `09037c0`; `RS-477`, `RS-478`, `RS-479`, `RS-481`, `RS-485`, `RS-486` and `RS-487` stay closed, each naming the row that reddens | developer | a later landing removes one of those rows |

## 34. The readings of this step

Every figure states its host, interpreter and filesystem (`RD-481`): Linux over 9p
(`6.18.33.2-microsoft-standard-WSL2`), CPython `3.14.10`, `sqlite3` 3.54.1, no
`pytest`, no Oracle driver. No byte under `spec/` or `old_spec/` moved in this
step, so the pin is the one `W1b` recorded.

| Reading | Figure | Provenance |
| --- | --- | --- |
| The note's census table | 45 of 45 rows match, number and verdict word; the 45 total **1123** rows | `python3 -m unittest tests.<module> < /dev/null`, one process per module, compared mechanically with the table |
| The modules this attempt moves | `test_web_launch` **55**, `test_web_usage` **63**, `test_orchestration_task_branch` **34**, `test_design_asbuilt` **36**, `test_carrier_figures` **45**, each `OK` | the same runs |
| The whole discovery | `Ran 2139`, `FAILED (failures=58, errors=1, skipped=4)`, 233.475 s - the same red profile as the validation's 2115 and no new red | `python3 -m unittest discover -s tests < /dev/null` on this host - a **census**, never the release's verdict |
| The authority's pin | `2bdbf77`, sha256 `9e9abeb0…190116`, 4993 lines, `pins.verdict()` = `pinned`; nothing written under `spec/` or `old_spec/` after it | `git show 2bdbf77:old_spec/acpgen_and_monitor.spec \| sha256sum`, `\| wc -l`, `git diff --name-only 2bdbf77..HEAD -- spec/ old_spec/` (empty) |
| The carriers' anchors | the note carried 31 `path:line` anchors, the release document 10, `CHANGELOG` 18 and this register 17 at `09037c0` - unchanged by that step, which added no anchor to these four documents | `tests/test_carrier_figures.AnchorCountTests`, regenerated |
| The served `/launch` | 5 datalists, 5 `>Refresh models`, `unbound_controls` `[]` on the rendered body | the shipped census function on a seeded root |
| The floor | `Ran 1959`, `SUITE_FLOOR` 1959, verdict **owed** at the gate interpreter | `tests/support/contracts.py`, `tests.test_v250_floor` |

### The plants this step ran, on a clone outside the worktree, restored after each

| Plant | Reverts | Result |
| --- | --- | --- |
| the per-step kind back to the form's first agent | `F21` | `test_web_launch.CatalogueTests` `Ran 17`, `FAILED (failures=1)`, `'vibe' != 'codex'` |
| the timeout mapped back to the empty answer, then the not-started one | `F23` | `ListingChildTests` `Ran 10`, `FAILED (failures=1)` twice, a different sentence each time |
| the shipped resolver made to return the bare name | `F16`, `F22` (a) | `test_web_usage.ShippedResolverTests` `Ran 3`, `FAILED (failures=3)` |
| `begin_task_branch` neutered | `R-OG-21.1`, `F22` | `ConsoleWiringTests` `Ran 2`, `FAILED (failures=1)`, `0 != 1` |
| an as-built anchor moved forty on | `F17`, `F22` (b) | `test_design_asbuilt` `Ran 36`, `FAILED (failures=1)` |
| the register's fourth anchor count cut | `F22` (d) | `test_carrier_figures.AnchorCountTests` `Ran 2`, `FAILED (failures=1)` |
| the reading sidecar's `windows` key renamed | `R-OG-17.1`'s join | `test_web_usage.JoinedRenderTests` `Ran 2`, `FAILED (failures=1)` |
| `R-OG-20.7` attributed to `test_web_choices`, the exemption clause intact | `F19`, `F22` (c) | `test_carrier_figures.AttributionTests` `Ran 3`, **`OK`** - the finding `F26` |
| the same, with the exemption clause broken too | the row's own plant | `Ran 3`, `FAILED (failures=2)` |

## 35. Implement-step decisions of the fifth attempt (`RD-567`…`RD-575`)

The validation returned `W4`, `W5`, `W8` and `W10` as owing acceptance evidence
and the fourth review returned `F24`…`F26` as defects, all three fixable inside the
approved plan (§9 of
[`run-054582fed0fe-review-4.md`](../plans/run-054582fed0fe-review-4.md)). No
increment is added or renumbered, no byte under `spec/` or `old_spec/` moves, and
every residue is a reservation with an owner and a reopen condition.

| ID | Decision | Reason | The question `prod` would have asked | Reservation |
| --- | --- | --- | --- | --- |
| RD-567 | `F24` is fixed in the one default: `reloadCatalogue()` retargets each step's Refresh and reloads that agent's own sidecar, and `applyToAll()` calls it for every agent it writes, in the same commit as the row that reads the call | a script-written `.value` fires no `change`, so the picker's own listener never ran and four steps kept the previous agent's list - `R-OG-20.5`'s "Changing the agent SHALL reload the list" applies to every control that changes one | Should the default also re-measure each step's catalogue on an explicit Refresh, five children at once? | RS-511 |
| RD-568 | The reload is the **read** route (`GET /api/catalogue/{id}`), never the Refresh action, so the default spawns no listing child | `R-A-62` allows one short-lived listing child per agent and load, on an explicit Refresh; a read of the sidecar is the load-time path the clause already admits | Should the list be re-measured when the agent changes rather than read from its sidecar? | RS-512 |
| RD-569 | The new row reads the **body** of `applyToAll()`, sliced by matching braces, instead of scanning the whole script for the call | a token set read over the file cannot tell a call inside the default from one anywhere else - the shape that kept `F24` green while the defect stood | none | — |
| RD-570 | `F26` is fixed by judging the attribution **per clause**: an attribution is a module followed by a parenthesised clause list holding the id, or a module named after the id, and a mention a negation governs is the only exempt one; line breaks are joined first | the corrected sentence and the second attempt's defect share one line, so a line scan that looks for the word "never" anywhere on it cannot tell them apart; joining the lines also closes `RS-493`'s wrapped-line hazard | none | RS-513 |
| RD-571 | The row's plant restores the historical attribution **with** the sentence's denial intact, on both documents that state the correction | the first plant broke the denial, which was the one shape the old row could catch; a plant that cannot fail the way the defect failed certifies nothing | none | — |
| RD-572 | `F25` is fixed in the register's cell and closed by a row: the cell states the note's four-way tally and names the plan's `5 applied / 3 recorded` as the figure the note departs from, and `DecisionTallyTests` reads the note's digits, the release document's words and the register's digits per outcome | three carriers, two figures, and no row read them; a figure stated in a document without a row is not stated (plan §2, cross-cutting rule) | Is a carried decision "applied" for the release's purposes? | — |
| RD-573 | `SUITE_FLOOR` stays at `1959` and `SUITE_HISTORY` gains no reading, so the floor's verdict remains **owed** at the gate interpreter | this host is Linux over 9p with no `pytest` and no Oracle driver; its reading is a census, and raising the floor to a census would publish a count the gate never printed (`RD-495`) | Should the release wait for the gate reading before the console merges it? | RS-514 |
| RD-574 | The tester's fourth reservation is closed before the commit: the two in-row plants of `ApplyToAllTests` and `DecisionTallyTests` now drive the **same predicate** the shipped assertion uses - `default_reload_gap(source)` and `tally_of(pattern, text)` - so each plant reddens the way its defect did instead of proving only that a string changed | the tester measured that both plants mutated a local string and never re-ran the certified path, which is `F22`'s class inside the two rows built to close it; a plant that cannot fail is not evidence | none | — |
| RD-575 | The documentalist's blocking finding is closed by fixing the instance **and** the class: the note and `CHANGELOG` print `Ran 75` for the record's shipped half, and `RecordedRunnerFigureTests` compares every `Ran N` a live carrier prints for a named module list with what the runner collects (`F27`) | two live carriers printed `Ran 74` while the record and the runner said 75, and no row read a carrier's quotation of the record - `F19`'s class once more, in the step that closed it. The register is not read: it states each attempt's reading, scoped to the revision it was taken at | Should a carrier be allowed to quote a historical reading at all? | RS-521 |

## 36. Reservations opened, re-affirmed or closed by this step (`RS-511`…`RS-521`)

| ID | Reservation | Owner | Reopen condition |
| --- | --- | --- | --- |
| RS-511 | The one default writes an agent into a step whose model field may then hold a model the new agent does not offer; the launch refuses it by name (`R-A-62`), which is the clause working, not a defect | developer | a person reports the default as a way to lose a typed model |
| RS-512 | The reload reads a sidecar, so a step changed by the default shows the reading of the last explicit Refresh rather than a fresh measurement, and its reading time says when that was | developer | a step's list is ever read as a live measurement |
| RS-513 | The attribution scan reads two shapes and two documents: a carrier that attributes the clause in a third shape - a bare module name with no backticks, or a sentence with no id - is not read | documentalist | a carrier states an attribution in a third shape |
| RS-514 | The floor is `Ran 1959` and no reading of this host may enter it; `SUITE_HISTORY` therefore gains nothing from this attempt, and the release's verdict is owed at the gate interpreter | developer + itso | the gate interpreter prints the suite's own reading |
| RS-515 | No row regenerates the increment tally of the task note: the tally is a count of commits on a branch, and the commit that would record it changes the count it records | documentalist | a carrier states an increment count as a figure |
| RS-516 | `RS-509` re-affirmed: `render_launch_page` reuses `measured` for each step, so a page rendered without a store root decides its "no agent executable" note by the last step's reading; the served route always passes a root | developer | the route renders the page without a root |
| RS-517 | Every reservation the fourth review accepted with reservations in `dev` (`RS-382`, `RS-390`, `RS-409`, `RS-424`, `RS-441`, `RS-444`, `RS-461`…`RS-465`, `RS-469`…`RS-475`, `RS-482`…`RS-484`, `RS-489`…`RS-497`, `RS-498`…`RS-510`) stands unchanged; the withheld ITSO verdict and `IT-08` close with a lock move and a re-issued verdict, not with a code change in this cycle | developer + itso | one of those conditions is met |
| RS-518 | `applyToAll` has one call site, the launch gesture, so the reload issues five `GET /api/catalogue/<agent>` reads at the POST and the window normally navigates away before they land: the fix keeps the page consistent, it does not measure, and it costs five reads per launch (the tester's second reservation) | developer | the form is ever expected to show a fresh measurement without an explicit Refresh |
| RS-519 | The four carriers name modules in backticks, and the attribution scan reads only that shape: an attribution written as bare text is not read (the tester's third reservation, measured with a backticked clause and a bare module name) | documentalist | a carrier attributes a clause without backticks |
| RS-520 | The system temporary directory is reaped under this host while a run is in progress - the tree records the same class at `RG-51` and moved its fixtures into `build/` for it - so the tester's own `/tmp` scratch vanished between two commands; the note's "How to try them" seeds `/tmp/acp-state`, which can go the same way | developer | a fixture, a seed or a preview depends on a `/tmp` path surviving a run |
| RS-521 | `RecordedRunnerFigureTests` reads the note, the release document and `CHANGELOG`; the register is excluded because it states each attempt's own reading, and a register entry is now scoped to the revision it was taken at by hand, not by a row | documentalist | a register entry is ever read as a live figure |

## 37. The readings of this step

Every figure states its host, interpreter and filesystem (`RD-481`): Linux over 9p
(`6.18.33.2-microsoft-standard-WSL2`), CPython `3.14.10`, `sqlite3` 3.54.1, no
`pytest`, no Oracle driver. No byte under `spec/` or `old_spec/` moved in this
step, so the pin is the one `W1b` recorded and no re-pin is triggered.

| Reading | Figure | Provenance |
| --- | --- | --- |
| The note's census table | 45 of 45 rows match, number and verdict word; the 45 total **1128** rows, five more than the fourth attempt's 1123 | `python3 -m unittest tests.<module> < /dev/null`, one process per module, compared mechanically with the table (`tests/test_carrier_figures.CensusTableFigureTests`) |
| The modules this attempt moves | `test_web_launch` **56**, `test_carrier_figures` **49**, `test_design_asbuilt` **36**, each `OK`; the first two rise by the five rows this attempt adds - the default's reload, the two of the operator-decision tally, and the two that compare a carrier's `Ran N` with the runner - and the third by none | the same runs |
| The whole discovery | `Ran 2144`, `FAILED (failures=58, errors=1, skipped=4)`, 254.534 s - the fourth attempt's `Ran 2139` and its 58/1/4 profile plus this attempt's five rows, with no new red. An earlier run of this step, taken before the four anchor counts moved, read `failures=59` on this step's own `AnchorCountTests` row; the count stated above closes that row | `python3 -m unittest discover -s tests < /dev/null` on this host - a **census**, never the release's verdict; the duration is one sample, never a bound |
| The authority's pin | `2bdbf77`, sha256 `9e9abeb0…190116`, 4993 lines, `pins.verdict()` = `pinned`; nothing written under `spec/` or `old_spec/` after it | `git show 2bdbf77:old_spec/acpgen_and_monitor.spec | sha256sum`, `| wc -l`, `git diff --name-only 2bdbf77..HEAD -- spec/ old_spec/` (empty) |
| The carriers' anchors | the note 32 `path:line` anchors, the release document 11, `CHANGELOG` 19, this register 25 (the six that review row added and the two the second validation's `D4` row adds) | `tests/test_carrier_figures.AnchorCountTests`, regenerated from the four documents |
| The served `/launch` | 5 datalists, 5 `>Refresh models`, `unbound_controls` `[]` on the rendered body | the shipped census function on a seeded root |
| The floor | `Ran 1959`, `SUITE_FLOOR` 1959, verdict **owed** at the gate interpreter | `tests/support/contracts.py`, `tests.test_v250_floor` |

### The plants this step ran, each against this worktree, restored after every one

| Plant | Reverts | Result |
| --- | --- | --- |
| the reload's call removed from `applyToAll` | `F24` | `test_web_launch.ApplyToAllTests` `Ran 4`, `FAILED (failures=1)`, "the default reloads the step's own catalogue" |
| the release document's `R-OG-20.7` attribution moved to `test_web_choices`, its denial intact | `F26` | `tests.test_carrier_figures.AttributionTests` `Ran 3`, `FAILED (failures=2)` |
| the register's tally back to the plan's `5 applied / 3 recorded` | `F25` | `tests.test_carrier_figures.DecisionTallyTests` `Ran 2`, `FAILED (failures=2)` |

## 38. Review-step decisions of the fifth attempt (`RD-576`…`RD-586`)

Read-only step: it writes this register, `run-054582fed0fe-review-5.md` and
`run-054582fed0fe-contributions-6.md`, and nothing else. No code and no spec byte
changed, and no approval is recorded.

| ID | Choice | Reason | Question for the operator | Reservation |
| --- | --- | --- | --- | --- |
| RD-576 | `F24`, `F25`, `F26` and `F27` are **closed as defects**, each decided by restoring the historical defect in a copy of the tree and watching the named row go red, then by removing each half of the fix | the previous attempt's `F26` stayed green under the very plant that certified it (`Ran 3`, `OK` at `09037c0`); a fix is closed by a reddening plant, not by a reading | — | — |
| RD-577 | The verdict is **approved with reservations** (`RV-24`), with no new `RF` | every finding under test is closed and nothing this attempt introduced fails; the reservations that remain are limits of a host without a browser, a workspace-scoped figure, and the ITSO's standing position | — | RS-522…RS-532 |
| RD-578 | The `tester`'s `D1` is **not sustained** as a defect, and becomes a scope reservation instead | the same command prints `58`/`1`/`4` in this worktree and `59`/`1`/`5` in a fresh clone, **at the base and at the head alike**: the profile moves with the workspace (`.venv/` and the editable distribution, which make `test_runner_parity` skip and `test_suite_size`'s collection row red), not with the commit, and the `Ran` figure a release quotes is identical in both settings | — | RS-527 |
| RD-579 | The `tester`'s `R5` (`R-OG-20.6`'s blank-role limb) is carried as a reservation, not returned as a finding | the approved plan's `W7` check list (`run-054582fed0fe-plan.md:57`) omits that limb, so a row for it is not a defect inside the approved plan; the carrier's claim is about a *closed* section and is evidenced by two rows | — | RS-525 |
| RD-580 | The `itso`'s **withheld** verdict does not fail a `dev` step; its thirteen reservations enter the register with owners | `agents/team_lead.md` rule 10; a withheld verdict is neither an approval nor a defect, and `RS-517` already governs the class | — | RS-530, RS-531 |
| RD-581 | `IT-08`'s reopen condition is restated against the **vendored `certifi`** rather than the `pip` version (`IT-19`) | the advisory fixes a certifi version; closing a Critical on a pip version would close it on a proxy that a later wheel can satisfy while still vendoring the affected library | — | RS-530 |
| RD-582 | `IT-15` is confirmed and kept as a reservation against the release, not as a defect of this attempt | `tests/test_web_hygiene.py:357-361` asserts three substrings present and one absent while the script reaches eight fetch targets, and the row already had that shape at the base `c9d96be` (`tests/test_web_hygiene.py:328` there) | — | RS-524 |
| RD-583 | The four `spec/` items the ITSO hands over (`R-A-67`, `R-OG-8.1`'s enumeration sentence, `R-A-62`'s refresh-only spawning, and the `R-A-63`…`R-A-66` pin) are deferred to the next authority write, through the approval gate | this attempt wrote no spec byte; amending the authority here would move the blob and owe a fresh ITSO verdict at it, inside a review step that changed no code | — | RS-531 |
| RD-584 | The suite profile in `§37` is **right where it was taken**: `Ran 2144`, `FAILED (failures=58, errors=1, skipped=4)`, 250.124 s, reproduced by this step | a figure is judged in the setting it names; the register names the interpreter but not the workspace, which is `RS-527`'s subject | — | RS-527 |
| RD-585 | No increment is renumbered, none is added, and nothing accepted in `dev` is reopened | the fourth review's instruction stands and no finding requires a plan change | — | — |
| RD-586 | The authority stays untouched: no write under `spec/` or `old_spec/`, so the pin stays `2bdbf77` and no re-pin is triggered | `git diff --name-only 38d058f..HEAD -- spec/ old_spec/` names no file, and `pins.verdict()` = `pinned` | — | — |

## 39. Reservations opened or re-affirmed by the review step (`RS-522`…`RS-532`)

| ID | Finding | Owner | Reopen condition |
| --- | --- | --- | --- |
| RS-522 | `F26`'s scan reads two shapes: an attribution whose module **precedes** the clause id, or one written without backticks, passes silently (`tests/test_carrier_figures.py:914-948`; the tester measured `"`test_web_choices` also closes `R-OG-20.7` here"` → not flagged) | documentalist | a carrier attributes a clause in that shape, or the row is extended to read a mention before the id |
| RS-523 | `F24`'s row is a source predicate over `applyToAll`'s body: it cannot prove the click, the network answer, the datalist or the rendering; the tester closed the gap as far as this host allows by executing the shipped functions against a stub DOM (5 reads / 5 retargets / 5×2 options at this head, 0 / 0 / 0 at `38d058f`) | developer + product_designer | an operator preview of `/launch`, or a headless-DOM row |
| RS-524 | `tests/test_web_hygiene.py:357-361` is named "the script reaches only the three documented endpoints" and asserts three substrings present and one absent, while the shipped script reaches eight fetch targets; the row cannot falsify the property its name states (`IT-15`), and it had that shape at the base | tester | one row reads every `fetch` target out of the script, compares the set with a declared allowlist, and a planted ninth target reddens it |
| RS-525 | `R-OG-20.6`'s fourth `Check` limb, "a blank role takes the step's pair", has no row: a blank pair is skipped (`orchestration/state.py:373-374`), the delegated block omits the role, and `role_prompt`'s "the step's agent"/"the step's model" fallback (`orchestration/backends.py:391-393`) is asserted by no test | developer | an acceptance row on a partially filled role set, or the next carrier to claim the fallback |
| RS-526 | `R-OG-22.3`'s rendering at 320 / 768 / 1280 px stays **Not Tested**; the operator's dated preview is the mechanism (`RD-468`) and no pass is claimed | product_designer | the dated preview at the three widths |
| RS-527 | A whole-suite profile is a property of the workspace **and** the interpreter: `58`/`1`/`4` in this worktree, `59`/`1`/`5` in a fresh clone, at the base and at the head alike; the carriers name the interpreter only | documentalist | a carrier states a suite profile without its workspace, or a row regenerates one |
| RS-528 | The census table covers 45 of the 73 test modules in `tests/`, and those 28 modules include every one carrying this host's red rows; a census is not the suite's verdict, but no carrier states the covered scope | documentalist | a carrier states a suite-wide count from that table (`RD-564`'s class) |
| RS-529 | `/tmp` is reaped mid-run on this host — this step's first clone, its harness and two discovery processes vanished between commands — and the note's "How to try them" still seeds `/tmp/acp-state`; the class is already `RS-520`/`RG-51` | developer | any fixture, preview or test that depends on a `/tmp` path surviving a run |
| RS-530 | `IT-08` stands: `pip` 26.2.1 vendors `certifi` 2026.6.17, inside `GHSA-6q48-6c7w-9gw2`'s range, and the reopen condition is now the **vendored `certifi` ≥ 2026.10.19** read from the resolved wheel, not the pip version (`RD-581`) | developer (lock) + itso (verdict) | both locks pin a wheel whose vendored `certifi` is ≥ 2026.10.19, re-hashed, with the vendored closure stated in the consultation record |
| RS-531 | Four `spec/` items are owed at the next authority write: `R-A-67` (the lock's vendored closure is enumerated and consulted), `R-OG-8.1`'s "the route set equals the clause's list in both directions", `R-A-62`'s refresh-only spawning (a load spawns nothing), and the `R-A-63`…`R-A-66` pin the fourth review's four rules await | spec_specialist | the items land through the approval gate, `LAST_REQUIREMENT` moves, and the spec gate re-runs at the new blob |
| RS-532 | The `F27` row makes document text an import operand: `collected()` loads `tests.<module>` for module names parsed out of three documents; the name is regex-constrained to `tests\.[a-z0-9_]+`, so the privilege gained is nil, but a document edit can change what a test imports (`IT-16`) | tester | the row asserts the module-name set before importing it, or the figures are compared without loading modules |

## 40. The readings of this step

Host of every figure: Linux over 9p (`6.18.33.2-microsoft-standard-WSL2`),
CPython `3.14.10` from `/home/mike/.venvs/acpgen/bin/python3` (`acpgen` 2.6.0
metadata present, no `pytest`, no Oracle driver). A discovery figure is a census,
never the release's verdict (`RD-481`).

| Reading | Figure | Provenance |
| --- | --- | --- |
| The whole discovery, in this worktree | `Ran 2144`, `FAILED (failures=58, errors=1, skipped=4)`, 250.124 s | `python3 -m unittest discover -s tests < /dev/null`; the redirect is required, `test_acpgen_selection.InteractiveTests` blocks without it (`RD-502`) |
| The same, in a fresh clone, at both commits | base `c9d96be`: `Ran 1957`, `FAILED (failures=59, errors=1, skipped=5)`, 137.9 s; head `05d4156`: `Ran 2144`, `FAILED (failures=59, errors=1, skipped=5)`, 140.1 s | the same command at `/home/mike/.cache/acpgen-review/rv5`; a **+187** row delta with the profile unchanged (`RD-578`, `RS-527`) |
| The four findings' plants | `F24` reload removed → `Ran 56`, `FAILED (failures=1)`; `F24` retarget removed → `FAILED (failures=1)`; `F25` tally restored → `Ran 2`, `FAILED (failures=2)`; `F26` attribution with its denial intact → `Ran 3`, `FAILED (failures=2)` (the previous attempt read `OK` for the same plant); `F27` `Ran 74` → `Ran 2`, `FAILED (failures=1)` | each run in a copy outside the worktree, restored with `git checkout`; `git status --porcelain` empty after every one |
| The modules this attempt moves | `test_web_launch` **56**, `test_carrier_figures` **49**, `test_design_asbuilt` **36**, each `OK`; at `38d058f` the same three carry 55 / 45 / 36 | `python3 -m unittest tests.<module>` |
| The operator's priorities | `test_web_controls` 19, `test_web_hygiene` 48, `test_web_provider_verbs` 18, `test_web_usage` 63, `test_web_launch` 56, `test_web_read_api` 45, `test_orchestration_task_branch` 34, `test_orchestration_questions` 45, `test_orchestration_choices` 33, `test_web_providers` 34 — every one `OK` | the same |
| The census table | 45 rows, summing **1128**, each equal to its module's census and runner count and printing `OK` | `tests/test_carrier_figures.CensusTableFigureTests` and the table read mechanically |
| The carriers' anchors | the note **32**, the release document **11**, `CHANGELOG` **19**, this register **25**, regenerated, not restated, six of them that step's own rows and two the second validation's | `tests/test_carrier_figures.AnchorCountTests` |
| The as-built record | `Ran 75 tests` (56 + 19) and every `path:line` read back from the tree | `tests/test_design_asbuilt` `Ran 36`, `OK` |
| The authority's pin | `2bdbf77`, sha256 `9e9abeb0…190116`, 4993 lines, `pins.verdict()` = `pinned`, no spec byte in this attempt's diff | `tests.test_spec_blob_pin` `Ran 23`, `OK` |
| The floor | `SUITE_FLOOR` 1959, untouched; verdict **owed** at the gate interpreter | `tests/support/contracts.py`, `tests.test_v250_floor` |

## 41. Validate-step decisions of the second validation (`RD-587`…`RD-593`)

This step validated every approved acceptance criterion against evidence it
measured itself (`docs/plans/run-054582fed0fe-validate-2.md`), with the `tester`
and `documentalist` profiles consulted read-only. Phase `dev`,
`agents/team_lead.md` rule 10: nothing below is a question for the operator.

| ID | Decision | Reason | The question `prod` would have asked | Reservation |
| --- | --- | --- | --- | --- |
| RD-587 | The release **fails validation** on four defects — `D1` (`W7`), `D2`, `D3`, `D4` (`W10`) — and does **not** fail for the owed gate-interpreter verdict, the withheld ITSO verdict, the floor at `Ran 1959`, or any reservation accepted in `dev` | each of the four is a defect the `implement` step can fix inside the approved plan, and each is an instance of a class the plan's own §9 names: a row that cannot redden, a carrier stating a provenance it does not have, a figure with no regenerating row, a citation that does not resolve. None is a closed decision, an advisory or a withheld verdict. A result accepted in `dev` with reservations is closed, so `RS-522`…`RS-532` are not reopened | — | `RS-409`, `RS-530` |
| RD-588 | Every figure this step states names its host, interpreter and command, and the discover-level figure is labelled a census | the class the last four runs' unverifiable counts came from; this host is Linux over 9p with no `pytest` and no Oracle driver | — | `RS-400`, `RS-527` |
| RD-589 | `D1` is returned as a **defect of `W7`'s own row**, not as a reservation | the row is the only evidence that `R-OG-20.6`'s section is closed on load, and it passes the natural spelling of the defect: 75 rows `OK` with the section planted `open`. The clause's own `*Check:*` names the property, so no scope is added by fixing the row | none | `RS-533` |
| RD-590 | `D2` is fixed the prudent way round: `UsageFormTableTests` reads **both** documents through one parameter, rather than the release's sentence being narrowed | the two tables state the same figure, the note's is already guarded, and narrowing a carrier to what a row happens to read is how the class recurs; one parameter is smaller than a claim withdrawn | Shall the release repeat the seven-row table at all, instead of pointing at the note's? | `RS-534` |
| RD-591 | `D3`'s `42 in all` gains a row over the declared component set, or leaves the prose | a component count in a shipped release is a figure; `test_design_checklist` already holds the operand, so the row is one assertion | none | `RS-535` |
| RD-592 | `D4` is fixed by writing the full path (`orchestration/web/assets/app.js`), and the `.js` class stays outside the sweep this cycle | the four citations are the only `.js` anchors in the two carriers, `CHANGELOG` already writes the full path, and widening the sweep to a second extension is a row design this cycle does not need | Should a `.js` or `.css` citation be resolved by the anchor sweep? | `RS-536` |
| RD-593 | `R-OG-20.5`'s unreadable-catalogue limb is recorded as a **gap**, not a defect: the field states the reason and offers no entry, so the agent's own default stays in force (`backends.select_model` refuses nothing when nothing is named), and the amended `D.19` requires the reason alone | the working text's "offer only that agent's default model" is realised as "no entry, the agent's default applies"; no carrier claims more, and a clause-text divergence is the `spec_specialist`'s at the next authority write, not a defect this step returns | Should the field name the agent's default model in its reason line? | `RS-537` |

## 42. Reservations opened by this step (`RS-533`…`RS-540`)

| Id | Finding | Owner | Reopen condition |
| --- | --- | --- | --- |
| RS-533 | `tests/test_web_launch.py:1173` certifies `R-OG-20.6`'s "closed by default" with the literal `assertNotIn("<details open", body)`, so a section rendered `… id="role-models" open>` passes 75 rows; the shipped tag carries its attributes in another order (`D1`, `RD-589`) | developer | the row re-reads the matched `<details …>` tag and reddens when `open` is planted on it |
| RS-534 | The release document's seven-row usage table is read by no row, while its own sentence says `UsageFormTableTests` reads it back (`docs/releases/v2.6.0.md:198-202`, `tests/test_carrier_figures.py:626-643` reads `NOTE_DOCUMENT` only); a falsified cell there leaves 49 rows `OK` (`D2`, `RD-590`) | documentalist and developer | `UsageFormTableTests` reads both carriers through one parameter, and the release's table reddens under the note's plant |
| RS-535 | `docs/releases/v2.6.0.md:207` states "42 in all, named in `COMPONENT_NAMES`" with no row over the number; `(42 in all` → `(43 in all` leaves `test_carrier_figures` 49 `OK` and `test_design_checklist` 52 `OK` (`D3`, `RD-591`) | documentalist | the count has a regenerating row, or the prose stops stating it |
| RS-536 | Four citations name a path that does not exist at this head — `assets/app.js:299`, `:308` in the note (`:299`, `:326`) and in the release (`:253`, `:277`) — while the file is `orchestration/web/assets/app.js`; no row sees it, because `ANCHOR_COUNT_RE` and `CitationAnchorTests.ANCHOR` are `.py`-only (`D4`, `RD-592`) | documentalist | the four are written as the full path, and a `.js` citation class joins the sweep or is declared out of it |
| RS-537 | `R-OG-20.5`'s "when an agent's catalogue cannot be read, the field SHALL say why and offer only that agent's default model" is delivered as the reason with no entry: the agent's own default stays in force because nothing is named (`backends.select_model`), and the amended `D.19` requires the reason alone; no carrier claims the default (`RD-593`) | spec_specialist and developer | the next authority write states which reading binds, or the field names the default |
| RS-538 | `R-OG-20.5`'s `Check` limb "typing filters them" is the `<datalist>`'s native filtering and is asserted by no row and claimed by no carrier | tester | a script-capable harness, or the Check narrowed to the served pair `<input list>` + `<datalist>` |
| RS-539 | Figures restated in prose have no row: the note's `:331-332` and the release's `:285` repeat `test_web_launch` 56 / `test_carrier_figures` 49 and the as-built record's `Ran 75`; the canonical cells are guarded, the restatements are not | documentalist | a row reads the restatements, or they are dropped |
| RS-540 | The note's coverage sentence (`docs/tasks/orchestrator-gui-v2.6.0.md:108`) calls the 28 unnamed modules "the acpgen and host families"; three of them (`test_static_scans`, `test_runner_parity`, `test_suite_size`) are neither, and its 73/45/28 counts are right | documentalist | the sentence names what the 28 are |

## 43. The readings of this step

Every figure states its host, interpreter and filesystem (`RD-481`, `RD-588`):
Linux over 9p (`6.18.33.2-microsoft-standard-WSL2`), CPython `3.14.10` from
`~/.venvs/acpgen/bin/python3`, `sqlite3` 3.54.1, no `pytest`, no Oracle driver.
No byte under `spec/` or `old_spec/` moved in this step, so the pin is the one
`W1b` recorded.

| Reading | Figure | Provenance |
| --- | --- | --- |
| The whole discovery at this head `6bc9f7f` | `Ran 2144`, `FAILED (failures=58, errors=1, skipped=4)`, 254.8 s — the same `Ran` and the same profile as the fifth review at `05d4156`, whose code this is | `python3 -m unittest discover -s tests < /dev/null`; a **census**, never the release's verdict (`RS-400`) |
| The gate modules | 23 + 44 + 49 + 3 + 24 + 7 + 6 = **156** `OK`, and `test_static_scans` **16** `OK` under the invocation the release states (`cd tests && python3 -m unittest test_static_scans`) | run by name at this head; from the root without the `tests.` prefix the module raises `ModuleNotFoundError: support` (`RS-395`'s class) |
| The operator's priority modules | `test_web_controls` 19, `test_web_hygiene` 48, `test_web_provider_verbs` 18, `test_web_usage` 63, `test_web_launch` 56, `test_web_read_api` 45, `test_orchestration_task_branch` 34, `test_orchestration_questions` 45, `test_orchestration_choices` 33, `test_web_providers` 34, `test_design_asbuilt` 36, `test_orchestration_delivery` 11 — every one `OK` | one process per module |
| The served nine pages | every control count equal to the census's literal; **0** inert control; **1** dialog on `/providers`, `/ollama`, `/runs/{id}` and `/launch`; **0** password field | `support.web_fixtures.RunningServer`, in process |
| The stylesheet | 0 `nowrap`, 0 `ellipsis`, 1 `overflow-x` carrier, 4 `overflow-wrap: anywhere`, no width above 320 px | `orchestration/web/assets/app.css` |
| The authority's pin | `2bdbf77`, sha256 `9e9abeb0…190116`, 4993 lines, `pins.verdict()` = `pinned`; `git diff --name-only 05d4156..HEAD -- spec/ old_spec/` names none | `git show 2bdbf77:… \| sha256sum`, `\| wc -l` |
| The carriers' anchors | the note **32**, the release **11**, `CHANGELOG` **19**, this register **25** `.py` anchors, all resolving; **four** `.js` citations do not resolve as written (`D4`) | the suite's own pattern per document, plus a `.js`/`.css` census |
| The census table | 45 rows, 45 equal to the runner in count and verdict word | `tests.test_carrier_figures.CensusTableFigureTests`, and the table read mechanically by the `documentalist` |
| The floor | `SUITE_FLOOR` 1959, untouched; verdict **owed** at the gate interpreter | `tests/support/contracts.py`, `tests.test_v250_floor` |

### The five plants this step ran, in copies outside the worktree

| Plant | Reverts | Result |
| --- | --- | --- |
| "Use this provider" back to `<span class="inert-control">` | `R-OG-22.1`/`22.4` | `test_web_controls` `FAILED (failures=12)` |
| `views.display_columns` → `len(str(text))` | `R-A-24`/`S1-54` | `test_orchestration_questions` `FAILED (failures=2)` |
| `.profile-text { white-space: nowrap; }` | `R-OG-22.3` | `test_web_hygiene` `FAILED (failures=2)` |
| the release's usage-table cell and `(42 in all` → `(43 in all` | `W10`'s two figures | 49 and 52 rows `OK` — unguarded (`D2`, `D3`) |
| the role section rendered `… id="role-models" open>` | `R-OG-20.6` | 75 rows `OK` — unguarded (`D1`) |

No plant is committed; each ran on a `git archive HEAD` copy under `/var/tmp`,
and this worktree's `git status --porcelain` was empty before and after.

## Reservation accepted by the console: the second validation

The validation returned `ok = false` with two increments owing evidence and four
defects, each fixable inside the approved plan: `D1` the `R-OG-20.6` row that
cannot redden (`W7`), `D2` the release's usage-table provenance, `D3` its `42 in
all` count with no row, `D4` four citations naming `assets/app.js` where the file
is `orchestration/web/assets/app.js` (`W10`). The gate-interpreter verdict and the
ITSO verdict remain owed and withheld, recorded with owners; the thirteen
increments stay as delivered and no scope is added. Committed with this step's
carriers.

## 44. Implement-step decisions of the sixth attempt (`RD-594`…`RD-601`)

The console returned `implement` with `W7` and `W10` owing evidence. That is the
whole scope of this attempt: the eleven increments the validation marked **met**
are delivered and are not reopened, no increment is added or renumbered, and the
scope of the approved plan is unchanged.

| Id | The decision | The choice | The reason, and the option not taken |
| --- | --- | --- | --- |
| `RD-594` | what this attempt implements | `W7` (`R-OG-20.6`) and `W10` (the carriers), the two increments the second validation names as owing | rule 10 forbids a question and the plan's §5 already fixes both increments' acceptance checks; re-delivering the eleven met increments would renumber the tally and re-open evidence that stands |
| `RD-595` | `D1`, `W7`'s row | judge the **matched `<details>` start tag's attribute names**, wherever `open` sits among them, and plant the three spellings a later edit could produce | the plan's own `W7` check already read "`grep -c '<details'` → 1 with no `open`", so the literal `"<details open"` was narrower than the check it certified. The option not taken - narrowing the claim to "the shipped attribute order" - would keep a row that cannot redden |
| `RD-596` | `D2`, the release's usage-table provenance | **extend** `UsageFormTableTests` to read both carriers, one parameter, rather than narrow the release's sentence | the two tables are one figure, the note's copy is already guarded by the same class, and the release's sentence is then true as written. The option not taken - deleting "and they are regenerated" from the release - would leave the release's table unguarded and contradict the note |
| `RD-597` | `D3`, the component count | give the number a row whose operand is the checklist's declared set (`COMPONENT_NAMES`) and the inventory's own rows, rather than drop `42` from the prose | the release needs the size of the corpus it moved, and plan §9 row 1 allows a stated number only where a row reproduces it; dropping it would lose the figure the operator's `20.6` work moved |
| `RD-598` | `D4`, the four citations | write the full path in all four places **and** sweep `.js`/`.css` anchors from the repository root, not through the `.py` sweep's `BASES` | `BASES` includes `orchestration/web/`, so a resolver run through it would find `assets/app.js` and hide the defect. The root is where a reader opens the citation |
| `RD-599` | `D5`, the restated counts (`RS-539`) | one row over **both** live carriers, reading every backticked module name followed by a number | the class the validation's fifth section names twice: the release row reads one section, the census row one table, and both carriers' prose was read by nothing. The shape is the tight one, so a citation such as `tests/test_web_launch.py` with a line number is left to the anchor sweep |
| `RD-600` | the interpreter of this attempt's readings | `~/.venvs/acpgen/bin/python3` (CPython 3.14.10 over Linux/9p), the interpreter the fifth attempt's readings and the carriers state, one process per module with `< /dev/null` | the plan's §10 names `.venv/Scripts/python.exe` as the gate interpreter, and that interpreter was measured too: it collects the same 76 rows, and fails two of them - `CatalogueTests.test_each_step_names_its_own_agent_and_no_step_the_first_one` and `RoleSectionTests.test_a_client_that_cannot_receive_a_pair_has_the_role_disabled` - because no agent executable is on the Windows `PATH`. Publishing its counts as this tree's would state a figure the tree does not carry. `RS-542` keeps the gate verdict owed |
| `RD-601` | the figures this attempt moves | re-stated in the same commit, each with its regenerating row: `test_web_launch` 57, `test_carrier_figures` 53, `test_design_checklist` 53, the as-built record's `Ran 76 tests`, and the three carriers quoting it | plan §2's cross-cutting rule. `SUITE_FLOOR` stays `1959` (`RD-495`): the floor's row is `assertGreaterEqual`, so a higher census does not move it, and raising it to a reading this branch cannot print on the gate interpreter would publish a figure the gate never printed |

## 45. Reservations opened, closed or re-affirmed by this step (`RS-541`…`RS-547`)

| Id | State | What it is, with its owner and its reopen condition |
| --- | --- | --- |
| `RS-539` | **closed** | the counts both carriers restate in their prose are compared with the runner by `RestatedFigureTests` (`RD-599`); the plant moves this note's own figure by one and reddens it |
| `RS-541` | closed | `D2`'s provenance claim: the class now reads both carriers, so the release's sentence is true as written |
| `RS-542` | **open**, owner the Project Lead with the `tester` | the release's verdict at the gate interpreter stays owed (`RS-409`, `RD-495`), and this attempt adds the measurement that makes it concrete: `.venv/Scripts/python.exe` collects the same 76 rows of the web tier and fails two of them, `CatalogueTests.test_each_step_names_its_own_agent_and_no_step_the_first_one` and `RoleSectionTests.test_a_client_that_cannot_receive_a_pair_has_the_role_disabled`, because no agent executable is on the Windows `PATH` - both rows are green on the interpreter the carriers state. Reopen when a run reads this branch on the gate interpreter: the floor then rises to that reading and `SUITE_HISTORY` gains it |
| `RS-543` | **re-affirmed**, unchanged | `R-OG-17.1`'s "verify each form against the installed CLI version" is recorded as "none" for all seven providers, with its reason (`RS-444`); an honest absence is the measured answer |
| `RS-544` | **re-affirmed**, unchanged | the ITSO verdict at the authority's blob stays withheld (`RS-530`). No byte under `spec/` or `old_spec/` moved in this attempt, so the pin, the sha256 and the 4993 lines are the ones `W1b` recorded (`2bdbf77`) |
| `RS-545` | **open**, owner the `developer` | the `.js`/`.css` sweep anchors on the **first** form of a citation: a bare continuation such as the `:308` of "`orchestration/web/assets/app.js:299`, `:308`" is resolved by no row, so a stale continuation number would stand. Reopen on a carrier edit that rewrites a continuation, or when the sweep learns the paired form |
| `RS-546` | **re-affirmed**, unchanged | the rendering at 320/768/1280 px is the operator's preview (`RS-390`), and the wide/emoji column limb stays unmeasured (`RS-397`) |
| `RS-547` | **open**, owner the `documentalist` | the two carriers state the module counts this attempt measured on Linux/9p 3.14.10 with one process per module; a run that reads them on the gate interpreter (`RS-542`) owes the same re-statement in the commit that prints them. Reopen with that reading |

## 46. The readings of this step

Host and interpreter as `RD-600` records them. Every figure below is a command of
this step on this host, one process per module, `< /dev/null`, and each is
regenerated by a row of the carriers where the carriers state it.

| Reading | Figure | Provenance |
| --- | --- | --- |
| `test_web_launch` + `test_web_controls` | `Ran 76`, `OK` | one command, both modules by name |
| `test_carrier_figures` | `Ran 53`, `OK` | one process |
| `test_design_checklist` | `Ran 53`, `OK` | one process |
| `test_design_asbuilt` | `Ran 36`, `OK` | one process |
| `test_v250_floor` | `OK`; `SUITE_FLOOR` 1959 unchanged, the tree's census above it | one process; `assertGreaterEqual` |
| The whole tree, one process per module | **no new failure**: the same host-caused set fails here as at `6bc9f7f`, thirteen modules against the copy's fifteen, and the two that differ (`test_release_docs`, `test_web_profiles`) are rows that pass and fail by themselves on this host | two runs of the same script over this worktree and over a `git archive` copy of `6bc9f7f`; the difference set is empty in the direction that would matter |
| The fifteen modules that read the specifications and the carriers, one command | `Ran 443`, `OK` | `test_carrier_figures`, `test_design_checklist`, `test_design_asbuilt`, `test_release_docs`, `test_web_launch`, `test_web_controls`, `test_v250_floor`, `test_spec_blob_pin`, `test_spec_truthup`, `test_spec_authority`, `test_web_hygiene`, `test_web_usage` and the three orchestration modules this release's records name |
| The carriers' `.py` anchors | the note 32, the release 11, `CHANGELOG` 19, this register 25, all resolving; the `.js`/`.css` sweep resolves every script anchor of the three live carriers | the suite's own patterns, per document |
| The pin | `2bdbf77`, 4993 lines, `pins.verdict()` = `pinned`, no `spec/` byte moved in this attempt | `git diff --name-only` over the attempt, `tests.test_spec_blob_pin` |

### The modules that fail on this host before any change

Measured at `6bc9f7f` in a clean `git archive` copy under `/var/tmp`, one process
per module: `test_acpgen_deploy_dryrun`, `test_acpgen_discovery_live`,
`test_acpgen_gui`, `test_acpgen_packaging`, `test_orchestration_sandbox`,
`test_release_docs`, `test_runner_parity`, `test_static_scans`,
`test_suite_size`, `test_web_gate`, `test_web_profiles`, `test_web_runtime`,
`test_web_security`, `test_web_server`, `test_web_service`. Their causes are the
host's (`RS-400`'s `777` mode bits, a bare-module import, `AF_UNIX`, a port bind),
not this branch's, and no one of them is a module this attempt touches.

### The four plants this attempt ran, in copies outside the worktree

| Plant | Reverts | Result |
| --- | --- | --- |
| the role section rendered `… id="role-models" open>` | `D1`, `R-OG-20.6` | `test_web_launch` + `test_web_controls` `FAILED (failures=14)`, `test_the_section_is_one_closed_details_under_the_five_steps` among them - the row that passed this plant before |
| the release's usage-table cell `~/.claude/usage.json` → `~/.claude/other.json` | `D2` | `UsageFormTableTests` `FAILED` on `test_the_table_carries_one_row_per_card_in_the_card_order` (`document='v2.6.0.md'`) and on `test_the_release_document_states_the_same_seven_rows` |
| the release's `(42 in all` → `(43 in all` | `D3` | `ComponentInventoryTests.test_the_release_document_states_this_inventory_s_count` `FAILED`: `43 != 42 : the declared set's size` |
| the note's `orchestration/web/assets/app.js:557` → `assets/app.js:557` | `D4` | `CitationAnchorTests.test_every_script_or_style_anchor_names_a_path_the_tree_carries` `FAILED`: "cites assets/app.js, which the root lacks" |

No plant is committed; each ran on a copy under `/var/tmp`, and this worktree's
`git status --porcelain` carried only this attempt's carriers and rows before and
after.
