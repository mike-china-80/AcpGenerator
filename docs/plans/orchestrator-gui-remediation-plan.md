# Proposed plan — orchestrator GUI remediation (revision v1, plan step)

| Key | Value |
| --- | --- |
| Status | **Proposed plan, prepared read-only by the plan step.** It plans the remediation cycle that follows the implementation review's `REJECT`. **It is not approved and it authorises no work.** Two things are owed before any increment runs: the operator's answers to §8.5, and the reconciliation of §3 against the review record. It is a **material revision of the approved scope** (§0.1): `TL9-R-03` and `SS9-R-04` require operator approval for the ids it pins. |
| Parent plan | [`orchestrator-gui-reentry-plan.md`](orchestrator-gui-reentry-plan.md) revision **v8**, approved; its eight staged increments `I0`, `I1a`, `I1b`, `I1c`, `I2a`, `I3a`, `I3b`, `I7` implemented at `e3a06b0..edbadbd`. This document inherits v8's dispositions (§2.2 deferred, §2.3 refused, §2.5 French-only) **as written** and restates none of them. |
| Reviewed artefact | [`orchestrator-gui-reentry-implementation-review.md`](orchestrator-gui-reentry-implementation-review.md) — verdict `REJECT`: blocking `RV-01`, `RV-02`, `RV-03`; material `RV-04`…`RV-14`; advisory `RV-15`…`RV-21`. |
| Request | The operator request *"Orchestrator GUI — miroir lisible par un humain (français)"*, i.e. [`spec/orchestrator_gui.fr.md`](../../spec/orchestrator_gui.fr.md). Its header says the component spec `spec/orchestrator_gui.spec` was withdrawn at `bf2a923` and that the governing text is `spec/acpgen_and_monitor.spec`; its last line says the `spec/monitoring.spec` GUI is not built. No element of the request is reopened here. |
| Base | `d1c4879f2be0836af8afd8fb828e9a291514654e`, branch `task/acpgen-v2.3.0`, tree clean. Tree figures carry the commit; live-state figures carry an instant and no row pins one (§1.1). |
| Authority pin | `spec/acpgen_and_monitor.spec` — `sha256` `c607f6d626e31751b60258b11e8afd70fab909a69da2b7fd12f29e9b8ec4a3d0`, **3498** lines, `PINNED_COMMIT` `5668747`; blob and pin agree. The parent's pin row reads `2df8299c…`/3304 and is stale; this row supersedes it (§1.1). |
| Consultations | **Ten sessions in four waves**, every role `AGENTS.md` names. Wave 1 `team_lead` + `analyst`; wave 2 `spec_specialist`, `product_designer`, `itso`; wave 3 `developer`, `dba_dwh_specialist`, `architect`; wave 4 `tester`, `documentalist`. Each read `AGENTS.md` and its own `agents/<id>.md` before acting, read-only. **No required role unavailable.** The `team_lead` reports **no nested delegation tool, fifth session running**; waves were dispatched from the primary thread (§7.2). |
| Review mode | read-only. This step wrote nothing under `spec/`, `orchestration/`, `acpgen/`, `achat/`, `tests/`, `docs/design/` or `pyproject.toml`. Written: **this plan and one `CHANGELOG.md` bullet**. |
| Language | Committed content is English (`AGENTS.md`, "Language"); §8.5's questions are French, because the request is. |
| ID spaces | Four, each citation naming its document inline (§7.5): the review's `RV-*`; the parent's `TL8-*`…`ARC-R-*`; **this step's** `TL9-*`, `AN-R-*`, `PD-R-53`…`-61`, `SS9-*`, `ITSO-R-*`, `DEV9-*`, `DBA9-*`, `ARC9-*`, `TS10-*`, `DOC9-*`; and this document's `D-01`…`D-14`, `F-1`…`F-4`, `AC-R01`…`AC-R16`. No id is re-minted. |

---

## 0. Why this is a new document and not a revision v9 of the parent

### 0.1 Two reasons, both measured

1. **Editing the approved plan in place is the defect being remediated.** `RV-12` records five §6.1 cells edited after approval with no revision bump while the H1 still read "revision v8" — re-measured here: `git diff e3a06b0..HEAD -- docs/plans/orchestrator-gui-reentry-plan.md` changes exactly `AC-05`, `AC-07`, `AC-21a`, `AC-23`, `AC-30`, and `head -1` of the tip still reads `revision v8` (`TS10-R-18`, `DOC9-R-03`). A ninth edit to the same file would leave a reader of the tip unable to say which cells the operator approved. **The approved text stays as approved; the remediation is a new document beside it**, which is the repository's own practice (`orchestrator-gui-plan.md` → `orchestrator-gui-reentry-plan.md` → this).
2. **The remediation is a material revision of scope**: it pins nine ids the approved mint does not name, which `agents/itso.md` §6 and `AGENTS.md` "Planning" make mandatory (`TL9-R-03`, `SS9-R-04`).

### 0.2 Inherited, reopened, not re-posed

| Category | Disposition |
| --- | --- |
| v8 §2.2's five deferrals (`I2b`, `I4`, `I5`, `I8`, the hub answer route) | **Inherited as written**; no increment here touches them (§3.6). |
| v8 §2.3's nineteen refusals | **Inherited**; §2.4 names the two a remediation increment could drift into. |
| v8 §2.5's four French-only rows | **Inherited; two are still open** and repaired here (`AN-R-13`: the mirrors omit `unrecorded` from the provenance set; `(R-OG-4.3)` resolves to nothing, `grep -c R-OG` on the authority → `0`). |
| `AD-01`, `AD-02` | **Inherited as written** (§3.6, verbatim). |
| `OD-1`, `OD-3`, `OD-4` | **Not re-posed**; §8.5 says so element by element. |

---

## 1. Measurements this plan rests on

### 1.1 The two conventions, and the figures

- **Tree figures** are reproducible from a git object and carry the commit; **live-state figures** carry a probe and a UTC instant, never a commit, and **no acceptance row may pin one** (v8 `IT-N28`, `TS-R-34`).

| Measurement | Command | Value |
| --- | --- | --- |
| Base | `git rev-parse HEAD` | `d1c4879f2be0…` |
| Authority blob, count | `git show HEAD:spec/acpgen_and_monitor.spec \| sha256sum`; `\| wc -l` | `c607f6d6…a3d0`; `3498` |
| Pin agrees | `grep PINNED_COMMIT tests/test_spec_blob_pin.py` | `5668747` |
| Guard set | `cd tests && ../.venv/Scripts/python.exe -B -m unittest test_spec_blob_pin test_static_scans test_design_checklist test_design_asbuilt test_release_docs test_spec_truthup` | `Ran 189`, `OK`, per module `28/12/46/28/21/54`; re-confirmed by the `itso` and the `tester` in their own sessions |
| Full suite | `… -m unittest discover -s . -p 'test_*.py' -t .` | `Ran 1566`, `OK (skipped=11)`, 99.6 s |
| Withdrawn path absent | `git ls-tree --name-only HEAD spec/ \| grep -c orchestrator_gui.spec` | `0` |
| Store mode | `ls -ld .acp-orchestrator`; `stat -c '%a'` | `777` on the directory and on `state.sqlite3` |
| Runtime | `python -c "import sys,sqlite3"` | CPython `3.14.7`, SQLite `3.50.4` |
| Four writes since the accepted verdict | `git log --oneline -- spec/acpgen_and_monitor.spec` | `59de1d0e…`/3406, `cd6c25ba…`/3486, `c4755aeb…`/3491, `c607f6d6…`/3498 |

### 1.2 The review's findings, reproduced here rather than taken on report

Each probe used a temporary root; the live store was never opened.

