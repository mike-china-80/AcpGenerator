# Transcript renderer conformance (T2) — the frozen format table

Plan: [docs/plans/acpgen-and-monitor-plan.md](../plans/acpgen-and-monitor-plan.md)
revision v7, task `T2` (plan §3 row `T2`, acceptance checks §4.8, measured
properties §1.5, host scope §4.0.3, the "could not fail" substitutions §4.13).

Norm: [spec/acpgen_and_monitor.spec](../../old_spec/acpgen_and_monitor.spec) —
Part A §5.2 `R-A-01` (closed label set, one shape per label), Part A §16.8
`R-A-02` (one renderer) and `R-A-03` (one redaction invariant). The three
`R-A-01` consequences that are visible behaviour changes are enumerated in
[docs/tasks/spec-truthup-labels.md](spec-truthup-labels.md) §8.

**Status sheet.** `T2` is implemented and measured on the acceptance host. The
format table in §4 below is **frozen**: `T2b`, `T3`, `T1b-2` and `T10b` read it
from here and may not restate a rendered string of their own.

| Field | Value |
| --- | --- |
| Task | `T2` — renderer conformance |
| Owner | `developer` |
| Signed | `developer`, this landing |
| Review | `product_designer` **approved at `2698d68`**, code `ASB-ACCEPT-RENDERER-MASK-01` (the terminal experience itself: surfaces, widths and cost in [docs/design/review.md](../design/review.md) `FR-17` and [docs/design/as-built/transcript-renderer.md](../design/as-built/transcript-renderer.md) §3), `tester` **pending**, `itso` **pending** (redaction clauses of `R-A-03`) |
| Code changed | `orchestration/transcripts.py`, `views.py`, `external.py`, `monitor.py`, `monitoring_gui.py`, `mcp.py`, `__main__.py` (width plumbing only) |
| Tests changed | none — `tests/` is `T3`'s; §10 lists the eight assertions that still encode a withdrawn shape |
| Authority changed | none (`T2` writes no `spec/` text) |

## 1. Pins and host

| Item | Measured value | Command |
| --- | --- | --- |
| `git rev-parse HEAD` | `b2bfd7f574876bd27a0f82f1b3ac7dfc0c529206` | `git rev-parse HEAD` |
| Authority blob at HEAD | sha256 `f129d102669fa5c1108d04a4931afb86a40b81d67d99d149f972773b55f1fd3d`, 2812 lines | `git show HEAD:spec/acpgen_and_monitor.spec \| sha256sum`, `\| wc -l` |
| Authority blob on disk while this landing was measured | sha256 `7176ab295f5ee80e14349ba0385a5b586d7c6da5b5581a4c71590ce7334d8b94`, 2907 lines | `sha256sum spec/acpgen_and_monitor.spec`, `wc -l` |
| Does that disk blob move the renderer norm? | **No**: `git diff spec/acpgen_and_monitor.spec` touches Part B's Status row and §7 only (the `R-A-11` select-prompt block of `T1b-1a`); no added or removed line mentions `R-A-01`, `R-A-02`, `R-A-03`, §16.8, a label word or `USAGE` | `git diff spec/acpgen_and_monitor.spec \| grep '^[-+].*\(R-A-0[123]\|16\.8\|USAGE\|RAW\|label\)'` → no output |
| Interpreter | `3.14.7 (tags/v3.14.7:823f032, Aug 5 2026) [MSC v.1944 64 bit (AMD64)]` | `../.venv/Scripts/python.exe -V` from `tests/` |
| Platform | win64, default umask `0022` | `platform.machine()` → `AMD64`; `umask` → `0022` |
| Tk | `9.0.4`, constructs headless | `root.tk.call('info','patchlevel')` in the preview script |

`T2` is a code-only task, so under §4.0.3 its result is valid **on this host
only**: win64 CPython 3.14.7. No POSIX measurement is claimed.

## 2. What the renderer now guarantees

