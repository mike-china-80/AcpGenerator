# Proposed plan — orchestrator GUI re-entry (revision v6, plan-review step)

| Key | Value |
| --- | --- |
| Status | **Revised plan, prepared read-only by the plan-review step.** Submitted for the console's approval; the console owns approval and the step transition. Approvable as a **staging plan conditional on five operator decisions** (§3.2), not as a completed deliverable: see §8.4. Implementation authorisation is **not** granted by this document. |
| Request | The operator request "Orchestrator GUI — miroir lisible par un humain (français)", i.e. `spec/orchestrator_gui.fr.md`. It names `spec/orchestrator_gui.spec` as "l'unique autorité"; **that file is absent** — withdrawn at `bf2a923` (record: [`docs/tasks/acpgen-v2.3.0-release-cut.md`](../tasks/acpgen-v2.3.0-release-cut.md) §2.9). |
| Base | `d6539bd0f469001e4c44013ac7431746f03c6d4f`, branch `task/acpgen-v2.3.0` — the commit this review measured at. The plan step closed at `cfd6b8a`; a concurrent run landed `d6539bd`, then `5b89b56` and `e4ae175`, during this step. Every figure below names the commit it was measured at, and the two figures the later commits moved are named in both places (§1, AC-04, §2.1). |
| Authority pin | `spec/acpgen_and_monitor.spec` — `sha256` `2df8299c6e7de436aaf2ddd41203d0826e6f9564e8c9a5198dff48daa55c27dd`, **3304** lines, identical at `623152e`, `5956875`, `cfd6b8a` and `d6539bd` (carried at `a0354c3`). The **immediately previous** pin is `ce646b64…` / 3298, carried at `7ff8e79` and unchanged at `e24f168`; `5364a72a…` / 3251, carried at `1aaa4e2`, is **two** pins back. A pin is a **content digest**, never a git object: `git cat-file -t <digest>` fails for every pin in this history (§8.3). |
| Consultations | **Plan step:** nine independent sessions in three waves (`analyst`, `architect`, `spec_specialist`; `dba_dwh_specialist`, `itso`, `developer`; `tester`, `documentalist`, `product_designer`) — [`orchestrator-gui-reentry-contributions.md`](orchestrator-gui-reentry-contributions.md) Part B. **Review step:** eight in two waves — wave 1 `team_lead` + `product_designer`, wave 2 `spec_specialist`, `tester`, `dba_dwh_specialist`, `itso`, `developer`, `documentalist` — [`orchestrator-gui-reentry-review.md`](orchestrator-gui-reentry-review.md) §8. |
| Review mode | read-only. This step wrote no file under `spec/`, `orchestration/`, `acpgen/`, `achat/`, `tests/`, `docs/design/` or `pyproject.toml`, and touched none of the paths a concurrent run holds. |
| Language | Committed content is English (`AGENTS.md`, "Language"); the operator decisions in §3.2 and the operator-facing notices are French. |

---

## 0. What this revision changed (v5 → v6)

v5 was sound in architecture and weak in verification: **eight of its acceptance rows could not fail, or could not pass.** The review step re-measured every load-bearing claim at `d6539bd`, and the eight consultations corrected v5, four of them on points that would have been pinned into the authority.

| # | v5 said | v6 says |
| --- | --- | --- |
| 1 | `AC-28` expects `Ran 163 tests` at `175c75b` | **165**, per module `28 / 12 / 31 / 23 / 20 / 51`, measured at `d6539bd` and on a clean extraction of `175c75b`. The two extra tests are `b82def9`'s; no module generates tests at import, so a moved total localises. |
| 2 | `AC-18` proves the locator rule with `-k resolve` | **Refuted.** `-k resolve` collects exactly two *planted-negative* tests over `generate-refusals.md`. The real check is `DerivationTests.test_every_artifact_carries_one_locator_resolving_to_one_heading`, which sweeps `rglob("*.md")` and therefore covers the new page with no edit. |
| 3 | `AC-04` claims "no live page cites a withdrawn path" over `spec/*.md` and `agents/` | **Scope named.** `CHANGELOG.md` is a **record**, not a live page: it carries 9 occurrences at `d6539bd` (10 in the working tree), all inside the single `## [Unreleased]`; 4 already state the withdrawal, 5 are present-tense and get a marker. `AC-05`'s marker count `2 → ≥5`. |
| 4 | `I1c` moves "the three count literals" | **Four**: `:391 5→6`, `:457 5→6`, `:472 5→6`, and `:461 6→7` (the planted-sixth-marker assertion). `:499`'s floor `8` must **not** move. `test_design_asbuilt.py` has no count literal. |
| 5 | Requirement IDs `R-A-16…` vs `R-A-20…`, left open; clauses titled `R-PD-11`/`R-PD-12` | **Closed: seven contiguous `R-A` ids, `R-A-20`…`R-A-26`.** `REQUIREMENT_RE` is `^\*\*(R-A-\d\d) \(` (`tests/test_spec_truthup.py:55`), so an `R-PD-*` item is invisible to the scan **and** reddens the authority-wide keyword parity (`:471-475`). `R-PD-*` stays a plan-level design label with 0 occurrences in `spec/`. |
| 6 | v5's reader clause — numbered `R-A-26` in v5, `R-A-22` here — admits `application_id 0`/`user_version 0` | **Both shapes admitted**: the legacy pair `(0,0)` **or** the writer's own stamped pair, plus `journal_mode`, the writer's declared table set and the `runs` column set. As pinned in v5, the clause refused the store `I3b` was about to create. |
| 7 | `I3b` "stamps a schema identity", `AC-23` expects non-zero | **Its own clause, `R-A-26`** (additive, one-way, written inside `write()`), with an id **distinct from `achat`'s `0x41434854`**: measured, reuse would make the `achat` gate admit an `orchestration` store. |
| 8 | `I3b`'s file list | **Grows one path**: `tests/test_orchestration_phase_migration.py`, whose `test_no_schema_version_pragma_is_used` (`:306-309`) asserts `PRAGMA user_version` appears in **no** `orchestration/*.py`. Unamended, `I3b` reddens a tracked invariant and leaves it red. |
| 9 | The fingerprint compares "a closed table set" | **Against the writer's declared set, not a literal**: `I3a` takes the store from 7 to 11 tables *after* `I2a` pins, so a literal seven-table list would refuse the store from `I3a`'s own commit. |
| 10 | The notice is "the page's banner line"; `IT-C1` says "first line"; `AC-02` says "above the H1's successor line" | **One position, one check**: the notice is the **first line of the banner block, immediately below the `#` H1** (line 3 today, because line 2 is blank), carried ahead of the retained derivation line. `IT-C1` is re-worded (§8.3); `AC-02` measures position, not a count. |
| 11 | `V15` "becomes false only when a second **package** imports the network stack" | **Already false on a literal reading** at the current blob: `tests/test_acpgen_gui.py:26` does `import socket`. The scan covers two roots and stays green. `I2b` must scope the sentence to the §4 package roots and to a module that exists only from the commit that lands it. |
| 12 | `OD-3` option 3 = keep the French mirror alone | **Struck.** `AGENTS.md` "Language" defines the mirrors as a **pair**; a `.fr.md` with no `.md` is not that object, and the claim that "le français porte le bloc `--phase`" dies at `I1a`, which adds `--phase` to the English file. Replacement option 3 keeps the pair and makes French the reference reading. |
| 13 | The `0777` store was reachable only through `OD-2` | **New `OD-4`, independent of `OD-1`.** Refusing the web surface leaves 851 802 bytes of unmasked request text readable by any local account, with no disposition — which `AGENTS.md` "Out-of-scope decisions" forbids. |
| 14 | Findings are not pinned before review, "because the gate is withheld and `OD-1` is open" | **Recorded, not authorised.** `I2a`'s seven clauses answer no operator decision: a pin of them is available now. The order is the operator's call — **new `OD-5`**. |
| 15 | `docs/tasks/orchestrator-gui.md` has two writers (`spec_specialist` creates, `documentalist` appends) | **One writer, the `documentalist`**, from creation; the gate record is transcribed **verbatim** as `### Annex A` (`AGENTS.md` "Documentation" admits no exception). |
| 16 | "One writer per file" (§5) | **One writer *slot* per path, exclusive or sequenced.** `pyproject.toml` is **sequenced** — the `achat-web-cli` plan's two hunks landed at `d6539bd`; T-4 appends one element and no `[project.scripts]` row. `tests/support/staticscan.py` and `tests/test_suite_size.py` have **no writer in this plan**. |
| 17 | `ARC-02` is checked by `grep -rn 'status_lines(' … \| grep -vc 'recover=False'` | **Measured twice instead**: the reader's public surface is asserted by an AST read of its class body **and** by `dir()`; adding `def lock` reddens. The grep-only row passes on an omission. |
| 18 | `I4`/`I5` test modules | **Named**: `test_orchweb_static_scans`, `test_orchweb_readstore`, `test_orchweb_pages` (`I4`), `test_orchweb_api` (`I5`), each with its planted-violation baseline. |
| 19 | `I5` is design no-impact | **Narrow design impact**: the payload is the only machine carrier of the endorsement (`recommended` as a boolean, masked but **un**truncated label, no rendered marker), and its `text` needs a column `I3a` did not name. A masking row is owed; a full design gate is not. |
| 20 | `I7` is design no-impact | **Narrow design impact**: it norms the console surface, so design reviews its wording and no width, cadence or conformance claim enters unmeasured. |
| 21 | Live store figures `attempts 26`, transcript files `76` | **28** and **78** at `d6539bd` (a live store; both move). The `"11.2"` locator is at `tests/test_spec_blob_pin.py:131`, not `:112`. |
| 22 | "the pin covers two files by bytes" | **Three documents** are pinned since `b82def9` (`spec/achat-web.spec` carries its own constants). |

---

## 1. Measurements this plan rests on

`PY` = `./.venv/Scripts/python.exe -B` (3.14.x). `cd tests && PY -m unittest …` is the only unittest form used (§6).

