# Proposed plan — spec/acpgen.spec (Part A v1.11 + Part B v2.2.1/v2.3 amendments)

| Key | Value |
| --- | --- |
| Status | **Proposed — awaiting operator approval.** No implementation authorized. |
| Request | `spec/acpgen.spec` (operator request; the spec is the request and defines its scope) |
| Worktree | `/mnt/c/DEV/AcpGenerator`, branch `main`, `HEAD` `71d4fa8` |
| Prepared by | Primary thread dispatching the Project Lead's assignments (Team Lead reported **nested delegation unavailable**, so every assignment was dispatched from this thread as a generic subagent with role ID, worktree, scope and `agents/<id>.md`) |
| Consultations | 2 successive waves, 4 roles each, in parallel within each wave; all 8 specialist roles consulted, **none unavailable**, all verdicts `approve-with-changes` |
| Predecessor | `docs/plans/acpgen-plan.md` (previous cycle, Part A v1.9 + Part B v2.1; superseded by this document, kept as history) |

## 1. Verified baseline

Facts checked read-only in this worktree, independently confirmed by the specialist consultations:

- **Part A (orchestration console) is code-complete at `1.11.0`.** All 15 normative files of Part A §4 are present and tracked; `orchestration/__init__.py` carries `__version__ = "1.11.0"`, and the §16.12 artifacts exist (`--version`, `about_text`, `delivery.spec_release`).
- **Part A is untested.** There is no `tests/` directory and none is tracked; `git log --all -- tests` is empty. Part A §12, §16.6, §16.11 and §16.12 test obligations are unsatisfied.
- **Part B (`acpgen`) is 0 % implemented.** No `acpgen/` package, no `metadata/`, no `out/`, no tests. `pyproject.toml` nevertheless declares `name = "acpgen"`, `packages.find include = ["acpgen*"]` and the console script `acpgen = "acpgen.cli:app"`, so `pip install -e .` produces a script that fails at import.
- **The documentation asserts a delivered application.** `CHANGELOG.md`, `docs/tasks/acp1.md`, `acpgen-v2.2.md`, `acpgen-v2.2.1.md`, `docs/releases/v2.2.0.md`, `v2.2.1.md`, `README.md` and `docs/plans/acpgen-plan.md` describe built modules, security tests and "226 passed, 2 skipped". None of it is reproducible: those test files, branches and commits do not exist in this history, and the local `.venv` (Python 3.14) has no `pytest`.
- **Environment and hygiene:** empty `.venv` (no declared dependency installed), 15 tracked `orchestration/__pycache__/*.pyc` plus untracked `cpython-311` variants, and `.gitignore` lacks `conn.yaml`, `metadata/`, `out/`, `build/`, `__pycache__/`, although Part B §13 requires `conn.yaml` to be ignored.
- **Branch mismatch:** `AGENTS.md`, `docs/git-acp-practices.md`, spec Part A §11.1 and `orchestration/delivery.py` all integrate into `master`; this repository's default branch is `main` and no `master` ref exists, so `deliver` cannot work as written.

**Conclusion.** The request reduces to: build Part B L1–L6 as runnable increments, author the missing verification suite for both parts, and reconcile the documentation with reality — without changing Part A behaviour.

## 2. Scope

### In scope

- **Part B (`acpgen`)** per Part B §5–§12: CLI (`discover`, `select`, `suggest`, `validate`, `generate`, `diff`, `deploy`), metadata snapshot, `acp_model.yaml`, suggestion algorithm, SQL and ODT generation, deployment, DV 2.1 load rules.
- **Verification suite authored from zero** for Part A and Part B, offline with synthetic fixtures.
- **Documentation reconciliation** and the task/release notes for this work.
- **Packaging corrections** needed to make anything runnable (version single-sourcing, entry point, `.gitignore`, tracked `.pyc` removal).
- **Spec-text corrections** listed in §7, subject to operator authorization (D9).

