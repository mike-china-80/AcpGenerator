# Contributions — the v2.3.0 release cut (revision v1)

Read-only contributions record for [`acpgen-v2.3.0-release-cut-plan.md`](acpgen-v2.3.0-release-cut-plan.md) revision v1. Ten seats: the Project Lead's coordination frame (wave 0), then nine consultations in two waves. Each seat read `AGENTS.md` and its own `agents/<id>.md` from this worktree before acting, and each was told that it would not write, edit or commit anything.

Every rule line and every `*Check:*` line below is quoted from the seat's own return, with its stable finding id. Where a seat corrected the brief it was given, the correction is kept: the base moved during this step and the seats re-measured it.

## 0. The base, and how it moved under the consultations

| Moment | `git rev-parse HEAD` | `git status --porcelain` | Note |
| --- | --- | --- | --- |
| plan step opened | `57ac17e` | 9 paths (7 modified, 2 untracked) | the brief handed to the Team Lead and to wave 1 |
| during wave 1 | `d0341de` | 0 lines | three commits landed: `cfc596d` (re-pin), `dff359e` (workflow and OD documents), `d0341de` (`spec/orchestrator_gui.spec` v1.2) |
| wave 2 and the write | `d0341de` | 0 lines | wave 2 was told the corrected base and the wave-1 rulings |

Every seat that discovered the move said so rather than silently using the older numbers: `AN-01`, `AR-01`, `DB-01`, `SP`-premise, `IT`-premise, `TS-01`, `DV-08`. That is the reason `V0` exists in the plan and the reason `D-14` puts the implementation in its own worktree.

Suite at the corrected base (`d0341de`): `.venv/Scripts/python.exe -B -m unittest discover -s tests` → `Ran 1419 tests`, `OK (skipped=11)`.

---

## 1. Wave 0 — `team_lead` (Project Lead): approve-with-changes

Routing, the rule-6 pre-check, the gate position and the landing skeleton. Quoted rulings the plan adopts:

- Routing: wave 0 `spec_specialist`; wave 1 `analyst`, `architect`, `dba_dwh_specialist`, `itso`; wave 2 `developer`, `tester`; wave 3 `documentalist`.
- On the design seat: *"`product_designer`: must be consulted — impact present, not 'no design impact.' … If the plan parks that spec, the seat still owes a bounded statement — silence is not a no-impact record."* Adopted: the seat was consulted in wave 2 and its no-impact ruling on the `select` prompt is recorded as a ruling.
- On the gate: *"The gate is **not discharged**. The re-pin restores attribution … but it is uncommitted, so no landing may cite it, and `L4`'s verdicts (spec gate + ITSO) must be re-issued at `5364a72a`/3251 — the `ef668c20`/3237 verdict is void."* Adopted as `L3`/`L4`.
- OD pre-check: operator for the at-rest residue, for `SE-2`'s re-issuance, and for the scope of `spec/orchestrator_gui.spec`; `auto` for the landing order against the `achat` plan and for the base absorption.
- Not verified by the seat: the full suite (it re-ran only the pin module), reachability of the six ITSO sources, any review of the new component spec, and whether a delegate is reachable.

---

## 2. Wave 1 — `analyst`: approve-with-changes

| id | Sev | Contribution |
| --- | --- | --- |
| `AN-01` | blocking | the base is `d0341de` with a clean tree, not `57ac17e` with nine dirty paths; `L0`/`L0b` demand landed work and the third file is no longer untracked |
| `AN-02` | blocking | the DEV clause fails its own check: `grep -c 'DEV environment — recommendations after implementation' spec/acpgen_and_monitor.spec` → **2** against the declared `1`; no requirement id; nothing records what it consigns |
| `AN-03` | blocking | the mask findings live only in `docs/plans/*` and must ride the same single write, or `L1` ships against plan prose and the pin moves twice |
| `AN-04` | blocking | `SE-2`'s acceptance ends at "the first of … (b) a write under `spec/` touching `R-A-12`, `R-A-13` or `R-A-14`, or the authority's security clause set", so re-issuance is a precondition, not a trailing condition |
| `AN-05` | blocking | `docs/releases/v2.3.0.md` states a falsified fact: the sentence "the commits that followed the declaration did not move it" is contradicted by `git diff --name-only 5ce5d71..1aaa4e2 -- spec/` |
| `AN-06` | advisory | carry the delivered/unmet split in kind: no Part A count, every `BLK-*`/`NT-*` code at its owner and reopen condition |

Normative wording quoted:

- **F-REL-01.** The release-cut plan SHALL state each measurement against the commit it was taken at and SHALL NOT assign as pending any landing already committed there. `*Check:*` `git rev-parse HEAD && git status --porcelain` → `d0341de…` and 0 lines.
- **F-REL-02.** The DEV clause SHALL be one keyed rule whose check the committed text satisfies, and SHALL name the register carrying what it consigns. `*Check:*` `grep -c '^| DEV-' spec/acpgen_and_monitor.spec` → `0` after the write.
- **F-REL-03.** No security verdict SHALL be recorded at a blob earlier than the last `spec/` write, and `SE-2` SHALL be re-issued before the landing that first carries a `GRANTED` token.
- **F-REL-04.** The release document SHALL claim verdict coverage only where its own command over `<verdict commit>..HEAD` returns no `spec/` path.

Reconciliation: `AN-04` and `SP-06` pull in opposite directions (one wants `R-A-14` touched, the other forbids it). Resolved by `D-04` plus `OD-RC-2`: the write avoids `R-A-14` and the security headings, so the earlier event does not fire by itself, and the `SE-2` state is the operator's decision rather than a side effect of the write.

Not verified: it ran only git, text and filesystem commands plus the pin module; it read no task note and no Part C.

---

## 3. Wave 1 — `architect`: approve-with-changes

