# The reviewed-blob pin — one blob, one enumerated security clause set (T11)

Plan: [docs/plans/acpgen-and-monitor-plan.md](../plans/acpgen-and-monitor-plan.md)
revision v7, task `T11` (plan §3), gate condition **`C12`** (plan §4.3), the
re-pin rule of plan §4.0, the accepted risk of plan §4.14, and `IT-10` of
[docs/tasks/plan-hygiene.md](plan-hygiene.md) section 7. Standing rule and
procedure: [AGENTS.md](../../AGENTS.md), "Specification custodianship and the
blob pin" (landed by `T0`).

Test module: [tests/test_spec_blob_pin.py](../../tests/test_spec_blob_pin.py).
Authority: [spec/acpgen_and_monitor.spec](../../old_spec/acpgen_and_monitor.spec).
Component spec: [spec/monitoring.spec](../../old_spec/monitoring.spec).

Host for every measurement in this note: **win64, CPython 3.14.7**
(`3.14.7 (tags/v3.14.7:823f032, Aug 5 2026, 10:51:32) [MSC v.1944 64 bit
(AMD64)]`, `Windows-11-10.0.26300-SP0`), default umask, working tree clean
except the two new files this task adds. `git` plumbing measurements are
host-independent; the byte measurements are too, and section 1 says why.

**No security verdict is issued here, and none can be.** This task takes
evidence. The ITSO review of the security clause set is **owed**, and no ITSO
session exists for this commit, so this note records a pin and the checks that
enforce it — never an approval, never "the set is adequate", never "the clauses
are correct". `IT-10` names the owner of that verdict; the owner is not the
tester and the verdict is not in this file.

## 1. The pin

**Re-pinned at the `v2.3.0` implement pass.** The pin below was taken at
`fc5fc24` for the reviewed blob; the one spec write of the implement pass moved
it, and the constants now name `d876aec`. Both states are recorded, because the
re-pin is the record (§5) and a note that only carried the new numbers would not
show what moved.

| File | sha256 at `fc5fc24` (reviewed blob) | at `d876aec` (current pin) | Lines | Declared as |
| --- | --- | --- | --- | --- |
| `spec/acpgen_and_monitor.spec` | `39d7620b898ef21b7f7e5111bc7675f626f868263777e60999205806e1a29376` | `8fc1bd4165e91c002b7472a2e46f6a907dd2479e4f1160438661b3de6bb0e8d5` | 3074 → **3079** | `AUTHORITY_SHA256`, `AUTHORITY_LINE_COUNT` |
| `spec/monitoring.spec` | `8140ed222cdf453e8f0a4f87edac0912b9523e9faec179152a6be444231c18ac` | `8140ed222cdf453e8f0a4f87edac0912b9523e9faec179152a6be444231c18ac` (unchanged) | 127 → 127 | `MONITORING_SHA256`, `MONITORING_LINE_COUNT` |
| the commit the pin names | `fc5fc24…` | `d876aec…` | — | `PINNED_COMMIT` (full 40-hex in the module) |

Measured at `git rev-parse HEAD` → `d876aec4d3c3dc0a8d202b2501b9fff2568f97a9`:

```
cd /mnt/c/DEV/AcpGenerator
sha256sum spec/acpgen_and_monitor.spec spec/monitoring.spec
wc -l spec/acpgen_and_monitor.spec spec/monitoring.spec
git show d876aec:spec/acpgen_and_monitor.spec | sha256sum    # the committed text
git show d876aec:spec/acpgen_and_monitor.spec | wc -l
```

The committed text and the working tree agree on both measures, which is the
claim `PINNED_COMMIT` makes: the constant names a commit that carries the blob
the constants describe.

The component spec carries a pin of its own because Part C's two-phase token
clause is part of the same security set and its normative home is that file
(`AGENTS.md`, "Part C ownership"). The authority's pair is the pair `C12`
requires; the component's pair is the same rule applied to the second file the
set lives in, and it is declared here rather than left to a heading match.

**`sha256sum` and the module hash the same bytes.** The module hashes
`Path.read_bytes()` of the working-tree file; `sha256sum` hashes the same. The
repository fixes `* text=auto eol=lf` in `.gitattributes`, so a normal checkout
carries LF on every host and the constant is not host-dependent. A checkout that ignored
`.gitattributes` — a clone with `core.autocrlf=true` and the attribute file
removed, say — would carry a different byte stream, and that is a re-pin event
with a stated reason (section 5), not a silent pass.

