# Proposed plan — `spec/acpgen_and_monitor.spec` (Parts A, B, C)

| Key | Value |
| --- | --- |
| Status | **Proposed plan, revision v3 — review return with conditions, awaiting the operator's explicit approval and answers to §5.** The Project Lead's plan-review ruling is **PASS WITH CONDITIONS, non-blocking**; its conditions are applied in this text and its one remaining process condition is `T1b`'s gate re-run (§9). Nothing here is authorised or started. Revision v3 supersedes revision v2 (same path, commit `9fb37dd`); what changed is listed in §0. |
| Request | `spec/acpgen_and_monitor.spec` (the spec is the request and defines its scope). Worktree content 2625 lines, sha256 `dfb2a31f3560c62f…`; `HEAD` carries 2587 lines, sha256 `5533e4d6…`. |
| Worktree | `/mnt/c/DEV/AcpGenerator`, branch `task/acpgen-v2.3.0`, `HEAD` `9fb37dd`, dirty, **and written by two live processes during the review** (§1.5). |
| Prepared by | Primary thread, dispatching the Project Lead's assignments. Nested delegation is unavailable in this client, so every consultation ran from the primary thread as a generic child given its role ID, worktree, branch and exact `agents/<id>.md` path, instructed to read `AGENTS.md` and that profile first. |
| Consultations | **Three waves in this phase, seven roles consulted**, all read-only: wave 1 `team_lead`, `spec_specialist`, `product_designer` in parallel; wave 2 `architect`, `dba_dwh_specialist`, `itso`, `tester` in parallel, focused by wave 1; wave 3 `team_lead` reconciliation of this revision. `analyst`, `developer` and `documentalist` contributed in the `plan` phase and their input is **reused, not re-derived**. **No role was unavailable; none reported no impact.** |
| Required-role gap | **Closed in this step.** `agents/team_lead.md:21` requires a `spec_specialist` pass at every boundary where `spec/` changed, and `spec/` changed twice. The gate was never run in the `plan` step; it ran now, and its verdict is **FAIL with six conditions** (§8, `SPEC-R*`), all folded into `T1a`/`T1b`. Its absence from the `AGENTS.md` role table is a separate process gap (`OD-10`). |
| Competing request | `docs/plans/acpgen2-plan.md` (commit `c3a9f61`) is a second, unapproved plan for the same file read as a different request. It blocks approval and is decision **`OD-15`**. |

## 0. Revision history

- **v3 (this document)** — plan-review revision. Corrects v2's stale `HEAD`, its line citations (every spec line after `spec:165` was 8 low), its refuted stderr-key defect, its unimplementable line format, its missing `T1`/`T8` acceptance blocks, its double-owned files and manifests, its module and skip counts; adds the `spec_specialist` gate verdict, the product designer's design findings for `T1`/`T6`/`T9`, the data rulings as rulings rather than questions, the competing-plan conflict, and the width rule scoped to console lines and presented as **new** norm text.
- **v2** (`9fb37dd`) — first reconciliation after five wave-A/B/C consultations. Kept as history; its numbers are superseded by §1 and must not be cited.
- **v1** (uncommitted, 15:51 local) — measured against a 2617-line spec that is not in git. Superseded, not citable.
- **Superseded finding ids, recorded not dropped:** `DB-17` (manifest regeneration procedure) is `T4`'s regenerator with its `--plan`/`--write` split and round-trip test; `DB-21` (no SQL-shape scanner) is `T4`'s `tests/test_acpgen_sql_validity.py` with its planted-violation meta tests. Both keep their substance and lose their standalone numbers. `DB-20` (attribute-less standard satellite) and `DB-23` (PIT over a multi-active satellite) are the re-registered rules that the earlier numbering called `DB-2` and `DB-4`.

## 1. Verified baseline (measured, at `9fb37dd`)

### 1.1 The suite

```
cd tests && ../.venv/Scripts/python.exe -B -m unittest discover -s . -p "test_*.py" -t .
→ Ran 956 tests in 100.520s — OK (skipped=12), exit 0
```

Re-measured three times during the review (primary thread 100.520s, `architect` 100.353s, `tester` 100.586s) against spec sha256 `dfb2a31f…`. Interpreter `.venv` CPython 3.14.7 (win64); the WSL interpreter has no `ruamel.yaml`, no `tkinter`, no `pytest`, and cannot run the suite.

The 12 skips, by name: **6** POSIX-pty (`test_achat_confirm` ×5, `test_achat_token_surface` ×1), **5** POSIX-permission probes (`test_achat_exitcodes` ×1, `test_achat_state` ×4), **1** static scan (`test_static_scans.GuiDenylistTests.test_gui_module_denylist`, skipping because `acpgen/gui.py` is absent). The plan's earlier "static-scan/import-probe pair" was wrong: `tests/test_acpgen_packaging.py:380-397` **passes** today and starts skipping after L7. Landing L7 therefore keeps the count at 12 while **trading a behaviour's only test for a skip** — `TEST-R10` requires that test to be made skip-free instead.

The plan's 16:05 row (948 tests, spec `195e02f5…`, 2617 lines) is not reproducible: that text exists in no commit. It stands as *claimed by the `plan` step*, never as this request's baseline.

### 1.2 What is already implemented

| Part | State | Evidence |
| --- | --- | --- |
| A (control plane) | 15 modules, component `1.11.0`; L1–L5 and v1.6–v1.11 shipped; §16.12's About entry exists | `python -m orchestration --version` → `python.exe -m orchestration 1.11.0`; `orchestration/monitoring_gui.py:18-24,47` |
| B (generator) | **23 modules** today (`24` only after `gui.py` lands), component `2.3.0`; L1–L6 shipped; `gui` declared and refusing | `acpgen --version` → `acpgen 2.3.0`; `acpgen gui --port 8734` → `Error: gui is not implemented in this build`, exit 1; `acpgen/gui.py` absent |
| C (achat monitoring) | 11 verbs, 10 `achat/monitoring/` modules, 12 `test_achat_*` modules | `achat/cli.py:26-37`, `achat/monitoring/` |

