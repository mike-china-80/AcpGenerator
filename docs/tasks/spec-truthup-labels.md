# Spec truth-up — the closed label set, the identifier assignment and the extraction (T1b-1)

Plan: [docs/plans/acpgen-and-monitor-plan.md](../plans/acpgen-and-monitor-plan.md)
revision v7, task `T1b-1` (plan §3, condition list in §4.3, checks in §4.4).
Decision applied: **Q1 = A** - Part C leaves the release authority,
`spec/monitoring.spec` is its normative home, and that file's §0 is rewritten
there. Authority after this task:
[spec/acpgen_and_monitor.spec](../../old_spec/acpgen_and_monitor.spec).

**Role note.** This note is written by the `documentalist` under the norm text of
`agents/spec_specialist.md`, authored by the same session: no separate
`spec_specialist` session was available for `T1b-1`, so the rules of that profile
(structure, RFC 2119 keywords, tracer IDs, testable acceptance checks, one live
statement per rule, scope, consistency check) were applied here directly. The
consequence is recorded in §9: **this landing issues no gate verdict**. The
`spec_specialist` gate is re-run by the Lead at the new blob, as the standing
blob-pin rule requires.

Host for every measurement: win64 CPython 3.14.7 (`../.venv/Scripts/python.exe`,
MSC v.1944 64-bit) for the Python and test rows, and WSL2 Linux with `git`
2.53.0 for every `git`, `sha256sum`, `wc -l` and `grep` row. Where a numeral is
taken from another source it says so; nothing here is typed from memory.

## 1. The blob pin, before and after

