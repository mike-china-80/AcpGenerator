# Plan-review record — orchestrator GUI re-entry (v4)

| Key | Value |
| --- | --- |
| Step | plan-review, read-only. Base `623152e69ed0382227f9594e342c89f93aec9c98`, branch `task/acpgen-v2.3.0`, tree clean. |
| Reviewed artefact | [`orchestrator-gui-reentry-plan.md`](orchestrator-gui-reentry-plan.md) revision v3 → **v4** |
| Reused input | [`orchestrator-gui-reentry-contributions.md`](orchestrator-gui-reentry-contributions.md) — the nine plan-step consultations. Not repeated. |
| Authority | `spec/acpgen_and_monitor.spec`, `sha256` `2df8299c6e7de436aaf2ddd41203d0826e6f9564e8c9a5198dff48daa55c27dd`, 3304 lines; `spec/orchestrator_gui.spec` withdrawn at `bf2a923` |
| Consultations this step | **Wave 1** `team_lead` (the AGENTS.md-mandated Lead review), `spec_specialist` (gate follow-up), `itso` (scoped verdict follow-up) — independent sessions, dispatched in parallel. **Wave 2** `tester` and `product_designer`, briefed with wave 1 — dispatched in parallel. Waves were used instead of one pass so that later assignments could be focused by earlier findings. |
| Roles not consulted again | `analyst`, `architect`, `dba_dwh_specialist`, `developer`, `documentalist` — their plan-step contributions were reused unchanged; no review finding contradicted them. No role was unavailable. |
| Independence | Each consultation ran in its own session with the role profile path and `AGENTS.md` named. The tester and the ITSO sign the same commit only at integration; at this phase they reviewed a plan, not a commit, and said so. |
| Files written | this record, the plan, one `CHANGELOG.md` bullet. Nothing under `spec/`, `orchestration/`, `acpgen/`, `tests/`, `docs/design/` or `pyproject.toml`. |

---

## 1. Project Lead (`team_lead`) — review of its own consolidated pass

Verdict: **REVISE AGAIN (v4)**. v3 could not be approved as the reviewed plan; it was approvable only as a staging plan whose clauses pin before each dependent task. Findings, all re-measured at `623152e`:

| ID | Sev | Finding |
| --- | --- | --- |
| TL-R-01 | BLOCKING | I2 was marked an authority write in the plan and "no authority write" in the contributions. The error is load-bearing: rule 7's delivery-first claim rested on it. |
| TL-R-02 | BLOCKING | Rule 11 requires the phase to *begin* with a spec_specialist pass; v3 recorded the status and scheduled no such task. For a text this plan did not write, the pass produces a gate record only — it accepts or rejects, it never amends. |
| TL-R-03 | BLOCKING | `AGENTS.md` requires every blocking finding to be pinned into the governing spec **before** the reviewed plan is submitted, while the gate is withheld and `OD-1` is open. Rule 11 and the one-authority rule win; rule 6 forbids posing a pin that depends on an unanswered OD. Consequence recorded in the plan's status row. |
| TL-R-04 | BLOCKING | OD-2 was already auto-resolved and still posed; `OD-5`, `OD-6`, `OD-7` are rule-determined; `OD-4`'s recommended option contradicted `DOC-07`. |
| TL-R-05 | material | I5's narrative registered two surfaces and its check expected `6`. Registering both is `7`. |
| TL-R-06 | material | The repeated `DV-01` claim ("two roots, a third passes silently") is wrong: `achat/` is a third scanned root, in its own module. The true defect is that no single scan enumerates every root. |
| TL-R-07 | material | `IT-N2` ("refuse to start unless `0700`/`0600`") is unsatisfiable on this host today: the modes are `0777` and `state.py` cannot make them stick. |
| TL-R-08 | material | The `R-A-30`…`R-A-40` "reservation" does not exist. |
| TL-R-09 | advisory | Citation errata: `:284` not `:286`; `V7` ends `:2988`; `V11`/`V12` `:3005-3009`/`:3010-3016`; `§10` item 5 at `:907`; the hub sentence at `:415-420`. |
| TL-R-10 | advisory | A clause inserted under `§11` shifts every Part B anchor, so citations are re-anchored by heading, as the re-pin procedure requires. |
| TL-R-11 | material | I1 is two increments with two owners; the smallest runnable preview is the two notices plus the profile sentence. |
| TL-R-12 | material | `§11.2` is a declared security heading (`tests/test_spec_blob_pin.py:112`); a register clause placed there would void the ITSO verdict. |