| Measurement | Command | Value |
| --- | --- | --- |
| Base | `git rev-parse HEAD` | `d6539bd…`; the plan step ran at `175c75b`→`cfd6b8a` |
| Named authority absent | `git ls-tree --name-only HEAD spec/ \| grep -c orchestrator_gui.spec` | `0` |
| Withdrawal | `git log --oneline -1 -- spec/orchestrator_gui.spec` | `bf2a923` |
| Authority pin | `git show HEAD:spec/acpgen_and_monitor.spec \| sha256sum`; `\| wc -l` | `2df8299c…` / `3304` |
| Pin history | `git show <rev>:spec/acpgen_and_monitor.spec \| sha256sum` + `\| wc -l` at `1aaa4e2`, `7ff8e79`, `e24f168`, `a0354c3` | `5364a72a…`/3251 (two back), `ce646b64…`/3298 (previous, unchanged at `e24f168`), `2df8299c…`/3304 |
| Part A excludes a web surface | `grep -n "A web interface\|no sockets, no network listener"` | `:282` and `:284` |
| Part A §2 vs Part B §2 | `grep -n '^## 2\. Scope'` | `:250` (A) and `:2114` (B) — every citation names its part |
| Part B control set | `grep -n '\*\*V[0-9]'` | `V7 :2984` … `V15 :3025` |
| `V15` names one importer | `sed -n 3025,3030p` | "`acpgen/gui.py` is the **single** module that may import `http.server`, `socket`, `socketserver` or `ssl`" |
| `V15` is already false on a literal reading | `git grep -n "import socket" -- 'tests/*.py'` | `tests/test_acpgen_gui.py:26` (also `tests/support/staticscan.py:37`) |
| The scan's roots | `sed -n '20,30p' tests/test_static_scans.py` | `("acpgen", "orchestration")` |
| `--no-stdin` has no normative home | `grep -c no-stdin spec/acpgen_and_monitor.spec` | `0` — but it **is** implemented: `__main__.py:132`, `:359-361` |
| Console still reads stdin | `git grep -c "input(" -- 'orchestration/*.py'` | `3`, all in `__main__.py` |
| Part A §11 headings | `grep -c '^### 11\.'` | `4` (`:937`, `:983`, `:1103`, `:1132`) |
| `§11.2` is a declared security heading | `grep -n '"11.2"' tests/test_spec_blob_pin.py` | `:131` (`:112` is `ACHAT_WEB_LINE_COUNT`) |
| Requirement grammar | `grep -n REQUIREMENT_RE tests/test_spec_truthup.py` | `:55` `^\*\*(R-A-\d\d) \(` |
| Free requirement IDs | `grep -o 'R-A-[0-9]*' spec/acpgen_and_monitor.spec \| sort -u` | `R-A-01`…`R-A-15`; `R-PD-*` → `0` |
| The ID walk and the keyword parity | `sed -n '467p;471,475p;645,649p' tests/test_spec_truthup.py` | `range(1, 16)`; keywords `==` items; asserts `4` |
| Dead `R-OG` IDs | `git show bf2a923^:spec/orchestrator_gui.spec \| grep -oE 'R-OG-[0-9]+(\.[0-9]+)*' \| sort -u \| wc -l` | `41` unique (63 occurrences, 7 sections); `0` in the authority |
| `orchestration/` may not open a socket | `sed -n 80,81p tests/test_static_scans.py` | `_scanned("orchestration", NETWORK_MODULES) == set()` |
| Wheel confine | `git show HEAD:pyproject.toml \| grep -n include` | `:27 include = ["acpgen*", "achat*", "achat_web*"]` (landed at `d6539bd`) |
| Store is populated | `sqlite3 mode=ro` probe | `runs 8`, `steps 48`, `attempts 28`, `agents 16`, `tokens 0`, `sandboxes 0`, `run_env 0` |
| Store identity | same connection | `journal_mode delete`, `application_id 0`, `user_version 0`, 7 tables |
| Store modes | `ls -ld`; `stat -c '%a'` | `drwxrwxrwx`; `777`; mount `9p`/drvfs, so `state.py:65-75` cannot make it stick |
| Unmasked content | `mode=ro` probe | `max(length(request))` 204 317, `sum` 851 802; 4 of 8 match `password`/`hunter2`; 16 `agents.command` lines |
| Lock files | `ls .acp-orchestrator/*.lock \| wc -l` | `24`, 0 bytes each (`worker_lock`, `state.py:44-59`) |
| Transcripts | `find .acp-orchestrator/transcripts -type f \| wc -l` | `78` files, masked at write |
| `drop_run` delete list | `sed -n 232,240p orchestration/state.py` | seven statements, `BEGIN IMMEDIATE`, `PRAGMA foreign_keys = ON` (`:71`) |
| Cascade fires only with the pragma | in-memory reproduction | `ON` + no delete → `IntegrityError`; `OFF` + no delete → orphan survives; explicit delete → clean both ways |
| Token consumption is a write | `sed -n 582,601p orchestration/state.py` | `BEGIN IMMEDIATE`, single-use, sha256 digest |
| Projection has a write path | `sed -n 81,92p orchestration/views.py` | `status_lines(..., recover=True)` → `store.lock()` + `store.recover()`; a reader must serve `current`, `run`, `steps`, `list_runs`, `history`, `attempt`, `directory`, `close` |
| The stamp cannot be a reader's act | `mode=ro` + `PRAGMA application_id = 1` | `OperationalError: attempt to write a readonly database` |
| `achat`'s application id | `grep -n APPLICATION_ID achat/monitoring/state.py` | `0x41434854` / `user_version 1`; reuse would make its gate admit an `orchestration` store |
| An invariant the stamp would redden | `sed -n '306,309p' tests/test_orchestration_phase_migration.py` | `assertNotIn("PRAGMA user_version", …)` over `orchestration/*.py` → today `[]` |
| Maskers | `grep -rn 'REDACTED = ' --include=*.py` | `orchestration/transcripts.py:67`, `achat/monitoring/redact.py:15`, `acpgen/log.py:27` |
| `recommended` has no producer | `grep -rc recommended orchestration/*.py` | `0` everywhere |
| Design registry | `grep -rh '^surface:' docs/design \| wc -l`; `ls docs/design/as-built/*.md \| wc -l` | `5` markers; `7` pages |
| Registry count literals | `sed -n '391p;457p;461p;472p;499p' tests/test_design_checklist.py` | `5`, `5`, `6`, `5`, `8` — four move, the floor does not |
| The locator rule's real test | `cd tests && PY -m unittest test_design_checklist.DerivationTests.test_every_artifact_carries_one_locator_resolving_to_one_heading` | `Ran 1 test`, `OK`; sweeps `rglob("*.md")`, skips only `README.md` |
| Duplicated authority headings | the module's own resolver over the authority | `111` headings; duplicates `## 1. Goal`, `## 2. Scope`, `## 3. Glossary`, `### In scope` |
| Live dead citations | `git grep -n 'orchestrator_gui\.spec' HEAD -- 'spec/*.md' 'agents/' \| grep -vc '^HEAD:spec/orchestrator_gui'` | `8` at `d6539bd`; **`4`** at `e4ae175` (the concurrent run repaired the four in the authority and monitoring mirrors) |
| The record's occurrences | `git show HEAD:CHANGELOG.md \| grep -c 'orchestrator_gui\.spec'`; `grep -c '^## '` | `9`; `1` (`## [Unreleased]` holds all nine) |
| No container assets | `git ls-files \| grep -ci docker`; `grep -c docker spec/acpgen_and_monitor.spec` | `0`; `0` |
| No listener package | `git ls-files 'orchweb/*.py' \| wc -l` | `0` |
| Three scan modules today | `ls tests/test_*static_scans.py` | `test_static_scans`, `test_achat_static_scans`, `test_web_static_scans` (the last landed at `d6539bd`) |
| Guard suite | `cd tests && PY -m unittest test_spec_blob_pin test_static_scans test_design_checklist test_design_asbuilt test_release_docs test_spec_truthup` | `Ran 165 tests`, `OK`; per module `28 / 12 / 31 / 23 / 20 / 51` |
| The root form fails for a scanned root | `PY -m unittest tests.test_static_scans` vs `cd tests && PY -m unittest test_static_scans` | `ModuleNotFoundError: No module named 'support'` vs `Ran 12 tests`, `OK` |
| A missing root scans as `set()` | `modules_importing(<absent root>, …)` | `set()` — an equality assert passes vacuously |
| Phase refusals | `sed -n '45,46p;501,507p' orchestration/__main__.py` | fixed → `1`; operand → `2`; both strings verbatim |
| `achat transcript` has no follow | `PY -m achat transcript --help` | `--raw --last --ordinal` only |
| The follow ships elsewhere | `grep -n follow orchestration/__main__.py` | `:145` `orchestration transcript --follow` |
| `spec/achat-web.spec` | `git ls-tree --name-only HEAD spec/ \| grep achat` | **tracked** (`5ef03cf`) — the authority's `:1135` citation resolves at HEAD |

---

## 2. Scope

### 2.1 In scope

