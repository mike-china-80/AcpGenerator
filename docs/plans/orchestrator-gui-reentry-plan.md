# Proposed plan — orchestrator GUI re-entry (revision v4, plan-review step)

| Key | Value |
| --- | --- |
| Status | **Reviewed plan, prepared read-only by the plan-review step.** Submitted for the console's approval; the console owns approval and the step transition. |
| Request | The operator request "Orchestrator GUI — miroir lisible par un humain (français)", the French mirror of a component specification. It names `spec/orchestrator_gui.spec` as "l'unique autorité". **That file is absent**; it was withdrawn at `bf2a923` (record: [`docs/tasks/acpgen-v2.3.0-release-cut.md`](../tasks/acpgen-v2.3.0-release-cut.md) §2.9). |
| Base | `623152e69ed0382227f9594e342c89f93aec9c98`, branch `task/acpgen-v2.3.0`, tree clean. Every figure below was measured there, in this step. |
| Authority pin | `spec/acpgen_and_monitor.spec` — `sha256` `2df8299c6e7de436aaf2ddd41203d0826e6f9564e8c9a5198dff48daa55c27dd`, **3304** lines, on disk and at the pinned commit `a0354c3`. It differs from the previous pin this pipeline recorded (`5364a72a…` / 3251, carried by both `54903a7` and `1aaa4e2`). |
| Review mode | read-only. No file under `spec/`, `orchestration/`, `acpgen/`, `tests/`, `docs/design/` or `pyproject.toml` was written by this step. |
| Review record | [`orchestrator-gui-reentry-review.md`](orchestrator-gui-reentry-review.md) — the four review consultations, the corrections they forced, and the claims this step refuted. |
| Prior inputs | [`orchestrator-gui-reentry-contributions.md`](orchestrator-gui-reentry-contributions.md) (the nine plan-step consultations, reused, not repeated) and [`orchestrator-gui-plan.md`](orchestrator-gui-plan.md) revision v2 (voided by the withdrawal; §8 records what survived). |
| Language | Committed content is English (`AGENTS.md`, "Language"); operator decisions in §3.2 are French. |

---

## 0. What the review changed (v3 → v4)

v3 was a plan-step draft. This step re-consulted the Project Lead and four roles in two waves and re-measured every load-bearing figure. Ten findings changed the plan; the rest of v3 survived.

| # | v3 said | v4 says |
| --- | --- | --- |
| 1 | "Three increments need no authority write" (I1, I2, I3) while I2's own row said "Yes, Part A §11" | **I2 is an authority write** and is split: **I2a** (§11.5, no operator decision) and **I2b** (§2 scope + §4 file list, `OD-1`). The no-write set is **I0, I1a, I1b, I1c, I2a, I3** — six increments, not three. |
| 2 | No task ran the spec gate; the gate was only *recorded* as withheld | **`I0` is the gate pass itself**, at the current blob, before I1 — the missing step, not a status line. |
| 3 | I4 lived in `orchestration/web/` and amended `tests/test_static_scans.py` | **Refused by rule.** `tests/test_static_scans.py:80-81` asserts `_scanned("orchestration", NETWORK_MODULES) == set()`, and `SEC-05` refuses the allowlist edit outright. The package is **`orchweb/`**, a new top-level root, with its own scan module — and `pyproject.toml:26` (`include = ["acpgen*", "achat*"]`) must name it or `tests/test_suite_size.py:99-113` reddens. |
| 4 | I5 registered "the seventh surface" and checked for `6` | Registering two surfaces moves the count **5 → 6 → 7**, and the two must not share a commit. The tkinter `orchestration agent-monitoring` surface is **I1c** (no `OD-1`); the web surface registers **inside I4's commit** (`PD-12`). |
| 5 | I2's owners: `spec/acpgen_and_monitor.spec`, `tests/test_spec_blob_pin.py` | **Two test files were missing.** Any new `R-A-NN` reddens `tests/test_spec_truthup.py:467` (`range(1, 16)`) and must be registered in `AMENDED_BLOCKS` (`:85-103`); a new `### 11.5` makes five `### 11.` headings where `:645-649` asserts exactly four. |
| 6 | `R-A-30`…`R-A-40` are "reserved to another plan" (and the ITSO pinned exactly that range) | **No such reservation exists.** The authority carries `R-A-01`…`R-A-15`; the `achat` plan must start at `R-A-16` (`docs/plans/acpgen-v2.3.0-release-cut-plan.md:210`, `D-19`). **`R-A-20`** is the first free ID. |
| 7 | Five open operator decisions (OD-1…OD-7, two of them the same question) | **Four.** `OD-2`, `OD-6`, `OD-7` are rule-determined and move to §3.1; `OD-5` is *deferred*, not abandoned; `OD-4` splits into an auto notice half and an operator deletion half. |
| 8 | "No role was unavailable" and `PD-01`'s material finding | Holds. **The product designer's material call is confirmed as the right scope reading** (§7), and its recorded contribution is extended by five gaps it had not stated (§8.3). |
| 9 | "I1 is one increment with two owners" | **Three increments** (I1a, I1b, I1c) with one writer each, because each has a different owner and a different preview. |
| 10 | Twelve citation errata carried over from v3 and from the plan-step contributions | **Corrected** (§1). The exclusion is at `:282-285`, the phrase at `:284`; `V7` ends at `:2988`; `V11`/`V12` are `:3005-3009`/`:3010-3016`; `§10` item 5 is `:907-912`; the hub sentence in `CHANGELOG.md` is `:415-420`. |

**One request element had no row at all in v3**: the request states the orchestrator is integrated into the GUI "pour pouvoir déclencher un flux sur les .spec ou .md". v3 neither planned nor refused it. v4 refuses it by rule in §2.2 and names the owner (§2.2 row 9). That is the only scope element the request asks for that v4 still cannot give, and it is a governed refusal, not an oversight.

**The verdict of this step:** the plan is **approvable as a staging plan**, not as the completed deliverable. Six increments can run on the authority in force; four wait on `OD-1` and one of those also on `OD-3`. The ITSO verdict is now **scoped**: it admits I1a, I1b, I2a and I3 at the current blob and still withholds I4–I6. The spec gate is now a task (`I0`), not a status.

---

## 1. Measurements this plan rests on

All re-measured at `623152e`. `PY` = `./.venv/Scripts/python.exe -B` (3.14.7); the bare `python` is 3.11.16.

