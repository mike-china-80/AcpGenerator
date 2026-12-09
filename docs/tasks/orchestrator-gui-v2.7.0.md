# Orchestrator GUI, v2.7.0 — task note

Run `ab5c99cb072f`. Specification: [spec/orchestrator_gui.md](../../spec/orchestrator_gui.md)
§23 to §33 (`R-OG-23` to `R-OG-33`). Plan: [docs/plans/run-ab5c99cb072f-plan.md](../plans/run-ab5c99cb072f-plan.md).
Decisions and reservations: [run-ab5c99cb072f-decisions.md](run-ab5c99cb072f-decisions.md).
Release document: [docs/releases/v2.7.0.md](../releases/v2.7.0.md).

## What a person can now do

- **Run tasks in parallel.** A plan declares its tasks in an `acp-tasks` block
  (identifier, `depends_on`, `files`). The console computes waves and runs them
  concurrently, one developer per task, each in its own worktree and sub-branch,
  up to `--max-parallel N` (default 20; `1` is sequential). Each merge is one
  `--no-ff` merge at a time. A failed task blocks only its dependents, and a resume
  runs only the unmerged tasks. See [the scheduler diagram](../releases/v2.7.0.md#how-the-scheduler-and-the-merge-flow-work).
- **Work on another repository.** `projects add PATH` registers a clean git
  repository with an `origin`; `create ... --project PATH` or the launch window's
  Project selector runs the request there. The console's state stays in its own
  store. Role profiles come from the console unless the project carries its own
  `agents/<role>.md` or `AGENTS.md`. A target's release comes from its `VERSION` file.
- **Run the tests in shards.** `python -m orchestration test --jobs N` shards the
  modules of `tests/` over `N` processes, each with its own temporary directory,
  store and port 0. A crashed or missing shard fails the run and is named.
- **Launch from the page.** The typed request works. "Deliver at the end" is checked
  by default; an unchecked box adds `--no-deliver`. The launch window offers the
  allow-listed projects and a developers-at-once field.
- **Read the design.** The flow analyses for "launch a run" and "follow a run and act
  on it" are in [docs/design/flows/](../design/flows/).

## How to try it

From the console checkout, with the stub-only checks (no provider needed):

```text
python -m unittest tests.test_projects tests.test_testrun tests.test_run_page_tasks \
  tests.test_implement_parallel_repo tests.test_parallel_implement
python -m orchestration test --jobs 4
python -m orchestration test --jobs 1
```

To add a target project, use a scratch clone with an `origin`:

```text
python -m orchestration projects add /path/to/scratch-clone
python -m orchestration projects list
python -m orchestration create vibe "Describe the change" --project /path/to/scratch-clone
```

## Verification evidence

- The plants of `R-OG-23.8`, `R-OG-24.7`, `R-OG-26.5` and the gate plant of
  `R-OG-26.3` are in `tests/test_implement_parallel_repo.py`, `tests/test_projects.py`,
  `tests/test_testrun.py`, and `tests/test_testrun.py::FullSuiteGateTests`.
- The sharded command reports one line per shard and the names of every failing test.
  Its figures are the output of the command at the commit of this note; they are not
  typed here.
- Known environmental failures on this host (WSL, `/mnt/c` file modes, `/run/user`
  sockets, WAL sidecars) are listed in the release document's known limitations.

## Pin of the release pair

The specification is not written in this run. Its pair is pinned at the blobs below
(`orchestration/pins.py`, `PINS`). `git diff a1dd277 HEAD -- spec/` is empty, so no
re-pin is needed, and no verdict is carried over or re-issued.

| File | sha256 | lines | Blob changed since the previous pin |
| --- | --- | --- | --- |
| `spec/orchestrator_gui.md` | `e3b9afae5c1efce3de4462d964e540c029612724cecb8389bd033ebffcaf9ed7` | 1283 | no |
| `spec/orchestrator_gui.fr.md` | `6278ad762633bb34bc96464f7b516097db6115301fed1abaa83feaee48041c25` | 1236 | no |

The pin was written at `381dd57`, after the write it pins (`a1dd277`). The ITSO verdict
is withheld at these blobs in this `dev` run (reservation RS-C2 of the decisions file).

## Known limitations

- The run page lists the tasks, the limit and a worktree relative to the store. It does
  not yet show each task's duration, each shard's duration, or each role's profile
  source (reservations of the decisions file).
- A resume from a folder outside the console checkout is refused by the console
  guard; the store is found from the checkout. A resume from another folder needs a
  console root option that this release does not add.
- Prompts of the non-implement steps still cite `AGENTS.md` by its relative path;
  when the target project has no `AGENTS.md`, those steps read the console's copy
  only through the developer prompt.
- The launch window's Deliver confirmation does not yet name each case in words.
- The carrier figures of the release document test still read `docs/releases/v2.6.0.md`
  (reservation RS-C3).
