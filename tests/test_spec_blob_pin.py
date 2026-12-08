"""The reviewed-blob pin: one blob, one enumerated security heading set (`C12`).

`T11` pins the security clause set of the release authority to a **blob**, not to
a commit, a branch or a worktree (`AGENTS.md`, "Specification custodianship and
the blob pin"; plan `C12`, `C9`, `IT-10`). Three claims are asserted here, and
each of them can redden:

* **the blob** - :data:`AUTHORITY_SHA256` and :data:`AUTHORITY_LINE_COUNT` are
  the measured constants. The on-disk authority must hash and measure to them,
  the component spec must match its own pair, and the pinned commit must carry
  the pinned authority blob, so a declared locator is an anchor rather than a
  decorative string.
* **the heading set** - the nine security sections are declared as
  ``(document, part, section number, stable prefix)`` locators and compared with
  what the two files actually carry by **set equality**. An absent heading
  reddens, a stray heading reddens (a heading carrying a declared prefix at
  another section number is a stray), a heading that moved to another Part
  reddens, and a duplicated heading reddens the occurrence count even though the
  set alone would still agree.
* **the key set** - the closed key set is read out of the authority's `R-A-03`
  item here, with this module's own parser, and compared with the set
  `orchestration.transcripts` actually masks, measured by calling `redact()`.
  A name the detector drops reddens, a name it masks beyond the authority's list
  reddens, and a hard-coded tuple in place of the derivation reddens.

**What a pin is and is not.** A pin detects **movement** of a blob; it does not
judge the text, and it is not a security verdict. A green run here says "the
security clause set is the set that was pinned", never "the set is adequate" -
only the ITSO's review at this blob says that, and it is owed. The re-pin
procedure (the exact commands, and what to change when the blob legitimately
moves) is in `docs/tasks/spec-blob-pin.md` and in `AGENTS.md`, "Specification
custodianship and the blob pin". While a write under `spec/` is in flight this
module is **expected** to be red until the writer re-pins and the commit lands:
that red is the mechanism, not an accident.
"""

import ast
import hashlib
import re
import subprocess
import sys
import unittest
from collections import Counter
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for _entry in (REPO_ROOT, TESTS_DIR):
    if str(_entry) not in sys.path:
        sys.path.insert(0, str(_entry))

from orchestration import delivery, pins, transcripts  # noqa: E402

# The two files the pin covers, derived from the single authority path constant
# `T1a` landed: no third literal names the authority.
AUTHORITY = REPO_ROOT / delivery.AUTHORITY_SPEC_PATH
MONITORING = AUTHORITY.with_name("monitoring.spec")
# The purchase component's one live text (`I1`, plan `D-103`): a component
# spec, so no declared security locator, and pinned as a **verdict anchor**
# rather than as a security clause set. Its pin is here so that the verdict
# issued at its blob names bytes a constant records.
ACHAT_WEB = AUTHORITY.with_name("achat-web.spec")
DOCUMENT_AUTHORITY = AUTHORITY.relative_to(REPO_ROOT).as_posix()
DOCUMENT_MONITORING = MONITORING.relative_to(REPO_ROOT).as_posix()
DOCUMENT_ACHAT_WEB = ACHAT_WEB.relative_to(REPO_ROOT).as_posix()

