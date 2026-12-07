"""ODT script generation (spec/acpgen.spec Part B sections 11, 12 and 15.8a).

One tree, one object per file of section 11::

    odt/entities.py            the source and target data entities
    odt/dataflows/<OBJECT>.py  one data flow per RDV object
    odt/workflow.py            the ordered workflow, hubs then links then
                               satellites (PIT and Bridge follow, task L6)
    odt/deploy.py              the entry point run by ``acpgen deploy``

**One rule table, two implementations.** This module iterates the same
:data:`acpgen.rules.LOAD_RULES` and :data:`acpgen.rules.SATELLITE_LOAD_RULES`
records as :mod:`acpgen.sqlgen`, and the same object list in the same order
(``hub`` then ``link`` then ``satellite``, satellites by load pattern then
name), so section 11's "the SQL in ``load/`` and the ODT data flow logic
implement the same rules" holds by construction here and is asserted against
the generated SQL text by ``tests/test_acpgen_odt.py``. A generated data flow
module carries the rule's ``strategy``, ``compare``, ``ordering``, ``overlap``,
``sql_template``, the resolved key columns and the object's column list, so a
change to a rule record changes the SQL *and* the ODT description of one run.

**Every artifact is declarative data, never a driver call.** A generated module
assigns constants and exposes ``describe()``; it imports nothing. The ODT client
- the only thing that talks to a database - lives in :mod:`acpgen.odt_api`, the
single third-party boundary of this task, and the generated ``deploy.py``
imports it inside ``main`` only. Nothing generated here is a credential, and
nothing generated here can hold one: the model and the metadata snapshot carry
names, types and load rules, and this module refuses any value that is not
plain ASCII.

**Determinism (section 13).** The output depends on ``acp_model.yaml``, the
snapshot, the model version and the pinned text of this module: no clock, no
host name, no locale, no environment lookup. :mod:`acpgen.generate` adds the
ASCII header of section 11 (banner plus model hash, no timestamp), so two runs
on the same model are byte-identical. Every line is at most 80 columns and
plain ASCII; a line that would not be is a coded ``GENERATE_LINE_WIDTH`` or
``GENERATE_NON_ASCII`` refusal rather than a silently wrapped one.

Identifiers pass :func:`acpgen.rules.reject` before they are emitted. That covers
the object names and every source view name that reaches a docstring or the
``SOURCE`` constant of a data flow, of ``odt/entities.py`` or of a Business Vault
module, so an ``A"B`` view name is refused - non-zero exit, nothing published -
exactly as the SQL side refuses it, instead of being quoted. The target and
source columns must exist in the snapshot, and no value of the model is inlined
into a statement: the generated description names the bind variables of the SQL
file instead. The docstring renderer escapes its content in addition
(:func:`_docstring`), because prose may carry a quote that no identifier refusal
covers.

**What stays unproven.** Section 15.8b - the objects actually created or updated
in an ODT instance - is Blocked as ``BLK-ODT-07``: no ODT instance is reachable
from this environment, and the exact capability of the ODT Python API is the
open assumption §17 item 3 of the specification.
"""

from . import errors, manifest, presentation, rules, sqlgen

PHASE_ODT = "odt"

DATAFLOW_DIR = "odt/dataflows"
STEP_DIR = "dataflows"
ENTITIES_FILE = "odt/entities.py"
WORKFLOW_FILE = "odt/workflow.py"
DEPLOY_FILE = "odt/deploy.py"
SUFFIX = ".py"

ENTITIES_NAME = "ENTITIES"
WORKFLOW_NAME = "WORKFLOW"
DEPLOY_NAME = "DEPLOY"

WORKFLOW_LABEL = "ACP_WORKFLOW"
#: Task L6: no group of section 11 is pending any more. The constant stays,
#: empty, because ``odt/workflow.py`` declares the key and the seam reads it.
PENDING_GROUPS = ()
#: The two Business Vault groups, appended to the workflow only when the model
#: declares a PIT or a Bridge, so a BV-free tree stays byte-identical.
BV_GROUPS = (sqlgen.KIND_PIT, sqlgen.KIND_BRIDGE)
GROUP_ORDER = tuple(rules.KIND_ORDER)

