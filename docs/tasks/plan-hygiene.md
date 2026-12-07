# Plan hygiene and governance record (T0)

Plan: [docs/plans/acpgen-and-monitor-plan.md](../plans/acpgen-and-monitor-plan.md)
revision v7, tasks `T0` and `T1a`. Authority:
[spec/acpgen_and_monitor.spec](../../old_spec/acpgen_and_monitor.spec),
`authority@c688a1b4` = 2667 lines (measurement M1). Owner of this note: the
Documentalist, as `T0`'s single writer.

This note records bookkeeping only. It changes no code, no specification text and
no published statement. Every figure below is either **measured** (the command
and the host are given with it) or labelled `claimed by <role>`.

Host for every measurement: win64, CPython 3.14.7 (MSC v.1944 64-bit,
Windows-11-10.0.26300-SP0), repository `/mnt/c/DEV/AcpGenerator`, branch
`task/acpgen-v2.3.0`, `HEAD` `e26062a` before this task's edits, and a clean
`git status --porcelain` apart from this task's own files (measurement M9). `git`
plumbing measurements (`git show`, `git cat-file`, `sha256sum`, `wc -l`,
`git ls-files`) are host-independent and are labelled as such.

## 1. What changed

| File | Change |
| --- | --- |
| [AGENTS.md](../../AGENTS.md) | `spec_specialist` registered in the role table (with a link to `agents/spec_specialist.md`) and named in the seven-role planning list, which becomes eight; the gatekeeping dimension list gains "specification"; new subsection "Specification custodianship and the blob pin" carrying the Part C owner line, the standing blob-pin rule and the re-pin procedure |
| [docs/team-workflow.md](../team-workflow.md) | `spec_specialist` added to the canonical-model name list and to the role-gatekeeping table; the bullet that cited `tests/test_orchestration.py` now cites tracked files and states what actually enforces the rule |
| [docs/plans/acpgen2-plan.md](../plans/acpgen2-plan.md) | withdrawal notice naming `docs/plans/acpgen-and-monitor-plan.md` (OD-15); the file is kept, nothing in it is rewritten |
| this note | T0 record: registration, ownership, blob pin, withdrawals, the enumerated `IT-` set, the accepted risk |
| [docs/tasks/absorbed-commit-a116679.md](absorbed-commit-a116679.md) | the absorbed-commit record: SHA, dates, stat, numstat, spec blob before/after, suite command and host, the 12 skip ids and their reasons, the verdict, what was not verified |

No file was created outside this list and no file outside this list was edited
except by `T1a`, which records its own changes in
[docs/tasks/spec-authority.md](spec-authority.md).

## 2. Registration of `spec_specialist` (OD-10)

Four sites, and the counts are asserted:

| Site | Measurement | Result |
| --- | --- | --- |
| `AGENTS.md` role table, one row linking `agents/spec_specialist.md` | `grep -c spec_specialist AGENTS.md` (M2) | **2** lines |
| `AGENTS.md` planning list of reviewer roles | same command, same output | the second line: the list now reads `analyst`, `architect`, `spec_specialist`, `dba_dwh_specialist`, `itso`, `developer`, `tester`, `documentalist` |
| `docs/team-workflow.md` canonical-model name list | `grep -c spec_specialist docs/team-workflow.md` (M3) | **2** lines |
| `docs/team-workflow.md` role-gatekeeping table | same command, same output | the second line: the role is linked to `agents/spec_specialist.md` and is the gatekeeper for `Specification quality` |

`agents/spec_specialist.md` exists and is tracked: `git ls-files agents/` lists
10 profiles (M4), and `git ls-files agents/ | grep -c spec_specialist.md` → 1.
Before this task the counts were 0 and 0, which is why the plan called the
verdicts of the phase "issued by an **unregistered role**": that sentence is
about the phase that produced revision v7, and registering the role now does not
retroactively authorise any verdict taken before it.

**The dead citation.** The replaced bullet claimed the canonical model was
"enforced by `tests/test_orchestration.py`
(`test_shared_roles_have_no_provider_specific_copies`)". That module does not
exist: `git ls-files tests | grep -c 'test_orchestration.py$'` → **0** (M5), and
`grep -rn test_shared_roles_have_no_provider_specific_copies tests/` → no match
(M6). It also cited a test name carried by no module in the tree. The bullet now
names two tracked files, `AGENTS.md` and the canonical list itself, says the rule
is enforced by review, and says plainly that **no test asserts it today** — that
is the true statement, and it is the one a reader can check.

