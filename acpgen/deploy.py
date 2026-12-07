"""``deploy`` (spec/acpgen.spec Part B sections 12, 15.8a and 15.8b).

One command, two halves that are verified separately::

    acpgen deploy --dry-run     # offline: plan + integrity, no credential
    acpgen deploy               # one child process, the ODT client in the seam

**The dry run (section 15.8a).** It builds its ordered plan from
``out/manifest.json`` plus ``out/odt/``, verifies every ``sha256`` the manifest
records against the artifact on disk, prints the plan in deployment order and
exits. It reads no credential - a workspace with no ``conn.yaml`` succeeds -
imports no ``oracledb``, imports no ODT client, constructs none, spawns no child
process and writes nothing: not to ``out/``, not to ``acpgen.log`` (it never asks
for a logger), not to an ODT instance. A ``manifest.json`` or artifact ``sha256``
mismatch refuses with exit 1 and prints no plan, because the whole plan is built
and verified before the first line is emitted.

**The real deployment (section 15.8b, Blocked as ``BLK-ODT-07``).** Its refusal
order is the contract, and each step is a separate check:

1. **containment** - ``conn.yaml`` is resolved through
   :class:`acpgen.workspace.Workspace`, so an absolute path, a drive-relative
   path, a UNC path or a symlink leaving the workspace is refused before the
   file is opened;
2. **existence** - the file must be there;
3. **permission** - a group- or world-readable file is refused where the
   platform has POSIX modes (``BLK-POSIX-MODE-01/02``);
4. **the ``odt`` section** must be present in ``conn.yaml``;
5. **``password_env``** must be set and non-empty - no prompt, no echo;
6. **the client seam** - :mod:`acpgen.odt_api` is imported **here**, lazily, so
   the dry run works in an environment without the ``db`` extra; a missing
   driver refuses with one coded line instead of a half-run deployment;
7. **and then exactly one child**: ``sys.executable <out/odt/deploy.py>``, an
   argv list with no shell, the payload on stdin as JSON, and an explicit
   environment allowlist. No credential is echoed: the payload carries no
   identity at all, and the child resolves the ``odt`` section and its
   ``password_env`` variable itself through the seam.

**Presentation (section 5.2).** One fixed-width table, plain ASCII, no line over
80 display columns, one deterministic summary line last, and an explicit empty
state - ``No ODT artifact to deploy.`` - instead of a bare header.
"""

import hashlib
import json
import os
import subprocess
import sys

from . import __version__
from . import config as conn_config
from . import errors, log, manifest, odtgen, presentation, workspace, yaml_io

OUT_DIR = "out"
MANIFEST = manifest.MANIFEST_NAME
DEPLOY_SCRIPT = odtgen.DEPLOY_FILE
PHASE_ODT = odtgen.PHASE_ODT
CONN_NAME = workspace.DEFAULT_CONN

HEADERS = ("ORDER", "STEP", "ARTIFACT")
COLUMN_WIDTHS = (5, 26, 40)
EMPTY = "No ODT artifact to deploy."
PLAN = "Plan from {manifest}: entry point {entry}, {steps}."
SUMMARY = "Dry run: {steps}, {artifacts} verified, nothing written."
DEPLOYED = "Deployed {steps} from {tree}."

DIGEST_LENGTH = 64
DIGEST_CHARS = "0123456789abcdef"
FORBIDDEN_CHARS = ("\\", ":", "*", "?", '"', "<", ">", "|")

#: The child environment allowlist: the platform basics a Python process needs,
#: plus the ``password_env`` variable the seam resolves. Nothing else is passed,
#: so no unrelated secret of the operator's shell reaches the child.
ENV_ALLOWLIST = (
    "PATH",
    "PATHEXT",
    "SYSTEMROOT",
    "SystemRoot",
    "COMSPEC",
    "TEMP",
    "TMP",
    "HOME",
    "USERPROFILE",
    "LANG",
    "PYTHONPATH",
    "PYTHONIOENCODING",
)


def _fail(code, message):
    """Return the coded deployment error of one refusal."""

    return errors.DeployError(code, message)


