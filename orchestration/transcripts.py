"""ACP transcript capture, exploration, and rotation for orchestration runs.

Authority: spec/acpgen_and_monitor.spec (Part A) sections 5 and 15. Capture is
best-effort: a write failure never fails the turn. Stored lines are redacted by
pattern. Rotation (L4e) archives oversized transcripts to gzip files with 0600
and truncates the live file; read_transcript falls back to the archives.

The renderer below is the single text renderer of every transcript surface
(Part A section 5.2 `R-A-01`/`R-A-02`, section 16.8): one label per record from
the closed label set, one physical line per record, one width step (`fit`), and
one redaction gate (`redact`) before a line is printed. The CLI pretty mode,
`--follow`, the MCP `orchestration_transcript` tool and the GUI live tail call
these functions; no surface owns a shape of its own.
"""

from datetime import datetime, timezone
import gzip
import json
import os
from pathlib import Path
import re
import shutil
from threading import Lock

from . import pins
from . import textsafe
from .state import WorkflowError

SAFE_COMPONENT = re.compile(r"^[A-Za-z0-9._-]+$")
MAX_TEXT = 200

# R-A-01 (Part A §5.2): the closed label set, one shape per label. `MISSING` is
# what an absent field prints - the norm says "-", never "?" and never nothing.
LABELS = ("PROMPT", "AGENT", "THOUGHT", "TOOL", "PERMISSION", "USAGE", "STATUS",
          "UPDATE", "ERROR", "WARN", "RAW")
MISSING = "-"
NO_TIMESTAMP = "--:--:--"
NON_TEXT_PLACEHOLDER = "[non-text content]"
TRANSCRIPT_WIDTH = 80

# One record is one physical line: an escape sequence is removed whole (so no
# `[31m` remnant survives), every other control byte becomes whitespace, and the
# whitespace run collapses in `clip()`.
ESCAPE_SEQUENCE = re.compile(r"\x1b\[[0-9;?]*[ -/]*[@-~]|\x1b\][^\x07]*\x07|\x1b[@-Z\\-_]")
CONTROL_CHARS = re.compile(r"[\x00-\x08\x0b-\x1f\x7f]")
ELLIPSIS = "..."
MIN_DETAIL_ROOM = 4

# Known-noise stderr patterns (unrecognized/deprecated configuration settings)
# classify as warn, never error (§16.10).
STDERR_NOISE = re.compile(r"unrecognized|deprecated", re.I)

# --- Redaction: one invariant, one masked form, two closed sets (`R-A-03`) -----
#
# Part A section 16.8 `R-A-03` states the norm this detector implements, and both
# closed sets are READ out of that item at import rather than typed beside it: the
# key names come from the item's `transcripts.SECRET_KEYS` list, the eight shape
# labels are matched one-to-one against the item's eight numbered shapes, and the
# alternation every assignment pattern uses is built from those names. A change in
# the authority therefore reaches the detector at the next import - there is no
# second literal to keep in step - and a disagreement raises `WorkflowError`
# instead of masking less in silence.
AUTHORITY_SPEC_PATH = Path(__file__).resolve().parents[1] / pins.LEGACY_AUTHORITY_PATH
AUTHORITY_REDACTION_ITEM = "**R-A-03 ("

# The masked form of a value in a transcript: `key: ***REDACTED***`. A stored
# `command` keeps the argv form `***` (`agents.mask_command`): the same secret in a
# different field with its own form, so the two forms are never one constant.
REDACTED = "***REDACTED***"

# One label per shape of the closed shape set, in the authority's order (its
# numbered items 1 to 8). `shape_set_from()` proves the one-to-one claim against
# the authority; this tuple is the code's side of it.
SHAPE_LABELS = (
    "authorization header",
    "credential set",
    "bearer token",
    "bare scheme word",
    "assignment on a secret key",
    "JSON Web Token",
    "URL user info",
    "prefixed provider key",
)

# The scheme words a credential can follow. They are vocabulary, never a secret: a
# bare one in prose ("Basic authentication is required") stays readable, which is
# why the bare-scheme rule needs a credential-shaped value before it masks.
SCHEME_WORDS = "bearer|basic|digest|token"

# A key name may carry a prefix (`my_client_secret`, `x-api-key`,
# `proxy-authorization`) and its own separator either way round (`api_key`,
# `api-key`, `apikey`), so one alternative covers a whole name family.
KEY_PREFIX = r"[A-Za-z0-9_-]*"

# What makes a value after a scheme word look like a credential, not a word.
CREDENTIAL_PUNCTUATION = frozenset("+/=-_~")

# What a letters-only base64 read of prose looks like, measured structurally. The
# base64 alphabet mixes case (26 upper, 26 lower letters), so an eight-character
# read is case-uniform with probability 2**-7, while an English word capitalises
# only its first letter; and its 6-bit groups are vowel-poor, while an English word
# carries vowel structure. A run of four consonants is the measured form of that
# second half ("algorithm" gives three, `dXNlcjpwYXNz` gives none). A scalar
# Shannon-entropy threshold is deliberately absent: measured over the same two
# classes it does not separate them - English words land at 2.25-3.57 bits, base64
# reads at 2.66-3.91 - so it would mask prose and keep a value at random.
LETTERS_ONLY_MIN_LENGTH = 8
UPPERCASE_AFTER_FIRST = re.compile(r"[A-Z]")
CONSONANT_RUN = re.compile(r"[B-DF-HJ-NP-TV-Zb-df-hj-np-tv-z]{4,}")


def _authority_text(path=AUTHORITY_SPEC_PATH):
    """The authority's text, or `WorkflowError` when it cannot be read.

    Failing closed is deliberate: a detector that cannot read the two closed sets
    it implements would mask less than the norm requires, in silence.
    """
    try:
        return Path(path).read_text(encoding="utf-8")
    except OSError as exc:
        raise WorkflowError(
            f"The redaction invariant's authority is unreadable: {Path(path).name}."
        ) from exc


