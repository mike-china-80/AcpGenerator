# Implementation review — act A of the orchestrator-GUI remediation plan

| Key | Value |
| --- | --- |
| Step | **review**, read-only over the implementation. Written by the primary thread; the implementation under review is act A (`R-5`) of [`orchestrator-gui-remediation-plan.md`](orchestrator-gui-remediation-plan.md) revision v4. |
| Reviewed range | `5b4e5b0..f8572b6e374d554a423ed205f740bb75fc11bb7e`, branch `task/acpgen-v2.3.0`, tree clean before and after: `4465c30` (`A1`, the text), `da711c3` (`A2`, the pin), `97a0653` (`A3`, first correction write), `7422517` (`A4`, its pin), `b7f19d8` (`A5`, second correction write), `62481f3` (`A6`, its pin), `f8572b6` (`A7`, the gate record). |
| Reviewed authority blob | `spec/acpgen_and_monitor.spec`, `sha256` `fd7cd8adf8aadf45579e551abbdddc608b91fd77b66220b1b51d0b7cb548d8f3`, **3728** lines, on disk and at `b7f19d8`/`62481f3`/`f8572b6`. Base blob `c607f6d6…` / 3498 at `5b4e5b0`. |
| Diff | 8 paths, +424 / −29: the authority, its `tests/test_spec_blob_pin.py` and `tests/test_spec_truthup.py` pins, `docs/releases/v2.3.0.md` §6.1, `docs/tasks/acpgen-v2.3.0-closure.md`, the two `spec/orchestrator_gui*` mirrors, `CHANGELOG.md`. Nothing under `orchestration/`, `acpgen/`, `achat/`, `achat_web/`, `agents/`, `pyproject.toml`. |
| Independent inputs | two generic subagents, each briefed with its role id and its profile path in this worktree, each instructed to read `AGENTS.md` and `agents/<id>.md` first and to work read-only: **`tester`** (acceptance verification) and **`itso`** (security review). Each verified the same commits independently; neither modified the tree (both re-confirmed `git status` clean and the blob unchanged). Their contributions are reproduced in §3 and §4 with their own ids. |
| Verdict | **`REVIEW-REJECT`** — one blocking finding (`SEC-A-01`, security authorisation of the `SE-2` re-issue), two material findings the tester and the ITSO each measured independently (`F1`, `F2`/`SEC-A-07`), and two material defects in the landed text (`SEC-A-18`, `SEC-A-19`). The tester's own verdict is `TEST-PASS` on act A's declared criteria, with `F2` named as the one finding that flips it. Act A's *implementation* is sound where it is measured; what blocks is what act A wrote **about** itself and about `SE-2`. |

---

## 1. What the primary thread reproduced, command by command

Read-only; `PY = ./.venv/Scripts/python.exe -B` (CPython 3.14.7, win64, `Windows-11-10.0.26300-SP0`), WSL2 bash over `/mnt/c`.

