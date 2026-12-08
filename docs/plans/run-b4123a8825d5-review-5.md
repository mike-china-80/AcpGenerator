# Review of run b4123a8825d5 — fifth round

Step `review`, phase `dev`. Reviewed commit **`b160708`** on
`task/orchestrator-gui-v2.4.0`, the implement step that closed the five defects and two
missing-evidence rows of the fourth review. Worktree clean before and after every
measurement; every figure below is this review's, measured on the project driver
(CPython 3.14.10, `sqlite3` 3.50.4, `os.name == "nt"`, `AF_UNIX` absent). Scratch:
`build/review5/` (untracked).

Plan of record: [`run-b4123a8825d5-plan.md`](run-b4123a8825d5-plan.md), revision 2.
Fourth review: [`run-b4123a8825d5-review-4.md`](run-b4123a8825d5-review-4.md) (`fail` at
`5bf8a24`). Register:
[`../tasks/run-b4123a8825d5-decisions.md`](../tasks/run-b4123a8825d5-decisions.md).
Request: [`spec/orchestrator_gui.md`](../../spec/orchestrator_gui.md).

## 1. Verdicts

| Role | Verdict | Basis |
| --- | --- | --- |
| `tester` (independent session) | **fail-at-this-commit** | six of seven rows reproduce closed red-first; `RG-18`'s drip limb is open and the *same* code loses the answer on a stalled body where `5bf8a24` answered; gate green twice, guard set 197/0, eight modules 311 |
| `itso` (independent session) | **fail-at-this-commit**; release verdict **`WITHHELD`** (`RS-14` confirmed) | one Medium (`S-1` = the drip, with the cross-origin reach), two Low (`S-2` the six-column forgery, `S-3` the lone `-shm`), three informational; no source consulted live, recorded as a gap (`RS-168`); nothing weakened in redaction, origin, token or header controls |
| Project Lead (this record) | **fail** | four defects (`RG-23`…`RG-26`) and eleven reservations (`RS-168`…`RS-178`). Two measurements carry the verdict, each with a `5bf8a24` baseline: **a drip still holds the only serving thread without limit** (`RG-23`, 9.13 s and 4.02 s against a 1 s budget, with the carriers naming an item that does not exist) and **a body that stalls past the budget is forwarded as `{}` and its answer never reaches the client** (`RG-24`, 477 bytes answered at `5bf8a24`, 0 bytes here) |

**What changed since the fourth review.** All seven rows are closed as *stated*, and six
of them are genuine: `RG-16`'s sidecar limb, `RG-17`'s column set, `RG-19`'s controls,
`RG-20`'s single predicate, `RG-21`'s named mechanism and `RG-22`'s two shapes all
reproduce red-first (§3). The suite grew 1972 → 1989, the floor holds, the eight
modules read 311 exactly as the Annex claims, and the store the tightened predicate had
to keep reachable (`TS-5-01`) still opens. What the round did not do is measure the
limb it says it measured, and the fix introduced two behaviours that were correct
before it: `RG-23` and `RG-24` are both new at this commit, both on a peer-controlled
input, and both denied by a carrier.

No increment is at stake: `W0`…`W7` are present, demonstrated and untouched by this
commit (§6). Phase `dev`, so nothing here stops the step (`agents/team_lead.md` rule
10); no question goes to the operator, and every open item is either a defect the
implement step can fix or a reservation with an owner and a reopen condition
(`RS-168`…`RS-178`). A defect implement can fix still fails the review, and all four can.

## 2. What was executed

