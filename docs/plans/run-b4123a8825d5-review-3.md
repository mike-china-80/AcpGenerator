# Review of run b4123a8825d5 — third round

Step `review`, phase `dev`. Reviewed commit **`495495c`** on
`task/orchestrator-gui-v2.4.0`, the implement step that closed the six findings of the
second review. Worktree clean before and after every measurement.

Plan of record: [`run-b4123a8825d5-plan.md`](run-b4123a8825d5-plan.md), revision 2.
First review: [`run-b4123a8825d5-review.md`](run-b4123a8825d5-review.md) (`fail` at `1cc2ec0`).
Second review: [`run-b4123a8825d5-review-2.md`](run-b4123a8825d5-review-2.md) (`fail` at `ae56d83`).
Register: [`../tasks/run-b4123a8825d5-decisions.md`](../tasks/run-b4123a8825d5-decisions.md).
Request: [`spec/orchestrator_gui.md`](../../spec/orchestrator_gui.md).

## 1. Verdicts

| Role | Verdict | Basis |
| --- | --- | --- |
| `tester` (independent session) | **pass with findings** | gate, floor, skip identity, guard set, the eight-module table, the blobs, the validate checklist and every `RV-*`/`RG-*` closure reproduce; 13 closures re-proved by reverting the behaviour on a hash-verified copy; two low defects (`F1`, `F2`), two missing-evidence rows (`F3`, `F4`), four advisories |
| `itso` (independent session) | **fail-at-this-commit** | two low defects in RG-01's own control (`SD-01` the `file:` URI is not percent-encoded; `SD-02` the precondition verifies a stamp, not a console store), one missing-evidence row (`SD-03`), six advisories; the release-level verdict stays `WITHHELD` (`RS-14`) |
| Project Lead (this record) | **fail** | six defects (`RG-07`…`RG-12`) and three missing-evidence rows (`RG-13`…`RG-15`) returned to the developer. Two measurements carry the verdict: the gate is **not reliably green at this commit** (`RG-07`) and a dry run still **writes 90 112 bytes and ten tables** into a root that is not a console store (`RG-08`) |

**What changed since the second review.** `RG-01`…`RG-06` are **closed**, and this
review re-proved each closure rather than reading it (§3). The delivered increments
`W0`…`W7` are all present, and their acceptance limbs reproduce (§2, rows 6–8). The
findings below are new ground: two sit inside the control that `RG-01`'s fix round
created (`RG-08`, `RG-09`), one is a control carrying the same vacuity that round was
meant to remove (`RG-10`), one is the run's own green criterion (`RG-07`), and two are
carrier defects (`RG-11`, `RG-12`).

Phase `dev`, so nothing here stops the step (`agents/team_lead.md` rule 10): every open
item is a defect returned on this branch or a reservation with an owner and a reopen
condition (§10). No question is returned to the operator. A defect the implement step
can fix still fails the review, and all six are fixable there.

## 2. What was executed

Project driver (`cd tests && ../.venv/Scripts/python.exe -B -m unittest …`), CPython
3.14.10 / `sqlite3` 3.50.4 / `os.name == "nt"` / `AF_UNIX` absent. The two specialists
measured independently; the figures below are the Project Lead's own runs.

