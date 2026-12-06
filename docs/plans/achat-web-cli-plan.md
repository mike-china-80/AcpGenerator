# Proposed plan — `achat` web-purchase CLI, V1

| Key | Value |
| --- | --- |
| Status | **Revision v2, produced by the plan-review step. NOT submitted for approval. Seven decisions are open (`OD-1`…`OD-7`, §6). Approval is barred twice: the specification gate is WITHHELD (§8), and AGENTS.md requires blocking findings pinned into the governing spec before the reviewed plan is submitted, which the read-only review step cannot do. The compliant path is the mandated action of §12: answer `OD-1`…`OD-7`, land `I1`, grant the gate, then present the plan for approval at the pinned blob.** |
| Request | [`spec/achat-web-cli.spec`](../spec/achat-web-cli.spec) — 186 lines, French, committed at `a22ac7b`, `sha256` `64d175dc…`. It is the operator's request and defines its scope. The reference it names, [`spec/monitoring.spec`](../spec/monitoring.spec) (`8140ed22…`, 127 lines), is delivered. |
| Worktree | `/mnt/c/DEV/AcpGenerator`, branch `task/acpgen-v2.3.0` at `9cbd867`, 21 commits ahead of `origin/task/acpgen-v2.3.0`. `origin/main` = `71d4fa8`; local `main` = `e199c13`. Every number below was measured in this worktree (§1). |
| Review record | [`achat-web-cli-review.md`](achat-web-cli-review.md) — the ten contributions of the plan-review step, with the rule bodies this plan cites. That file exists because the plan step's consultations were never recorded (`F-TL-03`). |
| Gate | The specification gate is **WITHHELD** at this boundary (§8). |
| Language | Generated content is English (`AGENTS.md`, "Language"). The French request stays byte-unchanged and is declared non-normative by the new live text (`D-10`). The conversation with the operator stays French. |

## 0. What revision v2 changes, and why

The plan-review step consulted all ten seats read-only, in two waves. The Project Lead **refused revision v1**; seven of its blocking findings were governance defects closable without touching an increment, and every one is closed or carried as an operator decision below.

| Revision v1 | Revision v2, and the finding that forced it |
| --- | --- |
| Increments cut from `origin/main` | That base carries **no** `achat/`, `tests/` or `acpgen/` (`71d4fa8`, 76 files). The base is now `OD-2`, and every acceptance check names a **commit SHA** (`F-TL-04`, `TST-02`, `DEV-03`). |
| The architect's entry-point hook "rejected" on a wrong ground | The hook is **withdrawn by the architect**, recommendation (a) is final, and the plan's stated ground is corrected (`ARCH-01`). The request-form deviation becomes `OD-3`. |
| `pyproject.toml` grant: "the script entry only" | Two hunks, one commit: the `achat-web` script key **and** `packages.find.include` `"achat_web*"` (`DEV-01`, `D-18`). |
| Ten seats consulted, contributions summarised in one row each | Ten seats, ten **re-derived** contribution records with finding bodies, in the review record (`F-TL-03`). |
| `AC-01…AC-12`, "a planted-violation control each" | `AC-01…AC-13` with a Control column; `AC-12` no longer passes vacuously (`TST-01`, `TST-09`). |
| `statut`, a refused confirmation and misuse all able to exit 2 | A closed exit-code table `0/1/2/3/4/130` (`TST-03`, `SEC-WEB-4`). |
| Redaction described as "before `json.dumps`" | Key-aware redaction on the object graph **plus** a code-only persisted envelope, because the shipped writer re-redacts the serialized result and corrupts it (`DBA-02`, `SEC-WEB-3`). |
| Design coverage asserted, not carried | Seven blocking design rules and an increment that produces the role's mandatory artefacts (`D-ACHAT-05…11`). |
| Deferrals listed in §2 and read as accepted | Each deferral is a time-bound reservation the operator must sign (`OD-6`, `F-TL-07`). |
| Request §13 stack silently replaced | Posed as `OD-5` (`F-TL-06`, `ACW-12`). |

## 1. Baseline, measured

| Measurement | Command | Result |
| --- | --- | --- |
| `HEAD` | `git rev-parse --short HEAD` | `9cbd867` |
| Base trees | `git ls-tree -r --name-only origin/main \| wc -l` | `origin/main` `71d4fa8`: 76 files, **no** `achat/`, `tests/`, `acpgen/`, `spec/acpgen_and_monitor.spec`; local `main` `e199c13` (3 ahead): same absence |
| Suite | `cd tests && ../.venv/Scripts/python.exe -B -m unittest discover -s . -p "test_*.py" -t .` | `Ran 1419 tests in 59.864s`, `FAILED (failures=1, skipped=11)` |
| The one failure | `tests/test_spec_blob_pin.py:384` | on-disk `5364a72a…`/3251 ≠ pinned `ef668c20…`/3237 — **the working tree only**; the committed blob at `HEAD` satisfies the pin |
| Authority | `sha256sum spec/*.spec && wc -l spec/*.spec` | authority `5364a72a…`/3251 on disk, `ef668c20…`/3237 committed; monitoring `8140ed22…`/127; request `64d175dc…`/186 |
| Interpreter | `.venv/Scripts/python.exe -V` | CPython 3.14.7 (request asks 3.11+) |
| Existing product | `wc -l achat/*.py achat/monitoring/*.py` | 3536 source lines, 15 files; 4538 test lines; eleven subcommands; no provider, HTTP client, extractor, offer model or renderer |
| Packaging | `pyproject.toml`, `tests/test_suite_size.py`, `tests/test_acpgen_packaging.py` | runtime `ruamel.yaml` only; extras exactly `["db","test"]`; include `["acpgen*","achat*"]`; six names refused as substrings; `MIN_TESTS = 55` is a floor |
| Enforced invariants | `tests/test_achat_static_scans.py`, `test_achat_layering.py`, `test_achat_token_surface.py` | under `achat/`: empty sets for network, process and **all third-party** imports; eleven subcommands; one read-write `sqlite3` writer; `achat bogus` → rc 2 |

