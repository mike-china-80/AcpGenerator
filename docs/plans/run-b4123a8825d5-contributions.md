# Contributions for the carriers — implement step, sixth-review fixes

Step `implement`, phase `dev`, branch `task/orchestrator-gui-v2.4.0`. This file is the
input the `documentalist` folds into
[`../tasks/orchestrator-gui-v2.4.0.md`](../tasks/orchestrator-gui-v2.4.0.md) and
[`../releases/v2.4.0.md`](../releases/v2.4.0.md), and into `CHANGELOG.md`. Every figure
below was measured in this step at the commit this file lands with; none is a
prediction.

Round in one line: the sixth review's six defects (`RG-27`…`RG-32`) and one
informational row (`RG-33`) are **closed**, with the decisions `RD-170`…`RD-176` and the
reservation `RS-190`/`RS-191` recorded in
[`../tasks/run-b4123a8825d5-decisions.md`](../tasks/run-b4123a8825d5-decisions.md).
No increment moves, no clause changes bucket, and coverage stays 55 + 5 + 3 of 63.

## A. For `docs/tasks/orchestrator-gui-v2.4.0.md`

### A.1 §4, "Verification results" — replace two rows, add four

Replace the full-discover row:

| Check | Result |
| --- | --- |
| Project driver, full discover | `Ran 1994 tests`, `OK (skipped=11)`, exit 0 at this commit (169.7 s; second run in the annex of §16), after two runs at this count before the sixth-review fixes; floor 1860 met on every one (`RD-80`, `RS-143`, `RS-159`, `RS-182`) |

Replace the row that counts the fifth-review round's items (currently "the four new
items of the fifth-review round included"): the count is **five** — four in
`test_web_security` and one in `test_web_gate` — with one item renamed (`RG-33`,
`RD-175`).

Add these four rows after the existing "A mutating `POST` whose body stalls past the
budget" row:

| Check | Result |
| --- | --- |
| The three sidecar causes at the write service (`RG-28`) | one sentence per sidecar, not one for all three: `state_refusal` answers "…carries a hot journal" for `-journal`, "…an abandoned write-ahead log" for `-wal` and "…a residual wal-index" for `-shm`, the same causes and noun phrases the gate and the opener name; with `bridge.REFUSAL_CAUSES` emptied the tier answers "…cannot be read as a console store" again and `test_web_security.TierAgreementTests.test_all_three_tiers_name_a_lone_wal_index_and_not_a_hot_journal` reddens on `service != REFUSAL_STALE_WAL_INDEX` (`RD-171`) |
| The per-request worst case (`RS-179`) | four requests that never finish their declared body: the answer is readable at **1.754 / 1.774 / 1.768 / 1.758 s**, so the bound is the budget plus the close allowance (`1.0 + 0.75 s`) and not an exact 1.75 s (`RG-30`, `RD-173`) |
| The post-allowance boundary (`RS-180`) | the same body in two halves answers `400` + 466 readable bytes at **1.2 / 1.6 / 1.7 s** and is lost entirely at **1.8 / 2.0 s** (status `0`, `0` bytes) — the window is the allowance, not the shape of the peer (`RG-31`, `RD-173`) |
| The two stall items' margin (`RG-29`) | both pause `STALL_PAUSE = 1.2` s, 0.55 s inside the 1.75 s allowance where 1.5 s sat 0.25 s inside it, so a miss reddens as the timing it is rather than as `0 != 400` (`RD-172`) |

### A.2 §15's "Two consequences" paragraph — replace it

Replace the paragraph beginning "**Two consequences, stated rather than absorbed.**"
with:

> **Two consequences, stated rather than absorbed.** The close allowance means a request
> holds the single serving thread for the body budget plus the allowance (`1.0 + 0.75 s`;
> measured **1.754–1.774 s** over four never-finished requests, the review's 1.76–1.79 s and
> the ITSO's 1.754–1.788 s), inside `R-OG-4.11`'s twice-the-budget ceiling (`RS-179`).
> And a declared remainder that arrives after both allowances loses its own answer —
> **inside** the allowance it is kept (measured at 1.2, 1.6 and 1.7 s), outside it the
> close resets and the client reads `0` bytes (1.8 s and beyond), whether the peer paused
> or kept sending (`RS-180`).

### A.3 §15's table — three corrections

- The `RG-24` row's "so the answer survives the close" becomes "so the answer survives the
  close **inside the close allowance**" (`RG-31`).
- The `RG-25` row's "(`RD-163`, `R-OG-4.9` amendment)" becomes "(`RD-163`, `R-OG-4.13`
  amendment)" (`RG-32`, `RD-174`).
