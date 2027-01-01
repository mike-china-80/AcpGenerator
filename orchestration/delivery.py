"""Delivery: merge a finished task branch into the integration branch, push, and
cut a release.

The agent commits its work on the `task/*` branch (with the Mistral Vibe
trailer); the console commits one file only, the run plan. Delivery only fetches, merges `--no-ff` into
the integration branch in a temporary worktree, pushes, verifies the published
ref with `ls-remote`, and optionally creates the `vX.Y.Z` release branch +
annotated tag at the published commit.

The integration branch is **resolved, never assumed** (spec Part A section 11.1,
amendment S1-16). :func:`resolve_integration_branch` walks, in this order: the
explicit branch argument, `git ls-remote --symref origin HEAD`, then
`git symbolic-ref --short refs/remotes/origin/HEAD`, and fails closed with a
coded :class:`DeliveryError` when none of them names a branch. This differs from
clone to clone, so no branch name is written into this module and no default is
guessed.

Used automatically by `start` when a run completes on a `task/*` branch (the
release version is detected from the run request via "release vX.Y.Z"), and
manually via `python -m orchestration deliver [--release vX.Y.Z] [--no-push]`.
After a verified push, the local checkout is also synced: `checkout
<integration branch>` + `--ff-only` merge of `origin/<integration branch>`, so
the local clone follows the remote.
"""

import datetime
import os
import re
import subprocess
import tempfile
import zoneinfo
from pathlib import Path

from . import pins, transcripts
from .bridge import LAUNCH_ENV_KEYS, spawnable_executable
from .control import INTERRUPT


class DeliveryError(Exception):
    pass


RELEASE_RE = re.compile(r"release\s+v(\d+\.\d+\.\d+)", re.IGNORECASE)

# The first row of the version table of the release authority (`R-OG-25.1`):
# ``| `vX.Y.Z` | date | change |``. The table sits under its own heading, English or
# French, so the mirror is read by the same rule.
VERSION_TABLE_HEADINGS = ("## Version and changelog", "## Version et journal des changements")
VERSION_ROW_RE = re.compile(r"^\|\s*`v(\d+\.\d+\.\d+)`\s*\|", re.MULTILINE)

# The release authority (`R-OG-25.1`): the working specification pair in `spec/`.
# The path literals live in `pins.py` and are aliased here, so the tree holds one
# literal per file.
AUTHORITY_SPEC_PATH = pins.AUTHORITY_PATH
MIRROR_SPEC_PATH = pins.MIRROR_PATH

# Stable codes carried by DeliveryError messages, one per refusal.
BRANCH_INVALID = "E-DELIVERY-BRANCH-INVALID"
BRANCH_UNRESOLVED = "E-DELIVERY-BRANCH-UNRESOLVED"

#: `R-A-62`/`F16`: the two sentences the delivery's `git` child can be refused
#: with. Neither names a path, an operand or an environment variable's value: a
#: refusal is one line a window can show.
NO_GIT = "E-DELIVERY-NO-GIT"
GIT_TIMEOUT = "E-DELIVERY-GIT-TIMEOUT"
REFUSAL_NO_GIT = "git is not an absolute executable on this machine, so no delivery step could run."
REFUSAL_GIT_TIMEOUT = "git did not answer inside the delivery's time limit; nothing was merged or pushed."
#: `R-OG-83.5`: the code of a `git` child that answered non-zero. The stub git
#: of the tests refuses the push under it, so a failed delivery is identifiable
#: by its code instead of by parsing a sentence.
GIT_COMMAND_FAILED = "E-DELIVERY-GIT-COMMAND"
#: A credential prompt must fail the delivery, never wait for a person, and the
#: child gets the console's own allowlist (`R-OG-11.3`, `L13`) plus this marker -
#: never the process environment, which carries the operator's tokens.
GIT_TERMINAL_PROMPT = "0"
#: `R-OG-85.1`: the only variables a Windows git child receives beyond the closed
#: allowlist. Measured with `git push --dry-run origin main` and the v2.9.7
#: environment (fails): `USERPROFILE` alone, `TEMP` alone or `TMP` alone makes the
#: push reach the remote; `LOCALAPPDATA`, `APPDATA` or `ProgramData` alone change
#: nothing, so they stay out. Without a profile and a temporary folder Git
#: Credential Manager fell back to `C:\Windows\system-commandline-sentinel-files`.
#: None of these is a secret; the tuple is closed and never widened by a caller.
GIT_WINDOWS_ENV_KEYS = ("USERPROFILE", "TEMP", "TMP")


def _windows_home(source):
    """The value `HOME` takes on Windows when the process never set it.

    Windows sets `USERPROFILE` (or `HOMEDRIVE`+`HOMEPATH`), not `HOME`, and the
    allowlist admits neither of those spellings - so a child spawned from a
    Windows console would receive no home at all and `git` could not find the
    user's `.gitconfig` and credential helper. Only the *value* is read here:
    `USERPROFILE` is not on the allowlist and is never passed on, it supplies
    the value of the allowlisted `HOME`.
    """

    profile = source.get("USERPROFILE")
    if profile:
        return profile
    drive, path = source.get("HOMEDRIVE"), source.get("HOMEPATH")
    if drive and path:
        return drive + path
    return None


