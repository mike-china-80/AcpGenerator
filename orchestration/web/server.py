"""The loopback page: one route table, five headers, one CSP literal (`R-OG-4.8`).

The server serves exactly the rows of :data:`ROUTE_TABLE`. A path outside it is
``404``; a known path with a method outside its own row is ``405`` with an
``Allow`` built from that row's method set and no other. There is no route that
writes, no route that names the state root, and no asset fetched from anywhere
but this directory.

Every response carries the same five headers, and the ``Content-Security-Policy``
value is :data:`CSP_LITERAL` byte for byte - the console's own literal, not the
``default-src 'none'`` that ``acpgen gui`` serves for a page that loads nothing.
A literal that admitted no stylesheet, no script and no poll would pass a
byte-comparison while making this page unrenderable, so the pinned value is the
one that admits the two same-origin assets and nothing else: no wildcard, no
``unsafe-*``, no ``data:``, no nonce.

``Host`` is mandatory and equal to the bound authority. ``Origin``, when present,
is equal to this page's own origin; it is required on every non-safe method, and
an absent ``Origin`` is admissible on ``GET`` and ``HEAD`` so that a local
``curl /`` is answered rather than refused (`R-OG-8.5`).

No response carries a `Server` banner (`R-A-51`), and a store that cannot be
read is answered with one fixed `503` body and one masked stderr line: a failed
read never reaches the client as a status-less reply or a traceback naming local
paths. That path is **total** (`RD-33`): the read is caught by outcome rather
than by an enumerated class list, so a class this module has never met is
answered and not escaped, and :class:`ConsoleServer` replaces the library's
traceback printer, so no exception reaches stderr as a traceback either.
"""

import contextvars
import html
import json
import re
import sys
import time
from datetime import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from .. import bridge, delegations, delivery, flowmap, parallel, pins, projects, textsafe, timeline, transcripts, views
from ..backends import AGENT_KINDS
from ..state import DEFAULT_PHASE, WorkflowError, role_pair_refusal
from . import client, document, gate, reader, views_json
from .reader import ReadOnlyStore, masked

ASSETS = Path(__file__).resolve().parent / "assets"
PAGE_TEMPLATE = "index.html"

# The console's own literal. It admits the page's two same-origin assets and the
# poll a later increment adds; it admits nothing else, and `acpgen gui`'s own
# literal is untouched by this module.
CSP_LITERAL = (
    "default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; "
    "connect-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'"
)

# The five headers, on every response, in this order.
HEADERS = (
    ("Content-Security-Policy", CSP_LITERAL),
    ("X-Content-Type-Options", "nosniff"),
    ("Referrer-Policy", "no-referrer"),
    ("Cache-Control", "no-store"),
    ("X-Frame-Options", "DENY"),
)

HTML_TYPE = "text/html; charset=utf-8"
CSS_TYPE = "text/css; charset=utf-8"
JSON_TYPE = "application/json; charset=utf-8"
JS_TYPE = "text/javascript; charset=utf-8"
#: The three favicon files a page may link, each with its own type (`R-OG-34.5`).
#: Binary, so it is served without the text rule; nothing else is reachable here.
FAVICON_FILES = {
    "favicon.svg": "image/svg+xml; charset=utf-8",
    "favicon.ico": "image/x-icon",
    "apple-touch-icon.png": "image/png",
}

# The tree this tier was installed in: the authority the pin banner measures is
# resolved against it, never against the process's working directory.
REPO_ROOT = Path(__file__).resolve().parents[2]

# One row per route: the pattern, its own method set, what it serves and its
# type. A pattern is anchored and its placeholders match one path segment each;
# the path is matched as the client sent it, never percent-decoded, so an
# encoded separator cannot reach a handler as a decoded one.
ROUTE_TABLE = (
    ("/", ("HEAD", "GET"), "page", HTML_TYPE),
    ("/runs/{id}", ("HEAD", "GET"), "page:run", HTML_TYPE),
    ("/runs/{id}/steps/{step}", ("HEAD", "GET"), "page:transcript", HTML_TYPE),
    ("/runs/{id}/evidence/{name}", ("HEAD", "GET"), "page:evidence", HTML_TYPE),
    ("/questions", ("HEAD", "GET"), "page:questions", HTML_TYPE),
    ("/profiles", ("HEAD", "GET"), "page:profiles", HTML_TYPE),
    ("/profiles/{id}", ("HEAD", "GET"), "page:profile", HTML_TYPE),
    ("/launch", ("HEAD", "GET"), "page:launch", HTML_TYPE),
    ("/map", ("HEAD", "GET"), "page:map", HTML_TYPE),
    ("/consult", ("HEAD", "GET"), "page:consult", HTML_TYPE),
    ("/consult/{id}", ("HEAD", "GET"), "page:consult_one", HTML_TYPE),
    ("/providers", ("HEAD", "GET"), "page:providers", HTML_TYPE),
    ("/ollama", ("HEAD", "GET"), "page:ollama", HTML_TYPE),
    ("/app.css", ("HEAD", "GET"), "asset:app.css", CSS_TYPE),
    ("/app.js", ("HEAD", "GET"), "asset:app.js", JS_TYPE),
    ("/favicon/{name}", ("HEAD", "GET"), "favicon", ""),
    ("/api/profiles", ("HEAD", "GET"), "json:profiles", JSON_TYPE),
    ("/api/profiles/{id}", ("HEAD", "GET"), "json:profile", JSON_TYPE),
    ("/api/providers", ("HEAD", "GET"), "json:providers", JSON_TYPE),
    ("/api/ollama", ("HEAD", "GET"), "json:ollama", JSON_TYPE),
    ("/api/catalogue/{id}", ("HEAD", "GET"), "json:catalogue", JSON_TYPE),
    ("/api/runs", ("HEAD", "GET"), "json:runs", JSON_TYPE),
    ("/api/runs/{id}", ("HEAD", "GET"), "json:run", JSON_TYPE),
    ("/api/runs/{id}/steps/{step}", ("HEAD", "GET"), "json:history", JSON_TYPE),
    ("/api/runs/{id}/transcript", ("HEAD", "GET"), "json:transcript", JSON_TYPE),
    ("/api/runs/{id}/timeline", ("HEAD", "GET"), "json:timeline", JSON_TYPE),
    ("/api/questions/{id}", ("HEAD", "GET"), "json:questions", JSON_TYPE),
    ("/api/od-report", ("HEAD", "GET"), "json:od_report", JSON_TYPE),
    ("/api/mcp/{slug}", ("HEAD", "GET"), "json:mcp", JSON_TYPE),
    ("/api/hub/status", ("HEAD", "GET"), "json:hub_status", JSON_TYPE),
    ("/api/hub/questions", ("HEAD", "GET"), "json:hub_questions", JSON_TYPE),
    ("/api/hub/jobs", ("HEAD", "GET"), "json:hub_jobs", JSON_TYPE),
    ("/api/runs/{id}/control", ("POST",), "mutate:control", JSON_TYPE),
    ("/api/transcripts/rotate", ("POST",), "mutate:rotate", JSON_TYPE),
    ("/api/flows", ("POST",), "mutate:launch", JSON_TYPE),
    ("/api/providers/{id}/usage", ("POST",), "mutate:usage", JSON_TYPE),
    ("/api/providers/{id}/action", ("POST",), "mutate:provider", JSON_TYPE),
    ("/api/ollama/models/{name}/action", ("POST",), "mutate:model", JSON_TYPE),
    ("/api/catalogue/{id}/action", ("POST",), "mutate:catalogue", JSON_TYPE),
    ("/api/consult", ("POST",), "mutate:consult", JSON_TYPE),
    ("/api/projects", ("POST",), "mutate:project", JSON_TYPE),
    # v2.9.9 (R-OG-93.2): one Alerts-card toggle, persisted by the write service.
    ("/api/alerts", ("POST",), "mutate:alerts", JSON_TYPE),
)
METHOD_ORDER = ("HEAD", "GET", "POST")

# One compiled pattern per row, built once at import: a placeholder is one
# segment class, so `{id}` never spans a `/` and an empty segment never matches.
PLACEHOLDER = re.compile(r"\{([a-z][a-z_]*)\}")


def _compile(pattern):
    """``(regex, names)`` for one route pattern: anchored, one segment per slot."""

    parts, names, index = [], [], 0
    for match in PLACEHOLDER.finditer(pattern):
        parts.append(re.escape(pattern[index:match.start()]))
        parts.append(r"([^/]+)")
        names.append(match.group(1))
        index = match.end()
    parts.append(re.escape(pattern[index:]))
    return re.compile("^" + "".join(parts) + "$"), tuple(names)


COMPILED_ROUTES = tuple((_compile(row[0]), row) for row in ROUTE_TABLE)

# The connect timeout and the header cap, both enforced before any route runs.
CONNECT_TIMEOUT_SECONDS = 10
MAX_HEADER_BYTES = 8192
MAX_HEADER_COUNT = 40

# The most request-body bytes an early refusal reads and discards before it
# answers (`RG-07`). A refusal is decided from the headers, so the body is
# unconsumed; closing a socket with inbound bytes unread makes Windows answer
# with a reset, which can discard the response the client has not read yet.
MAX_DRAIN_BYTES = 65536

# The one budget a request's inbound body may spend, measured from its first byte
# (`RG-18`, `RG-23`). A per-operation socket timeout cannot bound a read:
# every successful `recv` re-arms it, so a peer that declared 60 000 bytes and
# sent ten of them held the single serving thread for the full 10 s connect
# timeout, and a peer dripping one byte per interval held it without limit. The
# drain and the body read share this deadline and it is recomputed **before every
# socket read** - one `read1` per pass - so a peer that keeps sending cannot
# extend it any more than a peer that stops (`RG-23`): the earlier code recomputed
# it once per `_body_read` call while one `rfile.read(count)` spanned many socket
# operations, so a 25-byte drip at 400 ms held a concurrent client for 9.13 s.
BODY_TIMEOUT_SECONDS = 1.0
# The second, fixed allowance a request may spend on the **remainder** of a body
# it could not finish reading, spent only to consume that remainder before the
# answer is written (`RG-24`): closing a socket with declared bytes
# still inbound makes Windows answer with a reset, and a reset discards the answer
# the client has not read yet - measured as 0 delivered bytes where the pre-budget
# code delivered 477. It is measured from the call, never from peer progress, and
# the two allowances together hold the serving thread for the budget plus the close
# allowance (`1.0 + 0.75 s`; measured 1.75-1.79 s), inside the twice-the-budget
# ceiling the inbound-deadline rule owes the next spec write (`RD-161`, `RG-38`).
CLOSE_DRAIN_SECONDS = 0.75
# Never hand the socket a zero timeout: that makes it non-blocking and a legal
# zero-byte read would surface as `BlockingIOError` rather than `timeout`.
MIN_READ_SECONDS = 0.01

# The word a warning line starts with (`R-OG-9.1`, `RG-10`), matched without
# regard to case: the tier writes `warning` in lower case, so a filter for the
# upper-case spelling matched nothing the tier writes and could not redden.
WARNING_WORD = "warning"

BANNER_FIRST = "orchestrator web console - read-only, loopback only"
BANNER_SECOND = "listening on http://{authority}"

BODY_FORBIDDEN = "Forbidden."
BODY_NOT_FOUND = "Not found."
BODY_METHOD = "Method not allowed."
BODY_TOO_LARGE = "Request headers too large."
BODY_UNAVAILABLE = "The console state is unavailable."
BODY_MALFORMED = "The request could not be read."

REFUSAL_BIND = "Error: the console page could not bind its loopback port."

#: `R-OG-53.1`: the sentence when something already answers on the port.
REFUSAL_PORT_IN_USE = (
    "Error: port {port} already answers on 127.0.0.1: another console may be running "
    "there. Stop the other console or choose another port with --port."
)
#: The connect timeout of the probe: loopback only, so a second is generous.
PROBE_TIMEOUT_SECONDS = 1.0


def port_answers(port, host=None):
    """`R-OG-53.1`: True when a TCP connect to ``host:port`` is accepted.

    A plain connect and no byte sent, so it reaches a listener behind the WSL loopback
    forwarding as well as one in this host. A refused connect, a timeout or any other
    failure means nothing answers (the bind that follows says the rest).
    """

    import socket

    try:
        with socket.create_connection(
            (gate.HOST_ADDRESS if host is None else host, int(port)),
            timeout=PROBE_TIMEOUT_SECONDS,
        ):
            return True
    except OSError:
        return False

# The error path is total (`RD-33`): a read that fails after a good open is
# answered whatever class it raised, because a tuple of named classes lets the
# next subclass - `IndexError` on a drifted schema - escape to a status-less
# reply. The tuple is named so a test can narrow it to the previous class list
# and watch the check redden.
READ_FAILURES = (Exception,)

# What the process log prints in place of the request target (`RD-69`): the
# matched route template for a routed request, and this marker for one that
# matched no row. A client-typed byte never reaches a log line.
UNMATCHED_TEMPLATE = "-"
LOGGED_METHODS = frozenset(METHOD_ORDER)

# The two versions this tier names. `UNDECLARED_VERSION` is what a request line
# without a version carries, and both `send_response_only` and `send_header`
# suppress their output for it - so an answer written under it is the bare body
# `RG-37` removed. `DECLARED_VERSION` is the one every answer is written under.
UNDECLARED_VERSION = "HTTP/0.9"
DECLARED_VERSION = "HTTP/1.0"


def match_route(method, path):
    """``(row, params, status)`` for one request: 404, 405 or the row itself.

    Pattern before method: a path outside the table is ``404`` whatever the
    method, and a known row with a foreign method is ``405`` - so a wrong method
    never reads as an unknown path, and a known path never leaks another row's
    method set.
    """

    target = path.split("?", 1)[0]
    for (regex, names), row in COMPILED_ROUTES:
        found = regex.match(target)
        if found:
            return row, dict(zip(names, found.groups())), (200 if method in row[1] else 405)
    return None, {}, 404


def allow_header(row):
    """The row's own method set, in declaration order, never the server's whole set."""

    return ", ".join(name for name in METHOD_ORDER if name in row[1])


def unescape_search(raw):
    """The search text of a `?q=` value: `+` is a space, `%XX` is a UTF-8 byte.

    A local reading (the parameter parser above never decodes), so the console-wide
    search can carry a space and a non-ASCII letter; a bad escape stays as written.
    """

    data = re.sub(r"%([0-9A-Fa-f]{2})", lambda m: chr(int(m.group(1), 16)),
                  str(raw or "").replace("+", " "))
    try:
        return data.encode("latin-1").decode("utf-8")
    except (UnicodeEncodeError, UnicodeDecodeError):
        return data


def parse_query(path):
    """The query as a plain mapping: no percent-decoding, the last value wins.

    A value is the bytes the client sent. That is the same rule the path follows,
    so a query string can never smuggle a decoded separator into a parameter that
    a projection then hands to a path builder.
    """

    if "?" not in path:
        return {}
    query = {}
    for pair in path.split("?", 1)[1].split("&"):
        if not pair:
            continue
        name, _, value = pair.partition("=")
        query[name] = value
    return query


def flag_value(query, name):
    """A query flag is the literal `1` or `true`; anything else is false."""

    return str(query.get(name, "")).lower() in ("1", "true")


#: The rotate row's two declared parameters (`R-OG-5.7`).
ROTATION_PARAMETERS = ("max_bytes", "dry_run")

#: The two admitted query spellings of a boolean, in the clause's own shape.
ROTATION_FLAGS = {"1": True, "true": True, "0": False, "false": False}


def rotation_request(payload, query):
    """The rotate row's parameters, query first and JSON body second (`R-OG-5.7`).

    The clause names them in the query string (`?max_bytes=&dry_run=`), so a
    ``curl -X POST ".../api/transcripts/rotate?max_bytes=1&dry_run=1"`` renders the
    dry run; the JSON body stays admitted so the page's own JavaScript has one
    shape and the two forms agree. A value the served tier cannot read is passed
    through unchanged, so the service's own validation answers `bad_request`
    rather than this tier guessing a truth value.
    """

    fields = {}
    for name in ROTATION_PARAMETERS:
        if name in query:
            value = query[name]
            fields[name] = ROTATION_FLAGS.get(value.lower(), value) if name == "dry_run" else value
        elif name in payload:
            fields[name] = payload[name]
    return fields


def last_value(query):
    """The `last` count, `None` when absent; anything not positive is a misuse."""

    raw = query.get("last")
    if raw is None:
        return None
    try:
        value = int(raw)
    except (TypeError, ValueError):
        raise ValueError("last must be a positive record count.")
    if value < 1:
        raise ValueError("last must be a positive record count.")
    return value


def mcp_params(params, query):
    """The four mirror slugs' parameters, taken from the query and no header."""

    values = {
        "run": query.get("run"),
        "step": query.get("step"),
        "raw": flag_value(query, "raw"),
        "last": last_value(query),
    }
    if "slug" in params:
        values["slug"] = params["slug"]
    return values


def projection(target, store, params, query, context):
    """One JSON projection, chosen by the row's own target and never by the path."""

    if target == "runs":
        return views_json.runs(store, views_json.provider_choices(context.root)["provider"] or None)
    if target == "run":
        # The plan file lives in the console's checkout (`R-A-54`), the same tree the
        # page route reads (`render_run_page`): the poll must recompute the explanation
        # from that tree too, never from the state directory, or auto-refresh patches
        # a different string over the one the page served (`R-OG-41.2`, `R-OG-81.4`).
        return run_payload(store, params["id"],
                           workspace=getattr(context, "workspace", None) or context.root)
    if target == "history":
        return views_json.step_history(store, params["id"], params["step"])
    if target == "transcript":
        return views_json.transcript(
            store, params["id"], query.get("step"),
            raw=flag_value(query, "raw"), last=last_value(query),
        )
    if target == "timeline":
        return run_timeline(store, context.root, getattr(context, "workspace", None) or context.root,
                            params["id"])
    if target == "questions":
        return views_json.questions(store, params["id"])
    if target == "od_report":
        return views_json.od_report(store)
    if target == "profiles":
        return views_json.profiles(context.profiles_dir)
    if target == "profile":
        return views_json.profile_text(context.profiles_dir, params["id"])
    if target == "providers":
        return views_json.providers(views_json.host_snapshot(context.root))
    if target == "ollama":
        return views_json.ollama(
            views_json.host_snapshot(context.root),
            probe=bridge.ollama_probe(*context.ollama_endpoint),
        )
    if target == "catalogue":
        return views_json.catalogue(context.root, params["id"])
    if target == "hub_status":
        return views_json.hub_status(store, context.authority_file)
    if target == "hub_questions":
        return views_json.hub_questions(store)
    if target == "hub_jobs":
        return views_json.hub_jobs(store)
    if target == "mcp":
        return views_json.mcp_mirror(store, params["slug"], mcp_params(params, query))
    raise KeyError(target)


def _escape(value):
    return html.escape("" if value is None else str(value), quote=True)


# The one navigation block (`R-OG-4.5`): a labelled list, and exactly one
# `aria-current="page"` on the document that is open.
NAV_ITEMS = (
    ("/", "Runs"),
    ("/launch", "Launch"),
    ("/questions", "Questions"),
    ("/profiles", "Profiles"),
    ("/providers", "Providers"),
    ("/ollama", "Ollama"),
    ("/map", "Map"),
)

# The four routes that carry the Auto-refresh toggle, and no other (`RD-88`, `R-OG-52.5`).
REFRESH_ROUTES = ("/", "/runs/{id}", "/questions", "/providers")

# A detail page marks its own section in the navigation.
# `R-OG-58.6` keeps the navigation as it is: Consult has no nav item. Its current-page
# marking now comes from the footer's Consult link (`R-OG-72.2`), not from this table.
NAV_CURRENT = {"/runs/{id}": "/", "/runs/{id}/steps/{step}": "/",
               "/runs/{id}/evidence/{name}": "/", "/profiles/{id}": "/profiles"}

# The document title of each page, which is also its `<h1>` (`2.4.6`).
PAGE_TITLES = {
    "/": "Runs",
    "/runs/{id}": "Run detail",
    "/runs/{id}/steps/{step}": "Step transcript",
    "/runs/{id}/evidence/{name}": "Run evidence",
    "/launch": "Launch a run",
    "/map": "Map",
    "/consult": "Consult a model",
    "/consult/{id}": "Consultation",
    "/questions": "Open questions",
    "/profiles": "Role profiles",
    "/profiles/{id}": "Role profile",
    "/providers": "AI providers",
    "/ollama": "Ollama",
}

REFRESH_LABEL = "Auto-refresh"

#: The eleven choices of `R-OG-18.1`: the system's own light or dark setting
#: (`R-OG-18.2`) and the ten themes. One `<select>`, on every page, and the
#: script applies the value to the document element (`dataset` only - no inline
#: style, no inline script, `R-OG-18.3`).
THEME_OPTIONS = (
    ("system", "Follow the system"),
    ("light", "Light"),
    ("dark", "Dark"),
    ("light-high-contrast", "Light high contrast"),
    ("dark-high-contrast", "Dark high contrast"),
    ("sand", "Sand"),
    ("slate", "Slate"),
    ("forest", "Forest"),
    ("ocean", "Ocean"),
    ("plum", "Plum"),
    ("ember", "Ember"),
)


def theme_block():
    """The one theme picker every page carries (`R-OG-18.1`)."""

    options = "".join(
        f'<option value="{_escape(value)}">{_escape(label)}</option>'
        for value, label in THEME_OPTIONS
    )
    return (
        '<p class="theme-picker">'
        '<label for="theme">Theme</label> '
        f'<select id="theme">{options}</select>'
        '<noscript><span class="noscript">The theme needs JavaScript; the page '
        "follows the system setting.</span></noscript></p>"
    )


#: The console's state as the persistent navigation shows it (`R-OG-47.3`): the project and
#: phase, the questions that wait and the health of agents, providers and Ollama. The handler
#: sets it for the one page it renders; a page rendered without it says `not recorded`, so the
#: navigation never states a value nobody measured.
SHELL = contextvars.ContextVar("console_shell", default=None)
#: The alert preferences of this request, read once from the sidecar (`R-OG-93.2`,
#: v2.9.9): the attention banner's `data-alerts` attribute is rendered from this read.
ALERTS = contextvars.ContextVar("console_alerts", default=None)
NOT_RECORDED = "not recorded"


def shell_state(root, workspace, profiles_dir, store=None):
    """The values of the navigation, read-only: counted from the store and the host snapshot.

    Every value is optional. A store that cannot be read leaves the count and the phase out
    (the page says `not recorded`); nothing is written and no probe leaves the machine, so the
    Ollama figure is what the console recorded, not a live measurement.
    """

    shell = {"project": Path(workspace).name if workspace else None, "phase": None,
             "questions": None, "agents": None, "providers": None, "ollama": None}
    if store is not None:
        try:
            runs = store.list_runs()
            shell["phase"] = views.phase_label(runs[-1]["phase"]) if runs else views.phase_label(DEFAULT_PHASE)
            shell["questions"] = views_json.hub_status(store)["open_questions"]
        except READ_FAILURES + (views.WorkflowError,):
            pass
    roles = views_json.role_ids(profiles_dir)
    shell["agents"] = len(roles) if roles else None
    snapshot = views_json.host_snapshot(root)
    cards = views_json.providers(snapshot)["providers"]
    shell["providers"] = (sum(1 for card in cards if card["installed"]), len(cards))
    entry = snapshot.get("ollama") if isinstance(snapshot.get("ollama"), dict) else {}
    models = [m for m in entry.get("models") or [] if isinstance(m, dict)]
    shell["ollama"] = len(models) if entry else None
    return shell


def attention_block(alerts=None):
    """The one attention-banner container, hidden, carrying the served alert preferences.

    `R-OG-92.1` (v2.9.9): the served markup holds the hidden container only - its content,
    its Answer link and its Dismiss button are built by the script when the banner shows, so
    the control census and the journey budgets of every page stay what they were. The
    `data-alerts` attribute is the read-only sidecar payload, escaped, so the script gates
    the banner's sound on the Sound toggle of the question event (`R-OG-92.3`, `R-OG-93.3`).
    """

    prefs = alerts if isinstance(alerts, dict) else bridge.default_alerts()
    payload = _escape(json.dumps(prefs, ensure_ascii=True, sort_keys=True))
    return f'<div id="attention" class="attention" hidden data-alerts="{payload}"></div>'


def environment_block(shell):
    shell = shell or {}
    project = shell.get("project") or NOT_RECORDED
    phase = shell.get("phase") or NOT_RECORDED
    return ('<p class="env" aria-label="Environment">project <b>'
            f'{_escape(project)}</b> · phase <b>{_escape(phase)}</b></p>')


def health_block(shell):
    """Agents, providers and Ollama, each a word and a shape beside its figure (`R-OG-47.3`)."""

    shell = shell or {}
    agents = shell.get("agents")
    providers = shell.get("providers")
    ollama_models = shell.get("ollama")
    items = (
        ("Agents", "idle" if agents is None else "passed",
         NOT_RECORDED if agents is None else f"{agents} profiles"),
        ("Providers", "idle" if not providers or not providers[0] else "passed",
         NOT_RECORDED if not providers else f"{providers[0]} of {providers[1]} installed"),
        # Not probed on every page: a ring, and the figure the console recorded.
        # `R-OG-60.3`: the Ollama page measures the state, and the header says what the page says.
        ("Ollama", "idle" if shell.get("ollama_state") != "Enabled" else "passed",
         shell["ollama_state"].lower() if shell.get("ollama_state") else
         (NOT_RECORDED if ollama_models is None else f"{ollama_models} models recorded")),
    )
    rows = "".join(
        f'<li><span class="chip-shape" data-status="{status}"></span>'
        f'{_escape(label)} {_escape(text)}</li>'
        for label, status, text in items
    )
    return f'<ul class="health" aria-label="Health">{rows}</ul>'


def finder_block():
    """A search over what the console holds: the runs, their requests, agents and models.

    No `<form>` (no document carries one): the script sends the search to the Runs page,
    which filters its executions and its map by it.
    """

    return ('<div class="finder" role="search">'
            '<label class="sr" for="find">Search runs, requests, agents and models</label>'
            '<input type="search" id="find" placeholder="Search runs"'
            ' autocomplete="off"></div>')


def nav_block(current, shell=None):
    """The one `<nav>`: one labelled list, one `aria-current`, no client routing.

    A nav entry is rendered only when its document is a row of the route table,
    so the served navigation never links to a page this build does not answer -
    the increment that lands a page adds its entry, and the crawl that resolves
    every served reference keeps passing. A detail page marks its own section:
    `/runs/{id}` keeps `Runs` current, and `/profiles/{id}` keeps `Profiles`. The
    Questions entry carries the count of the questions that wait (`R-OG-47.3`).
    """

    section = NAV_CURRENT.get(current, current)
    available = {row[0] for row in ROUTE_TABLE if row[2].startswith("page")}
    waiting = (shell or {}).get("questions")
    items = []
    for path, label in NAV_ITEMS:
        if path not in available:
            continue
        marker = ' aria-current="page"' if path == section else ""
        badge = ""
        if path == "/questions" and waiting:
            badge = (f' <span class="badge" data-open-questions-badge>{int(waiting)}'
                     '<span class="sr"> waiting</span></span>')
        items.append(f'<li><a href="{_escape(path)}"{marker}>{_escape(label)}{badge}</a></li>')
    return '<nav aria-label="Main">\n<ul>\n' + "\n".join(items) + "\n</ul>\n</nav>"


def refresh_block(current):
    """The polling surface: one toggle, the updated timestamp, the live region.

    All three belong to the routes that poll, and to no other document. A profile
    page carries the pin banner and no live region, so "one live region" stays
    true of every page that has one (`R-OG-4.5`, `R-OG-7.4`).
    """

    if current not in REFRESH_ROUTES:
        return ""
    return (
        f'<button type="button" id="auto-refresh" aria-pressed="true"'
        f' data-poll="{_escape(current)}">{REFRESH_LABEL}</button>'
        '<noscript><p class="noscript">Auto-refresh needs JavaScript; reload this page'
        " to refresh it.</p></noscript>"
        '<p class="updated" id="updated"></p>'
        '<div class="live" id="live" aria-live="polite" aria-atomic="true"></div>'
    )


#: The slots of the template this code fills (`R-OG-53.2`). A template that names another
#: slot was written for newer code than this: the page is refused, never served half filled.
TEMPLATE_SLOTS = (
    "PAGE", "ENV", "HEALTH", "FINDER", "NAV", "THEME", "REFRESH", "ATTENTION", "MAIN", "ASIDE",
)
SLOT_PATTERN = re.compile(r"\{\{([A-Z]+)\}\}")
REFUSAL_MISMATCH = (
    "This page does not match the console that serves it: restart the console."
)


class TemplateMismatch(RuntimeError):
    """The template holds a slot this code does not fill (`R-OG-53.2`)."""


def render_document(template, current, main, aside=""):
    """One of the seven documents: five slots, one template, one `<h1>`.

    `R-OG-53.2`: a slot the template names and this code does not fill is a console that
    must be restarted, so it raises instead of serving ``{{NAME}}``. Only the template's
    own slots are checked, so a literal ``{{`` in a run's text still renders.
    """

    unknown = sorted(set(SLOT_PATTERN.findall(template)) - set(TEMPLATE_SLOTS))
    if unknown:
        raise TemplateMismatch(REFUSAL_MISMATCH)
    return (
        template.replace("{{PAGE}}", _escape(PAGE_TITLES[current]))
        .replace("{{ENV}}", environment_block(SHELL.get()))
        .replace("{{HEALTH}}", health_block(SHELL.get()))
        .replace("{{FINDER}}", finder_block() if current == "/" else "")
        .replace("{{NAV}}", nav_block(current, SHELL.get()))
        .replace("{{THEME}}", theme_block())
        .replace("{{REFRESH}}", refresh_block(current))
        .replace("{{ATTENTION}}", attention_block(ALERTS.get()))
        .replace("{{MAIN}}", main)
        .replace("{{ASIDE}}", consult_link(current) + aside)
    )


#: The files of `assets/` as they were when the server started, by path (`R-OG-53.2`): a
#: running console serves the template and the assets it started with, never a newer file
#: read from disk beside older code. A path that was not pinned is read from disk.
_PINNED = {}


def pin_assets():
    """Read every file of `assets/` once, at start-up (`R-OG-53.2`)."""

    pinned = {}
    for path in ASSETS.iterdir():
        if path.is_file():
            pinned[str(path)] = path.read_bytes()
    _PINNED.clear()
    _PINNED.update(pinned)


def _asset_bytes(path):
    held = _PINNED.get(str(path))
    return held if held is not None else Path(path).read_bytes()


def _template():
    return _asset_bytes(ASSETS / PAGE_TEMPLATE).decode("utf-8")


