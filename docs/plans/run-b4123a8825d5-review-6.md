# Review of run b4123a8825d5 — sixth round

Step `review`, phase `dev`. Reviewed commit **`80b5a58`** on
`task/orchestrator-gui-v2.4.0`, the implement step that closed the four defects of the
fifth review. Worktree clean before and after every measurement; every figure below is
this review's, measured on the project driver (CPython 3.14.10, `sqlite3` 3.50.4,
`os.name == "nt"`, `AF_UNIX` absent). Scratch: `build/review6/` (untracked).

Plan of record: [`run-b4123a8825d5-plan.md`](run-b4123a8825d5-plan.md), revision 2.
Fifth review: [`run-b4123a8825d5-review-5.md`](run-b4123a8825d5-review-5.md) (`fail` at
`b160708`). Register:
[`../tasks/run-b4123a8825d5-decisions.md`](../tasks/run-b4123a8825d5-decisions.md).
Request: [`spec/orchestrator_gui.md`](../../spec/orchestrator_gui.md).

## 1. Verdicts

| Role | Verdict | Basis |
| --- | --- | --- |
| `tester` (independent session) | **pass-at-this-commit** | all four closures reproduce on its own fixtures, each with its pre-fix plant reddening; no regression reaches the previously green behaviour; no assertion weakened; suite green three times at 1994 items. Three Low findings returned (`RG-27`…`RG-29`) |
| `itso` (independent session) | **fail-at-this-commit**; release verdict **`WITHHELD`** (`RS-14` re-issued at the unchanged blob) | no security control weakened: a hostile peer is bounded to **1.754–1.788 s** per request, the new `400` forwards **0 bytes** to the token-spending service on every malicious shape, the sidecar causes refuse and leak no path. Four Low carrier/code defects (`F-2`…`F-5`), one **pre-existing, unrecorded** unbounded path on the header phase (`F-1`, 17.215 s / 21.234 s for 8 s / 12 s of drip, identical at `b160708`), two dependency advisories (`F-6`, `F-7`), one reasoning-only note (`F-8`), one consultation gap (`F-9`) |
| Project Lead (this record) | **fail** | six defects (`RG-27`…`RG-32`) and one informational row (`RG-33`), all fixable by the implement step; seven reservations (`RS-183`…`RS-189`). No increment is at stake and no behaviour on the closures is wrong — every defect is a carrier, docstring, register or test-robustness row, which is the `RG-26`/`RS-173` class this run has now returned three rounds running |

**What changed since the fifth review.** All four rows are closed as *stated*, and this
time the measurement matches the sentence: the drip no longer holds the serving thread
(1.47 s here, 4.71 s with the pre-fix read planted back), a body the tier did not read is
`400` with 466 readable bytes and nothing forwarded, the three sidecars name three
causes at the gate and the opener, and the carriers quote the band they measured. The
suite grew 1989 → 1994, the floor holds, the eight modules read 315, the guard set reads
197 with no skip line, and the two full discovers here are green.

What the round did not do is keep its sentences level with the code. Six rows survive
because the carriers, the docstrings and the register still say more than the tiers do:
the write service names **no** sidecar cause while five carrier sentences say it names one
(`RG-28`), `body_expired` is written and never read while its comment says two callers
read it (`RG-27`), "at most 1.75 × the budget" is exceeded by the carriers' own sample
(`RG-30`), and "the answer survives the close" holds only inside the allowance — a
remainder arriving at 1.8 s still loses the answer entirely (`RG-31`). None of them
changes a behaviour; each is a one-sentence or one-attribute fix.

Phase `dev`, so nothing here stops the step (`agents/team_lead.md` rule 10); no question
goes to the operator, and every open item is either a defect the implement step can fix
or a reservation with an owner and a reopen condition (`RS-183`…`RS-189`). A defect
implement can fix still fails the review, and all six can.

## 2. What was executed