| # | Command | Observed |
| --- | --- | --- |
| 1 | full discover, **five runs** | `Ran 1957 tests`, `OK (skipped=11)` ×3 (124.9 s, 126.6 s, 125.1 s) and **`FAILED (errors=1, skipped=11)`** ×2 (129.7 s, 120.4 s) — floor 1860 met on every run, the green identity met on **three of five** |
| 2 | the twelve-module guard set of plan §10.1.1, one run | `Ran 197 tests`, `OK`, `skipped=0` |
| 3 | the eight verification modules, one run each | 24 / 44 / 28 / 37 / 24 / 29 / 65 / 41 = **292**, every module `OK` — the note's Annex table exactly |
| 4 | `test_web_security` alone, eight runs | `41 tests`, `OK` ×7 and **`FAILED (errors=1)`** ×1 (`ConnectionAbortedError` at `getresponse()`) |
| 5 | `test_web_security.HeaderTotalityTests` alone, 25 runs | `OK` ×25 — the flake needs the wider module context, so it is not a single item's arithmetic |
| 6 | `git status --porcelain` after every run | empty |
| 7 | authority and working spec at HEAD | `1f721272…5420`, 4572 lines; `efceb487…c49ea`, 626 lines — both unchanged, no re-pin owed |
| 8 | `git log --oneline 98cee4a..HEAD -- spec/ old_spec/` | 0 commits — `RD-63` holds; the five `spec/` entries in `main...HEAD` belong to `d03f26a`, an ancestor of the run base (`RD-117`) |
| 9 | `git grep -n docker -- tests/ orchestration/web/` | 0 |
| 10 | `git grep -n 'HTTPConnection(' -- tests/` | 6 sites, every one `127.0.0.1` or `gui.HOST_ADDRESS` |
| 11 | `PENDING`, `DECLARED_COUNT` | `frozenset()`, 23 — all 23 declared modules on disk |
| 12 | note structure | 12 numbered sections, `## Annex` last; §11 carries **10** `RV-*` rows — `RG-04` and `RG-06` closed |
| 13 | every `R-OG-x.y` cited by `495495c` vs the 67 ids in the spec | **`R-OG-8.11` is cited and does not exist** (`RG-11`) |
| 14 | `R-A-48`'s Check vs `TIER_NETWORK_ALLOWLIST` | the clause demands "exactly those three paths"; the set is **two** (`RG-12`) |
| 15 | the seven pages over the wire on a seeded root | one `<h1>` = one `<title>` each, one `aria-label="Main"`, one `aria-current="page"`, zero `<form>`, the `aria-live` region empty, the Auto-refresh toggle on exactly `/`, `/runs/{id}`, `/questions`, five `data-clause` rows on `/providers` in the order `12.4, 12.5, 12.6, 13.3, 13.4`, one `14.5` row on `/` |
| 16 | `bridge.state_refusal` patched to `return None` on a copy, four roots | the guard is load-bearing and the zero-byte hole is shut: guarded → `no_state` with the file still 0 bytes; unguarded → the dry run answers `ok` and grows a **94 208-byte** schema (`RG-01` closed) |
| 17 | `BaseHTTPRequestHandler.send_error` read at `tests/test_web_security.py:481-504` | the plant is on `ConsoleHandler`, asserts both directions, and asserts `X-Frame-Options` specifically (`RG-03` closed) |
| 18 | `RotatedTranscriptReadTests` | `Ran 53 tests, OK` together with `AbsentStateTests` and `test_web_security` — the rotated transcript is read back through the shared read path (`RG-05` closed) |
| 19 | secret scan over the branch diff | no credential, token value or user path. The key-shaped literals are the synthetic `PLANTED_KEY` redaction fixture and the `api_key` field *name*; no `ghp_`/`AKIA`/`xox`/private-key block, and no `C:\Users` path |
| 20 | `git status --porcelain` at the end | empty |

**Row 1 is the finding.** `RG-07` is not a flaky test that happens to be slow: the same
command that the commit message and the note both report as `OK` returns
`FAILED (errors=1, skipped=11)` on two runs out of five, on a suite whose green criterion
the plan fixes as an identity (`RD-80`, plan §10.1). §4 gives the mechanism.

## 3. Closure of the second review's findings

| Finding | Status | Proof |
| --- | --- | --- |
| `RG-01` the write service initialises a console store where none exists | **closed** | `bridge.state_refusal` at `bridge.py:150-190`, called from `handle:303` before any dispatch and from `serve:586` before the bind; `no_state` maps to `503` (`server.py:1056-1071`). Re-proved by patching the guard away on a copy: absent root and empty directory then answer `ok` and grow a 94 208-byte store, while guarded they answer `no_state` and create nothing; a **zero-byte** file stays at 0 bytes (row 16) |
| `RG-02` `RD-67`'s token on all three actions is not implemented | **closed** | `RD-67` amended at register `:56` and justified by `RD-119`; the measurement (`Store.issue_token('rotate')` → `Unknown run rotate.`) is in the row; `RS-128` closed, `RS-134` opened for the guarantee's true scope. No clause is breached: `R-OG-8.1` reads "token **or** an explicit confirmation" |
| `RG-03` the `send_error` control is vacuous | **closed** | `tests/test_web_security.py:481-504` plants `BaseHTTPRequestHandler.send_error` back onto `ConsoleHandler` for one `TRACE` request and asserts the same five-header check then reports `X-Frame-Options` missing, with the unpatched call asserting none missing; a second item pins `set(STATUS_FOR_CODE) == set(bridge.CODES)` |
| `RG-04` the note's numbering and its interposed Annex | **closed** | `## 1.` … `## 12.`, then `## Annex` at `:292`, last (row 12) |
| `RG-05` `R-OG-14.2`'s "a rotated transcript SHALL still read" is asserted nowhere | **closed** | `RotatedTranscriptReadTests` reads the file through `transcripts.read_transcript` before and after a live rotation, compares the record sequence and asserts `present` |
| `RG-06` §11's review-fix table carries eight rows and names ten | **closed** | 10 rows, `RV-10` and `RV-11` present, each saying why it has no failure line rather than inventing one |

