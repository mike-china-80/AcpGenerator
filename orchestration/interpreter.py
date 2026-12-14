"""The interpreter floor of `R-OG-43`: CPython 3.14.8 and SQLite 3.54.0 or later.

:func:`interpreter_floor` is a pure function of two version tuples, so the rule is tested
with faked versions on any host (`R-OG-45.4`); :func:`measure` reads the running
interpreter's own two versions.
"""

import sqlite3
import sys

PYTHON_FLOOR = (3, 14, 8)
SQLITE_FLOOR = (3, 54, 0)


def interpreter_floor(version_info, sqlite_version_info):
    """The shortfalls of an interpreter, empty when it meets the floor (`R-OG-43.1`, `43.4`)."""

    shortfalls = []
    if tuple(version_info[:3]) < PYTHON_FLOOR:
        shortfalls.append(
            "CPython %s is below %s" % (".".join(map(str, version_info[:3])),
                                        ".".join(map(str, PYTHON_FLOOR))))
    if tuple(sqlite_version_info[:3]) < SQLITE_FLOOR:
        shortfalls.append(
            "SQLite %s is below %s" % (".".join(map(str, sqlite_version_info[:3])),
                                       ".".join(map(str, SQLITE_FLOOR))))
    return shortfalls


def measure():
    """``(python version, sqlite version, shortfalls)`` of the running interpreter."""

    return (
        ".".join(map(str, sys.version_info[:3])),
        sqlite3.sqlite_version,
        interpreter_floor(sys.version_info, sqlite3.sqlite_version_info),
    )