1. **One label per record from the closed set** (`R-A-01`): `PROMPT`, `AGENT`,
   `THOUGHT`, `TOOL`, `PERMISSION`, `USAGE`, `STATUS`, `UPDATE`, `ERROR`,
   `WARN`, `RAW`. No other token begins a per-item line: an unrecognised kind
   takes `UPDATE`, on both the `session/update` and the `item/completed` path.
2. **One record is one physical line.** `clip()` removes an ANSI/OSC escape
   sequence whole, turns every remaining control byte into whitespace, collapses
   the whitespace run and truncates with the ASCII `...`. `\n`, `\r` and `\t`
   therefore never survive, and neither do `chr(27)` and `chr(7)`.
3. **Absent fields print `-`,** a record with no timestamp prints `--:--:--`.
   No line is label-only, blank or trailing-spaced.
4. **One width step.** `transcripts.fit(line, width)` fits a rendered line; the
   canonical default is *no width* (`width=None`), `TRANSCRIPT_WIDTH = 80` for
   `transcript`, `--follow` and the MCP tool, and the pane's column count for
   the GUI. Only the line's free-text detail is dropped, never a preserved
   token, so a line over the budget exists **only** when it carries one.
5. **One redaction invariant** (`R-A-03`). `redact()` runs inside the renderer
   for every record, and `views.transcript_text` / `views.follow_transcript`
   redact what they read before handing records over; the reset load
   (`monitor._tail_reset`), every delta (`render_text_line`), the CLI pretty
   path, the MCP tool and the GUI pane therefore mask alike and no surface can
   print a line whose fields `redact()` would change.
6. **One renderer for every surface** (`R-A-02`): the CLI pretty mode,
   `transcript --follow`, the MCP `orchestration_transcript` tool and the GUI
   live tail print the same bytes for the same record at the same width.

## 3. The three mandated behaviour changes (from `R-A-01`)

These are the visible changes [spec-truthup-labels.md](spec-truthup-labels.md) §8
predicted; all three are applied here.

| # | Before | Now | Clause |
| --- | --- | --- | --- |
| a | `USAGE ... prompt=? completion=?` | `USAGE ... prompt=- completion=-` | `R-A-01` (b): every field prints its value or `-` |
| b | item path uppercased the unknown kind: `SOMEFUTUREITEM {...}` | `UPDATE someFutureItem {...}` | `R-A-01` (b)/(a): one label family, the closed set |
| c | update path omitted absent segments: `TOOL [] -- out` | `TOOL [-] - id=call-1 -- out` | `R-A-01` (b): status, kind, title each print `-`; the title falls back to `id=<toolCallId>` first |

## 4. The frozen format table

One row per label. "Head" is the part `fit()` never clips; "detail" is the part
it may drop. `clip()` applies to every field named below (it is the one control
byte and whitespace rule of §2 item 2) and caps a field at `MAX_TEXT = 200`
characters.

