# Review of run b4123a8825d5 — ninth round

Step `review`, phase `dev`. Reviewed commit **`35567bb`** on
`task/orchestrator-gui-v2.4.0`, the implement step that closed the two defects of the
eighth review. Worktree clean before and after every measurement; every figure below is
this round's, measured on the project driver (CPython 3.14.10, `sqlite3` 3.50.4,
`os.name == "nt"`). Scratch: `build/review9/` and `/tmp/review9-{tester,itso}` (untracked).

Plan of record: [`run-b4123a8825d5-plan.md`](run-b4123a8825d5-plan.md), revision 2.
Eighth review: [`run-b4123a8825d5-review-8.md`](run-b4123a8825d5-review-8.md) (`fail` at
`c9c3c39`). Register:
[`../tasks/run-b4123a8825d5-decisions.md`](../tasks/run-b4123a8825d5-decisions.md).
Request: [`spec/orchestrator_gui.md`](../../spec/orchestrator_gui.md).

## 1. Verdicts

| Role | Verdict | Basis |
| --- | --- | --- |
| `tester` (independent session) | **pass-with-findings** | `RG-39` and `RG-40` closed on its own fixtures, the gate green at `Ran 1997 tests`, `OK (skipped=11)` (181.442 s), guard set `Ran 197`, `OK`, eight modules 318, 2 items added and 0 removed, 0 assertion removed; three rows returned (`T-1` Low, `T-2` Low, `T-3` Info), none of them an increment |
| `itso` (independent session) | **pass-with-findings**; release verdict **`WITHHELD`** (`RS-14`, re-issued at the unchanged authority blob) | no control weakened by `35567bb`; 25 request-line shapes and 6 smuggling shapes answer once, one `431` carries the five headers, `_declared_version` closes injection, version confusion and desync by measurement; one red full-discover run of two, and four reservation-grade rows |
| Project Lead (this record) | **fail** | four defects (`RG-41` Medium, `RG-42`–`RG-44` Low), all fixable by the implement step; one carrier finding (`RG-45`) repaired in this commit; five reservations opened (`RS-200`…`RS-204`). No increment is at stake: all eight `W0`…`W7` criteria are green |

**What changed since the eighth review.** Both returned defects are closed, on
measurement and not on the carriers. `RG-39` is closed by normalising the version inside
`send_error` (`_declared_version`, called before the first byte), so no status the tier
writes is headered-less whichever class decided it; the guard in `parse_request` keeps
its refusal limb. This review reproduced the closure on **both** interpreters and both
header-refusal shapes — 465 bytes, one `HTTP/1.0 431`, five headers, no `Server:`, one
access line — and reproduced the defect by removing the helper: 60 bytes, **zero** status
lines, two access lines. `RG-40` is closed by one `stall_message` branching on
`status == 0`; both call sites route through it and the two sentences name different
causes (green at `1.2` s, reset sentence at `1.9` s, budget sentence at `0.9` s).

What the round did not do is finish the class it was closing. The refused-route stall
item's **plant** limb still asserts one cause for two misses (`RG-43`); the reason
`RD-186` gives for the control item being a source scan rather than a behavioural item is
measurably false (`RG-42`); and the premise `RD-185` was chosen on — the empty request
line's one answer — is asserted by no item (`RG-44`). Separately, the gate did not
reproduce in two of six full-discover runs at this commit, both at the same fixture
(`RG-41`).

Phase `dev`, so nothing here stops the step (`agents/team_lead.md` rule 10); no question
goes to the operator. A defect the implement step can fix still fails the review, and
`RG-41`…`RG-44` can.

## 2. What was executed

