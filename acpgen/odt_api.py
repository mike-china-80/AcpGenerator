"""The single ODT client seam (spec/acpgen.spec Part B sections 12 and 15.8b).

Everything that would talk to an Oracle Data Transforms instance lives here and
nowhere else in the package, and **nothing here imports a database driver at
module import time**: :func:`driver` imports it inside its own body, so
``acpgen.deploy --dry-run`` - which never imports this module at all - and every
offline test keep working in an environment without the ``db`` extra.

Three pieces, in the order a deployment uses them:

- **the request** - :func:`load_request` reads ``conn.yaml`` through
  :mod:`acpgen.yaml_io` at run time, resolves the ``odt`` section and fails
  closed on a missing ``password_env``; the value is returned to the caller and
  registered for redaction, never printed and never written;
- **the client** - the generated ``out/odt/deploy.py`` hands a plan to
  :func:`run`, which builds the client with :func:`default_client`. The client is
  any object with the four operations of :data:`CLIENT_OPERATIONS`; a test
  injects a recorder, and a real deployment would inject the ODT binding;
- **the plan** - :func:`apply` creates or updates, in order, the connection, one
  entity per source and target table, one data flow per RDV object and the
  ordered workflow. Descriptions come from the generated ``out/odt/`` modules,
  so the plan and the generated SQL implement the same rule records.

**Why the default client refuses.** The exact capability of the ODT Python API
is open assumption §17 item 3 of the specification: no approved ODT instance is
reachable from this environment, so a binding would be invented rather than
verified. :func:`default_client` therefore imports the driver (proving the
``db`` extra is present), and then refuses with the coded
``ODT_CLIENT_UNBOUND`` message that names ``BLK-ODT-07`` and its reopen
condition. Passing an explicit client bypasses that refusal, which is how
:func:`apply` is proven offline. Section 15.8b stays Blocked; section 15.8a -
the dry-run plan and its integrity - is the verified half.

The password value and the value of any environment variable are never echoed
here: a ``password_env`` appears as a **name**, the resolved value goes to the
client and to :func:`acpgen.log.register_secret` only (section 14.1 bound 2).
"""

import importlib.util
import os

from . import config as conn_config
from . import errors, log, workspace, yaml_io

DRIVER_MODULE = "oracledb"

CLIENT_MISSING_CODE = "ODT_CLIENT_MISSING"
CLIENT_MISSING_MESSAGE = (
    "oracledb is not installed; install acpgen[db] to deploy to ODT"
)
CLIENT_BROKEN_CODE = "ODT_CLIENT_BROKEN"
CLIENT_BROKEN_MESSAGE = "oracledb cannot be loaded; install acpgen[db] again"
CLIENT_UNBOUND_CODE = "ODT_CLIENT_UNBOUND"
CLIENT_UNBOUND_MESSAGE = (
    "the ODT client binding is not verified in this build; BLK-ODT-07 reopens it"
)
CLIENT_INCOMPLETE_CODE = "ODT_CLIENT_INCOMPLETE"
PLAN_CODE = "ODT_PLAN_INVALID"
SECTION_CODE = "ODT_SECTION_MISSING"
CONNECTION_CODE = "ODT_CONNECTION_MISSING"

ENSURE_CONNECTION = "ensure_connection"
ENSURE_ENTITY = "ensure_entity"
ENSURE_FLOW = "ensure_flow"
ENSURE_WORKFLOW = "ensure_workflow"
CLIENT_OPERATIONS = (
    ENSURE_CONNECTION,
    ENSURE_ENTITY,
    ENSURE_FLOW,
    ENSURE_WORKFLOW,
)

