# Spec truth-up — code-dependent text and the component value (T1b-2)

Plan: [docs/plans/acpgen-and-monitor-plan.md](../plans/acpgen-and-monitor-plan.md)
revision v7, task `T1b-2` (plan §3 row `T1b-2`, acceptance checks §4.6, conditions
`C4`, `C5` and `C11` in §4.3, host scope §4.0, decision `Q3 = A` in §5.1, blocked
items §6, identifier table §1.4). Authority after this task:
[spec/acpgen_and_monitor.spec](../../old_spec/acpgen_and_monitor.spec).

**Role note.** This note is written by the `documentalist` under the norm text of
`agents/spec_specialist.md`, applied by the same session: **no separate
`spec_specialist` session exists for `T1b-2`**, so the rules of that profile
(standard structure, one live statement per rule, numbered traceable
requirements, testable checks, explicit scope, consistency before delivery) were
applied here directly. The consequence is stated in §8: **this landing issues no
gate verdict**, and the gate is re-run by the Lead at the blob this note pins.

**Hosts.** Python rows: win64 CPython 3.14.7 (`../.venv/Scripts/python.exe`,
MSC v.1944 64-bit), run from `/mnt/c/DEV/AcpGenerator/tests` for `unittest` and
from the repository root for the preview script. `git`, `sha256sum`, `wc -l` and
`grep` rows: WSL2 on the same worktree, `git` 2.53.0. Every numeral below carries
the command that produced it; nothing is typed from memory, and a figure I did
not measure says who reported it.

## 1. The blob pin, before and after this write

