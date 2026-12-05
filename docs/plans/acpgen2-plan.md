# Proposed plan — spec/acpgen.spec (acpgen2, Agent-Centric Project Generator v2)

> **Withdrawn (OD-15).** This plan is withdrawn and is not an authority for any
> work. The request is `spec/acpgen_and_monitor.spec`, and the plan that governs
> it is [acpgen-and-monitor-plan.md](acpgen-and-monitor-plan.md). The acpgen2
> direction is out of scope there, no task of this document is authorised, and
> nothing here may be cited as an approved decision, an acceptance check or an
> evidence record. The file stays as history: its statements are not rewritten
> and not deleted. Any acpgen2 work reopens only through a new operator request,
> planned and approved before it starts.

| Key | Value |
| --- | --- |
| Status | **Draft, revision v1 — awaiting plan review and the operator's explicit approval.** No implementation has started. This document proposes scope, task graph, decisions and acceptance checks; it records no task as done and closes nothing. |
| Request | `spec/acpgen.spec` (operator request; the spec is the request and defines its scope). The file's current content is *Spec acpgen2 — Agent-Centric Project Generator (ACP Generator v2)*, Version `v1.0.0`, Date 2026-12-05, 292 lines, sha256 `789baa78b6bc4747` (first 16). |
| Worktree | `/mnt/c/DEV/AcpGenerator`, branch `task/acpgen-v2.3.0`, `HEAD` `8344cc4`. The worktree is **dirty on entry** (§1.4) with pre-existing work this planning step did not produce and did not modify. |
| Prepared by | Primary thread, dispatching the Project Lead's assignments. The Project Lead reports nested delegation unavailable in this environment (its tool groups are `file_system`, `self`, `process`, `vibe`, `connector_web_search`), so all consultations were spawned from the primary thread with the role ID, the worktree, the scope and the exact `agents/<id>.md` path. |
| Consultations | 3 waves: `team_lead` (coordination), then `analyst`, `architect`, `dba_dwh_specialist`, `itso` in parallel, then `developer`, `tester`, `documentalist`, `product_designer` in parallel, then `team_lead` reconciliation. Nine roles, all read-only, all contributed. No role unavailable, no role reported no impact. |
| Predecessor | `docs/plans/acpgen-rebuild-plan.md` (revision v4, approved for the *previous* `spec/acpgen.spec` text). Superseded as a plan by this document; kept as history, its approval does not extend here. |
| Spec gate at this boundary | The spec changed during this stage. Files reviewed: `spec/acpgen.spec` `789baa78b6bc4747`, `spec/bad__acpgen.spec` `328bd134a01b3d64`, `spec/monitoring.spec` `9a3711811abfde7d`, `spec/achat-web-cli.spec` `64d175dc17e02663`. Verdict: the acpgen2 text is complete and internally consistent, but its supersession is **unrecorded** — it is staged as a replacement of the release-authority file, the superseded 2489-line text sits in an unreferenced `spec/bad__acpgen.spec`, and the project version it declares (`v1.0.0`) conflicts with the release the console would cut (§1.3). Task T0/T1 resolve exactly that; this plan is drafted against the reviewed current content. |

## 1. Verified baseline

Facts re-checked read-only in this worktree while preparing this plan.

### 1.1 The suite, measured

Run: `cd tests && ../.venv/Scripts/python.exe -m unittest discover -s . -p "test_*.py" -t .`

```
Ran 925 tests in 40.299s
FAILED (failures=4, skipped=12)
```

The four failures are **not** code regressions. Each is the uncommitted spec rewrite's `Version` row:

- `test_acpgen_packaging.VersionAuthorityTests.test_component_version_rows_are_not_release_rows`
- `test_acpgen_packaging.VersionAuthorityTests.test_module_version_matches_the_first_spec_version_row`
- `test_acpgen_packaging.VersionAuthorityTests.test_spec_release_is_the_release_token`
- `test_orchestration_delivery.ResolutionSourceScanTests.test_spec_version_regex_is_frozen_and_matches_one_row`