The Lead's OD classification, accepted with one change (`OD-6`'s profile half, see §4): `OD-2` auto (rule 1, rule 6); `OD-5` defer (rule 4, rule 6); `OD-6` auto (`DOC-07`); `OD-7` auto (releases); `OD-4` split (notice auto, deletion the operator's); `OD-1` and `OD-3` the operator's.

---

## 2. Spec Specialist (`spec_specialist`) — gate follow-up

| Point | Answer |
| --- | --- |
| Gate trigger | Per **phase**, not per increment (`agents/team_lead.md:21`). The trigger fired: 3251 → 3304. No phase may proceed on a stale spec; a code-only increment is no exception. |
| I1 and the mirror banners | The pin covers two files by bytes (`tests/test_spec_blob_pin.py:56-57`, `:90-93`); no test reads a mirror. Voiding is **clause-set-scoped**, not path-scoped. So I1a moves no pin, owes no re-pin and no ITSO re-verdict — only the unchanged pair in the task note. |
| The `--no-stdin` home | A **new `### 11.5`** under `## 11. CLI summary` (`:914`); never `§11.2`, whose member count is pinned at three (`tests/test_spec_truthup.py:99`). House form quoted from `R-A-12` (`:997`) and `R-A-13` (`:1025`): lowercase parenthetical title, exactly one RFC 2119 keyword, one `*Check:*`. |
| ID range | The authority carries `R-A-01`…`R-A-15`. `R-A-16`… are the `achat` plan's start (`D-19`). **`R-A-20`** is the first free ID; `R-A-30`…`R-A-40` is free but wastes ten. `REQUIREMENT_RE` is two-digit, so the ceiling is `R-A-99`. |
| Forced test edits | Any new `R-A-NN` reddens `tests/test_spec_truthup.py:467` (`range(1,16)`) and must be registered in `AMENDED_BLOCKS` (`:85-103`); a new `### 11.5` makes five `### 11.` headings where `:645-649` asserts four. **`tests/test_spec_truthup.py` was a missing owner in I2's file list.** |
| I2 split | Legal — one authority file, two successive writes — but each write is its own blob, its own gate pass, its own ITSO re-review, its own mirror regeneration. The split is the Lead's sequencing call; the cost is real and is stated in the plan. |
| `§4` file list | Forced by `:349-350` and `:370-371`; the list holds 15 `orchestration/*.py` paths, so `orchweb/*` must be enumerated. That enumeration belongs to I2b, not I3: I3 touches no new file. |
| Defect it flagged | Plan v3 placed the package under `orchestration/` while `§3.1`, `AR-01` and `SEC-05` demanded a new top-level package. Both readings were wrong: `orchestration/web/` reddens a green guard, and a new root is scanned by nothing. |

Verdict: **I1 can proceed at `623152e`** once the scoped gate pass is recorded; **I2b–I6 remain withheld**.

---

## 3. ITSO (`itso`) — scoped verdict at the current blob

Verdict: **for the socket-free subset only — I1 admitted with conditions, I2a admitted with conditions, I3 admitted with conditions — binding `2df8299c…` / 3304 at HEAD `623152e`.** It does not bind the blob I2a creates, does not bind any I3 commit (per-commit review owed), and leaves I4–I6 **WITHHELD** under `IT-N3`.

| Clause | Wording (abridged) | Check |
| --- | --- | --- |
| IT-C1 | A page citing a specification SHALL cite only a path tracked at the landing commit; a mirror whose source spec is withdrawn SHALL carry the withdrawal notice as its first line and SHALL NOT restate a normative clause. | `grep -rn 'orchestrator_gui\.spec' spec/*.md agents/ \| grep -vc '^spec/orchestrator_gui'` → 0 |
| IT-C2 | A changelog entry describing a withdrawn surface SHALL gain an appended annotation and SHALL NOT be deleted; the file keeps exactly one `## ` heading. | `grep -c '^## ' CHANGELOG.md` → 1 |
| IT-C3 | The I1 landing SHALL NOT change the authority blob. | `sha256sum`/`wc -l` unchanged |
| IT-C4 | The `--no-stdin` write SHALL norm existing behaviour only and SHALL alter no clause of `§2`, `§10`, `§16.8` or Part B `§20.2`. | `git diff -U0` touches no such hunk; re-measure and re-issue |
| IT-C5 | An answer SHALL be masked at write through `§16.8 R-A-03`; the unredacted text SHALL NOT be persisted; no surface un-masks. | `grep -c hunter2` over the store → 0 |
| IT-C6 | Every new table SHALL be deleted inside `drop_run`'s transaction or declare `ON DELETE CASCADE`; no answer outlives its run. | cascade + empty `foreign_key_check` |
| IT-C7 | The audit row SHALL record presence, token digest and call ordinal only — never answer text, never a masked fragment. | row schema review |
| IT-C8 | The write path SHALL verify the effective mode after its `chmod` and SHALL refuse to persist an answer unless the directory is `0700` and the file `0600`. | refusal at `0777` |
| IT-C9 | Options render as `N) choice (recommended)`, at most one per question; the verb reads only and never prompts. | seeded store; two markers redden |
| IT-C10 | The profile view SHALL read the eleven profiles by name from an allowlist, accept no caller-supplied path, escape, emit no anchor `href`, and expose no write route. | traversal → 404; markup greps → 0 |
| IT-C11 | A token SHALL be minted only by `issue-token`, delivered in one header, refused when `Origin`/`Cookie`/`Authorization` is present, consumed once atomically, digested `sha256`, bound to `(run_id, action, step)`; no route issues, extends or lists one; `answered_by` is the consumed digest. | replay → 403, `tokens.used=1` |
| IT-C12 | The audit row SHALL commit before the effect is observable; a failed audit write SHALL abort the effect; the effect is applied by the single writer process. | audit file removed → no effect |

Further answers: **`OD-3` blocks nothing in I1, I2a, I3** — but as drafted it cannot be posed, because an acceptance owned by the `itso` would violate `team_lead.md` rule 6 and rule 2; it needs a named human, a time bound and a reopen condition that is not the role. The `0777` modes are **out of scope** but must be disclosed before any listener exists, and `IT-N2` means I4–I6 ship blocked unless the modes are fixed or the residual accepted in writing. Operator authorisation needed: `OD-1`, the listener acceptance, the host mode fix or its acceptance, any retention beyond run lifetime, and the extension of the `§10` item 5 pattern-redaction residual to answer text. Tracked CVE `CVE-2026-12890` (sqlite3 `PRAGMA`) unresolved — owed before the I3 commit.

---

## 4. Tester (`tester`) — checks, false greens, blocked rows

| Item | Finding |
| --- | --- |
| Placement | `orchestration/web/server.py` reddens `tests/test_static_scans.py:80-81`; the allowlist edit converts an absolute invariant into a reviewed exception list while `§3.1`/`AR-01`/`SEC-05` keep asserting the invariant. A new top-level root is scanned by nothing. Required: `orchweb/{__init__,server,pages,readstore}.py` + `pyproject.toml:26` + a new scan module with a planted second importer. |
| Registry | Base 5 + the unregistered tkinter surface + the web surface = **7**; the plan's `6` matched one surface. One surface per commit; check the set, never a lone `wc -l`. |
| False greens | AC-01, AC-02, AC-24 already true at base; AC-05 has no base; AC-08's `grep -c no-stdin` cannot see placement; AC-11 is green because it scans nothing; AC-12 counts text, not roots (7 call sites today); AC-17's number is wrong. |
| Cannot measure what they claim | AC-03 errors out under a deletion outcome; AC-04's roots miss `CHANGELOG.md`; AC-06 pins a stale commit and omits the heading re-anchor; AC-09 expects the exclusion to vanish at T-2 although I2a leaves `§2` intact; AC-10's pathspec is non-recursive; AC-13/AC-15 measure placeholders; AC-19 expected exit 1 where the code returns **2**. |
| Blocked rows | `BLK-STORE` is not genuine — synthetic fixtures are the tree's own pattern; `BLK-POSIX-MODE` is half genuine (the outcome is blocked, the guard is testable); `BLK-WEB-RENDER` is not absolute; `BLK-DOCKER-RUN` is authorisation and `AR-02`, so `N/A`; `BLK-SIGTERM` is half genuine and moot. |
| Phase verdict | PLAN-REJECT narrows to **PLAN-ACCEPT for the staging set**: I1a alone, and I1a+I1b+I1c+I2a+I3 as a set, conditional on the corrected rows, the `### 11.5` placement with `tests/test_spec_truthup.py` owned by I2a, one surface per design commit, and the ITSO re-verdict at the new blob. I4–I6 stay withheld. |

Two of its own corrections did not survive measurement and are recorded in the plan (§8.2): the dot-module test form works (`Ran 26 tests`, OK), and `chromium` exists on this host.

---

## 5. Product Designer (`product_designer`) — scope check and design record

| Item | Finding |
| --- | --- |
| Scope | **MATERIAL stands.** The request names seven human-facing surfaces, a terminal presentation and the tkinter GUI; internal-behaviour-only work would be the only case for no-impact. |
| Gaps in its own recorded contribution | the transcript follow pane; the `agents/*.md` browser; the "déclencher un flux" element; the provider and Ollama extras; `/api/hub/*` unstated (it is design **no-impact**); and its ID sequence skips `PD-07`…`PD-10`. |
| The 1-second refresh | Met only in the terminal (`__main__.py:221-229`, `:216-217`); a served page cannot meet it (`V11`, `V12`, SC 2.2.2). The plan must say so — the ledger in `§2.3` is that statement. Its `PD-11` check was also bypassable: extend it beyond markup to `send_header("Refresh"` and `Set-Cookie`. |
| Registry | Artefact list given for both surfaces, with the counts `5 → 6 → 7`, the `SURFACE_PAGES`/`SHIPPED_SURFACES`/`AS_BUILT_PAGES` edits, the README and inventory rows, and the planted baselines. `agent-monitoring` must land separately: its heading is normative today (`spec:1312`), so it needs no `OD-1`, and merging it into the web increment would make an unconditional truth-fix wait for a decision. |
| `OD-4` scope loss | The plan must name the deferred pages as deferred, with the refusing clause, owner and reopening condition — a decision, not a silent drop. |
| Per increment | I1a/I1b no impact; I2a/I2b no impact; **I3 material** (terminal presentation, with clause wording and checks); **I1c material**; **I4 material**; I5/I6 no impact (machine interface). |

---

## 6. Primary-thread verification and the claims it refuted

Re-measured at `623152e` by the thread that ran this step, independently of the consultations: authority `2df8299c…`/3304; `spec/orchestrator_gui.spec` absent; `"A web interface"` `:282` and `"no sockets, no network listener"` `:284`; `grep -c no-stdin` → 0; `grep -c recommended orchestration/backends.py` → 0; 8 live dead citations, 9 changelog occurrences, 94 across `.md`; 5 `surface:` markers and 7 as-built pages; `api/hub` 4; no tracked `Dockerfile`; `.acp-orchestrator` `drwxrwxrwx` and `state.sqlite3` `777`; `tests.test_spec_blob_pin` from the root → `Ran 26 tests`, OK; the six guard/doc modules → `Ran 163 tests`, OK; `modules_importing(` → 7 call sites; `pyproject.toml:26` include; `tests/test_spec_truthup.py:645-649` asserts four `### 11.` headings; `chrome`-family browser present; `issue-token` operand refusal returns 2.

Refuted in the process: the tester's "`tests.<module>` is not importable" and "no browser on this host"; `DV-01`'s "two roots"; the `R-A-30`…`R-A-40` reservation; and v3's own `:286` anchor.

---

## 7. Handed to the operator

Four decisions, in French, in the plan's `§3.2`: `OD-1` (authorise the `§2` amendment), `OD-2` (the loopback residual, re-phrased so its owner is a named human, with the host mode fix), `OD-3` (the two mirrors: banner stands, deletion is the decision), `OD-4` (the provider and Ollama pages: defer, or read-only later with their own spec pass). Everything else in the plan is either shipped behaviour, a rule-determined correction, or conditional work that starts only after an affirmative answer.

---

## 8. Second plan-review — v5 → v6

| Key | Value |
| --- | --- |
| Step | plan-review, read-only. Base `d6539bd0f469001e4c44013ac7431746f03c6d4f` (the plan step closed at `cfd6b8a`; a concurrent run landed `d6539bd` mid-step). |
| Reviewed artefact | [`orchestrator-gui-reentry-plan.md`](orchestrator-gui-reentry-plan.md) revision v5 → **v6** |
| Reused input | [`orchestrator-gui-reentry-contributions.md`](orchestrator-gui-reentry-contributions.md) Part B — the nine plan-step consultations. Not repeated. |
| Consultations this step | **Wave 1** `team_lead` (the `AGENTS.md`-mandated Lead review) and `product_designer` (the scope check on its own recorded contribution) in parallel. **Wave 2** `spec_specialist`, `tester`, `dba_dwh_specialist`, `itso`, `developer`, `documentalist` in parallel, each briefed with wave 1's findings. |
| Roles not consulted again | `analyst`, `architect` — their plan-step contributions were reused; no review finding contradicted the analyst, and the architect's `V15` claim was resolved three ways in the plan's §8.3 rather than re-consulted. |
| Independence | Eight separate sessions, each with its role ID, profile path and `AGENTS.md`; none shared a context with another or with the plan step's nine. |
| Availability gap | The `team_lead`'s runtime exposes **no delegation tool**, in this step as in the plan step. Its six follow-up briefs were dispatched from the primary thread, the case `AGENTS.md` names explicitly. No required role was unavailable. |
| Files written | this record and the plan. Nothing under `spec/`, `orchestration/`, `acpgen/`, `achat/`, `tests/`, `docs/design/` or `pyproject.toml`. |

### 8.1 Wave 1

**`team_lead` — verdict REVISE AGAIN.** Nine of `TL-R-01`…`TL-R-12` closed; `TL-R-03` re-opened as `TL-R-13`. Four blocking findings:

| ID | Finding |
| --- | --- |
| TL-R-13 | The pin-before-review deferral is **recorded, not authorised**, and its justification is false: only `I2b` depends on `OD-1`. `I2a`'s clauses touch no `§2`/`§10`/`§16.8`/`§20.2` text and answer no OD, so a pin is available now and `AGENTS.md`'s order is spec-first. → `OD-5`. |
| TL-R-14 | The ID question is auto-resolvable and must not be posed; the plan's own text uses `R-A-25/26/27` as decided, needs six ids where the gate's range offers five, and `R-PD-11`/`R-PD-12` cannot exist because `REQUIREMENT_RE` accepts `R-A` only. |
| TL-R-15 | `R-A-26` is pinned **before** `I3b` runs and `I3b` falsifies it: the clause admits `(0,0)` while `AC-23` demands non-zero. |
| TL-R-16…26 | `AC-28` does not reproduce (`163` vs `165`); `AC-18`'s `-k resolve` cannot fail; `AC-04`'s scope hides the `CHANGELOG.md` occurrences; §5's ownership is not disjoint against the live tree; the `0777` store has no disposition on the refusal branch (`TL-R-20` → `OD-4`); the notice's position contradicts `IT-C1`; plus errata (`:112` → `:131`, stale store figures, the `V15` over-scope). |

**`product_designer` — "design contribution DOES NOT MATCH SCOPE", corrected.** Two no-impact classifications were wrong (`I5`, `I7`); v5 cited six design identifiers it never issued (`R-PD-11`…`R-PD-15`, `PD-R-09`); `PD-R-08` the delegated-answer sentence was dropped from `I4`; `PD-R-10` the hub row named `OD-3` where `OD-2` applies; `PD-R-11` no substitute for the provider/Ollama loss; `PD-R-12` `§2.2` had no reopening column; `PD-R-13` `achat transcript` has no `--follow` (the follow ships as `orchestration transcript --follow`); `PD-R-14` **four** count literals, not three; `PD-R-15` the register's block header was unspecified; `PD-R-16` no row for the shipped MCP/control verbs; `PD-R-17` the profiles browser's second column; `PD-R-18` **no no-impact reason was recorded anywhere**; `PD-R-19` an unevidenced `WCAG 2.2 AA` claim in the mirrors. Every one of these is applied in v6.

### 8.2 Wave 2

| Role | Ruling |
| --- | --- |
| `spec_specialist` | `SS-07` no `R-PD-*` may be pinned (invisible to the scan, reddens the keyword parity at `tests/test_spec_truthup.py:471-475`). `SS-08` the mint is contiguous above the `R-A-16`…`R-A-19` block `D-19` reserves; this plan takes seven, `R-A-20`…`R-A-26`, and records that `D-19`'s boundary moves so the `achat` plan renumbers from `R-A-27`. `SS-09` the exact forced edits: `:85-103` block entry, `:467` re-derived tuple, `:645-649` `4 → 5`, `:485` when the write records its own `S1` item, `PINNED_COMMIT` = the `I2a` commit. `SS-10` the notice is the first line of the banner block below the H1 (so line 3), with `IT-C1` re-worded. |
| `tester` | `TS-R-09` `AC-28` = `165` today with a per-module shape, and the rows are not parametric (`def test_` count == `Ran` count). `TS-R-10` the locator's real test is in `DerivationTests`. `TS-R-11` `AC-04` must state its scope; `AC-05`'s markers are `≥5`, not `2`. `TS-R-12` four literals, `:499`'s floor untouched, `test_design_asbuilt.py` has none. **PLAN-ACCEPT** once those four rows are corrected. |
| `dba_dwh_specialist` | `DBA-03` `R-A-22` admits both header shapes; the stamp becomes its own clause with a check that a second open moves no mtime. `DBA-04` the stamp must not reuse `achat`'s `0x41434854`, measured to make its gate admit an `orchestration` store. `DBA-05` `I3b` must amend `test_no_schema_version_pragma_is_used`. `DBA-06` the table set must be derived from the writer's declaration, because `I3a` takes the store from 7 to 11 tables after the pin. Pipeline impact re-measured nil. |
| `itso` | `IT-N14` the notice position, with the re-worded `IT-C1`. `IT-N15` `V15` is **already false** on a literal reading (`tests/test_acpgen_gui.py:26`), so `I2b` must scope it to the §4 roots and to a module that exists only from its own commit. `IT-N16` the `0777` store needs **`OD-4`**, independent of `OD-1`; refusing the surface makes `IT-N7` moot but leaves `IT-N8` open, because the exposure exists without a socket. Verdict at `2df8299c…`/3304 unchanged; `I2b`/`I4`/`I5`/`I6` withheld. |
| `developer` | `DV5-12` `pyproject.toml` is **sequenced** (the `achat-web-cli` hunks landed at `d6539bd`); `tests/support/staticscan.py` and `tests/test_suite_size.py` have no writer in this plan; the scan modules stay separate files sharing one harness. `DV5-13` the reader must expose eight names and no `lock`/`recover`/write method, measured by AST and `dir()`. `DV5-14` the four `orchweb` test modules and their planted baselines; a naive scan of an absent package is green and empty, so the module tuple must be pinned. `DV5-15` the payload is feasible, `text` needs a column, and a masking row is owed — but a design gate is not warranted. |
| `documentalist` | `DOC-23` the task note has one writer, the `documentalist`, with the gate record as a verbatim annex. `DOC-24` `OD-3` option 3 struck: a French-only mirror is not the bilingual pair `AGENTS.md` defines. `DOC-25` **a pin is a content digest**, so `5364a72a…`/3251 is measurable at `1aaa4e2` and the Lead's "not a git object" ground proves nothing. `DOC-26` the notice under `## [Unreleased]` governs all nine occurrences; annotation, never correction. `DOC-27` `AC-06` rewritten to check single authorship. |

### 8.3 Disagreements reconciled

| Disagreement | Resolution |
| --- | --- |
| `team_lead` vs `documentalist` on `5364a72a` | The `documentalist` wins on measurement: the pin is a sha256 digest; `git cat-file -t` fails for every pin, including the one the v4 record accepted. The plan's "two pins back" figure stands, now with the commit that carries it. |
| `architect` vs v5 on `V15` | Both were partly right. The sentence is already false literally; the scan is green because it covers two roots. `I2b` must scope the sentence to the package roots. |
| `product_designer` vs `developer` on `I5` | Reconciled as **narrow** design impact: the payload carries the endorsement as data and masks at write, reviewed as a contract, not gated as a surface. |
| `itso` vs `spec_specialist` on the notice's physical line | Same rule, different arithmetic: the notice is the first line of the banner block below the H1 — line 3, because line 2 is blank. `AC-02` measures the order, not the raw index. |
| `spec_specialist` vs this plan on the ID count | The gate minted six (`R-A-20`…`R-A-25`); the DBA's stamp obligation is a seventh, so the plan takes `R-A-20`…`R-A-26` and records the consequence for the `achat` plan. |

### 8.4 Handed to the operator

**Five** decisions, in French, in the plan's §3.2, none carrying a `recommended` option: `OD-1` (authorise the `§2`/`§4`/`V10`/`V12`/`V15` amendment), `OD-2` (the loopback residual, nominally and time-bounded), `OD-3` (the two repaired mirrors; the French-only option is withdrawn as unlawful), `OD-4` (**new**: the `0777` store and its unmasked request texts, independent of `OD-1`), `OD-5` (**new**: pin `I2a`'s clauses before approval, or authorise the deferral in writing). The plan is approvable as a **staging** plan; implementation authorisation is not granted by it.