def refusal_row(clause, heading, note):
    """One `not in this build` row: static, inert, naming its own clause (`R-OG-13.5`)."""

    return (
        f'<article class="refusal" data-clause="{_escape(clause)}">'
        f"<h3>{_escape(heading)}</h3>"
        f'<p>{_escape(views_json.REFUSAL_LITERAL)}: {_escape(clause)}. {_escape(note)}</p>'
        "</article>"
    )


def time_cell(stored):
    """A stored UTC instant as a `data-utc` time, or `not recorded` (`R-OG-27.1`).

    The browser replaces the text with the viewer's own zone (`app.js`, `formatTime`).
    The server does not guess the zone: without the script the stored instant reads
    as stored, with a space for its `T`.
    """

    if not stored:
        return _escape("not recorded")
    text = str(stored)
    return f'<time data-utc="{_escape(text)}">{_escape(text.replace("T", " ", 1))}</time>'


def duration_text(seconds):
    """A step's duration as text, or `not finished` - never a fabricated `0`."""

    return views.duration_words(seconds)


def step_rows(run_id, steps):
    """The six step rows of `R-OG-19.1`: state, attempts, duration, current marker.

    The order is :data:`views_json.AGENT_STEP_ORDER`'s, the current step is marked
    in **text** (`(current)`) rather than by colour alone, and each name links to
    that step's transcript page so a step - and one of its attempts - opens the
    transcript of that action only (`R-OG-19.2`).
    """

    rows = []
    for step in steps:
        key = f"{_escape(run_id)}/{_escape(step['name'])}"
        marker = " (current)" if step.get("current") else ""
        attempt = step["current_attempt"] if step["current_attempt"] is not None else "-"
        rows.append(
            f'<tr data-step-row="{key}">'
            f'<td><a href="/runs/{_escape(run_id)}/steps/{_escape(step["name"])}">'
            f'{_escape(step["name"])}</a> '
            f'<span class="current" data-field="current">{marker}</span></td>'
            f'<td data-state-for="{key}" data-field="status" data-status="{_escape(step["status"])}">'
            f"{_escape(step['status'])}</td>"
            f'<td data-field="attempts">{_escape(step.get("attempt_count", 0))} ({_escape(attempt)})</td>'
            f'<td data-field="duration">{_escape(duration_text(step.get("duration")))}</td>'
            f'<td data-field="started">{time_cell(step["started"])}</td>'
            f'<td data-field="finished">{time_cell(step.get("finished"))}</td>'
            f'<td data-choice-for="{key}" data-field="choice">'
            f"{_escape(step.get('choice_text') or views_json.NOT_RECORDED)}</td>"
            "</tr>"
        )
    return rows


def plan_block(workspace, run_id):
    """The run's plan as a document, or the sentence that says there is none (`19.4`).

    The file is the console's own (`R-A-54`); the text is masked before it reaches
    the renderer, and the renderer emits no link and executes no tag, so a planted
    `<script>` or `</table><script>` arrives as text.
    """

    text = views_json.plan_text(workspace, run_id)
    if not text.strip():
        return "<h2>Plan</h2>\n<p>No plan recorded for this run yet.</p>"
    return f'<h2>Plan</h2>\n<section class="plan">\n{document.render(text)}\n</section>'


def run_payload(store, run_id, workspace=None):
    """`GET /api/runs/{id}`: :func:`views_json.run_detail` plus the run's tasks and questions.

    The page and the poll read this one payload (`R-OG-41.2`), so a value the page
    renders is a value the poll can patch. The tasks are the declared task rows
    (`R-OG-23.7`) and the questions the masked open ones of this run.
    """

    detail = views_json.run_detail(store, run_id)
    detail["tasks"] = [
        {
            "task": views_json.mask(row["task"]),
            "status": views_json.mask(row["status"]),
            "agent": views_json.mask(row["agent"] or ""),
            "worktree": views_json.mask(row["worktree"] or ""),
            "message": views_json.mask(row["message"] or ""),
        }
        for row in reader.declared_tasks(store, run_id)
    ]
    detail["tasks_explanation"] = explain_tasks_serial_parallel(
        workspace, store.run(run_id), run_id)
    detail["questions"] = views_json.questions(store, run_id)["questions"]
    detail["open_questions"] = len(detail["questions"])
    return detail


def explain_tasks_serial_parallel(workspace, run, run_id):
    """The exact string explaining serial versus parallel (`R-OG-81.4`).

    Reads the run's plan file for its `acp-tasks` block and the run's own
    `max_parallel`. Returns one of the four exact strings: no declared tasks,
    tasks sharing a file, a limit of 1, or N tasks at most M at once. ``None``
    when no workspace is available to read the plan from.
    """

    if workspace is None:
        return None
    root = Path(workspace)
    if not views_json._safe_component(str(run_id)):
        return None
    try:
        text = (root / "docs" / "plans" / f"run-{run_id}-plan.md").read_text(encoding="utf-8")
    except OSError:
        return "serial: the plan declares no tasks"
    try:
        tasks = parallel.parse_tasks(text)
    except parallel.PlanError:
        return "serial: the plan declares no tasks"
    if not tasks:
        return "serial: the plan declares no tasks"
    limit = run["max_parallel"] if "max_parallel" in run.keys() and run["max_parallel"] else 20
    count = len(tasks)
    if limit == 1:
        return f"serial: {count} tasks, at most 1 at once"
    try:
        sched = parallel.schedule(tasks)
    except parallel.PlanError:
        return f"{count} tasks, at most {limit} at once"
    by_id = {task.id: task for task in tasks}
    for task_id in sched.order:
        task = by_id[task_id]
        declared = set(task.depends_on)
        for earlier_id in sched.waits.get(task_id, ()):
            if earlier_id in declared:
                continue
            earlier = by_id.get(earlier_id)
            if earlier is None:
                continue
            for owned in task.files:
                for other in earlier.files:
                    if parallel.overlaps(owned, other):
                        return f"serial: tasks {earlier_id} and {task_id} both own {owned}"
    return f"{count} tasks, at most {limit} at once"


TASK_COLUMNS = (
    ("task", "Task"), ("status", "Status"), ("agent", "Agent"),
    ("worktree", "Worktree"), ("message", "Message"),
)


def tasks_block(run, tasks, explanation=None):
    """The run's declared tasks, read-only (`R-OG-23.7`): state, agent, worktree and the limit.

    A run whose plan declares no tasks shows an empty container the poll fills when
    the first task is declared. The row set is keyed by task name, so the poll
    patches cells and inserts rows, and never rebuilds the table. The serial versus
    parallel explanation (`R-OG-81.4`) is served above the table when present.
    """

    if not tasks:
        return '<div data-tasks></div>'
    limit = run["max_parallel"] if "max_parallel" in run.keys() and run["max_parallel"] else 20
    cells = []
    for row in tasks:
        cells.append(
            f'<tr data-task-row="{_escape(row["task"])}">'
            + "".join(
                f'<td data-field="{name}">{_escape(row[name])}</td>'
                for name, _label in TASK_COLUMNS
            )
            + "</tr>"
        )
    explanation_html = (
        f'<p data-field="tasks-explanation">{_escape(explanation)}</p>\n'
        if explanation else ""
    )
    return (
        '<div data-tasks>'
        "<h2>Tasks</h2>\n"
        + explanation_html
        + f'<p>At most <span data-field="max_parallel">{int(limit)}</span> developers at once. '
        "The list is read-only.</p>\n"
        "<table>\n<thead>\n<tr>"
        + "".join(f'<th scope="col">{label}</th>' for _name, label in TASK_COLUMNS)
        + "</tr>\n</thead>\n<tbody>\n" + "\n".join(cells) + "\n</tbody>\n</table></div>"
    )


def run_usage_panel(store, run_id, root, probe=None):
    """The usage of the agents this run's steps use, from the one usage function (`R-OG-96.1`)."""

    if not root:
        return ""
    run = store.run(run_id)
    names = []
    for step in store.steps(run_id):
        name = step["agent"] or run["kind"]
        if step["name"] != "approval" and name not in names:
            names.append(name)
    snapshot = views_json.host_snapshot(root)
    card = views_json.ollama(snapshot, views_json.measurements(root), probe) if probe else None
    return agent_usage_panel(
        [(name, True, "") for name in names], views_json.usage_readings(root), ollama=card,
        installed={name: views_json.client_installed(name, snapshot) for name in names})


def render_run_page(store, run_id, authority, verdict, workspace=None, root=None, probe=None):
    """One run: its state, its six steps, its plan and its questions (`19.4`, `6.1`)."""

    resolved_workspace = workspace if workspace is not None else REPO_ROOT
    detail = run_payload(store, run_id, workspace=resolved_workspace)
    run = detail["run"]
    rows = step_rows(run_id, detail["steps"])
    # `R-OG-68`: the same three-case record `/map` already tells apart (recorded, reconstructed
    # from a transcript, or no source at all), read once more for this run's own page.
    overlay = run_overlay(store, root, run_id, flowmap.profile_ids(resolved_workspace)) if root else None
    if overlay is not None and FLOW["flow"] is not None:
        overlay["omissions"] = explain_omissions(
            store, root, resolved_workspace, run_id, FLOW["flow"], overlay["records"])
    # Brief "daily tasks": reading why a step failed is one link, first in `main`
    # (R2 "selected node": the failed node is the one to open). The slot is always
    # served, empty and hidden when no step failed, so the poll fills it (`R-OG-41.2`).
    failed = next((step for step in detail["steps"] if step["status"] == "failed"), None)
    body = (
        failed_step_slot(run_id, failed)
        + '<section class="card card-run" aria-labelledby="run-title">'
        f'<h2 id="run-title">Run {_escape(run["id"])}</h2>'
        f"<p>State <span class=\"chip\" data-state-for=\"{_escape(run_id)}\" "
        f"data-status=\"{_escape(detail['state'])}\">"
        f"{_escape(detail['state'])}</span>, phase "
        f'<span data-field="phase">{_escape(run["phase"])}</span>.</p>'
        + f'<p>Project <span data-field="project">{_escape(detail["project"])}</span>.</p>'
        + branch_line(run)
        + resume_line(detail)
        + delivery_line(detail)
        + "</section>"
        # `R-OG-60.2`: the request comes before the steps.
        + request_card(run)
        + flow_card(run_id, detail.get("current_step"))
        + '<section class="card card-steps" aria-labelledby="steps-title">'
        '<h2 id="steps-title">Steps</h2>\n<table>\n<thead>\n<tr>'
        '<th scope="col">Step</th><th scope="col">Status</th>'
        '<th scope="col">Attempts</th><th scope="col">Duration</th>'
        '<th scope="col">Started</th><th scope="col">Ended</th>'
        '<th scope="col">Agent and model</th>'
        "</tr>\n</thead>\n<tbody data-steps>\n"
        + ("\n".join(rows) or '<tr data-empty><td colspan="7">No steps recorded.</td></tr>')
        + "\n</tbody>\n</table></section>"
        + inspection_block(run, detail)
        + tasks_block(store.run(run_id), detail["tasks"], detail.get("tasks_explanation"))
        + role_pairs_block(detail)
        + run_usage_panel(store, run_id, root, probe)
        + analysis_jump_link()
        + analysis_block(overlay, FLOW["flow"])
        + '<section class="card card-plan">'
        + plan_block(resolved_workspace, run_id)
        + "</section>"
        + questions_line(run_id, detail["open_questions"])
        + '<section class="card card-control">'
        + render_control_block(run_id, detail["steps"], detail["state"])
        + "</section>"
    )
    return render_document(_template(), "/runs/{id}", body, footer(aside_verdict(authority, verdict)))


def delivery_line(detail):
    """`R-OG-85.2`: a run whose delivery failed says why, what waits, and how to retry."""

    failure = detail.get("delivery")
    if not failure:
        return ""
    if failure.get("merged_as"):
        return (
            '<p class="delivery-by-hand" data-delivered-by-hand>'
            f'Delivered by hand: <span data-field="delivery-merge-text">merged as {_escape(failure["merged_as"])} '
            f'outside the console</span> (on {_escape(failure["branch"])}); '
            f'the waiting commit <code data-field="delivery-commit">{_escape(failure["commit"])}</code> '
            "is already on that branch, so there is nothing to retry.</p>")
    return (
        '<p class="delivery-failure" data-delivery-failed>'
        f'Delivery failed: <span data-field="delivery-reason">{_escape(failure["reason"])}</span> '
        f'Commit waiting: <code data-field="delivery-commit">{_escape(failure["commit"] or "not recorded")}</code>. '
        f'Retry with <code data-field="delivery-command">{_escape(failure["command"])}</code>.</p>')


def flow_card(run_id, current):
    """The phases of the declared flow with this run's current one marked (`R-OG-63.3`)."""

    flow = FLOW["flow"]
    if flow is None:
        strip = ""
    else:
        strip = '<ol class="phase-strip">' + "".join(
            f'<li data-phase="{_escape(phase)}"'
            + (' aria-current="step" class="current"' if phase == current else "")
            + f'>{_escape(phase)}{" (this run is here)" if phase == current else ""}</li>'
            for phase in flow["phases"]) + "</ol>"
    sentence = (f"The current phase of this run is {_escape(current)}." if current
                else "No step of this run is current.")
    return (
        '<section class="card card-flow" aria-labelledby="flow-title"><h2 id="flow-title">Flow</h2>'
        f'<p data-field="flow-current">{sentence}</p>{strip}'
        f'<p><a id="run-map-link" href="/map?run={_escape(run_id)}">Open the map for this run</a></p>'
        "</section>")


REQUEST_SHOWN_CHARS = 4000


def request_card(run):
    """The run's request, masked and escaped, before its steps (`R-OG-60.2`)."""

    text = views_json.mask(run.get("request") or "") or ""
    more = ""
    if len(text) > REQUEST_SHOWN_CHARS:
        text, more = text[:REQUEST_SHOWN_CHARS], '<p class="note">The request continues; this is its start.</p>'
    return (
        '<section class="card card-request" aria-labelledby="request-title">'
        '<h2 id="request-title">Request</h2>'
        f'<pre class="request" data-field="request">{_escape(text)}</pre>{more}</section>'
    )


def questions_line(run_id, count):
    """One line for a run that waits on questions, and no question (`R-OG-54.1`).

    The slot is always served, empty and hidden at zero, so the poll fills it.
    """

    words = f"{count} open question" + ("" if count == 1 else "s") if count else ""
    link = (f'<a data-journey="open-questions" href="/questions#run-{_escape(run_id)}">'
            f"{_escape(words)}</a>" if count else "")
    return (f'<p class="attention" data-questions-line{"" if count else " hidden"}>'
            f"{link}</p>")


def failed_step_slot(run_id, step):
    """The one link to the first failed step, or the empty slot the poll fills."""

    if step is None:
        return '<p class="attention" data-failed-step hidden></p>'
    return (
        '<p class="attention" data-failed-step>'
        f'<a data-journey="open-failed" href="/runs/{_escape(run_id)}/steps/'
        f'{_escape(step["name"])}">Step {_escape(step["name"])} failed: read why</a></p>'
    )


NO_TOKEN_COUNTS = ("Not recorded: this console stores no token count for a run or a step, so "
                   "none is shown.")


def inspection_block(run, detail):
    """What the operator can inspect on a run besides its steps (`R-OG-48.3`).

    Each value is read from the store or the transcript record and names its source; a value
    that is not recorded says so instead of showing a number. The block is the page as loaded;
    the steps and the failed-step link above it are the live part.
    """

    steps = detail["steps"]
    current = next((s for s in steps if s.get("current")), None)
    sessions = "".join(
        f'<li>{_escape(s["name"])}: session {_escape(s.get("turn_id") or "not recorded")}, '
        f'thread {_escape(s.get("thread_id") or "not recorded")}</li>'
        for s in steps if s.get("turn_id") or s.get("thread_id")
    ) or "<li>not recorded</li>"
    failed = [s for s in steps if s["status"] in ("failed", "uncertain")]
    errors = "".join(
        f'<li><a href="/runs/{_escape(run["id"])}/steps/{_escape(s["name"])}">{_escape(s["name"])}</a>: '
        f'{_escape(views_json._excerpt(views_json.mask(s.get("result") or ""), 200) or "not recorded")}</li>'
        for s in failed
    ) or "<li>none recorded</li>"
    return (
        '<section class="card card-inspect" aria-labelledby="inspect-title" data-static>'
        '<h2 id="inspect-title">Inspection</h2>'
        "<dl>"
        f'<dt>Run id</dt><dd class="mono">{_escape(run["id"])}</dd>'
        f'<dt>Kind</dt><dd>{_escape(run["kind"])}</dd>'
        f'<dt>Created</dt><dd>{time_cell(run.get("created"))}</dd>'
        f'<dt>Current step</dt><dd>{_escape(current["name"] if current else "none: the run is complete")}</dd>'
        f'<dt>Sessions</dt><dd><ul>{sessions}</ul></dd>'
        f'<dt>Errors</dt><dd><ul>{errors}</ul></dd>'
        "<dt>Messages</dt><dd>Open a step above to read its transcript.</dd>"
        f'<dt>Token counts</dt><dd class="not-recorded">{_escape(NO_TOKEN_COUNTS)}</dd>'
        "</dl></section>"
    )


def resume_line(detail):
    """`R-OG-50.4`: the waiting state and the time the run resumes, or the empty slot the poll fills."""

    when = detail.get("resume_at")
    if not when:
        return '<p class="attention" data-resume-line hidden></p>'
    return ('<p class="attention" data-resume-line>Waiting for the usage limit to reset; '
            f'the run resumes by itself at <time data-utc="{_escape(when)}">'
            f'{_escape(when.replace("T", " ", 1))}</time>. A stop request ends the wait.</p>')


def branch_line(run):
    """The branch the run began on, in one sentence (`R-OG-21.3`).

    A run written before a request began on a branch reads `not recorded`, which is
    the honest answer: the column is absent from its row, and a page that invented
    one would claim a checkout nobody checked.
    """

    recorded = run["branch"] if "branch" in run.keys() else None
    if not recorded:
        return ('<p class="branch">Branch: <span data-branch-for="'
                f'{_escape(run["id"])}">not recorded</span>.</p>')
    source = run["branch_source"] if "branch_source" in run.keys() else None
    detail = f" ({_escape(source)})" if source else ""
    return ('<p class="branch">Branch: <span data-branch-for="'
            f'{_escape(run["id"])}">{_escape(recorded)}</span>{detail}.</p>')


def role_pairs_block(detail):
    """The pair each role used, in its own table under the step table (`R-OG-20.7`).

    A separate table rather than a seventh column of the six: a role is not a step,
    and a step's row must not be widened by a choice that belongs to the roles
    consulted inside it. A role the run names no pair for is not a row; the page
    says in one sentence that a role without a pair uses the step's.
    """

    pairs = detail.get("role_pairs") or []
    if not pairs:
        return ""
    own_agent, own_model = "the step's agent", "the step's model"
    rows = []
    for pair in pairs:
        rows.append(
            f'<tr data-role="{_escape(pair["role"])}">'
            f'<td>{_escape(pair["role"])}</td>'
            f'<td>{_escape(pair["agent"] or own_agent)}</td>'
            f'<td>{_escape(pair["model"] or own_model)}</td></tr>'
        )
    return (
        "<h2>Models per role</h2>"
        "<p>A role without a pair here uses the pair of the step it is consulted "
        "in.</p>"
        "\n<table class=\"role-pairs\">\n<thead>\n<tr>"
        '<th scope="col">Role</th><th scope="col">Agent</th>'
        '<th scope="col">Model</th>'
        "</tr>\n</thead>\n<tbody>\n"
        + "\n".join(rows)
        + "\n</tbody>\n</table>"
    )


ANALYSIS_COLUMNS = (
    ("phase", "Phase"), ("delegator", "Delegator"), ("target", "Role"),
    ("started", "Started"), ("outcome", "Outcome"), ("source", "Source"),
)


def analysis_jump_link():
    """The in-page link to the analysis section, served right before it (`R-OG-68.1`)."""

    return '<p><a href="#run-analysis">Jump to the analysis of this run: who was invoked</a></p>'


def analysis_block(overlay, flow=None):
    """Who really delegated to whom in this run, stacked below the role pairs (`R-OG-68`).

    Reuses :func:`run_overlay`'s own record set and sentence - the same three cases the map
    already tells apart (recorded, reconstructed from a transcript, or no source at all) - rather
    than re-deriving them a second time (`R-OG-68.3`, `R-OG-68.4`, `R-OG-68.5`). ``flow`` is the
    declared flow (`FLOW["flow"]`); each record is classified against it the same way
    :func:`overlay_flow` classifies a map row (declared or not) and the matching
    :func:`explain_difference` sentence (`R-OG-70`) is read into its own "Why" column - the same
    sentence the map already shows for that link, never a second derivation of it (`R-OG-70.4`).
    With no flow to classify against, the sentence is :data:`NO_RECORDED_REASON`.
    """

    sentence = overlay["sentence"] if overlay is not None else NO_RUN_SENTENCE
    records = overlay["records"] if overlay is not None else []
    declared = {(r["phase"], r["from"], r["to"]) for r in flow["rows"]} if flow is not None else None
    omissions = overlay.get("omissions") if overlay is not None else None
    omitted = {o["key"]: o["why"] for o in omissions["links"].values()} if omissions else {}

    def why(record):
        if declared is None:
            return NO_RECORDED_REASON
        key = (record["phase"], record["delegator"], record["target"])
        if key in omitted:  # every record of this declared link failed (`R-OG-77.2`)
            return omitted[key]
        classification = "used" if key in declared else "undeclared"
        return explain_difference(classification, record.get("outcome"), record.get("source"))

    rows = "".join(
        "<tr>" + "".join(
            f"<td>{_escape(record.get('display', record[name]) if name == 'target' else record[name])}</td>"
            for name, _label in ANALYSIS_COLUMNS
        )
        + f'<td data-field="analysis-why">{_escape(why(record))}</td>'
        + "</tr>"
        for record in records
    )
    table = (
        "\n<table class=\"analysis\">\n<thead>\n<tr>"
        + "".join(f'<th scope="col">{label}</th>' for _name, label in ANALYSIS_COLUMNS)
        + '<th scope="col">Why</th>'
        + "</tr>\n</thead>\n<tbody>\n" + rows + "\n</tbody>\n</table>"
        if records else ""
    )
    # `R-OG-82.5`: when a helper appears, say what one is.
    helper_note = ""
    if any(_is_helper_record(record) for record in records):
        helper_note = (
            '<p data-field="helper-note">A helper is a generic subagent doing exploration or '
            "work for the team lead, not one of the twelve roles.</p>"
        )
    return (
        '<section class="card card-analysis" id="run-analysis" aria-labelledby="analysis-title">'
        '<h2 id="analysis-title">Analysis: who was invoked</h2>'
        f'<p data-field="analysis-sentence">{_escape(sentence)}</p>'
        + helper_note
        + table + (omissions_table(omissions) if omissions else "") + "</section>"
    )


def render_evidence_page(store, run_id, name, workspace, authority, verdict):
    """The plan or the decisions file of one run, one anchored line each (`R-OG-77.5`).

    ``None`` when the name is not one of the two, or the file is refused.
    """

    run = store.run(run_id)
    project = Path((run["project"] if "project" in run.keys() else None) or workspace)
    status, lines, truncated = views_json.evidence_lines(project, run_id, name)
    if status == "refused":
        return None
    path = views_json.EVIDENCE_FILES[name].format(run_id)
    if status == "missing":
        content = f"<p>{_escape(path)}: {EVIDENCE_GONE}.</p>"
    else:
        content = ('<ol class="evidence">'
                   + "".join(f'<li id="L{n}">{_escape(line)}</li>' for n, line in enumerate(lines, 1))
                   + "</ol>"
                   + ("<p>The file is longer than what is shown here.</p>" if truncated else ""))
    body = (f"<h2>{_escape(path)}</h2>{content}"
            f'<p><a href="/runs/{_escape(run_id)}">Back to the run</a>.</p>')
    return render_document(
        _template(), "/runs/{id}/evidence/{name}", body, footer(aside_verdict(authority, verdict))
    )


#: `R-OG-87.1`: messages per page, and the size above which "show all" asks first.
TRANSCRIPT_PAGE_SIZE = 50
TRANSCRIPT_CONFIRM_ABOVE = 500