# --- The pin -----------------------------------------------------------------
#
# Measured at `d876aec`, working tree clean, win64 CPython 3.14.7 (MSC v.1944
# 64-bit, Windows-11-10.0.26300). The commands are in
# `docs/tasks/spec-blob-pin.md` section 1:
#
#   cd /mnt/c/DEV/AcpGenerator
#   git rev-parse HEAD
#   sha256sum spec/acpgen_and_monitor.spec spec/monitoring.spec
#   wc -l spec/acpgen_and_monitor.spec spec/monitoring.spec
#
# `sha256sum` and this module both hash the file's bytes as the working tree
# carries them, and `.gitattributes` fixes `* text=auto eol=lf`, so the bytes are
# not host-dependent.
#
# The previous pin was `24ccdaf` / `59de1d0e…` / 3406 lines, `I2a`'s `C1` of this
# same landing: section 11.5 and its seven clauses. Before it the chain reads
# `a0354c3` / `2df8299c…` / 3304 - the blob the `v2.3.0` release ships, written by
# the `achat` web-purchase CLI's `I0b`; `7ff8e79` / `ce646b64…` / 3298;
# `1aaa4e2` / `5364a72a…` / 3251; and `5ce5d71` / `ef668c20…` / 3237. The move is
# `C1` of increment `I2a` of the
# orchestrator-GUI re-entry plan: a new `### 11.5` carrying seven clauses -
# `R-A-20` (`--no-stdin`), `R-A-21` (the questions register is deleted with its
# run and the audit row outlives it), `R-A-23` (masked at write and at every
# print), `R-A-24` (the questions block at 80 columns), `R-A-25` (no endorsement,
# no marker), `R-A-26` (the writer's identity stamp) and `R-A-27` (the register's
# creation, never `executescript`) - with the `S1-25` item and the two declared
# range moves (`S1` to 25, requirement ids to `R-A-27`, `R-A-22` held for the
# reader's landing). The block adds no declared security heading, so
# `DECLARED_HEADINGS` is unchanged at its eight authority locators. **No verdict
# taken at any previous blob carries over to this one**: the specification gate
# and the ITSO re-review are re-issued at this blob, and nothing may be called
# delivered before both name it.
#
# The move to `5668747` / `c607f6d6…` / 3498 is the landing's **second
# correction write**, made after the independent `itso` review refused the
# previous one: `R-A-21`'s subject was "every table that references `runs(id)`"
# and `sandboxes.run_id` deliberately carries no foreign key, so the clause
# excluded the one table `drop run` also has to clear and its Check - "no row in
# the three tables and an empty `foreign_key_check`" - could not see it. The
# predicate is now conjunctive, clearing is defined as delete-or-null, and the
# Check gains the limb that reads `sandboxes.run_id` back and reddens on a plant
# that removes the statement. Authored by the `spec_specialist`; two commits, the
# text (`5668747`) and this pin, and the spec gate and the verdict are re-issued
# at this blob.
#
# The move past `af15a06` / `cd6c25ba…` / 3486 is the landing's **correction
# write**, made after the independent `itso` review found two defects in the text
# this landing had just pinned: `R-A-30`'s check grepped a phrase whose only
# occurrence in the file was the check line itself, and `R-A-23` asserted an
# answer limb that no code writes. `R-A-30`'s check now names a predicate over the
# section's seven bolded stage markers, and `R-A-23` records the answer and
# `answered_by` limb as unenforced rather than met. Same two-commit shape: `C1`
# the text, `C2` this pin.
#
# The move to `af15a06` / `cd6c25ba…` / 3486 is `C1` of `I7`, the same landing's
# **second** write: Part A section 20 with `R-A-30`..`R-A-33` - the ACP flow, the
# eleven profiles with the dimension each gates, the console cited by identifier
# rather than re-specified, and the monitoring pointer - plus the `S1-26` item and
# the two range moves (`S1` to 26, requirement ids to `R-A-33`, `R-A-22`, `R-A-28`
# and `R-A-29` still held). No declared security heading is added or moved, so
# `DECLARED_HEADINGS` stays at its eight authority locators.
#
# The move to `4465c30` / `facba013…` / 3704 is **act A** of the orchestrator-GUI
# remediation plan (`R-5`, revision v4, recorded as `S1-27`): four amendments -
# `R-A-20`'s refusal limb, `R-A-24`'s fold, ordinal rule, marker immunity and
# two-line closing pair, `R-A-27`'s per-object presence read, and `R-A-32`'s
# token predicate - and eight mints: `R-A-34`..`R-A-38` in the new Part A section
# 21 and `R-A-39`..`R-A-41` in section 11.5. `DECLARED_HEADINGS` gains the section
# 21 locator in the same blob, so the set equality is unmoved because both sides
# move together: eight authority locators become nine. The write also re-issues
# `SE-2` with one field changed, `Expiry (UTC)` to `2027-02-20T00:00:00Z`, in
# the three carriers `AC-27` compares. Two commits, as the earlier writes: `A1`
# carries the text and `A2` this pin, so `PINNED_COMMIT` names `A1` - a commit
# cannot carry its own digest.
#
# The move on to `97a0653` / `17287ba7…` / 3715 is the same act's **correction
# write** (`A3`), and this pin (`A4`) closes it. It answers the two blocking
# findings the spec gate and the ITSO raised independently at `facba013…` -
# `R-A-34` cited a section of `docs/dependency-advisories.md` that enumerates one
# source, and `R-A-36` cited the OSV chapter for a list that document does not
# carry - and four clause defects the design gate and the ITSO measured. No id
# is mined, so the id walk, the `S1` range and the item/keyword parity are
# unmoved. **No verdict taken at any earlier blob carries over to this one**:
# the spec gate, the ITSO and the design gate are re-issued at this blob, and
# nothing may be called delivered before each names it.
#
# The move to `b7f19d8` / `fd7cd8ad…` / 3728 is act A's **second correction
# write** (`A5`), and this pin (`A6`) closes it. It answers the spec gate's one
# remaining blocking finding at `17287ba7…`: `R-A-36` defined an in-range
# component by a table that existed nowhere, so with "and no other" the landed
# predicate would have blocked nothing. `R-A-36` now fails closed - an absent
# table puts every enumerated identifier in range - `R-A-34` orders the table,
# the plan-row citations the mints carry name their document, four mints gain
# the bearers they lacked, and `R-A-24`'s marker limb names its operand. No id
# is minted and no keyword is added.
#
# The move to `18774c6` / `58cd2caf…` / 3733 is act A's **withdrawal write**
# (`B1`), and this pin (`B2`) closes it. The implementation review left one
# blocking finding, `SEC-A-01`: `A1` had written `SE-2`'s expiry as
# `2027-02-20T00:00:00Z`, and the plan reserves that re-issue to the operator,
# prints no instant, and lists, among the acts approving act A does not
# authorise, that the re-issue be made without a new decision of the operator's.
# The console operator, asked to sign it, name another instant, defer it or
# withdraw it, gave none; a delegate signs no formal acceptance, so the re-issue
# is **withdrawn rather than made** and the cell keeps the instant a recorded
# decision set (`a0354c3`). The paragraph under the record states the withdrawal
# and corrects the firing write from `af15a06` to `24ccdaf`, the first authority
# write after the landing that wrote the cell and the one that widens the
# security clause set (`SEC-A-18`); `S1-27` records what the landing did. No id
# is minted, no keyword is added, and the id walk, the `S1` range,
# `DECLARED_HEADINGS` and the per-block keyword counts are unmoved. The write
# also restores the `2027-02-06T00:00:00Z` occurrence `spec/achat-web.spec`'s
# `IS-SEC-11` reads, which had been 0 since `A1` (`SEC-A-07`). **No verdict taken
# at any earlier blob carries over to this one**: the spec gate, the design gate
# and the ITSO re-review are owed at this blob, and nothing may be called
# delivered before each names it.
#
# The move to `7e9d2a2` / `cd3ce4c4…` / 3745 amends `R-A-20` and section 18 and
# records `S1-28`: the console reads no standard input unless `start --stdin` is
# given, and `--max-retries` defaults to 50. No id is minted and no declared
# security heading moves. The spec gate and the ITSO verdict are owed at this
# blob.
# The move to `2621e1b` / `47d2e0b8…` / 3964 is `T2a-1` of the orchestrator GUI's
# component v2.1 landing: Part A section 2 narrows the web-interface bullet to one
# loopback HTTP listener and one declared `AF_UNIX` socket, section 4 names the web
# tier's eight modules and admits its three assets, and the new section 22
# (`R-A-42`…`R-A-53`, `S1-30`) states the surface, the two listeners and their two
# rules, token custody, the delivered CSP literal and the five headers, with the
# container deferred and its reopen condition recorded. One declared heading joins
# the set in the same blob, so both sides of the set equality move together.
# **No verdict taken at any earlier blob carries over to this one**: the spec gate,
# the design gate and the ITSO review are owed here, and `T2a-1`'s own commit is
# red on this pin by construction - a commit cannot carry its own digest.
#
# The three authority constants are **read** from `orchestration.pins`, which holds
# the tree's one authority-path literal and the measured pins (`D-33`, `Part B
# §20.1 V4`). A value typed here would be a second declaration, and the next
# re-pin would have to edit the test that is supposed to catch the move.
PINNED_COMMIT = pins.PINNED_COMMIT
AUTHORITY_SHA256 = pins.AUTHORITY_SHA256
AUTHORITY_LINE_COUNT = pins.AUTHORITY_LINE_COUNT
MONITORING_SHA256 = "8140ed222cdf453e8f0a4f87edac0912b9523e9faec179152a6be444231c18ac"
MONITORING_LINE_COUNT = 127