1. **`I0`** — the spec-gate record at the current blob, released as an annex of the task note (no `spec/` write by the `spec_specialist`).
2. **`I1a`, `I1b`, `I1c`** — the truth landing: the two mirrors repaired (not merely annotated), the live dead citations (**4** at `e4ae175`; 8 at `d6539bd`, four of them repaired by the concurrent run's `e4ae175`), the changelog annotations, the index convention row, and the design registration of the shipped-but-unregistered `agent-monitoring` surface.
3. **`I2a`** — one authority write: `### 11.5` carrying **seven** clauses `R-A-20`…`R-A-26`, the test re-derivations it forces, the re-pin, and both authority mirrors.
4. **`I3a`, `I3b`** — the register in code: table, renderer and console verb, then the `recommended` producer, masking at write, and the writer-side identity stamp.
5. **`I7`** — the end-of-run authority documentation `AGENTS.md` mandates: a **second** authority write, sequenced after `I2a`.
6. **`I2b`, `I4`, `I5`** — the surface: the scope wording, the file list and the Part B clauses in one blob; the `orchweb/` package with its design registration; the hub read API — **only** after `OD-1`, and `I4`/`I5` also after `OD-2`.

### 2.2 Refused or withdrawn, each with its clause, its owner, and what would reopen it

| # | Refused | Refusing text | Owner | Reopens when |
| --- | --- | --- | --- | --- |
| 1 | A container-served surface, a published port, `docker build`/`docker run`, a read-only state mount | Part A §2 `:282-284`; `AR-02` (architect, final under rule 1); no tracked `Dockerfile`; the authority mentions `docker`/`container` **0** times | `architect` | an authority clause admits a container, which `AR-02` says it cannot today |
| 2 | Provider API-key entry, replacement or removal from a page | `§10` item 5 *Secrets* (`:907-912`); `SEC-03`; the only citation the request offers (`R-OG-4.3`) resolves to nothing | `itso` — never | nothing: a secret on a served page is barred outright |
| 3 | Editing `agents/*.md` from a browser, even behind a draft | `SEC-04`; eleven self-binding governance profiles | `itso` | an authority clause and an ITSO review of the write path |
| 4 | Any route that mints, extends, lists **or consumes** a token | `§10.2`; `SEC-02`, `AR-04`, `ARC-04`, `IT-N10` | `itso` | a transport that terminates inside the single writer (**not** this cycle: `I6`) |
| 5 | Ollama controls (start / stop / pull / uninstall / measure) **and** the "Olloma: docker traffic monitoring and inspect" line | `§10` item 2 (`:894-897`) spends the single state-changing GUI action; no authority clause exists; `PD-R-09` | `itso` | an authority clause awarding a second state-changing action |
| 6 | Replacing or removing the tkinter monitoring GUI | `§16` owns it (`spec:1312`); `V7`–`V15` govern `acpgen gui` only | `product_designer` — additive only | an authority clause retiring `§16` |
| 7 | Any `0.0.0.0` bind, any address from the environment or from configuration | `V7` (`:2984-2988`); `AR-03` | `architect` | an authority amendment naming another literal address |
| 8 | Any `<script>`, `<form>`, `<input>`, `<button>`, `http-equiv="refresh"`, inline style, external URL, `Refresh:`/timer header, `aria-live` region | `V11` (`:3005`), `V12` (`:3010`), `V13`; `PD-R-05` | `product_designer` | `V11`/`V12`/`V13` move **in one blob with the pages**, plus a designed pause/stop control (SC 2.2.2) |
| 9 | Launching a run on a `.spec`/`.md` file from a page | `V10` (`:3000-3004`) admits no `POST` path; `V14` (`:3020`) bars any route reaching a command | `architect` | a page route would need `V10`, `V14` and the single-action budget re-opening; the console `create` + `start FILE` stays the path |
| 10 | The 1-second automatic refresh **on a served page** | `V11`/`V12`; WCAG 2.2 SC 2.2.2; `PD-R-05` | `product_designer` | `V12` admits a mechanism **and** a pause/stop control is designed |
| 11 | The `spec/monitoring.spec` GUI (`achat monitor`) — the request says it is not built | the request's own words; Part C pointer | nobody — out | the operator asks for it with its own spec pass |
| 12 | A decision/question log written to `/docs/<spec_name>.spec` | one release authority (`AUTHORITY_SPEC_PATH`, `orchestration/delivery.py:42`); the gate reads `spec/` only; a pushed `.spec` is irrevocable and unmaskable | `spec_specialist` + `itso` | an authority amendment moving `AUTHORITY_SPEC_PATH` |
| 13 | **`I6`, the hub answer route, this cycle** | `IT-N10`, `ARC-04`, `DV5-C3`: no transport terminating inside the writer and no consumer of a delivered answer | `itso` | a later run that lands the transport and the consumer |
| 14 | Any change to the **content** of the eleven role profiles | `SEC-04`; a path repair inside `agents/spec_specialist.md` is a factual correction, reviewed by `itso` | `itso` reviews the diff | — |

### 2.3 Where each requested element lands

| Requested (French mirror) | Delivered by | Status |
| --- | --- | --- |
| List runs, per-step status, transcript viewer, redaction | `achat runs list`, `achat status --watch`, `achat show`, `achat transcript`; `orchweb/` in `I4` | terminal today; page after `OD-1` |
| Transcript **live follow** | `orchestration transcript --follow` (`__main__.py:145`) and the `§16.8` live tail — **not** `achat transcript`, which has no `--follow`; the page states "last lines as of …", with the reload link | shipped, terminal; the page cannot tail (§2.2 rows 8 and 10) |
| "Rafraîchi chaque seconde" | `status RUN_ID --watch` (`sleep(1)`); `agent-monitoring --interval 1`; the page carries one server-rendered `Status as of` line and one reload link | **shipped, terminal**; the page cannot carry it (§2.2 row 10) |
| Pending decisions with numbered options and the endorsed one marked | `I2a` clauses `R-A-24`/`R-A-25` + `I3a` renderer and verb; page in `I4` | console after `I3a`, page after `OD-1` |
| Where an answer is given | the page states, beside the options, that answers pass through the `operator_delegate` in the primary thread; the hub read payload carries the endorsement as data (`R-A-24`, `I5`) | `I4`/`I5` after `OD-1` |
| Browse `agents/*.md` with the dimension each gates | `agents/` on disk; GET-only page in `I4`, one list plus a "gates" column | page after `OD-1` |
| Profile edit behind a draft and a confirmation | — | **refused** (§2.2 row 3) |
| Hub REST API: status, questions, answer delivery, jobs | `I5` read (status, questions, retries, elapsed, decision registry); **answer route withdrawn** (§2.2 row 13) | after `OD-1` **and** `OD-2` |
| AI providers page (7 cards, subscription or key, usage, Tester) | — | **deferred** by rule: no authority clause states it. Substitute named: the provider CLIs on the machine stay the truth and `agents/*.md` the profile inventory (`./host_bridge/agent_clis_setup.sh` does not exist: `git ls-files \| grep -ci host_bridge` → `0`) |
| Ollama model card | — | **deferred** by rule (§2.2 row 5); substitute named: Ollama stays usable outside this product's UI |
| "Déclencher un flux sur les .spec ou .md" | — | **refused** (§2.2 row 9) |
| `--no-stdin`; phase recorded per run and immutable | shipped (`__main__.py:132`, `:359-361`; `### 11.2`, `R-A-12`–`R-A-14`); `--no-stdin` gains its clause as `R-A-20` | `I2a` |
| Container, published port, loopback-only bind | — | **refused** (§2.2 row 1); a local process |
| MCP stdio server and the control/maintain verbs | shipped under Part C: `achat mcp`, `achat issue-token`, `achat stop\|resume\|retry`, `achat rotate-transcripts`; untouched by this plan | already delivered |
| The console, the ACP flow and the eleven profiles documented in the authority | `I7` | owed by `AGENTS.md`; absent today |

### 2.4 The three French-only elements

| Element | FR line | Authority basis | Disposition |
| --- | --- | --- | --- |
| The `--phase` block | `:28-36` | **Shipped and normative** (`### 11.2`, `R-A-12`–`R-A-14`; `__main__.py:45,46,501,507`; refusal strings verbatim) | **Add to the English mirror**; nothing else owed. The French text omits `unrecorded` from the provenance set (`state.py:30`) — corrected in `I1a`. |
| "Les questions et décission sont log dans /docs/<spec_name>.spec" | `:27` | none; the path cannot exist (§2.2 row 12) | **Refused**, with a pointer to the register (`I3a`) and the task note |
| "**Olloma** : docker traffic monitoring and inspect" | `:54` | none; a misspelling; a control surface would spend the single state-changing action | **Refused** (§2.2 row 5), one sentence, no silent drop |
| The `R-OG-*` citations | `:92`, `:128` | `0` resolve anywhere; 41 unique in the withdrawn file | Repointed by `I1a` to `spec/acpgen_and_monitor.spec` by heading |

---

## 3. Decisions

### 3.1 Resolved by an active rule (`auto`, with the determining rule)

| Decision | Resolution | Determining rule |
| --- | --- | --- |
| Where this component's normative text lives | A Part A amendment of `spec/acpgen_and_monitor.spec`; no new component spec | withdrawal record §2.9; `AGENTS.md` one-authority |
| Container or process | **Local process**; the operator is owed a notice, not a question | rule 1 — `AR-02` final |
| Where the listener lives | **`orchweb/`**, a new top-level package: `server.py` the sole network importer, `pages.py` no `sqlite3` and no network, `readstore.py` the only other `sqlite3` knower, `api.py` the machine routes, `__main__.py` the entry | rule 2 — `SEC-05`; `tests/test_static_scans.py:80-81`; `AR-01`; `DV5-05` |
| Route surface | Read-only `GET` routes; **no mutating route this cycle**; no token-minting route | rule 1 — `AR-04`, `AR-05`, `ARC-04`; rule 2 — `V10`, `V14`, `IT-N10` |
| The scope amendment's size | Part A `§2` + `§4` **and** Part B `V10`, `V12`, `V15` in **one blob** | `ARC-01`, `DV5-06` |
| Refresh | **No automatic refresh**; one `Status as of` line, one `GET` reload link, `Cache-Control: no-store` | rule 3 — `PD-R-05`; rule 2 — `V11`/`V12`; SC 2.2.2 |
| The reader's contract | Clone the **connect protocol** of `achat/monitoring/state.py:304-320` only; assert a fingerprint it measures (`R-A-22`); never construct `Store`; pass `recover=False`; expose exactly `{current, run, steps, list_runs, history, attempt, questions, close}` and **no** `lock`/`recover`/write method | `DBA-02`, `DBA-03`, `ARC-03`, `DV5-13`, `TS-R-05` |
| Mask before render | Every served and printed line passes `§16.8 R-A-03` (`:1597`); one masked form, through `orchestration/transcripts.py`; an answer **and a question's text** are masked at write | rule 2 — `SEC-01`, `SEC-08`, `IT-N12`, `R-A-23` |
| New state tables | Deleted by an **explicit statement inside `drop_run`'s transaction**, before the row they reference; `ON DELETE CASCADE` is defence in depth | `R-A-21`, `DBA-01`, `TS-R-05` |
| The register's key | `(run_id, attempt_id, ordinal)`; one `recommended` per question as a partial unique index; the question row carries its own `text`; an audit row without a foreign key | `DBA-01`, `DBA-03`, `DV5-15`, `TS-05` |
| The fingerprint's table set | Against the **set the writer declares** (exported at `I3a`/`I3b`), never a literal seven: `I3a` takes the store from 7 to 11 tables after `I2a` pins | `DBA-06` |
| The identity stamp | `R-A-26`; inside `write()`'s transaction, idempotent, one-way by clause wording; its `application_id` must differ from `achat`'s `0x41434854` and is asserted so | `DBA-03`, `DBA-04` |
| `(recommended)` presentation | Numbered options, the endorsed one carrying the literal ASCII ` (recommended)`; reserved before truncation; never colour, weight or a glyph; no marker when the producer set none | rule 3 — `PD-13`, `R-A-24`/`R-A-25`; `agents/operator_delegate.md` rule 2 |
| Design registration | One surface per commit: `I1c` registers `agent-monitoring`; `I4` registers the web surface, in the same commit as its code | rule 3 — `PD-12`, `PD-R-03` |
| A design artefact's locator | Exactly one authority heading, which must already be unique; a web intent page cannot be written before `I2b` lands a unique heading | `PD-R-04`; `tests/test_design_checklist.py:493` |
| `--no-stdin`'s home | A **new `### 11.5`**, never `§11.2` (declared security heading, `tests/test_spec_blob_pin.py:131`) and never a change to `§2`, `§10`, `§16.8` or Part B `§20.2` | rule 11 — `SS-02`, `SS-09` |
| Requirement IDs | **Seven contiguous `R-A` ids, `R-A-20`…`R-A-26`**, in reading order of `### 11.5`. No `R-PD-*` id is pinned: `REQUIREMENT_RE` scans `R-A` only, so a foreign prefix is invisible to the scan and reddens the keyword parity (`tests/test_spec_truthup.py:471-475`). Because the mint starts at 20, `:467` is re-derived to an explicit tuple naming the `R-A-16`…`R-A-19` hole `D-19` reserves. Consequence: landing `I2a` moves `D-19`'s boundary, so the `achat` plan renumbers from **`R-A-27`** and re-derives `^### 11\.` from `5`. Owner: `spec_specialist`, at the write, recorded in the note. | `SS-07`, `SS-08`, `D-19`, `DOC-13` |
| The notice's position | The **first line of the banner block, immediately below the `#` H1** (line 3 today; line 2 is blank), ahead of the retained derivation line, one blockquote line, un-reworded per page: `> **Not in force:**` / `> **Non en vigueur :**` | `SS-10`, `IT-N14`, `DOC-07`; no test reads a mirror, so the acceptance row is the enforcement |
| `V15`'s scope | Rewritten in `I2b` to name the **§4 package roots** and the single module the §4 list enumerates, "which exists only from the commit that lands it"; `tests/` and `build/` are outside its subject | `IT-N15`, `TL-R-24` |
| The two authority writes | **Two blobs, `I2a` first, `I7` second**; two re-pin pairs, two gate passes, two ITSO re-verdicts | rule 11; `DOC-14`, `SS-R-04` |
| The task note | **One writer, the `documentalist`**, from creation; the gate record is transcribed verbatim as `### Annex A` | `DOC-23`; `AGENTS.md` "Documentation" |
| The two residual mirrors | Repaired in place by their owner in `I1a`; deletion remains the operator's (`OD-3`) | rule 4 — `SS-03`, `DOC-19` |
| The eight live dead citations | Corrected in place, same landing; `CHANGELOG.md` is a **record** and is annotated, never corrected | rule 2 — `TS-R-11`, `DOC-26` |
| The withdrawn component | Re-enters only through the `§2` gate | rule 4 — note §2.9 |
| The provider, Ollama and "Olloma" pages | **Deferred** by rule, refusing clause, owner and substitute named — not silently dropped | rule 4; `AN-01`, `DE-N3`, `PD-R-09`, `PD-R-11` |
| Version | None claimed; `v2.3.0` is delivered | `AGENTS.md` "Task branches and releases" step 4; `DOC-22` |
| Pipeline impact | **Nil** — no RDV/`CDC_view`/Oracle path is touched (`git grep -in "rdv\|cdc_view\|oracle" -- orchestration/ achat/` → 0) | `dba_dwh_specialist` |

### 3.2 Outstanding — operator decisions (French, no `recommended` option)

Rule 6 lets a rule or a gatekeeping role's endorsed recommendation answer an OD. Marking an option "recommended" here would answer the question in the act of posing it, which is what `agents/operator_delegate.md` forbids for a decision that belongs to the real operator. Each of the five is therefore posed **unmarked**, and the `operator_delegate` must return it to the operator.

**OD-1 — Ouvrir la surface web locale dans l'autorité ?**
La Part A §2 exclut aujourd'hui toute interface web (`:282-284`), et `V10`/`V12`/`V15` en Part B interdisent la forme même de ce que la demande décrit. Sans cet amendement, la surface web n'a aucun domicile normatif.

1. **Autoriser** l'écriture unique qui ouvre la surface : Part A §2 et la liste §4, plus `V10`, `V12` et `V15` réécrits dans le même blob (adresse littérale `127.0.0.1`, méthodes et routes énumérées, un seul importateur réseau, aucune route mutante). Puis livrer `I2b`, `I4`, `I5`.
2. **Ajourner** : livrer maintenant les huit incréments sans autorité nouvelle (`I0`, `I1a`, `I1b`, `I1c`, `I2a`, `I3a`, `I3b`, `I7`) et rouvrir la surface dans une exécution ultérieure.
3. **Refuser** : la console et la GUI tkinter §16 restent les seules interfaces ; `I2b`, `I4` et `I5` sont abandonnés **par écrit**, avec leur ligne au `CHANGELOG.md`.
4. Autre (précisez).

**OD-2 — Accepter le résidu d'écoute sur la boucle locale, et à quelles conditions ?**
Mesuré : `.acp-orchestrator` et `state.sqlite3` sont en `0777`, le `chmod` du code est sans effet sur ce montage 9p, et le magasin contient 8 runs dont les textes de demande (851 802 octets au total, 204 317 pour le plus long) et 16 lignes de commande d'agents, non masqués. Toute écoute ajoute un chemin de lecture sans contrôle d'accès. L'ITSO ne peut pas accepter ce résidu lui-même : l'acceptation doit être **nominative**, bornée dans le temps, et sa condition de réouverture doit être un fait d'hôte.

1. **Accepter**, nominativement (nommez-vous), borné à 90 jours, avec réouverture si un second compte local accède à l'arbre, si un conteneur tourne en `--network host`, ou si une écoute est proposée ; **et** faire corriger les modes de l'hôte (`0700`/`0600`) avant le premier démarrage.
2. **Accepter sans corriger** les modes : la surface refusera de démarrer (`IT-N7`) ; le refus est documenté et `I4`–`I5` restent bloqués.
3. **Refuser** le résidu : aucune écoute ; `I2b`, `I4` et `I5` abandonnés.
4. Autre (précisez).

*Si `OD-1` reçoit l'option 2 ou 3, `OD-2` devient sans objet et `OD-4` porte seul le sort du magasin.*

**OD-3 — Sort des deux miroirs `spec/orchestrator_gui.md` et `spec/orchestrator_gui.fr.md` ?**
La réparation (bandeau, ligne de dérivation recorrigée, suppression du paragraphe d'autorité recopié, ajout du bloc `--phase` à l'anglais) est décidée par la règle et sera faite dans tous les cas. Reste la **suppression** des fichiers, qui est irréversible.

1. **Conserver** les deux fichiers réparés (précédent : notice de correction, `docs/README.md`) ; leur contenu supplanté reste lisible.
2. **Retirer** les deux fichiers, avec une ligne `Removed` au `CHANGELOG.md` et le renvoi à la note du cut §2.9.
3. **Conserver la paire** et faire du français la lecture de référence : `spec/orchestrator_gui.fr.md` reste la page que l'opérateur lit, `spec/orchestrator_gui.md` reste l'original anglais dont elle dérive, aucune suppression. *Retirer l'anglais seul n'est pas offert* : cela défait la paire bilingue que définit `AGENTS.md` (« Language ») et ne laisse qu'une exception sans règle de base ; une forme « français seul » exigerait d'abord un amendement d'`AGENTS.md`, décidé séparément.
4. Autre (précisez).

**OD-4 — Sort du magasin lisible par tout compte local (indépendant de la surface web) ?**
Mesuré aujourd'hui, **sans aucune écoute** : `.acp-orchestrator` et `state.sqlite3` répondent `0777` sur un montage 9p où le `chmod` du code est sans effet ; le magasin contient 8 runs dont les textes de demande ne sont pas masqués (851 802 octets ; 4 sur 8 contiennent `password` ou `hunter2` en clair) et 16 lignes de commande d'agents. Refuser la surface web ne change rien à cette exposition, qui n'a aujourd'hui aucune disposition.

1. **Corriger maintenant** : déplacer la racine d'état hors du montage `/mnt/c`, puis faire vérifier par le code, après `chmod`, que le répertoire est `0700` et le fichier `0600`, avec refus d'écrire sinon.
2. **Traiter séparément** : ouvrir une tâche dédiée, avec son incrément et sa revue ITSO ; le magasin reste `0777` en attendant et aucune écoute n'est autorisée.
3. **Laisser en l'état** : acceptation nominative (nommez-vous), bornée à 90 jours, rouverte si un second compte local accède à l'arbre, si un conteneur tourne en `--network host`, ou si une écoute est proposée ; consignée dans la note de tâche.
4. Autre (précisez).

**OD-5 — L'ordre de la phase : épingler les clauses avant l'approbation, ou autoriser le report ?**
`AGENTS.md` (« Planning ») demande que chaque constat bloquant soit épinglé dans la spec **avant** la soumission du plan revu. Les sept clauses de `I2a` ne dépendent pas d'`OD-1` : l'épinglage est donc disponible immédiatement. v5 affirmait le contraire et présentait le report comme une conséquence légitime ; le Project Lead a jugé que cette affirmation n'était pas autorisée.

1. **Épingler d'abord** : la `spec_specialist` écrit `### 11.5` (`R-A-20`…`R-A-26`) maintenant, la porte repasse au nouveau blob, une revue de delta couvre l'écriture, puis l'approbation porte sur le reste.
2. **Autoriser le report** avec réservation écrite : propriétaire `spec_specialist`, condition de réouverture = le moment où l'écriture `I2a` est planifiée, consignée dans la note de tâche et dans l'état du run.
3. Autre (précisez).

**Notices owed, not asked:** the container will not be delivered (`AR-02`); the questions/decisions log will not be a `docs/<spec_name>.spec`; the provider and Ollama cards are deferred, replaced by the CLIs on the machine and by `agents/*.md`; `I7` will move the pin a second time and owes its own ITSO re-verdict; the second-by-second refresh and the live transcript tail stay terminal properties, with `Status as of` plus a reload link on a page.

---

## 4. Increments

Conventions: `PY = ./.venv/Scripts/python.exe -B`; `cd tests && PY -m unittest …` for every suite; previews under `build/previews/`. A preview that touches the store uses a **temporary root**, never `.acp-orchestrator`.

### I0 — "The gate pass at the blob we actually have" *(no `spec/` write)*

- **User outcome:** the phase that follows starts on a specification somebody has read at the current blob, and the record says so.
- **Owner:** `spec_specialist` — **no file**; its gate record (phase, files under `spec/`, `git rev-parse HEAD`, sha256 and line count, differs-from-previous, findings, verdict) is released to the `documentalist` as the annex of `docs/tasks/orchestrator-gui.md`. **Depends on:** nothing. **Gate:** its own record.
- **Changes:** the record names the pair `2df8299c…`/3304 and states it differs from the previous pin `ce646b64…`/3298 (`7ff8e79`, unchanged at `e24f168`). Findings that live only in a plan have no text to gate (`TS-12`), which is why `I2a` and `I7` owe a second pass each.
- **Test steps and expected:** `git show HEAD:spec/acpgen_and_monitor.spec | sha256sum` → `2df8299c…`; `| wc -l` → `3304`; `git status --porcelain -- spec/` → empty; the record names both and states complete/unambiguous/consistent.

### I1a — "The mirrors stop claiming authority, and stop contradicting it" *(no authority write)*

- **User outcome:** a reader of `spec/` cannot mistake either mirror for the governing text, and no live page cites a withdrawn path or a rule the authority never stated.
- **Owner:** `spec_specialist` — `spec/orchestrator_gui.md`, `.fr.md`, `spec/acpgen_and_monitor.md`, `.fr.md`, `spec/monitoring.md`, `.fr.md`, `spec/achat-web-cli.md`, `.fr.md`, `agents/spec_specialist.md`. **Depends on:** `T-0d`; `OD-3` for the deletion half only. **No pin move:** the pinned files are covered by bytes, so the mirrors move no pin and owe no ITSO re-verdict.
- **Changes:** the notice as the **first line of the page's banner block, immediately below the H1** — exactly one blockquote line, `> **Not in force:** …` (English) / `> **Non en vigueur :** …` (French), carried ahead of the retained derivation line and un-reworded from the template `I1b` registers; the H1 and that derivation line re-pointed rather than left asserting derivation from an absent file; the pasted authority paragraph removed from both GUI mirrors; the `--phase` block added to the English mirror; the `/docs/<spec_name>.spec` claim, the "Olloma" line **and the unevidenced `WCAG 2.2 AA` claim for the unbuilt `achat monitor` window** withdrawn with one sentence each; the eight live dead citations repointed by heading; the profile's own citation repaired.
- **Preview:** the diff plus the first four lines of both mirrors.
- **Test steps and expected:**
  - `sed -n '1p;3p' spec/orchestrator_gui.md` → the `# ` H1 on line 1, `> **Not in force:` on line 3; `.fr.md` → `> **Non en vigueur :` on line 3.
  - `grep -cE '^> \*\*(Not in force|Non en vigueur)'` → `1` each.
  - `git grep -n 'orchestrator_gui\.spec' HEAD -- 'spec/*.md' 'agents/' | grep -vc '^HEAD:spec/orchestrator_gui'` → `0` (**4** at `e4ae175`: `agents/spec_specialist.md` twice, `spec/achat-web-cli.md`, `spec/achat-web-cli.fr.md`; `8` at `d6539bd`, the extra four in the authority and monitoring mirrors, repaired by the concurrent run at `e4ae175` — the landing re-measures before editing and neither re-does nor undoes that repair).
  - `grep -c 'release authority of the repository' spec/orchestrator_gui.md` → `0`; `grep -c 'décission\|Olloma\|WCAG 2.2 AA' spec/orchestrator_gui.fr.md` → `0`.
  - the pinned files' sha256 and line count unchanged; `cd tests && PY -m unittest test_release_docs test_spec_blob_pin test_spec_authority` → OK.
- **Gate:** `documentalist` wording review + `tester`.

### I1b — "The changelog and the index tell one story" *(no authority write)*

- **User outcome:** the changelog stops describing a withdrawn component in the delivered tense without deleting a historical record, and the index registers the notice convention.
- **Owner:** `documentalist` — `CHANGELOG.md`, `docs/README.md`, and `docs/tasks/orchestrator-gui.md` (sole writer from `T-0d`, appending §2–§10). **Depends on:** `T-0d`.
- **Changes:** the withdrawal notice sits **directly under `## [Unreleased]`**, governing every occurrence of `orchestrator_gui.spec` in the file (nine today), plus one appended annotation on each **present/delivered-tense** bullet (`:148`, `:166`, `:229`, `:483`, `:491` at `d6539bd`; the four bullets that already state the withdrawal get none); anchored **by content**, never by line number and never a deletion; one row in `docs/README.md`'s "Documentation conventions" registering the withdrawal-notice template beside the correction-notice one; the note completed with the ten sections of the contributions §B.8, including the four `AGENTS.md` mandates.
- **Preview:** `git diff --stat` (insertions only) plus the notice and one annotated bullet.
- **Test steps and expected:** `grep -c '^## ' CHANGELOG.md` → `1`; `git diff --numstat <base>..<SHA> -- CHANGELOG.md` → insertions only; `grep -cE '^\*\*(Citation corrected|Not in force)'` → `≥5`; `grep -c 'orchestrator_gui\.spec' CHANGELOG.md` → `9` (unchanged: none deleted, none re-pointed); `grep -c '^## ' docs/tasks/orchestrator-gui.md` → `10`; `cd tests && PY -m unittest test_release_docs` → OK.
- **Gate:** `documentalist` + `tester`. **Note:** the file is held by a concurrent run; the landing rebases, never rewrites that run's bullets.

### I1c — "The shipped surface stops being invisible" *(design, no `OD-1`)*

- **User outcome:** the tkinter monitoring GUI that ships as `orchestration agent-monitoring` gets the design record every other shipped surface has.
- **Owner:** `product_designer` — `docs/design/agent-monitoring.md`, `docs/design/as-built/agent-monitoring.md`, `docs/design/as-built/index.md`, `docs/design/README.md`, `docs/design/component-inventory.md`, `tests/test_design_checklist.py`, `tests/test_design_asbuilt.py`. **Depends on:** nothing — `§16` already governs the surface.
- **Changes:** `surface: agent-monitoring` with a `Derived from:` locator on the single `§16` heading (`## 16. Monitoring GUI (L5 — implemented)`, which resolves to exactly one heading today); the as-built page with `measured` and `blocked (BLK-AT-TRAVERSAL)` rows; the registry dict `SURFACE_PAGES` + 1; **four** count literals — `:391 5→6`, `:457 5→6`, `:472 5→6`, `:461 6→7` — and their wording (`:387`, `:392`, `:397`); the `:499` floor `8` untouched; `AS_BUILT_PAGES` + 1 and the `:289` test name in `test_design_asbuilt.py` (no count literal lives there).
- **Preview:** the diff and `grep -rh '^surface:' docs/design | wc -l`.
- **Test steps and expected:** markers `5 → 6`, set equality between declared and planted; `cd tests && PY -m unittest test_design_checklist test_design_asbuilt` → OK (54 tests today); no page claims conformance for a check recorded as blocked.
- **Gate:** `documentalist` + `tester`.

### I2a — "What already ships gains its normative home" *(one authority write)*

- **User outcome:** the console's no-stdin rule, the register and the two presentation rules become requirements a reader can find, with the presentation fixed before any renderer is written.
- **Owner:** `spec_specialist` — `spec/acpgen_and_monitor.spec`, `tests/test_spec_blob_pin.py`, `tests/test_spec_truthup.py`, `spec/acpgen_and_monitor.md`/`.fr.md`.
- **Depends on:** `T-0d`, `T-1a`, `T-1c`, **and `OD-5`**. Touches no `§2`, `§10`, `§16.8` or `§20.2` hunk.
- **Changes:** a new `### 11.5` carrying seven clauses in house form (lowercase parenthetical title, exactly one RFC 2119 keyword per item, one `*Check:*` per item, zero keywords outside them): `R-A-20` `--no-stdin`; `R-A-21` the explicit delete inside `drop_run`'s transaction for every table referencing `runs(id)`; `R-A-22` the reader's measured fingerprint admitting both header shapes, expressed against the writer's declared table set; `R-A-23` one masked form, the mask at write; `R-A-24` the literal ASCII ` (recommended)`, reserved before truncation, at most one per question; `R-A-25` no marker when the producer set none; `R-A-26` the writer's additive one-way identity stamp, its `application_id` distinct from `achat`'s. Plus the `questions` and `start … [--no-stdin]` lines in the §11 CLI block; the ID decision recorded (and `D-19`'s boundary noted as moved to `R-A-27`); the forced test edits of §6 AC-39; the re-pin; both authority mirrors regenerated.
- **Preview:** the predicted red/green triple — green at base, red after the clause text alone (`test_spec_blob_pin`), green after the re-derivation.
- **Test steps and expected:** `grep -c no-stdin` → `≥1` (today `0`); `grep -c '^### 11\.5 '` → `1`; `grep -c '^### 11\.'` → `5`; `cd tests && PY -m unittest test_spec_blob_pin` → red **before** the re-pin, OK after; `test_spec_truthup` → OK with the seven ids registered; `git diff -U0` touches no `§2`, `§10`, `§16.8` or `V7`–`V15` hunk.
- **Gate:** spec gate at the new blob; ITSO re-measure and re-issue; `documentalist`.

