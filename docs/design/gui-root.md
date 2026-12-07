# Design intent - the GUI `/` page

surface: gui-root

**Design intent, shipped in `T5` (`8f7dca8`).** `acpgen gui` serves `/` and
`/about` on the loopback address, and section 20.2 is its norm home. This page
is the intent record - the bands, the order and the structural rules the page
was built against. The byte-identical wireframe of the served document, the demo
and the hands-on review are `T10b`'s; the labels and bytes as shipped are
recorded there, not here.

Derived from: ### 20.2 Loopback GUI control set (V7-V15)

## 1. Structural rules that bind the page, quoted

| Rule | What it fixes | Anchor |
| --- | --- | --- |
| one document | one static ASCII HTML document, `lang="en"`, exactly one `<h1>`, one non-empty `<title>` equal to that `<h1>`, one `<main>`, one `<nav aria-label="Main">`, no skipped heading level, no `<script>`, no form, no image, no external URL | V12 |
| two routes | `GET /`, `GET /about`, and the same two paths with `HEAD`; every other method returns 405 with `Allow: GET, HEAD`; every other path returns 404 | V10 |
| refusal body | any refusal or failure returns a short generic body naming the status code and nothing else | V13 |
| headers | `Content-Security-Policy: default-src 'none'`, `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: no-referrer`, `Cache-Control: no-store`, `Content-Type: text/html; charset=utf-8`; no `Server` banner, no `X-Powered-By` | V11 |
| no side effects | no route reaches any `acpgen` command; no page opens `conn.yaml`, queries a database, writes a file or spawns a process; `webbrowser.open` is never called | V14 |
| one startup line | the token never appears in a page; the startup console line prints the URL once so the operator can open it | V9 |

## 2. Structure of the page (design intent)

One column, three content bands and no footer, no navigation deeper than the
pair of pages: the document title as the only `<h1>`, the navigation band with
exactly one link to `/about`, then the main region. The page carries no action:
section 20.2 V14 forbids a route that runs a command, so there is nothing on `/`
to submit, drag, toggle or confirm.

```text
<title> = <h1>: <the page title, one string, shipped in T5>
-------------------------------------------------------------
<nav aria-label="Main">: [ <one link to /about> ]
-------------------------------------------------------------
<main>
  <a second-level heading, no skipped level>

  <the identity block: what this page is for>

  <the run instruction: start the server in its own terminal, open
   the printed URL, stop it with the interrupt key>
</main>
-------------------------------------------------------------
<footer: none is required by V12>
```

Band by band:

| Band | Content | Status |
| --- | --- | --- |
| 1 | the `<h1>` and the `<title>`, byte-identical to each other | rule quoted; the title is one string of the module, recorded in `T10b` |
| 2 | the single navigation link to `/about` | rule quoted; the label ships with `T5`, recorded in `T10b` |
| 3 | the main region: a second-level heading, the identity block, the run instruction | structure intent; the copy ships with `T5` |
| 4 | a footer | none is required by V12, and the sketch asks for none |

## 3. States of the page

| State | Intent | What exists today |
| --- | --- | --- |
| served | the document is complete on arrival; no script fills it in later | shipped in `T5` |
| served to `HEAD` | the same headers, no body | shipped in `T5` |
| foreign `Host` header | 403 with the generic body of V13, request never routed | shipped in `T5` |
| wrong method | 405 with `Allow: GET, HEAD` | shipped in `T5` |
| unknown path | 404 with the generic body | shipped in `T5` |
| token absent or wrong | 403 with the generic body; no page, no hint | shipped in `T5` |
| out-of-range port | command-line misuse, exit 2 before any socket exists | shipped in `T5` |

Each of those states is asserted in-process, without a browser, by
`tests/test_acpgen_gui.py`; that module is the evidence, and `T10b` adds the
hands-on view.

The command that serves the page has two console lines of its own, and one
refusal, all measured:

```text
$ acpgen gui --port 8791          # M9, stopped after three seconds by the wrapper
Serving http://127.0.0.1:8791/?token=<32 hex characters>
Stop it with the interrupt key (Ctrl+C) in this terminal.
$ acpgen gui --port 70000         # M11
Error: --port must be between 1 and 65535; got 70000
```

M9 is a bounded run: stderr stayed empty, no `acpgen.log` was written in the
working directory, and the process was still serving when the wrapper stopped
it, so the command's own exit code was not observed - that is what "serves until
interrupted" means here. The token is a per-run value and is redacted above; it
never appears in a page (V9).

## 4. Keyboard and pointer

- Keyboard-only operation is complete by construction: two pages, one link per
  page, no form and no script. Tab reaches the link, Enter follows it, and the
  address bar reaches either route directly.
- The one gesture that is not a link is the run token: the startup console line
  prints the URL once, and reaching `/about` means appending the same token to
  its address (V9). That is a keyboard path, typed or pasted, and no page carries
  the token or a link containing it.
- Pointer targets: the only one is the navigation link. Its size is a rendered
  property, so it is recorded as `blocked (BLK-WEB-RENDER)` in the checklist.
- The focus ring, the hover rendering and the pressed state come from the
  browser, not from the document; they are unobservable in-process and are
  recorded as such, not as not-applicable, in the component inventory.

## 5. Width, zoom and reflow

The document carries no stylesheet, so the page is one column of text and the
browser wraps at any width. That is a property of the document the module
serves, not a measurement: 200 percent text and 320 px reflow stay
`blocked (BLK-WEB-RENDER)` because they cannot be measured without a browser,
and this page makes no claim about them.

## 6. Fail-able check and honest limits

- Checked by machine today: the `surface:` marker set, the single
  `Derived from:` locator, the checklist verdict tokens, and the label this page
  may not carry now that the surface ships.
- Checked in-process since `T5`: one `<h1>`, title equal to it, one `<main>`,
  one `<nav aria-label="Main">`, exactly one link per page, the header set of
  V11, the four refusals of V8/V9/V10, and a real handler instead of the
  unimplemented default.
- Not checkable by machine, ever: contrast, font rendering, focus-ring
  visibility, screen-reader traversal and browser-side rebinding. They are
  pinned to `blocked (BLK-WEB-RENDER)` and the evidence for them is a future
  hands-on review on an approved machine with a browser and an assistive
  technology.
- Not claimed: that the served bytes match this sketch band for band. That is
  `T10b`'s as-built page, and this page does not stand in for it.
