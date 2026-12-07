# Proposed plan — orchestrator GUI re-entry (revision v3, plan step)

| Key | Value |
| --- | --- |
| Status | **Proposed plan, prepared read-only by the plan step.** Submitted for the console's approval; the console owns approval and the step transition. |
| Request | The operator request "Orchestrator GUI — miroir lisible par un humain (français)", the French mirror of a component specification. It names `spec/orchestrator_gui.spec` as "l'unique autorité". **That file is absent** (`ls spec/orchestrator_gui.spec` → *No such file or directory*); it was withdrawn at `bf2a923` (record: [`docs/tasks/acpgen-v2.3.0-release-cut.md`](../tasks/acpgen-v2.3.0-release-cut.md) §2.9). |
| Base | `bbb494c769439434be6811064a1eb8f0b0cd94fc`, branch `task/acpgen-v2.3.0`. Every measurement below was taken there. A concurrent run then landed `65fa900` (`docs/tasks/achat-web-cli-i0b.md`, +31 lines, its own note); `git diff --stat bbb494c..65fa900 -- spec/` → empty, so no figure here moves. That file is another run's and this plan stages none of it. |
| Authority pin | `spec/acpgen_and_monitor.spec` — `sha256` `2df8299c6e7de436aaf2ddd41203d0826e6f9564e8c9a5198dff48daa55c27dd`, **3304** lines, measured on disk and at the pinned commit `a0354c3`. It **differs** from the previous pin this component's pipeline recorded (`5364a72a…` / 3251 at `54903a7`). |
| Spec gate (rule 11) | **REQUIRED, WITHHELD.** `spec/` moved since this pipeline's last phase (3251 → 3304 lines, and the component text was deleted). `spec_specialist` framing verdict: the only carrier for this component is **a Part A §2 amendment** in the authority, re-issued at the blob it creates. No implementation phase may start on the current text. |
| Contributions | [`orchestrator-gui-reentry-contributions.md`](orchestrator-gui-reentry-contributions.md) — the nine consultations, their corrections and their binding wording. |
| Prior plan | [`orchestrator-gui-plan.md`](orchestrator-gui-plan.md) revision v2 was written when the component spec still existed. The withdrawal voided its sequencing ruling and its amendment target; §8 records exactly what survived. It is **not** superseded silently. |
| Mode | read-only. No file under `spec/`, `orchestration/`, `acpgen/`, `tests/`, `docs/design/` was written by this step. |
| Language | Committed content is English (`AGENTS.md`, "Language"); operator decisions in §4 are French. |

---

## 0. What this plan delivers, in one page

The request cannot be implemented, and cannot even be gated, against the text it names as its authority. Under the authority **in force**, three independent constraint sets refuse the requested surface as specified:

1. **Part A §2** puts *"A web interface, and any interface other than the L5 local desktop monitoring GUI (§16) … **no sockets, no network listener**"* out of scope (`spec/acpgen_and_monitor.spec:283-284`).
2. **Part B §20.2 `V7`–`V15`** bounds the only loopback HTTP surface that exists: literal `127.0.0.1`, one per-run token never in a body, **exactly** `GET /` and `GET /about`, `POST` → 405, `default-src 'none'`, no `<script>`, no form, no route reaching a command or a file.
3. **Part A §10.2 / §10 item 5** accept three operator gestures and one state-changing GUI action, and forbid the console to read or forward credentials.

Add three measured facts that no design can talk away: the console state **cannot be mounted read-only** (`orchestration/state.py:64-77` runs `mkdir`, `chmod`, DDL and migrations on every open); the **questions the page must display do not exist as data** (`backends.py:129-143` carries `{question, choices}` only — no `recommended`, no answer register); and **no hub protocol exists** (`git grep "api/hub"` → zero Python hits).

So this plan proposes **three increments that need no authority write and ship real value**, then **four conditional increments** that exist only after an approved Part A §2 amendment:

| # | Increment | Authority write? | Value |
| --- | --- | --- | --- |
| I1 | **The truth landing.** The mirrors stop asserting a surface that does not exist; eight dead citations are corrected; the changelog stops describing a withdrawn component as shipped. | **No** — mirrors, docs, changelog, a role profile. No pin move, no ITSO re-verdict. | Removes the repository's two-truths contradiction. |
| I2 | **The normative home of what already ships.** Part A gains the `--no-stdin` clause it is missing, plus the clauses the increments below need. | Yes, Part A §11 (+ §2 scope wording). | A shipped behaviour stops living only in a withdrawn mirror. |
| I3 | **The questions a run is blocked on become data.** A register with numbered options, the `recommended` flag, and a console verb that prints them. | Covered by I2. | Useful with no browser at all; prerequisite of any hub or page. |
| I4 | **A local read-only surface** over runs, steps, transcripts and the questions register, served by a **local process**, not a container. | Conditional on `OD-1`, `OD-2`. | The request's core read value, within `V7`–`V13` invariants. |
| I5 | **Design registration** of the new surface, and of the seventh surface that ships unregistered today. | Conditional on `OD-1`. | `docs/design/` tells the truth; the checklist test stays green. |
| I6 | **Hub read API** (`status`, `questions`, `jobs`) with a per-call audit row. | Conditional on `OD-1`, `OD-3`. | An external hub can read without scraping. |
| I7 | **Hub answer delivery**, single-use token, one transaction. | Conditional on `OD-1`, `OD-3`. | Closes the loop the request describes. |