The first review's `RV-01`…`RV-12` remain closed: the tester re-proved eleven of them by
reverting the behaviour on a hash-verified copy and the twelfth (`RV-06`) mechanically.
This review re-checked `RV-05`, `RV-07` and `RV-10`'s carriers and found the census
defects recorded below.

## 4. Defects returned to the developer

| # | Sev | Defect | Evidence | Fix |
| --- | --- | --- | --- | --- |
| `RG-07` | **major** | **The gate is not reliably green, and the cause is a shipped defect: a refused request whose body is never read loses its answer.** The tier answers `403`, `404`, `405` and `431` *before* consuming `Content-Length`, so `socketserver` closes the socket with inbound bytes unread; on Windows that is a TCP reset, which can discard the response the client has not yet read. The caller sees `ConnectionAbortedError` instead of the refusal | five full-discover runs: **2 red** (`Ran 1957 tests`, `FAILED (errors=1, skipped=11)`, item `test_web_security.HeaderTotalityTests.test_a_library_generated_status_carries_the_five_headers`); `test_web_security` alone: **1 red in 8** (`MutatingRouteTests.test_the_route_table_has_no_token_route_with_the_page_origin`, `ConnectionAbortedError: [WinError 10053]`); mechanism isolated: **1 abort in 80** `POST /api/transcripts/rotate` with a foreign `Origin` and a body, **1 in 60** `POST /api/tokens` with a body, **0 in 60** for a bodyless `POST` and **0 in 60** for `GET /`. `RS-122` already records that the suite is not deterministic at this commit (a different item, `test_orchestration_delivery_stale`, cause unfound); this is the second, independent limb and it does have a mechanism | drain the bounded `Content-Length` body before answering an early refusal (or `shutdown(SHUT_WR)` after the answer and before the close). Add one item: a refused `POST` carrying a body returns its status and its body on 200 consecutive attempts. `495495c` touches none of this — `server.py`'s only change in the commit is the `STATUS_FOR_CODE` row — so the defect is inherited from `8835a4a` (W6) and neither earlier review measured it |
| `RG-08` | major | **`state_refusal` accepts a root that carries the console's `application_id` and no console schema, and the dry run then writes the whole schema into it.** The guard reads one PRAGMA; `Store.__init__` creates the directory, the file and ten tables. It also accepts a root whose **hot journal** the reader refuses on (`gate.hot_journal` → `True`) and a store in a journal mode other than `delete` | measured at this commit: a stamped, schema-less, `delete`-mode file 8 192 bytes → `state_refusal` **accepts** → `bridge.handle({"action":"rotate","dry_run":true})` answers `ok` and the file becomes **94 208 bytes with 10 tables**; a WAL-mode stamped file behaves identically; a seeded store beside a 512-byte non-empty journal answers `hot_journal=True`, the reader refuses it and `state_refusal` **accepts** it, with the dry run answering `ok`. `R-OG-14.2`'s dry run is the clause's safe path and "SHALL move no byte" | make the write service's precondition and `reader._connect`'s one predicate on the same `mode=ro` handle: absent, symlink, directory, not a database, foreign `application_id`, **journal mode not `delete`**, **hot journal**, **and the console schema present** (`SELECT 1 FROM sqlite_master WHERE type='table' AND name='runs'`). The reader already refuses the hot journal and the journal mode; the schema limb is the one neither tier has |
| `RG-09` | minor | **The `file:` URI is not percent-encoded, so a root whose path contains `#` makes a refusal path create a byte.** SQLite's URI parser treats `#` as a fragment start, so the filename becomes the truncated prefix and `?mode=ro` moves into the fragment; the open then defaults to read-write-create | measured: with `…\wei#rd\state.sqlite3` present and valid, `bridge.state_refusal` returns the refusal **and a 0-byte file `…\wei` exists afterwards** (the ITSO's sweep row 26; reproduced by this review). The same expression is at `reader.py:120` and `gate.py:150` | build every such URI from an encoded path (`Path.as_uri() + "?mode=ro"`) through **one** helper, and add one item per module asserting that a root whose directory name contains `#` gains no byte |
| `RG-10` | minor | **The "zero `WARNING` lines" control cannot redden: it filters the wrong case.** The item tests `line.startswith("WARNING")` while every warning the tier writes is lowercase (`server.py:905, :930, :1042, :1087, :1112`), and the gate limb `R-OG-4.9` is asserted lowercase elsewhere | measured by the tester: injecting `print("warning …")` on the refusal path leaves `test_a_refused_mutation_writes_no_warning_line` **green**; the uppercase spelling reddens it. Same class as `RG-03`, closed one commit earlier | filter case-insensitively (`line.lower().startswith("warning")`) and keep the `Error: ` count assertion |
| `RG-11` | minor | **A test cites a clause that is not in force.** `test_every_protocol_code_has_a_status`'s docstring reads "`R-OG-8.11`: a code with no status would reach the client as a `502`". The spec's §8 runs `8.1`–`8.7`; `8.11` is one of the ids `RS-85` records as **owed to the next `spec/` write**, and its recorded subject there is "reply schema", not the status mapping | `tests/test_web_security.py:456` (introduced by `495495c`); `grep -c "R-OG-8.11" spec/orchestrator_gui.md` → **0**; the branch's other unpinned ids (`8.8`, `8.9`, `8.10`, `9.3`, `14.6`, `14.7`, `12.9`, `99.9`) are either quoted in the register as owed wording or planted decoys, which this one is not | cite the clause the item actually asserts (`R-OG-8.6`), or mark the id as owed. This is `RV-07`'s class returning in the newest commit |
| `RG-12` | minor | **An authority Check does not hold and no reservation carries it.** `R-A-48` is explicit: "the import scan's allowlist **equals exactly those three paths**" (`server.py`, `client.py`, `bridge.py`). The landed `TIER_NETWORK_ALLOWLIST` is **two**, and the test *asserts* `client.py` is absent from it | `tests/test_static_scans.py:30-33, :108-118`; `old_spec/acpgen_and_monitor.spec:2609-2619`; plan §6.3's `W6` row states the same acceptance ("now equals R-A-48's three paths"). `RD-99` records the measurement, but a `RD-*` row carries no owner and no reopen condition, so the unmet Check is in no reservation | add the `RS-*` row this review opens as `RS-141` with the `spec_specialist` as owner, naming the amendment; or make `client.py` import `socket` itself, which is the other honest reading of "one connector that only connects" |