| Point | `git rev-parse HEAD` | Authority lines | Authority sha256 |
| --- | --- | --- | --- |
| before this write (working tree clean) | `64effed` | 2948 | `bf7711f9a09c1b26826433e98831f69fe068b006a200d108a40ba1d548fe588d` |
| after this write (Lead's commit pending) | `64effed` (unchanged; no commit run) | 3074 | `39d7620b898ef21b7f7e5111bc7675f626f868263777e60999205806e1a29376` |

Commands: `git rev-parse HEAD`; `sha256sum spec/acpgen_and_monitor.spec`;
`wc -l spec/acpgen_and_monitor.spec`; `git diff --numstat spec/` →
`175 49 spec/acpgen_and_monitor.spec`. The **before** sha256 is the pin the
brief hands this task (`bf7711f9`, 2948 lines), so the landing starts from the
blob the previous task left.

**This write voids the ITSO verdict at the new blob.** The security clause set is
not textually rewritten here - `R-A-03`'s key set and shape set are untouched,
which `tests/test_orchestration_redaction.py` proves by reading them back out of
the authority and comparing them with `transcripts.SECRET_KEYS` at import - but a
verdict binds to a **blob**, and the blob moved (`bf7711f9` → `39d7620b`). Under
the standing blob-pin rule every review result that named the old blob is void
for the new one, `IT-10` included, and the re-review is the Lead's at the new
pin.

Other files I changed carry their own sha256, measured with `sha256sum`:

| File | Lines | sha256 |
| --- | --- | --- |
| `orchestration/__init__.py` (one literal) | 3 | `514325a273eae013350d9456318fc7c4b5219352256a524fab1572031f7238fe` |
| `docs/tasks/hub-key-uniqueness.md` (the re-anchor of §4 only) | 472 | `e52ca5b0cc383755db7ab8a35b11466b71b85574b959a971365cf66fe4825163` |
| `build/previews/T1b-2/check_truthup_format.py` (git-ignored preview) | 278 | `a3945391ce1f087ef3a67826ff5ec58f1d3aa9864ce3c032f98ca2662172b3f0` |

`git show HEAD:docs/tasks/hub-key-uniqueness.md | sha256sum` →
`3ca8309f16629f96c1f7627a884e88c84245086fd963ea6453847e260e457706`, so the
note's diff is the re-anchor and nothing else (`git diff --numstat
docs/tasks/hub-key-uniqueness.md` → `7 0`).

## 2. The component value, and the coupling rule written once

**The rule, as it now stands once, in the Part A version-history note:**

> the component is the **highest delivered capability amendment id** of §13,
> id-ordered and not delivery-ordered, and it excludes the governance amendment
> `v1.14` and the structural extraction `v1.16`/`S1-21`, because neither adds a
> component capability.

`grep -c 'highest delivered capability amendment id' spec/acpgen_and_monitor.spec`
→ **1**: the rule is stated once and §13 is the register it reads.

**The derivation, measured rather than asserted.** The preview
`build/previews/T1b-2/check_truthup_format.py` reads §13's table, takes every
`v1.x` row whose status begins `implemented`, and returns the highest `1.<n>.0`:

```text
.venv/Scripts/python.exe build/previews/T1b-2/check_truthup_format.py
  component derivation       green  plant reddened  derived 1.15.0, Part B 2.3.0
```

The delivered set it reads is `v1.6` … `v1.13` and `v1.15`; `v1.14` is governance
(`R-A-06`: "no component capability") and `v1.16`/`S1-21` are structural, which is
why the highest *capability* id is `v1.15` and the value is `1.15.0`. The plant -
a `v1.17 | … | implemented` row - makes the same predicate demand `1.17.0` and
redden against the cell, so the derivation is a check and not a sentence.

**The occurrence set of each value.** `1.11.0` had **8** carriers before this
write; each has a declared disposition and the set is asserted, not counted to
zero:

| # | Carrier before (`grep -n '1\.11\.0'`) | Anchor | Disposition |
| --- | --- | --- | --- |
| 1 | line 58 | Part A header row `Component version` | **moved** to `1.15.0` |
| 2 | line 63 | `Note - Part A version history.` | **moved** to `1.15.0`, and the coupling rule is written beside it |
| 3 | line 945 | Part A §12, the `--version` claim | **moved** to `1.15.0` |
| 4 | line 1615 | §16.12 `Embedded version` | **moved** to `1.15.0` |
| 5 | line 2650 | §20.1 V2 | **moved** to `1.15.0` |
| 6 | line 2683 | §20.1 V5 | **moved** to `1.15.0` |
| 7 | line 2685 | §20.1 V6 | **moved** to `1.15.0` |
| 8 | line 2778 | `S1-02` record | **kept** as the historical quotation, with a supersession sentence |

After the write: `grep -c '1\.11\.0' spec/acpgen_and_monitor.spec` → **1**,
carrier 8, and `grep -c '1\.15\.0'` → **10** on 10 lines (the seven moved values,
the `S1-02` supersession sentence, the coupling-rule sentence, and `S1-22`). A
second carrier of the withdrawn value reddens the preview's first row:

```text
1.11.0 occurrence set      green  plant reddened  carrier at line 2874 … | the withdrawn value has 2 carriers
```

**Why the quotation stays.** `R-A-10` requires a withdrawn token to be quoted
once, in the clause that withdraws it, with its replacement named beside it. So
the check for this landing is the occurrence **set** above - one declared
historical carrier - and never `grep -c '1\.11\.0'` → 0.

**The Part B cell is untouched and still differs.** `grep -c '| Component
version' spec/acpgen_and_monitor.spec` → **2** (unchanged), the Part B cell still
reads `2.3.0 (Part B; derived from the release version, §20 V1)`, and the
preview's derivation row fails if the two cells are equal or if the Part B cell
moves. `tests/test_acpgen_packaging.py` keeps its own cardinality assertion at
exactly 2 rows and its `SPEC_VERSION_RE` non-match for both.

**The console literal.** `orchestration/__init__.py`'s one statement is now
`__version__ = "1.15.0"`; `git diff --numstat orchestration/__init__.py` → `1 1`,
one literal, one file, in the same commit as the spec cell.

## 3. What changed, by condition

| Condition | Change in the authority | Where |
| --- | --- | --- |
| **C5** console width norm | One clause: a **soft budget of 80 display columns** on `transcript`, `--follow` and the MCP `orchestration_transcript` tool, **citing Part B §5.2 item 8** and not restating it; the GUI live tail is not clipped to 80 and keeps `wrap="word"` at its own pane width; the budget is soft because a line is built in three steps - (1) `clip()` per field, (2) the shape of `R-A-01` from its preserved tokens and its free text, (3) `fit(line, width)` on the detail only; a preserved token is never dropped or cut, so a line over 80 exists **only** when the preserved head alone fills the budget, and that line is emitted whole | Part A §5.2 |
| **four transcript states** | One clause: absent (stderr `Error: … nothing was captured.`, exit `1`), present-and-empty (the header and `No transcript for RUN_ID STEP attempt N.`, exit `0`), present-but-unparsable (one `RAW` line per foreign line plus the single `Warning: …` stderr line, exit `0`), and the non-JSON stored line as the per-line case of the third (exit `—`); a torn trailing line is not a fifth state; **no sentence carries a filesystem path**. The old `Empty state:` fragment is replaced, because keeping it would state the second state twice | Part A §5.2 |
| **`DB-20` / `DB-23`** | Two rule sentences under the load-pattern table: the attribute-less standard satellite (constant `HASHDIFF`) and the PIT over a multi-active satellite (an unaddressable `(HK_<sat>, LOAD_DTS_<sat>)` pair), both refused by `validate` and `generate` before anything is written, with their codes and their templates quoted **verbatim** from `acpgen/sqlgen.py`; the `Error: ` prefix is cited to §5.2 item 2 rather than duplicated | Part B §10.3 |
| **§15 item 6** | The offline substitute stops offering `(HK, LOAD_DTS)` uniqueness as key-integrity evidence: it keeps "parse", the NLS-pinned `TO_CHAR` and "no `SYSDATE`", then states that the pair key is the **re-run**'s, that hash-key uniqueness is a loader invariant held by the `first_seen` grouping and the hash-key-only anti-join, and that the DDL does not enforce it (`DB-16`, open as a named debt) - Option A of `T8`'s ruling, no DDL change, both block codes unchanged | Part B §15 item 6 |
| **§12** | "This suite does not exist" now carries its other half ("and Part A is not untested"), the tree sentence names what the tree carries and adds the current count with its own command and commit, and the release claim is split into **delivered and asserted by a committed module** (§16.8, §16.10, §16.9.1, `R-A-03`, the state, delivery and sandbox layers) versus **still unmet** (the §12 case list, §16.6's interrupt/refusal, purity, contention and Tk rows, §16.11's sorting and backend scope) | Part A §12 |
| **§13** | The `Status` column states delivery per identifier: `v1.9` … `v1.13` and `v1.15` are `implemented` **with the code artifact that carries each**, `v1.14` stays `normative (governance amendment; no component capability)`. Rows are untouched otherwise - same 10 `v1.x` rows, keyed by the identifier, as `R-A-05` requires | Part A §13 |
| **V5** | Keeps "**No test equates `orchestration.__version__` with the release version**" and adds "**A test does assert that it equals the Part A cell and the embedded literal of §16.12**", naming `T1b-3` as the landing that writes it and stating what that test does not do (no release reader, no version literal of its own) | §20.1 V5 |
| **status wording** | Ten `next version` parentheticals became `implemented` (or `in force` for `v1.14`): the Status row, three amendment-trail entries, the §5.2 `v1.15` bullet, three §13 rows before the sweep, §16.8's opening and §16.9.1's `v1.13` bullet. `grep -c 'next version'` → **10** before, **0** after; leaving any one of them would have left two live statuses for one identifier, which the `S1` preamble forbids | header, trail, §5.2, §13, §16.8, §16.9.1 |
| **`S1-02` and `S1-22`** | `S1-02` gains one italic supersession sentence ("Superseded by `S1-22`") naming its own quotation historical; a new **`S1-22`** records this landing, its six changes, its answers (`Q3 = A`, `OD-16 A`), the pin it was measured at and its expiry, as `R-A-10` requires. `R-A-10`'s own check numeral moved from `S1-20` to `S1-22` | `S1` record |
| **§16.12 `R-A-04`** | Its check no longer says the docstring grep is 0 "once `T2` has moved" them: `T2` has landed, so it states `grep -c 'v1\.12' orchestration/*.py` → 0 as measured. The embedded literal moved to `1.15.0` and now says which cell it restates | §16.12 |

`tests/test_spec_truthup.py`'s own cardinalities constrain this landing, and the
landing respects them rather than working around them: the requirement set stays
`R-A-01` … `R-A-11` with **one** uppercase RFC 2119 keyword each and **one**
`*Check:*` each (counted with the module's own `KEYWORD_RE` and
`REQUIREMENT_RE`: 11 and 11), the `v1.12` carrier set stays at three declared
lines, `TOOL <` stays at one quotation, and the §5.2 label table keeps its
eleven rows. Every new sentence in this landing is therefore a declarative norm
sentence under an existing requirement, and the document-wide keyword-retrofit
stays out of scope where Part A §2 records it.

## 4. The measured occurrence sets

Every row is one command at this landing; "before" is
`git show 64effed:spec/acpgen_and_monitor.spec` piped to the same command.

| Set | Command | Before | After |
| --- | --- | --- | --- |
| the withdrawn component value | `grep -c '1\.11\.0'` | **8** on 8 lines | **1**, the `S1-02` quotation |
| the component value | `grep -c '1\.15\.0'` | 0 | **10** on 10 lines |
| delivered-status wording | `grep -c 'next version'` | **10** | **0** |
| the coupling rule | `grep -c 'highest delivered capability amendment id'` | 0 | **1** |
| `Component version` rows | `grep -cF '\| Component version'` | 2 | **2** |
| `v1.x` register rows | `grep -c '^\| v1\.'` | 10 | **10** |
| the withdrawn tool shape | `grep -c 'TOOL <'` | 1 | **1** |
| the `v1.12` carrier set | `grep -c 'v1\.12'` | 3 | **3** |
| the retired spec path | `grep -c 'spec/acpgen\.spec'` | 1 | **1** |

**Deviations from the plan's numerals, recorded rather than smoothed.**

1. Plan §4.6 says the `S1-02` record "keeps its historical quote and gains a
   supersession sentence, so the check is an occurrence **set**". The set is
   **one** carrier after the write, which is what the plan asks for; the *count
   of `1.15.0` lines* (10) is not in the plan and is declared here because a
   later task that adds a site would otherwise look like a regression.
2. Plan §4.3 C5 asks for "a line over 80 **only** when it carries a declared
   preserved token". The clause states exactly that, and the measured example
   set behind it is `T2`'s frozen table (§5 below), which reports three such
   lines in its own fixture set (`108`, `81`, `117` columns), each with a
   preserved head that already fills the budget. I did not re-render that
   fixture; the citation is `T2`'s measurement at `b2bfd7f`.
3. The ten `next version` parentheticals are not in the plan's row. They are in
   it by consequence: §13 cannot say `implemented` while five other places say
   "next version", and one of the six sites is in §16.9.1, which the plan's block
   list does not assign to `T1b-2`. I made that one-line change anyway - no other
   writer owns the block, and the alternative was a self-contradicting
   authority - and it is called out here so the Lead can review exactly one line
   if the ownership rule is read strictly.

## 5. The width clause's source, and the four states' source

The figure is **not** written from the plan's prose; it is read from the frozen
format table of the landed renderer task:

| What | Measured | Where |
| --- | --- | --- |
| the budget | `TRANSCRIPT_WIDTH = 80`, `orchestration/transcripts.py:37` | `grep -n 'TRANSCRIPT_WIDTH' orchestration/transcripts.py` |
| the surfaces that pass it | CLI pretty mode, `--follow`, the MCP tool: `orchestration/__main__.py` (three call sites), `orchestration/views.py` (three signature defaults, `transcript_text` / `follow_transcript` / `external_text`), `orchestration/mcp.py` (two call sites) | `grep -rn 'TRANSCRIPT_WIDTH' orchestration/` |
| the renderer's own default | `width=None` | `def render(records, last=None, width=None)` |
| the clip order | `clip()` → shape → `fit()` | `transcripts.render` calls `fit(_render_record(record), width)` |
| the pane | the pane's column count, `PANE_MIN_COLUMNS = 20`, `wrap="word"` | [transcript-renderer.md](transcript-renderer.md) §5 |
| the Part B rule the clause cites | `8. **Line length.** No console line exceeds 80 display columns, including every `--help` page and every table.` | `### 5.2 CLI presentation contract`, Part B |

The frozen table in [transcript-renderer.md](transcript-renderer.md) §4-§6 is
`T2`'s, and I quote it rather than restate its strings: the four state sentences
are the table's §6 rows, the three-step order is its §2 items 2 and 4 plus §5,
and the preserved-token floor is its §5 closing paragraph. The three sentences
the clause quotes from the reader are present in `orchestration/views.py`
verbatim, which the preview asserts and plants against.

**§9.7 needed no edit.** Its "no line over 80 display columns" is the Part B
instance of item 8; the Part A clause cites item 8 itself, so the rule is not
stated twice.

## 6. Test evidence

Run from `/mnt/c/DEV/AcpGenerator/tests` on win64 CPython 3.14.7 with
`../.venv/Scripts/python.exe -B -m unittest <module>`.

| Module | Tests | Result | Why it is in the set |
| --- | --- | --- | --- |
| `test_spec_truthup` | 42 | `OK` | the module that owns the authority's cardinalities; it reddens on a stray token, a second quotation, an extra requirement or a reworded keyword |
| `test_orchestration_redaction` | 28 | `OK` | proves the two closed sets I was told not to reword are intact, because it reads them out of the authority at import |
| `test_spec_authority` | 6 | `OK` | the seam control: one `Version` row under `spec/`, still `v2.3.0` |
| `test_acpgen_packaging` | 39 | `OK` | the two component rows, the `SPEC_VERSION_RE` non-match, and the AST scan that forbids a test comparing the release reader with `__version__` |
| `test_orchestration_transcripts` + `test_orchestration_monitor_follow` | 65 | `OK` | the renderer and the follow model the state sentences describe |
| `test_static_scans` + `test_design_checklist` | 43 | `OK` | the layering scan and the design artifacts' `Derived from:` locators, which resolve to headings I did not remove |
| `test_orchestration_sandbox` + `test_orchestration_state` | 47 | `OK` | the layers §12 now names as asserted |
| `test_acpgen_hub_uniqueness` + `test_acpgen_sql_validity` | 45 | `OK` | `T8`'s ruling and the goldens the §15 item 6 sentence talks about |
| `test_suite_size` | 6 | `OK` | collection integrity: the disk module set equals the collected set |

The two modules the check list names together:
`../.venv/Scripts/python.exe -B -m unittest test_spec_truthup
test_orchestration_redaction` → `Ran 70 tests`, `OK`.

**The preview, nine checks and eight plants.**
`.venv/Scripts/python.exe build/previews/T1b-2/check_truthup_format.py` →
`checks: 9, failures: 0`, exit 0. Each row is a predicate over the authority plus
a mutation the same predicate must reject; the console-version row is a command
whose control is the pre-landing output (`python.exe -m orchestration 1.11.0`,
which fails the predicate `1.15.0 in stdout`).

| Check | Green at the write | Plant that reddens it |
| --- | --- | --- |
| `1.11.0` occurrence set | one carrier, inside `S1-02` | a second `1.11.0` line appended |
| component derivation | derived `1.15.0`, Part B `2.3.0`, module literal agrees | a `v1.17` row whose status is `implemented` |
| four state sentences | three reader sentences quoted, four states named | `(1) **missing**` |
| width clause | 80, item 8 cited, three steps in order | `soft budget of 79` |
| `DB-20`/`DB-23` templates | both templates byte-identical to `sqlgen`'s constants | a rewrapped `DB-23` template |
| V5 sentences | both present, `T1b-3` named | `No test compares` |
| coupling rule once | 1 statement | a second statement appended |
| `S1` record | `S1-02` superseded, `S1-22` present | the supersession sentence removed |

`.venv/Scripts/python.exe -m orchestration --version` →
`python.exe -m orchestration 1.15.0`, exit `0`; `.venv/Scripts/python.exe -c
"import orchestration; print(orchestration.__version__)"` → `1.15.0`.

**One check of the plan, honoured by construction.** Plan §4.6 requires this note
to carry **0** occurrences of the release reader's module-qualified identifier -
the one the seam's own function carries. It does: measured 0, because this note
spells it "the release reader" throughout and never quotes the function. The
`spec_` substrings it does carry are `spec/` paths, `spec_specialist`, and the
test module names `test_spec_truthup.py`, `test_spec_authority.py` and
`test_spec_blob_pin.py`.

**The full-suite total is not measured by this task.** The brief reports
`Ran 1271 tests`, `OK (skipped=11)` on this host for the current tree, and the
count is reproducible as a **collection** figure without running the suite:
`../.venv/Scripts/python.exe -c "import sys; sys.path.insert(0,'.'); import
support.collection as c; print(c.item_count(), len(c.expected_modules()))"` →
`1271 46`. The `OK (skipped=11)` line is the brief's and `T3`'s
([transcript-evidence.md](transcript-evidence.md) §9-§10); I ran only the
modules above, as the assignment requires.

**The `tests/` numeral, re-measured.** `git ls-tree -r --name-only fed055d --
tests | wc -l` → **101** (the pin §12 cites, unchanged); `git ls-tree -r
--name-only 64effed -- tests | wc -l` → **112** (the commit this revision was
written against, now stated in §12 with its own command).

## 7. What `T1b-3` and `T11` will pin

**`T1b-3`, the agreement test** (`tests/test_orchestration_component_version.py`,
new). It must compare **three** derived strings and nothing else: the Part A
cell's first token (the row annotating `(Part A`, so the count of 2 stays
asserted), the §16.12 literal located **by heading**, and
`orchestration/__init__.py` through `ast.parse`. It must not call the release
reader, must import no release constant, and must contain no `1.15.0` literal of
its own - a self-scan with a positive control (a temp copy carrying the numeral,
and one carrying it split across two strings, must both redden). V5's new
sentence is the norm it implements; the preview in §6 is **my** check and its
ownership does not transfer, so `T1b-3` should plant its own four violations.