### Out of scope

- Any behaviour change to Part A beyond the `deliver` branch-name defect (D10) and its tests.
- Part B §19 GenDatavault GUI: deferred per decision D-B, recorded in the spec as such.
- Any Oracle connection, credential handling, or DDL/DML against a source schema by an agent (AGENTS.md "Verification"). Database-backed evidence exists only through the application's own entry points in an approved test environment, and is currently **Blocked**.
- Business Vault beyond PIT/Bridge, information marts, non-Oracle sources (Part B §2).

## 3. Task order and ownership

Every task runs on its own `task/<id>` branch cut from the integration branch, with disjoint file ownership; the tester and ITSO approve the same synchronized commit before integration (AGENTS.md "Task branches and releases"). `build/previews/` holds the preview artifacts.

| # | Task | Owner | Depends on | Files owned (disjoint) | Done when |
| --- | --- | --- | --- | --- | --- |
| M0 | Documentation truth-up: status banners on the notes/releases/plan that assert unreproducible evidence, dead `spec/*.spec` links repaired, §15.7 misquote fixed, README wheel line corrected | documentalist | — | `docs/tasks/*`, `docs/releases/*`, `docs/plans/*`, `README.md`, `docs/README.md`, `CHANGELOG.md` | A link/claim audit finds no reference to a file, branch or commit absent from the tree, and no unqualified "passed" claim |
| A1 | Part A regression suite authored from zero (behaviour + static scans) | tester (spec) + developer (authoring) | M0 | `tests/__init__.py`, `tests/conftest.py`, `tests/test_orchestration*.py`, `tests/test_agent_control_plane_*.py` | The suite is green and fails when `orchestration/` behaviour is deliberately broken (`--version`, `agents list` purity, no-`signal`/`os.kill` scans, token invariants) |
| A2 | `deliver` branch-name defect: resolve the integration branch from the remote instead of hard-coded `master` | developer | A1 | `orchestration/delivery.py`, `tests/test_orchestration_delivery.py` | Delivery merges and verifies against the repository's actual default branch in a fixture repo; no `master` literal remains |
| L0 | Packaging gate: dynamic version from an import-free `acpgen/__init__.py`, entry point, `errors.py`, `workspace.py`, `cli.py` skeleton, `.gitignore`, untrack `.pyc`, `[tool.pytest.ini_options]` | developer | A1 | `pyproject.toml`, `.gitignore`, `.gitattributes`, `acpgen/{__init__,__main__,cli,errors,workspace}.py`, `tests/conftest.py` | Fresh `pip install -e .` in the project venv succeeds; `acpgen --version` prints the spec-header version and exits 0; `git status` stays clean after a suite run |
| L1a | Metadata snapshot schema, fixture loader, `select` (file/glob/exclude and combined) — **offline only** | developer | L0 | `acpgen/{snapshot,selection}.py`, `acpgen/discovery.py` (fixture path), `tests/fixtures/metadata/**` | Part B §15.1 (fixture level) and §15.2 pass offline; re-running `discover` on the same fixture is byte-identical |
| L1b | Live discovery through `oracledb` behind an injectable source — the only database-gated increment | developer | L1a | `acpgen/discovery.py` (live section) | Query set and `active_tables` resolution are covered by an injected fake connection; the real query path is recorded as Blocked until an approved environment exists |
| L2 | `acp_model.yaml` (pydantic model + ruamel round-trip), `suggest` with scoring, interactive validation, `validate` | developer | L1a | `acpgen/{config,model,suggest}.py` | Part B §15.3, §15.4, §15.5 pass: comments and ordering preserved, `origin: user` never mutated, all four §15.5 error classes reported, exit 1 |
| L3 | `generate ddl` + `generate load`, `LOAD_RULES`, control table, `manifest.json`, atomic writes | developer | L2 | `acpgen/{rules,sqlgen,manifest,generate}.py` | Two consecutive `generate --target all` runs are byte-identical; `out/` and `manifest.json` carry no credential keys; writes are `os.replace`-atomic; no `MERGE`, no `SYSDATE`/`SYSTIMESTAMP` in row content |
| L4 | Multi-active, effectivity, record-tracking rules on the shared rule table | developer | L3 | `acpgen/rules.py` (satellite sections), `acpgen/sqlgen.py` (satellite sections) | Fixture set-change, delete/reappearance and re-run idempotency tests pass from the same rule table used by the ODT path |
| L5 | `generate odt` + `deploy --dry-run` + `deploy` behind a lazy ODT adapter | developer | L3, L4 | `acpgen/{odtgen,deploy}.py` | Dry-run lists the ordered object plan offline through a fake client, resolves and contains `deploy.py`, runs `sys.executable <path>` with no shell, echoes no credentials |
| L6 | PIT/Bridge generation and `diff` | developer | L2, L3 | `acpgen/diff.py`, PIT/Bridge sections of `sqlgen.py`/`odtgen.py` | Drift report matches the golden fixture; PIT/Bridge DDL targets the BV schema and emits the snapshot calendar |
| G1 | `acpgen gui` + `/about` — **only if decision D2 keeps it** | developer + product_designer | L5, D2 | `acpgen/gui.py`, GUI tests | `/about` renders version and constructor offline; the listener binds `127.0.0.1` only; no route reaches `generate`/`deploy` |
| R1 | Release document, user guide, CHANGELOG cut | documentalist | all tasks | `docs/releases/<version>.md`, `docs/acpgen.md`, `CHANGELOG.md`, `docs/README.md` | Every `docs/tasks/` claim carries a resolvable SHA; the release doc quotes §15.6–§15.8 verbatim and marks them **Blocked** |
| X1 | Independent verification of each synchronized commit | tester + ITSO | each task | task-note evidence only | Both roles approve the same commit SHA; ITSO findings closed or explicitly accepted by the operator |

