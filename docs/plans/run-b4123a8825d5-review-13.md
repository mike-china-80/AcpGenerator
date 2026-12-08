# Review of run b4123a8825d5 — thirteenth round

Step `review`, phase `dev`. Reviewed commits **`6c5d06c`** and **`e233c28`** (HEAD) on
`task/orchestrator-gui-v2.4.0`, the implement step that closed the twelfth review's five defects
`RG-56`…`RG-60`. Worktree clean (`git status --porcelain` empty) before and after every
measurement; every figure below was measured on the project driver (CPython 3.14.10, `sqlite3`
3.50.4, `os.name == "nt"`, `/mnt/c/DEV/AcpGenerator/.venv/Scripts/python.exe`). Scratch:
`build/review13/`, `build/review13-tester/`, `build/review13-itso/` — untracked, outside the
diff.

Plan of record: [`run-b4123a8825d5-plan.md`](run-b4123a8825d5-plan.md), revision 2. Twelfth
review: [`run-b4123a8825d5-review-12.md`](run-b4123a8825d5-review-12.md) (`fail` at `9286db3`).
Register: [`../tasks/run-b4123a8825d5-decisions.md`](../tasks/run-b4123a8825d5-decisions.md).
Request: [`spec/orchestrator_gui.md`](../../spec/orchestrator_gui.md).

## 1. Verdicts

| Role | Verdict | Basis |
| --- | --- | --- |
| `tester` (independent session) | **pass-with-findings** | all five rows re-proved on its own plants: `RG-58` reddens on `_close_store_handles` neutered and on the pre-fix one-shot sweep (`0 != 1 : []`), the survivor prints `(3 entries, 94208 bytes)`, `RG-59` green on three shapes including the dangling junction; three full discovers at `e233c28` — **2 green of 3** (`Ran 2011 tests`, `OK (skipped=11)`) and one `FAILED (errors=3, skipped=11)` at `test_orchestration_delivery_stale`, a module outside this round's diff and green **7 of 7** in isolation; guard set `Ran 197`, the named seven `Ran 146`, eight modules 320, `+2`/`−0` items; four Low defects (`T13-01`…`T13-04`) and one Medium (`T13-05`) |
| `itso` (independent session) | **pass-with-findings**; release verdict **`WITHHELD`** (`RS-14`, re-issued at the unchanged authority blob) | no control weakened: this round touches no product file (`orchestration/`, `acpgen/`, `achat/` byte-identical to `9286db3`), no dependency moved, no guard constant moved, `PUBLIC_NAMES` is the fourteen `RD-84` computes, the write service and the connector re-read unchanged; three Low defects (`IS-13-01`…`IS-13-03`); `CVE-2026-133949` 9.3 Critical still pinned by `requirements.lock:18`, CISA KEV refused for the ninth round |
| Project Lead (this record) | **fail** | six defects returned (`RG-61`…`RG-66`, every one **Low**, every one a carrier or a diagnostic sentence the implement step can fix); seven reservations opened (`RS-226`…`RS-232`). No increment is at stake: `W0`–`W6` pass and `W7` passes except for the carrier figures `RG-61`…`RG-63` and `RG-65` name |

**What changed since the twelfth review.** All five rows are closed on measurement, and four of
the five closures are re-proved here on my own plants with the recorded red lines reproduced
exactly:

- `RG-58` (Medium) — **closed, all three limbs the review allowed, not one.** `sweep_process_roots`
  closes the connections `_open_store` registered (`STORE_HANDLES`, `_close_store_handles`)
  *before* it asks the file system to remove anything; `sweep_tree` retries `SWEEP_ATTEMPTS = 3`
  over `SWEEP_PAUSES = (0.05, 0.2)` with `gc.collect()` between attempts; a tree that still stayed
  is measured (`_measure`) and printed (`_report_survivors`) instead of swallowed. The exit item's
  child now seeds a store, opens it through `fixtures.connect`, reads `runs == 1` from it and
  leaves it open — the shape the item is the control for — and a second item counts a survivor.
  Measured: green at HEAD; red as `AssertionError: True is not false : the tree the child created:
  …` with the close limb neutered; red as `AssertionError: 0 != 1 : []` with the pre-fix one-shot
  sweep planted back; and the planted probe prints `web_fixtures: the sweep could not remove … (3
  entries, 94208 bytes)` — the exact residue size the twelfth review measured.