| Measurement | Command | Value |
| --- | --- | --- |
| Named authority absent | `ls spec/orchestrator_gui.spec` | *No such file or directory* |
| Withdrawal | `git log --oneline -1 -- spec/orchestrator_gui.spec` | `bf2a923 docs(release): withdraw the orchestrator_gui spec …` |
| Residuals tracked | `git ls-files spec/ \| grep orchestrator_gui` | 2 rows (`…md`, `…fr.md`) |
| Authority pin | `sha256sum`; `wc -l` | `2df8299c…` / `3304` |
| Web interface excluded | `grep -n "A web interface\|no sockets, no network listener" spec/acpgen_and_monitor.spec` | `:282` and `:284` (§2 span `:282-285`) |
| Only loopback surface that ships | `git grep -n "import http.server"` | `acpgen/gui.py:46` only |
| Part B control set | `grep -n "\*\*V[0-9]" spec/acpgen_and_monitor.spec` | `V7 :2984`, `V8 :2989`, `V9 :2994`, `V10 :3000`, `V11 :3005`, `V12 :3010`, `V13 :3017`, `V14 :3020`, `V15 :3025` |
| Route shapes admitted today | `sed -n 3000,3003p spec/acpgen_and_monitor.spec` | `GET /`, `GET /about` and their `HEAD`; every other method 405, every other path 404 |
| Secret clause | `sed -n 907,912p spec/acpgen_and_monitor.spec` | `§10` item 5 **Secrets** (`:907`) |
| Console verbs the spec lists | `sed -n 914,935p spec/acpgen_and_monitor.spec` | the §11 block; it carries no `start` line today |
| `--no-stdin` normative home | `grep -c no-stdin spec/acpgen_and_monitor.spec` | `0` |
| Part A §11 headings | `grep -n '^### 11\.' spec/acpgen_and_monitor.spec` | four: `:937` 11.1, `:983` 11.2, `:1103` 11.3, `:1132` 11.4 |
| §11.2 is a declared security heading | `grep -n "11.2" tests/test_spec_blob_pin.py` | `:112` (`"A", "11.2", "Run entry phase"`) |
| Free requirement IDs | `grep -o "R-A-[0-9]*" spec/acpgen_and_monitor.spec \| sort -u` | `R-A-01`…`R-A-15`; `R-A-20` is the first free |
| New requirement IDs redden a test | `sed -n 467p tests/test_spec_truthup.py`; `sed -n 85,103p` | `range(1, 16)`; `AMENDED_BLOCKS` |
| The `### 11.` count is asserted | `sed -n 645,649p tests/test_spec_truthup.py` | exactly `4` |
| Reader pattern to clone | `sed -n 303,320p achat/monitoring/state.py` | `ReadStore`, `mode=ro`, `query_only` |
| Store writes on open | `sed -n 60,77p orchestration/state.py` | `mkdir`, `chmod 0o700`, `executescript` DDL |
| `drop_run` deletes an explicit list | `sed -n 233,240p orchestration/state.py` | 7 statements, no cascade for a new table |
| Token consumption is atomic | `sed -n 582,601p orchestration/state.py` | single-use, sha256 digest |
| Schema has none of the register tables | `grep -n "CREATE TABLE" orchestration/state.py` | 7 tables, none of them |
| No `recommended` in the envelope | `grep -c recommended orchestration/backends.py` | `0` (`outcome_questions` builds `{question, choices}`, `:125-147`) |
| Network scans cover two roots | `sed -n 24,31p tests/test_static_scans.py` | `acpgen/`, `orchestration/`; `NETWORK_MODULES` `:24` |
| A third root exists already | `grep -n "modules_importing(" tests/*.py \| wc -l` | `7` call sites, `achat/` scanned in its **own** module (`tests/test_achat_static_scans.py:27,88`) |
| No single scan enumerates all roots | `grep -rn "modules_importing(" tests/*.py` | a **new** root is scanned by nothing |
| Package list confines the wheel | `grep -n include pyproject.toml` | `include = ["acpgen*", "achat*"]` (`:26`) |
| Normative file list | `sed -n 350,371p spec/acpgen_and_monitor.spec` | 15 `orchestration/*.py` paths; "any deviation … is a defect" |
| Design registry | `grep -rh '^surface:' docs/design \| wc -l` | `5` |
| As-built pages | `ls docs/design/as-built/` | `7`, incl. `transcript-renderer` (no marker by design) |
| Registry literal | `sed -n 387,397p tests/test_design_checklist.py` | exactly `5` markers, named set |
| Dead citations, live pages | `grep -rn 'orchestrator_gui\.spec' spec/*.md agents/ \| grep -vc '^spec/orchestrator_gui'` | `8` |
| Dead citations, changelog | `grep -c 'orchestrator_gui\.spec' CHANGELOG.md` | `9` (historical entries: annotated, never deleted) |
| Dead citations, historical notes | `grep -rn … --include=*.md .` | 94 in total; the 77 under `docs/plans/`, `docs/tasks/`, `docs/releases/` are **historical records and stay** |
| Changelog contradiction | `sed -n 415,420p CHANGELOG.md` vs `:692-706` | "gains the hub REST API" vs the `### Removed` withdrawal |
| One changelog heading | `grep -c '^## ' CHANGELOG.md` | `1` (`## [Unreleased]`, `:7`) |
| State modes | `ls -ld .acp-orchestrator`; `stat -c '%a' .acp-orchestrator/state.sqlite3` | `drwxrwxrwx` / `777` |
| No container assets | `git ls-files \| grep -ci docker` | `0` |
| Guard and doc tests | `cd tests && PY -m unittest test_spec_blob_pin test_static_scans test_design_checklist test_design_asbuilt test_release_docs test_spec_truthup` | `Ran 163 tests`, `OK` |
| Dot-module form works | `PY -m unittest tests.test_spec_blob_pin` (repo root) | `Ran 26 tests`, `OK` — the plan's command form is valid |
| Browser available | `which chromium` | `/home/mike/.local/bin/chromium` |
| Phase operand refusal is exit 2 | `sed -n 496,510p orchestration/__main__.py` | `PHASE_OPERAND_REFUSAL` → `return 2`; `PHASE_FIXED_REFUSAL` → `return 1` |

---

## 2. Scope

### 2.1 In scope

1. **I0** — the spec-gate pass at the current blob (no write).
2. **I1a, I1b, I1c** — the truth landing: mirror notices, eight live dead citations, the changelog annotations, the index convention row, the task note, and the design registration of the shipped-but-unregistered `agent-monitoring` surface.
3. **I2a** — one authority write: `### 11.5` carrying `R-A-20` (`--no-stdin`) and `R-A-21` (the questions register), the test re-derivations that write forces, the re-pin, and the two mirrors of the authority.
4. **I3** — the questions/answers register in code, with its console verb.
5. **I2b, I4, I5, I6** — the surface: the `§2` scope wording, the `§4` file list, the `orchweb/` package with its design registration, the hub read API, the hub answer route — **only** after `OD-1`, and `I4`–`I6` also after `OD-3`.

### 2.2 Refused surfaces, each with its clause and its follow-up owner (`DOC-12`)