| # | Command or fixture | Observed |
| --- | --- | --- |
| 1 | full discover, project driver, **two consecutive runs** | `Ran 1994 tests in 172.255s`, `OK (skipped=11)`, exit 0; then `Ran 1994 tests in 175.382s`, `OK (skipped=11)`, exit 0 — floor 1860 met 2 of 2 |
| 2 | twelve-module guard set of plan §10.1.1 | `Ran 197 tests in 92.260s`, `OK`, no skip line |
| 3 | the eight verification modules, one run each | 24 / 44 / 30 / 40 / 24 / 29 / 74 / **50** = **315**, every module `OK` (was 311) |
| 4 | `RG-23` shipped: declared 25 000 bytes, one byte every half budget, a concurrent `GET /` | the concurrent page answers in **1.47 s** (2 875 bytes), the next `GET /` in 0.02 s |
| 5 | `RG-23` planted: the pre-fix per-call `stream.read(count)` | the same client waits **4.71 s** — the plant, not the tier, is what bounds the wait |
| 6 | `RG-24`: 53-byte `POST /api/transcripts/rotate`, halves 0.6 / 1.5 / 3.0 s apart | 0.6 s → `200`, service called once with the payload whole (428 bytes); 1.5 s → **`400`, 466 readable bytes, 0 service calls**; 3.0 s → **0 bytes, status 0** |
| 7 | `RG-24` bracket, 1.6 / 1.7 / 1.8 / 2.0 / 2.5 s | `400` + 466 bytes at 1.6 and 1.7 s; **0 bytes from 1.8 s** — the boundary is the 1.75 s design bound, not 1.5 s |
| 8 | `RG-24` refused route (`Origin: http://evil.example`), halves 1.5 / 3.0 s apart | `403` + 423 bytes at 1.5 s; **0 bytes at 3.0 s** |
| 9 | the new `400` answer, verbatim | all five headers (`Content-Security-Policy`, `X-Content-Type-Options`, `Referrer-Policy`, `Cache-Control`, `X-Frame-Options`), `Content-Length: 44`, `{"error": "The request could not be read."}` |
| 10 | `RG-25`: a seeded `delete`-mode store carrying only a 32 768-byte `-shm` | probe **`stale-wal-index`**, gate `UNMEASURED` with "carries a **residual wal-index**", opener "carries a residual wal-index; refusing to serve it.", census and store bytes unmoved |
| 11 | `RG-25`: `-wal` (256 B) and `-journal` (512 B), same shape | `unfinished-wal` and `hot-journal`, each with its own sentence at gate and opener |
| 12 | `RG-25`: the write service, all three sidecars | **one sentence for all three**: "The root carries no console state: state.sqlite3 cannot be read as a console store." (`bridge.state_refusal`) |
| 13 | `body_expired`'s readers | `git grep -n body_expired` → declaration and three assignments, **no read site** in `orchestration/` or `tests/` |
| 14 | socket timeout the answer is written under | `server.ConsoleHandler.timeout` = **10.0**, restored before `_send` and `send_error` (`RS-174` discharged) |
| 15 | `test_web_security`, thirteen whole-module runs | `OK` 22.214–24.710 s on eleven, and **2 runs red with `sqlite3.OperationalError: unable to open database file`** at `fixtures.snapshot`, both of them while a full discover ran in another process — see `RS-184` |
| 16 | the same failing item alone, twelve runs | 12 of 12 `OK` (0.548–0.591 s each) — the flake needs the module's fixture churn, not the item |
| 17 | scope, measured | `git rev-list --merges main..HEAD` → 0; no `v2.4.0` tag; only `task/orchestrator-gui-v2.4.0` at `HEAD`; the run's only `spec/` commit is `d03f26a`, before the plan; authority `1f721272…5420`, 4572 lines and working spec `efceb487…c49ea`, 626 lines — **unchanged, no re-pin owed**; no credential, token value or key material in `main...HEAD` |
| 18 | the round's item arithmetic | 6 new `def test_`, 1 removed → **5** new items (4 in `test_web_security`, 1 in `test_web_gate`), `1989 + 5 = 1994` |