| Label | Shape (frozen) | Read from | Absent-field form | Clip rule | Preserved tokens (never clipped by `fit`) | Width behaviour |
| --- | --- | --- | --- | --- | --- | --- |
| — (envelope) | `HH:MM:SS -> <method>` / `HH:MM:SS <- <method>` | record `ts`, `dir`, `method` (also `item/completed` and `session/update` headers) | `--:--:--` for `ts` | `ts` and arrow are literal; `method` through `clip()` | timestamp, direction, method | head only: an over-width envelope line is kept whole |
| `PROMPT` | `PROMPT <text>` | `item/completed` item, kind `userMessage`: `text`, else the ACP `content` shape | `-` | text through `clip()`, placeholder `[non-text content]` for a content part with no text | label word | text is detail |
| `AGENT` | `AGENT <text>` | `agent_message_chunk` update; `agentMessage` item: `text`, else `content` dict/list | `-` | as `PROMPT` | label word | text is detail |
| `THOUGHT` | `THOUGHT <text>` | `agent_thought_chunk` update; `agentThought`/`agent_thought`/`thought` item | `-` | as `PROMPT` | label word | text is detail |
| `TOOL` | `TOOL [<status>] <kind> <title> -- <first content text>` | update `tool_call`/`tool_call_update` and item `toolCall`/`tool_call`/`functionCall`: `toolCall.status/kind/title/toolCallId`, the same fields at the container's top level, a nested `toolCall` inside `content`, and the first `text` of `content` | `-` in every segment; `<title>` falls back to `id=<toolCallId>` **before** `-`; the ` -- <text>` segment is emitted only when a content text exists | status, kind, title, text through `clip()` | `[<status>]`, kind, title, `id=` | text is detail; a long title overflows rather than being cut |
| `PERMISSION` | `PERMISSION id=<id> <title> options: <names>` | `session/request_permission`: envelope `id`, `params.toolCall.title` → `params.title`/`label` → first `toolCall.locations[].path` → `toolCall.kind` → `id=<toolCallId>` → `-`; option `name` → `optionId` → `-` | `-` per field, `options: -` when no option carries a name | title and names through `clip()` | `id=`, `options:`, title, option names | head only |
| `USAGE` | `USAGE used=<used>/<size> prompt=<p> completion=<c> cached=<x> total=<t>` | `usage_update` (`used`, `size`, `_meta.*Tokens`); item `usage`/`usageUpdate` | `-` per counter | counters through `clip()` | field names, `USAGE` | head only |
| `STATUS` | `STATUS ok=<true\|false>  <summary>` | an `agentMessage` item or chunk whose text parses as `{"ok":…, "summary":…}` | `-` for `summary` | summary through `clip()` | `STATUS`, `ok=` | summary is detail |
| `UPDATE` | `UPDATE <kind> <clipped JSON>` | any record whose kind the set does not name; an external journal record (its own `type` is the kind) | `-` for kind | JSON through `clip()`, `ensure_ascii=True` | `UPDATE` | JSON is detail |
| `ERROR` | `ERROR <text>` | an `error` item (`message`, else its content text, else its JSON) | `-` | text through `clip()` | label word | text is detail |
| `WARN` | `WARN <text>` | a stderr record classified `warn` | `-` | text through `clip()` | label word | text is detail |
| `RAW` | `RAW <clipped text>` | a stored line that does not parse as JSON | never empty: the payload is the line itself | the line through `clip()` | `RAW` | text is detail |
| — (stderr) | `HH:MM:SS <- <classification><payload>` | record `dir == "stderr"`: `ts`, `level`, `payload` | `--:--:--` for `ts`; empty classification for `info` | payload through `clip()` | timestamp, direction, `ERROR `/`WARN ` | payload is detail |
| — (result) | `HH:MM:SS <arrow> result id=<id>` plus `  <optionId>` | a record carrying `result`; `result.outcome.optionId` | `-` for `id` | optionId through `clip()` | timestamp, direction, `id=`, `optionId` | head only |
| — (error response) | `HH:MM:SS <arrow> error id=<id> <clipped JSON>` | a record carrying `error` | `-` for `id` | JSON through `clip()` | timestamp, direction, `id=` | JSON is detail |

Read rules that the table depends on:

- **One reader per field, both paths.** `_tool_fields()` reads a tool record's
  status, kind, title, `toolCallId` and first content text from the nested
  `toolCall` object and from the container's top level, so the item path and the
  update path cannot disagree (`R-A-01` (c)).
- **The title fallback is `title` → `name` → `id=<toolCallId>` → `-`.** `name` is
  the legacy item field a `functionCall` carries; it is a title source, not a
  second shape.
- **A non-text content part prints `[non-text content]`** where a chunk or item
  carries a `content` shape with no text; a record that carries no content at all
  prints `-`.
- **`WARN`** is carried by a stderr record classified `warn` and **`ERROR`** by an
  `error` item. A stderr record of level `error` takes the stderr envelope shape
  below with the `ERROR ` classification token after the direction marker, not
  the `ERROR` label position — that is `R-A-01` (e), the single statement of the
  stderr display shape, and the two must not be confused: one is a label, the
  other a classification token.
- **`RAW` never prints a label-only line**: an empty stored line renders
  `RAW -`.

## 5. Width

