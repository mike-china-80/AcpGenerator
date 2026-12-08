# Review of run b4123a8825d5 — seventh round

Step `review`, phase `dev`. Reviewed commit **`3fc3fd9`** on
`task/orchestrator-gui-v2.4.0`, the implement step that closed the six defects and one
informational row of the sixth review. Worktree clean before and after every measurement;
every figure below is this review's, measured on the project driver (CPython 3.14.10,
`sqlite3` 3.50.4, `os.name == "nt"`, `AF_UNIX` absent). Scratch: `build/review7/`
(untracked).

Plan of record: [`run-b4123a8825d5-plan.md`](run-b4123a8825d5-plan.md), revision 2.
Sixth review: [`run-b4123a8825d5-review-6.md`](run-b4123a8825d5-review-6.md) (`fail` at
`80b5a58`). Register:
[`../tasks/run-b4123a8825d5-decisions.md`](../tasks/run-b4123a8825d5-decisions.md).
Request: [`spec/orchestrator_gui.md`](../../spec/orchestrator_gui.md).

## 1. Verdicts

| Role | Verdict | Basis |
| --- | --- | --- |
| `tester` (independent session) | **pass-at-this-commit** | all seven closures reproduce on its own fixtures, four with plants of its own making; suite green twice at 1994 items, guard set 197 with no skip line, eight modules 315, no assertion relaxed; **three Low carrier/comment rows returned** (`RG-34`…`RG-36`) |
| `itso` (independent session) | **fail-at-this-commit**; release verdict **`WITHHELD`** (`RS-14`, re-issued at the unchanged authority blob) | no security control weakened by `3fc3fd9`; every control of the landed surface holds as measured **except** header totality on a version-less / `HTTP/0.9` request line (`F-1`, no status line and none of the five headers) and the code comment that keeps the figure `RG-30` removed from the carriers (`F-2`) |
| Project Lead (this record) | **fail** | five defects (`RG-34`…`RG-38`), every one a comment, a carrier row or one request-shape item, all fixable by the implement step; two reservations opened (`RS-193`, `RS-194`) and one widened (`RS-192`). No increment is at stake: all eight `W0`…`W7` criteria are green |

**What changed since the sixth review.** All seven rows are closed as *stated*, and this
time three of them are closed by changing the code rather than the sentence: the write
service names one sidecar cause per file in the gate's own noun phrases (`RG-28`), dead
state in the peer-facing drain is gone (`RG-27`), and the stall items moved 0.30 s further
inside the allowance (`RG-29`). The suite grew by no item — the round added and removed
none — and reads 1994 on every run measured this round, the guard set reads 197, the eight
modules 315.

What the round did not do is finish the sweep it started. Two of the five rows are sentences
the round's own fix left behind: the stall comment says a miss will not read as `0 != 400`
and a miss at 1.9 s produces exactly `0 != 400` (`RG-34`), the two stall rows of note §4
still say the body arrives at 1.5 s while the row six lines below says `STALL_PAUSE = 1.2`
(`RG-35`), `RD-163` still points at the amendment by the id `RG-32` removed (`RG-36`), and
`server.py` still carries the `1.75 x the budget` figure `RG-30` took out of every carrier
(`RG-38`). The fifth is new and larger than a sentence: `R-A-51`'s header totality and
`CHANGELOG.md`'s "every response" are both false for a request line carrying no version
(`RG-37`).

Phase `dev`, so nothing here stops the step (`agents/team_lead.md` rule 10); no question
goes to the operator, and every open item is either a defect the implement step can fix or
a reservation with an owner and a reopen condition (`RS-193`, `RS-194`). A defect implement
can fix still fails the review, and all five can.

## 2. What was executed

