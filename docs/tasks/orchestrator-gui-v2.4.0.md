# Task note — orchestrator GUI, release v2.4.0

**Request:** `spec/orchestrator_gui.md` — implement the orchestrator web interface
and release `v2.4.0`. That file is the request and defines the scope.
**Plan of record:** [`docs/plans/run-b4123a8825d5-plan.md`](../plans/run-b4123a8825d5-plan.md),
revision 2, reviewed at
[`run-b4123a8825d5-plan-review.md`](../plans/run-b4123a8825d5-plan-review.md).
**Register of decisions and reservations:**
[`docs/tasks/run-b4123a8825d5-decisions.md`](run-b4123a8825d5-decisions.md).
**Branch:** `task/orchestrator-gui-v2.4.0`. **Phase:** `dev`.

> Read with: [`docs/tasks/orchestrator-gui.md`](orchestrator-gui.md) records the
> earlier planning cycle of the same component, under a different request. It is
> not superseded as a record of that cycle; its §1 pin is stale, and this note
> carries the pins of this one.

## 1. What this cycle delivers

Eight increments, all landed on the task branch in this run (`R-A-55`).

| # | Increment | Commit | State |
| --- | --- | --- | --- |
| `W0` | `views.run_state`, the pattern route table, the sanitised access line, the committed golden | `1ca7bd9` | landed |
| `W1` | `web/views_json.py`, the private connection, the JSON read API | `8ca91b0` | landed |
| `W2` | the three polling documents, `app.js`, the accessibility contract | `447c342` | landed |
| `W3` | the profile surface and the pin banner | `04caed9` | landed |
| `W4` | the provider cards, the Ollama card, the selection rule, the five refusal rows | `013653a` | landed |
| `W5` | `orchestration/bridge.py`, the three additive `state.py` methods | `8835a4a` | landed with `W6` (see §10) |
| `W6` | `web/client.py`, the three mutating rows, the `503` limb, the header totality | `8835a4a` | landed |
| `W7` | this note, the register, the release document, the design artifacts | `e8252ba` | landed |

The designer and ITSO findings on this step are closed in a follow-up commit on
the same branch, without touching the increments: socket timeouts on both ends of
the service, the symlink check ahead of `resolve()`, the audit row as the
injection point, `414`/`501`/`505` measured off the wire, and the document
corrections of §4 and `§6` of the interaction guidelines (`RS-106`…`RS-112`).

## 2. What runs today

```
python -m orchestration web --root <state root> --port 8765     # reads, loopback only
python -m orchestration.bridge serve --root <state root>        # the write service
```

Seven documents are served: `/`, `/runs/{id}`, `/questions`, `/profiles`,
`/profiles/{id}`, `/providers`, `/ollama`. Fourteen read routes and **three**
mutating rows (`POST /api/runs/{id}/control`, `POST /api/transcripts/rotate`,
`POST /api/flows`). One `serve` entry point for the service; there is no
`web --service` dispatch and no `bridge --check` flag (`RD-83`).

A fresh temporary root reports `0777`/`0666`, so every served preview takes
`ORCHESTRATOR_GUI_ALLOW_DEGRADED_STORE=1` (`RD-93`, `DBA-OG-11`).

## 3. Clause coverage, stated per clause

63 live clauses. **55 carry a behavioural assertion**, 5 are verified only as
refusal renderings, 3 are deferred with the container limb. Coverage is never
stated as a percentage and the phrase "63/63" is not used as demonstrated
coverage (`RS-88`).

The eight verification modules are the plan's (`RD-79`):
`test_web_{routes, read_api, pages, profiles, providers, hygiene, service,
security}.py`. `test_web_security.py` lands with `W6` rather than `W5` because
its route-shape assertions cannot be green before the three mutating rows exist;
no test is skipped and no assertion is weakened to make that fit.

## 4. Verification results

