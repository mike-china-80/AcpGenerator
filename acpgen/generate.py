"""``generate`` (spec/acpgen_and_monitor.spec Part B sections 5, 5.2, 10, 11
and 13).

One command, three phases, and every ``--target`` that asks for more than one::

    acpgen generate --target ddl --out out
    acpgen generate --target load --out out
    acpgen generate --target odt --out out      # task L5
    acpgen generate --target all --out out      # ddl + load + odt (T7)

``--target all`` writes the three phases of section 11 into one tree - ``out/ddl``,
``out/load`` and ``out/odt`` - through one report table, one ``manifest.json``
and one atomic publish. The manifest names the phases it holds, so a tree built
by ``--target all`` names ``ddl``, ``load`` and ``odt`` in its entries, and the
same three phases appear in the summary line and in the ``out/`` tree a reader
can list. The ODT phase is built by :mod:`acpgen.odtgen` from the same
``LOAD_RULES`` table and the same model as the SQL phases, so the SQL text and
the data flows implement one rule set (section 11). PIT and Bridge (task L6)
are the only artifacts of section 11 that no target writes yet.

**Atomic publication.** The whole tree is built in memory first, then staged in
a temporary directory beside the output directory, then published. Nothing is
written inside ``out/`` before the tree is complete: a refusal, a bad
identifier, an unusable column type, a ``KeyboardInterrupt`` or a write error
leaves ``out/`` exactly as it was (absent, or the previous tree) and removes the
staging directory. ``publish`` uses `os.replace`, which is atomic per rename: a
target that does not exist yet is replaced in one step, an existing tree is
replaced file by file, and the files of a generated phase that the new tree no
longer names are pruned. Files that a user placed elsewhere under ``out/`` are
never touched.

**Determinism.** The output depends on ``acp_model.yaml`` bytes, the metadata
snapshot, the model version and the pinned templates of :mod:`acpgen.sqlgen` and
:mod:`acpgen.odtgen` and nothing else: no clock, no host name, no locale, no
environment lookup. Two runs into separate roots are byte-identical and the tree
holds exactly the file set ``manifest.json`` names.

**Presentation (section 5.2).** One fixed-width table on stdout, the ``ERROR``
token column reserved for findings (this command prints none), no line over 80
display columns, plain ASCII, and exactly one deterministic summary line last.
The count in that summary line is the number of files the command wrote, which
is the number of files the tree holds - it is derived, never a pinned numeral.

No credential is read here and none can be written: this module never opens
``conn.yaml``.
"""

import hashlib
import os
import shutil
import tempfile
from pathlib import Path

from . import __version__
from . import errors, log, manifest, model, odtgen, presentation, rules, snapshot, sqlgen, workspace

MODEL_FILE = model.MODEL_FILE
METADATA_DIR = "metadata"
DEFAULT_OUT = "out"

TARGET_DDL = "ddl"
TARGET_LOAD = "load"
TARGET_ODT = "odt"
TARGET_ALL = "all"
TARGETS = {
    TARGET_DDL: (rules.PHASE_DDL,),
    TARGET_LOAD: (rules.PHASE_LOAD,),
    TARGET_ODT: (odtgen.PHASE_ODT,),
    # T7: ``all`` is the whole tree of section 11 - the two SQL phases and the
    # ODT phase. A generate of the default target therefore produces
    # ``out/ddl``, ``out/load`` and ``out/odt``, the manifest names all three
    # phases, and ``deploy --dry-run`` over that tree finds ODT steps. The seven
    # committed L3/L4 assertions that pinned the two-phase ``all`` were
    # re-pinned in the same commit; `docs/tasks/generate-target-all.md` records
    # each one.
    TARGET_ALL: (rules.PHASE_DDL, rules.PHASE_LOAD, odtgen.PHASE_ODT),
}
UNBUILT_TARGETS = ()

STAGING_PREFIX = "."
STAGING_SUFFIX = ".tmp"

HEADERS = ("PHASE", "ARTIFACT", "OBJECT")
COLUMN_WIDTHS = (5, 30, 30)
MANIFEST_OBJECT = "manifest"
META_PHASE = "meta"
SUMMARY = "Generated {files} in {out} for {hubs}, {links}, {satellites}."
OUT_DISPLAY_WIDTH = 30