**`T11`, the reviewed-blob pin** (`tests/test_spec_blob_pin.py`, new). It pins the
**final** blob, not this one: sha256 `39d7620b…` and 3074 lines are only the
value at this landing, and any later spec write - `T9`'s prose touches none, but a
late correction would - moves them. It must also assert the enumerated security
clause headings, among them `R-A-03`'s item heading `**R-A-03 (`, which is the
line `transcripts._redaction_item` locates by cardinality: a duplicated item
fails closed at import, which is the property `T2b` built and this landing
deliberately did not disturb.

## 8. What is not claimed

- **No gate verdict.** The `spec_specialist` norm is applied by this session, and
  a gate cannot approve its own write; the blob moved, so any earlier verdict is
  void for it and the re-run is the Lead's.
- **No re-run of the full suite**, and no claim about the `skipped=11`
  composition beyond citing `T3`'s enumeration. The figure the brief reports
  (`1271`) is consistent with the collection count I measured, and that is all I
  can say about it.
- **No claim that the agreement test exists.** V5 states that a test does assert
  the component against the Part A cell and §16.12, and names `T1b-3` as the
  landing that writes it; at this pin the module is not in the tree. The sentence
  is a requirement with a named owner, in the same shape §15 item 2 uses for `T6`
  and `R-A-03`'s check uses for `T2b`.
