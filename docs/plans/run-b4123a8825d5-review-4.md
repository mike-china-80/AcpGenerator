# Review of run b4123a8825d5 — fourth round

Step `review`, phase `dev`. Reviewed commit **`5bf8a24`** on
`task/orchestrator-gui-v2.4.0`, the implement step that closed the six defects and three
missing-evidence rows of the third review. Worktree clean before and after every
measurement.

Plan of record: [`run-b4123a8825d5-plan.md`](run-b4123a8825d5-plan.md), revision 2.
Third review: [`run-b4123a8825d5-review-3.md`](run-b4123a8825d5-review-3.md) (`fail` at
`495495c`). Register:
[`../tasks/run-b4123a8825d5-decisions.md`](../tasks/run-b4123a8825d5-decisions.md).
Request: [`spec/orchestrator_gui.md`](../../spec/orchestrator_gui.md).

## 1. Verdicts

| Role | Verdict | Basis |
| --- | --- | --- |
| `tester` (independent session) | **pass with findings** | nine of nine rows reproduce closed; gate green 5 of 5; two minor findings (`F1` the drain's 10 s head-of-line block, `F5` an overstated control claim) and six advisories; the `RG-07`, `RG-08`, `RG-09`, `RG-10` and `RG-11` closures re-proved red-first on copies |
| `itso` (independent session) | **fail-at-this-commit** | one low defect in `RG-08`'s own limb (`SD-1`: a forged `runs` table is accepted by both tiers and the dry run writes 9 tables), one low in the new drain (`SD-2`: the bound is per-receive, not one deadline), three informational rows; the release-level verdict stays `WITHHELD` (`RS-14`) |
| Project Lead (this record) | **fail** | five minor defects (`RG-16`…`RG-20`) and two missing-evidence rows (`RG-21`, `RG-22`). One measurement carries the verdict: **a refusal path still creates a byte** (`RG-16`, a 32 768-byte `state.sqlite3-shm`), the same class as `RG-01`/`RG-09`, on the predicate this round rebuilt |

**What changed since the third review.** All nine rows are **closed**, and this review
re-proved them rather than reading them (§3). The gate is green (my three runs, the
tester's five), the predicate refuses every adversary root the third review named, and
the carrier censuses hold. The findings below are new ground one step in: the predicate's
schema limb is a table *name* (`RG-17`), its sidecar limb covers `-journal` and not
`-wal` (`RG-16`), the drain's stated bound is not its actual one (`RG-18`), and two
carriers state more than the items measure (`RG-19`, `RG-20`). No major defect: the
increments `W0`…`W7` are present, demonstrated and not re-opened.

Phase `dev`, so nothing here stops the step (`agents/team_lead.md` rule 10). No question
is returned to the operator: every open item is a defect the implement step can fix or a
reservation with an owner and a reopen condition. A defect implement can fix still fails
the review, and all five can.

## 2. What was executed

Project driver (`cd tests && ../.venv/Scripts/python.exe -B -m unittest …`), CPython
3.14.10 / `sqlite3` 3.50.4 / `os.name == "nt"` / `AF_UNIX` absent. The two specialists
measured in independent sessions; the figures below are this review's own runs, except
where a row says otherwise. Scripts and outputs: `build/review4/` (untracked).

| # | Command or fixture | Observed |
| --- | --- | --- |
| 1 | full discover, **three consecutive runs** | `Ran 1972 tests`, `OK (skipped=11)`, exit 0 each: 136.9 s, 135.5 s, 133.2 s — floor 1860 met 3 of 3 |
| 2 | twelve-module guard set of plan §10.1.1 | `Ran 197 tests`, `OK`, `skipped=0` (72.7 s) |
| 3 | the eight verification modules, one run each | 24 / 44 / 30 / 39 / 24 / 29 / 71 / 43 = **304**, every module `OK` — the note's Annex exactly |
| 4 | refused `POST` with a body, shipped: 200 × `403` + 50 × `404` + 50 × `405` | **300 of 300** answered their status and their sentence, 0 aborts |
| 5 | the same, `_drain_body` patched to a no-op, two independent runs | **2 and 3 aborts** in 300 (`ConnectionAbortedError: [WinError 10053]`), at all three refusal kinds — the item is load-bearing |
| 6 | refused `POST` with a **100 000-byte** body (over `MAX_DRAIN_BYTES`), 300 attempts | 300 of 300 answered, **0 aborts** — `RS-151`'s reopen condition is not triggered |
| 7 | refused `POST` with `Transfer-Encoding: chunked` and no `Content-Length`, 120 attempts | 120 of 120 answered `403`, **0 aborts** — the shape is undrained but not demonstrated to lose its answer (`RS-154`) |
| 8 | a peer that declares `Content-Length: 60000` and sends 10 bytes | the `405` answers after **10.00 s**; bodyless `POST` after 0.00 s; body fully sent after 0.00 s (`RG-18`) |
| 9 | nine adversary roots, each against `gate.probe_refusal`, `reader.ReadOnlyStore`, `bridge.state_refusal` and a confirmed dry run, with a whole-root byte census before and after | stamped-empty → `no-schema`; WAL → `journal-mode`; 512-byte journal → `hot-journal`; foreign `application_id` → `application-id`; zero-byte → `application-id`; directory → `not-a-file`; every one refused by all three tiers with **no file created, no byte moved**; `wei#rd` and `pct%2froot` served, **no stray byte** at a truncated prefix |
| 10 | a **stale 256-byte `-wal` beside a delete-mode store** (header `b'\x01\x01'`) | all four tiers refuse (`journal-mode`) **and each creates a 32 768-byte `state.sqlite3-shm`**, which outlives the refusal; state file digest unchanged (`RG-16`) |
| 11 | the same fixture with a `-shm` only, and with a zero-length `-wal` | nothing created; the root is accepted by all four — the limb needs a **non-empty** `-wal` |
| 12 | `gate.probe_refusal` patched to `return None`, dry run on a stamped-empty root | 4 096 → **94 208 bytes**, reply `ok` — the guard is load-bearing (`RG-08` closed) |
| 13 | `gate.read_only_uri` patched to the unencoded form, valid store under `wei#rd` | refusal **and** a zero-byte `wei` at the truncated prefix — the helper is load-bearing (`RG-09` closed) |
| 14 | `server.warning_lines` patched back to `startswith("WARNING")` | the new control item **reddens**, the "no warning line" item stays green (its assertion is emptiness) — `RG-10` closed |
| 15 | clause census over every `*.py` under `tests/` and `orchestration/` | **56 ids cited, 67 in force**; the cited-but-absent set is exactly `{R-OG-12.9, R-OG-99.9}`; `R-OG-8.11` is gone (`RG-11` closed) |
| 16 | a stamped root carrying `CREATE TABLE runs (tag TEXT)` | `probe_refusal` `None`, opener **accepts**, `state_refusal` `None`, `gate.measure` `DEGRADED`; the confirmed dry run grows the file **8 192 → 86 016 bytes, 1 → 10 tables** (`RG-17`) |
| 17 | `gate.measure` on the nine roots | `UNMEASURED` for hot-journal, foreign id, zero-byte, absent and directory; **`DEGRADED`, admitted with the opt-in, for stamped-empty, WAL and the stale-`-wal` root** that both other tiers refuse (`RG-20`) |
| 18 | `AbsentStateTests`, `PhaseMatchTests`, `ClauseCitationTests` | 16, 2 and 2 items — the note's "sixteen" is measured, not copied |
| 19 | authority and working spec at HEAD | `1f721272…5420`, 4572 lines; `efceb487…c49ea`, 626 lines — both unchanged, no re-pin owed |
| 20 | `git log --oneline 98cee4a..HEAD -- spec/ old_spec/` | 0 commits; `git rev-list --merges main..HEAD` → 0; `git tag --points-at HEAD` → none |
| 21 | `git grep -n docker -- tests/ orchestration/web/`; `git grep -n 'HTTPConnection(' -- tests/` | 0; 6 sites, every one `127.0.0.1` or `gui.HOST_ADDRESS` |
| 22 | secret scan over `git diff main...HEAD` (62 files, +11 340/−245) | no credential, token value, key material or user path; the key-shaped literals are the synthetic `PLANTED_KEY` fixture and the `api_key` field name; the only `C:\Users`-shaped hit is a carrier sentence that quotes the scan |
| 23 | `git status --porcelain` before and after every measurement | empty |

## 3. Closure of the third review's nine rows

| Finding | Status | Proof at `5bf8a24` |
| --- | --- | --- |
| `RG-07` the gate is not reliably green; a refused request whose body is never read loses its answer | **closed** | `_drain_body` before every early refusal; 300 of 300 refusals answered (row 4); with the drain patched away 2 and 3 aborts in 300, at all three kinds (row 5); the tester measured the item 5 of 5 green shipped and 5 of 5 red patched; five full-discover runs green (row 1, tester) |
| `RG-08` the write service accepts a stamped schema-less / WAL / hot-journal root and the dry run writes the schema | **closed** | one predicate, `gate.probe_refusal`, shared by the write service and the opener; every adversary root refused with no byte created (row 9); patched away, the same dry run writes 10 tables (row 12). **One limb is left open and returned as `RG-17`** |
| `RG-09` the unencoded `file:` URI creates a byte on a refusal path | **closed** | one constructor, `gate.read_only_uri`; `#` and `%` roots served, no stray byte; patched away, the byte returns (row 13). **A different creation on a refusal path is returned as `RG-16`** |
| `RG-10` the zero-`WARNING` control cannot redden | **closed** | case-blind filter with a plant taken from the shipped writer; reverted, the control reddens (row 14) |
| `RG-11` a test cites `R-OG-8.11`, which is not in force | **closed** | both live citations corrected and a citation guard with its own control; census 56/67 with only the two named decoys (row 15) |
| `RG-12` `R-A-48`'s three-path Check does not hold and no reservation carried it | **closed** | `RS-141` in force with the `spec_specialist` + `itso` owner and a reopen condition; the pair measures two paths and asserts `client.py`'s absence. The amendment is owed, not made (`RD-63`) |
| `RG-13` the evidence claimed a green the gate does not reliably produce | **closed** | five runs recorded as five; three more here (row 1). See `RG-21` for what the identity still does not establish |
| `RG-14` five adversary roots have no item | **closed** | five items in `AbsentStateTests` plus the `#`-path item; all six re-measured behaviourally (row 9). The *removal-control* claim is overstated → `RG-19` |
| `RG-15` `R-OG-6.5`'s "the value matches `status` line 1" is asserted nowhere | **closed** | `PhaseMatchTests`: forged `staging<script>` prints `unknown` on the page and on `status` line 1, never echoed; a recorded `prod` prints `prod` on both |

The second review's `RG-01`…`RG-06` and the first review's `RV-01`…`RV-12` remain closed.

## 4. Defects returned to the developer

| # | Sev | Defect | Evidence | Fix |
| --- | --- | --- | --- | --- |
| `RG-16` | minor | **A refusal path still creates a byte: a non-empty stale `-wal` beside a `delete`-mode store makes every tier write a 32 768-byte `state.sqlite3-shm` before it refuses.** The predicate's sidecar limb covers `-journal` only (`gate.JOURNAL_SIDECAR`), and the header limb sees `b'\x01\x01'` — a delete-mode store — so the probe proceeds to its `mode=ro` open; SQLite promotes the connection to WAL because of the leftover sidecar and writes the wal-index, and only then does the `PRAGMA` answer `wal`. `R-OG-4.7`'s "no creation of a missing file" fails, and the mechanism is **inherited** from the earlier tier rather than introduced by this commit — but this commit's carriers now claim otherwise ("the check itself creates nothing", and the release document's "a dry run, a refused control and a mistyped `--root` create no directory, file…") | measured four ways at this commit: `gate.probe_refusal` → `journal-mode` + `-shm` 32 768; `reader.ReadOnlyStore` → `REFUSAL_JOURNAL` + `-shm`; `bridge.state_refusal` → its refusal + `-shm`; `bridge.handle(dry run)` → `no_state` + `-shm`; `gate.measure`/`application_id_of` create it at start-up too. State file digest unchanged in all. A `-shm`-only fixture and a zero-length `-wal` create nothing (the limb needs a **non-empty** `-wal`). The shipped item `test_web_service.py:569` cannot see it: it **unlinks** both sidecars before the call, so the header reads `2,2` and the probe refuses at the header limb; `git grep -n '\-wal' -- tests/` returns that one line and nothing else; the tester's follow-up confirmed the four sightings independently and confirmed that no shipped item reddens (71 / 23 / 18 / 8 items, all `OK`) | refuse a root carrying a **non-empty `-wal` or `-shm` sidecar** before any open — the same rule `hot_journal` already applies to `-journal` — and add one item per tier on this fixture, keeping the existing assertion pattern (it reddens on it). Then the docstring, `RD-133`, the note's §13 row and the release document's sentence can keep their claim |
| `RG-17` | minor | **The schema limb is a table *name*, not a console store: a one-statement forgery is accepted by both tiers and the confirmed dry run then writes the schema into it.** `probe_refusal` asks only `SELECT 1 FROM sqlite_master WHERE type='table' AND name='runs'`, so `PRAGMA application_id=<console id>; CREATE TABLE runs (tag TEXT)` satisfies it. This is `RG-08`'s own class one PRAGMA further in, and the docstring ("carrying … **the console schema**"), `RD-133`, the note's §13 row and the release document all state more than is measured | measured: `probe_refusal` `None`, opener **ACCEPTED**, `state_refusal` `None`, `gate.measure` `DEGRADED`; the confirmed dry run answers (this review's one-column forgery `internal`, the ITSO's console-column forgery `ok`) and the file grows **8 192 → 86 016 bytes, 1 → 10 tables** (`agents`, `attempts`, `audit`, `question_options`, `questions`, `run_env`, `runs`, `sandboxes`, `steps`, `tokens`). `runs` as a **view** is correctly refused, which is what shows the limb is a name test | require the console's `runs` **column set** (`PRAGMA table_info(runs)` ⊇ the seven columns) — compatible with the `ISO-4-02` fixture, which drops `steps` and keeps `runs` — **or** narrow the claim to "a table named `runs`" in the docstring, `RD-133` and the two carriers and carry the residual as a reservation. One item per tier on the forged root, asserting the root's sha256 and table census are unchanged after a confirmed dry run |
| `RG-18` | minor | **The drain's bound is not the bound the code claims: it is per-receive, so an under-delivered declared body blocks the single serving thread for the full read timeout and a dripping peer holds it without limit.** `_drain_body`'s docstring says the read is "bounded by the connection timeout, so a peer that declares more than it sends costs one timeout and never an unbounded read"; each successful `recv` re-arms the per-operation timeout, so the honest bound is `65 536 × timeout`. The fix moved the refusal from immediate to up to 10 s — a latency regression on the path `RG-07` touched | this review: `Content-Length: 60000` with 10 bytes sent → the `405` after **10.00 s**; bodyless → 0.00 s; complete body → 0.00 s. Tester: the same three probes 10.01 / 10.00 / 10.00 s against the shipped tier and **0.00 s** on a copy with the drain a no-op, and a concurrent `GET /` served after **9.01 s**. ITSO: a 1 byte / 400 ms drip held the worker **≥ 25 s** while a second client timed out. No clause is breached (`R-OG-4.10` asks for a read timeout and the answer is delivered after it), and a drip on the request line already held the worker before this commit | compute **one deadline** from the request's first byte and shrink `settimeout` per read, so inbound progress cannot extend it; restate the docstring; add one item asserting the refused answer's latency stays under the budget while a drip is in flight. Wording-only alternative: "bounded by a peer that stops sending", carried as a reservation |
| `RG-19` | minor | **The evidence overstates the removal controls:** register §2.13's `RS-144` closure and the note's §4 `RG-08` row both say "each is paired with a control that the same call succeeds once the adversary is removed", and **2 of the five** named roots carry one — the writer-held and the `#`-path item (the hot-journal item does too, and is not one of the five). `RS-147`'s class, in the row that closes `RG-14` | read `tests/test_web_service.py:528-650`: `assertIsNone(...)`/`bridge.OK` appear only in the hot-journal, writer-held and hash-path items; the stamped-empty, WAL and foreign-`application_id` items assert only the refusal and byte identity, which a read-only open satisfies unconditionally | add the removal control to the three items (one line each), or reword the two carriers to name the two roots that carry one. The behaviour itself was verified by the tester and by this review outside the items (row 9) |
| `RG-20` | minor | **A shipped docstring states a third tier's behaviour that is not true.** `bridge.py`'s module header says "The gate answers `UNMEASURED` and the reader refuses the same roots; this is the third tier applying the same rule rather than being the one that writes". Measured, `gate.measure` applies a **weaker** predicate — presence, hot journal and `application_id` — so a stamped schema-less root, a WAL store and a stale-`-wal` root measure `DEGRADED` and are **admitted** with the opt-in while both other tiers refuse them. The sentence was true before this commit, when all three refused the same set; this commit added two limbs to two tiers only | row 17: `measure` → `DEGRADED`, `admit(…, True)` → `True` for stamped-empty, WAL and stale-`-wal`; `UNMEASURED` for hot-journal, foreign id, zero-byte, directory. The served consequence is fail-closed: the console binds and answers `503` with one masked line per read (`R-OG-8.4` clean, measured) | either route `measure` through `probe_refusal` and keep its mode measurement on top, or restate the sentence as what is measured (the gate answers presence, stamp and a hot journal; the opener answers the store's shape). One item asserting the three tiers' verdicts agree on the five adversary roots |
| `RG-21` | missing evidence | **The gate's green identity is measured, not established.** A **second**, different failure mode exists beside `RS-122`: the ITSO measured 1 red in 3 full-discover runs — `test_orchestration_monitoring_gui.MutantConstructorControlTests` with `ModuleNotFoundError: No module named 'mutant_about_mutant_o1d94aet.monitor'`. The item's module is untouched by this run's diff (`git log 98cee4a..HEAD` over it → 0 commits), is green 12 of 12 in isolation at this commit, and the same session's other runs and this review's three and the tester's five — in the same window, on the same box — were green | the five-plus-five green runs in register §5 are **ten observations**, not a bound; a load- or order-dependent failure in a synthetic-package import path is not excluded | `tester` + `developer`: name the mechanism (the synthetic package name's `reload`/`sys.modules` interaction, or a `__pycache__` copied mid-write), fix the item, then re-measure five consecutive runs **on an unloaded box**, and record the observation count and the load condition with the figure |
| `RG-22` | missing evidence | **Two of the shapes `RG-07`'s own text names have no item.** `RG-07` named `403`, `404`, `405` **and `431`**; the regression item exercises the first three (200/50/50) and the header-cap path has no body-carrying attempt anywhere. And no item covers a **`%`** in the root path, although the hazard the URI fix addresses is percent-decoding — only `#` has items, three of them, one per tier | `grep -n 431 tests/test_web_security.py` → no hit; the only `431` item sends a **bodyless `GET`**. `grep -rn "we%" tests/` → no hit. Both behaviours are sound when measured outside the items: `431` with a fully sent body answers in 0.00 s (tester), and a `%`-encoded root is served by all three tiers with no stray byte (row 9, tester) | one attempt-loop for the `431` refusal with a body, and one `%`-path item per tier. Neither is a behaviour defect; both are the coverage the round claims |

`RG-16` and `RG-17` are the two that matter: both are "a byte moves where the round says
none does", one on distance from the state file and one inside it. `RG-18` is the only
behavioural regression the fix introduced, and it is a bound, not a breach.

## 5. Advisories, recorded as reservations and not as defects

| # | Subject | Measured |
| --- | --- | --- |
| `RS-154` | a body announced with `Transfer-Encoding: chunked` and no `Content-Length` is never drained, so `RG-07`'s class is uncovered on that request shape (`_drain_body` keys on `Content-Length`) | this review 120 attempts and the tester 200: **0 aborts, every refusal delivered**. The shape is uncovered; the defect is not demonstrated. Not named by `RS-151` |
| `RS-155` | the `RG-07` regression item covers `403`/`404`/`405`; `431` has no body-carrying attempt although `RG-07` named it | behaviour sound (0.00 s with a complete body on the shipped tier). This is the coverage limb of `RG-22`, kept as a reservation because the assertion that would carry it is one loop |
| `RS-156` | no item covers a `%` in the root path, the character the URI hazard is really about | behaviour measured correct by both sessions; the second limb of `RG-22` |
| `RS-157` | `ClauseCitationTests.test_the_guard_bites_on_the_id_the_review_returned` asserts that `R-OG-8.11` is **absent** from the spec, while `RS-85` records `R-OG-8.8`–`8.11` as wording **owed to the next `spec/` write**. The day that write lands, the control fails for the right reason and the wrong conclusion | the item is green today (`grep -c` → 0) and reddens correctly on an injected citation (measured). The pin is on a state the register intends to change |
| `RS-158` | the note now carries **thirteen** numbered sections plus the Annex; plan §11 fixes twelve sections plus an annex and `RD-121` still records twelve, and no test pins the count | `grep -n '^## ' docs/tasks/orchestrator-gui-v2.4.0.md` → `1.`…`13.`, then `## Annex`. The new §13 is deliberate and recorded in the contributions file; the plan and `RD-121` were not amended with it |
| `RS-159` | the gate's determinism is not established: `RS-122` remains in force (its own item, `test_orchestration_delivery_stale`), and this review adds a second, independent identity (`RG-21`). Ten green runs out of eleven across three sessions in one window do not discharge either | see `RG-21`. Recorded so no later reader takes "ten green runs" as a bound |
| `RS-160` | the ITSO's consultation gap: the **CISA KEV** catalogue and its JSON feed, and the PSF security page, refuse automated access, and GHSA/OSV answer only their application shells. KEV membership is therefore asserted from NVD's own `cisaExploitAdd` mirror (0 occurrences across the 15 matching SQLite records) — corroboration, not the catalogue | recorded with sources and timestamps in the ITSO's session; the gap is a source-access gap, not a finding of exploitation |
| `RS-161` | the ITSO's consultation **widens** `RS-121`: the bundled SQLite 3.50.4 now carries eight further identifiers in the same "before 3.54.0" window (`CVE-2026-119372`, `119373`, `119374`, `119377`, `119378`, `119379`, `119586`, `119591`, plus `2025-70873` on the extension loader). No High or Critical item is **reachable** — no FTS3/4/5 table, no RTree, no session extension, no authorizer, no CLI, every statement a module literal, `mode=ro` with `query_only=1` — and no EPSS score exceeds 0.016 | fix requires a CPython build bundling SQLite ≥ 3.54.1, which pinning cannot deliver |
| `RS-162` | a **hard link** to a store outside the root is accepted by both tiers: the predicate's `is_symlink()` limb does not cover hard links, and no clause names them | measured by the ITSO (accepted by both). The failure needs a local account able to create the link inside the root, which already implies control of it |
| `RS-163` | the `R-A-48` amendment owed under `RS-141` must cover the clause **body**, not only its Check: the authority says "`client.py` only connects", while `client.py` asks `bridge.connect` and `bridge.py` holds both the connector and the listener | measured: `orchestration/` importing a network module is exactly `{bridge.py, web/server.py}`; an amendment that fixes the Check to two paths and leaves the body would keep a second inaccuracy in force |

## 6. Specialist findings: what is sustained, what is not

| Finding | Disposition |
| --- | --- |
| `itso` `SD-1` — a forged `runs(tag)` table is accepted by both tiers and the dry run writes the schema | **sustained, and reproduced by this review**, as `RG-17`; severity kept at low, class named as `RG-08`'s |
| `itso` `SD-2` — the drain's bound is per-receive, not one deadline | **sustained** as `RG-18`, with this review's and the tester's latency figures added; recorded as a regression of the fix's own path, not a new class |
| `itso` `SD-3` — `gate.measure` is a third, weaker predicate | **sustained** as `RG-20`, and paired with the shipped docstring that says the opposite |
| `itso` `SD-4` — 1 red in 3 full-discover runs | **not sustained as a regression of this diff**: the module is untouched by the run, the item is green 12 of 12 in isolation, and every other run in the same window was green. The observation is recorded as `RG-21` / `RS-159`, because it bears on the gate's identity and `RS-122`'s class |
| `itso` `SD-5` — the consultation gap | **sustained as an advisory**, `RS-160` |
| `tester` `F1` — the drain's 10 s head-of-line block | **sustained** as `RG-18`, jointly with `SD-2`; the two sessions measured the same mechanism from opposite ends |
| `tester` `F2` / `F3` / `F4` — the `431` gap, chunked bodies, the `%` path | **sustained as reservations** `RS-155`, `RS-154`, `RS-156`; the behaviour is sound in all three, the coverage is not there |
| `tester` `F5` — "each is paired with a control" holds for 2 of 5 | **sustained** as `RG-19`; a carrier overstatement of exactly `RS-147`'s class, in the row that closes `RG-14` |
| `tester` `F6` / `F7` / `F8` — thirteen sections, the citation control's pin, the gate's determinism | **sustained as reservations** `RS-158`, `RS-157`, `RS-159` |
| `tester` "no vacuous item in scope" | **sustained** for the ticked items; `RG-16` is the one place where an assertion exists and is applied to a fixture that cannot falsify the claim |

This review's own `RG-16` was not found by either specialist; the tester reproduced it in
a follow-up session on a fresh-root-per-call fixture and confirmed that no shipped item
reddens on it.

## 7. Scope boundary, measured

No merge (`git rev-list --merges main..HEAD` → 0), no tag (`git tag --points-at HEAD`
empty), no write under `spec/` or `old_spec/` by any commit of this run
(`98cee4a..HEAD` → 0 commits). The authority blob is the one the plan measured
(`1f721272…5420`, 4572 lines) and the working spec is unchanged (`efceb487…c49ea`, 626
lines), so no re-pin pair and no gate re-issue are owed. No secret is committed: the
key-shaped literals in the branch diff are the synthetic `PLANTED_KEY` redaction fixture
and the `api_key` field name, and neither is a credential.

## 8. Not claimed by this review

No browser, rendered pixel, contrast measurement, focus traversal or
assistive-technology pass (`BLK-WEB-RENDER`, `RS-04`); no real `AF_UNIX` bind, so
`R-OG-8.6`'s service-present limb and the query-to-live-rotation round trip stay
mock-level (`RS-72`, `RS-93`); no real symlink (`WinError 1314`) and no hard-link clause
(`RS-162`); no `0600`/`0700` evidence (`BLK-POSIX-MODE`, `RS-02`); no container, image,
healthcheck or `SIGTERM` (`RS-01`); no live Ollama reachability (`RS-86`); no security
clearance — the ITSO's release-level verdict stays `WITHHELD` (`RS-14`) because no
security clause of the authority moved. The live `.acp-orchestrator/` was never opened;
nothing but `127.0.0.1` was contacted; no Oracle connection was made. The gate figures
are three runs here and five in the tester's session, not a determinism proof (`RS-159`).

## 9. Reservations opened here

`RS-154`…`RS-163` and `RD-141`…`RD-146` in
[`../tasks/run-b4123a8825d5-decisions.md`](../tasks/run-b4123a8825d5-decisions.md) §1.6
and §2.14, each with an owner and a reopen condition. Load-bearing: `RS-157` (`RG-19`'s
carrier class), `RS-159` (`RG-21`, the identity the gate does not establish) and `RS-161`
(`RS-121`'s widened CVE set).

## 10. Contributions for the task-note owner

Markdown the `documentalist` folds into
[`../tasks/orchestrator-gui-v2.4.0.md`](../tasks/orchestrator-gui-v2.4.0.md) when the
next implement commit closes `RG-16`…`RG-22`; the figures are this review's, not
predictions.

**Verification, fourth review (commit `5bf8a24`).**

| Check | Result |
| --- | --- |
| full discover, project driver, three runs (this session) | `Ran 1972 tests`, `OK (skipped=11)`, exit 0 ×3 — 136.9 / 135.5 / 133.2 s; floor 1860 met 3 of 3 |
| full discover, five runs (tester session) | `Ran 1972 tests`, `OK (skipped=11)`, exit 0 ×5 |
| full discover, three runs (ITSO session) | `Ran 1972 tests`: `OK (skipped=11)` ×2 and `FAILED (errors=1, skipped=11)` ×1 (`test_orchestration_monitoring_gui`, green 12/12 in isolation) — `RG-21` |
| twelve-module guard set | `Ran 197 tests`, `OK`, `skipped=0` |
| the eight verification modules | 24 / 44 / 30 / 39 / 24 / 29 / 71 / 43 = **304**, every module `OK` |
| skip census | 11 = 6 PTY + 5 Windows-interpreter, all inside `test_achat_*` |
| blobs | authority `1f721272…5420`/4572, working spec `efceb487…c49ea`/626 — unchanged |
| the nine third-review rows | **9 of 9 closed**, five of them re-proved red-first on copies (`RG-07`, `RG-08`, `RG-09`, `RG-10`, `RG-11`) |
| refusal delivery | 300 of 300 refusals answered with a body; 0 aborts at `100 000` bytes; 0 at 120 chunked attempts; with the drain patched away 2–3 aborts per 300 |
| the predicate | nine adversary roots refused by all three tiers with no byte created, and the guard proved load-bearing (4 096 → 94 208 bytes with it patched away) |
| the one-URI rule | `#` and `%` roots served with no stray byte; the unencoded form recreates the byte |
| clause citations | 56 cited, 67 in force, exactly the two named decoys outside |

**Open at the fourth review:** five minor defects (`RG-16`…`RG-20`) and two
missing-evidence rows (`RG-21`, `RG-22`), plus ten advisories as `RS-154`…`RS-163`.
Coverage stays **55 behavioural + 5 refusal-rendered + 3 deferred of 63** (`RS-88`): no
clause moves bucket. `R-OG-4.7`'s "no creation of a missing file" limb is asserted on
fixtures that cannot falsify it (`RG-16`), which is an evidence defect, not a coverage
change.
