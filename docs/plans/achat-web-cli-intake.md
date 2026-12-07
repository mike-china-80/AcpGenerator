# Intake — the `achat` web-purchase CLI, V1 (`I0a`)

Durable record of the clarification loop of this request: the framing, every
question with its numbered options and the answer taken, the register seed of
fourteen `REG-nn` rows, the four deviation rows, and the analyst's closure.
Written by the `documentalist` at increment `I0a` of
[docs/plans/achat-web-cli-plan.md](achat-web-cli-plan.md) revision v7, whose
§2 is the record each answer below cites.

| Key | Value |
| --- | --- |
| Run | The orchestration run of the `implement` step, branch `task/acpgen-v2.3.0`, tree `c3723b3` (`git rev-list --left-right --count origin/task/acpgen-v2.3.0...HEAD` → `0 8`). The branch is shared: another request's thread commits on it. |
| Request | [`spec/achat-web-cli.spec`](../../old_spec/achat-web-cli.spec) — 186 lines, French, sha256 `64d175dc17e0266397b5861cb4cd552c791171cd1ce509a6f49679c8411f2229`, **GRANTED as request scope only** and byte-unchanged (`D-10`). |
| Deliverable type | A command-line application: one console script `achat-web` plus `python -m achat_web`, one run of the existing monitoring store, and one standalone HTML report file opened through `file://`. Not a service, not a GUI, not an MCP surface (request §3). |
| Affected components | New package `achat_web/` (fifteen modules, no `actions.py`); `pyproject.toml` (two hunks, one commit); `achat/` **byte-unchanged**; `spec/acpgen_and_monitor.spec` (`C1`/`C2`); `AGENTS.md` (`I1a`); new `spec/achat-web.spec` (`I1`); `docs/**`; `tests/test_web_*.py` and `tests/fixtures/web/**`. |
| Governing spec | [`spec/acpgen_and_monitor.spec`](../../old_spec/acpgen_and_monitor.spec) is the release authority for procedure and version, at the committed blob `5364a72a…` / 3251 lines. The normative home of this component's rules, `spec/achat-web.spec`, does **not exist yet**: `I1` lands it, and `DEV-WEB-4` records that ordering departure. |
| Reference | [`spec/monitoring.spec`](../../old_spec/monitoring.spec) — `8140ed22…` / 127 lines, gate **GRANTED**, unchanged by this work. |
| Plan | [docs/plans/achat-web-cli-plan.md](achat-web-cli-plan.md) revision v7, approved by the operator through the orchestration console with the six consequences of its §10.4. |
| Contributions | [docs/plans/achat-web-cli-contributions.md](achat-web-cli-contributions.md) — the rule bodies and the ten consultations of `§34`–`§55`. |

## 1. Framing

The request describes a purchase assistant for a terminal. Read against the
repository, it is five separable pieces: criteria from a natural-language
intention, a source plan over a closed allowlist, fixture fetch and
normalisation, technical-sheet analysis with an integer note and a
justification, and two terminal gates in front of an action surface that V1
does **not** ship. The report is one static file with inline CSS and no external
resource.

Three clauses of the request meet a rule the repository already states, and each
is recorded as a named deviation in §4 rather than deleted: the command token
`achat`, which is the shipped monitoring console script; the report's "statut de
la commande" element, which no V1 path reaches; and request §2.5's cart and
order placement, which the payment rail's reservation `BLK-WEB-PAY` rules out.
A fourth departure is procedural: the plan's blocking rules are pinned in
`spec/achat-web.spec` at `I1`, after this approval, and not before the review.

The clarification loop ran inside the plan step, so this artefact is the durable
record of answers already taken rather than a transcript of a question round.
Where the record names the alternatives that were offered, they are reproduced
below; where it names only the answer, the list carries that answer and the
free-text option. No answer is re-opened here, and nothing below decides a rule
of plan §8.2.

## 2. Questions and answers

