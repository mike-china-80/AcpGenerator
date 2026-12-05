"""Regenerate the committed golden trees (tasks T4 and T7).

The goldens under ``tests/fixtures/golden/`` are the offline reference of
section 11 of ``spec/acpgen_and_monitor.spec``: the DDL text, the load SQL, the
ODT artifacts and the ``manifest.json`` of one generated tree, byte for byte.
They are written by **one** command, in **one** pass, because a golden that no
command produces is not evidence of anything::

    ../.venv/Scripts/python.exe support/goldens.py --plan
    ../.venv/Scripts/python.exe support/goldens.py --write

``--plan`` writes nothing to the repository and prints one line per artifact -
``same``, ``write`` or ``remove`` - plus the recomputed hash status of every
manifest entry, so a reviewer sees the whole change before it happens.
``--write`` performs the same run and then rewrites the committed files. Two
invocations are independent, so the round trip ``--write`` then ``--plan`` must
report every artifact as ``same``; :mod:`test_acpgen_sql_validity` asserts that.

**What a set keeps.** Each :class:`GoldenSet` declares its model, its
``--target`` and the artifacts it commits. A set may keep a *slice* of the tree
it generates - the two SQL phases of a three-phase tree, or the two Business
Vault artifacts of the ``bv`` tree - because a golden directory answers one
question each. An artifact the run produces and the set does not keep is never
written and never removed; an artifact the set keeps and the run no longer
produces is removed, so a stale golden cannot survive a regeneration.

**The manifests.** A committed ``manifest.json`` is the manifest of the declared
``--target`` run, never a hand edit: every ``objects[].sha256`` is recomputed
here from the bytes the generator wrote, and a mismatch aborts the run before
one file is touched (``--plan`` and ``--write`` alike). Every set but ``odt``
declares ``all``, so its manifest names the three phases of T7; ``odt`` declares
``odt`` and names one phase.

Run this from ``tests/`` with the repository's own interpreter: it imports
:mod:`acpgen` from the working tree, checks the interpreter's own byte output
and refuses to write anything when the tree it just built disagrees with itself.
"""

import argparse
import contextlib
import hashlib
import io
import json
import shutil
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

TESTS_DIR = Path(__file__).resolve().parent.parent
REPO_ROOT = TESTS_DIR.parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

from acpgen import generate, log, manifest, model  # noqa: E402

GOLDEN_DIR = TESTS_DIR / "fixtures" / "golden"
METADATA = TESTS_DIR / "fixtures" / "metadata" / "CDC_VIEW.json"
MODEL_FILE = "acp_model.yaml"
METADATA_DIR = "metadata"
MANIFEST = manifest.MANIFEST_NAME

SAME = "same"
WRITE = "write"
REMOVE = "remove"


@dataclass(frozen=True)
class GoldenSet:
    """One committed golden directory: its model, target and kept artifacts.

    Args:
        name: the directory name under ``fixtures/golden/``, and the label of
            every line this module prints.
        model: the model file, relative to ``tests/``.
        snapshot: the metadata snapshot copied into the run workspace, relative
            to ``tests/``.
        target: the ``generate --target`` value of the one run that writes the
            tree.
        prefixes: artifact path prefixes the set commits.
        names: individual artifact paths the set commits.
    """

    name: str
    model: str
    snapshot: str
    target: str
    prefixes: tuple
    names: tuple

    @property
    def root(self):
        """The committed directory of this set."""

        return GOLDEN_DIR if self.name == "root" else GOLDEN_DIR / self.name

    def keeps(self, relative):
        """True when this set commits the artifact at ``relative``."""

        if relative == MANIFEST or relative in self.names:
            return True
        return any(relative.startswith(prefix) for prefix in self.prefixes)


GOLDEN_SETS = (
    GoldenSet(
        name="root",
        model="fixtures/golden/acp_model.yaml",
        snapshot="fixtures/metadata/CDC_VIEW.json",
        target="all",
        prefixes=("ddl/", "load/"),
        names=(),
    ),
    GoldenSet(
        name="link",
        model="fixtures/golden/link/acp_model.yaml",
        snapshot="fixtures/metadata/CDC_VIEW.json",
        target="all",
        prefixes=("ddl/", "load/"),
        names=(),
    ),
    GoldenSet(
        name="satellites",
        model="fixtures/golden/satellites/acp_model.yaml",
        snapshot="fixtures/metadata/CDC_VIEW.json",
        target="all",
        prefixes=("ddl/", "load/"),
        names=(),
    ),
    GoldenSet(
        name="odt",
        model="fixtures/golden/odt/acp_model.yaml",
        snapshot="fixtures/metadata/CDC_VIEW.json",
        target="odt",
        prefixes=("odt/",),
        names=(),
    ),
    GoldenSet(
        name="bv",
        model="fixtures/golden/bv/acp_model.yaml",
        snapshot="fixtures/golden/bv/metadata/CDC_VIEW.json",
        target="all",
        prefixes=(),
        names=(
            "ddl/40_pit_bridge.sql",
            "load/PIT_CUSTOMER.sql",
            "load/BRG_PRODUCT.sql",
            "odt/dataflows/PIT_CUSTOMER.py",
            "odt/dataflows/BRG_PRODUCT.py",
        ),
    ),
)


