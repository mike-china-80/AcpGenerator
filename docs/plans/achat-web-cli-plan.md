# Proposed plan — `achat` web-purchase CLI, V1

| Key | Value |
| --- | --- |
| Status | **Proposed plan, revision v1 — awaiting the operator's approval.** Nothing here is authorised or started. Four decisions are open and marked `OQ-1`…`OQ-4` (§5.2); every other clause is decided by this plan under the repository rules. |
| Request | [`spec/achat-web-cli.spec`](../spec/achat-web-cli.spec) (186 lines, French, committed at `a22ac7b`; `sha256` `64d175dc…`). It is the operator's request and defines its own scope. The reference it names, [`spec/monitoring.spec`](../spec/monitoring.spec) (`8140ed22…`, 127 lines), is already delivered. |
| Worktree | `/mnt/c/DEV/AcpGenerator`, branch `task/acpgen-v2.3.0` at `a257188`, ahead 20 commits of `origin/task/acpgen-v2.3.0`; `origin/main` = `71d4fa8`. Every measurement below is mine, taken in this worktree (§1). |
| Baseline | Authority pin: `PINNED_COMMIT` `5ce5d71`, `AUTHORITY_SHA256` `ef668c20…`, `AUTHORITY_LINE_COUNT` 3237. Measured on disk: `5364a72a…`, **3251 lines**. Suite: **`Ran 1419 tests … FAILED (failures=1, skipped=11)`**, the single failure being `test_spec_blob_pin`. The working tree carries the uncommitted 14-line authority write that causes it (`OQ-1`). |
| Prepared by | Primary thread, dispatching **one read-only generic child per role**, each given its role id, the worktree, the exact `agents/<id>.md` path and the order to read `AGENTS.md` first. **Ten seats consulted, none unavailable**: wave 1 `team_lead`, `analyst`, `architect`, `product_designer`; wave 2, focused by wave 1, `itso`, `dba_dwh_specialist`, `developer`; wave 3, focused by waves 1–2, `tester`, `documentalist`, `spec_specialist`. Contributions are registered in §8. Nested delegation is unavailable in this client, so the Project Lead's assignment sheet was dispatched from this thread. |
| Gate | The specification gate (`agents/team_lead.md` rule 11) runs on the amended `spec/` at `I1` before any code lands; the ITSO verdict does not carry over to a new blob (AGENTS.md, blob pin). |
| Language | Everything this plan generates is English (AGENTS.md, "Language"). The French request file stays byte-unchanged; the normative text generated for it is English (`D-10`). The conversation with the operator stays French. |

## 0. What this plan proposes

Deliver the V1 web-purchase CLI of the request on top of the monitoring layer already shipped in `achat/` (3536 lines, eleven subcommands, stdlib-only, network-free), in **eight increments** that a person can run at each step, with **no API key, no network egress and no live payment adapter in V1**. The purchase engine is a new sibling package in the same distribution; `achat/` is not modified, so every invariant the existing suite enforces by set equality stays intact.

The four things that must be settled before it runs are listed in §5.2. Everything else is decided, with the specialist contribution that decided it named in §8.

## 1. Baseline, measured in this worktree

| Measurement | Command | Result |
| --- | --- | --- |
| `HEAD` | `git rev-parse --short HEAD` | `a257188` |
| Suite | `cd tests && ../.venv/Scripts/python.exe -B -m unittest discover -s . -p "test_*.py" -t .` | `Ran 1419 tests in 59.440s`, `FAILED (failures=1, skipped=11)` |
| The one failure | `tests/test_spec_blob_pin.py:384` | on-disk `5364a72a…` ≠ pinned `ef668c20…`; on-disk 3251 lines ≠ pinned 3237 |
| Authority | `sha256sum spec/acpgen_and_monitor.spec && wc -l spec/*` | `5364a72a…` / 3251; monitoring `8140ed22…` / 127; request `64d175dc…` / 186 |
| Interpreter | `.venv/Scripts/python.exe -V` | CPython 3.14.7 (the request asks for 3.11+) |
| Existing product | `wc -l achat/*.py achat/monitoring/*.py` | 3536 lines; no provider, no HTTP client, no extractor, no offer model, no report renderer |
| Dependencies | `pyproject.toml`, `tests/test_acpgen_packaging.py` | runtime `ruamel.yaml` only; extras pinned to exactly `["db","test"]`; `typer`, `pydantic`, `jinja2`, `prompt-toolkit`, `questionary`, `inquirerpy` refused as substrings |
| Enforced invariants | `tests/test_achat_static_scans.py`, `tests/test_achat_layering.py` | under `achat/`: **set equality** against the empty set for network imports (`socket`, `socketserver`, `http`, `ssl`, `urllib`, `webbrowser`), for process imports and for **every third-party import**; exactly eleven subcommands; one read-write `sqlite3` writer |

