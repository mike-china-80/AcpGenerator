# Contributions — run `054582fed0fe`, review of the third attempt

Delivered by two generic subagents, each given its role id, its scope and its
exact profile path in this worktree, each instructed to read `AGENTS.md` and that
profile before acting. Both read-only: neither wrote a file in the repository and
neither changed git state. Reproduced with one redaction: every occurrence of the
operator's home directory is written `~/` (`IT-07`, `RS-476`), so this carrier
does not repeat the username `run-054582fed0fe-contributions-2.md` carries. For
the task-note owner
([`docs/tasks/orchestrator-gui-v2.6.0.md`](../tasks/orchestrator-gui-v2.6.0.md))
and for the `documentalist`'s next carrier pass.

---

## `tester` — `agents/tester.md`

**Verdict (scope: this attempt's increments, `1bf8b33`): Pass with reservations.**
All nine findings `F12`…`F20` are materially fixed in `c11037e`: the served
behaviour is present when driven, and the census and the six gate modules
reproduce the note exactly. Table rows: `F12`, `F13`, `F14` (3 of 4 rows), `F15`,
`F16` (2 of 6 rows), `F17` (1 of 2 halves), `F18`, `F20` (8 of 10 rows) redden.
The reservation is evidential, not behavioural: for `F12` (2 of its 3 named rows),
`F16` (4 of 5 probe rows), `F17` (the as-built half) and `F19` (no row at all) the
rows the note names stay **green** when the claimed fix is reverted in a copy, so
those four fixes are unguarded by the row that certifies them.

**Venue.** Two `/tmp` copies were reaped mid-run (a `tests/` loop died at module
19 and again at module 26 with the tree absent — the `RG-51`/`RS-206` class this
repo already documents). Copies were therefore made under `/var/tmp/t054582/`:
`git clone --no-hardlinks /mnt/c/DEV/AcpGenerator /var/tmp/t054582/head`
(`1bf8b33`) and `…/base` (`git checkout c9d96be`). Archive-only copies
(`git archive`) cannot run rows that read history (`test_release_docs` →
`git show e3a06b0` → status 128, a venue artefact, not a defect).

### Findings

| id | sev | Evidence (command → output) | Recommendation |
| --- | --- | --- | --- |
| T-1 `F12` rows 2–3 insensitive | medium | In `c12` (`server.py` branch forwarding reverted): `test_the_field_s_value_reaches_the_service_request` → `FAILED (errors=1) KeyError: 'branch'`; `test_the_window_shows_the_sentence_the_command_line_prints` → `OK`; `test_the_same_sentence_is_what_the_service_answers` → `OK` (both patch `client.request`, never the tier's forwarding) | re-anchor `F12` on the forwarding row only, or make rows 2–3 read the value the tier actually sent |
| T-2 `F16` 4 of 5 probe rows insensitive | medium | In `c16a` (`bridge.spawnable_executable` body → `return name`): `ProbeEnvironmentTests.test_the_argv_…` `OK`, `test_an_unresolvable_command_spawns_nothing` `OK`, `ProviderActionTests.test_an_unresolvable_cli_…` `OK`, `GitChildTests.test_the_executable_that_runs_is_the_resolved_one` `OK`; only `test_a_file_named_like_the_client_beside_the_service_is_not_run` `FAILED (failures=1)`. Cause: `tests/test_web_usage.py:92` patches `bridge.spawnable_executable`, so four rows assert the stub | give each row the real resolver (`_REAL_RESOLVER`, `test_web_usage.py:85`) or a plant handed to the shipped function |
| T-3 `F17` as-built half unguarded | medium | In `c17` (`launch-surface.md` back to `670:def render_launch_page`, `Ran 29 tests`; both inventory rows and both `COMPONENT_NAMES` entries removed): `DerivationTests` `OK`, `FenceTraceTests` `OK`, `ComponentInventoryTests.test_component_names_equal_the_declared_set` `OK`. In `c17b` (inventory rows removed only): that row `FAILED (failures=1)` | add one row comparing `launch-surface.md`'s declared line numbers and `Ran N` with a re-measured figure |
| T-4 `F19` no row reddens | **high** (evidence) | In `c19` (note row 125 back to "collects and passes standalone at this head"; release §:119 re-attributed to `test_web_choices`): `tests.test_carrier_figures` `Ran 40 tests OK`, `tests.test_release_docs` `Ran 24 tests OK`; the named row `CitationAnchorTests.test_each_document_cites_at_least_one_anchor` `OK` | add a row asserting the delivery module's invocation claim and the `R-OG-20.7` module attribution in both carriers |
| T-5 `F15` CLI row hangs rather than reddens | medium | In `c15` (`role_pair_refusal` → `""`): form row `FAILED (failures=1)` ✓, resolver row `FAILED (failures=1)` ✓, `test_the_command_line_refuses_that_pair_in_one_error_line` prints `a5299fb3f170 / plan: running (attempt 1)` and does not terminate within 60 s (`timeout 60`) | assert on the role resolver's refusal line, and keep the `main()` row behind a spawn stub so it fails in one assertion |
| T-6 `F20` residual: usage table cells | low | In `c20j` (Qwen "CLI found" → `~/.local/bin/qwen`, then anthropic "form that worked" → `source 1 answered`): `UsageFormTableTests` `Ran 2 tests OK`. The row compares only columns 2–4 (`test_carrier_figures.py`, `test_the_table_carries_one_row_per_card_in_the_card_order`) | compare column 1 and column 6, or drop the claim that the table is regenerated |
| T-7 `F14` timeout reason is the empty-answer sentence | low | `python3 probe_served.py` in `head`: `F14 timeout models=['m1','m2'] read_at=2026-12-09T10:00:00Z reason="The agent's listing command answered no model…"` — the same literal the empty answer gives. `R-A-62` asks the reason be recorded; "answered no model" misdescribes a child that never answered | one sentence per outcome, `LISTING_FAILED` distinct from an empty answer |
| T-8 host/venue failures, no regression | info | `test_web_server` `Ran 46 FAILED (failures=3)` identically at `base` and `head` (all three `'ENFORCED' != 'DEGRADED'`, e.g. `tests/test_web_server.py:1146`); `test_web_gate` 10 failures, `test_web_runtime` 1 + 3 skips, `test_orchestration_sandbox` 3 — identical at base; `test_runner_parity`/`test_static_scans`/`test_suite_size` `FAILED (errors=1) ModuleNotFoundError: No module named 'support'` at base and head under the `tests.<module>` form | record the invocation each of the three needs (as `F19` did) |

### Readings measured

**1. Census, module by module, at HEAD** — `python3 -m unittest tests.<module> <
/dev/null`, one process each, 45 rows of "The 3.14.10 census": **all 45 counts and
verdicts equal the note** (29, 24, 40, 31, 52, 33, 20, 11, 2, 4, 5, 4, 3, 7, 8, 6,
7, 32, 20, 4, 45, 42, 17, 32, 63, 24, 6, 23, 44, 3, 7, 19, 48, 51, 14, 39, 24, 18,
34, 45, 26, 34, 12, 32, 55, all `OK`). No module differs.

**2. Gate modules** — `test_spec_blob_pin` `Ran 23 OK`, `test_spec_truthup`
`Ran 44 OK`, `test_carrier_figures` `Ran 40 OK`, `test_v250_floor` `Ran 3 OK`,
`test_release_docs` `Ran 24 OK`, `test_orchestration_module_manifest` `Ran 7 OK`.
Six green at their published counts.

**3. Regression vs base `c9d96be`** (only differences): `carrier_figures` 33→40,
`orchestration_choices` 21→33, `orchestration_questions` 39→45, `release_docs`
21→24, `web_hygiene` 42→48, `web_launch` 17→51, `web_read_api` 44→45, `web_routes`
24→34 — all additive rows; `web_controls` (19), `web_provider_verbs` (18),
`test_orchestration_task_branch` (32) are new modules absent at base. Cause: the
increments' own rows. No module loses a test and no verdict flips.

**4. Driven served behaviour** (`python3 /var/tmp/t054582/probe_served.py`,
`orchestration.web.client.request` patched):

- `F12` head: `POST /api/flows` with the field sends
  `{"action":"launch","branch":"task/release-v2.6.0-models","confirm":true,"phase":"dev","spec":"spec/flow.md"}`,
  status 200; the no-field control sends no `branch`. `c12`: identical status 200
  **without** `branch` — the defect reproduced.
- `F13` head: reply
  `{"code":"ok","catalogue":{…"models":["large-1","fast-2"],"read_at":"2026-12-09T10:00:00Z"},"kind":"vibe"}`;
  `c13`: `{"code":"ok"}` only.
- `F14` head: timeout, unresolvable and empty answer each keep `['m1','m2']` and
  `read_at=10:00`, `sidecar_moved=False`; `c14`: each writes `models=[]`,
  `read_at=11:00`, `sidecar_moved=True`, `reason=''` — the erased measurement
  reproduced.
- `F15` `c15`, `F18` `c18` (`PROVIDER_MODEL_COMMANDS["google"]=("antigravity","models")`:
  `ClosedSetTests` `FAILED (failures=1)`), `F17` `c17b`, `F20` plants all as in
  the table.

**5. UI census** (`python3 ui_census.py`, served markup + `app.js`): `/launch` 46
controls (`EXPECTED`, `test_web_controls.py:81-91`), `/runs/{id}` 6, `/providers`
31, `/ollama` 4; `unbound_controls(body) == 0` on each. Handlers: `button.action`
→ `openConfirm` → `applyAction` POST to `data-route` (`app.js:445-447`),
`select.action[data-mode]` → change → same confirm (`app.js:450-457`),
`select[data-catalogue]` → change → `GET /api/catalogue/{kind}`
(`app.js:536-540`), `#confirm-accept`/`#confirm-cancel` (`app.js:550-557`),
`summary` native, labelled inputs → the `launch` POST `/api/flows`, and per-card
`usage`/`test` rows (`/api/providers/{id}/usage|action`). **No dead control
found.** The census reddens: a planted `<button class="inert-control">Ghost</button>`
gives `0 → 2 unbound` naming it; a planted `data-action="use"` on a route the tier
does not serve gives `1 unbound`. **There is no `/settings` route**
(`server.py:77-88`): the settings-shaped surface is `/providers` + `/ollama`,
both censused. Rendering at 320/768/1280 px **Not Tested** (`RD-468`).

**6. Plan §5** — `W0` Pass (planted inert span reddens; `/profiles/analyst` count
literal unchanged); `W2` Pass (`dialog id="confirm"` 1 on `/providers`, `/ollama`,
`/launch`, 0 on `/`; `inert-control` 0; `type="password"` 0); `W3` Pass on
declarations (`app.css`: `white-space: nowrap` 0, `text-overflow: ellipsis` 0,
`overflow-wrap: anywhere` 4, one `main` `overflow-x` carrier); `W4` Pass on
admission (`GET /api/providers/anthropic/usage` → `405 Allow='POST'`; `POST`
without `confirm` → `502 no_value`, i.e. admitted); `W7` Pass (`<details` 1, no
`open`, summary carries `<span data-role-count="0">0</span>` at `server.py:870`);
`W8` Pass (`F12` driven row); `W5`, `W6`, `W9` rely on their modules, all green;
`W10` **Not Tested** (gate-interpreter suite figure not measured here), its six
gate modules green.

### Not Tested

- The gate-interpreter suite reading (`Ran 1959`, `OK (skipped=6)`) — this host is
  Linux/9p; no verdict claimed.
- Rendering at 320/768/1280 px for launch, run, providers, ollama (`RD-468`).
- `W5`'s posted fourth model against the service: my launch probe was refused
  earlier by the spec-path check (`400 path_outside_spec`, the fixture root is a
  state dir, not a workspace); the shipped row `test_web_launch` is green.
- `W6` end-to-end role launch through a stub client and `W9`'s Stop/orphan
  transaction: rows green, not driven by me.
- The eleven documents' figures beyond the census/usage/anchor rows; `AF_UNIX`
  end-to-end launch (`RS-276`).
- Mutation testing (`mutmut`) and coverage measurement: not installed/attempted.

No file in `/mnt/c/DEV/AcpGenerator` was created, modified or deleted; all
mutation happened under `/var/tmp/t054582/`.

---

## `itso` — `agents/itso.md`

### (a) Verdict for this scope — **withheld** (recorded as a reservation, `agents/team_lead.md` rule 10)

Scope: independent security review of `c9d96be..1bf8b33` on
`task/orchestrator-gui-v2.6.0`, focused on the third attempt `c11037e` and the
sandbox seam of `1bf8b33`. Measurements taken at `git rev-parse HEAD` →
`1bf8b33c4c3546b4715c0b8eb444a6744c91341d`; `git status --porcelain` empty on
entry and on exit. **Verdict withheld** because four reservations below are open
(`IT-01`…`IT-03` Medium, `IT-04`…`IT-07` Low) and because one required
vulnerability-intelligence source (GitHub Security Advisories) was unreachable,
which per `agents/itso.md` §1 is a documented finding and not a clean reading.
Nothing here blocks the `dev` step: no escalation, no global gate set.

Reasons in one line each: `_spawnable`'s writability limb is **inert on the
platform this console is measured on** (`nt`); the resolve→spawn window is still
a **stat-then-exec-by-path TOCTOU**; the sidecar **owner-only claim is
unenforceable on the operator's own 9p tree**, and the temp-name write follows a
planted symlink; the "one resolver" sentence is **true only for the bridge and git
tiers** — four other spawn seams remain bare-name.

### (b) Findings (reservations: severity, evidence, owner, reopen condition)

| id | sev | evidence (path:line / command) | recommendation, owner, reopen |
| --- | --- | --- | --- |
| IT-01 | **Medium** | `orchestration/bridge.py:1449-1465` — `_spawnable` returns `True` for any regular file when `os.name == "nt"` (`:1463-1465`, comment "nt reports one mode for every file… `BLK-POSIX-MODE`, `RS-400`"). The measured host in the tree is win64 (`docs/tasks/dependency-lock.md` §1 "win64, CPython 3.14.7"; `requirements-db.lock` header "win64, CPython 3.14"). So `F16`'s only *writability* guard is a no-op exactly where it ships: the fix reduces to "absolute path, not PATH at spawn time". | State the platform limit where `R-A-62` is claimed closed; add an ACL check (or an ownership check: `os.stat().st_uid == os.geteuid()`) on `nt`. Owner **developer**. Reopen: next release, or the first non-Windows deployment. |
| IT-02 | **Medium** | `bridge.py:1480-1481` (`spawnable_executable` = `executable_path` + `_spawnable`) then `Popen([executable, …])` at `:1513-1519`, `:1145-1151`, `:1730-1736`; `delivery.py:332` then `:336-343`; `sandbox.py:169` then `:172-175`. `os.stat` then exec **by path** — no fd-pinned exec (`O_PATH`/`fexecve`) and no `st_dev`/`st_ino` re-check after spawn. | Accept explicitly as residual, or pin the fd. The realistic precondition is write access to the resolved directory; for `/usr/bin/git` that is root, **but** `executable_path` (`bridge.py:1436`) *adds* `~/.local/bin`, `/usr/local/bin`, `/opt/homebrew/bin` regardless of `PATH`, so a directory the operator's own uid can rewrite is always searched. Owner **developer + operator** (acceptance). Reopen: any change to `executable_path`'s directory list. |
| IT-03 | **Medium** | `bridge.py:1216-1238` `write_json_owner_only`: `temp = path.with_name(name + ".tmp")` (`:1225`), `os.open(temp, O_WRONLY\|O_CREAT\|O_TRUNC, 0o600)` (`:1227`) — no `O_EXCL`, no `O_NOFOLLOW`; then `os.replace(temp, path)` (`:1233`). A pre-existing symlink at `<name>.json.tmp` is followed, so the catalogue/usage/measurement JSON is written into an attacker-chosen file, and the symlink is then renamed onto `path`. `os.chmod(…, 0o700/0o600)` (`:1222`, `:1235`) is swallowed by `except OSError`. Measured: on this host `/mnt/c` is `v9fs` and `chmod` is inert — `mkdir /mnt/c/DEV/itso-probe && chmod 700` → `drwxrwxrwx 777`; `chmod 600 file` → `-rwxrwxrwx 777`. The default root is `Path.cwd()/".acp-orchestrator"` (`bridge.py:2039`) — inside the checkout, i.e. on that mount. | Add `O_EXCL` + `O_NOFOLLOW` (or `tempfile.mkstemp(dir=…)`), and stop claiming owner-only where the filesystem cannot carry it: fail closed when `os.stat(parent).st_mode & 0o077` after `chmod`. Owner **developer**. Reopen: next release. |
| IT-04 | Low | `bridge.py:1513-1529`, `:1145-1155`, `:1730-1740`: `child.communicate(timeout=…)` buffers the child's **whole** stdout in memory; no byte cap, and no cap on the number or length of catalogue `models` before they are written (`:1536`, `:1600`). Contrast the HTTP body cap `MAX_BODY_BYTES = 4096` (`web/server.py:2039`). | Cap the read (e.g. 1 MiB) and cap the model count/length; a cap exceeded is `LISTING_FAILED`. Owner **developer**. Reopen: next release. |
| IT-05 | Low | The "one resolver" sentence is written as `delivery.py:323-325` ("the resolver this tier shares with every other child") and `sandbox.py:161-164`. Bare-name seams that are **not** routed through `spawnable_executable`: `backends.py:604` and `:606` (`vibe-acp`, `codex` — the ACP agent child itself, spawned at `acp.py:51-55` with `cwd=self.workspace`), `backends.py:327` (`acpgen`), `agents.py:130`/`:141` (`powershell`, `ps`), `control.py:81` (`taskkill`). All predate the range (none is in `git diff c9d96be..HEAD -- orchestration/acp.py`), but the *claim* is new. | Narrow the docstrings to "the bridge, delivery and sandbox-git tiers", or route the agent child through the resolver. Owner **developer + architect**. Reopen: next release; the agent-child seam is the highest-value one left. |
| IT-06 | Low | `GIT_*` divergence: `delivery.git_environment` (`delivery.py:66-72`) = `LAUNCH_ENV_KEYS` (`bridge.py:196`: `PATH`, `SYSTEMROOT`, `PYTHONPATH`, `HOME`, `LANG`) **plus** `GIT_TERMINAL_PROMPT=0`; `sandbox.default_git` passes `minimal_env()` only (`sandbox.py:174`), i.e. `sandbox.ENV_ALLOWLIST` (`:33-36`, 11 keys incl. `APPDATA`, `TEMP`, `COMSPEC`) and **no** `GIT_TERMINAL_PROMPT`. Both inherit `HOME`, so `~/.gitconfig` credential helpers and `core.sshCommand` still execute a program: the environment is closed, the **configuration is not**. `GIT_DIR`/`GIT_WORK_TREE`/`GIT_SSH_COMMAND` cannot arrive through the environment (allowlist), which is the important half and holds. `stdin=DEVNULL` means a would-be prompt fails rather than hangs. | Give the sandbox seam the same `git_environment()`; state that git config is trusted input. Owner **developer**. Reopen: any new git child. |
| IT-07 | Low (privacy) | `docs/plans/run-054582fed0fe-contributions-2.md:20` and `:43` carry `~/tester-scratch/` — the operator's **username** in a committed carrier. The register covers only the worktree path: `docs/tasks/run-054582fed0fe-decisions.md:381` (`RS-458`, "One operator-absolute worktree path… `docs/plans/run-054582fed0fe-plan.md:36`"). | Extend `RS-458` (or add a row) to name both occurrences; use `/tmp/…` in carriers. Owner **documentalist**. Reopen: next carrier. |

**Verified sound (evidence, not opinion):** kind is matched against a closed set
*before* it becomes a file name at three layers — `bridge.py:1638`,
`views_json.py:470-471`, `backends.py:96-97` — and `read_catalogue` also
shape-checks (`backends.py:105-112`). The five listing outcomes exist and are used
(`bridge.py:1399-1403`, decided at `:1576-1590`): a failed, unresolvable,
non-zero-status or empty read calls `_kept_catalogue` (`:1604-1624`), which
**writes no byte**, so no partial catalogue is possible. No user-supplied string
reaches a filesystem path or a spawned argv: branch is validated twice
(`bridge.py:896-899`, then `delivery.py:244-247` with `BRANCH_NAME_RE` `:82`
requiring an alnum first char, plus one `git check-ref-format --branch` at `:160`)
before `git checkout -b` (`:262`); spec path is resolved and contained
(`bridge.py:930-944`); `--choice` uses `split(":", 2)` (`__main__.py:394`) over
values already constrained by `CHOICE_PATTERN` (`state.py:71`). CSRF posture is
real: `Host` must equal the bound authority and `Origin`, when present, must equal
`http://<authority>`, with an absent `Origin` admitted only for `GET`/`HEAD`
(`web/server.py:1704-1711`), enforced before routing for **every** request
(`:2005-2008` → `403`); `confirm: true` is required for every action but `usage`
(`bridge.py:628-629`), so the catalogue Refresh row is confirmed server-side and
`POST`-only (`server.py:109`). Catalogue text is escaped at the projection
(`views_json.py:485-488` → `redact_text`) and written with `option.value` /
`textContent` in `app.js:505-523`; `app.js` contains no `innerHTML`
(`grep -n innerHTML` → no match). Role pair: `resolve_role_choices` validates the
role against `agents/*.md` and the pair via `validate_choice` (`state.py:346-382`);
`role_pair_refusal` refuses a non-capable client (`:104-109`); what the proxy does
**not** enforce is that the delegated role actually runs on that model — the pair
travels as **prompt text** (`backends.py:365-390`), which is what `RS-382` says.
No new external request in the range: `git diff c9d96be..HEAD -- orchestration/`
adds no URL (`grep -Eo "https?://…"` → empty) and no new egress import.

**Normative wording handed to `spec_specialist`** (proposed `R-A-63`/`R-A-64`,
for the next `spec/` write; not applied here): *"**R-A-63.** A console-owned
sidecar SHALL be written through an exclusive, symlink-refusing temporary
(created with `O_CREAT|O_EXCL|O_NOFOLLOW` under the destination's own directory)
and SHALL be reported not-owner-only, with the remedy, when the destination
directory's mode admits group or other access after creation. *Check:* a planted
`<name>.json.tmp` symlink leaves the target byte-identical and the write is
refused; on a filesystem that ignores `chmod`, the reading says the mode did not
take."* / *"**R-A-64.** Every child a console tier spawns SHALL name an absolute
executable produced by the one resolver, and where the platform reports one mode
for every file the resolver SHALL refuse an executable not owned by the service's
own effective user. *Check:* a fake executable owned by another user on the
service's `PATH` is refused on both families of host."*

**Vulnerability intelligence (source, URL, timestamp — all 2026-12-09Z).**
Dependency set read from `requirements.lock` / `requirements-db.lock`
(`ruamel.yaml 0.19.1`, `pytest 9.2.0`, `pluggy 1.7.0`, `iniconfig 2.3.1`,
`packaging 26.4`, `Pygments 2.21.0`, `colorama 0.4.6`, `pip 26.2.1`,
`oracledb 4.0.2`, `cryptography 51.0.1`, `cffi 2.1.1`, `pycparser 3.12`,
`typing_extensions 4.16.0`; third-party imports in `orchestration/` are otherwise
stdlib). **NVD API 2.0** (`https://services.nvd.nist.gov/rest/json/cves/2.0`) — 12
`virtualMatchString=cpe:2.3:a:*:<pkg>:<pinned version>` queries, `totalResults`
**0** for all twelve, timestamps `16:23:07`–`16:23:38`; 13 keyword queries at
`16:21:52`–`16:22:40` for context. **CISA KEV** — the operator's 2026-12-09
decision applies: no manual consultation, reopens at the next release or when an
identifier is listed; recorded **as applied, not open**. Cross-check: NVD
`&hasKev` returned `totalResults: 0` for `pytest, pluggy, Pygments, colorama,
oracledb, pycparser, typing_extensions`. **One candidate examined and closed:**
`CVE-2025-71176` — "pytest through 9.0.2 on UNIX relies on directories with the
`/tmp/pytest-of-{user}` name pattern… possibly gain privileges" (NVD
`?cveId=CVE-2025-71176`, `16:22:51`); OSV
`https://api.osv.dev/v1/vulns/CVE-2025-71176` (`16:22`+) says aliases
`GHSA-6w46-j5rx-g56g`, `PYSEC-2026-1845`, `CWE-379`; the pinned `pytest==9.2.0`
is above the affected range and `virtualMatchString …:pytest:9.2.0` → `0`
(`16:23:00`). **EPSS** `https://api.first.org/data/v1/epss?cve=CVE-2025-71176` →
`epss 0.001540`, percentile `0.045960`, `date 2026-12-09`. **Vendor:** Oracle CPU
index `https://www.oracle.com/security-alerts/` reachable (`16:24`), no `oracledb`
advisory; **PSF** `https://www.python.org/news/security/` **unreachable** (site
refuses automated access — not retried, per connector guidance). **OSV package
sweep — gap:** `https://osv.dev/list?q=ruamel.yaml&ecosystem=PyPI` returns only
the JS search shell, and the per-package query is `POST`-only, so no
package-level OSV reading was obtained. **GitHub Security Advisories — gap:**
`https://api.github.com/advisories?ecosystem=pip&affects=…` answered "this site
does not allow automated access" for both queries attempted; not retried. Both
gaps are recorded findings; under `dev` they are reservations, and `IT-01`…`IT-03`
already withhold the verdict.

### (c) Readings measured, with the exact commands

- Pin: `git show 2bdbf77:old_spec/acpgen_and_monitor.spec | sha256sum` →
  `9e9abeb0293596afdc914b4c06a7671f1161342d77f1babf4658deba33190116`; `… | wc -l`
  → `4993`. On-disk at HEAD identical (`sha256sum old_spec/acpgen_and_monitor.spec`
  → same digest, `wc -l` → `4993`; `git diff --stat 2bdbf77..HEAD -- old_spec/…`
  → empty). `orchestration/pins.py:31-33` names exactly those three values. **The
  pin matches and the ITSO verdict is owed at this blob** (`2bdbf77` =
  `9e9abeb0…90116`/`4993`): the security clause set moved (`R-A-24`, `R-A-32`,
  `R-A-58`…`R-A-60` amended; `R-A-61`, `R-A-62` minted —
  `old_spec/acpgen_and_monitor.spec:1435`, `:1462`), and no earlier verdict
  carries over. This review is the verdict at that blob, and it is withheld.
- Resolver on this host (`python3 <script>` importing `orchestration.bridge`):
  `spawnable_executable("git")` → `/usr/bin/git` (mode `0755`),
  `"claude"`/`"codex"` → `~/.local/bin/…` (`0755`), `python3` →
  `~/.venvs/acpgen/bin/python3`. `os.name` = `posix` here;
  `stat -f -c '%T' /` → `ext2/ext3`, `/mnt/c` → `v9fs`.
- The 9p reading (`_spawnable("/mnt/c/DEV/AcpGenerator/.venv/Scripts/python.exe")`):
  `os.stat` → `-rwxrwxrwx 0o777`, `S_ISREG` True, `_spawnable` → **`False`**. So
  `RS-400` is confirmed independently and the limb **fails closed** on 9p: a file
  planted in the service's working directory (`/mnt/c/...`, the operator's
  checkout) is **not** execvable through this resolver. What it cannot do is
  distinguish "writable by others" from "not" — hence `IT-03`, where the same
  mount makes `chmod 0600/0700` inert (`chmod 700 dir` → `drwxrwxrwx`,
  `chmod 600 file` → `-rwxrwxrwx`).
- Suites, run read-only in a copy (`git archive HEAD | tar -x -C /tmp/itso-copy`,
  runner at `/tmp/itso-run.py`; nothing written in the worktree):
  `test_web_launch.ListingChildTests`, `.CatalogueTests`, `.RoleSectionTests` →
  **30 run, 0 failures**; `test_orchestration_task_branch` → **32 run, 0**;
  `test_web_provider_verbs` → **18 run, 0**; `test_spec_blob_pin` → **23 run, 0**
  (`OK, skipped=1`). Total **103 tests, 0 failures**. For honesty:
  `test_web_security` in the same copy → **9 failures of 78**
  (`test_web_security.py:1436` `'ENFORCED' != 'DEGRADED'`; the 503/403
  body-deadline rows) — I attribute these to the archive copy having no `.git` and
  no service, not to the range, but that attribution is **not** proven here.
- Diff hygiene: `git diff c9d96be..HEAD | grep -E "^\+" | grep -E
  "sk-[A-Za-z0-9]{20,}|ghp_…|AKIA…|xox[baprs]-…|-----BEGIN"` → **no match**; the
  only API-key strings in the range are test plants (`sk-planted`, e.g.
  `tests/test_web_launch.py`), which are literals, not credentials.
  `git diff --stat c9d96be..HEAD` → 57 files, +8735/−610.

### (d) Not Tested

- GitHub Security Advisories and the package-level OSV sweep — **not consulted**;
  both endpoints refused automated access (URLs and responses recorded above).
  This is the consultation gap of `agents/itso.md` §1.
- Windows-side behaviour of `_spawnable` (`nt` branch, `bridge.py:1463`):
  `os.name` is `posix` in this session, so `IT-01` is read from the code and from
  the tree's own host statements, **not executed**.
- No end-to-end run of the console service (`python -m orchestration.bridge serve`)
  or the web tier against a live root; no `git` child was actually spawned through
  `delivery.default_git` or `sandbox.default_git` against a real remote
  (fetch/checkout/push paths unexercised).
- `curl`-level CSRF probing (Host/Origin matrix) — read from `web/server.py:1704-1711`,
  `:2005-2008`, not executed.
- Runtime behaviour of `write_json_owner_only` against a planted `.tmp` symlink —
  the primitive is read from `bridge.py:1225-1233`, **not** proven by a plant.
- Full suite, coverage, `pytest` (not installed in the available interpreter), and
  the eleven-module census — outside my scope; tester territory.
- No load/performance or DoS measurement beyond the code reading in `IT-04`.

No file inside `/mnt/c/DEV/AcpGenerator` was created, modified or deleted; no
state-changing git command was run (only `rev-parse`, `show`, `diff`, `status`,
`log`, `archive`). One scratch directory I made outside the repository
(`/mnt/c/DEV/itso-probe`, for the 9p `chmod` reading) was removed.