def _fail(code, message):
    """Return the coded generation error of one refusal."""

    return errors.GenerationError(code, message)


def _workspace(value):
    """Return a :class:`acpgen.workspace.Workspace` for ``value`` (default: cwd)."""

    if isinstance(value, workspace.Workspace):
        return value
    return workspace.Workspace(os.getcwd() if value is None else value)


def _plural(count, word, plural=None):
    """Return ``<count> <word>`` with the plural form when ``count`` is not one."""

    if count == 1:
        return f"{count} {word}"
    return f"{count} {plural if plural else word + 's'}"


def phases_of(target):
    """Return the phases one ``--target`` value generates, or raise."""

    name = str(target if target is not None else TARGET_ALL)
    if name in UNBUILT_TARGETS:
        raise _fail(
            "GENERATE_TARGET_UNBUILT",
            f"--target {name} is not implemented in this build",
        )
    phases = TARGETS.get(name)
    if phases is None:
        raise _fail("GENERATE_TARGET", f"unknown --target value: {name}")
    return phases


def model_sha256(path):
    """Return the SHA-256 of the bytes of ``acp_model.yaml``."""

    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def refuse_unbuildable(current):
    """Raise the first coded refusal of a model the generator cannot build.

    The list comes from :func:`acpgen.sqlgen.refusals` and is the same one
    :mod:`acpgen.validate` reports, so ``validate`` and ``generate`` refuse with
    one code and one message for the same model (defects ``DB-20`` and
    ``DB-23``).

    Args:
        current: the loaded :class:`acpgen.model.Model`.

    Raises:
        acpgen.errors.GenerationError: the model holds a standard satellite
            without an attribute column, or a PIT over a multi-active
            satellite.
    """

    found = sqlgen.refusals(current)
    if found:
        code, message = found[0]
        raise _fail(code, message)


def _snapshot(base, current):
    """Return the metadata snapshot of the model's source schema, or raise."""

    schema = sqlgen.source_schema(current)
    relative = f"{METADATA_DIR}/{schema}.json"
    path = base.resolve(relative)
    if not path.is_file():
        raise _fail(
            "GENERATE_SNAPSHOT_MISSING",
            f"{relative} is missing; run acpgen discover first",
        )
    found = snapshot.Snapshot.load(path)
    if found.schema != schema:
        raise _fail(
            "GENERATE_SNAPSHOT_SCHEMA",
            f"{relative} holds schema {found.schema}, not {schema}",
        )
    return found


def write_artifact(path, data):
    """Write one staged file atomically: the single write seam of this module."""

    return snapshot.atomic_write_bytes(path, data)


def _stage(directory, files):
    """Write every artifact under ``directory``, in sorted order."""

    for relative in sorted(files):
        target = Path(directory).joinpath(*relative.split("/"))
        target.parent.mkdir(parents=True, exist_ok=True)
        write_artifact(target, files[relative].encode("ascii"))


def _prune(target, files, directories):
    """Remove a file of a generated phase that the new tree no longer names."""

    for name in directories:
        directory = Path(target) / name
        if not directory.is_dir():
            continue
        for path in sorted(directory.rglob("*")):
            if not path.is_file():
                continue
            relative = path.relative_to(target).as_posix()
            if relative not in files:
                path.unlink()


def publish(staging, target, files, directories=()):
    """Publish a fully staged tree with ``os.replace``, then prune stale files."""

    staging_path = Path(staging)
    target_path = Path(target)
    if not target_path.exists():
        os.replace(str(staging_path), str(target_path))
    else:
        for relative in sorted(files):
            destination = target_path.joinpath(*relative.split("/"))
            destination.parent.mkdir(parents=True, exist_ok=True)
            os.replace(str(staging_path.joinpath(*relative.split("/"))), str(destination))
        shutil.rmtree(str(staging_path), ignore_errors=True)
    _prune(target_path, files, directories)
    return target_path