# --- The third document ------------------------------------------------------
#
# `spec/achat-web.spec` enters the pin at `I1`'s second commit (`D-115`), with
# its **own** constants so that a landing which pins another document never
# re-points `PINNED_COMMIT`. Measured on `git show <R1>:spec/achat-web.spec`
# and on the worktree bytes, which are equal because the file is LF both ways:
#   sha256sum spec/achat-web.spec   → 329f723f…
#   wc -l spec/achat-web.spec       → 1124
# `R1` is the commit that carries the rule set; this commit records it.
ACHAT_WEB_PINNED_COMMIT = "09a9e73f4c33ec659daa39ae57ebc2963c0a3fa1"
ACHAT_WEB_SHA256 = "329f723fe2f548937a1cf11bc7dcb47bb47bba2b4397c9a7a7b01b69c617ea33"
ACHAT_WEB_LINE_COUNT = 1124

# --- The enumerated security clause set --------------------------------------
#
# Each locator is `(document, part, section number, stable prefix)`: the part is
# the `## Part A`/`## Part B` span the heading sits in (`None` for a single-part
# document), the number is the one the heading line carries, and the prefix is
# the stable opening of its title. A heading is matched by the **longest**
# declared prefix of its own document, so `Guardrails` claims `### 19.2
# Guardrails` and never `## 10. Guardrails for control actions`.
DECLARED_HEADINGS = (
    (DOCUMENT_AUTHORITY, "A", "9.4", "Two-phase MCP confirm \u2014 one-time tokens"),
    (DOCUMENT_AUTHORITY, "A", "10", "Guardrails for control actions"),
    (DOCUMENT_AUTHORITY, "A", "16.5", "Guardrails and security"),
    (DOCUMENT_AUTHORITY, "A", "16.8", "Live tail of the selected transcript"),
    (DOCUMENT_AUTHORITY, "A", "19", "Dev sandboxes over ACP"),
    (DOCUMENT_AUTHORITY, "A", "19.2", "Guardrails"),
    # Appended at index 8 by the `v1.17` declaration (`C2c`): the run entry
    # phase carries the rendering, the stored provenance and the token binding.
    (DOCUMENT_AUTHORITY, "A", "11.2", "Run entry phase"),
    (DOCUMENT_AUTHORITY, "B", "13", "Connections and secrets"),
    # Appended by the remediation plan's act A (`S1-27`): Part A section 21, the
    # security review record and the release gate. The set equality moves with
    # the heading in the same blob, so `DECLARED_HEADINGS` goes from eight
    # authority locators to nine and stays the whole security clause set.
    (DOCUMENT_AUTHORITY, "A", "21", "Security review record and the release gate"),
    # Appended by the orchestrator GUI's first authority amendment (`T2a-1` of
    # the v3 reviewed plan, `S1-30`): Part A section 22, the console's web
    # surface and its two declared listeners. The set equality moves with the
    # heading in the same blob, so the authority keeps ten locators and stays
    # the whole security clause set; the title opens with no prefix already
    # declared, so no earlier locator can claim it and no later heading of the
    # document starts with this one.
    (DOCUMENT_AUTHORITY, "A", "22",
     "The console's web surface and its two declared listeners"),
    # Part C's normative home, located by its **translated** title: `T1b-1`
    # replaced the French heading with the English one under AGENTS.md's
    # Language rule, and this module pins the English title and rejects the
    # French words. `docs/tasks/spec-blob-pin.md` section 2 quotes both.
    (DOCUMENT_MONITORING, None, "4", "Two-phase control tokens"),
)