| # | Refused | Refusing text | Owner of the follow-up |
| --- | --- | --- | --- |
| 1 | A container-served web surface, a published port, `docker build`/`docker run`, a read-only state mount | `§2 :282-285`; `AR-02` (architect ruling, final under rule 1); no tracked `Dockerfile`; `state.py:60-77` writes on open | `architect` — reopen only with a `§2` amendment **and** a store-reader contract |
| 2 | Provider API-key entry, replacement or removal from a page | `§10` item 5 *Secrets* (`:907-912`); `SEC-03` | `itso` — never; the key is entered through the provider CLI on the host |
| 3 | Editing `agents/*.md` from a browser, even behind a draft | `SEC-04`; eleven self-binding governance profiles | `itso` — the profile view is GET-only, by allowlist, no caller-supplied path |
| 4 | Any route that mints, extends or lists a token | `§10.2`; `SEC-02`, `AR-04` | `itso` — the token is minted by a separate `issue-token` invocation |
| 5 | Ollama start / stop / pull / uninstall / measure from a page | `§10` item 2 (`:892-899`) accepts one state-changing GUI action; `SEC-06`; `CALL_DENYLIST` forbids `shell` under `orchestration/` | `itso` — a display-only card at most, deferred with `OD-5` |
| 6 | Replacing or removing the tkinter monitoring GUI | `PD-02`; `§16` owns it; `V7`–`V15` govern `acpgen gui` only | `product_designer` — additive only |
| 7 | Any `0.0.0.0` bind, any address from the environment or from configuration | `V7` (`:2984-2988`); `AR-03` | `architect` |
| 8 | Any `<script>`, `<form>`, `<input>`, `<button>`, `<meta http-equiv="refresh">`, inline style block, external URL, and any `Refresh:`/timer header | `V11` (`:3005`), `V12` (`:3010`), `V13`; `PD-11` | `product_designer` |
| 9 | **Launching a run on a `.spec`/`.md` file from a page** — "déclencher un flux" | `V10` (`:3000-3003`) admits no `POST` path; `V14` (`:3020-3023`) bars any route reaching a command; `§10` item 2 accepts one state-changing GUI action, which the token-gated stop/resume/retry already spends | `architect` — a launch surface needs its own `§2`/`§20.2` amendment; today it is `achat create` + `achat start FILE` in the console |
| 10 | The `1`-second automatic refresh on a served page | WCAG 2.2 SC 2.2.2; `V11`/`V12`; `PD-03`, `PD-11` | `product_designer` — met by the terminal surfaces (§2.3) |
| 11 | The `spec/monitoring.spec` GUI (`achat monitor`) | the request's own words; Part C pointer `R-A-07` | nobody — out |
| 12 | Any change to the content of the eleven role profiles | `SEC-04`; a citation repair inside `agents/spec_specialist.md` is a factual correction, not a content change (§3.1) | `itso` reviews the diff; no operator decision |

### 2.3 Where each requested element lands (the clause-to-delivery ledger)

The request's own clauses, mapped. This table exists because v3 recorded the refusal of the 1-second refresh as a substitute without saying what delivers the cadence — the operator must not approve less than the request and be told it is the request.

| Requested (fr mirror) | Delivered by | Status |
| --- | --- | --- |
| List runs, per-step status, transcript viewer, redaction | `achat runs list`, `achat status --watch`, `achat show`, `achat transcript` + `orchweb/` in I4 | terminal today, page after `OD-1` |
| "Rafraîchi chaque seconde" | `status RUN_ID --watch` (`__main__.py:221-229`), `orchestration agent-monitoring --interval 1` (`:216-217`) | **shipped, terminal**; a served page shows a server-rendered `Status as of <UTC ISO-8601>` line and one `Reload run status` link (I4) |
| Pending operator questions with numbered options and `recommended` marked | I2a clause + I3 register and `questions` verb; page in I4 | console after I3, page after `OD-1` |
| Browse `agents/*.md` profiles with the dimension each gates | `agents/` on disk today; GET-only page in I4 | page after `OD-1` |
| Profile edit behind a draft and a confirmation | — | **refused** (§2.2 row 3) |
| Hub REST API (`/api/hub/*`): status, questions, answer delivery, jobs | I5 (read) and I6 (answer) | after `OD-1`, `OD-3` |
| AI providers page (7 cards, subscription or key, usage, Tester) | — | **deferred** by `OD-5`; nothing in the authority states it |
| Ollama card (version, GPU, stop, models, measure, download) | — | **deferred** by `OD-5`; `§10` item 2 refuses its controls |
| "Déclencher un flux sur les .spec ou .md" from the GUI | — | **refused** (§2.2 row 9); console `create` + `start FILE` |
| `--no-stdin`, phase recorded per run and immutable | shipped; `--no-stdin` gains `R-A-20` in I2a | I2a |
| Container, published port, loopback-only bind | — | **refused** (§2.2 row 1); local process |

---

## 3. Decisions

### 3.1 Resolved by an active rule (`auto`, with the determining rule)

| Decision | Resolution | Determining rule |
| --- | --- | --- |
| Where this component's normative text lives | A `§2` amendment in `spec/acpgen_and_monitor.spec`; no new component spec | withdrawal record §2.9 + `AGENTS.md` one-authority |
| Container or process | **Local process** | rule 1 — `AR-02`, final; `OD-2` is withdrawn as a question (rule 6 forbids prompting on an endorsed recommendation) |
| Where the listener lives | **`orchweb/`**, a new top-level package: `server.py` the sole network importer, `pages.py` no `sqlite3` and no network, `readstore.py` the only other `sqlite3` knower; plus `pyproject.toml:26` and a new `tests/test_orchweb_static_scans.py` modelled on `tests/test_achat_static_scans.py:27,88` | rule 2 — `SEC-05`; `tests/test_static_scans.py:80-81`; `AR-01`; `DV-01` |
| Route surface | Read-only `GET` routes plus one token-gated `POST` per mutating act; no token-minting route, no `PUT`/`PATCH` | rule 1 — `AR-04`, `AR-05`; rule 2 — `V10`, `V14` |
| Refresh | **No automatic refresh at all** — one `Reload run status` link, a server-rendered `Status as of` line, `Cache-Control: no-store`; the 1-second cadence stays in the terminal (§2.3) | rule 3 — `PD-11`; rule 2 — `V11`/`V12`; SC 2.2.2 |
| Where the reader's contract comes from | Clone `ReadStore` (`achat/monitoring/state.py:303-320`): `mode=ro`, `query_only=ON`, no WAL, fresh connection per poll, never `Store()` in a handler | `DBA-01`/`DB-N1`, `IT-N1` |
| Mask before render | Every served line passes `§16.8 R-A-03` (`:1597`); an answer is masked **at write**, not at read (`IT-C5`) | rule 2 — `SEC-01`, `SEC-08` |
| Token delivery | Header only; refuse `Origin`/`Cookie`/`Authorization`; no CORS header; the `V13` generic body; audit row commits before the effect (`IT-C12`) | rule 2 — `IT-N4`, `SEC-02` |
| `recommended` presentation | Numbered `<ol>` items; the endorsed one carries the literal `(recommended)` — never colour or weight alone; console rows `N) choice (recommended)` | rule 3 — `PD-13`; `__main__.py:314`; `agents/operator_delegate.md` rule 2 |
| Design registration | The web surface's intent page, `surface:` marker, as-built page and registry update land in **the same commit** as I4; the tkinter `agent-monitoring` registration is its **own** increment (I1c) | rule 3 — `PD-12`; tester's one-surface-per-commit finding |
| `--no-stdin` | Its normative home is a **new `### 11.5`**, never `§11.2` (declared security heading, `tests/test_spec_blob_pin.py:112`) and never a change to `§2`, `§10`, `§16.8` or Part B `§20.2` | rule 11 — `DOC-08`; `IT-C4`; `SS-R-03` |
| New requirement IDs | `R-A-20` onward; `R-A-16` is the `achat` plan's start (`D-19`); the `R-A-30`…`R-A-40` "reservation" was a phantom and is withdrawn | `spec_specialist` mints at the write; `tests/test_spec_truthup.py:467` |
| The two residual mirrors | **Notice as line 1** (`DOC-07`: correct in place, by the owner, same landing); deletion is the operator's (`OD-4`) | rule 4 — never silently delete; `docs/README.md:59-71` precedent |
| The eight live dead citations | Corrected in place by their owner in I1a/I1b, same landing | rule 2 — `DOC-07` |
| `agents/spec_specialist.md` citation repair | Auto: a path repair changes no obligation; the `itso` reviews the diff | rule 2 + rule 4 |
| The withdrawn component | Re-enters only through the `§2` gate; this plan does not resurrect it | rule 4 — note §2.9 |
| Version | None claimed; `v2.3.0` is delivered | `AGENTS.md` "Task branches and releases" step 4 |
| The provider and Ollama pages | **Deferred**, not silently dropped: no authority states either, so shipping them is new normative text for a later run (`OD-5` asks, recommended = defer) | rule 4; `AN-01`; `DE-N3` |