The tree is therefore **red before this plan starts**, for a reason (`OQ-1`) that this plan does not own. `I0` cannot be skipped: the request's own `§14` acceptance depends on a suite that can go green.

## 2. Scope

**In V1.** Intention to structured criteria; parallel source queries over recorded fixtures; normalization and deduplication; technical-sheet extraction; integer note with justification; comparative ranking and a justified recommendation; two distinct human confirmations; a deterministic standalone HTML report; the `ACHAT_LLM_PROVIDER` switch; a purchase execution persisted as a monitoring run.

**Out of V1, named with its owner and its closing evidence.** Live egress and `robots.txt`/rate limiting (`BLK-WEB-EGRESS`, ITSO, closes at the L3 closure); real Mistral calls (`BLK-WEB-LLM`, ITSO); any live payment rail and adapter (`BLK-WEB-PAY`, ITSO + operator); browser rendering of the report across the four browsers (`BLK-WEB-RENDER`, tester, closes on the operator's manual check); GUI, MCP and multi-user surfaces (request §3, Won't); `ruff`/`mypy` (request §13 names them; neither is installed or configured here, `D-13`).

## 3. Increments

Each increment is a vertical slice: runnable, demoable, and verifiable on its own. Owners are roles; the file ownership that makes parallel work safe is §4.

| # | Increment | Owner | Depends on | Preview / how to try it | Expected result | Known limits |
| --- | --- | --- | --- | --- | --- | --- |
| `I0` | Green tree at a recorded pin | developer (mechanical) + `spec_specialist` (write) | `OQ-1` | `git status --porcelain` empty; suite run | `Ran N … OK`, 11 skips unchanged, pin constants equal the on-disk blob | Spends two commits; the ITSO verdict is void at the new blob until re-issued |
| `I1` | The purchase component's live text and the authority pointer | `spec_specialist` | `I0` | `grep -c 'Component version' spec/achat-web.spec` → 1; `grep -c '^| *Version' spec/*` → 1 | New English live text with `Component version v1.0`; Part C pointer; re-pin table before/after | The request file stays French and non-normative (`D-10`) |
| `I2` | Offline dry-run skeleton with a frozen data contract | developer | `I1` | `python -m achat_web "aspirateur robot silencieux pour 100m2" --budget 350 --dry-run --format json` | One JSON document with criteria and a deterministic mock offer set; rc 0; no file written | Mock criteria only; no sources, no note, no report |
| `I3` | Fixture sources, normalization, deduplication, visible degradation | developer | `I2` | `--sources 3` over a fixture tree with one failing source | Deduplicated offer set; one `WARNING:` naming the failed source; rc 0 | Fixture transport only; no live fetch |
| `I4` | Technical sheets, integer note, justification, ranking | developer | `I3` | Same command, `--format table` | Every retained offer carries `N/5`, five ASCII cells and a wrapped justification; ranked order; justified recommendation | Note is integer 0–5 only (`D-03`) |
| `I5` | Static report | developer, design review by `product_designer` | `I2` (contract), `I4` | `--rapport rapport.html`, then open it via `file://` | One self-contained HTML file, inline CSS, zero external reference, ★/☆ per row, byte-identical re-render | Browser rendering unverified in automation (`BLK-WEB-RENDER`) |
| `I6` | Cart, two confirmations, payment guard | developer + `itso` review | `I4` | Interactive run, then the same run declining gate 2 | Gate 1 defaults to `N`; gate 2 needs the typed word `pay`; no payment adapter is ever called | No live purchase path (`D-07`) |
| `I7` | Provider switch proof and run persistence | developer | `I6` | `ACHAT_LLM_PROVIDER=mistral` with an injected transport; `achat status RUN` | A second provider class with the same contract; one run of kind `achat-web` with nine steps | A live call fails closed until the L3 closure |
| `I8` | Documentation and release record | `documentalist` (+ one writer per task note) | `I7` | Read `docs/achat-web-cli.md`; run its quick start verbatim | Guide, task note with the pin table, `CHANGELOG` entry, release document | Cost per model is reported, currency cost is not claimed |

