# Run `054582fed0fe` — plan-review record (phase `dev`, step `plan-review`)

**Reviewed:** `docs/plans/run-054582fed0fe-plan.md` (the draft of the `plan`
step, `c9d96be`), against `spec/orchestrator_gui.md`, the operator decisions of
2026-12-09, `old_spec/acpgen_and_monitor.spec` at the `v2.6.0` pin
(`6bb59f0a…a60bf4`, 4709 lines), `AGENTS.md` and `agents/team_lead.md`.
**Phase:** `dev` — rule 10 governs: nothing blocks, and every open item becomes
a reservation with an owner and a reopen condition.
**Verdict:** **approve with changes.** No increment is dropped, no scope change,
no required-role gap, no question for the operator. The review adds one
increment (`W1c`), extends one (`W8`), widens one census (`W0`), corrects the
authority write in six places, adds five review gates, and corrects eleven
figures or anchors. Twelve decisions (`RD-471`…`RD-482`) and five reservations
(`RS-397`…`RS-401`) are recorded in
[`run-054582fed0fe-decisions.md`](../tasks/run-054582fed0fe-decisions.md).

## 1. How the review was run

The draft was read in full and measured against the tree. Nested delegation was
unavailable to the Project Lead, so the primary thread dispatched its
assignment and four targeted follow-ups, each given its role id, the worktree,
the exact `agents/<id>.md` path and the instruction to read `AGENTS.md` and that
profile first. All five consultations ran in one parallel wave; every one was
read-only and none created, modified or deleted a file.

| Role | Scoped assignment | What it returned |
| --- | --- | --- |
| `team_lead` | full plan review: clause coverage, order, role gates, figures, amendment sufficiency, lessons, rule 10 | verdict approve-with-changes, 16 findings, 14 required corrections, no missing consultation |
| `spec_specialist` | the blast radius of the UTF-8 decision in the authority and the increment it needs | the target list must grow to five clauses, the unit is contradictory as written, `R-A-24` has three further failing limbs, `S1-53` must mint `R-A-62` |
| `product_designer` | whether its recorded contribution matches the scope, and the design coverage of the increments | design impact confirmed; six increments lack the gate or the limb; three design rows, four corpus deltas and two CSS regexes to amend |
| `tester` | the verification collateral: what flips, what cannot redden, the two stated figures | five material findings; both figures re-measured; nine existing rows named that a naive change leaves vacuous |
| `developer` | feasibility and order of the missing increment, plus one risk per remaining increment | one commit green, `W1c` after `W1b`; the Windows stdout encoding is the real hazard; two `W1a` wording fixes block "green as written" |

## 2. Findings and dispositions

