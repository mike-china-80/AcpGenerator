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
UNRENDERED_RECORD = "an update this page renders in the raw view only"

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
    """The `HH:MM:SS` column of one record, or ``""`` when it carries none."""

    raw = record.get("ts")
    text = "" if raw is None else str(raw)
    return text[11:19] if len(text) >= 19 else ""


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

    when = f'<span class="rt-time">{escaped(stamp)}</span> ' if stamp else ""
    label = f'<span class="rt-speaker">{escaped(speaker)}</span>'
    return f'<p class="rt-speech{css}">{when}{label} {_inline(text)}</p>'


def _tool_markup(title, outcome, detail, stamp):
    """One tool call: one line with its outcome, and an expandable detail."""

    when = f'<span class="rt-time">{escaped(stamp)}</span> ' if stamp else ""
    line = (
        f'<p class="rt-tool">{when}'
        f'<span class="rt-speaker">{escaped(SPEAKER_TOOL)}</span> '
        f"{_inline(title or UNRENDERED_RECORD)}"
        + (f" - {_inline(outcome)}" if outcome else "")
        + "</p>"
    )
    if detail:
        line += (
            f'<details class="rt-detail"><summary>{escaped(DETAIL_SUMMARY)}</summary>'
            f"<pre><code>{escaped(detail)}</code></pre></details>"
        )
    return line


def _record_markup(record):
    """One stored record as a list of blocks: speech, tool, thought, console.

    A record whose shape the grammar does not know is one console line naming that
    fact - never a JSON dump, which is the one thing `R-OG-19.2` forbids.
    """

    stamp = _stamp(record)
    if record.get("dir") == "stderr":
        return [
            f'<p class="rt-error">{escaped(stamp)} '
            f'<span class="rt-speaker">{escaped(SPEAKER_CONSOLE)}</span> '
            f"{_inline(_chunk_text(record) or record.get('text') or UNRENDERED_RECORD)}</p>"
        ]
    if "error" in record:
        return [
            f'<p class="rt-error">{escaped(stamp)} '
            f'<span class="rt-speaker">{escaped(SPEAKER_CONSOLE)}</span> '
            f"{_inline(UNRENDERED_RECORD)}</p>"
        ]
    if "result" in record:
        result = record.get("result")
        plain = result if isinstance(result, (str, int, float)) else UNRENDERED_RECORD
        return [
            f'<p class="rt-console">{escaped(stamp)} '
            f'<span class="rt-speaker">{escaped(SPEAKER_CONSOLE)}</span> '
            f"{_inline(str(plain)[:400])}</p>"
        ]
    params = record.get("params") if isinstance(record.get("params"), dict) else {}
    update = params.get("update") if isinstance(params.get("update"), dict) else None
    if update is None:
        item = params.get("item") if isinstance(params.get("item"), dict) else None
        if item is not None:
            update = item
        else:
            return [f'<p class="rt-console">{_inline(UNRENDERED_RECORD)}</p>']
    kind = str(update.get("sessionUpdate") or update.get("kind") or update.get("type") or "")
    text = _chunk_text(update)
    if kind in THOUGHT_KINDS:
        return [
            f'<details class="rt-thought"><summary>{escaped(THOUGHT_SUMMARY)}</summary>'
            f"<p>{_inline(text)}</p></details>"
        ]
    if kind in TOOL_KINDS:
        title = update.get("title") or update.get("toolName") or ""
        outcome = update.get("status") or ""
        detail = _chunk_text(update.get("content"))
        return [_tool_markup(str(title), str(outcome), str(detail), stamp)]
    if kind in SPEECH_KINDS or text:
        return [_speaker_line(SPEAKER_AGENT, text, stamp)]
    return [f'<p class="rt-console">{escaped(stamp)} {_inline(UNRENDERED_RECORD)}</p>']


def render_transcript(entries):
    """One attempt's records as readable markup (`R-OG-19.2`, `R-OG-19.3`).

    ``entries`` is what ``transcripts.read_transcript_details`` returns -
    ``{"record": ...}`` and ``{"raw": line}`` items, already masked by the
    caller. Consecutive speech chunks of the agent are joined into **one**
    paragraph, which is the clause's "chunks joined" limb; a thought is
    collapsed; an error is highlighted; a stored line that is not JSON keeps its
    place with the console's own `RAW` label.
    """

    blocks = []
    speech = []

    def flush_speech():
        if speech:
            blocks.append(_speaker_line(SPEAKER_AGENT, "".join(speech)))
            speech.clear()

    for entry in entries or []:
        if "raw" in entry:
            flush_speech()
            blocks.append(
                f'<p class="rt-raw">{escaped(RAW_LABEL)} '
                f"<code>{_inline(entry.get('raw'))}</code></p>"
            )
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
        blocks.extend(_record_markup(record))
    flush_speech()
    return "\n".join(blocks)