| # | Command or fixture | Observed |
| --- | --- | --- |
| 1 | full discover, project driver, run 1 | `Ran 1997 tests in 175.468s`, **`FAILED (errors=1, skipped=11)`** — `test_web_security.MutatingRouteTests.test_each_mutating_route_answers_503_with_one_line_and_no_change` → `fixtures.snapshot` → `web_fixtures.connect` → `sqlite3.OperationalError: unable to open database file` (`RG-41`) |
| 2 | same, runs 2 and 3 | `Ran 1997 tests in 175.931s` and `176.300s`, **`OK (skipped=11)`**, exit 0 — floor 1860 met |
| 3 | twelve-module guard set of plan §10.1.1, one run | `Ran 197 tests in 94.062s`, `OK`, **no skip line** |
| 4 | eight verification modules, `countTestCases()` from the loader | 24 / 44 / 30 / 40 / 24 / 29 / 74 / **53** = **318** |
| 5 | `git diff c9c3c39..35567bb -- tests/` | **2** added `def test_`, **0** removed; **0** removed line matching `assert` or `skip` — no assertion relaxed |
| 6 | `build/review9/probe_rg39.py`, shipped, 4 raw-socket fixtures on the driver | `GET / HTTP/0.9` + 101 headers and + a 65 536-byte header line: **465 bytes**, `status_lines=1` (`HTTP/1.0 431`), five headers, no `Server:`, one access line `GET - 431`. `HTTP/1.1` + 101 headers (control) the same |
| 7 | the same probe, ten shapes | `GET /` 400; `GET / HTTP/0.9` 400 (445 B); empty line 400; `HTTP/9.9` 505 (460 B); `HTTP/2.0` 505; `FOO/1.1` 400; two-word non-`GET` line 400 — every one **one** status line, five headers, no `Server:`, one access line |
| 8 | the same probe, five further shapes | version-less + 101 headers → 400; `0.9` alone → 400; `0.9` + a 65 536-byte request line → 414 (446 B); `1.1` + the same line → 414; two pipelined `GET`s → **one** answer, one access line. No residual second answer found in 15 shapes |
| 9 | the probe with `_declared_version` planted out (runtime patch) | both header-refusal shapes: **60 bytes**, `status_lines=0`, two access lines `GET - 431` then `GET - 400`; version-less and `0.9` shapes: 30 bytes bare. The fix is load-bearing |
| 10 | the same probe on **CPython 3.11.16** (portability, not gate evidence) | shipped: every shape one status line, five headers, one access line, the two header-refusal shapes `431`/465 B. Planted: `HTTP/9.9`, `HTTP/2.0` and `FOO/1.1` each answer **twice** (`- - 505` then `- - 400`) |
| 11 | `build/review9/probe_stall.py`, both stall items at `STALL_PAUSE = 1.2` | `run=2 failures=0 errors=0` — green |
| 12 | the same at `0.9` s | 400 item: `AssertionError: 200 != 400 : the tail landed inside the one-second budget rather than past it: … answered 200 where this item expects 400`; 403 item: `AssertionError: 403 != 0 : HTTP/1.0 403 Forbidden` at its **plant** limb, with the message "the plant kept an answer the reset discards" (`RG-43`) |
| 13 | static rows | `docker` under `tests/` + `orchestration/web/` → 0; every `HTTPConnection(` in `tests/` loopback; no skip decorator in the eight modules; `PENDING = frozenset()`; `DECLARED_COUNT = 23` |
| 14 | scope and blobs | `git rev-list --merges main..HEAD` → 0; `git tag --points-at HEAD` → 0; `git diff --name-only 98cee4a..HEAD -- spec old_spec` → **empty**; working spec `efceb487…c49ea`/626 lines, authority `1f721272…5420`/4572 lines, unchanged, no re-pin owed |
| 15 | register census, by script | the header row claimed **120** `RD-*` and **132** `RS-*`; the tables carry **125** distinct `RD-` rows (the range ends at `RD-187`) and **138** distinct `RS-` rows (128 in this run's series, the range ending at `RS-199`, plus 10 carried); `RD-92` is cited by plan §6.2 and has **no row** (`RG-45`, `RS-202`) |

The tester and the ITSO ran their own: `Ran 1997 tests in 181.442s`, `OK (skipped=11)`
and `Ran 197 tests in 92.558s`, `OK` (tester); `Ran 1997 tests in 174.634s`,
**`FAILED (errors=1, skipped=11)`** then `172.825s`, `OK (skipped=11)`, and `Ran 197
tests in 92.650s`, `OK` (ITSO). **Six full-discover runs at this commit across three
sessions: four green, two red, both reds at the same item and the same fixture.**

## 3. The eighth review's two rows

| Row | Status at `35567bb` | Evidence |
| --- | --- | --- |
| `RG-39` — one request line answers twice, the first answer headered-less | **closed** | rows 6–10: one status line, five headers, one access line on both interpreters; the plant restores the double answer; the tester reconstructed `c9c3c39`'s handler and reproduced the 475-byte figure, reddening the new item with the recorded line |
| `RG-40` — the stall items' failure message explains one miss mode and would misname the other | **closed on both first limbs, one limb open** | rows 11–12: the two sentences differ and name the reset and the budget; the tester mutated the helper (1 failure) and the call sites (2 failures), so the control is not vacuous. The refused item's **plant** limb still carries one cause (`RG-43`), and `RD-186`'s stated reason does not hold (`RG-42`) |

## 4. Findings

### `RG-41` — Medium. The gate identity does not reproduce: two of six full-discover runs red at this commit, both at one fixture.

**Measured.** Mine: run 1 `FAILED (errors=1, skipped=11)` in 175.468 s, runs 2 and 3
`OK (skipped=11)`. The ITSO: run 1 `FAILED (errors=1, skipped=11)` in 174.634 s, run 2
green. The tester: one run, green. Both reds name
`test_web_security.MutatingRouteTests.test_each_mutating_route_answers_503_with_one_line_and_no_change`
at `test_web_security.py:642` → `support/web_fixtures.snapshot` (`:306`) →
`web_fixtures.connect` (`:221`) → `sqlite3.OperationalError: unable to open database
file`. `test_web_security` alone: `Ran 53 tests … OK` twice (21.642 s, 22.416 s).

**Why it is a defect and not the standing reservation.** The plan fixes green as an
identity (`RD-80`, §10.1) and three carriers state it flatly — the note's §4 and §18.2,
the release document's verification row, and register §5.5 — while two independent
sessions read the same commit red. `RS-184`/`RS-196` carry the *class* with owners and a
reopen condition ("the next red run naming that item"), and that condition is now met
twice more; a reservation records an absence, it does not license a carrier claiming a
green no second session reproduces. The file is in the run's ownership (`web_fixtures.py`
is the `W1`/`W4`/`W5` support module), so the fix is in scope.

