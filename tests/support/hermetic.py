"""The hermetic base of the suite (`R-OG-45.4`, `R-OG-39.7`).

A result of the suite must not depend on who runs it: the developer's agent
session, the tester's, the operator's, on WSL or on Windows. Every host fact the
suite used to read by accident is fixed here, once, when ``support`` is first
imported (and discovery imports it before any test runs):

* the **environment** is rebuilt from a closed set - the names a child needs to
  start - and every other variable (``XDG_RUNTIME_DIR``, ``LC_*``, ``TZ``, an agent
  session's ``CLAUDE_*`` and ``AI_AGENT``, a token) is gone;
* ``HOME`` and ``USERPROFILE`` name an empty scratch directory, so no provider CLI
  or configuration file of the operator is found under it;
* ``PATH`` keeps the host's directories except those that carry a provider CLI, and
  starts with a directory of inert stubs for :data:`STUBBED_PROVIDERS`, so
  :func:`shutil.which` and the console's own executable search answer the same on every
  host (those four installed, the others absent) and none of them is a real client;
* the process time zone is UTC;
* the console's runtime root, where a host has one, is a scratch directory instead of
  the operator's own ``/run/user/<uid>``, so no test leaves a socket there;
* a :class:`subprocess.Popen` whose program is a provider CLI raises
  :class:`RealProviderSpawn`, so a test that forgot its stub fails loudly instead of
  running a metered model call;
* :data:`FROZEN_NOW` is the one instant a test passes where the code reads a clock.

Nothing here reads the repository or writes outside the scratch directory.
"""

import atexit
import datetime
import os
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

#: The one instant the usage tests place a reset against (a Wednesday in December,
#: before a change of year).
FROZEN_NOW = datetime.datetime(2026, 12, 9, 12, 0, tzinfo=datetime.timezone.utc)

#: The names a started child needs on POSIX and on Windows. Nothing else survives.
KEPT_NAMES = (
    "PATH", "SYSTEMROOT", "SYSTEMDRIVE", "WINDIR", "COMSPEC", "PATHEXT",
    "TEMP", "TMP", "TMPDIR", "NUMBER_OF_PROCESSORS", "PROCESSOR_ARCHITECTURE",
)
#: What the fixed variables are set to.
FIXED_ENVIRONMENT = {"LANG": "C.UTF-8", "TZ": "UTC"}
#: Every provider CLI the console knows by name (`views_json.PROVIDER_CLI_NAMES`
#: and the agents of `orchestration.agents`), whatever the host installed.
PROVIDER_PROGRAMS = frozenset((
    "claude", "codex", "vibe", "agy", "antigravity", "opencode", "qwen", "kimi",
    "gemini", "ollama",
))
#: The clients the suite treats as installed: a stub file each, never run.
STUBBED_PROVIDERS = ("claude", "codex", "vibe", "agy")
_EXECUTABLE_SUFFIXES = ("", ".exe", ".cmd", ".bat", ".ps1")

_STATE = {"installed": False, "home": None, "original": None}


class RealProviderSpawn(AssertionError):
    """A test reached a real provider CLI: it must pass a stub ``spawn``."""


def _directory_carries_provider(directory):
    """``True`` when ``directory`` holds an executable named like a provider CLI."""

    try:
        names = {entry.name.lower() for entry in os.scandir(directory)}
    except OSError:
        return False
    return any(
        program + suffix in names
        for program in PROVIDER_PROGRAMS
        for suffix in _EXECUTABLE_SUFFIXES
    )


def _path_without_providers(path):
    kept = [
        entry for entry in path.split(os.pathsep)
        if entry and not _directory_carries_provider(entry)
    ]
    return os.pathsep.join(kept)


def _program_of(arguments):
    """The lower-case program stem of a ``Popen`` ``args`` value, or ``""``."""

    if isinstance(arguments, (str, bytes, os.PathLike)):
        first = os.fsdecode(arguments).split()[0] if os.fsdecode(arguments).split() else ""
    else:
        try:
            first = os.fsdecode(next(iter(arguments)))
        except (StopIteration, TypeError):
            return ""
    return Path(first.strip('"')).stem.lower()


class GuardedPopen(subprocess.Popen):
    """:class:`subprocess.Popen` that refuses a provider CLI (`R-OG-45.4`)."""

    def __init__(self, args, *positional, **keywords):
        program = _program_of(args)
        if program in PROVIDER_PROGRAMS:
            raise RealProviderSpawn(
                f"a test spawned the real {program!r} client; give it a stub spawn"
            )
        super().__init__(args, *positional, **keywords)


def original_environment():
    """The environment this process started with, as ``install`` found it."""

    return dict(_STATE["original"] or os.environ)


def scratch_home():
    """The empty directory ``HOME`` names for the whole run."""

    return Path(_STATE["home"])


def install():
    """Fix every host fact once; a second call changes nothing."""

    if _STATE["installed"]:
        return
    _STATE["installed"] = True
    original = dict(os.environ)
    _STATE["original"] = original
    home = tempfile.mkdtemp(prefix="hermetic-home-")
    _STATE["home"] = home
    atexit.register(shutil.rmtree, home, True)
    os.environ.clear()
    for name in KEPT_NAMES:
        if name in original:
            os.environ[name] = original[name]
    stubs = _write_stubs(Path(home))
    os.environ["PATH"] = os.pathsep.join(
        entry for entry in (str(stubs), _path_without_providers(original.get("PATH", "")))
        if entry
    )
    os.environ["HOME"] = home
    os.environ["USERPROFILE"] = home
    os.environ.update(FIXED_ENVIRONMENT)
    if hasattr(time, "tzset"):
        time.tzset()
    subprocess.Popen = GuardedPopen
    _isolate_runtime_root(Path(home))


def _write_stubs(home):
    """One inert executable per stubbed client under ``home``; its directory."""

    directory = home / ".local" / "bin"
    directory.mkdir(parents=True, exist_ok=True)
    suffix = ".exe" if os.name == "nt" else ""
    for name in STUBBED_PROVIDERS:
        stub = directory / f"{name}{suffix}"
        stub.write_bytes(b"#!/bin/sh\nexit 97\n")
        stub.chmod(0o755)
    return directory


def _isolate_runtime_root(home):
    """Move ``bridge.runtime_root`` under ``home`` where the host has a runtime root."""

    from orchestration import bridge

    real = bridge.runtime_root
    if real() is None:
        return
    runtime = home / "runtime"
    runtime.mkdir(mode=0o700, exist_ok=True)
    bridge.runtime_root = lambda: runtime
