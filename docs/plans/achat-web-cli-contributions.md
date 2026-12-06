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

---

# Revision v5 — the ten consultations of this pass

| Key | Value |
| --- | --- |
| Purpose | The read-only contributions of the **plan** step that produced revision v5, collected in Markdown so the fourteen task notes can be written from them after approval. |
| Worktree | `/mnt/c/DEV/AcpGenerator`, branch `task/acpgen-v2.3.0`, tip `78edab3`, tree clean, `0 4` against `origin/task/acpgen-v2.3.0`. |
| Method | Project Lead frame (wave 0) → wave 1 (`spec_specialist`, `analyst`, `architect`, `itso`, `developer`) → wave 2 focused by wave 1 (`tester`, `dba_dwh_specialist`, `documentalist`, `product_designer`) → Project Lead reconciliation. Each seat received its role id, its `agents/<id>.md` path and the order to read `AGENTS.md` first. Nested delegation is unavailable in this client, so the Lead's assignment sheet was dispatched from the primary thread, as `AGENTS.md` allows. Ten seats reported; none was unavailable. |
| Record identity | Revision v4 was produced by run `762d8fdd1188`, step `plan`, **attempt 4** (`passed`, 19:09:52→19:24:46Z). The header of this file's earlier section cites attempt 1, which **failed** and produced revision v3 at `6585a3c`; that citation is corrected here. This pass ran under a later run id — the ledger showed attempts 6 and 7 of runs `d34ca950be44` and `c54dd3935243` in state; the console's own record is authoritative for which one carried it. |
| Conformance | Read-only: no file, index, branch or stash written; no database connection; no credentials; no live network call except the ITSO's public advisory feeds. |

## 23. Facts every seat re-measured

The table is in `achat-web-cli-plan.md §1`, with one command per row. The four values that corrected v4: `Ran 108` (not 65) for the four governance modules; `0 4` (not `0 3`) against the remote at `78edab3`; `### 11.` = 2 today, 4 after the write (not 3); and `CHANGELOG`'s `### Security` heading at **421** (not 413).

## 24. `team_lead` — frame and reconciliation

Wave-0 findings, all blocking: `TL-10` eight v4 statements are false at v4's own tip; `TL-11` a check counting a token over a universe that already contains matches (the whole-file `29`); `TL-12` the stated counts do not equal the artefacts (33 rows / 32 identifiers, ten seats called nine); `TL-13` six rows state a criterion, not a command; `TL-14` the `SE` routing question; `TL-15` §12 defers the pinning past the approval that requires it; `TL-16` the consultation record names an attempt that produced another revision; `TL-17` no per-phase gate record is stored; `TL-18` auto rows cite no determining rule; `TL-19` "no test reads `AGENTS.md`" is stated without the command that measured it (8 references, none asserting); `TL-20` a depth-1 glob stood for a recursive scan; `TL-21` three citations do not resolve; `TL-22` a frame that omits a mandatory seat.

Twenty-two reconciliation rulings, each in the plan: hunk C is `### 11.4` (ruling 1); `SE-2` limb (b) fires at `C1` under the ITSO's reading, `SE-1` at `I8` (2); `AC-05` is one row (3); `I2a` stays one gate and `AC-12` splits across landings (4); `I3b` leaves the critical path (5); one command, one commit, one number (6); the envelope is redacted on the object graph and is a fixpoint (7); the import set widens by `achat.errors` and `achat.presentation` (8); the retired literal is retired, not restored (9); the ITSO's carve-out is adopted verbatim (10); `AC-24`'s component-spec set is one (11); `AC-27` becomes a same-sentence rule (12); the design tests get one writer and the checklist baseline is 56 (13); `achat-monitoring.md:335` loses its "only writer" sentence (14); `D-43` cites four occurrences and gains a committed predicate (15); fourteen notes with a writer/reviewer split (16); the record cites plan attempt 4 (17); §8.2's identifier list is re-derived (18); `OFFER_FIELDS`/`STEP_NAMES`/exit 4 (19); `I5`'s two clocks withdrawn (20); thread-binding, `AC-06` and `AC-23` (21); `I0a → I0b → I1a → I1` before the approval request (22).

Rule-6 pre-check: §5.3, §6.a, §7.1 and §10.4 are **auto** on rule 4 (the request text already contains the clause; they need rows, not decisions); §11.2's credential handling is **operator-owned** unless the ITSO classifies it Critical/High or KEV, in which case rule 2 makes the redaction extension the only legal option.

Allocation of seventeen previously unowned paths: `tests/test_orchestration_phase_migration.py`, `tests/test_acpgen_packaging.py`, `tests/test_orchestration_delivery.py` → `documentalist`; `tests/test_spec_authority.py` → `spec_specialist`; `tests/test_design_checklist.py`, `tests/test_design_asbuilt.py`, `docs/design/demo-achat/expected/**` → `product_designer`; `tests/test_suite_size.py`, `tests/test_achat_static_scans.py`, `tests/support/staticscan.py`, `tests/test_runner_parity.py`, `tests/test_web_*`, `tests/fixtures/web/README.md`, `tests/fixtures/web/golden/regen.py`, `.gitattributes` → `developer`.

## 25. `spec_specialist` — the specification gate

Verdict **WITHHELD** at `5364a72a…`/3251, not re-triggered this pass (`git diff --name-only 6585a3c 78edab3 -- spec/` empty), still undischarged from the base: the `OD-1` clause landed at `1aaa4e2` over `918f1cb` (whose blob is the pin) as 14 insertions with no re-pin.

| ID | Rule (RFC 2119) | *Check:* → required value |
| --- | --- | --- |
| `SS-06` | A normative item SHALL attach its single keyword to its operative obligation, and state a limit only in keyword-free prose. | `awk '/^\*\*R-A-15 \(/,/^\*Check:\*/' … \| grep -cE 'MUST\|SHALL'` → 1, on the line naming the consignment |
| `SS-07` | An item naming a register's fields SHALL name them as the register's own header set. | `sed -n '/^### 11\.3 /,/^## 12\./p' … \| grep -c '^\| \(Subject\|Classification\|Owner\|Expiry (UTC)\|Reopen trigger\|Evidence\) \|'` → 6 |
| `SS-08` | The retired literal SHALL be counted at its post-write value, never restored to satisfy a grep. | `grep -c 'DEV environment — recommendations after implementation'` → 0 after `C1`, 2 at `1aaa4e2` |
| `SS-09` | A pointer cited as a design page's `Derived from:` SHALL be a heading line and SHALL NOT enter the enumerated security heading set. | `resolve('### 11.4 Component specification of the purchase component', authority_headings())` → 1; `len(DECLARED_HEADINGS)` → 9; `heading_set_delta` → `([], [], [])` |
| `SS-10` | A token prohibition on `W1` SHALL be anchored on the added lines, with a live control. | added-lines → 0; whole file → 29 |
| `SS-11` | The rule set a landing must pin SHALL name only identifiers the record carries with keyword and check, and every one of them. | triple audit → 0 bodyless, 0 keywordless (measured: 17 bodyless, 4 keywordless) |
| `SS-12` | A red baseline SHALL name the commit that caused it. | `git log --oneline -1 -- spec/acpgen_and_monitor.spec` → `1aaa4e2 update` |
| `SS-13` | A phrase count SHALL match text that wraps across lines. | `grep -c 'row above reads'` → 1 today, 0 after `C1` (the earlier pattern matched nothing) |
| `SS-14` | A heading added to the authority SHALL be separated from the preceding paragraph by one blank line. | the insertion point is the blank line **1102**, not 1101 |

Measured with the repository's own helpers: a simulated `C1` gives 15 items / 15 keywords / 15 `*Check:*`, `S1` at 23, eleven `AMENDED_BLOCKS` unchanged, `### 11.3` once, parts `A,B,C`. Form dissents recorded, not adopted: four keyword-bearing items instead of one; a tenth declared heading; a prose pointer; the keyword on the carve-out; the whole-document `grep`.

## 26. `analyst` — requirements

Trace over 59 clause units: **38 asserted**, **14 cited without assertion**, **5 unrowed** (`§5.3` fitness to criteria, `§6.a` `--budget` semantics, `§7.1` the intention input, `§10.4` `fiche_technique`, `§11.2` bank credentials), **2 reserved**. Ten of the 33 v4 rows cite no request clause, and one numeral set served two documents. The sentence "No request clause is left uncovered" (`§22`) is withdrawn.

| ID | Rule | *Check:* → value |
| --- | --- | --- |
| `ACW-20` | A row SHALL cite its request clause under a namespace that cannot be confused with a plan section. | rows citing a bare `7.x` → 0 (measured 10) |
| `ACW-21` | The sanctioned documentation sentence SHALL satisfy every check to which it is subject. | the permitted sentence's `§11`→identifier distance and its identifier set (measured: 160 chars, `BLK-WEB-PAY` absent) |
| `ACW-22` | The run SHALL state which of the four `statut` values it can reach. | `grep -c 'commande'` ≥ 3 (measured 0) |
| `ACW-23` | `fiche_technique` SHALL be a named contract group with a per-category minimum. | `grep -c 'fiche_technique'` ≥ 3 (measured 0) |
| `ACW-24` | An ownership predicate SHALL count the set it names. | component specs = 1, named = 1 (not "1 vs 2") |
| `ACW-25` | An amending requirement SHALL identify its target by stable identifier. | the retired literal's post-write value |
| `ACW-26` | Every §11 bullet SHALL have an asserting row or a signed reservation. | six bullets covered; `§11.2` zero today |
| `ACW-27` | Each of the eight options SHALL have a semantic row, and `D-30` a check. | 8 rows; `D-30` cited in a row (measured 0 rows) |
| `ACW-30` | A slice increment SHALL present a user outcome and one Given/When/Then criterion. | ≥ 1 per slice (measured 0) |
| `ACW-31` | A release rule SHALL NOT type the version. | no `MUST open v2.4.0`; five pinned literals named |
| `ACW-32` | A reservation rule SHALL carry the six fields and the eight scrub families. | 6/6 and 8/8 named |
| `ACW-33` | Every increment SHALL carry at least one row measured at it. | 0 increments without a row (`I0a`, `I6a` today) |
| `ACW-34`…`ACW-38` | golden comparison; field-name mapping; no-hardcoded-secret scan; proxies for order/fitness/`avis`; the §12.3 supersession recorded as a deviation | non-blocking |

Five questions raised; one is operator-owned after the Lead's rule-6 pass (`§11.2`, if the class is Low/Medium); the other four are auto.

## 27. `architect` — design and interfaces

`AR-01`…`AR-06` re-verified; base is an **equality** with the remote tip, not strict ancestry, and a dependency branch must be **merged**, not awaited. New:

| ID | Rule | *Check:* |
| --- | --- | --- |
| `AR-07` | `STEP_NAMES` SHALL be a literal nine-tuple in one module, each passing `validate_component`. | `git grep -c '^STEP_NAMES' -- achat_web` → 1 and the nine values (legal set measured) |
| `AR-08` | The import set SHALL include `achat.errors` and no module MAY re-declare `EXIT_*`. | `git grep -c 'EXIT_OK *=' -- achat_web` → 0 |
| `AR-09` | The TTY gate and printable sanitiser SHALL come from `achat.presentation`; `wrap` MUST NOT be called. | AST: `presentation` in the import set; `calls(path,'presentation.wrap')` → `[]` |
| `AR-10` | An exit code SHALL exist only if one state emits it. | each constant cited by a row; `rc 4` → 0 (measured 0 producers) |
| `AR-11` | No worker thread MAY touch `record.Store`; the overlap oracle SHALL be a barrier. | no `Store` argument to `submit`/`Thread`; barrier timeout is a liveness guard |
| `AR-12` | The renderer SHALL be `render(document, date)` with no ambient clock. | signature equality; no `now/today/utcnow/time/monotonic` call in `report.py` |
| `AR-13` | A file-set equality SHALL be measured where the set is complete. | `I2a` containment + non-empty; equality at `I7` |
| `AR-14` | A branch SHALL merge each declared dependency and record its SHA. | every dependency SHA is an ancestor of `HEAD` |
| `AR-15` | `OFFER_FIELDS` SHALL follow request §10 plus three additions; no delivery mode in an offer. | 13 keys, sorted equality |
| `AR-16` | A golden MUST NOT be named `rapport-*.html` or `*.log`. | `git check-ignore` rc 1 for every golden |
| `AR-17` | The reverse boundary SHALL be an AST equality with a planted control. | `third_party_modules(p) == set()` for every `achat/**.py`; a planted importer reddens |
| `AR-18` | A baseline row SHALL cite the tip it was measured at. | `grep -c 'ffcda51'` → 0 |
| `AR-19` | A stored URL SHALL be compared in its redacted form. | `redact_text` on a token URL returns the masked tail |

Withdrawn by its author: the claim that the reverse edge has no mechanism today (the third-party equality already reddens an absolute `import achat_web` under `achat/`).

## 28. `itso` — security

Verdict **WITHHELD** at `5364a72a…`/3251, owner `developer` for content, `itso` for the security review, expiry `2027-03-06T00:00:00Z` or the first `spec/` write touching the security clause set. Advisory record (UTC 2026-12-06): NVD, OSV, EPSS and the GitHub advisory list reached; **CISA KEV, the PSF page and `api.github.com` unreachable**, so no closure may rest on it. `ruamel.yaml` 0.19.1 is not affected by CVE-2019-20478 (`≤ 0.16.7`), and `YAML(typ="rt")` is the sole loader.

`R-A-15` plus `### 11.3` satisfies the consignment properties as **fields**, with two gaps now closed in `§7.1`: the guard is no longer frozen at the DEV-verdict instant (KEV/Critical/later High reopen the release) and the row is void without the ITSO verdict citation. Reservation mechanics: **three rule-7(b) reservations with an `agents/itso.md` §5 acceptance, one §3-Low consignment, zero rule-8 bypasses.**

| ID | Rule | *Check:* |
| --- | --- | --- |
| `SEC-PIN-1` | A consignment clause SHALL carry owner, reopen, dated expiry, classifier, and a verdict citation. | `grep -A20 '^### 11\.3 ' … \| grep -cE '^\| (Owner\|Expiry (UTC)\|Reopen trigger\|Classification) \|'` → 4 |
| `SEC-PIN-2` | The authority MUST NOT state that an unremediated finding does not block delivery. | `grep -c 'does not block the delivery'` → 0 |
| `SEC-PIN-3` | A consignment SHALL be bounded by a dated expiry, never by an environment-table toggle. | `grep -c 'row above reads'` → 0 after `C1` (1 today) |
| `SEC-PIN-4` | A check SHALL NOT match text written for it. | every counted literal's post-write value |
| `SEC-PRE-1` | A pre-implementation finding MUST NOT be consigned by a post-implementation clause. | four `BLK-WEB-` rows in `spec/achat-web.spec` after `I1` |
| `SEC-ADV-1` | A verdict SHALL record every consulted source with UTC stamp and reachability. | `grep -c 'UNREACHABLE'` ≥ 1 with the per-source lines |
| `IS-SEC-01` | `achat_web` MUST NOT reach the network; one module, one function. | importer set = `{fetch.py}`; `webbrowser/socket/ssl/http.client` → 0 |
| `IS-SEC-06` | Eight scrub families, one line-anchored pattern each, 8/8 planted. | planted control 8/8 (measured: the stated regex reached 5/8) |
| `IS-SEC-07` | Provenance row per file, bounds, sha256, `text/html` UTF-8. | row count = file count ≥ 1; `-size +64k` → 0; total ≤ 524288 |
| `IS-SEC-08` | Two reviewers, never the writer. | reviewer column ∩ recording seat = ∅ |
| `SEC-V4-03` | KEV, Critical and after-the-verdict High findings MUST NOT be consignable. | `grep -c 'KEV'` ≥ 1 after `C1` |
| `SEC-V4-04` | A `CR-nn` row SHALL cite the ITSO verdict and blob, or is not consigned. | `grep -c 'ITSO verdict'` ≥ 1 after `C1` |
| `SEC-V4-05` | The landing that touches the security clause set SHALL record the resulting `SE` expiry. | `sed -n '1083p'` records limb (b); the note records the determination |
| `SEC-V4-11` | A payment datum MUST be absent by construction; the scan carries a PAN sentinel. | `redact_text` leaves a PAN in clear; no payment name in `SECRET_KEYS` |
| `SEC-V4-12` | Secrets SHALL come from the environment only, and `.env` SHALL be ignored. | `grep -c '^\.env$' .gitignore` → 1 (measured 0) |

## 29. `dba_dwh_specialist` — data and pipeline

No migration: one run of kind `achat-web` with nine steps fits `SCHEMA` (replay gives `1/9/9/0`, `views.run_state → completed`, `USER_VERSION` untouched). Two constraints bite: step names must pass `validate_component` (ASCII, ≤ 64, casefold-unique) and the store is **thread-bound**, so workers return data and only the owning thread writes.

| ID | Rule | *Check:* |
| --- | --- | --- |
| `DBA-13` | The envelope SHALL be a redaction fixpoint carrying codes, integers, booleans and digests only. | `redact_text(serialized) == serialized` and `json.loads` succeeds; a raw URL raises `JSONDecodeError` (measured) |
| `DBA-14` | No payment datum SHALL be constructed into a stored value; the guarantee is the writer's. | PAN/IBAN/CVV-shaped values unchanged by redaction; `SECRET_KEYS` has no payment name |
| `DBA-15` | On the purchase path only `pending/running/passed/failed` MAY be written, and the four words SHALL be asserted over the rows. | `SELECT DISTINCT status` ⊆ the four; `grep -c CHECK state.py` → 0 |
| `DBA-16` | No step SHALL be left `pending`/`running`/`stopping` at exit. | count of unterminated steps → 0 in each terminal state |
| `DBA-17` | `DBA-11`'s digest SHALL carry its recipe and object set. | `ffe3fd4c…` over 9 objects; `SCHEMA` alone → `f3fe2f56…` is named as the wrong set |
| `DBA-18` | `AC-06` MUST NOT compare whole state roots. | two runs differ in id and log line |
| `DBA-19` | A register run-state cell SHALL read `no-run-row (this request, kind 'achat-web')`. | the cell is scoped; the live store holds one `purchase` run |
| `DBA-20` | Every expiry SHALL be a full `YYYY-MM-DDTHH:MM:SSZ` instant. | six such rows after the write, two today |
| `DBA-21` | The envelope SHALL carry `rapport_sha256` and MUST NOT carry the report path. | 64-hex; `user_version` still 1 |

## 30. `developer` — implementation feasibility

Implementable after four corrections. Anchors measured: lines 10-20 are exactly the clause; `## 12. Tests (offline, synthetic fixtures only)` is at 1103 and moves to 1104 after hunk A (so hunk B is anchored on the heading text); `tests/test_spec_truthup.py:464` is exact; the first `### Changed` bullet is at 132; the authority is already LF-only (`i/lf w/lf`), while `tests/test_spec_blob_pin.py` is `w/crlf` and must keep it; a simulated `C1` gives 15/15/15 with `S1` at 23.

| ID | Rule | *Check:* |
| --- | --- | --- |
| `DV-13` | The fate of a counted literal SHALL be decided in the commit that rewrites its clause. | post-write value 0, pre-write 2 |
| `DV-14` | Hunk B SHALL be anchored on heading text, never a line number. | `grep -n '^## 12\. Tests'` → 1103, then 1104 |
| `DV-15` | Hunk C SHALL be a heading; a keyword-free sentence has no locator. | `resolve(...)` → 1; `DECLARED_HEADINGS` → 9 |
| `DV-16` | A token prohibition SHALL be measured on the diff. | added lines → 0; whole file → 29 |
| `DV-17` | A field-containment claim SHALL be an exact set where the sets differ. | six fields, two deliberately absent |
| `DV-19` | The `C2` proof SHALL be the summary line, exactly `OK`. | `grep -cx 'OK'` → 1; a skip prints `OK (skipped=2)` |
| `DV-20` | The `include` hunk SHALL land with the first test import. | `'achat_web' in first_party_packages()` → True |
| `DV-21` | Every new test module SHALL insert `REPO_ROOT`/`TESTS_DIR` before importing `achat_web`. | `find_spec('achat_web')` with the idiom (None without) |
| `DV-22` | The two `pyproject` hunks SHALL be anchored at `:20` and `:26`, and the corpus is unpackaged because it lives under `tests/`. | three include entries |
| `DV-23` | The module count SHALL be one number. | sixteen |
| `DV-24` | `D-55`'s parenthetical SHALL be corrected: `achat/presentation.py:32` **does** define `wrap`. | `grep -n '^def wrap' achat/presentation.py` → 32 |
| `DV-25`…`DV-27` | no new skip decorator without re-pinning the eleven; no dependency; `C2` preserves CRLF | non-blocking |

Writes refused: a `### 11.3` with no blank separator; any `Version`/`v2.4.0`/`BLK-WEB-`/`OD-` token in `C1`; a new dependency; raising `MIN_TESTS`; a `Version` row or `AUTHORITY_SPEC_PATH` entry for the component spec; any `orchestration` or `achat.presentation` import in `achat_web`; a pin edit in `C1`; a decorator skip.

