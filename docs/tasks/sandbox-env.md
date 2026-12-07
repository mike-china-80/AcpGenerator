# Sandbox env — default-deny allowlist, run-scoped display grant, defined refusal (T2c)

Plan: [docs/plans/acpgen-and-monitor-plan.md](../plans/acpgen-and-monitor-plan.md)
revision v7, task `T2c` (plan §3, acceptance checks in §4.8, `OD-17` in §5.1,
`C13` in §4.3 for the review seats). Authority after this task:
[spec/acpgen_and_monitor.spec](../../old_spec/acpgen_and_monitor.spec), Part A §19.

**Role note — the ITSO's position is applied as written.** `agents/itso.md` states
the position and `OD-17` closes it: the three display variables are a **run-scoped
grant**, never a static allowlist entry. No `itso` session was available for this
task, so the position was applied directly from `agents/itso.md` and `OD-17`, and
this note records that no independent security review has read this commit. The
consequence is stated in §9: **the security clause set was written by this
commit, so the ITSO verdict is void at the new blob until it is re-issued.**

**Hosts.** Python rows: win64 CPython 3.14.7 (`../.venv/Scripts/python.exe`,
MSC v.1944 64-bit, `Windows-11-10.0.26300-SP0`), run from
`/mnt/c/DEV/AcpGenerator/tests` or `/mnt/c/DEV/AcpGenerator` as the row says.
`git`, `sha256sum`, `wc -l` and `grep` rows: WSL2 on the same worktree. A numeral
below carries the command that produced it; nothing is typed from memory.

## 1. The blob pin, before and after this write