**Fix.** `connect()` opens with `sqlite3.connect(Path(root) / STATE_FILE)` — no timeout,
no retry, no diagnostic. Give `connect`/`snapshot` the bounded-retry shape the run
already uses (`RD-152`: `IMPORT_ATTEMPTS = 3`, forget on the last error), and on the last
failure include the path, `os.name`, the errno/`winerror` and whether the file and its
directory exist at that instant. That either absorbs the transient or makes the next
round's diagnosis possible. If the mechanism stays unfound, the carriers must state
"green in *n* of *m* runs" with the flake named rather than "`OK (skipped=11)`".

### `RG-42` — Low. `RD-186`'s reason for the control item being a source scan is measurably false, and the mode it excludes is deterministic.

`RD-186` says the control item reads the helper's strings and the call sites "because no
shipped pause can reach the early-tail mode deterministically". The tester measured that
mode as deterministic — the rotate shape answers `200` in **3 of 3** repeats at 0.60,
0.90 and 1.00 s, and `400` from 1.05 s — so a behavioural item is available and is not
what ships. **Fix:** one item that runs `stalled()` at a **local** 0.9 s pause (not the
class constant), asserts `status == 200` and that `stall_message` on that observation
names the budget and the status it got; then `RD-186`'s reason reads "the shipped pause
cannot reach it, so the control measures it at a pause that does".

### `RG-43` — Low. The refused-route stall item's plant limb names one cause for two misses, and `RS-193` claims both limbs are named.

At `STALL_PAUSE = 0.9` the refused item fails at `assertEqual(planted_status, 0,
planted_text[:40])` with `403 != 0` and the message "the plant kept an answer the reset
discards" — but nothing was discarded: the tail landed inside the one-second budget, so
the pre-fix read drained it and the answer survived. That is `RG-34`/`RG-40`'s class in
the one assertion the round left alone, and `RS-193`'s discharge ("the miss it can
produce is named by `stall_message`") is true of the 400 shape only. **Fix:** branch that
message on the observation too (or assert the answer's elapsed time is at least
`BODY_TIMEOUT_SECONDS`), and narrow `RS-193`'s sentence to the limb it covers.

### `RG-44` — Low. `RD-185`'s premise — the empty request line's one answer — is asserted by no item.

`RD-185` rejects the review's "gate the guard on `parsed`" fix because an empty line
"answers nothing at all" under it. `grep -rn "empty request line\|no word" tests/` → 0
hits, and the only one-word payload in the suite (`BADLINE\r\n\r\n`) takes the different
`2 <= len(words) <= 3` branch. Measured by the tester: shipped 445 bytes, one
`HTTP/1.0 400`, five headers, one access line `- - 400`; with `_declared_version` planted
out, 30 bytes and zero status lines. The property exists, is the reason the chosen fix
was chosen, and can regress unobserved. **Fix:** one item beside the version-less one:
send `b"\r\n\r\n"`, assert the one `400` with the five headers and one access line, and
plant the helper away as its sibling does.