def git_environment(environ=None):
    """The environment one `git` child receives: the allowlist plus its marker.

    `R-OG-83.1`: the keys are exactly the closed allowlist
    (`bridge.LAUNCH_ENV_KEYS`) plus `GIT_TERMINAL_PROMPT=0` - never the process
    environment, which carries the operator's tokens, and never a shell string
    (`GIT_ASKPASS` and its kin stay out). On Windows, when the process set no
    `HOME`, the allowlisted `HOME` is derived from `USERPROFILE` (or
    `HOMEDRIVE`+`HOMEPATH`) so `git` finds the user's `.gitconfig` and
    credential helper: the v2.9.6 delivery failed with "could not read
    Username for 'https://github.com'" because the child had no home and
    therefore no credential helper. `GIT_TERMINAL_PROMPT=0` disables only the
    interactive prompt, not the credential helper, which is what should
    authenticate the push. `R-OG-85.1`: the v2.9.7 child still failed with
    "Access to the path 'C:\\Windows\\system-commandline-sentinel-files' is
    denied", because the credential manager had neither a profile nor a
    temporary folder; on Windows only, `USERPROFILE`, `TEMP` and `TMP`
    (`GIT_WINDOWS_ENV_KEYS`, each non-secret, copied from the process
    environment) join the child.
    """

    source = os.environ if environ is None else environ
    environment = {name: source[name] for name in LAUNCH_ENV_KEYS if name in source}
    if os.name == "nt" and "HOME" not in environment:
        home = _windows_home(source)
        if home:
            environment["HOME"] = home
    if os.name == "nt":
        for name in GIT_WINDOWS_ENV_KEYS:
            if source.get(name):
                environment[name] = source[name]
    environment["GIT_TERMINAL_PROMPT"] = GIT_TERMINAL_PROMPT
    return environment

# The two branch probes of spec Part A section 11.1, in resolution order.
LS_REMOTE_SYMREF = ("ls-remote", "--symref", "origin", "HEAD")
SYMBOLIC_REF_REMOTE_HEAD = ("symbolic-ref", "--short", "refs/remotes/origin/HEAD")

# Ref spellings the probes print, and the shape of a name we accept back.
LOCAL_HEADS_PREFIX = "refs/heads/"
REMOTE_ORIGIN_PREFIX = "refs/remotes/origin/"
SHORT_ORIGIN_PREFIX = "origin/"
BRANCH_NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._+/-]{0,199}$")

# v2.6.0 (`R-OG-21`): every new request begins on its own `task/<id>` branch,
# created from the latest `origin/<default>` before the first step. Four decisions
# are frozen here so no caller can restate them: the prefix, the ceiling on every
# git child (the fetch a launch runs is bounded, and the client's timeout sits
# above it), the slug's own length, and the closed set of provenances recorded
# beside the branch.
TASK_PREFIX = "task/"
GIT_TIMEOUT_SECONDS = 120
BRANCH_SLUG_LENGTH = 48
#: The closed set `runs.branch_source` carries: an explicit name from `--branch`
#: or the window's field, a name derived from the request, or that name suffixed
#: because it was already taken.
BRANCH_SOURCES = ("explicit", "derived", "suffixed")

#: `R-OG-21.2`'s three refusals, each one literal sentence naming no path: a
#: refusal an operator cannot read is the same as a control that does nothing.
REFUSAL_UNCOMMITTED = (
    "Uncommitted changes in the working tree; commit or stash them before a "
    "request begins, because a task branch starts from a clean checkout."
)
REFUSAL_RUNNING = (
    "Another run is running on this checkout; let it finish or stop it before a "
    "new request begins."
)
REFUSAL_ORIGIN = (
    "Cannot reach origin; a task branch is created from the latest fetched "
    "origin branch and this checkout has none."
)
BRANCH_TAKEN_REFUSAL = (
    "A run already records this branch; one branch carries one run, so name "
    "another or let the console derive one."
)
#: `R-OG-21.1`: the refusals of a name that would reach a `git` child. The
#: predicate is this module's own (`BRANCH_NAME_RE` plus the four shapes git
#: itself refuses), so an operand is refused **before** any child is spawned.
REFUSAL_BRANCH_NAME = (
    "[E-DELIVERY-BRANCH-INVALID] a branch name is a letter or a digit first, then "
    "letters, digits, dot, dash, underscore, plus or slash, with no '..' and no "
    "trailing slash or '.lock'; refusing to create one from that value."
)


def _refusable_branch_name(name) -> bool:
    """Whether `name` must be refused before a child runs (`R-OG-21.1`).

    The shapes `git` itself refuses are decided here, so a refusal never depends on
    a child's stderr (`F4`): a trailing dot (`task/a.`), an empty component
    (`task/a//b`), a component beginning with a dot (`task/a/.b`), a component
    ending in `.lock`, and the separator rules of `BRANCH_NAME_RE`.
    """

    if not name or len(name) > 200 or ".." in name:
        return True
    if name.startswith("-") or name.endswith("/") or name.endswith(".lock"):
        return True
    if BRANCH_NAME_RE.match(name) is None:
        return True
    for component in name.split("/"):
        if not component or component.startswith(".") or component.endswith("."):
            return True
        if component.endswith(".lock") or component == "@":
            return True
    return False


def _ref_format_admits(workspace, name, git) -> bool:
    """Whether `git check-ref-format --branch` admits `name` (`R-A-61`).

    The clause names that child, so it runs - before any fetch and before the
    creation, because its verdict is what the clause is about. It is read-only and
    prints the normalised name, which this build does not use: what it answers is
    the verdict. A host whose `git` cannot answer leaves the refusal to
    :func:`_refusable_branch_name`, which carries the same shapes.
    """

    try:
        result = git(Path(workspace), "check-ref-format", "--branch", name, check=False)
    except (OSError, subprocess.SubprocessError, DeliveryError):
        return True
    return getattr(result, "returncode", 0) == 0


