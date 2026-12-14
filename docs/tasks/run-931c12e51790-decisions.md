# Decisions of run 931c12e51790 (release v2.9.2, phase dev)

Phase `dev`: nothing blocks (`agents/team_lead.md` rule 10). Each choice below has its
reason and the question for the operator. Open findings are reservations with an owner
and a reopen condition. No operator answer exists in this file yet, so none is binding.
The plan is `docs/plans/run-931c12e51790-plan.md`.

| # | Decision | Reason | Question for the operator |
|---|---|---|---|
| RD-1 | The consultations of the plan were drafted by the Project Lead; the `ux_analyst` and `ui_designer` contributions are recorded in the increment notes from their profiles. | Cost in `dev`; reversible. | none |
| RD-2 | Mark failed closes the current step and attempt as `failed` through `Store` in one transaction, with the withdrawal of open questions. No run column. | Most reversible; `retry` already acts on a failed step. | none |
| RD-3 | A launched answer is recorded by a `launch-bugfix` audit row naming the answer ids; one `Store` reader gives the pending answers. No schema change. | Page and launch cannot disagree (R-OG-12.8 class). | none |
| RD-4 | The bug-fix launch commits the specification on the new run's task branch and refuses on a dirty or held checkout. | R-OG-56.3. | none |
| RD-5 | Tests that pin earlier markup are changed with the reason in the task note; each new assertion states the new text exactly. | R-OG-53.4, R-OG-58.5. | none |
| RD-6 | Gemini items not retained (live pill, search move, two-column grid, key entry) stay out. | R-OG-58. | none |
| RD-7 | I0 writes the `v2.9.2` first row of both mirrors and `S1-64`; the pair is re-pinned in its own commit. No later increment writes under `spec/` or `old_spec/`. | Standing blob-pin rule. | none |
| RD-8 | The Questions-page poll shows a notice instead of reloading; the page reloads only after the operator's own answer or removal. | The refresh test forbids a reload in the poll; an answer in progress is never lost. | none |
| RD-9 | The waiting filter reads a `data-waiting` flag; the `kind` stays inside the Run cell; environment and health leave the header below 90 rem. | Smallest change that holds one row at 1024 px. | Show them elsewhere? |
| RD-10 | The bug-fix pre-check reads through the read-only opener and leaves the "another run" refusal to the child launch. | One owner of that refusal. | none |
| RD-11 | Tests that count provider controls follow the installed cards of the machine. | A not-installed card has no control (R-OG-58.4); a flat seven would depend on the host. | none |

## Reservations

- **RS-1** The consultations are not independent (RD-1). Owner: Project Lead. Reopen if a consulted role contradicts the plan.
- **RS-2** The ITSO verdict on the spec pair is re-issued at the new blob before the next landing. Owner: ITSO. Reopen if the pair is written again.
