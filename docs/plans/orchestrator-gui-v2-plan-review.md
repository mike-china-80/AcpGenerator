# Reviewed plan — orchestrator GUI web console, component v2.1 (plan-review step, run `30ab5bcbe71e`)

| Key | Value |
| --- | --- |
| Status | **Reviewed plan**, plan-review step, phase **`dev`**, prepared **read-only**. This record **supersedes** [`orchestrator-gui-v2-plan.md`](orchestrator-gui-v2-plan.md) wherever the two differ; the draft stays readable as the proposal it was. The console owns approval and every step transition. |
| Request | [`spec/orchestrator_gui.spec`](../spec/orchestrator_gui.spec) — 268 lines, `sha256` `28ab347f08f3adaa43cb6a65160d7e3a4ee486e1db0d1543001b5e2b76bbae08`, `Component version v2.0`, 49 requirement items and 49 `*Check:*` lines, status *Draft, not in force*. `OD-9` moves the row to **v2.1** at `T1`. |
| Base | `git rev-parse HEAD` → `32c2258`; `git status --porcelain` → **0** paths. Branch `task/orchestrator-gui`. |
| Authority blob | `spec/acpgen_and_monitor.spec`, `sha256` `cd3ce4c48b6ac8baffbb5cbb96505ede8a63d7dfc55fbdba47aa8f4916e941e8`, **3745** lines, pinned by `tests/test_spec_blob_pin.py` (`PINNED_COMMIT` `7e9d2a2`). Cited by part and heading only. |
| Review | Ten consultations in two waves plus a closing pass: wave R1 `team_lead`, `spec_specialist`, `itso`, `tester`, `documentalist`; wave R2 `dba_dwh_specialist`, `architect`, `product_designer`, `analyst`, `developer`; closing `team_lead` (second pass) and `operator_delegate` (`OD-9`…`OD-15`). No role was unavailable. |
| Guards measured this step | the eleven guard modules (`test_spec_blob_pin test_web_ownership test_static_scans test_spec_truthup test_design_checklist test_spec_authority test_orchestration_component_version test_release_docs test_suite_size test_design_asbuilt test_runner_parity`) → **Ran 231 tests, OK** (35.7 s, `.venv/Scripts/python.exe -B`, from `tests/`). **231 is the governing count**; the contributions record's `174` is the same run over the seven-module subset it names and is mislabelled there. |
| Mode | read-only. No byte under `spec/`, `orchestration/`, `acpgen/`, `achat/`, `tests/`, `agents/`, `docs/design/`, `CHANGELOG.md` or `pyproject.toml` was written by this step. File written: this record. No stash operation, no store write, no Oracle connection, no external request carrying project data. |
| Language | committed content English (`AGENTS.md`, "Language"); the operator-facing block (§10) is French. |

---

## 1. What the review changed

Every row names the finding that forced it. A finding is "closed" only where the revised text carries it.

| # | Draft said | Revised says | Finding |
| --- | --- | --- | --- |
| 1 | `T1` mints `R-OG-14.1`–`14.5` and "the next free ids elsewhere" | **one allocation table** (§4.1), 18 mints, one clause per id, the mount clause at `4.10`, the verbs rule at `5.10` | `OG2-SS-02`, `OG2-RV-SS-01`, `OG2-RV-TL-01`, `OG2-RV2-DBA-04` |
| 2 | `R-OG-14.x` minted under a `## 14. Tests` heading | new **`## 14. Served store access and the host-side write service (R-OG-14)`** inserted before Tests; Tests → `15`, References → `16`; mirrors re-bannered | `OG2-RV-SS-02`, `OG2-RV2-AR-01` |
| 3 | store gate `OK` / `DEGRADED` / `REFUSED` (`D-05`) | **`ENFORCED` / `DEGRADED` / `UNMEASURED`**, the vocabulary delivered in `achat/monitoring/state.py:50-52`; fail closed; the one opt-in promotes `DEGRADED` only | `OG2-RV-TL-02`, `OG2-RV-SS-05`, `OG2-RV2-DBA-01`, `OD-12` |
| 4 | §5.1 tally `33 / 2 / 1 / 3 / 10`, "the 49-row matrix lives in the record" | the tester's **partition** `32 / 4 / 1 / 3 / 9 = 49` (§6.1) and a real per-id table; `12.5` gains the row it never had | `OG2-RV-TS-01`, `-TS-02`, `OG2-RV-TL-03`, `-04` |
| 5 | "17-row refusal matrix", three rows numbered | **`R1`…`R17`** numbered identically here and in the matrix, with the absent-`Host`/`Origin` refusal the ITSO requires | `OG2-RV-TS-03`, `OG2-ITSO-03` |
| 6 | `T2` named six loci | **ten loci** (§4.2), including Part A §10 item 2, Part B §2, Part B §19 and one new version-trail entry | `OG2-ITSO-05`, `OG2-RV-TL-08`, `OG2-RV-SS-03` |
| 7 | "the spec gate passes once, at `T2b`" | one gate row **per spec write**, at `T1`'s blob and at `T2a`'s, recorded at `T2b`; a later `T1` correction re-opens it; `T3` adds a third pass | `OG2-RV-SS-07`, `OG2-RV-TL-01` |
| 8 | "no increment may write under `spec/`" and no end-of-run authority write in scope | **`T3`** added after `W9`: the `AGENTS.md` end-of-run authority documentation | `OG2-RV-DOC-02`, `OG2-RV-SS-07` |
| 9 | `RS-08`: the sweep was "withdrawn" | **set aside in `stash@{0}` `a13c4ac`** — 77 paths, 393 insertions / 393 deletions, 10 renames, 62 documentation carriers; the reopen test names `git stash list` | `OG2-RV-DOC-01`, lead correction 7 |
| 10 | `R-OG-12.3` keeps Replace / Save / Remove | **replaced in full**: authentication state and the constant masked form only; the host command as inert text; the action count is **four** | `OG2-PD-17`/`-18`, `OG2-RV2-AR-02`, `OG2-RV2-PD-07`, lead correction 1, `OD-10` |
| 11 | pin constants move into `orchestration/delivery.py` (`D-11`) | leaf module **`orchestration/pins.py`** (`hashlib`, `pathlib`), `delivery.py` re-exports `AUTHORITY_SPEC_PATH`, the pin test imports the constants | `OG2-RV-ITSO-07`, `OG2-RV2-DEV-03`, `OD-11` |
| 12 | Part A §4 gains "the new modules", ambiguous about the `Dockerfile` | **eight `.py` modules named** (23 files in the closed list), assets by one sentence, a **module-manifest test**; no `Dockerfile` entry; the container's deferred admission is §22 prose | `OG2-RV2-DEV-01`, `/02`, `OG2-RV-SS-04`, lead correction 2, `OD-14` |
| 13 | `W1` as one increment; `W3 ∥ W4 ∥ W5` and `W7 ∥ W8 ∥ W9` | `W1` splits into **`W1a` (offline core)** and **`W1b` (shell)**; corrected graph with **two-way** concurrency (§5) | `OG2-RV2-DEV-05`, analyst `Q3`, lead ruling on increment shape |
| 14 | design registration as a "new `docs/design/` page" / "as-built pair" | **extension of `docs/design/as-built/gui-root.md`**, same commit as the page, six `surface:` markers unchanged, `AS_BUILT_PAGES` untouched | `OG2-RV-DOC-06`, `OG2-RV2-PD-04`, §3.3 (lead correction 6 overturned on measurement) |
| 15 | CSP "stated in the authority at `T2`" while `T2` did not carry it | the delivered literal is pinned in §22 and **cited** by `R-OG-8.5`, byte-compared on every response | `OG2-RV-ITSO-02`, `OG2-RV2-PD-05`, `D-12` |
| 16 | no clause carried the response headers or `Host`/`Origin` on a GET | **`R-OG-8.5` amended**: the header set, `Host` **and** `Origin` on every request, generic body, no `Access-Control-*` | `OG2-RV-ITSO-02`, `OG2-ITSO-03` |
| 17 | `R-OG-5.7` rotation, `R-OG-14.4` reader, `8.3` masker named in prose only | each carries the delivered guarantee: `running_attempt_ids()` + `409`, journal mode `delete` or refuse, no recovery, cursor materialisation, one masker | `OG2-RV2-DBA-02`, `-DBA-03`, `OG2-RV-ITSO-06` |
| 18 | `§9`: "aucune acceptation de sécurité n'est demandée" | the sentence is deleted; the interpreter and the degraded-store opt-in are returned to the operator (§10) | `OG2-RV-ITSO-03`, lead correction 8 |
| 19 | OD report with no marker line and no register reconciliation | preamble, the marker line **`Determine before next run`**, a provenance token per answer, and the measured fact that run `30ab5bcbe71e` has **0** question rows | `OG2-RV-DOC-03`, `OG2-RV2-AN-02` |
| 20 | PD "no impact" claim "the MCP mirror (no route of its own)" | four `/api/mcp/*` GET routes, no page of their own, inside the single route enumeration | `OG2-RV2-PD-06`, `OG2-SS-09`, `OD-13` |