- `RG-59` (Low) — **closed.** The restore and the open are one `try` catching
  `(sqlite3.Error, OSError)`, so a refusing restorer is the attempt's own failure: retried, and the
  last failure re-raised with `path=`, `file_stat=`, `directory_stat=` and the attempts sentence.
  Red first against the pre-fix `connect` (`AssertionError: 'file_stat=' not found in '[Errno 13]
  restore refused'`), green shipped.
- `RG-56` (Low) — **closed where it pointed, and the class recurs in two places written by this
  round** (`RG-61`, `RG-62`): note §4, both §21 closure rows, §21.2, register §5.11, `RD-214`,
  `RD-228`, the release's gate row and Status and `CHANGELOG.md` all print **five** for the
  `9286db3` set and **five** for this round's own set — but register §5.13's introduction says
  **four** over its own five timings, and the release's Limitations says **three**.
- `RG-57` (Low) — **closed.** §21.1 records `Ran 10`, **failures 0**, **errors 5**, names the fifth
  item's own plant (`atexit` registration neutered) and says why that item passes there. I
  reproduced `failures 0 / errors 5` on a scratch `support` package carrying `96597d6`'s module and
  the exit item's own plant separately.
- `RG-60` (Low) — **closed for the bare name; the restated figure does not reproduce** (`RG-63`).
  No account-name path is added by either commit; three bare names remain in two files, all
  pre-dating this run. But the census beside them is false: the account-name prefix occurs **5
  times in 3 files** at this commit, and two of the five are this round's own rows quoting the
  pattern — inside the row that forbids it.

Phase `dev`, so nothing here stops the step (`agents/team_lead.md` rule 10); no question goes to
the operator. A defect the implement step can fix still fails the review, and these six can.

## 2. What was executed

This session ran one full discover, the twelve-module guard set, the named seven, the eight-module
loader count, the register and item censuses, four plants and two probes, and read both independent
sessions' contributions.

| # | Command or fixture | Observed |
| --- | --- | --- |
| 1 | full discover, project driver, at `e233c28` | `Ran 2011 tests in 181.096s`, `OK (skipped=11)`, exit 0 — floor 1860 met |
| 2 | `build/tmp/console-fixtures` and `%TEMP%\console-fixture-*` census after that run | `build/tmp/console-fixtures` **0 bytes / 0 entries**; `console-fixture-*` in `%TEMP%` **0**; `grep -c "could not remove"` over the run's stderr → **0**: no survivor line, which is the shipped path's success stated with the mechanism that makes it hold (`RD-225`) |
| 3 | twelve-module guard set of plan §10.1.1, one run | `Ran 197 tests in 92.216s`, `OK`, no skip line, exit 0 |
| 4 | the named seven documentation/static-scan modules | `Ran 146 tests in 2.509s`, `OK`, exit 0 |
| 5 | eight verification modules, `countTestCases()` | 24 / 44 / 30 / 40 / 24 / 29 / 74 / **55** = **320**; `test_web_server` **45** (was 43) |
| 6 | `git diff 9286db3..e233c28 -- tests/` | **+2** `def test_`, **−0**; **0** removed lines matching `assert`, **0** matching `skip`; `2009 + 2 = 2011` |
| 7 | `git diff --name-only 9286db3..HEAD -- spec/ old_spec/` | empty — no `spec/` or `old_spec/` write |
| 8 | `git show HEAD:old_spec/acpgen_and_monitor.spec \| sha256sum; … \| wc -l` | `1f72127240b1c2b6e16748ba5d87c04d43616049d9447b7687a7d8d0f94c5420`, `4572`; working spec `efceb487681a5ad4843f65b39ffcb490fb8cbd16f1da269fda4be764889c49ea`, `626` — unchanged, no re-pin owed |
| 9 | `git diff --stat 9286db3..HEAD -- orchestration/ acpgen/ achat/`; `git rev-list --merges main..HEAD`; `git tag --points-at HEAD` | empty; `0`; `0` — the round touches `tests/` and carriers only, no merge, no tag, no version branch |
| 10 | `git grep -n docker -- tests/ orchestration/web/`; `PENDING`; declared modules | **0**; `PENDING = frozenset()`; `DECLARED_COUNT = 23` and 23 on disk |
| 11 | `build/review13/plant/` — a scratch tree carrying `tests/`, `orchestration/`, `acpgen/`, `spec/` and `old_spec/`, with `support/web_fixtures.py` planted | four plants, §3 |
| 12 | `build/review13/probe_survivor.py` — one child seeding a store, opening it through `fixtures.connect` and leaving the handle open, against the planted module | `web_fixtures: the sweep could not remove …\7184-ttlcr3z_ (3 entries, 94208 bytes)`; exit 0; the tree stayed — §22.1's recorded line, reproduced verbatim |
| 13 | register census by row script, run on `e233c28` **before** this review's own rows | **169** distinct `RD-` rows at line start (`RD-62`–`RD-231`, `RD-92` absent), **164** `RS-` rows, **12** `DBA-OG-`; distinct ids **anywhere** in the file: 172 / 167 / 12 — the figures §5.13 prints (`RG-61`). After this record's ten `RD-` and seven `RS-` rows: 179 / 171 rows, 182 / 174 anywhere (`RD-241`, register §5.14) |
| 14 | account-name census, counted per committed file (the prefix is written `<user>_` here, as the repository redacts it) | **5** occurrences in **3** files: the profile path twice in `docs/plans/orchestrator-gui-v3-review.md`, once in `docs/tasks/acpgen-v2.3.0-review.md`, and twice in this register, where `RD-230` and §5.13's redaction row quote the pattern themselves; the three **paths** are 3 occurrences in 2 files (`RG-63`) |
| 15 | `%TEMP%` population outside the console fixtures | `deliver-stale-*`: **1008** roots, **22 790** files, **2 153 752 B**, accumulating (+2 per run of `test_orchestration_delivery_stale`, whose cleanup is `addCleanup(shutil.rmtree, self.root, True)` over a tree holding mode-`555` git objects) (`RG-65`) |
| 16 | secrets over `9286db3..e233c28` | **0** added lines matching a key shape; **0** added Windows profile paths; the only key-shaped literal in the tree is the synthetic `PLANTED_KEY` |

