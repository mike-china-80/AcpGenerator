"""The one renderer of a stored document into HTML (`R-OG-19.4`, `RD-289`).

Two pure functions, text in and escaped markup out: :func:`render` for the run's
plan - the file the console writes at `docs/plans/run-<RUN_ID>-plan.md` (`R-A-54`)
- and :func:`render_transcript` for the records of one attempt (`R-OG-19.2`).

**Purity is the contract.** This module imports `html` and nothing else. It holds
no path, opens nothing, resolves no run and reads no store: the caller resolves
the plan file and the transcript's records, masks them (`R-OG-19.3`, `R-OG-5.4`)
and hands the text in. `tests/test_web_transcript.py` asserts the import set with
an AST scan, and `tests/test_web_reader.py`'s opener equality keeps this module
out of the set that opens a file.

**No link and no style, ever.** A URL in a plan renders as its own text: the page
emits no `href` built from file content, no `<script>`, no `style` attribute and
no inline handler, so a planted tag, a planted `</table><script>` and a planted
`javascript:` href all arrive as text (`R-OG-19.4`'s Check). Headings start at
`<h3>` because the page already carries its own `<h1>` and `<h2>`.

**The transcript's grammar** (`R-OG-19.2`): in time order; who speaks, named
(agent, tool, console); the agent's message chunks joined into one paragraph; a
tool call on one line with its outcome and an expandable detail; a thought
collapsed; an error highlighted; and no raw JSON anywhere. A record this grammar
does not know is one console line saying so - the raw view is one click away on
the page that carries it, and that view is the console's own.
"""

import html

#: The heading level a document's own `#` maps onto: the page owns `<h1>`/`<h2>`.
HEADING_START = 3

#: The six heading levels HTML has, so `#######` cannot mint a seventh.
MAX_LEVEL = 6

#: The two speaker labels the grammar adds to the stored record's own (tool and
#: console): the agent's speech, and an unnamed record.
SPEAKER_AGENT = "Agent"
SPEAKER_TOOL = "Tool"
SPEAKER_CONSOLE = "Console"

#: What a record this grammar does not render states in its place.

#: The label a stored line that is not JSON carries (`R-A-01` (d)).
RAW_LABEL = "RAW"

#: The word a thought's summary carries before its text is opened.
THOUGHT_SUMMARY = "Thought"

#: The word a tool call's expandable detail carries.
DETAIL_SUMMARY = "Detail"

#: The chunk kinds of the stored ACP updates this grammar joins (`R-OG-19.2`).
SPEECH_KINDS = ("agent_message_chunk", "agentMessageChunk")
THOUGHT_KINDS = ("agent_thought_chunk", "agentThoughtChunk")
TOOL_KINDS = ("tool_call", "toolCall", "tool_call_update", "toolCallUpdate")


def escaped(value):
    """The one escaper of this module: quote-safe, `None` becomes empty."""

    return html.escape("" if value is None else str(value), quote=True)


def _inline(text):
    """One line of prose: escaped, with `**bold**` and `` `code` `` marked up.

    Nothing else is interpreted. A tag, an entity and a URL all arrive as text,
    which is what makes the planted-tag check red-capable rather than decorative.
    A masked value is left exactly as it stands: the console's `***REDACTED***`
    token contains the bold delimiter, and marking it up would print
    `*<strong>REDACTED</strong>*` - a form the mask scan must always see whole.
    """

    safe = escaped(text)
    if "***" not in safe:
        while "**" in safe:
            before, _, rest = safe.partition("**")
            middle, sep, after = rest.partition("**")
            if not sep or "*" in middle or "<" in middle:
                safe = before + "**" + rest
                break
            safe = before + "<strong>" + middle + "</strong>" + after
    while "`" in safe:
        before, _, rest = safe.partition("`")
        middle, sep, after = rest.partition("`")
        if not sep:
            safe = before + "`" + rest
            break
        safe = before + "<code>" + middle + "</code>" + after
    return safe


