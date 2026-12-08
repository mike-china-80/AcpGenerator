# Review of run b4123a8825d5 — eighth round

Step `review`, phase `dev`. Reviewed commit **`c9c3c39`** on
`task/orchestrator-gui-v2.4.0`, the implement step that closed the five defects of the
seventh review. Worktree clean before and after every measurement; every figure below is
this round's, measured on the project driver (CPython 3.14.10, `sqlite3` 3.50.4,
`os.name == "nt"`). Scratch: `build/review8/` (untracked).

Plan of record: [`run-b4123a8825d5-plan.md`](run-b4123a8825d5-plan.md), revision 2.
Seventh review: [`run-b4123a8825d5-review-7.md`](run-b4123a8825d5-review-7.md) (`fail` at
`3fc3fd9`). Register:
[`../tasks/run-b4123a8825d5-decisions.md`](../tasks/run-b4123a8825d5-decisions.md).
Request: [`spec/orchestrator_gui.md`](../../spec/orchestrator_gui.md).

## 1. Verdicts

| Role | Verdict | Basis |
| --- | --- | --- |
| `tester` (independent session) | **pass-with-findings** | all five closures reproduce on its own fixtures, `RG-37` with a plant of its own making and with the override deleted from the class; suite green twice at 1995 items, guard set 197 with no skip line, eight modules 316, no assertion relaxed; two rows returned (`T-1` Low, `T-2` Info) and `RS-184` re-reproduced, none of them an increment |
| `itso` (independent session) | **fail-at-this-commit**; release verdict **`WITHHELD`** (`RS-14`, re-issued at the unchanged authority blob) | no control weakened by `68652a9`/`c9c3c39`, and 24 of 25 answer shapes hold totality; one request-line shape still answers **no status line and none of the five headers**, and it now answers **twice** (`S-1`, Low) |
| Project Lead (this record) | **fail** | two defects (`RG-39`, `RG-40`), both fixable by the implement step; four reservations opened (`RS-195`…`RS-198`) and one reopened by measurement (`RS-184`). No increment is at stake: all eight `W0`…`W7` criteria are green |

**What changed since the seventh review.** All five rows are closed as stated, and this
round closed one of them by changing code rather than a sentence: `RG-37`'s version-less
and `HTTP/0.9` request lines now answer `400` with the five headers, the fixed masked body
and one sanitised access line, where they answered the bare `Forbidden.` body. `RG-34`,
`RG-35`, `RG-36` and `RG-38` are sentence-level closings and all four are levelled with
the code — the `466` / `423`-byte figures `RG-35` promised reproduce at `STALL_PAUSE`.

What the round did not do is run its new guard against the shapes the library answers
*after* the version is known. `ConsoleHandler.parse_request` normalises the version
**after** `super().parse_request()` returns, so a status the base class already wrote
cannot be reached by it — and the guard then fires on a path that has already answered.
A `GET / HTTP/0.9` line whose header block the library refuses (`101` headers, or a
65 536-byte header line) therefore writes the library's headered-less `431` body *and*
a complete `400`: two responses for one request, and the totality sentence the round
narrowed is still false for that shape (`RG-39`). The same guard, measured on
CPython 3.11.16, doubles the answer on four further shapes where that interpreter leaves
`request_version` at the default before its own `send_error` — the same root cause, the
same one-line fix.

Phase `dev`, so nothing here stops the step (`agents/team_lead.md` rule 10); no question
goes to the operator, and every open item is either a defect the implement step can fix
or a reservation with an owner and a reopen condition. A defect implement can fix still
fails the review, and both can.

## 2. What was executed

