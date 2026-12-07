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
