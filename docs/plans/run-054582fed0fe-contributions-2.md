# Contributions to run `054582fed0fe`, second attempt — release `v2.6.0`

The two independent verification contributions of the `review` step, as their
sessions delivered them. They are the material the task-note owner folds into
[`docs/tasks/orchestrator-gui-v2.6.0.md`](../tasks/orchestrator-gui-v2.6.0.md);
the review's own reconciliation is in
[`run-054582fed0fe-review-2.md`](run-054582fed0fe-review-2.md).

**Object of both.** `task/orchestrator-gui-v2.6.0` at `936eadc`
(`936eadc86bc88c1d086dcc34558d30af7ce26f70`), worktree clean before and after;
base `c9d96be`; approved plan [`run-054582fed0fe-plan.md`](run-054582fed0fe-plan.md);
findings under test `F1`…`F11` of
[`run-054582fed0fe-review.md`](run-054582fed0fe-review.md) §4.

Both roles were dispatched as generic subagents, each given its role id, its scope
and its exact profile path in this worktree, and each told to read `AGENTS.md` and
that profile before acting: `tester` (`agents/tester.md`) and `itso`
(`agents/itso.md`). Both were read-only: neither wrote a file in the repository,
neither changed git state, and both kept their scratch outside the tree
(`/home/mike/tester-scratch/` and `/tmp`).

**Host of every reading.** Linux over 9p (`6.18.33.2-microsoft-standard-WSL2`),
CPython `3.14.10`, `sqlite3` 3.54.1, 24 cores, no `pytest`, no Oracle driver, mode
bits reading `777`/`0700` whatever a file says. A census, never the release's
verdict (`RD-481`, `RS-400`).

---

## Tester verification contribution

**Verdict in one line.** All eleven findings are really closed and each of their
rows reddens under a mutant the tester applied in a copy of the tree — but the
second landing is **not** releasable as it stands: two served controls of this
release's own defect class are dead or half-dead (`D-A`, the launch page's Branch
field never reaches the service; `D-B`, "Refresh models" answers a body the page
cannot render, wiping the list it was meant to fill), and `D-C` makes a Refresh
destroy a measured catalogue; none of the three is in `F1`…`F11` and none has a
row.

### 1. `F1`…`F11`, decided from the rows, not their names

"Can it redden" is not a reading of an assertion: the tester reverted each fix in
a copy of `HEAD` (`git archive HEAD` into `/home/mike/tester-scratch/mut`, never
this worktree) and ran the same row against the mutant. Baseline of the copy:
every row below `OK` before mutation.