`I3` and `I5` are independent once `I2` freezes the contract and may run concurrently. `I4` follows `I3`; `I6` follows `I4`; `I7` and `I8` are serial.

## 4. Ownership, branch rule, concurrency

Each increment is its own task branch `task/achat-web-<n>` cut from **`origin/main`**, never from `task/acpgen-v2.3.0` (which carries an unaccepted landing, `team_lead` `G-4`), each in its own worktree. Disjoint file ownership:

| Writer | Owns |
| --- | --- |
| developer (`I2`) | `achat_web/{__init__,__main__,errors,config,models,cli}.py`, `pyproject.toml` (the script entry only), `tests/test_web_cli.py` |
| developer (`I3`) | `achat_web/{fetch,sources,normalize}.py`, `tests/fixtures/web/**`, `tests/test_web_sources.py`, `tests/test_web_normalize.py` |
| developer (`I4`) | `achat_web/{extract,providers,rank,console}.py`, `tests/test_web_analysis.py` |
| developer (`I5`) | `achat_web/report.py`, `tests/fixtures/web/golden/**`, `tests/test_web_report.py` |
| developer (`I6`) | `achat_web/actions.py`, `tests/test_web_guard.py` |
| developer (`I7`) | `achat_web/pipeline.py`, `tests/test_web_pipeline.py` |
| `spec_specialist` | `spec/**`, `tests/test_spec_blob_pin.py` constants |
| `product_designer` | `docs/design/achat-*.md`, `docs/design/demo-achat/**` |
| `documentalist` | `docs/tasks/*`, `docs/achat-web-cli.md`, `docs/README.md`, `README.md`, `CHANGELOG.md`, `docs/releases/*` |
| tester, ITSO | review only; no writes |

No two writers touch one file. `achat/cli.py` is **not** in any ownership row: the purchase entry point is a new console script, so the eleven-verb equality is never edited.

## 5. Decisions

### 5.1 Decided by this plan

