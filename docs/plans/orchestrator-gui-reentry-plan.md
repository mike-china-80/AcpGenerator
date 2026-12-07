# Proposed plan — orchestrator GUI re-entry (revision v5, plan step)

| Key | Value |
| --- | --- |
| Status | **Proposed plan, prepared read-only by the plan step.** Submitted for the console's approval; the console owns approval and the step transition. It is approvable as a **staging plan**, not as a completed deliverable: see §8.3. |
| Request | The operator request "Orchestrator GUI — miroir lisible par un humain (français)", i.e. `spec/orchestrator_gui.fr.md`. It names `spec/orchestrator_gui.spec` as "l'unique autorité"; **that file is absent** — withdrawn at `bf2a923` (record: [`docs/tasks/acpgen-v2.3.0-release-cut.md`](../tasks/acpgen-v2.3.0-release-cut.md) §2.9). |
| Base | `175c75bbcfe27801527ff21ddf13d11a0ad53143`, branch `task/acpgen-v2.3.0`. The step opened at `5956875`; a concurrent run committed four times during it (`a258dc7`, `5ef03cf`, `b82def9`, `175c75b`) and holds ten uncommitted paths. Every figure below was measured at the SHA named beside it. |
| Authority pin | `spec/acpgen_and_monitor.spec` — `sha256` `2df8299c6e7de436aaf2ddd41203d0826e6f9564e8c9a5198dff48daa55c27dd`, **3304** lines, identical at `623152e`, `5956875`, `a258dc7`, `5ef03cf` and `175c75b`. The **immediately previous** pin is `ce646b64…` / 3298 (`e24f168`); `5364a72a…` / 3251 is two pins back. |
| Consultations | Nine independent sessions plus the Project Lead, in three waves: wave 1 `analyst`, `architect`, `spec_specialist`; wave 2 `dba_dwh_specialist`, `itso`, `developer`; wave 3 `tester`, `documentalist`, `product_designer`. Record: [`orchestrator-gui-reentry-contributions.md`](orchestrator-gui-reentry-contributions.md) Part B. |
| Review mode | read-only. This step wrote no file under `spec/`, `orchestration/`, `acpgen/`, `achat/`, `tests/`, `docs/design/` or `pyproject.toml`, and none of the ten paths a concurrent run holds. |
| Language | Committed content is English (`AGENTS.md`, "Language"); the operator decisions in §3.2 are French. |

---

## 0. What this step changed (v4 → v5)

v4 was a reviewed plan. Nine fresh consultations re-measured it at HEAD and eleven of its load-bearing claims did not survive; the rest did and is carried.

| # | v4 said | v5 says |
| --- | --- | --- |
| 1 | "No seeded store exists and the `runs` table is empty", so status/show/transcript stay **blocked** | **Retracted.** A `mode=ro` connection returns `runs 8`, `steps 48`, `attempts 26`, `agents 16`, `tokens 0`; the store has been populated for the whole task. The read path is measurable today. |
| 2 | "Clone `ReadStore` (`achat/monitoring/state.py:303-320`)" as the reader's contract | **Refuted.** That reader raises *"the state database carries no identity"* on this store (`application_id 0`, `user_version 0`). Only its **connect protocol** is reusable; the identity check must be replaced by a fingerprint the new reader measures itself (`R-A-26`). |
| 3 | The projection is side-effect free | **Refuted.** `views.status_lines` defaults `recover=True` and calls `store.lock()` + `store.recover()` (`views.py:81-88`); `lock()` **creates** a per-run lock file and the directory already holds 24. `recover=False` is a per-call invariant, not a package rule. |
| 4 | "One masker" | **Sharpened.** Three maskers ship (`orchestration/transcripts.py:67`, `achat/monitoring/redact.py:15`, `acpgen/log.py:27`); only the first is bound to `§16.8 R-A-03`. The clause is "no fourth implementation, and mask through the bound one". |
| 5 | New register table "deleted inside `drop_run`'s transaction **or** `ON DELETE CASCADE`" | **Refuted.** Cascade is a no-op on any connection with `PRAGMA foreign_keys = OFF` (a bare connection measures `0`) and an `IntegrityError` with it on: the explicit delete is mandatory, cascade is defence in depth (`R-A-25`). |
| 6 | I3 as one increment owning four files | **Split.** `I3a` (table, renderer, verb) and `I3b` (the `recommended` producer, masking at write, the writer-side identity stamp). The stamp is a writer obligation no v4 file list named. |
| 7 | `I6` — "a hub delivers one answer, once" | **Withdrawn this cycle.** No lawful transport to the single writer and no consumer: the streaming tokens are consumed inside `Store.write()`, `V12` forbids a form, `V14` forbids a route reaching a command, and under `--no-stdin` the run exits before an answer could arrive. |
| 8 | The scope amendment is `§2` + `§4` | **Insufficient.** `V10` (no `POST` path), `V12` (no form) and `V15` (`acpgen/gui.py` is the **single** network importer) must move **in the same blob**, or the shift lands against text that still forbids it (`ARC-01`). |
| 9 | The `§2` amendment needs a route table | True, and it also needs the **transport**: no `orchweb` route may construct `Store` or consume a token (`ARC-04`). |
| 10 | Six increments need no authority write | **Eight.** `I0`, `I1a`, `I1b`, `I1c`, `I2a`, `I3a`, `I3b` — and `I7`, the end-of-run authority documentation `AGENTS.md` mandates, which no v4 increment carried and which is a **second** authority write. |
| 11 | Four operator decisions | **Three** (`OD-1`, `OD-2`, `OD-3`), none of them carrying a `recommended` option, because each is one only a named human may answer (§3.2). The provider/Ollama question is withdrawn: the plan defers them by rule. |
| 12 | Checks run as `PY -m unittest tests.<module>` from the root | **Refuted as a convention.** 17 modules fail that way (`ModuleNotFoundError: No module named 'support'`) and a batch passes only because an earlier module repairs `sys.path`. Every check names its working directory (§6). |
| 13 | The request is one text | **Refuted.** The French mirror is a **superset** of the English one: three elements exist only in French — the `--phase` block (shipped and normative), a decisions log in `/docs/<spec_name>.spec`, and an "Olloma: docker traffic monitoring and inspect" line (§2.4). |
| 14 | Line-anchored citation repair (`after :17`, `after :25`; `:415-420`; `:692-706`) | **Withdrawn.** The file those anchors name is edited by a concurrent run; anchors are by **content** only, per the re-pin procedure. |

---

## 1. Measurements this plan rests on

`PY` = `./.venv/Scripts/python.exe -B` (3.14.7). `cd tests && PY -m unittest …` is the only unittest form used (§6).