### Q-01 — the release authority's consignment clause

The authority's consignment clause names no component, no classification, no
owner and no expiry, and it can therefore discharge no reservation.

1. Keep the clause verbatim and record this work's approval outside the
   authority.
2. Amend the clause to a classified, time-bound, owned item (`R-A-15`), add a
   six-field consignment register (`### 11.3`) and a pointer to the component
   specification (`### 11.4`).
3. Amend only the pointer paragraph and leave the register out.

**Answer:** 2 — recorded as `OD-1` (a) in plan §2, carried by `D-44`, landed by
`C1`/`C2` at `I0b`.

### Q-02 — the console script name

`achat = "achat.cli:main"` already occupies the token the request uses.

1. Add the intention argument to the existing `achat` script.
2. Ship a separate `achat-web` script and `python -m achat_web`, leaving `achat`
   byte-unchanged.
3. Ship no console script and document module invocation only.

**Answer:** 2 — recorded as `OD-2`, resolved by rule 1 (the architect's final
recommendation) before being posed, so it is an approval act rather than a
choice; carried by `D-06`.

### Q-03 — the deviation that follows from Q-02

1. Cede the token silently and let the deviation surface only in code.
2. Record the narrowing as a named deviation `DEV-WEB-2` with `Expiry: none`
   and a reopen condition.

**Answer:** 2 — recorded as `OD-3`, resolved by rule 1 with the mechanism
settled by `OD-2`; carried by `D-96` and `AW-R-48`. The operator signs the
deviation at approval.

### Q-04 — the release number

1. Open `v2.4.0` now: the release document, the authority `Version` literal and
   the pinned literals move at `I8`.
2. Publish `v2.3.0` again with this capability added.
3. Postpone the number to the close of the work.

**Answer:** 1 — recorded as `OD-4` (a), carried by `D-43` and `D-49`. Option 2
is void by release-document discipline (`DOC-06`); the number is re-checked
against `delivery.spec_release('.')` at `I8`.

### Q-05 — `ruff` and `mypy`

1. Add both and pin them in the packaging equality.
2. Ship V1 without either, and keep the pinned equality as it stands.

**Answer:** 2 — recorded as `OD-5`, forced by the pinned packaging equality
(rule 2); carried by `D-13`.

### Q-06 — the reservations

1. Sign no reservation and rely on the requests' prose.
2. Sign four written rows, three of them rule-7(b) time-bound acceptances with
   a formal `agents/itso.md` §5 form, one a rule-3 consignment.

**Answer:** 2 — recorded as `OD-6` (a), carried by `D-45`. The four rows are
`BLK-WEB-EGRESS`, `BLK-WEB-LLM`, `BLK-WEB-PAY` and `BLK-WEB-RENDER-ACHAT`.

### Q-07 — one owner per component specification

1. Leave `AGENTS.md` silent and let each document carry its own provenance.
2. Land one `Component-spec ownership.` bullet naming one accountable owner per
   component specification, its security reviewer and its verdict issuer.

**Answer:** 2 — recorded as `OD-7` (a), carried by `D-46`, landed at `I1a`.

### Q-08 — the recorded corpus

1. Ship synthetic fixtures only, and no operator bytes.
2. Ship the synthetic canon under `tests/fixtures/web/synthetic/`, the report
   bytes under `golden/`, and an operator-recorded, operator-owned corpus under
   `tests/fixtures/web/operator/` with one `PROVENANCE.md` row per file.

**Answer:** 2 — recorded as `OD-8` (b), carried by `D-47` and `D-73`. The
operator is the only writer of `operator/**`, and no acceptance expectation
reads it.

### Q-09 — the two accepted-risk instants

`C1` touches the authority's security clause set, so `SE-2`'s earlier event
fires on the landing that carries it.

1. Re-issue `SE-2` at its own instant and accept a born-expired cell.
2. Re-issue `SE-2` at `C1` to an earlier instant and re-key `SE-1` at `I8` with
   its instant unchanged.