def _is_table_rule(line):
    stripped = line.strip()
    if not stripped.startswith("|") or not stripped.endswith("|"):
        return False
    cells = [cell.strip() for cell in stripped.strip("|").split("|")]
    return bool(cells) and all(cell and set(cell) <= set("-: ") for cell in cells)


def _table_cells(line):
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def _table(lines, index):
    """``(html, next index)`` for one Markdown table starting at ``index``."""

    header = _table_cells(lines[index])
    body = []
    cursor = index + 2
    while cursor < len(lines) and lines[cursor].strip().startswith("|"):
        body.append(_table_cells(lines[cursor]))
        cursor += 1
    head = "".join(f'<th scope="col">{_inline(cell)}</th>' for cell in header)
    rows = []
    for row in body:
        cells = "".join(f"<td>{_inline(cell)}</td>" for cell in row)
        rows.append(f"<tr>{cells}</tr>")
    markup = (
        f"<table>\n<thead>\n<tr>{head}</tr>\n</thead>\n<tbody>\n"
        + ("\n".join(rows) or '<tr><td colspan="1">No row.</td></tr>')
        + "\n</tbody>\n</table>"
    )
    return markup, cursor


def render(text):
    """A plan's text as document markup: headings, lists, tables, prose (`19.4`).

    A fenced block becomes `<pre><code>`; a heading becomes `<h3>` to `<h6>`; a
    table becomes a `<table>` with `<th scope="col">`; a list becomes `<ul>` or
    `<ol>`; everything else is one paragraph per blank-line-separated run. An
    empty text renders nothing, and the caller states its absence in words.
    """

    lines = str(text or "").splitlines()
    blocks = []
    paragraph = []
    list_items = []
    ordered = False
    fence = []
    in_fence = False

    def flush_paragraph():
        if paragraph:
            blocks.append(f"<p>{_inline(' '.join(paragraph))}</p>")
            paragraph.clear()

    def flush_list():
        nonlocal ordered
        if list_items:
            tag = "ol" if ordered else "ul"
            items = "".join(f"<li>{_inline(item)}</li>" for item in list_items)
            blocks.append(f"<{tag}>{items}</{tag}>")
            list_items.clear()
        ordered = False

    def flush_fence():
        if fence:
            blocks.append("<pre><code>" + escaped("\n".join(fence)) + "</code></pre>")
            fence.clear()

    index = 0
    while index < len(lines):
        line = lines[index]
        stripped = line.strip()
        if in_fence:
            if stripped.startswith("```"):
                in_fence = False
                flush_fence()
            else:
                fence.append(line)
            index += 1
            continue
        if stripped.startswith("```"):
            flush_paragraph()
            flush_list()
            in_fence = True
            index += 1
            continue
        if not stripped:
            flush_paragraph()
            flush_list()
            index += 1
            continue
        if stripped.startswith("|") and index + 1 < len(lines) and _is_table_rule(lines[index + 1]):
            flush_paragraph()
            flush_list()
            markup, index = _table(lines, index)
            blocks.append(markup)
            continue
        if stripped.startswith("#"):
            flush_paragraph()
            flush_list()
            level = len(stripped) - len(stripped.lstrip("#"))
            heading = stripped[level:].strip()
            tag = min(MAX_LEVEL, max(HEADING_START, HEADING_START + level - 1))
            blocks.append(f"<h{tag}>{_inline(heading)}</h{tag}>")
            index += 1
            continue
        if stripped.startswith("- ") or stripped.startswith("* "):
            flush_paragraph()
            if ordered:
                flush_list()
            list_items.append(stripped[2:].strip())
            index += 1
            continue
        if stripped[:2].rstrip(".").isdigit() and (
            stripped.split(".", 1)[0].isdigit() and stripped[len(stripped.split(".", 1)[0]):].startswith(".")
        ):
            flush_paragraph()
            if list_items and not ordered:
                flush_list()
            ordered = True
            list_items.append(stripped.split(".", 1)[1].strip())
            index += 1
            continue
        flush_list()
        paragraph.append(stripped)
        index += 1
    if in_fence:
        flush_fence()
    flush_paragraph()
    flush_list()
    return "\n".join(blocks)