| Measurement | Command | Value |
| --- | --- | --- |
| Base | `git rev-parse HEAD` | `175c75b…`; tree carries ten paths of a concurrent run |
| Named authority absent | `git ls-tree --name-only HEAD spec/ \| grep -c orchestrator_gui.spec` | `0` |
| Withdrawal | `git log --oneline -1 -- spec/orchestrator_gui.spec` | `bf2a923` |
| Authority pin | `git show HEAD:spec/acpgen_and_monitor.spec \| sha256sum`; `\| wc -l` | `2df8299c…` / `3304`, unchanged at four intermediate commits |
| Part A excludes a web surface | `grep -n "A web interface\|no sockets, no network listener"` | `:282` and `:284` (Part A §2 spans `:282-284`) |
| Part A §2 vs Part B §2 | `grep -n '^## 2\. Scope'` | two: `:250` (A) and `:2114` (B) — every citation names its part |
| Part B control set | `grep -n '\*\*V[0-9]'` | `V7 :2984`, `V8 :2989`, `V9 :2994`, `V10 :3000`, `V11 :3005`, `V12 :3010`, `V13 :3017`, `V14 :3020`, `V15 :3025` |
| `V15` names one importer | `sed -n 3025,3029p` | "`acpgen/gui.py` is the **single** module that may import `http.server`, `socket`, `socketserver` or `ssl`" |
| `--no-stdin` has no home | `grep -c no-stdin spec/acpgen_and_monitor.spec` | `0` |
| Part A §11 headings | `grep -c '^### 11\.'` | `4` (`:937`, `:983`, `:1103`, `:1132`) — the count is asserted |
| `§11.2` is a declared security heading | `grep -n '"11.2"' tests/test_spec_blob_pin.py` | `:112` |
| Free requirement IDs | `grep -o 'R-A-[0-9]*' spec/acpgen_and_monitor.spec \| sort -u` | `R-A-01`…`R-A-15` |
| New IDs redden tests | `sed -n 467p tests/test_spec_truthup.py`; `:85-103`; `:645-649` | `range(1, 16)`; `AMENDED_BLOCKS`; asserts `4` |
| Dead `R-OG` IDs | `git show bf2a923^:spec/orchestrator_gui.spec \| grep -oE 'R-OG-[0-9]+(\.[0-9]+)*' \| sort -u \| wc -l` | `41` unique (63 occurrences, 7 sections); `0` in the authority |
| `orchestration/` may not open a socket | `sed -n 80,81p tests/test_static_scans.py` | `_scanned("orchestration", NETWORK_MODULES) == set()` |
| Wheel confine | `grep -n include pyproject.toml` | `:26 include = ["acpgen*", "achat*"]` |
| Store is populated | `sqlite3 file:.acp-orchestrator/state.sqlite3?mode=ro` | `runs 8`, `steps 48`, `attempts 26`, `agents 16`, `tokens 0`, `sandboxes 0`, `run_env 0` |
| Store identity | same connection | `journal_mode delete`, `application_id 0`, `user_version 0` |
| Store modes | `stat -c '%a'` | directory `777`, `state.sqlite3` `777`; `state.py:65-75` chmods inside `except OSError: pass` |
| Lock files | `ls .acp-orchestrator/*.lock \| wc -l` | `24` (`worker_lock`, `state.py:44-59`); `drop_run` never unlinks them |
| Transcripts | `ls -d .acp-orchestrator/transcripts/*/ \| wc -l` | `23` directories, 76 files, masked at write |
| `drop_run` delete list | `sed -n 232,240p orchestration/state.py` | seven statements, `BEGIN IMMEDIATE`, `PRAGMA foreign_keys = ON` (`:71`) |
| Cascade fires only with the pragma | in-memory reproduction of that list | `ON` + no delete → `IntegrityError`; `OFF` + no delete → orphan survives; explicit delete → clean in both |
| Token consumption is a write | `sed -n 582,601p orchestration/state.py` | `BEGIN IMMEDIATE`, single-use, sha256 digest |
| Projection has a write path | `sed -n 81,88p orchestration/views.py` | `status_lines(..., recover=True)` → `store.lock()` + `store.recover()`; precedent `monitor.py:335` |
| Maskers | `grep -rn 'REDACTED = ' --include=*.py` | `orchestration/transcripts.py:67`, `achat/monitoring/redact.py:15`, `acpgen/log.py:27` |
| `recommended` has no producer | `grep -rc recommended orchestration/*.py` | `0` everywhere |
| Console reads stdin | `git grep -c "input(" -- 'orchestration/*.py'` | `3`, all in `__main__.py` |
| Design registry | `grep -rh '^surface:' docs/design \| wc -l`; `ls docs/design/as-built/*.md \| wc -l` | `5` markers; `7` as-built pages |
| Registry counts are literals | `grep -n '5' tests/test_design_checklist.py` | `:391`, `:457`, `:472`; set equality at `:395-398` |
| Live dead citations | `git grep -n 'orchestrator_gui\.spec' HEAD -- 'spec/*.md' 'agents/' \| grep -vc '^HEAD:spec/orchestrator_gui'` | `8` |
| No container assets | `git ls-files \| grep -ci docker` | `0`; the authority mentions `docker`/`container` `0` times |
| No listener package | `git ls-files 'orchweb/*.py' \| wc -l` | `0` |
| Guard suite | `cd tests && PY -m unittest test_spec_blob_pin test_static_scans test_design_checklist test_design_asbuilt test_release_docs test_spec_truthup` | `Ran 163 tests`, `OK` |
| The root form fails for a scanned root | `PY -m unittest tests.test_static_scans` (root) vs `cd tests && PY -m unittest test_static_scans` | `ModuleNotFoundError: No module named 'support'` vs `Ran 12 tests`, `OK` |
| A missing root scans as `set()` | `modules_importing(<absent root>, …)` | `set()` — an equality assert passes vacuously |
| Phase refusals | `sed -n 45,46p orchestration/__main__.py` | fixed → `1`; operand → `2` |
| `spec/achat-web.spec` | `git ls-tree --name-only HEAD spec/ \| grep achat` | now **tracked** (`5ef03cf`) — the authority's `:1135` citation resolves at HEAD, so SS-01 is a historical finding, not a live one |

---

## 2. Scope

### 2.1 In scope

1. **`I0`** — the spec-gate record at the current blob, as the first section of the task note (no `spec/` write).
2. **`I1a`, `I1b`, `I1c`** — the truth landing: the two mirrors repaired (not merely annotated), eight live dead citations, the changelog annotations, the index convention row, and the design registration of the shipped-but-unregistered `agent-monitoring` surface.
3. **`I2a`** — one authority write: `### 11.5` carrying the `--no-stdin` clause and the questions/answers-register clause, the test re-derivations it forces, the re-pin, and both authority mirrors.
4. **`I3a`, `I3b`** — the register in code: table, renderer and console verb, then the `recommended` producer, masking at write, and the writer-side identity stamp.
5. **`I7`** — the end-of-run authority documentation `AGENTS.md` mandates: a **second** authority write, sequenced after `I2a`.
6. **`I2b`, `I4`, `I5`** — the surface: the scope wording, the file list and the Part B clauses in one blob; the `orchweb/` package with its design registration; the hub read API — **only** after `OD-1`, and `I4`/`I5` also after `OD-2`.

### 2.2 Refused or withdrawn, each with its clause and its follow-up owner

| # | Refused | Refusing text | Owner |
| --- | --- | --- | --- |
| 1 | A container-served surface, a published port, `docker build`/`docker run`, a read-only state mount | Part A §2 `:282-284`; `AR-02` (architect, final under rule 1); no tracked `Dockerfile`; the authority mentions `docker`/`container` **0** times; `state.py` writes on open | `architect` |
| 2 | Provider API-key entry, replacement or removal from a page | `§10` item 5 *Secrets* (`:907-912`); `SEC-03`; the only citation the request offers for it (`R-OG-4.3`) resolves to nothing | `itso` — never |
| 3 | Editing `agents/*.md` from a browser, even behind a draft | `SEC-04`; eleven self-binding governance profiles | `itso` |
| 4 | Any route that mints, extends, lists **or consumes** a token | `§10.2`; `SEC-02`, `AR-04`, `ARC-04`, `IT-N10`: a token is consumed inside `Store.write()`, so a listener that did it would be a second writer | `itso` |
| 5 | Ollama controls (start / stop / pull / uninstall / measure) **and** the request's "Olloma: docker traffic monitoring and inspect" line | `§10` item 2 (`:888-897`) spends the single state-changing GUI action already; no authority clause exists; `PD-R-09` | `itso` |
| 6 | Replacing or removing the tkinter monitoring GUI | `§16` owns it (`spec:1312`); `V7`–`V15` govern `acpgen gui` only; `monitoring_gui.py` is tracked and normative | `product_designer` — additive only |
| 7 | Any `0.0.0.0` bind, any address from the environment or from configuration | `V7` (`:2984-2988`); `AR-03` | `architect` |
| 8 | Any `<script>`, `<form>`, `<input>`, `<button>`, `http-equiv="refresh"`, inline style, external URL, `Refresh:`/timer header, `aria-live` region | `V11` (`:3005`), `V12` (`:3010`), `V13`; `R-PD-15` | `product_designer` |
| 9 | **Launching a run on a `.spec`/`.md` file from a page** ("déclencher un flux") | `V10` (`:3000-3004`) admits no `POST` path; `V14` (`:3020`) bars any route reaching a command; the single GUI action is already spent | `architect` — the console `create` + `start FILE` stays the path |
| 10 | The 1-second automatic refresh **on a served page** | `V11`/`V12`; WCAG 2.2 SC 2.2.2; `R-PD-15` — the cadence is met in the terminal (`achat status --watch`, `achat monitor`, `orchestration agent-monitoring --interval 1`) | `product_designer` |
| 11 | The `spec/monitoring.spec` GUI (`achat monitor`) — the request says it is not built | the request's own words; Part C pointer | nobody — out |
| 12 | A decision/question log written to `/docs/<spec_name>.spec` | one release authority (`AUTHORITY_SPEC_PATH`, `orchestration/delivery.py:42`); the gate reads `spec/` only; a pushed `.spec` is irrevocable and unmaskable | `spec_specialist` + `itso` (`IT-N9`) |
| 13 | **`I6`, the hub answer route, this cycle** | `IT-N10`, `ARC-04`, `DV5-C3`: no transport terminating inside the writer and no consumer of a delivered answer | `itso` — a later run, with its own clause |
| 14 | Any change to the content of the eleven role profiles | `SEC-04`; a path repair inside `agents/spec_specialist.md` is a factual correction, reviewed by `itso` | `itso` reviews the diff |