`PINNED_COMMIT` is an anchor, not decoration: two tests read
`git show d876aec…:<path>` and require its sha256 and line count to equal the
declared pair, so a constant re-pinned to text the named commit does not carry
reddens.

`T2c`'s note expected this module to pin `bf7711f9…` / 2948 lines "or whatever
blob survives the landing order" ([docs/tasks/sandbox-env.md](sandbox-env.md)
section 9, "Pinners, and what this write voids"). `T1b-2` landed after it, so
the surviving blob is `39d7620b…` / 3074, and the sandbox-over-ACP headings that
note asked about still resolve:

```
grep -n '^### 19\.\|^## 19\.' spec/acpgen_and_monitor.spec
→ 1743 `## 19.`, 1751 `### 19.1`, 1840 `### 19.2`, 1857 `### 19.3`, 1866 `### 19.4`
```

## 2. The enumerated security heading set

Eight headings, each matched by **document + Part + section number + stable
prefix** (`DECLARED_HEADINGS` in the module). The comparison is a **set
equality** against every heading the two texts actually carry, and a second
equality over occurrence counts.

Locator 4 was added at the `v2.3.0` implement pass and is the review's `S-4`
finding: `### 16.5 Guardrails and security` was enumerated while `### 16.8 Live
tail of the selected transcript`, which carries `R-A-03`, was not — so the only
gate on the write that voids the security verdict would have been the sha256.

| # | Document | Part | Number | Stable prefix | The heading line as carried |
| --- | --- | --- | --- | --- | --- |
| 1 | `spec/acpgen_and_monitor.spec` | A | `9.4` | `Two-phase MCP confirm — one-time tokens` | `### 9.4 Two-phase MCP confirm — one-time tokens (L4d)` |
| 2 | `spec/acpgen_and_monitor.spec` | A | `10` | `Guardrails for control actions` | `## 10. Guardrails for control actions` |
| 3 | `spec/acpgen_and_monitor.spec` | A | `16.5` | `Guardrails and security` | `### 16.5 Guardrails and security` |
| 4 | `spec/acpgen_and_monitor.spec` | A | `16.8` | `Live tail of the selected transcript` | `### 16.8 Live tail of the selected transcript (v1.5 — normative)` |
| 5 | `spec/acpgen_and_monitor.spec` | A | `19` | `Dev sandboxes over ACP` | `## 19. Dev sandboxes over ACP (v1.7 — normative, implemented in v1.7.0)` |
| 6 | `spec/acpgen_and_monitor.spec` | A | `19.2` | `Guardrails` | `### 19.2 Guardrails` |
| 7 | `spec/acpgen_and_monitor.spec` | B | `13` | `Connections and secrets` | `## 13. Connections and secrets` |
| 8 | `spec/acpgen_and_monitor.spec` | A | `11.2` | `Run entry phase` | `### 11.2 Run entry phase (v1.17 — normative)` |
| 9 | `spec/monitoring.spec` | — | `4` | `Two-phase control tokens` | `## 4. Two-phase control tokens` |

The `v1.17` declaration added locator 8: the run entry phase, its provenance
column and the token-bound operand. It sits before the component-spec locator
in the tuple, so the Part C clause is locator 9 here; the module compares the
set and its counts, never a position, so the ordering is documentation and
the plan's "appended at index 8" describes the same nine-element set.

Locator 9 is the Part C two-phase token clause and it is located by its
**translated** heading. Before `T1b-1` the heading was French; `git show
a7f3f5c:spec/monitoring.spec` prints `## 4. Tokens de contrôle à deux phases`,
and the English title is what the pin names now. A test asserts the English
heading is present and the French words absent, so a translation that silently
reverts reddens.

The locator is `document + Part + number + prefix`, never a line number, and
never a bare title: `Guardrails` alone would also claim `## 10. Guardrails for
control actions` and `### 16.5 Guardrails and security`, so a heading is claimed
by the **longest** declared prefix of its own document, and the Part and the
number have to agree with the declaration. Section 3 below shows what each
plausible drift does.

## 3. What the checks are, and what makes each of them red

Commands, from `/mnt/c/DEV/AcpGenerator/tests`:

```
../.venv/Scripts/python.exe -B -m unittest test_spec_blob_pin            # 26 tests, OK
../.venv/Scripts/python.exe -B -m unittest test_spec_blob_pin -v         # the same, named
```