## 31. `tester` — verification

The set does not ship as v4 wrote it. **34 rows over 34 identifiers** (`AC-05` unsplit; `AC-33` intake; `AC-34` gate 1), each with a runnable command from `discover`, a planted control and a landing. Nine rows would be vacuously green at the base (`AC-10`, `AC-12`, `AC-23`, `AC-24`, `AC-25`, `AC-26`, `AC-29`, `AC-31`, `AC-32`) and each now asserts a non-empty universe first and reads `Not Tested`.

| ID | Rule | *Check:* |
| --- | --- | --- |
| `T-01` | Every row SHALL carry one runnable command as its only evidence. | count of rows with a backticked command = row count |
| `T-02` | The six prose rows SHALL be replaced by a command and an executable control. | `AC-08`, `AC-13`, `AC-16`, `AC-18`, `AC-26`, `AC-31` as written in `§8.1` |
| `T-03` | The set SHALL be one row per identifier, with no empty `Control` or `Measured at` cell. | 34 = 34; em-dash cells → 0 |
| `T-04` | Every increment SHALL carry at least one row, and every row a real landing. | the two sets are equal |
| `T-05` | A file-set equality SHALL be measured where the declared set is complete. | containment at `I2a`, equality at `I7` |
| `T-06` | A control SHALL be an executed mutation or a raising oracle. | the clock patch raises; `date.today()` mutant reddens |
| `T-07` | A register field set SHALL be asserted exactly, never as containment of a larger set. | six names; `Expiry, earlier event` absent |
| `T-08` | A counted literal SHALL be asserted at the value the written text produces. | 0 after `C1`, 2 at `1aaa4e2` |
| `T-09` | Every exit code SHALL name its producing state and be produced by a test. | `{0,1,2,3,130}` each seen; `4` withdrawn |
| `T-10` | A secret scan SHALL plant one sentinel per family the component can meet, a PAN included. | sentinel set of six; the PAN half is met by construction |
| `T-11` | A row whose subject is absent at base SHALL read `Not Tested`. | nine rows guarded |
| `T-12` | A count SHALL be quoted only from its own command at the named commit. | `Ran 108` for the four modules; no sum, no prediction |
| `T-13` | `AC-31`'s overlap SHALL be a barrier plus a ledger, never a duration. | `max_in_flight ≥ 2`; no elapsed-time assertion |
| `T-14` | A new authority heading SHALL be checked against the pin's heading set. | `DECLARED_HEADINGS` → 9 |
| `T-15` | A fingerprint SHALL be taken on a file-backed store. | `:memory:` reads `memory`, `application_id 0` |
| `T-16` | A host-limited skip SHALL be reported as unverified, never `Pass`. | the pty harness is POSIX-only; `nt` skips |
| `T-17` | Property-based, mutation and coverage evidence is unavailable on this host. | `hypothesis`/`mutmut`/`coverage` absent; recorded as a verification limitation |

## 32. `documentalist` — documentation and release

Fourteen notes, one per increment, one writer each with a reviewer who is never that writer (`D-58`). Four v4 register checks aimed at files no increment creates (`docs/tasks/achat-web-cli.md`, `-i0.md`, `-intake.md`) and two were satisfied at base by a substring (`void` in "voids") or a non-moving count (`ef668c20` → 9).

| ID | Rule | *Check:* |
| --- | --- | --- |
| `DOC-01` | Every increment SHALL carry exactly one note, and the plan SHALL enumerate the set. | 14 = 14 |
| `DOC-02` | A note SHALL be named for its increment and branch. | set difference → empty |
| `DOC-03` | A `*Check:*` SHALL name a carrier the plan creates and fail at the base when the obligation is unmet. | four checks re-aimed |
| `DOC-04` | No note SHALL be written by the role that approves its dimension. | no writer in its own reviewer column |
| `DOC-05` | The register SHALL be seeded once and restated byte-identically. | `i0a` seeds it; every later note matches |
| `DOC-06` | A citation fixing a release number SHALL state its own count. | `grep -c 'v2\.4\.0' acpgen2-plan.md` → 4 |
| `DOC-07` | A version document SHALL be read by a committed check before it exists. | a predicate row; today 0 tests mention `v2.4.0` |
| `DOC-08` | A correction of fact SHALL have a landing, a writer and a check that reddens before it. | its own note, before `I8` |
| `DOC-09` | A `spec/` note SHALL record the `SE` status limb by limb with the command. | `SE-2` → `C1`, `SE-1` → `I8` |
| `DOC-10` | The report home SHALL be stated identically in three carriers. | `grep -c 'will be its only writer' achat-monitoring.md` → 0 |
| `DOC-11` | The purchase pointer SHALL be one heading, unnumbered or numbered, never a sentence. | `resolve(...)` → 1 |
| `DOC-12` | A reserved topic SHALL be cited by its identifier in the same sentence. | `BLK-WEB-PAY` present |
| `DOC-13` | A contribution record SHALL name the run, step, attempt and status that produced it. | `762d8fdd1188 / plan / attempt 4 / passed` |
| `DOC-14` | Every count SHALL reproduce from its own command. | `Ran 108`; `SEC-WEB-1` → 3; `ef668c20` → 79 in 10 files; `Security` → 421 |

Documentation gate **WITHHELD** on `DOC-01`…`DOC-14`.

## 33. `product_designer` — user interface (required, rule 3)

Seven blocking findings, none carried by `PD-01`…`PD-07`.

| ID | Rule | *Check:* |
| --- | --- | --- |
| `PD-08` | Hunk C SHALL be one numbered `###` heading after hunk B, and `DECLARED_HEADINGS` SHALL stay 9. | `grep -c '^### 11\.4 Component specification of the purchase component$'` → 1; `^### 11\.` → 4; `heading_set_delta` → no change |
| `PD-09` | Both gate prompts SHALL be committed verbatim and asserted by a row; gate 2 SHALL name title, vendor and integer price and contain `payment`. | the two prompt greps → 1 each; first lines differ |
| `PD-10` | Six columns in order at 80/120/200 with the pinned widths, no truncation, a real hanging indent. | lines 77/114/196; every continuation's lead ≥ the first's; `achat.presentation.wrap` reddens |
| `PD-11` | One function SHALL produce both score renderings; five cells in each channel; an unanalysed offer renders `-`. | `len(cells) == 5`; `★+☆ == 5`; `type(note) is int` on analysed offers only |
| `PD-12` | One row SHALL assert the report's document structure on bytes, and every rendered subject SHALL read `blocked (BLK-WEB-RENDER-ACHAT)`. | the six asserted items; no `Pass` beside `rendered` |
| `PD-13` | A purchase checklist row MUST NOT reuse a pinned `sc` key; the baseline is 56. | verdict map has one key per row; `grep -c '55 checklist rows'` → 0 |
| `PD-14` | The two design tests SHALL each have one named writer, and the two new artefact families SHALL each have an asserted set. | one owner row each; `demo-achat/expected` count declared |

The checklist page holds **56** rows, not 55; its six `BLOCKED_SUBJECTS` keys are pinned to `blocked (BLK-WEB-RENDER)`, so a purchase row keyed `1.4.3` with the ACHAT token collapses the verdict map (simulated). `achat.presentation.wrap` is measured defective at `:39` (three lines, every lead 2), while `acpgen/selection.py:321-324` is the correct copy target; `acpgen/diff.py:263-272` truncates and must not be copied.

## 34. Revision v6 — the wave frame (`team_lead`)

Two waves, delta only. Wave 1 (`analyst`, `architect`, `spec_specialist`, `itso`) decides the shape; wave 2 (`developer`, `tester`, `documentalist`, `product_designer`, `dba_dwh_specialist`) executes and verifies, focused by wave 1. Nested delegation was not exercised: the primary thread dispatched each assignment, and every seat returned. Ten seats delivered, none unavailable. `product_designer` is required again (rule 3), because the delta rewrites both gate prompts, the console marker and the report page set.

| ID | Ruling | Owner | Lands |
| --- | --- | --- | --- |
| `TL-23` | Supersede, never delete: request §2.5, §4's action layer, §5.5's action generation and §7.8's cart step are superseded, recorded as a named deviation authorised by `OD-10`; the request file stays byte-unchanged. | `analyst` | `D-76` |
| `TL-24` | `statut` keeps the request's four declared words; the reachable set is `{recommande, confirme, echec}`; `commande` is assigned by no path and rendered nowhere; `confirme` = authorisation recorded, nothing executed; refusals keep `recommande` with rc 3. | `analyst`, `dba_dwh_specialist` | `AW-R-42`, `DBA-22`, `D-77` |
| `TL-25` | Gate 2 survives and the action surface does not: no cart, no checkout, no adapter, zero action calls; `STEP_NAMES` keeps its nine names; `achat_web/actions.py` is not declared; no dormant module, no standby import. | `architect` | `AR-20`, `D-78` |
| `TL-26` | Gate 1's intended behaviour: confirm (`y`/`Y`/`yes`, or `--yes` for gate 1 only), select another retained offer by rank `1..N` (rank 1 keeps `Recommended`, the selected offer gets a distinct marker and inherits the confirmed role only), or abort (`n`, empty, EOF, out-of-range after the declared retry) with rc 3, `statut` `recommande` and the report still rendered; non-TTY without `--yes` fails closed. | `analyst`, `product_designer` | `AW-R-43`, `D-79` |
| `TL-27` | "Modifie" cannot mean editing criteria, re-running plan or fetch, editing an offer or a note, a multi-offer or multi-quantity cart, or a free-text override; it means substitution inside the retained ranked set. | `analyst`, `product_designer` | `AW-R-44` |
| `TL-28` | The `SE-2` re-issue is a count-neutral value substitution inside authority lines 1075-1084: no new item, keyword or `*Check:*`, `C1` stays 15/15/15, `S1` 23, `AMENDED_BLOCKS` unmoved, `^### 11.` 2 → 4. | `spec_specialist`, `itso` | §7.1 |
| `TL-29` | The re-issue must not re-arm itself: the issuing landing is consumed, the earlier event moves to the next landing touching the same file's security clause set, and the expiry is a full `Z` instant strictly later than the landing. `SE-1` is re-issued at `I8`, never left to expire. | `itso` | `D-80` |
| `TL-30` | The acceptance set stays closed at thirty-four rows; no `AC-35`. Superseded by the reconciliation below on the **number of rows amended**. | `tester` | §8.1 |
| `TL-31` | Every supersession sentence names `BLK-WEB-PAY` in the same sentence; a claim of a cart, checkout, order, purchase or `commande` state is forbidden; `AC-27`'s same-sentence rule extends to the supersession carriers. | `documentalist`, `itso` | `DOC-22` |