PREFIXES_BY_DOCUMENT = {
    document: tuple(
        sorted(
            {prefix for other, _, _, prefix in DECLARED_HEADINGS if other == document},
            key=len,
            reverse=True,
        )
    )
    for document in (DOCUMENT_AUTHORITY, DOCUMENT_MONITORING, DOCUMENT_ACHAT_WEB)
}

PART_HEADING_RE = re.compile(r"^## Part ([ABC])\b")
HEADING_RE = re.compile(r"^(#{2,4}) +(\S.*)$")
SECTION_NUMBER_RE = re.compile(r"^(\d+(?:\.\d+)*[a-z]?)\.? +(\S.*)$")

# --- The key-set agreement ---------------------------------------------------
#
# `R-A-03` is the one paragraph naming the closed key set; both the item and the
# clause that lists the names are located by their own wording, so a reworded
# item reddens instead of matching nothing in silence.
REDACTION_ITEM_HEADING = "**R-A-03 ("
SECRET_KEYS_CLAUSE = re.compile(r"`transcripts\.SECRET_KEYS`:(.+?)\.", re.S)
CARDINALITY_CLAUSE = re.compile(r"closed, ([a-z]+) names")
CARDINAL_WORDS = {
    "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6,
    "seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12,
}
KEY_NAME_RE = re.compile(r"`([A-Za-z0-9_-]+)`")
NAME_SHAPE_RE = re.compile(r"^[a-z][a-z0-9_]*$")

# A value no shape of the closed shape set masks: the key stage is the only
# stage that can hide it, which is what makes a probe isolate the key set.
PROBE_VALUE = "plain"

# Names outside the closed set's *family*: the key stage masks a name when the
# name, or a prefixed or hyphenated spelling of it, is one of the nine `R-A-03`
# lists, so a decoy has to name no closed name at all. `auth_token` was a decoy
# while the stage was an exact string test; `token` is a closed name, so it now
# masks by design (the closure of `BLK-REDACT-OPEN-KEYS`).
DECOY_NAMES = ("passphrase", "credential", "session")

# Where the detector's closed key set comes from, and what it must not become:
# one module-level assignment, and its value a call to the reader, never a tuple
# of literals beside the authority.
KEY_SET_CONSTANT = "SECRET_KEYS"
KEY_SET_READER = "secret_keys_from"


# --- Reading the two documents ----------------------------------------------


def _read(path):
    return Path(path).read_bytes()


def documents_from_disk():
    """``{document name: text}`` for the two files the pin covers."""

    return {
        DOCUMENT_AUTHORITY: AUTHORITY.read_text(encoding="utf-8"),
        DOCUMENT_MONITORING: MONITORING.read_text(encoding="utf-8"),
        DOCUMENT_ACHAT_WEB: ACHAT_WEB.read_text(encoding="utf-8"),
    }


def part_letters(text):
    """The Roman letters of the ``## Part X`` headings, in order of appearance."""

    letters = []
    for line in text.splitlines():
        match = PART_HEADING_RE.match(line)
        if match is not None:
            letters.append(match.group(1))
    return letters


def numbered_headings(text):
    """``(part, section number, title)`` for every level 2-4 heading.

    The part is the Roman letter of the enclosing ``## Part X`` heading, or
    ``None`` before the first one and for a document that has none. A heading
    with no leading section number yields ``None`` as its number, so an
    unnumbered copy of a declared heading is a stray rather than a duplicate.
    """

    part = None
    found = []
    for line in text.splitlines():
        part_match = PART_HEADING_RE.match(line)
        if part_match:
            part = part_match.group(1)
            continue
        heading = HEADING_RE.match(line)
        if heading is None:
            continue
        numbered = SECTION_NUMBER_RE.match(heading.group(2))
        if numbered is None:
            found.append((part, None, heading.group(2)))
        else:
            found.append((part, numbered.group(1), numbered.group(2)))
    return found


