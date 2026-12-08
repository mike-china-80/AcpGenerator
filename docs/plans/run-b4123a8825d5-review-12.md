# Review of run b4123a8825d5 — twelfth round

Step `review`, phase `dev`. Reviewed commit **`9286db3`** on
`task/orchestrator-gui-v2.4.0`, the implement step that closed the eleventh review's five
defects `RG-51`…`RG-55`. Worktree clean (`git status --porcelain` empty) before and after every
measurement; every figure below was measured on the project driver (CPython 3.14.10, `sqlite3`
3.50.4, `os.name == "nt"`, `/mnt/c/DEV/AcpGenerator/.venv/Scripts/python.exe`). Scratch:
`build/review12/`, `build/review12-tester/`, `build/review12-itso/`.

Plan of record: [`run-b4123a8825d5-plan.md`](run-b4123a8825d5-plan.md), revision 2. Eleventh
review: [`run-b4123a8825d5-review-11.md`](run-b4123a8825d5-review-11.md) (`fail` at `96597d6`).
Register: [`../tasks/run-b4123a8825d5-decisions.md`](../tasks/run-b4123a8825d5-decisions.md).
Request: [`spec/orchestrator_gui.md`](../../spec/orchestrator_gui.md).

## 1. Verdicts

| Role | Verdict | Basis |
| --- | --- | --- |
| `tester` (independent session) | **pass-with-findings** | all five rows re-proved on its own plants: four full discovers green in two concurrent pairs (`Ran 2009 tests`, `OK (skipped=11)`), guard set `Ran 197`, the named seven `Ran 146`, eight modules 320, `+5`/`−0` items, `−1` `assert` line and `0` `skip`; the review's own deleter re-simulated green **20/20** reads across four root deletions with the new limb and red without it; two Low defects (`T12-01`, `T12-02`) and four evidence rows (`T12-03`…`T12-07`) |
| `itso` (independent session) | **pass-with-findings**; release verdict **`WITHHELD`** (`RS-14`, re-issued at the unchanged authority blob) | no control weakened: the closing commit touches no product file, `orchestration/`, `acpgen/` and `achat/` are byte-identical to `96597d6`, the only removed assertion is a tightening, seven full discovers green; **six Low defects**, one of which (`IS-12-01`) contradicts a carrier claim; `CVE-2026-133949` 9.3 Critical pinned by the lock stands, CISA KEV refused for the seventh round |
| Project Lead (this record) | **fail** | five defects returned (`RG-56` Low, `RG-57` Low, `RG-58` **Medium**, `RG-59` Low, `RG-60` Low), every one fixable by the implement step; seven reservations opened (`RS-218`…`RS-224`). No increment is at stake: `W0`–`W6` pass and `W7`'s carrier text is what `RG-56`, `RG-57` and `RG-60` return |

**What changed since the eleventh review.** Four of the five rows are closed on measurement and
the fifth is delivered in part:

- `RG-51` — **closed as the review defined it.** The roots left the directory an external actor
  owns, and an absent root is seeded again: the eleventh review's own deleter re-simulated on a
  private tree leaves **20 of 20** `snapshot → connect` reads green across four deletions of the
  root, and reddens on the first read with the review's exact sentence when `_restored` is made a
  no-op. My own four full discovers, two of them a concurrent pair, are green.
- `RG-52` — **closed.** `grep "absorbs the transient"` over the register finds nothing; `RD-194`'s
  answered-question column reads "the retry **bounds** the transient", and `RD-202` names that
  column among the places the word was dropped.
- `RG-53` — **closed in the four places it named, and the class recurs in two places it did not.**
  Note §4, note §21.2, register §5.11, the release gate row and the release Status each print
  **five** with five timings; §20.2's and §5.9's six-timing rows are replaced. But the note's
  `RG-51` and `RG-53` closure rows and one clause of §4 still say **three** (`RG-56`).
- `RG-54` — **closed.** Both windows the eleventh review measured green under `sum(pauses) > 0.1`
  are red against the literal floor: `(0.05, 0.051)` → `AssertionError: 0.101 not greater than or
  equal to 1.0`, `(0.05, 0.06)` → `0.11`, `(0.05, 0.05)` → `0.1`; shipped `1.05` green.
