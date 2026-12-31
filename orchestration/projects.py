"""Target projects: the console may work on another git repository (`R-OG-24`).

The console keeps its own allow-list of projects in ``.acp-orchestrator/projects.json``
(`R-OG-24.3`). A path is accepted only when it is listed, names no ``..`` component,
is not a symbolic link leaving its own location, is a git repository with a clean
working tree and an ``origin`` that answers (`R-OG-24.1`). Every refusal is a
:class:`orchestration.state.WorkflowError` whose text is one line, and a refusal
writes no byte (the registry is written only after every check passes).

Nothing here writes into a target project. The run's state, its logs and its
worktrees live under the console store in ``projects/<key>/`` (`R-OG-24.2`). The
role profiles and ``AGENTS.md`` come from the console, unless the project carries
its own copy at its root (`R-OG-24.4`). The release version of a target comes from
its ``VERSION`` file (`R-OG-24.5`).

Standard library only at import time, and UTF-8 at every text boundary (`R-OG-30`).
"""

import contextlib
import hashlib
import json
import os
import re
import time
from pathlib import Path

from .state import WorkflowError

#: The allow-list of the console, relative to its state root.
REGISTRY = Path(".acp-orchestrator") / "projects.json"
#: A path offered as a URL or any other `scheme://` form is refused before resolution (`R-OG-71.1`).
SCHEME_RE = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*://")
#: The root file of a target project that names its release (`R-OG-24.5`).
VERSION_FILE = "VERSION"
#: What a target's ``VERSION`` file may say: ``vX.Y.Z`` or ``X.Y.Z``, nothing else.
VERSION_RE = re.compile(r"^v?(\d+\.\d+\.\d+)$")
#: The directory of the console's own role profiles and the top-level profile file.
PROFILE_DIRECTORY = "agents"
CONSOLE_PROFILE_FILE = "AGENTS.md"
GIT_TIMEOUT_SECONDS = 120


def _git(cwd, *args):
    # Imported here: the delivery module pulls the pins, and this module stays light.
    from .delivery import default_git

    return default_git(cwd, *args, check=False)


def _ok(completed):
    return completed.returncode == 0


def _normal(raw):
    """The absolute, unresolved form of a path, after the ``..`` refusal (`R-OG-24.3`)."""

    text = str(raw)
    if not text.strip():
        raise WorkflowError("The project path is empty.")
    if SCHEME_RE.match(text.strip()):
        raise WorkflowError(f"Only a local path is accepted, not a URL: {text!r}.")
    if ".." in re.split(r"[\\/]", text):
        raise WorkflowError(f"The project path may not contain '..': {text!r}.")
    return Path(os.path.abspath(text))


def registry_path(console_root):
    return Path(console_root) / REGISTRY


@contextlib.contextmanager
def _locked(console_root):
    """Serialise a load-mutate-save cycle on the registry (`R-OG-71.2`).

    An OS file lock on a sibling `.lock` file (`flock`, or `msvcrt.locking` on Windows),
    held across the whole cycle, so two
    additions submitted for the same moment are read, merged and saved in turn
    rather than racing each other's read with the other's save.
    """

    path = registry_path(console_root)
    path.parent.mkdir(parents=True, exist_ok=True)
    lock_path = path.with_name(path.name + ".lock")
    with open(lock_path, "a+b") as handle:
        _lock(handle)
        try:
            yield
        finally:
            _unlock(handle)


def _lock(handle):
    """Block until this process holds the exclusive lock of ``handle``."""

    if os.name == "nt":
        import msvcrt

        handle.seek(0)
        while True:
            try:
                msvcrt.locking(handle.fileno(), msvcrt.LK_LOCK, 1)  # retries for 10 s, then raises
                return
            except OSError:
                continue
    else:
        import fcntl

        fcntl.flock(handle.fileno(), fcntl.LOCK_EX)


def _unlock(handle):
    if os.name == "nt":
        import msvcrt

        handle.seek(0)
        msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
    else:
        import fcntl

        fcntl.flock(handle.fileno(), fcntl.LOCK_UN)


def _when_free(action, attempts=100):
    """``action``, tried again while Windows refuses a file another reader or writer holds."""

    for _ in range(attempts - 1):
        try:
            return action()
        except PermissionError:
            time.sleep(0.01)
    return action()


def load(console_root):
    """The listed project paths, in the order they were added. A missing file lists none."""

    path = registry_path(console_root)
    if not path.is_file():
        return []
    try:
        data = json.loads(_when_free(lambda: path.read_text(encoding="utf-8")))
    except (OSError, ValueError) as exc:
        raise WorkflowError(f"The project allow-list {REGISTRY.as_posix()} cannot be read.") from exc
    if not isinstance(data, list) or not all(isinstance(item, str) for item in data):
        raise WorkflowError(f"The project allow-list {REGISTRY.as_posix()} is malformed.")
    return data


