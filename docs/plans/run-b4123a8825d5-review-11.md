# Review of run b4123a8825d5 — eleventh round

Step `review`, phase `dev`. Reviewed commit **`96597d6`** on
`task/orchestrator-gui-v2.4.0`, the implement step that closed the five defects of the tenth
review. Worktree clean (`git status --porcelain` empty) before and after every measurement; every
figure below was measured on the project driver (CPython 3.14.10, `sqlite3` 3.50.4,
`os.name == "nt"`, `/mnt/c/DEV/AcpGenerator/.venv/Scripts/python.exe`). Scratch:
`build/review11/`, `build/review11-tester/`, `build/review11-itso/` and `/tmp/review11-*` (all
untracked).

Plan of record: [`run-b4123a8825d5-plan.md`](run-b4123a8825d5-plan.md), revision 2. Tenth review:
[`run-b4123a8825d5-review-10.md`](run-b4123a8825d5-review-10.md) (`fail` at `7671b43`). Register:
[`../tasks/run-b4123a8825d5-decisions.md`](../tasks/run-b4123a8825d5-decisions.md). Request:
[`spec/orchestrator_gui.md`](../../spec/orchestrator_gui.md).

## 1. Verdicts

| Role | Verdict | Basis |
| --- | --- | --- |
| `tester` (independent session) | **fail-with-findings** | `RG-47`, `RG-49`, `RG-50` and the evidence row closed on its own plants; `RG-46` **open** — its five runs gave **three green, two red**, both reds in a concurrent pair, the root directory absent at the last attempt; guard set `Ran 197`, the named seven `Ran 146`, eight modules **320**; four Low rows (`RG-52`…`RG-55`); increments `W0`–`W6` Pass, `W7` Partial |
| `itso` (independent session) | **pass-with-findings**; release verdict **`WITHHELD`** (`RS-14`, re-issued at the unchanged authority blob) | no control weakened, no product code touched, the new diagnostic unreachable from every served surface; one **High** (`CVE-2026-133949` 9.3 Critical pinned by `requirements.lock`), two **Medium** (the unpinned build closure; the fixture root's lifecycle), two **Low**, two evidence gaps |
| Project Lead (this record) | **fail** | five defects returned (`RG-51` Medium, `RG-52`…`RG-55` Low), every one fixable by the implement step; five reservations opened (`RS-212`…`RS-216`). No increment is at stake: `W0`–`W6` pass and `W7`'s carrier text is the defect |

**What changed since the tenth review.** Four of the five rows are closed on measurement, and the
fifth is delivered in letter but refuted in effect:

- `RG-47` — the carriers now read "**2** removed `assert` lines, folded into one tuple assertion of
  equal strength; **0** removed `skip` lines" for the `35567bb..7671b43` diff, which the carrier's
  own command reproduces, and "**3** removed `assert` lines … `0` matching `skip`" for this round's
  diff, which reproduces too.
- `RG-48` — one number replaces the contradictory pair in §5.7: its intro and its first row both
  state the aggregate census at `7671b43`, eight green of ten. A **new** arithmetic defect is
  returned in its place (`RG-53`).
- `RG-49` — both fixture items assert the literal `3` first and keep the constant as the second
  limb, and a third item records the pauses the shipped loop takes. With `CONNECT_ATTEMPTS = 1`
  the two redden with `1 != 3 : …` in all three sessions (this one measured `ran=5 failures=3`).
- `RG-50` — the refused-route item asserts its two halves separately, so the shipped first line is
  again `AssertionError: 403 != 0 : the plant kept the answer (403) …`, measured here at a 0.9 s
  pause.
- The evidence row — `Ran 139 tests` is replaced by a named seven-module set that reproduces:
  `Ran 146 tests`, `OK` (2.541 s here, 2.459 s tester, 2.699 s ITSO).
- `RG-46` — the three limbs are shipped and verify, and the event they address **still reproduces at
  `96597d6`**: thirteen full discovers across three sessions gave **ten green and three red**, every
  red at the fixture's store open, the new diagnostic naming the seeded **root directory** absent
  (`file_stat=unstatable:FileNotFoundError:2:3 directory_stat=unstatable:FileNotFoundError:2`).
  `RG-51`.

Phase `dev`, so nothing here stops the step (`agents/team_lead.md` rule 10); no question goes to the
operator. A defect the implement step can fix still fails the review, and `RG-51`…`RG-55` can.

## 2. What was executed

This session ran four full discovers, `test_web_server` once, the twelve-module guard set, the named
seven, the eight-module loader count, the register census, five probes and one controlled root
watch.

| # | Command or fixture | Observed |
| --- | --- | --- |
| 1 | full discover, run 1 (a **concurrent pair** launched in this worktree) | `Ran 2004 tests in 193.913s`, `OK (skipped=11)`, exit 0 |
| 2 | full discover, run 2 (the pair's other half) | `Ran 2004 tests in 196.639s`, `OK (skipped=11)`, exit 0 |
| 3 | full discover, run 3, sequential | `Ran 2004 tests in 190.495s`, `OK (skipped=11)`, exit 0 |
| 4 | full discover, run 4, sequential | `Ran 2004 tests in 179.676s`, **`FAILED (errors=1, skipped=11)`** — the fixture's store open, root absent (`RG-51`) |
| 5 | full discovers, runs 5 and 6 (a second concurrent pair) | `Ran 2004 tests in 188.441s` and `188.196s`, both `OK (skipped=11)`, exit 0 |
| 6 | twelve-module guard set of plan §10.1.1, one run | `Ran 197 tests in 97.899s`, `OK`, no skip line, exit 0 |
| 7 | the named seven documentation/static-scan modules | `Ran 146 tests in 2.541s`, `OK`, exit 0 |
| 8 | eight verification modules, `countTestCases()` | 24 / 44 / 30 / 40 / 24 / 29 / 74 / **55** = **320**; whole discover 2004 |
| 9 | register census by row script | **144** `RD-` rows (`RD-62`–`RD-206`, `RD-92` absent), **150** distinct `RS-` rows (140 in this run's series to `RS-211`, 10 carried), 12 `DBA-OG-` — the carrier's §0 and §5.9 rows hold |
| 10 | `git diff 7671b43..96597d6 -- tests/` | **3** added `def test_`, **0** removed; **3** removed lines matching `assert`, **0** matching `skip`; `2001 + 3 = 2004` |
| 11 | `build/review11/probe_rg49.py`, `fixtures.CONNECT_ATTEMPTS = 1` | `ran=5 failures=3`: `AssertionError: 1 != 3 : [(WindowsPath('…\\state\\state.sqlite3'),)]`, `AssertionError: 1 != 3 : unable to open database file; 1 attempts …`, `AssertionError: 0 != 2 : []` |
| 12 | `build/review11/probe_rg50.py`, the plant keeping its answer | `AssertionError: 403 != 0 : the plant kept the answer (403) and nothing was discarded: … the deadline was never spent; body 'HTTP/1.0 403 Forbidden\r\nDate: Tue, 08 De'` |
| 13 | `build/review11/probe_root_redfirst.py`, the pre-fix cleanup planted back into `test_web_server.RunningServer.close` | `AssertionError: False is not true : C:\Users\<user>\AppData\Local\Temp\console-fixture-…\state\state.sqlite3` — the recorded line |
| 14 | `build/review11/probe_diag_redfirst.py`, the pre-fix `is_file()`/`is_dir()` sentence planted back | `AssertionError: 'file_stat=unstatable:FileNotFoundError' not found in "… file_exists=False directory_exists=False os.name=nt]"` — the recorded line |
| 15 | `build/review11/probe_window_redfirst.py`, `CONNECT_PAUSES = (0.05, 0.05)` | `AssertionError: 0.1 not greater than 0.1 : the window the retry spans: [0.05, 0.05]` — the recorded line |
| 16 | `build/review11/probe_rg46.py`, the shipped diagnostics on planted subjects | absent file / present directory: `file_stat=unstatable:FileNotFoundError:2 directory_stat=directory`; absent file and directory: `…:2:3` / `…:2`; a store `chmod 0o000`-ed on this driver still **stats as a file** (`file_stat=file`), because `chmod` does not deny `stat` on `nt` |
| 17 | the same, the surviving root | `store.is_file()` → `True` after `close()`, and `snapshot(root)["runs"]` → `1` |
| 18 | `build/review11/probe_rg46.py`, the shipped failure sentence | `unable to open database file; 3 attempts on the fixture's store over 1.05 s [path=… file_exists=False directory_exists=False os.name=nt file_stat=unstatable:FileNotFoundError:2:3 directory_stat=unstatable:FileNotFoundError:2:3]` |
| 19 | fixture-root census in the OS temp directory | **100** `console-fixture-*` roots / **121** files / **8 590 642** bytes present; one `test_web_server` run created **18** roots and deleted **0** |
| 20 | three `review11-marker-*` roots of my own, polled for two minutes | **3 of 3 survived**; the population of `console-fixture-*` rose from 65 to 80 in the same window |
| 21 | scope and blobs | `git rev-list --merges main..HEAD` → **0**; `git tag --points-at HEAD` → **0**; `git diff --name-only 98cee4a..HEAD -- spec old_spec` → empty; working spec `efceb487…c49ea`/626, authority `1f721272…5420`/4572, both unchanged; `orchestration/`, `acpgen/`, `achat/` byte-identical to `7671b43` |
| 22 | secret scan over the reviewed diff | key shapes `sk-…`, `ghp_`, `AKIA`, `xox`, private-key blocks, `password=`, `token=` → **0**; the OS account name → **0** |

The tester ran five full discovers (three green, two red), the guard set (`Ran 197 in 92.534s`), the
named seven (`Ran 146 in 2.459s`), two concurrent whole-module `test_web_security` runs (both green,
`23.686 s` / `23.550 s`), its own plants for all five rows, a window-threshold probe, a page and
route census, and a root watch. The ITSO ran two full discovers (both green, `191.652 s` /
`192.272 s`), the guard set (`Ran 197 in 99.544s`), the named seven (`Ran 146 in 2.699s`), ten probe
limbs and the §1 vulnerability consultation.

**Aggregate census at `96597d6`, thirteen full discovers across three sessions: ten green, three
red.** Every red is at `test_web_security.MutatingRouteTests.test_each_mutating_route_answers_503_with_one_line_and_no_change`
→ `fixtures.snapshot` → `connect`, every one with the seeded root directory **absent** at the last
attempt. At `7671b43` the same census was eight green of ten: the rate is lower and the event is not
gone.

## 3. The tenth review's five rows and the evidence row

| Row | Status at `96597d6` | Evidence |
| --- | --- | --- |
| `RG-46` — the retry does not absorb the mechanism and one carrier said it did | **open** — delivered in letter, refuted in effect | rows 1–5 and the two other sessions' reds: three red of thirteen, root absent, `directory_stat=unstatable:FileNotFoundError:2`; `RG-51` |
| `RG-47` — "0 removed `assert`" was false | **closed** | rows 10 and the tester's rows 23–25: `2` for the previous diff, `3`/`0` for this one |
| `RG-48` — the section's run count contradicted its own table | **closed for three-versus-five** | §5.7's intro and row both state eight green of ten; the new five-versus-six arithmetic is `RG-53` |
| `RG-49` — the two fixture items were vacuous against the constant | **closed** | rows 11 and the tester's rows 18–19: green shipped, three of five red at the disabled constant |
| `RG-50` — the quoted `403 != 0` line could not be emitted | **closed** | row 12 and the tester's row 20: the shipped item's own first line |
| evidence row — `Ran 139 tests` named no module set | **closed** | row 7: the named seven read `Ran 146 tests`, `OK`, in all three sessions |

## 4. Findings

### `RG-51` — Medium. `RG-46` is not closed: the fixture's store refusal reproduces at `96597d6`, and the diagnostic now names the seeded root absent.

**Measured.** Thirteen full discovers at `96597d6` across three independent sessions: **ten green,
three red**. This session's red is run 4 of its own sequence:

```
Ran 2004 tests in 179.676s
FAILED (errors=1, skipped=11)
sqlite3.OperationalError: unable to open database file; 3 attempts on the fixture's store over 1.05 s
  [path=C:\Users\<user>\AppData\Local\Temp\console-fixture-eg_tclp8\state\state.sqlite3
   file_exists=False directory_exists=False os.name=nt
   file_stat=unstatable:FileNotFoundError:2:3 directory_stat=unstatable:FileNotFoundError:2:3
   sqlite_errorname=SQLITE_CANTOPEN]
```

The tester's two reds carry the same sentence on two further roots
(`console-fixture-81ol0jcv`, `console-fixture-ndo4tm5i`), at the same item, with the full traceback
(`test_web_security.py:683` → `snapshot` → `web_fixtures.py:324`). **All three roots are gone from
disk now**, and `errno` `2:3` / `2` is the fixture's own encoding of "a path component does not
exist", which this review reproduced deliberately on an absent root (row 18).

**Why it is a defect and not the standing reservation.** The tenth review's `RG-46` predicated the
closure on three limbs: the diagnostics must name the cause, the root must survive the fixture's own
teardown, and the window must outlast the event *under the concurrent condition*. All three are
delivered and verify (rows 13–15, 17–18). What the closure additionally required, in `RG-46`'s own
words, was that (b) be "measured green under the concurrent condition" — and the concurrent
condition is where the reds are: two of this session's six runs (a pair and a sequential pair) and
two of the tester's five (a pair). The widened window does not outlast it, the surviving root does
not survive it, and the carriers' census asserts the opposite.

**Substance of the finding, in three parts.**

1. **The event is not absorbed and not eliminated.** `RS-211` already says the window is a bound;
   the bound is measured to be insufficient at this commit, not merely unproven.
2. **The deleter is outside the fixture and unattributed.** Nothing in the repository removes a
   `console-fixture-*` root (measured: one `test_web_server` run creates 18 and deletes 0), the
   fixture's own cleanup is gone, and three sessions watched whole populations vanish
   (`console-fixture-*` 38 → 0, the `achat-*` population 60 → 0), while roots created and watched
   by hand survived (`3 of 3` here, `9 of 9 over 100 s` in the tester's session). `RS-212`.
3. **The carriers state a census this commit refutes.** The note's §20.2, the register's §5.9 and
   the release document's gate row state "five full discovers at this code, five green". This
   commit's aggregate across three sessions is ten of thirteen. A carrier may not close `RG-46` on
   one session's green runs at the commit where two other sessions read red — the reasoning the
   tenth review used against `RG-41`.

**Fix (in scope: `web_fixtures.py` and `test_web_server.py` are this run's own support modules, and
the carriers are this run's own text).** (a) Move the fixture's root where the process owns it — an
untracked tree under `build/`, or a single module-scoped root created once per module and never
deleted mid-session — and bound the population; or (b) re-seed the store when it is not a file, the
tenth review's second option, which `RD-202` rejected on byte-identity grounds: a re-seed that fires
only when the root is **absent** cannot collide with a byte-identity comparison, because there is no
earlier state left to compare. Then (c) restate §20.2, §5.9 and the release gate row as the census
this review measured — "ten green of thirteen at `96597d6` across three sessions, the reds at the
fixture's store open with the root absent" — and do not call the event absorbed, named or
eliminated.

### `RG-52` — Low. `RD-194` still says the retry "absorbs the transient", which this round was told to drop.

`RG-46`(d) required the word to go and `RD-202`/`RS-210` claim it went ("the carriers state the
census and **drop "absorbed"**", "no carrier says it was absorbed"). Measured in the register's own
answered-question column of `RD-194`:

```
grep -n "absorbs the transient" docs/tasks/run-b4123a8825d5-decisions.md
→ 339: … answered both ways: the retry absorbs the transient **and** the carriers state the census,
   so neither limb of the question is answered by silence
```

The sentence asserts, at a window measured insufficient in three sessions (`RG-51`), exactly the
efficacy `RS-211` denies and `RG-52`'s own round was told to remove. `RD-198`'s amendment reached
`RD-194`'s counted claim but not this column.

**Fix.** Read "the retry bounds the transient and the carriers state the census; a red inside the
bound names its own cause" in that column, and add the `RD-194` line to `RD-202`'s list of places
the word was dropped.

### `RG-53` — Low. The run count is five where the same rows print six timings — `RG-48`'s class, in the rows that closed it.

| Place | Stated | Timings in the same row |
| --- | --- | --- |
| note §20.2 | "**five** full discovers at this code, five green" | **6** (five, then "one more run at the committed tree … 173.312 s") |
| register §5.9 | "**five runs, five green**" | **6** (the same six) |
| release gate row | "in **five full discovers at this code** (…, and one more at the committed tree at 173.3 s)" | **6** |
| note §4, release Status | "**five** full discovers at this code" | 5 |

Two rows print six timings under the word five, and two print five for the same set. Either the
committed-tree run is a sixth run of this code — then the word is six in all four places — or it is
not a run of this code, then it does not belong in these rows at all. The figures themselves are the
implement step's own and are not challenged here.

**Fix.** One number in all four places, with the same list under it, and after `RG-51` the number is
the aggregate census anyway.

### `RG-54` — Low. The new window item is satisfied by a 0.101 s window.

`test_the_window_is_wider_than_the_condition_it_absorbs` asserts `len(pauses) == 2` and
`sum(pauses) > 0.1`. Measured by the tester:

```
CONNECT_PAUSES=(0.05, 0.06)  sum=0.110 s -> OK
CONNECT_PAUSES=(0.05, 0.051) sum=0.101 s -> OK
CONNECT_PAUSES=(0.05, 1.0)   sum=1.050 s -> OK
```

So the item rules out a 0.10 s window and nothing else: an edit that cuts the shipped 1.05 s by
ninety percent stays green. Its docstring is honest about what it measures, but it is the only item
on the window, and it is the `RG-06`/`RG-19` class in a milder form — the item whose subject is the
widened window cannot redden on a 90 % reduction of it.

**Fix.** Keep the measurement of the shipped loop and pin a literal floor —
`assertGreaterEqual(sum(pauses), 1.0, f"the window the retry spans: {pauses}")` — rather than
comparing against `sum(CONNECT_PAUSES)`, which would restore the vacuity `RG-49` removed.

### `RG-55` — Low. Every full discover leaves ~236 roots and ~22 MB in the OS temp directory, with no retention rule and no cleanup.

Measured by the tester around one full discover: **0 → 236 roots, 0 → 304 files, 0 → 22 301 436
bytes**, unchanged sixty seconds later; this session measured **100 roots / 121 files / 8 590 642
bytes** present at another moment and **+18 roots for a single 38-item module**. Before this round
both `RunningServer`s deleted their root in `close()`; now neither does, and no sweeper of the
suite's own replaces them — the population is bounded only by whatever removes it from outside
(`RG-51`, `RS-212`).

**Fix.** One retention rule for `console-fixture-*`: a module-scoped root per module with a
`tearDownModule` sweep of the unambiguous roots it created, or an `atexit` sweep of the roots the
process created itself — which cleans up without deleting anything a concurrent fixture still reads
— and the rule recorded in the note.

### Evidence gaps (not returned as defects)

| Gap | Why not a defect |
| --- | --- |
| the deleter of a live fixture root is unattributed: no audit trail exists on this host, an OS reaper and a concurrent session's cleanup both fit, and the roots a session creates and watches survive | the finding stands on the symptom the diagnostic now names; the attribution is `RS-212`/`RS-216` |
| the three reds were measured while a second suite ran in the same worktree (this session's and the tester's pairs) | the tenth review's `RG-46` fixed the *concurrent* condition as the one the fix had to be green under, and it is not; a red with a single suite in flight would sharpen `RS-216`, not change `RG-51` |
| the "unreadable" subject of `RS-209`'s discharge: a `chmod 0o000` store on this driver still stats as a file | `stat` refusing for permission is reachable through a lock or an ACL, and the tester measured the branch with a simulated `PermissionError` (`PermissionError:13`, `:13:32`); the claim is platform-conditional, the observed occurrence was "absent" |
| no browser, rendered pixel, contrast, focus traversal or AT pass (`BLK-WEB-RENDER`, `RS-04`); no real `AF_UNIX` bind (`RS-72`); no `0600`/`0700` evidence (`RS-02`); no container (`RS-01`); no live Ollama (`RS-86`) | standing limitations, unchanged |
| clause coverage is not re-derived | reported as the carriers state it, 55 behavioural + 5 refusal-rendered + 3 deferred of 63 (`RS-88`) |

## 5. Reservations

Opened here (owner and reopen condition in the register, §2.33):

| # | Subject | Source |
| --- | --- | --- |
| `RS-212` | the fixture root's lifecycle belongs to an actor outside the process: three sessions measured live `%TEMP%` roots vanishing (`console-fixture-*` 38 → 0, `achat-*` 60 → 0) while roots created by hand survived (`3 of 3`, `9 of 9 over 100 s`), and `RG-46`'s chosen remedy leaves every root in the directory that reaper owns | `itso` `F-7` + `tester` `T-7` |
| `RS-213` | `CVE-2026-133949` (**9.3 Critical**, `pip` 26.2.1 < 26.2.2) is pinned by `requirements.lock`, not merely installed, and the repository's documented NVD-CPE consultation cannot see it: NVD carries it `Awaiting Analysis`, with no `configurations` block and no CPE | `itso` `F-5` |
| `RS-214` | `CVE-2026-145817` (5.7, `setuptools ≤ 84.2.1`, no fixed release) is resolved into an affected version from an unpinned `>=84.1.0` build floor — the declared-versus-resolved drift §2 of the role forbids | `itso` `F-6` |
| `RS-215` | carrier arithmetic: the count-versus-timings disagreement and a summary that reads "removed from the file" where the change is per class | `itso` `F-9`/`F-10` — **discharged by returning `RG-53` as a defect** |
| `RS-216` | the three reds were measured with a second suite in flight and the populations are sized for one host: neither the "needs a neighbour" question nor the ~236 roots / 22 MB figure is settled | `tester` `T-8`/`T-9` |

Moved by measurement:

- `RS-209` — **discharged**: the shipped diagnostics separate absent (`FileNotFoundError:2` /
  `:2:3`), present (`file_stat=file`), parent-is-a-file (`directory_stat=file`) and refused
  (`PermissionError:13`), reproduced by this review and the tester.
- `RS-210` — **reopened**: its amended discharge rested on "a fixture root that survives the event";
  the root does not survive the event, which now has a name (`RG-51`).
- `RS-211` — its reopen condition ("a red run at the item carrying the new `file_stat`/
  `directory_stat` facts") is **met**; the row stands, now with three occurrences.
- `RS-205`…`RS-208` — stand, re-measured: `CONNECT_ATTEMPTS = 0` yields
  `TypeError: NoneType takes no arguments`; the diagnostic still prints an absolute path carrying
  the OS account name (three live occurrences in two pre-existing tracked files); the advisory rows
  are now visible in the register but the Critical is undisposed; `PRAGMA compile_options` still
  enables FTS3/4/5 and R-Tree at `3.50.4`.
- `RS-197` (CISA KEV and the PSF list page refused, **sixth** round, both the HTML catalogue and the
  JSON feed) and `RS-198` (`api.github.com/advisories` refused; per-advisory HTML and OSV by
  identifier usable) stand.
- `RS-14` — release verdict **`WITHHELD`**, re-issued at the unchanged authority blob
  `1f721272…5420` / 4572 lines.

## 6. Increments

`W0` route seam **Pass** (24), `W1` read API **Pass** (44, `PENDING` empty, 23 modules on disk),
`W2` pages **Pass at source level** (30 + 40), `W3` profiles **Pass** (24, `POST` → `405` with
`Allow: HEAD, GET`), `W4` providers **Pass** (29, the five refusal rows in clause order),
`W5` write service **Pass in-process** (74, `RS-72`'s limit stands), `W6` connector and the three
mutating rows **Pass in-process** (55, the fixture's red noted in `RG-51`), `W7` carriers
**Partial** (`RG-52`, `RG-53` open). Coverage stays 55 behavioural + 5 refusal-rendered + 3 deferred
of 63 (`RS-88`); no clause moves bucket. Increments still to come are not findings, and none is
outstanding.

## 7. What this review does not claim

Six full discovers (five green, one red, two of them a concurrent pair), one guard-set run, one
module run and twenty-two probe rows of its own; the aggregate census adds the two independent
sessions' seven. The probes run in-process against synthetic roots in the system temp directory. No
browser, rendered pixel, contrast measurement, focus traversal or assistive-technology pass
(`BLK-WEB-RENDER`, `RS-04`); no real `AF_UNIX` bind (`RS-72`); no `0600`/`0700` evidence (`RS-02`);
no container (`RS-01`); no live Ollama reachability (`RS-86`); no security clearance — the release
verdict stays `WITHHELD` (`RS-14`); no CPython 3.11.16 re-run. The live `.acp-orchestrator/` was
never opened; only `127.0.0.1` was contacted; no Oracle connection, no credential, no `docker`. The
deleter of the fixture roots is **not** attributed.

## 8. Contributions for the task-note owner

Markdown for the `documentalist` to fold into
[`../tasks/orchestrator-gui-v2.4.0.md`](../tasks/orchestrator-gui-v2.4.0.md) once the implement step
closes `RG-51`…`RG-55`. The figures are this review's and the two independent sessions'.

**Verification, eleventh review (commit `96597d6`).**

| Check | Result |
| --- | --- |
| full discover, project driver | **thirteen runs across three sessions: ten green, three red.** This session's six: `Ran 2004 tests` in 193.913 s, 196.639 s, 190.495 s, **179.676 s (`FAILED (errors=1, skipped=11)`)**, 188.441 s, 188.196 s; the tester's five: 191.070, 189.399, **193.466**, **188.729**, 181.200 s; the ITSO's two: 191.652 s, 192.272 s. Floor 1860 met on every run, 11 skips each (`RG-51`) |
| the reds | all three at `test_web_security.MutatingRouteTests.test_each_mutating_route_answers_503_with_one_line_and_no_change` → `fixtures.snapshot` → `connect`, every one with the seeded **root directory absent**: `file_stat=unstatable:FileNotFoundError:2:3 directory_stat=unstatable:FileNotFoundError:2` — the diagnostics limb works, the event is neither absorbed nor eliminated (`RG-51`) |
| twelve-module guard set | `Ran 197 tests`, `OK`, no skip line, exit 0 — 97.899 s here, 92.534 s tester, 99.544 s ITSO |
| the named seven documentation/static-scan modules | `Ran 146 tests`, `OK` (2.541 s, 2.459 s, 2.699 s) — replaces the `Ran 139` row that named no set |
| the eight verification modules | 24 / 44 / 30 / 40 / 24 / 29 / 74 / **55** = **320**; whole discover 2004; `test_web_server` 38 |
| `RG-46`'s three limbs, on this review's own plants | surviving root: green shipped, red with the pre-fix cleanup planted (`False is not true : …\state\state.sqlite3`); diagnostics: green shipped, red with the pre-fix `is_file()`/`is_dir()` form; window: `(0.05, 1.0)` = 1.05 s measured from the loop, red at `(0.05, 0.05)` (`0.1 not greater than 0.1`) |
| `RG-47` / `RG-48` | `35567bb..7671b43` still removes **2** `assert` lines and **0** `skip`; this round removes **3** and **0**; §5.7's intro and row agree on eight green of ten |
| `RG-49` / `RG-50` | `CONNECT_ATTEMPTS = 1` reddens `ran=5 failures=3` with `1 != 3 : …`; the refused-route item emits `AssertionError: 403 != 0 : the plant kept the answer (403) …` at a 0.9 s pause |
| register census | **144** `RD-` rows (`RD-62`–`RD-206`, `RD-92` absent), **150** distinct `RS-` rows, 12 `DBA-OG-`, by row script in three sessions |
| scope and blobs | no merge (0), no tag (0), no `spec/` or `old_spec/` write in the run's commits; working spec `efceb487…c49ea`/626 and authority `1f721272…5420`/4572 unchanged, no re-pin owed; `orchestration/`, `acpgen/`, `achat/` byte-identical to `7671b43`; `PENDING` empty, 23 declared modules on disk |
| security rows | no control weakened: no product code touched, the new diagnostic unreachable from every served route and from the access line, the retry has no product caller, no secret in the diff, `RS-209` discharged; **one High** (`CVE-2026-133949` 9.3, `pip==26.2.1` **pinned**) and **one Medium** (`CVE-2026-145817`, unpinned build floor) with **CISA KEV refused for the sixth round** — release verdict **`WITHHELD`** (`RS-14`) |
| fixture roots on disk | one full discover takes `%TEMP%\console-fixture-*` from 0 to **236 roots / 304 files / 22 301 436 bytes** and leaves them; a module run adds 18 and deletes 0; whole populations were seen vanishing (`console-fixture-*` 38 → 0, `achat-*` 60 → 0) while hand-made roots survived (`RG-55`, `RS-212`) |
| increments | `W0`–`W6` **Pass**, `W7` **Partial** (`RG-52`, `RG-53`); coverage unchanged at 55 + 5 + 3 of 63 (`RS-88`) |