def is_git_repository(workspace, git_fn=None):
    """Whether `workspace` is inside a git work tree (`R-OG-21.1`).

    A launch outside a repository has no branch to create: the console records
    none and the run proceeds, which is the state every fixture workspace is in.
    """

    git = git_fn or default_git
    try:
        result = git(Path(workspace), "rev-parse", "--is-inside-work-tree", check=False)
    except (OSError, DeliveryError):
        return False
    return result.returncode == 0 and result.stdout.strip() == "true"


def current_branch(workspace, git_fn=None):
    """The branch this checkout is on, or ``None`` for a detached head."""

    git = git_fn or default_git
    try:
        return git(Path(workspace), "branch", "--show-current", check=False).stdout.strip() or None
    except (OSError, DeliveryError):
        return None


def derive_branch_name(request, run_id=None) -> str:
    """The `task/<id>` name a request asks for (`R-OG-21.1`).

    The release token when the request names one, because that is the name the
    release will be read under, and otherwise a slug of the request's first
    words. The name is always inside `task/`, so a launch never lands on the
    integration branch by accident.
    """

    release = detect_release(request)
    if release:
        return f"{TASK_PREFIX}{release}"
    words = re.findall(r"[a-z0-9]+", (request or "").lower())
    slug = "-".join(words)[:BRANCH_SLUG_LENGTH].strip("-")
    if not slug:
        slug = run_id or "request"
    return f"{TASK_PREFIX}{slug}"


def _branch_taken(workspace, name, git):
    """Whether `name` already exists locally or on `origin`."""

    for ref in (f"{LOCAL_HEADS_PREFIX}{name}", f"{REMOTE_ORIGIN_PREFIX}{name}"):
        if git(workspace, "rev-parse", "--verify", "--quiet", ref, check=False).returncode == 0:
            return True
    return False


def create_task_branch(workspace, request, run_id=None, name=None, git_fn=None,
                       running_fn=None, log=None):
    """Begin one request on its own task branch (`R-OG-21.1`, `R-OG-21.2`).

    Order, and every step of it observable: the three refusals first - a dirty
    tree, another run on this checkout, an unreachable `origin` - then the name,
    validated before any child runs, then the fetch, then the creation from
    `origin/<default>` resolved by :func:`resolve_integration_branch` (never a
    branch name written from memory).

    A name that already exists, locally or on `origin`, gains the run id as a
    suffix and no existing branch is reused or moved: `git branch` refuses a
    second branch of one name, so a reused name would move work nobody asked to
    move. Returns the record the caller stores with the run: the branch, how it
    was named, the integration branch it came from and that branch's tip.
    """

    git = git_fn or default_git
    workspace = Path(workspace)
    log = log or (lambda message: None)
    if git(workspace, "status", "--porcelain").stdout.strip():
        raise DeliveryError(REFUSAL_UNCOMMITTED)
    if running_fn is not None and running_fn():
        raise DeliveryError(REFUSAL_RUNNING)
    explicit = (name or "").strip()
    if explicit and _refusable_branch_name(explicit):
        raise DeliveryError(REFUSAL_BRANCH_NAME)
    if explicit and not _ref_format_admits(workspace, explicit, git):
        raise DeliveryError(REFUSAL_BRANCH_NAME)
    integration = resolve_integration_branch(workspace, git_fn=git)
    base = f"origin/{integration}"
    fetched = git(workspace, "fetch", "origin", check=False)
    if fetched.returncode != 0:
        raise DeliveryError(REFUSAL_ORIGIN)
    tip = git(workspace, "rev-parse", base, check=False)
    if tip.returncode != 0:
        raise DeliveryError(REFUSAL_ORIGIN)
    source = "explicit" if explicit else "derived"
    branch = explicit or derive_branch_name(request, run_id)
    if _branch_taken(workspace, branch, git):
        branch, source = f"{branch}-{run_id}", "suffixed"
        if _branch_taken(workspace, branch, git):
            raise DeliveryError(REFUSAL_BRANCH_NAME)
    git(workspace, "checkout", "-b", branch, base)
    log(f"launch: task branch {branch} created from {base} ({source})")
    return {
        "branch": branch,
        "branch_source": source,
        "integration": integration,
        "tip": tip.stdout.strip(),
    }


def check_run_branch(workspace, run, git_fn=None):
    """Refuse a resume from a checkout on another branch (`R-OG-21.3`).

    A resume or a retry continues the run's own work, and that work is the tree
    of the branch the run began on. The refusal names both branches and nothing
    else - no path, no operand beyond the two names - and a run that recorded no
    branch (every run written before this release) is not refused for it.
    """

    recorded = run["branch"] if "branch" in run.keys() else None
    if not recorded or not is_git_repository(workspace, git_fn):
        return None
    current = current_branch(workspace, git_fn)
    if current is None or current == recorded:
        return None
    raise DeliveryError(
        f"Run {run['id']} began on branch {recorded}; this checkout is on "
        f"{current}. Check out {recorded} and resume again."
    )


def _first_version_row(text, headings):
    """The version of the first row of the version table under one of ``headings``."""

    for heading in headings:
        start = text.find(heading + "\n")
        if start < 0:
            continue
        section = text[start + len(heading):]
        end = re.search(r"^## ", section, re.MULTILINE)
        body = section[: end.start()] if end else section
        match = VERSION_ROW_RE.search(body)
        return f"v{match.group(1)}" if match else None
    return None


def spec_release(workspace):
    """The release version: the first row of the version table of `AUTHORITY_SPEC_PATH`.

    `--release` takes no argument and resolves to this value. The delivery reads
    no other file for the version (`R-OG-25.1`); a missing file or table gives
    ``None`` and :func:`check_authority_mirror` names what is wrong.
    """
    try:
        text = (Path(workspace) / AUTHORITY_SPEC_PATH).read_text(encoding="utf-8")
    except OSError:
        return None
    return _first_version_row(text, VERSION_TABLE_HEADINGS[:1])