### Preview artifacts

| Preview | Content | Where | First useful for |
| --- | --- | --- | --- |
| P1 | `acpgen --version`, `-h`, `--verbose` in both positions, `--conn` refusal | `build/previews/p1-cli/` | Proving install, entry point and exit-code discipline |
| P2 | `select --file` then `validate` on a committed synthetic snapshot | `build/previews/p2-model/` | Hand-editing `acp_model.yaml` without a database |
| P3 | `generate --target ddl` for one vertical slice (`HUB_CUSTOMER` + `SAT_CUSTOMER_CDC`) | `build/previews/p3-ddl/` | Reviewing hash expressions, `LOAD_DTS` and unique constraints as text |
| P4 | `generate load` initial load + micro-batch SQL | `build/previews/p4-load/` | Reviewing watermark and tie-break rules |
| P5 | `generate odt` + `deploy --dry-run` | `build/previews/p5-odt/` | Reviewing the ODT object plan with no instance |
| P6 | PIT/Bridge DDL and `diff` report | `build/previews/p6-pit/` | Reviewing BV placement and drift output |

The P3 one-table slice is deliberate: it forces the DBA findings (`LOAD_DTS`, NLS-pinned `TO_CHAR`, `(HK, LOAD_DTS)` uniqueness) into reviewable text before the general rule set exists.

## 4. Acceptance checks

**Offline-provable (must pass on the task commit):**