The frame also rules that the "pin findings into the requirements before review" obligation of `AGENTS.md` binds this revision: every blocking delta finding lands as a rule with a keyword, an identifier and a check in `spec/achat-web.spec` at `I1`, before the reviewed plan is submitted; the request is never edited; the authority write carries no new rule body.

## 35. `analyst` — requirements (wave 1)

The clause trace is **re-derived with its own recipe**: `grep -c '^- ' spec/achat-web-cli.spec` → **47**; the numbered items of §5 → **5**; of §7 → **9**; total **61**, not v5's unsourced 59. Four are superseded (`:13`, `:45-46`, `:67`, `:102`), eleven partial, forty-six intact. Request §14 loses no criterion: §14.4 and §14.5 narrow; the other four stand.

| ID | Rule | *Check:* | Lands |
| --- | --- | --- | --- |
| `AW-R-41` | The supersession SHALL be stated once in one sentence naming `BLK-WEB-PAY`, and restated byte-identically, in the guide, the version document, note `i8` and the intake deviation row. | every occurrence of the four locators shares its sentence with `BLK-WEB-PAY`; a sentence adding "the cart is prepared" reddens | `I0a`, `I1`, `I8` |
| `AW-R-42` | `statut` SHALL keep four declared words and exactly three reachable ones; `commande` MUST NOT be assigned or rendered; `confirme` means authorisation recorded and nothing executed. | three producers and zero for `commande`; exercised-path set equality | `I1`, `I5`, `I6b` |
| `AW-R-43` | *Given* the analysed retained set and a TTY, *when* gate 1 presents rank 1 with score, integer price, vendor and delivery mode, *then* exactly three outcomes exist (confirm, select `1..N`, abort); the selected offer inherits the confirmed role only; an unanalysed `-` offer is not selectable; the marker rides an existing cell. | the accepted input language, the `N` bound, both labels in both channels, the inherited field set, the rc-3 triple | `I1`, `I6a` |
| `AW-R-44` | Gate-1 input MUST NOT be read as an edit; the accepted language is exactly `{y, Y, yes, 1..N, n, empty, EOF}`. | parser token-set equality; `2:3`, `2 299.99`, `budget=200`, `2x` each redden | `I6a` |
| `AW-R-45` | Every acceptance row whose request unit this delta supersedes or narrows SHALL be re-cited to the surviving behaviour. | no row cites §7.8 (`grep -c '§7.8'` → 0 in §8.1); `AC-05` cites §14.5, §11 and `BLK-WEB-PAY` | `I6b` |
| `AW-R-46` | Invalid gate-1 input SHALL be retried **exactly once** before aborting, so a typo is separated from an intentional abort and the reddening control stays deterministic. | two reads for one invalid answer, three for two, rc 3 at the second | `I6a` |
| `AW-R-47` | The run document SHALL carry the confirmed offer's identity and delivery mode (`offre_confirmee_id`, `rang_confirme`, `mode_livraison`), because after substitution `recommandation.offre_id` no longer names it. | `JSON_KEYS` equality reads 11 keys; a rank-2 run reports `offre_confirmee_id != recommandation.offre_id` | `I2a`, `I6a` |

Blocking: the amended-row set of `TL-30` is short by `AC-27` and `AC-32`; the delivery mode has no carrier once the action envelope is gone; the confirmed offer has no identity in the request's document. Contradictions found in v5: `D-54`, `D-33`, `D-20`, `D-64`, `AC-09`, `AC-15`, `AC-27`, `AC-32`, `AC-34`, and `ACW-22` whose oracle is already satisfied at base (`grep -c 'commande' spec/achat-web-cli.spec` → 4).

## 36. `architect` — design and interfaces (wave 1)

The declared set is fifteen, arithmetic shown from the sixteen names of plan §5: `actions.py` leaves and no survivor absorbs it. The count "sixteen" is carried at three further plan sites and once in `DV-23`; "fifteen" appears nowhere. `STEP_NAMES`, the nine-step run, the layering test and the exit table's membership are unaffected. A removal cannot add an import member, but the import-set *measurement* fails today: `tests/support/staticscan.imported_modules` truncates at the first dot (`['achat']` against `[('achat.monitoring.record','Store'), ('achat.monitoring.redact', None)]`).

| ID | Rule | *Check:* | Lands |
| --- | --- | --- | --- |
| `AR-20` | The declared set SHALL be exactly fifteen and every carrier of the count SHALL agree with it. | `git grep -c 'sixteen' -- achat_web` → 0; `len(DECLARED_MODULES) == 15`; the plan's §5 enumeration, comma-split, equals the same fifteen names, so the count is never asserted from prose alone | `I2a` |
| `AR-21` | The set SHALL live in exactly one literal, `achat_web.config.DECLARED_MODULES`, and the file-set equality SHALL be measured at the greatest creating landing. | one declaration; `len == 15`; every name maps to a file; the fifteen landing rows' maximum equals the equality's landing | `I2a`, `I7` |
| `AR-22` | Exit `3` SHALL have exactly one declaration site and no module MAY re-declare the four base codes. | one `EXIT_*` reading `3` in `achat_web`; the base four absent; a second assignment reddens | `I2a` |
| `AR-23` | A gate refused for want of a terminal MUST fail closed with rc `3` and MUST NOT route through `achat.presentation.require_tty` unchanged, whose `InteractiveError` carries `exit_code = 2`. | non-TTY gate-1 run → rc 3, zero stdin reads; the unwrapped call reddens at rc 2 | `I6a`, `I6b` |
| `AR-24` | Every declared module SHALL be import-reachable from `achat_web/__main__.py`; an unreachable module MUST NOT be declared and no module MAY carry a seam no path calls. | closure equality, orphans 0; a planted unreferenced `actions.py` reddens | `I2a`, `I7` |
| `AR-25` | The import-set equality SHALL be measured on `(level, module, name)` triples, never through `staticscan.imported_modules`. | exact equality against the five declared members; the helper path is red on correct code | `I2a`, `I7` |
| `AR-26` | The payment guard SHALL be proven as an absence: no function transitively called from gate 2 MAY reach a transport. | gate-2 closure ∩ `{fetch, urllib, socket, subprocess, webbrowser}` = ∅; a planted call reddens | `I6b` |

After `TL-25` no standby or dormant surface is legal, and the test is reachability, not naming: a declared-but-uncalled module reinstates the seam the ruling deletes. `predict_api` binds nothing — measured zero hits in tracked sources — so `AR-24` governs.

## 37. `spec_specialist` — the specification gate (wave 1)

Gate **WITHHELD**. `C1`'s `SE-2` is stated field by field: `Subject`, `Residual scope (8 items)`, `Owner` verbatim; `Expiry (UTC)` re-issued; `Expiry, earlier event` limb (a) byte-identical, limb (b) re-keyed to the first write under `spec/` **after** the issuing landing, limb (c) verbatim; `Reopen trigger` verbatim. No cell may carry a keyword, an `OD-`, a `BLK-WEB-` or a `v2.4.0` token, and limb (a) must stay byte-stable (`grep -c 'Version. row is not .v2.3.0'` → 2). The count proof holds: items 14 → 15, keywords 14 → 15, `*Check:*` 15 → 15, `^### 11.` 2 → 4, `S1` 23, `AMENDED_BLOCKS` ten entries.

| ID | Rule | *Check:* | Lands |
| --- | --- | --- | --- |
| `SS-15` | The retirement count SHALL be carried by a line-anchored pattern that cannot match its own line: `grep -c '^\*\*DEV environment'` → 0 after `C1`, 1 at `1aaa4e2`. | the planted pattern in the hunk's own `*Check:*` line reddens the `→ 0` claim, so the pattern is line-anchored on the subject | `I0b` |
| `SS-16` | A value substitution in an accepted risk's fields SHALL move every carrier the authority's check names, in one landing. | `test_release_docs` three-way cell equality green after `C1`; an authority-only edit reddens | `I0b` |
| `SS-17` | Authority text SHALL name its landing by observable property, never a plan token or its own SHA. | `grep -cE 'C[12]'` → 0 in the changed range; a planted `C1` reddens | `I0b` |
| `SS-18` | An expiry cell SHALL carry a full `YYYY-MM-DDTHH:MM:SSZ` and name the act that set it. | the form assertion plus a bare-date control | `I0b` |
| `SS-19` | A re-issue landing that itself fires the earlier event SHALL re-key that event in the same write. | `SE-1`'s cell at `:1096` against the `I8` `Version` move | `I8` |
| `SS-20` | A plan `AC-nn` SHALL NOT be bare where the authority cites the same token for another check; seven collisions are measured. | the identifier-collision scan | `I0b`, `I1` |
| `SS-21` | Every measured value SHALL name its commit, and a superseded measurement SHALL be replaced rather than carried. | at `d0341de` the pin reads `OK`, and the component-spec set is **2** | revision |

Three corrections to `TL-29` were accepted in the reconciliation: the authority cannot name `C1`; excluding `C2` is vacuous because its file set holds no `spec/` path; and `SE-1`'s `I8` re-issue is born expired unless `W2` re-keys its earlier-event cell in the same write.

## 38. `itso` — security (wave 1)

**Verdict WITHHELD** at `5364a72a…` / 3251. A re-issue that keeps limb (b) unchanged expires on arrival, so the re-issue must name its issuing landing consumed and scope the limb to the **file** `spec/acpgen_and_monitor.spec`, never the directory — `I1` lands another security-bearing file under `spec/`.

