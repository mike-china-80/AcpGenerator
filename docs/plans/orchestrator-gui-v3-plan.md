# Proposed plan — orchestrator GUI web console, re-based for run `174c396c2829` (component v2.0 → v2.1)

| Key | Value |
| --- | --- |
| Status | **Proposed plan**, plan step, phase **`dev`**, prepared **read-only**. The console owns approval and every step transition; nothing here authorises implementation. |
| Request | Implement `spec/orchestrator_gui.spec` (component v2.0), apply the operator answers of [`docs/tasks/orchestrator-gui-decisions.md`](../tasks/orchestrator-gui-decisions.md), reuse the plan work already committed on this branch, deliver as fast as possible in small increments, leave the worktree committed on `task/orchestrator-gui`. |
| Predecessors (history, not rewritten) | [`orchestrator-gui-v2-plan.md`](orchestrator-gui-v2-plan.md) — nine consultations in three waves at `7d9a83c`, proposed the two specification acts and the `W` increments; [`orchestrator-gui-v2-plan-review.md`](orchestrator-gui-v2-plan-review.md) — ten consultations in two waves at `32c2258`, reconciled twenty corrections, `D-01`…`D-27`, `RS-01`…`RS-10`, the `32/4/1/3/9` partition and the numbered `R1`…`R17` refusals; [`orchestrator-gui-v2-contributions.md`](orchestrator-gui-v2-contributions.md). This record **supersedes** both wherever it differs, and says where in §2. |
| Base | branch `task/orchestrator-gui`, `git rev-parse HEAD` → `61122b2`, `git status --porcelain` → **0** paths. `main` already carries `d01f3b0` ("Merge task/orchestrator-gui: delivered by the orchestration console"), whose tree is identical to `61122b2`; the work of this run lands on the task branch, never on the default branch. |
| Component blob | `spec/orchestrator_gui.spec`, `sha256` `2f38e053c3b6ccc497aa1c5891f9262e70890e75333aa45938d9633256e4374c`, **268** lines, `Component version v2.0`, **49** items and **49** `*Check:*` lines, status *Draft, not in force*. `OD-9` moves the row to **v2.1** at `T1`. |
| Authority blob | `old_spec/acpgen_and_monitor.spec`, `sha256` `6a43e5a892e7e6f39fcf720a70e43e24fe853c32161bdd51524a57d61aa70e0f`, **3753** lines, pinned by `tests/test_spec_blob_pin.py` (`PINNED_COMMIT` `09a9e73`). Cited by part and heading only. Part A ends at §21; `R-A-41` is the highest id in use, so **§22 and `R-A-42…` are free**. |
| Consultations | Nine seats in three waves at `61122b2`: wave 1 `team_lead`, `analyst`, `spec_specialist`, `architect`, `itso`; wave 2 `dba_dwh_specialist`, `developer`, `product_designer`; wave 3 `tester`, `documentalist`. Contributions: [`orchestrator-gui-v3-contributions.md`](orchestrator-gui-v3-contributions.md). |
| Guards measured this step | the eleven guard modules under `.venv/Scripts/python.exe -B` (CPython **3.14.10**, `sqlite3` 3.50.4) from `tests/`, commit `61122b2`, skip set ∅ → **Ran 231 tests, OK**, 36.0–43.7 s (two independent runs). Nothing wider is claimed. |
| Mode | read-only: no byte under `spec/`, `old_spec/`, `orchestration/`, `acpgen/`, `achat/`, `tests/`, `agents/`, `docs/design/`, `CHANGELOG.md` or `pyproject.toml` was written by this step. Files written: this plan, its contributions record, and the run decisions carrier `docs/tasks/run-174c396c2829-decisions.md`. No stash operation, no store write, no Oracle connection, no external request carrying project data. |
| Language | committed content English (`AGENTS.md`, "Language"); the operator-facing block (§12) is French. |

---

## 1. What this run proposes

Four facts decide this plan, and every one of them is a measurement or a binding operator answer, not a preference.

1. **The tree moved under the previous plan.** Commit `09a9e73` moved every specification but the component's own into `old_spec/`: the release authority is now `old_spec/acpgen_and_monitor.spec`, the ownership and authority predicates follow it, and `spec/` holds three files. The same commit re-anchored four links inside `spec/orchestrator_gui.spec` (blob `28ab347f…` → **`2f38e053…`**, clause set unmoved). Both committed records still name the dead triple (`spec/…`, `cd3ce4c4…`, 3745, pin `7e9d2a2`); §3 supersedes it by measurement, and **rule 11 is engaged**, so this phase's plan stands on a `spec_specialist` pass at `2f38e053` (§9).
2. **The operator closed the three questions the previous review returned to the console.** The container half is **out of this cycle** — UI *and* service run on the host, on loopback — so the enormous supply-chain work (digest pin, scan record, `CVE-2026-19553` in range) leaves the critical path. The interpreter was lifted to **CPython 3.14.10** (`sqlite3` 3.50.4, full suite `Ran 1569`, `OK (skipped=11)`), which pays `RS-09`'s lift act. The degraded-store opt-in is **kept**, on the ITSO's own terms.
3. **In `dev`, nothing blocks** (`R-A-33`, `S1-29`, `AGENTS.md`, `agents/team_lead.md` rule 10). A `WITHHELD` verdict, an advisory and a finding are recorded as reservations with an owner and a reopen condition — in `docs/tasks/run-174c396c2829-decisions.md` (§8) — and stop neither a step nor a landing. What rule 10 does **not** permit: committing a secret, signing a security acceptance on the operator's behalf, lowering an operator decision, claiming a gate green, or writing under `spec/` outside `T1`/`T2`/`T3`.
4. **The first thing a person can run and see is two landings away, not ten.** `W1a` (a reader that prints what the console prints, with the store gate in front of it) then `W1b` (a page on loopback showing the runs). Everything after is additive and independently landable.

### 1.1 The shape

- **Three specification acts first** — `T1` (component text → v2.1), `T2` (authority amendment, two commits), `T3` (end-of-run authority documentation, after the increments) — each with its own gate row at its own blob.
- **Nine increments** `W1a`, `W1b`, `W2`, `W3`, `W4`, `W5`, `W6`, `W7`, `W8` (with `W9` folded in), `W10`, sequenced so that a person can try something after every one.
- **Reads before writes:** `W1a`/`W1b`/`W2` → `W3 ∥ W4` → `W5 ∥ W6` → `W7 ∥ W8` → `W10` → `T3`.
- **Every refusal is written before the feature**: the eleven clause families struck at `T1`, the nine provider and Ollama items refused this cycle, and `R1`…`R22` in §10.2 are the honest half of the plan, and a reviewer should read them before the increments.

---

## 2. Delta since the previous reviewed plan