## 3. Closure of the fifth review's four rows

| Finding | Status | Proof at `80b5a58` |
| --- | --- | --- |
| `RG-23` the "one deadline" does not bound a drip | **closed** | rows 4–5: the budget is recomputed before every socket read (`read1`, one per pass) — 1.47 s shipped against 9.13 s at the fifth review, 4.71 s with the per-call read planted back; the item the carriers claimed now exists (`git grep -n drip -- tests/` → `test_web_security.py:869`), with a concurrent second client. The tester measured the same figure at three drip rates (0.5 / 0.25 / 0.10 s), so the bound is the budget and not a longer per-operation timeout |
| `RG-24` a stalled body is forwarded as `{}` and its answer is lost | **closed inside the allowance** | rows 6–9: `400` with 466 readable bytes and 0 service calls at a 1.5 s stall; the pre-fix pair forwards `{"action": "rotate", "confirm": false}` and loses the answer; the refused route answers `403` with 423 bytes. **Outside** the allowance the loss returns (row 7: 0 bytes from 1.8 s) and the carriers state it in a shape narrower than the behaviour (`RG-31`) |
| `RG-25` a lone `-shm` unbindable, cause misnamed | **closed on the cause; the serving limb stays open** | rows 10–11: `stale-wal-index` / `unfinished-wal` / `hot-journal`, one per file, at the gate, `admit`, `build_server` and the opener, census and store bytes unmoved, the removal control served. `RD-147`'s limb is not re-opened (`RS-171`), and the third tier names no cause (`RG-28`) |
| `RG-26` "answered in under 1 s" is not what the code does | **closed** | note §4, §14, §15.1 and the release document now read "at the one-second budget (measured 1.00–1.02 s)" and name the close allowance; `grep -rn "under 1 s"` finds only historical quotations. The replacement sentence carries its own overstatement (`RG-30`) |

The first three reviews' rows remain closed; nothing in this commit reopens them. The
`RS-172`, `RS-173` and `RS-174` discharges are confirmed by measurement (rows 4, 9, 14),
with `RS-172`'s five-run limb and `RS-180`'s wording carried forward (`RS-189`, `RG-31`).

## 4. Defects returned to the developer