| Finding | Probe | Measured |
| --- | --- | --- |
| `RV-01` | `BEGIN IMMEDIATE` held on a second connection, then `print_questions(…)` | `ESCAPED: OperationalError database is locked`; stdout empty — neither the `R-A-20` sentence nor the block. **Split by `TS10-R-01`**: on a locked store no step ran, so the shape that loses questions is the refused *register write* |
| `RV-02` | `grep -nE '^#{2,3} .*#{2,}' docs/*.md` | `docs/monitoring.md:89`, `docs/orchestration.md:167` — one run-on heading each |
| `RV-04` | `len("Answer through the operator_delegate in the primary thread; nothing is answered from this command.")` | `98` against `QUESTIONS_WIDTH = 80` |
| `RV-07` | label `"close (recommended)"`, `recommended: 1` | `  1) close (recommended) (recommended)`; `block.count(marker) == 2` |
| `RV-08` | `[a,b,c]` then `[z]` on one `(run, attempt)` | `['z','b','c']` |
| `RV-11` | `('answered','yes','operator')` then one re-record | `('open', None, None)`; `foreign_key_check` empty |
| `RV-09` | `tests/test_design_checklist.py:118` | `\b(?:met\|pass\|conforms)\b`; `compliant … satisfies` leaves the suite green |
| `RV-13` | `sqlite_master` for `audit` | `token_prefix TEXT`, no bound, no mask |
| `ITSO-R-01` | the `itso`'s NVD enumeration, re-read by the primary thread | **15** in-range identifiers for SQLite `3.50.4`, plus `CVE-2026-19445` (**9.2 CRITICAL**) in CPython `3.14.7` — not three |

---

## 2. Scope — the remediation cycle

### 2.1 What the cycle is

**One authority write, six code and documentation corrections, one change-control record and one conditional guard**, all on `task/acpgen-v2.3.0`, sequenced so each path has one writer at a time. Nothing here lands a surface, opens a listener, adds a route, mints a token, or changes a v8 scope disposition.

### 2.2 Dispositions, finding by finding

`C` corrected by an increment here · `W` carried by the authority write · `O` the operator's · `G` guard only · `X` refused, with the rule.

| Finding | What it is | Disposition |
| --- | --- | --- |
| `RV-01` | the block is lost when the register write fails | **C**+**W**: print from the step's report, `R-A-42`. Split from the lock shape (`TS10-R-01`), which is `G` |
| `RV-02` | two run-on headings | **C**, and the review's direction corrected: **remove** the glued prefix, do not split (`DOC9-R-01` — both files keep the real heading at `:120`/`:193`) |
| `RV-03` | the security gate is `WITHHELD` | **O**, reframed: **fifteen** identifiers, not three (`ITSO-R-01`) ⇒ §8.5 `Q1`…`Q4` |
| `RV-04` | the clause forces 98 columns into a one-line class | **W**, pair frozen in §3.3 |
| `RV-05` | the artefact method cannot pass here | **C** (row method) + **W** (one sentence in `R-A-24`'s own `*Check:*`). Premise refuted: the CRLF is win32 newline translation (`TL9-R-06`, `TS10-R-05`) |
| `RV-06` | `R-A-32`'s check is self-referential | **W** (`SS9-R-03`), and `AC-30`'s limb **re-cut** to the two assertions that already ship (`TS10-R-20`) |
| `RV-07` | two markers on one row | **C**+**W**: print-side immunity (`DEV9-R-03`), `R-A-24`'s limb |
| `RV-08` / `RV-10` / `RV-11` | register merges instead of replacing; a superseded attempt prints; a re-record erases an answer | **C**+**W**: `R-A-40`, `R-A-41`, `R-A-39` |
| `RV-09` | the conformance guard is three words | **C**: `PD-R-57`'s widened **row-scoped** guard, two plants |
| `RV-12` | five plan cells edited after approval | **C**, its own increment (`DOC9-R-03`) |
| `RV-13` / `RV-14` | `audit.token_prefix` unbounded; the at-rest inventory incomplete | **C**+**W**: `R-A-37`, `R-A-38` (four rows, `DOC9-R-06`, `DBA9-R-07`) |
| `RV-15`…`RV-21` | advisory | **C** in the note's revision; `RV-17` closes by deleting `_wrap` (`ARC9-R-07`) |
| `AN-R-12`, `-13` | refusals stated inconsistently; two §2.5 rows open | **C** in `R-7`'s doc set |
| `AN-R-14` | the block prints `?` for French accents | **O** ⇒ `Q5`; `R-A-24`'s pair is unchanged either way |
| `AN-R-16` | the tkinter panes are unreachable by keyboard | **G**: an open finding with an owner; no GUI byte moves (§2.3) |
| `PD-R-53`, `-55`, `-56` | the closing pair, marker immunity, the ordinal rule | **W**+**C**: §3.3, `R-2`/`R-6` |
| `PD-R-54`, `TL9-R-01` | the v8 design gate was never paid and was not payable against `B-1` | **C**: all three gates re-issued with evidence (§8.4); the governance finding recorded as a fact about v8, not corrected in it |
| `PD-R-57`, `TS10-R-14` | the guard admits four of six evasions | **C**, row `AC-R05` |
| `PD-R-58`, `-59` | unshaped secrets in a question; a marker-only row | `-58` **C** (a disclosure row); `-59` **G** with an owner |
| `SS9-R-01`…`-05`, `-09`, `-11` | the write's clause set, placement, `SE-2` reading | **W**: §3.1–§3.5 |
| `SS9-R-06` | four gate re-issues are **unrecorded**, not three | **C** (§8.4) + **W**: `R-A-34` makes a record the condition of a verdict |
| `SS9-R-12`, `-13`, `-14`, `-15`, `DOC9-R-10`, `DOC9-R-11` | stale anchors, a missing changelog entry, a stale release document, an index contradicting its page | **C**, `R-7` |
| `ITSO-R-01`…`-14` | fifteen identifiers, the DoS, the store as enabling precondition, the stale release blob, three of thirteen distributions evidenced | `-01`/`-02`/`-03`/`-11` **O**+`I9`; `-04`/`-05` **C**; `-06`/`-07` **C**+**W** (`R-A-37`, `R-A-38`); `-08`/`-09` **G** with owners; `-10`=`RV-01`; `-12`=`RV-05`; `-13`/`-14` recorded |
| `DEV9-R-01`…`-10`, `DBA9-R-01`…`-12`, `ARC9-R-01`…`-12` | the fix's shape, the fixtures, the FK order, the trigger, the column census, the read contract, the inheritance, the five carriers | **C**+**W**: §3.3–§3.7, §4, §5 |
| `ARC9-R-08` | a poisoned store kills the console | **contested** ⇒ §8.3; no increment claims to contain the class |
| `ARC9-R-09` | the stamp is not a recognition; three of ten names guarded | **G**, repair named and sequenced behind `I9` |
| `ARC9-R-10` | **completion is inferred from absence, so a store writer reaches `deliver()`** | **O** ⇒ `Q3`; conditional `R-9` |
| `ARC9-R-11` | one-writer slots consumed; `views.py`/`state.py` each need one writer | **C**: §5's re-declaration, plus one stated spec-first inversion |
| `TS10-R-01`…`-20` | re-cut rows, refused rows, deterministic substitutes | **C**: §6.1 adopts the set; §6.2 names the five reconciliations |

### 2.3 What no increment closes, and the one plausible-but-refused drift

| Gap | Why it stays open |
| --- | --- |
| The `777` store, the inert `chmod`, the at-rest residue | `I9`'s scope, `OD-4`'s reservation. **Re-ranked by `ITSO-R-03`**: a store only the operator's account can write removes the enabling precondition of twelve identifiers, so `I9` is a security control, not housekeeping. The re-statement changes no disposition of `OD-4`. |
| Fifteen in-range advisories, one Critical | `Q1`…`Q4`; no role can lift them and nothing here claims to. |
| KEV, GitHub advisories, PSF `www` | Refused; under `R-A-34` the verdict is `WITHHELD` and stays so until a source is consulted or an acceptance names the gap. |
| `SE-2`'s two readings | §3.5: this write uses the declared-locator reading and owes the clarification at the landing that re-issues `SE-2`. |
| `ARC9-R-08`'s class | §8.3: two independent sessions disagree on payload and mitigation; neither is discarded. |
| `AN-R-16` (tkinter keyboard reach) | Out: no GUI byte moves in this cycle; recorded with an owner so it is not rediscovered. |

**§2.4 — the two v8 refusals a remediation increment could drift into**, named with the row that would drift: a **read-contract clause** (v8 §2.3 rows 4 and 14; `ARC-R-02` — its carrier `R-A-22` is still held, so `R-A-41` is refused here, §3.1); and a **second route enumeration or a served renderer** (row 19, `ARC-R-03` — nothing in this cycle restates the eight paths outside `spec/`).

---

## 3. Decisions

### 3.1 `D-01` — exactly one authority write, carrying nine ids and two amendments

`TL9-R-04` fixes the budget at one; `ITSO-R-02` shows a second costs a second void-and-re-issue for nothing; `SS9-R-10` measures the fair-copy set.

| Id | Subject | Section | Source |
| --- | --- | --- | --- |
| `R-A-24` (amended) | the closing pair of §3.3; the ordinal totality rule; marker immunity in the printed form; `SS9-R-02`'s capture normalisation inside the existing `*Check:*` | `### 11.5` | `RV-04`, `RV-05`, `RV-07`, `RV-17`, `RV-18`, `PD-R-53`, `-55`, `-56`, `ARC9-R-05`, `-06` |
| `R-A-32` (amended) | `*Check:*` replaced by a token predicate over the prose, the section's own acceptance paragraphs removed | `## 20` | `RV-06`, `SS9-R-03` |
| `R-A-34` | the consultation record, the enumeration duty, the `REFUSED` row, the standing `WITHHELD` default | new Part A `## 21` | `ITSO-R-01`, `SS9-R-06` |
| `R-A-35` | a disclosure names every precondition of its vector, measured | `## 21` | `ITSO-R-02` |
| `R-A-36` | an in-range High or Critical blocks the landing, and the three lifts | `## 21` | `ITSO-R-03`, `TL9-R-05` |
| `R-A-37` | `audit.token_prefix` is at most eight hexadecimal characters of `tokens.id` | `### 11.5` | `RV-13`, `ITSO-R-06`, `DBA9-R-06` |
| `R-A-38` | a landing names every at-rest corpus it adds | `### 11.5` | `RV-14`, `ITSO-R-07` |
| `R-A-39` | a recorded answer is not rewritten by a later recording (**refusal**) | `### 11.5` | `RV-11`, `ITSO-R-11`, `DEV9-R-05` |
| `R-A-40` | the register is replaced as a set for one `(run, attempt)` | `### 11.5` | `RV-08`, `DBA9-R-01` |
| `R-A-41` | the verb prints the attempt the step holds; `retry()` withdraws the superseded open rows | `### 11.5` | `RV-10`, `DBA9-R-02` |
| `R-A-42` | the block does not depend on the register | `### 11.5` | `RV-01`, `DEV9-R-01` |

**Allocation.** Three roles proposed overlapping ids (`DBA9-N-01`: the `itso`'s `-34…-39` and the `analyst`'s `-37…-41` both claim `-37`, `-38`, `-39`). Two rules fix the table: a **security** subject takes the next free id in the security block (`-34`, `-35`, `-36`); a **register semantic** takes the next after it (`-37`…`-42`). Concretely the analyst's `R-A-37`→`R-A-42`, `-38`→`-41`, `-39`→`-40`, `-40`→`-39`, and its `R-A-41` (the read contract) is **refused** — `ARC9-R-01` shows its carrier held and pinning it would re-commit the error `ARC-R-02` records. `R-A-16`…`-19` stay unused; `R-A-22`, `-28`, `-29` stay held.

### 3.2 `D-02` — the eleven texts and what none may become

Each clause carries **exactly one** RFC 2119 keyword, one id, one `*Check:*`, and one carrier inside this cycle's approved set (`SS9-R-04`: review §8.3's drafts carried 6/3/3 keywords against a file whose parity is `26 == 26`; pinning them verbatim reddens `test_no_uppercase_keyword_lives_outside_a_requirement_item`). Obligation paragraphs are lower-case statements, the form `R-A-21` and `R-A-24` already use. Frozen in `SS9-R-01`…`-03`, `ITSO`'s six and `DEV9-R-09`'s four, with these corrections adopted:

- `R-A-34`'s check may not name `docs/releases/v2.3.0.md` nor assert `grep -c WITHHELD ≥ 1`: that freezes a transient state and would redden on a *successful* lift.
- `R-A-35`'s check may not name an identifier: it states a table shape plus a deletion plant.
- `R-A-36` binds landings **after** the blob that writes it; the shipped `v2.3.0` keeps the disposition its release document records.
- `R-A-39` mandates **refusal only**: the `L-1` advisory's "or leave the row untouched" branch is unreachable once replacement is a set operation (`DEV9-R-04`, `DBA9-R-04`).
- `R-A-41` states a read and a withdrawal **in `retry()`'s transaction**; it invents no `audit` producer (`DBA9-R-03`).

### 3.3 `D-03` — the frozen texts

**`F-1` — the closing pair** (`PD-R-53`, `ARC9-R-05`). The sentence keeps its bytes; the *line* count changes; the split is on the clause's own semicolon, both lines at column 0, because the block has exactly two left margins — prose at 0, options at 2 — and a two-space continuation would read as an option row with its ordinal missing.

```
Answer through the operator_delegate in the primary thread;
nothing is answered from this command.
```

Widths `59` and `38`; `59 + 1 + 38 = 98`, so the sentence is exactly recoverable. The shipped `(79, 18)` greedy wrap is replaced. The carriers that say "one line" — `docs/design/questions-block.md:44`, `docs/design/interaction-guidelines.md:191`, `docs/orchestration.md:181`, `docs/monitoring.md:103` — move in the same cycle. **This pair is a criterion the design gate issues before the clause is pinned** (`TL9-R-07`); the gate attaches to these bytes, not to `B-1`'s.

**`F-2` — the ordinal totality rule** (`PD-R-56`, `ARC9-R-06`). The block prints `-` in place of an ordinal that is not an integer in `1..999`, and never echoes a stored ordinal it did not validate. The justification is **totality, not width**: no `INTEGER` can breach 80 (largest budget `43` at the 64-bit ceiling), while a **TEXT** value — reachable through a `777` store — measures a `221`-column line today.

**`F-3` — marker immunity** (`PD-R-55`, `DEV9-R-03`). The literal ` (recommended)` is removed from a label **at print**, after masking and before the budget, and **every** occurrence removed rather than the label truncated. The store keeps what the producer said; a store-side refusal is neither required nor sufficient, because `R-A-25`'s unmarked fixture must end at `0` occurrences on a row already written. Measured: endorsed `2`→`1`; unmarked `1`→`0`.

**`F-4` — the capture normalisation inside `R-A-24`'s `*Check:*`** (`SS9-R-02`). The check measures the block's own bytes; a capture is normalised with `tr -d '\r'` before measurement, **and** the block the verb returns must carry no carriage return of its own — otherwise normalisation would hide one. Measured: raw `1`/`10`, normalised `0`/`0`.

### 3.4 `D-04` — replacement, refusal, selection; one new writer, and only in `retry()`

- **Replacement** (`R-A-40`): one `write()` transaction deletes the attempt's **options first**, then its questions, then inserts. The order is forced: `question_options` references `questions` with `ON DELETE NO ACTION` and the constructor sets `foreign_keys = ON`, so a plain `DELETE FROM questions` with options present raises `IntegrityError` (`DBA9-R-01`).
- **Refusal** (`R-A-39`): a recording that would replace a row whose `state` is not `open` raises one `WorkflowError` **before** the delete, because after it no row is left for a conflict test to see — a guarded upsert is structurally impossible as a way to preserve an answer (`DEV9-R-04`, `DBA9-R-04`). The invariant of record is a `BEFORE INSERT` trigger created by `_migrate_register` with a presence read, because `ALTER TABLE` cannot add a `CHECK` and a rebuild is unavailable inside `write()` (`DBA9-R-05`).
- **Selection** (`R-A-41`): `retry()` marks the superseded attempts' open rows `withdrawn` in its own transaction; the block reads only the attempt each step currently holds. Selection alone is **not enough** and the plan says so: between `retry()` and the next `claim()` there is no current attempt, and a join-only implementation would print `No open questions` with rows open — the same false negative as `RV-01` (`DBA9-R-02`).
- **No new writer of `answered`.** `R-A-23` records the answering limb as unenforced; `withdrawn` gets exactly one writer, and the answering route lands its own clause with its own carrier (`DEV9-R-06`).

### 3.5 `D-05` — the new clauses land in a new Part A `## 21`, undeclared, and the `SE-2` reading is stated

