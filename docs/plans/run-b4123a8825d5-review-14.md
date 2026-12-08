# Review of run b4123a8825d5 — fourteenth round

Step `review`, phase `dev`. Reviewed commits **`fd7388c`** (the thirteenth-review fix round) and
**`f0a2d55`** (HEAD, the reconcile of the merged task branch), with the merge **`e669edf`** they sit
around, on `task/orchestrator-gui-v2.4.0`. Worktree clean (`git status --porcelain` empty) before and
after every measurement; every figure below was measured on the project driver (CPython 3.14.10,
`sqlite3` 3.50.4, `os.name == "nt"`, `/mnt/c/DEV/AcpGenerator/.venv/Scripts/python.exe`). Scratch:
`build/review14/`, `build/review14-tester/`, `build/review14-itso/`, `build/review14-doc/` —
untracked, outside the diff.

Plan of record: [`run-b4123a8825d5-plan.md`](run-b4123a8825d5-plan.md), revision 2. Thirteenth
review: [`run-b4123a8825d5-review-13.md`](run-b4123a8825d5-review-13.md) (`fail` at `e233c28`).
Register: [`../tasks/run-b4123a8825d5-decisions.md`](../tasks/run-b4123a8825d5-decisions.md).
Request: [`spec/orchestrator_gui.md`](../../spec/orchestrator_gui.md).

## 1. Verdicts

| Role | Verdict | Basis |
| --- | --- | --- |
| `tester` (independent session) | **pass-with-findings** | `W0`–`W6` **pass** on its own measurement, `W7` passes except three carrier figures it can refute (`T14-01`…`T14-03`); one full discover `Ran 2016 tests in 194.615s`, `OK (skipped=11)`, exit 0; guard set `Ran 197`, `OK`, no skip line; named seven `Ran 146`, `OK`; eight modules 320; `RG-64` re-proved on **three** plants (both limbs red separately), `RG-61`, `RG-65`, `RG-66` closed, `RG-62` **not** closed, `RG-63` closed in form and not in figure |
| `itso` (independent session) | **pass-with-findings**; release verdict **`WITHHELD` re-issued at the new authority blob** `950124c7…e1e2` / 4589 | no control of this run's surface weakened, removed or bypassed: `orchestration/web/` and `acpgen/` byte-identical to `9286db3`, no dependency or guard constant moved, `PUBLIC_NAMES` 14 with `db` private, redaction on both limbs, five headers on 18 of 18 probe cases, token spent inside the mutation's transaction with its `audit` row; ten findings, one Critical (`CVE-2026-133949`, `pip==26.2.1` pinned) and none introduced by this diff |
| Project Lead (this record) | **fail** | seven defects returned (`RG-67`…`RG-73`, every one **Low**, every one a carrier or a plan line the implement step can fix); fourteen reservations opened (`RS-237`…`RS-250`). No increment is at stake: `W0`–`W6` pass and `W7` passes except for the carrier rows named |

**What changed since the thirteenth review.** The implement step closed all six rows it was given.
Four of them are re-proved here on my own commands and plants, two recur:

- `RG-61` (Low) — **closed.** Register §5.13 opens "Five full discovers at this code, two of them
  **launched as a concurrent pair** …" and its census row prints the counting rule beside both
  readings. All four figures reproduce at `e233c28`: **169** `RD-` rows at line start, **164**
  `RS-`, **172** / **167** over ids anywhere — measured on `git show e233c28:…` with the same row
  script the row names.
- `RG-62` (Low) — **not closed; recurs as `RG-68`.** The release's Limitations now reads "**three**
  at the thirteenth-review fix round and **one** at the reconciled tree" while the same document
  counts three at the reconciled tree twice (`:47`, `:149`) and the register's §5.16 counts three.
- `RG-63` (Low) — **closed in form, not in figure; recurs as `RG-67`.** No carrier writes the bare
  account prefix: at the reviewed commit the placeholder `<user>_` stands on **20 matching lines in
  four files** (`git grep -o` → 20 occurrences) against the three profile paths that remain (3
  occurrences, 2 files), and the two files the row names carry none of the placeholder.
