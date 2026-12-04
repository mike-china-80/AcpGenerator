"""Workspace containment (spec Part B section 5.1).

Every path the application touches is resolved through :class:`Workspace`, which
refuses absolute paths, drive-relative paths (``C:x``), UNC paths
(``\\\\server\\share``), any ``..`` component that escapes the root, and a
symlink whose resolved target lies outside the root.

The pure-path refusals are decided before any filesystem access, so a refused
argument is never even opened: a caller that passes a path outside the workspace
cannot observe the workspace through error messages or side effects.
"""

import os
import re
from pathlib import Path

from . import errors

DEFAULT_CONN = "conn.yaml"

_DRIVE_RELATIVE_RE = re.compile(r"^[A-Za-z]:(?![/\\])")
_DRIVE_ABSOLUTE_RE = re.compile(r"^[A-Za-z]:[/\\]")
_UNC_PREFIXES = ("\\\\", "//")


def _refuse(code, message):
    return errors.WorkspaceError(code, message)


class Workspace:
    """One root directory; every accepted path lives inside it."""

    def __init__(self, root):
        self.root = Path(root).resolve()

    def __str__(self):
        return str(self.root)

    __repr__ = __str__

    def resolve(self, relative):
        """Return the contained absolute path of ``relative``, or raise."""

        parts = self._components(relative)
        candidate = self.root.joinpath(*parts)
        self._refuse_symlink_escape(candidate)
        return candidate

    def _components(self, relative):
        """Validate a workspace-relative path and return its components."""

        try:
            raw = os.fspath(relative)
        except TypeError:
            raise _refuse("WORKSPACE_INVALID_PATH", "the path must be a string") from None
        if not isinstance(raw, str):
            raise _refuse(
                "WORKSPACE_INVALID_PATH", "the path must be a text string, not bytes"
            )
        text = raw
        if not text.strip():
            raise _refuse("WORKSPACE_EMPTY_PATH", "the path is empty")
        if any(ord(character) < 0x20 or ord(character) == 0x7F for character in text):
            raise _refuse(
                "WORKSPACE_INVALID_PATH", "the path contains a control character"
            )
        if text.startswith(_UNC_PREFIXES):
            raise _refuse(
                "WORKSPACE_UNC_PATH", "a UNC path is refused outside the workspace"
            )
        if _DRIVE_RELATIVE_RE.match(text):
            raise _refuse(
                "WORKSPACE_DRIVE_RELATIVE", "a drive-relative path is refused"
            )
        if _DRIVE_ABSOLUTE_RE.match(text) or os.path.isabs(text) or text[0] in "/\\":
            raise _refuse(
                "WORKSPACE_ABSOLUTE_PATH", "an absolute path is refused outside the workspace"
            )
        parts = []
        for component in text.replace("\\", "/").split("/"):
            if component in ("", "."):
                continue
            if component == "..":
                if not parts:
                    raise _refuse(
                        "WORKSPACE_ESCAPE", "the path escapes the workspace"
                    )
                parts.pop()
                continue
            parts.append(component)
        if not parts:
            raise _refuse(
                "WORKSPACE_NO_TARGET", "the path names no file inside the workspace"
            )
        return parts

    def _refuse_symlink_escape(self, candidate):
        """Refuse a candidate whose resolved target leaves the root."""

        real_root = os.path.normcase(os.path.realpath(str(self.root)))
        real_target = os.path.normcase(os.path.realpath(str(candidate)))
        if real_target == real_root:
            return
        if not real_target.startswith(real_root.rstrip(os.sep) + os.sep):
            raise _refuse(
                "WORKSPACE_SYMLINK_ESCAPE",
                "the path resolves outside the workspace",
            )

    def resolve_conn(self, conn_arg=None):
        """Return the contained ``conn.yaml`` path used by database commands."""

        return self.resolve(DEFAULT_CONN if conn_arg is None else conn_arg)

    def exists(self, relative):
        return self.resolve(relative).exists()

    def read_text(self, relative, encoding="utf-8"):
        return self.resolve(relative).read_text(encoding=encoding)

    def read_bytes(self, relative):
        return self.resolve(relative).read_bytes()

    def ensure_dir(self, relative):
        """Create a contained directory (with parents) and return it."""

        path = self.resolve(relative)
        path.mkdir(parents=True, exist_ok=True)
        return path
