"""The committed scripted demo of the five operator-facing surfaces.

Plan task ``T10b``, acceptance check section 4.12. One command replays every
shipped surface of this build on **synthetic input only**, writes the captured
bytes to a tree and diffs that tree against the committed ``expected/`` tree.
A recursive diff that is not empty is the failure; nothing here is a captured
live session, and nothing here reaches ``conn.yaml``, a database, a socket or a
child process.

What is replayed, and through which entry point:

| File | Surface | Entry point |
| --- | --- | --- |
| ``00-exit-codes.txt`` | all | the exit code of every run below |
| ``01-select-prompt.txt`` | the ``select`` prompt | ``acpgen.cli.main(["select", "--interactive"])`` with a typing stdin handle |
| ``02-select-filter-empty.txt`` | the prompt's empty filter | the same run, two characters that match no object |
| ``03-select-persisted.txt`` | what ``Enter`` wrote | ``tables[].selected`` read back from the model |
| ``04-select-refusal.err`` | the prompt without a terminal | the same command with ``isatty`` false |
| ``05-generate-tree.txt`` | the ``generate`` summary | ``acpgen.cli.main(["generate", "--target", "all"])`` |
| ``06-out-tree.txt`` | the tree the summary names | a sorted walk of ``out/`` after that run |
| ``07``-``10`` | the two refusals | ``validate`` and ``generate`` on one defective model each |
| ``11-refusal-model-missing.err`` | the precondition refusal | ``generate`` in a directory with no model |
| ``12``-``14`` | the renderer at three of its four surfaces | ``transcripts.render``, ``render_stream``, ``external.render_external_text`` |
| ``15-gui-root.html``, ``16-gui-about.html`` | the two loopback pages | ``gui.render_root()``, ``gui.render_about()``, the bytes the routes serve |

The demo is **derivative**: every string it captures belongs to the code, and
each page under ``docs/design/as-built/`` is where those strings are read as a
design record. The demo invents no copy and claims no conformance.

Usage, from the repository root, on the acceptance baseline (win64 CPython
3.14.7 through the repository ``.venv``):

    .venv/Scripts/python.exe docs/design/demo/demo.py            # diff, print, exit 0
    .venv/Scripts/python.exe docs/design/demo/demo.py --keep DIR # also keep the tree

The exit code is 0 only when the tree is complete and the recursive diff against
``expected/`` is empty. ``--keep`` leaves the tree where a reviewer can run
``diff -r`` by hand; without it the tree lives in a temporary directory and is
removed after the comparison.
"""

import argparse
import io
import json
import os
import shutil
import sys
import tempfile
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

DEMO_ROOT = Path(__file__).resolve().parent
REPO_ROOT = DEMO_ROOT.parents[2]
EXPECTED_ROOT = DEMO_ROOT / "expected"
for _entry in (REPO_ROOT,):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

from acpgen import cli, gui, yaml_io  # noqa: E402
from orchestration import external, transcripts  # noqa: E402

# The synthetic model. Two source views, one hub, one link and two satellites:
# enough to make the generate table carry the three phases, the manifest row and
# a truncated artifact cell, and small enough to read in a review.
MODEL = """\
version: 1
source:
  schema: CDC_VIEW
  record_source_pattern: "CDC_VIEW.{table}"
target:
  rdv_schema: RDV
  bv_schema: BV
conventions:
  hash_algorithm: SHA256
  bk_delimiter: "||"
  null_replacement: "^^"
  normalize: [TRIM, UPPER]
  prefixes: {hub: HUB_, link: LNK_, sat: SAT_, msat: MSAT_, esat: ESAT_, rtsat: RTS_, pit: PIT_, bridge: BRG_}
cdc:
  change_ts_column: CDC_TS
  operation_column: CDC_OP
  delete_values: [D]
  excluded_from_hashdiff: [CDC_TS, CDC_OP, CDC_SCN]

tables:
  - name: CUSTOMER_V
    selected: true
    origin: user
    confidence: 0.92
    hubs:
      - name: HUB_CUSTOMER
        business_key: [CUSTOMER_NO]
    links: []
    satellites:
      - name: SAT_CUSTOMER_CDC
        parent: HUB_CUSTOMER
        type: standard
        columns: [FIRST_NAME, LAST_NAME, EMAIL]
  - name: ORDER_LINE_V
    selected: true
    origin: user
    confidence: 0.71
    hubs: []
    links:
      - name: LNK_ORDER_PRODUCT
        hubs:
          - {hub: HUB_ORDER, columns: [ORDER_NO]}
          - {hub: HUB_PRODUCT, columns: [PRODUCT_CODE]}
    satellites:
      - name: SAT_ORDER_PRODUCT_LINE
        parent: LNK_ORDER_PRODUCT
        type: standard
        columns: [QUANTITY, UNIT_PRICE]

pits: []
bridges: []
"""