### 2.3 Where each requested element lands

| Requested (French mirror) | Delivered by | Status |
| --- | --- | --- |
| List runs, per-step status, transcript viewer, redaction | `achat runs list`, `achat status --watch`, `achat show`, `achat transcript`; `orchweb/` in `I4` | terminal today; page after `OD-1` |
| "Rafraîchi chaque seconde" | `status RUN_ID --watch` (`sleep(1)`); `agent-monitoring --interval 1`; the served page shows one server-rendered `Status as of` line and one reload link | **shipped, terminal**; the page cannot carry it (§2.2 row 10) |
| Pending decisions with numbered options and the endorsed one marked | `I2a` clause + `I3a` renderer and verb; page in `I4` | console after `I3a`, page after `OD-1` |
| Browse `agents/*.md` with the dimension each gates | `agents/` on disk; GET-only page in `I4` | page after `OD-1` |
| Profile edit behind a draft and a confirmation | — | **refused** (§2.2 row 3) |
| Hub REST API: status, questions, answer delivery, jobs | `I5` read; **answer route withdrawn** (§2.2 row 13) | after `OD-1`, `OD-3` |
| AI providers page (7 cards, subscription or key, usage, Tester) | — | **deferred** by rule: no authority clause states it |
| Ollama model card | — | **deferred** by rule (§2.2 row 5) |
| "Déclencher un flux sur les .spec ou .md" | — | **refused** (§2.2 row 9) |
| `--no-stdin`; phase recorded per run and immutable | shipped; `--no-stdin` gains its clause in `I2a`; the phase block is shipped and normative and needs only documentation (§2.4) | `I2a` |
| Container, published port, loopback-only bind | — | **refused** (§2.2 row 1); a local process |
| The console, the ACP flow and the eleven profiles documented in the authority | `I7` | owed by `AGENTS.md`; absent today |

### 2.4 The three French-only elements

The French mirror carries three elements the English mirror does not. A reader of the English file alone plans against 85 % of the request.

| Element | FR line | Authority basis | Disposition |
| --- | --- | --- | --- |
| The `--phase` block (`create`/`start`/`sandbox run`, `runs.phase`/`phase_source`, immutability, the refusal string, `list`/`status` rendering, `issue-token`) | `:28-36` | **Shipped and normative** (`### 11.2`, `R-A-12`–`R-A-14`; `__main__.py:83,114,176,192`; refusal strings match verbatim) | **Add to the English mirror**; nothing else owed. The French text omits `unrecorded` from the provenance set (`state.py:30`) — corrected in `I1a`. |
| "Les questions et décission sont log dans /docs/<spec_name>.spec" | `:27` | none; the path cannot exist (§2.2 row 12) | **Refused**, with a pointer to the register (`I3a`) and the task note |
| "**Olloma** : docker traffic monitoring and inspect" | `:54` | none; a misspelling; a control surface would spend the single state-changing action | **Refused** (§2.2 row 5), one sentence, no silent drop |
| The `R-OG-*` citations (`R-OG-4.3`, `R-OG-*`) | `:92`, `:128` | `0` resolve anywhere; 41 unique in the withdrawn file | Repointed by `I1a` to `spec/acpgen_and_monitor.spec` by heading |

---

## 3. Decisions

### 3.1 Resolved by an active rule (`auto`, with the determining rule)

| Decision | Resolution | Determining rule |
| --- | --- | --- |
| Where this component's normative text lives | A Part A amendment of `spec/acpgen_and_monitor.spec`; no new component spec | withdrawal record §2.9; `AGENTS.md` one-authority |
| Container or process | **Local process**; the operator is owed a notice, not a question | rule 1 — `AR-02` final; the authority mentions containers `0` times |
| Where the listener lives | **`orchweb/`**, a new top-level package: `server.py` the sole network importer, `pages.py` no `sqlite3` and no network, `readstore.py` the only other `sqlite3` knower, `api.py` the machine routes, `__main__.py` the entry; plus `pyproject.toml:26` and a new scan module modelled on `tests/test_achat_static_scans.py` | rule 2 — `SEC-05`; `tests/test_static_scans.py:80-81`; `AR-01`; `DV5-05` |
| Route surface | Read-only `GET` routes; **no mutating route this cycle** (§2.2 row 13); no token-minting route | rule 1 — `AR-04`, `AR-05`, `ARC-04`; rule 2 — `V10`, `V14`, `IT-N10` |
| The scope amendment's size | Part A `§2` + `§4` **and** Part B `V10`, `V12`, `V15` in **one blob** | `ARC-01`, `DV5-06`; a half-amendment lands against text that still forbids it |
| Refresh | **No automatic refresh**; one server-rendered `Status as of` line, one `GET` reload link, `Cache-Control: no-store` | rule 3 — `R-PD-15`; rule 2 — `V11`/`V12`; SC 2.2.2 |
| The reader's contract | Clone the **connect protocol** of `achat/monitoring/state.py:304-320` (`mode=ro`, `query_only=ON`, fresh handle per poll, `busy_timeout`), **not** its identity check, which refuses this store; assert a measured fingerprint instead (`R-A-26`); never construct `Store`; pass `recover=False` | `DBA-02`, `ARC-03`, `TS-R-05` |
| Mask before render | Every served and printed line passes `§16.8 R-A-03` (`:1597`); one masked form, through `orchestration/transcripts.py`; an answer is masked **at write** | rule 2 — `SEC-01`, `SEC-08`, `IT-N12`, `R-A-27` |
| New state tables | Deleted by an **explicit statement inside `drop_run`'s transaction**, before the row they reference; `ON DELETE CASCADE` is defence in depth, never the guarantee | `R-A-25`, `DBA-01`, `TS-R-05` |
| The register's key | `(run_id, attempt_id, ordinal)`; one `recommended` per question as a partial unique index; audit row without a foreign key, surviving the run | `DBA-01`, `TS-05` |
| `(recommended)` presentation | Numbered options, the endorsed one carrying the literal ASCII ` (recommended)`; reserved before truncation; never colour, weight or a glyph; no marker when the producer set none | rule 3 — `R-PD-11`, `R-PD-12`; `agents/operator_delegate.md` rule 2 |
| Design registration | One surface per commit: `I1c` registers `agent-monitoring`; `I4` registers the web surface, in the same commit as its code | rule 3 — `R-PD-13`; `PD-12` |
| A design artefact's locator | Exactly one authority heading, which must already be unique; a web intent page cannot be written before `I2b` lands a unique heading | `R-PD-14`; `tests/test_design_checklist.py:237-241` |
| `--no-stdin`'s home | A **new `### 11.5`**, never `§11.2` (declared security heading) and never a change to `§2`, `§10`, `§16.8` or Part B `§20.2` | rule 11 — `SS-02`; `tests/test_spec_blob_pin.py:112` |
| Requirement IDs | Minted at the write by the `spec_specialist`. **Open sub-question:** the gate mints `R-A-20`… (because `R-A-16` is the `achat` plan's start, `D-19`) while the `documentalist` asks for the contiguous `R-A-16`…`R-A-20`. Either the contiguous range is filled, or `tests/test_spec_truthup.py:467` widens from `range(1, 16)` to an explicit set — a hole below the highest ID is not expressible today. Owner: `spec_specialist`, decided at the write, recorded in the task note. | `DOC-13`, `SS-03` |
| The two authority writes | **Two blobs, `I2a` first, `I7` second**: the clause I3 implements must be in force before I3 lands, and the end-of-run record is owed only at the end of the run. Two re-pin pairs, two gate passes, two ITSO re-verdicts. | rule 11; `DOC-14`, `SS-R-04` |
| The two residual mirrors | Repaired in place by their owner in `I1a`: notice line, derivation re-pointed, the pasted authority paragraph removed, the `--phase` block added to the English file, the two unauthorised claims withdrawn. Deletion remains the operator's (`OD-3`) | rule 4 — `SS-03`, `DOC-19`; `DOC-07` |
| The eight live dead citations | Corrected in place by their owner, same landing | rule 2 — `DOC-07` |
| The withdrawn component | Re-enters only through the `§2` gate; this plan does not resurrect it | rule 4 — note §2.9 |
| The provider, Ollama and "Olloma" pages | **Deferred** by rule, with the refusing clause and the owner named — not silently dropped | rule 4; `AN-01`, `DE-N3`, `PD-R-09` |
| Version | None claimed; `v2.3.0` is delivered; no `docs/releases/vX.Y.Z.md` is owed by this cycle | `AGENTS.md` "Task branches and releases" step 4; `DOC-22` |
| Pipeline impact | **Nil** — no RDV/`CDC_view`/Oracle path is touched (`git grep -in "rdv\|cdc_view\|oracle" -- orchestration/ achat/` → 0) | `dba_dwh_specialist` |

### 3.2 Outstanding — operator decisions (French, no `recommended` option)

Rule 6 lets a rule or a gatekeeping role's endorsed recommendation answer an OD. Marking an option "recommended" here would answer the question in the act of posing it, which is what `agents/operator_delegate.md` forbids for a decision that belongs to the real operator. Each of the three is therefore posed **unmarked**.

**OD-1 — Ouvrir la surface web locale dans l'autorité ?**
La Part A §2 exclut aujourd'hui toute interface web (`:282-284`), et `V10`/`V12`/`V15` en Part B interdisent la forme même de ce que la demande décrit. Sans cet amendement, la surface web n'a aucun domicile normatif.

1. **Autoriser** l'écriture unique qui ouvre la surface : Part A §2 et la liste §4, plus `V10`, `V12` et `V15` réécrits dans le même blob (adresse littérale `127.0.0.1`, méthodes et routes énumérées, un seul importateur réseau, aucune route mutante). Puis livrer `I2b`, `I4`, `I5`.
2. **Ajourner** : livrer maintenant les huit incréments sans autorité nouvelle (`I0`, `I1a`, `I1b`, `I1c`, `I2a`, `I3a`, `I3b`, `I7`) et rouvrir la surface dans une exécution ultérieure.
3. **Refuser** : la console et la GUI tkinter §16 restent les seules interfaces ; `I2b`, `I4` et `I5` sont abandonnés **par écrit**, avec leur ligne au `CHANGELOG.md`.
4. Autre (précisez).

**OD-2 — Accepter le résidu d'écoute sur la boucle locale, et à quelles conditions ?**
Mesuré aujourd'hui : `.acp-orchestrator` et `state.sqlite3` sont en `0777`, le `chmod` du code est sans effet sur ce montage, et le magasin contient 8 runs dont les textes de demande (jusqu'à 204 317 octets) et 16 lignes de commande d'agents, non masqués. Tout processus local les lit déjà. Toute écoute ajoute un chemin de lecture sans contrôle d'accès. L'ITSO ne peut pas accepter ce résidu lui-même : l'acceptation doit être **nominative**, bornée dans le temps, et sa condition de réouverture doit être un fait d'hôte, pas un rôle.

