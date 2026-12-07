# AcpGenerator v2.3.0 — review record (independent acceptance verification and security review)

| Key | Value |
| --- | --- |
| Revision | **3.** Revision 2's text (§0-§8) describes the state at `3a9a07f` and is not restated as current. This file is the review step's own chain: revision 2 (§0-§8), pass 3 (§9), pass 4 (§10) and pass 5 (§11). Each later pass appends and never rewrites an earlier one |
| Reviewed commit | `3a9a07f3fa56c4f47ac4bcd6592629d8015756a6`; the reviewed diff is `e26062a..HEAD` — `git rev-list --count e26062a..HEAD` → **21** commits, `git diff --numstat e26062a..HEAD \| wc -l` → **162** files, 22582 insertions, 3610 deletions. Of those 21, **20** are the plan's implementation landings (`e26062a..2c957dd`) and 1 is the first pass of this record (`3a9a07f`); this revision's own commit lies outside the measured boundary. `main..e26062a` is earlier integrated work and was not reviewed |
| Branch / worktree | `task/acpgen-v2.3.0` / `/mnt/c/DEV/AcpGenerator`; `git status --porcelain` empty before and after every reviewer command in both passes |
| Contract of record | [plan](../plans/acpgen-and-monitor-plan.md) revision v7 §3 (task set), §4 (acceptance checks), §4.3 (`C1`–`C13`), §7 (`IT-1`–`IT-11`), §8; [spec/acpgen_and_monitor.spec](../../old_spec/acpgen_and_monitor.spec) `sha256` `39d7620b898ef21b7f7e5111bc7675f626f868263777e60999205806e1a29376`, 3074 lines |
| Task note under review | [acpgen-v2.3.0.md](./acpgen-v2.3.0.md) (owner `documentalist`); release document [../releases/v2.3.0.md](../releases/v2.3.0.md) |
| Reviewers | `tester` (independent acceptance verification, own session, **two passes**), `itso` (independent security review, own session, **two passes**), primary thread (reconciliation and independent reproduction). The two second-pass sessions ran independently of each other and of the first pass's wording |
| Mode | read-only. No reviewer wrote to the repository; every scratch artifact stayed outside it. The only file this step writes is this record |
| Host / interpreter | win64 CPython **3.14.7** (`.venv/Scripts/python.exe`, `MSC v.1944 64-bit`, `Windows-11-10.0.26300-SP0`); WSL2 `git`, `sha256sum`, `wc -l`, `grep` on the same worktree |
| Review verdict | **NOT ACCEPTED, and no longer documentation-only.** Pass 4 (§10) carried a documentation-only blocking set; pass 5 (§11) adds a **code regression** in the `--follow` delta path (`C-1`) that refutes Part A `R-A-03`'s delta clause, and confirms all five record defects of §10.5 plus two more of the same class (§11.5) |
| Security verdict | **The granted verdict stands at its blob**, and it is a verdict about the pinned text: `ef668c20`/3237, no `spec/` write after `5ce5d71`, one `GRANTED` row (§11.2). What pass 5 withholds is the **acceptance**: the shipped code does not honour the delta-path clause of the text the verdict approves (`C-1`) |

This record carries the two independent contributions as their authors wrote them,
a reconciling section that marks which findings the primary thread reproduced
itself, and the findings neither contribution raised. Where a contribution's own
wording is corrected, the correction is marked and argued in §5. It is **not** the
task note: [acpgen-v2.3.0.md](./acpgen-v2.3.0.md) stays the `documentalist`'s file,
and the findings below are for its owner to integrate.

## 0. The decision this revision makes

1. **The five questions of revision 1 are answered.** D-1 had no answer and is the
   reviewer's judgement; D-2, D-3, D-4 and D-5 are operator decisions: widen the
   closed key set in the authority, fix the spawn to the sandbox path, complete and
   hash-pin the lock before the boundary, and re-accept `BLK-POSIX-FIXTURE` for
   `v2.3.0` with the reopen trigger. §6 records each answer and converts it into a
   numbered correction (`K-1`–`K-5`) with the gap measured **today** and the
   evidence a later review must see before it can accept.
2. **None of the four corrections is in the tree.** Measured at `3a9a07f`:
   `git diff --stat fc5fc24..HEAD -- spec/` → empty (no spec write, so the pin and
   the key set are unchanged); `grep -n 'Path.cwd()' orchestration/__main__.py` →
   `417` (no spawn change); `git log --oneline -1 -- requirements.lock` → `b8e95cc`,
   outside the reviewed range (no lock work); `grep -rl BLK-REDACT-ARGV-VALUE
   --include=*.py --include=*.md --include=*.spec . | grep -v 'review'` → 0 files
   (no residue registered anywhere the code or the note would find it). A decision
   is not a delivery.
3. **The verdict is therefore unchanged, and it is not a formality.** The suite is
   green (`Ran 1315 tests … OK (skipped=11)`, reproduced twice this pass) *and* the
   green suite locks in both blocking defects: the argv-array fixture does not exist
   anywhere in `tests/` (`S-12`), and the `set-cookie` departure is asserted as
   expected behaviour by a passing test (`S-2`). A control that cannot redden is not
   evidence.
4. **No decision is left to the operator by this revision.** The next move is
   implementation against §6–§7, not a choice. The one item the operator has
   reserved — the acceptance wording of `BLK-POSIX-FIXTURE` (`K-5`) — is recorded as
   the operator's text to write, in the ITSO's terms, and is not drafted here.
5. **Second-pass independence.** Two fresh sessions re-derived every measurement and
   were told nothing of each other's findings. They agree with the first pass on
   every blocking measurement and add six findings the first pass missed (§5.3):
   the vacuous at-rest permission assertion (`S-6`), `R-A-03`'s absence from the
   enumerated security heading set (`S-4`), the key stage's exact membership (`S-9`),
   the absent argv fixture (`S-12`), the mis-cited refusal capture (`V-7`), and the
   stale `v1.12` attribution in `CHANGELOG.md` (`V-11`).

## 1. Acceptance verification — `tester`, first pass (session 1, at `2c957dd`)

**Verdict: `PARTIAL`.** Every task row of plan §3 has a landing commit that I
reproduced against my own synthetic inputs, the headline evidence reproduces
exactly, and the condition table is honestly labelled — but one plan-required
item is not delivered in this diff (`IT-11`) and one `closed` label rests on a
plan numeral that does not reproduce (`C2`). Nothing I probed behaved contrary to
the note. Not `PASS` because `IT-11` is a plan condition the diff does not
deliver; not `FAIL` because no shipped behaviour contradicted the note, no
blocked code is joined with a pass, and the `open` rows are correctly open.

### 1.1 Findings

1. **blocking — `IT-11` is open and unmet.** Plan §4.3/§7 (OD-9) and the note's
   `IT-11` row: "the dependency-advisory consultation … and a hash-pinned
   complete lock, executed before the implement boundary". Measured:
   `grep -c . requirements.lock` → `9`; `grep -ci oracledb requirements.lock` →
   `0`; `git log --oneline -1 -- requirements.lock` → `b8e95cc` (outside this
   diff); `grep -rln 'OSV\|GHSA\|advisory' docs` → five paths, none a record with
   source, feed and timestamp. Owner `team_lead` coordinates, `itso` owns. Until
   then no tester approval of `v2.3.0` release readiness.
2. **blocking for the implement boundary as the plan defines it — `C9`, `C12`,
   `IT-10` are open: no verdict exists at `authority@39d7620b`.** Evidence:
   `sha256sum spec/acpgen_and_monitor.spec` → `39d7620b…`, `wc -l` → `3074`;
   `git diff --stat fc5fc24..HEAD -- spec/` empty (the pin is current); the
   `itso`'s recorded position is `FAIL`/withheld ([plan-hygiene.md](./plan-hygiene.md)
   §8). My session supplies the verification half of §4.10; it cannot supply the
   security half.
3. **major — `C2` is `closed` against a plan numeral that does not reproduce.**
   Plan §4.4 and `C2`: "`v1.12` … exactly 2 after it". Measured:
   `grep -c 'v1\.12' spec/acpgen_and_monitor.spec` → `3` (the rename record, the
   §13 row, the `### 16.12` heading). The note reports `3` **and** its
   composition, so the note is honest; the plan text is what needs reconciling.
4. **informational — the elapsed-time numeral is load-dependent, not wrong**
   *(corrected by the primary thread: §3)*.
   `docs/tasks/acpgen-v2.3.0.md:241` quotes `Ran 1315 tests in 49.439s`. Measured
   on the same host and command: `104.813s` under concurrent load and `55.283s` in
   a quiet run, `OK (skipped=11)`, exit 0 each time. Count, skip line and exit
   code reproduce exactly; the stopwatch does not, and cannot.
5. **minor — "one atomic publication" overstates `generate --target all` when
   `out/` already exists.** `acpgen/generate.py` replaces a non-existent target
   with one `os.replace` but replaces an existing tree file by file; `_prune`
   removes stale files only inside the enumerated phase directories. Measured in
   a copy of the fixture workspace: a stale file inside `out/ddl/` is pruned, a
   stray file at `out/STRAY.txt` survives a rerun.
6. **minor — the demo transcript in the note is truncated without an ellipsis.**
   `docs/tasks/acpgen-v2.3.0.md` §3.2 quotes four lines; the measured run prints
   those four verbatim plus a `widths, as the operator reads them:` block of 17
   rows.
7. **minor — `IT-11`'s evidence enumeration undercounts.** The note says the grep
   "returns the plan, two task notes … and this note"; measured output is five
   files. The conclusion ("no advisory record exists") is unaffected.
8. **minor — plan §4.3 `C6`'s byte-identity line range is stale.** The plan cites
   lines 2599–2667; the authority cites 2607–2675, and only the authority's range
   reproduces the recorded hash `7cd2307b…` (69 lines) at `fed055d`. `C6` is
   delivered; the plan citation is wrong.
9. **minor — six files landed outside the owning task's declared "Owned files".**
   `tests/test_design_checklist.py` (new at `3d9d16f`, edited at `2805180` and
   `a1ac68c`) is owned by no task row although `C13` names it;
   `tests/test_design_asbuilt.py` (new at `64effed`) is not in `T10b`'s set;
   `tests/support/goldens.py` (new at `30482db`) is not `T3`'s builder;
   `docs/design/interaction-guidelines.md` is written by `2805180` (`T1b-1a`);
   `docs/tasks/hub-key-uniqueness.md` is written by `fc5fc24` (`T1b-2`);
   `8a4158c` (`T9`) edits six published notes where §3 names "the two". The
   sequences §3 declares as rigid are respected **exactly** (`AGENTS.md`,
   `docs/team-workflow.md`, `tests/test_acpgen_packaging.py`,
   `orchestration/transcripts.py`, `orchestration/__main__.py`,
   `orchestration/mcp.py`, `orchestration/presentation.py`, and the authority's
   five-writer chain).
10. **informational — two `T2c` "owned files" needed no edit and received none;
    that is correct.** `orchestration/acp.py` and `orchestration/backends.py` are
    untouched because both backends already accept and forward the environment,
    and `__main__.py` passes `child_env = sandbox_module.spawn_env(…)` only for
    sandbox runs. The spawn wiring is real.
11. **informational — plan §4.2's baseline (963 tests / `skipped=12`) is
    superseded by the delivered tree (1315 / 11)**, and §4.9's "declared 12-id
    constant" no longer describes it. The note records the measured 11.
12. **informational — a dead public method.** `orchestration/state.py:263`
    `clear_run_env` has no production caller; the run-end deletion the note
    claims is implemented in `_finish` and covered by
    `test_the_grant_is_deleted_when_the_run_ends`.
13. **informational — `python -m orchestration` resolves only from the repository
    root.** `pyproject.toml` `[tool.setuptools.packages.find] include =
    ["acpgen*", "achat*"]` omits `orchestration`; from another directory
    `import orchestration` → `ModuleNotFoundError`. The note's "run everything
    from the repository root" covers it.
14. **informational — the redaction residues reproduce exactly as declared and I
    found no undeclared one**: `{"api_key": "opaque"}` masked;
    `{"client_secret": "opaque"}` kept (`BLK-REDACT-OPEN-KEYS`); `Basic
    dXNlcjpwYXNzMQ==` masked and `Basic dXNlcjpwYXNz` kept
    (`BLK-REDACT-PROSE-VALUE`); a nested `TOKEN` leaf masked; URL user info
    masked. **The one gap I did not probe is the argv-array form — which the
    `itso` found and which the primary thread reproduced (§3, F-1).**
15. **informational — the skip measurement is marker-only.**
    `tests/test_orchestration_transcripts.py` derives the measured set from
    `__unittest_skip__`/`__unittest_skip_why__`, so a `self.skipTest()` inside a
    test body would move the suite's `skipped=` count without reddening the set
    equality. A coverage gap, not a false claim.

### 1.2 Task rows (plan §3)

`delivered-verified` = the landing commit is present and the delivered behaviour
was reproduced by the reviewer.

| Task | Landing | Status | Evidence | Gap |
| --- | --- | --- | --- | --- |
| `T0` | `fecd5ed` | delivered-verified | `git show --stat`; `grep -c '^\| `IT-' docs/tasks/plan-hygiene.md` → `11` | four-site registration counted, not semantically reviewed |
| `T1a` | `324b7b9`+`fed055d` | delivered-verified | `git ls-files spec/` → 3 paths; `spec/acpgen.spec` absent | `spec_release()` not re-run by me |
| `T10a` | `3d9d16f` (+`a1ac68c`,`2c957dd`) | delivered-verified | `test_design_checklist.py` green | — |
| `T1b-1` | `b2bfd7f` | delivered-verified | `TOOL <`→1, `v1.12`→3, `mermaid`→0, retired-path pair→2, `## Part C — `→1 | per-block uniqueness spot-checked |
| `T1b-1a` | `2805180` | delivered-verified | `S1-21`→3, `R-A-11` present; key map reproduced 17/17 | — |
| `T2`+`T3` | `9ebf554` | delivered-verified | `clip`/`fit`/`redact` probes; `awk 'length($0)>80'` on `12-render-transcript.txt` → 2 lines | second-tester half of §4.10 = this review |
| `T5` | `8f7dca8` | delivered-verified | live loopback probe: 403/404/405, `Allow: GET, HEAD`, foreign `Host` 403, `--port 70000` exit 2 with the exact line | no browser (`BLK-WEB-RENDER`) |
| `T6` | `6f8a69c` | delivered-verified | non-TTY: exit 1, exact refusal, empty stdout; `key_of` 17/17, `\x1b[C`/`é`/`\x03` → `None` | no real TTY |
| `T4`+`T7` | `30482db` | delivered-verified | `Generated 24 files … 4 satellites`; `find out -type f \| wc -l` → 24; manifest phases `ddl/load/odt`; refusals parity identical, exit 1, no `out/` | SQL never executed (`BLK-ORACLE-05`) |
| `T2b` | `7a26ca7` | delivered-verified | redaction probe (finding 14) | argv-array form unchecked here; see F-1 |
| `T8` | `0794e92` | delivered-verified | `test_acpgen_hub_uniqueness.py` green | live key uniqueness unmeasured |
| `T10b` | `64effed` | delivered-verified | `docs/design/demo/demo.py` → exit 0, 17 files, parity identical, byte-identical, empty diff | — |
| `T2c` | `bd20f50` | delivered-verified | allowlist 11 names, no display name; `spawn_env` leaks no console variable; refusal line exact; tampered grant refused | real ACP child not started |
| `T1b-2` | `fc5fc24` | delivered-verified | coupling rule; `python -m orchestration --version` → `1.15.0`; `python -m acpgen --version` → `2.3.0` | — |
| `T1b-3` | `a70dadd` | delivered-verified | agreement test green, four planted violations present | — |
| `T11` | `313f19a` | delivered-verified | constants `39d7620b…`/`3074`, `8140ed22…`/`127`; `git show fc5fc24:spec/…` re-hashes | the "reviewed" half is open |
| `T9` | `8a4158c` (+`2c957dd`) | delivered-verified | derivation commands `13`/`11`/`24`; `git ls-files tests \| wc -l` → `114` | numeral defects at 1.1 items 4–9 |

### 1.3 Conditions (plan §4.3, plus the open `IT-` rows)

| Condition | Note says | Status | Evidence |
| --- | --- | --- | --- |
| `C1` label set | closed | closed, reproduced | `TOOL <`→1; renderer emits no `TOOL <name>` |
| `C2` identifiers | closed | **disputed** (§1.1 item 3) | `v1.12`→3, plan says 2 |
| `C3` requirement IDs | closed | closed, reproduced | `R-A-01/02/03`, `R-A-11`; amendment-scoped by decision |
| `C4` redaction invariant | closed | closed for the string-leaf paths; **broken for the argv form (F-1)** | `R-A-03`; probes |
| `C5` width rule | closed | closed, reproduced | 2 lines over 80, both carrying preserved tokens |
| `C6` Part C disposition | closed | closed, reproduced | `## Part C — `→1; component row 1, `Version` row 0; `7cd2307b…` 69 lines |
| `C7` self-citations | closed | closed, reproduced | retired-path pair →2; `test_orchestration.py` →0 |
| `C8` version self-declaration | closed | closed, reproduced | `git ls-files tests \| wc -l` → 114; `mermaid` → 0 |
| `C9` verdict at the frozen blob | **open** | open, correctly | no verdict at `39d7620b` |
| `C10` `v1.14` governance | closed | closed, reproduced | Status row names both namespaces |
| `C11` coupling rule | closed | closed, reproduced | rule present; `1.15.0`; agreement test green |
| `C12` reviewed-blob pin | **open** | open, correctly | pin constants match; set equality present |
| `C13` design derivative | closed | closed, reproduced | checklist and as-built tests green with planted controls |
| `IT-1`..`IT-2`, `IT-4`..`IT-9` | closed | closed, reproduced | three derivation commands; `FileModeTests` `Ran 3 … OK`; `BLK-POSIX-MODE` → 4 lines in 3 modules; refusal and grant probes |
| `IT-3` at-rest permission | **open** | open, correctly | five skipped ids |
| `IT-10` pin mechanism | **open** | open, correctly; and now **adverse** (§2 F-3) | as `C12` |
| `IT-11` advisory + lock | **open** | open, correctly | 9-line lock, 0 hash pins, no advisory record |

### 1.4 Planted controls

Every control named in the note's §4.3 table reddens through the same helper the
shipped assertion calls: authority uniqueness (decoy file + second `Version` row),
skip set (both directions, plus a same-count reason swap), renderer shapes
(withdrawn `clip()` built in-test), label set, component agreement (four
mutations), reviewed blob and key set (absent, stray, duplicate, reworded heading;
planted ninth key), redaction shapes (one positive and one prose negative per
shape, plus a `withdrawn_redact` mutant), sandbox allowlist, GUI navigation and
reflow, selection keys, SQL validity, hub key list, design derivative rule. **The
only structurally weak control is the marker-only skip measurement** (1.1 item
15); one control is weaker than its claim — the blob pin's heading set, §2 F-3.

### 1.5 Not verified by the tester, and why

Any POSIX result (OQ-1 = A; `BLK-POSIX-FIXTURE`); a real terminal for
`select --interactive` (`BLK-TTY-INTERACTIVE`); a browser for `/` and `/about`
(`BLK-WEB-RENDER`); a live ACP backend turn; any generated SQL or ODT object
(`BLK-ORACLE-05`, `BLK-ORACLE-06`, `BLK-ODT-07`); `delivery.spec_release('.')` by
direct call; a two-generator race on `out/`; coverage percentage and a mutation
tool run (no coverage or `mutmut` measurement exists in the diff, and both would
require writing into the repository).

## 2. Security review — `itso`, first pass (session 1, at `2c957dd`)

**Verdict: `BLOCKED`** — a blocking finding must be escalated before the
implement boundary, and approval is therefore **withheld** at this blob. This is
not the withheld default: F-1 is a secret the reviewer leaked itself, at a
rendered surface and in the stored JSONL, with a three-line input. No security
approval is granted, no exception accepted.

### 2.1 Findings

**F-1 — blocking — a secret in an argv *array* reaches the stored JSONL and the
rendered line.** Plan `C4` / `IT-9`; authority `R-A-03` shape item 5 and its
sentence "a secret carried inside a non-secret key is masked too". Measured:

```text
redact({"command": ["deploy", "--password", "hunter2"]})
  -> {'command': ['deploy', '--password', 'hunter2']}
render([<session/update toolCall rawInput.command = ["deploy","--password","hunter2"]>])
  -> 10:00:00 <- session/update  UPDATE toolCall {… "rawInput": {"command":
     ["deploy", "--password", "hunter2"]}}
```

