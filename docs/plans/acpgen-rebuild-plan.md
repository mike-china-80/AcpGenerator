# Proposed plan — spec/acpgen.spec (Part A v1.11 + Part B v2.2.1/v2.3 amendments)

| Key | Value |
| --- | --- |
| Status | **Revised after plan-review — awaiting operator approval.** No implementation authorized. |
| Revision | v2 (reviewed). v1 was committed as `d3b51f7`; v2 reconciles two review waves, five consultations, eleven blocking corrections. |
| Request | `spec/acpgen.spec` (operator request; the spec is the request and defines its scope) |
| Worktree | `/mnt/c/DEV/AcpGenerator`, branch `main`, `HEAD` `d3b51f7` — **worktree is dirty, see §10 OD-12** |
| Prepared by | Primary thread dispatching the Project Lead's assignments (the Team Lead reports nested delegation unavailable, so every assignment was dispatched from this thread as a generic subagent with role ID, worktree, scope and `agents/<id>.md`) |
| Consultations | Planning: 2 waves × 4 roles. Plan-review: wave 1 team_lead, product_designer, tester, developer; wave 2 architect, itso — all read-only, all `approve-with-changes`, **no role unavailable** |
| Predecessor | `docs/plans/acpgen-plan.md` (previous cycle, Part A v1.9 + Part B v2.1; superseded, kept as history) |

## 1. Verified baseline

Facts checked read-only in this worktree and confirmed by the consultations:

- **Part A (orchestration console) is code-complete at `1.11.0`.** All 15 normative files of Part A §4 exist and are tracked; `orchestration/__init__.py:3` carries `__version__ = "1.11.0"`; `--version`, `about_text`, `delivery.spec_release()` exist. All 16 modules byte-compile and import on Python 3.14.7; `python -B -m orchestration --version` prints `python.exe -m orchestration 1.11.0`, exit 0, and writes no state.
- **Part A is untested.** No `tests/` directory exists and none is tracked; `git log --all -- tests` is empty. Part A §12, §16.6, §16.11 and §16.12 test obligations are unsatisfied.
- **Part B (`acpgen`) is 0 % implemented.** No `acpgen/` package, no `metadata/`, no `out/`. `pyproject.toml` nonetheless declares `name = "acpgen"`, `packages.find include = ["acpgen*"]` and the console script `acpgen = "acpgen.cli:app"` — a script that fails at import, while `orchestration/backends.py:175` resolves the same name through `shutil.which`, so the breakage would surface as a misleading "partial effects" warning.
- **The documentation asserts a delivered application.** `CHANGELOG.md`, `docs/tasks/acp1.md`, `acpgen-v2.2.md`, `acpgen-v2.2.1.md`, `docs/releases/v2.2.0.md`, `v2.2.1.md`, `README.md` and `docs/plans/acpgen-plan.md` describe built modules, security tests and "226 passed, 2 skipped". None of it is reproducible: those files, branches and commits are absent from this history. Historical notes even record divergent runner counts ("unittest 180 OK (2 skips), pytest 219 passed").
- **Environment:** `.venv` is CPython 3.14.7 with `pip` only — no `setuptools`, no `pytest`. The repository root is itself a second (pip-only) venv besides `.venv`, which is an anomaly to record, not to fix. `requires-python` is `>=3.11` but only 3.14.7 is executable here.
- **Version identity is ambiguous.** `spec/acpgen.spec` has three `| Version |` rows: line 5 `v2.2.1` (top), line 55 (Part A, corrupted prose in the cell), line 1489 (Part B, bare `2.2.1`). `orchestration/delivery.py:28` `SPEC_VERSION_RE = ^\|\s*Version\s*\|\s*v(\d+\.\d+\.\d+)\s*\|` matches only line 5, so `spec_release()` resolves `v2.2.1` — and would silently return `None` if the `v` were dropped. A stray empty `## 20` heading sits at line 1983.
- **Spec/doc defects:** §19 misquotes §2; `docs/releases/v2.2.1.md:45` misquotes §15.7 as "compliant ACP" instead of "compliant RDV"; 12 references to the merged-away `spec/agent-control-plane.spec` and `spec/acp1.spec` remain in `docs/` and `README.md`; `docs/monitoring.md` still describes the L1 command set.
- **Hygiene:** 15 tracked `orchestration/__pycache__/*.pyc` (currently modified) plus 13 untracked `cpython-311` variants; `.gitignore` lacks `conn.yaml`, `metadata/`, `out/`, `build/`, `__pycache__/`, `.pytest_cache/`, although Part B §13 requires `conn.yaml` to be ignored. `spec/achat-web-cli.spec` carries four unowned injected lines.
- **Branch mismatch:** `AGENTS.md` (lines 128–137), `docs/git-acp-practices.md`, Part A §11.1 and `orchestration/delivery.py` all integrate into `master`; this repository's default branch is `main` and no `master` ref exists, so `deliver` cannot work as written and refuses to run on a dirty tree today.

**Conclusion.** The request reduces to: build Part B L1–L6 as runnable increments, author the missing verification suite for both parts, and reconcile the documentation and spec text with reality — without changing Part A behaviour.

## 2. Scope

### In scope

- **Part B (`acpgen`)** per Part B §5–§12: CLI (`discover`, `select`, `suggest`, `validate`, `generate`, `diff`, `deploy`), metadata snapshot, `acp_model.yaml`, suggestion algorithm, SQL and ODT generation, deployment, DV 2.1 load rules.
- **Verification suite authored from zero** for Part A and Part B, offline with synthetic fixtures, dual-runner by construction.
- **Specification and documentation reconciliation**, plus the task and release notes for this work.
- **Packaging corrections** needed to make anything runnable: dynamic version, entry point, anchored `.gitignore`, `__pycache__` untracking, pytest configuration.
- **The CLI presentation contract** (new Part B §5.2) and its acceptance checks.