| Surface | Width passed | Where |
| --- | --- | --- |
| `transcripts.render` / `render_stream` / `render_text_line` / `render_text_lines` | `width=None` (canonical default: no width) | function signature |
| `transcript RUN STEP` (CLI pretty) | `TRANSCRIPT_WIDTH = 80` | `orchestration/__main__.py`, `views.transcript_text` |
| `transcript --follow` | `80` | `orchestration/__main__.py`, `views.follow_transcript` |
| MCP `orchestration_transcript` | `80` | `orchestration/mcp.py` |
| GUI live tail and Transcript pane | the pane's column count | `monitoring_gui.sync_pane_width()` → `MonitorModel.set_tail_width()`; floored at `PANE_MIN_COLUMNS = 20`; a change re-reads the tail at the new width |

`fit(line, width)` returns the line unchanged when `width is None`, when it
already fits, or when the preserved head alone fills the budget. Otherwise it
keeps `width - len(head) - 3` characters of detail and appends `...`. The
default is no width **by design**: the format table, not a magic number, decides
what may be dropped, and only the surfaces named above impose 80.

## 6. The four states (`R-A-01` (d), Part A §5.2)

| State | stdout | stderr | exit |
| --- | --- | --- | --- |
| absent | nothing | `Error: No transcript for RUN STEP attempt N: nothing was captured.` | 1 |
| present and empty | header + `No transcript for RUN STEP attempt N.` | nothing | 0 |
| present but unparsable | header + one `RAW` line per foreign line | `Warning: N stored line(s) of this transcript are not JSON; they render as RAW.` | 0 |
| non-JSON stored line (any state) | `RAW <clipped line>` in file order | (as above) | — |

No message names a filesystem path: the path-free sentences above replace
`No transcript at <path>.` and the GUI's tail error keeps the same shape.

A **torn trailing line** (a last line with no final newline that does not parse)
is held back: it is neither rendered nor counted, because it is a half-written
append, not a record. This is the one case where a stored byte is not shown, and
it is the reason `read_transcript_details` reports `torn` separately from
`unparsed`.

## 7. Surfaces and producers

| Producer | Status |
| --- | --- |
| `views.transcript_text` | header + `render_stream()` at the console width |
| `transcripts.render` | one line per record at `width` |
| `transcripts.render_text_line` | one stored line, `RAW` when it is not JSON |
| `views.follow_transcript` | header + the same lines, then the same line renderer per delta |
| `external.render_external_text` | console-envelope lines through `render_text_line`; other journal lines through `render_external` |
| the tail queue (`MonitorModel._tail_reset` / `_tail_append`) | `render(redact(record) …)` and `render_text_line(line, width)` |

`monitoring_gui.format_tail_line` is **deleted**: the pane inserts the rendered
lines it receives, so it holds no display shape of its own.

**`external.render_external`'s fifth shape: routed, not carried as a residue.**
The external path has three cases and one shape family:

| External record | Rendered | Example (width 80) |
| --- | --- | --- |
| a console capture line inside the journal (`method` or `dir` present) | through the shared console renderer, exactly as on the CLI | `14:10:43 <- session/update  AGENT external envelope` |
| a journal record of the journal's own kind | the shared `UPDATE` shape, the journal's `type` as the kind, the codex `timestamp` / vibe `sequence` as the stamp | `1 <- UPDATE user_message {"text": "hi"}` |
| a line that is not JSON | `RAW` | `RAW plain journal noise` |

`render_external` is the only implementation: the reset load
(`MonitorModel._tail_reset`), the delta (`render_external_text`), the CLI
external pretty mode and the MCP tool all call it, so an envelope line inside a
journal reads the same on all four. This is plan §4.8's "routed through the
renderer" branch; there is no second label family anywhere in `orchestration/`
and no accepted residue to name.

## 8. Evidence — commands and results

Host for every row: win64 CPython 3.14.7, `.venv`, run from
`/mnt/c/DEV/AcpGenerator/tests` (tests) or the repository root (preview).