def check_authority_mirror(workspace):
    """Stop before any merge when the mirror disagrees with the authority (`R-OG-25.1`).

    Raises :class:`DeliveryError` naming both files when the French mirror carries
    another first version, or when either file has no `vX.Y.Z` first row. A
    target project that is not the console's own repository never reaches it
    (`R-OG-24.5`): the caller decides which repository it checks.
    """
    authority = Path(workspace) / AUTHORITY_SPEC_PATH
    mirror = Path(workspace) / MIRROR_SPEC_PATH
    names = f"{AUTHORITY_SPEC_PATH.as_posix()} and {MIRROR_SPEC_PATH.as_posix()}"
    try:
        english = authority.read_text(encoding="utf-8")
        french = mirror.read_text(encoding="utf-8")
    except OSError as exc:
        raise DeliveryError(f"E-DELIVERY-AUTHORITY: cannot read {names} ({exc.strerror}).") from exc
    first = _first_version_row(english, VERSION_TABLE_HEADINGS[:1])
    second = _first_version_row(french, VERSION_TABLE_HEADINGS[1:])
    if first is None or second is None:
        raise DeliveryError(
            f"E-DELIVERY-AUTHORITY: {names} must each carry a vX.Y.Z first row in the "
            "version table; one does not."
        )
    if first != second:
        raise DeliveryError(
            f"E-DELIVERY-AUTHORITY: {AUTHORITY_SPEC_PATH.as_posix()} says {first} and "
            f"{MIRROR_SPEC_PATH.as_posix()} says {second}; they must agree."
        )
    return first

MERGE_MESSAGE = (
    "Merge {branch}: delivered by the orchestration console\n\n"
    "Generated by Mistral Vibe.\n"
    "Co-Authored-By: Mistral Vibe <vibe@mistral.ai>"
)


def detect_release(request):
    """Extract a `release vX.Y.Z` marker from a run request, if present."""
    match = RELEASE_RE.search(request or "")
    return f"v{match.group(1)}" if match else None


#: Decision D-12: what a delivery reason never keeps - a remote URL, a credential
#: pair, an absolute path (Windows drive or POSIX root).
_URL_RE = re.compile(r"[A-Za-z][A-Za-z0-9+.-]*://[^\s'\"<>]+")
_CREDENTIAL_RE = re.compile(r"[^\s/:@]+:[^\s@]+@")
_WINDOWS_PATH_RE = re.compile(r"[A-Za-z]:[\\/](?:[^\s'\"<>|]+)")
_POSIX_PATH_RE = re.compile(r"(?<![\w:.-])/(?:[\w.-]+/)*[\w.-]+")


#: The first words of a failure that happened after the merge was published.
RELEASE_FAILED_MARK = "release publication failed for "


def sanitize_reason(text, limit=500):
    """The coded, sanitized reason a failed delivery stores and prints (decision D-12).

    The git child's own words keep their gist - what failed and why stays
    diagnosable - but a remote URL, a credential pair and an absolute path are
    replaced by `<url>`, `<credential>` and `<path>`, and the result is bounded.
    A reason that already holds none of those passes through unchanged.
    """

    text = _URL_RE.sub("<url>", str(text))
    text = _CREDENTIAL_RE.sub("<credential>@", text)
    text = _WINDOWS_PATH_RE.sub("<path>", text)
    text = _POSIX_PATH_RE.sub("<path>", text)
    return cut_lines(text, limit)


def cut_lines(text, limit):
    """``text`` within ``limit``; a text of several lines loses whole ones, never half a command."""

    if len(text) <= limit:
        return text
    head = text[:limit + 1]
    return head.rsplit("\n", 1)[0] if "\n" in head else text[:limit]


def default_git(workspace, *args, check=True):
    """One `git` child: absolute, bounded, and handed the minimal environment.

    `R-A-62`/`F16`: the resolver this tier shares with every other child
    (`orchestration.bridge.spawnable_executable`) names the executable, so a `git`
    dropped into the operator's checkout is never the one that runs, and a machine
    with no `git` is refused in one sentence instead of failing as an `OSError`.
    The environment is the console's allowlist plus `GIT_TERMINAL_PROMPT`, so a
    credential in this process is not handed to the child and a prompt fails the
    delivery instead of waiting for a person. A child that answers non-zero
    raises the coded `GIT_COMMAND_FAILED` (`R-OG-83.5`), its reason sanitized
    (decision D-12): the gist of the child's own words, never a raw URL, path or
    credential.
    """

    executable = spawnable_executable("git")
    if not executable:
        raise DeliveryError(REFUSAL_NO_GIT)
    try:
        result = subprocess.run(
            [executable, "-C", str(workspace), *args], capture_output=True, text=True,
            encoding="utf-8", errors="replace",
            stdin=subprocess.DEVNULL, env=git_environment(),
            # `R-OG-21.1` bounds the fetch a launch runs: one child, one ceiling, so a
            # remote that never answers cannot hold a launch open. The client's own
            # timeout sits above this one.
            timeout=GIT_TIMEOUT_SECONDS,
        )
    except subprocess.TimeoutExpired:
        raise DeliveryError(REFUSAL_GIT_TIMEOUT)
    if check and result.returncode != 0:
        detail = (result.stderr or result.stdout).strip()
        raise DeliveryError(sanitize_reason(
            f"[{GIT_COMMAND_FAILED}] git {' '.join(args)} failed: {detail}"))
    return result

def current_task_branch(workspace, git_fn=None):
    """The current branch if it is a task/* branch in a git repo, else None."""
    git = git_fn or default_git
    try:
        branch = git(Path(workspace), "branch", "--show-current", check=False).stdout.strip()
    except OSError:
        return None
    return branch if branch.startswith("task/") else None