def _stamp(record):
    """The stored UTC instant of one record, or ``""`` when it carries none (`R-OG-27`)."""

    raw = record.get("ts")
    return "" if raw is None else str(raw)


def _time_cell(stored):
    """One stored instant as a `data-utc` time: the browser shows it in the viewer's zone.

    The text is the stored `HH:MM:SS` for a reader without the script; the script
    replaces it with the viewer's `YYYY-MM-DD HH:MM:SS` and offset (`R-OG-27.1`).
    """

    if not stored:
        return ""
    text = str(stored)
    clock = text[11:19] if len(text) >= 19 else text
    return f'<time class="rt-time" data-utc="{escaped(text)}">{escaped(clock)}</time>'



def _chunk_text(value):
    """The text of one ACP content value: `text`, `content.text`, or nothing."""

    if isinstance(value, str):
        return value
    if isinstance(value, list):
        return "".join(_chunk_text(part) for part in value)
    if not isinstance(value, dict):
        return ""
    text = value.get("text")
    if text:
        return str(text)
    content = value.get("content")
    return _chunk_text(content) if content is not None else ""


def _speaker_line(speaker, text, stamp="", css=""):
    """One speech paragraph: who speaks, the time, and the text as running prose."""

    when = f"{_time_cell(stamp)} " if stamp else ""
    label = f'<span class="rt-speaker">{escaped(speaker)}</span>'
    return f'<p class="rt-speech{css}">{when}{label} {_inline(text)}</p>'


#: The status word of a tool call that has not ended (`R-OG-28.2`).
OPEN_STATUSES = ("pending", "in_progress", "inProgress")
#: What a tool call reads when the attempt ended before its last update.
NOT_FINISHED = "not finished"
#: The closing line's words: `N` technical records are in the raw view (`R-OG-28.1`).
TECHNICAL_NOTE = "technical records are in the raw view"
#: The mark a repeated line carries, `x` and its count (`R-OG-28.3`).
REPEAT_MARK = "x{count}"
#: The plan item states the readable plan line prints.
PLAN_KINDS = ("plan",)
#: The updates that carry one fact for the reader, rendered as one short line.
FACT_KINDS = {
    "current_mode_update": "Mode",
    "currentModeUpdate": "Mode",
    "usage_update": "Usage",
    "usageUpdate": "Usage",
}
#: The updates that are purely technical and stay in the raw view only.
TECHNICAL_KINDS = (
    "available_commands_update", "availableCommandsUpdate",
    "config_option_update", "configOptionUpdate",
)


def _tool_status(update):
    return str(update.get("status") or "")


def _plan_text(update):
    """The items of a plan update, each with its status, joined in one line."""

    items = []
    for entry in update.get("entries") or []:
        if not isinstance(entry, dict):
            continue
        content = str(entry.get("content") or entry.get("title") or "").strip()
        state = str(entry.get("status") or "").strip()
        if content:
            items.append(f"{content} ({state})" if state else content)
    return "; ".join(items) if items else "no items"


def _fact_text(label, update):
    """A short readable line for a mode or usage update (`R-OG-28.1`)."""

    if label == "Mode":
        mode = update.get("currentModeId") or update.get("modeId") or update.get("mode")
        return f"mode {mode}" if mode else ""
    used = update.get("used")
    size = update.get("size")
    if used is not None and size is not None:
        return f"usage {used} of {size} tokens"
    return ""