**The container is refused** — by the Architect's ruling (`AR-02`, `AR-04`), which is final under Strict Decision Rule 1: the agents, the git tree and the state all live on the host, a container namespace hides what the surface must read, and no `Dockerfile` is tracked. The operator may override that ruling explicitly; §4 `OD-2` asks.

**The tester's phase verdict is PLAN-REJECT for the request as specified**, and PLAN-ACCEPT only for I1–I3 plus the amended surface of I4–I7. That is recorded rather than smoothed over.

---

## 1. Measurements this plan rests on

| Measurement | Command | Value |
| --- | --- | --- |
| Named authority absent | `ls spec/orchestrator_gui.spec` | *No such file or directory* |
| Withdrawal | `git log --oneline -1 -- spec/orchestrator_gui.spec` | `bf2a923 docs(release): withdraw the orchestrator_gui spec …` |
| Mirrors still tracked | `git ls-files spec/ \| grep orchestrator_gui` | 2 rows (`…md`, `…fr.md`) |
| Authority pin | `sha256sum`; `wc -l` | `2df8299c…` / `3304` |
| Pin carrier agrees | `sed -n 89,93p tests/test_spec_blob_pin.py`; `git show a0354c3:spec/acpgen_and_monitor.spec \| sha256sum` | same pair, same blob |
| Web interface excluded | `grep -n "no sockets, no network listener" spec/acpgen_and_monitor.spec` | 1 hit, `:286` |
| Only loopback surface that exists | `git grep -n "import http.server"` | `acpgen/gui.py:46` only |
| Network scans cover two roots only | `sed -n 18,26p tests/test_static_scans.py` | `acpgen/`, `orchestration/` |
| A third root would pass silently | same, `_scanned(…)` call list | no third root |
| Read-only reader already exists | `sed -n 303,320p achat/monitoring/state.py` | `ReadStore`, `mode=ro`, `query_only` |
| Store writes on open | `sed -n 60,77p orchestration/state.py` | `mkdir`, `chmod 0o700`, `executescript`, DDL |
| Schema has no questions/answers/audit | `grep -n "CREATE TABLE" orchestration/state.py` | 7 tables, none of them |
| No `recommended` in the envelope | `grep -c recommended orchestration/backends.py` | `0` |
| State directory mode | `ls -ld .acp-orchestrator` | `drwxrwxrwx` |
| No container assets | `git ls-files \| grep -ci docker` | `0` |
| Changelog contradiction | `sed -n 404,420p CHANGELOG.md` vs `:689-705` | "gains the hub REST API" vs "no surface it described exists" |
| Console verb is `list`, not `runs list` | `grep -n "\"list\"" orchestration/__main__.py` | present |
| Interpreter | `./.venv/Scripts/python.exe -V` | `3.14.7` (bare `python` is 3.11.16) |

---

## 2. Scope

### 2.1 In scope

1. **I1** — the truth landing: mirror banners, eight dead citations, changelog annotations, the task note.
2. **I2** — the authority write that gives `--no-stdin` its normative home and carries the clauses I3–I7 need, under the blob-pin procedure.
3. **I3** — the questions/answers register, its schema, its console verb, its redaction.
4. **I4–I7** — the local read-only surface, its design registration, the hub read API, the hub answer route — **only** after approval of `OD-1`.

### 2.2 Out of scope, with the clause that refuses it

The Documentalist requires one row per refused surface, naming the refusing clause and the follow-up owner (`DOC-12`).

