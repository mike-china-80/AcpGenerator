# To do

Ideas and open points, not yet in a specification. Move an item into `spec/orchestrator_gui.md`
(and its French mirror) when it is decided.

## Limit the review loop in phase `dev`

Seen on the v2.6.0 run (`054582fed0fe`): `review` refused twice, and `validate` refused four
increments (W4, W5, W8, W10), so `implement` ran again, for hours. In phase `dev` nothing blocks,
yet the loop `review -> implement -> validate` has no bound other than `--max-retries` (50).

Proposal: in phase `dev`, after three rounds of `review -> implement`, record the remaining
findings in `docs/tasks/run-<RUN_ID>-decisions.md` and let the run go on to delivery. `prod` keeps
every gate. The limit would be a per-run parameter (default 3), like `--max-parallel` (R-OG-23.2).

Status: proposed on 2026-12-09, not decided ("pas encore").

## Other open points

- Where the S1 items live once the version authority moves to `spec/orchestrator_gui.md`
  (R-OG-25): proposed to leave them in `old_spec/acpgen_and_monitor.spec` for v2.7.0.
- Per-role model choice is recorded but not enforced (RS-382): decide whether to enforce it.
- The Oracle generator is out of scope: line 279 of `old_spec/acpgen_and_monitor.spec`, lines 7
  and 10 of `AGENTS.md` and the history under `docs/` still mention it.
- Times in the command line output are not aligned on the system's zone (R-OG-27 covers the pages
  only).
- A `resume` script for an interrupted run, and `PYTHONUTF8=1` in the launch block of `notes.md`.

## A later version: move the run store from SQLite to PostgreSQL?

Question raised on 2026-12-09, not decided. Today the console keeps its state in
`.acp-orchestrator/state.sqlite3` (runs, steps, attempts, agents, tokens), which is why a recent
SQLite (3.54, kept by `uv`) was a requirement.

For:
- several consoles or hosts could share one store, and the page could run on another machine;
- many parallel writers (R-OG-23 with up to 20 developers) are better served by a server database;
- no more dependence on the SQLite version of the host.

Against:
- the console is a single-user tool on one host, and SQLite in WAL mode handles that load;
- a server to install, secure and back up, and credentials to keep (a new secret to manage);
- `state.py` (about 1,400 lines) and the host-side write service are written for SQLite, and the
  console's tests use a scratch file as a store.

Suggested path if it goes ahead: first put a storage interface in front of `state.py`, keep SQLite
as the default, add PostgreSQL as an option behind it, and decide after measuring the parallel runs
of v2.7.0. Do not start before that measure.