### `RG-45` — Low, repaired in this commit. Four carriers contradict their own rows.

| Carrier | What it said | Measured |
| --- | --- | --- |
| register §0 census row | 120 `RD-*` (range to `RD-181`), 132 `RS-*` (range to `RS-194`) | 125 `RD-` rows to `RD-187`; 138 `RS-` rows, 128 in this run's series to `RS-199` plus 10 carried |
| register §2.3, the owed `R-OG-14.4` amendment | "**SHALL** equal the **twelve** names — the ten read names … plus `lock`, `recover`, `write` and `close`" | the list is **fourteen**, which is what `RD-84` implements and `RS-108` already records as the corrected count |
| plan §4.3 | "the peer's uid is checked before a request byte is read" | `SO_PEERCRED`/`getpeereid` occur nowhere; `RS-106` records the absence, `RS-73` and the plan text still read as if the check existed |
| register `RS-198` | "multi-record NVD JSON is truncated (~2 000 bytes)" | the ITSO measured 35 676 bytes of full records at `resultsPerPage=5`; the bound is pagination, not truncation |

All four are corrected here (`RD-190`), because the review extends the census row it
must keep true and a carrier that contradicts its own row is the class `RG-06`/`RG-19`
returned. The orphan `RD-92` — cited by plan §6.2, absent from the register — is
**not** invented here; it is `RS-202`.

## 5. Reservations

Opened here (owner and reopen condition in the register, §2.28):

| # | Subject |
| --- | --- |
| `RS-200` | `RG-41`: the gate's load-dependent red at `fixtures.snapshot` → `connect` → `sqlite3.OperationalError`, now 2 of 6 full discovers at this commit across three sessions; `RS-184`/`RS-196`'s class, their reopen condition met again (`tester` + `developer`) |
| `RS-201` | the refused-route stall item can be green without the deadline being spent: at a pause inside the budget the subject passes and only the plant reddens, so the limb it names is not exercised (`developer`) |
| `RS-202` | `RD-92` is cited by plan §6.2 and has no register row, so the ownership rule the plan leans on carries no recorded reason (`documentalist`) |
| `RS-203` | a request line that never terminates is closed with no answer at the read timeout (ITSO: 0 bytes, closed at 10.001 s): totality holds for **complete** lines, and the owed `R-OG-4.15` text must say so (`itso` + `spec_specialist`) |
| `RS-204` | a mutating row forwards the service's `reason` into a served body with nothing pinning that it carries no path; every reason is a module literal today (`developer` + `itso`) |

Moved by measurement:

- `RS-195` — **closed**: verified here on both interpreters, and by the tester with a
  reconstruction of the pre-fix handler.
- `RS-193` — discharged on the 400 limb only; its second limb becomes `RG-43`/`RS-201`.
- `RS-184` / `RS-196` — reopen condition **met again** (2 of 6), see `RS-200`.
- `RS-197` (CISA KEV unreachable, **fourth** round) and `RS-198` (OSV and the GHSA API
  refuse; the NVD limb corrected) — both stand.
- `RS-14` — release verdict **`WITHHELD`**, re-issued at the unchanged authority blob.

## 6. Increments