def transcript_window(total, page, show_all=False, confirmed=False):
    """The slice of ``total`` messages one request gets (`R-OG-87.1`).

    Returns ``(start, end, page, pages, refused)``: zero-based ``[start, end)``, the page clamped
    into ``1..pages``, the page count (at least one), and whether a "show all" was refused because
    the attempt is large and the request did not carry its confirmation.
    """

    pages = max(1, -(-total // TRANSCRIPT_PAGE_SIZE))
    refused = bool(show_all and total > TRANSCRIPT_CONFIRM_ABOVE and not confirmed)
    if show_all and not refused:
        return 0, total, 1, pages, False
    page = min(max(1, page), pages)
    start = (page - 1) * TRANSCRIPT_PAGE_SIZE
    return start, min(total, start + TRANSCRIPT_PAGE_SIZE), page, pages, refused


def transcript_href(run_id, step, attempt_id, page=None, show_all=False, confirmed=False):
    """One link of the step page: its attempt, its page, its "show all" (`R-OG-87.2`)."""

    query = []
    if attempt_id is not None:
        query.append(f"attempt={attempt_id}")
    if show_all:
        query.append("all=1" + ("&confirm=1" if confirmed else ""))
    elif page and page > 1:
        query.append(f"page={page}")
    return f"/runs/{_escape(run_id)}/steps/{_escape(step)}" + ("?" + "&amp;".join(query) if query else "")


def transcript_attempts(run_id, step, history, shown):
    """The attempts of a step other than the one shown, newest first (`R-OG-87.1`)."""

    others = [row for row in reversed(list(history)) if row["id"] != shown]
    if not others:
        return ""
    numbers = {row["id"]: number for number, row in enumerate(history, 1)}
    rows = []
    for row in others:
        started, finished = row["started"], row["finished"]
        seconds = views_json.elapsed_seconds(started, finished) if started and finished else None
        rows.append(
            "<tr>"
            f'<td data-label="Attempt"><a href="{transcript_href(run_id, step, row["id"])}">'
            f'Attempt {numbers[row["id"]]}</a> (id {_escape(row["id"])})</td>'
            f'<td data-label="Status" data-status="{_escape(row["status"])}">{_escape(row["status"])}</td>'
            f'<td data-label="Started">{time_cell(started)}</td>'
            f'<td data-label="Duration">{_escape(duration_text(seconds))}</td></tr>')
    return (
        '<section class="attempt-list" aria-labelledby="attempts-title">'
        '<h3 id="attempts-title">Other attempts</h3>'
        '<table class="attempts"><thead><tr><th scope="col">Attempt</th><th scope="col">Status</th>'
        '<th scope="col">Started</th><th scope="col">Duration</th></tr></thead><tbody>'
        + "".join(rows) + "</tbody></table></section>")


def transcript_pager(run_id, step, attempt_id, total, page, pages, shown_all, refused):
    """Previous, Next, the page number, `n messages` and "show all" (`R-OG-87.1`)."""

    noun = "message" if total == 1 else "messages"
    parts = [f'<nav class="transcript-pager" aria-label="Transcript pages" data-pages="{pages}" '
             f'data-page="{page}" data-total="{total}">']
    if pages > 1 and not shown_all:
        previous = (f'<a rel="prev" href="{transcript_href(run_id, step, attempt_id, page - 1)}">Previous</a>'
                    if page > 1 else '<span class="disabled" aria-disabled="true">Previous</span>')
        following = (f'<a rel="next" href="{transcript_href(run_id, step, attempt_id, page + 1)}">Next</a>'
                     if page < pages else '<span class="disabled" aria-disabled="true">Next</span>')
        parts += [previous, f'<span class="page-number">Page {page} of {pages}</span>', following]
    elif shown_all:
        parts.append(f'<a href="{transcript_href(run_id, step, attempt_id, 1)}">Back to pages of '
                     f'{TRANSCRIPT_PAGE_SIZE}</a>')
    parts.append(f'<span class="message-count">{total} {noun}</span>')
    if pages > 1 and not shown_all:
        large = total > TRANSCRIPT_CONFIRM_ABOVE
        parts.append(
            f'<a class="show-all" href="{transcript_href(run_id, step, attempt_id, show_all=True, confirmed=large)}"'
            + (f' data-confirm-all="{total}"' if large else "") + ">Show all</a>")
    if refused:
        parts.append(f'<span class="notice" role="status">This attempt holds {total} messages: '
                     "confirm before they are all sent.</span>")
    parts.append("</nav>")
    return "".join(parts)


def render_transcript_page(store, run_id, step, authority, verdict, attempt=None, page=1,
                           show_all=False, confirmed=False):
    """One step's transcript, readable, with the raw view one click away (`19.2`).

    The records come from the read-only opener's resolved path and are masked with
    the console's own `redact()` before the renderer sees them (`R-OG-5.4`,
    `R-OG-19.3`); the page appends nothing itself - the script polls the same
    projection and appends what arrived, so a running step is followed live. A
    step the run does not carry is a `404`; a step that has no attempt or no
    transcript yet is a `200` saying so, because the step exists and the operator
    asked for it. ``attempt`` shows that attempt instead of the current one
    (`R-OG-77.5`), and an attempt the step does not have is a `404`; an earlier
    attempt is not followed live.
    """

    current = {row["name"]: row["current_attempt"] for row in store.steps(run_id)}
    if step not in current:
        raise views.WorkflowError(f"Run {run_id} has no step {step}.")
    if attempt is not None and attempt not in {row["id"] for row in store.history(run_id, step)}:
        raise views.WorkflowError(f"Unknown attempt {attempt} for step {step}.")
    earlier = attempt is not None and attempt != current[step]
    entries = []
    attempt_id = attempt
    try:
        attempt_id = views.resolve_transcript_attempt(store, run_id, step, attempt)
        path = store.transcript_path(run_id, step, attempt_id)
        details = transcripts.read_transcript_details(path)
    except views.WorkflowError:
        details = {"present": False}
    if details["present"]:
        entries = [
            {"record": transcripts.redact(entry["record"])} if "record" in entry
            else {"raw": transcripts.redact_text(entry["raw"])}
            for entry in details["entries"]
        ]
    messages, note = document.transcript_messages(entries)
    total = len(messages)
    start, end, page, pages, refused = transcript_window(total, page, show_all, confirmed)
    # `R-OG-87.2`: a message keeps one anchor (`#m<number>`) whatever page it is on; the cut is the
    # server's, so the rest of a large transcript never reaches the browser.
    markup = "\n".join(
        f'<div class="rt-message" id="m{number}" data-message="{number}">{messages[number - 1]}</div>'
        for number in range(start + 1, end + 1))
    if note and end == total:
        markup += ("\n" if markup else "") + note
    if markup:
        absent = ""
    elif attempt_id is None:
        absent = "<p>This step has no attempt yet, so there is no transcript.</p>"
    elif not details["present"]:
        absent = "<p>No transcript was captured for this attempt yet.</p>"
    else:
        absent = "<p>No record in this transcript yet.</p>"
    try:
        history = list(store.history(run_id, step))
    except views.WorkflowError:
        history = []
    pager = (transcript_pager(run_id, step, attempt_id, total, page, pages, show_all and not refused, refused)
             if total else "")
    attempts_list = transcript_attempts(run_id, step, history, attempt_id)
    raw_link = (
        f'<p><a href="/api/runs/{_escape(run_id)}/transcript?step={_escape(step)}&raw=1">'
        "Raw view</a>: the console's own stored lines.</p>"
        if details["present"] else
        "<p>The raw view appears once this attempt has a transcript.</p>"
    )
    if earlier:
        raw_link = "<p>This is an earlier attempt. The raw view shows the current one only.</p>"
    produced = interface = views_json.NOT_RECORDED
    if attempt_id is not None:
        try:
            attempt = store.attempt(attempt_id)
        except views.WorkflowError:
            attempt = None
        if attempt is not None:
            # `R-OG-32.2`: the second line says how the attempt was driven and which
            # model served it; both read as `not recorded` on an attempt that has none.
            produced = views_json.choice_text(attempt.get("agent"), attempt.get("model"))
            interface = views_json.interface_text(attempt.get("interface"), attempt.get("model_resolved"))
    body = (
        f"<h2>Transcript of {_escape(run_id)}, {_escape(step)}"
        + (f", attempt {_escape(attempt_id)}" if attempt_id is not None else "")
        + "</h2>"
        f'<p data-produced-by="{_escape(attempt_id if attempt_id is not None else "")}">'
        f"Produced by: {_escape(produced)}<br>{_escape(interface)}</p>"
        f"{attempts_list}{pager}"
        '<div class="transcript" id="transcript" data-transcript-for="'
        f'{"" if (earlier or end < total) else _escape(run_id) + "/" + _escape(step)}" '
        f'data-transcript-count="{_escape(len(entries))}" data-attempt="{_escape(attempt_id or "")}" '
        f'data-page-size="{TRANSCRIPT_PAGE_SIZE}">'
        f"{markup}{absent}</div>"
        f"{pager if pages > 1 else ''}"
        f"{raw_link}"
        f'<p><a href="/runs/{_escape(run_id)}">Back to the run</a>.</p>'
        + dialog_block()
    )
    return render_document(
        _template(), "/runs/{id}/steps/{step}", body, footer(aside_verdict(authority, verdict))
    )


def dialog_block(update=False):
    """The one confirmation dialog every acting page binds to (`R-OG-8.1`).

    One factory, one literal: a page that emits a control emits the dialog that
    control opens, and `app.js` names `#confirm` once for every page. `Cancel` is
    first so the safe choice is the one the dialog focuses, and closing returns
    focus to the trigger the script remembered. No `<form>`: the CSP pins
    `form-action 'none'`, so the POST is the script's.
    """

    detail = alternative = ""
    if update:
        # `R-OG-79.2`: the client, its path and the exact command; `Test only` sits between
        # `Cancel` and `Update and test`.
        detail = '<dl id="confirm-detail" class="confirm-detail" hidden></dl>'
        alternative = '<button type="button" id="confirm-alt" hidden>Test only</button>'
    return (
        '<dialog id="confirm" aria-labelledby="confirm-title">'
        '<h2 id="confirm-title">Confirm this action</h2>'
        '<p id="confirm-copy">Confirm this action?</p>'
        + detail +
        '<div class="confirm-actions">'
        '<button type="button" id="confirm-cancel">Cancel</button>'
        + alternative +
        '<button type="button" id="confirm-accept">Confirm</button>'
        "</div></dialog>"
    )


def render_control_block(run_id, steps, state=None):
    """The three run-control actions, each behind one confirmation (`R-OG-8.1`).

    A button carries the verb and the run and opens the confirmation dialog; it
    never acts on its own. The dialog's default is `Cancel`, its copy names the
    action, and closing it returns focus to the button that opened it - the whole
    of `R-OG-8.1`'s confirmation limb on the served side.
    """

    retryable = next(
        (step["name"] for step in steps if step["status"] in ("failed", "uncertain")), ""
    )
    route = f"/api/runs/{run_id}/control"
    buttons = []
    for verb, label in (("stop", "Stop"), ("resume", "Resume")):
        buttons.append(
            f'<button type="button" class="action" data-action="{verb}"'
            f' data-run="{_escape(run_id)}" data-route="{_escape(route)}">{label}</button>'
        )
    if state is None or state not in NOT_MARKABLE:
        buttons.append(
            '<button type="button" class="action" data-action="fail"'
            f' data-run="{_escape(run_id)}" data-route="{_escape(route)}">Mark failed</button>'
        )
    if retryable:
        buttons.append(
            '<button type="button" class="action" data-action="retry"'
            f' data-run="{_escape(run_id)}" data-step="{_escape(retryable)}"'
            f' data-route="{_escape(route)}">Retry</button>'
        )
    return (
        "<h2>Run control</h2>"
        "<p>Nothing changes until you confirm. Every action goes through the host-side "
        "write service.</p>"
        + "\n".join(buttons)
        + choice_panel(run_id, steps, route)
        + dialog_block()
    )


def choice_panel(run_id, steps, route):
    """`R-OG-91.1`: change the agent and model of a failed or pending step, behind a confirmation.

    Only steps `Store.CHOICE_CHANGE_STATUSES` allows are offered, so a running or passed
    step never appears; the server refuses them anyway. The confirmation names the old
    and the new pair (`app.js`).
    """

    options = [step for step in steps if step["status"] in ("failed", "pending", "uncertain")
               and step["name"] != "approval"]
    if not options:
        return ""
    uncertain = any(step["status"] == "uncertain" for step in options)
    warning = (
        '<p class="attention" data-uncertain-note>An uncertain step may have partly run. Changing its agent and '
        "model asks you to accept the partial effects first; the change is audited.</p>"
        if uncertain else "")
    rows = "".join(
        f'<option value="{_escape(step["name"])}" data-status="{_escape(step["status"])}" '
        f'data-pair="{_escape(pair_words(step.get("agent") or "none", step.get("model") or ""))}">'
        f'{_escape(step["name"])} ({_escape(step["status"])})</option>'
        for step in options)
    agents = "".join(f'<option value="{_escape(kind)}">{_escape(kind)}</option>' for kind in AGENT_KINDS)
    return (
        '<fieldset class="choice-panel" data-choice-panel>'
        "<legend>Change the agent and model of a step</legend>"
        "<p>Only a failed, pending or uncertain step can change, never one that is running. The change is audited.</p>"
        + warning +
        '<label for="choose-step">Step</label> '
        f'<select id="choose-step">{rows}</select> '
        '<label for="choose-agent">Agent</label> '
        f'<select id="choose-agent">{agents}</select> '
        '<label for="choose-model">Model</label> '
        '<input id="choose-model" type="text" maxlength="128" autocomplete="off" '
        'placeholder="model name (empty keeps the current one)"> '
        f'<button type="button" class="action" data-action="choose" data-run="{_escape(run_id)}" '
        f'data-route="{_escape(route)}">Change agent and model</button>'
        "</fieldset>"
    )


def _listed_projects(root):
    """The allow-list of target projects the launch window offers (`R-OG-24.3`); none without a root."""

    if not root:
        return []
    try:
        return projects.load(root)
    except WorkflowError:
        return []


NUMBER_WORDS = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six"}


def pair_words(agent, model):
    """``agent · model`` as the run records it; an empty model is the agent's own choice."""

    return f"{agent} \u00b7 " + (model if model else f"model chosen by {agent}")


def steps_summary(choices):
    """What each step will run, grouped when equal (`R-OG-62.3`): ``all five steps: claude · x``.

    ``choices`` is ``[(step, agent, model)]`` in step order. The script writes the same words
    (`updateLaunchSummary`), so the served page and the live page agree.
    """

    groups = {}
    for step, agent, model in choices:
        groups.setdefault((agent, model), []).append(step)
    if len(groups) == 1:
        (agent, model), steps = next(iter(groups.items()))
        count = NUMBER_WORDS.get(len(steps), str(len(steps)))
        return f"all {count} steps: {pair_words(agent, model)}"
    return "; ".join(f"{', '.join(steps)}: {pair_words(agent, model)}"
                     for (agent, model), steps in groups.items())


def allowance_warning(full, used):
    """The sentence naming a chosen agent with no allowance left, or ``""`` (`R-OG-60.1`)."""

    hit = [name for name in full if name in used]
    return views_json.ALLOWANCE_WARNING_TEMPLATE.format(agents=", ".join(hit)) if hit else ""


def launch_summary(steps_text, defaults, full=(), used=()):
    """What will run, after `Advanced` and before the control that runs it (`R-OG-48.4`, `R-OG-60.1`).

    Every value is the form's own default or its current value; the script keeps them current
    as a field changes, and nothing here is a value the form cannot send. ``defaults`` holds
    the developers-at-once default.
    """

    rows = (
        ("Request", "the spec file spec/orchestrator_gui.md", "summary-source"),
        ("Phase", "dev", "summary-phase"),
        ("Project", "the console's own checkout", "summary-project"),
        ("Developers at once", str(defaults["max_parallel"]), "summary-parallel"),
        ("Branch", "task/<id>, derived by the console from the request", "summary-branch"),
        ("Delivery", "merge and release at the end", "summary-deliver"),
        ("Agent and model", steps_text, "summary-choices"),
    )
    items = "".join(
        f'<dt>{_escape(label)}</dt><dd data-summary="{key}">{_escape(value)}</dd>'
        for label, value, key in rows)
    warning = allowance_warning(full, used)
    return ('<div class="summary" data-launch-summary role="group" aria-label="What will run"'
            f' data-allowance-full="{_escape(",".join(full))}"'
            f' data-allowance-text="{_escape(views_json.ALLOWANCE_WARNING_TEMPLATE)}">'
            f'<h3>What will run</h3><dl>{items}</dl>'
            f'<p class="reason" data-allowance-warning role="status"{"" if warning else " hidden"}>'
            f"{_escape(warning)}</p></div>")


#: The developers working at once when the field is left alone (`R-OG-23.2`, `R-OG-62.1`).
LAUNCH_MAX_PARALLEL = 20


def render_launch_page(authority, verdict, service=None, root=None, roles=(),
                       step_agents=None, probe=None):
    """The launch surface (`R-OG-20.1`): five pickers, one confirmed gesture.

    `R-OG-20.1` asks for "a separate browser window with the launch form"; the
    delivery is the link the run list carries (`new_run_link`), which opens this
    page in a browsing context of the browser's choosing (`RD-282`, `RS-272`).
    After a confirmed launch the script moves *this* context to the new run, so
    the window that launched the run is the window that follows it.

    Two limbs of `R-OG-20.4` are visible here: an agent this machine cannot drive
    is a `disabled` option carrying its reason, and a model picker whose catalogue
    is unmeasured renders disabled with the sentence that says so - never a list
    this build would be inventing. The typed request is disabled with its reason
    (`RD-281`, `RS-268`): the console's off-line creation through the file form is
    the supported path.

    No `<form>`: the CSP pins `form-action 'none'`, so a form would fail at its
    own submission. The gesture is the run page's confirmation dialog, reused
    rather than re-invented, and the POST is the script's (`RD-276`).

    `F21`: every step names **its own** agent. The catalogue behind a step's model
    list, the reading time beside it and the Refresh that re-measures it all come
    from :func:`orchestration.web.views_json.step_agent` - the first agent a person
    can pick, unless ``step_agents`` records a decided one for that step - so a
    step whose picker shows `codex` never offers `vibe`'s models.
    """

    agents = views_json.launch_agents()
    # The stored readings only (`R-OG-36.6`): a load of this page starts no child.
    readings = views_json.usage_readings(root) if root else {}
    snapshot = views_json.host_snapshot(root) if root else {}
    card = views_json.ollama(snapshot, views_json.measurements(root), probe) if root and probe else None
    usage_panel = agent_usage_panel(
        agents, readings, ollama=card,
        installed={name: views_json.client_installed(name, snapshot) for name, _ok, _why in agents} if root else None)

    def agent_options(selected):
        return "".join(
            f'<option value="{_escape(name)}"'
            + ("" if available else " disabled")
            + (" selected" if name == selected and available else "")
            + ">" + _escape(name)
            + ("" if available else f" - disabled: {_escape(reason)}")
            + "</option>"
            for name, available, reason in agents
        )

    # `R-OG-20.7`: a role's pair reaches only a client that can run a role on a
    # model other than its session's. An incapable client keeps its option, disabled
    # with the one reason sentence, and a role whose offered clients are all
    # incapable renders **its controls** disabled with that sentence - never a field
    # that accepts a value the console refuses at the next tier.
    role_agents = [
        (name, "" if available and not role_pair_refusal(name)
         else (role_pair_refusal(name) or reason))
        for name, available, reason in agents
        # A local model has no second model to give a role (`R-OG-73.4`).
        if name != "ollama"
    ]
    role_agent_options = "".join(
        f'<option value="{_escape(name)}"'
        + ("" if not refusal else " disabled")
        + f'>{_escape(name)}'
        + ("" if not refusal else f" - disabled: {_escape(refusal)}")
        + "</option>"
        for name, refusal in role_agents
    )
    role_blocked = "" if any(not refusal for _name, refusal in role_agents) else (
        role_agents[0][1] if role_agents
        else "No agent client is available, so no role can be given its own pair."
    )
    measured = any(available for _name, available, _reason in agents)
    stale = set()
    chosen = dict(step_agents or {})
    rows = []
    for step in views_json.launch_steps():
        # `R-OG-20.5`: the model field is a combo box fed by the step's own agent's
        # measured catalogue, shown with the time of that reading and one Refresh
        # of that same agent (`F21`). A catalogue this build could not read offers
        # the agent's default model and says why, and the field never accepts a
        # value outside the list.
        kind = views_json.step_agent(step, chosen.get(step), agents=agents)
        measured = views_json.catalogue(root, kind) if (kind and root) else None
        model_note = (measured["reason"] if measured and not measured["measured"] else "")
        if measured and measured.get("stale"):
            stale.add(kind)
        # `R-OG-67.2`/`R-OG-67.3`: the field is always filled with the agent's provider's
        # default, and the list it may be chosen from is that default together with
        # whatever catalogue was measured - never empty, never a value outside the list.
        step_default = views_json.run_default_model(kind, root)
        step_choices = views_json.model_choices(root, kind)
        step_verdicts = local_verdicts_of(root, kind, step_choices)
        step_rows = model_options(step_choices, step_default, recommended=recommended_of(measured),
                                  verdicts=step_verdicts, barred=True)
        read_at = measured["read_at"] if measured and measured["measured"] else ""
        rows.append(
            f'<fieldset class="one-step" id="step-{_escape(step)}"'
            f' data-agent="{_escape(kind)}">'
            f"<legend>{_escape(step)}</legend>"
            f'<p><label for="agent-{_escape(step)}">Agent</label> '
            f'<select id="agent-{_escape(step)}" data-step="{_escape(step)}"'
            f' data-catalogue="{_escape(step)}" data-choice="agent">'
            f"{agent_options(kind)}</select></p>"
            f'<p><label for="model-{_escape(step)}">Model</label> '
            f'<select id="model-{_escape(step)}" data-step="{_escape(step)}"'
            f' data-choice="model" data-catalogue-model="{_escape(step)}">'
            f'{step_rows}</select></p>'
            + model_warning(f"model-{step}", step_default, step_verdicts)
            + f'<p class="catalogue" data-catalogue-for="{_escape(step)}">'
            + (
                f"Read from {_escape(measured['source'])} at {_escape(read_at)}."
                if read_at else _escape(model_note)
            )
            + "</p>"
            + (
                f'<p><button type="button" class="action" data-action="refresh"'
                f' data-scope="catalogue" data-name="{_escape(kind)}"'
                f' data-step="{_escape(step)}"'
                f' data-route="/api/catalogue/{_escape(kind)}/action">Refresh models'
                f"</button></p>"
            )
            + "</fieldset>"
        )
    # `R-OG-62.2`: one agent and model for every step; the per-step selectors are served
    # hidden and disabled, and `Same model for all steps` off reveals them.
    steps_field = (
        '<fieldset class="step-picker" id="step-picker" hidden disabled>'
        "<legend>Agent and model per step</legend>"
        + "".join(rows)
        + "</fieldset>"
    )
    default_kind = views_json.step_agent(None, None, agents=agents)
    default_catalogue = views_json.catalogue(root, default_kind) if (default_kind and root) else None
    default_read = (default_catalogue["read_at"]
                    if default_catalogue and default_catalogue["measured"] else "")
    # `R-OG-67.2`/`R-OG-67.3`: filled with the agent's provider's default, offered from
    # that default together with whatever catalogue was measured.
    if default_catalogue and default_catalogue.get("stale"):
        stale.add(default_kind)
    # `R-OG-80.6`: the script refreshes each of these once; a GET starts no client.
    stale_mark = f' data-stale="{_escape(" ".join(sorted(stale)))}"' if stale else ""
    default_value = views_json.run_default_model(default_kind, root)
    default_choices = views_json.model_choices(root, default_kind)
    default_verdicts = local_verdicts_of(root, default_kind, default_choices)
    pair_field = (
        '<fieldset class="agent-pair" id="agent-pair">'
        "<legend>Agent and model</legend>"
        '<p><label for="agent-all">Agent</label> '
        '<select id="agent-all" data-catalogue="all" data-pair="agent">'
        + "".join(
            f'<option value="{_escape(name)}"'
            + ("" if available else " disabled")
            + (" selected" if name == default_kind and available else "")
            + ">" + _escape(name)
            + (" (default)" if name == default_kind and available else "")
            + ("" if available else f" - disabled: {_escape(reason)}")
            + "</option>"
            for name, available, reason in agents
        )
        + "</select></p>"
        '<p><label for="model-all">Model</label> '
        '<select id="model-all" data-pair="model" data-catalogue-model="all">'
        + model_options(default_choices, default_value,
                        recommended=recommended_of(default_catalogue),
                        verdicts=default_verdicts, barred=True)
        + "</select></p>"
        + model_warning("model-all", default_value, default_verdicts)
        + '<p class="catalogue" data-catalogue-for="all">'
        + (
            f"Read from {_escape(default_catalogue['source'])} at {_escape(default_read)}."
            if default_read else
            _escape(default_catalogue["reason"] if default_catalogue else "")
        )
        + "</p>"
        + (
            '<p><button type="button" class="action" data-action="refresh"'
            f' data-scope="catalogue" data-name="{_escape(default_kind)}" data-step="all"'
            f' data-route="/api/catalogue/{_escape(default_kind)}/action">Refresh models'
            "</button></p>" if default_kind else ""
        )
        + f'<p class="catalogue" role="status" data-stale-notice{stale_mark}></p>'
        + '<p class="reason" data-default-pair>Default: '
        + _escape(pair_words(default_kind or "the agent", default_value))
        + " (default).</p>"
        '<p><input type="checkbox" id="apply-to-all" checked> '
        '<label for="apply-to-all">Same model for all steps</label></p>'
        "</fieldset>"
    )
    steps_text = steps_summary([(step, default_kind, default_value)
                                for step in views_json.launch_steps()])
    # `R-OG-20.6`: any role of `agents/` may carry its own pair, in a section that
    # is **closed on load** and reachable from the keyboard: a `<details>` with no
    # `open`, whose `<summary>` is the control the keyboard reaches, carrying the
    # count of roles already set. No choice is required, so a launch that never
    # opens it is a complete launch.
    role_kind = next((name for name, refusal in role_agents if not refusal), None)
    role_model_options = model_options(
        views_json.model_choices(root, role_kind) if role_kind else [], "", blank=ROLE_BLANK,
        recommended=recommended_of(views_json.catalogue(root, role_kind)
                                   if (role_kind and root) else None))
    role_rows = "".join(
        f'<p class="one-role"><label for="role-agent-{_escape(role)}">'
        f"{_escape(role)}</label> "
        f'<select id="role-agent-{_escape(role)}" data-role="{_escape(role)}"'
        f' data-role-part="agent" data-catalogue="role-{_escape(role)}">'
        f'{role_agent_options}</select> '
        f'<label for="role-model-{_escape(role)}">Model</label> '
        f'<select id="role-model-{_escape(role)}"'
        f' data-role="{_escape(role)}" data-role-part="model"'
        f' data-catalogue-model="role-{_escape(role)}"'
        + (" disabled>" if role_blocked else ">")
        + role_model_options
        + "</select>"
        + (
            f'<span class="reason">Disabled: {_escape(role_blocked)}</span>'
            if role_blocked else ""
        )
        + "</p>"
        for role in roles
    )
    roles_field = ""
    if role_rows:
        roles_field = (
            '<details class="role-models" id="role-models">'
            "<summary>Models per role (optional, "
            '<span data-role-count="0">0</span> set)</summary>'
            "<p>A role left blank uses the pair of the step it is consulted in. "
            "A choice for a role applies wherever that role is consulted, in every "
            "step.</p>"
            + role_rows
            + "</details>"
        )
    service_note = ""
    if service is not None and service[0] != SERVICE_AVAILABLE:
        service_note = (
            f'<p class="reason">Disabled: {_escape(service[1])} - the launch needs '
            "the host-side write service.</p>"
        )
    # Brief "Structure": a card holds one idea with at most one primary action, and a
    # form is split into what a first run needs and a collapsed "advanced" part. The
    # first card is the request, the phase, the flow and the one filled button, so the
    # button is the thirteenth control at most (`R-OG-38.4`) and visible without
    # scrolling at 1024 px; every other choice sits in the closed `<details>` after it.
    launch_button = (
        f'<p class="card-action"><button type="button" class="action primary" '
        f'data-action="launch" data-scope="launch" '
        f'data-route="{_escape(action_route("launch", "launch", "launch"))}">'
        "Launch</button></p>"
    )
    body = (
        '<section class="card card-launch" aria-labelledby="launch-title">'
        '<h2 id="launch-title">Request and defaults</h2>'
        '<p class="lede">One confirmed launch creates one run, and this window then '
        "follows it: its steps, its transcripts and its plan.</p>"
        '<fieldset class="launch-form" id="launch-form">'
        "<legend>Flow</legend>"
        # `R-OG-31.1`: the typed request works; a non-empty request is launched in
        # place of the spec file.
        '<p><label for="launch-request">Typed request</label> '
        '<textarea id="launch-request" rows="4"></textarea></p>'
        '<p class="reason">A typed request is launched as its own run. An empty request '
        "launches the spec file below.</p>"
        '<p><label for="launch-spec">Spec file under spec/</label> '
        '<input type="text" id="launch-spec" value="orchestrator_gui.md"></p>'
        '<p><label for="launch-phase">Phase</label> '
        '<select id="launch-phase"><option value="dev">dev</option>'
        '<option value="prod">prod</option></select></p>'
        "</fieldset>"
        + pair_field
        + steps_field
        + '<details class="card-advanced" id="launch-advanced">'
        "<summary>Advanced: project, branch, delivery, developers at once, models per role</summary>"
        '<div class="launch-options" id="launch-options">'
        "<h3>Options</h3>"
        # `R-OG-24.1`: the target is one of the listed projects, never a free path.
        '<p><label for="launch-project">Project</label> '
        '<select id="launch-project"><option value="">The console\'s own checkout</option>'
        + "".join(
            f'<option value="{_escape(path)}">{_escape(path)}</option>'
            for path in (_listed_projects(root))
        )
        + "</select></p>"
        # `R-OG-71.1`: a local path only, echoed back before it is added, and added
        # only on a second, explicit confirmation of that echo - never the shared
        # `dialog_block()`, reserved for destructive run-control verbs.
        '<p><label for="project-path">Add a target git project</label> '
        '<input type="text" id="project-path" placeholder="/path/to/repository"></p>'
        '<p class="card-action"><button type="button" class="project" id="project-preview" '
        'data-action="preview" data-scope="project" data-route="/api/projects">List this path'
        '</button> '
        '<button type="button" class="project" id="project-add" data-action="add" '
        'data-scope="project" data-route="/api/projects" hidden>Add this project</button></p>'
        '<div class="summary" id="project-listing" role="status" aria-live="polite" hidden></div>'
        '<p id="project-result" class="result" role="status"></p>'
        # `R-OG-23.2`: the number of developers working at once; empty means the default.
        '<p><label for="launch-max-parallel">Developers at once</label> '
        f'<input type="number" id="launch-max-parallel" min="1" value="{LAUNCH_MAX_PARALLEL}"></p>'
        # `R-OG-29`: checked by default; an unchecked box adds `--no-deliver` to the launch.
        '<p><input type="checkbox" id="launch-deliver" checked> '
        '<label for="launch-deliver">Deliver at the end</label></p>'
        '<p class="reason">When the run completes, its task branch is merged and pushed, '
        "as the gates of the command line allow.</p>"
        # `R-OG-21.1`: the Branch field, fed by the same path as `--branch`. The
        # placeholder shows the shape the console derives, so leaving the field
        # empty asks for its own name rather than a promise this page invented.
        '<p><label for="launch-branch">Branch</label> '
        '<input type="text" id="launch-branch" placeholder="task/&lt;id&gt;"></p>'
        '<p class="reason">A request begins on its own task branch, created before '
        "its first step; leave this empty to let the console derive the name from "
        "the request.</p>"
        "</div>"
        + roles_field
        + "</details>"
        + service_note
        # `R-OG-60.1`: `Advanced` comes before the summary and the control that launches.
        + launch_summary(steps_text, {"max_parallel": LAUNCH_MAX_PARALLEL},
                         full=agents_without_allowance(agents, readings), used={default_kind})
        + launch_button
        + (
            ""
            if measured else
            '<p class="reason">Disabled: no agent executable was found on this '
            "machine, so no agent can be chosen.</p>"
        )
        + '<p id="launch-result" class="result" role="status"></p>'
        + "</section>"
        + usage_panel
        + dialog_block()
    )
    return render_document(
        _template(), "/launch", body, footer(aside_verdict(authority, verdict))
    )


def new_run_link():
    """The one link that opens the launch surface (`R-OG-20.1`, `RD-276`).

    One `<a>` with `target` and `rel`: no `window.open(`, no popup blocker, and no
    script in the gesture. Which of a window or a tab the browser gives it is the
    browser's decision (`RD-282`), recorded as `RS-272`.
    """

    return (
        '<p class="card-action"><a id="new-run" class="button primary" target="_blank" '
        'rel="noopener" href="/launch">New run</a></p>'
    )


QUESTIONS_LEDE = (
    "Answer a question by choosing an option or writing a text. The answers are added to "
    "the next bug-fix specification, shown below; nothing is written in the checkout until "
    "you launch that run. Remove an answer to change it."
)
NO_PENDING = "No answer is pending."
LAUNCH_NEEDS_ANSWER = "Answer at least one question to launch a bug-fix run."


def pending_block(pending):
    """The next bug-fix specification: per answer, the run, the question, the choice, the text.

    One keyed `<li>` per answer, so the page and the poll show the same list
    (`R-OG-56.2`). Each answer has its own `Remove answer` control until it is launched.
    """

    items = []
    for item in pending:
        if item.get("kind") == "finding":
            cid = _escape(item["consult_id"])
            items.append(
                f'<li class="answer finding-kept" data-pending-ref="{_escape(item["ref"])}">'
                f'<dl><dt>Finding</dt><dd>{_escape(item["text"])}</dd>'
                f'<dt>Source</dt><dd><a href="/consult/{cid}">{_escape(item["source"])}</a></dd></dl>'
                f'<p class="note"><a href="/consult/{cid}">Drop it on the consultation page</a></p></li>')
            continue
        run_id = _escape(item["run_id"])
        choice = (f'{_escape(item["choice"])}. {_escape(item["choice_label"] or "")}'
                  if item["choice"] is not None else "none")
        text = _escape(item["answer"]) if item["answer"] else "none"
        route = f"/api/runs/{item['run_id']}/control"
        items.append(
            f'<li class="answer" data-pending-ref="{_escape(item["ref"])}">'
            f'<dl><dt>Run</dt><dd><a href="/runs/{run_id}">{run_id}</a></dd>'
            f'<dt>Question</dt><dd>Q{_escape(item["ordinal"])} {_escape(item["text"])}</dd>'
            f'<dt>Choice</dt><dd>{choice}</dd><dt>Text</dt><dd>{text}</dd></dl>'
            '<button type="button" class="action" data-action="unanswer"'
            f' data-run="{run_id}" data-attempt="{_escape(item["attempt_id"])}"'
            f' data-ordinal="{_escape(item["ordinal"])}" data-route="{_escape(route)}">'
            "Remove answer</button></li>"
        )
    refs = ",".join(item["ref"] for item in pending)
    if pending:
        launch = (
            '<button type="button" class="action primary" data-action="bugfix"'
            f' data-scope="bugfix" data-route="/api/flows" data-refs="{_escape(refs)}">'
            "Launch bug-fix run</button>"
        )
        listing = '<ol data-pending-list>' + "".join(items) + "</ol>"
    else:
        launch = ('<button type="button" class="action primary" data-action="bugfix"'
                  ' data-route="/api/flows" disabled>Launch bug-fix run</button>'
                  f'<span class="note" data-launch-reason>Disabled: {_escape(LAUNCH_NEEDS_ANSWER)}</span>')
        listing = f'<p class="empty" data-pending-empty>{_escape(NO_PENDING)}</p>'
    return (
        '<section class="card card-bugfix" aria-labelledby="bugfix-title" data-pending>'
        f'<h2 id="bugfix-title">Next bug-fix run (<span data-pending-count>{len(pending)}</span>)</h2>'
        + listing + f'<p class="card-action">{launch}</p>'
        '<p class="note" role="status" data-action-status></p></section>'
    )


def answer_form(entry):
    """One open question as a form: its numbered options, a text field and Save (`R-OG-56.1`)."""

    run_id = _escape(entry["run_id"])
    ref = _escape(f'{entry["run_id"]}/{entry["attempt_id"]}/{entry["ordinal"]}')
    key = f'{run_id}-{_escape(entry["attempt_id"])}-{_escape(entry["ordinal"])}'
    options = []
    for option in entry["options"]:
        marker = views.RECOMMENDED_MARKER if option["recommended"] else ""
        radio = f"choice-{key}-{_escape(option['ordinal'])}"
        options.append(
            f'<li value="{_escape(option["ordinal"])}">'
            f'<input type="radio" id="{radio}" name="choice-{key}"'
            f' value="{_escape(option["ordinal"])}"> '
            f'<label for="{radio}">{_escape(option["label"])}'
            f'<span class="recommended">{_escape(marker)}</span></label></li>'
        )
    route = f"/api/runs/{entry['run_id']}/control"
    choices = f'<ol class="choices">{"".join(options)}</ol>' if options else ""
    return (
        f'<section class="question" data-question="{ref}">'
        f'<h4>Q{_escape(entry["ordinal"])} {_escape(entry["text"])}</h4>'
        f'<p class="who">step {_escape(entry.get("step") or "not recorded")}'
        f' · agent {_escape(entry.get("agent") or "not recorded")}</p>'
        f'<fieldset><legend class="sr">Your answer to Q{_escape(entry["ordinal"])}</legend>'
        + choices
        + f'<label for="answer-{key}">Or write your answer</label>'
        f'<textarea id="answer-{key}" rows="2" maxlength="1000" data-answer-text></textarea>'
        "</fieldset>"
        '<button type="button" class="action" data-action="answer"'
        f' data-run="{run_id}" data-attempt="{_escape(entry["attempt_id"])}"'
        f' data-ordinal="{_escape(entry["ordinal"])}" data-route="{_escape(route)}">'
        "Save answer</button></section>"
    )


#: The four alert events and their labels, in the card's own order (`R-OG-93.1`, v2.9.9).
ALERT_EVENT_LABELS = (
    ("question", "A run waits for an answer"),
    ("step_failed", "A step failed"),
    ("run_completed", "A run completed"),
    ("needs_inspection", "A run needs inspection"),
)


def alerts_card(prefs, service=None):
    """The per-event Alerts card: four events, a Screen and a Sound toggle each (`R-OG-93.1`).

    Each toggle is an acting control: it carries the `toggle` verb of `/api/alerts`, so the
    census binds it like every other control. When the page started no write service the
    toggles are disabled with the service's reason in text (`R-OG-22.1`); the pressed state
    is read from the served read-only sidecar (`R-OG-93.2`).
    """

    events = prefs.get("events", {}) if isinstance(prefs, dict) else {}
    can_act = service is not None and service[0] == SERVICE_AVAILABLE
    reason = "" if can_act else f'<p class="disabled-reason">Disabled: {(service[1] if service else REFUSAL_NO_SERVICE)}</p>'
    rows = []
    for event, label in ALERT_EVENT_LABELS:
        entry = events.get(event) if isinstance(events.get(event), dict) else {}
        toggles = []
        for channel in bridge.ALERT_CHANNELS:
            on = entry.get(channel) is not False
            state = "on" if on else "off"
            disabled = "" if can_act else " disabled"
            toggles.append(
                f'<button type="button" class="action alert-toggle" data-action="toggle" '
                f'data-route="/api/alerts" data-scope="alerts" data-event="{_escape(event)}" '
                f'data-channel="{_escape(channel)}" aria-pressed="{"true" if on else "false"}"'
                f'{disabled}>{channel.capitalize()} {state}</button>'
            )
        rows.append(
            f'<tr><th scope="row">{_escape(label)}</th>'
            + "".join(f"<td>{toggle}</td>" for toggle in toggles) + "</tr>"
        )
    return (
        '<section class="card alerts-card" aria-labelledby="alerts-heading">'
        '<h2 id="alerts-heading">Alerts</h2>'
        '<p class="lede">Screen shows the banner on a page; sound plays a two-tone cue. '
        "Each switch acts through the write service and is kept for this console.</p>"
        '<table class="alerts"><thead><tr><th scope="col">Event</th>'
        '<th scope="col">Screen</th><th scope="col">Sound</th></tr></thead>'
        f'<tbody>{"".join(rows)}</tbody></table>{reason}</section>'
    )


def render_questions_page(store, authority, verdict, root=None, service=None):
    """The open questions only, grouped under their run, each numbered once (`R-OG-55`).

    An answered or withdrawn question is not listed or counted here; its row stays in
    the store. The answers wait in the next bug-fix run's block (`R-OG-56`). The Alerts
    card (`R-OG-93`, v2.9.9) rides on this page, its toggles read from the sidecar.
    """

    report = views_json.od_report(store)
    groups = {}
    for entry in report["entries"]:
        groups.setdefault(entry["run_id"], []).append(entry)
    inner = []
    for run_id, entries in groups.items():
        inner.append(
            f'<div class="question-group" id="run-{_escape(run_id)}">'
            f'<h3>Run <a data-journey="open-run" href="/runs/{_escape(run_id)}">{_escape(run_id)}</a>'
            f' ({len(entries)})</h3>' + "".join(answer_form(entry) for entry in entries) + "</div>"
        )
    signature = ",".join(f'{e["run_id"]}/{e["attempt_id"]}/{e["ordinal"]}' for e in report["entries"])
    signature += "|" + ",".join(item["ref"] for item in report["pending"])
    if not inner:
        inner.append('<p class="empty" data-questions-empty>No open questions.</p>')
    body = (
        f'<h2>Open questions (<span data-open-questions>{report["count"]}</span>)</h2>'
        f'<p class="lede">{_escape(QUESTIONS_LEDE)}</p>'
        '<p class="note" role="status" data-questions-changed hidden>The questions changed. '
        '<a href="/questions">Reload the list</a></p>'
        f'<div data-questions data-signature="{_escape(signature)}" '
        'data-empty-text="No open questions.">' + "".join(inner) + "</div>"
        + pending_block(report["pending"])
        + alerts_card(views_json.alert_prefs(root) if root is not None else bridge.default_alerts(),
                      service)
        + dialog_block()
    )
    return render_document(_template(), "/questions", body, footer(aside_verdict(authority, verdict)))


CONSULT_LEDE = (
    "Ask any agent and model about the console. Nothing is sent until you have read what "
    "leaves this machine, and which provider receives it, and confirmed it. The agent works "
    "in a scratch folder in its read-only mode and writes nothing in the checkout; its answer "
    "is kept as text and nothing in it is run."
)
def consult_link(current=None):
    """The one link to Consult, first in the footer of every page (`R-OG-72.2`).

    Marked `aria-current="page"` only on `/consult` itself - never on `/consult/{id}`, which is a
    consultation's own record, not the form this link opens.
    """

    marker = ' aria-current="page"' if current == "/consult" else ""
    return (f'<p class="note"><a id="consult-link" href="/consult"{marker}>Consult a model about '
            "the console</a></p>")


def render_consult_page(store, authority, verdict, root=None, service=None):
    """The consultation form and the list of earlier consultations (`R-OG-59.1`, `R-OG-59.3`)."""

    from .. import consult

    agents = views_json.launch_agents()
    default_kind = views_json.step_agent(None, None, agents=agents)
    # `R-OG-72.1`: Consult's picker follows R-OG-67.2/67.3 exactly like Launch's and the
    # per-step pickers - the same `default_model`/`model_choices` functions, not a second
    # derivation (`launch_models` alone would always be empty: `available_models` is `None`
    # on this host).
    default_value = views_json.default_model(default_kind, root)
    models = views_json.model_choices(root, default_kind) if default_kind else []
    listed = views_json.catalogue(root, default_kind) if (default_kind and root) else None
    verdicts = local_verdicts_of(root, default_kind, models)
    agent_options = "".join(
        f'<option value="{_escape(name)}"' + ("" if available else " disabled")
        + (" selected" if name == default_kind and available else "")
        + f">{_escape(name)}" + ("" if available else f" - disabled: {_escape(reason)}")
        + "</option>" for name, available, reason in agents)
    page_boxes = "".join(
        f'<li><input type="checkbox" id="consult-page-{_escape(name.lower())}"'
        f' data-consult-page="{_escape(name)}"> '
        f'<label for="consult-page-{_escape(name.lower())}">{_escape(name)}</label></li>'
        for name, _path in consult.PAGES)
    rows = "".join(
        "<tr>"
        f'<td><a href="/consult/{_escape(row["id"])}">{_escape(row["id"])}</a></td>'
        f'<td>{time_cell(row["created"])}</td>'
        f'<td>{_escape(row["agent"])} \u00b7 {_escape(row["served_model"] or row["model"] or "model chosen by the agent")}</td>'
        f'<td>{_escape(row["status"])}</td><td>{_escape((row["question"] or "")[:120])}</td></tr>'
        for row in store.consultations())
    unavailable = ""
    if service is not None and service[0] != SERVICE_AVAILABLE:
        unavailable = (f'<p class="reason">Disabled: {_escape(service[1])} - sending needs the '
                       "host-side write service.</p>")
    body = (
        '<section class="card card-consult" aria-labelledby="consult-title">'
        '<h2 id="consult-title">Ask a model</h2>'
        f'<p class="lede">{_escape(CONSULT_LEDE)}</p>'
        '<fieldset class="consult-form" id="consult-form"><legend>Question</legend>'
        '<p><label for="consult-agent">Agent</label> '
        f'<select id="consult-agent" data-catalogue="consult">{agent_options}</select></p>'
        '<p><label for="consult-model">Model</label> '
        '<select id="consult-model" data-catalogue-model="consult">'
        + model_options(models, default_value, recommended=recommended_of(listed),
                        verdicts=verdicts)
        + "</select></p>"
        + model_warning("consult-model", default_value, verdicts)
        +
        '<p><label for="consult-question">Question</label> '
        '<textarea id="consult-question" rows="5" maxlength="8000"></textarea></p>'
        "</fieldset>"
        '<fieldset class="consult-shown"><legend>What is shown to it</legend>'
        "<p>Pages are sent as images, files as text with secrets masked. Show nothing, and only "
        "the question is sent.</p>"
        f'<ul class="checks">{page_boxes}</ul>'
        + '<p><label for="consult-files">Repository files shown as text, one path per line '
        "(under spec/, docs/ or agents/)</label><br>"
        '<textarea id="consult-files" rows="3" maxlength="2000"></textarea></p>'
        + '<p><input type="checkbox" id="consult-commands"> '
        '<label for="consult-commands">Let the agent run a command it asks for (otherwise every '
        "request is refused and recorded)</label></p></fieldset>"
        + unavailable
        + '<p class="card-action"><button type="button" class="consult" id="consult-plan"'
        ' data-action="plan" data-scope="consult" data-route="/api/consult">'
        "List what will be sent</button></p>"
        '<div class="summary" id="consult-listing" role="status" aria-live="polite" hidden></div>'
        '<p class="card-action"><button type="button" class="action primary" id="consult-send"'
        ' data-action="send" data-scope="consult" data-route="/api/consult" hidden>'
        "Send</button></p>"
        '<p id="consult-result" class="result" role="status"></p></section>'
        '<section class="card" aria-labelledby="consult-past-title">'
        '<h2 id="consult-past-title">Earlier consultations</h2>'
        + (
            "<table>\n<thead>\n<tr><th scope=\"col\">Consultation</th><th scope=\"col\">Asked</th>"
            '<th scope="col">Agent and model</th><th scope="col">Status</th>'
            '<th scope="col">Question</th></tr>\n</thead>\n<tbody>\n' + rows + "\n</tbody>\n</table>"
            if rows else '<p class="empty">No consultation yet.</p>')
        + "</section>" + dialog_block()
    )
    return render_document(_template(), "/consult", body, footer(aside_verdict(authority, verdict)))


def finding_block(consult_id, finding, launched):
    """One finding: its text, its state in words, and the three controls (`R-OG-59.3`)."""

    ordinal = _escape(finding["ordinal"])
    state = finding["state"]
    words = {"open": "not decided", "kept": "kept", "dropped": "dropped"}[state]
    controls = ""
    if not launched:
        route = 'data-route="/api/consult" data-scope="consult"'
        controls = (
            f'<p><label for="finding-{ordinal}">Text of this finding</label> '
            f'<textarea id="finding-{ordinal}" rows="3" maxlength="4000" data-finding-text>'
            f'{_escape(finding["text"])}</textarea></p>'
            f'<button type="button" class="consult" data-action="finding" {route}'
            f' data-consultation="{_escape(consult_id)}" data-ordinal="{ordinal}" data-state="kept">Keep</button> '
            f'<button type="button" class="consult" data-action="finding" {route}'
            f' data-consultation="{_escape(consult_id)}" data-ordinal="{ordinal}" data-state="dropped">Drop</button> '
            f'<button type="button" class="consult" data-action="finding" {route}'
            f' data-consultation="{_escape(consult_id)}" data-ordinal="{ordinal}" data-save="text">Save text</button>'
        )
    else:
        controls = f'<p class="note">{_escape(finding["text"])}</p>'
    return (
        f'<li class="finding" data-finding="{ordinal}" data-state="{_escape(state)}">'
        f'<h3>Finding {ordinal} <span class="state" data-finding-state>{_escape(words)}</span>'
        f'{" (launched)" if launched else ""}</h3>{controls}</li>'
    )


def render_consultation_page(store, consult_id, authority, verdict):
    """One consultation: what was asked and shown, the answer as text, and its findings."""

    from .. import consult

    found = store.consultation(consult_id)
    if found is None:
        raise views.WorkflowError("Unknown consultation.")
    launched = views_json_launched(store)
    shown = "".join(
        f"<li>{_escape(item['kind'])}: {_escape(item['name'])}</li>" for item in found["shown"]
    ) or "<li>nothing but the question</li>"
    commands = "".join(
        f"<li>{'allowed' if item.get('allowed') else 'refused'}: <code>{_escape(item.get('command'))}</code></li>"
        for item in found["permissions"]) or "<li>none asked</li>"
    answer = (f'<pre class="answer">{_escape(found["answer"])}</pre>' if found["answer"]
              else f'<p class="empty">{_escape(found["error"] or "No answer yet: the consultation is " + found["status"] + ".")}</p>')
    findings = "".join(
        finding_block(found["id"], f, consult.finding_ref(found["id"], f["ordinal"]) in launched)
        for f in found["findings"])
    empty = '<li class="empty">No finding.</li>'
    body = (
        f'<p><a href="/consult">Back to the consultations</a></p>'
        f'<section class="card" aria-labelledby="one-title"><h2 id="one-title">Consultation '
        f'{_escape(found["id"])}</h2><dl class="facts">'
        f'<dt>Agent</dt><dd>{_escape(found["agent"])}</dd>'
        f'<dt>Model asked</dt><dd>{_escape(found["model"] or "model chosen by " + found["agent"])}</dd>'
        f'<dt>Model served</dt><dd>{_escape(found["served_model"] or "not recorded")}</dd>'
        f'<dt>Asked</dt><dd>{time_cell(found["created"])}</dd>'
        f'<dt>Status</dt><dd>{_escape(found["status"])}</dd></dl>'
        f'<h3>Question</h3><pre class="answer">{_escape(found["question"])}</pre>'
        f'<h3>What was shown</h3><ul>{shown}</ul>'
        f'<h3>Commands the agent asked for</h3><ul>{commands}</ul>'
        f'<h3>Answer</h3>{answer}</section>'
        '<section class="card" aria-labelledby="findings-title"><h2 id="findings-title">Findings</h2>'
        '<p class="lede">Keep or drop each finding and edit its text. Kept findings join the next '
        'bug-fix run, listed on the <a href="/questions">Questions</a> page with the answers.</p>'
        f'<ol class="findings">{findings or empty}</ol>'
        '<p class="note" role="status" data-action-status></p></section>'
    )
    return render_document(_template(), "/consult/{id}", body, footer(aside_verdict(authority, verdict)))


def views_json_launched(store):
    from .. import consult

    return consult.launched_refs(store._db)


def render_profiles_page(directory, authority, verdict, authority_file=None):
    """Every profile, read-only, with the dimension it gates (`R-OG-7.1`)."""

    report = views_json.profiles(directory)
    rows = [
        "<tr>"
        f'<td><a href="/profiles/{_escape(row["id"])}">{_escape(row["id"])}</a></td>'
        f"<td>{_escape(row['dimension'])}</td>"
        f"<td>{_escape(row['title'])}</td>"
        "</tr>"
        for row in report["profiles"]
    ]
    body = (
        f"<h2>Role profiles ({report['count']})</h2>"
        "<p>The surface is read-only: no edit, save, upload or draft control.</p>"
        "<table>\n<thead>\n<tr>"
        '<th scope="col">Profile</th><th scope="col">Dimension</th>'
        '<th scope="col">Title</th>'
        "</tr>\n</thead>\n<tbody>\n"
        + ("\n".join(rows) or '<tr><td colspan="3">No profile found.</td></tr>')
        + "\n</tbody>\n</table>"
    )
    return render_document(
        _template(), "/profiles", body,
        footer(aside_verdict(authority, verdict) + pin_banner(authority_file)),
    )


INLINE_MARKDOWN = re.compile(r"`([^`]+)`|\*\*([^*]+)\*\*|\*([^*\s][^*]*)\*")


def markdown_inline(text):
    """Escaped text with `code`, **bold** and *italic* drawn; every other character is text."""

    out, last = [], 0
    for match in INLINE_MARKDOWN.finditer(text):
        out.append(_escape(text[last:match.start()]))
        code, bold, italic = match.groups()
        if code is not None:
            out.append(f"<code>{_escape(code)}</code>")
        elif bold is not None:
            out.append(f"<strong>{_escape(bold)}</strong>")
        else:
            out.append(f"<em>{_escape(italic)}</em>")
        last = match.end()
    out.append(_escape(text[last:]))
    return "".join(out)


def markdown_blocks(text, first_level=3):
    """The profile's Markdown as safe HTML: headings, paragraphs, lists, tables and code.

    No link, image or raw HTML is drawn: a line the grammar does not know is a paragraph of
    escaped text. The page keeps its heading order (`first_level` is the level of `##`).
    """

    lines, out, paragraph, items, kind, code = text.splitlines(), [], [], [], None, None
    table = []

    def flush():
        nonlocal paragraph, items, kind, table
        if paragraph:
            out.append("<p>" + markdown_inline(" ".join(paragraph)) + "</p>")
        if items:
            out.append(f"<{kind}>" + "".join(f"<li>{markdown_inline(i)}</li>" for i in items) + f"</{kind}>")
        if table:
            rows = [[c.strip() for c in row.strip().strip("|").split("|")] for row in table]
            rows = [r for r in rows if not all(re.fullmatch(r":?-{2,}:?", c) for c in r if c)]
            if rows:
                head, body = rows[0], rows[1:]
                out.append(
                    "<table>\n<thead>\n<tr>" + "".join(f'<th scope="col">{markdown_inline(c)}</th>' for c in head)
                    + "</tr>\n</thead>\n<tbody>\n"
                    + "\n".join("<tr>" + "".join(f"<td>{markdown_inline(c)}</td>" for c in row) + "</tr>"
                                for row in body) + "\n</tbody>\n</table>")
        paragraph, items, kind, table = [], [], None, []

    for line in lines:
        if code is not None:
            if line.strip().startswith("```"):
                out.append("<pre><code>" + _escape("\n".join(code)) + "</code></pre>")
                code = None
            else:
                code.append(line)
            continue
        stripped = line.strip()
        if stripped.startswith("```"):
            flush()
            code = []
            continue
        heading = re.match(r"^(#{2,6})\s+(.*\S)\s*$", stripped)
        if heading:
            flush()
            level = min(6, first_level + len(heading.group(1)) - 2)
            out.append(f"<h{level}>{markdown_inline(heading.group(2))}</h{level}>")
            continue
        bullet = re.match(r"^(?:[-*]|\d{1,3}[.)])\s+(.*\S)\s*$", stripped)
        if bullet:
            if paragraph or table:
                flush()
            want = "ol" if re.match(r"^\d", stripped) else "ul"
            if kind not in (None, want):
                flush()
            kind = want
            items.append(bullet.group(1))
            continue
        if stripped.startswith("|"):
            if paragraph or items:
                flush()
            table.append(stripped)
            continue
        if not stripped:
            flush()
            continue
        if items and line.startswith(" "):
            items[-1] += " " + stripped
            continue
        if table or items:
            flush()
        paragraph.append(stripped)
    if code is not None:
        out.append("<pre><code>" + _escape("\n".join(code)) + "</code></pre>")
    flush()
    return "\n".join(out)


def render_profile_page(directory, profile_id, authority, verdict, authority_file=None):
    """One profile, rendered: its name as title, a way back, its text as Markdown (`R-OG-60.2`).

    The text is escaped before it is drawn and nothing in it is a control (`R-OG-7.2`, `7.5`).
    """

    profile = views_json.profile_text(directory, profile_id)
    text = profile["text"]
    title = profile["id"]
    first = re.match(r"^\s*#\s+(.*\S)\s*$", text.splitlines()[0]) if text.strip() else None
    if first:
        title = first.group(1)
        text = "\n".join(text.splitlines()[1:])
    body = (
        '<p><a id="profiles-back" href="/profiles">Back to the profiles</a></p>'
        f"<h2>{_escape(title)}</h2>"
        f"<p>Gates the {_escape(profile['dimension'])} dimension.</p>"
        f'<div class="profile-text">{markdown_blocks(text)}</div>'
    )
    return render_document(
        _template(), "/profiles/{id}", body,
        footer(aside_verdict(authority, verdict) + pin_banner(authority_file)),
    )


#: The two service states a card renders from (`R-OG-13.5`): with the service
#: reachable a control acts, and with it unreachable the same control renders
#: disabled with the reason in text. Measured once per page, never per control.
SERVICE_AVAILABLE = "available"
SERVICE_UNAVAILABLE = "unavailable"
REFUSAL_NO_SERVICE = "The page started no write service, so this control cannot act."
REFUSAL_SERVICE_STOPPED = "The host-side write service is not running."
SERVICE_DISABLED = (SERVICE_UNAVAILABLE, REFUSAL_NO_SERVICE)


def service_state(service):
    """``SERVICE_AVAILABLE`` when the page's own service answers, else the reason.

    Read from the service object this process started rather than from a
    connection: a page load opens no socket (`R-OG-17.1`'s Check), and a thread
    that died, or a host whose interpreter has no ``AF_UNIX``, is answered
    honestly - the controls render disabled with this sentence instead of looking
    usable (`R-OG-13.5`, `RS-276`).
    """

    if service is None:
        return SERVICE_DISABLED
    error = getattr(service, "error", None)
    if error is not None:
        return SERVICE_UNAVAILABLE, error
    thread = getattr(service, "thread", None)
    if thread is not None and thread.is_alive():
        return SERVICE_AVAILABLE, ""
    return SERVICE_UNAVAILABLE, REFUSAL_SERVICE_STOPPED


def action_route(kind, name, scope="provider"):
    """The route one control's own action resolves to (`R-OG-22.1`).

    A control carries the route its verb is served on, so a click never guesses:
    a card's verbs answer on the provider's own action row, its usage read on the
    usage row, and a model's verbs on the model row. Every value here is a row of
    :data:`ROUTE_TABLE`, which `tests/test_web_controls.py` compares both ways.
    """

    if scope == "model":
        return f"/api/ollama/models/{name}/action"
    if scope == "launch":
        return "/api/flows"
    if scope == "providers":
        # The page-wide read: the script posts once to each provider's own usage row.
        return "/api/providers/{id}/usage"
    if kind == "usage":
        return f"/api/providers/{name}/usage"
    if scope == "provider":
        return f"/api/providers/{name}/action"
    return ""


def action_control(kind, name, label, service, size="", scope="provider", destructive=False,
                   detail=""):
    """One provider or model control: a button that acts, or a disabled one.

    A control that cannot act is a disabled `<button>` followed by its reason in
    text (`R-OG-13.5`): not an inert span that still looks pressable, and never a
    `not in this build` row. The confirmation is the script's, and it names the
    model and, for a download, its size in gigabytes (`R-OG-13.3`). The control
    carries `data-route`, so `R-OG-22.1`'s census can resolve every verb to the
    row that serves it.
    """

    state, reason = service
    size_attr = f' data-size="{_escape(size)}"' if size else ""
    attributes = (
        f' class="action" data-action="{_escape(kind)}"{" data-destructive=" + chr(34) + "true" + chr(34) if destructive else ""}'
        f' data-scope="{_escape(scope)}" data-name="{_escape(name)}"{size_attr}'
        f' data-route="{_escape(action_route(kind, name, scope))}"'
        + detail
    )
    if state == SERVICE_AVAILABLE:
        return f'<button type="button"{attributes}>{_escape(label)}</button>'
    return (
        f'<button type="button"{attributes} disabled>{_escape(label)}</button>'
        f'<span class="reason">Disabled: {_escape(reason)}</span>'
    )


def _reset_text(window):
    """The reset of one window: its instant in the viewer's zone, or the CLI's own words.

    A reset the console could not place is shown as the CLI wrote it (`R-OG-36.1`).
    """

    if window["reset_at"]:
        return f" Resets {time_cell(window['reset_at'])}."
    if window["reset"]:
        return f" Resets {_escape(window['reset'])}, as the CLI wrote it."
    return ""


def usage_window_line(window, sentence=None):
    """One window of a card: its label and percentage in text, the bar, its reset (`R-OG-36.2`).

    The bar is a `<meter role="meter">` carrying its value; a value outside 0..100
    draws no bar and shows the sentence as text. Every word comes from
    `views_json` (`R-OG-96.1`): the sentence, the level word, the reset and the limit
    text. ``sentence`` replaces the window's own text with the one the caller already
    holds from `views_json.usage_state`, which carries the reset and the age.
    """

    window = {**views_json.usage_window_fields(window), **window}
    label = _escape(window["name"])
    words = _escape(sentence if sentence is not None else window.get("text") or views_json.usage_sentence(window))
    reset = "" if sentence is not None else _reset_text(window)
    limit = window.get("limit_text") or ""
    note = f' <span class="usage-limit">{_escape(limit)}</span>' if limit and sentence is None else ""
    if window["percent"] is None:
        return (
            f'<p class="{views_json.FULL_CLASS}" data-window="{label}" data-level="critical">'
            f"{words}.{note}</p>"
        )
    percent = _escape(window["percent"])
    if not window["in_range"]:
        return (
            f'<p class="usage out-of-range" data-window="{label}">'
            f"{words}.{reset}</p>"
        )
    level, word = window.get("level") or "ok", window.get("word") or ""
    marker = f' <strong class="usage-level">{_escape(word)}</strong>' if word else ""
    return (
        f'<p class="usage" data-window="{label}" data-level="{level}">{words} '
        f'<meter class="usage-meter" role="meter" min="0" max="100" '
        f'value="{percent}" data-level="{level}">{percent}%</meter>'
        f"{marker}"
        f"{reset}{note}</p>"
    )


def agents_without_allowance(agents, readings):
    """The agents whose most consumed window is at 100 percent or more (`R-OG-60.1`).

    Read from the stored readings only: a load of the Launch page starts no child.
    """

    return [name for name, _available, _reason in agents if views_json.usage_exhausted(name, readings)]


def agent_usage_panel(agents, readings, ollama=None, installed=None):
    """`R-OG-52.4`: the usage of each agent of the launch window, as bars (`R-OG-36.6`).

    The most consumed window of the agent's stored reading, drawn as every other usage
    is: its percentage in text, the bar and the reset. At or above 80 percent the line
    carries a warning in text; the launch stays possible. An agent with no window says why
    (`R-OG-89.1`, `views_json.usage_state`): never an empty usage and no bare `usage not
    reported`. A load of this page starts no child.
    """

    items = []
    for name, _available, _reason in agents:
        state = views_json.usage_state(name, readings, ollama=ollama, installed=(installed or {}).get(name))
        if state["kind"] == "reason":
            body = f'<span class="usage-none" data-usage-sentence>{_escape(state["text"])}</span>'
        else:
            window, value = state["window"], state["value"]
            body = usage_window_line(window, sentence=state["text"])
            warning = views_json.usage_warning_text(value)
            if warning:
                body += f'<span class="usage-warning"> {_escape(warning)}</span>'
        items.append(f'<li data-agent-usage="{_escape(name)}"><strong>{_escape(name)}</strong> {body}</li>')
    if not items:
        return ""
    return (
        '<section class="card card-usage" aria-labelledby="agent-usage-title">'
        '<h2 id="agent-usage-title">Usage of the agents</h2>'
        '<ul class="agent-usage">' + "".join(items) + "</ul></section>"
    )


def update_attributes(update):
    """What the Test button hands the confirmation dialog (`R-OG-79.2`)."""

    if update is None or not update.path:
        return ""
    return (f' data-client="{_escape(update.client)}" data-path="{_escape(update.path)}"'
            f' data-command="{_escape(" ".join(update.argv))}" data-note="{_escape(update.note)}"')


def update_lines(slug, update, record):
    """The card's sentence about updating its client, and the last update's result."""

    lines = []
    if update is not None and update.note:
        lines.append(f'<p class="update-note">{_escape(update.note)}</p>')
    if record:
        busy = " data-update-busy" if record["state"] == "running" else ""
        lines.append(f'<p class="update-result" role="status" data-update-result="{_escape(slug)}"'
                     f'{busy}>{_escape(record["result"])}</p>')
    return lines


def usage_block(card, service, update=None, record=None):
    """One card's usage half: the CLI version, the notices, a gauge per window (`R-OG-36`).

    `R-OG-12.4` wants the percentage, its reset, the source and the time. The
    notices of the report (the sign-in warning, `R-OG-36.3`) are text. An exhausted
    window prints its refusal date instead of a gauge, and a provider with no reading
    prints the reason and draws nothing (`R-OG-17.3`).
    """

    usage = card["usage"]
    # One container per card: the script redraws it when a reading arrives, so the
    # card shows the new windows without a second reload (`R-OG-39.2`). `R-OG-52.6`: the
    # bars come first; the CLI version, the source and the notices the CLI printed are
    # collapsed in one `<details>` after them.
    lines = [f'<div class="usage-windows" data-usage-windows="{_escape(card["id"])}">']
    for window in usage["windows"]:
        lines.append(usage_window_line(window))
    if not usage["windows"]:
        # `R-OG-89.1`: the sentence the Launch page prints for the same reading.
        lines.append(f'<p class="usage-none" data-usage-sentence>{_escape(card["usage_state"]["text"])}</p>')
    else:
        lines.append(f'<p class="usage-age" data-usage-sentence>{_escape(usage["age_text"])}.</p>')
    notes = [f'<p class="cli-version">CLI version {_escape(usage["cli_version"])}.</p>']
    if usage["windows"]:
        notes.append(
            f'<p class="usage-source">Read from {_escape(usage["source"])} '
            f'at {time_cell(usage["read_at"])}.</p>'
        )
    for notice in usage["notices"]:
        notes.append(f'<p class="usage-notice">{_escape(notice)}</p>')
    listed = card["catalogue"]
    models = listed["models"] if listed else []
    if usage["windows"] or usage["notices"] or models:
        lines.append(
            '<details class="usage-notes"><summary>Details of the report</summary>'
            + "".join(notes) + model_report(listed) + "</details>"
        )
    else:
        # Nothing to collapse: the version stands alone, so the card adds no control.
        lines.extend(notes)
    lines.append("</div>")
    estimate = card["estimate"]
    if estimate is not None:
        lines.append(
            '<p class="estimate">'
            f'{_escape(estimate["tokens_used"])} tokens used in the current window, '
            f'estimate {_escape(estimate["estimate"])} {views_json.ESTIMATE_PHRASE}, '
            f'{_escape(estimate["runs"])} runs behind it '
            f'({_escape(estimate["label"])}; {_escape(estimate["source"])}).</p>'
        )
    lines.append(
        '<p class="test">'
        + action_control("test", card["id"], "Test", service, detail=update_attributes(update))
        + '<span class="test-count" role="status" data-count-for="'
        + _escape(card["id"])
        + '">' + _escape(model_count(card["id"], models)) + '</span></p>'
    )
    lines.extend(update_lines(card["id"], update, record))
    # `S1-50`: the load-time read's own outcome. The page loads the stored reading
    # above and the script fills this slot from the read it starts, so a person
    # sees the time of the reading and the source that answered without a click.
    lines.append(
        '<p class="usage-state" data-usage-for="' + _escape(card["id"]) + '"></p>'
    )
    return "\n".join(lines)


def model_count(slug, models):
    """What the card says beside "Test" (`R-OG-78.4`), or nothing without a stored list."""

    if not models:
        return ""
    note = " No agent of this console uses this list." if slug in bridge.NO_AGENT_PROVIDERS else ""
    return f" {len(models)} models detected.{note}"


def model_report(listed):
    """The stored models of one card, inside "Details of the report" (`R-OG-78.3`, `78.4`)."""

    if not listed or not listed["models"]:
        return ""
    items = "".join(
        f'<li>{_escape(name)}{" (recommended)" if name in listed["recommended"] else ""}</li>'
        for name in listed["models"])
    return (
        f'<div class="model-report" data-models-list><p>Models from {_escape(listed["source"])}, '
        f'read {time_cell(listed["read_at"])}.</p><ul>{items}</ul></div>'
    )


def mode_control(card, service):
    """One card's authentication mode: a `<select>` that acts, or a disabled one.

    `R-OG-12.2` makes the mode a choice of the operator, so it is a control with
    an effect (`R-OG-22.1`) rather than a sentence: the choice travels to the
    write service, which records it in the console's own sidecar. A card whose CLI
    takes no key - the Codex CLI - renders its one mode and the reason the choice
    is closed, so the same surface never offers a mode the provider cannot have.
    """

    state, reason = service
    slug = card["id"]
    label = f'mode-{slug}'
    options = []
    for value, text in (("subscription", "Subscription"), ("api_key", "API key")):
        selected = " selected" if card["auth"] == value else ""
        options.append(f'<option value="{value}"{selected}>{text}</option>')
    closed = card["subscription_only"]
    if closed:
        options = ['<option value="subscription" selected>Subscription</option>']
    disabled = " disabled" if closed or state != SERVICE_AVAILABLE else ""
    note = ""
    if closed:
        note = (
            f'<span class="reason">Disabled: {_escape(bridge.REFUSAL_SUBSCRIPTION_ONLY)}'
            "</span>"
        )
    elif state != SERVICE_AVAILABLE:
        note = f'<span class="reason">Disabled: {_escape(reason)}</span>'
    return (
        f'<p class="mode-choice"><label for="{_escape(label)}">Authentication mode</label> '
        f'<select id="{_escape(label)}" class="action" data-action="mode"'
        f' data-scope="provider" data-name="{_escape(slug)}"'
        f' data-mode="{_escape(card["auth"])}"'
        f' data-route="{_escape(action_route("mode", slug))}"{disabled}>'
        + "".join(options)
        + "</select>"
        + note
        + f'<span class="mode-result" data-mode-for="{_escape(slug)}"></span></p>'
    )


def provider_updates(root):
    """``{slug: (what an update would run, the last update's record)}``; no child is started."""

    return {slug: (bridge.client_update(slug), bridge.read_update(root, slug))
            for slug in bridge.PROVIDERS}


def plan_line(card):
    """`R-OG-78.6`, `R-OG-96.4`: Vibe's plan and pay-as-you-go state, beside its authentication mode."""

    if card["id"] != "mistral":
        return ""
    return (f'<p class="plan" data-plan-for="mistral">{_escape(views_json.usage_line(card["usage"], card=True))}.</p>')


def render_providers_page(snapshot, readings, authority, verdict, service=None,
                          choices=None, catalogues=None, updates=None):
    """Seven cards, no key character, and a measured usage block (`R-OG-12`, `13.5`).

    The five `not in this build` rows v2.4.0 carried are retired (`S1-46`): each of
    those clauses now renders a value it measured or a control disabled with its
    reason. The service state is measured once, so every control on the page
    agrees with every other.

    Every control on a card acts (`R-OG-22.1`): "Use this provider" selects it for
    this console, the mode choice records the card's authentication mode, "Test"
    counts the models and the page's one "Read usage" reads every provider's limits -
    each through the write service, each behind one confirmation, each with its outcome on the
    page. A control that cannot act is disabled with its reason in text, and the
    page carries the one dialog those actions open (`R-OG-22.2`).
    """

    service = SERVICE_DISABLED if service is None else service
    report = views_json.providers(snapshot, readings, choices, catalogues)
    cards = []
    for card in report["providers"]:
        key_area = ""
        if card["key_field"]:
            key_area = (
                '<p class="key-area">Key: '
                f'<span class="key-mask">{_escape(card["key_mask"])}</span>. '
                "The key stays on this machine and is never re-displayed.</p>"
                f'<p class="key-command">{_escape(card["host_command"])}</p>'
            )
        sign_in = (
            f'<p class="sign-in">{_escape(card["sign_in"])}</p>'
            if card["sign_in"] and not card["connected"] else ""
        )
        chosen = " (selected for this console)" if card["selected"] else ""
        if not card["installed"]:
            # `R-OG-58.3`: a provider that is not installed shows how to install it and no
            # control: no use, no authentication, no key, no test and no usage to read.
            cards.append(
                f'<article class="card not-installed" data-provider="{_escape(card["id"])}">'
                f'<h3>{_escape(card["label"])}</h3>'
                f'<p>State <span class="chip" data-status="idle">{_escape(card["state"])}</span>.</p>'
                f'<p class="reason">Not installed: looked in {_escape(card["looked"])}. '
                f'To install it: {_escape(card["install"])}</p>'
                f'<p class="usage-none" data-usage-sentence>{_escape(card["usage_state"]["text"])}</p></article>'
            )
            continue
        in_use = (' <span class="chip in-use" data-status="passed" data-in-use>In use</span>'
                  if card["selected"] else "")
        cards.append(
            f'<article class="card" data-provider="{_escape(card["id"])}">'
            f'<h3>{_escape(card["label"])}{in_use}</h3>'
            f'<p>State <span class="chip" data-status="passed">'
            f'{_escape(card["state"])}</span>, version {_escape(card["version"])}{chosen}.</p>'
            f'<p>Authentication: {_escape(card["auth"])}.</p>'
            + plan_line(card)
            + action_control("use", card["id"], "Use this provider", service)
            + mode_control(card, service)
            + f"{key_area}{sign_in}"
            f"{usage_block(card, service, *(updates or {}).get(card['id'], (None, None)))}"
            '<p class="selected-provider" data-selected-for="'
            f'{_escape(card["id"])}"></p>'
            "</article>"
        )
    body = (
        '<section class="card card-usage-all" aria-labelledby="providers-title">'
        f'<h2 id="providers-title">Providers ({report["count"]})</h2>'
        '<p class="lede">Local to this machine: subscriptions and keys are never shared '
        "with a project.</p>"
        '<p class="usage-all card-action">'
        + action_control("usage", "all", "Read usage", service, scope="providers")
        + '<span class="usage-all-state" data-usage-all></span></p></section>'
        '<div class="card-grid">'
        + "\n".join(cards)
        + "</div>"
        + dialog_block(update=True)
    )
    return render_document(_template(), "/providers", body, footer(aside_verdict(authority, verdict)))


def ollama_gate(service, card):
    """The state the card's model controls render from (`R-OG-35.3`, `R-OG-13.5`).

    Two independent limbs: the write service (`service_state`) and the Ollama that
    answers on loopback (the card's ``enabled``). Both must hold for a control to
    act; when both fail the write service's reason is the one shown, so the
    sentence of `R-OG-13.5` still holds.
    """

    state, reason = service
    if state != SERVICE_AVAILABLE:
        return service
    if not card["enabled"]:
        return (SERVICE_UNAVAILABLE, card["reason"])
    return service


def render_ollama_page(snapshot, measured, authority, verdict, service=None, probe=None):
    """The local model card: state, address, models and their actions (`13`, `35`).

    ``probe`` is the reply the console got from the Ollama on loopback for this
    load (`R-OG-35.1`), ``None`` when it did not answer. Each model carries its
    size and quantization as Ollama reported them, and the verdict a Measure got
    (`not measured` before). Measure, Download and Uninstall are enabled while
    Ollama answers and the write service acts; each is otherwise disabled with its
    reason in text (`R-OG-35.3`). Stop stays disabled with its reason (`R-OG-14.5`).
    """

    service = SERVICE_DISABLED if service is None else service
    card = views_json.ollama(snapshot, measured, probe)
    gate = ollama_gate(service, card)
    # `R-OG-60.3`: the header's Ollama item is the page's own state, not the recorded count.
    shell = dict(SHELL.get() or {})
    shell["ollama_state"] = "Enabled" if card["enabled"] else "Disabled"
    token = SHELL.set(shell)
    try:
        return _render_ollama(card, gate, authority, verdict)
    finally:
        SHELL.reset(token)


#: The first choice of a role's model list: the role keeps the pair of its step.
ROLE_BLANK = "the step's model"


def model_options(choices, selected, blank=None, recommended=(), verdicts=None, barred=False):
    """The options of one model drop-down, ``selected`` chosen (`R-OG-67.3`).

    A model of ``recommended`` reads ``(recommended)`` and a local model of ``verdicts``
    reads its verdict (`R-OG-75.3`); its value stays the bare name. In a ``barred`` picker,
    one that fills a run, a model judged `Discussions only` is disabled (`R-OG-75.4`).
    """

    if blank is None and not choices:
        blank = "chosen by the agent"
    first = "" if blank is None else f'<option value="">{_escape(blank)}</option>'
    verdicts = verdicts or {}

    def option(model):
        verdict = verdicts.get(model)
        return (
            f'<option value="{_escape(model)}"'
            + (f' data-verdict="{_escape(verdict)}"' if verdict else "")
            + (" disabled" if barred and verdict == views_json.VERDICT_DISCUSSION else "")
            + (" selected" if model == selected else "")
            + f">{_escape(model)}"
            + (" (recommended)" if model in recommended else "")
            + (f" \u2014 {_escape(verdict)}" if verdict else "")
            + "</option>"
        )

    return first + "".join(option(model) for model in choices)


def local_verdicts_of(root, kind, choices):
    """The verdicts a picker of agent ``kind`` shows: none but the local model's."""

    return views_json.local_verdicts(root, choices) if kind == "ollama" and root else {}


def model_warning(field, selected, verdicts):
    """The line under the model field ``field``: the warning of `tools only` (`R-OG-75.3`)."""

    warning = verdicts.get(selected) if verdicts else None
    text = warning if warning == views_json.VERDICT_TOOLS else ""
    return f'<p class="reason" role="status" data-warning-for="{_escape(field)}">{_escape(text)}</p>'


def recommended_of(catalogue):
    """The recommended names of one catalogue projection, none without a list."""

    return (catalogue or {}).get("recommended", ())


def percent_decoded(value):
    """``value`` with its `%XX` escapes read as UTF-8 (no `urllib` under `orchestration/`)."""

    return re.sub(
        r"(?:%[0-9A-Fa-f]{2})+",
        lambda found: bytes.fromhex(found.group(0).replace("%", "")).decode("utf-8", "replace"),
        value,
    )


def pull_control(gate):
    """Download a model that is not installed yet, by the name typed (`R-OG-60.3`)."""

    state, reason = gate
    disabled = "" if state == SERVICE_AVAILABLE else " disabled"
    note = "" if state == SERVICE_AVAILABLE else f'<span class="reason">Disabled: {_escape(reason)}</span>'
    return (
        '<p><label for="model-pull-name">Download a model that is not installed</label> '
        '<input type="text" id="model-pull-name" placeholder="name:tag" maxlength="200"> '
        '<button type="button" class="action" data-action="download" data-scope="model"'
        ' data-name="" data-name-from="model-pull-name"'
        f' data-route="{_escape(action_route("download", "{name}", "model"))}"{disabled}>'
        f"Download</button>{note}</p>"
    )


def _model_note(model):
    """The line under a verdict while an action runs or after it failed."""

    if not model.get("activity"):
        return ""
    busy = " data-model-busy" if model["busy"] else ""
    return f'<span class="reason" role="status"{busy}>{_escape(model["activity"])}</span>'


#: The chip of each verdict: the word says it, the colour only repeats it.
_VERDICT_CHIPS = {views_json.VERDICT_STEP: "passed", views_json.VERDICT_TOOLS: "waiting"}


def _render_ollama(card, gate, authority, verdict):
    rows = []
    for model in card["models"]:
        # `R-OG-60.3`: a model Ollama reports is installed, so it offers no Download; one
        # recorded earlier and not reported on this load keeps the control.
        controls = " ".join(part for part in (
            action_control("measure", model["name"], "Measure", gate, scope="model"),
            None if card["enabled"] else action_control(
                "download", model["name"], "Download", gate, model["size"], scope="model"),
            action_control("uninstall", model["name"], "Uninstall", gate, scope="model",
                           destructive=True),
        ) if part)
        rows.append(
            "<tr>"
            f'<td data-label="Model">{_escape(model["name"])}</td>'
            f'<td data-label="Size">{_escape(model["size"])}</td>'
            f'<td data-label="Quantization">{_escape(model["quantization"])}</td>'
            f'<td data-label="Verdict"><span class="chip" data-status="'
            f'{_VERDICT_CHIPS.get(model["verdict"], "idle")}">{_escape(model["verdict"])}</span>'
            f"{_model_note(model)}</td>"
            f'<td class="model-actions" data-label="Actions">{controls}</td>'
            "</tr>"
        )
    enabled = "Enabled" if card["enabled"] else "Disabled"
    reason = (
        "" if card["enabled"]
        else f'<p class="reason">Disabled: {_escape(card["reason"])}</p>'
        + ('<p class="reason">The rows are the models recorded before; Ollama did not '
           "report them on this load.</p>" if rows else "")
    )
    body = (
        f"<h2>Ollama ({_escape(enabled)})</h2>"
        '<p class="lede"><span class="chip" data-status="idle">local inference</span> '
        "These models run on this machine, through Ollama on loopback. The providers on the "
        "Providers page are cloud services: their models run elsewhere and their usage is "
        "read from their CLIs.</p>"
        + reason
        + f"<p>Ollama version {_escape(card['version'])}.</p>"
        f"<p>Image {_escape(card['image'])}, GPU {_escape(card['gpu'])}.</p>"
        f'<p class="usage-none" data-usage-sentence data-agent-usage="ollama">Usage: '
        f'{_escape(views_json.usage_state("ollama", {}, ollama=card)["text"])}</p>'
        f'<p>OpenAI-compatible API at <span class="api">{_escape(card["api"])}</span> '
        "on loopback only: Ollama has no authentication.</p>"
        '<p><button type="button" data-action="stop" data-scope="model" '
        f'data-name="ollama" data-route="{_escape(action_route("stop", "ollama", "model"))}"'
        ' disabled>Stop</button>'
        '<span class="reason">Disabled: stopping the local model needs a live '
        "container, which this build does not manage; the models are kept.</span></p>"
        '<h2>Models</h2>\n<table class="models">\n<thead>\n<tr>'
        '<th scope="col">Model</th><th scope="col">Size</th>'
        '<th scope="col">Quantization</th>'
        '<th scope="col">Verdict</th><th scope="col">Actions</th>'
        "</tr>\n</thead>\n<tbody>\n"
        + ("\n".join(rows) or '<tr><td colspan="5">No model reported.</td></tr>')
        + "\n</tbody>\n</table>"
        '<p class="note">Uninstall deletes the model from this machine; Measure and the '
        "other actions change nothing on disk.</p>"
        + pull_control(gate)
        + "".join(f"<p>{_escape(row['name'])} {_model_note(row)}</p>" for row in card["pending"])
        + '<p class="model-result" id="model-result"></p>'
        "<h2>Selection rule</h2>"
        "<p>Measure asks the model for a native tool call, then runs one short turn that reads "
        "a file. A model judged Discussions only makes no tool call and cannot be selected for "
        "a run. A model judged tools only, or not measured, can be selected. Consult accepts "
        "every installed model.</p>"
        f"<p>Selectable for a run: {_escape(', '.join(card['selectable']) or 'none')}.</p>"
        + dialog_block()
    )
    return render_document(_template(), "/ollama", body, footer(aside_verdict(authority, verdict)))


def pin_banner(authority_file):
    """The static pin banner, and nothing when the pin still holds (`R-OG-7.4`)."""

    text = views_json.pin_banner(authority_file)
    if not text:
        return ""
    return f'<p class="pin" role="status">{_escape(text)}</p>'


def aside_verdict(authority, verdict):
    return f"<p>Store verdict {_escape(verdict)}, bound to {_escape(authority)}.</p>"


#: The release version the footer shows (`R-OG-66`), read once at start-up like the page files.
VERSION_UNKNOWN = "Version unknown"
_VERSION = {"text": None}


def read_version(workspace=None):
    """``Version vX.Y.Z`` from the first row of the version table, else ``Version unknown``."""

    try:
        found = delivery.spec_release(REPO_ROOT if workspace is None else workspace)
    except (OSError, ValueError):
        found = None
    return f"Version {found}" if found else VERSION_UNKNOWN


def version_text():
    if _VERSION["text"] is None:
        _VERSION["text"] = read_version()
    return _VERSION["text"]


#: The declared flow, read once at start-up from `docs/team-workflow.md` (`R-OG-63.2`). A document
#: that cannot be read leaves ``flow`` empty and ``error`` as the one sentence the page shows.
FLOW = {"flow": None, "error": None}


def load_flow(workspace):
    try:
        FLOW["flow"], FLOW["error"] = flowmap.load(workspace), None
    except WorkflowError as exc:
        FLOW["flow"], FLOW["error"] = None, str(exc)


FLOW_DECLARED = (
    "This is the declared flow, read from the table in docs/team-workflow.md. It is not a record "
    "of who talked in a run."
)
#: One shape per kind of link, drawn beside its colour (`R-OG-63.3`): a word, a dash pattern and an end.
KIND_DRAW = {
    "consults": {"dash": "7 4", "end": "circle"},
    "assigns": {"dash": "", "end": "arrow"},
    "answers": {"dash": "2 4", "end": "arrow"},
    "approves": {"dash": "", "end": "tick"},
    "rejects back": {"dash": "10 3 2 3", "end": "cross"},
}
MAP_ROW_HEIGHT = 30
MAP_LEFT = 150
MAP_TOP = 44
MAP_LANE = 22


#: What `R-OG-64.2` draws over a declared link, by shape as well as by word: a ring at the start of a
#: link that was used, a square at the start of a link used and not declared, and a faded link
#: (nothing added) for one declared and not used.
OVERLAY_MARK = {
    "used": '<circle class="ring" cx="{x}" cy="{y}" r="7"/>',
    "undeclared": '<rect class="box" x="{x}" y="{y}" width="12" height="12" transform="translate(-6 -6)"/>',
    "unreported": '<circle cx="{x}" cy="{y}" r="6" fill="none" stroke="currentColor" stroke-dasharray="2 3"/>',
}
OVERLAY_WORDS = {
    "used": "declared and used",
    "unused": "declared, not used",
    "undeclared": "used, not declared",
    "unreported": "declared, not reported for this run",
}
#: `R-OG-64.5`: why a link of a run that reports no delegation is neither used nor unused.
UNREPORTED_REASON = "This run does not say who was consulted, so this link is neither used nor unused."
NO_RUN_SENTENCE = ("No run is chosen, so this map is the declared flow and nothing more: it says "
                   "nothing about who talked in any run.")
SENTENCE_RECORDED = "Recorded while this run ran: {n} delegation{s}."
SENTENCE_TRANSCRIPT = ("Read from the transcript: this run predates the record of delegations, so "
                       "{n} delegation{s} {were} read back from its transcripts.")
SENTENCE_NONE_REPORTED = ("The agent of this run reported no delegation. That is what it reported, "
                          "not proof that nobody was consulted.")
SENTENCE_NO_SOURCE = ("This run predates the record of delegations and its transcripts are no longer "
                      "present, so the map cannot say who was consulted.")
SENTENCE_NO_REPORT_KIND = ("The agent of this run ({kind}) does not report delegations, so the map "
                           "cannot say who was consulted.")


def _is_helper_record(record):
    """Whether a delegation record is a generic helper, not one of the twelve roles (`R-OG-82.4`).

    Helpers appear in the analysis table and the omission table but never as a
    map role row and never count as a role delegation for R-OG-77.
    """

    return record.get("target") in (delegations.HELPER, delegations.UNIDENTIFIED)


def overlay_flow(flow, records, omissions=None, reported=True):
    """The declared flow with a recorded run laid over it (`R-OG-64.2`).

    Returns ``(flow, classes, counts, reasons)``: ``flow`` is a copy that also holds one row per
    link that was used and not declared; ``classes`` maps a row number to ``used``, ``unused`` or
    ``undeclared``; ``counts`` maps a row number to how many records it matched; ``reasons`` maps a
    row number to :func:`explain_difference`'s own sentence for that marking (`R-OG-70.4`), read
    from the first record that matched it, chronologically (`delegations.rows`' own `ORDER BY id`)
    - the same single source of truth the 2D map, the 3D player and the analysis section each read.
    Helper records (`R-OG-82.4`) are skipped: they never appear as a map role row and never
    count as a role delegation, so a run whose only delegation is a helper overlays nothing.
    ``omissions`` is :func:`explain_omissions`' result: an omitted link takes its sentence.
    With ``reported`` false the run says nothing of its delegations, so a declared link is
    ``unreported``, never ``unused`` (`R-OG-64.5`).
    """

    out = {"phases": list(flow["phases"]), "roles": list(flow["roles"]), "rows": [dict(r) for r in flow["rows"]]}
    declared = {(r["phase"], r["from"], r["to"]): r["n"] for r in out["rows"]}
    classes, counts, reasons, extra = {}, {}, {}, {}
    for record in records:
        if _is_helper_record(record):
            continue  # `R-OG-82.4`: a helper is not a map role row
        key = (record["phase"], record["delegator"], record["target"])
        if key in declared:
            number = declared[key]
            classes[number] = "used"
        else:
            if key not in extra:
                for end in (key[1], key[2]):
                    if end not in out["roles"]:
                        out["roles"].append(end)
                if key[0] not in out["phases"]:
                    out["phases"].append(key[0])
                number = len(out["rows"]) + 1
                out["rows"].append({"n": number, "phase": key[0], "from": key[1], "to": key[2],
                                    "kind": "assigns", "source": "recorded in this run"})
                extra[key] = number
                classes[number] = "undeclared"
            number = extra[key]
        counts[number] = counts.get(number, 0) + 1
        reasons.setdefault(
            number, explain_difference(classes[number], record.get("outcome"), record.get("source")))
    for row in out["rows"]:
        classes.setdefault(row["n"], "unused" if reported else "unreported")
        reasons.setdefault(row["n"], explain_difference("unused") if reported else UNREPORTED_REASON)
    for number, omission in (omissions or {}).get("links", {}).items():
        reasons[number] = omission["why"]
    return out, classes, counts, reasons


#: `R-OG-70`: one fixed sentence per marking that names a delegation, read at render time - never
#: stored. `"used"`/`"undeclared"` each pair with one of `delegations.OUTCOMES`; the sentences of an
#: omission are :func:`explain_omissions`' (`R-OG-77`).
DIFFERENCE_SENTENCES = {
    ("used", "answered"): (
        "This link is declared, and the delegation it describes happened and was answered."
    ),
    ("used", "failed"): (
        "This link is declared, and the delegation it describes happened but failed."
    ),
    ("used", "never answered"): (
        "This link is declared, and the delegation it describes started but never answered."
    ),
    ("undeclared", "answered"): (
        "This delegation happened and was answered, but the flow table does not declare this link."
    ),
    ("undeclared", "failed"): (
        "This delegation happened and failed, but the flow table does not declare this link."
    ),
    ("undeclared", "never answered"): (
        "This delegation started and never answered, and the flow table does not declare this "
        "link either."
    ),
}
#: `R-OG-70.2`: the one sentence a marking resolves to when its outcome or source give nothing to
#: reason from - never blank, never one of `DIFFERENCE_SENTENCES`.
NO_RECORDED_REASON = (
    "No recorded reason: this run's own records give nothing to read this difference from."
)
#: The delegation record's own `source` values (`delegations.py`'s `SCHEMA` CHECK), named here so
#: `explain_difference` can tell a usable source from a missing or malformed one without a second
#: literal copy of the constraint.
DELEGATION_SOURCES = ("recorded", "transcript")


def explain_difference(classification, outcome=None, source=None):
    """One fixed sentence for one `overlay_flow` marking (`R-OG-70`).

    `classification` is `overlay_flow`'s own `"used"`, `"unused"` or `"undeclared"`; `outcome` and
    `source` are the matching delegation's own fields (`delegations.OUTCOMES`,
    :data:`DELEGATION_SOURCES`). An `"unused"` link names no delegation: its reason is
    :func:`explain_omissions`' (`R-OG-77`), and without the run's records it is the last case. Every call with the same arguments returns the same literal sentence: this
    is the one place the 2D map, the 3D player and the run analysis section (`R-OG-68`) each read
    it from, so none of them can drift from the others (`R-OG-70.4`). No field or column is read or
    written beyond what `overlay_flow` and `delegations.rows` already carry (`R-OG-70.3`).
    """

    if classification in ("used", "undeclared") and outcome in delegations.OUTCOMES and (
        source in DELEGATION_SOURCES
    ):
        return DIFFERENCE_SENTENCES[(classification, outcome)]
    return NO_RECORDED_REASON


#: The phases that are console steps the console records delegations for (`R-OG-77.2`).
DELEGATING_STEPS = tuple(name for name in views_json.AGENT_STEP_ORDER if name != "approval")
#: A link of these kinds goes back to the delegator: the role asked is the one it leaves from.
REPLY_KINDS = ("answers", "approves", "rejects back")
#: The most of a quoted "no impact" line that a sentence carries.
QUOTE_LIMIT = 500
NOTHING_LEFT_OUT = "Nothing was left out."
EVIDENCE_GONE = "evidence no longer present"


def _instant(text):
    try:
        return datetime.fromisoformat(str(text).replace("Z", "+00:00"))
    except ValueError:
        return None


def _before(first, second):
    """Whether the time ``first`` is earlier than ``second``; false when either cannot be read."""

    first, second = _instant(first), _instant(second)
    try:
        return first is not None and second is not None and first < second
    except TypeError:  # one carries a zone and the other none
        return False


def _attempt_evidence(run_id, step, attempt, detail=""):
    """The evidence that is one attempt of one step, or the step itself when it has none."""

    base = f"/runs/{run_id}/steps/{step}"
    number = None if attempt is None else attempt["id"]
    return {
        "step": step, "attempt": number, "file": None, "line": None,
        "href": base if number is None else f"{base}?attempt={number}",
        "label": f"Step {step}, no attempt" if number is None else f"Attempt {number} of {step}",
        "detail": detail,
    }


def _no_evidence(label):
    return {"step": None, "attempt": None, "file": None, "line": None, "href": None,
            "label": label, "detail": ""}


def _no_impact_line(files, role):
    """``(name, number, line)`` of the first line holding the role id and "no impact", or ``None``."""

    word = re.compile(rf"(?<![A-Za-z0-9_-]){re.escape(role)}(?![A-Za-z0-9_-])")
    for name in ("decisions", "plan"):
        for number, line in enumerate(files[name][1], 1):
            if "no impact" in line.lower() and word.search(line):
                return name, number, line.strip()
    return None


def explain_omissions(store, root, workspace, run_id, flow, records):
    """Why each step and link of one run was left out (`R-OG-77`), for every surface.

    Returns ``{"links": {row number: omission}, "steps": [omission]}``. An omission is the
    ``item``, its ``phase``, the sentence ``why`` and the ``evidence`` (step, attempt, file,
    line, link). The 2D map, its list, the 3D view and the run analysis all read this one result.

    Args:
        store: the read-only store.
        root: the console's state directory.
        workspace: the console's own checkout, used when the run names no project.
        run_id: the run.
        flow: the declared flow.
        records: the run's delegations, recorded or read from its transcripts.
    """

    # `R-OG-82.4`: a helper never counts as a role delegation for R-OG-77.
    records = [r for r in records if not _is_helper_record(r)]
    run = store.run(run_id)
    state, current = views.run_state(store, run_id)
    steps = {row["name"]: row for row in store.steps(run_id)}
    history = {name: [dict(row) for row in store.history(run_id, name)] for name in steps}
    project = Path((run["project"] if "project" in run.keys() else None) or workspace)
    dev = "phase" in run.keys() and run["phase"] == "dev"
    files = ({name: views_json.evidence_lines(project, run_id, name)
              for name in views_json.EVIDENCE_FILES} if dev else {})
    # The plan step writes the plan file, so its absence after that step passed is a lost file.
    plan_gone = bool(dev and files["plan"][0] == "missing"
                     and "plan" in steps and steps["plan"]["status"] == "passed")
    first_recorded = store.first_delegation()

    def unreached(name):
        step = steps.get(name)
        if step is None or history[name] or step["status"] == "passed":
            return False
        return not (current is not None and current["name"] == name
                    and state in ("running", "awaiting approval"))

    def latest(name):
        attempts = history.get(name)
        return attempts[-1] if attempts else None

    def never_reached(name):
        where = current["name"] if current is not None else name
        if state == "failed":
            verb = "failed"
        elif state in ("stopped", "needs inspection", "pending", "awaiting approval"):
            verb = "stopped"
        else:
            verb = "is still running"
        return (f"The step {name} was never reached: the run {verb} at {where}.",
                _attempt_evidence(run_id, where, latest(where)))

    def has_transcript(name):
        for attempt in history[name]:
            try:
                if store.transcript_path(run_id, name, attempt["id"]).is_file():
                    return True
            except WorkflowError:
                return True  # present but refused: it cannot be said that none exists
        if name != "implement" or not views_json._safe_component(str(run_id)):
            return False
        return any(Path(root, "transcripts", run_id).glob("implement-*/*.jsonl"))

    def reason(row):
        phase = row["phase"]
        role = row["from"] if row["kind"] in REPLY_KINDS else row["to"]
        if phase not in DELEGATING_STEPS:
            return (f"The phase {phase} is not a console step: the console records no "
                    "delegation for it.", _no_evidence("Not a console step"))
        step = steps.get(phase)
        if unreached(phase):
            return never_reached(phase)
        attempt = latest(phase) if step is not None else None
        in_phase = [r for r in records if r["phase"] == phase]
        link = [r for r in in_phase
                if (r["delegator"], r["target"]) == (row["from"], row["to"])]
        asked = [r for r in in_phase if r["target"] == role]
        related = link or asked
        if related and all(r["outcome"] != "answered" for r in related):
            last = related[-1]
            made = [a for a in history.get(phase, ())
                    if not _before(last["started"], a["started"])]
            evidence = _attempt_evidence(run_id, phase, made[-1] if made else attempt)
            if last["outcome"] == "failed":
                return f"The delegation to {role} was made but failed (failed).", evidence
            return f"The delegation to {role} was made but never answered.", evidence
        if dev:
            found = _no_impact_line(files, role)
            if found:
                name, number, line = found
                if len(line) > QUOTE_LIMIT:
                    line = line[:QUOTE_LIMIT] + "..."
                path = views_json.EVIDENCE_FILES[name].format(run_id)
                return (f'Phase dev: {role} was not consulted: "{line}".', {
                    "step": phase, "attempt": None if attempt is None else attempt["id"],
                    "file": path, "line": number,
                    "href": f"/runs/{run_id}/evidence/{name}#L{number}",
                    "label": f"Line {number} of {path}",
                    "detail": f"step {phase}" + ("" if attempt is None
                                                 else f", attempt {attempt['id']}"),
                })
        evidence = _attempt_evidence(run_id, phase, attempt)
        if plan_gone:
            path = views_json.EVIDENCE_FILES["plan"].format(run_id)
            evidence = dict(_no_evidence(f"{path}: {EVIDENCE_GONE}"), step=phase,
                            attempt=evidence["attempt"], file=path)
        if step is None or attempt is None:
            return NO_RECORDED_REASON, evidence
        if (not records and first_recorded and not has_transcript(phase)
                and _before(attempt["started"], first_recorded)):
            return "Nothing was recorded for this attempt.", evidence
        agent = attempt.get("agent") or run["kind"]
        # `R-OG-77.2` case 5, amended by `R-OG-100`: only a kind outside the one declared
        # `REPORTING_KINDS` set (`R-OG-100.1`) gets the "does not report delegations" reading.
        if agent in AGENT_KINDS and agent not in delegations.REPORTING_KINDS:
            return f"The agent {agent} does not report delegations.", evidence
        if step["status"] == "passed" and not asked:
            if evidence["href"]:
                count = len(in_phase)
                evidence["detail"] = (f"{count} delegation{'' if count == 1 else 's'} reported "
                                      f"in this step, none to {role}")
            return f"The step {phase} passed with no delegation reported.", evidence
        return NO_RECORDED_REASON, evidence

    declared = {(r["phase"], r["from"], r["to"]) for r in flow["rows"]}
    links = {}
    for row in flow["rows"]:
        mine = [r for r in records
                if (r["phase"], r["delegator"], r["target"]) == (row["phase"], row["from"], row["to"])]
        if any(r["outcome"] == "answered" for r in mine):
            continue
        why, evidence = reason(row)
        links[row["n"]] = {
            "item": f'{row["from"]} {row["kind"]} {row["to"]}', "phase": row["phase"],
            "key": (row["phase"], row["from"], row["to"]), "why": why, "evidence": evidence,
            "failed": mine[-1]["outcome"] if mine else None,
        }
    assert all(links[n]["key"] in declared for n in links)
    left = []
    for name in steps:
        if unreached(name):
            why, evidence = never_reached(name)
            left.append({"item": f"step {name}", "phase": name, "why": why, "evidence": evidence})
    return {"links": links, "steps": left}


def evidence_markup(evidence):
    """One evidence cell: the descriptive link, or the words when there is nothing to open."""

    label = _escape(evidence["label"])
    if evidence["href"]:
        label = f'<a href="{_escape(evidence["href"])}">{label}</a>'
    return label + (f' <span class="evidence-detail">({_escape(evidence["detail"])})</span>'
                    if evidence["detail"] else "")


def omissions_table(omissions):
    """The table "Omitted links and steps" of the run analysis (`R-OG-77.1`)."""

    title = "<h3>Omitted links and steps</h3>"
    entries = omissions["steps"] + list(omissions["links"].values())
    if not entries:
        return title + f"<p>{NOTHING_LEFT_OUT}</p>"
    rows = "".join(
        f'<tr><td data-label="Item">{_escape(entry["item"])}</td>'
        f'<td data-label="Phase">{_escape(entry["phase"])}</td>'
        f'<td data-label="Why" data-field="omission-why">{_escape(entry["why"])}</td>'
        f'<td data-label="Evidence">{evidence_markup(entry["evidence"])}</td></tr>'
        for entry in entries)
    head = "".join(f'<th scope="col">{label}</th>' for label in ("Item", "Phase", "Why", "Evidence"))
    return (title + f'\n<table class="omissions">\n<thead>\n<tr>{head}</tr>\n</thead>\n<tbody>\n'
            + rows + "\n</tbody>\n</table>")


def run_timeline(store, root, workspace, run_id):
    """`GET /api/runs/{id}/timeline`: what ran when, from the recorded attempts and delegations (`R-OG-86.1`)."""

    run_overlay_record = run_overlay(store, root, run_id, flowmap.profile_ids(workspace))
    if run_overlay_record is None:
        raise views.WorkflowError(f"Unknown run {run_id}.")
    return timeline.build(store, run_id, run_overlay_record["records"])


#: What a status is drawn with: a shape and a word, never a colour alone (`R-OG-86.2`).
REPLAY_GLYPHS = {
    "running": '<polygon points="0,-6 9,0 0,6" class="glyph"/>',
    "passed": '<circle r="7" class="glyph"/><path d="M-3.5,0.5 L-1,3.5 L4,-3" class="mark"/>',
    "failed": '<rect x="-7" y="-7" width="14" height="14" class="glyph"/><path d="M-3.5,-3.5 L3.5,3.5 M3.5,-3.5 L-3.5,3.5" class="mark"/>',
    "omitted": '<circle r="7" class="glyph dashed"/><path d="M-3.5,0 L3.5,0" class="mark"/>',
    "uncertain": '<polygon points="0,-8 8,0 0,8 -8,0" class="glyph"/><text y="3.5" class="mark-text" text-anchor="middle">?</text>',
}
REPLAY_STATUS_WORDS = {"running": "running", "passed": "passed", "failed": "failed",
                       "omitted": "omitted", "uncertain": "uncertain"}
REPLAY_BOX = (132, 42, 14)  # width, height, gap


def _clock(seconds):
    seconds = max(0, int(round(seconds or 0)))
    return f"{seconds // 3600:d}:{seconds % 3600 // 60:02d}:{seconds % 60:02d}" if seconds >= 3600 else (
        f"{seconds // 60:02d}:{seconds % 60:02d}")


def _spans(items):
    return ";".join(f"{item['start']:.3f}-{max(item['end'], item['start'] + timeline.MINIMUM_SECONDS):.3f}"
                    for item in items)


def replay_node(x, y, ident, label, status, spans, step, role="", kind="delegation", note=""):
    width, height, _gap = REPLAY_BOX
    word = REPLAY_STATUS_WORDS.get(status, status)
    text = label if len(label) <= 17 else label[:16] + "\u2026"
    title = f"{label}: {word}" + (f", {note}" if note else "")
    return (
        f'<g class="rp-node st-{status} kind-{kind}" data-ev="{_escape(ident)}" data-spans="{spans}" '
        f'data-step="{_escape(step)}" data-role="{_escape(role)}" data-status="{status}" '
        f'transform="translate({x:.0f},{y:.0f})" tabindex="0" role="img" aria-label="{_escape(title)}">'
        f'<title>{_escape(title)}</title>'
        f'<rect class="body" width="{width}" height="{height}" rx="8"/>'
        f'<g class="shape" transform="translate(16,{height / 2:.0f})">{REPLAY_GLYPHS[status]}</g>'
        f'<text class="name" x="32" y="17">{_escape(text)}</text>'
        f'<text class="state" x="32" y="33">{_escape(word)}</text></g>')


def replay_svg(data):
    """The run as a vertical flow: steps in order, parallel branches side by side, a join after them (`R-OG-86.2`)."""

    width, height, gap = REPLAY_BOX
    pad, step_gap = 14, 26
    widest = max([1] + [group["size"] for step in data["steps"] for group in step["groups"]])
    total_width = pad * 2 + max(2, widest) * (width + gap) - gap
    middle = total_width / 2
    parts, y = [], pad
    previous_bottom = None
    for step in data["steps"]:
        head_x = middle - width / 2
        if previous_bottom is not None:
            parts.append(f'<path class="flow-link" d="M{middle:.0f},{previous_bottom:.0f} V{y:.0f}" marker-end="url(#rp-arrow)"/>')
        spans = _spans(step["attempts"]) if step["attempts"] else ""
        extra = f"{len(step['attempts'])} attempts" if len(step["attempts"]) > 1 else ""
        parts.append(replay_node(head_x, y, f"{step['name']}#step", step["name"], step["status"], spans,
                                 step["name"], kind="step", note=extra))
        bottom = y + height
        by_group = {}
        for event in step["events"]:
            by_group.setdefault(event["group"], []).append(event)
        for index in sorted(by_group):
            members = by_group[index]
            count = max(event["lane"] for event in members) + 1
            row_width = count * (width + gap) - gap
            left = middle - row_width / 2
            top = bottom + step_gap
            parts.append(f'<path class="flow-link" d="M{middle:.0f},{bottom:.0f} V{top - 10:.0f}"/>')
            if count > 1:
                parts.append(f'<path class="fork" d="M{left + width / 2:.0f},{top - 10:.0f} H{left + row_width - width / 2:.0f}"/>')
            for event in members:
                x = left + event["lane"] * (width + gap)
                if count > 1:
                    parts.append(f'<path class="flow-link" d="M{x + width / 2:.0f},{top - 10:.0f} V{top:.0f}"/>')
                parts.append(replay_node(x, top, event["id"], event["label"], event["status"], _spans([event]),
                                         step["name"], role=event["role"],
                                         note="in parallel" if event["parallel"] else "one after the other"))
            bottom = top + height
            if count > 1:
                join_y = bottom + 14
                for event in members:
                    x = left + event["lane"] * (width + gap) + width / 2
                    parts.append(f'<path class="flow-link" d="M{x:.0f},{bottom:.0f} V{join_y:.0f}"/>')
                parts.append(f'<path class="fork" d="M{left + width / 2:.0f},{join_y:.0f} H{left + row_width - width / 2:.0f}"/>')
                parts.append(f'<g class="join" transform="translate({middle:.0f},{join_y + 12:.0f})">'
                             f'<polygon points="0,-8 8,0 0,8 -8,0"/><title>join: {count} branches end here</title></g>')
                bottom = join_y + 20
        previous_bottom = bottom
        y = bottom + step_gap
    total_height = y - step_gap + pad
    return (
        f'<svg class="rp-flow" id="rp-flow" viewBox="0 0 {total_width:.0f} {total_height:.0f}" '
        f'width="{total_width:.0f}" height="{total_height:.0f}" role="group" aria-label="Flow of the run: steps in order, '
        f'branches that ran in parallel side by side">'
        '<defs><marker id="rp-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
        'orient="auto"><path d="M0,0 L10,5 L0,10 z" class="arrowhead"/></marker></defs>'
        + "".join(parts) + "</svg>")


def replay_list(data):
    """The same events as a table: authoritative beside the drawing (`R-OG-63.4`, `R-OG-69`)."""

    rows = []
    for step in data["steps"]:
        if not step["attempts"]:
            rows.append(
                f'<tr data-ev="{_escape(step["name"])}#step" data-spans="" data-status="omitted">'
                f'<td data-label="Step">{_escape(step["name"])}</td><td data-label="What">step</td>'
                '<td data-label="Mode">serial</td>'
                '<td data-label="Status">omitted</td>'
                '<td data-label="Start">not reached</td><td data-label="Duration">-</td></tr>')
        for attempt in step["attempts"]:
            rows.append(
                f'<tr data-ev="{_escape(step["name"])}#step" data-spans="{_spans([attempt])}" data-status="{attempt["status"]}">'
                f'<td data-label="Step">{_escape(step["name"])}</td><td data-label="What">{_escape(attempt["label"])}</td>'
                '<td data-label="Mode">serial</td>'
                f'<td data-label="Status">{attempt["status"]}</td>'
                f'<td data-label="Start">{_clock(attempt["start"])}</td>'
                f'<td data-label="Duration">{_escape(duration_text(attempt["end"] - attempt["start"]))}</td></tr>')
        for event in step["events"]:
            mode = f"parallel (group {event['group'] + 1}, branch {event['lane'] + 1})" if event["parallel"] else "serial"
            rows.append(
                f'<tr data-ev="{_escape(event["id"])}" data-spans="{_spans([event])}" data-status="{event["status"]}">'
                f'<td data-label="Step">{_escape(step["name"])}</td><td data-label="What">{_escape(event["label"])}</td>'
                f'<td data-label="Mode">{_escape(mode)}</td>'
                f'<td data-label="Status">{event["status"]}</td>'
                f'<td data-label="Start">{_clock(event["start"])}</td>'
                f'<td data-label="Duration">{_escape(duration_text(event["end"] - event["start"]))}</td></tr>')
    return ('<table class="rp-list" id="rp-list"><thead><tr><th scope="col">Step</th><th scope="col">What</th>'
            '<th scope="col">Mode</th><th scope="col">Status</th><th scope="col">Start</th>'
            '<th scope="col">Duration</th></tr></thead><tbody>' + "".join(rows) + "</tbody></table>")


def replay_legend():
    """Every status with its shape and word, and the two ways work runs (`R-OG-86.2`)."""

    def shape(status):
        return (f'<svg class="swatch st-{status}" viewBox="-10 -10 20 20" width="20" height="20" '
                f'aria-hidden="true">{REPLAY_GLYPHS[status]}</svg>')

    items = "".join(f'<li data-status="{status}">{shape(status)} <b>{status}</b></li>' for status in timeline.STATUSES)
    return (
        '<ul class="legend rp-legend" aria-label="Legend of the replay">' + items +
        '<li class="rp-mode"><svg class="swatch" viewBox="0 0 40 20" width="40" height="20" aria-hidden="true">'
        '<path class="flow-link" d="M20,0 V20"/></svg> <b>serial</b>, one after the other</li>'
        '<li class="rp-mode"><svg class="swatch" viewBox="0 0 40 20" width="40" height="20" aria-hidden="true">'
        '<path class="fork" d="M6,4 H34"/><path class="flow-link" d="M6,4 V20 M34,4 V20"/></svg> '
        '<b>parallel</b>, side by side, a join below</li></ul>')


def render_replay(data, run_id):
    """The replay panel of a chosen run: controls, flow, legend and list (`R-OG-86`)."""

    if data.get("empty") or not data["steps"]:
        return ('<section class="card card-replay" id="replay" aria-labelledby="replay-title">'
                '<h2 id="replay-title">Replay</h2><p>This run recorded no time to replay yet.</p></section>')
    duration = data["duration"]
    return (
        f'<section class="card card-replay" id="replay" aria-labelledby="replay-title" data-run="{_escape(run_id)}" '
        f'data-duration="{duration:.3f}" data-boundaries="{",".join(f"{b:.3f}" for b in data["boundaries"])}" '
        f'data-steps="{_escape(",".join(step["name"] for step in data["steps"]))}">'
        f'<h2 id="replay-title">Replay of run {_escape(run_id)}</h2>'
        '<p class="rp-note">Play walks the whole run in the order it ran: a step is lit while it runs, '
        'branches that ran together are lit together. At x1 the run plays in 30 seconds (or in real time '
        'when it is shorter); x4 and x16 are four and sixteen times faster. Times are recorded to the second.</p>'
        '<div class="rp-controls" role="group" aria-label="Replay controls">'
        '<button type="button" id="rp-back">Step back</button>'
        '<button type="button" id="rp-play" aria-pressed="false">Play</button>'
        '<button type="button" id="rp-forward">Step forward</button>'
        '<span class="rp-speeds" role="group" aria-label="Speed">'
        '<button type="button" class="rp-speed" data-speed="1" aria-pressed="true">x1</button>'
        '<button type="button" class="rp-speed" data-speed="4" aria-pressed="false">x4</button>'
        '<button type="button" class="rp-speed" data-speed="16" aria-pressed="false">x16</button></span>'
        f'<input type="range" id="rp-time" min="0" max="{max(1, int(round(duration * 10)))}" value="0" step="1" '
        'aria-label="Time in the run">'
        f'<output id="rp-elapsed" for="rp-time">{_clock(0)} / {_clock(duration)}</output></div>'
        '<p id="rp-now" class="rp-now" role="status" aria-live="polite">Press Play, or move the time bar.</p>'
        f'<div class="rp-scroll">{replay_svg(data)}</div>'
        + replay_legend() + '<h3>The same, as a list</h3>' + replay_list(data) + "</section>")


def run_overlay(store, root, run_id, roles):
    """What the map says of one run: the records, where they come from, and the sentence.

    The three cases the operator must be able to tell apart: records kept while the run ran, records
    read back from the transcripts of a run that predates them, and no records at all (the agent
    reported none, or nothing remains to read). An empty map never stands for nobody was consulted.
    """

    try:
        run = store.run(run_id)
    except WorkflowError:
        return None
    kind = run["kind"]
    found = store.delegations(run_id)
    source, present = "recorded", False
    if not found:
        directory = Path(root)

        def listing(identifier):
            base = directory / "transcripts" / identifier
            if not views_json._safe_component(identifier) or not base.is_dir():
                return []
            return [(step.name, path) for step in sorted(base.iterdir()) if step.is_dir()
                    for path in sorted(step.glob("*.jsonl"))]

        found, present = delegations.from_transcripts(
            directory, run_id, roles, lambda path: transcripts.read_transcript(path), listing)
        source = "transcript"
    count = len(found)
    plural = "" if count == 1 else "s"
    if count and source == "recorded":
        sentence = SENTENCE_RECORDED.format(n=count, s=plural)
    elif count:
        sentence = SENTENCE_TRANSCRIPT.format(n=count, s=plural, were="was" if count == 1 else "were")
    elif not present:
        sentence = SENTENCE_NO_SOURCE
    elif kind not in delegations.REPORTING_KINDS:
        # `R-OG-100.1`: the cascade reads the one declared set; only a kind outside it
        # gets the "does not report delegations" sentence.
        sentence = SENTENCE_NO_REPORT_KIND.format(kind=kind)
    else:
        sentence = SENTENCE_NONE_REPORTED
    outcomes = {}
    for item in found:
        outcomes[item["outcome"]] = outcomes.get(item["outcome"], 0) + 1
    models = {}
    for step in store.steps(run_id):
        label = views_json.choice_text(step["agent"], step["model"]) if step["name"] != "approval" else None
        if label and label != views_json.NOT_RECORDED:
            models[step["name"]] = label
    # `R-OG-70.5` / `R-OG-100.1`: the one flag site reads the one declared set. A kind outside
    # `REPORTING_KINDS` never reports; a reporting kind reports exactly what was recovered, so
    # with no record recovered at all (`R-OG-64.5` amended) the link stays `unreported`.
    reporting = kind in delegations.REPORTING_KINDS
    return {"id": run_id, "records": found, "source": source, "sentence": sentence,
            "reported": bool(count) or (reporting and present and count > 0),
            "outcomes": outcomes, "state": None, "models": models}


def map_run_picker(runs, chosen):
    options = '<option value="">No run: the declared flow</option>' + "".join(
        f'<option value="{_escape(run["id"])}"{" selected" if run["id"] == chosen else ""}>'
        f'{_escape(run["id"])} - {_escape(views_json.mask(run["request"] or "")[:50])}</option>'
        for run in runs)
    return ('<label for="map-run">Run</label> '
            f'<select id="map-run">{options}</select> ')


def map_geometry(flow):
    """Where each phase column and role row sits, computed from the flow and nothing else."""

    counts = {}
    for row in flow["rows"]:
        counts[row["phase"]] = counts.get(row["phase"], 0) + 1
    x, columns = MAP_LEFT, {}
    for phase in flow["phases"]:
        width = max(110, counts.get(phase, 0) * MAP_LANE + 24)
        columns[phase] = (x, width)
        x += width
    rows = {role: MAP_TOP + index * MAP_ROW_HEIGHT + MAP_ROW_HEIGHT // 2
            for index, role in enumerate(flow["roles"])}
    return columns, rows, x, MAP_TOP + len(flow["roles"]) * MAP_ROW_HEIGHT + 8


def map_svg(flow, current=None, classes=None, reasons=None):
    """The 2D map: phases left to right, roles top to bottom, one arrow per declared row.

    ``classes`` maps a row number to its overlay class (`R-OG-64.2`); a row without one is drawn as
    declared. The kind is drawn by a dash pattern and an end shape (named in the legend and in the
    arrow's own title) as well as by a colour class; nothing is told by colour alone. ``reasons``
    maps a row number to :func:`explain_difference`'s own sentence for why it differed (`R-OG-70`),
    read into the same arrow title a sighted or assistive-tech reader already finds the kind in.
    """

    columns, rows, width, height = map_geometry(flow)
    parts = [
        f'<svg class="flow-map" viewBox="0 0 {width} {height}" role="img" '
        f'aria-label="Map of the declared flow: {len(flow["rows"])} links between '
        f'{len(flow["roles"])} roles in {len(flow["phases"])} phases. The same content is listed '
        'below.">'
    ]
    for phase, (x, w) in columns.items():
        mark = ' data-current="true"' if phase == current else ""
        parts.append(
            f'<g class="phase-col" data-phase="{_escape(phase)}"{mark}>'
            f'<rect class="band" x="{x}" y="{MAP_TOP - 6}" width="{w}" height="{height - MAP_TOP + 2}"/>'
            f'<text class="phase-name" x="{x + w // 2}" y="{MAP_TOP - 14}" text-anchor="middle">'
            f'{_escape(phase)}{" (this run is here)" if phase == current else ""}</text></g>')
    for role, y in rows.items():
        parts.append(
            f'<g class="role-row" data-role="{_escape(role)}">'
            f'<line class="rule" x1="{MAP_LEFT - 8}" y1="{y}" x2="{width}" y2="{y}"/>'
            f'<text class="role-name" x="{MAP_LEFT - 12}" y="{y + 4}" text-anchor="end">{_escape(role)}</text></g>')
    lane = {}
    for row in flow["rows"]:
        x0, w = columns[row["phase"]]
        index = lane.get(row["phase"], 0)
        lane[row["phase"]] = index + 1
        x = x0 + 14 + index * MAP_LANE
        y1, y2 = rows[row["from"]], rows[row["to"]]
        draw = KIND_DRAW[row["kind"]]
        overlay = (classes or {}).get(row["n"], "")
        reason = (reasons or {}).get(row["n"], "")
        direction = 1 if y2 > y1 else -1
        end = y2 - direction * 2
        dash = f' stroke-dasharray="{draw["dash"]}"' if draw["dash"] else ""
        shape = {
            "arrow": f'<path class="end" d="M{x - 4} {end - direction * 8} L{x} {end} L{x + 4} {end - direction * 8} Z"/>',
            "circle": f'<circle class="end" cx="{x}" cy="{end - direction * 3}" r="4"/>',
            "tick": f'<path class="end tick" d="M{x - 5} {end - direction * 6} l4 {direction * 4} l7 {-direction * 9}"/>',
            "cross": f'<path class="end cross" d="M{x - 4} {end - direction * 10} l8 {direction * 8} m-8 0 l8 {-direction * 8}"/>',
        }[draw["end"]]
        title = (flowmap.sentence(row) + (f" ({overlay})" if overlay else "")
                 + (f" {reason}" if reason else ""))
        parts.append(
            f'<g class="link kind-{row["kind"].replace(" ", "-")}{" " + overlay if overlay else ""}" '
            f'data-link="{row["n"]}" data-phase="{_escape(row["phase"])}" '
            f'data-from="{_escape(row["from"])}" data-to="{_escape(row["to"])}" '
            f'data-kind="{_escape(row["kind"])}"><desc>{_escape(title)}</desc>'
            f'<circle class="start" cx="{x}" cy="{y1}" r="3"/>'
            f'<line x1="{x}" y1="{y1}" x2="{x}" y2="{end}"{dash}/>{shape}'
            + OVERLAY_MARK.get(overlay, "").format(x=x, y=y1) + '</g>')
    parts.append("</svg>")
    return "".join(parts)


def map_legend():
    items = []
    for kind, draw in KIND_DRAW.items():
        cls = kind.replace(" ", "-")
        dash = f' stroke-dasharray="{draw["dash"]}"' if draw["dash"] else ""
        end = {"arrow": "arrow end", "circle": "round end", "tick": "tick end",
               "cross": "cross end"}[draw["end"]]
        items.append(
            f'<li class="kind-{cls}"><svg class="swatch" viewBox="0 0 40 10" aria-hidden="true">'
            f'<line x1="2" y1="5" x2="38" y2="5"{dash}/></svg> <b>{_escape(kind)}</b>, {end}</li>')
    return '<ul class="legend" aria-label="Kinds of link">' + "".join(items) + "</ul>"


def map_list(flow, classes=None, words=None, reasons=None, omissions=None):
    """The same content as a list: one line per row of the table (`R-OG-63.3`).

    With a run chosen each row also says why (``reasons``), and an omitted link names its
    evidence (``omissions``, :func:`explain_omissions`).
    """

    omitted = (omissions or {}).get("links", {})

    lines = []
    for row in flow["rows"]:
        overlay = (classes or {}).get(row["n"], "")
        word = (words or {}).get(overlay, "")
        omission = omitted.get(row["n"])
        if omission and omission["failed"]:
            word += f' ({omission["failed"]})'
        why = ""
        if words is not None:
            why = f'<td class="why"><span data-why>{_escape((reasons or {}).get(row["n"], ""))}</span>'
            if omission:
                why += f' <span data-evidence>{evidence_markup(omission["evidence"])}</span>'
            why += "</td>"
        lines.append(
            f'<tr class="link{" " + overlay if overlay else ""}" data-link="{row["n"]}" '
            f'data-phase="{_escape(row["phase"])}" data-from="{_escape(row["from"])}" '
            f'data-to="{_escape(row["to"])}" data-kind="{_escape(row["kind"])}">'
            f'<td>{_escape(row["phase"])}</td><td>{_escape(row["from"])}</td>'
            f'<td>{_escape(row["kind"])}</td><td>{_escape(row["to"])}</td>'
            f'<td>{_escape(row["source"])}</td>'
            + (f'<td>{_escape(word)}</td>' if words is not None else "") + why + "</tr>")
    head = ("<th scope=\"col\">Phase</th><th scope=\"col\">From</th><th scope=\"col\">Link</th>"
            "<th scope=\"col\">To</th><th scope=\"col\">Declared in</th>"
            + ('<th scope="col">In this run</th><th scope="col">Why</th>' if words is not None
               else ""))
    return (f'<table class="flow-list" id="flow-list">\n<thead>\n<tr>{head}</tr>\n</thead>\n<tbody>\n'
            + "\n".join(lines) + "\n</tbody>\n</table>")


def map_filters(flow, runs=(), chosen=None):
    phases = "".join(f'<option value="{_escape(p)}">{_escape(p)}</option>' for p in flow["phases"])
    roles = "".join(f'<option value="{_escape(r)}">{_escape(r)}</option>' for r in flow["roles"])
    return (
        '<p class="map-filters">' + map_run_picker(runs, chosen) + '<label for="map-phase">Phase</label> '
        f'<select id="map-phase"><option value="">All phases</option>{phases}</select> '
        '<label for="map-role">Role</label> '
        f'<select id="map-role"><option value="">All roles</option>{roles}</select> '
        '<span id="map-count" role="status" aria-live="polite"></span></p>')


MAP3D_LANE_ARC = 0.18
MAP3D_DEPTH_STEP = 1.0
#: The light of the spheres; the stylesheet colours the stops from the theme (`R-OG-76.2`).
MAP3D_SPHERE = ('<defs><radialGradient id="sphere3" cx="0.35" cy="0.3" r="0.75">'
                '<stop class="shine3" offset="0"/><stop class="body3" offset="0.55"/>'
                '<stop class="edge3" offset="1"/></radialGradient></defs>')
MAP3D_NOTE = ("Left to right: phase. Back to front: role. Height: the model the run recorded. Drag to "
              "turn; with the graphic focused, or with Ctrl held, the wheel zooms. Double-click a node "
              "to fly to it; the view buttons set the front, top and side presets.")


def map_3d(flow, classes=None, models=None, reasons=None, omissions=None):
    """The same nodes and links as the 2D map, with their 3D coordinates as data (`R-OG-63.4`).

    A node is a role in a phase (an end of a declared or recorded link); time is the phase, the
    second axis the role, and the depth the model the run recorded for that phase (every phase at
    depth 0 when no run is chosen or the run recorded none). Each link is an arc whose bulge is its
    lane in the phase, so links of one phase do not lie on one another. The script only projects
    these numbers; it adds no node and no link. ``reasons`` maps a row number to
    :func:`explain_difference`'s own sentence for why it differed (`R-OG-70`), read into the same
    ``<desc>`` the 2D map's own title comes from, so the two never disagree (`R-OG-70.4`).
    ``omissions`` is :func:`explain_omissions`' result (`R-OG-77`): a link whose delegation was
    made but failed or never answered carries ``data-failed`` with that outcome word, so the 3D
    scene can tell a failed link from a used or an omitted one (`R-OG-84.4`).
    """

    phases, roles = flow["phases"], flow["roles"]
    models = models or {}
    kinds = []
    for label in models.values():
        if label not in kinds:
            kinds.append(label)
    depth = {phase: (kinds.index(models[phase]) if phase in models else 0) * MAP3D_DEPTH_STEP
             for phase in phases}
    cx, cy = (len(phases) - 1) / 2, (len(roles) - 1) / 2
    cz = (max(depth.values()) / 2) if depth else 0

    def point(role, phase):
        return (phases.index(phase) - cx, roles.index(role) - cy, depth[phase] - cz)

    nodes, lanes, links = {}, {}, []
    for row in flow["rows"]:
        for end in (row["from"], row["to"]):
            nodes.setdefault((end, row["phase"]), 0)
            nodes[(end, row["phase"])] += 1
        lane = lanes.get(row["phase"], 0)
        lanes[row["phase"]] = lane + 1
        links.append((row, lane))
    parts = ['<svg class="flow-3d" id="map-3d-svg" viewBox="0 0 920 600" role="group" tabindex="0" '
             'aria-label="3D view of the same flow: roles are nodes, links are arcs. Each node opens '
             'its description. Arrows turn, plus and minus zoom, 0 resets." hidden>',
             MAP3D_SPHERE]
    for (role, phase), count in nodes.items():
        x, y, z = point(role, phase)
        parts.append(
            f'<g class="n3" tabindex="0" role="button" data-node="{_escape(role)}|{_escape(phase)}" '
            f'data-role="{_escape(role)}" data-phase="{_escape(phase)}" '
            f'data-x="{x:g}" data-y="{y:g}" data-z="{z:g}" '
            f'aria-label="{_escape(role)} in {_escape(phase)}, {count} link{"" if count == 1 else "s"}. '
            'Open its description."><circle class="ball3" r="5" fill="url(#sphere3)"/>'
            f'<text class="n3-name">{_escape(role)}</text></g>')
    for row, lane in links:
        overlay = (classes or {}).get(row["n"], "")
        reason = (reasons or {}).get(row["n"], "")
        omission = (omissions or {}).get("links", {}).get(row["n"]) or {}
        failed = omission.get("failed") or ""
        x1, y1, z1 = point(row["from"], row["phase"])
        x2, y2, z2 = point(row["to"], row["phase"])
        mark = ""
        if overlay == "used":
            mark = '<circle class="ring3" r="7"/>'
        elif overlay == "undeclared":
            mark = '<rect class="box3" width="12" height="12"/>'
        elif overlay == "unreported":
            # `R-UI-3.9.12-1`: the SVG fallback draws the unreported link as a dashed ring,
            # distinct from the solid used ring, never faded.
            mark = '<circle class="unreported3" r="6" fill="none" stroke="currentColor" stroke-dasharray="2 3"/>'
        draw = KIND_DRAW[row["kind"]]
        dash = f' stroke-dasharray="{draw["dash"]}"' if draw["dash"] else ""
        parts.append(
            f'<g class="link3 kind-{row["kind"].replace(" ", "-")}{" " + overlay if overlay else ""}" '
            f'data-link="{row["n"]}" data-phase="{_escape(row["phase"])}" data-from="{_escape(row["from"])}" '
            f'data-to="{_escape(row["to"])}" data-kind="{_escape(row["kind"])}" '
            f'data-x1="{x1:g}" data-y1="{y1:g}" data-z1="{z1:g}" data-x2="{x2:g}" data-y2="{y2:g}" '
            f'data-z2="{z2:g}" data-bulge="{(lane + 1) * MAP3D_LANE_ARC:g}"'
            + (f' data-failed="{_escape(failed)}"' if failed else "") + '>'
            f'<desc>{_escape(flowmap.sentence(row))}{" (" + OVERLAY_WORDS[overlay] + ")" if overlay else ""}'
            f'{" " + _escape(reason) if reason else ""}</desc>'
            f'<path d="M0 0"{dash}/>{mark}</g>')
    parts.append("</svg>")
    return "".join(parts)


def map_3d_controls(phases=None):
    """The 3D view's own controls: turn/zoom/view always, playback only with a run chosen (`R-OG-69.1`).

    ``phases`` is the chosen run's phase order (``None`` or empty for the declared-only map), so the
    playback control (step, scrub, play/pause) is omitted outright rather than rendered disabled -
    nothing for the script to wire up when no run is there to replay.
    """

    buttons = (
        ("view-3d", "Show the 3D view", "view"),
        ("view-2d", "Show the 2D map", "view"),
        ("turn-left", "Turn left", "turn"),
        ("turn-right", "Turn right", "turn"),
        ("tilt-up", "Tilt up", "turn"),
        ("tilt-down", "Tilt down", "turn"),
        ("zoom-in", "Zoom in", "zoom"),
        ("zoom-out", "Zoom out", "zoom"),
        ("view-back", "Back to front", "turn"),
        ("view-front", "Front view", "turn"),
        ("view-top", "Top view", "turn"),
        ("view-side", "Side view", "turn"),
        ("view-reset", "Reset the view", "turn"),
    )
    playback = ""
    if phases:
        last = len(phases) - 1
        playback = (
            '<span class="map-3d-playback" id="map-3d-playback" data-map3d="play" hidden'
            f' data-phases="{_escape(",".join(phases))}">'
            '<button type="button" id="map-3d-step-back">Earlier phase</button>'
            f'<input type="range" id="map-3d-scrub" min="0" max="{last}" value="{last}" step="1"'
            ' aria-label="Phase shown by the 3D view">'
            '<button type="button" id="map-3d-step-forward">Later phase</button>'
            '<button type="button" id="map-3d-play" aria-pressed="false">Play</button>'
            f'<output id="map-3d-phase-label" for="map-3d-scrub">{_escape(phases[-1])}</output>'
            "</span>"
        )
    return ('<p class="map-3d-controls" id="map-3d-controls">'
            + " ".join(
                f'<button type="button" id="{ident}" data-map3d="{group}"'
                + (' aria-pressed="true"' if ident == "view-2d" else (' aria-pressed="false"' if ident == "view-3d" else ""))
                + (" hidden" if group != "view" else "") + f">{_escape(label)}</button>"
                for ident, label, group in buttons)
            + playback
            + '</p><div class="card-note" id="node-detail" role="status" aria-live="polite" hidden></div>')


def overlay_legend():
    items = (
        ("used", "a ring at the start of the arrow"),
        ("unused", "the arrow is faded"),
        ("undeclared", "a square at the start of the arrow"),
        ("unreported", "a dashed ring at the start of the arrow"),
    )
    return ('<ul class="legend overlay-legend" aria-label="Declared and recorded">'
            + "".join(f'<li class="over-{name}"><b>{_escape(OVERLAY_WORDS[name])}</b>: {_escape(shape)}</li>'
                      for name, shape in items) + "</ul>")


def render_map_page(authority, verdict, flow=None, error=None, runs=(), overlay=None, current=None):
    """The map of the declared flow, in 2D, with the same content as a list (`R-OG-63`).

    With a run chosen, the records of that run are laid over the declared links (`R-OG-64.2`);
    with none, the page says it is the declared flow and nothing more.
    """

    if flow is None:
        body = ('<section class="card"><h2>The flow cannot be drawn</h2>'
                f'<p class="reason">{_escape(error or flowmap.REFUSAL_NO_SECTION)}</p></section>')
    else:
        classes = counts = words = reasons = None
        shown = flow
        if overlay is not None:
            omissions = overlay.get("omissions")
            shown, classes, counts, reasons = overlay_flow(
                flow, overlay["records"], omissions, reported=overlay.get("reported", True))
            words = {name: label for name, label in OVERLAY_WORDS.items()}
        statement = (
            f'<p class="lede" id="flow-declared">{_escape(FLOW_DECLARED)}</p>'
            + (f'<p id="run-sentence" data-source="{_escape(overlay["source"])}">{_escape(overlay["sentence"])}</p>'
               + ("<p id=\"run-outcomes\">" + _escape(", ".join(
                   f"{n} {name}" for name, n in sorted(overlay["outcomes"].items()))) + ".</p>"
                  if overlay["outcomes"] else "")
               if overlay is not None else f'<p id="run-sentence">{_escape(NO_RUN_SENTENCE)}</p>'))
        listing = map_list(shown, classes, words, reasons,
                           overlay.get("omissions") if overlay is not None else None)
        if counts:
            for number, count in counts.items():
                if count > 1:
                    listing = listing.replace(
                        f'data-link="{number}"', f'data-link="{number}" data-times="{count}"', 1)
        body = (
            '<section class="card card-map" aria-labelledby="map-title">'
            '<h2 id="map-title">Who talks to whom, in which phase</h2>'
            + statement
            + map_filters(shown, runs, overlay["id"] if overlay else None) + map_legend()
            + (overlay_legend() if overlay is not None else "")
            + map_3d_controls(shown["phases"] if overlay is not None else None)
            + f'<div class="map-2d" id="map-2d">{map_svg(shown, current, classes, reasons)}</div>'
            + f'<div class="map-3d" id="map-3d">{map_3d(shown, classes, overlay["models"] if overlay else None, reasons, overlay.get("omissions") if overlay else None)}'
            f'<p class="card-note" data-map3d="note" hidden>{_escape(MAP3D_NOTE)}</p></div></section>'
            + (render_replay(overlay["timeline"], overlay["id"]) if overlay is not None and overlay.get("timeline") else "")
            + '<section class="card" aria-labelledby="list-title"><h2 id="list-title">The same, as a list</h2>'
            + listing + "</section>"
        )
    return render_document(_template(), "/map", body, footer(aside_verdict(authority, verdict)))


def footer(aside):
    return aside + f'<p class="version" id="version">{_escape(version_text())}</p>'


#: The filter by state of the Runs page: its value, its label and the state words it keeps.
STATE_FILTERS = (
    ("all", "All states", None),
    ("active", "Active", views_json.ACTIVE_STATES),
    ("completed", "Completed", ("completed", views.DELIVERED_BY_HAND_STATE)),
    ("failed", "Failed", views_json.FAILED_STATES),
    ("waiting", "Waiting", views_json.WAITING_STATES),
)
NO_AVERAGE = "none completed"
#: The state word each node state and each figure of the strip is drawn with, so the shape
#: is the one every chip of the page uses.
SHAPE_WORD = {"failed": "failed", "running": "running", "waiting": "waiting for you",
              "passed": "completed", "idle": "idle"}


def duration_figure(seconds):
    return NO_AVERAGE if seconds is None else duration_text(seconds)


def strip_block(overview):
    """The state of the whole environment (`R-OG-48.1`): five figures and the run that needs you.

    Every figure is the store's own count (:func:`views_json.runs_overview`) and carries a
    state word and its shape, so none is a colour alone; the first cell is the one link to
    the run that needs the operator first, which is the first control of `main`.
    """

    first = overview["first"]
    if first:
        needs = (f'<a data-journey="open-run" href="/runs/{_escape(first["id"])}" '
                 f'data-needs-first>{_escape(first["id"])}</a> '
                 f'<span class="unit">{_escape(first["reason"])}</span>')
    else:
        needs = '<span class="unit" data-needs-first>nothing waits for you</span>'
    cells = [
        ('<li><span class="label" data-status="waiting for you">Needs you first</span>'
         f'<span class="figure first mono" data-overview-first>{needs}</span></li>'),
    ]
    for key, word, label in (
        ("active", "running", "Active"), ("completed", "completed", "Completed"),
        ("failed", "failed", "Failed"), ("waiting", "waiting for you", "Waiting"),
    ):
        # `R-OG-54.3`: each state figure filters the list below it.
        cells.append(
            f'<li><button type="button" class="figure-filter" id="filter-{key}" data-filter-state="{key}" '
            f'aria-pressed="false" title="Show the {label.lower()} runs only">'
            f'<span class="label" data-status="{word}">{label}</span>'
            f'<span class="figure" data-overview="{key}">{overview[key]}</span></button></li>')
    cells.append(
        '<li><span class="label">Average duration</span>'
        f'<span class="figure avg" data-overview="average">'
        f'{_escape(duration_figure(overview["average_duration"]))}</span></li>')
    return ('<ul class="strip" aria-label="State of the environment" data-strip>'
            + "".join(cells) + "</ul>")


#: The states a run can still be marked failed from: a finished or failed run has no mark to make.
NOT_MARKABLE = ("completed", "failed")


def fail_button(run_id, state):
    """The `Mark failed` control of one run (`R-OG-57.1`), or nothing for a finished run."""

    if state in NOT_MARKABLE:
        return ""
    route = f"/api/runs/{run_id}/control"
    return (
        f'<button type="button" class="action" data-action="fail" data-run="{_escape(run_id)}"'
        f' data-route="{_escape(route)}">Mark failed</button>'
    )


def blocker_cell(run_id, fact):
    """What blocks the run: its open questions link to them on the Questions page (`R-OG-54.1`)."""

    if fact["questions"]:
        return (f'<a href="/questions#run-{_escape(run_id)}" data-journey="open-questions">'
                f'{_escape(fact["blocker"])}</a>')
    return _escape(fact["blocker"])


def run_row(fact):
    """One run of the Runs list: every cell is a field the poll patches (`R-OG-41.2`).

    The cells follow `R-OG-54.2`: state, the request in a few words with its id, the
    current or last step and its agent, what blocks the run, and its time and duration.
    Each sortable cell carries its sort value (`R-OG-65.2`), the one the poll rewrites.
    """

    run_id = _escape(fact["id"])
    waiting = " data-waiting" if views_json.is_waiting(fact) else ""
    key = {name: _escape(value) for name, value in views_json.sort_keys(fact).items()}
    return (
        f'<tr data-run-row="{run_id}"{waiting}>'
        f'<td data-state-for="{run_id}" data-field="state" data-label="State"'
        f' data-sort="{key["state"]}" data-status="{_escape(fact["state"])}">'
        f'{_escape(fact["state"])}</td>'
        f'<td class="id" data-label="Run" data-sort="{key["run"]}"><a href="/runs/{run_id}">'
        f'{run_id}</a> <span class="unit" data-field="kind">{_escape(fact["kind"])}</span> '
        f'<span class="unit">project <span data-field="project">{_escape(fact["project"])}</span></span></td>'
        f'<td data-field="request" data-label="Request" data-sort="{key["request"]}">'
        f'{_escape(fact["request"])}</td>'
        f'<td data-field="step" data-label="Step" data-sort="{key["step"]}">'
        f'{_escape(fact["step"])}</td>'
        f'<td data-field="agent" data-label="Agent" data-sort="{key["agent"]}">'
        f'{_escape(fact["agent"])}</td>'
        f'<td data-field="blocker" data-label="Blocked by" data-sort="{key["blocker"]}">'
        f'{blocker_cell(run_id, fact)}</td>'
        f'<td data-field="created" data-label="Created" data-sort="{key["created"]}">'
        f'{_escape(fact["created"])}</td>'
        f'<td class="num" data-field="duration" data-label="Duration"'
        f' data-sort="{key["duration"]}">{_escape(fact["duration_text"])}</td>'
        f'<td class="act" data-field="action">{fail_button(fact["id"], fact["state"])}</td>'
        "</tr>"
    )


def sort_head():
    """The header row of the Runs table: every column that holds a value is a sort button.

    The sorted column carries ``aria-sort`` and a shape (``R-OG-65.2``); the others carry none.
    """

    default, direction = views_json.DEFAULT_SORT
    cells = []
    for name, label in views_json.SORT_COLUMNS:
        sorted_here = name == default
        mark = "\u25bc" if direction == "descending" else "\u25b2"
        cls = ' class="num"' if name == "duration" else ""
        aria = f' aria-sort="{direction}"' if sorted_here else ""
        cells.append(
            f'<th scope="col"{cls} data-sort-key="{name}"{aria}>'
            f'<button type="button" class="sort" id="sort-{name}" data-sort-button="{name}">{label}'
            f'<span class="dir" aria-hidden="true">{mark if sorted_here else ""}</span>'
            f'<span class="sr" data-sort-word>{direction if sorted_here else ""}</span>'
            "</button></th>"
        )
    cells.append('<th scope="col"><span class="sr">Action</span></th>')
    return "<tr>" + "".join(cells) + "</tr>"


def sort_picker():
    """The sort control of a phone, where the column headers are hidden (`R-OG-65.3`)."""

    options = "".join(
        f'<option value="{name}:{way}"{" selected" if (name, way) == views_json.DEFAULT_SORT else ""}>'
        f"{label}, {words}</option>"
        for name, label in views_json.SORT_COLUMNS
        for way, words in (("ascending", "ascending"), ("descending", "descending"))
    )
    return (
        '<div class="sort-picker"><label for="runs-sort">Sort by</label>'
        f'<select id="runs-sort">{options}</select></div>'
    )


def node_shape(state, cx, cy):
    """The shape of a state, in SVG (circle running, square passed, triangle failed, diamond
    waiting, ring idle): the same five shapes as the chips of the page."""

    if state == "running":
        return f'<circle class="shape" cx="{cx}" cy="{cy}" r="5"/>'
    if state == "passed":
        return f'<rect class="shape" x="{cx - 5}" y="{cy - 5}" width="10" height="10"/>'
    if state == "failed":
        return f'<polygon class="shape" points="{cx},{cy - 6} {cx + 6},{cy + 5} {cx - 6},{cy + 5}"/>'
    if state == "waiting":
        return f'<polygon class="shape" points="{cx},{cy - 6} {cx + 6},{cy} {cx},{cy + 6} {cx - 6},{cy}"/>'
    return f'<circle class="shape" cx="{cx}" cy="{cy}" r="4.5"/>'


def node_summary(node):
    runs = len(node["runs"])
    return f'{node["state"]} \u00b7 {runs} run{"" if runs == 1 else "s"}'


def node_detail(node):
    """What the inspection panel and the narrow list say of one node (`R-OG-48.2`).

    Its runs, its steps, its errors and the link to each transcript; nothing the store does
    not hold. A value that is not recorded says so.
    """

    runs = "".join(
        f'<a href="/runs/{_escape(run)}">{_escape(run)}</a> ' for run in node["runs"]) or "none"
    steps = "".join(
        f'<li><a href="/runs/{_escape(s["run"])}/steps/{_escape(s["step"])}">'
        f'{_escape(s["run"])} {_escape(s["step"])}</a> {_escape(s["status"])}</li>'
        for s in node["steps"]) or "<li>none</li>"
    errors = "".join(
        f'<li><a href="/runs/{_escape(e["run"])}/steps/{_escape(e["step"])}">'
        f'{_escape(e["run"])} {_escape(e["step"])}</a>: {_escape(e["text"])}</li>'
        for e in node["errors"]) or "<li>none recorded</li>"
    return (
        '<dl>'
        f'<dt>State</dt><dd>{_escape(node["state"])}</dd>'
        f'<dt>Runs</dt><dd>{runs}</dd>'
        f'<dt>Steps</dt><dd><ul>{steps}</ul></dd>'
        f'<dt>Errors</dt><dd><ul>{errors}</ul></dd>'
        '</dl>'
    )


def map_block(activity):
    """The Agent Activity Map (`R-OG-48.2`): an SVG of nodes and recorded links, an
    inspection panel, and the same content as a list below 40rem.

    A node is a `role="button"` group the keyboard reaches and the script opens; a link is
    drawn only for a pair the store records (:func:`views_json.activity_map`).
    """

    nodes = activity["nodes"]
    empty = ('<p class="empty" data-map-empty>No agent, model or provider is in use yet.</p>'
             if not nodes else '<p class="empty" data-map-empty hidden></p>')
    parts = [f'<svg class="map" viewBox="0 0 {activity["width"]} {activity["height"]}" '
             f'role="group" aria-label="Agent Activity Map" data-map-svg{"" if nodes else " hidden"}>']
    for column in activity["columns"]:
        extra = f' (+{column["more"]} more)' if column["more"] else ""
        parts.append(f'<text class="map-col" x="{column["x"]}" y="14">'
                     f'{_escape(column["title"])}{extra}</text>')
    for link in activity["links"]:
        parts.append(f'<path class="map-link" data-status="{_escape(link["state"])}" '
                     f'data-from="{_escape(link["from"])}" data-to="{_escape(link["to"])}" '
                     f'd="{_escape(link["d"])}"/>')
    for node in nodes:
        cy = node["y"] + node["h"] // 2
        parts.append(
            f'<g class="map-node" role="button" tabindex="0" aria-pressed="false" '
            f'data-node="{_escape(node["id"])}" data-status="{_escape(node["state"])}" '
            f'aria-label="{_escape(node["kind"])} {_escape(node["label"])}, {_escape(node_summary(node))}">'
            f'<rect class="box" x="{node["x"]}" y="{node["y"]}" width="{node["w"]}" '
            f'height="{node["h"]}" rx="6"/>'
            + node_shape(node["state"], node["x"] + 18, cy)
            + f'<text x="{node["x"] + 34}" y="{cy - 2}">{_escape(node["label"])}</text>'
            f'<text class="state" x="{node["x"] + 34}" y="{cy + 13}">{_escape(node_summary(node))}</text>'
            "</g>")
    parts.append("</svg>")
    items = "".join(
        f'<li data-node-item="{_escape(n["id"])}"><span class="chip" data-status="{_escape(SHAPE_WORD[n["state"]])}">'
        f'{_escape(n["kind"])} {_escape(n["label"])}</span> {node_detail(n)}</li>'
        for n in nodes)
    return (
        '<details class="card card-map" open data-map>'
        '<summary>Agent Activity Map</summary>'
        '<p class="lede">One node per agent, model and provider in use. A line joins an agent and a '
        'model only where a step recorded that pair; no table records which provider served a step, '
        'so providers carry no line. Select a node to inspect it.</p>'
        + empty + "".join(parts)
        + f'<ul class="map-list" data-map-list>{items}</ul>'
        '<div class="inspect" data-inspect hidden></div>'
        "</details>"
    )


def runs_toolbar(query=""):
    options = "".join(f'<option value="{value}">{label}</option>' for value, label, _w in STATE_FILTERS)
    return (
        '<div class="toolbar">'
        '<div class="grow"><label for="runs-filter">Filter runs by id, request, agent or model</label>'
        f'<input type="search" id="runs-filter" value="{_escape(query)}" autocomplete="off"></div>'
        f'<div><label for="runs-state">State</label><select id="runs-state">{options}</select></div>'
        '<div class="tail">' + new_run_link() + "</div></div>"
    )


def render_page(store, authority, verdict, provider=None, query=""):
    """The Runs page: the state of the whole environment, the runs and the Agent Activity Map
    (`R-OG-48.1`, `R-OG-48.2`, `R-OG-54`).

    The runs come first, in the order of `R-OG-54.2`. No question is listed: `R-OG-54.1`
    amends `R-OG-6.1`, and the questions live on the Questions page (`R-OG-55`).

    Every value comes from the store through the read-only opener and is escaped;
    the page carries no URL but its own authority, so nothing on it can be fetched
    from another address. ``query`` is the console-wide search (`R-OG-47.3`): rows that
    do not contain it are served hidden, and the filter field carries it.
    """

    facts, payload = views_json.runs_data(store, provider)
    query = unescape_search(query)[:200]
    needle = " ".join(query.lower().split())
    rows = []
    for fact in facts:
        row = run_row(fact)
        text = " ".join(str(fact[key]).lower() for key in ("id", "request", "agent", "model", "kind"))
        if needle and needle not in text:
            row = row.replace("<tr ", "<tr data-row-hidden ", 1)
        rows.append(row)
    # `R-OG-54.1`, `R-OG-54.2`: the runs themselves come first and no question is listed
    # here; a waiting run's blocker cell links to its questions on the Questions page.
    body = (
        strip_block(payload["overview"])
        + '<section class="card card-runs" aria-labelledby="runs-title">'
        '<h2 id="runs-title">Runs</h2>'
        + runs_toolbar(query)
        + sort_picker()
        + "<table>\n<thead>\n"
        + sort_head()
        + "\n</thead>\n<tbody data-runs>\n"
        + ("\n".join(rows) or '<tr data-empty><td colspan="9">No runs recorded.</td></tr>')
        + "\n</tbody>\n</table>"
        '<p class="lede" data-filter-empty hidden>No run matches this filter.</p></section>'
        + map_block(payload["map"])
        + dialog_block()
    )
    aside = (
        f"<p>Store verdict {_escape(verdict)}, bound to {_escape(authority)}.</p>"
        + refusal_row(
            "R-OG-14.5",
            "Container image and clean shutdown",
            "The image, the healthcheck, the compose file and the SIGTERM limb reopen in"
            " the next cycle (RS-01).",
        )
    )
    return render_document(_template(), "/", body, footer(aside))


def warning_lines(lines):
    """The warning lines among ``lines``, matched without regard to case (`RG-10`).

    The tier writes ``warning`` in lower case, so the filter is the one place the
    clause's limb is asserted, and it is case-blind on purpose: an upper-case
    filter matched nothing the tier writes and could not fail, which is the
    vacuity `RG-03` closed one control earlier.
    """

    return [line for line in lines if line.lower().startswith(WARNING_WORD)]


class ConsoleHandler(BaseHTTPRequestHandler):
    """One request at a time, one fixed route table, five headers on every answer."""

    # HTTP/1.0 closes the connection after each answer, so no keep-alive holds a
    # socket the console stopped serving.
    protocol_version = "HTTP/1.0"
    timeout = CONNECT_TIMEOUT_SECONDS
    # The route template this request matched, for the log line only. A class
    # attribute so the library's own early `log_request` sees the marker.
    matched = UNMATCHED_TEMPLATE
    # Whether this request's declared body has been read in full, so an answer
    # that follows a read does not drain a stream already at its end (`RG-07`).
    body_consumed = False
    # The one deadline this request's inbound body shares, set by the first read
    # and never moved forward (`RG-18`).
    body_deadline = None
    # How many body bytes this request has read, so the drain knows what is left
    # of the declaration rather than re-reading it.
    body_read = 0

    def _reopen_body_stream(self):
        """Reopen the body stream after a socket timeout spent this one.

        Measured on this host: a buffered read that raised `TimeoutError` marks the
        **stream object**, and every later call on it answers ``OSError: cannot
        read from timed out object``, while ``recv`` on the socket underneath still
        delivers (`RG-23`). The buffer is empty at that moment by construction - a
        ``read1`` returns buffered bytes without a socket operation, so a timeout
        can only fire once the buffer is spent - so reopening the stream loses no
        body byte. Without the reopen the drain's close allowance could never be
        spent on the connection the budget expired on, and the answer would go out
        into a reset (`RG-24`).
        """

        connection = getattr(self, "connection", None)
        factory = getattr(connection, "makefile", None)
        if factory is None:
            return
        try:
            self.rfile = factory("rb", getattr(self, "rbufsize", -1))
        except OSError:
            return

    def _body_read(self, count, deadline=None):
        """Read at most ``count`` body bytes, one socket read per pass.

        The remaining budget is recomputed **before every** socket read and the
        socket timeout is set to what is left of it, so neither a peer that stops
        sending nor one that keeps sending can extend it (`RG-23`, `RD-161`). That
        per-read recomputation is the whole point: one ``rfile.read(count)`` spans
        an unbounded number of socket operations that each re-arm the socket
        timeout, which is how a 25-byte drip at 400 ms held a concurrent client
        for 9.13 s against a 1 s budget (`RG-23`). ``read1`` performs at most one
        socket read, so the loop below is the only place time is spent and the
        deadline is re-read at the top of every pass.

        A read that times out returns what arrived, never a discarded prefix, and
        the caller decides: the drain answers anyway under its close allowance,
        and the body reader treats a short body as unusable (`RG-24`, `RD-162`).
        ``deadline`` is the drain's second-phase allowance; ``None`` is the
        request's one body budget.
        """

        stream = getattr(self, "rfile", None)
        if stream is None:
            return b""
        if deadline is None:
            if self.body_deadline is None:
                self.body_deadline = time.monotonic() + BODY_TIMEOUT_SECONDS
            deadline = self.body_deadline
        read = getattr(stream, "read1", None) or stream.read
        gotten = b""
        while len(gotten) < count:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                break
            connection = getattr(self, "connection", None)
            if connection is not None:
                try:
                    connection.settimeout(max(remaining, MIN_READ_SECONDS))
                except OSError:
                    break
            try:
                chunk = read(count - len(gotten))
            except OSError:
                self._reopen_body_stream()
                break
            if not chunk:
                break
            gotten += chunk
        self.body_read += len(gotten)
        return gotten

    def _drain_body(self):
        """Read and discard the declared request body before an early refusal.

        The tier decides `403`, `404`, `405` and `431` from the headers alone, so
        the body those headers declared is still inbound when the answer is
        written; closing the socket with bytes unread makes Windows answer with a
        reset, and a reset can discard the answer the client has not read yet
        (`RG-07`). The drain is bounded by the declared length, by
        :data:`MAX_DRAIN_BYTES` and by **one** deadline shared with the body
        reader (`RG-18`).

        What the budget did not reach is consumed under :data:`CLOSE_DRAIN_SECONDS`,
        a second allowance measured from that point and spent on one thing only:
        leaving no declared byte behind, so the answer stays readable (`RG-24`,
        `RD-162`). Without it a request whose body outlived the budget was
        answered into a reset and delivered 0 bytes where the pre-budget code
        delivered 477. Its outcome is never reported, and it is skipped when an
        earlier call already read the declaration - reading past it would wait for
        bytes no client is sending.
        """

        if self.body_consumed:
            return
        headers = getattr(self, "headers", None)
        if headers is None or getattr(self, "rfile", None) is None:
            return
        try:
            declared = min(int(headers.get("Content-Length") or 0), MAX_DRAIN_BYTES)
        except (TypeError, ValueError):
            return
        remaining = declared - self.body_read
        if remaining <= 0:
            self.body_consumed = True
            return
        while remaining > 0:
            chunk = self._body_read(remaining)
            if not chunk:
                break
            remaining -= len(chunk)
        if remaining > 0:
            close_deadline = time.monotonic() + CLOSE_DRAIN_SECONDS
            while remaining > 0:
                chunk = self._body_read(remaining, deadline=close_deadline)
                if not chunk:
                    break
                remaining -= len(chunk)
        self.body_consumed = remaining <= 0

    def _restore_timeout(self):
        """Give the connection its connect timeout back before the answer.

        The body read and the drain shrink the socket timeout to what is left of
        the budget and leave it there; an answer written under that leftover is
        written under as little as :data:`MIN_READ_SECONDS` (`RS-174`). This tier
        closes the connection after one answer, so one restore is enough.
        """

        connection = getattr(self, "connection", None)
        if connection is None:
            return
        try:
            connection.settimeout(self.timeout)
        except OSError:
            return

    def parse_request(self):
        """A request line that carries no version answers like every other one (`RG-37`).

        `BaseHTTPRequestHandler` reads a two-word line as `HTTP/0.9`, then skips
        both the status line and every header for that version, so the console
        answered its fixed body alone - ten bytes, no status line, none of the five
        headers - for `GET /`, which refuted `R-A-51`'s totality as written
        (`CHANGELOG.md`'s "every response" with it). A line in that shape - absent
        version, or the retired `HTTP/0.9` that parses the same way - is therefore
        refused as the malformed line it is, through the one :meth:`send_error`
        that writes the five headers and the masked access line.

        The guard reads the version *after* `super().parse_request()` returns, so
        it cannot be the only thing that normalises it: the base class answers
        `400`, `414`, `431`, `501` and `505` itself, and on some of those paths it
        has already written its answer while the suppressing version is still in
        force. :meth:`send_error` normalises there, before the first byte, so this
        guard never fires on a path that has already answered - and a line the
        library refuses outright still reads one headered answer (`RS-195`).
        """

        parsed = super().parse_request()
        if self.request_version == UNDECLARED_VERSION:
            self.close_connection = True
            self.send_error(400)
            return False
        return parsed

    def _declared_version(self):
        """Write this answer under a version that does not suppress it (`RS-195`).

        The library sets the version from the request line and decides several
        statuses of its own while a version-less or `HTTP/0.9` line is still in
        force: `send_response_only`, `send_header` and `end_headers` all skip their
        output for that version, so its own answer would be the 30-byte body with
        no status line and none of the five headers, and the guard in
        :meth:`parse_request` would answer a second time on top of it. Normalising
        here rather than only in the guard means no status this tier writes is ever
        headered-less, whichever class decided it. Named so a test can remove it
        and watch the same check redden.
        """

        if getattr(self, "request_version", DECLARED_VERSION) == UNDECLARED_VERSION:
            self.request_version = DECLARED_VERSION

    def send_response(self, code, message=None):
        """The status line and `Date` alone: no `Server` banner (`R-A-51`).

        `BaseHTTPRequestHandler.send_response` adds a `Server` header built from
        the two version strings; the console sets that banner on no answer, so the
        strings it would print are not declared either.
        """

        self.log_request(code)
        self.send_response_only(code, message)
        self.send_header("Date", self.date_time_string())


    def send_error(self, code, message=None, explain=None):
        """Every library-generated status carries the five headers too (`RD-68`).

        The base class answers `400`, `414`, `431`, `501` and `505` on its own - a
        malformed request line, a too-long request line, a refused header block, an
        unsupported method, an unsupported version - and its own `send_error`
        writes neither the five headers nor a masked body. That escape is measured,
        so it is closed here: one fixed sentence, the five headers, and the same
        sanitised access line. The version is declared first
        (:meth:`_declared_version`), because a status the base class decides on a
        version-suppressing line would otherwise be written without its status line
        and headers, and the guard in :meth:`parse_request` would then answer a
        second time (`RS-195`).
        """

        self._declared_version()
        self.close_connection = True
        self.matched = UNMATCHED_TEMPLATE
        self._drain_body()
        self._restore_timeout()
        payload = BODY_MALFORMED.encode("utf-8")
        self.send_response(code)
        for name, value in HEADERS:
            self.send_header(name, value)
        self.send_header("Content-Type", HTML_TYPE)
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        if getattr(self, "command", None) != "HEAD":
            try:
                self.wfile.write(payload)
            except OSError:
                return
        self._log_line(code)

    def do_GET(self):
        self._dispatch("GET")

    def do_HEAD(self):
        self._dispatch("HEAD")

    def do_POST(self):
        self._dispatch("POST")

    def do_PUT(self):
        self._dispatch("PUT")

    def do_PATCH(self):
        self._dispatch("PATCH")

    def do_DELETE(self):
        self._dispatch("DELETE")

    def do_OPTIONS(self):
        self._dispatch("OPTIONS")

    def log_message(self, fmt, *args):
        """One DEBUG line naming the matched route template (`RD-69`).

        The library's own `log_request` passes the request line it parsed, and
        that line is whatever the client typed: it can carry a query, a path
        outside the table or a terminal escape. The arguments are therefore not
        printed - only :attr:`matched`, which is a template from the table or
        :data:`UNMATCHED_TEMPLATE`.
        """

        if getattr(self.server, "verbose", False):
            print(f"debug {self.address_string()} {self.matched}", flush=True)

    def _header_cap_exceeded(self):
        if len(self.headers.items()) > MAX_HEADER_COUNT:
            return True
        return sum(len(name) + len(value) + 4 for name, value in self.headers.items()) > MAX_HEADER_BYTES

    def _host_ok(self):
        return self.headers.get("Host") == self.server.authority

    def _origin_ok(self, method):
        origin = self.headers.get("Origin")
        if origin is None:
            return method in ("GET", "HEAD")
        return origin == f"http://{self.server.authority}"

    def _send(self, status, body, content_type=HTML_TYPE, extra=()):
        # Printable text only reaches the page (`R-OG-30.3`); the bytes are UTF-8 and
        # the `charset=utf-8` of every content type says so (`R-OG-30.1`).
        self._write(status, textsafe.printable(body).encode("utf-8"), content_type, extra)

    def _send_bytes(self, status, payload, content_type, extra=()):
        """Binary payloads (the favicon files) are sent as they are: no text rule."""

        self._write(status, payload, content_type, extra)

    def _write(self, status, payload, content_type, extra):
        self._restore_timeout()
        self.send_response(status)
        for name, value in HEADERS:
            self.send_header(name, value)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(payload)))
        for name, value in extra:
            self.send_header(name, value)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(payload)
        self._log_line(status)

    def _log_line(self, status):
        """One INFO access line: the method word, the template, the status."""

        method = self.command if self.command in LOGGED_METHODS else UNMATCHED_TEMPLATE
        print(f"{method} {self.matched} {status}", flush=True)

    def _read_line(self, status):
        """One masked line on stderr per read call (`R-OG-5.9`, `R-OG-10.5`).

        It names the template and the status and nothing else: a hub call's
        parameters, a run id and a question's text never reach it, so the line is
        masked by construction rather than by a filter.
        """

        print(f"read {self.matched} {status}", file=sys.stderr, flush=True)

    def _body(self, row):
        name = row[2].split(":", 1)[1]
        return _asset_bytes(ASSETS / name).decode("utf-8")

    def _serve_favicon(self, params):
        """One of the three favicon files, or `404` for any other name (`R-OG-34.5`)."""

        name = params.get("name", "")
        content_type = FAVICON_FILES.get(name)
        if content_type is None:
            self._send(404, BODY_NOT_FOUND)
            return
        try:
            payload = _asset_bytes(ASSETS / name)
        except READ_FAILURES as exc:
            print(f"warning {masked(exc)}", file=sys.stderr, flush=True)
            self._send(503, BODY_UNAVAILABLE)
            return
        self._send_bytes(200, payload, content_type)

    def _shell(self):
        """The values of the persistent navigation for this one page, read-only (`R-OG-47.3`)."""

        shell = self._recorded_shell()
        # `R-OG-60.3`: the header says what the Ollama page says, on every page.
        # Short, and remembered: this server takes one request at a time.
        if bridge.ollama_probe(*self.server.ollama_endpoint, timeout=0.3, interval=10.0) is not None:
            shell["ollama_state"] = "Enabled"
        return shell

    def _recorded_shell(self):
        store = None
        try:
            store = ReadOnlyStore(self.server.root)
            return shell_state(self.server.root, self.server.workspace,
                               self.server.profiles_dir, store)
        except READ_FAILURES as exc:
            print(f"warning {masked(exc)}", file=sys.stderr, flush=True)
            return shell_state(self.server.root, self.server.workspace,
                               self.server.profiles_dir)
        finally:
            if store is not None:
                store.close()

    def _map_page(self, run_id):
        """The map page; a chosen run lays its records over the declared flow (`R-OG-64.2`)."""

        runs, overlay, current = [], None, None
        try:
            store = ReadOnlyStore(self.server.root)
        except READ_FAILURES:
            store = None
        if store is not None:
            try:
                runs = list(reversed(store.list_runs()))[:50]
                if run_id:
                    roles = flowmap.profile_ids(self.server.workspace)
                    overlay = run_overlay(store, self.server.root, run_id, roles)
                    if overlay is not None:
                        if FLOW["flow"] is not None:
                            overlay["omissions"] = explain_omissions(
                                store, self.server.root, self.server.workspace, run_id,
                                FLOW["flow"], overlay["records"])
                        overlay["timeline"] = timeline.build(store, run_id, overlay["records"])
                        current = views.run_state(store, run_id)[1]
                        current = current["name"] if current is not None else None
            except READ_FAILURES + (WorkflowError,):
                overlay, current = None, None
            finally:
                store.close()
        return render_map_page(
            self.server.authority, self.server.verdict, flow=FLOW["flow"], error=FLOW["error"],
            runs=runs, overlay=overlay, current=current)

    def _serve_page(self, row, params):
        """One document of the seven, with the navigation's state set for this request."""

        token = SHELL.set(self._shell())
        alerts_token = ALERTS.set(views_json.alert_prefs(self.server.root))
        try:
            self._serve_page_body(row, params)
        except TemplateMismatch:
            # One sentence, no path and no traceback (`R-OG-53.2`).
            print(f"warning {REFUSAL_MISMATCH}", file=sys.stderr, flush=True)
            self._send(500, REFUSAL_MISMATCH)
        finally:
            ALERTS.reset(alerts_token)
            SHELL.reset(token)

    def _serve_page_body(self, row, params):
        """One document of the seven, from one opener, escaped field by field."""

        target = row[2].split(":", 1)[1] if ":" in row[2] else ""
        if target == "profiles":
            self._send(200, render_profiles_page(
                self.server.profiles_dir, self.server.authority, self.server.verdict,
                self.server.authority_file,
            ))
            return
        if target == "profile":
            try:
                body = render_profile_page(
                    self.server.profiles_dir, params["id"], self.server.authority,
                    self.server.verdict, self.server.authority_file,
                )
            except views.WorkflowError:
                self._send(404, BODY_NOT_FOUND)
                return
            self._send(200, body)
            return
        if target == "launch":
            self._send(200, render_launch_page(
                self.server.authority, self.server.verdict,
                service=service_state(self.server.service),
                root=self.server.root,
                roles=views_json.role_ids(self.server.profiles_dir),
                probe=bridge.ollama_probe(*self.server.ollama_endpoint),
            ))
            return
        if target == "map":
            self._send(200, self._map_page(parse_query(self.path).get("run")))
            return
        if target in ("consult", "consult_one"):
            try:
                reading = ReadOnlyStore(self.server.root)
            except READ_FAILURES as exc:
                print(f"warning {masked(exc)}", file=sys.stderr, flush=True)
                self._send(503, BODY_UNAVAILABLE)
                return
            try:
                if target == "consult":
                    body = render_consult_page(
                        reading, self.server.authority, self.server.verdict,
                        root=self.server.root, service=service_state(self.server.service))
                else:
                    body = render_consultation_page(
                        reading, params["id"], self.server.authority, self.server.verdict)
            except views.WorkflowError:
                self._send(404, BODY_NOT_FOUND)
                return
            except READ_FAILURES as exc:
                print(f"warning {masked(exc)}", file=sys.stderr, flush=True)
                self._send(503, BODY_UNAVAILABLE)
                return
            finally:
                reading.close()
            self._send(200, body)
            return
        if target == "providers":
            snapshot = views_json.host_snapshot(self.server.root)
            self._send(200, render_providers_page(
                snapshot, views_json.usage_readings(self.server.root),
                self.server.authority, self.server.verdict,
                service=service_state(self.server.service),
                choices=views_json.provider_choices(self.server.root),
                catalogues=views_json.provider_catalogues(self.server.root),
                updates=provider_updates(self.server.root),
            ))
            return
        if target == "ollama":
            snapshot = views_json.host_snapshot(self.server.root)
            self._send(200, render_ollama_page(
                snapshot, views_json.measurements(self.server.root),
                self.server.authority, self.server.verdict,
                service=service_state(self.server.service),
                probe=bridge.ollama_probe(*self.server.ollama_endpoint),
            ))
            return
        try:
            store = ReadOnlyStore(self.server.root)
        except READ_FAILURES as exc:
            # A root the opener refuses is answered as unavailable rather than
            # closed without a status line: the refusal is one sentence and the
            # client reads it (`RG-08`, `RD-33`).
            print(f"warning {masked(exc)}", file=sys.stderr, flush=True)
            self._send(503, BODY_UNAVAILABLE)
            return
        try:
            try:
                if target == "":
                    body = render_page(
                        store, self.server.authority, self.server.verdict,
                        provider=views_json.provider_choices(self.server.root)["provider"] or None,
                        query=parse_query(self.path).get("q", ""),
                    )
                elif target == "run":
                    body = render_run_page(
                        store, params["id"], self.server.authority, self.server.verdict,
                        workspace=self.server.workspace, root=self.server.root,
                        probe=bridge.ollama_probe(*self.server.ollama_endpoint),
                    )
                elif target == "transcript":
                    asked = parse_query(self.path).get("attempt")
                    if asked is not None and not (asked.isascii() and asked.isdigit()
                                                  and len(asked) < 19):
                        self._send(404, BODY_NOT_FOUND)
                        return
                    query = parse_query(self.path)
                    page_text = query.get("page", "1")
                    if not (page_text.isascii() and page_text.isdigit() and len(page_text) < 9):
                        self._send(404, BODY_NOT_FOUND)
                        return
                    body = render_transcript_page(
                        store, params["id"], params["step"],
                        self.server.authority, self.server.verdict,
                        attempt=None if asked is None else int(asked),
                        page=int(page_text), show_all=query.get("all") == "1",
                        confirmed=query.get("confirm") == "1",
                    )
                elif target == "evidence":
                    body = render_evidence_page(
                        store, params["id"], params["name"], self.server.workspace,
                        self.server.authority, self.server.verdict,
                    )
                    if body is None:
                        self._send(404, BODY_NOT_FOUND)
                        return
                else:
                    body = render_questions_page(
                        store, self.server.authority, self.server.verdict,
                        root=self.server.root, service=service_state(self.server.service),
                    )
            except views.WorkflowError:
                self._send(404, BODY_NOT_FOUND)
                return
            except TemplateMismatch:
                raise
            except READ_FAILURES as exc:
                print(f"warning {masked(exc)}", file=sys.stderr, flush=True)
                self._send(503, BODY_UNAVAILABLE)
                return
        finally:
            store.close()
        self._send(200, body)

    def _serve_json(self, row, params, query):
        """One projection from one opener, one stderr line, no side effect."""

        target = row[2].split(":", 1)[1]
        try:
            store = ReadOnlyStore(self.server.root)
        except READ_FAILURES as exc:
            print(f"warning {masked(exc)}", file=sys.stderr, flush=True)
            self._read_line(503)
            self._send(503, BODY_UNAVAILABLE)
            return
        try:
            try:
                payload = projection(target, store, params, query, self.server)
            except (views.WorkflowError, KeyError) as exc:
                sentence = str(exc) if isinstance(exc, views.WorkflowError) else "Unknown projection."
                self._read_line(404)
                self._send(404, views_json.as_json({"error": sentence}), content_type=JSON_TYPE)
                return
            except ValueError as exc:
                self._read_line(400)
                self._send(400, views_json.as_json({"error": str(exc)}), content_type=JSON_TYPE)
                return
            except READ_FAILURES as exc:
                print(f"warning {masked(exc)}", file=sys.stderr, flush=True)
                self._read_line(503)
                self._send(503, BODY_UNAVAILABLE)
                return
        finally:
            store.close()
        self._read_line(200)
        self._send(200, views_json.as_json(payload), content_type=JSON_TYPE)

    def _serve_mutation(self, row, params, query):
        """One mutating row: one service call, one status, and nothing for writing.

        The surface never opens the store. It reads one bounded JSON object, hands
        the request to the service and maps the service's code onto a status. When
        the service is absent - no socket family, no endpoint, a refused
        connection - the row answers `503`, writes exactly one sanitised `Error: `
        line and leaves the store byte-identical (`R-OG-8.6`).

        The rotate row's two parameters are read from the query first
        (`R-OG-5.7`'s own shape) and from the body second; `dry_run` is forwarded
        only in the two admitted booleans, so a call that omits it leaves the
        service's default in force - the dry run (`R-OG-14.2`).
        """

        target = row[2].split(":", 1)[1]
        payload = self._read_body()
        if payload is None:
            self._drain_body()
            self._read_line(400)
            self._send(400, views_json.as_json({"error": BODY_MALFORMED}),
                       content_type=JSON_TYPE)
            return
        request = {
            "action": target,
            "confirm": payload.get("confirm") is True,
        }
        if target == "control":
            request["run"] = params["id"]
            request["verb"] = payload.get("verb")
            if payload.get("step") is not None:
                request["step"] = payload.get("step")
            if "acknowledge_uncertain" in payload:
                request["acknowledge_uncertain"] = payload.get("acknowledge_uncertain")
            # `R-OG-56.1`: an answer names its question and carries a choice and a text.
            for key in ("attempt", "ordinal", "choice", "text"):
                if key in payload:
                    request[key] = payload.get(key)
        elif target == "rotate":
            request.update(rotation_request(payload, query))
        elif target in ("usage", "provider"):
            request["provider"] = params["id"]
            request["verb"] = payload.get("verb")
            # `R-OG-12.2`/`22.1`: the mode choice travels as its own operand, so
            # the service records the mode the operator picked and never a value
            # this tier guessed.
            if target == "provider" and payload.get("mode") is not None:
                request["mode"] = payload.get("mode")
        elif target == "model":
            # The page sends the name percent-encoded: `qwen%3A35b` is `qwen:35b`.
            request["model"] = percent_decoded(params["name"])
            request["verb"] = payload.get("verb")
        elif target == "alerts":
            # `R-OG-93.2` (v2.9.9): one Alerts-card toggle; the write service persists
            # the sidecar, this tier only forwards the closed operands.
            request["verb"] = payload.get("verb")
            for key in ("event", "channel", "on"):
                if key in payload:
                    request[key] = payload.get(key)
        elif target == "consult":
            # `R-OG-59`: the verb and its operands; the console's own address is added here,
            # never taken from the page, because the pages shown are fetched from it.
            request["verb"] = payload.get("verb")
            request["authority"] = self.server.authority
            for key in ("agent", "model", "question", "pages", "files", "allow_commands",
                        "digest", "consultation", "ordinal", "state", "text"):
                if key in payload:
                    request[key] = payload.get(key)
        elif target == "catalogue":
            # `R-OG-20.5`: one agent's catalogue, measured by the service on an
            # explicit Refresh. The kind is the path's own segment.
            request["kind"] = params["id"]
            request["verb"] = payload.get("verb") or "refresh"
        elif target == "project":
            # `R-OG-71.1`: the verb, the typed path and, on the confirming call, the
            # digest of the echo the operator read.
            request["verb"] = payload.get("verb")
            request["path"] = payload.get("path")
            if "digest" in payload:
                request["digest"] = payload.get("digest")
        else:
            request["spec"] = payload.get("spec")
            request["phase"] = payload.get("phase", "dev")
            # `R-OG-20.2`/`20.3`: the five pickers' choices travel with the launch
            # and are validated by the service before any spawn.
            if payload.get("choices") is not None:
                request["choices"] = payload.get("choices")
            # `R-OG-20.6`/`R-OG-20.7`: the closed section's per-role pairs travel
            # with the launch and are validated by the service before any spawn.
            if payload.get("roles") is not None:
                request["roles"] = payload.get("roles")
            # `R-OG-21.1`: the window's Branch field is the same operand as
            # `--branch`, so the value travels here or it is dropped at the tier
            # boundary and the field acts on nothing (`F12`).
            if payload.get("branch") is not None:
                request["branch"] = payload.get("branch")
            # `R-OG-29`, `R-OG-24.1`, `R-OG-23.2`, `R-OG-31.1`: the window's other fields
            # travel with the launch, or they act on nothing at the tier boundary.
            for key in ("request", "deliver", "project", "max_parallel", "bugfix", "refs"):
                if payload.get(key) is not None:
                    request[key] = payload.get(key)
        try:
            reply = client.request(self.server.root, request)
        except client.ClientUnavailable:
            print(REFUSAL_SERVICE, file=sys.stderr, flush=True)
            self._read_line(503)
            self._send(503, views_json.as_json({"error": BODY_UNAVAILABLE}),
                       content_type=JSON_TYPE)
            return
        code = reply.get("code")
        status = STATUS_FOR_CODE.get(code, 502)
        sentence = reply.get("reason") if status >= 400 else None
        body = {"code": code}
        if sentence:
            body["error"] = str(sentence)
            # `R-OG-78.4`: a failed "Test" keeps the old list, and the card says its date.
            if reply.get("read_at"):
                body["read_at"] = reply["read_at"]
        else:
            # The service's own operand for the outcome, forwarded whole for the
            # keys the page reads: the count "Test" found (`R-OG-12.6`), the
            # reading a load-time read answered with (`S1-50`), the two provider
            # choices (`R-OG-22.1`), and one agent's measured catalogue with the
            # kind it belongs to (`R-OG-20.5`, `F13`: without `catalogue` the
            # Refresh click blanked the list it was meant to fill). A key the
            # service did not answer is absent, so a page never reads a guessed
            # value. "Test" also answers its list and its source (`R-OG-78.4`).
            for key in ("models", "recommended", "source", "read_at", "count", "reading", "spawned", "provider", "selected", "mode",
                        "catalogue", "kind", "run", "phase", "plan", "consultation",
                        "preview", "project", "record"):
                if key in reply:
                    body[key] = reply[key]
            if isinstance(body.get("reading"), dict) and isinstance(body.get("provider"), str):
                # `R-OG-96.1`: the page draws what the one function words; it formats nothing itself.
                body["summary"] = views_json.reading_summary(body["reading"], body["provider"])
                body["state"] = views_json.usage_state(
                    body["provider"], {body["provider"]: body["reading"]})["text"]
        self._read_line(status)
        self._send(status, views_json.as_json(body), content_type=JSON_TYPE)

    def _read_body(self):
        """The one JSON object a mutating row accepts, or ``None`` when unusable.

        A body the tier did not read in full is **not** a body it may forward
        (`RG-24`, `RD-162`): the truncated prefix of `{"action": "rotate", "confirm":
        true}` is not JSON, and substituting an empty payload for it turned the
        call into an unconfirmed rotate the client never asked for (`RG-24`). So a
        short read answers ``None`` - the route answers `400` and the service is
        handed nothing - and no body at all answers ``{}``, which is the shape the
        contract admits: a mutating row without a payload is the unconfirmed call.
        """

        try:
            length = int(self.headers.get("Content-Length") or 0)
        except (TypeError, ValueError):
            return None
        if length < 0 or length > MAX_BODY_BYTES:
            return None
        raw = b""
        while len(raw) < length:
            chunk = self._body_read(length - len(raw))
            if not chunk:
                break
            raw += chunk
        if len(raw) < length:
            return None
        self.body_consumed = True
        if not raw:
            return {}
        try:
            payload = views_json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, ValueError):
            return None
        return payload if isinstance(payload, dict) else None

    def _dispatch(self, method):
        # Set before any answer, so a refusal logs the marker and not the target.
        self.matched = UNMATCHED_TEMPLATE
        if self._header_cap_exceeded():
            self._drain_body()
            self._send(431, BODY_TOO_LARGE)
            return
        if not self._host_ok() or not self._origin_ok(method):
            self._drain_body()
            self._send(403, BODY_FORBIDDEN)
            return
        row, params, status = match_route(method, self.path)
        if row is not None:
            self.matched = row[0]
        if status == 404:
            self._drain_body()
            self._send(404, BODY_NOT_FOUND)
            return
        if status == 405:
            self._drain_body()
            self._send(405, BODY_METHOD, extra=(("Allow", allow_header(row)),))
            return
        if row[2] == "favicon":
            self._serve_favicon(params)
            return
        if row[2].startswith("json:"):
            self._serve_json(row, params, parse_query(self.path))
            return
        if row[2].startswith("mutate:"):
            self._serve_mutation(row, params, parse_query(self.path))
            return
        if row[2].startswith("page"):
            self._serve_page(row, params)
            return
        try:
            body = self._body(row)
        except READ_FAILURES as exc:
            print(f"warning {masked(exc)}", file=sys.stderr, flush=True)
            self._send(503, BODY_UNAVAILABLE)
            return
        self._send(200, body, content_type=row[3])