Parts A and C are delivered; Part B lacks its last increment and carries confirmed data defects. Two documentation pages advertise `acpgen gui` (`docs/README.md:15`, `docs/monitoring.md:99`) and `README.md:98-100` advertises `select --interactive` while both refuse.

### 1.3 Three states of the release authority

| File | Lines | sha256 | State |
| --- | --- | --- | --- |
| `spec/acpgen_and_monitor.spec` | 2625 | `dfb2a31f…` | worktree, unstaged, `+44/−6` against its tracked base |
| `spec/acpgen_and_monitor.spec` @ `9fb37dd` | 2587 | `5533e4d6…` | tracked base |
| `spec/acpgen.spec` | 2489 | `328bd134…` | worktree **equals `HEAD`** |
| `spec/acpgen.spec` in the index | 292 | `789baa78…` | staging-only "acpgen2 `v1.0.0`" text, **unreachable from every ref** |

The index blob is the only copy of that text (`git rev-list --all --objects` contains it zero times). `OD-5` therefore withdraws it only *after* it is preserved.

### 1.4 The spec moved twice, and the labels collide

The worktree delta is the two unapproved amendments: a `v1.12` block for human-readable transcript rendering and a `v1.13` block for a follow-selected-agent live tail. Renderer text sits at `spec:60,157,380,913,1200,1223`; `### 16.12 Version embedding (v1.12 — normative)` is at `spec:1422`; the follow block starts at `spec:165`. Revision v2's citations (`372,905,1192,1215,1414`) are the offsets of a 2617-line revision that does not exist.

Under the spec-writing rules the collision is a **duplicate identifier**, not superseded content: version embedding and transcript rendering are orthogonal, so nothing "wins". §16.12 keeps `v1.12` (corroborated by released notes and the shipped `1.11.0`); the renderer takes `v1.14`, and the reassignment is **recorded** in a top-of-file changelog, at §16.12 and in the §13 row (`OD-2`).

Part A also contains two contradictory normative line formats (`spec:376` vs `spec:381-384`), a stderr shape that contradicts §16.10 (`spec:387-388` vs `spec:1387`), three on-screen label columns, no field paths into the ACP payload, no requirement IDs, no acceptance criteria in either amendment, and a false invariant at `spec:1205` ("Redaction is unchanged"). Part A has **no width rule at all**: the merged spec contains zero "80 column" sentences, and the only 80-column constant in the tree is `MAX_LINE = 80` in `acpgen/presentation.py:28`, i.e. code, not norm. A console width rule for the transcript renderer is therefore **new normative text**, proposed in `T1b` and priced as `OD-16`.

### 1.5 The worktree is dirty, and two live processes write it

| State | Content | Assessment |
| --- | --- | --- |
| index only | `spec/acpgen.spec` = the 292-line acpgen2 text | hazard: an unscoped commit publishes it and repoints `spec_release()` to `v1.0.0`, reddening four version assertions |
| unstaged | `orchestration/{transcripts,external,monitor,monitoring_gui}.py`, `CHANGELOG.md`, `docs/monitoring.md`, `spec/acpgen_and_monitor.spec` | the two amendments plus the parked v1.13 follow work, unreviewed |
| untracked | `docs/tasks/transcript-human-readable.md`, `docs/tasks/agent-selection-drives-transcript.md` (the `v1.13` note), `tests/test_orchestration_transcripts.py` (23 tests), `tests/test_orchestration_monitor_follow.py` (8 tests) | idem; the note paths are not the ones `T2`/`T3` will own, and the 8-test module exercises code `T0` quarantines |
| writer 1 | pid **667235**, `python -m orchestration start bcc267075d3e --max-retries 3 --acknowledge-uncertain`, ~3 h old | run-level row absent, **step rows present** (`plan`/`approval`/`plan-review` passed, `implement` stopped 14:05:38Z); its run row premise is corrected, the hazard stands |
| writer 2 | pid **1177594**, `python -m orchestration start f71de36543be …` — the console running this review | it appends to `.acp-orchestrator/transcripts/` (43,895 → 43,977 → 44,056 rendered lines in three consecutive reads) and imports this worktree's modules editable |

Consequence for every check below: **no acceptance check may read `.acp-orchestrator/`** (it is a moving source), and no verdict may be claimed against a commit from the running process without a restart. Parking the stray worker does not by itself restore reproducibility while writer 2 lives.

### 1.6 Renderer defects, measured store-wide

**Read the column caveat first.** These figures come from `.acp-orchestrator/transcripts/`, which §1.5 shows is being written while it is read. They are true of one instant, they are **not reproducible**, and no acceptance check in §4 may use them: every fixture and every assertion below is synthetic. They are recorded because they establish the order of magnitude of each defect, which the plan's earlier one-attempt sample understated by two orders.

| Defect | Measurement |
| --- | --- |
| `AGENT` / `THOUGHT` bodies empty | **1,699 / 1,699** and **23,126 / 23,126** rendered lines; the code reads `update["text"]` (`transcripts.py:347,349`), the capture writes `content.text` |
| `TOOL` degraded | **4,131 / 4,131** lines render `TOOL [in_progress]`; `title`/`kind`/`status` sit at the payload top level, the code reads `update["toolCall"]` (`transcripts.py:326`) |
| stderr unbounded | the longest rendered line is **1,420** columns from a `dir == "stderr"` record; 23 of 339 stderr lines exceed 200; the stderr branch is the only one that skips `clip()` (`transcripts.py:387`) |
| width | **20.9 %** of 43,977 rendered lines exceed 80 columns; 253 exceed 200; every `USAGE` (3,241) and `PERMISSION` (5,509) line exceeds 80 |
| label column | 26, 28 or 40 depending on the envelope, so "a fixed column" is a function of the method name |
| line forging | an stderr payload containing `\n` or `\r` renders as more than one physical line, indistinguishable from real records (`ITSO-R3`) |
| redaction | the run-mode **reset** path renders `read_transcript()` records with no `redact` (`monitor.py:436-439`) where `HEAD` did `json.dumps(redact(record))`; `read_lines_from` re-redacts (`transcripts.py:218`), `read_transcript` does not (`:142-162`) |
| control bytes | `chr(27)`/`chr(7)` reach the terminal (`TEST-R5`), and the existing test that claims otherwise uses a fixture that cannot contain them |