while the same value inside one string masks (`"deploy --password hunter2"` →
`deploy --password ***REDACTED***`). Cause: the pattern stage runs per string
leaf (`orchestration/transcripts.py`), and the flag rule needs flag and value
inside one string, so two adjacent array elements are two independent strings.
The same function is the capture gate and the read gate, so the secret is both
stored and printed. The residue register does not cover it: `BLK-REDACT-OPEN-KEYS`
is about a key outside the eight, `BLK-REDACT-PROSE-VALUE` about a letters-only
value. Owner `developer` (`T2b`'s file); a new `BLK-REDACT-ARGV-VALUE` if not
fixed before landing; norm sentence and re-pin `spec_specialist`; ITSO re-review
at the new blob.

**F-2 — major — §19.1's `cwd` is not what the authority states, and the
aggregate note states the opposite of the measurement.** Authority
`spec/acpgen_and_monitor.spec:1768`: "`sandbox run` starts the run of the ACP
server … with cwd = the sandbox path"; §19 is inside the pinned security clause
set. Measured path: `orchestration/__main__.py:417` `workspace = Path.cwd()` →
`:305` `execute_step(store, workspace, …)` → `:209` `backend(workspace, …)` →
`orchestration/acp.py:52` `Popen(…, cwd=self.workspace)`, so a sandbox run's
child starts in the **console** workspace. `sandbox.py:220` records
`workspace=str(path)` on the managed row but starts no process, so the row and
the spawn disagree. `docs/tasks/acpgen-v2.3.0.md:359` asserts the opposite ("a
`sandbox run` spawns in the sandbox worktree … a tool that writes a relative path
writes it inside the worktree") and cites `docs/monitoring.md`'s sandbox section,
which records no such thing; `docs/tasks/sandbox-env.md` states it correctly and
candidly. Owner `developer` + `spec_specialist` (fix the spawn or amend §19.1 and
re-pin), `documentalist` for the two documents.

**F-3 — major — the `C12`/`IT-10` heading-set control is additive-only.** Measured
with the test module's own functions and in-memory mutations: removing or
renaming a declared heading reddens; a declared prefix at another number reddens
as stray; **appending `## 21. Secrets and credentials` to the authority, or
`## 5. Secrets at rest` to `spec/monitoring.spec`, yields an empty delta**. Only
headings that begin with a declared prefix are collected, so the set comparison
has no closed-world half, while `AGENTS.md` says a write that adds a security
clause set voids the verdict. The sha256 pin still detects *movement*, so the
practical exposure is a reviewer's re-pin, not silence. Owner `tester` (`T11`'s
module) with `spec_specialist` text.

**F-4 — major — the declared dependency set is not the installed or the runtime
set, and no advisory record exists in the repository.** `requirements.txt` is one
comment line; `requirements.lock` has 9 non-blank lines and no Oracle driver
(`grep -ci oracledb` → `0`) while the product's database path needs one; the
`.venv` installs 11 distributions, of which `ruamel.yaml` is the only third-party
module the product imports. `IT-11`/`CAR-2` remain unmet; no file carries the
source/feed/timestamp record the profile requires. Owner `team_lead` coordinates,
`developer` writes the lock, `itso` signs the record.

**F-5 — minor — two mandatory consultation sources were unreachable from this
session** (the primary CISA KEV feeds and `api.osv.dev` refuse automated access).
Substituted and labelled: CISA's published mirror (`catalogVersion 2026.12.04`,
`count 1814`) and the OSV web database. No KEV candidate exists in the installed
set, so the conclusion stands but its provenance is substituted. Reopen when the
primary feeds answer.

**F-6 — minor — key-stage normalisation.** `{"API_KEY": …}` masks (case is
handled) but `{"api_key ": …}`, `{" api_key": …}`, `{"аpi_key": …}` (Cyrillic
`а`), `{"ａpi_key": …}` (fullwidth) each keep an opaque value.
`BLK-REDACT-OPEN-KEYS` covers this by accident, not by intent. Owner `developer`;
wording `spec_specialist`.

**F-7 — minor — a live 32-hex run token is committed**:
`docs/tasks/L7.md:30` carries `?token=<32 hex characters>`. Inert
(that server is gone, one token per run) and not a credential, but the convention
elsewhere is `?token=<32 hex characters>`. Owner `documentalist`.

**F-8 — minor — no static fence against a committed credential.** No tracked
`conn.yaml`, `.env` or private key (good), but nothing mechanical keeps it that
way across 161 files. Owner `developer`.

**F-9 — informational — the grant's lifetime is longer than "run-scoped"
suggests.** Deletion happens in `Store._finish` when the run resolves and in
`drop`; a paused or `uncertain` run keeps its row, and `clear_run_env` has no
production caller. Matches §19's wording, so a design note rather than a defect.

**F-10 — informational — `spawn_env` accepts an `XAUTHORITY`-only grant.** The
co-occurrence rule is enforced at creation, not at the spawn; reachable only by
tampering with the `run_env` table. Hardening only. The positive control holds:
`DISPLAY` in the parent is never inherited when no grant exists.

**F-11 — informational — the loopback GUI checks method before token** (which is
what V7–V15 mandate) and runs a `ThreadingTCPServer` with no thread cap;
loopback-only, so the exposure is local.

**F-12 — informational — one duration in the aggregate note is load-dependent**
(49.439 s claimed; 102.504 s measured under concurrent load, 55.283 s in a quiet
run on the same host; count and skip count identical).

**What held up under attack.** Default-deny spawn: a membership filter over
`os.environ` (`sandbox.py:126`) handed to `Popen(env=…)`; the eleven-name tuple
is exactly the §19 sentence; a parent `DISPLAY` is never inherited. Refusals
never echo the value and no display value is logged anywhere. The `T2c` test
starts a real child through the production transport and asserts set equality on
the child's own environment. GUI: bind `('127.0.0.1', …)`, 32 hex characters, no
token → 403, `/nope?token=` → 404, `../`/`%2e%2e`/`//etc/passwd` → 404, foreign
`Host` → 403, `HEAD` → 200 with an empty body, no `Server`/`X-Powered-By`,
4-byte bodies with no reflection, `fileno()` `-1` after close, and
`acpgen/gui.py` is the only product module importing `socket`, `http.server`,
`socketserver` or `ssl`. Containment: `resolve_contained` rejects symlinks and
escapes; `sandbox remove` re-checks and refuses a running turn.

### 2.2 Vulnerability-intelligence consultation

Consulted set = the 10 installed distributions plus the CPython runtime; package
names and versions only left the host.

| Source | Feed | Consulted (UTC) | Result |
| --- | --- | --- | --- |
| NVD / CVE | `services.nvd.nist.gov/rest/json/cves/2.0`, CPE `virtualMatchString` per package+version | 22:05:54–22:08:19 | `totalResults":0` for `ruamel.yaml 0.19.1`, `pygments 2.21.0`, `setuptools 84.2.1`, `pip 26.2.1`, `colorama`, `pluggy`, `iniconfig`; `pytest` → 8 hits, all other products except CVE-2025-71176 (fixed 9.0.3) |
| OSV | `osv.dev/list`, `osv.dev/vulnerability/<id>` | 22:07:00–22:09 | pytest `PYSEC-2026-1845`/`GHSA-6w46-j5rx-g56g` fixed 9.0.3; pygments newest fixed 2.20.0; pip all fixed ≤ 26.2.0; setuptools all fixed ≤ 84.1.0; `ruamel.yaml`, `packaging`, `iniconfig`, `pluggy` → none |
| GitHub advisories | `github.com/advisories` | 22:06:11–22:07:00 | database reachable; per-package lists established through the same records on OSV and NVD |
| CISA KEV | primary feed blocked; `raw.githubusercontent.com/cisagov/kev-data` | 22:06:11 | `catalogVersion 2026.12.04`, `count 1814`; no applicable CVE in the installed set; per-CVE absence check not performed (F-5) |
| EPSS | `api.first.org/data/v1/epss` | 22:07:14–22:08:19 | CVE-2025-71176 → `0.00154` (not applicable) |
| Vendor | NVD CPE `python:python:3.14.7`, PSF, MSRC, Oracle CPU | 22:08:19 | 2 CPython hits, both refuted on inspection (Odoo, Django); no Oracle product installed, so the Oracle CPU set has nothing to match |

**Conclusion:** no advisory, CVE or KEV entry applies to the installed set as
measured. That is a statement about the installed set only — not about the
release's runtime, which the manifest does not name (F-4).

### 2.3 `IT-1`–`IT-11` at this blob

`IT-1`, `IT-2`, `IT-4`–`IT-9` **closeable** on the evidence above, with F-1
registered against `IT-9`'s coverage. `IT-3` **cannot close** (POSIX only).
`IT-10` **cannot close**: the mechanism is present and green, the set is not
closed-world (F-3), and this review at this blob is adverse. `IT-11` **cannot
close**: the consultation has now been performed (§2.2) but not committed as a
record, and the lock is incomplete.

The security clause set at `sha256 39d7620b` as the pin enumerates it is seven
locators: Part A `## 9.4`, `## 10.`, `## 16.5`, `## 19.`, `## 19.2`, Part B
`## 13.`, and `spec/monitoring.spec ## 4.` Notably `## 20.2` — which norms this
release's new HTTP surface and its V7–V15 controls — is **not** in the set, nor
Part A §14's "no secret in a message". The last recorded verdict is at
`authority@c688a1b4` (2667 lines, `37e826e`), where the set was withheld; the set
has been written since (2667 → 3074 lines), so by `AGENTS.md`'s standing rule that
verdict is void and one is owed at this blob. This document is that verdict, and
it is adverse.

### 2.4 Not verified by the ITSO, and why

A real `vibe-acp`/`codex` child (no ACP server on `PATH`); any POSIX execution;
rendered Tk, a real terminal, contrast/zoom/reflow/screen reader; a browser and
any non-loopback interface; the primary CISA and OSV API feeds; complete CVE
histories for pytest/pip/pygments/setuptools; the Oracle runtime, `oracledb`, any
database or credential; `achat/monitoring/*`, `orchestration/acp.py` and
`orchestration/backends.py` **as a diff** (no `achat` file and neither transport
module changed in `e26062a..HEAD`, so those controls are judged as inherited);
`.acp-orchestrator/` and `build/previews/**`, excluded by the plan's own rule.

## 3. Reconciliation of the first pass — primary thread

Every finding below was reproduced independently, with the command shown, at
`2c957dd` and a clean tree.

| Finding | Reproduced | My command and result |
| --- | --- | --- |
| **F-1** argv-array leak | **yes, blocking** | `redact({'command': ['mysql','--password','s3cret']})` → unchanged; `render([session/update with rawInput.command = ["deploy","--password","hunter2"]])` → the secret printed in the line. The same value in one string masks correctly |
| **F-2** `§19.1` `cwd` | **yes** | `spec/acpgen_and_monitor.spec:1768` "cwd = the sandbox path"; `orchestration/__main__.py:417` `Path.cwd()`; `acp.py:52` `Popen(cwd=self.workspace)`; `sandbox.py:220` records `workspace=str(path)` and starts nothing; `docs/tasks/acpgen-v2.3.0.md:359` states the opposite; `grep -n -i cwd docs/monitoring.md` → no hit |
| **F-3** additive-only heading set | **yes** | importing the module read-only: baseline delta `([], [], [])`; appending `## 21. Secrets and credentials` to the authority and `## 5. Secrets at rest` to the component spec both leave `([], [], [])`; 7 declared locators |
| **F-7** committed token | **yes** | `git grep -n '?token=' docs` → `docs/tasks/L7.md:30` only, 32 hex characters. The first pass republished the literal here; this revision replaces it with a placeholder (§4 `S-7`) |
| **F-6** key normalisation | **yes** | `{'password ': 'hunter2'}` → kept; `{'API_KEY': …}` → masked; `{'set-cookie': 'session=opaque'}` → kept |
| tester 1 (`IT-11`) | **yes** | `wc -l requirements.lock` → 9; `grep -c 'sha256\|--hash'` → **0**; `grep -rln 'OSV\|GHSA\|advisory' docs` → **5** files, none a record |
| tester 5 (atomicity) | **yes** | in the fixture workspace: a stale `out/ddl/STALE.sql` is pruned, a stray `out/STRAY.txt` survives a rerun |
| tester 13 (packaging) | **yes** | `import orchestration` outside the repository root → `ModuleNotFoundError`; `pyproject.toml` includes only `acpgen*`, `achat*` |
| tester 4 / F-12 (duration) | **yes** | `Ran 1315 tests in 55.283s` quiet and `102.252s` under load, `OK (skipped=11)`, exit 0; the note quotes 49.439 s. **Count, skip count and exit code reproduce exactly**; the elapsed time is load-dependent, so the numeral is a single measurement rather than a defect |
| headline evidence | **yes** | `sha256sum`/`wc -l` of the authority → `39d7620b…`/3074; `docs/design/demo/demo.py` → exit 0, 17 files, parity identical, byte-identical, empty diff; `pytest --collect-only -q` → 1315 collected; `git ls-files tests \| wc -l` → 114; `mermaid`→0; `v1.12`→3; `S1-21`→3; retired-path pair→2; `13`/`11`/`24` condition rows; `git rev-list --count e26062a..313f19a` → 18 |
| §3.5's figures | **yes, and they needed the fixture named** | `generate --target all` on `tests/fixtures/models/acp_model.yaml` → `Generated 24 files in out for 1 hub, 1 link, 4 satellites.`; `deploy --dry-run` → `9 ODT steps, 26 artifacts verified`. The note's "a workspace holding `acp_model.yaml` and `metadata/`" does not name the fixture, and the committed demo model yields `17 files / 2 satellites` — both are correct, but the note should name its model |

### 3.1 Findings neither contribution raises

1. **blocking — plan §4.8 `T2b` requires `set-cookie: …` masking and the diff does
   not deliver it.** The plan's `T2b` row requires: "`redact()` applies the pattern
   stage to every string leaf, so `client_secret=…`, `client_secret: …`,
   `my_client_secret=…` and `set-cookie: …` are masked". Measured:
   `redact_text("set-cookie: session=opaque")` → unchanged;
   `redact({"set-cookie": "session=opaque"})` → unchanged. `tests/test_orchestration_redaction.py`
   asserts that outcome as expected behaviour, and the authority explains why:
   `R-A-03`'s closed key set is eight names (`password`, `passwd`, `secret`,
   `token`, `api_key`, `apikey`, `authorization`, `auth`) and `cookie` is not one
   of them. **The plan requirement and the authority's closed set cannot both
   hold.** The implementation registered `BLK-REDACT-OPEN-KEYS` and its
   propagation measurement is real — the same module widens the planted authority
   by one name and shows the detector's alternation covers it at the next import —
   but the note's blocker row does not name `set-cookie`, so a reader comparing
   the plan with the release sees a required behaviour quietly absent. Either the
   plan's sentence or `R-A-03`'s set must move, and either move is a spec write
   that voids the ITSO verdict again — operator decision D-2.
2. **major — the 20th landing is unrecorded.** `git rev-list --count e26062a..HEAD`
   → **20**, but the note's landing table records 18 rows plus "this landing" for
   `T9`, and [../releases/v2.3.0.md](../releases/v2.3.0.md) says
   "nineteen-landing plan". The extra commit is `2c957dd` (the `T10a`/`T10b`
   residue: `component-inventory.md`, four `as-built/` pages, `review.md`,
   `design-intent.md`), which `grep -c 2c957dd` finds in **none** of the note, the
   release document or `CHANGELOG.md`. The reviewed tree therefore contains a
   change set its own record does not name. Owner `documentalist`.
3. **major — none of the plan's landings is pushed.** `git rev-list --count
   origin/task/acpgen-v2.3.0..HEAD` → **23**, and `origin/task/acpgen-v2.3.0` is
   at `37e826e`, i.e. before every landing of this plan. `AGENTS.md` requires the
   task branch pushed after each verified commit ("a commit that is not pushed
   does not exist"). The console owns the push; recorded because the review
   otherwise reads as if the remote carried this work.
4. **minor — the skip-set reconciliation does not reconcile.**
   `docs/tasks/transcript-evidence.md` explains the plan's 12 against the measured
   11 as "`T5` removed two skips and `T1b-1a` removed one" — 12 − 3 = 9, not 11.
   The measured set is nonetheless exactly the declared 11 ids (verified by the
   tester's bi-directional probe and by my run), so only the narrative is wrong.
   The hidden terms are `T10a`'s added skip (removed again by `T1b-1a`, net 0),
   `T1a`'s temporary skip (outside the plan-time baseline) and the conditional
   skips `T11` and `T1b-1` added, none of which fire on this host. Owner
   `documentalist`: derive the composition, do not narrate it.
5. **minor — `docs/tasks/acpgen-v2.3.0.md` §3.5 does not name the model behind its
   figures**, so its "measured output" cannot be reproduced without searching the
   fixtures (see the §3 table above). Owner `documentalist`.

### 3.2 Condition state at this commit, after both reviews

`C4` is **not** closed: the redaction invariant holds for string leaves, fails for
the argv form (F-1), and does not deliver the plan's `set-cookie` requirement
(§3.1 item 1). `C12`/`IT-10` stay `open` and are now *adversely* reviewed at the
blob. `C2` stays `closed` as a note claim but the plan's numeral is wrong. `C9`,
`IT-3`, `IT-11` stay `open`, exactly as the note says. No row of the note joins a
blocked code with a pass; the negative statements in the three documents ("no
security approval") are the only security statements made, and they are correct.

## 4. Acceptance verification — `tester`, second pass (session 2, at `3a9a07f`)

Sections 4 and 5 carry the two second-pass contributions as their authors wrote
them, with the authors' own numbering (`1b.x`, `2A.x`) preserved. §5.3 is the
primary thread's reconciliation of this pass.

### 4.0 The second `tester` session's contribution

| Key | Value |
| --- | --- |
| Reviewed commit | `3a9a07f3fa56c4f47ac4bcd6592629d8015756a6`; reviewed diff `e26062a..HEAD` = `git rev-list --count e26062a..HEAD` → **21** commits. `git status --porcelain` empty before the first and after the last command; `git rev-parse HEAD` unchanged at the end |
| Contract | plan [acpgen-and-monitor-plan.md](../plans/acpgen-and-monitor-plan.md) v7 §3/§4/§4.3/§7/§8; authority `sha256 39d7620b…`, **3074** lines; `spec/monitoring.spec` `8140ed22…`, **127** lines |
| Host | win64 CPython **3.14.7**, `MSC v.1944 64 bit (AMD64)`, `Windows-11-10.0.26300-SP0`, `.venv`; `git`/`grep` from WSL2 on the same tree. GUI probes used `curl.exe` (Windows networking): WSL `curl` cannot reach a Windows-side listener |
| Mode | read-only. Scratch copies at `/tmp` and `%TEMP%\acpgen-mut`, `%TEMP%\acpgen-verify-all`; nothing was written inside the repository |
| **Verdict** | **NOT ACCEPTED** (fail-closed). Every §3 landing is present and its headline behaviour reproduces, the suite reproduces exactly, and four `open` conditions are honestly `open` — but `IT-11` is undelivered, `C4`/`IT-9` does not hold for the argv form, one plan-required masking (`set-cookie`) is absent, and the sandbox `cwd` contradicts §19.1 while the note states the opposite of the measurement |

#### 1b.1 The five assigned focus areas, measured

```text
$ cd /mnt/c/DEV/AcpGenerator/tests && ../.venv/Scripts/python.exe -B -m unittest discover -s . -p "test_*.py" -t .
Ran 1315 tests in 55.943s
OK (skipped=11)              exit 0, tree clean before and after
$ python -B -m pytest tests --collect-only -q        → 1315 tests collected

$ ... -v | grep skipped        → 11 ids, 3 reasons: 6 × pty (5 test_achat_confirm + 1
                                test_achat_token_surface), 4 × test_achat_state.PermissionTests,
                                1 × test_achat_exitcodes.UnreadableStoreTests