def _classify(record):
    """One stored record as a block, or ``None`` for a technical record (`R-OG-28.1`).

    The kinds are: ``speech`` and ``thought`` (agent prose), ``tool`` (one call,
    merged by its identifier), ``line`` (one readable fact, error or result) and
    ``None`` for what stays in the raw view only.
    """

    stamp = _stamp(record)
    if record.get("dir") == "stderr":
        text = _chunk_text(record) or record.get("text") or ""
        return {"kind": "line", "speaker": SPEAKER_CONSOLE, "css": "rt-error",
                "text": str(text), "stamp": stamp}
    if "error" in record:
        error = record.get("error")
        message = error.get("message") if isinstance(error, dict) else error
        return {"kind": "line", "speaker": SPEAKER_CONSOLE, "css": "rt-error",
                "text": str(message or "error"), "stamp": stamp}
    if "result" in record:
        result = record.get("result")
        if isinstance(result, (str, int, float)) and not isinstance(result, bool):
            return {"kind": "line", "speaker": SPEAKER_CONSOLE, "css": "rt-console",
                    "text": str(result)[:400], "stamp": stamp}
        return None
    params = record.get("params") if isinstance(record.get("params"), dict) else {}
    update = params.get("update") if isinstance(params.get("update"), dict) else None
    if update is None:
        item = params.get("item") if isinstance(params.get("item"), dict) else None
        if item is None:
            return None
        update = item
    kind = str(update.get("sessionUpdate") or update.get("kind") or update.get("type") or "")
    if kind in TECHNICAL_KINDS:
        return None
    if kind in PLAN_KINDS:
        return {"kind": "line", "speaker": SPEAKER_AGENT, "css": "rt-console",
                "text": f"plan: {_plan_text(update)}", "stamp": stamp}
    if kind in FACT_KINDS:
        text = _fact_text(FACT_KINDS[kind], update)
        if not text:
            return None
        return {"kind": "line", "speaker": SPEAKER_CONSOLE, "css": "rt-console",
                "text": text, "stamp": stamp}
    text = _chunk_text(update)
    if kind in THOUGHT_KINDS:
        return {"kind": "thought", "text": text, "stamp": stamp}
    if kind in TOOL_KINDS:
        return {
            "kind": "tool",
            "id": str(update.get("toolCallId") or update.get("id") or ""),
            "title": str(update.get("title") or update.get("toolName") or ""),
            "status": _tool_status(update),
            "detail": str(_chunk_text(update.get("content")) or ""),
            "stamp": stamp,
        }
    if kind in SPEECH_KINDS or text:
        return {"kind": "speech", "text": text, "stamp": stamp}
    return None


def _tool_markup(block, ended):
    """One tool call: one line carrying its last status, and an expandable detail."""

    status = block["status"]
    if ended and status in OPEN_STATUSES:
        status = NOT_FINISHED
    when = f"{_time_cell(block['stamp'])} " if block["stamp"] else ""
    line = (
        f'<p class="rt-tool">{when}'
        f'<span class="rt-speaker">{escaped(SPEAKER_TOOL)}</span> '
        f"{_inline(block['title'] or 'tool call')}"
        + (f" - {_inline(status)}" if status else "")
        + "</p>"
    )
    if block["detail"]:
        line += (
            f'<details class="rt-detail"><summary>{escaped(DETAIL_SUMMARY)}</summary>'
            f"<pre><code>{escaped(block['detail'])}</code></pre></details>"
        )
    return line


def _line_markup(block, count):
    """One readable line, with its repeat count when it repeats (`R-OG-28.3`)."""

    when = f"{_time_cell(block['stamp'])} " if block["stamp"] else ""
    repeat = f' <span class="rt-repeat">{escaped(REPEAT_MARK.format(count=count))}</span>' if count > 1 else ""
    return (
        f'<p class="{block["css"]}">{when}'
        f'<span class="rt-speaker">{escaped(block["speaker"])}</span> '
        f"{_inline(block['text'])}{repeat}</p>"
    )


def render_transcript(entries, ended=True):
    """One attempt's records as readable markup (`R-OG-19.2`, `R-OG-28`)."""

    messages, note = transcript_messages(entries, ended)
    return "\n".join(messages + ([note] if note else []))