def _redaction_item(text):
    """The authority's `R-A-03` item: the one paragraph that states the norm.

    The item runs from its own heading line to the next bullet or heading, so the
    blank line inside it (before the numbered shapes) stays part of it. Locating it
    by cardinality, not by first match, is what makes a duplicated item redden.
    """
    lines = text.splitlines()
    starts = [index for index, line in enumerate(lines)
              if line.startswith(AUTHORITY_REDACTION_ITEM)]
    if len(starts) != 1:
        raise WorkflowError(
            f"The authority must carry exactly one `R-A-03` item; it carries {len(starts)}."
        )
    body = []
    for line in lines[starts[0]:]:
        if body and (line.startswith("- ") or line.startswith("#")):
            break
        body.append(line)
    return "\n".join(body)


def secret_keys_from(text):
    """The closed key set, read out of the authority's redaction item, in order."""
    match = re.search(r"`transcripts\.SECRET_KEYS`:(.+?)\.", _redaction_item(text), re.S)
    if match is None:
        raise WorkflowError("The redaction item no longer names `transcripts.SECRET_KEYS`.")
    names = tuple(re.findall(r"`([A-Za-z0-9_-]+)`", match.group(1)))
    if not names:
        raise WorkflowError("The redaction item lists no key name.")
    return names


def shape_set_from(text):
    """The closed shape set as `(label, authority text)` pairs, in its order.

    Each label of `SHAPE_LABELS` must claim exactly one numbered shape of the
    authority's item, and the labels must claim every one of them, so a ninth
    shape - or a shape reworded past what the detector implements - reddens at
    import instead of shrinking the coverage in silence. Backticks are dropped
    before matching because the authority quotes its vocabulary in them.
    """
    shapes = []
    for line in _redaction_item(text).splitlines():
        if re.match(r"\d+\. ", line):
            shapes.append([line])
        elif shapes and line.startswith("  "):
            shapes[-1].append(line)  # a shape that wraps onto a continuation line
    texts = [" ".join(" ".join(chunk).split()) for chunk in shapes]
    plain = [shape.replace("`", "") for shape in texts]
    label_by_index = {}
    for label in SHAPE_LABELS:
        owners = [index for index, shape in enumerate(plain) if label in shape]
        if len(owners) != 1:
            raise WorkflowError(
                f"The shape label {label!r} must claim exactly one authority shape; "
                f"it claims {len(owners)}."
            )
        label_by_index[owners[0]] = label
    if sorted(label_by_index) != list(range(len(plain))) or len(plain) != len(SHAPE_LABELS):
        raise WorkflowError(
            f"The authority closes {len(plain)} shapes; "
            f"the detector implements {len(SHAPE_LABELS)}."
        )
    return tuple((label_by_index[index], plain[index]) for index in sorted(label_by_index))


def key_alternation(names):
    """The closed key names as one regex alternation, longest name first.

    Longest-first is not cosmetic: `authorization` is offered before `auth` and
    `api_key` before `apikey`, so an alternative can never match a name's prefix
    and leave its tail to the value. A `_` in a name accepts `-` as well, so
    `api_key`, `api-key` and `apikey` are one family rather than three literals.
    Equal-length names keep the authority's order, so the alternation is stable.
    """
    return "|".join(
        re.escape(name).replace("_", "[_-]?")
        for name in sorted(names, key=len, reverse=True)
    )


SECRET_KEYS = secret_keys_from(_authority_text())
SECRET_SHAPES = shape_set_from(_authority_text())

_SECRET_NAMES = key_alternation(SECRET_KEYS)
_SECRET_KEY = f"{KEY_PREFIX}(?:{_SECRET_NAMES})"
_FLAG_KEY = f"--?{KEY_PREFIX}(?:{_SECRET_NAMES}){KEY_PREFIX}"

# An argv element that is nothing but a secret flag (`--password`, `-password`,
# `--password=`, `--db-token`). An argv arrives as one element per token, so the
# flag and its value are two leaves and neither carries a shape on its own: the
# flag element has no value after it to mask, and the value element has no key
# before it. The rule below is therefore positional, and it is built from the same
# derived alternation the text rules use.
_SECRET_FLAG_ELEMENT = re.compile(rf"(?i)^{_FLAG_KEY}[=:]?$")

# A dict *key* that names a secret (`password`, `set-cookie`, `x-api-key`,
# `my_client_secret`). A key is one leaf with no value beside it, so no shape of
# the text stage can reach it and the key stage must recognise the whole name
# family itself: `KEY_PREFIX` absorbs a prefix and `[_-]?` accepts either
# separator, so `-` normalises to `_` and a prefixed or hyphenated name matches.
# It is the same derived alternation the text rules use, so one widening of the
# authority widens both stages at once, and it fails closed: a name that merely
# looks closed is masked rather than stored in the clear.
_SECRET_KEY_NAME = re.compile(rf"(?i)^{_SECRET_KEY}$")

# Shape 1: a closed key name, a separator and a scheme word. The whole line is the
# credential set - a Digest header is one line of `key=value` pairs, so masking
# only its first token would leave `response=...`, the actual credential, in place.
_HEADER = re.compile(rf"(?i)({_SECRET_KEY})([ \t]*[:=][ \t]*)(?:{SCHEME_WORDS})\b[^\n]*")
# Shape 2: a Digest credential set with no keyword in front of it.
_DIGEST_SET = re.compile(r"(?i)\b(digest)[ \t]+\S*=[^\n]*")
# Shape 3: a bearer token.
_BEARER = re.compile(r"(?i)\b(bearer)[ \t]+[A-Za-z0-9._\-+/=]{8,}")
# Shape 4: a bare scheme word, and only a credential-shaped value after it.
_BARE_SCHEME = re.compile(r"(?i)\b(basic|digest)[ \t]+(\S+)")
# Shape 5: a `key = value` assignment on a secret key name - the flag shape
# (`--password <value>`, `-d password=...`) and the header shape (`x-api-key: ...`).
_FLAG = re.compile(rf"(?i)({_FLAG_KEY})([=:][ \t]*|[ \t]+)(\S+)")
_ASSIGNMENT = re.compile(
    rf"(?i)({_SECRET_KEY})([ \t]*[:=][ \t]*)((?:{SCHEME_WORDS})[ \t]+)?(\S+)"
)
# Shape 6: a JSON Web Token.
_JWT = re.compile(r"\beyJ[A-Za-z0-9._\-]{8,}")
# Shape 7: URL user info, `scheme://user:password@host`.
_URL_USERINFO = re.compile(r"(?i)\b([a-z][a-z0-9+.\-]*://)[^/\s:@]+:[^/\s@]+@")
# Shape 8: a prefixed provider key, with no left delimiter. A key pasted against
# the word character before it (`padsk-...`) is still a key, and the left `\b`
# anchor this rule used to carry kept exactly those values in the clear. The rule
# therefore masks without the anchor and fails closed: prose that ends in a
# provider prefix is masked too, rather than a value being printed. The
# eight-character quantifier is what keeps the shape from swallowing a bare
# prefix.
_PREFIXED = re.compile(r"(?:sk-[A-Za-z0-9_\-]{8,}|(?:ghp_|github_pat_)[A-Za-z0-9_]{8,})")


