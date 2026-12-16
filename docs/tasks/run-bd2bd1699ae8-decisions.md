# Decisions of run bd2bd1699ae8 (release v2.9.3, phase dev)

Nothing blocks in `dev` (`agents/team_lead.md` rule 10). Each entry gives the choice, the reason
and the question for the operator.

| ID | Choice | Reason | Question for the operator |
| --- | --- | --- | --- |
| D1 | Section 66 first, then 65, 62, 61, 59, 60, 63 in 2D, 64, 63 in 3D. | R-OG-66 says "in the first increment". | Keep 66 ahead of 65 and 62? |
| D2 | `Version unknown` when the first row cannot be read. | R-OG-66.2. | None. |
| D3 | The pair is re-pinned after the bump; the specification gate runs green at the new blob. The ITSO verdict is not re-issued by this run. | The ITSO is an independent session. | Reservation: owner `itso`, reopens on the next blob change. |
| D4 | Delegation records hold no text; a consultation answer is stored data and never executed. | R-OG-64.1, R-OG-59.4. | None. |
| D5 | The 3D view ships last, behind the checks of the 2D map. | The operator's order. | None. |
| D6 | The UX analyst, UI designer and ITSO inputs are derived from the spec and the profiles; no specialist subagent was dispatched in this implement pass. | Cost in `dev`; the touched dimensions are covered by tests with plants. | Reservation: owner `ux_analyst`, `ui_designer`, `itso`; reopens at the next review of the pages. |
| D7 | The default model of the Launch form is empty, and the page says `model chosen by <agent>`. A model is prefilled only when the agent's measured catalogue holds exactly one. | The console has no model default of its own and R-OG-61.2 forbids writing models in code; naming `sonnet` would be a claim the console cannot check. | Should the console name a default model per agent (a table in code, or the first model of the catalogue), so that the form reads `claude · sonnet (default)`? |
| D8 | The per-step selectors stay in the served page, hidden and disabled while `Same model for all steps` is on. | R-OG-62.2 asks that they be hidden and that turning the toggle back on drops their values; keeping them in the page keeps the existing step catalogue bindings (R-OG-20.5). | None. |
| D9 | No navigation link for the consultation: it is reached from the Launch page (`Consult a model about the console`) and from the finding links on `Questions`. | R-OG-58.6 locks the header look; a seventh tab would change it. | Should `Consult` get its own tab? |
| D10 | A finding's `Keep`, `Drop` and `Save text` act directly, without the confirmation dialog. | They write one row of the console's own store, are reversible and send nothing out; only `Send` leaves the machine and it is confirmed. | None. |
| D11 | The files shown are typed one path per line, not picked from a list. | A list of every file would make the control count depend on the repository's contents and break the census. | Prefer a picker with a fixed folder list? |
| D12 | The Ollama page keeps a Download through one field that names a model not yet installed. | R-OG-60.3 removes Download from installed models; without a field the confirmed `download` action would have no control. | Is a typed name enough, or should the page list a catalogue? |
| D13 | The run search is removed from every page but Runs, which supersedes R-OG-47.3's search on every page. | R-OG-60.4 says so; the tests that pinned the older sentence are changed with that reason. | None. |
| D14 | The flow table states each handover as the roles' own text does (for the operator's questions and approvals the path is team_lead, primary, operator); the `kind` of a specialist handing a finding to the spec_specialist is `consults`. | R-OG-63.1 allows the table to state only what AGENTS.md and the profiles say; they name no peer-to-peer link beyond that one. | Should a finding handed to the spec_specialist be drawn as `assigns` instead? |
| D15 | The 2D arrows carry no word beside them; the kind is an end shape and a dash pattern named in the legend and in each arrow's `desc`, and the list gives the word. | At 50 links the words overlapped; R-OG-63.3 asks for a word or a shape. | None. |
| D16 | The delegator of a step's own session is recorded as `team_lead`; a delegation by a subagent is attributed to the role its parent went to. | The prompts of every step ask the session to act as the Project Lead, and the stream names no role for it; only the parent link is observable. | Should the console record the step's own role differently (for example `primary`)? |
| D17 | Only Claude's stream is read for delegations; Codex, Vibe and `agy` runs say they report none. | Measured on 2026-12-14 on captured Claude transcripts only; the other kinds' streams were not measured and are not guessed. | Measure the other kinds' streams so they join the record? |
| D18 | A run that predates the record is filled on the page from its transcripts and not written back. | The web tier is read-only; the fill is marked `Read from the transcript`. | None. |