### 3.2 Outstanding — operator decisions (French, as `agents/team_lead.md` rule 6 requires)

**OD-1 — Autoriser l'écriture normative qui ouvre la surface ?**
Part A §2 exclut aujourd'hui toute interface web (`:282-285`). Sans cette autorisation, six incréments restent livrables (I0, I1a, I1b, I1c, I2a, I3) et quatre attendent.
1. **Recommandé** — Autoriser l'amendement §2 (périmètre de la surface locale, invariants `V7`–`V13` repris, liste §4 complétée pour `orchweb/*`), puis livrer I2b, I4, I5, I6.
2. Autoriser plus tard : livrer les six incréments maintenant, la surface ensuite.
3. Refuser : garder la console et la GUI tkinter §16 comme seules interfaces, et livrer les six incréments.
4. Autre.

**OD-2 — Accepter le résidu d'écoute sur la boucle locale ?**
Toute écoute est joignable par chaque processus local, par un conteneur en `--network host` et par la redirection de boucle locale WSL2. L'ITSO ne peut pas accepter ce résidu lui-même : l'acceptation doit être nominative, bornée dans le temps, et sa condition de réouverture ne peut pas être « l'ITSO ». Deux faits aggravants mesurés : `.acp-orchestrator` et `state.sqlite3` sont en `0777` aujourd'hui, et dès qu'I3 enregistre une réponse collée, un processus local peut la lire.
1. **Recommandé** — Accepter, nominativement et borné à 90 jours, avec réouverture si l'hôte exécute un conteneur non fiable ou si la surface gagne une authentification ; et corriger les modes de l'hôte (`0700`/`0600`) avant le premier démarrage, sinon `IT-N2` interdit à la surface de démarrer.
2. Accepter sans corriger les modes : la surface refusera de démarrer (`IT-N2`) ; documenter le refus et ne pas livrer I4–I6.
3. Refuser le résidu : aucune écoute ; I2b et I4–I6 abandonnés.
4. Autre.

