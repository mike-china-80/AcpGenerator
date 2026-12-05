# L6 — review record (independent acceptance verification and security review)

| Key | Value |
| --- | --- |
| Reviewed commit | `4891334` (`4891334^..4891334`), treated as the working-tree diff; working tree clean |
| Branch / worktree | `task/acpgen-v2.3.0` / `/mnt/c/DEV/AcpGenerator` |
| Contract of record | [rebuild plan v3](../plans/acpgen-rebuild-plan.md) §3 (L6 row), §4, §5 items 4 and 7, §6, §7 OD-13 a; `spec/acpgen.spec` Part B §5, §5.2, §8, §9.3, §9.6, §9.7, §10.2, §10.3, §11, §12, §14, §15.3, §17 |
| Task note under review | [L6](./L6.md) |
| Reviewers | tester (independent acceptance verification), itso (independent security review), primary thread (reconciliation) |
| Mode | read-only. No repository file was created, modified or staged by the reviewers; every scratch workspace was outside the repository. `git status --porcelain` and `git ls-files '*.pyc'` empty after every run |
| Interpreter | `.venv/Scripts/python.exe`, CPython 3.14.7, every invocation with `-B` |

This record carries the two independent contributions and the reconciling
verification. It is not the task note: [L6](./L6.md) stays the Documentalist's
file, and the findings below are for its owner to integrate, and for the release
document of task R1 to carry where indicated.

## 1. Acceptance verification (tester, independent session)

**Verdict: approve.** Every `Done when` clause of plan §3 is reproduced from the
reviewer's own runs.

| # | Criterion | Status | Evidence |
| --- | --- | --- | --- |
| 1 | Full suite, one tree, both runners | Pass | `unittest discover -s tests -p 'test_*.py'` → `Ran 888 tests` / `OK (skipped=11)`; `pytest -q -p no:cacheprovider` → `877 passed, 11 skipped, 26297 subtests passed` |
| 2 | No skip belongs to this task | Pass | 10 skips in `test_achat_*` (POSIX pty, owner-only mode), 1 in `GuiDenylistTests` (deferred to G1). None counts as coverage |
| 3 | 42 + 26 + 19 new tests; `acpgen` tree skip-free | Pass | per-module runs; `discover -p 'test_acpgen*.py'` → `Ran 665 tests … OK`, no skip |
| 4 | Clean `diff`: one line, exit 0, no write | Pass | stdout `No drift.`, stderr empty, workspace byte-identical, **no `acpgen.log`** |
| 5 | Drift: full report, then exit 1, four findings | Pass | exit 1, five stdout lines, byte-identical to `tests/fixtures/golden/bv/drift.txt`, `Drift: 4.` last |
| 6 | Field order marker/object/field/reason | Pass | measured on the observed bytes: columns 1 / 3 / 40 / 51, widths 1 / 36 / 10 / 30 |
| 7 | ASCII, no `0x1B`, ≤ 80 columns | Pass | no ESC byte, all bytes `0x20-0x7E` plus CRLF, longest line 73 columns |
| 8 | Misuse exit 2 | Pass | verbatim `usage:` + `acpgen: error:` pair, stdout empty |
| 9 | Seam records `failed` and the exact line | Pass | in-process with `subprocess.run` replaced: `failed` and `acpgen exited with code 1. Check for partial effects.` byte-identical (67 bytes); exit 1 measured for real in (5) |
| 10 | `orchestration/**` untouched | Pass | `git diff --stat 4891334^ 4891334 -- orchestration/` empty |
| 11 | BV goldens reproduce byte-for-byte, two roots | Pass | `ddl/40_pit_bridge.sql`, `load/PIT_CUSTOMER.sql`, `load/BRG_PRODUCT.sql`, `manifest.json` all `cmp`-identical; `diff -r` of two trees identical |
| 12 | DDL targets `target.bv_schema` | Pass | all qualifiers `BV.`; with `bv_schema: BVX` the group emits `BVX.` nine times, zero `BV.` |
| 13 | Snapshot calendar emitted | Pass | `CREATE TABLE BV.BV_SNAPSHOT_DATES (SNAPSHOT_DTS TIMESTAMP(6) NOT NULL, CONSTRAINT PK_BV_SNAPSHOT_DATES PRIMARY KEY (SNAPSHOT_DTS))` + the parameterized `INSERT … WHERE NOT EXISTS`; the only date literal is the §10.2 ghost |
| 14 | §10.2 columns, ghost rows, no `MERGE`/`SYSDATE`, binds only | Pass | PIT and Bridge column sets read against §10.2; ghost rows present; no `MERGE`/`SYSDATE`/`SYSTIMESTAMP`/`DELETE` outside comments; the only binds are `:snapshot_from_ts`, `:snapshot_to_ts`, `:snapshot_dts` |
| 15 | Manifest: BV objects after RDV, hashes correct | Pass | 20 entries, `pit`/`bridge` at orders 8/9 and 17/18, `model_sha256` equals the model bytes' hash, zero mismatched artifact hashes |
| 16 | `suggest` golden, structural low band, never written | Pass | 13 proposals / 3 blocks / `0 entries written.`; in-process `block_lines()` equals the golden; `0.52 of 1.35 low` = `min(1.10, floor2(0.39 × 1.35))`, `0.52/1.35 = 0.385 < 0.40`; `commit()` and `ViewPlan.bodies()` read no `bridges` key |
| 17 | Allowlist guards the new SQL | Pass | bridge `BRG_X; DROP TABLE` → exit 1, no file published; unknown bridge link → `GENERATE_BRIDGE_LINK`, exit 1 |
| 18 | Determinism, `COLUMNS`/`TERM` independence | Pass | two roots identical; `--help` byte-identical at `COLUMNS=40/80/200`; `diff` byte-identical under `TERM=dumb`, `NO_COLOR=1` and a pipe |
| 19 | Supersessions S-1…S-20 non-weakening | Pass | every replaced assertion and golden read pre/post: counts and kinds widened, the dry-run plan renumbered and reproduced by an independent `deploy --dry-run`. S-14 narrows one assertion — see F-2 |
| 20 | Anti-vacuity | Pass | six mutations in a copy of the tree each produce failures (reason phrase 1, drift exit code 2, calendar bind 4, cap fraction 6, `PENDING_GROUPS` 4, ghost literal 8) |