| Class | Claim | What reddens it |
| --- | --- | --- |
| `AuthorityBlobPinTests` | the two files are the pinned blobs; the pinned commit carries them | any write under `spec/` that changes a byte or a line of either file; a constant re-pinned to text the named commit does not carry |
| `SecurityHeadingSetTests` | the eight security headings, and only those, are present, once each, in the Part they belong to | an absent heading; a stray heading carrying a declared prefix at another number; a heading moved to another Part; an unnumbered copy; a duplicated heading; a reworded heading |
| `KeySetAgreementTests` | the closed key set `R-A-03` lists is the set `orchestration.transcripts` masks | a name the detector drops; a name it masks beyond the list; a hard-coded tuple in place of the derivation; a list whose stated cardinality disagrees with it |

Every check is a predicate over text, and each planted-violation test applies the
same predicate to an in-memory copy of the authority — the module writes no file
under `spec/` and owns no byte of it.

### The key-set agreement

`R-A-03` (Part A §16.8) closes the key set at nine names — `password`,
`passwd`, `secret`, `token`, `api_key`, `apikey`, `authorization`, `auth`, `cookie` — and
`orchestration/transcripts.py` derives its own set from that item at import
(`SECRET_KEYS = secret_keys_from(_authority_text())`). The module reads the list
with **its own** parser, never with `transcripts`'s, because comparing two
readings that share one implementation proves nothing. Five assertions then hold
the agreement:

1. the item is stated exactly once, and its own sentence ("closed, nine names")
   agrees with the number of names it lists;
2. the tuple read out of the authority equals `transcripts.SECRET_KEYS`,
   in the authority's order;
3. the detector **masks every name the authority lists**, and it masks **no name
   outside the closed set's family**: for every listed name,
   `transcripts.redact({name: "plain"})` returns `***REDACTED***`, and for the
   three probe names that name no closed name at all (`passphrase`,
   `credential`, `session`) it does not;
4. a closed name masks in its **hyphenated and prefixed spellings** too
   (`set-cookie`, `x-api-key`, `my_client_secret`, and the same for each of the
   nine), because `R-A-03`'s shape 5 masks those names with a prefix and either
   separator in free text — a dict key is the same secret under another spelling;
5. the derivation is mechanical: `orchestration.transcripts` assigns
   `SECRET_KEYS` exactly once, to a call of `secret_keys_from`, never to a tuple
   of literals — the one way the two sides could drift while both still "pass".

**This is a deliberate re-scope, not a weakening** (the `v2.3.0` closure pass,
review finding `B-1`'s sibling work; the file is `T11`'s). The exactness test
became `test_the_detector_masks_every_authority_name_and_no_decoy`, `DECOY_NAMES`
lost `auth_token` — a closed name with a prefix, which now masks **by design**
once the key stage matches the name family — and gained `session`, and a control
asserts that the **withdrawn** exact-membership stage (`str(key).lower() in
SECRET_KEYS`) reddens on those spellings (`assertNotIn`). The three properties the
agreement exists for are untouched: every closed name still masks, a decoy outside
the name family still does not, and the set is still derived once from the
authority. The change follows from the operator's decision to close
`BLK-REDACT-OPEN-KEYS` by code; the residue's closure is recorded in
[acpgen-v2.3.0.md](acpgen-v2.3.0.md) §5 and §4.7.

A change in either direction reddens: a name the authority lists and the
detector does not mask reddens item 3; a spelling of a closed name the detector
lets through reddens item 4; a set narrowed to a
literal reddens item 5 even when the literal is currently right.

### The planted-violation evidence

Two exports of the pinned commit under `build/previews/T11/` (git-ignored), each
with this module copied in and one plant applied to its **own** copy of the
authority — nothing under `spec/` in the worktree is touched:

```
cd /mnt/c/DEV/AcpGenerator
mkdir -p build/previews/T11/absent build/previews/T11/stray
git archive fc5fc24 | tar -x -C build/previews/T11/absent
git archive fc5fc24 | tar -x -C build/previews/T11/stray
cp tests/test_spec_blob_pin.py build/previews/T11/{absent,stray}/tests/
# absent: delete the line `### 16.5 Guardrails and security`
# stray : insert `### 16.6 Guardrails and security annexe` after it
```

| Run | Result |
| --- | --- |
| unplanted export, same module | `Ran 24 tests` — **OK** |
| planted absent heading | `Ran 24 tests` — **FAILED (failures=9)** |
| planted stray heading | `Ran 24 tests` — **FAILED (failures=8)** |

The unplanted export is the control: the red is caused by the plant, not by the
export.

The absent-heading failure names the missing locator:

```
AssertionError: Items in the second set but not the first:
('spec/acpgen_and_monitor.spec', 'A', '16.5', 'Guardrails and security') : the
security heading set is closed: a missing locator means a clause the pin no
longer covers, an extra one means a security heading the pin never reviewed
```

The stray-heading failure names the intruder:

```
AssertionError: Items in the first set but not the second:
('spec/acpgen_and_monitor.spec', 'A', '16.6', 'Guardrails and security')
```

The rest of each run is the pin and the meta tests, and none of it is an
accident of the harness:

- in **both** runs `test_the_authority_blob_is_the_pinned_blob` reddens, because
  the planted file hashes differently (`af158b0a…` for the absent export against
  the declared `39d7620b…`). That is the pin working;
- in the **absent** run the three meta tests that plant against the removed
  `### 16.5 Guardrails and security` line raise `the anchor this meta test
  plants against is absent from the authority: '### 16.5 Guardrails and
  security\n'`, and the five others report a delta against a baseline that no
  longer matches the declaration;
- in the **stray** run the seven failing meta tests each report a delta that
  contains the planted intruder, one of them as a list rather than a set.

Neither run errors: 9 failures absent, 8 failures stray, and the unplanted
export is the control that ties the difference to the plant.

## 4. The neighbour check

`tests/test_suite_size.py` imports and runs every module on disk, so a new module
is visible to it. The neighbour set below is that module plus the four that read
the same two files; this landing adds a file and edits none of them.

```
cd /mnt/c/DEV/AcpGenerator/tests
../.venv/Scripts/python.exe -B -m unittest test_suite_size test_static_scans \
    test_spec_authority test_spec_truthup test_orchestration_redaction
→ Ran 109 tests in 38.911 s — OK       [win64, CPython 3.14.7, 2026-12-06]
```

`109` is `94` plus the fifteen tests `tests/test_orchestration_redaction.py` has
gained since that measurement: five `ArgvArrayTest` fixtures from the earlier
implement pass, then ten from the closure pass (`DictKeyFamilyTest` 4,
`BareSchemeLettersOnlyTest` 4, `RawSurfaceRedactsTest` 2). The row is a
derivation from the module counts, not a typed total, so it is re-derived
whenever either module moves.

No other module imports `test_spec_blob_pin`, so the module's blast radius is
`tests/test_suite_size.py`'s collected set, which is derived from disk. `T1b-3`'s
`tests/test_orchestration_component_version.py` is a second live writer's file
and is not measured here.

## 5. The re-pin procedure

A pin is a **blob**, not a commit, a branch or a worktree. When the blob
legitimately moves, the sha256, the line count and the pinned commit move with
it, and the reason is written down. Five steps, in this order.

**Measure, before and after the write** (from `/mnt/c/DEV/AcpGenerator`):

```
git rev-parse HEAD
sha256sum spec/acpgen_and_monitor.spec spec/monitoring.spec
wc -l spec/acpgen_and_monitor.spec spec/monitoring.spec
git show <rev>:spec/acpgen_and_monitor.spec | sha256sum    # the committed text
git show <rev>:spec/acpgen_and_monitor.spec | wc -l
```

**Then, in `tests/test_spec_blob_pin.py`:**

1. replace `AUTHORITY_SHA256` and `AUTHORITY_LINE_COUNT` (and
   `MONITORING_SHA256` / `MONITORING_LINE_COUNT`) with the values just measured;
2. set `PINNED_COMMIT` to the commit that carries the new blob — the two
   `git show` tests red until the commit exists, which is the intended ordering:
   re-pin and commit in one landing, and do not re-pin to text no commit
   carries;
3. if the move touched a heading the set names — a renumber, a reword, a move to
   another Part — update that row of `DECLARED_HEADINGS` **and** table 2 of this
   note, in the same landing, with the reason;
4. if the move touched the closed key set, the detector follows at import; the
   key-set agreement then re-derives, and this note's section 3 quotes the new
   list;
5. record in the task note, for the write: `git rev-parse HEAD`, both sha256
   values and both line counts, and whether each blob differs from the previous
   pin. That record is the re-pin; a note without it is not one.