def transcript_messages(entries, ended=True):
    """One attempt as ``(messages, note)``: one markup string per message, and the closing note.

    A *message* is one rendered block (`R-OG-87.1`): a paragraph of speech, a thought, a tool
    line, an error or result line (with its repeat count), or a stored line the console labels
    `RAW`. The server cuts pages out of this list, so the browser never receives the rest. The
    note is the closing count of technical records (`R-OG-28.1`), or ``""``.

    ``entries`` is what ``transcripts.read_transcript_details`` returns -
    ``{"record": ...}`` and ``{"raw": line}`` items, already masked by the caller.

    * Consecutive speech chunks of the agent are one paragraph (`R-OG-19.2`).
    * A thought is collapsed; an error is highlighted; a stored line that is not
      JSON keeps its place with the console's `RAW` label.
    * A tool call is one line: its identifier merges every later update into that
      line, so the line carries the last status (`R-OG-28.2`). A call still open
      when the attempt ended reads "not finished".
    * Consecutive lines of the same speaker and text are one line with a repeat
      count (`R-OG-28.3`).
    * A purely technical record is left out of the readable view and counted in
      one closing line (`R-OG-28.1`); the raw view still lists it.
    """

    blocks = []
    tools = {}
    speech = []
    technical = 0

    def flush_speech():
        if speech:
            blocks.append({"kind": "speech", "text": "".join(speech), "stamp": ""})
            speech.clear()

    for entry in entries or []:
        if "raw" in entry:
            flush_speech()
            blocks.append({"kind": "raw", "raw": entry.get("raw")})
            continue
        record = entry.get("record")
        record = record if isinstance(record, dict) else {}
        params = record.get("params") if isinstance(record.get("params"), dict) else {}
        update = params.get("update") if isinstance(params.get("update"), dict) else None
        kind = "" if update is None else str(
            update.get("sessionUpdate") or update.get("kind") or update.get("type") or ""
        )
        if kind in SPEECH_KINDS:
            speech.append(_chunk_text(update))
            continue
        flush_speech()
        block = _classify(record)
        if block is None:
            technical += 1
            continue
        if block["kind"] == "tool" and block["id"]:
            known = tools.get(block["id"])
            if known is not None:
                known["status"] = block["status"] or known["status"]
                known["title"] = block["title"] or known["title"]
                known["detail"] = block["detail"] or known["detail"]
                continue
            tools[block["id"]] = block
        blocks.append(block)
    flush_speech()

    rendered = []
    previous = None
    count = 0
    for block in blocks:
        if block["kind"] == "line":
            key = (block["speaker"], block["text"])
            if key == previous:
                count += 1
                continue
            if previous is not None:
                rendered.append(_line_markup(previous_block, count))
            previous, previous_block, count = key, block, 1
            continue
        if previous is not None:
            rendered.append(_line_markup(previous_block, count))
            previous, previous_block, count = None, None, 0
        if block["kind"] == "raw":
            rendered.append(
                f'<p class="rt-raw">{escaped(RAW_LABEL)} '
                f"<code>{_inline(block['raw'])}</code></p>"
            )
        elif block["kind"] == "speech":
            rendered.append(_speaker_line(SPEAKER_AGENT, block["text"], block["stamp"]))
        elif block["kind"] == "thought":
            rendered.append(
                f'<details class="rt-thought"><summary>{escaped(THOUGHT_SUMMARY)}</summary>'
                f"<p>{_inline(block['text'])}</p></details>"
            )
        elif block["kind"] == "tool":
            rendered.append(_tool_markup(block, ended))
    if previous is not None:
        rendered.append(_line_markup(previous_block, count))
    note = (f'<p class="rt-note">{escaped(str(technical))} {escaped(TECHNICAL_NOTE)}</p>'
            if technical else "")
    return rendered, note
