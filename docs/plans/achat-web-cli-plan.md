# Proposed plan — `achat` web-purchase CLI, V1 (revision v5)

| Key | Value |
| --- | --- |
| Status | **Revision v5, produced by the plan step (2026-12-06), prepared read-only.** Ten seats contributed (`§9`). Submitted for plan review and operator approval; the console owns approval and the step transition. Two request-clause deviations and one accepted-risk re-decision are open to the operator (`§10.4`); everything else is a settled decision or a Project Lead ruling. |
| Request | [`spec/achat-web-cli.spec`](../spec/achat-web-cli.spec) — 186 lines, French, `sha256` `64d175dc…`, committed at `a22ac7b`. It is the operator's request and defines its scope. Its reference [`spec/monitoring.spec`](../spec/monitoring.spec) is `8140ed22…` / 127 lines, gate `GRANTED`, unchanged by this work. |
| Base | `1aaa4e2e219a3751e59ec72d6fc6ec8a652bed69` = `origin/task/acpgen-v2.3.0`, an equality rather than a strict ancestry (`git rev-parse` of both names returns one object). Every increment branch is cut from it by full SHA (`D-48`). |
| Tree submitted from | `78edab3d2d608e4b36202f981538262164167a77`, branch `task/acpgen-v2.3.0`, `git status --porcelain` → 0 lines, `git rev-list --left-right --count origin/task/acpgen-v2.3.0...HEAD` → `0 4`: **four documentation-only commits, unpublished**. The contract surface is unchanged since the base — `git diff --name-only 1aaa4e2 78edab3 -- spec/ achat/ orchestration/ tests/ pyproject.toml` → empty. |
| Authority blob | on disk and at `78edab3`: `5364a72a04130ef5bc2b8b634e5a5076cb90e215ccceff750123b03f091e9539` / **3251** lines, identical in both. `tests/test_spec_blob_pin.py:82-84` still pins `5ce5d719…` / `ef668c20…` / **3237**, so `test_spec_blob_pin` is **red at a clean tree**: `Ran 26`, `FAILED (failures=1)`, `0 skipped`. |
| Contributions | [`achat-web-cli-contributions.md`](achat-web-cli-contributions.md) — the ten contributions of this pass (`§23`–`§33`), every rule body and every `*Check:*`. [`achat-web-cli-review.md`](achat-web-cli-review.md) holds the earlier plan-review pass. |
| Gate | **WITHHELD** at `5364a72a…` / 3251. Not *re-triggered* this pass (`git diff --name-only 6585a3c 78edab3 -- spec/` → empty) but *undischarged* from the base: the request's `OD-1` clause landed at `1aaa4e2` as a 14-insertion diff over `918f1cb` — whose blob equals the pin — and left the pin naming the previous blob. |
| Mode | read-only. This step wrote only this plan, its contributions record and one `CHANGELOG` bullet. No `spec/`, `achat/`, `orchestration/`, `tests/` or `pyproject.toml` byte was written. |
| Language | Generated content is English (`AGENTS.md`, "Language"). The French request stays byte-unchanged and is non-normative (`D-10`). The conversation with the operator stays French. |

---

## 0. What revision v5 changes, and why

Revision v4 was refused by every seat that owns a dimension. The substance survived; fourteen measured statements did not. Revision v5 folds the twenty-two rulings of the Project Lead (`§9`, `team_lead` row) and repairs, in order:

1. **The base and the tree are re-measured at the tip** (`TL-10`, `AR-18`). v4 called `ffcda51` the tree it was submitted from; the tip is `78edab3`, `0 4` against the remote, unpublished. `D-48`'s rule stands — base `1aaa4e2` by full SHA, later documentation absorbed by **merge**, never by rebase, never by advancing the base — and no row of this revision calls the base `HEAD`.
2. **The authority write is specified as one landing in two commits** and its texts are replaced wholesale (`SS-06`…`SS-09`, `PD-08`, `DV-13`…`DV-17`). Hunk A's single keyword now governs the **consignment obligation**; the retired literal is **retired**, not restored, and reads `0` after `C1` with `2` as its control; the register's field set is stated once, at **six** fields; hunk B is anchored on the `## 12. Tests` heading text, never on a line number; and hunk C is a **numbered heading**, `### 11.4`, because a design page's locator resolves by exact heading equality.
3. **`SE-2` and `SE-1` have different effect dates** (`SEC-V4-05`, `DOC-09`, `TL-14`). The authority's `SE-2` earlier event has three limbs, one of which fires on *a write under `spec/` touching the authority's security clause set*; `C1` is that write, and the ITSO — the owner of that reading — rules that it fires. `SE-1`'s own earlier event copies only the `Version` move. So `OD-9` is one operator act with **two effect dates**: `SE-2` before `I0b`, `SE-1` at `I8`.
4. **The acceptance set is closed at thirty-four rows over thirty-four identifiers** (`T-03`, `T-04`, `TL-12`). The `AC-05` split is reverted; `AC-33` (intake artefact) and `AC-34` (gate-1 accept-or-select) give `I0a` and `I6a` the rows they lacked; `AC-12` is measured at three landings instead of one. Every row carries a **runnable command**, a **planted control** and a landing.
5. **The envelope is a redaction fixpoint** (`DBA-13`, `SEC-V4-11`). `redact_text` applied to a serialized payload destroys the JSON when a token consumes the closing quote and leaves a PAN, a keyed password, an e-mail and a `Cookie:` in clear — measured. The purchase envelope therefore carries codes, integers, booleans and 64-hex digests only, is redacted on the object graph before serialization, and `AC-11`'s "URLs traced in the store" becomes "URLs traced through the transcript and the report, never inside the envelope".
6. **Three findings that would have shipped a broken check** (`T-06`, `T-07`, `T-08`): `AC-03`'s control becomes a raise-injecting clock patch plus a `date.today()` mutant; `AC-29`'s `⊇ RISK_FIELDS` claim is withdrawn for an exact six-field equality; `AC-21`'s literal count becomes `0`, its pre-`C1` value named as the control.
7. **Two increments change shape and one leaves the critical path** (`TL-4`, `TL-5`, `T-05`): `AC-12` splits across landings while `I2a` stays one gate; `I3b` becomes a parallel operator gate that closes before `I8`, because `D-47` forbids operator bytes as an acceptance input and no increment may be held hostage by an external writer.
8. **The documentation set is fourteen notes, not ten**, with one writer per note and a reviewer who is never that writer (`DOC-01`…`DOC-05`, `TL-16`), and the register is seeded once and restated byte-identically.
9. **Seventeen paths nobody owned are allocated** (`TL-13`, `PD-14`), including the two design tests and the three `v2.3.0` literal carriers.
10. **The record is corrected where it misdescribed itself** (`DOC-06`, `DOC-13`, `DOC-14`, `TL-21`): run `762d8fdd1188` plan **attempt 4** produced revision v4, `acpgen2-plan.md` names `v2.4.0` **four** times, `CHANGELOG`'s `### Security` heading is at **421**, and `SEC-WEB-1` has **3** occurrences.

---

## 1. Facts every seat re-measured

Measured at `78edab3`, clean tree, on `win64 CPython 3.14.7` unless stated. The full command of every row is in `achat-web-cli-contributions.md §23`.