#: The largest request body a mutating row accepts: one JSON object, nothing more.
MAX_BODY_BYTES = 72 * 1024

#: The status each protocol code answers (`R-OG-8.6`, `R-OG-14.2`). A code this
#: table does not name is a `502`, because a surface that guessed `200` would
#: report an unapplied mutation as applied. `no_state` answers `503` beside the
#: service-absent refusal: the service is there but cannot act, and the remedy is
#: the same one - point it at a root that carries `state.sqlite3` (`RS-127`).
STATUS_FOR_CODE = {
    bridge.OK: 200,
    bridge.DECLINED: 403,
    bridge.NO_STATE: 503,
    bridge.BUSY: 409,
    bridge.RUNNING_ATTEMPTS: 409,
    bridge.UNKNOWN_RUN: 404,
    bridge.UNKNOWN_STEP: 404,
    bridge.BAD_REQUEST: 400,
    bridge.BAD_PHASE: 400,
    bridge.PATH_OUTSIDE_SPEC: 400,
    bridge.TOO_LARGE: 413,
    bridge.INTERNAL: 500,
    # The probe answered and had nothing to report (`R-OG-17.3`, `12.6`): the
    # source is unreachable rather than the request malformed, so it is a `502`
    # and the card renders the sentence instead of a value.
    bridge.NO_VALUE: 502,
}