- The `RG-25` row's "each named by the gate, the opener and the write service" is now true
  as written and stays.

### A.4 §15.1's `RG-25` line — amends to three tiers

Replace "shipped, it answers `stale-wal-index` at the gate and the opener" with "shipped, it
answers `stale-wal-index` at the gate, the opener **and the write service**".

### A.5 A new §16, after §15.1 — the sixth review's six defects and one evidence row

Insert before the Annex:

```markdown
## 16. The sixth review's six defects and one evidence row, and their closure

[`run-b4123a8825d5-review-6.md`](../plans/run-b4123a8825d5-review-6.md) verified the four
fifth-review closures on measurement and returned six defects — every one a carrier,
docstring, register or test-robustness row — plus one informational row. All seven are
closed in this commit: the decisions are `RD-170`…`RD-176`, and `RS-190`/`RS-191` are opened
in the register's §2.22 while `RS-179` and `RS-180` are amended to what was measured. No
increment is at stake and no behaviour on the five reviews' closures is wrong.

| Finding | What the review returned | What closes it | Where |
| --- | --- | --- | --- |
| `RG-27` — `body_expired` is written three times and read nowhere, while its comment says two callers read it | the drain's second phase reacts to `remaining > 0` and the body reader to `len(raw) < length`, so the flag was dead state in the function that bounds a peer-controlled resource, and the `_body_read` docstring carried a second false sentence | the attribute, its comment and both sentences are **deleted**: `hasattr(server.ConsoleHandler, "body_expired")` → `False`, every measurement unchanged, and the 50 `test_web_security` items stay green with the same figures (`RD-170`) | `orchestration/web/server.py` |
| `RG-28` — the write service names no sidecar cause, and five carriers plus one item name say it does | `bridge.state_refusal` mapped every non-absent probe reason to `REFUSAL_NOT_A_STORE` | `bridge.REFUSAL_CAUSES` maps the three sidecar causes to their own sentence, so the tier now says the file the gate and the opener say; the planted collapse reddens the three-tier item, and the two pinned `test_web_service` items moved to the cause they now receive (`RD-171`) | `orchestration/bridge.py`, `tests/test_web_service.py`, `tests/test_web_security.py` |
| `RG-29` — the two stall items sit 0.20–0.25 s inside the allowance and a miss reads as `RG-24` returning | kept at 1.6/1.7 s, lost from 1.8 s, while both items paused 1.5 s | both pause a named `STALL_PAUSE = 1.2` s with the margin stated where the constant is declared (`RD-172`) | `tests/test_web_security.py` |
| `RG-30` — "at most 1.75 × the budget" is exceeded by the carriers' own sample | 1.754–1.788 s measured against a 1.75 s design maximum | every carrier says "the budget plus the close allowance (`1.0 + 0.75 s`; measured 1.754–1.774 s here)", and `RS-179` states the same band (`RD-173`) | note §15, release limitation, `RS-179` |
| `RG-31` — "the answer survives the close" is worded for a peer that keeps sending | a peer that **stops** for 1.8 s and then sends its declared remainder also loses its answer, on the mutating route and on the refused route | the three sentences are conditioned to "inside the close allowance", and `RS-180` is widened to "a remainder that arrives after both allowances, whether the peer paused or kept sending" (`RD-173`) | `CHANGELOG.md`, note §15, release limitation, `RS-180` |
| `RG-32` — the owed amendment is labelled `R-OG-4.9 (amendment)`, an id in force for another subject | `4.9` is the store gate, so a `spec/` write applying the amendment would rewrite that clause or duplicate the id | the amendment is renumbered **`R-OG-4.13`** and the header clause `RS-183` owes moves to **`R-OG-4.14`**, which removes the collision the review's own two rows created (`RD-174`) | register §2.3, `RS-183` |
| `RG-33` — the round's item count is stated one short | 6 added `def test_` less 1 removed is five, `1989 + 5 = 1994` | the note's §4 row says five, four in `test_web_security` and one in `test_web_gate` (`RD-175`) | note §4 |

`RS-183`…`RS-189` stand as the review recorded them; `RS-184` is carried rather than
absorbed (`RD-176`), and `RS-189`'s suite budget is re-measured below.

### 16.1 Red-first lines measured in the sixth-review fix round

| Finding | Line |
| --- | --- |
| `RG-28` | with `bridge.REFUSAL_CAUSES` patched to `{}`, `state_refusal(<lone -shm root>)` answers "The root carries no console state: state.sqlite3 cannot be read as a console store." and the three-tier item reddens on `service != REFUSAL_STALE_WAL_INDEX`; shipped, the same call answers "…carries a residual wal-index" and the gate, the opener and the write service name one cause |
| `RG-27` | no red state by construction — deleting dead state cannot change a measurement, which is the review's own conclusion; the check is `hasattr(server.ConsoleHandler, "body_expired")` → `False` and an unchanged `test_web_security` |
| `RG-29` | the boundary the constant is chosen against, measured here: `400` + 466 bytes at 1.2 / 1.6 / 1.7 s, `0` bytes from 1.8 s on the same fixture |
| `RG-30` | four samples of a never-finished declared body: 1.754 / 1.774 / 1.768 / 1.758 s, against the 1.75 s design maximum the old sentence called an upper bound |
| `RG-31` | the same fixture stopped at 1.8 s: status `0`, `0` bytes — the shape the old sentence attributed to a peer that keeps sending |
```