- `pip install -e .` succeeds; `acpgen --version` prints the spec-header version, exit 0; `acpgen.__version__` equals the header (test-enforced, Part B §20).
- One suite, one tree: `python -B -m unittest discover -s tests` and `pytest -q` both green on the same files, with a minimum collected-count assertion so "no tests ran" cannot read as success.
- Two `generate` runs into separate temp trees diff empty; `manifest.json` carries the model hash; `out/`, `acpgen.log`, `--dry-run` stdout and the manifest contain no credential key and no planted sentinel value.
- `validate` on four seeded defects prints four findings and exits 1; `--conn ../x.yaml`, an absolute path, a symlink escape and a workspace escape all exit non-zero without opening the file.
- Missing or empty `password_env` exits non-zero without prompting and without echoing the value; stdin is never read in a non-TTY run.
- Injection fixtures (`X; DROP TABLE`, `A"B`, `A--B`, `{{7*7}}`, embedded newline) fail closed with no SQL emitted.
- Behavioural contracts: exit codes `0/1/2/130`; `diff` 0 clean / 1 drift / 2 misuse; `--interactive` without a TTY prints one error line and exits 1 without writing; `validate` aggregates.
- Static scans over `orchestration/*.py`, `acpgen/*.py` and generated `out/`: no `signal`, no `os.kill`, no `socket`/`urllib`/`http`/`ssl` in the console layers, no third-party import in `orchestration/`, no `shell=True` in `deploy`.
- Presentation: all output plain ASCII, no ANSI escape sequences under a TTY, `TERM=dumb` and `NO_COLOR=1`, byte-identical at `COLUMNS=80` and `COLUMNS=200`, explicit empty states, no meaning conveyed by colour alone.
- Console integration: a fake `acpgen` on `PATH` yields `passed` on exit 0 and `failed` on non-zero; `gui` is never a console step; no step hangs on a prompt.
- Part A regression: frozen suite green before and after `acpgen` lands; `agents list` purity; `--version` writes no state; delivery resolves the real default branch.

**Blocked — requires an approved Oracle/ODT test environment (recorded, never "passed"):**

- Part B §15.6 (DDL runs on an empty schema), §15.7 (initial load + micro-batch produce a compliant RDV: no duplicates, correct history, idempotent re-run), §15.8 (dry-run then deploy create the expected ODT objects).
- Real `CDC_view` metadata acquisition (§15.1 live path), hash stability under real NLS settings and column types, PIT/Bridge builds, and Part B §17 #3 (ODT API capabilities).
- Non-automatable elsewhere: real Tk rendering and `mainloop`, live process scan, real ACP servers, POSIX modes on Windows.

## 5. Data Vault decisions to pin in the spec before L3

`dba_dwh_specialist` findings that change generated artifacts, to be written into Part B §10/§11 as part of the approved work:

1. `LOAD_DTS` derived deterministically from `CDC_TS` (currently undefined), plus unique constraints `(HK_x, LOAD_DTS)` and `(HK_x, LOAD_DTS, subsequence…)` so an overlapping re-run fails loudly instead of duplicating satellite history — without this, Part B §10.4's idempotency claim is false.
2. Watermark is `(CDC_TS, CDC_SCN)` taken from one read consistency, with `cdc.watermark_overlap_seconds`; committed after every object including PIT/Bridge, control row locked `FOR UPDATE NOWAIT`, `batch_no`/audit columns, operator override for a stale `RUNNING` batch.
3. NLS-safe hash expressions pinned in the rule table (`FXYYYY-MM-DD HH24:MI:SS.FF6`, `TM9` with `NLS_NUMERIC_CHARACTERS`), fail-closed on unpinned types, length-bounded concatenation to avoid ORA-01489, and `validate` refusing delimiter/null-marker collisions.
4. Effectivity satellites: the "insert-only, no physical `END_DTS`" rule contradicts an interval close; pin one semantics, add `driving_key` to `acp_model.yaml`, add the snapshot-calendar DDL to §11, and pin BV DDL/grants.
5. Active/history precedence plus a `(HK, CDC_TS, CDC_SCN)` dedupe before every satellite candidate set; define multi-active set-change detection; pin ghost-record attributes and re-insert idempotency.
6. One pinned read SCN per batch (orphan-link prevention); no staging DDL/DML in the source schema (Oracle GTTs are DDL); `SAMPLE`-capped profiling.
7. Fix the artifact naming drift `RDV_LOAD_CONTROL` versus `ACP_LOAD_CONTROL`, and Part B §11's "parameterized MERGE/INSERT" wording (INSERT-missing).