All four assert `v2.3.0` and read `v1.0.0`. Restoring `spec/acpgen.spec` to its committed content makes them green with **zero** test edits (tester finding); a version bump instead forces a three-file lockstep (`spec` Version row, `acpgen/__init__.py`, the `RELEASE_TOKEN` constant at `tests/test_orchestration_delivery.py:34`).

### 1.2 What already exists — the spec is not greenfield

- `orchestration` v1.11.0 is the workflow console and agent control plane. It already owns `.acp-orchestrator/state.sqlite3` (`runs`, `steps`, `attempts`, `agents`, `tokens`, `sandboxes`; `PRAGMA foreign_keys = ON`; the circular `steps.current_attempt → attempts(id)` and `attempts(run_id, step) → steps`), the `Store` class (`orchestration/state.py`), the CLI (`orchestration/__main__.py`: `create`, `start`, `status`, `show`, `drop`, `approve`, `retry`, `stop`, `resume`, `transcript`, `deliver`, `mcp`, `agent-monitoring`, `sandbox`, `agents`, `issue-token`, `rotate-transcripts`), ACP backends for `vibe` and `codex`, `delivery.py`, `control.py`, `agents.py`, `monitor.py`, `monitoring_gui.py`, `mcp.py`, `views.py`, `transcripts.py`, `sandbox.py`.
- `AGENT_STEPS = ("plan", "plan-review", "approval", "implement", "review", "validate")` at `orchestration/backends.py:15`, with the step prompts at `:30-78` and the dependency map at `:212-218`.
- `acpgen` v2.3.0 is the RDV mapping generator (24 modules). It is unrelated to this delivery except as the release-authority neighbour.
- `tests/` holds 40 unittest modules, `tests/support/` helpers, a disk-derived collection gate (`MIN_TESTS = 55`) and AST static scans. There is **no** test for the orchestration store or its CLI today; the only orchestration test is `test_orchestration_delivery.py`.

### 1.3 The version conflict is real and load-bearing

`orchestration/delivery.py:55-68` (`spec_release`) reads the `Version` row of `spec/acpgen.spec` and returns `v<value>`; the console's `--release` uses it. The staged rewrite therefore makes the console derive `v1.0.0` for a project that is at `2.3.0` and publishes `docs/releases/` up to `v2.2.1`. This is a decision for the operator (§10.1), not an implementation detail.

### 1.4 Pre-existing worktree inventory (not produced by this step)

| State | Content | Assessment |
| --- | --- | --- |
| staged | `spec/acpgen.spec` replaced by the acpgen2 text; `spec/bad__acpgen.spec` added (the old 2489-line text) | The request itself, plus an unreferenced superseded copy that pollutes the spec gate's hash set and is reachable through `--spec` |
| untracked | `agents/spec_specialist.md` (4836 bytes) | The spec's new role profile, required by §2.1 |
| unstaged | 8 `agents/*.md` edits (agile role profiles, spec-gate section in `team_lead.md`) | Role-profile work belonging to this delivery |
| unstaged | `orchestration/state.py` +3 lines (`UPDATE steps SET current_attempt = NULL` before deleting attempts) | Exactly the FK-safe `drop` of spec §4 / increment L5.1 — written, untested |
| unstaged | `docs/tasks/achat-monitoring.md` hunks | Belongs to the separate achat monitoring task; **out of scope here** |

### 1.5 Constraints that shape every task

- `acpgen2` must import the standard library plus `orchestration` only, and never `acpgen` (which pulls `ruamel`/`oracledb`).
- Static scans cover `orchestration/` and `acpgen/` only (`tests/test_static_scans.py:19-20`). A new package is outside every root until it is added, so guardrail 7 (§6.7 of the spec) would be unproven for it.
- `pyproject.toml:26` is `include = ["acpgen*", "achat*"]`, and setuptools matches `acpgen2` against `acpgen*`, so the new package would be installed while `orchestration` is deliberately uninstalled.
- Windows working copy: `0600`/`0700` are POSIX-only guarantees, and a mode assertion must check that `chmod` was *requested*, never `stat()` (this checkout reports `0777`).
- Live store: run `d6d720fe7c4c` is mid-pipeline in `.acp-orchestrator/state.sqlite3`. Migration must be additive; tests must use their own temp store, never that file.