PLAN_KEYS = ("entities", "steps", "workflow")
ENTITY_KEYS = (
    "source_schema",
    "target_schema",
    "hash_algorithm",
    "hash_bytes",
    "source_entities",
    "target_entities",
)
STEP_KEYS = (
    "kind",
    "name",
    "order",
    "target",
    "source",
    "sql_file",
    "strategy",
    "compare",
    "ordering",
    "overlap",
    "template",
    "key_columns",
    "columns",
)
STEP_OPTIONAL_KEYS = (
    "subsequence",
    "member_columns",
    "hashdiff",
    "operation_column",
    "delete_values",
    "flag_column",
)
WORKFLOW_KEYS = ("name", "group_order", "pending_groups", "steps")


def available():
    """True when the driver can be imported later; imports nothing now."""

    try:
        return importlib.util.find_spec(DRIVER_MODULE) is not None
    except (ImportError, ValueError):
        return False


def require_client():
    """Refuse early when the driver is absent, before a child process starts."""

    if not available():
        raise errors.DeployError(CLIENT_MISSING_CODE, CLIENT_MISSING_MESSAGE)
    return True


def driver():
    """Import the driver lazily and return it (the ``db`` extra)."""

    try:
        import oracledb
    except ModuleNotFoundError:
        raise errors.DeployError(CLIENT_MISSING_CODE, CLIENT_MISSING_MESSAGE) from None
    except ImportError:
        raise errors.DeployError(CLIENT_BROKEN_CODE, CLIENT_BROKEN_MESSAGE) from None
    return oracledb


def default_client(odt, password, factory=None):
    """Return the client of :data:`CLIENT_OPERATIONS`, or refuse with a code.

    ``factory`` is the injection seam: it receives the ``odt`` section and the
    resolved password and returns a client. Without it the driver is imported
    (so an install without the ``db`` extra refuses here, not halfway through a
    deployment) and the unverified binding refuses with
    ``ODT_CLIENT_UNBOUND``.
    """

    if factory is not None:
        client = factory(odt, password)
        operations(client)
        return client
    driver()
    raise errors.DeployError(CLIENT_UNBOUND_CODE, CLIENT_UNBOUND_MESSAGE)


def operations(client):
    """Return the four operations of ``client``, or refuse with a code."""

    found = {}
    for name in CLIENT_OPERATIONS:
        operation = getattr(client, name, None)
        if not callable(operation):
            raise errors.DeployError(
                CLIENT_INCOMPLETE_CODE,
                f"the ODT client has no {name} operation "
                f"(expected {', '.join(CLIENT_OPERATIONS)})",
            )
        found[name] = operation
    return found


def _fail(code, message):
    """Return the coded deployment error of one refusal."""

    return errors.DeployError(code, message)


def _mapping(value, keys, what, optional=()):
    """Return ``value`` when it is a mapping with ``keys``, or refuse."""

    if not isinstance(value, dict):
        raise _fail(PLAN_CODE, f"{what} must be a mapping")
    missing = [key for key in keys if key not in value]
    if missing:
        raise _fail(PLAN_CODE, f"{what} has no {missing[0]}")
    allowed = set(keys) | set(optional)
    extra = [str(key) for key in value if key not in allowed]
    if extra:
        raise _fail(PLAN_CODE, f"{what} has an unknown key: {sorted(extra)[0]}")
    return value


def _sequence(value, what):
    """Return ``value`` when it is a list or tuple, or refuse."""

    if isinstance(value, (str, bytes)) or not isinstance(value, (list, tuple)):
        raise _fail(PLAN_CODE, f"{what} must be a list")
    return list(value)


