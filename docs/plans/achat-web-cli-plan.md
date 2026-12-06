# Proposed plan — `achat` web-purchase CLI, V1

| Key | Value |
| --- | --- |
| Status | **Revision v3, produced by the plan step (run `762d8fdd1188`, step `plan`, attempt 1, phase `dev`). NOT submitted for approval.** Nine seats contributed read-only; the specification gate is **WITHHELD** (§8) and five decisions are open for the operator (§6). Approval is barred for two independent reasons: AGENTS.md requires blocking findings pinned into the governing spec before submission, and the authority blob is not in a pinnable state today. |
| Request | [`spec/achat-web-cli.spec`](../spec/achat-web-cli.spec) — 186 lines, French, `sha256` `64d175dc…`, committed at `a22ac7b`. It is the operator's request and defines its scope. Its reference [`spec/monitoring.spec`](../spec/monitoring.spec) (`8140ed22…`, 127 lines) is delivered and gate-`GRANTED`. |
| Base of every measurement | `1aaa4e2e219a3751e59ec72d6fc6ec8a652bed69`, branch `task/acpgen-v2.3.0`, working tree clean, published (0 ahead / 0 behind `origin/task/acpgen-v2.3.0`). `origin/main` = `71d4fa8`. |
| Contributions | [`achat-web-cli-contributions.md`](achat-web-cli-contributions.md) — the nine contributions of this plan step, with the rule bodies and `*Check:*` lines `I1` must pin. [`achat-web-cli-review.md`](achat-web-cli-review.md) holds the earlier plan-review pass and the bodies the two records share. |
| Gate | **WITHHELD** at `5364a72a…` / 3251 (§8). The standing ITSO verdict at `ef668c20…` / 3237 is **void**. |
| Language | Generated content is English (`AGENTS.md`, "Language"). The French request stays byte-unchanged and is declared non-normative by the new live text (`D-10`). The conversation with the operator stays French. |

## 0. What revision v3 changes, and why

Revision v2 was written against `9cbd867`. The tree moved before this step ran, and three of v2's measured statements are now false. Nine seats re-measured them; the Project Lead reconciled.

| Revision v2 | Revision v3, and the finding that forced it |
| --- | --- |
| `HEAD 9cbd867`, "21 commits ahead", base "chosen at `OD-2`" | `HEAD 1aaa4e2`, published 0/0, and the base is **settled**: the architect's final recommendation names `1aaa4e2` by full SHA (`M-01`, `D-27`). |
| "the committed blob at `HEAD` satisfies the pin; the red is the working tree only" | **False at HEAD.** Committed blob = on-disk = `5364a72a…`/3251 against pin `ef668c20…`/3237: `Ran 26`, `FAILED (failures=1)`, 0 skipped, tree clean (`Δ-2`). |
| The 14-line authority write is "uncommitted" | It is **committed and published** at `1aaa4e2` (`Δ-8`), without its re-pin pair (`Δ-3`), and it is a security-governance clause, not an environment row. |
| "approval is barred twice" | Barred by the gate plus **five** open operator decisions, down from seven: `OD-2` and `OD-3` are rule-determined (`D-27`, `D-33`), and `OD-1` is reduced to one question (§6). |
| Ten seats, one contribution row each | Nine seats, full contribution records with finding bodies in the contributions file, plus the Project Lead's two turns. |
| `AC-01…AC-13`, "one control each" | **`AC-01…AC-20`**, every row carrying its base commit, with the four miscited rows re-anchored (`TST-14`, `TST-15`, `AW-R-33`). |
| `D-11` cites `orchestration.transcripts` as the single redaction implementation | **Two** implementations exist and the `achat` one is stronger; `D-11` is amended to `achat.monitoring.redact` (`ARCH-11`), and `redact.safe` is unusable on the shipped tree (`ARCH-12`). |
| Sources queried sequentially, recorded as debt `DB-WEB-2` | Request §7.3 says "en parallèle" and rule 9 forbids serialising without a dependency: **parallel fetch is in scope**, the debt is retired (`D-31`). |
| `D-16` renders a report only for runs that reach analysis | Two of the four status values — `sources_down`, `no_match` — produced no page, against request §7.9/§8. **Every terminal state renders** (`D-34`, `D-ACHAT-14`). |
| Reservations and auto-resolved decisions lived in prose | Commit `918f1cb` makes them a **documentation gate item**: ten register rows, identical in the task note and the version document (`D-37`, `DOC-01`). |

## 1. Baseline, measured