| ID | Decision | Rationale, and who settled it |
| --- | --- | --- |
| `D-01` | Baseline first: `I0` is a precondition of every other increment | `team_lead` `G-1`; measured in §1 |
| `D-02` | A purchase execution is a monitoring run of kind `achat-web` with nine steps, written through the existing `record.Store`, with **no schema migration** | `dba_dwh_specialist` `DBI-01`: the shipped schema has no CHECK and no enum; `attempts.result` carries the offer set. Keeps `USER_VERSION = 1` and the pinned column set |
| `D-03` | `note` is an **integer 0–5**; the request's `4.5` example is withdrawn by its own "pas de 0,5" clause | `analyst` `ACW-01`, `itso` §2, `spec_specialist` `AW-R-01` |
| `D-04` | Money is integer cents (`prix_cents`), never a float; currency is an ISO code beside it | `dba_dwh_specialist` `DBI-04` |
| `D-05` | `score` is computed by code as `score_milli` 0–1000; ranking is the total order `(-score_milli, prix_cents, offre_id)` | `analyst` `ACW-02`: the request leaves `score` undefined, and a model-supplied score would let untrusted output order the list |
| `D-06` | V1 is **standard library only**: exactly one module (`achat_web/fetch.py`) may import `urllib.request`, and a new scan pins that module and keeps the empty-set invariants everywhere else | `developer` §2 (`respx` is a pytest plugin this suite cannot import; `mistralai` drags `pydantic`; `playwright` is not hash-lockable), `itso` `IT-S1`/`IT-S3` |
| `D-07` | **No live payment adapter**: a recording adapter raises `NotImplementedError`; gate 2 requires the typed word `pay` on a TTY and no flag can satisfy it | `itso` `IT-S7`, `product_designer` `D-ACHAT-03`/`04` |
| `D-08` | The report defaults to `./rapport-<timestamp>.html` (request §6); the timestamp comes from the injected clock at the CLI edge, never inside the renderer; `.achat-cli/reports/` stays unused | Reconciles `ACW-11`, `DBI-07`, `DOC-08`: request §6 is the only clause that states a default, `docs/achat-monitoring.md` records `.achat-cli/reports/` as a reserved name that the monitoring layer neither creates nor reads, and `.gitignore:17` already ignores `rapport-*.html` |
| `D-09` | `statut` (`recommande\|confirme\|commande\|echec`) and `motif_echec` live in the step result JSON, never in a step-status column | `dba_dwh_specialist` `DBI-02`: `views.run_state` maps an unknown word to `pending`, which would show a permanently unfinished run |
| `D-10` | The live text of the purchase component is a **new English file** (`spec/achat-web.spec`, `Component version v1.0`); the French request stays byte-unchanged and is declared non-normative from the new file; the authority keeps exactly one `Version` row and gains one keyword-free Part C pointer sentence | `spec_specialist` §1–2, `documentalist` `DOC-05`, against `test_spec_authority`, `test_spec_truthup` and the `R-A-01..14` set |
| `D-11` | Redaction is **key-aware and runs before `json.dumps`**; text redaction of an already-serialized payload is not sufficient | `dba_dwh_specialist` `DBI-05`, measured: today's `redact_text` on a JSON payload both breaks the JSON and leaves the key |
| `D-12` | A spec write lands as a **pair**: the write, then the constants (`AUTHORITY_SHA256`, `AUTHORITY_LINE_COUNT`, `PINNED_COMMIT`, plus the new purchase constants) | `spec_specialist` §2: a commit cannot compute its own hash; `test_the_pinned_commit_carries_the_pinned_authority_blob` forces the second commit |
| `D-13` | `ruff` and `mypy` (request §13) are **not** added in V1; house style is followed and the gap is recorded as debt `DB-WEB-1` | `developer` §3: neither is installed nor configured, and adding them is a pin plus an advisory row |
| `D-14` | Console output carries `N/5` plus five ASCII cells; the ★/☆ glyphs appear **only in the HTML report**. The rule binds the application's own literal text, not offer titles, which pass through the existing printable filter | `product_designer` `D-ACHAT-01`/`02`, `architect` §5, refined here so a scraped `é` cannot fail the rule |
| `D-15` | `--yes` satisfies gate 1 only; `--dry-run` suppresses cart, payment and any state mutation beyond the run record, and marks its output `DRY RUN` on the first and last line and in the report status band | `analyst` `ACW-04`/`ACW-06`, `product_designer` `D-ACHAT-04` |
| `D-16` | A failing source or extractor never aborts the run; all sources failing is `echec/sources_down` with rc 1, and no matching offer is `echec/no_match` with rc 1 and no report | `analyst` `ACW-08`, `architect` `AW-3` |

### 5.2 Open — the operator decides

| ID | Question | Choices | Plan default until answered |
| --- | --- | --- | --- |
| `OQ-1` | The working tree carries an uncommitted 14-line authority write (an `Environment DEV` row plus a rule consigning post-implementation ITSO recommendations to the next release). It reddens `test_spec_blob_pin` today. | (a) land it as its own pair — the write, then the re-pin — and re-issue the ITSO verdict at the new blob; (b) discard it; (c) leave it and block `I0` | **(a)**, because it is existing intent that `I0` must not silently destroy; `I0`'s owner is the mechanical writer, not its author |
| `OQ-2` | The entry point. The request pins `achat "<intention>"`, which collides with the eleven required subcommands: `achat bogus` currently exits 2 and would become a purchase run. | (a) a new `achat-web` console script plus `python -m achat_web`; (b) a twelfth subcommand `achat acheter "<intention>"`; (c) the request's literal top-level positional via a pre-parse dispatch in `achat/cli.py::main` | **(a)**: it needs no edit to the eleven-verb equality, no weakening of the stdlib/network scan (the scan walks function bodies, so (c) reddens it), and no change to the misuse test; `spec_specialist` records the deviation as an `OQ` row in the new live text, `tester` `RW-03` |
| `OQ-3` | The version line this work opens: the `v2.3.0` document is closed and pinned at `5ce5d71`. | (a) open `v2.4.0`; (b) amend `v2.3.0` | **(a)**; `documentalist` §4 |
| `OQ-4` | The Mistral provider in V1: the request §9 defers authentication, §14 requires the switch to work "without a code change". | (a) the provider class exists and is selected by `ACHAT_LLM_PROVIDER`, exercised only over a recorded transport, live calls fail closed with rc 1 until an ITSO-approved pinned closure; (b) a live path in V1, which needs the `llm` extra, a lock file, six advisory sources consulted and an ITSO verdict before landing | **(a)**, `itso` §1/§6 and `IT-S8` (three mandatory advisory sources were unreachable in this consultation, so no live closure can be approved today) |