1. **Accepter**, nominativement (nommez-vous), borné à 90 jours, avec réouverture si un second compte local accède à l'arbre, si un conteneur tourne en `--network host`, ou si une écoute est proposée ; **et** faire corriger les modes de l'hôte (`0700` répertoire / `0600` fichier) avant le premier démarrage.
2. **Accepter sans corriger** les modes : la surface refusera de démarrer (`IT-N7`) ; le refus est documenté et `I4`–`I5` restent bloqués.
3. **Refuser** le résidu : aucune écoute ; `I2b`, `I4` et `I5` abandonnés.
4. Autre (précisez).

**OD-3 — Sort des deux miroirs `spec/orchestrator_gui.md` et `spec/orchestrator_gui.fr.md` ?**
La réparation (bandeau, ligne de dérivation recorrigée, suppression du paragraphe d'autorité recopié, ajout du bloc `--phase` à l'anglais) est décidée par la règle et sera faite dans tous les cas. Reste la **suppression** des fichiers, qui est irréversible.

1. **Conserver** les deux fichiers réparés (précédent : notice de correction, `docs/README.md`) ; leur contenu supplanté reste lisible.
2. **Retirer** les deux fichiers, avec une ligne `Removed` au `CHANGELOG.md` et le renvoi à la note du cut §2.9.
3. **Conserver** le français seul et retirer l'anglais (le français porte le bloc `--phase` et deux éléments refusés, qui seraient alors perdus).
4. Autre (précisez).

**Notices owed, not asked:** the container will not be delivered (`AR-02`, and the authority never mentions one); the questions/decisions log will not be a `docs/<spec_name>.spec`; `I7` will move the pin a second time and owes its own ITSO re-verdict; the second-by-second refresh stays a terminal property.

---

## 4. Increments

Conventions: `PY = ./.venv/Scripts/python.exe -B`; `cd tests && PY -m unittest …` for every suite; previews under `build/previews/`. A preview that touches the store uses a **temporary root**, never `.acp-orchestrator` (the console verbs write on open).

### I0 — "The gate pass at the blob we actually have" *(no `spec/` write)*

- **User outcome:** the phase that follows starts on a specification somebody has read at the current blob, and the record says so.
- **Owner:** `spec_specialist`, writing the **first section** of `docs/tasks/orchestrator-gui.md` (the file it alone owns until `I1b` appends). **Depends on:** nothing. **Gate:** its own record.
- **Changes:** the record carries the phase, the files under `spec/`, `git rev-parse HEAD`, the sha256 and line count, whether the blob differs from the previous pin (`ce646b64…`/3298 — it does), the finding list and the verdict. Note: the gate cannot pass this cycle on the *unwritten* clauses — findings that live only in a plan have no text to gate (`TS-12`), which is why `I2a` and `I7` owe a second pass each.
- **Preview:** the record.
- **Test steps and expected:** `git show HEAD:spec/acpgen_and_monitor.spec | sha256sum` → `2df8299c…`; `| wc -l` → `3304`; `git status --porcelain -- spec/` → empty; the record names both and states complete/unambiguous/consistent.

### I1a — "The mirrors stop claiming authority, and stop contradicting it" *(no authority write)*

- **User outcome:** a reader of `spec/` cannot mistake either mirror for the governing text, and no live page cites a withdrawn path or a rule the authority never stated.
- **Owner:** `spec_specialist` — `spec/orchestrator_gui.md`, `.fr.md`, `spec/acpgen_and_monitor.md`, `.fr.md`, `spec/monitoring.md`, `.fr.md`, `spec/achat-web-cli.md`, `.fr.md`, `agents/spec_specialist.md`. **Depends on:** `I0`; `OD-3` for the deletion half only. **No pin move:** the pin covers two files by bytes, so the mirrors move no pin and owe no ITSO re-verdict.
- **Changes:** the notice as the page's banner line, with the H1 and the retained `Derived from` block re-pointed rather than left asserting derivation from an absent file; the pasted authority paragraph removed from both GUI mirrors; the `--phase` block added to the English mirror; the `/docs/<spec_name>.spec` claim and the "Olloma" line withdrawn with one sentence each; the eight live dead citations repointed by heading; the profile's own citation repaired. No new line matching `delivery.SPEC_VERSION_RE`, no `Version` row.
- **Preview:** the diff plus the first lines of both mirrors.
- **Test steps and expected:**
  - notice present: `grep -cE '^> \*\*(Not in force|Non en vigueur)'` → `1` each; the line above it is the H1.
  - `git grep -n 'orchestrator_gui\.spec' HEAD -- 'spec/*.md' 'agents/' | grep -vc '^HEAD:spec/orchestrator_gui'` → `0` (today `8`).
  - `grep -c 'release authority of the repository' spec/orchestrator_gui.md` → `0`.
  - `grep -c 'phase_source' spec/orchestrator_gui.md` → `≥1`; `grep -c 'décission\|Olloma' spec/orchestrator_gui.fr.md` → `0`.
  - the authority's sha256 and line count unchanged; `cd tests && PY -m unittest test_release_docs test_spec_blob_pin test_spec_authority` → OK.
