# Design intent - the GUI `/about` page

surface: gui-about

**Design intent, shipped in `T5` (`8f7dca8`).** `acpgen gui` serves `/about` on
the loopback address, and section 20.2 is its norm home. This page is the intent
record - the bands, the order and the identity block the page was built against.
The byte-identical wireframe of the served document, the demo and the hands-on
review are `T10b`'s; the labels and bytes as shipped are recorded there, not
here.

Derived from: ### 20.1 Version authority (V1-V6)

## 1. What the page must carry, quoted

| Element | What the authority fixes | Anchor |
| --- | --- | --- |
| application name | the page shows the application name | V12 |
| version | the page shows `__version__` | V12 |
| constructor line | `Constructor: FPS Mobility and Transports - DBBI`, byte-identical to the specification | V12 |
| one literal | `acpgen/__init__.py` declares exactly one `__version__` literal and imports nothing, so the value shown cannot drift from the distribution version | V3 |
| component versus release | Part A may differ from the release version and does; Part B may not | V2, V6 |
| structure | one `<h1>` equal to the `<title>`, one `<main>`, one `<nav aria-label="Main">`, no script, no form, no image, no external URL | V12 |
| refusal body | any refusal returns the short generic body of the status code and nothing else | V13 |

The value shown today is `2.3.0`: `acpgen/__init__.py` line 1 declares
`__version__ = "2.3.0"` and `python -m acpgen --version` prints `acpgen 2.3.0`
(measured M8 and M10). The component bump that `T1b-2` lands moves the Part A
component of `orchestration/__init__.py`, which `python -m orchestration
--version` prints on a different surface; it is not the literal of this page and
this page does not restate it.

## 2. Structure of the page (design intent)

Three bands and nothing else: the title, the navigation band, then one identity
block of label/value pairs. The identity block is the only content of the page;
there is no action on it, because section 20.2 V14 forbids a route that runs a
command.

```text
<title> = <h1>: <the page title, one string, shipped in T5>
-------------------------------------------------------------
<nav aria-label="Main">: [ <link to /> ]             (one link)
-------------------------------------------------------------
<main>
  <one heading level below the h1, no skipped level>

  <label>            <value>
  ------------------------------------------------
  <application name> <name>
  <version label>    2.3.0
  <constructor line> Constructor: FPS Mobility and Transports - DBBI
</main>
```

Band by band:

| Band | Content | Status |
| --- | --- | --- |
| 1 | the `<h1>` and the `<title>`, byte-identical to each other | rule quoted; the title is one string of the module, recorded in `T10b` |
| 2 | the single navigation link back to `/` | rule quoted; the label ships with `T5`, recorded in `T10b` |
| 3 | the identity block: application name, version, constructor line | values fixed; the labels around them ship with `T5` |
| 4 | nothing else: no footer, no action, no external link | rule quoted |

The constructor line is the one string on this page whose bytes are fixed by the
authority itself, so it is quoted here exactly as section 20.2 V12 writes it.
The version is fixed by the single literal of `acpgen/__init__.py`. The two
labels around them are copy of the module, and this page does not stand in for
`T10b`'s record of them.

## 3. States of the page

| State | Intent | What exists today |
| --- | --- | --- |
| served | the document is complete on arrival; the version is the literal, read once | shipped in `T5` |
| served to `HEAD` | the same headers, no body | shipped in `T5` |
| wrong method | 405 with `Allow: GET, HEAD` | shipped in `T5` |
| unknown path | 404 with the generic body | shipped in `T5` |
| foreign `Host` or missing token | 403 with the generic body; no page and no hint | shipped in `T5` |

Those states are asserted in-process, without a browser, by
`tests/test_acpgen_gui.py`; `T10b` adds the hands-on view.

## 4. Keyboard, pointer and width

- Keyboard-only operation is complete: two pages, one link per page, no form and
  no script.
- The route itself is typed: the startup console line prints the URL once, and
  the operator appends the same token to the `/about` address (V9). No page
  carries the token and no link carries one.
- The only pointer target is the navigation link; its size, its focus ring and
  its hover rendering are browser-rendered and recorded as unobservable
  in-process in the component inventory.
- 200 percent text, 320 px reflow, contrast and non-text contrast stay
  `blocked (BLK-WEB-RENDER)`: they cannot be measured without a browser and this
  page claims none of them.

## 5. Fail-able check and honest limits

- Checked by machine today: the `surface:` marker set, the single
  `Derived from:` locator, the checklist verdict tokens, and the label this page
  may not carry now that the surface ships.
- Checked in-process since `T5`: the presence of the application name, of the
  literal version and of the constructor line, byte for byte, in the served
  body; the one-`<h1>` and title equality of V12; and the dispatch assertion
  that the handler is the real one.
- Not checkable by machine: rendered contrast, fonts, zoom, focus-ring
  visibility, screen-reader traversal and browser-side rebinding.
- Not claimed: that the served bytes match this sketch band for band. That is
  `T10b`'s as-built page.
