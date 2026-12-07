# Review — `L1`'s third fix at `d631d01` (component v2.1, run `174c396c2829`)

| Key | Value |
| --- | --- |
| Status | **Review of the third fix, accepted with conditions**, step `review`, phase **`dev`**, prepared **read-only**. Three seats: this one, an independent `tester` (§7) and an independent `itso` (§8), their contributions verbatim for the task-note owner. `L1` is **not** returned a fourth time. |
| Subject | the increment `10d312f..HEAD`: code and tests `9478b21` + `f14f4d9`, record `d631d01` (branch `task/orchestrator-gui`, `HEAD`). `git diff f14f4d9..HEAD` touches `docs/` only, so the code reviewed is byte-identical to `f14f4d9`. |
| Approved plan | [`orchestrator-gui-v3-plan-review.md`](orchestrator-gui-v3-plan-review.md) — the `L1` cell of §6.1 is the acceptance target; `D-42` ("a check that cannot fail is a defect, not a bypass") is the rule this step applies, in both directions: to the checks the fix delivers and to those it leaves out; `RD-23` still cuts the cycle after `L1`. |
| Carrier | [`docs/tasks/run-174c396c2829-decisions.md`](../tasks/run-174c396c2829-decisions.md) — §10 (the four findings returned at `d46cd40`), §11 (their closure), §12 (this review), `RD-51`…`RD-56`, `RS-52`…`RS-61`. |
| Seats | `tester` (independent acceptance verification, §7): **accept with conditions**, seven advisory findings, no blocking one. `itso` (independent security review, §8): **accept with conditions** on the code, **`WITHHELD`** on the environment and at the authority blob; eight Low/Info findings; a fresh consultation of the vulnerability feeds, the KEV catalogue refused again. This seat: **accept with conditions** (§1). |
| Measurements of this step | `.venv/Scripts/python.exe -B`, cwd `tests/`, CPython `3.14.10`, `sqlite3` `3.50.4`, skip set ∅, exit 0: the landing's four modules **`Ran 77`, `OK`** (items `16`/`21`/`33`/`7`, 8.921 s); the plan's eleven guard modules **`Ran 232`, `OK`** (43.794 s); the full suite **`Ran 1648`, `OK (skipped=11)`** (87.820 s). The `tester` measured 77 / 232 / 1648 and the `itso` 77 / 232; counts and skip set agree across the three seats, only wall-clock differs (`RD-41`). |
| Falsifiability of this step | eight plants applied to a copy outside the worktree (`C:/DEV/rev-copy`), each reddening the item that names it (§2). `mutmut` is not installed (`RD-38`); every plant is an in-item `mock.patch` or an exact-text edit reverted after measurement. |
| Blobs | no byte under `spec/`/`old_spec/` was written by the increment (`git diff 10d312f..HEAD -- spec old_spec` empty), so no gate row and no re-pin is owed: component `cc62a748…18f`/549, authority `47d2e0b8…323`/3964, unchanged at this commit. The ITSO verdict stays **`WITHHELD`** at that blob (`RS-14`). |
| Mode | read-only: the worktree was clean at `d631d01` when this step started and clean when it ended apart from this record and the carrier; copies and plants live outside it (`C:/DEV/rev-copy`, `C:/tmp/itso7`, `/tmp/l1mut`); no stash, no store write, no live `.acp-orchestrator/`, no Oracle connection, no external request carrying project data, no secret. |
| Language | English (`AGENTS.md`, "Language"). |

---

## 1. The verdict of this step

The four findings the second review returned are **closed, and each is falsifiable by a plant of its own** — measured here, and independently by both seats. The third fix also closed the blocking finding a tester seat raised against the first commit of the same fix (`RD-47`), which is why the loop does not need a fourth return: what remains is a set of *unasserted* behaviours and *idiom-bound* locks, none of which serves a wrong byte, and every one of which has an owner and a reopen condition.

| Dimension | Verdict | On what |
| --- | --- | --- |
| the four returned findings (`TS-6-01`, `TS-6-03`+`ISO-5-01`, `TS-6-04`, `TS-6-06`) | **closed and falsifiable** (§2) | the drifted store through the CLI is one `Error: ` line at exit `1`; the escaping item reddens per field and on `quote=True`; both no-path limbs now fail when the mask leaks text; the bind plants' target is locked at runtime and by two scans |
| the increment as a whole | **accept with conditions** | no blocking finding. Seven advisory findings from the `tester` (`TS-7-01`…`TS-7-07`), eight from the `itso` (`ISO-7-01`…`ISO-7-08`), and one figure of the carrier that does not reproduce (`TS-7-06`). None of them makes a served surface wrong; `TS-7-01` (a fail-closed predicate with **no** check) is the one this step would close first |
| security | **accept with conditions** on the code; **`WITHHELD`** on the environment and at the authority blob | no fail-closed property of `R-OG-4.7`/`R-OG-8`/`R-OG-9`/`R-A-50`/`R-A-51` is weakened and the escape is harder than at `d46cd40`; the environment limb is `pip` 26.2.1 in a 9.3's range, `setuptools` 84.2.1 unfixed and unlocked, and the KEV catalogue unread — `RS-35`, `RS-36`, `RS-48` |
| record precision | **two corrections owed, one by the carrier** | `TS-7-06`: §11.1's `TS-6-04` row says the mask demotion reddens "`2` in `CliErrorPathTests`"; measured **3** here and by the seat, the figure §14.4 publishes. `ISO-7-02`: `RS-39`'s premise ("safe only while those sentences are module literals") is already false — two shipped `WorkflowError`s format a value. Both are corrected by appended rows, never by rewriting the measured text (`D-41`) |

**`L1` stands as delivered** (`RD-51`). In `dev` nothing blocks the step (`agents/team_lead.md` rule 10): the seven tester conditions, the eight ITSO findings and this seat's two corrections are recorded as reservations `RS-52`…`RS-61` with owners and reopen conditions, and no gate is claimed green.

What changed since the last review, in one line each:

- the reviewer's own reproduction now gives one line: `python -m orchestration.web.reader --root <drifted>` → exit `1`, empty stdout, `Error: the console state could not be read (IndexError)`;
- the escaping item is per field and carries a quote in its fixture, so a one-field regression names the field;
- the two "names no path" limbs carry the root in the planted text, so demoting the mask reddens them on the **path**, not on the class name;
- the bind plants' target is held by a runtime interception with `assert_called_once()` plus two scans, and `RS-49`/`RS-54` record how far a text scan reaches.

---

## 2. The four closures, measured falsifiable here

Each plant was applied to a copy of the tree outside the worktree, the named modules were re-run, and the copy was restored (every restore verified byte-identical). Eight plants, eight reds:

| # | Plant | Item that reddened | Result |
| --- | --- | --- | --- |
| `M1` | `reader.READ_FAILURES` back to the pre-fix tuple `(WorkflowError, sqlite3.Error, OSError)` | `CliErrorPathTests` (3) | `FAILED (failures=1, errors=2)` on `Ran 21` — the `IndexError` escapes to the printer, and the subprocess leg sees no `Error: ` line |
| `M2` | `_escape` dropped from `runs.created` alone | `test_every_printed_store_field_is_escaped` | `FAILED (failures=2)`, one of them the `subTest(field='2026-01-01" onmouseover=\'x\'')` limb |
| `M3` | `_escape` dropped from `runs.kind` alone | the same item | `FAILED (failures=2)`, `subTest(field='<img src=x onerror=alert(1)>')` |
| `M4` | `_escape` dropped from the authority alone | `test_the_authority_and_the_verdict_are_escaped_too` | `FAILED (failures=1)`, `value='127.0.0.1:1" onload="x'` |
| `M5` | `html.escape(..., quote=True)` → `quote=False` | both escaping items | `FAILED (failures=3)` — the `created` subTest, the item-level `&quot;`/`&#x27;` limb and the authority subTest |
| `M6` | the phase rendered through `_escape(run['phase'])` instead of `views.phase_label` | `test_every_printed_store_field_is_escaped` | `FAILED (failures=1)` — the forged phase reaches the page |
| `M7` | `reader.masked` demoted to `str(error)` (class name kept, text leaked) | 4 items in `TotalErrorPathTests`, 3 in `CliErrorPathTests`, 1 in `ReaderDifferentialTests`, 1 in `UnreadableStoreTests` | `Ran 54`, `FAILED (failures=9)` — every one fails on the **path** limb, which is what `TS-6-04` asked for |
| `M8` | both bind plants retargeted to `server."HTTPServer"` | `test_the_bind_plants_intercept_the_class_that_opens_the_socket` | `FAILED (failures=1)` — the runtime limb is the positive control, the scans are the ban |