def found_headings(documents):
    """The security headings the given texts actually carry, as locator tuples.

    A heading is claimed by the longest declared prefix of its own document that
    its title starts with. Every heading so claimed is returned, including one
    the declaration does not expect - that is what makes a stray heading visible
    to the set comparison instead of invisible to a lookup.
    """

    found = []
    for document, text in documents.items():
        prefixes = PREFIXES_BY_DOCUMENT[document]
        for part, number, title in numbered_headings(text):
            for prefix in prefixes:
                if title.startswith(prefix):
                    found.append((document, part, number, prefix))
                    break
    return found


def locator_order(locator):
    """A sort key for a locator tuple, so a ``None`` part never breaks sorting."""

    return tuple("" if item is None else str(item) for item in locator)


def heading_set_delta(documents, declared=DECLARED_HEADINGS):
    """``(missing, stray, duplicated)`` between ``declared`` and the texts."""

    found = Counter(found_headings(documents))
    expected = Counter(declared)
    missing = sorted((expected - found).elements(), key=locator_order)
    stray = sorted((found - expected).elements(), key=locator_order)
    duplicated = sorted(
        (key for key, count in found.items() if count > 1), key=locator_order
    )
    return missing, stray, duplicated


# --- Reading the closed key set out of the authority -------------------------


def redaction_item(text):
    """The authority's `R-A-03` item: from its heading to the next bullet.

    Located by cardinality, so a second item reddens instead of the first one
    winning in silence. Written here independently of
    `orchestration.transcripts._redaction_item`, because a comparison of two
    readings of one text is worth nothing if both readings are the same code.
    """

    lines = text.splitlines()
    starts = [index for index, line in enumerate(lines)
              if line.startswith(REDACTION_ITEM_HEADING)]
    if len(starts) != 1:
        raise AssertionError(
            f"the authority must carry exactly one `R-A-03` item; "
            f"it carries {len(starts)}"
        )
    body = []
    for line in lines[starts[0]:]:
        if body and (line.startswith("- ") or line.startswith("#")):
            break
        body.append(line)
    return "\n".join(body)


def authority_key_names(text):
    """The closed key set the authority's `R-A-03` item lists, in its order."""

    item = redaction_item(text)
    match = SECRET_KEYS_CLAUSE.search(item)
    if match is None:
        raise AssertionError(
            "the redaction item no longer names `transcripts.SECRET_KEYS` and "
            "its list"
        )
    names = tuple(KEY_NAME_RE.findall(match.group(1)))
    if not names:
        raise AssertionError("the redaction item lists no key name")
    if len(set(names)) != len(names):
        raise AssertionError(f"the redaction item repeats a name: {names}")
    return names


def stated_cardinality(text):
    """The number of names the item's own sentence claims, as an integer."""

    match = CARDINALITY_CLAUSE.search(redaction_item(text))
    if match is None:
        raise AssertionError(
            "the redaction item no longer states that the key set is closed"
        )
    word = match.group(1)
    if word not in CARDINAL_WORDS:
        raise AssertionError(f"unreadable cardinality word in the item: {word!r}")
    return CARDINAL_WORDS[word]


def masked_by_key_stage(name):
    """Does the detector mask ``name`` as a *key*, with no shape in the value?"""

    record = transcripts.redact({name: PROBE_VALUE})
    return record.get(name) == transcripts.REDACTED


def key_set_is_derived(source_text):
    """The detector's key set is assigned once, from the authority reader.

    ``(ok, reason)``: a tuple of literals beside the authority would mask a set
    the specification no longer lists, and only this assertion notices, because
    a hard-coded tuple that happens to match still masks correctly.
    """

    tree = ast.parse(source_text)
    assignments = []
    for node in ast.walk(tree):
        targets = []
        if isinstance(node, ast.Assign):
            targets = [target for target in node.targets]
            value = node.value
        elif isinstance(node, ast.AnnAssign):
            targets = [node.target]
            value = node.value
        for target in targets:
            if isinstance(target, ast.Name) and target.id == KEY_SET_CONSTANT:
                assignments.append(value)
    if len(assignments) != 1:
        return False, (
            f"{KEY_SET_CONSTANT} must be assigned exactly once in "
            f"orchestration/transcripts.py; it is assigned {len(assignments)} times"
        )
    value = assignments[0]
    if not isinstance(value, ast.Call):
        return False, (
            f"{KEY_SET_CONSTANT} must be read from the authority by "
            f"{KEY_SET_READER}(), not stated as {type(value).__name__} here"
        )
    called = value.func
    name = called.id if isinstance(called, ast.Name) else getattr(called, "attr", "")
    if name != KEY_SET_READER:
        return False, f"{KEY_SET_CONSTANT} is read by {name}(), not {KEY_SET_READER}()"
    return True, "derived once, from the authority"