- `RG-64` (Low) — **closed.** `web_fixtures._survivor_label` names a tree inside `FIXTURE_TREE`
  relative to it and any other tree by its own directory name; measured directly (`4242-x`,
  `held-tree-4242`) and re-proved by the tester on three plants, each limb reddening on its own.
- `RG-65` (Low) — **closed.** The accumulation claim is scoped to "**those roots**", the
  `deliver-stale-*` family has its own bullet with its own census and `RS-230`, and the sentence
  "not a statement about the directory as a whole" is there.
- `RG-66` (Low) — **closed.** Plan §6.1 `W1` reads "the **fourteen** declared names";
  `reader.PUBLIC_NAMES` is 14 and `db` is private.

**The reconcile is accepted as a reconcile, on measurement.** `2012 + 4 = 2016` reproduces from the
trees, not from the commit message: `git grep -c "def test_"` sums to 2012 at `fd7388c` and 2016 at
HEAD, `tests/test_orchestration_dev_force.py` is absent at `fd7388c` and loads **4** items at HEAD,
and the eight verification modules stay at **320** with `test_web_server` at 46 and
`FixtureStoreOpenTests` at 13. The authority moved: `1f721272…5420` / 4572 → `950124c7…e1e2` /
**4589**, `pins.verdict()` = `pinned`, `pins.PINNED_COMMIT = 869ffad`, `AUTHORITY_LINE_COUNT = 4589`;
the working spec is unchanged (`efceb487…c49ea` / 626).

Phase `dev`, so nothing here stops the step (`agents/team_lead.md` rule 10); no question goes to the
operator. A defect the implement step can fix still fails the review, and these seven can.

## 2. What was executed

This session ran one full discover, the twelve-module guard set, the named seven, the eight-module
loader count, the register and item censuses at five commits, the blob and pin reads, and read the
three independent sessions' contributions.

| # | Command or fixture | Observed |
| --- | --- | --- |
| 1 | full discover, project driver, at `f0a2d55` | `Ran 2016 tests in 189.634s`, `OK (skipped=11)`, exit 0 — floor 1860 met |
| 2 | twelve-module guard set of plan §10.1.1, one run | `Ran 197 tests in 101.897s`, `OK`, no skip line, exit 0 |
| 3 | the named seven documentation/static-scan modules | `Ran 146 tests in 2.781s`, `OK`, exit 0 |
| 4 | eight verification modules, `countTestCases()` | 24 / 44 / 30 / 24 / 29 / 40 / 74 / **55** = **320**; `test_web_server` **46**; `FixtureStoreOpenTests` **13**; `test_orchestration_delivery` **11**; `test_orchestration_dev_force` **4** |
| 5 | `git grep "<user>_" f0a2d55 -- docs \| wc -l`; `git grep -c "<user>_" f0a2d55 -- docs`; `grep -rn "mike_" docs/` (the account name, written as the register writes it) | at the reviewed commit: placeholder **20** matching lines (**20** occurrences by `-o`) in **4** files; bare prefix **3** lines in **2** files (`docs/plans/orchestrator-gui-v3-review.md` twice, `docs/tasks/acpgen-v2.3.0-review.md` once) |
| 6 | `git show e233c28:docs/tasks/run-b4123a8825d5-decisions.md` → row census script | **169** / **164** rows at line start, **172** / **167** anywhere — `RG-61`'s four figures reproduce |
| 7 | same script over the header's rule at HEAD | **191** distinct `RD-` rows, **175** `RS-`, **194** / **178** anywhere, **12** `DBA-OG-`; **197** lines open with an `RD-` id and **262** with an `RS-` one |
| 8 | `sed -n '109,114p'` vs `sed -n '371,376p'` of the register, `diff` | **identical** — six decision rows duplicated from §1.2 into §1.17 |
| 9 | `git grep -h -c "def test_" <rev> -- tests \| awk` for `5bf8a24 6c5d06c 9286db3 fd7388c` | **1972**, **2011**, **2009**, **2012** |
| 10 | `git show HEAD:old_spec/acpgen_and_monitor.spec \| sha256sum; … \| wc -l`; working spec | `950124c71a8bb6c6…bff86e1e2`, **4589** (last four `e1e2`, last six `86e1e2`); working spec `efceb487…c49ea`, **626** |
| 11 | `pins.verdict()`, `PINNED_COMMIT`, `AUTHORITY_LINE_COUNT`; `web_fixtures._survivor_label` on two trees | `pinned`; `869ffad…`; `4589`; `4242-x` and `held-tree-4242`, no absolute path |
| 12 | `PENDING`, `DECLARED_COUNT`, declared-on-disk | `frozenset()`, **23**, 23 on disk, none stale |
| 13 | `git diff --stat 9286db3..HEAD -- orchestration/web acpgen achat spec`; `git diff --name-only 9286db3..HEAD -- orchestration acpgen achat`; `git rev-list --merges main..HEAD`; `git tag --points-at HEAD` | empty; `orchestration/{__main__,backends,delivery,pins}.py`; **1** (`e669edf`); **0** |
| 14 | `git grep -n docker -- tests/ orchestration/web/`; `git add -A -n` (dry); `git status --porcelain` | **0**; nothing; empty before and after |
| 15 | secret scan over `main...HEAD` added lines (key shapes, private-key blocks, `password=`, token literals) | no key value, no token value, no private-key block; the only key-shaped literals are the synthetic redaction fixtures (`PLANTED_KEY`, `sk-live-…`, `ghp_…`) and the masked `export …_API_KEY=` lines |
| 16 | `build/tmp/console-fixtures` and `%TEMP%` censuses after the runs | no survivor line in any run's stderr; `console-fixture-*` **0** in `%TEMP%`; `deliver-stale-*` **1078** roots |
| 17 | plan links: `sed -n '37,38p'` and `ls docs/plans/docs` | `No such file or directory` — both targets exist, both links do not resolve |