- **No claim that the About dialog is asserted.** §12 says so explicitly: the
  dialog has no in-process assertion, `grep -rn 'about_text' tests/*.py` → 0.
- **No claim that §16.11's GUI sorting is tested.** It is implemented
  (`monitoring_gui.make_sorter` on every Runs and Threads heading) and unasserted
  (`git ls-files tests | grep -c 'test_agent_control_plane_'` → 0); §12 now says
  both.
- **No POSIX measurement**, no real TTY, no browser. Every row above is win64.
- **`docs/monitoring.md` is now stale and is `T9`'s.** Its table row still reads
  "`__version__` (currently `1.11.0`)"
  (`grep -n 'currently' docs/monitoring.md`), which the bump made false. The plan
  §4.6 assigns that literal to `T9`, so I left it, and this note is the record
  that the file is stale until `T9` lands.
- **The two redaction residues are not in the norm, on purpose.**
  `BLK-REDACT-OPEN-KEYS` and `BLK-REDACT-PROSE-VALUE`
  ([transcript-reader-redaction.md](transcript-reader-redaction.md) §7) and the
  sandbox `cwd` residue ([sandbox-env.md](sandbox-env.md) §7) belong to the
  register `T9` writes; the authority has no Part A block-code table, and adding
  one here would be a new register, not a truth-up. **`T9` owns them**, and this
  landing states no claim about them either way.