| # | Sev | Defect | Evidence | Fix |
| --- | --- | --- | --- | --- |
| `RG-27` | **Low** | **`ConsoleHandler.body_expired` is written three times and read nowhere, while its comment says two callers read it.** The drain's second phase reacts to `remaining > 0` and the body reader to `len(raw) < length`; the flag is dead state in the function that bounds a peer-controlled resource. The `_body_read` docstring adds a second false sentence ("the body reader treats a short body as unusable" is true of the *caller*, not of a read of this flag) | row 13: `git grep -n body_expired -- orchestration/ tests/` → `794` (declaration), `851`, `858`, `863` (sets); **0 read sites**. Deleting the attribute changes no measurement: every case in §2 behaves identically (tester: same conclusion, deleting it changes nothing) | delete the attribute and the two sentences that describe it, or read it in `_drain_body`'s second-phase condition and in `_read_body`'s short-read branch |
| `RG-28` | **Low** | **The write service names no sidecar cause; it collapses all three into one sentence — and five carrier sentences plus one item name say it does.** The gate, `admit`, `build_server` and the opener answer `hot-journal` / `unfinished-wal` / `stale-wal-index`; `bridge.state_refusal` maps every non-absent probe reason to `REFUSAL_NOT_A_STORE` | row 12: `bridge.state_refusal(<lone -shm root>)` and `bridge.state_refusal(<stale -wal root>)` both answer "The root carries no console state: state.sqlite3 cannot be read as a console store."; six items in `test_web_service.py` pin that string. Falsified sentences: `decisions.md:235` (`RD-163` "at the gate, the opener **and the write service**"), `:595` (`RS-171` the same), `:662` (the landing log's "one cause per sidecar at all three tiers"), note `:449` ("each named by the gate, the opener **and the write service**"), `CHANGELOG.md:115` ("at the gate, the read-only opener **and the write service**"), and the item name `test_all_three_tiers_name_a_lone_wal_index_and_not_a_hot_journal`, whose body asserts only `assertIsNotNone(service)`. The note's own row 114 and the release's row 59 are honest ("…and a refusal at the write service") | either name the cause in `bridge.py` (the probe already returns it: one `PROBE_REFUSAL_REASONS`-shaped map, or reuse `gate.PROBE_REFUSAL_REASONS`), or correct the five sentences and rename the item to what it asserts. Doing both is not needed; leaving both is `RG-19`'s class |
| `RG-29` | **Low** (test robustness) | **The two stall items pause 1.5 s against a 1.75 s allowance: 0.20–0.25 s of margin, and a miss does not read as a timing failure but as `RG-24` returning.** If the tail lands past the allowance the answer is lost and the item reddens with `0 != 400` / `0 != 403` — the exact line a broken `RG-24` produces | row 7: the answer is kept at 1.6 s and lost at 1.8 s, so the window is ~1.75 s and the item's own pause sits 0.25 s inside it; the tester measured `1.7 s` → 3 of 3 pass, `1.8 s` → 3 of 3 lost, and 10 of 10 green item runs today | pause 1.2 s in both items (0.55 s of margin, the sibling `403` item's own slack), or assert on a fixture whose remainder arrives on a signal rather than on a sleep |
| `RG-30` | **Low** | **"At most 1.75 × the budget" is exceeded by the carriers' own sample and by mine.** The design maximum is `1.0 + 0.75`; every real request carries scheduler overhead, so the sentence is false by 0.004–0.038 s where it is written, in the paragraph that corrected `RG-26` | eight samples at the ITSO's session: `1.754, 1.758, 1.760, 1.764, 1.767, 1.770, 1.772, 1.788 s`; the carriers' own figure `1.76–1.78 s`; the design maximum `1.75 s` | say "at most the budget plus the close allowance (1.0 + 0.75 s; measured 1.76–1.79 s)" in note §15, the release limitation and `RS-179` |
| `RG-31` | **Low** | **"The answer survives the close" and "a peer that keeps sending past both allowances" name a narrower shape than the behaviour.** Measured, the loss is not about a peer that *keeps* sending: a peer that **stops** for 1.8 s and then sends its declared remainder also loses its answer entirely (status `0`, `0` bytes). The mechanism is "declared bytes still inbound at close", not "a peer that never stops" | rows 6–8: kept at 1.6/1.7 s, **lost at 1.8/2.0/2.5/3.0 s**, on the mutating route and on the refused route alike; the tester measured the same boundary 3 samples per point. `CHANGELOG.md:108` and the release row 62 say "so the answer survives the close" unconditioned; the release limitation and note §15 condition it as `RS-180` — a peer that "keeps sending" | condition the three sentences ("inside the close allowance") and widen `RS-180`'s sentence to "a remainder that arrives after both allowances, whether the peer paused or kept sending", naming the 1.75 s window |
| `RG-32` | **Low** | **The owed cause-naming amendment is labelled `R-OG-4.9 (amendment)`, an id in force for a different subject.** A spec write that applies it would either rewrite the store-gate clause or duplicate an id, and `RD-137`'s citation guard cannot catch it because the id *is* in force | `grep -n "R-OG-4.9" spec/orchestrator_gui.md` → lines 210, 266 ("The start SHALL take a store gate with three verdicts…"), 409; the register's §2.3 row reads "**`R-OG-4.9` (amendment) — one cause, one sentence**" (`decisions.md:360`) | renumber the owed amendment to the next free §4 id (`R-OG-4.13`, after the already-owed `4.11`/`4.12`) before the next `spec/` write |
| `RG-33` | **Info** | **The round's item count is stated one short.** "the four new items of the fifth-review round" is five: four in `test_web_security` and one in `test_web_gate` (`test_the_collapsed_cause_is_what_reddens_the_wal_index_item`), with one item renamed. The Annex's `50 (was 46)` is right; the full-discover row's figure is not | row 18: 6 added `def test_`, 1 removed, `1989 + 5 = 1994` | say "five new items (four in `test_web_security`, one in `test_web_gate`)", or drop the count from the row and keep the total |