class RegenError(Exception):
    """One refusal of this script: the generator and the manifest disagree."""


def _workspace(directory, item):
    """Fill ``directory`` with the model and the snapshot of one set."""

    base = Path(directory)
    shutil.copyfile(TESTS_DIR / item.model, base / MODEL_FILE)
    current = model.load_model(base / MODEL_FILE)
    source = str(current.source.schema or "").strip()
    if not source:
        raise RegenError(f"{item.name}: the model names no source schema")
    (base / METADATA_DIR).mkdir()
    shutil.copyfile(TESTS_DIR / item.snapshot, base / METADATA_DIR / f"{source}.json")
    return current


def generated_tree(item):
    """Return ``{relative: bytes}`` of the tree one ``--target`` run writes.

    The run happens in a temporary workspace, so nothing of the repository is
    touched. ``generate`` is the same entry point the CLI uses.

    Args:
        item: the :class:`GoldenSet` to build.

    Returns:
        A mapping of workspace-relative artifact path to file bytes.

    Raises:
        RegenError: the run refused, or its manifest disagrees with the bytes
            it wrote.
    """

    with tempfile.TemporaryDirectory(prefix="golden-") as directory:
        base = Path(directory)
        _workspace(base, item)
        args = argparse.Namespace(
            command="generate", target=item.target, out="out", verbose=False
        )
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                code = generate.run_generate(
                    args, workspace_root=base, log_path=base / "acpgen.log"
                )
        finally:
            log.reset()
        if code != 0:
            raise RegenError(f"{item.name}: generate exited with {code}")
        tree = {
            path.relative_to(base / "out").as_posix(): path.read_bytes()
            for path in sorted((base / "out").rglob("*"))
            if path.is_file()
        }
    verify_manifest(item, tree)
    return tree


def verify_manifest(item, tree):
    """Check every ``objects[]`` entry of the run's manifest against the tree.

    This is the recompute-on-disk check: the recorded digest must be the digest
    of the bytes on disk, and every artifact must be a file of the tree. A
    manifest that fails it is never written to a golden directory.

    Args:
        item: the set the tree belongs to.
        tree: ``{relative: bytes}`` of the generated tree.

    Raises:
        RegenError: an entry names a missing file, or its digest disagrees.
    """

    if MANIFEST not in tree:
        raise RegenError(f"{item.name}: the run wrote no {MANIFEST}")
    document = json.loads(tree[MANIFEST].decode("ascii"))
    if list(document) != list(manifest.HEADER_KEYS):
        raise RegenError(f"{item.name}: the manifest header keys moved")
    for entry in document["objects"]:
        if list(entry) != list(manifest.ENTRY_KEYS):
            raise RegenError(f"{item.name}: a manifest entry key moved")
        wanted = entry["sha256"]
        text = tree.get(entry["artifact"])
        if text is None:
            raise RegenError(
                f"{item.name}: {entry['artifact']} is named by the manifest"
                " and absent from the tree"
            )
        if hashlib.sha256(text).hexdigest() != wanted:
            raise RegenError(
                f"{item.name}: {entry['artifact']} does not match its digest"
            )


def plan_of(item):
    """Return ``[(status, relative, bytes)]`` of one set, in path order."""

    tree = generated_tree(item)
    entries = []
    for relative in sorted(tree):
        if not item.keeps(relative):
            continue
        path = item.root / relative
        on_disk = path.read_bytes() if path.is_file() else None
        entries.append((SAME if on_disk == tree[relative] else WRITE, relative,
                        tree[relative]))
    for path in sorted(item.root.rglob("*")):
        if not path.is_file():
            continue
        relative = path.relative_to(item.root).as_posix()
        if relative == MODEL_FILE or not item.keeps(relative):
            continue
        if relative not in tree:
            entries.append((REMOVE, relative, None))
    return entries


def run(write):
    """Print the plan of every set, then write it when ``write`` is true.

    Args:
        write: when true, rewrite, add and remove the committed golden files.

    Returns:
        The number of artifacts whose status is not ``same``.
    """

    changed = 0
    for item in GOLDEN_SETS:
        entries = plan_of(item)
        for status, relative, data in entries:
            if status != SAME:
                changed += 1
            if status == WRITE and write:
                target = item.root / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)
            if status == REMOVE and write:
                (item.root / relative).unlink()
            print(f"{item.name:10}  {status:6}  {relative}")
    return changed


def main(argv):
    """Parse ``--plan``/``--write`` and run once."""

    parser = argparse.ArgumentParser(
        description="Regenerate or plan the committed golden trees.",
        epilog="Use --write to rewrite the goldens; --plan is the default.",
    )
    parser.add_argument(
        "--write", action="store_true", help="rewrite the committed golden files"
    )
    parser.add_argument(
        "--plan",
        action="store_true",
        help="print the plan and write nothing (the default)",
    )
    args = parser.parse_args(argv)
    if args.write and args.plan:
        parser.error("--plan and --write are alternatives")
    changed = run(args.write)
    verb = "written" if args.write else "planned"
    print(f"{changed} artifact(s) {verb}; {len(GOLDEN_SETS)} golden set(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