def write_tree(destination, files, directories=()):
    """Stage ``files`` beside ``destination`` and publish them atomically."""

    target = Path(destination)
    parent = target.parent
    parent.mkdir(parents=True, exist_ok=True)
    staging = tempfile.mkdtemp(
        prefix=STAGING_PREFIX + target.name + ".",
        suffix=STAGING_SUFFIX,
        dir=str(parent),
    )
    try:
        _stage(staging, files)
        publish(staging, target, files, directories)
    except BaseException:
        shutil.rmtree(str(staging), ignore_errors=True)
        raise
    return target


def summary_line(items, file_count, out_text):
    """Return the single deterministic last line of the command."""

    hubs = len({item.name for item in items if item.kind == rules.KIND_HUB})
    links = len({item.name for item in items if item.kind == rules.KIND_LINK})
    satellites = len(
        {item.name for item in items if item.kind == rules.KIND_SATELLITE}
    )
    return SUMMARY.format(
        files=_plural(file_count, "file"),
        out=presentation.truncate(out_text, OUT_DISPLAY_WIDTH),
        hubs=_plural(hubs, "hub"),
        links=_plural(links, "link"),
        satellites=_plural(satellites, "satellite"),
    )


def _report(items, files, out_text):
    """Print the table of artifacts, then the one summary line."""

    rows = [(item.phase, item.artifact, item.name) for item in items]
    rows.append((META_PHASE, manifest.MANIFEST_NAME, MANIFEST_OBJECT))
    presentation.render_table(HEADERS, rows, widths=COLUMN_WIDTHS)
    return presentation.emit_summary(summary_line(items, len(files), out_text))


def run_generate(args, workspace_root=None, log_path=None):
    """Run ``generate`` and return the exit code of section 5."""

    base = _workspace(workspace_root)
    logger = log.get_logger(bool(getattr(args, "verbose", False)), path=log_path)
    phases = phases_of(getattr(args, "target", None))
    out_text = str(getattr(args, "out", None) or DEFAULT_OUT)
    destination = base.resolve(out_text)
    model_path = base.resolve(MODEL_FILE)
    if not model_path.is_file():
        raise _fail("GENERATE_MODEL_MISSING", f"{MODEL_FILE} is missing.")
    current = model.load_model(model_path)
    refuse_unbuildable(current)
    found = _snapshot(base, current)
    digest = model_sha256(model_path)
    logger.debug("generate: target %s, phases %s", getattr(args, "target", None),
                 ", ".join(phases))
    bodies, items = build_phases(current, found, phases)
    files = {
        relative: manifest.with_header(text, digest, prefix=comment_prefix(relative))
        for relative, text in bodies.items()
    }
    document = manifest.build(__version__, digest, files, items)
    files[manifest.MANIFEST_NAME] = manifest.to_bytes(document).decode("ascii")
    write_tree(destination, files, tuple(phases))
    logger.debug("generate: %s artifacts, model sha256 %s", len(files), digest)
    _report(items, files, out_text)
    return errors.EXIT_OK


def comment_prefix(relative):
    """Return the comment prefix of one artifact: ``#`` for Python, ``--`` else."""

    return (
        manifest.PYTHON_PREFIX
        if str(relative).endswith(".py")
        else manifest.COMMENT_PREFIX
    )


def build_phases(current, found, phases):
    """Return ``(bodies, items)`` of every requested phase, in phase order.

    The SQL phases come from :mod:`acpgen.sqlgen` and the ODT phase from
    :mod:`acpgen.odtgen`; both read the same model, the same snapshot and the
    same rule table, and the caller adds the header of section 11 once, so one
    publication path covers the whole tree.
    """

    wanted = set(phases)
    bodies = {}
    items = []
    sql_phases = [phase for phase in rules.PHASES if phase in wanted]
    if sql_phases:
        sql_files, sql_items = sqlgen.build(current, found, sql_phases)
        bodies.update(sql_files)
        items.extend(sql_items)
    if odtgen.PHASE_ODT in wanted:
        odt_files, odt_items = odtgen.build(current, found)
        bodies.update(odt_files)
        items.extend(odt_items)
    if not bodies:
        raise _fail("GENERATE_TARGET", "no generation phase was requested")
    return bodies, tuple(items)