`R-A-34`…`-36` cannot land in `## 20`: that section's own preamble says it "restates no behaviour clause", and three behavioural clauses there would falsify it — `RV-04`'s class reintroduced. They land in a new **`## 21`**, **outside** the eight declared security locators, so `test_spec_blob_pin`'s set equality is unmoved (measured delta: missing `[]`, stray `[]`, duplicated `[]`).

**The reading is stated because the term carries two.** This write uses the **declared-locator** reading, under which `SE-2`'s earlier event (b) is **not** fired: no declared heading is edited and `R-A-12`…`-14` are untouched. Under the **content** reading — the one `docs/releases/v2.3.0.md:13` itself used — `## 21`'s clauses are inside the set and `SE-2` (b) fires. **The ambiguity cannot be closed this cycle**: a clarifying sentence would have to go into `### 11.2`, itself a declared heading, and writing it would fire the trigger. The clarification is **owed at the landing that re-issues `SE-2`**, and until then no artefact may describe `SE-2` as discharged (`ARC-R-07`: dormant, not discharged).

### 3.6 `D-06` — `AD-01`/`AD-02` inherited, `AD-03`/`AD-04` minted, and the addendum the reader must not lose

Verbatim, unaltered in every later plan that touches the surface (`ARC9-R-03`):

> `AD-01` and `AD-02` are inherited **as written** by this revision: it lands no served surface, so neither the reader's surface ruling nor the eight-path route set is reopened, amended or restated here, and each may be reopened only by a recorded ruling of the `architect` that names the served renderer dereferencing a withheld name.

Two records are minted, transcribed in the task note's annex:

- **`AD-03`** — *the store's schema is not trusted.* The store owns no trigger of its own, the file is writable by any local account, and the one constructor is the only place that can say so. Its measured properties are the only ones citable: `SQLITE_DBCONFIG_ENABLE_TRIGGER` off, FK enforcement intact, `foreign_key_check` empty. `TRUSTED_SCHEMA` and `DEFENSIVE` are **not** substitutes and no row cites them (§8.3).
- **`AD-04`** — *one connection constructor owns the migration; a verb's read-only character is a property of the open, never of the verb; the architecture's only read-only open is the deferred reader's, and it does not exist.* Grounds: one `sqlite3.connect` in the control plane (`state.py:150`), five construction sites, a pre-landing store migrated by any verb, and a workspace with no store **created** by `questions` (`ARC9-R-01`, `-02`, `TS10-R-15`).

**The addendum** (`ARC9-R-04`): a later reader implements the six read members and hands the renderers **plain rows and a path it derived itself**; it does not hand `orchestration/views.py` a `Store`, because that module dereferences `store.directory`, `store.lock` and `store.recover`, all three withheld by `AD-01`. Recorded now, because a reader written before this sentence would be non-conforming before it was written.

### 3.7 `D-07` — `I9` is a security control; no disposition of `OD-4` changes

The `itso` measured `777`/`777` and an inert `chmod`; the `dba_dwh_specialist` measured that no mode gate can pass on this mount and that the root is carried by **five** constructor sites plus a sixth path-carrier that constructs no store (`agents.py:317`, `acp-servers.json`) — so "six sites" is right by accident and wrong as a list (`DBA9-R-10`). Under `ITSO-R-03` a store only the operator's account can write removes the enabling precondition of twelve identifiers. `OD-4` stays a **reservation**, its acceptance is the operator's, and the hard gate stands: **no listener before `I9` lands**. `I9`'s check is a reconciliation in a temporary root — integrity pragmas, object census, transcript and lock reconciliation, and an access attempt from a principal other than the owner — because a `stat` proves nothing here.

### 3.8 `D-08` — the cost of the write, and what it owes

Measured by `SS9-R-10`: one blob; `AUTHORITY_SHA256` and `AUTHORITY_LINE_COUNT` move (`3498` → the writer's value; a projection exists and **no row may pin it**); `PINNED_COMMIT` moves at `C2`; `MONITORING_*` and `ACHAT_WEB_*` unchanged; **`DECLARED_HEADINGS` unchanged**; `AMENDED_BLOCKS` gains `## 21`; the id walk gains nine; the `S1` walk gains its marker; the parity invariant moves with the keyword count, which is why §3.2 fixes one keyword per clause. Owed at the new blob before the next landing: a **gate record** naming blob, issuer, stamp and per-increment verdict, and an **ITSO re-verdict** — which will read `WITHHELD` again, because `RV-03` is not a blob defect. `R-A-34` is what makes that record a condition rather than a courtesy (`SS9-R-06`: the tree holds one gate record with content and one sentence asserting four re-issues with no verdict, issuer or stamp).

### 3.9 `D-09` — what counts as evidence

Inherited from `ARC-R-04` and re-stated because this cycle's rows are mostly counts: **a count over a `grep` whose operand does not exist exits `2` and prints nothing, and is not evidence.** Every count row states its exit status or uses an index form, a `unittest` module that errors, or a set equality against a non-empty set. Three further guards, each measured here: a total cannot separate a claim from a disclaimer (`conformance` `2`, `width` `3`, all inside disclaimers — `TS10-R-20`); a mode read cannot fail on this mount, so no row may assert a mode; a redirected artefact carries CRLF, so no width row may run on a raw capture.

### 3.10 `D-10` — the schema fingerprint keys on objects

`S1`/`S2` pin the store's shape on the table set, the `runs` columns, the identity pair and `journal_mode`, never `schema_version`. After `R-A-39`'s trigger and `R-A-37`'s bound, a store that predates them is **byte-different and shape-equal** under those keys, so `S1` would accept an unguarded register. The trigger set and the partial index name join the fingerprint (`DBA9-R-11`); the presence read it needs is the one the migration already performs.

### 3.11 `D-11` — the change-control rule lands in `docs/team-workflow.md`, not the authority

The rule is operational; the authority is a product specification, and a second home for a planning rule would conflict with `AGENTS.md` under "most recent spec wins". `AGENTS.md` already carries the norm — what is missing is the operational definition of a cell change and its record (`DOC9-R-03`), with a mechanical check: the id set of `git diff <approved-base>..<tip> -- <plan>` filtered to acceptance rows equals the id set of the tip's change table, and the plan's H1 names that revision. The check is **red today**: five ids changed against zero table rows.

### 3.12 `D-12` — the rulings this cycle must not silently reverse

`ARC9-R-12`'s table is adopted whole: `ARC-R-01` (`AD-01`'s lifetime), `ARC-R-02` (the read contract may not be pinned whole), `ARC-R-03` (one route enumeration, never outside `spec/`), `ARC-R-04` (the absent-subject rule), `ARC-R-05` (deferred terms stay withheld), `ARC-R-06` (`R-A-26` is identity only — a store stamped `0x41434854` is opened and added to, measured twice), `ARC-R-07` (`SE-1` stays dormant), `ARC-R-08` (the `ImportFrom` erratum). Plus two by rule: a clause lands only with a carrier inside its landing's approved set; and **no read path writes an audit row** — the second reason `AD-03`'s declaration, which writes nothing, is the right shape.

### 3.13 `D-13` — `RV-03` is not an increment, and nothing here defers it

`ITSO-R-01` raises the in-range set from three to **fifteen**, one 9.2 Critical. Integration needs both independent approvals on the same commit (`AGENTS.md`, step 3), and `WITHHELD` is not one. The corrections proceed **on the branch**; the landing waits for an instrument the operator owns. `RV-03` blocks no increment, is cancelled by none, and is recorded as a risk acceptance nowhere.

### 3.14 `D-14` — the two findings this step raises that the review does not

- **`ARC9-R-10` → `Q3`.** `current()` is `next(step for step in steps if status != 'passed')` and `None` is the only completion signal, so deleting a run's `attempts` and `steps` turns a pending run into `completed`, and `run_steps` then reaches `deliver()` — a merge and a push with the console's credentials. Measured by the architect and confirmed by the tester with `deliver` patched (call count `1`, nothing executed). Any local account that can write the store can do it. Outside the review's scope and the request's, so it is **posed, not planned**: option 1 authorises `R-9`; option 2 charters the recorded-fact fix with `I9`; option 3 leaves it, recorded.
- **`ARC9-R-02`, corrected in scope.** Four shipped documents claim no-writes behaviour the one constructor cannot honour (`docs/monitoring.md:130`, `:133`, `:183`, `docs/orchestration.md:311`, `:417`, `README.md:242`, `docs/design/agent-monitoring.md:65`). One sentence each, by each page's owner, in `R-7`; the correct pattern already exists — `docs/monitoring.md:122` qualifies the **subject**, never the verb.

