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