def pinned_blob(commit, path):
    """``(sha256, line count)`` of ``commit:path``, or ``None`` without git."""

    try:
        completed = subprocess.run(
            ["git", "show", f"{commit}:{path}"],
            cwd=str(REPO_ROOT),
            capture_output=True,
            timeout=60,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if completed.returncode != 0:
        return None
    data = completed.stdout
    return hashlib.sha256(data).hexdigest(), len(data.decode("utf-8").splitlines())


class AuthorityBlobPinTests(unittest.TestCase):
    """The security clause set is pinned to these bytes, and to no other."""

    def test_the_authority_blob_is_the_pinned_blob(self):
        data = _read(AUTHORITY)
        self.assertEqual(
            hashlib.sha256(data).hexdigest(),
            AUTHORITY_SHA256,
            "the authority's blob moved: re-pin it, or restore it. A verdict "
            "taken at the previous blob is void for this one; see AGENTS.md, "
            "the specification-custodianship section, and "
            "docs/tasks/spec-blob-pin.md section 5 for the procedure",
        )
        self.assertEqual(
            len(data.decode("utf-8").splitlines()),
            AUTHORITY_LINE_COUNT,
            "the authority's line count moved with, or instead of, its blob",
        )

    def test_the_component_spec_blob_is_the_pinned_blob(self):
        data = _read(MONITORING)
        self.assertEqual(
            hashlib.sha256(data).hexdigest(),
            MONITORING_SHA256,
            "the component spec's blob moved: its two-phase token section is "
            "part of the pinned security set",
        )
        self.assertEqual(len(data.decode("utf-8").splitlines()), MONITORING_LINE_COUNT)

    def test_the_pinned_commit_carries_the_pinned_authority_blob(self):
        measured = pinned_blob(PINNED_COMMIT, DOCUMENT_AUTHORITY)
        if measured is None:
            self.skipTest(
                f"git cannot read {PINNED_COMMIT}:{DOCUMENT_AUTHORITY} here; the "
                "on-disk assertion above still holds"
            )
        self.assertEqual(
            measured,
            (AUTHORITY_SHA256, AUTHORITY_LINE_COUNT),
            "the pinned commit must carry the pinned blob, or the locator names "
            "a different text than this module asserts",
        )

    def test_the_pinned_commit_carries_the_pinned_component_blob(self):
        measured = pinned_blob(PINNED_COMMIT, DOCUMENT_MONITORING)
        if measured is None:
            self.skipTest(
                f"git cannot read {PINNED_COMMIT}:{DOCUMENT_MONITORING} here; the "
                "on-disk assertion above still holds"
            )
        self.assertEqual(measured, (MONITORING_SHA256, MONITORING_LINE_COUNT))


class ThirdDocumentBlobPinTests(unittest.TestCase):
    """The third document's pin is unconditional: a wrong constant reddens.

    The two authority tests above turn an unreadable object into ``skipTest``,
    and a skip prints ``OK (skipped=1)`` beside a constant that names the wrong
    commit. ``D-115`` closes that hole for the document this landing adds:
    neither assertion below skips, so a git that cannot read the commit reddens
    instead of excusing itself.
    """

    def test_the_third_document_blob_is_the_pinned_blob(self):
        data = _read(ACHAT_WEB)
        self.assertEqual(
            hashlib.sha256(data).hexdigest(),
            ACHAT_WEB_SHA256,
            "the purchase component's spec moved: re-pin it, or restore it. The "
            "verdict issued at the previous blob is void for this one; see "
            "AGENTS.md, the specification-custodianship section",
        )
        self.assertEqual(
            len(data.decode("utf-8").splitlines()),
            ACHAT_WEB_LINE_COUNT,
            "the third document's line count moved with, or instead of, its blob",
        )

    def test_the_third_documents_pinned_commit_carries_its_blob(self):
        measured = pinned_blob(ACHAT_WEB_PINNED_COMMIT, DOCUMENT_ACHAT_WEB)
        self.assertIsNotNone(
            measured,
            f"git cannot read {ACHAT_WEB_PINNED_COMMIT}:{DOCUMENT_ACHAT_WEB} "
            "here. This assertion has no skip path on purpose: the constant "
            "must name the commit that carries the bytes it measures",
        )
        self.assertEqual(
            measured,
            (ACHAT_WEB_SHA256, ACHAT_WEB_LINE_COUNT),
            "the pinned commit must carry the pinned blob, or the locator names "
            "a different text than this module asserts",
        )


class SecurityHeadingSetTests(unittest.TestCase):
    """The security heading set is closed, and the set equality is what closes it."""

    def setUp(self):
        self.documents = documents_from_disk()

    def test_the_security_heading_set_is_exactly_the_enumerated_set(self):
        found = found_headings(self.documents)
        self.assertEqual(
            set(found),
            set(DECLARED_HEADINGS),
            "the security heading set is closed: a missing locator means a "
            "clause the pin no longer covers, an extra one means a security "
            "heading the pin never reviewed",
        )
        self.assertEqual(
            Counter(found),
            Counter(DECLARED_HEADINGS),
            "every declared locator must resolve to exactly one heading",
        )

    def test_every_locator_resolves_by_section_number_and_prefix(self):
        for document, part, number, prefix in DECLARED_HEADINGS:
            with self.subTest(document=document, section=number, prefix=prefix):
                headings = [
                    heading
                    for heading in numbered_headings(self.documents[document])
                    if heading[0] == part
                    and heading[1] == number
                    and heading[2].startswith(prefix)
                ]
                self.assertEqual(len(headings), 1, "one heading per locator")

    def test_the_part_scopes_the_scan_relies_on(self):
        authority_parts = part_letters(self.documents[DOCUMENT_AUTHORITY])
        self.assertEqual(authority_parts, ["A", "B", "C"])
        self.assertEqual(part_letters(self.documents[DOCUMENT_MONITORING]), [])

    def test_the_part_c_locator_is_the_translated_heading(self):
        text = self.documents[DOCUMENT_MONITORING]
        self.assertIn("## 4. Two-phase control tokens", text)
        for original in ("Tokens de controle", "deux phases", "contr\u00f4le"):
            with self.subTest(original=original):
                self.assertNotIn(original, text, "the component spec is English")

    # --- planted violations: the set equality has to be able to redden --------
    #
    # Every plant is applied to an in-memory copy of the two texts, never to the
    # files: this module owns no write under `spec/`.

    def _mutated(self, *edits):
        """The two documents with each ``(anchor, replacement)`` planted in turn."""

        text = self.documents[DOCUMENT_AUTHORITY]
        for anchor, replacement in edits:
            if anchor not in text:
                raise AssertionError(
                    "the anchor this meta test plants against is absent from the "
                    f"authority: {anchor!r}"
                )
            text = text.replace(anchor, replacement, 1)
        mutated = dict(self.documents)
        mutated[DOCUMENT_AUTHORITY] = text
        return mutated

    def test_an_absent_heading_reddens_the_set(self):
        heading = "### 16.5 Guardrails and security\n"
        mutated = self._mutated((heading, ""))
        self.assertNotIn(heading, mutated[DOCUMENT_AUTHORITY])
        missing, stray, duplicated = heading_set_delta(mutated)
        self.assertEqual(
            missing, [(DOCUMENT_AUTHORITY, "A", "16.5", "Guardrails and security")]
        )
        self.assertEqual((stray, duplicated), ([], []))

    def test_a_stray_heading_reddens_the_set(self):
        heading = "### 16.5 Guardrails and security\n"
        mutated = self._mutated(
            (heading, heading + "### 16.6 Guardrails and security annexe\n")
        )
        missing, stray, duplicated = heading_set_delta(mutated)
        self.assertEqual(
            stray, [(DOCUMENT_AUTHORITY, "A", "16.6", "Guardrails and security")]
        )
        self.assertEqual((missing, duplicated), ([], []))

    def test_a_duplicated_heading_reddens_the_occurrence_count(self):
        heading = "## 10. Guardrails for control actions\n"
        mutated = self._mutated((heading, heading + heading))
        self.assertEqual(
            set(found_headings(mutated)),
            set(DECLARED_HEADINGS),
            "a duplicate leaves the set unchanged, so the set alone is not enough",
        )
        self.assertEqual(
            heading_set_delta(mutated)[2],
            [(DOCUMENT_AUTHORITY, "A", "10", "Guardrails for control actions")],
        )

    def test_a_heading_in_the_wrong_part_reddens_the_set(self):
        connection = "## 13. Connections and secrets\n"
        mutated = self._mutated(
            (connection, ""),
            ("## 19. Dev sandboxes over ACP", connection + "\n## 19. Dev sandboxes over ACP"),
        )
        missing, stray, _ = heading_set_delta(mutated)
        self.assertEqual(
            set(missing) | set(stray),
            {
                (DOCUMENT_AUTHORITY, "A", "13", "Connections and secrets"),
                (DOCUMENT_AUTHORITY, "B", "13", "Connections and secrets"),
            },
            "the same clause in another Part is not the pinned clause",
        )
        self.assertEqual(
            (missing, stray),
            ([(DOCUMENT_AUTHORITY, "B", "13", "Connections and secrets")],
             [(DOCUMENT_AUTHORITY, "A", "13", "Connections and secrets")]),
        )

    def test_an_unnumbered_heading_reddens_the_set(self):
        heading = "### 19.2 Guardrails\n"
        mutated = self._mutated((heading, heading + "## Guardrails\n"))
        missing, stray, _ = heading_set_delta(mutated)
        self.assertEqual(stray, [(DOCUMENT_AUTHORITY, "A", None, "Guardrails")])
        self.assertEqual(missing, [])

    def test_a_reworded_heading_reddens_the_set(self):
        heading = "### 16.5 Guardrails and security\n"
        mutated = self._mutated((heading, "### 16.5 Security guardrails\n"))
        missing, stray, _ = heading_set_delta(mutated)
        self.assertEqual(
            missing, [(DOCUMENT_AUTHORITY, "A", "16.5", "Guardrails and security")]
        )
        self.assertEqual(stray, [])


class KeySetAgreementTests(unittest.TestCase):
    """The closed key set of `R-A-03` and the set the detector masks are one set,
    and the detector masks that set's name family - a prefixed or hyphenated
    spelling of a closed name is the same secret under another spelling."""

    def setUp(self):
        self.text = AUTHORITY.read_text(encoding="utf-8")
        self.names = authority_key_names(self.text)

    def test_the_authority_carries_one_redaction_item(self):
        starts = [
            line for line in self.text.splitlines()
            if line.startswith(REDACTION_ITEM_HEADING)
        ]
        self.assertEqual(len(starts), 1, "`R-A-03` is stated exactly once")

    def test_the_stated_cardinality_matches_the_listed_names(self):
        self.assertEqual(stated_cardinality(self.text), len(self.names))

    def test_every_listed_name_is_a_plain_key_name(self):
        for name in self.names:
            with self.subTest(name=name):
                self.assertRegex(name, NAME_SHAPE_RE)

    def test_the_authority_set_equals_the_detectors_derived_set(self):
        self.assertEqual(tuple(self.names), tuple(transcripts.SECRET_KEYS))

    def test_the_detector_masks_every_authority_name_and_no_decoy(self):
        names = set(self.names)
        masked = {
            name
            for name in sorted(names | set(DECOY_NAMES))
            if masked_by_key_stage(name)
        }
        self.assertEqual(
            masked,
            names,
            "the key stage must mask every name `R-A-03` closes and no name "
            "outside its family: a name it drops leaves a secret in the clear",
        )

    def test_a_name_outside_the_name_family_is_not_masked_by_the_key_stage(self):
        for name in DECOY_NAMES:
            with self.subTest(name=name):
                self.assertFalse(masked_by_key_stage(name))

    def test_each_authority_name_masks_in_its_hyphenated_and_prefixed_spellings(self):
        # One name, three spellings: the closed name itself, its hyphenated form
        # and a prefixed form. Shape 5 of `R-A-03` masks those same names with a
        # prefix and either separator in free text, so a dict key is the same
        # secret under another spelling - `set-cookie` must not stay in the clear
        # while `set-cookie: ...` in a line is masked (`BLK-REDACT-OPEN-KEYS`).
        for name in self.names:
            for spelling in (name.replace("_", "-"), f"x-{name.replace('_', '-')}",
                             f"my_{name}"):
                with self.subTest(name=name, spelling=spelling):
                    self.assertTrue(masked_by_key_stage(spelling))

    def test_the_withdrawn_exact_membership_stage_reddens_the_spellings(self):
        # The control, so the assertion above can fail: the stage as it stood
        # before the closure was `str(key).lower() in SECRET_KEYS`, an exact
        # membership test under which every spelling below is in the clear.
        for spelling in ("set-cookie", "x-api-key", "my_client_secret"):
            with self.subTest(spelling=spelling):
                self.assertNotIn(spelling.lower(), transcripts.SECRET_KEYS)

    def test_the_detected_key_set_is_derived_and_never_a_second_literal(self):
        source = (REPO_ROOT / "orchestration" / "transcripts.py").read_text(
            encoding="utf-8"
        )
        derived, reason = key_set_is_derived(source)
        self.assertTrue(derived, reason)

    # --- planted violations: both directions have to be able to redden --------

    def test_a_planted_ninth_name_changes_the_derived_set(self):
        clause = SECRET_KEYS_CLAUSE.search(self.text)
        self.assertIsNotNone(clause, "the invariant names its list")
        mutated_text = (
            self.text[: clause.end(1)] + ", `passphrase`" + self.text[clause.end(1):]
        )
        planted = authority_key_names(mutated_text)
        self.assertIn("passphrase", planted)
        self.assertEqual(len(planted), len(self.names) + 1)
        self.assertNotEqual(
            tuple(planted),
            tuple(self.names),
            "a ninth name is a different set, so the equality above reddens",
        )
        self.assertEqual(
            tuple(transcripts.secret_keys_from(mutated_text)),
            tuple(planted),
            "the detector follows the text it is given: the derivation, not a "
            "second list, is what makes the agreement hold",
        )
        self.assertNotEqual(
            tuple(transcripts.secret_keys_from(mutated_text)),
            tuple(transcripts.SECRET_KEYS),
            "a live module that had stopped following the text would agree with "
            "neither side",
        )

    def test_a_planted_literal_key_set_reddens_the_derivation_control(self):
        planted = (
            "SECRET_KEYS = ('password', 'passwd', 'secret', 'token',\n"
            "               'api_key', 'apikey', 'authorization', 'auth')\n"
        )
        derived, reason = key_set_is_derived(planted)
        self.assertFalse(derived, "a tuple of literals must redden the control")
        self.assertIn("not stated as Tuple", reason)

    def test_a_planted_second_assignment_reddens_the_derivation_control(self):
        planted = (
            "SECRET_KEYS = secret_keys_from(_authority_text())\n"
            "SECRET_KEYS = ('password', 'secret')\n"
        )
        derived, reason = key_set_is_derived(planted)
        self.assertFalse(derived)
        self.assertIn("exactly once", reason)


if __name__ == "__main__":
    unittest.main()