$ grep -c 'v1\.12' spec/acpgen_and_monitor.spec           → 3     (plan says "exactly 2 after it")
$ git show b2bfd7f^:spec/… | grep -c 'v1\.12'             → 8     (plan's pre-write numeral reproduces)
$ redact({'command': ['deploy','--password','hunter2']})  → unchanged
$ redact({'command': 'deploy --password hunter2'})        → 'deploy --password ***REDACTED***'
$ wc -l requirements.lock                                 → 9
$ grep -c 'sha256\|--hash' requirements.lock              → 0
$ grep -ci oracledb requirements.lock                     → 0
$ git log -1 --format=%h -- requirements.lock             → b8e95cc   (53 commits behind HEAD; 31 behind 0bbe670)
$ grep -rl 'OSV\|GHSA\|advisory' docs | wc -l             → 6   (none is a record with source/feed/timestamp)
$ git rev-list --count e26062a..313f19a → 18 ; ..8a4158c → 19 ; ..HEAD → 21
```

#### 1b.2 Findings

Severity: **blocking** = the plan row or condition is not delivered/does not hold;
**major** = a claim that does not reproduce; **minor** = reproducibly imprecise text
or a control weaker than its sentence. Owner is the role the plan assigns.

| Id | Sev | Claim under test | Command | Measured result | Owner |
| --- | --- | --- | --- | --- | --- |
| **V-1** | **blocking** | plan §7 `IT-11` = note `IT-11`: "advisory consultation (OSV/NVD/GHSA/KEV with source, feed and timestamp) **and a hash-pinned complete lock**, executed before the implement boundary" | `wc -l requirements.lock`; `grep -c 'sha256\|--hash' requirements.lock`; `grep -ci oracledb requirements.lock`; `cat requirements.txt`; `grep -rl 'OSV\|GHSA\|advisory' docs` | `9` lines; **`0`** hash pins; **`0`** `oracledb`; `requirements.txt` is one comment line; **6** docs match the advisory grep, none a record. The note's `IT-11` row says `open` and that is **correct** — the finding is that the plan condition is undelivered, not mislabelled | `team_lead` coordinates, `itso` owns |
| **V-2** | **blocking** | note labels `C4`/`IT-9` **`closed`**: "no surface prints a line whose fields `redact()` would change" | `redact({'command':['deploy','--password','hunter2']})`; `render([<session/update, unknown kind, rawInput.command = ["deploy","--password","hunter2"]>])` | value returned **unchanged** → it is **stored** in the JSONL (so `--raw`, which `C4` requires to equal "the stored redacted JSONL", prints it), and the rendered line reads `UPDATE some_future_kind {"sessionUpdate": …, "rawInput": {"command": ["deploy", "--password", "hunter2"]}}` — the secret printed. Refinement: a **named** `tool_call` update prints only `TOOL [in_progress] execute deploy`, so the rendered exposure is shape-dependent; the storage exposure is not. `--password=hunter2` inside **one** element masks correctly. No test covers the array form (`grep -n argv tests/test_orchestration_redaction.py` → nothing) | `developer` (`T2b`) + `spec_specialist`; decision **D-1** |
| **V-3** | **blocking** | plan §4.8 `T2b`: "`client_secret=…`, `client_secret: …`, `my_client_secret=…` and **`set-cookie: …` are masked**" | `redact({'set-cookie':'session=opaque'})`; `redact_text('set-cookie: session=opaque')`; `transcripts.SECRET_KEYS` | both **unchanged**; the derived key set is `('password','passwd','secret','token','api_key','apikey','authorization','auth')` — 8 names, no `cookie`. The plan row and `R-A-03` cannot both hold; the note records the residue as `BLK-REDACT-OPEN-KEYS` but its blocker row does not name `set-cookie` | `developer` + `spec_specialist`; **D-2** |
| **V-4** | **blocking** | §19.1 (`spec/acpgen_and_monitor.spec:1768`): "… `app-server --stdio` of §9.2) with **cwd = the sandbox path**"; note §5 residue: "a `sandbox run` **spawns in the sandbox worktree** … a tool that writes a relative path writes it inside the worktree" | `grep -n cwd spec/…`; `grep -n 'Path.cwd()' orchestration/__main__.py`; `grep -n 'cwd=' orchestration/acp.py`; `grep -n 'workspace=str' orchestration/sandbox.py` | `1768` states the sandbox path; `__main__.py:417` `workspace = Path.cwd()` → `execute_step(store, workspace, …)` → `acp.py:52` `Popen(…, cwd=self.workspace)`, so the child starts in the **console** workspace; `sandbox.py:220` only *records* `workspace=str(path)` on the row and starts nothing. The note states the opposite of the measurement | `developer` + `spec_specialist`; **D-3** |
| **V-5** | major | release §1 "closes a **nineteen-landing** plan"; note §1 "**18** task rows … landed as **18** commits (`git rev-list --count e26062a..313f19a` → 18)" | `git rev-list --count` at `313f19a`/`8a4158c`/`HEAD`; `sed -n '/^## 3\./,/^## 4\./p' plan \| grep -c '^| \*\*T'`; `grep -c '2c957dd\|3a9a07f' CHANGELOG.md docs/**` | 18 / 19 / **21**; plan rows **18**; note table rows **19**. `19` reproduces **through T9** (`8a4158c`) and is consistent with 18 rows + `T1a`'s second commit + `T10b`'s second commit. The note's sentence is arithmetically wrong (18 rows cannot be 18 commits when two rows carry two). **Two commits are recorded nowhere**: `2c957dd` (design residue) and `3a9a07f` (the earlier review record) — `grep -c` → `0` in the note, the release document and `CHANGELOG.md` | `documentalist` |
| **V-6** | major (plan) | plan §4.3 `C2` / §4.4: "`v1.12` … **exactly 2 after it**" | `grep -c 'v1\.12' spec/acpgen_and_monitor.spec`; `grep -n 'v1\.12'` | **3**, at lines 174 (rename record), 1084 (`§13` row for the *embedded-version* capability), 1671 (`### 16.12` heading). All three are legitimate; the plan's enumeration forgot the §13 row. The note reports `3` **and** its composition, so **the note is right and the plan numeral is wrong** | `spec_specialist` (plan text) |
| **V-7** | minor | note §3.5 quotes `Error: acp_model.yaml: satellite SAT_CUSTOMER_CDC has no attribute column` and cites "(captured in `docs/design/demo/expected/07-…` and `08-…`)"; release §3.4 quotes the same line | `cat docs/design/demo/expected/07-refusal-….err …08-….err`; note line 190; release line 157 | the captures read **`SAT_ORDER_PRODUCT_LINE`**. The quoted line *does* reproduce (`validate` and `generate` both `exit 1`, identical text, **no `out/`**) but only from a different mutation (a standard satellite with `columns: []`), so the **string is right and the citation is wrong** | `documentalist` |
| **V-8** | minor | release §3.3 / note §3.5: `--target all` writes the three phases "in one **atomic** publication" | in a fixture copy: create `out/STRAY.txt` and `out/ddl/STALE.sql`, rerun `generate --target all` | `out/ddl/STALE.sql` pruned, **`out/STRAY.txt` survives** → atomic only when the target does not exist; an existing tree is replaced phase by phase | `documentalist` |
| **V-9** | minor (coverage) | note §4.3 "the skip set … asserted by **set equality** against `SKIPPED_TESTS` with an un-skip control"; plan §4.9 | isolated demonstration: a test module whose test calls `self.skipTest(...)` in the body, measured twice | discovery: `OK (skipped=1)`; the marker-based measurement `_skip_reason` mirrors → `[]`. A body-level skip moves the run's `skipped=` **without reddening** the set, and **no test compares the run's `skipped=` to `DECLARED_SKIP_COUNT`**. The module docstring admits the limit; the note's sentence does not | `tester` |
| **V-10** | minor | plan §4.3 `C12` "a stray one reddens **too**"; note §4.3 "a stray one **at another section number**" | `test_spec_blob_pin.heading_set_delta(docs)` with in-memory mutations | baseline `([], [], [])`, 7 declared / 7 found; removed declared title → `missing`; declared prefix at `§21` → `stray`; **appending `## 21. Secrets and credentials` (authority) and `## 5. Secrets at rest` (component) → `([], [], [])`**. The collection only claims declared prefixes, so there is no closed-world half. The **note's wording is accurate**; the plan's "a stray one reddens too" holds only for declared prefixes. The sha256 pin still detects any write | `tester` (`T11`), `spec_specialist` |
| **V-11** | minor | `CHANGELOG.md` `[Unreleased]` is this release's note to users | `awk` over `## [Unreleased]`; `grep -c 'v1\.12' CHANGELOG.md` → 3 | line 12 still reads "Part A **v1.12** amendment, next version" for the renderer, while line 111 of the same section records the reassignment to `v1.15` and the authority says `v1.15` | `documentalist` |
| **V-12** | minor | plan §3 "Owned files" per row | `git log --diff-filter=A --format=%h -1 -- <file>`, `git log --format=%h -- <file>` | six files outside the declared ownership: `tests/test_design_checklist.py` (`3d9d16f`, not in `T10a`/`T10b`'s set, though `C13` names it), `tests/test_design_asbuilt.py` (`64effed`), `tests/support/goldens.py` (`30482db`, not `T3`'s builder), `docs/design/interaction-guidelines.md` **edited** by `2805180`, `docs/tasks/hub-key-uniqueness.md` **edited** by `fc5fc24`, and `8a4158c` (`T9`) touching **13** files including six published notes where §3 says "the two". Every sequence the plan declares rigid is respected | `documentalist`/`team_lead` |
| **V-13** | info | note §3.5's figures ("Generated 24 files …", "9 ODT steps, 26 artifacts verified") | in a fixture copy of `tests/fixtures/models/acp_model.yaml` + `tests/fixtures/metadata` | reproduce exactly (`24`, `24` on disk, phases `['ddl','load','odt']`, `9 ODT steps, 26 artifacts verified`), but the note names no model; the committed demo model yields `17 files` | `documentalist` |
| **V-14** | info | note `IT-11` evidence: "`grep -rln` returns the plan, two task notes stating the requirement and this note" | `grep -rl 'OSV\|GHSA\|advisory' docs` | **6** files (adds `docs/releases/v2.3.0.md` and the earlier review record); conclusion unchanged | `documentalist` |

#### 1b.3 Plan §3 task rows

`delivered` = the landing commit exists; `behaves` = the delivered behaviour I
reproduced at HEAD with my own inputs. All 18 rows have a landing; there is no
missing row.

| Task | Landing | State | My evidence |
| --- | --- | --- | --- |
| `T0` | `fecd5ed` | delivered / behaves | `grep -c spec_specialist AGENTS.md` → `2`, `docs/team-workflow.md` → `2`; `grep -n test_orchestration.py` → none; `git ls-files tests \| grep -c 'test_orchestration.py$'` → `0`; `IT-` rows → `11` |
| `T1a` | `324b7b9`+`fed055d` | delivered / behaves | `git ls-files spec/` → 3 paths, no `spec/acpgen.spec`; `delivery.spec_release('.')` → `v2.3.0`; `test_spec_authority` 6 tests `OK` |
| `T10a` | `3d9d16f`(+`a1ac68c`,`2c957dd`) | delivered / behaves | `test_design_checklist` 31 `OK`, `test_design_asbuilt` 23 `OK`; ownership slip V-12 |
| `T1b-1` | `b2bfd7f` | delivered / behaves | `TOOL <` → `1`; `v1.12` → `3` (V-6); `mermaid` → `0`; `## Part C — ` → `1`; `test_spec_truthup` 42 `OK` |
| `T1b-1a` | `2805180` | delivered / behaves | `S1-21` → `3`; §7 key map at lines 2187–2193 equals the code's key set (`test_acpgen_selection` 49 `OK`); the demo's frame set carries **two** distinct empty sentences (`No object to select.` / `No object matches this pattern.`) |
| `T2`+`T3` | `9ebf554` | delivered / behaves | `clip("a\x1b[31mRED\x07b")` → `'aRED b'`; `MISSING='-'`, `NO_TIMESTAMP='--:--:--'`, `fit` present, `TRANSCRIPT_WIDTH=80`; `awk 'length($0)>80' 12-render-transcript.txt` → **2** lines |
| `T5` | `8f7dca8` | delivered / behaves (live) | `acpgen gui --port 8899` → the two exact startup lines, 32-hex token; `curl.exe`: no token **403**, `/` **200**, `/about` **200**, `/nope?token` **404**, `POST` **405** + `Allow: GET, HEAD`, foreign `Host` **403**, `HEAD` **200**; five V11 headers, no `Server`/`X-Powered-By`; token in no page; `nav` link counts 1/1; `/about` carries name, `Version: 2.3.0`, constructor line; `--port 70000` → `Error: --port must be between 1 and 65535; got 70000`, **exit 2**; `gui --help` exit 0; all **8** commands import a real `run_*` (`is_default=False` for each) |
| `T6` | `6f8a69c` | delivered / behaves | `select --interactive < /dev/null` → `Error: this command needs a terminal; run it without --interactive`, **exit 1**, empty stdout; the 4-frame capture reproduces byte-for-byte against the note's §3.4 |
| `T4`+`T7` | `30482db` | delivered / behaves | see V-13; refusal parity + no `out/` reproduced (V-7); `test_acpgen_sql_validity` 16 `OK` |
| `T2b` | `7a26ca7` | delivered / **gap** | key set derived from the authority (`SECRET_KEYS = secret_keys_from(_authority_text())`), shapes 8; argv (V-2) and `set-cookie` (V-3) not delivered |
| `T8` | `0794e92` | delivered / behaves | `test_acpgen_hub_uniqueness` 29 `OK`; golden PK is `(HK_CUSTOMER, LOAD_DTS)` |
| `T10b` | `64effed`+`a1ac68c` | delivered / behaves | `docs/design/demo/demo.py` → exit 0, `captured 17 files`, `refusal parity: identical`, `four renderer surfaces at width 80: byte-identical`, `diff … : empty`; tree clean after |
| `T2c` | `bd20f50` | delivered / **gap** | `ENV_ALLOWLIST` 11 names, no display name; `spawn_env({})` → 10 keys (only the unset `HOME` dropped), `PATH` present, `DISPLAY` absent; `display_grant()` returns for `:0`, `127.0.0.1:0`, `localhost:10`, `[::1]:0` and raises `Error: DISPLAY names a non-local host; unset it or forward one with ssh -X.` for `example.invalid:0` and `203.0.113.5:0`. The `cwd` half fails (V-4) |
| `T1b-2` | `fc5fc24` | delivered / behaves | coupling rule at line 65; `python -m orchestration --version` → `python.exe -m orchestration 1.15.0`; `python -m acpgen --version` → `acpgen 2.3.0` |
| `T1b-3` | `a70dadd` | delivered / behaves | `test_orchestration_component_version` 20 `OK` |
| `T11` | `313f19a` | delivered / mechanism limit | `AUTHORITY_SHA256`/`AUTHORITY_LINE_COUNT`/`PINNED_COMMIT` = `39d7620b…`/`3074`/`fc5fc24`; `sha256sum` on disk matches; `git show fc5fc24:spec/…` re-hashes to the same value; `git diff --stat fc5fc24..HEAD -- spec/` empty; `test_spec_blob_pin` 24 `OK`; heading set additive-only (V-10) |
| `T9` | `8a4158c` | delivered / numerals wrong | derivations `13`/`11`/`24`; `git ls-files tests \| wc -l` → `114`; V-5, V-7, V-11 |

#### 1b.4 Conditions `C1`–`C13` and `IT-1`–`IT-11`

Note state in brackets; my state is my own measurement.

| Cond. | Note | Mine | Evidence |
| --- | --- | --- | --- |
| `C1` | closed | **closed on the measured parts** | `grep -c 'TOOL <'` → `1`; rendering the old item shape emits `UPDATE - {…}` and contains no `TOOL <name>`; `MISSING='-'`, `NO_TIMESTAMP='--:--:--'`, control bytes stripped inside `clip` |
| `C2` | closed | **closed; the plan numeral is wrong** | V-6 |
| `C3` | closed | closed | `R-A-01` 9, `R-A-02` 3, `R-A-03` 4, `R-A-11` 5 occurrences; `test_spec_truthup` 42 `OK` |
| `C4` | closed | **NOT closed** | V-2, V-3 |
| `C5` | closed | closed | the 2 lines over 80 both carry timestamps, labels, status words and `USAGE` field names |
| `C6` | closed | closed (one sub-part not verified) | `^## Part C — ` → `1`; `Component version` row `1`, `Version` row `0` in `spec/monitoring.spec`; header `v1.16`; the `S1-20` `7cd2307b…` byte-identity hash **not re-computed** |
| `C7` | closed | closed | retired-path pair → `2`; `test_orchestration.py` tracked → `0` |
| `C8` | closed | closed | `git ls-files tests \| wc -l` → `114`; `mermaid` → `0` |
| `C9` | **open** | open, correctly | no gate verdict is a pass at `39d7620b` |
| `C10` | closed | closed | Status row names `v1.14` as a governance amendment; §13 row 1086 |
| `C11` | closed | closed | coupling rule line 65; `1.15.0`; agreement test with four planted violations |
| `C12` | **open** | open, correctly; mechanism limit V-10 | pin constants reproduce; 7 locators |
| `C13` | closed | closed | checklist token/blocked-subject/`Derived from:` controls redden (1b.5) |
| `IT-1` | closed | closed | `13` C rows, `11` IT rows, `24` closure rows |
| `IT-2` | closed | closed | `test_acpgen_discovery_live.FileModeTests` → `Ran 3 tests … OK`, **no skip** |
| `IT-3` | **open** | open, correctly | the 5 platform skips in 1b.1 |
| `IT-4` | closed | closed | `grep -n BLK-POSIX-MODE acpgen/*.py` → 4 lines in 3 modules (`config.py:16,262`, `deploy.py:27`, `log.py:9`) |
| `IT-5` | closed | closed | `display_grant()` behaviour in 1b.3 `T2c` |
| `IT-6` | closed | closed | 11-name allowlist + grant; `test_orchestration_sandbox` 30 `OK`, `test_orchestration_state` 17 `OK` |
| `IT-7` | closed | closed | `test_design_checklist`; mutation reddens 5 assertions |
| `IT-8` | closed | closed | demo exit 0 / empty diff; the sentence exists (`docs/design/as-built/index.md:67`, `review.md:66`) |
| `IT-9` | closed | **NOT closed** | V-2 |
| `IT-10` | **open** | open, correctly | as `C12` |
| `IT-11` | **open** | open, correctly, and **V-1** | lock and advisory record under 1b.1 |

No row of the note joins a blocked code with a pass; the three negative security
statements ("no security approval") are correct at this commit.

#### 1b.5 Which controls actually redden

Method: `git archive HEAD` into `%TEMP%\acpgen-mut`, apply one mutation, run the
named module against the copy, restore. The repository was never mutated.

| Control | Mutation applied | Result |
| --- | --- | --- |
| Label set / identifiers | deleted the `TOOL <` supersession sentence from the copy's authority | **FAILED (failures=3)** in `test_spec_truthup` |
| One redaction invariant | `safe = redact(record)` → `safe = record` in `_render_record` | **FAILED (failures=2)** across 109 tests |
| Key-set agreement | removed `` `token`, `` from `R-A-03` in the copy's authority | **6 failures** in `test_spec_blob_pin` + `test_orchestration_redaction` (incl. the sha pin) |
| Design derivative rule | appended `met` to a `blocked (BLK-WEB-RENDER)` row | **5 failures** in `test_design_checklist` |
| GUI reflow proxy | appended `style="width:960px"` to the `/about` body | **2 failures** in `test_acpgen_gui` |
| Selection key map | deleted the `Tab` row of §7 | **3 failures** in `test_acpgen_selection` |
| Hub key list | added `CUSTOMER_NO` to `PK_HUB_CUSTOMER` | **4 failures** in `test_acpgen_hub_uniqueness` |
| Committed goldens | corrupted `ddl/10_hubs.sql` | **2 failures** in `test_acpgen_sql_validity` |
| Token-shape scanner | its own planted-shape control asserts `{". followed by (", "[", "]", "None"}` | passes; the shapes are the four the plan names |
| Skip set | the module's own un-skip control | passes; **but** marker-only (V-9) |
| Blob heading set | absent / declared-prefix-at-§21 / duplicated | reddens as the note says; **new-titled section does not** (V-10) |

**Two controls are weaker than their sentence** (V-9, V-10); one apparent weakness
is not one: removing the outer `redact()` in `monitor._tail_reset` leaves the suite
green because `_render_record` is a second gate, and `T3`'s meta test patches
**both** gates — the invariant is genuinely fail-able.

#### 1b.6 The five operator decisions — residual gap at HEAD, and the evidence a correction must carry

| Decision | Residual gap measured at `3a9a07f` | Evidence the correction must carry for a later review to accept it |
| --- | --- | --- |
| **D-1** (argv array; reviewer's judgement) | **Real and open.** `redact()` leaves `['deploy','--password','hunter2']` intact, so the value is written to the transcript JSONL and printed on the `UPDATE` render path; no test covers the array form. My judgement: **blocking**, because `C4`'s norm ("no surface prints a line whose fields `redact()` would change") is false as stated and the note labels `C4` closed | either (a) a norm sentence in `R-A-03` for the argv form **and** a detector change **and** one positive + one prose-negative fixture (`["--password","x"]` masked, `["--password=…"]` already masks), **and** the blob re-pinned in `test_spec_blob_pin`, **and** the ITSO verdict re-issued at the new blob; or (b) a new `BLK-REDACT-ARGV-VALUE` row naming the shape, **and** the note's `C4`/`IT-9` state changed from `closed` to `open` with the blocker |
| **D-2** (`set-cookie`) | **Open; no spec write and no code change.** `R-A-03` still lists eight names; both entry points leave `set-cookie` readable | the widened key set in the authority **with the cardinality words updated**, the detector's derived set equal to it, a per-shape control at the entry points, the re-pinned `AUTHORITY_SHA256`/`AUTHORITY_LINE_COUNT` **moved deliberately** in `test_spec_blob_pin`, a re-issued ITSO verdict at the new blob, and `BLK-REDACT-OPEN-KEYS`'s row narrowed to what it still covers |
| **D-3** (`§19.1` `cwd`) | **Open.** `__main__.py:417` is still `Path.cwd()`; the spawn passes the console workspace; the note asserts the opposite | a test that the child's `cwd` is the sandbox path (spawn argument, or the child's own `os.getcwd()` through the production transport, as `T2c` already does for the environment) **and** the note §5 residue sentence and `docs/monitoring.md` corrected in the same landing |
| **D-4** (`IT-11`) | **Open.** `requirements.lock` 9 lines / 0 pins / 0 `oracledb`; `requirements.txt` one comment; no advisory record | a lock with one `--hash=sha256:…` per requirement (or the generator command and its output), the manifest reconciled with what the product imports, `pip install --require-hashes` (or equivalent) recorded, **and** the advisory consultation committed as a file with source, feed and timestamp; then `IT-11`'s row and the release gate sentence updated |
| **D-5** (`BLK-POSIX-FIXTURE`) | **Open, and the documents at HEAD now say the release is blocked**: both the note §5 and the release §7 still read "the acceptance **expires at the implement boundary**, and an expired-unreopened acceptance blocks the `v2.3.0` release" — that boundary is this step | an explicit re-acceptance naming the operator, the new expiry (`v2.3.0` release), the unchanged reopen trigger, in the note §5 **and** release §7, with no surviving "expires at the implement boundary" sentence |

#### 1b.7 Relation to the earlier record

Independently re-measured; not copied.

**Confirmed.** Item 1 / `IT-11` (`9`/`0`/`0`, `b8e95cc`, no record) — with the count
now **6** files. Item 3 / `C2` (`3` against the plan's `2`). Item 4 (elapsed time; I
measured `55.943 s`, count and skip count identical). Item 5 (a stray
`out/STRAY.txt` survives). Item 9 (ownership slips) — substance confirmed, wording
corrected below. Item 15 (marker-only skip measurement) — now demonstrated with a
run (`OK (skipped=1)` vs `[]`). `F-1` (the argv secret is stored and printed).
`F-2` (`§19.1` vs the spawn vs the note). `F-3` (additive-only heading set). Item 11
(the plan's `963`/`skipped=12` baseline is superseded by `1315`/`11`).

**Corrected.** `F-1`'s rendered half is **shape-dependent**: a named `tool_call`
update prints `TOOL [in_progress] execute deploy` and no `rawInput`, so the definite
leak is the **stored** JSONL (and `--raw`); the `UPDATE` fallback is the only render
path that prints it. Item 9's "written by" is imprecise for two files:
`docs/design/interaction-guidelines.md` was **created** by `3d9d16f` (`T10a`) and
**edited** by `2805180`; `docs/tasks/hub-key-uniqueness.md` was **created** by
`0794e92` (`T8`) and **edited** by `fc5fc24`. `F-1`'s cause sentence can be read to
deny the `--password=…` form; that form **does** mask inside one element.

**Contradicted.** Nothing. Two prior items I did not re-test are listed in 1b.8.

**Added here.** V-7 (the refusal quote is mis-cited), V-9's mechanism (no test
compares the run's `skipped=`), V-11 (the `[Unreleased]` `v1.12` attribution), V-13,
V-14.

#### 1b.8 Not verified, and why

- **Any POSIX result, and the `PERMISSIONS_ENFORCED` verdict.** `OQ-1 = A` makes
  win64 the baseline; `BLK-POSIX-FIXTURE` and `IT-3` carry it. Every suite numeral
  here is **win64 only**.
- **A real terminal** for `select --interactive` (`BLK-TTY-INTERACTIVE`); a **real
  browser** for `/` and `/about` (`BLK-WEB-RENDER`) — I asserted status, headers,
  bodies and structural proxies over HTTP only.
- **A live ACP child** for `sandbox run`: reproducing the note's §3.7 end-to-end
  needs a sandbox worktree **inside** the repository, which my read-only rules
  forbid. I verified the refusal and the environment through
  `sandbox.display_grant()`/`spawn_env()` directly, and the shipped `T2c` tests
  start a real child — that half is theirs, not mine.
- **Any generated SQL executed, any ODT object created** (`BLK-ORACLE-05/06`,
  `BLK-ODT-07`).
- **The `S1-20` byte-identity hash `7cd2307b…`** for the removed Part C slice
  lines — I did not re-hash the two line ranges at `T1b-1`'s parent.
- **Prior-record items I did not re-test:** `F-5`/`F-6`/`F-7`/`F-8` (advisory feeds,
  key normalisation, the committed token in `docs/tasks/L7.md`, the static
  credential fence) and item 13 (the `pyproject.toml` packaging omission) — outside
  acceptance scope; the ITSO owns the first four.
- **Coverage percentage and mutation score.** No coverage or mutation tool run exists
  in the diff, and both would need to write inside the repository. My mutation work
  is the ten targeted mutations of 1b.5, not a mutation score.
- **The `--keep DIR` half of the demo, and a two-generator race on `out/`** —
  untested; the first writes outside my allowed dirs, the second is racy by
  construction.

## 5. Security review — `itso`, second pass (session 2, at `3a9a07f`)

### 5.0 The second `itso` session's contribution

| Key | Value |
| --- | --- |
| Reviewed commit | `3a9a07f3fa56c4f47ac4bcd6592629d8015756a6` (`task/acpgen-v2.3.0`, worktree `/mnt/c/DEV/AcpGenerator`) |
| Reviewed diff | `e26062a..HEAD` — `git rev-list --count e26062a..HEAD` → **21**; `git diff --numstat e26062a..HEAD \| wc -l` → **162** files |
| Authority pin | `sha256(spec/acpgen_and_monitor.spec)` → `39d7620b898ef21b7f7e5111bc7675f626f868263777e60999205806e1a29376`, `wc -l` → **3074**; identical for `git show HEAD:…` (committed text) and the on-disk text |
| Component pin | `spec/monitoring.spec` → `8140ed222cdf453e8f0a4f87edac0912b9523e9faec179152a6be444231c18ac`, **127** lines |
| Blob currency | `git diff --stat fc5fc24..HEAD -- spec/` → **empty**: the authority has not moved since the pinned commit, so D-2's widening and D-3's `§19.1` amendment are **not** in this tree |
| Host / interpreter | win64 CPython **3.14.7** (`MSC v.1944 64-bit`, `Windows-11-10.0.26300-SP0`), `.venv/Scripts/python.exe`; `git`/`sha256sum`/`wc`/`grep`/`awk` from WSL2 on the same worktree |
| Tree state | `git status --porcelain=v1` → **empty** before my first command and after my last. I wrote nothing inside the repository; every scratch file is under `/tmp/itso` and `C:\Users\mike_\AppData\Local\Temp\itso-scratch`. No Oracle connection, no credential, no live query |
| Consultation | 5.8, sources and UTC timestamps recorded |
| **Security verdict** | **WITHHELD — blocking, at `authority@39d7620b`, 3074 lines.** No security approval, no exception, no "approved with open findings" state |

**Basis.** Two blocking findings in shipped code (`S-1`, `S-2`) and four blocking
closure gaps (`S-4`, `S-5`, `S-6`, plus `IT-10` which cannot close while this review
is adverse). The suite is green at this commit — `1304 passed, 11 skipped, 27613
subtests passed in 56.67s`, exit 0 — which is precisely the problem: **the green
suite locks in both blocking defects.**

The premise of the assignment is confirmed by measurement: no spec write (`git diff
--stat fc5fc24..HEAD -- spec/` empty), no spawn fix (`grep -n 'Path.cwd()'
orchestration/__main__.py` → `417`, unchanged), no lock work (`git log --oneline -1
-- requirements.lock` → `b8e95cc`, outside the reviewed range), no decision record
(`grep -rl 'BLK-REDACT-ARGV-VALUE'` outside the review record → **0 files**).

#### 2A.1 Findings

| id | severity | claim | command | measured result | owner |
| --- | --- | --- | --- | --- | --- |
| **S-1** | **blocking** (D-1) | A secret carried as two adjacent **argv array elements** survives the capture gate, the read gate, `--raw` and the rendered line; plan §4.8 `T2b` requires "the flag shape is preserved (`--password <value>` masked)"; no residue code is registered | `.venv/Scripts/python.exe` probe importing `orchestration.transcripts`: `redact({"command": ["deploy","--password","hunter2"]})`; `TranscriptWriter.capture` on a synthetic `session/update toolCall`; `render(read_transcript(path))`; `path.read_text()` | `{'command': ['deploy', '--password', 'hunter2']}` — **unchanged**. Stored JSONL: `"rawInput": {"command": ["deploy", "--password", "hunter2"]}` — `"hunter2" in stored` → **True**. `--raw` → **True**. Rendered: `22:42:21 <- session/update UPDATE toolCall {… "rawInput": {"command": ["deploy", "--password", "hunter2"]}}`. Same value in one string: `'deploy --password ***REDACTED***'` | `developer` (`T2b`); norm/ambiguity `spec_specialist` |
| **S-2** | **blocking** (D-2) | Plan §4.8 `T2b` requires "`set-cookie: …` are masked"; `R-A-03`'s closed eight-name set excludes `cookie`, so the two cannot both hold — and the departure is **asserted as expected behaviour** by a passing test | `grep -n 'cookie' spec/acpgen_and_monitor.spec`; `redact_text("set-cookie: session=opaque")`; `redact({"set-cookie": "session=opaque"})`; `sed -n '688,706p' tests/test_orchestration_redaction.py` | `grep` → **exit 1, zero matches** (`cookie` occurs nowhere in the authority). Both probes → **unchanged**. `tests/test_orchestration_redaction.py:699-705` asserts exactly that outcome, with the comment "this is also why `set-cookie` is not masked today" | `spec_specialist` (write + re-pin); `developer` (code); `itso` re-review |
| **S-3** | major (D-3) | `§19.1` states `cwd = the sandbox path`; the spawn uses the **console** workspace, and the aggregate note states the opposite of the measurement | `sed -n '1768p' spec/acpgen_and_monitor.spec`; `grep -n 'Path.cwd()\|execute_step' orchestration/__main__.py`; `grep -n 'cwd=' orchestration/acp.py`; `sed -n '203,220p' orchestration/sandbox.py`; `grep -c -i cwd docs/monitoring.md`; `grep -c 'spawns in the sandbox' docs/tasks/acpgen-v2.3.0.md` | spec: "`sandbox run` starts the run of the ACP server (default: … `codex app-server --stdio`) **with cwd = the sandbox path**". Code: `__main__.py:417 workspace = Path.cwd() if workspace is None else workspace` → `:304 execute_step(store, workspace, …)` → `:210 backend(workspace, …)` → `acp.py:51-52 Popen(self.command, cwd=self.workspace, …)`. `sandbox.py:220 workspace=str(path)` writes the row and starts **nothing**; `store.sandbox_for_run` is consulted at `__main__.py:208` for **env only**. A runtime probe with `Popen` recorded shows the transport honours whatever workspace it is given (`console workspace` → `…\itso-scratch`; `sandbox path` → `…\build\worktrees\demo`) — the transport is correct, the caller is not. `docs/monitoring.md`: **0** lines contain `cwd`. `docs/tasks/acpgen-v2.3.0.md:359` claims "A `sandbox run` spawns in the sandbox worktree … a tool that writes a relative path writes it inside the worktree" — **1** occurrence, contradicted by the code. `docs/tasks/sandbox-env.md:228-236` states it correctly | `developer` (`__main__.py`); `documentalist` (two documents) |
| **S-4** | major (D-2, D-4) | The `C12`/`IT-10` **heading-set** control is not closed-world, **and `R-A-03` sits under `### 16.8`, which the enumerated set does not contain** — so the operator-ordered widening will land in a section the heading gate cannot see | importing `tests/test_spec_blob_pin.py` read-only and calling `heading_set_delta` on planted texts; `awk 'NR<=1416 && /^#{2,4} /{h=$0;n=NR} NR==1416{print n, h}'` | baseline delta `([], [], [])`, **7** declared locators, **7** found. Appending `## 21. Secrets and credentials`, `## 21. Authentication`, `## 21. Security` to the authority, or `## 5. Secrets at rest` to `spec/monitoring.spec` → **`([], [], [])`, empty delta** (invisible). A stray carrying a declared prefix *does* redden (`## 24. Guardrails and security` → `[('…','A','24','Guardrails and security')]`; `### 24.1 Guardrails` likewise). Nearest heading above `R-A-03` (line 1416) → line 1391 `### 16.8 Live tail of the selected transcript`. The enumerated set is `9.4`, `10`, `16.5`, `19`, `19.2`, B `13`, monitoring `4` — **`16.8` is absent**; so is `20.2`, which norms the GUI surface | `tester` (`T11`'s module) + `spec_specialist` (text) |
| **S-5** | **blocking** (D-4) | `IT-11` is unmet: the lock is 9 lines with **no hash pins**, no `oracledb`, an editable **VCS pin to a commit outside this branch**, and there is no advisory record in the repository | `wc -l requirements.lock`; `cat -n requirements.lock`; `grep -c 'sha256\|--hash' requirements.lock`; `grep -ci oracledb requirements.lock`; `cat requirements.txt`; `git log --oneline -1 -- requirements.lock`; `grep -rln 'OSV\|GHSA\|CISA\|KEV\|EPSS\|advisory' docs/` | 9 lines; hash pins **0**; oracledb **0**; line 1 `-e git+https://github.com/mike-china-80/AcpGenerator.git@e199c134…`; `requirements.txt` is **one comment line**; untouched since `b8e95cc`; the six docs carrying those tokens are the plan, two task notes, the release note and two review records — **none is a source/feed/timestamp record** | `team_lead` coordinates, `developer` writes, `itso` signs |
| **S-6** | **blocking** (D-5) | `IT-3`: the at-rest permission control is unmeasured here — and the one **non-skipped** `PermissionTests` assertion passes **vacuously**, for any input | `.venv/Scripts/python.exe -m pytest tests/test_achat_state.py tests/test_achat_exitcodes.py -q -rs`; probe calling `achat.monitoring.state.measure_permissions` on three roots | `50 passed, 5 skipped, 38 subtests passed`; the five ids are `test_achat_state.py:494,508,516,521` and `test_achat_exitcodes.py:139`, all POSIX-only. `os.name = 'nt'`; `measure_permissions` → `DEGRADED` for a default root, for `chmod 0o755`, **and for `chmod 0o700`** → the ENFORCED and DEGRADED directions are indistinguishable, so `test_a_root_that_grants_group_or_other_access_is_degraded` cannot fail for its stated reason | `developer` when reopened; evidence by a second `tester`; `itso` review |
| **S-7** | minor | A live per-run token is committed at `docs/tasks/L7.md:30`, and the review record published the same literal a **second** time | `grep -n 'token=' docs/tasks/L7.md`; `git grep` for the literal | `docs/tasks/L7.md:30` → `Serving http://127.0.0.1:8734/?token=<32 hex characters>`. Every other document uses `<32 hex characters>`: `docs/monitoring.md:106`, `docs/releases/v2.3.0.md:77`, `docs/tasks/acpgen-v2.3.0.md:118`, `docs/design/gui-root.md:80`. Per-run only (`acpgen/gui.py:165 secrets.token_hex(TOKEN_BYTES)`, constant-time compare at `:273`), so inert — but it is a bearer value for a local surface that renders transcripts | `documentalist` (both files) |
| **S-8** | minor | `CVE-2018-20225` (CVSS **7.8** HIGH) applies to the installed `pip 26.2.1`; advisory remediation is the warning added in **21.1**, which 26.2.1 carries, so it is not a blocker on its own — but the control that would *prove* the mitigation (a hash-pinned install) is exactly what `IT-11` withholds | NVD `?cveId=CVE-2018-20225`; `?cpeName=cpe:2.3:a:pypa:pip:26.2.1:…` (control `19.2`); EPSS `api.first.org/data/v1/epss?cve=CVE-2018-20225` | `pypa:pip:*` range, no fix version; `vulnStatus: Modified`; **cpeName control**: 26.2.1 → `totalResults 1`, 19.2 → `totalResults 5` (the instrument discriminates). EPSS `0.0178` (79th pct, 2026-12-04). Advisory text: "Upgrade pip to 21.1 or higher … reported that this is intended functionality" | `developer` (lock) / `itso` (record) |
| **S-9** | minor (refines prior F-6) | The **key stage** is exact membership after `lower()`: no hyphen variant is key-masked, and a widening to `cookie` does **not** close `redact({"set-cookie": …})` | in-memory membership probe; and a **temp copy** of the package with `cookie` planted in the authority (`…\Temp\itso-scratch\widen`, same source, one constant changed) | `'api-key'.lower() in SECRET_KEYS` → **False**; `'api_key'` → True; `'API_KEY'` → True. Widened copy: `redact_text('set-cookie: session=opaque')` → `'set-cookie: ***REDACTED***'` (pattern stage, via `KEY_PREFIX = [A-Za-z0-9_-]*`) **but** `redact({'set-cookie': 'session=opaque'})` → **unchanged** (key stage). Widening alone satisfies the plan's sentence for the text form only | `developer` + `spec_specialist` |
| **S-10** | informational (corrects the prior consultation) | The prior record's NVD instrument — `virtualMatchString` with an explicit version — **does not discriminate**; its per-package `totalResults: 0` results are void as controls | `virtualMatchString=cpe:2.3:a:pytest:pytest:8.0.0:…` and `…pygments:2.17.0:…` (both known-affected) | both → `"totalResults":0`. My re-measurement uses `cpeName` **with a per-package positive control**; validated instruments: `ruamel.yaml` (`0.15.0` → 1), `setuptools` (`65.5.0` → 3), `pypa:pip` (`19.2` → 5), `python:python` (`3.11.0` → 32). Invalid product names (control returns 0) for `pytest`, `pygments`, `colorama`, `packaging`, `pluggy`, `iniconfig` — those conclusions rest on keyword search and the shipped advisories instead, and are labelled as such in 5.8 | `itso` |
| **S-11** | informational | The note's `C12`/`IT-10` wording "red on absent and on stray" is true only for a stray that carries a **declared prefix** | as `S-4` | absent, renamed, reworded, duplicated, wrong-Part and declared-prefix strays all redden; a novel-title security heading does not. `docs/tasks/spec-blob-pin.md` §5 step 3 also institutionalises this: it updates the table only "if the move touched a heading the set names" | `documentalist` + `tester` |
| **S-12** | minor | No fixture anywhere in the repository encodes an argv-**array** `command`, which is why the leak survived a green suite | `grep -rn '"command": *\[' tests/`; `grep -rho '"rawInput": *{[^}]*}' tests/` | **0** matches in `tests/`; the only occurrence in the whole tree was the review record itself | `tester` (`T3`'s builder) |

**What I confirm holds under attack.** Default-deny spawn: `sandbox.py:142 spawn_env`
applies `minimal_env` then only `DISPLAY_VARIABLES`, refusing anything else rather
than dropping it; `ENV_ALLOWLIST` is exactly the eleven names `§19` lists. The `T2c`
set-equality test is real (`tests/test_orchestration_sandbox.py` → **30 passed, 36
subtests**). The managed-agent row is not a second leak: `__main__.py:213` and
`sandbox.py:217` both pass `" ".join(command)` into `mask_command`, so the argv array
is joined **before** masking there (`mask_command("deploy --password hunter2")` →
`'deploy --password ***'`). `redact()` is the single gate for all four rendering
surfaces (`views.py:41`, `transcripts.py:_render_record:899`, `monitor.py:396`,
`external.py:52,252`) — one code path, so one defect, not four. The registry directory
is `0700` and `state.sqlite3` is `0600` (`state.py:49,57`), which also makes the
transcript sub-directories unreachable to other users even though `TranscriptWriter`
does not chmod them.

#### 2A.2 Condition and `IT` rows I can measure at this commit

| Row | Note claims | My state | Evidence |
| --- | --- | --- | --- |
| `C4` redaction invariant | closed | **NOT closed** — false for the argv form (`S-1`), and the `§4.8` `set-cookie` requirement is not delivered (`S-2`) | probes in `S-1`, `S-2` |
| `C9` verdict at the frozen blob | open | **open, and now adverse** — this section is the verdict at `39d7620b`/3074; it is withheld | pin rows above |
| `C12` reviewed-blob pin | open | **open** — the sha256/line constant is right (`39d7620b…`/3074) and the key-set half is genuinely closed-world, but the heading half is not (`S-4`) and `R-A-03` is outside the enumerated set | `S-4` |
| `IT-1` enumerated set | closed, reproduced | `closed` | `grep -n '^| *`\?IT-' docs/tasks/plan-hygiene.md` → 11 rows |
| `IT-2` `file_mode_ok` correction | closed | `closed` — `FileModeTests` runs **unskipped**: `3 passed, 26 deselected` | `pytest -k FileMode tests/test_acpgen_discovery_live.py` |
| `IT-3` at-rest permission | open | **open, correctly — and worse than stated**: the single non-skipped assertion is vacuous on win64 | `S-6` |
| `IT-4` `BLK-POSIX-MODE` duplication | closed | `closed` — 4 lines in 3 modules | `grep -n BLK-POSIX-MODE acpgen/*.py` → `config.py:16,262`, `deploy.py:27`, `log.py:9` |
| `IT-5`, `IT-6` display refusal / run-scoped grant | closed | `closed` on the env half I can measure; a real ACP child was not started | `sandbox.py:142-155`; `test_orchestration_sandbox.py` 30 passed |
| `IT-9` one redaction invariant | closed | **NOT closable** — the four surfaces share one path (good) but the norm does not cover the argv form and the plan's `set-cookie` sentence is unmet | `S-1`, `S-2` |
| `IT-10` pin mechanism | open for the review | **open, and adverse** — mechanism present and green, set not closed-world, `R-A-03` outside the enumerated set | `S-4`, `S-11` |
| `IT-11` advisory + hash-pinned lock | open | **open** — no hash pins, no `oracledb`, no advisory record; the consultation is now performed in 5.8 but is **not** committed | `S-5` |

`IT-1`–`IT-11` closure state, summarised: **`IT-1`, `IT-2`, `IT-4`, `IT-5`, `IT-6`
closeable on the evidence above; `IT-3`, `IT-9`, `IT-10`, `IT-11` cannot close; `IT-7`,
`IT-8` are document-class and outside this dimension.**

#### 2A.3 Which controls actually redden

| Control | Reddens? | Evidence |
| --- | --- | --- |
| Authority sha256 + line count | **yes**, by construction (comparison against a literal). No planted control exists, and none can without a write | `tests/test_spec_blob_pin.py` → 24 passed, 21 subtests. `git diff --stat fc5fc24..HEAD -- spec/` empty confirms the pin is current |
| Enumerated **heading** set | **partly** — absent, renamed, reworded, duplicated, wrong-Part and declared-prefix strays redden; a novel-title security heading does **not** | `S-4` |
| Closed **key** set | **yes, closed-world in both directions** — cardinality word ↔ list length ↔ derived detector, plus decoys that must stay unmasked | widened text with the word left at "eight": `stated 8` vs listed `9` → reddens; detector derives 9 names → disagrees with the live module → reddens; `'set-cookie'` fails `NAME_SHAPE_RE ^[a-z][a-z0-9_]*$`, so the widening must use `cookie` |
| Redaction shape set | **yes for the eight declared shapes** (`28 passed, 158 subtests`); **no coverage at all** for the argv-array encoding | `S-1`, `S-12` |
| Sandbox allowlist handed to the spawn | **yes** — set equality over the child's own environment | `test_orchestration_sandbox.py` 30 passed, 36 subtests |
| At-rest POSIX permission | **no** — every input returns `DEGRADED` on this host | `S-6` |
| Skip-set assertion | marker-only, as the tester stated: a `self.skipTest()` inside a body moves `skipped=` without reddening the set equality | `tests/test_orchestration_transcripts.py` |

#### 2A.4 The five operator decisions — residual gap and the evidence a later review must see

| # | Residual gap **as measured today** | Evidence the correction must carry for me to accept |
| --- | --- | --- |
| **D-1** (no answer given — my judgement, below) | Unchanged at HEAD: `redact()` masks per string leaf, so `["deploy","--password","hunter2"]` survives capture, read, `--raw` and render (`S-1`). `BLK-REDACT-ARGV-VALUE` exists **only** in the review record (`grep -rl … --include=*.py --include=*.md --include=*.spec . \| grep -v review \| wc -l` → **0**); `tests/test_orchestration_redaction.py` has no argv fixture (`S-12`) | Either (a) a fix in `orchestration/transcripts.py` that treats a `--flag` element followed by a value element as shape 5, with **one positive fixture per flag spelling and one prose negative**, plus a red-before-green mutant, and `C4` re-closed in the note; or (b) an explicit `BLK-REDACT-ARGV-VALUE` **declared in the code, the note's blocked-items table and the residue register**, with the norm sentence that admits it and a re-pin. Under my fail-closed posture, (b) requires the operator's explicit, time-bound acceptance — I will not manufacture one. The outcome must be measurable as `redact({"command": ["deploy","--password","hunter2"]})` → masked, or as a registered residue |
| **D-2** (widen the closed key set) | No spec write: `git diff --stat fc5fc24..HEAD -- spec/` empty; `grep -c 'cookie' spec/acpgen_and_monitor.spec` → **0** (exit 1). Three constraints the correction must respect, all measured: `cookie` passes `NAME_SHAPE_RE` but `set-cookie` **does not**; the cardinality word is stated twice (`grep -c 'closed, eight'` → 2 — names and shapes), and only the **names** one may move (`CARDINALITY_CLAUSE closed, ([a-z]+) names`); and a widening to `cookie` still leaves `redact({"set-cookie": "opaque"})` unmasked at the key stage (`S-9`) | A spec write landing `cookie` (or an equivalent) in `R-A-03`, the cardinality word updated to match, the pin constants and `PINNED_COMMIT` re-measured in the same landing, the note quoting both sha256 values and both line counts before and after, **and** the now-reddening `tests/test_orchestration_redaction.py:699-705` assertion replaced by a masked expectation. Because `R-A-03` sits under `### 16.8` — outside the enumerated heading set (`S-4`) — I also require either `16.8` added to `DECLARED_HEADINGS` or a closed-world rule, otherwise the only gate on that write is the sha256 |
| **D-3** (fix the spawn to the sandbox path) | Unchanged: `__main__.py:417 Path.cwd()` → `:304` → `:210` → `acp.py:52 Popen(cwd=self.workspace)`; `sandbox.py:220` records the path and starts nothing; `docs/tasks/acpgen-v2.3.0.md:359` still asserts the contrary; `docs/monitoring.md` never mentions `cwd` (`grep -c -i cwd` → **0**) | A run-scoped workspace (a `workspace` column on `runs`, or resolution from the managed row) proven by a test that **records the child's actual `cwd`** — not by an assertion on a constructor argument — for a sandbox run and for an ordinary run; plus the two documents corrected, with `docs/tasks/acpgen-v2.3.0.md:359` no longer claiming worktree containment. This is a **code-only** fix: the authority already says "cwd = the sandbox path", so the blob need not move, and `PINNED_COMMIT`'s blob check stays green |
| **D-4** (complete and hash-pin the lock) | `requirements.lock` is 9 lines, **0** hash pins, **0** `oracledb`, line 1 an editable VCS pin to `e199c134…`; `requirements.txt` is one comment; no advisory record exists (`S-5`) | A lock whose every distribution carries `--hash=sha256:…`, installed in a scratch venv with `--require-hashes` (command and output in the note), with the `oracledb` question decided explicitly (present, or recorded as an approved runtime-supplied seam) and the editable VCS pin either removed or itself hash-pinned; and the advisory record committed as a file carrying source, feed and UTC timestamp per source. My 5.8 is an input to that record, not a substitute for it |
| **D-5** (re-accept `BLK-POSIX-FIXTURE` for v2.3.0) | The acceptance expired at the boundary and has not been re-accepted in this tree. My measurement sharpens the subject: not only are the five POSIX ids skipped, the one non-skipped `PermissionTests` assertion is **vacuous** (`S-6`) | A re-acceptance in my own words, time-bound, whose text (i) names both subjects — the `tests/test_acpgen_discovery_live.py` `conn.yaml` fixture defect and the unasserted at-rest permission verdict — and (ii) carries the reopen trigger "first POSIX run at default umask, at a pinned commit, 0 failures / 0 errors **and** asserting `PERMISSIONS_ENFORCED`". I cannot draft that re-acceptance for the operator; I can only state that it is not in the tree, so the release gate is currently **blocked**. Note also that the vacuity I measured means a win64-only "permission control green" claim is not evidence at all |

**My judgement on D-1, since none was given.** Fail closed. The leak is real in the
stored artifact — the worst place for it, because the JSONL is the durable copy — and
the residue is not registered anywhere the code or the note can find it. A secret that
reaches disk is not made safe by the fact that the fixture that would have caught it
does not exist. I will accept **either** a fix **or** a registered, operator-accepted
residue; I will not accept silence.

#### 2A.5 Re-review owed at the new blob — and what does not carry over

The standing rule in `AGENTS.md` is a blob rule, and it decides this precisely:

- **D-2's widening is a write that touches the security clause set.** `R-A-03` is the
  closed key set and the closed shape set; `§16.5` and `§19` are enumerated, and
  `### 16.8` carries `R-A-03` itself. The moment that write lands,
  `sha256(spec/acpgen_and_monitor.spec)` changes from `39d7620b…`, and **this verdict
  is void at the new blob — nothing carries over.** Not the `C4` analysis, not the
  heading-set finding, not the key-set reading, not one line of this section. The
  clause set must be re-reviewed from the new text, with `C1`–`C13` and `IT-1`–`IT-11`
  re-derived at the new blob and every citation re-anchored **by heading, not by line**
  (my `S-4` shows `R-A-03`'s "line 1416" will slide).
- **`§19.1` may not be amended as a shortcut for D-3.** The operator chose to fix the
  spawn. If a later attempt instead rewrites `§19.1`, that is also a security-clause
  write and voids the verdict again — a second void for a defect the code could have
  fixed without touching the blob at all.
- **D-1, D-3 (as ordered) and D-5 are code or document changes.** They do not move the
  blob, so the clause-set verdict at `39d7620b` remains valid **for that text**; but
  the *implementation* security verdict must be re-issued at the new commit, because
  the code under review changed. Concretely: `PINNED_COMMIT` stays `fc5fc24` and its
  two `git show` assertions stay green, while I re-measure `redact()`, the spawn `cwd`
  and the documents at the new SHA.
- **D-4** is a lock and a record change: no blob movement, but `IT-11` cannot close
  until the record is committed and the lock is hash-pinned, and the consultation must
  be re-performed for the **new** commit's installed set, not inherited from 5.8.
- **`C9` stays open until a verdict at the new blob is *granted*.** An adverse verdict
  does not discharge `C9`; only a granted one does.

#### 2A.6 What would change my verdict to granted

1. `redact()` masks the argv-array flag shape, **or** `BLK-REDACT-ARGV-VALUE` is
   registered in code, note and residue table with a time-bound operator acceptance.
2. `R-A-03`'s closed key set widened per D-2, the two `set-cookie` assertions inverted,
   the pin re-measured in the same landing, and a fresh verdict granted at the new blob.
3. The spawn's `cwd` proven by a recorded child `cwd`, and the two documents corrected.
4. The heading set made closed-world for security titles — at minimum `### 16.8`
   enumerated, since it carries `R-A-03`.
5. `IT-11` closed on a hash-pinned lock plus a committed advisory record.
6. A POSIX run asserting `PERMISSIONS_ENFORCED`, or an explicit re-acceptance of
   `BLK-POSIX-FIXTURE` for `v2.3.0` in the operator's words with the reopen trigger.

#### 2A.7 Not verified by the ITSO, and why

- **A real `vibe-acp` / `codex-app-server` child.** No ACP server on this host, so I
  did not observe whether a real agent encodes `rawInput.command` as a string or an
  array. `S-1`'s reachability is therefore a statement about the **detector**, which is
  shape-agnostic by contract, not about an observed agent payload (`S-12`).
- **Any POSIX result.** win64 only. The whole `BLK-POSIX-FIXTURE` subject, the at-rest
  permission verdict, and the `chmod 0600` best-effort in `TranscriptWriter.capture` are
  unmeasured here. My `S-6` is a win64 statement that the control is *vacuous here* —
  it is not a POSIX result.
- **The `oracledb` runtime path.** No Oracle connection, no credential, no live query.
  Whether the product's database path needs a driver the lock omits is a
  `dba_dwh_specialist` question, not mine; I only record that the lock names none.
- **CISA KEV per-CVE absence.** The primary feeds refuse automated access; the tool
  instructs me not to route around that. CISA's own published repository feed was
  reachable and read (`catalogVersion 2026.12.04`, `dateReleased 2026-12-04T18:49:17Z`,
  `count 1814`) but the payload is **truncated at ~32 KB**, so I could **not** establish
  per-CVE absence by grep. Recorded as a documented gap, per my profile. The conclusion
  is limited accordingly.
- **OSV per-package enumeration.** `api.osv.dev/v1/vulns/<id>` is readable and I used
  it; the per-package list page is JavaScript-driven and returns only chrome, and
  `osv-vulnerabilities.storage.googleapis.com` refuses automated access. So OSV is a
  *confirmation* channel here, not an *enumeration* channel.
- **A rendered GUI, a real terminal, a browser, a non-loopback interface.** Unchanged
  from the earlier attempt and outside my dimension.
- **`.acp-orchestrator/` and `build/previews/**`.** Excluded by the plan's own rule.

#### 2A.8 Vulnerability-intelligence consultation

Scope: the **installed** set — `acpgen 2.3.0` (editable, this tree) plus `colorama
0.4.6`, `iniconfig 2.3.1`, `packaging 26.4`, `pip 26.2.1`, `pluggy 1.7.0`, `Pygments
2.21.0`, `pytest 9.2.0`, `ruamel.yaml 0.19.1`, `setuptools 84.2.1` (`pip list
--format=freeze`) — and the runtime, CPython 3.14.7. Only package names and versions
left the host.

| Source | Feed / URL | Consulted (UTC) | Result |
| --- | --- | --- | --- |
| NVD / CVE | `services.nvd.nist.gov/rest/json/cves/2.0` — `cpeName` exact, **with a per-package positive control** | 22:49:43 – 22:52:17 | Instrument validated for `pypa:pip` (19.2 → 5), `python:setuptools` (65.5.0 → 3), `ruamel.yaml_project:ruamel.yaml` (0.15.0 → 1), `python:python` (3.11.0 → 32). Installed: `pip 26.2.1` → **1** (`CVE-2018-20225`); `setuptools 84.2.1` → **0**; `ruamel.yaml 0.19.1` → **0**; CPython 3.14.7 → **3** (`CVE-2009-2625`, `-2940`, `-3720`), all matched through a wildcard `python:python:*` CPE, i.e. **false positives refuted on inspection** |
| NVD keyword search | same, `keywordSearch` | 22:51:20 – 22:54:01 | `colorama` → **0**; `iniconfig` → **0**; `pluggy` → 2, both ActualBudget (noise); `ruamel` → 1 (`CVE-2019-20478`, `versionEndIncluding 0.16.7` → **not affected**, installed 0.19.1); `pytest` → 8, of which only `CVE-2025-71176` is pytest; `pygments` → 6, of which `CVE-2021-27291` (`< 2.7.4`) → **not affected**, installed 2.21.0; `packaging` → 80, all Oracle/RPM noise. Product names for `pytest`, `pygments`, `colorama`, `packaging`, `pluggy`, `iniconfig` could **not** be validated as CPEs (controls returned 0), so those rows rest on this keyword channel only |
| GitHub Security Advisories | `github.com/advisories/GHSA-6w46-j5rx-g56g` | 22:53:25 | "pytest has vulnerable tmpdir handling — Affected versions `< 9.0.3`, Patched `9.0.3`" → installed **9.2.0 is not affected** |
| OSV | `api.osv.dev/v1/vulns/<id>` | 22:49:45, 22:52:25 | `GHSA-6w46-j5rx-g56g` aliases `CVE-2025-71176`, `PYSEC-2026-1845`, "pytest through 9.0.2 on UNIX" → not affected. OSV enumeration per package unavailable (see 2A.7) |
| CISA KEV | primary feed + catalog page **refused**; CISA's own repository feed read | 22:49:37, 22:49:51, 22:49:53 | `catalogVersion 2026.12.04`, `count 1814` — payload **truncated**, per-CVE absence **not establishable**. Nothing in the installed set is a KEV candidate, and NVD's own records for both applicable CVEs carry no KEV metadata (`"kev": false`), but the provenance is substituted and the gap is a finding (2A.7) |
| EPSS | `api.first.org/data/v1/epss` | 22:53:02 – 22:53:05 | `CVE-2018-20225` → `0.0178` (79.0 pct); `CVE-2025-71176` → `0.00154`; `CVE-2026-5271` → `0.00206` |
| Vendor | PSF/CPython CPE, NVD `python:python`; Oracle CPU | 22:52:16 – 22:52:17 | CPython 3.14.7: 3 wildcard-CPE hits, all 2009, all refuted. No Oracle product is installed or declared, so nothing in the Oracle CPU set can match. MSRC and Node.js: no product in the tree |

**Conclusion.** No advisory, CVE or KEV entry applies to the **installed** set as
measured, with two qualifications I will not paper over: `CVE-2018-20225` applies to
`pip 26.2.1` by construction (its remediation ships in ≥ 21.1, which 26.2.1 has —
`S-8`), and the KEV provenance is substituted. That conclusion is about the installed
set only — **not** about the release's runtime, which `requirements.lock` does not
name (`S-5`). An unconsulted source is not a clean source, so `IT-11` still cannot
close on this table alone: it needs the committed record and the hash-pinned lock.

#### 2A.9 Where I confirm, correct or contradict the earlier attempt

- **Confirm**: the substance of F-1 (`S-1`), F-2 (`S-3`), F-3 (`S-4`), F-7 (`S-7`) and
  the `IT-11` measurement (`S-5`). I reproduced each with my own commands at `3a9a07f`,
  not at `2c957dd`, and the numbers are identical.
- **Correct (severity and framing)**: F-1 is **not** an `IT-9` trigger failure. `IT-9`'s
  reopen trigger reads "any surface prints a line whose fields `redact()` would change"
  — and `redact()` does not change this value, so the trigger is not literally tripped.
  The correct ground is plan `§4.8 T2b`, which requires the flag shape masked, plus
  `R-A-03`'s purpose sentence, plus the fact that **no residue is registered**. Stating
  it as an `IT-9` breach overstates; stating it as `T2b` unmet with an unregistered
  residue is exact, and it is still blocking.
- **Correct (method)**: the earlier consultation's `virtualMatchString` per-version NVD
  queries return `0` for **known-affected** versions too (`S-10`). A query that cannot
  redden proves nothing; my re-measurement uses `cpeName` with per-package controls, and
  I label the six packages whose product name could not be validated rather than
  reporting them clean.
- **Correct (precision)**: "the blob pin's heading set is additive-only" is right but
  incomplete in the two ways that matter for D-2 — a declared-prefix stray at another
  number **does** redden, and the clause D-2 orders widened, `R-A-03`, sits under
  `### 16.8`, **outside** the enumerated set (`S-4`). The earlier record also called the
  `T11` mechanism as a whole "structurally weak"; the **key-set half is genuinely
  closed-world** (cardinality ↔ list ↔ derived detector, plus decoys), and I would not
  want the operator to think that control needs rework.
- **Correct (sharpening)**: `IT-3` is worse than "five skipped ids". The one
  non-skipped `PermissionTests` assertion passes for **every** input on win64 (`S-6`),
  so it is vacuous, not merely incomplete.
- **Contradict**: nothing in the earlier record is contradicted on a measurement. Its
  numeral `grep -rln 'OSV\|GHSA\|advisory' docs` → 5 is now 6 because that record itself
  was committed in this range — the conclusion is unaffected.
- **Add**: `S-8` (pip CVE with a validated instrument), `S-9` (the key stage is exact
  membership, so a `cookie` widening alone does not close the dict-key form, and
  `set-cookie` fails the pin's own `NAME_SHAPE_RE`), `S-12` (no argv fixture anywhere).

**Bottom line.** At `authority@39d7620b`, 3074 lines, HEAD `3a9a07f`, on win64 CPython
3.14.7 with a clean tree: **security verdict withheld, blocking.** No exception is
granted, no risk is accepted, and no row of this section joins a blocked control with a
pass. `C9`, `C12`/`IT-10` and `IT-11` stay open; `IT-3` cannot close on this host. Every
correction above is a change to code, documents, a lock, or the authority — and the
authority one voids this verdict entirely at the new blob.

### 5.3 Reconciliation of the second pass — primary thread

Reproduced with my own commands at `3a9a07f`, clean tree, after the two sessions
returned. Where the two sessions disagree, the disagreement is named rather than
smoothed.

| Second-pass finding | Reproduced | My command and result |
| --- | --- | --- |
| `V-2`/`S-1` argv-array leak | **yes, blocking** | `redact({"command": ["deploy","--password","hunter2"]})` → unchanged; `redact_text("deploy --password hunter2")` → `deploy --password ***REDACTED***`; `render(...)` → the secret inside `rawInput.command`; `T.redact({"argv": ["tool","--token","abc123"]})` → unchanged |
| `V-3`/`S-2` `set-cookie` | **yes, blocking** | `redact_text("set-cookie: session=opaque")` → unchanged; `redact({"set-cookie": …})` → unchanged; `SECRET_KEYS` → the eight names, no `cookie`; `sed -n '688,706p' tests/test_orchestration_redaction.py` asserts the departure and explains it |
| `V-4`/`S-3` `cwd` | **yes, blocking** | `spec/acpgen_and_monitor.spec:1768` "cwd = the sandbox path"; `__main__.py:417` `Path.cwd()`; `:210 backend(workspace, …)`; `acp.py:52 Popen(…, cwd=self.workspace)`; `sandbox.py:220` `workspace=str(path)` only; `docs/tasks/acpgen-v2.3.0.md:359` claims the opposite; `docs/tasks/sandbox-env.md:228` states it correctly |
| `S-4` `R-A-03` outside the heading set | **yes, and it is the sharpest finding of this pass** | `DECLARED_HEADINGS` → 7 locators (`9.4`, `10`, `16.5`, `19`, `19.2`, B `13`, monitoring `4`); `awk` over `spec/acpgen_and_monitor.spec` → line 1416's nearest heading is `### 16.8 Live tail of the selected transcript (v1.5 — normative)`; `heading_set_delta(docs)` → `([], [], [])`, and appending `## 21. Secrets and credentials` to both texts leaves `([], [], [])` |
| `S-6` vacuous permission assertion | **yes** | `achat.monitoring.state.measure_permissions` on `0o700`, `0o755`, `0o777` and a default root → **`DEGRADED` for every input** on `os.name = 'nt'`; `test_a_root_that_grants_group_or_other_access_is_degraded` (`tests/test_achat_state.py:501`) carries **no** `skipIf` and therefore passes for any input |
| `S-9` key stage exact membership | **yes** | `redact({"api-key": "opaque"})` → kept, while `redact_text("api-key: opaque")` → masked; `redact({"api_key": …})` and `redact({"API_KEY": …})` → masked; `key_alternation(("cookie","set_cookie"))` → `set[_-]?cookie|cookie` |
| `S-12` no argv fixture | **yes** | `grep -rn '"command": *\[' tests/ --include=*.py \| wc -l` → **0** |
| `V-7` mis-cited refusal capture | **yes** | `docs/design/demo/expected/07-*.err` and `08-*.err` begin `Error: acp_model.yaml: satellite SAT_ORDER_PRODUCT_LINE has no attribute column`; `docs/tasks/acpgen-v2.3.0.md:190` and `docs/releases/v2.3.0.md:157` quote `SAT_CUSTOMER_CDC` |
| `V-11` stale changelog attribution | **yes** | `CHANGELOG.md:12` "Part A v1.12 amendment, next version" against `:110-111` "the renderer reassigned to `v1.15`" |
| `V-5` unrecorded landings | **yes** | `git rev-list --count e26062a..2c957dd` → **20** implementation landings; the note's table carries 19 commits across 18 rows; `docs/releases/v2.3.0.md:21` says "nineteen-landing plan"; `2c957dd` appears in no note, release document or `CHANGELOG.md` entry outside this record |
| Headline suite figures | **yes, twice** | `cd tests && ../.venv/Scripts/python.exe -B -m unittest discover …` → `Ran 1315 tests in 53.782s`, `OK (skipped=11)`, exit 0; `.venv/Scripts/python.exe -m pytest -q` → `1304 passed, 11 skipped, 27613 subtests passed in 58.89s` |

**The one point where the sessions differ** is the ground for the argv-array finding:
the `tester` states it as `C4`/`IT-9` "not closed", the `itso` states it as
`§4.8 T2b` unmet with an unregistered residue and explicitly declines the `IT-9`
framing, because `IT-9`'s trigger sentence ("a line whose fields `redact()` would
change") is not tripped by a value `redact()` leaves alone. Both are correct about the
defect; **the `itso`'s ground is the more precise one and this record adopts it**: a
`closed` label on `C4` is nonetheless wrong, so the note must move `C4`/`IT-9` to
`open` either way.

## 6. Operator disposition — the five decisions, answered

The five decisions were asked in revision 1 and have been answered by the
operator. Every answer is a **choice made**, not a delivery: at `3a9a07f` none of
the four implementation corrections is in the tree (§0 item 2). This section
converts each answer into a numbered correction (`K-1`–`K-5`) and states the gap
measured today plus the evidence a later review must see.

| # | Question of revision 1 | Operator answer | State at `3a9a07f` | Correction |
| --- | --- | --- | --- | --- |
| D-1 | The argv-array secret leak (`F-1`) | *no answer given — use judgement* | unchanged; no residue registered anywhere | **K-1** (this record's judgement, 6.2) |
| D-2 | Plan §4.8 requires `set-cookie: …` masked; `R-A-03`'s closed eight-name set makes it unsatisfiable. Which side moves? | **widen the closed key set in the authority** (spec write, re-pin, ITSO re-review) | no spec write; `git diff --stat fc5fc24..HEAD -- spec/` → empty; `grep -c cookie spec/acpgen_and_monitor.spec` → 0 | **K-2** |
| D-3 | §19.1 states `cwd` = the sandbox path; the spawn uses the console workspace | **fix the spawn to use the sandbox path** | `__main__.py:417` still `Path.cwd()`; the note still claims the opposite | **K-3** |
| D-4 | `IT-11`: the consultation is performed but uncommitted, and the lock has no hash pins | **complete and hash-pin the lock before the boundary** | lock untouched since `b8e95cc`; 9 lines, 0 pins, no `oracledb`; no record file | **K-4** |
| D-5 | `BLK-POSIX-FIXTURE` expires at this boundary and blocks the `v2.3.0` branch | **re-accept explicitly for `v2.3.0` with the reopen trigger** | both documents still say the acceptance "expires at the implement boundary" | **K-5** |

### 6.1 Correction scope — what each correction must touch, measured

**K-1 — the argv-array secret.** Both second-pass sessions and the first pass
measured the same defect: `redact()` masks per string leaf, so `["deploy",
"--password", "hunter2"]` survives capture, the read gate, `--raw` and the
`UPDATE` render path, and `tests/` contains no such fixture (`grep -rn '"command":
*\[' tests/ --include=*.py | wc -l` → **0**). Scope: one positional rule in
`orchestration/transcripts.py` (an element that is a secret flag, matched through
the existing derived alternation, masks its successor); one positive fixture per
flag spelling plus one prose negative; one red-before-green mutant; `C4`/`IT-9`
re-closed in the note. Because `R-A-03`'s shape 5 is written as a `key = value`
assignment and says nothing about two adjacent elements, the normative sentence is
the honest way to make the rule binding — and **K-2 is already writing that
sentence's neighbourhood**, so both land in one spec write and one re-pin (6.2).

**K-2 — `set-cookie`.** Three measured constraints decide the shape of this
correction, and none of them is negotiable with the current tests:

| Constraint | Measurement |
| --- | --- |
| The name must satisfy the pin test's name shape | `tests/test_spec_blob_pin.py:131` `NAME_SHAPE_RE = ^[a-z][a-z0-9_]*$`, asserted at `:575` — a hyphenated `set-cookie` literal **fails**; `cookie` passes |
| The name must stay inside `achat`'s wider set, or the differential reddens | `tests/test_orchestration_redaction.py:621` requires `set(transcripts.SECRET_KEYS) ⊆ set(achat_redact.SECRET_KEYS)`; `achat/monitoring/redact.py` already carries `cookie` **and** `set-cookie`, so `cookie` is admissible |
| The cardinality word must move with the list | `CARDINALITY_CLAUSE` (`closed, ([a-z]+) names`) is stated **twice** — once for names, once for shapes — and only the names word may change; `stated_cardinality` compares it with the list length, and the detector derives its set from the same list |

Admissible delivery: add **`cookie`** to `R-A-03`'s enumerated list, move the names
cardinality word, keep the shapes word, and let the derived alternation mask
`set-cookie:`/`set_cookie:`/`setcookie:` in text (measured on a widened copy by the
ITSO: `redact_text('set-cookie: session=opaque')` → `'set-cookie: ***REDACTED***'`).
The **dict-key** form needs one more decision, and the correction must state which
it takes: normalise `-` to `_` in the key stage so `{"set-cookie": …}` closes too,
or keep the exact-membership key stage and record the hyphen-family key residue in
`BLK-REDACT-OPEN-KEYS`, whose row must then name it. Also in scope: invert the two
`set-cookie` expectations at `tests/test_orchestration_redaction.py:699-705`, move
`AUTHORITY_SHA256`/`AUTHORITY_LINE_COUNT`/`PINNED_COMMIT` deliberately, quote both
sha256 values and both line counts in the note, and re-anchor every citation by
heading. **`### 16.8`, which carries `R-A-03`, is not in
`DECLARED_HEADINGS`** (`S-4`), so the correction must also enumerate it — otherwise
the only gate on the write that voids the security verdict is the sha256.

**K-3 — the spawn's `cwd`.** `__main__.py:417` resolves the workspace once from
`Path.cwd()`; `execute_step` hands that to the backend; `acp.py:52` starts the child
in it. `sandbox.py:220` records the sandbox path on the managed row and starts
nothing. Scope: give a sandbox run a run-scoped workspace (a `workspace` column, or
resolution from the managed row at `__main__.py:208`, which today consults it for the
environment only), and prove it by **recording the child's own `cwd`** — the `T2c`
pattern, which already asserts set equality on the child's environment. The current
tests do not stand in the way: `_execute` in `tests/test_orchestration_sandbox.py`
passes the console workspace to `execute_step` and no test asserts the child's
directory. Then correct `docs/tasks/acpgen-v2.3.0.md:359`, drop the residue from
`docs/tasks/sandbox-env.md` (§19.1 already says the right thing, so **the blob must
not move for this**: an amendment to §19.1 would void the ITSO verdict a second
time for a defect the code can fix), and add the missing `cwd` sentence to
`docs/monitoring.md` (`grep -c -i cwd` → 0 today).

**K-4 — the lock and the advisory record.** Scope: a `requirements.lock` whose every
distribution carries `--hash=sha256:…`, with the editable VCS pin (`-e
git+…@e199c134…`) removed or itself pinned, the `oracledb` question decided
explicitly rather than left silent (`grep -ci oracledb` → 0 while the product's
database path exists), `requirements.txt` made a real input rather than one comment
line, the install proven with `--require-hashes`, and the consultation committed as
a file carrying source, feed and UTC timestamp per source. The second pass's
consultation (5.8) is an **input** to that record, not a substitute: it is not
committed, its KEV provenance is substituted, and it was performed for this commit's
installed set, which the correction will change.

**K-5 — re-accepting `BLK-POSIX-FIXTURE`.** This is the operator's text to write, in
the ITSO's terms: both subjects named (the `tests/test_acpgen_discovery_live.py`
`conn.yaml` fixture defect **and** the unasserted at-rest permission verdict), the
expiry moved from "the implement boundary" to `v2.3.0`, and the reopen trigger kept
verbatim ("first POSIX run at default umask, at a pinned commit, 0 failures / 0
errors and asserting `PERMISSIONS_ENFORCED`"). Two live sites must change with it —
`docs/tasks/acpgen-v2.3.0.md` §5 and `docs/releases/v2.3.0.md` §7 still say the
acceptance "expires at the implement boundary … blocks the `v2.3.0` release", which
is now self-refuting. One measured sharpening the re-acceptance must absorb: the
single non-skipped `PermissionTests` assertion
(`tests/test_achat_state.py:501`) passes for **every** input on win64 (`S-6`), so a
win64 "permission control green" claim is not evidence and the re-acceptance must
not rest on it.

### 6.2 The two judgements this record makes

1. **D-1 — fix it, do not register it.** The operator left the choice open. The
   leak is in the durable artifact (the stored JSONL, and `--raw`), the residue is
   registered nowhere the code or the note would find it, and the fixture that would
   have caught it does not exist. A registered residue would need a time-bound
   operator acceptance that the operator has not given, so the reviewers cannot
   manufacture one: `K-1` is a fix.
2. **One spec write, one re-pin, one re-review — not two.** `K-1` needs a normative
   sentence beside `R-A-03`; `K-2` needs `R-A-03`'s list widened. Landing them in one
   write costs one void of the ITSO verdict and one re-review at the new blob, which
   `AGENTS.md`'s blob rule requires anyway. Landing them separately would void the
   verdict twice for the same text. The spec gate is currently **FAIL** and the
   security set **withheld** at `39d7620b`; a fresh verdict is owed at the new blob
   whatever the correction's size.

### 6.3 What the corrections must not do

- **Do not amend §19.1** as a shortcut for `K-3`; the operator chose the spawn.
- **Do not fix the POSIX fixture or the at-rest permission control**; `OQ-1 = A`
  excludes it and `K-5` re-accepts rather than repairs.
- **Do not treat a green suite as evidence for `K-1` or `K-2`**: the suite is green
  at `3a9a07f` *with* both defects, by construction (`S-2`, `S-12`).
- **Do not carry any part of the `39d7620b` verdict over** to the new blob (5.x,
  `2A.5`).

## 7. The consolidated blocking set

Everything below blocks acceptance of this task branch. It is the implement step's
work list, not a second opinion: each row is a measurement in §1–§5.

| # | Blocking item | Owner | The evidence that closes it |
| --- | --- | --- | --- |
| **K-1** | argv-array secret leaks to the stored JSONL and the `UPDATE` render (`V-2`, `S-1`) | `developer` + `spec_specialist` | `redact({"command": ["deploy","--password","hunter2"]})` masked; one fixture per flag spelling; a mutant that reddens |
| **K-2** | plan §4.8's `set-cookie` requirement undelivered (`V-3`, `S-2`); the clause it widens is outside the pinned heading set (`S-4`) | `spec_specialist`, `developer`, `itso` re-review | widened list + cardinality word; both entry points masked (or a named residue); `### 16.8` enumerated; pins moved deliberately; verdict granted at the new blob |
| **K-3** | `§19.1`'s `cwd` contradicted by the spawn and by the note (`V-4`, `S-3`) | `developer`, `documentalist` | a recorded child `cwd` for a sandbox run and for an ordinary run; the two documents corrected; `docs/monitoring.md` gains the sentence |
| **K-4** | `IT-11` undelivered: no hash pins, no `oracledb` decision, no committed advisory record (`V-1`, `S-5`, `S-8`) | `team_lead` coordinates, `developer`, `itso` signs | a hash-pinned lock installed with `--require-hashes`; the record committed with source, feed and timestamp |
| **K-5** | `BLK-POSIX-FIXTURE` expired at this boundary and not re-accepted; the at-rest control's one non-skipped assertion is vacuous (`S-6`) | operator writes, `itso` records | the re-acceptance text in note §5 and release §7, expiry moved to `v2.3.0`, trigger unchanged |
| **K-6** | `C9`, `C12`/`IT-10`, `IT-11`, `IT-3` cannot close (`V-1`, `S-4`, `S-6`) | `spec_specialist` + `itso` | a **granted** verdict at the new blob; `C9` is not discharged by an adverse one |
| **K-7** | two landings are recorded nowhere and one numeral is wrong: `2c957dd`, `3a9a07f`, "nineteen-landing plan" against 20 implementation landings (`V-5`) | `documentalist` | the note's table and `docs/releases/v2.3.0.md` name both commits and derive the count instead of typing it |

Non-blocking defects the same pass should take, all measured: `V-6` (plan §4.4's
`v1.12` numeral is 2 where the authority carries 3 — plan text, `spec_specialist`),
`V-7` (the refusal capture cited at note line 190 and release line 157 shows
`SAT_ORDER_PRODUCT_LINE`, not the quoted `SAT_CUSTOMER_CDC`), `V-8` ("one atomic
publication" is true only when `out/` does not exist), `V-9` (the skip set is
marker-only and nothing compares the run's `skipped=`), `V-10`/`S-11` (`C12`'s
"stray reddens" holds only for a declared prefix), `V-11` (`CHANGELOG.md:12` still
attributes the renderer to `v1.12`), `V-12` (six files outside the declared owned
sets), `V-13` (the note's figures do not name their model), `V-14` (a grep count is
stale), `S-7` (the per-run token is published in `docs/tasks/L7.md:30` and was
republished by the first pass of this record — corrected here), `S-9` (the key stage
is exact membership, so a `cookie` widening alone does not close the dict-key form),
`S-12` (no argv fixture anywhere), `S-10` (the first pass's NVD instrument did not
discriminate; the second pass's does).

## 8. What this record does not claim

- **No acceptance, in either pass.** The first pass returned `PARTIAL`; the second
  returned `NOT ACCEPTED`; both security passes withheld. The review is not an
  approval and closes neither `C9` nor `C12`/`IT-10`.
- **No security approval, no exception, and no "approved with open findings"
  state.** `F-1`/`V-2`/`S-1`, `F-2`/`V-4`/`S-3` and the `set-cookie` gap are open at
  this blob, and the operator's four decisions are made but unimplemented.
- **No claim that the corrections will be accepted when they land.** §6.1 states
  what the evidence must show; whether it does is the next review's measurement, and
  `K-2`'s write voids this record's security verdict entirely at the new blob.
- **No POSIX result.** Every suite numeral here is win64 only; the fixture defect
  and the at-rest permission control remain `BLK-POSIX-FIXTURE` and `IT-3`, and the
  at-rest control's one non-skipped assertion is vacuous on this host (`S-6`).
- **No browser, terminal, database or ODT claim** beyond what §1.5, §2.4 and 5.7
  say.
- **No second opinion on the plan's scope decisions.** This record measures the
  diff against plan v7; it does not reopen the plan.
- **No claim that the numerals not re-run are wrong.** Anything not listed in §3 or
  5.3 is "claimed by" the role that measured it, or not measured at all.

## 9. Review step 3 — the implement pass (`1fae4ea..HEAD`), decision `NOT ACCEPTED`

This section is the third review pass, run after the implement step that closed
`K-1`, `K-2`, `K-3`, `K-4`, `K-5`, `K-7` and the non-blocking rows. It is the
raw contribution of three readers for the task-note owner: an independent
`tester` session (verdict **PARTIAL**), an independent `itso` session (verdict
**WITHHELD**) and the primary thread's own measurements. Where the three agree
the row says so; where one reader measured something the others did not, it is
attributed.

### 9.0 The decision, and what it rests on

**`NOT ACCEPTED`. Three blocking findings, none of them a rejection of the
work's substance.** Five of the six implement rows are closed with evidence,
the suite is green on the acceptance host, and every numeral this pass claims
for the blob and the locks reproduces. What blocks is one **incomplete
deliverable** (`B-1`: the advisory record consults three of the six sources its
own role profile requires, and its headline claim is falsified by a source it
did not consult), one **missing governance sentence** (`B-2`: the two
redaction residues carry no time-bound acceptance, unlike `BLK-POSIX-FIXTURE`),
and `K-6`, which no implement pass can close: the security verdict at
`authority@8fc1bd41` is **withheld**, so `C9`, `C12`/`IT-10` and `IT-11` stay
open.

### 9.1 Base of measurement

| Key | Value | Command |
| --- | --- | --- |
| Reviewed commit | `5f6e1cb2058f32083cf2bd1814de83e3e440840e`, `task/acpgen-v2.3.0` | `git rev-parse HEAD` |
| Range | `1fae4ea..HEAD` = `d876aec`, `135cc4b`, `5f6e1cb`, plus the two governance landings `4621a3f`, `b593ac1` that fall inside the same window | `git log --oneline 1fae4ea..HEAD` |
| Authority blob | `8fc1bd4165e91c002b7472a2e46f6a907dd2479e4f1160438661b3de6bb0e8d5`, **3079** lines, identical on disk, at `d876aec` and at `135cc4b` | `sha256sum`, `wc -l`, `git show <rev>:spec/acpgen_and_monitor.spec \| sha256sum` |
| Previous pin | `39d7620b…`, 3074 lines at `1fae4ea`; the write is `1 file changed, 12 insertions(+), 7 deletions(-)` | `git diff --stat 1fae4ea..HEAD -- spec/` |
| Component spec | `8140ed22…`, 127 lines, unchanged | same |
| Host | win64 CPython **3.14.7** (`.venv/Scripts/python.exe`, `MSC v.1944 64-bit`, `Windows-11-10.0.26300`), WSL2 driver, `os.name=nt` | `-V`, `platform.platform()` |
| Tree state | `git status --porcelain` empty before and after every run; all mutant work in `/tmp` and the Windows temp tree | same |

### 9.2 The blocking set of §7, re-measured

| Row | Claimed | Measured state | Deciding evidence |
| --- | --- | --- | --- |
| `K-1` argv secret | closed | **CLOSED** | `redact({"command": ["deploy","--password","hunter2"]})` → `['deploy','--password','***REDACTED***']`; five flag spellings masked, the inline `--password=hunter2` form masked by the pattern stage with the flag left visible, one prose negative and one `--help` negative stay readable; capture (`transcripts.py:408/410`), the read gate (`views._redacted`), the GUI reset (`monitor.py:396`) and the `UPDATE` render all mask. Against the real parent (`git show 1fae4ea:orchestration/transcripts.py` in `/tmp`), all five spellings stay clear: red-before-green **measured on production code**, not only on a test-local copy |
| `K-2` one spec write | closed | **CLOSED** | one commit touches `spec/` (`d876aec`); `cookie` added, names word `eight`→`nine`, shapes word unchanged at eight, the argv sentence stated, `### 16.8` now the eighth declared locator; `SECRET_KEYS` still derived from `R-A-03` with `WorkflowError` on an unreadable or duplicated item; the pin reddens on a perturbed blob, a perturbed constant, a declared-prefix stray and a renamed key (five mutations, `/tmp` clone) |
| `K-3` sandbox `cwd` | closed | **CLOSED** | `__main__.py` resolves the row once and hands `resolve_contained(workspace, row["path"])`; the child's **own** `os.getcwd()` recorded through the real transport for a sandbox run and an ordinary run; the containment refusal executed by hand (`/tmp/elsewhere` → `The sandbox path escapes build/worktrees/.`); narrower, never wider |
| `K-4` lock and advisories | closed | **PARTLY — see `B-1`** | pins: 8/8 and 5/5, no editable or VCS line; all **13** declared digests equal the PyPI file digests of the declared versions (independent check); both locks resolve and install under `--require-hashes` with `--ignore-installed`; a tampered `colorama` hash is refused with `THESE PACKAGES DO NOT MATCH THE HASHES`. The **record** is what fails: three of six sources |
| `K-5` `BLK-POSIX-FIXTURE` | closed | **CLOSED** | both live sites moved (`docs/tasks/acpgen-v2.3.0.md`, `docs/releases/v2.3.0.md` §7), expiry moved to `v2.3.0`, trigger verbatim, both subjects kept distinct, `S-6`'s vacuous win64 assertion recorded as absorbed and not relied on |
| `K-6` granted verdict | not claimed | **OPEN** | `B-3` |
| `K-7` landings and numeral | closed | **CLOSED** with a stale total | `2c957dd` and `3a9a07f` named in both documents; `git rev-list --count e26062a..2c957dd` → 20 and `grep -c ' docs(review)'` → 2 reproduce; the total is stale at HEAD (`N-7`) |
| `V-6`, `V-7`, `V-8`, `V-11`, `V-13`, `V-14`, `S-7`, `S-12` | closed | **CLOSED** | plan numeral 8/3 at two sites; the refusal citation now quotes `SAT_ORDER_PRODUCT_LINE`; "atomic on a first publication only"; the changelog's `v1.15` attribution; the model named; the grep count at 9; the token replaced by `<32 hex characters, redacted>` with `git grep` → 0; `ArgvArrayTest`, 5 ids / 16 tests |
| `V-9`, `V-10`/`S-11`, `V-12`, `S-9` | closed | **CLOSED AS A RECORD, NOT FIXED** | the note discloses each limit and the measurement behind it: a body-level `self.skipTest` moves `skipped=` without reddening the marker pin (measured: `OK (skipped=1)` with the gate green); a novel-title security heading is invisible to the locator set and moves only the sha256; the six files outside their declared owned sets reproduce; the dict-key hyphen family stays unmasked by design and is named in the `BLK-REDACT-OPEN-KEYS` row |

### 9.3 Blocking findings

| # | Severity | Finding | Evidence | Owner / what closes it |
| --- | --- | --- | --- | --- |
| **B-1** | **blocking** | **The committed advisory record consults three of the six sources `agents/itso.md` §1 makes mandatory, and its headline claim is falsified by one of the three it omits.** Plan §5.2 `CAR-2` names the required set as "OSV/NVD/GHSA/KEV, with source, feed and timestamp"; `docs/dependency-advisories.md` carries OSV, GHSA and KEV, and **`grep -c 'NVD\|EPSS' docs/dependency-advisories.md` → 0**. NVD answers **1** for a distribution in the lock: `cpe:2.3:a:pypa:pip:26.2.1` → `totalResults: 1`, `CVE-2018-20225`, `vulnStatus: Modified`, CVSS v3.1 **7.8** `AV:L/AC:L/PR:N/UI:R/S:U/C:H/I:H/A:H`, tagged `disputed`, NVD's range `pypa:pip:*` with no fix version. EPSS `0.0178`, percentile `0.790130`, `2026-12-04`. KEV: not listed | measured this pass: `curl` to `services.nvd.nist.gov/rest/json/cves/2.0?cpeName=…pip:26.2.1` (2026-12-06T00:46:20Z), the CVE record itself, `api.first.org/data/v1/epss`, the KEV catalog (`grep -c CVE-2018-20225` → 0). The `itso` session reproduced the three zeros the record does carry and reached the same conclusion | `developer` (record) + `itso` (verdict). Closes with NVD/CVE and EPSS rows carrying feed and UTC stamp, a `CVE-2018-20225` row stating its disputed status, its `--extra-index-url` precondition and the mitigation that a substituted wheel fails the hash gate, and the vendor-channel gap stated as a gap. **The claim "zero advisories … for all 13 pinned distributions" cannot stand** |
| **B-2** | **blocking (governance)** | **The two redaction residues are registered but not accepted in the ITSO's terms.** `BLK-REDACT-OPEN-KEYS` and `BLK-REDACT-PROSE-VALUE` carry a description and a reopen *condition*, with **no expiry and no operator acceptance text** — unlike `BLK-POSIX-FIXTURE`, which the operator re-accepted for `v2.3.0` with a trigger. `agents/itso.md` §3 admits no "approved with open findings" state, so a residue that blocks nothing today blocks the verdict | `docs/tasks/acpgen-v2.3.0.md:612-613`; `docs/releases/v2.3.0.md:349-355`; plan §4.8 `T2b`. Contrast the `BLK-POSIX-FIXTURE` row, which reads "re-accepted for `v2.3.0` … expires with `v2.3.0`" | operator writes one sentence per residue (scope, expiry, reopen trigger) or `developer` closes it by code (key stage normalising `-` to `_`; an entropy rule that separates a base64 credential from a prose word). Then `itso` |
| **B-3** | **blocking** | **`K-6` is open: no security verdict is granted at `authority@8fc1bd41`.** The write that closed `K-2` moved the blob, so the standing blob rule voids every earlier verdict and the set stays withheld at the new blob. `C9` is not discharged by an adverse verdict, and `C12`/`IT-10` and `IT-11` stay open with it | the `itso` session's verdict in this pass: **WITHHELD**; `docs/tasks/acpgen-v2.3.0.md` rows `C9`, `C12`, `IT-11`; `docs/releases/v2.3.0.md:12-13` | a **granted** verdict, issued at `8fc1bd41` after `B-1` and `B-2` close. No implement pass can manufacture it |

### 9.4 Non-blocking findings

| # | Severity | Finding | Evidence |
| --- | --- | --- | --- |
| **N-1** | minor (documentation) | **`docs/tasks/spec-blob-pin.md` §6 contradicts its own §5.** §5 records the widening to nine names and the eighth locator; §6 still reads "masks exactly the **eight** names" and "It proves the **seven** sections are present" | `sed -n 325,340p docs/tasks/spec-blob-pin.md` |
| **N-2** | minor (documentation) | The module docstring of `tests/test_orchestration_redaction.py` still describes `BLK-REDACT-OPEN-KEYS` as "a secret under a key outside the closed **eight**", in the same file that now asserts nine | `:29-31` |
| **N-3** | minor, security-adjacent | **`--raw` does not re-redact.** It prints `json.dumps(entry["record"])`, so a transcript written **before** `d876aec` still shows the argv secret under `--raw` while the pretty path masks it. `CHANGELOG.md` and the note's `IT-9` row say "masked … on `--raw`" without that qualifier | `orchestration/views.py:131-136`; stored-line probe: `--raw carries secret: True`, pretty `False`. Either qualify the two sentences or add the new redaction rule to the "pre-existing artifacts" line |
| **N-4** | minor | The `ArgvArrayTest` red-before-green control asserts against `withdrawn_redact`, a **test-local** copy of the pre-rule detector. The module already owns `mutant_transcripts`; a mutant that deletes the `redact_argv` call from a copy would make the gate redden on a production regression. The fixtures do discriminate against a real mutation (measured), so the exposure is the in-suite control, not the coverage | `tests/test_orchestration_redaction.py:163-171`, `:656-695` |
| **N-5** | minor | Flag spellings outside the closed nine are unmasked and **no residue row names them**: `["deploy","--pwd","hunter2"]`, `["deploy","-P","hunter2"]`, `["x","/password","hunter2"]` all keep the value. `pwd` is in `achat`'s wider set, not in this norm's | probe, win64 3.14.7 |
| **N-6** | informational | The positional rule is **wider than the norm's exemplars and fails closed**: `["curl","--cookie-jar","cookies.txt"]` → `cookies.txt` masked, `["deploy","--token","out/"]` → masked, `["deploy","--password","--verbose"]` → the flag masked. The spec sentence says "whatever that successor is", so this is sanctioned; the note should state that a transcript may no longer prove what ran | probe; spec `R-A-03` at `8fc1bd41` |
| **N-7** | minor | **A derived total is stale at the commit it ships in**: note §2 and `docs/releases/v2.3.0.md` say `git rev-list --count e26062a..HEAD` → **26**, "measured at `135cc4b`", while HEAD is `5f6e1cb` and the count is **27**; the note's implement row counts **2** landings for a pass with **3** commits | `git rev-list --count e26062a..HEAD` → 27; `…e26062a..135cc4b` → 26 |
| **N-8** | minor | **`d876aec` alone is red**: the spec write and the pin move are two landings by design (`PINNED_COMMIT` must name a commit that already carries the blob), so a per-commit run at `d876aec` fails `test_spec_blob_pin`. The ordering is declared in the commit message and in `spec-blob-pin.md` §5, and the note says a dirty `spec/` is "red by design" — but the note never says the **commit** is red | `git show d876aec:tests/test_spec_blob_pin.py` still carries `39d7620b…`/3074 |
| **N-9** | minor | **The refusal branch `K-3` depends on is untested.** `resolve_contained` raises on a symlink and on a path outside `build/worktrees/`; no test exercises either for the sandbox-run path, although the `cwd` fix now routes through it | `grep -n 'symlink\|escape' tests/test_orchestration_sandbox.py` → 0 |
| **N-10** | informational | `PINNED_COMMIT` names `d876aec` (the write) while the re-pin landed at `135cc4b`. The anchor property holds and both facts are documented; the constant simply does not name its own landing | constants and `spec-blob-pin.md` §5 |
| **N-11** | informational, operator's call | **Two commits inside this window change the Project Lead's decision rules outside the approved plan's file ownership**: `agents/team_lead.md` rule 7 (delivery-first, 6 h dev / 24 h prod, "ship an intermediate version carrying the finding as an explicit reservation"). It is disclosed as a `record` row in the note and as a `Changed` entry in `CHANGELOG.md`, but no plan §3 row owns the file, and the rule permits shipping with a blocking finding open — which is the state `B-3` describes | `git show 4621a3f b593ac1 --stat` |

### 9.5 What this pass measured itself, beyond both delegated readers

| Check | Result | Command |
| --- | --- | --- |
| Acceptance suite | `Ran 1325 tests in 51.265s`, `OK (skipped=11)`, exit 0, clean tree both sides | `cd tests && ../.venv/Scripts/python.exe -B -m unittest discover -s . -p "test_*.py" -t .` |
| Authority pin | `8fc1bd41…` / 3079 at HEAD, `d876aec` and `135cc4b`; `### 16.8 Live tail of the selected transcript` present at `:1391` | `sha256sum`, `wc -l`, `git show <rev>:…` |
| Lock digests against PyPI | **13/13** declared digests equal a file digest of the declared version on `pypi.org` | one `GET pypi.org/pypi/<name>/<version>/json` per entry |
| Hash-pinned install | both closures resolve and install under `--require-hashes --ignore-installed`: 8 distributions, then 5 | `pip install --dry-run --ignore-installed --require-hashes -r <lock>` |
| Tampered pin | refused: `THESE PACKAGES DO NOT MATCH THE HASHES FROM THE REQUIREMENTS FILE`, expected `0000…`, got `4f1d9991…` | same, with one digest zeroed in a `/tmp` copy |
| Demo | `demo_exit=0`, 17 files, "four renderer surfaces at width 80: byte-identical", `diff against docs/design/demo/expected: empty` | `.venv/Scripts/python.exe docs/design/demo/demo.py` |
| Advisory gap | NVD `1` hit for `pip 26.2.1` (`CVE-2018-20225`, 7.8, disputed); EPSS `0.0178`; KEV absent | `curl` to NVD, EPSS and the KEV catalog, 2026-12-06T00:46Z |
| Serialised counts | `grep -c 'v1\.12' spec/acpgen_and_monitor.spec` → **3**; `grep -c 'NVD\|EPSS' docs/dependency-advisories.md` → **0** | as written |

### 9.6 Not verified by this pass

- **No POSIX run.** The POSIX interpreter (3.14.4) has no `yaml`; every numeral
  here is **win64 only**, and no check may read "suite green" without it.
- **No Oracle, ODT, browser, real-TTY or live-agent run.** The sandbox and
  renderer evidence is the suite's real transport with a synthetic child.
- **No re-query of the GHSA feed at rate-limit headroom**, and the
  `cryptography` CPE name is unvalidated; those two rows rest on keyword
  channels and are labelled as such by the `itso` session.
- **No security verdict.** This record is not an approval and grants nothing at
  any blob.
- **The two governance commits are reported, not judged.** Whether a new
  decision rule belongs on this task branch is the operator's call (`N-11`).

### 9.7 What closes this row

1. `B-1`: the advisory record gains its missing sources and states
   `CVE-2018-20225` with its mitigation and the vendor gap.
2. `B-2`: one time-bound operator sentence per redaction residue, or the code
   change that closes it.
3. `B-3`: a **granted** `itso` verdict at `authority@8fc1bd41` once 1 and 2 are
   in.
4. Worth taking with it: `N-1`, `N-2`, `N-3`, `N-5` (four sentence-level
   corrections) and `N-7` (re-derive the total at the landing that carries it).

Nothing in this section authorises a merge, a version branch or a tag.

## 10. Review step 4 — the closure landing (`3fcf7ef..HEAD`), decision `NOT ACCEPTED`

### 10.0 The decision, and what it rests on

The thirteen landings of plan revision v12 (`C1b`, `C1`, `C2a`, `C2d`, `C2c`,
`C2b`, `C2e`, `C3`, `C4`, `C5`, `C5a`, `C6`, `C7`) are reviewed read-only here
against the plan's own acceptance table. **The behavioural landing is sound and
reproducible** (section 10.2), and the `itso` verdict **holds at the shipped
blob** (section 10.4). What fails is the record set: five shipped documents state
things the shipped tree refutes, and one of them contradicts the granted verdict
it is the carrier of. The decision is therefore `NOT ACCEPTED` with a
**documentation-only** blocking set (section 10.5): no module, no rendered
string and **no `spec/` write** is required to close it, and any `spec/` write
would void the verdict at `ef668c20`/3237 instead of repairing the record.

### 10.1 Base of measurement

| Field | Value | Command |
| --- | --- | --- |
| Worktree / branch | `/mnt/c/DEV/AcpGenerator`, `task/acpgen-v2.3.0` | `git rev-parse --abbrev-ref HEAD` |
| Revision | `28b956bb568fe67623d7309da4e3bb672fdf83ca`; 13 commits after `3fcf7ef` | `git rev-parse HEAD`; `git log --oneline 3fcf7ef..HEAD \| wc -l` |
| Tree | clean before and after this pass; nothing created, modified or deleted except this section | `git status --porcelain` -> 0 lines, both times |
| Authority blob | `ef668c201d7caa1a4cb7a7c82d45c5f064166816d8eb7e85e81327004e4bc78f`, **3237** lines; component `8140ed22…`, 127 lines | `sha256sum`, `wc -l` over the worktree and over `git show HEAD:spec/…` |
| Interpreter | win64 CPython **3.14.7**, sqlite 3.50.4, repository `.venv` (Windows interop from the WSL2 shell) | `./.venv/Scripts/python.exe -V` |
| Only `spec/` write of the pass | `5ce5d71` (`C2a`); **no `spec/` path after it** | `git log --oneline 3fcf7ef..HEAD -- spec/`; `git diff --name-only 5ce5d71..HEAD -- spec/` -> empty |
| Delegation | one read-only generic child per role, each given its role id, the worktree and the exact profile path: `tester` (`agents/tester.md`, section 10.3) and `itso` (`agents/itso.md`, section 10.4). Both sessions are independent of the `C4`/`C5` sessions and read `AGENTS.md` first | the two contributions below |

### 10.2 What this pass measured itself

| Check | Command | Measured |
| --- | --- | --- |
| Acceptance suite, clean tree, at `HEAD` | `cd tests && ../.venv/Scripts/python.exe -B -m unittest discover -s . -p "test_*.py" -t .` | `Ran 1419 tests in 57.878s`, `OK (skipped=11)`, exit **0** |
| The eleven skips, by id | loader walk: `testsRun` 1419, `skippedCount` 11, each `case.id()` — 5 × `test_achat_confirm`, 1 × `test_achat_token_surface`, 4 × `test_achat_state.PermissionTests`, 1 × `test_achat_exitcodes` | set equal to the plan's enumeration; `AC-3` green |
| Pin constants match the shipped blob | `tests/test_spec_blob_pin.py:82-86` | `5ce5d71…`, `ef668c20…`, `3237`, `8140ed22…`, `127` |
| Three component declarations | `spec:58`, `spec:1816`, `orchestration/__init__.py:3`, `--version` | all `1.17.0`; `--version` -> `… 1.17.0` |
| One granted verdict | `git grep -n 'GRANTED' HEAD -- docs/tasks docs/releases \| grep -v WITHHELD` | **1** row: blob, `HEAD` `6639bbf`, interpreter, platform, umask, §1 consultation `10:43:13Z-10:47:53Z`, `SE-2` and `SE-1` with bounds |
| Nothing executable after the verdict's commit | `git show --name-only --format='' 4196d37 a0a9c41 28b956b` | 4 paths, all under `docs/`; no module, no `spec/` |
| Five refusals, one channel each | `create … --phase staging`; `start <12-hex> --phase prod`; `start <12-hex> --phase dev`; `issue-token --sandbox s stop --phase prod`; `issue-token --sandbox s sandbox_run`; a 200-byte operand | 35 cols / exit 2; 77 / exit 1; 77 / exit 1; 67 / exit 2; 67 / exit 2; 36 cols, value absent; **no `.acp-orchestrator/` created by any of them** |
| Provenance from the act | `Store.create` with no operand, `phase="prod"`, `phase="staging"` | `('dev','default')`, `('prod','explicit')`, `phase must be dev or prod.` |
| Renderer maps, never echoes | `views.runs_text` / `status_lines` with `staging\nINJECTED`, `NULL`, `''`, `dev`+`unrecorded` | `phase unknown`, `phase -`, `phase -`, `phase dev`; marker on `status` line 1 only; widest runs row **61**, widest phase-bearing line **62** |
| Token binding spends, irreversibly | `issue_sandbox_token(..., phase="prod")` then `consume(..., phase="dev")` then the matching value | refusal `--phase does not match the token issued for this sandbox run.`, `used` -> **1**, retry refused |
| Migration | legacy file without the columns; second open; half-migrated file | `phase TEXT NOT NULL DEFAULT 'dev'`, `phase_source … 'unrecorded'`; row `('dev','unrecorded')`; second open idempotent; half-file -> one `WorkflowError` naming the path and `phase` |
| `phase_source` CHECK / `phase` unenforced | `UPDATE … phase_source='bogus'`; `UPDATE … phase='staging'` | `IntegrityError` / **accepted** — exactly `DB-08`'s stated debt |
| MCP operand | `mcp._validate_arguments` on `orchestration_sandbox_run` | `required=['name','request','phase']`, `phase` enum `["dev","prod"]`, undeclared key refused, value never echoed |
| Frozen surfaces | `AC-10`/`AC-16`/`AC-21`/`AC-30`/`AC-33` greps | 11 register rows / 0 `v1.16` / 14 `R-A` blocks / 2 `1.15.0` lines / 1 reader claim; no `default="dev"`; one `PHASES = `; no `resolve_phase`; one `formatter_class`; `PRAGMA user_version` 0 hits; `spec_release('.')` -> `v2.3.0` |
| `AC-7` | `git grep -o 'count e26062a\.\.HEAD' HEAD -- '*.md' ':!docs/plans/*' ':!docs/tasks/acpgen-v2.3.0-review.md'` | **0** |

### 10.3 The `tester` contribution (third independent session, at `28b956b`)

Frame: read-only, `git status --porcelain` 0 lines before and after, nine
targeted modules and classes executed (**187 tests, 0 failures, 0 errors**:
`test_spec_blob_pin` 26, `test_spec_truthup` 43, `test_release_docs` 19,
`test_orchestration_phase` 32, `test_orchestration_phase_migration` 19,
`test_orchestration_monitoring_gui` 6, `test_acpgen_gui` 33, `test_suite_size` 6,
`test_orchestration_transcripts.SkipSetTest` 3). It did not run the acceptance
command; this pass did (section 10.2).

Per-check disposition of the 35 rows: **28 green**, **3 red**
(`AC-8`, `AC-15`, and the landing's own record rows of the condition register),
**3 partial** (`AC-3` because the full run was reserved to this pass; `AC-21` and
`AC-34` for plan text, see 10.7), **1 expected not yet** (`AC-13`, now green).
Independently reproduced: the pin and its constants, the two accepted risks
field-wise across the three carriers, `AC-14`'s widths (runs
57/58/57/57/61/55, status 49/50/59/62/53/47 — both series equal to the plan's),
`AC-30`'s 33 parsers with 33 pinned formatters, `AC-31`'s surface offsets and
`S1`/`S2` widths, `AC-32`'s two one-path governance commits, `AC-33`'s frozen
surfaces. Its **NOT ACCEPTED** rests on the five blocking findings now in
section 10.5, four of which this pass re-measured and confirmed, and on the
`AC-8` ungraded-commit clause. Declared limits of that session: no acceptance
run, `AC-31`'s `S5`/`S6` by construction only, no `5bee32a` checkout for the two
baseline-width rows, no POSIX host.

### 10.4 The `itso` contribution (third independent session, at `28b956b`)

Frame: read-only, nothing written under `spec/`, three targeted modules executed
(26 + 51 tests, green), review clock `11:13Z-11:22Z`.

- **Pin and verdict integrity: intact.** The verdict quotes the blob the tree
  ships (`ef668c20`/3237, `8140ed22`/127), the written text equals the committed
  text, `git log 5ce5d71..HEAD -- spec/` is **empty**, the pin constants name the
  shipped blob, exactly one `Version` row exists under `spec/`, `spec_release()` still
  reads `v2.3.0`, `git diff --name-only 6639bbf..HEAD` carries **four docs paths
  only**, and the record's condition `C-1` is closed (`AC-13` -> exactly one row).
- **The two accepted risks are field-wise equal** in the authority, the release
  document and the closure note: `SE-2` six fields, residual scope **8/8/8**, the
  ceiling byte-identical, the three earlier events present in all three; `SE-1`
  as a 490-character verbatim quote plus a separately labelled registration row,
  residual scope **2/2/2**, both accountable roles named. No field is missing,
  divergent or weaker in any carrier, and the release document is the only
  carrier of the operator's verbatim delegation, as `SE-2`'s Owner field requires.
- **Security behaviour re-driven:** no refusal echoes an operand (two of them
  drive the seam), a refusal creates no state, the phase mismatch spends the
  token irreversibly while wrong name/action/expiry do not spend it, the renderer
  maps every stored value, `CHECK` guards `phase_source` while `phase` stays
  unenforced as declared, the half-migration path refuses without a
  `ProgrammingError`, `tokens.id` stays a sha256 and the raw token is absent from
  the database file, no `signal`/`os.kill` outside `control.py`, no
  `socket`/`http`/`ssl`/`urllib` in the GUI module, `0700`/`0600` hardening
  unchanged, no new dependency, network surface or credential path, and no test
  assertion weakened (one renamed test whose assertion widened `range(1,12)` ->
  `range(1,15)`).
- **Six findings, none blocking**; two of them (the per-landing table's missing
  `C5`/`C5a`/`C6` rows, and the half-migration refusal printing an absolute
  profile path) are carried in 10.5 and 10.6 here.
- Its §1 consultation was **re-performed** for this review with a UTC stamp per
  source; OSV, the GitHub advisory feed and the KEV feed refused the reader in
  that session and are declared a gap **of that session**, not of the record.
- **`verdict at HEAD: HOLDS`**; blocking set: none.

### 10.5 The consolidated blocking set (documentation only)

Each item is a claim a shipped document makes about the shipped state that the
tree refutes, measured at `28b956b`. None needs a module change, and **none may be
repaired by a `spec/` write**: a `spec/` write voids the verdict at
`ef668c20`/3237 and forces the whole gate again.

1. **The closure note still reports the security condition open, in the present
   tense, inside a live register.** `docs/tasks/acpgen-v2.3.0-closure.md:832`
   reads "`B-3`, and with it `C9`, `C12`/`IT-10`, `IT-11` | **open until `C5`**:
   the ITSO verdict at the shipped blob `ef668c20...` / 3237 is **owed**", and
   `:960` reads "closes none of `B-3`, `C9`, `C12`, `IT-10` or `IT-11`". The
   verdict is granted (`docs/tasks/acpgen-v2.3.0.md:1129`) and the aggregate note
   reports those rows closed (`:1341`); the release document links this very note
   as a carrier. **Correction:** the row and the sentence state the granted
   verdict, its blob and its commit. `git grep -n 'open until' docs/tasks/acpgen-v2.3.0-closure.md`.
2. **`docs/tasks/spec-blob-pin.md` still says the ITSO judgement is owed at this
   blob, and still says its own section 2 enumerates eight heading rows.**
   `:488` "that is the ITSO's judgement at this blob, and it is owed"; `:489` "The
   ITSO review is owed and no ITSO session exists"; `:516` the same; `:480-484` "section
   2 of this note still enumerates **eight** heading rows" while section 2 now
   enumerates **nine** (`awk '/^## 2\./,/^## 3\./' … | grep -c '^| [0-9]'` -> `9`).
   **Correction:** the verdict is named with its blob and commit, and the lag
   sentence is dropped because the sweep it points at has run.
3. **The stale pin/verdict sentence survives in `docs/dependency-advisories.md`.**
   `:90-91` "the verdict is the ITSO's and it is owed at this blob (review finding
   `B-3`)"; `:283-284` "the security verdict at `authority@8fc1bd41` is owed
   (review finding `B-3`)". `AC-15`'s own command covers `'*.md'` and the sweep
   classified only the files this pass owns (`closure:493-501`), so this residue
   was never read. **Correction:** the two sentences name the granted verdict at
   `ef668c20`/3237, dated, or are banner-marked. This is the class `7b2a59c`
   repaired in `transcript-reader-redaction.md:206`.
4. **The release document states a numeral against the branch head that the tree
   refutes.** `docs/releases/v2.3.0.md:418` — Mermaid node `A["the tree at the
   task branch head"]` -> `B["unit + acceptance suite<br/>**1400 tests**, 11
   declared skips<br/>0 failures on win64"]`, where the tree runs and collects
   **1419** (`:371` and `:440` of the same document, and section 10.2 here).
   `1400` is the `17f18a4` figure, i.e. pre-`C3`, and the plan's `N-7`/`AC-34`
   forbid a total typed against `HEAD`. **Correction:** the node carries `1419
   at a0a9c41`.
5. **`AC-8`'s "ungraded commit" clause is red, and a commit message claims work
   that is not in the tree.** `docs/tasks/acpgen-v2.3.0-closure.md` section 2 has
   no row for `6639bbf`, whose own message says "Section 2 gains a C4 row for this
   record commit", and no row for `C5` (`4196d37`), `C5a` (`a0a9c41`) or `C6`
   (`28b956b`), although the table promises "Later landings add their own rows and
   their own commits" (`:115-119`). The declaration-path half of `AC-8` is green
   (the Scope row is now true of its own commits, and the landing paths are
   named). **Correction:** four rows with kind, paths and the reservation column.

### 10.6 Non-blocking findings

| # | Finding | Evidence | Disposition |
| --- | --- | --- | --- |
| 1 | `docs/tasks/acpgen-v2.3.0.md` §4.1 calls `1400` "the tree's current figure … the landing's", and its delta decomposition `63 = 6 + 32 + 19 + 6` omits the 19 tests `C3` itself added | `:420-436`; `git log -S 'Ran 1400 tests in 57.878s' -- docs/tasks/acpgen-v2.3.0.md` -> `9fdc424` only; loader walk at HEAD -> 1419 | doc-only: restate at `a0a9c41`, or label the figure `17f18a4` |
| 2 | `DB-10` is cited for a subject it does not own: "a stored `explicit` proves no act (`DB-10`)" | `CHANGELOG.md:382`, `docs/releases/v2.3.0.md:303`, `:781`, against the document's own table at `:668` and the closure note `:839`; the correct code is `DB-08` | wording; three cells |
| 3 | The half-migration refusal prints an absolute path including the user profile directory | `orchestration/state.py:153-157`; measured `C:\Users\…\.acp-orchestrator\state.sqlite3 carries phase_source without phase: …` | compliant with `13.3` and local-only; leave for the next blob |
| 4 | The new undeclared-argument refusal echoes the caller's **key** | `orchestration/mcp.py:127`; `repr()` escapes control characters, no value is echoed | observation; no action |
| 5 | `tests/test_spec_blob_pin.py:103` comment says "Appended at index 8" while the locator sits at index 6 ("position 7 of 9") | the note reconciles it at `spec-blob-pin.md:113`, `:445` | comment only |
| 6 | A whitespace-only stored phase renders `-` (`phase_label` strips) while `R-A-12` says `-` for `NULL`/empty and `unknown` for any other non-empty value | probe: `phase="   "` -> `phase -` | safe and documented as "absent (empty)"; align the wording at the next permitted write |
| 7 | `AC-27` anchors `SE-1`'s quote at `spec:2589-2596`; at the shipped blob those lines are Part B §11 and the quote is at `2723-2729` | `docs/plans/acpgen-v2.3.0-closure-plan.md:275`; the closure note cites `2723-2729` | plan text, not a live claim |
| 8 | The verdict's `F4` numeral ("the sweep returns 2 rows") does not reproduce: measured 1 at `6639bbf` and 1 at `4196d37` | `docs/tasks/acpgen-v2.3.0.md:1252` | record only; `AC-13` unaffected |
| 9 | The GUI snapshot allowlist (`_public_row` strips `endpoint`) is asserted by no test, and POSIX at-rest modes stay unmeasured on this host (`os.umask(0o022)` -> `0o0`) | `git grep -rln 'endpoint' -- tests/` -> 0 files | carried evidence gap, unchanged and unclaimed |

### 10.7 Plan-text defects (not landing defects)

- **`AC-21`'s first numeral cannot reproduce**: `grep -c 'DEFAULT_PHASE = "dev"'`
  -> `0` because the plan's own §3.2 mandates `DEFAULT_PHASE = PHASES[0]`. The
  note withdraws the typed literal at `closure:772-788` (dated `9fdc424`) and
  every substantive clause is green.
- **`AC-30`'s and `AC-17`'s width numerals** (136/196/198, 121/127, 120/313) are
  the `5bee32a` baseline; the post-landing value is 80 on all six pages. A
  baseline cannot be re-measured after the change that moved it, and neither cell
  restates it as current.
- **`AC-19`'s red-evidence grep** (`'strictly increasing'` -> 0) still returns 0,
  but the assertion it stands for exists
  (`tests/test_spec_truthup.py::test_the_s1_items_are_asserted_as_markers_and_can_redden`,
  with gap and duplicate controls, green).
- **`AC-34`'s self-referential count** cannot be verified from outside the plan;
  35 `**AC-` rows are present and the eight numerals spot-checked here reproduce.

### 10.8 Not verified by this pass

- **No POSIX run.** Every figure is win64 only; `BLK-POSIX-FIXTURE` is unchanged
  and `IT-3`'s at-rest permission control stays unmeasurable here.
- **No `5bee32a` checkout**, so the two baseline-width cells of `AC-17`/`AC-30`
  are quoted, not re-measured; no checkout and no stash were taken, per the
  read-only frame.
- **`AC-31`'s `S5`/`S6` by execution** — an MCP stdio session and the Tk status
  pane were read as code (`mcp.py:168`, `monitor.py:335`, `monitoring_gui.py:172`)
  and not driven; Tk was never started.
- **Oracle, ODT, browser and WCAG claims** (`BLK-ORACLE-05/06`, `BLK-ODT-07`,
  `BLK-WEB-RENDER`) — no environment, nothing claimed, nothing disturbed.
- **The §1 consultation's out-of-band performance** — no response digest is
  committed, so only the record's internal consistency and the reproducibility of
  its numbers were checked; OSV, GHSA and KEV were unreachable from this session.
- **Nothing here is a security verdict.** Section 10.4 reviews the granted one; it
  does not replace it, and this record authorises no merge, no version branch and
  no tag.

### 10.9 What closes this row

1. The five corrections of 10.5, all documentation, **no `spec/` write**.
2. `docs/tasks/acpgen-v2.3.0.md` §4.1 restated at a commit that carries `1419`, and
   its delta decomposition with the 19 tests `C3` added (10.6 item 1).
3. The `DB-10` citations repointed to `DB-08` in the three cells of 10.6 item 2.
4. Re-run `cd tests && ../.venv/Scripts/python.exe -B -m unittest discover -s . -p
   "test_*.py" -t .` with a clean tree after the corrections, and record `Ran N`
   with its commit: a documentation correction must not move the count, and if it
   does, the delta is owed with its cause.
5. No fresh verdict is owed: the blob does not move, so section 10.4's `HOLDS` and
   the granted record stand, and `C5a`'s gate node keeps reading "the shipped blob
   is the pinned blob".

## 11. Review step 5 — the same closure landing, re-reviewed at `6524cbf`, decision `NOT ACCEPTED`

### 11.0 The decision, and what it rests on

Pass 4 (section 10) refused the landing on a documentation-only set and recorded
the behavioural landing as sound. Pass 5 re-measured both halves and found the one
thing pass 4 did not: **the behavioural landing is not entirely sound.**
`orchestration/views.py` renders the `--follow` delta through a name it never
imports, so `transcript RUN_ID STEP --follow` prints its first window and then
dies on the first appended line with `NameError: name 'render' is not defined`
(`C-1`, section 11.5). `main` imports that name; `9ebf554` replaced the import
list and left the call site, and no test reaches the delta, so the green suite
locks the regression in rather than catching it.

The record half is unchanged and one item wider: the five defects of section
10.5 reproduce, and the aggregate note that **issues** the grant also states, five
times and in the present tense, that no security approval exists (`R-1`).

Decision: `NOT ACCEPTED`. One code defect and seven record defects, each with the
sentence that closes it. **No `spec/` write belongs to any correction**: the blob
does not move, and a write would void the granted verdict instead of repairing the
record.

### 11.1 Base of measurement

| Field | Value | Command |
| --- | --- | --- |
| Worktree / branch | `/mnt/c/DEV/AcpGenerator`, `task/acpgen-v2.3.0` | `git rev-parse --abbrev-ref HEAD` |
| Head | `6524cbf301cfbf60d7d7e93842062fb7b21a7466`; **14** commits after `3fcf7ef` (the 13 landings plus pass 4's record) | `git rev-parse HEAD`; `git rev-list --count 3fcf7ef..HEAD` |
| Tree | clean before this pass and after it except this record | `git status --porcelain` -> 0 lines, both times |
| Authority blob | `ef668c201d7caa1a4cb7a7c82d45c5f064166816d8eb7e85e81327004e4bc78f`, **3237** lines; component `8140ed22…`, 127 lines | `sha256sum`, `wc -l`, over the worktree and over `git show HEAD:spec/…` |
| Pin constants | `5ce5d71…`, `ef668c20…`, `3237`, `8140ed22…`, `127` | `tests/test_spec_blob_pin.py:82-86` |
| Only `spec/` write in range | `5ce5d71` (`C2a`); no `spec/` path after it | `git log --oneline 3fcf7ef..HEAD -- spec/` -> one line; `git diff --name-only 5ce5d71..HEAD -- spec/` -> empty |
| Interpreter / platform | win64 CPython **3.14.7** (`MSC v.1944 64-bit`), `Windows-11-10.0.26300-SP0`, sqlite 3.50.4, repository `.venv` from the WSL2 shell; `os.umask(0o022)` -> `0o0` | `./.venv/Scripts/python.exe -c "import sys,platform,sqlite3; …"` |
| Delegation | one read-only generic child per role at `6524cbf`, each given its role id, the worktree and its exact profile path, each instructed to read `AGENTS.md` and the profile before acting: `tester` (`agents/tester.md`, 11.3) and `itso` (`agents/itso.md`, 11.4). Independent of each other and of the earlier sessions | the two contributions below |
| Mode | read-only for the landing. The only file this pass writes is this record; every scratch artifact stayed outside the worktree | `git status --porcelain` |

### 11.2 What this pass measured itself

| Check | Command | Measured |
| --- | --- | --- |
| Acceptance suite, clean tree | `cd tests && ../.venv/Scripts/python.exe -B -m unittest discover -s . -p "test_*.py" -t .` | `Ran 1419 tests in 61.039s`, `OK (skipped=11)`, exit **0** (the `tester` session, its own run: `61.754s`, same three values) |
| The eleven skips, by id | loader walk printing `testsRun`, `len(skipped)`, each `case.id()` | `testsRun 1419`, `skipped 11`: 5 x `test_achat_confirm`, 1 x `test_achat_token_surface`, 4 x `test_achat_state.PermissionTests`, 1 x `test_achat_exitcodes.UnreadableStoreTests` — the plan's enumerated set, `AC-3` green |
| Three component declarations | `python -m orchestration --version`; `acpgen.__version__`; the two `Component version` cells | `orchestration 1.17.0`; `acpgen 2.3.0` / `orchestration 1.17.0`; Part A `1.17.0`, Part B `2.3.0` |
| One granted verdict | `git grep -n 'GRANTED' HEAD -- docs/tasks docs/releases \| grep -v WITHHELD` | **1** row: `docs/tasks/acpgen-v2.3.0.md:1129`, blob, `3237`, head `6639bbf`, interpreter, platform, umask, consultation `10:43:13Z`-`10:47:53Z`, `SE-2` and `SE-1` |
| Register and requirement numerals | `grep -c '^\| v1\.'`, `'^\| v1\.16'`, `'^\*\*R-A-'`, `'1\.15\.0'`, `'^[0-9]+\. \*\*S1-'` | 11 / 0 / 14 / 2 lines / 23 markers — `AC-10` green; `AC-7`'s typed totals -> 0 |
| Five refusals, one channel each | `create codex req --phase staging`; `start <run> --phase prod`; `issue-token --sandbox s stop --phase prod`; `issue-token --sandbox s sandbox_run` | `Error: --phase must be dev or prod.` exit **2**, no state; `Error: --phase is set when the run is created; create a new run to change it.` exit **1**, run row unchanged; `Error: --phase is required for sandbox_run and forbidden otherwise.` exit **2** (twice). No operand echoed |
| The phase token, five states | `views.runs_text` / `views.status_lines` on a store with a defaulted and an explicit run | `… phase dev`, `… phase prod` on `list` (no marker); `phase dev (default)`, `phase prod` on `status` line 1; widths **56/57** against the 62-column bound |
| `C-1` reachability | in-process `views.follow_transcript` over a seeded transcript, one record appended after the window | header + window printed, then `NameError: name 'render' is not defined` |
| Changelog | `sed -n '1,24p' CHANGELOG.md` | the v1.17 entry is present under `## [Unreleased]` / `### Added` |

### 11.3 The `tester` contribution (fourth independent session, at `6524cbf`)

**Verdict: `FAIL`.** Frame: read-only, `git status --porcelain` 0 lines before
and after, the acceptance command run twice by that session and the same three
values obtained, plus a loader walk. It graded the plan's section 4 rows by
executing each row's own command and reports green: `AC-1` (block-scoped
extraction, both blocks one match), `AC-2` (the mutation reddens 4 tests), `AC-4`,
`AC-6`, `AC-7`, `AC-10`, `AC-11` (all five populations; `["phase","phase_source"]`
sequences exactly as the plan states; column order asserted to differ), `AC-12`
(thirteen sections), `AC-13` (one row), `AC-14`/`AC-23` (widths 57/58/57/57/61/55;
`staging\nINJECTED` and a 200-byte value render `phase unknown` and are never
echoed), `AC-16`, `AC-17` (six refusals), `AC-18`/`AC-30` (33 pinned parsers, six
pages byte-identical at 40/80/200, max width 80), `AC-21`/`AC-22`, `AC-26`
(mismatch spends the token, `used` 1; wrong name/action/expiry do not), `AC-27`,
`AC-28`, `AC-32`, `AC-33`, `AC-34`.

Its blocking findings: the five of section 10.5 all reproduce, and it adds one
class pass 4 missed — the aggregate note contradicts its own grant (`R-1` here) —
plus a major finding on section 4.1's "current figure" (`R-7`). It did not find
`C-1`: it read `--follow` as "not verified" rather than driving it, which is the
honest limit of a session that did not open the delta path.

### 11.4 The `itso` contribution (fourth independent session, at `6524cbf`)

**Verdict at HEAD: `WITHHELD`**, on `C-1` (blocking, code) and on the record
class `R-1`/`R-3`. Blob side, positive and reproduced here: the shipped blob is
the pinned blob (`ef668c20`/3237, worktree = `HEAD` = `5ce5d71`), `test_spec_blob_pin`
`Ran 26 tests … OK`, no `spec/` byte written after `C2a`. It re-drove the five
refusals at 35 / 77 / 67 columns with the fixed literals and a 200-byte operand
printing the same 35 columns, the token binding, the `CHECK` on `phase_source`
(`IntegrityError`) with `phase='staging'` still accepted (`DB-08`, declared), the
one-transaction migration and the half-migration refusal, the static scans (no
`signal`/`os.kill` outside `control.py`, `monitoring_gui` importing only
`monitor`, `acpgen/gui.py` the single socket module), and the at-rest modes on the
WSL host (`0700`/`0600`; unmeasurable on the acceptance host where the umask reads
`0o0`). The two accepted risks were extracted by field and are **field-wise equal**
across the three carriers, `SE-1`'s quote identical at 506 characters.

It contributes `C-1` independently, with the same line and the same mechanism, and
declares two limits it cannot close: it ran the suite with WSL CPython 3.14.4,
where `test_orchestration_transcripts.SkipSetTest` reddens only because the eleven
PTY/WIN32 skips do not skip on Linux, so it does not verify the `1419` numeral;
and OSV, GHSA and KEV were unreachable, so this pass re-checked the record's
internal consistency and stamps, not the sources.

### 11.5 The consolidated blocking set — one code defect, seven record defects

Each item is a claim the shipped tree refutes, or code the shipped text does not
describe. Owners are the roles the repository assigns; none is the reviewer.

- **`C-1` (blocking, code, `developer`) — the `--follow` delta path calls a name
  the module never imports.** `orchestration/views.py:16-20` imports
  `render_stream` and **not** `render`; `:249` calls
  `lines = render(new_records, width=width)`. `main:orchestration/views.py:11-14`
  imports `render` and calls it at `:159`; `9ebf554` ("one renderer for four
  surfaces") replaced the import list and left the call site. Measured in-process
  at the shipped tree: header and window printed, then
  `NameError: name 'render' is not defined`. A CLI `transcript … --follow` run
  therefore exits 1 on the first appended line and streams nothing. The delta also
  passes un-redacted records to the renderer, so a one-line import alone would
  **open** an un-masked disclosure path: the gate must be added with it.
  The suite cannot see either half —
  `tests/test_orchestration_redaction.py:254` and
  `tests/test_orchestration_transcripts.py:707,723` exercise the first window only
  (`_follow_first_window`) — so this is also the missing-evidence finding: Part A
  section 12's "implemented and asserted by `tests/test_orchestration_transcripts.py`
  … and `tests/test_orchestration_redaction.py`" is true of the reset path and
  false of the delta path. **Correction:** import `render`, mask the delta before
  rendering it, and add one test that appends a record after the first window and
  asserts both the rendered line and `***REDACTED***` for a planted secret.
- **`R-1` (blocking, record, `documentalist`) — the aggregate note contradicts its
  own grant.** `docs/tasks/acpgen-v2.3.0.md:86-88` "**no security approval
  exists** — in particular none at the blob this version ships (`ef668c20…`) … the
  security verdict at that blob is owed"; `:656` "**The verdict is owed at
  `8fc1bd41`**"; `:679` "The verdict at `8fc1bd41` remains **owed** (`B-3`)";
  `:708` "The verdict at the **new** blob is owed"; `:832-834` "the security
  verdict at the **shipped** blob is still **owed**". The same file issues the
  grant at `:1129` and closes the row at `:1341` ("Closed: `B-3` …"), and `:1356`
  claims section 8.9 removed "the two framing sentences that would otherwise
  assert the verdict is owed" — the sentences survive. **Correction:** each of the
  five framing sentences names the granted verdict, its blob and its commit, or is
  banner-marked as superseded; the section 8.9 claim is made true or withdrawn.
- **`R-2` (blocking, record, `documentalist`) — the closure note's live register.**
  `docs/tasks/acpgen-v2.3.0-closure.md:832` "`B-3` … **open until `C5`**: the ITSO
  verdict at the shipped blob … is **owed**"; `:960` "closes none of `B-3`, `C9`,
  `C12`, `IT-10` or `IT-11`". `git grep -n 'open until'` -> `832`. **Correction:**
  the row and the sentence state the granted verdict with its blob and commit.
- **`R-3` (blocking, record, `spec_specialist` with `documentalist`) — the pin
  note's three "owed" sentences and its own lag claim.** `docs/tasks/spec-blob-pin.md:488`
  ("that is the ITSO's judgement at this blob, and it is owed"), `:489` ("The ITSO
  review is owed"), `:516` (the same), and `:480-484` "section 2 of this note
  still enumerates **eight** heading rows" while section 2 enumerates **nine**
  (`awk '/^## 2\./,/^## 3\./' … | grep -c '^| [0-9]'` -> `9`). **Correction:** the
  verdict is named with blob and commit, and the lag sentence is dropped because
  the sweep it points at has run.
- **`R-4` (blocking, record, `documentalist`) — the advisory record names a
  superseded blob in the present tense.** `docs/dependency-advisories.md:90-91`
  "the verdict is the ITSO's and it is owed at this blob (`B-3`)"; `:283-284` "the
  security verdict at `authority@8fc1bd41` is owed (`B-3`)". `AC-15`'s red
  condition (a live claim carrying the stale pair) is met. **Correction:** both
  sentences name the granted verdict at `ef668c20`/3237, dated.
- **`R-5` (blocking, record, `documentalist`) — a branch-head numeral the tree
  refutes.** `docs/releases/v2.3.0.md:418`, Mermaid node "the tree at the task
  branch head" -> "**1400 tests**", against `:371`, `:375`, `:440`, `:442` (1419)
  and this pass's run. `AC-34` and `N-7` forbid a total typed against the head.
  **Correction:** the node carries `1419 at a0a9c41`.
- **`R-6` (blocking, record, `documentalist`) — `AC-8`'s ungraded-commit clause is
  red.** `docs/tasks/acpgen-v2.3.0-closure.md` section 2 grades 10 landings and no
  row names `6639bbf`, `4196d37` (`C5`), `a0a9c41` (`C5a`) or `28b956b` (`C6`),
  while the section promises "Later landings add their own rows and their own
  commits" (`:115-119`), and `6639bbf`'s own message claims "Section 2 gains a C4
  row for this record commit". **Correction:** four rows with kind, paths and the
  reservation column.
- **`R-7` (blocking, record, `documentalist`) — the acceptance note's "current
  figure" is 19 short.** `docs/tasks/acpgen-v2.3.0.md:420-437` presents
  `Ran 1400 tests in 57.878s` as "The tree's current figure", and `:837` repeats
  it, while `:1146` of the same note reports `Ran 1419 tests in 57.271s` at
  `a0a9c41`; `1400` is the `17f18a4` figure, pre-`C3`. Pass 4 graded this minor
  and required it in its closing list; pass 5 grades it blocking, because the
  sentence claims currency and the tree refutes it. **Correction:** the section
  states `1419` with its commit and keeps `1400 at 17f18a4` as the dated figure it
  is.

### 11.6 Non-blocking findings

| # | Finding | Evidence | Disposition |
| --- | --- | --- | --- |
| 1 | A whitespace-only phase renders `-`, not `unknown` | `views.phase_label`: `not str(value).strip()` -> `PHASE_ABSENT`; probe `phase="   "` -> `phase -` | safe and documented ("a NULL or empty value renders `-`"); align the wording at the next permitted write |
| 2 | `DB-10` is cited where `DB-18` is meant | `docs/releases/v2.3.0.md:303,781`; `docs/tasks/acpgen-v2.3.0.md:944` (`tokens.used` is `DB-18`) | record only; `DB-08`/`DB-10` are distinct debts in the plan |
| 3 | `AC-29`'s ten-path set is exceeded by one | `git diff --name-only f15564a..HEAD -- 'docs/**' ':!docs/plans/*' CHANGELOG.md` -> 11 paths, the eleventh this review record | this file is the review step's, not `C3`'s; not a landing defect |
| 4 | `SE-1`'s `Expiry (UTC)` cell reads oddly in all three carriers | `spec:1082`, `releases:638`, `closure:909` (byte-identical) | already carried as `F2`; correctable only by a `spec/` write, which would void the verdict |
| 5 | The range holds 14 commits, not 13 | `git rev-list --count 3fcf7ef..HEAD` -> 14 | the fourteenth is pass 4's record commit; no landing is missing |
| 6 | The ITSO's suite figure is not reproducible on Linux | `test_orchestration_transcripts.SkipSetTest` reddens under WSL CPython 3.14.4 | a platform artifact of the eleven WIN32/PTY skips, declared by that session; the win64 run is the acceptance figure |

### 11.7 Not verified by this pass

- **No POSIX run.** `os.umask(0o022)` -> `0o0` on this host, so `IT-3`'s at-rest
  permission control and `BLK-POSIX-FIXTURE` stay unmeasurable here; the `0700`/
  `0600` figures are WSL-only and are not claimed for the acceptance host.
- **Tk was never started and no MCP stdio session was driven**; `AC-31`'s `S5`/`S6`
  were read as code.
- **No `5bee32a` checkout**, so `AC-17`/`AC-30`'s baseline widths are quoted, not
  re-measured.
- **Oracle, ODT, browser and WCAG claims** (`BLK-ORACLE-05/06`, `BLK-ODT-07`,
  `BLK-WEB-RENDER`): no environment, nothing claimed, nothing disturbed.
- **The section 1 consultation was not re-performed**: OSV, GHSA and the KEV feed
  were unreachable from this session, so only the record's internal consistency
  and its stamps were checked.
- **The GUI snapshot allowlist** (`_public_row` stripping `endpoint`) is still
  asserted by no test: `git grep -rln 'endpoint' -- tests/` -> 0 files.
- **Nothing here is a security verdict.** Section 11.4 reviews the granted one; it
  does not replace it, and this record authorises no merge, no version branch and
  no tag.

### 11.8 What closes this row

1. `C-1`: the import **and** the redaction gate on the delta path, with the test
   that appends a record after the first window and asserts both the rendered line
   and the mask. Owner `developer`; `tester` verifies; no `spec/` write is
   involved and the verdict is unaffected.
2. `R-1` to `R-7`: the sentences as corrected above, by their owners, all
   documentation and **no `spec/` write**.
3. Re-run `cd tests && ../.venv/Scripts/python.exe -B -m unittest discover -s . -p
   "test_*.py" -t .` on a clean tree after the fix and record `Ran N` with its
   commit. A code fix must move the count by exactly the tests it adds, and a
   documentation correction must move it not at all.
4. No fresh specification verdict is owed while the blob does not move; the
   granted record at `ef668c20`/3237 stands, and `C5a`'s gate node keeps reading
   "the shipped blob is the pinned blob".