# The model the prompt is driven on, so one frame carries all three status
# words: `changed` for an entry whose satellite names a column the snapshot no
# longer holds, `already-modelled` for a bare entry whose objects the snapshot
# still lists, and `new` for the third snapshot object, which no entry names.
MODEL_PROMPT = MODEL.replace(
    "        columns: [FIRST_NAME, LAST_NAME, EMAIL]\n",
    "        columns: [FIRST_NAME, LAST_NAME, BIRTH_DATE, EMAIL]\n",
).replace(
    "    hubs: []\n"
    "    links:\n"
    "      - name: LNK_ORDER_PRODUCT\n"
    "        hubs:\n"
    "          - {hub: HUB_ORDER, columns: [ORDER_NO]}\n"
    "          - {hub: HUB_PRODUCT, columns: [PRODUCT_CODE]}\n"
    "    satellites:\n"
    "      - name: SAT_ORDER_PRODUCT_LINE\n"
    "        parent: LNK_ORDER_PRODUCT\n"
    "        type: standard\n"
    "        columns: [QUANTITY, UNIT_PRICE]\n",
    "    hubs: []\n    links: []\n    satellites: []\n",
)

# `DB-20`: a standard satellite with no attribute column stores one constant
# HASHDIFF, so the comparison of section 10.3 can never become true again.
MODEL_SATELLITE_NO_ATTRIBUTE = MODEL.replace(
    "        columns: [QUANTITY, UNIT_PRICE]\n",
    "        columns: []\n",
)

# `DB-23`: a PIT addresses one row per (hash key, LOAD_DTS) pair, and a
# multi-active satellite holds several, so the pair cannot address them.
MODEL_PIT_MULTI_ACTIVE = MODEL.replace(
    "        columns: [FIRST_NAME, LAST_NAME, EMAIL]\n",
    "        columns: [FIRST_NAME, LAST_NAME, EMAIL]\n"
    "      - name: MSAT_CUSTOMER_EMAIL\n"
    "        parent: HUB_CUSTOMER\n"
    "        type: multi_active\n"
    "        columns: [EMAIL]\n",
).replace(
    "\npits: []\n",
    "\npits:\n"
    "  - name: PIT_CUSTOMER_MAIL\n"
    "    hub: HUB_CUSTOMER\n"
    "    satellites: [MSAT_CUSTOMER_EMAIL]\n"
    "    snapshot: daily\n",
)


def _column(name, data_type, nullable, position):
    """One snapshot column, in the shape ``metadata/<schema>.json`` stores."""

    return {
        "name": name,
        "data_type": data_type,
        "nullable": nullable,
        "position": position,
        "comment": None,
    }


def _object(name, kind, columns, row_count):
    """One snapshot object, in the shape ``metadata/<schema>.json`` stores."""

    return {
        "name": name,
        "kind": kind,
        "comment": None,
        "row_count": row_count,
        "columns": columns,
        "constraints": [],
        "unique_indexes": [],
        "lineage": {},
    }