- **One observation I did not fix, with its owner named.** §16.10's "Display
  format (v1.11)" says the pane applies the same cap and "ASCII `... truncated
  ...` marker as the transcript tail", while the renderer's marker is `...`
  (`transcripts.ELLIPSIS`). §16.10 is not in this task's block list, so I left
  the sentence and record it here: it needs a one-line correction by whoever
  takes §16.10 next, and it is the kind of thing `T11`'s heading set will not
  catch.
- **One pre-existing test defect, reported and not fixed.**
  `test_orchestration_delivery.py` has no `sys.path` bootstrap of its own
  (`sed -n '1,26p' tests/test_orchestration_delivery.py` shows none), so run
  **alone** from `tests/` it fails at import with
  `ModuleNotFoundError: No module named 'orchestration'`; in the discovered suite
  another module has already put the repository root on the path, so the defect is
  masked. Measured both ways: with `__version__` at `1.15.0` and with it reverted
  to `1.11.0`, the single-module run reports `Ran 1 test … FAILED (errors=1)`, so
  the defect is not this landing's. The module is not mine and I left it; the
  owner of `tests/test_orchestration_delivery.py` should add the two-line
  bootstrap every sibling module already has.
- **No claim that the worktree is reproducible while a writer is live.**

## 9. Deferred, with the owner