USAGE_LIMIT_PATTERN = re.compile(r"You've hit your [^\r\n]*?limit[^\r\n]*", re.IGNORECASE)
# `R-OG-50.2`: the structured form, a `usage_limit` error ("out of ... allowance") that
# carries `resetAt` in ISO 8601. The timestamp is part of the pattern, so a plan that
# merely *talks about* the form is not taken for a notice.
RESET_AT_PATTERN = re.compile(
    r"resetAt\W{1,6}(\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}(?::\d{2}(?:\.\d+)?)?(?:Z|[+-]\d{2}:?\d{2})?)",
    re.IGNORECASE,
)
STRUCTURED_LIMIT_PATTERN = re.compile(
    r"usage_limit|out of [^\r\n]{0,80}?allowance", re.IGNORECASE
)
# `resets 1am (Europe/Brussels)`, `resets 5:40pm`, `resets Dec 14, 1am (Europe/Brussels)`.
RESET_TEXT_PATTERN = re.compile(
    r"resets?\s+(?:(?P<month>[A-Za-z]{3,9})\.?\s+(?P<day>\d{1,2})(?:st|nd|rd|th)?,?\s+(?:at\s+)?)?"
    r"(?P<hour>\d{1,2})(?::(?P<minute>\d{2}))?\s*(?P<half>[ap])\.?m\.?"
    r"(?:\s*\((?P<zone>[^)\r\n]+)\))?",
    re.IGNORECASE,
)
MONTHS = {name: number for number, name in enumerate(
    ("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"), 1)}


def usage_limit_message(result):
    """The usage-limit line an agent printed (for example "You've hit your 5-hour limit
    ... resets 5:40pm"), or None when the result is not a usage-limit failure."""
    text = result if isinstance(result, str) else str(result or "")
    match = USAGE_LIMIT_PATTERN.search(text)
    if match:
        return match.group(0).strip()
    reset = RESET_AT_PATTERN.search(text)
    if reset and STRUCTURED_LIMIT_PATTERN.search(text):
        start = text.rfind("\n", 0, reset.start()) + 1
        end = text.find("\n", reset.end())
        return text[start:end if end >= 0 else len(text)].strip()[:300]
    return None


def _zone_for(name, tz_resolver):
    """The zone ``name`` names, or ``None`` when this host cannot resolve it."""
    resolver = tz_resolver or zoneinfo.ZoneInfo
    try:
        return resolver(name.strip())
    except (zoneinfo.ZoneInfoNotFoundError, ValueError, KeyError, OSError):
        return None


def usage_limit_reset(result, now, tz_resolver=None):
    """``(reset, note)``: when a usage limit resets, from the notice in ``result`` (`R-OG-50.2`).

    ``now`` is an aware datetime (the console's clock). ``reset`` is an aware datetime
    strictly after ``now`` for a clock time (`resets 1am` is the next 1 am, so across
    midnight it is tomorrow's), the dated form's own day (the next year when the date
    has already gone by, so a change of year works), or the ``resetAt`` instant. A named
    zone this host cannot resolve falls back to the host's local time and ``note`` says
    so. ``reset`` is ``None`` when the notice carries no readable time, and the caller
    stops the run as `R-OG-37.1` does.
    """

    text = result if isinstance(result, str) else str(result or "")
    if not usage_limit_message(text):
        return None, None
    structured = RESET_AT_PATTERN.search(text)
    if structured and not USAGE_LIMIT_PATTERN.search(text):
        stamp = structured.group(1).replace(" ", "T")
        if stamp.endswith("Z"):
            stamp = stamp[:-1] + "+00:00"
        try:
            moment = datetime.datetime.fromisoformat(stamp)
        except ValueError:
            return None, None
        if moment.tzinfo is None:
            moment = moment.replace(tzinfo=now.astimezone().tzinfo)
        return moment, None
    found = RESET_TEXT_PATTERN.search(text)
    if not found:
        return None, None
    hour = int(found.group("hour"))
    minute = int(found.group("minute") or 0)
    if not 1 <= hour <= 12 or minute > 59:
        return None, None
    hour = hour % 12 + (12 if found.group("half").lower() == "p" else 0)
    note = None
    zone = None
    if found.group("zone"):
        zone = _zone_for(found.group("zone"), tz_resolver)
        if zone is None:
            note = (f"The time zone {found.group('zone').strip()!r} cannot be resolved on this "
                    "host; the reset time is read in the host's local time.")
    if zone is None:
        zone = now.astimezone().tzinfo
    local_now = now.astimezone(zone)
    try:
        if found.group("month"):
            month = MONTHS.get(found.group("month")[:3].lower())
            if month is None:
                return None, None
            moment = local_now.replace(month=month, day=int(found.group("day")), hour=hour,
                                       minute=minute, second=0, microsecond=0)
            if moment < local_now - datetime.timedelta(days=1):
                moment = moment.replace(year=moment.year + 1)
        else:
            moment = local_now.replace(hour=hour, minute=minute, second=0, microsecond=0)
            if moment <= local_now:
                moment = (moment.replace(tzinfo=None) + datetime.timedelta(days=1)).replace(tzinfo=zone)
    except ValueError:
        return None, None
    return moment, note


