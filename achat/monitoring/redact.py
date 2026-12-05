"""Redaction of every stored and rendered text, before persistence and at read.

``spec:17`` governs the write side and ``spec:24``'s "résultat complet" means
complete *but redacted*, so :func:`redact` runs on the transcript keys and
payload, on ``attempts.result``, on the run intention and on both log handlers,
and it is applied again at read time on every surface.

Pattern redaction is best-effort and the documentation says exactly that:
"redacted on every read path", never "no secrets at rest".
"""

import logging
import re

REDACTED = "***REDACTED***"

SECRET_KEYS = frozenset(
    {
        "password",
        "passwd",
        "pwd",
        "secret",
        "secrets",
        "client_secret",
        "token",
        "access_token",
        "refresh_token",
        "id_token",
        "api_key",
        "apikey",
        "api-key",
        "authorization",
        "auth",
        "private_key",
        "session_key",
        "cookie",
        "set-cookie",
    }
)

_BEARER = re.compile(r"(?i)\b(bearer)\s+[A-Za-z0-9._\-+/=]{8,}")
# A Digest credential set is one line of ``key=value`` pairs; masking only its
# first token would leave ``response=…``, the actual credential, in place.
_DIGEST_HEADER = re.compile(
    r"(?i)\b(authorization|proxy-authorization)\b(\s*[:=]\s*)(digest)\s+[^\n]*"
)
_DIGEST_SET = re.compile(r"(?i)\b(digest)\s+\S*=[^\n]*")
_SCHEME = re.compile(r"(?i)\b(basic|digest)\s+(\S+)")
_ASSIGNMENT = re.compile(
    r"(?i)\b(password|passwd|pwd|secret|token|api[_-]?key|apikey|authorization|auth)\b"
    r"(\s*[:=]\s*)((?:bearer|basic|digest|token)\s+)?(\S+)"
)
_JWT = re.compile(r"\beyJ[A-Za-z0-9._\-]{8,}")
_URL_USERINFO = re.compile(r"(?i)\b([a-z][a-z0-9+.\-]*://)[^/\s:@]+:[^/\s@]+@")
_PREFIXED = re.compile(r"\b(?:sk-[A-Za-z0-9_\-]{8,}|(?:ghp_|github_pat_)[A-Za-z0-9_]{8,})")
CREDENTIAL_PUNCTUATION = frozenset("+/=-_~")


def looks_like_credential(token):
    """True when a token after a scheme word is a value, not ordinary prose.

    A Basic credential is base64, so it is long and almost always carries a digit
    or a padding character; an English word that merely follows "Basic" or
    "Digest" ("authentication", "algorithm") is letters only. A quoted value is a
    credential by construction: that is how a header or a command line carries
    one. The known miss is a letters-only base64 value, which no shape test can
    tell from a word - it stays the documented best-effort limit.
    """

    text = str(token).strip()
    if len(text) >= 2 and text[0] == text[-1] and text[0] in "\"'":
        return True
    return any(character.isdigit() or character in CREDENTIAL_PUNCTUATION for character in text)


def _mask_scheme(match):
    """Mask the value after a bare scheme word, keeping the scheme and any quote."""

    scheme, token = match.group(1), match.group(2)
    if not looks_like_credential(token):
        return match.group(0)
    trailer = token[-1] if token[-1] in "\"'" else ""
    return scheme + " " + REDACTED + trailer


def redact_text(text):
    """Mask secret-looking assignments and tokens in one free-text value.

    The header forms come first: an assignment pattern applied alone would
    consume only the scheme word and leave the credential behind, which is how
    ``Authorization: Bearer <credential>`` used to persist. A Digest credential
    set is masked to the end of its line, with or without an ``authorization``
    keyword. A bare scheme word is masked only when what follows it looks like a
    credential, so "Basic authentication is required" stays intact. The
    assignment pattern then also tolerates a scheme word, so ``token=Bearer …``
    and ``Authorization: Basic …`` are covered as well.
    """

    if not isinstance(text, str):
        return text
    masked = _DIGEST_HEADER.sub(
        lambda match: match.group(1) + match.group(2) + match.group(3) + " " + REDACTED,
        text,
    )
    masked = _DIGEST_SET.sub(lambda match: match.group(1) + " " + REDACTED, masked)
    masked = _BEARER.sub(lambda match: match.group(1) + " " + REDACTED, masked)
    masked = _SCHEME.sub(_mask_scheme, masked)
    masked = _ASSIGNMENT.sub(
        lambda match: match.group(1)
        + match.group(2)
        + (match.group(3) or "")
        + REDACTED,
        masked,
    )
    masked = _JWT.sub(REDACTED, masked)
    masked = _URL_USERINFO.sub(lambda match: match.group(1) + REDACTED + "@", masked)
    masked = _PREFIXED.sub(REDACTED, masked)
    return masked


def redact(value):
    """Redact a whole record: a secret key's value, or any string's patterns."""

    if isinstance(value, dict):
        return {
            key: (REDACTED if str(key).lower() in SECRET_KEYS else redact(item))
            for key, item in value.items()
        }
    if isinstance(value, list):
        return [redact(item) for item in value]
    if isinstance(value, tuple):
        return tuple(redact(item) for item in value)
    if isinstance(value, str):
        return redact_text(value)
    return value


class RedactionFilter(logging.Filter):
    """Apply :func:`redact_text` to a record's rendered message."""

    def filter(self, record):
        record.msg = redact_text(record.getMessage())
        record.args = ()
        return True


def safe(text):
    """A value that is safe to print: non-printables collapsed, then redacted."""

    from .presentation import printable

    return redact_text(printable(text))