BINDS = (
    "batch_scn",
    "watermark_ts",
    "watermark_scn",
    "overlap_seconds",
    "record_source",
)

MAX_LINE = presentation.MAX_LINE
COMMENT = "# "
INDENT = "    "
BLANK = ""

SATELLITE_WORDS = sqlgen.SATELLITE_WORDS

TITLE_FLOW = "ODT data flow of {name} ({word})."
FLOW_SOURCE = "Source view {table}."
FLOW_NOTES = (
    "Declarative description of one load pattern: the target table, the source",
    "view, the key, the comparison, the ordering and the strategy, all read",
    "from the same rule table as the load SQL of this object. Applied by",
    "acpgen.odt_api, the only ODT client of the package; this file imports",
    "nothing and carries no credential.",
)
TITLE_ENTITIES = "ODT data entities of {source} and {target}."
ENTITIES_NOTES = (
    "One source data entity per view the model reads and one target data",
    "entity per RDV table the model writes. Applied before the data flows of",
    "odt/workflow.py; this file imports nothing and carries no credential.",
)
TITLE_WORKFLOW = "ODT workflow of {count}: hubs, links, then satellites."
TITLE_WORKFLOW_BV = "ODT workflow of {count}: hubs, links, satellites, PIT, Bridge."
WORKFLOW_NOTES = (
    "The order is the section 10.4 order of one batch: every hub, then every",
    "link, then the satellites by load pattern and name. PIT and Bridge steps",
    "follow the satellites when the model declares them (task L6). Every step",
    "is a path relative to the directory of this file; this file imports",
    "nothing and carries no credential.",
)
TITLE_DEPLOY = "ODT entry point of this tree, run by acpgen deploy."
DEPLOY_NOTES = (
    "`acpgen deploy` runs this file with sys.executable, passes its payload on",
    "stdin as JSON and gives the process an explicit environment. The plan of",
    "the tree comes from entities.py, workflow.py and the data flow modules",
    "beside this file; the ODT client lives in acpgen.odt_api, imported inside",
    "main only. No database driver is imported here.",
)

DEPLOY_BODY = (
    "import importlib.util",
    "import json",
    "import sys",
    "from pathlib import Path",
    "",
    "ROOT = Path(__file__).resolve().parent",
    "ENTITIES = \"entities.py\"",
    "WORKFLOW = \"workflow.py\"",
    "PAYLOAD_KEYS = (\"acpgen_version\", \"out\", \"tree\")",
    "MODULE_PREFIX = \"acpgen_odt_\"",
    "",
    "",
    "def load(relative):",
    '    """Load one module of this tree by its path and return it."""',
    "    path = ROOT / relative",
    "    name = MODULE_PREFIX + path.stem",
    "    spec = importlib.util.spec_from_file_location(name, path)",
    "    module = importlib.util.module_from_spec(spec)",
    "    spec.loader.exec_module(module)",
    "    return module",
    "",
    "",
    "def payload():",
    '    """Return the description of this tree, in deployment order."""',
    "    workflow = load(WORKFLOW)",
    "    steps = [load(relative).describe() for relative in workflow.STEPS]",
    "    return {",
    '        "entities": load(ENTITIES).describe(),',
    '        "steps": steps,',
    '        "workflow": workflow.describe(),',
    "    }",
    "",
    "",
    "def main(stdin=None):",
    '    """Read the deploy payload, apply the tree, print one result line."""',
    "    stream = sys.stdin if stdin is None else stdin",
    "    request = json.load(stream)",
    "    missing = [key for key in PAYLOAD_KEYS if key not in request]",
    "    if missing:",
    '        raise SystemExit("payload is missing " + missing[0])',
    "    from acpgen import odt_api",
    "    result = odt_api.run(payload())",
    "    sys.stdout.write(json.dumps(result, sort_keys=True) + \"\\n\")",
    '    return 0 if result.get("ok") else 1',
    "",
    "",
    'if __name__ == "__main__":',
    "    raise SystemExit(main())",
)


def _fail(code, message):
    """Return the coded generation error of one refusal."""

    return errors.GenerationError(code, message)