---

## 4. Increments

Conventions: `PY = ./.venv/Scripts/python.exe -B`; suites run `cd tests && ../.venv/…`; previews under `build/previews/`; **any store probe uses a Windows-absolute temporary root with `cwd=` set explicitly** — a WSL `mktemp -d` workspace makes the console's relative store path fail (`TS10-R-04`).

| # | Outcome | Owner | Paths | Depends on | Gates |
| --- | --- | --- | --- | --- | --- |
| **`R-1`** | *The block prints whether or not the store answers* — a refused register write changes neither the sentence nor the block | `developer` | `orchestration/__main__.py`, `orchestration/views.py`, `tests/test_orchestration_no_stdin.py`, `tests/test_orchestration_questions.py` | — | `tester`, `itso` |
| **`R-2`** | *One marker, on the row that carries it* — and none where none is endorsed | `developer` | same four (sequenced) | `R-1` | `product_designer`, `tester` |
| **`R-3`** | *The register is replaced, not merged; an answer is never erased; the verb reads the live attempt* | `developer` | `orchestration/state.py`, `tests/test_orchestration_questions.py` | `R-2` | `tester`, `itso`, `dba_dwh_specialist` |
| **`R-4`** | *The duplicated heading is replaced and cannot recur* | `documentalist` | `docs/monitoring.md`, `docs/orchestration.md`, **`tests/test_docs_headings.py`** (new) | — | `tester` |
| **`R-5`** | *The authority pins the block's form, the register's semantics and the release gate* — `D-01`'s eleven texts, `C1`/`C2` | `spec_specialist` | `spec/acpgen_and_monitor.spec`, `tests/test_spec_blob_pin.py`, `tests/test_spec_truthup.py`, both mirrors | `R-1`…`R-3`, the `F-1` gate | spec gate **at the new blob**, ITSO, `documentalist`, `product_designer` |
| **`R-6`** | *Two constant closing lines, the ordinal rule, and no dead wrapper* | `developer` (code) + `product_designer` (design pages) | `orchestration/views.py`, `tests/test_orchestration_questions.py`, `docs/design/questions-block.md`, `docs/design/interaction-guidelines.md`, `docs/design/component-inventory.md`, `docs/design/agent-monitoring.md` | `R-5` | `product_designer`, `tester` |
| **`R-7`** | *The record tells the remediation's story, and the plan can no longer be edited under its own feet* | `documentalist` (+ `itso` token, `dba_dwh_specialist` census) | `docs/tasks/orchestrator-gui.md`, `docs/README.md`, `CHANGELOG.md`, `docs/team-workflow.md`, `docs/releases/v2.3.0.md` (facts), `docs/tasks/acpgen-v2.3.0-closure.md` | `R-1`…`R-6` | `spec_specialist`, `tester` |
| **`R-8`** | *The conformance guard cannot be softened* | `product_designer` → `tester` | `tests/test_design_checklist.py` | — | `tester` |
| **`R-9`** | *conditional on `Q3` option 1:* a run whose steps are gone is not complete | `developer` | `orchestration/__main__.py`, `orchestration/state.py`, `tests/test_orchestration_state.py` | `Q3` | `tester`, `itso` |

**Order:** `R-1 → R-2 → R-3 → R-5 → R-6`, with `R-4` and `R-8` parallel, `R-7` last, `R-9` after `Q3`. **Smallest runnable preview: `R-1` alone** — three minutes, no listener, no fixture: retry a run that has a question and confirm the count does not rise; hold the store from a second console and watch the sentence and the block print with one `Error:` line. Artefacts are captured through `tr -d '\r'`.

**What an increment is not.** None is a redesign: each changes behaviour a clause already requires, except `R-9`, which is gated on a decision.

---

## 5. Task order, ownership, gates

Paths per task are the ones in §4; the table below records the **re-declared slots** and the gates, which is what the parent plan's §5 cannot supply because its slots are spent.

| Task | Owner | Slot status | Gates |
| --- | --- | --- | --- |
| `T-R1` | `developer` | `views.py`/`__main__.py` **re-declared**, one writer across `R-1`, `R-2`, `R-6`, sequenced, never parallel | tester, itso |
| `T-R2` | `developer` | same slots, sequenced | product_designer, tester |
| `T-R3` | `developer` | `state.py` **re-declared**, one writer across `R-3` and `R-9` | tester, itso, dba |
| `T-R4` | `documentalist` | `tests/test_release_docs.py` has **no** slot this cycle — that is why the heading check goes to a **new** module; `tests/test_static_scans.py`'s declared subject is AST set-equality, so it cannot host a Markdown predicate | tester |
| `T-R5` | `spec_specialist` | `tests/test_spec_truthup.py` and `test_spec_blob_pin.py` are `T-R5`'s alone | spec gate, ITSO, documentalist, product_designer |
| `T-R6` | `developer` + `product_designer` | design pages have one writer; `interaction-guidelines.md` and `component-inventory.md` are **re-declared** | product_designer, tester |
| `T-R7` | `documentalist` | one writer for the note; the release document's **facts** only, its verdict token is the `itso`'s | spec_specialist, tester |
| `T-R8` | `product_designer` → `tester` | `tests/test_design_checklist.py` **one** slot, **re-declared**, sequenced — **not** the documentalist | tester |
| `T-R9` | `developer` | conditional | tester, itso |

**One inversion, stated because v8's rule is spec-first.** For `F-1` the **code lands before the clause** (`R-1`'s renderer, then `R-5` pins from the landed bytes), because a clause must not be pinned against text that does not exist — the error `TL9-R-07` records about `B-1`. Every other amendment is pinned first and implemented after.

**Sequencing rule.** Each path has exactly one writer slot, *exclusive* or *sequenced*; a sequenced slot's later task base must contain the earlier commit (`git merge-base --is-ancestor`). Concurrent writers stay in separate worktrees cut by full SHA; `tester` and `itso` verify the **same** synchronized commit in independent sessions. A task that finds a path it does not own already modified stops and reports. `pyproject.toml` has **no writer** (`ARC-12`).

---

## 6. Acceptance checks

`cwd` is the repository root unless stated; `PY` = `../.venv/Scripts/python.exe -B` under `cd tests`. **staged** = red at the base, green at the landing; **guard** = green at the base and must stay green, so it cannot be staged; **record** = pins no live figure.

### 6.1 The rows

