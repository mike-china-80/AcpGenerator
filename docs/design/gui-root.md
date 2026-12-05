# Design intent - the GUI `/` page

surface: gui-root

**Design intent - surface not shipped.** `acpgen gui` is declared in the parser
and refuses today: `Error: gui is not implemented in this build`, exit 1
(measured M9), and `acpgen/gui.py` does not exist in the tree. This page fixes
the structure of the loopback front page so that `T5` can implement it against
section 20.2 and `T10b` can record the as-built page. No copy is invented: the
structural rules are quoted from the authority and every string is a
placeholder.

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

One column, three bands, no navigation deeper than the pair of pages: the
document title as the only `<h1>`, the navigation band with exactly one link to
`/about`, then the main region. The page carries no action: section 20.2 V14
forbids a route that runs a command, so there is nothing on `/` to submit, drag,
toggle or confirm.

```text
<title> = <h1>: <the page title T5 writes>
-------------------------------------------------------------
<nav aria-label="Main">: [ <link to /about> ]        (one link)
-------------------------------------------------------------
<main>
  <one heading level below the h1, no skipped level>

  <the identity block: what this page is for>

  <the run instruction: the operator starts the server in its own
   terminal and stops it with the interrupt key; the line is written
   by T5 and is not frozen here>
</main>
-------------------------------------------------------------
<footer: none required by V12; if T5 adds one it is plain text>
```

Band by band:

| Band | Content | Status |
| --- | --- | --- |
| 1 | the `<h1>` and the `<title>`, byte-identical to each other | rule quoted; text not frozen |
| 2 | the single navigation link to `/about` | rule quoted; label not frozen |
| 3 | the main region: a second-level heading, the identity block, the run instruction | structure intent; text not frozen |
| 4 | the plain-text footer, if `T5` adds one | optional; not required |

## 3. States of the page

| State | Intent | What exists today |
| --- | --- | --- |
| served | the document is complete on arrival; no script fills it in later | not shipped |
| served to `HEAD` | the same headers, no body | not shipped |
| foreign `Host` header | 403 with the generic body of V13, request never routed | not shipped |
| wrong method | 405 with `Allow: GET, HEAD` | not shipped |
| unknown path | 404 with the generic body | not shipped |
| token absent or wrong | 403 with the generic body; no page, no hint | not shipped |
| refused command | one `Error: ` line on the console, exit 1, no listener | measured M9 |

## 4. Keyboard and pointer

- Keyboard-only operation is complete by construction: two pages, one link per
  page, no form and no script. Tab reaches the link, Enter follows it, and the
  address bar reaches either route directly.
- Pointer targets: the only one is the navigation link. Its size is a rendered
  property, so it is recorded as `blocked (BLK-WEB-RENDER)` in the checklist.
- The focus ring, the hover rendering and the pressed state come from the
  browser, not from the document; they are unobservable in-process and are
  recorded as such, not as not-applicable, in the component inventory.

## 5. Width, zoom and reflow

The document carries no stylesheet, so the page is one column of text and the
browser wraps at any width. That is a property of the design, not of the
delivered page: 200 percent text and 320 px reflow stay
`blocked (BLK-WEB-RENDER)` because they cannot be measured without a browser,
and this page makes no claim about them.

## 6. Fail-able check and honest limits

- Checked by machine today: the `surface:` marker set, the single
  `Derived from:` locator, and the checklist verdict tokens.
- Checked when `T5` lands: one `<h1>`, title equal to it, one `<main>`, one
  `<nav aria-label="Main">`, exactly one link per page, the header set of V11,
  and the presence of a real handler instead of the unimplemented default.
- Not checkable by machine, ever: contrast, font rendering, focus-ring
  visibility, screen-reader traversal and browser-side rebinding. They are
  pinned to `blocked (BLK-WEB-RENDER)` and the evidence for them is a future
  hands-on review on an approved machine with a browser and an assistive
  technology.
- Not claimed: that the page is reachable today. It is not; the command refuses
  (M9).