def _mask_key(match):
    """Mask a value after a key or a flag: the key and its separator, as found."""
    return match.group(1) + match.group(2) + REDACTED


def _mask_scheme(match):
    """Mask what follows a scheme word, keeping the scheme word itself."""
    return match.group(1) + " " + REDACTED


def _mask_value(match):
    """Mask a token that is a credential on its own shape."""
    return REDACTED


def _mask_userinfo(match):
    """Mask the `user:password` of a URL, keeping the scheme and the `@`."""
    return match.group(1) + REDACTED + "@"


def looks_like_credential(token):
    """True when a token after a scheme word is a value, not ordinary prose.

    Three signals, each structural. A quoted value is a credential by
    construction: that is how a header or a command line carries one. A digit or
    one of `CREDENTIAL_PUNCTUATION` is the base64 tail of a real `Basic`
    credential (`dXNlcjpwYXNzMQ==`). And a letters-only token of
    `LETTERS_ONLY_MIN_LENGTH` or more is a base64 read when it mixes case past its
    first letter or runs four consonants - see `_letters_only_read`, and the rule
    is structural rather than statistical on purpose: a Shannon-entropy threshold
    measures the two classes on top of each other, so it cannot separate them.
    Prose therefore stays readable ("Basic authentication", "Digest algorithm",
    "Basic auth") while a letters-only value does not ("Basic dXNlcjpwYXNz").
    """
    text = str(token).strip()
    if len(text) >= 2 and text[0] == text[-1] and text[0] in "\"'":
        return True
    if any(character.isdigit() or character in CREDENTIAL_PUNCTUATION for character in text):
        return True
    return _letters_only_read(text)


def _letters_only_read(text):
    """True when a letters-only token is structurally a base64 read of prose.

    The second half of `looks_like_credential`, split out because the two signals
    are one idea: a value that is letters only is a base64 read when it mixes case
    past its first letter or runs four consonants. Both signals measured apart on
    the corpus; a scalar entropy threshold did not (English words 2.25-3.57 bits,
    base64 reads 2.66-3.91), which is why the rule is structural.
    """
    if len(text) < LETTERS_ONLY_MIN_LENGTH or not text.isalpha():
        return False
    return bool(UPPERCASE_AFTER_FIRST.search(text[1:]) or CONSONANT_RUN.search(text))


def _mask_bare_scheme(match):
    """Mask the value after a bare scheme word when it looks like a credential."""
    scheme, token = match.group(1), match.group(2)
    if not looks_like_credential(token):
        return match.group(0)
    trailer = token[-1] if token[-1] in "\"'" else ""
    return scheme + " " + REDACTED + trailer


# The eight shapes, in the authority's order, each one pattern set and its
# replacement. The order is the norm's: a header is masked to the end of its line
# before a scheme word is masked on its own, and the assignment rules run after the
# header rules that would otherwise hand them a scheme word as the value.
SHAPE_PATTERNS = {
    "authorization header": ((_HEADER, _mask_key),),
    "credential set": ((_DIGEST_SET, _mask_scheme),),
    "bearer token": ((_BEARER, _mask_scheme),),
    "bare scheme word": ((_BARE_SCHEME, _mask_bare_scheme),),
    "assignment on a secret key": ((_FLAG, _mask_key), (_ASSIGNMENT, _mask_key)),
    "JSON Web Token": ((_JWT, _mask_value),),
    "URL user info": ((_URL_USERINFO, _mask_userinfo),),
    "prefixed provider key": ((_PREFIXED, _mask_value),),
}

if {label for label, _ in SECRET_SHAPES} != set(SHAPE_PATTERNS):
    raise WorkflowError(
        "The shape set the detector implements and the shape set the authority closes "
        "disagree: one changed without the other."
    )


def redact_text(text):
    """Mask the eight shapes of the closed shape set in one free-text value.

    One rule per shape, applied in the authority's order, so a value is masked by
    its own shape whatever key carries it (`R-A-03`: "a secret carried inside a
    non-secret key is masked too").
    """
    masked = str(text or "")
    for rules in SHAPE_PATTERNS.values():
        for pattern, replacement in rules:
            masked = pattern.sub(replacement, masked)
    return masked


def classify_stderr(line):
    """Classify one backend stderr line (spec §16.10): error / warn / info."""
    text = str(line or "").strip()
    upper = text.upper()
    if "ERROR" in upper or "FATAL" in upper:
        return "error"
    if "WARN" in upper or STDERR_NOISE.search(text):
        return "warn"
    return "info"


def _timestamp():
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")


def is_secret_flag(element):
    """True when an argv element is nothing but a closed key name in flag form."""
    return isinstance(element, str) and bool(_SECRET_FLAG_ELEMENT.match(element))


def is_secret_key(name):
    """True when a name is a secret key: the closed set and every prefixed form.

    `R-A-03` closes the key set at nine names, and shape 5 masks those same names
    with a prefix and either separator (`client_secret`, `x-api-key`,
    `proxy-authorization`). A dict key is one leaf with no value beside it, so no
    shape of the text stage can reach it; an exact-membership test would then keep
    `{"set-cookie": "opaque"}` in the clear while `set-cookie: opaque` in a line is
    masked. This predicate is the same derived alternation, full-matched, so `-`
    normalises to `_`, and it fails closed: masking more is the safe direction.
    """
    return bool(_SECRET_KEY_NAME.fullmatch(str(name)))


