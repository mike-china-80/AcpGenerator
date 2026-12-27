"""Consult any model from the console and keep what is retained (`R-OG-59`).

A consultation is one question put to one agent and model, with what the operator chose to
show: pages of the console rendered as images, or files of the repository. Four rules shape it:

* **Nothing leaves without confirmation** (`R-OG-59.1`). :func:`plan` lists what would be sent
  and to which provider, and returns a digest of that list. :func:`create` refuses a send whose
  digest is not the list the operator confirmed, so what was confirmed is what is sent.
* **Nothing is written in the checkout** (`R-OG-59.2`). The agent runs in a scratch directory,
  in its read-only mode, and what it is shown is put in its prompt: it needs no access to the
  checkout. A permission it asks for is recorded with the exact command and refused, unless
  the operator allowed commands for this consultation.
* **An answer is data** (`R-OG-59.3`, `R-OG-59.4`). It is stored with its agent, model, time and
  what was shown, split into findings, and nothing in it is executed or launched: the operator
  keeps, drops or edits each finding.
* **Kept findings join the next specification** (`R-OG-59.4`) with the answers of `R-OG-56`,
  each with its source, through the same launch (`bridge.bugfix_prepare`).
"""

import base64
import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from . import backends
from .state import WorkflowError, now, validate_choice
from .transcripts import redact_text

#: The two tables of the store this module owns, created additively (`R-OG-59.3`).
CONSULT_TABLES = ("consultations", "consult_findings")
SCHEMA = (
    "CREATE TABLE IF NOT EXISTS consultations ("
    " id TEXT PRIMARY KEY, created TEXT NOT NULL, agent TEXT NOT NULL, model TEXT,"
    " served_model TEXT, question TEXT NOT NULL, shown TEXT NOT NULL DEFAULT '[]',"
    " allow_commands INTEGER NOT NULL DEFAULT 0, status TEXT NOT NULL DEFAULT 'queued'"
    " CHECK (status IN ('queued', 'running', 'answered', 'failed')),"
    " answer TEXT, error TEXT, permissions TEXT NOT NULL DEFAULT '[]', finished TEXT)",
    "CREATE TABLE IF NOT EXISTS consult_findings ("
    " consult_id TEXT NOT NULL REFERENCES consultations(id), ordinal INTEGER NOT NULL,"
    " text TEXT NOT NULL, state TEXT NOT NULL DEFAULT 'open'"
    " CHECK (state IN ('open', 'kept', 'dropped')), edited INTEGER NOT NULL DEFAULT 0,"
    " PRIMARY KEY (consult_id, ordinal))",
)

#: The pages of the console a consultation may show, as images (`R-OG-59.1`).
PAGES = (
    ("Runs", "/"), ("Launch", "/launch"), ("Questions", "/questions"),
    ("Profiles", "/profiles"), ("Providers", "/providers"), ("Ollama", "/ollama"),
)
#: The agents that take an image in their prompt: `agy acp` says so in its `initialize`.
IMAGE_AGENTS = ("agy", "ollama")
#: Who receives what is sent, by agent: the provider the operator is asked to confirm.
PROVIDER_NAMES = {"claude": "Anthropic", "vibe": "Mistral", "codex": "OpenAI", "agy": "Google",
                  "ollama": "the local model"}
MAX_FILES = 20
MAX_FILE_BYTES = 200_000
MAX_QUESTION_CHARS = 8000
MAX_FINDING_CHARS = 4000
#: Files that are never shown to a model, whatever the operator asks (`R-OG-59.1`).
REFUSED_PATH = re.compile(
    r"(^|/)(\.git|\.env[^/]*|\.acp-orchestrator|\.ssh|\.gnupg|[^/]*\.(sqlite3?|db|pem|key|p12|pfx)"
    r"|id_[a-z0-9]+|credentials[^/]*|secrets?[^/]*)(/|$)", re.IGNORECASE)
