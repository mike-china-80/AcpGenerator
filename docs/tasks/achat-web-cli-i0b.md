# `I0b` — the one release-authority write

Plan: [docs/plans/achat-web-cli-plan.md](../plans/achat-web-cli-plan.md) revision
v7, increment `I0b` of §4 and the rows `AC-21`, `AC-29` and `AC-30` of §8.1.
Request: [spec/achat-web-cli.spec](../../old_spec/achat-web-cli.spec), 186 lines,
French, sha256 `64d175dc17e0266397b5861cb4cd552c791171cd1ce509a6f49679c8411f2229`,
**GRANTED as request scope only** and byte-unchanged
(`git diff --quiet 1aaa4e2 -- spec/achat-web-cli.spec` → exit `0`).
Authoring rules: plan §5, §7.1 and §7.2; ledger
[docs/plans/achat-web-cli-contributions.md](../plans/achat-web-cli-contributions.md)
`IS-SEC-10`…`IS-SEC-12`, `SS-16`, `SS-17`, `DOC-26`; intake row `REG-14` of
[docs/plans/achat-web-cli-intake.md](../plans/achat-web-cli-intake.md).

**Run phase:** `dev`, the declared default of `runs.phase` in
`orchestration/state.py`, with its provenance in the `runs.phase_source`
column of the run row. This note does not query that row — the orchestration
console owns it — so the cell reads the declared default and is not a measured
value.

Host for every measurement below: **win64, CPython 3.14.7**
(`3.14.7 (tags/v3.14.7:823f032, Aug  5 2026, 10:51:32) [MSC v.1944 64 bit
(AMD64)]`, `Windows-11-10.0.26300-SP0`), repository
`.venv/Scripts/python.exe`. The landing writes one specification file, two test
modules (the truth-up assertions in `C1`, the pin in `C2`) and four
documentation files; no module under `achat_web/` exists at this increment and
nothing under `achat/` is touched, so nothing in the landing is executable
code.

## 1. What this landing is

One landing, **two commits**, **six files in `C1`** and one file in `C2`,
written by **two roles**. `C1` is the write the whole request turns on: the one
release-authority edit of this work, plus every carrier that must restate it in
the same commit, because `tests/test_release_docs.py` compares the three
carriers cell by cell and an authority-only commit leaves a red intermediate
tree. `C2` exists because a commit cannot carry its own SHA.

| Commit | File | Writer | What the file carries |
| --- | --- | --- | --- |
| `C1` | [`spec/acpgen_and_monitor.spec`](../../old_spec/acpgen_and_monitor.spec) | `spec_specialist` | the `SE-2` re-issue, value for value, in its two expiry cells; and hunk C, the `### 11.4` pointer heading naming `spec/achat-web.spec` as the purchase component's one live text |
| `C1` | [`tests/test_spec_truthup.py`](../../tests/test_spec_truthup.py) | `spec_specialist` | the register's landed six-field definition asserted by name, the `### 11.4` heading, and the empty register region `AC-29` reads |
| `C1` | [docs/releases/v2.3.0.md](../releases/v2.3.0.md) | `documentalist` | the `SE-2` expiry rows, cell for cell; and the `Security status` row's appended void sentence |
| `C1` | [docs/tasks/acpgen-v2.3.0-closure.md](acpgen-v2.3.0-closure.md) | `documentalist` | section 12.1's `SE-2` expiry rows, cell for cell, as the third carrier |
| `C1` | [CHANGELOG.md](../../CHANGELOG.md) | `documentalist` | one `Changed` bullet at the top of the first `### Changed` block |
| `C1` | [docs/tasks/achat-web-cli-i0b.md](achat-web-cli-i0b.md) | `documentalist` | this note |
| `C2` | [`tests/test_spec_blob_pin.py`](../../tests/test_spec_blob_pin.py) | `spec_specialist` | `PINNED_COMMIT` / `AUTHORITY_SHA256` / `AUTHORITY_LINE_COUNT` re-pointed at `C1`'s blob; `MONITORING_*` unchanged |
| follow-up | [`tests/test_spec_truthup.py`](../../tests/test_spec_truthup.py) | `spec_specialist` | one appended test, `test_the_retired_clause_survives_only_as_the_register_pointer`: `AC-21`'s retirement element asserted in the landed shape, with a planted control per count (section 5) |