**What must not happen:** a constant edited to make a red run go green without
the write that caused it, or a heading added to `DECLARED_HEADINGS` to quiet a
stray one. Both are the same failure — the pin would then agree with whatever
landed, and the next reader would have no way to tell a reviewed blob from an
unreviewed one.

**After a re-pin the specification gate and the ITSO review are re-run at the new
blob**, and no earlier verdict, review result or acceptance check carries over
(plan §4.0 item 2; `AGENTS.md`, "Standing blob-pin rule"). `T11` did not re-pin:
it pinned `39d7620b…` / 3074 lines, the blob it was assigned.

### The re-pin the `v2.3.0` implement pass took

The implement pass's one spec write (review finding `K-2`: `R-A-03`'s key set
widened to nine names, its cardinality word moved with the list, and the argv
positional rule `K-1` implements stated beside it) moved the authority, so the
procedure above ran:

| Step | Measurement |
| --- | --- |
| before the write | `git rev-parse HEAD` → `b593ac1…`; `39d7620b898ef21b7f7e5111bc7675f626f868263777e60999205806e1a29376`, 3074 lines |
| after the write | `git rev-parse HEAD` → `d876aec4d3c3dc0a8d202b2501b9fff2568f97a9`; `8fc1bd4165e91c002b7472a2e46f6a907dd2479e4f1160438661b3de6bb0e8d5`, 3079 lines |
| the committed text | `git show d876aec:spec/acpgen_and_monitor.spec \| sha256sum` → `8fc1bd41…`; `\| wc -l` → 3079 |
| component spec | unchanged: `8140ed22…`, 127 lines |
| heading set | locator 4 (`### 16.8`) added; the other seven rows unchanged |
| ordering | the blob landed at `d876aec`; the constants moved in the landing after it, because `PINNED_COMMIT` must name a commit that already carries the blob |

**What the move voids, stated rather than implied:** every verdict taken at
`39d7620b` — including the withheld security set the review recorded — is void
for `8fc1bd41`, the specification gate is re-run at the new blob, and `C12` and
`IT-10` are **owed**, not closed, until that review is issued. A green pin says
only that the set is the set that was pinned.


### The re-pin the `v1.17` closure pass takes

The closure pass moves the authority once (`C2a`): §11.2 declares the run entry
phase (`R-A-12`, `R-A-13`, `R-A-14`), §13 gains the `v1.17` row, §9.4 and the CLI
synopses carry `--phase`, the component value moves from `1.15.0` to `1.17.0` on
nine lines, and `S1-23` records the edit. The procedure above ran; the "after"
row is the committed text at `C2a`'s commit, read back with `git show` rather
than measured on a working tree:

| Step | Measurement |
| --- | --- |
| before the write | `git rev-parse HEAD` → `dd6ee4f` (`C1`; `git rev-parse 5ce5d71^` → `dd6ee4f`), and `3fcf7ef` was the head before `C1` landed, carrying the same blob); `git show HEAD:spec/acpgen_and_monitor.spec \| sha256sum` → `8fc1bd4165e91c002b7472a2e46f6a907dd2479e4f1160438661b3de6bb0e8d5`, `\| wc -l` → 3079; `spec/monitoring.spec` `8140ed22…`, 127 lines; differs from the previous pin: **no** |
| after the write | the commit is `5ce5d719807aa8fb9cb6a2a145de10dd456c1135`; `git show 5ce5d71:spec/acpgen_and_monitor.spec \| sha256sum` → `ef668c201d7caa1a4cb7a7c82d45c5f064166816d8eb7e85e81327004e4bc78f`, `\| wc -l` → 3237; `git show 5ce5d71:spec/monitoring.spec` unchanged (`8140ed22…`, 127); differs: **yes** |
| the commit | `C2d` records it as `git rev-parse HEAD` at its own landing, because a commit cannot state its own SHA; the constants move in `C2c`, the landing after it |
| heading set | locator 9 (`### 11.2 Run entry phase`) is appended by `C2c`; the other eight rows are unchanged, and the security set itself does not move |
| what the move voids | every verdict taken at `8fc1bd41` is void for the new blob; the specification gate re-runs at it (`C2d`) and the ITSO verdict is re-issued there (`C5`) |