---

## 9. Third plan-review — v6 → v7

| Key | Value |
| --- | --- |
| Step | plan-review, read-only. Base `95e5796ded63acd573c89cd910077453c8da65b8`, branch `task/acpgen-v2.3.0`, tree clean. |
| Reviewed artefact | [`orchestrator-gui-reentry-plan.md`](orchestrator-gui-reentry-plan.md) revision v6 → **v7** |
| Reused input | [`orchestrator-gui-reentry-contributions.md`](orchestrator-gui-reentry-contributions.md) Part B — the nine plan-step consultations — and this record's §8 (the eight v5 → v6 consultations). Not repeated. |
| Consultations this step | **Wave 1** `team_lead` (the `AGENTS.md`-mandated Lead review) and `product_designer` (the scope check on its own recorded contribution), in parallel. **Wave 2** `architect`, `analyst`, `spec_specialist`, `tester`, `dba_dwh_specialist`, `itso`, `developer`, `documentalist`, in parallel, each briefed with wave 1's findings. **Follow-ups** `team_lead` (seven arbitration items, the record form, the ID space) and `spec_specialist` (clause count, `SE-2`, the freeze) — two further turns, because wave 2 produced two authority-level conflicts and one open clause-count question. |
| Roles not consulted again | none — every role was consulted. `analyst` and `architect` were **re-opened** because material gaps existed (the analyst's own orphan check failed against the request; the architect's rulings did not cover two interfaces the review touched). |
| Independence | Ten separate sessions, each with its role ID, profile path and `AGENTS.md`; none shared a context with another or with the earlier steps' seventeen. |
| Availability gaps | (1) The `team_lead`'s runtime exposes **no delegation tool** — third session, recorded; its briefs and its arbitration were dispatched from the primary thread, the case `AGENTS.md` names. (2) The `itso` could not consult **CISA KEV** or the **GitHub advisory API** (both refused automated access), so no KEV membership is claimed or denied and the gap is recorded as a finding rather than a clean pass. |
| Files written | this record, the plan, one `CHANGELOG.md` bullet. Nothing under `spec/`, `orchestration/`, `acpgen/`, `achat/`, `tests/`, `docs/design/` or `pyproject.toml`. |

### 9.1 Wave 1

**`team_lead` — verdict REVISE AGAIN.** The deciding reason is `TL-R-27`: the plan pins a reader contract the projection it also mandates cannot run against. Its walk of `TL-R-01`…`TL-R-26` scored **20 closed, 1 closed with a residue, 4 re-opened, 1 uncertifiable**, which corrects this record's own arithmetic (§8.1 claimed "9 of 12").

| ID | Sev | Finding |
| --- | --- | --- |
| TL-R-27 | BLOCKING | The reader's surface omits `directory`, which `views.py:155`/`:217` and `monitor.py:449` need; the two eight-name lists in v6 are different sets with the same cardinality. |
| TL-R-28 | BLOCKING | `AC-05`'s expected `9` is falsified (measured `10`), "insertions only" is already false over the range it names (`54 1`), and its anchors are stale. |
| TL-R-29 | material | Live-store figures are unanchorable by git SHA; two have moved (`attempts` 28 → 30, transcripts 78 → 80). |
| TL-R-30 | BLOCKING | `OD-5` is rule-determined and must be resolved `auto`, not posed. |
| TL-R-31 | material | `OD-4` option 1 is not deliverable inside this plan (the root is hard-coded at five sites). |
| TL-R-32 | material | `AC-36` reinstates the very grep v6 dismisses. |
| TL-R-33 | advisory | Errata: `modules_importing` returns a list; `AC-21` exits `2` before `orchweb/` exists; the pragma test's lines. |
| TL-R-34 | material | The record compresses `TL-R-16`…`TL-R-26` into one row and `TL-R-26` has no text at all. |
| TL-R-35 | material | "Arrêt propre sur SIGTERM" has 0 occurrences in the plan; `SEC-07` is neither carried nor refused. |
| TL-R-36 | advisory | The base drifted again after `e4ae175`. |

**`product_designer` — scope check: MATCHES SCOPE, application PARTLY APPLIED.** The impact classification is right in all eleven increments (six material, two narrow, three none-with-reason); what v6 gets wrong is the deliverable and the checkpoint. Findings `PD-R-20`…`PD-R-34`, of which four are blocking: a minted block code, a `pass` on subjects the repository pins blocked, an unenumerated route set, and missing design gates on `T-2a`/`T-3b`/`T-5`. It also measured that `I3a` would repeat, one increment later, the very defect `I1c` exists to repair.

### 9.2 Wave 2

| Role | Ruling |
| --- | --- |
| `architect` | `ARC-08` the reader is **path-free** (eight names, `transcript()` in, `directory` out) — re-ruled; `ARC-09` **eight enumerated paths** in `V10`; `ARC-10` the amendment set is **six** clauses (`V9`, `V10`, `V11`, `V12`, `V14`, `V15`); `ARC-11` the pasteable `V15` text; `ARC-12` **no packaging**; `ARC-13` an access line on stderr, not an audit row; `ARC-14` refusal parity (`404`, never a `StopIteration`); `ARC-15` the profile reader and the "gates" source; `ARC-16` errata — and the refutation of the Lead's `modules_importing` claim. |
| `analyst` | `AM-OG-06`…`AM-OG-11`: **two request orphans** — "Arrêt propre sur SIGTERM" and "aucun secret n'entre dans l'image" — plus the stop row's platform split, the exit-code contract, `SEC-07` unledgered, and two bookkeeping defects. Re-measured the superset relation: 3 French-only elements, **0** English-only. |
| `spec_specialist` | `SS-11` the title must not begin with a security prefix; `SS-12` the surface; `SS-13` **two commits** for `I2a`; `SS-14`/`SS-30` `S1-25`; `SS-15` the `AMENDED_BLOCKS` entry is a non-vacuity condition, **not** a red; `SS-16` citations by test name; `SS-17` no `questions` line in `§11`; `SS-18` `D-19` by file only; `SS-19` 14 moving citations; `SS-20` no minted code; `SS-21` AC-05's figures; `SS-22` the refutation; `SS-23` `## 21`. Follow-up: `SS-24` **eight** clauses with `R-A-27`; `SS-25` three store shapes; `SS-26` read-then-skip; `SS-27` the `13.7` cost; `SS-28` the surface leaves `I2a` and is minted as `R-A-28` in `I2b`; `SS-29` `R-A-23` cites `§16.8` and amends nothing; `SS-30` the moved ranges. |
| `tester` | PLAN-ACCEPT for the staging set conditional on eight row corrections; **PLAN-REJECT for `I4` as written**, accepted on the replacements. `TS-R-13`…`TS-R-25`: AC-05's base and the withdrawal of "insertions only", the marker form and floor `== 5`, AC-04 re-paired, AC-35 derived, AC-36 unsound as a count, AC-33 split, AC-21's exit status and form, AC-19's unnamed file, the path pairing, `test_release_docs.py` has no writer, and the stale count strings. |
| `dba_dwh_specialist` | `DBA-07` **three** store shapes (`S0`/`S1`/`S2`); `DBA-08` the register is a migration and `executescript` inside a transaction silently commits; `DBA-09` the stamp needs a presence read; `DBA-10` the relocation is undeliverable **and** a `st_mode` gate cannot pass under this interpreter on any host; `DBA-11` the true cost of a move (149 MB, 15 orphan trees, 24 locks, five call sites, 16 spec occurrences); `DBA-12` the at-rest residue; `DBA-13` the audit row's retention; `DBA-14` the register cannot express "open"; `DBA-15` two documents unwritten; `DBA-16` `AC-24`'s racy row; `DBA-17` errata. Pipeline impact nil, re-measured. |
| `itso` | Verdict re-issued: admitted with conditions `I0`/`I1a`/`I1b`/`I1c`/`I2a`/`I3a`/`I3b`/`I7`; withheld `I2b`/`I4`/`I5`/`I6`. `IT-N17` **`SE-1` is reopened by `I4`** (raised by no earlier consultant); `IT-N18` `SE-2`; `IT-N19` the surface; `IT-N20` the fixed statement set with `CVE-2026-119371`; `IT-N21` `CVE-2026-19553` (7.6 HIGH, in range, unreachable); `IT-N22` the advisory discipline (`CVE-2026-12890` struck with its query); `IT-N23` the read surface must not write; `IT-N24` termination; `IT-N25` served lines; `IT-N26` codes; `IT-N27` `OD-4`; `IT-N28` live figures. `IT-C1`…`IT-C12` re-worded. |
| `developer` | `DV6-01` the path-free reader costs 17 lines and produces byte-identical output; `DV6-02` the AST walk needs a floor; `DV6-03` the `\.write(` half is a guaranteed false red (`self.wfile.write` is in every handler); `DV6-04` the bare-token masking rows cannot pass on real data; `DV6-05` the packaging derivation; `DV6-06` `--port 0` is outside the enforced range and `V9`/`V14` are inherited silently; `DV6-07` `comm -3` cannot be empty where it is scheduled; `DV6-08` refusal fidelity and `dir()` hygiene; `DV6-09` the root is `<cwd>/.acp-orchestrator`, so a preview needs no flag; `DV6-10` `absolute_modules` is blind to `ImportFrom`; `DV6-11` the stop path is ~8 lines; `DV6-12` errata. |
| `documentalist` | `DOC-28` the notice and marker convention (one notice under `[Unreleased]`, one two-space marker per present-tense bullet, `3` + `2`); `DOC-29` AC-05's four assertions, and the bullet census command; `DOC-30` the v5 gap and the v7 bullet; `DOC-31` the note's contract and the commit-disjointness check; `DOC-32` the per-ID register form; `DOC-33` the two `DOC-*` spaces; `DOC-34` AC-03's seven instances; `DOC-35` template ownership and `docs/README.md`'s shape; `DOC-36`/`DOC-37`. |

