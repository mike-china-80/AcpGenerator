# T2b — the free-text redaction detector: two closed sets read from the authority

> Correction notice (v2.3.0 implement pass, review findings `K-1` and `K-2`): the
> blockquote below quotes the item as it stood at `T2b` and is kept as the
> landing's record. The authority's current text closes the key set at **nine**
> names (`cookie` added, cardinality word moved with the list) and states the argv
> positional rule this note recorded as an open key residue:
> `orchestration/transcripts.py::redact_argv` implements it, and the detector's
> tests were extended rather than replaced. Read every quotation here against
> `R-A-03` at the current blob (`8fc1bd41…`, 3079 lines).

Plan: [docs/plans/acpgen-and-monitor-plan.md](../plans/acpgen-and-monitor-plan.md)
revision v7, task `T2b` (plan §3 row `T2b`, acceptance checks §4.8, condition
`C4` in §4.3, residues register §6).

Norm: [spec/acpgen_and_monitor.spec](../../spec/acpgen_and_monitor.spec) —
Part A §16.8 `R-A-03`, quoted here by heading:

> **`R-A-03` (one redaction invariant, one masked form, two closed sets).**
> "Redaction SHALL be one invariant: the reset path and the delta path mask the
> same forms, every surface that renders a transcript (the CLI pretty path, the
> MCP tool, the GUI live tail) masks the same forms, and no surface un-masks. The
> masked form is `key: ***REDACTED***`. The key set is closed, eight names, the
> value of `transcripts.SECRET_KEYS` … The shape set is closed, eight shapes,
> taken from `achat/monitoring/redact.py`."

**Status sheet.** `T2b` is implemented and measured on the acceptance host. The
format table is `T2`'s and is untouched: section 4 of
[docs/tasks/transcript-renderer.md](transcript-renderer.md) stays the frozen
statement of every rendered string.

| Field | Value |
| --- | --- |
| Task | `T2b` — free-text redaction detector |
| Owner | `developer` |
| Signed | `developer`, this landing |
| Review | `itso` **pending** (redaction clauses of `R-A-03`), `tester` **pending**, `product_designer` **pending** (what a user sees masked) |
| Code changed | `orchestration/transcripts.py` — the detector functions only (`SECRET_KEYS`, `redact`, `redact_text` and the patterns they are built from). The renderer, `fit`/`clip` and the frozen table are `T2`'s and are not touched |
| Tests changed | `tests/test_orchestration_redaction.py` is **new**; no existing test module is edited |
| Authority changed | **none** — `T2b` writes no `spec/` text and no `docs/design/` page |
| Read only | `achat/monitoring/redact.py` (the differential), `tests/support/renderer_fixtures.py` |

## 1. Pins and host

| Item | Measured value | Command |
| --- | --- | --- |
| `git rev-parse HEAD` | `0794e929fe391c53577b5df56d1fb17097f61234` | `git rev-parse HEAD` |
| Authority blob at HEAD | sha256 `7176ab295f5ee80e14349ba0385a5b586d7c6da5b5581a4c71590ce7334d8b94`, **2907** lines | `git show HEAD:spec/acpgen_and_monitor.spec \| sha256sum`, `\| wc -l` |
| Authority blob on disk while measured | sha256 `e8068dad09d1312fb50922de23d964c8bf1f22cebd9560b7f806a9d6a8468134`, **2947** lines | `sha256sum spec/acpgen_and_monitor.spec`, `wc -l` |
| Does that disk blob move the item this task reads? | **No**: no added or removed line mentions `R-A-03` | `git diff spec/acpgen_and_monitor.spec \| grep '^[-+].*R-A-03'` → no output |
| Interpreter | `3.14.7 (tags/v3.14.7:823f032, Aug  5 2026, 10:51:32) [MSC v.1944 64 bit (AMD64)]` | `../.venv/Scripts/python.exe -V` from `tests/` |
| Platform | `Windows-11-10.0.26300-SP0`, umask `0022` | `platform.platform()`; `umask` |

`T2b` is a code-only task, so under plan §4.0.3 its result is valid **on this
host only**: win64 CPython 3.14.7. No POSIX measurement is claimed, and nothing
here depends on one.

## 2. What the detector now guarantees

1. **Both closed sets are read from the authority, once, at import.** The key
   names come from the `transcripts.SECRET_KEYS` list inside the `R-A-03` item;
   the eight shape labels are matched one-to-one against the item's eight
   numbered shapes; the patterns and the alternation are built from those names.
   There is no second list to keep in step, and a disagreement raises
   `WorkflowError` at import instead of masking less in silence (§3).