def _plural(count, word, plural=None):
    """Return ``<count> <word>`` with the plural form when ``count`` is not one."""

    if count == 1:
        return f"{count} {word}"
    return f"{count} {plural if plural else word + 's'}"


def _workspace(value):
    """Return a :class:`acpgen.workspace.Workspace` for ``value`` (default: cwd)."""

    if isinstance(value, workspace.Workspace):
        return value
    return workspace.Workspace(os.getcwd() if value is None else value)


def _digest(value):
    """Return a lowercase SHA-256 digest, or raise."""

    text = str(value)
    if len(text) != DIGEST_LENGTH or any(
        character not in DIGEST_CHARS for character in text
    ):
        raise _fail(
            "DEPLOY_MANIFEST_MISMATCH",
            f"{OUT_DIR}/{MANIFEST} carries a sha256 that is not a digest",
        )
    return text


def _artifact(value):
    """Return one workspace-relative artifact path, or raise."""

    text = str(value)
    if not text or text.startswith("/") or ".." in text.split("/"):
        raise _fail(
            "DEPLOY_MANIFEST_INVALID",
            f"{OUT_DIR}/{MANIFEST} names a path outside {OUT_DIR}/",
        )
    for character in FORBIDDEN_CHARS:
        if character in text:
            raise _fail(
                "DEPLOY_MANIFEST_INVALID",
                f"{OUT_DIR}/{MANIFEST} names a path with a refused character",
            )
    for character in text:
        if not 0x20 <= ord(character) <= 0x7E:
            raise _fail(
                "DEPLOY_MANIFEST_INVALID",
                f"{OUT_DIR}/{MANIFEST} names a path that is not plain ASCII",
            )
    return text


def _check_document(document):
    """Refuse a manifest that is not the document of section 11, or return it."""

    if not isinstance(document, dict):
        raise _fail(
            "DEPLOY_MANIFEST_INVALID", f"{OUT_DIR}/{MANIFEST} is not a JSON object"
        )
    missing = [key for key in manifest.HEADER_KEYS if key not in document]
    if missing:
        raise _fail(
            "DEPLOY_MANIFEST_INVALID",
            f"{OUT_DIR}/{MANIFEST} has no {missing[0]}",
        )
    extra = [str(key) for key in document if key not in manifest.HEADER_KEYS]
    if extra:
        raise _fail(
            "DEPLOY_MANIFEST_INVALID",
            f"{OUT_DIR}/{MANIFEST} has an unknown key: {sorted(extra)[0]}",
        )
    if document["header"] != manifest.HEADER:
        raise _fail(
            "DEPLOY_MANIFEST_MISMATCH",
            f"{OUT_DIR}/{MANIFEST} does not carry the acpgen header",
        )
    _digest(document["model_sha256"])
    version = document["acpgen_version"]
    if not isinstance(version, str) or not version.strip():
        raise _fail(
            "DEPLOY_MANIFEST_INVALID",
            f"{OUT_DIR}/{MANIFEST} has no acpgen_version",
        )
    objects = document["objects"]
    if not isinstance(objects, list):
        raise _fail(
            "DEPLOY_MANIFEST_INVALID", f"{OUT_DIR}/{MANIFEST} has no object list"
        )
    for index, entry in enumerate(objects):
        if not isinstance(entry, dict) or set(entry) != set(manifest.ENTRY_KEYS):
            raise _fail(
                "DEPLOY_MANIFEST_INVALID",
                f"{OUT_DIR}/{MANIFEST} object {index} is not a manifest entry",
            )
        if entry["kind"] not in manifest.MANIFEST_KINDS:
            raise _fail(
                "DEPLOY_MANIFEST_INVALID",
                f"{OUT_DIR}/{MANIFEST} object {index} has an unknown kind",
            )
        if entry["phase"] not in manifest.PHASES:
            raise _fail(
                "DEPLOY_MANIFEST_INVALID",
                f"{OUT_DIR}/{MANIFEST} object {index} has an unknown phase",
            )
        if isinstance(entry["order"], bool) or not isinstance(entry["order"], int):
            raise _fail(
                "DEPLOY_MANIFEST_INVALID",
                f"{OUT_DIR}/{MANIFEST} object {index} has no integer order",
            )
        _artifact(entry["artifact"])
        _digest(entry["sha256"])
    return document