Tester findings, none blocking: **F-1** `REASON_TABLE_MISSING` (`not a snapshot
table`) has no assertion anywhere; **F-2** `odt/entities.py` names the RDV objects
only while `workflow.py` schedules BV flows, so `deploy` would create no BV data
entity — `BLK-PIT-BRIDGE`'s reopen condition cannot close that half; **F-3**
`suggest._link_chains` grows a chain on any shared hub while `sqlgen.bridge_parts`
requires *adjacent* links, so `(A,B) (B,C) (A,D)` proposes a Bridge that `generate`
refuses; **F-4** the no-BV `odt/workflow.py` change has no golden; **F-5** spec
§17 item 7 ("`BV`, created by the generated DDL") contradicts the code and plan
§5 item 4's "BV DDL/grants" is carried by neither the spec nor the generator;
**F-6** two rows of the note's Verification table merge two runs into one command;
**F-7** part of the oracle derives from the module under test (`_schema_of`,
`BV_KIND_ORDER`, the report widths); **F-8** object and field columns both
truncate, the note claims only the object; **F-9** `ESC-L6-1`/`ESC-L6-2` confirmed
(4 audit hits: plan lines 61, 132, 133 and `S1.md:48`).

## 2. Security review (ITSO, independent session)

**Verdict: approve-with-changes.** No Critical or High finding in the reviewed
scope as assessed; the conditions land in R1 or a follow-up, not in `4891334`.