2. **The masked form is `key: ***REDACTED***`.** The separator is kept as it was
   found, so a header masks to `x-api-key: ***REDACTED***` and an assignment
   keeps its `=`. A stored `command` keeps the argv form `***`
   (`agents.mask_command`) — a different field with its own form, never derived
   from the transcript constant.
3. **The pattern stage runs on every string leaf.** `redact()` sends every
   string through `redact_text()`, not only the leaves of a non-secret key: that
   is `R-A-03`'s "a secret carried inside a non-secret key is masked too". So
   `client_secret=…`, `client_secret: …` and `my_client_secret=…` are masked
   wherever they appear, inside a payload or in a free-text field.
4. **The alternation is the closed set, longest name first**, with `[_-]?`
   tolerance inside a name and a word-character prefix, so `api_key`, `api-key`
   and `apikey` are one family and `x-api-key`, `proxy-authorization`,
   `my_client_secret` are one key name with a prefix each.
5. **Header shapes mask to the end of their line.** `Authorization: Bearer …`
   and `Proxy-Authorization: Digest …` lose the whole credential set, not its
   first token: a Digest header is one line of `key=value` pairs and masking only
   the first would leave `response=…`, the actual credential.
6. **The flag shape is preserved.** `--password <value>` masks the value and
   keeps the flag and the separator that introduces the value.
7. **One invariant across capture and every read surface.** The closed key names
   are asserted at capture and on the CLI pretty path, `--follow`, the MCP
   `orchestration_transcript` tool, the GUI live tail's reset path, its delta
   path, and the delta read helper — the same assertions on the same stored
   fixture (§5).
8. **Best-effort, as the norm says.** Two residues are registered with `BLK-`
   codes (§4) rather than papered over.

## 3. How a change in the authority propagates

`orchestration/transcripts.py` resolves the authority as
`Path(__file__).resolve().parents[1] / "spec" / "acpgen_and_monitor.spec"`,
extracts the one `R-A-03` item (from its heading line to the next bullet or
heading, located by **cardinality** rather than by first match), and derives:

| Derived value | Source in the item | What a change does at the next import |
| --- | --- | --- |
| `SECRET_KEYS` | the `transcripts.SECRET_KEYS` list | a **name added** is masked by the key stage and by every pattern built from the alternation; a **name removed** stops being masked. Both are the authority's decision and reach the code with no second literal |
| `SECRET_SHAPES` | the eight numbered shapes | a **ninth shape**, or a shape **reworded past its label**, raises `WorkflowError` at import: the code implements eight, so it refuses to run against a norm it no longer covers |
| `SHAPE_LABELS` | the code's eight labels, one per shape | the one-to-one claim is checked at import in both directions; a label that claims two shapes or none raises |
| the alternation | `SECRET_KEYS`, longest first | the patterns and their tolerance follow the names |
| a duplicated or missing item | the `R-A-03` heading | `WorkflowError` at import; an unreadable authority likewise (fail-closed) |

Two consequences the reviewers should know:

- **A rewrite of `R-A-03` is a code event.** `T1b-2` owns the item's placement
  and wording; if a shape's wording stops containing the phrase its label claims,
  or if a ninth shape is added, `orchestration.transcripts` **fails to import**
  until the detector is aligned. That is deliberate (fail-closed) and it is
  cheap: re-running `tests/test_orchestration_redaction.py` names the label.
- **A key name removed from the list is not caught here by design**, because
  code and test read one source. Closure of the eight names is `T11`'s check
  against the frozen record (plan §4.3 `C4`), and the list this note's §2 quotes
  is the record `T2b` measured: `password`, `passwd`, `secret`, `token`,
  `api_key`, `apikey`, `authorization`, `auth`.
- **`orchestration` is not a distributed package** (`pyproject.toml` sets
  `include = ["acpgen*", "achat*"]`), so the import-time read of `spec/` affects
  this repository's console only, never an installed `acpgen` wheel.

## 4. The eight shapes, and the two residues