def read_manifest(base, out_dir=OUT_DIR):
    """Return the manifest document of one tree, or raise a coded refusal."""

    path = base.resolve(f"{out_dir}/{MANIFEST}")
    if not path.is_file():
        raise _fail(
            "DEPLOY_MANIFEST_MISSING",
            f"{out_dir}/{MANIFEST} is missing; run acpgen generate first",
        )
    try:
        document = json.loads(path.read_text(encoding="ascii"))
    except (UnicodeDecodeError, ValueError):
        raise _fail(
            "DEPLOY_MANIFEST_INVALID",
            f"{out_dir}/{MANIFEST} is not an ASCII JSON document",
        ) from None
    return _check_document(document)


def verify_tree(base, document, out_dir=OUT_DIR):
    """Verify every recorded ``sha256`` against the file on disk; return the count."""

    for entry in document["objects"]:
        relative = f"{out_dir}/{entry['artifact']}"
        path = base.resolve(relative)
        if not path.is_file():
            raise _fail(
                "DEPLOY_ARTIFACT_MISSING",
                f"{relative} is missing from the generated tree",
            )
        found = hashlib.sha256(path.read_bytes()).hexdigest()
        if found != entry["sha256"]:
            raise _fail(
                "DEPLOY_ARTIFACT_MISMATCH",
                f"{relative} does not match its recorded sha256",
            )
    return len(document["objects"])


def plan_steps(document):
    """Return the ODT steps of one manifest in deployment order.

    The entry point is not a step: it is the process that applies the steps, so
    it is named once in the plan header and verified like every other artifact.
    """

    entries = [
        entry
        for entry in document["objects"]
        if entry["phase"] == PHASE_ODT and entry["kind"] != manifest.KIND_DEPLOY
    ]
    return sorted(entries, key=lambda entry: (entry["order"], entry["artifact"]))


def plan_rows(steps):
    """Return the table rows of one plan: the step number, name and artifact."""

    return [
        (str(index), entry["name"], entry["artifact"])
        for index, entry in enumerate(steps, 1)
    ]


def dry_run(base, out_dir=OUT_DIR):
    """Print the plan of one tree and return the exit code of section 5."""

    document = read_manifest(base, out_dir)
    verified = verify_tree(base, document, out_dir)
    steps = plan_steps(document)
    if steps:
        presentation.emit(
            PLAN.format(
                manifest=f"{out_dir}/{MANIFEST}",
                entry=DEPLOY_SCRIPT,
                steps=_plural(len(steps), "ODT step"),
            )
        )
        presentation.render_table(HEADERS, plan_rows(steps), widths=COLUMN_WIDTHS)
    else:
        presentation.emit(EMPTY)
    presentation.emit_summary(
        SUMMARY.format(
            steps=_plural(len(steps), "ODT step"),
            artifacts=_plural(verified, "artifact"),
        )
    )
    return errors.EXIT_OK


def payload_bytes(document):
    """Return the JSON payload the child receives on stdin, as ASCII bytes."""

    tree = [
        {
            "kind": entry["kind"],
            "name": entry["name"],
            "artifact": entry["artifact"],
            "order": entry["order"],
        }
        for entry in document["objects"]
        if entry["phase"] == PHASE_ODT
    ]
    return json.dumps(
        {"acpgen_version": __version__, "out": OUT_DIR, "tree": tree},
        sort_keys=True,
        ensure_ascii=True,
    ).encode("ascii")


def child_environment(odt, environ=None):
    """Return the explicit environment allowlist of the child process."""

    values = os.environ if environ is None else environ
    environment = {
        name: values[name]
        for name in ENV_ALLOWLIST
        if isinstance(values.get(name), str) and values.get(name)
    }
    name = odt.password_env
    value = values.get(name)
    if isinstance(value, str) and value:
        environment[name] = value
    return environment


