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