`RG-07` and `RG-08` are the two that matter: the first is the run's own green criterion
plus a refusal path that intermittently reaches nobody, the second is `RG-01`'s class one
PRAGMA further in, on the clause's safe path.

## 5. Missing evidence

| # | Claim | Gap | Owner |
| --- | --- | --- | --- |
| `RG-13` | the implement step's evidence `Ran 1957 tests, OK (skipped=11)` | true for three of five runs and false for two. The figure is not wrong; the claim that it is the gate's result is | `tester` |
| `RG-14` | `RD-118`'s "the three further limbs are measured too" | five adversary roots of the control have no item: foreign `application_id`, writer-held, stamped-but-empty, WAL, and a metacharacter in the path. All five were measured behaviourally by the two specialists, and this review re-measured four of them; the writer-held and foreign-`application_id` roots are refused, and the other three are accepted by the write service (`RG-08`, `RG-09`) | `tester` |
| `RG-15` | `R-OG-6.5`'s "the value matches `status` line 1" | no item compares the run page's phase with `status` line 1. The behaviour **holds**: the tester forced `runs.phase` to `staging<script>` and both renders printed `phase unknown`. One differential item closes it | `tester` |

## 6. Advisories, recorded as reservations and not as defects

| # | Subject | Measured |
| --- | --- | --- |
| `RS-146` | the seeder's announced defaulted keywords are not composable: `seed(root, running=False, questions=True)` raises `sqlite3.IntegrityError: NOT NULL constraint failed: questions.attempt_id`, although plan §10.5 promises defaulted keywords so fixtures can be combined | measured by the tester; no delivered item uses the failing combination, so nothing is green by accident today |
| `RS-147` | note §12 says `AbsentStateTests` carries "nine items"; the class carries **ten**; and note §4's key-absence row is worded wider than the item behind it (the fixture's store bytes deliberately *do* carry the planted key, so the write limb is evidenced for the read path only) | `docs/tasks/orchestrator-gui-v2.4.0.md:275`; `tests/test_web_security.py:366-373`. This is `RG-06`'s census class, in a new section |
| `RS-148` | `RD-119`'s "recurrence guarantee" for launch is a **precondition**, not a bound: two identical confirmed launches spawn twice. A reader can take the sentence as repeat protection; the honest wording is that a repeat creates a second run | measured by the ITSO (2 spawns). Rotation's half of the sentence is accurate: rotations 2 and 3 rotate nothing |
| `RS-149` | `tests/test_static_scans.py:26-28` still carries the comment "The host-side service's client joins the tier set with the increment that lands it", which `RD-99` withdrew; and `R-OG-8.7`'s `git check-ignore` limb is unsatisfiable as written — `.gitignore` carries no key-file pattern, so `git check-ignore` matches nothing to confirm | `RD-99`; reaffirms `RS-111`, measured again at this commit. `RG-09`'s one-helper fix should take the comment with it |
| `RS-150` | plan §7's preview 2 differential is not reproducible from a terminal — `orchestration list` takes no `--root` and reads the live `.acp-orchestrator/`, which this run may not open; and the previews' `ORCHESTRATOR_GUI_ALLOW_DEGRADED_STORE=1` does not cross from a WSL shell into the Windows interpreter | the served side reproduces (`/api/runs` `200`, the two seeded ids) and the in-process differential is green in `ParityTests` |

