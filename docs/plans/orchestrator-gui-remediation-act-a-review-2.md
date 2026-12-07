# Implementation review (second pass) — act A of the orchestrator-GUI remediation plan

| Key | Value |
| --- | --- |
| Step | **review**, read-only over the implementation. Written by the primary thread; the implementation under review is act A (`R-5`) of [`orchestrator-gui-remediation-plan.md`](orchestrator-gui-remediation-plan.md) revision v4, **as corrected after the first review**, plus commits `fbefeb3`, `18774c6`, `e16bc7e`. |
| Previous review | [`orchestrator-gui-remediation-act-a-review.md`](orchestrator-gui-remediation-act-a-review.md), committed at `01ff0fb`, verdict `REVIEW-REJECT` on blocking `SEC-A-01` and `SEC-A-07`. |
| Reviewed range | `5b4e5b0..e16bc7ebc880a9739286425874cb65c0601707ab`, branch `task/acpgen-v2.3.0`, tree clean before and after (`git status --porcelain` empty). Eleven commits: `4465c30` `A1` text · `da711c3` `A2` pin · `97a0653` `A3` correction · `7422517` `A4` pin · `b7f19d8` `A5` second correction · `62481f3` `A6` pin · `f8572b6` `A7` gate record · `01ff0fb` the first review · `fbefeb3` `A8` record correction · `18774c6` `B1` withdrawal · `e16bc7e` `B2` its pin, carriers and record. |
| Reviewed authority blob | `spec/acpgen_and_monitor.spec`, `sha256` `58cd2caf42d2d87e8cf5cdf1e477c30d2520194d3f840498418d37cd13a469aa`, **3733** lines, at `18774c6`, at `e16bc7e` and on disk. Previous pin `fd7cd8ad…` / 3728 at `b7f19d8`; base `c607f6d6…` / 3498 at `5b4e5b0`. |
| Diff | 9 paths, **+898 / −27**: the authority, `tests/test_spec_blob_pin.py`, `tests/test_spec_truthup.py`, `docs/releases/v2.3.0.md`, `docs/tasks/acpgen-v2.3.0-closure.md`, `spec/orchestrator_gui.md`, `spec/orchestrator_gui.fr.md`, `CHANGELOG.md`, plus this round's predecessor `docs/plans/orchestrator-gui-remediation-act-a-review.md` (added by `01ff0fb`, the review artefact and not act A's write). Nothing under `orchestration/`, `acpgen/`, `achat/`, `achat_web/`, `agents/`, `pyproject.toml`, and **no byte** under `spec/achat-web.spec`. |
| Independent inputs | two generic subagents, each given its role id, its worktree, its scoped assignment and its exact profile path, each instructed to read `AGENTS.md` and then `agents/<id>.md` before acting, working read-only: **`tester`** (`agents/tester.md`, acceptance verification) and **`itso`** (`agents/itso.md`, security review). Both re-confirmed the tree clean and the blob unmoved. Their contributions are reproduced in §3 and §4 under their own ids. |
| Verdict | **`REVIEW-REJECT`**. The first review's two blocking findings are **closed in fact** — `SEC-A-01` by the withdrawal, `SEC-A-07` by the restoration — and the withdrawal is the fail-closed course the plan demands. What blocks now is narrower and was **created by the withdrawal**: the `SE-2` record's own cells still assert the re-issue its narrative says was withdrawn, in all three carriers (`SEC-A-24`, the `itso`'s blocking finding, upheld here), and `R-A-34` — one of the twelve texts act A lands — carries an own-`*Check:*` that reads false at the blob act A pins (`T-02`). Three further record defects are material and five classes of advisory are carried with owners. |

---

## 1. What I reproduced, command by command

Read-only; `PY = ./.venv/Scripts/python.exe -B` (CPython 3.14.7, win64, `Windows-11-10.0.26300-SP0`), WSL2 bash over `/mnt/c`.

| Claim under review | Reproduced | Evidence |
| --- | --- | --- |
| the withdrawal restores the cell **byte-identically** | **yes** | `git diff 5b4e5b0..HEAD -- spec/acpgen_and_monitor.spec` has **no** changed line at `:1082`; the only `\|` rows the `b7f19d8..18774c6` diff touches are one `−` and one `+` of `Expiry (UTC)` |
| the six fields are equal across the three carriers | **yes** | field-table extraction over the authority, `docs/releases/v2.3.0.md` §6.1 and the note §12.1: 6 / 6 / 6 fields, `equal3 = YES` for every one; `Expiry (UTC)` reads `` `2027-02-06T00:00:00Z` - re-issued at the landing that writes this cell…`` in all three |
| `a0354c3` is the recorded decision that set the instant | **yes** | `git show a0354c3:spec/acpgen_and_monitor.spec \| sha256sum` → `2df8299c…`, `wc -l` → `3304`; that blob carries `2027-02-06T00:00:00Z` |
| `24ccdaf` fired earlier event (b) | **yes, every limb** | it is the **first** authority write after `a0354c3` (`git log` over the path: `a0354c3` 00:20:07 → `24ccdaf` 12:56:37 → `af15a06` 13:03:12); it lands `### 11.5` (`git show 24ccdaf … \| grep '^+### '` → one heading) and exactly **7** `**R-A-nn (` items (`-20 -21 -23 -24 -25 -26 -27`); neither `24ccdaf` nor `af15a06` edits `R-A-12`/`-13`/`-14` (0 `+`/`−` lines each) |
| `IS-SEC-11` reads true again | **yes** | `grep -c '2027-02-06T00:00:00Z'` → **1** (was 0 from `4465c30`), `grep -c '2027-03-06T00:00:00Z'` → **1**; `IS-SEC-10`'s pair → **1 / 1** |
| `SEC-A-19` closed for the self-contradiction | **yes** | the shipped blob re-measured `2df8299c…` / `3304`, and it carries `2027-02-06T00:00:00Z`; §6.1 again agrees with `:6`, `:13`, `:378` |
| guard set `Ran 189`, `OK` | **yes** | `cd tests && … -m unittest test_spec_blob_pin test_static_scans test_design_checklist test_design_asbuilt test_release_docs test_spec_truthup` → `Ran 189 tests in 2.176s / OK` |
| full suite `Ran 1566`, `OK (skipped=11)` | **yes** | `… -m unittest discover -s . -p "test_*.py" -t .` → `Ran 1566 tests in 66.659s / OK (skipped=11)` |
| per-module census `28/12/46/28/21/54` | **yes** | one run per module → 28, 12, 46, 28, 21, 54; sum 189 |
| parity `34 == 34` and `S1` reaching `S1-27` | **yes** | 34 `^\*\*R-A-\d\d (` items, 34 `^*Check:*`, 34 uppercase keywords, 27 `^\d+\. \*\*S1-` markers |
| `PINNED_COMMIT` names the **text** commit | **yes** | `tests/test_spec_blob_pin.py:184` → `18774c64…`; that commit carries the authority **alone** (`git show --name-only --format='' 18774c6` → one path); the pin rides `e16bc7e` |
| the pin constants and the blob agree | **yes** | `58cd2caf…` / `3733` in the module, at `18774c6`, at `e16bc7e`, on disk |
| `18774c6` mints no id and adds no keyword | **yes** | `git show 18774c6 -- spec/…` adds 0 `**R-A-nn (` lines and 0 `SHALL`/`MUST`/`SHOULD`/`MAY` |
| `git diff --name-status b7f19d8 18774c6` "names one path, the authority" | **no — five paths** | `CHANGELOG.md`, `docs/plans/orchestrator-gui-remediation-act-a-review.md`, `docs/tasks/acpgen-v2.3.0-closure.md`, `spec/acpgen_and_monitor.spec`, `tests/test_spec_blob_pin.py` — `AR2-01` |
| the `SEC-A-*` identifiers "occur in three" files | **no — four** | `grep -rl 'SEC-A-[0-9]'` → the first review, `docs/releases/v2.3.0.md`, the note, `CHANGELOG.md` — `AR2-03` |
| `AC-R34` limb 3's census of intervening writes | **no — seven, not six** | `git log --reverse --format='%h %cI' a0354c3..18774c6 -- spec/…` → `24ccdaf`, `af15a06`, `7240750`, `5668747`, **`4465c30`**, `97a0653`, `b7f19d8`; the record names four plus "two act-A writes" — `AR2-02`, `T-07`, `SEC-A-26` |
| the `SEC-A-19` row's `8 + 5 + 1` split reconciles with its "thirteen cells" | **no** | `:373` is in the eight but names no `2df8299c`; `:381` is in the thirteen and in no split group; `grep -n '2df8299c' docs/releases/v2.3.0.md` → 15 lines, of which `:658`/`:663` are the new narrative's own — `AR2-04` |
| the note's `AC-12` token row still reproduces | **no** | the row prints `R-A-14` 7, `SE-2` 22, `SE-1` 16; measured **8 / 27 / 17** — the row went stale at `fbefeb3` and `e16bc7e` — `T-04` |

**What I could not reproduce, and did not take on report.** The three gate verdicts (`spec gate ADMIT` at `fd7cd8ad…`, `ITSO WITHHELD`, design gate `ADMIT` the text / `WITHHOLD` the behaviour) and their `SG-*` / `SEC-*` / `DG-*` sets are still session claims with no carrier: `grep -rl 'SG-A\|DG-0'` → one file, the record itself. Both independent sessions reached the same conclusion. The record now says so in its own words, which closes the first review's `F6` as a disclosure and not as evidence.

---

## 2. Reconciliation — what is blocking, what is material

| Finding | Source | Severity as ruled here | Why |
| --- | --- | --- | --- |
| `SEC-A-24` | `itso` | **BLOCKING** | At the landing blob the `SE-2` record's `Expiry (UTC)` cell (`:1082`) still reads "*re-issued at the landing that writes this cell … so the re-issue adds a bound instead of inheriting one. The landing that writes this cell is consumed by it*", and `Expiry, earlier event` (`:1083`) still reads "*the landing that carries this re-issue is consumed and does not count*", while the paragraph three lines below says the re-issue "*is withdrawn rather than made*". The pair was **consistent at `5b4e5b0`**, where the paragraph foretold the re-issue the cell described; the withdrawal made the cell describe an act that did not happen. The cells are the corpus `AC-27` compares and the operand `IS-SEC-10`/`IS-SEC-11` grep, so a reader or a check that reads them alone concludes `SE-2` **was** re-issued and is bounded to `2027-02-06` — a fail-open reading of an acceptance the same record says is `EXPIRED`. In **three** carriers. |
| `T-02` | `tester` | **BLOCKING for act A's landing**, material for act A's write | `R-A-34` — one of the twelve texts act A lands — obliges a consultation record "*in `docs/tasks/acpgen-v2.3.0-closure.md` §12, one row per source … carrying the source's name, its URL, its UTC stamp and its result; a source that refuses automated access is recorded `REFUSED`*", plus the in-range table, and its own `*Check:*` asserts exactly that. Measured at HEAD: `grep -cE '^\| .*https?://' docs/tasks/acpgen-v2.3.0-closure.md` → **0**, `grep -c 'REFUSED'` → **0**, and the note itself states the in-range table does not exist. The clause therefore landed with its own check reading false, and the exemption limb ("a dated consultation that already exists is cited by its catalogue version and its stamp") is not taken either. It is closable **offline and inside act A's paths**: three sources refused access in this very cycle and a `REFUSED` row is what the clause asks for. |
| `AR2-01` | this review | **MATERIAL** | The record's closing evidence for `SEC-A-07`'s path limb cites `git diff --name-status b7f19d8 18774c6` as naming "one path, the authority"; it names **five**. The conclusion (`spec/achat-web.spec` untouched) is true, but the probe printed beside it does not return it — the right probe is `git show --name-only --format='' 18774c6`, which the same record uses correctly two rows above. |
| `T-01` | `tester` | **MATERIAL, and closed at `e16bc7e`** | At `18774c6` the authority carries `2027-02-06` while both carriers still carry `2027-02-20`, so the guard set is red on **two** tests (the pin **and** `test_se2_is_field_wise_equal_in_the_three_carriers`), not the one the record declares. `A1` respected the plan's "three carriers move in one landing"; the `B1`/`B2` pair does not. Green again at `e16bc7e`, so no open defect — recorded because the record's own journal understates the redness at `B1`. |
| `T-03` / `SEC-A-25` | `tester`, `itso` (independently) | **MATERIAL** | `IS-SEC-10` and `IS-SEC-11` have **no executing bearer**: `grep -rn 'IS-SEC-11\|2027-02-06' tests/*.py` → comment lines only. The tester proved it by plant — moving all three carriers to the wrong instant and re-pointing the pin leaves `Ran 189 / OK (skipped=2)` while the grep reads `0`. That is the exact mechanism that let `SEC-A-07` stay invisible for six commits, and the restoration is protected by no test. |
| `AR2-05` | this review | **MATERIAL, and it constrains the fix** | Closing `SEC-A-24` runs into a collision neither contributor names: `IS-SEC-10`'s two greps — `grep -c 'consumed and does not count'` → 1 and `grep -c 'write under the authority'` → 1 — both target **line `:1083`**, the cell whose wording must change. A fix that drops either phrase reddens a check in `spec/achat-web.spec`, a pinned component spec **outside** act A's path set and under another owner's verdict. The course that needs no such authorisation is to keep both phrases and re-scope the referent in place ("the landing that records this instant, `a0354c3`, is consumed by its own write"), so `IS-SEC-10` stays green. |
| `AR2-02` = `T-07` = `SEC-A-26` | three sessions, independently | **ADVISORY** | `AC-R34` limb 3 enumerates 7 intervening authority writes as 6. The limb is red either way, so the conclusion is unmoved; the enumeration is what is wrong. |
| `T-05` | `tester` | **ADVISORY** | The approved plan still attributes the firing event to `af15a06` (6 mentions) and states that `24ccdaf` "fires nothing" — the authority now says the opposite. Plan and authority assert opposite facts about one security event; the record names only the authority and `CHANGELOG.md` as corrected. Act B's re-base owns the plan. |
| `T-08` / `SEC-A-28` | `tester`, `itso` | **ADVISORY** | The claim that `24ccdaf` "widens this file's security clause set by landing `### 11.5` and its seven clauses" holds under the **content** reading only: `### 11.5` is not among the nine `DECLARED_HEADINGS` locators, so the pinned set and the text's set differ — now load-bearing, because `24ccdaf`'s widening is what fires `SE-2`'s expiry. The first review's `F3`, sharpened. |
| `T-09` | `tester` | **ADVISORY** | The withdrawal pair is labelled `B1`/`B2` in the pin module's history and in the note's journal while the plan reserves `B` for act B. A reader can mistake them for act B commits, which are unapproved. |
| `AR2-03` = `SEC-A-27` | this review, `itso` | **ADVISORY** | The record's "the `SEC-A-*` ones in three" is stale by its own `B2` commit, which put `SEC-A-01`, `-07`, `-18`, `-19` into the release document. Four files, not three. `SG-*`/`DG-*` in one file: still true. |
| `AR2-04` = `T-06` | this review, `tester` | **ADVISORY** | `SEC-A-19`'s row enumerates "thirteen lines" and then splits them `8 + 5 + 1` over fourteen line numbers: `:373` belongs to no `2df8299c` cell and `:381` belongs to no group. The thirteen are right; the split is not. `T-06` independently measured 15 occurrences, of which the two extras are the narrative's own truthful mentions. |
| `T-04` | `tester` | **ADVISORY** | The note's `AC-12` token row prints `R-A-14` 7, `SE-2` 22, `SE-1` 16; measured 8 / 27 / 17. The row says its figures "move when the block moves" and was then not re-measured. |
| `SEC-A-29`, `SEC-A-30` | `itso` | **ADVISORY, carried** | The approved plan still prices the re-issue as part of act A and lists no "withdraw" among `OD-18`'s three issues, so the landed object is narrower than the approved object — a fact act B's approver must read as such. And no consultation record names blob `58cd2caf…` / 3733, which is why the verdict is `WITHHELD` at that blob. |
| `T-11` | `tester` | **ADVISORY, not act A's** | `spec/achat-web.spec:539`/`:875` expect `grep -c '^### 11\.'` → 4; it reads 5 — and already read 5 at `5b4e5b0`, because `### 11.5` entered at `24ccdaf`. A stale check inside the same pinned component spec, same family as `SEC-A-07`. |

**Where the two sessions disagree, and the ruling.** The tester returns `TEST-PASS` with two closing conditions for the landing; the ITSO returns `ITSO-WITHHELD` with one blocking finding. They measure different objects — act A's declared acceptance criteria, which hold, and whether a security acceptance may be read as it stands, which it may not. The step's outcome is `ok=false`.

**The counter-reading I weighed and did not adopt.** `SEC-A-24` can be argued down: the paragraph under the record pins the referent explicitly ("the cell keeps the instant a recorded decision set (`a0354c3` … which wrote it and is consumed by its own write)"), and the cells are byte-identical to the shipped blob's, so nothing new was written — the text was *restored*. I did not adopt it because at `5b4e5b0` that same cell was consistent with the paragraph that followed it, and the withdrawal is what made the two disagree; because the cells, not the paragraph, are what `AC-27` compares and what `IS-SEC-10`/`IS-SEC-11` grep; and because the error runs fail-open on a security acceptance. The security dimension is the `itso`'s to gate, and its closing act — one text-only authority write plus the two carriers moved in the same landing — is available inside act A's existing approval, mints no id, and needs no operator decision.

---

## 3. `tester` — independent acceptance verification (reproduced)

**Reviewed commit:** `e16bc7e`. **Environment:** CPython 3.14.7 (MSC v.1944 64-bit), `Windows-11-10.0.26300-SP0`, SQLite 3.50.4; plants ran in `/tmp/acka`, a clone of the worktree, driven through a `GIT_DIR` shim because Windows `git` refuses a `//wsl.localhost/…` repository and two assertions degrade in a bare clone at *every* commit, including `5b4e5b0`.

**Verdict: `TEST-PASS`**, with `T-02` and `T-03` named as conditions that must close before act A's landing.

### Rows it reproduced (extract)

| Row or requirement | Status | Evidence |
| --- | --- | --- |
| `R-5` path set, whole range | Pass, one extra path | 9 paths, `+898/−27`; the extra is this round's predecessor review document, not act A's write |
| per-commit file sets | Pass | `4465c30` 8 paths · each pin alone · `97a0653`/`b7f19d8`/`18774c6` the spec alone · `e16bc7e` 4 paths |
| blob journal, per commit | Pass | `c607f6d6…`/3498 · `facba013…`/3704 · `17287ba7…`/3715 · `fd7cd8ad…`/3728 · `58cd2caf…`/3733, on disk too |
| red at the text commit, green at its pin | Pass | in the clone: `4465c30` `FAILED(1)` · `da711c3` `OK` · `97a0653` `FAILED(1)` · `7422517` `OK` · `b7f19d8` `FAILED(1)` · `62481f3` `OK` · `18774c6` `FAILED(2)` · `e16bc7e` `OK` |
| guard set, per module, at HEAD **and** at base | Pass | `28/12/46/28/21/54` = 189 both sides, every delta 0 |
| full suite, base and landing | Pass | `Ran 1566 / OK (skipped=11)` both sides |
| `AC-R09` — parity, blocks `10/5/4`, `DECLARED_HEADINGS` 9, id walk to `R-A-41`, held ids absent, `S1` to 27 | Pass | 34 / 34 / 34; blocks 10 / 5 / 4; nine authority locators, `set(found) == set(DECLARED)`; `R-A-16…-19`, `-22`, `-28`, `-29`, `-42` each `grep -c` → 0 |
| `AC-R32` — the plan prints all twelve | Pass | 8 mints with one `SHALL` and one `*Check:*` each, 4 `- **Amendment` bullets |
| `AC-R34` limbs 1 / 2 / 4 / 5 | Pass · moot · Pass · Pass | ordering holds on the instant in force; no signatory claimed; five fields byte-identical in all three carriers; one "neither live nor discharged" line per carrier |
| `AC-R34` limb 3 | Fail, as the record states | 7 intervening writes, of which the record names 6 |
| `AC-R27` | Partial | the three bars and the dated KEV row hold; the note's record limb is absent — `T-02` |
| plants — pin constant, `SHALL` promotion, one carrier moved, the `IS-SEC-11` instant | 3 of 4 redden as declared; the fourth reddens nothing | `FAILED(failures=2)`; `FAILED(failures=3)` with `35 != 34` and `## 21 … has 6 keywords for 5`; `FAILED(failures=1)` on the carrier equality alone; the `IS-SEC-11` plant leaves `Ran 189 / OK (skipped=2)` with the grep at `0` — `T-03` |

### Its findings

| Id | Severity | Statement |
| --- | --- | --- |
| `T-01` | MATERIAL, closed at `e16bc7e` | the `B1`/`B2` pair splits the three carriers, so `18774c6` is red on two tests rather than the declared one |
| `T-02` | MATERIAL, blocking for the landing | `R-A-34`'s own `*Check:*` reads false at the landing blob: no consultation rows, no `REFUSED` row, no in-range table |
| `T-03` | MATERIAL | `IS-SEC-10`/`IS-SEC-11` have no executing bearer, proved by plant |
| `T-04` | ADVISORY | the `AC-12` token row is stale: 8 / 27 / 17 measured against 7 / 22 / 16 printed |
| `T-05` | ADVISORY | the approved plan still says `af15a06` and that `24ccdaf` "fires nothing" |
| `T-06` | ADVISORY | "thirteen cells" vs 15 occurrences, the two extras being the narrative's own |
| `T-07` | ADVISORY | `AC-R34` limb 3's census omits `4465c30` |
| `T-08` | ADVISORY | `### 11.5` is not a pinned locator, so "the security clause set" has two definitions in one tree |
| `T-09` | ADVISORY | `B1`/`B2` read as act B commits |
| `T-10` | ADVISORY, informational | one path outside `R-5`'s eight moved: the review document itself |
| `T-11` | ADVISORY, not act A's | `spec/achat-web.spec` expects 4 `### 11.` headings, reads 5, and did at `5b4e5b0` too |

---

## 4. `itso` — independent security review (reproduced)

**Reviewed blob:** `58cd2caf…` / 3733 at `18774c6`, byte-identical at `e16bc7e`. **Verdict: `ITSO-WITHHELD`**, which gates the **landing** and not act A's approval.

### Controls

| Control | Status | Evidence |
| --- | --- | --- |
| blob pin binds a **blob**, constants true | Pass | `PINNED_COMMIT = 18774c6…`, `58cd2caf…`, `3733`, all three re-measured |
| pin names the text commit, not the pin commit | Pass | `git show --name-only --format='' 18774c6` → the authority alone |
| no verdict carried over; no gate claimed green | Pass | three verdicts named at `fd7cd8ad…`/3728, each said not to carry to `58cd2caf…`/3733 |
| the withdrawal is fail-closed and correctly grounded | Pass | plan §9's `OD-18` row lists "the re-issue made without a new decision of yours" and "a delegate signs it" under **N'autorise pas**; the write claims no signature and lifts nothing |
| earlier event (b) corrected to `24ccdaf` | Pass | all four limbs measured — see §1 |
| **the withdrawn state is internally consistent** | **Fail** | `SEC-A-24`: cells `:1082`/`:1083` still assert the re-issue, replicated at `docs/releases/v2.3.0.md:626` and note `:897` |
| `SE-2` unambiguously `EXPIRED` at the landing blob | **Fail** | two of six cells say it was re-issued; `grep -n 'writes this cell'` → `:1082`, `:1083` and no definition of the referent in the cells |
| `IS-SEC-11` closed | Pass (instance) | greps 1 / 1, `IS-SEC-10` 1 / 1, `spec/achat-web.spec` untouched |
| …and executed by a test | **Fail** | two hits under `tests/`, both comments |
| `SEC-A-19` closed | Pass | shipped blob `2df8299c…`/3304 carries the restored instant |
| twelve texts, parity, id walk unmoved | Pass | 34 / 34 / 34; `18774c6` mints 0 ids and adds 0 keywords |
| redaction of all 898 added lines | Pass | 0 secret values, 0 personal data, 0 external URLs; the digests and SHAs are mandated by the re-pin procedure and were ruled **not** findings |
| consultation §1 complete for this blob | Blocked | `SEC-A-30`: KEV, OSV and PSF refused; no record names `58cd2caf…`/3733 |

### Its findings

| Id | Severity | Statement | Closes by |
| --- | --- | --- | --- |
| `SEC-A-24` | **BLOCKING** | the `SE-2` record's cells still assert a re-issue the same record says was withdrawn, in three carriers; the present-tense referent of "the landing that writes this cell" is the withdrawal write, which did not re-issue | one text-only authority write making `:1082`/`:1083` state that the cell records the instant a recorded decision set at `a0354c3` and that event (b) fired at `24ccdaf`, with the two `AC-27` carriers moved in the same landing, plus a check that reddens when a cell asserts a re-issue no artefact records |
| `SEC-A-25` | MATERIAL | `IS-SEC-10`/`IS-SEC-11` predicate on an act that did not happen and are executed by no test | an executed bearer, one case in `test_release_docs` |
| `SEC-A-26` | ADVISORY | the limb-3 census names 6 of 7 intervening writes (`4465c30` omitted) | correct the enumeration |
| `SEC-A-27` | ADVISORY | `SEC-A-*` occur in four files, not three | correct the count |
| `SEC-A-28` | ADVISORY | `DECLARED_HEADINGS` excludes `### 11.5`, the very section the authority calls the widening of its security clause set — load-bearing since `24ccdaf` is what fires the expiry | add the locator, or name which set governs |
| `SEC-A-29` | ADVISORY | the approved plan still prices the re-issue in act A and lists no "withdraw" issue; the landed object is narrower than the approved one | act B's re-base records the withdrawal as a fourth issue |
| `SEC-A-30` | ADVISORY, blocking on its §1 duty | no consultation record names blob `58cd2caf…`/3733 | a fresh six-source record naming the blob |

**A pinned rule it drafted for the blocking finding** (`agents/itso.md` §6; the id is the `spec_specialist`'s to allocate, `R-A-42` being held as never minted):

> **`R-A-43` (an accepted risk's cells state only acts that happened).** The field cells of an accepted risk MUST describe only acts an artefact records; a cell MUST NOT name a re-issue, a re-key or a consuming landing that no landing made, and where a proposed re-issue is withdrawn the cells and the narrative under the record SHALL state the same fact in the same write. *Check:* `grep -c 're-issued at the landing that writes this cell' spec/acpgen_and_monitor.spec` → 0 while no re-issue is recorded; the three `AC-27` carriers compare equal; a planted re-issue sentence beside a withdrawn narrative reddens the guard.

**Positive controls the ITSO asked to keep.** The withdrawal itself (asked, unanswered → withdrawn rather than signed). `AC-27`'s cell-by-cell equality across three carriers, which is what forced both carriers to move with the authority. `IS-SEC-11` restored by reverting the value and never by editing another owner's pinned component spec. The superseded-in-place `CHANGELOG` bullet, which must not be deleted when `SEC-A-24` is fixed. The no-carry-over sentence repeated in four places. The pin red at the text commit by construction. `R-A-36`'s absent-table default and `R-A-34`'s by-reference consultation set, both fail-closed.

---

## 5. Missing evidence the task-note owner must carry

1. **`SEC-A-24`'s repair, and the collision it meets** — `AR2-05`. The cells must stop asserting a re-issue while `IS-SEC-10`'s two greps keep reading `1` on `:1083`. State which course was taken.
2. **`R-A-34`'s record limb** — `T-02`. Three sources refused automated access in this cycle; a `REFUSED` row per source is what the clause asks for and what the note lacks. The in-range table is the landing's own precondition (`R-A-36`: an absent table blocks a landing).
3. **An executing bearer for `IS-SEC-10`/`IS-SEC-11`** — `T-03`, `SEC-A-25`. Without one the restoration is protected by nothing, as `SEC-A-07` proved.
4. **The gate verdicts** — still session claims with no carrier; the record now says so, which is a disclosure and not evidence, and none of the three carries to `58cd2caf…`/3733.
5. **The five record figures that no longer reproduce** — `AR2-01` (a probe returning five paths where one is claimed), `AR2-02`/`T-07` (7 vs 6), `AR2-03` (4 vs 3), `AR2-04`/`T-06` (the `8 + 5 + 1` split), `T-04` (the `AC-12` token row).
6. **The plan's own carriers** — `T-05`, `SEC-A-29`. Six `af15a06` mentions and no "withdraw" issue among `OD-18`'s three; the plan is act B's to re-base and the record names neither as owed in so many words.

---

## 6. What this review does not do

It changes no byte under `spec/`, `orchestration/`, `acpgen/`, `achat/`, `achat_web/`, `agents/`, `tests/` or `docs/tasks/`. It approves nothing, lands nothing, lifts nothing and closes no finding: `SEC-A-01` closed on the withdrawal and `SEC-A-07` on the restoration, both by the implementer's act and not by this review. `SEC-A-20`…`SEC-A-23`, `F3`, `F7`, `DG-04`…`DG-06` and the `RV4-*` set stay open as the note carries them. Act B remains unapproved and unimplemented, and no verdict of this review carries over to any later blob.