The tree is red **before** this plan starts, for a reason the plan does not own (`OD-1`). `I0` cannot be skipped: request §14 depends on a suite that can go green.

## 2. Scope

**In V1.** Intention to structured criteria; a provider-chosen source list over recorded fixtures; normalization, canonical deduplication and top-N retention; technical-sheet extraction; integer note with justification; comparative ranking and a justified recommendation; accept-or-modify at gate 1 and a separate payment gate; a deterministic standalone HTML report; the `ACHAT_LLM_PROVIDER` switch over a recorded transport; a purchase execution persisted as a monitoring run; the design artefacts the product-designer profile requires.

**Out of V1, each a time-bound reservation the operator signs (`OD-6`).** Live egress and `robots.txt`/rate limiting/User-Agent (`BLK-WEB-EGRESS`, ITSO, closes at the L3 closure); real Mistral calls (`BLK-WEB-LLM`, ITSO); any live payment rail (`BLK-WEB-PAY`, ITSO + operator); browser rendering across four browsers (`BLK-WEB-RENDER`, tester, closes on the operator's manual check). GUI, MCP and multi-user surfaces: Won't (request §3). `ruff`/`mypy`: `OD-5`.

## 3. Increments

Each increment is a vertical slice: runnable, demoable, verifiable alone. Every branch is cut from the base chosen at `OD-2`; **the base must contain `achat/`, `tests/` and `spec/acpgen_and_monitor.spec`** (`D-19`).

| # | Increment | Owner | Depends on | Preview / how to try it | Expected result |
| --- | --- | --- | --- | --- | --- |
| `I0` | Green tree at a recorded pin | developer (mechanical) + `spec_specialist` (write) | `OD-1`, `OD-2` | `git status --porcelain` clean; full suite | `Ran N … OK`, 11 skips unchanged, constants equal the on-disk blob, and neither blob-pin test **skipped** |
| `I1` | The purchase component's live text, its rules, and the authority pointer | `spec_specialist` (+ `itso` redaction review) | `I0`, `OD-7` | `grep -c 'Component version' spec/achat-web.spec` → 1; the keyword/item equalities of §8 hold | `spec/achat-web.spec` carrying `AW-R`, `SEC-*`, `D-ACHAT-*`, `DBA-*`, `DEV-*`, `DOC-*` with checks; one keyword-free Part C pointer; re-pin table before/after; gate verdict naming three documents |
| `I2a` | The frozen contract: key set, types, `SCHEMA_VERSION`, run kind and nine step names, exit-code table | developer | `I1` | `grep` the constants; `test_web_contract` | `OFFER_FIELDS`, `JSON_KEYS`, `STEP_NAMES` (all matching `SAFE_COMPONENT`), `EXIT_*` |
| `I2b` | Offline dry-run skeleton over the whole §6 option surface | developer | `I2a` | `python -m achat_web "aspirateur robot silencieux pour 100m2" --budget 350 --dry-run --format json` | One JSON document, criteria plus a deterministic mock offer set, rc 0, one run record and no report |
| `I3` | Fixture sources, normalization, canonical dedup, top-N, visible degradation | developer | `I2b` | `--sources 3` over a fixture tree with one failing source and one duplicate pair | Deduplicated ranked set, one `WARNING:` naming the failed source, rc 0 |
| `I4` | Technical sheets, integer note, justification, ranking | developer | `I3` | Same command, `--format table` | Every retained offer carries `N/5`, five ASCII cells, a wrapped justification; ranked; justified recommendation |
| `I5` | Static report and the design record | developer, artefacts by `product_designer` | `I4` | `--rapport build/previews/<ts>.html`, then open via `file://` | One self-contained HTML file, inline CSS, zero external reference, `★`/`☆` per row, `N out of 5`, byte-identical re-render at two injected clocks, reading order and 320 px reflow as pinned; wireframes, demo, inventory rows and WCAG checklist committed |
| `I6a` | Gate 1: accept or modify the recommendation | developer + `itso` review | `I4` | Interactive run, default `N`, then picking rank 2 | Gate 1 gate defaults to `N`; the chosen offer is what gate 2 and the report carry |
| `I6b` | Gate 2 and the payment guard | developer + `itso` review | `I6a` | Same run declining gate 2 with `y`, `yes`, `PAY`, empty and EOF | Only the literal `pay` on a TTY passes; the recording adapter raises before any state write; declined = rc 3 |
| `I7` | Provider switch proof and run persistence | developer | `I6b` | `ACHAT_LLM_PROVIDER=mistral` with an injected transport; `achat show RUN STEP` | A second provider class with the same contract; one run of kind `achat-web`, nine steps, `dry_run` recorded; live calls fail closed with rc 1 |
| `I8` | Documentation and release record | `documentalist` (one writer per task note) | `I7`, `OD-4` | Read `docs/achat-web-cli.md`; run its quick start verbatim | Guide, task notes with pin tables, `CHANGELOG` entries per landing, `docs/releases/vX.Y.Z.md`, corrected `docs/achat-monitoring.md` |

Order: `I0 → I1 → I2a → I2b → I3 → I4 → {I5, I6a} → I6b → I7 → I8`. `I5` and `I6a` are the only genuinely parallel pair; `I5` is **not** independent of `I3` (`DEV-10`). The whole §6 option surface is parsed at `I2b`, so request §14's headline acceptance is demoable there, not at `I6`.

## 4. Ownership, base rule, concurrency

One branch per increment, cut from the `OD-2` base, one worktree each. No file has two writers.

| Writer | Owns |
| --- | --- |
| developer (`I2a`, `I2b`) | `achat_web/{__init__,__main__,errors,config,models,cli}.py`, `pyproject.toml` (**two** hunks: the `achat-web` script key and `"achat_web*"` in `packages.find.include`), `tests/test_web_contract.py`, `tests/test_web_cli.py` |
| developer (`I3`) | `achat_web/{fetch,sources,normalize}.py`, `tests/fixtures/web/**`, `tests/test_web_sources.py`, `tests/test_web_normalize.py` |
| developer (`I4`) | `achat_web/{extract,providers,rank,console}.py`, `tests/test_web_analysis.py` |
| developer (`I5`) | `achat_web/report.py`, `tests/fixtures/web/golden/**`, `tests/test_web_report.py` |
| developer (`I6a`, `I6b`) | `achat_web/actions.py`, `tests/test_web_guard.py` |
| developer (`I7`) | `achat_web/pipeline.py`, `tests/test_web_pipeline.py` |
| developer (scan) | `tests/test_web_static_scans.py` and its planted fixtures — a module no v1 row owned (`DEV-04`) |
| `spec_specialist` | `spec/**`, `tests/test_spec_blob_pin.py` constants, `tests/test_spec_truthup.py` constants if the item set moves |
| `product_designer` | `docs/design/achat-*.md`, `docs/design/demo-achat/**` |
| `documentalist` | `docs/tasks/*`, `docs/achat-web-cli.md`, `docs/achat-monitoring.md`, `docs/monitoring.md`, `docs/design/README.md`, `docs/README.md`, `README.md`, `CHANGELOG.md`, `docs/releases/*`, `tests/test_release_docs.py` (`DOC-F3`) |
| tester, ITSO, dba, analyst, architect, team_lead | review only; no writes |

Constraints that are not negotiable in a diff: `achat/` is byte-unchanged, no module under `achat/` may name or import `achat_web`, and `achat_web` may import only `achat.monitoring.{record,state,redact}` (`ARCH-06`). `achat/cli.py` is in no ownership row, so the eleven-verb equality is never edited. Each new test module inserts `REPO_ROOT` on `sys.path`; no shared venv re-install (`DEV-02`).

## 5. Decisions

| ID | Decision | Rationale, and who settled it |
| --- | --- | --- |
| `D-01` | `I0` precedes every other increment | `F-TL-01`, measured in §1 |
| `D-02` | A purchase execution is a run of kind `achat-web`, nine steps, written through the existing `record.Store`, no schema migration; step names match `state.SAFE_COMPONENT`; the persisted terminal payload is a **code-only envelope** (`schema_version`, `statut`, `motif_echec`, `dry_run`, `devise`, per-offer ids and integers, counts) | `DBA-01`, `DBA-02`, `DBA-07`; verified `state.SCHEMA` has no CHECK and `USER_VERSION = 1` survives |
| `D-03` | `note` is an integer 0–5; the request's `4.5` is withdrawn by its own "pas de 0,5" | `ACW-01`, `AW-R-01` |
| `D-04` | Money is integer cents; **one currency per run**, a second currency refused with rc 1 | `DBA-04`; ordering cents across currencies is not a total order |
| `D-05` | Ranking is the total order `(-score_milli, prix_cents, offre_id)` with `offre_id` **content-derived** from the dedup key, and a published `score_milli` formula; the model never supplies a score | `ARCH-02`, `ARCH-04`, `ACW-02` |
| `D-06` | V1 performs **no** network request. The purchase component is a sibling package with a second console script, `achat-web`, plus `python -m achat_web`. `urllib.request` is imported by exactly one module, referenced only inside a factory the CLI never instantiates; the scan predicate is an AST test on `urllib.request`, not on the top-level name; `webbrowser` stays forbidden | `ARCH-01` (architect's final recommendation, rule 1), `SEC-WEB-1`, `DEV-04`. The v1 ground ("the scan walks function bodies") was wrong and is withdrawn |
| `D-07` | No live payment adapter: a recording adapter raises `NotImplementedError`. Gate 2 reads the literal `pay` from a TTY, compared exactly; both confirmation fields are written by code only and discard inbound values; no argument, environment or config can satisfy it; no prompt names a payment instrument | `SEC-WEB-2`, `D-ACHAT-09`, `ACW-04` |
| `D-08` | The report defaults to `./rapport-<timestamp>.html`, the timestamp read at the CLI edge and never inside the renderer; `.achat-cli/reports/` stays uncreated; the artefact does not render its own filename. The header date required by request §8 is an **explicit input** to the render, so determinism means *same data and same date → same bytes*, and a different date changes only the header cell | `ACW-03`, `ACW-11`, `DBA-06`, `DOC-F6`, `DOC-06`, `DOC-08`, `DEV-07`; supersedes v1's "no date anywhere", which contradicted request §8 |
| `D-09` | Writable step status is exactly `pending|running|passed|failed`; `statut` and `motif_echec` live only in the terminal step's result JSON | `DBA-03`; `views.run_state` degrades an unknown word to `pending` |
| `D-10` | The purchase live text is a new English file `spec/achat-web.spec` with `Component version v1.0` and no `Version` row; the French request stays byte-unchanged and is declared non-normative by one sentence; the authority gains one keyword-free Part C pointer and no Part and no `R-A` item | `F-SS-01`, `F-SS-02`, `F-SS-11`, `DOC-05` |
| `D-11` | Redaction runs on the object graph before serialization, through the single key-aware implementation imported from `orchestration.transcripts`; per-offer titles, notes and justifications reach the transcript writer, never the serialized store payload; every written line parses as JSON after redaction | `SEC-WEB-3`, `DBA-02` — both halves were measured on the shipped code |
| `D-12` | A `spec/` write lands as a pair: the write, then `PINNED_COMMIT`, `AUTHORITY_SHA256`, `AUTHORITY_LINE_COUNT` naming a commit that exists and carries the new blob, plus the purchase document's own pair if `F-SPEC-01` is taken | `F-SS-03`, `F-SS-04`, `F-SS-05` |
| `D-13` | `ruff` and `mypy` are not added in V1; the gap is debt `DB-WEB-1` | `OD-5` records the deviation |
| `D-14` | Console carries `N/5` plus five ASCII cells; `★`/`☆` appear only in the report; one function produces both from the integer note; a float or an out-of-range note is refused, never clipped | `D-ACHAT-06`, `D-03` |
| `D-15` | `--yes` satisfies gate 1 only; `--dry-run` performs no cart or payment action and writes exactly one run record, marked `dry_run: true`, with `DRY RUN` bookending the console output and on stderr in JSON mode | `ACW-04`, `ACW-06`, `ARCH-05`, `DBA-05` |
| `D-16` | A failing source never aborts the run; healthy offers are retained and each failure named once; all sources failing is `echec/sources_down`, no matching offer is `echec/no_match`; **a run that reaches the analysis step writes its report** with `statut echec`; an unparseable price is rejected and counted, never defaulted | `ACW-08`, `ACW-16`, `SEC-WEB-5`; supersedes v1's "no report on failure", which deleted the only rendering of `statut final` |
| `D-17` | The exit-code table is closed and documented: `0` success or dry run, `1` run failure, `2` misuse, `3` confirmation refused, `4` uncertain run needing reconciliation, `130` interrupt. A refused confirmation never shares the usage code | `TST-03`, `SEC-WEB-4` |
| `D-18` | The purchase package lands with exactly two `pyproject.toml` hunks and no other packaging change; `test_acpgen_packaging` is not amended | `DEV-01`, `DEV-05` |
| `D-19` | The base of every increment contains `achat/`, `tests/` and `spec/acpgen_and_monitor.spec`, is named by commit SHA, and is chosen at `OD-2`; `origin/main` does not qualify today | `F-TL-04`, `TST-02`, `DEV-03` |
| `D-20` | The offer contract carries `delai_jours` and `avis` as nullable fields and the action names product, vendor and delivery mode; `--vendeur` filters after normalization and `--sources` defaults to 5 | `ACW-13`, `ACW-15`, `ACW-18` |
| `D-21` | The model is asked once per run for a source list and order from a closed allowlist the code enforces; an unknown source is dropped and `--sources N` truncates | `ACW-14` |
| `D-22` | `docs/design/achat-*.md` carries one `Derived from:` resolving to `## Part C — Programme monitoring` (measured to resolve to exactly one heading today) and no sixth `surface:` marker; `docs/design/demo-achat/**` carries its own locator | `DEV-06`, `D-ACHAT-11`, `F-SS-02`, `DOC-F8`; this is why no extra authority heading is required in V1 |
| `D-23` | Every rendered scalar is HTML-escaped before interpolation and a rendered `href` is emitted only after an `http`/`https` allowlist | `SEC-WEB-6`, `TST-04` |
| `D-24` | `OQ-4` of revision v1 is **auto-resolved to (a)** on `team_lead` rule 6 with the ITSO recommendation: the provider class exists and is selected by `ACHAT_LLM_PROVIDER`, exercised only over a recorded transport; live calls fail closed with rc 1 | `itso` (rule 2), `F-TL` pre-check |
| `D-25` | The run's phase (`dev`) and its source are recorded with the run and stated in every task note, and every reservation of §2 is registered against it with owner, reopen condition and expiry | `F-TL-07`, `team_lead` rule 8; v1 recorded no phase at all |
| `D-26` | A provider failure degrades exactly like a failing source (`echec/provider_error`, rc 1, the healthy work retained), and the clock-injection rule is scoped to `achat_web` only | `ARCH-08`, `ARCH-09`; retro-applying the clock rule to `achat/` would redden three existing modules |

## 6. Open — the operator decides

Rule-6 pre-check applied: a decision an active rule determines is not prompted, and is recorded here as `auto`. What follows are only the decisions no rule resolves.

| ID | Question | Choices | Recommended |
| --- | --- | --- | --- |
| `OD-1` | The working tree carries an uncommitted 14-line authority write (`Environment DEV` row plus a rule consigning post-implementation ITSO recommendations to the next release). It reddens `test_spec_blob_pin` today and it is a **security-governance clause**, not an environment row (`SEC-PIN-1`). | (a) land it, amended by `SEC-PIN-1` (only an explicitly classified, time-bound, owned consignment; a KEV or Critical/High finding can never be consigned), then re-pin, then re-issue the ITSO verdict at the new blob; (b) discard it — available only as an explicit deletion authorisation, since AGENTS.md requires one for content the agent did not write; (c) leave it and block `I0` | **(a)** |
| `OD-2` | The base of the increments. `origin/main` (`71d4fa8`) and local `main` (`e199c13`) carry no `achat/`, `tests/` or `acpgen/`, and AGENTS.md forbids guessing a base, so the default rule cannot be met today. | (a) cut from this branch's landing commit (`9cbd867`), carrying the unaccepted v2.3.0 landing as a recorded reservation; (b) publish and accept the v2.3.0 delivery to the default branch first, then cut from it; (c) cut from `main` and port the monitoring layer forward | **(b)** if the v2.3.0 refusal is closable now; **(a)** otherwise, with the reservation recorded |
| `OD-3` | The entry point departs from request §6, which pins `achat "<intention>"`. The architect's final recommendation is a separate `achat-web` script, because a top-level positional makes `achat bogus` indistinguishable from a purchase intention and deletes the misuse guarantee. | (a) authorise the deviation (`achat-web "<intention>"`, `python -m achat_web "<intention>"`) and record it as an `OQ` row in the live text; (b) require the request's literal form and accept the loss of the misuse contract; (c) add a twelfth `achat acheter` subcommand | **(a)** |
| `OD-4` | The version line this work opens. `docs/releases/v2.3.0.md` names one blob and one verdict; purchase content cannot belong to it, and the document is unpublished on the default branch. | (a) open `v2.4.0`; (b) amend `v2.3.0` (withdrawn: it would present a capability and a coverage the blob never had) | **(a)**, with the number re-decided if v2.3.0 never lands |
| `OD-5` | Request §13 names `typer`, `httpx`+`selectolax`, Playwright, `mistralai`, `pytest`+`respx`, `ruff` and `mypy`. None of them is adopted in V1: the suite forbids those imports and three are not hash-lockable, `respx` is a pytest plugin this suite cannot import, and neither linter is installed. | (a) approve the deviations, recorded in the live text as `adopted|replaced` rows with the measurement; (b) require one or more before approval (each needs a pin, a lock, advisory sources and an ITSO verdict) | **(a)** |
| `OD-6` | Four blocking items are deferred (`BLK-WEB-EGRESS`, `BLK-WEB-LLM`, `BLK-WEB-PAY`, `BLK-WEB-RENDER`). Request §11 requires `robots.txt`, rate limiting and an identifiable User-Agent, so V1 cannot claim §11 conformance. | (a) formally accept each as a time-bound reservation with owner, reopen condition and expiry; (b) withhold V1 until egress controls exist | **(a)** |
| `OD-7` | A purchase-spec amendment has no accountable owner: AGENTS.md names one for Part C only, so no role can be held to the third document and `I1` cannot issue a three-document verdict. | (a) authorise an AGENTS.md landing giving every component spec under `spec/` one accountable owner (developer for content, ITSO for security redaction, `spec_specialist` for the phase verdict); (b) rule the purchase text ownerless and let the verdict cover two documents | **(a)** |

Two things revision v1 put here are **not** operator questions, and are carried as mandated actions instead: the pin-before-submission sequencing of AGENTS.md ("Planning"), which the gate of §8 enforces and §12 step 3 executes, and the request §2/§5.5 fields `délai`, `avis` and `mode de livraison`, which the request itself resolves and `D-20` decides.

## 7. Acceptance checks

Every check is executable offline and pairs with a control that proves it can fail. Full bodies, commands and control fixtures are in the review record §2.7.

| ID | Request clause | Check | Expected | Control |
| --- | --- | --- | --- | --- |
| `AC-01` | 14.1 | `python -m achat_web "<intent>" --budget 350 --dry-run --format json`, no `MISTRAL_API_KEY`, `socket.socket`/`HTTPConnection` patched to raise | rc 0, ≥ 1 offer, 0 socket constructions | fixture transport calling `urlopen` → rc 1 |
| `AC-02` | 14.2, 10 | per offer `type(note) is int`, `0 ≤ note ≤ 5`, justification non-empty after `strip()`, provider calls = offer ids as a multiset | equality both ways | provider returns `4.5`, `""`, `True`, `6` → rc 1, `motif_echec=invalid_model_output`, no report |
| `AC-03` | 14.3, 8 | two renders with the **same** data and the **same** injected date → digest equality; a third render one year later differs **only** inside the dated header cell; no `<link`, `<script`, `@import`, `url(`, `src=`; every `href` matches `^https?://`; `★`+`☆` = 5 per cell; `aria-hidden` plus the visible words `N out of 5`; hostile title, vendor and `javascript:` url | byte-identical for equal inputs, zero external references, no raw markup, no duration or elapsed value anywhere | unescaped-render fixture fails; an ambient `now()` in the renderer changes a non-header byte |
| `AC-04` | 14.4 | crafted tie set, repeated and shuffled | order equals `(-score_milli, prix_cents, offre_id)`; `recommandation.offre_id` is rank 1 with a non-empty justification | reversed expected order fails |
| `AC-05` | 14.5, 11 | spy adapter: `--dry-run`; `--yes` alone; gate 2 fed `y`, empty, EOF; then the literal `pay`; a provider payload carrying `confirmation_paiement: true` | 0 calls with rc 0/0/3/3/3, both fields `false`; 1 call raising `NotImplementedError` only after `pay` | forced `confirmation_paiement=True` reaches the spy |
| `AC-06` | 14.6, 9 | same argv, only `ACHAT_LLM_PROVIDER` differing | provider class changes, criteria and offers identical, working tree unchanged modulo pre-existing entries | divergent-output provider fails |
| `AC-07` | 6, 10 | `--format json` key equality against `JSON_KEYS`; `--format table` lines ≤ 80, a 200-character justification wrapping over ≥ 3 lines with a shared text column, ASCII for the application's own text | equality both ways; no console frame on stdout in JSON mode | extra key, missing key, one-line justification |
| `AC-08` | 7.3–4 | one fixture source raising, one malformed, one healthy; then all failing | rc 0, one `WARNING:` naming the failed source, healthy offers retained and the report carrying `statut echec`; all-failing → rc 1 `sources_down` | healthy-only → rc 0 and no `WARNING:` |
| `AC-09` | 7.7–8 | gate 1 accepts the default `N` and allows picking rank 2; gate 2 refuses everything but the literal `pay`; parsed option-set equality; exit-code table | declined = rc 3; no `--pay` flag exists by equality; all six codes distinct | a numeric collision between codes reddens |
| `AC-10` | 8, 11 | sentinel secrets in the intention, a URL and a nested key; the scan covers the state root **including `.achat-cli/transcripts/`**, the report, stdout and any traceback | zero sentinel hits everywhere; `***REDACTED***` present; every written line parses as JSON | unredacted fixture fails; a payload written through the unredacted `transcripts.update_line` path reddens (`OBS-2`) |
| `AC-11` | 7.9 | `achat status RUN` and `achat show RUN STEP` after a purchase run | `kind = achat-web`, step names equal the literal nine, `statut` only in the terminal result, `dry_run` and `phase` recorded, fetched URLs and the recommendation decision traced, no business word in the step-status column, schema object set and `user_version` unchanged | step status `recommande` maps to `pending`; an untraced run reddens (`ACW-19`) |
| `AC-12` | 12 | AST scan over `achat_web`: **file-set equality**, network imports = exactly `{fetch.py}`, third-party set empty, `urlopen`/`build_opener` in exactly one module and function | equalities hold and are non-vacuous | one planted violation per family, including a second `urllib.request` importer |
| `AC-13` | 11 | patch the transport factory to raise, then to record; full dry run | rc 0 with zero instantiations | unpatched live path raises or returns rc 1 |

Governance checks this work disturbs, with the amendment each needs: `test_suite_size` (the derived allowlist gains `achat_web`; `MIN_TESTS` stays a floor and is never raised), `test_runner_parity` (new modules collect identically under both runners), `test_spec_blob_pin` (`I0`, then the purchase pair if taken), `test_spec_truthup` (only if the authority's item set moves), `test_design_checklist` (one `Derived from:` per new page, no sixth marker), `test_release_docs` (the `v2.3.0` literal, at `OD-4`), `test_achat_exitcodes` (the new code). **No amendment** to `test_acpgen_packaging`, and none to `test_achat_static_scans`, `test_achat_layering` or `test_achat_token_surface` beyond their own new siblings.

## 8. The rules `I1` must pin, and the gate

The live text pins these, each with an RFC 2119 keyword, a stable ID and a `*Check:*`. Bodies are in the review record; this table is the pin list.

| Group | IDs |
| --- | --- |
| Requirements | `AW-R-01` note scale, `AW-R-02` code-computed score and formula, `AW-R-03` total ranking order, `AW-R-04` integer money and one currency, `AW-R-05` clock injection, `AW-R-06` `--yes` never authorising payment, `AW-R-07` status transitions and `motif_echec`, `AW-R-08` status out of the step column, `AW-R-09` dry-run scope, `AW-R-10` JSON contract, `AW-R-11` degradation, `AW-R-12` entry point, `AW-R-13` run persistence, `AW-R-14` report default and suppression, `AW-R-15` one-module `urllib.request` allowance, `AW-R-16` no purchase from unvalidated output, `AW-R-17` environment-selected provider, `AW-R-18` fixtures-only egress, `AW-R-19` no live payment adapter, `AW-R-20` environment-only secrets, `AW-R-21` key-aware redaction, `AW-R-22` self-contained byte-deterministic report, `AW-R-23` console/report note rendering |
| Specification | `AW-R-24` pointer wording (no `removed`, `legacy`, `superseded`, `informational`, `acheter`), `AW-R-25` one Part C and no new `R-A` item, `AW-R-26` re-pin pair and never-skipped anchor, `AW-R-27` no undecided subject pinned as a rule, `F-SPEC-01` the purchase document's own blob pair (four amendments, not one) |
| Architecture | `ARCH-01` entry point and no `achat_web` reference under `achat/`, `ARCH-02` key set and `SCHEMA_VERSION`, `ARCH-03` canonicalization, `ARCH-04` content-derived `offre_id`, `ARCH-05` one run record per run, `ARCH-06` writer boundary, `ARCH-08` a provider failure degrades like a source, `ARCH-09` the clock rule is scoped to `achat_web`; `ARCH-10` is realised by the `I2a`/`I2b` split |
| Security | `SEC-PIN-1` post-verdict consignment, `SEC-WEB-1` no network in V1, `SEC-WEB-2` gate 2, `SEC-WEB-3` redaction order, `SEC-WEB-4` exit-code table, `SEC-WEB-5` no invented values and URL-safe warnings, `SEC-WEB-6` escaping and scheme allowlist |
| Data | `DBA-01` step-name constraint, `DBA-02` code-only envelope, `DBA-03` four-word step status, `DBA-04` one currency, `DBA-05` `dry_run` discriminator, `DBA-06` no untracked root artefact, `DBA-07` `schema_version` and `json_valid` |
| Design | `D-ACHAT-05` wrapping, `D-ACHAT-06` one note function, `D-ACHAT-07` accessible star run, `D-ACHAT-08` no colour-only state, `D-ACHAT-09` distinguishable gates, `D-ACHAT-10` reading order and reflow, `D-ACHAT-11` mandatory artefacts; advisory `D-ACHAT-12`, and `D-ACHAT-13` as an `OQ` row of the live text, because the console/HTML star split departs from request §7.5–7.6 |
| Engineering | `DEV-01` two packaging hunks, `DEV-02` import seam, `DEV-03` the base carries `achat/` and `tests/`, `DEV-04` AST predicate, `DEV-05` floor-versus-equality amendment types, `DEV-06` design-page locator, `DEV-07` filename not rendered, `DEV-08` a skip is unverified |
| Documentation | `DOC-05` one live text, `DOC-06` no ambient clock and no duration inside the artefact, `DOC-08` one stated report home |

Three structural caveats the gate must record. First, no test polices the new document's own discipline (one ID, one keyword, one check per rule), so `I1` adds a sibling test, as `spec/monitoring.spec` has. Second, a blob pin detects movement, never adequacy, so the ITSO verdict must be re-issued at the new blob. Third, `AW-R-12` (the entry point) is pinned only after `OD-3` is answered: until then it is an `OQ` row, per `AW-R-27` and `F-SS-06`. `AW-R-17` is pinnable now, because `D-24` settles the provider question.

**This boundary's gate verdict: WITHHELD.** `spec/` differs from the pinned blob (`5364a72a…`/3251 on disk against `ef668c20…`/3237), the amendment set of `I1` has not landed, and no role yet owns the third document. The phase proceeds only through `OD-7` and the mandated pin of §12 step 3.

## 9. Role contributions

Ten seats, ten contributions, in the review record. No role was unavailable and none had no impact; `product_designer` is **required**, not optional.

| Role | Contribution in this step |
| --- | --- |
| `team_lead` | Coordination frame and the v1 **refusal**; nine governance findings, seven blocking; the rule-6 pre-check that auto-resolves `OQ-4`, prunes `OQ-3`(b), restricts `OQ-1`(b) to an explicit deletion authorisation and removes `OQ-2` from the operator's list; the assignment sheet this thread dispatched; and the measured finding that the planned base carries none of the work's dependencies. |
| `analyst` | Nineteen findings with bodies; twelve confirm or amend the v1 decisions, seven are new coverage gaps, of which `ACW-13` (delivery time, reviews, delivery mode) and `ACW-14` (source planning) were invisible in v1; the increment reordering now in §3. |
| `architect` | Withdrew its own earlier recommendation and **corrected the ground** on which the plan had rejected it; final entry-point recommendation and the deviation it costs; the canonical dedup rule, the content-derived identifier, the pinned key set, the writer boundary, and the eight-increment reordering. |
| `dba_dwh_specialist` | No RDV, `CDC_view`, GoldenGate, `acpgen` or Oracle impact, verified; the state-layer findings that changed `D-02`, `D-04`, `D-09`, `D-11` and `D-15`, including the measured JSON corruption in the shipped writer. |
| `itso` | Advisory consultation with feed and UTC stamp; two sources still unreachable, so no live closure; the `SEC-PIN-1` reading that turned `OD-1` into a governance question; the egress, gate, redaction, exit-code, degradation and escaping rules; and the ruling that the provider question is auto-resolved to (a) and must not be put to the operator (`D-24`). |
| `developer` | Ten measured findings, six blocking: the two packaging hunks, the import seam, the base, the inexpressible `urllib` pin, the corrected amendment types, the design-page locator dependency; the estimate corrected from 0.88 to the repository's measured 1.28 test lines per source line. |
| `tester` | Eleven findings, ten blocking; the finding that `AC-12` passed vacuously on an unimplemented tree; the 80-column check shown to pass wrongly; the closed exit-code table; and the amended `AC-01…AC-13` table with one control per row, superseding the unrecorded `RW-01…06`. |
| `documentalist` | Eight findings, six blocking; the release decision and the reason a released document cannot gain a capability; the four unowned carriers; the per-increment documentation obligation; and re-derived bodies for `DOC-05`, `DOC-06`, `DOC-08`. |
| `product_designer` | Required: a terminal dialogue with two safety gates **and** a visual deliverable. Established that the recorded contribution over-claimed — reading order, reflow, WCAG and colour-independence were in no decision and no check — and supplied the seven blocking design rules and the artefact increment, plus the corrected `test_design_checklist` obligations. |
| `spec_specialist` | Eleven findings, eight blocking: the pointer wording that reddens today, the 14-keyword/14-item parity, the exact constant set, the silent skip failure mode, the four amendments `F-SPEC-01` really needs, the two rules that must stay `OQ` rows, and the ownership gap that blocks `I1`. |

## 10. Required-role gaps and governance findings

1. **No consultation record from the plan step.** Closed for the review step by the review record; unrecoverable for the plan step, where `RW-01…06`, `IT-S1…S8`, `G-1…G-7` and `F-SPEC-02/03` still have no body. `F-TL-03` stands as a limitation, not as an open action.
2. **No accountable owner for a purchase-spec amendment** (`OD-7`). Blocks `I1`'s three-document verdict.
3. **No ITSO verdict at the current blob.** The standing verdict was granted at `ef668c20…`/3237 for nine enumerated locators of two documents; it covers neither the uncommitted clause nor any purchase security clause. A new verdict, scoped to three documents and naming sha256 plus line count, is owed (`OD-1`, `I1`).
4. **Two mandatory advisory sources unreachable.** Per `agents/itso.md` §1 an unconsulted source is not a clean source, so no live closure can be approved; V1's fixture-only scope is unaffected.
5. **The design gate cannot be met yet.** No increment produced the role's mandatory artefacts before this revision; `I5` now does, and design approval is withheld until they exist.
6. **The delivery in flight is not accepted** (`a257188`, fifth-pass review, NOT ACCEPTED) and the branch is 21 commits ahead of its remote. Purchase work must not join it silently (`OD-2`).
7. **No role is missing.** Ten seats, ten contributions.

## 11. Risks, debt and limits

| ID | Risk | Mitigation |
| --- | --- | --- |
| `R-1` | `OD-1` unresolved leaves the suite red and `I0` blocked | First action of §12; nothing else starts before it |
| `R-2` | `OD-2` unresolved leaves every increment unfounded | §3 names the base as a precondition; no work starts on a guessed base |
| `R-3` | Fixtures diverge from real pages | The transport is one seam (`D-06`); `BLK-WEB-EGRESS` names the unverified part |
| `R-4` | The determinism claim is over-stated | `DOC-06` and `AC-03`: no ambient clock read and no duration inside the artefact, the header date is an explicit input, the filename is not rendered; "same data and same date → same bytes" is the only claim |
| `R-5` | The accepted TTY path is unverifiable here | `DEV-08`: a skip is recorded as unverified; the refusal path is proven over a pipe |
| `DB-WEB-1` | No `ruff`, no `mypy`, no type annotations | Debt, with the deviation recorded at `OD-5` |
| `DB-WEB-2` | No retry, no per-domain throttle, no cart persistence, sources queried sequentially in V1 (`ACW-17`) | Debt on `BLK-WEB-EGRESS` and `BLK-WEB-PAY`; the sequential choice is stated in the live text, never implied |
| `DB-WEB-3` | The offer set is one TEXT blob; per-offer rows need a migration | `schema_version` in the envelope, `json_valid` guard, debt named |
| `DB-WEB-4` | Nothing tests the documentation index (`DOC-F7`): `docs/README.md` already omits `docs/achat-monitoring.md` and `docs/design/` | Debt with a named owner (`documentalist`) and a reopen condition (the first task note that edits the index); an index test with a planted violation is the closing evidence |

## 12. Next steps, in order

1. The operator answers `OD-1`…`OD-7`; each answer is recorded here before any work starts.
2. `I0` lands on its own branch from the base chosen at `OD-2`: the authority write per `OD-1`, the `SEC-PIN-1` amendment, the re-pin pair, `Ran N … OK`, no skipped anchor.
3. `OD-7` lands the ownership sentence; `I1` writes the live text with the rules of §8, adds its sibling test, and passes the gate at the new blob. The verdict names three documents, their sha256 and line count, and `GRANTED|WITHHELD` per document. **This step is mandated by AGENTS.md ("Planning") and cannot be deferred to the approval: until it passes, the plan is not submittable.**
4. The reviewed plan is presented for approval at the pinned blob.
5. `I2a` … `I7` run in the order of §3 under the ownership of §4; tester and ITSO review the **same** synchronized commit and re-execute `AC-01…AC-13` from that SHA.
6. `I8` closes the documentation, then the integration procedure of AGENTS.md applies, with the version branch created only at the verified published commit.
