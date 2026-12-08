# Contributions for the carriers — implement step, third-review fixes

Step `implement`, phase `dev`, branch `task/orchestrator-gui-v2.4.0`. This file is the
input the `documentalist` folds into
[`../tasks/orchestrator-gui-v2.4.0.md`](../tasks/orchestrator-gui-v2.4.0.md) and
[`../releases/v2.4.0.md`](../releases/v2.4.0.md). Every figure below was measured in
this step, at the commit this file lands with; none is a prediction.

Round in one line: the six defects (`RG-07`…`RG-12`) and the three missing-evidence
rows (`RG-13`…`RG-15`) of
[`run-b4123a8825d5-review-3.md`](run-b4123a8825d5-review-3.md) are **closed**, with
the decisions `RD-132`…`RD-139` and the closures `RS-136`…`RS-145` recorded in
[`../tasks/run-b4123a8825d5-decisions.md`](../tasks/run-b4123a8825d5-decisions.md).

## A. For `docs/tasks/orchestrator-gui-v2.4.0.md`

### A.1 §4, "Verification results" — replace these two rows and add the new ones

| Check | Result |
| --- | --- |
| Project driver, full discover | `Ran 1972 tests`, `OK (skipped=11)`, exit 0 on **five consecutive runs** (131.8 s, 127.7 s, 123.4 s, 125.2 s, 128.4 s); floor 1860 met on every one (`RD-80`, `RS-143`) |
| Skip census | 11 = 6 PTY + 5 Windows-interpreter, all inside `test_achat_*`; the eight verification modules carry no skip decorator (`RS-89`) |

Add, after "Header totality's control (`RG-03`)":

| Check | Result |
| --- | --- |
| A refused `POST` that carries a body (`RG-07`) | 200 consecutive `403`s with a foreign `Origin` and a body, 50 `404`s and 50 `405`s each answer their status **and** their sentence; with `_drain_body` patched to a no-op the same item is red on 5 of 5 runs (`RD-132`) |
| The write service's precondition (`RG-08`) | a stamped, schema-less store; a WAL-mode store; a store beside a 512-byte hot journal; a foreign `application_id`; and a store a writer holds all answer `no_state` and gain no byte — and the same call succeeds once the adversary is removed (`RD-133`, `RD-134`) |
| One percent-encoded `file:` URI (`RG-09`) | a valid store under `…/wei#rd/` is read by `bridge`, `reader` and `gate`, and no byte appears at the truncated prefix (`RD-135`) |
| The warning filter (`RG-10`) | `server.warning_lines` catches the lower-case `warning` line the shipped `ConsoleServer.handle_error` writes, and does not catch the refusal path's `Error: ` line (`RD-136`) |
| Clause citations (`RG-11`) | every `R-OG` id cited in `tests/` and `orchestration/` is in force except the two named planted ids; the guard reddened on `['R-OG-8.11']` before the last citation was removed (`RD-137`) |
| The run page's phase (`R-OG-6.5`) | a forged `staging<script>` prints `unknown` on the page **and** on `views.status_lines(...)[0]`; a recorded `prod` prints `prod` on both; the stored value is never echoed (`RS-145` closed) |

### A.2 §2, "What runs today" — one added sentence

After the sentence on the mutating rows, add: "A root the opener refuses is answered
`503` with one masked line rather than a closed socket: `RG-08`'s schema limb made that
refusal reachable at request time, and `_serve_page`/`_serve_json` now open the store
inside the failure path (`RD-139`)."

### A.3 §5, "What this cycle does not claim" — add two items

- no unbounded drain: a refusal of a request declaring more than 65 536 bytes still
  closes with bytes unread (`RS-151`);
- no claim about a non-persisted journal mode (`PRAGMA journal_mode = memory`), which
  no second connection can see (`RS-152`).

### A.4 §6 and §7 — pointer lines