| ID | Rule | *Check:* | Lands |
| --- | --- | --- | --- |
| `IS-SEC-10` | The re-issued blocks SHALL name the issuing landing consumed, scope the earlier event to the authority file, re-arm only on the next landing touching that file's security clause set, end at `W2` by limb (a), make `SE-1`'s cell self-contained by quoting limb (a) alone, and add, delete or rename no field row. | the two cells contain `consumed` and the file path and no bare `spec/`; `test_release_docs` field equality, identifier set and ceiling count green in all three carriers | `I0b`, `I8` |
| `IS-SEC-11` | `SE-2`'s expiry SHALL read `2027-02-06T00:00:00Z`, strictly later than every non-ceiling bound and earlier than the delegated ceiling; `SE-1`'s `I8` instant SHALL be strictly later than it. | the parsed cell satisfies `2027-02-04T00:00:00Z < cell < 2027-03-06T00:00:00Z` and the full-`Z` form; re-using the ceiling reddens the upper bound | `I0b`, `I8` |
| `IS-SEC-12` | Hunk B's `Evidence` cell MUST NOT cite the blob its own landing produces; it cites the verdict in force at authorship and the two carriers that complete the citation. | the cell holds the superseded blob and both paths, and no 40-hex token | `I0b`, `I8` |
| `IS-SEC-13` | The supersession SHALL carry its own deviation-class identifier, distinct from the four `BLK-WEB-` ids, with no expiry and a reopen condition; `BLK-WEB-PAY` stays the rail's reservation; a fifth register row is forbidden. | the same-sentence scan finds the identifier and `BLK-WEB-PAY`; `AC-23` still counts four rows | `I0a`, `I8` |
| `IS-SEC-14` | The tree SHALL contain no payment rail, credential or order: fifteen modules, five imports, a zero-hit payment-vocabulary scan, zero adapter constructions on **every** path including an accepted `pay`, and `confirmation_paiement` false everywhere. | `AC-05` absence proof and `AC-11` key equality, extended to the accepted path | `I6b`, `I7` |
| `IS-SEC-15` | Redaction and logging obligations survive the surface's removal: the PAN sentinel stays, URLs are traced but never enveloped, and the word `commande` renders nowhere. | `AC-10` green; zero payment-vocabulary keys; zero `commande` in the report and console goldens | `I6b` |

Measured corrections to v5: `SECRET_KEYS` holds **19** names, not 20, with an empty intersection against a thirteen-name payment vocabulary; `redact_text` returns a PAN, a spaced PAN, an IBAN and a `CVV` unchanged; a serialized URL token still breaks `json.loads`. The mandatory vulnerability consultation was performed: NVD, OSV and the EPSS model page reached; the EPSS API, both CISA KEV endpoints and the PSF security page unreachable, recorded as a documented gap, so no closure rests on them and `SEC-ADV-1` keeps the verdict withheld. No dependency is added by this delta.

## 39. `developer` — implementation feasibility (wave 2)

**Implementable.** The delta adds no mechanism: it deletes one module, one action surface and one reachable value, and re-points carriers that already exist. What cannot be verified on this host is the accepted-`pay` terminal half; the absence proof does not need a TTY.

| ID | Rule | *Check:* | Lands |
| --- | --- | --- | --- |
| `DV-28` | The retirement check SHALL use a pattern that cannot match its own spelling; an in-memory `C1` simulation leaves exactly one line carrying the retired phrase — the hunk's own check line. | simulated post-`C1` text → 0; `git show 1aaa4e2:…` → 2 as the positive control | `I0b` |
| `DV-29` | The `SE-2` re-issue SHALL be one byte-identical substitution in the three carriers that `test_release_docs` compares, in one commit with two writers, leaving no red intermediate tree. | `test_release_docs` `OK`; an authority-only edit reddens both equalities | `I0b` |
| `DV-30` | Exit `3` SHALL be declared once in `achat_web/errors.py` and translated at both gates; `achat/errors.py` stays byte-unchanged and carries no `3`. | non-TTY run → rc 3, `statut` `recommande`, report present; the unwrapped call reddens at rc 2 | `I6a`, `I6b` |
| `DV-31` | The file-set equality SHALL be an equality with the AST import closure, asserted non-empty first and measured at the greatest creating landing. | declared 15 `==` files on disk `==` closure; a docstring-only `actions.py` and an unimported `standby.py` each redden | `I2a`, `I7` |
| `DV-32` | `pay` keeps its name and changes its producer: the step records the gate-2 read outcome, writes no transport and leaves `confirmation_paiement` false on every path. | the nine names plus the `pay` terminal; `pay → payment` reddens | `I6b` |
| `DV-33` | Gate 1 SHALL be one pure parser with one retry and the token set of `AW-R-44`; `--yes` is argv and satisfies gate 1 only. | read-count assertion and token table; a parser accepting `pay` or `N+1`, or reading three times, reddens | `I6a` |
| `DV-34` | `AC-05`'s guard SHALL become an absence proof: a `sys.addaudithook` over the accepted path records zero transport events. | zero events; a planted `urlopen` fires four and a `subprocess.run` fires one — the two controls | `I6b` |
| `DV-35` | `JSON_KEYS` SHALL be one literal eleven-tuple carrying the confirmed-offer identity; `mode_livraison` MUST NOT enter `OFFER_FIELDS` and has one declared default in `config.py`. | set equality both ways; dropping `rang_confirme` reddens `AC-07`; a delivery mode in `OFFER_FIELDS` reddens `AC-15` | `I2a` |

Stale facts the delta inherits: `I0b` starts **green** (the pin reads `Ran 26 … OK` at `d0341de`), the `CHANGELOG` anchors are `Changed` 167 and `Security` 490 at this tip, and the component-spec set is **2**, so `AC-24`/`I1a` starts at one unnamed spec rather than vacuously green.

## 40. `tester` — verification (wave 2)

Thirty-four rows before and after: no `AC-35`, and zero rows assert a cart, a purchase order or a `commande` state.

| ID | Row amended | What the row now asserts, with its control | Landing |
| --- | --- | --- | --- |
| `T-19` | `AC-05` | the action surface absent rather than spied: a non-empty module universe asserted first, a zero-hit transport construction scan over the closure reachable from `achat_web.cli.main`, and both booleans false on **every** exercised path including an accepted `pay`; a planted `True` and a planted `socket.socket()` redden | `I6b` |
| `T-20` | `AC-09` | the exit table's closed set `{0,1,2,3,130}` with each code produced, one declaration site for `3`, and no bare `return 3`; abort returning the usage code reddens the set, a `require_tty` passthrough reddens at rc 2 | `I6a` |
| `T-21` | `AC-11` | four declared, three reachable, zero `commande` assignment and zero rendering, and one **twenty-name** envelope equality; today's row names seven keys where `D-61` names eleven — containment, which `T-07` forbids | `I7` |
| `T-22` | `AC-21` | the count-neutral substitution, the file-scoped limb, the instant ordering, and the three-carrier equality, with an authority-only edit as the reddening control | `I0b` |
| `T-23` | `AC-22` | `SE-1` not born expired: `W2` re-keys the earlier-event cell in the same write, `spec_release('.')` reads `v2.4.0`, the document exists and one predicate reads it | `I8` |
| `T-24` | `AC-27` | the same-sentence rule extended to the supersession carriers, with the carrier count asserted non-empty first and measured at `I5` **and** `I8`, because the guide and the version document do not exist at `I5` | `I5`, `I8` |
| `T-25` | `AC-29` | the register's six names exactly, four `Evidence` cells, and the deviation identifier absent from the register; a fifth item reddens | `I0b` |
| `T-26` | `AC-32` | two labels, two offers: rank 1 keeps `Recommended`, the selected row carries a distinct marker, and both live inside the offer table | `I6a` |
| `T-27` | `AC-34` | the full gate-1 matrix: confirm tokens, `--yes`, rank `1..N`, `n`, empty, EOF, out-of-range with exactly one retry, and non-TTY fail-closed with no stdin read; prompt counts 1/2/3 for zero/one/two invalid answers | `I6a` |

`T-28` rules on the reconciliation: the amended set is **ten** rows — `AC-05`, `AC-09`, `AC-11`, `AC-21`, `AC-22`, `AC-24` (factual), `AC-27`, `AC-29`, `AC-32`, `AC-34` — with `AC-23` confirmed unchanged, so `TL-30`'s "four" is superseded inside the same revision. Two rows also move landing: `AC-27` and `AC-32` cannot be observed at `I5` as v5 placed them.

## 41. `documentalist` — documentation and release (wave 2)

| ID | Rule | *Check:* | Lands |
| --- | --- | --- | --- |
| `DOC-18` | The supersession SHALL be one deviation row, identifier `DEV-WEB-1`, naming §2.5 (`:13`), §4's action layer (`:46`) and §7.8 (`:102`) as one superseded action, with its authority, a reopen condition and expiry `none`; it MUST NOT be a fifth register row nor a `REG-nn` row. | one row with four non-empty cells; zero occurrences in the authority | `I0a` |
| `DOC-19` | The `SE-2` re-issue SHALL be a whole-cell substitution, prose included, in the authority and the two restating carriers, because each cell today ends "approved at plan revision v12 and not re-derived at the landing". | the three-way cell equality green with the new instant three times; the ceiling count falls by one in each carrier, so its `≥ 2` assertion survives | `C1` |
| `DOC-20` | Note `i0b`'s `SE` block SHALL name the three carriers **and** the closure note's own row that restates the ceiling. | the restating sentence is absent after the landing | `I0b` |
| `DOC-21` | `W2` SHALL re-key both earlier-event cells in all three carriers in the same write. | the three "not `v2.3.0`" counts fall to 0 while the six-field equality stays green | `I8` |
| `DOC-22` | The permitted sentence SHALL be replaced verbatim and the forbidden set SHALL gain five families. | `SameSentence` with `scanned ≥ 3` asserted first; a blanket-conformance sentence reddens | `I5`, `I8` |
| `DOC-23` | The guide SHALL state request §7.7's intended behaviour as a decision and the three reachable values. | one sentence citing §7.7 and the substitution bound; a guide sentence offering a product outside the ranked set reddens | `I8` |
| `DOC-24` | The three answers SHALL be recorded as answered, so v5's open-item carriers are corrected. | zero `**open**` markers and zero "only these three" | `I0a` |
| `DOC-25` | The register seed SHALL enumerate fourteen `REG-nn` rows with the record's eight cells, the three answers each owning one row. | fourteen rows both ways; fifteen or thirteen reddens | `I0a` |
| `DOC-26` | `CHANGELOG` bullets SHALL use the anchors measured at the landing, and the historical sentence SHALL be annotated with the file's own idiom rather than rewritten. | the delta bullet is one line under the measured first `### Changed` block; the ceiling count in `CHANGELOG` is unchanged | `C1` |
| `DOC-27` | Version document §6 SHALL carry the four reservation rows plus the deviation row with expiry `none`, and §9 the extended forbidden set and the three-value claim. | five reservation rows; §9 names the five forbidden families | `I8` |
| `DOC-28` | Three measured corrections SHALL replace v5's figures: `SECRET_KEYS` 19, the `ACW-22` oracle satisfied at base, and the component-spec set at 2. | each value reproduced; the v5 figures redden | `I1a`, `I2a` |

Eleven of the fourteen notes change; the version document changes at §6 and §9; `docs/releases/v2.3.0.md` receives a correction of fact (`D-38`).

## 42. `product_designer` — user interface (wave 2, required)