REFUSAL_SERVICE = "Error: the host-side write service is unavailable."


class ConsoleServer(HTTPServer):
    """The loopback socket, with the library's traceback printer replaced.

    A failure `ConsoleHandler` cannot answer - a request line the parser rejects
    mid-way, a socket that went away, a handle that raised before routing - is
    handed to :meth:`handle_error`, whose default writes a traceback naming the
    local module path and leaves the client without a status line (`TS-5-01`).
    This override keeps the process log on `R-OG-9`'s one-line discipline; it
    sends no status line, because the request was not answerable in the first
    place.
    """

    def handle_error(self, request, client_address):
        print(f"warning {masked(sys.exc_info()[1])}", file=sys.stderr, flush=True)


def build_server(root, port, allow_degraded=False, verbose=False, start_service=True):
    """Measure the store, start the write service, then bind the page.

    `R-OG-16.1` wants one command to serve the page **and** its actions, so the
    service is started here, between the store gate and the bind (`RD-270`):
    `main()` keeps its one call, no file gains a second writer, and the daemon
    thread prints nothing on success (`RD-288`).

    The service is optional in the two ways a caller needs. ``start_service=False``
    starts none, which is what a test that measures the served tier alone asks for.
    A host without the socket family leaves :attr:`ConsoleServer.service` set with
    its :attr:`~orchestration.bridge.ServiceThread.error` recorded and no listener,
    so the page still serves and every mutating row answers the pinned `503`
    (`R-OG-8.6`, `RD-301`). Any other bind failure stops and joins the thread,
    leaving no second listener, and raises one sentence the caller prints as one
    `Error: ` line (`R-OG-9.2`).

    ``start_service=True`` reads the bind outcome the thread settled **before**
    :meth:`~orchestration.bridge.ServiceThread.start` returned (`RF-3`), so the
    sentence above is decided on a fact and a page is never returned while the
    refusal is still being recorded.
    """

    verdict = gate.measure(root)
    gate.admit(verdict, allow_degraded)
    # `R-OG-53.2`: the template and the assets this process serves are the ones it starts
    # with, so a file replaced under it cannot be mixed with this code.
    pin_assets()
    _VERSION["text"] = read_version()
    load_flow(REPO_ROOT)
    service = None
    if start_service:
        service = bridge.serve_in_thread(root)
        service.start()
        if service.error is not None and bridge.family_available():
            # The family is here and the bind still failed: serving a page whose
            # actions cannot act is worse than one line and exit 1.
            service.stop()
            raise WorkflowError(service.error)
    server = ConsoleServer((gate.HOST_ADDRESS, port), ConsoleHandler)
    server.root = Path(root)
    server.authority = f"{gate.HOST_ADDRESS}:{server.server_address[1]}"
    server.verdict = verdict.verdict
    server.verbose = verbose
    # The authority the pin banner measures, resolved against this tree (`R-OG-7.4`).
    server.authority_file = REPO_ROOT / pins.AUTHORITY_PATH
    # The eleven role profiles this surface serves read-only (`R-OG-7`).
    server.profiles_dir = REPO_ROOT / "agents"
    # The write service this page started, or ``None`` when the caller asked for
    # none (`RD-270`). `serve()` stops and joins it.
    server.service = service
    # The tree the run plan is read from (`R-A-54`): this checkout's own root, so
    # `docs/plans/run-<RUN_ID>-plan.md` resolves against the tree the tier was
    # installed in rather than against the process's working directory.
    server.workspace = REPO_ROOT
    # The loopback endpoint the Ollama card probes on each load (`R-OG-35.1`); a
    # test names a stub or a closed port here, and nothing else reaches a probe.
    server.ollama_endpoint = (bridge.OLLAMA_HOST, bridge.OLLAMA_PORT)
    return server


