"""Synthetic console state for the ``orchestration`` web tests (plan `D-36`).

The ``achat`` seeder in :mod:`support.seed` writes the ``achat`` store; this one
writes the console state, and it writes it the only way a console state can be
written - through :class:`orchestration.state.Store`. There is no raw SQL here
and no ``achat`` import, so the fixture cannot drift away from the writer's own
validation, stamping and mode handling.

Two properties the web tests depend on:

* the root is created and returned by :func:`new_root`, which never reuses the
  working directory and never touches the live ``.acp-orchestrator/``;
* :func:`seed` leaves exactly one ``running`` attempt when asked to, because the
  read path's whole subject is a store that a read must not move.
"""

import tempfile
from pathlib import Path

from orchestration.state import Store

DEFAULT_STEPS = ("plan", "plan-review", "implement", "review", "validate", "deliver")

STUB_AGENTS_MD = "# AGENTS.md\n\nStub for console-verb comparisons only.\n"


def new_root(prefix="orchestration-"):
    """An isolated state root under the system temporary directory."""

    return Path(tempfile.mkdtemp(prefix=prefix))


def seed(root, runs=2, phase="dev", running=True, questions=True, agents_md=False,
         steps=DEFAULT_STEPS, request="seed the console state"):
    """Write a console state at ``root`` and return the run ids, oldest first.

    ``running`` leaves the first run's first step with a ``running`` attempt, so a
    read that recovers would move it; ``questions`` records one open question with
    three options and one recommended, so the register's marker has a subject.
    """

    root = Path(root)
    store = Store(root)
    run_ids = []
    try:
        for index in range(runs):
            kind = "vibe" if index == 0 else "codex"
            run_id = store.create(
                kind,
                request if index == 0 else f"{request} {index + 1}",
                [(name, []) for name in steps],
                phase=phase,
            )
            run_ids.append(run_id)
        if running:
            store.claim(run_ids[0])
        if questions:
            store.record_questions(
                run_ids[0],
                store.current(run_ids[0])["current_attempt"],
                [
                    {
                        "question": "Which store does the page serve?",
                        "choices": [
                            "The seeded root named on the command line",
                            "The working directory",
                            "The live console state",
                        ],
                        "recommended": 1,
                    }
                ],
            )
    finally:
        store.close()
    if agents_md:
        (root.parent / "AGENTS.md").write_text(STUB_AGENTS_MD, encoding="utf-8")
    return run_ids
