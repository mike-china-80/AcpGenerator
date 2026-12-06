# Proposed plan — `achat` web-purchase CLI, V1 (revision v6)

| Key | Value |
| --- | --- |
| Status | **Revision v6, produced by the plan step (2026-12-06), prepared read-only.** Two consultation waves, ten seats, ten contributions (`§9`, record `§34`–`§44`). Submitted for plan review and operator approval; the console owns approval and the step transition. **No decision is left open to the operator**: the three answers of the previous attempt are folded, and the values they left unnamed are proposed by their owner and carried by this revision's approval (`§10`). |
| Request | [`spec/achat-web-cli.spec`](../spec/achat-web-cli.spec) — 186 lines, French, `sha256` `64d175dc…`, committed at `a22ac7b`. It is the operator's request and defines its scope. Its reference [`spec/monitoring.spec`](../spec/monitoring.spec) is `8140ed22…` / 127 lines, gate `GRANTED`, unchanged by this work. |
| Base | `1aaa4e2e219a3751e59ec72d6fc6ec8a652bed69` = `origin/task/acpgen-v2.3.0`, an equality rather than a strict ancestry (`git rev-parse` of both names returns one object). Every increment branch is cut from it by full SHA (`D-48`). |
| Tree submitted from | `d0341de`, branch `task/acpgen-v2.3.0`, `git status --porcelain` → 0 lines, `git rev-list --left-right --count origin/task/acpgen-v2.3.0...HEAD` → `0 0`: **synchronized with the remote, nothing unpublished**. The contract surface is still unchanged since the base — `git diff --name-only 1aaa4e2 d0341de -- achat/ orchestration/ tests/ pyproject.toml` → **one** path, `tests/test_spec_blob_pin.py`, the re-pin commit `cfc596d`, and no module of the shipped package moved. |
| Authority blob | on disk and at `d0341de`: `5364a72a04130ef5bc2b8b634e5a5076cb90e215ccceff750123b03f091e9539` / **3251** lines, identical in both. `tests/test_spec_blob_pin.py:82-84` now names `1aaa4e2` / `5364a72a…` / **3251**, so the pin is **green at a clean tree**: `cd tests && … -m unittest test_spec_blob_pin` → `Ran 26`, `OK`, 0 skipped. v5's "red at a clean tree" was true at `78edab3` and is replaced here (`SS-21`); the re-pin landed at `cfc596d`. |
| Contributions | [`achat-web-cli-contributions.md`](achat-web-cli-contributions.md) — this pass's two waves in `§34`–`§44` (frame and rulings, four wave-1 seats, five wave-2 seats, the reconciliation), and the previous pass's ten contributions in `§23`–`§33`, every rule body and every `*Check:*`. [`achat-web-cli-review.md`](achat-web-cli-review.md) holds the earlier plan-review pass. |
| Gate | **WITHHELD** at `5364a72a…` / 3251. The blob did not move this pass (`git diff --name-only 57ac17e d0341de -- spec/acpgen_and_monitor.spec` → 0), so the gate is neither re-triggered nor discharged: the verdict in force was issued at `ef668c20…`/3237 and was voided when the request's `OD-1` clause landed at `1aaa4e2`; the pin now names the live blob (`1aaa4e2` / `5364a72a…` / 3251, `OK`), and `C1`+`C2` must re-issue the verdict at the blob they produce. |
| Delta | `OD-9`, `OD-10`, `OD-11` answered by the operator and folded here: the cart is superseded, not deleted (`D-76`); gate 1's intended behaviour is stated (`D-79`); both accepted risks are re-issued at their own landing with dated expiries (`D-80`). |
| Mode | read-only. This step wrote only this plan, its contributions record and one `CHANGELOG` bullet. No `spec/`, `achat/`, `orchestration/`, `tests/` or `pyproject.toml` byte was written. |
| Language | Generated content is English (`AGENTS.md`, "Language"). The French request stays byte-unchanged and is non-normative (`D-10`). The conversation with the operator stays French. |

---

## 0. What revision v6 changes, and why

The console returned three operator answers on the previous attempt's open decisions. Revision v6 folds them with the ten consultations of this pass. No settled ruling of revision v5 is re-litigated, and the four rulings of this pass's own wave 1 that the verification waves refuted are corrected here rather than carried (`§44`). In order:

1. **The cart is superseded, never deleted** (`D-76`, `AW-R-41`, `DOC-18`, `IS-SEC-13`). Request §2.5, §4's action layer, §5.5's action generation and §7.8's cart step become one named deviation, `DEV-WEB-1`, with no expiry and one reopen condition; every carrier states it in one sentence that names `BLK-WEB-PAY`, and the French request stays byte-unchanged. V1 ends at gate 2.
2. **Gate 1's intended behaviour is stated instead of asked** (`D-79`, `AW-R-43`…`AW-R-46`, `PD-18`…`PD-21`). Confirm rank 1, substitute another retained offer by its rank, or abort: three outcomes, one single retry, a marker riding the existing rank cell, and rc 3 for every refusal — including a missing terminal, which is a gate refusal and not a usage error.
3. **Both accepted risks are re-issued at their own landing** (`D-80`, `IS-SEC-10`…`IS-SEC-12`). `SE-2` is re-issued at `C1` to `2027-02-06T00:00:00Z` and `SE-1` at `I8` to `2027-03-06T00:00:00Z`; each names its issuing landing **consumed**, scopes its earlier event to the authority **file** and to the next landing touching that file's security clause set, and adds no field. A re-issue that re-armed itself would expire on arrival and would record a decision that grants no window.
4. **`C1` becomes a three-carrier landing** (`DV-29`, `DOC-19`, `SS-16`). The `SE-2` cells are byte-identical in the authority, `docs/releases/v2.3.0.md` and `docs/tasks/acpgen-v2.3.0-closure.md`, and `tests/test_release_docs.py` compares them cell by cell — so one landing, two writers, six files, and no red intermediate tree. It starts **green**: the pin already names the live blob.
5. **The action surface becomes an absence, not a dormant module** (`D-78`, `AR-20`…`AR-26`, `DV-34`, `T-19`). `achat_web/actions.py` is not declared, the set is fifteen, no seam survives that no path calls, and the payment guard is proven by zero transport constructions on every path including an accepted `pay` — the spy of `AC-05` had nothing left to patch.
6. **`statut` has four declared values and three assignable ones** (`D-77`, `AW-R-42`, `DBA-22`, `DBA-25`). `commande` is reached by no path and rendered nowhere, the writer refuses it **before** the `UPDATE` because a planted value is itself a redaction fixpoint, and `confirme` means an authorisation recorded with nothing executed.
7. **Exit `3` gets its single declaration site** (`D-82`, `AR-22`, `AR-23`, `DV-30`, `T-20`). `EXIT_DECLINED` lives in `achat_web/errors.py`; `achat/errors.py` stays byte-unchanged and the only terminal gate on that side returns `2`, so both gates translate into `3` explicitly.
8. **The delivery mode and the confirmed-offer identity get carriers** (`D-81`, `AW-R-47`, `PD-22`, `DBA-26`, `DV-35`). The delivery mode is a run-document scalar with a closed four-value vocabulary, in the JSON key set and absent from both the offer key set and the redaction envelope; `offre_confirmee_id` and `rang_confirme` are derived and present in both sets.
9. **The stale measurements are replaced, not carried** (`SS-21`, `DOC-28`, `T-18`): the pin is green at `d0341de`, the branch is published, the component-spec set is **2**, the `CHANGELOG` anchors are `Changed` 167 and `Security` 490, `SECRET_KEYS` holds **19** names, and `ACW-22`'s oracle is already satisfied at base and is withdrawn.
10. **The amended-row set grows from four to ten** (`D-83`, `T-28`). `TL-30`'s "amend four rows" is superseded inside the same revision: the set stays closed at thirty-four rows with no `AC-35`, but every row whose expected value the delta moves is amended, and two of them move landing because their carriers do not exist at `I5`.

### 0.1 Carried from revision v5, unchanged by this pass

Revision v5 folded the twenty-two rulings of its own pass and repaired, in order:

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

Measured at `d0341de`, clean tree, on `win64 CPython 3.14.7` unless stated. The full command of every row is in `achat-web-cli-contributions.md §23` and, for every value this pass replaced, in `§34`–`§44`.

| Measurement | Command | Value |
| --- | --- | --- |
| Base identity | `git rev-parse origin/task/acpgen-v2.3.0 1aaa4e2` | one object, `1aaa4e2e…`; `merge-base --is-ancestor` rc 0 **both ways** |
| Position | `git rev-list --left-right --count origin/task/acpgen-v2.3.0...HEAD` | `0 0`, **published**; v5's `0 4` was true at `78edab3` and four documentation commits have since been pushed |
| Contract surface | `git diff --name-only 1aaa4e2 78edab3 -- spec/ achat/ orchestration/ tests/ pyproject.toml \| wc -l` | `0` |
| Blobs | `sha256sum spec/*.spec; wc -l spec/*.spec` | authority `5364a72a…`/3251, monitoring `8140ed22…`/127, request `64d175dc…`/186 |
| Pin | `cd tests && … -m unittest test_spec_blob_pin` | `Ran 26`, **`OK`**, 0 skipped: `PINNED_COMMIT` `1aaa4e2`, `AUTHORITY_SHA256` `5364a72a…`, `AUTHORITY_LINE_COUNT` 3251 all equal the live blob |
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
| Component-spec set | `grep -lE '^\| *Component version' spec/*.spec`; `grep -c 'spec/monitoring.spec' AGENTS.md` | **2** component specs, `{monitoring.spec, orchestrator_gui.spec}`, of which one is named in `AGENTS.md`. The authority carries a `Version` row and is excluded by `AR-04`, so `AC-24` reads 2 today and 3 after `I1`, not 1 and 2 |
| Release answer | `delivery.spec_release('.')`; `ls docs/releases` | `v2.3.0`; six documents, **no `v2.4.0.md`** |
| Withdrawn plan | `grep -c 'v2\.4\.0' docs/plans/acpgen2-plan.md` | **4** (`:83`, `:106`, `:139`, `:208`); withdrawal notice lines **3-10** |
| `CHANGELOG` anchors | `grep -n '^## \|^### ' CHANGELOG.md` | at `d0341de`: first `### Changed` block **167**, `### Security` **490**; v5's `132`/`421` hold only at `78edab3`, so every anchor is read at its landing (`DOC-26`) |
| Design equalities | `test_design_checklist.py:388-393`, `test_design_asbuilt.py:293`, `EXPECTED_FILES`, `COMPONENT_NAMES`, checklist rows | `surface:` **5**, `as-built:` **7**, demo expected **17**, `COMPONENT_NAMES` **16**, checklist rows **56**, `DECLARED_HEADINGS` **9** |
| Locator mechanics | `test_design_checklist.py:237-241`; `test_spec_blob_pin.py:225-232` | `resolve()` = exact equality on a normalised **heading** line; `found_headings` claims only titles starting with a declared prefix |
| Design-test guards | `REVIEW_PAGE`, `CONSOLE_MODULES`, `EXPECTED_FILES` | single constants over the shipped pages: `demo-achat/**` and a purchase review record are read by **nothing** |
| Register carriers | `grep -c '^### 11\.3 '`; `grep -c '^\| Reopen trigger \|'`; `RISK_FIELDS` | `0`; `2`; six names, two of which (`Residual scope`, `Expiry, earlier event`) a consignment register must **not** carry |
| `v2.3.0` literals | `grep -rn 'v2\.3\.0' tests/*.py \| wc -l`; `grep -rn 'v2\.4\.0' tests/*.py \| wc -l` | **12** lines, 5 of which move; **0** references to the future document |
| Inspected base defects | `orchestration/views.py:249`; `achat/monitoring/redact.py:150` | `render(` called, never imported → `NameError`; `redact.safe` → `ModuleNotFoundError`. Both reproduced, both **registered only** (`D-57`) |
| Run state | `sqlite3 'file:.acp-orchestrator/state.sqlite3?mode=ro'` | run `762d8fdd1188` plan **attempt 4 passed** (19:09:52→19:24:46Z, "revision v4 … committed as `78edab3`"); attempt 1 **failed** (it produced v3 at `6585a3c`); `plan-review` attempt 5 **uncertain**; attempts 6 and 7 of later runs were `running` |