- §6 (decisions): "`RD-132`…`RD-139` record this round's eight choices — the drain and
  its cap, the shared predicate and its schema limb, the header-read journal mode, the
  one URI constructor, the case-blind filter, the citation guard, `R-A-48` kept as the
  measured pair, and the `503` the opener now answers."
- §7 (reservations): "`RS-151`…`RS-153` opened; **eight** rows of `RS-136`…`RS-145`
  closed with the evidence in the register's §2.13. `RS-141` (`R-A-48`'s amendment)
  and `RS-142` sit inside that range and **stay in force**, as do `RS-146`, `RS-148`,
  `RS-149`'s `git check-ignore` limb and `RS-150`."

### A.5 §10, the validate checklist — items 2 and 4

- item 2 becomes: full discover `Ran 1972 tests`, `OK (skipped=11)`, exit 0 on **five
  consecutive runs**;
- item 4 becomes: the twelve-module guard set, re-measured at this commit,
  `Ran 197 tests`, `OK`, `skipped=0`.

### A.6 A new §13, after §12 — the third review's six findings and their closure

Fold this section verbatim, as `## 13.`, between the present §12 and the Annex:

```markdown
## 13. The third review's six findings, and their closure

[`run-b4123a8825d5-review-3.md`](../plans/run-b4123a8825d5-review-3.md) returned six
defects and three missing-evidence rows against `495495c`. All nine are closed in this
commit: the decisions are `RD-132`…`RD-139`, and **eight** reservations are discharged in
the register's §2.13 (`RS-136`…`RS-140`, `RS-143`…`RS-145`; `RS-141` and `RS-142` sit
inside that range and stay in force, §7). Every figure below is this step's measurement,
not the review's.

| # | Finding | What closed it | Evidence |
| --- | --- | --- | --- |
| `RG-07` | the gate is not reliably green, and the cause was shipped: the tier answered `403`/`404`/`405`/`431` before consuming `Content-Length`, so the close carried a reset and the client could lose the answer it had not read | `ConsoleHandler._drain_body` reads and discards the declared body - bounded by the declared length, `MAX_DRAIN_BYTES` (65 536) and the connection timeout - before every early refusal, and `body_consumed` keeps a post-read answer from waiting on an empty stream (`RD-132`) | one item over 200 `403`s with a foreign `Origin` and a body, 50 `404`s and 50 `405`s, each asserting the status **and** the sentence: green on 5 of 5 runs, and red on 5 of 5 with `_drain_body` patched to a no-op |
| `RG-08` | the write service accepted a root that carried the console's `application_id` and no console schema, and the dry run then wrote ten tables and +90 112 bytes into it; a WAL store and a hot-journal root the reader refuses were accepted too | one predicate, `gate.probe_refusal`, is now the write service's and the opener's own rule: absent, a symlink, a directory or a file that is not a database, a non-empty journal sidecar, a journal mode other than `delete`, a foreign `application_id`, and `sqlite_master` carrying `runs`. It opens the file `mode=ro` and reads two PRAGMAs, one `sqlite_master` row and the file header, so the check itself creates nothing (`RD-133`, `RD-134`) | the stamped-empty dry run answers `no_state` and the file stays at 8 192 bytes; the WAL store, the 512-byte hot journal, the foreign `application_id` and the writer-held store are each refused with the store byte-identical and no sidecar created, and the same call succeeds once the adversary is removed |
| `RG-09` | the `file:` URI was not percent-encoded, so a root whose path carries `#` made a refusal path create a zero-byte file at the truncated prefix, in `bridge`, `reader` and `gate` | one constructor, `gate.read_only_uri` = `Path(os.path.abspath(...)).as_uri() + "?mode=ro"`, adopted by all three modules (`RD-135`) | one item per module: the store under `…/wei#rd/` is read by `bridge.state_refusal`, by `ReadOnlyStore` and by `gate.application_id_of`, and no byte appears at the truncated prefix; `read_only_uri` contains no `#` |
| `RG-10` | the zero-`WARNING` control filtered the wrong case: it tested `startswith("WARNING")` while the tier writes `warning`, so a lower-case plant left it green | `server.warning_lines` matches without regard to case, and the refusal item asserts through it (`RD-136`) | the control takes its plant from the shipped writer - `ConsoleServer.handle_error` under a planted exception - and the filter catches it; with the filter back to `WARNING` the control reddens |
| `RG-11` | a test cited `R-OG-8.11`, which is not in force; a second citation of the same id was in `test_web_service` | both citations now name the clause the items assert (`R-OG-8.6`, `R-OG-8.4`), and `ClauseCitationTests` compares every id cited under `tests/` and `orchestration/` with the spec's own set, with the two planted decoy ids named (`RD-137`) | the guard reddened on `['R-OG-8.11']` before the second citation was removed and is green after; its control asserts the returned id is absent from the spec |
| `RG-12` | `R-A-48`'s three-path Check does not hold and only a `RD-*` row carried it, with no owner and no reopen condition | the measured two-path equality stands — `web/client.py` imports no network module and delegates the socket to `bridge` — and `RS-141` carries the amendment owed to the next `spec/` write; the stale comment that promised the third path is replaced (`RD-138`) | `tests/test_static_scans.py` asserts the equality it measures and its comment now names `RS-141`; the amendment itself is **owed**, not made, because this run may not write `spec/` |
| `RG-13` | the implement step's evidence claimed a green the gate does not reliably produce | five consecutive full-discover runs are recorded, not one (`RS-143`) | `Ran 1972 tests`, `OK (skipped=11)` on all five (§4) |
| `RG-14` | five adversary roots of the write-service precondition had no item: a foreign `application_id`, a writer-held store, a stamped-but-empty database, a WAL store and a metacharacter in the path | the five land as items in `AbsentStateTests`, plus the hot-journal root the review folded in (`RS-144`) | each answers `no_state` with the root unchanged, and each is paired with the control that the same call is served once the adversary is gone |
| `RG-15` | `R-OG-6.5`'s "the value matches `status` line 1" was asserted nowhere | `PhaseMatchTests` compares the rendered run page's phase with `views.status_lines(...)[0]` on a forged value and on a recorded one (`RS-145`) | the forged `staging<script>` prints `unknown` on both surfaces and is never echoed; the recorded `prod` prints `prod` on both |