| # | Shape (authority label) | Masks | Positive fixture | Prose negative |
| --- | --- | --- | --- | --- |
| 1 | `authorization header` | a closed key name, a separator, a scheme word, **to end of line** | `Proxy-Authorization: Digest …` → `Proxy-Authorization: ***REDACTED***` | `the authorization header is documented` |
| 2 | `credential set` | a Digest credential set with no keyword | `digest username="bob", response=…` → `digest ***REDACTED***` | `a digest of the file is printed` |
| 3 | `bearer token` | a bearer token of 8 characters or more | `results: Bearer abc12345xyz` → `results: Bearer ***REDACTED***` | `a bearer flow needs no credential` |
| 4 | `bare scheme word` | a bare `basic`/`digest` **followed by a credential-shaped value** | `Basic dXNlcjpwYXNzMQ==` → `Basic ***REDACTED***` | `Basic authentication is required` |
| 5 | `assignment on a secret key` | `key=`, `key:`, a prefixed name, and the flag shape | `client_secret=…`, `client_secret: …`, `my_client_secret=…`, `x-api-key: …`, `api-key=…`, `--password …` | `the password field is empty` |
| 6 | `JSON Web Token` | an `eyJ…` token | `eyJhbGciOiJIUzI1NiJ9.…` → `***REDACTED***` | `eyJ is the base64 lead-in of a JWT` |
| 7 | `URL user info` | `scheme://user:password@` | `https://bob:hunter2@example.test/repo.git` → `https://***REDACTED***@example.test/repo.git` | `see https://example.test/info@home for the notes` |
| 8 | `prefixed provider key` | `sk-`, `ghp_`, `github_pat_` | `ghp_16CharsLongToken123` → `***REDACTED***` | `a risk-averse reader keeps the sk- prefix in prose` |

Sixteen positive rows and eight prose negatives, both tables covering all eight
labels; the coverage is asserted against the shape set read from the authority,
not against a second list.

**`BLK-REDACT-PROSE-VALUE` — a letters-only value after a bare scheme word stays
readable.** `Basic dXNlcjpwYXNz` and `Basic authentication is required` are the
same shape to any pattern: letters only, no digit, no padding. The guard that
keeps English prose readable therefore keeps that credential too. Measured:
`Basic dXNlcjpwYXNz` → unchanged; `Basic dXNlcjpwYXNzMQ==` → masked. Reopen when
a shape can tell a base64 credential from a word (a dictionary, an entropy
threshold); nothing in the current norm asks for one.

**`BLK-REDACT-OPEN-KEYS` — a secret under a key outside the closed eight is
masked only when its value carries a shape.** `R-A-03` closes the key set at
eight names, so `{"client_secret": "opaque"}`, `{"private_key": "opaque"}` and
`{"set-cookie": "session=opaque"}` keep their value; the same value under a
closed name is masked, and the same *key* masks as soon as its value carries a
shape (measured: `{"set-cookie": "token=opaque"}` → `token=***REDACTED***`).