## 6. Contracts to pin before implementation

| Contract | Where | Content |
| --- | --- | --- |
| Metadata snapshot JSON | Part B §6, §6.1 | `snapshot_version`, `schema`, `objects[]` sorted by `(kind, name)`; per object `name, kind, comment, row_count, columns[], constraints[], unique_indexes[], lineage{active_table, base_tables[], resolution}`; `resolution` distinguishes lineage-derived from configured-with-warning |
| `acp_model.yaml` | Part B §8 | pydantic model plus ruamel round-trip preserving comments and order; `origin ∈ {suggested, user}` is the only overwrite guard |
| Suggestion result | Part B §9 | `Proposal{table, object_kind, classification, score, signals[], alternatives[], payload}` from one `ScoreWeights` table; a single `commit(decision)` write path shared by interactive and file modes |
| Load rules | Part B §10.3, §11 | one `LOAD_RULES` record per object kind (`strategy, key_columns, compare, ordering, overlap, sql_template, odt_template`); `sqlgen` and `odtgen` iterate it, neither hardcodes a pattern |
| Manifest and header | Part B §11, §12 | `manifest.json = {acpgen_version, model_sha256, objects[]}`; header `generated by acpgen — do not edit` plus the model hash, **no timestamp** |
| CLI presentation | Part B §5, Part A §6.4 precedent | plain ASCII, two-space columns, ASCII `...` truncation, `-` for NULL, deterministic ordering, explicit empty states, results on stdout, `warn:`/`Error:` on stderr, exit codes `0/1/2/130` |
| Layering | Part A §2 | `orchestration/` imports no `acpgen` and no third-party package; `cli.py` alone owns argument parsing; `discovery.py`/`deploy.py` are the only `oracledb`/ODT boundaries, imported lazily |

## 7. Decisions required before implementation

