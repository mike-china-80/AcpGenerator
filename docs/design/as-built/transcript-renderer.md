# As built - the transcript renderer at its four surfaces

as-built: transcript-renderer

**As built at `0794e92`.** One renderer serves the CLI transcript, `--follow`,
the MCP tool and the GUI live tail: the same record at the same width prints the
same bytes on all four. This page is not one of the five operator-facing
surfaces of `T10a`; it is the renderer record the plan's `T10b` row asks for
next to them, because the terminal experience is the largest user-facing
surface of the build. It reads the frozen format table of
`docs/tasks/transcript-renderer.md` §4 and restates no rendered string of its
own.

Derived from: ### 16.8 Live tail of the selected transcript (v1.5 — normative)

## 1. The record set, captured

Six stored records, one fixed timestamp, rendered at the declared width of 80
(`TRANSCRIPT_WIDTH`), quoted from
`docs/design/demo/expected/12-render-transcript.txt`:

```text
14:10:43 <- item/completed  PROMPT summarise the plan
14:10:43 <- item/completed  AGENT reading the plan
14:10:43 <- session/update  TOOL [in_progress] execute Starting team_lead -- first output line
14:10:43 <- session/update  USAGE used=55245/400000 prompt=529440 completion=9549 cached=478080 total=538989
14:10:43 <- WARN unrecognized configuration setting
14:10:43 <- error id=2 {"code": -32601, "message": "no such method"}
```

Six of the eleven labels of the closed set appear here - `PROMPT`, `AGENT`,
`TOOL`, `USAGE`, `WARN` and the error-response shape. The five the record set
does not reach (`THOUGHT`, `PERMISSION`, `STATUS`, `UPDATE`, `RAW`) are frozen
in the format table of the note and asserted by the committed renderer suite;
this page does not invent an example for them.

## 2. Four surfaces, one byte sequence

| Surface | Entry point | Captured |
| --- | --- | --- |
| `acpgen transcript` (pretty mode) | `transcripts.render(records, width=80)` | `expected/12` |
| `--follow` | `transcripts.render_stream(entries, width=80)` | `expected/13` |
| the MCP `orchestration_transcript` tool and the external journal | `external.render_external_text(source, text, width=80)` | `expected/14` |
| the GUI live tail | the same `render` at the pane's column count | not captured: a pane width is a runtime value |

The demo prints `demo: four renderer surfaces at width 80: byte-identical`, and
it computes that by comparing the four lists, not by reading a constant: three
of the four are captured as files and the fourth is the GUI pane's call of the
same function. The three captured files are byte-identical to each other.

## 3. What the renderer guarantees, quoted from the note

| Property | As built | Where it is frozen |
| --- | --- | --- |
| one label per record from a closed set of eleven, and no other token begins a per-item line | shipped | `docs/tasks/transcript-renderer.md` §2 item 1 |
| one record is one physical line: `\n`, `\r`, `\t`, `chr(27)` and `chr(7)` never survive | shipped | the same, §2 item 2 |
| an absent field prints `-`, a missing timestamp prints `--:--:--`, no line is label-only, blank or trailing-spaced | shipped | the same, §2 item 3 |
| one width step: the canonical default is no width, `80` for the CLI, `--follow` and the MCP tool, the pane's column count for the GUI; only free-text detail is dropped | shipped | the same, §2 item 4 |
| one redaction invariant across reset and delta, so no surface prints a line whose fields `redact()` would change | shipped | the same, §2 item 5 |
| **Amendment (`L1`, `9b8166e`) — the masked value is one token, and three surfaces printed a stored line through no gate.** The invariant in the row above held for the **rendered** path only: `raw_line` clipped a stored line before it masked it (`RAW x sk-…` in the clear), shape 8 carried a left `\b` that kept a key glued to a word in the clear (`padsk-…`) while masking the same key after a space, and the `--raw` arm of `views` and of `external` printed a stored line through neither `clip` nor `redact`. A masked value also printed as a fragment: `clip()` cut `***REDACTED***` at the 200-character cap, and `fit()` cut it after the ellipsis. The landing masks before it truncates, and both truncators print the token whole | shipped at `9b8166e`, re-measured at `2698d68`: `raw_line('x sk-' + 'A'*20)` → `RAW x ***REDACTED***`, an empty stored line → `RAW -`; `clip(redact_text('x'*187 + ' sk-' + 'B'*40))` → 183 characters, `...`, `***REDACTED***`, **200** columns exact; `fit('14:10:43 <- RAW ' + 'z'*48 + '***REDACTED***' + ' tail', 80)` → **80** columns ending `...***REDACTED***`, and unchanged at 120 and 200; a cut that lands before the token drops it whole and never prints a fragment, down to the pane's own floor (`PANE_MIN_COLUMNS`, 20). Unchanged byte for byte: the eleven labels of `R-A-01`, the 80-column budget, `-`, `--:--:--`, the `->`/`<-` markers, the four transcript-state sentences and the masked form itself. One cost, measured and not a defect: without the left delimiter the rule also masks prose - a word carrying `sk-` and eight more identifier characters is masked inside a sentence (`risk-assessment` → `ri***REDACTED***`) - which is fail-closed, and the same token then marks a hidden secret and a word that tripped the rule. Recorded as `FR-17` in `../review.md` | `R-A-03` as pinned beside it, `docs/tasks/transcript-renderer.md` §2 item 5, and the four cases of `tests/test_orchestration_transcripts.MaskTokenCutTest`. No captured file of `docs/design/demo/expected/` carries a masked value, so the demo cannot exhibit this shape: the cases are the evidence, and the 17-file set is not to be extended for it |
| one renderer for every surface | shipped | the same, §2 item 6 |

## 4. The one line over the budget, and why

`USAGE` is 108 columns at width 80. That is the declared behaviour and not a
clip failure: the field names of `USAGE` are preserved tokens, `fit` never drops
a preserved token, and a line over the budget exists **only** when it carries
one (format table, the `USAGE` row and the `Width behaviour` column). The
observer's view of it is in `../review.md` finding `FR-8`.

## 5. States observed

| State | Observed | How |
| --- | --- | --- |
| records present | one line per record, exit `0` | `expected/12`-`14` |
| a stored line that is not JSON | `RAW <clipped text>`, never a label-only line | the format table's `RAW` row |
| absent fields | `-`, and `--:--:--` for a missing timestamp | the note's §3 table of the three mandated changes |
| a line over the width budget | only with a preserved token, as in §4 | the `USAGE` line above |

## 6. What is a check and what is a judgement

- Checked by machine: the demo's recursive diff and its four-way equality
  comparison, the marker set, the single `Derived from:` locator, and the
  byte-identity of every fence line with a declared source. The committed suite
  independently asserts the six-producer byte equality at one width, the
  control-byte property on a fixture that carries the bytes, and the redaction
  invariant on a fixture that carries a secret.
- A review judgement, not an assertion: whether the label column is scannable,
  whether the `USAGE` line reads well at 80 columns, and whether the stamp
  prefix earns its twelve columns. No test asserts any of those.
- Not claimed: that a rendering is human-readable in the sense of pleasant. The
  measurements above are structural.