**This second residue contains a disagreement with the plan, and it is reported,
not fixed.** Plan §4.8 (`T2b`) names `set-cookie: …` among the forms that
`redact()` must mask. The authority's closed key set does not carry `cookie` or
`set-cookie` — they belong to `achat/monitoring/redact.py`'s **wider nineteen-name
set**, which is not this component's norm — and none of the eight shapes covers a
header with an opaque cookie value. Measured today:
`transcripts.redact_text("set-cookie: session=opaque-value")` → unchanged, and
`achat.monitoring.redact.redact_text` on the same text → unchanged too. Masking
it would need either a ninth key name (which
`tests/test_spec_truthup.py::RedactionInvariantTests.test_the_key_set_is_the_code_constant`
and this task's own equality refuse: the set is the authority's, not the code's)
or a ninth shape (which the closed shape set refuses at import). The measured
propagation is recorded in
`tests/test_orchestration_redaction.py::test_a_name_added_to_the_authority_reaches_the_detector`:
listing `cookie` in the item makes the same detector mask `set-cookie=` at the
next import, with no code change. Closing it is a `spec/` decision (`T1b-2`'s or
a later writer's) and is **reported to the project lead** with this note.

## 5. Evidence — commands and results

All commands run from `/mnt/c/DEV/AcpGenerator/tests` with
`../.venv/Scripts/python.exe` on win64 CPython 3.14.7 (§1).

| Check | Command | Result |
| --- | --- | --- |
| This task's module | `../.venv/Scripts/python.exe -m unittest test_orchestration_redaction` | **28 tests, OK** — 9 authority-read, 3 capture/surfaces, 5 pattern-stage, 4 entry-point forms, 1 discipline, 4 differential (bonus), 2 residues |
| The renderer evidence must not move | `… -m unittest test_orchestration_redaction test_orchestration_transcripts test_achat_redaction` | **103 tests, OK** (28 + 57 + 18) |
| Neighbouring modules that read `orchestration` | `… -m unittest test_orchestration_monitor_follow test_spec_truthup test_spec_authority test_orchestration_delivery test_acpgen_packaging test_static_scans test_suite_size` | **124 tests, OK** |
| The skip set is unchanged by the new module | `test_orchestration_transcripts.SkipSetTest` inside the run above | green: the declared 11-id set is still the measured one; this module skips nothing |
| Red-before-green, measured | scratch copy of `orchestration/ spec/ tests/ achat/`, `git show HEAD:orchestration/transcripts.py` written over the copy, then `… -m unittest test_orchestration_redaction` there | **28 tests, 23 failures + 34 errors over 20 distinct ids**: 8 of 9 authority-read, 5 of 5 pattern-stage, 3 of 4 entry-point forms, 2 of 4 differential, 2 of 2 residues. The 8 that stay green assert properties that already held (`test_the_key_set_is_the_authority_list_in_order`, the capture and every-surface key-stage assertions and their gate-removal control, the CLI literal for a key-stage value, the differential's subset relation and its agreement on the closed names, the discipline scan); every one of them is paired with a control in a class that does redden |

Planted-violation controls in `tests/test_orchestration_redaction.py` (13
comment-marked, plus the contorted copy): a key name removed from the authority,
a name added to it, a reworded shape, a ninth shape, a duplicated `R-A-03` item,
an unreadable authority, a shortest-first alternation, a reworded shape past its
label, every redaction gate patched to identity (capture and all six read
surfaces), the pre-`T2b` detector that touched no string leaf, the credential
guard removed (prose then masks), and a temp copy whose placeholder is `***` with
the separator dropped — which reddens both masked-form assertions.

## 6. Known limitations

1. The two residues of §4, with their `BLK-` codes and reopen conditions.
2. **A secret that carries no shape and no closed key name stays visible**: an
   opaque value under `pwd`, `cookie`, `private_key`, `client_secret` as a *key*,
   in prose under a non-secret word, or after a bare scheme word whose value is
   letters only. The norm states this: "best-effort pattern redaction".
3. **The pattern stage over-masks rather than under-masks on a name inside a
   longer token** (`notoken=1` masks as a closed name with a prefix). That is the
   deliberate direction of the tolerance `[_-]?` plus a word-character prefix,
   and it is the price of `client_secret=` and `x-api-key:` being covered.
4. **A header shape masks to the end of its line**, so a sentence that follows a
   credential on the same physical line is masked with it. Stored records are one
   JSON object per line, so this stays within a record.
5. The `achat` differential is **bonus evidence only**: five recorded divergences
   (the `client_secret` family, the flag shape, and the two header shapes masked
   to end of line) and nine recorded agreements. If `achat`'s patterns change,
   `DifferentialAgainstAchatRedactionTest` reddens with a re-record instruction;
   nothing in this task reads `achat` at run time.

## 7. How to try it

From `/mnt/c/DEV/AcpGenerator/tests`:

```
../.venv/Scripts/python.exe -c "import sys; sys.path.insert(0,'..'); from orchestration import transcripts as t; print(t.SECRET_KEYS); print(t.SECRET_SHAPES[4][1]); print(t.redact_text('Authorization: Bearer eyJhbGciOiJIUzI1NiJ9.x.y'))"
```

Expected: the eight names in the authority's order, the fifth shape's sentence
read out of the norm, and `Authorization: ***REDACTED***`.

```
../.venv/Scripts/python.exe -m unittest test_orchestration_redaction -v
```

Expected: 28 tests, OK. The masked form on a real transcript is visible with
`python -m orchestration transcript <run> <step>` (both are positional): the CLI
pretty path prints `"api_key": "***REDACTED***"` where the stored record carries
a secret, and `--raw` prints the stored (already redacted) JSONL unchanged.

## 8. Signature

`developer`: implemented and measured on the host of §1. The `itso` review of the
security clauses this note states — the two residues, the `set-cookie`
disagreement and the fail-closed import — is **pending**, and no sentence here
claims it. The `tester` review of §5's numbers is **pending** as well: they are
one session's measurement on one interpreter, and they are reproducible with the
commands written beside them.
