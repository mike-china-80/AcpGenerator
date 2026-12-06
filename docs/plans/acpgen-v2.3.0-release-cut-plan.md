# Proposed plan — the v2.3.0 release cut: one authority write, one mask fix, one verdict (revision v1)

| Key | Value |
| --- | --- |
| Revision | **v1.** First revision of this plan, prepared read-only at `d0341de` after ten seats delivered (the Project Lead's frame plus nine consultations, §8). It does not rewrite [`acpgen-v2.3.0-review-plan.md`](acpgen-v2.3.0-review-plan.md) (revision v16) or [`achat-web-cli-plan.md`](achat-web-cli-plan.md) (revision v5); it orders what those two leave open and rules which of their claims survives (§1.4) |
| Base | **`d0341de`** (`git rev-parse HEAD`), branch `task/acpgen-v2.3.0`, `git status --porcelain` → **0 lines**. Level with `origin/task/acpgen-v2.3.0` as of the last local fetch; this plan ran no `git fetch` and does not claim remote parity |
| Authority blob | on disk and at `1aaa4e2`: sha256 `5364a72a04130ef5bc2b8b634e5a5076cb90e215ccceff750123b03f091e9539`, **3251** lines. Component spec `spec/monitoring.spec`: `8140ed22…`, **127** lines. Pin literals in `tests/test_spec_blob_pin.py` already name that pair (`cfc596d`) |
| Request | the release authority itself, [spec/acpgen_and_monitor.spec](../../spec/acpgen_and_monitor.spec), Version `v2.3.0`, Environment **DEV**, Parts A/B/C |
| Scope | Cut a defensible DEV release of `v2.3.0`: repair the one defective requirement carrier, close the two live mask leaks and the one live build-range advisory, re-pin, re-issue the two verdicts at the new blob, and correct the records that assert a blob nobody ships. No new capability, no `Version` bump, no component bump |
| Operator set | one approval (this plan) plus **three decisions that are the operator's by rule** (§9): the disposition of `spec/orchestrator_gui.spec`, the `SE-2` state before the cut, and the at-rest residue of the unmasked-transcript finding. Every other candidate decision is `auto` and names its rule (§5) |
| Mode | read-only for this step. The files this revision writes are this plan, its contributions record and one `CHANGELOG.md` bullet under `[Unreleased]` / `### Added` |

Every numeral below names the command that produced it and the commit it was measured at. A value with no commit is a defect in this plan, not a permission. Where a count moves during the pass, the landing row states the value it *must* produce and the grep that reddens when it does not.

---

## 0. What this revision is, and what it does not reopen

This is the plan for the **release cut**: the step that takes the tree as it stands at `d0341de` and makes `v2.3.0` shippable under its own specification. It is not a fourth opinion on the two plans already on disk. It does three things they cannot:

1. **It measures at the base that exists.** Both pending plans were measured when `tests/test_spec_blob_pin.py` was red at a clean tree and the tree carried uncommitted work. Three commits landed afterwards (`cfc596d`, `dff359e`, `d0341de`), and every "base" numeral in both plans is now stale (`TS-01`). This revision re-measures and, where a landing already happened, records it instead of scheduling it.
2. **It collapses the authority collision.** Both plans write the same eleven lines near the top of the authority and each supplies its own text for the register they both introduce (`SP-04`). The architect ruled the order under Strict Decision Rules rule 1 (`AR-02`): **this cut writes first, once**; the other plan's authority hunk becomes dependent on the text that lands.
3. **It owns what neither plan covers.** The third unmasked surface `views.py` prints (`DV-01`), the as-built design row that asserts an invariant the code breaks (`PD-04`), the missing `DB-16` carriers (`DB-04`), the §12 numeral that no longer matches the tree (`TS-04`), and the eleven-versus-ten role-profile count in `AGENTS.md` (`DC-08`).

It does not reopen: the `v1.17` phase landings, the delivery seam, the Part B increments (L1-L7), the `achat` component work, or the decision to ship with blocks open — that decision is the authority's own design (§10, `D-05`).

---

## 1. Baseline, measured at `d0341de`

### 1.1 The tree

| Fact | Command | Value |
| --- | --- | --- |
| HEAD | `git rev-parse HEAD` | `d0341debfecd679111bae4ccd098380f660046d2` |
| Tree | `git status --porcelain \| wc -l` | `0` |
| Suite | `.venv/Scripts/python.exe -B -m unittest discover -s tests` | `Ran 1419 tests`, `OK (skipped=11)` |
| Pin module | `… -m unittest tests.test_spec_blob_pin` | `Ran 26 tests`, `OK` |
| Truthup module | `… -m unittest tests.test_spec_truthup` | `Ran 43 tests`, `OK` |
| Authority | `git show 1aaa4e2:spec/acpgen_and_monitor.spec \| sha256sum` | `5364a72a…`, 3251 lines |
| Tracked test paths | `git ls-tree -r --name-only HEAD -- tests \| wc -l` | `118` |
| Role profiles | `ls agents/*.md \| wc -l` | `11` |
| Orchestration modules | `git ls-files orchestration \| grep -c '\.py$'` | `15` |

Statement of what this tree carries, as the authority's `R-A-08` requires it: **the `tests/` tree is tracked and 118 paths deep at `d0341de`**; the authority's own §12 sentence still cites `112 at 64effed`, which is why `AC-13` exists. No Part A §12 case list is implemented (`NT-PARTA-SUITE`), no Part A test count is claimed here, and no `BLK-*` or `NT-*` code is counted as coverage.

### 1.2 The three landings that happened under this plan step

The base moved while this plan was being consulted. These are **landed** — recorded, cited by SHA, never re-scheduled (`AR-01`, `DB-01`, `DBA-01`, `SP`-premise, `TS-01`):

| Commit | What it landed | Consequence for this plan |
| --- | --- | --- |
| `cfc596d` | `tests/test_spec_blob_pin.py` re-pinned to `1aaa4e2` / `5364a72a…` / `3251` | the pin is green at a clean tree; `V0` records it and re-runs it, and this cut does not redo it |
| `dff359e` | `AGENTS.md`, `agents/team_lead.md`, `agents/spec_specialist.md`, `docs/team-workflow.md`, `docs/README.md`, `agents/operator_delegate.md` — the clarification loop, the delegated OD channel, the French operator-facing rule | the OD channel this plan uses exists; the profile count is now **11**, which `AGENTS.md`'s end-of-run paragraph still calls "ten" (`DC-08`) |
| `d0341de` | `spec/orchestrator_gui.spec` v1.2, its `CHANGELOG.md` bullet and its `docs/README.md` row | a second component spec is in `spec/` and is **non-governing** until the operator rules on it (§9, `OD-RC-1`) |

### 1.3 What is red, void or unowned today

1. **The DEV clause.** The 14 lines added at `1aaa4e2` carry no requirement id, no RFC 2119 keyword, and sit outside every item the gate walks: `tests/test_spec_truthup.py`'s `requirement_ids()` returns **10** blocks at the base, and the clause is in none of them (`TS-02`). Its own `*Check:*` self-quotes — the pattern it prints occurs **2** times in the file, and the line claims **1** (`AN-02`, `SP-01`). It added a revision with no `S1` item: markers are still `S1-01`…`S1-23` (`SP-02`).
2. **The ITSO verdict.** It binds `ef668c20…`/3237 at `6639bbf`. The authority ships at `5364a72a…`/3251. `docs/releases/v2.3.0.md` still says the later commits "did not move it" — measured: `git diff --name-only 5ce5d71..1aaa4e2 -- spec/` → `spec/acpgen_and_monitor.spec` (`IT-01`, `AN-05`, `DC-03`).
3. **Two live mask leaks.** Measured in the repository venv at the base:
   - `transcripts.raw_line('sk-' + 'B'*20)` → `RAW sk-BBB…`, key in clear (`IT-03`, `DV-01`, `PD-01`, `TS-05`);
   - `redact_text('padsk-' + 'A'*20)` → unchanged, while `redact_text('ask sk-…')` masks: shape 8's left `\b` anchor (`IT-04`, `DV-02`);
   - a third surface: `views.py` prints `entry["raw"]` verbatim (`DV-01`);
   - `external.py`'s `--raw` branch returns the stored record unchanged (`IT-03`, `DV-01`).
4. **One live build-range advisory.** `pyproject.toml:2` is `requires = ["setuptools>=68"]`, admitting CVE-2024-6345 (8.8 High, fixed 70.0.0), CVE-2025-47273 (78.1.1), CVE-2026-59890 (83.0.0) and `GHSA-xmj3-9gf7-h52w` (84.1.0), in neither lock, asserted literally by `tests/test_acpgen_packaging.py:212` (`IT-05`, `DV-07`, `TS-03`). The repository venv carries **84.2.1**.
5. **Five unowned record defects.** `DB-16` has **no** carrier in `docs/releases/v2.3.0.md` or `docs/tasks/acpgen-v2.3.0-closure.md` (`0`/`0`, `DB-04`, `DC-04`); the release document never cites the shipped pair (`grep -c '5364a72a'` → `0`, `DC-03`); the design as-built row asserts a redaction invariant the code breaks (`PD-04`); `docs/README.md` describes the new component as a "local GUI" while its file is v1.2 of a container-served web UI (`DC-07`, `PD-08`); `CHANGELOG.md`'s first `### Added` bullet repeats that description (`DC-06`).
6. **A spec file that is not in force.** `spec/orchestrator_gui.spec` v1.2 contradicts Part A §2 ("A web interface, and any interface other than the L5 local desktop monitoring GUI … no sockets, no network listener"), Part B §20.2 `V7` (literal bind), `V9` (token never in a body) and `V10` (only `GET /`, `GET /about`), and its `R-OG-4.3` read-only state mount contradicts the presence-inference migration of `orchestration/state.py` (`AR-06`, `DB-02`, `IT-06`, `PD-06`, `PD-07`, `SP-05`).

### 1.4 The collision, ruled

`docs/plans/achat-web-cli-plan.md` v5 §7.1 replaces authority lines 10-20 with a `R-A-15` text and a six-field register; `docs/plans/acpgen-v2.3.0-review-plan.md` v16 §6.1 replaces the same lines with a **different** text. Both are unapproved, so neither is truth. The architect's ruling (`AR-02`, rule 1) is binding on this plan:

- **this cut's single write lands first**, and it owns the text of the requirement and of the register;
- the `achat` plan's authority hunk **is withdrawn**: it contributes no text, no second carrier, and its own counts and `range()` edits are re-derived from the landed text when that plan resumes;
- the review plan v16 contributes the **scope** it declares (the code defects, the mask, the build floor, the record corrections) and its `D-` rulings where this plan cites them; its authority text is superseded by the same ruling.

`SP-04` makes this checkable in one direction only: this plan names the requirement's **id** and never reproduces its wording, so the authority stays the single carrier of the text. The plan is not a draft of the clause.

### 1.5 What this plan does not claim

No Part A §12 test count, pass rate or "all green" (`R-A-08`, `NT-PARTA-SUITE`); no POSIX permission result (`0600`, umask) on this host; no Tk rendering, MCP stdio session, real ACP backend, Oracle, ODT or browser evidence; no coverage or mutation figure (`coverage` and `mutmut` are absent from `.venv`, `TS-07`); no advisory closure — the ITSO's six consultation sources were not re-reached this pass, so no closure may rest on network evidence (`ITSO` §5).

Every record written by this cut carries the sentence: *"Measured on win64 CPython 3.14.7 only; POSIX owner-only permissions, POSIX pty confirmation, real Tk rendering, a real ACP backend process and Oracle/ODT/browser execution are not verified on this host, and nothing below asserts them."*

---

## 2. Scope

### In scope

- **The single `spec/` write** that repairs the DEV clause into one keyed requirement plus its register, adds the missing `S1` item, declares the block in the gate, and restates the §12 numeral the tree now contradicts (§6).
- **The mask** on every surface that can print a stored line, in the order *mask, then clip* (`DV`, `PD-02`): `transcripts.raw_line`, `views`, `external`'s `--raw` branch, and the tail paths that inherit them.
- **The build-requirement floor** and the one case that asserts it (`L1b`).
- **The re-pin pair** and the two verdicts re-issued at the new blob (`L3`, `L4`).
- **Corrections of fact** in `docs/releases/v2.3.0.md`, `docs/tasks/acpgen-v2.3.0-closure.md`, `docs/README.md`, `docs/design/as-built/transcript-renderer.md`, `CHANGELOG.md`, plus the cut's own task note and the OD follow-up report (§8, §9).
- **The end-of-run authority documentation** `AGENTS.md` requires, folded into the single write or explicitly deferred with its reason (`DC-08`) — including the profile count, now **eleven**.

### Declined, with the reason

| Declined | Reason |
| --- | --- |
| Any new capability, any `Version` bump | the release version is `v2.3.0`; this is a cut, not a minor |
| Any Part A component bump (`orchestration/__init__.py` stays `1.17.0`) | the write is governance, no component capability — the `v1.14` precedent (`SP`-§4) |
| The `achat` plan's authority hunk, its `I0b`, its counts | withdrawn by §1.4; that plan re-derives after this write |
| Part B (`acpgen`) code, load patterns, watermarks, generated artefacts | no landing of this cut reads `acpgen/` or `out/`; the authority's own proof statuses stay Blocked (`DB-07`, §10) |
| `BLK-ORACLE-05`, `BLK-ORACLE-06`, `BLK-ODT-07`, `BLK-WEB-RENDER`, `BLK-TTY-INTERACTIVE`, `NT-PARTA-SUITE`, `NT-TTY-SELECT` | each keeps its owner and reopen condition; none is closed, mitigated or re-scoped here |
| The `spec/orchestrator_gui.spec` disposition | operator scope decision (`OD-RC-1`), not a plan decision |
| Publishing `v2.3.0`, pushing, merging | the console owns integration; this plan authorises local commits only (§11) |
| Editing `orchestration/state.py` or its migration | frozen by `DBA` §4: no landing of this cut changes a store, a DDL or a transaction boundary |

---

## 3. Task order and ownership

One writer per file, one committer per landing, no landing reopens a file another landing owns in the same commit. Two other orchestration runs are live in this worktree (`52ed8d79b5a4`, `c54dd3935243`) and one owns `docs/plans/achat-web-cli-*.md`; those paths are **not ours** (`DV-08`). The implementation should still run in its own worktree — `git worktree add build/wt/v2.3.0-cut -b task/acpgen-v2.3.0-cut` — because the blob identity and the `git show` pin cannot tolerate a concurrently dirtied tree (`DV-08`).

| # | Landing | Owner | Depends on | Gate it must pass |
| --- | --- | --- | --- | --- |
| `V0` | Verify and record the three landed commits | `tester` | — | `AC-01`, `AC-02`, `AC-03` green; nothing re-scheduled |
| `L1` | The mask: `transcripts.raw_line` masks before it clips, shape 8 loses its left anchor, `views` and `external`'s `--raw` branch mask their stored line | `developer` | `V0` | `AC-04`…`AC-07`; one reviewed SHA for `tester` and `itso` |
| `L1b` | The build floor: `pyproject.toml` and its one asserting case move together, the assertion becomes a parsed floor | `developer` | `V0` | `AC-08`; `test_acpgen_packaging` green |
| `L2` | The single `spec/` write: the keyed requirement, the register, the `S1` item, the `AMENDED_BLOCKS` entry, the two `range()` moves, the §12 numeral | `spec_specialist` (only `spec/` writer) | `L1`, `L1b` | `AC-09`…`AC-13`; declared **red in `test_spec_blob_pin` only**, 2 failures |
| `L3` | The re-pin naming `L2`: `PINNED_COMMIT`, `AUTHORITY_SHA256`, `AUTHORITY_LINE_COUNT`, previous-pin comment; pushed together with `L2` | `developer` | `L2` | `AC-14`; full suite green |
| `L4` | The two verdicts re-issued at the new blob: specification gate and ITSO | `spec_specialist` + `itso` | `L3` | `AC-19`; a verdict naming the blob and the SHA |
| `L5` | Record corrections: task note, release document, closure note table, `DB-16` carriers, as-built row, `docs/README.md` | `documentalist` | `L2`, `L3`, `L4` | `AC-15`…`AC-18`, `AC-20`; additive only |
| `L6` | Release documentation and `CHANGELOG.md`; the OD follow-up report | `documentalist` + `product_designer` review | `L5` | `AC-21`; the OD report carries every row |
| `L7` | Conditional: the `SE-2` re-issuance, in its own commit with its own re-pin and verdict | `spec_specialist` + `itso` | operator (`OD-RC-2`) | `AC-22`; skipped when `OD-RC-2` = record `EXPIRED` |

Order is not free: `L1`/`L1b` precede any `spec/` write because they touch no specification, no store and no DDL (`DBA` §4); `L2` and `L3` **cannot** be one commit, because `PINNED_COMMIT` must name a commit that already carries the blob and a commit cannot name itself (`DV-04`, `RC-D-04`); `L4` cannot precede `L3`, because a verdict names the blob it reviewed; `L5` cannot precede `L2`, because the records quote the new pin.

Each landing carries the five markers `AGENTS.md` and the review plan require: **outcome, preview, test steps, expected, limits** (`AN`-§4, `D-03`).

---

## 4. Acceptance checks

Every row is runnable from the repository root with `.venv/Scripts/python.exe -B`. `base` = `d0341de`. `R` = what must redden. A row whose expected value is a numeral the landing itself writes is excluded as vacuous and replaced (`TS-04`).

| id | Subject | Command | Expected at base | Planted control |
| --- | --- | --- | --- | --- |
| `AC-01` | the three landings are recorded, not scheduled | `git log --oneline -3` | `d0341de dff359e cfc596d` | any landing row re-scheduling `cfc596d`/`dff359e`/`d0341de` |
| `AC-02` | base suite | `… -m unittest discover -s tests` | `Ran 1419`, `OK (skipped=11)` | a red module nobody named |
| `AC-03` | the pin is green and names the shipped blob | `… -m unittest tests.test_spec_blob_pin`; `git show 1aaa4e2:spec/acpgen_and_monitor.spec \| sha256sum` | `Ran 26`, `OK`; `5364a72a…` | a pin naming a blob the commit does not carry |
| `AC-04` | the `RAW` shape masks its payload | `… -c "from orchestration import transcripts as t; assert 'sk-' not in t.raw_line('x sk-'+'A'*20)"` | assertion fails today (key in clear) | any of the four surfaces restored to plain `clip()` |
| `AC-05` | shape 8 masks without a left delimiter | `… -c "from orchestration import transcripts as t; assert t.redact_text('padsk-'+'A'*20)=='pad***REDACTED***'"` | fails today | reinstating `\b` |
| `AC-06` | mask precedes clip | `… -c "from orchestration import transcripts as t; assert 'BBBBB' not in t.clip(t.redact_text('x'*187+' sk-'+'B'*40))"` | fails if the order is inverted (`PD-02`) | swapping the two calls |
| `AC-07` | one renderer, four surfaces | `… -m unittest tests.test_orchestration_transcripts` | green at base; must stay green | a new raw-sentinel case that never runs |
| `AC-08` | the build floor | `grep -c 'setuptools>=68' pyproject.toml tests/test_acpgen_packaging.py` | `1`, `1` | a floor left as a literal; a floor below 84.1.0 |
| `AC-09` | the requirement budget of the write | `grep -c '^\*\*R-A-' spec/acpgen_and_monitor.spec`; `grep -c '^\*Check:\*' …`; `grep -cE '^[0-9]+\. \*\*S1-' …` | `14`, `15`, `23` | a keyword outside an item; a check that counts its own pattern |
| `AC-10` | the clause is inside the gate | `… -c "import sys;sys.path[:0]=['tests','.'];import test_spec_truthup as m;print(len(m.requirement_ids(m._text(m.AUTHORITY))))"` | `10` | a clause left outside every item (the defect) |
| `AC-11` | the register exists where the plan says | `sed -n '/^### 11\.3 /,/^## 12\./p' spec/acpgen_and_monitor.spec \| grep -c '^| Acceptance check |'`; `grep -c '^### 11\.' …` | `0`; `2` | a seven-field header; a register before §11.2's closing prose |
| `AC-12` | the write is legal against the closed heading set | `… -m unittest tests.test_spec_blob_pin.SecurityHeadingSetTests` | `OK` | a register title beginning with one of the nine declared prefixes |
| `AC-13` | the §12 numeral matches the tracked tree | `git ls-tree -r --name-only HEAD -- tests \| wc -l` vs the numeral the authority states | `118` vs `112` — **red** | a numeral typed instead of measured; a count taken at a moving head |
| `AC-14` | the re-pin names a commit that carries the blob | `git show $(grep -oP 'PINNED_COMMIT = "\K[0-9a-f]+' tests/test_spec_blob_pin.py):spec/acpgen_and_monitor.spec \| sha256sum` | equals `AUTHORITY_SHA256` after `L3`; self-naming at `L2` | a re-pin inside the write's own commit |
| `AC-15` | the release document states the pair and the void verdict | `grep -c 'did not move it' docs/releases/v2.3.0.md`; `grep -c '5364a72a' …`; `grep -c '^## ' …` | `1`; `0`; `10` | a rewritten `Version` row; a changed `SE-1`/`SE-2` cell |
| `AC-16` | `DB-16` has its two carriers | `grep -c 'DB-16' docs/releases/v2.3.0.md docs/tasks/acpgen-v2.3.0-closure.md` | `0`, `0` | a row without owner or reopen condition |
| `AC-17` | the closure note keeps its shape | `grep -c '^## [0-9]' docs/tasks/acpgen-v2.3.0-closure.md` | `13`; the cut's rows are **appended** to §2's per-landing table | a new `## 14.` |
| `AC-18` | the as-built row names the surface that was broken | `grep -c 'raw_line' docs/design/as-built/transcript-renderer.md`; `python -B docs/design/demo/demo.py` | `0`; `17 files`, `diff … empty` | replacing a row instead of adding one |
| `AC-19` | a verdict exists at the shipped blob | `grep -c '5364a72a04130ef5bc2b8b634e5a5076cb90e215ccceff750123b03f091e9539' docs/tasks/acpgen-v2.3.0.md` | `0` | a verdict sentence with no blob and no SHA |
| `AC-20` | the foreign spec is cited only as non-governing | `grep -n 'orchestrator_gui.spec' docs/plans/acpgen-v2.3.0-release-cut-plan.md docs/releases/v2.3.0.md` | every hit carries `non-governing` or the disposition row | a citation that reads as in force |
| `AC-21` | one `spec/` write, apart from `L7` | `git log --format=%h -- spec/ d0341de..<L6>` | one SHA (two with `L7`) | a second writer touching `spec/` |
| `AC-22` | suite chain, per landing | the discovery line at each landing | `V0`/`L1`/`L1b` `OK`; `L2` red **only** in `test_spec_blob_pin`, 2 failures; `L3`…`L6` `OK` | a landing declaring a state another landing contradicts |

Any extra failing test id voids a landing's declared state. A landing may be declared red only by naming the module and the count (`TS`-§4).

---

## 5. Decisions

| id | Decision | Determined by |
| --- | --- | --- |
| `D-01` | The cut's single `spec/` write lands **before** the `achat` plan's authority hunk, and that hunk is withdrawn | `AR-02`, Strict Decision Rules rule 1 (architect ruling) — `auto` |
| `D-02` | The register is a numbered `### 11.3`, placed after §11.2's closing prose and before `## 12. Tests` | `AR-04`: the design index resolves `Derived from:` by exactly-one heading equality; `_section()` resolves by heading prefix; `AMENDED_BLOCKS` budgets by heading |
| `D-03` | The register carries six fields including a label beginning `Acceptance check`, and that set is distinct from `RISK_FIELDS` | `AR-03`: the authority requires wording, owner and acceptance check; a set equal to the risk fields would redden `test_release_docs`' field-wise comparison |
| `D-04` | The write must not touch `R-A-12`, `R-A-13`, `R-A-14` or the nine declared security headings | `SP-06`, `DBA-03`, `IT-02`: `SE-2`'s earlier event (b) fires on such a write; the six `SE-` field rows must stay byte-identical |
| `D-05` | The cut ships with the block codes open, each recorded with owner and reopen condition | the authority's own proof-status design (§15, `R-A-08`); a block code is never read as a pass — `auto` |
| `D-06` | `L1` is code-only and adds no `spec/` clause | `PD-01`: "no surface un-masks" is already `R-A-03`, in force since `v1.15` |
| `D-07` | Masking precedes `clip()` and `fit()` on every surface | `PD-02`, measured: clipping first leaks six characters of the key |
| `D-08` | `L2` and `L3` are two commits, pushed together, `L2` declared red in `test_spec_blob_pin` only | `DV-04`, `RC-D-04`, `TS`-§4 |
| `D-09` | `L1b` converts the literal assertion into a parsed-floor predicate and declares the hash state it cannot reach offline | `IT-05`, `TS-03`, `DV-07` |
| `D-10` | Record corrections are **additive**; no row is replaced where a test asserts the existing count | `DC-02`, `PD-09`, `AC-17`, `AC-18` |
| `D-11` | The `SE-2` state is not decided by this plan | `OD-RC-2`: no rule and no endorsed recommendation resolves it; the ITSO verdict is `BLOCKED`, so no "recommended" may be attached (rule 6) |
| `D-12` | `spec/orchestrator_gui.spec` is non-governing for this cut, cited nowhere except as non-governing | `SP-05`, `PD-03`, `AR-06`, `IT-06`: it contradicts Part A §2 and Part B §20.2, and the disposition is the operator's |
| `D-13` | The at-rest residue of `BLK-RAW-UNMASKED` is a formal, time-bound risk acceptance or a removal; a rule-8 reservation is not a path | `IT-03`, `ITSO` §5 — `OD-RC-3` |
| `D-14` | The cut runs in its own worktree | `DV-08`: two other runs share this tree; the pin's byte identity cannot tolerate a dirty measurement |
| `D-15` | The task note id is `docs/tasks/acpgen-v2.3.0-release-cut.md`, one writer, the 13-section shape the closure note uses | `DC-01` |
| `D-16` | `AGENTS.md`'s end-of-run paragraph must say **eleven** profiles, not ten | `DC-08`, measured: `ls agents/*.md \| wc -l` → `11` |
| `D-17` | The §12 numeral is restated from a measurement at the landing's commit, never typed | `TS-04`, `AC-13` |
| `D-18` | No advisory closure rests on this pass: the six ITSO sources were not re-reached | `ITSO` §5, `IT-05` |
| `D-19` | The `achat` plan's `I0b` gate row is stale once `L3` lands; that plan re-derives its counts | §1.4, `D-01` — `auto` |
| `D-20` | A `v1.x` increment row is **not** added: the write is governance, no component capability | `R-A-05` (the register is keyed by capability), `AR` §4; the `v1.14` precedent |

---

## 6. The texts this cut writes

### 6.1 The one `spec/` write (`L2`)

The write replaces the front-matter block added at `1aaa4e2` with **one requirement item** — the release's sole new requirement id, `R-A-15`, named here and carried in the authority from the landing on — plus the register it points at. Its content, in order:

1. **The requirement item.** One RFC 2119 sentence stating that a post-implementation ITSO recommendation is recorded as one row of the register, naming its wording, its owner, its acceptance check, its evidence, its impact and its bound; one `*Check:*` line whose pattern occurs exactly once in the file (the replaced clause's check counts its own text, `AN-02`).
2. **The register**, at `### 11.3`, inserted after the closing prose of §11.2 (`spec:1099`, "The phase gates no step…") and before `## 12. Tests` (`spec:1103`), with the six fields of `D-03`.
3. **The block's declaration** in `tests/test_spec_truthup.py`'s `AMENDED_BLOCKS` (`:85`) as one requirement, so the gate can see it (`SP-03`, `AC-10`).
4. **The two range moves** the file's own rules require: `range(1, 15)` → `range(1, 16)` (`:464`) and `range(1, 24)` → `range(1, 25)` (`:482`), with the `S1` item that records this revision and `R-A-10`'s marker-range sentence moved to `1..24` (`SP-02`).
5. **The §12 numeral**, restated from `git ls-tree -r --name-only <landing> -- tests | wc -l` at the landing's own commit (`D-17`).

**Must not change:** the `Environment | DEV` row; the sentence carving nothing out of `agents/itso.md` §3; "still blocks the delivery"; "consigned forward to the next release"; `R-A-12`, `R-A-13`, `R-A-14`; the nine declared security headings; `## Part` (3); the `v1.x` increment rows (11).

**Budget the write must produce** (measured at base in parentheses): requirements **15** (14), keywords **15** (14), `*Check:*` lines **16** (15), `S1` markers **24** (23), `^| v1.` rows **11** (11), `^## ` headings **44** (44 — the register is level 3), `requirement_ids()` blocks **11** (10).

### 6.2 What a second writer owes, when the `achat` plan resumes

A re-derivation of its counts from the landed text, its id range, its `S1` range plus one, its pin literals, its heading count, its `CHANGELOG` anchor by heading text, and a fresh ITSO verdict. It may not delete the DEV clause: the clause is the envelope `SE-2`'s Subject and reopen trigger rest on (`AR-05`).

---

## 7. The mask and the build floor (`L1`, `L1b`)

- **`transcripts.raw_line`** masks before it clips (`RC-D-01`). Because it is the single funnel, the fix reaches `render_stream`, `render_text_line`, `external.render_external` and the monitoring tail's reset/append at once (`DV-01`).
- **Shape 8** loses its left `\b` from `_PREFIXED` and keeps its quantifier (`RC-D-02`). The measured side effect — a prose word ending in a provider prefix (`task-sketchbook`) becomes `task-sk***REDACTED***` — is fail-closed, matches the module's stated doctrine, and **must be pinned by a case** rather than left implicit (`DV-02`).
- **`external`'s `--raw` branch** and **`views`' stored-line path** mask their line (`RC-D-01`). Adding them changes no label: the eleven labels of `R-A-01`, the 80-column budget, `-`, `--:--:--`, the direction markers, the four transcript-state sentences and `***REDACTED***` stay byte-identical; only payload bytes of a value that is a secret today may change (`PD-03`).
- **Equality survives only if the edit sits inside `raw_line`**: the six-producer equality test uses JSON records, so a *separate* raw-sentinel fixture carries the new cases instead of editing the shared fixture (`DV-03`).
- **Build floor**: `pyproject.toml` and `tests/test_acpgen_packaging.py` move together to a floor at or above the highest fixed version the advisory record names (**84.1.0**); the assertion becomes a parsed floor, so a literal cannot be re-typed (`RC-D-05`, `D-09`). The venv already carries 84.2.1; the locks are unchanged and that state is declared.
- **Preview**: `build/previews/L1/probe_mask.py` (git-ignored), run with `.venv/Scripts/python.exe -B`, printing four lines that all end `***REDACTED***` and exiting 0. The auditable artefact stays the test, not the preview (`DV`-§4).

---

## 8. Role register

Ten seats were consulted read-only: the Project Lead's coordination frame, then nine consultations in two waves (four analysts-side seats, then four build-side seats). Each delivered a verdict; nothing below is inferred from a seat that did not answer.

| Seat | Verdict | What it contributed, and its disposition |
| --- | --- | --- |
| `team_lead` | approve-with-changes | the routing, the rule-6 pre-check that separates the three operator items from the six `auto` ones, the gate position (re-pin restores attribution but is not a verdict), and the landing skeleton this plan adopts. Adopted: all five sections |
| `analyst` | approve-with-changes | `AN-01` stale base, `AN-02` self-quoting check, `AN-03` the mask findings must ride the write or the pin moves twice, `AN-04` `SE-2`'s earlier event, `AN-05` the release document's falsified sentence. Adopted: `V0`, `D-05`, `D-13`, `AC-15`; `AN-04` resolved by `D-04` + `OD-RC-2` |
| `architect` | approve-with-changes | `AR-01` base, `AR-02` the binding order ruling, `AR-03` the six-field set, `AR-04` the numbered locator and its insertion point, `AR-05` the clause is not deleted, `AR-06` the foreign spec is non-governing. Adopted: `D-01`…`D-04`, `D-12`; every one is a ruling this plan follows |
| `spec_specialist` | approve-with-changes | `SP-01` the clause's four rule breaches, `SP-02` the missing `S1` item, `SP-03` the gate blindness, `SP-04` the two competing texts, `SP-05` citation discipline, `SP-06` the `R-A-14` trap, `SP-07` stale numerals. Adopted: §6 in full, `AC-09`…`AC-14`; the gate verdict itself is owed at `L4` |
| `dba_dwh_specialist` | approve-with-changes | `DB-01` base, `DB-02` the `:ro` mount versus the presence-inference migration, `DB-03` the three-carrier `SE-` equality, `DB-04` the missing `DB-16` carriers, `DB-05`…`DB-07` register-don't-fix. Adopted: `AC-16`, `D-04`, the no-impact statement of §2 |
| `itso` | **reject** | `IT-01` no verdict at the shipped blob, `IT-02` the clause is outside the pin and severity-blind, `IT-03`/`IT-04` the measured mask leaks, `IT-05` the build-range advisory, `IT-06` the foreign spec's socket surface, `IT-07`/`IT-08` advisory restatements. Adopted: `L1`, `L1b`, `L4`, `D-04`, `D-13`, `D-18`, `OD-RC-1`; the reject is **not** overridden — it is the reason `L4` exists and why no delivery claim is made before it |
| `developer` | approve-with-changes | `DV-01` four surfaces and the file/line map, `DV-02` the single-regex shape-8 fix and its fail-closed side effect, `DV-03` the equality-preserving edit location, `DV-04` the two-commit re-pin, `DV-05`/`DV-06` heading safety and count targets, `DV-07`/`DV-08` the floor and the worktree. Adopted: §7, `D-08`, `D-14`, `AC-04`…`AC-09` |
| `tester` | approve-with-changes | `TS-01` every stale base row, `TS-02` the clause has no test at all, `TS-03` the literal assertion, `TS-04` four vacuous rows with their replacements, `TS-05` the token-absence corpus, `TS-06`/`TS-07` the record and the absent coverage tooling. Adopted: §4 in full, `AC-22`'s chain, `D-17` |
| `documentalist` | approve-with-changes | `DC-01` the note's 13-section shape, `DC-02` rule 8's carrier is the closure note's table and `## 14.` would redden, `DC-03` the five release-document cells, `DC-04` `DB-16`, `DC-05` the heading trap, `DC-06` the changelog shape, `DC-07` `docs/README.md`, `DC-08` eleven profiles. Adopted: `L5`, `L6`, `D-10`, `D-15`, `D-16`, `AC-15`…`AC-18` |
| `product_designer` | approve-with-changes | `PD-01` the `RAW` hole as the mask's last surface, `PD-02` mask-before-clip with the six-character leak measured, `PD-03` what may and may not change byte-wise, `PD-04` the falsified as-built row, `PD-05` **no impact on the `select` prompt**, `PD-06`/`PD-07` the foreign spec's untestable and contradicting UX claims, `PD-08`/`PD-09` the two stale descriptions and the additive-only traps, `PD-10` no new user surface. Adopted: §7's constraint list, `AC-18`, `AC-20`, `D-12` |

**Design impact: present, and recorded as such.** The seat was required, not waived: the cut changes rendered transcript bytes (the `RAW` payload), it corrects an as-built design row, and the tree now carries a user-facing component spec whose UX claims cannot be tested in process. Its no-impact ruling on the `select` prompt (`PD-05`) is recorded because it is a ruling, not a silence — and it constrains `L2` to leave `## 7. Table selection` alone, because `tests/test_design_checklist.py` reads that heading.

---

## 9. Open items, and the three that are the operator's

Rule 6 was applied before this plan was written. Six candidate decisions were resolved by an active rule or an endorsed recommendation and are recorded as `auto` with the determining rule (§5: `D-01`, `D-05`, `D-19`, and the cut's recording obligations `D-10`, `D-17`, `D-20`). Three survive, because no rule and no endorsed recommendation settles them. They are put to the operator **in French**, in one batch, and no "recommended" tag is attached to any of them.

| id | Question | Options |
| --- | --- | --- |
| `OD-RC-1` | Disposition of `spec/orchestrator_gui.spec` (component v1.2, a container-served web UI with a hub REST API), committed at `d0341de` and contradicting Part A §2 and Part B §20.2 | (1) keep it, frozen and declared non-governing for `v2.3.0`; (2) withdraw it from `spec/` until its own gate; (3) fold it in — refused by `D-12` unless Part A §2 is amended by the same write; (4) free text |
| `OD-RC-2` | The `SE-2` state before the cut: `L2` is written to avoid `R-A-12`/`R-A-13`/`R-A-14` and the security headings, so the earlier event (b) does not fire by itself, but the release document's security row needs a verdict at the shipped blob | (1) re-issue `SE-2` identically with the same ceiling in `L7`; (2) record `EXPIRED — re-decision required` and cut without it; (3) narrow it to the eight residual items; (4) free text |
| `OD-RC-3` | The at-rest residue of `BLK-RAW-UNMASKED`: masking stops new leaks, but transcripts and journals already on disk may carry keys in clear | (1) formal time-bound risk acceptance with owner, expiry and reopen condition; (2) rotate or delete the affected transcripts (a destructive operator gesture); (3) a one-off scrub run by the operator; (4) free text |

One further item is the console's, not the plan's: the commit/push choice at the end of the step (`AGENTS.md`, "Commit and push").

**Required-role gaps: none.** All ten seats answered. The `operator_delegate` profile exists (`agents/operator_delegate.md`, landed at `dff359e`) but its reachability is unverified from this thread; the three questions above are the operator's own, so the delegate is not used for them.

---

## 10. Risks, debts and reservations

| id | Risk or debt | Disposition |
| --- | --- | --- |
| `RK-01` | The base moves under the cut: two other runs share this worktree and have landed three commits during this plan step | `D-14` worktree isolation; `AC-01` and `AC-22` re-measure at the landing; every landing states its own suite value |
| `RK-02` | One `spec/` write carries three purposes (the clause, the register, the §12 numeral); a defect costs the whole cut | §6 states the exact content, the must-not-change list and the seven counts; `AC-09`…`AC-13` redden per purpose |
| `RK-03` | `DB-16`, `DB-04`, `DB-08`, `DB-13`, `DB-18` stay open | registered with owner and reopen condition at `L5`; `AC-16` measures the two carriers; none is paid here (`DBA-05`, `DBA-06`) |
| `RK-04` | `BLK-RAW-UNMASKED`'s at-rest half | `OD-RC-3`; no rule-8 reservation may stand in for it (`D-13`) |
| `RK-05` | The advisory record is stale: no source was re-reached this pass | `D-18`; no closure claim; the record says so |
| `RK-06` | A patch release cannot contain a component bump, and this cut makes none | `D-20`, `AC-09`'s `^| v1.` row count |
| `RK-07` | The `achat` plan's gate row goes stale once `L3` lands | `D-19`; that plan re-derives |

---

## 11. What approval authorises, and what it does not

**Authorised by this plan's approval:** `V0`, `L1`, `L1b`, `L2`, `L3`, `L4`, `L5`, `L6` as local commits on the task branch, each with the five markers of §3, and `L7` only as the operator's `OD-RC-2` answer directs.

**Not authorised:** any push or merge (the console owns integration); the creation or publication of a `v2.3.0` branch or tag; any `spec/` write beyond the single one of §6.1; the disposition of `spec/orchestrator_gui.spec`; the `SE-2` state; the at-rest residue; and any claim that a blocked code is closed.

**Held back deliberately:** the ITSO's reject is not waived. `L4` exists so that the verdict is re-issued against the blob that ships; if it is not, nothing in this cut may be called delivered.

---

## 12. Next steps, in order

1. Operator answers `OD-RC-1`, `OD-RC-2`, `OD-RC-3` (§9), and approves or rejects this plan.
2. On approval: `V0` (record the three landings), then `L1` and `L1b` in the isolated worktree.
3. `L2` — the single `spec/` write and its test companions — declared red in `test_spec_blob_pin` only; `L3` closes it with the re-pin, pushed together.
4. `L4` — the specification gate and the ITSO verdict at the new blob; nothing is called delivered before both name it.
5. `L5` and `L6` — the corrections of fact, the cut's task note, the OD follow-up report, the changelog.
6. `L7` only as `OD-RC-2` directs; then the tester's and ITSO's independent approval of one synchronized SHA, and the console's integration.