| # | Command or fixture | Observed |
| --- | --- | --- |
| 1 | full discover, project driver, **two consecutive runs** | `Ran 1989 tests in 139.700s`, `OK (skipped=11)`, exit 0; then `Ran 1989 tests in 139.550s`, `OK (skipped=11)`, exit 0 — floor 1860 met 2 of 2 |
| 2 | twelve-module guard set of plan §10.1.1 | `Ran 197 tests in 73.277s`, `OK`, no skip line |
| 3 | the eight verification modules, one run each | 24 / 44 / 30 / 24 / 29 / 40 / 74 / 46 = **311**, every module `OK`; `test_orchestration_monitoring_gui` 6 items `OK` |
| 4 | `RG-16` shipped: stale `-wal` (256 B, WAL magic) beside a `delete`-mode store, four call sites | `probe_refusal` → `hot-journal`; `measure` → `UNMEASURED`; opener and write service refuse; **whole-root census and store sha256 identical at all four** |
| 5 | `RG-16` planted: `gate.SIDECARS` truncated to `-journal` | `probe_refusal` → `journal-mode` and the same root gains **`state.sqlite3-shm`, 32 768 bytes** — the defect the row named, reproduced |
| 6 | `RG-17` shipped: `PRAGMA application_id` + `CREATE TABLE runs (tag TEXT)` | `no-schema` at the probe, `UNMEASURED` at the gate, `no_state` at the confirmed dry run, digest and census unchanged, `sqlite_master` still `["runs"]` |
| 7 | `RG-17` control: a seeded store whose `runs` lost `kind` | `probe_refusal` → `None`, `measure` → `DEGRADED`, opener **ACCEPTED** — no regression from the tightened predicate |
| 8 | `RG-20`: five adversary roots + seeded control, three tiers | stamped-empty / WAL / stale-`-wal` / foreign-id / hot-journal: gate `UNMEASURED` with a named reason, opener refused, write service refused, `admit(…, True)` unreachable; seeded: `DEGRADED`, admitted, served |
| 9 | `RG-18`: declared 60 000 bytes, ten sent, **five samples** | `403` at **1.00, 1.01, 1.01, 1.00, 1.01 s** — the budget, not "under 1 s" (`RG-26`) |
| 10 | `RG-18`: bodyless / body fully sent | `403` at 0.00 s / 0.00 s |
| 11 | `RG-18`: drip, then a **concurrent** `GET /` from a second client | 25 bytes at 400 ms → the `GET` answered after **9.13 s**; 10 bytes at 500 ms → **4.02 s** — the thread is held for the whole drip (`RG-23`) |
| 12 | stalled body, **valid** route `/api/transcripts/rotate`, 3 945-byte payload, half sent, rest at 0.6 s / 1.5 s | 0.6 s → `503`, **477 bytes**, payload forwarded whole; 1.5 s → `ConnectionAbortedError`, **0 bytes**, payload forwarded as `{"action": "rotate", "confirm": false}` (`RG-24`) |
| 13 | the same three probes against a tree built from `5bf8a24` (`git archive` → `build/review5/old`) | 1.5 s stall → `503`, **477 bytes**, payload whole; lone `-shm` → `DEGRADED` and `build_server` **bound** |
| 14 | `RG-25`: seeded store + a 32 768-byte `state.sqlite3-shm`, no `-wal` | `b160708`: `UNMEASURED`, reason "carries a hot journal", `build_server` raises `GateError` — unbindable; `5bf8a24`: `DEGRADED`, bound |
| 15 | a store predating the phase migration (`runs` without `phase`, `phase_source`) | `5bf8a24`: probe `None`, `DEGRADED`, opener accepted, then `IndexError: No item with that key`; `b160708`: `no-schema` at all three tiers, refused before the bind; `state.Store` opens it and migrates (`RS-177`) |
| 16 | a served page carrying a declared, unread body (5 attempts) | `200`, 2 875 bytes, 0.00 s, 5 of 5 — the reset class does not reach a successful page |
| 17 | a mutating row with a complete body / a body over `MAX_BODY_BYTES` | `503` (service absent) at 0.00 s / `400` at 1.0 s — both answers delivered |
| 18 | `RG-19`: the five roots of `RS-144`'s list | stamped-empty, WAL and foreign-id each gained "The removal control" (assertion + `bridge.OK`), beside the writer-held and `#`-path items → **5 of 5** |
| 19 | `RG-21` | module 6 items `OK` (this session), 10 in-process + 3 cold-process runs green in the tester's session, and a copy with `monitor.py` removed reddens **2 of 2** — the retry does not mask a broken copy |
| 20 | `RG-22` | a `431` attempt loop that posts a declared body under an over-cap header (20 attempts, green); `pct%2froot` items at the gate, the opener and the service, the URI carrying `%252f` |
| 21 | scope, measured | `git rev-list --merges main..HEAD` → 0; no tag; only `task/orchestrator-gui-v2.4.0` at `HEAD`; 0 commits under `spec/` or `old_spec/` in the run; authority `1f721272…5420`, 4572 lines and working spec `efceb487…c49ea`, 626 lines — unchanged, no re-pin owed; no key, token or credential in `main...HEAD` |

## 3. Closure of the fourth review's seven rows