SNAPSHOT = {
    "schema": "CDC_VIEW",
    "snapshot_version": 1,
    "objects": [
        _object(
            "CUSTOMER_V",
            "VIEW",
            [
                _column("CUSTOMER_NO", "VARCHAR2(20)", False, 1),
                _column("FIRST_NAME", "VARCHAR2(40)", True, 2),
                _column("LAST_NAME", "VARCHAR2(40)", True, 3),
                _column("EMAIL", "VARCHAR2(120)", True, 4),
                _column("CDC_TS", "TIMESTAMP(6)", False, 5),
                _column("CDC_OP", "CHAR(1)", False, 6),
                _column("CDC_SCN", "NUMBER", False, 7),
            ],
            1200,
        ),
        _object(
            "ORDER_LINE_V",
            "VIEW",
            [
                _column("ORDER_NO", "VARCHAR2(20)", False, 1),
                _column("LINE_NO", "NUMBER", False, 2),
                _column("PRODUCT_CODE", "VARCHAR2(20)", False, 3),
                _column("QUANTITY", "NUMBER", True, 4),
                _column("UNIT_PRICE", "NUMBER", True, 5),
                _column("CDC_TS", "TIMESTAMP(6)", False, 6),
                _column("CDC_OP", "CHAR(1)", False, 7),
                _column("CDC_SCN", "NUMBER", False, 8),
            ],
            48321,
        ),
        # The third object carries the `new` status word: the snapshot lists it
        # and no model entry names it. Its statistics are stale, which is why
        # its row count prints the `-` of section 5.2 item 13.
        _object(
            "PRODUCT",
            "TABLE",
            [
                _column("PRODUCT_CODE", "VARCHAR2(20)", False, 1),
                _column("PRODUCT_NAME", "VARCHAR2(80)", True, 2),
                _column("CDC_TS", "TIMESTAMP(6)", False, 3),
                _column("CDC_OP", "CHAR(1)", False, 4),
                _column("CDC_SCN", "NUMBER", False, 5),
            ],
            None,
        ),
    ],
}

# The stored transcript records of the renderer surfaces. Stored, never
# captured: one fixed stamp, so a full-line diff is possible, and no field
# carries a secret, because the demo is not redaction evidence.
STAMP = "2026-12-05T14:10:43.718246+00:00"


def _record(**fields):
    base = {"ts": fields.pop("ts", STAMP), "seq": fields.pop("seq", 1),
            "dir": fields.pop("dir", "in")}
    base.update(fields)
    return base


def _item_completed(item, seq):
    return _record(seq=seq, method="item/completed",
                   params={"sessionId": "demo-session", "item": item})


def _session_update(kind, seq, **fields):
    update = {"sessionUpdate": kind}
    update.update(fields)
    return _record(seq=seq, method="session/update",
                   params={"sessionId": "demo-session", "update": update})


RECORDS = [
    _item_completed({"type": "userMessage", "text": "summarise the plan"}, 1),
    _item_completed({"type": "agentMessage", "text": "reading the plan"}, 2),
    _session_update("tool_call", 3, toolCallId="call-1",
                    toolCall={"title": "Starting team_lead", "kind": "execute",
                              "status": "in_progress"},
                    content=[{"type": "text", "text": "first output line"}]),
    _session_update("usage_update", 4, used=55245, size=400000,
                    _meta={"promptTokens": 529440, "completionTokens": 9549,
                           "cachedTokens": 478080, "totalTokens": 538989}),
    _record(seq=5, dir="stderr", level="warn",
            payload="unrecognized configuration setting"),
    _record(seq=6, id=2, error={"code": -32601, "message": "no such method"}),
]
RECORD_TEXT = "".join(json.dumps(record) + "\n" for record in RECORDS)

# The renderer's budget: the canonical width of the CLI, `--follow` and the MCP
# tool (`transcripts.TRANSCRIPT_WIDTH`). The GUI pane passes its own column
# width to the same function, which is why one renderer serves four surfaces.
TRANSCRIPT_WIDTH = 80

# The keystrokes of the driven prompt: select the row under the cursor, move
# down, select the next row, write the model. `--interactive` reads its keys
# from the terminal handle, which is what makes this a replay of the shipped
# path rather than a call into the prompt's internals.
PROMPT_KEYSTROKES = "\t" + "\x1b[B" + "\t" + "\r"

# Two characters that match no object, then the end of the key stream, which
# cancels like `Esc`: the empty-filter frame appears and nothing is written.
FILTER_KEYSTROKES = "ZZ"


class _Typing(io.StringIO):
    """A stdin handle that is (or is not) a terminal and answers with keystrokes.

    ``isatty`` is the seam of ``presentation.require_tty``; ``reads`` counts what
    the run asked the handle for, so the refusal records no read at all.
    """

    def __init__(self, keystrokes="", tty=True):
        super().__init__(keystrokes)
        self._tty = tty

    def isatty(self):
        return self._tty

    def read(self, *args, **kwargs):
        if not self._tty:
            raise AssertionError("a terminal-less run must not read stdin")
        return super().read(*args, **kwargs)

    def readline(self, *args, **kwargs):
        if not self._tty:
            raise AssertionError("a terminal-less run must not read stdin")
        return super().readline(*args, **kwargs)