| # | Finding (role) | Sev | Disposition |
| --- | --- | --- | --- |
| 1 | The operator's UTF-8 decision has a spec amendment but no owning increment, no test row and no check (lead, spec, tester, developer, designer) | material | **`W1c` added** (`RD-471`) |
| 2 | `R-A-24` has three further limbs the tree fails (closing pair 59/38, ordinal `-`, marker immunity), so the amended clause cannot pass the ITSO re-verdict (spec, tester) | material | **folded into `W1c`** (`RD-474`); measured 59 + 1 + 38 = 98 printed as 79 + 18 |
| 3 | Removing the ASCII fold removes the surface's only guard against C0/C1/Cf and bidi overrides (tester) | material | **guard kept** (`RD-472`) |
| 4 | "80 display columns, one per code point, a combining mark zero" is unimplementable as `len()` and contradicts `§5.2`'s definition of a column (spec, developer, tester) | material | unit written into the clause and measured with `unicodedata.combining` (`RD-473`); the wide-character divergence reserved (`RS-397`) |
| 5 | `S1-54`'s target list omits `R-A-32`, Part A `§2`'s bullet and `§11.5`'s preamble, and mis-cites `§5.2` (spec) | material | target list corrected in the revised plan |
| 6 | `S1-53` mints no requirement, no keyword and no check, so `LAST_REQUIREMENT` is `R-A-62`, not `R-A-61` (spec) | material | `RD-475` |
| 7 | `S1-56`'s Part D range is short one section and names a clause set that does not exist (`R-OG-15`) (lead) | material | `RD-476`: `D.17`…`D.23` for `R-OG-16`…`R-OG-22` |
| 8 | `R-OG-17.1`'s `*Check:*` is re-landed unsatisfiable against the plan's throttle (lead) | material | amended in the same write (`RD-476`), closing `RS-389` |
| 9 | `S1-50` does not name the confirm-free usage route, so `W0`'s closed-set equality would redden at `W4` (developer) | material | `RD-477` |
| 10 | `W8` covers one third of `R-OG-21`: no Branch field, no window refusal, no run-page branch (lead) | material | `W8` extended (`RD-478`) |
| 11 | `W0`'s census would pass the release's own headline defect: "Use this provider" and "Stop" are bare `inert-control` spans with no `data-action` (lead, tester) | material | predicate widened and expected counts declared (`RD-482`, `RS-401`) |
| 12 | Six user-visible increments carry no product-designer gate or limb, and three design deliverables are orphaned (lead, designer) | material | gates added to `W2`, `W4`, `W5`, `W6`, `W7`, `W9`, `W10`; corpus delta assigned per increment |
| 13 | The design corpus pins three sets that this release moves, and two CSS regexes break the accessibility fix (designer) | material | assigned to `W5`, `W6`, `W7`, `W9`, `W1c` |
| 14 | The floor cannot rise before `W10`: its only carriers are the v2.5.0 documents (tester) | material | `RD-480` |
| 15 | `W10` names neither the three document literals of `test_carrier_figures.py` nor `SUITE_HISTORY` (spec, tester) | material | `RD-480`; the cross-cutting rule now names both |
| 16 | The stated baseline has no host, interpreter or filesystem provenance, and a second reading contradicts it (tester) | material | `RD-481`: the Windows gate reading is the verdict, the 9p reading is a census (`RS-400`) |
| 17 | `R-OG-20.5`'s "changing the agent reloads the list" and `R-OG-17.1`'s "record, per provider, which form works" have no check and no artifact (lead) | correction | added to `W5` and `W4` |
| 18 | `W6` asserts "records it" and "refuses it" in one check, which cannot both hold (tester) | correction | split per `RD-479` |
| 19 | Nine existing test rows stay green through a naive UTF-8 change, including the golden and the three web rows (tester) | correction | named in `W1c`'s scope with the assertions that replace them |
| 20 | `RV-18` and `RF-22` do not reproduce: the maxima are `RV-21` and `RF-22`, so the next ids are `RV-22` and `RF-23` (lead) | correction | corrected in §3 |
| 21 | `server.py:850` does not resolve; the profile `<pre>` is at `:842` (lead) | correction | corrected |
| 22 | `W3`'s claim that `tests/test_web_hygiene.py:244` flips does not hold (lead, developer, designer) | correction | claim dropped; the assertion to add is named instead |
| 23 | `W3`'s outcome states a rendering result from source evidence (designer) | correction | reworded to a source claim with `RD-468`'s preview row |
| 24 | `W4` is an admission change to an existing POST route, not a new route (developer) | correction | `W4`'s wording and `RD-477` |
| 25 | `W9` must widen the attempt projection in `web/reader.py` **and** `state.py` (developer) | correction | named in `W9` |
| 26 | `W2` renders "Use this provider" as a span and has no mode control at all, while `R-OG-12.2` asks for one (developer, designer, primary thread) | correction | `W2` states both conversions and the card's zone order |
| 27 | `W10` omits the operator-decision tally and the SQLite/CPython records (lead) | correction | added |
| 28 | The plan's base commit is `c9d96be`, not `25039f1` (lead) | advisory | corrected |
| 29 | Two classes missing from §9, and row 1's control does not bite before `W10` (lead) | correction | two classes added; row 1 rewritten |
| 30 | `RD-467`'s three rows and `S1-54`'s two line-count figures contradict `W1a` (spec) | correction | `RD-480` supersedes the line-count half |
| 31 | Order inversions (the authority write before the fixes; `W6` before `W7`) carry no recorded reason (lead) | advisory | reasons recorded in §2 |
| 32 | `W0`'s row names no clause id, so `R-OG-22.4` had no owner row (lead) | correction | `W0` names `R-OG-22.4` |
| 33 | `R-OG-20.5`'s "refuses a value outside the list" can only be proved by a POST, not by typing (developer) | correction | `W5`'s check posts |
| 34 | The served questions block bypasses `clip`/`truncate` (developer) | advisory | `RS-398` |
| 35 | The transcript block already passes UTF-8 although the authority says plain ASCII (spec) | advisory | `RS-399` |

## 3. Reconciliation

- The lead's `S1-54` correction (add `max(len(line)) <= 80`) and the spec
  specialist's unit finding are the same defect seen twice: the clause's
  in-module Check measures code points. The revised plan replaces that Check
  with a display-column assertion rather than keeping both (`RD-473`).
- The lead's `C3` (amend `R-OG-17.1`'s Check) and the spec specialist's "an
  amended clause must not fail its own Check limbs" are one rule; the revised
  plan applies it to `R-OG-17.1` and to `R-A-24` (`RD-474`, `RD-476`).
- The designer's `W7` "keyboard reachable" objection and the developer's CSS
  regex measurement resolve to one change: `summary:focus-visible` lands with
  the two pinned regexes in the same commit.
- The tester's "the floor cannot rise" and the draft's own cross-cutting rule
  are reconciled by `RD-480`: the floor is a floor and lags; the two line
  counts move at `W1a` because the version rows must cite `S1-56` there.
- The tester's "I cannot write both `W6` assertions" is reconciled by
  `RD-479`, which revises the wording of `RD-464` without changing its ruling:
  the pair is conveyed and provable in the step prompt.
- Dissent recorded: the analyst's navigation-based mode control stays overruled
  (`RD-465`), and the developer's preference to drop `main{overflow-x:auto}`
  stays overruled by the designer (`RD-469`).

## 4. What the review did not change

Scope, the operator's eight answers, the one-write-two-commits shape, the
increment order for `W0`…`W10` except for the new `W1c`, and the `RS-382`…
`RS-396` reservations stand as the draft wrote them. No clause was dropped, no
role is missing, and no finding needs the operator: phase `dev`, rule 10, and
rule 6's pre-check found no decision without a governing rule or an endorsed
recommendation.