- `RG-55` — **closed for the population, not for the rule's failures.** No `console-fixture-*`
  root reaches `%TEMP%` any more (0 after every suite of this session), a pid-scoped tree and an
  `atexit` sweep exist, and a second session's tree survives a neighbour's exit. The sweep is
  however **conditional and silent**: a store handle still open at interpreter exit makes
  `rmtree` fail, `ignore_errors=True` swallows it, and the whole tree is left. The ITSO measured
  it in 2 of 7 full discovers (7 193 982 B, then 10 208 638 B); I reproduced the mechanism
  directly — same child, swept with the connection closed, **left** with it open — which is
  `RG-58`, against carriers that state "0 entries / 0 bytes" and "it leaves nothing behind".

Phase `dev`, so nothing here stops the step (`agents/team_lead.md` rule 10); no question goes to
the operator. A defect the implement step can fix still fails the review, and these five can.

## 2. What was executed

This session ran four full discovers (two of them a concurrent pair, the fourth with an exit
census), the twelve-module guard set, the named seven, the eight-module loader count, the register
census, eleven plants and three reproduction probes.

| # | Command or fixture | Observed |
| --- | --- | --- |
| 1 | full discover, runs 1 and 2, **launched as a concurrent pair** in this worktree | `Ran 2009 tests in 191.394s` and `192.424s`, `OK (skipped=11)`, exit 0 |
| 2 | full discover, run 3, sequential | `Ran 2009 tests in 179.286s`, `OK (skipped=11)`, exit 0 |
| 3 | full discover, run 4, with a census of `build/tmp/console-fixtures` printed at the exit second | `Ran 2009 tests in 179.104s`, `OK (skipped=11)`, exit 0. The census at the exit second held **one** tree — the one my own open-handle child had left (`RG-58`), 1 root / 1 store / **94 208 B** — and **not** this run's tree, which was swept: the mechanism and the shipped path's success, in one line |
| 4 | twelve-module guard set of plan §10.1.1, one run at `9286db3` **before** this review's carrier edits | `Ran 197 tests in 96.139s`, `OK`, no skip line, exit 0. Two re-runs after the edits were stopped at a ten-minute budget with no output, on a host whose identical command had taken 96 s: recorded as an environment observation, not as a green — no assertion in those modules reads a file this review edited, and the five of them that do were re-run green (row 5) |
| 5 | the named seven documentation/static-scan modules | `Ran 146 tests in 2.795s`, `OK`, exit 0 |
| 6 | eight verification modules, `countTestCases()` | 24 / 44 / 30 / 40 / 24 / 29 / 74 / **55** = **320** |
| 7 | `git diff 96597d6..9286db3 -- tests/` | **+5** `def test_`, **−0**; **−1** line matching `assert` (`assertGreater(… 0.1 …)` → the literal floor); **0** added and **0** removed `skip`; `2004 + 5 = 2009` |
| 8 | `git diff --name-only 96597d6..9286db3` | seven files: the two support modules, four carriers and `docs/plans/run-b4123a8825d5-review-11.md`; `orchestration/`, `acpgen/`, `achat/`, `spec/`, `old_spec/` byte-identical |
| 9 | `build/review12/plants.py`, `plants2.py` — eleven plants on the shipped module objects | every new limb reddens (table in §3) |
| 10 | `build/review12/prefix/` — `FixtureStoreOpenTests` against `96597d6`'s `web_fixtures.py` on a scratch `support` package | `Ran 10`, **failures 0**, **errors 5** — §21.1 records `failures=1, errors=5` (`RG-57`) |
| 11 | `build/review12/tests-copy` with `atexit.register(sweep_process_roots)` neutered | `AssertionError: True is not false : the tree the child created: …\48744-p47spr4x` — the exit item is live |
| 12 | `build/review12/tests-plant` with `sweep_process_roots` planted to sweep the whole `FIXTURE_TREE` | a neighbour tree is **deleted** and the same item stays `OK` (`RS-222`) |
| 13 | `build/review12/exit_probe.py` — one child seeding a root, connection closed vs open at exit | `CLOSED … survived= False`; `OPEN … survived= True` (`RG-58`) |
| 14 | `build/review12/restore_probe.py` — a restorer that raises, and a stale restorer | `PermissionError - [Errno 13] restore refused`, `"file_stat=" in …` → **False** (`RG-59`); a registered restorer fires on every later `connect` (`RS-220`) |
| 15 | fixture populations | `%TEMP%\console-fixture-*` **0**; `build/tmp/console-fixtures` **0 trees** owned by me after my runs, **0 entries** at the end of the ITSO's seven; **6 live trees / 377 roots** seen mid-run with six suites in flight, none of them another session's to delete |
| 16 | register census by row script | **155** distinct `RD-` rows (`RD-62`–`RD-217`), **156** `RS-` rows, **12** `DBA-OG-` — reproduces §5.11 |
| 17 | scope and blobs | no merge (`git rev-list --merges main..HEAD` → 0), no tag, no version branch; authority `1f721272…5420`/4572 and working spec `efceb487…c49ea`/626 unchanged, no `spec/` or `old_spec/` write |
| 18 | secrets | 799 added lines in the closing commit: the only key-shaped literal is the synthetic `PLANTED_KEY`; one **bare OS account name** is added by the eleventh review's own record (`RG-60`) |