| Measurement | Command | Result |
| --- | --- | --- |
| `HEAD` | `git rev-parse HEAD` | `1aaa4e2e219a3751e59ec72d6fc6ec8a652bed69`, tree clean, 0/0 vs origin |
| Suite | `cd tests && ../.venv/Scripts/python.exe -B -m unittest discover -s . -p "test_*.py" -t .` | `Ran 1419 tests in 57.360s`, `FAILED (failures=1, skipped=11)` |
| The one failure | `tests/test_spec_blob_pin.py:384` | committed `5364a72a…`/3251 ≠ pinned `ef668c20…`/3237 — **red at HEAD, clean tree** |
| Pin module | `… -m unittest test_spec_blob_pin` | `Ran 26`, `1 failed`, **0 skipped** |
| Skips | `-v` run filtered on `skipped` | 6 PTY, 1 Windows mode-zero, 4 POSIX owner-only |
| Default branch | `git ls-tree -r --name-only origin/main \| wc -l` | `71d4fa8`, 76 files, **0** paths under `achat/`, `tests/`, `acpgen/` |
| Existing product | `wc -l achat/*.py achat/monitoring/*.py` | 3536 source lines, 15 files; eleven subcommands; no provider, HTTP client, extractor, offer model or renderer |
| State schema | `state.SCHEMA` in `:memory:` | tables `{attempts, runs, steps, tokens}`, `USER_VERSION = 1`; SQLite JSON1 used **nowhere** |
| Packaging | `pyproject.toml:18-26`, `tests/test_suite_size.py` | runtime `ruamel.yaml`; extras exactly `["db","test"]`; include `["acpgen*","achat*"]`; `MIN_TESTS = 55` is a floor |
| Ignored artefacts | `.gitignore:14-17` | `.achat-cli/`, `rapport-*.html` hidden — a `git status` control cannot see them |
| Delivery in flight | `docs/tasks/acpgen-v2.3.0-review.md` | revision 3, pass 5, **NOT ACCEPTED**, blocking code regression `C-1` (`orchestration/views.py:249`) |

The tree is red **before** this plan starts, for a reason this work does not own. `I0` is therefore the first increment, and no purchase increment may be cut from a red base.

## 2. Scope

**In V1.** Intention to structured criteria, with an explicit CLI option overriding a contradicting model criterion (`D-30`); a provider-chosen source list over a closed allowlist; **parallel** fixture fetch with per-source isolation; normalization, canonical deduplication, top-N retention, `--vendeur` and `--sources`; technical-sheet extraction; integer note with justification; comparative ranking and a justified recommendation; accept-or-select at gate 1 and a separate payment gate; a deterministic standalone HTML report for **every** terminal state; the `ACHAT_LLM_PROVIDER` switch over a recorded transport; a purchase execution persisted as a monitoring run; the design artefacts the product-designer profile requires, on committed carriers.