FINDINGS_REQUEST = (
    "Answer as a numbered list: one finding per item, each a single self-contained statement."
)
REFUSAL_AGENT = "Choose one of the agents of this console."
REFUSAL_QUESTION = "Write the question to ask (at most 8000 characters)."
REFUSAL_PAGE = "That page is not one the console can show."
REFUSAL_IMAGE = "This agent takes no image: show files only, or choose an agent that takes images."
REFUSAL_FILE = "A file shown must be a text file of the repository, outside the console's own state."
REFUSAL_FILES = "Show at most 20 files of at most 200 KB each."
REFUSAL_DIGEST = "What will be sent changed since it was listed; list it again and confirm."
REFUSAL_FINDING = "That finding cannot be changed this way."
REFUSAL_AUTHORITY = "The console address is not a loopback address."
AUTHORITY_PATTERN = re.compile(r"^127\.0\.0\.1:\d{1,5}$")


class ConsultRefusal(WorkflowError):
    """A refusal with one fixed sentence, which echoes no operand."""


def ensure_schema(db):
    """Create the two tables when absent, in one write transaction (additive and idempotent)."""

    tables = {row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}
    if set(CONSULT_TABLES) <= tables:
        return
    with db:
        db.execute("BEGIN IMMEDIATE")
        for statement in SCHEMA:
            db.execute(statement)


def _has_tables(db):
    tables = {row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}
    return set(CONSULT_TABLES) <= tables


def _read_file(workspace, name):
    """``(relative name, text)`` of one file shown, or a refusal."""

    if not isinstance(name, str) or not name.strip() or "\0" in name:
        raise ConsultRefusal(REFUSAL_FILE)
    root = Path(workspace).resolve()
    try:
        path = (root / name).resolve()
        relative = path.relative_to(root).as_posix()
    except (OSError, ValueError):
        raise ConsultRefusal(REFUSAL_FILE) from None
    if REFUSED_PATH.search(relative) or not path.is_file():
        raise ConsultRefusal(REFUSAL_FILE)
    try:
        if path.stat().st_size > MAX_FILE_BYTES:
            raise ConsultRefusal(REFUSAL_FILES)
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        raise ConsultRefusal(REFUSAL_FILE) from None
    return relative, text


def plan(workspace, request, root=None):
    """What a consultation would send, as data; nothing is sent and nothing is written.

    Returns ``{"agent", "model", "provider", "question", "items", "digest", "summary"}``.
    Each item is ``{"kind": "page" | "file", "name", "detail"}``. The digest covers the agent,
    the model, the question and every item, so a send that carries another digest is refused.

    `R-OG-72.1`: a model is checked the same way Launch and a per-step picker check theirs -
    against :func:`orchestration.web.views_json.model_choices`'s own list (the measured
    catalogue, together with the agent's provider's default) - and refused with the shared
    message :func:`orchestration.backends.model_selection_refusal` builds, so the three
    pickers share one refusal path and one message shape (`R-OG-67.4`).
    """

    from .web import views_json

    agent = request.get("agent")
    if agent not in backends.AGENT_KINDS:
        raise ConsultRefusal(REFUSAL_AGENT)
    model = validate_choice(request.get("model"))
    if model:
        listing = views_json.model_choices(root, agent)
        if listing and model not in listing:
            raise ConsultRefusal(backends.model_selection_refusal(agent, model))
    question = request.get("question")
    if not isinstance(question, str) or not question.strip() or len(question) > MAX_QUESTION_CHARS:
        raise ConsultRefusal(REFUSAL_QUESTION)
    pages = request.get("pages") or []
    files = request.get("files") or []
    if not isinstance(pages, list) or not isinstance(files, list) or len(files) > MAX_FILES:
        raise ConsultRefusal(REFUSAL_FILES)
    known = dict(PAGES)
    items = []
    for name in pages:
        if name not in known:
            raise ConsultRefusal(REFUSAL_PAGE)
        if agent not in IMAGE_AGENTS:
            raise ConsultRefusal(REFUSAL_IMAGE)
        items.append({"kind": "page", "name": name,
                      "detail": f"the {name} page of the console ({known[name]}), as an image"})
    for name in files:
        relative, text = _read_file(workspace, name)
        items.append({"kind": "file", "name": relative,
                      "detail": f"the text of {relative} ({len(text.encode('utf-8'))} bytes), "
                                "with secrets masked"})
    provider = PROVIDER_NAMES.get(agent, agent)
    digest = hashlib.sha256(json.dumps(
        [agent, model, question, items], sort_keys=True).encode("utf-8")).hexdigest()
    shown = "; ".join(f"{item['kind']} {item['name']}" for item in items) or "nothing but the question"
    return {
        "agent": agent, "model": model, "provider": provider, "question": question,
        "items": items, "digest": digest, "allow_commands": request.get("allow_commands") is True,
        "summary": (("This stays on this machine, for the local model: the question "
                     if agent == "ollama" else
                     f"This leaves this machine for {provider}, through {agent}: the question ")
                    +
                    f"({len(question)} characters) and {shown}."),
    }