def redact_argv(items):
    """Mask a list of argv elements: a secret flag masks its immediate successor.

    The list form is not a string, so the shape rules never see the pair: `redact`
    masks one leaf at a time and `--password` followed by a separate `hunter2`
    carries no shape on either leaf. `R-A-03` states the positional rule for an
    argv, and this is it. The successor is masked whatever its type, because a
    value handed to a secret flag is the secret by position, not by shape.
    """
    masked = []
    mask_next = False
    for item in items:
        if mask_next:
            masked.append(REDACTED)
            mask_next = False
            continue
        masked.append(redact(item))
        mask_next = is_secret_flag(item)
    return masked


def redact(value):
    """Mask a record: a secret key's value, and the pattern stage everywhere.

    `R-A-03`: "a string value is masked by the shape set as well as by the key
    set", so every string leaf goes through `redact_text()` and not only the leaves
    of a non-secret key, and an argv is masked by position (`redact_argv`). The key
    stage recognises the closed set's whole name family through `is_secret_key`, so
    a hyphenated or prefixed key (`set-cookie`, `client-secret`, `x-api-key`) masks
    its value exactly as the same name in a text line does; a key outside the
    family is masked only when its value carries a shape.
    """
    if isinstance(value, dict):
        return {
            key: (REDACTED if is_secret_key(key) else redact(item))
            for key, item in value.items()
        }
    if isinstance(value, list):
        return redact_argv(value)
    if isinstance(value, str):
        return redact_text(value)
    return value


def transcript_path(directory: Path, run_id, step, attempt_id) -> Path:
    """Build and validate a transcript path under <directory>/transcripts/."""
    for label, component in (("run id", run_id), ("step", step), ("attempt id", attempt_id)):
        if not SAFE_COMPONENT.match(str(component)):
            raise WorkflowError(f"Unsafe {label} for a transcript path: {component!r}.")
    root = (directory / "transcripts").resolve()
    path = (root / str(run_id) / str(step) / f"{attempt_id}.jsonl").resolve()
    if root not in path.parents:
        raise WorkflowError("The transcript path escapes the transcripts directory.")
    return path


class TranscriptWriter:
    """Append-only JSONL capture of raw JSON-RPC lines, one writer per attempt."""

    def __init__(self, path: Path):
        self.path = path
        self.lock = Lock()
        self.seq = 0
        path.parent.mkdir(parents=True, exist_ok=True)

    def capture(self, direction: str, raw: str):
        try:
            message = json.loads(raw)
        except ValueError:
            message = None
        try:
            with self.lock:
                self.seq += 1
                record = {"ts": _timestamp(), "seq": self.seq, "dir": direction}
                if isinstance(message, dict):
                    record.update(redact(message))
                else:
                    record["payload"] = redact(message)
                with self.path.open("a", encoding="utf-8") as handle:
                    handle.write(json.dumps(record) + "\n")
                try:
                    os.chmod(self.path, 0o600)
                except OSError:
                    pass
        except OSError:
            pass  # Best effort: a transcript failure never fails the turn.

    def capture_stderr(self, level: str, line: str):
        """Append one classified backend stderr line (spec §16.10, dir "stderr")."""
        try:
            with self.lock:
                self.seq += 1
                record = {
                    "ts": _timestamp(), "seq": self.seq, "dir": "stderr",
                    "level": level, "payload": redact_text(line.rstrip("\n")),
                }
                with self.path.open("a", encoding="utf-8") as handle:
                    handle.write(json.dumps(record) + "\n")
                try:
                    os.chmod(self.path, 0o600)
                except OSError:
                    pass
        except OSError:
            pass  # Best effort: a transcript failure never fails the turn.


def _archives(path: Path):
    """Rotated archives for a live transcript, in numeric-suffix order."""
    archives = []
    plain = path.with_name(path.name + ".gz")
    if plain.is_file():
        archives.append((0, plain))
    for entry in path.parent.glob(path.name + ".*.gz"):
        parts = entry.name.rsplit(".", 2)
        if len(parts) == 3 and parts[1].isdigit():
            archives.append((int(parts[1]), entry))
    return [entry for _, entry in sorted(archives)]


def read_transcript_details(path: Path) -> dict:
    """Read the live transcript (or its archives) and report what it yielded.

    Returns `{"entries", "records", "unparsed", "present"}`. `entries` is the
    file order as `{"record": ...}` and `{"raw": line}` items, so the renderer
    can label a non-JSON stored line `RAW` where it stands (`R-A-01` (d));
    `records` is the parsed subset, `unparsed` counts the non-blank non-JSON
    lines, and `present` says whether the live file or a rotated archive exists
    - the difference between an absent transcript and an empty one (Part A
    §5.2). A torn trailing line (no final newline) is held back rather than
    rendered and counted, so racing a live append never prints a half record.
    It never raises for a missing file and never names a filesystem path.
    """
    archives = _archives(path)
    live = path.is_file()
    texts = [path.read_text(encoding="utf-8", errors="replace")] if live else []
    if not any(line.strip() for text in texts for line in text.splitlines()):
        texts = []
        for archive in archives:
            with gzip.open(archive, "rt", encoding="utf-8", errors="replace") as handle:
                texts.append(handle.read())
    lines = [line for text in texts for line in text.splitlines()]
    torn = bool(texts) and bool(texts[-1]) and not texts[-1].endswith("\n")
    entries = []
    records = []
    unparsed = 0
    for index, line in enumerate(lines):
        if not line.strip():
            continue
        try:
            entry = {"record": json.loads(line)}
        except ValueError:
            if torn and index == len(lines) - 1:
                continue  # a half-written append: held back, neither rendered nor counted
            entry = {"raw": line}
            unparsed += 1
        entries.append(entry)
        if "record" in entry:
            records.append(entry["record"])
    return {"entries": entries, "records": records, "unparsed": unparsed,
            "present": live or bool(archives)}