- **Gate:** `documentalist` wording review + `tester`.

### I1b — "The changelog and the index tell one story" *(no authority write)*

- **User outcome:** the changelog stops describing a withdrawn component in the delivered tense without deleting a historical record, and the index registers the notice convention.
- **Owner:** `documentalist` — `CHANGELOG.md`, `docs/README.md`, and the append to `docs/tasks/orchestrator-gui.md`. **Depends on:** `I0` (the file it appends to).
- **Changes:** appended annotations only, anchored **by content** (the bullet that ends "…behaviour, specification or test is changed by it." and the AI-providers bullet), never by line number and never a deletion; one row in `docs/README.md`'s "Documentation conventions" registering the withdrawal-notice template beside the correction-notice one; the task note completed with the ten sections of the contributions §B.8, including the four `AGENTS.md` mandates (user-visible changes, how to try them, verification evidence, known limitations).
- **Preview:** `git diff --stat` (insertions only) plus the two annotated bullets.
- **Test steps and expected:** `grep -c '^## ' CHANGELOG.md` → `1`; `git diff --numstat <base>..<SHA> -- CHANGELOG.md` → insertions only; `grep -cE '^\*\*(Citation corrected|Not in force)' CHANGELOG.md` → `2`; `grep -c '^## ' docs/tasks/orchestrator-gui.md` → `10`; `cd tests && PY -m unittest test_release_docs` → OK.
- **Gate:** `documentalist` + `tester`. **Note:** the file is held by a concurrent run at the time of writing; the landing must rebase, never rewrite that run's bullet.

### I1c — "The shipped surface stops being invisible" *(design, no `OD-1`)*

- **User outcome:** the tkinter monitoring GUI that ships as `orchestration agent-monitoring` gets the design record every other shipped surface has.
- **Owner:** `product_designer` — `docs/design/agent-monitoring.md`, `docs/design/as-built/agent-monitoring.md`, `docs/design/as-built/index.md`, `docs/design/README.md`, `docs/design/component-inventory.md`, `tests/test_design_checklist.py`, `tests/test_design_asbuilt.py`. **Depends on:** nothing — `§16` already governs the surface.
- **Changes:** `surface: agent-monitoring` with a `Derived from:` locator on the single `§16` heading; the as-built page with `measured` and `blocked (BLK-AT-TRAVERSAL)` rows traced to the L5 note; the registry constants + 1 and the three count literals `5 → 6`; `AS_BUILT_PAGES` + 1; the README, index and inventory rows.
- **Preview:** the diff and `grep -rh '^surface:' docs/design | wc -l`.
- **Test steps and expected:** markers `5 → 6`, set equality between declared and planted; `cd tests && PY -m unittest test_design_checklist test_design_asbuilt` → OK; no page claims conformance for a check recorded as blocked.
- **Gate:** `documentalist` + `tester`.

### I2a — "What already ships gains its normative home" *(one authority write)*

- **User outcome:** the console's no-stdin rule and the questions/answers register become requirements a reader can find, with the presentation rules pinned before any renderer is written.
- **Owner:** `spec_specialist` — `spec/acpgen_and_monitor.spec`, `tests/test_spec_blob_pin.py`, `tests/test_spec_truthup.py`, `spec/acpgen_and_monitor.md`/`.fr.md`.
- **Depends on:** `I0`, `I1a` (mirror order), `I1c` (so the design counts settle first). **No `OD-1`**; touches no `§2`, `§10`, `§16.8` or `§20.2` hunk.
- **Changes:** a new `### 11.5` carrying the `--no-stdin` clause, the register clause (`R-A-25`/`R-A-26`/`R-A-27` wording), and the two presentation clauses (`R-PD-11`, `R-PD-12`) in house form — lowercase parenthetical title, exactly one RFC 2119 keyword, one `*Check:*`; the `questions` and `start … [--no-stdin]` lines in the §11 CLI block; the ID decision of §3.1 resolved and recorded; `AMENDED_BLOCKS`, the `range(1, 16)` walk and the `### 11.` count `4 → 5`; the re-pin constants; both authority mirrors regenerated.
- **Preview:** the predicted red/green triple — green at base, red after the clause text alone (`test_spec_blob_pin`), green after the re-derivation.
- **Test steps and expected:**
  - `grep -c no-stdin spec/acpgen_and_monitor.spec` → `≥1` (today `0`); `grep -c '^### 11\.5 '` → `1`; `grep -c '^### 11\.'` → `5`.
  - `cd tests && PY -m unittest test_spec_blob_pin` → red **before** the re-pin, OK after; `test_spec_truthup` → OK with the new IDs registered.
  - `git diff -U0` touches no `§2`, `§10`, `§16.8` or `V7`–`V15` hunk.
  - no `acpgen_and_monitor.spec:NNN` citation added anywhere.
- **Gate:** spec gate at the new blob; ITSO re-measure and re-issue; `documentalist`.

### I3a — "The questions a run is blocked on become data" *(no socket)*

- **User outcome:** an open operator decision or clarification is persisted with its numbered options, one console verb prints them, and the printed form is readable in an 80-column terminal.
- **Owner:** `developer` — `orchestration/state.py`, `views.py`, `__main__.py`, `tests/test_orchestration_questions.py`. **Depends on:** `I2a`.
- **Changes:** the register tables with the key `(run_id, attempt_id, ordinal)`, a partial unique index for one `recommended` per question, an audit table without a foreign key; the explicit delete inside `drop_run`'s transaction; `record_questions` (masking through `orchestration/transcripts.py`); a `questions` verb rendering one block per question with `N) label (recommended)`, plain ASCII, ≤ 80 columns, the marker reserved before truncation.
- **Preview:** a temporary root, a seeded run, `PY -m orchestration questions RUN`.
- **Test steps and expected:** empty store → `No open questions for RUN.`, exit 0; three options → three `N) ` rows and exactly one ` (recommended)`; `awk 'length>80'` → 0 bytes on a 300-column option; `cd tests && PY -m unittest test_orchestration_questions` → OK including `drop run` under **both** pragma states (orphans `0`, `foreign_key_check` empty) and an answer containing `hunter2` absent from store and render.
- **Gate:** `tester` + `itso` at one commit SHA + `product_designer`.

### I3b — "The endorsed option, and the identity the reader will check"

- **User outcome:** the register can mark one option as recommended, produces it from data rather than inference, and the store carries an identity a read-only reader can verify.
- **Owner:** `developer` — `orchestration/backends.py`, `state.py`, the same test module. **Depends on:** `I3a`, `I2a`.
- **Changes:** `recommended` in the question envelope (optional, validated `< len(choices)`, at most one); masking at write recorded as a retention decision; the writer stamps a schema identity (`application_id`/`user_version`) so `R-A-26`'s fingerprint has a positive anchor.
- **Test steps and expected:** an unmarked question renders zero markers; two markers in one question are refused at write; a fresh store measures a non-zero identity pair; `cd tests && PY -m unittest test_orchestration_questions` → OK; the phase behaviour untouched (`test_orchestration_phase`, `test_orchestration_no_stdin` → OK).
- **Gate:** `tester` + `itso`.

### I7 — "The console, the flow and the eleven profiles enter the authority" *(second authority write)*