| Check | Result |
| --- | --- |
| Project driver, full discover | `Ran 1931 tests`, `OK (skipped=11)`, exit 0 — floor 1860 met (`RD-80`) |
| Skip census | 11 = 6 PTY + 5 Windows-interpreter, all inside `test_achat_*`; the eight new modules carry no skip decorator (`RS-89`) |
| Mode limb | both branches planted at `gate.mode_of`; the mount reads `DEGRADED` and the opt-in admits it (`RD-65`) |
| Read crawl | store digest, transcript digest set, `.lock` name set and `audit` count identical before and after; the paired `recover=True` read creates one `.lock` and moves the digest |
| Mutating rows on this host | all three answer `503`, one sanitised `Error: ` line each, store byte-identical (`RS-72`) |
| Transport seam | one round trip at `socket.socketpair()` and the named refusal on the absence branch, no endpoint byte created on either (`RD-66`) |
| Wedged peer | a service that connects and never answers raises the one unavailability, and the reading loop ends on its own timeout; both proved with the timeout patched to 0.05 s |
| Header totality | `400` (malformed line), `414` (70 000-byte request line), `501` (`TRACE`) and `505` (`HTTP/9.9`) each carry the five headers, `nosniff`, `X-Frame-Options: DENY` and no `Server:` line |
| Authority and working spec | unchanged: `1f721272…5420`, 4572 lines and `efceb487…c49ea`, 626 lines; no re-pin owed |
| `docker` under `tests/` and `orchestration/web/` | zero occurrences |
| Key absence | five read bodies, the stderr stream and the service's reply carry no suffix of four or eight characters of the planted key; the audit row carries an eight-character prefix and no token; the store **does** hold the planted key, because redaction happens at read and not at write (the paired control); none of the nine names is tracked by git |
| Clean tree after the suite | confirmed before each commit |

## 5. What this cycle does not claim

No container, image, healthcheck or `SIGTERM` (`RS-01`, `RS-03`); no Ollama stop;
no live reachability of `127.0.0.1:11434` (`RS-06`, `RS-86`); no usage percentage,
model count or native tool-call probe; no rendered pixel, contrast measurement or
assistive-technology pass (`RS-04`); no `0600`/`0700` evidence (`RS-02`); no live
agent spawn; no real `AF_UNIX` bind (`RS-72`); no security clearance (`RS-14`); no
repo-wide key-name scan beyond the five measured paths (`RS-64`); no rotation or
launch audit row (`RS-94`); no peer-uid check of the caller (`RS-106`); no
rendered-title distinction per record (`RS-110`).

## 6. Decisions taken in this step

Recorded in the register as `RD-96`…`RD-101` and `RS-98`…`RS-103`, each with the
reason and the question the operator would have been asked. The four that shape
the landed code:

- `RD-96` — `tests/support/web_fixtures.py` lands at `W1`, not `W4`, so one
  loopback-server fixture serves all eight modules instead of four divergent ones.
- `RD-97` — `W5` and `W6` land in one commit: the manifest's `PENDING` set may not
  name a file that exists on disk, so the increment that lands `client.py` and the
  increment that empties the set cannot be separated without reddening it between
  them.
- `RD-98` — `test_web_security.py` lands with `W6` (§3).
- `RD-99` — `orchestration/web/client.py` is **not** in the tier's network
  allowlist: it delegates the socket to `bridge` and imports no network module
  itself, so `R-A-48`'s equality stays a measured equality (`RD-81`) rather than
  the plan's predicted three paths.

## 7. Reservations opened by this step

Load-bearing only; the register carries the rest.

| Row | Reservation | Owner | Reopen when |
| --- | --- | --- | --- |
| `RS-100` | the six spec clause defects (`13.3` vs `13.5`, `13.2` unreachable, `4.5` unscoped, `14.4` miscount) are implemented to the stricter reading and not written back | `spec_specialist` | the operator authorises a separate `spec/` write |
| `RS-101` | the served page exposes Stop/Resume/Retry behind one dialog; rotate and launch are reachable as rows with an explicit `confirm` field and no rendered button | `product_designer` | the next cycle renders a rotate or launch control |
| `RS-102` | the pin banner renders on the profile pages only, so it never shares a page with the polling live region | `product_designer` | a page carries both |
| `RS-98` | `R-OG-8.1`'s "token withheld" limb is proved against the store's API: the service token never crosses the protocol by design | `itso` | the protocol admits a caller-supplied token |

## 8. Documentation

This note; the register; [`docs/releases/v2.4.0.md`](../releases/v2.4.0.md);
`CHANGELOG.md` inside the existing category blocks with the `Not in force` notice
kept verbatim (`RD-76`); [`docs/design/orchestrator-console.md`](../design/orchestrator-console.md)
with its wireframes and the two ADRs; the inventory rows, the interaction
guidelines and the amended checklist rows of the design substrate (`RD-86`).

## 9. Delivery boundary

This run commits on `task/orchestrator-gui-v2.4.0` only. Merge to the default
branch, the push, the `v2.4.0` branch and the tag are the console operator's acts
(`RD-77`); the release document says so in its own words.