**The numerals above carry their command.** `sha256sum` and `wc -l` are read on
the working tree, win64 CPython 3.14.7, `.gitattributes` fixing `* text=auto
eol=lf`; the file has no byte-order mark and its line endings are LF, so the
digest is not host-dependent.

### The `v1.17` declaration gate verdict (`C2d`)

Issued by the `spec_specialist` at the commit that carries the write, on the
shipped text and not on a working copy. Every value below carries its command.

| Measurement | Command | Value |
| --- | --- | --- |
| commit | `git rev-parse HEAD` | `5ce5d719807aa8fb9cb6a2a145de10dd456c1135` |
| authority digest | `git show 5ce5d71:spec/acpgen_and_monitor.spec \| sha256sum` | `ef668c201d7caa1a4cb7a7c82d45c5f064166816d8eb7e85e81327004e4bc78f` |
| authority lines | `… \| wc -l` | 3237 |
| component digest | `git show 5ce5d71:spec/monitoring.spec \| sha256sum` | `8140ed222cdf453e8f0a4f87edac0912b9523e9faec179152a6be444231c18ac` |
| component lines | `… \| wc -l` | 127 |
| differs from the previous pin | comparison with `8fc1bd41…` / 3079 | **yes** |
| one `spec/` path since the base | `git diff --name-only f15564a..5ce5d71 -- spec/` | `spec/acpgen_and_monitor.spec` |

**The verdict: complete, unambiguous and consistent.** Each row below is a check
the plan's `AC-10` also runs, measured at the same commit:

- `grep -c '^| v1\.'` → **11** register rows, and `grep -c '^| v1\.16'` → **0**:
  the structural extraction keeps no row.
- `grep -cE '^\*\*R-A-[0-9][0-9] \('` → **14**; `MUST|SHALL|SHOULD|MAY` → **14**;
  `grep -o '\*Check:\*'` → **14**. One keyword and one check per requirement.
- `grep -c '1\.15\.0'` → **2** (the withdrawal clause of `S1-23` and `S1-22`'s
  dated record); `grep -c '1\.17\.0'` → **11** (nine rewritten sites plus the two
  that name the replacement in `S1-23`).
- `grep -c 'reader in orchestration/views.py'` → **1**: the register row's status
  text names a reader, never a landing id.
- the Part A cell, §16.12's literal and `orchestration/__init__.py` all read
  `1.17.0`, and `tests/test_orchestration_component_version.py` (`T1b-3`) is
  green on the three declarations.
- `SE-2` and `SE-1` are each present with six fields, and `SE-1` carries the
  separately labelled registration row its verbatim quote needs.
- `delivery.spec_release('.')` still reads `v2.3.0`, so the release authority is
  untouched by the component bump.

**What this verdict is not.** It judges the text's completeness and consistency,
not its security adequacy: the ITSO verdict is re-issued at this blob in `C5`,
and no earlier verdict carries over. The pin itself moves in `C2c`.

### The C5a gate node at the shipped blob

The rule-11 gate node after the pin movement, issued by the `spec_specialist`.
Every value below carries its command, and every measurement was taken at
`git rev-parse HEAD` on a clean working tree (`git status --short` printed
nothing at the measurement), on win64 `CPython 3.14.7`
(`3.14.7 (tags/v3.14.7:823f032, Aug 5 2026, 10:51:32) [MSC v.1944 64 bit
(AMD64)]`, `Windows-11-10.0.26300-SP0`), at the commit that carries the ITSO
verdict (`C5`).

| Measurement | Command | Value |
| --- | --- | --- |
| commit | `git rev-parse HEAD` | `4196d376e942b15dd11249639af241c1979ff27d` |
| authority digest | `git show 4196d37:spec/acpgen_and_monitor.spec \| sha256sum` | `ef668c201d7caa1a4cb7a7c82d45c5f064166816d8eb7e85e81327004e4bc78f` |
| authority lines | `git show 4196d37:spec/acpgen_and_monitor.spec \| wc -l` | 3237 |
| component digest | `git show 4196d37:spec/monitoring.spec \| sha256sum` | `8140ed222cdf453e8f0a4f87edac0912b9523e9faec179152a6be444231c18ac` |
| component lines | `git show 4196d37:spec/monitoring.spec \| wc -l` | 127 |
| shipped vs pinned blob objects | `git rev-parse 5ce5d71:spec/acpgen_and_monitor.spec HEAD:spec/acpgen_and_monitor.spec 5ce5d71:spec/monitoring.spec HEAD:spec/monitoring.spec` | `ecc3a62664e4fea43d5059bc4d9ea5e8e9e1df7b` twice, `42bac35dd513618745d88a401e6cf4d6e5e37536` twice |
| `spec/` paths since the declaration | `git diff --name-only 5ce5d71..HEAD -- spec/` | **empty** (no output, exit 0) |
| commits touching `spec/` since the declaration | `git log --oneline 5ce5d71..HEAD -- spec/` | **empty** (no output); `git log -1 --format='%h %s' -- spec/` still names `5ce5d71 docs(spec): declare the run entry phase as v1.17 (C2a)` |