Two claims of the draft survive untouched and the review confirms them: the **three specification acts before any code** (now four steps with `T3`) and the **read/write split** (a new read-only opener for reads; one host-side service as the only writable opener).

---

## 2. Verdicts and gates of record

No gate is green. Each row names the verdict, the subject it binds and the event that closes it. `WITHHELD` binds the authority **blob** and therefore gates **landing, not approval** — that reading is the ITSO's own and the lead adopts it, with the landing set written out.

| Gate | Verdict, and on what | What closes it |
| --- | --- | --- |
| **spec** (`spec_specialist`) | *accept with conditions* on the plan; the component text is plannable once `T1` carries one allocation table, the new `## 14` section, the mirror banners and v2.1 | `T1` + `T2b`, gate re-issued at each new blob |
| **ITSO** | *accept with conditions* on approval; **`WITHHELD` at `cd3ce4c4…`/3745**, which gates the landing set — the `T1`/`T2` merges, every `W` merge and any release | the amendment at the new blob, the ITSO verdict re-issued there, and `RS-09`'s lift before the first landing |
| **design** (`product_designer`) | *accept with conditions*: `12.3` replaced in full, the eight-path interface, the CSP literal, the same-commit registration; no rendered-pixel or conformance claim made anywhere | `T1`'s clause set, `D-12`'s literal, `W10`'s registration |
| **verification** (`tester`) | *accept with conditions* on approval, `reject` for landing until the matrix is re-cut: the tally was not a partition, `12.5` had no row, and the refusal set was unnumbered | §6.1's partition, §6.2's numbered matrix, the re-cut at the `T1` blob |
| **documentation** (`documentalist`) | *accept with conditions*; no documentation file is approved in a worktree where the sweep is still reachable, and `T3` was missing from the scope | `RS-08`'s named stash, this record's §1/§4/§10, `W10`'s enumerated note revision, `T3` |
| **data** (`dba_dwh_specialist`) | *accept with conditions*: `4.7`'s three verdicts, `14.4`'s three guarantees, `5.7`'s `running_attempt_ids()`; **no migration owed**, no DWH coupling (0 files) | `W1a`'s gate and reader, `W6`'s rotation |
| **architecture** (`architect`) | *accept with conditions*: the allocation table accepted clause for clause once `4.3` carries its pointer to `14.5` and `8.1` names the four surviving actions | `T1` |
| **lead** (`team_lead`) | *accept with conditions*, final pass: **yes**, the plan goes to the console once §1's twenty rows are folded in — which is this record | the console's approval act |
| **operator_delegate** | answered `OD-9`…`OD-15`, all seven on the recommended option, none returned to the console | §10 |

---

## 3. Conflicts reconciled