## 2. Scope

### In scope

1. The `spec_specialist` role profile and the spec publication that carries the acpgen2 text.
2. The two new stages (`spec`, `analysis`) as first-class steps with owners, prompts and dependency wiring.
3. The spec gate at every stage boundary: deterministic digest, append-only verdict history, invalidation of a stage that started before a spec change, and the operator-visible rendering.
4. The `acpgen2` front end (`start`, `status`, `show`, `drop`) as a thin adapter over the console, with its exit-code and presentation contract.
5. The FK-safe `drop` deletion order, extended to the new objects, with the regression test the spec demands.
6. Guardrail evidence: scan roots, `--spec` confinement, single terminating path, no direct stage invocation.
7. Documentation: four task notes, the reconciled operator documents, `CHANGELOG.md`, `docs/releases/v2.4.0.md`.

### Out of scope

- Any change to `acpgen`'s mapping behaviour, to `discovery.py`/`odt_api.py`/`deploy.py`, or to the ODT pipeline.
- The achat monitoring task and its hunks.
- The two-phase `drop` token (deferred, §6.8) and `attempts.outcome` (deferred, §6.6).
- Rewriting the console's existing six-step behaviour for `kind in {vibe, codex}`.
- Publishing anything: this step produces a plan, not a commit on `main`, not a release, not a push.

## 3. Task order and ownership

One branch (`task/acpgen2`), at most one writer per file, tasks below in dependency order. `T1 ∥ T2` after `T0`; `T3 → T4 → T5` are serialised because they edit the same console files.

| Task | Scope | Owner | Files | Depends | Deciding acceptance check |
| --- | --- | --- | --- | --- | --- |
| T0 | Verify, attribute and land the pre-existing inventory; publish the spec properly and restore the release authority | developer, `team_lead` review | `agents/*.md` (9), `agents/spec_specialist.md`, `spec/acpgen2.spec` (new), `spec/acpgen.spec` (restore), delete `spec/bad__acpgen.spec`, `orchestration/state.py` (3 lines), `docs/tasks/acpgen2-inventory.md` | — | `git status` clean except the achat hunks; the four baseline failures green with **no** test edit; every landed file attributed in the note |
| T1 | Spec publication: amend the spec to what this plan rules (five-role wave, exit codes, gate in `status`, `drop` refusal, `--spec` confinement), fix its header (document revision + `Release` row) | spec_specialist, `documentalist` review | `spec/acpgen2.spec` | T0 | The spec passes the §1 checklist of the analyst's story table; hashes recorded for the next boundary |
| T2 | State layer: append-only `spec_gates`, deterministic digest, gate row in the claim transaction, named-column conversion of the only positional insert (`orchestration/state.py:120`), extended `drop` order | developer | `orchestration/state.py`, `orchestration/specgate.py` (new), `tests/support/orchstore.py` (new), `tests/test_orchestration_state.py` (new), `tests/test_orchestration_specgate.py` (new) | T0 | `drop` of a run with two attempts, a set `current_attempt`, a gate row and a sandbox row succeeds and leaves no orphan row in any table, `PRAGMA foreign_key_check` empty; a gate verdict cannot be updated |
| T3 | Backend stages: `PIPELINE_STEPS`, five-role analysis wiring, step prompts, dependency map, legacy tolerance | developer | `orchestration/backends.py` | T2 | `PIPELINE_STEPS` frozen by test; dependency map covers `spec`/`analysis`; a v1.11.0 six-step run still builds every prompt |
| T4 | Loop and views: extract `runloop.py` behind a characterisation test, inject the gate, render the verdict through `status_lines`, exact invalidation message, bounded re-entry | developer, `product_designer` wording | `orchestration/runloop.py` (new), `orchestration/__main__.py`, `orchestration/views.py`, `tests/test_orchestration_runloop.py` (new) | T3 | Stdout byte-identical pre/post extraction; a spec change marks a passed stage `stale`, re-enters once, opens attempt N+1 with the exact message |
| T5 | Front end: `acpgen2` package, four commands, exit table, presentation contract, `--spec` confinement, packaging correction | developer | `acpgen2/*` (new), `pyproject.toml`, `tests/test_acpgen2_cli.py` (new), `tests/test_acpgen2_presentation.py` (new), `tests/test_suite_size.py` | T4 | The four commands, the flags and the exit table pass; `acpgen2` is absent from the built wheel; no CLI value reaches a step name |
| T6 | Guardrails: scan roots extended, `Acpgen2GuardrailTests`, `--spec` refusal that echoes nothing, ITSO review | tester + ITSO | `tests/test_static_scans.py`, `orchestration/mcp.py` (only if the mutating path is touched) | T5 | One `signal`/`os.kill` owner across the three roots; `acpgen2` third-party imports empty; ITSO approves the same commit SHA |
| T7 | Documentation and version: four notes, reconciled documents, `CHANGELOG`, release document | documentalist | `docs/tasks/acpgen2-{inventory,core,specgate,release}.md`, `docs/orchestration.md`, `docs/team-workflow.md`, `docs/monitoring.md`, `docs/README.md`, `README.md`, `CHANGELOG.md`, `docs/releases/v2.4.0.md` | T6 | Every enumerated stale anchor updated; version consistent across the spec row, the module and the pinned test |