`SA-03` (a duplicate `Host` whose first value equals the authority is accepted) is
`RS-120` in force; `SA-04` (a withheld confirmation answers `503` with the service
absent) is `RS-123` in force; the ITSO's dependency-CVE consultation adds detail to
`RS-121`/`RS-79` and no new row: SQLite `CVE-2026-119371` is fixed in 3.54.0 against the
bundled 3.50.4, and neither it nor the CPython item is reachable in this tier (no
attacker-authored SQL, every statement a module literal, `mode=ro` with `query_only=1`,
no `python -m asyncio`, no remote debugging).

## 7. Specialist findings not sustained

| Finding | Why it is not sustained |
| --- | --- |
| `tester` `F2` as a **code** defect — `orchestration/__main__.py:247-250` still describes the page as "read-only in this build: the host-side write service is a later increment" | plan §6.2 scopes `__main__.py` **out** of this run (`RD-83` forbids only a `web --service` dispatch), so no edit was owed and no clause is breached. It is a real carrier inaccuracy with no reservation behind it, so it is opened as `RS-142` rather than returned as a code defect (`RD-130`) |
| `itso` `SA-02` as a defect | `RD-119` states the guarantee for `rotate` and `launch` honestly in intent; what is imprecise is that "bounded by the containment check plus the explicit confirmation" reads as repeat protection. `RS-134` already states that the token's once-only property is per token, and a repeat acting twice is the console's own `start` semantics. Recorded as `RS-148` |
| `itso` `SA-05` as a defect | a stale comment and three copies of one expression are hygiene, not a breach; carried by `RS-149` and folded into `RG-09`'s fix |
| `itso` sweep row 29 — "hot journal present → `no_state`, nothing changed" | **the figure is wrong at this commit and the direction matters.** Measured here on a seeded store beside a 512-byte non-empty sidecar: `gate.hot_journal(root)` → `True`, `reader.ReadOnlyStore(root)` refuses with `REFUSAL_HOT_JOURNAL`, and `bridge.state_refusal(root)` returns **`None`** — the write service accepts it and the dry run answers `ok`. This review does not repeat the specialist's figure; the limb is folded into `RG-08`, where it belongs, because it is one more proof that the precondition is narrower than the reader's rather than wider. The bytes did **not** move in this fixture (a NUL-filled sidecar fails SQLite's journal magic), so the finding is the guard asymmetry, not a proven rollback |

No specialist defect is rejected outright this round: `SD-01`, `SD-02`, `F1` and `F2`
became `RG-09`, `RG-08`, `RG-10` and `RS-142`; `SD-03`, `F3` and `F4` became `RG-14`,
`RG-15` and `RS-146`. `RG-07` and `RG-11`/`RG-12` are this review's own (`RD-131`).

## 8. Scope boundary, measured

No merge (`git rev-list --merges main..HEAD` → 0), no tag (`git tag --points-at HEAD`
empty), no write under `spec/` or `old_spec/` by any commit of this run
(`98cee4a..HEAD` → 0 commits). `main...HEAD` lists five files under `spec/` and
`old_spec/`; they are `d03f26a`, an ancestor of the run base, re-pinned by `89cca5b`
(`RD-117`). The authority blob is the one the plan measured. No secret is committed: the
key-shaped literals in the branch diff are the synthetic `PLANTED_KEY` redaction fixture and the `api_key` field name, and neither is a credential.

## 9. Not claimed by this review

No browser, rendered pixel, contrast measurement, focus traversal or
assistive-technology pass (`BLK-WEB-RENDER`, `RS-04`); no real `AF_UNIX` bind, so
`R-OG-8.6`'s service-present limb and the query-to-live-rotation round trip stay
mock-level (`RS-72`, `RS-93`); no real symlink on this host (`WinError 1314`); no
`0600`/`0700` evidence (`BLK-POSIX-MODE`, `RS-02`); no container, image, healthcheck or
`SIGTERM` (`RS-01`); no live Ollama reachability (`RS-86`); no security clearance — the
ITSO's release-level verdict stays `WITHHELD` (`RS-14`) because no security clause of the
authority moved. The live `.acp-orchestrator/` was never opened; nothing but
`127.0.0.1` was contacted; no Oracle connection was made. The five-run gate figure is
**five runs**, not a determinism proof in either direction.

## 10. Reservations opened here

`RS-136`…`RS-150` and `RD-123`…`RD-131` in
[`../tasks/run-b4123a8825d5-decisions.md`](../tasks/run-b4123a8825d5-decisions.md) §1.4
and §2.11, each with an owner and a reopen condition. Load-bearing: `RS-136` (`RG-07`,
the gate and the lost refusal), `RS-137` (`RG-08`, the stamp-not-schema limb), `RS-138`
(`RG-09`, the unencoded URI), `RS-139` (`RG-10`, the vacuous warning control), `RS-141`
(`RG-12`, the unmet `R-A-48` Check) and `RS-143` (`RG-13`, the green the gate does not
reliably produce).

## 11. Contributions for the task-note owner

Markdown the `documentalist` folds into
[`../tasks/orchestrator-gui-v2.4.0.md`](../tasks/orchestrator-gui-v2.4.0.md) when the
next implement commit closes `RG-07`…`RG-15`; the figures are this review's, not
predictions.

**Verification, third review (commit `495495c`).**

| Check | Result |
| --- | --- |
| full discover, project driver, five runs | `Ran 1957 tests`; `OK (skipped=11)` ×3, **`FAILED (errors=1, skipped=11)` ×2** — floor 1860 met, the green identity met on three of five |
| twelve-module guard set | `Ran 197 tests`, `OK`, `skipped=0` |
| the eight verification modules | 24 / 44 / 28 / 37 / 24 / 29 / 65 / 41 = 292 |
| skip census | 11 = 6 PTY + 5 Windows-interpreter, all inside `test_achat_*` |
| blobs | authority `1f721272…5420`/4572, working spec `efceb487…c49ea`/626 — unchanged |
| page contract over the wire | seven pages, one `<h1>` = `<title>` each, one nav, one `aria-current`, zero `<form>`, empty live region, the toggle on exactly three routes, five refusal rows on `/providers` in the plan's order, one `14.5` row on `/` |
| `RG-01`…`RG-06` | all six closed; `RG-01` and `RG-03` re-proved by patching the behaviour away on a copy |

**Open at the third review:** six defects (`RG-07`…`RG-12`) and three missing-evidence
rows (`RG-13`…`RG-15`), plus five advisories as `RS-146`…`RS-150`. The increments
`W0`…`W7` are present and demonstrable; coverage stays **55 behavioural + 5
refusal-rendered + 3 deferred of 63** (`RS-88`), and `RG-07`'s flake is a suite-level
defect, not a coverage gap, so no clause moves bucket.