def dataflow_file(name):
    """Return the workspace-relative data flow path of one object, or raise."""

    return f"{DATAFLOW_DIR}/{rules.reject(name, 'the data flow name')}{SUFFIX}"


def workflow_step(name):
    """Return the workflow step of one object: a path relative to ``odt/``."""

    return f"{STEP_DIR}/{rules.reject(name, 'the data flow name')}{SUFFIX}"


def _py(text, what="value"):
    """Return one plain-ASCII Python string literal, or raise."""

    value = str(text)
    if not value:
        raise _fail(
            "GENERATE_LITERAL", f"{what} is empty and cannot enter generated Python"
        )
    for character in value:
        code = ord(character)
        if code < 0x20 or code == 0x7F:
            raise _fail(
                "GENERATE_LITERAL",
                f"{what} holds a control character and cannot enter generated Python",
            )
        if code > 0x7E:
            raise _fail(
                "GENERATE_LITERAL",
                f"{what} is not plain ASCII and cannot enter generated Python",
            )
    escaped = value.replace("\\", "\\\\").replace('"', '\\"')
    return '"' + escaped + '"'


def _constant(name, value):
    """Return one ``NAME = value`` line."""

    return f"{name} = {value}"


def _tuple_constant(name, values):
    """Return one tuple assignment, one item per line and no over-wide line."""

    items = list(values)
    if not items:
        return [f"{name} = ()"]
    lines = [f"{name} = ("]
    for value in items:
        if isinstance(value, str) and value.startswith('"'):
            item = value
        elif isinstance(value, str):
            item = _py(value)
        else:
            item = str(value)
        lines.append(f"{INDENT}{item},")
    lines.append(")")
    return lines


def _docstring(lines):
    """Return one module docstring: the title, a blank line, then the notes.

    Every line is escaped as the *content* of a Python string literal - the
    backslash doubled, the double quote backslashed - so no name and no note can
    close the ``\"\"\"`` delimiter or reopen a string literal after it. This is
    the one choke point every docstring of the tree passes through, and the
    escape is deliberate even though :func:`acpgen.rules.reject` already refuses
    such an identifier: prose added by another task may still carry a quote, and
    ``out/odt/deploy.py`` imports every data flow with ``exec_module``, so a
    literal that ends early would be executed as code instead of read as text.
    The read value of ordinary text is unchanged: escaping keeps the docstring
    text and the generated bytes of an allowlisted model identical.
    """

    escaped = [
        str(line).replace("\\", "\\\\").replace('"', '\\"') for line in lines
    ]
    rendered = ['"""' + escaped[0]]
    rendered.extend(escaped[1:])
    rendered.append('"""')
    return rendered


def _checked(lines, where="an artifact"):
    """Return the artifact text, refusing a non-ASCII or over-wide line."""

    for number, line in enumerate(lines, 1):
        if len(line) > MAX_LINE:
            raise _fail(
                "GENERATE_LINE_WIDTH",
                f"{where} line {number} exceeds {MAX_LINE} columns",
            )
        for character in line:
            if not 0x20 <= ord(character) <= 0x7E:
                raise _fail(
                    "GENERATE_NON_ASCII",
                    f"{where} line {number} is not plain ASCII",
                )
    return "\n".join(lines) + "\n"


def _document(blocks, where="an artifact"):
    """Join line blocks with one blank line and validate the result."""

    lines = []
    for index, block in enumerate(blocks):
        if index:
            lines.append(BLANK)
        lines.extend(block)
    return _checked(lines, where)


def _rdv_schema(current):
    """Return the allowlisted RDV schema name of the model, or raise."""

    name = str(current.target.rdv_schema or "").strip()
    if not name:
        raise _fail("GENERATE_SCHEMA_MISSING", "target.rdv_schema is missing")
    return rules.reject(name, "target.rdv_schema")


def _rule(item):
    """Return the load rule of one object, through the shared rule table."""

    if item.kind == rules.KIND_SATELLITE:
        return rules.rule_for_satellite(sqlgen.satellite_type(item))
    return rules.rule_for(item.kind)