| Item | Owner | Why it is not here |
| --- | --- | --- |
| the agreement test, and its four planted violations | `T1b-3` | needs the value this landing sets |
| the reviewed-blob pin, and the enumerated security headings | `T11` | it must pin the final blob, after `T9` |
| `docs/monitoring.md`'s `1.11.0`, `docs/orchestration.md`, `README.md`, `CHANGELOG.md`, the two published notes | `T9` | prose surfaces, written once after every code landing |
| `BLK-REDACT-OPEN-KEYS`, `BLK-REDACT-PROSE-VALUE`, the sandbox `cwd` residue | `T9`'s register | the two redaction residues were registered as blocked items of the release rather than clauses of Part A, and **both are now closed by code** in the implement pass ([acpgen-v2.3.0.md](acpgen-v2.3.0.md) §4.7 and §5), so the register keeps them and Part A still carries none of them; the sandbox `cwd` residue stays the register's |
| the §16.10 `... truncated ...` marker sentence | named in §8 | not in this task's block list |
| the gate re-run at `39d7620b` | the Lead | a verdict binds to a blob, and this write moved it |

## 10. Signature

Signed by the **documentalist** for `T1b-2`, on the host and pins of §1, under
the norm text of `agents/spec_specialist.md` applied by the same session. The
authority, the console literal and the re-anchored `T8` note are one landing and
belong in one commit, because a spec cell of `1.15.0` beside a module literal of
`1.11.0` is a disagreement `T1b-3` would report as a defect of this task.