| # | Conflict | Seats | Resolution | Determining rule |
| --- | --- | --- | --- | --- |
| 3.1 | `R-OG-4.9` minted twice | analyst vs spec_specialist (and the architect's mapping) | `4.9` = module list + enumerated allowlist + signal set; the mount clause becomes **`4.10`**, which **cites** `4.3` instead of restating the no-secret rule | one clause per id (`OG2-SS-02`); rule 4 for the most recent text |
| 3.2 | `R-OG-2.1` / `2.2` minted into §2 | analyst | §2 *Scope* carries no requirement items (they exist only in §§4–12). Verbs-resolve → **`5.10`**; the acceptance-partition rule is **not a spec clause at all** — it becomes plan rule **`P-OG2-01`**, because §5 must stay about HTTP monitoring and the renumbered `§15` is Tests | `OG2-RV-SS-01`; lead corrections 1(b) and 3 |
| 3.3 | registration: extend `gui-root.md` (PD) vs a ninth page (lead) | product_designer vs team_lead | **Extend `gui-root.md`.** Measured: `tests/test_design_checklist.py:1117` requires every as-built page outside `SURFACE_PAGES ∪ {index.md, transcript-renderer.md}` to answer for a declared surface, and a seventh `surface:` marker is forbidden — so a ninth page cannot exist without a seventh surface. The page's header states it records **two** loopback surfaces and keeps its single `Derived from:` | measurement, `test_design_asbuilt`, `test_design_checklist`, `D-13`, `RS-04` |
| 3.4 | `Dockerfile` in Part A §4 | architect (name it) vs spec_specialist + developer (do not) | **Do not name it.** §4 is a closed list of files the tree holds and calls any deviation "a defect"; the image is out of this cycle. The deferred admission is §22 prose with `RS-01`'s reopen condition | Part A §4's own sentence; `OD-6`, `OD-14` |
| 3.5 | the five-action count | architect (five, key change included) vs lead (four) | **Four** — run control, transcript rotation, flow launch, Ollama control. `OD-10` replaces `12.3` in full, so no served control receives a key and the service carries no key action; the host command is inert text | `OD-10` (endorsed, PD + ITSO), rule 2 |
| 3.6 | launch needs a console-minted token (architect, ITSO) but the browser may carry no secret (PD) | architect + itso vs product_designer | The token is **minted by the console, held by the host service, spent once per mutation inside the audit transaction, never rendered**; the operator's gesture is the confirmation on loopback | rule 1 (architect) + rule 2 (ITSO) + `OG2-PD-11`; `OD-15` |
| 3.7 | `12.4`–`12.6`: out of cycle (§3.2) or "rendered from seeded state" (`RS-05`) | tester **vs** the draft itself | Out of cycle: `12.4`–`12.6` carry neither a `W` nor an `R`, so `RS-05` is rewritten to say "refused this cycle, with the no-egress rule binding any landing that implements them" | `agents/tester.md` §3 (measured counts, no unbacked claim) |
| 3.8 | guard count `174` vs `231` | the record's own §1 vs the plan's §2 | **231** governs; `174` is the same run over seven modules and the record mislabelled it | rule 10 (never claim a count whose scope you did not measure) |
| 3.9 | `OD-5`'s answer contradicted `OG2-AR-01` | delegate vs architect | `D-15` corrects the substance, and the row reads **`auto (architect ruling, OG2-AR-01)`**, not `auto (recommended, architect)` | rule 6 transfers the choice, not the authority to amend a ruling |
| 3.10 | the same id `OD-6` already answered, with the opposite content, in `docs/plans/orchestrator-gui-remediation-plan.md` | itsо vs the draft | The earlier answer stands: the interpreter must move **out of range**; the draft's `OD-6` re-use is void and the deferral is renumbered into `RS-01`/`RS-09` | `R-A-36`'s three lift acts; `OG2-SS-02` |
| 3.11 | the sweep "withdrawn" vs "set aside" | documentalist + tester vs `RS-08` | Set aside in `stash@{0}`; `RS-08` carries the measured figures, the annotation and `git stash list` as a reopen trigger | measurement (`a13c4ac`, 77 paths, 393/393, 10 renames) |
| 3.12 | tester's "10 checks need rewriting" | tester's own correction | **Six** (`4.2`, `4.3`, `6.3`, `6.5`, `8.5`, `10.5`) plus `12.3` strengthened; `5.5`, `10.3`, `10.6` are struck, not rewritten; `6.4`'s verb exists | `agents/tester.md` §3 |

---

## 4. The specification acts

No increment may write under `spec/`. Each act lands as its own commit(s) on `task/orchestrator-gui`, and the spec gate (rule 11) is re-run and recorded **at each new blob**.

### 4.1 `T1` — the component text, one commit, `spec/orchestrator_gui.spec` → v2.1

Owner: `spec_specialist` (content by `developer`, redaction by `itso`). Of the 49 items, 4 are struck (`5.5`, `5.6`, `7.3`, `10.3`), 1 is replaced in full (`12.3`), 45 survive, and 18 are minted → **63 items and 63 `*Check:*` lines**.

| id | clause (one line) | origin |
| --- | --- | --- |
| `4.7` | store gate: `ENFORCED` / `DEGRADED` / `UNMEASURED`, `stat` alone, presence ordered before the verdict, fail closed, one `WARNING`, the single opt-in promoting `DEGRADED` only | `OG2-DBA-04`, `OD-4`, `OD-12` |
| `4.8` | the container binds the literal `0.0.0.0`; the only publication is `127.0.0.1:PORT:PORT`; no address from the environment; two limbs | `OG2-Analyst-05`, `OG2-AR-01`, `OG2-SS-04` |
| `4.9` | normative module list; network-import allowlist as an enumerated three-path set; signal set `{orchestration/control.py}` | `OG2-AR-08`, `OG2-RV-SS-04` |
| `4.10` | no writable mount; exactly two read-only mounts (console state by `4.3`, the capability token by `14.5`); no secret in a request — **cites** `4.3` | `OG2-RV2-AN-01` |
| `5.9` | no served route mints, extends, lists or consumes a token | `OG2-ITSO-02`, `OG2-SS-05`, `D-04` |
| `5.10` | every cited verb resolves in the console parser, `achat.cli` or `mcp.TOOLS`; one declared slug table | `OG2-Analyst-09` |
| `7.5` | the profile view is GET-only; no route writes under `agents/` or `spec/` | `OG2-Analyst-08`, `D-07` |
| `8.6` | exactly one `AF_UNIX` socket at the single declared host path, never TCP; the three-path allowlist; `503` when the socket is absent | `OG2-Analyst-02`, `OG2-AR-01` |
| `8.7` | no key character is rendered or returned; the constant masked form only | `OG2-ITSO-01`, `D-03` |
| `10.7` | a hub read writes one masked stderr line and no store row | `OG2-Analyst-04` |
| `11.3` | launch = the console verb as a detached child, `stdin=DEVNULL`, `minimal_env()`, id from the first stdout line; only an existing `.spec`/`.md` inside `spec/`; phase recorded; the operator's gesture is the confirmation | `OG2-Analyst-06`, `OG2-AR-06`, `OG2-RV2-PD-07` |
| `11.4` | a UI-launched run passes `--no-deliver` unless delivery is named in the same confirmation | `OG2-AR-07`, `D-10` |
| `13.5` | the Ollama card renders state obtained from the service; the container opens no connection to `11434` | `OG2-Analyst-10` |
| `14.1` | one host-side write service carrying the **four** write actions; the container writes nothing | `OG2-SS-03`, lead correction 1, `OD-10` |
| `14.2` | a mutation spends one console-minted single-use token, held by the service, inside the audit transaction, never rendered | `OG2-ITSO-04`, `OD-15` |
| `14.3` | single-writer discipline: one `Store` per mutation in `try/finally`, `worker_lock(run_id)`, `WorkflowError` → `409`, no `signal`/`os.kill`/`control.*`, `503` when absent, no run created by the service | `OG2-AR-03`, `OG2-DBA-02`, `D-09` |
| `14.4` | read-only opener: the eight names + `transcript_path`, `mode=ro`, `query_only`, `busy_timeout` 250 ms, no create/lock/recovery, `journal_mode=delete` or refuse, a hot journal as the same generic `503`, cursors materialised, no row cache across a request | `OG2-AR-04`, `OG2-DBA-01`, `/06`, `/07`, `/09` |
| `14.5` | capability-token custody: per start, `0600`, read-only mount, single-purpose, `hmac.compare_digest`, rotated, never rendered | `OG2-AR-05` |

Replaced in full: **`12.3`** (authentication state and the constant masked form; no control receives, submits, replaces or removes a key; the host command as inert text). Struck and recorded in a **`Withdrawn at v2.1`** table — rendered as table rows, never as `- R-OG-x.y` items, or the item count stops being falsifiable: `5.5` → `5.9` + `14.1`; `5.6` → `14.1`/`14.2`; `7.3` → `7.5`; `10.3` → refused, no destination (`R-A-23`'s `answered` limb stays unenforced).

Amended in place without changing the count: `4.2` (three limbs; the `ORCHESTRATOR_GUI_BIND` check **struck**), `4.3` (read-only mount + the pointer to `14.5`), `5.7` (rotation through `orchestration.transcripts.rotate_transcripts` with `running_attempt_ids()` in the request; `409` while any run is unpaused), `5.8` (the four `/api/mcp/*` GET mirrors through a public `mcp.read_tool`; `404` outside them; `405` on a non-GET), `6.1` ("at most one, and none when the register holds no endorsed option"), `6.2` (`10.3` citation removed), `7.4` (pin banner), `8.1` (the four surviving actions), `8.3` (one masker, cites `R-A-03`), `8.5` (the header set, `Host` **and** `Origin` on every request, generic refusal body, no `Access-Control-*`), `9.1`/`9.2`, `10.5`/`10.6`, `12.7`, `13.1` (Stop behind a token).

**`T1` acceptance check** (executable, from the repository root):

```
f=spec/orchestrator_gui.spec
grep -cE '^- R-OG-[0-9]+\.[0-9]+ ' $f        # 63
grep -c '\*Check:\*' $f                       # 63
grep -oE '^- R-OG-[0-9]+\.[0-9]+' $f | sort | uniq -d   # empty
grep -c '^- R-OG-\(5\.5\|5\.6\|7\.3\|10\.3\) ' $f       # 0
grep -c 'Part A §20 V1' $f                    # 0
grep -c '^## 14\. Served store access' $f     # 1
grep -c '^## 15\. Tests' $f                   # 1
grep -c '^## 16\. References' $f              # 1
```

plus: every item's section number resolves to a `## n.` heading; the defined-id set ⊇ the cited-id set; every item carries exactly one RFC 2119 keyword with its first `*Check:*` before the next item; `Component version` reads `v2.1` and no `Version` row appears; both mirrors carry the mandated banner naming the `.spec` and no present-tense "withdrawn at `bf2a923`" claim; `test_web_ownership` green.

### 4.2 `T2` — the authority amendment, two commits `T2a` text → `T2b` re-pin

Owner: `spec_specialist` alone. **Ten loci**, each of which must change or be explicitly annotated:

1. Part A §2 *Out of scope* — narrow the web-interface bullet; add one in-scope bullet pointing at the new §22. The L5 "no sockets, no network listener" sentence is **left intact** for the desktop GUI.
2. Part A §4's normative file list — the **eight** `.py` modules this cycle creates (`orchestration/bridge.py`, `orchestration/pins.py`, `orchestration/web/{__init__,gate,reader,server,client,views_json}.py` → 23 files) and one sentence for the three assets. No `Dockerfile`.
3. The version-history v1.4 paragraph — annotated, never rewritten.
4. One **new** version-trail entry naming this amendment, its gate and the ITSO verdict.
5. Part A §10 item 2 — the service token admitted as a fourth accepted gesture for the four actions.
6. New **Part A §22** — ids from `R-A-42`: the web surface admitted and singular; two listeners two rules; token custody stays with the console; no secret in the container; no route writes under `spec/`; no kill path added; the second socket module named and last; redaction is `R-A-03`, never a second invariant; **the delivered CSP literal**; the header set; the container's deferred admission with `RS-01`'s reopen condition; citation-not-copy.
7. Part B §2 *Out of scope (acp1)* — the console surface admitted by pointer.
8. Part B §19 — the deferred GenDatavault GUI is not this surface.
9. Part B §20.2 — `V7`, `V9`–`V12`, `V15` narrowed to `acpgen gui`, never relaxed; `V11` named so §22's CSP is not read as a second, contradictory header set.
10. `DECLARED_HEADINGS` gains the §22 locator in the same blob; `tests/test_spec_blob_pin.py` re-pinned at `T2b`; `tests/test_static_scans.py` becomes the enumerated subset form (green at `T2b`, equality from `W1b`); new `tests/test_orchestration_module_manifest.py` with a `PENDING` set the landings shrink to empty.

`MUST NOT` change: §2's other out-of-scope bullets, §16/§19/§9.4/§10 mechanism text, `R-A-07`/`R-A-33` pointers, Part B §20.1 `V1`–`V6`, the `Version` row, `AUTHORITY_SPEC_PATH`.

**`T2` acceptance check:** `git show T2a --stat -- spec/` names one file; each of the ten loci differs; `PINNED_COMMIT` names `T2a` and the re-pin pair matches the measured blob; `DECLARED_HEADINGS` gains exactly one locator; `test_spec_blob_pin`, `test_spec_truthup`, `test_spec_authority`, `test_static_scans`, `test_web_ownership` green at `T2b`; the §22 CSP literal byte-equals the served header in `W1b`'s test.

### 4.3 `T3` — the end-of-run authority documentation, after `W9`

Owner: `spec_specialist` writes, content supplied by `documentalist`. `AGENTS.md` "End-of-run authority documentation" obliges it and the draft forbade it. Two commits in the pin shape (text, then re-pin). Content: the console surface's status in the authority's own voice; the host-service pointer with the ITSO ruling as its precondition; the Part C pointer; this cycle's pin/verdict discipline. **Check:** the re-pin moves `tests/test_spec_blob_pin.py` after `W9`; the spec gate and the ITSO verdict are re-issued at that blob; `test_spec_truthup` green.

---

## 5. The eleven increments

`P` = `cd tests && ../.venv/Scripts/python.exe -B -m unittest`. Every store probe uses a seeded temporary root, never `.acp-orchestrator/`. Preview artefacts land under `build/previews/og2-wN/` and their **seeds** are tracked (`build/` is gitignored).

| # | User outcome | Covers | Owner (lane) | Depends | Acceptance check | Preview · steps → expected |
| --- | --- | --- | --- | --- | --- | --- |
| **`W1a`** | The gate refuses to start on an unmeasurable or degraded store, and a read-only opener answers what the console answers — with no socket anywhere | `4.7`, `4.9`, `5.10`, `14.4` | `developer` (A) | `T2b` | the gate's three verdicts on six fixtures; no listener bound on refusal; `grep -c 'Store(' orchestration/web` → 0; the reader answers `PRAGMA query_only` → 1 and exposes its eight names; store `sha256` and `total_changes` unchanged after a full read; the manifest test green | `python -m orchestration.web.reader --root <seeded>` → the run list, equal to `achat runs list` on the same root |
| **`W1b`** | A page opens on loopback and shows the runs; every response carries the header set; the store cannot be written by any request | `4.2`, `4.8` (limb 1), `4.10` (request limb), `4.5` (in-process limb), `8.4`, `8.5`, `9.1`, `9.2` | `developer` (A) | `W1a` | `Host`/`Origin` absent, foreign or rebinding → `403` with the generic body before routing; the CSP literal and the five headers byte-exact on `200`/`403`/`404`/`405`; no `Access-Control-*`; `Allow: HEAD, GET` on a `POST`; `https?://` count 0 | `python -m orchestration web --port 0` on a seeded root → `curl /` returns the run list; `curl -XPOST /api/anything` → `405` with `Allow: HEAD, GET` |
| **`W2`** | A run's status, phase, step history and transcript read as the console prints them, and a planted secret appears nowhere — `raw` included | `5.1`–`5.4`, `5.8`, `8.3` | `developer` (A) | `W1b` | row sets equal `views.runs_text`/`status_lines`/`history_text`; a sentinel planted **through the writer** absent from `/transcript`, `?raw=1`, `?last=1`, all three carrying `***REDACTED***`; the four `/api/mcp/*` names served through the public `read_tool`, any other → `404`, any non-GET → `405`; `mcp.read_tool` public, no route names a `_`-prefixed function | seeded sentinel → both views clean; `GET /api/mcp/orchestration_sandbox_create` → `404` |
| **`W3`** | Every open OD and clarification question is on the page, numbered, with at most one endorsed option, and cannot be answered there | `6.1`–`6.5` | `developer` (A) | `W2` | exactly one literal ` (recommended)` in the served HTML; DOM text after unescape equals the `questions` block; no answer control, no `/api/hub` on any page or asset; the OD report rows equal the register projection; the phase equals the console's status line verbatim; the two assets are `text/css` / same-origin, no inline style, no `on*` handler, no `eval` | seeded OD → panel `Q1/1` and one marker; an unendorsed fixture → zero markers |
| **`W4`** | The eleven profiles and their gatekeeping dimension are readable, and the pin banner tells the truth | `7.1`, `7.2`, `7.4`, `7.5` | `developer` (B) | `W2` | id set equals `agents/*.md` (**11**); `operator_delegate` renders `none — operator proxy`; body equals the file bytes; a perturbed **copy** of the authority renders `pin: moved (re-pin required)`; no POST under `/api/profiles`; `git status --porcelain -- agents/ spec/` empty after a page walk | 11 rows, one without a dimension; perturb the copy, reload |
| **`W5`** | A machine consumer reads status, questions and jobs over REST, and the reads write nothing | `5.9`, `10.1`, `10.2`, `10.4`, `10.5`, `10.6`, `10.7` | `developer` (A) | `W3` | counts equal the console verbs; one masked stderr line per call and the `audit` row count unchanged; every hub route is GET; `POST /api/hub/tokens` and `POST /api/tokens` → `404`; no GET body matches `[0-9a-f]{64}` | `curl` the three reads → equal `list`/`questions`/`show` output |
| **`W6`** | Write actions exist and are visibly governed: without the service nothing changes and the page says so; with it, one rotation happens exactly once | `14.1`, `14.2`, `14.3`, `8.1`, `8.6`, `5.7`, `4.3` (opener limb), `9.1` | `developer` (C) | `W1b`, `W2` | the bridge is the only writable opener, one `Store` per mutation in `try/finally`, `worker_lock(run_id)` on every mutation, no `signal`/`os.kill`/`control.*`; the audit row, the mutation and the token spend commit together or not at all; the service absent → every mutating route `503` with one sanitized `Error: ` line and the store byte-identical; rotation refuses with `409` while a run is unpaused and a dry run writes nothing; the capability token `0600`, mounted read-only, `hmac.compare_digest`, never rendered | `og2-w6`: mint, rotate dry-run (no byte moves), rotate live, then stop the service → `503` |
| **`W7`** | The operator launches a flow on a `spec/` file from the page, after a confirmation, and exactly one run appears | `11.1`, `11.2`, `11.3`, `11.4` | `developer` (C) | `W6` | child argv `[python, -m, orchestration, start, <abs path>, --phase, dev|prod, --no-deliver]`, `stdin=DEVNULL`, `env=minimal_env()`, run id read from the first stdout line; two clicks → `runs` +1 not +2; a path outside `spec/` → one `Error: ` line, no run; the token is spent server-side and never rendered; `test_orchestration_no_stdin` green | temp workspace → launch `spec/orchestrator_gui.md`, then `achat status <id>` → phase `dev` |
| **`W8`** | Seven provider cards render state, with the key area limited to the constant masked form and no key control | `12.1`, `12.2`, `12.3`, `12.7`, `8.7` | `developer` (A) | `W6` | seven cards, fixed order, Codex carries no key field; a stored key renders `***REDACTED***` and appears in no response, log line, audit row, store byte or `raw` transcript, nor any suffix of length ≥ 4; no served page carries `type="password"` or a control matching `/replace|save|remove/i` in the key region; `12.7` renders its text marked *host prerequisite, not carried* | seeded key ending `fedc` → grep every response and the store for the tail → absent |
| **`W9`** | The Ollama card shows state and models from the service, and a text-only model cannot be chosen for a run | `13.1` (state half), `13.2`, `13.3`, `13.4`, `13.5` | `developer` (B) | `W8` | the model list is identical before and after a Stop (Stop is a dry run against seeded state this cycle); every mutating action needs the confirmation region and the token; no `11434` in the container roots; `127.0.0.1:11434` remains the host's own endpoint | seeded state → Stop keeps the models listed |
| **`W10`** | The cycle's record exists and reads true | docs | `documentalist` (+ `product_designer` for the registration) | `W1a`…`W9` | the task note revised section by section (§1 both limbs, §5, §6, §9, §10, §11, §12) with measured before/after pairs and other roles' measurements attributed as input; the OD report folded in; the CHANGELOG entry under `## [Unreleased]` below the pinned banner, removing none of the five marker lines; `docs/orchestration.md:168`'s merged heading repaired; the `gui-root.md` extension in the same commit as the page; `test_design_asbuilt`, `test_design_checklist`, `test_release_docs`, `test_spec_blob_pin` green | one commit per increment; the note's commands run as printed |

**Dependency graph** (two-way concurrency, corrected): `T1 → T2a → T2b → W1a → W1b → W2`; `W2 → {W3, W4, W6}`; `W3 → W5`; `W6 → {W7, W8}`; `W8 → W9`; `{W1a…W9} → W10`; `W9 → T3`. Layers: `L3 {W3 ∥ W4}` → `L4 {W5 ∥ W6}` → `L5 {W7 ∥ W8}` → `L6 W9` → `L7 W10` → `L8 T3`. Lanes: A `{W1a, W1b, W3, W5, W8}`, B `{W2, W4, W9}`, C `{W6, W7}`, D the tests. **The first page is after `W1b`, not after `W3`**, and `W7` (the operator's headline capability) sits in `L5` beside `W8`, not behind it.

`W5` and `W4` are foldable into `W2`/`W3` if capacity demands (same reader, same store, no consumer for the hub projection this cycle beyond the REST reads); folding changes no id and no `Covers` cell.

**File ownership** (disjoint): A `orchestration/web/{__init__,server,gate,views_json}.py`, `web/assets/`; B `orchestration/web/reader.py`; C `orchestration/bridge.py`, `orchestration/web/client.py`; D `tests/test_web_*.py`, `tests/test_bridge_service.py`, `tests/test_orchestration_module_manifest.py`, `tests/test_web_store_gate.py`. One writer each, serialised: `orchestration/pins.py` (`developer`), `orchestration/delivery.py` (re-export only), `orchestration/mcp.py` (`read_tool` extraction), `orchestration/__main__.py` (the `web` subparser — assigned to lane A, a writer the draft left unnamed), `tests/test_spec_blob_pin.py`, `tests/test_static_scans.py`. Documentation carriers, one writer each: the task note and the OD report (`documentalist`), the CHANGELOG (`documentalist`, at the implement step), the `gui-root.md` extension (`product_designer`), `docs/design/README.md`'s pin re-measure (`documentalist`), the release document (`documentalist`, at the version cut), Part A §20 and §22 (`spec_specialist`, content from the `documentalist`).

---

## 6. Coverage

### 6.1 The acceptance partition (the tester's, authoritative)

Each of the 49 current items sits in exactly one evidence class. The class names the **evidence form**, not the delivery status; §6.3 gives the delivery crosswalk.

| Class | n | Ids |
| --- | --- | --- |
| wholly executable offline | **32** | `4.6` `5.1` `5.2` `5.3` `5.4` `5.7` `5.8` `6.1` `6.2` `6.3` `6.4` `6.5` `7.1` `7.2` `7.4` `8.1` `8.2` `8.4` `8.5` `9.1` `9.2` `10.1` `10.2` `10.4` `10.5` `10.6` `11.1` `11.2` `12.1` `12.2` `12.3` `12.7` |
| one blocked limb | **4** | `4.2` (`docker port`, `BLK-IMAGE-PULL`), `4.3` (`docker inspect`, `BLK-IMAGE-PULL`), `8.3` (`0600`, `BLK-POSIX-MODE`), `13.1` (real stop/start, `BLK-IMAGE-PULL`) |
| host observation only | **1** | `13.2` — measured today: `127.0.0.1:11434` open, `172.27.229.64` and `172.17.0.1` closed |
| blocked with a code | **3** | `4.1` `BLK-IMAGE-PULL`; `4.4` `BLK-SIGTERM` **and** `BLK-IMAGE-PULL`; `4.5` `BLK-WEB-RENDER` |
| refused, runnable negative | **9** | `5.5` `5.6` `7.3` `10.3` `12.4` `12.5` `12.6` `13.3` `13.4` |

`32 + 4 + 1 + 3 + 9 = 49`. The draft's `33 / 2 / 1 / 3 / 10` is withdrawn: its own enumeration listed 30, double-counted `7.3`, `11.1`, `11.2`, `12.3`, left `5.5`, `6.4`, `6.5`, `10.3` unplaced, and counted `5.6` executable although `D-04` strikes it. `12.5` gains the row it never had. **At `T1` the matrix is re-cut over 63 items**, with three new one-blocked-limb rows: `4.8`'s container limb, `4.10`'s `docker inspect` limb, `14.5`'s `0600` limb.

### 6.2 The refusal matrix, numbered

`R1` absent token → `403` · `R2` expired token → `403` · `R3` reused token → `403` · `R4` cross-origin POST with a valid token → `403` · `R5` foreign `Host` → `403` · `R6` absent `Host`/`Origin` → `403` · `R7` non-loopback publication → one `Error: ` line, exit 1 · `R8` write service absent → `503`, store byte-identical · `R9` a key character in any response, log, audit row or store byte → absent · `R10` a second socket module or unallowlisted network import → scan red · `R11` unknown run or step → `404` · `R12` wrong method → `405` with `Allow` asserted exactly · `R13` a mutating MCP name or a minting route → `404`, not `405` · `R14` `raw`/`last` unredacted → absent, `***REDACTED***` · `R15` a store needing a migration → `503`, sha256 unchanged · `R16` a full read crawl leaves the store and the transcripts byte-identical · `R17` a torn transcript line → rendered, no crash.

Seventeen rows, identical here and in the matrix. `R7`, `R8`, `R13`, `R16` and `R17` had no row in the plan of record; `R6` is the ITSO's absent-`Origin` refusal and `R9` is the ruling's at-rest limb.

### 6.3 Delivery crosswalk

Delivered this cycle: all of §§5–7 except `5.5`/`7.3`, all of §§8–11, `12.1`–`12.3`, `12.7`, `13.1`'s state half, `13.3`–`13.5`, and `4.5`'s in-process limb. **Out of this cycle, nine items**: `4.1`, `4.4`, `5.5`, `5.6`, `7.3`, `10.3` (four struck, recorded as refusals), `12.4`, `12.5`, `12.6` (egress and process spawns). `13.2` is a host observation, not a deliverable. The container limbs of `4.2`, `4.3`, `4.8`, `4.10` and `14.5` carry `BLK-IMAGE-PULL`; `4.5`'s rendered-pixel criteria and `RS-04` stay `BLK-WEB-RENDER`. The draft's eleven-item list wrongly contained `12.3` and `13.1`, which `W8`/`W9` deliver.

### 6.4 Fixtures and protocol

Fixtures seed through `tests/support/seed.py` — the product writer, never raw SQL — into an explicit Windows-absolute temporary root; the live `.acp-orchestrator/` is never opened read-write and never defaulted to `Path.cwd()`. The gate's parity assertion uses a synthetic `os.stat_result` corpus injected by patching `Path.stat`, never `chmod` (inert on this mount), and declares the measured divergence that `achat`'s `measure_permissions` returns `DEGRADED` for an absent root on `win32` where this gate orders presence first and returns `UNMEASURED`. A count is admissible only with its interpreter, cwd, collected set, skip **set** and exit status, and only from a Windows-path worktree.

---

## 7. Plan rules

| id | Rule | Check |
| --- | --- | --- |
| `P-OG2-01` | The acceptance matrix SHALL be a partition: every requirement id in exactly one evidence class, the class totals summing to the item count of the blob it was cut from, and no published total unsupported by its own enumerated set. | a test extracts the classes from both files, asserts set equality with the item ids at that blob and the sum; deleting a row, duplicating an id or a total disagreeing with its enumeration reddens. |
| `P-OG2-02` | A clause whose carrier increment is deferred SHALL declare its executable limb and its blocked limb separately, the blocked limb naming one blocked code. | `4.8`, `4.10`, `14.5` each carry two limbs; no row claims the blocked limb executable. |
| `P-OG2-03` | No increment SHALL claim `4.1`, `4.3`'s mount limb or `4.4` as delivered while `RS-01`/`RS-03` are open, and a host-mode preview SHALL NOT be reported as evidence for them. | those rows carry `BLK-IMAGE-PULL`/`BLK-SIGTERM`; `W6`'s `Covers` reads "`4.3` opener limb only". |
| `P-OG2-04` | A service-owned mutating route SHALL name, in the clause and in its `Covers` cell, the action it carries and the token spend it makes; no requirement limb SHALL be dropped between the clause and its check. | the four actions appear once in `8.1`, once in `14.1`, once across the `W6`/`W7`/`W9` checks. |
| `P-OG2-05` | A dev-phase bypass SHALL be carried by the two written carriers rule 8 admits — the run's request text and the closure note's per-landing table — each naming one owner and one reopen condition; this record's table is a proposal to those carriers. | the run's request text holds one row per `RS-` id before the first bypass is taken; the closure note holds the same rows. |
| `P-OG2-06` | A spec verdict binds a blob: every `spec/` write SHALL be followed by a gate row naming the blob hash, and a later correction SHALL re-open the gate and invalidate any phase that started before it. | `git log --oneline -- spec/` shows each `spec/` commit followed by a gate row; the first code commit's diff names no `spec/` path. |

---

## 8. Decisions

| # | Decision | Determining rule or role |
| --- | --- | --- |
| `D-01` | `T1`, `T2`, then the increments, then `T3`; no increment writes under `spec/`; the gate is re-issued at each new blob | `AGENTS.md` "Pin findings into the requirements before review"; rule 11; `P-OG2-06` |
| `D-02` | The channel is exactly one `AF_UNIX` socket at a declared host path, never TCP; the allowlist is the enumerated three-path set | rule 1 (`OG2-AR-01`) |
| `D-03` | Key hint: **zero characters**; the constant masked form and the authentication state only | rule 2 (`OG2-ITSO-01`) |
| `D-04` | No served route mints, extends, lists or consumes a token; run control is the console's `issue-token` | rule 2 + rule 3; `OD-7` |
| `D-05` | Store gate: `ENFORCED` / `DEGRADED` / `UNMEASURED`, fail closed, one `WARNING`, the single opt-in promoting `DEGRADED` only | rules 1, 2; `OD-4`, `OD-12` |
| `D-06` | The image, compose file and healthcheck are out of this cycle — **recorded, and returned to the operator** because `OD-6`'s answer lowers the operator's own open point 1 | Governance; rule 2's last sentence |
| `D-07` | Profiles are GET-only; no route writes under `agents/` or `spec/` | rule 2 (`SEC-06`) |
| `D-08` | Reads go through a new read-only opener; `Store` is constructed only by the bridge | rule 1 + DBA |
| `D-09` | Every mutating route takes `worker_lock(run_id)`; the audit row, the mutation and the token spend commit in one transaction; `WorkflowError` → `409` | `OG2-DBA-02`, `OG2-ITSO-04` |
| `D-10` | A UI-launched run passes `--no-deliver` unless delivery is named in the same confirmation | rule 1 (`OG2-AR-07`); `AGENTS.md` "Autonomy" |
| `D-11` | The pin constants live in the leaf module `orchestration/pins.py`; `delivery.py` re-exports `AUTHORITY_SPEC_PATH`; the pin test imports them | `OD-8`, `OD-11`, `OG2-RV-ITSO-07` |
| `D-12` | The CSP is the delivered literal, stated in §22 and cited by `R-OG-8.5`, byte-compared on every response; no wildcard, scheme source, `unsafe-*`, `data:` or nonce | `OG2-PD-14`, `OG2-ITSO-03`, `OG2-RV2-PD-05` |
| `D-13` | The design registration is an extension of `docs/design/as-built/gui-root.md` in the same commit as the page; no ninth page, no seventh `surface:` marker | `OG2-RV-DOC-06`, `OG2-RV2-PD-04`, §3.3 |
| `D-14` | The task note is extended, never forked; the CHANGELOG entry is written at the implement step — a plan-only landing owes none, and that reading is stated because the guard requires a citation no proposal can truthfully make | `OG2-DOC-02`/`-05`, `OG2-RV-DOC-05`/`-07` |
| `D-15` | `OD-5`'s wording is corrected: the read UI is published on `127.0.0.1:PORT` on the host this cycle; the socket carries writes only. The row reads `auto (architect ruling, OG2-AR-01)` | rule 1; §3.9 |
| `D-16` | One allocation table, one clause per id, 18 mints, the new `## 14` section, `63` items and `63` checks | `OG2-RV-SS-01`, `OG2-RV-TL-01` |
| `D-17` | The acceptance matrix is a partition re-cut at each spec blob; the current cut is `32/4/1/3/9` | `P-OG2-01`, `OG2-RV-TS-01` |
| `D-18` | `12.3` is replaced in full: no served control receives, submits, replaces or removes a key; the host command is inert text | `OD-10`, rule 2, rule 3 |
| `D-19` | The service carries **four** write actions: run control, rotation, launch, Ollama control | lead correction 1, `OD-10` |
| `D-20` | The per-mutation token is minted by the console, held and spent by the service inside the audit transaction, never rendered; the browser carries no secret | `OD-15`, rule 1 + rule 2 |
| `D-21` | `T2` names eight `.py` modules and adds a module-manifest test; the static-scan edit is an enumerated subset at `T2b`, equality from `W1b` | `OG2-RV2-DEV-01`, `-DEV-04`, `OD-14` |
| `D-22` | Part A §4 names modules only, never the `Dockerfile`; the container's deferred admission is §22 prose with `RS-01`'s reopen condition | §3.4, `OD-14` |
| `D-23` | `W1` splits into `W1a` (offline core) and `W1b` (shell); concurrency is two-way; `W7` sits beside `W8` | `OG2-RV2-DEV-05`, analyst `Q3` |
| `D-24` | `RS-08` names `stash@{0}` `a13c4ac` as set aside, not withdrawn; `git stash list` is a reopen trigger | `OG2-RV-DOC-01`, lead correction 7 |
| `D-25` | `T3` is in scope: the `AGENTS.md` end-of-run authority documentation, after `W9`, in the two-commit pin shape | `AGENTS.md`; `OG2-RV-DOC-02` |
| `D-26` | The OD follow-up report carries the marker line `Determine before next run`, a provenance token per answer, and the register reconciliation | `OG2-RV-DOC-03` |
| `D-27` | The component version moves to **v2.1** at `T1`; every "v2.0" mention in the plan and the note is realigned | `OD-9` |

---

## 9. Reservations (dev-phase bypasses, rule 8)

Each row is a written reservation with an owner and a reopen condition. None lifts a critical finding or an ITSO zero-tolerance rule. `P-OG2-05` applies: the plan and the task note are the two carriers rule 8 admits, and both must hold the row.

| # | What is bypassed, and why | Owner | Reopen condition |
| --- | --- | --- | --- |
| `RS-01` | The image, compose file and healthcheck (`4.1`, `4.4` container limb) are not built: `CVE-2026-19553` is in range from the first `http.server` import, `R-A-36` blocks a High regardless of reachability, and no scanner exists here | `itso` + `developer` | a digest-pinned base image outside the advisory range **with** its scan record, or the operator's six-field acceptance with a UTC expiry |
| `RS-02` | `0600`/`0700` evidence is unobtainable on this 9p mount (everything measures `0777`, `chmod` inert); the refusal rule itself still binds | `developer` + `itso` | the first landing on a mode-honouring host, or any non-loopback publication |
| `RS-03` | `4.4`'s clean SIGTERM is unobservable on this interpreter (`BLK-SIGTERM`; measured: `SIGTERM` rc 15, `terminate()` rc 1, handler never entered) | `tester` | a platform where delivery is observable; the claim to strike is "`docker stop` exits 0" |
| `RS-04` | Rendered-pixel criteria (contrast, 200 % text, focus ring, screen-reader traversal, target size) stay `blocked (BLK-WEB-RENDER)`; structure, labels, focus order and no-meaning-by-colour are asserted in-process | `product_designer` | the first measurement of a rendered surface |
| `RS-05` | Provider usage percentages, the "Test" button and Ollama download/uninstall (`12.4`–`12.6`) are **refused this cycle**, not rendered from seeded state; the no-egress rule binds any landing that implements them | `developer` | the increment that cuts a usage or Measure/Test action |
| `RS-06` | The hub boundary has no identity, issuance or transport model; the reads are projections, the answer route is struck (`D-04`) | `architect` + `developer` | any proposal of a hub token route or an out-of-process answer transport |
| `RS-07` | The design registry's own pin is stale (`0794e92`/2907 against 3745) and the responsive-contrast rows are declared, not verified | `documentalist` | the commit that next touches `docs/design/README.md` |
| `RS-08` | The concurrent `spec/ → old_spec/` sweep is **set aside, not withdrawn**: `stash@{0}` `a13c4ac`, "set aside 2026-12-07", 77 paths, 393 insertions / 393 deletions, 10 renames, 62 documentation carriers. One `git stash pop` restores the state the documentalist refused | `team_lead` | `git status --porcelain` empty **and** both pinned `sha256` values unchanged **and** `test_spec_blob_pin`, `test_static_scans`, `test_spec_authority` green at the named commit **and** `git stash list` no longer containing `a13c4ac` (or the operator's authorisation to drop it, recorded) |
| `RS-09` | **No landing is possible while `CPython 3.14.7` is in range.** The interpreter carries `CVE-2026-19445` (9.2 CRITICAL) and `CVE-2026-19553` (7.6 HIGH), both corrected in `3.14.8`; the in-range table in `docs/dependency-advisories.md` names neither identifier, and `R-A-36` puts every enumerated identifier in range when the table is absent or incomplete. Measured: the Windows `pythoncore-3.14-64` is `3.14.7`, the Linux `/usr/bin/python3.14` is `3.14.4`, so no out-of-range interpreter exists here | `itso` + `developer` | the standing `OD-6` answer executed — `3.14.8` installed, the suite, the guard set and `sqlite3.sqlite_version` re-measured, the verdict re-issued at the new blob — **or** the operator's six-field acceptance naming both identifiers, the component, `3.14.7`, the `T2b` blob, a UTC expiry and an earlier event. Rule 8 gives no bypass for a Critical in any phase |
| `RS-10` | The write service's container-reachability limb is untestable without an image; the clause binds, the observation waits | `architect` + `itso` | the first landing of an image |

---

## 10. Les décisions opérateur — rapport de suivi

**Determine before next run**

Qui a répondu : vos trois points ouverts (`OD-1` à `OD-3`), puis l'`operator_delegate` pour `OD-4` à `OD-15`, toujours sur l'option marquée **recommended**. Rien n'est renvoyé au pupitre par cette voie : les sept décisions de cette revue portent chacune une recommandation endossée, donc résolues `auto (recommended, <rôle>)` au titre de la règle 6. Réconciliation de registre, mesurée en lecture seule : la colonne `questions` de l'état du run contient **6 lignes** au total et **0** pour le run `30ab5bcbe71e`, donc chaque ligne ci-dessous est une ligne **sans ligne de registre**.

| Id | Question | Réponse | Règle ou rôle déterminant | Clauses modifiées |
| --- | --- | --- | --- | --- |
| `OD-1` | Qui porte les actions d'écriture ? | une **service côté hôte**, l'UI restant dans Docker | vous (point ouvert 1) | `R-OG-4.3`, `14.1`, §13.1 |
| `OD-2` | Comment la surface web devient-elle légale ? | amender la **Part A section 2** par la porte normale | vous (point ouvert 2) | Part A §2, §4, §10.2, §22, Part B §2, §19, §20.2 |
| `OD-3` | Que montrer d'une clé fournisseur ? | **aucun caractère**, forme masquée constante | vous (point ouvert 3) puis **ITSO**, règle 2 | `R-OG-8.7`, `12.3`, `8.3` |
| `OD-4` | Le magasin en `0777` avant tout listener | **1** — refus par défaut, `DEGRADED` + `WARNING`, opt-in explicite consigné | `auto (recommended, architect + dba_dwh_specialist)` | `R-OG-4.7`, `9.1`, `9.2` |
| `OD-5` | Le transport conteneur → service | **1** — un seul `AF_UNIX`, jamais TCP, allowlist à trois chemins. **Corrigé** : la lecture reste publiée en boucle locale sur l'hôte | `auto (architect ruling, OG2-AR-01)` — règle 6 transfère le choix, pas le droit d'amender un ruling | `R-OG-8.6`, `4.8`, Part A §22 |
| `OD-6` | L'image et `CVE-2026-19553` | **1** — image hors de ce cycle ; prévisualisations en boucle locale. **Identifiant en collision** avec l'`OD-6` déjà répondu du plan de remédiation (passer à `3.14.8`) : cet ancien `OD-6` fait foi, la portée de la décision est renvoyée au pupitre (§11) | règle 2, règle 6, `R-A-36` | `R-OG-4.1`, `4.4`, `RS-01`, `RS-09` |
| `OD-7` | Les clauses que le texte doit abandonner | **1** — rayer `5.5`, `5.6`, `7.3`, `10.3` et la branche indice de `12.3` | `auto (recommended, itso + product_designer)` | `5.5`, `5.6`, `7.3`, `10.3`, `12.3`, `8.1`, `6.2`, `10.6` |
| `OD-8` | Les constantes du pin sans hôte importable | **1** — les déplacer hors du test, le test les importe | `auto (recommended, developer + tester)` | `R-OG-7.4`, contrat de `tests/test_spec_blob_pin.py` |
| `OD-9` | Version du composant | **1** — `Component version` à **v2.1** au `T1`, mentions v2.0 réalignées | `auto (recommended, spec_specialist)` | en-tête, §0, Part B §20.1 `V2` |
| `OD-10` | Clé de fournisseur | **1** — `12.3` remplacée en entier : état d'authentification, forme masquée, aucun contrôle de saisie, commande hôte en texte inerte | `auto (recommended, product_designer + itso)` | `12.3`, `8.7`, `8.1`, `12.7`, §13 point ouvert 3 (retiré) |
| `OD-11` | Domicile des constantes du pin (précise `OD-8`) | **1** — module feuille `orchestration/pins.py`, `delivery.py` ré-exporte, le test importe | `auto (recommended, developer + itso)` | `7.4`, Part A §4, Part B §20.1 `V4` |
| `OD-12` | Vocabulaire de la porte du magasin (précise `OD-4`) | **1** — `ENFORCED` / `DEGRADED` / `UNMEASURED`, l'opt-in ne promeut que `DEGRADED` | `auto (recommended, dba_dwh_specialist)` | `R-OG-4.7`, `9.1`, `9.2` |
| `OD-13` | Énumération des routes | **1** — une seule énumération, chemins de page et d'asset **plus** les quatre miroirs MCP | `auto (recommended, product_designer)` | `5.1`–`5.4`, `5.8`, `10.1`–`10.6`, `AD-02` supplantée |
| `OD-14` | Liste normative des modules (Part A §4) | **1** — les modules `.py` du cycle, une phrase pour les trois assets, un test de manifeste ; **pas** de `Dockerfile` | `auto (recommended, developer)` | Part A §4, §22, paquet `T2` |
| `OD-15` | Jeton d'action | **1** — le service détient le jeton, le dépense une fois par mutation dans la transaction d'audit, ne le rend jamais au navigateur | `auto (recommended, architect + itso)` | `8.1`, `10.5`, `11.3`, `14.1`–`14.5` |

**Ce qui reste au pupitre** — trois décisions, aucune ne pouvant être signée par un délégué (`agents/itso.md` §3 et §5, règle 2 dernier alinéa) :

1. **La moitié conteneur.** Votre point ouvert 1 dit « l'UI restant dans Docker » ; la réponse `OD-6` du délégué a sorti l'image du cycle. Une réponse déléguée ne peut pas abaisser une décision d'opérateur : il vous revient de confirmer la sortie de cycle, ou de la refuser.
2. **L'interpréteur en zone d'avis.** `CPython 3.14.7` porte `CVE-2026-19445` (9.2 CRITIQUE) et `CVE-2026-19553` (7.6). `R-A-36` bloque **tout atterrissage** tant qu'un Critique est en zone d'avis, la règle 8 ne prévoit aucun contournement pour un Critique, et aucun interpréteur hors zone n'existe sur cet hôte. Il faut soit installer `3.14.8` et refaire les mesures, soit signer une acceptation à six champs et à échéance UTC.
3. **L'opt-in `ORCHESTRATOR_GUI_ALLOW_DEGRADED_STORE=1`.** L'ITSO l'admet encadré (hôte seulement, éteint par défaut, une ligne `WARNING`, refusé hors boucle locale) ; c'est néanmoins une exception de sécurité, et la règle 2 réserve la signature au pupitre. Vous pouvez aussi le retirer et garder le refus systématique.

**Notifications, sans décision à prendre** : les cinq clauses rayées (`5.5`, `5.6`, `7.3`, `10.3`, et la branche indice de `12.3`) — la règle 2 ne laisse pas d'alternative — et les éléments dépendant de l'égress (`12.4`–`12.6`, les contrôles de `13.1`, les critères rendus de `4.5`). **Aucune acceptation de sécurité n'est signée par un délégué** dans ce rapport ; les deux points ci-dessus sont les seuls actes de sécurité demandés, et ils le sont à vous.

---

## 11. Chaque rôle : apport, absence d'impact, ou indisponibilité

| Rôle | Apport de cette revue | Verdict |
| --- | --- | --- |
| `team_lead` (2 passes) | The final governance pass: **yes** to the console once §1's twenty rows are folded in; eight corrections, seven adopted and one (the ninth as-built page) overturned on measurement with its reason recorded (§3.3); the assertion that the container deferral and the interpreter are operator acts, not `OD`s | proposes; the console approves |
| `spec_specialist` | The single allocation table, the new `## 14` section and the renumbering, the ten `T2` loci, the executable `T1` predicate, the withdrawn-table form, the v2.1 bump | accept with conditions |
| `itso` | The ruling made permanent (zero characters); the `R-A-36` finding that the **interpreter** is in range with a 9.2 Critical; the header set and `Host`/`Origin` on every request; the one-transaction spend; the refusal to let a served module reach `delivery.py`; the enumerated allowlist; the admission of the CSP as redaction on four conditions | accept with conditions; `WITHHELD` at the blob, gating landing |
| `tester` | The authoritative `32/4/1/3/9` partition and the per-id table, the numbered `R1`–`R17` matrix, six check rewrites, its own corrections (`6.4`'s verb, `12.7`'s host script, four struck not rewritten), the refusal to claim any full-suite result at this commit | accept with conditions; reject for landing until the re-cut |
| `documentalist` | The measured proof that the sweep is set aside in `stash@{0}` (77 / 393 / 10 / 62 carriers) and not withdrawn; `T3` as the missing mandatory act; the as-built page-set constraint; one writer per carrier; the CHANGELOG reading | accept with conditions |
| `dba_dwh_specialist` | The `ENFORCED`/`DEGRADED`/`UNMEASURED` vocabulary and its `win32` divergence; the six-fixture parity design; three guarantees missing from the reader clause; `running_attempt_ids()` for rotation; `4.8`'s unenforceable limb flagged | accept with conditions; no DWH impact (0 files) |
| `architect` | Acceptance of the renumbering clause for clause; the pointer from `4.3` to `14.5`; the channel clause with its four limbs; the four-action derivation; `auto (architect ruling, OG2-AR-01)`; the `4.8` two-limb split as check-side only | accept with conditions |
| `product_designer` | The scope test answered (the interface **is** in scope and was consulted); the eight-path interface including the two assets; `12.3` struck as unshippable, with the grounds; the `gui-root.md` extension and its required content; the CSP literal; six checklist rows re-identified; `W2`'s impossible name-set check and `W7`'s missing lawful UI | accept with conditions; no conformance claim made |
| `analyst` | The lost mount limb recovered as `4.10`; the partition error, `4.5`'s undelivered in-process limb and `13.2`'s undeclared negative; the under-declared `Covers` cells; the corrected two-way dependency graph and the shortest path to a first preview | accept with conditions |
| `developer` | Eight `.py` modules and the manifest test; the stub rule replaced by a closed set plus a declared pending set; `orchestration/pins.py` and its import contract; `__main__.py` named a writer; the interpreter analysis (no code change, two environment risks) and the `W1a`/`W1b` cut that previews today | accept with conditions |
| `operator_delegate` | Answered `OD-9`…`OD-15`, all seven on the recommended option, in French, with two count reservations carried into the report rather than posed as questions | none returned to the console |
| *Unavailable* | **None.** Nested delegation (`agents/team_lead.md` fan-out) is not available to `team_lead` in this client, so its assignments were dispatched from the primary thread in waves: R1 `{analyst, spec_specialist, architect, itso}` then `{tester, documentalist}`; R2 `{dba_dwh_specialist, developer, product_designer}` then `{analyst, architect}`; closing `{team_lead, operator_delegate}` | — |

---

## 12. What this record does not claim

No gate is green, and no acceptance check is `Pass`: of the 49 current items, 32 are forecast wholly executable, 4 carry one blocked limb, 1 is a host observation, 3 are blocked with a code and 9 are refused — all `Not Tested` until the increments land. No full-suite baseline exists at `32c2258`: the only recorded full-suite evidence is `1569 collected` at `eac5d1c` with one failure and one error, both `fatal: detected dubious ownership` on a UNC checkout. The guard set measured here is the eleven-module set at this commit and nothing wider.

No file under `spec/`, `orchestration/`, `acpgen/`, `achat/`, `tests/`, `agents/`, `docs/design/`, `CHANGELOG.md` or `pyproject.toml` was written by this step. The stash was not touched, the store was not written, no Oracle connection or credential was used, and no external request carried project data. Three decisions remain the operator's (§10), and `RS-09` gates every landing until one of them is taken.