## 3. Part C ownership (OD-10)

The `achat` monitoring component, Part C of the authority, has one accountable
owner: the **developer**, accountable for its content and for the agreement
between that content and the code. The **ITSO** is the redaction reviewer for
its security clauses. Neither role settles a clause of the other's dimension
without the other's review. The line lives in `AGENTS.md`, "Specification
custodianship and the blob pin", so it is read by every agent at session start.

## 4. The standing blob-pin rule and the re-pin procedure

Recorded in `AGENTS.md` in the same subsection:

- **Rule.** A specification verdict binds to a **blob**, not to a commit, a
  branch or a worktree. A write that touches the security clause set of the
  authority **voids the ITSO verdict** until that set is re-reviewed at the new
  blob; no earlier verdict, review result or acceptance check carries over.
- **Procedure.** Before and after any write under `spec/`, the writer records
  `git rev-parse HEAD`, the sha256 and the line count of
  `spec/acpgen_and_monitor.spec` (`sha256sum` over
  `git show <rev>:spec/acpgen_and_monitor.spec`, `wc -l` over the same text),
  and whether the blob differs from the previous pin. When it differs, the gate
  is re-run and its verdict re-issued at the new blob before the next landing,
  and citations in flight are re-anchored by heading, never by line.

`T0` writes no specification text, so it re-pins nothing; the pin it hands on is
`authority@c688a1b4` = 2667 lines at `HEAD` (M1). `T1a` is the first task to
move it and records the before/after pins in its own note.

## 5. The withdrawal notice (OD-15)

`docs/plans/acpgen2-plan.md` opens with a blockquote withdrawal notice that names
`docs/plans/acpgen-and-monitor-plan.md` as the governing plan, states that the
acpgen2 direction is out of scope there, that no task of that document is
authorised, and that nothing in it may be cited as an approved decision, an
acceptance check or an evidence record. The file is **not** deleted: it stays as
history with its statements unrewritten, per `AGENTS.md`'s rule against deleting
what the agent did not create and the plan's own "recorded not dropped"
discipline.

## 6. The OD-5 preserve object

`69902f5` restored `spec/acpgen.spec` to the 2489-line merged content and
preserved the 292-line `acpgen2 v1.0.0` text as a committed object. The
preservation is real and addressable without any file on any ref:
`git cat-file -e 32a998d:spec/acpgen.spec` → exit 0 (M7), that blob is **292
lines** with sha256 `789baa78b6bc4747475921d324a92589f1d4f716982e17b2f38459c6bedfb281`
(M8). At `T0`, before `T1a` retired the file, the working tree matched the index
and `HEAD` for that path: both `git show :spec/acpgen.spec` and
`git show HEAD:spec/acpgen.spec`, piped through `sha256sum`, returned
`328bd134a01b3d64e056b4c05b03606eac60057a50e133e6e4ae559e562e291e` (M10). Nothing
is staged (M9). The `git restore --staged` step of OD-5 has
already been executed by that commit; `T0` records it and repeats no git write.

Full detail, per commit, is in
[docs/tasks/absorbed-commit-a116679.md](absorbed-commit-a116679.md).

## 7. The enumerated ITSO condition set — `IT-1` … `IT-11`

The set is enumerated because the numerals did not agree: revision v6 carried
"seven", "nine" and "21 rows" inside one table, and every later total is a
derivation of this list, never a typed number (plan §1.6, §6). Sources are the
plan's §1.3, §5.1 (OD-8), §6, §7 and §8. **No condition is accepted or dropped**
(OD-8: all `ITSO` conditions, no exception), and every row carries its reopen
trigger so that "open" is a state with an exit.