def new_id():
    return os.urandom(6).hex()


def create(db, workspace, request, root=None):
    """Store one consultation as queued, after the confirmed digest matches (`R-OG-59.1`)."""

    listed = plan(workspace, request, root=root)
    if request.get("digest") != listed["digest"]:
        raise ConsultRefusal(REFUSAL_DIGEST)
    ensure_schema(db)
    consult_id = new_id()
    with db:
        db.execute("BEGIN IMMEDIATE")
        db.execute(
            "INSERT INTO consultations (id, created, agent, model, question, shown, allow_commands)"
            " VALUES (?, ?, ?, ?, ?, ?, ?)",
            (consult_id, now(), listed["agent"], listed["model"], listed["question"],
             json.dumps(listed["items"]), 1 if listed["allow_commands"] else 0))
    return consult_id


# -- the run ---------------------------------------------------------------------------------


def default_renderer(authority, path, width=1024):
    """The PNG bytes of one served page, rendered by the headless browser this host has.

    The page is fetched from this console's own loopback address and nowhere else.
    """

    candidates = [os.environ.get("CHROME"), str(Path.home() / ".local" / "bin" / "chromium"),
                  "google-chrome", "chromium", "chromium-browser", "microsoft-edge"]
    browser = next((c for c in candidates if c and (Path(c).is_file() or shutil.which(c))), None)
    if browser is None:
        raise ConsultRefusal("No browser is installed to render a page as an image.")
    with tempfile.TemporaryDirectory() as scratch:
        target = Path(scratch) / "page.png"
        subprocess.run(
            [browser, "--headless", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
             f"--window-size={width},1600", f"--screenshot={target}",
             f"http://{authority}{path}"],
            check=False, capture_output=True, timeout=60, cwd=scratch)
        if not target.is_file():
            raise ConsultRefusal("The page could not be rendered as an image.")
        return target.read_bytes()


def prompt_parts(workspace, row, authority, renderer):
    """``(blocks, text)``: the ACP content blocks and the text prompt of one consultation.

    Every item the operator confirmed is in the prompt as one captioned block, so the list the
    agent receives can be read back and compared with the list that was confirmed.
    """

    blocks, sections = [], []
    for item in json.loads(row["shown"]):
        if item["kind"] == "page":
            path = dict(PAGES)[item["name"]]
            blocks.append({"type": "text", "text": f"Page: {item['name']} ({path})"})
            png = renderer(authority, path)
            blocks.append({"type": "image", "mimeType": "image/png",
                           "data": base64.b64encode(png).decode("ascii")})
        else:
            _relative, text = _read_file(workspace, item["name"])
            sections.append(f"File: {item['name']}\n```\n{redact_text(text)}\n```")
    text = "\n\n".join(sections + [f"Question: {row['question']}", FINDINGS_REQUEST])
    return blocks, text


def build_agent(kind, scratch, model, transcript=None):
    """One backend of this console, working in ``scratch`` and never in the checkout."""

    classes = {"vibe": backends.VibeAcp, "codex": backends.Codex,
               "claude": backends.Claude, "agy": backends.AgyAcp,
               "ollama": backends.OllamaAcp}
    arguments = {"transcript": transcript, "env": None}
    if model:
        arguments["model"] = model
    if kind == "claude":
        arguments["write"] = False
    return classes[kind](scratch, **arguments)


def _tool_text(params):
    """The exact command or action a permission request names, as the agent sent it."""

    call = (params or {}).get("toolCall") or {}
    raw = call.get("rawInput")
    parts = [str(call.get("title") or "")]
    if isinstance(raw, dict):
        parts.append(str(raw.get("command") or raw.get("cmd") or json.dumps(raw, sort_keys=True)))
    elif raw:
        parts.append(str(raw))
    return " ".join(part for part in parts if part)[:1000]