| id | Clause | The row that now asserts it | Can it redden (plant applied) | Verdict | Evidence command |
| --- | --- | --- | --- | --- | --- |
| `F1` | `R-OG-20.5`, `D.19` | `tests/test_web_launch.py:177`, `:198` (paired control), `:210` (role pair), `tests/test_web_read_api.py` served path | **yes** — delete `catalogue_refusal` from `bridge.launch` → `FAILED (failures=1)` | pass | `test_web_launch` `Ran 45 OK`; mutant reddens; hand probe → `bad_request` naming `typed-by-hand`, spawn calls `[]`, runs `(1,1)`; served `400` with runs `(2,2)` |
| `F2` | `R-A-62` | `tests/test_web_launch.py:660`, `:672`, `:690` | **yes**, twice — accept a non-zero child's list → `FAILED … the last reading stands`; drop `exit_status` → `FAILED … None != 0` | pass | `Ran 45 OK`; mutant reddens; hand probe keeps `['m1']` with status 3 and the previous reading time |
| `F3` | `R-A-62` | `tests/test_web_launch.py:442`, `:473`, `:486`, `:499`/`:533`/`:550` | **yes** — bypass the resolver (`executable = argv[0]`) → error on `:473` and `:486` | pass | `Ran 45 OK`; argv is `['/tmp/…/bin/opencode','models']`; `'./opencode' → ''`; group-writable → `(None, None)` |
| `F4` | `R-A-61`, §11.10 | `tests/test_orchestration_task_branch.py:154`, `:170`, `:182`, `:230` | **yes**, twice — delete the `_ref_format_admits` call → `:154` and `:170` both `FAILED` | pass | `Ran 26 OK`; real-git probe: branch from `origin/main`'s tip, taken name → `task/v2.6.0-abcdef123456` (`suffixed`), eight shapes refused, `git branch --list` unchanged |
| `F5` | `R-OG-22.1`, `22.2`, plan `W2` | `tests/test_web_provider_verbs.py` (18 rows) through `bridge.handle` | **yes** — drop the `provider:use` audit row → `FAILED (failures=1)` | pass, one limb weaker (see §5) | `Ran 18 OK`; over HTTP `use` → `200` + audit +1, Codex key mode → `403` one sentence, unknown provider → `400` |
| `F6` | `R-OG-17.1`, `D.18`, plan `W4` | **no row** — the seven-row table is prose in the note `:211-231` and the release `:111-131` | n/a: nothing asserts the table | **partial** — the evidence exists and reproduces; the plan's §9 "a figure stated without a row is not stated" still broken | `detect_cli` per card = `claude, agy, codex, vibe, opencode, qwen, kimi`; `/providers` carries `0 <meter>` and `no_value` with its reason |
| `F7` | plan `W10`, §9 row 1 | `tests/test_carrier_figures.py:684` | **yes** — plant `test_web_launch \| 45 OK` into the v2.5.0 note → `FAILED … is a shipped record and does not move` | pass | `git diff c9d96be..HEAD -- docs/tasks/orchestrator-gui-v2.5.0.md docs/releases/v2.5.0.md` → empty; `test_carrier_figures` `Ran 36 OK` |
| `F8` | plan `W10`, §9 row 13 | no row asserts the sentence; `GateFigureTests` holds both documents to the floor | the floor rows redden (planted digit); the "owed" wording is unguarded prose | pass by reading | both carriers state the floor as `1959`, last measured at v2.5.0, and this release's verdict **owed**; no borrowed `Ran` |
| `F9` | plan §9 rows 3–5, `R-OG-22.4` | `tests/test_web_controls.py:398`, `:415`, `:426`, `:439`, `:478`/`:482`/`:486`; `tests/test_web_hygiene.py:584` | **yes**, twice — stop `unbound_controls` judging buttons → plant row and served row redden; the `nowrap` plant reddens `forbidden_wrapping` | pass for the three named limbs | `test_web_controls` 19 OK, `test_web_hygiene` 48 OK; own census walk: 9 pages, counts `2/6/1/2/1/1/31/4/46` equal the declared literal, `unbound_controls == []`, three plants each named |
| `F10` | `R-OG-20.5`, security | `tests/test_web_launch.py:699`, `tests/test_web_read_api.py:186` (served `400` **plus** the `200` control) | **yes** — remove both kind checks → `FAILED (failures=5)` | pass | `GET /api/catalogue/..%5C..%5Cx` → `400 Unknown agent.`; `…/vibe` → `200` |
| `F11` | plan §1 | `tests/test_release_docs.py:306`, `:315`, `:325` | **yes** — append one comment to `agents/tester.md` in the copy → `FAILED (failures=1)` | pass | `Ran 24 OK`; `git log c9d96be..HEAD -- agents/product_designer.md` empty; `-- agents/tester.md` → `eafc0f4` only |

Plan §1's out-of-scope claim: **upheld**, with `eafc0f4` as the named exception.

### 2. The suite at `936eadc`

`cd /mnt/c/DEV/AcpGenerator && python3 -m unittest discover -s tests < /dev/null`
(the plan's `-t .` form is unrunnable here: `tests/` carries no `__init__.py`, and
without `< /dev/null` the run blocks in
`test_acpgen_selection.InteractiveTests`).

| Reading | Figure |
| --- | --- |
| Head `936eadc`, run 1 | `Ran 2093 tests in 242.845s`, `FAILED (failures=58, errors=1, skipped=4)`, wall 244.48 s |
| Head `936eadc`, run 2 | `Ran 2093 tests in 239.299s`, `FAILED (failures=58, errors=1, skipped=4)` |
| Base `c9d96be` | `Ran 1957`, `failures=58, errors=1, skipped=4` — supplied baseline, module-level re-measured from `git archive c9d96be` |

**No module gained a red attributable to the diff.** Module-level, base from
`git archive` against head from the worktree: `test_acpgen_deploy_dryrun` 8F+1E on
both; `test_acpgen_discovery_live` 24F on both; `test_web_gate` 10F on both;
`test_web_runtime` 1F+3S on both; `test_web_service` 1F on both;
`test_orchestration_sandbox` 3F on both; `test_suite_size` 1F on both (untouched
since `b8e95cc`); `test_web_server` 3F → **2F**; `test_web_security` 9F → **8F**.
The profile is identical with 136 more items executed.

Gate modules by name, each at its published count: `test_spec_blob_pin` 23,
`test_spec_truthup` 44, `test_carrier_figures` 36, `test_v250_floor` 3,
`test_release_docs` 24, `test_orchestration_module_manifest` 7 — all `OK`. The pin
reproduces on the committed text (`9e9abeb0…190116`, 4993 lines,
`pins.verdict()` = `pinned`). The register's EN/FR figures (`850`, `762`) match
`wc -l`, so the first review's `RS-437` reading is closed.