| Refused | Refusing text | Owner of the follow-up |
| --- | --- | --- |
| A container-served web surface, a published port, `docker build`/`docker run`, "read-only state mount" | Part A §2 (`:283-284`); `AR-02` (architect ruling); no tracked `Dockerfile`; the store writes on open | `architect` — reopen only with a written Part A §2 amendment **and** a store-reader contract |
| Provider API-key entry, replacement or removal from a page | Part A §10 item 5 (*Secrets*); `SEC-03`/`IT-N3` | `itso` — never; the key is entered through the provider CLI on the host |
| Editing `agents/*.md` from a browser, even behind a draft | `SEC-04`; eleven self-binding governance profiles | `itso` — the profile view is GET-only |
| Any HTTP route that mints, extends or lists a token | Part A §10.2; `SEC-02`, `AR-04` | `itso` — token minted by a separate `issue-token` invocation |
| Ollama start / stop / pull / uninstall / measure from a page | Part A §10.2; `SEC-06`; `CALL_DENYLIST` forbids `shell` under `orchestration/` | `itso` — display-only card at most, `OD-5` decides |
| Replacing or removing the tkinter monitoring GUI | `PD-02`; Part A §16 owns it; `V7`–`V15` govern `acpgen gui` only | `product_designer` — additive only |
| Any `0.0.0.0` bind, any address read from the environment or from configuration | `V7` (`:2984-2989`); `AR-03` | `architect` |
| Any `<script>`, `<form>`, `<input>`, `<button>`, `<meta http-equiv="refresh">`, inline style block, external URL | `V11`/`V12` (`:3005-3023`); `AR-05`; `PD-11` | `product_designer` |
| A 1-second auto-refresh | WCAG 2.2 SC 2.2.2; `PD-03`/`PD-11` | `product_designer` |
| The `spec/monitoring.spec` GUI (`achat monitor`) | the request's own words; Part C pointer `R-A-07` | nobody — out |
| Any change to the content of the eleven role profiles | `SEC-04` | `itso` |

---

## 3. Decisions

### 3.1 Resolved by an active rule (recorded as `auto`, with the determining rule)

| Decision | Resolution | Determining rule |
| --- | --- | --- |
| Where this component's normative text lives | A **Part A §2 amendment** in `spec/acpgen_and_monitor.spec`; no new component spec | withdrawal record §2.9 + `AGENTS.md` one-authority |
| Container or process | **Local process.** A container namespace hides the host agents and the host state | rule 1 — `AR-02` (architect final); operator override available as `OD-2` |
| Route surface | Read-only `GET` routes plus one token-gated `POST` per mutating act; no token-minting route, no `PUT`/`PATCH` | rule 1 — `AR-04`, `AR-05`; rule 2 |
| Refresh | **No automatic refresh at all** — one `Reload run status` link and a server-rendered `Status as of <UTC ISO-8601>` line. Not even a toggle: no script and no form may be served | rule 3 — `PD-11`; rule 2 — `V11`/`V12` |
| Where the reader lives | A new top-level package plus a single-file read store; no network import under `orchestration/` | rule 1 — `AR-01`, `AR-N2`; rule 2 — `SEC-05` |
| How the store is read | `mode=ro`, `query_only=ON`, no WAL, fresh connection per poll, **never** `Store()` in a request handler | `DBA-01`/`DB-N1`, `IT-N1` |
| Mask before render | Every served line passes the authority's mask norm (`§16.8 R-A-03`, `:1597`) | rule 2 — `SEC-01`, `SEC-08` |
| Token delivery | Header only; refuse `Origin`/`Cookie`/`Authorization`; no CORS header; V13 generic body | rule 2 — `IT-N4` |
| `recommended` presentation | Numbered `<ol>` items, the endorsed one carrying the literal text `(recommended)` — never colour or weight alone | rule 3 — `PD-13` |
| Design registration | The intent page, `surface:` marker, as-built page and registry update land in **the same commit** as the surface | rule 3 — `PD-12` |
| `--no-stdin` | Gains its Part A clause; it stays in code | rule 4 + rule 11 — `DOC-08` |
| The withdrawn component | It re-enters only through the Part A gate; this plan does not resurrect it | rule 4 — note §2.9 |

### 3.2 Outstanding — operator decisions (French, as `agents/team_lead.md` rule 6 requires)

Each of these is an authorisation the request does not itself contain, or a choice between two operationally valid options that no rule and no endorsed recommendation resolves.

**OD-1 — Autoriser l'écriture normative qui ouvre la surface ?**
Part A §2 exclut aujourd'hui toute interface web (`:283-284`). Sans cette autorisation, seuls I1, I2 et I3 sont livrables.
1. **Recommandé** — Autoriser l'amendement Part A §2 (périmètre de la surface locale, invariants `V7`–`V13` repris) puis livrer I1, I2, I3, I4, I5, I6, I7.
2. Autoriser plus tard : livrer I1, I2, I3 maintenant, la surface ensuite.
3. Refuser : garder la console et la GUI tkinter §16 comme seules interfaces, et livrer I1 + I3 seulement (le registre de questions reste utile en console).
4. Autre.

