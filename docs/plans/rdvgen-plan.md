# Proposed plan — spec/rdvgen.spec (merged Part A v1.9 + Part B v2.1)

Status: REVISED after operator answers to the open questions (see section 5);
ready for operator approval. No implementation authorized yet.
Branch: `task/rdv1`. Prepared by the primary thread dispatching the Project Lead's
assignments (nested delegation unavailable); each specialist ran as a generic
subagent with its role ID, scoped assignment, and profile path `agents/<id>.md` in
this worktree, in two successive waves (wave 1: analyst, architect,
dba_dwh_specialist, itso — scope-establishing; wave 2: developer, tester,
documentalist, product_designer — focused on wave-1 findings). All eight
consultations completed read-only; no role unavailable.

## 1. Scope

- **Part A (small, first):** the three normative v1.9 GUI amendments to
  `orchestration/monitoring_gui.py` — (1) no horizontal overflow in the live-tail
  and Transcript pretty panes (`wrap="word"`, no `xscrollcommand`, vertical
  scrollbar only, Part A §16.8/§16.9.2); (2) Transcript pretty pane auto-scroll with
  the same `following` semantics as the live tail (`yview_moveto(1.0)` at bottom,
  `paused — scrolled up` indicator otherwise, §16.9.2); (3) Kill button required in
  the action strip (Interrupt, Kill, Prune, §16.9.3). Plus v1.9-specific tests in
  `tests/test_agent_control_plane_l5.py` and docs/CHANGELOG.
- **Part B (main build):** the `rdvgen` CDC_view → Raw Data Vault 2.1 mapping
  generator, increments L1–L6 per Part B §16: L1 CLI skeleton + `discover` +
  `select`; L2 `rdv_model.yaml` + `suggest` + `validate`; L3 `generate ddl/load`;
  L4 multi-active/effectivity/record-tracking; L5 `generate odt` + `deploy`; L6
  PIT/Bridge + `diff`. Offline pytest with metadata fixtures; DB/ODT-backed checks
  only via approved application entry points in an approved test environment.
- **Explicitly out of scope for this plan:** Part B §19 "GenDatavault GUI"
  (one-line request contradicting Part B §2 out-of-scope; recommend deferral to its
  own spec) and Part B §18 interactive password prompt (contradicts §13 fail-closed;
  recommend §13 wins — see decisions).

## 2. Task order and ownership

| # | Task | Owner | Depends on | Acceptance checks |
|---|------|-------|------------|-------------------|
| T1 | Part A v1.9 GUI amendments + tests + docs | developer | none | §16.6 suite green + new v1.9 widget/auto-scroll/Kill tests; static scans pass |
| T2 | Part B L1 (`discover`, `select`, CLI skeleton) | developer | T1 independent | fixture snapshot completeness; select 3 modes; idempotent re-run |
| T3 | Part B L2 (model, `suggest`, `validate`) | developer | T2 | ruamel round-trip preserves comments; no `origin: user` mutation; §15.5 error classes |
| T4 | Part B L3 (`generate ddl` + `load`) | developer | T3 | golden snapshots: deterministic, hash header, credential-free `out/` |
| T5 | Part B L4 (MA/effectivity/RTS) | developer | T4 | snapshot tests + idempotency rules D3/D4 |
| T6 | Part B L5 (`generate odt` + `deploy`, gated on ODT API spike) | developer | T4, T5 | `deploy --dry-run` credential-free; ODT objects per §12 |
| T7 | Part B L6 (PIT/Bridge, `diff`) | developer | T3 | diff drift reporting; PIT/Bridge DDL into BV schema |
| T8 | Task notes `docs/tasks/*.md`, user docs, CHANGELOG, release doc | documentalist | each T | per documentalist acceptance list |
| T9 | Independent verification of each synchronized commit | tester + itso | each T | offline suites green; security scans; integration evidence where approved |

Each task on its own branch from `origin/master`, merged per AGENTS.md (tester +
ITSO approve the same commit, `--no-ff` into master).

## 3. Material decisions (reconciled from specialist findings)

- **D-A (RESOLVED by operator):** Part B §18 vs §13: §13 fail-closed
  `password_env` governs; the §18 interactive prompt is allowed only on an
  explicit interactive TTY flag, never in console-driven runs.
- **D-B** Part B §19 GUI: deferred, out of scope for v2.1 (analyst, architect,
  developer, product_designer concur; contradicts Part B §2).
- **D-C** Part B dependency set: `pyproject.toml` already has `InquirerPy`; add
  `rich`/`pydantic`/`jinja2` or amend spec §4 (developer finding, blocks L2).
- **D-D** DWH decisions to pin (Part B §17): NLS-pinned `TO_CHAR` formats in all
  generated SQL (DBA R1); ghost-record scope; deterministic tie-break
  `CDC_TS, CDC_SCN`; RTS/effectivity idempotency under watermark overlap; watermark
  committed only after full batch; hub/link loads are INSERT-missing, no MERGE;
  `--profile` sampling cap; DDL is create-only (schema evolution a documented
  limitation).
- **D-E** Part A guardrails unchanged by v1.9: `control.py` sole `signal`/`os.kill`
  seam, static scans extended to touched modules; pid-reuse guard never weakened;
  token invariants of §9.4; redaction at rest + at read.
- **D-F** v1.9 indicator copy: use the exact live-tail string
  `paused — scrolled up (scroll to bottom to resume)` in both panes (analyst Q4);
  keyboard paths for Kill/Prune to be pinned or mouse-only documented
  (product_designer Q2).