### 3. Per-increment acceptance checks (plan §5), probed by hand

| # | Clause | What the tester observed | Verdict |
| --- | --- | --- | --- |
| `W0` | `R-OG-22.4` | 9 pages at their declared counts; `unbound_controls == []` on each; `CONTROL_ALLOWLIST = {}`, `OPEN = False`, `SIZE = 0`; three plants named; `VERBS_BY_ROUTE` equals the POST rows both ways | pass (one unfalsifiable row, §5) |
| `W1a` | `S1-50`…`S1-56` | `test_spec_truthup` 44 OK at the pinned blob | pass |
| `W1b` | the pin pair | sha256 and 4993 lines measured at `2bdbf77` | pass |
| `W1c` | `R-A-24`, `S1-54` | `display_columns("e\u0301"*2) = 2` where `len = 4`; `views._ascii_only` absent; closing pair 59 + 38; a real French block renders whole at 80 display columns; `U+202E` and `\x07` render `?` | pass |
| `W2` | `R-OG-22.1`, `22.2` | `/providers`: 7 cards, 0 `inert-control`, 1 `dialog id="confirm"`, 0 `type="password"`, 0 `<meter>`; `use`/`mode`/`test` act through the served tier, one audit row each, console-owned sidecars; refusals one sentence | pass, "card changes" asserted at the projection not the markup (§5) |
| `W3` | `R-OG-22.3` | 0 `nowrap`, 0 `ellipsis`, one `overflow-x` carrier; the only `min-width` is `24px`; `p, li, td, th, pre` wrap | pass; the 320/768/1280 px rendering **Not Tested** (no browser) |
| `W4` | `R-OG-17.1` | `GET` on the usage route → `405` `Allow: POST`; `POST` without `confirm` admitted (`502 no_value`, audit delta 0); the same on `/action` → `403`; store digest unchanged | pass on admission; **two plan limbs unmet** (`D-D`, §4) |
| `W5` | `R-OG-20.5` | 5 `<datalist>` slots, 5 "Refresh models" controls; `GET /api/catalogue/vibe` → `200` with the models and `read_at`; a posted value outside the list → `400` by name with runs unchanged | pass on the field and the refusal; "Refresh" half-broken (`D-B`) |
| `W6` | `R-OG-20.7` | 11 role `select`s and 11 model fields; `--role nosuchrole:vibe:x` → exit 1, one `Error: ` line; `<table class="role-pairs">` under the step table | pass, except the incapable-client limb (`D-F`) |
| `W7` | `R-OG-20.6` | one `<details>`, no `open`, `<summary>Models per role (optional, 0 set)</summary>` | pass |
| `W8` | `R-OG-21`, `R-A-61` | real repository: `task/v2.6.0` from `origin/main`'s tip before any run row, taken name suffixed, eight shapes refused, dirty tree first, one path-free line each; run page prints the branch | **partial** — the **Branch field is dead** (`D-A`) |
| `W9` | `R-OG-16.5`, `12.8` | a run with a stale worker reads `running` with no write; one `stop` → one audit row, attempt `stopped`; a live worker still reads `stop requested`; emptied `PATH` → 7 cards, 0 `<meter>` | pass |
| `W10` | carriers and gate | six gate modules green at their published counts; the v2.5.0 pair byte-identical to `c9d96be`; both v2.6.0 carriers state the floor and the owed verdict; eight census rows re-run and reproduced | pass, with the census-table gaps of §5 |

### 4. Defects found in this verification

**`D-A` — blocking, new. The launch page's Branch field never reaches the
service.** `app.js:346` posts `branch`; `bridge.py:893` reads it and appends
`--branch`; **`server.py:1889-1900` forwards `spec`, `phase`, `choices` and
`roles` and never `branch`**, so the value is dropped at the tier boundary.
Reproduction (a recorder in place of `bridge.launch`, the write service in
process): the request the service receives carries no `branch` key while the POST
answers `200`. Clause `R-OG-21.1` ("from `--branch` **or from a "Branch" field**"),
`S1-51`; plan `W8` check "the Branch field's value reaches the created name". The
only row for the field (`tests/test_orchestration_task_branch.py:478-491`) asserts
the label and the input exist; the `22.4` census cannot see it either, because a
labelled input is bound. The release's own defect class, on priority `R-OG-21`.