| Control | Status | Evidence |
| --- | --- | --- |
| `diff` has no write path | Proven | quiet run creates no file, `acpgen.log` absent, workspace byte-identical |
| `acpgen.log` only with `--verbose`, INFO-only | Proven | quiet run writes no log; `--verbose` logs one DEBUG line (`diff schema: <schema>`) and the sink stays empty |
| No credential, DSN or `password_env` value at any verbosity | Proven | sentinel `conn.yaml` and a sentinel env value: absent from stdout, stderr and the log; `oracledb` never imported |
| `SE-1` / §14 not widened | Proven | exactly one new DEBUG record, schema name only; `log.py` and `discovery.py` byte-identical |
| Identifier allowlist gates BV schema and columns | Proven | `bv_schema` rejected; every BV column rejected in `bv_table_columns` |
| Hostile identifiers refused, nothing written | Proven | six hostile shapes on the SQL phases: exit 1, `out/` empty. **The ODT phase is the exception — see §3.1** |
| Values are binds, no clock, no `MERGE` | Proven | the three binds only; `SYSDATE`/`MERGE` appear in comments only |
| No new subprocess/socket/http/eval/pickle | Proven | independent AST scan of parent and new trees: 22 → 23 modules, findings unchanged, network set empty under `acpgen/**` |
| ASCII/no-`0x1B` enforced by construction | Proven | a hostile snapshot (ESC, newline, non-ASCII) makes `diff` fail closed with one `Error:` line and **empty stdout** |
| Path containment | Proven | allowlisted schema before use; absolute, UNC, drive-relative, `..` and a Windows junction all refused |
| No dependency added | Proven | `pyproject.toml`, `requirements.lock`, `.gitignore` untouched; third-party imports unchanged |
| Bridge never written | Proven | `commit()` writes hubs/links/satellites/pits only |
| GUI scan skip not counted | Proven (note) | `GuiDenylistTests` is a declared G1 deferral; the note says a skipped check is not a passed check |

ITSO findings: **F1** model-supplied names are pasted unescaped into generated
module docstrings (medium, non-blocking as assessed because the sink pre-dates
L6); **F2** hub and link names reach `FROM` clauses without their own `reject()`
(low — currently guarded incidentally through the derived `HK_<name>` column);
**F3** exit 1 conflates drift with a refusal whose report could not be rendered
(low — R1 must say so beside the seam quote); **F4** the AST scans do not
set-equality-check `subprocess`, so a new module importing it would not fail a
test (info); **F5** `BLK-DEP-AUDIT-08` remains **NOT EXECUTED** (info, accepted);
**F6** Windows CRLF against LF goldens (info).

## 3. Reconciling verification (primary thread)

Everything the tester reports reproduces here as well: 888 / `OK (skipped=11)`,
877 passed with 11 skipped, the four BV artifacts byte-identical to their
goldens, `Generated 16 files` over a 23-line report, `No drift.` exit 0 with no
`acpgen.log`, the drift report `cmp`-identical to `drift.txt` then exit 1,
misuse exit 2, and the seam line quoted from `orchestration/backends.py:180`
which this commit does not touch. The note's numeric claims are accurate; its
`ESC-L6-1`, `ESC-L6-2` and `LIM-L6-1` disclosures are accurate.

### 3.1 Blocking finding — the ODT phase accepts the plan's own hostile identifier

**B-1. `generate --target odt` writes generated Python from an unescaped name.**
Plan §4 states: *"Every identifier entering generated SQL or ODT code matches one
allowlist pattern and comes from the snapshot or the model; `X; DROP TABLE`,
`A"B`, `A--B`, `{{7*7}}`, an embedded newline and an over-length name exit
non-zero and leave `out/` free of files."* The ODT half of that sentence does not
hold on this tree.