def _hash_column(item, current):
    """Return the hash-key column of one object or of its parent, or raise."""

    conventions = current.conventions
    if item.kind == rules.KIND_SATELLITE:
        parent = str(item.body.parent or "")
        if not parent:
            raise _fail(
                "GENERATE_PARENT_UNKNOWN", f"satellite {item.name} names no parent"
            )
        return sqlgen.hk_column(parent, conventions)
    return sqlgen.hk_column(item.name, conventions)


def _snapshot_object(found, table_name):
    """Return the snapshot object of one source table, or raise."""

    item = found.find(table_name)
    if item is None:
        raise _fail(
            "GENERATE_TABLE_MISSING", f"{table_name} is not in the metadata snapshot"
        )
    return item


def _columns(found, table_name, names):
    """Return the allowlisted snapshot columns of one table, or raise."""

    item = _snapshot_object(found, table_name)
    present = {
        str(candidate.name).upper(): str(candidate.name)
        for candidate in item.columns
    }
    resolved = []
    for name in names:
        identifier = rules.reject(str(name), "a column")
        if identifier.upper() not in present:
            raise _fail(
                "GENERATE_COLUMN_MISSING",
                f"{table_name}.{identifier} is not a column of the snapshot",
            )
        resolved.append(identifier)
    return resolved


def _subsequence(found, item):
    """Return the sub-sequence columns of one multi-active satellite, or ``()``."""

    if item.kind != rules.KIND_SATELLITE:
        return []
    if _rule(item).sql_template != rules.SQL_TEMPLATE_MULTI_ACTIVE:
        return []
    names = _columns(found, item.table.name, item.body.subsequence)
    if not names:
        raise _fail(
            "GENERATE_SUBSEQUENCE_MISSING",
            f"multi-active satellite {item.name} declares no sub-sequence",
        )
    return names


def _key_columns(rule, hash_column, subsequence=()):
    """Return the resolved key columns one load rule demands, in order."""

    tokens = {
        "hash_key": hash_column,
        "load_dts": rules.LOAD_DTS_COLUMN,
        "subsequence": tuple(subsequence),
    }
    columns = []
    for token in rule.key_columns:
        if token not in tokens:
            raise _fail("GENERATE_RULE_MISSING", f"unknown key column token: {token}")
        value = tokens[token]
        if token == "subsequence":
            if not value:
                raise _fail(
                    "GENERATE_SUBSEQUENCE_MISSING",
                    "a rule keyed on a sub-sequence needs one",
                )
            columns.extend(value)
            continue
        columns.append(value)
    return columns


def _ordering(current, rule):
    """Return the resolved ordering columns of one load rule, in order."""

    tokens = {
        "change_ts": sqlgen.change_ts_column(current),
        "scn": sqlgen.scn_column(current),
    }
    resolved = []
    for token in rule.ordering:
        if token not in tokens:
            raise _fail("GENERATE_RULE_MISSING", f"unknown ordering token: {token}")
        resolved.append(tokens[token])
    return resolved


def _target_columns(current, found, item):
    """Return the target columns of one object, in section 10.2 order."""

    table = item.table.name
    hash_column = _hash_column(item, current)
    tail = [rules.LOAD_DTS_COLUMN, rules.RECORD_SOURCE_COLUMN]
    if item.kind == rules.KIND_HUB:
        business = _columns(found, table, item.body.business_key)
        if not business:
            raise _fail(
                "GENERATE_BUSINESS_KEY_MISSING",
                f"hub {item.name} declares no business key",
            )
        return [hash_column] + business + tail
    if item.kind == rules.KIND_LINK:
        owners = list(item.body.hubs)
        if len(owners) < 2:
            raise _fail(
                "GENERATE_LINK_HUBS", f"link {item.name} must join two hubs or more"
            )
        keys = [hash_column]
        for owner in owners:
            if not _columns(found, table, owner.columns):
                raise _fail(
                    "GENERATE_LINK_HUBS",
                    f"link {item.name} joins hub {owner.hub} without columns",
                )
            keys.append(sqlgen.hk_column(owner.hub, current.conventions))
        return keys + tail
    template = _rule(item).sql_template
    attributes = _columns(found, table, item.body.columns)
    if template == rules.SQL_TEMPLATE_MULTI_ACTIVE:
        return (
            [hash_column, rules.LOAD_DTS_COLUMN]
            + _subsequence(found, item)
            + [rules.HASHDIFF_COLUMN]
            + attributes
            + [rules.RECORD_SOURCE_COLUMN]
        )
    if template == rules.SQL_TEMPLATE_EFFECTIVITY:
        return [
            hash_column,
            rules.LOAD_DTS_COLUMN,
            rules.START_DTS_COLUMN,
            rules.END_DTS_COLUMN,
            rules.IS_ACTIVE_COLUMN,
            rules.RECORD_SOURCE_COLUMN,
        ]
    if template == rules.SQL_TEMPLATE_RECORD_TRACKING:
        return [
            hash_column,
            rules.LOAD_DTS_COLUMN,
            rules.IS_DELETED_COLUMN,
            rules.RECORD_SOURCE_COLUMN,
        ]
    if template == rules.SQL_TEMPLATE_SATELLITE:
        return (
            [hash_column, rules.LOAD_DTS_COLUMN, rules.HASHDIFF_COLUMN]
            + attributes
            + [rules.RECORD_SOURCE_COLUMN]
        )
    raise _fail(
        "GENERATE_RULE_MISSING",
        f"no ODT template for {item.name}: {template}",
    )