| # | Command or fixture | Observed |
| --- | --- | --- |
| 1 | full discover, project driver, `-m unittest discover -s . -p 'test_*.py'` | `Ran 1994 tests in 175.008s`, `OK (skipped=11)`, exit 0 — floor 1860 met |
| 2 | twelve-module guard set of plan §10.1.1, one run | `Ran 197 tests in 89.881s`, `OK`, **no skip line** |
| 3 | `git grep -n body_expired -- orchestration tests` | exit 1, **0 hits** (only historical quotations in `docs/`); `hasattr(server.ConsoleHandler, "body_expired")` → **`False`** |
| 4 | the three tiers' sentences, read from the modules (`build/review7/probe_closures.py`) | `bridge.REFUSAL_CAUSES` → `hot-journal` "…carries a hot journal.", `unfinished-wal` "…an abandoned write-ahead log.", `stale-wal-index` "…a residual wal-index."; the gate and the opener say the same three noun phrases; every other limb falls back to `REFUSAL_NOT_A_STORE` |
| 5 | per-request worst case, 6 samples of a declared 60 000-byte body with 10 bytes sent and the peer never finishing (`probe_bound.py`) | answer readable at **1.7587 / 1.7613 / 1.7653 / 1.7658 / 1.7717 / 1.7731 s**, `403` + 423 bytes each — **every sample above the 1.75 s design maximum**, so "the budget plus the allowance" is the honest wording and the maximum is a floor (`RS-179`) |
| 6 | keep/lose boundary, two halves of a 53-byte `rotate` body (`probe_bound.py`) | **kept** at 1.2 / 1.6 / 1.7 s (`403` + 423 B on the foreign-Origin shape); **lost** at 1.8 and 2.0 s (status `0`, `0` bytes) |
| 7 | the two stall items with the pause moved past the allowance, `STALL_PAUSE = 1.9` (`probe_stall_miss.py`) | `Ran 2 tests`, **FAILED (failures=2)** — `AssertionError: 0 != 400 :` and `AssertionError: 0 != 403 :`, the exact signature `RG-34`'s sentence says a miss cannot produce |
| 8 | raw-socket header probe (`probe_headers09.py`) | `GET /\r\n\r\n` and `GET / HTTP/0.9\r\n\r\n` → response is the bare body `Forbidden.`, **10 bytes, no status line, none of the five headers**; the same on a mutating row; the `HTTP/1.1` control carries all five (2 396 B), `TRACE` → `501` with all five (`RG-37`) |
| 9 | scope | `git rev-list --merges main..HEAD` → **0**; no `v2.4.0` tag; only `task/orchestrator-gui-v2.4.0` at `HEAD`; the run's only `spec/` commit is `d03f26a`, before the plan |
| 10 | blobs | working spec `efceb487…c49ea`, 626 lines; authority `1f721272…5420`, 4572 lines — **unchanged, no re-pin owed** |
| 11 | static scope rows | `git grep -n docker -- tests/ orchestration/web/` → **0**; every `HTTPConnection(` in `tests/` resolves to `127.0.0.1` or `gui.HOST_ADDRESS`; the only `Store(`-shaped calls under `orchestration/web/` are `ReadOnlyStore(`; `os.kill`/`worker_lock` → **0** |
| 12 | `python -m orchestration web --root <absent>` | exit **1**, **one** `Error: The console state is absent (UNMEASURED); refusing to serve it.` line, the root **not created** |
| 13 | module manifest | `PENDING = frozenset()`, `DECLARED_COUNT = 23`, **23** module files on disk |
| 14 | the round's item arithmetic | `git diff 0af206d..80b5a58 -- tests/` → **6 added** `def test_` less **1 removed** = **5** net (the rename is the pair in `test_web_gate`); `test_web_security` 46 → **50**, `test_web_gate` 25 → **26**; `1989 + 5 = 1994` |
| 15 | the falsified figure's sweep | `grep -rn "1.75" orchestration/ tests/` filtered for the measured bands → **exactly one** hit, `orchestration/web/server.py:154` (`RG-38`) |
| 16 | the corrected carriers, read in place | note §15, the release limitation and `RS-179` all say "the budget plus the close allowance (`1.0 + 0.75 s`; measured **1.754–1.774 s**)" and call the design maximum a floor; note §4's drain row says 1.755–1.776 s over 22 samples, which my six samples corroborate (1.7587–1.7731 s) |

## 3. Closure of the sixth review's seven rows