`RG-27`…`RG-33` are all one-sentence or one-attribute rows. None reopens a closure,
weakens a control or changes a measurement; the two that matter most for the next landing
are `RG-28` (a tier claimed to name a cause it does not) and `RG-31` (the shape of the
loss the fix leaves behind).

## 5. Advisories, recorded as reservations

| # | Subject | Measured |
| --- | --- | --- |
| `RS-183` | **The inbound deadline bounds the body only: the request line and the header block are bounded per socket operation, so a header drip holds the single serving thread for as long as it drips.** Pre-existing — the same figures at `b160708` — and outside the plan's clause set (`R-OG-4.10` asks for a read timeout and a header cap, not a header deadline). Consequence argued, not measured to its end: with one byte every 9 s under the 8 192-byte cap a single loopback connection could hold the tier for hours, but this tier is single-threaded by design and already yields to any local peer that opens connections in a loop, so the escalation is small; the honest carrier is a reservation, not a widened diff | 8 s of header drip → a concurrent `GET /` waited **17.215 s**; 12 s → **21.234 s**; `b160708` → **17.222 s** / **21.224 s** (`build/review6/itso/probe_header.py`) |
| `RS-184` | **`fixtures.snapshot()` / `fixtures.connect()` have no retry, so a one-shot OS refusal reddens an item untouched by this commit** — the `RG-21` class, in a helper this run introduced (`8ca91b0`, W1). Reproduced **2 of 13** whole-module runs of `test_web_security`, **both while a full discover ran in another process**; 0 of 8 on an otherwise idle box, 0 of 12 isolated item runs, 0 of 6 full discovers (2 here, 3 in the tester's session, 1 in the ITSO's). The item, the helper and the connector are untouched by `80b5a58`, so this is an evidence-quality row and not a defect of the reviewed change | `sqlite3.OperationalError: unable to open database file` at `test_web_security.py:546` → `fixtures.snapshot` → `web_fixtures.py:306` → `connect()` → `sqlite3.connect(Path(root) / STATE_FILE)` |
| `RS-185` | **The bundled SQLite is one minor version behind ten published CVEs**: `sqlite3 3.50.4` inside the affected range of ten CVEs fixed in **3.54.0**, two scored High (`CVE-2026-119373` FTS5 heap overflow 8.5/7.8, `CVE-2026-119375` page-cache disclosure 6.8/5.5). Measured compile options: FTS3/4/5 and RTREE **on**, SESSION off. Reachability through this tier is nil and demonstrated — fixed statements only, no FTS table ever created or queried, and a supplied `-wal` refused before any open. EPSS ≤ 0.00761; the upgrade path is CPython's | `PRAGMA compile_options`; NVD records read live |
| `RS-186` | **`CVE-2026-119170` affects exactly the installed interpreter** (Python 3.14.10, CVSS v4.0 8.2, `hashlib` FIPS-mode enforcement regression; `sha256` is used for token digests). Not exploitable in this host's configuration and demonstrated: FIPS mode off (`_hashlib.get_fips_mode()` → `0`), `usedforsecurity=True` computes normally. `F-7`'s fourteen further CVEs queued for 3.14.11 do not touch this tier's surface | `_hashlib.get_fips_mode()` → `0`; NVD read live |
| `RS-187` | **The security consultation is still not fully live**: NVD, EPSS (2026-12-07 data), `sqlite.org/cves.html` and the CPython changelog were read live this session; the **CISA KEV feed and the GHSA per-advisory API were not reachable**, so no source is reported clean and the negative KEV result rests on an aggregator. `RS-168`'s successor, not a discharge | per-source table in the ITSO's session; `docs.python.org`, `services.nvd.nist.gov`, `api.first.org`, `sqlite.org`, `osv.dev`, `github.com/advisories` |
| `RS-188` | **`_restore_timeout` gives the answer-write back the full 10 s connect timeout**, where the pre-fix code wrote it under the leftover budget. Reasoned from the code, not reproduced: every reply measured is 423–2 875 bytes, far below a loopback send buffer. A future streamed or large reply would let a peer that stops reading hold the thread for up to 10 s | `server.ConsoleHandler.timeout` = `10.0`; largest reply 2 875 B |
| `RS-189` | **The suite now sits at 172.3–175.4 s, inside `RS-182`'s "budget below 200 s" reopen condition but ~35 s above the fifth review's 139.7 s**: the three new items cost 15.06 s by measurement, the existing refusal items did not slow (`300`-attempt item 1.05 s with the allowance against 1.47 s with `CLOSE_DRAIN_SECONDS = 0`), and ~12 s of the delta is unattributed on this box. `RS-172`'s five-consecutive-run limb also stays open: three consecutive green runs were measured (three in the tester's session, two here, one in the ITSO's), not five | 172.255 / 175.382 s here; 172.723 / 174.841 / 172.434 s in the tester's session; 173.459 s in the ITSO's |

