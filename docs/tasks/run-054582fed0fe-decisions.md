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
