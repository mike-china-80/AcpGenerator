# Review of run b4123a8825d5 — tenth round

Step `review`, phase `dev`. Reviewed commit **`7671b43`** on
`task/orchestrator-gui-v2.4.0`, the implement step that closed the four defects of the
ninth review. Worktree clean before and after every measurement; every figure below is
this round's, measured on the project driver (CPython 3.14.10, `sqlite3` 3.50.4,
`os.name == "nt"`). Scratch: `build/review10/`, `build/review10-tester/`,
`build/review10-itso/` and `/tmp/review10-{tester,itso}` (all untracked).

Plan of record: [`run-b4123a8825d5-plan.md`](run-b4123a8825d5-plan.md), revision 2.
Ninth review: [`run-b4123a8825d5-review-9.md`](run-b4123a8825d5-review-9.md) (`fail` at
`35567bb`). Register:
[`../tasks/run-b4123a8825d5-decisions.md`](../tasks/run-b4123a8825d5-decisions.md).
Request: [`spec/orchestrator_gui.md`](../../spec/orchestrator_gui.md).

## 1. Verdicts

| Role | Verdict | Basis |
| --- | --- | --- |
| `tester` (independent session) | **pass-with-findings** | `RG-42`, `RG-43`, `RG-44` closed on its own fixtures and mutations; `RG-41`'s prescription delivered and its two limbs proved, but the defect not closed — **2 of its 5 full discovers red at the same item**; `Ran 2001`, eight modules 320, guard set `Ran 197` `OK`; three carrier rows returned (`T-1` Medium, `T-2`/`T-3` Low) and three non-blocking rows (`T-4`…`T-6`) |
| `itso` (independent session) | **pass-with-findings**; release verdict **`WITHHELD`** (`RS-14`, re-issued at the unchanged authority blob) | no control weakened; the retry's blast radius, the diagnostic's reachability and the assertion strength all measured; one High **visibility** finding (a Critical pip advisory in range with no row in this run's register), three Low rows |
| Project Lead (this record) | **fail** | five defects returned (`RG-46` Medium, `RG-47`…`RG-50` Low), all fixable by the implement step; six reservations opened (`RS-205`…`RS-210`). No increment is at stake: all eight `W0`…`W7` criteria stay green |

**What changed since the ninth review.** Three of the four returned defects are closed on
measurement, and the fourth is closed in letter but not in effect:

- `RG-42` — the early-tail mode is now measured by an item at a **local** `0.6` s pause.
  This review re-measured the boundary on its own probe: `200` at `0.30`/`0.40`/`0.50`/
  `0.60`/`0.90`/`1.00` s, `400` from `1.05` s, `0` from `1.80` s, three repeats each, so
  `0.6` s sits `0.40` s inside the boundary and the item reddens with the recorded line
  when it is run at the class constant.
- `RG-43` — the refused-route plant's failure branches on the observation
  (`plant_message`); the control item reads both sentences **and** the call site, and
  reddens under a one-sentence helper. Assertion strength did not drop: the two old
  `assertEqual`s became one tuple assertion requiring both halves.
- `RG-44` — the empty request line is pinned: shipped **445 bytes, one `HTTP/1.0 400`,
  five headers, no `Server:`, one access line `- - 400`**; with `_declared_version`
  planted away, **30 bytes and zero status lines**. Both figures reproduced here.
- `RG-41` — the retry (3 attempts, 0.05 s apart) and the last-failure diagnostics are
  shipped and work on both limbs, but the mechanism they address is not absorbed: at
  `7671b43` an independent session read **2 of its 5 full discovers red at the same item**,
  and the release document states the flake "is absorbed by a retry" (`RG-46`).

Phase `dev`, so nothing here stops the step (`agents/team_lead.md` rule 10); no question
goes to the operator. A defect the implement step can fix still fails the review, and
`RG-46`…`RG-50` can.

## 2. What was executed

| # | Command or fixture | Observed |
| --- | --- | --- |
| 1 | full discover, project driver, run 1 (beside the two independent sessions' suites) | `Ran 2001 tests in 178.156s`, `OK (skipped=11)`, exit 0 |
| 2 | the same, run 2 | `Ran 2001 tests in 207.214s`, `OK (skipped=11)`, exit 0 |
| 3 | the same, runs 3 and 4 **launched as a concurrent pair in this worktree** | `Ran 2001 tests in 176.488s` and `179.795s`, both `OK (skipped=11)`, exit 0 |
| 4 | twelve-module guard set of plan §10.1.1, one run | `Ran 197 tests in 159.101s`, `OK`, no skip line, exit 0 |
| 5 | eight verification modules, `countTestCases()` from the loader | 24 / 44 / 30 / 40 / 24 / 29 / 74 / **55** = **320**; whole discover 2001 |
| 6 | register census, by script | **136** `RD-` rows (`RD-62`–`RD-198`, `RD-92` absent), **143** `RS-` rows (133 in this run's series plus 10 carried), 12 `DBA-OG-` — the ninth review's `RG-45` repair holds |
| 7 | `git diff 35567bb..7671b43 -- tests/` | **4** added `def test_`, **0** removed; **2** removed lines matching `assert` (the `RG-43` plant pair, folded into one tuple assertion); **0** removed lines matching `skip`; no `orchestration/`, `acpgen/`, `spec/` or `old_spec/` file touched |
| 8 | `build/review10/probe_empty_line.py`, `b"\r\n\r\n"` | shipped: 445 bytes, `status_lines=1` (`HTTP/1.0 400 Bad Request`), 5/5 headers, no `Server:`, one access line `- - 400`; `_declared_version` removed: 30 bytes, `status_lines=0`, one access line |
| 9 | `build/review10/probe_early_tail.py`, the rotating shape, three repeats per pause | `200` at 0.30 / 0.40 / 0.50 / **0.60** / 0.90 / 1.00 s; `400` at 1.05 and 1.20 s; `0` at 1.80 s |
| 10 | the new early-tail item, 13 runs (3 alone, 10 while two suites ran) | **13 green, 0 red** — 0.80 s each |
| 11 | `build/review10/mutations.py`, the pre-fix `connect` planted back | both fixture items redden: `sqlite3.OperationalError: unable to open database file` and `AssertionError: 1 != 3 : unable to open database file` — the recorded red-first shape |
| 12 | the same, `plant_message` collapsed to one sentence | the control item reddens: `'the plant kept an answer the reset discards' == 'the plant kept an answer the reset discards' : one sentence for two different plant misses` |
| 13 | `build/review10/verify_t4.py`, `fixtures.CONNECT_ATTEMPTS = 1` (the retry disabled by its own constant) | **both items stay green** — `ran=2 failures=0 errors=0` (`RG-49`) |
| 14 | `build/review10/verify_t3.py`, the refused-route item at a 0.9 s pause | the failure text is the tuple form: `- 'Forbidden.') : the plant kept the answer (403) and nothing was discarded: …` — not the `403 != 0 : …` prefix five carriers quote (`RG-50`) |
| 15 | scope and blobs | `git rev-list --merges main..HEAD` → 0; `git tag --points-at HEAD` → 0; `git diff --name-only 98cee4a..HEAD -- spec old_spec` → empty; working spec `efceb487…c49ea`/626, authority `1f721272…5420`/4572, unchanged, no re-pin owed |
| 16 | carrier claims | `pip` 26.2.1 and `setuptools` 84.2.1 installed; `CVE-2026-133949` and `CVE-2026-145817` occur **0** times in this run's register while `CVE-2026-119170` occurs 5 (`RS-207`) |

The tester ran its own five full discovers (`Ran 2001` each; **three green, two red** at
`test_web_security.MutatingRouteTests.test_each_mutating_route_answers_503_with_one_line_and_no_change`
→ `fixtures.snapshot` → `connect`, the red pair launched concurrently), its own guard set
(`Ran 197 in 138.414s`, `OK`) and its own boundary and mutation probes. The ITSO ran one
full discover (`Ran 2001 in 176.505s`, `OK (skipped=11)`), one guard set (`Ran 197 in
158.037s`, `OK`), ten wire shapes and ten served routes.

**Aggregate census at `7671b43`, ten full discovers across three sessions: eight green,
two red**, both reds at the same item. At `35567bb` the same census was four green of six.
The failure is rarer, not gone.

## 3. The ninth review's four rows

| Row | Status at `7671b43` | Evidence |
| --- | --- | --- |
| `RG-41` — the gate identity does not reproduce | **closed in letter, not in effect** | rows 1–3, 11: the retry and both diagnostic limbs verify and the pre-fix open restores the recorded red; but the tester's 2 of 5 red at this commit, the diagnostic `file_exists=False directory_exists=False … SQLITE_CANTOPEN`, and the release document's "absorbed by a retry" refute the closure (`RG-46`) |
| `RG-42` — the control's recorded reason is false and the mode is deterministic | **closed** | rows 9, 10: the mode is measured at a local pause with `0.40` s of margin, the item is green 13 of 13 including under load, and it reddens at the class constant with the recorded sentence |
| `RG-43` — the plant limb names one cause for two misses | **closed** | row 12: both sentences exist, differ, and the control reddens when they collapse; the tuple assertion keeps both halves. The **recorded line** is not what the shipped assertion emits (`RG-50`) |
| `RG-44` — `RD-185`'s premise has no item | **closed** | row 8: 445 bytes shipped, 30 planted, zero status lines planted, one access line each; the item reddens with the recorded sentence |

`RG-45`'s carrier repairs hold: the register census is 136 / 143 / 12 by script, matching
its own row.

## 4. Findings

### `RG-46` — Medium. `RG-41` is not closed: the retry does not absorb the mechanism, and the release document says it does.

**Measured.** At `7671b43`, ten full discovers across three sessions: eight green, two red.
The tester's red pair ran concurrently in this worktree and named themselves:

```
sqlite3.OperationalError: unable to open database file; 3 attempts on the fixture's store
[path=C:\Users\<user>\AppData\Local\Temp\tmptuhb1555\state\state.sqlite3
 file_exists=False directory_exists=False os.name=nt sqlite_errorname=SQLITE_CANTOPEN]
```

My own concurrent pair (row 3) was green, so the condition is not deterministic — but the
window the retry spans is `3 × 0.05 = 0.10 s`, while the observed condition outlived it.
Two facts follow, and neither is in the carriers:

1. the retry **does not absorb** the event, so the release document's
   "the fixture flake `RG-41` **is absorbed by a retry** rather than explained
   (`RD-194`)" is false at the reviewed commit;
2. the diagnostic reports `file_exists=False directory_exists=False`, which is what
   `Path.is_file()`/`is_dir()` return for **any** `OSError` — so it cannot distinguish
   "the root was removed" from "the root could not be stat-ed" (`RS-209`). That is why the
   mechanism has stayed unnamed for five rounds.

**Why it is a defect and not the standing reservation.** `RD-194` predicated the closure on
two limbs: the retry absorbs the transient, **and** the carriers state a census instead of an
identity. The second limb is met and honest; the first is refuted by measurement, and one
carrier asserts it as fact. A reservation records an absence; it does not license a
document claiming an efficacy no session reproduces — the reasoning the ninth review used
for `RG-41` itself.

**Fix (in scope: `web_fixtures.py` is this run's own `W1`/`W4`/`W5` support module).**
(a) Make `store_diagnostics` stat with `os.stat` in `try/except OSError` and print the
`errno`/`winerror`, so the next occurrence distinguishes absent from unreadable.
(b) Make the fixture's root survive the event instead of hoping a 0.10 s window does: one
module-scoped root, or a re-seed when the store file is not a file, rather than a
class-scoped `TemporaryDirectory` cleaned in `tearDownClass`.
(c) Until (b) is measured green under the concurrent condition, restate the release
document and the note's §4/§19.2 as the census this review measured — "8 green of 10 at
`7671b43`, the two reds at the fixture's store open, absorbed neither by the retry nor by
the diagnostics" — and drop "absorbed".

### `RG-47` — Low. "0 removed line matching `assert` or `skip`" is false at this commit.

The note's §19.2, the register's §5.7 and `RD-198`'s prose each state it. Measured by the
command the same row describes:

```
git diff 35567bb..7671b43 -- tests/ | grep '^-' | grep -vE '^---' | grep -cE 'assert|skip'
→ 2
```

The two are the old plant pair — `assertEqual(planted_status, 0, planted_text[:40])` and
`assertEqual(planted_text, "", "the plant kept an answer the reset discards")` — folded
into one tuple assertion. The **substantive** claim ("no assertion relaxed") holds: the
tuple form requires both halves and the tester measured the plant still separating the
shipped read from the pre-fix one. The count is the ninth review's figure carried forward
unchanged.

**Fix.** Read "**2** removed `assert` lines, folded into one tuple assertion of equal
strength; **0** removed `skip` lines", in the three carriers.

### `RG-48` — Low. The register's §5.7 introduction states a run count its own table contradicts.

The section opens "Three full-discover runs at this code" and its first row reads "five
full discovers at this code, all green" — as do the note's §4, §19.2, the release document
and `RD-194`. Two of the five are themselves a later addition, which is why the intro kept
the earlier count.

**Fix.** State one number in all five places — and, after `RG-46`, state it as this
review's aggregate census rather than as "all green".

### `RG-49` — Low. The two new fixture items are pinned to the constant they exist to protect.

`FixtureStoreOpenTests` compares `len(attempts)` and `len(calls)` against
`fixtures.CONNECT_ATTEMPTS`. With the constant set to `1` — the retry disabled, which is
the pre-fix behaviour plus the diagnostics — **both items stay green** (row 13), measured
here and by the tester. So the two items lock the diagnostic text but not the retry: the
class `RG-06`/`RG-19` returned, in the items whose whole subject is the retry.

**Fix.** Assert the literal (`assertEqual(len(attempts), 3, attempts)`) or add
`self.assertGreaterEqual(fixtures.CONNECT_ATTEMPTS, 2, "the retry is the point of this
fixture")`, and keep the constant check as the second limb.

### `RG-50` — Low. The `RG-43` red-first line five carriers quote cannot be emitted by the shipped assertion.

Note §19.1, note §5.7, `RD-196`, `RS-201` and register §2.30 quote
`AssertionError: 403 != 0 : the plant kept the answer (403) …`. Measured on the shipped
tuple assertion (row 14), `unittest` renders a tuple comparison as a diff and appends the
message **after** it:

```
-  'Forbidden.') : the plant kept the answer (403) and nothing was discarded: … the deadline was never spent
```

`403 != 0 : …` is the pre-rework two-assertion form; a reader checking the carrier against
the code finds a line the code cannot produce. `RD-196`'s red-first figure came from the
item as it stood **before** the tuple rework, which is exactly the state the plan's §10.4
wants recorded — but it is recorded as if it were the shipped shape.

**Fix.** Record the tuple-form line, or assert the halves separately
(`assertEqual(planted_status, 0, self.plant_message(…))`, then
`assertEqual(planted_text, "", …)`), which emits the quoted prefix and keeps the sentence
first.

### Evidence gaps (not returned as defects)

| Gap | Why not a defect |
| --- | --- |
| the "documentation and static-scan predicate modules re-ran green: `Ran 139 tests`, `OK`" figure (note §4, §19.2, register §5.7) | the module set is unnamed; the six documentation and static-scan modules of the guard set sum to **140** today and several other subsets sum to 139, so the row can be neither reproduced nor refuted. Naming the set in the row closes it |
| the live `.acp-orchestrator/` is never opened, no real `AF_UNIX` bind (`RS-72`), no rendered pixel or assistive-technology pass (`RS-04`) | standing limitations, unchanged and recorded |
| the mechanism behind the fixture's store refusal | unnamed after five rounds; `RS-209` records the diagnostic gap that keeps it unnamed |

## 5. Reservations

Opened here (owner and reopen condition in the register, §2.31):

| # | Subject | Source |
| --- | --- | --- |
| `RS-205` | `raise type(last)(…)` rebuilds the exception, so the platform attributes survive only as text; with `CONNECT_ATTEMPTS` at `0` the cause is replaced by `TypeError: NoneType takes no arguments`, measured, with no path and no errno | `itso` `F-1` |
| `RS-206` | the new diagnostic prints an absolute path carrying the OS user name into test failure text, and the repository already pastes that shape into tracked notes three times | `itso` `F-2` |
| `RS-207` | `CVE-2026-133949` (**9.3 Critical**, `pip` 26.2.1 < 26.2.2, installed and in range) and `CVE-2026-145817` (5.7, `setuptools` 84.2.1) have no row in this run's register: 0 occurrences each, measured here, while the earlier cycle's files carry both | `itso` `F-3` |
| `RS-208` | a tracked carrier states the bundled SQLite has "no FTS3/4/5, no R-Tree"; `PRAGMA compile_options` enables both, so the non-reachability argument must rest on "no attacker-controlled SQL text", which `RS-121`/`RS-185` state correctly | `itso` `F-4` |
| `RS-209` | `store_diagnostics` uses `Path.is_file()`/`is_dir()`, which swallow `OSError`: the live occurrence read `file_exists=False directory_exists=False`, so "removed", "unreadable" and "unstatable" are indistinguishable and the mechanism stays unnamed | `tester` `T-5` |
| `RS-210` | the `RG-41` mechanism is unnamed after five rounds; at `7671b43` the aggregate census is 8 green of 10 across three sessions (2 red at one item), and one session's concurrent pair was green while another's was red, so no run count closes it | this record |

Moved by measurement:

- `RS-200` — **reopened**. Its discharge condition ("`connect`/`snapshot` gain the bounded
  retry and the last-failure diagnostics") is met, but the finding it stands for
  reproduced at 2 of 5 in one session at this commit; the subject passes to `RS-210`.
- `RS-201` — **closed**: `plant_message` branches on the observation, verified here and by
  the tester; the tuple assertion keeps both halves.
- `RS-193` — **closed**: both limbs named, the pause printed in the sentence, and the
  early-tail boundary measured at `0.40` s of margin.
- `RS-197` (CISA KEV unreachable, **fifth** round) and `RS-198` (OSV by identifier and the
  GHSA per-advisory page now usable; the listing API and the PSF page still refuse) stand.
- `RS-14` — release verdict **`WITHHELD`**, re-issued at the unchanged authority blob
  `1f721272…5420` / 4572 lines.

## 6. Increments

All eight are green and none is at stake: `W0` 24, `W1` 44 with `PENDING` empty and 23
declared modules on disk, `W2` 30 + 40, `W3` 24, `W4` 29 with the five refusal rows in
clause order, `W5` 74 (`RS-72`'s in-process limit stands), `W6` **55** with header totality
and one answer per request, `W7` the three documentation predicates of the guard set.
Coverage stays 55 behavioural + 5 refusal-rendered + 3 deferred of 63 (`RS-88`); no clause
moves bucket. Increments still to come are not findings, and none is outstanding.

## 7. What this review does not claim

Four full-discover runs and one guard-set run of its own (two of the four a concurrent pair
in this worktree, which is not plan §10.1's literal single command); the probes run
in-process against synthetic roots in the system temp directory. No browser, rendered
pixel, contrast measurement, focus traversal or assistive-technology pass (`BLK-WEB-RENDER`,
`RS-04`); no real `AF_UNIX` bind (`RS-72`), so the three mutating rows answer `503` live;
no `0600`/`0700` evidence (`RS-02`); no container (`RS-01`); no live Ollama reachability
(`RS-86`); no security clearance — the release verdict stays `WITHHELD` (`RS-14`); no
CPython 3.11.16 portability re-run (the ninth review's figures stand, the gate is defined
on the project driver). The live `.acp-orchestrator/` was never opened; only `127.0.0.1`
was contacted; no Oracle connection, no credential, no `docker`.

## 8. Contributions for the task-note owner

Markdown for the `documentalist` to fold into
[`../tasks/orchestrator-gui-v2.4.0.md`](../tasks/orchestrator-gui-v2.4.0.md) once the
implement step closes `RG-46`…`RG-50`. The figures are this review's and the two
independent sessions'.

**Verification, tenth review (commit `7671b43`).**

| Check | Result |
| --- | --- |
| full discover, project driver | `Ran 2001 tests`, `OK (skipped=11)`, exit 0 — 178.156 s, 207.214 s, and a concurrent pair at 176.488 s and 179.795 s, all green; floor 1860 met on every run |
| the same, the other sessions | tester `Ran 2001` ×5: **three green, two red** (253.605 s and 255.079 s, both `FAILED (errors=1, skipped=11)`, both at `test_each_mutating_route_answers_503_with_one_line_and_no_change` → `fixtures.snapshot` → `connect`); ITSO `176.505 s`, `OK (skipped=11)`. **Aggregate 8 green of 10, 2 red at one item** (`RG-46`) |
| twelve-module guard set | `Ran 197 tests`, `OK`, no skip line, exit 0 (159.101 s here, 138.414 s tester, 158.037 s ITSO) |
| the eight verification modules | 24 / 44 / 30 / 40 / 24 / 29 / 74 / **55** = **320** (`RD-198`'s figures hold) |
| the round's items | **4** added `def test_`, **0** removed; **2** removed `assert` lines folded into one tuple assertion; **0** removed `skip` lines (`RG-47` corrects the carriers' "0") |
| skip census | 11 = 6 PTY + 4 Windows-mode + 1 Windows-denial, all inside `test_achat_*`; no skip decorator added |
| register census | 136 `RD-` rows (`RD-62`–`RD-198`, `RD-92` absent) and 143 `RS-` rows (133 series + 10 carried), 12 `DBA-OG-`, by script — `RG-45`'s repair holds |
| `RG-41`, both limbs | transient absorbed (3 attempts, store opens, `runs == 1`); persistent refuses after 3 attempts in 0.10 s with path, `file_exists`, `directory_exists`, `os.name` and `sqlite_errorname`; a non-`sqlite3` exception is neither retried nor swallowed |
| `RG-41`, the red | at `7671b43`: `unable to open database file; 3 attempts on the fixture's store [path=… file_exists=False directory_exists=False os.name=nt sqlite_errorname=SQLITE_CANTOPEN]` — the diagnostic limb works, the retry does not absorb (`RG-46`, `RS-209`) |
| `RG-41`, the items | vacuous against the constant: `CONNECT_ATTEMPTS = 1` leaves both green (`RG-49`); the pre-fix open reddens both with the recorded lines |
| `RG-42` | `200` at 0.30–1.00 s, `400` from 1.05 s, `0` from 1.80 s (3 repeats each); the shipped item green 13 of 13 including under load; red at the class constant with the recorded sentence |
| `RG-43` | both plant sentences differ and name their own cause; the control reddens under a one-sentence helper and on a stripped call site; the tuple assertion keeps both halves; the **quoted** red-first line is not the shipped assertion's output (`RG-50`) |
| `RG-44` | 445 bytes, one `HTTP/1.0 400`, five headers, no `Server:`, one access line `- - 400`; planted: 30 bytes, zero status lines, one access line |
| scope and blobs | no merge (0), no tag (0), no `spec/` or `old_spec/` write in the run's commits; working spec `efceb487…c49ea`/626 and authority `1f721272…5420`/4572 unchanged, no re-pin owed; `PENDING` empty, 23 declared modules on disk |
| security rows | no control weakened: the retry has no product caller (`web_fixtures` absent from `orchestration/`, `acpgen/`, `achat/`), the product tree is byte-identical to `35567bb`, the diagnostic is unreachable from 10 served routes and from the access line, one masked `send_error` path, five headers and one answer on 10 wire shapes, token spent once, planted key absent, 0 external references on the served assets |
| advisories | NVD, OSV (by identifier), GHSA per-advisory HTML, EPSS, sqlite.org, Oracle and the CPython CNA read; `CVE-2026-119170` (8.2, FIPS off) not exploitable; 13 SQLite identifiers in range and unreachable; `CVE-2026-133949` (**9.3 Critical**, pip 26.2.1) and `CVE-2026-145817` in range with **no row in this run's register** (`RS-207`); **CISA KEV refused (5th round)**, PSF list page refused — `RS-197` stands; release verdict **`WITHHELD`** (`RS-14`) |
