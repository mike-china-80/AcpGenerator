# The orchestrator console — design record

**Design intent, and the record of what the eight increments of `W0`–`W7` landed.**
This page is the record of the orchestrator console of
`spec/orchestrator_gui.md`: seven documents, one template, one refresh control,
one live region, one confirmation. It states no key binding and no state string
the authority does not state, and it carries no rendered-pixel claim.

Derived from: ### 20.3 What stays unproven

## 1. What the operator does, page by page

| Document | The operator reads | The operator can do |
| --- | --- | --- |
| `/` | every run with its kind, phase, state and creation date; one `14.5` row saying the container limb is deferred | follow one run, switch auto-refresh off |
| `/runs/{id}` | one run's state, its steps with status, attempt and start, and its open questions with the recommended option marked | Stop, Resume, Retry — each behind one confirmation |
| `/questions` | every open question across runs, its numbered options and the endorsed one | nothing: answers go through the `operator_delegate` |
| `/profiles` | the eleven role profiles and the dimension each gates | open one |
| `/profiles/{id}` | one profile's full text, and the pin banner when the authority moved | nothing: the surface is read-only |
| `/providers` | seven cards with version and state, a constant `********` key area and the host command as inert text, and since `I2b` of v2.5.0 each card's recorded usage windows with their source and time, or the reason there is none | Read usage and Test, each behind one confirmation (`R-OG-17.1`, `R-OG-12.6`); a control the write service cannot reach renders disabled with its reason (`R-OG-13.5`) |
| `/ollama` | the local model's state, its address, its models with size, quantization, measured scope and state | Measure, Download and Uninstall, each behind one confirmation naming the model and, for a download, its gigabytes (`R-OG-13.3`, `R-OG-13.4`); Stop still needs a live container (`R-OG-14.5`) |

## 2. Wireframes (ASCII, one per document)

```
/                                  /runs/{id}
+------------------------------+   +------------------------------+
| h1 Orchestrator console      |   | h1 Run detail                |
| p  reads only ...            |   | nav  Runs is current         |
| nav Runs* Questions ...      |   | [Auto-refresh]               |
| [Auto-refresh]               |   | p  updated (outside live)    |
| p  updated (outside live)    |   | div#live aria-live=polite    |
| div#live aria-live=polite    |   +------------------------------+
+------------------------------+   | h2 Run <id>                  |
| h2 Runs                      |   | p  State <word>, phase <p>   |
| table Run|Kind|Phase|State|  |   | h2 Steps  table ...          |
|       Created                |   | h3 Questions for <id>        |
|  <a href=/runs/x> x ...      |   |  h4 Q1 <text>  ol  li 1) ... |
+------------------------------+   | h2 Run control               |
| footer verdict + 14.5 row    |   |  [Stop][Resume][Retry]       |
+------------------------------+   |  dialog#confirm              |
                                   +------------------------------+

/questions                         /profiles
+------------------------------+   +------------------------------+
| h1 Open questions            |   | h1 Role profiles             |
| h2 Open questions (n)        |   | table Profile|Dimension|Title|
| p  answers go through ...    |   |  <a href=/profiles/x> x      |
| h3 Questions for <run>       |   +------------------------------+
|  h4 Q1 <text>  ol  li ...    |   | footer verdict + pin banner  |
+------------------------------+   +------------------------------+

/profiles/{id}                     /providers
+------------------------------+   +------------------------------+
| h1 Role profile              |   | h1 AI providers              |
| h2 <id>                      |   | h2 Providers (7)             |
| p  gates the <d> dimension   |   | article.card x7              |
| pre <full text, escaped>     |   |  h2 label  p state, version  |
| footer verdict + pin banner  |   |  span Use this provider      |
+------------------------------+   |  p key: ******** (inert)     |
                                   |  p export NAME=******** ...  |
/ollama                            | h2 Refused controls          |
+------------------------------+   |  article[data-clause] x5     |
| h1 Ollama                    |   +------------------------------+
| h2 Ollama (Enabled)          |   
| p  image, version, GPU       |   Every document: one <title> equal to its
| p  API 127.0.0.1:11434/v1    |   <h1>, one <nav aria-label="Main"> with one
| span Stop (inert)            |   aria-current, one <main>, lang="en", no
| h2 Models  table ...         |   <form>, no inline script or style.
| h2 Selection rule            |   
+------------------------------+   
```

The walkthrough is the `W2` and `W6` previews exercised at 320, 768 and 1440 px
**at source level**: the stylesheet declares no `min-width` above 320 px, the
tables scroll inside `main`, and no text is given a fixed height. A rendered
pass needs a browser and is not claimed (`RS-04`).

## 3. Two decisions worth an ADR

**ADR-1 — the transport seam.** `R-OG-14.1` asks for one declared local socket;
this host has no `AF_UNIX` on the project driver and answers `ENOTSUP` binding
under `/mnt/c` from WSL. The service is therefore split into
`bridge.serve_connected(connected_socket)` and `bridge.connect(root)`, and the
protocol is proved at `socket.socketpair()`. Consequences, stated rather than
hidden: the three mutating rows answer `503` live on this host (`RS-72`), the
real bind is untested, and the endpoint is one module literal under the console
state root so no second path constructor exists. Reversible by one constant.

**ADR-2 — the second `if __name__ == "__main__"` block.** The package has one
dispatch in `orchestration/__main__.py`; the service adds a second, in
`orchestration/bridge.py`, because `RD-83` withdrew the `web --service` dispatch
(a `--service` branch would redden four green startup items through a truthy
`mock.Mock` attribute) and no clause defines a `bridge --check` flag. The
consequence: `python -m orchestration.bridge serve [--root PATH]` is the only
documented invocation, `python -m orchestration web` never writes, and the design
record names the block so a reader is not surprised by it.

## 4. What is not designed here

The container limb (`R-OG-14.5`) — image, healthcheck, published port, `SIGTERM`
— has no wireframe because it has no surface this cycle. The five refused
controls have one row each and no interaction, because `R-OG-13.5` refuses the
behaviour of a refused control. The provider key area has no control at all: a
constant masked form and the host command as inert text (`R-OG-12.3`).

## 5. Evidence

Source level, in process: `tests/test_web_pages.py` (the per-document matrix and
the toggle), `tests/test_web_hygiene.py` (the stylesheet, the script, the
reference scan, the refusal-literal predicate), `tests/test_web_profiles.py` (the
pin banner) and `tests/test_web_providers.py` (the cards and the selection rule).
Rendered pixels, contrast measurement and assistive-technology traversal are
`blocked (BLK-WEB-RENDER)` and are not claimed.