| Measurement | Command | Value |
| --- | --- | --- |
| Base identity | `git rev-parse origin/task/acpgen-v2.3.0 1aaa4e2` | one object, `1aaa4e2e…`; `merge-base --is-ancestor` rc 0 **both ways** |
| Position | `git rev-list --left-right --count origin/task/acpgen-v2.3.0...HEAD` | `0 4`, unpublished |
| Contract surface | `git diff --name-only 1aaa4e2 78edab3 -- spec/ achat/ orchestration/ tests/ pyproject.toml \| wc -l` | `0` |
| Blobs | `sha256sum spec/*.spec; wc -l spec/*.spec` | authority `5364a72a…`/3251, monitoring `8140ed22…`/127, request `64d175dc…`/186 |
| Pin | `… -m unittest test_spec_blob_pin` | `Ran 26`, `FAILED (failures=1)`, **0 skipped**; `'5364a72a…' != 'ef668c20…'` |
| Full suite | `cd tests && ../.venv/Scripts/python.exe -B -m unittest discover -s . -p "test_*.py" -t .` | `Ran 1419 tests`, `FAILED (failures=1, skipped=11)`; duration is host-dependent (59.6–74.6 s measured by four seats) |
| Skips | same run, filtered on `skipped` | 6 PTY, 1 Windows mode-zero, 4 POSIX owner-only |
| Governance modules | `… -m unittest test_spec_truthup test_release_docs test_spec_authority test_acpgen_packaging` | **`Ran 108` OK** (43 + 19 + 6 + 40). v4's `Ran 65` is not reproducible |
| Design modules | `… -m unittest test_design_checklist test_design_asbuilt` | `Ran 54` OK (31 + 23) |
| Normative budget | `grep -cE '^\*\*R-A-[0-9]{2} \('`; keyword regex; `grep -o '\*Check:\*' \| wc -l` | items **14**, keywords **14**, `*Check:*` **15** |
| §11 geometry | `grep -n '^### 11\.'`; `sed -n '1075,1103p'` | `### 11.1` 937, `### 11.2` 983; `R-A-12/13/14` 997/1025/1061; `SE-2` 1075-1084; `SE-1` 1086-1097; closing prose 1099-1101; **1102 blank**; `## 12. Tests` **1103** |
| `SE-2` earlier event | `sed -n '1083p'` | three limbs: (a) a `Version` row that is not `v2.3.0`; (b) a write under `spec/` touching `R-A-12/13/14` **or the authority's security clause set**; (c) a rule-8 bypass without a recorded reservation |
| `SE-1` earlier event | `sed -n '1096p'` | "The same earlier event as `SE-2`: the first landing whose authority `Version` row is not `v2.3.0`" — limb (a) only |
| The retired literal | `grep -c 'DEV environment — recommendations after implementation' spec/acpgen_and_monitor.spec` | **2** (line 10 body, line 20 its own check line), both inside the replaced range |
| Product surface | `git ls-tree -r --name-only 78edab3 \| grep -c '^achat_web/'`; `wc -l achat/*.py achat/monitoring/*.py` | `0`; `achat/` 3536 lines / 15 modules, `achat_web` absent |
| Fixtures | `ls tests/fixtures`; `git check-ignore -v tests/fixtures/web/golden/rapport-2026-01-01.html` | `golden metadata models`, no `web/`; `.gitignore:17` matches a golden named `rapport-*.html`, `.gitignore:15` matches `*.log` |
| State schema | `state.SCHEMA` in `:memory:`; replay of `record.py:160-262` | `{runs, steps, attempts, tokens}`, `USER_VERSION 1`, `APPLICATION_ID 0x41434854`, journal `delete` on a file store; a nine-step run fits with no migration (`1/9/9/0`, `views.run_state → completed`) |
| Store thread-binding | `record.py:99-101`; cross-thread `execute` | no `check_same_thread`; `ProgrammingError: SQLite objects created in a thread can only be used in that same thread` |
| Envelope redaction | `redact_text(json.dumps({'url': '…?token=abc123def'}))` then `json.loads` | **`JSONDecodeError`** — the token consumes the closing quote. A PAN, a keyed password, an e-mail and a `Cookie:` value survive **in clear**; `SECRET_KEYS` (20 names) has no payment name |
| `redact.safe` | `python -c "from achat.monitoring import redact; redact.safe('x')"` | `ModuleNotFoundError: No module named 'achat.monitoring.presentation'` (`redact.py:150`) |
| Packaging | `cat -n pyproject.toml`; `test_acpgen_packaging.py:213-223` | deps `ruamel.yaml>=0.18,<0.20` (`:10-12`); extras `["db","test"]`; scripts `:18-20`; `include = ["acpgen*", "achat*"]` (`:26`); `typer`/`jinja2`/`pydantic` are banned literals |
| Editable mapping | `.venv/Lib/site-packages/__editable__.acpgen-2.3.0.pth` + finder | `MAPPING = {achat, acpgen}`; `import achat_web` → `ModuleNotFoundError`; `achat.exe`/`acpgen.exe` only |
| Component-spec set | `grep -l '^\| Component version' spec/*.spec`; `grep -c 'spec/monitoring.spec' AGENTS.md` | **`{monitoring.spec}` = 1**, named once. The authority carries a `Version` row and is excluded by `AR-04` |
| Release answer | `delivery.spec_release('.')`; `ls docs/releases` | `v2.3.0`; six documents, **no `v2.4.0.md`** |
| Withdrawn plan | `grep -c 'v2\.4\.0' docs/plans/acpgen2-plan.md` | **4** (`:83`, `:106`, `:139`, `:208`); withdrawal notice lines **3-10** |
| `CHANGELOG` anchors | `grep -n '^## \|^### ' CHANGELOG.md` | `Added` 9, `Changed` 130, first Changed bullet **132**, `Removed` 407, `Security` **421** |
| Design equalities | `test_design_checklist.py:388-393`, `test_design_asbuilt.py:293`, `EXPECTED_FILES`, `COMPONENT_NAMES`, checklist rows | `surface:` **5**, `as-built:` **7**, demo expected **17**, `COMPONENT_NAMES` **16**, checklist rows **56**, `DECLARED_HEADINGS` **9** |
| Locator mechanics | `test_design_checklist.py:237-241`; `test_spec_blob_pin.py:225-232` | `resolve()` = exact equality on a normalised **heading** line; `found_headings` claims only titles starting with a declared prefix |
| Design-test guards | `REVIEW_PAGE`, `CONSOLE_MODULES`, `EXPECTED_FILES` | single constants over the shipped pages: `demo-achat/**` and a purchase review record are read by **nothing** |
| Register carriers | `grep -c '^### 11\.3 '`; `grep -c '^\| Reopen trigger \|'`; `RISK_FIELDS` | `0`; `2`; six names, two of which (`Residual scope`, `Expiry, earlier event`) a consignment register must **not** carry |
| `v2.3.0` literals | `grep -rn 'v2\.3\.0' tests/*.py \| wc -l`; `grep -rn 'v2\.4\.0' tests/*.py \| wc -l` | **12** lines, 5 of which move; **0** references to the future document |
| Inspected base defects | `orchestration/views.py:249`; `achat/monitoring/redact.py:150` | `render(` called, never imported → `NameError`; `redact.safe` → `ModuleNotFoundError`. Both reproduced, both **registered only** (`D-57`) |
| Run state | `sqlite3 'file:.acp-orchestrator/state.sqlite3?mode=ro'` | run `762d8fdd1188` plan **attempt 4 passed** (19:09:52→19:24:46Z, "revision v4 … committed as `78edab3`"); attempt 1 **failed** (it produced v3 at `6585a3c`); `plan-review` attempt 5 **uncertain**; attempts 6 and 7 of later runs were `running` |

The tree is red **before** this plan runs, and the cause is this work's own (`SS-12`): the request's `OD-1` clause landed at the base without its re-pin. `I0b` restores the pin. `D-57`'s two defects redden no test at this blob.

---

## 2. What the operator's five answers settle

Each row is settled and not re-litigable. `auto` rows were resolved by a rule before being posed (`agents/team_lead.md` rule 6), and the determining rule is named.