def workspace(root, model=None):
    """Write one synthetic workspace under ``root`` and return it."""

    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    if model is not None:
        (root / "acp_model.yaml").write_text(model, encoding="utf-8", newline="\n")
        (root / "metadata").mkdir(exist_ok=True)
        (root / "metadata" / "CDC_VIEW.json").write_text(
            json.dumps(SNAPSHOT, indent=2) + "\n", encoding="utf-8", newline="\n"
        )
    return root


def run(argv, root, stdin=None):
    """Run one CLI invocation in ``root`` and return ``(code, out, err)``.

    ``root`` is the working directory of the run, so ``acpgen.log`` and ``out/``
    land inside the synthetic workspace and never in the repository.
    """

    out, err = io.StringIO(), io.StringIO()
    here = os.getcwd()
    original_stdin = sys.stdin
    os.chdir(root)
    if stdin is not None:
        sys.stdin = stdin
    try:
        with redirect_stderr(err), redirect_stdout(out):
            code = cli.main(list(argv))
    finally:
        sys.stdin = original_stdin
        os.chdir(here)
    return code, out.getvalue(), err.getvalue()


def tree_of(root):
    """The sorted relative paths of ``root``, directories with a trailing slash."""

    root = Path(root)
    lines = []
    for path in sorted(root.rglob("*")):
        relative = path.relative_to(root).as_posix()
        lines.append(relative + "/" if path.is_dir() else relative)
    return lines


def selection_of(model_path):
    """The ``tables[]`` names and their ``selected`` flag, in file order."""

    document = yaml_io.load(Path(model_path))
    lines = []
    for entry in document.get("tables") or []:
        lines.append(f"tables[].selected: {entry.get('name')} = "
                     f"{str(bool(entry.get('selected'))).lower()}")
    return lines + [f"tables[] entries: {len(document.get('tables') or [])}"]