All eight are green and none is at stake: `W0` 24, `W1` 44 with `PENDING` empty and 23
declared modules on disk, `W2` 30 + 40, `W3` 24, `W4` 29 with the five refusal rows in
clause order, `W5` 74 (`RS-72`'s in-process limit stands), `W6` **53** with header
totality holding for 25 of 25 shapes measured and one answer per request, `W7` the three
documentation predicates of the guard set. Coverage stays 55 behavioural + 5
refusal-rendered + 3 deferred of 63 (`RS-88`); no clause moves bucket.

## 7. What this review does not claim

Three full-discover runs and one guard-set run of its own; the probes run in-process
against synthetic roots in the system temp directory. No browser, rendered pixel,
contrast measurement, focus traversal or assistive-technology pass (`BLK-WEB-RENDER`,
`RS-04`); no real `AF_UNIX` bind (`RS-72`), so the three mutating rows answer `503` live;
no `0600`/`0700` evidence (`RS-02`); no container (`RS-01`); no live Ollama reachability
(`RS-86`); no security clearance — the release verdict stays `WITHHELD` (`RS-14`). The
CPython 3.11.16 measurements are a portability probe of the same handler, not a gate run:
the gate is defined on the project driver and WSL is not evidence (plan §10.1). The live
`.acp-orchestrator/` was never opened; only `127.0.0.1` was contacted; no Oracle
connection, no credential, no `docker`.

## 8. Contributions for the task-note owner

Markdown for the `documentalist` to fold into
[`../tasks/orchestrator-gui-v2.4.0.md`](../tasks/orchestrator-gui-v2.4.0.md) once the
implement step closes `RG-41`…`RG-44`. The figures are this review's and the two
independent sessions'.

**Verification, ninth review (commit `35567bb`).**

| Check | Result |
| --- | --- |
| full discover, project driver | `Ran 1997 tests`, `OK (skipped=11)`, exit 0 — 175.931 s and 176.300 s in this session, 181.442 s in the tester's, 172.825 s in the ITSO's; floor 1860 met on every green run |
| the same, red | **2 of 6 runs** at this commit: `FAILED (errors=1, skipped=11)` at `test_web_security.MutatingRouteTests.test_each_mutating_route_answers_503_with_one_line_and_no_change` → `web_fixtures.snapshot` → `connect` → `sqlite3.OperationalError` (1 of 3 here, 1 of 2 in the ITSO's, 0 of 1 in the tester's); the module alone is green 53/53 (`RG-41`, `RS-200`) |
| twelve-module guard set | `Ran 197 tests`, `OK`, no skip line (94.062 s here, 92.558 s and 92.650 s in the two sessions) |
| the eight verification modules | 24 / 44 / 30 / 40 / 24 / 29 / 74 / **53** = **318** |
| the round's items | **2 added, 0 removed**; **0** assertion or skip line removed; `1995 + 2 = 1997` |
| skip census | 11 = 6 PTY + 5 Windows-interpreter, all inside `test_achat_*`; none in the eight modules |
| `RG-39`, the two header-refusal shapes | `GET / HTTP/0.9` + 101 headers and + a 65 536-byte header line: **465 bytes**, one `HTTP/1.0 431`, five headers, no `Server:`, one access line `GET - 431` — on 3.14.10 and on 3.11.16 |
| `RG-39`, the wider sweep | 15 shapes here, 25 in the ITSO's and 15 in the tester's: one status line, five headers, no `Server:`, one access line each (400 445 B, 431 465 B, 414 446 B, 501 449 B, 505 460 B); two pipelined `GET`s answer once |
| `RG-39`, the plant | `_declared_version` removed: 60 bytes, **zero** status lines, access `GET - 431` then `GET - 400`; on 3.11.16 `HTTP/9.9`, `HTTP/2.0` and `FOO/1.1` answer twice; a reconstruction of the pre-fix handler reproduces 475 bytes and reddens the new item |
| `RG-40` | both call sites route through one `stall_message` branching on `status == 0`; green at 1.2 s, reset sentence at 1.9 s, budget sentence at 0.9 s; the control item reddens under a one-sentence helper and under call sites without it. The refused item's plant limb still carries one cause (`RG-43`) and `RD-186`'s reason is false (`RG-42`) |
| the stall margin (`RS-193`) | re-measured: `200` at 0.50–1.00 s, `400` from 1.05 s, `0` from 1.80 s on the rotate shape; `403` at 0.50–1.75 s, `0` from 1.80 s on the refused shape; the mode is deterministic (3 of 3 at 0.60 / 0.90 / 1.00 s) |
| scope and blobs | no merge (0), no tag (0), no `spec/` or `old_spec/` write in the run's commits; working spec `efceb487…c49ea`/626 and authority `1f721272…5420`/4572 unchanged, no re-pin owed; `PENDING` empty, 23 declared modules on disk; `--root <absent>` → exit 1, one `Error: ` line, nothing created |
| security rows | no control weakened: one masked `send_error` path, five headers on 25 of 25 shapes, one answer per request on 31 malformed and smuggling shapes, drain bounded at 1.0 + 0.75 s (1.760 / 1.771 / 1.763 s measured), 11 adversary roots refused by one predicate across three tiers with no byte created, token spent at most once, planted key absent on all three transcript limbs, 0 external references on the 7 served documents |
| advisories | NVD, EPSS (`0.0047` / p42.298 / 2026-12-08), PSF, cve.org, SQLite and Oracle read; `CVE-2026-119170` (High 8.2) confirmed not exploitable here (FIPS off), `CVE-2026-124249` touches a module the tier does not import; **CISA KEV refused (4th round)**, OSV refused, GHSA API refused, MSRC JS-only — `RS-197`/`RS-198` stand; release verdict **`WITHHELD`** (`RS-14`) |
