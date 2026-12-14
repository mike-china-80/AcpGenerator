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
