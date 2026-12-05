# Proposed plan — `spec/acpgen_and_monitor.spec` (Parts A, B, C)

| Key | Value |
| --- | --- |
| Status | **Proposed plan, revision v2 — awaiting plan review and the operator's explicit approval.** Nothing here is authorised, started or done. Revision v2 supersedes revision v1 (same path, 2026-12-05 15:51 local), which was measured against a 2587-line spec that no longer exists. What changed is listed in §1.5; the task set and decisions are the Project Lead's reconciliation (§7). |
| Request | `spec/acpgen_and_monitor.spec` — the spec is the request and defines its scope. **It changed twice while this revision was prepared** (§1.3); every measurement below is pinned to the hash it saw. |
| Worktree | `/mnt/c/DEV/AcpGenerator`, branch `task/acpgen-v2.3.0`, `HEAD` `a7f3f5c`, dirty on entry and **still changing during the step** (§1.4). |
| Prepared by | Primary thread, dispatching the Project Lead's assignments. The Project Lead reports nested delegation unavailable in this client, so every consultation ran from the primary thread as a generic child given its role ID, the worktree, the branch and the exact `agents/<id>.md` path, instructed to read `AGENTS.md` and that profile first. |
| Consultations | Three waves, ten roles, all read-only: A `team_lead` (spec gate, routing, governance); B `analyst`, `architect`, `dba_dwh_specialist` in parallel; C `itso`, `developer`, `tester`, `documentalist`, `product_designer` in parallel, focused by wave B; then `team_lead` reconciliation. Every role contributed; `product_designer` records **positive design impact** (§8). **`spec_specialist` was not consulted and is a required-role gap** (§9) that blocks `T1` and any pass verdict on the current spec file. |
| Predecessors | `docs/plans/acpgen-rebuild-plan.md` (v4, approved) and `docs/plans/achat-monitoring-plan.md` (v4, approved) were written against different inputs; their approvals do not extend here and neither covers the two new amendments. |

## 1. Verified baseline

### 1.1 The suite

```
cd tests && ../.venv/Scripts/python.exe -B -m unittest discover -s . -p "test_*.py" -t .
```

| When (local) | Spec hash | Result |
| --- | --- | --- |
| 16:05 | `195e02f5…` (2617 lines) | `Ran 948 tests in 73.044s` — `OK (skipped=12)` |
| 16:20 | `dfb2a31f…` (2625 lines) | `Ran 956 tests` — `OK (skipped=12)` (wave-C `developer` and `tester`) |

Interpreter `.venv` CPython 3.14.7 (win64). The WSL interpreter (3.14.4) has no `ruamel.yaml`, no `tkinter` and no `pytest`, so it cannot run the suite. **Every count names its interpreter and the hash it saw.** Revision v1 recorded 925; that number is historical and may not be reused.

The 12 skips are 6 POSIX-pty, 5 POSIX-permission probes, and the static-scan/import-probe pair around `acpgen/gui.py`. Landing L7 does not simply turn 12 into 11: one skip flips to pass and another starts skipping, so the count is asserted with its composition (§4.5).

### 1.2 What is already implemented

| Part | State | Evidence |
| --- | --- | --- |
| A (control plane) | 15 modules, component `1.11.0`; L1–L5 plus v1.6–v1.11 shipped; §16.12's About entry exists | `python -m orchestration --version` → `python.exe -m orchestration 1.11.0`; `orchestration/monitoring_gui.py:19-23,46-47` (`about_text`, Help ▸ About) |
| B (generator) | 24 modules, component `2.3.0`; L1–L6 shipped; `gui` declared but unimplemented | `acpgen --version` → `acpgen 2.3.0`; `acpgen gui --port 8734` → `Error: gui is not implemented in this build`, exit 1; `acpgen/gui.py` absent |
| C (achat monitoring) | twelve verbs, nine `achat/monitoring/` modules, 12 `test_achat_*` modules | delivered; re-verified only, not rebuilt |

The request is **not greenfield**: Parts A and C are delivered, and Part B lacks its last increment plus two confirmed data defects.

### 1.3 The spec moved during the step

| Time (local) | Lines | sha256 (first 16) | Change |
| --- | --- | --- | --- |
| 14:57 | 2617 | `195e02f5…` | +42 lines: a "v1.12 amendment — human-readable transcript rendering" block (header paragraph, §5.2 bullet, §13 row, §16.8 rewrite) |
| 16:19 | 2625 | `dfb2a31f…` | +8 lines: a "v1.13" amendment for a *follow-selected-agent* live tail (`spec:165`) |