| ID | Rule | *Check:* | Lands |
| --- | --- | --- | --- |
| `PD-16` | The report page set SHALL be the arms of the single entry point, derived rather than typed: two statuts plus three failure motifs, **five** pages, under the invariant that the failure motif exists exactly when the status is `echec`; abort, dry run, decline and confirmed rank are cells, not pages. | five page headings and one `len(PAGES) == 5`; adding a cart page or a bare failure page reddens | `I4`, `I5` |
| `PD-17` | No rendered or emitted artefact SHALL contain the word `commande`. | zero hits over the preview bytes and the JSON value sweep; the component spec carries it only in the supersession rule | `I1`, `I5` |
| `PD-18` | Gate 1 SHALL be committed byte-identical as five lines, with the rank bound rendered from the retained count and no typed `2-5`. | five asserted strings; a three-offer run renders `2-3`; a hard-coded bound reddens | `I4`, `I6a` |
| `PD-19` | The retry SHALL be declared and bounded at one, and every rc-3 path SHALL print exactly one epilogue line naming the outcome and the report path. | two invalid answers → rc 3, `statut` `recommande`, report written, one epilogue; an unbounded retry hangs and a first-invalid abort reddens | `I6a` |
| `PD-20` | Gate 2 SHALL name product, vendor, integer price and delivery mode, carry the literal `pay` case-sensitively and the word `payment`, refuse `--yes`, and fail closed without a terminal. | the two blocks' first lines differ; `PAY` declines; the piped run refuses without reading | `I6b` |
| `PD-21` | The selected-offer marker SHALL ride the existing rank cell in both channels with one legend line, never a seventh column and never colour alone. | five rank-cell states; a new column reddens `AC-07`, a dropped `Recommended` reddens `AC-32` | `I4`, `I5` |
| `PD-22` | `mode_livraison` SHALL be a run-document scalar with a closed four-value vocabulary, absent from the offer key set and `null` before acceptance. | key equality both ways; an offer carrying it reddens; a pre-acceptance non-null reddens | `I2a`, `I4` |
| `PD-23` | The design artefacts, the checklist and the equalities SHALL be written as stated, keeping `DECLARED_HEADINGS` 9, `surface:` 5, as-built 7, demo expected 17 and the checklist at 56 rows. | the two design modules green in the same commit; the purchase verdict map keyed separately from the pinned blocked keys | `I4`, `I5` |

v5's "six terminal renders" is rejected as a typed number: the cart page leaves with `commande`, and the three non-acceptance states become cells of the `recommande` page.

## 43. `dba_dwh_specialist` — data and pipeline (wave 2)

Dropping the action surface changes no table, no step, no `USER_VERSION` and no migration: a nine-step run still fits (`1/9/9/0`, `views.run_state → completed`), and everything the delta adds is a value inside the existing code-only envelope.

| ID | Rule | *Check:* | Lands |
| --- | --- | --- | --- |
| `DBA-22` | `statut` SHALL be validated against exactly the three assignable values while the request's four stay declared. | the assignable set equality, the declared-minus-assignable difference, and a zero `commande` scan over the six terminal report byte sets | `I2a`, `I5`, `I6b` |
| `DBA-23` | The delta SHALL NOT alter the schema, the user version, the step names or the identity gate. | the nine-step replay, nine `sqlite_master` objects, `user_version 1`, the identity refusal on a bumped version, all nine names passing the component validator | `I2a`, `I7` |
| `DBA-24` | The envelope SHALL be redacted on the object graph and be a fixpoint, with both base defects registered and never cited as repaired. | `fixpoint True` and a parseable document both sides; a raw URL and an unredacted password each redden | `I6b`, `I7` |
| `DBA-25` | The writer SHALL refuse an out-of-domain status **before** the `UPDATE`, because a planted `commande` is itself a redaction fixpoint and the schema carries no `CHECK`. | planted value → `UsageError` and zero stored rows; with the guard removed one row lands and the domain assertion reddens | `I2a`, `I5`, `I6b` |
| `DBA-26` | The envelope MAY carry `rang_confirme` and `offre_confirmee_id`, both derived; it MUST NOT carry the delivery mode, a title, a vendor, a URL or a justification. | the intersection equality with the five forbidden names is empty; a planted delivery mode reddens | `I2a`, `I6a` |
| `DBA-27` | The terminal envelope SHALL be one literal twenty-name equality, with the five counters named once and both confirmation booleans present. | key equality both ways after an accepted `pay`, zero unfinished steps, zero secret-family hits across state root, transcripts, report and stdout | `I6b`, `I7` |

## 44. Project Lead — reconciliation of revision v6

The wave-1 rulings are carried with four corrections and three additions; `TL-30` is superseded inside the same revision. Every blocking finding of both waves is folded as a decision below or as a plan row.

| ID | Decision | From |
| --- | --- | --- |
| `D-76` | `OD-10` lands as a **named deviation, never a deletion**: identifier `DEV-WEB-1`, no expiry, one reopen condition, authority `OD-10`, one authoritative sentence naming `BLK-WEB-PAY` in the same sentence, restated byte-identically in the guide, the version document, note `i8` and the intake row; the request file stays byte-unchanged. | `TL-23`, `AW-R-41`, `DOC-18`, `IS-SEC-13` |
| `D-77` | `statut` has four declared values and three assignable ones; the writer validates before the write; `commande` is reached by no path and rendered nowhere; `confirme` is set only by an accepted `pay` and means authorisation recorded with nothing executed; **a refusal at either gate keeps `recommande`**. | `TL-24`, `AW-R-42`, `DBA-22`, `DBA-25` — the developer's contrary reading of a declined gate 2 is **rejected** |
| `D-78` | The action surface is absent, not dormant: `achat_web/actions.py` is not declared, the set is fifteen, no standby import and no seam no path calls exists, and the guard is proven by absence with zero transport constructions on every path. | `TL-25`, `AR-20`…`AR-26`, `DV-34`, `T-19` |
| `D-79` | Gate 1's intended behaviour is `AW-R-43`/`AW-R-44` verbatim, with `AW-R-46`'s **single retry**, the marker of `PD-21`, and **rc 3 for every gate refusal including a missing terminal** — the product designer's rc 2 for a non-TTY gate 2 is rejected, because a gate refusal is not a usage error. | `TL-26`, `TL-27`, `PD-19`, `PD-20`, `AR-23`, `T-27` |
| `D-80` | `SE-2` is re-issued at `C1` to `2027-02-06T00:00:00Z` and `SE-1` at `I8` to `2027-03-06T00:00:00Z`; each names its issuing landing consumed, scopes the earlier event to the authority file and to the next landing touching its security clause set, carries no new field and no keyword-bearing item, and is restated in all three carriers in the same landing. | `TL-28`, `TL-29`, `IS-SEC-10`…`IS-SEC-12`, `DOC-19`…`DOC-21`, `SS-15`…`SS-19`, `DV-28`, `DV-29` |
| `D-81` | The delivery mode is a **run-document scalar** with a closed four-value vocabulary, in the JSON key set and absent from the offer key set and from the redaction envelope; the confirmed-offer identity is `offre_confirmee_id` plus `rang_confirme`, both derived, in both sets. | `AW-R-47`, `PD-22`, `DBA-26`, `DV-35` |
| `D-82` | Exit `3` has exactly one declaration site, `EXIT_DECLINED` in `achat_web/errors.py`, and both gates translate into it; `achat/errors.py` stays byte-unchanged; `AR-08`'s prohibition is amended to "no re-declaration of the four base codes". | `AR-22`, `AR-23`, `DV-30`, `T-20`, `PD-19` |
| `D-83` | The acceptance set stays closed at **thirty-four rows** and **ten rows are amended** — `AC-05`, `AC-09`, `AC-11`, `AC-21`, `AC-22`, `AC-24`, `AC-27`, `AC-29`, `AC-32`, `AC-34` — with `AC-23` unchanged; `AC-27` and `AC-32` move landing. | `T-19`…`T-28`, `TL-30` superseded |
| `D-84` | The report page set is **derived** from the render entry point — two statuses plus three failure motifs, five pages — and no count of pages, modules, envelope keys or rows is typed ahead of its landing. | `PD-16`, `D-50`, `D-71` |

Measured corrections folded into the revision rather than carried: the pin is **green** at `d0341de` (`Ran 26 … OK`) and the branch is **published** (`0 0`), so v5's red-tree premise and its `0 4` position are replaced; the component-spec set is **2**, so `AC-24` reads 2 → 3; the `CHANGELOG` anchors are `Changed` 167 and `Security` 490 at this tip; `SECRET_KEYS` holds **19** names; the `ACW-22` oracle is satisfied at base and is withdrawn.

# Plan review of revision v6 — the plan-review step of 2026-12-06

## 45. The frame (`team_lead`)

Revision v6 was reviewed read-only, not rebuilt. Two rules governed the pass: **reuse** the recorded contribution of every seat (`§23`–`§44`) rather than re-asking for what was already delivered, and **follow up** only where the recorded text left a material gap. Four waves resulted:

- **Wave 1** — `team_lead` (reconcile the draft against all ten recorded contributions, name the remaining gaps and rule on gate-readiness) and `product_designer` (scope test: does a design seat have impact here, and is the design dimension fully carried).
- **Wave 2**, focused by wave 1 — `analyst`, `spec_specialist`, `itso`, `developer`, `tester`.
- **Wave 3** — `dba_dwh_specialist`, on the one question wave 2 could not settle inside its own dimension: the delivery mode has no declared source.
- **Wave 4**, on the v7 text — `architect` and `documentalist`, whose dimensions the folded delta moves and who had not yet ruled on it.

Ten consultations in four waves — the frame and the reconciliation plus nine seat consultations — five of them on subjects no earlier pass had opened. Nested delegation was not exercised: the primary thread dispatched every assignment, one generic child per role, each given its role id, the exact `agents/<id>.md` path and the order to read `AGENTS.md` first. No seat was unavailable. `product_designer` is **required** (rule 3): the task ships a terminal dialogue and a visual deliverable, so a "no design impact" finding would have been wrong, and the seat rules explicitly that it would have been (`§46`).

The frame's own ruling: **v6 is not approvable as written**, and not because its substance failed. Nine blocking defects came from the governance and specification dimensions, six from design, five from requirements, six from verification, six from implementation, six from security, one from data — and all but the data one were carrier, count or landing defects rather than decisions.

## 46. `product_designer` — user interface (wave 1, required)

Scope test, ruled explicitly: "no design impact" would be **wrong** here. Request §1 fixes two simultaneous presentations (terminal and a standalone static page), §2 the star note and the structured comparison, §8 the report's content, §7.7 as stated by `D-79` a two-gate terminal dialogue. Rule 3 binds, and v6 carries it in substance: design is a scope item, `D-42` commits the artefacts before the code, `§5` gives them one writer, `PD-01`…`PD-23` are pinned at `I1`.