Independent sessions: the tester ran one full discover, the guard set, the named seven, the eight
modules, `test_web_service`+`test_web_security` (`Ran 129`, `OK`), five page/crawl probes and three
`RG-64` plants; the ITSO ran 18 raw HTTP cases in-process, the seam, rotation, launch, custody and
redaction probes, a 416-file secret scan, and the advisory consultation; the documentalist ran the
register census at 41 first-parent commits, the clause census, the link checker and the design
substrate censuses. Their figures are stated **per session** and never merged into one (`RD-240`).

## 3. The thirteenth review's six rows, re-proved here

| Row | This review | The plant or command behind it |
| --- | --- | --- |
| `RG-61` (Low) | **closed** | four figures reproduced at `e233c28` on the row script the row names; §5.13 opens on five runs |
| `RG-62` (Low) | **not closed → `RG-68`** | release `:122-123` one, `:47` and `:149` three; note `:268` one, `:93` and `:881` three |
| `RG-63` (Low) | **closed in form → `RG-67`** | bare prefix 3 lines in 2 files (no new one); the placeholder the row quotes stands on 16 matching lines / 20 occurrences in 4 files |
| `RG-64` (Low) | **closed** | `_survivor_label` on an inside and an outside tree; tester: three plants, each limb red alone, shipped green |
| `RG-65` (Low) | **closed** | "**those roots**", the `deliver-stale-*` bullet with its own census, and "not a statement about the directory as a whole" |
| `RG-66` (Low) | **closed** | plan `W1` fourteen; `PUBLIC_NAMES` 14, `db` private |

## 4. Findings returned

### Defects (the implement step can fix each)

**`RG-67` — Low. `RG-63`'s closure names a command that cannot return the figure it prints, in the
rows that state the run's own redaction census.**

