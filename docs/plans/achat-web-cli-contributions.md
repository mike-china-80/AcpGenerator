# Plan-step contributions — `achat` web-purchase CLI, V1

| Key | Value |
| --- | --- |
| Purpose | The nine read-only specialist contributions of the **plan step** (run `762d8fdd1188`, console step `plan`, attempt 1, phase `dev`), collected in Markdown so the task notes required by AGENTS.md can be written from them after approval. |
| Relation to the other records | [`achat-web-cli-plan.md`](achat-web-cli-plan.md) is the proposed plan (revision v3) that reconciles these findings. [`achat-web-cli-review.md`](achat-web-cli-review.md) holds the contributions of the earlier plan-review pass and the rule bodies this file cites. |
| Base of every measurement | `1aaa4e2e219a3751e59ec72d6fc6ec8a652bed69`, branch `task/acpgen-v2.3.0`, working tree clean, published (0 ahead / 0 behind `origin/task/acpgen-v2.3.0`). |
| Method | Project Lead frame (`team_lead`) then two dispatch waves through generic subagents, each given its role ID, its `agents/<id>.md` path and a scoped assignment: wave 1–2 `spec_specialist`, `itso`, `architect`, `developer`, `dba_dwh_specialist`, `analyst`; wave 3 `tester`, `documentalist`, `product_designer`, focused by the findings of wave 1–2. Nested delegation was unavailable, so the primary thread dispatched the lead's assignment sheet, as AGENTS.md allows. |
| Conformance | Every seat was read-only: no file written, no state-changing command, no database contact. Only `git` reads, `grep`/`sed`/`sha256sum`/`wc`, targeted `unittest` runs and one in-memory `sqlite3` script. |

## 0. Facts every seat re-measured

| Measurement | Command | Value at `1aaa4e2`, clean tree |
| --- | --- | --- |
| Suite | `cd tests && ../.venv/Scripts/python.exe -B -m unittest discover -s . -p "test_*.py" -t .` | `Ran 1419 tests in 57.360s`, `FAILED (failures=1, skipped=11)` |
| Blob-pin module | `… -m unittest test_spec_blob_pin` | `Ran 26 tests`, `FAILED (failures=1)`, **0 skipped** |
| The one failure | `tests/test_spec_blob_pin.py:384` | on-disk **and committed** `5364a72a…`/3251 ≠ pinned `ef668c20…`/3237 |
| Authority | `sha256sum spec/*.spec && wc -l spec/*.spec` | authority `5364a72a…`/3251; monitoring `8140ed22…`/127; request `64d175dc…`/186 |
| Default branch | `git ls-tree -r --name-only origin/main \| wc -l` | `71d4fa8`, 76 files, **0** paths under `achat/`, `tests/`, `acpgen/` |
| State schema | `state.SCHEMA` executed in `:memory:` | tables `{attempts, runs, steps, tokens}`, `USER_VERSION = 1` |
| Ignored artefacts | `.gitignore:14-17` | `*.log`, `.achat-cli/`, `rapport-*.html` — so a `git status` control cannot see them |

## 1. `team_lead` — coordination and reconciliation

Two turns. Assignment sheet `AS-1…AS-9`, wave order, the settled-item list that must not be re-litigated, the rule-6 pre-check of `OD-1…OD-7`, nine material deltas `Δ-1…Δ-9` and reconciliation `C-1…C-4`.

| ID | Finding |
| --- | --- |
| `F-TL-10` | Rule 11 gate is **triggered** (`1aaa4e2` moved `spec/`); no verdict exists at `5364a72a…`/3251. Blocking. |
| `F-TL-11` | Revision v2 is **stale on three measured facts** (`Δ-1`, `Δ-2`, `Δ-4`) and states the opposite of two of them: `§1` claims "the committed blob at HEAD satisfies the pin" (false at HEAD), `§10.6` claims 21 commits ahead (now 0). `§8` must be rewritten, not appended. Blocking. |
| `F-TL-12` | The published branch is red **by construction** until `I0` lands; purchase work must not start on it. Blocking at `I2a`. |
| `F-TL-13` | `D-12`'s pair discipline was broken by the operator commit `1aaa4e2` (14 lines of `spec/` with no re-pin). Record the fact, not blame. |
| `F-TL-14` | The intake clarification loop (`81b1381`) has **no record** for this run. Blocking. |
| `F-TL-15` | The register rule (`918f1cb`) turns the reservations and auto-resolved decisions into a documentation gate item at `I8`; `D-25` alone no longer satisfies it. |
| `F-TL-16` | `OD-7` is reduced: `spec_specialist` can issue a three-document verdict, so the gate is not blocked by ownership. |
| `F-TL-17` | **No seat unavailable** (9/9 delivered). `product_designer` remains required; `spec_specialist` is required twice (framing and gate). |

Rule-6 pre-check, second turn: `Q-1`, `Q-2`, `Q-4` **auto** (rules 4, 9, 4 + `ARCH-05`/`D-02`), `Q-3` **split** — provenance auto, corpus supply operator-owned. `OD-2` is **not poseable as a choice**: AGENTS.md's base rule is unmeetable on `origin/main`, and the architect's final recommendation settles the mechanism (rule 1); what remains is an approval act. Same for `OD-3`. `OD-5` is effectively forced by pinned tests and rule 2.

## 2. `spec_specialist` — specification gate

Gate verdict **WITHHELD** at `5364a72a…`/3251: the committed 14-line clause has no stable ID, no RFC 2119 keyword, a **self-falsifying** `*Check:*` (the check line quotes its own pattern, so `grep -c` prints 2 where it claims 1 — re-measured by the primary thread), names an increment register that Part B does not have (its `## 16. Proposed increments` has no owner, check or status column; Part C has none), and its `Environment` switch has no owner and no change condition.

| Document | sha256 | Lines | Verdict |
| --- | --- | --- | --- |
| `spec/acpgen_and_monitor.spec` | `5364a72a…` | 3251 | **WITHHELD** |
| `spec/monitoring.spec` | `8140ed22…` | 127 | **GRANTED** |
| `spec/achat-web-cli.spec` | `64d175dc…` | 186 | **GRANTED, request scope only** — not normative until `D-10`'s live text lands |

Re-pin triple: `PINNED_COMMIT = 1aaa4e2e219a3751e59ec72d6fc6ec8a652bed69`, `AUTHORITY_SHA256 = 5364a72a04130ef5bc2b8b634e5a5076cb90e215ccceff750123b03f091e9539`, `AUTHORITY_LINE_COUNT = 3251`; `MONITORING_*` unchanged; the anchor does not skip because `1aaa4e2` is published. Parity `14 keywords / 14 R-A items`, `## Part` count 3, `## Part C` count 1, no forbidden word — the parity holds **only because the clause is keyword-free**, i.e. the defect preserves it.