def _pattern_constants(current, found, item):
    """Return the extra constants of one load pattern: ``(constants, pairs)``."""

    if item.kind != rules.KIND_SATELLITE:
        return [], []
    template = _rule(item).sql_template
    if template == rules.SQL_TEMPLATE_MULTI_ACTIVE:
        subsequence = _subsequence(found, item)
        member = subsequence + [rules.HASHDIFF_COLUMN]
        lines = []
        lines.extend(_tuple_constant("SUBSEQUENCE", subsequence))
        lines.extend(_tuple_constant("MEMBER_COLUMNS", member))
        lines.append(_constant("HASHDIFF", _py(rules.HASHDIFF_COLUMN)))
        lines.append(
            _constant(
                "OPERATION_COLUMN",
                _py(sqlgen.operation_column(current), "cdc.operation_column"),
            )
        )
        lines.extend(_tuple_constant("DELETE_VALUES", list(current.cdc.delete_values)))
        pairs = [
            ("subsequence", "SUBSEQUENCE"),
            ("member_columns", "MEMBER_COLUMNS"),
            ("hashdiff", "HASHDIFF"),
            ("operation_column", "OPERATION_COLUMN"),
            ("delete_values", "DELETE_VALUES"),
        ]
        return lines, pairs
    if template == rules.SQL_TEMPLATE_EFFECTIVITY:
        lines = [
            _constant(
                "OPERATION_COLUMN",
                _py(sqlgen.operation_column(current), "cdc.operation_column"),
            )
        ]
        lines.extend(_tuple_constant("DELETE_VALUES", list(current.cdc.delete_values)))
        pairs = [
            ("operation_column", "OPERATION_COLUMN"),
            ("delete_values", "DELETE_VALUES"),
        ]
        return lines, pairs
    if template == rules.SQL_TEMPLATE_RECORD_TRACKING:
        lines = [
            _constant(
                "OPERATION_COLUMN",
                _py(sqlgen.operation_column(current), "cdc.operation_column"),
            )
        ]
        lines.extend(_tuple_constant("DELETE_VALUES", list(current.cdc.delete_values)))
        lines.append(_constant("FLAG_COLUMN", _py(rules.IS_DELETED_COLUMN)))
        pairs = [
            ("operation_column", "OPERATION_COLUMN"),
            ("delete_values", "DELETE_VALUES"),
            ("flag_column", "FLAG_COLUMN"),
        ]
        return lines, pairs
    lines = [_constant("HASHDIFF", _py(rules.HASHDIFF_COLUMN))]
    return lines, [("hashdiff", "HASHDIFF")]


def _describe(pairs):
    """Return the ``describe()`` function that returns ``pairs`` as a mapping."""

    lines = [
        BLANK,
        "def describe():",
        '    """Return this description as one plain mapping, in a fixed order."""',
        "    return {",
    ]
    for key, constant in pairs:
        lines.append(f"{INDENT * 2}{_py(key)}: {constant},")
    lines.append(f"{INDENT}}}")
    return lines