def read_transcript(path: Path):
    """Read the live transcript, falling back to rotated .gz archives."""
    details = read_transcript_details(path)
    if not details["present"]:
        raise WorkflowError("No transcript was captured for this attempt.")
    return details["records"]


def check_transcript_path(path: Path) -> Path:
    """Re-validate an already-built transcript path: containment + no symlinks."""
    absolute = Path(os.path.abspath(path))
    real = Path(os.path.realpath(absolute))
    if real != absolute:
        raise WorkflowError("The transcript path involves a symlink.")
    root = next((parent for parent in real.parents if parent.name == "transcripts"), None)
    if root is None or root not in real.parents:
        raise WorkflowError("The transcript path escapes the transcripts directory.")
    return real


def backing_file(path: Path) -> Path:
    """The file a tail follows: the live .jsonl when it has content, else the newest archive."""
    if path.is_file() and path.stat().st_size > 0:
        return path
    archives = _archives(path)
    return archives[-1] if archives else path


def read_lines_from(path: Path, offset: int):
    """Byte-offset delta read of a JSONL file (console or external).

    Returns (new_text, new_offset, truncated). `new_offset` advances only past
    the last newline-terminated byte, so a torn trailing write is re-read on
    the next call and rendered exactly once. Lines are re-redacted at read
    time; offsets always track source-file bytes. `truncated` fires when the
    file size is smaller than `offset` (rotation/truncation).
    """
    if offset < 0:
        raise WorkflowError("Negative tail offset.")
    try:
        size = path.stat().st_size
    except OSError:
        return "", 0, offset > 0
    if size < offset:
        return "", 0, True
    if size == offset:
        return "", offset, False
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rb") as handle:
        handle.seek(offset)
        chunk = handle.read()
    last_newline = chunk.rfind(b"\n")
    if last_newline == -1:
        return "", offset, False  # torn line: consume nothing yet
    consumed = chunk[: last_newline + 1]
    text = consumed.decode("utf-8", errors="replace")
    lines = []
    for line in text.splitlines():
        if not line.strip():
            continue
        try:
            lines.append(json.dumps(redact(json.loads(line))))
        except ValueError:
            continue  # undecodable complete line: bytes consumed, line skipped
    return ("\n".join(lines) + ("\n" if lines else "")), offset + len(consumed), False


def read_transcript_from(path: Path, offset: int):
    """Incremental read of a console transcript's backing file (spec §16.8).

    Validates the path on every call, then delegates to read_lines_from.
    The .gz fallback is owned by read_transcript (reset loads) only; this
    delta follows the backing file resolved by backing_file().
    """
    resolved = check_transcript_path(Path(path))
    return read_lines_from(backing_file(resolved), offset)


def _chmod600(path: Path):
    try:
        os.chmod(path, 0o600)
    except OSError:
        pass


def _next_archive(path: Path) -> Path:
    plain = path.with_name(path.name + ".gz")
    if not plain.exists():
        return plain
    counter = 1
    while True:
        candidate = path.with_name(f"{path.name}.{counter}.gz")
        if not candidate.exists():
            return candidate
        counter += 1


def rotate_transcripts(directory: Path, running_attempts=(), max_bytes=10_485_760, dry_run=False):
    """Gzip transcripts larger than max_bytes, then truncate the live file (crash-safe order).

    Skips running attempts, symlinks, and anything outside the transcripts root.
    Never overwrites an existing archive. dry_run performs zero writes.
    """
    root = (directory / "transcripts").resolve()
    report = {"rotated": [], "kept": [], "skipped": [], "dry_run": dry_run}
    if not root.is_dir():
        return report
    for path in sorted(root.rglob("*.jsonl")):
        resolved = path.resolve()
        if root not in resolved.parents or resolved.is_symlink() or not resolved.is_file():
            report["skipped"].append(str(path))
            continue
        if path.stem in {str(attempt) for attempt in running_attempts}:
            report["skipped"].append(str(path))
            continue
        if path.stat().st_size <= max_bytes:
            report["kept"].append(str(path))
            continue
        report["rotated"].append(str(path))
        if dry_run:
            continue
        archive = _next_archive(resolved)
        tmp = archive.with_name(archive.name + ".tmp")
        with resolved.open("rb") as src, tmp.open("wb") as raw:
            with gzip.GzipFile(filename=archive.name, mode="wb", fileobj=raw, mtime=0) as dst:
                shutil.copyfileobj(src, dst)
            raw.flush()
            os.fsync(raw.fileno())
        os.replace(tmp, archive)  # atomic archive publish
        _chmod600(archive)
        resolved.write_text("", encoding="utf-8")  # only after the archive is durable
        _chmod600(resolved)
    return report


# A masked value is one token, and a truncator may not cut through it: a cut
# inside `***REDACTED***` prints a fragment of the masked form, which reads as a
# damaged value instead of a masked one. `_mask_safe_ends` below is the one rule
# both truncators (`clip`, `fit`) follow.
REDACTED_TOKEN = re.compile(re.escape(REDACTED))


def _mask_safe_ends(text: str, cut: int) -> tuple[str, str]:
    """`(head, tail)` split of `text` at `cut`, with a masked value kept whole.

    `head` is `text` up to the last column that leaves every occurrence of
    `REDACTED` intact, and `tail` is the ellipsis - followed by the masked value
    itself when one straddles `cut`, so the token prints whole after the
    ellipsis rather than truncated before it. The cut walks back by the token's
    own length while an occurrence straddles it; the walk is bounded because each
    step moves the cut before the start of the occurrence that triggered it.

    Precondition: `text` is already masked. Masking precedes truncation, because
    a truncation that ran first could cut a secret in half and leave a prefix the
    shape rules no longer recognise.
    """
    walked = False
    while True:
        straddle = next((match for match in REDACTED_TOKEN.finditer(text)
                         if match.start() < cut < match.end()), None)
        if straddle is None:
            return text[:cut], ELLIPSIS + REDACTED if walked else ELLIPSIS
        cut = max(cut - len(REDACTED), 0)
        walked = True