**Answer:** 2 — recorded as `OD-9`, carried by `D-60`, `D-80` and `D-99`:
`SE-2` to `2027-02-06T00:00:00Z` (28 days earlier than the instant the operator
granted), `SE-1` unchanged at `2027-03-06T00:00:00Z` with its earlier-event cell
re-keyed at the write that moves the `Version` row.

### Q-10 — request §2.5's cart and order placement

1. Keep the cart and the checkout in V1, behind the gates.
2. Record §2.5, §4's action layer, §5.5 and §7.8 as one named deviation and end
   V1 at gate 2, the rail staying reserved by `BLK-WEB-PAY`.

**Answer:** 2 — recorded as `OD-10`, carried by `D-76` and `TL-23`, and stated
in the row `DEV-WEB-1` of §4.

### Q-11 — gate 1's intended behaviour

1. Gate 1 accepts the recommendation or aborts.
2. Gate 1 accepts, substitutes another retained offer by its rank, or aborts.
3. Gate 1 lets the user restate the criteria and re-run the search.
4. Free text: state the intended behaviour in full.

**Answer:** 4, answered with the behaviour itself — recorded as `OD-11`,
carried by `D-79`: gate 1 accepts, substitutes by rank or aborts; one retry;
`rc 3` on every refusal; `--yes` satisfies gate 1 only and never gate 2.

## 3. Register seed

Fourteen rows, eight cells each, copied unchanged into every later carrier of
the register. The selection rule is one row per settled answer of plan §2
(`OD-1`…`OD-11`) plus one row per finding the plan records as bypassed or
carried rather than repaired (`D-57`, `D-106`, `D-119`). `Kind` is one of
`answer`, `bypassed-finding`, `debt`. The run-state cell reads
`no-run-row (SE-2 residual 3)`: this request has no `runs` row, and a register
never cites a row that does not exist.