The `follow-up` row is this attempt's own test edit, and it is the only test
module the follow-up writes: no byte under `spec/` moves with it
(`spec/acpgen_and_monitor.spec` stays sha256 `2df8299c…` at `3304` lines and
`tests/test_spec_blob_pin.py` stays `C2`'s), so the authority's blob and the
ITSO verdict owed at it are the ones `C2` records.

**The staged path set of this follow-up, and the blob it stands on.** `ITSO-I0B-01`
of the independent review requires both to be named rather than implied
(section 7.1):

- **Three paths, staged by explicit pathspec:** `tests/test_spec_truthup.py`,
  `docs/tasks/achat-web-cli-i0b.md` and `CHANGELOG.md`. Each is staged by name —
  never `git add -A`, never `git commit -a`. The three land in two commits of
  this follow-up: `262da8a` carries exactly the note and the test
  (`git show --pretty=format: --name-only 262da8a` → `docs/tasks/achat-web-cli-i0b.md`,
  `tests/test_spec_truthup.py`), and `7512a59` carries this note's one
  `CHANGELOG.md` sentence inside that commit's release-document set, which
  reconciles the same authority blob for the v2.3.0 release record; a later
  revision of the note is carried alone, note only, the same way (`b617d2c`).
  Neither commit stages a path the note leaves unnamed, and no path of this
  follow-up rides on `git add -A`.
- **The authority blob the landing stands on:** `spec/acpgen_and_monitor.spec`
  at sha256
  `2df8299c6e7de436aaf2ddd41203d0826e6f9564e8c9a5198dff48daa55c27dd`, `3304`
  lines — the pair `e72aa40` pinned in `tests/test_spec_blob_pin.py`, identical
  at `262da8a`, at the tip when this line was written (`b617d2c`) and on disk:
  `git show <rev>:spec/acpgen_and_monitor.spec | sha256sum` → `2df8299c…27dd`
  and `| wc -l` → `3304` at each.
- **Paths this follow-up does not own and does not stage**, returned to their
  own concurrent request: `spec/acpgen_and_monitor.md`,
  `spec/acpgen_and_monitor.fr.md`, `spec/monitoring.md`,
  `spec/monitoring.fr.md`, `spec/orchestrator_gui.fr.md`,
  `orchestration/__main__.py`, and the untracked
  `tests/test_orchestration_no_stdin.py`. They carry other requests' in-flight
  edits in this worktree and are neither touched, staged nor reverted here. The
  "no byte under `spec/` moved" claim of this follow-up is therefore about the
  **authority blob** above, not about every path under `spec/` in the worktree.

No file has two writers (plan §5). The two roles are disjoint by file, not by
subject: the `spec_specialist` owns every byte under `spec/` and of the two test
modules, the `documentalist` owns the documentation carriers and this note, and
the `itso` reviews the redaction only and writes nothing. `C1` writes the
authority in exactly two places — the two `SE-2` expiry cells of section 11.2
and the new `### 11.4` heading — and nothing else in the file moves.

## 2. The operator's two answers on the landed collision

The collision was real and is `REG-14`: another request committed `R-A-15` and
`### 11.3` at `7ff8e79` before this landing could, and the two texts disagreed
on two values. Both answers below are the operator's, taken on `REG-14`, and
they are decisions, not proposals.

**(i) Keep the landed register, and amend the acceptance row to it.** The six
register fields stay `Subject`, `Owner`, `Acceptance check`, `Expiry (UTC)`,
`Reopen trigger`, `Evidence`. The acceptance row that declared
`Classification` in that set — plan §7.1 hunk B and `AC-29` — is amended to the
landed set instead of the landed register being rewritten to the plan's variant.
The reason is measured, not stylistic: the landed register is committed
normative text under the one release authority, and rewriting a just-landed
item would have made this landing the second writer of a region it did not
open. `AC-29` now measures `Acceptance check` and not `Classification`.

**(ii) Substitute `SE-2`'s expiry to `2027-02-06T00:00:00Z`, as approved.** The
landed acceptance carried `2027-03-06T00:00:00Z`; this landing re-issues it 28
days earlier (`2027-02-06T00:00:00Z` to `2027-03-06T00:00:00Z` = 28 days), and
that is the only date either accepted risk moves: `SE-1` keeps
`2027-03-06T00:00:00Z` untouched and is re-keyed at `I8` on its `Version`-move
event only.

**What the shortening costs.** The declared default of `runs.phase` bounds
unaccepted from `2027-02-06T00:00:00Z`. From the ITSO verdict's own date,
`2026-12-06`, that leaves **62 days** (`2026-12-06` → `2027-02-06`) to land the
**twelve remaining increments** of plan §4 — `I1a`, `I1`, `I2a`, `I2b`, `I3`,
`I3b`, `I4`, `I5`, `I6a`, `I6b`, `I7`, `I8` — before the dev default ships
without an acceptance behind it. `I0a` is landed and `I0b` is this one, so the
count is twelve and not fourteen. If they do not land, the cell reads
`EXPIRED — re-decision required` and the default needs a new operator decision;
no increment after this one may read the acceptance as open-ended.

## 3. What the collision changed in the plan's own wording

Stated as fact, not as a revision of the plan:

- **The plan's hunk A and hunk B were landed by another request, at `7ff8e79`,
  in a different shape.** That commit's subject is `spec: pin the mask norm,
  key the recommendation register, re-issue SE-2 - the single spec/ write`. So
  this landing creates **no second `R-A-15`** and **no second register**: the
  item and `### 11.3` exist once each, which is what `AC-21` counts. What `C1`
  writes under `spec/` is the `SE-2` substitution and hunk C's `### 11.4`
  heading. Hunk A's retirement of the front-matter paragraph is **not**
  performed, and no later attempt repairs it either: the release cut decided
  that the clause stays as the register's pointer, so the retirement was carried
  as an owed plan revision until it landed as `D-120`, and section 5 records the
  resolution in full.
- **The register stays empty of items.** The region from `### 11.3` to
  `^## 12\.` carries no `CR-nn` item row, so `AC-29`'s `Evidence` claim is
  **one definition row and zero cells**: the `| Evidence |` row exists once, as
  the register's own field definition, and no item row follows it. The
  acceptance rows that asserted four `Evidence` cells are amended to that
  shape; nothing is planted to make a count reach four.
- **One wording departure, and it is deliberate.** `SE-2`'s expiry cell does
  **not** enumerate the purchase reservations' own bound dates
  (`2027-01-05`, `2027-01-20`, `2027-02-04` in plan §7.1): they are not in
  force at this blob, and no identifier of theirs may appear in the release
  authority before `I8` carries them. Nor does it **quote** the ceiling it
  precedes — it names it by reference, "strictly earlier than the one ceiling
  this release delegates to its accepted risks, which `SE-1` keeps" — because a
  bound cell does not quote a second bound, and because quoting it is what kept
  the ceiling arithmetic of plan §7.1 out of reach.

## 4. How to inspect it

```bash
cd /mnt/c/DEV/AcpGenerator
grep -c '2027-02-06T00:00:00Z' spec/acpgen_and_monitor.spec \
    docs/releases/v2.3.0.md docs/tasks/acpgen-v2.3.0-closure.md  # 1 in each
grep -c '2027-03-06T00:00:00Z' spec/acpgen_and_monitor.spec \
    docs/releases/v2.3.0.md docs/tasks/acpgen-v2.3.0-closure.md  # 1, 4, 5
sed -n '/^### 11\.3 /,/^## 12\./p' spec/acpgen_and_monitor.spec | \
    grep -E '^\| (Subject|Owner|Acceptance check|Expiry \(UTC\)|Reopen trigger|Evidence) \|'
grep -n 'Void at every later blob' docs/releases/v2.3.0.md
sed -n '306,318p' CHANGELOG.md
```

Expected: the new instant once in each of the three carriers; the ceiling once
in the authority and not in the re-issued cells; the six landed field names and
no seventh; the void sentence inside the `Security status` cell of line 13,
which stays one physical line; and one `Changed` bullet, lines 306-318, above
the plan bullet that was there before, in the first `### Changed` block whose
heading is at line 304.

## 5. Verification evidence

Run from the repository root, on the working tree that carries this note. Each
line is the invocation plan §7.1 or §8.1 names; the value after `→` is what it
printed here.

**`AC-21` — the four greps of plan §7.1's `*Check*`:**

```
grep -cE '^\*\*R-A-15 \(' spec/acpgen_and_monitor.spec                       → 1
grep -c '^### 11\.3 ' spec/acpgen_and_monitor.spec                           → 1
sed -n '/^### 11\.3 /,/^## 12\./p' spec/acpgen_and_monitor.spec |
    grep -c '^| Reopen trigger |'                                            → 1
grep -c '^\*\*DEV environment — recommendations after implementation\.' \
    spec/acpgen_and_monitor.spec                                             → 1
grep -c "grep -c 'DEV environment — recommendations after implementation'" \
    spec/acpgen_and_monitor.spec                                             → 0
```

These are plan §7.1's last two lines **as amended by `D-120`**: the clause the
release cut keeps, at `1`, and the self-quoting check line the write retires, at
`0`. The unanchored phrase reads `1` (it read `2` at `1aaa4e2`). Nothing is left
open on `AC-21`: the element is met on its landed subject and the row states the
same two counts.

**`AC-21`'s retirement element, resolved in the landed shape.** The three other
greps are met exactly as the plan states them; the fourth is met against the
**landed** clause, and it must not be met by reverting it.

- **Why the `→ 0` cannot be reached by this work.** `grep -c '^\*\*DEV
  environment' spec/acpgen_and_monitor.spec` reads **`1`**, where plan §7.1 and
  row `AC-21` require **`0`**, and `1` at `1aaa4e2` is the positive control. The
  `0` is out of reach because another approved plan decided the opposite: [the
  release-cut plan](../plans/acpgen-v2.3.0-release-cut-plan.md) line 228 keeps
  the front-matter clause and re-points it at `### 11.3` and `R-A-15`, line 240
  of the same plan forbids deleting it ("It may not delete the DEV clause: the
  clause is the envelope `SE-2`'s Subject and reopen trigger rest on"), and the
  release line's own acceptance rows assert the phrase at **`1`** — `AN-01` of
  [docs/plans/acpgen-v2.3.0-dev-contributions.md](../plans/acpgen-v2.3.0-dev-contributions.md)
  with **this same line-anchored pattern**, and `AC-16` of
  [docs/plans/acpgen-v2.3.0-review-plan.md](../plans/acpgen-v2.3.0-review-plan.md)
  with the unanchored phrase. That decision landed at `7ff8e79`, before this
  increment's write, so a count of `0` here would redden another plan's
  acceptance rows and delete the clause the accepted risk `SE-2` rests on.
- **The rule applied, quoted.** The operator's answer (i) on `REG-14`
  (section 2) reads: "Keep the landed register, and amend the acceptance row to
  it." Applied to this element: **the landed normative text stands and our row
  moves to it.** The row is not edited by the landing itself — a plan is outside
  this note's write scope — so the amendment was recorded here, in full, as
  owed; it has since landed as plan decision `D-120`, in the implement step that
  closed `I0b`, and the bullet that stated it is now a record of the landed text.
- **The landed shape is pinned, and the pin reddens.** This attempt appends
  exactly one test to [`tests/test_spec_truthup.py`](../../tests/test_spec_truthup.py),
  `PostImplementationRegisterTests.test_the_retired_clause_survives_only_as_the_register_pointer`,
  with one planted control per count so neither claim can pass vacuously: the
  clause `**DEV environment — recommendations after implementation.**` occurs
  **once** (control: a planted second occurrence reads `2`); the retired
  self-quoting `*Check:*` line — the one that printed
  `grep -c 'DEV environment — recommendations after implementation'
  spec/acpgen_and_monitor.spec` against itself — occurs **zero** times (control:
  re-planting it in the front matter makes it present); and the front matter
  carries the pointer `post-implementation recommendation register of §11.3`.
  The module docstring gained a paragraph naming the test as `AC-21`'s
  retirement element in the landed shape.
- **The retired check line is the live discriminator.** It reads **`0`** now,
  and read **`1`** on line 20 of the authority at `1aaa4e2`
  (`git show 1aaa4e2:spec/acpgen_and_monitor.spec | grep -n "grep -c 'DEV
  environment"` → `20:*Check:* … → 1.`). That count discriminates on the clause's
  own acceptance line — the part of hunk A the release cut did honour — instead
  of on a paragraph the cut decided to keep.
- **The row amendment, landed as `D-120`.** Row `AC-21` of plan §8.1 now reads,
  for this one element: the front-matter clause occurs **exactly once** and
  carries the `§11.3` pointer (`1`, with a
  planted second occurrence as the `2` control), and the **retired self-quoting
  `*Check:*` line reads `0`**, with `1` at `1aaa4e2` as its positive control.
  No count is relaxed and no pattern is dropped: the element changes universe
  from a paragraph to the line that wrote itself.
- **No byte under `spec/` moves in this follow-up.** `spec/acpgen_and_monitor.spec`
  is still sha256 `2df8299c6e7de436aaf2ddd41203d0826e6f9564e8c9a5198dff48daa55c27dd`
  at `3304` lines, and `tests/test_spec_blob_pin.py` is unchanged — `C2`'s
  re-pin to `a0354c3` still holds. The follow-up writes one test module and this
  note, nothing else.
- **Reopen condition.** Any operator decision that retires the clause, any later
  plan revision that moves the row again, or any landing that re-points the
  clause — at which point the count and the pointer are re-measured together.
  The amendment itself is no longer open: it landed as `D-120`, and the reopen
  trigger is the next write that touches either count.

Everything else in `AC-21` is met and measured; the paragraphs below are that
measurement.

**`AC-21` — the counts and the headings:**

```
grep -cE '^\*\*R-[A-Z]-[0-9]+ ' spec/acpgen_and_monitor.spec                            → 15
grep -cE '\b(SHALL|MUST|SHALL NOT|MUST NOT|MAY|SHOULD)\b' spec/acpgen_and_monitor.spec  → 15
grep -c '^\*Check:\*' spec/acpgen_and_monitor.spec                                      → 15
grep -c '### 11\.4 ' spec/acpgen_and_monitor.spec                                       → 1
sed -n '/^### 11\.2 /,/^### 11\.3 /p' spec/acpgen_and_monitor.spec |
    grep -cE '^\*\*R-[A-Z]-[0-9]+ '                                                      → 3
sed -n '/^### 11\.2 /,/^### 11\.3 /p' spec/acpgen_and_monitor.spec |
    grep -cE '\b(SHALL|MUST|MAY|SHOULD)\b'                                               → 3
sed -n '/^### 11\.2 /,/^### 11\.3 /p' spec/acpgen_and_monitor.spec |
    grep -c '^\*Check:\*'                                                                → 3
```

Block 11.2 is still 3/3/3 with the substituted cells in place.

**`AC-21` — plan §7.2's verb control, diff-scoped over `C1`, plus the whole-file
control:**

```
git show a0354c3e7b2042efe30a789ce2f35d8c405ae6fa --format= -- spec/acpgen_and_monitor.spec |
    grep -cE '^\+.*(v2\.4\.0|BLK-WEB-|OD-[0-9])'                            → 0
git show a0354c3e7b2042efe30a789ce2f35d8c405ae6fa --format= -- spec/acpgen_and_monitor.spec |
    grep -cE '^-.*(v2\.4\.0|BLK-WEB-|OD-[0-9])'                            → 0
grep -c 'v2\.4\.0\|BLK-WEB-\|OD-[0-9]' spec/acpgen_and_monitor.spec          → 29
grep -c 'does not block the delivery' spec/acpgen_and_monitor.spec           → 0
git show 1aaa4e2:spec/acpgen_and_monitor.spec |
    grep -c 'does not block the delivery'                                    → 1
```

The diff-scoped pair reads `C1`'s own diff, which is the form the plan states.
The `29` is the control that the pattern is live and the file is not empty.

One caveat on the last two, recorded because a count is not a reading: the
phrase is still in the file — the front-matter paragraph says that a
recommendation "…does not block the delivery of the DEV release" — but it now
wraps across two lines, so a line-oriented `grep -c` reads `0`. At `1aaa4e2` the
same sentence fitted one line and the count was `1`. The check therefore
discriminates on line wrapping as much as on the clause, and the clause's
substance is argued where `R-A-15` is written, not here.

**The three-carrier equality, cell by cell** — read through the same helpers
`tests/test_release_docs.py` uses, so the note cannot be greener than the gate:

```
cd tests && ../.venv/Scripts/python.exe - <<'PY'
from test_release_docs import field_table, text, AUTHORITY, RELEASE, NOTE
a = field_table(text(AUTHORITY), "**`SE-2`, six fields.**", "**`SE-1`, six fields.**")
r = field_table(text(RELEASE), "**6.1 `SE-2`, six fields.**", "**6.2 `SE-1`, six fields")
n = field_table(text(NOTE), "### 12.1 `SE-2`, six fields", "### 12.2 `SE-1`")
print(sorted(a))
print(r == a, n == a)
print(r['Expiry (UTC)'] == a['Expiry (UTC)'] == n['Expiry (UTC)'])
print(r['Expiry, earlier event'] == a['Expiry, earlier event'] == n['Expiry, earlier event'])
print([c['Expiry (UTC)'].count('2027-03-06') for c in (a, r, n)])
PY
```

```
['Expiry (UTC)', 'Expiry, earlier event', 'Owner', 'Reopen trigger', 'Residual scope', 'Subject']
True True
True
True
[0, 0, 0]
```

The last line is the property that makes the arithmetic below work: the
re-issued expiry cell quotes no ceiling occurrence in any of the three carriers.

The re-issued instant itself appears once in each carrier, and the ceiling
count is measured:

```
grep -c '2027-02-06T00:00:00Z' spec/acpgen_and_monitor.spec \
    docs/releases/v2.3.0.md docs/tasks/acpgen-v2.3.0-closure.md   → 1, 1, 1
grep -c '2027-03-06T00:00:00Z' spec/acpgen_and_monitor.spec \
    docs/releases/v2.3.0.md docs/tasks/acpgen-v2.3.0-closure.md   → 1, 4, 5
```

This is plan §7.1's own arithmetic, and it now holds: the ceiling occurrences
fall from `2` to `1` in the authority and from `5` to `4` and `6` to `5` in the
two documents, exactly as §7.1 predicted, because the re-issued cell names the
ceiling by reference instead of quoting it. Both carriers keep enough
occurrences for `tests/test_release_docs.py`'s **`>= 2`** assertion, and no
citation was lost.

**The tests:**

```
cd tests && ../.venv/Scripts/python.exe -B -m unittest \
    test_spec_truthup test_release_docs test_spec_authority test_spec_blob_pin
Ran 102 tests in 0.244s
OK

cd tests && ../.venv/Scripts/python.exe -B -m unittest test_spec_blob_pin
Ran 26 tests in 0.077s
OK
```

`AC-30`'s discriminator is the summary line, not a count: exactly `OK`. Before
`C2` re-pointed the constants, the same module read `Ran 26 tests … FAILED
(failures=1)` with `'2df8299c…27dd' != 'ce646b64…8b00' : the authority's blob
moved: re-pin it, or restore it` — the pin refusing the truth — and an
unreachable `PINNED_COMMIT` would instead print `OK (skipped=1)`, which the
exact-`OK` assertion also reddens. Both wrong readings are excluded by the run
above.

The whole suite, on the same tree:

```
cd tests && ../.venv/Scripts/python.exe -B -m unittest discover -s . -t .
Ran 1439 tests in 71.748s
OK (skipped=11)
```

Green with `C2` in place: the pin's constants name `C1`'s blob, so no module
refuses `C1`'s six files.

**Re-measured at this follow-up's tree** — `fec84a2` plus the one appended test,
which is the tree `262da8a` now carries — and nothing else. The runner and the
interpreter are unchanged.

```
cd tests && ../.venv/Scripts/python.exe -B -m unittest test_spec_truthup
Ran 51 tests in 0.083s
OK
# 50 before this attempt's one added test

cd tests && ../.venv/Scripts/python.exe -B -m unittest test_spec_blob_pin
Ran 26 tests in 0.082s
OK
# AC-30: the summary line, exactly OK, no skip

cd tests && ../.venv/Scripts/python.exe -B -m unittest \
    test_spec_truthup test_release_docs test_spec_authority test_acpgen_packaging
Ran 119 tests in 2.324s
OK

cd tests && ../.venv/Scripts/python.exe -B -m unittest discover -s . -p "test_*.py" -t .
Ran 1440 tests in 67.846s
OK (skipped=11)
```

The governance run above reads `test_acpgen_packaging` in place of the earlier
run's `test_spec_blob_pin`, which the preceding block reports on its own; that
substitution is why the total reads `119` and not `102`. The full suite reads
`1440` against `1439` because exactly one test was added to it. The
specification gate's readings are unchanged from the landing: the authority is
pinned at `2df8299c…` / `3304` in `tests/test_spec_blob_pin.py`, and this
follow-up writes no byte under `spec/`.

**Independent verification by the `tester` seat, at `bbb494c`.** The `tester`
re-ran every command on that tree instead of reading the values above, and the
verdicts below are its own.

| Row or claim | Result | What the independent re-run read |
| --- | --- | --- |
| `AC-21` | **Partial** | the `R-A-15` item, the `### 11.3` heading and the region's `Reopen trigger` row read `1 / 1 / 1` and match the row; the fourth, the line-anchored `^\*\*DEV environment` count, reads `1` against the row's `0` with `1` at `1aaa4e2` as its control, so that pattern does not discriminate. The landing's own discriminator was re-measured on both sides: the retired self-quoting `*Check:*` line reads `1` at `1aaa4e2` (line 20) and `0` at the tip |
| `AC-29` | **Pass** | one field-table header, one `Acceptance check` row, zero `CR-nn` items, zero `Residual scope` rows, zero `Expiry, earlier event` rows, zero `DEV-WEB-` identifiers, and the landed six field names. The row literal still says `Classification` where the landed register says `Acceptance check`, which is the same owed revision (plan §8.1, sections 5 and 8) |
| `AC-30` | **Pass** | the pin module reports `Ran 26` with the summary line exactly `OK`, and `PINNED_COMMIT`, `AUTHORITY_SHA256` and `AUTHORITY_LINE_COUNT` equal the blob at `a0354c3` and the on-disk file |
| the appended test | **discriminates** | the `tester` mutated a **copy** of the authority text in memory only — a doubled clause, a re-planted check line and a replaced pointer each redden it with the expected assertion message — and modified no repository file: `git status` empty after the run and the file still hashes `2df8299c…27dd` |
| the suite at the tip | **Pass** | `Ran 1440`, `OK (skipped=11)`, the eleven skips all `achat` terminal, permission and platform cases and none in a spec, pin or release module; the four governance modules `Ran 119`, `OK` |
| the file set | **Pass** | none of the three follow-up commits (`262da8a`, `7512a59`, `bbb494c`) writes a byte under `spec/` or to `tests/test_spec_blob_pin.py`, and the authority is **one object** at `a0354c3`, `e72aa40`, `341334d`, `262da8a`, `7512a59` and `bbb494c` (`2df8299c…27dd` / `3304` at each) |

Three gaps the verification states plainly are recorded as limitations in
section 8.

**The specification gate and the verdict.** The write touches the authority's
security clause set, so the blob this landing produces is a new blob, and the
`spec_specialist` re-runs the specification gate there before the next landing.
The ITSO verdict is **owed** at that blob: no verdict is in force for it, none
is claimed here, and this document reports no security state of its own. That is
also why the release document's `Security status` cell is corrected in this
landing instead of at `I8` (section 8).

## 6. The re-pin record

In the form `AGENTS.md`, "Specification custodianship and the blob pin", asks
for: `git rev-parse HEAD`, the sha256 and the line count of the authority before
and after the write, and whether the blob differs from the previous pin.

| | Pre-write | Post-write (`C1`) |
| --- | --- | --- |
| `git rev-parse HEAD` | `2698d68d6f93334ecd4441d92a1b725dc8b00736` | `a0354c3e7b2042efe30a789ce2f35d8c405ae6fa` |
| sha256 | `ce646b642fa8ce10dbdc750cffcd433bfd55bc19610f38421c2082ace21c8b00` | `2df8299c6e7de436aaf2ddd41203d0826e6f9564e8c9a5198dff48daa55c27dd` |
| line count | `3298` | `3304` |
| blob differs from the previous pin | **no** — it *was* the previous pin | **yes** |

**The pre-write pair equals the blob the pin named.** `PINNED_COMMIT` was
`7ff8e799a248667bd0e67948b0a3c57bd7647c7b` — the `L2` landing of the v2.3.0
release cut — with `AUTHORITY_SHA256` = `ce646b64…` and
`AUTHORITY_LINE_COUNT` = `3298`, and the authority on disk carried the same
bytes, so the tree started green and the blob moved only with this write.

**The post-write pair is `C1`'s blob, and the pin now names it:**

```
git show a0354c3e7b2042efe30a789ce2f35d8c405ae6fa:spec/acpgen_and_monitor.spec | sha256sum
2df8299c6e7de436aaf2ddd41203d0826e6f9564e8c9a5198dff48daa55c27dd  -
git show a0354c3e7b2042efe30a789ce2f35d8c405ae6fa:spec/acpgen_and_monitor.spec | wc -l
3304
sha256sum spec/acpgen_and_monitor.spec
2df8299c6e7de436aaf2ddd41203d0826e6f9564e8c9a5198dff48daa55c27dd  spec/acpgen_and_monitor.spec
wc -l spec/acpgen_and_monitor.spec
3304
```

The committed blob and the on-disk blob are the same pair, so `C2`'s constants
describe the file the tree carries and not a copy of it. The diff against the
pre-write blob is 8 insertions and 2 deletions: six net lines, from two
substituted `SE-2` cells and hunk C's `### 11.4` heading with its three-line
sentence.

**`C2` re-points the three constants and leaves the rest alone.** In
`tests/test_spec_blob_pin.py`, `PINNED_COMMIT` becomes `C1`'s full SHA
`a0354c3e…`, `AUTHORITY_SHA256` becomes `2df8299c…` and
`AUTHORITY_LINE_COUNT` becomes `3304`; `MONITORING_SHA256` stays
`8140ed222cdf453e8f0a4f87edac0912b9523e9faec179152a6be444231c18ac` and
`MONITORING_LINE_COUNT` stays `127`, because this landing changes neither that
file nor that constant. The module's provenance comment names this increment and
this note as the move's record. The split into two commits is structural: **a
commit cannot carry its own SHA**, so the constants can only be written after
`C1` exists.

**The proof is the summary line, exactly `OK`:**

```
cd tests && ../.venv/Scripts/python.exe -B -m unittest test_spec_blob_pin
Ran 26 tests in 0.077s
OK
```

An unreachable `PINNED_COMMIT` reaches `skipTest` and prints `OK (skipped=1)`,
and the exact-`OK` assertion reddens on it; a byte flip reddens the equalities
themselves. Neither escape hatch is open here, and the four governance modules
read `Ran 102 tests … OK` together (section 5).

**The branch advanced twice while the landing was in progress, and the authority
blob did not move with either.** The pre-write measurement above was taken at
`2698d68…`; the tip then advanced to `4c5eaf9` (a `docs(design)` landing) and
again to `bf2a923` (a release-cut landing), and `C1` was committed on
`bf2a923…` with a compare-and-swap, so no concurrent commit was lost. The
authority's blob is the pre-write pair at all three tips:

```
for rev in 2698d68 4c5eaf9 bf2a923; do
  git show $rev:spec/acpgen_and_monitor.spec | sha256sum; done
ce646b642fa8ce10dbdc750cffcd433bfd55bc19610f38421c2082ace21c8b00  -   (× 3)
git show bf2a923:spec/acpgen_and_monitor.spec | wc -l
3298
```

`bf2a923` also withdrew `spec/orchestrator_gui.spec` from `spec/`: the file is
absent from the worktree and absent from `C1`'s tree (`git cat-file -e
a0354c3:spec/orchestrator_gui.spec` fails), and it is the only `spec/` file the
two intervening landings removed. The pin's `MONITORING_*` pair is unchanged by
it, so `C2` moves the authority's three constants and nothing else.

**This section was completed after `C1` was committed.** The note is one of
`C1`'s six paths and `C1` carries it at 447 lines; the text above was written
once `C1`'s hash and blob existed, which is the only way a commit's own record
can be complete. Editing this file changes no byte of the authority:
`sha256sum spec/acpgen_and_monitor.spec` still reads
`2df8299c6e7de436aaf2ddd41203d0826e6f9564e8c9a5198dff48daa55c27dd` / `3304`, so
`C2`'s constants remain true of the tree this note travels with.

## 7. The `SE` block, limb by limb

**(a) The release version does not move.**
`delivery.spec_release('.')` → `'v2.3.0'`. `C1` writes no `Version` row, adds
no `v2.4.0`, and leaves exactly one file under `spec/` able to answer the
version question.

**(b) `SE-2`'s limb (b) fires at this write, and the `itso` owns that ruling.**
The nine enumerated security locators of `tests/test_spec_blob_pin.py` are
unchanged by this write: the module is not in `C1`'s file set (`git diff
--name-only` does not list it; `C2` re-points constants only and adds no
locator), and the items the re-keyed limb (b) names are still three —

```
grep -cE '^\*\*R-A-1[234] \(' spec/acpgen_and_monitor.spec   → 3
```

The reading applied, stated in writing with the deciding role named: the
**`itso`** rules that `SE-2`'s earlier-event limb (b) **fires at this write**,
because the write touches the authority **file**
`spec/acpgen_and_monitor.spec`'s security clause set, and that the same write
**consumes** the event it fires — which is why `SE-2` is re-issued *in* the
landing that fires it rather than after it. A re-issue that arrived one landing
later would be born expired, and the cell that says so is the one this landing
writes ("The landing that writes this cell is consumed by it").

**(c) No bypass, and no reservation standing in for an acceptance.** No rule-8
bypass was taken anywhere in this landing, and no reservation in the run state
stands in for an acceptance. `SE-1` is untouched here: its two rows in the three
carriers are byte-unchanged, and it is re-keyed at `I8` on its `Version`-move
event only, with its instant unchanged at `2027-03-06T00:00:00Z`.

### 7.1 The independent ITSO review of this landing

**Verdict: NOT BLOCKING on this increment's decisions.** The `AC-21` decision —
keep the landed clause and amend our row to it — is the safety-correct one:
reverting the other request's landed clause would have been the unsafe option,
and the review states that it would withhold approval for such a landing,
because [the release-cut plan](../plans/acpgen-v2.3.0-release-cut-plan.md)
line 240 forbids deleting the DEV clause, the clause being what the accepted
risk `SE-2`'s Subject and its reopen trigger rest on.

**`SE-2`'s limb (b) fires on no limb of this landing.** The limb is scoped to a
write under the authority file that touches `R-A-12`, `R-A-13`, `R-A-14` or that
file's security clause set; this follow-up writes nothing under `spec/`, so none
of the three is touched and the clause set is not either. Limbs (a) and (c) are
not met either: `delivery.spec_release('.')` → `'v2.3.0'` (limb (a) above) and
no bypass was taken with no reservation recorded (limb (c) above). `SE-2`
therefore **stays in force at that blob**. One consequence the review records
for the future: the term "security clause set" occurs **once** in the authority
(`grep -c 'security clause set'` → `1`, in `SE-2`'s own earlier-event cell) and
is **defined nowhere**, so the ITSO rules **fail-closed** — any *future* write
under `spec/acpgen_and_monitor.spec` is to be treated as firing limb (b), and
must re-issue `SE-2` in that same landing.

**Four findings carried by the owed plan revision** — the same revision that
carries `AC-21`'s row amendment (sections 5 and 8):

| Finding | One-line condition it carries |
| --- | --- |
| `ITSO-I0B-02` | a closed definition of the **security clause set** is owed, because the term has no definition site in the authority today (it occurs once, at `1083`) |
| `ITSO-I0B-03` | the owed revision must carry hunk A's security floor into the authority: a CISA KEV entry and a Critical finding are never consignable, a High finding reported after the DEV verdict reopens the release, a `CR-nn` row is void without the ITSO verdict identifier and the blob it was issued at, and no item outlives its expiry — measured today, `CISA`, `KEV`, `Critical finding`, `High finding` and `revert to blocking` each occur `0` times in the authority |
| `ITSO-I0B-04` | `R-A-15`'s empty-state sentence reads `0` under a one-line search: the sentence is present at `1116`–`1117` but wraps across the line break, so the record is the wrapped text and not a sentence a gate can count; folded into `ITSO-I0B-03` |
| `ITSO-I0B-05` | setuptools `CVE-2026-145817` stays visible until the build backend resolves above `84.2.1`; `pyproject.toml` selects packages by include patterns only (`[tool.setuptools.packages.find] include = ["acpgen*", "achat*"]`), so the review documents the exposure **non-exploitable** |

**`ITSO-I0B-06` — the verdict owed at the blob is still owed.** No security
verdict is in force at blob `2df8299c…27dd` / `3304`, and the ITSO re-issue is
owed at that blob before the next landing; this note claims no security state of
its own (section 5).

## 8. Known limitations and reopen conditions

- **The release document's security row is corrected here, not at `I8`.** The
  verdict recorded in `docs/releases/v2.3.0.md` binds the blob it was issued at,
  and no other; this write changes that blob's security clause set, so leaving
  the row alone until `I8` would leave a published document certifying a verdict
  that is no longer in force, and `I8` would be editing unreachable history. The
  appended sentence says the verdict is void at every later blob and that no
  security verdict is in force for the text this tree carries until the `itso`
  re-issues one at that blob.
- **No test reads that cell.** `tests/test_release_docs.py` asserts the
  document's accepted risks and its `SE-1` quote, never the `Security status`
  cell, so its correctness is carried by this note and by review, not by a
  predicate. It reopens on any test that starts reading the cell, and on any
  later write to that row — which owes the same review.
- **The truthup assertions assert text, not meaning.** They pin the heading, the
  six field names and the emptiness of the register region. A register that
  says something wrong in the right six fields is green, so `AC-29` is a
  structural check only.
- **The register stays empty, so `AC-29`'s `Evidence` claim is one definition
  row and zero cells.** The `| Evidence |` row exists once as the register's own
  field definition; the region carries zero `CR-nn` item rows, so zero item
  `Evidence` cells, and no `Residual scope` and no `Expiry, earlier event` row.
  A landing that consigns a recommendation writes the first item row, and the
  cell count moves then.
- **Hunk A's retirement count is carried as an owed plan revision, not as a
  green element.** Section 5 states the resolution in full: the landed clause
  stays exactly once and carries the `§11.3` pointer, the retired self-quoting
  `*Check:*` line reads `0` and is the live discriminator, and both counts redden
  on a planting through
  `tests/test_spec_truthup.py::PostImplementationRegisterTests.test_the_retired_clause_survives_only_as_the_register_pointer`.
  Row `AC-21` of plan §8.1 still asks for `0` on the front-matter count, so
  **the amendment of that row is owed to the next plan revision** — the
  retirement count at `1` with the pointer asserted, the retired check line at
  `0` kept as the live discriminator. The same revision also owes the
  independent review's findings `ITSO-I0B-02`…`ITSO-I0B-05` (section 7.1). The
  element reopens on any operator decision that retires the clause, any plan
  revision that amends `AC-21`, or any landing that re-points the clause.
- **Three gaps the independent verification states plainly** (section 5). None
  of them reddens an acceptance row; each is owed or carried by review:
  - (i) **The verdicts owed at the blob are not verified.** The ITSO redaction
    review and the specification-gate verdict owed at `2df8299c…27dd` / `3304`
    are reached by no acceptance row and remain **owed** (section 7.1,
    `ITSO-I0B-06`).
  - (ii) **Nothing reads the `Security status` void sentence.** No test reads
    that cell — the limitation stated above — so its correctness rests on this
    note and on review.
  - (iii) **One plan-prose divergence stands measured.** The ceiling occurrences
    fall from `5` to `4` in [docs/releases/v2.3.0.md](../releases/v2.3.0.md)
    but stay `5` in
    [docs/tasks/acpgen-v2.3.0-closure.md](acpgen-v2.3.0-closure.md), where plan
    §7.1 says "each document" (section 4); nothing reddens because
    `tests/test_release_docs.py` requires at least **two**.
- **The three carriers are equal only as long as they are edited together.**
  Two of the three are documentation and one is normative text owned by another
  role; a later landing that touches one cell and not the other two reddens
  `tests/test_release_docs.py`, which is the intended behaviour and the reason
  the landing was never split.
- **Two lead paragraphs still read "the ceiling is byte-identical".** The 6.1
  lead paragraph of the release document and the sentence closing 12.1 of the
  closure note were not in this landing's edited line set, and after the
  correction the re-issued expiry cell names the ceiling by reference while
  `SE-1`'s rows carry the literal byte-identically: the sentence now describes
  `SE-1`'s rows and not `SE-2`'s cell. Reopen on any landing that rewrites
  either paragraph, which owes the same three-carrier review.
- **The specification gate covers three `.spec` files, not the five the plan's
  table lists.** Plan §8.3's gate table names five documents —
  `spec/acpgen_and_monitor.spec`, `spec/monitoring.spec`, `spec/achat-web.spec`,
  `spec/orchestrator_gui.spec` and `spec/achat-web-cli.spec` — and one of them
  no longer exists in the tree: `spec/orchestrator_gui.spec` was withdrawn at
  `bf2a923`, and is absent from the worktree and from `C1`'s tree. A second,
  `spec/achat-web.spec`, does not exist until `I1`. So the gate the
  `spec_specialist` re-runs at the new blob reads
  `ls -1 spec/*.spec` → `3`: `spec/achat-web-cli.spec`,
  `spec/acpgen_and_monitor.spec`, `spec/monitoring.spec`. The withdrawal is
  another request's decision, recorded in
  [docs/tasks/acpgen-v2.3.0-release-cut.md](acpgen-v2.3.0-release-cut.md); this
  note records only what the tree shows and moves no gate row.

## 9. Register rows this landing closes

| Row | Kind | Closed by | Evidence |
| --- | --- | --- | --- |
| `REG-14` of [docs/plans/achat-web-cli-intake.md](../plans/achat-web-cli-intake.md) | bypassed-finding | the operator's two answers in section 2: the landed six-field register stands and the acceptance row is amended to it; `SE-2` is substituted to `2027-02-06T00:00:00Z`, 28 days earlier than the landed instant; and, under the same answer (i), the landed front-matter clause stands as the register's pointer with `AC-21`'s retirement element carried as an owed plan revision | sections 2 and 5 of this note; `grep -c '2027-02-06T00:00:00Z'` → `1, 1, 1`; the cell-by-cell equality above; and the `AC-21` landed-shape test with its two planted controls, `grep -c '^\*\*DEV environment'` → `1` against the retired `*Check:*` line at `0` |

`REG-14` is the routing decision the collision raised, and this landing is its
answer and its closure. **No other `REG-nn` row moves**: the register's other
thirteen rows keep their kind, owner and reopen condition, and none of them
cites this landing as its carrier. Row `AC-21` of plan §8.1 is an acceptance
row, not a `REG-nn` row, so its amendment neither opens nor closes a register
row: it is owed to the next plan revision and tracked in sections 5 and 8.