Read together with the seats: the `tester` ran 26 plants in its own copies and reached the same per-field and per-limb figures; the `itso` reproduced the pre-fix defect independently (25 stderr lines, a `Traceback`, five lines naming the module's local path, zero `Error: ` lines) by checking out `d46cd40`'s `reader.py` into a copy. Three seats, one set of counts.

What the plants also show, and this step records rather than waves: the item named `test_narrowing_the_catch_back_to_a_class_list_reddens_the_check` **stays green** under `M1` — it plants its own narrowing, so it demonstrates the mechanism while the two sibling items are the lock. That is a naming observation, not a defect; the siblings are what catch a regression.

---

## 3. Recorded, not blocking — the findings this step adds

Sixteen rows, no blocking one: fifteen findings (seven `TS-7-*`, eight `ISO-7-*`) and one assignment error of this step. Full evidence in §7 and §8; the carrier maps each to a reservation.

| # | Seat | Finding | Row |
| --- | --- | --- | --- |
| `TS-7-01` | `tester` | `reader.REFUSAL_JOURNAL` is the opener's only fail-closed predicate with **no check at all**: a stamped WAL store *is* refused (measured), but deleting `reader.py:120-122` leaves `test_web_reader` 21/21 green | `RS-52` |
| `TS-7-02` | `tester` | `test_an_absent_store_is_refused_before_the_bind` cannot see a bind: constructing `ConsoleServer` before `gate.measure` leaves the item green (its sibling reddens, because that one plants a raiser) | `RS-53` |
| `TS-7-03` | `tester` | the plant lock is **idiom-bound**: the dotted-string retarget `mock.patch("orchestration.web.server.HTTPServer", …)` leaves 33/33 green with both plants intercepting nothing | `RS-54` (extends `RS-49`) |
| `TS-7-04` | `tester` | the `phase` escaper is not locked (33/33 green without it); the whitelist limb **is** falsifiable | `RS-55` (confirms `RS-50`) |
| `TS-7-05` | `tester` | a `KeyboardInterrupt` inside the read still prints 16 lines naming the local path; with `old_spec/` absent the CLI prints 33 traceback lines at import, before `main` | `RS-56` |
| `TS-7-06` | `tester` | carrier §11.1's `TS-6-04` row says "`2` in `CliErrorPathTests`"; measured 3 (§2 `M7`, and §14.4 publishes 3) | `RD-52` (correction row) |
| `TS-7-07` | `tester` | `--root ""` is silently the cwd, so "the root is named, never defaulted" (`D-36`) is not enforced at the argument boundary | `RS-57` |
| `ISO-7-01` | `itso` | the totality is `Exception`-deep: a `BaseException` in a handler, or a `handle_error` that raises, still prints a chained traceback naming `server.py:243`, `:264` and the interpreter — falsifying the docstring's "no exception reaches stderr as a traceback either" | `RS-56` (with `TS-7-05`) |
| `ISO-7-02` | `itso` | `masked()` prints a `WorkflowError`'s text verbatim, and `reader.py:151,170` already format a value into one: a latent forging channel, unreachable from today's routes, one field away from `W2`'s | `RS-58` (corrects `RS-39`'s premise) |
| `ISO-7-03` | `itso` | the raw request target reaches stdout (`GET /A\x1b[2JB\x08C\x07D 404` measured — ESC, BS, BEL on the process log), and `Origin`-optional `GET` lets a page the operator visits write to it | `RS-59` (confirms `RS-29`) |
| `ISO-7-04` | `itso` | loopback is a call-site literal, not a socket property: `ConsoleServer(("0.0.0.0", 0))` binds, a second bind **succeeds** on this host | `RS-28` extended (confirms `RS-28`) |
| `ISO-7-05` | `itso` | `render_page` substitutes `{{ROWS}}` **before** `{{AUTHORITY}}`/`{{VERDICT}}`, so a store value equal to a placeholder renders the constant | `RS-60` |
| `ISO-7-06` | `itso` | environment: `pip` 26.2.1 inside `CVE-2026-133949` (9.3, fixed 26.2.2), `setuptools` 84.2.1 `last_affected` of `CVE-2026-145817` (5.7, no fix, absent from `requirements.lock`), KEV refused on all three endpoints again | `RS-35`, `RS-36`, `RS-48` (restated, with the new data point that two third-party mirrors disagree on the exploitation status) |
| `ISO-7-07` | `itso` | `D-42`'s git-side limb is a rule without a check: no `git check-ignore` for the state root and no `git ls-files` scan for the nine key names; the root is in `.gitignore` and untracked today | `RS-61` |
| `ISO-7-08` | `itso` | two `Host` headers answered `200`, honouring the first (`RFC 7230 §5.4` asks for `400`) | folded into `RS-28`'s row |
| *assignment* | this seat | my ITSO assignment named `orchestration/web/models.py`, which does not exist in the tier; the seat said so and reviewed `__init__.py` and the tier's real modules instead | `RD-53` |

Two findings the `itso` retired after measuring, recorded so the register is complete: `ISO-5-01` is **closed** (all six printed values escaped, `_escape('"\'&')` → `&quot;&#x27;&amp;`), and `ISO-5-02` is **stronger than asked** (`views.phase_label("<b>dev</b>")` → `unknown`, `"dev\nSYSTEM"` → `unknown`, `"dev"` → `dev`).

---

## 4. The `L1` acceptance cell, criterion by criterion

Against the plan's `L1` cell (§6.1) and the note's evidence rows, with this step's measurement or a seat's, and the row that carries each gap:

| Criterion | Status | Evidence, and what carries the gap |
| --- | --- | --- |
| the note's §13.3 recipe, page half | **Pass** | `HTTP/1.0 503`, the five headers in module order with the CSP literal byte for byte, `Content-Length: 33`, `The console state is unavailable.`, and exactly **one** `warning … (IndexError)` line after the request (the `tester`, launched from a `.cmd` because the opt-in does not cross WSL interop) |
| the note's §14.3 recipe, CLI half | **Pass** | exit `1`, stdout empty, one line: `Error: the console state could not be read (IndexError)` (three seats) |
| the pre-fix defect reproduced | **Pass** | `d46cd40`'s `reader.py`, same store: 25 non-empty stderr lines, `Traceback`, five lines naming the local module path, zero `Error: ` lines |
| `recover=False` on every call, paired `recover=True` control on a **copy** | **Pass** | the spy asserts `recover is False`; the paired control moves `sha256`, adds one `.lock` and turns one attempt `uncertain` |
| store `sha256`, `.lock` set and `attempts.status` unchanged after a full crawl | **Pass** | item with `assertTrue(crawled["runs"])` as its positive control; the `itso` re-measured it end to end against a `running` store |
| `Store(` count under `web/` = 0; no `urllib` | **Pass, with controls** | both scans assert a non-empty path set and both redden on a planted import; re-checked by hand (`0` and `0`) |
| bind refusal with its loopback positive control | **Pass** | three items, the positive one being `M8`'s subject |
| `mode=ro` / `query_only` | **Partial** | `query_only` is locked (removing the pragma reddens its item); `?mode=ro → ?mode=rw` leaves 37/37 green, so the URI is unasserted — `RS-38`, confirmed by two seats independently |
| `Allow` per row class | **Partial** | the `/` row asserted; no `405` leg for `/app.css` — `RS-30` |
| exit 0 on `--help` and on clean shutdown | **Partial** | `--help` passes; deleting both banner prints from `serve()` leaves 33/33 green — `RS-30` |
| `F1`…`F13` green | **Not Tested as an id set** | no `F`-id → item mapping exists (`RS-37`); six of the behaviours are measured, one refusal branch (`REFUSAL_JOURNAL`) has no item at all (`RS-52`) |
| the never-committed list, git side | **Partial** | the rule is written (`D-42`), the `git check-ignore`/`git ls-files` limbs are not delivered (`ISO-7-07`) |
| the six conditions of the second review (`TS-6-02`…`TS-6-09`) | **Not claimed** | they stay open as `RS-42`…`RS-46`; the third fix implemented the four blocking findings and nothing more (`RD-46`) |

Nothing above is a blocking finding. Two of them (`RS-38`, `RS-52`) are the difference between "the behaviour is right" and "the behaviour is proved", which is exactly the distinction `D-42` draws — recorded, with an owner, not waived.

---

## 5. What this step does not claim

No gate is green, no acceptance check is `Pass` across the board, and no count is claimed outside the three runs §1 names at `d631d01` (CPython 3.14.10, `sqlite3` 3.50.4, cwd `tests/`, skip set ∅, exit 0). No rendered surface, no POSIX mode, no SIGTERM delivery, no image, no provider probe and no egress is claimed; the Ctrl-C instance of `ISO-7-01` is reasoned from the code plus a planted `KeyboardInterrupt`, not delivered (`RS-03`); the reader differential remains self-referential (`RS-30`); the KEV catalogue was consulted at search level and **not** read first-party, so no "no KEV entry in scope" claim is made (`RS-36`).

Files written by this step: this record and `docs/tasks/run-174c396c2829-decisions.md`. Nothing under `spec/`, `old_spec/`, `orchestration/`, `acpgen/`, `achat/`, `tests/`, `agents/`, `docs/design/`, `docs/releases/` or `CHANGELOG.md` was written; both stash entries are untouched; no secret is committed.

---

## 6. Handoff to the task-note owner

Two things are owed to `docs/tasks/orchestrator-gui.md`, and neither is a false claim today because the note carries neither:

1. **`§14`, still unwritten in the note.** The carrier hands it (§11.4) and the note's headings end at `### 13.5`. Two seats confirmed the absence. Owner: the note's writer at `W10` (`RS-24`'s shape), which is also where `RD-50` left the `§13.4` figures.
2. **`§15`, this review's outcome**: the four closures with the mutation matrix of §2, the sixteen non-blocking rows of §3 with their `RS` rows, the `L1` cell table of §4 (three `Partial`s and one `Not Tested`, named), and the two corrections (`TS-7-06`'s figure, `ISO-7-02`'s premise). The two seats' contributions follow verbatim for that purpose (§7, §8) — the note summarises them in its own voice rather than copying them.

The three sentences this review's section must not lose: **no gate is green**; **the environment limb is `WITHHELD` and no risk acceptance is signed**; and **`RS-38`/`RS-52` mean the read-only guarantee and the journal refusal are implemented and one of them unproved**.

---

## 7. The `tester`'s contribution, verbatim

### tester contribution — review of `d631d01` (`L1`, third fix)

**Contribution to the task-note owner — acceptance verification of `L1` at `d631d01`**

**Read-only statement.** I wrote no byte under the worktree, staged nothing, opened no store read-write, no Oracle connection, no secret. `git status --porcelain` was empty at the start of the step and empty at its end; `git diff --stat f14f4d9..HEAD` returns `docs/tasks/run-174c396c2829-decisions.md | 240 +++…` (1 file), so the code under review is byte-identical to `f14f4d9`, as stated. HEAD = `d631d0152c4e8c436691b7bdb55cd8f87ae53928`.

**How everything below was measured.** Interpreter `.venv/Scripts/python.exe` (CPython `3.14.10`, `sqlite3` `3.50.4`), cwd `tests/`, `-B`, skip set ∅ for module/guard runs. Mutations were made in copies **outside** the worktree: `/tmp/l1mut/min` (a copy of `orchestration/`, `tests/`, `old_spec/` only — `orchestration/transcripts.py:207-208` executes `_authority_text()` at import, so `old_spec/` must travel with the copy) plus one copy per mutation, driven by `/tmp/l1mut/harness.py` with exact-text `str.replace` edits (each edit asserted to occur exactly once) and `python -m unittest <module>` in `<copy>/tests`. Recipes that need a Windows-accessible root used `C:/tmp-l1verify/…`. The §13.3 serve probe had to be launched from a `.cmd` file: the opt-in variable does not cross WSL interop (measured — the same command from bash printed `Error: The console state is not mode-restricted (DEGRADED)…`).

#### (a) Verdict — `L1` at `d631d01`

**Accept with conditions.** No blocking finding. All four findings the third review returned (`TS-6-01`, `TS-6-03`+`ISO-5-01`, `TS-6-04`, `TS-6-06`) are closed **by measurement, not by reading**: each named defect reddens the check that names it, and the two recipes reproduce exactly as written. Six advisory findings remain, none of which makes a served surface wrong (TS-7-01 is the one I would close first: a fail-closed predicate with no check at all). Phase `dev`: nothing here blocks a step; the conditions below are reservations for the lead.

**Conditions:** `C1` close TS-7-01 (a WAL-mode stamped store is refused — behaviour measured correct — but removing `reader.py:120-122` leaves 21/21 reader items green); `C2` close TS-7-02 (add the `ConsoleServer` raiser to the absent-store item); `C3` record TS-7-03…TS-7-07 as reservations, correcting §11.1's "2" (TS-7-06).

#### (b) Per-criterion table

**B1. The four returned findings (assignment items 1–4)**

| # | Criterion | Status | Evidence |
|---|---|---|---|
| 1a | note §13.3 recipe **as written** | **Pass** | `.cmd` with the opt-in, `--port 0` on the §13.3 store, then `curl.exe -s -i http://127.0.0.1:52709/`: `HTTP/1.0 503 Service Unavailable`, the five headers in module order with the CSP literal byte-for-byte, `Content-Length: 33`, body `The console state is unavailable.`; `serve4.log` after the request: 5 non-empty lines, of which **one** is `warning the console state could not be read (IndexError)`, `grep -c Traceback` = 0 |
| 1b | note §14.3 recipe **as written** | **Pass** | `python -m orchestration.web.reader --root C:/tmp-l1verify/drifted-1` → `EXIT=1`, stdout 0 bytes, `grep -c .` on stderr = **1**: `Error: the console state could not be read (IndexError)` |
| 1c | the pre-fix defect, reproduced at `d46cd40`'s own `reader.py` (`git show d46cd40:orchestration/web/reader.py` into a copy), same store | **Pass** | exit 1, stdout 0 bytes, **25** non-empty stderr lines, `Traceback` present, **5** lines naming the module's local path, **0** lines starting `Error: ` — the carrier's figures (§14.4) reproduce |
| 1d | the narrowed-tuple control really reddens | **Pass for the item family, Partial for the item named for it** | `READ_FAILURES = (WorkflowError, sqlite3.Error, OSError)` in a copy → `test_web_reader`: `FAILED (failures=1, errors=2)` — `test_a_class_the_cli_never_met_is_one_error_line` and `test_the_error_line_names_no_path_when_the_text_carries_one` **error** (`IndexError` escapes), `test_the_cli_process_prints_no_traceback_on_a_drifted_store` **fails**. But `test_narrowing_the_catch_back_to_a_class_list_reddens_the_check` stays **green** under exactly that mutation: it plants its own narrowing, so it is a demonstration, not the lock. The lock is the two siblings. |
| 1e | remaining escape surfaces | **Fail (advisory, disclosed), Not Tested (out of named surface)** | `KeyboardInterrupt` through `reader.main` in a real process: exit 58, **16** non-empty stderr lines, `Traceback`, and the local path `C:\DEV\AcpGenerator\orchestration\web\reader.py`. `SystemExit(3)` exits 3 silently. With `old_spec/` absent, the CLI prints **33** traceback lines with absolute local paths at import, before `main`. See TS-7-05 |
| 2a | escaping, per field, by mutation | **Pass for `id`, `kind`, `created`, authority, verdict; Partial for `phase`** | `_escape` demoted one field at a time in a copy, `test_web_server` (33 items): `id` → 2 failures (`subTest field='<script>alert(1)</script>'`), `kind` → 2 (`field='<img src=x onerror=alert(1)>'`), `created` → 2 (`field='2026-01-01" onmouseover='x''`), authority → 1 (`test_the_authority_and_the_verdict_are_escaped_too`, `value='127.0.0.1:1" onload="x'`), verdict → 1 (`value='<script>alert(2)</script>'`) |
| 2b | `html.escape(quote=True)` limb | **Pass** | `quote=True → False` in a copy: **3** failures — the `created` subTest, the item-level `&quot;`/`&#x27;` limb, and the authority subTest |
| 2c | `phase` (`server.py:130`) | **Partial — the escaper is not locked** | removing `_escape` around `views.phase_label(run['phase'])` leaves **33/33 green** (as `RD-43`/`RS-50` state). The whitelist limb *is* falsifiable: `views.phase_label` made a passthrough reddens `test_every_printed_store_field_is_escaped` (1 failure). TS-7-04 |
| 3a | page no-path limbs carry a real path | **Pass** | mask demoted to `"… ({type}): {error}"` (class name kept, text leaked) → `TotalErrorPathTests` **4** failures; each fails on the **path** assertion, e.g. `AssertionError: 'C:\Users\…\state' unexpectedly found in 'warning the console state could not be read (IndexError): …\state\state.sqlite3\n'` — the class name is still printed, so the limb is not passing on the class name |
| 3b | CLI no-path limb (`RD-47`'s item) | **Pass** | same demotion → `test_the_error_line_names_no_path_when_the_text_carries_one` fails at the path assertion, text `'Error: the console state could not be read (IndexError): C:\…\state\state.sqlite3\n'`; `CliErrorPathTests` **3** items red under the total demotion (`masked → str`) |
| 3c | the pre-existing vacuous limb (`UnreadableStoreTests`) | **Pass — corrected** | `test_a_read_that_fails_answers_503_with_one_masked_line` now asserts the exact sentence (`test_web_server.py:374-376`) and fails under the leaking mask: `'… (OperationalError): no such table: runs' != '… (OperationalError)'` |
| 4a | bind plants' target locked — double-quoted retarget | **Pass** | both plants retargeted to `server."HTTPServer"` → `test_web_server` `FAILED (failures=1)`: `test_the_bind_plants_intercept_the_class_that_opens_the_socket` red; the two plant items themselves stay green (they intercept nothing — the finding's own demonstration) |
| 4b | single-quoted retarget (`NF-3`) | **Pass** | `'HTTPServer'` spelling → same single failure; `RD-48`'s tolerance holds |
| 4c | **dotted-string retarget** (`mock.patch("orchestration.web.server.HTTPServer", …)`) | **Fail** | **33/33 green**, all eight `StartupTests` items included, while both plants intercept nothing. TS-7-03 |
| 4d | runtime limb / static limb self-reference | **Partial** | the runtime limb is a real positive control (`ConsoleServer` reached once through `server.main`, `planted.assert_called_once()`), and the test-module scan does not match its own text (as delivered: `stale` finds nothing, `planted_name` finds the three plants at `:670,:699,:727`). But it is a *text* scan over one file: a stale plant in another module is invisible, and the `server.py` limbs are formatting-brittle (`source.count("class ConsoleServer(HTTPServer)")` needs one space; `assertNotIn("HTTPServer((")` false-reds on a comment) |

**B2. Plan §6.1, the `L1` cell ("the one thing it must prove")**

| Criterion | Status | Evidence |
|---|---|---|
| `F1`…`F13` green | **Not Tested (ids)** / behaviours measured | no `F`-id→item mapping exists in the tree or the note (`RS-37`). Individually measured: hot journal (gate item + opener item + CLI item), writer-past-`busy_timeout` as *locked* not *unstamped*, absent root, absent state file, unstamped file, `journal_mode` refusal (WAL store refused, exact sentence — but **no item**: TS-7-01) |
| `mode=ro` / `query_only` | **Partial** | `query_only` locked: removing `PRAGMA query_only` reddens `test_the_connection_is_read_only_and_patient` (1 failure). `mode=ro` **unasserted**: `?mode=ro → ?mode=rw` in a copy leaves `test_web_reader`+`test_web_gate` **37/37 green** — `RS-38` confirmed independently |
| `recover=False` on every call | **Pass** | `test_the_status_read_passes_recover_false` (spy, `assertIs(seen["recover"], False)`) |
| paired `recover=True` control creates one lock on a copy | **Pass** | `test_the_paired_control_sees_a_write_on_a_copy`: `sha256` moves, lock count +1, one attempt becomes `uncertain` |
| store `sha256`, `.lock` set, `attempts.status` unchanged after a full crawl | **Pass** | `test_a_full_crawl_moves_no_byte_and_takes_no_lock` (with `assertTrue(crawled["runs"])` as its positive control). Note: making `views.status_lines` ignore `recover` leaves 21/21 green — the opener's `lock`/`recover` refusals are the load-bearing control, the flag is separately asserted; defence in depth, not a defect |
| `Store(` count under `web/` = 0 | **Pass + control** | scan asserts a non-empty path set; planting `Store` into `gate.py`'s import reddens it (`path='gate.py'`, 1 failure) |
| no `urllib` | **Pass + control** | planting `import urllib.request` in `gate.py` reddens `test_only_the_server_imports_the_network_stack` (1 failure) |
| bind refusal with its loopback positive control | **Pass** | `test_a_non_loopback_bind_exits_one_without_a_socket`, `test_the_loopback_bind_reaches_the_serve_step`, `test_the_bind_plants_intercept_…` |
| `Allow` per row class | **Partial** | the `/` row asserted (`Allow: HEAD, GET`); no `405` leg for `/app.css` (`RS-30`) |
| exit 0 on `--help` and on clean shutdown | **Partial** | `--help` → exit 0 (item passes). Clean shutdown **Not Tested**: deleting both banner prints from `serve()` leaves **33/33 green** — `test_the_two_banner_lines_name_the_bound_port` formats the template itself (`RS-30` confirmed) |
| the gate's facts are measured, not invented | **Pass** | hard-coding `0o777`/`0o666` in `measure` reddens `test_a_restrictive_mode_is_the_enforced_branch` (1 failure) |

**B3. The note's own evidence rows**

| Row | Status | Evidence |
|---|---|---|
| §11.4 item counts at `93fc0ae` = `13/13/17/7` | **Pass** | `git show <rev>:tests/<m>.py \| grep -cE '^    def test_'` → `test_web_gate=13 test_web_reader=13 test_web_server=17 test_orchestration_module_manifest=7` |
| §11.4 "`Ran 33`" for gate+reader+manifest at that landing; guard set `232` at `fbc9f0c` | **Pass (arithmetic)** / **Not re-run** | 13+13+7 = 33; `232` measured at HEAD, not at `fbc9f0c` (that tree is not available read-only) |
| §12.4 items `16/16/24/7` at `3c874a8`, total `63`; full suite `1634` | **Pass (arithmetic)** / **Not re-run** | `git show 3c874a8:…` → `16/16/24/7` = 63; the suite count at that commit was not re-run |
| §12.4 six plants | **Partial** | re-verified this round: mask demotion, pre-fix catch tuple, identity/per-field `_escape`, handle raising before routing. The banner and dropped-header plants belong to `TS-4-01`/`TS-4-03` and were not re-mutated here |
| §13.4 items `16/17/29/7` at `d46cd40`, total `69`; suite `1640 skipped=11` | **Pass (arithmetic)** / **Not re-run** | `git show d46cd40:…` → `16/17/29/7` = 69 |
| §13.4 corrected timing `0.77 s` / `7.49 s` | **Pass** | `gate.measure` end to end on a seeded root held by `BEGIN EXCLUSIVE`: `[0.76, 0.78, 0.76]` s at `BUSY_TIMEOUT_SECONDS = 0.25`; `[7.38, 7.36]` s with `5.0` restored; released store measures `DEGRADED` again (~9.7×, wall clock) |
| §14.4 (carrier hand-off) landing modules `Ran 77`, items `16/21/33/7` | **Pass** | measured at HEAD: `test_web_gate` 16, `test_web_reader` 21, `test_web_server` 33, `test_orchestration_module_manifest` 7 → 77, `OK`, exit 0 |
| §14.4 guard set `Ran 232`, exit 0 | **Pass** | `Ran 232 tests … OK`, exit 0, 47.603 s |
| §14.4 full suite `Ran 1648`, `OK (skipped=11)` | **Pass** | `Ran 1648 tests … OK (skipped=11)`, exit 0, 83.449 s |
| §14.4 "`reader.masked` demoted to `str` reddens `4` in `TotalErrorPathTests` and `3` in `CliErrorPathTests`" | **Pass** | measured 4 and 3 |
| §11.1 TS-6-04 row: "… reddens `4` items in `TotalErrorPathTests` and `2` in `CliErrorPathTests`" | **Fail** | measured **3** in `CliErrorPathTests`; §14.4's "3" is the figure that reproduces. TS-7-06 |
| §14.4 "the plants are in-item, not a mutation run" | **Pass** | no mutation tool needed: every plant reddens inside its own item |
| the note carries section 14 | **Fail (owed, disclosed)** | `grep '^## '` on `docs/tasks/orchestrator-gui.md` ends at `### 13.5`; the carrier hands §14 (`§11.4`), so this is `RS-24`/`RD-50` documentation debt, not a false claim |

#### (c) Findings

Every finding below is **advisory**. Severity is assigned on the project's own rule (`D-42`: a check that cannot fail is a defect); none touches a served surface.

| Id | Sev. | Where | What is wrong | Exact check that closes it |
|---|---|---|---|---|
| **TS-7-01** | advisory | `orchestration/web/reader.py:120-122` (`REFUSAL_JOURNAL`), `:75` | The only fail-closed predicate of the opener with **no check at all**: no test names `reader.REFUSAL_JOURNAL` (`grep` over the four modules = 0 hits). Measured: a console-stamped WAL-mode store *is* refused with the exact sentence (probe → `WorkflowError: The console state is not in journal mode delete; refusing to serve it.`, `is REFUSAL_JOURNAL: True`), but deleting those three lines leaves **21/21** reader items green. The earlier review named this branch (`TS-4-02`); §12.1 does not claim it closed and no carrier row records it | one item: build a stamped `journal_mode = WAL` store, assert `str(refused.exception) == reader.REFUSAL_JOURNAL` and no path in it; the planted deletion of `:120-122` must redden it |
| **TS-7-02** | advisory | `tests/test_web_server.py:734-741` | `test_an_absent_store_is_refused_before_the_bind` cannot detect a bind: swapping `build_server` to construct `ConsoleServer` **before** `gate.measure` leaves this item **green** (only its sibling at `:722` reddens, because that one plants `ConsoleServer` with a raiser). The property in the item's name is false for its own fixture — the class `TS-6-06`/`TS-7-03` name | patch `server.ConsoleServer` with the same `forbidden` raiser in this item (two lines) and assert the item reddens under the same bind-first mutation |
| **TS-7-03** | advisory (extends `RS-49`) | `tests/test_web_server.py:717-718` | The `TS-6-06` lock is idiom-bound: retargeting both plants through the dotted-string form `mock.patch("orchestration.web.server.HTTPServer", …)` leaves **33/33 green** while the plants intercept nothing — the very defect the finding named, in a spelling `RS-49` does not enumerate. The `server.py` limbs are also formatting-brittle (`:714-716`) | replace the two regex scans with an AST assertion: every `mock.patch.object(server, X)` and every `mock.patch("orchestration.web.server.X")`/`mock.patch.object(<module>, X)` target in `tests/` equals `ConsoleServer`; redden on the dotted-string retarget |
| **TS-7-04** | advisory (confirms `RS-50`) | `orchestration/web/server.py:130`; `tests/test_web_server.py:542` | `phase` is one of the six printed store values and its escaper is not locked: `_escape` removal around `phase_label` leaves 33/33 green. `RD-43`/`RS-50` disclose the reading (the whitelist is stricter); the *claim* "every printed field is escaped, one `subTest` each" is true of the code, not of the item | either a `subTest` that asserts the escaped form of a phase value the whitelist admits (a legal phase is pure ASCII, so assert the whitelist and the escaper separately), or land `R-OG-4.11`'s wording as `RS-50` proposes |
| **TS-7-05** | advisory | `orchestration/web/reader.py:72,260`; import path via `orchestration/transcripts.py:62,207` | `READ_FAILURES = (Exception,)` is total for `Exception` only: a `KeyboardInterrupt` inside the read reaches the interpreter's printer — measured 16 non-empty stderr lines, `Traceback`, and `C:\DEV\AcpGenerator\orchestration\web\reader.py`. With `old_spec/` absent the CLI prints 33 traceback lines naming absolute paths at import, before `main`. Both are outside the finding's named surface (a failed *read*) and `RS-51` states the `BaseException` residual; recorded so that `R-OG-9`'s "one line" is not read as process-wide | if the property is process-wide: `except BaseException` → re-raise `SystemExit`, print one line for `KeyboardInterrupt`; and move the authority read to first use. Otherwise reword `R-OG-9`'s carrier to "a failed read" |
| **TS-7-06** | advisory | `docs/tasks/run-174c396c2829-decisions.md` §11.1, `TS-6-04` row | "reddens `4` items in `TotalErrorPathTests` and `2` in `CliErrorPathTests`" does not reproduce: measured **3** reader items (the same figure §14.4 publishes, and the same figure `NF-1`'s "3 failures in the class" states) | correct the `2` to `3`, or name the two items the earlier count meant |
| **TS-7-07** | advisory (low) | `orchestration/web/reader.py:255-256` | `--root ""` is silently `Path("")` = the cwd, so "the root is named, never defaulted" (`D-36`) is not enforced at the argument boundary; measured only a refusal because the repo root carries no store | refuse an empty `--root` (one predicate) and one item: `--root ""` → exit 1, one `Error: ` line |

**Confirmations of existing reservations, measured this round (no new id).** `RS-30` (`serve()` unexercised — deleting both banner prints leaves 33/33 green; `mode=ro` unasserted; `/app.css` `Allow` unasserted), `RS-32` (a protocol-relative `<link href="//cdn.example.test/x.css">` added to `assets/index.html` leaves 33/33 green), `RS-38` (`?mode=rw` leaves 37/37 green). **Mutations that did *not* produce a finding, reported for honesty:** widening `METHOD_ORDER` is a no-op (`allow_header` filters by each row's own set); making `views.status_lines` ignore `recover` leaves the crawl green because the opener refuses `lock`/`recover` — defence in depth, not an unfalsifiable check.

#### (d) Measured counts

`cd /mnt/c/DEV/AcpGenerator/tests && ../.venv/Scripts/python.exe -B -m unittest <module>`, CPython `3.14.10`, `sqlite3` `3.50.4`.

| Run | Result | Claim checked |
|---|---|---|
| `test_web_gate` | `Ran 16 tests`, `OK`, exit 0 | 16 ✓ |
| `test_web_reader` | `Ran 21 tests`, `OK`, exit 0 | 21 ✓ |
| `test_web_server` | `Ran 33 tests`, `OK`, exit 0 | 33 ✓ |
| `test_orchestration_module_manifest` | `Ran 7 tests`, `OK`, exit 0 | 7 ✓ |
| the landing's four modules, summed | **77**, `OK`, exit 0 | **77 (16/21/33/7) confirmed** |
| `test_web_models` (asked for in the assignment) | `Ran 17 tests`, `OK`, exit 0 | **not part of `L1`**: this module is `achat_web`'s purchase-component key sets/exit surface (`AC-15`, `D-116`); the landing's fourth module is `test_orchestration_module_manifest` (7). Do not use 17 as an `L1` figure |
| eleven guard modules `test_spec_blob_pin test_web_ownership test_static_scans test_spec_truthup test_design_checklist test_spec_authority test_orchestration_component_version test_release_docs test_suite_size test_design_asbuilt test_runner_parity` | `Ran 232 tests`, `OK`, exit 0, 47.603 s, skipped 0 | **232 confirmed** |
| full suite (`-m unittest discover -s . -t .`) | `Ran 1648 tests`, `OK (skipped=11)`, exit 0, 83.449 s | **1648 / skipped=11 confirmed** |

Per-commit item counts, verified without a checkout (`git show <rev>:tests/<m>.py | grep -cE '^    def test_'`): `93fc0ae` `13/13/17/7`, `3c874a8` `16/16/24/7`, `d46cd40` `16/17/29/7`, `9478b21` `16/20/33/7`, `f14f4d9` `16/21/33/7` — every figure the note and the carrier publish reproduces.

#### (e) What I did not verify, and why

- **No re-run at `fbc9f0c`, `3c874a8`, `d46cd40`, `9478b21`.** The step is read-only: I cannot check those trees out. Their per-module counts were verified by `git show` counts and by arithmetic; their **suite** totals (1634, 1640, 1647) are not re-measured and are recorded as not re-run, not as confirmed.
- **`TS-4-01`/`TS-4-03` plants** (dropped header, added `Access-Control-Allow-Origin`, restored `Server` banner) were not re-mutated this round; they are outside the four findings assigned. The 503 header block was checked byte-for-byte by hand through `curl`.
- **No rendered surface** (`BLK-WEB-RENDER`), no browser, no accessibility tool; the in-process set is asserted, the page is not rendered.
- **No coverage figure and no mutation tool** (`mutmut` is not installed; `RD-38`'s plant idiom is what I extended, in `/tmp` copies, 26 mutations).
- **No POSIX mode claim** (`BLK-POSIX-MODE`), no SIGTERM (`BLK-SIGTERM`), no image, no provider probe, no egress.
- **The reader differential is self-referential** (`D-36`'s own wording): `test_the_cli_equals_the_second_read_only_handle` compares the CLI against the same `views.runs_text` through a second handle of the same module. Not independently anchored.
- **`F1`…`F13` cannot be checked as an enumerated set** (`RS-37`): only five ids appear anywhere, in docstrings. I verified behaviours, not ids.
- **`git check-ignore` / tracked-file limbs of `D-42`'s never-committed list** are outside this landing's modules and were not exercised.
- The note's **section 14 is absent** at `d631d01`; I verified the carrier's handed block (§11.4) against the code, not against the note, which does not yet carry it.

---

## 8. The `itso`'s contribution, verbatim

### itso contribution — review of `d631d01` (`L1`, third fix)

**For**: the task-note owner (`docs/tasks/orchestrator-gui.md`, §14/§15) · **From**: ITSO, independent session · **Phase**: `dev` (findings recorded as reservations, per `agents/team_lead.md` rule 10; nothing here blocks a step on my side) · **Date**: 2026-12-07, UTC.

**Bound to**: `git rev-parse HEAD` = `d631d0152c4e8c436691b7bdb55cd8f87ae53928`; `git diff --name-only f14f4d9..HEAD` = `docs/tasks/run-174c396c2829-decisions.md` only; worktree clean (`git status --porcelain | wc -l` → `0`). Bytes reviewed: `gate.py` `d2faec80…e357fb` (256 L), `reader.py` `6144f6f0…d9bd5c0f` (267 L), `server.py` `27e17801…967f9e11` (319 L), `__init__.py` `44143764…e9b799b`, `assets/index.html` `5a89b21e…85540ea`, `assets/app.css` `6ef894f2…cb3f6c`; tests `test_web_gate.py` `24cb56a7…a1ce2`, `test_web_reader.py` `d61d5a8a…355e94`, `test_web_server.py` `7b028755…798081e6`. Spec blobs re-measured at this commit: authority `47d2e0b8…df323` / 3964 L, component `cc62a748…dd18f` / 549 L.

**Scope deviation I must report first.** The assignment names four files including `orchestration/web/models.py`. That file **does not exist and never has**: `ls orchestration/web/` lists `__init__.py gate.py reader.py server.py assets/`; `find . -name models.py -not -path './.venv/*'` finds only `achat_web/models.py`; `git log --all --oneline -- orchestration/web/models.py` is empty. I read the tier's actual fourth module (`__init__.py`) plus the two modules the tier binds to (`orchestration/views.py` — `runs_text`, `status_lines`, `phase_label`; `orchestration/transcripts.py:567` `check_transcript_path`). The data model the page serves is `orchestration/state.py`'s schema. If a `models.py` was intended, the assignment and the tree disagree and the note should say which.

#### (a) Verdict at `d631d01`

| Limb | Verdict | On what |
| --- | --- | --- |
| **Code** (the four modules, the diff `61122b2..HEAD -- orchestration/ tests/`, the tests that claim the properties) | **accept with conditions** | No High or Critical finding in the code. All four assigned review points verified *for the depth the code states*: the page's 503 body is a fixed literal and every non-`WorkflowError` class is masked to a class name (measured on five classes); escaping covers all six printed values and `phase` is whitelisted; the CSP literal is byte-equal to `D-31`; Host is mandatory and exact, Origin is enforced where it matters, and no bypass I could construct held; the tier contains no writable opener, no worker lock and no network client, and a full crawl left a `running` store byte- and lock-identical while a paired `recover=True` control on a **copy** took the lock and moved the status. The conditions are `ISO-7-01`…`ISO-7-08`, all **Low/Info**, none reachable from a request by a third party. |
| **Environment** | **`WITHHELD`** | `pip` 26.2.1 remains inside `CVE-2026-133949`'s range (CVSS 9.3, fixed 26.2.2 — NVD read below) and `setuptools` 84.2.1 is the last affected version of `CVE-2026-145817` (5.7, no fix) and is **absent from `requirements.lock`**; the CISA KEV catalog was unreachable at four endpoints again, so I again make **no** "no KEV entry in scope" claim (`agents/itso.md` §1: an unconsulted source is not a clean source). |
| **Authority blob** | **`WITHHELD`**, unchanged (`RS-14`) | Blob `47d2e0b8…df323`/3964 at this commit; nothing in this landing revives an earlier verdict, and this landing writes no `spec/` byte, so no gate row is owed. |

Neither limb is a gate this step waits on (`dev`). Had this been `prod`, the environment limb alone would withhold, and `ISO-7-01`/`ISO-7-02` would be Medium by escalation because they falsify two sentences the tier's own docstrings assert.

#### (b) Findings

**ISO-7-01 — the error path is total at `Exception`-depth and not one layer above; a `BaseException`, or a `handle_error` that raises, still prints a traceback naming local paths**

- **Severity**: Low (no attacker-controlled trigger measured; falsifies a stated property, which is the `D-42` class this cycle has already returned to implement three times). **Control**: `R-OG-9`'s one-line discipline; `R-OG-4.7` fail-closed; `server.py:25-28`, `reader.py:27-30` docstrings.
- **Evidence, measured in a copy at `C:/tmp/itso7` (`git archive HEAD`), never the repository** — script `probe_envelope.py`, one loopback server per limb on a seeded temp root:
  - ordinary `Exception` → `stderr = "warning the console state could not be read (RuntimeError)\n"`, `stdout = "GET / 503\n"`, no traceback — the claim holds;
  - `KeyboardInterrupt("boom")` planted in `render_page` → **a full traceback**, 20+ frames, naming `C:/tmp/itso7/orchestration/web/server.py:243` (`_dispatch`) and `:222` (`_body`) and the interpreter path. Cause by code reading: `socketserver._handle_request_noblock` re-raises everything that is not an `Exception` (`except: self.shutdown_request(...); raise`), `serve()` catches only `KeyboardInterrupt` around `serve_forever` (`server.py:291-296`), `server.main` catches only `GateError`/`WorkflowError`/`OSError` (`server.py:310-315`), `orchestration/__main__.main` catches `(WorkflowError, OSError, sqlite3.Error, ValueError, DeliveryError)` (`__main__.py:571`) — and the file ends `sys.exit(main())`;
  - `masked` planted to raise inside `ConsoleServer.handle_error` → **two chained tracebacks** naming `server.py:264` and `server.py:245`. This is the exact case the assignment names ("including the case where the handler itself raises"), and it is not held;
  - `probe_cli_catch.py`: `AssertionError`, `TypeError`, `KeyError` and `SystemExit` raised out of `server.main` **escape** `orchestration.__main__.main` (`escaped_cli_main_main` = each class, `returncode: null`). `server.py:318` is a live `assert` inside that path;
  - `probe_cli_baseexc.py`: the same on the other surface — `KeyboardInterrupt`, `SystemExit`, `GeneratorExit` raised under `reader.main` escape `READ_FAILURES = (Exception,)` (`reader.py:72`).
- **Impact**: on both surfaces the landing made total, one reachable class of failure still writes a traceback naming the store root, the module path and the interpreter path. The realistic instance on the CLI is an operator's Ctrl-C during a read (`python -m orchestration.web.reader`), and on the page a `print` that fails because stderr was closed (a `| head` pipeline). No payload I could send causes one; I did not deliver a real SIGINT (see (e)).
- **Closes when**: `serve()` (or `server.main`) and `reader.main` catch `BaseException` and print exactly one masked line with exit 1; `handle_error`'s body is itself wrapped so its failure cannot chain; and three items assert it — one planting a `BaseException` in `render_page`, one planting a raising `masked`, one driving `python -m orchestration web` in a subprocess with `serve` patched to raise `AssertionError` and asserting exit 1, one `Error: ` line, `"Traceback" not in stderr`, and no local path in either stream.

**ISO-7-02 — `masked()` prints a `WorkflowError`'s text verbatim, and two shipped `WorkflowError`s already format a value (confirms and corrects `RS-39`)**

- **Severity**: Low. **Control**: `R-OG-9` (no local path on the line), `RS-34`'s closure.
- **Evidence**: `reader.py:94-96` — `if isinstance(error, WorkflowError): return str(error)`. Measured (`probe_errorpath.py`): `masked(WorkflowError(r"C:\DEV\AcpGenerator\.acp-orchestrator\state.sqlite3"))` → the path verbatim; `masked(IndexError(<same path>))`, `masked(OSError(<same path>))`, `masked(sqlite3.OperationalError("no such column: kind (SELECT * FROM runs)"))`, `masked(MemoryError("token=abc123"))` → `the console state could not be read (<ClassName>)` in every case. On the **served surface**, with `render_page` patched to raise that `WorkflowError`, the line was `warning C:\DEV\AcpGenerator\.acp-orchestrator\state.sqlite3` and the client still received `503` + `The console state is unavailable.` (fixed body, five headers). `RS-39`'s premise — "that is safe only while those sentences are the module literals in `reader.py` and `gate.py`" — is **already false**: `reader.py:151` raises `WorkflowError(f"Unknown run {run_id}.")` and `:170` `WorkflowError(f"Unknown step {name}.")`.
- **Impact**: a latent forging channel on the log line. Not reachable from a route today — `render_page` calls `store.list_runs()` only and no route takes a run id, step or path — so today's exposure is a future one: `W2` adds status/transcript reads that will pass store values, and a `WorkflowError` carrying a newline would also break "exactly one line".
- **Closes when**: `masked` becomes total (class name for every class) with the refusals carried by a distinct type whose text a check pins to the module literals; **or** a check asserts `"\n" not in str(error)` and a scan asserts no `WorkflowError` in `orchestration/` is raised with an f-string value; plus one item asserting the page's line for a value-carrying `WorkflowError` names neither the root nor `state.sqlite3`.

**ISO-7-03 — the request target reaches stdout unfiltered, and `Origin`-optional `GET` lets a page the operator visits write to that line (confirms `RS-29`, adds the amplification)**

- **Severity**: Low. **Control**: `RS-29`; the log is the operator's audit surface (`R-OG-9`'s neighbourhood).
- **Evidence**: `server.py:216` `print(f"{self.command} {self.path.split('?', 1)[0]} {status}", flush=True)`. Measured (`probe_errorpath.py`), one unauthenticated request `GET /A\x1b[2JB\x08C\x07D HTTP/1.1` with a correct `Host` → stdout `'GET /A\x1b[2JB\x08C\x07D 404\n'` — raw ESC, BS and BEL on the process log. `server.py:198-202` makes `Origin` optional on `GET`/`HEAD`, so a cross-site navigation or subresource is served (measured `403` only when `Origin` is present and foreign); a browser percent-encodes the target (measured `'GET /ok%2010%20runs 404\n'`), a local client does not.
- **Impact**: terminal-escape injection and line forging on the console's audit log by any local process, and printable-text forging by any page the operator has open. No store data, no code execution, no response to the client.
- **Closes when**: the target is escaped or `%r`-quoted and control bytes are stripped before printing, with one item sending a target carrying `\x1b`, `\x08`, `\x00` and asserting no byte `< 0x20` on stdout, and a second asserting an unknown route's target is not echoed at all.

**ISO-7-04 — the loopback-only property is not enforced at the socket, and a second bind is accepted (confirms `RS-28`)**

- **Severity**: Low. **Control**: `D-34` ("a second bind refuses"); `R-OG-4.2` (the bind address is a module literal).
- **Evidence**: `server.py:272` is the only enforcement — `ConsoleServer((gate.HOST_ADDRESS, port), ConsoleHandler)`; `build_server` never inspects `server.server_address`. Measured (`probe_errorpath.py`): `server.ConsoleServer(("0.0.0.0", 0), server.ConsoleHandler)` → `bound ('0.0.0.0', 53559)`; a second `ConsoleServer` on an already-bound loopback port → **`SUCCEEDED (SO_REUSEADDR admits it)`**. The environment limb of the same control *is* held: `probe_cli_env.py` measured `ORCHESTRATOR_GUI_BIND=0.0.0.0` and `=localhost` → `Error: ORCHESTRATOR_GUI_BIND admits the loopback authority only.` (exit 1, one line, no value echoed, no banner, so no socket).
- **Impact**: the class accepts any address it is given, and a port already held by another listener is not detected; a future caller of `ConsoleServer` inherits a non-loopback bind silently. Today's served exposure is nil because the only call site passes the literal.
- **Closes when**: `build_server` refuses a post-bind address that is not `ipaddress.ip_address(...).is_loopback`, `ConsoleServer` sets `allow_reuse_address = False`, and two items assert the refusal and the second-bind refusal with a live positive control.

**ISO-7-05 — `render_page` substitutes placeholders *into* already-inserted row content**

- **Severity**: Info. **Control**: `R-OG-4.6`'s escape-the-page discipline (not defeated, but the seam is one field away from defeat).
- **Evidence**: `server.py:135-140` — `.replace("{{ROWS}}", …)` runs **before** `.replace("{{AUTHORITY}}", …)` and `.replace("{{VERDICT}}", …)`. Measured (`probe_envelope.py`, run seeded then `UPDATE runs SET id='{{AUTHORITY}}', kind='{{VERDICT}}'`): the row rendered `<tr><td>127.0.0.1:4321</td><td>DEGRADED</td>…`, and `"{{AUTHORITY}}" in body` → `false`.
- **Impact**: only the two escaped constants can be injected — no attacker-controlled value — so no XSS. It is a data-integrity seam and a trap: the moment a row field is inserted between the `{{ROWS}}` and `{{AUTHORITY}}` substitutions, a store value will be replaced by a constant.
- **Closes when**: the template's placeholders are resolved in one pass against the template only, with an item planting `{{AUTHORITY}}` and `{{VERDICT}}` as a `runs.id`/`runs.kind` and asserting the row shows the escaped id.

**ISO-7-06 — environment limb: `pip` High in range with a fix available, `setuptools` Medium at `last_affected` with no fix and outside the lock, KEV unreadable**

- **Severity**: **Medium** (environment). Proven non-reachability from the served code: `orchestration/web/*.py` imports only `os sqlite3 stat pathlib argparse sys html http.server` + repository modules (`grep -n '^import \|^from ' orchestration/web/*.py`), and `tests/test_web_reader.py:465` passes; neither distribution is imported at runtime by the tier.
- **Evidence**: `pip list --format=freeze` → `pip==26.2.1`, `setuptools==84.2.1`; `grep "==" requirements.lock` → 8 pins, `setuptools` **absent**; NVD `cveId=CVE-2026-133949` (23:10:25Z) "pip prior to v26.2.2 … CVSS 9.3"; NVD `cveId=CVE-2026-145817` (23:10:24Z) "Setuptools **through 84.2.1** … 5.7/4.7"; OSV `https://osv.dev/vulnerability/CVE-2026-145817` (23:12:23Z) "5.7 (Medium) … through 84.2.1"; EPSS (23:10:20Z): `CVE-2026-133949 epss=0.00581`, `CVE-2026-145817 epss=0.00215`.
- **Impact**: the installer and the build backend carry both identifiers; the served tier cannot be reached through them, but the reviewed *environment* is not clean, and an operator's `pip install` still resolves a `pip` with compromised bundled CA material.
- **Closes when**: `python -m pip install -U "pip>=26.2.2"` in `.venv` (an operator/developer act — `RD-35`'s question) and `setuptools` is pinned in `requirements.lock` or risk-accepted in the six fields `RS-11` names with a UTC expiry; plus a first-party KEV read (below).

**ISO-7-07 — `D-42`'s git-side limb is half delivered: the rule exists, the check does not**

- **Severity**: Low (verification gap; the class `D-42` calls "a check that cannot fail").
- **Evidence**: `grep -rn "check-ignore" tests/*.py` → exactly one hit, `tests/test_achat_state.py:603`, covering `.achat-cli/` only. `grep -rn "ls-files" tests/*.py tests/support/*.py` → **no hits**, so the "tracked-file scan for the nine key names and eight shapes" `D-42` promises does not exist. `.acp-orchestrator/` **is** in `.gitignore` and `git ls-files | grep -c acp-orchestrator` → `0`, so the state root is not committed today.
- **Impact**: nothing would redden if a state file, a key or a token were committed under `.acp-orchestrator/`; the nine names (`tests/test_orchestration_redaction.py:146`) have no git-side subject.
- **Closes when**: one item runs `git check-ignore -v .acp-orchestrator/state.sqlite3` with a positive control, and one runs the nine-name/eight-shape scan over `git ls-files` with a planted violation in a temp clone.

**ISO-7-08 — a request carrying two `Host` headers is answered `200`, honouring the first**

- **Severity**: Info. **Control**: `RFC 7230 §5.4` ("MUST respond with 400 … more than one Host"), and `D-32`'s Host discipline.
- **Evidence** (`probe_host_origin.py`, raw sockets): `Host: <authority>` then `Host: evil.example` → **`HTTP/1.0 200 OK`**; the reverse order → `403`. `self.headers.get("Host")` reads the first occurrence (`server.py:196`), and `_dispatch` has no count check.
- **Impact**: no bypass of the authority check as the console consumes it (the first value must still be the authority); the risk is a divergence with any intermediary that reads the last value. Single-user loopback, so exposure is theoretical.
- **Closes when**: `_dispatch` refuses a request whose `get_all("Host")` length is not 1, with an item sending both orders and a single-`Host` positive control.

**Findings I retired, corrected or confirmed silent (no new id)**

| Prior row | Disposition at `d631d01` |
| --- | --- |
| `ISO-5-01` (escaping covered two of six fields) | **Closed**, verified: `server.py:126-140` escapes `runs.id`, `runs.kind`, `phase_label(runs.phase)`, `runs.created`, authority, verdict; measured `_escape('"\'&')` → `&quot;&#x27;&amp;`; `_escape(None)` → `""`; `test_web_server.py:542-620` covers per field with identity and `quote=False` controls. `RS-50`'s wording gap is real and harmless (the whitelist is stricter). |
| `ISO-5-02` (the phase limb) | **Confirmed stronger than escaping**: `views.phase_label("<b>dev</b>")` → `unknown`, `"dev\nSYSTEM"` → `unknown`, `None` → `-`, `"dev"` → `dev` (`probe_envelope.py`). |
| `ISO-5-03` / `ISO-5-04`, `RS-42`…`RS-48` | Re-read; `RS-42`'s wrong-cause line and `RS-47`'s status-less `403` are **re-measured** here (`http09_no_version` → `Forbidden.`, 10 bytes, no header, `csp: false`); keep their owners. |
| `RS-26` (library classes carry no headers) | **Confirmed, re-measured**: `TRACE /` → `501`, `FROB /` → `501`, `HTTP/9.9` → `505`, 70 KB target → `414`, each with `csp: false`; the tier's own `431` (`60` headers) **does** carry the five. |
| `RS-33` (the MCP mirrors still write) | **Confirmed**: `orchestration/mcp.py:168,240` call `status_lines` with no `recover` argument, so `recover=True` is the default. `D-35`'s "the four mirrors pass `recover=False` literally" is **not** delivered at this commit. |
| `RS-38` (`mode=ro` unasserted) | **Confirmed**: no web item asserts the URI; only `test_web_reader.py:147` asserts `PRAGMA query_only = 1`. I measured the behaviour instead: `CREATE TABLE x (a)` → `OperationalError: attempt to write a readonly database`, `journal_mode` = `delete`. |
| `RS-30` (`serve()` unexercised) | **Confirmed**: every `StartupTests` item patches `server.serve`; the banner item composes `BANNER_SECOND.format(...)` by hand (`test_web_server.py:743`). I exercised the real `serve()` under a timeout and saw both banners plus the `DEGRADED` warning line — my measurement, not the suite's. |
| `RS-36` / `RS-48` (KEV) | **Confirmed open** at a later timestamp, with a new data point: two third-party mirrors **disagree** about `CVE-2026-145817`'s exploitation status, which is exactly why a first-party read is required. |

#### (c) Vulnerability-intelligence consultation record (2026-12-07, UTC)

Dependency set in scope, enumerated from `requirements.txt`, `requirements.lock` (8 pins), `requirements-db.lock` (5 pins, out of this diff — no Oracle path, `RD-01`) and `pip list --format=freeze`: **runtime** `ruamel.yaml==0.19.1`; **test** `pytest==9.2.0`, `colorama==0.4.6`, `iniconfig==2.3.1`, `packaging==26.4`, `pluggy==1.7.0`, `Pygments==2.21.0`; **installer/build** `pip==26.2.1`, `setuptools==84.2.1` (not in the lock); **interpreter** CPython 3.14.10 / `sqlite3` 3.50.4. No project name, identifier or internal data was sent: requests carry package names, versions and CVE identifiers only.

| # | Source, URL | UTC | Result |
| --- | --- | --- | --- |
| 1 | NVD API 2.0, `https://services.nvd.nist.gov/rest/json/cves/2.0?keywordSearch=…` per package | 23:09:19Z–23:10:12Z | `pytest` 8 hits (incl. `CVE-2025-71176`, "through 9.0.2" → 9.2.0 **not affected**); `ruamel.yaml` 1 (`CVE-2019-20478`, "through 0.16.7" → 0.19.1 **not affected**); `setuptools` 6; `packaging` 6; `Pygments` 6; `pluggy` 2 (*Actual*/Pluggy.ai — **false positives**); `colorama` 0; `iniconfig` 0; `CPython 3.14` 0. `pip` query returned 61 and was **truncated** by the connector at 6 ids — evidence gap, compensated by rows 2/4/6. |
| 2 | NVD per-CVE, `…?cveId=<id>` | 23:10:24Z–23:10:55Z, 23:12:40Z–23:12:41Z | `CVE-2026-145817` setuptools **≤84.2.1**, 5.7; `CVE-2026-133949` pip **<26.2.2**, **9.3**; `CVE-2026-4539` Pygments **≤2.19.2** → 2.21.0 **not affected**; `CVE-2026-27584`, `CVE-2026-46700` = *Actual* (node.js) and `CVE-2026-27614` = Bugsink — **not in scope**; `CVE-2019-20478` ruamel.yaml through 0.16.7 → **not affected**; `CVE-2020-29396` (Odoo) and `CVE-2021-32052` (Django) are the CPython 3.14.10 CPE matches and are **third-party false positives**. `CVE-2026-40610`, `CVE-2026-136440` returned truncated/empty bodies — **evidence gap**. |
| 3 | NVD per-version CPE, `virtualMatchString=cpe:2.3:a:sqlite:sqlite:3.50.4` and `…:python:python:3.14.10` | 23:11:17Z, 23:12:34Z | SQLite **15** matches (RS-48 recorded 14; response truncated at 8 ids, rest unread); CPython **2**, both third-party (row 2). |
| 4 | OSV, `https://osv.dev/vulnerability/<id>` (`PYSEC-2026-1845`, `CVE-2026-133949`, `CVE-2026-145817`) | 23:12:17Z–23:12:23Z | `PYSEC-2026-1845` = `CVE-2025-71176` + `GHSA-6w46-j5rx-g56g`, 6.8, affected "through 9.0.2", fixed 9.0.3 → pytest 9.2.0 **not affected**; pip and setuptools records confirm rows 1/2. **Gap**: `https://api.osv.dev/v1/query/*` refused and `https://osv.dev/list` renders client-side, so OSV was read per vulnerability, not per package. |
| 5 | GitHub Security Advisories, `https://github.com/advisories?query=<pkg>` | 23:11:39Z–23:12:00Z, 23:11:33Z | Server-rendered counts and entries read: `pytest` 39, `pip` 396, `ruamel.yaml` 2, `Pygments` 9, `packaging` 98, `pluggy` 3, `iniconfig` 0, `colorama` 0, `cpython` 225 (ecosystem totals, not version-filtered). `?query=CVE-2026-145817` → "**1 advisory** … Setuptools through 84.2.1 … **Moderate** — **Unreviewed**", agreeing with NVD. **Gap**: `api.github.com/advisories` refused (403). |
| 6 | EPSS, `https://api.first.org/data/v1/epss?cve=…` (17 ids, then 8 sqlite ids) | 23:10:20Z, 23:12:35Z | Every in-scope score **< 0.07**: `CVE-2026-133949` 0.00581 (0.58 %), `CVE-2026-145817` 0.00215, `CVE-2019-20478` 0.0689 (highest, not applicable), sqlite sample max 0.02143. No high-EPSS item in range. |
| 7 | CISA KEV, `https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json`, `…/csv/known_exploited_vulnerabilities.csv`, `https://www.cisa.gov/known-exploited-vulnerabilities-catalog` | 23:09:29Z, 23:10:48Z, 23:10:49Z | **All three refused** by the connector, as `RS-36`/`RS-48` recorded on earlier attempts. Search level only (23:12:07Z–23:12:10Z): the catalogue is live (a result names `Date Added: 2026-12-04` and November alerts) but **no in-scope identifier is named in any KEV entry** I could read, and two third-party mirrors **conflict** on `CVE-2026-145817` ("Not known to be exploited" vs "Exploited in the wild: CISA KEV lists it…"). **No first-party read; the gap stands; no "no KEV entry in scope" claim is made.** |
| 8 | Vendor — `https://sqlite.org/cves.html` | 23:10:52Z, 23:11:09Z | Readable, **truncated at 32 793 bytes** (reproduces `RS-48`'s figure exactly); 35 CVE ids visible; the page's version table is past the truncation point, so no range mapping for 3.50.4 from this source. |
| 9 | Vendor — `https://www.python.org/news/security/` | 23:10:50Z | **Refused.** CPython coverage rests on rows 2/3 (no CPython vulnerability for 3.14.10). Oracle/MSRC/Node.js advisory pages: not consulted — no Oracle connection (`RD-01`), no Microsoft or Node component in this diff's closure. |

#### (d) Reservations I would record

| Id | Reservation | Owner | Reopen condition |
| --- | --- | --- | --- |
| `ISO-7-01` | The tier's totality is `Exception`-deep; a `BaseException` in a handler, or a `handle_error` that raises, prints a traceback naming local paths; `orchestration.__main__`'s enumerated tuple does not cover `AssertionError`/`TypeError`/`KeyError` out of `server.main` | `developer` | the commit that adds the `BaseException` guard on both surfaces, with the three items named in (b) |
| `ISO-7-02` | `masked()` prints a `WorkflowError`'s text verbatim; two shipped `WorkflowError`s already format a value | `developer` + `itso` | `W2`, whose status/transcript reads will pass store values into that path, or the total-mask commit |
| `ISO-7-03` | The raw request target reaches stdout; `Origin`-optional `GET` lets a visited page write to it | `developer` | `RS-29`'s log-sanitising commit |
| `ISO-7-04` | Loopback is a call-site literal, not a socket property; a second bind is accepted on this host; a duplicate `Host` is honoured | `architect` + `developer` | the `W6` landing, or any non-loopback publication |
| `ISO-7-05` | `render_page`'s placeholder order injects the two constants into row content | `developer` | the `W2` page revision |
| `ISO-7-06` | `pip` 26.2.1 in a 9.3 High's range (fix 26.2.2); `setuptools` 84.2.1 `last_affected`, no fix, absent from `requirements.lock`; KEV unread | `itso` + `developer` | the venv upgrade `RD-35` asks about, or `RS-11`'s six-field acceptance with a UTC expiry; a first-party KEV read for the in-scope ids |
| `ISO-7-07` | `D-42`'s git-side limb: rule without check | `tester` + `itso` | the `W10` guard commit |
| `ISO-7-08` | Two `Host` headers answered `200` | `developer` | `RS-26`'s `send_error`-routing commit, which can carry the count check |

Rows I did **not** re-derive and that stay as the carrier has them: `RS-01`…`RS-38`, `RS-39`…`RS-41`, `RS-42`…`RS-51` (I confirmed `RS-26`, `RS-28`, `RS-29`, `RS-30`, `RS-33`, `RS-38`, `RS-42`, `RS-47`, `RS-36`/`RS-48`, and corrected `RS-39`'s premise). `RS-14` stands: `WITHHELD` at the authority blob.

#### (e) What I did not verify

1. **A real SIGINT to a running reader or page** — the Ctrl-C instance of `ISO-7-01` is reasoned from the code plus a planted `KeyboardInterrupt`, not delivered: this host gives `os.kill`/`GenerateConsoleCtrlEvent` no reliable delivery (`RS-03`, `BLK-SIGTERM`).
2. **A broken-stderr pipe end to end** — the second instance of `ISO-7-01` (a failing `print`) is shown by planting a raising `masked`, not by closing the process's stderr from outside.
3. **`allow_reuse_address` semantics on a non-Windows host** — `ISO-7-04`'s second-bind result is measured here only.
4. **Rendered behaviour of the page** — no browser, no CSS/`aria` rendering, no CSP enforcement observed (no script is served yet, so `script-src 'self'` was not exercised as a control).
5. **The `AF_UNIX` channel and the write service** — not in this landing (`RS-16`, `RS-17`).
6. **Mutation testing at scale** — `mutmut` is not installed in `.venv`; falsifiability rests on the in-item plants the suite carries plus the plants I ran by hand. My experiments are scripts under `C:/tmp/itso7`, outside the repository; nothing was written, staged or committed inside `C:\DEV\AcpGenerator`, and the live `.acp-orchestrator` was never opened (every root was `seeder.seed`-ed under `C:/tmp/itso7/roots`).
7. **The truncated evidence**: `CVE-2026-40610` and `CVE-2026-136440` bodies, the remaining 7 of SQLite's 15 NVD matches, the 61-hit pip search, and `sqlite.org/cves.html` past 32 793 bytes. `packaging` 26.4's six NVD hits were enumerated but their version ranges were **not** mapped — an unclosed limb of the dependency register.
8. **`orchestration/web/models.py`** — absent; if the assignment meant a different module, its security review is not in this report.
9. **`W2`…`W11`, `T2a-2`, `T2b-2`, `T3`** — not landed (`RS-20`); nothing here speaks for them.

**Re-measured for this report, same interpreter and cwd the plan fixes**: `.venv/Scripts/python.exe -B -m unittest test_web_gate test_web_reader test_web_server test_orchestration_module_manifest` → `Ran 77 tests, OK` (8.054 s); the eleven guard modules → `Ran 232 tests, OK`, exit 0 (49.545 s); CPython `3.14.10`, `sqlite3` `3.50.4`, skip set ∅. Counts agree with the carrier's `f14f4d9` row (`77`/`232`); only wall-clock differs. No gate is green and nothing here claims one.