| Finding | Status | Proof at `3fc3fd9` |
| --- | --- | --- |
| `RG-27` `body_expired` written and never read | **closed** | rows 3 and 6: the attribute is gone with both sentences, and the behaviour that replaced it is load-bearing — the close allowance is what keeps the answer at 1.2–1.7 s and its absence is what loses it at 1.8 s |
| `RG-28` the write service named no sidecar cause | **closed on the code, not on the sentence** | row 4: three causes, three sentences, the gate's own noun phrases, at the tier that writes; the tester's planted collapse (`REFUSAL_CAUSES = {}`) reddens the three-tier item on `service != REFUSAL_STALE_WAL_INDEX`, and the two pinned `test_web_service` items moved to the cause they now receive. The item name `test_all_three_tiers_name_a_lone_wal_index_and_not_a_hot_journal` now asserts what it says, so no rename was needed |
| `RG-29` the two stall items sat 0.20–0.25 s inside the allowance | **closed on substance; its sentence is `RG-34`** | `STALL_PAUSE = 1.2` at `test_web_security.py:529`, used at all four call sites; rows 6–7: the real boundary is kept to 1.7 s / lost from 1.8 s, so the margin is now **0.55–0.60 s**, and a miss at 1.9 s reddens as `0 != 400` — which is what the comment denies |
| `RG-30` "at most 1.75 × the budget" exceeded by its own sample | **closed in every carrier; one comment left** | row 5 against row 16: the carriers now say "the budget plus the close allowance (1.0 + 0.75 s; measured 1.754–1.774 s)" and call the maximum a floor; the comment at `server.py:154` still states the old figure (`RG-38`) |
| `RG-31` "the answer survives the close" worded for a peer that keeps sending | **closed** | row 6: a peer that **stops** for 1.8 / 2.0 s and then sends its declared remainder loses its answer entirely (status `0`, `0` bytes), on the mutating route and the refused route; inside the allowance it is kept. The three carriers are conditioned to "inside the close allowance" and `RS-180` is widened in the same words |
| `RG-32` the owed amendment carried an id in force | **closed, one pointer left** | `spec/orchestrator_gui.md` carries `R-OG-4.1`…`4.10` only, so neither `4.13` nor `4.14` collides; the amendment is `R-OG-4.13` (register §2.3) and the header clause `R-OG-4.14`; `RD-163` still calls it `R-OG-4.9` (`RG-36`) |
| `RG-33` the round's item count is stated one short | **closed** | row 14: six added less one removed is five, one of them the rename; `1989 + 5 = 1994`; note §4 says five, four in `test_web_security` and one in `test_web_gate` |

The first four reviews' rows remain closed; nothing in this commit reopens them. `RS-172`'s
five-run limb is the implement step's claim and is **not** re-verified here: this session
ran one full discover, the tester two, the ITSO two, so the strongest statement available is
five green runs across three sessions, not five in a row on one box (`RS-159`, `RS-189`).

## 4. Defects returned to the developer