### I3a — "The questions a run is blocked on become data" *(no socket)*

- **User outcome:** an open operator decision or clarification is persisted with its numbered options, one console verb prints them, and the printed form is readable in an 80-column terminal.
- **Owner:** `developer` — `orchestration/state.py`, `views.py`, `__main__.py`, `tests/test_orchestration_questions.py`. **Depends on:** `I2a`.
- **Changes:** the register tables (key `(run_id, attempt_id, ordinal)`; the question row carries `text`; option rows carry `ordinal`, `label`, `recommended` as `INTEGER CHECK (0,1)` with a partial unique index for at most one per question; an audit table without a foreign key); the writer exports its declared table set so `R-A-22` is derived, not duplicated; the explicit delete inside `drop_run`'s transaction; `record_questions` masking through `orchestration/transcripts.py`; a `questions` verb rendering one block per question with `N) label (recommended)`, plain ASCII, ≤ 80 columns, the marker reserved before truncation, header line unchanged at 80 columns.
- **Preview:** a temporary root, a seeded run, `PY -m orchestration questions RUN`.
- **Test steps and expected:** empty store → `No open questions for RUN.`, exit 0; three options → three `N) ` rows and exactly one ` (recommended)`; `awk 'length>80'` → 0 bytes on a 300-column option; `cd tests && PY -m unittest test_orchestration_questions` → OK including `drop run` under **both** pragma states (orphans `0`, `foreign_key_check` empty) and an answer containing `hunter2` absent from store and render.
- **Gate:** `tester` + `itso` at one commit SHA + `product_designer`.

