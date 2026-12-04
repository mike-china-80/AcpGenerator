
# Live tail of the selected transcript (v1.5, L5 amendment)

Specification history: this note predates the merge of the two specification
files into spec/acpgen.spec; section numbers are qualified by part where the
mapping is known.

Implementation of [spec/acpgen.spec (Part A)](../../spec/acpgen.spec)
v1.5, normative §16.8: the L5 monitoring GUI gains a **live tail** — selecting
a transcript (run/step/attempt or external source/thread) streams its new
lines, the `tail -f` equivalent, into the left pane below the transcript list.
The v1.5 amendment was reviewed read-only by all eight roles (analyst,
architect, dba_dwh_specialist, itso, developer, tester, documentalist,
designer); all verdicts were approve-with-changes and the required changes are
incorporated in §16.8 (offset space = resolved backing file, `.gz` fallback
only on reset loads, torn-line hold-back, single tail state per selection,
`tail_error` contract, redaction at read time, static scans extended to
`external.py`).

## Changes

- `orchestration/transcripts.py`: `check_transcript_path` (containment +
  symlink re-validation on every call), `backing_file` (live `.jsonl` when it
  has content, else the newest `.gz`), `read_lines_from` (gzip-aware
  byte-offset delta read: torn trailing line held back so it renders exactly
  once, `truncated` on size < offset, redaction at read time, offsets always
  track source bytes), `read_transcript_from` (validated console delta read).
- `orchestration/external.py`: `read_from_codex` (byte-offset delta over the
  resolved rollout), `read_from_vibe` (cumulative byte cursor over the sorted
  `journal/*.jsonl` stream; file-list shrink → `truncated`), `_codex_stream_size`
  / `_vibe_stream_size`; `READERS` entries now expose `read_from` + `size`.
  Thread validation still happens before any filesystem access.
- `orchestration/monitor.py`: tail state `{key, offset, line_count, gen, elided,
  ino}` owned by the single worker thread; queue messages
  `{gen, key, kind: reset|append|elide}` drained via `tail_messages()`; snapshot
  gains `tail_status = {key, offset, line_count, following, error}` and a single
  `tail_error` field (offset and queued content unchanged on error, next tick
  retries); reset loads the last `TAIL_INITIAL_LINES = 200` lines, appends are
  capped at `TAIL_MAX_LINES = 1000` with a cumulative elision marker via the
  pure helper `tail_append`; rotation/truncation (size < offset or inode
  change) triggers a reset; `set_tail_following` toggles follow mode.
- `orchestration/gui.py`: the left pane is now a vertical split — transcript
  list on top, read-only tail `Text` (horizontal + vertical scrollbars) below;
  `apply_tail_messages` applies reset/append/elide with gen+key staleness drop,
  auto-scrolls while following (`yview()[1] == 1.0` sampled before inserts),
  and shows `tail_error` in the indicator label. The widget is only mutated
  via a normal→mutate→disabled toggle.
- `tests/test_agent_control_plane_l5_tail.py` (new): offset append-only
  semantics, torn line, truncation, redaction, containment/symlink validation,
  `tail_append` cap, codex/vibe `read_from` cursors + safety, model-level
  reset/append/rotation/error-contract/elision, static scan of `external.py`.
- `tests/test_agent_control_plane_l5.py`: the §16.5 static scan now also
  covers `orchestration/external.py`.
- Docs: `CHANGELOG.md`, spec v1.5 header + §13 L5 row, `docs/monitoring.md`,
  `docs/orchestration.md`, `README.md`.

## Try it

```powershell
.\.venv\Scripts\python.exe -B -m orchestration gui --interval 2
```

Expected: select a run/step in the Transcript tab (or an external
source/thread) — the left pane's lower half shows the last 200 lines of the
transcript and appends new lines on each poll, like `tail -f`; when the
transcript rotates or shrinks, the tail resets to the newest content; the
indicator label shows the offset/line count or the tail error.

## Verification

- `.\.venv\Scripts\python.exe -B -m unittest discover -s tests` — 80 tests OK
  (70 previous + 10 in `tests/test_agent_control_plane_l5_tail.py`), all
  offline with synthetic fixtures (temp workspace transcripts, fixture
  `ACP_AGENT_HOME` with Codex rollout / Vibe journals, `MonitorModel` driven
  by `refresh_once()` with `autostart=False`, `Path.open` patched to prove no
  filesystem access on unsafe threads).

## Known limitations

- The tail follows the backing file resolved at selection time; a Codex/Vibe
  stream that rotates to a *new* file (new inode) resets via the size/inode
  check, but exotic mid-stream file-list growth for Vibe journals is only
  surfaced as `truncated` on shrink, per §16.8.
- Symlink rejection is exercised in tests only where the platform permits
  creating symlinks (Windows without `SeCreateSymbolicLinkPrivilege` skips
  that assertion).