Two earlier claims are **refuted and struck**: the stderr key defect (capture writes and all readers read `payload`, `transcripts.py:117`/`:387`, `monitor.py:103`, `monitoring_gui.py:296`) and "§15.9 does not exist so L7 is not citable" (the criterion is citable today as Part B §15 item 9, `spec:2248-2261`; only the label is missing).

## 2. Scope

**In scope**, because each item is an unimplemented normative requirement of the request or a defect measured above:

1. **Hygiene** — preserve and withdraw the staged foreign blob, quarantine the parked follow work, record the two writers (`T0`).
2. **One spec authority** — the request names a file no code reads; the move is priced at 0 code lines and 0 test edits (`T1a`).
3. **Spec truth-up** — the six `spec_specialist` conditions, so the request can be approved as a spec and the renderer format is testable (`T1b`).
4. **Part A renderer completion** — capture-shape reader, one redaction invariant, control-byte strip, stderr clip, one physical line per record, width as a console-only fit, one renderer for CLI, `--follow`, MCP and the GUI tail (`T2`), with its evidence layer (`T3`).
5. **Part B L7 — `acpgen gui` and `/about`** (§20.2 V7–V15, Part B §15 item 9): one new module and one new test module (`T5`).
6. **Confirmed generator defects** — `DB-1`, `DB-3`, `DB-19`, `DB-20`, plus the new `DB-23` (PIT over a multi-active satellite), one golden regeneration (`T4`).
7. **`DB-16`** — the hub/link uniqueness rule and its enforcement in the DDL (`T8`).
8. **§15.2 residue — `select --interactive`** (`T6`).
9. **`--target all` closure** (`T7`).
10. **Documentation, changelog, release note** (`T9`).

**Out of scope, as decisions rather than omissions:** the `acpgen2` direction while `OD-15` is open; building the Part A §12 suite (`OD-14`); rebuilding Part C; merging the two monitoring stacks; implementing the parked `v1.13` amendment (`OD-4`); closing `BLK-ORACLE-05/06`, `BLK-ODT-07`, `BLK-WEB-RENDER`, `BLK-NLS-HASH` — no agent may connect to Oracle or ODT, so each reopens only with operator-executed evidence.

## 3. Task order and ownership

One writer per file. `CHANGELOG.md`, `README.md` and `docs/monitoring.md` are integrated once, in `T9`; `docs/README.md` belongs to `T1a`.

| # | Task | Owner | Owned files | Depends on | Reviewers |
| --- | --- | --- | --- | --- | --- |
| **T0** | Hygiene: preserve then withdraw the index blob, quarantine the parked `v1.13` hunks **and its two notes and 8-test module**, record both writer processes | git steps: primary thread; code quarantine: `developer`; record: `documentalist` | index of `spec/acpgen.spec`; `orchestration/monitor.py` + `orchestration/monitoring_gui.py` (quarantine only); `docs/tasks/transcript-human-readable.md` + `docs/tasks/agent-selection-drives-transcript.md` + `tests/test_orchestration_monitor_follow.py` (move under `build/parked/v1.13/`, git-ignored); `docs/tasks/plan-hygiene.md` | `OD-4`, `OD-5` | `team_lead`, `itso` |
| **T1a** | Spec authority: move the reviewed **2625-line worktree content** (both amendments included, Part C excluded per `OD-13`) into `spec/acpgen.spec` with a rewritten header, retire the merged path, banner `spec/monitoring.spec`, add the authority section to `docs/README.md` | `documentalist` | `spec/acpgen.spec` (content), retirement of `spec/acpgen_and_monitor.spec`, `spec/monitoring.spec` (banner), `docs/README.md` §Specification authority, `tests/test_spec_authority.py` (new) | `T0`, `OD-1`, `OD-15` | `spec_specialist`, `architect`, `team_lead` |
| **T1b** | Spec truth-up: the six gate conditions — testable line floor, `v1.13` marked deferred with §16.9.4 amended, numbering and changelog, `v1.10`/`v1.11` rows, Part C language, redaction invariant corrected, the width rule written as new norm text | `documentalist` under `spec_specialist` text | `spec/acpgen.spec` §5.2, §13, §15, §16.8, §16.9.4, §16.12, header; `tests/test_spec_truthup.py` (new) | `T1a`, `T2` (format ruled), `OD-2`, `OD-13`, `OD-16` | `spec_specialist`, `product_designer`, `team_lead` |
| **T2** | Renderer rework: capture-shape reader, one redaction invariant, control-byte strip, stderr clip, one physical line per record, console width fit, one renderer for four surfaces | `developer` | `orchestration/transcripts.py`, `external.py`, `monitor.py`, `monitoring_gui.py`, `views.py`; `docs/tasks/transcript-renderer.md` | `T1a`, `OD-3`, `OD-8` | `itso`, `product_designer`, `tester` |
| **T3** | Renderer evidence: stored-not-captured fixture builder, reset/delta sentinel, planted violations, control bytes, four-producer equality | `tester` | `tests/support/` (builder), `tests/test_orchestration_transcripts.py` | `T2` | `team_lead`, `itso` |
| **T4** | Generator defects `DB-1`, `DB-3`, `DB-19`, `DB-20`, `DB-23` — sole golden writer, all five manifests, one regeneration (this is the substance of the earlier `DB-17` and `DB-21`) | `developer` | `acpgen/sqlgen.py`, `acpgen/validate.py`, `tests/fixtures/golden/**` (SQL and all 5 `manifest.json`), `tests/test_acpgen_sql_validity.py` (new), the assertions named in §4.5, `docs/tasks/sql-golden-defects.md` | `OD-12` | `dba_dwh_specialist`, `tester` |
| **T5** | L7 — `acpgen gui`, `/about`, and the skip-free replacement of the unlanded-handler test | `developer` | `acpgen/gui.py` (new), `tests/test_acpgen_gui.py` (new), `tests/test_static_scans.py`, `tests/test_acpgen_packaging.py`, `docs/tasks/L7.md` | `T1a`, `OD-11` | `tester`, `itso`, `product_designer` |
| **T6** | `select --interactive` | `developer` | `acpgen/selection.py`, `tests/test_acpgen_selection.py`, `docs/tasks/select-interactive.md` | `T1a` | `analyst`, `product_designer`, `tester` |
| **T7** | `--target all` closure | `developer` | `acpgen/generate.py`, the five modules named in §4.9, `docs/tasks/generate-target-all.md` | `T4` | `analyst`, `tester` |
| **T8** | `DB-16` ruling and enforcement record | `dba_dwh_specialist` (architect reviews) | `docs/tasks/hub-key-uniqueness.md`, `tests/test_acpgen_hub_uniqueness.py` (new) | `T4`, `OD-6` | `architect`, `team_lead` |
| **T9** | Docs, changelog, release note | `documentalist` | `docs/monitoring.md`, `docs/orchestration.md`, `README.md`, `CHANGELOG.md`, `docs/tasks/acpgen-v2.3.0.md`, `docs/releases/v2.3.0.md` | `T1a`–`T8` | `team_lead`, `product_designer` |