| Claim under review | Reproduced | Evidence |
| --- | --- | --- |
| guard set `Ran 189`, `OK` | **yes** | `cd tests && ../.venv/Scripts/python.exe -B -m unittest test_spec_blob_pin test_static_scans test_design_checklist test_design_asbuilt test_release_docs test_spec_truthup` → `Ran 189 tests in 2.136s / OK` |
| full suite `Ran 1566`, `OK (skipped=11)` | **yes** | `cd tests && ../.venv/Scripts/python.exe -B -m unittest discover -s . -p "test_*.py" -t .` → `Ran 1566 tests in 72.314s / OK (skipped=11)` |
| the three claimed blobs | **yes** | `4465c30` `facba013…`/3704; `97a0653` `17287ba7…`/3715; `b7f19d8` `fd7cd8ad…`/3728 — `git show <rev>:spec/acpgen_and_monitor.spec \| sha256sum` and `\| wc -l` |
| the six commits' file sets, one subject each | **yes** | `A1` 8 paths; `A2`/`A4`/`A6` the pin alone; `A3`/`A5` the authority alone; `A7` the note alone — `git show --name-only` per commit |
| `PINNED_COMMIT` names the text commit, not the pin commit | **yes** | `tests/test_spec_blob_pin.py:163` `b7f19d8…` = `A5`; the pin lands at `A6`, as the module's own comment requires |
| `DECLARED_HEADINGS` 8 → 9, §21 locator in the same blob | **yes** | seven authority locators plus `(A,"11.2")` before; the ninth is `(A,"21","Security review record and the release gate")` |
| `AMENDED_BLOCKS`: `### 11.5` = 10, `## 21` = 5, `## 20` = 4 | **yes** | `tests/test_spec_truthup.py:106,116` and the independent sweep in §3 |
| the id walk reaches `R-A-41`; held ids still absent | **yes** | `tests/test_spec_truthup.py:485-492`; suite green implies the exact-set equality |
| parity `34 == 34` | **yes** | `grep -c '^\*\*R-A-[0-9][0-9] ('` → 34, `grep -c '^\*Check:\*'` → 34, `grep -o 'SHALL\|MUST' | wc -l` → 34 |
| `S1` walk reaches `S1-27` | **yes** | `range(1, 28)` in the test, 27 markers in the authority, item 27 carrying the twelve texts |
| `SE-2`'s one moved field, in three carriers | **yes** | `2027-02-20T00:00:00Z` at `spec:1082`, `docs/releases/v2.3.0.md:626`, `docs/tasks/acpgen-v2.3.0-closure.md:897`; the other five fields byte-identical; `SE-1`'s `2027-03-06T00:00:00Z` unchanged |
| `AC-12`'s seven token counts in the note | **yes** | `N-5` 6, `N-6` 4, `N-11` 2, `IT-3` 5, `R-A-14` 7, `SE-2` 22, `SE-1` 16; at `62481f3` alone `SE-2` 18, `SE-1` 14 — every figure holds |
| the record's `F-DOC-03` self-report | **yes** | `git diff --name-only 4465c30~1..62481f3` → exactly the 8 paths, none under `orchestration/`, `acpgen/`, `tests/test_orchestration_*` |
| `grep -c 'Gate record' docs/tasks/orchestrator-gui.md` → `0` | **yes** | the `C10` instance is genuinely owed and absent |
| the record's `F-DOC-06`: `24ccdaf` precedes `af15a06` | **yes, and it is load-bearing** | `24ccdaf` `2026-12-07T12:56:37+01:00`, `af15a06` `13:03:12+01:00` — see `SEC-A-18` |
| `spec/achat-web.spec`'s `IS-SEC-11` check | **now false** | it requires `grep -c '2027-02-06T00:00:00Z' spec/acpgen_and_monitor.spec` → `1`; measured **`0`** (was `1` at `5b4e5b0`) — see `F2` |
| `D-18`'s declared path for the act-A instance | **deviated, and the plan's target was already taken** | `docs/tasks/acpgen-v2.3.0-closure.md` already carried `### 12.2 SE-1, carried for the first time` at `5b4e5b0`, so the plan's "§12.2" was unsatisfiable; the record landed in §12.3 and says why nowhere — see §5 |

**What I could not reproduce, and did not take on report.** The three gate verdicts (`spec gate ADMIT`, `ITSO WITHHELD`, design gate `ADMIT` the text / `WITHHOLD` the behaviour) and their `SG-*`/`SEC-*`/`DG-*` identifier sets are session claims with no artefact under `docs/`. Only their measurable supports reproduce, and the tester reached the same conclusion independently (`F6`).

---

## 2. Reconciliation — what is blocking, what is material