def _straddles_mask(text: str, cut: int) -> bool:
    """Whether a masked value has `cut` strictly inside it."""

    return any(match.start() < cut < match.end()
               for match in REDACTED_TOKEN.finditer(text))


def _cut_index(text, budget, measure) -> int:
    """The longest prefix of `text` that `measure` reads as at most `budget`.

    The one place a budget becomes an index, so a caller that measures in display
    columns (`views.display_columns`) and a caller that measures in code points
    (`len`, every other surface) cut by the same rule: a combining mark costs
    zero, so the walk never ends between a base character and a mark it carries.
    """
    index = total = 0
    for character in text:
        step = measure(character)
        if total + step > budget:
            break
        total += step
        index += 1
    return index


def truncate(text, budget, measure=None) -> str:
    """Truncate already-masked text to `budget`, never splitting a masked value.

    The third caller of `_mask_safe_ends`, beside `clip` and `fit`, so no surface
    that cuts a line to a width can quietly write a fourth rule: a cut landing
    inside `***REDACTED***` walks back to the token's own length and prints it
    whole after the ellipsis. A caller that also has a hard width (the questions
    block prints nothing above 80 columns) gets the token kept whole **and** the
    width respected, because the head is shortened again rather than the tail.

    `measure` is the unit the budget is stated in: `len` by default, which is
    every surface but one, and `views.display_columns` for `R-A-24`'s block,
    where a combining mark occupies no column (`S1-54`, `RD-473`). One rule, two
    units, so the mask-safe cut holds in both.

    Below the mask floor - `len(ELLIPSIS) + len(REDACTED)`, 17 columns - the two
    rules cannot both hold: the masked value stays intact and the budget is
    exceeded rather than the mask split, so the result is the ellipsis and the
    token alone. The widening is conditional on a masked value straddling the cut,
    so a request under the floor for text carrying no mask is honoured: this is a
    bound on the tie-break, not a raise of every narrow budget. The shipped
    expressions are `80 - len("  10) ") - 14` = 60 for a two-digit option ordinal
    and three digits lower it further, so `views._fit` never asks for less than 60
    and the floor never binds in the block.
    """
    measure = measure or len
    collapsed = str(text)
    if measure(collapsed) <= budget:
        return collapsed
    floor = measure(ELLIPSIS) + measure(REDACTED)
    cut = _cut_index(collapsed, max(0, budget - measure(ELLIPSIS)), measure)
    if budget < floor and _straddles_mask(collapsed, cut):
        budget = floor
        cut = _cut_index(collapsed, max(0, budget - measure(ELLIPSIS)), measure)
    head, tail = _mask_safe_ends(collapsed, cut)
    if measure(head) + measure(tail) > budget:
        head = head[:_cut_index(head, max(0, budget - measure(tail)), measure)]
    return head + tail


def clip(text) -> str:
    """Collapse whitespace, drop control bytes, truncate with an ASCII ellipsis.

    One record is one physical line (`R-A-01`): an ANSI/OSC escape sequence is
    removed whole, so no `[31m` remnant survives; every remaining control byte
    (ESC, BEL, ...) becomes whitespace; the whitespace run then collapses. The
    rule lives here so that every field the renderer prints - content text,
    titles, a section 16.10 stderr payload, an unparsable stored line - obeys
    one clip.

    The cap stays exact at `MAX_TEXT` and a masked value is never split: a cut
    that lands inside one takes the token's own length back from the head, so
    the masked form prints whole after the ellipsis (`_mask_safe_ends`).
    """
    without_escapes = ESCAPE_SEQUENCE.sub("", str(text))
    collapsed = " ".join(CONTROL_CHARS.sub(" ", without_escapes).split())
    if len(collapsed) <= MAX_TEXT:
        return collapsed
    head, tail = _mask_safe_ends(collapsed, MAX_TEXT - len(ELLIPSIS))
    return head + tail


# Where a rendered line's clippable detail begins. Everything before the match
# is a preserved token (timestamp, direction, method, label word, kind, title,
# `id=`, `optionId`, `USAGE` field names); everything after it is free text.
_STATUS_DETAIL = re.compile(r"STATUS ok=(?:true|false)  ")
_TEXT_LABEL_DETAIL = re.compile(r"(?:AGENT|THOUGHT|PROMPT|ERROR|WARN|RAW) ")
_UPDATE_DETAIL = re.compile(r"UPDATE \S+ ")
_ERROR_RESPONSE_DETAIL = re.compile(r"error id=\S+ ")


def _detail_start(line: str) -> int:
    """Index where a rendered line's clippable detail begins (`len(line)` if none).

    The split is derived from the line itself so `fit` stays a two-argument
    step; the format table in docs/tasks/transcript-renderer.md is the contract
    both sides follow. The label starts after the two-space separator that
    follows the method (or at column 0 for a stderr, result or `RAW` line), so
    a detail that happens to contain a label word cannot move the split.
    """
    separator = line.find("  ")
    label_start = 0 if separator == -1 else separator + 2
    tool = line.find("TOOL [", label_start)
    if tool != -1:
        marker = line.find(" -- ", tool)
        return len(line) if marker == -1 else marker + len(" -- ")
    for pattern in (_ERROR_RESPONSE_DETAIL, _STATUS_DETAIL, _UPDATE_DETAIL, _TEXT_LABEL_DETAIL):
        match = pattern.search(line, label_start)
        if match is not None:
            return match.end()
    return len(line)


def fit(line: str, width=None) -> str:
    """Fit one rendered line into `width` columns (None = no width: the default).

    The preserved head is never clipped: when the head alone fills the budget,
    the line is returned unchanged, so a line over the budget exists only when
    it carries a declared preserved token. Only the detail tail is shortened,
    with the same ASCII ellipsis `clip()` uses, and the same rule that a masked
    value is never split: a cut landing inside one prints the token whole after
    the ellipsis (`_mask_safe_ends`).
    """
    if width is None or width <= MIN_DETAIL_ROOM or len(line) <= width:
        return line
    start = _detail_start(line)
    room = width - start
    if start >= len(line) or room <= MIN_DETAIL_ROOM:
        return line
    head, tail = _mask_safe_ends(line, width - len(ELLIPSIS))
    return head.rstrip() + tail