### I3b — "The endorsed option, and the identity the reader will check"

- **User outcome:** the register can mark one option as recommended, produces it from data rather than inference, and the store carries an identity a read-only reader can verify.
- **Owner:** `developer` — `orchestration/backends.py`, `state.py`, the same test module, **`tests/test_orchestration_phase_migration.py`**. **Depends on:** `I3a`, `I2a`.
- **Changes:** `recommended` in the question envelope (optional, validated `< len(choices)`, at most one); masking at write recorded as a retention decision; `R-A-26`'s stamp written inside `write()`'s transaction, idempotent, with an `application_id` distinct from `achat`'s `0x41434854`; the invariant test `test_no_schema_version_pragma_is_used` (`:306-309`) amended to admit **exactly one** `PRAGMA user_version` occurrence, in `state.py`, with no branch on a read value.
- **Test steps and expected:** an unmarked question renders zero markers; two markers in one question are refused at write; a fresh temporary root measures a non-zero pair; a second open moves no mtime; `grep -c 'PRAGMA user_version' orchestration/state.py` → `1`; `cd tests && PY -m unittest test_orchestration_questions test_orchestration_phase_migration test_orchestration_phase test_orchestration_no_stdin` → OK.
- **Gate:** `tester` + `itso`.

### I7 — "The console, the flow and the eleven profiles enter the authority" *(second authority write)*

- **User outcome:** the ACP flow, the eleven role profiles, the console and the monitoring pointer are documented where the repository says the run's authority must record them.
- **Owner:** `documentalist` (text), `spec_specialist` (the single physical writer, re-pin, gate pass) — the same file, two roles in sequence, never concurrently. **Depends on:** `I2a`, and on the run's last landing.
- **Changes:** a new Part A section (heading numbering chosen so it collides with no Part B heading — `§20` is taken in Part B), carrying the intake → clarification loop → phase sequence flow, the **eleven** profiles with the dimension each gates (`operator_delegate` among them), the console surface (which **cites** `R-A-24`/`R-A-25` by ID and restates no width, cadence or conformance claim), and the Part C monitoring pointer; the new requirement IDs; the forced test edits; the re-pin; both mirrors.
- **Cost, stated:** a second blob, a second re-pin pair, a second gate pass, an ITSO verdict **re-issued at that blob** before the next landing.
- **Test steps and expected:** `grep -c operator_delegate` → `≥1`; `grep -c 'clarification loop'` → `≥1`; the profile names as a set `==` `ls agents/*.md` (`11`); `cd tests && PY -m unittest test_spec_blob_pin test_spec_truthup test_spec_authority` → OK at the new pin; the note carries the re-pin pair twice.
- **Gate:** spec gate + ITSO re-issue + `documentalist` + **`product_designer` on the console wording**.

### I2b — "The scope admits the surface" *(conditional: `OD-1`, and `OD-2` for the listener)*

- **User outcome:** the authority admits one read-only local surface, and the clauses that forbid it stop contradicting the build.
- **Owner:** `spec_specialist`. **Depends on:** `I2a`, `I7`, `OD-1`.
- **Changes:** Part A `§2` (scope wording, retiring the blanket exclusion for this surface), the `§4` file list (one row per `orchweb/` file, with a non-vacuity floor), and Part B `V10`, `V12`, **`V15`** in the **same blob** — `V15` rewritten to name the §4 package roots and the single module the §4 list enumerates, "which exists only from the commit that lands it", with `tests/` and `build/` declared outside its subject — plus the route/mask/audit clauses and the re-pin.
- **Test steps and expected:** `grep -c "no sockets, no network listener"` → `0`; `comm -3` between `git ls-files 'orchweb/*.py'` and the `§4` rows → empty, floor ≥ 4; `grep -c "is the \*\*single\*\* module"` → `0`; `cd tests && PY -m unittest test_spec_truthup test_spec_blob_pin test_static_scans` → OK at the new pin.
- **Gate:** spec gate at the new blob; **ITSO verdict re-issued there** before any `I4` commit.

### I4 — "Open a page and see the run flow" *(conditional: `OD-1`, `OD-2`)*

- **User outcome:** runs, per-step status, transcripts, the open decisions with where to answer them, and the profile list, every line masked, refreshed only when the operator asks; the design record lands with it.
- **Owner:** `developer` — `orchweb/{__init__,server,pages,readstore,__main__}.py`, `tests/test_orchweb_static_scans.py`, `tests/test_orchweb_readstore.py`, `tests/test_orchweb_pages.py`, `pyproject.toml` (include list only, one element appended after `achat_web*`); **`product_designer`** — the intent page, the as-built page, the index, the README, the inventory, `tests/test_design_checklist.py`, `tests/test_design_asbuilt.py`, in the **same commit**.
- **Depends on:** `I2b`, `I3a`, `I3b`, `OD-1`, `OD-2`.
- **Changes:** one socket importer; `readstore.py` the only other `sqlite3` knower, with `mode=ro`, `query_only`, `busy_timeout`, the `R-A-22` fingerprint and the eight-name reader surface (no `lock`, no `recover`, no write method); pages rendered through `views` with `recover=False`; `Host` allowlist; method discipline; `V11` headers; `V13` refusals; `Cache-Control: no-store`; no script, no form, no refresh; the startup refusal at `0777`; **beside the options, the sentence naming the `operator_delegate` in the primary thread as the way to answer**; the profile list with its "gates" column; the registry `6 → 7` markers and `8 → 9` pages.
- **Preview:** `PY -m orchweb --port 0` on a temporary root, the URL printed once, a captured page under `build/previews/`.
- **Test steps and expected:** `Host: 127.0.0.1:<port>` → 200; `Host: 0.0.0.0:<port>` or absent → 403; `POST /` → 405 with `Allow: GET, HEAD`; `GET /nope` → 404; no 3xx; a seeded `password=…` line renders `***REDACTED***` and `grep -c hunter2 build/previews/served.html` → `0`; the markup greps → `0`; `grep -rc 'Store(' orchweb/` → `0`; start with the state directory at `0777` → refuses; `cd tests && PY -m unittest test_orchweb_static_scans test_orchweb_readstore test_orchweb_pages test_static_scans` → OK.
- **Gate:** `tester` + `itso` + `product_designer` at one commit SHA.