| Finding | Source | Severity as ruled here | Why |
| --- | --- | --- | --- |
| `SEC-A-01` | ITSO | **BLOCKING** | The `SE-2` re-issue is a formal risk acceptance; the plan reserves its signature to the operator and makes the new expiry part of the operator's decision; the plan never prints `2027-02-20T00:00:00Z`; no artefact records the decision, and the record says so itself. A plan approval cannot be read as the acceptance the plan says has not yet been given. |
| `F2` / `SEC-A-07` | tester, ITSO (independently) | **BLOCKING for a landing, not for `R-5`'s own criteria** | `spec/achat-web.spec:263`'s `IS-SEC-11` now reads false, no test executes it, and the failure is invisible to a green suite. Act A obeyed its plan (that file is outside `R-5`'s paths), so the defect is the plan's, but it is a regression introduced by this diff and it must be closed or explicitly accepted before a landing. |
| `SEC-A-18` | ITSO | **MATERIAL** | The authority and the `CHANGELOG.md` Security bullet attribute `SE-2`'s firing event to `af15a06` and to `R-A-12`..`R-A-14`; measured, `24ccdaf` fires first and neither write touches those clauses. The conclusion (expired) survives, the stated fact does not. The plan itself printed `af15a06`, so plan and record share the defect, which is why it rides act B's re-base as well as the security write. |
| `SEC-A-19` | ITSO | **MATERIAL** | Act A's own edit makes `docs/releases/v2.3.0.md` self-contradictory: §6.1 now carries an instant that exists only at `fd7cd8ad…` while `:13` and `:378` still name `2df8299c…`/3304 at `a0354c3` as the shipped blob. Before this write those cells agreed. |
| `F1` | tester | **MATERIAL** | The record's "these four spans" census under-counts: `R-A-34` and `R-A-36` changed an operand and gained an obligation, `R-A-24` carries four sub-spans, and `R-A-38`'s operand moved from "a verified backup this document orders" to "an operator decision orders" with no ground recorded anywhere. The corrections are factually right (`docs/dependency-advisories.md` §0 does hold the six-source table, §2 holds no in-range list); the census sentence is false as written. |
| `AC-R34` limbs 2 and 3 | tester (limb 2 partial), my reading (limb 3) | **MATERIAL** | The signatory cell is "Recorded, and not determined here"; and the limb requiring the re-issue to be "the next security-set write after its issuing landing, git-anchored" is not met — several authority writes intervened, which is the same fact `SEC-A-18` measures. The record never claims this row green. |
| `F3`, `F4`, `F5`, `F6`, `F7`, `SEC-A-20`…`SEC-A-23` | tester, ITSO | **ADVISORY** | Each is a real measurement with a named owner: the one-directional `DECLARED_HEADINGS` predicate and the undeclared `### 11.5`; the inverted punctuation cell; `:110` still reading "discharged at `a0354c3`"; the gate verdicts with no carrier; the plan's own H1 still naming v3; `R-A-32`'s check losing its reddening limb; §21 exempting its own landing; the audit prefix with no producer; the at-rest census bound to corpora a landing *adds*. |

**Where the two sessions disagree, and the ruling.** The tester returns `TEST-PASS`; the ITSO returns `ITSO-WITHHELD` with a blocking finding. They are not measuring the same thing: the tester measures act A's declared acceptance criteria, which hold; the ITSO measures whether a security acceptance may be relied on, which it may not. The step's outcome is therefore `ok=false`: a blocking finding is outstanding, and it is the operator's to lift, not a delegate's.

**What is not a defect, and should not be read as one.** Act A landed **six** commits where the plan priced two, and it changed an approved text twice after approval. That is authorised by the approved plan itself: §3.1 records the `SS10` ruling that a correction of an unsatisfiable clause needs no operator authorisation while a new id does, and neither correction write minted an id (`R-A-34`…`R-A-41` are `A1`'s). What the plan's own census got wrong is the commit count, and the record says so (`F-DOC-03`). Likewise the record does not claim a green gate, does not claim the in-range table exists, does not claim act B, and does not claim `SE-2` settled — those negations were checked and hold.

---

## 3. `tester` — independent acceptance verification (reproduced)

**Reviewed commit:** `f8572b6e374d554a423ed205f740bb75fc11bb7e`. **Environment:** CPython 3.14.7 (MSC v.1944 64-bit), `Windows-11-10.0.26300-SP0`; plants ran in throwaway clones outside the repository.

**Verdict: `TEST-PASS`** on act A's declared acceptance criteria, with `F2` named as the single finding that flips it to `TEST-REJECT` if the console's reading is that a landing may leave no normative check reading false.

### Reproduced rows (extract)

| Row or requirement | Status | Evidence |
| --- | --- | --- |
| `R-5` path set, no scope creep | Pass | exactly the 8 paths; nothing in `orchestration/`, `acpgen/`, `achat/`, `achat_web/`, `agents/`, `pyproject.toml` |
| blob journal, per commit | Pass | in a clone: `A1` `FAILED(1)`, `A2` `OK`, `A3` `FAILED(1)`, `A4` `OK`, `A5` `FAILED(1)`, `A6` `OK` — red at the text commit, green at the pin commit, as the plan stages it |
| guard set / full suite | Pass | `Ran 189 / OK`; `Ran 1566 / OK (skipped=11)` |
| per-module census (`AC-R16` shape) | Pass | `28/12/46/28/21/54` = 189 at HEAD **and** identically at `5b4e5b0`: sum equals total, delta zero |
| `AC-R09` plant a — revert one pin constant | Pass | `FAILED (failures=2)`: `test_the_authority_blob_is_the_pinned_blob`, `test_the_pinned_commit_carries_the_pinned_authority_blob` |
| `AC-R09` plant b — promote one indicative verb to `SHALL` | Pass | `R-A-35`'s "rests" → "SHALL rest": `FAILED (failures=2)`, `35 != 34` and `## 21 … has 6 keywords for 5` |
| `AC-R09` — headings, blocks, id walk, `S1`, parity | Pass | 9 authority locators; 10 / 5 / 4; 34 ids with `R-A-22`/`-28`/`-29` and `R-A-16`…`-19` absent; 27 `S1` markers; 34 items / 34 keywords / 34 checks |
| the twelve texts, and `## 21` inside Part A | Pass | `R-A-20` 1159, `-24` 1210, `-27` 1275, `-32` 2342, `-34`…`-38` 2373…2448, `-39`…`-41` 1297…1330 |
| `AC-R32` — the plan prints all twelve | Pass | 8 mints at column 0 with 8 keywords, 4 `- **Amendment` bullets |
| `F-1` arithmetic | Pass | `QUESTIONS_CLOSING` len **98**; shipped wrap `(79, 18)`; frozen pair `(59, 38)`; `59 + 1 + 38 = 98`; `" ".join(pair) == QUESTIONS_CLOSING` |
| `R-A-32` token predicate | Pass | `conforms` 0 and `conformance` 1 in the window; planting the forbidden vocabulary reddens the guard |
| the four declared divergent spans, judged | Pass, one wording defect (`F4`) | no span changes a limb, an operand or an exit code |
| `SE-2` three-carrier equality | Pass | byte-identical cell at `spec:1082`, release `:626`, note `:897`; moving one carrier alone reddens `test_se2_is_field_wise_equal_in_the_three_carriers` |
| `AC-R34` expiry window | Pass | `A2` `2026-12-07T17:50:21+01:00` ≪ `2027-02-20T00:00:00Z` < `2027-03-06T00:00:00Z` |
| `AC-R34` signatory cell | Partial | the record does not claim it closed; no delegate signed |
| `AC-R34` "not described as live or discharged" | Partial | `closure.md:110` still reads "discharged at `a0354c3`" |
| `D-18` act-A instance | Pass (measurable fields) | outside every commit it certifies; `A6` `18:02:50+01:00` < the record `18:06:30+01:00`; each commit's file set matches its description |
| base-suite delta | Partial | a clone cannot run the two git-dependent tests (Windows `git` under `\\wsl.localhost\…`); base and HEAD are identical there, which is the delta the row asks for |
| `IS-SEC-11` | **Fail** | required `1`, measured `0`; no test executes the grep |

### Tester findings

| Id | Severity | Statement |
| --- | --- | --- |
| `F1` | MATERIAL | the "four spans" census under-counts: `R-A-34` and `R-A-36` changed an operand and gained an obligation, `R-A-24` carries four further sub-spans, and `R-A-38`'s "a verified backup this document orders" → "an operator decision orders" is disclosed nowhere |
| `F2` | MATERIAL (flips the verdict under the stricter reading) | `spec/achat-web.spec:263`'s `IS-SEC-11` now reads false and no test sees it |
| `F3` | ADVISORY | `DECLARED_HEADINGS` is one-directional: deleting the `## 21` locator leaves the guard set green, and an undeclared `## 22` passes once the hash is re-pinned; `### 11.5` (10 ids, three new security obligations) is declared by no locator |
| `F4` | ADVISORY | §12.3's `R-A-27` cell describes the punctuation change backwards (the plan prints semicolons, the authority commas; no colons either side) |
| `F5` | ADVISORY | `AC-R34`'s "not described as discharged" sits beside `closure.md:110`'s "discharged at `a0354c3`" |
| `F6` | ADVISORY | the three gate verdicts are session claims with no artefact in the tree |
| `F7` | ADVISORY, outside act A's write scope | the plan's own H1 still reads "revision **v3**", so `AC-R19` is unsatisfied in the plan; the act B approver must not read H1 as the approved revision |

---

## 4. `itso` — independent security review (reproduced)

**Reviewed blob:** `fd7cd8ad…` / 3728 at `f8572b6`, byte-identical at `b7f19d8` and `62481f3`. **Verdict: `ITSO-WITHHELD`**, which gates **act A's landing** and not act A's approval.

### Controls

| Control | Status | Evidence |
| --- | --- | --- |
| blob pin binds a blob, not a commit | Pass | 28 pin tests pass with **0 skips**; the two cross-commit assertions ran |
| verdicts re-issued at the last blob, none carried over | Pass | the record and both pin comments state it, and no cell carries an earlier verdict |
| no green-gate claim | Pass | `ADMIT` / `ADMIT`+`WITHHOLD` / `WITHHELD`, and the closing paragraph enumerates what is not claimed |
| redaction of all 424 added lines | Pass | no secret, token, credential, personal datum, host path or platform string; the only digests are git SHAs and the authority blob's own sha256, which the re-pin procedure mandates |
| `R-A-37` audit prefix | Partial | the bound is stated and its two factual limbs are true (`token_prefix TEXT` bare, `grep -c 'INSERT INTO audit'` → 0), but no writer exists to enforce it and the row it bounds is immortal — `SEC-A-22` |
| `R-A-36` fails closed | Pass | "an absent or unreadable table puts every identifier the review enumerates in range, so a missing table blocks a landing and never unblocks one"; `SEC-A-05` and `SEC-A-15` remain live as recorded |
| `R-A-34` forces an enumeration | Pass | the set is closed and named, and its carrier `docs/dependency-advisories.md` §0 holds six dated rows with a discriminating control each |
| `R-A-38` at-rest census | Partial | the obligation binds corpora a landing *adds*, while the check demands rows for ten, eight of which already exist — `SEC-A-23` |
| `R-A-39`/`-40`/`-41` | Pass as text, Not Tested in code | no implementation exists in the range; `NT-PARTA-SUITE` is recorded |
| `R-A-20`/`R-A-24`/`R-A-27` amendments | Pass | each strictly stronger than `5b4e5b0`; `59 + 1 + 38 = 98` re-measured; no `## 13` byte moves (`grep -c 'Connections and secrets'` on the diff → 0) |
| `R-A-32` amendment | Partial | the self-defeating check is fixed, but the reddening plant is dropped — `SEC-A-20` |
| `SE-2` six fields across three carriers | Pass | extracted from all three and compared cell by cell; only `Expiry (UTC)` moved |
| `SE-2` ordering bounds | Pass | both ends exclusive and satisfied; no executing assertion exists (`SEC-A-12`, open) |
| operator authorisation of the re-issue | **Fail** | `SEC-A-01` |
| `IS-SEC-11` regression | **Fail** | `SEC-A-07`, confirmed and worse than recorded |
| vacuous passes from a moved literal | Pass | `found_headings` parses the texts rather than itself; the id walk is an exact equality; `AMENDED_BLOCKS` is a per-block `assertEqual`; no trivially-true assertion in `tests/` |
| stale carriers read as current security state | **Fail** | `SEC-A-19` plus `SEC-A-08`/`SEC-A-11` live |
| `agents/itso.md` §1 six-source consultation | **Blocked** | no network in this session; the two `REFUSED` sources stand, and no consultation record names this blob — an independent second ground for `WITHHELD` |

### ITSO findings

| Id | Severity | Statement | Closes by |
| --- | --- | --- | --- |
| `SEC-A-01` | **BLOCKING** | the `SE-2` re-issue rests on an operator decision no artefact records, and the plan reserves that decision to the operator; the plan prints a window `(A2, 2027-03-06)`, never `2027-02-20`, and the release document's only operator quotation (`Q1`) authorises the original grant | one documented act quoting the operator verbatim beside the re-issued `Expiry (UTC)` cell, naming the same instant — or a new authority write for a different instant inside the window |
| `SEC-A-07` | confirmed, blocking for a landing | `IS-SEC-11` reads false and no test executes it | a one-line component-spec re-pin by its owner in the landing, or an explicit console acceptance |
| `SEC-A-18` | MATERIAL | the authority and the `CHANGELOG` name `af15a06` and `R-A-12`..`R-A-14`; `24ccdaf` fires first and neither write touches those clauses | correct both carriers in the security write that also carries `SEC-A-05`/`SEC-A-15` |
| `SEC-A-19` | MATERIAL | act A made the release document contradict itself about the shipped blob | the `documentalist` re-pin at `R-7`/`C9` |
| `SEC-A-20` | ADVISORY | `R-A-32`'s amended check lost its reddening limb and its operand is prose-inferred | enumerate the vocabulary and restore the plant in the same write |
| `SEC-A-21` | ADVISORY | §21 and `R-A-36` exempt the blob that writes them from binding its own landing | record as a standing property; the next gate-widening write lands with its record limb populated |
| `SEC-A-22` | ADVISORY | the audit-prefix bound has no producer and the row it bounds outlives the run | a writer-side assertion and, if the migration can carry it, `CHECK (length(token_prefix) <= 8)` |
| `SEC-A-23` | ADVISORY | the at-rest census covers only corpora a landing adds, and its carrier is outside every pin | extend the obligation to corpora the store holds, and name the note as a security carrier |

**Positive controls the ITSO recorded and asked to be kept:** `R-A-34` reaches its enumeration by reference to `agents/itso.md` §1, so a seventh mandatory source widens the set **and fails closed**; `R-A-36`'s absent-table default is genuinely fail-closed; `R-A-24`'s marker immunity is a real operator-protection control the tree did not have before.

---

## 5. Missing evidence the task-note owner must carry

1. **`OD-18`'s signature** — `SEC-A-01`. The record's row cites "the primary thread's record and not a measurement"; the console holds the approval, and only the operator can say whether that approval is the signature.
2. **The three gate verdicts** — `F6`. No `SG-*`, `SEC-*` or `DG-*` artefact exists under `docs/`; the measurable supports reproduce, the verdicts do not.
3. **`D-18`'s declared path** — the plan names `docs/tasks/acpgen-v2.3.0-closure.md` §12.2 for the act-A instance, and §12.2 already carried `SE-1` at `5b4e5b0`. The record landed in §12.3 and states the ground nowhere. Either the record adds one sentence or act B's re-base corrects `D-18`.
4. **The divergent-span census** — `F1`. The record's "these four" is a count of a set it does not enumerate completely.
5. **Plants** — the tester's ten plants reproduce `AC-R09` and `AC-R16`; the record itself does not carry the plant results, so a reader of the note cannot tell they were run. The note should cite them.
6. **The base figure** — `Ran 1566 / OK (skipped=11)` reproduces in the worktree and not in a clone (two git-dependent tests need a Windows-resolvable path); base and landing are identical under the same environment, which is the delta `AC-R16` asks for. State the environment with the figure, as §10.1 already does.

---

## 6. What this review does not do

It changes no byte under `spec/`, `orchestration/`, `acpgen/`, `achat/`, `tests/` or `docs/tasks/`. It approves nothing, lands nothing, and lifts nothing: the ITSO's `WITHHELD` binds every landing of blob `fd7cd8ad…`, and `SEC-A-01` is the operator's act, not a delegate's. Act B remains unapproved and unimplemented, and no verdict of this review carries over to any later blob.