def folded_lines(text, width):
    """How many physical lines ``text`` occupies at ``width`` columns."""

    if width <= 0:
        raise ValueError("width must be positive")
    total = 0
    for line in text.splitlines():
        total += max(1, -(-len(line) // width))
    return total


def build(target):
    """Capture every surface into ``target``; return ``(parity, renderer_equal)``."""

    target = Path(target)
    target.mkdir(parents=True, exist_ok=True)

    def write(name, text):
        (target / name).write_text(text, encoding="utf-8", newline="\n")

    scratch = Path(tempfile.mkdtemp(prefix="acpgen-demo-"))
    codes = []

    def note(name, code):
        codes.append(f"{name} exit={code}")

    # The console prompt of Part B section 7, driven by four keystrokes.
    prompt_root = workspace(scratch / "prompt", MODEL_PROMPT)
    code, out, err = run(["select", "--interactive"], prompt_root,
                         stdin=_Typing(PROMPT_KEYSTROKES))
    write("01-select-prompt.txt", out)
    write("03-select-persisted.txt",
          "\n".join(selection_of(prompt_root / "acp_model.yaml")) + "\n")
    note("01-select-prompt", code)

    # The same prompt after two characters that match no object.
    filter_root = workspace(scratch / "filter", MODEL_PROMPT)
    code, out, err = run(["select", "--interactive"], filter_root,
                         stdin=_Typing(FILTER_KEYSTROKES))
    write("02-select-filter-empty.txt", out)
    note("02-select-filter-empty", code)

    # The refusal of section 5.2 item 16: no terminal, one line, exit 1.
    refusal_root = workspace(scratch / "refusal", MODEL_PROMPT)
    code, out, err = run(["select", "--interactive"], refusal_root,
                         stdin=_Typing("", tty=False))
    write("04-select-refusal.err", err)
    note("04-select-refusal", code)

    # The three-phase tree of `--target all`, and the tree its summary names.
    generate_root = workspace(scratch / "generate", MODEL)
    code, out, err = run(["generate", "--target", "all"], generate_root)
    write("05-generate-tree.txt", out)
    write("06-out-tree.txt", "\n".join(tree_of(generate_root / "out")) + "\n")
    note("05-generate-tree", code)

    # The two refusals of `T4`: `validate` and `generate` print one identical
    # line for the same model, so the demo records both streams of each.
    parity = []
    for prefix, name, model in (
        ("07", "satellite-no-attribute", MODEL_SATELLITE_NO_ATTRIBUTE),
        ("09", "pit-multi-active", MODEL_PIT_MULTI_ACTIVE),
    ):
        validate_root = workspace(scratch / name / "validate", model)
        code, out, err = run(["validate"], validate_root)
        write(f"{prefix}-refusal-{name}.validate.err", err)
        note(f"{prefix}-refusal-{name}.validate", code)
        generate_root = workspace(scratch / name / "generate", model)
        code, out, err_two = run(["generate", "--target", "all"], generate_root)
        write(f"{int(prefix) + 1:02d}-refusal-{name}.generate.err", err_two)
        note(f"{int(prefix) + 1:02d}-refusal-{name}.generate", code)
        parity.append(err == err_two)

    # The precondition refusal: no model in the workspace.
    empty_root = workspace(scratch / "empty")
    code, out, err = run(["generate", "--target", "all"], empty_root)
    write("11-refusal-model-missing.err", err)
    note("11-refusal-model-missing", code)

    # One renderer, four surfaces: the transcript, `--follow`, the external
    # journal and the GUI pane, at one width.
    entries = [{"record": record} for record in RECORDS]
    transcript = transcripts.render(RECORDS, width=TRANSCRIPT_WIDTH)
    follow = transcripts.render_stream(entries, width=TRANSCRIPT_WIDTH)
    journal = external.render_external_text("codex", RECORD_TEXT,
                                            width=TRANSCRIPT_WIDTH)
    pane = transcripts.render(RECORDS, width=TRANSCRIPT_WIDTH)
    write("12-render-transcript.txt", "\n".join(transcript) + "\n")
    write("13-render-follow.txt", "\n".join(follow) + "\n")
    write("14-render-external.txt", "\n".join(journal) + "\n")

    # The two loopback pages, as the routes serve them.
    write("15-gui-root.html", gui.render_root())
    write("16-gui-about.html", gui.render_about())

    write("00-exit-codes.txt", "\n".join(codes) + "\n")

    shutil.rmtree(scratch, ignore_errors=True)

    return all(parity), bool(transcript) and transcript == follow == journal == pane


def differences(actual, expected):
    """Every difference between two trees, as readable lines."""

    actual = Path(actual)
    expected = Path(expected)
    found = []
    expected_names = sorted(path.relative_to(expected).as_posix()
                            for path in expected.rglob("*") if path.is_file())
    actual_names = sorted(path.relative_to(actual).as_posix()
                          for path in actual.rglob("*") if path.is_file())
    for name in expected_names:
        if name not in actual_names:
            found.append(f"missing:    {name}")
            continue
        if (expected / name).read_bytes() != (actual / name).read_bytes():
            found.append(f"differs:    {name}")
    for name in actual_names:
        if name not in expected_names:
            found.append(f"unexpected: {name}")
    return found


def width_report(target, widths=(80, 120, 200)):
    """One line per captured file: the widest line, and the fold at each width."""

    target = Path(target)
    lines = []
    for path in sorted(target.rglob("*")):
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        widest = max((len(line) for line in text.splitlines()), default=0)
        folds = "  ".join(f"fold@{width}={folded_lines(text, width)}"
                          for width in widths)
        lines.append(f"  {path.relative_to(target).as_posix():<46} "
                     f"widest={widest:<4} {folds}")
    return lines


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--keep", metavar="DIR",
                        help="keep the captured tree at DIR and do not remove it")
    parser.add_argument("--tree-only", action="store_true",
                        help="capture the tree and print the width report, no diff")
    options = parser.parse_args(argv)

    target = Path(options.keep) if options.keep else Path(
        tempfile.mkdtemp(prefix="acpgen-demo-out-"))
    code = 0
    try:
        parity, renderer_equal = build(target)
        captured = len([path for path in target.glob("*") if path.is_file()])
        print(f"demo: captured {captured} files in {target}")
        print("demo: validate/generate refusal parity: "
              f"{'identical' if parity else 'DIFFERS'}")
        print(f"demo: four renderer surfaces at width {TRANSCRIPT_WIDTH}: "
              f"{'byte-identical' if renderer_equal else 'DIFFER'}")
        if not parity or not renderer_equal:
            code = 1
        if not options.tree_only:
            found = differences(target, EXPECTED_ROOT)
            if found:
                print("diff against docs/design/demo/expected: NOT EMPTY")
                for line in found:
                    print(f"  {line}")
                code = 1
            else:
                print("diff against docs/design/demo/expected: empty")
        print("widths, as the operator reads them:")
        for line in width_report(target):
            print(line)
    finally:
        if not options.keep:
            shutil.rmtree(target, ignore_errors=True)
    return code


if __name__ == "__main__":
    sys.exit(main())
