# AcpGenerator v2.3.0 — review record (independent acceptance verification and security review)

| Key | Value |
| --- | --- |
| Reviewed commit | `2c957dd294a738674adcd090895f84984c47b5e4`; the reviewed diff is `e26062a..HEAD` — `git rev-list --count e26062a..HEAD` → **20** commits, `git diff --numstat e26062a..HEAD \| wc -l` → **161** files, 22123 insertions, 3610 deletions. `main..e26062a` is earlier integrated work and was not reviewed |
| Branch / worktree | `task/acpgen-v2.3.0` / `/mnt/c/DEV/AcpGenerator`; `git status --porcelain` empty before and after every reviewer command |
| Contract of record | [plan](../plans/acpgen-and-monitor-plan.md) revision v7 §3 (task set), §4 (acceptance checks), §4.3 (`C1`–`C13`), §7 (`IT-1`–`IT-11`), §8; [spec/acpgen_and_monitor.spec](../../spec/acpgen_and_monitor.spec) `sha256` `39d7620b898ef21b7f7e5111bc7675f626f868263777e60999205806e1a29376`, 3074 lines |
| Task note under review | [acpgen-v2.3.0.md](./acpgen-v2.3.0.md) (owner `documentalist`); release document [../releases/v2.3.0.md](../releases/v2.3.0.md) |
| Reviewers | `tester` (independent acceptance verification, own session), `itso` (independent security review, own session), primary thread (reconciliation and independent reproduction) |
| Mode | read-only. No reviewer wrote to the repository; every scratch artifact stayed outside it. The only file added by this step is this record |
| Host / interpreter | win64 CPython **3.14.7** (`.venv/Scripts/python.exe`, `MSC v.1944 64-bit`, `Windows-11-10.0.26300-SP0`); WSL2 `git`, `sha256sum`, `wc -l`, `grep` on the same worktree |
| Review verdict | **not accepted.** Three blocking findings — the argv-array secret leak (F-1), the `§19.1` `cwd` divergence (F-2) and the undelivered `set-cookie` requirement (§3.1 item 1) — plus `IT-11` open; five operator decisions in §4 |
| Security verdict | **withheld, blocking** — an adverse ITSO verdict at this blob; `IT-3`, `IT-10`, `IT-11` cannot close |

This record carries the two independent contributions as their authors wrote them,
a reconciling section that marks which findings the primary thread reproduced
itself, and the findings neither contribution raised. Where a contribution's own
wording is corrected, the correction is marked and argued in §3. It is **not** the
task note: [acpgen-v2.3.0.md](./acpgen-v2.3.0.md) stays the `documentalist`'s file,
and the findings below are for its owner to integrate.

## 1. Acceptance verification — `tester`, independent session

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

## 2. Security review — `itso`, independent session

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
`docs/tasks/L7.md:30` carries `?token=94d0d6780d5aec01307449f79d7e29fe`. Inert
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

## 3. Reconciliation — primary thread

Every finding below was reproduced independently, with the command shown, at
`2c957dd` and a clean tree.

| Finding | Reproduced | My command and result |
| --- | --- | --- |
| **F-1** argv-array leak | **yes, blocking** | `redact({'command': ['mysql','--password','s3cret']})` → unchanged; `render([session/update with rawInput.command = ["deploy","--password","hunter2"]])` → the secret printed in the line. The same value in one string masks correctly |
| **F-2** `§19.1` `cwd` | **yes** | `spec/acpgen_and_monitor.spec:1768` "cwd = the sandbox path"; `orchestration/__main__.py:417` `Path.cwd()`; `acp.py:52` `Popen(cwd=self.workspace)`; `sandbox.py:220` records `workspace=str(path)` and starts nothing; `docs/tasks/acpgen-v2.3.0.md:359` states the opposite; `grep -n -i cwd docs/monitoring.md` → no hit |
| **F-3** additive-only heading set | **yes** | importing the module read-only: baseline delta `([], [], [])`; appending `## 21. Secrets and credentials` to the authority and `## 5. Secrets at rest` to the component spec both leave `([], [], [])`; 7 declared locators |
| **F-7** committed token | **yes** | `git grep -n 94d0d6780d5aec01307449f79d7e29fe` → `docs/tasks/L7.md:30` only |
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

## 4. Operator decisions required

None of these is settled by the reviewers; each blocks acceptance until it is.

| # | Decision | Why the reviewers cannot take it | Choices |
| --- | --- | --- | --- |
| D-1 | The argv-array leak (F-1) | it is `T2b`'s code against `R-A-03`'s norm; a fix changes a security clause set and voids the ITSO verdict a second time | fix now in `T2b` and re-review · register `BLK-REDACT-ARGV-VALUE` and proceed · handle separately |
| D-2 | `set-cookie` masking | plan §4.8 `T2b` requires "`set-cookie: …` are masked"; `R-A-03`'s closed eight names exclude `cookie`, so the two cannot both hold. The implementation registered `BLK-REDACT-OPEN-KEYS` instead and the note records it | widen the closed key set in the authority (spec write, re-pin, ITSO re-review) · keep the blocker and amend plan `T2b`'s text · handle separately |
| D-3 | `§19.1`'s `cwd` (F-2) | it is an authority sentence against the spawn; either side can move | fix the spawn to the sandbox path · amend `§19.1` and re-pin · record as a blocker and correct the two documents now |
| D-4 | `IT-11` (advisory consultation and the hash-pinned lock) | the consultation has now been performed by the ITSO and is recorded in §2.2; the lock half needs an owner and a manifest decision | commit the §2.2 record now and keep the lock open · complete and hash-pin the lock before the boundary · time-bound acceptance with a reopen trigger |
| D-5 | `BLK-POSIX-FIXTURE` at the implement boundary | the note records the ITSO's acceptance as time-bound "to v2.3.0's implement boundary", and an expired acceptance blocks the release. Implementation output reports it expiring at this boundary | re-accept explicitly for `v2.3.0` · reopen the one-line fixture fix and run POSIX · block the release |

## 5. What this record does not claim

- **No acceptance.** The verification verdict is `PARTIAL` and the security
  verdict is withheld; the review is not an approval and closes neither `C9` nor
  `C12`/`IT-10`.
- **No security approval, no exception, and no "approved with open findings"
  state.** F-1 and F-2 are open at this blob.
- **No POSIX result.** Every suite numeral here is win64 only; the fixture defect
  and the at-rest permission control remain `BLK-POSIX-FIXTURE` and `IT-3`.
- **No browser, terminal, database or ODT claim** beyond what §1.5 and §2.4 say.
- **No claim that the numerals I did not re-run are wrong.** Anything not listed
  in §3 is "claimed by" the role that measured it, or not measured at all.