## 4. Acceptance checks

Canonical command for every check (from `tests/`):

```
cd tests && ../.venv/Scripts/python.exe -m unittest discover -s . -p "test_*.py" -t .
```

Baseline to beat: **925 tests, 4 failures, 12 skipped**. Pass requires 0 failures, no baseline regression, skips ≤ 12, and the measured `Ran … failures … skipped …` line quoted in each note.

| Guarantee (spec clause) | Evidence | Test module / id |
| --- | --- | --- |
| Spec gate at every boundary (§3) | passed stage becomes `pending`, attempt N+1 opens, verdict and hashes stored and rendered | `test_orchestration_specgate.test_spec_change_invalidates_started_stage`, `test_gate_row_records_hashes_and_verdict`, `test_digest_is_deterministic_and_path_sorted` |
| Invalidation message and gesture | one exact line, exit 5 only on refusal, bounded re-entry | `test_invalidation_message_is_exact`, `test_reentry_is_capped` |
| Resumability (§4) | resume skips a passed stage; interrupt yields `uncertain` with the spec's note | `test_orchestration_runloop.test_resume_does_not_restart_a_passed_stage`, `test_interrupted_step_is_uncertain_with_exact_note` |
| FK-safe `drop` (§4, L5.1) | zero rows in `runs`, `steps`, `attempts`, `tokens`, `spec_gates`, `sandboxes.run_id`; `agents` kept with NULLs; `foreign_key_check` empty; refusal while running or uncertain | `test_orchestration_state.test_drop_leaves_no_orphans`, `test_drop_refuses_while_running`, `test_drop_refuses_an_uncertain_run`, `test_no_append_only_trigger_on_attempts` |
| Store migration is additive | a v1.11.0 fixture gains only `spec_gates`; `table_info` unchanged; `user_version` untouched; second open is a no-op | `test_store_init_is_idempotent_over_v1_11_fixture`, `test_the_legacy_store_gains_only_the_gate_table` |
| CLI surface (§5) | four commands, `--spec`, `--max-retries`, `--watch`; printed run id on line 1; `start RUN_ID` refused with a hint; exit table 0/1/2/4/5/130 | `test_acpgen2_cli.test_subcommand_set_matches_spec_section_5`, `test_run_id_is_printed_on_first_line`, `test_start_collision_hints_status`, `test_exit_codes_are_the_documented_table` |
| Guardrail 7 (§6.7) | `signal`/`os.kill` set-equality over `orchestration/`, `acpgen/`, `acpgen2/` equals `{orchestration/control.py}`; no `taskkill`/`TerminateProcess`; scan roots include `acpgen2` | `test_static_scans.Acpgen2GuardrailTests` |
| No stage skipping (§6.1) | no CLI value reaches a step name; the step derives from `store.current()` | `test_acpgen2_cli.test_no_cli_value_reaches_a_step_name` |
| Approval is explicit (§6.4) | `--max-retries` never auto-passes `approval` | `test_orchestration_runloop.test_approval_is_never_auto_passed` |
| `--spec` confinement (§6.6) | outside `spec/`, symlink escape, binary, over 1 MiB refused; refusal echoes no content, snippet, resolved path or hash | `test_acpgen2_cli.test_spec_path_is_confined_to_spec_dir` |
| Presentation contract | ASCII, no ANSI, ≤80 columns, identical bytes when piped and under `TERM=dumb`, stable columns, exact gate wording | `test_acpgen2_presentation.*` |
| Documentation | four notes with reproducible commands; every stale anchor updated; `CHANGELOG` `[Unreleased]` cites `spec/acpgen2.spec` | documentalist review at the synchronized commit |