**OD-2 — Confirmer le refus du conteneur, ou passer outre ?**
L'Architecte conclut qu'un conteneur ne peut pas héberger ce plan de contrôle : les agents, l'arbre git et l'état vivent sur l'hôte. Sa recommandation est finale (règle 1) ; seule une décision explicite de votre part la renverse.
1. **Recommandé** — Confirmer : processus local. Aucun conteneur, aucun port publié.
2. Passer outre : autoriser un conteneur, ce qui exige en plus la levée de `V7` et un volume d'état inscriptible (nouvel amendement, nouveau verdict ITSO).
3. Autre.

**OD-3 — Acceptation de risque : une écoute sur la boucle locale**
Toute surface en écoute est joignable par chaque processus local, et par un conteneur en `--network host` ou via la redirection de boucle locale WSL2. L'ITSO ne peut pas accepter ce résidu lui-même, et aucun verdict ITSO n'est en vigueur au blob livré.
1. **Recommandé** — Accepter, nominativement et borné dans le temps : propriétaire `itso`, condition de réouverture « l'hôte exécute un conteneur non fiable, ou la surface gagne une authentification », exposition déclarée dans la note de tâche.
2. Refuser le résidu : aucune écoute ; I4–I7 abandonnés.
3. N'autoriser que les routes de lecture, aucune route mutante, jusqu'à ce qu'une authentification existe.
4. Autre.