- **User outcome:** the ACP flow, the eleven role profiles, the console and the monitoring pointer are documented where the repository says the run's authority must record them.
- **Owner:** `documentalist` (text), `spec_specialist` (the single physical writer, re-pin, gate pass) — the same file, two roles in sequence, never concurrently. **Depends on:** `I2a`, and on the run's last landing.
- **Changes:** a new Part A section (heading numbering chosen so it collides with no Part B heading — `§20` is taken in Part B), carrying the intake → clarification loop → phase sequence flow, the **eleven** profiles with the dimension each gates (`operator_delegate` among them), the console surface, and the Part C monitoring pointer; the new requirement IDs; the forced test edits; the re-pin; both mirrors.
- **Cost, stated:** a second blob, a second re-pin pair, a second gate pass, and an ITSO verdict **re-issued at that blob** before the next landing.
- **Test steps and expected:** `grep -c operator_delegate spec/acpgen_and_monitor.spec` → `≥1`; `grep -c 'clarification loop'` → `≥1`; the profile names compared as a set with `ls agents/*.md` → `11`; `cd tests && PY -m unittest test_spec_blob_pin test_spec_truthup test_spec_authority` → OK at the new pin; the task note carries the re-pin pair twice.
- **Gate:** spec gate + ITSO re-issue + `documentalist`.

### I2b — "The scope admits the surface" *(conditional: `OD-1`, and `OD-2` for the listener)*

- **User outcome:** the authority admits one read-only local surface, and the clauses that forbid it stop contradicting the build.
- **Owner:** `spec_specialist`. **Depends on:** `I2a`, `I7` (so the pin moves once more, not twice), `OD-1`.
- **Changes:** Part A `§2` (scope wording, retiring the blanket exclusion for this surface), the `§4` file list (one row per `orchweb/` file, with a non-vacuity floor), and Part B `V10`, `V12`, `V15` in the **same blob** (routes and methods enumerated, the single-importer sentence re-pointed, the literal `127.0.0.1`), plus the route/mask/audit clauses and the re-pin.
- **Test steps and expected:** `grep -c "no sockets, no network listener"` → `0`; `comm -3` between `git ls-files 'orchweb/*.py'` and the `§4` rows → empty, with the floor ≥ 4; `grep -c 'is the \*\*single\*\* module'` → `0`; `cd tests && PY -m unittest test_spec_truthup test_spec_blob_pin test_static_scans` → OK at the new pin.
- **Gate:** spec gate at the new blob; **ITSO verdict re-issued there** before any `I4` commit.

### I4 — "Open a page and see the run flow" *(conditional: `OD-1`, `OD-2`)*

- **User outcome:** runs, per-step status, transcripts, the open decisions and the profile list, every line masked, refreshed only when the operator asks; the design record lands with it.
- **Owner:** `developer` — `orchweb/{__init__,server,pages,readstore,__main__}.py`, its test modules, `pyproject.toml`; **`product_designer`** — the intent page, the as-built page, the index, the README, the inventory and the two design tests, in the **same commit**.
- **Depends on:** `I2b`, `I3a`, `I3b`, `OD-1`, `OD-2`.
- **Changes:** one socket importer, `readstore.py` the only other `sqlite3` knower with `mode=ro`, `query_only`, `busy_timeout` and a measured fingerprint, pages rendered through `views` with `recover=False`, `Host` allowlist, method discipline, `V11` headers, `V13` refusals, `Cache-Control: no-store`, no script, no form, no refresh; the startup refusal at `0777`; the registry `6 → 7` markers and `8 → 9` pages.
- **Preview:** `PY -m orchweb --port 0` on a temporary root, the URL printed once, a captured page under `build/previews/`.
- **Test steps and expected:** `Host: 127.0.0.1:<port>` → 200; `Host: 0.0.0.0:<port>` or absent → 403; `POST /` → 405 with `Allow: GET, HEAD`; `GET /nope` → 404; no 3xx; a seeded `password=…` line renders `***REDACTED***` and `grep -c hunter2 build/previews/served.html` → `0`; `grep -rEi 'http-equiv="refresh"|<script|<form|<input|<button|send_header\("Refresh|aria-live' orchweb/` → `0`; `grep -rc 'Store(' orchweb/` → `0`; start with the state directory at `0777` → refuses; `cd tests && PY -m unittest test_orchweb_static_scans test_static_scans` → OK with the network set `== {"orchweb/server.py"}`, the `sqlite3` set `== {"orchweb/readstore.py"}`, and a planted second importer reddening.
- **Gate:** `tester` + `itso` + `product_designer` at one commit SHA.

### I5 — "A hub reads status and questions" *(conditional: `OD-1`, `OD-2`)*

- **User outcome:** an external hub reads the aggregated status and the open questions over JSON, read-only, audited.
- **Owner:** `developer` — `orchweb/api.py`, its test module. **Depends on:** `I4`. **Design:** no impact (machine interface).
- **Test steps and expected:** the read routes return JSON; `Origin: https://evil.test` → 403 with the generic body; exactly one audit row per call, masked; no token in any body or link; `grep -rn "api/hub" -- '*.py'` names the module only, and the payload is never rendered into a page.
- **Gate:** `tester` + `itso`.

### Withdrawn this cycle — the hub answer route

Recorded, not planned: a route that records an answer needs a transport that terminates **inside** the single writer and a consumer that reads the answer inside the run that asked. Neither exists; `IT-N10` withholds it and `ARC-04`/`DV5-C3` show why no operator decision can shortcut it. If the surface is authorised, this is the first candidate for the next run, with its own clause.

---

## 5. Task order, ownership, gates

| Task | Owner | Files owned exclusively | Depends on | Gates |
| --- | --- | --- | --- | --- |
| T-0 = `I0` | `spec_specialist` | `docs/tasks/orchestrator-gui.md` (creates it) | — | its own record |
| T-1a = `I1a` | `spec_specialist` | the six `spec/*.md` mirrors, `agents/spec_specialist.md` | T-0 | documentalist, tester |
| T-1b = `I1b` | `documentalist` | `CHANGELOG.md`, `docs/README.md`, the same task note (appends) | T-0 | spec_specialist wording, tester |
| T-1c = `I1c` | `product_designer` | `docs/design/*` for `agent-monitoring`, `tests/test_design_checklist.py`, `tests/test_design_asbuilt.py` | T-0 | documentalist, tester |
| T-2a = `I2a` | `spec_specialist` | `spec/acpgen_and_monitor.spec`, `tests/test_spec_blob_pin.py`, `tests/test_spec_truthup.py`, `spec/acpgen_and_monitor.md`/`.fr.md` | T-0, T-1a, T-1c | spec gate at the new blob, ITSO re-measure, documentalist |
| T-3a = `I3a` | `developer` | `orchestration/state.py`, `views.py`, `__main__.py`, `tests/test_orchestration_questions.py` | T-2a | tester, itso, product_designer |
| T-3b = `I3b` | `developer` | `orchestration/backends.py`, `state.py`, the same test module | T-3a | tester, itso |
| T-7 = `I7` | `documentalist` (text) + `spec_specialist` (write) | the authority, the two spec tests, the authority mirrors | T-2a, end of run | spec gate, ITSO re-issue |
| T-2b = `I2b` | `spec_specialist` | the authority, the two spec tests, both mirrors | `OD-1`, T-7 | spec gate, **ITSO verdict at the new blob** |
| T-4 = `I4` | `developer` + `product_designer` | `orchweb/*`, its tests, `pyproject.toml`, the web design set | T-2b, T-3a, T-3b, `OD-2` | tester, itso, product_designer |
| T-5 = `I5` | `developer` | `orchweb/api.py`, its test module | T-4 | tester, itso |

One writer per file. `tests/test_design_checklist.py` and `tests/test_design_asbuilt.py` are written twice in sequence (T-1c, then T-4), never in parallel. `spec/acpgen_and_monitor.spec` has one physical writer (`spec_specialist`) across T-2a, T-7 and T-2b. Concurrent writers stay in separate worktrees cut from the relevant commit by full SHA; the `tester` and the `itso` verify the **same synchronized commit**, in sessions independent of each other.

---

## 6. Acceptance checks

`R` = runnable today; `B` = blocked until its artefact exists; `N/A` = refused by rule, and the check is that the refusal holds. `cwd` is `repository root` unless stated; every `unittest` row runs `cd tests && PY -m unittest <module>`, never `tests.<module>` from the root.