| Finding | Status | Proof at `b160708` |
| --- | --- | --- |
| `RG-16` a refusal path still creates a 32 768-byte `-shm` | **closed** | rows 4–5: the planted limb recreates the byte at the probe, the shipped one answers `hot-journal` with the whole-root census and the digest unmoved at all four call sites; three tier items, red planted and green shipped |
| `RG-17` the schema limb is a table *name* | **closed** | rows 6–7: the forgery is refused by all three tiers and the dry run leaves 8 192 bytes and one table; the `kind`-drifted store still opens, so the `TS-5-01` plant survives. The limb's other edge is returned as `RG-25` and `RS-177` |
| `RG-18` the drain's bound is per-receive | **open, two limbs** | the stall limb is closed (rows 9–10: 1.00–1.02 s against 10.55 s, with the item's widened-budget control); the **drip limb is not** (row 11) and the body read now loses work the pre-fix read completed (rows 12–13). Returned as `RG-23` and `RG-24` |
| `RG-19` the removal controls are overstated | **closed** | row 18: 5 of 5 roots carry one; the three that lacked it gained the assertion rather than the carriers a re-wording |
| `RG-20` `measure` is a third, weaker predicate | **closed** | row 8: one verdict over three tiers on five adversary roots plus the served control; `TierAgreementTests` reddens 5 of 5 with the predicate patched away, and a stamped root is refused **before the bind** |
| `RG-21` the gate's green identity is measured, not established | **closed as evidence** | row 19: the mechanism is named (a one-shot OS refusal on the throwaway package's directory scan), the retry cannot mask a genuinely broken copy, and `RS-159`'s first limb is discharged. `RS-122` and `RS-159` stay open as the identity gap |
| `RG-22` `431` has no body-carrying attempt and no `%`-path item | **closed** | row 20: the attempt loop exists and is green 20 of 20 shipped, the `%` item exists at three tiers. The loop's plant is a race (`RS-175`) |

The second and third reviews' rows remain closed; nothing in this commit reopens them.

## 4. Defects returned to the developer

| # | Sev | Defect | Evidence | Fix |
| --- | --- | --- | --- | --- |
| `RG-23` | **major** | **The "one inbound deadline" does not bound a drip: the remaining budget is read only *between* `_body_read` calls, while one `rfile.read(count)` spans many socket operations that each re-arm the socket timeout — so inbound progress still extends the budget without limit, and the single serving thread is held for as long as a peer keeps sending.** Three shipped documents state the opposite and the note names an item that does not exist. The drain runs **before** the `403`, so a cross-origin page reaches it | row 11: with `BODY_TIMEOUT_SECONDS = 1.0`, a 25-byte drip at 400 ms kept a concurrent `GET /` waiting **9.13 s** and a 10-byte drip at 500 ms kept it **4.02 s**; tester: 10.63 s and 16.62 s with the second client timing out at 10.03 s; ITSO: no answer within 8 s, second client 10.03 s. `git grep -n drip -- tests/` → 0 hits; the shipped item sends `body[:10]` and stops, which is the *stall* shape, not the drip. Falsified sentences: `server.py`'s `BODY_TIMEOUT_SECONDS` comment and `_body_read` docstring ("inbound progress cannot extend it"), `docs/releases/v2.4.0.md` (same words), note §14 row `RG-18` ("an item asserting the refused answer's latency stays under the budget while a drip is in flight") and `RD-149` | recompute the remaining budget immediately before **each** socket read (`read1`/`recv` loop, or `select` with the remaining budget) so neither a peer that stops nor one that keeps sending can extend it; add the drip item with a concurrent second client and make it red-first; restate the three carrier sentences. `agents/itso.md` §6 wording is `R-OG-4.11` in the register (`RS-172`) |
| `RG-24` | **major** | **A body that stalls past the budget is silently replaced by `{}` and forwarded, and the answer never reaches the client — where `5bf8a24` answered the same request.** `_read_body`'s `if not raw: return {}` cannot tell "no body" from "a body not read", so a truncated request becomes an empty payload (here `confirm` flips to `false`, `max_bytes` disappears) and the refusal is lost to the reset class `RG-07` closed — a latency regression on the path `RG-18` touched | rows 12–13, same fixture at two commits: at `b160708` a 3 945-byte body whose second half arrives at 1.5 s delivers **0 bytes** (`ConnectionAbortedError`) and forwards `{"action": "rotate", "confirm": false}`; at `5bf8a24` the same call delivers `503` and **477 bytes** with the payload whole; inside the budget (0.6 s) both answer `503` and 477 bytes. Tester: same two shapes plus a refused route (10 bytes, rest at 1.5 s) answering 0 bytes where all-at-once answers `403` | treat an unfinished body as `None` (→ `400` `BODY_MALFORMED`) instead of `{}`, and drain what is left before answering so the answer stays readable; add one item per shape (stalled valid body, stalled refused body) and restate `_body_read`'s docstring, which describes returning "what arrived" while the buffered prefix is discarded. Pinned wording: `R-OG-4.12` in the register (§2.3) |
| `RG-25` | minor | **A lone non-empty `-shm` beside a healthy `delete`-mode store makes the console unbindable, and the refusal reports a "hot journal".** A wal-index carries no un-rolled-back transaction: the store is intact, SQLite recreates the file, and the same root was **served** before this commit. `RD-147`'s question conflates the abandoned transaction (`-wal`) with derived, disposable state (`-shm`), and no carrier records the consequence | row 14: `b160708` → `UNMEASURED`, reason "carries a hot journal", `build_server` raises `GateError`; `5bf8a24` → `DEGRADED`, bound. `unfinished_sidecar` collapses three names into `PROBE_HOT_JOURNAL`, against `gate.py`'s own "each cause names itself" | refuse `-journal`/`-wal` when non-empty, treat a lone `-shm` as a stale index, and name the cause per sidecar; carry the choice as `RS-171` if the refusal is kept. The refusal itself is `RD-147`'s decision, so this row is about the *cause* and the carrier, not about re-opening the limb. Pinned wording: the `R-OG-4.9` amendment in the register (§2.3) |
| `RG-26` | minor | **"Answered in under 1 s" is not what the shipped code does.** The answer follows the deadline it is spent on | row 9: five samples, 1.00 / 1.01 / 1.01 / 1.00 / 1.01 s; the item's own threshold is `< 2.5 s`, which is honest. The sentence appears in the note §4 and §14 rows and in the release document's verification row | say "at the one-second budget (measured 1.00–1.02 s)" in the three carriers, or tighten the item to a bound the code meets |

