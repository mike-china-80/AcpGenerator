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
| `SP-01` | blocking | the clause has no id, no keyword, and its check self-quotes; budget measured at the base: requirements 14, keywords 14, `*Check:*` 15, `^| v1.` 11, `^## ` 44, CRLF 0 |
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