def permission_handler(agent, allowed, log):
    """The answer to a permission request: recorded, then refused unless commands are allowed."""

    from .acp import refuse_interactive

    def answer(message):
        if message.get("method") != "session/request_permission":
            refuse_interactive(agent.client.transport, message)
            return
        options = (message.get("params") or {}).get("options") or []
        log.append({"command": redact_text(_tool_text(message.get("params"))), "allowed": bool(allowed)})
        if allowed:
            pick = next((o for o in options if str(o.get("kind", "")).startswith("allow")),
                        options[0] if options else {})
            outcome = {"outcome": "selected", "optionId": pick.get("optionId", "")}
        else:
            reject = next((o for o in options if str(o.get("kind", "")).startswith("reject")), None)
            outcome = ({"outcome": "selected", "optionId": reject.get("optionId", "")}
                       if reject else {"outcome": "cancelled"})
        agent.client.transport.send({"id": message["id"], "result": {"outcome": outcome}})

    return answer


FINDING_LINE = re.compile(r"^\s*(?:\d{1,3}[.)]|[-*•])\s+(.*\S)\s*$")


def parse_findings(answer):
    """The findings of an answer: its numbered or bulleted items, else its paragraphs.

    The result is data. Nothing in it is looked at as an instruction, a path or a command.
    """

    findings, current = [], None
    for line in (answer or "").splitlines():
        found = FINDING_LINE.match(line)
        if found:
            current = [found.group(1)]
            findings.append(current)
        elif current is not None and line.strip() and line.startswith((" ", "\t")):
            current.append(line.strip())
        elif not line.strip():
            current = None
    texts = [" ".join(parts) for parts in findings]
    if not texts:
        texts = [p.strip() for p in re.split(r"\n\s*\n", answer or "") if p.strip()]
    return [text[:MAX_FINDING_CHARS] for text in texts]


def execute(db, workspace, consult_id, authority, make_agent=None, renderer=None):
    """Run one queued consultation to its end and store the answer or the failure.

    ``make_agent`` and ``renderer`` are the test seams: a stub backend and a stub renderer.
    The agent works in a scratch directory in its read-only mode; its answer is stored as data.
    """

    row = db.execute("SELECT * FROM consultations WHERE id = ?", (consult_id,)).fetchone()
    if row is None or row["status"] != "queued":
        raise ConsultRefusal(REFUSAL_FINDING)
    with db:
        db.execute("BEGIN IMMEDIATE")
        db.execute("UPDATE consultations SET status = 'running' WHERE id = ?", (consult_id,))
    log, answer, served, error = [], None, None, None
    interrupted = False
    try:
        blocks, text = prompt_parts(workspace, row, authority, renderer or default_renderer)
        with tempfile.TemporaryDirectory(prefix="consult-") as scratch:
            agent = (make_agent or build_agent)(row["agent"], scratch, row["model"])
            with agent:
                if getattr(agent, "client", None) is not None:
                    agent.client.on_request_handler = permission_handler(
                        agent, bool(row["allow_commands"]), log)
                agent.prompt_blocks = blocks
                session = agent.start_or_resume(None, write=False)
                status, result = agent.run(
                    session, text, stopped=lambda: False, record_turn=lambda turn: None)
                answer = getattr(agent, "last_message", "") or (result if status == "passed" else "")
                served = getattr(agent, "model_served", None)
                if not answer:
                    error = result
    except (WorkflowError, OSError, KeyError, ValueError) as exc:
        error = str(exc)
    except KeyboardInterrupt:
        interrupted, error = True, "The consultation was interrupted."
    answer = redact_text(answer) if answer else answer
    with db:
        db.execute("BEGIN IMMEDIATE")
        db.execute(
            "UPDATE consultations SET status = ?, answer = ?, error = ?, served_model = ?,"
            " permissions = ?, finished = ? WHERE id = ?",
            ("answered" if answer else "failed", answer, redact_text(error) if error else None,
             served if isinstance(served, str) else None, json.dumps(log), now(), consult_id))
        if answer:
            for ordinal, finding in enumerate(parse_findings(answer), 1):
                db.execute("INSERT INTO consult_findings (consult_id, ordinal, text) VALUES (?, ?, ?)",
                           (consult_id, ordinal, finding))
    if interrupted:
        raise KeyboardInterrupt  # recorded first (`R-OG-74.5`); the command still exits 130
    return "answered" if answer else "failed"