Reporting: each criterion is Pass / Fail / Blocked / Not Tested / Partial, with method, evidence and gap, per `agents/tester.md`. A single Fail returns the task to the developer with reproduction steps.

## 5. Decisions taken while reconciling

| ID | Question | Ruling |
| --- | --- | --- |
| D1 | Release/version strategy | Restore `spec/acpgen.spec` to its committed `v2.3.0` (zero test edits); publish the deliverable as a **new** `spec/acpgen2.spec` with its own document revision and a `Release` row; the project bump to `v2.4.0` happens in T7 as one atomic commit with `acpgen/__init__.py` and the pinned test constant |
| D2 | Dirty inventory and `spec/bad__acpgen.spec` | T0 lands the 8 agent profiles, `spec_specialist.md`, the new spec file and the 3-line FK fix; restores `acpgen.spec`; **deletes** `bad__acpgen.spec`; leaves the achat hunks untouched |
| D3 | `drop` on an `uncertain` run | Refuse `running` and `uncertain`; require the operator to retype the run id (`--yes` for a non-tty), reusing the `--acknowledge-uncertain` precedent |
| D4 | Exit codes | `0` boundary reached, `1` failed or uncertain step, `2` usage, `4` unknown run or `start` collision, `5` gate refused, `130` interrupt. The analyst's `2 = completed-with-failure` is rejected: argparse owns 2 and no such state exists on this surface |
| D5 | `start RUN_ID` collision | Refuse, exit 4, and print `python -m acpgen2 status <run> --watch`; request-hash resume stays a `create` concern |
| D6 | Interrupted run is a dead end | `start --acknowledge-uncertain` passthrough, plus the exact `orchestration retry … --acknowledge-uncertain` command printed by `status`/`show` |
| D7 | `attempts.outcome` | Deferred; nothing in L1–L5.1 reads it, validation evidence already rides in the step result |
| D8 | Two-phase `drop` token | Deferred as an explicit ITSO exception with a condition: no `drop`/`start` on the MCP mutating path in `acpgen2`, typed-id confirmation mandatory |
| D9 | Packaging | `pyproject.toml` include becomes `["acpgen", "achat*"]` **and** `acpgen2` joins `UNINSTALLED_FIRST_PARTY`: the first gates the wheel, the second the test allowlist |
| D10 | `acpgen2` install status | Repo-run like the console (`python -m`, uninstalled), because it imports uninstalled `orchestration` |
| D11 | Gate storage and rendering | Append-only `spec_gates` with an explicit seventh `DELETE` in the documented `drop` order and in the orphan check; rendering only through `views.status_lines` — always-present aggregate line, continuation line for `stale`/`refused` only, 12-character verdict field, `stale` never conflated with `needs inspection` |
| D12 | `--max-retries` auto-approval | The new front end bounds retries only and never auto-approves; existing console behaviour untouched (`RunOptions(auto_approve=False)`) |
| D13 | Analysis wave cardinality | Five roles (analyst, architect, product_designer, dba_dwh_specialist, itso): `AGENTS.md` requires the analyst and the spec's own §2 omitted it |
| D14 | Note granularity | Four notes: `acpgen2-inventory`, `acpgen2-core`, `acpgen2-specgate`, `acpgen2-release` |
| D15 | `docs/team-workflow.md:14` cites a test that does not exist | Tester adds `test_shared_roles_have_no_provider_specific_copies` in T6 and the citation points at it |
| D16 | Extract or duplicate the run loop | Extract into `orchestration/runloop.py` with a characterisation test written **before** the move |