```
F-SS-12 | MUST | Every normative clause of the release authority SHALL live inside a `## Part` span and carry one stable ID of a declared series. | `awk 'NR<66 && /SHALL|MUST/' spec/acpgen_and_monitor.spec | wc -l` → 0
F-SS-13 | MUST | Every `*Check:*` line SHALL produce the result it states on the committed tree. | `grep -c "DEV environment — recommendations after implementation" spec/acpgen_and_monitor.spec` → 1
F-SS-14 | SHALL | A rule that consigns a record SHALL name a container that exists in the part it governs and carries the columns the rule requires. | `sed -n "/^## 16. Proposed increments/,+3p" spec/acpgen_and_monitor.spec | grep -cE "\| Increment \| Content \|.*owner|\| Increment \| Content \|.*status"` → 1
F-SS-15 | MUST | A release-scope switch SHALL state its owner and the condition under which its value changes. | `awk "/^\| Environment/" spec/acpgen_and_monitor.spec` → exactly one row naming an owner and a change condition
F-SS-16 | MUST | A write under `spec/` SHALL land with `PINNED_COMMIT`, `AUTHORITY_SHA256` and `AUTHORITY_LINE_COUNT` naming a commit that exists and carries the new blob. | `python -m pytest tests/test_spec_blob_pin.py -q` → OK
F-SS-17 | SHALL | No clause of the release authority SHALL define a non-blocking class of security finding on the ITSO's behalf. | `grep -c "non-blocking by definition" spec/acpgen_and_monitor.spec` → 0
F-SS-18 | MUST | Every RFC 2119 keyword added to the authority SHALL carry the `R-A` item that owns it, and the parity test SHALL declare that item. | `echo kw=$(grep -oE "MUST NOT|SHALL NOT|SHOULD NOT|MUST|SHALL|SHOULD|MAY" spec/acpgen_and_monitor.spec | wc -l) items=$(grep -oE "\*\*R-A-[0-9][0-9] \(" spec/acpgen_and_monitor.spec | wc -l)` → equal values
```

`F-SPEC-01` still needs four amendments (document constant, `documents_from_disk()` entry, `PREFIXES_BY_DOCUMENT` entry, its own sha/line pair); `1aaa4e2` moved no heading. Measured today: `documents_from_disk()` returns a **fixed two-document dict**, so a third `spec/` document is not auto-pinned. `test_spec_truthup` reads **only** the authority and pins `fed055d` for a historical `tests/` tree, so a new rule in the component document never moves it.

## 3. `itso` — security

Verdict re-issued **WITHHELD** at `5364a72a…`/3251; the `ef668c20…`/3237 verdict is void.

| Question | Ruling |
| --- | --- |
| Does the clause pre-empt rule 7(a)? | **No, and it cannot** — its second sentence preserves `agents/itso.md` §3, and rule 2 bars overriding a finding on schedule or scope grounds. |
| Does it pre-empt rule 8's reservation mechanics? | **Yes, defectively.** Rule 8 states the only carriers in `v2.3.0` are the run's request text and the closure note's per-landing table; the clause invents a third, recorded against no run. |
| Owner, reopen, expiry | Owner delegated per recommendation; **no reopen condition, no expiry**; the only bound is a table toggle that arms or disarms with one edit and no operator gesture. |
| "non-blocking by definition" | Self-referential: names no classifier, no moment, no source set; uses the ITSO's classification while removing the ITSO's act. |
| The clause's own check | Self-refuting, measured: `grep -c` → **2**, claims 1. |
| `BLK-WEB-EGRESS`/`-LLM`/`-PAY`/`-RENDER` | **Pre-implementation** findings; the clause's "raised after the implement pass" scope does not reach them. Not coverable. |

Advisory sources, all UTC 2026-12-06: NVD `REACHED` (`ruamel.yaml` → CVE-2019-20478, CVSS 9.8, declared pin `>=0.18,<0.20` → 0.19.1 not applicable; sole loader `YAML(typ="rt")`), EPSS `REACHED` (0.06889, percentile 0.94236), GitHub Advisories `REACHED` with an evidence gap (landing page only), **OSV, CISA KEV and PSF `UNREACHABLE`**. Three of six reachable, so no live closure can be approved.

```
SEC-PIN-1 | MUST | Any spec clause consigning a security recommendation forward MUST name its accountable owner, its reopen condition, its expiry date and the role classifying it at the DEV verdict, and MUST be recorded through the primary thread as a reservation against the run. | `grep -A12 'DEV environment — recommendations after implementation' spec/acpgen_and_monitor.spec | grep -cE 'Owner:|Reopen condition:|Expires:|classified at the DEV verdict'` → 4
SEC-PIN-2 | MUST NOT | A specification MUST NOT state that an unremediated finding "does not block the delivery" of a release, the gate belonging to the Project Lead with `agents/itso.md` §3 intact. | `grep -c 'does not block the delivery' spec/acpgen_and_monitor.spec` → 0
SEC-PIN-3 | MUST | A consignment MUST be bounded by an explicit dated expiry, never by an environment table row that arms or disarms it without an operator gesture. | `grep -c 'While the .Environment. row above reads' spec/acpgen_and_monitor.spec` → 0
SEC-PIN-4 | MUST | Every `*Check:*` line MUST match text the check line does not itself contain, so no count is satisfied by its own quoting. | `grep -c 'DEV environment — recommendations after implementation' spec/acpgen_and_monitor.spec` → 1
SEC-PRE-1 | MUST NOT | A pre-implementation finding MUST NOT be consigned by a post-implementation clause; it MUST carry its own time-bound reservation with owner and reopen condition before the implement pass. | `grep -cE 'BLK-WEB-(EGRESS|LLM|PAY|RENDER)[^|]*(owner|Owner)[^|]*(reopen|Reopen)' spec/achat-web.spec` → 4
SEC-ADV-1 | MUST | Every security verdict MUST record each consulted advisory source with feed and UTC stamp and MUST be withheld while any source of the minimum set of `agents/itso.md` §1 is unreachable. | `grep -v 'SEC-ADV-1' docs/plans/achat-web-cli-contributions.md | grep -c 'Three of six reachable'` → 1
```

## 4. `architect` — architecture

**Base, FINAL (rule 1):** cut every increment from `1aaa4e2e219a3751e59ec72d6fc6ec8a652bed69`. `origin/main` fails `D-19`'s membership test (0 code paths); porting the monitoring layer is rejected on durability (two divergent copies of `state`/`redact`/`transcripts`, two run-record writers, no single owner); accepting `v2.3.0` first is not closable in this run, because the delivery is NOT ACCEPTED with one blocking code defect, reproduced at HEAD: `orchestration/views.py:249` calls `render(...)` while `:17-20` imports `render_stream` and not `render`.

Conditions: `C1` base proven at cut time and recorded per task note, never re-based, never silently advanced; `C2` the unaccepted landing is a written reservation (`C-1` owner developer, reopen = the pass-6 review; `R-1…R-7` owner documentalist); `C3` purchase increments get their own branches (`task/achat-web-*`); `C4` no purchase criterion may rest on `increment` delta rendering or any `orchestration.*` path; `C5` a later integration merges `origin/<default>` and re-approves the new commit.

`ARCH-06` confirmed with two amendments: `E1` the rule governs **direct** imports only (`record.py:31` itself imports `redact`, `state`, `transcripts`), so a closure reading is unsatisfiable; `E2` the reverse half has no mechanism today (`tests/test_achat_static_scans.py:123` is named for two packages but asserts only `acpgen`), so `achat_web` would pass as a top-level name — the equality belongs in the new sibling scan. `D-06`'s one-module allowance confirmed, strengthened to an **import-set equality in the reverse direction**. `1aaa4e2` invalidates no interface of `D-02`/`D-05`; consequences are `N1` every citation below line 18 shifts by +14 (re-anchor by heading), `N2` the tree is red at HEAD so `I0` re-pins and the gate and ITSO verdict are issued once, after the last `spec/` write, `N3` the clause bounds the ITSO's own verdicting, which is not the architect's dimension.

```
D-19 | MUST | Every purchase increment branch MUST be cut from the published commit 1aaa4e2e219a3751e59ec72d6fc6ec8a652bed69 and MUST record that full SHA before its first commit, and no increment is cut from origin/main, from a later task-branch commit, or from a ported copy of the monitoring layer. | `git merge-base --is-ancestor 1aaa4e2 origin/task/acpgen-v2.3.0 && git ls-tree -r --name-only 1aaa4e2 -- achat tests spec/acpgen_and_monitor.spec | wc -l`
D-12 | MUST | The re-pin pair MUST name the authority blob produced by the last spec/ write of this run, and I0 MUST run the gate and re-issue the ITSO verdict at that blob before any increment is cut. | `cd tests && ../.venv/Scripts/python.exe -B -m unittest test_spec_blob_pin`
ARCH-06 | MUST | achat_web MUST import from the sibling package only the modules achat.monitoring.record, achat.monitoring.state and achat.monitoring.redact, and no module under achat/ may import or name achat_web. | `git grep -c achat_web -- achat | wc -l`
ARCH-11 | MUST | achat_web MUST take redaction from achat.monitoring.redact alone and MUST NOT import anything from orchestration nor define its own secret key set or redaction literal. | `git grep -n 'orchestration' -- achat_web | wc -l`
ARCH-12 | MUST NOT | achat_web MUST NOT call achat.monitoring.redact.safe until the relative import at achat/monitoring/redact.py:150 resolves, and console sanitisation MUST use redact_text. | `../.venv/Scripts/python.exe -c "from achat.monitoring import redact; redact.safe('x')"`
```

`ARCH-11` corrects `D-11`'s source: there is no single key-aware implementation — `orchestration/transcripts.py` derives its key set from the authority text and `achat/monitoring/redact.py` carries the stronger literal set, so the purchase package must use the achat one. `ARCH-12` was re-confirmed by the primary thread: `achat/monitoring/redact.py:150` does `from .presentation import printable` and no `achat/monitoring/presentation.py` exists, so `redact.safe("x")` raises at first call.

## 5. `developer` — implementation feasibility

| Finding | Evidence |
| --- | --- |
| The re-pin is **one file** | `tests/test_spec_blob_pin.py:82-84` (`PINNED_COMMIT`, `AUTHORITY_SHA256`, `AUTHORITY_LINE_COUNT`) plus the stale provenance block `:62-81`; `MONITORING_*` (`:85-86`) stay. No other module reads a blob constant. |
| "No skipped anchor" is achieved | `1aaa4e2` is an ancestor of the re-pin commit, so both commit-anchored tests execute; the module runs `Ran 26 … OK` with 0 skips. |
| Sequencing risk | If `SEC-PIN-1` amends the authority, the blob moves again: the re-pin must land **after** the last authority write, or the commit goes red again. |
| `DEV-01` confirmed | `pyproject.toml:18-20` scripts, `:25-26` `include = ["acpgen*", "achat*"]`; hunk A adds the script key after `:20`, hunk B appends `"achat_web*"`; `tests/test_acpgen_packaging.py:205` asserts only `scripts["acpgen"]`, so nothing reddens. |
| Consequence of "two hunks, one commit" | `tests/test_suite_size.py:28-41,120-133` derives the allowed first-party set from `packages.find.include`, so hunk B is mandatory in the first commit that adds a `tests/` module importing `achat_web` — which forces `achat_web/cli.py` and its `main` into `I2a`. |
| `DEV-04` confirmed with mechanics | `tests/support/staticscan.py:95-112` splits on `.` and keeps the first component, so no existing helper can express a predicate on `urllib.request`; the new module needs its own AST walk plus a positive control. |
| Cost floor, measured | `I0`: 1 file, 0 new modules. `I2a`: 6 files (4 source, 1 test, `pyproject.toml`). `I2b`: 4 files. `I2a`+`I2b`: 6 source modules, 2 test modules, 1 modified file, 0 edits under `achat/`, 0 to existing test modules. |
| Ownership collision to settle | `tests/test_spec_blob_pin.py` is given to `spec_specialist` at `:79` and to "developer + spec_specialist" at `:57`, while `§4` says no file has two writers. |

```
F-DEV-01 | SHALL | The pin constants SHALL name the blob and the line count of the release authority as the re-pin commit carries them, with PINNED_COMMIT set to the most recent commit that wrote spec/acpgen_and_monitor.spec. | `test "$(git show HEAD:spec/acpgen_and_monitor.spec | sha256sum | cut -d' ' -f1)" = "$(grep '^AUTHORITY_SHA256' tests/test_spec_blob_pin.py | cut -d'"' -f2)"`
F-DEV-02 | SHALL | A write under spec/ that follows the re-pin SHALL carry its own re-pin in the same commit, so the last authority write and the last pin write are one commit. | `test "$(git log --format=%H -1 -- spec/acpgen_and_monitor.spec)" = "$(git log --format=%H -1 -- tests/test_spec_blob_pin.py)"`
F-DEV-03 | SHALL | The re-pin constants of tests/test_spec_blob_pin.py SHALL have exactly one writing role in the plan, named by the I0 owner row, so no file has two writers. | `grep -n 'test_spec_blob_pin.py' docs/plans/achat-web-cli-plan.md`
F-DEV-04 | SHALL | The two pyproject.toml hunks SHALL land in the same commit as the first tests/ module that imports achat_web, which requires achat_web/cli.py and its main at I2a. | `python -m unittest discover -s tests -p 'test_suite_size.py'`
F-DEV-05 | SHALL | The achat_web network scan SHALL match the dotted module name urllib.request by walking ast.Import/ast.ImportFrom aliases, never the top-level name returned by absolute_modules(). | `grep -n '"urllib.request"' tests/test_web_static_scans.py`
```

## 6. `dba_dwh_specialist` — data layer

**No impact, no blocking finding.** `1aaa4e2` is `spec/` only; `81b1381` and `918f1cb` touch `AGENTS.md`, `CHANGELOG.md`, `agents/*.md` and `docs/*.md`; `git diff --stat 81b1381^..HEAD -- achat/ orchestration/ acpgen/ tests/` is empty and `git log 8344cc4..HEAD -- achat/` is empty. `state.SCHEMA`, `USER_VERSION`, `SAFE_COMPONENT` and `views.run_state` are untouched; the last `achat/` touch remains `8344cc4`.

Measured correction to record: **SQLite JSON1 is used nowhere** in the shipped code (`grep -rn "json_extract\|json_each\|json_valid\|JSON1"` returns nothing), so the plan's `DBA-07` `json_valid` guard is new plan text, not existing behaviour — the check must create the guard, and must not claim to verify one.

The DEV/consignment clause needs **no** new persisted field: it is per release, recorded in the spec under version control with its own acceptance check, while `runs` is per purchase run; `SCHEMA` has no `ALTER` path and `tests/test_achat_state.py:172` pins that another `user_version` is refused, so a field would be a migration forbidden by settled `D-02`; and the terminal envelope is the costliest place because `record.finish_attempt` re-redacts the serialized payload (settled `DBA-02`). Non-blocking observation: the clause carries no explicit expiry; its bound is "next release" under a `DEV` row, enforced by the release procedure and the re-issued verdict, reaching no table.

## 7. `analyst` — requirements

No intake record exists for this run (no question list, no operator answer), which is blocking under the clarification loop of `81b1381`. Four requirement questions remain open; the lead auto-resolved three and split the fourth — see the plan §6.

| Finding | Verdict |
| --- | --- |
| `ACW-13` carrier `D-20` | **Partly refuted**: `delai_jours`/`avis` exist, but `AC-07`'s oracle is a constant the implementation defines, so field presence is unfalsifiable; the action's **delivery mode** is asserted by no row. |
| `ACW-14` carrier `D-21` | Decision confirmed, **no check**: allowlist enforcement, unknown-source drop and `--sources N` truncation live only in `I3`'s prose preview. |
| `ACW-15` carrier `D-20` | Decision confirmed, **no check** for `--vendeur` post-normalization filtering or the default of 5. |
| `ACW-16` carrier `D-16` | **Partly refuted**: degradation is owned by `AC-08`; canonical dedup, collision resolution and top-N have no row. |
| `ACW-18` carrier `D-20` | **Mislabelled**: the modify path is carried by `AC-09` and `I6a`; its semantics stay open (posed as `Q-4`). |
| Request §14 trace | All six criteria have an owning row; **§14.3 "généré par défaut" is unasserted**, and four rows cite the wrong clause (`AC-11` cites §7.9 for run persistence, `AC-08` cites §7.3-4 for scraping tolerance, `AC-12` cites §12 for a product rule, `AC-13` cites §11 for transport injection). |
| Small increments | `I2a` fails: no runnable command, no user outcome — it is a **contract gate** and must be labelled as one, or absorbed into `I2b`. `I0` and `I1` are gates too. `I5` says "depends on `I4`" in its row and "not independent of `I3`" in the prose: one statement must win. |

```
AW-R-28 | MUST | Each run MUST record its intake clarification loop as a durable artefact under docs/plans/ listing every question, its numbered options and the operator's answer, before any spec or plan artefact is produced. | `test -f docs/plans/achat-web-cli-intake.md && grep -c '^### Q-' docs/plans/achat-web-cli-intake.md`
AW-R-29 | MUST | A run that reaches the criteria step MUST write the static report to the default ./rapport-<timestamp>.html when neither --rapport nor --no-rapport is given, and --no-rapport MUST write none. | `python -m unittest tests.test_web_report.DefaultReportTests`
AW-R-30 | MUST | The offer document's key set MUST be pinned once to the request §10 field list plus the D-20 additions delai_jours, avis and the action's delivery mode, and MUST NOT be verified only against a constant the implementation defines. | `python -m unittest tests.test_web_contract.OfferKeySetTraceTests`
AW-R-31 | MUST | Normalization, canonical deduplication, top-N retention, --vendeur filtering, the --sources default of 5 and the source-plan allowlist MUST each be asserted by a named acceptance check with a planted-violation control, never by an increment's prose preview. | `python -m unittest tests.test_web_normalize tests.test_web_sources`
AW-R-32 | MUST | Any departure from a request clause that no §5 decision and no §6 operator row authorises MUST be raised as an operator question before the plan is submitted. | `grep -cE '^\| \`OD-[0-9]\` \|.*parall' docs/plans/achat-web-cli-plan.md`
AW-R-33 | MUST | Every acceptance check MUST cite the request clause whose behaviour it verifies, and every request acceptance criterion and named request clause MUST carry at least one owning check in a published trace matrix. | `python -m unittest tests.test_web_traceability.RequestTraceMatrixTests`
```

## 8. `tester` — verification

Verdict **WITHHELD**; zero rows are executable at the base because no `achat_web/` and no `tests/test_web_*` exist there. Evidence discipline: the reviewed unit is a commit SHA for test evidence and a blob for spec evidence, every row carries its base and its executing SHA, and any commit change voids every quote.

Row set closed at **twenty** rows: `AC-01…AC-13` amended as below, plus `AC-14…AC-20` for the missing coverage.

| Rows | Defect at this base, and its correction |
| --- | --- |
| `AC-01`, `AC-09` | Keep, with `Base`/`Executed at` added; `AC-01` must assert `offers ≥ 1` so rc 0 is not an empty run; `AC-09`'s collision control plants `EXIT_CONFIRM = EXIT_USAGE = 2`. |
| `AC-02` | Multiset equality passes on an empty list: assert `offers ≥ 1` first. |
| `AC-03` | The "ambient `now()`" control is unfalsifiable as written (control = a renderer interpolating `datetime.now()` must redden); default generation moves to `AC-14`. |
| `AC-04` | Reverse-order control cannot catch a missing third key: add a tie on `score_milli` and `prix_cents` so `offre_id` decides. |
| `AC-05` | The accepted half is PTY-only: split it, refusal over a pipe offline, accepted half recorded **unverified**; control plants `finish_attempt` before `pay`. |
| `AC-06` | "Working tree unchanged" **cannot fail** (`rapport-*.html` and `.achat-cli/` are ignored): replace with a digest-compared filesystem snapshot. |
| `AC-07` | The 80-column control cannot fail, because `presentation.wrap` gives every line the same indent (re-verified: `index == 0` ternary is a no-op): `achat_web` owns its renderer and the check asserts ≤ 80 at 80/120/200 columns. |
| `AC-08` | Wrong clause: cite §4 "Tolérance au scraping" and §7.4; the control also rejects and counts one unparseable price. |
| `AC-10` | Vacuous at base (nothing to scan) and the console half would call `redact.safe`, which raises: assert ≥ 1 artefact scanned, and sanitise with `redact_text`. |
| `AC-11` | Wrong clause (`7.9` is the report step; the rule is §11 "URLs et décisions tracées"), and "schema unchanged" has no baseline: pin a measured fingerprint. |
| `AC-12` | Vacuous on an absent package and wrong clause (§12 binds tests): file-set equality with a non-empty set, AST predicate on `urllib.request`, cited to the `SEC-WEB-1`/`BLK-WEB-EGRESS` reservation. |
| `AC-13` | Wrong clause (§11 is security): cite §12 and §9, and assert the patched attribute existed pre-patch. |

Counts a reviewer must reproduce: suite `Ran 1419`, `1 failure`, `11 skipped`, 57.7 s; pin module `Ran 26`, `1 failure`, **0 skipped**; skips are 6 PTY, 1 Windows mode-zero, 4 POSIX owner-only. `I0` is a precondition of any "`Ran N … OK`" quote and of `AC-12`'s family, not of `AC-01…AC-11` or `AC-13…AC-20` semantics.

```
TST-12 | MUST | Every acceptance row SHALL name the reviewed base commit and the increment commit it was executed at, and SHALL be re-executed when that commit changes. | `test "$(grep -cE '^\| `AC-[0-9]{2}`.*1aaa4e2' docs/plans/achat-web-cli-plan.md)" -eq 20`
TST-13 | MUST | A re-pin SHALL set PINNED_COMMIT to a commit whose object exists and the pin module SHALL assert zero skips, because the two anchor tests do not skip here (26 ran, 0 skipped). | `cd tests && ../.venv/Scripts/python.exe -B -m unittest test_spec_blob_pin 2>&1 | tail -3`
TST-14 | MUST | The acceptance row set SHALL be closed at twenty rows, adding the default-report-path, offer-key-set-trace, normalization, dedup, top-N, --vendeur and --sources checks, each with a planted-violation control. | `test "$(grep -cE '^\| .AC-[0-9]{2}. \| [0-9]' docs/plans/achat-web-cli-plan.md)" -eq 20`
TST-15 | MUST NOT | An acceptance row SHALL NOT cite a request clause that does not carry its rule: AC-08, AC-11, AC-12 and AC-13 SHALL be re-cited to §4, §11, §12 and §9 respectively. | `sed -n '/^| .AC-11./p' docs/plans/achat-web-cli-plan.md | grep -q '11'`
TST-16 | MUST | achat_web SHALL own its console renderer and the width check SHALL assert per-line width <= 80 at 80/120/200 columns, because the shipped wrap indents every line identically. | `sed -n '38,40p' achat/presentation.py`
TST-17 | MUST | Console sanitisers in achat_web SHALL call redact_text and SHALL NOT call redact.safe, which raises on the shipped tree. | `.venv/Scripts/python.exe -B -c "from achat.monitoring import redact; redact.safe('x')"`
TST-18 | MUST | The run-state invariance claim SHALL compare against a pinned fingerprint measured at the implementing commit, never against an unnamed baseline. | `.venv/Scripts/python.exe -B -c "import sqlite3;from achat.monitoring import state;d=sqlite3.connect(':memory:');d.executescript(state.SCHEMA);print(sorted(r[0] for r in d.execute('select name from sqlite_master')))"`
TST-19 | MUST NOT | An acceptance control SHALL NOT rely on git status for artefacts that .gitignore hides (rapport-*.html, .achat-cli/); it SHALL diff a filesystem snapshot. | `grep -n 'rapport-\*\.html\|^\.achat-cli/' .gitignore`
TST-20 | MUST | Every skip in a purchase module SHALL be reported as unverified with its reason and SHALL NOT be counted toward the eleven unexplained skips. | `cd tests && ../.venv/Scripts/python.exe -B -m unittest discover -s . -p "test_*.py" -t . 2>&1 | tail -2`
```

## 9. `documentalist` — documentation and release

Documentation verdict **WITHHELD** at `1aaa4e2`. Two new obligations since revision v2: the decisions-and-bypassed-findings register (`918f1cb`), and the fact that `docs/releases/v2.3.0.md`'s security status was granted at a blob the version does not ship.

Register: ten rows `REG-01…REG-10` seeded at `I0`, appended at `I5`/`I6b`/`I7`, copied unchanged into the version document. Eight cells: `ID | Kind | Subject | Determining rule or role | Owner | Reopen condition or expiry (UTC) | Run-state row | Carrier`, identical in both carriers. No `runs` row exists for this request, and `SE-2` residual (3) leaves no machine-readable store, so the run-state cell reads `no-run-row (SE-2 residual 3)` until the intake artefact creates one — a register must never cite a row that does not exist.

`docs/releases/v2.3.0.md`: a **correction of fact** may rewrite the `Authority` and `Security status` rows to the pair `ef668c20…/3237@5ce5d71 → 5364a72a…/3251@1aaa4e2`, record the verdict as **void with a re-issue owed**, and retract the sentence that the later commits did not move the blob (`git diff --name-only 5ce5d71..1aaa4e2 -- spec/` names the authority). It may **not** change row 5 `Version` (`tests/test_release_docs.py:137`), the `SE-1`/`SE-2` tables, the `NOT ACCEPTED` review record, the earlier verdict's presence, or add any capability. Sweep: `ef668c20` appears **65** times in 6 carriers, each survivor staying a `from → to` pair, a command-anchored value or a dated record. The correction lands on `task/acpgen-v2.3.0`, before any `v2.3.0` branch or tag.

`OD-4` remains operator-owned because a documentalist recommendation is not one of rule 6's endorsements; option (b) is void by release-document discipline, so the live question is the number. The version document then owes the authority `Version` row in one commit with the re-pin triple, the five `v2.3.0` literals moved (`test_acpgen_packaging.py:42`, `test_orchestration_delivery.py:34`, `test_orchestration_phase_migration.py:305`, `test_spec_authority.py:129`, `test_release_docs.py:33,137`), the register, a corrected security status, per-`AC` evidence and known limits.

```
DOC-01 | MUST | Every task note and the version document MUST carry the decisions-and-bypassed-findings register with an identical row set in both carriers. | `diff <(grep -oE 'REG-[0-9]{2}' docs/tasks/achat-web-cli.md | sort -u) <(grep -oE 'REG-[0-9]{2}' docs/releases/v2.4.0.md | sort -u) | wc -l` → 0
DOC-02 | MUST | Each register row MUST carry the eight declared cells and MUST cite either a runs row or the literal no-run-row (SE-2 residual 3). | `awk -F'|' '/^\| \`REG-[0-9][0-9]\`/{if (NF!=10) n++} END{print n+0}' docs/tasks/achat-web-cli.md` → 0
DOC-03 | MUST | Every task note MUST state the run phase and its provenance before any other measurement. | `grep -c 'phase_source' docs/tasks/achat-web-cli-i0.md` → 1
DOC-04 | MUST | The release document MUST cite the authority pair it ships and MUST keep a superseded pair only as a from → to record. | `grep -E '^\| (Authority|Security status) ' docs/releases/v2.3.0.md | grep -c '5364a72a'` → 2
DOC-05 | MUST | A release document MUST NOT state a security verdict as granted at a blob it does not ship, and a moved blob MUST be recorded as void with the re-issue owed. | `grep -E '^\| Security status ' docs/releases/v2.3.0.md | grep -c 'void'` → 1
DOC-06 | MUST | A curated version document MUST NOT gain a capability, an increment or a purchase clause, and MUST be corrected only as a correction of fact. | `git grep -c 'achat-web' -- docs/releases/v2.3.0.md` → 0
DOC-07 | MUST | A run MUST have one intake artefact carrying the framing, every question with its multiple-choice options and operator answer, and the analyst's closure statement. | `grep -c 'no open question' docs/tasks/achat-web-cli-intake.md` → 1
DOC-08 | MUST | The report home MUST be worded identically in the guide, the monitoring reference and the release document, and .achat-cli/reports/ MUST never be created. | `git grep -c 'will be its only writer' -- docs/achat-monitoring.md` → 0
DOC-09 | MUST | Every new documentation artefact MUST gain a row in the documentation index, with a planted-violation control proving the check can fail. | `grep -c 'achat-monitoring.md' docs/README.md` → 1
DOC-10 | MUST | spec/achat-web.spec MUST be policed by a sibling test asserting one RFC 2119 keyword, one stable ID and one *Check:* command per rule. | `cd tests && ../.venv/Scripts/python.exe -B -m unittest test_achat_web_spec` → OK
```

## 10. `product_designer` — user interface

Required, not advisory: the request has a terminal dialogue with two safety gates **and** a visual deliverable. Verdict: the `D-ACHAT-11` obligation survives in substance but its carriers are not writable today and one requirement is uncovered.

Carrier defects: `build/previews/` is **gitignored** (`.gitignore:23`), so a preview cannot be the committed artefact; `VERIFY` the inventory is a closed equality of 16 names, so new rows redden unless the test grows them; `CONSOLE_MODULES` and `SURFACE_ERROR_CODE_RE` are closed over `acpgen`, so purchase refusals are unchecked; `CHECKLIST_PAGE` is a single constant, so a second checklist page escapes every check; `docs/design/review.md` is pinned to `0794e92`/2907, so the purchase review needs its own page; a page named `README.md` is excluded by name and would dodge the locator rule. The Part C locator still resolves to exactly one heading, so `D-22` holds.

Uncovered requirement: `D-16` renders a report only for a run that reaches analysis, so `echec/sources_down` and `echec/no_match` — two of `§10`'s four statuses and the two failures a user meets first — produce no page, against request §7.9 and §8. Bytes cannot see either design gap that matters here: document and table semantics (`<h1>`, heading order, `th scope`, `lang`, `<title>`) pass `AC-03` while being wrong, and a fixed `width:320px` or `white-space:nowrap` reflows wrongly while staying byte-identical.

```
D-ACHAT-14 | MUST | Every run that ends SHALL render its terminal state, so echec/sources_down and echec/no_match write the report with statut echec and motif_echec, suppressed only by --no-rapport. | `grep -c 'sources_down' build/previews/echec.html` → 1
D-ACHAT-15 | MUST | Each D-ACHAT-11 artefact SHALL name one committed carrier path and one writer in the ownership table, purchase rows SHALL extend the existing inventory, guidelines and checklist pages, and each artefact SHALL be committed before the code it specifies on the same branch. | `cd tests && ../.venv/Scripts/python.exe -B -m unittest test_design_checklist test_design_asbuilt -v`
D-ACHAT-16 | MUST NOT | No I5 acceptance check SHALL claim a rendered measurement: contrast, 200 percent text, 320 px reflow and target size stay blocked (BLK-WEB-RENDER) and the report carries at most a proxy static-CSS row. | `grep -Ec '(width|min-width):\s*[0-9]+px|white-space:\s*nowrap' build/previews/report.html` → 0
```

## 11. Reconciliation

| Subject | Positions | Resolution carried by the plan |
| --- | --- | --- |
| Base | Lead first carried `OD-2` as operator-owned; architect resolved it as final | Rule 1: the architect's final recommendation is followed. `OD-2` is not poseable as a choice; it is an approval act recorded as `auto` |
| Entry point | `OD-3` as an authorisation | Same mechanism: rule 1 settles the mechanism, the operator signs the deviation. Recorded as `auto`, acknowledged at approval |
| The committed clause | `itso`: pre-empts the delivery gate (`SEC-PIN-2`) · `spec_specialist`: unpinnable as written (`F-SS-12…18`) | They agree in effect: the clause is neither reliable nor pinnable. It may not discharge any `BLK-WEB-*` item, and it becomes the single operator question `OD-1` (keep verbatim, or amend to a classified, time-bound, owned consignment) |
| Keyword placement | `spec_specialist`: any keyword added moves `test_spec_truthup` | True only for the authority (measured: the test reads that document alone): a placement constraint, not a blocker. The new rules land in the component document |
| Report on failure | `D-16` limits the report to runs reaching analysis; `product_designer` reads request §7.9/§8 as requiring every terminal state | Rule 3: the design recommendation stands. `D-16` is amended — every terminal state renders, suppressed only by `--no-rapport`; `AC-14` covers the default and `D-ACHAT-14` the failure rendering |
| Redaction source | `D-11` named `orchestration.transcripts` as the single implementation | `ARCH-11` corrects the fact: two implementations exist and the `achat` one is stronger. `D-11` is amended to `achat.monitoring.redact` |
| Sequential sources | `DB-WEB-2` recorded sequential querying as debt | Rule 9 and request §7.3: parallel fetch is in V1 scope and the sequential debt is retired |
| Re-pin ownership | `spec_specialist` owns the constants; the `I0` row named `developer + spec_specialist` | One writer: the re-pin constants are written by `spec_specialist`; `developer` verifies and runs the suite. Recorded in the ownership table |

---

# Revision v4 — the plan step of 2026-12-06

| Key | Value |
| --- | --- |
| Purpose | The nine read-only contributions of the **plan step that folds the operator's five answers** into revision v4 of [`achat-web-cli-plan.md`](achat-web-cli-plan.md). Collected in Markdown so the ten task notes of plan §5 can be written from them after approval. |
| Base of every measurement | `1aaa4e2e219a3751e59ec72d6fc6ec8a652bed69` (= `origin/task/acpgen-v2.3.0`). Tree submitted from `ffcda51…`, 3 commits ahead, docs only, `git status --porcelain` → 0 lines. |
| Answers folded in | `OD-1`(a) amend the consignment clause; `OD-4`(a) open `v2.4.0`; `OD-6`(a) sign four reservations; `OD-7`(a) `AGENTS.md` ownership landing; `OD-8`(b) operator-recorded corpus. |
| Method | Project Lead frame (wave 0), then wave 1 `spec_specialist`, `itso`, `architect`, `analyst`; wave 2 `developer`, `tester`, `dba_dwh_specialist`, focused by wave 1; wave 3 `product_designer`, `documentalist`, focused by waves 1-2. Each child received its role ID, its `agents/<id>.md` path and a scoped assignment, and was told to read `AGENTS.md` first. |
| Conformance | Every seat was read-only: no file written, no branch, no commit, no checkout, no database contact. Only `git` reads, `grep`/`sed`/`awk`/`sha256sum`/`wc`, targeted `unittest` runs and in-memory `sqlite3` scripts. |

## 12. `team_lead` — coordination frame

`TL-01` | MUST | Every measured value SHALL name the commit it was measured at, and SHALL be re-measured when that commit changes; a base SHALL NOT be a commit the plan no longer measures at. *Check:* `echo "head=$(git rev-parse --short HEAD) at1aaa4e2=$(grep -c '1aaa4e2' docs/plans/achat-web-cli-plan.md)"` → measured `at1aaa4e2=33` and `at_head=0` in v3; v4 names `ffcda51…` in its header and in §1 row by row.

`TL-02` | MUST | A plan that amends the authority SHALL enumerate every carrier the amendment moves — the authority text, the `R-A` item set, the `AMENDED_BLOCKS` count and the pin triple — and land them in commits that are green. *Check:* `echo "kw=$(grep -oE 'MUST NOT|SHALL NOT|SHOULD NOT|MUST|SHALL|SHOULD|MAY' spec/acpgen_and_monitor.spec | wc -l) items=$(grep -oE '^\*\*R-A-[0-9][0-9] \(' spec/acpgen_and_monitor.spec | wc -l) range=$(grep -c 'range(1, 15)' tests/test_spec_truthup.py)"` → measured `kw=14 items=14 range=1`.

`TL-03` | MUST NOT | The release `Version` row SHALL NOT move while the preceding line is unaccepted and unpublished, unless the plan records the expiry it triggers and the operator act that replaces it. *Check:* `python -B -c "from orchestration import delivery; print(delivery.spec_release('.'))"` → `v2.3.0`; `git tag | wc -l` → `0`; `git branch --list 'v2*' | wc -l` → `0`. Met by `D-49` + `OD-9`.

`TL-04` | MUST | A reservation identifier SHALL name one subject and one owner across all carriers. *Check:* `grep -n 'BLK-WEB' spec/acpgen_and_monitor.spec` → 3 lines, owner `product_designer` at `:2993`, and `BLK-WEB-RENDER` is a reopen trigger of `SE-1` at `:1097`; `grep -c 'BLK-WEB-RENDER' docs/releases/v2.3.0.md` → 4. Met by `BLK-WEB-RENDER-ACHAT`.

`TL-05` | SHALL | Every file the landing set writes SHALL have exactly one writer, including `AGENTS.md`. *Check:* the v3 ownership table had **0** `AGENTS.md` rows; v4 §5 has one, `developer`, with `documentalist` as prose reviewer.

## 13. `spec_specialist` — the form of the one write

`SS-01` | MUST | A consignment clause MUST carry one stable ID, exactly one RFC 2119 keyword and one acceptance check, and MUST NOT be armed by the `Environment` table row. *Check:* `grep -c 'While the .Environment. row above reads' spec/acpgen_and_monitor.spec` → 0 after hunk A.

`SS-02` | MUST NOT | A counted pattern of an acceptance check MUST NOT appear in the check line that counts it. *Check:* `grep -c 'DEV environment — recommendations after implementation' spec/acpgen_and_monitor.spec` → measured **2** today (the defect `OD-1` names), **1** after hunk A.

`SS-03` | MUST | A release-version move MUST land in its own commit with the accepted risks re-decided at it. *Check:* `grep -c 'Version. row is not .v2.3.0' spec/acpgen_and_monitor.spec` → **2** (`SE-1` at 1097, `SE-2` at 1083) while the `Version` row still reads `v2.3.0`.

`SS-04` | MUST | `PINNED_COMMIT`, `AUTHORITY_SHA256` and `AUTHORITY_LINE_COUNT` MUST name a commit that carries the new blob. *Check:* `git show <PINNED_COMMIT>:spec/acpgen_and_monitor.spec | sha256sum` equals `AUTHORITY_SHA256`; today `git show 5ce5d71:spec/acpgen_and_monitor.spec | sha256sum` → `ef668c20…` ≠ on-disk `5364a72a…`.

`SS-05` | MUST NOT | The authority MUST NOT record a decision the operator has not made. *Check:* `grep -c 'v2\.4\.0\|BLK-WEB-\|OD-[0-9]' spec/acpgen_and_monitor.spec` → 0 before and after `C1`.

Form dissent recorded: the ITSO proposed four keyword-bearing items (`R-A-15`…`R-A-18`); the seat's reading of `tests/test_spec_truthup.py` is that one item with one keyword and one check keeps 15/15/15 while four items would also move `AMENDED_BLOCKS` and the `*Check:*` count. Rule 11 of `agents/team_lead.md` (the specification custodian decides form) resolves it in favour of one item, and the ITSO's content is carried verbatim by the `### 11.3` field vocabulary.

## 14. `itso` — security position

Verdict at `5364a72a…`/3251: **WITHHELD**. Consignable classes from `agents/itso.md` §3: Low; and Medium only where non-exploitability is proven in the reviewed tree. Critical, KEV, High, and any unresolved finding are not consignable; a risk acceptance is not a consignment. Six fields every row carries: classification, owner, expiry (UTC), reopen, evidence, visibility.

`IS-SEC-01` | MUST | The purchase package MUST NOT reach the network: every fetch passes the fixture seam, and a static scan denies `socket`, `socketserver`, `http`, `ssl`, `urllib`, `webbrowser` and any literal `http://`/`https://` outside test data. *Check:* the body is owed — `grep -rn 'SEC-WEB-1'` → 4 hits, all references, no rule body, until `I1` pins it.

`IS-SEC-02` | BLK-WEB-EGRESS | No document may read the fixture path as evidence of egress conformance while `robots.txt`, per-domain throttling and an identifiable UA are unimplemented. *Check:* `grep -l 'BLK-WEB-EGRESS' spec/achat-web.spec docs/releases/v2.4.0.md | wc -l` → 2 (0 today: both carriers absent).

`IS-SEC-03` | BLK-WEB-LLM | Every provider call MUST fail closed without a key; the `mistral` switch may exist only over a recorded transport, and a live call is refused with rc 1 before any state write. *Check:* same shape on `BLK-WEB-LLM` → 2.

`IS-SEC-04` | BLK-WEB-PAY | No payment rail MUST exist; the only authority to act is the literal `pay` typed on a TTY at gate 2, and any bypass is a Critical finding. *Check:* same shape on `BLK-WEB-PAY` → 2.

`IS-SEC-05` | BLK-WEB-RENDER | A rendered measurement MUST NOT be claimed: contrast, 200 % text, 320 px reflow, text spacing, focus visibility, target size, name/role/value and browser-side resolution stay unmeasured until a human pass exists. *Check:* same shape on `BLK-WEB-RENDER-ACHAT` → 2.

`IS-SEC-06` | MUST | Every operator-recorded file MUST be scrubbed before commit of cookies and `Set-Cookie`, session and CSRF values, bearer/basic/api tokens and `Authorization`, personal data, tracking parameters, absolute local paths, e-mail addresses and order identifiers — including in URLs, where a numeric segment of four or more digits becomes `{id}`. *Check:* `grep -rElz 'set-cookie|sessionid|Bearer |Basic |utm_|gclid=|fbclid=|/mnt/c/|C:\\Users|[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}' tests/fixtures/web/operator | wc -l` → 0, with a planted fixture reproducing **8/8** families so the check cannot be vacuously green.

`IS-SEC-07` | MUST | Each file MUST carry one `PROVENANCE.md` row (scheme+host, redacted path, UTC retrieval stamp, recording seat, browser+UA, the verbatim authorisation sentence and its commit, the `robots.txt` note at retrieval, sha256 of the scrubbed bytes, scrubber version, reviewer and review commit), within 12 files / 64 KiB each / 512 KiB total, `text/html` UTF-8 only. *Check:* file count = row count, and `sha256sum -c` clean.

`IS-SEC-08` | MUST | The committer of the corpus MUST NOT be its scrub reviewer: the ITSO reviews the redaction and the `spec_specialist` issues the verdict. *Check:* the `PROVENANCE.md` reviewer cell differs from the recording seat in every row.

`IS-SEC-09` | MUST | The corpus MUST live under `tests/fixtures/web/operator/`, never under `spec/`, `docs/`, `achat/` or `build/`, and the package include stays `["acpgen*","achat*"]`. *Check:* `git ls-files tests/fixtures/web/operator | wc -l` ≥ 1 after `I3b`, and `python -B -m unittest test_acpgen_packaging` OK.

Signability: `BLK-WEB-EGRESS`, `BLK-WEB-PAY` and `BLK-WEB-LLM` are rule-7(b) written reservations on an intermediate version plus `agents/itso.md` §5 approval; only `BLK-WEB-RENDER-ACHAT` is a §3-Low consignment. Calling all four "consigned" would be a rule-8 bypass, and is refused.

Advisory record, mine, UTC 2026-12-06 19:11-19:20: NVD `https://nvd.nist.gov` → **403**; OSV `https://osv.dev` → **200**, queried for `ruamel.yaml` 0.19.1 → `{}`; CISA KEV → **200**, 1814 entries, no `ruamel`, `CVE-2019-20478` absent; GitHub advisories API **200** (list only); EPSS → **301**, not followed; PyPI **200**; PSF not probed. Two sources content-consulted, three reachability-only, one gap: no closure can be approved from it.

## 15. `architect` — architecture, final

`AR-01` | MUST | Every purchase increment branch MUST be cut from `1aaa4e2e219a3751e59ec72d6fc6ec8a652bed69`, named by full SHA and never by `HEAD`. *Check:* `git merge-base --is-ancestor 1aaa4e2e219a3751e59ec72d6fc6ec8a652bed69 origin/task/acpgen-v2.3.0 && echo BASE-OK` → `BASE-OK`; the same for `ffcda51` → rc 1.

`AR-02` | MUST | A run MUST perform at most one write to `spec/acpgen_and_monitor.spec`, and the re-pin commit MUST follow it and name the blob it produced. *Check:* `git log --oneline --no-merges 1aaa4e2..HEAD -- spec/acpgen_and_monitor.spec tests/test_spec_blob_pin.py | wc -l` → 0 today; the branch must show exactly 2, write first.

`AR-03` | MUST | The pin pair MUST be recomputed from the merged authority blob on the integration branch; no increment branch MUST carry a pair a concurrent run superseded. *Check:* on the integration tree, `sha256sum spec/acpgen_and_monitor.spec` equals `AUTHORITY_SHA256` in `tests/test_spec_blob_pin.py`.

`AR-04` | MUST NOT | A component specification or request document under `spec/` MUST NOT carry a `Version` row, and its component cell MUST NOT be a bare version token. *Check:* `grep -cE '^\| *Version\b' spec/achat-web.spec` → 0; `… -m unittest test_spec_authority` OK.

`AR-05` | MUST NOT | A deferred capability MUST NOT land as a dormant module, a standby import or a disabled flag; a reservation is text plus an existing seam. *Check:* `git ls-files achat_web | xargs -r grep -lE 'playwright|httpx|selectolax|mistralai' | wc -l` → 0.

`AR-06` | MUST | Operator-recorded fixtures MUST live outside the canonical path and MUST NOT change any acceptance row's expected value. *Check:* `ls tests/fixtures/web` → `golden`, `operator`, `synthetic`; no `AC-` expected value cites `operator/`.

The five prohibitions the `AGENTS.md` section must state: no `Version` row in a component or request document; no second reader of the release version; nobody but `spec_specialist` writes the pin constants; a component owner never edits the authority; a component spec never defines its own redaction key set.

## 16. `developer` — feasibility

`DV-01`/`DV-02` | MUST | `W1` SHALL NOT be one commit: `PINNED_COMMIT` must name a commit that already carries the blob, so the write's commit cannot name itself and the re-pin SHALL be the next commit; `PINNED_COMMIT` SHALL be that commit's full 40-hex SHA. Naming an unreachable commit **skips** the locator tests and prints `OK`. *Check:* `pinned_blob('deadbeef…')` → `None`; `… -m unittest test_spec_blob_pin` → `Ran 26 … OK` with `skipped=0`.

`DV-03` | MUST | Of `tests/test_spec_truthup.py`, only `:464` moves: `range(1, 15)` → `range(1, 16)`. `AMENDED_BLOCKS`, the `S1` list (23) and `EXPECTED_LABELS` SHALL NOT move, because neither hunk lands inside a declared block. *Check:* items 14, keywords 14, `*Check:*` 15, per-block sums 13/13 today; after `C1` 15/15/15, `S1` 23, blocks 13/13.

`DV-04` | MUST | Hunk B SHALL be placed after line 1101 and before `## 12. Tests`; placed earlier, `tests/test_release_docs.py`'s `SE-1` region absorbs the new rows and `assertEqual(release, authority)` fails. *Check:* `grep -c '^### 11\.' spec/acpgen_and_monitor.spec` → 2 today (11.1, 11.2), 3 after.

`DV-05` | MUST NOT | The `R-A-15` item SHALL carry exactly one RFC 2119 keyword and one `*Check:*`; no other preamble line and no `### 11.3` line SHALL carry an uppercase keyword. *Check:* the document-wide keyword count equals the item count (14 = 14 now, 15 = 15 after).

`DV-06` | MUST NOT | The `R-A-15` check SHALL NOT quote the literal it greps; the literal stays exactly once in the item body. *Check:* `grep -c 'DEV environment — recommendations after implementation'` → 1.

`DV-07` | MUST | The write SHALL be LF-only: the pin compares on-disk bytes with the committed blob against one constant. *Check:* `python -c "print(open('spec/acpgen_and_monitor.spec','rb').read().count(b'\r\n'))"` → 0.

`DV-08` | MUST | The `CHANGELOG` bullet SHALL go inside the existing first `### Changed` block and SHALL NOT introduce a heading before `### Security`. *Check:* `grep -n '^### Added\|^### Changed\|^### Security' CHANGELOG.md | head -3` → 9, 130, 413.

`DV-09` | MUST | `I1a` SHALL land before `I1`: the ownership predicate reports any component spec `AGENTS.md` does not name. *Check:* with `achat-web.spec` present and `AGENTS.md` unwritten, the predicate reports 1 unnamed spec.

`DV-10` | MUST NOT | An `operator/` page SHALL NOT be an input to any golden or acceptance expectation; goldens SHALL be regenerated from `synthetic/` only; `operator/` SHALL NOT be packaged or ignored by git. *Check:* `.gitignore` has no `fixtures` rule; `pyproject.toml` include stays `["acpgen*","achat*"]`.

`DV-11` | MUST | `achat-web --help` SHALL NOT be claimed as a preview before a reinstall: the editable finder maps top-level packages statically, so only `python -m achat_web --help` runs from the tree. *Check:* `import achat_web` → `ModuleNotFoundError`; no `achat-web.exe` under `.venv/Scripts/`.

`DV-12` | MUST | `OD-4(a)` SHALL re-check the number: `v2.4.0` is already named by `docs/plans/acpgen2-plan.md`. *Check:* `grep -c 'v2\.4\.0' docs/plans/acpgen2-plan.md` → 2 (`:83`, `:106`), inside a plan withdrawn at its own `OD-15`.

The two proving commands: `… -m unittest test_spec_truthup` → OK, 0 skipped; `… -m unittest test_spec_blob_pin` → `Ran 26 … OK`, **`skipped=0`** (an `OK (skipped=2)` proves nothing).

## 17. `dba_dwh_specialist` — data

`DBA-08` | MUST NOT | `AC-11` MUST NOT require a `phase` column in the `achat` run record; `phase`, `dry_run`, `statut` and `schema_version` live in the terminal attempt's code-only `result` envelope, or the field is dropped. *Check:* `pragma table_info(runs)` → `['id','kind','intention','created','stopped']`; `grep -c 'phase_source' achat/monitoring/state.py` → 0.

`DBA-09` | MUST NOT | The four reservations MUST NOT carry `SE-2`'s "Expiry, earlier event": that event is the first landing whose `Version` row is not `v2.3.0`, so all four would expire in the landing that creates their own version. Each MUST name a distinct executable predicate. *Check:* `python -B -c "from orchestration import delivery; print(delivery.spec_release('.'))"` → `v2.3.0`, the literal that flips.

`DBA-10` | MUST | Every register row MUST carry its run-state cell (`no-run-row (SE-2 residual 3)` until one exists), MUST NOT cite a run row that does not exist, and MUST NOT imply persistence. *Check:* `grep -c 'no-run-row' docs/plans/achat-web-cli-contributions.md` ≥ 1.

`DBA-11` | MUST | The schema fingerprint MUST be asserted, and MUST cover the normalized `sqlite_master` text plus `(application_id, user_version, journal_mode)`; a name-only list cannot detect a moved column, default or CHECK. *Check:* digest `ffe3fd4c5957e410c64089ab42d5ece5452b1953bbed8cdc923142faefe7681e` + `(0x41434854, 1, 'delete')` at `ffcda51`.

`DBA-12` | MUST | A recorded corpus MUST satisfy one `PROVENANCE` row per file, file count = row count ≥ 1, zero cookie/authorization/csrf/clearance/session hits, ≤ 12 files / 64 KiB / 512 KiB, deletion in the commit that deletes the extractor it exercises, exclusion from packaging, and no `AC-*` expectation derived from it. *Check:* `find tests/fixtures/web -type f | wc -l` → **0 today**, and the row must require ≥ 1 so it cannot pass vacuously.

No impact on `OD-7`: an `AGENTS.md` landing touches no schema, no `USER_VERSION`, no state file. `DBA-07` is withdrawn: JSON1 is compiled in and used nowhere, so a `json_valid` guard has no subject and the store has no `ALTER` path.

## 18. `analyst` — requirements

`AW-R-34` | MUST (OD-1) | The consignment clause MUST become a classified, time-bound, owned item with a stable identifier, an RFC 2119 keyword, one owner, one reopen condition, one dated UTC expiry and a check returning its own stated value. *Check:* `grep -c 'DEV environment — recommendations after implementation'` → 1 (measured 2).
`AW-R-35` | MUST (OD-4) | The work MUST open `v2.4.0`: the release document, the authority `Version` literal, the pinned literal and that document MUST move in one landing, and no `v2.3.0` capability may be added. *Check:* `test -f docs/releases/v2.4.0.md` and `spec_release('.')` → `v2.4.0`.
`AW-R-36` | MUST (OD-6) | Each reservation MUST be signed with one unique identifier, owner, reopen condition and dated expiry, carried identically in the task note and the version document; an identifier a published carrier already uses MUST NOT be reused. *Check:* four `BLK-WEB-` rows in the version document, `BLK-WEB-RENDER-ACHAT` distinct from `BLK-WEB-RENDER`.
`AW-R-37` | MUST (OD-7) | `AGENTS.md` MUST give every `spec/*.spec` file carrying a `Component version` row exactly one accountable owner, extending the Part C rule and never replacing it. *Check:* `grep -c 'ownership\.\*\*' AGENTS.md` equals the component-spec count (1 vs 2 today; 3 vs 3 after `I1`).
`AW-R-38` | MUST (OD-8) | The recorded corpus MUST live in its own subtree, read-only to agents, one provenance row per file, disjoint from the synthetic canon. *Check:* the provenance test: one row per file, `sha256sum -c` clean.
`AW-R-39` | MUST (OD-8) | Before commit the ITSO MUST review the scrub and record one review identifier; no cookies, order references, e-mail addresses, account names or third-party personal names may land. *Check:* zero hits over the five classes and a resolvable review id.
`AW-R-40` | MUST (§11) | Documentation MUST state §11 clause by clause and MUST NOT assert a bullet a signed reservation leaves unimplemented; a reservation MUST be cited by identifier wherever its clause is named. *Check:* zero blanket-conformance sentences and four reservation ids in `docs/achat-web-cli.md`.

Trace: `§7.3` (parallel fetch) and `§8` bullet 2 (browser opening) had no acceptance row; `AC-31` and `AC-32` supply them. `§12.3`'s contradiction ("fixtures enregistrées" versus the synthetic-only rule) is removed by `OD-8(b)`. No request clause is left uncovered and no criterion loses its row.

## 19. `tester` — verification

`TST-01` | SHALL | Every row SHALL carry two commit cells, `Cut from` and `Measured at`. *Check:* `git ls-tree -r --name-only 1aaa4e2 | grep -c '^achat_web/'` → 0; after `I2b` ≥ 1.
`TST-02` | SHALL | No check SHALL count a literal with an unanchored pattern: the pattern MUST start at the line head of its subject, or it matches its own check line. *Check:* `grep -c 'R-A-14'` → 4 against `grep -cE '^\*\*R-A-14 \('` → 1.
`TST-03` | SHALL | A scan whose subject does not exist at the base SHALL assert a non-empty universe first and read `Not Tested`, never `Pass`, at the base. *Check:* `test -d tests/fixtures/web/operator` → false at `1aaa4e2`; every such row's first assertion is `scanned ≥ 1`.
`TST-04` | MUST NOT | No row MAY report `Pass` for a measurement needing a browser, a TTY, real network or a live model; it SHALL read `Partial` or `Not Tested` plus its reservation id. *Check:* no row couples `Pass` with `browser|rendered|PTY|live|network`.

Thirteen aimed corrections among `AC-01…AC-20`: `AC-02` tests `D-03`'s integer reading, not request §14.2; `AC-03` said "`★`+`☆` = 5 per cell" where the cell is a row; `AC-05` splits into a pipe half and a TTY half; `AC-06` names `os.walk`, never `git status`; `AC-07` gains the six-column requirement at each width; `AC-08` needs a count equality, not "≥ 1"; `AC-09` adds the base set `{0,1,2,130}`; `AC-10` names the shipped `redact.safe` defect; `AC-11` becomes base-measurable and asserted; `AC-12` needs a non-empty module set; `AC-14` needs a positive control; `AC-16` names each integer; `AC-20` needs the 7-source tree to exist first.

## 20. `documentalist` — documentation and release

`DOC-11` | MUST | The `W2` landing MUST re-anchor the three-carrier `SE` equality in the same commit as the `Version` row. *Check:* `grep -c 'assertEqual(sets\["authority"\], {"SE-1", "SE-2"})' tests/test_release_docs.py` → 1 (line 122).
`DOC-12` | MUST NOT | A landing MUST NOT prepend a `CHANGELOG` group whose first heading is not `### Added`. *Check:* heading lines → 9, 130, 413.
`DOC-13` | MUST | The plan MUST carry `D-43` so the release number is derived at `I8`, never read from a withdrawn plan line. *Check:* `grep -c 'docs/releases/v2.4.0.md' docs/plans/acpgen2-plan.md` → 2 against the withdrawal notice at its lines 3-8.
`DOC-14` | MUST | `I0a` MUST produce the intake artefact before `I0b`. *Check:* `git ls-tree -r --name-only HEAD -- docs/plans | grep -c 'achat-web-cli-intake.md'` → 0 today.
`DOC-15` | MUST | `I1a` MUST name one writer and one path for `AGENTS.md` in the ownership table. *Check:* v4 §5 has exactly one `AGENTS.md` row.
`DOC-16` | MUST | The `v2.3.0` correction of fact MUST land before any `v2.3.0` branch, tag or `v2.4.0` citation. *Check:* `grep -c 'ef668c20' docs/releases/v2.3.0.md` → 9 (the void pin is still cited as shipped).
`DOC-17` | MUST NOT | No reservation row MUST copy `SE-2`'s earlier event, or it expires in the landing that publishes it. *Check:* `grep -c 'authority .Version. row is not' spec/acpgen_and_monitor.spec` → 2 (`SE-1`, `SE-2` only).

The ten task notes: `achat-web-cli-i0b`, `-i1`, `-i2`, `-i3`, `-i3b`, `-i4`, `-i5`, `-i6`, `-i7`, `-i8`, each with one writer (`documentalist`), the mandatory sections of AGENTS.md, the decisions register, the pin table when the landing writes `spec/`, and the two commit cells. No note is self-reviewed: the tester reproduces its verification table at the landing SHA and the Project Lead approves integration.

## 21. `product_designer` — user interface (required, rule 3)

`D-ACHAT-14` (every terminal state renders) holds and none of the five answers touches it. `D-ACHAT-15` (committed carriers, artefacts before code) is strengthened in substance and was broken in its named carriers: **zero** `achat*` pages exist today. `D-ACHAT-16` (no claimed rendered measurement) holds only with a separate reservation row.

`PD-01` | MUST | One keyword-free purchase pointer MUST exist as a resolvable authority locator before any purchase page lands, and a purchase page MUST NOT derive from Part B's `### 5.2` or from Part C. *Check:* `grep -c 'achat_web\|achat-web' spec/acpgen_and_monitor.spec` → 0 before hunk C, ≥ 1 after.
`PD-02` | MUST | The `D-ACHAT-14`/`-16` checks MUST point at a committed carrier and MUST NOT grep `build/previews/**` (ignored, and empty). *Check:* `ls build/previews/*.html | wc -l` → 0.
`PD-03` | MUST NOT | The wrap MUST copy the hanging-indent shape of `acpgen/selection.py:321-324` and MUST NOT cite `presentation.wrap`. *Check:* `grep -c 'wrap' acpgen/presentation.py` → 0.
`PD-04` | MUST | One writer MUST own the design-checklist and as-built tests, and their equalities MUST grow in the same commit as the purchase rows. *Check:* closed equalities today: 5 `surface:`, 7 `as-built:`, 17 demo expected files, 16 `COMPONENT_NAMES`, 55 checklist rows.
`PD-05` | MUST | Closed vocabularies: `statut` ∈ the request's four words; `motif_echec` a declared set stated only with `echec`; no fifth status word. *Check:* `grep -c 'motif_echec' spec/achat-web-cli.spec` → 0 (the set is created by `I1`).
`PD-06` | MUST | Both gate prompts MUST be committed verbatim and the tone equality extended to the purchase console; no second confirmation token. *Check:* `grep -c 'achat_web' tests/test_design_checklist.py` → 0 today.
`PD-07` | MUST | The RENDER reservation MUST be its own row, subject scoped to the purchase report, owner `tester`, expiry `2027-02-04`, without `SE-2`'s earlier event and never inside `docs/releases/v2.3.0.md`. *Check:* `grep -c 'Expiry, earlier event'` → 2 (the `SE` rows only).

Console: six columns at 80/120/200 (77/114/196 characters with five two-space separators), `N/5` in the console, `-` for an unanalysed offer (never `0/5`), justification wrapped at `width - 8` with a hanging indent. Gates: `Accept #1 (4/5, 299.99 EUR, <vendor>, <delivery>) ? [y/N] or a rank 1-5: ` and `Type pay to confirm the payment for #1 (299.99 EUR): `. Report: `★`/`☆` inside `aria-hidden="true"` beside a visible `N out of 5`.

## 22. Reconciliation of this step

| Point | Seats | Resolution |
| --- | --- | --- |
| Form of the authority write | `spec_specialist` one item / `itso` four items | Form is the specification custodian's (rule 11): one `R-A-15` with one keyword and one check, the ITSO's six-field vocabulary carried by `### 11.3`. Both budgets are parity-clean; one item keeps `AMENDED_BLOCKS` still |
| One commit or two | `spec_specialist` "one commit, two hunks" / `developer` "cannot name its own blob" | `DV-01` is a mechanical fact: `C1` writes, `C2` re-pins. One authority write, two commits, one landing |
| `Version` row in `W1` | `spec_specialist` no / `architect` no / `team_lead` not before `v2.3.0` closes | Deferred to `I8` (`D-49`), with `OD-9` due there |
| Reserve-to-expiry form | `itso` six fields with an earlier event / `dba` no `SE-2` event | `D-45` + `DBA-09`: six fields, a dated expiry, a distinct executable reopen predicate, never the release-version row |
| `v2.4.0` ownership | `developer` flags the `acpgen2-plan.md` claim / `documentalist` reads it as a tombstone | `D-43`: the number is derived at `I8`; the withdrawn plan's line is history; re-decided if the predicate fails |
| Corpus path | `analyst`/`architect`/`developer`/`dba`/`product_designer` all converge | `D-47`: three subtrees, operator-owned `operator/`, developer read-only, never a golden input |
| `DBA-07` | `dba` withdraws it | `D-52`: withdrawn; `DB-WEB-3` reworded; no `json_valid` claim in the plan |