| # | Sev | Defect | Evidence | Fix |
| --- | --- | --- | --- | --- |
| `RG-37` | **Low** | **Header totality and `CHANGELOG.md`'s "every response" are false for a request line carrying no version.** `R-A-51` and `CHANGELOG.md:53` ("Every response carries the five headers, including the library's own `send_error` statuses") are refuted by a shape the library itself produces: `BaseHTTPRequestHandler` sets `request_version = "HTTP/0.9"` for a version-less line, `send_response_only` then emits neither a status line nor a header, and `parse_request` reads no headers for that version, so `_host_ok()` cannot pass and the request falls to the fixed `Forbidden.` body | row 8: `GET /\r\n\r\n`, `GET / HTTP/0.9\r\n\r\n` and `POST /api/transcripts/rotate HTTP/0.9\r\n\r\n` each answer **10 bytes, no status line, none of the five headers**; `GET / HTTP/1.1` carries all five (2 396 B), `TRACE` → `501` with all five; `grep -rn "request_version\|HTTP/0" tests/ orchestration/web/` → **0 hits**, so no item covers it and the plan's `W6` acceptance ("the five headers … on every library-generated status") is not met. Reachable effect is nil — the only body is the fixed literal and no browser emits a 0.9 line — so this is a control-claim defect, not an exploit | normalise `self.request_version` to `"HTTP/1.0"` in an overridden `parse_request` and answer `send_error(400, …)` so the five headers and the sanitised line are emitted; add one item beside the malformed-request-line item with the current bare-body behaviour as its plant; narrow `CHANGELOG.md:53` to the statuses that carry them. ITSO's normative wording for the next `spec/` write is `R-OG-4.15` |
| `RG-34` | **Low** | **The `STALL_PAUSE` comment claims a miss will not read as `RG-24` returning, and a miss reads as exactly that.** The comment says "a miss then reddens as the timing it is, not as `RG-24` returning with `0 != 400`"; both items assert only `assertEqual(status, 400/403, text)` | row 7: with the pause at 1.9 s both items redden with `AssertionError: 0 != 400 :` and `AssertionError: 0 != 403 :` — the sixth review's `RG-29` signature — while the same items are green at 1.2 s. The note's §4 row and the commit message repeat the claim | say what changed: "1.2 s sits 0.55 s inside the 1.75 s allowance where 1.5 s sat 0.25 s, so a miss is less likely — and a miss still reads as `0 != 400`"; or make a miss self-describing, by asserting the elapsed answer time or failing with a message naming the pause |
| `RG-35` | **Low** | **Note §4 states two different pauses for the same two items.** The `RG-24` rows say "the declared body in two halves **1.5 s apart**" and "the rest **at 1.5 s**", while the row six lines below says "both pause `STALL_PAUSE = 1.2` s" | `docs/tasks/orchestrator-gui-v2.4.0.md:122` and `:127` against `:126`; `tests/test_web_security.py:529`. The rows were carried from the fifth-review round and not re-pinned when the constant moved | say `STALL_PAUSE` in rows 122 and 127, or label them as the fifth-review round's measurement with its commit |
| `RG-36` | **Low** | **`RD-163` still identifies the owed amendment by the id `RG-32` removed.** The row calls it "the pinned `R-OG-4.9` amendment's own check"; `4.9` is the store gate, and a reader who follows the pointer finds no sidecar check there | `docs/tasks/run-b4123a8825d5-decisions.md:235`, against `:388` (the amendment is labelled `R-OG-4.13`) and `:400` (the renumber note). The sixth review's `RG-32` was this exact defect one row over | repoint the sentence to `R-OG-4.13` |
| `RG-38` | **Low** | **`server.py` still carries the figure `RG-30` removed from every carrier.** The `CLOSE_DRAIN_SECONDS` comment says "the two allowances together hold the serving thread for **1.75 x the budget**, inside the twice-the-budget ceiling", which is below every measurement the carriers now quote | row 15: it is the **only** remaining `1.75` in `orchestration/` or `tests/`; rows 5 and 16: 1.7587–1.7731 s here, 1.754–1.788 s at the sixth review, against a `1.0 + 0.75 s` design maximum. `RD-173`'s reason says the round reworded "every carrier that stated them" — this is the place the sweep did not reach | one sentence: "the budget plus the close allowance (`1.0 + 0.75 s`; measured 1.75–1.79 s), inside the twice-the-budget ceiling" |

Four of the five are one-sentence edits; `RG-37` is one normalisation, one item and one
CHANGELOG clause. None changes a behaviour the previous five rounds certified, and none
reopens a closure.

## 5. Advisories, recorded as reservations

| # | Subject | Measured |
| --- | --- | --- |
| `RS-193` | **The stall items' *lower* margin is unstated.** `STALL_PAUSE = 1.2` s must exceed the 1.0 s budget by 0.2 s for the tail to arrive after the drain has given up; a server-side delay above 0.2 s before the first body read would let the tail land *inside* the budget and the item would redden as `200 != 400` — a behaviour signature, not a timing one. Reasoned from the mechanism and the measured request time, not reproduced under load | boundary measured kept at 1.2/1.6/1.7 s, lost from 1.8 s; upper margin 0.55–0.60 s (`RS-190`), lower margin 0.2 s |
| `RS-194` | **A full discover can redden in a module this run never touches.** The ITSO's second full discover (run beside another session's) read `FAILED (errors=1)`: `test_orchestration_delivery_stale`, `git push origin task/stale` refused inside the test's own temp directory; **3 of 3 green in isolation**, and `orchestration/delivery.py` is unchanged by `main...HEAD`. Same class as `RS-184`, second instance, in a module that cannot even run alone (it imports `orchestration`, which only an earlier alphabetical `test_acpgen_*` module puts on the path) | 1 error of 1994 under load; 3/3 green isolated |
| `RS-192` (widened) | The three tiers agree on the **sidecar** causes only: for a state file that is a **directory** the gate says "absent", the opener "cannot be opened read-only" and the service "cannot be read as a console store"; for a **held** store the gate says "is held by a writer" while `state_refusal` collapses `StateLocked` into the same fallback. Every limb refuses, so the divergence is a sentence and not a hole | measured at all three tiers, one seeded root per shape |
| `RS-183` (re-measured) | The inbound deadline still bounds the body only: 4 header lines at one per second held a concurrent `GET /` for **13.014 s**. Pre-existing, outside the plan's clause set, owed as `R-OG-4.14` | 13.014 s for 4 s of drip; sixth review 17.215 s / 21.234 s for 8 s / 12 s |
| `RS-141` / `RS-163` (re-owned) | `R-A-48`'s three-path equality measures **two** network-importing modules (`web/server.py`, `bridge.py`) plus `acpgen/gui.py` in its own disjoint set; `web/client.py` imports `json` only and delegates the socket to `bridge.connect`. The plan's `W6` row ("the allowlist gains `client.py` and equals the three paths") is deliberately not followed: adding a module that imports nothing would make the equality vacuous. The guard keeps a non-emptiness assertion and a comment naming `client.py` | independent AST scan, both roots |
| `RS-184` (carried, not reproduced) | 3 whole-module runs and 5 item runs this round, 0 occurrences — consistent with "load-only", no evidence either way about the retry decision | 0 of 3 here against 2 of 13 at the sixth review |
| `RS-185`, `RS-186`, `RS-187` (carried) | `sqlite3` 3.50.4 inside ten CVEs fixed in 3.54.0 (FTS5 reachable only by creating an FTS table, which the tier never does; a supplied `-wal` is refused before any open, which blocks the disclosure CVE); `CVE-2026-119170` (High, 8.2) on exactly 3.14.10, not exploitable here (FIPS mode `0`, measured); **KEV and the EPSS API still unanswered**, so no source is reported clean | `PRAGMA compile_options`, an FTS5 `CREATE` that succeeds, `_hashlib.get_fips_mode()` → `0`; NVD/GHSA/OSV read through an index, no primary fetch |