Thirteen reservations stand unchanged and load-bearing: `RS-14` (verdict withheld),
`RS-88` (coverage is 55 behavioural + 5 refusal-rendered + 3 deferred of 63 — **no clause
moves bucket at this commit**), `RS-171`'s serving limb, `RS-178`, `RS-181`, `RS-04`,
`RS-02`, `RS-01`, `RS-72`, `RS-86`, `RS-159`/`RS-122`, `RS-165`, `RS-168`.

## 6. Increments `W0`…`W7` at this commit

Every criterion has items and is green: `W0` golden, `run_state` and the sanitised access
line (`test_web_routes` 24, `test_web_server`); `W1` the read API and the opener's public
set (`test_web_read_api` 44, `test_web_reader`, `PENDING` empty, 23 declared modules on
disk); `W2` the pages, `app.js` and the toggle (`test_web_pages` 30, `test_web_hygiene`
40, a 21-route crawl byte-identical); `W3` the profiles and the pin banner
(`test_web_profiles` 24); `W4` the provider cards, the selection rule and the five refusal
rows (`test_web_providers` 29); `W5` the service, the token and `O_EXCL`
(`test_web_service` 74, in-process only — `RS-72`); `W6` the connector, the three mutating
rows and the header set on every status (`test_web_security` 50, the three routes answer
`503` live); `W7` the three documentation predicates (guard set). **No increment is at
stake in this review**; the four recorded deferrals (`RS-72`, `RS-04`, `RS-02`, `RS-01`)
still bound what can be claimed.

## 7. Not claimed by this review

Two full-discover runs here (six across the three sessions), which are observations and
not a determinism proof (`RS-159`, `RS-122`) — and one whole-module run red on a fixture
flake (`RS-184`), which is the honest counter-example. No browser, rendered pixel,
contrast measurement, focus traversal or assistive-technology pass (`BLK-WEB-RENDER`,
`RS-04`), including whether a browser lets a cross-origin streaming `POST` reach the
loopback port — the reach measured here is a **local peer**, which needs none. No real
`AF_UNIX` bind (`RS-72`), so the write service's cause naming was measured through
`bridge.state_refusal`, the same function the wire path calls. `RS-181`'s reopen is this
host's property and was not reproduced on POSIX or in a container; `RS-188` is reasoned,
not reproduced; no `0600`/`0700` evidence (`BLK-POSIX-MODE`, `RS-02`), no container
(`RS-01`), no live Ollama reachability (`RS-86`), no security clearance — the ITSO's
verdict stays `WITHHELD` (`RS-14`) and its KEV/GHSA gap stands (`RS-187`). The live
`.acp-orchestrator/` was never opened; only `127.0.0.1` was contacted; no Oracle
connection, no credential, no `docker`.