### 9.3 Follow-ups — arbitration and clause freeze

**`team_lead`, second turn (seven rulings):**

| Item | Ruling |
| --- | --- |
| The reader's surface | **Ruled now, path-free**: `ARC-08` stands; rule 1 precedes rule 2 in the precedence order, so the architect's interface wins over `SS-12`'s wording while `IT-N19`'s security object is *stronger* without a path to hand out. **No `OD-6`.** |
| Packaging | `ARC-12` confirmed: `pyproject.toml` leaves `T-4`; `orchweb` joins `UNINSTALLED_FIRST_PARTY`; `AC-14` re-derived; `TL-R-19` restated. |
| `SE-1` | Obligation accepted; lands in `I2b`'s blob by default, its own blob only if the `spec_specialist` rules a re-issue may not share a blob; conditional on `OD-1`; `T-4` does not fall. |
| `SE-2` | Disposition accepted: the `I2a` blob carries the quoted exclusion or the re-issue, defaulting to "treat as security clause set". |
| Access record | Reconciled to **stderr only, no file**, with `total_changes == 0` asserted in `AC-24`. |
| `OD-4` | Option 1 **struck**; re-posed over three honest choices. |
| `OD-5` | Ladder confirmed: two-commit pre-submission pin, gate and verdict re-issued at the new blob; and `v7` must quote the ruling before `C1` may be written. |

**Record questions:** `DOC-32` accepted as binding, with the duty to say so where an ID has no text (`TL-R-26`); `DOC-33` confirmed — qualify cross-document citations inline, **do not re-mint**.

