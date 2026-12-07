> Evidence status: not evidenced in this history. The files, branches, commits and test counts cited below are absent from this repository's history and cannot be reproduced. Read this document as a description of intent, not as verification evidence.

# Task acp1 — Part A v1.9 GUI live-tail/transcript amendments

Specification history: this note predates the merge of the two specification
files into spec/acpgen.spec; section numbers are qualified by part where the
mapping is known.

Implements the three normative v1.9 amendments of `spec/acpgen.spec` Part A
(§16.8 widget rule, §16.9.2, §16.9.3) on branch `task/acp1`, per the approved
revised plan (`docs/plans/acpgen-plan.md`, task T1).

## What changed

- `orchestration/monitoring_gui.py`
  - (1) No horizontal overflow in any read-only text pane (live tail, Transcript
    pretty pane, agent detail, run status): `wrap="word"`, vertical scrollbar
    only, the tail's horizontal scrollbar and `xscrollcommand` hook removed.
  - (2) The Transcript tab pretty pane auto-scrolls with new entries — same
    `following` semantics as the live tail: while the view is at the bottom,
    new content triggers `yview_moveto(1.0)`; when scrolled up, a
    `paused — scrolled up (scroll to bottom to resume)` indicator shows and the
    view resumes on scroll-to-bottom. The `following` state is sampled from
    `yview()[1]` before each tick's rewrite.
  - (3) The Kill button remains a required element of the action strip
    (Interrupt, Kill, Prune) — already present since v1.8; pinned by test.
- `orchestration/__main__.py` — `agent-monitoring` now lazily imports
  `orchestration.monitoring_gui` (was the pre-rename `orchestration.gui`).
- `tests/test_agent_control_plane_l5.py` — stale `orchestration.gui` references
  updated; new v1.9 tests pin the widget rules (no `wrap="none"`, no
  xscroll hook, no horizontal Scrollbar, `wrap="word"` on all text panes), the
  transcript auto-scroll + paused indicator, and the required Kill button.
- `tests/test_agent_control_plane_l6.py` — the non-interactive
  resume-vs-fresh test now patches `sys.stdin.isatty` to False so it is
  deterministic on machines where the test runner has a TTY.

## How to try it

```
.\.venv\Scripts\python.exe -m orchestration agent-monitoring [--interval SECONDS]
```

Select a transcript in the Transcript tab: the pretty pane follows new entries
while at the bottom and shows the paused indicator when scrolled up; the live
tail and transcript panes wrap long lines with no sideways scrolling. The
action strip shows Interrupt, Kill, Prune.

## Verification

- `.\.venv\Scripts\python.exe -B -m unittest discover -s tests` — 174 tests OK
  (2 display-guarded Tk smoke tests skipped headless).
- `.\.venv\Scripts\python.exe -B -m pytest tests/acceptance -q` — 25 passed
  (Part B acpgen acceptance fixtures).

## Known limitations

- Real Tk rendering is not verifiable headless; the v1.9 widget rules are
  pinned by static tests and the display-guarded smoke test skips without a
  display (spec Part A §16.6 "not verifiable offline").
