"""Synthetic console state for the ``orchestration`` web tests (plan `D-36`).

It imports the console's own writer, so the fixture cannot drift away from the writer's own
validation, stamping and mode handling.

Two properties the web tests depend on:

* the root is created and returned by :func:`new_root`, which never reuses the
  working directory and never touches the live ``.acp-orchestrator/``;
* :func:`seed` leaves exactly one ``running`` attempt when asked to, because the
  read path's whole subject is a store that a read must not move.
"""

import os
import tempfile
from pathlib import Path

from orchestration.state import Store

DEFAULT_STEPS = ("plan", "plan-review", "implement", "review", "validate", "deliver")

STUB_AGENTS_MD = "# AGENTS.md\n\nStub for console-verb comparisons only.\n"


def new_root(prefix="orchestration-"):
    """An isolated state root under the system temporary directory."""

    return Path(tempfile.mkdtemp(prefix=prefix))


def relax_modes(root):
    """Give the seeded root the modes of a mount that enforces none (`R-OG-45.4`).

    The gate measures the modes of the store it serves (`R-OG-8.3`). The checks that
    name a seeded root DEGRADED were written on Windows, where a file carries no mode
    bits; on a POSIX host the store is created owner-only and the same root measures
    ENFORCED. The seed states its modes instead of inheriting the host's.
    """

    root = Path(root)
    try:
        os.chmod(root, 0o755)
        for entry in root.iterdir():
            if entry.is_file():
                os.chmod(entry, 0o644)
    except OSError:
        pass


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
    relax_modes(root)
    if agents_md:
        (root.parent / "AGENTS.md").write_text(STUB_AGENTS_MD, encoding="utf-8")
    return run_ids
