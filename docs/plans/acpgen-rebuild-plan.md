# Proposed plan — spec/acpgen.spec (Part A v1.11 + Part B v2.3)

| Key | Value |
| --- | --- |
| Status | **Revision v4 — approved by the operator on 2026-12-05 through the orchestration console.** v4 is the reviewed revision v3 plus the one amendment of §11 (AM-1…AM-21); the approval covers the §3 task graph **so amended**, and it confirms PD-1 and PD-2 exactly as §7 records them without overruling either. This document reports no task as complete: the amendment ratifies a file set and a fix, it does not close a task, and every Blocked and Not-Tested row of §4 stays open. |
| Revision | v4 amends revision v3 with AM-1…AM-21 (§11): the retroactive ratification of the L6 commit's real file set, the B-1 fix granted for this branch against L5 and L6, three register rows reworded so the §4 audit returns nothing, and the approval state. v3 reconciled the operator's answers OD-1…OD-13 into v2 (`d3b51f7`); v2 had reconciled the first review; v3 added the two-wave review of the answers themselves. **v3 remains the reviewed text this amendment modifies.** |
| Request | `spec/acpgen.spec` (operator request; the spec is the request and defines its scope) |
| Worktree | `/mnt/c/DEV/AcpGenerator`, branch `main`, `HEAD` `c330ea0` — worktree dirty: 10 tracked `orchestration/__pycache__/*.pyc` modified, 14 untracked `cpython-311` variants, `spec/achat-web-cli.spec` modified (OD-12 a authorizes both cleanups, placed in L0) |
| Prepared by | Primary thread dispatching the Project Lead's assignments. The Project Lead reports nested delegation unavailable in this environment, so every consultation was dispatched from this thread as a generic subagent with role ID, worktree, scope and `agents/<id>.md`. |
| Consultations | Planning: 2 waves × 4 roles. First review: 2 waves × 6 roles. This review of the operator's answers: wave 1 `team_lead`, `tester`, `itso`, `developer`; wave 2 `architect`, `product_designer`, `documentalist`, `analyst`; then Project Lead reconciliation. All read-only, all `approve-with-changes`. **No role unavailable; no role reported no impact for Part B.** |
| Predecessor | `docs/plans/acpgen-plan.md` (previous cycle, Part A v1.9 + Part B v2.1; superseded, kept as history) |

## 1. Verified baseline

Facts re-checked read-only in this worktree during this review:

- **Part A (orchestration console) is code-complete at `1.11.0`.** `orchestration/__init__.py:3` carries `__version__ = "1.11.0"`; all 16 modules byte-compile and import on CPython 3.14.7; `python -B -m orchestration --version` prints `python.exe -m orchestration 1.11.0`, exit 0, and writes no state.
- **Part A is untested, and stays untested by decision.** No `tests/` tree exists and none is tracked; `git log --all -- tests` is empty. The operator chose OD-7 b, so task A1 (author the suite) is **cancelled**: Part A ships code-complete and unverified, and §4 bounds exactly what may be claimed.
- **Part B (`acpgen`) is 0 % implemented.** No `acpgen/` package, no `metadata/`, no `out/`. `pyproject.toml` declares `name = "acpgen"`, `version = "0.1.0"`, `packages.find include = ["acpgen*"]` and the console script `acpgen = "acpgen.cli:app"` — a script that cannot import, while `orchestration/backends.py:175` resolves the same name through `shutil.which`, so a failure surfaces as the misleading line `acpgen exited with code 1. Check for partial effects.` (`backends.py:180`).
- **The documentation asserts a delivered application.** `CHANGELOG.md`, `docs/tasks/acp1.md`, `acpgen-v2.2.md`, `acpgen-v2.2.1.md`, `docs/releases/v2.2.0.md`, `v2.2.1.md`, `README.md` and `docs/plans/acpgen-plan.md` describe built modules, security tests and "226 passed, 2 skipped". None of it is reproducible: those files, branches and commits are absent from this history.
- **Environment:** `.venv` is CPython 3.14.7 with `pip` only; the repository root is a second pip-only venv (recorded, not fixed). `requires-python` is `>=3.11`; only 3.14.7 is executable here. During this review the developer confirmed that `ruamel.yaml 0.19.1` (pure-Python on 3.14) and `pytest 9.2.0` resolve for the minimal set of OD-4 b.
- **Version identity:** `spec/acpgen.spec` has three `| Version |` rows — line 5 `v2.2.1`, line 55 (Part A, corrupted prose in the cell), line 1489 (Part B, bare `2.2.1`) — and a stale empty `## 20` heading at the end. `orchestration/delivery.py:28` `SPEC_VERSION_RE = ^\|\s*Version\s*\|\s*v(\d+\.\d+\.\d+)\s*\|` matches only line 5; any annotation added to that cell makes `spec_release()` return `None` silently and `deliver` refuse.
- **Spec/doc defects:** 11 stale references to the merged-away `spec/agent-control-plane.spec` and `spec/acp1.spec` in 8 files under `docs/` (7 markdown links in 4 files, 4 code-span mentions); `README.md` has none of these links but line 40 names an `acpgen-0.1.0` wheel and line 194 falsely states "At the L1 stage only `discover` and `select` are implemented"; `docs/releases/v2.2.1.md:45` misquotes §15.7 as "compliant ACP" instead of "compliant RDV"; `docs/monitoring.md` omits `agents kill`, the five `sandbox` commands, `--version` and `gui`.
- **Hygiene:** 10 tracked `.pyc` modified, 14 untracked; `.gitignore` covers `*.log` but not `/conn.yaml`, `/metadata/`, `/out/`, `/build/`, `__pycache__/`, `*.pyc`, `.pytest_cache/`, `*.egg-info/`; `spec/achat-web-cli.spec` carries four unowned injected lines (French prose and an address, no credential).
- **Branch mismatch:** `AGENTS.md`, `docs/git-acp-practices.md`, Part A §11.1 and `orchestration/delivery.py` all integrate into `master`; this repository's default branch is `main`, no `master` ref exists, and neither `refs/remotes/origin/HEAD` nor `init.defaultBranch` is set locally.
- **Console seam:** `orchestration/backends.py:16` `ACP_COMMANDS = {discover, select, suggest, validate, generate, diff, deploy}` excludes `gui`, so the console cannot launch the GUI (OD-2 b makes that a documented manual step).

**Conclusion.** The request reduces to: build Part B L1–L6 plus the loopback GUI as runnable offline increments, correct the packaging and the `deliver` defect, reconcile the specification and the documentation with reality, and record Part A and §15.6–§15.8 as unproven rather than fixing them.

## 2. Scope

### In scope

- **Part B (`acpgen`)** per Part B §5–§12: CLI (`discover`, `select`, `suggest`, `validate`, `generate`, `diff`, `deploy`), metadata snapshot, `acp_model.yaml`, suggestion algorithm, SQL and ODT generation, deployment, DV 2.1 load rules.
- **`acpgen gui` and `/about`** (OD-2 b), as the last increment, stdlib only.
- **Verification for Part B authored from zero**, offline with synthetic fixtures; plus **one** Part A module, `tests/test_orchestration_delivery.py`, exercised by A2 because A2 changes Part A code. `tests/support/**` and the structural scans live in L0.
- **Specification and documentation reconciliation**, plus the task and release notes for this work.
- **Packaging corrections**: dynamic version, entry point, anchored `.gitignore`, `__pycache__` untracking, `requirements.lock`, pytest configuration.
- **The CLI presentation contract** (new Part B §5.2) and its acceptance checks.

### Out of scope

- Any Part A behaviour change beyond the `deliver` branch-resolution defect (A2). Part A's missing test suite is **cancelled by OD-7 b**, not deferred: Part A §12, §16.6, §16.11 and §16.12 obligations stay unmet and are recorded `NT-PARTA-*`.
- Part B §19 GenDatavault GUI (deferred in the spec; distinct from the §20 loopback GUI).
- Any Oracle connection, credential handling, or DDL/DML against a source schema by an agent (AGENTS.md "Verification"). Database-backed evidence exists only through the application's own entry points in an approved test environment, and is currently **Blocked**.
- Business Vault beyond PIT/Bridge, information marts, non-Oracle sources (Part B §2).
- Deleting the second venv at the repository root.
- A scripted interactive CLI option (plan decision PD-1).

## 3. Task order and ownership

Every task runs on its own `task/<id>` branch cut from the integration branch and owns an explicit, enumerated file set — no globs. Each task writes its own `docs/tasks/<id>.md`. Each synchronized commit needs **tester and ITSO approval of the same clean SHA, in independent sessions**. **Author ≠ verifier:** no role verifies a file it authored.