### Out of scope

- Any Part A behaviour change beyond the `deliver` branch-resolution defect (task A2). `delivery.spec_release()` and `SPEC_VERSION_RE` stay frozen.
- `acpgen gui` / `/about` **unless** OD-2 keeps it (see §7); Part B §19 GenDatavault GUI is deferred regardless.
- Any Oracle connection, credential handling, or DDL/DML against a source schema by an agent (AGENTS.md "Verification"). Database-backed evidence exists only through the application's own entry points in an approved test environment, and is currently **Blocked**.
- Business Vault beyond PIT/Bridge, information marts, non-Oracle sources (Part B §2).
- Deleting the second venv at the repository root, and repairing the unowned edit in `spec/achat-web-cli.spec` (operator decisions, §10).

## 3. Task order and ownership

Every task runs on its own `task/<id>` branch cut from the integration branch and owns an explicit, enumerated file set; no globs (the v1 glob `tests/test_orchestration*.py` swallowed A2's file). Each task writes **its own** `docs/tasks/<id>.md`, reviewed by the documentalist. Each synchronized commit needs **tester and ITSO approval of the same clean SHA, in independent sessions** — that per-task gate replaces v1's task `X1`. **Author ≠ verifier:** no role verifies a file it authored.

| # | Task | Owner | Depends on | Files owned | Done when |
| --- | --- | --- | --- | --- | --- |
| **S1** | Specification text: mechanical defects, version authority, presentation contract, deps/logging/gui text, `deliver` wording | documentalist (content from analyst, architect, dba, ITSO) | — (parallel; AD-1…AD-9 answered) | `spec/acpgen.spec` | Stray `## 20` gone; §19's §2 misquote fixed; §20 replaced by V1–V6; §4/§5/§5.1/§5.2/§10/§11/§12/§13 amended to the approved text; superseded statements marked, never deleted; `spec_release()` still resolves the intended version |
| **M0** | Documentation truth-up: status banners, dead `spec/*.spec` links repaired with provenance, §15.7 quote, README wheel line, `docs/monitoring.md`, CHANGELOG `[Unreleased]`, `AGENTS.md` branch wording | documentalist | — (parallel; blocks nothing) | existing `docs/**`, `README.md`, `CHANGELOG.md`, `AGENTS.md`, `docs/tasks/M0.md` | The documented `grep` audit list finds no reference to a file, branch, commit or test absent from the tree and no unqualified "passed" claim; historical notes get a provenance line, not rewritten prose; `AGENTS.md` no longer mandates `master` |
| **A1** | Part A regression suite authored from zero: behaviour, static scans, doc-promised guards | **developer** (author); `tester` supplies the acceptance catalogue, the spec→test-id matrix and the independent verification | **—** | `tests/test_orchestration_<module>.py` (enumerated, 12 files, **not** `test_orchestration_delivery.py`), `tests/test_agent_control_plane_*.py`, `tests/support/**` (incl. `staticscan.py`), `tests/fixtures/**` (Part A), `tests/test_suite_size.py`, `docs/tasks/A1.md` | `python -B -m unittest discover -s tests` from the repository root is green on 3.14.7 with **stdlib only**; the suite fails when `--version`, `agents list` purity, the `signal`/`os.kill` holder-set scan or a token invariant is deliberately broken; the anti-vacuity guard passes; the tester's matrix is covered 1:1 |
| **A2** | `deliver` branch resolution — no hard-coded `master` | developer | A1 | `orchestration/delivery.py`, `tests/test_orchestration_delivery.py`, `docs/tasks/A2.md` | Fixture repositories on **both** `main` and `master` prove merge and verification against the actual default branch; no `master` literal in `delivery.py`; `SPEC_VERSION_RE` unchanged and pinned by a test; A1 suite still green |
| **L0** | Packaging gate: dynamic version, frozen full CLI parser, errors/workspace/config/presentation, anchored `.gitignore`, `__pycache__` untrack | developer | A1 | `pyproject.toml`, `.gitignore`, `.gitattributes`, `acpgen/{__init__,__main__,cli,errors,workspace,config,presentation}.py`, `tests/test_acpgen_packaging.py`, index removal of tracked `.pyc`, `docs/tasks/L0.md` | `.venv/Scripts/python.exe -m pip install -e ".[test]"` succeeds; `acpgen --version` and `python -m acpgen --version` both print `acpgen <header version>`, exit 0; `run_acp` finds the entry point; both runners collect one identical item set; `git status --porcelain` empty after a suite run; `git ls-files '*.pyc'` empty |
| **L1a** | Metadata snapshot schema, fixture loader, `select`, the `acp_model.yaml` round-trip writer and structural model — **offline only** | developer | L0 | `acpgen/{snapshot,discovery,yaml_io,model,selection}.py` (fixture path), `tests/fixtures/metadata/**`, `tests/fixtures/models/**`, `tests/test_acpgen_{snapshot,selection,discover_fixture,yaml_io}.py`, `docs/tasks/L1a.md` | §15.1 (fixture level) and §15.2 pass offline; re-running `discover` on one fixture is byte-identical; comments and ordering in `acp_model.yaml` survive a `select` write |
| **L1b** | Live discovery through `oracledb` behind an injectable source — the only database-gated increment | developer | L1a | `acpgen/discovery.py` (live section, append-only), `tests/test_acpgen_discovery_live.py`, `docs/tasks/L1b.md` | Query set and `active_tables` resolution covered by an injected fake connection; the real query path is recorded **Blocked** (`BLK-15.1-live`), never "passed" |
| **L2** | `suggest` scoring with the single `commit(decision)` path, interactive menu, `validate` | developer | L1a | `acpgen/{suggest,validate}.py`, `tests/test_acpgen_{suggest,validate}.py`, `docs/tasks/L2.md` | §15.3–§15.5 pass: `origin: user` never mutated, comments preserved, four coded error classes, exit 1; non-TTY `--interactive` exits 1 having read **zero bytes**; `model.py` not edited |
| **L3** | `generate ddl` + `generate load`, `LOAD_RULES`, control table, artifact manifest with per-artifact `sha256`, atomic writes | developer | L2 | `acpgen/{rules,sqlgen,manifest,generate}.py`, `tests/fixtures/golden/**`, `tests/test_acpgen_generate_{ddl,load}.py`, `docs/tasks/L3.md` | Two runs byte-identical with an exact expected file set; `manifest.json.model_sha256` equals the model bytes' hash; no credential key in `out/`, log, stdout or manifest; `os.replace`-atomic; no `MERGE`, no `SYSDATE`/`SYSTIMESTAMP` in row content; identifiers allowlisted, no partial tree on refusal |
| **L4** | Multi-active, effectivity, record-tracking rules on the shared rule table | developer | L3 | `acpgen/rules.py` (satellite sections, append-only), `acpgen/sqlgen.py` (satellite sections, append-only), `tests/test_acpgen_rules_{multi_active,effectivity,record_tracking}.py`, `tests/fixtures/golden/satellites/**`, `docs/tasks/L4.md` | Set-change, delete/reappearance and re-run idempotency fixtures pass; the `LOAD_RULES` record shape is unchanged from L3 (the cross-generator check moves to L5, where `odtgen` exists) |
| **L5** | `generate odt` + credential-free `deploy --dry-run` + `deploy` behind a lazy `odt_api` seam | developer + product_designer (dry-run wording) | L3, L4 | `acpgen/{odtgen,odt_api,deploy}.py`, `tests/test_acpgen_{odt,deploy_dryrun}.py`, `tests/fixtures/golden/odt/**`, `docs/tasks/L5.md` | Dry-run succeeds in a workspace **with no `conn.yaml`**, builds its ordered plan from `manifest.json` + `out/odt/` and verifies every `sha256`; no `oracledb` import; real deploy runs `sys.executable <path>` with no shell, passes credentials on stdin JSON with an explicit env allowlist, and echoes none; §15.8a verified, §15.8b Blocked |
| **L6** | PIT/Bridge generation and `diff` | developer | L2, L3, **L5** | `acpgen/diff.py`, PIT/Bridge sections of `sqlgen.py`/`odtgen.py` (append-only), `tests/test_acpgen_{pit_bridge,diff}.py`, `tests/fixtures/golden/bv/**`, `docs/tasks/L6.md` | Drift report matches the golden fixture with `+ - ~` **and** a reason word per line, groups in fixed order; clean state `No drift.` exit 0, drift exit 1 with the full report on stdout **before** the exit, misuse exit 2; PIT/Bridge DDL targets the BV schema and emits the snapshot calendar |
| **G1** | `acpgen gui` + `/about` — **cancelled if OD-2 strikes them; delivered only if OD-2 keeps §20 normative** | developer + product_designer + itso | L5, designer review, ITSO threat model | `acpgen/gui.py`, `tests/test_acpgen_gui.py`, `docs/tasks/G1.md` | If kept: `/about` renders name, `__version__` and the constructor line offline; `127.0.0.1` bind only, `Host` allowlist, per-run token, route table exactly `{GET /, GET /about}`, no route reaches `generate`/`deploy`/`discover`, security headers set, `gui.py` the single declared socket exception |
| **R1** | Release document, user guide, CHANGELOG cut | documentalist | M0, S1, all others | `docs/releases/<version>.md`, `docs/acpgen.md`, `CHANGELOG.md`, `docs/README.md`, `docs/tasks/R1.md` | Every `docs/tasks/` claim carries a resolvable SHA; the release doc quotes §15.6–§15.8 verbatim, marks them **Blocked** with codes, owner and reopen condition, and carries the ITSO audit paragraph unchanged |

**Single-writer sequencings** (not "disjoint" in time, so they are serialized, not parallel): `rules.py` and `sqlgen.py` L3 → L4 → L6; `odtgen.py` L5 → L6; `discovery.py` L1a → L1b; `CHANGELOG.md` M0 → R1.

**Wave plan** (writers in a wave are disjoint; M0 and S1 touch no code):

| Wave | Tasks |
| --- | --- |
| 1 | S1 ∥ M0 ∥ A1 |
| 2 | A2 ∥ L0 |
| 3 | L1a |
| 4 | L1b ∥ L2 |
| 5 | L3 |
| 6 | L4 |
| 7 | L5 |
| 8 | L6 |
| 9 | G1 (only if OD-2 keeps it) |
| last | R1 |

### Preview artifacts

`build/` is git-ignored, so a preview is shared as **commit + commands + captured console output**, never as a committed path. Every preview records commands, expected result, observed result and known limits in its task note.

| Preview | Produced by | Content | Commands (offline unless marked) | Not demonstrable |
| --- | --- | --- | --- | --- |
| P1 | L0 | CLI shell: version, help, misuse, refusals | `acpgen --version`, `python -m acpgen --version`, `acpgen -h`, `acpgen bogus`, `acpgen discover --conn ../x.yaml`, `COLUMNS=40/80/200 acpgen -h` hash comparison | the one-time install (needs an index) |
| P2a | L1a | `select` on a committed synthetic snapshot | `cp tests/fixtures/metadata/CDC_VIEW.json metadata/`, `acpgen select --file …`, re-run `discover` byte comparison | interactive console multi-select (TTY), live lineage |
| P2b | L2 | `suggest` / `validate` round-trip | hand-edit comment+order, `acpgen suggest --interactive < keys.txt`, four seeded defects → `acpgen validate` | real TTY key handling, score quality (no ground truth) |
| P3 | L3 | one-table vertical slice `HUB_CUSTOMER` + `SAT_CUSTOMER_CDC` | `acpgen generate --target ddl --out …/run1`, `…/run2`, `diff -r`, header/hash/`LOAD_DTS`/uniqueness read | §15.6 DDL execution, NLS-sensitive hashing |
| P4 | L3 | initial load + micro-batch SQL | `acpgen generate --target load --out …`, read `run_batch.sql` | §15.7 real load, watermark advance, concurrency |
| P5 | L5 | ODT object plan + dry-run | workspace **without** `conn.yaml`: `acpgen deploy --dry-run`, integrity check, sentinel grep | §15.8b real object creation, ODT API capability |
| P6 | L6 | PIT/Bridge DDL + `diff` report | `acpgen generate --target all`, `acpgen diff` clean/mutated/misuse | BV creation and grants, real drift |

## 4. Acceptance checks

**Offline-provable on the task commit:**

- **Version authority:** `test_version_authority` asserts three facts — `orchestration.__version__` equals its literal and `python -m orchestration --version` writes no state; `acpgen.__version__` equals the **first** `Version` row of the spec header stripped of `v`; `pyproject` derives the same value dynamically and `acpgen --version` prints it, exit 0. A fourth assertion pins that only one row matches `SPEC_VERSION_RE` and that `spec_release()` returns it. No test asserts equality between `orchestration.__version__` and the release version.
- **One suite, one tree, by construction:** every test is a `unittest.TestCase` method; no test module imports `pytest`, no fixtures, no markers, no dynamic generation; test modules live directly in `tests/`; `tests/support/__init__.py` exists and helpers are imported as `support.<module>`; `tests/__init__.py` and `tests/conftest.py` **do not exist**. `python -B -m unittest discover -s tests` and `python -B -m pytest -q` run from the repository root collect the **same** module and item set.
- **Anti-vacuity:** `tests/test_suite_size.py` asserts the collected module set equals the on-disk `tests/test_*.py` set, that every collected module yields at least one test, and that the collected count equals a named constant that is bumped in the same commit as any test addition. A deleted, renamed or silently skipped file fails the suite.
- **Packaging:** editable install succeeds in `.venv`; `acpgen --version` matches the header; `run_acp` resolves the entry point; after the suite, `git status --porcelain` is empty, `git ls-files '*.pyc'` is empty, and `.gitignore` covers `/metadata/`, `/out/`, `/build/`, `/conn.yaml`, `/acpgen.log`, `__pycache__/`, `*.pyc`, `.pytest_cache/`, `*.egg-info/` (**anchored**, so nested fixture trees stay tracked).
- **Generation determinism:** two `generate --target all` runs into separate temp roots are byte-identical **and** contain exactly the file set named by `manifest.json`, all non-empty, with `model_sha256` equal to the model bytes' hash; a mutated model differs in at least one file; with the writer patched to raise mid-run, no partial tree is visible.
- **Credentials:** `validate` on four seeded defects prints four coded findings and exits 1; `--conn ../x.yaml`, an absolute path, a drive-relative path, a UNC path and a workspace escape exit non-zero **without opening the file** (probes raise on access); a missing `password_env` exits non-zero without prompting and without echoing; a per-run `secrets.token_hex(16)` sentinel is absent from `out/**`, `manifest.json`, `acpgen.log`, stdout, stderr and any forced traceback.
- **Identifiers:** every identifier entering generated SQL or ODT code matches one allowlist pattern and comes from the snapshot or the model; `X; DROP TABLE`, `A"B`, `A--B`, `{{7*7}}`, an embedded newline and an over-length name exit non-zero and leave `out/` free of files; values are bind variables only.
- **Deploy separation:** `deploy --dry-run` succeeds with `conn.yaml` absent, produces a byte-identical plan from identical inputs, imports no `oracledb`, constructs no ODT client, and refuses a `manifest.json`/artifact `sha256` mismatch with exit 1; real `deploy` runs `sys.executable <path>`, argv list, no shell, stdin JSON payload, explicit child env allowlist, and echoes no credential.
- **Exit codes and posture:** `0/1/2/130`; `diff` 0 clean / 1 drift / 2 misuse; `--interactive` without a TTY prints one error line, exits 1, writes nothing and reads zero stdin bytes; a drift `diff` step is never asserted as `passed` through the console seam.
- **Static scans (AST, set-equality, never text grep):** `orchestration/` imports stdlib only; modules importing `signal` or calling `os.kill` == `{orchestration/control.py}` exactly; zero `socket`/`http`/`ssl`/`urllib.request`/`socketserver` under `orchestration/`; zero under `acpgen/` except `acpgen/gui.py` **only if** OD-2 keeps it; no `shell=True`, `os.system`, `os.popen`, `eval`, `exec`, `pickle`; third-party imports confined to `discovery.py` (`oracledb`), `yaml_io.py` (`ruamel`), `odt_api.py` (ODT client); `out/**` content scanned for credential keys and determinism leaks. Each scan ships a meta-test: a docstring-only fixture yields zero findings, a real import fixture yields at least one.
- **Presentation contract** (new Part B §5.2): results on stdout, `warn:`/`Error:` on stderr, plain ASCII with **no** `0x1B` byte anywhere, byte-identical output under `TERM=dumb`, `NO_COLOR=1` and when piped, no console line over 80 display columns, command output byte-identical at `COLUMNS=80`/`200` and `--help` byte-identical at `COLUMNS=40/80/200` (help width pinned, not probed); one deterministic summary line last; two-decimal scores with a `points of max` denominator plus a `high|medium|low` band word; `ERROR`/`WARN` token in a fixed column with stable codes; `+ - ~` drift markers each with a reason phrase; explicit empty states; `-` for NULL in a documented column; no meaning carried by colour, glyph or position alone.
- **Part A presentation assertions:** `about_text()` returns the three §16.12 lines; `format_agent` matches its pinned shape; `agents_list_text([])` is the same string the GUI uses; `--version` writes no state; statistics and scan behaviours return exactly what the spec letters (a)–(o) demand.

**Blocked — requires an approved Oracle/ODT environment or a POSIX host (recorded, never "passed"):**

| Code | Criterion | Offline substitute accepted |
| --- | --- | --- |
| `BLK-ORACLE-05` | §15.6 DDL runs on an empty schema | DDL text goldens: parses, `(HK, LOAD_DTS)` uniques, NLS-pinned `TO_CHAR`, no `SYSDATE` |
| `BLK-ORACLE-06` | §15.7 initial load + micro-batch yield a compliant RDV | SQL goldens for init/delta, watermark `(CDC_TS, CDC_SCN)`, tie-break, control statements |
| `BLK-ODT-07` | §15.8b objects actually created/updated | §15.8a dry-run plan + integrity verified offline; real creation Blocked |
| `BLK-15.1-live` | live `CDC_view` metadata acquisition | snapshot equals reviewed golden through the fixture path; query set covered by a fake connection |
| `BLK-NLS-HASH` | hash stability under real NLS and column types | expressions textually NLS-pinned; fail-closed on unpinned types |
| `BLK-PIT-BRIDGE` | PIT/Bridge builds | DDL targets `bv_schema`, calendar emitted, ordering hubs→links→sats→PIT/Bridge |
| `BLK-TK-RENDER` | real Tk rendering, `mainloop`, HiDPI | display-guarded smoke skip, model/view equality, `about_text()` purity |
| `BLK-LIVE-PROSCAN` | live process scan as surfaced | injected `scan=` seams and the pure parsers |
| `BLK-ACP-REAL` | real ACP servers | fake server record file: method sequence, refusal classes |
| `BLK-POSIX-MODE-01/02` | `conn.yaml` and `acpgen.log` `0600` | injected `st_mode` enum `{OK, REFUSED_WORLD_READABLE, UNSUPPORTED_PLATFORM}` + `os.open(..., 0o600)` assertion |
| `BLK-POSIX-ACL-03` | POSIX ACL refusal | same enum path; Windows `icacls` explicitly out of scope |
| `BLK-SYMLINK-ESCAPE-04` | symlink escape | exhaustive pure-path containment on Windows-legal inputs + `O_NOFOLLOW` presence |
| `BLK-DEP-AUDIT-08` | dependency vulnerability audit | ITSO audit paragraph quoted verbatim: **NOT EXECUTED** |
| `BLK-SIGINT-130` | real Ctrl-C delivery | in-process `KeyboardInterrupt` into the entry point |
| `BLK-INSTALL` | install/`--version` evidence when an install is refused | `python -m acpgen --version` from the source tree |

The release document reproduces this table, and no note may place a `BLK-*` code and the word "passed" on the same line.

## 5. Data Vault decisions to pin in the spec before L3

Unchanged from the planning step, still owned by `dba_dwh_specialist` content in S1 and by L3/L4 acceptance:

1. `LOAD_DTS` derived deterministically from `CDC_TS`, plus unique constraints `(HK_x, LOAD_DTS)` and `(HK_x, LOAD_DTS, subsequence…)` — without them §10.4's idempotency claim is false.
2. Watermark `(CDC_TS, CDC_SCN)` from one read consistency with `cdc.watermark_overlap_seconds`; committed after every object; control row locked `FOR UPDATE NOWAIT`; `batch_no`/audit columns; operator override for a stale `RUNNING` batch.
3. NLS-safe hash expressions pinned in the rule table; fail-closed on unpinned types; length-bounded concatenation (ORA-01489); `validate` refuses delimiter and null-marker collisions.
4. Effectivity satellites: the "insert-only, no physical `END_DTS`" rule contradicts an interval close — pin one semantics, add `driving_key`, add the snapshot-calendar DDL and the BV DDL/grants.
5. Active/history precedence plus a `(HK, CDC_TS, CDC_SCN)` dedupe before every satellite candidate set; define multi-active set-change detection; pin ghost-record attributes.
6. One pinned read SCN per batch; no staging DDL/DML in the source schema (Oracle GTTs are DDL); `SAMPLE`-capped profiling.
7. Fix the artifact naming drift `RDV_LOAD_CONTROL` versus `ACP_LOAD_CONTROL`, and §11's "parameterized MERGE/INSERT" wording (INSERT-missing).
8. **New:** `deploy --dry-run` reads no credential (architect F, ITSO S1), so §12's dry-run text and §15.8 split into 15.8a (offline) and 15.8b (Blocked).

## 6. Contracts to pin before implementation

| Contract | Where | Content |
| --- | --- | --- |
| Version authority | Part B §20 (V1–V6) | The **first** `Version` row (line 5, `v`-prefixed) is the single release version; Part A and Part B header tables are declared *component* versions; everything derived, nothing duplicated; `delivery.spec_release()`/`SPEC_VERSION_RE` frozen and test-pinned; the stray `## 20` deleted; no test asserts console version == release version |
| Metadata snapshot JSON | Part B §6, §6.1 | `snapshot_version`, `schema`, `objects[]` sorted by `(kind, name)`; per object `name, kind, comment, row_count, columns[], constraints[], unique_indexes[], lineage{active_table, base_tables[], resolution}` |
| `acp_model.yaml` | Part B §8 | ruamel round-trip preserving comments and order, `allow_duplicate_keys=False`, size 1 MiB and depth caps; `origin ∈ {suggested, user}` is the only overwrite guard; exactly two writers exist in the system — `selection.py` and `suggest.commit(decision)` — both through `yaml_io.py` |
| Suggestion result | Part B §9 | `Proposal{table, object_kind, classification, score, max_score, band, signals[], alternatives[], payload}` from one `ScoreWeights` table; bands are fractions of the maximum positive weight sum (≥0.70 high, ≥0.40 medium, else low) and are unit-tested at the edges |
| Load rules | Part B §10.3, §11 | One `LOAD_RULES` record per object kind (`strategy, key_columns, compare, ordering, overlap, sql_template, odt_template`); `sqlgen` and `odtgen` iterate it, neither hardcodes a pattern; the record shape is frozen at L3 |
| Artifact manifest | Part B §11, §12 | `manifest.json = {acpgen_version, model_sha256, objects[{kind, name, artifact, phase, order, sha256}]}`; header `generated by acpgen - do not edit` (ASCII) plus the model hash, **no timestamp**; distinct from the console's *workflow* manifest, which must never be handed the artifact manifest |
| Deployment split | Part B §12 | `--dry-run`: manifest → integrity → ordered plan, no credential, no `oracledb`, no child process; `deploy`: containment → existence → permission → `odt:` present → `password_env` set, then one child with stdin JSON and an env allowlist; `out/odt/*.py` credential-free |
| CLI presentation | Part B §5.2 (new) | Plain ASCII, no `0x1B`, results on stdout, `warn:`/`Error:` on stderr, fixed columns, ASCII `...` truncation, `-` for NULL, deterministic ordering, explicit empty states, one summary line, exit codes `0/1/2/130`, help width pinned at 80, no meaning by colour or glyph alone |
| Identifier allowlist | Part B §11 | One pattern and one `reject()` used by `sqlgen`, `odtgen`, `manifest`; non-conforming identifier exits 1 and emits no SQL; values bind-only |
| Layering | Part A §2 | `orchestration/` imports no `acpgen` and no third-party package; `cli.py` alone owns argument parsing and is frozen after L0; `discovery.py`, `deploy.py`/`odt_api.py` are the only `oracledb`/ODT boundaries, imported lazily; `control.py` is the only module that may signal |

## 7. Decisions required before implementation

Blocking decisions gate L0 and the first preview. Non-blocking ones may be answered in the same reply.

| # | Decision | Options | Recommendation | Blocking |
| --- | --- | --- | --- | --- |
| **OD-1** | Release version identity (four competing numbers today; three `Version` rows) | (a) header → `v2.3.0`, §20 V1–V6, Part A/Part B rows become component versions, `docs/releases/v2.3.0.md` + branch, v2.2.1 docs kept with a *superseded* banner (no tag exists to retract) · (b) keep `v2.2.1`, demote "v2.3" labels to provenance · (c) leave as is | **(a)** — §20 is the newest normative text and the v2.3 content is part of this build; one header line moves and `spec_release()` already resolves it | Yes (L0, R1) |
| **OD-2** | `acpgen gui` / `/about` (§20 normative vs §2 exclusion vs §19 deferral) | (a) strike both; deliver §20 through `--version` and `acpgen about`; amend §5/§19/§20 · (b) keep §20 as written with the full control set · (c) defer by amending §20 | **(a)** — architect, ITSO, analyst and product_designer concur that an unauthenticated loopback page buys a disclosure and CSRF surface for a version string; striking is a **spec amendment you approve**, not a plan omission | Yes (G1, static-scan exception) |
| **OD-3** | §5.1 verbose logging (DSN, user, raw `oracledb.Error`) vs §14 | (a) keep §5.1 · (b) §14 wins: `password_env` **name**, masked user, Oracle error code only, no DSN, no raw driver text; §5.1 amended | **(b)** — ITSO rule 2; §5.1 was an operator-requested diagnostic, so the reduction needs your explicit acknowledgement | Yes (L1b) |
| **OD-4** | Dependency set (declared set: typer, InquirerPy, prompt-toolkit, ruamel, oracledb vs the plan's needs) | (a) as written · (b) minimal: `ruamel.yaml` required, `oracledb` a lazy `db` extra, `pytest` dev-only; argparse, `input()`, plain-ASCII renderer, dataclasses, `string.Template` · (c) hybrid (typer + ruamel) | **(b)** — on 3.14 the full set is one wheel away from uninstallable, `rich` contradicts the ASCII contract, and the interactive libraries defeat the non-TTY guarantee | Yes (L0) |
| **OD-5** | Test runner | (a) two runners, two evidence formats · (b) `unittest.TestCase` only, both commands valid on one tree, `unittest discover` official, pytest optional | **(b)** | No |
| **OD-6** | §15.6–§15.8 status | (a) Blocked with codes, owner and reopen condition, carried as a release limitation · (b) hold the release for an approved environment | **(a)** — an explicit risk acceptance only you can grant | Yes for release |
| **OD-7** | Part A's untested state | (a) include A1 · (b) ship Part A with unproven guardrails | **(a)** | Yes (A1 in scope) |
| **OD-8** | Spec-text authorization: **8a** mechanical (stray `## 20`, §19 misquote, §15.7 "ACP"→"RDV", dead `spec/*.spec` links, CHANGELOG cut) and **8b** normative (OD-1 version, OD-2 gui, OD-3 logging, OD-4 deps, new §5.2, §12 dry-run, §13 `out/` versionability, §10/§11 DBA rules) | (a) authorize both, each edit traceable to its OD · (b) record only | **(a)** — the spec is the generator input; each normative edit is listed so nothing moves silently | 8a no, 8b yes (S1, L3) |
| **OD-9** | `deliver` / branch mismatch (`main` vs `master` in code **and** in `AGENTS.md`, `docs/git-acp-practices.md`, Part A §11.1) | (a) resolve the default branch in code and policy · (b) rename the repository to `master` · (c) separately | **(a)** — smallest diff; `deliver` refuses a dirty tree and cannot merge today | Yes before any `deliver` use |
| **OD-10** | One-time dependency install into `.venv`, and the interpreter claim | (a) authorize `.\\.venv\\Scripts\\python.exe -m pip install -e ".[test]"` after the OD-4 `pyproject` edit; record `-VV`, a committed `requirements.lock`, and the audit paragraph; keep `requires-python >=3.11` with the limitation "3.11–3.13 not executed" · (b) authorize the install **and** narrow to `>=3.14` · (c) no install: prove installability by a temp-dir wheel build and record `BLK-INSTALL` | **(a)** — the install is the only way to evidence the packaging gate; `oracledb` stays out of core so no later task is hostage to a cp314 wheel | Yes (L0) |
| **OD-11** | Author/verifier split and the X1 gate | (a) developer authors A1, tester defines the catalogue and verifies independently, per-task tester+ITSO gate replaces task X1 · (b) tester authors, ITSO verifies | **(a)** — decided under the AGENTS.md independence rule; listed so the owner change is visible | No (informed) |
| **OD-12** | Worktree hygiene before any acceptance run: 15 tracked `.pyc` (modified) + 13 untracked, and four unowned injected lines at the end of `spec/achat-web-cli.spec` | (a) authorize L0 to untrack the `.pyc` and add ignores, and authorize discarding the `spec/achat-web-cli.spec` edit · (b) keep the spec edit and commit it · (c) leave both, accept that the clean-tree gate and any `deliver` are unavailable | **(a)** — `deliver` refuses a dirty worktree, the plan's clean-tree acceptance cannot be proven, and no approval SHA means anything on a dirty tree | Yes (A1, L0) |
| **OD-13** | `diff` drift exit code through the console seam | (a) accept that a drift `diff` step shows `failed` (seam frozen; the report is printed before exit 1) · (b) authorize a seam change to distinguish drift from failure | **(a)** for this release, with §5 stating it | Yes as a statement (L6) |

**Answer format:** one line per decision, e.g. `OD-1 a, OD-2 a, OD-3 b, OD-4 b, OD-5 b, OD-6 a, OD-7 a, OD-8a a, OD-8b a, OD-9 a, OD-10 a, OD-11 a, OD-12 a, OD-13 a`.

## 8. Specialist contributions

### Planning step (recorded, reused — not re-run)

| Role | Contribution |
| --- | --- |
| analyst | Part A "implemented but untested", Part B 0 %; §5.1-versus-§14 conflict; four competing version numbers; `gui` scope conflict; no exit-code contract; §6 lacked an injectable metadata source; M0 documentation truth-up ahead of increments; increment split I0–I7 |
| architect | Module layout; five contracts to pin; the console seam already pinned in `backends.py` and not to change; `pip install -e .` broken; `.gitignore` and `.pyc` cleanup; atomic generation |
| dba_dwh_specialist | Undefined `LOAD_DTS` breaks the idempotency claim; watermark `(CDC_TS, CDC_SCN)`; NLS- and type-dependent hashing; delimiter/null-marker collisions; ESAT insert-only contradiction; missing `driving_key`, snapshot calendar, BV DDL; active/history duplication; multi-active set-change; ghost records; one pinned SCN; `RDV_LOAD_CONTROL`/`ACP_LOAD_CONTROL` drift |
| itso | No executable security evidence although docs claim it; `.gitignore` missing `conn.yaml`; loopback GUI surface; `conn.yaml` mode refusal; `password_env` fail-closed with no echo; `acpgen.log` `0600`; identifier allowlists; `deploy.py` containment; scans extended to `acpgen/*` and `out/` |
| developer | Empty venv makes the 226-passed claim impossible; entry-point failure surfaces as a misleading "partial effects" warning; import-free `acpgen/__init__.py`; only `discover` needs Oracle; L0 gate and L1a/L1b split; dependency tiers; one runner on one tree; one-table golden slice |
| tester | Suite authored from zero; no regression protects `1.11.0`; collection-count discipline; fixtures and fakes; §15.1–§15.5 offline vs §15.6–§15.8 Blocked; static scans as first-class checks; itemised skips; POSIX-mode limits |
| documentalist | Evidence is unreproducible, not stale; §15.7 misquote; eight dead `spec/*.spec` links; CHANGELOG never cut; §20 under-specified with two header tables; no `acpgen` user guide; `docs/monitoring.md` stale; banner wording; task-note templates |
| product_designer | **Design impact: yes for Part B, none for Part A.** Part A carries its GUI rules and needs verification, not redesign; Part B needs a CLI presentation contract, plain ASCII, an injectable stdin menu, the score block, §9.7 wording, one summary line, non-TTY refusal, `+ - ~`, `ERROR` lines; recommended striking the About page |

### Plan-review step — wave 1 (this step)

| Role | Contribution | Verdict |
| --- | --- | --- |
| team_lead | Seven conflicts adjudicated (C1–C7) under its precedence rules; fourteen gaps (P1–P14); task-graph revision adding S1 and dropping X1; eleven decisions OD-1–OD-11; found that §20 is the newest normative text, that only the line-5 `Version` row is machine-resolvable, that `acpgen gui` is not a console step, and that no tag exists to retract | approve-with-changes |
| product_designer | **Scope check: judgement holds, assignment did not.** Presentation appeared only as a global bullet with no owner, file or `Done when`; found that `--help` cannot be byte-identical across `COLUMNS` while argparse probes the width; that §9.7 still mandates a `rich` table D4(b) removes; that §11's header mandates a non-ASCII em dash the ASCII scan would flag; supplied 22 testable presentation criteria, the score block layout, band derivation, the §9.7 menu, and a per-preview hands-on checklist | approve-with-changes |
| tester | Verifiability audit of all §4 checks with vacuity traps; the static-scan check is false against today's tree (`control.py` holds `signal`/`os.kill` legitimately); `pip install -e .` and `pytest` are not offline here; the count guard had no definition; supplied the test tree, fixture/fake inventory, the blocked register with codes, and eight substitute acceptance texts | approve-with-changes |
| developer | Confirmed the ownership collisions and the A1↔L0 cycle; `config.py` must move to L0 or L1b is unbuildable; `yaml_io.py` to L1a and the round-trip model with it; `cli.py` authored once and frozen; `manifest.py` generic with per-artifact hashes; anchored `.gitignore` patterns; exact dynamic-version delta and entry-point fix; executable 3.14 evidence for Part A; preview feasibility per preview | approve-with-changes |

### Plan-review step — wave 2 (focused)

| Role | Contribution | Verdict |
| --- | --- | --- |
| architect | A1 dependency-free and A2 dependent on A1 only, with A2 waved alongside L0; final module map with `presentation.py` as the contract module, `config.py` → L0, `model.py` + `yaml_io.py` → L1a, `atomic_write_text()` → `workspace.py`, `odt_api.py` as the seam, `validate.py` added to L2; `tests/__init__.py` and `tests/conftest.py` deleted, with the four conditions that make one path work for both runners; normative §20 text V1–V6 and the ban on asserting console version == release version; AST set-equality scan table with `control.py` as the only signalling module; confirmed dry-run must not open `conn.yaml` and that this requires §12 reworded and the dry-run wording changed; six missed findings, including the dirty worktree and the unowned `AGENTS.md` branch wording | approve-with-changes |
| itso | Mandatory credential-read matrix per command; dry-run must succeed with `conn.yaml` absent and prove non-access; strike `gui`/`about`, with a twelve-point control set if overruled; AST scan requirements with docstring immunity and a scanner meta-test; installation authorized with `pip freeze` evidence, pinned versions, and the exact "audit NOT EXECUTED" wording; Windows-unverifiable controls as `Simulated`/`Blocked` codes with the substitutes it accepts; twelve additional blocking findings — committed-SHA integrity, hash-verified `out/odt` execution, safe YAML parsing, anchored ignores with a tracked-credential gate, §13 `out/` contradiction, `.pyc` untracking, per-run sentinel, identifier allowlist, `deliver` disabled until A2 | approve-with-changes |

**Coverage:** all eight specialist roles plus the Project Lead contributed in the planning step; six of them were re-consulted in review, and the analyst and dba findings were reused unchanged rather than re-run because no new question reached them. **No required role was unavailable.** Design impact is recorded as: **yes for the Part B CLI presentation contract**; **none for A1** (tests only, no artifact change); **low for A2** (one informational log line, wording preserved apart from the branch name); **yes for G1 only if OD-2 keeps `/about`**.

## 9. Residual risks

- Offline green proves only that fixtures agree with our reading of the spec. Real `CDC_view` metadata, NLS-dependent hashing, DDL on a live schema, initial-load idempotency, ghost records, PIT/Bridge builds and ODT object creation stay unproven (`BLK-ORACLE-05/06`, `BLK-ODT-07`, `BLK-15.1-live`, `BLK-NLS-HASH`, `BLK-PIT-BRIDGE`).
- `suggest` score quality has no ground truth; a confident wrong proposal is the most likely user-visible defect. Mitigated by goldens, not proven.
- The author of the code also authors most of its tests. The tester's independent catalogue, mutation evidence and negative fixtures reduce but do not remove the risk; `BLK-*` codes must never be counted as coverage.
- Interactive flows are TTY-dependent: only the refusal path and an injected stdin menu are provable offline. `BLK-SIGINT-130` covers real interruption.
- Python 3.11–3.13 is declared but not executed; Tk is 9.0 here, not 8.6.
- A green suite can still hide a defect in the spec text itself; every spec amendment in S1 is therefore traceable to a decision id.
- Correcting the release documentation may read as withdrawing delivered work; the banners say "not evidenced in this worktree/history" and superseded content is marked, never deleted.

## 10. What the operator must decide or authorize

1. **Answer OD-1 … OD-13** (§7). Eleven carry a blocking edge: OD-1, OD-2, OD-3, OD-4, OD-6 (release scope), OD-7, OD-8b, OD-9, OD-10, OD-12, OD-13. OD-5, OD-8a and OD-11 are non-blocking.
2. **Authorize the plan** as revised. Implementation, task branches and previews start only after that approval.
3. **Authorize the worktree cleanup** (OD-12): untracking 15 tracked `__pycache__/*.pyc` in L0, and discarding the four unowned injected lines at the end of `spec/achat-web-cli.spec` — a file outside this task's scope, so it is flagged rather than touched.
4. **Authorize the one-time install** (OD-10) or accept `BLK-INSTALL`.
5. Note that **no tag and no `v2.2.1` branch exist**, so the v2.2.1 documentation is marked superseded, not retracted, and that only 3.14.7 is executed here.

No file is modified by this plan beyond this document.