| ID | Finding | Carrier |
| --- | --- | --- |
| `PD-24` | The console line at 200 columns is **198**, not 196: `2/104/10/59/8/5` sums to 188 and five two-space separators add 10; the 80/120 rows are correct and follow one rule, so the third total was typed. | `D-91` |
| `PD-25` | `AC-27` is measured at a landing where two of its three carriers cannot exist; `AC-32` conflates the report's bytes with the checklist's evidence token and bans the one remedy for a glyph-only marker. | `D-89`, `D-92`, `D-93` |
| `PD-26` | The report's user-facing content model is deferred past its carrier: no sentence, no column set, while both §7.6.2 and request §8 require them; and the tone equality `PD-06` still requires is closed over three `acpgen` modules with no growth rule. | `D-92`, `D-94` |
| `PD-27` | The as-built carrier is asserted three incompatible ways (an "amended page", an artefact list without it, `as-built:` pinned at 7); the review page has no constant and no required-field set; the checklist baseline 56 cannot survive rows being appended; a purchase row's `sc` key form is unstated; the console table has no wireframe carrier; `D-84` forbids the very counts the same table types; `demo-achat/**` could dodge the index rule with a `README.md`; `I6b` owns no design reviewer for the prompt it freezes. | `D-111`, `D-112`, `D-107` |
| `PD-24b` | Non-blocking, folded because the prompts are frozen byte-identically: the legend covered two of four rank states, the prompts use a third numbering vocabulary, and both leak `rc 3` into user prose with no diagnostic on the retry; gate 1's token set was under-specified and gate 2's offer line dropped the score gate 1 showed. | `D-109` |

Verdict recorded at the time: **design dimension not approved as carried by v6**; six blocking items, all repairable inside one revision. With them folded, the seat approves the dimension. Its "where v6 is correct" list is kept on the record: required seat and carriers, the five measured equalities, hunk C's form and `DECLARED_HEADINGS`, the star rule, the dash for an unanalysed offer, the wrap rule, both gates' safe defaults, and the refusal class of `rc 3`.

## 47. `analyst` — requirements (wave 2)

| ID | Finding | Carrier |
| --- | --- | --- |
| `AW-R-48` | Request §6's command token `achat` and §14.1's invocation are narrowed by `D-06` with no deviation, no rationale and no carrier; `achat` is the shipped monitoring console script, so the token is taken and the reason is admissible — but it must be recorded. | `DEV-WEB-2`, `D-96` |
| `AW-R-49` | Request §7.9's `statut de la commande` is narrowed by `PD-17`/`IS-SEC-15` with no deviation, and no row cites §7.9 at all. | `DEV-WEB-3`, `D-97` |
| `AW-R-50` | `--budget` and `D-30`'s precedence have **no** acceptance row; `AW-R-31` — the rule that would have caught it — was dropped from the re-derived set, and request §10.4/§5.3/§13 units have no carrier either. | `D-97` |
| `T-29p` | `AC-05`'s clause cell cites `req §14.5, §11` while the plan's own same-sentence rule requires `BLK-WEB-PAY` in that citation: the check was red on the plan that states it. | `D-101` |
| `AW-R-50b` | The clause trace's 61-unit universe excludes §6 and §10 entirely, one of its four "superseded" units is matched by no pattern, and no per-unit table exists, so the completeness claim is unfalsifiable. | `D-97`, `SS-24` |

## 48. `spec_specialist` — the specification gate (wave 2)

| ID | Finding | Carrier |
| --- | --- | --- |
| `SS-22` | The identifier collision surface is wider than recorded: seven `AC-nn` **and** four `OD-nn` tokens are cited by the authority for other checks, and §7.2's own diff check forbids exactly those tokens crossing into it. A collision map with a qualification rule is owed before `I1`. | `D-104` |
| `SS-23` | `tests/test_spec_blob_pin.py` pins two documents by construction, so `spec/achat-web.spec` at `I1` would bind a blob no constant records, and `spec/orchestrator_gui.spec` is outside the pin today with the omission invisible. | `D-103` |
| `SS-24` | §7.4 is the lone outlier at "1 today, 2 after `I1`"; its ownership bullet names two of three component specs, so `AC-24`'s predicate is unsatisfiable as written; and the pinned `DV` set imports three measured values the delta refutes. | `D-85`, `D-86` |
| `SS-25` | The gate table lists four documents while a fifth moved under `spec/` — the only file that did — and rule 11 fires on any file under `spec/`. Verdict issued: **WITHHELD** at `dd9fbb8e…`/261. | `D-87` |
| `SS-26` | `AC-29` asserts four `Evidence` cells in a register its own landing opens empty, and names a test module no increment creates. `AGENTS.md`'s pin-before-review obligation is asserted in `§12.4` and contradicted by the same sentence. | `D-88`, `D-102` |

## 49. `itso` — security (wave 2)

| ID | Finding | Carrier |
| --- | --- | --- |
| `IS-SEC-16` | `D-80` moves an operator-granted expiry **28 days earlier** and markets it as a "new dated expiry", while `SE-1`'s instant does not move at all: the constraint admits exactly one point, so `SE-1` is re-keyed, not re-issued. A shortening without a stated disclosure records a decision the approver did not make. | `D-99`, `§10.4(b)` |
| `IS-SEC-17` | `docs/releases/v2.3.0.md:13` certifies a verdict the plan itself calls void, and no landing corrects it; deferring it to `I8` is impossible because the blob then becomes unreachable history. It belongs to `C1`, and it is not a seventh file. | `D-98` |
| `IS-SEC-18` | `DV-34`'s audit-hook proof is a count that does not reproduce (five transport events, not four), the hook is permanent, an unfiltered "zero" can never hold, and bytes on an open socket are unaudited — so §7.7's permitted sentence over-claimed. The proof becomes a filtered set over a window, and the sentence claims only what was exercised. | `D-100` |
| `IS-SEC-16b` | Request §12.4 needs **no** deviation: its negative conditional is satisfied by entailment, and the vacuity must be stated rather than left implicit. `AC-05`'s missing refusal-status assertion is the real defect, and the `recommande`-on-refusal ruling was untested. | `D-101` |

Ordering verified, not assumed: `BLK-WEB-PAY` +30, `BLK-WEB-LLM` +45, `BLK-WEB-RENDER-ACHAT` +60, `SE-2` +62, then `BLK-WEB-EGRESS` = `SE-1` = the delegated ceiling at +90. No inversion. Three bounds collapse on one instant, so no strict total order may ever be asserted, and `BLK-WEB-PAY` lapses first — a schedule constraint, not a security finding (`R-15`).

## 50. `developer` — implementation feasibility (wave 2)

| ID | Finding | Carrier |
| --- | --- | --- |
| `DV-36` | `JSON_KEYS` is quoted eleven times as a count and never enumerated, and the delivery mode's key name appears in no decision. With `D-95` it gains a name and a literal. | `D-108`, `D-95` |
| `AR-27` | `tests/support/staticscan.py` truncates dotted names, so `AR-25`'s equality is red on correct code; the fix is an **additive** `import_triples`, because a dotted rewrite of the three existing helpers reddens three correct oracles. The debt blocks neither landing and must stop being described as debt. | `D-106`, `DB-WEB-6` |
| `DV-34b` | `AC-11`'s control names a twelfth key against a twenty-name equality: a tester following it reddens for the wrong reason and records a `Pass` on an oracle nobody pinned. | `D-101` |
| `DV-37` | One of `C1`'s six files — `docs/tasks/acpgen-v2.3.0-closure.md` — has **no owner** in `§5`, so "disjoint files, one writer each" is unverifiable for a landing the plan calls its most fragile. `AC-24`'s hard-coded 2 → 3 also reddens at a landing whose only writer is in another increment. | `D-107`, `D-86` |
| `DV-38` | The delivery mode printed per offer at gate 1 exists in no key set: `OFFER_FIELDS` excludes it by `D-64`, the envelope by `DBA-26`, and `delai_jours` is a different fact. | handed to `§52` |

## 51. `tester` — verification (wave 2)