Twenty reservations stand unchanged and load-bearing: `RS-14` (verdict withheld), `RS-88`
(coverage is 55 behavioural + 5 refusal-rendered + 3 deferred of 63 — **no clause moves
bucket at this commit**), `RS-171`'s serving limb, `RS-72`, `RS-86`, `RS-04`, `RS-02`,
`RS-01`, `RS-165`, `RS-179`/`RS-180`, `RS-189`, `RS-190`, `RS-191`.

## 6. Increments `W0`…`W7` at this commit

Every criterion has items and is green: `W0` the golden, `run_state` and the sanitised
access line (`test_web_routes` 24, `test_web_server`); `W1` the read API and the opener's
public set (`test_web_read_api` 44, `PENDING` empty, 23 declared modules on disk); `W2` the
pages, `app.js` and the toggle (`test_web_pages` 30, `test_web_hygiene` 40); `W3` the
profiles and the pin banner (`test_web_profiles` 24); `W4` the provider cards, the selection
rule and the five refusal rows (`test_web_providers` 29); `W5` the service, the token and
`O_EXCL` (`test_web_service` 74, in-process only — `RS-72`); `W6` the connector, the three
mutating rows and the header set (`test_web_security` 50, the three routes answer `503`
live, header totality true for `400`/`403`/`414`/`501`/`505` and false for the version-less
shape — `RG-37`); `W7` the three documentation predicates (guard set). Eight modules,
**315** items. No increment is at stake in this review; the four recorded deferrals
(`RS-72`, `RS-04`, `RS-02`, `RS-01`) still bound what can be claimed.

## 7. Not claimed by this review

One full-discover run here, two in the tester's session, two in the ITSO's — observations,
not a determinism proof (`RS-159`, `RS-122`), and one of them **red** in an unrelated module
under load (`RS-194`), which is the honest counter-example. No browser, rendered pixel,
contrast measurement, focus traversal or assistive-technology pass (`BLK-WEB-RENDER`,
`RS-04`), including whether a browser lets a cross-origin streaming `POST` reach the
loopback port — the reach measured is a **local peer**, which needs none. No real `AF_UNIX`
bind (`RS-72`), so the three cause sentences are measured through `bridge.state_refusal`,
the function the wire path calls (`RS-191`). No real symlink could be created on this host
(`WinError 1314`), so the symlink limbs rest on the suite's planted `Path.is_symlink`. No
`0600`/`0700` evidence (`RS-02`), no container (`RS-01`), no live Ollama reachability
(`RS-86`), no security clearance — the ITSO's release verdict stays `WITHHELD` (`RS-14`) and
its KEV/EPSS gap stands (`RS-187`). The live `.acp-orchestrator/` was never opened; only
`127.0.0.1` was contacted; no Oracle connection, no credential, no `docker`.

## 8. Contributions for the task-note owner