| # | Decision | Options | Recommendation |
| --- | --- | --- | --- |
| D1 | Release version identity (four competing numbers today: spec header `2.2.1`, section labels `v2.3`, `pyproject` `0.1.0`, README wheel) | (a) keep `2.2.1`, demote the `v2.3` labels to provenance; (b) bump the header to `2.3.0` so the normative labels and the header agree; (c) leave as is | **(b)** — the normative v2.3 content is part of this build, and Part B §20 makes the header the single source of truth (`acpgen.__version__`, dynamic `pyproject` version, wheel name all derive) |
| D2 | `acpgen gui` scope (Part B §5 lists it, §2 excludes web interfaces, §19 defers it, §20 mandates `/about`) | (a) strike `gui` and `/about` for this release, deliver §20 through `--version` and a new `acpgen about`; (b) implement with `127.0.0.1` bind, `Host` allowlist, per-run token, POST-only mutations, `deploy` unreachable | **(a)** — an About-only page buys a CSRF/DNS-rebinding surface for a version string (ITSO, analyst, product_designer concur) |
| D3 | Part B §5.1 versus §14 logging (DSN, user and raw `oracledb.Error` versus no DSNs or raw driver text) | (a) keep §5.1 as written; (b) §14 wins: log redacted identity plus the Oracle error code only, amending §5.1 | **(b)** — §5.1 was an operator-requested diagnostic, so the text change needs explicit acknowledgement |
| D4 | Dependency set (Part B §4 names `typer`, `questionary`/`InquirerPy`, `rich`, `pydantic`, `jinja2`; `pyproject.toml` declares only some differently; `rich` contradicts the plain-ASCII rule) | (a) declare the §4 set as written; (b) minimal set — `ruamel.yaml` required, `oracledb` as a lazy `db` extra, `pytest` for dev; argparse instead of `typer`, `input()` menu instead of `questionary`, plain-ASCII renderer instead of `rich`, dataclasses instead of `pydantic`, string templates instead of `jinja2`; amend §4 | **(b)** — each drop removes an install, pinning and audit blocker and keeps artifacts deterministic; it requires a §4 amendment |
| D5 | Test runner (Part A §12 `unittest discover` versus Part B §4 `pytest`) | (a) two runners, two evidence formats; (b) `unittest.TestCase` classes only, both commands valid on the same tree, `unittest discover` the official command, pytest optional | **(b)** — Part A is stdlib-only, so unittest is the baseline; pytest collection stays available and a minimum-count assertion guards against a vacuous green |
| D6 | Part B §15.6–§15.8 status | (a) Blocked, carried as an explicit release limitation with owner and follow-up; (b) hold the release until an approved test environment exists | **(a)**, unless the operator can name an approved environment and a date, in which case (b) |
| D7 | Part A's untested state | (a) include task A1 in this work; (b) ship Part A as-is and state that its guardrails are unproven | **(a)** — the spec's own §2/§16.6 guardrail enforcement is unverifiable without it |
| D8 | Does `$version` documentation follow D1 (release doc, release branch, tag)? | (a) `v2.3.0` release doc plus branch; (b) `v2.2.1` addendum | follow D1 |
| D9 | Authorize the spec-text corrections in `spec/acpgen.spec` (stray duplicate `## 20` at line 1983, dead `spec/agent-control-plane.spec`/`spec/acp1.spec` references elsewhere in the docs, the §15.7 quote in `docs/releases/v2.2.1.md`, version labels, §5.1 logging, §4 dependencies, Part B documentation clause) | (a) authorize; (b) leave the spec untouched and record the defects only | **(a)** — the spec is the generator input; leaving known defects in it propagates them |
| D10 | `deliver` branch mismatch: `AGENTS.md`, `docs/git-acp-practices.md`, Part A §11.1 and `orchestration/delivery.py` integrate into `master`; this repository's default branch is `main` with no `master` ref | (a) fix `delivery.py` and the docs to resolve the default branch (task A2); (b) rename the repository branch to `master`; (c) handle separately | **(a)** — smallest diff, and `deliver` is currently broken as written |

## 8. Specialist contributions

Wave 1 (scope-establishing), all read-only, all `approve-with-changes`:

| Role | Contribution |
| --- | --- |
| analyst | Part A "implemented but untested", Part B 0 %; §5.1-versus-§14 conflict; four competing version numbers; `gui` scope conflict; no exit-code contract and undefined `validate`/`diff`/non-TTY behaviour; §6 has no injectable metadata source so §15.1 is not offline-testable; proposed M0 documentation truth-up ahead of any increment; increment split I0–I7 |
| architect | Concrete module layout (`errors`, `workspace`, `config`, `snapshot`, `discovery`, `selection`, `model`, `suggest`, `rules`, `sqlgen`, `odtgen`, `manifest`, `generate`, `deploy`, `diff`, `gui`); five contracts to pin before L2; console seam already pinned in `backends.py` (`ACP_COMMANDS`, `acp_steps`, `run_acp` exit mapping) and must not change; `pip install -e .` broken today; `.gitignore` and tracked `.pyc` cleanup; atomic generation |
| dba_dwh_specialist | Undefined `LOAD_DTS` breaks the idempotency claim; watermark `(CDC_TS, CDC_SCN)` with commit-after-all; NLS- and type-dependent hash normalization; delimiter/null-marker collisions; ESAT insert-only contradiction; missing `driving_key`, snapshot calendar and BV DDL; active/history duplication; multi-active set-change undefined; ghost-record gaps; one pinned read SCN; `RDV_LOAD_CONTROL`/`ACP_LOAD_CONTROL` drift |
| itso | No executable security evidence exists although docs claim it; `.gitignore` missing `conn.yaml`; loopback GUI is a state-changing, credential-adjacent surface with unspecified CSRF/DNS-rebinding defenses; `conn.yaml` mode refusal instead of warning; `password_env` fail-closed with no echo; `acpgen.log` `0600`; identifier allowlists for generated SQL; `deploy.py` containment with no shell; static scans extended to `acpgen/*` and `out/`; sandbox environment allowlist unchanged |