## 6. Deviations from the spec text, for ratification

Each is a deliberate departure from `spec/acpgen.spec` as written; T1 amends the spec accordingly.

1. **Exit codes** (§5 is silent): fixed at `0/1/2/4/5/130`, otherwise `status` is untestable.
2. **`--max-retries`** (§5 vs §6.4): the new front end retries only and never auto-approves `plan-review`/`approval`. `docs/monitoring.md:18` documents the opposite for the console and must be reconciled rather than duplicated.
3. **Five-role analysis wave** (§3, §6.3 say "four"): `analyst` joins, as `AGENTS.md` requires.
4. **The gate is visible in `status`** (§4 says `show`): one aggregate line plus `stale`/`refused` detail, through the shared renderer.
5. **`drop` refuses `uncertain` too** (§4.1 refuses only `running`), and needs a typed run id.
6. **Gate verdicts live in a new table** with an explicit seventh delete statement (§4 lists five deletes and cannot satisfy its own "no orphan rows in any table" while `sandboxes.run_id` dangles).
7. **`--spec PATH` is narrowed** to `spec/`, 1 MiB, silent refusal — the spec treats it as an unrestricted path.
8. **The deliverable is `spec/acpgen2.spec`**, not a replacement of the release-authority file, because `delivery.spec_release()` reads the latter.
9. **The two-phase `drop` token is deferred** (§6 leaves destructive gestures to the operator).

## 7. Increments and previews

| Increment | Observable outcome | Preview artifact | Test steps | Expected result |
| --- | --- | --- | --- | --- |
| P1 (after T0+T1) | The spec is published and the release authority is stable | commit on `task/acpgen2` | `git status`; the four packaging tests | Worktree clean except the achat hunks; 925 tests, 0 failures |
| P2 (after T2) | The store carries gate verdicts and `drop` is FK-safe | `tests/test_orchestration_state.py` | run the two new modules | Drop leaves no orphan; verdict immutable |
| P3 (after T4) | The pipeline runs `spec → analysis` and a spec change invalidates a stage | `build/previews/acpgen2-l3.txt` | `python -m acpgen2 start "…"` then touch a spec, then `status` | `spec gate: N file(s) changed …; stage invalid`, attempt N+1 |
| P4 (after T5+T6) | The operator surface is usable and guardrailed | `build/previews/acpgen2-l1.txt`, `acpgen2-l2.txt` | the four commands, `--watch`, Ctrl-C | Exit table honours the contract; one signal owner |

Local preview artifacts stay under `build/previews/` (git-ignored working output) and are referenced from the task notes.

## 8. Specialist contributions