Markdown for the `documentalist` to fold into
[`../tasks/orchestrator-gui-v2.4.0.md`](../tasks/orchestrator-gui-v2.4.0.md) when the
implement step closes `RG-34`…`RG-38`. The figures are this review's and the two
independent sessions'.

**Verification, seventh review (commit `3fc3fd9`).**

| Check | Result |
| --- | --- |
| full discover, project driver | `Ran 1994 tests`, `OK (skipped=11)`, exit 0 — 175.008 s here; 177.224 / 172.835 s in the tester's session; 169.893 s in the ITSO's; floor 1860 met every time |
| full discover under concurrent load (ITSO) | `FAILED (errors=1, skipped=11)` — `test_orchestration_delivery_stale`, `git push` refused in its own temp dir; **3 of 3 green in isolation**, module untouched by the diff (`RS-194`) |
| twelve-module guard set | `Ran 197 tests`, `OK`, no skip line (89.881 s here, 90.003 s in the tester's session) |
| the eight verification modules | 24 / 44 / 30 / 40 / 24 / 29 / 74 / 50 = **315**, every module `OK` |
| security-side modules, one process (ITSO) | `test_web_security` 50, `test_web_service` 74, `test_web_hygiene` 40, `test_web_gate` 26, `test_web_reader` 26, `test_static_scans` 16, `test_web_ownership` 8, `test_module_manifest` 7 = **247 items, 0 failures** |
| the round's items | **0 added, 0 removed, 3 assertions replaced** (one strengthened to an equality, two re-aimed at the new cause); the fifth-review round's arithmetic is five new items, `1989 + 5 = 1994` (`RG-33`) |
| skip census | 11 = 6 PTY + 5 Windows-interpreter, all inside `test_achat_*`; no skip decorator in the eight modules |
| blobs | authority `1f721272…5420`/4572 and working spec `efceb487…c49ea`/626 — unchanged, no re-pin owed; the only `spec/` commit on the branch is `d03f26a` |
| the sixth review's seven rows | **all seven closed** — `RG-27`, `RG-28`, `RG-31`, `RG-32`, `RG-33` outright; `RG-29` on substance and `RG-30` in every carrier, each leaving one sentence returned as `RG-34`/`RG-38` |
| the three sidecar causes | one per file at the gate, the opener and the write service, in the same noun phrases; the planted collapse reddens the three-tier item; census and store bytes unmoved |
| the inbound budget | a never-finished declared body answers `403` + 423 bytes at **1.7587–1.7731 s** over six samples, every one above the `1.0 + 0.75 s` design maximum — the maximum is a floor, as the carriers now say (`RS-179`) |
| the close-allowance boundary | kept at 1.2 / 1.6 / 1.7 s; lost at 1.8 / 2.0 s (status `0`, `0` bytes), on both mutating shapes; a miss at 1.9 s reddens the two stall items with `0 != 400` / `0 != 403` (`RG-34`) |
| header totality | five headers and no `Server` banner on `400` / `403` / `414` / `501` / `505` **and** on the `HTTP/1.1` control; **absent, with no status line, for a version-less or `HTTP/0.9` request line** (`RG-37`) |
| token and redaction | one real token minted then 20 bodies and the stderr stream scanned: no token value, no `[A-Za-z0-9_-]{40,}`; the planted key renders `***REDACTED***` with its benign marker and leaves no suffix, and the store still holds it (the honest paired control) |
| refusal rows | five on `/providers` in the order `12.4, 12.5, 12.6, 13.3, 13.4`, each `not in this build` once, no interactive descendant |
| unchanged controls | loopback authority (`0.0.0.0` and `127.0.0.2` → exit 1, one line, the value not echoed), `Origin` before routing, no writable opener under `orchestration/web/`, `R-A-48`'s split green with its non-emptiness assertion, three mutating routes `503` with one `Error: ` line and an unchanged digest |
| clause coverage | unchanged: **55 behavioural + 5 refusal-rendered + 3 deferred of 63** (`RS-88`) |

**Open at the seventh review:** five rows — `RG-34` (the stall comment claims a miss reads as
timing, and a miss reads as `0 != 400`), `RG-35` (note §4 states both 1.5 s and 1.2 s for the
same two items), `RG-36` (`RD-163` still points at the amendment by `R-OG-4.9`), `RG-37`
(header totality and "every response" false for a version-less request line), `RG-38`
(`server.py:154` keeps the `1.75 x the budget` figure) — plus `RS-193` and `RS-194`.