Waves: **`T0` → `T1a ∥ T4` → `{T2 → T3} ∥ T5 ∥ T6` → `T7` → `T8` → `T1b`, `T9`**. `T1b` lands after `T2` on purpose: no unapproved format reaches the release authority, and one task stays authorised to amend the spec after the rework. `T2`/`T3` are one gate. Concurrent writers get separate worktrees on this branch (`OD-13`); `T4` is single-writer end to end and regenerates the goldens once, so the diff is reviewed as one artefact.

## 4. Acceptance checks

Each row is a runnable preview under `build/previews/<task>/` (git-ignored) plus a fixed task commit. No check reads `.acp-orchestrator/`; every fixture is synthetic.

### 4.1 T0 — hygiene

`git show :spec/acpgen.spec | wc -l` → **292** before the withdrawal and **2489** after it, with `git diff --cached --name-only` empty and the preserved copy named in the note with its sha256 (`789baa78…`) and the path it was preserved to; the parked `v1.13` material is enumerated file-by-file (the two `monitor.py` hunks, the `monitoring_gui.py` poll-path echo, the two note paths, the 8-test module) and moved under `build/parked/v1.13/`, so `tests/` no longer contains an unowned module that silently grows the suite — asserted by `ls tests/test_orchestration_monitor_follow.py` failing and the suite count dropping by 8; both pids, commands, cwds and start times are recorded; the note states that a kill is the operator's gesture only, after a fresh live scan; `git status --porcelain` shows no index-only entry afterwards.

### 4.2 T1a — spec authority

The move is a recorded, enumerated diff, never a claimed hash equality: the note records the source hash (`dfb2a31f…`, 2625 lines) and the post-move hash, and `git diff` of the moved content is **exactly** three hunks — the header block, the Part C removal, and nothing else. `git ls-files spec/` no longer lists `spec/acpgen_and_monitor.spec` and the file is absent; `python -B -c "from orchestration import delivery; print(delivery.spec_release('.'))"` → `v2.3.0`; `tests/test_acpgen_packaging.py` and `tests/test_orchestration_delivery.py` stay green **unedited** (exactly one `Version` row, exactly two `Component version` rows, neither matching `SPEC_VERSION_RE`); the new `tests/test_spec_authority.py` asserts the header names Parts A and B and points Part C at `spec/monitoring.spec`, the changelog records the merge and states that the two amendments are **present verbatim and not yet approved**, exactly one `## Specification authority` section exists in `docs/README.md`, and the two amendments' opening lines survive byte-identically; `spec/monitoring.spec` gains exactly one supersession banner naming which text is normative. The `acpgen_and_monitor` string is still allowed to appear in `CHANGELOG.md` (repointed in `T9`) and in this plan file; `tests/test_spec_authority.py` excludes both paths explicitly.

### 4.3 T1b — spec truth-up

The six gate conditions are each asserted by `T1b`'s own new module `tests/test_spec_truthup.py`: a closed label set in authoring order with one line shape per label that explicitly supersedes the earlier `TOOL <name>` shape; the field paths (`params.update.content.text`, top-level `title`/`kind`/`status`, `params.options[].name`, `outcome.optionId`); a timestamp prefix on every record; `-` for absent fields; the width rule written as **new** Part A norm text, not presented as an existing clause; one reconciled stderr shape; `v1.14` assigned to the renderer with the reassignment recorded in the top-of-file changelog, at §16.12 and in the §13 row; `v1.10`/`v1.11` rows present; `v1.13` marked *normative, deferred* and §16.9.4 amended to match; the false "Redaction is unchanged" sentence replaced; Part C translated or excluded (`OD-13`). **Then the spec gate is re-run** and its verdict, files and hashes are stored per phase before the approval boundary (`agents/team_lead.md:21`).

### 4.4 T2 — renderer rework

| Field | Value |
| --- | --- |
| User outcome | An operator reading `transcript` pretty mode, `--follow`, the MCP transcript tool or the GUI live tail sees one readable labeled line per event, with no secret, no terminal escape and no forged record in it. |
| Acceptance | Fixtures are **synthetic**, built by `T3`'s stored-not-captured builder; none is derived from `.acp-orchestrator/`. `AGENT`/`THOUGHT` bodies come from `content.text` and are non-empty for every captured chunk; `TOOL [<status>] <kind\|-> <title\|->` reads the payload's top-level fields and appends `-- <first content text>` where the spec's update shape provides it; every absent field prints `-`, never an empty token; **one record is one physical line** — `\n`, `\r`, `\t` collapsed and `chr(27)`/`chr(7)` stripped, asserted with a fixture that contains the bytes; the stderr payload passes through the same clip as every other field; **one redaction invariant**: the reset path renders records after `redact()`, or renders the already-redacted raw lines through `render_text_line`, so reset and delta share one code path, and no surface prints a line whose fields `redact()` would change; width is a `fit(line, width)` step with a canonical default of *no* width applied, `80` for `transcript`/`--follow`/MCP and the pane's column width (clamped 80–200) for the GUI, with equality asserted at equal width; clipping removes trailing free text only and never the timestamp, the label, `[<status>]`, `kind`, `<title>`, an `optionId` or a `PERMISSION` option name; `USAGE` and `PERMISSION` keep the spec's full field set, and their widths are **re-measured from the synthetic fixtures** and pinned as constants that move with the spec; `views.transcript_text`, `transcripts.render`, `render_text_line`, `views.follow_transcript`, `external.render_external_text` and the tail queue produce byte-identical lines for one record set; `render_text_lines` has a production caller or is deleted; `format_tail_line` is deleted; `--raw` stays byte-identical to the stored redacted JSONL. |
| Known limit | Tk rendering, contrast and screen-reader traversal stay `BLK-WEB-RENDER`. |