**`D-B` — blocking, new. "Refresh models" answers a body the page cannot render,
and blanks what was on screen.** `server.py:1920` forwards the fixed key list
`("count", "reading", "spawned", "provider", "selected", "mode")` — `catalogue` is
not in it — while `app.js:390` fills the datalist and the reading-time slot from
`reply.catalogue` and `app.js:502-521` therefore rewrites the list from
`payload.models || []`. Measured: the service answers
`{'code':'ok','kind':'vibe','catalogue':{…}}`; the served answer is
`200 {"code": "ok"}`. Effect: pressing "Refresh models" empties that step's model
list and blanks its reading time. Clause `R-OG-20.5`; plan `W5` check "the reading
time renders and moves on Refresh". No row drives the served reply.

**`D-C` — medium, new. An explicit Refresh destroys a measured catalogue.**
`bridge.py:1533-1548`: with `refresh=True` the stored reading is bypassed, and
when the kind has no listing command and no config models, an empty
`source: "no catalogue read"` payload is written over the previous one. Measured:
`['config-measured-1','config-measured-2']` / `agent configuration` before, `[]` /
`no catalogue read` after one `catalogue_action(kind="vibe")`. Six of the seven
agents have no listing command here.

**`D-D` — medium, unmet plan check. The usage sidecar's write mode and location.**
Plan `W4`: "the sidecar write uses `O_NOFOLLOW|O_EXCL` outside the store root". At
head `bridge.py:1208-1226` writes `O_WRONLY|O_CREAT|O_TRUNC` on a predictable
`.tmp`, and the sidecar sits **inside** the state root (`<root>/usage/…`
measured). Recorded by the first review as `IT-07`/`RS-424`.

**`D-E` — medium, unmet plan check, inherited. Six forbiddable subcommands still
spawn.** Plan `W5` asks `PROVIDER_MODEL_COMMANDS` to carry only
`("opencode","models")`; `bridge.py:231-239` still carries seven rows and `:1647`
spawns them for "Test", locked by `tests/test_web_provider_verbs.py:208`. Present
at `c9d96be`; recorded as `RD-513`/`RS-441`.