| ID | Kind | Subject | Determining rule or role | Owner | Reopen condition or expiry (UTC) | Run-state row | Carrier |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `REG-01` | answer | `OD-1`: the authority's consignment clause becomes a classified, time-bound, owned item | `D-44`, plan §7.1 hunks A/B/C | `spec_specialist` | No dated expiry; reopens on any landing that touches `R-A-15` or the `### 11.3` register | `no-run-row (SE-2 residual 3)` | plan §2, task note `i0b` |
| `REG-02` | answer | `OD-2`: the entry point is `achat-web` plus `python -m achat_web` | `D-06` | `architect` | No dated expiry; reopens on any landing that re-points either console script entry | `no-run-row (SE-2 residual 3)` | plan §2, `DEV-WEB-2` of §4 |
| `REG-03` | answer | `OD-3`: the request's command token is narrowed as `DEV-WEB-2`, signed at approval | `D-96`, `AW-R-48` | `spec_specialist` | `none`; reopens on any landing that claims the token `achat` for the purchase component | `no-run-row (SE-2 residual 3)` | plan §2, `DEV-WEB-2` of §4 |
| `REG-04` | answer | `OD-4`: the version `v2.4.0` is opened, the `Version` row lands at `I8` | `D-43`, `D-49` | `documentalist` | Reopens if `delivery.spec_release('.')` is not `v2.3.0` at the `I8` base, or if `docs/releases/v2.4.0.md` exists | `no-run-row (SE-2 residual 3)` | plan §2, version document at `I8` |
| `REG-05` | answer | `OD-5`: no `ruff` and no `mypy` in V1 | `D-13` | `architect` | No dated expiry; reopens on any landing that adds a pinned linter or type-checker dependency | `no-run-row (SE-2 residual 3)` | plan §2, plan §3 |
| `REG-06` | answer | `OD-6`: four reservation rows are signed, three rule-7(b) acceptances and one consignment | `D-45` | `itso` | Earliest bound `2027-01-05T00:00:00Z` (`BLK-WEB-PAY`); each row carries its own dated expiry | `no-run-row (SE-2 residual 3)` | plan §2, task note `i8` |
| `REG-07` | answer | `OD-7`: one accountable owner per component specification in `AGENTS.md` | `D-46` | `developer` | No dated expiry; reopens on any `spec/` file carrying a `Component version` row and no owner row | `no-run-row (SE-2 residual 3)` | plan §2, task note `i1a` |
| `REG-08` | answer | `OD-8`: the corpus splits synthetic, golden and operator-owned, with provenance per operator file | `D-47`, `D-73` | `itso` | Reopens if an agent writes under `operator/**` or any acceptance expectation reads it | `no-run-row (SE-2 residual 3)` | plan §2, task note `i3b` |
| `REG-09` | answer | `OD-9`: `SE-2` re-issued at `C1` to `2027-02-06T00:00:00Z`, `SE-1` re-keyed at `I8` at `2027-03-06T00:00:00Z` | `D-60`, `D-80`, `D-99` | `itso` | `2027-02-06T00:00:00Z` for `SE-2` and `2027-03-06T00:00:00Z` for `SE-1`, each earlier-event cell naming its issuing landing consumed | `no-run-row (SE-2 residual 3)` | plan §2, task notes `i0b` and `i8` |
| `REG-10` | answer | `OD-10`: request §2.5 and its three companions are superseded by `DEV-WEB-1`, never deleted, the rail staying reserved by `BLK-WEB-PAY` | `D-76`, `TL-23` | `analyst` | `none`; reopens on any landing that introduces a cart, a checkout, an order or a payment surface | `no-run-row (SE-2 residual 3)` | plan §2, `DEV-WEB-1` of §4 |
| `REG-11` | answer | `OD-11`: gate 1 accepts, substitutes by rank or aborts, with one retry and `rc 3` on every refusal | `D-79` | `product_designer` | No dated expiry; reopens on any change to the committed gate prompts or to the retry bound | `no-run-row (SE-2 residual 3)` | plan §2, task note `i6a` |
| `REG-12` | bypassed-finding | Two base defects are registered and not repaired: `orchestration/views.py:249` (`render` called, never imported) and `achat/monitoring/redact.py:150` (`redact.safe` unimportable) | `D-57` | `developer` | Reopens on any landing that touches either module, and no landing of this work does | `no-run-row (SE-2 residual 3)` | plan §10.8 |
| `REG-13` | debt | The staticscan residual `DB-WEB-6` closes at `I2a`; a later import-family assertion written through a legacy helper instead of `import_triples` is silently wrong | `D-106`, `AR-27` | `developer` | Reopens on any fourth import-family assertion written through a legacy helper | `no-run-row (SE-2 residual 3)` | plan §10.9 |
| `REG-14` | bypassed-finding | The collision is landed, not pending: another request committed `R-A-15` and `### 11.3` at `7ff8e79` with a six-field register (`Subject`, `Owner`, `Acceptance check`, `Expiry (UTC)`, `Reopen trigger`, `Evidence`) and `SE-2` re-issued at `2027-03-06T00:00:00Z`, while this plan's `C1` names `Classification` in that field set and requires `SE-2` at `2027-02-06T00:00:00Z` | `D-119`, `R-21`, plan §10.4(g), plan §8.1 `AC-29` | `team_lead` | Reopens on the operator's routing decision; neither request may take it for the other, and `C1` waits for it | `no-run-row (SE-2 residual 3)` | plan §10.14, task note `i0a` |

## 4. Deviation table

Four rows. Three narrow a clause of the request and carry `Expiry: none`; the
fourth departs from a planning rule of `AGENTS.md` and is filed as
`class: process`. Each row states its authority, its owner, its class and a
reopen condition, and each cell is non-empty. The request file stays
byte-unchanged (`D-10`).

