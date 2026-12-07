# `I0a` — the intake artefact and its register seed

Plan: [docs/plans/achat-web-cli-plan.md](../plans/achat-web-cli-plan.md) revision
v7, increment `I0a` of §4 and the row `AC-33` of §8.1. Request:
[spec/achat-web-cli.spec](../../old_spec/achat-web-cli.spec), 186 lines, French,
sha256 `64d175dc…`, **GRANTED as request scope only** and byte-unchanged.
Artefact: [docs/plans/achat-web-cli-intake.md](../plans/achat-web-cli-intake.md).
Contributions that write the rules this increment lands:
[docs/plans/achat-web-cli-contributions.md](../plans/achat-web-cli-contributions.md)
`AW-R-28`, `AW-R-41`, `DOC-07`, `DOC-18`, `DOC-24`, `DOC-25`, `DOC-30`.

**Run phase:** `dev`, the declared default of `runs.phase` in
`orchestration/state.py`, with its provenance in the `runs.phase_source` column
of the run row. This note does not query that row — the orchestration console
owns it — so the cell reads the declared default and is not a measured value.

Host for every measurement below: **win64, CPython 3.14.7**
(`3.14.7 (tags/v3.14.7:823f032, Aug  5 2026, 10:51:32) [MSC v.1944 64 bit
(AMD64)]`, `Windows-11-10.0.26300-SP0`), repository
`.venv/Scripts/python.exe`. The change is documentation only: no module, no
test, no specification file is touched by this landing.

## 1. What landed

One new artefact, [docs/plans/achat-web-cli-intake.md](../plans/achat-web-cli-intake.md),
holding the four things `AC-33` asks of it:

1. **The framing** — the deliverable type, the affected components and the
   governing specification, with the two blob citations the plan carries.
2. **Eleven questions**, `Q-01`…`Q-11`, one per settled answer of plan §2,
   each with its numbered options and the answer taken. Seven are approval acts
   or choices the operator made; four were resolved by rule 1 or rule 2 before
   being posed, and the artefact says so rather than presenting them as
   choices.
3. **The register seed**, `REG-01`…`REG-14`, eight cells each, with the
   selection rule stated: one row per settled answer (`OD-1`…`OD-11`) plus one
   per finding the plan carries rather than repairs (`D-57`, `D-106`,
   `D-119`). Every row's run-state cell reads `no-run-row (SE-2 residual 3)`,
   because this request has no `runs` row and a register never cites a row that
   does not exist.
4. **The four deviation rows** of the intake table: `DEV-WEB-1`, `DEV-WEB-2`
   and `DEV-WEB-3` narrowing a request clause with `Expiry: none`, and
   `DEV-WEB-4` departing from `AGENTS.md`'s planning section with
   `class: process`. Each row carries its authority, its owner, its class and a
   reopen condition, and every cell is non-empty.

The `DEV-WEB-1` deviation cell carries the plan's authoritative sentence
verbatim, `BLK-WEB-PAY` named in the same sentence, so the four carriers of
plan §3 can restate one text rather than four paraphrases. The analyst's
closure closes the requirement dimension in the same file.

## 2. How to inspect it

```bash
cd /mnt/c/DEV/AcpGenerator
sed -n '1,40p'   docs/plans/achat-web-cli-intake.md    # framing
grep -n '^### Q-' docs/plans/achat-web-cli-intake.md   # the eleven questions
sed -n '160,215p' docs/plans/achat-web-cli-intake.md   # register seed, deviations
sed -n '213,225p' docs/plans/achat-web-cli-intake.md   # the analyst's closure
```

Expected: eleven `### Q-` headings, fourteen `REG-nn` rows of eight cells, four
`DEV-WEB-n` rows, and exactly one occurrence of the closure phrase.

## 3. Verification evidence (`AC-33`)

Run from the repository root, on the working tree that carries this note. Each
line is the invocation the plan's row describes; the value after `→` is what it
printed here.

- The artefact exists:
  `test -f docs/plans/achat-web-cli-intake.md` → exit `0`.
- Every question carries numbered options and an answer, and the register is
  seeded:
  `grep -c '^### Q-' docs/plans/achat-web-cli-intake.md` → `11`, and
  `grep -cE '^\| .REG-[0-9][0-9].' docs/plans/achat-web-cli-intake.md`
  → `14` distinct `REG-01`...`REG-14`.
- Each register row carries the eight declared cells:

  ```
  awk -F'|' '/^\| `REG-[0-9][0-9]`/{if (NF!=10) n++} END{print n+0}' \
      docs/plans/achat-web-cli-intake.md
  → 0
  ```
- The deviation table holds four rows, and none of the cells of any of them is
  empty:
  `grep -cE '^\| .DEV-WEB-[0-9].' docs/plans/achat-web-cli-intake.md`
  → `4`, and the blank-cell count over those four rows → `0`.
- The three request deviations carry `Expiry: none`:
  `grep -E '^\| `DEV-WEB-[1-3]`' docs/plans/achat-web-cli-intake.md |
  grep -c '| `none` |'` → `3`.