def _save(console_root, entries):
    path = registry_path(console_root)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(json.dumps(entries, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    _when_free(lambda: os.replace(temporary, path))


def check_repository(path):
    """Refuse a path that is not a usable target repository (`R-OG-24.1`); return ``path``.

    The checks are: a directory, the top of its own git repository, a clean working
    tree, and an ``origin`` that answers.
    """

    if not path.is_dir():
        raise WorkflowError(f"The project path is not a directory: {path.name}.")
    top = _git(path, "rev-parse", "--show-toplevel")
    if not _ok(top) or Path(top.stdout.strip()).resolve() != path.resolve():
        raise WorkflowError(f"The project path is not the top of a git repository: {path.name}.")
    if not _ok(_git(path, "remote", "get-url", "origin")):
        raise WorkflowError(f"The project has no origin remote: {path.name}.")
    if not _ok(_git(path, "symbolic-ref", "-q", "HEAD")):
        raise WorkflowError(f"The project is on a detached HEAD; check out its default branch: {path.name}.")
    status = _git(path, "status", "--porcelain")
    if not _ok(status) or status.stdout.strip():
        raise WorkflowError(f"The project working tree is not clean: {path.name}.")
    reached = _git(path, "ls-remote", "--symref", "origin", "HEAD")
    if not _ok(reached):
        raise WorkflowError(f"The project origin cannot be reached: {path.name}.")
    return path


def resolve(console_root, raw):
    """The listed project ``raw`` names, checked; raises :class:`WorkflowError` otherwise.

    A path that is not listed, that is a symbolic link leaving its own location, or
    that contains ``..`` is refused before anything is read from it (`R-OG-24.3`).
    """

    candidate = _normal(raw)
    _refuse_link(candidate, raw)
    if str(candidate) not in load(console_root):
        raise WorkflowError(f"The project is not on the allow-list: {raw}.")
    return check_repository(candidate)


def _refuse_link(candidate, raw):
    """Refuse a path whose resolved form differs from it: a link leaving its location (`R-OG-24.3`)."""

    if candidate.is_symlink() or str(candidate.resolve()) != str(candidate):
        raise WorkflowError(f"The project path is a symbolic link leaving its own location: {raw}.")


def add(console_root, raw):
    """Add ``raw`` to the allow-list after the checks; a refused path writes nothing."""

    candidate = _normal(raw)
    _refuse_link(candidate, raw)
    check_repository(candidate)
    with _locked(console_root):
        entries = load(console_root)
        text = str(candidate)
        if text not in entries:
            entries.append(text)
            _save(console_root, entries)
    return text


def remove(console_root, raw):
    """Take ``raw`` off the allow-list. The project itself is never touched."""

    text = str(_normal(raw))
    with _locked(console_root):
        entries = load(console_root)
        if text not in entries:
            raise WorkflowError(f"The project is not on the allow-list: {raw}.")
        _save(console_root, [entry for entry in entries if entry != text])
    return text


def preview(raw):
    """What adding ``raw`` would resolve to, before anything is checked or read (`R-OG-71.1`).

    Nothing is written and the path is not yet required to be listed, a repository
    or clean - :func:`add_confirmed` runs every such check itself, after the
    operator confirms this echo. Returns ``{"path", "digest"}``; the digest covers
    the resolved path, so a confirmation sent against a since-changed echo is
    refused by :func:`add_confirmed` rather than silently adding a different path.
    """

    candidate = _normal(raw)
    _refuse_link(candidate, raw)
    text = str(candidate)
    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
    return {"path": text, "digest": digest}


def add_confirmed(console_root, raw, digest):
    """Add ``raw`` after its echoed digest is confirmed unchanged (`R-OG-71.1`, `R-OG-71.2`)."""

    echoed = preview(raw)
    if digest != echoed["digest"]:
        raise WorkflowError("The project path changed since it was echoed; echo it again and confirm.")
    return add(console_root, raw)


def key(project_path):
    """A stable short key of a project path, used as its state directory name."""

    return hashlib.sha256(str(Path(project_path).resolve()).encode("utf-8")).hexdigest()[:16]


def state_directory(store_directory, project_path):
    """``<store>/projects/<key>/``: where a run's worktrees and state for one project live (`R-OG-24.2`)."""

    return Path(store_directory) / "projects" / key(project_path)


def profile_source(console_root, project_path, name):
    """``(path, source)`` of a role profile or ``AGENTS.md`` for a run on ``project_path`` (`R-OG-24.4`).

    The project's own copy wins when it exists at the project root; otherwise the
    console's copy is used. ``source`` is ``"project"`` or ``"console"`` and is what
    the run records and the page shows.
    """

    console = Path(console_root)
    relative = Path(name)
    if project_path is not None:
        local = Path(project_path) / relative
        if local.is_file():
            return local, "project"
    return console / relative, "console"


def role_profile(console_root, project_path, role):
    """The profile of ``role``: ``agents/<role>.md`` of the project or of the console."""

    return profile_source(console_root, project_path, Path(PROFILE_DIRECTORY) / f"{role}.md")


def label(project_path):
    """How a run names its project in the list and on its page (`R-OG-88.3`): the folder name.

    The console's own checkout is ``the console's own checkout``. Only the last path component
    is shown, so no absolute path of this machine reaches a page.
    """

    if not project_path:
        return "the console's own checkout"
    name = re.split(r"[\\/]", str(project_path).rstrip("\\/"))[-1]
    return name or "the console's own checkout"


def profile_section(console_root, project_path):
    """The prompt section that points a run on a target project at the console's profiles (`R-OG-88.2`).

    A project without `AGENTS.md` or `agents/` has nothing for "follow AGENTS.md from the current
    worktree" to name, which failed the first run on another project at its plan. The section names
    the exact absolute path of `AGENTS.md` and of every role profile, the project's own copy when it
    carries one (`R-OG-24.4`) and the console's otherwise, and says they are read, never copied into
    the project (`R-OG-24.8`).
    """

    console = Path(console_root)
    agents, source = profile_source(console, project_path, CONSOLE_PROFILE_FILE)
    rows = [f"- AGENTS.md: {agents} ({source})"]
    directory = console / PROFILE_DIRECTORY
    roles = sorted(path.stem for path in directory.glob("*.md")) if directory.is_dir() else []
    for role in roles:
        path, where = role_profile(console, project_path, role)
        rows.append(f"- agents/{role}.md: {path} ({where})")
    return (
        f"This run works on the target project {label(project_path)}. Its working tree may carry no AGENTS.md "
        "and no agents/ folder: read the profiles at these exact paths instead of from the current "
        "worktree, give each subagent the path of its role, read them with your file-read tool (a shell "
        "command is refused), and never copy, create or commit them in the project.\n" + "\n".join(rows))


def read_version(project_path):
    """The release version named by the project's ``VERSION`` file (`R-OG-24.5`).

    A missing file, ``latest`` or any other text stops the delivery before a merge,
    naming the file.
    """

    path = Path(project_path) / VERSION_FILE
    if not path.is_file():
        raise WorkflowError(f"The project has no {VERSION_FILE} file at its root; no release is delivered.")
    text = path.read_text(encoding="utf-8").strip()
    match = VERSION_RE.match(text)
    if not match:
        raise WorkflowError(f"The {VERSION_FILE} file of the project names no vX.Y.Z version.")
    return f"v{match.group(1)}"


def ensure_version(project_path, request, branch, git):
    """:func:`read_version`, after creating and committing a missing ``VERSION`` (`R-OG-24.5`).

    The version is the request's ``release vX.Y.Z``, else the one the branch name carries, else
    the patch after the highest ``vX.Y.Z`` tag, else ``v0.1.0``. Only ``VERSION`` is committed; a
    file that exists is never rewritten. ``git`` is ``delivery.default_git``.
    """

    path = Path(project_path) / VERSION_FILE
    if not path.exists():
        named = (re.search(r"release\s+v(\d+\.\d+\.\d+)", request or "", re.IGNORECASE)
                 or re.search(r"v(\d+\.\d+\.\d+)$", branch or ""))
        if named:
            version = named.group(1)
        else:
            listed = git(project_path, "tag", "--list", "v*", check=False).stdout.split()
            tags = [tuple(map(int, found.group(1).split(".")))
                    for found in map(VERSION_RE.match, listed) if found]
            major, minor, patch = max(tags, default=(0, 1, -1))
            version = f"{major}.{minor}.{patch + 1}"
        path.write_text(f"v{version}\n", encoding="utf-8")
        added = git(project_path, "add", "--", VERSION_FILE, check=False)
        committed = added.returncode == 0 and git(
            project_path, "commit", "-m", f"chore: add {VERSION_FILE} v{version} for delivery",
            "--", VERSION_FILE, check=False).returncode == 0
        if not committed:
            raise WorkflowError(f"The {VERSION_FILE} file was created but could not be committed.")
    return read_version(project_path)


def still_a_repository(project_path):
    """Refuse a recorded project that is no longer a git repository, naming it (`R-OG-24.2`)."""

    path = Path(project_path)
    if not path.is_dir() or not _ok(_git(path, "rev-parse", "--is-inside-work-tree")):
        raise WorkflowError(f"The recorded project is no longer a git repository: {project_path}.")
    return path