Two consequences:

- **The label collides.** Part A §16.12 already carries "Version embedding (v1.12 — normative)" (`spec:1414`) and `docs/tasks/acpgen-v1.12-v2.3.0.md` already owns that id; the renderer block reused it at `spec:60,157,372,905,1192,1215`. Under "the most recent spec wins, superseded content documented, never deleted", the renderer text moves to **`v1.14`**, the follow amendment keeps **`v1.13`**, and §16.12 keeps `v1.12` (`OD-2`).
- **Neither amendment is approved, and both are implemented.** Code for both is in the worktree (§1.4), with no task, owner or review.

### 1.4 The worktree is dirty and was still being written during this step

| State | Content | Assessment |
| --- | --- | --- |
| index only | `spec/acpgen.spec` staged as a 292-line "acpgen2 `v1.0.0`" text; worktree content equals `HEAD` (2489 lines) | **Hazard**: an unscoped commit publishes it and repoints `spec_release()` to `v1.0.0`, reddening the version-authority assertions (`OD-5`) |
| unstaged | `orchestration/{transcripts,external,monitor,monitoring_gui}.py`, `CHANGELOG.md`, `docs/monitoring.md`, `spec/acpgen_and_monitor.spec` | the two amendments, unreviewed |
| untracked | `docs/plans/acpgen-and-monitor-plan.md`, `docs/tasks/transcript-human-readable.md`, `tests/test_orchestration_transcripts.py` (23 tests), `tests/test_orchestration_monitor_follow.py` (8 tests) | idem |
| **concurrent writer** | files written at 16:15–16:19 while the consultations ran; a third-party worker (run `bcc267075d3e`, pid 667235, ~3 h old) is alive with `cwd=/mnt/c/DEV/AcpGenerator`, holding `state.sqlite3` and `bcc267075d3e.lock`, although its run row no longer exists | **Blocker for reproducibility** (`OD-4`): a second process edits the same worktree, which AGENTS.md forbids for concurrent writers |