**OD-3 — Sort des deux miroirs `spec/orchestrator_gui.md` et `spec/orchestrator_gui.fr.md` ?**
Le bandeau « non en vigueur » est décidé par la règle (`DOC-07`) et sera posé dans tous les cas. Reste la suppression des fichiers, qui est irréversible.
1. **Recommandé** — Conserver les deux fichiers avec leur bandeau (précédent : `spec/acpgen.spec`, notice de correction, `docs/README.md:59-71`) ; leur contenu supplanté reste lisible.
2. Retrait complet des deux fichiers, avec une ligne `Removed` au `CHANGELOG` et le renvoi à la note du cut (§2.9).
3. Les conserver sans bandeau (le dépôt continue d'affirmer deux vérités) — refusé par `DOC-07`.
4. Autre.

**OD-4 — Les pages « Fournisseurs IA » et la carte Ollama ?**
L'autorité en vigueur n'énonce ni l'une ni l'autre : elles n'existent que dans un miroir retiré. Les écrire demande une autorité nouvelle et, pour la carte Ollama, la levée de `§10` item 2.
1. **Recommandé** — Les reporter à une exécution ultérieure, avec leur propre passage en spec ; cette exécution ne les livre pas.
2. Les écrire en **lecture seule** (fournisseur, version installée, état d'authentification ; aucun champ de clé, aucun bouton) dans un incrément séparé, avec son propre passage en spec et un verdict ITSO.
3. Écrire aussi la carte Ollama en lecture seule.
4. Autre.

---

## 4. Increments

Conventions: `PY = ./.venv/Scripts/python.exe -B` (win64; POSIX `.venv/bin/python -B`), run from the repository root; tests from `tests/` or as `PY -m unittest tests.<module>` from the root — both work (measured). `-B` so no `__pycache__` enters the tree.

### I0 — "The gate pass at the blob we actually have" *(no write)*

- **User outcome:** the phase that follows starts on a spec somebody has read at the current blob, and the record says so.
- **Owner:** `spec_specialist`. **Dependencies:** none. **Gate:** its own record.
- **Changes:** none to any file under `spec/`. The pass records: phase, the files under `spec/`, `git rev-parse HEAD`, `sha256sum` + `wc -l`, whether the blob differs from the previous pin (it does), the finding list, and the verdict.
- **Preview:** the gate record itself.
- **Test steps and expected result:** `sha256sum spec/acpgen_and_monitor.spec` → `2df8299c…`; `wc -l` → `3304`; the record states complete/unambiguous/consistent plus any finding; `git status --porcelain -- spec/` → empty.
- **Limits:** the pass can accept or reject the text; it cannot amend it. Several findings are already known and carried as owed-to-I2a/I2b.

### I1a — "The mirrors stop claiming authority" *(no authority write)*

- **User outcome:** a reader of `spec/` cannot mistake either mirror for the governing text; no live page cites a withdrawn path.
- **Owner:** `spec_specialist` — `spec/orchestrator_gui.md`, `spec/orchestrator_gui.fr.md`, `spec/acpgen_and_monitor.md`/`.fr.md`, `spec/monitoring.md`/`.fr.md`, `spec/achat-web-cli.md`/`.fr.md`, `agents/spec_specialist.md`.
- **Dependencies:** `OD-3` for the deletion half only; the notice is auto. **No pin move:** the mirrors are outside `tests/test_spec_blob_pin.py` (which pins two files by bytes, `:56-57`, `:90-93`), so `sha256` stays `2df8299c…`/3304 and no ITSO re-verdict is owed (`IT-C1`/`IT-C3`).
- **Changes:** the notice as line 1 of both mirrors, inserted **above** the retained `Derived from …` block, wording from `DOC-01`; the eight live dead citations repointed to `spec/acpgen_and_monitor.spec` by heading, not by line; no new line matching `delivery.SPEC_VERSION_RE` (`orchestration/delivery.py:38`) and no `Version` row.
- **Preview:** the diff plus `head -1` of both files.
- **Test steps and expected result:**
  - `head -1 spec/orchestrator_gui.md spec/orchestrator_gui.fr.md` → a notice, not a title; `grep -c '^> \*\*Not in force\|^> \*\*Non en vigueur'` → `1` each.
  - `grep -rn 'orchestrator_gui\.spec' spec/*.md agents/ | grep -vc '^spec/orchestrator_gui'` → `0` (today `8`).
  - `sha256sum spec/acpgen_and_monitor.spec` → unchanged; `PY -m unittest tests.test_release_docs tests.test_spec_truthup` → OK.
- **Gate:** `documentalist` review + `tester`.

### I1b — "The changelog and the index tell one story" *(no authority write)*

- **User outcome:** the changelog stops describing a withdrawn component in the delivered tense, without deleting a historical record; the index registers the notice convention.
- **Owner:** `documentalist` — `CHANGELOG.md`, `docs/README.md`, `docs/tasks/orchestrator-gui.md` (new).
- **Dependencies:** none beyond I1a's wording (one landing).
- **Changes:** two appended annotations (`**Citation corrected:**` after `:17`, `**Not in force:**` after `:25`), never a deletion, no new `## ` heading; one row in `docs/README.md` §"Documentation conventions" registering the withdrawal-notice template beside the correction-notice one (`:59-71`); the task note with the eight sections `DOC-09` fixes.
- **Test steps and expected result:** `grep -c '^## ' CHANGELOG.md` → `1`; `git diff --stat <base>..<SHA> -- CHANGELOG.md` → insertions only; `grep -cE '^\*\*(Citation corrected|Not in force)' CHANGELOG.md` → `2`; `PY -m unittest tests.test_release_docs` → OK.
- **Gate:** `spec_specialist` review of the wording + `tester`.

### I1c — "The shipped surface stops being invisible" *(design registration, no `OD-1`)*

- **User outcome:** the tkinter monitoring GUI that ships as `orchestration agent-monitoring` has the design record every other shipped surface has.
- **Owner:** `product_designer` — `docs/design/agent-monitoring.md`, `docs/design/as-built/agent-monitoring.md`, `docs/design/as-built/index.md`, `docs/design/README.md`, `docs/design/component-inventory.md`, `tests/test_design_checklist.py`, `tests/test_design_asbuilt.py`.
- **Dependencies:** none — `§16` already governs the surface (`spec:1312`), so no `OD-1`, no pin move, no `§2` amendment.
- **Changes:** `surface: agent-monitoring` and its `Derived from:` locator (`§16`); the as-built page with `measured`/`blocked (BLK-WEB-RENDER)` rows traced to `docs/tasks/L5.md`; `SURFACE_PAGES` and `SHIPPED_SURFACES` + 1 (`L5`), the literal `5` → `6`, the planted baselines; `AS_BUILT_PAGES` + 1.
- **Test steps and expected result:** `grep -rh '^surface:' docs/design | wc -l` → `6`; the declared set equals the marker set; `PY -m unittest tests.test_design_checklist tests.test_design_asbuilt` → OK; no page carries a conformance word for a surface whose visual checks are blocked.
- **Gate:** `documentalist` + `tester`.

### I2a — "What already ships gains its normative home" *(one authority write)*

- **User outcome:** `--no-stdin` and the questions register are requirements a reader can find, and the clauses I3 needs exist before its code does.
- **Owner:** `spec_specialist` — `spec/acpgen_and_monitor.spec`, `tests/test_spec_blob_pin.py`, **`tests/test_spec_truthup.py`** (the missing owner in v3), `spec/acpgen_and_monitor.md`/`.fr.md` (mirror regeneration, `agents/spec_specialist.md:60-62`).
- **Dependencies:** I0. **No `OD-1`.** Does **not** touch `§2`, `§10`, `§16.8` or Part B `§20.2`, so the ITSO's blob-scoped verdict survives this write as a *clause-text* admission (`IT-C4`), while the pin move still owes the re-pin and the ITSO re-measure.
- **Changes:** a new `### 11.5` (never inside `§11.2`, a declared security heading, `tests/test_spec_blob_pin.py:112`) carrying `R-A-20` *"the console never blocks on stdin"* in the house form — lowercase parenthetical title, exactly one RFC 2119 keyword, one `*Check:*` — and `R-A-21` for the register (numbered options, at most one `recommended`, answer masked at write by `§16.8 R-A-03`, rows deleted inside `drop_run`'s transaction, `PRAGMA foreign_key_check` empty, audit row records token digest and ordinal only); the `questions` line and the `start … [--no-stdin]` line in the `§11` CLI block (`:914-935`); `AMENDED_BLOCKS` + the `range(1, 16)` → `21` walk; the `### 11.` count `4` → `5`; the re-pin constants; both mirrors regenerated.
- **Preview:** the diff, plus `git rev-parse HEAD`, `sha256sum`, `wc -l` before and after, plus the mirrors' diff.
- **Test steps and expected result:**
  - `grep -c no-stdin spec/acpgen_and_monitor.spec` → `≥1` (today `0`); `grep -c '^### 11\.5 '` → `1`; `grep -c '^### 11\.'` → `5`.
  - `PY -m unittest tests.test_spec_blob_pin` → red **before** the re-pin, OK **after** (that red is the mechanism); `PY -m unittest tests.test_spec_truthup` → OK with `R-A-20`/`R-A-21` registered.
  - `git diff -U0` touches no `§2`, `§10`, `§16.8` or `V7`–`V15` hunk.
  - `grep -rn 'acpgen_and_monitor\.spec:[0-9]' docs/tasks docs/plans | wc -l` → `0`: citations re-anchored by heading.
- **Gate:** spec gate at the new blob; ITSO re-measure of the clause set (no re-review of an untouched set); `documentalist`.

### I2b — "The scope admits the surface" *(conditional on `OD-1`)*

- **Owner:** `spec_specialist`. **Dependencies:** I2a, `OD-1`, `OD-2`.
- **Changes:** `§2` scope wording that admits the local read surface and retires the blanket exclusion for it; `§4`'s normative file list (`:350-368`) gains one row per `orchweb/` file; the route, bind, mask and audit clauses modelled on `V7`–`V13` (`R-A-22`…); the re-pin.
- **Note the cost, stated rather than hidden:** a second write is a second blob, a second gate pass, a second ITSO re-verdict, and it **voids whatever I2a's write established** (`AGENTS.md` standing blob-pin rule).
- **Test steps and expected result:** `grep -c "no sockets, no network listener"` → `0`; `grep -c 'orchweb/'` → one line per file; `PY -m unittest tests.test_spec_truthup tests.test_spec_blob_pin` → OK at the new pin.
- **Gate:** spec gate at the new blob; **ITSO verdict re-issued at that blob** before any I4 commit.

### I3 — "The questions a run is blocked on become data"

- **User outcome:** an open operator decision or clarification question is persisted with its numbered options and the endorsed one marked; one console verb prints them; a step blocked on them says so.
- **Owner:** `developer` — `orchestration/state.py`, `views.py`, `__main__.py`, `backends.py`, `tests/test_orchestration_questions.py`.
- **Dependencies:** I2a (the clauses). **No `OD-1`** — no socket.
- **Changes:** the register tables (`ordinal`, `label`, `recommended` 0/1, `answer`, `answered_at`, `answered_by`, the audit row), a migration that survives the existing delete list, `ON DELETE CASCADE` or an explicit delete inside `drop_run`'s transaction (`state.py:233-240`), `recommended` added to the question envelope (`backends.py:125-147`), one rendering verb.
- **Preview:** a seeded temporary store; `PY -m orchestration questions R-1`.
- **Test steps and expected result:** (the presentation requirements are `PD-R-05`'s wording)
  - empty store → `No open questions for run <RUN_ID>.` and exit 0; three options → three `N) ` rows, `grep -cE '^[0-9]+\) '` equals the option count, `grep -c ' (recommended)$'` equals the question count.
  - two `recommended` markers in one question → red by design.
  - `awk 'length>80'` over the output → 0 bytes; data on stdout, diagnostics on stderr.
  - after `drop run`: `select count(*) from <new> where run_id not in (select id from runs)` → `0` and `PRAGMA foreign_key_check` empty.
  - an answer containing `hunter2` → `grep -c hunter2` over the database file → `0`, `***REDACTED***` present.
  - the mode gate: with the store at `0777`, persisting an answer is refused (`IT-C8`).
  - `PY -m unittest tests.test_orchestration_phase` → OK (the phase behaviour is untouched).
- **Gate:** `tester` + `itso` at one commit SHA.

### I4 — "Open a page and see the run flow" *(conditional on `OD-1`, `OD-2`)*

- **User outcome:** runs, per-step status, transcripts, the open decisions and the profile list, every line masked, refreshed only when the operator asks; the design record lands with it.
- **Owner:** `developer` — `orchweb/__init__.py`, `orchweb/server.py`, `orchweb/pages.py`, `orchweb/readstore.py`, `tests/test_orchweb_static_scans.py`, `tests/test_orchweb_*.py`, `pyproject.toml`; **`product_designer`** — `docs/design/web-run-status.md`, `docs/design/as-built/web-run-status.md`, the as-built index, `docs/design/README.md`, `component-inventory.md`, `tests/test_design_checklist.py`, `tests/test_design_asbuilt.py`, in the **same commit** (`PD-12`).
- **Dependencies:** I2b, I3, `OD-1`, `OD-2`, `AR-01`/`AR-N2`, `PD-11`.
- **Changes:** one socket importer (`server.py`), `readstore.py` the only other `sqlite3` knower, pages rendered through `views.py`'s projection with an HTML adapter, `Host` allowlist, method discipline, `V11` headers, `V13` refusals, `Cache-Control: no-store`, no script, no form, no `Refresh:` header; the mode refusal at startup (`IT-N2`); design artefacts and registry counts 5 → 7 across I1c and I4 (`6` → `7` here).
- **Preview:** `PY -m orchweb --port 0` on a seeded workspace; the startup line prints the loopback URL once; a captured page under `build/previews/`.
- **Test steps and expected result:**
  - `Host: 127.0.0.1:<port>` → 200; `Host: 0.0.0.0:<port>` or absent → 403; `POST /` → 405 with `Allow: GET, HEAD`; `GET /nope` → 404; no 3xx.
  - a seeded `password=…` transcript line → `***REDACTED***`; `grep -c hunter2 build/previews/served.html` → `0`.
  - `grep -rEi 'http-equiv="refresh"|<script|<form|<input|<button|send_header\("Refresh|aria-live' orchweb/` → `0`.
  - `git grep -c "Store(\|worker_lock\|consume_token" -- orchweb` → `0`.
  - `PY -m unittest tests.test_orchweb_static_scans tests.test_static_scans` → OK, network set `== {"orchweb/server.py"}`, `sqlite3` set `== {"orchweb/readstore.py"}`, and a planted second importer reddens.
  - start with the state directory at `0777` → refuses to start.
  - `grep -rh '^surface:' docs/design | wc -l` → `7`; `PY -m unittest tests.test_design_checklist tests.test_design_asbuilt` → OK.
- **Gate:** `tester` + `itso` + `product_designer` at one commit SHA.

### I5 — "A hub reads status, questions and jobs" *(conditional on `OD-1`, `OD-2`)*

- **Owner:** `developer` — `orchweb/hub.py`, its test module. **Dependencies:** I3, I4.
- **Test steps and expected result:** the three `GET` routes with a valid token → JSON; without → 403 with the generic body; `Origin: https://evil.test` → 403; exactly one audit row per call, masked, committed **before** the effect becomes observable; no token in any body or link.
- **Gate:** `tester` + `itso`. **Design:** no impact — machine interface.

### I6 — "A hub delivers one answer, once" *(conditional on `OD-1`, `OD-2`)*

- **Owner:** `developer` — the same module, body only. **Dependencies:** I5.
- **Test steps and expected result:** a valid token → the answer is recorded and the token consumed in one transaction; replay → 403 with `tokens.used = 1`; a token minted for another run → 403; an audit write that fails aborts the effect.
- **Gate:** `tester` + `itso`. **Design:** no impact.

---

## 5. Task order, ownership, gates

| Task | Owner | Files owned exclusively | Depends on | Gates |
| --- | --- | --- | --- | --- |
| T-0 = I0 | `spec_specialist` | none (record only) | — | its own gate record |
| T-1a = I1a | `spec_specialist` | the six `spec/*.md` mirrors, `agents/spec_specialist.md` | T-0 | documentalist, tester |
| T-1b = I1b | `documentalist` | `CHANGELOG.md`, `docs/README.md`, `docs/tasks/orchestrator-gui.md` | T-0 | spec_specialist wording, tester |
| T-1c = I1c | `product_designer` | `docs/design/*` (agent-monitoring), `tests/test_design_checklist.py`, `tests/test_design_asbuilt.py` | T-0 | documentalist, tester |
| T-2a = I2a | `spec_specialist` | `spec/acpgen_and_monitor.spec`, `tests/test_spec_blob_pin.py`, `tests/test_spec_truthup.py`, `spec/acpgen_and_monitor.md`/`.fr.md` | T-0, T-1a, T-1c | spec gate at the new blob, ITSO re-measure, documentalist |
| T-3 = I3 | `developer` | `orchestration/state.py`, `views.py`, `__main__.py`, `backends.py`, `tests/test_orchestration_questions.py` | T-2a | tester, itso |
| T-2b = I2b | `spec_specialist` | `spec/acpgen_and_monitor.spec`, the two pin/truthup tests, the authority mirrors | `OD-1`, `OD-2` | spec gate, **ITSO verdict at the new blob** |
| T-4 = I4 | `developer` + `product_designer` | `orchweb/*`, `tests/test_orchweb_*.py`, `pyproject.toml`, `docs/design/web-run-status.md`, its as-built page, index, README, inventory, the two design tests | T-2b, T-3 | tester, itso, product_designer |
| T-5 = I5 | `developer` | `orchweb/hub.py`, its test module | T-4 | tester, itso |
| T-6 = I6 | `developer` | `orchweb/hub.py` (bodies only) | T-5 | tester, itso |

One writer per file. `tests/test_design_checklist.py` and `tests/test_design_asbuilt.py` are written twice in sequence (T-1c, then T-4) — never in parallel. `spec/acpgen_and_monitor.spec` is closed after T-2b. Concurrent writers stay in separate worktrees on `task/og-*` branches cut from the relevant HEAD by full SHA. The `tester` and the `itso` verify the **same synchronized commit** in sessions independent of each other.

---

## 6. Acceptance checks

`R` = runnable on this host today; `B` = environment-blocked, reported as blocked, never as measured; `N/A` = refused by rule, and the check is that the refusal holds.

| # | Verifies | Command | Expected | |
| --- | --- | --- | --- | --- |
| AC-01 | the named authority is absent | `git ls-tree --name-only HEAD spec/ \| grep -c orchestrator_gui.spec` | `0` | R |
| AC-02 | the withdrawal is recorded | `git log --oneline -1 -- spec/orchestrator_gui.spec` | `bf2a923 …` | R |
| AC-03 | the mirrors carry the notice | `head -1 spec/orchestrator_gui.md spec/orchestrator_gui.fr.md`; `grep -cE '^> \*\*(Not in force\|Non en vigueur)' …` | a notice line, `1` each (or the files are gone under `OD-3` option 2 — then this row is satisfied by their absence) | R |
| AC-04 | no live page cites a withdrawn path | `grep -rn 'orchestrator_gui\.spec' spec/*.md agents/ \| grep -vc '^spec/orchestrator_gui'` | `0` (today `8`) | R |
| AC-05 | the changelog contradiction is annotated, not deleted | `git diff --stat <base>..<SHA> -- CHANGELOG.md`; `grep -c '^## ' CHANGELOG.md`; `grep -cE '^\*\*(Citation corrected\|Not in force)' CHANGELOG.md` | insertions only; `1`; `2` | R |
| AC-06 | the pin pair, before and after every `spec/` write, and no line-anchored citation | `git rev-parse HEAD`; `sha256sum` on `git show <rev>:spec/acpgen_and_monitor.spec`; `wc -l`; `grep -rn 'acpgen_and_monitor\.spec:[0-9]' docs/tasks docs/plans \| wc -l` | the pair recorded per write; `0` line-anchored citations | R |
| AC-07 | the pin test reddens then greens | `PY -m unittest tests.test_spec_blob_pin` at the base SHA and at the re-pin SHA | fails at base, OK after; both SHAs named | R |
| AC-08 | `--no-stdin` has its normative home, in the right place | `grep -c no-stdin spec/acpgen_and_monitor.spec`; `grep -c '^### 11\.5 '`; `grep -c '^### 11\.'`; `PY -m unittest tests.test_spec_truthup tests.test_spec_blob_pin` | `≥1` (today `0`); `1`; `5`; OK | R |
| AC-09 | the surface stays excluded until `OD-1` is answered | `grep -c "no sockets, no network listener" spec/acpgen_and_monitor.spec` | `1` after I2a (unchanged) and `0` only after T-2b | R |
| AC-10 | one masker, one renderer, one socket importer | `PY -m unittest tests.test_orchweb_static_scans` | network `== {"orchweb/server.py"}`; `sqlite3 == {"orchweb/readstore.py"}`; `pages.py` names no write | R |
| AC-11 | the guard cannot be dodged by a new root | `PY -m unittest tests.test_static_scans tests.test_orchweb_static_scans tests.test_achat_static_scans`; then a planted second importer | OK; the plant reddens | R |
| AC-12 | every first-party root has a scan | `grep -rn "modules_importing(" tests/*.py` | a named root per package (`achat`, `orchweb`), and none missing from `pyproject.toml`'s include list | R |
| AC-13 | no hub route exists today | `grep -rn "do_POST\|/api/hub" --include=*.py acpgen/ orchestration/ orchweb/ \| wc -l` | `0` before T-5; the three `GET` routes after | R |
| AC-14 | mutation refused without a token | `PY -m unittest tests.test_orchweb_tokens` | 403 with the generic body, no CORS header | R |
| AC-15 | masked reads, on captured bytes | `grep -c hunter2 build/previews/served.html`; `grep -c '\*\*\*REDACTED\*\*\*'` | `0`; `≥1` | R |
| AC-16 | no script, form, input, button, refresh, live region | `grep -rEi 'http-equiv="refresh"\|<script\|<form\|<input\|<button\|send_header\("Refresh\|aria-live' orchweb/` | `0` | R |
| AC-17 | the design registry counts, one surface at a time | `grep -rh '^surface:' docs/design \| sort`; `PY -m unittest tests.test_design_checklist tests.test_design_asbuilt` | set equality; `6` after T-1c, `7` after T-4 | R |
| AC-18 | the phase behaviour is untouched | `PY -m orchestration start RUN_ID --phase prod` | exit 1, exactly `Error: --phase is set when the run is created; create a new run to change it.` | R |
| AC-19 | the `issue-token` operand rule is untouched | `PY -m orchestration issue-token --sandbox S sandbox_run` | exit **2**, exactly `Error: --phase is required for sandbox_run and forbidden otherwise.` | R |
| AC-20 | the register, on a seeded temporary store | `PY -m unittest tests.test_orchestration_questions` | OK, incl. the `drop run` cascade and an empty `foreign_key_check` | R — **no longer blocked**; fixtures are synthetic |
| AC-21 | the mode outcome, and the mode guard | `ls -ld .acp-orchestrator`; `stat -c '%a' .acp-orchestrator/state.sqlite3` (B); `PY -m unittest tests.test_orchweb_startup_guard` at `0777` (R) | `0700`/`0600` — `777` today and the fix is a host action; the guard refuses to start, and that half is runnable | B + R |
| AC-22 | structure, contrast, reflow, zoom | headless `chromium` over a captured page: accessibility tree, computed contrast, 320 px reflow, 200 % zoom | pass; **real assistive-technology traversal stays declared blocked** | R + B |
| AC-23 | container build, publish, SIGTERM | — | **N/A — refused by `AR-02` and `§2`**; the check is that no `Dockerfile` is tracked | N/A |
| AC-24 | the console still starts | `PY -m orchestration --help` | exit 0 | R |
| AC-25 | the answers are masked at write | seeded store with `hunter2` in an answer; `grep -c hunter2` over the database file | `0`, and `***REDACTED***` present | R |
| AC-26 | one `recommended` per question | seeded store with two markers | the test reddens by design; the console prints exactly one | R |
| AC-27 | the ITSO's tracked CVE is resolved before I3's verdict | `NVD` entry for the sqlite3 `PRAGMA` advisory, at the review date | resolved or risk-accepted in writing before the I3 commit | B until consulted |
| AC-28 | the design registration lands in the same commit as its surface | `git show --stat <T-4 SHA>`; `grep -rh '^surface:' docs/design \| wc -l` | the page, the marker, the as-built page and the registry row in one diff; `7` | R |

---

## 7. Role contributions — what each role gave, and where it stands

| Role | Contribution | Status |
| --- | --- | --- |
| `team_lead` | Consolidated pass (v3) and the review verdict (v4): REVISE-AGAIN on v3, the staging-plan reading, the OD re-classification, T-0, the I2 split, the placement contradiction, the registry arithmetic | Delivered twice; **no further revision owed** |
| `spec_specialist` | Framing (v3) and the gate follow-up (v4): the mirrors are outside the pin, `### 11.5` is the only admissible home, `R-A-20` is the first free ID, two test files were missing from I2's ownership, the split costs a second verdict cycle | Delivered; **gate verdict: pass for the mirror/documentation scope, withheld for I2b–I6** |
| `analyst` | Six excluded capabilities, `--no-stdin`'s missing clause, the changelog contradiction, the missing `recommended` field, the increment order, the two `R-OG`-free findings | Delivered; corrected the Lead on six points |
| `architect` | **Local process, not container**; module boundary and dependency direction; the sanctioned `ReadStore`; one bind literal; no script; the `§4` file list obligation | Delivered; ruling final (rule 1) |
| `dba_dwh_specialist` | The store measured: `mode=ro` works on a current schema, `ALTER` fails, no `user_version`, WAL refused, `drop_run`'s delete list, the register columns | Delivered; corrected the Lead on five points |
| `itso` | Six zero-tolerance items and the binding wording; the mask-norm anchor; **a scoped verdict now** — I1a/I1b/I2a/I3 admitted with conditions `IT-C1`…`IT-C12`, I4–I6 withheld under `IT-N3`; the `0777` disclosure; OD-2 cannot be self-owned | Delivered; **WITHHELD for every listener, ADMITTED for the socket-free set** |
| `developer` | Feasibility, ownership, the interpreter paths, the empty `runs` table, what is refused | Delivered; one of its own claims was refuted and one was corrected (§8.2) |
| `tester` | The guard tests are **green**, not red; the 13-row matrix; the corrected AC set; the finding that three of five `BLK-*` rows were not genuine; PLAN-REJECT narrowing to PLAN-ACCEPT for the staging set | Delivered; two of its correction claims were themselves refuted (§8.2) |
| `documentalist` | The withdrawal notice wording, the two changelog annotations, the task-note skeleton, the eight live dead citations, the index convention, the per-refused-surface rule | Delivered |
| `product_designer` | **Design impact: MATERIAL**, confirmed on review; the seventh-surface correction; no automatic refresh; `(recommended)` as text; live region refused; per-increment impact; five gaps in its own record | Delivered; **material, not no-impact** |

No required role was unavailable. Independence gaps remain and are stated (§8.1).

---

## 8. Reconciled review findings

### 8.1 Gaps that no increment closes

| Gap | Impact |
| --- | --- |
| The `tester` and the `itso` have not verified one synchronized commit — there is no commit to verify yet | No verification claim and no security verdict above the scoped one until they sign the same SHA. |
| `.acp-orchestrator/` and `state.sqlite3` measure `0777`; `state.py:66,74` cannot make the mode stick on this mount | Every local process can rewrite the control plane today. Under `IT-N2` a listener must refuse to start at `0777`, so I4–I6 ship blocked until the modes are fixed on the host or the residual is accepted (`OD-2`). |
| No seeded store exists and the `runs` table is empty | Resolved for the register by synthetic fixtures (AC-20 is runnable); `status`/`show`/`transcript` against a real run stay `B` |
| Real assistive-technology traversal is unavailable | Structure, contrast, 320 px reflow and 200 % zoom are measurable headlessly; NVDA/JAWS traversal stays declared blocked |
| The ITSO's tracked CVE-2026-12890 (sqlite3 `PRAGMA`) is unresolved | Owed before the I3 commit (AC-27), not blocking I1a–I2a |
| `docs/plans/achat-web-cli-review.md` and other concurrent runs own files in this tree | Untouched; every landing names its own files |

### 8.2 Corrections this review applies — including to the reviewers

| Claim | Correction |
| --- | --- |
| v3: "I1 and I2 need no authority write" | I2 is a write. The no-write set is I0, I1a, I1b, I1c, I2a, I3. |
| v3: I4 in `orchestration/web/`, amending `test_static_scans` | Refused: `tests/test_static_scans.py:80-81` and `SEC-05`. `orchweb/` instead, with its own scan module and a `pyproject.toml` include row. |
| v3 / `PD-01`: "the seventh surface" with a check for `6` | The unregistered `agent-monitoring` surface is the sixth; the web surface is the seventh. Counts `5 → 6` (I1c) `→ 7` (I4). One surface per commit. |
| v3: `R-A-30`…`R-A-40` "reserved to another plan" | No reservation exists; `R-A-20` is the first free ID. The ITSO's identical range claim is withdrawn with it. |
| `DV-01` (plan step): the scans cover two roots, so a third root "passes silently" | `achat/` is already a third scanned root, in its own module (`tests/test_achat_static_scans.py:27,88`). The true statement: no *single* scan enumerates every root, so a **new** root is unseen. `AC-12` is rewritten. |
| `tester` (review): `PY -m unittest tests.<module>` fails because `tests/` has no `__init__.py` | **Refuted:** `PY -m unittest tests.test_spec_blob_pin` → `Ran 26 tests`, OK at `623152e`. The plan keeps both command forms. |
| `tester` (review): no browser on this host, `BLK-WEB-RENDER` absolute | **Refuted:** `/home/mike/.local/bin/chromium` exists; structure, contrast, reflow and zoom are measurable; only real AT traversal is blocked. |
| `tester` (review): `AC-04` today counts `8` | The `spec/*.md` + `agents/` scope counts `8`; `CHANGELOG.md` carries `9` more that are annotated rather than rewritten; 94 exist in total across `.md`, and the 77 in historical notes stay. |
| `tester` (review): `BLK-DOCKER-RUN` is environmental | It is authorisation and `AR-02` scope, recorded as `N/A`. |
| `spec_specialist` (review): OD-6's profile half is the operator's | Auto: a path repair changes no obligation; the `itso` reviews the diff. |
| Plan step: the mask norm is `§11.3` | `§16.8 R-A-03` (`:1597`). |
| Plan step: the exclusion at `:283-284`/`:286` | `§2` span `:282-285`; the phrase is at `:284`. |

### 8.3 The product designer's scope check (asked of this step)

The request names seven human-facing surfaces, a terminal presentation and the tkinter GUI. Internal-behaviour-only work would have justified "no impact"; this does not. **Material is the right call**, and the recorded contribution holds — with five gaps this review found in it: the transcript follow pane, the `agents/*.md` browser, the "déclencher un flux" element (now refused in §2.2 row 9), the provider and Ollama extras, and the statement that `/api/hub/*` is **design no-impact** rather than unmentioned. Its own ID sequence also skips `PD-07`…`PD-10`; recorded, not repaired.

Per increment: **I0 no impact · I1a no impact · I1b no impact · I1c material · I2a no impact · I2b no impact · I3 material (terminal presentation) · I4 material · I5 no impact · I6 no impact.**

### 8.4 What this plan does not claim

It does not claim the request is implementable as written. It claims no container result, no test count for unwritten code, no scan result and no accessibility conformance. It asserts no security verdict above the scoped one the ITSO issued at `2df8299c` / 3304. It does not resurrect the withdrawn component spec, and it does not carry the prior plan's findings forward — §8.2 records every correction.

**Governance status of this phase:** four review consultations in two waves over nine reused plan-step consultations · six increments runnable on the authority in force · four conditional on `OD-1`, two of those also on `OD-2` · spec gate now a task (I0) · ITSO scoped verdict in hand, listeners withheld · implementation authorisation not granted · files written by this step: this plan, its review record, one changelog bullet, and nothing else.