def stop_service(server):
    """Stop and join the service this page started, if it started one."""

    service = getattr(server, "service", None)
    if service is not None:
        service.stop()

def serve(server):
    """Print the two banner lines and serve until interrupted; exit status 0."""

    if server.verdict == gate.DEGRADED:
        print(
            f"warning {gate.DEGRADED_ENV}=1 admitted a DEGRADED store",
            file=sys.stderr,
            flush=True,
        )
    print(BANNER_FIRST, flush=True)
    print(BANNER_SECOND.format(authority=server.authority), flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        # The service is one thread of this process (`RD-288`): it is stopped and
        # joined before the page's socket closes, and it leaves no endpoint byte.
        stop_service(server)
        server.server_close()
    return 0


def main(args, workspace):
    """`python -m orchestration web [--root PATH] [--port N]`, on loopback only."""

    root = Path(args.root) if getattr(args, "root", None) else Path(workspace) / ".acp-orchestrator"
    port = getattr(args, "port", 0)
    if port and port_answers(port):
        print(REFUSAL_PORT_IN_USE.format(port=int(port)), file=sys.stderr, flush=True)
        return 1
    try:
        verbose = gate.verbose()
        allow_degraded = gate.allow_degraded()
        authority = gate.bind_address()
        server = build_server(root, port, allow_degraded=allow_degraded, verbose=verbose)
    except (gate.GateError, WorkflowError) as exc:
        print(f"Error: {exc}", file=sys.stderr, flush=True)
        return 1
    except OSError:
        print(REFUSAL_BIND, file=sys.stderr, flush=True)
        return 1
    # `authority` is the module literal the socket was bound to; a refusal above
    # is the only way an environment value can change it, and it changes nothing.
    assert server.authority.startswith(f"{authority}:")
    try:
        return serve(server)
    finally:
        # Every exit from the serving step joins the service (`RF-1`): a caller that
        # replaced `serve` - a test that measures the start-up path, an embedder -
        # would otherwise leave a live thread holding the root's store open, which
        # is what made the full gate fail at random on this host.
        stop_service(server)