**`D-F` — medium, missing evidence. The "client that cannot receive a role pair"
limb.** Plan `W6` asks for a client marked incapable disabling that role's controls
with one reason sentence. No code marks a client incapable
(`grep 'incapab\|cannot receive' orchestration/` → nothing on the release's path)
and no row asserts the disabled control with its role-specific reason. The CLI half
is delivered and was run.

### 5. Vacuous or unfalsifiable checks the second landing introduces or leaves

1. `tests/test_web_controls.py:449-463` — the allowlist "paired control" builds a
   local dict and asserts `"inert:Ghost" in reinstated`: a tautology. Nothing puts
   an entry into `CONTROL_ALLOWLIST`, so the plan's `W0` check "reinstating one
   allowlist entry reddens" has no test.
2. `tests/test_release_docs.py:325-334` — presented as the paired control for
   `F11`'s two rows, it compares `agents/product_designer.md@c9d96be` with
   `agents/tester.md@eafc0f4`: two different files, which differ whatever the
   revisions are.
3. `tests/test_carrier_figures.py:622-636` — compares the note's `N OK` with
   `census_of(module)`, a count of `def test_` functions; the **`OK` half of every
   census row is unverified**, so a module whose tests fail still satisfies its
   row. The `collected()` helper at `:139` exists and is used only for the v2.5.0
   record.
4. `tests/test_web_provider_verbs.py:120-131` — "the card changes" is asserted on
   the projection, and the page limb asserts a static slot; `running_body()` is an
   alias for `self.body()`.
5. `tests/test_web_launch.py:334-347` — a row whose green depends on what this
   machine has installed, not on a plant.
6. `tests/test_web_hygiene.py:592-597` — re-runs an inline copy of the regex and
   compares list lengths; it never runs the shipped assertion.
7. `tests/test_web_launch.py:486-499` — asserts the private helper
   `bridge._spawnable(...)` first, so on a mutant it reddens as an `AttributeError`
   rather than a named failure.
8. `tests/test_carrier_figures.py:431-476` — asserts `>= 40` anchors aggregated
   over seven documents; the two v2.6.0 carriers carry **zero** `path:line`
   anchors (measured), so the §9 citation sweep gives no coverage over the
   documents this release signs.
9. The seven-row usage-form table is a published figure no row regenerates.
10. `tests/test_web_providers.py:224-228` — "no `type="password"`" is an absence
    assertion with no planted field, although plan `W2` asks for one.

### 6. Missing evidence

| Requirement | State |
| --- | --- |
| Plan `W2`: the card's six zones in order, each confirm sentence verbatim, focus returned to the trigger | no row and no code names zones or sentences; `app.js:177/186/441` returns focus but nothing drives it |
| Plan `W4`: the sidecar's `O_NOFOLLOW|O_EXCL` and its root outside the store; seven 9-second stub CLIs leave `GET /providers` under a second; the credentialed probe makes zero calls across ten loads | first two carried as `D-D`; the last two have no row |
| Plan `W5`: `PROVIDER_MODEL_COMMANDS` only `("opencode","models")` | `D-E` |
| Plan `W6`: the incapable-client limb | `D-F` |
| Plan `W8`: the Branch field reaches the created name | `D-A` |
| Plan `W10`: the note's census table as a census | it names **45 of 73** modules and omits every module red on this host, while calling itself the census of the run; its `OK` token is unverified (§5.3) |
| `R-OG-17.1` second sentence, the per-provider form record | published, with no row |

Reservations by design, not defects: the 320/768/1280 px rendering (`RS-390`),
per-role model *enforcement* (`RS-382`), wide/emoji column width (`RS-397`), a
vendor-measured catalogue for six of seven agents (`RS-391`), the gate
interpreter's verdict (`RS-409`), the KEV/NVD consultation (`RS-385`), the
container limb.

### 7. Regressions

**None attributable to `c9d96be..936eadc`** (§2). Two modules the range touches
lost one host failure each; no module carries more reds at head than at base.

### 8. Not Tested on this host

The 320/768/1280 px rendering and every browser-executed behaviour (the dialog's
confirm and focus cycle, the role count moving, the datalist swapping on an agent
change, `app.js`'s silent-failure paths); the release's verdict on the gate
interpreter; everything Oracle-driver dependent; the `AF_UNIX`/`DISPLAY`/`0700`
families; the vendor CLIs themselves (no `claude -p /usage`, no `opencode models`),
so the "which form worked" column is verified as reproducible by the predicates,
not by running the vendors' commands.

**Overall.** The eleven findings are closed for real — every one of their rows
reddens under a mutant applied independently, and the suite's profile is the base's
own with 136 more items executed — but the release's acceptance evidence **is not
yet sufficient**: two controls of this release's own defect class and one
catalogue-destroying path are unguarded by any row, three plan-stated
`W4`/`W5`/`W6` checks remain unmet, and the carrier that certifies the census still
verifies a `def test_` count instead of the `OK` it prints.

---

## ITSO security review contribution

**Verdict: withheld**, at blob `9e9abeb0…190116` / 4993 lines, for commit
`936eadc`. Phase `dev` (`agents/team_lead.md` rule 10) makes a withheld verdict a
reservation, not a step blocker; the `prod` gate keeps it blocking.

### 1. Blob re-pin record

| Revision | sha256 | lines | blob |
| --- | --- | --- | --- |
| `1264d59` (the `S1-49` pin) | `6bb59f0a…a60bf4` | 4709 | `3ef2fd88…` |
| `2bdbf77` (the `v2.6.0` write) | `9e9abeb0…190116` | 4993 | `ffbac34d…990e0` |
| `fcd8cc5` (re-pin) | `9e9abeb0…190116` | 4993 | `ffbac34d…990e0` |
| `936eadc` (this object) | `9e9abeb0…190116` | 4993 | `ffbac34d…990e0` |

The blob differs from the `S1-49` pin and the write touches the security clause set
(`R-A-24`, `R-A-32`, `R-A-58`, `R-A-59`, `R-A-60`, `R-OG-8.1`, `R-A-61`, `R-A-62`),
so no earlier verdict carries over. The fix commit moves nothing: `936eadc` writes
no byte under `spec/` or `old_spec/`. `orchestration/pins.py`'s three constants and
`tests/test_spec_blob_pin.py` agree with the measurement, and no second pin literal
exists. **Verdict state at this blob, for this commit: owed, and withheld.**

### 2. The clause set, item by item

| Clause | What the amendment does | Lowers a control? | Judgement |
| --- | --- | --- | --- |
| `R-A-24` (`S1-54`) | withdraws the ASCII fold for this block only; printable text as UTF-8; `C0`/`C1`/`Cf` and every bidi override render `?`; width in display columns; marker immunity, ordinal rule, two-line closing pair | no | sound and now precise; printable RTL letters and combining marks still reorder and overprint, and the clause no longer claims otherwise |
| `R-A-32` (amended) | carves the ASCII rule for the `R-A-24` block alone, cites instead of restating | no | sound as a citation rule; the over-broad mask claim survives in §2's bullet (`spec:298-300`) |
| `R-A-58` (`S1-50`) | one exception and only one: `POST /api/providers/{id}/usage` without `confirm` and without a token, refused on `GET`, with the `405`+`Allow` row | **yes, the only narrowing** — one action name, one route, one method, bounded by the Check | stateable, but its premise is the browser threat; a local process's only obstacle is the forgeable `Host`/`Origin` pair |
| `R-A-59` (`S1-50`) | widens the one egress to "a load or a confirmed click"; calls the two load-time sources uncredentialed | no (stronger Check) | the recorded hazard is **open**: `claude -p /usage` is a billable, authenticated turn, and `bridge.py:617`'s "bounded to the two sources that spend nothing" is false as written |
| `R-A-60` (`S1-52`) | widens the pair to step-or-role, adds the disable-and-refuse limb | no | sound; implemented (`state.py:325-355`, `:273-293`, `server.py:836-852`, `bridge.py:883-903`) |
| `R-A-61` (minted) | `task/<id>` before the first step, the name validated before any child, the concurrency Check by two real creations | no (stricter than the code was) | sound as a rule; two implementation gaps (`IT-22`, `IT-23`) |
| `R-A-62` (minted) | one listing child per agent and load, no stdin, absolute executable, constant argv, no shell, bounded, exit status and reading time recorded, "a reading that fails writes no partial catalogue" | no | sound as a rule; one limb under-implemented (`IT-20`), and the same discipline was not extended to the children `R-A-59` exposes (`IT-19`) |
| `R-OG-8.1` (amended) | the closed mutating list 3 → 7, the confirm-free route named, **the both-directions equality** | no — grows and gains a falsifiable equality | sound, and the equality is real: `test_web_controls.py:99-107`, `:480`, `:483-495`; the served table carries exactly the seven rows |
| Part D `D.17`–`D.23` | the release's sections, citing the working text | no | consistent with the working text; `D.18` inherits the "uncredentialed" framing |

The two recorded clause-text hazards: `RS-420`/`IT-05` **open**; `RS-422`/`IT-21`
**half closed** (the bidi-override half is closed by `R-A-24` and `_printable`; the
printable-RTL and combining-mark half is open, and the over-broad sentence lives in
§2 and in `views.py:102-116`'s docstring).

### 3. Code findings

**Fixed and verified at `936eadc`:** `IT-01` (`bridge.py:1441-1486`, `:1510-1528`;
rows `test_web_launch.py:660-705`), `IT-02` (`bridge.py:1389-1419`, `:1422-1438`,
`:1462-1469`), `IT-03`/`IT-17` (`delivery.py:127-143`, `:224`, `:104-124`),
`IT-04` (two real creations), `IT-06`/`F10` (`backends.py:79-98`,
`bridge.py:1561-1563`, `views_json.py:459-461`), `F1` (`bridge.py:832-849`,
`:879-882`, before `_contained_spec` and before any spawn).

| id | class | file:line | failure mode |
| --- | --- | --- | --- |
| `IT-19` | blocking (Medium) | `bridge.py:1126-1141`, `:1628-1667`, `delivery.py:298-311` | the absolute-executable and permission discipline the fix commit gave the catalogue child was not applied to the two children a **confirm-free page load** exposes: `cli_reading` spawns the bare `argv`, `provider_action` the bare `PROVIDER_MODEL_COMMANDS[slug]`. Python resolves a bare name through the `PATH` of the supplied `env`, relative and empty entries included, so a `claude`/`agy`/`codex`/`vibe`/`opencode`/`qwen`/`kimi` in the service's working directory — the operator's checkout — is executed on every `/providers` load with no confirm and no click. `default_git` resolves the same way **and** hands the child `{**os.environ}` while every other child gets the five-name `LAUNCH_ENV_KEYS`. The plan's `W4` row claims the opposite. |
| `IT-20` | blocking (Medium) | `bridge.py:1512-1548` (`write_json_owner_only` at `:1547`) | `F2` fixed the failure limb for a **non-zero exit** only. A child that hangs past `CATALOGUE_TIMEOUT_SECONDS`, is absent, or raises `OSError` returns `(None, None)`; `agent_catalogue` then falls through to `source = NO_CATALOGUE, models = []` and writes it over the stored measurement — erasing a measured list, after which `backends.catalogue_models` returns `[]` and `catalogue_refusal` refuses **every** posted model for that agent. No row covers it (`test_web_launch.py:672-705` covers status ≠ 0). |
| `IT-21` | blocking (clause text, Medium) | `spec:298-300`, `views.py:102-116` | "masks only the characters that can reorder a row" is false at this blob: printable RTL letters (`U+05D0`) and combining marks (`U+0301`) pass `str.isprintable()` and are written as themselves. The code is defensible; the claim is not (`RS-422`). |
| `IT-22` | advisory (Low) | `bridge.py:893-898` vs `delivery.py:104-124` | the launch tier's Branch-field predicate refuses whitespace, `..` and >200 characters but not a leading dash or git's own shapes, so `-x` reaches the child's `argparse` and the caller gets `500`/`INTERNAL` instead of `R-A-61`'s named one-line refusal before any child. |
| `IT-23` | advisory (Low) | `delivery.py:224`, `:139-141` | `check-ref-format --branch` runs for the explicit name only, and `_ref_format_admits` fails **open** on `OSError`/`SubprocessError`. |
| `IT-24` | advisory (Low) | `bridge.py:1580-1588`, `:1611`, `:1624`; `state.py:1421-1435` | the `audit` row of a console-side choice records `provider:use` / `provider:mode` with no target and no value, and the schema offers no column to carry them, so a change to a persisted setting is not attributable from the record alone. |

Observations (no rule proposed): the provider-choice sidecar is written before its
audit row in two transactions (`IT-13`/`RS-428`); `_migrate_role_choices`
(`state.py:573-592`) adds the column without the `CHECK (json_valid(...))` the
fresh schema carries; `git fetch origin` is still unscoped and tag-less
(`IT-10`/`RS-425`); `R-A-59`'s "credentialed source stays on one confirmed click"
has no reachable caller (`interface` is supplied by a test only), which is
security-positive but leaves its Check proved by an argument no shipped caller
supplies; `AUTO_SOURCES` still gates nothing (`IT-15`/`RS-429`).

### 4. Residual risks carried

| Residual risk | Changed by `936eadc`? | Reservation, owner, reopen |
| --- | --- | --- |
| `.tmp` sidecar `O_CREAT|O_TRUNC` on a predictable name | no | `IT-07`/`RS-424`, developer |
| `communicate()` reads stdout unbounded | no | `IT-08`/`RS-424`, developer |
| the read runs inline, no concurrency cap; a cold load can serialize ~70 s of blocked page requests, reachable through the confirm-free POST | no | `IT-09`/`RS-424`, developer |
| the confirm-free route's only gate is a client-supplied `Host`/`Origin` pair; no peer-uid comparison on the HTTP tier | no | `IT-18`/`RS-430`, architect |
| `GET /api/runs{,/{id}}` projects the operator's absolute `checkout` | no | `IT-11`/`RS-426`, developer |
| sidecar before audit row, two transactions | no | `IT-13`/`RS-428`, developer |
| `_spawnable` has no permission limb on `nt` | introduced, and declared | `A-2`/`RS-447`, developer |
| a relative `PATH` entry resolves against the service's cwd | closed for the listing child, **open** for `cli_reading`, `provider_action` and `default_git` | `RS-446` + `IT-19`, developer |

### 5. Privacy

`P-1` is **closed, verified**: both new carrier tables state home-relative paths
(`~/.local/bin/claude`, `~/.local/bin/agy`, `~/.nvm/versions/…/bin/opencode`) and
no operator-absolute executable path survives in the note or the release document.
Exactly one operator-absolute path is added by the range: `/mnt/c/DEV/AcpGenerator`
in the worktree row of `docs/plans/run-054582fed0fe-plan.md:36` — a repository
worktree path naming no user, recorded as a Low reservation. **No credential, token,
key or secret anywhere in the diff** (`sk-…`, `ghp_…`, `github_pat_…`, `AKIA…`,
`xoxb-`, `Bearer <value>`, `PRIVATE KEY` over added lines: zero hits; the only such
literals in the tree are the redaction patterns). No key material in the new
sidecars: the served key area is the literal `KEY_MASK = "********"`, never a
function of a value.

### 6. Verified sound, with the evidence

The confirm rule (`bridge.py:626`: one action name, not one verb; the tier's
`confirm` is `payload.get("confirm") is True`); the closed route set
(`server.py:68-110`, anchored, one segment per slot, never percent-decoded, no
catch-all, `405` with `Allow` from that row, bodies drained); the escape of every
interpolated value (`_escape` = `html.escape(quote=True)` on the card, the usage
block, the mode control, the action control, the launch steps and the role rows);
`app.js` with no HTML sink (`innerHTML`/`outerHTML`/`insertAdjacentHTML`/
`document.write`/`eval(`/`new Function` → no match); the CSP and header set
byte-identical to the base; `DEVNULL` stdin, no shell, minimal environment on all
four service spawns; the 0600 sidecars with a `0700` parent, `fsync`,
`os.replace`, re-`chmod`, and a runtime endpoint directory checked `0o077`-clean;
the peer check applied after `accept()` and before a byte is read; the questions
block's UTF-8 byte write after a flush; the closed catalogue kind on all three
tiers; the exit-status and previous-catalogue discipline for a non-zero exit; the
branch-name predicate and the child; the role-pair store; no changed assertion in
`test_web_security`/`test_web_service`.

### 7. Consultation record

Attempted 2026-12-09, 15:06:18Z–15:08:10Z UTC for the pinned closure
(`requirements.lock` 8 distributions + `requirements-db.lock` 5 + the build
requirement `setuptools>=84.1.0`), unchanged by this diff.

| Source | Stamp | Answer |
| --- | --- | --- |
| NVD / CVE | 15:06:23Z–15:07:04Z | **reachable, partial**; six queries answered, then the host began refusing automated access at 15:08:10Z, so nine distributions were not re-queried |
| OSV | 15:07:40Z | **reachable**, independently confirms the setuptools record |
| EPSS | 15:07:14Z | **reachable**, per identifier (scores dated 2026-12-09) |
| CISA KEV | 15:07:25Z | **unreachable**, refused |
| GitHub Advisory Database | 15:07:25Z | **unreachable**, refused |
| Vendor channels | not re-opened | the committed consultation of 2026-12-06 is the base evidence; nothing is claimed about them at this commit |

**New dependency finding, in scope:** `CVE-2026-145817` — setuptools **through
84.2.1**, CVSS 3.1 5.7 Medium, published 2026-12-06, `Awaiting Analysis`, EPSS
`0.00212`, no fixed version published. The build requirement is
`setuptools>=84.1.0` (`pyproject.toml:2`) and the host carries 84.2.1, so the range
admits it. Non-exploitability, with evidence: build-time only (a PEP 517 `requires`,
never imported by shipped code); the vulnerable path is `build_py`'s exclusion
matcher and this project carries no `MANIFEST.in`, no `setup.cfg` and no
`exclude_*` configuration (only `[tool.setuptools.packages.find]`); and no fixed
release exists to upgrade to. Recorded Low-with-evidence, owner developer, reopen
when a setuptools release names the fix or an exclusion directive enters the build
config. Also carried: `CVE-2018-20225` on `pip` 26.2.1, unchanged by this diff.

### 8. The verdict and its reasons

**Withheld, not issued**, for four independent reasons, any one of which withholds
it under `agents/itso.md` §3 and §5: (1) the mandatory consultation is incomplete —
KEV and GHSA refused, NVD rate-limited, and "an unconsulted source is not a clean
source"; (2) `IT-19` and `IT-20` are Medium and unresolved, one of them reachable
from an unconfirmed page load; (3) the two clause-text hazards are open at this
blob; (4) there is no "approved with open findings" state. Closure without a
rewrite: two `S1` items and one re-pin close (3); the rules in §9 close (2); (1)
needs a KEV/GHSA reading at this commit or a time-bound acceptance.

### 9. Normative wording offered to the `spec_specialist`

Ids are proposed; the next free Part A id at this blob is `R-A-63`.

- **`R-A-63` (the load-time reading spends nothing, or it waits for a click).** The
  load-time reading of `R-OG-17.1` SHALL reach only sources that spend no billable
  or metered request … A source that spends a billable turn SHALL NOT be reached on
  a page load. *Check:* the tuple a load can reach equals the sources a load
  touches in both directions; a planted billable command reddens that equality;
  ten loads make zero calls outside the tuple and one after one confirmed click
  makes one.
- **`R-A-64` (the mask set a console block claims is the mask set it applies).** A
  clause, a docstring or a carrier that states the character set a block masks
  SHALL state that set exactly as the block computes it … *Check:* the set named
  equals the set the predicate renders `?`, by set equality over `Cc`, `Cf` and
  `Cs`; a planted RTL letter and a planted combining mark each produce a row whose
  reading is asserted.
- **`R-A-65` (every child of the console is resolved once, absolutely).** Every
  child the console or its write service spawns SHALL be resolved to an absolute
  executable path by the one resolver the tree carries … *Check:* an AST scan finds
  no spawn whose first argument is a bare name; a stub in the service's working
  directory is never executed; a stub in a searched absolute directory with a
  group-write bit is refused; `git` receives the closed environment.
- **`R-A-66` (a reading that fails in any way leaves the previous reading).** A
  catalogue read that produces no measurement — a non-zero exit, a timeout, an
  absent or unspawnable executable, an unparsable answer — SHALL NOT write a model
  list, SHALL leave any previously written catalogue byte-identical, and SHALL
  record the failure. *Check:* each of those four plants leaves the sidecar's
  `sha256` and `read_at` unchanged; the field still offers the previous models; a
  planted write of `models: []` over a measurement reddens.
- **`R-A-67` (a choice records what it changed).** The audit row of a console-side
  choice SHALL name the target it changed and the value it set … *Check:* the `use`
  row names the provider, the `mode` row names the provider and the mode; a planted
  row carrying the action without its target reddens.

**Statement of work.** The ITSO wrote no file, created no file inside the
repository and changed no git state; its contribution is text only.