def spawn(argv, payload, environment, cwd):
    """Run the one child process: argv list, no shell, the payload on stdin.

    This is the single process seam of the package and the only place a child is
    started. ``argv`` is a list, ``shell`` is never set, the payload travels on
    stdin as JSON and the child receives exactly ``environment``.
    """

    return subprocess.run(
        argv,
        input=payload,
        cwd=str(cwd),
        env=environment,
        capture_output=True,
        text=False,
    )


def _password(odt, values):
    """Return the resolved ``password_env`` value, or fail closed."""

    name = odt.password_env
    value = values.get(name)
    if not isinstance(value, str) or not value.strip():
        raise errors.CredentialError(
            "CREDENTIAL_ENV_MISSING",
            f"environment variable {name} is not set (odt.password_env)",
        )
    return value


def deploy(base, logger, environ=None, spawn_function=None):
    """Run the real deployment and return the exit code of section 5."""

    values = os.environ if environ is None else environ
    conn_path = base.resolve_conn()
    if not conn_path.is_file():
        raise _fail("DEPLOY_CONN_MISSING", f"{CONN_NAME} is missing.")
    verdict = conn_config.file_mode_ok(conn_path)
    if verdict is conn_config.FileMode.REFUSED_WORLD_READABLE:
        raise _fail(
            "DEPLOY_CONN_MODE",
            f"{CONN_NAME} is group or world readable; restrict it to 0600",
        )
    if logger is not None and verdict is conn_config.FileMode.UNSUPPORTED_PLATFORM:
        logger.debug("credentials file mode is not checked on this platform")
    settings = conn_config.ConnConfig.from_mapping(yaml_io.load(conn_path))
    odt = settings.odt
    if odt is None:
        raise _fail("DEPLOY_ODT_SECTION", f"{CONN_NAME} has no odt section")
    password = _password(odt, values)
    log.register_password_env(odt.password_env)
    log.register_secret(password)
    document = read_manifest(base)
    verified = verify_tree(base, document)
    script = base.resolve(f"{OUT_DIR}/{DEPLOY_SCRIPT}")
    if not script.is_file():
        raise _fail(
            "DEPLOY_SCRIPT_MISSING",
            f"{OUT_DIR}/{DEPLOY_SCRIPT} is missing; run acpgen generate first",
        )
    from . import odt_api

    odt_api.require_client()
    argv = [sys.executable, str(script)]
    environment = child_environment(odt, values)
    run_child = spawn if spawn_function is None else spawn_function
    logger.debug("deploy: one child, %s artifacts verified", verified)
    completed = run_child(argv, payload_bytes(document), environment, base.root)
    code = int(getattr(completed, "returncode", errors.EXIT_FAILURE) or 0)
    _log_child(logger, completed)
    if code != errors.EXIT_OK:
        raise _fail(
            "DEPLOY_CHILD_FAILED",
            f"the ODT deploy script exited with code {code}",
        )
    steps = plan_steps(document)
    presentation.emit_summary(
        DEPLOYED.format(
            steps=_plural(len(steps), "ODT step"),
            tree=f"{OUT_DIR}/odt/",
        )
    )
    logger.debug("deploy: %s steps applied", len(steps))
    return errors.EXIT_OK


def _log_child(logger, completed):
    """Send the child's output to the console log sink, which redacts values."""

    if logger is None:
        return
    for name in ("stdout", "stderr"):
        data = getattr(completed, name, b"") or b""
        if isinstance(data, bytes):
            data = data.decode("ascii", "replace")
        for line in str(data).splitlines():
            if line.strip():
                logger.debug("deploy child %s: %s", name, line)


def run_deploy(
    args, workspace_root=None, log_path=None, environ=None, spawn_function=None
):
    """Run ``deploy`` and return the exit code of section 5.

    ``--dry-run`` returns before a logger exists, so it writes neither
    ``out/`` nor ``acpgen.log`` and cannot read a credential.
    """

    base = _workspace(workspace_root)
    if bool(getattr(args, "dry_run", False)):
        return dry_run(base)
    logger = log.get_logger(bool(getattr(args, "verbose", False)), path=log_path)
    return deploy(base, logger, environ=environ, spawn_function=spawn_function)