| # | Task | Owner | Depends on | Files owned | Done when |
| --- | --- | --- | --- | --- | --- |
| **S1** | Specification text | documentalist (content from analyst, architect, dba, ITSO, product_designer) | — | `spec/acpgen.spec` | The S1-01…S1-19 decision→edit matrix of §7 is applied **in place** (no "superseded" striping inside the spec; one numbered "v2.3.0 amendments (S1)" paragraph records them); line 5 cell is the bare `v2.3.0`; line 55 `Component version` `1.11.0 (Part A; independent)`; line 1489 `Component version` `2.3.0 (Part B; derived, §20 V1)`; §20 carries V1–V6 plus the V7+ GUI controls; §15 gains item 9 (`gui`/`/about`) and annotations for items 6/7/8a/8b; §16 gains the "L7 — gui, last increment" row and loses typer/rich/pydantic/jinja2 wording; §2, §19, §5, §14, §5.2, §12, §13, Part A §11.1 and §5.1 cross-references amended; the trailing empty `## 20` deleted; `spec_release() == "v2.3.0"` and exactly one row matches `SPEC_VERSION_RE` |
| **M0** | Documentation truth-up | documentalist | — (parallel; blocks nothing) | existing `docs/**`, `README.md`, `CHANGELOG.md`, `AGENTS.md`, `docs/tasks/M0.md` | The enumerated stale-reference list of §1 is repaired with a provenance line; the banner template marks unevidenced notes without rewriting them; `README.md:40` wheel version and `README.md:194` false statement corrected; `docs/monitoring.md` gains `agents kill`, the five sandbox commands, `--version` and `gui`; `AGENTS.md` no longer mandates `master`; the plan's audit commands are quoted in the note |
| **L0** | Packaging gate **and test harness** (a gate, not an increment — its user-visible evidence is P1) | developer | S1 (ordering only; disjoint files) | `pyproject.toml`, `.gitignore`, `.gitattributes`, `requirements.lock`, `acpgen/{__init__,__main__,cli,errors,workspace,config,presentation,log}.py`, `tests/support/{__init__,staticscan,collection}.py`, `tests/test_suite_size.py`, `tests/test_static_scans.py`, `tests/test_runner_parity.py`, `tests/test_acpgen_packaging.py`, index removal of tracked `.pyc`, revert of `spec/achat-web-cli.spec`, `docs/tasks/L0.md` | `.venv/Scripts/python.exe -m pip install -e ".[test]"` succeeds; `pip -VV`, `sys.executable`, `platform.platform()`, the frozen `pip freeze` and the install report are recorded; `acpgen --version` and `python -m acpgen --version` print `acpgen 2.3.0`, exit 0; `run_acp` resolves the entry point; **all eight §5 commands are registered from one table with lazy `DISPATCH`** (unlanded handlers exit 1 with `Error: <cmd> is not implemented in this build`), so the parser is frozen while G1 only adds `acpgen/gui.py`; `formatter_class` is passed to every `add_parser`; `python -B -m unittest discover -s tests -p 'test_*.py'` and `python -B -m pytest -q -p no:cacheprovider` collect the same module and item set; collection integrity (disk-set equality, ≥1 **executed** item per module, one `MIN_TESTS` floor fixed at L0's count and never raised) green; the AST scans green, including `orchestration/`; `git status --porcelain` empty, `git ls-files '*.pyc'` empty |
| **A2** | `deliver` default-branch resolution | developer | L0 | `orchestration/delivery.py`, `tests/test_orchestration_delivery.py`, `docs/tasks/A2.md` | Branch resolved as explicit argument > `git ls-remote --symref origin HEAD` > `symbolic-ref refs/remotes/origin/HEAD` > coded `DeliveryError`; no branch-name literal and no silent default; fixtures on **both** `main` and `master` prove merge and verification; `SPEC_VERSION_RE` unchanged and pinned by a test; the whole suite green |
| **B-L1a** | Metadata snapshot schema, fixture loader, `select`, `acp_model.yaml` round-trip, structural model — **offline only** | developer | L0 | `acpgen/{snapshot,discovery,yaml_io,model,selection}.py` (fixture path), `tests/fixtures/metadata/**`, `tests/fixtures/models/**`, `tests/test_acpgen_{snapshot,selection,discover_fixture,yaml_io}.py`, `docs/tasks/B-L1a.md` | §15.1 and §15.2 pass offline; re-running `discover` on one fixture is byte-identical; comments and ordering survive a `select` write; the `select` console surface specifies its filter key, the `new`/`already-modelled`/`changed` status words and its empty state |
| **B-L1b** | Live discovery through `oracledb` behind an injectable source — the only database-gated increment | developer | B-L1a | `acpgen/discovery.py` (live section, append-only), `tests/test_acpgen_discovery_live.py`, `docs/tasks/B-L1b.md` | The query set and `active_tables` resolution are covered by an injected fake connection; the verbose diagnostic contract holds (dsn, user, `password_env` name and raw `oracledb.Error` on the `--verbose` stream only, never the password value); the real query path is recorded as the block code `BLK-15.1-live`, never as a result |
| **L2** | `suggest` scoring, the single `commit(decision)` path, interactive menu and `validate` | developer | B-L1a | `acpgen/{suggest,validate}.py`, `tests/test_acpgen_{suggest,validate}.py`, `docs/tasks/L2.md` | §15.3–§15.5 pass: `origin: user` never mutated, comments preserved, four coded error classes exiting 1; non-TTY `--interactive` exits 1 having read **zero bytes**; the interactive menu is testable through an injected `answers=` iterator (PD-1) and **no new CLI option exists**; `model.py` not edited |
| **L3** | `generate ddl` + `generate load`, `LOAD_RULES`, control table, manifest with per-artifact `sha256`, atomic writes | developer | L2 | `acpgen/{rules,sqlgen,manifest,generate}.py`, `tests/fixtures/golden/**`, `tests/test_acpgen_generate_{ddl,load}.py`, `docs/tasks/L3.md` | Two runs byte-identical with an exact expected file set; `manifest.json.model_sha256` equals the model bytes' hash; no credential key in `out/`, log, stdout or manifest; `os.replace`-atomic with no partial tree on refusal; no `MERGE`, no `SYSDATE`/`SYSTIMESTAMP` in row content; identifiers allowlisted; `LOAD_RULES` record shape frozen |
| **L4** | Multi-active, effectivity and record-tracking rules on the shared rule table | developer | L3 | `acpgen/rules.py` (satellite sections, append-only), `acpgen/sqlgen.py` (satellite sections, append-only), `tests/test_acpgen_rules_{multi_active,effectivity,record_tracking}.py`, `tests/fixtures/golden/satellites/**`, `docs/tasks/L4.md` | Set-change, delete/reappearance and re-run idempotency fixtures pass; the `LOAD_RULES` shape is unchanged from L3; the cross-generator check waits for L5 where `odtgen` exists |
| **L5** | `generate odt`, credential-free `deploy --dry-run`, `deploy` behind a lazy `odt_api` seam | developer + product_designer (dry-run wording) | L3, L4 | `acpgen/{odtgen,odt_api,deploy}.py` — `acpgen/odtgen.py` including, by **AM-15**, the escaping of `odtgen._docstring()` and the identifier refusal that covers the source view name `odtgen.FLOW_SOURCE` interpolates, i.e. the guard in front of the ODT phase —, `tests/test_acpgen_{odt,deploy_dryrun}.py` (`tests/test_acpgen_odt.py` is AM-15's supersession carrier), `tests/fixtures/golden/odt/**`, `docs/tasks/L5.md` | Dry-run succeeds in a workspace **with no `conn.yaml`**, builds its ordered plan from `manifest.json` + `out/odt/` and verifies every `sha256`; no `oracledb` import and no ODT client construction; real `deploy` runs `sys.executable <path>` with no shell, stdin JSON and an explicit env allowlist, echoing no credential; §15.8a verified, §15.8b `BLK-ODT-07`; and, by **AM-15**, §4's identifier criterion holds on the ODT phase too — `generate --target odt` refuses `X; DROP TABLE`, `A"B`, `A--B`, `{{7*7}}`, an embedded newline and an over-length name with a non-zero exit, publishes no module, leaves `out/` free of files, and interpolates no model-supplied name unescaped into generated Python |
| **L6** | PIT/Bridge generation, `diff`, and the `suggest` PIT/Bridge proposals | developer | L2, L3, L5 | `acpgen/{diff,suggest}.py` (PIT/Bridge sections, append-only), PIT/Bridge sections of `sqlgen.py`/`odtgen.py` — the BV section of `acpgen/odtgen.py` also carries, by **AM-16**, the guard of `bv_dataflow()` and `_bv_source()`, append-only, with `acpgen/odtgen.py` remaining L5's file —, `tests/test_acpgen_{pit_bridge,diff,suggest_pit}.py` (AM-16's new assertions live in `tests/test_acpgen_pit_bridge.py`), `tests/fixtures/golden/bv/**`, `docs/tasks/L6.md`; **plus the file set of commit `4891334` ratified retroactively by AM-1…AM-14 of §11 — retroactive ratification, not a new authorization, each path enumerated with its reason**: `acpgen/manifest.py` (AM-1: append-only `KIND_PIT` and `KIND_BRIDGE` in `MANIFEST_KINDS`, so a BV object is recorded in the tree's own index, no other key or layout touched), `tests/fixtures/golden/satellites/ddl/40_pit_bridge.sql` (AM-2: new, the reviewed golden model declares one PIT, so the L3/L4 satellite tree gains the fifth DDL group), `tests/fixtures/golden/satellites/load/PIT_CUSTOMER.sql` (AM-3: new, the load file of that declared PIT), `tests/fixtures/golden/satellites/load/run_batch.sql` (AM-4: regenerated, the step-4 comment and the member list gain the BV step because the PIT is one more batch member), `tests/fixtures/golden/satellites/manifest.json` (AM-5: regenerated, one `pit` entry per phase), `tests/fixtures/golden/odt/odt/dataflows/PIT_CUSTOMER.py` (AM-6: new, the ODT data flow of that declared PIT in the L5 golden tree), `tests/fixtures/golden/odt/odt/workflow.py` (AM-7: regenerated, five groups, `PENDING_GROUPS = ()`, seven steps), `tests/fixtures/golden/odt/manifest.json` (AM-8: regenerated, ten ODT entries instead of nine), `tests/test_acpgen_rules_multi_active.py` (AM-9: `GOLDEN_FILES` from the 12-file to the 14-file tree and the summary line from `Generated 12 files` to `Generated 14 files`), `tests/test_acpgen_odt.py` (AM-10: `OBJECTS`/`ODT_FILES`, the manifest entry and kind counts, and the cross-generator kind, schema, ordering and strategy checks widened to the BV kind), `tests/test_acpgen_deploy_dryrun.py` (AM-11: plan 8→9 steps, 9→10 artifacts, one `PIT_CUSTOMER` row, the empty state from 7 to 8 verified artifacts), `docs/tasks/L2.md` (AM-12: a `### Superseded by L6` subsection plus one word of its `BLK-TTY-INTERACTIVE` row, which now reads `One recorded TTY session`), `docs/tasks/L3.md` (AM-13: a `### Superseded by L6` subsection), `docs/tasks/L5.md` (AM-14: a `### Superseded by L6` subsection) | Drift report matches the golden fixture with `+ - ~` **and** a reason phrase per line in a fixed field order; clean state `No drift.` exit 0; drift exits 1 **after** printing the full report, and the note quotes the exact seam line the console then records; misuse exit 2; §15.3's PIT/Bridge proposals are covered by a golden run; BV DDL targets the BV schema and emits the snapshot calendar; and, by **AM-16**, the BV path is guarded like the RDV one — a hostile name reaching `bv_dataflow()`/`_bv_source()` exits non-zero and publishes no data flow, with the assertions added to `tests/test_acpgen_pit_bridge.py` beside the 42 existing ones, none removed |
| **G1** | `acpgen gui` + `/about` (OD-2 b) | developer + product_designer + itso | **L0** (functional), reviewed after L5 | `acpgen/gui.py`, `tests/test_acpgen_gui.py`, `docs/tasks/G1.md` | The offline assertion set of §4 passes: `127.0.0.1` literal bind, `Host` allowlist, per-run token compared with `compare_digest`, routes exactly `{GET /, GET /about}` and `{HEAD}` where declared, 405 with `Allow` on any state-changing method, 404 elsewhere, security headers set, no static files, no external URL, no `Server` banner, `/about` renders name, `__version__` and the byte-identical constructor line, and no route reaches `discover`/`generate`/`deploy`; `gui.py` is the single declared socket exception; `BLK-WEB-RENDER` records what only a renderer can prove |
| **R1** | Release document, user guide, CHANGELOG cut | documentalist | M0, S1, all others | `docs/releases/v2.3.0.md`, `docs/acpgen.md`, `CHANGELOG.md`, `docs/README.md`, `docs/tasks/R1.md` | The structure the documentalist specified is honoured: summary, what the release delivers per component, operation requirements, a security section carrying `SE-1` and the audit **NOT EXECUTED**, verification with per-task evidence, then Blocked and Not-Tested registers with `Owner` and `Reopen condition`, a "Scope not delivered (A1, OD-7 b)" section citing this plan revision, known limitations, and the decision trace for OD-1…OD-13 and PD-1…PD-3; the audit `grep -nE '(BLK\|NT)-[A-Za-z0-9-]+.*[Pp]ass'` returns nothing |

**Single-writer sequencings** (serialized, not parallel): `rules.py` and `sqlgen.py` L3 → L4 → L6; `odtgen.py` L5 → L6; `discovery.py` B-L1a → B-L1b; `suggest.py` L2 → L6; `CHANGELOG.md` M0 → R1; `tests/support/**` L0 only.

**Wave plan** (writers in a wave are disjoint):

| Wave | Tasks |
| --- | --- |
| 1 | S1 ∥ M0 |
| 2 | L0 |
| 3 | A2 ∥ B-L1a |
| 4 | B-L1b ∥ L2 |
| 5 | L3 |
| 6 | L4 |
| 7 | L5 |
| 8 | L6 |
| 9 | G1 (last increment per §16 L7; can start once L5 lands) |
| last | R1 |

`build/` is git-ignored, so a preview is shared as **commit + commands + captured console output**, never as a committed path. Every preview records commands, expected result, observed result and known limits in its task note.

| Preview | Produced by | Content | Commands (offline) | Not demonstrable |
| --- | --- | --- | --- | --- |
| P1 | L0 | CLI shell: version, help for all eight commands, misuse, refusals | `acpgen --version`, `python -m acpgen --version`, `acpgen -h`, `acpgen gui -h`, `acpgen bogus`, `acpgen discover --conn ../x.yaml`, `COLUMNS=40/80/200 acpgen -h` hash comparison | none: the one-time install is now authorized (OD-10 a) |
| P2a | B-L1a | `select` on a committed synthetic snapshot | `cp tests/fixtures/metadata/CDC_VIEW.json metadata/`, `acpgen select --file …`, re-run `discover` byte comparison | interactive console multi-select (TTY), live lineage |
| P2b | L2 | `suggest` / `validate` round-trip, **in-process** | hand-edit comment and order, drive the menu through the injected `answers=` iterator in a test, four seeded defects → `acpgen validate` | a human-runnable scripted menu (PD-1: no CLI option), real TTY key handling, score quality (no ground truth) |
| P3 | L3 | one-table slice `HUB_CUSTOMER` + `SAT_CUSTOMER_CDC` | `acpgen generate --target ddl --out …/run1`, `…/run2`, `diff -r`, header/hash/`LOAD_DTS`/uniqueness read | §15.6 DDL execution, NLS-sensitive hashing |
| P4 | L3 | initial load + micro-batch SQL | `acpgen generate --target load --out …`, read `run_batch.sql` | §15.7 real load, watermark advance, concurrency |
| P5 | L5 | ODT object plan + dry-run | workspace **without** `conn.yaml`: `acpgen deploy --dry-run`, integrity check, sentinel grep | §15.8b real object creation, ODT API capability |
| P6 | L6 | PIT/Bridge DDL + `diff` report | `acpgen generate --target all`, `acpgen diff` clean/mutated/misuse | BV creation and grants, real drift |
| P7 | G1 | loopback GUI + `/about` captured response | launch on an ephemeral port, fetch `/` and `/about` with `http.client`, print headers and body, assert refusals (foreign `Host`, missing token, `POST`) | real browser rendering, contrast, zoom, screen-reader traversal |

## 4. Acceptance checks

**Offline-provable on the task commit:**

- **Version authority.** `test_version_authority` asserts: `orchestration.__version__ == "1.11.0"`; `acpgen.__version__` equals the **first** `Version` row of the header stripped of `v`, read from the spec at test time and never from a literal; setuptools derives the distribution version from that single literal via `attr`; `acpgen --version` prints it, exit 0; `spec_release() == "v2.3.0"`; exactly one row matches `SPEC_VERSION_RE` and it is the first. No test asserts console version == release version.
- **Collection integrity, one tree.** Every test is a `unittest.TestCase` method; no module imports `pytest`, defines fixtures or markers; `tests/__init__.py` and `tests/conftest.py` do not exist; helpers import as `support.<module>`. `tests/support/collection.py` derives the expected set from disk, and `test_suite_size.py` asserts equality with the collected set, ≥1 **executed** item per module, and a `MIN_TESTS` **floor** fixed at L0's count that no later task raises — a floor, not an equality, so parallel test authors never edit an L0-owned file. `unittest discover -s tests -p 'test_*.py'` and `pytest -q -p no:cacheprovider` produce the same module and item set on the synchronized commit.
- **Packaging.** Editable install succeeds in `.venv`; `requirements.lock` is a frozen `pip freeze --all`; the install report records each wheel with its `sha256`; a before/after freeze delta proves additions only; `oracledb`, `typer`, `rich`, `questionnaire`, `InquirerPy`, `prompt-toolkit`, `pydantic` and `jinja2` are **absent** from the environment (extras installed not at all); `tkinter.TkVersion` recorded as stdlib; `run_acp` resolves the entry point through `importlib.metadata`, not ambient `PATH`; after the suite `git status --porcelain` is empty and `git ls-files '*.pyc'` is empty; `.gitignore` covers `/metadata/`, `/out/`, `/build/`, `/conn.yaml`, `/acpgen.log`, `__pycache__/`, `*.pyc`, `.pytest_cache/`, `*.egg-info/`, **anchored**, verified through `git check-ignore -v`.
- **Part A scope statement (OD-7 b).** This release claims only that Part A's 15 normative files exist, all modules byte-compile and import on 3.14.7, and `--version` prints `1.11.0` with exit 0 and no state written. No task note, CHANGELOG entry or release document may state that a Part A §12, §16.6, §16.11 or §16.12 obligation is met, that the no-signal scan, `agents list` purity, the kill guard, the MCP token gate or transcript redaction is proven, or cite a Part A test count.
- **Generation determinism.** Two `generate --target all` runs into separate temp roots are byte-identical **and** contain exactly the file set named by `manifest.json`, all non-empty, with `model_sha256` equal to the model bytes' hash; a mutated model differs in at least one file; with the writer patched to raise mid-run, no partial tree is visible.
- **Credentials and verbose diagnostics (OD-3 a).** The password value and every `password_env` value appear in no file, stream or traceback at any verbosity; a DSN carrying an embedded user/password or `PASSWORD=` is refused before connecting; dsn, user, `password_env` **name** and raw `oracledb.Error` text appear **only** on the `--verbose` console stream — never in `acpgen.log` (INFO only), `out/**`, `manifest.json`, default-verbosity stdout/stderr, or a forced traceback. Signed values are redacted by a value-based filter tested against a per-run `secrets.token_hex(16)` sentinel. `validate` on four seeded defects prints four coded findings and exits 1; `--conn ../x.yaml`, an absolute path, a drive-relative path, a UNC path and a workspace escape exit non-zero **without opening the file** (probes raise on access); a missing `password_env` exits non-zero without prompting and without echoing.
- **Identifiers.** Every identifier entering generated SQL or ODT code matches one allowlist pattern and comes from the snapshot or the model; `X; DROP TABLE`, `A"B`, `A--B`, `{{7*7}}`, an embedded newline and an over-length name exit non-zero and leave `out/` free of files; values are bind variables only.
- **Deploy separation.** `deploy --dry-run` succeeds with `conn.yaml` absent, produces a byte-identical plan from identical inputs, imports no `oracledb`, constructs no ODT client, spawns no child, and refuses a `manifest.json`/artifact `sha256` mismatch with exit 1; real `deploy` runs `sys.executable <path>`, argv list, no shell, stdin JSON payload, explicit child env allowlist, and echoes no credential.
- **Exit codes and posture.** `0/1/2/130`; `diff` 0 clean / 1 drift / 2 misuse; `--interactive` without a TTY prints one `Error:` line, exits 1, writes nothing and reads zero stdin bytes; a drift `diff` step is never asserted as `passed` through the console seam, and the note and the release document quote the seam line verbatim so the `failed` status is not mistaken for a partial effect.
- **Static scans (AST set-equality, never text grep).** Modules importing `signal` or calling `os.kill` == `{orchestration/control.py}` exactly; the module set importing `socket|socketserver|http|http.server|ssl|urllib.request|webbrowser` is the empty set under `orchestration/` and exactly `{acpgen/gui.py}` under `acpgen/`; `orchestration/` imports stdlib only and never `acpgen`; third-party imports confined to `discovery.py` (`oracledb`), `yaml_io.py` (`ruamel`), `odt_api.py`; `gui.py` must not import `webbrowser`, `oracledb`, `discovery`, `deploy`, `odt_api`, `generate`, `sqlgen`, `odtgen`, and is imported lazily; no `shell=True`, `os.system`, `os.popen`, `eval`, `exec`, `pickle`; `out/**` content scanned for credential keys and determinism leaks. Each scan ships a meta-test: a docstring-only fixture yields zero findings, a real import fixture yields at least one. Platform-guarded imports (`fcntl`/`msvcrt`) count as stdlib.
- **Presentation contract (new Part B §5.2).** Results on stdout; the stderr message prefix is `Error: `; tabular rows carry a fixed-width `ERROR`/`WARN` token in a fixed column with stable codes; the argparse `usage:` + `acpgen: error:` pair is a declared, verbatim-pinned exception to the prefix rule (or `ArgumentParser.error()` is overridden to wrap at the pinned width); plain ASCII with **no** `0x1B` byte anywhere; byte-identical output under `TERM=dumb`, `NO_COLOR=1` and when piped; `--help` byte-identical at `COLUMNS=40/80/200` with `formatter_class` passed to every `add_parser` (subparsers do not inherit it) and help not adapting below the pinned width; command output byte-identical at `COLUMNS=80/200`; no console line over 80 display columns; one deterministic summary line last; two-decimal scores with a `points of max` denominator plus a `high|medium|low` band word; `+ - ~` drift markers with a reason phrase in a fixed field order; explicit empty states; `-` for NULL in a documented column; no meaning carried by colour, glyph or position alone.
- **GUI assertions (OD-2 b).** Offline, in-process, no browser: bind is the `127.0.0.1` literal and `--port` is range-checked; foreign or missing `Host` is refused; a missing or wrong token is refused and the token is compared with `compare_digest`; `/` and `/about` return 200 with `text/html; charset=utf-8`; `POST`/`PUT`/`DELETE` return 405 with `Allow: GET, HEAD`; unknown paths 404; CSP, `nosniff`, `X-Frame-Options: DENY`, `no-referrer` and `no-store` are set; the response carries no `Server` banner, no static file, no external URL, no form, no `<script>`; `/about` and `/` each have exactly one `<h1>`, a non-empty `<title>` equal to the `<h1>`, `lang="en"`, one `<main>` and one `<nav aria-label="Main">` with no skipped heading level; `/about` contains `__version__` and the byte-identical literal `Constructor: FPS Mobility and Transports - DBBI`; the token never appears in a body; `shutdown()` leaves no socket and no thread.

**Blocked — a test exists and cannot run here (recorded, never "passed"):**

| Code | Criterion | Offline substitute accepted | Owner | Reopen condition |
| --- | --- | --- | --- | --- |
| `BLK-ORACLE-05` | §15.6 DDL runs on an empty schema | DDL text goldens: parses, `(HK, LOAD_DTS)` uniques, NLS-pinned `TO_CHAR`, no `SYSDATE` | dba_dwh_specialist | An approved non-production schema is reachable through `acpgen`'s own entry points |
| `BLK-ORACLE-06` | §15.7 initial load + micro-batch yield a compliant RDV | SQL goldens for init/delta, watermark `(CDC_TS, CDC_SCN)`, tie-break, control statements | dba_dwh_specialist | Same as above, with a test data set |
| `BLK-ODT-07` | §15.8b objects actually created/updated | §15.8a dry-run plan + integrity verified offline | itso | An approved ODT instance is reachable through `deploy` |
| `BLK-15.1-live` | Live `CDC_view` metadata acquisition | Snapshot equals a reviewed golden through the fixture path; query set covered by a fake connection | developer | An approved Oracle environment is reachable through `discover` |
| `BLK-NLS-HASH` | Hash stability under real NLS and column types | Expressions textually NLS-pinned; fail-closed on unpinned types | dba_dwh_specialist | A non-default NLS session is available |
| `BLK-PIT-BRIDGE` | PIT/Bridge builds | DDL targets the BV schema, calendar emitted, ordering hubs→links→sats→PIT/Bridge | dba_dwh_specialist | A BV schema exists in an approved environment |
| `BLK-POSIX-MODE-01/02` | `conn.yaml` and `acpgen.log` `0600` | Injected `st_mode` enum `{OK, REFUSED_WORLD_READABLE, UNSUPPORTED_PLATFORM}` + `os.open(..., 0o600)` assertion | itso | The suite runs on a POSIX host |
| `BLK-POSIX-ACL-03` | POSIX ACL refusal | Same enum path; Windows `icacls` explicitly out of scope | itso | The suite runs on a POSIX host |
| `BLK-SYMLINK-ESCAPE-04` | Symlink escape | Exhaustive pure-path containment on Windows-legal inputs + `O_NOFOLLOW` presence | itso | A POSIX host |
| `BLK-DEP-AUDIT-08` | Dependency vulnerability audit | ITSO audit paragraph quoted verbatim: **NOT EXECUTED** | itso | An approved audit tool and index |
| `BLK-SIGINT-130` | Real Ctrl-C delivery | In-process `KeyboardInterrupt` into the entry point | developer | A real TTY session |
| `BLK-TTY-INTERACTIVE` | §9.7 menu driven by a human on a TTY | Injected `answers=` iterator; the non-TTY refusal is fully proven | product_designer | One recorded TTY session, driven by a human |
| `BLK-WEB-RENDER` | Rendered contrast, fonts, zoom, screen-reader traversal, browser DNS-rebinding | In-process handler assertions of §4 | product_designer | A browser and an assistive-technology review |
| `BLK-INSTALL` | Install/`--version` evidence if the install is refused | `python -m acpgen --version` from the source tree | developer | Dormant: OD-10 a authorizes the install |

**Not tested — no attempt and no substitute, by decision:**

| Code | Area | Why not tested | What would prove it | Owner | Reopen condition |
| --- | --- | --- | --- | --- | --- |
| `NT-PARTA-SUITE` | Part A §12, §16.6, §16.11, §16.12 obligations | No suite exists and A1 was cancelled (OD-7 b) | An authored Part A suite | operator | Any future change under `orchestration/` |
| `NT-PARTA-PRESENT` | `about_text()`, `format_agent`, `agents_list_text([])`, §16.12 embedding | Cancelled with A1 | Part A suite | operator | Same |
| `NT-PARTA-GUARD` | Kill guard, pid-reuse check, MCP one-time token gate, transcript redaction at rest | Cancelled with A1 | Part A suite | operator | Same |
| `NT-SUGGEST-QUALITY` | Accuracy of the suggestion scores | No ground truth exists | A curated benchmark of reviewed proposals | analyst | A reviewed benchmark becomes available |

No line may join a `BLK-*` or `NT-*` code with the word "passed". Neither register counts as coverage.

## 5. Data Vault decisions to pin in the spec before L3

Owned by `dba_dwh_specialist` content in S1 and by L3/L4 acceptance:

1. `LOAD_DTS` derived deterministically from `CDC_TS`, plus unique constraints `(HK_x, LOAD_DTS)` and `(HK_x, LOAD_DTS, subsequence…)` — without them §10.4's idempotency claim is false.
2. Watermark `(CDC_TS, CDC_SCN)` from one read consistency with `cdc.watermark_overlap_seconds`; committed after every object; control row locked `FOR UPDATE NOWAIT`; `batch_no`/audit columns; operator override for a stale `RUNNING` batch.
3. NLS-safe hash expressions pinned in the rule table; fail-closed on unpinned types; length-bounded concatenation (ORA-01489); `validate` refuses delimiter and null-marker collisions.
4. Effectivity satellites: the "insert-only, no physical `END_DTS`" rule contradicts an interval close — pin one semantics, add `driving_key`, add the snapshot-calendar DDL and the BV DDL/grants.
5. Active/history precedence plus an `(HK, CDC_TS, CDC_SCN)` dedupe before every satellite candidate set; define multi-active set-change detection; pin ghost-record attributes.
6. One pinned read SCN per batch; no staging DDL/DML in the source schema (Oracle GTTs are DDL); `SAMPLE`-capped profiling.
7. Fix the artifact naming drift `RDV_LOAD_CONTROL` versus `ACP_LOAD_CONTROL`, and §11's "parameterized MERGE/INSERT" wording (INSERT-missing).
8. `deploy --dry-run` reads no credential, so §12's dry-run text and §15.8 split into 15.8a (offline) and 15.8b (Blocked).

## 6. Contracts to pin before implementation

| Contract | Where | Content | Pinned by |
| --- | --- | --- | --- |
| Version authority | Part B §20 V1–V6 | The **first** `Version` row is the single release version, its cell the bare `vX.Y.Z` token; the Part A and Part B rows are declared *component* versions and must not match `SPEC_VERSION_RE`; Part A may differ from the release, Part B may not; one literal in the import-free `acpgen/__init__.py`, read statically by setuptools; `delivery.spec_release()`/`SPEC_VERSION_RE` frozen; no test asserts console version == release version | S1, L0 |
| Metadata snapshot JSON | Part B §6, §6.1 | `snapshot_version`, `schema`, `objects[]` sorted by `(kind, name)`; per object `name, kind, comment, row_count, columns[], constraints[], unique_indexes[], lineage{active_table, base_tables[], resolution}` | S1, B-L1a |
| `acp_model.yaml` | Part B §8 | ruamel round-trip preserving comments and order, `allow_duplicate_keys=False`, size and depth caps; `origin ∈ {suggested, user}` is the only overwrite guard; exactly two writers, `selection.py` and `suggest.commit(decision)`, both through `yaml_io.py` | S1, B-L1a, L2 |
| Suggestion result | Part B §9 | `Proposal{table, object_kind, classification, score, max_score, band, signals[], alternatives[], payload}` from one `ScoreWeights` table; bands are fractions of the maximum positive weight sum (≥0.70 high, ≥0.40 medium, else low), unit-tested at the edges | S1, L2 |
| Load rules | Part B §10.3, §11 | One `LOAD_RULES` record per object kind (`strategy, key_columns, compare, ordering, overlap, sql_template, odt_template`); `sqlgen` and `odtgen` iterate it; shape frozen at L3 | L3 |
| Artifact manifest | Part B §11, §12 | `manifest.json = {acpgen_version, model_sha256, objects[{kind, name, artifact, phase, order, sha256}]}`; ASCII header `generated by acpgen - do not edit` plus the model hash, no timestamp; distinct from the console's workflow manifest | L3 |
| Deployment split | Part B §12 | `--dry-run`: manifest → integrity → ordered plan, no credential, no `oracledb`, no child; `deploy`: containment → existence → permission → `odt:` present → `password_env` set, then one child with stdin JSON and an env allowlist; `out/odt/*.py` credential-free | S1, L5 |
| CLI presentation | Part B §5.2 (new) | The §4 presentation bullet, stated as testable sentences: stdout/stderr split, `Error: ` prefix with a pinned argparse exception, fixed `ERROR`/`WARN` column, ASCII `...` truncation, `-` for NULL, deterministic ordering, explicit empty states, one summary line, exit codes `0/1/2/130`, help width pinned at 80 via `formatter_class` on every parser, no meaning by colour or glyph alone, non-TTY refusal, no scripted-input option (PD-1) | S1, L0, L2 |
| Verbatim diagnostic exception | Part B §5.1, §14 | One opt-in exception, `--verbose` only: dsn, user, `password_env` **name**, raw `oracledb.Error`; never the password or an env value; a DSN carrying embedded credentials is refused before connecting; value-based redaction at every sink; `acpgen.log` INFO-only and `0600` where supported; absent from stdout/stderr/`out/`/manifest; accepted risk `SE-1` recorded | S1, L0 (`log.py`), B-L1b |
| Loopback GUI controls | Part B §2, §19, §20 V7+ | `127.0.0.1` literal bind; `Host` allowlist `{127.0.0.1:<port>, localhost:<port>}` else refusal; per-run token via `compare_digest`, never in a body; routes exactly `{GET /, GET /about}` and `HEAD`; 405 + `Allow` on state-changing methods, 404 elsewhere; CSP `default-src 'none'`, `nosniff`, `DENY`, `no-referrer`, `no-store`; no static files, no `Server` banner, generic error body, no `webbrowser.open`; no route reaches a database command; `gui.py` the single socket exception, imported lazily | S1, L0 (scan), G1 |
| Default branch | Part A §11.1, `AGENTS.md` | Explicit argument > `git ls-remote --symref origin HEAD` > `symbolic-ref refs/remotes/origin/HEAD` > coded `DeliveryError`; no branch literal, no silent default, fail closed | S1, M0, A2 |
| Collection integrity | plan §4 | One `unittest` tree, disk-set equality, ≥1 executed item per module, one fixed `MIN_TESTS` floor, no `tests/__init__.py`/`conftest.py`, identical item set under both runners with `-p 'test_*.py'` | L0 |
| Identifier allowlist | Part B §11 | One pattern and one `reject()` used by `sqlgen`, `odtgen`, `manifest`; non-conforming identifier exits 1 and emits no SQL; values bind-only | S1, L3 |
| Layering | Part B §2, §20 | `orchestration/` imports no `acpgen` and no third-party package; `cli.py` alone owns argument parsing and is frozen after L0; `discovery.py`, `deploy.py`/`odt_api.py` are the only `oracledb`/ODT boundaries, imported lazily; `control.py` the only module that may signal; `gui.py` the only socket exception | L0 |

## 7. Decisions — answered, and what each answer forced

All thirteen decisions are answered. Nothing is outstanding. The plan adopts each answer as written; where an answer overturned the plan's recommendation, the recommendation is shown as overruled rather than dropped.

| # | Operator answer | Forced change in this revision | Overruled recommendation |
| --- | --- | --- | --- |
| **OD-1** | (a) header → `v2.3.0`, Part A/Part B rows become component versions | S1-01…S1-03: line 5 is the bare token; line 55 `Component version 1.11.0 (Part A; independent)`; line 1489 `Component version 2.3.0 (Part B; derived)`; §20 V1–V6 record that Part A may differ and Part B may not; `spec_release() == "v2.3.0"` asserted, not merely the match count | none |
| **OD-2** | (b) keep §20 with the loopback, `Host` allowlist, per-run token and security headers | G1 stays as the last increment (`§16 L7`, `§15 item 9`); S1 adds §20 V7+ because §20 as written contains none of those controls; §2's exclusion gains the loopback carve-out and §19 cross-references it; the scan exception `{acpgen/gui.py}` becomes unconditional; P7 added; the unauthenticated-loopback disclosure is an accepted risk | (a) strike both, recommended by architect, ITSO, analyst, product_designer |
| **OD-3** | (a) keep §5.1 | §5.1 stays verbatim; §14 is amended, not deleted, with the named `--verbose`-only exception; §4 splits the sentinel rule (password value never; dsn/user/driver text on the verbose stream only); B-L1b carries the paired test; `SE-1` records the accepted risk and requires a credential-free DSN guard and value-based redaction | (b) §14 wins, recommended by ITSO |
| **OD-4** | (b) minimal set | `pyproject.toml`: `ruamel.yaml` required, `oracledb` in a `db` extra, `pytest` in a `test` extra, dynamic version, entry point `acpgen.cli:main`; S1 drops typer/rich/pydantic/jinja2 from §4/§9.7/§16; the ASCII contract becomes implementable | none |
| **OD-5** | not asked; recorded (b) | One `unittest` tree, pytest parity only, `-p 'test_*.py'` pinned | — |
| **OD-6** | (a) Blocked with owner and reopen condition, carried as a release limitation | The Blocked register gains `Owner` and `Reopen condition`; R1 reproduces it; §15 items 6/7/8 annotated in S1 | none |
| **OD-7** | (b) ship Part A with unproven guardrails | **A1 is cancelled.** L0 absorbs the zero-behaviour harness; Part A behaviour assertions move to `NT-PARTA-*`; the orchestration AST scans stay (structural, not behaviour) in L0; §4 adds the Part A scope-statement criterion; R1 gains "Scope not delivered" | (a) include A1, recommended by analyst, tester, developer |
| **OD-8a** | (a) authorize mechanical edits | S1-04, S1-19 and the M0 list are authorized | none |
| **OD-8b** | (a) authorize normative edits, each traceable | Every S1 edit is a numbered `S1-nn` entry in the decision→section matrix; in the spec text is replaced in place and recorded in one paragraph, not striped as "superseded" | none |
| **OD-9** | (a) resolve the default branch in code and policy | A2's resolution chain and coded failure; M0 corrects `AGENTS.md`; S1 corrects Part A §11.1 | none |
| **OD-10** | (a) authorize the install, keep `>=3.11` with a note | L0 installs `.venv/Scripts/python.exe -m pip install -e ".[test]"`; records `pip -VV`, `sys.executable`, `platform.platform()`, a frozen `requirements.lock`, the install report with per-wheel `sha256`, the freeze delta and the negative absence list; `BLK-INSTALL` goes dormant; the "3.11–3.13 not executed" limitation is recorded | none |
| **OD-11** | not asked; recorded (a) | Tester defines the catalogue and verifies every task; the developer authors each task's own tests; the per-task tester+ITSO gate applies; the void "developer authors A1" clause is removed | — |
| **OD-12** | (a) authorize untracking the `.pyc` and discarding the `spec/achat-web-cli.spec` edit | Both are L0's, enumerated in its file set; `.gitignore` gains anchored patterns | none |
| **OD-13** | (a) accept, report printed before exit 1 | L6's note and R1 quote the seam line `acpgen exited with code 1. Check for partial effects.` and state that exit 1 is drift, so `failed` at the console is never read as a partial effect | none |

**Plan decisions taken during this review** (not operator decisions — recorded so they can be overruled):

- **PD-1 — no scripted interactive CLI option.** The interactive menu is exercised through an injected `answers=` iterator in-process. `--answers FILE` would be a new normative CLI surface no decision authorizes and would collide with the non-TTY refusal; the cost is that P2b is not human-runnable and `BLK-TTY-INTERACTIVE` covers it. If a human-runnable scripted menu is wanted, that is a separate decision.
- **PD-2 — OD-2 b authorizes authoring the §20 controls.** The answer names a `Host` allowlist, a per-run token and security headers that §20 does not contain; S1 authors them under OD-8b a, and G1 would degrade to the four existing bullets only if the operator says so at approval.
- **PD-3 — the harness lives in L0, not a new T0.** Developer and documentalist proposed a separate harness task; overruled because it produces no preview, has L0 as its only consumer, and its pytest-parity half cannot execute before L0's install. Recorded, with T0's substance as six enumerated files in L0.

**Correction applied to the first review's wording:** the first review recorded that superseded statements are "marked, never deleted". That rule binds this plan, task notes and release documents; inside the normative spec, text is replaced in place and the change is recorded once in the amendment paragraph.

### S1 — decision→edit matrix (S1 owns `spec/acpgen.spec` only)

Each line is one edit, traceable to a decision. The spec keeps a single "v2.3.0 amendments (S1)" paragraph that records all of them.

| Edit | Change | Decision |
| --- | --- | --- |
| S1-01 | Line 5 `Version` cell → the bare token `v2.3.0`; `Date` updated | OD-1 a |
| S1-02 | Line 55 key → `Component version`, cell `1.11.0 (Part A; independent)`; the corrupted prose moves to a note under the table | OD-1 a |
| S1-03 | Line 1489 → `Component version` `2.3.0 (Part B; derived from the release version, §20 V1)` | OD-1 a |
| S1-04 | Delete the trailing empty `## 20` heading | OD-8a |
| S1-05 | §20 V1–V6: first row is the release version and its cell is bare; Part A/B rows are component versions and must not match `SPEC_VERSION_RE`; one literal in `acpgen/__init__.py`, derived by setuptools; `SPEC_VERSION_RE`/`spec_release()` frozen; no console-version-equals-release test | OD-1 a, OD-8b |
| S1-06 | §20 V7+ loopback GUI controls; new §15 item 9 acceptance criterion; new §16 row "L7 — gui/`/about`, last increment" | OD-2 b |
| S1-07 | §2 out-of-scope bullet kept, extended with "except the loopback-only `acpgen gui`/`/about` of §20" | OD-2 b |
| S1-08 | §19 keeps the GenDatavault GUI deferred and states it is not the §20 GUI; version reference updated | OD-2 b |
| S1-09 | §5 command table keeps `gui` and states that it is not a console step (`ACP_COMMANDS` excludes it) and that no scripted-input option exists | OD-2 b, PD-1 |
| S1-10 | New §5.2 CLI presentation contract, stated as testable sentences | OD-8b |
| S1-11 | §14 gains the `VERBOSE-DIAG` exception with its four bounds; the §5.1 bullet cross-references it | OD-3 a |
| S1-12 | §12 dry-run: manifest → integrity → ordered plan, no `conn.yaml`, no `oracledb`/ODT, no child, no write | OD-8b |
| S1-13 | §13 `out/` is git-ignored and reproducible; the versioned artifact is `acp_model.yaml` plus goldens | OD-8b |
| S1-14 | §15 items 6 and 7 annotated `BLK-ORACLE-05`/`BLK-ORACLE-06`; item 8 split 15.8a (offline) / 15.8b (`BLK-ODT-07`); each with owner and reopen condition | OD-6 a |
| S1-15 | §4 stack reduced to the minimal set; §16 L2 `pydantic` → ruamel + dataclasses; §9.7 `rich` table → ASCII score block; §11 header em dash → `-` | OD-4 b |
| S1-16 | Part A §11.1 `deliver`: the default-branch resolution chain and the coded failure | OD-9 a |
| S1-17 | §5/§5.2 exit-code note: a drift `diff` exits 1 after printing the full report, and the console seam records `failed` | OD-13 a |
| S1-18 | Part A `Status` row and §12 banner: the suite is not implemented (`NT-PARTA-SUITE`) | OD-7 b |
| S1-19 | Part A §15: drop the `spec/acp1.spec` link and cite `spec/acpgen.spec` | OD-8a |

## 8. Specialist contributions

### Planning step (recorded, reused — not re-run)

| Role | Contribution |
| --- | --- |
| analyst | Part A implemented-but-untested, Part B 0 %; §5.1-versus-§14 conflict; four competing version numbers; `gui` scope conflict; no exit-code contract; missing injectable metadata source; M0 truth-up ahead of increments; increment split I0–I7 (now carried as S1/M0/L0/A2/B-L1a…G1) |
| architect | Module layout; contracts to pin; the console seam already pinned in `backends.py`; `pip install -e .` broken; `.gitignore` and `.pyc` cleanup; atomic generation |
| dba_dwh_specialist | Undefined `LOAD_DTS` breaks the idempotency claim; watermark `(CDC_TS, CDC_SCN)`; NLS- and type-dependent hashing; delimiter/null-marker collisions; ESAT insert-only contradiction; missing `driving_key`, snapshot calendar, BV DDL; active/history duplication; multi-active set-change; ghost records; one pinned SCN; `RDV_LOAD_CONTROL`/`ACP_LOAD_CONTROL` drift |
| itso | No executable security evidence although docs claim it; `.gitignore` missing `conn.yaml`; loopback GUI surface; `conn.yaml` mode refusal; `password_env` fail-closed with no echo; `acpgen.log` `0600`; identifier allowlists; `deploy.py` containment; scans extended to `acpgen/*` and `out/` |
| developer | Empty venv makes the 226-passed claim impossible; entry-point failure surfaces as a misleading "partial effects" warning; import-free `acpgen/__init__.py`; only `discover` needs Oracle; L0 gate and the L1a/L1b split; dependency tiers; one runner on one tree; one-table golden slice |
| tester | Suite authored from zero; no regression protects `1.11.0`; collection-count discipline; fixtures and fakes; §15.1–§15.5 offline versus §15.6–§15.8 Blocked; static scans as first-class checks; itemised skips; POSIX-mode limits |
| documentalist | Evidence is unreproducible, not stale; §15.7 misquote; dead `spec/*.spec` links; CHANGELOG never cut; §20 under-specified with two header tables; no `acpgen` user guide; `docs/monitoring.md` stale; banner wording; task-note templates |
| product_designer | **Design impact: yes for Part B, none for Part A.** Part A carries its GUI rules and needed verification, not redesign; Part B needs a CLI presentation contract, plain ASCII, an injectable stdin menu, the score block, §9.7 wording, one summary line, non-TTY refusal, `+ - ~`, `ERROR` lines |

### First review (recorded, reused)

| Role | Contribution | Verdict |
| --- | --- | --- |
| team_lead | Seven conflicts adjudicated (C1–C7); fourteen gaps (P1–P14); task-graph revision adding S1; eleven decisions | approve-with-changes |
| product_designer | Presentation had no owner or `Done when`; `--help` cannot be byte-identical while argparse probes width; §9.7 mandates a `rich` table the minimal set removes; §11's header mandates a non-ASCII em dash; 22 testable criteria, score block, band derivation | approve-with-changes |
| tester | Verifiability audit with vacuity traps; the static-scan check was false against the tree (`control.py` holds `signal`/`os.kill` legitimately); `pip install -e .` and `pytest` were not offline; eight substitute acceptance texts | approve-with-changes |
| developer | Ownership collisions; the A1↔L0 cycle; `config.py` to L0; `yaml_io.py` and the model to L1a; anchored `.gitignore`; dynamic-version and entry-point delta | approve-with-changes |
| architect | A1 dependency-free; final module map; `tests/__init__.py` and `tests/conftest.py` deleted; §20 text V1–V6; AST set-equality table; dry-run must not open `conn.yaml` | approve-with-changes |
| itso | Credential-read matrix per command; strike `gui`/`about` with a twelve-point control set if overruled; AST scan requirements with docstring immunity; install evidence; `Blocked`/`Not Tested` codes | approve-with-changes |

### This review — wave 1 (the operator's answers)

| Role | Contribution | Verdict |
| --- | --- | --- |
| team_lead | Reconciled OD-1…OD-13 into the graph: re-derived the task table without A1 (L0 ← S1, A2 ← L0), re-homed the harness into L0, converted the orphaned checks into `NT-PARTA-*`, made the OD-1(a) row text, OD-2(b) §20 controls, OD-3(a) §14 carve-out and OD-10(a) install evidence explicit S1/L0 deltas; confirmed nested delegation unavailable, so the primary thread dispatches every assignment; adopted PD-1 (internal `answers=` seam, no new CLI surface) and adjudicated C-A in favour of L0 | approve-with-changes |
| tester | Audited §4 against OD-7(b) line by line: cancelled the anti-vacuity count constant in favour of an L0-owned collection-integrity module, re-owned the AST scans and `tests/support/` to L0, moved the Part A presentation assertions to a Not-Tested register, split Blocked from Not Tested with owners and reopen conditions, pinned `-p 'test_*.py'`, and required a mandatory tester section in every task note | approve-with-changes |
| itso | OD-3(a) acceptable only with a credential-free DSN guard, value-based redaction before every sink, an INFO-only log and a named §14 exception (`SE-1`); OD-2(b) acceptable only if S1 writes the full loopback control set into §20, because §20 contains none of it; OD-10(a) requires the pinned lock, install report, freeze delta and the exact "NOT EXECUTED" audit wording; OD-7(b) and OD-6(a) must be disclosed as accepted limitations | approve-with-changes |
| developer | Confirmed the harness is orphaned and must move to L0 (or T0) with the anti-vacuity counter decomposed; verified the exact `pyproject.toml` delta and that `ruamel.yaml 0.19.1` and `pytest 9.2.0` resolve on 3.14.7; proved the stdlib-only GUI works in-process; found that argparse help is COLUMNS-stable only when the formatter is passed to every subparser; found `delivery.py` has no local default-branch source; flagged the `--interactive < keys.txt` contradiction and the wrong hygiene counts | approve-with-changes |

### This review — wave 2 (contracts, design scope, documentation, requirements)

| Role | Contribution | Verdict |
| --- | --- | --- |
| architect | Folds A1's scaffolding into L0 with six enumerated files; keeps the orchestration AST scans as structural invariants while Part A behaviour assertions become a declared limitation; wave order 1 S1∥M0, 2 L0, 3 A2∥B-L1a; L0 registers all eight commands from one table with lazy dispatch so "frozen parser" is true and G1 needs only L0; exact `gui.py` import allowlist and denylist; five new contract rows | approve-with-changes |
| product_designer | **Scope check performed:** the impact judgement holds, but two recorded statements are stale — "strike the About page" is overturned by OD-2(b) and converted into conditions plus an accepted-risk note, and "judgement holds, assignment did not" understated the gap (Part B §5.2 does not exist, S1 had no design content source, A1's cancellation orphans the Part A presentation assertions). Supplied ~20 offline assertions for `/` and `/about`, the `--answers` analysis (now PD-1), the argparse exception and per-subparser width pin, and named the criteria-less surfaces: `/about`, gui `/`, the nav bar, `select`'s console, the drift trace | approve-with-changes |
| documentalist | S1 needs a numbered decision→edit matrix (S1-01…S1-19) and the "mark, never delete" rule must not be applied inside the spec; line 5's cell must be the bare token or `spec_release()` silently returns `None`; the plan's M0 defect figures were wrong (7 links in 4 files, 4 code spans, `README.md` has none); R1 needs a Not-Tested register and `Owner`/`Reopen condition` on Blocked; supplied the banner template, provenance format, audit commands, R1 structure and the verbatim Part A limitation wording | approve-with-changes |
| analyst | Bounded the Part A claim set with a new §4 criterion; turned S1's section list into a decision→section matrix; showed OD-2(b) had no acceptance criterion and added §15 item 9 and the §16 "L7" row; gave L6 ownership of the §15.3 PIT/Bridge proposals; added `BLK-TTY-INTERACTIVE`; flagged the `L1a`/`L1b` id collision with Part A §13 (tasks renamed `B-L1a`/`B-L1b`) | approve-with-changes |

**Coverage and availability.** All eight specialist roles plus the Project Lead contributed to the plan; eight roles were re-consulted across this review's two waves, and the analyst and dba findings from planning were reused where no new question reached them (the dba gate keeps its §5 decisions and its Blocked-register ownership). **No role was unavailable and no role was blocked.** Design impact, stated per task: **yes** for the whole Part B CLI presentation contract, for L5's dry-run wording and for G1; **low** for A2 (one log line); **none** for S1, M0, L0, A2 and A1-cancelled work as behaviour changes, and **none** for the test harness, which produces no user-visible output; `NT-PARTA-PRESENT` records that Part A's presentation assertions are unverified rather than not designed.

## 9. Residual risks

- Offline green proves only that fixtures agree with our reading of the spec. Real `CDC_view` metadata, NLS-dependent hashing, DDL on a live schema, initial-load idempotency, ghost records, PIT/Bridge builds and ODT object creation stay unproven (`BLK-ORACLE-05/06`, `BLK-ODT-07`, `BLK-15.1-live`, `BLK-NLS-HASH`, `BLK-PIT-BRIDGE`).
- **Part A ships with unproven guardrails (OD-7 b).** The kill guard, pid-reuse check, MCP one-time token gate and transcript redaction are code claims. This is the largest accepted risk in the release and is disclosed in R1.
- `suggest` score quality has no ground truth; a confident wrong proposal is the most likely user-visible defect (`NT-SUGGEST-QUALITY`).
- The author of the code also authors most of its tests. The tester's independent catalogue, `git archive` mutation evidence and negative fixtures reduce but do not remove the risk; `BLK-*`/`NT-*` codes are never counted as coverage.
- Interactive flows are TTY-dependent: only the refusal path and the injected menu are provable offline (`BLK-TTY-INTERACTIVE`).
- The loopback GUI discloses the application name, version and constructor line to any local process on a fixed default port; the token, `Host` allowlist and method restriction reduce but do not remove that surface (`BLK-WEB-RENDER` for rendering claims, `SE-1` for the diagnostics exception).
- A drift `diff` exits 1, so the frozen console seam records `failed` for a healthy tree and prints "Check for partial effects"; the wording is disclosed, not changed (OD-13 a).
- Python 3.11–3.13 is declared but not executed; Tk is 9.0 here, not 8.6.
- A green suite can still hide a defect in the spec text itself; every S1 edit is therefore traceable to a decision id.

## 10. What the operator must decide or authorize

1. **Approve this plan** as revision v3. Implementation, task branches and previews start only after that approval.
2. **Confirm or overrule two recorded plan decisions** made during this review: **PD-1** (no `--answers FILE`; the interactive menu is exercised in-process, and `BLK-TTY-INTERACTIVE` records the gap — say if you want a human-runnable scripted menu, which makes it a new decision), and **PD-2** (OD-2 b read as authorizing S1 to write the `Host` allowlist, per-run token and security headers into §20, because §20 as written contains none of them).
3. **Note the recorded disagreement and resolution** on PD-3: the developer and documentalist proposed a separate harness task T0; the Project Lead folded it into L0 with six enumerated files.
4. **Note what is explicitly not delivered:** no Part A test suite (OD-7 b), no proof that generated DDL/SQL loads a compliant RDV (OD-6 a), no GenDatavault GUI (§19), no database-backed evidence of any kind.
5. **Note the release identity:** `v2.3.0` becomes the single release version, Part A remains component `1.11.0`, Part B is component `2.3.0`, the v2.2.1 documents are marked *not evidenced in this history* and superseded rather than retracted (no tag and no `v2.2.1` branch exists).

**Status of these five items at revision v4.** Item 1 is answered: the operator
approved the reviewed revision v3 through the orchestration console on
2026-12-05, and approved the one amendment of §11 in the same console, which is
what makes this revision v4. Items 2 and 3 are answered by that approval, which
**confirms** PD-1 and PD-2 exactly as §7 records them and does not overrule
either, and which notes PD-3's resolution as recorded. Items 4 and 5 stand as
notes, unchanged.

No file is modified by this plan beyond this document.

## 11. Revision v4 — the operator's approval and the amendment record

Revision v3 was reviewed by all eight specialist roles and approved by the
operator through the orchestration console on **2026-12-05**. The first
implementation attempt (`4891334`, its review record `173adf8`) raised three
questions; the operator answered them in the same console, and this section
applies those answers to the text and to nothing else. **No acceptance criterion
of §4 is weakened, no Blocked or Not-Tested row is deleted or downgraded, and no
task is described as complete.** The registers of §4 stay open exactly as
written, and this section adds one scope statement to L5's and L6's `Done when`
cells rather than relaxing anything.

| Id | Amendment | Basis |
| --- | --- | --- |
| AM-1…AM-14 | The file set of commit `4891334` is written into the L6 row of §3, path by path, each with its reason — `acpgen/manifest.py`, seven files under `tests/fixtures/golden/satellites` and `tests/fixtures/golden/odt`, three test modules (`tests/test_acpgen_rules_multi_active.py` of L4, `tests/test_acpgen_odt.py` and `tests/test_acpgen_deploy_dryrun.py` of L5), and the three task notes those supersessions are recorded in | operator answer *"Have the Project Lead amend the plan's file sets first"*; [L6](../tasks/L6.md) §"Authorized deviations and supersessions" (D-1, S-1…S-20); [L6 review](../tasks/L6-review.md) §3.2 |
| AM-15…AM-16 | The B-1 fix is granted **on this branch**: the `odtgen` escaping and the identifier guard in front of the ODT phase (L5's file), and the same guard on the BV path `bv_dataflow()`/`_bv_source()` (L6's append-only section) | operator answer *"fix now on this branch"*; [L6 review](../tasks/L6-review.md) §3.1 (B-1), §4 item 2 |
| AM-17…AM-20 | The three rows that made the §4 audit match are reworded without changing their meaning, and the fourth hit in `docs/tasks/S1.md` was reworded by the documentalist in the same documentation step | operator answer on the audit scope; [L6](../tasks/L6.md) `ESC-L6-2`, deviation D-2 |
| AM-21 | The approval state is recorded: revision v4, approved on 2026-12-05 through the orchestration console, PD-1 and PD-2 confirmed as recorded, revision v3 the reviewed text this amendment modifies | operator approval through the orchestration console |

### AM-1…AM-14 — the L6 file set, ratified retroactively

`4891334` edited files outside the L6 row of §3. Each is declared in
[L6](../tasks/L6.md) with its reason and its `D-n`/`S-nn` identifier, and
[L6 review](../tasks/L6-review.md) §3.2 records that the plan did not grant that
authority and that ratifying it is the operator's call. This is that
ratification. **It is retroactive ratification, not a new authorization:** it
states what the commit contains and why, it grants nothing forward, and any
further file outside the amended row needs a fresh decision. Every replacement
listed is equal to or stronger than what it replaced, and no golden was
regenerated without its row in the L6 note's supersession table.

The row of §3 carries the enumeration and the reason of each path. The list is
reproduced here as the record of what was ratified:

| Id | File (exact path) | What the commit changed | L6 note |
| --- | --- | --- | --- |
| AM-1 | `acpgen/manifest.py` | append-only: `KIND_PIT` and `KIND_BRIDGE` appended to `MANIFEST_KINDS`, so a BV artifact can be recorded — and therefore verified by `deploy --dry-run` — in the tree's own index; header keys, entry keys, JSON layout and the existing kinds untouched | D-1 |
| AM-2 | `tests/fixtures/golden/satellites/ddl/40_pit_bridge.sql` | new: the reviewed golden model declares one PIT, so the L3/L4 satellite tree gains the fifth DDL group | S-1 |
| AM-3 | `tests/fixtures/golden/satellites/load/PIT_CUSTOMER.sql` | new: the load file of that declared PIT | S-2 |
| AM-4 | `tests/fixtures/golden/satellites/load/run_batch.sql` | regenerated: the step-4 comment and the member list gain the BV step, the PIT being one more batch member | S-3 |
| AM-5 | `tests/fixtures/golden/satellites/manifest.json` | regenerated: one `pit` entry per phase | S-4 |
| AM-6 | `tests/fixtures/golden/odt/odt/dataflows/PIT_CUSTOMER.py` | new: the ODT data flow of that declared PIT in the L5 golden tree | S-7 |
| AM-7 | `tests/fixtures/golden/odt/odt/workflow.py` | regenerated: five groups, `PENDING_GROUPS = ()`, seven steps | S-8 |
| AM-8 | `tests/fixtures/golden/odt/manifest.json` | regenerated: ten ODT entries instead of nine | S-9 |
| AM-9 | `tests/test_acpgen_rules_multi_active.py` | `GOLDEN_FILES` from the 12-file to the 14-file tree, and the summary line from `Generated 12 files` to `Generated 14 files` | S-5, S-6 |
| AM-10 | `tests/test_acpgen_odt.py` | `OBJECTS`/`ODT_FILES`, the manifest entry and kind counts, and the cross-generator kind, schema, ordering, strategy and compare checks widened to the BV kind | S-10…S-17 |
| AM-11 | `tests/test_acpgen_deploy_dryrun.py` | plan from 8 to 9 steps, from 9 to 10 artifacts, one `PIT_CUSTOMER` row, the empty state from 7 to 8 verified artifacts | S-18…S-20 |
| AM-12 | `docs/tasks/L2.md` | a `### Superseded by L6` subsection, plus one word of its `BLK-TTY-INTERACTIVE` row, which now reads `One recorded TTY session` | D-2 |
| AM-13 | `docs/tasks/L3.md` | a `### Superseded by L6` subsection | — |
| AM-14 | `docs/tasks/L5.md` | a `### Superseded by L6` subsection | — |

**Where the ratification is wider than the operator's answer.** The answer named
three groups — `acpgen/manifest.py`, the seven golden files and the three test
modules. `git show --stat 4891334` also lists `docs/tasks/L2.md`,
`docs/tasks/L3.md` and `docs/tasks/L5.md`, and the commit message states that
`173adf8` touches no task note. Those three notes are therefore ratified as
AM-12…AM-14, under the plan's own rule that a later increment records what it
replaces in the owning note, because ratifying the commit's real file set while
leaving three of its files unratified would reproduce exactly the gap this
amendment closes. Withdrawing them is a one-line edit to the L6 row if the
operator prefers the narrower reading.

### AM-15…AM-16 — the B-1 fix, granted for this branch

**B-1** ([L6 review](../tasks/L6-review.md) §3.1) is a failed §4 criterion on the
reviewed tree: `generate --target odt` published generated Python built from an
unescaped model-supplied name, where `generate --target all` refused the same
name. The sink is `odtgen._docstring()` and `odtgen.FLOW_SOURCE`, which L5
introduced; L6 replicated it in one new artifact class, `bv_dataflow`. The
operator answered **fix now on this branch**. The fix is one change in two
halves, and **it supersedes nothing by removal**: it adds assertions and leaves
every existing one in force.

| Id | Where | Change | Carrier of the evidence |
| --- | --- | --- | --- |
| AM-15 | `acpgen/odtgen.py` — **L5's file** | **Escaped:** `_docstring()` escapes the content of every line it renders — the backslash doubled, the double quote backslashed — so no name and no note can close the `"""` delimiter or reopen a string literal; control characters and non-ASCII are not escaped there, they are refused downstream by `odtgen._py` and `odtgen._checked`. **Refused:** every source view name reaching a generated ODT artifact — the `FLOW_SOURCE` docstring line and the `SOURCE` constant of a data flow, `SOURCE_ENTITIES` of `odt/entities.py` — passes `rules.reject` before it is interpolated; `FLOW_SOURCE` is a format string and escapes nothing itself. The ODT phase therefore applies the same identifier refusal as the SQL phases before publishing anything, so the §4 hostile shapes exit non-zero with `out/` free of files | `tests/test_acpgen_odt.py` as the supersession carrier: new assertions added, no existing assertion removed or relaxed |
| AM-16 | `acpgen/odtgen.py`, **BV section, append-only** | `bv_dataflow()` and `_bv_source()` are guarded the same way, so the Business Vault data flow L6 adds is refused rather than published for a hostile name | the new assertions of `tests/test_acpgen_pit_bridge.py`; its 42 existing tests stay in force |

`acpgen/odtgen.py` **stays L5's file** and the §3 rows follow that ownership:
L5 owns the module and its escaping, L6 owns the BV section it appended and the
guard inside that section. The two halves are sequenced L5 → L6 by the
single-writer rule already recorded in §3, and neither half changes the frozen
`LOAD_RULES` shape, the parser or the manifest layout. The L6 note and
[L5](../tasks/L5.md) still owe their owner the supersession row that
[L6 review](../tasks/L6-review.md) §4 item 2 asks for; this amendment records the
authority, not the delivery.

### AM-17…AM-20 — the three register rows, and the fourth hit

Before this amendment, `grep -nE '(BLK|NT)-[A-Za-z0-9-]+.*[Pp]ass' docs/plans/acpgen-rebuild-plan.md`
matched three lines of this document — 61, 132 and 133 — so R1 could not satisfy
its own `Done when` and [L6](../tasks/L6.md) recorded the gap as `ESC-L6-2`. The
three rows are reworded, their meaning unchanged, and the fourth hit belongs to
a document this plan does not own.

| Id | Row | Before | After | Meaning kept |
| --- | --- | --- | --- | --- |
| AM-17 | B-L1b, §3 | the row joined `BLK-15.1-live` with the audit's completion word on one line | the real query path is recorded **as the block code** `BLK-15.1-live`, **never as a result** | the live path is a block code, not a result — the row never asserts an acquisition |
| AM-18 | `BLK-TTY-INTERACTIVE`, §4 | the reopen cell ended with the audit's completion word instead of `session` | `One recorded TTY session, driven by a human` | one manual TTY session, as `L2.md` already words it |
| AM-19 | `BLK-WEB-RENDER`, §4 | the reopen cell ended with the audit's completion word instead of `review` | `A browser and an assistive-technology review` | a browser and an assistive-technology review |
| AM-20 | `docs/tasks/S1.md:48`, row `S1-18` | the fourth and last hit of the same command over `docs/` | was reworded by the documentalist in the same documentation step — its provenance note in `S1.md` records the reword — meaning unchanged; **this document does not edit that file** | the Part A `Status` row and the §12 banner statement, unchanged |

After AM-17, AM-18 and AM-19 the command above returned nothing for this
document, and AM-20 having landed it now returns nothing over `docs/` either,
which is the state `S1.md` records. §4's rule stands as written: no line may
join a `BLK-*` or `NT-*` code with the word the audit looks for, and neither
register counts as coverage.

### AM-21 — the approval state

The operator approved the reviewed revision v3 through the orchestration console
on **2026-12-05**, and approved this amendment — revision v4 — in the same
console. The approval **confirms** plan decisions **PD-1** (no scripted
interactive CLI option; the menu is exercised through an injected `answers=`
iterator) and **PD-2** (OD-2 b is read as authorizing S1 to write the `Host`
allowlist, per-run token and security headers into §20) exactly as §7 records
them; it does not overrule either, and it does not convert PD-1 or PD-2 into
operator decisions. **Revision v3 remains the reviewed text this amendment
modifies**, and revision v4 is the text the §3 task graph and the §4 acceptance
checks are executed against. The Blocked and Not-Tested registers of §4 are
neither closed nor renumbered by this amendment, and this document reports no
task as complete.

This amendment changes no code and no other document: it ratifies a file set that
is already committed, it grants a fix that L5 and L6 carry in their own rows, and
it rewords three rows of this plan. The fourth hit of the §4 audit,
`docs/tasks/S1.md:48`, was reworded by the documentalist in the same documentation
step and by that role alone, so the command over `docs/` returns nothing.