## 8. Contributions for the task-note owner

Markdown for the `documentalist` to fold into
[`../tasks/orchestrator-gui-v2.4.0.md`](../tasks/orchestrator-gui-v2.4.0.md) when the
implement step closes `RG-27`…`RG-33`. The figures are this review's and the two
independent sessions'.

**Verification, sixth review (commit `80b5a58`).**

| Check | Result |
| --- | --- |
| full discover, project driver, two consecutive runs (this session) | `Ran 1994 tests`, `OK (skipped=11)`, exit 0 — 172.255 s and 175.382 s; floor 1860 met 2 of 2 |
| full discover, three runs (tester session) / one run (ITSO session) | 1994 items, `OK (skipped=11)`, exit 0 each (172.723 / 174.841 / 172.434 s; 173.459 s) — six green runs across the three sessions |
| twelve-module guard set | `Ran 197 tests`, `OK`, no skip line (92.260 s here) |
| the eight verification modules | 24 / 44 / 30 / 40 / 24 / 29 / 74 / 50 = **315**, every module `OK` (was 311) |
| the round's items | **5 new** (4 in `test_web_security`, 1 in `test_web_gate`), 1 renamed; `1989 + 5 = 1994` |
| skip census | 11 = 6 PTY + 5 Windows-interpreter, all inside `test_achat_*` |
| blobs | authority `1f721272…5420`/4572, working spec `efceb487…c49ea`/626 — unchanged, no re-pin owed |
| the fifth review's four rows | **all four closed**, `RG-23` and `RG-26` in full, `RG-24` inside the close allowance, `RG-25` on the cause; each with its pre-fix plant reddening |
| the inbound budget | a drip answers a concurrent `GET /` in **1.46–1.48 s** at three rates against 9.13 s, and holds it **4.71–5.48 s** with the pre-fix read planted |
| the stalled body | `400`, **466 readable bytes**, **0 service calls**, store digest unchanged at 1.5 s; **0 bytes from 1.8 s**; the refused route `403` + 423 bytes at 1.5 s, 0 bytes at 3.0 s |
| the per-request worst case | **1.754–1.788 s** over eight samples (budget + close allowance = 1.75 s design maximum) |
| the new `400` | five headers present, no `Server` banner, 44-byte body, one stdout line and one `read … 400` line, **0** `Error: ` lines, no root path, a planted token not echoed |
| the three sidecar causes | `hot-journal` / `unfinished-wal` / `stale-wal-index` at the gate, `admit`, `build_server` and the opener, census and store bytes unmoved, the removal control served; **the write service collapses all three** (`RG-28`) |
| unchanged controls | loopback literal, `Origin` before routing, no `Store(`/`worker_lock`/SQL write/`os.kill` under `orchestration/web/`, no token in any asset, `R-A-48` two-path split green, `RS-174` discharged (10.0 s restored against 0.9999985 s planted) |
| vulnerability intelligence | NVD, EPSS, `sqlite.org`, `docs.python.org` read live; sqlite 3.50.4 inside ten CVE ranges fixed in 3.54.0 (`RS-185`), CPython `CVE-2026-119170` affecting exactly 3.14.10 and not exploitable here (`RS-186`); **KEV and GHSA not consulted — no source reported clean** (`RS-187`) |
| clause coverage | unchanged: **55 behavioural + 5 refusal-rendered + 3 deferred of 63** (`RS-88`) |

**Open at the sixth review:** seven rows — `RG-27` (`body_expired` written, never read),
`RG-28` (the write service names no sidecar cause; five carrier sentences say it does), `RG-29`
(the two stall items hold 0.20–0.25 s of margin), `RG-30` ("at most 1.75 × the budget"
exceeded by the carriers' own sample), `RG-31` (the post-allowance loss is worded for a
peer that keeps sending, not for one that resumes), `RG-32` (`R-OG-4.9` used twice), and
`RG-33` (the round's item count is five, not four) — plus `RS-183`…`RS-189`.