Independent sessions: the tester ran three full discovers (2 green, 1 red — §5), the guard set, the
named seven, the eight modules and six plants; the ITSO ran one full discover, the guard set, the
security modules and its own probe suite. Their censuses are stated **per session** and never
merged into one figure (`RD-240`).

## 3. The twelfth review's five rows, re-proved here

| Row | This review | The plant or control behind it |
| --- | --- | --- |
| `RG-58` (Medium) | **closed** | close limb neutered → `AssertionError: True is not false : the tree the child created: …\13880-li_0d8gl`; pre-fix one-shot sweep → `AssertionError: 0 != 1 : []`; shipped → green, tree gone, no survivor line; planted probe prints `(3 entries, 94208 bytes)` |
| `RG-59` (Low) | **closed** | pre-fix `connect` (restore outside the `try`) → `AssertionError: 'file_stat=' not found in '[Errno 13] restore refused'`; shipped → green with `file_stat=`, `directory_stat=` and `2 attempts on the fixture's store` |
| `RG-56` (Low) | **closed where it named; recurs in `RG-61`, `RG-62`** | note §4, both §21 closure rows, §21.2, register §5.11, `RD-214`, `RD-228`, the release's gate row and Status and `CHANGELOG.md` all print five for the `9286db3` set and five for this round's set; register §5.13's introduction prints four over five timings, the release's Limitations prints three |
| `RG-57` (Low) | **closed** | scratch `support` package on `96597d6`'s module → `Ran 10`, **failures 0**, **errors 5**; the fifth item's own plant (`atexit.register` neutered) → `AssertionError: True is not false : the tree the child created: …` |
| `RG-60` (Low) | **closed for the name; the figure recurs in `RG-63`** | no profile path added; three bare names in two files, all pre-dating the run; the row's quoted command returns 5 in 3, not 3 in 2 |

## 4. Findings returned

### Defects (the implement step can fix each)

**`RG-61` — Low. Register §5.13 counts its own run set as four and its own rows as 172, and neither
figure is true of the section that prints it.**