**The six constants and the locator count, against those measurements**
(read at HEAD from [tests/test_spec_blob_pin.py](../../tests/test_spec_blob_pin.py)):

| Constant | Declared | Measured | Agrees |
| --- | --- | --- | --- |
| `PINNED_COMMIT` | `5ce5d719807aa8fb9cb6a2a145de10dd456c1135` | the commit that carries the shipped blob; `git merge-base --is-ancestor 5ce5d71 HEAD` exits 0 | yes |
| `AUTHORITY_SHA256` | `ef668c201d7caa1a4cb7a7c82d45c5f064166816d8eb7e85e81327004e4bc78f` | `ef668c20...` at HEAD and at the worktree (`sha256sum spec/acpgen_and_monitor.spec`) | yes |
| `AUTHORITY_LINE_COUNT` | `3237` | `3237` at HEAD and at the worktree (`wc -l`) | yes |
| `MONITORING_SHA256` | `8140ed222cdf453e8f0a4f87edac0912b9523e9faec179152a6be444231c18ac` | `8140ed22...` at HEAD and at the worktree | yes |
| `MONITORING_LINE_COUNT` | `127` | `127` at HEAD and at the worktree | yes |
| `DECLARED_HEADINGS` | 9 locators | 9 `(DOCUMENT_..., ...)` rows (`grep -n 'DOCUMENT_.*, "' tests/test_spec_blob_pin.py`) | yes |

**The confirmation: the shipped blob is the pinned blob.** The two files at HEAD
hash to the declared digests, carry the declared line counts, and their blob
objects are *the same objects* the pinned commit carries (`ecc3a626...` and
`42bac35...`, each appearing twice above). This is stronger than an equal digest
pair: no checkout, no line-ending normalisation and no rewritable copy stands
between the pinned commit's text and the shipped text. The ninth locator
(`spec/acpgen_and_monitor.spec`, Part A, `11.2`, `Run entry phase`) is present at
position 7 of 9; the plan's `C2c` row said "appended at index 8", which is the
count's arithmetic and not the tuple's position, and no check reads the
position - `SecurityHeadingSetTests` compares a set and a `Counter`, and
`PREFIXES_BY_DOCUMENT` sorts by prefix length.

**The empty `spec/` diff.** `git diff --name-only 5ce5d71..HEAD -- spec/` prints
nothing and exits 0; `git diff --name-status 5ce5d71..HEAD -- spec/` likewise.
The twenty-one paths the eight intervening commits touch
(`git diff --name-only 5ce5d71..HEAD | wc -l` -> 21) are code, tests and
documentation, and `git diff --name-only 5ce5d71..HEAD | grep -c '^spec/'` ->
0.

**No `spec/` write followed `C2a`.** `C2a` (`5ce5d71`) is the only commit of this
pass that touches `spec/`, it is the last one (`git log -1 -- spec/`), and it is
an ancestor of HEAD. Between the declaration and the shipped commit the
authority's bytes did not move: the write budget of one landing held.

**The two modules are green at HEAD.** Run from `/mnt/c/DEV/AcpGenerator/tests`:

```
../.venv/Scripts/python.exe -B -m unittest test_spec_blob_pin    # Ran 26 tests - OK
../.venv/Scripts/python.exe -B -m unittest test_spec_truthup     # Ran 43 tests - OK
```

`-v` shows the four pin tests named and `ok`, none skipped:
`test_the_authority_blob_is_the_pinned_blob`,
`test_the_component_spec_blob_is_the_pinned_blob`,
`test_the_pinned_commit_carries_the_pinned_authority_blob`,
`test_the_pinned_commit_carries_the_pinned_component_blob`.