## 6. Acceptance checks

Every check is executable offline and paired with the control that proves it can fail (the repository's own meta-test pattern).

| ID | Request clause | Check | Expected |
| --- | --- | --- | --- |
| `AC-01` | §14.1 | Dry run with `MISTRAL_API_KEY` unset and `socket.socket` patched to raise | rc 0, offers ≥ 1, zero socket constructions |
| `AC-02` | §14.2, §10 | For every retained offer: `type(note) is int`, `0 ≤ note ≤ 5`, justification non-empty after `strip()`, one provider call per offer | Set equality between offers and provider calls; a fixture with `4.5` and with `""` is refused |
| `AC-03` | §14.3, §8 | Render twice, compare digests; assert no `<link`, `<script src`, `src=`, `@import`, `url(`, `href="http` on a data row; `★`+`☆` = 5 per cell; `aria-hidden` plus the words "N out of 5" | Byte-identical, zero external references |
| `AC-04` | §14.4 | Ranking over a crafted tie set | Order equals `(-score_milli, prix_cents, offre_id)`; `recommandation.offre_id` is rank 1 with a non-empty justification |
| `AC-05` | §14.5, §11 | Spy adapter: `--dry-run`; `--yes` alone; gate 2 fed `y`, empty, EOF; then the literal `pay` | 0, 0, 0 calls and `confirmation_paiement=false`; 1 call, raising `NotImplementedError`, only in the last case |
| `AC-06` | §14.6, §9 | Same argv, only `ACHAT_LLM_PROVIDER` differing | Provider class changes; criteria and offers identical; `git diff` empty |
| `AC-07` | §6, §10 | `--format json` is one document on stdout with the request's key set; `--format table` lines ≤ 80 columns, ASCII for the application's own text | Exact key set; no console frame on stdout in JSON mode |
| `AC-08` | §7.3, §4 | One fixture source raises, one returns malformed HTML | rc 0, one `WARNING:` naming the failed source, healthy offers retained; all-failing → rc 1, no report |
| `AC-09` | §7.7–7.8 | Gate 1 accepts the default `N`; gate 2 refuses everything but the literal `pay`; no `--pay` flag exists | Refusal rc 2; the parsed option set is an equality |
| `AC-10` | §8, §11 | Intention and URL carrying sentinel secrets; scan the state root, the report and stdout | Zero sentinel hits; `***REDACTED***` where a secret was |
| `AC-11` | §7.9 | `achat status RUN` after a purchase run | `kind = achat-web`, nine steps; the status word never appears in the step-status column |
| `AC-12` | §12 | New static scan over `achat_web`: empty sets for network and third-party imports except the single pinned `urllib.request` importer; the four families of the existing scan unchanged | Set equality, with a planted violation per family |

Governance checks this work disturbs, and the amendment each needs: `test_suite_size` (add `achat_web*` to the derived first-party allowlist; `MIN_TESTS` stays a floor and is never raised), `test_acpgen_packaging` (the new script key only; the dependency set and the `db`/`test` extras unchanged), `test_spec_blob_pin` (`I0`, then the purchase constants), `test_design_checklist` (a new page carries one `Derived from:` marker resolving to one authority heading, and no sixth `surface:` marker), `test_runner_parity` (no pytest-only import in a new module). `test_achat_static_scans`, `test_achat_layering` and `test_achat_token_surface` are amended only by their own new siblings, never weakened.

## 7. The normative rule set to pin

`I1` writes these into the purchase live text, each with its RFC 2119 keyword, its ID and its `*Check:*`; the owners are the specialists that raised them. The consolidated table is `spec_specialist`'s: `AW-R-01..AW-R-23` (note scale, code-computed score, total ranking order, integer money, injection of the clock, `--yes` never authorising payment, status transitions and `motif_echec`, status kept out of the step-status column, dry-run scope, JSON contract, degradation, entry point, run persistence, report default and suppression, the one-module `urllib.request` allowance, no purchase from unvalidated output, the environment-selected provider, fixtures-only V1 egress, no live payment adapter, environment-only secrets, key-aware redaction, the self-contained byte-deterministic report, and the console/report note rendering). `F-SPEC-01` adds a tenth security locator to the blob pin so a hostile edit to the payment guard cannot land green.

## 8. Role contributions

| Role | Contribution (or why it had no impact) |
| --- | --- |
| `team_lead` | Coordination frame: the `P0`–`P7` decomposition that §3 refines, the disjoint-ownership and branch rule now in §4, the per-role assignment sheet dispatched in waves 2–3, the gate order (`0` baseline, `S` spec, `D` dependency, `I` integration, `R` release) now folded into `I0`/`I1`/`I8`, and seven blocking governance findings. Its `G-3` (no network or third-party import under `achat/` unless the invariant is amended) and `G-4` (no purchase work on an unaccepted branch) shape `D-06` and §4. `G-7` raised the undefined owner of a third spec document, which §9 keeps open. |
| `analyst` | Twelve functional defects (`ACW-01..12`), each with pinned wording: note scale, `score` semantics, determinism versus the date header, `--yes` versus payment, missing `statut` transitions, `--dry-run` scope, console-versus-JSON, degradation, entry form, purchase-is-a-run, report path, and the proposed stack. Its backlog `S1`–`S11` and increments `L1`–`L3` are the backbone of §3; `ACW-12` is why `D-06` exists. |
| `architect` | Component map, contracts and dependency direction: `LLMProvider` protocol with `MockProvider` and a lazy real provider, `SourceAdapter` with per-site isolation, the dedup key `sha256(seller\|canonical url\|title)`, the note and star rendering, the total ranking order, the injected clock, and the run-kind/step layout. Its `AW-1`/`AW-2` (component outside `achat/`, one-way dependency) are adopted; its in-`achat/cli.py` dispatch hook is **rejected** in favour of a second console script (`OQ-2`, `D-06`), because the static scan walks function bodies and the hook reddens it. |
| `product_designer` | Required: the task affects a CLI interaction surface **and** a visual deliverable. 80-column frames, the `N/5` plus five-cell note, the hanging-indented justification, no ANSI, the two distinguishable gates, `DRY RUN` bookending, the report's reading order, `aria-hidden` star runs with the words as the accessible name, narrow-width stacking without removing labels, the WCAG 2.2 AA criteria, and six pinned design rules. Its warning that a sixth `surface:` marker and a `Derived from:` page would redden `test_design_checklist` is folded into the governance amendments. |
| `itso` | Advisory consultation recorded with feed and UTC stamp: NVD and EPSS answered, OSV, GitHub Advisories, CISA KEV and two vendor pages were **unreachable**, so `IT-S8` withholds a verdict on any live closure made today. Delivered the egress control set, the prompt-injection trust boundary (fetched content is data; model output may not choose host, path, price, quantity, action or either confirmation), the secrets and outbound-payload rule, the escaping and URL-scheme rules, and `IT-S1..S8`. Its verdict drove `D-06`, `D-07` and `OQ-4`. |
| `dba_dwh_specialist` | Data-layer impact: **none** on the RDV, `CDC_view`, GoldenGate, `acpgen` or Oracle — the purchase run writes only to the local state root. On the state layer it proved the shipped schema carries a new run kind with **no migration**, forbade `statut` in the step-status column (`DBI-02`), required integer cents (`DBI-04`), measured the current redaction defect on JSON payloads (`DBI-05`), specified the write-ahead intent/outcome shape for `pay` and the `uncertain` state that must not be auto-resumed (`DBI-08`), and settled the report-home conflict. |
| `developer` | Feasibility, measured: the exact reddening set of an `achat_web` package plus a hook, the dependencies that are installable and lockable here and those that are not (`respx` is a pytest plugin the suite forbids; `playwright` is not hash-lockable), the module plan at ~1980 source lines and ~1750 test lines, the fact that `ruff`/`mypy` are absent (`D-13`), the commit sequence now `I0`–`I8`, and an estimate of ~58 h for one agent. It corrected two wave-1 claims: `.gitignore` already ignores `rapport-*.html`, and the `npm`-style advisory attribution is not evidence about the Python client. |
| `tester` | Twelve acceptance checks (`AC-01..AC-12`) with commands, expected output and a planted-violation control each, the governance-amendment table in §6, the count discipline (`Ran N` measured once at the landing commit, never predicted, per-module attribution), the independent integration-review evidence it will require, and six untestable-as-written clauses re-pinned in testable form (`RW-01..RW-06`). |
| `documentalist` | The task-note set and naming rule, the operator guide's location and skeleton, the record for each material decision, the release-document structure and the `CHANGELOG` wording, the index and Mermaid obligations, the per-model call and per-step metrics, and eight documentation rules, including `DOC-06` (a report carrying a duration or timestamp cannot be byte-identical) and `DOC-08` (one stated report home). |
| `spec_specialist` | The specification gate: the new English live text with a `Component version` row and a keyword-free Part C pointer (`D-10`), the pin mechanics and the forced commit pair (`D-12`), the consolidated `AW-R-01..AW-R-23` set, the rule that an undecided clause is recorded as an `OQ` row and never pinned, the content of the phase-boundary verdict, and `F-SPEC-01..03`. |

No role had no impact; none was unavailable.

## 9. Required-role gaps and governance findings

1. **A purchase-spec amendment has no accountable owner.** `AGENTS.md` names an owner for Part C (the monitoring component) only; the third document's §0 gate, its amendment path and its re-review trigger are undefined. Raised by `spec_specialist` as a residual governance gap; it needs an operator ruling or an `AGENTS.md` landing of its own, and it is **not** created by this plan.
2. **The ITSO verdict at `HEAD` does not exist for the purchase component.** The standing verdict was granted at `ef668c20`/3237; the tree is at `5364a72a`/3251, and the purchase text's security clauses are outside the nine enumerated locators. A new verdict, scoped to three documents, is owed at the new blob (`OQ-1`, `I1`).
3. **Three mandatory advisory sources were unreachable** during this consultation; per `agents/itso.md` §1 the gap is a finding and the verdict defaults to blocked for any live closure. That is why `OQ-4` defaults to (a).
4. **The delivery already in flight is not accepted** (`a257188`, fifth-pass review, NOT ACCEPTED) and this branch is 20 commits ahead of its remote with `origin/main` three commits behind the local `main`. Purchase work must not join it (`G-4`, §4).
5. **No role is missing.** Ten seats, ten contributions, `product_designer` required rather than optional.

## 10. Risks, debt and limits

| ID | Risk | Mitigation |
| --- | --- | --- |
| `R-1` | `OQ-1` unresolved leaves the suite red and `I0` blocked | It is the first action of §11; nothing else is attempted before it |
| `R-2` | A late answer to `OQ-2`/`OQ-4` reworks `models.py`, `cli.py` and the guard | Both are recorded as `OQ` rows, and the plan keeps the choice behind one constant and one factory, so the switch is one edit |
| `R-3` | Fixtures diverge from real pages | Fixture transport is a seam (`D-06`); the L3 closure re-uses it, and `BLK-WEB-EGRESS` names the unverified part |
| `R-4` | The report's determinism claim is over-stated | `DOC-06`: no duration, no timestamp inside the artefact; two-render digest check is the only claim made |
| `DB-WEB-1` | No `ruff`, no `mypy`, no type annotations in `achat/` | Recorded debt with house style followed; adding the tools is a pin plus an advisory row, named for a later release |
| `DB-WEB-2` | No retry/backoff, no per-domain throttle, no cart persistence | Named debt on `BLK-WEB-EGRESS` and `BLK-WEB-PAY` |

## 11. Next steps, in order

1. The operator answers `OQ-1` … `OQ-4` (`§5.2`); answers are recorded here as decisions before any work starts.
2. `I0` lands on `task/achat-web-0` from `origin/main`: the authority write per `OQ-1`, the re-pin pair, `Ran N … OK`.
3. `I1` passes the specification gate at the new blob; the verdict names the three documents, the re-run date, `GRANTED|WITHHELD` per document, and the `AW-R-01..23` set.
4. `I2` … `I7` run in the order of §3 with the ownership of §4, each with its task-note section; `I3` and `I5` in parallel once `I2` freezes the contract.
5. Tester and ITSO review the **same** synchronized commit; the tester re-executes `AC-01..AC-12` from that SHA.
6. `I8` closes the documentation, then the integration procedure of `AGENTS.md` ("Task branches and releases") applies, with the version branch created only at the verified published commit.