| # | Command | Result |
| --- | --- | --- |
| 1 | `../.venv/Scripts/python.exe -m unittest test_orchestration_monitor_follow` | `Ran 8 tests` — `OK` |
| 2 | `../.venv/Scripts/python.exe -m unittest test_orchestration_transcripts` | `Ran 30 tests` — `FAILED (failures=8)`; all eight encode a shape `R-A-01` withdrew (§10) |
| 3 | `../.venv/Scripts/python.exe -m unittest test_static_scans` | `Ran 12 tests` — `OK` (layering: `orchestration/` still imports the standard library only; `monitoring_gui` still names `tkinter` inside a function body) |
| 4 | `../.venv/Scripts/python.exe -m unittest test_acpgen_packaging test_acpgen_diff test_spec_authority test_spec_truthup` | `Ran 113 tests` — `OK` |
| 5 | `.venv/Scripts/python.exe build/previews/renderer/render_preview.py` | `52 checks, 0 failed`, exit 0 (output kept at `build/previews/renderer/last-run.txt`) |
| 6 | `.venv/Scripts/python.exe -m compileall -q orchestration` | silent, exit 0 |

The preview script (5) is the runnable preview of this task: it renders a
32-record synthetic fixture set at width 80 **and** at no width, prints every
line with its column count, and checks, in plan §4.8's order:

- no label-only, blank or trailing-spaced line; no `\n`, `\r`, `\t`, ESC or BEL
  on any rendered line; no `[31m` remnant; one physical line per record;
- three lines over 80 columns in the fixture set (`108`, `81`, `117`) and every
  one of them has a preserved head that already fills the budget;
- the six producers byte-identical at width 80 (`views.transcript_text`,
  `transcripts.render`, `render_text_line`, `views.follow_transcript`,
  `external.render_external_text`, the tail queue) — 32 lines each;
- the four states through the real CLI, with exit codes 1/0/0/0 and the exact
  sentences of §6, and no filesystem path in any of them;
- `--raw` byte-identical to the stored JSONL, including a foreign line kept
  verbatim; `--last 3` → 4 lines;
- the GUI tail's **external** reset path: its lines equal both
  `external.render_external` and the delta path `render_external_text` for the
  same journal, and no line is raw JSONL;
- **four planted violations**, each of which must and does redden the property
  it guards: a renderer that stops stripping control bytes, an unfitted line, the
  old label-only shape, and a renderer that stops redacting;
- the GUI pane in-process on Tk 9.0.4: a 300-character unbreakable token
  mounted whole, `wrap == "word"`, no horizontal scrollbar, `xview() == (0.0,
  1.0)`, four display lines.

## 9. Known limitations and residues

1. **`--last N` windows rendered lines, not records,** so on a transcript that
   holds foreign lines the window counts a `RAW` line as one line. On a clean
   capture the two are identical.
2. **`MAX_TEXT = 200` still caps a single field**, so a title or a text longer
   than 200 characters is clipped by `clip()` before the width step. `fit()`
   never clips a preserved token; `clip()` still caps the field's bytes. Removing
   that cap is a separate decision and is not claimed here.
3. **The pane width is measured from `TkFixedFont` glyphs** (one glyph = one
   column). It is correct for the mono font the pane mandates (§16.8); a
   proportional font would be measured optimistically.
4. **A resized pane re-reads the tail** (`set_tail_width` clears the tail key), so
   the pane flickers to a full reload on a resize. That is the price of fitting
   at render time and is the reason the width is only sent when it changes.
5. **No POSIX measurement**, no real-terminal measurement and no browser
   measurement: contrast, zoom, screen-reader traversal and browser-side
   rebinding stay `BLK-WEB-RENDER`.
6. **The GUI check is a preview check, not a committed test**: `tests/` is
   `T3`'s, and `T3` owns the stored fixture builder. The preview script is under
   `build/previews/renderer/` (git-ignored) and is named here so the evidence is
   reproducible.
7. **Redaction at render time masks the eight closed key names.** The pattern
   stage on a string value is `T2b`'s; because `redact()` is called inside the
   renderer, `T2b`'s extension reaches every surface without a second change.