### Red-first lines measured in the third-review fix round

| Finding | Line |
| --- | --- |
| `RG-07` | with `ConsoleHandler._drain_body` patched to a no-op: `5 runs: 0 green, 5 red` on the 300-attempt item; shipped: `5 runs: 5 green` |
| `RG-08` | with `gate.probe_refusal` replaced by the previous stamp-only predicate: 4 items → 5 red entries (the stamped-empty, WAL and hot-journal roots among them); shipped: 4 green |
| `RG-09` | with `gate.read_only_uri` replaced by the unencoded form: 3 items → 3 red, and a stray byte at the truncated prefix; shipped: 3 green |
| `RG-10` | with the filter spelled `WARNING`: the control item reddens, because the shipped writer's line is lower case; shipped: green |
| `RG-11` | the guard itself, before the last citation was removed: `AssertionError: Lists differ: ['R-OG-8.11'] != []`; after: green |
| `RG-12` | no line: a reservation with an owner and a reopen condition, not a code change |
| `RG-13` | no line: five runs of the gate, recorded as five |
| `RG-14` | no line: the items are new and green on their first run against the fixed predicate; the predicate's red-first line is `RG-08`'s above |
| `RG-15` | with `views_json.run_detail` returning the raw stored phase: the differential reddens and the page answers `503`; shipped: green |
```

The probe scripts are `build/previews/review4/reproof.py` and
`build/previews/review4/rg07_stability.py`; they are scratchpad, not carriers.

### A.7 The Annex — the eight modules and their floors

| Module | Increment | Items (was) |
| --- | --- | --- |
| `test_web_routes` | `W0` | 24 |
| `test_web_read_api` | `W1` | 44 |
| `test_web_pages` | `W2` | 30 (was 28) |
| `test_web_hygiene` | `W2` | 39 (was 37) |
| `test_web_profiles` | `W3` | 24 |
| `test_web_providers` | `W4` | 29 |
| `test_web_service` | `W5` | 71 (was 65) |
| `test_web_security` | `W6` | 43 (was 41) |

The eight modules now total **304** (24 / 44 / 30 / 39 / 24 / 29 / 71 / 43). The
twelve-module guard set, read as one run, is still `Ran 197 tests`, `OK`,
`skipped=0`.

### A.8 Two census corrections (`RS-147`, `RS-149`)

- §12's `RG-01` row says `AbsentStateTests` carries "nine items". The class now carries
  **sixteen**: the six of this round are the stamped-but-empty, WAL, hot-journal,
  foreign-`application_id`, writer-held and hash-path roots.
- §4's key-absence row is worded wider than the item behind it: the fixture's store
  bytes deliberately **do** carry the planted key, so the write limb is evidenced for
  the read path only. Scope the row to the read path.

## B. For `docs/releases/v2.4.0.md` — the Documentalist's version inputs

### B.1 "Verification results" — replace the full-discover row and add four

| Check | Result |
| --- | --- |
| Full discover on the project driver | `Ran 1972 tests`, `OK (skipped=11)`, exit 0 — **five consecutive runs** |
| Twelve-module guard set | `Ran 197 tests`, `OK`, `skipped=0` |
| A refused request that carries a body | the refusal arrives: 200 `403`s, 50 `404`s and 50 `405`s with a body each answer their status and sentence (`RG-07`) |
| A root that is not a console store | refused with `no_state` and no byte created: absent, zero bytes, stamped-but-empty, WAL, foreign `application_id`, hot journal, writer-held, symlinked, a directory, not a database (`RG-08`) |
| A root whose path contains `#` | read, not fragmented: the store is served and no byte appears at the truncated prefix (`RG-09`) |

