# Operator decisions: orchestrator GUI run `30ab5bcbe71e`

Answered by the console operator on 2026-12-07, in reply to the three questions
of `plan-review` attempt 12.

1. **Container half.** Confirmed out of this cycle: UI and service run on the
   host on loopback only; the image comes in the next cycle (RS-01). This
   replaces the "UI staying in Docker" wording of the run request.
2. **CPython advisories.** Upgrade, no risk acceptance. Done on the Windows
   host: CPython 3.14.10 (carries the 3.14.8 fixes), `sqlite3` 3.50.4, full
   suite `Ran 1569 tests`, `OK (skipped=11)`. Not changed: in WSL, `python` is
   3.11.16 and `python3.14` is 3.14.4.
3. **Degraded store opt-in.** Keep `ORCHESTRATOR_GUI_ALLOW_DEGRADED_STORE=1` as
   the ITSO admits it: host only, off by default, one WARNING line, refused off
   loopback.

Goal of the run: deliver as fast as possible, phase `dev`. In `dev` nothing
blocks, security included; open points are reservations for later iterations.

## Answers of 2026-12-09 (runs `4bd0ee82e6c9` and `30ab5bcbe71e`)

Given by the console operator for the release `v2.6.0`; the working specification
carries the same list in its section "Decisions of the operator for this release".

1. **CISA KEV** (`4bd0ee82e6c9` Q1): answered in the specification, no manual
   consultation; reopens at the next release or when an identifier is listed.
2. **CPython 3.14.7**: carried, 3.14.10 on the Windows host; WSL unchanged.
3. **Run completion from absent rows** (Q3): left as is, owner developer.
4. **SQLite 3.50.4** (Q4): upgrade to 3.54.0 or later and re-measure; a host action.
5. **Accents** (Q5): the questions block prints UTF-8; the run amends section 5.2
   item 8 and `R-A-24`.
6. **Approval of the earlier plan**: not applicable, delivered in `v2.4.0`.
7. **Container half** and **degraded-store opt-in**: carried from 2026-12-07.

The questions of those two runs stay listed by the console until a run records the
answers, because no console verb stores an answer.

Process note: items 4 (SQLite) and 5 (accents) carried a recommended option from the ITSO and from the
product designer. Rule 6 of `agents/team_lead.md` already asked the Project Lead to resolve them itself;
the rule is now a gate. The answers above are the ones the operator gave: SQLite upgrade (the ITSO's
recommendation was to close the precondition) and UTF-8 (the designer's recommendation was
transliteration).