The tree is **green** at this tip: the re-pin that v5 recorded as red landed at `cfc596d`, so `I0b` starts from a clean suite instead of repairing a red one. What does **not** carry over is the verdict: it binds a blob, and the blob it was issued at was voided when the request's `OD-1` clause landed at `1aaa4e2`. `D-57`'s two defects redden no test at this blob.

---

## 2. What the operator's answers settle

Each row is settled and not re-litigable. `auto` rows were resolved by a rule before being posed (`agents/team_lead.md` rule 6), and the determining rule is named. `OD-9`, `OD-10` and `OD-11` were **answered at the previous attempt's close** and are folded here; the values the answers leave unnamed are proposed by their owner, recorded with their justification, and carried by this revision's approval rather than returned as a new question (`§10`).

| OD | Answer | Decision | Carrier | Increment | Accepting rows |
| --- | --- | --- | --- | --- | --- |
| `OD-1` | (a) amend the consignment clause | `D-44` | authority hunks A/B/C; note `i0b`; version document §6 | `I0b` | `AC-21`, `AC-29`, `AC-30` |
| `OD-4` | (a) open `v2.4.0` | `D-43`, `D-49` | register; `docs/releases/v2.4.0.md`; authority `Version` row at `I8` | `I8` | `AC-22` |
| `OD-6` | (a) sign four reservations | `D-45` | note `i8`; version document §6 §9 | `I2a`, `I8` | `AC-23`, `AC-28` |
| `OD-7` | (a) `AGENTS.md` ownership landing | `D-46` | `AGENTS.md`; note `i1a` | `I1a` | `AC-24` |
| `OD-8` | (b) operator-recorded corpus | `D-47` | `tests/fixtures/web/operator/**` + `PROVENANCE.md`; note `i3b` | `I3b` | `AC-25`, `AC-26` |
| `OD-9` | re-issue `SE-2` at `C1` and `SE-1` at `I8`, each with a new dated expiry | `D-60`, `D-80` | note `i0b` (`SE-2`), note `i8` (`SE-1`); the three carriers of each | `I0b`, `I8` | `AC-21`, `AC-22`, `AC-30` |
| `OD-10` | drop the cart: V1 ends at gate 2, request §2.5 recorded as superseded by `BLK-WEB-PAY` | `D-76` | intake deviation row `DEV-WEB-1`; guide; version document §6; note `i8` | `I0a`, `I8` | `AC-27`, `AC-29` |
| `OD-11` | state gate 1's intended behaviour (free-text answer) | `D-79` | `AW-R-43`/`AW-R-44`; both gate prompts; the guide | `I1`, `I6a` | `AC-32`, `AC-34` |
| `OD-2` | `auto` (rule 1 — architect's final recommendation) | `D-06` | plan `§6` | — | `AC-01` |
| `OD-3` | `auto` (rule 1, `ARCH-01`) | `D-06` | plan `§6` | — | `AC-09` |
| `OD-5` | `auto` (rule 2 — pinned packaging equality) | `D-13` | plan `§6` | — | `AC-12` |

**`OD-9` is one act in two landings** (`D-60`, `D-80`). `SE-2`'s earlier event (`spec/acpgen_and_monitor.spec:1083`) fires limb (b) on a write under `spec/` touching the authority's security clause set, and `C1` replaces exactly the clause the ITSO classified as security-governance; the ITSO owns that reading and rules that it fires, so `SE-2` is re-issued **in `C1` itself** to `2027-02-06T00:00:00Z`. `SE-1`'s earlier event (`:1096`) copies only the `Version` move, so `SE-1` is re-issued at **`I8`** to `2027-03-06T00:00:00Z`. Both are proposed by the ITSO under its own profile rule and both are bounded by the delegate ceiling the release already carries: neither adds a bound beyond the ceiling and neither is left to expire.

**The re-issue must not re-arm itself** (`IS-SEC-10`, `SS-19`). The landing that publishes the new cells is itself a write under `spec/` touching that clause set, so each re-issued row names its issuing landing **consumed**, scopes its earlier event to the authority **file** — never the directory, since `I1` lands another security-bearing file under `spec/` — and re-arms only on the next landing that touches that file's security clause set. `SE-1`, re-issued in the landing that moves the `Version` row, would otherwise be born expired (`DOC-21`).

**`OD-11`'s answer is a behaviour, not a choice** (`D-79`). The operator declined both enumerated readings and asked for the intended behaviour; `§7.6` states it, `AW-R-43`/`AW-R-44` pin it, and `§10` records that no further operator word is needed on it.

---

## 3. Scope

**In V1.** Intention to structured criteria with an explicit CLI option overriding a contradicting model criterion (`D-30`); a provider-chosen source list over a closed allowlist; **parallel** fixture fetch with per-source isolation and no store access from a worker; normalization, canonical deduplication, top-N retention, `--vendeur`, `--sources`; technical-sheet extraction into the offer's declared key set; integer note with justification; comparative ranking and a justified recommendation; confirm-or-substitute at gate 1 (`D-79`) and one terminal payment gate reading the literal `pay` and executing nothing (`D-78`); a deterministic standalone HTML report for **every** terminal state; the `ACHAT_LLM_PROVIDER` switch over a recorded transport; a purchase persisted as one monitoring run of nine steps with a redaction-fixpoint envelope; the design artefacts the profile requires, on committed carriers; the authority amendment, the ownership landing and the operator corpus.

**Out of V1, each a written reservation (`D-45`).** Live egress, `robots.txt`, per-domain throttling and an identifiable User-Agent (`BLK-WEB-EGRESS`, High, `itso`, 2027-03-06T00:00:00Z); real Mistral calls (`BLK-WEB-LLM`, Medium, `itso`, 2027-01-20T00:00:00Z); any live payment rail (`BLK-WEB-PAY`, High, `itso`, 2027-01-05T00:00:00Z); browser rendering (`BLK-WEB-RENDER-ACHAT`, Low, `tester`, 2027-02-04T00:00:00Z). GUI, MCP and multiuser surfaces: Won't (request §3). `ruff`/`mypy`: `D-13`, `OD-5`.

**Superseded, never deleted** (`D-76`, `TL-23`). Request §2.5 (cart preparation and order placement), §4's *Couche action* line, §5.5 (action generation) and §7.8's cart step become one named deviation, `DEV-WEB-1`, with no expiry and one reopen condition — any landing that introduces a cart, a checkout, an order or a payment surface. V1 ends at gate 2. The authoritative sentence, restated byte-identically in the guide, the version document, note `i8` and the intake row, is: *“Request §2.5, §4's action layer, §5.5 and §7.8 are superseded by `DEV-WEB-1`, the rail staying reserved by `BLK-WEB-PAY` (`itso`, High, `2027-01-05T00:00:00Z`): V1 ends at gate 2, gate 2 records a payment authorisation and executes nothing.”* The request file stays byte-unchanged (`D-10`).

**`statut`, four declared words and three assignable ones** (`D-77`). The request's vocabulary (`recommande | confirme | commande | echec`) stays declared and cited; only `{recommande, confirme, echec}` are assigned by any path, `commande` is rendered nowhere, and `confirme` means an authorisation recorded with nothing executed.

---

## 4. Increments

Fourteen increments, unchanged in number by this revision: the delta re-scopes three of them and moves no boundary. Each is a vertical slice or an explicitly labelled **gate**, runnable and verifiable alone. `Cut from` is `1aaa4e2…` for every branch; `Measured at` is the landing that makes the expected value observable — no expected value is typed ahead of its landing (`D-50`, `D-71`).

| # | Increment | Kind | Owner | Depends on | Rows it must close | Preview / how to try it | Expected result |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `I0a` | Intake artefact, register seed | gate | `documentalist` | — | `AC-33` | `docs/plans/achat-web-cli-intake.md` | every question with its numbered options and the operator's answer; `REG-01…REG-14` seeded; the analyst's closure or its open-question list |
| `I0b` | **The one authority write**: `C1` + re-pin `C2` (`§7.1`, `§7.2`), **six files, two writers**, starting from a green tree | gate | `spec_specialist` (`C1`, `C2`), `documentalist` (the two restating carriers, note `i0b`, `CHANGELOG`), `itso` (redaction review) | `I0a` | `AC-21`, `AC-22`, `AC-29`, `AC-30` | `… -m unittest test_spec_truthup test_spec_blob_pin test_release_docs` | `test_spec_truthup` OK; `test_spec_blob_pin` summary line exactly `OK`; `test_release_docs` green on the three-way `SE-2` cell equality; `SE-2` re-issued to `2027-02-06T00:00:00Z` and recorded |
| `I1a` | `AGENTS.md` component-spec ownership (`§7.4`) | gate | `developer` (content), `documentalist` (prose), `itso` (security), `spec_specialist` (verdict) | `I0b` | `AC-24` | read the new bullet; run the ownership predicate | predicate reports 0 unnamed component specs; deleting the Part C owner row reddens it |
| `I1` | `spec/achat-web.spec`, its rule set and its doctrine test | gate | `spec_specialist` (+ `itso` redaction review) | `I1a` | none by design — `§8.2` and `test_achat_web_spec` are its evidence | `… -m unittest test_achat_web_spec` | every identifier of `§8.2` carries a keyword and a check; `Component version` row, **no** `Version` row; gate and ITSO verdict re-issued at the new blob |
| `I2a` | Frozen contract: key set, types, `SCHEMA_VERSION`, run kind, **`STEP_NAMES`**, **`DECLARED_MODULES`** (fifteen), **`EXIT_DECLINED`**, CLI entry, two `pyproject.toml` hunks | gate | `developer` | `I1` | `AC-12`, `AC-15` | `python -m achat_web --help` from the repository root | `OFFER_FIELDS`, `JSON_KEYS` (eleven), `STEP_NAMES` (nine), `DECLARED_MODULES` (fifteen, no `actions`), `SCHEMA_VERSION`, one `EXIT_*` reading `3`, the exit table it emits; `AC-12`'s containment half green |
| `I2b` | Offline dry-run skeleton over the whole §6 option surface, **and the payment-guard refusal proof** | slice | `developer` | `I2a` | `AC-01`, `AC-07` | `python -m achat_web "aspirateur robot silencieux pour 100m2" --budget 350 --dry-run --format json` | one JSON document, criteria plus a deterministic mock offer set, rc 0, one run record, six console columns at 80/120/200 |
| `I3` | Synthetic sources, **parallel** fetch, normalization, canonical dedup, top-N, `--vendeur`, `--sources`, visible degradation | slice | `developer` | `I2b` | `AC-08`, `AC-12` (network set), `AC-13`, `AC-16`, `AC-17`, `AC-19`, `AC-20`, `AC-31` | `--sources 3` over `tests/fixtures/web/synthetic/` with one failing source and one duplicate pair | deduplicated ranked set, exactly one `WARNING:` naming the failed source, rc 0, byte-identical to the sequential reference, ≥ 2 fetches overlapping |
| `I3b` | Operator's recorded corpus and its redaction review (`§7.5`) — **parallel gate, off the critical path, closes before `I8`** | gate | operator (records and commits), `itso` (review), `developer` (`PROVENANCE.md` check) | `I3` green | `AC-25`, `AC-26` | `find tests/fixtures/web/operator -type f`; the manifest test | ≥ 1 page, one `PROVENANCE.md` row per file, scrub scan 0 hits against a planted 8/8 control; until it lands both rows read `Not Tested` |
| `I4` | Technical sheets, integer note, justification, ranking, console renderer, **design artefacts first** (`§7.6`) | slice | `developer`; artefacts by `product_designer` | `I3` | `AC-04`, `AC-18` | same command, `--format table` | every retained offer carries `N/5` plus five ASCII cells and a wrapped justification; ranked; justified recommendation; the design pages committed before the code |
| `I5` | Static report for every terminal state, and its design record | slice | `developer`; artefacts by `product_designer` | `I4` | `AC-03`, `AC-14`, `AC-27`, `AC-32` | `--rapport build/previews/<ts>.html`, open via `file://`; then a `no_match` run | one self-contained HTML file, inline CSS, zero external reference, `★`/`☆` per offer row, `N out of 5`, byte-identical re-render at one injected date, one page per failure mode |
| `I6a` | Gate 1: accept rank 1, substitute another retained offer by rank, or abort (`§7.6`) | slice | `developer` + `product_designer` (prompt) + `itso` review | `I4` | `AC-32`, `AC-34` | interactive run, default `N`, then rank 2; then two invalid answers | gate 1 defaults to `N`; rank 1 keeps `Recommended` and the selected row carries its own marker; the substitution is what gate 2 and the report carry; one retry then rc 3; a pipe without `--yes` refuses without reading; no `--pay` flag exists |
| `I6b` | Gate 2 and the **absence** proof of the payment guard | slice | `developer` + `itso` review | `I6a` | `AC-05`, `AC-09`, `AC-10` | same run declining with `y`, `yes`, `PAY`, empty, EOF, then accepting `pay` | only the literal `pay` on a TTY passes; the accepted path records `confirme` and constructs zero transports; decline = rc 3 with the report rendered; `confirmation_paiement` false on every path; zero sentinel and zero payment datum in every artefact |
| `I7` | Provider switch proof, run persistence, register consolidation, **fifteen-module file-set equality** | slice | `developer` + `documentalist` | `I6b` | `AC-02`, `AC-06`, `AC-11`, `AC-12` (file-set equality) | `ACHAT_LLM_PROVIDER=mistral` with an injected transport; `achat show RUN STEP` | a second provider class with the same contract; one run of kind `achat-web`, nine steps, a fixpoint envelope of twenty names; live calls fail closed with rc 1; declared set `==` files on disk `==` import closure, fifteen |
| `I8` | **W2**: `Version` row move, four reservations signed, `SE-1` re-decision, release document, fourteen notes consolidated | gate | `spec_specialist` (`W2` + re-pin), `documentalist` (release document, notes), `itso` (verdict at the new blob) | `I7`, `I3b`, `OD-9` | `AC-22`, `AC-23`, `AC-28` | `delivery.spec_release('.')`; read `docs/releases/v2.4.0.md` | `v2.4.0`, one `Version` row under `spec/`, the pinned literals moved, `SE-1` re-issued or expired, pin green, verdict re-issued, the `v2.4.0` predicate committed |

**Order:** `I0a → I0b → I1a → I1 → I2a → I2b → I3 → I4 → {I5, I6a} → I6b → I7 → I8`, with `I3b` parallel from `I3` and closing before `I8`. `I5`/`I6a` is the only parallel pair of slices. Four increments (`I0a`, `I0b`, `I1a`, `I2a`) are gates, not demoable slices: their evidence is a green module and a measured predicate, and no user outcome is claimed before `I2b`. `I1` carries no `AC` row **by design** and says so in its own cell (`§8.2` is its evidence).

**What this order buys.** The first runnable end-to-end slice is `I2b`, and the payment-guard refusal proof moves there from `I6b`, because the refusal half needs neither the renderer nor the ranking (`T-13`, `T-17`). `I3b` cannot delay any increment: `D-47` forbids operator bytes as an acceptance input, so `I4` depends on `I3` alone. With the action surface gone the order is unchanged: gate 2 stops the purchase trajectory, and `I6b` proves an absence rather than a refusal of an adapter that no longer exists.

---

## 5. Ownership

One branch per increment, cut from `1aaa4e2…`, one worktree each. No file has two writers; the operator is a writer for the corpus and for nothing else.

| Writer | Owns |
| --- | --- |
| `spec_specialist` | `spec/**`; `tests/test_spec_blob_pin.py` (the **sole** writer of the pin constants); `tests/test_spec_truthup.py` constants; `tests/test_spec_authority.py` (`:129`); `tests/test_achat_web_spec.py` |
| `developer` | `achat_web/{__init__,__main__,errors,config,models,cli,fetch,sources,normalize,extract,providers,rank,console,report,pipeline}.py` — **fifteen**, with no `actions.py` under any name (`D-78`); `pyproject.toml` (**two** hunks, one commit); `tests/test_web_*.py`; `tests/fixtures/web/{synthetic,golden}/**` and `tests/fixtures/web/README.md`; `tests/fixtures/web/golden/regen.py`; `tests/test_suite_size.py`; `tests/test_achat_static_scans.py`; `tests/support/staticscan.py`; `tests/test_runner_parity.py`; `.gitattributes`; **`AGENTS.md`** (`I1a` content) |
| operator | `tests/fixtures/web/operator/**` and its `PROVENANCE.md` — recorded, committed and edited by the operator alone |
| `product_designer` | `docs/design/achat-web-{report,gates}.md`, `docs/design/demo-achat/**` (+ its own `expected/` set), `docs/design/review-achat-web.md`, the purchase rows of `docs/design/{component-inventory,interaction-guidelines,wcag-2-2-aa-checklist}.md`, and **`tests/test_design_checklist.py`, `tests/test_design_asbuilt.py`** with the equalities grown in the same commit |
| `documentalist` | `docs/plans/achat-web-cli-intake.md`, the fourteen `docs/tasks/achat-web-cli-*.md` it writes (`i0a`, `i3b`, `i8`), `docs/achat-web-cli.md`, `docs/achat-monitoring.md`, `docs/monitoring.md`, `docs/design/README.md`, `docs/README.md`, `README.md`, `CHANGELOG.md`, `docs/releases/*`, `tests/test_release_docs.py`, `tests/test_orchestration_phase_migration.py` (`:305`), `tests/test_acpgen_packaging.py` (`:42`), `tests/test_orchestration_delivery.py` (`:34`) |
| `tester`, `itso`, `dba_dwh_specialist`, `analyst`, `architect`, `team_lead` | review only; no writes |

**One landing, two writers** (`D-80`). `C1` is a single commit whose files are disjoint: `spec_specialist` writes the authority text and the pin triple, `documentalist` writes the two restating `SE-2` cells, note `i0b` and the `CHANGELOG` bullet. No file has two writers, and the landing is never split, because `tests/test_release_docs.py` compares the three carriers cell by cell and an authority-only commit leaves a red intermediate tree.

Non-negotiable in a diff: `achat/` is byte-unchanged; no module under `achat/` may name or import `achat_web`; `achat_web`'s import set is exactly `{achat.monitoring.record, achat.monitoring.state, achat.monitoring.redact, achat.errors, achat.presentation}` and nothing from `orchestration`; `achat/presentation.wrap` and `redact.safe` are never called; `achat/cli.py` has no owner row, so the eleven-verb equality is never edited; `AGENTS.md` has exactly one writer (`developer`) and one prose reviewer (`documentalist`).

---

## 6. Decisions

### 6.1 Carried from revisions v2–v4

The stable identifiers are unchanged, so `§8`, `§9` and the task notes can cite them. `D-01` `I0b` first · `D-02` one run of kind `achat-web`, nine steps, existing `record.Store`, code-only envelope · `D-03` integer note 0–5 · `D-04` integer cents, one currency per run · `D-05` total order `(-score_milli, prix_cents, offre_id)`, content-derived id · `D-06` entry point `achat-web` plus `python -m achat_web` (architect's final) · `D-07` no live payment adapter; gate 2 reads the literal `pay` · `D-08` report default `./rapport-<timestamp>.html`, explicit header date, filename never rendered · `D-09` four-word step status **on the purchase path**, asserted over the written rows (amended) · `D-10` English live text, French request non-normative · `D-11` redaction from `achat.monitoring.redact` alone (amended: `redact`/`redact_text` on the object graph, never `redact.safe`) · `D-12` a `spec/` write lands with its re-pin pair · `D-13` no `ruff`/`mypy` in V1 · `D-14` console `N/5` plus ASCII cells, stars only in the report, one function for both · `D-15` `--yes` satisfies gate 1 only · `D-16` a failing source never aborts the run; all-failing is `echec/sources_down`; no match is `echec/no_match`; an unparseable price is rejected and counted; every terminal state renders · `D-17` closed exit table `{0,1,2,3,130}` (amended: `4` withdrawn) · `D-18` exactly two `pyproject.toml` hunks · `D-20` nullable `delai_jours`/`avis` (**amended by `D-81`**: the delivery mode is a run-document scalar with a closed vocabulary, never an action field, because no action surface exists) · `D-21` one source-plan request per run from a closed allowlist · `D-22` one `Derived from:`, no sixth `surface:` marker · `D-23` HTML-escape every scalar, `http`/`https` allowlist on `href` · `D-24` provider env-selected, recorded transport only · `D-25` phase `dev` and its source recorded · `D-26` provider failure degrades like a source · `D-28` the re-pin is its own commit · `D-30` an explicit CLI option wins over a contradicting model criterion · `D-31` parallel fetch, `D-05` order restored after completion (amended by `D-62`) · `D-33` gate 1 is **confirm-or-substitute, never a criteria edit** (amended by `D-79`; `OD-11` answered) · `D-34` every terminal state renders, suppressed only by `--no-rapport` · `D-35` `redact_text`, never `redact.safe` · `D-36` new normative rules land in `spec/achat-web.spec` · `D-37` the decisions-and-bypassed-findings register · `D-38` `docs/releases/v2.3.0.md` gets a correction of fact, never a capability · `D-39` the intake artefact is the first artefact · `D-41` `achat_web` owns its console renderer and its width check · `D-42` every design artefact names one committed carrier and one writer, committed before the code it specifies.

Amended by revision v5: `D-09`, `D-11`, `D-17`, `D-19`/`D-27` (the base rule, `D-48`), `D-31`, `D-33`, `D-40` (the closed set, `D-50`), `D-44`, `D-45`, `D-49`, `D-50`, `D-54`, `D-55`, `D-58`.

Amended by revision v6 (`§6.3`): `D-20`, `D-33`, `D-54`, `D-60`, `D-61`, `D-64`, `D-65` — and created: `D-76` to `D-84`.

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
| `D-54` | The console and the report share one score function and one closed vocabulary: `statut` declares the request's four words and assigns **three** (`D-77`); `motif_echec` a declared closed set stated only with `echec`; **six columns at 80/120/200 with no cell dropped** (widths `2/28/10/14/8/5` → 77, `2/52/10/27/8/5` → 114, `2/104/10/59/8/5` → 196); `N/5` in the console, `★`/`☆` inside `aria-hidden` beside a visible `N out of 5` in the report; one confirmation token (`pay`); both gate prompts committed verbatim. | `product_designer` |
| `D-55` | The justification **wraps**, it is not truncated: label prefix 8 characters, wrap width `width - 8`, continuation lines indented by exactly the prefix length, copying the shape of `acpgen/selection.py:321-324`. It MUST NOT call `achat.presentation.wrap` — which **exists** at `achat/presentation.py:32` and is defective at `:39`, where both ternary branches are `indent` — and MUST NOT copy `acpgen/diff.py:263-272`, which truncates its cells. | `product_designer`, `developer` |
| `D-56` | Claim discipline: the guide and the version document may claim the fixture-only half of request §11 and MUST NOT claim egress conformance, a live Mistral call, a browser-rendered result or a payment capability; each reserved topic is cited by its identifier **within the same sentence**. The permitted and forbidden sentences are fixed in `§7.7`. | `analyst`, `itso`, `documentalist` |
| `D-57` | Two base defects are **registered, not repaired**: `orchestration/views.py:249` and `achat/monitoring/redact.py:150` — a relative-level defect, not a missing module. Their owners are named; neither is in this work's diff. | `developer`, `architect`, `itso` |
| `D-58` | **Fourteen task notes**, one per increment, one writer each — the increment's artefact owner — and a reviewer who is never that writer. The `documentalist` writes `i0a`, `i3b`, `i8` and reviews the other eleven; its own three are reviewed by the `tester` (verification table reproduced at the landing SHA) with Project-Lead approval and a field counter-signature (`spec_specialist` for the blob pin, `itso` for security and reservation rows). The register is seeded once in `i0a` and restated byte-identically by every later note. | `documentalist`, `team_lead` |
| `D-59` | Hunk C is **one numbered heading**, `### 11.4 Component specification of the purchase component`, placed after hunk B and before `## 12. Tests`, followed by one keyword-free sentence naming `spec/achat-web.spec`. A prose sentence has no locator (`resolve()` is exact heading equality) and `DECLARED_HEADINGS` stays **9** because `found_headings` claims only declared prefixes — measured: `missing 0 / stray 0 / duplicated 0`. | `product_designer` (form), `spec_specialist` (verdict) |
| `D-60` | `SE-2`'s limb (b) fires at `C1` (ITSO ruling, rule 2), so `SE-2` is **re-issued inside `C1`** to `2027-02-06T00:00:00Z`; `SE-1` is **re-issued at `I8`** to `2027-03-06T00:00:00Z`. Both name their issuing landing consumed and scope the earlier event to the authority file (`D-80`, `IS-SEC-10`). Every note that lands under `spec/` records the limb-by-limb status with its command and names the reading applied. | `itso`, `documentalist`, `spec_specialist` |
| `D-61` | The envelope is one literal **twenty-name** equality (`DBA-27`), written from a **code-only mapping**, redacted on the object graph, `sort_keys=True`, and is a **redaction fixpoint**: `redact_text(serialized) == serialized`, `json.loads` succeeds before and after the read-side pass. It carries `schema_version`, `statut`, `motif_echec`, `dry_run`, `phase`, `offre_id`, `offre_confirmee_id`, `rang_confirme`, `url_sha256`, `rapport_sha256`, `devise`, `prix_cents`, `note`, both confirmation booleans, and the five pipeline counters `price_ok`, `price_rejected`, `note_ok`, `note_rejected`, `sources_failed`. No URL, title, vendor name, justification **or delivery mode** (`DBA-26`). URLs are traced in the transcript and the report. | `dba_dwh_specialist`, `itso` |
| `D-62` | No fetch worker touches `record.Store` (thread-bound, measured `ProgrammingError`); every store write happens on the owning thread, which the row asserts. `AC-31`'s overlap oracle is a `threading.Barrier` plus an in-flight ledger in the transport seam, never a sleep or an elapsed-time assertion. | `architect`, `dba_dwh_specialist`, `tester` |
| `D-63` | `achat_web`'s import set is exactly `{achat.monitoring.record, achat.monitoring.state, achat.monitoring.redact, achat.errors, achat.presentation}`, `achat.errors` being a zero-import leaf; `presentation.wrap` and `redact.safe` are named prohibitions. The reverse equality stays: no module under `achat/` may name `achat_web`. | `architect` (final), `developer`, `itso` |
| `D-64` | `OFFER_FIELDS` is request §10's offer keys after the `D-03`/`D-04`/`D-05` renames **plus** `offre_id`, `delai_jours`, `avis` — **thirteen**, and the delivery mode belongs to neither the offer nor the envelope: it is the run-document scalar of `D-81`. `STEP_NAMES` is defined at `I2a` as a literal nine-tuple (`criteria`, `plan`, `fetch`, `normalize`, `extract`, `rank`, `confirm`, `pay`, `report`), each passing `SAFE_COMPONENT`. | `architect`, `developer` |
| `D-65` | `I2a` stays one gate; **`AC-12` splits across landings**: containment and an empty network-import set at `I2a`, the network-import equality at `I3`, the file-set equality at `I7` — the landing that creates the last of the **fifteen** modules, named by `AR-21` rather than assumed. | `tester`, `architect` |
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

### 6.3 Created or amended by revision v6

The nine decisions below carry the delta. Each names its owning seat and the rows that accept it.

| ID | Decision | Owner |
| --- | --- | --- |
| `D-76` | `OD-10` lands as a **named deviation, never a deletion**: `DEV-WEB-1`, no expiry, one reopen condition, authority `OD-10`, one sentence naming `BLK-WEB-PAY` in the same sentence, restated byte-identically in the guide, the version document, note `i8` and the intake row; the request file is byte-unchanged; no fifth register row and no `REG-nn` row. | `analyst`, `documentalist`, `itso` |
| `D-77` | `statut` declares the request's four words and assigns **three**; `commande` is reached by no path and rendered nowhere; the writer refuses an out-of-domain value **before** the `UPDATE`; `confirme` is set only by an accepted `pay` and means an authorisation recorded with nothing executed; **a refusal at either gate keeps `recommande`**. | `analyst`, `dba_dwh_specialist` |
| `D-78` | The action surface is **absent, not dormant**: `achat_web/actions.py` is not declared, the set is fifteen in one literal, no standby import and no seam no path calls exists, and the guard is proven by zero transport constructions on every path including an accepted `pay`. | `architect`, `developer` |
| `D-79` | Gate 1 is `AW-R-43`/`AW-R-44` verbatim: confirm, substitute by rank, or abort; **one** retry (`AW-R-46`); rank 1 keeps `Recommended` and the selected row carries the marker of `PD-21`; **rc 3 for every gate refusal including a missing terminal** — a gate refusal is not a usage error, so `rc 2` never escapes a gate. | `analyst`, `product_designer` |
| `D-80` | `SE-2` is re-issued at `C1` to `2027-02-06T00:00:00Z` and `SE-1` at `I8` to `2027-03-06T00:00:00Z`; each names its issuing landing consumed, scopes the earlier event to the authority **file**, adds no field and no keyword-bearing item, is restated cell-identical in all three carriers in the same landing, and `SE-1`'s cell is re-keyed in the write that moves the `Version` row so it is not born expired. | `spec_specialist`, `itso`, `documentalist` |
| `D-81` | The delivery mode is a **run-document scalar** with the closed vocabulary `standard` / `express` / `pickup` / `unspecified`, `null` before acceptance; it is in the JSON key set (`JSON_KEYS`, eleven) and absent from `OFFER_FIELDS` and from the redaction envelope; the confirmed-offer identity is `offre_confirmee_id` plus `rang_confirme`, derived, present in both sets. | `analyst`, `product_designer`, `dba_dwh_specialist`, `developer` |
| `D-82` | Exit `3` has exactly one declaration site, `EXIT_DECLINED` in `achat_web/errors.py`; both gates translate into it; `achat/errors.py` is byte-unchanged; `AR-08` is amended to "no re-declaration of the four base codes". | `architect`, `developer`, `tester` |
| `D-83` | The acceptance set stays closed at **thirty-four rows** with no `AC-35`; **ten rows are amended** — `AC-05`, `AC-09`, `AC-11`, `AC-21`, `AC-22`, `AC-24`, `AC-27`, `AC-29`, `AC-32`, `AC-34` — `AC-23` is confirmed unchanged, and `AC-27`/`AC-32` move landing because their carriers do not exist at `I5`. | `tester` |
| `D-84` | The report page set is **derived** from the render entry point — two statuses plus three failure motifs, five pages, the failure motif present exactly when the status is `echec` — and no count of pages, modules, envelope keys or rows is typed ahead of its landing. | `product_designer`, `tester` |

Three v6 rulings on its own wave-1 output, recorded because a later pass must not re-open them: the developer's reading that a **declined gate 2** leaves `confirme` is **rejected** (`D-77`: a refusal keeps `recommande`); the product designer's `rc 2` for a non-TTY gate 2 is **rejected** (`D-79`: rc 3); and `TL-30`'s "amend four rows" is **superseded** by `D-83`.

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
`grep -c '^\*\*DEV environment' spec/acpgen_and_monitor.spec` → 0.
```

The last line is the **retirement count**, and it is **line-anchored on its subject** (`SS-15`, `DV-28`): v5 spelled the phrase inside the check line itself, so the count could never reach `0`. The anchored pattern cannot match the line that states it; the write deletes both occurrences (lines 10 and 20), no replacement text reintroduces the item, and the pre-write value — `1` for the anchored pattern at `1aaa4e2`, `2` for the unanchored phrase — is the positive control of `AC-21` (`D-70`).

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

**The `SE-2` re-issue, in the same landing** (`D-80`, `IS-SEC-10`…`IS-SEC-12`, `SS-17`). The `SE-2` block (authority lines 1075-1084) is substituted **value for value**, with no new item, keyword or `*Check:*`:

| Field | Content after the re-issue |
| --- | --- |
| Subject | verbatim |
| Residual scope (8 items) | verbatim, **eight** items; the supersession is not a ninth |
| Owner | verbatim; the operator's act is quoted in note `i0b`, never inside the `v2.3.0` body |
| Expiry (UTC) | `2027-02-06T00:00:00Z` — re-issued at this landing; strictly later than every non-ceiling bound of the release (`2027-01-05`, `2027-01-20`, `2027-02-04`) and strictly earlier than the delegated ceiling (`2027-03-06`), so the re-issue adds a bound instead of inheriting one (`IS-SEC-11`) |
| Expiry, earlier event | limb (a) byte-identical; limb (b) re-keyed: *the first write under the authority **file** `spec/acpgen_and_monitor.spec`, after this landing, touching `R-A-12`, `R-A-13` or `R-A-14`, or that file's security clause set — the landing that carries this re-issue is consumed and does not count*; limb (c) verbatim |
| Reopen trigger | verbatim; "either expiry above" now resolves to the new pair |

Two constraints on this text. It MUST NOT name a plan token or its own commit (`SS-17`), because a commit cannot carry its own SHA and a plan identifier has no standing in the authority: the "consumed" property is self-describing, and the SHA lives in note `i0b`. And it MUST be restated **cell-identically** in `docs/releases/v2.3.0.md` and `docs/tasks/acpgen-v2.3.0-closure.md`, whose `SE-2` tables `tests/test_release_docs.py` compares cell by cell (`SS-16`, `DV-29`); the ceiling occurrences fall from 2 to 1 in the authority and from 5 to 4 in each document, so that test's `≥ 2` assertion survives. `docs/releases/v2.3.0.md` is CRLF and stays CRLF; the authority is LF.

**Companions in `C1` — six files, two writers:** the authority text above; `tests/test_spec_truthup.py:464` `range(1, 15)` → `range(1, 16)` plus one assertion pair (`**R-A-15 (`, `### 11.3`) with a planted control; the two restating `SE-2` cells; one `### Changed` bullet at the top of the first `### Changed` block, anchored at its **landing** (`DOC-26`); note `achat-web-cli-i0b`. No file has two writers (`§5`).

**`C2`** rewrites `tests/test_spec_blob_pin.py:82-84` only: `PINNED_COMMIT` = `C1`'s full SHA, `AUTHORITY_SHA256`/`AUTHORITY_LINE_COUNT` measured on `git show C1:spec/acpgen_and_monitor.spec`, `MONITORING_*` unchanged at `8140ed22…`/127, with the provenance comment naming this section and preserving the file's CRLF worktree bytes. The proof is the runner's summary line, **exactly `OK`**: an unreachable `PINNED_COMMIT` reaches `skipTest` and prints `OK (skipped=1)`, and the suite's skip gate reads markers only, so it cannot see that skip.

### 7.2 What `W1` must not contain

No `Version` literal, no `v2.4.0`, no `BLK-WEB-*` or `DEV-WEB-*` identifier, no `OD-` reference, no plan token or commit SHA, no component version, and no sentence saying a finding "does not block the delivery". The **one** bound the landing supplies is the `SE-2` expiry of `§7.1`: any other bound, and any bound on `SE-1` before `I8`, is still forbidden. A re-issue that needed a second item, a keyword or a new field would be a revision, which this write's budget does not allow (`D-44`, `TL-28`).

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

`docs/design/achat-web-report.md` (the **five** derived pages of `PD-16` and their status-band cells, not a typed count — `D-84`), `docs/design/achat-web-gates.md` (both prompts verbatim, the rank-cell legend, the two epilogues, the `pay` token, the refusal set equality), `docs/design/demo-achat/**` with its **own** asserted `expected/` set, the purchase rows of `component-inventory.md`, `interaction-guidelines.md` and `wcag-2-2-aa-checklist.md` (each rendered row exactly `blocked (BLK-WEB-RENDER-ACHAT)`, no conformance word, no reuse of a pinned `sc` key), `docs/design/review-achat-web.md` with its own required fields, and the index rows of `docs/design/README.md`. Each carries one committed path, one writer, and the growth of the closed equalities in the same commit.

### 7.6.1 Gate 1, verbatim — the intended behaviour of request §7.7

The operator answered `OD-11` with a free-text request to **describe the intended behaviour** rather than choose between the two readings that were posed. This is that description, and it is what `AW-R-43`/`AW-R-44` pin.

```text
Gate 1 of 2: accept #1, select another rank, or abort. Nothing is bought.
#1  4/5  Aspirateur VertEx X40  VertEx SARL  299.99 EUR  delivery: standard
y, yes or 1 = accept #1; 2-{N} = select that rank; n, empty or EOF = abort.
Anything else is asked once more; a second invalid answer aborts (rc 3).
> 
```

* **Confirm** — `y`, `Y` or `yes`, or `1`, accepts rank 1. `--yes` is argv and equals `y`; it satisfies gate 1 **only** (`D-15`). The request's `confirmation_utilisateur` becomes `true`.
* **Substitute** — an integer in the retained ranked set selects that offer. Rank 1 **keeps** its visible `Recommended` label and its own score, note and justification; the selected offer carries a **second, distinct** marker and inherits the confirmed role only: the gate-2 subject, the report highlight, `offre_confirmee_id` and `rang_confirme`. It never inherits rank 1's note, score or label.
* **Abort** — `n`, an empty line, EOF, or a token still invalid after the single retry: rc `3`, `statut` stays `recommande`, the report is still rendered.
* **This is not modification.** Criteria, budget, plan and fetch are not re-run, no offer field is editable, no quantity exists, no second offer can be added, and free text cannot override the ranking (`TL-27`). A user who wants a different product concept runs the command again. `{N}` is rendered from the retained count, never typed (`PD-18`).

### 7.6.2 Gate 2, verbatim — the terminal surface

```text
Gate 2 of 2: payment. Nothing is executed; no delivery is ordered.
#1 Aspirateur VertEx X40  VertEx SARL  299.99 EUR  delivery: standard
Type pay to confirm; anything else declines (rc 3, the report is kept).
> 
```

The literal is case-sensitive: `PAY` declines. `--yes` MUST NOT satisfy gate 2. Acceptance records `statut: confirme` and `confirmation_paiement: false` — an authorisation recorded with **nothing executed** (`D-77`, `D-78`) — and both the prompt and the report say so, because a user who reads "payment" and gets no order must not infer one. A refusal at either gate keeps `recommande`, never `commande`, never `echec`.

### 7.6.3 The rank cell and its legend

One legend line above the header in **both** channels: `* recommended   > selected at gate 1`. The marker rides column 1, the width-2 rank cell of the pinned six-column table (`D-54`): `*1` rank 1 and recommended, `>2` selected at gate 1, ` 3` neither, ` -` unanalysed and not selectable. The JSON document carries the facts (`rang_confirme`, `offre_confirmee_id`), never the glyphs (`PD-21`).

### 7.7 Claim discipline

**Permitted, verbatim, and only this:** *“V1 satisfies the fixture-only path of request §11 (`BLK-WEB-EGRESS`, `itso`, 2027-03-06T00:00:00Z; `BLK-WEB-PAY`, `itso`, 2027-01-05T00:00:00Z): no egress, no bank credential, secrets only from the environment. Request §2.5's cart-and-order step — with §4's action layer, §5.5 and §7.8 — is superseded, never deleted, by `DEV-WEB-1`, and V1 ends at gate 2, the rail staying reserved by `BLK-WEB-PAY` (`itso`, 2027-01-05T00:00:00Z). `robots.txt`, per-domain throttling and an identifiable User-Agent are not implemented (`BLK-WEB-EGRESS`). At gate 1 the user accepts the recommendation or substitutes another retained offer by its rank and nothing beyond it; `statut` is reachable as `recommande`, `confirme` and `echec`; `commande` is declared, reached by no path and rendered nowhere; and `confirme` records an authorisation with nothing executed. The report is one standalone HTML file verified by byte identity and text assertions; no browser rendered it (`BLK-WEB-RENDER-ACHAT`, `tester`, 2027-02-04T00:00:00Z). `ACHAT_LLM_PROVIDER=mistral` selects a class over a recorded transport and a live path fails closed with rc 1 (`BLK-WEB-LLM`, `itso`, 2027-01-20T00:00:00Z).”*

**Forbidden:** any sentence stating that V1 satisfies §11 as a whole; any sentence stating that V1 prepares a cart, adds to a cart, passes an order, places an order or completes a purchase; that `commande` is reachable, rendered or intended; that `confirme` records an execution, a payment or an order; that “modifie” permits a product, vendor or budget outside the retained ranked set; that `DEV-WEB-1` expires, is closed by deleting §2.5, or may be cited without `BLK-WEB-PAY` in the same sentence; that `robots.txt` is respected, that deliveries are throttled or that an identifiable User-Agent is sent; that Mistral is called live or that a real provider was reached; that the report renders correctly in a named browser or meets a WCAG criterion (`BLK-WEB-RENDER-ACHAT`); **that a payment rail, a payment order or a bank credential exists, was used or was stored — gate 2 reads the literal `pay` on a TTY and stops before any state write (`BLK-WEB-PAY`)**; that operator-recorded fixtures are evidence of egress conformance.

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
| `AC-05` | req §14.5, §11 | `… -p "test_web_gates.py" -k NoTransport -k PaymentGuard -v` | the module universe is asserted non-empty first; the action surface is **absent** (`achat_web` declares fifteen modules and no `actions`); the transport-construction scan over the closure reachable from the CLI entry reads 0 (`Adapter(`, `socket.`, `urlopen(`, `httpx.`); gate 2 fed `y`, `yes`, `PAY`, empty, EOF → rc 3 with the report rendered; an accepted `pay` records `confirme` and constructs zero transports; `confirmation_paiement` is `false` on **every** path, the accepted one included; `--dry-run` and `--yes` alone reach gate 2 zero times | a planted `socket.socket()` inside the gate-2 closure reddens; a `true` boolean on the accepted path reddens; planting `finish_attempt` before `pay` reddens the pre-answer snapshot assertion | `I6b` |
| `AC-06` | req §14.6, §9 | `… -p "test_web_providers.py" -k EnvSwitch -v` | provider class changes, criteria and offers identical, report bytes and stdout identical, declared file-set snapshot equal (run id and log line excluded, `D-69`) | divergent-output provider; a state-root-wide snapshot reddens | `I7` |
| `AC-07` | req §6, §10 | `… -p "test_web_console.py" -k Formats -v` | `--format json` key equality against `JSON_KEYS` both ways; `--format table` at 80/120/200 renders six columns in order, lines of 77/114/196, no cell dropped, a 200-character justification wrapped with the first line's lead strictly smaller than each continuation's | `achat.presentation.wrap`'s output reddens (every line indented 2 — measured); one dropped column reddens | `I2b` |
| `AC-08` | req §4, §7.4 | `… -p "test_web_fetch.py" -k Degradation -v` | universe ≥ 3 fixture pages; rc 0; exactly **one** `WARNING:`; healthy offers retained; `rejected_prices == 2`; all-failing → rc 1 `sources_down`; report carries `echec` | a defaulted price reddens; a `WARNING:`-free healthy-only run reddens the count | `I3` |
| `AC-09` | req §7.7 | `… -p "test_web_gates.py" -k ExitTable -v` | `set(codes_seen) == {0,1,2,3,130}` with every code produced by an exercised path; exactly one `EXIT_*` declared in `achat_web`, reading `3`, and no re-declaration of the four base codes; no bare `return 3` outside that constant; a gate refused for want of a terminal yields `3`, never the inherited `2`; no `--pay` flag by option-set equality | plants `EXIT_DECLINED = EXIT_USAGE` and an unproduced code; a `require_tty` passthrough reddens at rc 2 (measured `InteractiveError.exit_code = 2`) | `I6a`, re-read `I6b` |
| `AC-10` | req §8, §11 | `… -p "test_web_redaction.py" -k Sentinels -k Fixpoint -v` | scanned artefacts ≥ 1 and the sentinel present in the input; zero hits of `{password, token, authorization, pan, iban, email}` across state root, `.achat-cli/transcripts/`, report, stdout and traceback; `***REDACTED***` present; every written line parses as JSON; `redact_text(serialized) == serialized` | an unredacted fixture fails; a PAN planted in an extracted field reddens the scan; a console sanitiser calling `redact.safe` raises | `I6b` |
| `AC-11` | req §11, §15 | `… -p "test_web_state.py" -k StatutDomain -k RunRecord -v` | `kind = achat-web`, the nine step names, every step terminal; `DECLARED_STATUTS` four and `ASSIGNABLE_STATUTS` exactly `{recommande, confirme, echec}`, their difference exactly `{commande}`; zero `commande` assignment and zero rendering; the envelope one **twenty-name** equality and a fixpoint; fingerprint `(0x41434854, 1, delete)` and the schema digest on a **file** store; URLs traced in the transcript and the report, never inside the envelope | a planted `statut = "commande"` raises `UsageError` before the `UPDATE` and stores zero rows; a twelfth key reddens the equality; a URL in the envelope raises `JSONDecodeError`; `:memory:` reads `memory` | `I7` |
| `AC-12` | req §11, §4 | `… -p "test_web_static_scans.py" -k ImportBoundary -v` | at `I2a`: `set(created) ⊆ set(declared)`, `len(created) ≥ 1`, network-import set **empty**; at `I3`: network imports exactly `{fetch.py}` with `urllib.request` in one module and one function; at `I7`: file-set equality against the **fifteen** `DECLARED_MODULES` and against the import closure in `(level, module, name)` triples, never through the truncating helper; reverse equality for `achat_web` under `achat/` | one planted violation per family, including a second importer; each stage reddens on a non-empty universe | `I2a`, `I3`, `I7` |
| `AC-13` | req §12, §9 | `… -p "test_web_transport.py" -k FailClosed -v` | the patched attribute exists pre-patch; patched-to-raise → rc 0 with zero instantiations; recording factory → `len(recorded) == requested_sources` | the unpatched live path raises or rc 1; an import-time instantiation reddens | `I3` |
| `AC-14` | req §14.3, §8 | `… -p "test_web_report.py" -k ReportPath -v` | default argv writes one `./rapport-<ts>.html`; an explicit `--rapport` path honoured; `--no-rapport` writes none; `.achat-cli/reports/` never created | a run writing into `.achat-cli/reports/` reddens (real path, never `git status`: `.gitignore:14-17`) | `I5` |
| `AC-15` | req §10, §5 | `… -p "test_web_models.py" -k OfferKeys -v` | `OFFER_FIELDS` = request §10's offer keys after the renames plus `offre_id`, `delai_jours`, `avis`; equality both ways; no delivery mode in an offer | one extra key and one missing key redden | `I2a` |
| `AC-16` | req §10 | `… -p "test_web_normalize.py" -k Integers -v` | universe ≥ 5 fixtures; `counts == {"price_ok": 3, "price_rejected": 2, "note_ok": 3, "note_rejected": 0}`; `type(prix_cents) is int` and `type(note) is int` | accepting `"299,99 €"` as a float reddens; accepting `"n/a"` moves the rejected count | `I3` |
| `AC-17` | req §7.4 | `… -p "test_web_normalize.py" -k CanonicalDedup -v` | query, fragment, default port and trailing slash dropped, host lowercased, NFC and case-fold on seller and title; a tracking-query pair collapses; two real pages stay two | a collision pair planted to collide wrongly | `I3` |
| `AC-18` | req §7.5 | `… -p "test_web_rank.py" -k TopN -v` | `len(ranked) == 5` first; `len(retained(n)) == min(n, 5)` for n ∈ {0,1,3,5,9}; truncation disclosed exactly once in the console and once in the report | `ranked[:]` retains 5 at n=3 and reddens | `I4` |
| `AC-19` | req §6 | `… -p "test_web_sources.py" -k VendorFilter -v` | `--vendeur` filters after normalization on the case-folded vendor; a mixed-case vendor keeps its offer; an all-filtered run is `echec/no_match` rc 1 | a pre-normalization filter reddens | `I3` |
| `AC-20` | req §6 | `… -p "test_web_sources.py" -k SourceCount -v` | `--sources` defaults to 5; the model's list is truncated and unknown sources dropped; with 7 fixtures exactly 5 are touched | a control touching 7 reddens | `I3` |
| `AC-21` | plan §7.1 | `… -m unittest test_spec_truthup test_release_docs` plus the four greps of §7.1 | items 15 = keywords 15 = `*Check:*` 15; `### 11.3` and `### 11.4` once each; block 11.2 still 3/3/3; the retired literal reads `0` under the **line-anchored** pattern, with `1` at `1aaa4e2` as its positive control; the `SE-2` cells equal cell by cell in the three carriers, each carrying `2027-02-06T00:00:00Z`, naming its issuing landing consumed, scoping the earlier event to the authority **file**, and carrying no plan token or commit SHA | the unanchored phrase makes `→ 0` unsatisfiable (measured); an authority-only substitution reddens `test_release_docs`; a planted `C1` token reddens `SS-17` | `I0b` |
| `AC-22` | plan §7.3 | `… -m unittest test_release_docs test_spec_authority`; `delivery.spec_release('.')`; `test -f docs/releases/v2.4.0.md` | `v2.3.0` before `W2`, `v2.4.0` after; the file absent then present; exactly one `Version` row under `spec/`; one committed predicate reads the document; `SE-1` re-issued to `2027-03-06T00:00:00Z` with its earlier-event cell re-keyed **in the same write**, so the cell names the next `Version` move and not the one that publishes it | a cell still naming `v2.3.0` is born expired and reddens; a `Version` row planted in `spec/achat-web.spec` reddens `test_spec_authority`; a document without a reader reddens the predicate row | `I8` |
| `AC-23` | plan §7.2 | `… -p "test_web_reservations.py" -k Rows -v` | four rows exist (`rows ≥ 4` asserted first); the six-field set named once; `owner ∈ {itso, tester}`; expiry a full `YYYY-MM-DDTHH:MM:SSZ` matching the four literals; reopen non-empty and never the release-version row; run-state cell `no-run-row (this request, kind achat-web)`; three rule-7(b) rows and one consignment | an empty owner, a bare date, a past expiry or a duplicated `SE-2` event reddens | `I8` |
| `AC-24` | plan §7.4 | `… -p "test_web_ownership.py" -k Predicate -v` | 0 unnamed component specs; the component-spec count is **2** today (`monitoring.spec`, `orchestrator_gui.spec`) and 3 after `I1` | deleting the Part C owner row reddens; a `spec/` file carrying neither row is not counted, so a third spec with no `Component version` row does not move the count | `I1a` |
| `AC-25` | plan §7.5 | `… -p "test_web_corpus.py" -k Provenance -v` | `scanned ≥ 1` asserted first; every file has a `PROVENANCE.md` row; ≤ 12 files, ≤ 64 KiB each, ≤ 512 KiB total, `text/html` UTF-8; `sha256sum -c` clean | one file without a row reddens; an oversize file reddens | `I3b` |
| `AC-26` | plan §7.5 | `… -p "test_web_corpus.py" -k Scrub -k Reviewers -v` | 0 hits over the **eight** families inside `operator/`; file count = row count; reviewers ≠ recording seat; not packaged | a planted file under `synthetic/scrub/planted/` reproduces **8/8**; deleting one pattern drops it to 7 | `I3b` |
| `AC-27` | plan §7.7 | `… -p "test_web_claims.py" -k SameSentence -v` | carriers asserted present first (`scanned ≥ 3`: this plan, the guide, the version document); every `§11` occurrence shares its sentence with one of the four reservation identifiers; every **supersession** occurrence shares its sentence with `DEV-WEB-1` **and** `BLK-WEB-PAY`; `BLK-WEB-PAY` present; measured at `I5` **and** again at `I8` | a blanket-conformance sentence reddens; a supersession sentence naming only `DEV-WEB-1` reddens; a missing carrier reddens the universe assertion instead of passing vacuously | `I5`, `I8` |
| `AC-28` | plan §7.2 | `grep -c 'BLK-WEB-RENDER' spec/acpgen_and_monitor.spec`; the reservation row scan | the bare identifier's count does not increase (3 at base, 4 in `docs/releases/v2.3.0.md`); the purchase row uses `BLK-WEB-RENDER-ACHAT` | a purchase row reusing the bare identifier under `tester` reddens | `I8` |
| `AC-29` | plan §7.1 | `… -p "test_web_register.py" -k FieldSet -k NoFifthRow -v` | `### 11.3` once; its field column equals exactly the six declared names; it does **not** contain `Residual scope` or `Expiry, earlier event`; four `Evidence` cells and no fifth item; the deviation identifier appears nowhere inside the register region | swapping `Reopen trigger` for `Residual scope` reddens the set equality; a fifth `CR-` item reddens; planting `DEV-WEB-1` in the register reddens | `I0b` |
| `AC-30` | plan §7.1 | `… -m unittest test_spec_blob_pin \| tail -3` | `PINNED_COMMIT`, `AUTHORITY_SHA256`, `AUTHORITY_LINE_COUNT` equal `git show <C1>:spec/acpgen_and_monitor.spec`; summary line exactly `OK` | a byte flip reddens; an unreachable SHA prints `OK (skipped=1)` and reddens the exact-`OK` assertion | `I0b` |
| `AC-31` | req §7.3 | `… -p "test_web_fetch.py" -k ParallelOverlap -k SequentialReference -v` | `max_in_flight ≥ 2` from the ledger; `entered_order != declared_order`; output byte-identical to the sequential reference; the store write observed on the main thread | a sequential fetcher raises `BrokenBarrierError` and reports `max_in_flight == 1`; the barrier's 5 s timeout is a liveness guard, never an elapsed-time assertion | `I3` |
| `AC-32` | req §8 | `… -p "test_web_report.py" -k SelfContained -k SelectedMarker -v` | zero external reference, zero `http` in `link`/`src`, `blocked (BLK-WEB-RENDER-ACHAT)` present, the rendered half **never** `Pass`; one `<title>`, `lang="en"`, `th scope="col"` on every header cell, no `aria-label`, request §8's reading order as document order; with rank 1 selected: one `Recommended` and zero selection markers; with rank **2** selected: one `Recommended` still on rank 1 and exactly one marker on rank 2, distinct from it, both inside the offer table | a `<link rel=stylesheet>` reddens; the same label on both rows reddens distinctness; a marker on rank 1 reddens; a row coupling `Pass` with `rendered\|browser\|contrast\|reflow` reddens | `I6a` |
| `AC-33` | req §2, plan §7.4 | `test -f docs/plans/achat-web-cli-intake.md`; the register scan | the intake artefact exists; every question carries its numbered options and an answer; `REG-01…REG-14` seeded; the analyst's closure or its open list recorded | a question without an answer reddens; an unseeded register reddens | `I0a` |
| `AC-34` | req §7.7 | `… -p "test_web_gates.py" -k GateOneMatrix -v` | over an injected stream whose `isatty()` is `True`: `y`, `Y`, `yes` and `1` accept rank 1; `--yes` accepts without a read and satisfies gate 1 only; each rank `1..N` selects, and the selected offer is what gate 2 and the report carry while rank 1 keeps `Recommended`; `n`, an empty line and EOF abort with rc 3, `statut` `recommande` and the report rendered; an out-of-range or unknown token is asked **once** more and a second one aborts; prompt counts are 1, 2 and 3 for zero, one and two invalid answers; a pipe without `--yes` refuses with rc 3 and reads nothing; no `--pay` flag by option-set equality | a non-defaulting prompt reddens; a gate proceeding on EOF reddens; an out-of-range answer accepted as rank 1 reddens; an unbounded retry raises `StopIteration`; a `--yes`-satisfiable gate 2 reddens | `I6a` |

### 8.2 The rules `I1` must pin

Every blocking finding of this pass lands as a rule line with one RFC 2119 keyword, a stable ID and a `*Check:*` in `spec/achat-web.spec` — never in the authority (`D-36`). **The list is re-derived, not copied**: any identifier named here carries a body, a keyword and a check in `achat-web-cli-contributions.md`; an identifier with no body is either given one or deleted before `I1` lands.

| Family | Members this pass requires | Owner of the bodies |
| --- | --- | --- |
| Requirements | `AW-R-34`…`AW-R-40`, plus `AW-R-30`, `AW-R-32`, `AW-R-33` reinstated (the key-set pin, the deviation-to-operator rule, the published trace matrix); **this pass adds `AW-R-41`…`AW-R-47`** (the supersession sentence, the declared-versus-assignable vocabulary, gate 1's three outcomes, its MUST-NOT list, the re-citation of every superseded unit, the single retry, the confirmed-offer identity) | `analyst` |
| Architecture | `AR-01`…`AR-19`, with the nine bodyless v4 entries (`ARCH-01`…`05`, `07`…`10`) bodied or deleted and `ARCH-06` restated as an AST equality; **this pass adds `AR-20`…`AR-26`** (the fifteen-module literal, the greatest creating landing, the single exit-`3` site, the fail-closed terminal, the reachability closure, the triple-based import equality, the absence proof) | `architect` |
| Security | `IS-SEC-01`…`IS-SEC-15`, `SEC-PIN-1`…`4`, `SEC-PRE-1`, `SEC-ADV-1`, and the adopted `SEC-V4-*` set; `IS-SEC-10`…`15` are **rewritten** by this pass (the consumed landing, the expiry bound, the evidence citation, the deviation class, the zero-datum proof, the surviving redaction duties), and `SEC-PRE-2` is added: a supersession names its replacing reservation | `itso` |
| Data | `DBA-08`…`DBA-21`, plus this pass's `DBA-22`…`DBA-27` (the assignable domain, the no-migration proof, the fixpoint with its two base defects, the planted-value refusal, the envelope's excluded names, the twenty-name terminal equality) | `dba_dwh_specialist` |
| Implementation | `DV-01`…`DV-27`, `F-DEV-01`…`05`, plus this pass's `DV-28`…`DV-35` (the line-anchored retirement, the three-carrier substitution, the exit-`3` declaration, the closure equality, the unchanged `pay` producer, the one-retry parser, the audit-hook absence proof, the eleven-key document) | `developer` |
| Verification | `T-01`…`T-17`, `TST-01`…`TST-07`, plus this pass's `T-18`…`T-28` (the three stale baselines, the ten amended rows, and the closure arithmetic) | `tester` |
| Governance | `TL-10`…`TL-22`, plus this pass's `TL-23`…`TL-31`, with `TL-30` recorded as **superseded by `D-83`** rather than deleted | `team_lead` |
| Design | `PD-01`…`PD-15`, plus this pass's `PD-16`…`PD-23` (the derived page set, the forbidden word, both verbatim prompts, the bounded retry and its epilogue, the case-sensitive literal, the rank-cell marker, the delivery-mode scalar, the artefact and equality set) | `product_designer` |
| Documentation | `DOC-01`…`DOC-17`, plus this pass's `DOC-18`…`DOC-28` (the deviation row, the three carriers, the fourth restating site, the `W2` re-key, the permitted sentence, the guide's behaviour statement, the answered-OD correction, the enumerated seed, the landing anchors, the version-document sections, the three measured corrections) | `documentalist` |
| Specification | `SS-06`…`SS-14`, `F-SS-12`…`18`, plus this pass's `SS-15`…`SS-21` (the anchored retirement count, the carrier substitution, the no-self-reference rule, the expiry form, the re-key, the identifier collisions, the commit-named measurement) | `spec_specialist` |

The file carries `Component version` and **no** `Version` row (`AR-04`), one keyword-free Part C pointer, and its own discipline test `tests/test_achat_web_spec.py`. The triple audit — every named identifier has a body, a keyword and a check — is a gate fact.

### 8.3 The gate

| Document | Verdict now, at `5364a72a…`/3251 | Condition that flips it |
| --- | --- | --- |
| `spec/acpgen_and_monitor.spec` | **WITHHELD** at `5364a72a…`/3251 | `C1`+`C2` land, `AC-21`, `AC-29` and `AC-30` green, the `SE-2` re-issue recorded **in the landing that produces it** together with its two restating carriers (`D-80`), and the ITSO verdict re-issued **at the new blob** |
| `spec/monitoring.spec` | **GRANTED** | any write touching it defers the Part C redaction verdict to the ITSO again. Its grant is a pointer/ownership grant: it carries one keyword in 127 lines and is not the model for the new component document |
| `spec/achat-web.spec` | **WITHHELD** — the file does not exist | `I1` lands it with every rule of §8.2 — the v5 set plus this pass's `AW-R-41`…`47`, `AR-20`…`26`, `IS-SEC-10`…`15`, `DBA-22`…`27`, `DV-28`…`35`, `T-18`…`28`, `PD-16`…`23`, `DOC-18`…`28`, `SS-15`…`21` — and its own check; the verdict and an ITSO redaction review are re-issued at that blob, and the component-spec set moves 2 → 3 |
| `spec/achat-web-cli.spec` | **GRANTED as request scope only** | it stays byte-unchanged |

Disturbed governance checks and their amendment: `test_spec_truthup` (`:464`), `test_spec_blob_pin` (`C2`, again at `W2`), `test_release_docs` (version literal, the `SE` identifier set, the new `v2.4.0` predicate), `test_orchestration_phase_migration.py:305`, `test_acpgen_packaging.py:42`, `test_orchestration_delivery.py:34`, `test_design_checklist` (purchase rows, `COMPONENT_NAMES`, the checklist baseline), `test_design_asbuilt` (the purchase as-built page), `test_suite_size` (the derived allowlist gains `achat_web*`; `MIN_TESTS` stays a floor), `test_achat_static_scans` (the reverse-equality half names only `acpgen` today), `tests/support/staticscan.py` (cannot express a dotted module name). **No amendment** to `test_spec_authority`, `test_achat_layering` or `test_achat_token_surface` beyond their new siblings.

### 8.4 Count discipline

A count is quoted only from the exact command at the named commit, with the module list enumerated (`D-71`). Three seats produced `108`, `99` and `164` for "the governance modules" by three different selections; a sum of per-module runs is not a suite count, and a module-selective run is not equivalent to discovery — measured: `-m unittest test_orchestration_delivery` alone reports `ModuleNotFoundError: No module named 'orchestration'` while passing under `discover`. The three admissible quotations are the discover total, one module's `Ran N` from `-m unittest <module>`, and the pin module's `Ran 26` with `0 skipped`.

---

## 9. Role contributions

Ten seats, two waves, ten contributions, recorded in `achat-web-cli-contributions.md §34`–`§44`. None was unavailable, and `product_designer` is **required** (rule 3) because the delta rewrites both gate prompts, the console marker and the report page set. No contribution is reused: every seat was consulted again on the delta alone.

| Role | Contribution in this pass |
| --- | --- |
| `team_lead` | The two-wave frame, nine rulings (`TL-23`…`TL-31`), and the four corrections its own wave 1 needed: `TL-30`'s four-row set, the developer's reading of a declined gate 2, the designer's `rc 2`, and the two rulings that did not survive verification (naming `C1` inside the authority, and excluding `C2`). |
| `analyst` | The clause trace **re-derived with its recipe** (61 units, not 59), the 4/11/46 split, the statement that request §14 loses no criterion, `AW-R-41`…`AW-R-47`, and the three gaps the delta opens: the row set is short by `AC-27` and `AC-32`, the delivery mode has no carrier, the confirmed offer has no identity. |
| `architect` | The fifteen-module arithmetic with every count carrier named, `AR-20`…`AR-26`, the reachability test that replaces naming, the finding that exit `3` has no declaration site while `AR-08` forbids one, the measured `require_tty → 2`, and the truncating import helper. |
| `spec_specialist` | `C1`'s `SE-2` stated field by field with its count neutrality, `SS-15`…`SS-21`, the self-matching retirement count v5 could never reach, the three corrections to `TL-29`, and the gate verdict per blob — including that the pin is now **green**. |
| `itso` | `IS-SEC-10`…`IS-SEC-15`, the ruling that a re-issue keeping limb (b) expires on arrival, the `2027-02-06T00:00:00Z` bound with its ordering, the three-carrier substitution, the deviation class that must not be a fifth register row, the zero-datum proof extended to the **accepted** path, `SECRET_KEYS` at 19, and the vulnerability consultation with its three documented gaps. |
| `developer` | Implementability of the delta with no new mechanism, `DV-28`…`DV-35`, the in-memory `C1` simulation that exposes the unreachable `0`, the six-file landing, the `EXIT_DECLINED` site and its translation, the audit-hook absence proof with both controls, and the eleven-key document. |
| `tester` | The three stale baselines, the ten amended rows with their controls and landings, the closure arithmetic (34 before, 34 after, zero rows asserting a cart), and the ruling that `TL-30`'s four-row set is unsatisfiable. |
| `documentalist` | `DOC-18`…`DOC-28`: the deviation row `DEV-WEB-1`, the three carriers of the re-issue plus the fourth restating site, the `W2` re-key, the replaced permitted sentence, the extended forbidden families, the eleven notes that change, and the three measured corrections. |
| `product_designer` | **Required.** `PD-16`…`PD-23`: the page set derived from the render entry point (five, not six), the forbidden word, both prompts verbatim, the bounded retry and its epilogue, the rank-cell marker with its legend, the delivery-mode scalar, and the artefact and equality set. |
| `dba_dwh_specialist` | `DBA-22`…`DBA-27`: the no-migration proof with its replay, the assignable domain, the planted-value refusal **before** the `UPDATE` because the envelope cannot see it, the fixpoint with its two base defects, the excluded envelope names, and the twenty-name terminal equality. |

The Project Lead's reconciliation (`§44`) folds every blocking finding as `D-76`…`D-84` and records the three rulings that overrule a seat's own proposal, so a later pass does not re-open them.

---

## 10. Required-role gaps, governance findings and open items

1. **No seat was unavailable.** Ten seats delivered across two waves; `product_designer` is required (rule 3), and `spec_specialist` is in wave 1 because the delta's rules must be pinned before review.
2. **Three consultations must be repeated, never reused**: the ITSO verdict at the blob `C1` produces, the specification-gate verdict at that same blob, and the tester's reproduction of every row at the landing SHA. This pass's ITSO is a consultation, not the independent integration review `AGENTS.md` requires.
3. **The gate cannot pass before `I0b`** — not because the tree is red (it is green) but because the verdict in force was issued at a blob that `1aaa4e2` voided. `C1`+`C2` must re-issue it at the blob they produce.
4. **Nothing is left open as a question.** `OD-9`, `OD-10` and `OD-11` are answered and folded (`§2`). Three values the answers left unnamed are **proposed by their owner and carried by this revision's approval**, not returned as a new question:
   - the `SE-2` instant `2027-02-06T00:00:00Z` and the `SE-1` instant `2027-03-06T00:00:00Z`, both justified by their bound ordering and both proposed by the ITSO (`IS-SEC-11`, `D-80`);
   - `DEV-WEB-1` as the deviation identifier, with no expiry and one reopen condition (`D-76`, `DOC-18`);
   - the closed delivery-mode vocabulary of `D-81`, which the request never names.
5. **Approval of this revision authorises one write to two published documents**: `C1` corrects the `SE-2` cells of `docs/releases/v2.3.0.md` and `docs/tasks/acpgen-v2.3.0-closure.md` as a **correction of fact** under `D-38` — required by the three-way equality `tests/test_release_docs.py` asserts, and impossible to confine to the authority. The request file is never edited.
6. **One request-clause deviation is on the record, authorised**: the recorded-fixture integration of request §12.3 replaced by the synthetic canon under `OD-8(b)` (`D-73`). The §7.7 reading is no longer a deviation: the operator asked for the behaviour, and it is stated (`D-79`).
7. **The tree is green and the branch is published** (`0 0` at `d0341de`), so `I0b` starts from a clean suite; a later documentation-only tip is absorbed by **merge**, never by rebase (`D-48`).
8. **Two base defects are registered, not repaired** (`D-57`): `orchestration/views.py:249` and `achat/monitoring/redact.py:150`.
9. **The corpus does not exist yet**: until `I3b` lands, `AC-25`/`AC-26` read `Not Tested`, never `Pass`.
10. **Host limits**: no browser, no assistive technology, no TTY-verified `pay`, no live provider, no `hypothesis`/`mutmut`/`coverage`, no Oracle or ODT execution. Every record this pass writes carries: *"Measured on win64 CPython 3.14.7 only; POSIX owner-only permissions, POSIX pty confirmation, real browser rendering and a live provider are not verified on this host, and nothing below asserts them."*
11. **One governance gap this pass documents and does not close**: `tests/support/staticscan.py` cannot express a dotted module name, so every import-set assertion made through it is red on correct code (`AR-25`). `DB-WEB-6` carries the owner and the reopen condition.

---

## 11. Risks, debt and limits

| ID | Risk | Mitigation |
| --- | --- | --- |
| `R-1` | The gate is undischarged until `I0b` re-issues the verdict at its own blob | `§4` order; nothing purchase-facing starts before it; the pin is green, so the new blob is the only variable |
| `R-2` | The authority write is the run's only one, so a defect costs the whole run | `§7.1` fixes the text and the counts; `D-44`/`D-70` make each hunk falsifiable; the gate flips only on measured values |
| `R-3` | Operator pages diverge from a live site or carry identifiers | `D-47`: recorded extracts only, provenance rows, eight scrub families with an 8/8 planted control, two reviewers, bounds, no golden input, never packaged |
| `R-4` | The determinism claim is over-stated | `D-66`, `AC-03`: no ambient clock inside the artefact, no duration, the filename is not rendered, only the dated header cell varies |
| `R-5` | The accepted TTY path is unverifiable here | `AC-05` proves the **absence** half without a TTY; the accepted-`pay` terminal remains `Host: unverifiable`, and the refusal half is proven over a pipe |
| `R-6` | The 2027 expiries are literals nobody executes | `AC-23` asserts the field and the form; one expiry *is* executed — `SE-2`'s limb (b) fires at `C1` (`D-60`) — and the re-issue is bounded by `IS-SEC-11` so it cannot inherit the ceiling it was meant to replace |
| `R-8` | A re-issued acceptance that re-arms itself would record a decision and grant no window | `IS-SEC-10`, `SS-19`: the issuing landing is consumed, the earlier event names the next landing touching that file, and `SE-1`'s cell is re-keyed in the write that moves the `Version` row |
| `R-9` | A supersession carried only by a time-bound reservation dies with it, and the request then demands a cart again | `D-76`: `DEV-WEB-1` has no expiry, one reopen condition, and cites `BLK-WEB-PAY` without depending on its bound (`SEC-PRE-2`) |
| `R-10` | The delta could be read as shipping a payment path because gate 2 still reads `pay` | `D-77`, `D-78`, `PD-20`: both prompts state that nothing is executed, `AC-05` proves zero transport constructions **on the accepted path**, and no `commande` value exists to claim |
| `R-11` | The three-carrier `SE-2` landing has two writers, so a split commit leaves a red governance test | `DV-29`, `SS-16`: one commit, disjoint files, `test_release_docs` asserted in the same landing (`§5`) |
| `R-7` | The envelope rule is a base limitation, not a repair | `D-61`, `AC-10`, `AC-11`: a fixpoint envelope and a named base defect in `record.finish_attempt` |
| `DB-WEB-1` | No `ruff`, no `mypy`, no annotations | Debt, deviation signed at `OD-5` |
| `DB-WEB-3` | The offer set is one TEXT envelope; per-offer rows need a `USER_VERSION 2` contract that does not exist | `schema_version` and `rapport_sha256` in the envelope; `D-52`; debt named |
| `DB-WEB-4` | Nothing tests the documentation index | Debt with owner `documentalist` and a reopen condition; `DOC-09` adds the planted control |
| `DB-WEB-5` | `achat.monitoring.redact.safe` is unusable today | `D-35`/`D-74` forbid calling it; the base defect is registered (`D-57`) |
| `DB-WEB-6` | `tests/support/staticscan.py` cannot express a dotted module name | `AC-12`'s AST predicate is stated literally; the helper gains it in the same commit (`AR-17`) |

---

## 12. Next steps, in order

1. Plan review, then approval of this revision by the console operator. That approval carries the three proposed values of `§10.4` and the two published-document corrections of `§10.5`.
2. `I0a` on `task/achat-web-i0a` cut from `1aaa4e2…`: the intake artefact with the deviation row `DEV-WEB-1`, the fourteen enumerated `REG-nn` rows, every question with its numbered options and its answer, and the analyst's closure.
3. `I0b` on its own branch: `C1` — hunk A, hunk B, hunk C, the `SE-2` substitution in its three carriers, the truthup constant, the `CHANGELOG` bullet and note `i0b`, one commit, two writers, LF in the authority and CRLF preserved in the release document; then `C2`, the re-pin; then the gate re-run and the ITSO verdict re-issued at the new blob.
4. `I1a` the `AGENTS.md` ownership landing (2 component specs today, 3 after `I1`); then `I1` `spec/achat-web.spec` with the re-derived rules of `§8.2`, including `AW-R-41`…`47`, `AR-20`…`26`, `IS-SEC-10`…`15`, `DBA-22`…`27`, `DV-28`…`35`, `T-18`…`28`, `PD-16`…`23`, `DOC-18`…`28` and `SS-15`…`21` — mandated by `AGENTS.md` and not deferrable to the approval.
5. `I2a … I8` in the order of `§4` under the ownership of `§5`, with `I3b` parallel from `I3`; the tester and ITSO review the **same** synchronized commit and re-execute `AC-01…AC-34` from that SHA.
6. `I8` closes the documentation — guide, fourteen notes, register, the `v2.3.0` correction of fact, `CHANGELOG`, `docs/releases/v2.4.0.md`, the `v2.4.0` predicate and the `SE-1` re-issue — then the integration procedure of `AGENTS.md` applies, with the version branch created only at the verified published commit.