| ID | Finding | Carrier |
| --- | --- | --- |
| `T-29` | **No test fails at `d0341de`**: a fresh clone reproduces `Ran 1419 … OK (skipped=11)`, `test_release_docs` reads `OK` at every commit in the range, and the CHANGELOG-bullet explanation is refuted. The recorded `failures=1` is unattributed and unreproducible; the closing prose was right and the row was wrong. | `D-110` |
| `T-30` | Four rows cannot run at the landing that owns them: `AC-29` (register empty at `C1`, module created by no increment), `AC-27` (two of three carriers cannot exist before `I8`), `AC-32` (runs `I5`'s module from an `I6a` branch cut from `I4`), `AC-23` (developer-owned module at an `I8` with no developer). | `D-88`, `D-89`, `D-90`, `D-105`, `D-106` |
| `T-31` | The amended set is eleven after `AC-07`, not ten; three landing cells moved against v5, not two; `AC-09` spans two landings without splitting its assertions; `AC-23` never names its universe. | `D-105` |
| `T-32` | `AC-29`'s command names a module created by no increment; `AC-33` and `AC-28` carry phrases where the discipline requires invocations. | `D-88`, `D-106` |

## 52. `dba_dwh_specialist` — data and pipeline (wave 3)

One question, put by `DV-38`: where does the delivery mode printed at gate 1 come from?

**Ruling: it becomes a fourteenth offer field** (`DBA-28`), and the run-document scalar is **derived** from the confirmed offer at acceptance (`DBA-29`). Option (b) — dropping the value from both prompts — is refused because it does not remove the contradiction, it moves it: the scalar would carry a fact with no source row, and after a rank-2 substitution the prompt would render rank 1's mode for rank 2's offer.

| Binding condition | Consequence |
| --- | --- |
| `OFFER_FIELDS` fourteen, `JSON_KEYS` eleven, envelope twenty | one name moves level; two pinned equalities unmoved |
| four codes or `None`, code-only, never prose, never derived from `delai_jours` | measured: the four codes are a redaction fixpoint, a prose value carrying a token is not |
| unrecognised token normalises to `unspecified`, no rejection, no sixth counter | the five counters stay inside the twenty-name envelope |
| outside the dedup key and outside the score | `AC-17`'s collision pair still collapses; `AC-04`'s order and bytes are invariant under a flip |
| emitter refuses an out-of-domain value before the `UPDATE` | the store cannot see the name (`DBA-26`), so it cannot repair it |
| `mode_livraison is None ⟺ offre_confirmee_id is None` | assertable at `I2b` and re-observed as the `I6a` pre-answer snapshot; **not** at `I2a`, which emits no document |

Its own words on the last point: a pre-acceptance non-null "placed at `I2a` is unsatisfiable and would read `Not Tested`" — which is why `PD-22` lands `I2b`/`I6a` in the revision.

## 53. `architect` — architecture (wave 4)

## 53. `architect` — architecture (wave 4)

Six wording corrections before the interface is pinned, each measured against the module it touches, and a confirmation that no v7 item breaks a base invariant.

| ID | Finding | Carrier |
| --- | --- | --- |
| `AR-28` | "Sourced at extraction" is ambiguous between `sources.py` and `extract.py`, so two writers can each assume the other parses the delivery code. The code is parsed where a page becomes an offer, carried unchanged by `normalize.py`, and never re-derived by `extract.py`, the score or the dedup key. | `D-114` |
| `AR-29` | `import_triples` alone cannot express a **closure**, and both `AC-05` and `AC-12` need one; two modules would each re-implement name→path resolution and traversal, differently. The additive surface is the triple reader **plus one resolver** `closure(root, roots)`. | `D-114` |
| `AR-30` | The eleven-name equality is unsatisfiable on a non-`echec` run unless the plan says whether `motif_echec`, `recommandation` and `rang_confirme` are omitted or present-null. Every name is present on every terminal document, `null` being the only marker of absence. `recommandation`'s own key set `{recommandation_offre_id, justification}` is pinned with it, and `rejected_prices`/`price_rejected` are reconciled to one name. | `D-114`, `D-116` |
| `AR-32` | `D-104`'s collision count and its check are both wrong: the authority carries seven `AC-` and **ten** `OD-` tokens (26 lines), seven of the plan's own `OD-` identifiers collide, and "grep either family → 0" is unsatisfiable at the blob itself — the self-matching-defect class `SS-15` fixed. The prohibition is scoped to the carriers this work writes. | `D-114` |
| `AR-33` | The pin's third document is not "an entry": `PREFIXES_BY_DOCUMENT` is a comprehension over a closed 2-tuple, so an entry without the tuple is a `KeyError`; `PINNED_COMMIT` is one constant shared by both git-carrying tests, so a second document needs its own; the new test must not inherit `pinned_blob`'s skip path, which prints `OK (skipped=1)` on a wrong constant; the document carries no security locator, so its pin is a verdict anchor; and it must land LF, because the on-disk test hashes worktree bytes. | `D-115` |
| `AR-34` | `AC-15`, `AC-32` and `AC-34` cannot run where they land: the offer-producing modules do not exist at `I2a`, no path emits `confirme` before `I6b`, and gate 2 does not exist at `I6a`. Two landings for `AC-15`, a constructed document for `AC-32`, and the `offre_confirmee_id`/`rang_confirme` pair for `AC-34`. `I4` is also a two-writer commit, which the plan did not say. | `D-116`, `D-117` |

Confirmed, not repaired: `OFFER_FIELDS` **fourteen**, `JSON_KEYS` **eleven**, the envelope **twenty**, `DECLARED_MODULES` **fifteen** with the five-name import set unmoved (`D-95` adds a field, not a module); `achat/` untouched; `EXIT_DECLINED` re-declaring none of the four base codes; the two `pyproject` hunks; `test_acpgen_packaging`'s entry-point and component-row assertions unaffected; `test_suite_size`'s allowlist derived from `include`, so `achat_web*` self-heals it; `test_release_docs`' field windows ~440 lines away from the `Security status` cell; `C1`'s 15/15/15 budget with the anchored retirement pattern at 1 and the unanchored phrase at 2.

## 54. `documentalist` — documentation and release (wave 4)

## 54. `documentalist` — documentation and release (wave 4)

| ID | Finding | Carrier |
| --- | --- | --- |
| `DOC-29` | The release document's `Security status` cell is safe to correct in `C1` — the field window is scoped to the `SE-2`/`SE-1` regions and the ceiling assertion is `≥ 2` with the count falling 5 → 4 — but only under two conditions: the sentence is appended **inside the existing cell**, adding no table row, and the cell's opening grant is marked as corrected, or a reader skims a self-contradicting row as a live grant. | `D-98` |
| `DOC-30` | `AC-23` would redden on **correct** text: the three deviation rows have owners `analyst`/`spec_specialist` and `Expiry: none`, which its field scan refuses; `DOC-27` was written for one deviation ("five reservation rows"); the intake carrier was unasserted; and `DEV-WEB-4` is misfiled as a request clause when it deviates from `AGENTS.md`'s planning section and belongs in the intake table as `class: process`. Version document §6 becomes **two labelled tables**, §6.1 reservations and §6.2 deviations, seven rows in total. | `D-113` |
| `DOC-31` | `PD-17`'s word ban is unsatisfiable on the plan that states it — `commande` occurs on fifteen lines of the plan and twice in the byte-frozen request — and the honest subject is the **value**, not the word. Restated as a value sweep with exactly three documentary occurrences, plus a carrier scan. The guide also needs a **content contract**: a permission to claim the fixture-only half is not a requirement, so a guide that never says §11 satisfied `AC-27` by silence. | `D-113` |
| `DOC-32` | `AC-27`'s universe was open at both ends: this plan is uncommitted working text and must be a review-time control, never an asserted carrier; `spec/achat-web.spec` is the only normative carrier and was absent; the closed universe excluded six other claim-capable documents; and "sentence" was undecidable with a nine-clause permitted sentence. Five committed carriers, path-set equality, a delimiter rule, and a zero-scan over the rest. | `D-113` |
| `DOC-33` | The fourteen notes had no complete assignment: `i0b` claimed by both the documentalist and `D-58`'s tester list, four dual-owner increments with no writer, filenames for two of fourteen, and a restatement rule that would have put the deviation table in every note. Map, filename rule, and the register/deviations split (`i0a`, `i8` only). The `I8` `CHANGELOG` categories are named too, since `AGENTS.md` requires them and nothing assigned them. | `D-113` |

Gate-level items it raised and the plan now satisfies: the header arithmetic ("seven consultations / three waves / twenty-six defects" against a record of nine seat sections in four waves and twenty-nine decisions), the stale §9, the two placeholders that failed §8.2's own audit, six unidentified findings in the trace, `§4`'s `I0a` cell naming no deviation table, the `Mode` row's claim about `CHANGELOG`, the malformed gate-table row, and "five forbidden families" against an eleven-clause list.

## 55. Project Lead — reconciliation of revision v7

Every blocking finding of the four waves is folded as a decision of `§6.4` or as a row of `§8.1`, and nothing is left as an open question except the six operator items of `§10.4`, each of which is an approval of a named consequence. The pass ended with one disclosure it could not fold away and did not try to (`D-119`): the branch is shared, and while it ran, another request committed seven times on it and left an unstaged rewrite of the authority's lines 10-20 — the same region `C1` replaces. Every value in the revision was therefore re-measured against the **committed** tree at the tip the revision names, and the collision is recorded with its precondition rather than smoothed.

| Decision | From | What it closes |
| --- | --- | --- |
| `D-85` | `SS-24`, `§48` | three pinned `DV` values the delta refutes |
| `D-86` | `SS-24`, `DV-37` | the component-spec set and its unsatisfiable predicate |
| `D-87` | `SS-25` | the fifth document and its withheld verdict |
| `D-88` | `SS-26`, `T-30`, `T-32` | `AC-29`'s landing, module and value |
| `D-89` | `PD-25`, `T-30` | `AC-27`'s universe and the guide's missing landing |
| `D-90` | `T-30` | the `I6a ← I5` edge and the withdrawn parallel pair |
| `D-91` | `PD-24`, `T-31` | the 200-column total and its derivation |
| `D-92` | `PD-25`, `PD-26` | the report's content model and `AC-32`'s conflation |
| `D-93` | `PD-25` | the marker's text channel |
| `D-94` | `PD-26` | the tone equality that `PD-06` still requires |
| `D-95` | `DV-38`, `§52` | the delivery mode's missing source |
| `D-96` | `AW-R-48` | the command token and its deviation |
| `D-97` | `AW-R-49`, `AW-R-50`, `AW-R-50b` | `--budget`, `D-30`, the dropped rule, three unit reservations |
| `D-98` | `IS-SEC-17` | the release document's void verdict |
| `D-99` | `IS-SEC-16` | the shortening disclosure and the re-key |
| `D-100` | `IS-SEC-18` | the zero-transport proof and §7.7 |
| `D-101` | `T-29p`, `IS-SEC-16b`, `DV-34b` | three row-level assertions |
| `D-102` | `SS-26` | the pin-before-review ordering |
| `D-103` | `SS-23` | the pin's third document and the exclusion |
| `D-104` | `SS-22` | the collision map and its rule |
| `D-105` | `T-31` | the row arithmetic |
| `D-106` | `T-30`, `T-32`, `AR-27` | the rule that a row may not outrun its carrier |
| `D-107` | `DV-37` | the unowned `C1` file and the `I8` writer |
| `D-108` | `DV-36` | the two key-set literals |
| `D-109` | `PD-24b` | the frozen prompts' wording |
| `D-110` | `T-29` | four stale or contradictory values |
| `D-111` | `PD-27` | the design carrier set and its equalities |
| `D-112` | `PD-27` | `D-84`'s self-undermining scope |
| `D-113` | `DOC-30`, `DOC-31`, `DOC-32`, `DOC-33` | the documentation carriers, the two labelled tables and the notes' map |
| `D-114` | `AR-28`…`AR-32` | four interface carries named instead of assumed |
| `D-115` | `AR-33` | the pin's own constants, its unconditional test and its blob-only class |
| `D-116` | `AR-34` | three rows re-worded to run at their landing |
| `D-117` | `AR-34` | two landing cells and one order line |
| `D-118` | `§50`, `§53` | the child-interpreter audit window and the staticscan residual |
| `D-119` | frame, `§53` | the submission state on a shared branch and the live authority collision |

Three findings were **refuted** and are recorded as refuted rather than folded: the developer's reading that the suite must have been red at `d0341de` (the tester reproduced it green twice, and the CHANGELOG explanation is measured false); the reading that request §12.4 needs a deviation (it is satisfied by entailment, and the defect was a citation); and the reading that `SE-1` needs a new instant (its constraint admits exactly one point, so the correct description is a re-key).

One ruling the pass made on its own authority, recorded because it is a re-opening: `D-81`'s "absent from `OFFER_FIELDS`" is superseded by `D-95`. It is the data owner's ruling on the data owner's value, taken because the alternative contradicted the two prompts and the plan's own `D-64`, and it is written into `§6.3`'s closing paragraph so a later pass does not re-open it.