| # | Requirement | Command | Baseline at `d1c4879` | Expected at the landing | Kind | Plant |
| --- | --- | --- | --- | --- | --- | --- |
| `AC-R01` | `R-A-42`: sentence **and** every question print when the register write fails | `cd tests && PY -m unittest test_orchestration_questions.RegisterFailureTests` (new class; the module imports `mock` for the first time) | **red**: `IntegrityError: register refused` escapes; the question text is absent at `max_retries` 0 **and** 3; the caught shape prints the sentence then `No open questions for <RUN>.` | exit `1`; stdout carries the sentence, each question and the block; stderr exactly one `Error:` line | staged | print from the store again; delete the `except sqlite3.Error` arm |
| `AC-R02` | a locked store is a one-line refusal, and `R-A-20` is not engaged because no step ran | `cd tests && PY -m unittest test_orchestration_cli_errors` | **green**: `OperationalError` from `store.recover()`, `main()` maps it, exit 1 | unchanged | guard | remove `sqlite3.Error` from the mapper |
| `AC-R03` | `R-A-24`: at most one marker per question, against data | `cd tests && PY -m unittest test_orchestration_questions.MarkerImmunityTests` | **red**: `  1) close (recommended) (recommended)`, `2` occurrences; `grep -c 'recommended)' tests/test_orchestration_questions.py` → `0` | one occurrence; `F-3`'s removal; width ≤ 80 | staged | a label carrying the literal; and removing the removal |
| `AC-R04` | `RV-02`: no document carries a run-on heading | `cd tests && PY -m unittest test_docs_headings` | **red**: `docs/monitoring.md:89`, `docs/orchestration.md:167`; `0` elsewhere; a fence-blind scan reads `4` (two are fenced comments) | `0` on every tracked `.md`; the heading once per file | staged | re-glue any heading |
| `AC-R05` | `AC-33b`: a blocked cell cannot be softened | `cd tests && PY -m unittest test_design_checklist` (`Ran 46`) | **red**: `met` and `conforms …` conflict; `compliant … satisfies`, `passes`, `compliance … demonstrated`, `satisfied` → `0` | all six red; `31` blocked rows clean; the five `blocked (BLK-WEB-RENDER)` cells unchanged in words | staged | `met` (control) and `WCAG 2.2 AA compliant and fully satisfies SC 1.4.4` |
| `AC-R06` | `R-A-40`: the register is replaced as a set | `cd tests && PY -m unittest test_orchestration_questions.RegisterReplacementTests` | **red**: `['a','b','c']` then `['z']` → `['z','b','c']` | `['z']`, options likewise, one transaction, `foreign_key_check` empty | staged | restore the per-ordinal upsert |
| `AC-R07` | `R-A-41`: a superseded attempt does not print | same module, `AttemptScopedRegisterTests` | **red**: open attempts `[1,2]`; the block prints `Q1/2 old` and `Q2/2 new`; no shipped writer of `answered`/`withdrawn` | one attempt; superseded rows `withdrawn` in `retry()`'s transaction; the retry window prints the empty state, never a stale question | staged | delete the withdrawal statement |
| `AC-R08` | `R-A-39`: a recorded answer is not erased | same module, `RecordedAnswerTests` | **red**: `('answered','yes','operator')` → `('open', None, None)`; `foreign_key_check` empty | one sentence, no partial change, the row intact, `INSERT OR REPLACE` gone from the recorder | staged | re-add the clause; and a plant that keeps the code fix but drops the trigger |
| `AC-R09` | the write is paid once, and its cost is as recorded | the pin pair before and after each commit; `cd tests && PY -m unittest test_spec_blob_pin` at `C1` and `C2`; `test_spec_truthup`; the id and `S1` walks | `c607f6d6…`/`3498` at `5668747`; guard set `Ran 189` | two pairs; red at `C1` by design, `OK` at `C2`; `DECLARED_HEADINGS` unmoved; `AMENDED_BLOCKS` gains `## 21`; the id walk carries the nine | staged | revert one constant in the pin |
| `AC-R10` | `F-1`: the block's last two lines are the pinned pair | `grep -n 'QUESTIONS_CLOSING' orchestration/views.py`; the block tail; `cd tests && PY -m unittest test_orchestration_questions.ClosingLineTests` | **red against `F-1`**: shipped wrap `(79, 18)`; sentence `98`; header `80` | the pair read **from the constants** (`59`/`38`, `sum + 1 == 98`); clause and design page agree byte for byte | staged | change one constant's width |
| `AC-R11` | `F-2`: no line above 80 for any stored ordinal, and `_wrap` gone | `cd tests && PY -m unittest test_orchestration_questions.OrdinalTotalityTests`; `grep -rc '_wrap' orchestration/` | **red for a TEXT ordinal**: a 200-character value prints a `221`-column line; **green for every `INTEGER`** (largest budget `43`); `_wrap("a"*120+" b", 80)` → `[120, 1]` | `-` outside `1..999`; no line above 80; `_wrap` absent | staged | a TEXT-ordinal fixture through a store write |
| `AC-R12` | `RV-17`/`RV-18`'s arithmetic is a guard, not a staged row | `cd tests && PY -m unittest test_orchestration_questions.OrdinalBudgetTests` | **green**: budgets `74/73/72/71` for `99/999/1000/12345`; the 64-bit ceiling gives `43` ≥ the 17-column mask floor | the same assertion over `1..999` | guard | none is possible — that is the finding |
| `AC-R13` | the record is complete and the cells are change-controlled | `git diff e3a06b0..HEAD -- docs/plans/ \| grep -cE '^\+\| AC-'`; the tip's change table; `grep -c '^## ' docs/tasks/orchestrator-gui.md`; the retention rows; `cd tests && PY -m unittest test_release_docs test_docs_headings` | **red**: `5` cells changed, `0` table rows; the note has `10` sections; the retention table names the transcript residue only | `0` unexplained cell changes; every change named; the note's sections re-recorded; one row per corpus (`questions.text`, `question_options.label`, `runs.request`, `steps.args`, `run_env.value`, `agents.endpoint`, `sandboxes.path`, `audit`, `tokens`, the locks, the transcript residue) | staged | edit one cell with no bump; delete one retention row |
| `AC-R14` | `ARC9-R-10` (only under `Q3` option 1): an emptied run does not reach delivery | `cd tests && PY -m unittest test_orchestration_state` with `deliver` patched | **red**: `current()` → `None`; `status_lines` → `completed`; `run_steps` → `Run completed.`, exit `0`; `deliver` called **1×** | one sentence refusing the run; `deliver` call count `0` | staged | the deletion is the fixture; remove the refusal |
| `AC-R15` | no console verb is documented read-only | `grep -n 'read-only' docs/monitoring.md docs/orchestration.md docs/design/agent-monitoring.md README.md`; `cd tests && PY -m unittest test_release_docs` | **red**: the claims at `docs/monitoring.md:130`/`:133`/`:183`, `docs/orchestration.md:311`/`:417`, `README.md:242`, `docs/design/agent-monitoring.md:65`; the verb itself migrates a pre-landing store (digest and mtime both move) | each claim qualified by its **subject** (the pattern at `docs/monitoring.md:122`); `AD-04` transcribed; the migration asserted **positively** | staged | plant a "read-only"; and a row asserting no digest movement |
| `AC-R16` | the counts are a shape, not constants | the full suite; the guard set; per module | full suite `Ran 1566`, `OK (skipped=11)`; guard set `Ran 189`, `OK`, `28/12/46/28/21/54` | the landing's own `(N, S, {module: count})`: the guard total equals its per-module sum; every delta attributable to a module a row names; `N` never falls and `S` never rises without a named skip | record | — |

**Withheld:** `ARC9-R-08`'s row (§8.3); `RV-18`'s plant is withdrawn as vacuous (`TS10-R-11`). No withheld row stands in for an obligation a staged increment lands.

### 6.2 The five reconciliations applied to the tester's set

1. **`RV-01` split in two** (`TS10-R-01`) — adopted: `AC-R01` staged, `AC-R02` a guard; the review's reproduction conflated them and the plan says so.
2. **`RV-18`'s plant refused** (`TS10-R-11`) — adopted: `AC-R12` is a guard; the clause limb survives on a different ground, the **TEXT** ordinal (`ARC9-R-06`), which `AC-R11` stages.
3. **`AC-30`'s `clarification loop → 0` limb refused as vacuous** (`TS10-R-20`) — adopted: the row cites the two assertions that already ship (`R-A-30`'s seven stage markers in order; `R-A-31`'s `11 == ls agents/*.md`) and adds nothing of its own.
4. **The `(59, 38)` pair refused until stated** — adopted by stating it: `F-1` is frozen in §3.3 and gated by `product_designer` before `R-5` writes it; `AC-R10` reads the constants, never recomputes a wrap.
5. **`ARC9-R-08`'s crash row refused** — **not resolved here** (§8.3): two sessions measured the class and disagreed on payload, locus and mitigation. The row is withheld; the control is assigned to `I9`.

---

## 7. Role contributions — what each gave, and where it stands

### 7.1 The ten sessions