`docs/tasks/run-b4123a8825d5-decisions.md:1529` (§5.13), `:434` (`RD-230`), `:1560` (§5.15),
`:462` (`RD-244`), `:1150` (`RS-228`'s closure) and `docs/tasks/orchestrator-gui-v2.4.0.md:801`,
`:850` all read, in one form or another:

> `` `git grep "<user>_"` over `docs/` → **3** occurrences in **2** files
> (`docs/plans/orchestrator-gui-v3-review.md` twice, `docs/tasks/acpgen-v2.3.0-review.md` once) ``

Measured at the reviewed commit (`git grep … f0a2d55 -- docs`), before this record's own rows add
more of the same string:

```
$ git grep -c "<user>_" f0a2d55 -- docs     → 1, 3, 4, 8   = 16 matching lines in 4 files
$ git grep -o "<user>_" f0a2d55 -- docs | wc -l  → 20      (the independent sessions counted 20)
$ grep -rn "mike_" docs/ | wc -l            → 3           (2 files, both named in the row)
```

The **3 in 2** is true of the account name itself, which is what those two files carry; it is false
of the pattern the rows quote, and the two files the rows name carry **no** occurrence of the
placeholder at all. The "quoted bare it returns **5** in **3** files" clause is stale for the same
reason in the other direction: the same commit that introduced the placeholder redacted the two bare
quotations, so the bare count is now 3 in 2. A reader who runs the row's own command gets 20 in 4,
and a reader who runs the pattern the thirteenth review suggested (`Users[\\/]<user>_`) gets 0.
The independent tester (`T14-03`) and the documentalist (`DC-14-01`) measured the same thing; the
figure is not stable across rounds either, because each round that states it writes more of it.

**Fix.** State the count as a measurement of the account name in its redacted form — "the account
name, redacted here, occurs 3 times in 2 files, one line each in `…v3-review.md` and
`…acpgen-v2.3.0-review.md`" — and drop a `git grep` that cannot return it, or print the substitution
rule beside the command. Correct the stale 5-in-3 clause in §5.13, or drop it.

**`RG-68` — Low. The reconcile round's own run set is counted as one in two carriers and as three in
five, and a reader cannot tell how many discovers its zero-residue claim rests on.**

`docs/releases/v2.4.0.md:122-123`:

> "… measured after every full discover this document counts — **three** at the thirteenth-review fix
> round and **one** at the reconciled tree — the tree holds **0** trees, **0** files and **0** bytes …"

and `docs/tasks/orchestrator-gui-v2.4.0.md:268` (validate checklist item 2):

> "at the tree these carriers describe (`e669edf`): `Ran 2016 tests` … in **one run** of the
> reconcile round, 187.996 s (§24.2)."

against `docs/releases/v2.4.0.md:47` ("exit 0 in **three runs of this session**"), `:149` ("**2016
items** in **three full discovers** at the reconciled tree"), `docs/tasks/orchestrator-gui-v2.4.0.md:93`
("exit 0 in **three runs** of the reconcile round (187.996 s, 211.905 s and 203.376 s …)"), `:881`
(§24.2, the same three) and `docs/tasks/run-b4123a8825d5-decisions.md:1594` ("**three green of
three** at this tree"). `RG-62`'s class, one round later: the sentence that says what the residue
claim was measured after counts one where the rest of the carriers count three.

**Fix.** One census in all seven places. If the intent is register §5.16's reading — one run at
`e669edf` and two after the carrier edits at the tree committed here — say that in the release's
Limitations and in item 2, and attribute the two runs to the tree they ran on in `:47`, `:149`,
§4 and §24.2.

**`RG-69` — Low. The note's figures row attaches `Ran 2011 tests` to `9286db3`, which loads 2009,
and `Ran 2009 tests` with §21.2's five timings to `5bf8a24`, which loads 1972.**

`docs/tasks/orchestrator-gui-v2.4.0.md:93`:

> "… five of five at `9286db3` (`Ran 2011 tests`); … five green of five at `5bf8a24` (`Ran 2009
> tests`, 184.691 s and 187.441 s as a concurrent pair, then 177.003 s, 177.261 s and 173.457 s,
> §21.2); …"

Measured by counting items at the commit the row names:

```
$ for c in 5bf8a24 6c5d06c 9286db3 fd7388c; do git grep -h -c "def test_" $c -- tests | awk -F: '{s+=$NF} END{print s}'; done
1972   2011   2009   2012
```

So `9286db3` is **2009** and `5bf8a24` is **1972**; the 2011 belongs to `6c5d06c`/`e233c28`, and the
five timings belong to the round the register's §5.11 measures at 2009. The row was rewritten in
`f0a2d55` to describe the reconciled tree, and these two attributions came in with it; the register
and every other note section carry the measured pair, so the note's own §4 contradicts its sources.
`5bf8a24`'s real figure is not printed anywhere in the row.

**Fix.** `2009` at `9286db3`, `1972` at `5bf8a24`, and the five timings on the commit that measured
them.

**`RG-70` — Low. Register §1.17 carries six decision rows duplicated verbatim from §1.2, and the
header's own counting rule does not produce the figure it prints.**

`docs/tasks/run-b4123a8825d5-decisions.md:371-376` are byte-identical to `:109-114` (`RD-96` …
`RD-101`, the implement step's first decisions), sitting between `RD-206` and `RD-207` under
`### 1.17 Decisions taken at the tenth review`:

```
$ sed -n '109,114p' … | diff - <(sed -n '371,376p' …)   → identical
$ awk 'NR>=361&&NR<=380' …                              → rows 365-369 and 371-376 follow blank lines
                                                          at 364 and 370, with no header or delimiter
```

Two consequences, both measurable. The tenth review is credited with six decisions it did not take.
And the header's rule fails: `:57` reads "**191** `RD-*` rows … counting **row ids only** — a line
that opens with the id as its row key", while **197** lines open with an `RD-` id and **262** with an
`RS-` one; 191 and 175 are the **distinct** counts, which the same row prints only for the
"anywhere" reading. §5.16 gets it right ("**191** distinct `RD-` rows at line start").

**Fix.** Delete the duplicated block, restore the table's header and delimiter so `RD-202`…`RD-210`
render as a table, and say "distinct row ids" in `:57`.

**`RG-71` — Low. The moved authority blob's abbreviation is not a suffix of the digest it
abbreviates, in twelve places across four carriers.**

`git show HEAD:old_spec/acpgen_and_monitor.spec | sha256sum` →
`950124c71a8bb6c69d38c2874cad706670440f1057318e1d76ae6c6bff86e1e2`. Its last four hex are `e1e2`
and its last six `86e1e2`. The carriers print `950124c7…86e2` **12** times —
`CHANGELOG.md:96`, `docs/releases/v2.4.0.md:55`, `docs/tasks/orchestrator-gui-v2.4.0.md:102, 271,
872, 886, 894`, `docs/tasks/run-b4123a8825d5-decisions.md:53, 483, 1169, 1227, 1600` — and `86e2`
occurs nowhere in the digest. The sibling elisions in the same files are true suffixes
(`1f721272…5420`, `efceb487…c49ea`), and the full digest is printed correctly in `pins.py:28` and in
the register's header, so only the abbreviations are wrong.

**Fix.** `950124c7…e1e2` in the twelve places.

**`RG-72` — Low. The merge's product files are counted as three in three carriers and as four in
four, and the diff brings four.**

`git diff --name-only fd7388c e669edf -- orchestration acpgen achat` →
`orchestration/{__main__,backends,delivery,pins}.py`, four files. The carriers say:

| Says three | Says four |
| --- | --- |
| `docs/tasks/orchestrator-gui-v2.4.0.md:859` ("three `orchestration/` files outside the console tier") | `docs/tasks/orchestrator-gui-v2.4.0.md:897` (§24.3, "the merged branch's four product files") |
| `docs/tasks/orchestrator-gui-v2.4.0.md:874` (§24.1 row: "three product files outside the console tier") | `docs/tasks/run-b4123a8825d5-decisions.md:1171` (`RS-236`, "four product files") |
| `docs/tasks/run-b4123a8825d5-decisions.md:472` (§1.22: "three `orchestration/` files outside the console tier") | `docs/tasks/run-b4123a8825d5-decisions.md:1601` (§5.16, "the four product files the merge brings") |
| | `RD-249` (`:482`): "the only product files the merge brings are `orchestration/{__main__,backends,delivery,pins}.py`" |

`RD-253` carries the reading that reconciles them — "three of the four product files the merge brings
are **executed**" — which is why the sentence that counts files reads three in three places.

**Fix.** Four, or "three executed of the four" where that is what is meant.

**`RG-73` — Low. Two links in the plan of record are written root-relative inside `docs/plans/` and
do not resolve.**

`docs/plans/run-b4123a8825d5-plan.md:37` links `docs/tasks/run-b4123a8825d5-decisions.md` and `:38`
`docs/plans/run-b4123a8825d5-plan-review.md`; from that directory they resolve to
`docs/plans/docs/…`, which does not exist (`ls docs/plans/docs` → `No such file or directory`), while
both targets exist at the paths named. Every other link and anchor in the ten carriers this round
checked resolves.

**Fix.** `../tasks/run-b4123a8825d5-decisions.md` and `run-b4123a8825d5-plan-review.md`.

### Advisories, not returned as defects

| Observation | Why it is not a defect |
| --- | --- |
| `RG-45` occurs 6 times in the register and **0** times in the note, whose §19 accounts for `RG-41`…`RG-44` only | `RD-190` records `RG-45` as **repaired in the review commit rather than returned**, so a note that lists the round's returned findings is not wrong to omit it; recorded as `RS-240`'s second limb instead |
| two "see" pointers lead to sections that do not carry the material: `docs/tasks/orchestrator-gui-v2.4.0.md:29` (`W5` "see §10", where neither `W5` nor `W6` is mentioned) and the register `:1354` ("§5.9", where the five runs are §5.7's own row) | the material is present in the file and one section away; recorded in `RS-240`, not returned |
| `RS-73`'s §2.2 row reads "`SO_PEERCRED` is required before a request byte" while `RS-106` and plan §4.3 record that no such check ships | the same file states the absence one section later and the row's own clause ends "which is inert here"; the ITSO's `IS-14-10` is recorded in `RS-245` |
| the `deliver-stale-*` family has grown to **1078** roots / 24 768 files / 2 340 445 B against the carriers' dated 1008 / 22 790 / 2 153 752, and one 7-item run of that module adds **+2** | the carriers say "at this census" and name their commit; `RS-230` is open with an owner and the growth is recorded in `RS-250` |
| `tests/test_orchestration_delivery{,_stale}` cannot be imported when named alone from `tests/` (`ModuleNotFoundError: orchestration`); under `discover` they resolve | pre-existing, outside this round's diff (`RS-194`'s class); it changes no count reported here |
| clause coverage is not re-derived here | reported as the carriers state it, 55 behavioural + 5 refusal-rendered + 3 deferred of 63 (`RS-88`); the documentalist re-derived the 63 live ids and the four withdrawn ones and they agree |
| no browser, rendered pixel, contrast, focus traversal or AT pass (`BLK-WEB-RENDER`, `RS-04`); no real `AF_UNIX` bind (`RS-72`); no `0600`/`0700` enforcement evidence (`RS-02`); no container (`RS-01`); no live Ollama (`RS-86`); the KEV primary feed refused automated access again (`RS-197`) | standing limitations, unchanged by this round |

## 5. The round's census, stated per session

| Session | Full discovers at `f0a2d55` | Result |
| --- | --- | --- |
| Project Lead (this record) | 1 | `Ran 2016 tests in 189.634s`, `OK (skipped=11)`, exit 0 |
| `tester` (independent) | 1 | `Ran 2016 tests in 194.615s`, `OK (skipped=11)`, exit 0 |
| `itso` (independent) | 0 | did not run the suite; `Ran 23` on the two static/manifest guards, `OK` |
| `documentalist` (independent) | 0 | did not run the suite; the named seven `Ran 146`, `OK` |
| **Aggregate** | **2** | **2 green of 2**, both at 2016 items with 11 skips. Stated as a census and never as an identity; the reconcile round's own three runs (`§5.16`) are a different set and are not merged with these two (`RD-240`) |

## 6. Reservations opened

Owner and reopen condition in the register, §2.40:

| # | Subject | Source |
| --- | --- | --- |
| `RS-237` | the account-name census quotes a command that returns 16 matching lines / 20 occurrences in 4 files for a stated 3 in 2, and names two files that carry none of the pattern | **`RG-67` returned as the defect** (tester `T14-03`, documentalist `DC-14-01`) |
| `RS-238` | the reconcile round's run set is counted as one in the release's Limitations and in the note's validate checklist, and as three in five other places | **`RG-68` returned as the defect** (tester `T14-01`, documentalist `DC-14-05`, `DC-14-07`) |
| `RS-239` | the note's §4 figures row attributes `Ran 2011` to `9286db3` (2009) and `Ran 2009` with §21.2's timings to `5bf8a24` (1972) | **`RG-69` returned as the defect** (documentalist `DC-14-02`) |
| `RS-240` | §1.17 carries six decision rows duplicated from §1.2 and has lost its table header, and the header's "row ids only" rule prints 191 where 197 row ids exist; `RG-45` reaches no note section | **`RG-70` returned as the defect** (documentalist `DC-14-03`, `DC-14-04`, `DC-14-10`) |
| `RS-241` | the moved authority blob's abbreviation `…86e2` is not a suffix of `…bff86e1e2`, in twelve places | **`RG-71` returned as the defect** (tester `T14-02`, documentalist `DC-14-06`) |
| `RS-242` | the merge's product files are counted as three in three carriers and four in four | **`RG-72` returned as the defect** |
| `RS-243` | two links in the plan of record resolve to `docs/plans/docs/…` and 404 | **`RG-73` returned as the defect** (documentalist `DC-14-08`) |
| `RS-244` | `R-A-56` accepts a third consecutive refused `review`/`validate` in `dev` and the next step's prompt forbids failing on those findings, a security verdict included | itso `IS-14-01`; the authority is another task's, so a reservation class and not a defect of this run. Owner `itso` + `developer` |
| `RS-245` | the write service binds its endpoint and only then `chmod`s it `0o600`, and no peer-uid check ships (`SO_PEERCRED` 0 hits) | itso `IS-14-02`, `IS-14-10`; extends `RS-73` / `RS-106`. Owner `developer` + `itso` |
| `RS-246` | `CVE-2026-133949` (9.3 Critical, `pip < 26.2.2`) is still pinned by `requirements.lock:18`, and the compromised bundle measures present in the venv | itso `IS-14-03`; extends `RS-207`; the release verdict owed at the new blob stays `rs-234`'s subject |
| `RS-247` | `pyproject.toml`'s `setuptools>=84.1.0` floor resolves `84.2.1`, the version `CVE-2026-145817` names, with no fixed release to pin | itso `IS-14-04` |
| `RS-248` | the served read tier imports the write service module (`from .. import bridge`), so `R-OG-14.1`'s isolation is a source-scan property and not a process boundary | itso `IS-14-06` |
| `RS-249` | the service token's mint commits in its own transaction before the mutation transaction that spends it, so a failed mutation leaves an inert live token row | itso `IS-14-07` |
| `RS-250` | the OS account name remains in three tracked documents outside this run's scope, and the `deliver-stale-*` population grew to 1078 roots / 24 768 files / 2 340 445 B | itso `IS-14-08`; the tester's and this record's `%TEMP%` censuses; extends `RS-206` and `RS-230` |

Confirmed still open and unchanged: `RS-14` (`WITHHELD`, now owed at the new blob as `RS-234`),
`RS-230`, `RS-231`, `RS-236` (closed for the tester and ITSO dimensions by this round's independent
verdicts and not by mine alone), `RS-141`, `RS-197`. Discharged here, on the implement step's own
record and my re-measurement: `RS-226`…`RS-229` and `RS-232`, each closed by the row that named it
and each re-proved above.

## 7. Verification contributions for the task-note owner

**Tester (independent session, `f0a2d55`).** *PASS-WITH-FINDINGS on the increments.* `W0` pass (26-row
pattern `ROUTE_TABLE`: 17 API, 7 pages, 2 assets, every page resolving); `W1` pass (`PUBLIC_NAMES`
14, `db` not an attribute, `/api/runs` id set equal to the store's, `/api/profiles` 11 = `agents/*.md`
11); `W2` pass (7 documents, one `<h1>` equal to `<title>`, one `<nav aria-label="Main">`, one
`aria-current`, no `<form>`, no inline script, the toggle and the live region on exactly the three
polling routes and on none of the other four); `W3` pass (all **11** profile bodies byte-identical,
non-safe methods `405` with the row's own `Allow: HEAD, GET`, origin decided before method); `W4`
pass (7 cards, one constant 8-character mask, no `type="password"`, no replace/save/remove control,
five refusal rows in the specified order, one `14.5` row on `/`); `W5` pass in-process (129 items
`OK`, `AF_UNIX False` measured); `W6` pass in-process and live (`503`, five headers and one
`Error: ` line on all three mutating rows, foreign `Origin` `403`, host-generated `400`/`403` carrying
the header set); `W7` pass-with-defects (`T14-01`…`T14-03`). Gate: `Ran 2016`, `OK (skipped=11)`;
guard set `Ran 197`, `OK`, `skipped=0`; named seven `Ran 146`; eight modules 320; `PENDING` empty with
23 modules on disk; `--root <absent>` exit 1 with one `Error: ` line and nothing created; `docker` 0;
`orchestration/web/` and `acpgen/` byte-identical to `9286db3`; blobs and pin as recorded above.

**ITSO (independent session, `f0a2d55`).** *Pass-with-findings*; release verdict **`WITHHELD`**,
re-issued at `950124c7…e1e2` / 4589 because `CVE-2026-133949` is pinned and unresolved, because two
findings on the service's endpoint have no disposition, and because the KEV primary feed refused
automated access. No control weakened: the read opener (`mode=ro` URI, `PRAGMA query_only`, busy
timeout 250, no sidecar, create refused), the fourteen public names, redaction on **both** limbs with
the key/shape sets derived at both blobs (`SECRET_KEYS=9`, `SHAPES=8`), the masked stderr line and
sanitised access line with no client byte in a log, `_safe_component` before any open, loopback
authority, `Host`/`Origin` before routing, five headers on 18 of 18 raw cases including `501`, `431`
and `400`, token custody with the spend, the mutation and the `audit` row in one transaction,
`O_EXCL` archives, the dry run byte-identical with no lock, launch argv/`cwd`/`DEVNULL`/minimal
environment, and path containment — all re-read and most re-measured. Findings `IS-14-01`…
`IS-14-10`; `CVE-2026-119170` open against the interpreter and not proved inert; the KEV limb
unconsulted for the tenth round.

**Documentalist (independent session, `f0a2d55`).** *Fail on eleven carrier rows, five of which this
record returns as defects and six of which it does not.* Confirmed sound by measurement: the
publication boundary (no merge into the default branch, no tag, no `v2.4.0` branch, and the release
saying so), the blob pin, the clause arithmetic (63 live + 4 withdrawn, 55 / 5 / 3 with every id
present in its bucket, no percentage, no `63/63` as coverage, no `BLK-` row carrying a conformance
word), the eight-module census, the named seven, the item chain
`1994 → 1995 → 1997 → 2001 → 2004 → 2009 → 2011 → 2012 → 2016`, the register census at six code
points, the design registry rows and the 55-row checklist. Returned: `DC-14-01`, `DC-14-02`,
`DC-14-03` (as `RG-67`, `RG-69`, `RG-70`), and `DC-14-05`/`DC-14-06`/`DC-14-07`/`DC-14-08` (as
`RG-68`, `RG-71`, `RG-73`). Not returned, with reasons in §4's advisories: `DC-14-09`, `DC-14-10`,
`DC-14-11`.

**This record.** Gate rows §5.17; decisions `RD-254`…`RD-263`; reservations `RS-237`…`RS-250`.

## 8. What this review did not measure

- **One full discover only.** No second run and no concurrent pair of my own; the round's aggregate
  census (§5) is two runs across two sessions, both green.
- **No plant of my own beyond the two `_survivor_label` reads.** The three `RG-64` plants, the crawl,
  the page matrix, the seam's branches, the `503` limb and the refusal-row rendering are taken green
  from the suite and from the independent sessions' runs, not re-derived item by item.
- **`orchestration/` is byte-identical to `9286db3`**, so no product behaviour was re-reviewed here;
  the four product files the merge brings are another task's and are exercised only through the
  discover that loads them.
- **No `spec/` or `old_spec/` write** and no re-derivation of the clause map; coverage is reported as
  the carriers state it, with the documentalist's independent count of the 63 live ids.
- **No browser, rendered pixel, contrast, focus traversal or assistive-technology pass; no real
  `AF_UNIX` bind; no `0600`/`0700` enforcement evidence; no container; no live Ollama; no KEV
  consultation.**
- **The merge's own behaviour** (`R-A-56`'s forced continuation) is read, not exercised by me: no run
  of mine reached three returns.