## Annex — the eight modules and their floors

| Module | Increment | Items |
| --- | --- | --- |
| `test_web_routes` | `W0` | 24 |
| `test_web_read_api` | `W1` | 43 |
| `test_web_pages` | `W2` | 28 |
| `test_web_hygiene` | `W2` | 37 |
| `test_web_profiles` | `W3` | 24 |
| `test_web_providers` | `W4` | 29 |
| `test_web_service` | `W5` | 45 |
| `test_web_security` | `W6` | 38 |

## 10. The validate checklist, item by item

| # | Check | Result |
| --- | --- | --- |
| 1 | clean tree at the reviewed commit on `task/orchestrator-gui-v2.4.0` | confirmed before and after every commit |
| 2 | full discover | `Ran 1931 tests`, `OK (skipped=11)`, exit 0 — floor 1860 met |
| 3 | skip census | 11 = 6 PTY + 5 Windows-interpreter, all inside `test_achat_*`; the eight new modules carry no skip decorator, and the one latent `SkipTest` site (`test_runner_parity.py:67`) is pre-existing |
| 4 | the twelve-module guard set, re-measured | `Ran 196 tests`, `OK`, `skipped=0` (the plan's review measured 193 on the set as it stood then) |
| 5 | authority and working-spec digests | unchanged: `1f721272…5420`/4572 and `efceb487…c49ea`/626; no re-pin owed |
| 6 | byte identity across the read crawl | asserted in `test_web_read_api`, with the paired `recover=True` control |
| 7 | `git grep -n docker -- tests/ orchestration/web/` | 0 |
| 8 | every `HTTPConnection(` in `tests/` resolves to loopback | confirmed; none uses another address |
| 9 | `--root <absent>` | exit 1, one `Error: ` line, nothing created |
| 10 | both seam branches, and the live answer of a mutating route | exercised; `503` on this host |
| 11 | `PENDING` empty and all 23 declared modules on disk | confirmed |
| 12 | five refusal rows on `/providers` in order, one `14.5` row on `/` | confirmed |
| 13 | one matrix row per document | seven rows, the live subset equal to the route table's page rows |
| 14 | the checklist's 55 rows, the six blocked subjects, no conformance word | confirmed by `test_design_checklist` |
| 15 | a red-first failure line for every guard move | recorded in §11 |
| 16 | clean tree after the suite | confirmed |

## 11. Red-first evidence

Every widening was written against the code as it stood, and the line below is
what the check printed before the change landed.

| Guard move | Observed failure line |
| --- | --- |
| `W2`, the no-`<script` assertions become "one same-origin `app.js`" (`RD-86`) | `AssertionError: '<script' unexpectedly found in '<!DOCTYPE html>…<script src="/app.js" defer></script>…'` |
| the manifest's `PENDING` transition (`RD-97`) | `AssertionError: Lists differ: ['orchestration/web/client.py'] != [] : a landed module is still listed as pending` |
| the refusal-literal predicate (`RS-80`) | `AssertionError: 'not in this build' unexpectedly found in …` on `/` and on `/providers` — the prose paragraph and the `<h2>` both violated it |
| the reference scan (`R-OG-4.6`) | `AssertionError: 'stop' and 'resume' are not local paths` — a `data-action` matched an `action=` scan, so the scan was tightened to a reference attribute with a lookbehind and a test now asserts the difference |
| the MCP mirror set (`R-OG-5.8`) | `AssertionError: 11 != 10` — the four read tools are `orchestration_*`-prefixed, so the mirror table gained `MIRROR_TOOL_NAMES` |
| the component set (`RD-86`) | `test_design_checklist` compares the inventory's names with a declared frozenset, so the seven web rows reddened it until the set was widened in the same commit |
| the index's recommended marker (`R-OG-6.1`) | the served `/` carried no `(recommended)` at all - `AssertionError: 0 != 1` - because `render_page` did not render the questions block, so the block landed together with the assertion |

Four assertions added at the review's close-out were green on their first run -
the no-positive-`tabindex` scan, the `414`/`501`/`505` statuses, the wedged peer
and the audit row as the injection point. They measure behaviour that was already
there, so they are measurements rather than guard moves. The two code changes
they accompany are `SOCKET_TIMEOUT_SECONDS` on both ends of the connection (so a
peer that accepts and never answers becomes the one unavailability) and the
symlink check moved ahead of `resolve()` in the rotation walk; neither alters a
served byte.