def check_plan(plan):
    """Return ``plan`` when it is a well-formed generated plan, or refuse."""

    _mapping(plan, PLAN_KEYS, "the ODT plan")
    entities = _mapping(plan["entities"], ENTITY_KEYS, "the ODT entities")
    for key in ("source_entities", "target_entities"):
        _sequence(entities[key], f"the ODT entities {key}")
    steps = _sequence(plan["steps"], "the ODT steps")
    for index, step in enumerate(steps):
        _mapping(
            step, STEP_KEYS, f"the ODT step {index}", optional=STEP_OPTIONAL_KEYS
        )
        for key in ("kind", "name", "target", "source", "template"):
            if not isinstance(step[key], str) or not step[key].strip():
                raise _fail(PLAN_CODE, f"the ODT step {index} has an empty {key}")
        _sequence(step["key_columns"], f"the ODT step {index} key_columns")
        _sequence(step["columns"], f"the ODT step {index} columns")
    workflow = _mapping(plan["workflow"], WORKFLOW_KEYS, "the ODT workflow")
    if not isinstance(workflow["name"], str) or not workflow["name"].strip():
        raise _fail(PLAN_CODE, "the ODT workflow has no name")
    _sequence(workflow["group_order"], "the ODT workflow group_order")
    _sequence(workflow["pending_groups"], "the ODT workflow pending_groups")
    _sequence(workflow["steps"], "the ODT workflow steps")
    return plan


def load_request(conn_path=None, environ=None):
    """Return ``(odt, password)`` of one ``conn.yaml``, failing closed.

    The path is containment-checked by :class:`acpgen.workspace.Workspace`, the
    file is read through :mod:`acpgen.yaml_io`, the ``odt`` section must be
    present and its ``password_env`` variable must be set and non-empty. The
    message names the variable and never its value.
    """

    values = os.environ if environ is None else environ
    base = workspace.Workspace(os.getcwd())
    path = base.resolve_conn(conn_path)
    if not path.is_file():
        raise _fail(CONNECTION_CODE, f"{path.name} is missing.")
    settings = conn_config.ConnConfig.from_mapping(yaml_io.load(path))
    odt = settings.odt
    if odt is None:
        raise _fail(SECTION_CODE, f"{path.name} has no odt section")
    name = odt.password_env
    value = values.get(name)
    if not value:
        raise errors.CredentialError(
            "CREDENTIAL_ENV_MISSING",
            f"environment variable {name} is not set (odt.password_env)",
        )
    log.register_password_env(name)
    log.register_secret(value)
    return odt, str(value)


def apply(plan, client, odt=None, password=None):
    """Apply one plan: connection, entities, data flows, then the workflow.

    Returns a small JSON-serialisable summary; the client decides how an object
    is created or updated, and prefers referencing an existing connection by
    name over creating a second one (section 12).
    """

    checked_plan = check_plan(plan)
    found = operations(client)
    connection = found[ENSURE_CONNECTION](odt, password)
    entities = checked_plan["entities"]
    created = 0
    for schema, names in (
        (entities["source_schema"], entities["source_entities"]),
        (entities["target_schema"], entities["target_entities"]),
    ):
        for name in names:
            found[ENSURE_ENTITY](connection, schema, name)
            created += 1
    flows = 0
    for step in checked_plan["steps"]:
        found[ENSURE_FLOW](connection, step)
        flows += 1
    found[ENSURE_WORKFLOW](connection, checked_plan["workflow"])
    return {
        "ok": True,
        "entities": created,
        "flows": flows,
        "workflows": 1,
    }


def run(plan=None, conn_path=None, environ=None, factory=None, client=None):
    """Apply one generated tree and return the summary of :func:`apply`.

    Called by the generated ``out/odt/deploy.py`` inside the child process of
    ``acpgen deploy``: the connection identity is read from ``conn.yaml`` at run
    time, the password from its ``password_env`` variable, and the client is
    either injected or built by :func:`default_client`.
    """

    checked = check_plan(plan)
    odt, password = load_request(conn_path=conn_path, environ=environ)
    target = client if client is not None else default_client(
        odt, password, factory=factory
    )
    return apply(checked, target, odt=odt, password=password)


__all__ = [
    "CLIENT_OPERATIONS",
    "apply",
    "available",
    "check_plan",
    "default_client",
    "driver",
    "load_request",
    "operations",
    "require_client",
    "run",
]