def record_plan(workspace, run, step, status, message, git_fn=None, log=print):
    """Write the plan an agent returned to `docs/plans/` (spec Part A section 11.6).

    The final message is redacted and written without its `OUTCOME:` line. On a
    `task/*` branch that one file is committed by path, so delivery still finds a
    clean worktree. Best-effort: a plan that cannot be written or committed is
    reported and never fails the step.
    """
    body = "\n".join(
        line for line in (message or "").splitlines()
        if not line.lstrip().upper().startswith("OUTCOME:")
    ).strip()
    if not body or usage_limit_message(body):
        # A usage-limit notice is not a plan: it must not overwrite the plan already recorded.
        return None
    relative = Path("docs") / "plans" / f"run-{run['id']}-plan.md"
    name = relative.as_posix()
    text = (
        f"# Plan of run {run['id']}\n\n"
        f"Written by the orchestration console from the `{step}` step ({status}), "
        f"phase {run['phase']}.\n\n"
        f"## Request\n\n{run['request'].strip()}\n\n## Plan\n\n{body}\n"
    )
    git = git_fn or default_git
    try:
        path = Path(workspace) / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(transcripts.redact_text(text), encoding="utf-8", newline="\n")
        log(f"{step}: plan written to {name}")
        if current_task_branch(workspace, git):
            git(workspace, "add", "--", name)
            if git(workspace, "diff", "--cached", "--quiet", "--", name, check=False).returncode:
                git(workspace, "commit", "-m", f"docs(plan): run {run['id']}, {step}", "--", name)
    except (DeliveryError, OSError) as exc:
        log(f"{step}: plan file not recorded ({exc})")
    return relative


#: The read-only steps and the report file each one writes (`R-OG-98`, L11).
REPORT_STEPS = ("review", "validate")
_RUN_ID_RE = re.compile(r"[0-9a-f]{12}")
_REPORT_PATH_RE = re.compile(r"docs/plans/run-([0-9a-f]{12})-(review|validate)\.md")


def record_report(workspace, run, step, status, git_fn=None, log=print):
    """Commit the report a read-only step wrote (`R-OG-98`, L11).

    ``review`` and ``validate`` run read-only with git denied, so the report each writes,
    ``docs/plans/run-<id>-<step>.md``, stays untracked and blocks the delivery. After the step
    passes, on a ``task/*`` branch, the console commits that one file by explicit path (never
    ``git add -A``); the run id must be 12 hex digits. Best-effort: a failure is logged, the step
    is not failed, and the delivery refusal then names the file and the command.
    """

    if step not in REPORT_STEPS or status != "passed":
        return None
    run_id = str(run.get("id") if hasattr(run, "get") else run["id"])
    if not _RUN_ID_RE.fullmatch(run_id):
        log(f"{step}: report not committed (the run id is not 12 hex digits)")
        return None
    relative = Path("docs") / "plans" / f"run-{run_id}-{step}.md"
    name = relative.as_posix()
    path = Path(workspace) / relative
    if not path.is_file() or path.is_symlink():
        return None
    git = git_fn or default_git
    try:
        if not current_task_branch(workspace, git):
            return None
        # The agent wrote this file: a token or a home path it quoted is not committed.
        text = path.read_bytes().decode("utf-8", errors="replace")
        redacted = transcripts.redact_text(text)
        if redacted != text:
            path.write_bytes(redacted.encode("utf-8"))
        git(workspace, "add", "--", name)
        if git(workspace, "diff", "--cached", "--quiet", "--", name, check=False).returncode:
            message = ["commit", "-m", f"docs(plan): run {run_id}, {step} report", "--", name]
            try:
                git(workspace, *message)
            except DeliveryError as exc:
                if "ident" not in str(exc).lower() and "who you are" not in str(exc).lower():
                    raise
                # No identity configured (a bare host): the console commits under its own name.
                git(workspace, "-c", "user.name=AcpGenerator console", "-c", "user.email=console@invalid", *message)
        log(f"{step}: report {name} committed by the console")
    except (DeliveryError, OSError) as exc:
        log(f"{step}: report {name} not committed ({exc}); commit it with: "
            f"git add -- {name} && git commit -m \"docs(plan): {step} report\" -- {name}")
        return None
    return relative


def record_decisions(workspace, run, git_fn=None, log=print):
    """Commit the files the run left before a delivery (`R-OG-98.1`).

    The console appends to the run's decisions file and read-only steps write reports they cannot
    commit, under ``docs/tasks`` or ``docs/plans``. The ``run-<id>-*.md`` files of this run, and
    nothing else, are committed by explicit path, on a ``task/*`` branch only. Best-effort: on a failure the delivery
    refusal names the file.
    """

    run_id = str(run["id"])
    if not _RUN_ID_RE.fullmatch(run_id):
        return
    own = re.compile(rf"docs/(?:tasks|plans)/run-{run_id}-[a-z]+\.md")
    git = git_fn or default_git
    try:
        if not current_task_branch(workspace, git):
            return
        listed = git(workspace, "status", "--porcelain", "--untracked-files=all",
                     "--", "docs/tasks", "docs/plans").stdout.splitlines()
        names = [line[3:].strip() for line in listed if own.fullmatch(line[3:].strip())]
        names = [name for name in names if (Path(workspace) / name).is_file()
                 and not (Path(workspace) / name).is_symlink()]
        if not names:
            return
        for name in names:
            path = Path(workspace) / name
            text = path.read_bytes().decode("utf-8", errors="replace")
            redacted = transcripts.redact_text(text)
            if redacted != text:
                path.write_bytes(redacted.encode("utf-8"))
        git(workspace, "add", "--", *names)
        git(workspace, "commit", "-m", f"docs(run): run {run_id}, files", "--", *names)
        log(f"delivery: {', '.join(names)} committed by the console")
    except (DeliveryError, OSError) as exc:
        log(f"delivery: run files not committed ({exc})")


_SAFE_PATH_RE = re.compile(r"(?!-)[A-Za-z0-9._/-]+")