## 3. The eleventh review's five rows, re-proved here

| Row | This review | The plant or control behind it |
| --- | --- | --- |
| `RG-51` (Medium) | **closed** | `_restored` → `False`: `sqlite3.OperationalError: unable to open database file; 3 attempts … directory_stat=unstatable:FileNotFoundError:2:3 …`, the review's sentence; shipped, the item reads `runs == 1`. Pre-fix `new_root`: `WindowsPath('C:/Users/…/Temp') != WindowsPath('C:/DEV/…/console-fixtures/45852-…')` — the location item reddens |
| `RG-52` (Low) | **closed** | `grep "absorbs the transient"` over the register → nothing; `RD-194` reads "bounds the transient … a red inside the bound names its own cause" |
| `RG-53` (Low) | **closed where it pointed; `RG-56` where it did not** | five timings under the word five in note §4, note §21.2, register §5.11, release gate row and Status; three places still say three |
| `RG-54` (Low) | **closed** | `(0.05, 0.051)` → `0.101 not greater than or equal to 1.0 : the window the retry spans: [0.05, 0.051]`; `(0.05, 0.06)` → `0.11`; `(0.05, 0.05)` → `0.1`; shipped `(0.05, 1.0)` = `1.05` green; a present root is never re-seeded (unconditional restorer → `+ [] : a present root is not re-seeded`) |
| `RG-55` (Low) | **closed for the population; `RG-58` for the failures** | a tree of the item's own is swept whole and a neighbour tree survives; `new_root` ignoring `tree` reddens the item; `atexit.register` neutered reddens the exit item; the wholesale-sweep plant stays **green** (`RS-222`) |

## 4. Findings returned

### Defects (the implement step can fix each)

**`RG-58` — Medium. The retention rule is conditional and silent: an open store handle at
interpreter exit leaves the whole per-process tree, and every carrier says it left nothing.**

`tests/support/web_fixtures.py:110` is `shutil.rmtree(Path(tree), ignore_errors=True)`. On this
platform `rmtree` cannot remove a database file a live `sqlite3` connection still holds, and
`ignore_errors=True` makes that a silent no-op on the **whole** tree, not on one file. Measured
twice, independently:

```
build/review12/exit_probe.py, one child per variant, same seed
CLOSED rc= 0 tree= 30464-04bhsla8 survived= False
OPEN   rc= 0 tree= 10376-mftrdiwn survived= True
```