**Out of V1, each a time-bound reservation the operator signs (`OD-6`).** Live egress and `robots.txt`/rate limiting/User-Agent (`BLK-WEB-EGRESS`, ITSO, closes at the L3 closure); real Mistral calls (`BLK-WEB-LLM`, ITSO); any live payment rail (`BLK-WEB-PAY`, ITSO + operator); browser rendering across four browsers (`BLK-WEB-RENDER`, tester, closes on the operator's manual check). GUI, MCP and multi-user surfaces: Won't (request §3). `ruff`/`mypy`: `D-13`, `OD-5`.

## 3. Increments

Each increment is a vertical slice or an explicitly labelled **gate**, runnable and verifiable alone. Every branch is cut from `1aaa4e2` by full SHA (`D-27`) and lives under `task/achat-web-*`; nothing is committed onto `task/acpgen-v2.3.0`.

| # | Increment | Kind | Owner | Depends on | Preview / how to try it | Expected result |
| --- | --- | --- | --- | --- | --- | --- |
| `I0` | Re-pin the authority blob, in its own commit | gate | `spec_specialist` (constants) + `developer` (verification) | — | `cd tests && ../.venv/Scripts/python.exe -B -m unittest test_spec_blob_pin` | `Ran 26 tests … OK`, 0 skipped, constants = `1aaa4e2` / `5364a72a…` / `3251`; suite back to `Ran 1419 … OK` |
| `I1` | The purchase component's live text, its rules and the authority pointer | gate | `spec_specialist` (+ `itso` redaction review) | `I0`, `OD-1`, `OD-7` | `grep -c 'Component version' spec/achat-web.spec` → 1; the equalities of §8 | `spec/achat-web.spec` carrying every rule of §8 with a `*Check:*`; keyword-free Part C pointer; re-pin pair; sibling discipline test |
| `I2a` | Frozen contract: key set, types, `SCHEMA_VERSION`, run kind and nine step names, exit table, CLI entry | gate | `developer` | `I1` | `achat-web --help`; `grep` the constants; `test_web_contract` | `OFFER_FIELDS`, `JSON_KEYS`, `STEP_NAMES` (all matching `SAFE_COMPONENT`), `EXIT_*`, and the two `pyproject.toml` hunks in the same commit |
| `I2b` | Offline dry-run skeleton over the whole §6 option surface | slice | `developer` | `I2a` | `python -m achat_web "aspirateur robot silencieux pour 100m2" --budget 350 --dry-run --format json` | One JSON document, criteria plus a deterministic mock offer set, rc 0, one run record |
| `I3` | Fixture sources, **parallel** fetch, normalization, canonical dedup, top-N, `--vendeur`, `--sources`, visible degradation | slice | `developer` | `I2b` | `--sources 3` over a fixture tree with one failing source and one duplicate pair | Deduplicated ranked set, one `WARNING:` naming the failed source, rc 0, output identical to the sequential reference |
| `I4` | Technical sheets, integer note, justification, ranking, console renderer, **design artefacts first** | slice | `developer`; artefacts by `product_designer` | `I3` | Same command, `--format table` | Every retained offer carries `N/5` plus five ASCII cells and a wrapped justification; ranked; justified recommendation; wireframes and interaction rows committed before the code |
| `I5` | Static report for every terminal state, and its design record | slice | `developer`; artefacts by `product_designer` | `I4` | `--rapport build/previews/<ts>.html`, open via `file://`; then a `no_match` run | One self-contained HTML file, inline CSS, zero external reference, `★`/`☆` per row, `N out of 5`, byte-identical re-render at two injected clocks, and a `statut echec` page for each failure mode |
| `I6a` | Gate 1: accept or select among retained offers | slice | `developer` + `itso` review | `I4` | Interactive run, default `N`, then picking rank 2 | Gate 1 defaults to `N`; the chosen offer is what gate 2 and the report carry |
| `I6b` | Gate 2 and the payment guard | slice | `developer` + `itso` review | `I6a` | Same run declining gate 2 with `y`, `yes`, `PAY`, empty and EOF | Only the literal `pay` on a TTY passes; the recording adapter raises before any state write; declined = rc 3 |
| `I7` | Provider switch proof, run persistence, register consolidation | slice | `developer` + `documentalist` | `I6b` | `ACHAT_LLM_PROVIDER=mistral` with an injected transport; `achat show RUN STEP` | A second provider class with the same contract; one run of kind `achat-web`, nine steps, `dry_run` and `phase` recorded; live calls fail closed with rc 1 |
| `I8` | Documentation and release record | gate | `documentalist` | `I7`, `OD-4` | Read `docs/achat-web-cli.md`; run its quick start verbatim | Guide, task notes with pin tables and the register, `CHANGELOG` entries per landing, `docs/releases/vX.Y.Z.md`, corrected `docs/achat-monitoring.md` |

Order: `I0 → I1 → I2a → I2b → I3 → I4 → {I5, I6a} → I6b → I7 → I8`. `I5` and `I6a` are the only parallel pair, and `I5` depends on `I4` (the prose of revision v2 contradicted its own row; the row wins). `I2a` is a **contract gate**, not a demoable slice: its evidence is a green `test_web_contract` and a successful `--help`, and no user outcome is claimed before `I2b`.

## 4. Ownership, base rule, concurrency

One branch per increment, cut from `1aaa4e2`, one worktree each. No file has two writers.

| Writer | Owns |
| --- | --- |
| `spec_specialist` | `spec/**`, `tests/test_spec_blob_pin.py` (the **sole** writer of the pin constants, `F-DEV-03`), `tests/test_spec_truthup.py` constants if the authority's item set moves, `tests/test_achat_web_spec.py` |
| developer (`I2a`, `I2b`) | `achat_web/{__init__,__main__,errors,config,models,cli}.py`, `pyproject.toml` (**two** hunks, one commit), `tests/test_web_contract.py`, `tests/test_web_cli.py` |
| developer (`I3`) | `achat_web/{fetch,sources,normalize}.py`, `tests/fixtures/web/**`, `tests/test_web_sources.py`, `tests/test_web_normalize.py` |
| developer (`I4`) | `achat_web/{extract,providers,rank,console}.py`, `tests/test_web_analysis.py`, `tests/test_web_console.py` |
| developer (`I5`) | `achat_web/report.py`, `tests/fixtures/web/golden/**`, `tests/test_web_report.py` |
| developer (`I6a`, `I6b`) | `achat_web/actions.py`, `tests/test_web_guard.py` |
| developer (`I7`) | `achat_web/pipeline.py`, `tests/test_web_pipeline.py` |
| developer (scan) | `tests/test_web_static_scans.py` and its planted fixtures, including the reverse-half equality `E2` and the dotted `urllib.request` predicate |
| `product_designer` | `docs/design/achat-*.md`, `docs/design/demo-achat/**`, the purchase rows of `docs/design/{component-inventory,interaction-guidelines,wcag-2-2-aa-checklist}.md`, `docs/design/review-achat-web.md` |
| `documentalist` | `docs/tasks/*`, `docs/plans/achat-web-cli-intake.md`, `docs/achat-web-cli.md`, `docs/achat-monitoring.md`, `docs/monitoring.md`, `docs/design/README.md`, `docs/README.md`, `README.md`, `CHANGELOG.md`, `docs/releases/*`, `tests/test_release_docs.py` |
| tester, ITSO, dba, analyst, architect, team_lead | review only; no writes |

Non-negotiable in a diff: `achat/` is byte-unchanged; no module under `achat/` may name or import `achat_web`; `achat_web` imports only `achat.monitoring.{record,state,redact}` and nothing from `orchestration` (`ARCH-06`, `ARCH-11`); `achat/cli.py` is in no ownership row, so the eleven-verb equality is never edited.

## 5. Decisions

### 5.1 Carried from revision v2, with three amendments

`D-01` `I0` first · `D-02` one run of kind `achat-web`, nine steps, existing `record.Store`, code-only envelope · `D-03` integer note 0–5 · `D-04` integer cents, one currency per run · `D-05` total order `(-score_milli, prix_cents, offre_id)`, content-derived id, code-computed score · `D-06` **`achat-web`** entry point plus `python -m achat_web` (architect's final recommendation) · `D-07` no live payment adapter, gate 2 reads the literal `pay` · `D-08` report default `./rapport-<timestamp>.html`, explicit header date, no untracked root artefact · `D-09` four-word step status · `D-10` English live text, French request byte-unchanged and non-normative · **`D-11` amended (`ARCH-11`, `ARCH-12`)**: redaction comes from `achat.monitoring.redact` alone, on the object graph, never from `orchestration`; `redact.safe` is not called; `D-12` a `spec/` write lands with its re-pin pair · `D-13` no `ruff`/`mypy` in V1 · `D-14` console `N/5` plus ASCII cells, stars only in the report, one function for both · `D-15` `--yes` satisfies gate 1 only, `--dry-run` performs no purchase action · **`D-16` amended (`D-34`)**: a failing source never aborts the run, all-failing is `echec/sources_down`, no match is `echec/no_match`, an unparseable price is rejected and counted, and **every terminal state renders** · `D-17` closed exit table `0/1/2/3/4/130` · `D-18` exactly two `pyproject.toml` hunks, one commit · **`D-19` amended (`D-27`)**: the base is `1aaa4e2`, named by full SHA · `D-20` nullable `delai_jours`/`avis`, action names product, vendor and delivery mode · `D-21` one source-plan request per run from a closed allowlist · `D-22` one `Derived from:` resolving to Part C, no sixth `surface:` marker · `D-23` HTML-escape every scalar, `http`/`https` allowlist on `href` · `D-24` provider env-selected, recorded transport only, **auto** and never prompted · `D-25` phase `dev` and its source recorded · `D-26` provider failure degrades like a source; the clock rule is scoped to `achat_web`.

### 5.2 Added or amended by revision v3

| ID | Decision | Source |
| --- | --- | --- |
| `D-27` | Base = `1aaa4e2e219a3751e59ec72d6fc6ec8a652bed69`, full SHA, per increment branch, never re-based, never silently advanced; the unaccepted `v2.3.0` landing travels as a written reservation with owner and reopen condition; no purchase criterion rests on any `orchestration.*` path | `architect` final (rule 1), `C1…C5`, `M-01` |
| `D-28` | The re-pin is its own commit, **after** the last authority write of the run, and writes exactly three constants plus the provenance comment; `spec_specialist` is the sole writer | `developer`, `spec_specialist`, `F-DEV-01..03` |
| `D-29` | The committed consignment clause is **not pinnable as written**: it is recorded as an `OQ` row and never as a rule until `OD-1` is answered | `spec_specialist`, `itso`, `AW-R-27` |
| `D-30` | An explicit CLI option **wins** over a contradicting model criterion; the override is recorded in the effective criteria; a budget that empties the set is `echec/no_match`, never re-widened | `team_lead` rule 6 pre-check of `Q-1` (rules 4, 6 and `SEC-WEB-5`) |
| `D-31` | Sources are fetched **in parallel** over `min(N, sources)`, with the `D-05` order restored after completion, so output is completion-order-independent; `DB-WEB-2`'s sequential debt is retired | rule 9, request §7.3, `Q-2` |
| `D-32` | The fixture corpus is hand-authored and synthetic under `tests/fixtures/web/**`, with provenance stated per note; operator-recorded pages enter only with explicit authorisation (`OD-8`) | `SEC-WEB-1`, `BLK-WEB-EGRESS`, `Q-3` |
| `D-33` | Gate 1 is **selection among retained offers only**; a criteria change is a new run record and a new report, never an in-process re-plan | `Q-4`, `ARCH-05`, `D-02` |
| `D-34` | Every run that ends renders its report with `statut` and `motif_echec`, suppressed only by `--no-rapport`; this amends `D-16` | `product_designer` (rule 3), `D-ACHAT-14` |
| `D-35` | `achat_web` takes redaction from `achat.monitoring.redact` and calls `redact_text`, never `redact.safe`; the `redact.py:150` broken import is a base defect registered with an owner, not repaired here | `ARCH-11`, `ARCH-12`, `TST-17` |
| `D-36` | New normative rules land in `spec/achat-web.spec`; the authority stays keyword-free, so `test_spec_truthup` never moves; an authority amendment carries its `R-A` item | `spec_specialist`, `F-SS-18`, `M-09` |
| `D-37` | The decisions-and-bypassed-findings register is a documentation gate item: ten rows `REG-01…REG-10`, eight cells each, identical in the task note and the version document, never citing a run row that does not exist | commit `918f1cb`, `DOC-01`, `DOC-02` |
| `D-38` | `docs/releases/v2.3.0.md` receives a **correction of fact** (authority pair, void verdict, retracted sentence) in the same landing, before any `v2.3.0` branch or tag; no capability, no version change | `DOC-04..06`, `M-11` |
| `D-39` | The run's intake artefact `docs/plans/achat-web-cli-intake.md` is the first artefact, before `I0`, and carries framing, every question with its options, the answers and the analyst's closure | `AW-R-28`, `DOC-07`, `F-TL-14` |
| `D-40` | The acceptance row set is closed at **twenty** rows, each carrying its base commit and one falsifiable control; no control may use `git status` for an ignored artefact, and no row may claim a rendered measurement | `tester`, `TST-12..20`, `D-ACHAT-16` |
| `D-41` | `achat_web` owns its console renderer and 80-column check; the shipped `presentation.wrap` indents every line identically | `tester` (measured), `TST-16` |
| `D-42` | Every design artefact names one committed carrier path and one writer, extends the existing inventory, guidelines and checklist pages, and is committed before the code it specifies; `build/previews/` is never the artefact | `product_designer`, `D-ACHAT-15` |

## 6. Open — the operator decides

Rule-6 pre-check applied. Auto-resolved rows are recorded here with their determining rule and are **not** prompted.

| ID | Question | Choices | Notes |
| --- | --- | --- | --- |
| `OD-1` | The committed 14-line consignment clause (`1aaa4e2`) is not pinnable as written: no stable ID, no RFC 2119 keyword, a self-falsifying `*Check:*` (`grep -c` returns 2 where it claims 1), a container that does not exist, and no owner, reopen condition or expiry. | (a) **amend** it to a classified, time-bound, owned consignment (one authority write + re-pin + fresh ITSO verdict; the gate can then pass); (b) **keep it verbatim**, recorded as a reserved governance risk, with `I1` writing around it and the gate staying `WITHHELD` until a later release | The auto half is closed: the re-pin triple, the re-issued verdict at `5364a72a…`/3251, and the withdrawal of "discard" (it would revert a published operator commit). Recommended: **(a)**. |
| `OD-4` | Which version line this work opens. `docs/releases/v2.3.0.md` names a blob that no longer ships and cannot gain a capability. | (a) open **`v2.4.0`**; (b) other number, to be named | Option "amend `v2.3.0`" is void by release-document discipline and by the pinned `Version` literal. Recommended: **(a)**, re-decided if `v2.3.0` never lands. |
| `OD-6` | Four blocking items are deferred, so V1 cannot claim request §11 conformance: `BLK-WEB-EGRESS`, `BLK-WEB-LLM`, `BLK-WEB-PAY`, `BLK-WEB-RENDER`. | (a) **sign each as a time-bound reservation** with owner, reopen condition and expiry; (b) withhold V1 until egress controls exist | The committed clause **cannot** discharge these: they are pre-implementation findings. Recommended: **(a)**. |
| `OD-7` | A component-spec amendment beyond Part C has no accountable owner, so the "one accountable owner" claim for `spec/achat-web.spec` is unsupported. | (a) authorise the **AGENTS.md landing** giving every component spec one owner (developer content, ITSO security redaction, `spec_specialist` verdict); (b) record the third document as ownerless and keep the claim out of the docs | The gate itself is no longer blocked: a three-document verdict is issuable. Recommended: **(a)**. |
| `OD-8` | Fixture corpus supply. Request §12/§14.1 says "fixtures HTML enregistrées (pas de réseau)", but `SEC-WEB-1` forbids any agent egress. | (a) **synthetic only** (hand-authored pages, provenance stated); (b) operator records and commits a small real corpus (needs an explicit authorisation and a redaction review); (c) both, synthetic canonical and operator pages behind a flag | Provenance is auto (`D-32`); only the supply is yours. Recommended: **(a)**. |

**Not posed — determined by an active rule, recorded as `auto`:**

| ID | Auto resolution | Rule |
| --- | --- | --- |
| `OD-2` | Base = `1aaa4e2` (was a base choice) | Rule 1, architect final; AGENTS.md's base rule is unmeetable on `origin/main`. The operator's approval of the plan covers the deviation. |
| `OD-3` | Entry point = `achat-web` + `python -m achat_web` (deviation from request §6) | Rule 1, architect final; the deviation is acknowledged at approval, not chosen. |
| `OD-5` | `typer`, `httpx`, `selectolax`, Playwright, `mistralai`, `respx`, `ruff`, `mypy` are **not** adopted in V1 | Forced by pinned tests (third-party import equality under `achat/`, extras exactly `["db","test"]`) and rule 2 (a dependency needs a pin, a lock, advisory sources and a verdict). Recorded as a signed deviation, not a choice. |
| `Q-1…Q-4` | Precedence, parallelism and gate-1 scope | `D-30`, `D-31`, `D-33`; `Q-3`'s supply is `OD-8`. |

## 7. Acceptance checks

One falsifiable control per row, and every row names the base commit. Bodies, commands and control fixtures are in the contributions file.

| ID | Request clause | Check | Expected | Control | Base |
| --- | --- | --- | --- | --- | --- |
| `AC-01` | 14.1 | `python -m achat_web "<intent>" --budget 350 --dry-run --format json`, no `MISTRAL_API_KEY`, `socket.socket`/`HTTPConnection` patched to raise | rc 0, **offers ≥ 1**, 0 socket constructions | fixture transport calling `urlopen` → rc 1 | `1aaa4e2` |
| `AC-02` | 14.2, 10 | per offer `type(note) is int`, `0 ≤ note ≤ 5`, justification non-empty after `strip()`, provider calls = ids as a multiset | offers ≥ 1 asserted first, equality both ways | provider returns `4.5`, `""`, `True`, `6` → rc 1, `motif_echec=invalid_model_output` | `1aaa4e2` |
| `AC-03` | 14.3, 8 | two renders, same data and same injected date, then a third one year later; header semantics; no `<link`, `<script`, `@import`, `url(`, `src=`; every `href` `^https?://`; `★`+`☆` = 5 per cell; `aria-hidden` plus `N out of 5`; hostile title, vendor and `javascript:` url | byte-identical for equal inputs; the later render differs **only** inside the dated header cell; zero external references; no raw markup | a renderer interpolating `datetime.now()` reddens; an unescaped render fails | `1aaa4e2` |
| `AC-04` | 14.4 | tie set with equal `score_milli` **and** equal `prix_cents`, repeated and shuffled | order equals `(-score_milli, prix_cents, offre_id)`; `recommandation.offre_id` is rank 1 with a non-empty justification | reverse the `offre_id` order | `1aaa4e2` |
| `AC-05` | 14.5, 11 | spy adapter: `--dry-run`; `--yes` alone; gate 2 fed `y`, empty, EOF; then the literal `pay`; a payload carrying `confirmation_paiement: true` | refusal half over a pipe: 0 calls, rc 0/0/3/3/3, both fields `false`; accepted half **unverified** (PTY) | plants `finish_attempt` before `pay`; forced `True` must not reach the spy | `1aaa4e2` |
| `AC-06` | 14.6, 9 | same argv, only `ACHAT_LLM_PROVIDER` differing; **filesystem snapshot** including ignored paths | provider class changes, criteria and offers identical, snapshot equal | divergent-output provider fails | `1aaa4e2` |
| `AC-07` | 6, 10 | `--format json` key equality against `JSON_KEYS`; `--format table` at 80/120/200 columns | equality both ways; every line ≤ the column count, shared text column, a 200-character justification wrapping over ≥ 3 lines | planting renderer reproduces the shipped `wrap` defect → reddens | `1aaa4e2` |
| `AC-08` | 4, 7.4 | one fixture source raising, one malformed price, one healthy; then all failing | rc 0, one `WARNING:` naming the failed source, healthy offers retained, report carries `statut echec`; all-failing → rc 1 `sources_down`; the unparseable price is rejected **and counted** | healthy-only → rc 0 with no `WARNING:`; a defaulted price reddens | `1aaa4e2` |
| `AC-09` | 7.7, 7.8 | gate 1 accepts the default `N` and allows selecting rank 2; gate 2 refuses everything but the literal `pay`; parsed option-set equality; closed exit table | declined = rc 3; no `--pay` flag by equality; all six codes distinct | plants `EXIT_CONFIRM = EXIT_USAGE = 2` | `1aaa4e2` |
| `AC-10` | 8, 11 | sentinel secrets in the intention, a URL and a nested key; scan covers the state root **including `.achat-cli/transcripts/`**, the report, stdout and any traceback | ≥ 1 artefact scanned and the sentinel present in the input; zero sentinel hits; `***REDACTED***`; every written line parses as JSON | an unredacted fixture fails; a console sanitiser calling `redact.safe` raises | `1aaa4e2` |
| `AC-11` | 11, 15 | `achat status RUN` and `achat show RUN STEP` after a purchase run, against a **measured schema fingerprint** | `kind = achat-web`, the literal nine step names, `statut` only in the terminal result, `dry_run` and `phase` recorded, URLs and the decision traced, no business word in the step-status column, fingerprint equal | plants a business word in the writer and requires refusal; an unnamed baseline cannot satisfy the row | `1aaa4e2` |
| `AC-12` | 11, 4 | AST scan over `achat_web`: **file-set equality**, network imports exactly `{fetch.py}`, third-party set empty, `urllib.request` in exactly one module and function, reverse-half equality for `achat_web` under `achat/` | equalities hold and are non-vacuous (non-empty module set) | one planted violation per family, including a second importer and a top-level-name pass | `1aaa4e2` |
| `AC-13` | 12, 9 | patch the transport factory to raise, then to record; full dry run | rc 0 with zero instantiations; the patched attribute existed pre-patch | unpatched live path raises or returns rc 1 | `1aaa4e2` |
| `AC-14` | 14.3, 8 | default argv writes `./rapport-<ts>.html`; an explicit path is honoured; `--no-rapport` writes none; `.achat-cli/reports/` never created | exactly one file at the default path, none after `--no-rapport` | a run writing into `.achat-cli/reports/` reddens (real path asserted, never `git status`) | `1aaa4e2` |
| `AC-15` | 10, 5.5 | offer key set equality against `OFFER_FIELDS` derived from request §10 plus `delai_jours`, `avis` and the action's delivery mode; every offer traced through the nine steps | equality both ways; an untraced offer reddens | one extra key and one missing key | `1aaa4e2` |
| `AC-16` | 10 | normalization: cents integer, integer note, whitespace and case collapse, unparseable price rejected and counted | measured counts as expected | fixture with `"299,99 €"` and `"n/a"` reddens the count | `1aaa4e2` |
| `AC-17` | 7.4 | canonical dedup: query, fragment, default port and trailing slash dropped, host lowercased, NFC and case-fold on seller and title; collision resolved by the `D-05` order | a pair differing only by a tracking query collapses to one; two real pages stay two | collision pair planted to collide wrongly | `1aaa4e2` |
| `AC-18` | 7.5 | top-N retention after ranking, N honoured exactly at 0, 1 and many, truncation disclosed | N=3 over 5 fixtures retains 3 | a control retaining 5 reddens | `1aaa4e2` |
| `AC-19` | 6 | `--vendeur` filters **after** normalization on the case-folded vendor; an all-filtered run is `echec/no_match` rc 1 | the mixed-case vendor keeps its offer | a pre-normalization filter reddens | `1aaa4e2` |
| `AC-20` | 6 | `--sources` defaults to 5; the model's source list is truncated to N and unknown sources dropped from the closed allowlist | with `--sources` absent and 7 fixture sources, exactly 5 are touched | a control touching 7 reddens | `1aaa4e2` |

Governance checks this work disturbs, with the amendment each needs: `test_suite_size` (the derived allowlist gains `achat_web`; `MIN_TESTS` stays a floor), `test_runner_parity`, `test_spec_blob_pin` (`I0`), `test_spec_truthup` (only if the authority's item set moves), `test_design_checklist` (one `Derived from:` per new page, no sixth marker, inventory equality grown), `test_release_docs` (the version literal, at `OD-4`), `test_achat_exitcodes`. **No amendment** to `test_acpgen_packaging`, nor to `test_achat_static_scans`, `test_achat_layering` or `test_achat_token_surface` beyond their new siblings.

## 8. The rules `I1` must pin, and the gate

Every consulted specialist delivered its blocking findings as rule lines with an RFC 2119 keyword, a stable ID and a `*Check:*`; the bodies are in the contributions file and are folded into `spec/achat-web.spec` — never into the authority (`D-36`).

| Group | IDs |
| --- | --- |
| Requirements | `AW-R-01…AW-R-27` (from revision v2) plus `AW-R-28` intake artefact, `AW-R-29` default report, `AW-R-30` offer key trace, `AW-R-31` normalization family, `AW-R-32` unauthorised deviation, `AW-R-33` trace matrix |
| Specification | `AW-R-24` pointer wording, `AW-R-25` one Part C and no new `R-A` item, `AW-R-26` re-pin pair with a never-skipped anchor, `AW-R-27` no undecided subject pinned; `F-SS-12…F-SS-18`; `F-SPEC-01` four amendments |
| Architecture | `ARCH-01…ARCH-10` (from v2), `ARCH-11` redaction source, `ARCH-12` broken `redact.safe` |
| Security | `SEC-PIN-1` consignment form, `SEC-PIN-2` no delivery-gate sentence, `SEC-PIN-3` dated expiry, `SEC-PIN-4` non-self-falsifying check, `SEC-PRE-1` pre-implementation findings, `SEC-ADV-1` advisory record, `SEC-WEB-1…6` |
| Data | `DBA-01…DBA-07`, with `DBA-07` corrected: SQLite JSON1 is used nowhere today, so the `json_valid` guard is created by this work |
| Design | `D-ACHAT-05…D-ACHAT-13` (v2) plus `D-ACHAT-14` every terminal state renders, `D-ACHAT-15` committed carriers, `D-ACHAT-16` no claimed rendered measurement |
| Engineering | `DEV-01…DEV-08` (v2) plus `F-DEV-01…F-DEV-05` |
| Verification | `TST-01…TST-11` (v2) plus `TST-12…TST-20` |
| Documentation | `DOC-05`/`06`/`08` (v2) plus `DOC-01…DOC-04`, `DOC-07`, `DOC-09`, `DOC-10`, and the register rows `REG-01…REG-10` |

Three caveats the gate must record. First, no test polices the new document's own discipline, so `I1` adds `tests/test_achat_web_spec.py` (`DOC-10`). Second, a blob pin detects movement, never adequacy, so the ITSO verdict is re-issued at the new blob. Third, `AW-R-12` (the entry point) is pinnable now only because rule 1 settles the mechanism; the deviation itself is acknowledged at approval.

**This boundary's gate verdict: WITHHELD.** `spec/` differs from the pinned blob (`5364a72a…`/3251 against `ef668c20…`/3237), `I1`'s amendment set has not landed, and the committed clause is not pinnable as written (`OD-1`). Per document: `spec/monitoring.spec` **GRANTED**; `spec/achat-web-cli.spec` **GRANTED as request scope only**; `spec/acpgen_and_monitor.spec` **WITHHELD**.

## 9. Role contributions

Nine seats, nine contributions, in the contributions file. None was unavailable; none concluded "no impact" except the data role, whose no-impact statement is a measured confirmation.

| Role | Contribution in this step |
| --- | --- |
| `team_lead` | Coordination frame, the `AS-1…AS-9` assignment sheet, the settled-item list, the rule-6 pre-check of `OD-1…OD-7` and of the four new requirement questions, nine material deltas `Δ-1…Δ-9`, four reconciliations `C-1…C-4`, and the ruling that `OD-2`/`OD-3` are approval acts rather than choices. |
| `spec_specialist` | The three-document gate verdict at the new blob, the exact re-pin triple, the demonstration that the committed clause is unpinnable as written, the parity measurement that holds only because the clause is keyword-free, seven new blocking findings, and the placement constraint that keeps `test_spec_truthup` green. |
| `itso` | The verdict re-issued and **withheld** at `5364a72a…`/3251, the six-part analysis of the clause as security governance (no owner, no reopen, no expiry, a third reservation carrier, a self-refuting check), the confirmation that the four `BLK-WEB-*` findings are pre-implementation, and the advisory record with three of six sources unreachable. |
| `architect` | The **final** base recommendation, pinning `1aaa4e2` with five conditions and the rejection of the port path on durability grounds; the confirmation of `ARCH-06` with the direct-import reading; `ARCH-11` correcting `D-11`'s redaction source; `ARCH-12` finding the broken `redact.safe` import. |
| `developer` | The re-pin proven to be one file with the exact values and the sequencing risk; `DEV-01`/`DEV-04` confirmed with line evidence; the coupling that forces `cli.py` into `I2a`; the measured cost floor per increment; the ownership collision over the pin constants. |
| `dba_dwh_specialist` | No impact, with evidence: the three commits touch no code, the schema and `USER_VERSION` are untouched, JSON1 is used nowhere (correcting `DBA-07`'s premise), and the consignment clause needs no persisted field for four stated reasons. |
| `analyst` | The intake gap as a blocking finding; four requirement questions (three auto, one split); the carrier audit that refuted or corrected five settled findings; the four miscited acceptance rows; six new blocking findings including the unasserted default report. |
| `tester` | The twenty-row closed set, twelve aimed corrections (four vacuous rows, two unfalsifiable controls, three wrong clauses, two self-referential controls), the measured skip composition, the note that `presentation.wrap` cannot satisfy its own check, and nine new blocking findings. |
| `documentalist` | The ten-row register with its eight cells and the "never cite a missing run row" rule; the exact correction-of-fact boundary for `docs/releases/v2.3.0.md` with its 65-hit sweep; the intake artefact shape; the per-increment documentation obligations; ten new blocking findings. |
| `product_designer` | **Required.** The artefact obligation survives but its carriers are unwritable today; the uncovered requirement that two failure statuses rendered no page; the two design gaps a byte digest cannot see; three new blocking findings and the ruling that design work starts inside `I4`. |

## 10. Required-role gaps and governance findings

1. **No seat is unavailable.** Nine seats delivered, plus two Project Lead turns. `product_designer` is required, not advisory.
2. **Two consultations must be repeated, not reused.** The ITSO verdict and the tester evidence must both be re-issued at the blob and the SHA that `I0` produces; today's positions cover neither.
3. **No consultation record existed for the plan step before this one.** `F-TL-03` stands as a limitation for revision v1; this revision closes the gap for its own pass with the contributions file.
4. **The intake clarification loop has no artefact** (`F-TL-14`, `AW-R-28`). It is the first production of `I0`'s branch work, before the re-pin.
5. **No ITSO verdict exists at the current blob**, and three of six advisory sources were unreachable, so no live closure can be approved; V1's fixture-only scope is unaffected.
6. **The delivery in flight is not accepted** (pass 5, `C-1`) and the branch is published with it. Purchase work must not join it (`D-27`, `C2`, `C3`).
7. **Two base defects are registered, not repaired**: `orchestration/views.py:249` (the unaccepted landing's `C-1`) and `achat/monitoring/redact.py:150` (an import of a module that does not exist). Their owners are named; neither is in this work's diff.
8. **Approval cannot be requested yet**, and not by revision alone. The order is fixed in §12: `I0` → the `OD-1` decision → the acknowledgements → `I1` → the gate at the new blob → a fresh ITSO verdict → then this plan goes to plan-review and approval.

## 11. Risks, debt and limits

| ID | Risk | Mitigation |
| --- | --- | --- |
| `R-1` | The tree is red and the gate withheld until `I0` and `I1` land | §12 fixes the order; nothing else starts before them |
| `R-2` | The clause stays unamended (`OD-1`(b)), so the gate cannot pass this run | Recorded as a reserved governance risk with an owner; `I1` writes around it and the gate stays `WITHHELD` |
| `R-3` | Fixtures diverge from real pages | One transport seam (`D-06`); `BLK-WEB-EGRESS` names the unverified part; `D-32` states provenance |
| `R-4` | The determinism claim is over-stated | `AC-03`, `DOC-06`: no ambient clock and no duration inside the artefact, the header date is an explicit input, the filename is not rendered; "same data and same date → same bytes" is the only claim, and no row claims a rendered measurement |
| `R-5` | The accepted TTY path is unverifiable here | `DEV-08`, `TST-20`: a skip is recorded as unverified; the refusal path is proven over a pipe |
| `DB-WEB-1` | No `ruff`, no `mypy`, no type annotations | Debt, deviation signed at `OD-5` |
| `DB-WEB-2` | **Retired**: sequential querying is replaced by parallel fetch (`D-31`) | Remaining debt: no per-domain throttle, no cart persistence, no retry, all on `BLK-WEB-EGRESS`/`-PAY` |
| `DB-WEB-3` | The offer set is one TEXT blob; per-offer rows need a migration | `schema_version` in the envelope, `json_valid` guard to be **created** (`DBA-07`), debt named |
| `DB-WEB-4` | Nothing tests the documentation index | Debt with a named owner (`documentalist`) and a reopen condition (the first task note that edits the index); `DOC-09` adds the planted-violation control |
| `DB-WEB-5` | `achat.monitoring.redact.safe` is unusable (`ARCH-12`), so a sibling consumer can fail at first call | `D-35` forbids calling it; the base defect is registered with the component owner and reopens at the first `achat/` change |

## 12. Next steps, in order

1. The operator answers `OD-1`, `OD-4`, `OD-6`, `OD-7` and `OD-8`; each answer is recorded here and in the register before any work starts.
2. `I0` on `task/achat-web-i0` cut from `1aaa4e2`: the intake artefact, then the re-pin triple in its own commit, `Ran 26 … OK` with 0 skipped, the suite back to `Ran 1419 … OK`, and the register rows `REG-01…REG-10` seeded.
3. `I1` writes `spec/achat-web.spec` with the rules of §8, its sibling discipline test, the keyword-free pointer and the pair; the gate is re-run **and** the ITSO verdict re-issued at the new blob; `OD-1` decides whether the authority is amended first. **This step is mandated by AGENTS.md ("Planning") and cannot be deferred to the approval.**
4. Plan review, then the reviewed plan is presented for approval at the pinned blob, with the acknowledgements of `OD-2`, `OD-3` and `OD-5`.
5. `I2a … I7` run in the order of §3 under the ownership of §4; tester and ITSO review the **same** synchronized commit and re-execute `AC-01…AC-20` from that SHA.
6. `I8` closes the documentation — guide, task notes, register, the `v2.3.0` correction of fact, `CHANGELOG` — then the integration procedure of AGENTS.md applies, with the version branch created only at the verified published commit.