Reproduced here, with the committed Business Vault fixture whose source view is
renamed in **both** `acp_model.yaml` and `metadata/CDC_VIEW.json` (the model
carries exactly `A"B`, the plan's own example):

```text
generate --target all   exit 1, 0 files   Error: a table name is not an allowlisted Oracle identifier: A"B
generate --target odt   exit 0, 13 files  (no refusal, tree published)
```

The published modules carry the name raw inside the module docstring:

```text
out/odt/dataflows/SAT_CUSTOMER_CDC.py:6:Source view A"B.
out/odt/dataflows/RTS_CUSTOMER.py:6:Source view A"B.
out/odt/dataflows/HUB_CUSTOMER.py:6:Source view A"B.
out/odt/dataflows/PIT_CUSTOMER.py:6:Source view A"B.      <- the artifact L6 adds
```

With `CUSTOMER_V""" + print(...) + """` as the view name, `generate --target odt`
still exits 0 and the module **executes the injected statement**: running
`out/odt/dataflows/PIT_CUSTOMER.py` printed the injected payload before the
docstring is even closed, and five published modules carried it
(`HUB_CUSTOMER`, `RTS_CUSTOMER`, `SAT_CUSTOMER_CDC`, `PIT_CUSTOMER`,
`entities.py`). The payload is reachable through the application itself:
`out/odt/deploy.py` loads every data flow with `importlib.util` and
`spec.loader.exec_module`, so a real `deploy` imports these modules before it
deploys anything.

Attribution, stated precisely: the sink is `odtgen._docstring()` and
`odtgen.FLOW_SOURCE.format(table=…)`, which task L5 introduced for the RDV data
flows and `entities.py`; the defect reproduces without L6 on an RDV-only model.
**L6 does not introduce it and does not regress it, but it replicates it in one
new artifact class** (`bv_dataflow`, whose `_bv_source` is a source view name)
and its own tests cannot see it. Both independent reviews under-weighted it: the
tester's criterion 17 exercised the SQL phases only, and the ITSO rated it medium
because the sink pre-dates the commit. Against the plan's own wording it is a
failed acceptance criterion on the reviewed tree, and the failure mode is
arbitrary Python execution in an artifact the tooling imports.

Impact: a model or metadata snapshot whose object name contains a double quote
produces a published tree that refuses to load (`SyntaxError`) or executes code,
in an application whose `deploy` path imports those modules. The trust boundary is
the source schema and `acp_model.yaml`, not a remote attacker, and a real `deploy`
stays Blocked (`BLK-ODT-07`) — which is why this is escalated for a decision
rather than fixed inside the review.

Related, same family, non-blocking: **F-5** above (spec §17 item 7 and plan §5
item 4's "BV DDL/grants"): the generated `40_pit_bridge.sql` creates the BV
*tables* only — no schema, no `GRANT` — while the spec marks assumption 7
"resolved as stated" and the plan asked S1 to pin "the BV DDL/grants". The note's
R1 handoff states the correct behaviour; R1 must not repeat the spec's sentence,
and the grants half should join `ESC-L6-1` as another S1-scope traceability gap.

### 3.2 Governance observations (non-blocking, for ratification)

- **Scope.** The plan's L6 row owns an enumerated file set; the commit also edits
  `acpgen/manifest.py`, seven files under `tests/fixtures/golden/{satellites,odt}`
  and three test modules of L3/L4/L5. Every one is declared in
  [L6](./L6.md) §"Authorized deviations and supersessions" with its reason, its
  S-nn or D-n identifier and an equal-or-stronger justification, and the note
  states plainly that the plan does not grant that authority. Ratifying them is
  the operator's call, not the reviewers'.
- **Delivery.** `task/acpgen-v2.3.0` has no upstream: `4891334` exists only
  locally. `origin/main` (`71d4fa8`) is an ancestor of the branch, so no merge is
  outstanding, but AGENTS.md's "a commit that is not pushed does not exist"
  applies to the task branch.
- **CHANGELOG.** No `[Unreleased]` entry was written, correctly: the plan
  sequences `CHANGELOG.md` M0 → R1 and [L6](./L6.md) carries the proposed entry
  for R1 to cut.
- **Registers.** No `BLK-*` or `NT-*` code is presented as a result anywhere in
  the note, `BLK-PIT-BRIDGE`/`BLK-ORACLE-05`/`BLK-ORACLE-06` carry owner and
  reopen condition, the G1-deferred scan is named as unproven, and the audit
  regex's four remaining hits are disclosed rather than papered over.

## 4. What the task-note owner must integrate

1. The tester and ITSO verdicts above, against `4891334`.
2. **B-1** as a blocking finding with an owner and a register code, plus the
   decision the operator takes on it. If it is fixed rather than recorded, the
   fix belongs to `odtgen.py` (L5's sink) *and* the BV path, and both this note
   and [L5](./L5.md) need a supersession row.
3. **F-2** into `BLK-PIT-BRIDGE`'s reopen condition ("and the BV target entity is
   in the plan"), and `LIM-L6-1` beside that row.
4. **F-5** into the R1 handoff: no "created by the generated DDL", and the
   grants gap under `ESC-L6-1`.
5. **F-3** into `LIM-L6-2` or a new limit: the proposal's chain rule is wider
   than the generator's.
6. **F-1, F-4, F-6, F-7, F-8, ITSO F2/F3/F4/F6** as recorded observations; none
   blocks.