| Point | `git rev-parse HEAD` | Authority lines | Authority sha256 | `spec/monitoring.spec` lines / sha256 |
| --- | --- | --- | --- | --- |
| before this task (working tree clean) | `fed055d` | 2675 | `247734afdf30bbf4bb1b39f750d8febf0e3e7bb134da65528c8e08a3e38cebe3` | 71 / `4233733a0222225faf56e46cb7a82bb63f1988017a296176417dfd4862b590da` |
| after this landing (Lead's commit pending) | `fed055d` + this write | 2812 | `f129d102669fa5c1108d04a4931afb86a40b81d67d99d149f972773b55f1fd3d` | 127 / `8140ed222cdf453e8f0a4f87edac0912b9523e9faec179152a6be444231c18ac` |

Commands: `git rev-parse HEAD`; `sha256sum spec/acpgen_and_monitor.spec
spec/monitoring.spec`; `wc -l` on the same two paths; and for the before column
`git show fed055d:spec/<file> | sha256sum` and `| wc -l`. The blob **differs from
the previous pin** (`247734af` → `f129d102`), so the §4.0 rule applies: the gate
is re-run and its verdict re-issued at the new blob before the next landing
(`T1b-1a`).

`git diff --numstat spec/` at this landing: `255 118
spec/acpgen_and_monitor.spec`, `119 63 spec/monitoring.spec`.

**This voids the ITSO verdict** for the security clause set until the set is
re-reviewed at `authority@f129d102`. The write touches that set: `R-A-01` rewrites
the stderr classification clause of Part A §5.2, `R-A-02`/`R-A-03` add the
renderer and redaction requirements to Part A §16.8, and
`spec/monitoring.spec` §0 gains a `SHALL NOT override` clause. The standing rule
and the re-pin procedure are in [AGENTS.md](../../AGENTS.md), "Specification
custodianship and the blob pin"; the withheld set is enumerated as `IT-1` …
`IT-11` in [docs/tasks/plan-hygiene.md](plan-hygiene.md) §7, and **`IT-10`** -
the reviewed-blob pin - is the row that reddens until the set is re-reviewed.

## 2. What changed, by condition

| Condition | Change in the authority | Where |
| --- | --- | --- |
| **C1** closed label set | §5.2's per-item label enumeration no longer lists the withdrawn two-argument tool shape; a closed set of **eleven** labels with one shape each is declared once, in `R-A-01`, and the v1.15 bullet keeps only the pipeline facts that are not shapes (which method yields which label, the chunk-text sources, `clip()`, redaction) so no rule is stated twice. The malformed `[ERROR \|WARN ]` token is reconciled with §16.10: the stderr line is `HH:MM:SS <- <classification><payload>`, `ERROR ` for `error`, `WARN ` for `warn`, empty for `info`. Absent fields print `-`, a missing timestamp prints `--:--:--`, and `RAW` is defined as the label of a stored line the renderer cannot parse as JSON | Part A §5.2 (`R-A-01`, table and clauses (a)–(f)) |
| **C2** one identifier per block | The renderer is **`v1.15`** (was `v1.12`) in the §5.2 bullet, in the three §16.8 sites, in the §13 row and in the Status row; §16.12 keeps **its own** token and gains an **Identifier** bullet; §13 gains rows for `v1.10`, `v1.11`, `v1.14` and `v1.15`, and its former `v1.12` row now quotes §16.12; the Status row names **both namespaces** (`v1.x` and the `S1-nn` item namespace); `v1.16` is recorded as `S1-20`'s extraction with no §13 row and the reason | §5.2, §13 (`R-A-05`), §16.8 (`R-A-02`), §16.12 (`R-A-04`), Part A header, `S1-20` |
| **C3** IDs, keyword, check | Ten requirement items, `R-A-01` … `R-A-10`, one per amended block (two in §16.8), each carrying exactly **one** uppercase RFC 2119 keyword and exactly one `*Check:*`; the document-wide retrofit is recorded **out of scope** in one sentence in Part A §2 | §5.2, §12, §13, §15, §16.8, §16.12, the Part A trail, `S1` record, Part C, §2 |
| **C4** redaction invariant | One invariant across the reset path and the delta path and across all four surfaces, the masked form `key: ***REDACTED***`, the closed key set of **nine** names read from `transcripts.SECRET_KEYS` (eight at this landing; `cookie` added by the `K-2` write, `R-A-03` at `8fc1bd41…`), and the closed shape set of **eight** shapes taken from `achat/monitoring/redact.py`. The false "Redaction is unchanged" sentence is gone | §16.8 (`R-A-03`) |
| **C6** Part C | The French part and its `Règle de priorité` §0 leave the authority; one imperative English pointer sits under the single level-2 heading `## Part C — Programme monitoring`, names `spec/monitoring.spec` and the component's owner (`developer`, redaction reviewer ITSO), and carries `R-A-07`; `S1-20` records id, answers, commit, the commit-pinned byte-identity claim and its expiry. `spec/monitoring.spec` is fully translated (71 → 127 lines) and its §0 now says a proposal **SHALL NOT** override and amends through the approval gate | Part C, `S1-20`, `spec/monitoring.spec` |
| **C7** citation sweep | Eight self-citation lines before; **seven changed**, one is the rename record (`S1-19`'s own line). The false `[spec/acpgen.spec](acpgen.spec) — this file` self-identification is gone, and the `../tests/test_orchestration.py` link is retired to a plain sentence that says why | Quickstart (3 lines), §14, §15 (2 lines), §18 |
| **C8** version self-declaration | §13 rows for the delivered identifiers, keyed by the identifier and stating the subject; the false "No `tests/` tree is tracked" sentence is replaced by the measured statement (`git ls-tree -r --name-only fed055d -- tests \| wc -l` → 101 paths) | §13, §12 (`R-A-08`) |
| **C10** the v1.14 repair | The governance amendment gains `R-A-06`: one requirement ID, one RFC 2119 keyword, one acceptance check, the statement that it is a **governance amendment with no component capability**, a §13 row that says the same, and the Status-row mention | Part A version-history trail, §13, header |

Part B section 7's select text is **untouched** (`T1b-1a` owns it): the diff
contains no line of that block. The 10 code docstrings in `orchestration/` that
cite the renderer's old token are untouched (`T2` owns them).

## 3. The measured occurrence sets

Every row is a command run at this landing; "before" is `git show
fed055d:spec/acpgen_and_monitor.spec` piped to the same command.

| Set | Command | Before | After | Lines after |
| --- | --- | --- | --- | --- |
| the renderer's old token | `grep -c 'v1\.12'` | **8** on 8 lines | **3** on 3 lines | 167 (trail rename record), 1021 (§13 row quoting §16.12), 1608 (§16.12 heading) |
| the renderer's new token | `grep -c 'v1\.15'` | 0 | **13** on 13 lines | §5.2, §13, §16.8, §16.12, `S1-20`, header, trail, `R-A-01`/`R-A-02` titles |
| the withdrawn tool shape | `grep -c 'TOOL <'` | 1 (a live label in §5.2's enumeration) | **1** (the supersession clause, `R-A-01` clause (c)) | 490 |
| the malformed stderr token | `grep -c 'ERROR \|WARN'` | 1 | **0** | - |
| the self-citation set | `grep -c 'spec/acpgen\.spec\|tests/test_orchestration\.py'` | **8** on 8 lines: 28, 39, 40, 952, 961, 962, 1497, 2585 | **2** on 2 lines: 1053 (the retired path, no link), 2751 (`S1-19`'s record) | see left |
| the part where the old token named two blocks | `grep -n 'v1\.12'` before | the Status row, the amendment trail, §5.2's bullet, §13's row, three §16.8 sites, the §16.12 heading - the same eight lines the plan measured | - | - |
| forbidden words in the pointer | `awk '/^## Part C — /,0' spec/acpgen_and_monitor.spec \| grep -ic 'removed\|legacy\|superseded\|informational'` | the French part carried none either; the pointer is new text | **0** | - |
| `Règle de priorité` | `grep -c 'Règle de priorité'` | 1 | **0** | - |
| label rows of the closed set | counted by `test_the_label_set_is_the_eleven_declared_labels` (eleven rows of the `R-A-01` table under `### 5.2`) | no closed set existed | **11** | §5.2 |
| requirement items | `grep -c '^\*\*R-A-'` | 0 (and zero uppercase RFC 2119 keywords in the whole file) | **10** items, **10** keywords | §5.2, §12, §13, §15, §16.8 (×2), §16.12, trail, `S1`, Part C |
| §13 `v1.x` rows | counted by `test_the_register_carries_one_row_per_delivered_identifier` | 6 | **10** | L1a–L5, v1.6–v1.15 |

**Deviations from the plan's numerals, recorded rather than smoothed.**

1. Plan §4.4 predicts "exactly **2**" lines carrying the old renderer token
   after this landing. I measure **3**, and the third is required by the same
   condition: C2's check says "the `v1.12` row quotes §16.12", and a row keyed
   `v1.12` cannot exist without the token. I kept the row and declared the
   carrier set, because dropping it would fail C2's own structural check. The
   three carriers are asserted as a set, not as a count
   (`test_the_token_that_named_the_renderer_survives_on_its_declared_lines_only`),
   so a fourth occurrence reddens while a declared carrier does not. The
   condition is therefore closed as **three declared carriers**, not as the
   plan's count of two; a reviewer who wants two must delete C2's own `v1.12`
   row, and that is a plan change, not a spec edit.
2. Plan §4.3 C8 says "no `tests/` tree is tracked" is false against "100 tracked
   files". At `fed055d` the count is **101**
   (`git ls-tree -r --name-only fed055d -- tests | wc -l`), because `T1a` added
   `tests/test_spec_authority.py` after the plan's measurement. The sentence
   states 101 at `fed055d`, with its command and its commit, so it stays true
   when later landings add files.
3. Plan §4.3 C6 pins the byte-identity to "lines 2599–2667" of the parent. That
   slice is the old blob's (`authority@c688a1b4`); at the actual parent the same
   69 lines are **2607–2675**, because `T1a` inserted eight lines above them.
   `S1-20` carries the measured offsets and the sha256
   `7cd2307b…`, re-verified at `fed055d` for both slices.
4. "`§13` rows keyed by subject (not by number)": read as the row's key being
   the identifier and its claim being the subject (what the increment delivered),
   never a "next number in sequence". `R-A-05` states it in those words, and the
   delivered set is asserted, not counted.

## 4. The requirement items this landing writes

| Id | Block | Subject | Keyword | Check |
| --- | --- | --- | --- | --- |
| `R-A-01` | Part A §5.2 | the closed label set, one shape per label, the `-` rule, `--:--:--`, `RAW`, the §16.10 classification | `SHALL` | `tests/test_spec_truthup.py` label set + single quotation |
| `R-A-02` | Part A §16.8 | one renderer, identifier `v1.15`, four surfaces equal | `SHALL` | the four-surface equality of `tests/test_orchestration_transcripts.py` |
| `R-A-03` | Part A §16.8 | one redaction invariant, the masked form, the two closed sets | `SHALL` | the nine key names read back by `tests/test_spec_truthup.py` |
| `R-A-04` | Part A §16.12 | one identifier per block, one embedded literal | `SHALL` | the three-carrier occurrence set |
| `R-A-05` | Part A §13 | one register row per delivered identifier, keyed by the identifier | `SHALL` | the extracted key set and `grep -c '^\| v1\.'` → 10 |
| `R-A-06` | Part A trail | the `v1.14` governance amendment, no component capability | `SHALL` | `agents/team_lead.md` rule 6 present once; the item's own two carriers |
| `R-A-07` | Part C | the component has one live text and this section is only the pointer | `SHALL` | one part heading, no `achat` verb in the section, four words absent |
| `R-A-08` | Part A §12 | what this file claims about the `tests/` tree | `SHALL NOT` | the numeral equals the tracked count at `fed055d` |
| `R-A-09` | Part A §15 | every reference resolves; a retired path carries no link | `SHALL` | link-target resolution over §15 |
| `R-A-10` | `S1` record | one `S1` item per edit; a withdrawn token is quoted once | `SHALL` | `S1-01` … `S1-20` present and increasing; the single quotation |

Interpretation, declared: the plan's C3 asks for "one requirement ID, one RFC
2119 keyword and one acceptance check" **inside every amended block**. I read
"block" as a block that states a rule and enforced it mechanically as *one
requirement item per rule, each with exactly one uppercase keyword and exactly
one check, and no uppercase keyword outside a requirement item* - the last clause
is what stops a keyword from drifting into prose. Two blocks I touch therefore
carry **no** requirement item, and the reason is stated: Part A §2's single new
sentence **is** the C3 out-of-scope declaration (a block cannot carry the ID it
declares out of scope), and the Quickstart fenced block plus §18's example line
receive a path replacement only - the rule they instantiate is `R-A-09`/`S1-19`,
stated once, because the `S1` preamble forbids two live statements of one rule.

## 5. `spec/monitoring.spec` — the translation

71 lines of French became 127 lines of English. Preserved in meaning, clause by
clause: the eleven `achat` verbs (`runs list`, `status`, `show`, `transcript`,
`stop`, `resume`, `retry`, `rotate-transcripts`, `issue-token`, `monitor`,
`mcp`) with the `status --watch` form; the two-phase token rules (single-use
token whose sha256 is stored; valid, unused and unexpired; refusal without a
token that points back to the CLI); the `0600` transcript permission; the log
rule (`achat.log`, INFO, DEBUG under `--verbose`, console at WARNING and above)
and the exit-code rule (`0` on success, `1` with a sanitized `ERROR: …`; never a
local path, never a credential); the §7 refusal (`isError: true` plus the
pointer, for `stop`/`resume`/`retry` without a valid token); the GUI rules
(`default="no"` modal, `DISPLAY` only, WSL/SSH and native Windows, `Error: …`
exit `1` with no network fallback); and the §8 test list.

- **Header.** A `Component version` row (`v1.16`), never a `Version` row:
  `grep -rn '^| *Version' spec/` → 1 hit, in the authority;
  `delivery.SPEC_VERSION_RE` **still matches exactly one row under `spec/`**
  (`v2.3.0`, the authority), asserted by
  `test_exactly_one_row_under_spec_matches_the_release_pattern`.
- **§0 rewritten.** It now says a Product Designer or Architect proposal **SHALL
  NOT** override a clause of the document by itself and enters it only through
  the approval gate (specialist states it, the `spec_specialist` gate reviews the
  amended blob, the primary thread approves, the approved wording is written in
  the same landing). The inverted rule is gone
  (`grep -c 'Règle de priorité'` → 0 in both files).
- **One literal kept in French.** The `issue-token` flag is `--etape` in
  `achat/cli.py:151`; renaming a live CLI flag is a code change and out of this
  task's scope, so the spec keeps the literal spelling and says so. That is the
  single French token left in the file, and it is a code identifier, not a
  sentence.

## 6. Test evidence

`cd tests && ../.venv/Scripts/python.exe -B -m unittest test_spec_truthup` →
`Ran 42 tests`, `OK`, 0.054 s. `cd tests && ../.venv/Scripts/python.exe -B -m
unittest test_spec_truthup test_spec_authority` → `Ran 48 tests`, `OK`, 0.078 s:
the `T1a` seam control still passes against the new text, which is what forbids a
second `Version`-shaped row and a `| Version` substring in the new §13 row.

The module asserts, per condition: the label set by heading (eleven, one shape
each), the single `TOOL <` occurrence **inside** its own clause, the malformed
token absent and §16.10 cited, the `-` and `--:--:--` rules, `RAW` defined, the
old renderer token on its three declared carriers only, the §13 row set, the
Status row naming both namespaces, the ten requirement items with one keyword and
one check each, the `v1.14` repair, the retrofit out of scope, the nine key
names **compared with `transcripts.SECRET_KEYS`**, the eight shapes, the
invariant across reset and delta, the one Part C heading, the pointer's four
forbidden words, `S1-20`'s five elements, the eleven `achat` verbs and the
component-spec clauses, the §0 inversion, no French sentence, the single
`SPEC_VERSION_RE` match under `spec/`, the retired self-link and dead link
absent, and the §12 numeral against `git ls-tree -r --name-only fed055d -- tests`.

**Eight planted-violation controls**, each a temporary mutation the same
predicate must reject: a twelfth label row; a second quotation of the withdrawn
tool shape; a deletion of the supersession clause; a forbidden word appended to
the Part C section; an inserted old renderer token in §5.2; a key dropped from
the invariant; a deleted `*Check:*` marker; and a `| Version` row planted in a
temporary copy of `spec/monitoring.spec`, which `SPEC_VERSION_RE` must then
match. Run against the **pre-landing** text, the same
predicates report: label set `()` (not eleven), eight old-token carriers of which
five undeclared, zero requirement items, and no key list to read - i.e. the
checks are not vacuous against the blob they replace.

One test skips when `git` is unreachable, following the precedent of
`tests/test_achat_state.py`; on the acceptance host it runs. It is the only skip
this module can produce, and it is not in the declared skip set of the full
suite because it never fires there.

## 7. Deferred, with the owner

| Item | Owner | Why it is not here |
| --- | --- | --- |
| Part B §7's select text, the status vocabulary, the two empty sentences, `S1-21` | `T1b-1a` | Single-writer rule: §7's strings are that landing's, and this diff touches no line of it |
| §5.2's four transcript-state sentences, the console width rule (C5), the measured redaction sentence where reviewers read it, §12's unmet list, §13's key-to-subject statuses, the `1.11.0` → `1.15.0` bump and the coupling rule (C11) | `T1b-2` | Follows the code that makes those sentences true. `R-A-03` is the norm; the measured agreement sentence and the version value are `T1b-2`'s |
| The 10 `orchestration/` docstrings citing the renderer's old token, and the renderer itself (one label set on both paths, redaction on both paths, control-byte strip, width fit) | `T2` / `T2b` | Code, not spec text. The spec now states the norm those tasks must satisfy, and `R-A-01`/`R-A-03` are the sentences they conform to |
| `docs/monitoring.md`, `docs/orchestration.md`, `README.md`, `CHANGELOG.md`, the `1.11.0` literal in `docs/monitoring.md`, the two published notes | `T9` | Prose surfaces, written once after the code lands |
| The reviewed-blob pin as a test (authority sha256, line count, the enumerated security headings, the translated two-phase token heading of `spec/monitoring.spec`) | `T11` | `IT-10`; it must pin the **final** blob, not this one |
| The component-version agreement test | `T1b-3` | Needs `T1b-2`'s value |

## 8. What is not claimed

- **No gate verdict.** This landing issues none: the `spec_specialist` session is
  the `documentalist`'s own, and a gate cannot approve its own write. The blob
  moved, so the previous verdict is void for it.
- **No conformance claim for the code.** The authority now *states* `R-A-01`,
  `R-A-02` and `R-A-03`; the renderer does not satisfy them yet. Measured at
  `fed055d`: `views.transcript_text` and `monitor._tail_reset` render records
  unredacted, and the item path still emits the withdrawn tool shape. `T2` and
  `T2b` close that, and `T3` stores the evidence.
- **No claim that §12's suite exists.** `NT-PARTA-SUITE` stands; the corrected
  sentence says only what is tracked.
- **No claim that the eleven-label table is implemented**, and no claim about the
  width of any rendered line: C5 is `T1b-2`'s. Three consequences of `R-A-01` are
  deliberately visible to `T2` and are **behaviour the spec now mandates and the
  code does not yet produce**: (a) `USAGE` prints `-` for a counter the payload
  does not carry, where `orchestration/transcripts.py` prints `?` today; (b) an
  item whose kind the table does not name takes `UPDATE`, where `_render_item`
  uppercases the kind today; (c) a tool call whose title resolves nowhere prints
  `id=<toolCallId>` and otherwise `-` for each absent segment, where the update
  path omits the segment today. None of the three is a width change, and none is
  claimed as delivered.
- **No claim that the `1.11.0` → `1.15.0` bump happened**: the `S1-02` record
  keeps its historical quote, and `T1b-2` moves the value with its own check.
- **No claim about the translated component spec's correctness against the
  `achat` code** beyond the clauses quoted in §5: it is a translation, not a
  re-measurement of that component, and the component's owner is the `developer`.
- **No claim that the worktree is reproducible while a writer is live**, and no
  claim about any host other than the two named in the header.
- **The Part C locator is the em dash form.** The plan writes the anchor as
  `## Part C — ` (em dash, U+2014) and the heading carries exactly that, so
  `grep -c '^## Part C — '` → 1 and a hyphen variant finds 0. The cardinality is
  asserted against the em dash form only; a reviewer measuring the hyphen
  spelling measures a different string.

## 9. Why the ITSO verdict is void until re-review

The standing blob-pin rule is one sentence: a specification verdict binds to a
blob. This landing changed the blob from `247734af` to `f129d102` **and touched
the security clause set** (the stderr classification clause of §5.2, the new
renderer and redaction requirements of §16.8, and `spec/monitoring.spec`'s §0).
Every earlier review result and acceptance check that named the old blob is
therefore void for the new one, including the ITSO's withheld set in
[docs/tasks/plan-hygiene.md](plan-hygiene.md) §7. `IT-10` reddens until the set
is re-reviewed; the re-run is the Lead's, at the new blob, and it is the first
item of the next landing's checklist.