| ID | Request clause narrowed | Deviation | Authority | Owner | Expiry (UTC) | Class | Reopen condition |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `DEV-WEB-1` | Request §2.5 (`:13`), §4's action layer (`:46`), §5.5 and §7.8 (`:102`), recorded as one narrowed action | Request §2.5, §4's action layer, §5.5 and §7.8 are superseded by `DEV-WEB-1`, the rail staying reserved by `BLK-WEB-PAY` (`itso`, High, `2027-01-05T00:00:00Z`): V1 ends at gate 2, gate 2 records a payment authorisation and executes nothing. | `OD-10`, `D-76`, `TL-23`, `AW-R-41` | `analyst` | `none` | request-clause | Any landing that introduces a cart, a checkout, an order or a payment surface |
| `DEV-WEB-2` | Request §6's command token `achat` and §14.1's invocation | The purchase component ships as `achat-web` plus `python -m achat_web` because `achat` is the shipped monitoring console script (`pyproject.toml:18-20`); the intention argument, all eight options and the exit surface are unchanged, the rail staying reserved by `BLK-WEB-PAY` (`itso`, High, `2027-01-05T00:00:00Z`). | `D-96`, `AW-R-48` | `architect` | `none` | request-clause | Any landing that renames or re-points either console script entry |
| `DEV-WEB-3` | Request §7.9's report element "statut de la commande" | The report and the console carry the run's own `statut`, one of `{recommande, confirme, echec}`, and the token `commande` is rendered nowhere, because V1 records an authorisation and executes nothing, the rail staying reserved by `BLK-WEB-PAY` (`itso`, High, `2027-01-05T00:00:00Z`). | `D-97`, `PD-17`, `IS-SEC-15` | `analyst` | `none` | request-clause | Any landing that renders an order state or the token `commande` |
| `DEV-WEB-4` | `AGENTS.md`, "Planning" — pin every blocking finding into the governing spec before the reviewed plan is submitted | The blocking rules are pinned in `spec/achat-web.spec` at `I1`, the first increment after this approval, and not before the review: the governing spec does not exist yet and its rule set is the increment scope being approved, so writing it first would decide it twice, the second time without review. The pre-review carriers are plan §8.2 and the rule bodies of the contributions record. | `D-102`, plan §10.12 | `spec_specialist` | Ends at `I1`'s landing, no dated expiry | `class: process` | Any tree in which a path under `achat_web/` exists while `spec/achat-web.spec` does not, or in which the §8.2 rule set changes after approval without the matching `spec/` write in the same landing |

## 5. The analyst's closure

The `analyst` closes the requirement dimension on the twelve answers above and
on the four request clauses they narrow: no open question remains against
`spec/achat-web-cli.spec`, and every unit of the request that V1 does not
satisfy is either a deviation row of §4 or a reservation row of plan §3. The
three clauses the review pass found narrowed without a carrier are now carried
by `DEV-WEB-2` (the command token), `DEV-WEB-3` (the `§7.9` label) and
`AW-R-48`…`AW-R-50` (option and precedence coverage), and the sentence of
`DEV-WEB-1` that supersedes the four request units names the `BLK-WEB-PAY`
reservation in its own sentence.

## 6. Provenance, and what this artefact is not

- Every answer above cites the paragraph of plan §2 that records it. The loop
  ran inside the plan step, so this file is the durable carrier of answers
  already taken; the ordering that `AW-R-28` states is therefore departed from
  in fact and recorded here rather than claimed.
- The option lists reproduce the alternatives the record names. Where the record
  names only the answer, the list carries that answer and the free-text option.
- This artefact decides no rule of plan §8.2, issues no verdict and measures no
  capability. `spec/achat-web.spec` is landed by `I1`, the pin entry by its
  second commit, and the gate and the ITSO verdict are re-issued at the blob
  that lands.
- Nothing here is a reservation, an accepted risk or a signature: the four
  reservations are signed at `I8` in task note `i8` and version document §6.1,
  and the two accepted-risk instants are `REG-09`.