| # | The record said | This plan says | Forced by |
| --- | --- | --- | --- |
| 1 | component blob `28ab347f…`; authority `spec/…`, `cd3ce4c4…`, 3745, pin `7e9d2a2` | `2f38e053…`; `old_spec/…`, `6a43e5a8…`, 3753, pin `09a9e73` | `09a9e73`, `61122b2`, measured (`OG3-TL-01/02`, `OG3-SS-01/02`) |
| 2 | the image, compose, healthcheck and SIGTERM limbs blocked by a High in range | **out of this cycle by operator answer**, image next cycle; the `CVE` is no longer the ground and no security acceptance is implied | `docs/tasks/orchestrator-gui-decisions.md` item 1 (`OG3-TL-05`) |
| 3 | `RS-09`: no landing is possible while `3.14.7` is in range | **paid and re-measured** at `3.14.10`; residual in-range identifiers named with a disposition each | operator answer 2; `OG3-ITSO-01/02` |
| 4 | `R-OG-4.2`'s `ORCHESTRATOR_GUI_BIND` check struck | **restored**: it is the only executable bind limb this cycle, with a positive control | `OG3-AN-03`, `OG3-TS-04`, `OG3-DEV-03` |
| 5 | `RS-08`: the sweep is set aside in `stash@{0}` `a13c4ac` | the sweep **landed** as `09a9e73`; `stash@{1}` is `a13c4ac`, `stash@{0}` is a different entry (`337f3c9`); both stay untouched, cited by SHA | `OG3-TL-03`, `OG3-DOC-08` |
| 6 | the read-only opener exposes eight names | **nine** (`directory` was missing, and `views` reads it) | `OG3-AR-07` |
| 7 | the MCP mirror is `TOOLS − MUTATING` | the **four literal slugs**; `agents_detect` sits outside `MUTATING` and writes the registry | `OG3-AR-08`, `OG3-TS-03`, `OG3-DEV-07` |
| 8 | the pin constants move into `orchestration/pins.py`, `delivery.py` re-exports | `pins.py` holds the **measured pins and the measure/verdict functions**; the `AUTHORITY_SPEC_PATH` literal **stays** in `delivery.py`, because Part B §20.1 `V4` names that home and is in `T2`'s *MUST NOT change* set; served modules import neither | `OG3-DEV-06`, `OG3-SS-03` |
| 9 | gate corpus of six fixtures | **nine** fixtures `F1`…`F9`, five of them on a planted `os.stat_result` corpus; `ENFORCED` is unreachable on `nt`, so the opt-in is the host's standing mode | `OG3-DBA-05`, `OG3-DBA-02` |
| 10 | rotation's `409` treated as inherited | **new service work**: the delivered `rotate_transcripts` skips by stem and never refuses, and its default `max_bytes` is a no-op on this store (0 of 66 files exceed it) | `OG3-DBA-06`, `OG3-TS-07` |
| 11 | fixtures seed through `tests/support/seed.py` | that module seeds the **`achat`** store; a new `tests/support/seed_orchestration.py` drives `orchestration.state.Store` | `OG3-DBA-09`, `OG3-TS-08` |
| 12 | `W1a` splits from `W1b`; `W9` beside `W8` | `W1a`/`W1b` split **stands** (the refusal needs a commit with no listener); **`W9` folds into `W8`** (state-only Ollama card, same fixtures) | `OG3-AN-08` |
| 13 | `4.6` and `8.2` implicitly covered | they appear in **no** `Covers` cell; they join `W1b` and `W6` | `OG3-AN-02` |
| 14 | `T1`'s predicate asked *exactly one* RFC 2119 keyword per item | **false** (nine items carry two or three); the predicate is one `*Check:*` per item, one id per item, 63 of each | `OG3-SS-08` |
| 15 | `T2` had ten loci; `test_static_scans.py` edited at `T2b` | **twelve** loci (`V4`'s value cell and the 22 dead `spec/…` citations join); the scan edit moves to **`W1b`**, where its subject first exists | `OG3-SS-04/05/06` |
| 16 | the start banner was not specified | two plain-ASCII lines naming the **bound** loopback port; the container named exactly **once**, in the deferral region, with `RS-01` | `OG3-PD-01`, `OG3-PD-02` |
| 17 | the plan and the closure note were rule 8's only carriers | the carrier is `docs/tasks/run-<RUN_ID>-decisions.md` plus the closure note | `OG3-TL-04`, rule 10 |
| 18 | no record of what the move did to `docs/` | **41 documentation carriers** were re-pointed target-only and owe one `> Correction notice:` line each; the CHANGELOG notice contradicts itself in one body; `docs/design/README.md`'s pin is 846 lines stale | `OG3-DOC-02/03/06` |

**Two claims of the previous record survive untouched and this plan re-affirms them:** the specification acts come **before** any code, and reads and writes part cleanly — a new read-only opener for every read, one host-side service as the only writable opener.

---

## 3. Measured baseline

| Measurement | Value | Taken by |
| --- | --- | --- |
| branch, `HEAD`, `git status --porcelain` | `task/orchestrator-gui`, `61122b2`, **0** paths; `main` = `d01f3b0` (merge, identical tree) | `team_lead` |
| component text | `2f38e053…374c` / 268 lines; **49** items, **49** `*Check:*`, one per item; 15 route literals (11 GET, 4 POST); ids in §§4–13 only | `analyst`, `spec_specialist`, `dba_dwh_specialist` |
| authority | `6a43e5a8…70e0f` / 3753; pin `09a9e73`; Part A max §21, `R-A-41` in use; **0** store-gate clauses (`DEGRADED`, `query_only`) present | `spec_specialist`, `dba_dwh_specialist` |
| guard set (this step, `61122b2`) | eleven modules → **Ran 231, OK** (36.0 s and 43.7 s, two runs) under `.venv/Scripts/python.exe -B`, CPython 3.14.10, `sqlite3` 3.50.4, cwd `tests/`, skip ∅ | `developer`, `team_lead` |
| store at rest | `state.sqlite3` **983 040 B**, `journal_mode=delete`, no sidecar, `application_id=0x41434F52`, `integrity_check=ok`, `foreign_key_check=[]`, `total_changes=0`; `runs 3`, `steps 18`, `attempts 14`, `agents 5`, `tokens 0`; register `questions 9` (all open), `question_options 27` (**0 endorsed**), `audit 0` | `dba_dwh_specialist` |
| store host | root `0777`, files `0666` (9p mount, `chmod` inert), **28** `.lock` files, 66 transcripts / 114 915 362 B, **19** live run directories against 3 `runs` rows | `dba_dwh_specialist`, `tester` |
| read cost | `mode=ro` open + 2 queries + close: median **0.24 ms**, p95 0.45, max 0.54 (n=120); the earlier 6.02 ms figure is withdrawn as load-contaminated | `dba_dwh_specialist` |
| existing modules | `orchestration/` = **15** `.py` (Part A §4's closed list); `orchestration/web/` absent; `Store(` at `__main__.py:559`; `mcp.TOOLS` 14, `mcp.MUTATING` 7, **no `read_tool`**; `views.status_lines(recover=True)` is the default and `monitor.py:335` the only `False` caller | `architect`, `developer` |
| design registry | **6** `surface:` markers, **8** as-built pages, **19** component names, **55** checklist rows, 17 captures; own pin `0794e92`/2907 against 3753 → **846** lines stale | `product_designer`, `documentalist` |
| environment | Windows venv `3.14.10` / `sqlite3` 3.50.4 / OpenSSL 3.5.9; WSL `python` 3.11.16, `python3.14` 3.14.4; no browser driver, no vulnerability scanner, no image tooling authorised | `itso`, `tester` |
| stashes | `stash@{0}` `337f3c9` "interrupted plan-review edit, run `30ab5bcbe71e`" (one file); `stash@{1}` `a13c4ac` "concurrent spec/ → old_spec/ move, set aside 2026-12-07" (77 paths, 393/393) — both untouched, never to be popped | `team_lead`, `documentalist` |

---

## 4. Scope

### 4.1 In this cycle

- **`T1`** the component text at **v2.1**: 63 items, 63 checks, one allocation table, a new `## 14` section, the withdrawn ids as table rows, the mirrors re-bannered.
- **`T2`** the authority amendment (twelve loci, two commits), admitting one web surface, its host-side write service, and the module-list extension.
- **Reads**: the store gate, the reader, the run list and phase, the status, the steps, the redacted transcript behind a pause control, the four MCP read mirrors, the questions register and its OD report, the eleven profiles and the global pin banner (`W1a`–`W5`).
- **Writes** through one host-side service: run control, transcript rotation, flow launch — the three executable actions; Ollama control is contracted but state-only (`W6`, `W7`, `W8`).
- **Provider and Ollama cards** as renderings of seeded host state; the key area is the constant masked form with **no** control.
- **Documentation**: the task-note revision, the run decisions carrier, the CHANGELOG notice amendment, the `gui-root.md` extension in the same commit as the page, the correction sweep, the design pin re-measure (`W10`), then `T3`.

### 4.2 Out of this cycle, with the rule that puts it out

| Item | Why out | Recorded |
| --- | --- | --- |
| The image, compose file, healthcheck, SIGTERM limb (`4.1`, `4.2` publication, `4.3`/`4.8`/`4.10`/`14.5` container limbs, `4.4`) | operator answer 1: the container is next cycle; `CVE-2026-19553` is no longer the ground | `RS-01`, `RS-10` |
| Served token issuance and consumption (`5.5`, `5.6`), hub answer route (`10.3`) | a served surface may not mint a token; the answer route would enforce `R-A-23`'s `answered` limb, which no surface carries | struck at `T1` (`D-07`) |
| Profile edit (`7.3`) | no key discipline makes a gatekeeping text web-writable | struck at `T1` |
| Key characters, `Replace`/`Save`/`Remove` (`12.3`) | ITSO ruling: **zero characters**; the host command is inert text | replaced at `T1` (`D-04`) |
| Live provider probes: usage percentages, "Test" models, Ollama download/uninstall, real stop/start (`12.4`–`12.6`, `13.3`, `13.4`, `13.1` control) | egress and process spawns; the no-egress rule binds any landing that implements them | `RS-06` |
| A seventh design `surface:` marker, a ninth as-built page | the registry reserves the marker for measured, rendered surfaces | `RS-05` |
| Docker traffic monitoring for Ollama | refused by the component's own §2; a second control would spend the single mutating action | no work |

---

## 5. Task order, ownership and increments

`P` = `cd tests && ../.venv/Scripts/python.exe -B -m unittest`. Every store probe uses a seeded temporary root; the live `.acp-orchestrator/` is never opened read-write.

### 5.1 The specification acts

| Act | Owner | Content | Acceptance check |
| --- | --- | --- | --- |
| **`T1`** component text → **v2.1**, one commit | `spec_specialist` (content `developer`, redaction `itso`) | 4 ids struck (`5.5`, `5.6`, `7.3`, `10.3`), `12.3` replaced in full, 18 minted from one allocation table → **63 items / 63 checks**; new `## 14. Served store access and the host-side write service`; Tests→`15`, References→`16`; withdrawn ids as **table rows**, never as `- R-OG-x.y` items; `4.2` keeps its `ORCHESTRATOR_GUI_BIND` refusal; `4.6`/`8.2` gain their carriers; `6.4` gains the `dev`/`prod` limbs `R-A-20` now states; mirrors re-bannered on the `.spec` and the "withdrawn at `bf2a923`" present tense dropped; citations say **Part B §20.1 `V1`** | `grep -cE '^- R-OG-[0-9]+\.[0-9]+ ' f` = **63**; `grep -c '\*Check:\*' f` = **63**; duplicate-id output **empty**; struck ids → **0** items; `^## 14\.`/`^## 15\. Tests`/`^## 16\. References` → 1 each; every item's section resolves; `Component version` reads `v2.1`, no `Version` row; `test_web_ownership` green |
| **`T2a`** authority text, one commit | `spec_specialist` alone | **twelve loci**: §2 narrows the web-interface bullet and adds one pointer to a new **§22**; §4 names the **eight** `.py` modules (23 files) and one assets sentence, **no `Dockerfile`**; the v1.4 history paragraph annotated; one new version-trail entry; §10 item 2 admits the service token as a fourth gesture; **§22** with ids from `R-A-42`: one web surface, two listeners two rules, token custody with the console, no secret in a container, no route writes under `spec/` or `agents/`, no kill path, the second socket module named and last, redaction is `R-A-03`, the delivered **CSP literal**, the header set, the deferred container with `RS-01`'s reopen condition, citation-not-copy; Part B §2, §19, §20.2 (`V7`, `V9`–`V12`, `V15` narrowed to `acpgen gui`), and **§20.1 `V4`'s value cell → `old_spec/…`**; the 22 dead `spec/…` citations corrected, the two historical `git show fed055d:spec/…` lines left byte-identical | each of the twelve loci differs; `^## 22\.` → 1 and its title starts with **no declared heading prefix**; `DECLARED_HEADINGS` gains exactly one locator; "MUST NOT change" set untouched (§2's other bullets, §16/§19/§9.4/§10 mechanism text, `R-A-07`/`R-A-33` pointers, Part B §20.1 `V1`–`V3`, `V5`–`V6`, the `Version` row); **no component-version bump** |
| **`T2b`** re-pin, one commit | `spec_specialist` | `PINNED_COMMIT` names `T2a`; the re-pin pair recorded; `pins.py` lands as the cycle's first code byte (leaf: `hashlib`, `pathlib`); `tests/test_orchestration_module_manifest.py` with a `PENDING` set | `test_spec_blob_pin`, `test_spec_truthup`, `test_spec_authority`, `test_static_scans`, `test_web_ownership`, `test_orchestration_component_version` green; `git show --stat T2b` names no `tests/test_static_scans.py` |
| **`T3`** end-of-run authority documentation, two commits, **after `W8`** | `spec_specialist` writes, content from `documentalist` | the console surface in the authority's own voice, the host-service pointer with the ITSO ruling as precondition, the Part C pointer, this cycle's pin and verdict discipline | `AGENTS.md`'s end-of-run obligation satisfied; gate and ITSO verdict re-issued at that blob; `test_spec_truthup` green |

No increment may write under `spec/` or `old_spec/`; the spec gate therefore passes once per act (§9).

### 5.2 The nine increments

| # | User outcome | Covers | Owner (lane) | Depends | Acceptance check | Preview · steps → expected |
| --- | --- | --- | --- | --- | --- | --- |
| **`W1a`** | Point the tool at a copy of the console state and it prints exactly what the console prints — and it refuses to guess when permissions cannot be measured | `4.7`, `4.9`, `5.10`, `14.4`, `4.6` (reader half) | `developer` (A) | `T2b` | nine fixtures `F1`…`F9` green; `PRAGMA query_only` → 1; `application_id` ≠ `0x41434F52` → `503`; `recover=False` on every call; store `sha256` and `total_changes` unchanged after a full read; `.lock` count 28 → 28; `grep -c 'Store(' orchestration/web` → 0; no `urllib` | `python -m orchestration.web.reader --root <seeded>` → row-for-row equal to `python -m orchestration list`; `UNMEASURED` root → exit 1, one `Error: ` line, no listener |
| **`W1b`** | Open `http://127.0.0.1:PORT` and see the runs with their phase; nothing on the page can change anything, and it loads nothing from the internet | `4.2`, `4.6`, `4.8` (host limb), `4.10` (request limb), `4.5` (in-process limb), `8.4`, `8.5`, `9.1`, `9.2` | `developer` (A) | `W1a` | two-line ASCII banner naming the **bound** port, no `docker`/`container`/`image` wording outside the one deferral line; five headers and the CSP literal byte-exact on `200/403/404/405`; `Host`/`Origin` absent or foreign → `403` before routing; `POST` → `405` with `Allow: HEAD, GET`; `ORCHESTRATOR_GUI_BIND=0.0.0.0` → exit 1, one line, **no socket**, with a loopback positive control; connection timeout and header cap; `https?://` count 0; the `web` action returns **before** `Store(`; `test_static_scans` asserts the three-path set | `python -m orchestration web --port 0` on a seeded root → `curl /` shows the runs; `curl -XPOST /api/anything` → 405 |
| **`W2`** | A run's status, phase, step history and transcript read as the console prints them, a planted secret appears nowhere, and the tail pauses | `5.1`–`5.4`, `5.8`, `8.3` | `developer` (A) | `W1b` | row sets equal `views.runs_text`/`status_lines`/`history_text`; the four slugs `200` and the other three `orchestration_*` `404`; a sentinel planted **through the writer** absent from `/transcript`, `?raw=1`, `?last=1` **with a positive control** (non-empty body, benign marker, `***REDACTED***` present); one `aria-live` region and one `<button aria-pressed>`; `mcp.read_tool(store, name, args)` public, no route names a `_`-prefixed function | seeded sentinel → both views clean; `GET /api/mcp/orchestration_agents_detect` → 404 |
| **`W3`** | Every open question is on the page, numbered, at most one endorsed, and cannot be answered there | `6.1`–`6.5` | `developer` (A) | `W2` | exactly one literal ` (recommended)` **or none**; DOM text after unescape equals the `questions` block; no answer control and no `/api/hub` on any page or asset; OD report rows equal the register projection; the phase equals the console's status line verbatim and is non-editable | seeded OD → panel `Q1/1` with one marker; unendorsed fixture → zero markers |
| **`W4`** | The eleven profiles and their gatekeeping dimension are readable and the pin banner tells the truth | `7.1`, `7.2`, `7.4`, `7.5` | `developer` (B) | `W2` | id set equals `agents/*.md` (**11**); `operator_delegate` renders `none — operator proxy`; body equals the file bytes; a perturbed **copy** of `old_spec/acpgen_and_monitor.spec` renders `pin: moved (re-pin required)`; no `POST` under `/api/profiles`; `git status --porcelain -- agents/ spec/ old_spec/` empty after a page walk | 11 rows, one without a dimension; perturb the copy, reload |
| **`W5`** | A machine consumer reads status, questions and jobs over REST, and the reads write nothing | `5.9`, `10.1`, `10.2`, `10.4`, `10.5`, `10.6`, `10.7` | `developer` (A) | `W3` | counts equal the console verbs; one masked stderr line per call and the `audit` row count unchanged; every hub route is GET; `POST /api/hub/tokens` and `POST /api/tokens` → `404`; no GET body matches `[0-9a-f]{64}` | `curl` the three reads → equal `list`/`questions`/`show` output |
| **`W6`** | Write actions exist and are visibly governed: without the service nothing changes and the page says so; with it, one rotation happens exactly once | `14.1`, `14.2`, `14.3`, `8.1`, `8.2`, `8.6`, `5.7`, `4.3` (opener limb), `9.1` | `developer` (C) | `W1b`, `W2` | bridge is the only writable opener, one `Store` per mutation in `try/finally`, `worker_lock(run_id)` on each action, no `signal`/`os.kill`/`control.*`; audit row + mutation + token spend commit together (an injected failure leaves neither); service absent → every mutating route `503`, one sanitized `Error: ` line, store byte-identical; rotation: dry run at `--max-bytes 1` moves no byte, live rotation `409` while any run is unpaused, the by-stem skip probed with two attempts sharing a stem; token 32 random bytes, `hmac.compare_digest`, never rendered, mode measured and **not claimed** as a control | `og2-w6`: mint, rotate dry-run, rotate live, stop the service → 503 |
| **`W7`** | The operator launches a flow on a `spec/` file from the page, after a confirmation, and exactly one run appears | `11.1`, `11.2`, `11.3`, `11.4` | `developer` (C) | `W6` | child argv `[python, -m, orchestration, start, <abs path>, --phase, dev\|prod, --no-deliver]`, `stdin=DEVNULL`, `env=minimal_env()`, run id from the first stdout line; two clicks → `runs` +1; a path outside `spec/` → one `Error: ` line, no run; `test_orchestration_no_stdin` green | temp workspace → launch `spec/orchestrator_gui.md`, then `orchestration status <id>` → phase `dev` |
| **`W8`** | Seven provider cards and the Ollama card render the host's state, with the key area limited to the constant masked form and no key control | `12.1`–`12.3`, `12.7`, `13.1` (state half), `13.2`, `13.3` (confirmations), `13.4` (selection rule), `13.5`, `8.7` | `developer` (B) | `W6` | seven cards in fixed order, Codex card carries no key field; a stored key renders `***REDACTED***` and no suffix of length ≥ 4 appears in any response, log line, audit row, store byte or tracked file; no `type="password"`, no control matching `/replace\|save\|remove/i`; the model list is identical before and after a Stop; a text-only model cannot be selected for a run; usage probes render the `not in this build` row | seeded state → seven cards, Stop keeps the models listed |
| **`W10`** | The cycle's record exists and reads true | docs | `documentalist` (+ `product_designer` for the registration) | `W1a`…`W8` | the task note revised section by section per §6.1; the OD report folded in with its marker; the CHANGELOG notice amended (both `bf2a923` and `0337b35`) with its guard; the correction sweep one commit; the `gui-root.md` extension in the same commit as the page; `docs/design/README.md` re-measured; `test_design_asbuilt`, `test_design_checklist`, `test_release_docs`, `test_spec_blob_pin` green | one commit per increment; the note's commands run as printed |

**Dependency graph.** `T1 → T2a → T2b → W1a → W1b → W2`; `W2 → {W3, W4, W6}`; `W3 → W5`; `W6 → {W7, W8}`; `{W1a…W8} → W10`; `W8 → T3`. Layers: `L3 {W3 ∥ W4}` → `L4 {W5 ∥ W6}` → `L5 {W7 ∥ W8}` → `L6 W10` → `L7 T3`.

**Folds, and what must not fold.** `W4` into `W2`, `W5` into `W3`, and `W9` into `W8` are available without changing an id or a `Covers` cell. `W1a+W1b`, `W2+W3`, `W6+W7` and the specification acts must **not** fold: each carries a refusal that is only provable in isolation.

### 5.3 File ownership (disjoint, for parallel writers)

| Lane | Paths |
| --- | --- |
| **A** | `orchestration/web/{__init__,server,gate,views_json}.py`, `web/assets/{index.html,app.css,app.js}`, `orchestration/__main__.py` (the `web` subparser) |
| **B** | `orchestration/web/reader.py`, the profiles and provider/Ollama pages |
| **C** | `orchestration/bridge.py`, `orchestration/web/client.py` |
| **D** | `tests/test_web_*.py`, `tests/test_bridge_service.py`, `tests/test_orchestration_module_manifest.py`, `tests/support/seed_orchestration.py` |

One writer each, serialised: `orchestration/pins.py` (`developer`), `orchestration/views.py` (one extraction, `W1b`), `orchestration/mcp.py` (`read_tool(store, name, args)`), `orchestration/delivery.py` (untouched literal), `tests/test_spec_blob_pin.py`, `tests/test_static_scans.py` (**at `W1b`, not `T2b`**), `tests/test_spec_truthup.py` (three registers, in `T2a`'s landing). Documentation carriers, one writer each: the run decisions carrier and the task note and the CHANGELOG and the design pin (`documentalist`), the `gui-root.md` extension (`product_designer`), Part A §20/§22 and `T3` (`spec_specialist`).

---

## 6. Documentation owed

### 6.1 The task note, `docs/tasks/orchestrator-gui.md`

Extended, never forked. Sections that are now false and the correction each owes: §1 ("the spec is absent") → restored at `0337b35`, `2f38e053…`, draft not in force, and the authority pair `6a43e5a8…`/3753 at `old_spec/…` with pin `09a9e73`; §1's "re-entry plan v8" → superseded by this plan; §4's vacuous `git grep` count → replaced by a count with a subject; §6's four-write chain → five writes; §7's OD rows → the three answers with provenance, history kept; §8's "ten block codes under `spec/`" → **0** under `spec/`, 10 under `old_spec/`; §10's five evidence rows and `Ran 1566` → `Ran 1569 OK (skipped=11)` and guard `Ran 231`; Annex A → the new pair and verdict. Annex A's verdict is marked superseded, never deleted.

### 6.2 The rest

| Document | Path | Writer | Travels with |
| --- | --- | --- | --- |
| Run decisions carrier | `docs/tasks/run-174c396c2829-decisions.md` | `documentalist` | **this step** owns the skeleton; extended at each implement landing |
| CHANGELOG notice amendment + entry | `CHANGELOG.md` | `documentalist` | the implement commit that proves the capability, with its guard |
| Task-note revision | `docs/tasks/orchestrator-gui.md` | `documentalist` | the record commit |
| Design registration | `docs/design/as-built/gui-root.md` (extension) | `product_designer` | **the commit that lands the page** |
| Design pin re-measure | `docs/design/README.md` | `documentalist` | the commit that next touches it |
| Correction sweep (41 carriers) | `docs/…`, `README.md`, `AGENTS.md`, `agents/…` | `documentalist` | **one** documentation commit after the last `spec/` write |
| Release document | none this cycle | `documentalist` | only at a version cut (`v2.4.0.md` if the `Version` row moves) |

---

## 7. Decisions taken

| # | Decision | Determining rule or role |
| --- | --- | --- |
| `D-01` | `T1` → `T2a` → `T2b` → the increments → `T3`; no increment writes under `spec/` or `old_spec/`; a gate row per spec write at its own blob | `AGENTS.md` "Pin findings into the requirements before review"; rule 11; `OG3-TL-10`, `OG3-SS-10` |
| `D-02` | Two roles on one host: a read process that opens the store read-only, and a write service that is the only writable opener; no single-process shortcut | rule 1; `OG3-AR-01`, `OG3-DBA-01` |
| `D-03` | The channel stays one `AF_UNIX` socket at a declared host path, never TCP; only the container limbs are deferred | rule 1; `OG3-AR-02` |
| `D-04` | Key area: **zero characters**, constant masked form, no control; `12.3` replaced in full; the host command inert | rule 2; `OG3-ITSO-11` |
| `D-05` | No served route mints, extends, lists or consumes a token; the capability token is minted by the console, held and spent by the service, never rendered | rule 2; `OG3-ITSO-11`, `OG3-AR-03` |
| `D-06` | Store gate: `ENFORCED`/`DEGRADED`/`UNMEASURED`, presence ordered before the verdict, fail closed; the opt-in admits **only** the literal `1` and **only** `DEGRADED`, refuses before bind, one `WARNING`, refused when containerised, never lifting `UNMEASURED` or the `0600`-at-write refusal | rule 2; operator answer 3; `OG3-ITSO-07`, `OG3-DBA-05` |
| `D-07` | `5.5`, `5.6`, `7.3`, `10.3` struck at `T1`; the run control is the console's `issue-token` | rule 2 + rule 3; `OD-7` |
| `D-08` | Reads go through a new read-only opener exposing **nine** names plus `transcript_path`, `mode=ro`, `query_only`, `busy_timeout` 250 ms, no create/lock/recovery, journal `delete` or refuse, `application_id` verified; every call with `recover=False` | rule 1 + DBA; `OG3-AR-07`, `OG3-DBA-03` |
| `D-09` | `orchestration/pins.py` holds the **measured pins** and `measure(path)`/`verdict(path)`; the `AUTHORITY_SPEC_PATH` literal stays in `delivery.py` (Part B §20.1 `V4`); no served module imports `delivery` | `OG3-DEV-06`, supersedes `D-11` of the previous record |
| `D-10` | The MCP mirror is the four literal slugs `runs_list`, `status`, `show`, `transcript`; never `TOOLS − MUTATING`; `read_tool(store, name, args)` | rule 1; `OG3-AR-08`, `OG3-TS-03`, `OG3-DEV-07` |
| `D-11` | `R-OG-4.2` keeps its `ORCHESTRATOR_GUI_BIND` refusal, read once before bind, only to refuse, never echoed; `HOST_ADDRESS` is a module literal; no other environment value sets an address | `OG3-AN-03`, `OG3-TS-04`, `OG3-DEV-03` |
| `D-12` | The `web` action returns before `Store(`; `pins.py` is the first code byte at `T2b`; `tests/test_static_scans.py` changes at `W1b`, not `T2b` | `OG3-DEV-04/05`, `OG3-SS-06` |
| `D-13` | `T2` has twelve loci; §22's heading starts with no declared prefix; no component-version bump at `T2a`; `V4`'s value cell is corrected in place | `OG3-SS-03/04/05`, `OG3-DEV-08/09` |
| `D-14` | `W9` folds into `W8`; `W1a`/`W1b`, `W2`/`W3`, `W6`/`W7` and the spec acts do not | `OG3-AN-08` |
| `D-15` | The start banner is two ASCII lines naming the bound loopback port; the container is named once, in the deferral region, with `RS-01` | rule 3; `OG3-PD-01/02` |
| `D-16` | Two CSP literals, never harmonised: the console's delivered literal is byte-compared on every response; `acpgen gui` keeps its own | rule 2 + rule 3; `OG3-PD-09`, `OG3-ITSO-11` |
| `D-17` | The design registration is an extension of `docs/design/as-built/gui-root.md` in the same commit as the page; six `surface:` markers, eight as-built pages | `OG3-PD-10`, `OG3-DOC-06` |
| `D-18` | The gate corpus is **nine** fixtures; `ENFORCED` is unreachable on `nt`, so the opt-in is this host's standing mode and `DEGRADED` is the honest verdict | `OG3-DBA-05`, `OG3-DBA-02` |
| `D-19` | Rotation: no default `max_bytes` in a check, the `409`-while-unpaused refusal is **new service work**, the by-stem skip is probed, and no route deletes or prunes a transcript | `OG3-DBA-06/07`, `OG3-TS-07` |
| `D-20` | Orchestration fixtures seed through a new `tests/support/seed_orchestration.py` driving `orchestration.state.Store`; never raw SQL, never the `achat` seeder | `OG3-DBA-09`, `OG3-TS-08` |
| `D-21` | A UI-launched run passes `--no-deliver` unless delivery is named in the same confirmation | rule 1; `OG3-AR-06` |
| `D-22` | The acceptance matrix is a partition re-cut at each blob: **32/4/1/3/9 = 49** today, **47/7/1/3/5 = 63** at `T1` | `OG3-TS-01/02` |
| `D-23` | The refusal matrix is numbered `R1`…`R22` and lives in §10.2 | `OG3-TS-05/06/07` |
| `D-24` | Plan artefacts for this run are **new** files (`-v3-plan.md`, `-v3-contributions.md`); the `v2-*` and `reentry`/`remediation` records stay readable as history and are not rewritten | `OG3-DOC-05`, over the `v21` naming |
| `D-25` | The task note is extended, never forked; a plan-only landing owes **no** CHANGELOG entry, and the CHANGELOG notice is amended at `W10` with its guard | `OG3-DOC-03`, `OG3-DOC-05` |
| `D-26` | The sweep landed: the correction-notice treatment is owed by `W10` as **one** commit; both stash entries stay in place, cited by SHA, and are never popped | `OG3-DOC-02/08`, `OG3-TL-03` |
| `D-27` | The component version moves to **v2.1** at `T1`; every "v2.0" mention in the plan and the note is realigned | `OD-9` |
| `D-28` | This plan is prepared under rule 10: it records `WITHHELD` verdicts and findings as reservations with owners and reopen conditions, and claims no gate green | rule 10, §21 preamble, `S1-29` |

---

## 8. Reservations (dev-phase bypasses)

Every row is a written reservation with an owner and a reopen condition and lives, for this run, in `docs/tasks/run-174c396c2829-decisions.md`. None lifts a critical finding, and none is a security acceptance signed on the operator's behalf.

| # | What is bypassed, and why | Owner | Reopen condition |
| --- | --- | --- | --- |
| `RS-01` | The image, compose, healthcheck and SIGTERM limbs (`4.1`, `4.2` publication, `4.4`, the container limbs of `4.3`/`4.8`/`4.10`/`14.5`) are out of this cycle by operator answer 1, not by a measured exception | `itso` + `developer` | the next cycle's digest-pinned image with its scan record |
| `RS-02` | `0600`/`0700` evidence is unobtainable on this 9p mount (root `0777`, files `0666`, `chmod` inert); the rule binds, the observation waits. Mode is therefore **not** a control this cycle | `developer` + `itso` | the first landing on a mode-honouring host, or any non-loopback publication |
| `RS-03` | `4.4`'s clean SIGTERM is unobservable on this interpreter (`BLK-SIGTERM`: `os.kill` raises `WinError 5`, `terminate()` never enters the handler) | `tester` | a platform where delivery is observable |
| `RS-04` | Rendered-pixel criteria stay `blocked (BLK-WEB-RENDER)`; structure, labels, focus order and no-meaning-by-colour are asserted in-process | `product_designer` | the first measurement of a rendered surface |
| `RS-05` | No seventh `surface:` marker and no ninth as-built page can exist this cycle; the console's intent lives in the `gui-root.md` extension and §22 | `product_designer` | the first rendered surface of its own |
| `RS-06` | Provider usage percentages, the "Test" button, Ollama download/uninstall and a real stop/start (`12.4`–`12.6`, `13.3`, `13.4`, `13.1` control) are **refused**, and the no-egress rule binds any landing that implements them | `developer` | the increment that cuts a usage or Measure/Test action |
| `RS-07` | The hub boundary has no identity, issuance or transport model; the reads are projections and the answer route is struck | `architect` + `developer` | any proposal of a hub token route or an out-of-process answer transport |
| `RS-08` | The design registry's own pin is stale (`0794e92`/2907 against 3753) and the responsive-contrast rows are declared, not verified | `documentalist` | the commit that next touches `docs/design/README.md` |
| `RS-09` | **Closed as an event**: the interpreter lift is paid at CPython 3.14.10 (full suite `Ran 1569 OK (skipped=11)`), so the Critical in range no longer blocks. The WSL interpreters (`3.11.16`, `3.14.4`) stay in range or unmeasured and are never cited as evidence | `tester` | any landing measured under a WSL interpreter |
| `RS-10` | The write service's container-reachability limb is untestable without an image; the clause binds, the observation waits | `architect` + `itso` | the first landing of an image |
| `RS-11` | Residual in-range identifiers with no fix: `sqlite3` 3.50.4 (6.8 Medium), `setuptools` 84.2.1 (5.7 Medium), `pip` 26.2.1 (7.8 High, disputed, no fix). `R-A-34`'s six-source record for this blob is **owed**, so `R-A-36`'s fail-closed default would put every identifier in range | `itso` | one row per source and per identifier at the landed blob, or the operator's six-field acceptance for the pip High |
| `RS-12` | The two stash entries (`337f3c9`, `a13c4ac`) stay in place and are never popped; `a13c4ac` duplicates work that landed as `09a9e73` | `team_lead` | `git stash list` no longer naming them, or the operator's recorded authorisation to drop |
| `RS-13` | Rule 11's trigger and `R-A-30` are worded for files "under `spec/`", and the authority now lives outside it; this plan reads both as *the spec set* (`spec/` ∪ `old_spec/`) | `team_lead` | the operator wants `prod` standing or an `AGENTS.md` wording change |

---

## 9. Gates of record

No gate is green, and this plan claims none. Under rule 10 each verdict is a reservation (§8), not a stop.

| Gate | Verdict, and on what | What closes it |
| --- | --- | --- |
| **spec** (`spec_specialist`) | *accept with conditions* on this plan; **rule 11's pass is owed and taken at `2f38e053…`** because `09a9e73` wrote under `spec/` | `T1` and `T2b`, with a gate row at each new blob |
| **ITSO** | **`WITHHELD` at `6a43e5a8…`/3753** — the blob moved (`bc5dcca` touched the security clause set, `09a9e73` moved the file), so no earlier verdict carries over; it gates **landing**, per `R-A-33`/`S1-29` in `prod` only | the verdict re-issued at each new blob; `RS-11`'s record written or accepted |
| **design** (`product_designer`) | *accept with conditions*: the two-line banner, the single deferral line, the two banner states, the four phase values, the CSP literal, the confirmation pattern, the `gui-root.md` extension's eight content items, eleven checklist rows re-identified | `T1`'s clause set, `W1b`, `W8`, `W10` |
| **verification** (`tester`) | *accept with conditions*: the partition re-cut documented (49 → 63), the retargeted refusals `R1`–`R4`/`R7`, `R18`–`R22` added, the seeder owed, the six-field protocol | §10, `W1a`…`W8` |
| **documentation** (`documentalist`) | *accept with conditions*: the carrier exists at this step, the correction sweep is owed at `W10`, the CHANGELOG notice is amended with its guard, the design pin re-measured | `W10`, `T3` |
| **data** (`dba_dwh_specialist`) | *accept with conditions*: the `application_id` check, `recover=False`, the nine-fixture corpus, the rotation refusal as new work, the seeder; **no migration owed**, no DWH coupling (0 files) | `W1a`, `W6` |
| **architecture** (`architect`) | *accept with conditions*: nine reader names, the four slugs, the `pins.py`/`V4` settlement, the `web`-returns-before-`Store` rule, the heading-prefix trap | `T1`, `W1a`, `W1b` |
| **lead** (`team_lead`) | *accept with conditions*: rule 11 engaged and honoured, `RS-08`/`RS-09` re-based, the carrier named, no OD open, artefacts named `v3` | the console's approval act |

---

## 10. Verification

### 10.1 The acceptance partition

Over the **current 49** items: **32** wholly executable offline, **4** with one blocked limb (`4.2` publication, `4.3` mount, `8.3` `0600`, `13.1` stop/start), **1** host observation (`13.2`: `127.0.0.1:11434` open, `172.27.229.64` and `172.17.0.1` closed), **3** blocked with a code (`4.1` `BLK-IMAGE-PULL`, `4.4` `BLK-SIGTERM`+`BLK-IMAGE-PULL`, `4.5` `BLK-WEB-RENDER`), **9** refused with a runnable negative (`5.5`, `5.6`, `7.3`, `10.3`, `12.4`, `12.5`, `12.6`, `13.3`, `13.4`). `32+4+1+3+9 = 49`. **No id changes class because the container left or the interpreter was lifted**: the lift changes the admissibility of counts, not classes.

At `T1` the matrix is re-cut over **63** items as **47 / 7 / 1 / 3 / 5 = 63**: four ids retire, eighteen are added (three of them one-blocked-limb: `4.8`, `4.10`, `14.5`), forty-five keep their row (one, `12.3`, with a new carrier), and the refused set falls from nine to five. The re-cut is a condition of `T1`, not of this step.

### 10.2 The refusal matrix

`R1` absent token → `403` at the service socket · `R2` expired token → `403` · `R3` reused token → `403` · `R4` cross-origin POST with a valid gesture → `403` · `R5` foreign `Host` → `403` · `R6` absent `Host`/`Origin` → `403`, generic body, before routing · `R7` non-loopback bind → exit 1, one `Error: ` line, **no socket**, with a loopback positive control (the publication half is `RS-01`) · `R8` write service absent → `503`, store byte-identical · `R9` a key character, or any suffix of length ≥ 4, in any response, log, audit row, store byte or tracked file → absent · `R10` a second socket module or unallowlisted network import (`urllib` included) → scan red · `R11` unknown run or step → `404` · `R12` wrong method → `405` with `Allow: HEAD, GET` asserted exactly · `R13` a mutating MCP name or a minting route → `404`, not `405` · `R14` `raw`/`last` unredacted → absent, `***REDACTED***` present · `R15` a store needing a migration → `503`, sha256 unchanged · `R16` a full read crawl leaves the store and the transcripts byte-identical · `R17` a torn transcript line → rendered, no crash · `R18` degraded or `UNMEASURED` store → refuse before bind; the literal `1` admits `DEGRADED` only, one `WARNING` · `R19` `application_id` ≠ `0x41434F52` → `503` · `R20` rotation while a run is unpaused → `409` · `R21` a rotation check without an explicit `max_bytes` → void, not green · `R22` `ORCHESTRATOR_GUI_ALLOW_DEGRADED_STORE` set to anything but `1` → refused.

The most gameable check is `W2`'s redaction assertion: "the secret is absent" passes when the route serves nothing. The guard is a positive control inside the same response — non-empty body, a benign marker, and at least one `***REDACTED***`.

### 10.3 Protocol

A count is admissible only with its **six fields** — interpreter, cwd, commit, collected set, skip **set**, exit status — and only from a Windows-path worktree. Fixtures seed through the product writer into an explicit absolute temporary root; the live store is never opened read-write and never defaulted to `Path.cwd()`.

---

## 11. Each role: contribution, no impact, or availability

| Role | Contribution of this plan step | Verdict |
| --- | --- | --- |
| `team_lead` | The routing (W0 spec pass, then three waves), the re-base findings `OG3-TL-01`…`-12`: the component blob moved so rule 11 is engaged, the dead authority triple, `RS-08` closed as an event and re-keyed by SHA, the carrier rule 10 needs, the container limb set re-based on the operator answer, `RS-09` re-measured, the architect's channel ruling required, no OD open so no delegate seat, gate row per spec write, `v3` artefacts | proposes; the console approves |
| `analyst` | The order and the first preview (`W1b`, with `W1a` as preview 0), the two orphan `Covers` cells (`4.6`, `8.2`), the `4.2` strike reversal, the folds and the folds forbidden, the two proofs a person can follow | accept with conditions |
| `spec_specialist` | The three acts re-anchored, the `T1` predicate corrected (keyword limb false; `Part B §20.1 V1`), the `T2` twelfth locus and the citation sweep, the three test registers, `test_static_scans` deferred to `W1b`, the narrowed ownership universe, the rule 11 / `R-A-30` reading | accept with conditions |
| `architect` | The nine reader names, the four slugs, the channel and token custody on a host, `pins.py` and `V4`, the `web`-returns-before-`Store` trap, the heading-prefix trap, the frozen contracts, the eight modules | accept with conditions |
| `itso` | The lift paid with residuals (`OG3-ITSO-01/02`), the void-at-new-blob verdict, the landing set under a `prod`-only gate, the opt-in's exact enforcement, the handler hardening, token custody by containment, the never-committed list, nine reservations | accept with conditions; `WITHHELD` at the blob, gating landing in `prod` |
| `dba_dwh_specialist` | The store re-measured, the `application_id` and `recover=False` refusals, the nine-fixture corpus, `ENFORCED` unreachable on `nt`, rotation's default as a no-op and its missing `409`, the orphan transcripts, the seeder, **no DWH impact** measured | accept with conditions |
| `developer` | The eight modules and no ninth, `views.py` as a single writer, the bind-refusal shape, the `Store`-before-dispatch trap, the scan allowlist, `pins.py`, four slugs, the manifest test, the landing effort and the stopping rule | accept with conditions |
| `product_designer` | The interface **is** in scope: the two-line banner, the one deferral line, two banner states, four phase values, the CSP literal, the confirmation pattern, the poll with a real pause, the `gui-root.md` extension's eight items, eleven checklist rows, the in-process accessibility set | accept with conditions; no conformance claim |
| `tester` | The partition re-cut (49 → 63), the 22-row refusal matrix, the retargeted token refusals, `R18`–`R22`, the seeder, the six-field protocol, what this host cannot measure, the gameable check and its guard | accept with conditions |
| `documentalist` | The task note's false sections with their corrections, the CHANGELOG contradiction and its blind guard, the 41-carrier correction sweep, the design pin at 846 lines stale, the stash cited by SHA, the document/writer/commit table, the `v3` naming | accept with conditions |
| `operator_delegate` | **No seat this run**: no OD is open. The three questions the previous review returned were answered by the operator itself, whose answers are binding | n/a |
| *Unavailable* | **None.** Nested delegation is not available to `team_lead` in this client, so its assignments were dispatched from the primary thread in three waves: `{team_lead, analyst, spec_specialist, architect, itso}` → `{dba_dwh_specialist, developer, product_designer}` → `{tester, documentalist}`, each wave's findings feeding the next | — |

**Required-role gap: none.** The design seat carried a measured impact, not a no-impact statement, because the task ships a user interface and a CLI interaction.

---

## 12. Les décisions — rapport de suivi, « à déterminer avant la prochaine exécution »

**Rien n'est renvoyé au pupitre.** Vos trois réponses sont appliquées et lient ce plan : la moitié conteneur hors du cycle (l'image au cycle suivant), l'interpréteur porté à `3.14.10` (`Ran 1569 OK`, `skipped=11`), l'opt-in magasin dégradé conservé aux conditions de l'ITSO. Aucune décision opérateur (OD) n'est ouverte : les quinze précédentes restent acquises, et aucun délégué n'a siégé. Aucune acceptation de sécurité n'est signée en votre nom.

| Id | Question | Réponse appliquée | Règle ou rôle |
| --- | --- | --- | --- |
| `OD-1`–`OD-3` | vos trois points ouverts | conteneur hors cycle ; amendement de la Part A par la porte normale ; **aucun caractère** de clé | vous, puis l'ITSO (règle 2) |
| `OD-4`…`OD-15` | les douze décisions du cycle précédent | inchangées, chacune `auto (recommended, <rôle>)` | règle 6 |
| — | aucune nouvelle question | le plan prend l'option réversible la plus prudente et la consigne (§8) | règle 10 |

**Ce qui reste au pupitre, et rien d'autre :** l'**approbation de ce plan**, acte de la console. Puis, en fin de cycle, la signature du document de version et l'autorisation de publication de la branche de version, si un cycle de version est ouvert.

---

## 13. What this plan does not claim

No gate is green, no acceptance check is `Pass`, and no count is claimed outside the guard set measured at `61122b2` (eleven modules, `Ran 231`, `OK`, CPython 3.14.10, `sqlite3` 3.50.4, cwd `tests/`, skip ∅). No full-suite result is claimed by this step: `Ran 1569 OK (skipped=11)` is the operator's measurement at `3.14.10` and is recorded as input, not re-measured here. No rendered surface, no POSIX mode, no SIGTERM delivery, no image and no provider probe is claimed.

Files written by this step: this plan, [`orchestrator-gui-v3-contributions.md`](orchestrator-gui-v3-contributions.md), and `docs/tasks/run-174c396c2829-decisions.md`. Nothing under `spec/`, `old_spec/`, `orchestration/`, `acpgen/`, `achat/`, `tests/`, `agents/`, `docs/design/` or `pyproject.toml` was written; the CHANGELOG is left to its owner; both stash entries are untouched; no secret is committed.