- **D-G (spec hygiene, RESOLVED by operator: leave as is):** the non-normative
  "json.dumps(..., indent=2)" phrase in the Part A v1.9 header and the
  v1.8/v1.9 top-table label mismatch are left as is per operator decision; the
  phrase is not one of the three normative v1.9 rules and must never reach
  widget rules, tests, or docs.
- **D-H (new):** Part B dependency set resolved concretely — pinned versions of
  `rich`/`pydantic`/`jinja2` in `pyproject.toml` plus a recorded advisory check
  (pip-audit or equivalent) before L2; jinja2-generated SQL interpolates only
  allowlist-validated identifiers (`[A-Za-z][A-Za-z0-9_$#]*` or properly quoted)
  with injection-fixture negative tests (developer B3, itso, tester).
- **D-I (new):** Part B §11 "parameterized MERGE/INSERT" wording corrected to
  INSERT-missing (no MERGE) to match §10.3/D-D; ESAT `END_DTS` semantics
  clarified (NULL = open interval); SQL↔ODT parity check over the §10 rules as an
  acceptance check for T6 (both artifacts generated from one rule table).
- **D-J (new):** every increment ships one runnable preview artifact under
  `build/previews/` with commands, expected result, and known limits; Part B
  previews are exercised hands-on (help text, exit codes, empty/error/success
  states, interrupted-and-resumed `suggest`) per AGENTS.md and product_designer.
- **D-K (new):** an rdvgen CLI presentation contract mirroring Part A §6.4
  (plain ASCII, truncation markers, empty/error states, no color-only meaning,
  exit-code discipline) so the interactive `select`/`suggest` flows meet
  terminal-UX expectations (product_designer).

## 4. Specialist contributions (all read-only, all completed)

| Role | Contribution | Verdict |
|------|--------------|---------|
| analyst | Scope coherent; flagged §18/§13 contradiction (blocking) and §19 scope creep; acceptance checks per §15 | approve-with-decisions |
| architect | Control-plane seams sound; v1.9 view-side only; pinned static scans, guardrail order, tail offset contract; ODT API spike gate for L5 | approve-with-changes |
| dba_dwh_specialist | 8 decisions D-D (NLS hashing, tie-break, RTS idempotency, watermark commit, INSERT-missing, sampling cap); risks R1–R5 | approve-with-changes |
| itso | No blocking finding; pin control.py sole kill seam, token invariants, redaction, sandbox env allowlist; §13 over §18 | approve-with-changes |
| developer | Part A localized to monitoring_gui.py + tests; Part B L1–L6 order risk-minimal; dependency gap blocks L2 | approve-with-changes |
| tester | Add v1.9 test cases (wrap/auto-scroll/Kill); split Part B §15 offline vs integration; §15.7 blocked without approved environment | approve-with-changes |
| documentalist | Schedule task notes, CHANGELOG (qualified refs), Part A §16.7 doc set, Part B user docs (currently absent — blocking gap to schedule); version labels single-sourced | approve-with-changes |
| product_designer | Design impact confirmed (GUI + CLI flows); pin v1.9 widget rules verbatim, indicator strings, action strip; §19 GUI undefined = largest design risk; hands-on local validation expected | approve-with-changes |

Wave 2 (focused on wave-1 findings) — all approve-with-changes:

| Role | Key additions |
|------|---------------|
| developer | D-C concrete (pinned versions + advisory check before T3); SQL identifier-validation rule (B3); §11 MERGE wording fix; preview itemization; B4 test environment |
| tester | Offline/integration split of Part B §15 (§15.1–5 + 15.8-dry-run offline; §15.6–7 integration-only); per-commit-SHA evidence; A1–A9 check list; B1–B3 blockers |
| documentalist | Spec-level corrections required (not just plan): §18 struck/rewritten, §19 marked deferred, header labels fixed; named doc files (`docs/rdvgen.md`, README, release doc); blocked-verification wording in release doc |
| product_designer | Kill/Prune keyboard paths pinned or mouse-only documented; rdvgen CLI presentation contract (D-K); hands-on preview verification (D-J) |

No role was unavailable; no role reported no-impact (product_designer was required:
GUI/CLI presentation affected).

## 5. Operator decisions (all resolved) and remaining status

1. **D-A — RESOLVED:** §13 fail-closed `password_env` governs; §18 interactive
   prompt allowed only on an explicit interactive TTY flag.
2. **Part B §19 GUI — RESOLVED:** deferred, out of scope for v2.1 (D-B).
3. **Dependency set — RESOLVED:** pinned versions + advisory check before L2
   (D-C/D-H).
4. **Spec hygiene (D-G) — RESOLVED:** leave as is; non-normative phrase never
   reaches widget rules, tests, or docs.
5. **Part B §15.6–15.8 — RESOLVED as Blocked:** no approved test environment
   for this release; those DB/ODT-backed acceptance criteria are marked
   Blocked for v2.1.0 and must be recorded as a known limitation in
   `docs/releases/v2.1.0.md`.
6. **Release version — RESOLVED:** `docs/releases/v2.1.0.md`.

No required-role gap remains: all eight roles (analyst, architect,
dba_dwh_specialist, itso, developer, tester, documentalist, product_designer)
completed their read-only consultations; product_designer impact confirmed
(GUI + CLI presentation in scope). No material decision is unresolved; the
plan is ready for operator approval.