`docs/tasks/run-b4123a8825d5-decisions.md:1398` opens the section "**Four** full discovers at this
code, two of them launched as a concurrent pair and the last one at the carrier tree committed
here", while the first row of that same section reads "**five green of five at this code** … 180.099
s, then a **concurrent pair** at 188.515 s and 188.691 s, then 186.336 s at the carrier tree **and
176.064 s at the tree committed here**". `e233c28` added the fifth run to every row, to
`RD-228`'s own list and to note §22.2, and did not add it to the introduction `6c5d06c` wrote when
there were four.

The same section's census row (`:1420`) reads "**172** distinct `RD-` rows (to `RD-231`, `RD-92`
absent), **167** distinct `RS-` rows (to `RS-225`) … counted distinct over this file". Measured:

```
$ grep -oE "^\|[[:space:]]*`RD-[0-9]+`" docs/tasks/run-b4123a8825d5-decisions.md | grep -oE "RD-[0-9]+" | sort -u | wc -l
169
$ grep -oE "^\|[[:space:]]*`RS-[0-9]+`" docs/tasks/run-b4123a8825d5-decisions.md | … | wc -l
164
$ grep -oE "RD-[0-9]+" docs/tasks/run-b4123a8825d5-decisions.md | sort -u | wc -l      # anywhere
172
$ grep -oE "RS-[0-9]+" docs/tasks/run-b4123a8825d5-decisions.md | sort -u | wc -l
167
```

The printed numbers reproduce only when every id **cited anywhere** is counted — including
`RD-92`, which the same sentence declares **absent**, and the five ids cited but never given a row
(`RD-33`, `RD-61`, `RS-09`, `RS-26`, `RS-71`). A reader counting rows gets 169 and 164.

**Fix.** `Five full discovers` in the introduction; and state the counting rule beside the census
("distinct ids anywhere in this file, the five cited-but-unrowed ones included") or count rows.
Same finding as the tester's `T13-01` (its first half).

**`RG-62` — Low. The release's Limitations count this round's run set as three while the same
document prints five twice.**

`docs/releases/v2.4.0.md:123` reads "measured after each of this round's **three** full discovers,
the tree holds **0** trees, **0** files and **0** bytes", against `:47` ("**five** full discovers at
this code … 180.1 s, then a concurrent pair at 188.5 s and 188.7 s, then 186.3 s … and 176.1 s")
and `:137` ("five full discovers at this code") in the same file, and against `RD-228` and §5.13.

**Fix.** `five` at `:123`. Same finding as the tester's `T13-01` (its second half) and the ITSO's
`IS-13-03`.

**`RG-63` — Low. The row that closes the account-name finding states a census its own quoted
command refutes, and reproduces the bare account prefix twice.**

`RD-230` (`:431`) and the §5.13 redaction row (`:1419`) quote the account-name prefix as the
pattern of a `git grep` and read: "now returns **3** occurrences in **2** files, every one of them
written before this run". Note §22.2 (`:801`) says the same. Counted over the committed tree, with
the prefix written `<user>_` here as this record redacts it:

```
docs/plans/orchestrator-gui-v3-review.md      2   (lines 12, 108 — pre-existing)
docs/tasks/acpgen-v2.3.0-review.md            1   (line 697 — pre-existing)
docs/tasks/run-b4123a8825d5-decisions.md      2   (lines 431, 1419 — written by this round)
total                                         5 occurrences in 3 files
```

So the count is right for the **path** occurrences (3 in 2 files) and wrong for the pattern the
sentence names; and the two occurrences the round wrote are the rows' own quotation of the account
prefix, written *after* the finding that forbids it. The round redacted two such quotations at
`413` and `1348` and then wrote two new ones at `431` and `1419`.

**Fix.** Quote the pattern with the placeholder the repository already uses — the literal
`<user>_`, or the path form `Users[\\/]<user>_` — which returns **3 in 2 files** as stated and
removes the two bare names by construction. Same finding as the tester's `T13-02` and the ITSO's
`IS-13-01`.

**`RG-64` — Low. The new survivor diagnostic prints an absolute account path whenever the tree it
names lives outside the fixture tree.**

`tests/support/web_fixtures.py:225-233` (`_report_survivors`) prints `tree` verbatim. The item this
round adds seeds its tree with `tempfile.mkdtemp(prefix="held-tree-")`
(`tests/test_web_server.py:444`), i.e. in the OS temporary directory — the module's existing
precedent for a sweep-measurement item (`swept-tree-` / `kept-tree-`, `:384-385`) — so the survivor
line for that tree reads, measured on the shipped module:

```
web_fixtures: the sweep could not remove C:\Users\<user>\AppData\Local\Temp\held-tree-… (2 entries, 94208 bytes)
```

against the shipped population's own line, which names only the repository path:
`web_fixtures: the sweep could not remove C:\DEV\AcpGenerator\build\tmp\console-fixtures\… (2
entries, 94208 bytes)`. The line carries no store content, no token and no key — it is `RS-206`'s
class (an absolute path carrying the OS user name in test output), with one new instance, and the
plan's own red-first practice invites pasting such a line into a carrier.

**Fix.** Print the tree relative to `FIXTURE_TREE` when it is inside it and `tree.name` otherwise;
keep the entry and byte counts. Two lines in `_report_survivors`, no item change. Same finding as
the ITSO's `IS-13-02`.

**`RG-65` — Low. The release states that nothing accumulates in the system temporary directory, and
a second fixture family leaves 1008 roots there.**

`docs/releases/v2.4.0.md:120-124` reads "**The suite's fixtures write inside the working tree.** …
removes them when the interpreter exits, **so nothing accumulates in the system temporary
directory**". Measured on the OS temporary directory of this host, which is where the console
fixtures used to live:

```
$ find "$TEMP" -maxdepth 1 -name 'deliver-stale-*' -type d | wc -l           → 1008
$ find "$TEMP" -maxdepth 1 -name 'deliver-stale-*' -type d -exec find {} -type f -printf '%s\n' \;
      | awk '{s+=$1; n++} END {print "files="n, "bytes="s}'                  → files=22790 bytes=2153752
$ find "$TEMP"/deliver-stale-…/origin.git/objects -type f -printf '%m\n' | head -1   → 555
$ find "$TEMP" -maxdepth 1 -name 'console-fixture-*' -type d | wc -l         → 0
```

`tests/test_orchestration_delivery_stale.py:21-22` seeds `tempfile.mkdtemp(prefix="deliver-stale-")`
and cleans it with `addCleanup(shutil.rmtree, self.root, True)`; the tree holds git loose objects
at mode `555`, which `ignore_errors=True` cannot unlink on this platform — the mechanism `RG-58`
was returned for, in a family this round did not touch. `CHANGELOG.md:177` scopes the same claim
correctly ("**The suite's console fixture** no longer keeps its roots …"); the release does not.

**Fix.** Scope the release sentence to the console roots, as the CHANGELOG does, and leave the
module to the reservation below. Same finding as the tester's `T13-05` carrier half; the module
half is `RS-230`.

**`RG-66` — Low. `W1`'s acceptance in the plan names a public-set size the delivered opener does
not have.**

`docs/plans/run-b4123a8825d5-plan.md:260` (`W1`) reads "the opener's public set equals the **twelve**
declared names and a plant that re-exposes `db` reddens". Plan §4.1 reads "the public set is the ten
names plus `lock`, `recover`, `write`, `close`"; `RD-84` computes fourteen, `RD-190` corrected the
owed `R-OG-14.4` amendment from twelve to fourteen, `orchestration/web/reader.py:76-77` delivers
fourteen, and `test_the_public_set_is_the_declared_fourteen_names`
(`tests/test_web_read_api.py`) asserts fourteen and is green. The delivered code is right; the acceptance as worded is not met, which is why the
tester could not return `W1` a plain pass.

**Fix.** "fourteen" at plan §6.1, `W1`. This is not a material revision: `RD-84` and `RD-190` took
the decision, and the line is the stale echo of it.

### Advisories, not returned as defects