DESCRIBE_HEAD = (
    ("kind", "KIND"),
    ("name", "NAME"),
    ("order", "ORDER"),
    ("target", "TARGET"),
    ("source", "SOURCE"),
    ("sql_file", "SQL_FILE"),
    ("strategy", "STRATEGY"),
    ("compare", "COMPARE"),
    ("ordering", "ORDERING"),
    ("overlap", "OVERLAP"),
    ("template", "TEMPLATE"),
    ("key_columns", "KEY_COLUMNS"),
    ("columns", "COLUMNS"),
)

WORKFLOW_PAIRS = (
    ("name", "NAME"),
    ("group_order", "GROUP_ORDER"),
    ("pending_groups", "PENDING_GROUPS"),
    ("steps", "STEPS"),
)

ENTITIES_PAIRS = (
    ("source_schema", "SOURCE_SCHEMA"),
    ("target_schema", "TARGET_SCHEMA"),
    ("hash_algorithm", "HASH_ALGORITHM"),
    ("hash_bytes", "HASH_BYTES"),
    ("source_entities", "SOURCE_ENTITIES"),
    ("target_entities", "TARGET_ENTITIES"),
)


def dataflow(current, found, item, order):
    """Return the text of one data flow module of section 11."""

    rule = _rule(item)
    # The source view enters the docstring and the SOURCE constant: the same
    # allowlist refusal the load SQL applies, before anything is rendered.
    source_table = rules.reject(str(item.table.name), "a source view name")
    word = (
        SATELLITE_WORDS[sqlgen.satellite_type(item)]
        if item.kind == rules.KIND_SATELLITE
        else item.kind
    )
    title = TITLE_FLOW.format(name=item.name, word=word)
    blocks = [
        _docstring(
            [title, "", FLOW_SOURCE.format(table=source_table), ""]
            + list(FLOW_NOTES)
        )
    ]
    head = [
        _constant("NAME", _py(item.name)),
        _constant("KIND", _py(item.kind)),
        _constant("ORDER", str(int(order))),
        _constant("TARGET", _py(f"{_rdv_schema(current)}.{item.name}")),
        _constant("SOURCE", _py(f"{sqlgen.source_schema(current)}.{source_table}")),
        _constant("SQL_FILE", _py(f"load/{item.name}.sql")),
        _constant("STRATEGY", _py(rule.strategy)),
        _constant("COMPARE", _py(rule.compare)),
    ]
    head.extend(_tuple_constant("ORDERING", _ordering(current, rule)))
    head.append(_constant("OVERLAP", "True" if rule.overlap else "False"))
    head.append(_constant("TEMPLATE", _py(rule.sql_template)))
    head.extend(
        _tuple_constant(
            "KEY_COLUMNS",
            _key_columns(
                rule, _hash_column(item, current), _subsequence(found, item)
            ),
        )
    )
    head.extend(_tuple_constant("COLUMNS", _target_columns(current, found, item)))
    head.extend(_tuple_constant("BINDS", BINDS))
    extra, pairs = _pattern_constants(current, found, item)
    head.extend(extra)
    blocks.append(head)
    blocks.append(_describe(tuple(DESCRIBE_HEAD) + tuple(pairs)))
    return _document(blocks, dataflow_file(item.name))


def entities(current, found, members):
    """Return the text of ``odt/entities.py``."""

    source = sqlgen.source_schema(current)
    target = _rdv_schema(current)
    tables = []
    for item in members:
        # SOURCE_ENTITIES names a source view: same refusal, before rendering.
        name = rules.reject(str(item.table.name), "a source view name")
        if name not in tables:
            tables.append(name)
    lines = [
        _constant("SOURCE_SCHEMA", _py(rules.reject(source, "source.schema"))),
        _constant("TARGET_SCHEMA", _py(target)),
        _constant("HASH_ALGORITHM", _py(_hash_algorithm(current))),
        _constant("HASH_BYTES", str(rules.hash_bytes(_hash_algorithm(current)))),
    ]
    lines.extend(_tuple_constant("SOURCE_ENTITIES", tables))
    lines.extend(_tuple_constant("TARGET_ENTITIES", [item.name for item in members]))
    blocks = [
        _docstring(
            [TITLE_ENTITIES.format(source=source, target=target), ""]
            + list(ENTITIES_NOTES)
        ),
        lines,
        _describe(ENTITIES_PAIRS),
    ]
    return _document(blocks, ENTITIES_FILE)