| Role | Contribution | Status |
| --- | --- | --- |
| `team_lead` | `TL9-R-01`…`-10`, `TL9-N-01`: the v8 gate re-issues were never paid and no artefact records them; `RV-12` is a criterion change by the writer it measures; the id pinning is a scope addition; **exactly one** further write; `RV-03` blocks the landing and the operator owns the instrument; `RV-05`'s premise refuted; the design gate precedes the write; `RV-09`'s two owners collapse to one slot; stale anchors | Delivered. **No nested delegation (fifth session)**; its ten briefs and its arbitration were dispatched from the primary thread. Verdict: *approve as a material revision carrying five correction increments, one authority increment ordered first, `RV-03` outside every increment, the three gates re-issued with evidence.* Eight increments here, not five: `R-4` and `R-8` were added by specialists and `R-9` is conditional — the divergence is stated, not hidden |
| `analyst` | `AN-R-01`…`-21`: 24 request elements re-walked (6 delivered, 3 delivered-with-defect, 9 deferred, 5 refused, 1 out); the register's defects as **functional** requirements; §2.5's four rows re-measured (2 closed, 2 open); three operator questions | Delivered. Its numbering is re-allocated (§3.1); its read-contract clause refused with the rule |
| `spec_specialist` | `SS9-R-01`…`-15`: the clause must pin the wrap and no shorter sentence exists (`85`/`86` measured); the capture normalisation folds into the existing `*Check:*`; `R-A-32`'s needle replaced; review §8.3's texts **cannot** be pinned verbatim; `## 21` must stay undeclared; **four** gate re-issues unrecorded, not three; `AC-07` is five pairs | Delivered. Gate: *admits the truth increments and the write frozen as §3.3; withholds `RV-12` until authorised and the `SE-2`-adjacent step* |
| `product_designer` | `PD-R-53`…`-61`: `F-1`'s pair and why the sentence keeps its bytes; `F-3` as a print rule; the ordinal rule as numbering; the widened **row-scoped** guard and the three prose lines that would redden without it; **the v8 design gate was not paid and was not payable against `B-1`** | Delivered. Impact **material**; gate re-issued in §8.4 |
| `itso` | `ITSO-R-01`…`-14`: **fifteen** identifiers, one 9.2 Critical; the DoS reproduced; the `777` store as enabling precondition; the stale release blob; three of thirteen distributions evidenced; six clause texts; five French questions | Delivered. **`WITHHELD`** at `c607f6d6…`/3498; listeners withheld; nothing lifted. Its `-34`…`-39` allocation adopted |
| `developer` | `DEV9-R-01`…`-10`: the fix's shape (one adapter, no second renderer); the failure shapes and deterministic fixtures; immunity at print; replacement with the FK order; refusal not upsert; `_wrap` deleted; six increments, one writer per path; the id contention | Delivered. Could not reproduce `ITSO-R-08`'s payload and said so |
| `dba_dwh_specialist` | `DBA9-R-01`…`-12`, `-N-01`: options-before-questions forced by `NO ACTION`; the naive fix deletes an answer; `retry()` owns the withdrawal; the trigger is the only invariant surviving a legacy store; `ALTER TABLE` cannot add a `CHECK`; `tokens.id` is 64-hex verified; nine typed columns, one mask; `I9`'s reconciliation; five constructor sites plus a sixth path-carrier; **pipeline impact nil**, measured at import, file and schema level | Delivered. Its four provisional ids re-allocated into `-37`…`-42` |
| `architect` | `ARC9-R-01`…`-12`: the verb may never be documented read-only; `AD-01`/`AD-02` inherited verbatim; the ceiling belongs to the test and the clause shape; `_wrap` deleted; the open path declares schema trust; the stamp is not a recognition and three of ten names are guarded; **completion inferred from absence reaches `deliver()`**; five carriers of one sentence | Delivered. Its crash measurement is **contested** by the tester (§8.3); `ARC9-R-10` carried to the operator as `Q3` |
| `tester` | `TS10-R-01`…`-20` and sixteen re-cut rows: `RV-01` split; the read-only fixture is `PRAGMA query_only` because a Windows read-only file still accepts SQLite writes; the crash row refused with a measured floor the declaration does not move; the WSL-cwd trap; `AC-30`'s limb vacuous; the shape rule replacing fixed counts | Delivered. **`PLAN-REJECT` for the row set as cut, increment set acceptable on the replacements** — §6.2 records each |
| `documentalist` | `DOC9-R-01`…`-13`: the heading repair is a **replacement**, not a split, with the control that distinguishes them; the heading check belongs in a new module; the five-cell change table with the commit that measured each; `AC-30`'s disposition; three retention rows with the schema counts corrected; the release document's factual re-anchor and what it may not write; the notice template's own defect | Delivered. It refused every read-only claim about a console verb and every claim that the remediation closes `RV-03` |

### 7.2 Availability and independence

No required role unavailable. One **process** gap: the `team_lead`'s runtime exposes no delegation tool, so waves were dispatched from the primary thread — fifth session — which is why its briefs are reproduced rather than referenced. One **source** gap: KEV, the GitHub advisory API and the PSF `www` pages refused automated access, so no KEV membership is claimed or denied and the verdict stays `WITHHELD` on that limb alone. Independence: ten separate sessions, each briefed with role id, profile path and `AGENTS.md`, none sharing a context with another or with the parent plan's sessions; `tester` and `itso` sign the same commit only at integration, and at this phase neither signed one.

### 7.3 Per-increment design impact

| Increment | Impact | Reason |
| --- | --- | --- |
| `R-1` | **narrow** | Happy-path bytes unchanged; the failure path prints an `Error:` line where the block used to be, so its sentence enters `interaction-guidelines.md` §3.3's verbatim table and the tone rules |
| `R-2` | **material** | Changes printed bytes on the row a person reads, including the interactive prompt, which today shows no marker at all |
| `R-3` | **narrow** | The form is untouched; *which* questions print changes, and the counter `n` must equal the printed count |
| `R-4` | none | No `surface:` marker, no design artefact, no user-visible string |
| `R-5` | **material** | Pins the block's presentation, so its gate cannot compare bytes to a wording that does not exist — hence §3.3 |
| `R-6` | **material** | `F-1`, `F-2` and the deletion of `_wrap` change the block's bytes and the design pages' rows |
| `R-7` | narrow | One disclosure row and one design sentence (`PD-R-58`) |
| `R-8` | narrow | No operator-facing bytes; it is the evidence vocabulary of an artefact the design role owns |
| `R-9` | none | A refusal sentence on a path no surface renders |

Count: **4 material, 3 narrow, 1 none** over eight increments, with `R-9` conditional. `R-4`'s none is not "nothing to look at": the two documents carry no `surface:` marker, are not in `SURFACE_PAGES`, and no design artefact owns them, so the design dimension is genuinely untouched.

### 7.4 The four ID spaces

Each finding id belongs to exactly one document and every citation names its document inline. This step's rows are `TL9-*`, `AN-R-*`, `PD-R-53`…`-61`, `SS9-*`, `ITSO-R-*`, `DEV9-*`, `DBA9-*`, `ARC9-*`, `TS10-*`, `DOC9-*`; this document's decisions are `D-01`…`D-14`, its frozen texts `F-1`…`F-4`, its rows `AC-R01`…`AC-R16`. The parent's `TL8-*`…`ARC-R-*` are cited only as the record of an earlier step.

---

## 8. Gaps, contested findings, governance, and what the operator must decide

### 8.1 Gaps no increment closes

The `777` store, the inert `chmod` and the at-rest residue (`I9`, re-ranked, `D-07`; the hard gate stands) · fifteen in-range advisories (`Q1`…`Q4`) · KEV, GitHub advisories and PSF `www` (refused; the verdict stays `WITHHELD`) · real assistive-technology traversal (`blocked (BLK-WEB-RENDER)`; `AC-R05` measures structure headlessly and never cites traversal) · the `answered` limb of `R-A-23` (still unenforced; `R-A-39` makes the erasure a named defect, the answering route lands its own clause) · `SE-2`'s two readings (`D-05`) · `AN-R-16`'s tkinter keyboard reach (out; owner recorded).

### 8.2 Corrections this plan applies — including to the review and to itself