def _value(value) -> str:
    """A field's printed form: its value, or `-` when the record does not carry it."""
    if value is None or value == "":
        return MISSING
    return clip(value)


def _stamp(record) -> str:
    """The `HH:MM:SS` column, or `--:--:--` for a record with no usable timestamp."""
    raw = record.get("ts")
    text = "" if raw is None else str(raw)
    return text[11:19] if len(text) >= 19 else NO_TIMESTAMP


def _content_text(container):
    """Text of an agent chunk or item: `text` or the ACP `content` shape.

    `content` is a dict `{"type": "text", "text": ...}` or a list of such; a
    content part that carries no text renders the stated placeholder rather
    than an empty label. Returns None when the record carries neither.
    """
    text = container.get("text")
    if text:
        return str(text)
    content = container.get("content")
    if content is None:
        return None
    parts = content if isinstance(content, list) else [content]
    for part in parts:
        if isinstance(part, dict) and part.get("text"):
            return str(part["text"])
    return NON_TEXT_PLACEHOLDER


def _content_fragments(container):
    """(first text, nested tool call) of a tool content list; either may be None."""
    content = container.get("content")
    text = None
    nested = None
    if isinstance(content, list):
        for part in content:
            if not isinstance(part, dict):
                continue
            if part.get("text") and text is None:
                text = str(part["text"])
            if isinstance(part.get("toolCall"), dict) and nested is None:
                nested = part["toolCall"]
    elif isinstance(content, dict):
        if content.get("text"):
            text = str(content["text"])
        if isinstance(content.get("toolCall"), dict):
            nested = content["toolCall"]
    return text, nested


def update_line(kind, payload) -> str:
    """The `UPDATE` label: any record whose kind the label set does not name.

    Shared by the console path and the external-journal path so that an
    unrecognised record has one shape, never a second label family.
    """
    try:
        detail = json.dumps(payload, ensure_ascii=True)
    except (TypeError, ValueError):
        detail = str(payload)
    return f"UPDATE {_value(kind)} {clip(detail)}"


def _tool_line(status, kind, title, tool_id, text) -> str:
    """`TOOL [<status>] <kind> <title> -- <first content text>` (`R-A-01`).

    The item path and the update path emit this one shape for the same record,
    so the two paths never disagree. Every absent field prints `-`; a title
    that resolves nowhere falls back to `id=<toolCallId>` first.
    """
    resolved_title = title or (f"id={tool_id}" if tool_id else None)
    line = f"TOOL [{_value(status)}] {_value(kind)} {_value(resolved_title)}"
    if text:
        line += f" -- {clip(text)}"
    return line


def _tool_fields(container) -> tuple:
    """(status, kind, title, toolCallId, first content text) of a tool record.

    A tool call carries the same fields at two levels - a nested `toolCall`
    object and the container itself - on the update path and on the item path,
    so one reader serves both and the two paths cannot disagree.
    """
    tool = container.get("toolCall") if isinstance(container.get("toolCall"), dict) else {}
    text, nested = _content_fragments(container)
    nested = nested or {}
    return (
        tool.get("status") or nested.get("status") or container.get("status"),
        tool.get("kind") or nested.get("kind") or container.get("kind"),
        tool.get("title") or nested.get("title") or container.get("title") or container.get("name"),
        tool.get("toolCallId") or container.get("toolCallId") or container.get("id"),
        text,
    )


def _usage_line(update) -> str:
    """`USAGE used=<used>/<size> prompt=<p> completion=<c> cached=<x> total=<t>`."""
    meta = update.get("_meta") if isinstance(update.get("_meta"), dict) else {}
    return (
        f"USAGE used={_value(update.get('used'))}/{_value(update.get('size'))}"
        f" prompt={_value(meta.get('promptTokens'))}"
        f" completion={_value(meta.get('completionTokens'))}"
        f" cached={_value(meta.get('cachedTokens'))}"
        f" total={_value(meta.get('totalTokens'))}"
    )


def _status_outcome(text):
    """The `{ok, summary}` payload of a final agent message, or None."""
    if not text:
        return None
    try:
        outcome = json.loads(text)
    except ValueError:
        return None
    if isinstance(outcome, dict) and "ok" in outcome and "summary" in outcome:
        return outcome
    return None


def _status_line(outcome) -> str:
    """`STATUS ok=<true|false>  <summary>` for the final structured agent message."""
    return f"STATUS ok={str(outcome['ok']).lower()}  {_value(outcome.get('summary'))}"


def _stderr_line(record) -> str:
    """Section 16.10 display shape: `HH:MM:SS <- <classification><payload>`.

    The payload goes through the same `clip()` as every other field, so a
    stderr line is one physical line too.
    """
    prefix = {"error": "ERROR ", "warn": "WARN "}.get(record.get("level", "info"), "")
    return f"{_stamp(record)} <- {prefix}{clip(record.get('payload', ''))}"


def _render_item(item) -> str:
    """One labelled line for an `item/completed` item - the shapes of the update path.

    The item path reads the same fields as the update path: the body comes from
    `text` or the ACP `content` shape, a tool call reads its top-level and
    nested fields, and a kind the label set does not name takes `UPDATE`.
    """
    if not isinstance(item, dict):
        return update_line(MISSING, item)
    kind = item.get("type") or item.get("kind") or "item"
    if kind == "agentMessage":
        text = _content_text(item)
        outcome = _status_outcome(text)
        if outcome is not None:
            return _status_line(outcome)
        return f"AGENT {_value(text)}"
    if kind in ("agentThought", "agent_thought", "thought"):
        return f"THOUGHT {_value(_content_text(item))}"
    if kind == "userMessage":
        return f"PROMPT {_value(_content_text(item))}"
    if kind in ("toolCall", "tool_call", "functionCall", "function_call"):
        return _tool_line(*_tool_fields(item))
    if kind == "error":
        return f"ERROR {_value(item.get('message') or _content_text(item) or json.dumps(item))}"
    if kind in ("usage", "usageUpdate"):
        return _usage_line(item)
    return update_line(kind, item)