| OD | Answer | Decision | Carrier | Increment | Accepting rows |
| --- | --- | --- | --- | --- | --- |
| `OD-1` | (a) amend the consignment clause | `D-44` | authority hunks A/B/C; note `i0b`; version document §6 | `I0b` | `AC-21`, `AC-29`, `AC-30` |
| `OD-4` | (a) open `v2.4.0` | `D-43`, `D-49` | register; `docs/releases/v2.4.0.md`; authority `Version` row at `I8` | `I8` | `AC-22` |
| `OD-6` | (a) sign four reservations | `D-45` | note `i8`; version document §6 §9 | `I2a`, `I8` | `AC-23`, `AC-28` |
| `OD-7` | (a) `AGENTS.md` ownership landing | `D-46` | `AGENTS.md`; note `i1a` | `I1a` | `AC-24` |
| `OD-8` | (b) operator-recorded corpus | `D-47` | `tests/fixtures/web/operator/**` + `PROVENANCE.md`; note `i3b` | `I3b` | `AC-25`, `AC-26` |
| `OD-9` | **open** — re-decision of `SE-2` and `SE-1` | `D-49`, `D-60` | note `i0b` (`SE-2`), note `i8` (`SE-1`) | `I0b`, `I8` | `AC-22`, `AC-30` |
| `OD-2` | `auto` (rule 1 — architect's final recommendation) | `D-06` | plan `§6` | — | `AC-01` |
| `OD-3` | `auto` (rule 1, `ARCH-01`) | `D-06` | plan `§6` | — | `AC-09` |
| `OD-5` | `auto` (rule 2 — pinned packaging equality) | `D-13` | plan `§6` | — | `AC-12` |

**`OD-9` has two effect dates** (`D-60`). `SE-2`'s earlier event (`spec/acpgen_and_monitor.spec:1083`) fires limb (b) on a write under `spec/` touching the authority's security clause set, and `C1` replaces exactly the clause the ITSO classified as security-governance; the ITSO owns that reading and rules that it fires, so `SE-2`'s acceptance ends at the `C1` landing and its re-decision is due **before `I0b`**. `SE-1`'s earlier event (`:1096`) copies only the `Version` move, so `SE-1` is due at **`I8`**. One operator act, two register rows, two dates — not one date, and not `I8` for both.

---

## 3. Scope

**In V1.** Intention to structured criteria with an explicit CLI option overriding a contradicting model criterion (`D-30`); a provider-chosen source list over a closed allowlist; **parallel** fixture fetch with per-source isolation and no store access from a worker; normalization, canonical deduplication, top-N retention, `--vendeur`, `--sources`; technical-sheet extraction into the offer's declared key set; integer note with justification; comparative ranking and a justified recommendation; accept-or-select at gate 1 and a separate payment gate reading the literal `pay`; a deterministic standalone HTML report for **every** terminal state; the `ACHAT_LLM_PROVIDER` switch over a recorded transport; a purchase persisted as one monitoring run of nine steps with a redaction-fixpoint envelope; the design artefacts the profile requires, on committed carriers; the authority amendment, the ownership landing and the operator corpus.

**Out of V1, each a written reservation (`D-45`).** Live egress, `robots.txt`, per-domain throttling and an identifiable User-Agent (`BLK-WEB-EGRESS`, High, `itso`, 2027-03-06T00:00:00Z); real Mistral calls (`BLK-WEB-LLM`, Medium, `itso`, 2027-01-20T00:00:00Z); any live payment rail (`BLK-WEB-PAY`, High, `itso`, 2027-01-05T00:00:00Z); browser rendering (`BLK-WEB-RENDER-ACHAT`, Low, `tester`, 2027-02-04T00:00:00Z). GUI, MCP and multiuser surfaces: Won't (request §3). `ruff`/`mypy`: `D-13`, `OD-5`.

---

## 4. Increments

Fourteen increments. Each is a vertical slice or an explicitly labelled **gate**, runnable and verifiable alone. `Cut from` is `1aaa4e2…` for every branch; `Measured at` is the landing that makes the expected value observable — no expected value is typed ahead of its landing (`D-50`, `D-71`).

| # | Increment | Kind | Owner | Depends on | Rows it must close | Preview / how to try it | Expected result |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `I0a` | Intake artefact, register seed | gate | `documentalist` | — | `AC-33` | `docs/plans/achat-web-cli-intake.md` | every question with its numbered options and the operator's answer; `REG-01…REG-14` seeded; the analyst's closure or its open-question list |
| `I0b` | **The one authority write**: `C1` + re-pin `C2` (`§7.1`, `§7.2`) | gate | `spec_specialist` (`C1`, `C2`), `itso` (redaction review), `documentalist` (note, `CHANGELOG`) | `I0a` | `AC-21`, `AC-29`, `AC-30` | `… -m unittest test_spec_truthup test_spec_blob_pin` | `test_spec_truthup` OK; `test_spec_blob_pin` summary line exactly `OK`; suite `failures=0`; `SE-2` re-decision recorded |
| `I1a` | `AGENTS.md` component-spec ownership (`§7.4`) | gate | `developer` (content), `documentalist` (prose), `itso` (security), `spec_specialist` (verdict) | `I0b` | `AC-24` | read the new bullet; run the ownership predicate | predicate reports 0 unnamed component specs; deleting the Part C owner row reddens it |
| `I1` | `spec/achat-web.spec`, its rule set and its doctrine test | gate | `spec_specialist` (+ `itso` redaction review) | `I1a` | none by design — `§8.2` and `test_achat_web_spec` are its evidence | `… -m unittest test_achat_web_spec` | every identifier of `§8.2` carries a keyword and a check; `Component version` row, **no** `Version` row; gate and ITSO verdict re-issued at the new blob |
| `I2a` | Frozen contract: key set, types, `SCHEMA_VERSION`, run kind, **`STEP_NAMES`**, exit table, CLI entry, two `pyproject.toml` hunks | gate | `developer` | `I1` | `AC-12`, `AC-15` | `python -m achat_web --help` from the repository root | `OFFER_FIELDS`, `JSON_KEYS`, `STEP_NAMES` (nine, `SAFE_COMPONENT`), `SCHEMA_VERSION`, the exit table it emits; `AC-12`'s containment half green |
| `I2b` | Offline dry-run skeleton over the whole §6 option surface, **and the payment-guard refusal proof** | slice | `developer` | `I2a` | `AC-01`, `AC-07` | `python -m achat_web "aspirateur robot silencieux pour 100m2" --budget 350 --dry-run --format json` | one JSON document, criteria plus a deterministic mock offer set, rc 0, one run record, six console columns at 80/120/200 |
| `I3` | Synthetic sources, **parallel** fetch, normalization, canonical dedup, top-N, `--vendeur`, `--sources`, visible degradation | slice | `developer` | `I2b` | `AC-08`, `AC-12` (network set), `AC-13`, `AC-16`, `AC-17`, `AC-19`, `AC-20`, `AC-31` | `--sources 3` over `tests/fixtures/web/synthetic/` with one failing source and one duplicate pair | deduplicated ranked set, exactly one `WARNING:` naming the failed source, rc 0, byte-identical to the sequential reference, ≥ 2 fetches overlapping |
| `I3b` | Operator's recorded corpus and its redaction review (`§7.5`) — **parallel gate, off the critical path, closes before `I8`** | gate | operator (records and commits), `itso` (review), `developer` (`PROVENANCE.md` check) | `I3` green | `AC-25`, `AC-26` | `find tests/fixtures/web/operator -type f`; the manifest test | ≥ 1 page, one `PROVENANCE.md` row per file, scrub scan 0 hits against a planted 8/8 control; until it lands both rows read `Not Tested` |
| `I4` | Technical sheets, integer note, justification, ranking, console renderer, **design artefacts first** (`§7.6`) | slice | `developer`; artefacts by `product_designer` | `I3` | `AC-04`, `AC-18` | same command, `--format table` | every retained offer carries `N/5` plus five ASCII cells and a wrapped justification; ranked; justified recommendation; the design pages committed before the code |
| `I5` | Static report for every terminal state, and its design record | slice | `developer`; artefacts by `product_designer` | `I4` | `AC-03`, `AC-14`, `AC-27`, `AC-32` | `--rapport build/previews/<ts>.html`, open via `file://`; then a `no_match` run | one self-contained HTML file, inline CSS, zero external reference, `★`/`☆` per offer row, `N out of 5`, byte-identical re-render at one injected date, one page per failure mode |
| `I6a` | Gate 1: accept the default or select a rank | slice | `developer` + `itso` review | `I4` | `AC-34` | interactive run, default `N`, then picking rank 2 | gate 1 defaults to `N`; the chosen offer is what gate 2 and the report carry; no `--pay` flag exists |
| `I6b` | Gate 2 and the payment guard | slice | `developer` + `itso` review | `I6a` | `AC-05`, `AC-09`, `AC-10` | same run declining with `y`, `yes`, `PAY`, empty, EOF | only the literal `pay` on a TTY passes; the recording adapter raises before any state write; decline = rc 3 with the report rendered; zero sentinel and zero payment datum in every artefact |
| `I7` | Provider switch proof, run persistence, register consolidation | slice | `developer` + `documentalist` | `I6b` | `AC-02`, `AC-06`, `AC-11`, `AC-12` (file-set equality) | `ACHAT_LLM_PROVIDER=mistral` with an injected transport; `achat show RUN STEP` | a second provider class with the same contract; one run of kind `achat-web`, nine steps, a fixpoint envelope; live calls fail closed with rc 1 |
| `I8` | **W2**: `Version` row move, four reservations signed, `SE-1` re-decision, release document, fourteen notes consolidated | gate | `spec_specialist` (`W2` + re-pin), `documentalist` (release document, notes), `itso` (verdict at the new blob) | `I7`, `I3b`, `OD-9` | `AC-22`, `AC-23`, `AC-28` | `delivery.spec_release('.')`; read `docs/releases/v2.4.0.md` | `v2.4.0`, one `Version` row under `spec/`, the pinned literals moved, `SE-1` re-issued or expired, pin green, verdict re-issued, the `v2.4.0` predicate committed |

**Order:** `I0a → I0b → I1a → I1 → I2a → I2b → I3 → I4 → {I5, I6a} → I6b → I7 → I8`, with `I3b` parallel from `I3` and closing before `I8`. `I5`/`I6a` is the only parallel pair of slices. Four increments (`I0a`, `I0b`, `I1a`, `I2a`) are gates, not demoable slices: their evidence is a green module and a measured predicate, and no user outcome is claimed before `I2b`. `I1` carries no `AC` row **by design** and says so in its own cell (`§8.2` is its evidence).

**What this order buys.** The first runnable end-to-end slice is `I2b`, and the payment-guard refusal proof moves there from `I6b`, because the refusal half needs neither the renderer nor the ranking (`T-13`, `T-17`). `I3b` cannot delay any increment: `D-47` forbids operator bytes as an acceptance input, so `I4` depends on `I3` alone.

---

## 5. Ownership

One branch per increment, cut from `1aaa4e2…`, one worktree each. No file has two writers; the operator is a writer for the corpus and for nothing else.

| Writer | Owns |
| --- | --- |
| `spec_specialist` | `spec/**`; `tests/test_spec_blob_pin.py` (the **sole** writer of the pin constants); `tests/test_spec_truthup.py` constants; `tests/test_spec_authority.py` (`:129`); `tests/test_achat_web_spec.py` |
| `developer` | `achat_web/{__init__,__main__,errors,config,models,cli,fetch,sources,normalize,extract,providers,rank,console,report,actions,pipeline}.py`; `pyproject.toml` (**two** hunks, one commit); `tests/test_web_*.py`; `tests/fixtures/web/{synthetic,golden}/**` and `tests/fixtures/web/README.md`; `tests/fixtures/web/golden/regen.py`; `tests/test_suite_size.py`; `tests/test_achat_static_scans.py`; `tests/support/staticscan.py`; `tests/test_runner_parity.py`; `.gitattributes`; **`AGENTS.md`** (`I1a` content) |
| operator | `tests/fixtures/web/operator/**` and its `PROVENANCE.md` — recorded, committed and edited by the operator alone |
| `product_designer` | `docs/design/achat-web-{report,gates}.md`, `docs/design/demo-achat/**` (+ its own `expected/` set), `docs/design/review-achat-web.md`, the purchase rows of `docs/design/{component-inventory,interaction-guidelines,wcag-2-2-aa-checklist}.md`, and **`tests/test_design_checklist.py`, `tests/test_design_asbuilt.py`** with the equalities grown in the same commit |
| `documentalist` | `docs/plans/achat-web-cli-intake.md`, the fourteen `docs/tasks/achat-web-cli-*.md` it writes (`i0a`, `i3b`, `i8`), `docs/achat-web-cli.md`, `docs/achat-monitoring.md`, `docs/monitoring.md`, `docs/design/README.md`, `docs/README.md`, `README.md`, `CHANGELOG.md`, `docs/releases/*`, `tests/test_release_docs.py`, `tests/test_orchestration_phase_migration.py` (`:305`), `tests/test_acpgen_packaging.py` (`:42`), `tests/test_orchestration_delivery.py` (`:34`) |
| `tester`, `itso`, `dba_dwh_specialist`, `analyst`, `architect`, `team_lead` | review only; no writes |

Non-negotiable in a diff: `achat/` is byte-unchanged; no module under `achat/` may name or import `achat_web`; `achat_web`'s import set is exactly `{achat.monitoring.record, achat.monitoring.state, achat.monitoring.redact, achat.errors, achat.presentation}` and nothing from `orchestration`; `achat/presentation.wrap` and `redact.safe` are never called; `achat/cli.py` has no owner row, so the eleven-verb equality is never edited; `AGENTS.md` has exactly one writer (`developer`) and one prose reviewer (`documentalist`).

---

## 6. Decisions

### 6.1 Carried from revisions v2–v4

The stable identifiers are unchanged, so `§8`, `§9` and the task notes can cite them. `D-01` `I0b` first · `D-02` one run of kind `achat-web`, nine steps, existing `record.Store`, code-only envelope · `D-03` integer note 0–5 · `D-04` integer cents, one currency per run · `D-05` total order `(-score_milli, prix_cents, offre_id)`, content-derived id · `D-06` entry point `achat-web` plus `python -m achat_web` (architect's final) · `D-07` no live payment adapter; gate 2 reads the literal `pay` · `D-08` report default `./rapport-<timestamp>.html`, explicit header date, filename never rendered · `D-09` four-word step status **on the purchase path**, asserted over the written rows (amended) · `D-10` English live text, French request non-normative · `D-11` redaction from `achat.monitoring.redact` alone (amended: `redact`/`redact_text` on the object graph, never `redact.safe`) · `D-12` a `spec/` write lands with its re-pin pair · `D-13` no `ruff`/`mypy` in V1 · `D-14` console `N/5` plus ASCII cells, stars only in the report, one function for both · `D-15` `--yes` satisfies gate 1 only · `D-16` a failing source never aborts the run; all-failing is `echec/sources_down`; no match is `echec/no_match`; an unparseable price is rejected and counted; every terminal state renders · `D-17` closed exit table `{0,1,2,3,130}` (amended: `4` withdrawn) · `D-18` exactly two `pyproject.toml` hunks · `D-20` nullable `delai_jours`/`avis`; the action names product, vendor and delivery mode · `D-21` one source-plan request per run from a closed allowlist · `D-22` one `Derived from:`, no sixth `surface:` marker · `D-23` HTML-escape every scalar, `http`/`https` allowlist on `href` · `D-24` provider env-selected, recorded transport only · `D-25` phase `dev` and its source recorded · `D-26` provider failure degrades like a source · `D-28` the re-pin is its own commit · `D-30` an explicit CLI option wins over a contradicting model criterion · `D-31` parallel fetch, `D-05` order restored after completion (amended by `D-62`) · `D-33` gate 1 is selection only (subject to operator answer `OD-11`) · `D-34` every terminal state renders, suppressed only by `--no-rapport` · `D-35` `redact_text`, never `redact.safe` · `D-36` new normative rules land in `spec/achat-web.spec` · `D-37` the decisions-and-bypassed-findings register · `D-38` `docs/releases/v2.3.0.md` gets a correction of fact, never a capability · `D-39` the intake artefact is the first artefact · `D-41` `achat_web` owns its console renderer and its width check · `D-42` every design artefact names one committed carrier and one writer, committed before the code it specifies.

Amended by this revision: `D-09`, `D-11`, `D-17`, `D-19`/`D-27` (the base rule, `D-48`), `D-31`, `D-33` (pending `OD-11`), `D-40` (the closed set, `D-50`), `D-44`, `D-45`, `D-49`, `D-50`, `D-54`, `D-55`, `D-58`.

### 6.2 Added or amended by revision v5

| ID | Decision | Source |
| --- | --- | --- |
| `D-43` | The release number is **derived, never typed**: `docs/releases/vX.Y.Z.md` equals `delivery.spec_release(<base>)` once `W2` lands, and no such file exists before it. `docs/plans/acpgen2-plan.md` names `v2.4.0` **four** times (`:83`, `:106`, `:139`, `:208`) inside a plan withdrawn at its own `OD-15` (notice at lines 3-10) — history, not a claim. `v2.4.0` stays this work's number and is re-decided at `I8` if the predicate is not `v2.3.0` on the target base, if the file already exists, or if a re-authorised `acpgen2` request takes it. **The document gains a committed predicate at `I8`** — no test mentions `v2.4.0` today. | `documentalist`, `DV-12` |
| `D-44` | `OD-1(a)` lands as **one authority write in two commits**. `C1` = hunk A (`R-A-15`, one keyword on the consignment obligation) + hunk B (`### 11.3`, six fields) + hunk C (`### 11.4`) + `tests/test_spec_truthup.py:464` + one `### Changed` bullet at `CHANGELOG.md:132` + note `i0b`; `C2` = the re-pin naming `C1`. Budget **15 / 15 / 15**, `S1` stays 23, `AMENDED_BLOCKS` does not move, `^### 11.` moves 2 → 4. **The retired literal reads 0 after `C1`** and 2 at `1aaa4e2`; no check counts text written for it (`D-70`). LF-only both ways. | `spec_specialist`, `itso`, `developer`, `tester` |
| `D-45` | `OD-6(a)` signs four reservations as written rows: `BLK-WEB-EGRESS` (High, `itso`, `2027-03-06T00:00:00Z`), `BLK-WEB-LLM` (Medium, `itso`, `2027-01-20T00:00:00Z`), `BLK-WEB-PAY` (High, `itso`, `2027-01-05T00:00:00Z`), `BLK-WEB-RENDER-ACHAT` (Low, `tester`, `2027-02-04T00:00:00Z`). **Three are rule-7(b) reservations with a formal `agents/itso.md` §5 time-bound acceptance; only the Low row is a §3 consignment; none is signable under rule 8**, which never carries an ITSO finding and does not exist in `prod`. A row MUST NOT copy `SE-2`'s earlier event, MUST NOT be a dormant module or standby import, and MUST NOT be written into the authority. | `itso`, `architect`, `dba_dwh_specialist`, `product_designer`, `documentalist` |
| `D-46` | `OD-7(a)` lands `AGENTS.md` as a `Component-spec ownership.` bullet inside the existing custodianship section: one accountable owner per component spec (developer content, ITSO security review, `spec_specialist` verdict), the prohibitions of `AR-04`, and the correction that the request document carries neither row. `I1a` lands **before** `I1`. No re-pin, no spec gate: no test asserts on `AGENTS.md` today; `AC-24` creates the first that reads it. | `developer`, `documentalist`, `spec_specialist` |
| `D-47` | `OD-8(b)` splits the fixture tree: `synthetic/**` canonical (developer), `golden/**` report bytes (developer), `operator/**` operator-owned with `PROVENANCE.md`. Operator bytes are read-only to agents, never packaged, never an input to a golden or to any acceptance expectation, deleted in the commit that deletes the extractor they exercise, and scrubbed of eight families before commit. **Two named reviewers, never the writer; `I3b` is off the critical path.** | `itso`, `architect`, `analyst`, `dba_dwh_specialist` |
| `D-48` | The base is `1aaa4e2…` **by full SHA**, an equality with `origin/task/acpgen-v2.3.0` at cut time; a later documentation-only tip and every declared dependency branch are absorbed **by merge** — never by rebase, never by re-cutting, never by advancing the base — and every merged SHA is recorded in the note. No row may call the base `HEAD`. | `architect` (rule 1), `team_lead` |
| `D-49` | `OD-4(a)` opens the **number** now and the **row** at `I8`: authority `Version` `v2.4.0` (line 5, lines 28 and 1083/1096 naming), then the pinned literals, then the re-pin. `SE-1` expires on it. | `spec_specialist`, `architect`, `documentalist` |
| `D-50` | The acceptance set is closed at **thirty-four rows over thirty-four identifiers** (`AC-01`…`AC-34`), each carrying a runnable command, one planted control, `Cut from` and `Measured at`; `AC-12` is measured at three landings. Where the measurement needs a browser, a TTY, real network or a live model, the row carries `Host: unverifiable` plus its reservation id. No row may use `git status` for an ignored artefact. | `tester`, `team_lead` |
| `D-51` | Four check-discipline rules bind every `*Check:*`: a counted literal is line-anchored on its subject; a scan whose subject does not exist yet asserts a non-empty universe first and reads `Not Tested` at the base; no row reports a rendered, live or TTY measurement as `Pass`; a count is quoted only from the exact command at the named commit, with its module list enumerated. | `tester`, `itso`, `spec_specialist` |
| `D-54` | The console and the report share one score function and one closed vocabulary: `statut` ∈ the request's four words; `motif_echec` a declared closed set stated only with `echec`; **six columns at 80/120/200 with no cell dropped** (widths `2/28/10/14/8/5` → 77, `2/52/10/27/8/5` → 114, `2/104/10/59/8/5` → 196); `N/5` in the console, `★`/`☆` inside `aria-hidden` beside a visible `N out of 5` in the report; one confirmation token (`pay`); both gate prompts committed verbatim. | `product_designer` |
| `D-55` | The justification **wraps**, it is not truncated: label prefix 8 characters, wrap width `width - 8`, continuation lines indented by exactly the prefix length, copying the shape of `acpgen/selection.py:321-324`. It MUST NOT call `achat.presentation.wrap` — which **exists** at `achat/presentation.py:32` and is defective at `:39`, where both ternary branches are `indent` — and MUST NOT copy `acpgen/diff.py:263-272`, which truncates its cells. | `product_designer`, `developer` |
| `D-56` | Claim discipline: the guide and the version document may claim the fixture-only half of request §11 and MUST NOT claim egress conformance, a live Mistral call, a browser-rendered result or a payment capability; each reserved topic is cited by its identifier **within the same sentence**. The permitted and forbidden sentences are fixed in `§7.7`. | `analyst`, `itso`, `documentalist` |
| `D-57` | Two base defects are **registered, not repaired**: `orchestration/views.py:249` and `achat/monitoring/redact.py:150` — a relative-level defect, not a missing module. Their owners are named; neither is in this work's diff. | `developer`, `architect`, `itso` |
| `D-58` | **Fourteen task notes**, one per increment, one writer each — the increment's artefact owner — and a reviewer who is never that writer. The `documentalist` writes `i0a`, `i3b`, `i8` and reviews the other eleven; its own three are reviewed by the `tester` (verification table reproduced at the landing SHA) with Project-Lead approval and a field counter-signature (`spec_specialist` for the blob pin, `itso` for security and reservation rows). The register is seeded once in `i0a` and restated byte-identically by every later note. | `documentalist`, `team_lead` |
| `D-59` | Hunk C is **one numbered heading**, `### 11.4 Component specification of the purchase component`, placed after hunk B and before `## 12. Tests`, followed by one keyword-free sentence naming `spec/achat-web.spec`. A prose sentence has no locator (`resolve()` is exact heading equality) and `DECLARED_HEADINGS` stays **9** because `found_headings` claims only declared prefixes — measured: `missing 0 / stray 0 / duplicated 0`. | `product_designer` (form), `spec_specialist` (verdict) |
| `D-60` | `SE-2`'s limb (b) fires at `C1` (ITSO ruling, rule 2): its re-decision is due **before `I0b`** and its register row carries `EXPIRED — re-decision required` or a re-issued bound. `SE-1` expires at **`I8`** on the `Version` move. One operator act, two effect dates. Every note that lands under `spec/` records the limb-by-limb status with its command and names the reading applied. | `itso`, `documentalist`, `spec_specialist` |
| `D-61` | The envelope is written from a **code-only mapping**, redacted on the object graph, `sort_keys=True`, and is a **redaction fixpoint**: `redact_text(serialized) == serialized`, `json.loads` succeeds before and after the read-side pass. It carries `schema_version`, `statut`, `motif_echec`, `dry_run`, `phase`, `offre_id`, `url_sha256`, `rapport_sha256`, `devise`, `prix_cents`, `note`, and the five pipeline counters. No URL, title, vendor name or justification. URLs are traced in the transcript and the report. | `dba_dwh_specialist`, `itso` |
| `D-62` | No fetch worker touches `record.Store` (thread-bound, measured `ProgrammingError`); every store write happens on the owning thread, which the row asserts. `AC-31`'s overlap oracle is a `threading.Barrier` plus an in-flight ledger in the transport seam, never a sleep or an elapsed-time assertion. | `architect`, `dba_dwh_specialist`, `tester` |
| `D-63` | `achat_web`'s import set is exactly `{achat.monitoring.record, achat.monitoring.state, achat.monitoring.redact, achat.errors, achat.presentation}`, `achat.errors` being a zero-import leaf; `presentation.wrap` and `redact.safe` are named prohibitions. The reverse equality stays: no module under `achat/` may name `achat_web`. | `architect` (final), `developer`, `itso` |
| `D-64` | `OFFER_FIELDS` is request §10's offer keys after the `D-03`/`D-04`/`D-05` renames **plus** `offre_id`, `delai_jours`, `avis`; the delivery mode belongs to the **action** envelope, never to an offer. `STEP_NAMES` is defined at `I2a` as a literal nine-tuple (`criteria`, `plan`, `fetch`, `normalize`, `extract`, `rank`, `confirm`, `pay`, `report`), each passing `SAFE_COMPONENT`. | `architect`, `developer` |
| `D-65` | `I2a` stays one gate; **`AC-12` splits across landings**: containment and an empty network-import set at `I2a`, the network-import equality at `I3`, the file-set equality at `I7` — the landing that creates the last of the sixteen modules. | `tester`, `architect` |
| `D-66` | `I5`'s "byte-identical re-render at two injected clocks" is **withdrawn**; `AC-03` governs: two renders at **one** injected date are byte-identical, a third at another date differs **only** inside the dated header cell, and the control is a raise-injecting patch on `datetime.now/today/utcnow` and `time.time/localtime/gmtime` plus a `date.today()` mutant. | `tester`, `architect` |
| `D-67` | The console is a **six-column table** with the widths of `D-54`, a dash (`-`) for an unanalysed offer — which is excluded from the ranking and never rendered `0/5` — and the analysis totality of `AC-02` applies to analysed offers only. | `product_designer` |
| `D-68` | The checklist baseline is the **measured** row count (**56**), never 55; a purchase row MUST NOT reuse an `sc` key pinned by `BLOCKED_SUBJECTS`, and carries `blocked (BLK-WEB-RENDER-ACHAT)` in a cell other than a duplicate key. `surface:` stays 5, `as-built:` 7, the demo expected set 17, `DECLARED_HEADINGS` 9; `COMPONENT_NAMES` grows from 16. | `product_designer` |
| `D-69` | `AC-06` compares a **declared file-set snapshot** (state database path, report path, transcript paths) per run in its own `ACHAT_STATE_DIR`, plus the report bytes and the JSON stdout — never the whole state root, whose run id and `asctime` log line always differ. | `dba_dwh_specialist`, `tester` |
| `D-70` | No check counts a literal that the write itself supplies. The retired literal is counted at its **post-write** value (`0`) with its pre-write value (`2`) as the positive control; the item is counted by `^\*\*R-A-15 \(`; `§7.2`'s prohibition is measured **on the diff**, with the whole-file `29` as its control. | `spec_specialist`, `tester`, `itso` |
| `D-71` | No count is derived: one command, at one commit, with its module list enumerated. The four governance modules give `Ran 108`; a sum of per-module runs, a module-selective run presented as the suite, and a predicted count are all inadmissible. | `tester`, `team_lead` |
| `D-72` | `AC-27`'s 120-character window is **withdrawn** for a same-sentence rule: every `§11` occurrence shares its sentence with one of the four reservation identifiers, `BLK-WEB-PAY` must appear, occurrence count ≥ 1. | `analyst`, `documentalist` |
| `D-73` | The corpus is **never** an input to a golden or to any acceptance expectation (`D-47`), and request §12.3's "recorded fixtures" is therefore a named deviation authorised by `OD-8(b)`, recorded as such, never as a "removed contradiction". | `analyst`, `documentalist` |
| `D-74` | `.env` is added to `.gitignore` before any document mentions it; the loader reads the process environment only; a PAN-, IBAN- or CVV-shaped value is excluded **by construction** from every field, and the leak scan carries a PAN sentinel because redaction does not cover it. | `itso` |
| `D-75` | A `spec/` landing that moves the `Version` row records its `SE` status in the same landing, limb by limb, with the command for each limb (`D-60`). | `documentalist` |

---

## 7. The texts this work writes

### 7.1 The authority write, `C1` + `C2`

**Hunk A** replaces `spec/acpgen_and_monitor.spec` lines 10-20 with one item carrying **exactly one** RFC 2119 keyword, on the consignment obligation, and **one** `*Check:*`:

```text
**R-A-15 (DEV consignment envelope).** A post-implementation ITSO recommendation
that no released requirement covers SHALL be consigned forward as one `CR-nn` item
of the consignment register at Part A §11.3, and only through that register's own
field set. An item missing a field is not consigned and stays open, and no item
outlives its expiry. The envelope takes nothing out of the ITSO zero-tolerance
decision rules of `agents/itso.md` §3: a finding that is blocking under those rules
when the DEV verdict is issued still blocks the delivery of that release, a
CISA KEV entry and a Critical finding are never consignable, and a High finding
reported after the DEV verdict reopens the release. A `CR-nn` row cites the ITSO
verdict identifier and the blob it was issued at in its `Evidence` cell, and is
void without that citation; a void row is not consigned.
*Check:* `grep -cE '^\*\*R-A-15 \(' spec/acpgen_and_monitor.spec` → 1;
`grep -c '^### 11\.3 ' spec/acpgen_and_monitor.spec` → 1;
`sed -n '/^### 11\.3 /,/^## 12\./p' spec/acpgen_and_monitor.spec | grep -c '^| Reopen trigger |'` → 1;
`grep -c 'DEV environment — recommendations after implementation' spec/acpgen_and_monitor.spec` → 0.
```

The last line is the **retirement count**: the literal was the defect (`SS-08`, `SEC-PIN-4`), so the write deletes both occurrences (lines 10 and 20) and no replacement text reintroduces the phrase. Its pre-write value, `2`, is the positive control of `AC-21`.

**Hunk B** inserts the carrier between the blank line that closes §11.2 and the `## 12. Tests (offline, synthetic fixtures only)` heading — anchored on that **heading text**, never on a line number, because hunk A moves every line below 10:

```text
### 11.3 Consigned recommendations (DEV — `R-A-15`)

This register is the only carrier of a consigned recommendation. One
`| Field | Content |` table per item is appended below, keyed `CR-nn`; the
register opens with no item at this blob. A reserved item that is not a
consignment uses the same fields and its own identifier. A row is written only
by the specification custodian, from the ITSO's own wording and class, and is
void without the ITSO verdict citation its `Evidence` field carries.

| Field | Content |
| --- | --- |
| Subject | the recommendation in the ITSO's own wording, with the `BLK-` or `NT-` identifier it carries |
| Classification | the class the ITSO stated at the DEV verdict, and the blob the verdict was issued at |
| Owner | exactly one accountable role, named with its profile path under `agents/` |
| Expiry (UTC) | one dated instant, `YYYY-MM-DDTHH:MM:SSZ`; at it the item reads `EXPIRED — re-decision required` |
| Reopen trigger | the observable event that returns the item to open, named as a command or a file condition — never the release-version row |
| Evidence | the citation against the reviewed commit, the ITSO verdict identifier and its blob; every carrier that must restate the row is named here |
```

**Six fields, stated once.** `Residual scope` and `Expiry, earlier event` are deliberately absent — a consignment that copied `SE-2`'s earlier event would expire in the landing that published it (`DBA-09`, `DOC-17`).

**Hunk C** adds one numbered heading and one keyword-free sentence:

```text
### 11.4 Component specification of the purchase component

The `achat` web-purchase component is specified in exactly one live text,
`spec/achat-web.spec`, reached from this heading; no clause of its behaviour is
stated here.
```

**Companions in `C1`:** `tests/test_spec_truthup.py:464` `range(1, 15)` → `range(1, 16)`, plus one assertion pair (`**R-A-15 (`, `### 11.3`) with a planted control; one `### Changed` bullet at the top of the first `### Changed` block (`CHANGELOG.md:132`); note `achat-web-cli-i0b`.

**`C2`** rewrites `tests/test_spec_blob_pin.py:82-84` only: `PINNED_COMMIT` = `C1`'s full SHA, `AUTHORITY_SHA256`/`AUTHORITY_LINE_COUNT` measured on `git show C1:spec/acpgen_and_monitor.spec`, `MONITORING_*` unchanged at `8140ed22…`/127, with the provenance comment naming this section and preserving the file's CRLF worktree bytes. The proof is the runner's summary line, **exactly `OK`**: an unreachable `PINNED_COMMIT` reaches `skipTest` and prints `OK (skipped=1)`, and the suite's skip gate reads markers only, so it cannot see that skip.

### 7.2 What `W1` must not contain

No `Version` literal, no `v2.4.0`, no `BLK-WEB-*` identifier, no `OD-` reference, no replacement bound for `SE-1`/`SE-2`, no component version, and no sentence saying a finding "does not block the delivery".

*Check* (diff-scoped, with the whole-file control `D-70`):

```text
git show <C1> --format= -- spec/acpgen_and_monitor.spec | grep -cE '^\+.*(v2\.4\.0|BLK-WEB-|OD-[0-9])' → 0
git show <C1> --format= -- spec/acpgen_and_monitor.spec | grep -cE '^-.*(v2\.4\.0|BLK-WEB-|OD-[0-9])' → 0
grep -c 'v2\.4\.0\|BLK-WEB-\|OD-[0-9]' spec/acpgen_and_monitor.spec → 29   (control: the pattern is live, the file is not empty)
grep -c 'does not block the delivery' spec/acpgen_and_monitor.spec → 0 after C1 (1 at 1aaa4e2)
```

### 7.3 `W2` at `I8`

Authority line 5 `| Version | v2.4.0 |`, line 28, and the 1083/1096 naming; then the pinned literals — `tests/test_spec_truthup.py:606`, `tests/test_release_docs.py:137`, `tests/test_orchestration_phase_migration.py:305`, `tests/test_acpgen_packaging.py:42`, `tests/test_orchestration_delivery.py:34` — with a written move-or-freeze decision for all **twelve** `v2.3.0` occurrences under `tests/`; then a **committed predicate** reading `docs/releases/v2.4.0.md`; then the re-pin. `SE-1` reads `EXPIRED — re-decision required` or is re-issued under `OD-9`. The document is written by the `documentalist` in the same landing.

Every note that lands under `spec/` carries an `SE` block: limb (a) `delivery.spec_release('.')`; limb (b) the nine enumerated locators of `tests/test_spec_blob_pin.py:88-110`, `grep -cE '^\*\*R-A-1[234] \('` → 3 unchanged, and the reading applied stated in writing with the deciding role named; limb (c) any rule-8 bypass without a recorded reservation; and `SE-1` as `Version`-move only.

### 7.4 The `AGENTS.md` landing

One bullet block inside `## Specification custodianship and the blob pin`, in the four-bullet idiom already there: every file under `spec/` that carries a `Component version` row and no `Version` row gets exactly one accountable owner; `spec/monitoring.spec` and `spec/achat-web.spec` name `developer` for content and `itso` for security redaction, with `spec_specialist` issuing the verdict; a component spec MUST NOT carry a `Version` row, MUST NOT be named by `AUTHORITY_SPEC_PATH`, and MUST be reviewed by a role other than its only writer; an ownerless component spec reopens the question. *Check:* the ownership predicate reports **0** unnamed component specs, with the component-spec set at **1** today and **2** after `I1`, and deleting the existing Part C owner row makes it red.

### 7.5 The corpus, `.env`, and the ignore trap

`tests/fixtures/web/operator/**` plus `PROVENANCE.md`: one row per file (scheme+host, redacted path, UTC capture stamp, recording seat, browser and UA, the verbatim authorisation sentence and the commit carrying it, the `robots.txt` note at retrieval, sha256 of the scrubbed bytes, scrubber version, reviewer and review commit). Bounds: ≤ 12 files, ≤ 64 KiB each, ≤ 512 KiB total, `text/html` UTF-8 only. **Eight scrub families**, one line-anchored pattern each, with a planted control reproducing 8/8: cookies and `Set-Cookie`; session identifiers; CSRF values; bearer/basic/api tokens and `Authorization`; personal data; tracking parameters; absolute local paths; e-mail addresses **and** order/transaction identifiers. Licensing: the repository holds no `LICENSE`, so each file carries a written permission or attribution note. Deletion: in the commit that deletes the extractor the page exercises. Never packaged: `include` gains only `achat_web*`, and the corpus lives under `tests/`.

`.env` is added to `.gitignore` in the commit that first documents it; the loader reads the process environment only and never a file. A golden MUST NOT be named `rapport-*.html` or `*.log`: `.gitignore:15,17` are unanchored and would silently untrack it, so `tests/fixtures/web/golden/regen.py` asserts `git check-ignore` rc 1 for every file it writes.

### 7.6 The design artefacts, before `I4`/`I5` code

`docs/design/achat-web-report.md` (all six terminal renders), `docs/design/achat-web-gates.md` (both prompts verbatim, the `pay` token, the refusal set equality), `docs/design/demo-achat/**` with its **own** asserted `expected/` set, the purchase rows of `component-inventory.md`, `interaction-guidelines.md` and `wcag-2-2-aa-checklist.md` (each rendered row exactly `blocked (BLK-WEB-RENDER-ACHAT)`, no conformance word, no reuse of a pinned `sc` key), `docs/design/review-achat-web.md` with its own required fields, and the index rows of `docs/design/README.md`. Each carries one committed path, one writer, and the growth of the closed equalities in the same commit.

Gate prompts, verbatim:

```text
Accept #1 (4/5, 299.99 EUR, VertEx SARL, standard delivery) ? [y/N] or a rank 1-5:
Type pay to confirm the payment for Aspirateur VertEx X40 from VertEx SARL (299.99 EUR):
```

### 7.7 Claim discipline

**Permitted:** *"V1 satisfies the fixture-only path of request §11 (`BLK-WEB-EGRESS`, `itso`, 2027-03-06T00:00:00Z; `BLK-WEB-PAY`, `itso`, 2027-01-05T00:00:00Z): no egress, no bank credential, secrets only from the environment. `robots.txt`, per-domain throttling and an identifiable User-Agent are not implemented (`BLK-WEB-EGRESS`). The report is one standalone HTML file verified by byte identity and text assertions; no browser rendered it (`BLK-WEB-RENDER-ACHAT`, `tester`, 2027-02-04T00:00:00Z). `ACHAT_LLM_PROVIDER=mistral` selects a class over a recorded transport and a live path fails closed with rc 1 (`BLK-WEB-LLM`, `itso`, 2027-01-20T00:00:00Z)."*

**Forbidden:** any sentence stating that V1 satisfies §11 as a whole; that `robots.txt` is respected, that deliveries are throttled or that an identifiable User-Agent is sent; that Mistral is called live or that a real provider was reached; that the report renders correctly in a named browser or meets a WCAG criterion (`BLK-WEB-RENDER-ACHAT`); **that a payment rail, a payment order or a bank credential exists, was used or was stored — gate 2 reads the literal `pay` on a TTY and stops before any state write (`BLK-WEB-PAY`)**; that operator-recorded fixtures are evidence of egress conformance.

---

## 8. Acceptance checks

### 8.1 Rows

Thirty-four rows, one per identifier, each with a runnable command and a planted control. `…` stands for `cd tests && ../.venv/Scripts/python.exe -B -m unittest discover -s . -t .`. `Cut from` is always `1aaa4e2`.

| ID | Clause | Command | Expected | Control | Measured at |
| --- | --- | --- | --- | --- | --- |
| `AC-01` | req §14.1 | `… -p "test_web_cli.py" -k DryRun -v` | rc 0, offers ≥ 1, 0 socket constructions, one run record | fixture transport calling `urlopen` → rc 1 | `I2b` |
| `AC-02` | req §14.2, §10 | `… -p "test_web_models.py" -k Note -v` | per analysed offer `type(note) is int`, `0 ≤ note ≤ 5`, justification non-empty; provider calls = ids as a multiset; unanalysed offer renders `-` | provider returns `4.5`, `""`, `True`, `6` → rc 1 `invalid_model_output` | `I7` |
| `AC-03` | req §14.3, §8 | `… -p "test_web_report.py" -k Determinism -k Safety -v` | two renders at one injected date byte-identical; a third a year later differs **only** inside the dated header cell; no `<link`, `<script`, `@import`, `url(`, `src=`; every `href` `^https?://`; `★`+`☆` = 5 per offer row beside `N out of 5` | raise-injecting patch on `datetime.now/today/utcnow` and `time.time/localtime/gmtime` for the whole render; a `date.today()` mutant reddens the date comparison; a `javascript:` url reddens | `I5` |
| `AC-04` | req §14.4 | `… -p "test_web_rank.py" -k TotalOrder -v` | order equals `(-score_milli, prix_cents, offre_id)` over repeated, shuffled ties; recommendation is rank 1 with a non-empty justification | reversed `offre_id` order | `I4` |
| `AC-05` | req §14.5, §11 | `… -p "test_web_gates.py" -k PaymentGuard -v` | spy adapter: 0 calls on `--dry-run`, 0 on `--yes` alone; gate 2 fed `y`, `yes`, `PAY`, empty, EOF → rc 3 and the report rendered; forced `confirmation_paiement: true` never reaches the spy; both fields `false` on every refused path; the accepted literal `pay` passes on a POSIX host and reads `Host: unverifiable` (`BLK-WEB-PAY`) here | plants `finish_attempt` before `pay`; the pty harness pre-feeds the answer so the pre-answer snapshot assertion reddens | `I6b` |
| `AC-06` | req §14.6, §9 | `… -p "test_web_providers.py" -k EnvSwitch -v` | provider class changes, criteria and offers identical, report bytes and stdout identical, declared file-set snapshot equal (run id and log line excluded, `D-69`) | divergent-output provider; a state-root-wide snapshot reddens | `I7` |
| `AC-07` | req §6, §10 | `… -p "test_web_console.py" -k Formats -v` | `--format json` key equality against `JSON_KEYS` both ways; `--format table` at 80/120/200 renders six columns in order, lines of 77/114/196, no cell dropped, a 200-character justification wrapped with the first line's lead strictly smaller than each continuation's | `achat.presentation.wrap`'s output reddens (every line indented 2 — measured); one dropped column reddens | `I2b` |
| `AC-08` | req §4, §7.4 | `… -p "test_web_fetch.py" -k Degradation -v` | universe ≥ 3 fixture pages; rc 0; exactly **one** `WARNING:`; healthy offers retained; `rejected_prices == 2`; all-failing → rc 1 `sources_down`; report carries `echec` | a defaulted price reddens; a `WARNING:`-free healthy-only run reddens the count | `I3` |
| `AC-09` | req §7.8 | `… -p "test_web_gates.py" -k ExitTable -v` | `set(codes_seen) == {0,1,2,3,130}` and every code produced by an exercised path; no `--pay` flag by option-set equality | plants `EXIT_CONFIRM = EXIT_USAGE = 2` (collision) and an unproduced `4` | `I6b` |
| `AC-10` | req §8, §11 | `… -p "test_web_redaction.py" -k Sentinels -k Fixpoint -v` | scanned artefacts ≥ 1 and the sentinel present in the input; zero hits of `{password, token, authorization, pan, iban, email}` across state root, `.achat-cli/transcripts/`, report, stdout and traceback; `***REDACTED***` present; every written line parses as JSON; `redact_text(serialized) == serialized` | an unredacted fixture fails; a PAN planted in an extracted field reddens the scan; a console sanitiser calling `redact.safe` raises | `I6b` |
| `AC-11` | req §11, §15 | `… -p "test_web_state.py" -k RunRecord -v` | `kind = achat-web`, the nine step names, every step terminal (`passed`/`failed`), the envelope a fixpoint carrying `schema_version`, `statut`, `dry_run`, `phase`, `offre_id`, `url_sha256`, `rapport_sha256` and the five counters; fingerprint `(0x41434854, 1, delete)` and the schema digest **on a file store**; URLs traced in the transcript and the report, never inside the envelope | plants a business word in the step-status column; a URL in the envelope raises `JSONDecodeError`; `:memory:` reads `memory`, so a memory-backed fingerprint reddens | `I7` |
| `AC-12` | req §11, §4 | `… -p "test_web_static_scans.py" -k ImportBoundary -v` | at `I2a`: `set(created) ⊆ set(declared)`, `len(created) ≥ 1`, network-import set **empty**; at `I3`: network imports exactly `{fetch.py}` with `urllib.request` in one module and one function; at `I7`: file-set equality against the sixteen declared modules; reverse equality for `achat_web` under `achat/` | one planted violation per family, including a second importer; each stage reddens on a non-empty universe | `I2a`, `I3`, `I7` |
| `AC-13` | req §12, §9 | `… -p "test_web_transport.py" -k FailClosed -v` | the patched attribute exists pre-patch; patched-to-raise → rc 0 with zero instantiations; recording factory → `len(recorded) == requested_sources` | the unpatched live path raises or rc 1; an import-time instantiation reddens | `I3` |
| `AC-14` | req §14.3, §8 | `… -p "test_web_report.py" -k ReportPath -v` | default argv writes one `./rapport-<ts>.html`; an explicit `--rapport` path honoured; `--no-rapport` writes none; `.achat-cli/reports/` never created | a run writing into `.achat-cli/reports/` reddens (real path, never `git status`: `.gitignore:14-17`) | `I5` |
| `AC-15` | req §10, §5 | `… -p "test_web_models.py" -k OfferKeys -v` | `OFFER_FIELDS` = request §10's offer keys after the renames plus `offre_id`, `delai_jours`, `avis`; equality both ways; no delivery mode in an offer | one extra key and one missing key redden | `I2a` |
| `AC-16` | req §10 | `… -p "test_web_normalize.py" -k Integers -v` | universe ≥ 5 fixtures; `counts == {"price_ok": 3, "price_rejected": 2, "note_ok": 3, "note_rejected": 0}`; `type(prix_cents) is int` and `type(note) is int` | accepting `"299,99 €"` as a float reddens; accepting `"n/a"` moves the rejected count | `I3` |
| `AC-17` | req §7.4 | `… -p "test_web_normalize.py" -k CanonicalDedup -v` | query, fragment, default port and trailing slash dropped, host lowercased, NFC and case-fold on seller and title; a tracking-query pair collapses; two real pages stay two | a collision pair planted to collide wrongly | `I3` |
| `AC-18` | req §7.5 | `… -p "test_web_rank.py" -k TopN -v` | `len(ranked) == 5` first; `len(retained(n)) == min(n, 5)` for n ∈ {0,1,3,5,9}; truncation disclosed exactly once in the console and once in the report | `ranked[:]` retains 5 at n=3 and reddens | `I4` |
| `AC-19` | req §6 | `… -p "test_web_sources.py" -k VendorFilter -v` | `--vendeur` filters after normalization on the case-folded vendor; a mixed-case vendor keeps its offer; an all-filtered run is `echec/no_match` rc 1 | a pre-normalization filter reddens | `I3` |
| `AC-20` | req §6 | `… -p "test_web_sources.py" -k SourceCount -v` | `--sources` defaults to 5; the model's list is truncated and unknown sources dropped; with 7 fixtures exactly 5 are touched | a control touching 7 reddens | `I3` |
| `AC-21` | plan §7.1 | `… -m unittest test_spec_truthup` plus the four greps of §7.1 | items 15 = keywords 15 = `*Check:*` 15; `### 11.3` once; `### 11.4` once; block 11.2 still 3/3/3; `Reopen trigger` field row 3; the retired literal **0** | `git show 1aaa4e2:spec/acpgen_and_monitor.spec \| grep -c …` → 2 (the literal's pre-write value); dropping one keyword reddens `test_spec_truthup` | `I0b` |
| `AC-22` | plan §7.3 | `… -m unittest test_release_docs test_spec_authority`; `delivery.spec_release('.')`; `test -f docs/releases/v2.4.0.md` | `v2.3.0` before `W2`, `v2.4.0` after; the file absent then present; exactly one `Version` row under `spec/`; one committed predicate reads the document | a `Version` row planted in `spec/achat-web.spec` reddens `test_spec_authority`; a document without a reader reddens the predicate row | `I8` |
| `AC-23` | plan §7.2 | `… -p "test_web_reservations.py" -k Rows -v` | four rows exist (`rows ≥ 4` asserted first); the six-field set named once; `owner ∈ {itso, tester}`; expiry a full `YYYY-MM-DDTHH:MM:SSZ` matching the four literals; reopen non-empty and never the release-version row; run-state cell `no-run-row (this request, kind achat-web)`; three rule-7(b) rows and one consignment | an empty owner, a bare date, a past expiry or a duplicated `SE-2` event reddens | `I8` |
| `AC-24` | plan §7.4 | `… -p "test_web_ownership.py" -k Predicate -v` | 0 unnamed component specs; component-spec count 1 today, 2 after `I1` | deleting the Part C owner row reddens; a `spec/` file carrying neither row is not counted | `I1a` |
| `AC-25` | plan §7.5 | `… -p "test_web_corpus.py" -k Provenance -v` | `scanned ≥ 1` asserted first; every file has a `PROVENANCE.md` row; ≤ 12 files, ≤ 64 KiB each, ≤ 512 KiB total, `text/html` UTF-8; `sha256sum -c` clean | one file without a row reddens; an oversize file reddens | `I3b` |
| `AC-26` | plan §7.5 | `… -p "test_web_corpus.py" -k Scrub -k Reviewers -v` | 0 hits over the **eight** families inside `operator/`; file count = row count; reviewers ≠ recording seat; not packaged | a planted file under `synthetic/scrub/planted/` reproduces **8/8**; deleting one pattern drops it to 7 | `I3b` |
| `AC-27` | plan §7.7 | `… -p "test_web_claims.py" -k SameSentence -v` | every `§11` occurrence shares its sentence with one of the four reservation identifiers; `BLK-WEB-PAY` present; occurrence count ≥ 1 | a blanket-conformance sentence reddens; an occurrence without an identifier reddens | `I5` |
| `AC-28` | plan §7.2 | `grep -c 'BLK-WEB-RENDER' spec/acpgen_and_monitor.spec`; the reservation row scan | the bare identifier's count does not increase (3 at base, 4 in `docs/releases/v2.3.0.md`); the purchase row uses `BLK-WEB-RENDER-ACHAT` | a purchase row reusing the bare identifier under `tester` reddens | `I8` |
| `AC-29` | plan §7.1 | `… -p "test_web_register.py" -k FieldSet -v` | `### 11.3` once; its field column equals exactly the six declared names; it does **not** contain `Residual scope` or `Expiry, earlier event` | swapping `Reopen trigger` for `Residual scope` reddens the set equality; adding an earlier-event row reddens the MUST-NOT | `I0b` |
| `AC-30` | plan §7.1 | `… -m unittest test_spec_blob_pin \| tail -3` | `PINNED_COMMIT`, `AUTHORITY_SHA256`, `AUTHORITY_LINE_COUNT` equal `git show <C1>:spec/acpgen_and_monitor.spec`; summary line exactly `OK` | a byte flip reddens; an unreachable SHA prints `OK (skipped=1)` and reddens the exact-`OK` assertion | `I0b` |
| `AC-31` | req §7.3 | `… -p "test_web_fetch.py" -k ParallelOverlap -k SequentialReference -v` | `max_in_flight ≥ 2` from the ledger; `entered_order != declared_order`; output byte-identical to the sequential reference; the store write observed on the main thread | a sequential fetcher raises `BrokenBarrierError` and reports `max_in_flight == 1`; the barrier's 5 s timeout is a liveness guard, never an elapsed-time assertion | `I3` |
| `AC-32` | req §8 | `… -p "test_web_report.py" -k SelfContained -v` | zero external reference, zero `http` in `link`/`src`, `blocked (BLK-WEB-RENDER-ACHAT)` present, the rendered half **never** `Pass`; one `<title>`, `lang="en"`, `th scope="col"` on every header cell, no `aria-label`, a visible `Recommended` label, request §8's reading order as document order | a `<link rel=stylesheet>` reddens; a row coupling `Pass` with `rendered\|browser\|contrast\|reflow` reddens | `I5` |
| `AC-33` | req §2, plan §7.4 | `test -f docs/plans/achat-web-cli-intake.md`; the register scan | the intake artefact exists; every question carries its numbered options and an answer; `REG-01…REG-14` seeded; the analyst's closure or its open list recorded | a question without an answer reddens; an unseeded register reddens | `I0a` |
| `AC-34` | req §7.7 | `… -p "test_web_gates.py" -k GateOne -v` | gate 1 defaults to `N`; rank 2 can be selected; the selected offer is what gate 2 and the report carry; no `--pay` flag by option-set equality | a non-defaulting prompt reddens; a gate 1 that proceeds on EOF reddens | `I6a` |

### 8.2 The rules `I1` must pin

Every blocking finding of this pass lands as a rule line with one RFC 2119 keyword, a stable ID and a `*Check:*` in `spec/achat-web.spec` — never in the authority (`D-36`). **The list is re-derived, not copied**: any identifier named here carries a body, a keyword and a check in `achat-web-cli-contributions.md`; an identifier with no body is either given one or deleted before `I1` lands.

| Family | Members this pass requires | Owner of the bodies |
| --- | --- | --- |
| Requirements | `AW-R-34`…`AW-R-40`, plus `AW-R-30`, `AW-R-32`, `AW-R-33` reinstated (the key-set pin, the deviation-to-operator rule, the published trace matrix) | `analyst` |
| Architecture | `AR-01`…`AR-19`, with the nine bodyless v4 entries (`ARCH-01`…`05`, `07`…`10`) bodied or deleted and `ARCH-06` restated as an AST equality | `architect` |
| Security | `IS-SEC-01`…`IS-SEC-15`, `SEC-PIN-1`…`4`, `SEC-PRE-1`, `SEC-ADV-1`, and the adopted `SEC-V4-*` set | `itso` |
| Data | `DBA-08`…`DBA-21` | `dba_dwh_specialist` |
| Implementation | `DV-01`…`DV-27`, `F-DEV-01`…`05` | `developer` |
| Verification | `T-01`…`T-17`, `TST-01`…`TST-07` | `tester` |
| Governance | `TL-10`…`TL-22` | `team_lead` |
| Design | `PD-01`…`PD-15` | `product_designer` |
| Documentation | `DOC-01`…`DOC-17` | `documentalist` |
| Specification | `SS-06`…`SS-14`, `F-SS-12`…`18` | `spec_specialist` |

The file carries `Component version` and **no** `Version` row (`AR-04`), one keyword-free Part C pointer, and its own discipline test `tests/test_achat_web_spec.py`. The triple audit — every named identifier has a body, a keyword and a check — is a gate fact.

### 8.3 The gate

| Document | Verdict now, at `5364a72a…`/3251 | Condition that flips it |
| --- | --- | --- |
| `spec/acpgen_and_monitor.spec` | **WITHHELD** | `C1`+`C2` land, `AC-21`, `AC-29` and `AC-30` green, the `SE-2` re-decision recorded in the landing, and the ITSO verdict re-issued **at the new blob** |
| `spec/monitoring.spec` | **GRANTED** | any write touching it defers the Part C redaction verdict to the ITSO again. Its grant is a pointer/ownership grant: it carries one keyword in 127 lines and is not the model for the new component document |
| `spec/achat-web.spec` | **WITHHELD** — the file does not exist | `I1` lands it with every rule of §8.2 and its own check |
| `spec/achat-web-cli.spec` | **GRANTED as request scope only** | it stays byte-unchanged |

Disturbed governance checks and their amendment: `test_spec_truthup` (`:464`), `test_spec_blob_pin` (`C2`, again at `W2`), `test_release_docs` (version literal, the `SE` identifier set, the new `v2.4.0` predicate), `test_orchestration_phase_migration.py:305`, `test_acpgen_packaging.py:42`, `test_orchestration_delivery.py:34`, `test_design_checklist` (purchase rows, `COMPONENT_NAMES`, the checklist baseline), `test_design_asbuilt` (the purchase as-built page), `test_suite_size` (the derived allowlist gains `achat_web*`; `MIN_TESTS` stays a floor), `test_achat_static_scans` (the reverse-equality half names only `acpgen` today), `tests/support/staticscan.py` (cannot express a dotted module name). **No amendment** to `test_spec_authority`, `test_achat_layering` or `test_achat_token_surface` beyond their new siblings.

### 8.4 Count discipline

A count is quoted only from the exact command at the named commit, with the module list enumerated (`D-71`). Three seats produced `108`, `99` and `164` for "the governance modules" by three different selections; a sum of per-module runs is not a suite count, and a module-selective run is not equivalent to discovery — measured: `-m unittest test_orchestration_delivery` alone reports `ModuleNotFoundError: No module named 'orchestration'` while passing under `discover`. The three admissible quotations are the discover total, one module's `Ran N` from `-m unittest <module>`, and the pin module's `Ran 26` with `0 skipped`.

---

## 9. Role contributions

Ten seats, ten contributions, recorded in `achat-web-cli-contributions.md §23`–`§33`. None was unavailable. `product_designer` is **required** by rule 3, not advisory.

| Role | Contribution in this pass |
| --- | --- |
| `team_lead` | The assignment frame in two waves, the rule-6 pre-check, twenty-two reconciliation rulings, the allocation of seventeen unowned paths, the twelve-fact acceptance gate, and the ruling that v5 may be submitted once the corrections are folded. |
| `spec_specialist` | Gate **WITHHELD** at the blob and **not re-triggered**; the corrected hunk A (one keyword on the obligation), hunk B's heading anchor and six-field set, hunk C as a heading, the diff-scoped §7.2 check, the re-pin triple and the skip mechanism, and the finding that §8.2's 79 identifiers do not match the record (17 bodyless, 4 keywordless). |
| `analyst` | The clause trace (59 units: 38 asserted, 14 cited only, 5 unrowed, 2 reserved), the withdrawal of "no clause is uncovered", the four wrong rule bodies, the five questions and the operator status of one of them, and the prioritisation finding that the payment-guard proof belongs at `I2b` and `I3b` off the critical path. |
| `architect` | The base re-measured as an equality; the widened import set with two named prohibitions; `STEP_NAMES` defined; `OFFER_FIELDS` re-derived; exit `4` withdrawn; `AC-12` staged across landings; the ignore trap; the thread-bound store; the `I5` contradiction; and the withdrawal of his own earlier reverse-scan claim. |
| `itso` | **WITHHELD** at `5364a72a…`/3251 with owner and expiry; the three-reservation/one-consignment split and the rule-8 prohibition; the KEV/Critical carve-out and the verdict citation hunk B needs; the ruling that `SE-2`'s limb (b) fires at `C1`; the `.env` gap, the PAN-in-clear measurement, and the advisory record (NVD, OSV, EPSS and the GitHub advisory page reached; CISA KEV, PSF and `api.github.com` unreachable, so no closure rests on it). |
| `dba_dwh_specialist` | No migration, with the measured 1/9/9/0 replay; the thread-binding constraint; the envelope-as-fixpoint rule with the `JSONDecodeError` and PAN-in-clear evidence; the fingerprint recipe and its nine objects; `AC-06`'s impossible snapshot; full `Z` instants; `no-run-row` scoped to this request. |
| `developer` | Implementability after four corrections; the two-commit mechanism with `OK (skipped=2)` reproduced; every anchor (lines 10-20, `## 12. Tests`, `:464`, `CHANGELOG:132`); the include hunk's real purpose (the allowlist, not packaging); the CRLF constraint; sixteen modules; and the correction that `achat/presentation.py:32` does define `wrap`. |
| `tester` | The set closed at 34 rows with a command and a control each; the `AC-05` split reverted; fourteen blocking row corrections; nine vacuous-base rows guarded; the count discipline with the three-method contradiction; and the barrier-plus-ledger oracle that makes `AC-31` measurable without a wall clock. |
| `documentalist` | Fourteen notes with the writer/reviewer split; the register seeded once; four checks aimed at files that never exist and two satisfied at base; the four `v2.4.0` occurrences; the `SE` limb-by-limb obligation; the carrier corrections (`achat-monitoring.md:335`, `docs/README.md`, `CHANGELOG` 421); the corrected §7.7 sentences; and the record's run/attempt identity. |
| `product_designer` | **Required.** The locator ruling (`### 11.4`, `DECLARED_HEADINGS` stays 9); the gate-2 prompt that omitted title and vendor; `AC-07`'s unfalsifiable control and the pinned six columns and widths; the score rendering, the dash rule and the single function as rules; the checklist baseline of 56 and the pinned-`sc` collision; and the two design tests plus two unguarded artefact families. |

---

## 10. Required-role gaps, governance findings and open items

1. **No seat was unavailable.** Ten seats delivered; `product_designer` is required, and `spec_specialist` was reinstated after the operator's seat list omitted it.
2. **Three consultations must be repeated, never reused**: the ITSO verdict at the blob `C1` produces, the specification-gate verdict at that same blob, and the tester's reproduction of every row at the landing SHA. This pass's ITSO is a consultation, not the independent integration review `AGENTS.md` requires.
3. **The gate cannot pass before `I0b`.** Both bars are independent: the blob is unpinned, and the amended clause has not landed.
4. **Open to the operator, and only these three** — recorded as `OD-9`, `OD-10`, `OD-11` in the intake artefact at `I0a`:
   - `OD-9` — re-issue or accept expiry of `SE-2` **before `I0b`**, and of `SE-1` at `I8`, with owner and dated expiry.
   - `OD-10` — the cart action of request §2.5/§7.8, which no reservation names: recorded intent only, a fixture adapter, or a recorded supersession.
   - `OD-11` — the "modifie" half of request §7.7 against `D-33`'s selection-only reading.
5. **Two request-clause deviations require the operator's word**: the recorded-fixture integration of request §12.3 replaced by the synthetic canon under `OD-8(b)` (`D-73`), and the modify half of §7.7 (`OD-11`).
6. **The tree is red and the branch is unpublished** (`D-48`): `I0b` restores the pin, and integration absorbs the documentation-only tip by merge.
7. **Two base defects are registered, not repaired** (`D-57`): `orchestration/views.py:249` and `achat/monitoring/redact.py:150`.
8. **The corpus does not exist yet**: until `I3b` lands, `AC-25`/`AC-26` read `Not Tested`, never `Pass`.
9. **Host limits**: no browser, no assistive technology, no TTY-verified `pay`, no live provider, no `hypothesis`/`mutmut`/`coverage`, no Oracle or ODT execution. Every record this pass writes carries: *"Measured on win64 CPython 3.14.7 only; POSIX owner-only permissions, POSIX pty confirmation, real browser rendering and a live provider are not verified on this host, and nothing below asserts them."*

---

## 11. Risks, debt and limits

| ID | Risk | Mitigation |
| --- | --- | --- |
| `R-1` | The tree is red and the branch unpublished until `I0b` | `§4` order; nothing purchase-facing starts before it |
| `R-2` | The authority write is the run's only one, so a defect costs the whole run | `§7.1` fixes the text and the counts; `D-44`/`D-70` make each hunk falsifiable; the gate flips only on measured values |
| `R-3` | Operator pages diverge from a live site or carry identifiers | `D-47`: recorded extracts only, provenance rows, eight scrub families with an 8/8 planted control, two reviewers, bounds, no golden input, never packaged |
| `R-4` | The determinism claim is over-stated | `D-66`, `AC-03`: no ambient clock inside the artefact, no duration, the filename is not rendered, only the dated header cell varies |
| `R-5` | The accepted TTY path is unverifiable here | `AC-05` marks it `Host: unverifiable`; the refusal half is proven over a pipe |
| `R-6` | The 2027 expiries are literals nobody executes | `AC-23` asserts the field and the form; one expiry *is* executed — `SE-2`'s limb (b) fires at `C1` (`D-60`) |
| `R-7` | The envelope rule is a base limitation, not a repair | `D-61`, `AC-10`, `AC-11`: a fixpoint envelope and a named base defect in `record.finish_attempt` |
| `DB-WEB-1` | No `ruff`, no `mypy`, no annotations | Debt, deviation signed at `OD-5` |
| `DB-WEB-3` | The offer set is one TEXT envelope; per-offer rows need a `USER_VERSION 2` contract that does not exist | `schema_version` and `rapport_sha256` in the envelope; `D-52`; debt named |
| `DB-WEB-4` | Nothing tests the documentation index | Debt with owner `documentalist` and a reopen condition; `DOC-09` adds the planted control |
| `DB-WEB-5` | `achat.monitoring.redact.safe` is unusable today | `D-35`/`D-74` forbid calling it; the base defect is registered (`D-57`) |
| `DB-WEB-6` | `tests/support/staticscan.py` cannot express a dotted module name | `AC-12`'s AST predicate is stated literally; the helper gains it in the same commit (`AR-17`) |

---

## 12. Next steps, in order

1. Record the three open answers in this plan and in the intake artefact (`I0a`); seed `REG-01…REG-14`.
2. Plan review, then approval of this revision by the console operator.
3. `I0b` on `task/achat-web-i0b` cut from `1aaa4e2…`: `C1` (write; 15/15/15; the literal retired to 0; `test_spec_truthup` green), then `C2` (re-pin; `test_spec_blob_pin` summary exactly `OK`), then the gate re-run, the ITSO verdict re-issued at the new blob, and the `SE-2` re-decision recorded.
4. `I1a` the `AGENTS.md` ownership landing; then `I1` `spec/achat-web.spec` with the re-derived rules of `§8.2` — mandated by `AGENTS.md` ("Planning") and not deferrable to the approval.
5. `I2a … I8` in the order of `§4` under the ownership of `§5`, with `I3b` parallel from `I3`; the tester and ITSO review the **same** synchronized commit and re-execute `AC-01…AC-34` from that SHA.
6. `I8` closes the documentation — guide, fourteen notes, register, the `v2.3.0` correction of fact, `CHANGELOG`, `docs/releases/v2.4.0.md`, the `v2.4.0` predicate — then the integration procedure of `AGENTS.md` applies, with the version branch created only at the verified published commit.
