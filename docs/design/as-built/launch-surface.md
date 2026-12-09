# As built - the launch surface and the theme picker

as-built: launch-surface

**As-built record, not design intent.** This page records two subjects that
shipped in v2.5.0 and were designed nowhere: `GET /launch` of the orchestrator
console (`R-OG-20.1`, `R-OG-20.2`, `R-OG-20.4`) and the eleven-option theme
picker every page carries (`R-OG-18.1`, `R-OG-18.2`). The design intent is
[`../orchestrator-console.md`](../orchestrator-console.md)'s eighth wireframe and
the two component rows `launch-form` and `theme-picker` of
[`../component-inventory.md`](../component-inventory.md); this page catches the
record up with the build and repairs no code.

Evidence shape: **no fence at all.** Every line below is a markdown table or
prose, because every command quoted here was run in this worktree and its output
is what the table's third column states - not a captured file of
`docs/design/demo/expected/` and not a frozen line of a task note, which are the
two sources an as-built fence may quote. A fence nobody can re-derive is not
evidence, so this page quotes none.

Derived from: ### D.11 Flow launch (R-OG-11)

## 1. The launch surface, measured

One row per subject, each with the command that measures it and what that command
printed in this worktree.

| Subject | Command run in this worktree | Observed |
| --- | --- | --- |
| the route | `grep -n '"/launch"' orchestration/web/server.py` | four lines: `83:    ("/launch", ("HEAD", "GET"), "page:launch", HTML_TYPE),`; `355:    ("/launch", "Launch"),` in the navigation; `373:    "/launch": "Launch a run",` in the page titles; `770:        _template(), "/launch", body, footer(aside_verdict(authority, verdict))` |
| the page function | `grep -n "def render_launch_page" orchestration/web/server.py` | `670:def render_launch_page(authority, verdict, service=None):` - one function, five pickers, no `<form>` |
| the entry point | `grep -n 'new-run' orchestration/web/server.py` | `783:        '<p><a id="new-run" target="_blank" rel="noopener" href="/launch">'` - one `<a>`, emitted by `new_run_link()` at line 774 and called once, at line 1127 |
| the five steps | `grep -n '^LAUNCH_STEPS' orchestration/backends.py` | `26:LAUNCH_STEPS = tuple(step for step in AGENT_STEPS if step != "approval")`, and `15:AGENT_STEPS = ("plan", "plan-review", "approval", "implement", "review", "validate")` - five pickers, not six |
| the five picker fieldsets | `grep -c 'fieldset class="one-step"' orchestration/web/server.py` | `1` - one template, emitted once per step by the loop at lines 702-720, each with `<legend>` naming its step and a labelled `select` for the agent and a labelled `input` for the model, both carrying `data-step` and `data-choice` |
| the picker group | `grep -n 'id="step-picker"' orchestration/web/server.py` | `722:        '<fieldset class="step-picker" id="step-picker">'`, whose legend reads `Agent and model per step` |
| the flow fieldset | `grep -n 'legend>Flow' orchestration/web/server.py` | `740:        "<legend>Flow</legend>"`, inside `fieldset#launch-form` |
| the spec-file input | `grep -n 'id="launch-spec"' orchestration/web/server.py` | `742:        '<input type="text" id="launch-spec" value="orchestrator_gui.md"></p>'`, labelled `Spec file under spec/` |
| the phase select | `grep -n 'id="launch-phase"' orchestration/web/server.py` | `744:        '<select id="launch-phase"><option value="dev">dev</option>'` - the two options are `dev` and `prod` |
| the typed request | `grep -n 'textarea id="launch-request" disabled' orchestration/web/server.py` | `747:        '<textarea id="launch-request" disabled></textarea></p>'` - disabled in the served markup, with `p.reason` beneath it carrying `Disabled: a typed request is not proven off-line through the service yet; launch a spec file (RS-268).` |
| the default control | `grep -n 'id="apply-to-all"' orchestration/web/server.py` | `725:        '<input type="checkbox" id="apply-to-all"></p>'`, labelled `Apply to all five steps`, inside `fieldset#step-picker` |
| the answer node | `grep -n 'id="launch-result"' orchestration/web/server.py` | `767:        '<p id="launch-result"></p>'` - an empty paragraph, and no `aria-live` attribute on it in the served markup |
| the shipped half costs one command | `./.venv/Scripts/python.exe -m unittest tests.test_web_launch tests.test_web_themes` | `Ran 29 tests in 0.127s` then `OK` - the served half is measured in process; the spawn half needs `AF_UNIX`, which this host does not carry (`BLK-AF-UNIX`, `RS-276`) |

## 2. The theme picker, measured