| Observation | Why it is not a defect |
| --- | --- |
| `RG-57`'s corrected figure holds under the construction its words describe and not under a whole-tree copy (the tester's `T13-03`: with `96597d6`'s module for the parent *and* the child, the same run reads `failures 1, errors 5` and the exit item reddens on `AttributeError: … 'process_tree'`) | the row **states** the construction it measured — "on a scratch `support` package" and "runs a child that imports whatever module is on disk" — and that clause is exactly why the fifth item passes. The figure reproduces as recorded; a reader who copies the whole tree is measuring a different construction, which the row's own sentence predicts (`RD-239`) |
| the tester's one red full discover at `test_orchestration_delivery_stale` (`DeliveryError: git merge-base --is-ancestor … fatal: Not a valid object name task/stale`, `FAILED (errors=3, skipped=11)`), green 7 of 7 in isolation and green in this session's and the ITSO's runs | the module is outside this round's diff and its temp repo is removed under it by the same unattributed actor the run has tracked since the eleventh review (`RS-212`); recorded as `RS-231`, not attributed and not claimed as a regression of this diff |
| `ResourceWarning: unclosed <socket.socket …>` ×2 in the ITSO's stderr, each printing the interpreter's own path | library-side, observed once, not attributed to a module of this run |
| `reader.PUBLIC_NAMES` is fourteen where `spec/orchestrator_gui.md`'s `R-OG-14.4` still says "exactly the nine names" plus `transcript_path` | the registered spec miscount `RS-85` / `RD-84`, already recorded for the next `spec/` write; no spec write is made in this run |
| no browser, rendered pixel, contrast, focus traversal or AT pass (`BLK-WEB-RENDER`, `RS-04`); no real `AF_UNIX` bind (`RS-72`); no `0600`/`0700` enforcement evidence (`RS-02`); no container (`RS-01`); no KEV consultation (`RS-197`) | standing limitations, unchanged by this round |
| clause coverage is not re-derived here | reported as the carriers state it, 55 behavioural + 5 refusal-rendered + 3 deferred of 63 (`RS-88`) |

## 5. The round's independent census, stated per session

| Session | Full discovers at `e233c28` | Result |
| --- | --- | --- |
| Project Lead (this record) | 1 | `Ran 2011 tests in 181.096s`, `OK (skipped=11)`, exit 0 |
| `tester` (independent) | 3 | 2 green (`182.908 s`, `183.226 s`) and **1 red** (`187.366 s`): `FAILED (errors=3, skipped=11)` at `test_orchestration_delivery_stale`, a module outside this round's diff (`RS-231`) |
| `itso` (independent) | 1 | `Ran 2011 tests in 181.545s`, `OK (skipped=11)`, exit 0 |
| **Aggregate** | **5** | **4 green of 5**, the red at the same module the tester names, twice green in isolation and in the other two sessions. Stated as a census and never as an identity: this round's implement step reported five green of five of its own, and that figure is not merged with these five (`RD-240`) |

## 6. Reservations opened

Owner and reopen condition in the register, §2.37:

| # | Subject | Source |
| --- | --- | --- |
| `RS-226` | register §5.13 counts its own run set as four over five timings, and prints 172 / 167 as "rows" where 169 / 164 rows exist | **`RG-61` returned as the defect** |
| `RS-227` | the release's Limitations counts this round's run set as three while the same document prints five | **`RG-62` returned as the defect** |
| `RS-228` | the redaction census quotes a command that returns 5 occurrences in 3 files for a stated 3 in 2, and reproduces the bare account prefix it forbids | **`RG-63` returned as the defect** (tester `T13-02`, ITSO `IS-13-01`) |
| `RS-229` | the survivor diagnostic prints an absolute account path when the swept tree lives outside the fixture tree | **`RG-64` returned as the defect** (ITSO `IS-13-02`) |
| `RS-230` | `test_orchestration_delivery_stale` leaves two `deliver-stale-*` roots per run in the OS temporary directory — 1008 roots / 22 790 files / 2 153 752 B at this census — defeated by mode-`555` git objects under `ignore_errors=True` | tester `T13-05`; the same class as `RS-224` (`achat-*`), outside this round's diff. **`RG-65` returns the carrier sentence only** |
| `RS-231` | one full discover in an independent session reddens three items in that module (`Not a valid object name task/stale`), green 7 of 7 in isolation and in the other two sessions; the deleter is still unattributed | tester `T13-05` second half, `RS-212`'s class |
| `RS-232` | the plan's `W1` acceptance states twelve declared names where `RD-84`/`RD-190` and the delivered opener have fourteen | **`RG-66` returned as the defect**; owner is the plan's, not the implement step's, but the line is an echo of a decision already taken |

Discharged here, on my own plants: `RS-218`, `RS-219`, `RS-221` and `RS-223` stand discharged as
the implement step recorded them, and I confirm `RS-225` correctly opened — the registry is
`_open_store`'s, so a handle opened by `ReadOnlyStore` or a serving thread is not closed and the
sweep names the survivor instead of removing it.