### B.2 "Limitations" — add two lines and amend one

- "**The drain that keeps a refusal readable is bounded**: a request declaring more
  than 65 536 bytes still closes with bytes unread (`RS-151`)."
- "**The journal mode is read from the file header**, so a non-persisted mode set by a
  live writer is invisible to the check (`RS-152`)."
- amend the write-service limitation: the precondition is now the read tier's own
  predicate — absent, a symlink, a directory, not a database, a foreign
  `application_id`, a journal mode other than `delete`, a hot journal **and the console
  schema** — so a stamped but schema-less file is refused instead of being initialised
  by a dry run (`RD-133`); and `R-A-48`'s import equality names the **two measured**
  paths, with the amendment to three owed to the next `spec/` write (`RS-141`).

### B.3 "Status" — one figure to update

Replace "suite green at 1957 items with 11 skips" with "suite green at 1972 items with
11 skips, on five consecutive full-discover runs". The paragraph's last two sentences
about the merge, the push, the `v2.4.0` branch and the tag stay verbatim: they are the
console operator's acts, not this run's.

## C. What the Documentalist reported, and how each row was settled

Folding this file raised seven questions; all seven are settled in the carriers of the
same commit (`RD-140`), not left as observations:

1. `RS-136`…`RS-145` was wider than the register's closure: **eight** rows close, and
   `RS-141`/`RS-142` stay in force. Both carriers and this file now say so by id.
2. `AbsentStateTests` carries **sixteen** items: the ten the note used to claim plus the
   six of this round.
3. "the times below" had no referent: the five run times are now in the note's §4 and in
   the register's gate rows.
4. The release document's two overlapping "root with no store" rows are **merged** into
   one row naming every refused shape.
5. The duplicated red-first heading is renamed in §13, so each anchor resolves once.
6. §1 now names this fourth commit and §10's item 15 cites §13's table; §2's precondition
   enumeration points at `gate.probe_refusal`'s limb list instead of standing as the
   current one.
7. The key-absence row is scoped to the read path, as `RS-147` asked.