| Point | `git rev-parse HEAD` | Authority lines | Authority sha256 |
| --- | --- | --- | --- |
| before this write (`git status --porcelain` empty at that moment; the two live writers' working-tree changes appeared later in the same session) | `0794e929fe391c53577b5df56d1fb17097f61234` | 2907 | `7176ab295f5ee80e14349ba0385a5b586d7c6da5b5581a4c71590ce7334d8b94` |
| after this write (Lead's commit pending; no commit run by me) | `0794e929` (unchanged) | 2948 | `bf7711f9a09c1b26826433e98831f69fe068b006a200d108a40ba1d548fe588d` |

Commands: `git rev-parse HEAD`; `sha256sum spec/acpgen_and_monitor.spec`;
`wc -l spec/acpgen_and_monitor.spec`; `git diff --numstat spec/` →
`57 16 spec/acpgen_and_monitor.spec`; `git diff -U0 spec/ | grep -c '^@@'` → **5**
hunks, at old lines 1691, 1702, 1708, 1718, 1781 — all inside Part A §19 and
nowhere else. The before-sha256 is the blob the plan's §4.0 rule pins and the
value the previous landing (`T1b-1a`) recorded, so the pin I started from is the
one the plan names.

**The blob moved, therefore every spec-quoting check and the gate verdict are
valid only at `bf7711f9` and must be re-issued before the next landing** (plan
§4.0.2, `C9`).

## 2. The allowlist: default-deny, handed to the spawn

`sandbox.ENV_ALLOWLIST` is now exactly eleven names — `PATH`, `HOME`,
`SYSTEMROOT`, `SYSTEMDRIVE`, `TEMP`, `TMP`, `USERPROFILE`, `APPDATA`,
`LOCALAPPDATA`, `COMSPEC`, `PATHEXT` — and `sandbox.DISPLAY_VARIABLES` is
`DISPLAY`, `WAYLAND_DISPLAY`, `XAUTHORITY`, with an **empty intersection**:

```
$ ../.venv/Scripts/python.exe -B -c "from orchestration import sandbox; \
  print(sorted(sandbox.ENV_ALLOWLIST)); print(sorted(sandbox.DISPLAY_VARIABLES)); \
  print(sorted(set(sandbox.ENV_ALLOWLIST) & set(sandbox.DISPLAY_VARIABLES)))"
['APPDATA', 'COMSPEC', 'HOME', 'LOCALAPPDATA', 'PATH', 'PATHEXT', 'SYSTEMDRIVE', 'SYSTEMROOT', 'TEMP', 'TMP', 'USERPROFILE']
['DISPLAY', 'WAYLAND_DISPLAY', 'XAUTHORITY']
[]
```

**Handed, not reported.** The old `sandbox_run` returned `env_keys` and the run
spawned with `env=None`, so the child inherited the console's whole environment
and the list proved nothing. The seam is now:

1. `sandbox.spawn_env(grant, environ)` builds the mapping — the allowlisted
   subset of the console environment, plus the grant, and it **refuses** a grant
   name outside the three display variables rather than dropping it;
2. `execute_step` (`orchestration/__main__.py`) asks `store.sandbox_for_run(run_id)`
   — a sandbox run gets `spawn_env(store.run_env(run_id))`, any other run keeps
   `env=None` and inherits, so the change is confined to sandbox spawns;
3. the mapping goes to `Codex`/`VibeAcp` → `AcpTransport` → `subprocess.Popen(env=…)`,
   which is the only place a child environment is set (`orchestration/acp.py`).

`acp.py` and `backends.py` needed no edit: both already accept and forward `env`;
the defect was that no caller ever passed one. That is why the evidence in §4 is
the child's own record of its environment.

## 3. The grant lifecycle: one flag, one table row set, one deletion point

| Step | What happens | Where |
| --- | --- | --- |
| request | `sandbox run NAME "REQUEST" --display`, or `"display": true` on the MCP tool `orchestration_sandbox_run` | `__main__.py`, `mcp.py` |
| resolve | `sandbox.display_grant()` reads the console environment, classifies the display, and **raises before any row exists** when the display is refused | `sandbox.py` |
| record | `Store.grant_run_env(run_id, grant)` writes `run_env(run_id, name, value)` in the console's own `Store`, replacing any earlier set | `state.py` |
| hand | `execute_step` → `spawn_env` → `Popen(env=…)` for that run only | `__main__.py`, `acp.py` |
| delete | when the run's **last** step finishes (`Store._finish` sees no current step) and when the run is **dropped** (`Store.drop_run`) | `state.py` |

A stopped run keeps its grant, because a stopped run is resumable and not ended.
`XAUTHORITY` is granted only together with an explicit display grant, so a
console with `XAUTHORITY` set and no display grants nothing.

The MCP caller is covered by the same path — it records the same rows, and the
child environment is decided at the start call site, not at `sandbox_run` — and
the flag is passed through explicitly so the two callers cannot drift:
`tests/test_orchestration_sandbox.py::McpCallerTests`.

## 4. The check is set equality, and the child is the witness

`tests/test_orchestration_sandbox.py` (30 cases) starts a **real child** through
`Codex` → `AcpTransport` → `Popen`, with a Python fixture that writes its own
`os.environ` to a file, and asserts `set(child) == allowlist ∩ parent ∪ grant`,
both granted and ungranted, with `PATH` present, the sentinel
`ACP_SANDBOX_LEAK_SENTINEL` absent without a grant and the display variables
absent, then present with it.

The controlled run, `build/previews/t2c/demo.py` (git-ignored), on
win64 CPython 3.14.7:

```
static allowlist (sandbox.ENV_ALLOWLIST): ['PATH', 'HOME', ..., 'PATHEXT']
intersection (must be empty): []
synthetic parent keys: ['ACP_SANDBOX_LEAK_SENTINEL', 'DISPLAY', 'ODT_PASSWORD', 'PATH', 'SYSTEMDRIVE', 'SYSTEMROOT', 'XAUTHORITY']
spawn_env(no grant): ['PATH', 'SYSTEMDRIVE', 'SYSTEMROOT']
child with no grant: ['PATH', 'SYSTEMDRIVE', 'SYSTEMROOT']
display_grant(parent): ['DISPLAY', 'XAUTHORITY']
spawn_env(grant): ['DISPLAY', 'PATH', 'SYSTEMDRIVE', 'SYSTEMROOT', 'XAUTHORITY']
child with the grant: ['DISPLAY', 'PATH', 'SYSTEMDRIVE', 'SYSTEMROOT', 'XAUTHORITY']
console refusal: exit 1, stderr lines 1: ['Error: DISPLAY names a non-local host; unset it or forward one with ssh -X.']
console refusal stdout (must be empty): ''
```

Repeat: `../.venv/Scripts/python.exe -B build/previews/t2c/demo.py` from the
repository root. The child's keys equal the mapping handed to `Popen` in both
cases, and the sentinel and `ODT_PASSWORD` never appear.

**Each asserted property has a planted violation** that must redden it, executed
by `build/previews/t2c/planted.py` (same host):

| Planting (in-process only) | Cases that reddened |
| --- | --- |
| hand the child the whole console environment | `ChildEnvironmentTests.test_child_environment_without_a_grant`, `StartCallSiteTests.test_a_sandbox_run_without_a_grant_is_handed_the_allowlist_only` |
| a display variable back in `ENV_ALLOWLIST` | `GrantContentsTests.test_no_display_variable_is_a_static_allowlist_entry`, `ChildEnvironmentTests.test_child_environment_without_a_grant` |
| the grant outliving its run | `RunEnvGrantTests.test_the_grant_is_deleted_when_the_run_ends`, `SandboxRunGrantTests.test_the_grant_is_gone_when_the_run_ends` |
| a refusal that echoes the value | `DisplayMatrixTests.test_the_refusal_repeats_no_part_of_the_value` (both values), `ConsoleRefusalTests.test_a_refused_display_prints_one_line_and_exits_one` |

`plantings that failed to redden: 0`. The text-level planted control is inside
the suite: re-inserting `` plus `DISPLAY`, `XAUTHORITY` `` into the §19.1
allowlist sentence reddens
`AuthorityTextTests.test_the_predicate_notices_a_planted_static_entry`.

`tests/test_orchestration_state.py` (17 cases) covers the module that had no test
module: it observes the `0700` directory / `0600` database request through a
recording `os.chmod`, replays the same predicate against a **temporary copy of
`state.py` with both constants widened to `0o777`/`0o666`** and requires it to
red, tolerates a platform that refuses `chmod`, and covers the grant lifecycle
(round trip, per-run scoping, replace-not-merge, unknown run, non-string values,
survives a step boundary, deleted at the end, kept by a stopped run, deleted by
`drop_run`).

## 5. The refusal matrix, defined

| Value | Class | Result under `--display` |
| --- | --- | --- |
| `:0`, `:0.0`, `:99` | local (unix socket) | granted, under the run |
| `localhost:10`, `localhost:10.0`, `LOCALHOST:11` | forwarded | granted, under the run |
| `127.0.0.1:10` | forwarded | granted, under the run |
| `[::1]:10`, `[::1]:10.0` | forwarded | granted, under the run |
| `evil.example.invalid:5555`, `10.20.30.40:7` | refused: non-local host | `Error: DISPLAY names a non-local host; unset it or forward one with ssh -X.`, exit 1, **no run created** |
| `host`, `` (empty), `localhost:`, `:x`, `::`, `[::1]`, `host:1.2.3` | refused: malformed | `Error: DISPLAY is malformed; unset it or forward a loopback with ssh -X.`, exit 1, no run |
| absent, and `--display` not given | default-deny | no display variable, no fallback |

Loopback TCP is **granted, not refused**, because the §19 norm requires `ssh
-X`/`-Y` to work from a sandboxed run and `ssh -X` sets `localhost:10.0`: a
refusal there would breach the very norm that motivates the grant. The display
number therefore accepts `N` or `N.M`.

The refusal **never repeats the value** — a `DISPLAY` can carry a host name — and
takes the §5.2 item 16 shape: one line, `Error: ` prefix, exit 1, nothing on
stdout. Both messages fit the 80-column budget with the prefix: `Error: ` + 68 =
**75** columns (non-local host) and `Error: ` + 65 = **72** (malformed), measured
with `len('Error: ' + sandbox.REFUSED_DISPLAY)` / `…MALFORMED_DISPLAY` on the
host of §4, so the Part A console-width clause of `T1b-2` will not have to clip
them. `XAUTHORITY` alone is not a display grant; `WAYLAND_DISPLAY` alone is.

## 6. §19 as amended (the diff this commit carries)

Five hunks, Part A §19 only:

1. §19.1's command block: `sandbox run NAME "REQUEST" [--display]`, comment
   `start the run; --display adds this run's display grant`.
2. §19.1's `sandbox run` bullet: the sentence now ends at `… (Windows system
   vars); adding any other variable to it is a defect`, and gains **"The allowlist
   is handed to the spawn, not reported"** with `sandbox.spawn_env` and the
   transport named as the seam.
3. §19.1's static sentence **loses** `` plus `DISPLAY`, `WAYLAND_DISPLAY`,
   `XAUTHORITY` `` — struck, not weakened. The GUI-client rationale that
   sentence carried (monitoring GUI §16, the `achat` client of Part C §6, WSL/WSLg,
   SSH X11 forwarding) is preserved inside the new grant bullet.
4. Two new §19.1 bullets: **"The display grant is run-scoped, never an allowlist
   entry"** (`OD-17`, `sandbox.display_grant`, the flag and the MCP property, the
   `run_env` table, the two deletion points, the no-fallback rule, `XAUTHORITY`'s
   coupling, and `spawn_env`'s refusal of a fourth variable), and **"The display
   refusal is defined, not assumed"** (the matrix, the loopback rationale, the
   no-run rule, the one-line shape, no echo). A third bullet records the named
   residue of §7.
5. §19.4's test bullet: the old "contains only the allowlisted minimal env"
   sentence is replaced by **set equality against the child's own record**, in
   both cases, with the sentinel, the `XAUTHORITY` coupling, the step-boundary
   survival, the deletion points and the matrix — its own test sentence, in the
   same commit, as `T2c` required.

No requirement ID and no uppercase RFC 2119 keyword was added: Part A's amended
blocks own the `R-A-` namespace (`R-A-01`…`R-A-11`), and
`tests/test_spec_truthup.py::test_no_uppercase_keyword_lives_outside_a_requirement_item`
counts `11` keywords — measured identical before and after this write
(`../.venv/Scripts/python.exe -c "…re.findall(KEYWORD_RE…)"` → `11`, ids
`R-A-01`…`R-A-11`). §19's existing declarative style is kept.

## 7. Residues

- **Named residue: `WAYLAND_DISPLAY` without `XDG_RUNTIME_DIR`.** Granted when the
  console has it, useless in practice because `XDG_RUNTIME_DIR` is neither
  allowlisted nor granted, so a Wayland client cannot find its socket. Written
  into §19.1 so the gap is one named place rather than a silent absence; a GUI
  client under WSLg is expected to use `DISPLAY` until that variable is decided.
- **No real display exists in this environment.** No X server, no Wayland
  compositor and no `ssh -X` session were available, so nothing here proves that
  a granted display renders. What is proven: the classifier, the grant, the
  child's key set, the refusal text and its exit code. Not proven: a window.
- **`XAUTHORITY` travels as a path.** The grant stores the path of the authority
  file in the console's own `Store` (directory `0700`, database `0600` on POSIX;
  on Windows the NTFS ACL is the control and the POSIX mode is unasserted —
  `BLK-POSIX-MODE-01/02`, ITSO OBS-3). The cookie itself is never copied, and the
  sandbox agent runs as the same OS user anyway (§19.1, ITSO OBS-4).
- **A grant is not a credential boundary.** The three variables are handed to a
  child that already shares the operator's home directory and git identity; the
  change removes the *inherited* display, not the user's authority over their own
  session.
- **The console's own runs still inherit.** Only a run with a `sandboxes` row is
  default-deny. Widening the allowlist to every run is a different decision and
  was not taken here.
- **A sandbox run's `cwd` — fixed at the v2.3.0 implement pass, not left as
  observed.** §19.1 says the child runs with `cwd` = the sandbox path, and the
  managed row already recorded that path; `execute_step` spawned with the
  console's workspace instead, because `sandbox run` starts no process and the
  worker is a later `orchestration start` invocation from whatever directory the
  operator is in. The fix is at the start call site:
  `execute_step` resolves `store.sandbox_for_run(run_id)` once and hands the
  backend `sandbox_module.resolve_contained(workspace, row["path"])`, so a
  sandbox run's child works in the worktree and an ordinary run keeps the
  console workspace. No column was added to `runs`, and neither `§19.1` nor any
  other specification clause moved for it. Evidence: the seam assertion
  (`StartCallSiteTests`, which records the workspace the backend is constructed
  with) plus the child's own recorded `cwd` through `execute_step`
  (`ChildWorkingDirectoryTests`), one for a sandbox run and one for an ordinary
  run.

## 8. Verification: the modules I own and the modules that import them

Run from `/mnt/c/DEV/AcpGenerator/tests` on win64 CPython 3.14.7 with
`../.venv/Scripts/python.exe -B -m unittest <module>`:

| Module | Tests | Result | Why it is in the set |
| --- | --- | --- | --- |
| `test_orchestration_sandbox` | 30 | OK | new, this task |
| `test_orchestration_state` | 17 | OK | new, this task |
| `test_orchestration_transcripts` | 57 | OK | imports `orchestration.state.Store` and `mcp` |
| `test_orchestration_monitor_follow` | 8 | OK | imports `orchestration.monitor` (state, transcripts) |
| `test_acpgen_diff` | 26 | OK | imports `orchestration.backends` |
| `test_static_scans` | 12 | OK | scans every `orchestration/*.py` (stdlib only, no socket, no `signal`) |
| `test_spec_authority` | 6 | OK | reads the authority I wrote |
| `test_spec_truthup` | 42 | OK | reads the authority's blocks, ids and keywords |
| `test_suite_size` | 6 | OK | collection gate; two new modules must collect and execute |
| `test_acpgen_packaging` | 39 | OK | imports `orchestration.delivery`; `__version__` unaffected |

Total across those ten modules: **243 tests, all green**, `Ran` lines as above.
The two new modules also collect and pass through the discovery path the plan's
acceptance command uses — `../.venv/Scripts/python.exe -B -m unittest discover -s
. -p "test_orchestration_s*.py" -t .` → `Ran 47 tests … OK`. The full suite was
**not** run (not authorised for a single task writer); no figure here is a suite
figure and none may be quoted as one.

Two pre-existing conditions met while running this set, neither caused by this
task and neither fixed by it:

- `test_orchestration_delivery` cannot be run **on its own** from `tests/`: it
  imports `orchestration` without inserting the repository root into `sys.path`,
  so it only loads after another module has done so. Proof: `unittest
  test_orchestration_delivery` → `ModuleNotFoundError: No module named
  'orchestration'`, while `unittest test_acpgen_diff test_orchestration_delivery`
  → `Ran 37 tests … OK`. Pre-existing; the file is untouched by this task.
- `tests/test_design_checklist.py` and `docs/design/**` were **being edited by
  another writer** during this task (`git status --porcelain` showed them
  modified/untracked), and their result moved between two runs of the same
  command. Not read as evidence either way and not touched.

## 9. Pinners, and what this write voids

- The **blob pin** is §1: `0794e92` / 2907 lines / `7176ab29…` before,
  `0794e92` / 2948 lines / `bf7711f9…` after.
- **This write touches the security clause set** — `C12`/`IT-10` name "the
  sandbox-over-ACP section and its `Guardrails` sub-heading" as part of it, and
  §19.1 is where the allowlist norm lives. Under the standing blob-pin rule
  (`AGENTS.md`, `T0`'s note), **the ITSO verdict is void at `bf7711f9`**: no
  earlier verdict, review result or acceptance check carries over to the new
  blob, and the gate is re-run before the next landing. This note issues **no**
  gate verdict and **no** security verdict.
- `T11`'s forthcoming `tests/test_spec_blob_pin.py` must pin `bf7711f9…` /
  2948 lines, or whatever blob survives the landing order, and its enumerated
  heading set still resolves — the §19 headings themselves are unchanged
  (`grep -n '^### 19\.\|^## 19\.' spec/acpgen_and_monitor.spec` → `## 19.`,
  `### 19.1`, `### 19.2`, `### 19.3`, `### 19.4`).
- `IT-5` and `IT-6` (the display-refusal definition and the run-scoped grant) are
  the conditions this task carries; the evidence each names is the set-equality
  test, the matrix and the §19 text above.
- Not claimed: that a display was rendered, that `ssh -X` was exercised, that a
  grant reaches a real `vibe-acp`/`codex app-server` process. No such process
  exists on this host (`shutil.which('codex')` → `None`, `shutil.which('vibe-acp')`
  → `None`), which is exactly why the fixture child is a Python script and why
  `sandbox_run`'s success path is exercised with `agent_server_command` patched.
