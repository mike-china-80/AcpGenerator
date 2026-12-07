# As built - the GUI `/` page

as-built: gui-root

**As built at `0794e92`.** `acpgen gui [--port 8734]` serves two static pages on
the literal `127.0.0.1`; this page records the front page, `/`. The intent page
is `../gui-root.md` (`T10a`); the served bytes are quoted from
`docs/design/demo/expected/15-gui-root.html` and the response headers from
`docs/tasks/L7.md` §3.

Derived from: ### 20.2 Loopback GUI control set (V7-V15)

## 1. What the operator runs

| Item | As built | Source |
| --- | --- | --- |
| command | `acpgen gui --port 8734`; the default port is `8734` and an out-of-range value is usage misuse, exit `2` | `acpgen/gui.py`, `validate_port` |
| bind | the literal `127.0.0.1`; `--port` is range-checked to `1..65535` before the socket exists | V7 |
| startup | two console lines: the one URL of the run with its token, then how to stop it | `acpgen/gui.py`, `startup_lines` |
| routes | `GET`/`HEAD` on `/` and `/about`, both needing the token; every other path `404`; every other method `405` with `Allow: GET, HEAD` | V10, the gate order Host, method, token, path |
| refusals | a short generic body naming the status code and nothing else | V13 |
| headers | five security headers, `Content-Type` and `Content-Length`, no `Server` banner and no `X-Powered-By` | V11 |
| side effects | no route reaches a command, opens a file, queries a database or spawns a process; `webbrowser.open` is never called | V14 |

## 2. The served document, captured

```text
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>AcpGenerator loopback front-end</title>
</head>
<body>
<h1>AcpGenerator loopback front-end</h1>
<nav aria-label="Main">
<a href="/about">About this application</a>
</nav>
<main>
<h2>What this page is</h2>
<p>AcpGenerator serves these two pages from the loopback address 127.0.0.1 only.</p>
<p>No page runs a command, reads conn.yaml, contacts a database or starts a process.</p>
<h2>How to use it</h2>
<p>Start the server with acpgen gui --port 8734 in its own terminal, open the URL it prints, and stop it with the interrupt key.</p>
<p>Add the printed token to the address of the About page.</p>
</main>
</body>
</html>
```

One `<title>` equal to the one `<h1>`, one `<nav aria-label="Main">` carrying
exactly one link, one `<main>`, no `<script>`, no form, no image, no stylesheet,
no inline `style` and no external URL. The token of the run appears nowhere in
the document and in no link: it is printed once on the console.

## 3. The response headers, as observed

```text
HTTP/1.0 200 OK
Content-Security-Policy: default-src 'none'
X-Content-Type-Options: nosniff
X-Frame-Options: DENY
Referrer-Policy: no-referrer
Cache-Control: no-store
Content-Type: text/html; charset=utf-8
Content-Length: 692
```

The body is 692 bytes, which is the length of the document above. A `HEAD`
returns the same headers and no body; a request without the token answers `403`
with the four-byte body `403`; an unknown path with the token answers `404`.
None of those refusals carries a `Server` banner.

## 4. States observed

| State | Observed | How |
| --- | --- | --- |
| served | `200`, the document above, 692 bytes | live loopback probe on a system-assigned port |
| `HEAD` | the same headers, no body | the same probe, `HEAD` |
| token absent or wrong | `403`, body `403`, no page and no hint | the same probe, no token |
| unknown path, right token | `404`, body `404` | the same probe |
| wrong method | `405`, `Allow: GET, HEAD`, body `405` | the same probe, `POST /` |
| after stop | `fileno()` is `-1` and a fresh connect is refused | the same probe, after `shutdown()` |

## 5. Keyboard, pointer and what is not observable

- The page is complete on arrival and carries one link, so Tab reaches that link
  and Enter follows it. Nothing else is focusable, because there is nothing else
  that is interactive.
- **One consequence the operator meets, and it is the authority's choice:** the
  `/about` link answers `403` until the printed token is appended to the address,
  because V9 forbids a token in a link. The page says so in the last paragraph.
  `../review.md` finding `FR-9` records the disposition.
- Rendered contrast, fonts, the focus ring, hover and press rendering, 200
  percent text, 320 px reflow, screen-reader traversal and browser-side rebinding
  are denied by `BLK-WEB-RENDER` and are not claimed here. The structural proxies
  the suite asserts are: no stylesheet, no inline `style`, no fixed `width`, no
  colour-bearing markup and no unbreakable text run - measured against the two
  pages, with a planted `style="width:960px"` copy as the control
  (`tests/test_acpgen_gui.py`, `ReflowProxyTests`).

## 6. The intent page after the `a1ac68c` correction

`../gui-root.md` was corrected at `a1ac68c` and now opens
"Design intent, shipped in `T5` (`8f7dca8`)". Measured in the current tree, the
three statements this record first called stale are gone rather than restated:

| The first intent page said | The intent page says now | What this record captures |
| --- | --- | --- |
| the surface is not shipped, and every served state is unreachable | all seven rows of its states table read that `T5` shipped them, and it says each one is asserted in-process by `tests/test_acpgen_gui.py` | the six states of §4, observed by the loopback probe of `../review.md` §4 |
| `acpgen gui` refuses with `Error: gui is not implemented in this build`, measured as `M9` | `M9` is a bounded three-second run that serves: `Serving http://127.0.0.1:8791/?token=` then the stop hint, stderr empty, no `acpgen.log`, and the process still serving when the wrapper stopped it | the two startup lines and the out-of-range `--port` refusal of `../review.md` §4 |
| `acpgen/gui.py` does not exist in the tree | not stated any more: a `grep -rn` over `docs/design/` for that phrase, or for "refuses today", finds no page carrying it | the served document and headers of §2 and §3 |

No rule of that page and no byte of this one disagree today. The norm home is
the same on both: section 20.2, V7 to V15. `../review.md` `FR-3` records the
finding and its closure at `a1ac68c`.

## 7. What is a check and what is a judgement

- Checked by machine: the demo's recursive diff over the served bytes, the
  marker set, the single `Derived from:` locator, the byte-identity of every
  fence line with a declared source, and - in the committed suite - the status
  before the body, the header set, the one-link count with its two controls, the
  reflow proxy with its planted copy, and the refused connect after `shutdown()`.
- A review judgement, not an assertion: the visual balance of the two pages and
  the tone of the copy. No test asserts either.
- Not claimed: that a browser renders, or that a screen reader announces, any of
  it.
