# Run `c3519a584202` — decisions and reservations (phase `dev`)

Release v2.9.1 (R-OG-51, R-OG-52, R-OG-53). In a `dev` run nothing blocks
(`agents/team_lead.md` rule 10): an open decision, a withheld verdict or an advisory, security
included, is a reservation here with an owner and a reopen condition. Answers the operator
writes in this file are binding.

| ID | Choice | Reason | Question for the operator |
| --- | --- | --- | --- |
| RD-1 | No question is returned. Provider usage is measured from WSL with no model call; recorded forms are saved as sanitized synthetic fixtures. | The request says so. | None. |
| RD-2 | Listener probe (R-OG-53.1): before the bind, a plain TCP connect to `127.0.0.1:<port>`, 1 s timeout, no HTTP bytes. Accepted = refuse with one sentence naming the port, exit non-zero, no traceback, no path. Refused = go on to the bind; a bind failure keeps `REFUSAL_BIND`. | Most prudent and reversible; also detects a console behind the WSL forwarding. | None. Reopen if a legitimate re-bind race appears. |
| RD-3 | Template and assets are read once at `build_server` and served from memory; `render_document` raises (plain 500, one sentence) if a `{{` placeholder remains. | Simplest way to satisfy R-OG-53.2; "restart needed" detection costs more code. | Is hot reload of the template wanted for development? Default: no. Reopen if yes. |
| RD-4 | Vibe (R-OG-52.3): read `account/read` of `vibe-app-server` for `usage_percentage` and `reset_at`; use a session only if the measurement shows it spends nothing. If it cannot be read without a model call, the card says why and draws no bar. The measured form is in `docs/tasks/v2.9.1.md`. | No read may spend allowance. | None. Reopen if the measurement shows a spend. |
| RD-5 | A withheld ITSO verdict or an advisory finding is recorded as a reservation (owner, reopen condition) and blocks nothing in dev. | Rule 10. | None. |
| RD-6 | The Auto-refresh of the Providers page starts pressed, like the toggle of every other page (R-OG-4.5, R-OG-52.5); a tick inside 30 seconds does nothing, and the service's own 30-second interval is the second gate. | One toggle behaviour for every page; the cost is bounded to one probe of the installed CLIs per 30 s while the tab is visible. | Should Providers start released? Default: pressed. Reopen if the operator finds the background reads unwanted. |
| RD-7 | The Launch usage moved from the text of each agent option to a "Usage of the agents" panel that draws a bar per agent. | An `<option>` cannot hold a bar, and R-OG-52.4 forbids a percentage without one. | None. |
| RD-8 | `docs/design/journeys.json`: each `current` rose by 1 (the picker, R-OG-51.2); the Providers task rose by 1 more (the Auto-refresh toggle of R-OG-52.5 sits above the page). | Both controls come before the primary action by the spec's own clauses. | None. |
| RD-9 | Reservation: at 320 px the Launch "What will run" summary clips long values (`spec/orchestrator_gui.md` cut at the card edge). It was seen on the live console and is outside sections 51 to 53. | Out of scope; nothing blocks in dev. | Fix in a later release? Owner: ui_designer. Reopen on request. |