| Subject | Command run in this worktree | Observed |
| --- | --- | --- |
| the option set | `./.venv/Scripts/python.exe -c "from orchestration.web import server; print(len(server.THEME_OPTIONS)); print(server.THEME_OPTIONS[0])"` | `11` then `('system', 'Follow the system')` - the system row plus the ten themes of `R-OG-18.1` |
| the palette blocks | `grep -c 'data-theme="' orchestration/web/assets/app.css` | `10` - one `[data-theme="..."]` rule per theme |
| where the picker sits | `grep -n '{{THEME}}' orchestration/web/assets/index.html` | `16:{{THEME}}`, inside `<header>`, so every document that goes through the template carries the one picker |
| what the script writes | `grep -n "dataset.theme" orchestration/web/assets/app.js` | `443:      delete document.documentElement.dataset.theme;` and `445:      document.documentElement.dataset.theme = value;` - the attribute alone, with no inline style and no inline script (`R-OG-18.3`) |
| the offered labels | `grep -n "THEME_OPTIONS" orchestration/web/server.py` | `387:THEME_OPTIONS = (` with its eleven rows at 388 to 398, running from `388:    ("system", "Follow the system"),` to `398:    ("ember", "Ember"),` |

The picker's storage and its fallback are the script's, and this page records
them as the script states them: a stored value is applied on the first frame, and
a cleared storage deletes the attribute so the system setting decides
(`R-OG-18.2`). The picker is on the header of every page and on none of the
assets.

## 3. Rendered and painted subjects

Every subject of this section is decided by a browser, a compositor or a human
eye, and none of them is observable in process. Each row therefore carries the
registered block code and nothing else, and the `product_designer` owns the
reopen condition. What a paint looks like is not claimed here.

| Subject | Why it is out of reach | Verdict |
| --- | --- | --- |
| contrast (1.4.3) | the ratios are computed over declared token literals, and the pixels the browser paints from them are not observable in process | blocked (BLK-WEB-RENDER) |
| non-text contrast (1.4.11) | the border and control edges are painted from the palette | blocked (BLK-WEB-RENDER) |
| focus visibility (2.4.7) | the ring's painted form belongs to the browser | blocked (BLK-WEB-RENDER) |
| hover and press rendering | pointer states of the launch button, the picker and the theme select are painted by the browser | blocked (BLK-WEB-RENDER) |
| the opened window | `target="_blank"` leaves the choice of a window or a tab to the browser (`RD-282`, `RS-272`), so which context opens is not observable in process | blocked (BLK-WEB-RENDER) |
| the painted pixels of the ten themes | one palette per theme is declared, and what each paints on a real display is a rendered result | blocked (BLK-WEB-RENDER) |
| target size (2.5.8) | a rendered control size rather than a declared one | blocked (BLK-WEB-RENDER) |

## 4. What is a check and what is a judgement

- Checked by machine, in process: the `as-built:` marker set of this page and the
  absence of a `surface:` marker under `docs/design/as-built/`; the single
  `Derived from:` locator resolving to exactly one authority heading; the absence
  of a fence on this page; and every verdict cell of section 3 reading exactly
  `blocked (BLK-WEB-RENDER)`, with no conformance word on a line that carries it.
- Checked by machine, in the surface's own suite: the one link, the five pickers,
  the reflow scan at a 320 px viewport, the focus rule and the two assets are
  asserted by `tests/test_web_launch.py`, and the option set, the ten blocks, the
  declared pairs of each block and the `dataset`-only write by
  `tests/test_web_themes.py`. The command and its `OK` are section 1's last row.
- A judgement, not a check: whether the form reads well, whether five pickers in
  one view is the right density, and whether the reasons are placed where an
  operator meets them. No test asserts taste, and this page states none.
- Not claimed: that a browser painted any of it, that a theme was seen, or that
  any accessibility criterion holds of the rendered result. Those subjects are
  section 3's, and they stay blocked.

## 5. One finding, stated once and not repaired here

**The launch answer has no live region.** `p#launch-result` is a plain paragraph
that the script writes on a failed launch (`app.js` line 251 reads the node,
line 261 writes `The launch could not act: ` into it), and the console's one live
region is `#live`, which the script
resolves at `22:  var live = document.getElementById("live");` and which the
served markup carries on the three polling routes alone -
`363:REFRESH_ROUTES = ("/", "/runs/{id}", "/questions")` omits `/launch`. So the
sentence a failed launch writes is visible text that no assistive technology is
asked to announce, while the same script announces model and provider answers
through `announce()`.

This record does not repair it: the change belongs to the owner of
`orchestration/web/`, and section 20.3 of the authority is where its evidence
class would move. It is recorded here because a design record that noticed it and
stayed silent would be the worse record.