| # | Command or fixture | Observed |
| --- | --- | --- |
| 1 | full discover, project driver, `-m unittest discover -s . -p 'test_*.py'` | `Ran 1995 tests in 176.638s`, `OK (skipped=11)`, exit 0 — floor 1860 met |
| 2 | twelve-module guard set of plan §10.1.1, one run | `Ran 197 tests in 90.919s`, `OK`, **no skip line** |
| 3 | the eight verification modules, item counts read from the loader | `test_web_routes` 24, `test_web_read_api` 44, `test_web_pages` 30, `test_web_hygiene` 40, `test_web_profiles` 24, `test_web_providers` 29, `test_web_service` 74, `test_web_security` **51** = **316** |
| 4 | the round's item arithmetic | `git diff 3fc3fd9..HEAD -- tests/`: **1 added** `def test_`, **0 removed** → `1994 + 1 = 1995`, matching run 1 |
| 5 | `RG-35`'s figures, measured through the items' own `stalled()` helper and `STALL_PAUSE` (`build/review8/probe_stall.py`) | `Ran 2 … OK`; rotate shape `(1.2 s, 400, 466 bytes)` and its planted run `(1.2 s, 0, 0)`; refused route `(1.2 s, 403, 423 bytes)` |
| 6 | `RG-34`'s red-first line | with `STALL_PAUSE = 1.9` both items fail `0 != 400` / `0 != 403` **and** the message names the pause; green at 1.2 s |
| 7 | `RG-38`'s sweep | `grep -rn "1\.75" orchestration/ tests/` → one hit, `server.py:155`, the corrected `1.75-1.79 s` band |
| 8 | `RG-36` | register `RD-163` reads `R-OG-4.13` with the renumber stated inline |
| 9 | `RG-35`'s two note rows | §4 rows 122 / 126 / 127 name `STALL_PAUSE` (`1.2 s`); the surviving `1.5 s` is labelled as the fifth-review round's own pause |
| 10 | header totality, 10 request-line shapes, raw socket (`build/review8/probe_rg37.py`) | `GET /`, `GET / HTTP/0.9`, `POST … HTTP/0.9`, empty line, `HEAD /`, `TRACE`, `HTTP/9.9`, `HTTP/2.0`, `FOO/1.1` each answer **one** status line with the five headers and no `Server:` — **except** the shape of `RG-39` |
| 11 | the same shapes with the library's own `parse_request` planted back (`probe_pre.py`) | pre-fix: `GET /` and `HTTP/0.9` answer `Forbidden.`, ten bytes, no status line, no header |
| 12 | the shape `RG-39` names, on this driver (`probe_headers09.py`) | `GET / HTTP/0.9` + 101 headers → **475 bytes**: 30-byte bare body, then a complete `400`; **two** access lines `GET - 431`, `GET - 400`. Same at a 65 536-byte header line. The `HTTP/1.1` control answers one `431` |
| 13 | the same shape pre-fix (`probe_headers09_pre.py`) | 30 bytes, one access line `GET - 431` |
| 14 | the same handler on CPython 3.11.16 (`probe_pre.py`, `probe_bytes.py`) | `HTTP/9.9`, `HTTP/2.0`, `FOO/1.1` and a two-word non-`GET` line each answer **twice** (two access lines; the stream opens with the library's bare body) where pre-fix they answered once; `GET /` and `GET / HTTP/0.9` are fixed on both interpreters |
| 15 | `--root <absent>` | exit 1, one `Error: The console state is absent (UNMEASURED); refusing to serve it.` on stderr, nothing created |
| 16 | static rows | `docker` under `tests/` + `orchestration/web/` → 0; every `HTTPConnection(` in `tests/` is loopback; `PENDING = frozenset()`, 23 declared modules on disk; `git rev-list --merges main..HEAD` → 0; `git tag --points-at HEAD` → 0 |
| 17 | blobs | working spec `f760bde…`/626 lines and the authority unchanged; the branch's only `spec/` commit is `d03f26a`; no re-pin owed |

## 3. The seventh review's five rows

| Row | Status at `c9c3c39` | Evidence |
| --- | --- | --- |
| `RG-34` — the `STALL_PAUSE` comment claimed a miss would not read as `0 != 400` | **closed**, one residual wording gap carried as `RG-40` | comment states that a miss still reads as the status the answer did not get; both items redden at a 1.9 s plant with the pause named in the message (rows 6) |
| `RG-35` — note §4 stated two pauses for the same items | **closed** | rows 5 and 9: the rows name the constant and their figures reproduce |
| `RG-36` — `RD-163` named the amendment by a retired id | **closed** | row 8 |
| `RG-37` — totality false for a version-less / `HTTP/0.9` line | **partially closed**: closed for the three shapes the round tested, **open** for the header-refusal limb of the same line, where the round also introduces a second answer | rows 10–14, `RG-39` |
| `RG-38` — `server.py` kept the `1.75 × the budget` figure | **closed** | row 7 |

## 4. Defects returned

### `RG-39` — Medium. One request line answers twice, and the totality claim is still false for that shape.

The new guard asks whether `request_version` is `HTTP/0.9` **after**
`super().parse_request()` has returned. On the paths where the base class has already
written a response and left the version at the default, the guard therefore answers a
second time — and its normalisation cannot reach the first response at all.

Reachable **on the project driver**, with `GET / HTTP/0.9` followed by a header block the
library refuses (its cap of `100` headers, or a header line over `65 536` bytes):

```
The request could not be read.HTTP/1.0 400 Bad Request\r\n Date: … Content-Security-Policy …
```

- 475 bytes: a **30-byte bare body** — no status line, none of the five headers — and then
  a complete `400` with all five.
- **Two** access lines for one request: `GET - 431`, `GET - 400`.
- Pre-fix the same shape answered 30 bytes with one access line (row 13), so the round did
  not remove the bare answer and did add a second one.

The same guard, measured on CPython 3.11.16 (row 14), doubles the answer on
`HTTP/9.9`, `HTTP/2.0`, `FOO/1.1` and a two-word non-`GET` line, where that interpreter's
`parse_request` assigns `request_version` *after* its own `send_error` branches; on
3.14 the assignment precedes them, which is the only reason the driver is clean for those
four shapes. `pyproject.toml` declares `requires-python = ">=3.11"`. Both limbs are one
root cause and one fix.

**Why it is a defect and not a reservation.** `R-A-51`/`R-OG-4.15`, `CHANGELOG.md`'s
narrowed sentence, the `server.py` module docstring and note §4 row 100 all claim totality,
and the shape is reachable on the gate driver with a request the tier itself refuses.
A response with no status line is also a wire-format anomaly: with any intermediary in
front of the port, two answers to one request is a desync shape.

**Fix.** Gate on the parse result, so the guard never fires on a path that has already
answered: `if parsed and self.request_version == "HTTP/0.9":`, keeping
`return parsed` for the accepted path — or normalise at the top of
`ConsoleHandler.send_error` so no status the library decides is ever headered-less, and
keep the refusal limb. One item beside the existing one, asserting **exactly one** status
line for a `0.9` line carrying 101 headers and for a 65 536-byte header line, with the
library's `parse_request` as its plant; then `CHANGELOG.md`, the module docstring and
note row 100 can keep their totality claim. The normative wording is `RS-195`'s, and it
must reach the next `spec/` write: `RD-177`'s recorded `R-OG-4.15` text is itself false
for this shape.

### `RG-40` — Low. The stall items' failure message explains one miss mode and would misname the other.

Both items now fail with "…: the pause landed **outside** the close allowance, it is not
`RG-24` returning". A reset miss is one way to lose the answer; the other is a tail that
lands *inside* the one-second budget, which the tester measured as `200 != 400` at pauses
of 1.00 / 0.90 / 0.60 s (row 5's fixture, `STALL_PAUSE` lowered). At the shipped 1.2 s the
second mode needs the serving thread to start its budget late under load, so it is
unlikely rather than impossible — but the message would then name the wrong cause, which
is a narrower version of `RG-34`. **Fix:** branch on `status == 0` before claiming the
allowance, or name both modes in the one sentence.

## 5. Reservations

Opened here (owner and reopen condition in the register, §2.25):

| # | Subject |
| --- | --- |
| `RS-195` | `RG-39`: a request line the library refuses after the version is read answers twice, the first answer headered-less; the totality claim rests on a stdlib ordering the code does not check (`developer`) |
| `RS-196` | a captured load-red in the security-side module set: 1 of 4 runs `FAILED (failures=1, errors=3)` at `fixtures.snapshot` → `sqlite3.OperationalError`; 3 of 3 reruns green; `RS-184`'s class (`tester` + `developer`) |
| `RS-197` | CISA KEV unreachable from this session, third round; the KEV limb of `RS-187` stays open while its **EPSS limb is now closed** (`0.0047`, percentile 42.3, dated 2026-12-08) (`itso`) |
| `RS-198` | NVD/OSV/GHSA enumeration is bounded from here: multi-record NVD JSON truncates, GHSA listings are client-rendered, OSV refuses its query endpoint; the SQLite/CPython sets rest on `RS-185`/`RS-186` plus keyword totals (42 / 358 / 53) (`itso`) |

Reopened or moved by measurement:

- `RS-184` — its reopen condition ("the next red run naming that item") is **met**: the
  tester measured 2 of 9 whole-module `test_web_security` runs red and 4 of 15 instrumented
  class runs red, all at `fixtures.snapshot`, with both `TemporaryDirectory.cleanup()` and
  its finalizer traced and never fired, so the mechanism is a transient stat/open refusal
  and not a deletion. `tests/support/web_fixtures.py` is untouched by these commits, so it
  is not a defect of the round.
- `RS-193` — its unstated lower margin is now **measured**: the `400` shape answers `200`
  at 1.00 / 0.90 / 0.60 s and `400` at 1.20 s, so `STALL_PAUSE = 1.2` sits ≤0.20 s above
  the tail-inside-the-budget boundary and 0.55–0.60 s below the close boundary.
- `RS-14` — re-issued `WITHHELD` at the unchanged authority blob; nothing in `dev`.

## 6. Increments

All eight are green and none is at stake in this round: `W0` 24, `W1` 44 with `PENDING`
empty and 23 declared modules on disk, `W2` 30 + 40, `W3` 24, `W4` 29 with the five
refusal rows in clause order, `W5` 74 (`RS-72`'s in-process limit stands), `W6` **51** —
whose header-totality limb is met for 24 of the 25 shapes measured and is what `RG-39`
returns — and `W7` the three documentation predicates of the guard set. Coverage stays
55 behavioural + 5 refusal-rendered + 3 deferred of 63 (`RS-88`); no clause moves bucket.

## 7. What this review does not claim

One full discover and one guard-set run of its own, both green; the probes above run
in-process against synthetic roots in the system temp directory. No browser, rendered
pixel, contrast measurement, focus traversal or assistive-technology pass
(`BLK-WEB-RENDER`, `RS-04`); no real `AF_UNIX` bind (`RS-72`), so the three mutating rows
answer `503` live; no `0600`/`0700` evidence (`RS-02`); no container (`RS-01`); no live
Ollama reachability (`RS-86`); no security clearance — the release verdict stays
`WITHHELD` (`RS-14`) with the KEV source unanswered (`RS-197`). The CPython 3.11.16
measurement of row 14 is a portability probe of the same handler, not a gate run: the
gate is defined on the project driver and `WSL is not evidence` (plan §10.1). The live
`.acp-orchestrator/` was never opened; only `127.0.0.1` was contacted; no Oracle
connection, no credential, no `docker`.

## 8. Contributions for the task-note owner

Markdown for the `documentalist` to fold into
[`../tasks/orchestrator-gui-v2.4.0.md`](../tasks/orchestrator-gui-v2.4.0.md) once the
implement step closes `RG-39` and `RG-40`. The figures are this review's and the two
independent sessions'.

**Verification, eighth review (commit `c9c3c39`).**

| Check | Result |
| --- | --- |
| full discover, project driver | `Ran 1995 tests`, `OK (skipped=11)`, exit 0 — 176.638 s here; 176.878 s and 175.541 s in the tester's session; 175.344 s in the ITSO's; floor 1860 met every time |
| twelve-module guard set | `Ran 197 tests`, `OK`, no skip line (90.919 s here, 87.565 s in the tester's session) |
| the eight verification modules | 24 / 44 / 30 / 40 / 24 / 29 / 74 / **51** = **316** |
| the round's items | **1 added, 0 removed**, 3 assertions replaced (two stall equality assertions gained a message, one new item); `1994 + 1 = 1995` |
| skip census | 11 = 6 PTY + 5 Windows-interpreter, all inside `test_achat_*`; no skip site added |
| blobs | working spec and authority unchanged; no re-pin owed; the only `spec/` commit on the branch is `d03f26a` |
| the seventh review's five rows | `RG-34`, `RG-35`, `RG-36`, `RG-38` **closed**; `RG-37` **partially closed** — closed for its three named shapes, open for the header-refusal limb (`RG-39`) |
| `RG-37`, the three named shapes | `GET /`, `GET / HTTP/0.9` and `POST … HTTP/0.9` each answer **one** `HTTP/1.0 400 Bad Request` with all five headers and no `Server:`; with the library's `parse_request` planted back, ten bytes and none of the five |
| `RG-37` residual (`RG-39`) | `GET / HTTP/0.9` + 101 headers (or a 65 536-byte header line) → a 30-byte bare body **then** a complete `400`: 475 bytes, **two responses for one request**, access lines `GET - 431` and `GET - 400`; pre-fix the same shape answered 30 bytes with one access line |
| the same guard on CPython 3.11.16 (`RG-39`'s second limb) | `HTTP/9.9`, `HTTP/2.0`, `FOO/1.1` and a two-word non-`GET` line each answer **twice**; the 3.14 driver is clean for those four because its `parse_request` assigns the version before those branches; `pyproject.toml` declares `>=3.11` |
| close-allowance boundary | kept to 1.75 s, lost from 1.80 s on both mutating shapes; `400` + **466** bytes and `403` + **423** bytes at 1.20 s, reproduced here through the items' own helper |
| lower boundary (new) | the `400` shape answers `200` at 1.00 / 0.90 / 0.60 s, so `STALL_PAUSE = 1.2` has ≤0.20 s of lower margin (`RS-193`, `RG-40`) |
| `RG-34` / `RG-38` | a 1.9 s plant reddens both stall items with the pause in the message; the only `1.75` left under `orchestration/` or `tests/` is the corrected `1.75-1.79 s` band |
| `RG-36` | `RD-163` names `R-OG-4.13` with the renumber inline |
| scope | no merge, no tag, no version branch, no `spec/` or `old_spec/` write; `PENDING` empty, 23 declared modules on disk; `--root <absent>` → exit 1, one `Error: ` line, nothing created |
| security-side rows | no control weakened: one masked `send_error` path, the five headers on 24 of 25 shapes, `close_connection` set on the refusal, no pipelined follow-up parsed, one access line per request except the `RG-39` shape, store digest and `audit` count identical across the crawl, three mutating rows `503` |
| advisories consulted | `CVE-2026-119170` (High 8.2, only `3.14.10`, FIPS-gated; `_hashlib.get_fips_mode() == 0` measured, so not exploitable here), EPSS **0.0047 / p42.3**, GHSA High/Unreviewed, the eight current CPython advisories assessed as unreachable from this surface, Oracle CPU and MSRC reached and inapplicable. **Gaps:** CISA KEV refused (`RS-197`), OSV query endpoint refused, GHSA package listings client-rendered, NVD enumeration truncated (`RS-198`) |