### 4.5 T3 — renderer evidence

A `tests/support/` builder writes fixtures **stored, not captured**, and its docstring says why: a transcript this build's capture did not write (rotated archive, restored backup, neighbouring tool). The sentinel lives in a rendered field of an unknown-kind payload (class B), never on a top-level envelope key; one assertion per path × mode (reset, delta, run, external) over the tail queue, the CLI and the MCP text; a planted-violation meta test proves the suite goes red when the reset path stops redacting; a meta test shows the old flat-`text` fixture rendering an empty `AGENT`; the control-byte test uses a fixture that contains ESC and BEL; one equality test covers the four producers at equal width; the skip count is stated with its composition, and `T3` **asserts** the count rather than editing `tests/test_acpgen_packaging.py`, which `T5` owns. `T3` touches no file owned by another task.

### 4.6 T4 — generator defects

`DB-1`: no `.` followed by `(`, no `[`/`]` and no bare `None|True|False` in any generated `.sql`, asserted by a **token-shape** scanner — not by column arity, which passes today (5 vs 5 measured); the 12 repr sites per link load file are the count the scanner must find. `DB-3`: hub and link `first_seen` group by the hash key alone, with the business key projected through `KEEP (DENSE_RANK FIRST ORDER BY LOAD_DTS, CDC_SCN)`; the arbitration text says both failure branches (duplicate row, or `ORA-00001` when the timestamps match). `DB-19`: a `ROW_NUMBER` partition of `(HK, LOAD_DTS)` with a `LAG` chain in `(CDC_TS, CDC_SCN)` order, and `MSAT_ORDER_PRODUCT_LINE.sql` asserted byte-identical afterwards. `DB-20`: an attribute-less standard satellite is refused with a coded error naming the satellite, from the model/generate path, so `validate` and `generate` fail identically. `DB-23`: a PIT over a multi-active satellite is refused with a coded error. `--target all` folding `odt` in is `T7`, not here. All five `manifest.json` files are regenerated once, by a regenerator with a `--plan`/`--write` split and a round-trip test; the acceptance is a recompute-on-disk check over all 58 entries, plus the specific assertions named in §4.9 and in `DB-16`'s record (§4.10).

### 4.7 T5 — `acpgen gui`