| Id | Source finding | Subject | Owner task | Evidence | Reopen trigger |
| --- | --- | --- | --- | --- | --- |
| `IT-1` | §8 `itso` row: "The numeral contradiction"; §1.6 | The security condition set is enumerated, never counted; every total is a derivation | `T0` (this table), `T9` (`## Condition closure`, one row per condition, row count asserted against the two lists) | this section; the closure table's own count check | any plan, note or release document states a typed total for the condition count |
| `IT-2` | §8 `itso` row: "the `file_mode_ok` coverage correction"; §1.1, §1.6 | `file_mode_ok` lives in `acpgen/config.py:258`, takes `platform` as a parameter, and both branches are asserted **unskipped** on win64 — the POSIX failure is a fixture defect, not a coverage gap for the source-view guard | `T9` (Known limitations); the `developer` when `BLK-POSIX-FIXTURE` reopens | plan §1.1; `acpgen/config.py:258`; `tests/test_acpgen_discovery_live.py::FileModeTests` measured green and unskipped here (M13) | the `BLK-POSIX-FIXTURE` trigger (section 8 below) |
| `IT-3` | §8 `itso` row: "the unasserted at-rest permission control"; §4.14 | `achat/monitoring/state.py` returns `PERMISSIONS_DEGRADED` whenever `os.name == "nt"`, so `PERMISSIONS_ENFORCED` and the mode-`0000` read refusal have no non-skipped assertion on the acceptance host | no task in this plan closes it; fix owner `developer` when reopened, evidence by a second `tester` session, reviewed by `itso` | the four skipped `tests/test_achat_state.py::PermissionTests` ids and the one skipped `tests/test_achat_exitcodes.py::UnreadableStoreTests` id, measured in [the absorbed-commit note](absorbed-commit-a116679.md) section 6 | the first POSIX run at default umask asserting `PERMISSIONS_ENFORCED` |
| `IT-4` | §8 `itso` row: "the `BLK-POSIX-MODE-01/02` duplication" | The existing block codes are **cross-referenced**, never re-declared or duplicated by `BLK-POSIX-FIXTURE` | `T9` (blocked-items table) | `grep -n BLK-POSIX-MODE acpgen/*.py` → 4 lines in 3 modules: `config.py:16`, `config.py:262`, `deploy.py:27`, `log.py:9` (M11) | a second declaration of either code appears |
| `IT-5` | §8 `itso` row: "the display-refusal definition and the `ssh -X` conflict"; §4.8 `T2c` | The display refusal is **defined**: a `:N` unix socket is local; `localhost:N`, `127.0.0.1:N` and `[::1]:N` are forwarded displays that require the grant; any other host is refused; `XAUTHORITY` is grantable only with an explicit display grant; the refusal never echoes the value | `T2c` (with `product_designer` on the copy) | `tests/test_orchestration_sandbox.py`, the set-equality test, and the §19 amendment landing in the same commit | an operator requires a non-loopback display |
| `IT-6` | §8 `itso` row read with OD-17 and §2's scope additions; `team_lead.md` precedence rule 2 | The three display variables are a **run-scoped grant** deleted when the run ends, not a static allowlist entry; the allowlist is handed to the spawn, not merely reported | `T2c` | the set-equality test over `child.keys() == ENV_ALLOWLIST ∪ granted`, granted and ungranted, plus the §19 text | a static allowlist entry for a display variable is proposed again |
| `IT-7` | §8 `itso` row: "the checklist blocked-subject rule"; §4.3 `C13` | No design artifact marks a subject a blocked item denies; every checklist row carries exactly one verdict token; the six blocked WCAG subjects read `blocked (BLK-WEB-RENDER)` | `T10a`, `T10b`, asserted by `tests/test_design_checklist.py` | the verdict-token and blocked-subject assertions with one planted violation each | `BLK-WEB-RENDER` reopened with operator-executed evidence |
| `IT-8` | §8 `itso` row: "the synthetic-data sentence for design artifacts"; §4.12 | Design artifacts, their demo and its expected output are synthetic; the demo touches no `conn.yaml`, no database and no live session, and the sentence saying so is in the artifacts | `T10a`, `T10b` | the committed demo under `docs/design/demo/`, its re-run and the recursive diff against `docs/design/demo/expected` | a demo needs real metadata or a live session |
| `IT-9` | §4.3 `C4` with §1.5's measurement (`views.transcript_text` and `monitor._tail_reset` render records unredacted) | One redaction invariant across reset and delta; the closed key set derived once from the authority; the masked form `key: ***REDACTED***` is norm text; no surface prints a line whose fields `redact()` would change | `T1b-1` (norm text), `T2`/`T2b` (code), `T11` (key-set agreement) | the norm sentence and the code agreeing, with per-shape fixtures and a red-before-green control | any surface prints a line whose fields `redact()` would change |
| `IT-10` | §4.3 `C12`, the reviewed-blob pin the ITSO required under O-2; §8 `itso` row | The security clause set is pinned to a reviewed blob: the authority's sha256 and line count as a declared constant, the enumerated security headings asserted by set equality, the re-pin procedure written down | `T11`, with the procedure in `AGENTS.md` from `T0` (section 4 above) | `tests/test_spec_blob_pin.py`, red on an absent heading and on a stray one | any write under `spec/` — the pin reddens until the set is re-reviewed at the new blob |
| `IT-11` | §8 `itso` row: "OD-9 still outstanding"; §5.2 `CAR-2` | The dependency-advisory consultation (OSV/NVD/GHSA/KEV, with source, feed and timestamp) and a hash-pinned complete lock, executed before the implement boundary | `team_lead` coordinates, `itso` owns the requirement | the advisory record with its source, feed and timestamp; the lock file. `requirements.lock` is 31 commits behind and carries no `oracledb`, `claimed by itso` | the implement boundary; the `v2.3.0` release gate blocks while it is open |