def _hash_algorithm(current):
    """Return the hash algorithm of the model, refusing an unknown one."""

    name = str(current.conventions.hash_algorithm or "").strip().upper()
    rules.hash_bytes(name)
    return name


def workflow(members):
    """Return the text of ``odt/workflow.py``."""

    count = f"{len(members)} data flow" if len(members) == 1 else (
        f"{len(members)} data flows"
    )
    bv = any(item.kind in sqlgen.BV_KIND_ORDER for item in members)
    title = TITLE_WORKFLOW_BV if bv else TITLE_WORKFLOW
    groups = list(GROUP_ORDER) + (list(BV_GROUPS) if bv else [])
    blocks = [
        _docstring(
            [title.format(count=count), ""] + list(WORKFLOW_NOTES)
        ),
        [
            _constant("NAME", _py(WORKFLOW_LABEL)),
        ]
        + _tuple_constant("GROUP_ORDER", groups)
        + _tuple_constant("PENDING_GROUPS", list(PENDING_GROUPS))
        + _tuple_constant("STEPS", [workflow_step(item.name) for item in members]),
        _describe(WORKFLOW_PAIRS),
    ]
    return _document(blocks, WORKFLOW_FILE)


def deploy_script():
    """Return the text of ``odt/deploy.py``: the entry point of one tree."""

    blocks = [
        _docstring([TITLE_DEPLOY, ""] + list(DEPLOY_NOTES)),
        list(DEPLOY_BODY),
    ]
    return _document(blocks, DEPLOY_FILE)


def build(current, found):
    """Return ``(files, items)``: the ODT artifact bodies and manifest objects.

    ``files`` maps a workspace-relative artifact path to its body text; the
    ASCII header of section 11 is added by :mod:`acpgen.generate`. ``items`` is
    in deployment order: the entities, then every data flow of one batch, then
    the workflow, then the entry point.
    """

    members = sqlgen.objects(current)
    # Task L6: the Business Vault objects follow every RDV object, so the
    # workflow reads hubs, links, satellites, then PIT and Bridge.
    all_members = list(members) + list(sqlgen.bv_objects(current))
    files = {}
    items = [
        sqlgen.Item(
            manifest.KIND_ENTITIES, ENTITIES_NAME, PHASE_ODT, ENTITIES_FILE
        )
    ]
    files[ENTITIES_FILE] = entities(current, found, members)
    for order, item in enumerate(all_members, 1):
        relative = dataflow_file(item.name)
        if item.kind in sqlgen.BV_KIND_ORDER:
            files[relative] = bv_dataflow(current, found, item, order)
        else:
            files[relative] = dataflow(current, found, item, order)
        items.append(
            sqlgen.Item(item.kind, item.name, PHASE_ODT, relative)
        )
    files[WORKFLOW_FILE] = workflow(all_members)
    items.append(
        sqlgen.Item(manifest.KIND_WORKFLOW, WORKFLOW_NAME, PHASE_ODT, WORKFLOW_FILE)
    )
    files[DEPLOY_FILE] = deploy_script()
    items.append(
        sqlgen.Item(manifest.KIND_DEPLOY, DEPLOY_NAME, PHASE_ODT, DEPLOY_FILE)
    )
    return files, tuple(items)


__all__ = [
    "PHASE_ODT",
    "DATAFLOW_DIR",
    "ENTITIES_FILE",
    "WORKFLOW_FILE",
    "DEPLOY_FILE",
    "build",
    "dataflow",
    "dataflow_file",
    "workflow_step",
    "deploy_script",
    "entities",
    "workflow",
]