| Field | Value |
| --- | --- |
| Preview | `acpgen gui --port 8734`, four `curl` probes and the two startup lines recorded in `build/previews/l7/`. |
| Acceptance | V7 literal `127.0.0.1`; `--port` out of range → `UsageError`, exit 2, one `Error: ` line (an invalid integer keeps argparse's pinned pair, unchanged); `allow_reuse_address = False`; gate order **Host → method → token → path**, one `Host` header, target port compared to the bound port, absolute-URI targets refused; missing or foreign `Host`/token → 403 with V13's generic body; `GET\|HEAD /` and `/about` → 200 with the five V11 headers and no `Server`/`X-Powered-By`; other paths → 404; other methods → 405 with `Allow: GET, HEAD` (501 translated); `/about` carries the name, the imported `__version__` and the constructor line byte-identically from one declared source; **V12's ten properties asserted verbatim**: `lang="en"`, one `<h1>`, `<title>` equal to it and non-empty, one `<main>`, one `<nav aria-label="Main">`, no skipped heading level, no `<script>`, no form, no image, no external URL, and no token in any header; the nav holds at least one same-document fragment link so it is not an empty landmark; the in-process accessibility assertions — no `style`/`<style>`/colour-class, no `tabindex`/`autofocus`/`<form>`/`<script>`, no fixed-size element, document order `nav → h1 → main`; `shutdown()` leaves `fileno() == -1`, no live thread, a refused connect; `acpgen/gui.py` is the single socket-importing module and imports no heavy part-B module; the two startup lines state their content, order and width (29 + 32 = 61 columns for a 32-hex token), and the V9 singular-"line" deviation is recorded; no `webbrowser.open`; in-process tests use a thread with readiness polling, explicit timeouts, `join(timeout=…)` and a `serve(port=0)` seam; `acpgen/cli.py`'s parser needs **no** edit — it already accepts `gui` and `--port` — and if a help epilog is added it stays within `MAX_LINE = 80`; `tests/test_acpgen_packaging.py`'s unlanded-handler assertion is made **skip-free** through a synthetic command whose handler module does not exist (copy `cli.COMMANDS`, add the ghost entry, `addCleanup` to restore), so the suite keeps 6 + 5 skips and L7 does not trade a behaviour's only test for a skip. |
| Known limit | Rendering, contrast, zoom, screen-reader traversal and browser-side rebinding stay `BLK-WEB-RENDER`. |

### 4.8 T6 — `select --interactive`

On a TTY: a prompt that states its own keys (`type to filter, space to toggle, enter to accept, q to quit`), the four columns `name`, `columns`, `rows`, `status` with the three status words spelled out, multi-select persisted to `tables[].selected`, one decision per value, resumable through the existing `answers=` seam. Without a TTY: one `Error: ` line naming cause and remedy, exit 1, **zero bytes read**. An empty match prints `No object matches <pattern>. Type to change the filter, or q to quit.` and exits 0; no zero-row table. No new CLI option. Known limit: the real-pty path stays `NT-TTY-SELECT`, never claimed as passing.

### 4.9 T7 — `--target all` closure

One `generate` produces `out/ddl`, `out/load` **and** `out/odt`; `manifest.json` names the three phases; the summary count equals `len(tree)`, asserted not pinned; `deploy --dry-run` after a plain `generate` reports `N > 0` ODT steps, **while** an explicit `--target ddl` tree keeps `No ODT artifact to deploy.` unchanged (`tests/test_acpgen_deploy_dryrun.py:398-409`); the 16 `--target all` call sites in 8 modules are reviewed, and these five are rewritten rather than renumbered: `tests/test_acpgen_generate_ddl.py` (`:777-790`, `:970-978`), `tests/test_acpgen_generate_load.py` (`:517-521`), `tests/test_acpgen_odt.py` (`:315`, `:588`), `tests/test_acpgen_deploy_dryrun.py` (`:309`, `:398-409`), `tests/test_acpgen_pit_bridge.py` (`:174`, tail assertions `:177-179`, `:182-190`, scoped per phase rather than over the whole list).

### 4.10 T8 — `DB-16` record

`docs/tasks/hub-key-uniqueness.md` records decision, measured premise, golden consequences and reopen condition, citing `ddl/10_hubs.sql:16` and `load/HUB_CUSTOMER.sql:38-41`; `tests/test_acpgen_hub_uniqueness.py` asserts the PK shape, the HK-only guard in the loader, the §10.3 hub rule located by heading, and the note's four fields; the note never asserts an enforced uniqueness the code lacks — `PK (HK)` appears only inside a rejected-option block.

### 4.11 T9 — documentation and release note

The §12 sentence replaced by the measured truth (`git ls-files tests/` → 98, `NT-PARTA-SUITE` kept); §13 rows for v1.10–v1.14; every page mentioning `acpgen gui` or `select --interactive` either says "not implemented in this build" or matches shipped behaviour; `CHANGELOG.md:11`'s citation repointed to the surviving path and the pane-title change filed under `Changed`; `docs/releases/v2.3.0.md` follows the v2.2.1 shape — every numeral with its command, interpreter and date, every `BLK-*`/`NT-*` code with owner and reopen condition, every accepted risk verbatim, `BLK-WEB-RENDER` with its owner; the design finding codes are not merged with the earlier `PD-1…PD-3` set; every repository-relative link resolves.

## 5. Decisions

### 5.1 Rulings the Project Lead has taken (recorded, not asked)

Precedence: architect → ITSO → product designer → most recent spec; data rules are the `dba_dwh_specialist`'s with the architect.

- **`DB-3` / `DB-19` are defects, not choices.** `spec:2057` already mandates the chained behaviour, and `spec:2230-2232` gives the tie-break that makes a `(HK, LOAD_DTS)` collapse legitimate. "Ratify latest-per-batch" is refused: it would delete a normative sentence to match a bug (`DBA-R7`).
- **`DB-16` is a model rule plus DDL enforcement, not a note.** The invariant is the hash key; `LOAD_DTS` records when it was first seen. Keep `PRIMARY KEY (HK, LOAD_DTS)` and add `UNIQUE (HK)`, or make the PK `(HK)`; either way the generated comment that claims the PK prevents duplicates is removed (`DBA-R6`, `T8`).
- **`--target all` folds `odt` in**: it is a defect against `spec:2070-2095` and `spec:2217`, not a preference (`DBA-R8a`).
- **`DB-2`/`DB-4` are re-registered by rule text**: attribute-less satellite → `DB-20`; PIT over a multi-active satellite → `DB-23`. Neither existed under the id the earlier revision used.
- **The renderer is reworked, not reverted** — unless the operator refuses the ITSO set (`OD-8`), in which case reverting the uncommitted renderer work is the only consistent outcome (`OD-3`).
- **Width is a console concern, and a new one.** No width rule for the transcript renderer exists in the request: the merged spec has no "80 column" sentence and the only 80-column constant is `acpgen/presentation.py:28`, i.e. code. The renderer therefore takes `fit(line, width)`, Part A gets no global rule, the GUI pane wraps as its own clause requires, and the console rule is **new normative text**, priced as `OD-16` (`ARCH-R10`, `PROD-R5`, `TEST-R6`).
- **The renderer takes `v1.14` and §16.12 keeps `v1.12`**, applied as a *duplicate identifier* fix with the reassignment recorded, not as "newest wins" (`SPEC-R6`).

### 5.2 What the operator must answer

| # | Decision | Options and measured cost | Recommended |
| --- | --- | --- | --- |
| **OD-15** | **Which request is current?** Two unapproved plans claim the same authority file with opposite content. | **A** — `spec/acpgen_and_monitor.spec` is the request; **withdraw** `docs/plans/acpgen2-plan.md` (its request exists only in the index and is unreachable from every ref; its inventory is already committed; its baseline does not reproduce; it re-creates a second spec nothing reads). **B** — the 292-line acpgen2 text is the request; this plan is withdrawn and `acpgen2-plan.md` is re-issued against today's tree. ~~**C** — both, sequenced~~ (withdrawn: `T1a` depends on `OD-15`, so it cannot be the sequencer for an `OD-15` answer). | **A.** Whichever branch merges second reverses the other at `orchestration/delivery.py:61`. |
| **OD-1** | **Which file is the release authority?** | **A** — move the reviewed 2625-line worktree content into `spec/acpgen.spec`, retire the merged path: 0 code lines, 0 test edits, 1 doc edit (`CHANGELOG.md:11`), and the 8 forward citations in the moved text stay true. **B** — repoint the 3 loaders (2 of them tests), amend §20 V4 ("the seam is frozen"), rewrite 2 user-visible strings, invalidate 44 changelog lines and 15 docstrings. | **A**, with `T1a` carrying the reviewed content and `T1b` ruling the format in place. |
| **OD-2** | **Numbering and component version.** | Renderer → `v1.14`, §16.12 keeps `v1.12`, `v1.13` deferred; §13 gains v1.10–v1.14; Part A component `1.11.0` → `1.12.0`, which touches **8** literals (`spec:58,63,839,1442,2357,2384,2386,2468`), not the one the earlier revision named. | **As stated**, or keep the component version and record the pending bump — your call, because 8 normative literals move together. |
| **OD-3** | **Renderer disposition.** | Delivered reworked (`T2`/`T3`) — the requirement is in the request and the work is not a regression in behaviour, only in guarantee. Or reverted and the requirement deferred, which is the consistent follow-through if `OD-8` is refused. | **Reworked.** |
| **OD-4** | **The stray worker process** (its quarantine is ruled, §5.1). | pid 667235 has run ~3 h against a run whose run-level row is gone but whose step rows remain. Ending it is an operator gesture only, after a fresh live scan proving the pid still runs that command: the console never signals a process it did not start. Ledgering it and continuing is equally acceptable; an auto-reaper is not. | **Your call. The plan assumes it keeps running.** |
| **OD-5** | **Withdraw the staged `spec/acpgen.spec` blob?** | Yes — but it is the **only** copy of the 292-line text, reachable from no ref, and removal is reversible only until the next prune. Preserve (commit to a named path, or copy out of git) and record, *then* `git restore --staged`. | **Preserve, then withdraw.** |
| **OD-8** | **The ITSO blocking set, in three questions.** | (1) Accept the set as a precondition of `T2`: single redaction invariant, no line forging, non-empty attribution, control bytes, clipped stderr, read-path redaction. (2) Require all of them before merge, or grant a dated exception for the two pre-existing ones only (CLI/`--raw`/MCP read-path redaction and the free-text limitation). (3) Accept that `spec:1205`'s "Redaction is unchanged" is false today and is corrected in `T1b`. | **(1) accept, (2) no exception for the first four, dated exception possible for the two pre-existing ones, (3) accept.** |
| **OD-9** | **Display, credentials and the dependency dimension.** | The agent allowlist is computed and never wired: every spawn passes `env=None`, so every child inherits the whole environment, `XAUTHORITY` included. Options: wire fail-closed now and treat `DISPLAY`/`WAYLAND_DISPLAY` as a per-run opt-in; or record a dated risk. Separately, the dependency dimension is **not** blocked on you: 6 of 9 packages were cleared in two minutes from a network-capable session; what remains is an OSV/NVD/KEV consultation for Pygments and pip plus a hash-pinned, complete lock. | **Wire the allowlist fail-closed; opt-in display; authorise the remaining advisory consultation; no dated risk for the allowlist.** |
| **OD-10** | **Roles.** | Register `spec_specialist` in the `AGENTS.md` table (it is tracked, mandated by `team_lead.md:21`, and absent from the table that dispatches subagents); assign an owner for Part C. "Accept the gap" is not available: the gate is mandatory and `spec/` changed. | **Register both.** |
| **OD-11** | **L7 control set.** | Approve V7–V15 as a set. The earlier plan's two "frozen-file edits" are **not needed** — `acpgen/cli.py` already accepts `gui`/`--port` and the static scan already adapts — so L7 is one new module plus one new test module, plus the skip-free replacement of the unlanded-handler test. | **Approve the reduced set.** |
| **OD-13** | **Language, branch and worktree.** | Part C is French against `AGENTS.md`'s English rule, and `T1a` would import it into the authority file. Options: translate Part C now, or exclude Part C from the move and record a dated per-file exception. Concurrent writers need disjoint worktrees on this branch with path-scoped commits. | **Exclude Part C from the move now, translate it under `T1b`, per-task worktrees, path-scoped commits.** |
| **OD-14** | **Part A §12 test suite (`NT-PARTA-SUITE`).** | Schedule it, or keep it a recorded gap with corrected wording (the spec's "no `tests/` tree is tracked" is false: 98 tracked files). | **Record, don't build**, and correct the sentence in `T1b`. |
| **OD-16** | **Adopt a console width rule the request does not contain?** | The renderer needs a line budget to be readable and testable, and the request has none: no "80 column" sentence exists in the merged spec; the only 80-column constant is `MAX_LINE = 80` in code (`acpgen/presentation.py:28`). Options: **A** — write a Part A console rule (80 columns for `transcript`, `--follow` and the MCP tool; the GUI pane keeps wrapping) as new normative text in `T1b`. **B** — no width rule; the renderer stays unbounded and the acceptance drops the width clause. | **A**, because an unbounded line is what produced the 1,420-column stderr render and the 20.9 % over-width corpus. |

**Already ruled, not asked:** `OD-6` (`DB-16`), `OD-7` (`DB-19`), `OD-12` (generator rulings) and the quarantine of the `v1.13` work are recorded in §5.1 and carried by `T4`/`T8`/`T0`. Say so explicitly if you want any of them reopened; silence accepts them.

## 6. Blocked items and what is not claimed

| Code | Item | Proposed |
| --- | --- | --- |
| `BLK-ORACLE-05` | DDL on an empty schema | owner becomes the **operator** in an approved schema; the `dba_dwh_specialist` reviews attached evidence. |
| `BLK-ORACLE-06` | Initial load and micro-batch | as above; depends on `BLK-ODT-07` once `DB-1` is fixed. |
| `BLK-ODT-07` | Real ODT object creation | keep; no real `deploy` before `DB-1` is fixed. |
| `BLK-WEB-RENDER` | Rendering, contrast, zoom, 200 % text, 320 px reflow, screen-reader traversal, browser-side rebinding | keep, one dated evidence row per surface, owner `product_designer`; the structural proxies in §4.7 are asserted in-process instead of deferred. |
| `BLK-TTY-INTERACTIVE` | `select --interactive` on a real terminal | `T6` closes the code path; the pty proof stays `NT-TTY-SELECT`. |
| `BLK-NLS-HASH` | hash-key stability under a non-default NLS | re-register in §15 alongside the other blocks. |
| `NT-PARTA-SUITE` | Part A §12 suite | recorded, not built (`OD-14`); the blanket sentence corrected in `T1b`. |

**Never claimed** in this plan or any note it produces: that the SQL goldens prove §15.6/§15.7; that generated link SQL executes today; that hub business keys are unique today; that a PIT may be modelled over any multi-active satellite; that Part A §12, §16.6 or §16.11 are satisfied; that the renderer is human-readable or approved; that redaction is unchanged today; that the parked follow work is authorised or reviewed; that the spec gate passed — it did not, and its six conditions are `T1b`; that any test count other than a measured one exists — not 925, not 948; that `.acp-orchestrator/`-derived figures in §1.6 are reproducible — they are not, by the plan's own rule; that the worktree is reproducible while two writers live.

## 7. How the Project Lead reconciled the consultations

- **Authority (`OD-1`/`OD-15`):** option A, on the architect's measurement, with the competing plan's withdrawal as a precondition — the two write one frozen seam in opposite directions.
- **Ordering (`T1a`/`T1b`):** split, so the reviewable baseline moves first and no unapproved format reaches the release authority before it is ruled.
- **Spec gate:** the `spec_specialist` verdict (FAIL, six conditions) is accepted in full and folded into `T1b`; the gate was run in this step because `spec/` changed twice.
- **Data rulings:** `DB-16`, `DB-19`, `DB-3`, `--target all` are ruled by the data owner and the architect and recorded, not asked; the "ratify the collapse" option is refused rather than offered.
- **Design:** the recorded "design impact: yes" was under-scoped — `T1`, `T4`, `T6` and `T9` also carry design surface, and the parked follow work is design-impact-**deferred**, not zero-impact. Both are corrected in §3.
- **Security:** the ITSO withholding stands; one item of the original eighteen (the stderr key) was refuted by measurement and struck, one was narrowed, and one new finding (line forging) was added.
- **Disagreements recorded rather than smoothed:** the primary thread proposed `v1.13` for the renderer and a single `T2` (the Lead ruled `v1.14` and split implementation from evidence); the Lead's "8 self-citations" was refuted as a count of the wrong path and restored by the architect as a count of forward citations; the product designer's global 80-column rule was narrowed to console lines on the architect's reading of the request.

## 8. Role register

| Role | Contribution | Material findings |
| --- | --- | --- |
| `team_lead` | Governance review of v2, then reconciliation of v3; precedence rulings; task set and waves | `TEAM-R1`…`TEAM-R18` |
| `spec_specialist` | **Gate run in this step (was the required-role gap). Verdict FAIL with six conditions**, all folded into `T1a`/`T1b` | `SPEC-R1`…`SPEC-R10` |
| `product_designer` | **Design impact: yes**, on `T1`, `T2`, `T4`, `T5`, `T6`, `T9`; byte-exact line floor, empty states, V12 enumeration, in-process accessibility proxies, ASCII wireframes | `PROD-R1`…`PROD-R13` |
| `analyst` | Requirement delta by execution across all three parts; both amendments are requirements of the request; increment proposal (reused from the `plan` step) | `AN-1`…`AN-15` |
| `architect` | Spec authority as an interface question (A = 0 code lines, 0 test edits, measured); the frozen seam; the competing plan's incompatibility; width as a console concern; L7 seam already wired | `ARCH-R1`…`ARCH-R12` |
| `dba_dwh_specialist` | Rule-by-rule DV conformance: `DB-1` (12 repr sites, arity check wrong), `DB-3` (two failure branches), `DB-19` (chain, not `RN=1`), `DB-20`, `DB-23`; `DB-16` ruling; 5 manifests not 2. **No data impact for Parts A/C and L7; Part B's SQL is not loadable today** | `DBA-R1`…`DBA-R11` |
| `itso` | **Approval withheld:** redaction invariant, line forging, empty attribution, control bytes, unbounded stderr, read-path redaction; env allowlist unwired; display policy; dependency dimension narrowed, not blocked on the operator | `ITSO-R1`…`ITSO-R11` |
| `developer` | File-level fix shapes for the renderer, `gui.py`, the port check and the data defects; single golden writer (reused from the `plan` step) | `DEV-1`…`DEV-14` |
| `tester` | Re-measured baseline with hashes; skip composition by name; the missing `T1`/`T8` blocks written; stored-not-captured fixture; four-producer equality; five `T7` modules named | `TEST-R1`…`TEST-R14` |
| `documentalist` | Note set and id convention; drift corrections; release-note shape and never-claim list; language rule (reused from the `plan` step) | `DOC-1`…`DOC-15` |

No role was unavailable. The `dba_dwh_specialist` declares no data impact for Parts A and C while failing the data gate on Part B — both statements are recorded, not merged.

## 9. Gaps and governance notes

- **The spec gate passed? No.** It ran and returned FAIL with six conditions; those conditions are `T1b`'s scope, and the gate is **re-run after `T1b`** with its verdict, files and hashes stored per phase before the approval/implement boundary (`agents/team_lead.md:21`). Approval of this plan therefore authorises fixing the request's own text before any claim of renderer conformance.
- **`spec_specialist` is absent from the `AGENTS.md` role table** (`OD-10`) although `team_lead.md:21` makes its pass mandatory — the gate is unenforceable by construction until the row exists, for every later phase as well as this one.
- **No role owns Part C** (`achat`), although it is delivered.
- **Nested delegation is unavailable** in this client; the Lead's assignments were dispatched from the primary thread. A client limitation, not a role gap.
- **Hygiene before any commit:** preserve-then-withdraw the index blob (`OD-5`), quarantine the parked hunks (`OD-4`), and path-scoped commits, because an unscoped `git commit` publishes the index and the unapproved work.
- **Counting discipline:** every number in a task note carries `measured` (command, interpreter, date, commit, spec hash, `git status --porcelain` state) or `claimed by <role>` or `blocked (<code>)`. No `BLK-*`/`NT-*` code is ever joined with "passed"; skip counts state their composition.

## 10. What approval would authorise, and what it would not

- **Authorised on approval:** `T0`…`T9` as scoped above, with the decisions as answered; read-only review continues; previews are shared as they land.
- **Not authorised:** default-branch integration, the `v2.3.0` branch or tag, any security exception not granted in `OD-8`/`OD-9`, any spec write outside `T1a`/`T1b`, the Part A §12 suite (`OD-14`), implementing the parked `v1.13` amendment (`OD-4`), any work under the `acpgen2` plan (`OD-15`), and any change to the frozen seam at `orchestration/delivery.py`.
- **Approval is requested on the plan, not on its decisions:** `OD-15` and `OD-1` gate the rest, because they decide which file every later step quotes.