**No condition is closed by `T0`.** `T0` records the set, fixes the registration
that made every verdict unenforceable by construction (section 2), and writes the
blob-pin rule `IT-10` depends on. The remaining rows are work items of the tasks
named in the owner column.

## 8. The ITSO's FAIL record, quoted verbatim

The security verdict is **FAIL** and this note does not soften it. Quoted from
plan §8, `itso` row, verbatim (the row's two verdict sentences):

> **Withholds the security set: FAIL.**

> **Reject, fail-closed.** Accepts the win64 risk only in its own words,
> time-bound, with an expiry; OD-9 still outstanding. No sentence in this plan
> claims its approval

Quoted from plan §7, "Security", verbatim:

> The plan contains no sentence asserting its approval, and the run's security
> verdict remains FAIL.

The precedence that holds the ITSO's reading in place, quoted from plan §7 and §2
verbatim:

> By precedence rule 2 the ITSO's reading stands

> `team_lead.md` precedence rule 2: an ITSO position is never overridden

Two consequences a reader must not lose: registering the role (section 2) makes
the gate enforceable **from now on** and authorises no earlier verdict; and no
acceptance check in this repository may be read as a security approval.

## 9. `BLK-POSIX-FIXTURE` — the accepted risk and its control

Created by the operator's answer OQ-1 = A (win64 CPython 3.14.7 is the acceptance
baseline; the POSIX run is a cross-check). The plan keeps **two subjects**
distinct (section 7, `IT-2` and `IT-3`): the fixture's missing `chmod 0600`,
which is a test defect and is **not fixed here**, and the `achat` at-rest
permission control that win64 cannot assert.

**Owner of any fix when reopened:** the `developer`, evidence taken by a second
`tester` session, reviewed by the `itso`. The item cross-references
`BLK-POSIX-MODE-01/02` rather than duplicating them (`IT-4`, measurement M11).

**The ITSO's wording, verbatim (plan §4.14):**

> Accepted residual risk, time-bound to v2.3.0's implement boundary;
> `BLK-POSIX-FIXTURE` is a control, not a waiver: it changes no code, widens no
> claim, and no check may say 'suite green' without 'win64 only' in the same
> sentence.

**Expiry (plan §4.14, verbatim):** "the acceptance expires at the implement
boundary and an expired-unreopened acceptance blocks the `v2.3.0` release."

**Reopen trigger (plan §4.14, verbatim):** "the first POSIX run at default umask,
at a pinned commit, showing 0 failures and 0 errors **and** asserting
`PERMISSIONS_ENFORCED`".

**The rule this note is written under:** no document in this repository may say
"suite green" without "win64 only" in the same sentence. Any figure quoted from
the suite here, or in
[the absorbed-commit note](absorbed-commit-a116679.md), carries its host for that
reason. No POSIX run is required at the implement boundary under OQ-1 = A.

## 10. Measurements