def unclean_tree_refusal(porcelain):
    """The delivery refusal for an unclean tree: the files, the step that wrote each, one command.

    The operator pastes the command into a shell, so it names step reports only (their names are
    fixed: nothing an agent chose reaches the shell). Any other file is listed and left to them.
    """

    paths = []
    for line in porcelain.splitlines():
        if len(line) > 3:
            path = line[3:].split(" -> ")[-1].strip().strip('"')
            if path:
                paths.append(path)
    lines = ["Uncommitted changes in the worktree; commit them on the task branch first:"]
    reports = [path for path in paths if _REPORT_PATH_RE.fullmatch(path)]
    if reports:
        joined = " ".join(reports)
        lines.append(f'Commit the step reports with one command: git add -- {joined} && git commit -m "docs: commit step files" -- {joined}')
    for path in paths:
        match = _REPORT_PATH_RE.fullmatch(path)
        shown = path if _SAFE_PATH_RE.fullmatch(path) else repr(path)
        lines.append(f"  {shown}  ({'written by the ' + match.group(2) + ' step, which runs read-only' if match else 'not a step report'})")
    if len(reports) < len(paths):
        lines.append("Review each file that is not a step report, then commit or remove it yourself.")
    return "\n".join(lines)


def record_consultations(workspace, run, step, entries, git_fn=None, log=print):
    """Append the questions a step asked the Project Lead, with the answers, to the run's
    decisions file. ``entries`` is the OUTCOME's ``consulted`` list; anything else is ignored."""

    if not isinstance(entries, list):
        return
    lines = []
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        question = " ".join(str(entry.get("question") or "").split())
        answer = " ".join(str(entry.get("answer") or "").split())
        if question:
            lines.append(f"- Question: {question}\n  Answer: {answer or 'not recorded'}")
    if not lines:
        return
    relative = Path("docs") / "tasks" / f"run-{run['id']}-decisions.md"
    name = relative.as_posix()
    git = git_fn or default_git
    try:
        path = Path(workspace) / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8", newline="\n") as handle:
            handle.write(transcripts.redact_text(
                f"\n## Questions to the Project Lead: {step}\n\n" + "\n".join(lines) + "\n"))
        log(f"{step}: {len(lines)} question(s) to the Project Lead recorded in {name}")
        if current_task_branch(workspace, git):
            git(workspace, "add", "--", name)
            git(workspace, "commit", "-m", f"docs(run): questions of {step}", "--", name)
    except (DeliveryError, OSError) as exc:
        log(f"{step}: questions not recorded ({exc})")


def record_reservation(workspace, run, step, result, git_fn=None, log=print):
    """Append findings accepted in dev to the run's decisions file (§11.8)."""
    relative = Path("docs") / "tasks" / f"run-{run['id']}-decisions.md"
    name = relative.as_posix()
    git = git_fn or default_git
    try:
        path = Path(workspace) / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8", newline="\n") as handle:
            handle.write(transcripts.redact_text(
                f"\n## Reservation accepted by the console: {step}\n\n{result.strip()}\n"))
        log(f"{step}: accepted in dev, findings recorded in {name}")
        if current_task_branch(workspace, git):
            git(workspace, "add", "--", name)
            git(workspace, "commit", "-m", f"docs(run): reservations of {step}", "--", name)
    except (DeliveryError, OSError) as exc:
        log(f"{step}: reservation not recorded ({exc})")


def _plausible_branch_name(name):
    """True when `name` is something `git` could use as a branch name."""
    if not name or len(name) > 200 or ".." in name:
        return False
    if name.endswith("/") or name.endswith(".lock"):
        return False
    return BRANCH_NAME_RE.match(name) is not None


def _branch_name(value, prefixes):
    """The branch name carried by `value`, or None.

    `value` is a ref or a short ref as `git` prints it; exactly one of the given
    `prefixes` must match, and the remainder must be a plausible branch name, so
    an unrelated line can never be mistaken for a branch (which would be the
    silent default the specification forbids).
    """
    text = (value or "").strip()
    for prefix in prefixes:
        if text.startswith(prefix):
            name = text[len(prefix):].strip()
            return name if _plausible_branch_name(name) else None
    return None


def _probe(argv, workspace, git):
    """Run one resolution probe; return its stdout, or None when it says nothing."""
    try:
        result = git(workspace, *argv, check=False)
    except OSError:
        return None
    if result.returncode != 0:
        return None
    return result.stdout


def resolve_integration_branch(workspace, branch=None, git_fn=None, log=None):
    """Resolve the integration branch, or raise a coded DeliveryError.

    Order (spec Part A section 11.1): the explicit `branch` argument, then
    `git ls-remote --symref origin HEAD`, then
    `git symbolic-ref --short refs/remotes/origin/HEAD`. The first step that
    yields a value wins; there is no literal and no silent default.
    """
    workspace = Path(workspace)
    git = git_fn or default_git
    if branch:
        explicit = _branch_name(branch, (LOCAL_HEADS_PREFIX, ""))
        if explicit is None:
            raise DeliveryError(
                f"[{BRANCH_INVALID}] the explicit integration branch {branch!r} is not "
                f"a usable branch name; refusing to deliver."
            )
        if log:
            log(f"delivery: integration branch {explicit} (explicit argument)")
        return explicit

    for line in (_probe(LS_REMOTE_SYMREF, workspace, git) or "").splitlines():
        fields = line.split()
        if len(fields) >= 2 and fields[0] == "ref:":
            name = _branch_name(fields[1], (LOCAL_HEADS_PREFIX,))
            if name:
                if log:
                    log(f"delivery: integration branch {name} (from git {' '.join(LS_REMOTE_SYMREF)})")
                return name

    recorded = _branch_name(
        _probe(SYMBOLIC_REF_REMOTE_HEAD, workspace, git),
        (REMOTE_ORIGIN_PREFIX, SHORT_ORIGIN_PREFIX),
    )
    if recorded:
        if log:
            log(f"delivery: integration branch {recorded} (from git {' '.join(SYMBOLIC_REF_REMOTE_HEAD)})")
        return recorded

    raise DeliveryError(
        f"[{BRANCH_UNRESOLVED}] cannot resolve the integration branch: no explicit branch "
        f"was given, `git {' '.join(LS_REMOTE_SYMREF)}` reported no \"{LOCAL_HEADS_PREFIX}\" "
        f"ref line and `git {' '.join(SYMBOLIC_REF_REMOTE_HEAD)}` reported no "
        f"\"{REMOTE_ORIGIN_PREFIX}\" ref; refusing to guess a branch name."
    )