**What this node is not.** It is a pin check, not a security verdict: it says the
shipped text is the text that was gated and that nothing under `spec/` moved
after `C2a`. The ITSO verdict at this blob is `C5`'s, and no verdict taken at
`8fc1bd41` carries over to `ef668c20`. One documentation lag is recorded here
rather than corrected here: section 2 of this note still enumerates **eight**
heading rows, while the module now declares nine. It changes no check (the ninth
row is recorded in section 5's movement table) and belongs to `C3`'s sweep.

## 6. What this pin is not — the honest limits

- **A pin detects movement; it does not judge the text.** A green run says the
  security clause set is the set that was pinned, byte for byte. It says nothing
  about whether a clause is adequate, complete or correct — that is the ITSO's
  judgement at this blob, and it is owed.
- **No security verdict is issued by this task.** The ITSO review is owed and no
  ITSO session exists for `fc5fc24`; `IT-10`'s owner is the ITSO. Nothing here
  may be cited as an approval.
- **The heading set is a set of locators, not a reading.** It proves the eight
  sections are present, once each, in the right Part, at the right number. It
  cannot prove that the sentence under a heading still means what it meant: a
  clause rewritten under an unchanged heading moves the blob, so the pin reddens
  once, and then the reader has to look. (An earlier revision of this section
  said "the seven sections" while §2 enumerated eight locators; the count is
  **eight**, and the eighth is `### 16.8`, which carries `R-A-03`.)
- **A *new* security heading is not noticed by the set.** A section 21 titled
  `Secrets rotation` shares no declared prefix, so it is invisible to the
  enumeration; only the blob pin moves. Closing that would need a semantic rule
  the plan does not state, so it is recorded here rather than invented: the pin's
  job is movement, and a new clause is a movement the reviewer already has to
  read.
- **The key-set agreement bounds one detector.** It says
  `orchestration.transcripts` masks every one of the **nine** names `R-A-03`
  closes and every hyphenated or prefixed spelling of them, and that it masks no
  name outside that family; it says nothing about the shape set's coverage
  (`T2b`'s differential fixtures do), nothing about `achat/monitoring/redact.py`'s
  own set beyond the subset assertion `tests/test_orchestration_redaction.py`
  already carries, and nothing about the residue the block codes
  `BLK-REDACT-PROSE-VALUE` and `BLK-REDACT-OPEN-KEYS` recorded — **both are closed
  by code in the `v2.3.0` closure pass**, and their closure is recorded in
  [acpgen-v2.3.0.md](acpgen-v2.3.0.md) §5. What this pin still does not decide is
  whether either closure is *adequate*: that is the ITSO's judgement at this
  blob, and it is owed.
- **Two of the three files under `spec/` are pinned.**
  `spec/achat-web-cli.spec` (186 lines, French, unchanged since the initial
  commit) is not part of `C12`'s enumerated set, carries no `Version` row and no
  clause of the release authority's convergence, and is therefore not pinned
  here. It does carry French security and compliance prose (`## 11. Sécurité et
  conformité`), so a write there would move an unreviewed blob without reddening
  this module. Whether it should be pinned is a `C12` scope question for the
  `spec_specialist` and the ITSO — recorded here, not decided here.
- **A dirty `spec/` is red by design.** Between a write and the commit that
  carries it, `test_the_authority_blob_is_the_pinned_blob` fails. That is the
  mechanism working, not a defect: the writer re-pins and commits in one landing.
- **The pin is one blob on one tree.** It cannot tell a re-pin from a rewrite:
  both produce a new constant. Only the task note's recorded reason separates
  them, which is why section 5 requires it.
- **No POSIX claim.** The suite's acceptance host is win64 (plan §4.0 item 3,
  `BLK-POSIX-FIXTURE`); these checks read text and run on any interpreter with
  `sha256sum`'s byte semantics, but no POSIX run is claimed here.

## 7. Files

| File | Change |
| --- | --- |
| `tests/test_spec_blob_pin.py` | new — 24 tests at the landing, **26** after the closure pass's re-scope: the blob pin, the enumerated heading set with its planted violations, and the key-set agreement, which now also asserts each closed name's hyphenated and prefixed spellings against the withdrawn exact-membership stage |
| `docs/tasks/spec-blob-pin.md` | new — this note; §3 and §6 revised by the closure pass (`N-1`) |

Nothing under `spec/`, `orchestration/`, `docs/design/` or another task's file is
touched. The authority and the component spec are opened read-only.