| # | Verifies | Command | Expected | | |
| --- | --- | --- | --- | --- | --- |
| AC-01 | the named authority is absent; the withdrawal is recorded | `git ls-tree --name-only HEAD spec/ \| grep -c orchestrator_gui.spec`; `git log --oneline -1 -- spec/orchestrator_gui.spec` | `0`; `bf2a923` | R | regression lock |
| AC-02 | the mirrors carry the notice **and** no dead derivation | `grep -cE '^> \*\*(Not in force\|Non en vigueur)' spec/orchestrator_gui.md spec/orchestrator_gui.fr.md` | `1` each, above the H1's successor line | B | |
| AC-03 | the mirrors state no unauthorised rule | `grep -c 'release authority of the repository' spec/orchestrator_gui.md`; `grep -c 'décission\|Olloma' spec/orchestrator_gui.fr.md` | `0`; `0` | B | |
| AC-04 | no live page cites a withdrawn path | `git grep -n 'orchestrator_gui\.spec' HEAD -- 'spec/*.md' 'agents/' \| grep -vc '^HEAD:spec/orchestrator_gui'` | `0` (today `8`) | R | before/after at `175c75b` |
| AC-05 | the changelog is annotated, not deleted | `git diff --numstat <base>..<SHA> -- CHANGELOG.md`; `grep -c '^## ' CHANGELOG.md`; `grep -cE '^\*\*(Citation corrected\|Not in force)' CHANGELOG.md` | insertions only; `1`; `2` | R | |
| AC-06 | the task note carries the four mandated contents and ten headings | `grep -c '^## ' docs/tasks/orchestrator-gui.md` | `10`, including user-visible changes and how-to-try | B | |
| AC-07 | the pin pair, before and after **each** `spec/` write | `git rev-parse HEAD`; `git show <rev>:spec/acpgen_and_monitor.spec \| sha256sum`; `\| wc -l` | the pair recorded twice; previous `ce646b64…`/3298 | R | |
| AC-08 | the pin test reddens then greens | `cd tests && PY -m unittest test_spec_blob_pin` at the base and at the re-pin SHA | fails at base, OK after; both SHAs named | B | |
| AC-09 | `--no-stdin` has its normative home, in the right place | `grep -c no-stdin spec/acpgen_and_monitor.spec`; `grep -c '^### 11\.5 '`; `grep -c '^### 11\.'` | `≥1` (today `0`); `1`; `5` | R | red today |
| AC-10 | the surface stays excluded until `OD-1` | `grep -c "no sockets, no network listener" spec/acpgen_and_monitor.spec` | `1` until T-2b, `0` after | R | |
| AC-11 | one socket importer, one `sqlite3` knower, a non-vacuous scan | `cd tests && PY -m unittest test_orchweb_static_scans` | network `== {"orchweb/server.py"}`, `sqlite3 == {"orchweb/readstore.py"}`, floor ≥ 4, a planted second importer reddens | B | |
| AC-12 | no route constructs the writer or consumes a token | `grep -rc 'Store(\|consume_token\|worker_lock' orchweb/` | `0` | B | |
| AC-13 | the guard cannot be dodged by a new root | `cd tests && PY -m unittest test_static_scans test_orchweb_static_scans test_achat_static_scans` | OK; a planted importer reddens the matching module | B | |
| AC-14 | the wheel list names the new package | `grep -n include pyproject.toml`; `cd tests && PY -m unittest test_suite_size` | `orchweb*` present; OK | R | |
| AC-15 | masked reads, on captured bytes | `grep -c hunter2 build/previews/served.html`; `grep -c '\*\*\*REDACTED\*\*\*'` | `0`; `≥1` | B | |
| AC-16 | no script, form, input, button, refresh, live region, cookie | `grep -rEi 'http-equiv="refresh"\|<script\|<form\|<input\|<button\|send_header\("Refresh\|Set-Cookie\|aria-live' orchweb/` | `0` | B | |
| AC-17 | the design registry moves one surface per commit | `grep -rh '^surface:' docs/design \| sort`; `cd tests && PY -m unittest test_design_checklist test_design_asbuilt` | set equality; `6` after T-1c, `7` after T-4 — never one step | R | today `5` / 7 pages |
| AC-18 | a design locator resolves to exactly one heading | `cd tests && PY -m unittest test_design_checklist -k resolve` | the new page's locator matches 1 heading | B | today 4 headings are duplicated |
| AC-19 | the register renders inside 80 columns, ASCII, one marker | `cd tests && PY -m unittest test_orchestration_questions` | `awk 'length>80'` → 0 bytes; the marker survives a 300-column option; two markers refused at write | B | |
| AC-20 | `drop run` takes the register with it, both pragma states | same module, `DropRunTests` | `orphans=0`, `foreign_key_check` empty with `foreign_keys` `ON` **and** `OFF`; unamended code reddens both ways | B | |
| AC-21 | the answers are masked at write, one masked form only | seeded answer with `hunter2`; `grep -rn 'REDACTED = ' --include=*.py acpgen/ orchestration/ achat/ orchweb/` | `0` occurrences over store and render; `3` maskers, none new | B | |
| AC-22 | the reader asserts its own fingerprint | `cd tests && PY -m unittest test_orchweb_readstore` | current schema admitted; a stale stamp refused; a foreign file refused; no `mode=rw` | B | |
| AC-23 | the writer stamps an identity the reader can check | `PY -c` probe over a temporary store | non-zero `application_id`/`user_version` pair after `Store()` | B | today `0`/`0` |
| AC-24 | read-only paths do not write | with the surface running, `stat -c '%a %n' .acp-orchestrator`; `ls .acp-orchestrator/*.lock \| wc -l` | modes unchanged; no new lock file; no `-wal`/`-journal` | B | |
| AC-25 | the phase behaviour is untouched | `PY -m orchestration start RUN_ID --phase prod` | exit `1`, exactly `Error: --phase is set when the run is created; create a new run to change it.` | R | regression lock |
| AC-26 | the `issue-token` operand rule is untouched | `PY -m orchestration issue-token --sandbox S sandbox_run` | exit **`2`**, exactly `Error: --phase is required for sandbox_run and forbidden otherwise.` | R | regression lock |
| AC-27 | the console still starts | `PY -m orchestration --help` | exit `0` | R | regression lock |
| AC-28 | the guard suite is green at the landing commit | `cd tests && PY -m unittest test_spec_blob_pin test_static_scans test_design_checklist test_design_asbuilt test_release_docs test_spec_truthup` | `Ran 163 tests`, `OK` at `175c75b` | R | |
| AC-29 | the mode state is red, and the guard refuses | `ls -ld .acp-orchestrator`; `stat -c '%a' .acp-orchestrator/state.sqlite3`; `PY -m orchweb --port 0` | `777`/`777` — a permanent red, cause `state.py:65-75`; the guard exits non-zero and binds no socket | R + B | |
| AC-30 | the end-of-run documentation landed, as a second blob | `git log --oneline <I2a>..<I7>`; `grep -c operator_delegate spec/acpgen_and_monitor.spec`; `grep -c 'clarification loop'` | two commits, each moving the pin; `≥1`; `≥1`; profile names as a set `== ls agents/*.md` (`11`) | B | today `0`, `0` |
| AC-31 | the amendment moves Part A and Part B in one blob | `git show --stat <T-2b>`; `git show <T-2b>:spec/acpgen_and_monitor.spec \| grep -cF 'is the **single** module'` | the `§2`, `§4`, `V10`, `V12`, `V15` hunks in one commit; `0` | B | |
| AC-32 | no container is published | `git ls-files \| grep -ci docker` | `0` | N/A | refused by `AR-02` and Part A §2 |
| AC-33 | structure, contrast, reflow, zoom | headless `chromium` over the captured page | pass; **real assistive-technology traversal stays blocked** | B | `BLK-AT-TRAVERSAL` |
| AC-34 | the tracked advisories are evidenced before the `I3a` commit | the task note's advisory table, with source, URL and timestamp | `CVE-2026-145817` disposition and `CVE-2026-12890` cited or dropped | B | |

---

## 7. Role contributions — what each role gave, and where it stands