`RG-23` and `RG-24` are the two that matter: both are peer-controlled inputs, both
produce a state the round's own sentences deny, and both were correct before the commit
that claims to bound them. Neither is a new class — `RG-23` is `RG-18` unfinished and
`RG-24` is `RG-07`'s class returning through the new budget.

## 5. Advisories, recorded as reservations

| # | Subject | Measured |
| --- | --- | --- |
| `RS-168` | the security consultation is not live this session: egress was restricted to loopback, so NVD, GHSA, OSV, KEV, EPSS and the vendor channels were carried from the repository's record (2 days old) rather than read | documented per source, with stamps, in the ITSO's session; no new advisory found, none cleared |
| `RS-169` | the predicate's SQLite surface widened by one statement kind: `PRAGMA table_info(runs)` parses the store's own `CREATE TABLE` text | no new advisory reachable; the schema text was already read by the `sqlite_master` prepare |
| `RS-170` | the predicate is check-then-open at all three tiers: a sidecar created between the limb and the open is met by the open | reasoned, not reproduced (`RS-135`'s sibling) |
| `RS-171` | a lone non-empty `-shm` refuses a healthy store and names the wrong cause (`RG-25`) | row 14, at both commits |
| `RS-172` | the drip denial of service stays open if `RG-23` is reworded rather than fixed, and note §14 claims an item that does not exist | row 11; `git grep` → 0 |
| `RS-173` | the note and the release document state the drain's bound unconditioned — the `RG-19`/`RS-147` carrier class, twice in one round | rows 9–11 |
| `RS-174` | the inbound budget also shortens the **outbound** socket timeout: `settimeout(max(remaining, 0.01))` is never restored, so a mutating reply is written under what is left of a second | measured 0.9999998 s at answer time on a body-carrying `POST`; unreachable today (replies are tens of bytes) |
| `RS-175` | `RG-22`'s `431` item is a non-deterministic control: with `_drain_body` planted to a no-op it reddened 1 of 2 planted runs while green 20 of 20 shipped | `RS-143`'s class; the coverage is real, the red state is not reproducible on demand |
| `RS-176` | the monitoring loader's "a sustained refusal must redden" property has no item: the comment states it, the tester measured it true 2 of 2, and no assertion pins it | `RS-164` (the same loader in `test_orchestration_redaction.py:1010`) stands, confirmed by grep |
| `RS-177` | a console store predating the phase migration (`runs` without `phase`, `phase_source`) is now refused by all three tiers before the bind; `5bf8a24` opened it and failed at row access; `state.Store` migrates it, so the CLI is the remedy — and no carrier says so | row 15, at both commits |
| `RS-178` | `RS-166` re-scoped: the six-column forgery is accepted and the confirmed dry run writes ten tables (8 192 → 86 016 bytes). The register records it; the release document's "a one-statement forgery … stays at 8 192 bytes" is true of the one-statement shape only | this review and the tester, independently, on the same forged root |

## 6. Increments `W0`…`W7` at this commit

Every criterion has items and is green: `W0` golden, `run_state` and the sanitised
access line (`test_web_routes` 24, `test_web_server`); `W1` the read API and the
opener's public set (`test_web_read_api` 44, `test_web_reader`); `W2` the pages,
`app.js` and the toggle (`test_web_pages` 30, `test_web_hygiene` 40); `W3` the profiles
and the pin banner (`test_web_profiles` 24); `W4` the provider cards, the selection rule
and the five refusal rows (`test_web_providers` 29); `W5` the service, the token and
`O_EXCL` (`test_web_service` 74); `W6` the connector, the three mutating rows and the
header set on every status (`test_web_security` 46); `W7` the three documentation
predicates (guard set). **No increment is at stake in this review**; the four recorded
deferrals (`RS-72`, `RS-04`, `RS-02`, `RS-01`) still bound what can be claimed.

## 7. Not claimed by this review

Two full-discover runs here (two more in the tester's session, one in the ITSO's), which
are observations and not a determinism proof (`RS-159`, `RS-122`). No browser, rendered
pixel, contrast measurement, focus traversal or assistive-technology pass
(`BLK-WEB-RENDER`, `RS-04`) — including whether a browser actually lets a cross-origin
streaming upload reach the loopback port, which is the browser half of `RG-23`'s reach.
No real `AF_UNIX` bind (`RS-72`), so the service limb stays in-process, and the
end-to-end effect of `RG-24` on a host with a live service is unobservable here. No real
symlink (`WinError 1314`), no hard link (`RS-162`), no `0600`/`0700` evidence
(`BLK-POSIX-MODE`, `RS-02`), no container (`RS-01`), no live Ollama reachability
(`RS-86`). All reset and timing behaviour is measured on this host's loopback and
WinSock: `RG-24`'s lost answer is a Windows property, while `RG-23`'s mechanism is
portable. No security clearance: the ITSO's release verdict stays `WITHHELD` (`RS-14`),
and no source was consulted live (`RS-168`). The live `.acp-orchestrator/` was never
opened; nothing but `127.0.0.1` was contacted; no Oracle connection, no credential, no
docker.

## 8. Contributions for the task-note owner

Markdown for the `documentalist` to fold into
[`../tasks/orchestrator-gui-v2.4.0.md`](../tasks/orchestrator-gui-v2.4.0.md) when the
implement step closes `RG-23`…`RG-26`. The figures are this review's.

**Verification, fifth review (commit `b160708`).**

| Check | Result |
| --- | --- |
| full discover, project driver, two consecutive runs (this session) | `Ran 1989 tests`, `OK (skipped=11)`, exit 0 — 139.700 s and 139.550 s; floor 1860 met 2 of 2 |
| full discover, two runs (tester session) / one run (ITSO session) | 1989 items, `OK (skipped=11)`, exit 0 each (141.3 / 143.3 s; 135.3 s) |
| twelve-module guard set | `Ran 197 tests`, `OK`, no skip line |
| the eight verification modules | 24 / 44 / 30 / 24 / 29 / 40 / 74 / 46 = **311**, every module `OK` |
| skip census | 11 = 6 PTY + 5 Windows-interpreter, all inside `test_achat_*` |
| blobs | authority `1f721272…5420`/4572, working spec `efceb487…c49ea`/626 — unchanged, no re-pin owed |
| the seven fourth-review rows | **six closed**, `RG-18` closed for the stall and **open for the drip**; each of the six re-proved red-first on the planted limb |
| the predicate | a stale `-wal`/`-shm`/hot journal, a forged `runs`, a foreign id, a WAL store and a stamped-empty file are refused by all three tiers, before the bind, with the whole-root census and the store digest unmoved; the `kind`-drifted store still serves |
| the inbound budget | a declared 60 000 bytes with ten sent answers in **1.00–1.02 s**; a **drip** keeps a concurrent request waiting **9.13 s** and a stalled body's answer is **lost** (0 bytes) where `5bf8a24` delivered 477 |
| removal controls | 5 of 5 `RS-144` roots |
| clause citations | every `R-OG` id cited in `tests/` and `orchestration/` is in force except the two named decoys |

**Open at the fifth review:** four defects — `RG-23` (the drip limb and the item the
carriers claim), `RG-24` (a stalled body forwarded as `{}`, its answer lost), `RG-25` (a
lone `-shm` unbindable, cause misnamed), `RG-26` ("under 1 s" vs 1.00–1.02 s) — plus
`RS-168`…`RS-178`. Coverage stays **55 behavioural + 5 refusal-rendered + 3 deferred of
63** (`RS-88`): no clause moves bucket.