Wave 2 (focused on wave-1 findings), all read-only, all `approve-with-changes`:

| Role | Contribution |
| --- | --- |
| developer | Empty venv means nothing is installed and the 226-passed claim is impossible; entry-point failure would surface as a misleading "partial effects" warning; dynamic version requires an import-free `acpgen/__init__.py`; only `discover` needs Oracle so `snapshot` is the offline seam; **L0 packaging gate** and the **L1a/L1b split**; dependency tiers; disjoint writer groups and the modules that cannot be parallel; one runner on one tree; one-table golden vertical slice as the cheapest early proof of `sqlgen`/`rules` |
| tester | Suite authored from zero; no regression protects `1.11.0`; runner and collection-count discipline; test-tree layout and fixtures (metadata snapshots, fake `acpgen`, fake ODT client, env fixtures); §15.1–§15.5 offline versus §15.6–§15.8 Blocked (and §15.8 dry-run is **not** offline because it reads `odt.*` credentials); static scans as first-class checks; itemise skips; record POSIX-mode limits |
| documentalist | Evidence is unreproducible, not merely stale (cited branch/commit absent); §15.7 misquote ("ACP" for "RDV"); eight dead `spec/*.spec` links; CHANGELOG never cut; §20 is under-specified because the merged spec has two header tables; no `acpgen` user guide; `docs/monitoring.md` still describes the L1 command set; M0 banner wording "not evidenced in this worktree/history"; task-note and release-doc templates with owners |
| product_designer | **Design impact: yes for Part B, none for Part A.** Part A's GUI already carries the v1.9/v1.12 rules, so it needs verification, not redesign. For Part B: promote a CLI presentation contract into the spec; drop `rich`/`questionary` for plain ASCII and an injectable stdin menu; pin the score block (weights as two-decimal scores plus a confidence word band), the §9.7 prompt wording, one deterministic summary line per command, non-TTY refusal, `+ - ~` drift output, `ERROR`-prefixed validate lines, and `would create N / would update M` for dry-run; recommend striking the About-only web page; hands-on preview checklist |

**Coverage:** all eight specialist roles plus the Project Lead contributed; **no required role was unavailable**. `product_designer` had confirmed design impact (Part B console interaction and presentation); Part A required no design change. The Project Lead's reconciliation supplied the task order and the eight operator decisions that this document carries as D1–D8.

These contributions are the source material for the `docs/tasks/<id>.md` notes to be written after approval.

## 9. Residual risks

- Offline green proves only that fixtures agree with our reading of the spec. Real `CDC_view` metadata, NLS-dependent hashing, DDL on a live schema, initial-load/micro-batch idempotency, ghost records, PIT/Bridge builds and ODT object creation stay unproven (Part B §15.6–§15.8 plus much of §10.4).
- `suggest` score quality has no ground truth; a confident wrong proposal is the most likely user-visible defect.
- Test author and code author coincide, so self-fulfilling fixtures are a live risk; mitigate with spec-derived negative cases and reviewed goldens.
- Interactive flows are TTY-dependent and untestable in an unattended run; the plan requires an injectable stdin and a non-TTY refusal so a console step can never hang.
- Dependency resolution and vulnerability scanning are not executable offline; the audit line must record "not executed" rather than implying a pass.
- Correcting the release documentation may read as withdrawing delivered work; the banners must say "not evidenced in this worktree/history".

No file is modified by this plan. On approval, implementation starts with M0 and L0; task notes, previews and the release document follow as described above.