- The fourth row is filed as a process deviation:
  `grep -c 'class: process' docs/plans/achat-web-cli-intake.md` → `2`, the
  deviation cell and the legend sentence that declares the class vocabulary;
  the row itself carries the cell, and no other row does.
- The analyst's closure is recorded, once:
  `grep -c 'no open question' docs/plans/achat-web-cli-intake.md` → `1`.
- No answer is presented as open:
  `grep -c '\*\*open\*\*' ...` → `0` and
  `grep -c 'only these three' ...` → `0`.
- The request is byte-unchanged:
  `git diff --quiet 1aaa4e2 -- spec/achat-web-cli.spec` → exit `0`.

**The tree this lands on moved while the increment was written.** The parent is
`7ff8e79` (`spec: pin the mask norm, key the recommendation register, re-issue
SE-2 - the single spec/ write`), the other request's landing that occupies the
authority region this work's `C1` was specified to create. Its own commit
message declares the suite it produces: `Ran 1430 tests, FAILED (failures=1,
skipped=11)`, that one failure being the pin refusing a commit that cannot name
itself. With that thread's re-pin of `tests/test_spec_blob_pin.py` present in
the working tree, the same commands read:

```
cd tests && ../.venv/Scripts/python.exe -B -m unittest discover -s . -t .
Ran 1430 tests in 62.202s
OK (skipped=11)

cd tests && ../.venv/Scripts/python.exe -B -m unittest \
  test_spec_truthup test_spec_blob_pin test_release_docs test_spec_authority
Ran 96 tests in 0.226s
OK
```

A clean extraction of `c3723b3`, the parent this artefact was drafted on, reads
`Ran 1428 tests … OK (skipped=15)` over the whole suite and `Ran 94 tests …
OK (skipped=3)` over those four modules. No test, no module and no
specification file is in this landing, so none of those counts moves with it.

## 4. Blob-pin state

Measured at `7ff8e79`, `git rev-parse HEAD` → `7ff8e799a248667bd0e67948b0a3c57bd7647c7b`:

```
git show HEAD:spec/acpgen_and_monitor.spec | sha256sum   # ce646b642fa8ce10…1c8b00
git show HEAD:spec/acpgen_and_monitor.spec | wc -l       # 3298
sha256sum spec/acpgen_and_monitor.spec                   # the same pair on disk
```

This increment writes **nothing** under `spec/`, so it owes no re-pin and moves
no pinned constant; the committed blob and the working-tree blob agree, which is
why the four governance modules are green above. The pair this note quotes is
the pair the other request's landing produced, and it is quoted as a
measurement, never as this work's own write.

## 5. Known limitations

- **The intake artefact lands after the plan it records.** `AW-R-28` asks for
  the intake record before any specification or plan artefact. The clarification
  loop of this request ran inside the plan step (contributions `§34`–`§44`), so
  this file is the durable carrier of answers already taken, and §6 of the
  artefact states the departure instead of claiming the ordering.
- **The option lists are reconstructed from the record.** Where the plan and the
  contributions name the alternatives offered, they are reproduced; where they
  name only the answer, the list carries that answer and the free-text option.
  No operator quotation is invented, and each answer cites the paragraph that
  records it.
- **The register rows are seeded, not measured.** Their run-state cell reads
  `no-run-row (SE-2 residual 3)` because this request has no `runs` row; a later
  carrier must restate the rows unchanged rather than invent a row id.
- **The permitted sentence of plan §7.7 does not appear in this artefact yet.**
  `AC-27` measures it over five carriers at `I8`; writing a nine-clause claim of
  the shipped behaviour now would assert a capability that no increment has
  landed.
- **`I0b` and everything after it are blocked by a landed conflict, not by an
  empty region.** The other request committed `R-A-15` and `### 11.3` at
  `7ff8e79`, so `C1` is the value substitution and verification plan §10.4(g)
  already specifies rather than the creation of a duplicate clause — but the two
  requests disagree on two values. Its register's six fields are `Subject`,
  `Owner`, `Acceptance check`, `Expiry (UTC)`, `Reopen trigger` and `Evidence`,
  while `AC-29` declares `Classification` in that set and no `Acceptance check`
  row; and it re-issued `SE-2` at `2027-03-06T00:00:00Z`, where `OD-9`, `D-80`
  and `D-99` require `2027-02-06T00:00:00Z`. Satisfying `AC-29` therefore means
  rewriting another request's just-landed normative text, and the two field sets
  cannot both stand. Plan §10.4(g) and `D-119` reserve that decision to the
  operator, and `tests/test_spec_blob_pin.py` — `C2`'s carrier — is held by that
  thread in this shared worktree at the same time. `C1` is one landing of six
  files with two writers and cannot be split (`D-80`), so no part of it lands
  here. The conflict is `REG-14`.
- **No test module is created by this increment.** `AC-33`'s evidence is the
  scan set above; naming a module that no landing creates is what `D-106`
  forbids, and the developer owns `tests/test_web_*.py`.