| Claim | Correction |
| --- | --- |
| `RV-01`'s reproduction ("the contention a concurrent `orchestration start` produces") | On a **locked** store no step ran, so no questions were lost; the defect shape is the refused register write (`TS10-R-01`) |
| `RV-02`'s direction ("split the line into the two headings it names") | The real headings survive at `:120`/`:193`; splitting would mint a second heading and an empty duplicate section — remove the glued prefix (`DOC9-R-01`) |
| `RV-05` ("unachievable as written") | The clause is satisfiable; the **plan row's** capture method is the defect (`TL9-R-06`, `TS10-R-05`) |
| `RV-18` ("an ordinal injected into `question_options` would exceed the budget") | No `INTEGER` reaches the floor (`43` > `17`); the reachable breach is a **TEXT** value (`ARC9-R-06`, `TS10-R-11`) |
| `RV-09`'s owner cell (`tester`/`product_designer`) | One slot: `product_designer` writes, `tester` verifies (`TL9-R-08`) |
| `RV-13`'s severity | LOW as a finding with its clause; the material half is the directory mode (`ITSO-R-13`) |
| `RV-14` ("`run_env` stores granted values in clear" as a data-protection defect) | An **expected display grant** with a designed lifetime; what is missing is the retention row and the table's refusal to constrain a name (`DBA9-R-08`) |
| The parent plan's "root hard-coded at six sites", with a list | Five constructor sites plus a sixth path-carrier that constructs no store (`DBA9-R-10`) |
| The parent plan's "`ON DELETE CASCADE` is defence in depth" | Unobtainable on a legacy store; the explicit statements are the contract (`DBA9-R-05`) |
| The documentalist's own retention census ("nine columns hold typed values and one is masked") | `questions` has 9 columns in total — 8 typed, 1 masked (`DOC9-R-06`); the row carries `PRAGMA table_info` counts |
| This plan's own §7.1 | The Lead's "five correction increments" became eight here; the divergence is stated rather than hidden |

### 8.3 The one finding this cycle leaves contested

**`ARC9-R-08` — a poisoned store can end the console process; two sessions disagree on the mitigation.**

| Session | Payload | Locus | Mitigation claimed |
| --- | --- | --- | --- |
| `architect` | a `questions` trigger whose body is a flat CTE chain, crash above **6218** items | the `record_questions` insert | `SQLITE_DBCONFIG_ENABLE_TRIGGER = False`: crash gone, FK intact, `foreign_key_check` empty |
| `tester` | a view of **10000 nested FROM subqueries**, crash between **8000 and 10000**; five other families at 3000/7000 exit `0` | **prepare** of the poisoned object; `Store.__init__` survives | **not** prevented: `setconfig(1003, False)` leaves it at `253` both ways |
| `developer` | four candidate bodies at depth 8000 | — | not reproduced |

What the plan does, and no more: the **class** is real (both sessions measured a `0xC00000FD` exit); no row claims a control and no increment claims to contain it; `AD-03` is recorded as a decision with a **measured scope** — it stops schema-resident **trigger execution** (`1 → 0`, FK intact) and explicitly **not** the crash class, with `TRUSTED_SCHEMA` and `DEFENSIVE` excluded as substitutes; the control belongs to `I9`'s cycle, because the enabling precondition is write access to a `777` store and an account with that access can delete the file instead; and **the row is withheld** until one canonical payload exists, the row asserts a `subprocess` `returncode` **above** a floor it re-measures, and its subject is stated as *a stored object cannot kill the console* (`TS10-R-03`).

### 8.4 Governance status of this phase

Plan step — **ten independent consultations in four waves** · no required role unavailable; nested delegation unavailable to the `team_lead` (fifth session) and recorded, its briefs dispatched from the primary thread · source gap recorded (KEV, GitHub advisories, PSF) · **the three gate re-issues v8 made a precondition of approval were never paid and no artefact records them** (`TL9-R-01`); this cycle re-issues all three at the remediation tip and states that the v8 gates were unpaid when its implementation began · spec gate: **not** re-run at a new blob, because this cycle has not written the authority; the texts are frozen for the write and the gate is owed at `C2` · ITSO verdict **`WITHHELD`** at `c607f6d6…`/3498, re-issued this session with fifteen identifiers, listeners withheld · design gate **re-issued** on `F-1`'s pair: material for `R-2`, `R-5`, `R-6`, narrow for `R-1`, `R-3`, `R-7`, `R-8`, none for `R-4`, `R-9` · tester: **`PLAN-REJECT` for the row set as cut, acceptable on §6.2's five reconciliations** · **implementation authorisation is not granted by this document; the console owns approval.** Files written by this step: this plan and one `CHANGELOG.md` bullet, nothing else.

### 8.5 What the operator must decide (French)

Cinq questions, chacune avec son option recommandée. Aucune ne repose une question déjà tranchée : `OD-1` (ouvrir la surface web locale), `OD-3` (supprimer les deux miroirs) et `OD-4` (accepter le magasin `0777`) restent où vous les avez laissées, et les reports `I2b`, `I4`, `I5`, `I8` et la route de réponse du hub ne sont pas rouverts.

**Q1 — Le catalogue CISA KEV refuse l'accès automatisé (deux URL officielles, avec consigne de ne pas réessayer) ; c'est le dernier trou de consultation.**
1. ***(recommandé)*** **Vous le consultez vous-même** et vous consignez URL, instant UTC et résultat par identifiant. Coût : quelques minutes ; effet : le trou est fermé et le verdict peut nommer une base de preuve complète.
2. **Acceptation écrite et bornée du trou**, nommant le blob, la date d'expiration et la règle de réexamen.
3. **Retenir** : le cycle ne lande pas, et le KEV n'est pas le seul blocage.

**Q2 — CPython 3.14.7 porte `CVE-2026-19445` (9.2 CRITIQUE) et `CVE-2026-19553` (7.6), corrigées en 3.14.8.**
1. ***(recommandé)*** **Mettre à niveau vers 3.14.8 et re-mesurer** (suite complète, jeu de garde `189`, `sqlite3.sqlite_version`), puis réémettre le verdict au nouveau blob.
2. **Acceptation écrite et bornée** des deux identifiants, avec la preuve d'inatteignabilité déjà mesurée (`0` appel `ssl` de première partie, `0` `check_hostname`, aucun serveur TLS dans l'arbre).
3. **Retenir** : pas de livraison.

**Q3 — Découverte hors périmètre de la revue : l'achèvement d'une run est déduit de l'absence de lignes, donc toute écriture sur le magasin atteint `deliver()` (mesuré : supprimer `attempts` et `steps` transforme une run en attente en « completed » et le code appelle la livraison — fusion et push — avec les identifiants de la console).**
1. ***(recommandé)*** **Autoriser le garde-fou `R-9`** : refuser la livraison quand l'ensemble des étapes n'est pas celui que la run déclare, et refuser une run sans étape. Coût : un incrément court, sans écriture d'autorité.
2. **Encadrer la correction complète** (l'achèvement devient un fait enregistré) avec `I9` ; le garde-fou court ne lande pas ce cycle.
3. **Laisser tel quel**, constat enregistré et propriétaire nommé — sachant que tout compte local peut écrire le magasin.

**Q4 — SQLite 3.50.4 porte douze avis en portée (quatre 7.8 HIGH, sept MEDIUM, un LOW) ; le correctif commun est 3.54.0 et la version embarquée par CPython 3.14.8 n'est pas mesurable ici.**
1. ***(recommandé)*** **Fermer la précondition plutôt que la version : sortir le magasin de portée des autres comptes (`I9`)** — déplacement hors du montage où `chmod` est inerte, migration, puis preuve par une tentative d'accès depuis un autre compte.
2. **Mettre à niveau SQLite vers ≥ 3.54.0** et re-mesurer.
3. **Acceptation écrite et bornée** des douze identifiants, avec la mesure de mode jointe.
4. **Retenir.**

**Q5 — Le bloc imprime `?` à la place des accents (`O? est le dossier ? d?cision`) et le miroir français porte 422 caractères accentués : c'est la langue de votre demande.**
1. **Garder `?`** : aucune écriture, aucun blob déplacé, le bloc reste partiellement illisible.
2. ***(recommandé)*** **Translittérer** (`é`→`e`, `«»`→`"`, `—`→`-`) : l'ASCII de la Part A tient toujours, et la phrase du `?` est amendée dans l'écriture déjà due.
3. **Imprimer de l'UTF-8 pour ce bloc** : amendement plus large (§5.2 item 8 et `R-A-24`).
4. Texte libre.

**Ce que le cycle attend aussi de vous : l'approbation du plan lui-même**, qui est une **révision matérielle de périmètre** — il épingle neuf identifiants (`R-A-34`…`R-A-42`) que le plan approuvé ne nommait pas, en **une seule** écriture d'autorité, et il ne lande rien tant que `RV-03` n'a pas d'instrument.
