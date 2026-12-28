"""Three seeded runs for the replay (`R-OG-86`): serial, parallel and failed, with recorded times.

Every time is written explicitly, so the expected frame of each case is a fact of the seed. The seed
uses the console's own writer for the run and the steps, and writes the attempts and delegations the
tracker would have recorded.
"""

from pathlib import Path

from orchestration import delegations
from orchestration.state import Store

STEPS = ("plan", "plan-review", "approval", "implement", "review", "validate")
BASE = "2026-12-28T10:00:00+00:00"


def at(seconds):
    """The recorded instant ``seconds`` after the run began (the store records to the second)."""

    from datetime import datetime, timedelta

    return (datetime.fromisoformat(BASE) + timedelta(seconds=seconds)).isoformat(timespec="seconds")


def _attempt(store, run_id, step, start, end, status):
    with store.write():
        cursor = store.db.execute(
            "INSERT INTO attempts (run_id, step, status, started, finished, result, agent, model)"
            " VALUES (?, ?, ?, ?, ?, ?, 'claude', 'claude-sonnet-5-5')",
            (run_id, step, status, at(start), at(end) if end is not None else None, f"{step} {status}"))
        store.db.execute("UPDATE steps SET status = ?, current_attempt = ? WHERE run_id = ? AND name = ?",
                         (status, cursor.lastrowid, run_id, step))


def _delegate(store, run_id, phase, target, start, end, outcome="answered"):
    delegations.record(store.db, run_id, phase, "team_lead", target, at(start), outcome, ended=at(end))


def seed(root, case):
    """Seed one run of ``case`` (`serial`, `parallel` or `failed`) under ``root``; return its id."""

    root = Path(root)
    store = Store(root)
    try:
        run_id = store.create("claude", f"replay case {case}", [(name, []) for name in STEPS], phase="dev")
        timeline = {
            "plan": (0, 20), "plan-review": (20, 50), "approval": (50, 50), "implement": (50, 140),
            "review": (140, 170), "validate": (170, 200)}
        for step, (start, end) in timeline.items():
            if case == "failed" and step == "validate":
                _attempt(store, run_id, step, start, end, "failed")
            else:
                _attempt(store, run_id, step, start, end, "passed")
        if case == "serial":
            _delegate(store, run_id, "implement", "developer", 52, 80)
            _delegate(store, run_id, "implement", "tester", 82, 110)
            _delegate(store, run_id, "implement", "documentalist", 112, 138)
        elif case == "parallel":
            _delegate(store, run_id, "implement", "developer", 52, 120)
            _delegate(store, run_id, "implement", "architect", 54, 100)
            _delegate(store, run_id, "implement", "tester", 56, 130)
            _delegate(store, run_id, "implement", "documentalist", 132, 139)
        elif case == "failed":
            _delegate(store, run_id, "implement", "developer", 52, 90)
            _delegate(store, run_id, "implement", "tester", 60, 100, outcome="failed")
            _delegate(store, run_id, "review", "itso", 142, 168, outcome="never answered")
            # The run stopped at validate: nothing after it ran, and a second, retried attempt is recorded.
            _attempt(store, run_id, "review", 170, 175, "passed")
            _attempt(store, run_id, "validate", 176, 200, "failed")
        else:
            raise ValueError(case)
    finally:
        store.close()
    return run_id