Measured consequence of the unreviewed work, against **real captured payloads** in `.acp-orchestrator/transcripts/` (not against the tests' own fixtures):

- `agent_message_chunk` / `agent_thought_chunk` carry `{"content": {"type": "text", "text": …}}`, but the renderer reads `update["text"]`: 13 empty `AGENT`/`THOUGHT` lines in plan attempt 1.
- `tool_call` carries `title`/`kind`/`status` at the top level; the renderer reads `update["toolCall"]`: the line degrades to `TOOL [in_progress]`, title and kind lost.
- `available_commands_update`, `session_info_update`, `plan`, `user_message_chunk` fall through to `UPDATE <kind> <clipped JSON>`: the longest rendered line measured 977 columns.
- `session/request_permission` renders an empty title, leaving a double space before `options:`.
- backend stderr records do not render at all: the capture writes key `message` (`transcripts.py:116`) while the renderer, `MonitorModel._stderr_entries` and the GUI read `payload`.
- the live-tail **reset** path renders `read_transcript()` records with no `redact()`, where `HEAD` did `json.dumps(redact(record))`: a sentinel `api_key` value survives on the reset path and is redacted on the delta path.

### 1.5 What revision v2 changes against v1

1. Baseline re-measured twice with hashes (§1.1) instead of one stale count.
2. The renderer amendment and the follow amendment enter scope, each with a disposition: `T2`/`T3` rework, follow **parked** (`OD-3`, `OD-4`).
3. The label collision, the component-version question and the completeness of the new amendments are raised (`OD-2`).
4. The unapproved-work hazard and the second writer become governance items (`OD-4`), not a footnote.
5. The security set gains the renderer findings — redaction loss, control-byte injection, whole-payload dumps — which v1 did not contain (`OD-8`, `OD-9`).
6. The generator findings are corrected: `DB-1`'s bare-literal part is refuted; `DB-16`, `DB-17`, `DB-19`, `DB-20`, `DB-21`, `DB-22` are added (`OD-6`, `OD-7`, `OD-12`).
7. The presentation floor for the rendered line, the live-tail labels and the startup lines becomes a byte-exact requirement (§4.2).
8. Task ids follow the tree's convention (`L7`, descriptive ids) instead of invented ones; one writer per note.

## 2. Scope this plan proposes

**In scope**, because each item is either an unimplemented normative requirement of the request or a defect measured in this worktree:

1. **Hygiene that unblocks everything** — withdraw the staged foreign blob, park the unowned follow work, record the stray worker (`T0`).
2. **One spec authority and recorded supersession** — the request names a file no code reads (`T1`).
3. **Part A renderer completion** — human-readable transcript rendering against the captured payload shape, redaction restored on every path, one renderer for CLI, `--follow`, MCP and the GUI tail (`T2`), with its evidence layer (`T3`).
4. **Part B L7 — `acpgen gui` and `/about`** (§15.9, §20.2 V7-V15): the only unimplemented Part B increment, advertised by three documentation pages while it exits 1 (`T5`).
5. **Confirmed generator defects and refusals** — invalid link load SQL, duplicate-capable hub keys, the two manifest integrity gaps, the retention loss; `DB-2`/`DB-4` refused with coded errors (`T4`).
6. **§15.2 residue — `select --interactive`** (`T6`).
7. **`--target all` closure** — one `generate` produces `ddl`, `load` and `odt`, as §11 and §15.6 state (`T7`).
8. **The data-model ruling `DB-16`** — recorded as a model decision, no code before it (`T8`).
9. **Spec truth-up, documentation drift, release note** (`T1`, `T9`).

**Out of scope, as a decision rather than an omission:** building the Part A §12 suite (`OD-14`); rebuilding Part C (re-verify only); merging the two monitoring stacks (recorded debt); the follow amendment's implementation while it is parked (`OD-4`); closing `BLK-ORACLE-05/06`, `BLK-ODT-07`, `BLK-WEB-RENDER`, `BLK-NLS-HASH` — no agent may connect to Oracle or ODT, so each reopens only with operator-executed evidence.

## 3. Task order and ownership

One writer per file; `CHANGELOG.md`, `docs/README.md` and `README.md` are integrated once, in `T9`.

| # | Task | Owner | Owned files | Depends on | Reviewers |
| --- | --- | --- | --- | --- | --- |
| **T0** | Hygiene: staged-blob withdrawal, park the follow work, record the stray worker | primary thread (git), `documentalist` records | index of `spec/acpgen.spec`, `docs/plans/acpgen-and-monitor-plan.md` §1.4 | `OD-4`, `OD-5` | `team_lead` |
| **T1** | Spec authority (option A), renumber renderer → v1.14, §13 rows, §12 wording, restore §15.9 wording | `documentalist` on `spec_specialist` text | `spec/acpgen.spec` (content move), retirement of `spec/acpgen_and_monitor.spec`, banner in `spec/monitoring.spec`, `docs/README.md` §Specification authority | `T0`, `OD-1`, `OD-2`, `OD-3` | `architect`, `spec_specialist`, `team_lead` |
| **T2** | Renderer rework: capture-shape reader, byte-exact format, width budget, redaction invariant, stderr key, one delta loop | `developer` | `orchestration/transcripts.py`, `external.py`, `views.py`, `monitor.py`, `monitoring_gui.py`, `docs/tasks/transcript-renderer.md` | `T1`, `OD-8` | `itso`, `product_designer`, `tester` |
| **T3** | Renderer evidence: capture-shape builder, sentinel redaction test, one-contract equality, planted violations | `tester` | `tests/support/` builder (new), `tests/test_orchestration_transcripts.py`, `tests/test_orchestration_monitor_follow.py` | `T2` | `team_lead` |
| **T4** | Generator defects `DB-1`, `DB-3`, `DB-17`, `DB-19`, `DB-20`, `DB-21` — sole golden writer, one regeneration | `developer` | `acpgen/sqlgen.py`, `acpgen/validate.py`, affected `tests/fixtures/golden/**` SQL, `tests/fixtures/golden/{link,satellites}/manifest.json`, `tests/test_acpgen_sql_validity.py` (new), affected assertions, `docs/tasks/sql-golden-defects.md` | `OD-7`, `OD-12` | `dba_dwh_specialist`, `tester` |
| **T5** | L7 — `acpgen gui` + `/about` | `developer` | `acpgen/gui.py` (new), `tests/test_acpgen_gui.py` (new), `tests/test_static_scans.py`, `acpgen/cli.py` help epilog, `docs/tasks/L7.md` | `T1`, `T2`, `OD-11` | `tester`, `itso`, `product_designer` |
| **T6** | `select --interactive` | `developer` | `acpgen/selection.py`, `tests/test_acpgen_selection.py`, `docs/tasks/select-interactive.md`, supersession line in `docs/tasks/B-L1a.md` | `T1` | `analyst`, `tester` |
| **T7** | `--target all` closure | `developer` | `acpgen/generate.py`, five test modules, `tests/fixtures/golden/satellites/{odt/**,manifest.json}`, `docs/tasks/generate-target-all.md` | `T4`, `OD-12` | `analyst`, `tester` |
| **T8** | `DB-16` data-model ruling record (no code) | `architect` + `dba_dwh_specialist` | `docs/tasks/hub-key-uniqueness.md` | `OD-6` | `team_lead` |
| **T9** | Docs, changelog, release note | `documentalist` | `docs/monitoring.md`, `docs/orchestration.md`, `docs/README.md`, `README.md`, `CHANGELOG.md`, `docs/tasks/acpgen-v2.3.0.md`, `docs/releases/v2.3.0.md` | `T1`–`T7` | `team_lead` |

Waves: **T0 → T1 ∥ T4 → {T2 → T3} ∥ T5 ∥ T6 → T7 → T8, T9**. T2 and T3 are one gate: the renderer may not be considered done before T3 is green. Concurrent writers get separate worktrees on the same task branch (`OD-13`); T4 is single-writer end to end and regenerates the goldens **once**, so the golden diff is reviewed as one artefact.

## 4. Increments with acceptance checks

Each row is a runnable, testable preview under `build/previews/<task>/` (git-ignored) plus a fixed task commit; the note carries the path, the command, the expected result and the known limits.

### 4.1 T0 — hygiene

Acceptance: `git show :spec/acpgen.spec | wc -l` → `2489` (blob withdrawn); the follow work is documented as parked with its files named in the note; the stray worker is recorded with its evidence; `git status --porcelain` after the hygiene commit shows no index-only entry.

### 4.2 T2 — renderer rework

| Field | Value |
| --- | --- |
| User outcome | An operator reading `transcript` pretty mode, `--follow`, the MCP `orchestration_transcript` tool or the GUI live tail sees readable labeled lines that say what happened, with no secret and no terminal escape in them. |
| Acceptance | Fixtures built by the capture path (`Transcript.capture`, `capture_stderr`), never hand-shaped. One record per line; prefix `HH:MM:SS <- ` / `HH:MM:SS -> `; the label starts at a fixed column and is one of `PROMPT AGENT THOUGHT TOOL USAGE PERMISSION UPDATE ERROR STATUS`, else the ACP method name; `AGENT`/`THOUGHT` non-empty for the captured `content.text` shape; `TOOL [<status>] <kind\|-> <title\|->` with `-- <first content text>` where present; `-` for every absent field, never an empty token; stderr lines render from the key the capture writes; `PERMISSION id=N <title> options: <names>`; the permission result carries its `optionId`; **no output contains `chr(27)` or `chr(7)`**; **no line carries an unredacted value on any path** — reset, delta, run, external, CLI, MCP, GUI — asserted by a sentinel-key test; `views.pretty_text`, `transcripts.render`, `render_text_line`, `external.render_external_text` and the tail queue produce byte-identical lines for one record; `render_text_lines` has a production caller and `format_tail_line` is deleted; every line ≤ 80 display columns, clipped with ASCII `...` without touching the timestamp or the label; `--raw` remains byte-identical to the stored redacted JSONL. |
| Known limit | Tk rendering, contrast and screen-reader traversal stay `BLK-WEB-RENDER`; payload conformance is proven only by the captured-shape fixtures. |

### 4.3 T3 — renderer evidence

Acceptance: a `tests/support/` builder writes fixtures through the capture path; a red meta test shows the old `text`-flat fixture rendering an empty `AGENT`, so the defect cannot return silently; a sentinel `api_key` record proves redaction on the reset **and** delta paths for run and external mode; one equality test covers four entry points; each rule has a planted-violation meta test; the skip count is stated with its composition, never as "≈N".

### 4.4 T4 — generator defects

| Field | Value |
| --- | --- |
| User outcome | The generated link load SQL is SQL, and a case/whitespace variant of a business key cannot create a second hub row; a batch's changed versions are not silently collapsed. |
| Acceptance | `DB-1`: no tuple-repr or list literal, no bare `None/True/False` in any generated `.sql`; the inserted column list and the final projection name the same columns positionally (4 violations in `LNK_ORDER_PRODUCT.sql` today). `DB-3`: hub `first_seen` groups by the hash key only, the business key projected by `KEEP (DENSE_RANK FIRST ORDER BY …)`. `DB-19`: a satellite/effectivity/RTS load keeps every changed version of a hash key inside one batch, or the spec sentence that ratifies latest-per-batch is written. `DB-20`: an attribute-less standard satellite is refused with a coded error. `DB-21`: the SQL-shape scanner exists, and **each rule has a planted-violation meta test**. `DB-17`: both `manifest.json` files and every affected golden are regenerated **once**, in one commit, by a regenerator with a `--plan`/`--write` split and a round-trip test. `DB-2`/`DB-4` refusals per `OD-12`. |
| Known limit | No test executes SQL: the behavioural proof stays `BLK-ORACLE-05`/`BLK-ORACLE-06`. `DB-16` is a model ruling (`T8`), not a code fix. |

### 4.5 T5 — `acpgen gui`

| Field | Value |
| --- | --- |
| User outcome | An operator reads what the tool is and which version it is, on `127.0.0.1`, without a database and without a model. |
| Preview | `acpgen gui --port 8734`, then four `curl` probes recorded in `build/previews/l7/`. |
| Acceptance | V7 literal `127.0.0.1`; `--port` range-checked through `UsageError` → exit 2 with **one** `Error: ` line; `allow_reuse_address = False`; gate order **Host → method → token → path** with a single `Host` header, the target port compared to the bound port, absolute-URI targets refused; missing/foreign `Host` or token → 403 with a generic body; `GET\|HEAD /` and `/about` → 200 with the five V11 headers and no `Server`/`X-Powered-By`; every other path → 404; every other method → 405 with `Allow: GET, HEAD` (501 translated); `/about` carries name, `__version__` (imported, never a second literal) and the constructor line byte-identically; `shutdown()` leaves `fileno() == -1`, no live thread, and a refused connect; `acpgen/gui.py` is the single socket-importing module and imports no `oracledb`/`discovery`/`deploy`/`odt_api`/`generate`/`sqlgen`/`odtgen`; two startup lines, each ≤ 80 columns; no `webbrowser.open`; page structure per V12 with no `href` in the nav. In-process tests: thread with readiness polling (no `sleep`), explicit timeouts, `join(timeout=…)`, ephemeral port through a `serve(port=0)` seam. Suite green with a named skip composition (one skip flips to pass, one import probe starts skipping). |
| Known limit | Rendering, contrast, zoom, screen-reader traversal and browser-side rebinding stay `BLK-WEB-RENDER`. |

### 4.6 T6 — `select --interactive`

Acceptance: on a TTY, pattern prompt, the already-computed table, multi-select persisted to `tables[].selected`, one decision per value (resumable); without a TTY, one `Error: ` line, exit 1, **zero bytes read**; the in-process path is driven by an injected `answers=` iterator as `tests/test_acpgen_suggest.py` already does; no new CLI option. Known limit: the real-pty path is not verifiable in either available interpreter — recorded as `NT-TTY-SELECT`, never as passing.

### 4.7 T7 — `--target all` closure

Acceptance: one `generate` produces `out/ddl`, `out/load` **and** `out/odt`; `manifest.json` names the three phases; the summary count equals `len(tree)` (asserted, not pinned); `deploy --dry-run` after a plain `generate` reports a non-empty ODT plan instead of `No ODT artifact to deploy.`. Renumbering assertions is not enough: `tests/test_acpgen_pit_bridge.py:174` asserts a BV-tail invariant and must be rewritten; the golden diff comes from the T4 regenerator.

### 4.8 T9 — documentation and release note

Acceptance: the §12 sentence replaced by the measured truth (`git ls-files tests/` → 98, `NT-PARTA-SUITE` kept); §13 rows for v1.10, v1.11, v1.12 (§16.12), v1.13 and v1.14; every page mentioning `acpgen gui` or `select --interactive` either says "not implemented in this build" or matches shipped behaviour; `CHANGELOG.md` cites the surviving spec path and files the pane-title change under `Changed`; `docs/releases/v2.3.0.md` follows the v2.2.1 shape — every numeral with its command, interpreter and date, every `BLK-*`/`NT-*` code with owner and reopen condition, every accepted risk **verbatim**; every repository-relative link resolves.

## 5. Decisions the operator must settle

Recommendations are the Project Lead's, under `agents/team_lead.md` (architect → ITSO → product designer → most recent spec).

| # | Decision | Options and measured cost | Recommended |
| --- | --- | --- | --- |
| **OD-1** | **Which file is the release authority?** | **A** — move the merged 2625-line content to `spec/acpgen.spec`, retire the merged path, banner `spec/monitoring.spec`: **0 code lines, 0 test edits**, no frozen seam touched. **B** — repoint the readers: `orchestration/delivery.py:61`, `tests/test_acpgen_packaging.py:33`, `tests/test_orchestration_delivery.py:26`, plus an amendment of §20 V4 ("the seam is frozen"), and 8 self-citations in the merged file would name a file it does not own. | **A** (architect, dba, tester, documentalist, product designer). Condition: the move carries both amendments. |
| **OD-2** | **Numbering.** | Renderer → **v1.14** (v1.13 is taken by the follow amendment, §16.12 keeps v1.12); §13 gains rows v1.10, v1.11, v1.12, v1.13, v1.14; Part A component `1.11.0` → `1.12.0`; release stays `v2.3.0`; §16.12's literal updated accordingly. | **As stated.** |
| **OD-3** | **Is the renderer amendment a requirement of this request?** | It is Part A §5.2/§16.8 text of the request itself, so "out of scope" is not available; the choice is *delivered reworked* or *reverted with the requirement deferred*. | **Delivered reworked** (`T2`/`T3`); reverting is refused — the work is regression-free (`AN-14`) and the requirement is the request's. |
| **OD-4** | **The two unapproved pieces: the parked follow amendment and the stray worker.** | Park the follow work (no owner, no task, no spec detail, its Tk path untested) and let the operator end the stray worker; or revert it, racing a live writer; or adopt it. | **Park it; the process is the operator's to end.** The console never signals a process it did not start. |
| **OD-5** | **Withdraw the staged `spec/acpgen.spec` blob?** | `git restore --staged spec/acpgen.spec`, so the 292-line `v1.0.0` text cannot be published by an unscoped commit. | **Yes** — no task can commit safely while it stands. |
| **OD-6** | **`DB-16` — hub uniqueness.** PK is `(HK, LOAD_DTS)`, so a second hash row with a different `LOAD_DTS` violates nothing; uniqueness comes from the loader's `NOT EXISTS`. | A data-model rule (architect + dba) recorded before any code, or `PK (HK)` with its golden consequences. | **Amend the model rule, then code** (`T8`, no code before the ruling). |
| **OD-7** | **`DB-19` — intra-batch history.** Satellite/effectivity/RTS loads keep only `RN = 1` per hash key, so several CDC updates to one key inside a batch collapse to the last. | Fix the load (keep every changed version) plus a spec sentence, or ratify latest-per-batch in §10.3. | **Fix + spec sentence** (a defect, not a choice: §15.7 evidence is void while it stands). |
| **OD-8** | **The ITSO blocking set.** Reset-path redaction loss; the amendment's claim that redaction is unchanged; no redaction test; ESC/BEL from untrusted text; whole-payload dumps widening disclosure; CLI pretty and MCP never redacting at read. | Accept as blocking for `T2`, or grant a time-bound exception. | **No exception** (precedence 2: ITSO is never overridden by convenience). |
| **OD-9** | **Display policy and `XAUTHORITY`.** Part A §19 forwards `DISPLAY`/`WAYLAND_DISPLAY`/`XAUTHORITY`; §16.5's non-local-`DISPLAY` refusal is unimplemented and, as worded, refuses `ssh -X`'s `localhost:10.0`, contradicting Part C §6. | Withdraw `XAUTHORITY`, rule the policy **host-loopback** in both parts, make display a per-run opt-in; or record a dated risk. | **As the ITSO requires**; the dependency dimension stays **blocked** until offline advisory evidence for `ruamel.yaml`, `pytest`, `setuptools` is supplied by the operator. |
| **OD-10** | **Roles.** `spec_specialist` is mandated by `agents/team_lead.md:21`, absent from the `AGENTS.md` table, and was not consulted; no role owns Part C. | Register both, or accept written gaps. | **Register both**; the `spec_specialist` gap blocks `T1` and the phase verdict. |
| **OD-11** | **L7 control set.** 32-hex token (61-column startup lines against `MAX_LINE = 80`; 64-hex would be 93), `allow_reuse_address = False`, gate order **Host → method → token → path**, 501 → 405, the two frozen-file edits (`cli.py` help epilog, `tests/test_static_scans.py`). | Approve as a set, or amend §20 V9/§5.2 item 8. | **Approve as a set** (`OD-8` of the earlier draft is folded here). |
| **OD-12** | **Generator rulings.** `DB-2`/`DB-4` refused with coded errors; `DB-3` representative key by `KEEP (DENSE_RANK FIRST ORDER BY LOAD_DTS, CDC_SCN)`; `--target all` folds `odt` in. | Refuse and fold in, or generate documented-but-wrong artefacts and amend §11/§15.6. | **Refuse both, `KEEP … FIRST`, fold `odt` in** (`T4`, `T7`). |
| **OD-13** | **Part C language, branch and worktree.** Part C is French against AGENTS.md's English rule (`spec/monitoring.spec` and `spec/achat-web-cli.spec` are French from the initial commit); concurrent writers need disjoint worktrees. | Translate Part C, or a dated per-file exception in `AGENTS.md` §Language; per-task worktrees on `task/acpgen-v2.3.0` with path-scoped commits, or the full per-task-branch procedure. | **Dated per-file exception for the two pre-existing files, Part C translated**; **per-task worktrees on this task branch, path-scoped commits**; the console owns merge, push and the `v2.3.0` branch. |
| **OD-14** | **Does Part A get its §12 test suite (`NT-PARTA-SUITE`)?** | Schedule it, or keep it a recorded gap with corrected wording (the spec's "no `tests/` tree is tracked" is false: 98 tracked files). | **Record, don't build**, and correct the sentence in `T1`. |

## 6. Blocked items and what is not claimed

| Code | Item | Proposed |
| --- | --- | --- |
| `BLK-ORACLE-05` | DDL on an empty schema | owner becomes the **operator** in an approved schema; the `dba_dwh_specialist` reviews attached evidence. "Through `acpgen`'s own entry points" is unachievable under AGENTS.md and is rewritten. |
| `BLK-ORACLE-06` | Initial load and micro-batch | as above; also depends on `BLK-ODT-07` once `DB-1` is fixed. |
| `BLK-ODT-07` | Real ODT object creation | keep; the environment action is named, and no real `deploy` runs before `DB-1` is fixed. |
| `BLK-WEB-RENDER` | Rendering, contrast, zoom, screen-reader traversal, browser-side rebinding | keep, one dated evidence row per surface. |
| `BLK-TTY-INTERACTIVE` | `select --interactive` on a real terminal | `T6` closes the code path; the pty proof stays blocked as `NT-TTY-SELECT`. |
| `BLK-NLS-HASH` | hash-key stability under a non-default NLS | re-register in §15 alongside the other blocks. |
| `NT-PARTA-SUITE` | Part A §12 suite | recorded, not built (`OD-14`); the blanket "no `tests/` tree" sentence is corrected in `T1`. |

**Never claimed** in this plan or any note it produces: that the SQL goldens prove §15.6/§15.7; that generated link SQL executes today; that hub business keys are unique today; that a PIT may be modelled over any multi-active satellite; that Part A §12, §16.6 or §16.11 are satisfied; that the renderer is human-readable, approved, or that redaction is unchanged; that the parked follow work is authorised or reviewed; that §15.9 exists today, so L7 acceptance is not citable until `T1`; that `acpgen gui` renders; that any test count other than a measured one exists — not 925, not 948, not 956 as this request's baseline; that the worktree is reproducible while `OD-4` is open; that plan revision v1 describes the current spec.

## 7. How the Project Lead reconciled the consultations

Rulings, in its precedence order (architect → ITSO → product designer → most recent spec):

- **Authority (OD-1):** option A, on the architect's measurement. Condition added: the content move carries the 2625-line text with both amendments.
- **Numbering (OD-2):** the renderer moves to **v1.14** rather than renumbering the follow amendment, because the follow text is the most recent content — superseded content is renumbered, never deleted.
- **Renderer disposition (OD-3):** reworked, not reverted: ITSO-1/ITSO-2 are blocking, and AN-5/AN-6/AN-7, DEV-3/DEV-4/DEV-6 and PD-1…PD-4 show the format is not yet a format; but AN-14 proves the work regression-free and the requirement belongs to the request.
- **Follow work (OD-4):** parked, not reverted — reverting would race a live writer whose run row no longer exists.
- **Data rulings:** `DB-16` is a model decision (`T8`); `DB-19` is a defect; `DB-20`/`DB-21` are defects; `DB-22` stays a recorded block.
- **Tester's blocking rulings stand** (`TST-1`, `TST-3`, `TST-4`); `TST-9` is UNVERIFIED, not blocking. ITSO-1 outranks any "acceptable" reading.
- **One author-visible disagreement is recorded rather than smoothed:** the primary thread proposed `v1.13` for the renderer and a single `T2`; the Project Lead ruled `v1.14` and split implementation (`T2`) from evidence (`T3`). The plan follows the Project Lead.

## 8. Role register

| Role | Contribution | Material findings carried |
| --- | --- | --- |
| `team_lead` | Spec gate FAIL for both generator/merged specs and PASS for the other two; precedence rulings; task set; nested delegation unavailable | `TL-1`…`TL-12` |
| `analyst` | Requirement delta by execution across all three parts; both amendments assessed as requirements; increment proposal | `AN-1`…`AN-15` |
| `architect` | Spec authority priced as an interface question (A = 0 code lines); the renderer is three delta paths and a lost redaction layer; L7 seam already wired; version embedding is one design, two declarations | `AR-1`…`AR-12` |
| `dba_dwh_specialist` | Rule-by-rule DV conformance from the goldens; `DB-1`/`DB-3` confirmed and part of `DB-1` refuted; new PK, manifest, retention, NLS findings; **no data impact** for Part A, Part C and L7 | `DB-1`…`DB-22` |
| `itso` | **Approval withheld**: redaction regression, control-byte injection, payload dumps, label/index integrity, bind hijack, display policy, Part C audit gap; dependency dimension blocked | `ITSO-1`…`ITSO-18` |
| `developer` | File-level fix shapes for the renderer, the stderr key, the one-delta-loop, `gui.py`, the port check and both data defects; single golden writer | `DEV-1`…`DEV-14` |
| `tester` | Re-measured baseline with hashes; the 23 tests certify the defect; redaction invariant; in-process loopback strategy; planted-violation rule; counting discipline | `TST-1`…`TST-10` |
| `documentalist` | Note set and id convention; drift corrections with target wording; release-note shape and the never-claim list; language rule | `DOC-1`…`DOC-15` |
| `product_designer` | **Design impact: yes.** Byte-exact line format with a fixed label column, no empty field, ≤ 80 columns; live-tail labels and empty states; L7 presentation floor; 32-hex startup lines | `PD-1`…`PD-13` |
| `spec_specialist` | **Not consulted — required-role gap** (§9). Its contribution to this revision is `UNVERIFIED`. | `—` |

No role was unavailable. `dba_dwh_specialist` declares **no data impact** for this delivery while failing the data gate on the spec's claims — both statements are recorded, not merged.

## 9. Required-role gaps and governance notes

- **`spec_specialist` is the one required-role gap of this phase.** `agents/team_lead.md:21` makes a pass through it mandatory at every boundary where `spec/` changed — and `spec/` changed twice during the step — but it is absent from the `AGENTS.md` role table and was not consulted. It blocks `T1`, any pass verdict on the current 2625-line file, and therefore approval.
- **No role owns Part C (`achat`)**, although it is delivered (`OD-10`).
- **Nested delegation is unavailable** in this client, so the Project Lead's assignments were dispatched from the primary thread. Recorded as a client limitation, not a role gap.
- **Hygiene before any commit:** the index blob (`OD-5`), the stray worker (`OD-4`), and path-scoped commits, because an unscoped `git commit` publishes the index and the unapproved work.
- **Counting discipline:** every number in a task note carries `measured` (command, interpreter, date, spec/dev commit and hash, `git status --porcelain` state) or `claimed by <role>` or `blocked (<code>)`. No `BLK-*`/`NT-*` code is ever joined with "passed", and skip counts are stated with their composition.

## 10. What approval would authorise, and what it would not

- **Authorised on approval:** `T0`…`T9` as scoped, with the decisions as answered; read-only review continues; previews are shared as they land.
- **Not authorised:** default-branch integration, the `v2.3.0` branch or tag, any security exception not granted in `OD-8`/`OD-9`, any spec write outside `T1`, Part A §12 suite work (`OD-14`), implementing the parked follow amendment (`OD-4`), and any data-model change before `T8` is ruled (`OD-6`).
- **Approval is requested on the plan, not on its decisions:** `OD-1`…`OD-14` each need an answer, and `OD-1` gates the rest because it decides which file every later step quotes.