# ---------------------------------------------------------------------------
# Task L6 - PIT and Bridge data flows of the Business Vault (sections 10.2, 11).
# ---------------------------------------------------------------------------
#
# Appended section. The BV objects come from :func:`acpgen.sqlgen.bv_objects`,
# their rule record from :data:`acpgen.sqlgen.BV_LOAD_RULES` and their column
# list from the same ``pit_columns``/``bridge_columns`` functions the DDL uses,
# so the SQL of a PIT or a Bridge and its ODT description cannot disagree. The
# shape of a module is the one of every other data flow - the constants of
# :data:`DESCRIBE_HEAD` plus ``BINDS`` - because ``acpgen/odt_api.py`` pins that
# key set and is not this task's file.
#
# ``odt/entities.py`` keeps naming the RDV side only: its ``describe()`` carries
# the six keys of ``odt_api.ENTITY_KEYS``, which a BV target list would extend,
# and that module boundary is L5's. The BV targets are reached through the steps
# of the workflow, whose ``target`` names ``<bv_schema>.<object>``; the gap is
# recorded as ``LIM-L6-1`` in `docs/tasks/L6.md`.

TITLE_BV_FLOW = "ODT data flow of {name} ({word}) of the Business Vault."
BV_FLOW_NOTES = (
    "Declarative description of one Business Vault rebuild: the snapshot",
    "calendar, the target table, the key, the comparison and the strategy,",
    "all read from the same rule record as the load SQL of this object.",
    "Applied by acpgen.odt_api; this file imports nothing and carries no",
    "credential.",
)
BV_BINDS = (sqlgen.SNAPSHOT_FROM_BIND, sqlgen.SNAPSHOT_TO_BIND)


def _bv_source(current, item):
    """Return the source view whose batch feeds one BV object, or raise.

    The view enters the docstring and the SOURCE constant of the module, so it
    passes the same allowlist refusal the RDV data flow applies to its own
    source view; :func:`bv_dataflow` calls this once per module and reuses it.
    """

    if item.kind == sqlgen.KIND_PIT:
        hub, _ = sqlgen.pit_parts(current, item)
        name = hub.table.name
    else:
        _, links = sqlgen.bridge_parts(current, item)
        name = links[0].table.name
    return rules.reject(str(name), "a source view name")


def bv_dataflow(current, found, item, order):
    """Return the text of one PIT or Bridge data flow module (task L6)."""

    rule = sqlgen.bv_rule(item.kind)
    word = sqlgen.BV_WORDS[item.kind]
    if item.kind == sqlgen.KIND_PIT:
        columns = sqlgen.pit_columns(current, item)[0]
        hashes = sqlgen.pit_hash_columns(current, item)
    else:
        columns = sqlgen.bridge_columns(current, item)[0]
        hashes = sqlgen.bridge_hash_columns(current, item)
    target = f"{sqlgen.bv_schema(current)}.{item.name}"
    source_view = _bv_source(current, item)
    source = f"{sqlgen.source_schema(current)}.{source_view}"
    blocks = [
        _docstring(
            [
                TITLE_BV_FLOW.format(name=item.name, word=word),
                "",
                FLOW_SOURCE.format(table=source_view),
                "",
            ]
            + list(BV_FLOW_NOTES)
        )
    ]
    head = [
        _constant("NAME", _py(item.name)),
        _constant("KIND", _py(item.kind)),
        _constant("ORDER", str(int(order))),
        _constant("TARGET", _py(target)),
        _constant("SOURCE", _py(source)),
        _constant("SQL_FILE", _py(f"load/{item.name}.sql")),
        _constant("STRATEGY", _py(rule.strategy)),
        _constant("COMPARE", _py(rule.compare)),
    ]
    head.extend(_tuple_constant("ORDERING", _ordering(current, rule)))
    head.append(_constant("OVERLAP", "True" if rule.overlap else "False"))
    head.append(_constant("TEMPLATE", _py(rule.sql_template)))
    head.extend(_tuple_constant("KEY_COLUMNS", sqlgen.bv_key_columns(rule, hashes)))
    head.extend(_tuple_constant("COLUMNS", columns))
    head.extend(_tuple_constant("BINDS", BV_BINDS))
    blocks.append(head)
    blocks.append(_describe(tuple(DESCRIBE_HEAD)))
    return _document(blocks, dataflow_file(item.name))