## 7. Verification contributions for the task-note owner

**Tester (independent session, `e233c28`).** *PASS-WITH-FINDINGS on the increments.* `RG-58` closed
on all three limbs: the exit item's child seeds a store, opens it, leaves the handle open and reads
`runs == 1`; the tree is gone shipped and reddens as `AssertionError: True is not false : the tree
the child created: …` with `_close_store_handles` neutered; the survivor item reddens as
`AssertionError: 0 != 1 : []` under the pre-fix one-shot sweep; a held tree is printed `(3 entries,
94208 bytes)`. `RG-59` closed on three shapes including a dangling junction (`FileExistsError:
[WinError 183] … file_stat=… directory_stat=… 3 attempts`), the restorer called once at
`CONNECT_ATTEMPTS = 1` and twice at `2`. `RG-57`'s corrected `Ran 10 / failures 0 / errors 5`
reproduces. `RG-60` closed for bare names; its figure does not reproduce (5 in 3 files).
`RG-56` closed in the note, register §5.11, `RD-214`, `RD-228`, the release's gate row and Status
and `CHANGELOG.md`, and recurs in register §5.13 and the release's Limitations.
Increment verdicts: `W0` Pass, `W1` Pass-with-gap (plan's "twelve" — `RG-66`), `W2` Pass at source
level, `W3` Pass, `W4` Pass, `W5`/`W6` Pass in-process, `W7` Pass-with-gap.
Gate: full discover `Ran 2011`, `OK (skipped=11)` ×2 and `FAILED (errors=3, skipped=11)` ×1;
guard set `Ran 197, OK, skipped=0`; named seven `Ran 146, OK`; eight modules `Ran 320, OK`;
`PENDING` empty with 23 modules on disk; `docker` 0; blobs unchanged; fixture population 0 trees /
0 files / 0 bytes with no survivor line, and 1008 `deliver-stale-*` roots beside it.

**ITSO (independent session, `e233c28`).** *Pass-with-findings*; release verdict **`WITHHELD`** at
the unchanged authority blob `1f721272…5420`/4572 (`pins.verdict()` = `pinned`), so no re-pin pair
is owed. No control weakened: no product file touched, no dependency moved, no guard constant
moved; the write service (one `AF_UNIX` literal, `chmod 0o600`, refusal before bind, `action` +
`confirm` + `state_refusal()` gating, token spent inside the one transaction carrying mutation and
`audit` row, `O_EXCL` archive, symlink refused before resolving, launch argv/`cwd`/environment
recorded) and the read tier (`mode=ro` through `Path.as_uri()`, `PRAGMA query_only = 1`, fourteen
public names, masked stderr, redaction on the `raw=1` limb, `_safe_component` before any open) are
re-read unchanged and their items green. Findings `IS-13-01`…`IS-13-03`; `CVE-2026-133949` 9.3
Critical still pinned by `requirements.lock:18`, CISA KEV refused for the ninth round (`RS-197`).

**This record.** Gate rows §5.14; decisions `RD-232`…`RD-240`; reservations `RS-226`…`RS-232`.

## 8. What this review did not measure

- **No concurrent pair of my own.** One full discover in this session; the round's aggregate
  census (§5) is five runs across three sessions, four green and one red.
- **No second round of plants.** The four plants in §3 are the round's new controls and the class it
  closed; the sweep's isolation claim (`RS-222`), the restorer pruning (`RS-220`) and the wholesale-
  sweep plant are read, not re-planted.
- **The eight-module run, the cross-crawl byte identity, the seam's branches, the `503` limb, the
  per-document matrix and the refusal-row rendering** are taken green from the suite and from the
  independent sessions' runs, not re-derived item by item.
- **`test_orchestration_delivery_stale`'s three errors** are recorded, not reproduced: I did not
  delete a temp repo under a running suite to measure the shape, and the module is outside this
  round's diff.
- **No `spec/` or `old_spec/` write** and no re-derivation of the clause map; coverage is reported as
  the carriers state it.
- **No browser, rendered pixel, contrast, focus traversal or assistive-technology pass; no real
  `AF_UNIX` bind; no `0600`/`0700` enforcement evidence; no container; no live Ollama; no KEV
  consultation.**