**OD-4 — Sort des deux miroirs `spec/orchestrator_gui.md` et `spec/orchestrator_gui.fr.md`**
Ils sont suivis par git, décrivent une surface inexistante, et le `CHANGELOG` les cite comme documentation de deux comportements.
1. **Recommandé** — Retrait complet, avec une ligne `Removed` au `CHANGELOG` et le renvoi à la note du cut (§2.9) : le contenu supplanté reste documenté, jamais supprimé en silence.
2. Bandeau « non en vigueur » en tête des deux fichiers, contenu conservé.
3. Les conserver tels quels (le dépôt continue d'affirmer deux vérités).
4. Autre.

**OD-5 — Périmètre de la carte « Fournisseurs IA » et d'Ollama**
L'autorité en vigueur n'énonce aucune de ces deux pages ; elles n'existent que dans un miroir retiré. Aucune règle ne tranche s'il faut les écrire.
1. **Recommandé** — Les abandonner pour cette exécution ; la page « Fournisseurs » décrit un état que la surface ne peut pas lire sans sortir de l'autorité.
2. Les écrire en **lecture seule** (fournisseur, version installée, état d'authentification, aucun champ de clé, aucun bouton) dans un incrément séparé, avec son propre passage en spec.
3. Écrire aussi la carte Ollama en lecture seule.
4. Autre.

**OD-6 — Les huit citations mortes et `agents/spec_specialist.md`**
Huit pages vivantes citent encore `spec/orchestrator_gui.spec`, et le profil `spec_specialist` ordonne de le maintenir aligné.
1. **Recommandé** — Corriger dans I1, dans le même commit, par leur propriétaire (miroirs : `spec_specialist` ; changelog et index : `documentalist`).
2. Ticket séparé, I1 ne touchant que les deux miroirs.
3. Autre.

**OD-7 — Version visée**
`v2.3.0` est livré ; ce plan ne revendique aucune version et n'ouvre aucune branche `vX.Y.Z`.
1. **Recommandé** — Aucune version : livrer sur `task/acpgen-v2.3.0`, la question se pose au prochain cut.
2. Viser `v2.4.0` et écrire `docs/releases/v2.4.0.md` à la fin de l'exécution.
3. Autre.

---

## 4. Increments

Conventions: `PY = ./.venv/Scripts/python.exe -B` (win64; POSIX `.venv/bin/python -B`), run from the repository root; tests from `tests/`. `-B` so no `__pycache__` enters the tree.

### I1 — "The repository stops asserting a surface that does not exist"

- **User outcome:** one read of `spec/` and of the changelog no longer presents two incompatible control planes; a reader of the mirrors cannot mistake them for authority.
- **Owner:** `spec_specialist` (the six `spec/*.md` mirrors and `agents/spec_specialist.md`), `documentalist` (CHANGELOG, `docs/README.md`, task note). Disjoint files, one landing.
- **Dependencies:** `OD-4`, `OD-6`. **No authority write, no pin move, no ITSO re-verdict.**
- **Changes:** a withdrawal notice as line 1 of both `spec/orchestrator_gui.*.md` (wording in the contributions file, `DOC-01`); correction of the eight dead citations; two appended `**Citation corrected:**` / `**Not in force:**` annotations in `CHANGELOG.md` (never a deletion, never a new heading); one row in `docs/README.md`'s conventions for the withdrawal-notice template; `docs/tasks/orchestrator-gui.md` created.
- **Preview:** the diff plus four measurements.
- **Test steps and expected result:**
  - `git ls-files spec/ | grep -c orchestrator_gui` → `0` if OD-4 option 1, `2` with banners if option 2; either way `head -1` of each file is a notice, not a title.
  - `grep -rn 'orchestrator_gui\.spec' spec/*.md agents/ | grep -vc '^spec/orchestrator_gui'` → `0` (today `8`).
  - `grep -c '^## ' CHANGELOG.md` → `1` (unchanged); `git diff --stat CHANGELOG.md` → insertions only.
  - `PY -m unittest tests.test_release_docs tests.test_spec_truthup` → OK.
- **Gate:** `documentalist` review + `tester`.

### I2 — "What already ships gains its normative home"

- **User outcome:** `--no-stdin` is a requirement a reader can find in the authority, and the clauses the next increments need exist before their code does.
- **Owner:** `spec_specialist` — sole writer of `spec/acpgen_and_monitor.spec` and of `tests/test_spec_blob_pin.py`.
- **Dependencies:** `OD-1` (for the surface clauses), the approved wording of the contributions file. **Moves the pin → spec gate at the new blob → ITSO re-verdict owed at that blob before the next landing.**
- **Changes:** Part A §11 gains the `--no-stdin` clause; Part A §2 gains the scope wording that admits the local read surface (or records its refusal, per `OD-1`); the register and audit clauses; the route and mask invariants modelled on `V7`–`V13`. Clause IDs are minted by the `spec_specialist` at the write — `R-A-30`…`R-A-40` are reserved to another plan, so the plan states provisional IDs only.
- **Preview:** the diff, plus `git rev-parse HEAD`, `sha256sum`, `wc -l` before and after.
- **Test steps and expected result:**
  - `grep -c no-stdin spec/acpgen_and_monitor.spec` → `≥1` (today `0`).
  - `PY -m unittest tests.test_spec_blob_pin` → red **before** the re-pin, OK **after** it (that red is the mechanism).
  - `git status --porcelain -- spec/` → empty at the landing commit.
- **Gate:** spec gate at the new blob; **ITSO verdict re-issued at the new blob**; `documentalist`.

### I3 — "The questions a run is blocked on become data"

- **User outcome:** an open operator decision or clarification question is persisted with its numbered options and the endorsed one marked, and one console verb prints them; a step blocked on them says so.
- **Owner:** `developer` — `orchestration/state.py`, `orchestration/views.py`, `orchestration/__main__.py`, `tests/test_orchestration_questions.py`.
- **Dependencies:** I2 (the clause), `DBA` schema contract.
- **Changes:** the register tables (`ordinal`, `label`, `recommended` 0/1, `answer`, `answered_at`, `answered_by`; the audit row), a migration that survives the existing delete list, `ON DELETE CASCADE` or an explicit delete inside `drop_run`'s transaction, `recommended` added to the question envelope in `backends.py`, one verb rendering through `views.py`.
- **Preview:** a seeded temporary store; `PY -m orchestration questions R-1`.
- **Test steps and expected result:**
  - empty case → the empty-state sentence, exit 0; one question with three options → three numbered rows, exactly one `(recommended)`.
  - two `recommended` markers in one question → the test reddens by design.
  - after `drop run`: `select count(*) from <new> where run_id not in (select id from runs)` → `0` and `PRAGMA foreign_key_check` empty.
  - `PY -m unittest tests.test_orchestration_phase` → OK (the phase behaviour is not touched).
- **Gate:** `tester` + `itso`.

### I4 — "Open a page and see the run flow" *(conditional on `OD-1`)*

- **User outcome:** runs, per-step status, a transcript view and the open decisions, every line masked, refreshed only when the operator asks.
- **Owner:** `developer` — `orchestration/web/{__init__,server,pages}.py`, `orchestration/readstore.py`, one test module per behaviour, and the single amendment of `tests/test_static_scans.py`.
- **Dependencies:** I2, I3, `AR-01`/`AR-02`/`AR-N2`, `PD-11`.
- **Changes:** one socket importer (`server.py`), `readstore.py` the only other `sqlite3` knower, pages rendered through the `views.py` projection with an HTML adapter, `Host` allowlist, method discipline, `V11` headers, V13 refusals, no script and no form.
- **Preview:** `PY -m orchestration web --port 0` on a seeded workspace; the startup line prints the loopback URL once.
- **Test steps and expected result:**
  - `Host: 127.0.0.1:<port>` → 200; `Host: 0.0.0.0:<port>` or absent → 403; `POST /` → 405 with `Allow: GET, HEAD`; `GET /nope` → 404; no 3xx.
  - a seeded `password=…` transcript line → `***REDACTED***`, and `grep -c hunter2` over the served bytes → `0`.
  - `grep -rEi 'http-equiv="refresh"|<script|<form|<input|<button' orchestration/web/` → `0`.
  - `git grep -c "Store(\|worker_lock\|consume_token" -- orchestration/web` → `0`.
  - `PY -m unittest tests.test_static_scans` → OK, with the network equality naming each permitted module and a planted second importer failing it.
- **Gate:** `tester` + `itso` + `product_designer`.

### I5 — "The design registry tells the truth" *(conditional on `OD-1`)*

- **User outcome:** the new surface has an intent page and an as-built record before it ships, and the seventh surface that already ships unregistered stops being invisible.
- **Owner:** `product_designer` — `docs/design/*`, `tests/test_design_checklist.py`, `tests/test_design_asbuilt.py`.
- **Dependencies:** I4's route list.
- **Test steps and expected result:** `grep -rh '^surface:' docs/design | wc -l` → `6`; `PY -m unittest tests.test_design_checklist tests.test_design_asbuilt` → OK; the as-built page carries the evidence-status labels and no conformance word.
- **Gate:** `documentalist` + `tester`.

### I6 — "A hub reads status, questions and jobs" *(conditional on `OD-1`, `OD-3`)*

- **Owner:** `developer` — `orchestration/web/hub.py`, its test module. **Dependencies:** I3, I4.
- **Test steps and expected result:** the three GET routes with a valid token → JSON; without → 403 with the generic body; `Origin: https://evil.test` → 403; exactly one audit row per call, masked through the authority's mask norm.
- **Gate:** `tester` + `itso`.

### I7 — "A hub delivers one answer, once" *(conditional on `OD-1`, `OD-3`)*

- **Owner:** `developer` — the same module, body only. **Dependencies:** I6.
- **Test steps and expected result:** a valid token → the answer is recorded and the token consumed in one transaction; replay → 403 with `tokens.used = 1`; a token minted for another run → 403.
- **Gate:** `tester` + `itso`.

---

## 5. Task order, ownership, gates

| Task | Owner | Files owned exclusively | Depends on | Gates |
| --- | --- | --- | --- | --- |
| T-1 = I1 | `spec_specialist` + `documentalist` | `spec/*.md` mirrors, `agents/spec_specialist.md` / `CHANGELOG.md`, `docs/README.md`, `docs/tasks/orchestrator-gui.md` | `OD-4`, `OD-6` | documentalist, tester |
| T-2 = I2 | `spec_specialist` | `spec/acpgen_and_monitor.spec`, `tests/test_spec_blob_pin.py` | `OD-1` | spec gate at the new blob, ITSO re-verdict |
| T-3 = I3 | `developer` | `orchestration/state.py`, `views.py`, `__main__.py`, `backends.py`, new test module | T-2 | tester, itso |
| T-4 = I4 | `developer` | `orchestration/web/*`, `orchestration/readstore.py`, `tests/test_static_scans.py`, new test modules | T-2, T-3 | tester, itso, product_designer |
| T-5 = I5 | `product_designer` | `docs/design/*`, `tests/test_design_checklist.py`, `tests/test_design_asbuilt.py` | T-4 | documentalist, tester |
| T-6 = I6 | `developer` | `orchestration/web/hub.py`, new test module | T-4 | tester, itso |
| T-7 = I7 | `developer` | `orchestration/web/hub.py` (bodies only), new test module | T-6 | tester, itso |

One writer per file. `state.py` and `spec/` are each closed after their task. `tests/test_static_scans.py` has exactly one writer (T-4). T-6 and T-7 add route **bodies**, never paths; a declared path whose body is absent answers 404 rather than raising. Concurrent writers stay in separate worktrees on `task/og-*` branches cut from the post-T-2 HEAD by full SHA. The `tester` and the `itso` verify the **same synchronized commit** in sessions independent of each other.

---

## 6. Acceptance checks

`R` = runnable on this host today; `B` = environment-blocked and to be reported as blocked, never as measured.

| # | Verifies | Command | Expected | |
| --- | --- | --- | --- | --- |
| AC-01 | the named authority is absent | `git ls-tree --name-only HEAD spec/ \| grep -c orchestrator_gui.spec` | `0` | R |
| AC-02 | the withdrawal is recorded | `git log --oneline -1 -- spec/orchestrator_gui.spec` | `bf2a923 …` | R |
| AC-03 | the mirrors no longer assert authority | `head -1 spec/orchestrator_gui.md spec/orchestrator_gui.fr.md` | a notice line, not a title | R |
| AC-04 | no live page cites a withdrawn path | `grep -rn 'orchestrator_gui\.spec' spec/*.md agents/ \| grep -vc '^spec/orchestrator_gui'` | `0` (today `8`) | R |
| AC-05 | the changelog contradiction is annotated, not deleted | `git diff --stat CHANGELOG.md`; `grep -c '^## ' CHANGELOG.md` | insertions only; `1` | R |
| AC-06 | the pin pair, before and after the write | `git rev-parse HEAD`; `sha256sum spec/acpgen_and_monitor.spec`; `wc -l` | `bbb494c` / `2df8299c…` / `3304` at the base commit, restated after each `spec/` write | R |
| AC-07 | the pin test reddens then greens | `PY -m unittest tests.test_spec_blob_pin` | fails before the re-pin, OK after | R |
| AC-08 | `--no-stdin` has a normative home | `grep -c no-stdin spec/acpgen_and_monitor.spec` | `≥1` (today `0`) | R |
| AC-09 | the surface stays excluded until amended | `grep -c "no sockets, no network listener" spec/acpgen_and_monitor.spec` | `1` before T-2, `0` after | R |
| AC-10 | one masker, one renderer | `git grep -c "redact" -- orchestration/*.py`; `git grep -c "views\." -- orchestration/web` | one mask path; pages go through the projection | R |
| AC-11 | no socket under `orchestration/` | `PY -m unittest tests.test_static_scans` | OK, allowlist an exact named set | R |
| AC-12 | a third root cannot dodge the scan | `grep -rn "modules_importing(" tests/*.py` | ≥3 roots after T-4 | R |
| AC-13 | no hub route exists today | `grep -rn "do_POST\|/api/hub" --include=*.py acpgen/ orchestration/ \| wc -l` | `0`; the three GET routes after T-6 | R |
| AC-14 | mutation refused without a token | `PY -m unittest tests.test_orchestration_web_tokens` | 403 with the generic body | R |
| AC-15 | masked reads | `grep -c hunter2 <served bytes>` | `0`, and `***REDACTED***` present | R |
| AC-16 | no script, form, input, button, refresh | `grep -rEi 'http-equiv="refresh"\|<script\|<form\|<input\|<button' orchestration/web/` | `0` | R |
| AC-17 | the design registry counts | `grep -rh '^surface:' docs/design \| wc -l` | `5` today, `6` after T-5 | R |
| AC-18 | the phase behaviour is untouched | `PY -m orchestration start RUN_ID --phase prod` | exit 1, exactly `Error: --phase is set when the run is created; create a new run to change it.` | R |
| AC-19 | the `issue-token` operand rule is untouched | `PY -m orchestration issue-token --sandbox S sandbox_run` | exit 1, exactly the `--phase` operand error | R |
| AC-20 | the register and audit reads | `PY -m unittest tests.test_orchestration_questions` | OK, incl. the `drop run` cascade | B `BLK-STORE` until a seeded fixture exists |
| AC-21 | state directory and file modes | `ls -ld .acp-orchestrator`; `stat -c '%a' …/state.sqlite3` | `0700`/`0600` — `777` today, unobservable as a mode test | B `BLK-POSIX-MODE` |
| AC-22 | contrast, zoom, reflow, screen reader | browser and assistive-technology pass | declared blocked | B `BLK-WEB-RENDER` |
| AC-23 | container build, publish, SIGTERM | `docker build`/`run`/`stop` | not applicable — no container in this plan | B `BLK-DOCKER-RUN`, `BLK-SIGTERM` |
| AC-24 | the console still starts | `PY -m orchestration --help` | exit 0 | R |

---

## 7. Role contributions — what each role gave

| Role | Contribution | Status |
| --- | --- | --- |
| `team_lead` | Framing, spec-gate verdict, twelve decisions resolved by rule, five open decisions, three-column reconciliation, the increments and the ownership split | Delivered (consolidated pass) |
| `spec_specialist` | Framing only (as assigned): deliverable type = a Part A §2 amendment; affected components; the pin consequence; the normative budget; the prior amendment register is re-mappable, not reusable | Delivered (framing); the write is withheld until `OD-1` |
| `analyst` | Scope, the four capability classes, the already-delivered phase behaviour, the changelog contradiction, the missing `recommended` field, the increment order | Delivered — corrected the Lead on six points |
| `architect` | Ruling: **local process, not container**; module boundary and dependency direction; the sanctioned `ReadStore` pattern; the two bind literals; no script; the Part A §4 file list | Delivered — ruling is final (rule 1) |
| `dba_dwh_specialist` | Measured the store: `mode=ro` succeeds on a current schema, the `ALTER` migration fails, `chmod 0700`, no `user_version`, WAL refused, `drop_run`'s delete list, the register columns | Delivered — corrected the Lead on five points |
| `itso` | Zero tolerance on six items; the binding clause wording; the mask-norm anchor correction (`§16.8 R-A-03`); **no verdict is in force at the shipped blob**; header-only tokens, `Origin` refusal, digest-pinned image, no outbound socket | Delivered — **verdict WITHHELD**; five points escalated |
| `developer` | Feasibility and ownership; the scan blind spot on a third root; the interpreter paths; the empty `runs` table; what is refused | Delivered — corrected the Lead on one point, and one of its own claims was refuted (§8.2) |
| `tester` | Guard tests are **green today**, not red; the 13-row matrix (9 runnable); environment blockers; independence protocol; **phase verdict PLAN-REJECT for the request as specified** | Delivered |
| `documentalist` | The withdrawal notices (exact wording); two changelog annotations; the task-note skeleton; the eight dead citations; the index convention that forbids an index row for a mirror; the per-refused-surface requirement | Delivered |
| `product_designer` | **Seventh** surface unregistered, not a sixth; no automatic refresh and no toggle; `(recommended)` as text; live region refused; the provider card without key fields; design registration in the same commit | Delivered — **design impact: material** |

No required role was unavailable. Two independence gaps remain, and they are stated rather than papered over (§8.1).

---

## 8. Reconciled findings, gaps, and what this plan does not claim

### 8.1 Gaps

| Gap | Impact |
| --- | --- |
| The `tester` and the `itso` have **not** verified one synchronized commit in independent sessions — this is a plan, and there is nothing yet to verify | No verification claim and no security verdict may be issued before they do, at the same SHA. `TS-05`, `IT-N3`. |
| The ITSO's consolidated pass ran against a proposed listener with no image, no scan and no test | Its verdict is **WITHHELD**; that holds until T-2's blob and the re-review. |
| No browser or assistive technology on this host | `BLK-WEB-RENDER`: contrast, zoom, reflow, focus ring, screen-reader traversal stay blocked. |
| No Dockerfile tracked, Docker execution not authorised here | `BLK-DOCKER-RUN`; the container is refused on architecture anyway (`OD-2`). |
| No seeded store; the `runs` table is empty | `status`/`show`/`transcript` and every register check are `BLK-STORE` until a fixture exists. |
| `docs/tasks/achat-web-cli-i0b.md` is modified in the tree by a concurrent run | Untouched, unstaged, owned elsewhere. |
| The `team_lead`'s runtime had no nested delegation, so its nine consultations ran in one session | Mitigated: this plan carries eight independent per-role consultations dispatched from the primary thread after that pass. The independence that still matters — tester and ITSO at one commit — is pending by construction. |

### 8.2 Corrections this plan applies to earlier assessments

| Claim | Correction |
| --- | --- |
| "The fixes are wanted" — the Lead read `spec/orchestrator_gui.spec` as a live request | It is withdrawn; only the mirrors survive, and they are not authority |
| The `developer` said the withdrawn text contained "a prohibition" of a provider page (`DE-N3`) | Refuted: `git show bf2a923^:spec/orchestrator_gui.spec \| grep -in provider` → one line, *"provider keys stay in the [host file]"*. The page is unspecified, not prohibited |
| The Lead listed five excluded capabilities then enumerated six (`AN-02`) | Six, and the binding text is double: Part A §2 **and** Part B §20.2 `V9`/`V10` |
| The Lead said four guard tests are red (`DV-01`, `TS-01`) | All four are **green** at `bbb494c`; they redden only on a naive implementation |
| The Lead cited the mask norm as §11.3 | It is `§16.8 R-A-03` (`:1597`); §11.3 is the recommendation register |
| The Lead said a sixth surface needs registration | A **seventh** already ships unregistered (`orchestration agent-monitoring`) |
| The Lead proposed "two declared bind literals" | With a local process, one literal (`127.0.0.1`) suffices; the second literal existed only for the refused container |
| The Lead numbered new clauses `R-A-16`…`R-A-23` | Those are reserved to another plan; the `spec_specialist` mints the numbering at the write |

### 8.3 What this plan does not claim

It does not claim the request is implementable as written, and it does not claim approval. It claims no container result, no test count, no scan result and no accessibility measurement. It asserts no security verdict: the ITSO is withheld and must be re-issued at the blob T-2 produces. It does not resurrect the withdrawn component spec. And it does not claim the prior plan's findings carry over — §8.2 records exactly what was corrected.

**Governance status of this phase:** nine consultations delivered in two waves plus a consolidated pass · increments I1–I3 deliverable without an authority write · I4–I7 conditional on `OD-1` · spec gate REQUIRED and WITHHELD · implementation authorisation not granted · files written by this step: this plan, its contributions file, one changelog bullet, and nothing else.
