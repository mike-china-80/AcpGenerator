# Human-readable transcript lines (Part A v1.12 amendment, next version)

Specification: [spec/acpgen_and_monitor.spec (Part A)](../../old_spec/acpgen_and_monitor.spec)
v1.12 amendment — §5.2 (pretty mode / `--follow`), §16.8 (GUI live tail),
§13 increments row.

Before v1.12 the shared pretty renderer printed `HH:MM:SS -> method` /
`<- result id=N` only: `session/update` notifications (vibe-acp tool calls,
agent thoughts/messages, usage) and `session/request_permission` showed no
detail, and the monitoring GUI live tail showed the raw JSONL lines. The
amendment makes all of them labeled, plain-ASCII one-liners, in every surface
that uses the renderer.

## Changes

- `orchestration/transcripts.py`: `render()` now appends a detail segment for
  `session/update` (`TOOL [<status>] <kind> <title>`,
  `TOOL [<status>] <title> -- <first content text>`, `THOUGHT <text>`,
  `AGENT <text>`, `USAGE used=U/S prompt=P completion=C cached=CA total=T`,
  unknown shapes fall back to `UPDATE <kind> <clipped JSON>`),
  `session/request_permission` (`PERMISSION id=N <title> options: <names>`),
  results carrying `outcome.optionId` (appended after `result id=N`), and
  §16.10 stderr records (`HH:MM:SS <- [ERROR |WARN ]<payload>`). New helpers
  `render_text_line()` / `render_text_lines()` render raw JSONL text (live-tail
  deltas), passing non-JSON lines through clipped. All details go through
  `clip()` (ASCII `...` truncation); redaction still happens at write/read
  time, the renderer never un-redacts. Surfaces covered automatically because
  they share `render()`: CLI pretty mode, `transcript --follow`, the MCP
  `orchestration_transcript` tool, and the Transcript tab.
- `orchestration/external.py`: `render_external_text()` renders a raw external
  delta (Codex rollout / Vibe journal); lines carrying the console capture
  envelope (dir/seq/method) route through `render_text_line`, the rest through
  `render_external`.
- `orchestration/monitor.py`: the live tail now sends rendered lines to the
  GUI (`render()` on reset, `render_text_line()` per appended line;
  `render_external()` / `render_external_text()` in external mode). The raw
  JSONL is kept model-side only to feed the §16.10 stderr diagnostics.
- `orchestration/monitoring_gui.py`: live-tail pane header is now
  `Live tail — <key>` (was `Live tail (raw)`).
- `tests/test_orchestration_transcripts.py` (new): 23 tests — every
  `session/update` shape, permission request/result, stderr records, regression
  of the pre-v1.12 line shapes, ASCII/`clip()` hygiene, the text helpers, the
  external delta renderer, and a `MonitorModel._refresh_tail` integration test
  asserting the queued tail messages are rendered (reset and append paths).

## Try it

```bash
python -m orchestration transcript RUN_ID STEP --last 20          # pretty, human-readable
python -m orchestration transcript RUN_ID STEP --follow           # tail -f, human-readable
python -m orchestration agent-monitoring                           # left pane: "Live tail — run/step/attempt N"
```

Example rendering of a vibe-acp exchange:

```
14:10:43 <- session/update  USAGE used=55245/400000 prompt=529440 completion=9549 cached=478080 total=538989
14:10:44 <- session/update  TOOL [in_progress] execute Starting team_lead
14:10:44 <- session/request_permission  PERMISSION id=500 dynamic sensitive-file read (bash) options: Allow once, Allow always, Deny
14:10:44 -> result id=500  allow_once
```

## Verification

- `cd tests && ../.venv/Scripts/python.exe -B -m unittest discover -s . -p "test_*.py" -t .`
  — 948 tests; the only failure is the pre-existing, environment-dependent
  `test_acpgen_suggest.RunSuggestTests.test_the_refusal_is_coded_in_process`
  (fails identically with a pristine `orchestration/`, it is a tty-detection
  artifact of this shell and does not import `orchestration`).

## Known limitations

- Pattern redaction is unchanged and still best-effort: the renderer displays
  what was stored, so a secret shape the `SECRET_KEYS` pattern misses would
  show as-is (documented residual risk, spec §10.5).
- `TOOL [...] -- <first content text>` shows only the first text chunk of a
  tool-call update; longer outputs stay in `--raw`.
- Field fallbacks (v1.12): chunk text is read from `text` **or**
  `content.text` (dict or list shape); a permission title falls back through
  `toolCall.title` → `params.title`/`label` → first `toolCall.locations[].path`
  → `toolCall.kind` → `id=<toolCallId>`; a tool call/update with neither title
  nor content text shows `id=<toolCallId>`. Unknown `sessionUpdate` kinds still
  fall back to `UPDATE <kind> <clipped JSON>`.
- `--raw` is unchanged and still prints the stored (redacted) JSONL for
  byte-exact inspection.