**`spec_specialist`, second turn (the freeze):** the mint is **eight** (`R-A-20`…`R-A-27`, the register's creation contract as `R-A-27`, **not** `R-A-13` member `13.7`, which would fire `SE-2`); a `### 11.5` that adds none of the nine pinned locators does **not** fire `SE-2` limb (b), so `R-A-23` cites `§16.8` rather than amending it; and the reader's method-name list **cannot** be frozen — it leaves `R-A-22` and is minted as **`R-A-28`** in `I2b`, so `I2a` does not wait on the operator and `AC-35` is withheld until `R-A-28` lands.

### 9.4 Disagreements reconciled

| Disagreement | Resolution |
| --- | --- |
| `architect` `ARC-08` (path-free eight) vs `itso` `IT-N19` and `spec_specialist` `SS-12` (nine, with `directory`) | **Rule 1 prevails on the form**, and rule 2's object is carried in full: one path resolved at startup, every transcript read through `check_transcript_path`, nothing rendered. The Lead ruled it; the record keeps `IT-N19`'s row with the reinforcement, not as a deletion. |
| `architect` `ARC-12` (no packaging) vs `developer` `DV6-05` (the append is green) | `ARC-12` stands — packaging is an architecture decision and the developer is a feasibility witness. `DV6-05`'s measurement is kept as the rejected alternative's evidence. |
| `architect` `ARC-13` (stderr) vs `itso` `IT-N23` (a separate 0600 file, if kept) | Reconciled: **stderr only this cycle, no file**, `total_changes == 0`. Both agree the store must not be written; only one form can be asserted today. |
| `itso` `IT-N19` vs `spec_specialist` `SS-12` on the count of names | Moot after the surface left `I2a`; `R-A-28` carries one list. |
| `team_lead` "the reader exposes `attempt` **and** eight names" vs `architect`'s derivation | Resolved by the derivation: `attempt` is dereferenced only by `monitor.py:519/566`, which `orchweb/` does not serve, so it is out; the check derives the set, so a future renderer re-adds it. Recorded as the one place where the plan reads a ruling through a clause. |
| `dba` `DBA-07` three shapes vs `spec_specialist` `SS-25` two-of-three admitted | Reconciled in `R-A-22`/`AC-22`: **three admitted**, two refused. |
| `dba` `DBA-14` (the register cannot express "open") vs `I3a`'s column list | Accepted: lifecycle columns added, and `AC-37` names the state field. |
| `documentalist` `DOC-19` vs `team_lead` on `5364a72a…` | Settled earlier (§8.3) and re-measured: the pin is a digest; `5364a72a…`/3251 is carried at `1aaa4e2`. |

### 9.5 Primary-thread verification (independent of the consultations)

Re-measured at `95e5796` by the thread that ran this step: authority `2df8299c…`/3304; `spec/` = 12 files; `spec/orchestrator_gui.spec` absent; guard suite `Ran 165`, `OK`, per module `28 / 12 / 31 / 23 / 20 / 51`; 4 live dead citations (`agents/spec_specialist.md:69`, `:77`, `spec/achat-web-cli.md:47`, `.fr.md:50`); `CHANGELOG.md` 10 occurrences, `1` `## `, `17` `### `, markers `0`; design `5` markers, `7` as-built pages; literals `5/5/6/5`, floor `8`; `### 11.` = `4`; `grep -c no-stdin` = `0`; `BLK-AT-TRAVERSAL` occurs only in the plan (`2`), `BLK-WEB-RENDER` in `spec` `3`, checklist doc `13`, tests `7`; `store.directory` at `views.py:155`, `:217`, `monitor.py:449`; `docs/README.md` `3` `### ` subsections; live store `runs 8 / steps 48 / attempts 30 / agents 16`, 7 tables, `schema_version 11`, `journal_mode delete`, modes `777`/`777`, 24 locks, 80 transcript files, tree `149 030 559` B; `sqlite 3.50.4`; request texts: 4 of 8 contain the **word** `password`, 0 `hunter2`, 0 shaped assignment with a value; transcripts: **125 lines in 12 files** carry a literal `password=hunter2`, and `redact_text` on those lines would change them — so the "masked at write" claim is falsified for the live store, while the read path re-masks before rendering.

### 9.6 The register — one row per ID (`DOC-32`)

Every ID below carries its own row. Severity: B = blocking, m = material, a = advisory. Disposition names the acceptance row that now holds it, or the reason it is retired.

| ID | Sev | Measurement (command → value @ `95e5796`) | Disposition |
| --- | --- | --- | --- |
| TL-R-16 | B | six-module suite → `Ran 165` (`28/12/31/23/20/51`) | closed — `AC-28` |
| TL-R-17 | B | `DerivationTests.test_every_artifact_carries_one_locator_resolving_to_one_heading` → `Ran 1`, OK | closed — `AC-18` |
| TL-R-18 | m | `CHANGELOG.md` occurrences `9` at `d6539bd`, **`10`** at HEAD | re-opened as `TL-R-28`; closed by `AC-05` |
| TL-R-19 | m | `pyproject.toml:27` include; `test_suite_size.py:27` declaration | re-opened by `ARC-12`; closed by `AC-14` |
| TL-R-20 | m | `.acp-orchestrator` `drwxrwxrwx`, db `777` | closed as a finding; the **disposition** is `OD-4` |
| TL-R-21 | m | mirror lines: H1 `1`, blank `2`, blockquote `3-4` | closed — `AC-02` |
| TL-R-22 | a | `"11.2"` at `tests/test_spec_blob_pin.py:131` | closed (errata applied) |
| TL-R-23 | m | three v6 sets of live figures, none with an instant | re-opened as `TL-R-29`; closed by §1.1/§1.2 and `AC-40` |
| TL-R-24 | m | `V15`'s sentence false literally (`tests/test_acpgen_gui.py:26`) | closed — `ARC-11` text, `AC-31` |
| TL-R-25 | m | `5364a72a…`/3251 carried at `1aaa4e2` | closed (record §8.2) |
| TL-R-26 | — | **no text exists anywhere in `docs/`** (`grep -rn 'TL-R-26' docs/` → 0 rows) | **uncertifiable**; recorded as such, never re-used (`TL-R-34`, `DOC-32`) |
| TL-R-27 | B | `views.py:155`/`:217`, `monitor.py:449` need `store.directory`; v6's two lists differ | closed — `ARC-08`, `R-A-28`, `AC-35` |
| TL-R-28 | B | 10 occurrences, `5+5`, `numstat 54 1` | closed — `AC-05` |
| TL-R-29 | m | `attempts 30`, transcripts `80`, no anchor | closed — §1.1 convention, `AC-40` |
| TL-R-30 | B | `AGENTS.md` "Planning"; `:1083`; rule 6 | closed — `OD-5` deleted, §3.1 row |
| TL-R-31 | m | five hard-coded roots; `chmod` inert | closed — §2.2 row 18, `OD-4` |
| TL-R-32 | m | count form measures 5 vs 2 on live code and passes on an absent root | closed — `AC-36` |
| TL-R-33 | a | `modules_importing` returns `set()`; `AC-21` exits `2`; pragma `def` `:307` | first limb **refuted and withdrawn** (§8.2); others closed |
| TL-R-34 | m | `review.md:143` one row for eleven IDs | closed — this §9.6 |
| TL-R-35 | m | `grep -c SIGTERM` in the plan → `0` | closed — §2.3 row, `AC-41` |
| TL-R-36 | a | base moved `02afa0b`/`0b5420a`/`95e5796` after `e4ae175` | closed — base restated, §1.1 |
| PD-R-20 | B | `BLK-AT-TRAVERSAL` `0` outside the plan; `BLK-WEB-RENDER` `3/13/7` | closed — `I1c`/`AC-33b` |
| PD-R-21 | B | `BLOCKED_TOKEN` `:142`, six subjects `:150-157`, conformance regex `:102` | closed — `AC-33a/b/c` |
| PD-R-22 | B | five views (`fr:60-70`), one `GET /` tested | closed — `ARC-09` route table, `AC-45` |
| PD-R-23 | B | `T-2a`/`T-3b`/`T-5` had no design slot | closed — §5 column, §3.1 row |
| PD-R-24 | B | `COMPONENT_NAMES` 16, unchanged by `I3a` | closed — `I3a`'s change set, `AC-19` |
| PD-R-25 | m | nine negative greps, four positive obligations unchecked | closed — `AC-15`/`AC-19`/`AC-44` positive rows |
| PD-R-26 | m | constant header `__main__.py:334` = 80 columns | closed — §3.1 block row, `AC-19` |
| PD-R-27 | m | `V12` fixes `lang="en"`; the plan fixed none | closed — `I2b`/`I4` clause |
| PD-R-28 | m | `V9 :2994`, `V14 :3020` contradicted the build | closed — `ARC-10`, `AC-31` |
| PD-R-29 | m | gatekeeping table `9` rows for `11` profiles | closed — `ARC-15`, `AC-44` |
| PD-R-30 | a | `PD-R-06`/`07`/`09` cited without wording | closed — §9.6 rows, `DOC-32` |
| PD-R-31 | a | longest OD line `506`, choices `522`, option `281` | closed — §8.2 correction |
| PD-R-32 | a | `AC-03` measured 2 of 7 instances | closed — `AC-03` |
| PD-R-33 | a | template owner unspecified; `T-1a`/`T-1b` siblings | closed — `DOC-35`, `AC-02` |
| PD-R-34 | a | `SHIPPED_SURFACES` `3`, not named by `I1c` | closed — `I1c`, `AC-17` |
| SS-11 | B | nine declared headings, `found_headings` claims by prefix | closed — `AC-09` |
| SS-12 | B | three surfaces in three declarations | superseded by `ARC-08`/`R-A-28`; closed |
| SS-13 | B | `e72aa40` states a commit cannot carry its own SHA | closed — `AC-08` |
| SS-14 | B | `S1` `range(1, 25)` at `:485`; `R-A-10` check `1..24` | closed — `I2a`, `AC-39` |
| SS-15 | m | `AMENDED_BLOCKS` entry removed → still `OK` | closed — `I2a`, `AC-39` |
| SS-16 | m | tuple form shifts `:467→:469`, `:485→:487`, `:645→:647` | closed — note records both |
| SS-17 | B | `add_parser('questions')` → `0`; the inventory omits ten verbs | closed — `I2a` |
| SS-18 | m | `R-A-1[6-9]`/`R-A-2[0-9]` → `0` in `spec/`; `D-19` at release-cut `:210` | closed — §3.1 row |
| SS-19 | m | 14 citations move past `:1136` | closed — `AC-38` |
| SS-20 | B | identical evidence to `PD-R-20` | closed — `AC-33c` |
| SS-21 | a | `10`; anchors `:171/:189/:252/:506/:514`; markers `0` | closed — `AC-05` |
| SS-22 | a | `staticscan.py:237/241` (`set()`) | closed as a refutation (§8.2) |
| SS-23 | m | `## 21` free; `## 20` taken (`:2924`) | closed — `I7`, `AC-30` |
| SS-24 | B | `13.[0-9]` members `6`; docstring-only carrier | closed — `R-A-27`, `AC-39` |
| SS-25 | B | live `(0,0,11,7)`; after DDL `(0,0,16,11)` | closed — `R-A-22`, `AC-22` |
| SS-26 | B | re-stamp dirties page 1, moves mtime | closed — `AC-23` |
| SS-27 | m | keyword in a `13.7` member reddens 2 tests | closed — route not taken |
| SS-28 | B | the surface cannot be frozen while contested | closed — `R-A-28` in `I2b`, `AC-35` |
| SS-29 | m | §16.8 is one of the nine pinned headings | closed — §3.1 row |
| SS-30 | a | `S1-25` range wording; `R-A-10`'s check | closed — `I2a` |
| TS-R-13 | B | `numstat d6539bd..95e5796` = `54 1`; two runs in one range | closed — `AC-05` |
| TS-R-14 | B | `^\*\*` count `0`; the marker is a two-space continuation | closed — `AC-05` |
| TS-R-15 | B | `4` at HEAD, `8` at `d6539bd`; title wider than the pathspec | closed — `AC-04` |
| TS-R-16 | B | derived set `{close,current,directory,history,list_runs,questions,run,steps}` | closed — `AC-35` (surface re-derived by `ARC-08`) |
| TS-R-17 | B | grep count `5` vs `recover=False` `2`; absent root `0 == 0` | closed — `AC-36` |
| TS-R-18 | B | five cells `blocked (BLK-WEB-RENDER)` at `:86/87/89/90/126` | closed — `AC-33a/b/c` |
| TS-R-19 | B | `grep … orchweb/` exits `2`; `REDACTED = ` measures a name | closed — `AC-21` |
| TS-R-20 | B | `awk 'length>80'` with no operand reads stdin | closed — `AC-19` |
| TS-R-21 | m | `transcript_path` guarantees containment, never injectivity | closed — `R-A-28` inline validation |
| TS-R-22 | m | `test_release_docs.py:279-284` discards the notice's region; no writer | closed — §5 `T-1b` |
| TS-R-23 | a | `modules_importing` → `set()` | closed as a refutation (§8.2) |
| TS-R-24 | a | `Ran 165`, `OK` at `95e5796` | closed — `AC-28` unchanged |
| TS-R-25 | a | four stale "five" strings `:387/:392/:397/:482` | closed — `I1c` |
| DBA-07 | B | three shapes measured, `schema_version` `11` vs fresh `9` | closed — `R-A-22`, `AC-22` |
| DBA-08 | B | `executescript` inside `write()` commits; partial schema survives | closed — `R-A-27`, `I3a` |
| DBA-09 | B | second open moves mtime; presence read required | closed — `AC-23` |
| DBA-10 | B | `chmod 0o700` → `0o777` on `v9fs` and on ext4-over-UNC | closed — `OD-4` option 1 struck |
| DBA-11 | m | `149 030 559` B; 15 orphan trees; 24 locks; 16 spec occurrences | closed — `OD-4` text, §8.1 |
| DBA-12 | m | 1 039 records outside the masker's fixed point; 774 would change | closed — §1.2 row, `AC-40` |
| DBA-13 | m | `question_audit` `1` after drop; `foreign_key_check` empty | closed — `R-A-21`, `AC-20` |
| DBA-14 | B | no lifecycle column; 300-column label round-trips at `300` | closed — `I3a` columns, `AC-37` |
| DBA-15 | m | `docs/monitoring.md:70`, `docs/orchestration.md:155` document self-migration | closed — §5 writer slots |
| DBA-16 | a | every write creates `<db>-journal` for its duration | closed — `AC-24` wording |
| DBA-17 | a | `80` files; `def` `:307`; chmod pair `:66`/`:74` | closed — §1.1/§1.2 |
| IT-N17 | B | `SE-1` `:1090-1097`, expiry `2027-03-06`, reopen trigger "any rendering…" | closed — `I8`, `AC-42` |
| IT-N18 | B | `SE-2` limb (b) at `:1083` | closed — §3.1 row, `SS-29` |
| IT-N19 | B | `views.py:155/:217`, `monitor.py:449`; `check_transcript_path` `:566` | closed — `ARC-08`/`R-A-28` carry its object |
| IT-N20 | B | SQLite `3.50.4` < `3.54.0`; CTE probes bounded | closed — `R-A-22`, `AC-22`, `AC-34` |
| IT-N21 | B | `0` `ssl` imports; interpreter `3.14.7` in range | closed — `AC-34`, note's advisory table |
| IT-N22 | B | `CVE-2026-12890` → NVD `totalResults 0` at `09:27:22.512Z` | closed — `AC-34` |
| IT-N23 | B | `journal_mode delete`; any write leaves a journal | closed — `AC-24`, `AC-43` |
| IT-N24 | B | plan `SIGTERM` `0`; `V15` sentence is the analogue | closed — `AC-41` |
| IT-N25 | B | `R-A-03` binds transcripts only; `SEC-01` is a contribution | closed — `R-A-23`, `AC-15` |
| IT-N26 | B | code register measured above | closed — `AC-33b` |
| IT-N27 | B | five roots; `state.py:65-77` swallows `OSError` | closed — `OD-4`, `AC-29` |
| IT-N28 | m | `attempts 30`, transcripts `80` | closed — §1.1, `AC-40` |
| DV6-01 | B | reader probe: `AttributeError: 'Reader' object has no attribute 'directory'`; adapter output byte-identical (`2010` lines) | closed — `R-A-28` |
| DV6-02 | B | eight planted fixtures: 1 green / 7 red | closed — `AC-36` |
| DV6-03 | B | `acpgen/gui.py:360` `self.wfile.write` | closed — `AC-36` |
| DV6-04 | B | `1 331` bare `hunter2`, `430` shaped, in `33` files | closed — `AC-15`, `AC-21`, `AC-40` |
| DV6-05 | m | `first_party_packages()` derives; append adds `{"orchweb"}` | closed — `AC-14` (route changed by `ARC-12`) |
| DV6-06 | B | `MIN_PORT = 1`; `validate_port(0)` exit `2` | closed — `I2b` `V7`, `AC-29` |
| DV6-07 | B | `git ls-files 'orchweb/*.py'` → `0` at `T-2b` | closed — §4 `I2b`, `AC-31` |
| DV6-08 | m | probe's reader exposed `db` → `dir()` returned `9` | closed — `AC-35` |
| DV6-09 | m | `__main__.py:485` `Path.cwd()` | closed — §4 conventions |
| DV6-10 | m | `absolute_modules` on a planted import → `{"orchestration"}` | closed — `AC-11` |
| DV6-11 | m | `acpgen/gui.py:435-437` lifecycle precedent | closed — `AC-41` |
| DV6-12 | a | three errata | closed — §8.2 |
| DOC-28 | B | `awk 'NR>7 && NF'` → line 9 `### Added`; markers `0` | closed — `AC-05` |
| DOC-29 | B | `^\*\*` `0`; `54 1`; `9`→`10` | closed — `AC-05` |
| DOC-30 | B | `02afa0b` `20 0`; `cfd6b8a` no `CHANGELOG.md` | closed — v7 bullet, §8.1 |
| DOC-31 | B | note absent; `git log` on an absent path exits `0` | closed — `AC-06` |
| DOC-32 | B | `review.md:143` one row for eleven IDs | closed — this §9.6 |
| DOC-33 | B | six colliding `DOC-*` IDs across two live plans | closed — §7.5 qualification |
| DOC-34 | B | 7 instances, `AC-03` measures 2 | closed — `AC-03` |
| DOC-35 | B | `docs/README.md` `3` `### `; `I1a` referenced an unregistered template | closed — §3.1 row, `AC-02` |
| DOC-36 | m | `DOC-23`…`DOC-27` in two cells | closed — rows above |
| DOC-37 | a | `[Unreleased]` is `1 454` lines over 17 blocks | recorded in the note as a limitation |
| AM-OG-06 | B | plan ledger `15` rows for 24 request members; two orphans | closed — §2.2/§2.3 |
| AM-OG-07 | B | plan `no live thread` `0` | closed — `I4`, `AC-41` |
| AM-OG-08 | B | SIGTERM `rc 15`, handler never run | closed — `AC-41`, §2.2 row 19 |
| AM-OG-09 | m | exit-code table `:2205-2207` | closed — `I4` (`130`), `AC-41` |
| AM-OG-10 | m | `SEC-07` `0` in the plan | closed — §3.1 row, §2.2 row 1 |
| AM-OG-11 | a | "three French-only" table had 4 rows; superset `1` unmeasured | closed — §2.4 |

### 9.7 Handed to the operator

**Four** decisions, in French, in the plan's §3.2, none carrying a `recommended` option: `OD-1` (authorise the `§2`/`§4`/`V9`–`V15` amendment, in its amended form), `OD-2` (the loopback residual, nominally and time-bounded — re-cut on the corrected exposure evidence), `OD-3` (the two repaired mirrors; the French-only option stays withdrawn), `OD-4` (**re-posed**: separate task, or a written nominally-owned acceptance — option 1 is struck as undeliverable). `OD-5` is gone, resolved `auto`. No sixth question exists: the reader surface was ruled, not posed. The plan is approvable as a **staging** plan; implementation authorisation is not granted by it.

## 10. Fourth plan-review — v7 → v8

**What was different this time.** The console put v7's four operator decisions (`OD-1`…`OD-4`) to the operator and the operator answered none of them, replying "use your judgment" to all four. A fourth attempt that re-posed the same four questions would have looped; the step's assignment was therefore to reuse the thirty recorded consultations, reconcile them, and resolve what could lawfully be resolved. Seven fresh sessions ran in two waves — wave 1 (`team_lead`, `product_designer`) to test the proposed dispositions and the scope match, wave 2 (`spec_specialist`, `itso`, `tester`, `documentalist`, `architect`) on the gaps wave 1 named.

### 10.1 Dispatch and independence

| Fact | Value |
| --- | --- |
| Base measured by every session | `ac15120792fcdb642ba2d6c6e047b83296f9c2b8`, `git status --porcelain` empty at start and end |
| Authority blob | `sha256 2df8299c…` / `3304` lines, byte-identical to `95e5796` (`git diff --stat 95e5796..ac15120 -- spec/` empty) — **no gate re-run owed** |
| Guard suite, re-measured by the primary thread and by four sessions | `Ran 165`, `OK`, per module `28 / 12 / 31 / 23 / 20 / 51` |
| Sessions | 7 (2 + 5), each briefed with its role ID, its exact `agents/<id>.md` path and `AGENTS.md`, none sharing a context with another or with the earlier 30 |
| Nested delegation | **Unavailable** (fourth session running): the `team_lead`'s runtime exposes no delegation tool, so its report returned eight proposed assignments and the primary thread dispatched seven of them; the eighth (a `dba_dwh_specialist` charter) was folded into the plan as `I9` with its owner named, to be consulted at `I9`'s own plan revision |
| Writes by any session | **None.** No file under `spec/`, `orchestration/`, `acpgen/`, `achat/`, `tests/`, `docs/design/` or `pyproject.toml`; no commit; no Oracle connection; no credential handled |
| Live-state probes | read-only, `mode=ro`; two sessions read the store independently at 11:40Z and 11:41Z and agreed on every overlapping figure |
| Dependency consultation | NVD, OSV and EPSS answered; **CISA KEV, the GitHub advisory API and the PSF security page refused** automated access — the gap is unchanged and no clean consultation is claimed |

### 10.2 Wave 1 — `team_lead` and `product_designer`

| ID | Sev | Finding (measurement at `ac15120`) | Disposition |
| --- | --- | --- | --- |
| `TL8-R-01` | B | Plan §3.2 still posed `OD-1` while Part A `§2:282-284` excludes the surface; opening it is a scope change **and** a disclosure change | **OD-1 = `auto`, deferred to the status quo**; eight increments run; the question stays open and is not native to refusal (§3.2) |
| `TL8-R-02` | B | `OD-2` is moot without a listener, but `IT-N8`'s disclosure survives: `.acp-orchestrator` `drwxrwxrwx`, `state.sqlite3` `777`, `125` lines / `432` occurrences / `12` files | Withdrawn as moot; the surviving disclosure is re-homed to `OD-4`'s reservation and `AC-40` |
| `TL8-R-03` | B | `OD-3`'s deletion is irreversible; rule 4 and `AGENTS.md` "Autonomy" put it beyond a silent default | **`OD-3` = `auto`, kept and repaired**; deletion explicitly unauthorised and open |
| `TL8-R-04` | B | `OD-4`: modes `777/777`, `81` transcript files, the `TL8-R-02` residue | **Reservation, never an acceptance**: `I9` with owner, reopen condition, hard gate |
| `TL8-R-05` | B | `R-A-22` is pinned in `I2a` while its only conformance row `AC-22` names a module that does not exist (`ls -d orchweb` absent) | Independently reached by the `architect`; resolved by **the seven-id mint**, `R-A-22` held for the reader's blob (`SS-R-05`, `ARC-R-02`) |
| `TL8-R-06` | B | `AC-15` and `AC-21`'s middle clause are deferred with the reader, so `R-A-23` — the one security clause landing — had no row | **`AC-46`**: masked at write **and** on the console path, with a prose control |
| `TL8-R-07` | B | Rule 8 names two carriers; `docs/tasks/acpgen-v2.3.0-closure.md:84` is the only live one, and v7 gave it a single writer (`T-8 = I8`) that is deferred | **`T-1b` becomes §2's writer**; one row + one preamble sentence; §12 and the `SE-\d` set stay closed (`DOC-R-06`) |
| `TL8-R-08` | B | `SE-1`'s trigger is an event test (`:1097`); v7's "if `OD-1` is refused it is never owed" is a false dichotomy | **Dormant, not discharged**: the re-issue is owed by the first run that admits a rendering surface, whatever this cycle decides |
| `TL8-R-09` | B | 47 `AC-` rows, 26 blocked; 17 fully deferred, 8 split | Withheld, never withdrawn: each keeps ID, requirement, owner, red and reinstating commit (§6.2) |
| `TL8-R-10` | B | Base row said `95e5796` while HEAD is `ac15120`; `git diff --numstat 95e5796..HEAD` → `26 0 CHANGELOG.md`; the anchors moved | Base re-stated; anchors by content (`197/215/278/532/540`); `spec/` byte-identical so no gate re-run |
| `TL8-R-11` | m | "the orphan set is now empty" is false under the deferral: the SIGTERM element's carrier (`I4`) is deferred | **Transferred in writing** to that run's plan, named in §2.4 — not claimed delivered |
| `TL8-R-12` | B | §5's `T-2a` gate cell omits `product_designer` while §7.4 calls `I2a` material — an internal contradiction against rule 3 | `T-2a` gains the slot; the block's form is frozen in §3.3 so a gate has bytes to compare |
| `TL8-R-13` | m | Status row and §8.4 read "conditional on four operator decisions" | Replaced: conditional on **three gate re-issues** (§8.4) |
| `TL8-R-14` | B | `OD-4`'s option 1 had no charter, no owner slot, no gate | **`I9`** chartered: owner, migration scope, cost, gate, and the hard rule "no listener before it lands" |
| `TL8-N-01` | a | `R-A-26` is **not** an orphan (`PRAGMA application_id` → `0` today, `I3b`/`AC-23` carry the write side) | Recorded; only its consumer is deferred |
| `TL8-N-02` | m | `sed -n '7,9p' CHANGELOG.md` → `## [Unreleased]`, blank, `### Added`: v7's "line 8" is the blank line | Notice at **line 9**, `### Added` moves to 11 (`DOC-R-01`, `TS-R-30`) |
| `TL8-N-03` | a | `BLK-AT-TRAVERSAL` occurs `4` times in the plan and `2` in this record, not "twice in the plan" | Corrected; the load-bearing half holds (no spec, test or code registers the code) |
| `TL8-N-04` | m | Live figures moved: `attempts 31`, `81` transcript files, tree `151 365 071` B | Re-dated with instant and base SHA (§1.2) |
| `TL8-N-05` | — | `Ran 165`, `OK`, `28/12/31/23/20/51` reproduce unchanged at the new base | Confirms `AC-28`'s base row |
| `TL8-N-06` | a | ITSO verdict covers exactly the eight staged increments; the record's `IT-C5` check would redden (`432`/`125`) | No ITSO gap this cycle; `AC-40`'s disclosure form is the honest carrier |
| `PD-R-35` | B | Contributions `:581` says "**none** in `I0`, `I1a`, `I1b`, **`I5`, `I7`**"; the plan makes `I5`/`I7` narrow | Recorded no-impact claim **wrong**; corrected in place (`DOC-33`: not re-minted) |
| `PD-R-36` | B | The increment census is wrong twice: 12 rows in the plan, "six of eleven" in contributions, "all eleven" in the record; `I8` is absent from both | Count corrected: **6 material / 3 narrow / 3 none** over twelve |
| `PD-R-37` | B | Review §5 recorded `I2a`/`I2b` as "no impact" while the plan makes them material | **Wrong**; corrected in place with the v4/v5 date noted |
| `PD-R-38` | B | Material increments with no design gate slot: `T-2a`, `T-2b`, and `I2a`'s own `Gate:` line | Closed for `T-2a` (§5); `T-2b`'s is owed before that run |
| `PD-R-39` | m | `T-8` names `product_designer` in its owner cell but not in its gate cell; `T-1c` gates itself | Independent session named for `T-1c`; `I8`'s narrow slot recorded |
| `PD-R-40` | B | `I2a` does not pin the block it claims to pin: the eight clauses carried only `R-A-24`'s literal and `R-A-25` | **`B-1`/`C-1`**: `R-A-24` carries header width, prefix, row shape, budget, order and ASCII rule |
| `PD-R-41` | B | `T-3a`'s file list holds no `docs/design/*` and no `tests/test_design_checklist.py`; the sequencing rule names `T-1c → T-4`, which the deferral never reaches | `T-3a` owns the three design paths and the checklist; sequenced **`T-1c → T-3a`** |
| `PD-R-42` | B | The block has no lawful locator; `PD-R-04` recurs | Locator on the new `### 11.5` heading, which `I2a` makes unique; `questions-block.md` carries no `surface:` marker (precedent `docs/design/review.md:9`) |
| `PD-R-43` | B | ASCII-only with no rule, against French input: **8 of 8** request texts carry non-ASCII, `4 438` characters | **`?` substitution** through the house helper (`acpgen/presentation.py:87`), stated in `B-1` and tested on a French fixture; the cost is a notice to the operator (§8.5) |
| `PD-R-44` | m | The question line's prefix is unspecified; `Q{i}/{n}` occurs once, in the contributions | Prefix `Q{j}/{n} ` pinned in `B-1`; the budget arithmetic stated with it |
| `PD-R-45` | m | The block does not say where an answer is given | Closing line naming the `operator_delegate` in the primary thread (`AC-19`) |
| `PD-R-46` | m | The free-text option is unruled although `agents/operator_delegate.md` rule 1 requires it | `I3b`: at most one marker, never on the free-text row (`AC-19`, `AC-46`'s family) |
| `PD-R-47` | m | "the register" collides with `§11.3`'s pinned recommendation register (19 uses) | Renamed **the questions register** throughout |
| `PD-R-48` | m | `I1c`'s stale-string list is incomplete: `tests/test_design_asbuilt.py:7`, `:48`, `:291`; `docs/design/as-built/index.md:1`, `:5`, `:16` | Added to `I1c`'s change set (verified present) |
| `PD-R-49` | m | `AC-17` encodes a deferred increment's end state and is marked runnable | Frozen at `5 → 6` / `5/7/3 → 6/8/4`; the later term stated as withheld |
| `PD-R-50` | m | AC-19's artefact `build/previews/questions.txt` is untracked and cannot be the sole evidence | Split: in-module assertion + a captured artefact under a temporary cwd (`TS-R-36`) |
| `PD-R-51` | m | `I7`'s narrow gate criterion is unasserted | `AC-30` gains the Part A window's claim greps and the `R-A-24` citation |
| `PD-R-52` | m | "the clause texts are frozen in the plan" is untrue: `grep -c SHALL` over the plan → `0` | The seven texts are written out (§3.3 `C-1`) |
| `PD-N-01` | a | `AC-19` asserts one width where the profile requires 80/120/200 columns | Recorded; the in-module assertion is the 80-column floor this cycle can hold |
| `PD-N-02` | a | `CHECKLIST_HEADER` has no surface column and `BLOCKED_SUBJECTS` is SC-keyed globally | `I1c` gives the surface its own SC→verdict table |

### 10.3 Wave 2 — `spec_specialist`, `itso`, `tester`, `documentalist`, `architect`

| ID | Sev | Finding (measurement at `ac15120`) | Disposition |
| --- | --- | --- | --- |
| `SS-R-04` | m | A cited ID with no row — a `DOC-32` violation inside the very cell it governs | Row supplied: §3.1's "the two writes' consistency" rule |
| `SS-R-05` | B | `R-A-22` has **no carrier** inside the approved set: every limb it pins is a property of the reader, whose only increment is deferred, and `AC-22` names a module that does not exist | **The mint shrinks to seven** (`R-A-20`, `-21`, `-23`, `-24`, `-25`, `-26`, `-27`); no renumbering; a hole is lawful and declared |
| `SS-R-06` | B | The forced test-side edits, with the values the shrink produces | `:467` → `range(1, 16)` plus `20, 21, 23, 24, 25, 26, 27` (22 ids); `:485` → `range(1, 26)`; `R-A-10`'s check `1..25`; `AMENDED_BLOCKS` = `7`; parity `22 == 22`; headings `4 → 5`; the `C2` constants; `DECLARED_HEADINGS` unedited |
| `SS-R-07` | m | `### 11.5` lands inside a region a live test reads (`tests/test_spec_truthup.py:557-558`, `:686-735`) | Four prohibitions added to `I2a`: no `CR-\d\d`, no `\| Residual scope`, no `\| Expiry, earlier event`, no `DEV-WEB-` |
| `SS-R-08` | m | The record's `SE-1` row says the route fires "the same earlier event as `SE-2`" and then states limb (a) only; the ambiguity is in the authority (`:1096`) | Fires **neither** limb; the ambiguity is not repairable this cycle because `:1090-1097` sits inside a declared security heading |
| `SS-R-09` | B | "if `OD-1` is refused it is never owed" is **wrong**: a trigger is an event test, and a refusal post-dates the event | The Lead's replacement wording carried verbatim (§3.1, §2.2 row 4) |
| `SS-R-10` | B | `I7`'s "next free id after `I2a`'s mint" collides with v7's own `R-A-28` declaration | `## 20` takes **`R-A-30`** upward; `R-A-22`, `-28`, `-29` held by a stated hold table (`H-1`) |
| `SS-R-11` | B | `SS-R-04` is cited in the plan and has no row anywhere | Row supplied (above) |
| `SS-R-12` | a | "the **nine** declared security prefixes" is imprecise for the authority | **Eight**; the ninth belongs to `spec/monitoring.spec` |
| `SS-R-13` | a | `I3b`'s outcome described a reader no increment builds | Re-stated: an identity a **future** reader can verify; no reader this cycle |
| `SS-R-14` | m | `## 21` leaves a hole in Part A's own series, and "`## 20` is Part B's" is not a reason — Part B restarts at `## 1` | Part A takes **`## 20`**; `AC-30`'s check becomes `grep -c '^## 20'` → `2` |
| `SS-R-15` | m | Contributions `B.3` is not reusable as written (says `11` spec files where `12` is measured; mints ids that are superseded; cites `:112` where `:131` is measured) | Recorded so no later wave re-imports it; already corrected by `TL-R-22`, `SS-18`, `SS-24` |
| `IT-R-01` | B | `R-A-23` — the one security clause landing — has **no runnable row** once `AC-15` leaves with the reader (`grep hunter` inside `I3a`/`I3b` → `0`) | **`AC-46`** owned by `I3a`, with a prose control |
| `IT-R-02` | B | Rendered masking is not at-rest masking: `125` lines / `432` occurrences / `12` files carry a literal shaped secret while `redact()` would change them | `AC-46` asserts the **stored column** and a raw byte read of a fresh store |
| `IT-R-03` | B | `IT-C8` as written is unsatisfiable and bars the two increments it admits (`777`/`777`, two inert `chmod` calls) | **Re-worded by its owner**: it binds a *listener's* start gate, never the existing writer's writes |
| `IT-R-04` | B | `IT-C5`'s check (`grep -c hunter2` over the store → `0`) cannot pass at any commit | Split: the register half → `AC-46`; the store half → `AC-40` disclosure plus the `OD-4` reservation |
| `IT-R-05` | m | `AC-40` pinned live figures although `IT-N28` forbids it (`81` files, `31` attempts, `419` masked occurrences) | Two forms: a record row and a runnable row with a floor (§6.1) |
| `IT-R-06` | m | `SE-1` needs no re-issue this cycle: expiry `2027-03-06`, `git ls-files 'orchweb/*'` → `0`, `BLK-WEB-RENDER` open, no `Version` move | **Confirmed**; `I8` is not owed and leaves the eight |
| `IT-R-07` | B | What a later run owes before its first serving commit is enumerated nowhere | §2.2 row 4 and §3.1 carry it: the re-issue precedes that surface's first commit |
| `IT-R-08` | B | `IT-N20`'s carrier is gone; `R-A-(1[6-9]\|2[0-9])` occurs `0` times in the authority; SQLite `3.50.4` < `3.54.0`; `WITH RECURSIVE` call sites `0` | **`R-A-22` may be pinned without an implementation**, never as mitigation; **`AC-47`** discloses |
| `IT-R-09` | m | `CVE-2026-12890` is not wholly unresolvable: NVD `totalResults 0`, but a third-party advisory names it | Struck **without** asserting the identifier does not exist; the sighting recorded |
| `IT-R-10` | m | The consultation gap persists (KEV, GHSA, PSF refused) and the release row reads `WITHHELD` | Carried in every verdict; this admission does not convert the release row and claims no clean consultation |
| `IT-R-11` | m | The non-vacuous check is right and its alternative is vacuous in the wrong way (`grep -rc … orchweb/` exits `2`) | `AC-49`: the index form **and** the socket-importer check, with the transcript residue named in scope |
| `IT-R-12` | m | A plan-level admission must not read as a blob grant | `I2a`'s `C2`, `I3a`, `I3b` and `I7` each owe a verdict at their own blob |
| `TS-R-26` | B | `AC-28` cannot pass from `I1b`'s landing on: `T-1b` adds one case, so the suite measures `166` with `test_release_docs` at `21` | **Parametric**: base `165`, each landing records its own shape |
| `TS-R-27` | B | `AC-02`'s `sed -n '1p;3p' f1 f2` reads both files as one stream — the French mirror goes unmeasured | `sed -s`, or one invocation per file; expected `4` lines in file order |
| `TS-R-28` | B | `AC-02` compares bytes to a template `T-1a` does not depend on, and no row carries `docs/README.md`'s `^### ` count | Template frozen in §3.3; the count added to `I1b`'s steps |
| `TS-R-29` | B | `AC-05`'s `16` is not derivable: without the path in each marker the count is `11` | `parent + 6` with the templates naming the path **once** each (`N-2`) |
| `TS-R-30` | m | "line 8 today" is imprecise: line 8 is empty and the notice is inserted at 8 | Stated as insertion at line 9 with `### Added` moving 9 → 11 |
| `TS-R-31` | m | `AC-03`'s parenthetical is wrong twice: 6 instances, not 7; the French authority line is `:16`, not `:20` | Census restated as measured |
| `TS-R-32` | B | `AC-13` and `AC-21` still carry a deferred limb inside the row (`exit 2`, absent module) | Split `AC-13a`/`AC-13b` and `AC-21a`/`AC-21b` |
| `TS-R-33` | m | `AC-33b`'s both halves run today, so it belongs to the staged set; the Lead's "8 split" is 7 | Reclassified staged, with a planted red; the census corrected |
| `TS-R-34` | B | `AC-40` pins live state, which §1.1 forbids; three of five figures are stale | Two forms (record + runnable), literals refreshed with instant and base |
| `TS-R-35` | B | Two staged rows point at note content no owner is contracted to write, and `I1b` cross-references "§7.1's ten sections" (the plan's role table) | Both tables enter the note's contract; the reference becomes contributions **B.8** |
| `TS-R-36` | m | `AC-19` mixes a `cd tests` assertion and a live-store read; the root is `<cwd>/.acp-orchestrator` | Split: in-module under `cd tests`; artefact under `cd "$(mktemp -d)"` with a fixture |
| `TS-R-37` | a | `AC-23`'s probe names no working directory | `cd "$(mktemp -d)"` stated |
| `TS-R-38` | a | `AC-29`'s `chmod` and `AC-25`/`AC-26`'s refusals are state-changing and were **not** re-measured in a read-only session | Carried as recorded, re-measured at the landing SHA in an approved environment |
| `DOC-R-01` | B | `awk 'NR>7 && NF'` → `9: ### Added`: v7's "line 8" is a blank line | Corrected: notice at 9, `### Added` at 11 |
| `DOC-R-02` | B | The ten occurrence lines at HEAD are `52, 197, 215, 256, 266, 278, 532, 540, 705, 829`; v7's five anchors were `+26` stale | Anchored by content at `197/215/278/532/540` |
| `DOC-R-03` | B | `10` today; the `ac15120` bullet added `26` lines and **0** occurrences | `parent + 6`, the parent measured at `<I1b>^` |
| `DOC-R-04` | B | The five anchors' bullet contents: `197`/`215` cite the withdrawn source; `278`/`532`/`540` describe it in the present tense; the surface appears in none | Markers unchanged: `2` citation + `3` not-in-force |
| `DOC-R-05` | B | No rule forbade wording a deferred element as a refusal; §2.3 already mixed "deferred" and "refused" | **W-3 adopted**: the literal word `deferred`, the deciding act, its owner, never a `**Not in force:**` marker; a third marker form refused this run |
| `DOC-R-06` | B | `docs/tasks/acpgen-v2.3.0-closure.md` has one writer (`T-8 = I8`, deferred); the other carrier is immutable (`runs.request` written once, `state.py:201-203`) | `T-1b` becomes §2's writer; one appended row |
| `DOC-R-07` | B | `test_release_docs.py` closes §12.1/§12.2 field-wise, the `SE-\d` set, and the thirteen `## \d.` headings; **§2 is free** | §2 only; forbidden: any `SE-\d` mint, any new `## `, any edit inside §12.1/§12.2 |
| `DOC-R-08` | m | §2's preamble says "**none of these landings took one**", which a reservation row makes false | The same commit rewords the preamble and names the row's plan |
| `DOC-R-09` | m | `AC-06`'s commit-disjointness passes vacuously on an absent note, and its control value is `5` paths where only **2** commits touch `spec/` | Floor `≥ 1` commit examined; control `2` |
| `DOC-R-10` | m | `I7`'s note row would share a commit with `spec/` and redden `AC-06` | The note's `I7` row lands in its own commit touching no `spec/` path |
| `DOC-R-11` | a | The fourth subsection must register **all five** verbatim strings, or `DOC-35` is not closed | `N-1`, both marker forms, both banners — five strings, one owner |
| `DOC-R-12` | a | `ChangelogTests.setUp` slices `## [Unreleased]` → `### Added`, so the notice region has no reader; no test reads the two mirrors | The new case is that region's only reader: observe it **red first** |
| `ARC-R-01` | B | `ARC-08`'s ruling lived in a §3.1 cell of a revision the next run will read as superseded | **`AD-01`** — a numbered decision record with a lifetime, transcribed in the note (`AC-50`) |
| `ARC-R-02` | B | The read contract may not be pinned whole: `R-A-22` would pin the admission of `S1`/`S2` **before** `I3a`'s DDL and `I3b`'s stamp create them — a prediction one increment ahead of its falsification | **The split**: six clauses lawful, `R-A-22` held for the reader's blob; the producer half is an `I3a` check, not a pin |
| `ARC-R-03` | B | The route table would be a second unofficial authority: two predecessor documents already enumerate `6` and `18` route rows, including mutating ones this plan refuses | **`AD-02`**: proposed, bound to `I2b`; no artefact outside `spec/` may carry a route list; `AC-45` compares parsed `V10` with `ROUTES` |
| `ARC-R-04` | m | `AC-12` and `AC-16` are false greens today: a count over an absent operand prints `0` and exits `2` | `AC-48` states the rule; `AC-11`/`AC-12` use the index form; every count asserts its exit status |
| `ARC-R-05` | m | `AC-17`, `AC-10`, `AC-42` each named a second term belonging to a commit that will not exist | Frozen at the in-cycle term; the withheld term stated as withheld |
| `ARC-R-06` | m | `I3b` changes the refusal taxonomy of `achat`'s reader (branch 1 fires today, branch 2 after the stamp) and no suite pins it (`grep 'carries no identity'` in `tests/` → `0`) | `R-A-26` gains the identity-only sentence; `I3b`'s gate runs `test_achat_state` and asserts the refusal sentence |
| `ARC-R-07` | m | §0 row 19 and §3.1 read "if `OD-1` is refused it is never owed" | Reworded to dormant-not-discharged |
| `ARC-R-08` | a | "`absolute_modules` is blind to `ImportFrom`" is wrong as worded: `ImportFrom` is parsed (`:100-106`); the blindness is to knowledge gained through an imported symbol; and the `CHANGELOG` anchors are `52/171/189/230/240/252/506/514/679/803` at `95e5796` = the same ten `+26` | Label corrected; `I1b` anchors by content |

### 10.4 Disagreements reconciled

| Conflict | Resolution | Rule |
| --- | --- | --- |
| `team_lead` "keep `R-A-22` pinned, defer only its evidence (`TL8-R-05`)" vs `architect` "the read contract may not be pinned whole (`ARC-R-02`)" vs `spec_specialist` "seven ids, a hole is lawful (`SS-R-05`)" | **The architect's split stands.** `R-A-22` has no carrier inside the approved set, its only conformance row names a module that does not exist, and it would pin the admission of shapes created one increment later. The Lead's own rule ("an obligation a staged increment lands must have a row") is satisfied by withholding the clause, not by withholding its evidence | rule 1 (architect final); rule 5 |
| `spec_specialist` "`## 21`, and state the deliberate skip" vs `SS-R-14` "Part A `## 20`" | **Part A `## 20`.** Part A's series runs `## 1`…`## 19`; Part B restarts at `## 1` and its `## 20` is part-local; no test anchors on the literal | `SS-R-14`; the spec's own numbering |
| `itso` "`SE-1` is not re-issued" vs a reading in which the new block's rendering touches the surface | **Neither limb fires and the trigger does not fire.** No rendering surface lands, `BLK-WEB-RENDER` stays open, `I2a`/`I7` move no `Version` row, and the block is a terminal form. The obligation is dormant, and the first run that admits a surface owes it before its first commit | rule 2; `SS-R-08`, `IT-R-06` |
| `documentalist` `W-1` (notice "inserted as lines 9-10") vs `tester` `TS-R-30` ("inserted at 8") | **Line 9**, blank at 10, `### Added` at 11: line 8 is blank today, so inserting *at* 8 would leave the notice above a blank line and the heading at 10 | both measured the same bytes; the insertion point is the only reading consistent with both |
| `tester` "`16` is unfounded" vs `documentalist` "`16` = 10+1+5" | **Both right.** The documentalist's marker templates name the path once each, which is what makes `16` derivable; the row therefore reads `parent + 6` and the templates are frozen in `N-2` | `TS-R-29`, `DOC-R-03` |
| `tester` "`AC-33b` is staged" vs the Lead's "8 split" | **Staged.** Both halves run today (`blocked (BLK-WEB-RENDER)` cells, `test_design_checklist` `Ran 31, OK`), so the split count is **7** | `TS-R-33` |
| `product_designer` "withhold the gate for `I2a`" vs the delivery-first rule | **Withheld, and the cause removed rather than argued**: the seven clause texts are written out in §3.3 so the gate has bytes to compare. Nothing is softened and nothing is waived | rule 3; rule 7(a) |
| The Lead's eight prescribed follow-ups vs capacity | **Seven dispatched**; the `dba_dwh_specialist` charter (`TL8-R-14`) was folded into the plan as `I9` — its owner is named, its scope and cost are recorded, and it is consulted at `I9`'s own plan revision, because nothing in this cycle implements it | `AGENTS.md` "Planning" (targeted follow-up); rule 9 |
| The `team_lead`'s "record the four as `auto`" vs "keep `OD-1` open" | **Both**: each row carries a disposition **and** a column "Open for the next run" — a deferral is recorded as a disposition and the question survives | `SS-R-09`; rule 6 |

### 10.5 Primary-thread verification (independent of the consultations)

The primary thread re-measured, before writing the plan: `git rev-parse HEAD` → `ac15120`; the pin `2df8299c…`/3304 and `git diff --stat 95e5796..HEAD -- spec/` empty; `git status --porcelain` empty; the guard suite `Ran 165`, `OK`, `28/12/31/23/20/51`; the changelog census (`10` occurrences at `52/197/215/256/266/278/532/540/705/829`, `^## ` → `1`, `^### ` → `17`, markers → `0`); the notice's insertion point (`sed -n '7,9p'`); `sed -n '1,4p'` of both mirrors and their `wc -l` (`116`/`130`); the 6 claim lines (`EN :16, :41`; `FR :16, :27, :49, :54`); `git ls-tree spec/ | wc -l` → `12`; the dead citations → `4`; `docs/README.md` `^### ` → `3`; the design registry `5`/`7` and `COMPONENT_NAMES` → **16**; the live store (`runs 8`, `steps 48`, `attempts 31`, `agents 16`, `tokens/sandboxes/run_env 0`), `81` transcript files, `432` occurrences in `12` files, modes `777`/`777`, `orchweb/` → `0`; `sed -n '330,340p' orchestration/__main__.py` and the header string's length (**80**); `ascii_only` at `acpgen/presentation.py:87`; `### 3.3` of `docs/design/interaction-guidelines.md`; the six stale strings of `I1c`; the closure note's five-column carrier table and its preamble; `tests/test_release_docs.py:276-292`, `:96-125`, `:165-167`; `S1` items `24`; `### 11.` headings `4`; `grep -c '^## 20'`-free tests.

One claim was refuted against a consultant: the `product_designer`'s ASCII precedent (`acpgen/presentation.py:158`) — the helper is at `:87` and is applied at `:118`/`:182`; the substance (a house precedent exists) holds. One claim was refuted against another: the `architect`'s "`ImportFrom` is blind" label is corrected by its own measurement, and the plan uses the corrected wording.

### 10.6 Handed to the operator

The revised plan is `docs/plans/orchestrator-gui-reentry-plan.md` revision **v8**. It poses **no** new operator decision; it records the four of v7 with a disposition and an "open for the next run" column, and asks the operator for an **approval**, not an arbitration. Three gate re-issues are owed before that approval can be treated as final (`product_designer` on §3.3's texts for `I2a`/`I3a`/`I3b`; `documentalist` on `I1a`/`I1b` and the reservation row; `tester` on §6.1 as re-cut), and implementation authorisation is **not** granted by the plan.

**A concurrent run was writing in this worktree when the step committed.** `git status --porcelain` listed `spec/orchestrator_gui.md` (27 lines) and `spec/orchestrator_gui.fr.md` (17) as modified — an `I1a`-shaped banner plus content this plan does not specify. This step did not stage them, did not read them as evidence, and measured nothing against them; `spec/acpgen_and_monitor.spec` was untouched, so the pin and the verdict stand. The plan records it in §8.1 as a landing hazard for `I1a`'s owner.

Files this step wrote: `docs/plans/orchestrator-gui-reentry-plan.md`, this record, and one `CHANGELOG.md` bullet. Nothing else.