| Role | Contribution | Status |
| --- | --- | --- |
| `team_lead` | Task split T0–T7, precedence order (architect → ITSO → product designer → most-recent-spec), design-impact determination, 16 arbitrated decisions, ratification list | Contributed (waves 1 and 3) |
| `analyst` | §5 is a projection of the existing CLI; `start`/`resume` collision; exit-code ladder; gate gesture wording; analyst missing from §2; no orchestration CLI test exists | Contributed |
| `architect` | `PIPELINE_STEPS`, `runloop.py` extraction, `specgate.py`, positional-insert blocker, `UNINSTALLED_FIRST_PARTY`, import direction, legacy compatibility | Contributed |
| `dba_dwh_specialist` | Append-only `spec_gates` DDL and trigger, gate row inside the claim transaction, nine-statement `drop` order, derived attempt ordinal, additive migration on the live store, test module plan | Contributed |
| `itso` | Guardrail 7 verified with file:line evidence, scan-root gap, `--spec` threat model and no-echo rule, two-phase `drop` recommendation, dependency-closure constraint, POSIX-only permission claim. Verdict conditional on D8's condition | Contributed |
| `developer` | Feasibility of both risky moves, the strings that must stay byte-identical, the `pyproject.toml:26` packaging trap, the single positional insert, two proposed deferrals | Contributed |
| `tester` | Per-task test ids and assertions, new test modules and fixture design, exit-code correction, version-restore argument (zero test edits), pass criteria against the 925/4 baseline | Contributed |
| `documentalist` | Four-note plan, stale-document anchors, version-documentation ruling, role/gate recording, the non-existent test citation, `bad__acpgen.spec` hygiene | Contributed |
| `product_designer` | Design impact **confirmed** (CLI surface and a displayed verdict): gate line layout and wording, `--watch` contract, `show` wrapping and ASCII sanitisation of the spec's own box drawing, uncertain-versus-stale wording, exit-code disagreement, the interrupted-run dead end | Contributed |

No role was unavailable; no role reported no impact.

## 9. Residual risks and gaps

- **Gate re-entry is unbounded in the spec**: a spec-specialist that rewrites the spec on every pass loops. T4 caps re-entry at once per boundary, then escalates. Unproven until tested.
- **Run-loop byte-identity is asserted, not demonstrated**: it is a precondition of T4, not a task, and the characterisation test must land first.
- **`agents/*.md` carry CRLF** that git normalises on commit, so T0 may produce a whole-file diff; the diff must be reviewed as content, not as attribution.
- **`acpgen2` is not installed**: `python -m acpgen2` only works from the repository root, and the release note must say so.
- **ITSO's verdict stays conditional** on the D8 condition being implemented in T6.
- **No required-role gap remains.** `spec_specialist` is the only role that cannot act before T0 lands its profile, and `analyst` has no pipeline stage by design (planning and specification review only) — that asymmetry is now recorded in the spec by T1.

## 10. What the operator must decide or authorize

1. **Release and spec publication**: publish as the new `spec/acpgen2.spec`, restore `spec/acpgen.spec` to `v2.3.0`, and cut the project release `v2.4.0` at T7. (Recommended.)
2. **Delete `spec/bad__acpgen.spec`**: it is a verbatim copy of the superseded text, referenced by no document, and it would enter the spec gate's hash set and the `--spec` confinement. (Recommended: delete.)
3. **Five-role analysis wave**: amend the spec's "four" to five, including the analyst. (Recommended.)
4. **Exit-code table** `0/1/2/4/5/130`. (Recommended.)
5. **`--max-retries` retry-only in `acpgen2`**, against the console's current auto-approval. (Recommended.)
6. **`drop` refuses `uncertain` and needs a typed run id.** (Recommended.)
7. **Deferrals**: the two-phase `drop` token (recorded as an ITSO exception with its condition) and `attempts.outcome`. (Recommended, token scheduled next.)

## 11. Evidence recorded for this step

- Baseline suite run, quoted in §1.1, executed in this worktree on 2026-12-05.
- Spec hashes and the spec-gate verdict, in the header table.
- Worktree inventory, in §1.4, read with `git status` and `git diff --stat` without modifying anything.
- Nine read-only consultations, summarised in §8. Every one of them was told to read `AGENTS.md` and its own `agents/<id>.md` in this worktree, and to make no change.

No file was modified by the consultations. This document is the only artifact this step adds.