| Id | Command | Result |
| --- | --- | --- |
| M1 | `git show HEAD:spec/acpgen_and_monitor.spec \| sha256sum` and `… \| wc -l` (git only) | `c688a1b47b83423084f5d1f83bd7bef19664e8449404911e7b6a4839b1badcff`, 2667 lines — identical at `37e826e` and `0bbe670` |
| M2 | `grep -c spec_specialist AGENTS.md` | `2` |
| M3 | `grep -c spec_specialist docs/team-workflow.md` | `2` |
| M4 | `git ls-files agents/ \| wc -l` (git only) | `10` |
| M5 | `git ls-files tests \| grep -c 'test_orchestration.py$'` (git only) | `0` |
| M6 | `grep -rn test_shared_roles_have_no_provider_specific_copies tests/` | no match |
| M7 | `git cat-file -e 32a998d:spec/acpgen.spec` (git only) | exit 0 |
| M8 | `git show 32a998d:spec/acpgen.spec \| wc -l` and `… \| sha256sum` (git only) | 292 lines, `789baa78b6bc4747475921d324a92589f1d4f716982e17b2f38459c6bedfb281` |
| M9 | `git status --porcelain` before this task's edits and after them | before: empty; after: this task's five files and nothing else. `T1a`'s files appear in the same session and are listed in [docs/tasks/spec-authority.md](spec-authority.md) |
| M10 | `git show :spec/acpgen.spec \| sha256sum` and `git show HEAD:spec/acpgen.spec \| sha256sum` (git only) | both `328bd134a01b3d64e056b4c05b03606eac60057a50e133e6e4ae559e562e291e` |
| M11 | `grep -n BLK-POSIX-MODE acpgen/*.py` | 4 lines: `config.py:16`, `config.py:262`, `deploy.py:27`, `log.py:9` |
| M12 | `git show e26062a:AGENTS.md \| grep -c spec_specialist`, and the same for `docs/team-workflow.md` (git only) | `0` and `0` before the edits; `git show e26062a:docs/team-workflow.md \| grep -c test_orchestration.py` → `1`, the bullet this task replaced |
| M13 | `cd tests && ../.venv/Scripts/python.exe -B -m unittest -v test_acpgen_discovery_live.FileModeTests` (win64 CPython 3.14.7) | `Ran 3 tests … OK`, no skip: the file-mode guard is asserted on this host |
| M14 | **the measurement discipline** (closure plan `AC-34`, review finding `N-7`): every numeral in a note, plan or release document carries its **command, prog string, `COLUMNS` mechanism, host and commit** in the same cell, or is labelled *manual* with its reviewer; a total is **never typed against `HEAD`** but emitted as `git rev-list --count e26062a..<rev>` at a named revision | adopted at the v1.17 closure pass. Before the pass, `git grep -o 'count e26062a\.\.HEAD' -- '*.md' ':!docs/plans/*' ':!docs/tasks/acpgen-v2.3.0-review.md'` → **3 occurrences in 2 files** (`docs/releases/v2.3.0.md` 1, `docs/tasks/acpgen-v2.3.0.md` 2); each is rewritten to the parent-derived form, and the ledger the discipline produces is [acpgen-v2.3.0-closure.md](acpgen-v2.3.0-closure.md) section 10.3. The same rule governs the `COLUMNS` mechanism: on the acceptance host `COLUMNS=… python.exe` through the shell does not reach the interpreter, so a width is measured with `COLUMNS` injected into the **child** environment by a driver |

## 11. Known limits of this record

- **Applies to one blob.** Everything about the specification above is
  `authority@c688a1b4` (2667 lines). A later write makes the description a
  historical statement about that blob, not a claim about the current text
  (section 4). `T1a` is the first such write: it moves the authority to 2675
  lines, `247734af…`, and [docs/tasks/spec-authority.md](spec-authority.md)
  carries that pin.
- **Two `spec/acpgen.spec` citations remain in `docs/team-workflow.md`** after
  `T0`: the console step-command sentence and the "Related" link. They are
  outside `T0`'s two allowed sites and are the `T9` task's to correct in place; after
  `T1a` commit 2 the link points at a retired path, so `T9`'s correction notice
  is the control, not this note.
- **No changelog entry is written here.** `CHANGELOG.md` is a single-writer file
  owned by `T9` in plan §3; `T0` and `T1a` do not edit it, and the `Removed`
  entry for the retired specification plus the governance entries are `T9`'s.
- **No verdict is claimed.** This note records the ITSO's withheld set; it does
  not restate it as passed, and it closes no `IT-` row.
- **The registration changes no past.** Verdicts issued before `T0` were issued
  by a role the repository did not register; the plan says so and this note
  repeats it rather than repairing it.