| Role | Contribution | Status |
| --- | --- | --- |
| `team_lead` | Coordinated the assignment; reported that its runtime exposes no delegation tool, and supplied the verbatim per-role briefs; consolidated the OD classification and the rule-determined decisions | Delivered; **no nested delegation was available** — the primary thread dispatched the nine briefs |
| `spec_specialist` | The gate record at `2df8299c…`/3304: **pass for I0/I1a/I1b/I1c, withheld for I2a/I2b/I3–I6 and the end-of-run write**; the `### 11.5` placement; the two-blob order; the ID mint; the forced test edits; the duplicated-`§2` rule | Delivered; **gate withheld** for every increment that needs a write |
| `analyst` | The French mirror is a superset (three FR-only elements); the `/docs/<spec_name>.spec` claim is unsatisfiable; the `--phase` block ships; 41 unique `R-OG` IDs resolve to nothing; three increments lacked a user outcome and five a preview | Delivered; corrected v4 on coverage |
| `architect` | Local process, not container; `orchweb/` boundary and dependency direction; **the `achat` reader refuses this store**; the projection's write path and the `recover=False` seam; `V10`/`V15` must move with `§2`; no lawful transport for an answer route; static invariants must not be repo-wide text greps | Delivered; rulings final under rule 1 |
| `dba_dwh_specialist` | The register's key and constraints; cascade is not a guarantee — an explicit delete in `drop_run` is; the reader's own fingerprint; the 24 lock files and the write-on-open hazard; **pipeline impact nil**; the store is populated, so "blocked" is retracted | Delivered; corrected v4 on the data claims |
| `itso` | Verdict **re-issued** at the current blob: admitted I0/I1a/I1b/I1c/I2a (clause text) and I3 with conditions; **withheld for I2b/I4/I5/I6 and every other blob**; `IT-N7`–`IT-N13`; the disclosure that the store holds 8 unmasked requests; the answer route withheld; the advisory record | Delivered; **no listener admitted** |
| `developer` | Feasibility, ownership and sequencing; I6 not implementable; the I3 split; `orchweb/`'s file set and non-vacuity proof; the command-form defect; the `hub` naming collision; previews must use a temporary root | Delivered; two of its claims corrected by measurement (§8.2) |
| `tester` | PLAN-REJECT for the table as written, PLAN-ACCEPT for the staging set on condition; the red/green pairing rule; the working-directory rule; the vacuous-scan finding; `drop_run` in both pragma states; the labels to retract or narrow | Delivered; no verification claim — **no commit exists to verify** |
| `documentalist` | The ten-section task note; the changelog bullet anchored by content; the mirror repair (a banner alone leaves two truths); `I7`'s placement, IDs, owner and cost; no version document is owed | Delivered; flagged the ID-range conflict with the gate |
| `product_designer` | **Design impact MATERIAL in six of eleven increments**; the register's exact terminal format and its 80-column overflow today; `(recommended)` has no producer; the served page's constraints and where the cadence is met instead; the two surfaces cannot share a commit; no design locator exists before `I2b` | Delivered; **design gate withheld for I3a/I3b/I4**, passed for I1c |

Per increment: **I0 none · I1a none · I1b none · I1c material · I2a material (clause text) · I2b material (indirect) · I3a material · I3b material · I4 material · I5 none · I7 none.**

No required role was unavailable. Independence is real this time: nine separate sessions, each briefed with its profile path and `AGENTS.md`.

---

## 8. Gaps, corrections, and what this plan does not claim

### 8.1 Gaps that no increment closes

| Gap | Impact |
| --- | --- |
| **Findings are not pinned into the authority before this review**, which `AGENTS.md` requires. The gate is withheld and `OD-1` is open, so a pin cannot precede approval; the consequence is recorded rather than hidden. The `tester` is right that `R-A-25`–`R-A-27`, `IT-N7`, `IT-N11`, `IT-N12`, `DV5-C5` and `ARC-01` have `0` tracked occurrences today. | Approval of the staging set is a **staging** approval: each clause pins at `I2a`, and no increment may implement a clause before it lands. |
| The `tester` and the `itso` have not verified one synchronized commit — none exists | No verification claim and no security verdict above the scoped one until they sign the same SHA. |
| `.acp-orchestrator` and `state.sqlite3` measure `0777`, and `state.py:65-75` cannot make the mode stick on this mount | A listener can only ever refuse to start here; `I4`/`I5` ship blocked until the host fix or a written acceptance (`OD-2`). |
| The store holds 8 unmasked `runs.request` texts (largest 204 317 bytes) and 16 `agents.command` lines | Pre-existing, disclosed, independent of this plan; a written acceptance is the only lawful route. |
| `CVE-2026-12890` cannot be evidenced from this worktree, and `CVE-2026-145817` (setuptools ≤ 84.2.1) is in range but demonstrably unexploitable here | Owed before the `I3a` commit, as a table with source, URL and timestamp. |
| Real assistive-technology traversal is unavailable | Structure, contrast, 320 px reflow and 200 % zoom are measurable headlessly; AT traversal stays declared blocked. |
| A concurrent run holds ten paths and moved the base four times during this step | Every landing must rebase, re-measure and re-state its base; no figure in this plan may be quoted without its SHA. |
| The requirement-ID question (`R-A-16`… vs `R-A-20`…) | Unresolved between the gate and the documentalist; owned by `spec_specialist` at the `I2a` write, recorded in the note. |

### 8.2 Corrections this step applies — including to the reviewers

| Claim | Correction |
| --- | --- |
| v4: the store is empty and the read path is blocked | Populated and readable read-only (AC-28's base). |
| v4: clone `ReadStore` wholesale | Only its connect protocol; its identity check refuses this store. |
| v4: the projection is side-effect free | `recover=True` by default; `recover=False` is a per-call invariant. |
| v4: "one masker" | Three ship; only one is bound to the authority. |
| v4: cascade *or* an explicit delete | Explicit delete mandatory; cascade is defence in depth. |
| `developer` (this step): the withdrawn spec carried `7` unique `R-OG` ids | Its pattern matched only the section prefix; the count is **41** unique full IDs (63 occurrences, 7 sections). |
| `documentalist` (this step): the previous pin is `5364a72a…`/3251 in both artefacts | The immediately previous pin is `ce646b64…`/3298; `5364a72a…` is two back, and the gate said so first. |
| `tester` (this step): "22 modules fail from the root" | 22 match the import pattern; **17** fail alone. Both forms were re-measured here: `tests.test_static_scans` fails, `cd tests && … test_static_scans` passes. |
| `architect` (this step): `V15`'s prose is "already false in the tree" | `V15`'s allowlist is a scan over package roots, and `tests/` is a fifth root the scan never included; the sentence becomes false only when a second **package** imports the network stack. Recorded as a wording defect to fix in `I2b`, not as an existing violation. |
| v4: citation anchors `after :17`, `after :25`, `:415-420`, `:692-706` | Anchors by content only; the files those lines name are edited by a concurrent run today. |
| `spec_specialist` (this step): the authority cites a dead path at `:1135` | True at `623152e`/`5956875`; `spec/achat-web.spec` is tracked at HEAD (`5ef03cf`), so it is a historical finding. |
| v4: phase-refusal check expected exit `1` for the operand rule | Exit `2`; `AC-26` carries the corrected value. |

### 8.3 What this plan does not claim

It does not claim the request is implementable as written, and it does not claim a container result, a test count for unwritten code, a scan result, an accessibility conformance, or any security verdict above the scoped one the ITSO re-issued at `2df8299c…`/3304. It does not resurrect the withdrawn component spec, and it does not carry v4's findings forward where measurement contradicted them. **It is approvable as a staging plan:** eight increments run on the authority in force (`I0`, `I1a`, `I1b`, `I1c`, `I2a`, `I3a`, `I3b`, `I7`), three wait on `OD-1` (`I2b`, `I4`, `I5`), two of those also on `OD-2`, and the answer route is withdrawn for this cycle.

**Governance status of this phase:** nine independent consultations in three waves, plus the Project Lead · gate passed for the three truth increments and withheld for every write · ITSO verdict re-issued at the current blob, listeners withheld · design gate passed for `I1c` only · implementation authorisation **not** granted · files written by this step: this plan, the contributions record, and nothing else.