8. **The authority blob moved while this landing was measured** (byte-for-byte
   `T1b-1a`'s Part B §7 block: 2812 → 2907 lines, `f129d102` → `7176ab29`). The
   renderer norm is untouched (§1), but the pin is the Lead's to record, and a
   later write that does touch `R-A-01`/§16.8 voids this table.

## 10. Test assertions that still encode a withdrawn shape — for `T3`

Measured at the pin of §1 with `../.venv/Scripts/python.exe -m unittest
test_orchestration_transcripts`: 30 tests, 8 failures, all in that module. Each
line below is the **new** rendering; the test's expectation is the withdrawn one.

| Test | Expected by the test (withdrawn) | Rendered now | Clause |
| --- | --- | --- | --- |
| `RenderSessionUpdateTest.test_tool_call_update_with_content` | `TOOL [] -- first output line second line` | `TOOL [-] - id=call-1 -- first output line second line` | `R-A-01` (b) |
| `…test_tool_call_update_status_on_content_tool_call` | `TOOL [completed] Run tests` | `TOOL [completed] - Run tests` | `R-A-01` (b) |
| `…test_bare_tool_call_update_falls_back_to_tool_call_id` | `TOOL [completed] id=call-9` | `TOOL [completed] - id=call-9` | `R-A-01` (b) |
| `…test_tool_call_update_keeps_id_only_when_no_title_and_no_text` | `TOOL [] -- out` | `TOOL [-] - id=call-1 -- out` | `R-A-01` (b) |
| `RenderHygieneTest.test_render_text_line_passes_non_json_through` | `not json at all` / `123` | `RAW not json at all` / `UPDATE - 123` | `R-A-01` (d) |
| `…test_render_text_lines_window_and_blanks` | `garbage line` | `RAW garbage line` | `R-A-01` (d) |
| `RenderExternalTextTest.test_vibe_journal_line_uses_external_renderer` | contains `USER_MESSAGE` | `42 <- UPDATE user_message {"text": "hi"}` | `R-A-01` (a) + §7 |
| `…test_codex_rollout_line` | contains `RESPONSE_ITEM` | `14:10:43 <- UPDATE response_item {"kind": "message"}` | `R-A-01` (a) + §7 |

No test file was edited by this landing. `T3` owns
`tests/test_orchestration_transcripts.py` and the stored-not-captured fixture
builder; its evidence must assert the shapes of §4 or the table and the code have
diverged.

## 11. How to try it

```text
# the pretty timeline at 80 columns, and the same lines unfitted
.venv/Scripts/python.exe build/previews/renderer/render_preview.py

# the CLI surfaces of one stored attempt
python -m orchestration transcript RUN STEP            # width 80
python -m orchestration transcript RUN STEP --last 5   # window of 5 lines
python -m orchestration transcript RUN STEP --raw      # stored JSONL, one line per line; a value is masked (***REDACTED***) not reprinted
python -m orchestration transcript RUN STEP --follow   # same renderer, streaming

# the GUI live tail: the pane's own column width
python -m orchestration gui
```

## 12. Signature

Signed by the **developer** for `T2`, on the host and pin of §1: the code and
the format table above are one artifact, and the table is frozen for `T2b`,
`T3`, `T1b-2` and `T10b`.

Reviews: `product_designer` **approved**, code `ASB-ACCEPT-RENDERER-MASK-01` - the
terminal experience itself (plan §3's design-impact register), walked on `9b8166e`
at 80, 120 and 200 columns and at the GUI pane's own count, with the findings, the
widths and the cost recorded in [docs/design/review.md](../design/review.md)
`FR-17` and in
[docs/design/as-built/transcript-renderer.md](../design/as-built/transcript-renderer.md)
§3. Still **pending**: `tester` (independent verification, in a session other than
`T3`'s author, plan §4.10) and `itso` (the `R-A-03` redaction clauses). This note
claims no approval from `tester` or `itso`, and it claims **no conformance to the
masked form's literal**: the value placeholder is `***REDACTED***` today, and the
`key: ***REDACTED***` form on every surface plus the pattern stage on string leaves
are `T2b`'s to assert at the entry points.