def _render_update(update) -> str:
    """One labelled line for one `session/update` payload (`R-A-01`)."""
    if not isinstance(update, dict):
        return update_line(MISSING, update)
    kind = update.get("sessionUpdate", "update")
    if kind in ("tool_call", "tool_call_update"):
        return _tool_line(*_tool_fields(update))
    if kind == "agent_thought_chunk":
        return f"THOUGHT {_value(_content_text(update))}"
    if kind == "agent_message_chunk":
        return f"AGENT {_value(_content_text(update))}"
    if kind == "usage_update":
        return _usage_line(update)
    return update_line(kind, update)


def _permission_title(params, tool) -> str:
    """Best-effort title for a permission request: toolCall.title, then params
    title/label, then the first location path, then toolCall.kind, then the
    toolCallId - real vibe-acp shapes vary and must not render empty."""
    for candidate in (tool.get("title"), params.get("title"), params.get("label")):
        if candidate:
            return str(candidate)
    locations = tool.get("locations")
    if isinstance(locations, list):
        for loc in locations:
            if isinstance(loc, dict) and loc.get("path"):
                return str(loc["path"])
    if tool.get("kind"):
        return str(tool["kind"])
    if tool.get("toolCallId"):
        return f"id={tool['toolCallId']}"
    return ""


def _option_name(option) -> str:
    """`name` of a permission option, then its `optionId`, then `-`."""
    return str(option.get("name") or option.get("optionId") or MISSING)


def _render_permission(record, params) -> str:
    """`PERMISSION id=<id> <title> options: <names>` (`R-A-01`)."""
    tool = params.get("toolCall") if isinstance(params.get("toolCall"), dict) else {}
    options = params.get("options")
    names = ""
    if isinstance(options, list):
        names = ", ".join(_option_name(option) for option in options if isinstance(option, dict))
    line = f"PERMISSION id={_value(record.get('id'))} {_value(_permission_title(params, tool))}"
    return f"{line} options: {_value(names)}"


def _result_line(record) -> str:
    """`result id=<id>` plus the `optionId` of a permission outcome when present."""
    line = f"{_stamp(record)} {'->' if record.get('dir') == 'out' else '<-'} result id={_value(record.get('id'))}"
    result = record.get("result")
    if isinstance(result, dict):
        outcome = result.get("outcome")
        if isinstance(outcome, dict) and outcome.get("optionId"):
            line += f"  {clip(str(outcome['optionId']))}"
    return line


def _render_record(record) -> str:
    """One labelled line for one stored record, redacted immediately before print.

    `redact()` here is the last gate of the one redaction invariant (`R-A-03`):
    no surface can print a line whose fields redaction would change, because no
    surface renders a record without passing this function.
    """
    safe = redact(record)
    if not isinstance(safe, dict):
        return update_line(MISSING, safe)
    if safe.get("dir") == "stderr":
        return _stderr_line(safe)
    method = safe.get("method")
    if method:
        stamp = _stamp(safe)
        arrow = "->" if safe.get("dir") == "out" else "<-"
        line = f"{stamp} {arrow} {clip(method)}"
        params = safe.get("params") if isinstance(safe.get("params"), dict) else {}
        if method == "item/completed" and params.get("item") is not None:
            line += f"  {_render_item(params['item'])}"
        elif method == "session/update" and isinstance(params.get("update"), dict):
            line += f"  {_render_update(params['update'])}"
        elif method == "session/request_permission":
            line += f"  {_render_permission(safe, params)}"
        return line
    if "error" in safe:
        return (f"{_stamp(safe)} {'->' if safe.get('dir') == 'out' else '<-'}"
                f" error id={_value(safe.get('id'))} {clip(json.dumps(safe['error']))}")
    if "result" in safe:
        return _result_line(safe)
    return update_line(MISSING, safe)


def raw_line(text) -> str:
    """`RAW <clipped, masked text>`: a stored line this renderer cannot parse.

    `RAW` is a label, not an absence (`R-A-01` (d)): its payload is the line
    through the same gate every other field goes through - `redact_text` first,
    then `clip()` - so even an empty stored line prints `-` rather than a
    label-only line. The order is not cosmetic: this is the single funnel of the
    unparsable shapes, so masking here reaches `render_stream`,
    `render_text_line`, `external.render_external` and the monitoring tail at
    once, and a line written before a rule landed cannot print its secret on any
    of them (`R-A-03`).
    """
    return f"RAW {clip(redact_text(text)) or MISSING}"


def render(records, last=None, width=None):
    """Render transcript records as one labelled line per record (`R-A-01`).

    `width` is the `fit` budget: None (the canonical default) means no width,
    `TRANSCRIPT_WIDTH` is what the CLI, `--follow` and the MCP tool pass.
    """
    if last is not None:
        records = records[-last:]
    return [fit(_render_record(record), width) for record in records]


def render_stream(entries, last=None, width=None):
    """Render a stored transcript in file order, `RAW` included (`R-A-01` (d)).

    `entries` is what `read_transcript_details` returns: `{"record": ...}` and
    `{"raw": line}` items, so a stored line this renderer cannot parse keeps
    its place in the timeline instead of vanishing from it.
    """
    lines = [fit(_render_record(entry["record"]), width) if "record" in entry
             else fit(raw_line(entry["raw"]), width) for entry in entries]
    if last is not None:
        lines = lines[-last:]
    return lines


def render_text_line(line: str, width=None) -> str:
    """Render one stored JSONL line, and label `RAW` a line that is not JSON.

    The line is printable UTF-8 (`R-OG-30.3`): a control, a format character or a
    bidirectional override in a stored value shows as `?`.
    """
    try:
        record = json.loads(line)
    except ValueError:
        return textsafe.printable(fit(raw_line(line), width))
    return textsafe.printable(render([record], width=width)[0])


def render_text_lines(text: str, last=None, width=None):
    """Render a JSONL text blob (e.g. a live-tail delta) as readable lines."""
    lines = [line for line in text.splitlines() if line.strip()]
    if last is not None:
        lines = lines[-last:]
    return [render_text_line(line, width) for line in lines]