### I5 — "A hub reads status and questions" *(conditional: `OD-1`, `OD-2`)*

- **User outcome:** an external hub reads the aggregated status and the open questions over JSON, read-only, audited, with the endorsement as data.
- **Owner:** `developer` — `orchweb/api.py`, `tests/test_orchweb_api.py`. **Depends on:** `I4`. **Design:** narrow impact — a review of the payload contract, not a design gate.
- **Changes:** the read routes return JSON; per question `{run_id, attempt_id, ordinal, text, options:[{ordinal, label, recommended}]}`, `recommended` a boolean with at most one true, `label` and `text` the **stored masked** forms, **not** truncated to 80 columns (the truncation is the renderer's), and no pre-rendered marker string anywhere in the payload; jobs half (steps, attempts, retries, elapsed, decision registry).
- **Test steps and expected:** the read routes return JSON; `Origin: https://evil.test` → 403 with the generic body; exactly one audit row per call, masked; no token in any body or link; `grep -rn "api/hub" -- '*.py'` names the module only and the payload is never rendered into a page; a 300-column option label arrives unclipped and masked.
- **Gate:** `tester` + `itso`.

### Withdrawn this cycle — the hub answer route

Recorded, not planned: a route that records an answer needs a transport that terminates **inside** the single writer and a consumer that reads the answer inside the run that asked. Neither exists; `IT-N10` withholds it and `ARC-04`/`DV5-C3` show why no operator decision can shortcut it. If the surface is authorised, this is the first candidate for the next run, with its own clause.

---

## 5. Task order, ownership, gates

| Task | Owner | Files owned exclusively | Depends on | Gates |
| --- | --- | --- | --- | --- |
| T-0 = `I0` | `spec_specialist` | none — the gate record is released as an annex, never written into the note | — | its own record |
| T-0d = "the note opens" | `documentalist` | `docs/tasks/orchestrator-gui.md` (creates it: §1 request/authority/ruling, plus the `I0` gate record as `### Annex A`) | T-0 | `spec_specialist` on annex fidelity; `tester` |
| T-1a = `I1a` | `spec_specialist` | the eight `spec/*.md` mirrors, `agents/spec_specialist.md` | T-0d | documentalist, tester |
| T-1b = `I1b` | `documentalist` | `CHANGELOG.md`, `docs/README.md`, the same note (§2–§10 appended) | T-0d | spec_specialist wording, tester |
| T-1c = `I1c` | `product_designer` | `docs/design/*` for `agent-monitoring`, `tests/test_design_checklist.py`, `tests/test_design_asbuilt.py` | T-0d | documentalist, tester |
| T-2a = `I2a` | `spec_specialist` | `spec/acpgen_and_monitor.spec`, `tests/test_spec_blob_pin.py`, `tests/test_spec_truthup.py`, `spec/acpgen_and_monitor.md`/`.fr.md` | T-0d, T-1a, T-1c, `OD-5` | spec gate at the new blob, ITSO re-measure, documentalist |
| T-3a = `I3a` | `developer` | `orchestration/state.py`, `views.py`, `__main__.py`, `tests/test_orchestration_questions.py` | T-2a | tester, itso, product_designer |
| T-3b = `I3b` | `developer` | `orchestration/backends.py`, `state.py`, the same test module, `tests/test_orchestration_phase_migration.py` | T-3a | tester, itso |
| T-7 = `I7` | `documentalist` (text) + `spec_specialist` (write) | the authority, the two spec tests, the authority mirrors | T-2a, end of run | spec gate, ITSO re-issue, product_designer on wording |
| T-2b = `I2b` | `spec_specialist` | the authority, the two spec tests, both mirrors | `OD-1`, T-7 | spec gate, **ITSO verdict at the new blob** |
| T-4 = `I4` | `developer` + `product_designer` | `orchweb/{__init__,server,pages,readstore,__main__}.py`; `tests/test_orchweb_static_scans.py`, `tests/test_orchweb_readstore.py`, `tests/test_orchweb_pages.py`; `pyproject.toml` include list only; the web design set + `tests/test_design_checklist.py` + `tests/test_design_asbuilt.py` | T-2b, T-3a, T-3b, `OD-1`, `OD-2`; base at `d6539bd` or later | tester, itso, product_designer |
| T-5 = `I5` | `developer` | `orchweb/api.py`, `tests/test_orchweb_api.py` | T-4 | tester, itso |

**Sequencing rule.** Every path has exactly one writer slot, *exclusive* (no other task holds it in flight) or *sequenced* (the later task's base must contain the earlier task's commit, proven by `git merge-base --is-ancestor <earlier-SHA> HEAD` → exit 0). `pyproject.toml` is **sequenced**: the `achat-web-cli` plan's two hunks landed at `d6539bd`, and T-4 appends one element to `[tool.setuptools.packages.find].include` — no `[project.scripts]` row. `tests/support/staticscan.py` and `tests/test_suite_size.py` have **no writer in this plan** (their owner is the `achat-web-cli` plan, already landed); a task needing a change there opens its own task. `tests/test_design_checklist.py` and `tests/test_design_asbuilt.py` are sequenced T-1c → T-4. `docs/tasks/orchestrator-gui.md` has **one** writer across T-0d and T-1b, the `documentalist`; the `spec_specialist` supplies the `I0` gate record and its `I1b` wording comments as text in its own output, which the documentalist transcribes **verbatim** into `### Annex A`. A task that finds a path it does not own already modified in its worktree stops and reports. Concurrent writers stay in separate worktrees cut from the relevant commit by full SHA; the `tester` and the `itso` verify the **same synchronized commit**, in sessions independent of each other.

---

## 6. Acceptance checks

`R` = runnable today; `B` = blocked until its artefact exists; `N/A` = refused by rule, and the check is that the refusal holds. `cwd` is `repository root` unless stated; every `unittest` row runs `cd tests && PY -m unittest <module>`, never `tests.<module>` from the root.

| # | Verifies | Command | Expected | | Ref |
| --- | --- | --- | --- | --- | --- |
| AC-01 | the named authority is absent; the withdrawal is recorded | `git ls-tree --name-only HEAD spec/ \| grep -c orchestrator_gui.spec`; `git log --oneline -1 -- spec/orchestrator_gui.spec` | `0`; `bf2a923` | R | |
| AC-02 | the notice is the first line of each mirror's banner block, immediately below the H1, and no dead derivation survives | `sed -n '1p;3p' spec/orchestrator_gui.md spec/orchestrator_gui.fr.md`; `grep -cE '^> \*\*(Not in force\|Non en vigueur)' spec/orchestrator_gui.md spec/orchestrator_gui.fr.md` | `# …` then `> **Not in force …` / `> **Non en vigueur …` on lines 1 and 3 of each; `1` each | B | `SS-10`, `IT-N14` — replaces the unmeasurable "above the H1's successor line" |
| AC-03 | the mirrors state no unauthorised rule | `grep -c 'release authority of the repository' spec/orchestrator_gui.md`; `grep -c 'décission\|Olloma\|WCAG 2.2 AA' spec/orchestrator_gui.fr.md` | `0`; `0` | B | `PD-R-19` |
| AC-04 | no live mirror, profile or index cites the withdrawn authority path; `CHANGELOG.md` is a record, out of scope, covered by AC-05 | `git grep -n 'orchestrator_gui\.spec' HEAD -- 'spec/*.md' 'agents/' \| grep -vc '^HEAD:spec/orchestrator_gui'` | `0` (measured `8` at `d6539bd`, **`4` at `e4ae175`** — the concurrent run repaired four; the four remaining are named per file in the note) | R | `TS-R-11` |
| AC-05 | the changelog is annotated, not deleted | `git diff --numstat <base>..<SHA> -- CHANGELOG.md`; `grep -c '^## ' CHANGELOG.md`; `grep -cE '^\*\*(Citation corrected\|Not in force)' CHANGELOG.md`; `grep -c 'orchestrator_gui\.spec' CHANGELOG.md` | insertions only; `1`; `≥5` — one marker per present-tense bullet (`:148`, `:166`, `:229`, `:483`, `:491`), today `0` because the convention does not exist yet; `9`, unchanged | R | `TS-R-11`, `DOC-26` |
| AC-06 | the note has one writer, the four mandated contents and ten `## ` sections | `grep -c '^## ' docs/tasks/orchestrator-gui.md`; `grep -c '^### Annex A' docs/tasks/orchestrator-gui.md`; `git log --format=%h -- docs/tasks/orchestrator-gui.md` | `10`; `1`; every commit on the documentalist's tasks, none by `spec_specialist` | B | `DOC-23`, `DOC-27` |
| AC-07 | the pin pair, before and after **each** `spec/` write | `git rev-parse HEAD`; `git show <rev>:spec/acpgen_and_monitor.spec \| sha256sum`; `\| wc -l` | the pair recorded twice; previous `ce646b64…`/3298 (`7ff8e79`), two back `5364a72a…`/3251 (`1aaa4e2`) | R | `DOC-25` |
| AC-08 | the pin test reddens then greens | `cd tests && PY -m unittest test_spec_blob_pin` at the base and at the re-pin SHA | fails at base, OK after; both SHAs named | B | |
| AC-09 | `--no-stdin` has its normative home, in the right place | `grep -c no-stdin spec/acpgen_and_monitor.spec`; `grep -c '^### 11\.5 '`; `grep -c '^### 11\.'` | `≥1` (today `0`); `1`; `5` | R | red today |
| AC-10 | the surface stays excluded until `OD-1` | `grep -c "no sockets, no network listener" spec/acpgen_and_monitor.spec` | `1` until T-2b, `0` after | R | |
| AC-11 | one socket importer, one `sqlite3` knower, a non-vacuous scan | `cd tests && PY -m unittest test_orchweb_static_scans` | network `== {"orchweb/server.py"}`, `sqlite3 == {"orchweb/readstore.py"}`, floor ≥ 4, a pinned literal module tuple asserted for cardinality/sortedness/uniqueness, a planted second importer reddens | B | `DV5-14` |
| AC-12 | no route constructs the writer or consumes a token | `grep -rc 'Store(\|consume_token\|worker_lock' orchweb/` | `0` | B | |
| AC-13 | the guard cannot be dodged by a new root | `cd tests && PY -m unittest test_static_scans test_achat_static_scans test_web_static_scans test_orchweb_static_scans` | OK (three modules measure `Ran 40 tests` today); a planted importer reddens the matching module | B | `DV5-12` |
| AC-14 | the wheel list names the new package | `git show HEAD:pyproject.toml \| grep -n include` | `include = ["acpgen*", "achat*", "achat_web*", "orchweb*"]`, one appended element, no `[project.scripts]` row; `cd tests && PY -m unittest test_suite_size` → OK | B | `DV5-12` |
| AC-15 | masked reads, on captured bytes | `grep -c hunter2 build/previews/served.html`; `grep -c '\*\*\*REDACTED\*\*\*'` | `0`; `≥1` | B | |
| AC-16 | no script, form, input, button, refresh, live region, cookie | `grep -rEi 'http-equiv="refresh"\|<script\|<form\|<input\|<button\|send_header\("Refresh\|Set-Cookie\|aria-live' orchweb/` | `0` | B | `PD-R-05` |
| AC-17 | the design registry moves one surface per commit | `grep -rh '^surface:' docs/design \| sort`; `cd tests && PY -m unittest test_design_checklist test_design_asbuilt` | `5` today, `6` after T-1c, `7` after T-4; `OK`; the four literals move (`:391`, `:457`, `:461`, `:472`), `:499`'s floor `8` stays | R | `PD-R-14`, `TS-R-12` |
| AC-18 | every design page's locator resolves to exactly one authority heading | `cd tests && PY -m unittest test_design_checklist.DerivationTests.test_every_artifact_carries_one_locator_resolving_to_one_heading` | `Ran 1 test`, `OK`; the loop sweeps `rglob("*.md")` and skips only `README.md` | R | `TS-R-10` — `-k resolve` collects only the two planted negatives |
| AC-19 | the register renders inside 80 columns, ASCII, one marker | `cd tests && PY -m unittest test_orchestration_questions` | `awk 'length>80'` → 0 bytes; the marker survives a 300-column option; two markers refused at write | B | |
| AC-20 | `drop run` takes the register with it, both pragma states | same module, `DropRunTests` | `orphans=0`, `foreign_key_check` empty with `foreign_keys` `ON` **and** `OFF`; unamended code reddens both ways | B | |
| AC-21 | the answers are masked at write, one masked form only | seeded answer and question text with `hunter2`; `grep -rn 'REDACTED = ' --include=*.py acpgen/ orchestration/ achat/ orchweb/` | `0` occurrences over store and render; `3` maskers, none new | B | |
| AC-22 | the reader admits both store shapes and refuses everything else | `cd tests && PY -m unittest test_orchweb_readstore` | four fixtures over one schema — legacy `(0,0)`, stamped `(id, version)`, foreign `application_id = 7`, WAL copy — two admitted, two refused; table set `==` the writer's declared set; no `mode=rw` | B | `DBA-03` |
| AC-23 | the writer stamps a distinct identity, once, inside its transaction | `PY -c` probe over a temporary root; `grep -c 'PRAGMA user_version' orchestration/state.py` | non-zero pair, `application_id != 0x41434854`; a second open moves no mtime; exactly one pragma occurrence, no branch on a read value | B | `DBA-03`, `DBA-04`, `DBA-05` |
| AC-24 | read-only paths do not write | with the surface running, `stat -c '%a %n' .acp-orchestrator`; `ls .acp-orchestrator/*.lock \| wc -l` | modes unchanged; no new lock file; no `-wal`/`-journal` | B | |
| AC-25 | the phase behaviour is untouched | `PY -m orchestration start RUN_ID --phase prod` | exit `1`, exactly `Error: --phase is set when the run is created; create a new run to change it.` | R | |
| AC-26 | the `issue-token` operand rule is untouched | `PY -m orchestration issue-token --sandbox S sandbox_run` | exit **`2`**, exactly `Error: --phase is required for sandbox_run and forbidden otherwise.` | R | |
| AC-27 | the console still starts | `PY -m orchestration --help` | exit `0` | R | |
| AC-28 | the six-module guard suite is green at the base and at the landing commit | `cd tests && PY -m unittest test_spec_blob_pin test_static_scans test_design_checklist test_design_asbuilt test_release_docs test_spec_truthup` | base `Ran 165 tests`, `OK`, per module `28 / 12 / 31 / 23 / 20 / 51`; re-run at the landing SHA and record the same shape | R | `TS-R-09` — `165`, not `163` |
| AC-29 | the mode state is red, and the guard refuses | `ls -ld .acp-orchestrator`; `stat -c '%a' .acp-orchestrator/state.sqlite3`; `PY -m orchweb --port 0` | `777`/`777` — a permanent red, cause `state.py:65-75`; the guard exits non-zero and binds no socket | R + B | |
| AC-30 | the end-of-run documentation landed, as a second blob | `git log --oneline <I2a>..<I7>`; `grep -c operator_delegate spec/acpgen_and_monitor.spec`; `grep -c 'clarification loop'` | two commits, each moving the pin; `≥1`; `≥1`; profile names as a set `== ls agents/*.md` (`11`) | B | today `0`, `0` |
| AC-31 | the amendment moves Part A and Part B in one blob | `git show --stat <T-2b>`; `git show <T-2b>:spec/acpgen_and_monitor.spec \| grep -cF 'is the **single** module'` | the `§2`, `§4`, `V10`, `V12`, `V15` hunks in one commit; `0` | B | `IT-N15` |
| AC-32 | no container is published | `git ls-files \| grep -ci docker` | `0` | N/A | |
| AC-33 | structure, contrast, reflow, zoom | headless `chromium` over the captured page | pass; **real assistive-technology traversal stays blocked** | B | `BLK-AT-TRAVERSAL` |
| AC-34 | the tracked advisories are evidenced before the `I3a` commit | the note's advisory table, with source, URL and timestamp | `CVE-2026-145817` disposition and `CVE-2026-12890` cited or dropped | B | |
| AC-35 | the reader exposes no write path, measured twice | `cd tests && PY -m unittest test_orchweb_readstore` | `READER_SURFACE == ["attempt","close","current","history","list_runs","questions","run","steps"]` by AST class body **and** by `dir()`; `hasattr` false for `lock`, `recover`, `write`, `create`, `claim`, `issue_token`, `consume_token`, `drop_run`; a planted `def lock` returns 9 names and reddens | B | `DV5-13` |
| AC-36 | `ARC-02` is measured, not grepped | `grep -rc 'status_lines(' orchweb/`; `grep -rn 'store.lock\|store.recover\|\.write(' orchweb/` | the first count equals the count of `recover=False` in the same files; the second is `0` | B | `DV5-13` |
| AC-37 | the hub payload carries the endorsement as data and masks at write | `cd tests && PY -m unittest test_orchweb_api` | per question `{run_id, attempt_id, ordinal, text, options[…]}`; `recommended` boolean, at most one true; `text`/`label` are the stored masked forms, a 300-column label arrives unclipped; no pre-rendered marker string in any payload | B | `PD-R-06`, `DV5-15` |
| AC-38 | a pin is recorded as commit + content digest + line count | the note's re-pin pairs | every pair names a commit that carries the blob; no pin is cited as a git object | B | `DOC-25` |
| AC-39 | the seven IDs are registered and re-derived | `cd tests && PY -m unittest test_spec_truthup`; `grep -c '^### 11\.' spec/acpgen_and_monitor.spec` | OK with `R-A-20`…`R-A-26` in `:467`'s tuple and the `### 11.5` block in `AMENDED_BLOCKS` with its keyword count; `5` headings | B | `SS-08`, `SS-09` |

---

## 7. Role contributions — what each role gave, and where it stands

### 7.1 Plan step (nine sessions, three waves — reused, not repeated)

| Role | Contribution | Status |
| --- | --- | --- |
| `team_lead` | Coordinated the assignment; reported that its runtime exposes no delegation tool, and supplied the verbatim per-role briefs; consolidated the OD classification | Delivered; **no nested delegation was available** — the primary thread dispatched the briefs |
| `spec_specialist` | The gate record at `2df8299c…`/3304: pass for the truth increments, withheld for every write; `### 11.5` placement; the two-blob order; the forced test edits | Delivered; **gate withheld** for every write |
| `analyst` | The French mirror is a superset; the `/docs/<spec_name>.spec` claim is unsatisfiable; the `--phase` block ships; 41 unique `R-OG` IDs resolve to nothing | Delivered; corrected v4 on coverage |
| `architect` | Local process, not container; `orchweb/` boundary; the `achat` reader refuses this store; `recover=False`; no lawful transport for an answer route | Delivered; rulings final under rule 1 |
| `dba_dwh_specialist` | The register's key and constraints; an explicit delete inside `drop_run`; the reader's own fingerprint; **pipeline impact nil**; the store is populated | Delivered; **amended by this review** (§8.2) |
| `itso` | Verdict re-issued at the current blob; `IT-N7`–`IT-N13`; the disclosure of 8 unmasked requests; the answer route withheld | Delivered; **no listener admitted** |
| `developer` | Feasibility, ownership, sequencing; I6 not implementable; the I3 split; `orchweb/`'s file set; the command-form defect | Delivered; two claims corrected by measurement |
| `tester` | PLAN-ACCEPT for the staging set on condition; the red/green pairing rule; the working-directory rule; the vacuous-scan finding | Delivered; **no verification claim — no commit exists to verify** |
| `documentalist` | The ten-section note; the changelog annotation; the mirror repair; `I7`'s placement and cost | Delivered |
| `product_designer` | Design impact material; the register's terminal format and its overflow; `(recommended)` has no producer; one surface per commit | Delivered; design gate withheld for `I3a`/`I3b`/`I4`, passed for `I1c` |

### 7.2 Review step (eight sessions, two waves — [review record](orchestrator-gui-reentry-review.md) §8)

| Role | Contribution to **this** revision | Status |
| --- | --- | --- |
| `team_lead` | Verdict **REVISE AGAIN**; closed 9 of `TL-R-01`…`TL-R-12` and re-opened `TL-R-03`; `TL-R-13` (the pin deferral is recorded, not authorised), `TL-R-14` (the ID question is rule-closable and the count was wrong), `TL-R-15` (the fingerprint contradicts the increment after it), `TL-R-16`…`TL-R-26`; six follow-up briefs, all dispatched | Delivered; **no delegation tool in its runtime**, recorded, briefs dispatched from this thread |
| `product_designer` | **Scope check: DOES NOT MATCH, corrected.** Two no-impact classifications were wrong (`I5`, `I7`); six design identifiers cited by v5 were never issued (`R-PD-11`…`15`, `PD-R-09`); `PD-R-08` the delegated-answer sentence was dropped; `PD-R-10` the hub row named the wrong OD; `PD-R-14` four literals, not three; `PD-R-18` **no no-impact reason was recorded anywhere** — now §7.3 | Delivered; design gate passed for `I1c` only, withheld for `I2a`/`I3a`/`I3b`/`I4`, narrow review for `I5`/`I7` |
| `spec_specialist` | `SS-07`…`SS-09`: no `R-PD-*` may be pinned; the mint is `R-A-20`…`R-A-25` (this plan takes seven, `R-A-20`…`R-A-26`, and records `D-19`'s boundary as moved); the exact `test_spec_truthup`/`test_spec_blob_pin` edits; `SS-10` the notice position and the `IT-C1` re-wording | Delivered; gate still withheld for the write, which `OD-5` orders |
| `tester` | `TS-R-09` AC-28 = 165 with a per-module shape; `TS-R-10` the locator's real test; `TS-R-11` AC-04's scope and AC-05's `≥5`; `TS-R-12` four literals and the untouched floor | Delivered; PLAN-ACCEPT only once those four rows are corrected — they are |
| `dba_dwh_specialist` | `DBA-03` both store shapes in `R-A-22` plus `R-A-26`; `DBA-04` the stamp must not reuse `achat`'s id; `DBA-05` the pragma invariant test `I3b` must amend; `DBA-06` the table set must be derived, not literal; pipeline impact re-measured nil | Delivered; `I2a`/`I3` withheld as v5 drafted them, passed on the replacement text |
| `itso` | `IT-N14` the notice position and the re-worded `IT-C1`; `IT-N15` `V15` is already false on a literal reading and `I2b` must scope it; `IT-N16` **`OD-4`**, the `0777` store has no disposition on the refusal branch | Delivered; verdict at `2df8299c…`/3304 unchanged, listeners withheld, `I2b`/`I4`/`I5`/`I6` withheld |
| `developer` | `DV5-12` ownership: `pyproject.toml` sequenced, `staticscan.py`/`test_suite_size.py` owned elsewhere; `DV5-13` the reader's surface measured twice; `DV5-14` the four `orchweb` test modules and their baselines; `DV5-15` the payload is feasible, `text` needs a column, a masking row is owed | Delivered |
| `documentalist` | `DOC-23` one writer for the note; `DOC-24` `OD-3` option 3 struck; `DOC-25` a pin is a content digest (`5364a72a…`/3251 **is** measurable, at `1aaa4e2`); `DOC-26` the changelog notice under `[Unreleased]` governs all nine; `DOC-27` AC-06 rewritten | Delivered; refuted the Lead's `TL-R-25` ground with measurement (§8.2) |

**No required role was unavailable.** The one availability gap is nested delegation: the `team_lead`'s runtime exposes no delegation tool, in both the plan step and this review step, so its briefs were dispatched from the primary thread — the case `AGENTS.md` names explicitly. Independence: eight separate sessions this step, each briefed with its role ID, profile path and `AGENTS.md`, none sharing a context with another or with the plan step's nine.

### 7.3 Per-increment design impact — with the reason for each "no impact"

| Increment | Impact | Reason (or the material ground) |
| --- | --- | --- |
| `I0` | none | A gate record in a task note: no surface, no design artefact, no user-visible string (`docs/design` untouched). |
| `I1a` | none | Documentation truth: banners, derivation lines, citation repair. No UI bytes and no design page; the one user-facing consequence is that a page stops claiming a conformance it never measured (`PD-R-19`, folded into `I1a`). |
| `I1b` | none | Changelog annotations and one index-convention row: no rendered interface and no design artefact. |
| `I1c` | **material** | Registers the shipped `agent-monitoring` surface: intent page, as-built page, registry and inventory move; the four count literals are part of the same commit. |
| `I2a` | **material** (clause text) | Pins the presentation rules themselves — the literal ` (recommended)`, its reservation before truncation, and the 80-column form — before any renderer exists. |
| `I2b` | **material** (indirect) | Rewrites `V10`/`V12`/`V15`, i.e. what a page may render: no script, no form, no image, no external URL, one `<h1>`/`<main>`/`<nav>`. |
| `I3a` | **material** | Creates the terminal block a human reads when a run blocks; the shipped echo overflows (a 575-column probe over this plan's own `OD-2` options), so the form is a design decision, not a detail. |
| `I3b` | **material** | Produces the marker, and therefore defines the unmarked state: "no marker when the producer set none" is a presentation rule with a data prerequisite. |
| `I4` | **material** | The page: layout, states, masked rendering, `Status as of` plus reload link, the sentence naming where answers go, the profile list with its "gates" column, the registry `6 → 7`. |
| `I5` | narrow | A machine interface, so no visual surface — but the payload is the only machine carrier of the endorsement, so its field set is reviewed: `recommended` a boolean, the label masked and **un**truncated, no pre-rendered marker. |
| `I7` | narrow | Documents the console surface in the authority: a wording review only, so that no width, cadence or conformance claim enters the spec unmeasured and the presentation clauses are cited by ID rather than restated. |

---

## 8. Gaps, corrections, and what this plan does not claim

### 8.1 Gaps that no increment closes

| Gap | Impact |
| --- | --- |
| **Findings are still not pinned into the authority before this review**, though `AGENTS.md` requires it. The review established that the deferral is **not** a lawful consequence of `OD-1` — `I2a`'s seven clauses answer no operator decision — so the order is posed to the operator as `OD-5`. | Until it is answered, the approval can only be a **staging** approval: each clause pins at `I2a`, and no increment may implement a clause before it lands. |
| The `tester` and the `itso` have not verified one synchronized commit — none exists | No verification claim and no security verdict above the scoped one until they sign the same SHA. |
| `.acp-orchestrator` and `state.sqlite3` measure `0777` on a 9p mount, and `state.py:65-75` cannot make the mode stick | The exposure exists **without** a listener; `OD-4` is posed independently of `OD-1`. A listener can only ever refuse to start here. |
| The store holds 8 unmasked `runs.request` texts (851 802 bytes, largest 204 317; 4 of 8 contain `password`/`hunter2`) and 16 `agents.command` lines | Pre-existing, disclosed, independent of this plan; a written acceptance is the only lawful route. |
| `CVE-2026-12890` cannot be evidenced from this worktree; `CVE-2026-145817` (setuptools ≤ 84.2.1) is in range but demonstrably unexploitable here | Owed before the `I3a` commit, as a table with source, URL and timestamp. |
| Real assistive-technology traversal is unavailable | Structure, contrast, 320 px reflow and 200 % zoom are measurable headlessly; AT traversal stays declared blocked. |
| A concurrent run holds paths and moved the base three times during this step (`cfd6b8a` → `d6539bd` → `5b89b56` → `e4ae175`) | Every landing must rebase, re-measure and re-state its base; no figure in this plan may be quoted without its SHA. `e4ae175` also repaired four of the eight dead citations `I1a` was scoped to fix — the count in §2.1, `I1a` and `AC-04` carries both figures for that reason. |
| The changelog bullet owed by the plan step (v5) was **not** written then, because a concurrent run held `CHANGELOG.md` with uncommitted edits | `e4ae175` released the file, so this step writes **one** bullet for revisions v5 and v6 together; it is not a second bullet and does not annotate the existing v5 entry, which `I1b` does. |

### 8.2 Corrections this revision applies — including to the reviewers

| Claim | Correction |
| --- | --- |
| v5: `AC-28` expects `163` tests | `165` at `d6539bd`, and `165` on a clean extraction of `175c75b`; the two extra tests landed in `b82def9`. |
| v5: `-k resolve` proves the locator rule | It collects two planted negatives. The real check is `test_every_artifact_carries_one_locator_resolving_to_one_heading`. |
| v5: `AC-04` covers "no live page" | It did not name its scope; `CHANGELOG.md` is a record and is covered by `AC-05`. |
| v5 / `documentalist`: three count literals in `test_design_checklist.py` | **Four**; `:499`'s floor must not move. |
| v5: requirement IDs left open, `R-PD-11`/`R-PD-12` as clause titles | Seven `R-A` ids, `R-A-20`…`R-A-26`; an `R-PD-*` item is invisible to `REQUIREMENT_RE` **and** reddens the keyword parity. |
| v5: `R-A-26` (the reader's fingerprint) admits `(0,0)` only | `(0,0)` **or** the writer's stamped pair; the writer's stamp is its own clause, now numbered `R-A-26`. |
| v5 `I3b`: "stamps a schema identity" with no test change | `tests/test_orchestration_phase_migration.py` forbids any `PRAGMA user_version` under `orchestration/`; `I3b` must amend it. |
| v5: "a closed table set" in the fingerprint | Must be the writer's declared set: `I3a` takes the store from 7 to 11 tables after the pin. |
| `itso` (plan step): the fingerprint includes `(0,0)` as the identity | It is one admitted shape, not the identity. |
| `architect` (plan step): `V15` "is already false in the tree" | **Right on the text, and v5's correction understated it**: `tests/test_acpgen_gui.py:26` imports `socket`, so the sentence is already false literally; the scan stays green because it covers two roots. Both halves are recorded. |
| `product_designer` (review): `I5`'s endorsement may be shown | The payload carries it **as data**; whether a consumer renders it is the consumer's. The clause and AC-37 say exactly that. |
| `developer` (review): a design gate is not warranted for `I5` | Accepted — a narrow review plus a masking row, not a gate. |
| `team_lead` (review): "`5364a72a` is unmeasurable / not a git object" | **Refuted by the `documentalist`**: the pin is a content digest; `5364a72a…`/3251 is carried at `1aaa4e2`, two pins back. `git cat-file -t` fails for **every** pin, including the verified `ce646b64…`. |
| `tester` (plan step): "22 modules fail from the root" | 22 match the import pattern; **17** fail alone. Re-measured: `tests.test_static_scans` fails, `cd tests && … test_static_scans` passes. |
| `developer` (plan step): 7 unique `R-OG` ids | **41** unique full IDs (63 occurrences, 7 sections). |
| `documentalist` (plan step): previous pin `5364a72a…`/3251 | The immediately previous pin is `ce646b64…`/3298 (`7ff8e79`, unchanged at `e24f168`). |
| `spec_specialist` (plan step): dead path at `:1135` | True at `5956875`; `spec/achat-web.spec` is tracked at HEAD (`5ef03cf`) — a historical finding. |
| v4/v5 errata: `tests/test_spec_blob_pin.py:112` | `:131` (`:112` is `ACHAT_WEB_LINE_COUNT`). |
| `spec_specialist` (plan step): `SS-01` issued twice | The review's findings continue at `SS-07`; the duplicated framing item is cited as "framing, not a finding". |

### 8.3 The pin, and the three-way `V15` resolution

- **A pin is a content digest plus a line count.** `git cat-file -t` fails for every pin in this history — including `ce646b64…`, which the v4 record called verified — so absence from the object database proves nothing about a pin. The re-pin record names the commit that carries the blob (`a0354c3` for `2df8299c…`/3304; `7ff8e79`/`e24f168` for `ce646b64…`/3298; `1aaa4e2` for `5364a72a…`/3251), and `AC-38` holds the plan to it.
- **`V15` had two truths and one false correction.** The architect said the sentence is already false — true on a literal reading, because `tests/test_acpgen_gui.py:26` imports `socket`. v5 answered that the scan covers package roots and that `tests/` is a fifth root it never included — also true. What v5 got wrong was concluding that the sentence is therefore *not* false: an unredacted universal claim in the authority is false whatever a scan measures, so `I2b` must scope it explicitly (`IT-N15`).
- **The notice had three positions.** `IT-C1` said "first line"; `I1a` said "the page's banner line"; `AC-02` said "above the H1's successor line", which is self-contradictory because the notice *is* that line. Resolved: first line of the banner block, immediately below the `#` H1, ahead of the retained derivation line — line 3 today, because line 2 is blank. The ITSO's `NR==2` was a mechanical slip; the rule the three roles agreed on is the order, and `AC-02` measures the order.

### 8.4 What this plan does not claim

It does not claim the request is implementable as written, and it does not claim a container result, a test count for unwritten code, a scan result, an accessibility conformance, or any security verdict above the scoped one the ITSO re-issued at `2df8299c…`/3304. It does not resurrect the withdrawn component spec, and it does not carry an earlier finding forward where measurement contradicted it. **It is approvable as a staging plan conditional on five operator decisions:** eight increments run on the authority in force (`I0`, `I1a`, `I1b`, `I1c`, `I2a`, `I3a`, `I3b`, `I7`), of which `I2a` waits on `OD-5`; three wait on `OD-1` (`I2b`, `I4`, `I5`), two of those also on `OD-2`; `OD-4` stands independently; and the hub answer route is withdrawn for this cycle.

**Governance status of this phase:** plan step — nine independent consultations in three waves, plus the Project Lead · review step — eight independent consultations in two waves; no required role unavailable; nested delegation unavailable to the Project Lead and recorded · gate passed for the truth increments, withheld for every write · ITSO verdict re-issued at the current blob, listeners withheld · design gate passed for `I1c` only, withheld for `I2a`/`I3a`/`I3b`/`I4`, narrow review for `I5`/`I7` · implementation authorisation **not** granted · files written by this step: this plan and the review record, and nothing else.