| id | Sev | Contribution |
| --- | --- | --- |
| `AR-01` | blocking | the three landings are history; `L0`/`L0b`/`L0c` become verification rows that cite the commits |
| `AR-02` | blocking | binding sequencing ruling: the cut's `L2` lands first; the `achat` plan's hunk A is dependent, contributes no second carrier, and its rows enter the landed register |
| `AR-03` | blocking | the authority requires wording, owner **and acceptance check**; the six fields must therefore be Subject, Owner, Acceptance check, Expiry (UTC), Reopen trigger, Evidence — a set distinct from the risk fields, so the existing field-wise comparison stays green |
| `AR-04` | blocking | the locator must be a numbered `### 11.3`, inserted after §11.2's closing prose and before `## 12. Tests`; a design index resolves `Derived from:` by exactly-one heading equality and `_section()` by heading prefix |
| `AR-05` | blocking | the clause is re-pointed, never deleted: `SE-2`'s Subject and reopen trigger rest on it |
| `AR-06` | blocking | the new component spec coexists *mechanically* but not *normatively*: Part A §2 excludes "a web interface … no sockets, no network listener", and Part B §20.2 calls `V7`-`V15` "the whole permitted surface" |
| `AR-07` | advisory | the release document still claims a verdict at `ef668c20…`/3237 and no test reads those values |

Normative wording quoted:

- **R-PL-01.** The release-cut plan SHALL treat `cfc596d`, `dff359e`, `d0341de` as landed, SHALL cite them by SHA, and SHALL NOT schedule them again. `*Check:*` `git status --short` → empty; `git log --oneline -3` → `d0341de dff359e cfc596d`.
- **R-PL-02.** Within this release cut exactly one commit SHALL write `spec/` apart from a conditional `L7`. `*Check:*` `git log --format=%h -- spec/ d0341de..<head>` → one SHA.
- **R-PL-03.** The register SHALL carry six fields including a field whose label begins `Acceptance check`. `*Check:*` `sed -n '/^### 11\.3 /,/^## 12\./p' spec/acpgen_and_monitor.spec | grep -c '^| Acceptance check |'` → 1.
- **R-PL-04.** The register heading SHALL be `### 11.3 …`, SHALL follow §11.2's closing prose, and its requirement item SHALL carry one `*Check:*` inside that block.
- **R-PL-05.** `spec/orchestrator_gui.spec` SHALL carry no `Version` row and SHALL be recorded as not in force for `v2.3.0` pending the operator's disposition.

Not verified: no full discovery run; no gate or ITSO verdict exists at any blob; the plan file did not exist when it was reviewed.

---

## 4. Wave 1 — `spec_specialist`: approve-with-changes

| id | Sev | Contribution |
| --- | --- | --- |
| `SP-01` | blocking | the clause has no id, no keyword, and its check self-quotes; budget measured at the base: requirements 14, keywords 14, `*Check:*` 15, `^\| v1\.` 11, `^## ` 44, CRLF 0 |
| `SP-02` | blocking | `R-A-10` asserts markers `1..23`; the `1aaa4e2` write added a revision with no `S1` item |
| `SP-03` | blocking | the front matter is gate-blind: `requirement_ids()` walks `AMENDED_BLOCKS`, and the clause is in none of its entries, so the parity test passes by absence |
| `SP-04` | blocking | the two pending plans write **different** texts for the same requirement id; one write only, the other recorded as withdrawn |
| `SP-05` | blocking | the new component spec is admissible in form but non-governing until Part A §2 is amended by an `S1` item; until then, cite it nowhere |
| `SP-06` | advisory | `R-A-14`'s `SE-1` expiry cell contradicts itself; touching `R-A-14` fires `SE-2`'s earlier event, so keep the write off it |
| `SP-07` | advisory | the review plan's `AC-11` states `^ 14` checks where 15 are measured, and `^## ` 45 where 44 is measured — re-measure every baseline numeral |
| `SP-08` | advisory | "the increment register of the part it concerns" contradicts the register's own keying rule: a governance block gets no increment row |

Normative wording quoted:

- **`R-A-15` (the block's requirement id).** One RFC 2119 sentence, one `*Check:*`. `*Check:*` `grep -cE '^\*\*R-A-15 \(' spec/acpgen_and_monitor.spec` → **1**; `grep -c '^\*Check:\*' …` → **15** before the write and **16** after; `grep -c '^| v1\.' …` → **11**.
- **`R-A-10`'s range.** The record SHALL name the marker range it asserts at the current revision. `*Check:*` `grep -cE '^[0-9]+\. \*\*S1-' …` → **24**, and the range sentence reads `` range is `1..24` ``.
- **Gate visibility.** Every front-matter requirement SHALL sit in a heading declared in `AMENDED_BLOCKS`. `*Check:*` the requirement-count probe returns `11` after the write and `10` at the base.
- **Single carrier.** Only one approved carrier MUST describe the requirement's text. `*Check:*` this plan names the id and never reproduces the wording.

Reconciliation: `SP-01`'s budget and `DV-06`'s budget agree except on `*Check:*` lines (15 → 16), which this plan adopts, because the new requirement item carries its own check and the register carries none.

Not verified: no `git fetch`; only two modules run; several documents read in extract.

---

## 5. Wave 1 — `dba_dwh_specialist`: approve-with-changes

| id | Sev | Contribution |
| --- | --- | --- |
| `DB-01` | blocking | the tree is clean at `d0341de`; `L0`, `L0b`, `L0c` are landed |
| `DB-02` | blocking | the new component spec's `-v .acp-orchestrator:/state:ro` mount contradicts a write to the run state and the presence-inference migration; it must be resolved before any landing of that component |
| `DB-03` | blocking | the five data debts are carried three times with different counts; a third writer is the risk; the six `SE-` field rows must stay byte-identical through the write |
| `DB-04` | blocking | `DB-16` has no release-document and no closure-note carrier (`0`/`0`); its only tree occurrence is a task-note index row |
| `DB-05` | advisory | `DB-04` (every open of a v2.3.0 database is a presence-inferred migration) is registered, not paid |
| `DB-06` | advisory | `DB-08` (`staging` accepted at rest) and the token-side debts are registered; a governance landing does not fix a code defect |
| `DB-07` | advisory | no landing of the cut reads or writes Part B |

Normative wording quoted:

- **DBA-01.** The plan SHALL record the re-pin, the workflow-document commit and the component-spec commit as landed, naming each commit.
- **DBA-02.** No acceptance step SHALL claim a read-only state mount while any surface writes the run state.
- **DBA-03.** A write under `spec/` MUST leave `SE-2`'s six field rows byte-identical.
- **DBA-04.** The version document and the closure note MUST each carry a `DB-16` row with owner and reopen condition. `*Check:*` `grep -c 'DB-16' docs/releases/v2.3.0.md docs/tasks/acpgen-v2.3.0-closure.md` → `1` then `1` (today `0`, `0`).
- **No-impact statement adopted in full.** `L0`, `L0b`, `L0c`, `L2`, `L3`, `L4`, `L5`, `L6`, `L7` change no load pattern, no checkpoint and no transaction boundary; the migration's single conditional `BEGIN IMMEDIATE` is frozen.

Not verified: no Oracle schema, ODT instance or Docker run; the `:ro` failure is inferred from SQLite semantics; four modules run, not the full suite.

---

## 6. Wave 1 — `itso`: **reject**

| id | Sev | Contribution |
| --- | --- | --- |
| `IT-01` | blocking | the verdict binds `ef668c20…`/3237 at `6639bbf`; the shipped blob is `5364a72a…`/3251; the pin detects movement, it is not a verdict |
| `IT-02` | blocking | the consignment clause is outside the pin and classifies findings by **date**, which the severity rules forbid |
| `IT-03` | blocking | the `RAW` shape prints a live provider key; `external`'s `--raw` returns the record verbatim; the at-rest residue needs a formal, time-bound acceptance — a rule-8 reservation is not a path |
| `IT-04` | blocking | shape 8's left `\b` anchor leaves a padded key unmasked |
| `IT-05` | blocking | the build requirement admits four advisories with a fix version, one of them 8.8 High |
| `IT-06` | blocking | the new component spec ships an exposed port, a published container, a mutating hub REST API and an audit log, against Part A §2, `V7`, `V10`, `V14` and `V15` |
| `IT-07` | advisory | the four earlier dispositions must be restated at the new blob |
| `IT-08` | advisory | the release document's currency claim is false and the shipped pair appears **0** times outside `docs/plans/` |

Normative wording quoted:

- **IT-R-01.** A security verdict SHALL bind the exact sha256 and line count of the shipped authority; no delivery claim SHALL be made while the only verdict names a different blob. `*Check:*` `grep -c '5364a72a04130ef5bc2b8b634e5a5076cb90e215ccceff750123b03f091e9539' docs/tasks/acpgen-v2.3.0.md` → ≥ 1 (today 0).
- **IT-R-02.** The consignment clause SHALL be located by the blob pin and SHALL consign only findings non-blocking under `agents/itso.md` §3.
- **IT-R-03.** A stored line a renderer cannot parse SHALL be masked by the closed key set and shape set on every surface, `--raw` and `--raw --external` included, before clip and label.
- **IT-R-04.** Shape 8 SHALL mask a provider key with no left delimiter.
- **IT-R-05.** The build requirement SHALL admit no advisory with a fix version.
- **IT-R-06.** A component spec that opens a socket, adds a web interface or a mutating remote route SHALL NOT be published under `spec/` while Part A §2 excludes it.

Handling of the reject: **not overridden and not waived.** It is the reason `L1`, `L1b`, `L4` and `OD-RC-1`/`OD-RC-3` exist, and the reason §11 of the plan withholds any delivery claim before `L4`. The seat's own statement that it re-read the `SE-` carriers and found the six fields identical in all three is recorded (`DB-03` agrees).

Not verified by the seat: no §1 consultation — no network source was re-reached, so no closure may rest on advisory evidence; no POSIX host; no full suite.

---

## 7. Wave 2 — `developer`: approve-with-changes

| id | Sev | Contribution |
| --- | --- | --- |
| `DV-01` | blocking | four surfaces, not two: `transcripts.raw_line`, `render_text_line` (inherited), `external`'s `--raw` branch, and a third the brief missed — `views.py`'s stored-line path prints the record verbatim; one fix inside `raw_line` reaches the tail paths too |
| `DV-02` | blocking | shape 8 is one regex edit; the measured side effect (`task-sketchbook` → masked) is fail-closed and must be pinned by a case |
| `DV-03` | blocking | the four-surface equality survives only if the edit sits inside `raw_line`; the new cases need a separate raw-sentinel fixture, not an edit of the shared one |
| `DV-04` | blocking | the spec write and the re-pin cannot be one commit: a commit cannot name itself |
| `DV-05` | blocking | the register title must not begin with one of the nine declared heading prefixes, or it becomes a stray security heading |
| `DV-06` | blocking | the count targets of the write, measured at the base, and the test edits each one requires |
| `DV-07` | advisory | the floor, the one asserting case, the absent lock entry, and the venv's 84.2.1 |
| `DV-08` | advisory | one worktree, 21 run locks, three live runs; the foreign plan is not ours; isolation is required for a byte-identity measurement |

Normative wording quoted:

- **RC-D-01.** `transcripts.raw_line` MUST mask the closed shape set before clipping, and the `--raw` paths of `views` and `external` MUST mask their stored line. `*Check:*` `print(t.raw_line('sk-'+'B'*20))` → `RAW ***REDACTED***`.
- **RC-D-02.** Shape 8 MUST mask a prefixed provider key with no word boundary in front of it, and MUST NOT weaken the eight-character quantifier. `*Check:*` `print(t.redact_text('padsk-'+'A'*20))` → `pad***REDACTED***`.
- **RC-D-03.** The write MUST leave the authority at exactly 15 requirement items, 15 keywords, 16 `*Check:*` lines and 24 `S1` markers.
- **RC-D-04.** `PINNED_COMMIT` MUST name a commit that already carries the pinned blob.
- **RC-D-05.** The build floor MUST admit no advisory below its fixed version. `*Check:*` `grep -n 'setuptools>=' pyproject.toml tests/test_acpgen_packaging.py` → two lines, both `84.1.0`.

Preview it proposed, adopted in §7 of the plan: `build/previews/L1/probe_mask.py`, git-ignored, four lines ending `***REDACTED***`, exit 0 — the auditable artefact stays the test.

Not verified: full suite (two modules run), `python -m build`, network lookups, and whether the write adds an increment row (this plan decides it does not, `D-20`).

---

## 8. Wave 2 — `tester`: approve-with-changes

| id | Sev | Contribution |
| --- | --- | --- |
| `TS-01` | blocking | every base row of both pending plans is stale: they declare a red pin and a `5ce5d71` pin; the measured base is green at `1aaa4e2` |
| `TS-02` | blocking | the DEV clause has **no test at all** (`grep -rn 'DEV environment' tests/*.py` → 0) and the gate sees 10 blocks |
| `TS-03` | blocking | the build floor is asserted as a literal in two carriers and appears in neither lock |
| `TS-04` | blocking | four vacuous rows, with replacements: the self-quoting check, the §12 numeral counted at a fixed old commit (`101` at `fed055d`) while the tree carries 118 paths, and two range literals the write itself supplies |
| `TS-05` | advisory | the mask rows must assert token absence over a placement corpus, never a fixed output string |
| `TS-06` | advisory | the release document's retraction must quote its command |
| `TS-07` | advisory | `coverage` and `mutmut` are absent from the venv, so no coverage or mutation claim may enter the plan |

Normative wording quoted:

- **TS-01.** Every measurement row in the plan and its two source plans MUST be re-measured at `d0341de` or dropped.
- **TS-02.** The DEV clause MUST sit inside a requirement item carrying one keyword and one `*Check:*`, and the register MUST be declared in `AMENDED_BLOCKS`.
- **TS-03.** The build floor MUST NOT be asserted as a literal.
- **TS-04.** Every acceptance check MUST be able to redden from disk state, not from the write's own numeral.
- **TS-05.** A masked path MUST NOT emit a provider-key token in clear. `*Check:*` the four-placement probe (`''`, `'ask '`, `'pad'`, `'"'`) raises at the base on two of them.

Suite chain it declared, adopted verbatim in §4 `AC-22`: base `Ran 1419 / OK (skipped=11)` → `L1` green → `L1b` green → `L2` red in `test_spec_blob_pin` **only**, 2 failures, with `test_spec_truthup` green because its ranges move in the same commit → `L3` green. New cases live in `tests/test_spec_truthup.py`; no new module, so the suite-size floor stays green.

Not verified: coverage and mutation; the 11 skips were not executed (4 PTY, 1 exit-code, 1 redaction, 4 state, 1 token-surface); no fetch.

---

## 9. Wave 2 — `documentalist`: approve-with-changes

| id | Sev | Contribution |
| --- | --- | --- |
| `DC-01` | blocking | no note exists for this cut; the shape to copy is the closure note's 13 sections, with the numeral ledger and the per-landing table |
| `DC-02` | blocking | rule 8's only written carrier for a landing's reservation is the closure note's per-landing table; appending rows keeps the asserted heading count at 13, a new `## 14.` reddens it |
| `DC-03` | blocking | five cells of the release document assert a pin and a verdict the `1aaa4e2` write voided; the sentence "did not move it" must go; the `Version` row and both `SE-` tables are untouchable |
| `DC-04` | blocking | `DB-16` has no debt carrier in either document (`0`/`0`) |
| `DC-05` | blocking | the new register title must not begin with a declared security prefix, or the enumerated set becomes ten and two rows go stale |
| `DC-06` | blocking | the changelog entry belongs under existing categories, anchored by heading text |
| `DC-07` | advisory | `docs/README.md` describes the new component as a "local GUI" while its file is a container-served web UI v1.2 |
| `DC-08` | blocking | the end-of-run authority paragraph says ten role profiles; there are **11** and the authority mentions `operator_delegate` **0** times |

Normative wording quoted:

- **`DOC-01`** The cut MUST carry its own task note with the 13-section shape and the OD follow-up report table.
- **`DOC-02`** Every landing SHALL be appended to the closure note's per-landing table, and no `## 14.` MUST be added.
- **`DOC-03`** The `Authority` and `Security status` rows SHALL name the pair and state the verdict void with a re-issue owed. `*Check:*` `grep -c '5364a72a' docs/releases/v2.3.0.md` → ≥ 3 (today 0); `grep -c 'did not move it' …` → 0 (today 1).
- **`DOC-04`** `DB-16` MUST carry an owner and reopen condition in both documents.
- **`DOC-06`** One bullet per affected category SHALL be added under `[Unreleased]`.
- **`DOC-08`** The authority section SHALL name every shipped profile. `*Check:*` `grep -c 'operator_delegate' spec/acpgen_and_monitor.spec` → ≥ 1 (today 0); `ls agents/*.md | wc -l` → 11.

(`DOC-05` was skipped by the seat's own numbering, which also numbered `DC-05`; both are recorded as delivered.)

Not verified: no test run, no full read of the authority's §11-§12.

---

## 10. Wave 2 — `product_designer`: approve-with-changes

| id | Sev | Contribution |
| --- | --- | --- |
| `PD-01` | blocking | the `RAW` shape is the mask's last hole and `R-A-03` already forbids it, so the fix is code-only and needs no new clause |
| `PD-02` | blocking | order matters: masking after clipping leaks six characters of the key; masking must precede `clip`/`fit` |
| `PD-03` | advisory | external `--raw` re-serialises and silently drops non-JSON lines, although a non-JSON line is a `RAW` row "wherever it appears"; the byte-identical list is the eleven labels, the 80-column budget, `-`, `--:--:--`, the direction markers, the four state sentences and the masked form |
| `PD-04` | blocking | the as-built renderer page asserts "no surface prints a line whose fields would change" as shipped — falsified at HEAD; correct the row in place, add no page |
| `PD-05` | advisory | **no impact** on the `select` prompt: its headers, three status constants and both empty sentences are untouched, and the checklist test reads that heading, so the write must leave it alone |
| `PD-06` | blocking | the new component spec's UX claims (keyboard pass "recorded in the task note", client-side refresh, container healthcheck) are of the untestable class and may never carry `measured` |
| `PD-07` | blocking | twelve contradictions to record, external and internal, including the token-in-body rule, the `GET`-only route set, the script-free page rule, and the read-only mount |
| `PD-08` | advisory | two stale descriptions of that component in the tree |
| `PD-09` | blocking | three traps in the design corpus: seven anchor markers, an exact 17-file expected set, and three `assertIn` literals — corrections must add rows, never replace |
| `PD-10` | advisory | no new user surface: the operator sees only transcript bytes for secret-bearing files, and acceptance is the unchanged demo diff |

Normative wording quoted:

- **R-PD-1.** The `RAW` shape SHALL mask its payload before printing.
- **R-PD-2.** A surface SHALL mask before it clips or fits.
- **R-PD-3.** No plan or note SHALL cite the new component spec except as non-governing.
- **R-PD-4.** The as-built renderer row SHALL name the surface that was unmasked. `*Check:*` `grep -c 'raw_line' docs/design/as-built/transcript-renderer.md` → 1 (measured 0).
- **R-PD-5.** A record correction SHALL be additive. `*Check:*` the two design modules → `Ran 54 tests`, `OK`, and the three pinned literals stay at one occurrence each.

Not verified: the full suite (it relied on the primary thread's line), the post-write line count and heading uniqueness, any browser or assistive-technology pass.

---

## 11. What this records about the plan

- **Adopted unchanged:** `D-01`…`D-20` in §5 of the plan — each names the seat and finding it comes from.
- **Reconciled:** `AN-04` against `SP-06`/`D-04` (the `SE-2` trap); `SP-01` against `DV-06` on the `*Check:*` count (16, not 15); `SP-04` (single carrier) against the need to cite the requirement id at all.
- **Rejected on evidence:** nothing a seat asserted was set aside as wrong. One premise the primary thread gave the seats was wrong — the base commit and the dirty tree — and six seats corrected it; the plan uses their correction.
- **Recorded as a gap, not a silence:** the design seat's `PD-05` no-impact ruling, and the `operator_delegate`'s unverified reachability.
- **Still owed by the seats that raised them:** the gate verdict and the ITSO verdict at the new blob (`L4`), the tester's and ITSO's independent approval of one synchronized SHA, and the advisory re-consultation none of the six sources was re-reached for.

---

# Part II — the plan-review step (revision v2)

Read-only review of [`acpgen-v2.3.0-release-cut-plan.md`](acpgen-v2.3.0-release-cut-plan.md) revision v1, in two waves, at a base that moved three times under the consultations. Ten seats answered (the Project Lead's review frame plus nine consultations), the `operator_delegate` answered the batched operator decisions in a separate dispatch, and no seat was unavailable.

| Moment | `git rev-parse --short HEAD` | `git status --porcelain` | Note |
| --- | --- | --- | --- |
| review opened | `0c0a2ad` | 2 paths | v1's own commit; the two `achat-web-cli-*.md` files were another run's |
| during wave 1 | `4184bd2` | 3 paths, then 2 untracked | `achat` plan v6 landed; `CHANGELOG.md` was dirty; two `orchestrator-gui-*.md` appeared |
| wave 2 and the write | `54903a7` | 0 lines | `orchestrator-gui` plan landed |

Suite at the corrected base (`54903a7`): `.venv/Scripts/python.exe -B -m unittest discover -s tests` -> `Ran 1419 tests`, `OK (skipped=11)`. Modules: pin 26, truthup 43, packaging 40, transcripts 57, release-docs 19, design 54, demo `17 files` / `diff … empty`.

## 12. Wave 1 — `team_lead` (review frame): approve-with-changes

| id | Sev | Contribution |
| --- | --- | --- |
| `TL-01` | blocking | base stale at the review head; §1.1 and `AC-01` must be restated, with the rule-11 gate line (`git diff --name-only d0341de..<head> -- spec/` -> empty) |
| `TL-02` | blocking | §6.1 item 3 is unimplementable: the clause has no heading, `_section()` returns `level=None` and `other <= level` raises |
| `TL-03` | blocking | the check budget is **15**, not 16: 13 inside blocks + the DEV clause + `R-A-06` |
| `TL-04` | blocking | `OD-RC-2` option (2) is a trap: `EXPIRED` needs the authority's `SE-2` row changed, which fires limb (b) and needs a second `spec/` write |
| `TL-05` | blocking | the OD channel was bypassed: all ODs are batched to `operator_delegate` first |
| `TL-06` | blocking | §8's wave arithmetic says four + four = eight; the record's own headings say five + four = nine |
| `TL-07` | blocking | the design gate sits on `L6` while `L5` edits two design-owner documents |
| `TL-08` | advisory | the frozen-clause claim must be measured, not asserted |
| `TL-09` | advisory | no new `SE-\d` token; `AC-20` is already red on v1's own line 68 |

Rules: `TL-01` every measurement against the review head and no landed work re-scheduled; `TL-02` the block carrying `R-A-15` **MUST** be opened by a heading declared in `AMENDED_BLOCKS`; `TL-03` the write **SHALL** leave 15 items, 15 keywords and 15 `*Check:*` lines; `TL-04` an acceptance **SHALL** be recorded as ended only when one of its own expiry conditions has occurred; `TL-05` every OD **SHALL** be dispatched to `operator_delegate` in one batch before any goes to the operator; `TL-06` the role register **MUST** state the wave each seat answered in; `TL-07` a landing that edits a design-owner document **SHALL** pass the `product_designer` review.

## 13. Wave 1 — `architect`: approve-with-changes

| id | Sev | Contribution |
| --- | --- | --- |
| `ARCH-01` | blocking | measured structure that satisfies the gate: `### 11.3 Post-implementation recommendation register (normative)` before `## 12. Tests`, then the item, then the table -> 11 blocks, `^## ` 44, `^### 11.` 3, keywords 15 = 15 ids |
| `ARCH-02` | blocking | the register rows and `S1-24` must carry **no** uppercase RFC 2119 keyword and no `*Check:*`, or the parity test reddens |
| `ARCH-03` | blocking | `test_spec_truthup` reads `PINNED_COMMIT = fed055d` and 101 paths; the authority's numerals are true, so `AC-13` is a false defect |
| `ARCH-04` | blocking | no test compares block-resolved ids to the global set: `R-A-06` is the pre-existing unblocked item (13 of 14) |
| `ARCH-05` | blocking | exactly **one** test reads the on-disk blob and line count: `AuthorityBlobPinTests.test_the_authority_blob_is_the_pinned_blob` |
| `ARCH-06` | blocking | `clip()` and `fit()` must preserve the token; the exact 200-character shape is `collapsed[:183] + ELLIPSIS + REDACTED` |
| `ARCH-07` | blocking | base row wrong again; `CHANGELOG.md` is co-owned by another run |
| `ARCH-08` | blocking | the `achat` plan's v6 claims the same `R-A-15`, the same `### 11.3` and a new `### 11.4`: `D-01` withdraws the hunk but not the id collision |
| `ARCH-09` | advisory | a `### 11.4` split is safe and keeps the parity test off the table prose |
| `ARCH-10` | advisory | `SP-08` unfixed: the phrase "in the increment register of the part it concerns" must go |

Rules: `ARCH-01` the item **SHALL** be hosted by the numbered `### 11.3` heading and declared in `AMENDED_BLOCKS`; `ARCH-02` a register row and `S1-24` **SHALL** carry no keyword and no check; `ARCH-03` the §12 numeral **SHALL** name the commit it was measured at and that commit **SHALL** be `PINNED_COMMIT`; `ARCH-04` every `R-A` item **SHALL** resolve inside a declared block except `R-A-06`; `ARCH-05` a landing declared red **SHALL** name the exact failing ids and their count; `ARCH-06` `clip()` and `fit()` **SHALL NOT** split a mask token while keeping the 200-character cap exact; `ARCH-07` the plan **SHALL** state the tree it was measured on, path by path.

## 14. Wave 1 — `spec_specialist`: approve-with-changes

| id | Sev | Contribution |
| --- | --- | --- |
| `SP-RC-01` | blocking | item 3 as written aborts: an anchor with no heading raises `AssertionError` or `TypeError`; the anchor must equal the heading |
| `SP-RC-02` | blocking | `*Check:*` post-write is **15**, not 16 (one deleted, one added); every other numeral in the budget confirmed |
| `SP-RC-03` | blocking | exact edits: `S1-24` item, `R-A-10`'s check moved to `S1-24` and `1..24`, `:464` `(1, 16)`, `:482` `(1, 25)`, and no keyword in either |
| `SP-RC-04` | blocking | base row and `AC-01` restated; the foreign paths named as not ours |
| `SP-RC-05` | blocking | `101` at `fed055d`, `112` at `64effed`, `118` at the head: no §12 defect, so `AC-13` and `D-17` go |
| `SP-RC-06` | advisory | 44 holds only for a level-3 anchor; `### 11.3` is safe because `found_headings` claims only the nine declared prefixes |
| `SP-RC-07` | advisory | the four test-file edits ride the write's commit, or `test_spec_truthup` reddens at a landing declared red elsewhere |
| `SP-RC-08` | advisory | `D-20` confirmed against `R-A-05`: no `v1.x` row for a governance block |

Rules: `SP-RC-01` every block declared in `AMENDED_BLOCKS` **SHALL** be opened by a heading whose first characters equal the anchor; `SP-RC-02` a post-write count **SHALL** be stated as the measured base count plus the delta; `SP-RC-03` the write **SHALL** record exactly one new `S1` item and move both ranges and `R-A-10`'s sentence in that commit; `SP-RC-05` the plan **SHALL NOT** restate a numeral the authority already anchors to a named commit.

## 15. Wave 1 — `dba_dwh_specialist`: approve-with-changes, data dimension no impact

| id | Sev | Contribution |
| --- | --- | --- |
| `DBA-D-01` | blocking | **confirmed by measurement**: no landing writes a store, a DDL, a transaction boundary or the presence-inference migration; `state.py:124-171` untouched. Every landing must name the paths it writes |
| `DBA-D-02` | blocking | `DB-02` is already a **closed** code (`docs/releases/v2.3.0.md:678`); the mount finding becomes `DB-24` (`DB-23` taken) |
| `DBA-D-03` | blocking | withdrawal does not close the mount finding: the withdrawn file still declares `-v .acp-orchestrator:/state:ro` |
| `DBA-D-04` | blocking | `DB-16` carriers placed: release doc §7 after the `F3` row, closure §11.3 after the `DB-04` row, with owner and reopen condition |
| `DBA-D-05` | blocking | the six `SE-2` rows measure sha256 `31bb3aa8…46a6` on disk, at HEAD and in closure §12.1 |
| `DBA-D-06` | advisory | the release document is CRLF; strip it before digesting |
| `DBA-D-07` | advisory | masking stays presentation-only: no stored byte changes, retention preserved, the at-rest leak survives `L1` |
| `DBA-D-08` | advisory | base row stale again (`54903a7`, 0 lines) |

Rules: `DBA-R-10` no landing **SHALL** modify a store, a DDL, a transaction boundary or the migration, and every landing **SHALL** name the paths it writes; `DBA-R-11` a finding id **MUST** be unique and a new `DB-` code **SHALL** take the first free number; `DBA-R-12` a withdrawn component spec's contradiction **SHALL** remain registered with an owner and a reopen condition.

## 16. Wave 1 — `itso`: **reject**

| id | Sev | Contribution |
| --- | --- | --- |
| `ITSO-01` | advisory | the clause has no enclosing heading; `R-A-12/13/14` and `R-A-03` both sit under declared headings, so the replacement touches neither |
| `ITSO-02` | blocking | the **compliant** write fires the earlier event: pinning `IT-R-03`/`IT-R-04` touches `R-A-03` under a declared heading, so `SE-2` ends and `L7` must be unconditional and ordered before `L4` |
| `ITSO-03` | blocking | `EXPIRED` is unlawful today: the ceiling is unreached, the version has not moved and no bypass was taken |
| `ITSO-04` | blocking | masking before clipping truncates the **mask**, not the secret: no key bytes leak, but `R-A-03`'s one masked form is not emitted |
| `ITSO-05` | blocking | `IT-02` survives the drafted replacement: consignment must key on `agents/itso.md` §3, not on a date or phase |
| `ITSO-06` | blocking | a socket-opening component spec cannot stay published under `spec/`; "frozen and non-governing" does not satisfy `IT-R-06` |
| `ITSO-07` | blocking | four advisories, not three; floor `>=84.1.0`; no source re-reached, so no closure |
| `ITSO-08` | blocking | the shipped record asserts a granted verdict at a blob that is not shipped, and no test reads that cell |
| `ITSO-09` | advisory | base stale and `CHANGELOG.md` co-owned |
| `ITSO-10` | advisory | `D-13` and the residue question disagree on the means |

Rules: `IT-R-03a` a renderer **SHALL** mask before it clips and **SHALL NOT** emit a partial mask token; `IT-R-07` no `spec/` write that pins a security rule **SHALL** be treated as not firing the earlier event; `IT-R-08` an accepted risk **SHALL** be recorded `EXPIRED` only when one of its stated earlier events has occurred; `IT-R-09` the consignment rule **SHALL** consign only findings non-blocking under `agents/itso.md` §3; `IT-R-10` a component spec that opens a socket **SHALL NOT** remain published under `spec/`.

## 17. Wave 2 — `developer`: approve-with-changes

| id | Sev | Contribution |
| --- | --- | --- |
| `DV-09` | blocking | the split lives in **both** truncators; the line-level edit: a `REDACTED` matcher and `_mask_safe_ends(text, cut)` before `:687`, called by `clip()` (`:701`) and `fit()` (`:749`), with `raw_line` at `:1024` masking first. Measured: 200 exact, mask-only line unchanged, `:299` green, suite green |
| `DV-10` | blocking | budget 15, not 16; §6.1 item 5 and `AC-13`/`D-17` deleted |
| `DV-11` | blocking | one failing id at `L2`, not two |
| `DV-12` | blocking | `views.py:172` and `external.py:298` print the stored line with neither clip nor redaction, and no row covers them |
| `DV-13` | blocking | base row stale (`54903a7`, 0 lines) |
| `DV-14` | advisory | the floor is metadata only: no reinstall forced; offline reinstall only with `--no-build-isolation --no-index --no-deps`; replace the literal with `SETUPTOOLS_FLOOR = (84, 1, 0)` |
| `DV-15` | advisory | new fixture function `mask_token_lines()` beside `sentinel_records()`; new class `MaskTokenCutTest`; the shared `records()` fixture untouched |
| `DV-16` | advisory | no code change outside `spec/` and `tests/`; the mask title measures a clean heading-set delta |
| `DV-17` | advisory | without the three test edits, `test_spec_truthup` fails exactly two ids at `L2`; with them, zero |

Rules: `RC-D-01`…`RC-D-05` from the plan step stand, with `RC-D-03` corrected to 15/15/15/24 and `RC-D-06` added — `clip()` and `fit()` **SHALL NOT** emit a fragment of the masked form.

## 18. Wave 2 — `tester`: not accepted as written

| id | Sev | Contribution |
| --- | --- | --- |
| `T2-01` | blocking | `AC-08`'s expected value **is** the defect state; replaced by a parsed-floor row |
| `T2-02` | blocking | the only disk-reading test is `test_the_authority_blob_is_the_pinned_blob`: one failure, one id |
| `T2-03` | blocking | no test reads the security row, so `AC-15` cannot redden; split and backed by a new test id |
| `T2-04` | blocking | `AC-15` expects the falsified sentence to survive; the expected value is `0` |
| `T2-05` | blocking | `AC-13` and `D-17` withdrawn: both authority numerals are true |
| `T2-06` | blocking | 15 items / 15 keywords / 15 checks / 24 `S1` / 44 `## ` / 3 `### 11.` / 11 `\| v1.` / 11 blocks |
| `T2-07` | blocking | the four owed rows with their planted controls: block visibility, whole-token mask at 200 and at `fit`, the frozen-clause diff, and the 15/15/15 count |
| `T2-08` | blocking | the suite chain must be measured: 1419 base, +7, +2, +2, +1 by landing |

Rules: `T2-01` a floor **SHALL** be parsed, never asserted as a literal; `T2-02` a landing declared red **SHALL** name the module, the id and the count; `T2-03` the release document **SHALL** state that no verdict is granted at the blob it ships; `T2-05` a withdrawn row **SHALL** leave no acceptance obligation and its subject **SHALL** be listed as must-not-change; `T2-08` a landing **SHALL** declare the total its suite run reports.

## 19. Wave 2 — `documentalist`: revision v1 fails the documentation gate

| id | Sev | Contribution |
| --- | --- | --- |
| `DOC-01` | blocking | the Base row and `AC-01` restated at `54903a7`, with the re-measure rule |
| `DOC-02` | blocking | the `CHANGELOG` bullet is inserted at a text anchor inside its own bullet, never by ordinal, line or heading count, and adds no heading |
| `DOC-03` | blocking | the cut note needs seven named sections in order; the OD report needs the four columns of `agents/team_lead.md` |
| `DOC-04` | blocking | the release document's Authority row names `ef668c20`/3237 and the shipped pair appears `0` times |
| `DOC-05` | blocking | `git diff --name-only 5ce5d71..a0a9c41 -- spec/` is empty, so the range is vacuous; the honest range moves the file |
| `DOC-06` | blocking | the Security row must read withheld, not granted |
| `DOC-07` | blocking | `DB-16` has no carrier in either document |
| `DOC-08` | blocking | `docs/README.md:13` still says "local GUI" |
| `DOC-09` | blocking | the as-built row is falsified; correct it by prose or cell, never with a fence (`untraced_fences()`) |
| `DOC-10` | blocking | append to the closure note's §2 table; a `## 14.` reddens the heading assertion |
| `DOC-11` | blocking | revision v2 needs the per-finding disposition table (this record's §13 of the plan) |
| `DOC-12` | advisory | `AC-06` is vacuous: it passes at base and reddens nothing |

Rules: `R-DOC-01`…`R-DOC-11` as returned; `R-DOC-02` an entry **SHALL** be anchored by text inside its own bullet; `R-DOC-09` an as-built correction **SHALL** name the broken surface and **SHALL NOT** add a fence; `R-DOC-11` each revision **SHALL** record, per cited id, adopted / withdrawn / rejected with the ruling.

## 20. Wave 2 — `product_designer`: reject as written, repairable in v2

| id | Sev | Contribution |
| --- | --- | --- |
| `PD-D1` | blocking | `fit()` also splits the token, measured at widths 80 and 120: the token must be a preserved token for both truncators |
| `PD-D2` | blocking | the design gate is declared and never discharged: `docs/tasks/transcript-renderer.md:22` reads `product_designer **pending**`, `:303` repeats it |
| `PD-D3` | blocking | `L5` edits two design-owner documents and names no designer review while `L6` names one |
| `PD-D4` | blocking | five additive-discipline trap classes, not three: seven `as-built:` markers, the exact 17-file set, the `assertIn` literals, the `Derived from:` equalities, and the fence-trace rule |
| `PD-D6` | blocking | the withdrawal needs a record line: `docs/README.md:13`, four `CHANGELOG` hits, and the withdrawn file's own design-silencer clause |
| `PD-D5` | advisory | the rendered bytes of a masked line **do** change; truncating a mask is a defect in its own right; the byte-identity list must be stated |
| `PD-D7` | advisory | `PD-05` still holds: the `select` prompt is untouched; the demo should be run with the venv interpreter and its output quoted |

Rules: `R-PD-6` `fit()` **SHALL NOT** shorten or split the token and the cap **SHALL** remain exact; `R-PD-7` a cut that changes rendered bytes **SHALL** carry a recorded designer review naming surfaces and widths; `R-PD-8` a landing editing a design-owner document **SHALL** name `product_designer` in its gate; `R-PD-9` a design-record correction **SHALL** add and **SHALL NOT** add an untraceable fence; `R-PD-10` no record **SHALL** describe the withdrawn spec as an existing surface.

## 21. Wave 2 — `operator_delegate`: the batched answers

Five questions, all carrying an endorsed recommendation, so none returned to the operator (`agents/operator_delegate.md` rule 3). Answers in French in the run record; the plan's §9 carries the follow-up report marked *determine before next run*.

| id | Answer | Determining role |
| --- | --- | --- |
| `Q1` (`OD-RC-1`) | withdraw `spec/orchestrator_gui.spec` from `spec/` | `itso`, `IT-R-06`, rule 2 |
| `Q2` (`OD-RC-2`) | re-issue `SE-2` at the same ceiling, at the new blob, before the granted verdict | `itso` + `D-04`, `IT-R-07` |
| `Q3` (`OD-RC-3`) | formal time-bound risk acceptance, six fields, owner `itso` | `itso`, rule 2; rule 8's written carrier |
| `Q4` | authorise the removal of the committed spec file | `itso`, `IT-R-06`, Part A §2 |
| `Q5` | authorise one-batch OD delegation next cycle | `AGENTS.md`, `agents/team_lead.md` OD §1 |

## 22. What this review reconciled, and what it left open

- **Reconciled, and the resolution is `D-06`:** the plan-step position that the mask fix could be code-only (`PD-01`, `D-06` as drafted) against the ITSO's `ITSO-02`. Rule 2 decides: the norm is pinned, the write therefore touches a declared security heading, and the `SE-2` re-issuance becomes part of that same write rather than a conditional landing. `D-11` and `D-13` follow.
- **Reconciled, and the plan-step numeral is corrected:** `*Check:*` 16 (`SP-01`, `DV-06`, `RC-D-03`) against the measurement — 15, confirmed independently by three seats.
- **Reconciled, and a plan-step finding is withdrawn:** the §12 numeral "defect" (`TS-04`) against `ARCH-03`/`SP-RC-05`/`T2-05`. Both numerals are true at the commits they name, so the item, the decision and the check go.
- **Reconciled against the analyst:** `AN-04`'s "re-issue is a precondition" is not a precondition of the write but a consequence of it; `AC-17` and `D-11` carry it.
- **Left open by design, not by omission:** the ITSO's reject stands until `L4`; the tester's acceptance set is only as good as the landings that measure it; and `BLK-RAW-UNMASKED`'s at-rest half is accepted with a bound, not repaired.
- **Nothing a seat asserted was set aside as wrong.** One premise the primary thread gave the seats was wrong again — the base — and four seats corrected it independently.