# -- reading and the findings ------------------------------------------------------------------


def list_consultations(db):
    if not _has_tables(db):
        return []
    return [dict(row) for row in db.execute(
        "SELECT id, created, agent, model, served_model, status, question FROM consultations"
        " ORDER BY created DESC, id")]


def get(db, consult_id):
    """One consultation with its findings, or ``None``."""

    if not _has_tables(db):
        return None
    row = db.execute("SELECT * FROM consultations WHERE id = ?", (str(consult_id),)).fetchone()
    if row is None:
        return None
    found = dict(row)
    found["shown"] = json.loads(row["shown"] or "[]")
    found["permissions"] = json.loads(row["permissions"] or "[]")
    found["findings"] = [dict(f) for f in db.execute(
        "SELECT ordinal, text, state, edited FROM consult_findings WHERE consult_id = ?"
        " ORDER BY ordinal", (row["id"],))]
    return found


def set_finding(db, consult_id, ordinal, state=None, text=None):
    """Keep, drop or reopen one finding, and/or replace its text (`R-OG-59.3`)."""

    if state is not None and state not in ("open", "kept", "dropped"):
        raise ConsultRefusal(REFUSAL_FINDING)
    if text is not None and (not isinstance(text, str) or not text.strip()
                             or len(text) > MAX_FINDING_CHARS):
        raise ConsultRefusal(REFUSAL_FINDING)
    if isinstance(ordinal, bool) or not isinstance(ordinal, int):
        raise ConsultRefusal(REFUSAL_FINDING)
    if not _has_tables(db):
        raise ConsultRefusal(REFUSAL_FINDING)
    row = db.execute("SELECT 1 FROM consult_findings WHERE consult_id = ? AND ordinal = ?",
                     (str(consult_id), ordinal)).fetchone()
    if row is None:
        raise ConsultRefusal(REFUSAL_FINDING)
    if str(finding_ref(consult_id, ordinal)) in launched_refs(db):
        raise ConsultRefusal("This finding was already launched.")
    with db:
        db.execute("BEGIN IMMEDIATE")
        if state is not None:
            db.execute("UPDATE consult_findings SET state = ? WHERE consult_id = ? AND ordinal = ?",
                       (state, str(consult_id), ordinal))
        if text is not None:
            db.execute("UPDATE consult_findings SET text = ?, edited = 1 WHERE consult_id = ?"
                       " AND ordinal = ?", (redact_text(text), str(consult_id), ordinal))


def finding_ref(consult_id, ordinal):
    """The one name of a finding in the audit trail and on the page."""

    return f"consult:{consult_id}/{ordinal}"


def launched_refs(db):
    """The refs a `launch-bugfix` audit row names (answers and findings alike)."""

    from .state import launched_answer_refs

    return launched_answer_refs(db)


def source_text(row):
    """Where a finding comes from, for the specification it joins (`R-OG-59.4`)."""

    model = row.get("served_model") or row.get("model") or "the model the agent chose"
    return f"consultation {row['id']}, {row['agent']} · {model}, {row['created']}"


def pending_findings(db):
    """The kept findings no launch has taken yet, oldest first, in the shape of a pending answer."""

    if not _has_tables(db):
        return []
    launched = launched_refs(db)
    found = []
    for row in db.execute(
            "SELECT c.*, f.ordinal AS n, f.text AS finding FROM consult_findings f"
            " JOIN consultations c ON c.id = f.consult_id WHERE f.state = 'kept'"
            " ORDER BY c.created, c.id, f.ordinal"):
        ref = finding_ref(row["id"], row["n"])
        if ref in launched:
            continue
        found.append({"ref": ref, "consult_id": row["id"], "ordinal": row["n"],
                      "text": row["finding"], "source": source_text(dict(row)),
                      "created": row["created"]})
    return found