def sync_local_branch(workspace, branch, git_fn=None, log=print):
    """After a verified push, move the local checkout to `branch` and fast-forward it.

    Best-effort: the remote publication is the source of truth; a local sync
    failure must not fail the delivery.
    """
    git = git_fn or default_git
    workspace = Path(workspace)
    current = git(workspace, "branch", "--show-current", check=False).stdout.strip()
    if current and current != branch:
        git(workspace, "checkout", branch)
    git(workspace, "merge", "--ff-only", f"origin/{branch}")
    sha = git(workspace, "rev-parse", "--short", "HEAD").stdout.strip()
    log(f"delivery: local checkout synced to {branch} at {sha}")


def deliver(workspace, release=None, push=True, log=print, git_fn=None, branch=None, resolve_fn=None):
    """Merge the current task branch into the integration branch, push, optionally cut a release.

    `branch` is the explicit integration branch (resolution step 1); when it is
    None the branch is resolved by `resolve_fn`, by default
    :func:`resolve_integration_branch`. Returns the published integration
    commit sha. `git_fn` is injectable for tests.
    """
    run_git = git_fn or default_git

    def git(*args, **options):
        INTERRUPT.check()  # no delivery operation starts after an interrupt (`R-OG-74.1`)
        return run_git(*args, **options)

    workspace = Path(workspace)
    task = git(workspace, "branch", "--show-current").stdout.strip()
    if not task.startswith("task/"):
        raise DeliveryError(f"Not on a task branch (current: {task!r}); nothing to deliver.")
    if git(workspace, "status", "--porcelain").stdout.strip():
        # List every untracked file, not the folder that holds them (`R-OG-98`).
        raise DeliveryError(unclean_tree_refusal(
            git(workspace, "status", "--porcelain", "--untracked-files=all").stdout))

    # Resolve before touching the repository: a resolution failure must change
    # nothing at all, so no fetch and no worktree have happened yet.
    resolve = resolve_fn or resolve_integration_branch
    integration = resolve(workspace, branch=branch, git_fn=git, log=log)

    log(f"delivery: fetching origin and merging {task} into {integration} (--no-ff)")
    git(workspace, "fetch", "origin")
    if push:
        # What is delivered is the local branch. It is published first, so a
        # commit nobody pushed cannot be left out; a diverged remote refuses
        # here, before anything else changes.
        git(workspace, "push", "origin", task)
        log(f"delivery: {task} pushed")
    tmp = tempfile.mkdtemp(prefix="acp-deliver-")
    try:
        git(workspace, "worktree", "add", tmp, f"origin/{integration}")
        git(tmp, "merge", "--no-ff", task, "-m", MERGE_MESSAGE.format(branch=task))
        delivered = git(tmp, "rev-parse", "HEAD").stdout.strip()  # tmp is detached: HEAD is the merge
        if push:
            git(tmp, "push", "origin", f"HEAD:{integration}")
            fields = git(workspace, "ls-remote", "origin", integration).stdout.split()
            published = fields[0] if fields else ""
            if published != delivered:
                raise DeliveryError(
                    f"Push verification failed: origin/{integration} is {published or 'missing'}, "
                    f"merged commit is {delivered}."
                )
            log(f"delivery: {integration} pushed and verified at {delivered[:8]}")
            try:
                sync_local_branch(workspace, integration, git, log)
            except (DeliveryError, OSError) as exc:
                log(f"delivery: local checkout sync skipped ({exc}); origin/{integration} is published.")
        else:
            log(f"delivery: merged locally at {delivered[:8]} (--no-push)")
    finally:
        run_git(workspace, "worktree", "remove", tmp, "--force", check=False)

    if release:
        if not re.fullmatch(r"v\d+\.\d+\.\d+", release):
            raise DeliveryError(f"Invalid release version: {release!r} (expected vX.Y.Z).")
        # The merge is already published here: a failure below is marked, so that the run is
        # not read as "delivered by hand" while its release is missing (`R-OG-97.2`).
        try:
            for ref in (f"refs/heads/{release}", f"refs/tags/{release}"):
                if git(workspace, "rev-parse", "--verify", ref, check=False).returncode == 0:
                    raise DeliveryError(f"{ref} already exists locally; refusing to overwrite it.")
            git(workspace, "branch", release, delivered)
            git(workspace, "tag", "-a", release, delivered, "-m", f"Release {release}")
            if push:
                git(workspace, "push", "origin", f"refs/heads/{release}")
                git(workspace, "push", "origin", f"refs/tags/{release}")
        except DeliveryError as exc:
            raise DeliveryError(f"{RELEASE_FAILED_MARK}{release}: {exc}")
        log(f"delivery: release {release} created at {delivered[:8]} (branch + annotated tag)")

    log(f"delivery: {task} delivered to {integration} ({delivered[:8]})")
    return delivered