### A.6 §7 and §10 pointers

Add one line at the end of §7: "`RS-190` and `RS-191` are this step's two new
reservations: the stall items' client-side pause on a loaded box, and the three cause
sentences asserted through `state_refusal` with no `AF_UNIX` bind on this host."

### A.7 The Annex — unchanged at 315

No item is added this round: the eight modules read 24 / 44 / 30 / 40 / 24 / 29 / 74 / 50 =
**315**, and the suite stays at 1994. The guard set is re-measured and stays `Ran 197`,
`OK`, `skipped=0`.

## B. For `docs/releases/v2.4.0.md` and `CHANGELOG.md` — the Documentalist's version inputs

### B.1 "Verification results" — replace two rows, add one

Replace the full-discover row's count-and-time clause with:
"`Ran 1994 tests`, `OK (skipped=11)`, exit 0 at this commit (169.7 s), after two runs at the
same count before the sixth-review fixes; floor 1860 met on every one".

Replace the row "A mutating `POST` whose body stalls past the budget" with:

| Check | Result |
| --- | --- |
| A mutating `POST` whose body stalls past the budget | `400` with its sentence and **nothing forwarded**: the truncated half is no longer substituted by `{}`, the declared remainder is consumed **inside a fixed close allowance** so the answer survives the close, and the plant that restores both pre-fix halves forwards `{"action": "rotate", "confirm": false}` and loses the answer entirely (`RG-24`, `RG-31`) |

Add after the "A root beside a lone non-empty `-shm`" row:

| Check | Result |
| --- | --- |
| The three sidecar causes at the write service | one sentence per file — `hot-journal`, `unfinished-wal`, `stale-wal-index` — so the gate, the read-only opener **and** the write service name the same cause, and a healthy store beside a lone wal-index is never reported as carrying a journal it cannot hold (`RG-25`, `RG-28`) |

### B.2 "Limitations" — replace the drain bullet's second half

Replace "A request therefore holds the single serving thread for at most 1.75 × the budget,
measured 1.47 s for a drip and 1.76–1.78 s for a stalled refusal (`RS-179`), a peer that
keeps sending past both allowances still loses its own answer (`RS-180`), …" with:

> A request therefore holds the single serving thread for the body budget plus the close
> allowance (`1.0 + 0.75 s`; measured **1.754–1.774 s** over four never-finished requests, so
> the design maximum is a floor on the observation and not an upper bound on it) — `RS-179`.
> A declared remainder that arrives **after** both allowances loses its own answer, whether
> the peer paused or kept sending: measured kept at 1.2, 1.6 and 1.7 s and lost from 1.8 s,
> on the mutating route and on the refused route alike (`RS-180`), …

and keep the rest of the bullet (65 536 bytes, `RS-151`, the reopen, `RS-181`) verbatim.

### B.3 `CHANGELOG.md` — two sentences

- In the bullet "The console's inbound-body deadline now bounds a peer that keeps sending,
  and a body it did not read is no longer forwarded": "consumed under a separate fixed close
  allowance so the answer survives the close rather than being lost to a reset" becomes
  "consumed under a separate fixed close allowance so the answer survives the close — kept
  to 1.7 s, lost from 1.8 s — rather than being lost to a reset".
- In the bullet "A residual `-shm` is named for what it is": "at the gate, the read-only
  opener and the write service" is now true as written and stays; no edit.

## C. What the Documentalist must not touch

`spec/`, `old_spec/`, any file under `orchestration/` or `tests/`, the register's `RD-*`/
`RS-*` rows (the Project Lead's carrier), and the two blobs §5 of the register pins. No
conformance word beside a `BLK-*` code, no secret, token value or absolute local path in any
carrier, and the CHANGELOG's `Not in force` notice stays verbatim with its `Read with:`
line.