The ITSO measured the same condition inside real runs: **2 of 7** full discovers ended with
residue — 2 trees / 76 roots / 110 files / **7 193 982 B** (still there three minutes later) and
2 trees / 110 roots / 142 files / **10 208 638 B**. `gc.collect()` does not help. My fourth full
discover ended with exactly one tree in `build/tmp/console-fixtures` — the one the open-handle
child above had left, 1 root / 1 store / **94 208 B**, still there an hour later — and **not** its
own, which was swept: the same harness produces both outcomes on the same commit. Against that,
five carriers state the opposite without a condition: note §21.2 `docs/tasks/orchestrator-gui-v2.4.0.md:748`
and register §5.11 `docs/tasks/run-b4123a8825d5-decisions.md:1273` ("**0 entries / 0 bytes**"),
`RD-216` (`:393`, "holds **0 entries** at exit"), `CHANGELOG.md:178` ("**it leaves nothing
behind**"), `docs/releases/v2.4.0.md:134-135` ("are swept when the interpreter exits").

**Fix (in scope: this run's own support module and its own carriers).** Close or drop the
handles before the sweep is asked to run, or retry the sweep, or report the survivors instead of
swallowing them; and state the conditional outcome in the four carriers. The item that must see
it is the one the round already has (`test_the_process_tree_is_swept_when_the_interpreter_exits`,
`tests/test_web_server.py:398`), whose child must open a store connection before it exits — as
shipped it creates a bare root and can never redden on this shape (`RS-221`).

**`RG-56` — Low. The note counts the same run set as three and as five.**

| Place | Statement |
| --- | --- |
| `docs/tasks/orchestrator-gui-v2.4.0.md:93` (§4) | "**five** full discovers at this code" with five timings, and in the same row "against **three green of three at this code**" |
| `…:725` (`RG-51` closure) | "the carriers state the census — ten green of thirteen at `96597d6`, **three green of three here**" |
| `…:727` (`RG-53` closure) | "then **three** full discovers at this code — 184.691 s, 187.441 s (a concurrent pair) and 177.003 s" |
| `…:745` (§21.2), register `:1267`, `RD-214` `:391`, release `:47` and `:130` | **five**, with the five timings 184.691 / 187.441 / 177.003 / 177.261 / 173.457 |

This is `RG-53`'s own class one round after it was closed, inside the table that closes it. The
run figures themselves are not challenged; the count is.

**Fix.** One number in the three places that say three, and the same five timings under it, or
the committed-tree run is not a run of this code and leaves the row — the eleventh review's own
two branches. The tester reached the same finding independently (`T12-01`).

**`RG-57` — Low. The red-first row for "the five new items" does not reproduce, and one of the
five cannot redden that way at all.**

Note §21.1 records "against the pre-fix support module: `AttributeError …` — `Ran 10 tests …
FAILED (failures=1, errors=5)`". Measured here on a scratch `support` package carrying
`96597d6`'s `web_fixtures.py`:

```
Ran 10  failures 0  errors 5
ERROR test_a_present_root_is_never_seeded_again
ERROR test_an_absent_root_is_seeded_again_before_the_next_attempt
ERROR test_the_fixture_root_is_created_where_the_process_owns_it
ERROR test_the_root_outlives_the_fixture_that_served_it
ERROR test_the_sweep_removes_the_roots_it_was_given_and_no_neighbour
```

**Four** of the five new items redden, not five: `test_the_process_tree_is_swept_when_the_interpreter_exits`
runs a child that imports whatever module is on disk, so the pre-fix module cannot make it red.
Its own red-first exists and is measured here — `atexit.register` neutered gives `AssertionError:
True is not false : the tree the child created: …\48744-p47spr4x` — and simply is not the
construction the row names. The figure `failures=1` reproduces as `0`.

**Fix.** Correct the count and name the fifth item's plant. The tester reached the same finding
independently (`T12-02`).

**`RG-59` — Low. The restore limb is unguarded: a restorer that raises replaces the named store
refusal with an unnamed exception, and the facts `RS-209` was discharged on are lost.**

`_restored` (`tests/support/web_fixtures.py:145-146`) calls the restorer with no `try`. Measured
with `CONNECT_ATTEMPTS = 1` and a restorer that raises:

```
PermissionError - [Errno 13] restore refused
"file_stat=" in str(error) -> False
```

No path, no `file_stat=`, no `directory_stat=`, no "3 attempts on the fixture's store" — the
diagnostics `RG-46` added and `RS-209` was discharged on become unreachable on the path the new
limb introduced. A dangling junction at the root path escapes the same way (the ITSO measured
`FileExistsError: [WinError 183]`).

**Fix.** Wrap the restore and fall through to the retry, so the last failure is still the one that
is raised with its facts. Same finding as the ITSO's `IS-12-04`.

**`RG-60` — Low. One bare OS account name was added to a tracked carrier by the round that
redacts them everywhere else.**

`docs/plans/run-b4123a8825d5-review-11.md:71` carries `C:\Users\<user>\AppData\Local\Temp\…` while
every carrier this round writes `C:\Users\<user>`. Tracked occurrences of the account-name
prefix (`<user>_`): 4 in 3 files,
one of them new; the other three predate this run and are not this step's to change.

**Fix.** Redact the new occurrence at `:71`. The file is the eleventh review's record, so the
owner is whoever edits the review carriers — `documentalist`, with the `implement` step named as
the reader of this row.

### Evidence gaps, not returned as defects

| Gap | Why not a defect |
| --- | --- |
| The sweep's isolation claim has no delivered control: `sweep_process_roots` planted to sweep the whole `FIXTURE_TREE` deletes a neighbour tree and the suite stays **green** | the property is true of the shipped code (`PROCESS_ROOTS` is per process) and the ITSO's own probes prove it survives junctions, hardlinks and a neighbour tree; what is missing is an item, which is `RS-222` |
| `RESTORERS` is never pruned: a finished fixture's restorer still fires on a later `connect` to the same path, and every fixture object is retained to exit | no delivered item deletes a **registered** root to observe a refusal, so nothing is vacuous today; `RS-220` |
| The exit sweep is `atexit`-only: a killed interpreter keeps its tree, and a stale pid tree is indistinguishable from a live session's by name | `atexit` cannot run on `SIGKILL`; the population it leaves is `build/`-local and `RS-212`'s subject |
| `%TEMP%` population class outside the console fixtures: `tests/support/seed.py`'s `new_root` (`achat-*`) still seeds in the OS temp directory | out of this commit's scope (`web_fixtures` is the module `RG-51`/`RG-55` named); `RS-224` |
| No browser, rendered pixel, contrast, focus traversal or AT pass (`BLK-WEB-RENDER`, `RS-04`); no real `AF_UNIX` bind (`RS-72`); no `0600`/`0700` enforcement beyond the DACL the ITSO measured (`RS-02`); no container (`RS-01`); no live Ollama (`RS-86`); no KEV consultation | standing limitations, unchanged |
| clause coverage is not re-derived | reported as the carriers state it, 55 behavioural + 5 refusal-rendered + 3 deferred of 63 (`RS-88`) |

## 5. Reservations

Opened here (owner and reopen condition in the register, §2.34):

| # | Subject | Source |
| --- | --- | --- |
| `RS-218` | the exit sweep is conditional and silent: an open store handle leaves the whole tree, and no carrier counts what survived | itso `IS-12-01` + tester `T12-03` — **`RG-58` returned as the defect** |
| `RS-219` | a restorer that raises, or a dangling junction at the root path, replaces the named refusal: no `file_stat=`, no `directory_stat=`, no attempts sentence | itso `IS-12-04` — **`RG-59` returned as the defect** |
| `RS-220` | `RESTORERS` is unpruned: a finished fixture's restorer fires on a later `connect`, so an item that removes a registered root to observe a refusal would pass silently | itso `IS-12-05` + tester `T12-04` |
| `RS-221` | the exit item can only redden on a bare-root child, never on the open-handle shape it is the control for | itso `IS-12-02` |
| `RS-222` | the sweep's isolation claim has no delivered control: a widened sweep deletes a concurrent session's tree and the suite stays green | this review's plant |
| `RS-212` **stands, with new evidence** | the deleter is still unattributed, and it now reaches `build/tmp/console-fixtures`: 10.2 MB gone 13 s after a run, and a decoy another session planted removed inside three minutes | itso + tester |
| `RS-02` **narrowed** | for this fixture class the evidence the row asked for exists: roots, stores and transcripts carry a DACL of `SYSTEM` + `Administrators` + `OWNER RIGHTS` only (mode `0o100666`), so no other local user can read a fixture store, a transcript or the synthetic planted key, and the move to `build/` did not widen exposure | itso |
| `RS-223` | the bearer of the last word on the run count: `RG-56` returns it to the implement step while my own census is three of three and the tester's is four of four — the aggregate must be stated once, by the step that measures it | this review + tester `T12-07` |
| `RS-224` | `%TEMP%` population class outside the console fixtures: `support.seed.new_root` (`achat-*`) still seeds in the OS temp directory, unproven clean | tester `T12-06` |

Moved by measurement:

- `RS-210` — **dischargeable on this evidence, proposed not discharged**: its subject was "a
  fixture root that survives the event", and the roots now live where the deleter that reached
  `%TEMP%` does not, with 20 of 20 reads green across four simulated deletions. The residue the
  sweep leaves is `RS-218`'s, not this row's.
- `RS-216` — **dischargeable, proposed not discharged**: both its limits are measured here — a
  green concurrent pair of my own, and a leftover population of 0 for the fixtures once the
  handles are closed.
- `RS-209` — stands for the `FileNotFoundError` shape; **not** for the restore path (`RG-59`).
- `RS-211`, `RS-213`, `RS-214`, `RS-205`…`RS-208`, `RS-197`, `RS-198` — stand, re-measured:
  `CVE-2026-133949` 9.3 Critical pinned at `requirements.lock:18`, `CVE-2026-145817` 5.7 with no
  fixed release from an unpinned `setuptools>=84.1.0` floor, CISA KEV refused for the seventh
  round, `pluggy`'s advisory list refused.
- `RS-14` — release verdict **`WITHHELD`**, re-issued at the unchanged authority blob
  `1f721272…5420` / 4572 lines.

## 6. Increments

`W0` route seam **Pass** (24), `W1` read API **Pass** (44, `PENDING` empty, 23 modules on disk),
`W2` pages **Pass at source level** (30 + 40), `W3` profiles **Pass** (24), `W4` providers
**Pass** (29), `W5` write service **Pass in-process** (74, `RS-72`'s limit stands), `W6`
connector and the three mutating rows **Pass in-process** (55), `W7` carriers **Fail**
(`RG-56`, `RG-57`, `RG-60`). Coverage stays 55 behavioural + 5 refusal-rendered + 3 deferred of
63 (`RS-88`); no clause moves bucket. Increments still to come are not findings, and none is
outstanding.

## 7. What this review does not claim

Four full discovers (three of this session green, one with an exit census), one guard-set run, two
module-set runs, eleven plants and three reproduction probes. The probes run in-process or in
child interpreters against synthetic roots; the fixture trees they touch are untracked and were
removed. No browser, rendered pixel, contrast measurement, focus traversal or
assistive-technology pass (`BLK-WEB-RENDER`, `RS-04`); no real `AF_UNIX` bind (`RS-72`); no
`0600`/`0700` evidence beyond the DACL (`RS-02`); no container (`RS-01`); no live Ollama
(`RS-86`); no security clearance — the release verdict stays `WITHHELD` (`RS-14`). The live
`.acp-orchestrator/` was never opened; only `127.0.0.1` was contacted; no Oracle connection, no
credential, no `docker`. The actor that clears fixture trees is **not** attributed, and
`RG-58`'s residue is **not** attributed to it either: the mechanism is the open handle, measured
directly.

## 8. Contributions for the task-note owner

Markdown for the `documentalist` to fold into
[`../tasks/orchestrator-gui-v2.4.0.md`](../tasks/orchestrator-gui-v2.4.0.md) once the implement
step closes `RG-56`…`RG-60`. Every figure is a measurement of this session, the tester's or the
ITSO's at `9286db3`.

**Verification, twelfth review (commit `9286db3`).**

| Check | Result |
| --- | --- |
| full discover, project driver | **green**, `Ran 2009 tests`, `OK (skipped=11)`, exit 0 — this session's four: 191.394 s and 192.424 s as a **concurrent pair**, then 179.286 s and 179.104 s; the tester's four (two concurrent pairs) and the ITSO's seven (two concurrent pairs) all green. Aggregate at this commit: **fifteen runs across three sessions, fifteen green, zero red** — against ten green of thirteen at `96597d6`. Floor 1860 met on every run (`RD-80`) |
| the eleventh review's reds | do not reproduce: with the new limb, a simulated external deleter leaves **20 of 20** `snapshot → connect` reads green across four deletions of the fixture root; with the limb made a no-op the first read reddens with the review's own sentence (`directory_stat=unstatable:FileNotFoundError:2:3 … SQLITE_CANTOPEN`) |
| twelve-module guard set | `Ran 197 tests`, `OK`, no skip line, exit 0 — 96.139 s |
| the named seven documentation/static-scan modules | `Ran 146 tests`, `OK`, 2.795 s |
| eight verification modules | 24 / 44 / 30 / 40 / 24 / 29 / 74 / **55** = **320**; `test_web_server` 43 (38 + 5) |
| the round's items | **+5** `def test_`, **−0**; **−1** line matching `assert` (`0.1` → the literal `1.0`, a tightening); **0** added and **0** removed `skip`; `2004 + 5 = 2009` |
| `RG-51` re-proved | restorer removed → `OperationalError: unable to open database file; 3 attempts …`; pre-fix `new_root` → `WindowsPath('C:/Users/…/Temp') != WindowsPath('C:/DEV/…/console-fixtures/…')`; a present root is never re-seeded (unconditional restorer reddens the control) |
| `RG-54` re-proved | `(0.05, 0.051)` → `0.101 not greater than or equal to 1.0`; `(0.05, 0.06)` → `0.11`; `(0.05, 0.05)` → `0.1`; shipped `1.05` green |
| `RG-55` re-proved, and its limit | `%TEMP%\console-fixture-*` **0** after every suite; a pid-scoped tree per process, `atexit`-swept, measured in a child interpreter (and red with the registration neutered); a neighbour tree survives a sweep, and dies under a wholesale-sweep plant with the suite still green (`RS-222`) |
| the sweep's failure shape | closed handle → tree swept; **open handle → whole tree left** (`survived= True`); the ITSO measured it in 2 of 7 full discovers (7 193 982 B, 10 208 638 B) — `RG-58`, against the carriers' "0 entries / 0 bytes" and "leaves nothing behind" |
| the restore limb's failure shape | a raising restorer escapes `connect` as `PermissionError: [Errno 13] restore refused` with no `file_stat=`/`directory_stat=`/attempts sentence — `RG-59` |
| the carrier census | the run count reads **three** in note §4, §21 (`RG-51` row) and §21 (`RG-53` row) and **five** in §4's own opening, §21.2, register §5.11, `RD-214` and the release gate row and Status — `RG-56` |
| the red-first row | `Ran 10 … failures=1, errors=5` reproduces as **failures 0, errors 5**, and the fifth new item reddens only with `atexit` planted out (`AssertionError: True is not false : the tree the child created: …`) — `RG-57` |
| redaction | one bare OS account name added at `docs/plans/run-b4123a8825d5-review-11.md:71` while the round's carriers write `C:\Users\<user>` — `RG-60` |
| register census | **155** distinct `RD-` rows (`RD-62`–`RD-217`), **156** `RS-` rows, **12** `DBA-OG-` |
| scope and blobs | no merge, no tag, no version branch; working spec `efceb487…c49ea`/626 and authority `1f721272…5420`/4572 unchanged, no re-pin owed; `orchestration/`, `acpgen/`, `achat/` byte-identical to `96597d6`; no secret in the diff |
| security rows | no control weakened — the closing commit touches no product file, the only removed assertion is a tightening, and the whole new surface is one `atexit` hook, one `rmtree`, one shell-free `subprocess.run([sys.executable, …], timeout=120)` and one `rmtree` of an item's own root; fixture DACLs exclude every other local user; **`CVE-2026-133949` 9.3 Critical pinned** stands and **CISA KEV refused for the seventh round**, so the release verdict is **`WITHHELD`** (`RS-14`) |
| increments | `W0`–`W6` **Pass**, `W7` **Fail** (`RG-56`, `RG-57`, `RG-60`); coverage unchanged at 55 + 5 + 3 of 63 (`RS-88`) |
