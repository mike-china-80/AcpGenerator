# As built - the launch surface and the theme picker

as-built: launch-surface

**As-built record, not design intent.** This page records two subjects of the
orchestrator console that were designed nowhere: `GET /launch` (`R-OG-20.1`,
`R-OG-20.2`, `R-OG-20.4`, and - since v2.6.0 - `R-OG-20.5`, `R-OG-20.6`,
`R-OG-20.7` and `R-OG-21.1`) and the eleven-option theme picker every page
carries (`R-OG-18.1`, `R-OG-18.2`). The launch half shipped in v2.5.0; the
increments of v2.6.0 moved it, so every anchor below was measured again on this
build rather than carried over. The design intent is
[`../orchestrator-console.md`](../orchestrator-console.md)'s eighth wireframe and
the component rows `launch-form`, `step-picker`, `apply-to-all`,
`availability-list`, `role-model-section`, `role-pairs` and `theme-picker` of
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
| the route | `grep -n '"/launch"' orchestration/web/server.py` | four lines: `91:    ("/launch", ("HEAD", "GET"), "page:launch", HTML_TYPE),`; `419:    ("/launch", "Launch"),` in the navigation; `440:    "/launch": "Launch a run",` in the page titles; `1599:        _template(), "/launch", body, footer(aside_verdict(authority, verdict))` |
| the page function | `grep -n "def render_launch_page" orchestration/web/server.py` | `1289:def render_launch_page(authority, verdict, service=None, root=None, roles=(),` - one function, five pickers, one role section, no `<form>`; the signature continues `step_agents=None):` at the following line, and the route hands it the service state, the state root and the role ids of `agents/` where `render_launch_page(` is called from the `launch` target (`grep -n 'render_launch_page(' orchestration/web/server.py`: `3856:            self._send(200, render_launch_page(`) |
| the entry point | `grep -n 'new-run' orchestration/web/server.py` | `1612:        '<p class="card-action"><a id="new-run" class="button primary" target="_blank" '` - one `<a>`, emitted by `new_run_link()` (`def new_run_link():` at line 1603) and called once, inside the run page's tail (`grep -n 'new_run_link()' orchestration/web/server.py`: `3354:        '<div class="tail">' + new_run_link() + "</div></div>"`) |
| the five steps | `grep -n '^LAUNCH_STEPS' orchestration/backends.py` | `29:LAUNCH_STEPS = tuple(step for step in AGENT_STEPS if step != "approval")`, and `19:AGENT_STEPS = ("plan", "plan-review", "approval", "implement", "review", "validate")` - five pickers, not six |
| the five picker fieldsets | `grep -c 'fieldset class="one-step"' orchestration/web/server.py` | `1` - one template, emitted once per step by the loop at lines 810 to 852: the fieldset names the agent that step shows in `data-agent` (line 827), the `<legend>` of line 828 names the step, a labelled agent `select` and a labelled model `input` carry `data-step` and `data-choice` (lines 829 to 835), the offered list is `datalist#models-<step>` (line 837) and the catalogue note is `p.catalogue[data-catalogue-for]` (lines 838 to 843) |
| the picker group | `grep -n 'id="step-picker"' orchestration/web/server.py` | `1409:        '<fieldset class="step-picker" id="step-picker" hidden disabled>'`, served hidden and disabled since v2.9.3 (`R-OG-62.2`), whose legend reads `Agent and model per step` |
| the flow fieldset | `grep -n 'legend>Flow' orchestration/web/server.py` | `1524:        "<legend>Flow</legend>"`, inside `fieldset#launch-form` |
| the spec-file input | `grep -n 'id="launch-spec"' orchestration/web/server.py` | `1532:        '<input type="text" id="launch-spec" value="orchestrator_gui.md"></p>'`, labelled `Spec file under spec/` |
| the phase select | `grep -n 'id="launch-phase"' orchestration/web/server.py` | `1534:        '<select id="launch-phase"><option value="dev">dev</option>'` - the two options are `dev` and `prod` |
| the Branch field (`R-OG-21.1`) | `grep -n 'id="launch-branch"' orchestration/web/server.py` | `1575:        '<input type="text" id="launch-branch" placeholder="task/&lt;id&gt;"></p>'`, labelled `Branch`; the sentence beneath it says a request begins on its own task branch and that an empty field lets the console derive the name |
| the typed request | `grep -n 'textarea id="launch-request"' orchestration/web/server.py` | `1528:        '<textarea id="launch-request" rows="4"></textarea></p>'` - enabled in the served markup, labelled `Typed request`; nothing on the launch page is disabled for lack of proof (`R-OG-31`) |
| the default control | `grep -n 'id="apply-to-all"' orchestration/web/server.py` | `1462:        '<p><input type="checkbox" id="apply-to-all" checked> '`, labelled `Same model for all steps` (v2.9.3, `R-OG-62.2`: checked by default), inside `fieldset#agent-pair` |
| the catalogue and its Refresh (`R-OG-20.5`) | `grep -n 'Refresh models' orchestration/web/server.py` | `1401:                f' data-route="/api/catalogue/{_escape(kind)}/action">Refresh models'` - one button per step, inside that step's `fieldset.one-step`, carrying `data-action="refresh"`, `data-scope="catalogue"`, `data-name="<kind>"` and `data-step="<step>"`, and the route `data-route="/api/catalogue/{kind}/action"`; `<kind>` is the agent **that step** shows, resolved once per step by `views_json.step_agent`, so the click measures the step's own agent and never the form's first one (`F21`); the note it refreshes states the reading time as `Read from <source> at <time>.`, and an unreadable catalogue states its reason in the same note |
| the role section (`R-OG-20.6`) | `grep -n 'id="role-models"' orchestration/web/server.py` | `1492:            '<details class="role-models" id="role-models">'` - one `<details>` with no `open`, appended under `fieldset#step-picker` when `agents/` carries profiles; its `<summary>` reads `Models per role (optional, <span data-role-count="0">0</span> set)`, and the script moves that count (`function updateRoleCount` in `app.js`); one `p.one-role` per profile carries a labelled agent `select` and a labelled model `input`, both with `data-role` and `data-role-part` |
| the disabled role controls (`R-OG-20.7`) | `grep -n 'role_blocked' orchestration/web/server.py` | `1351:    role_blocked = "" if any(not refusal for _name, refusal in role_agents) else (` - where no offered client can receive a role's pair, that role's model `input` renders ` disabled` and `<span class="reason">Disabled: <reason></span>` follows it; with no profile at all the reason reads `No agent client is available, so no role can be given its own pair.` |
| the answer node | `grep -n 'id="launch-result"' orchestration/web/server.py` | `1593:        + '<p id="launch-result" class="result" role="status"></p>'` - an empty paragraph that carries `role="status"` since v2.8.0 (an implicit polite live region), where it carried none before |
| the run page's role table (`R-OG-20.7`) | `grep -n 'role-pairs' orchestration/web/server.py` | `1032:        "\n<table class=\"role-pairs\">\n<thead>\n<tr>"` - built by `role_pairs_block` and called from the run page directly under the step table; three `th` cells reading `Role`, `Agent` and `Model`, and one `<tr data-role="<role>">` per recorded pair, a role with no pair reading `the step's agent` and `the step's model`; a run that names no role appends no table |
| the shipped half costs one command | `python3 -m unittest tests.test_web_launch tests.test_web_controls` | `Ran 83 tests`, then `OK` - the served half is measured in process; the spawn half needs `AF_UNIX`, which this host does not carry (`BLK-AF-UNIX`, `RS-276`) |

## 2. The theme picker, measured

| Subject | Command run in this worktree | Observed |
| --- | --- | --- |
| the option set | `python3 -c "from orchestration.web import server; print(len(server.THEME_OPTIONS)); print(server.THEME_OPTIONS[0])"` | `11` then `('system', 'Follow the system')` - the system row plus the ten themes of `R-OG-18.1` |
| the palette blocks | `grep -c 'data-theme="' orchestration/web/assets/app.css` | `10` - one `[data-theme="..."]` rule per theme |
| where the picker sits | `grep -n '{{THEME}}' orchestration/web/assets/index.html` | `21:{{THEME}}`, inside `<header>`, so every document that goes through the template carries the one picker |
| what the script writes | `grep -n "dataset.theme" orchestration/web/assets/app.js` | `1962:      delete document.documentElement.dataset.theme;` and `1964:      document.documentElement.dataset.theme = value;` - the attribute alone, with no inline style and no inline script (`R-OG-18.3`) |
| the offered labels | `grep -n "THEME_OPTIONS" orchestration/web/server.py` | `457:THEME_OPTIONS = (` with its eleven rows at 458 to 468, running from `458:    ("system", "Follow the system"),` to `468:    ("ember", "Ember"),`; line 477 is the comprehension that renders them |
| the theme half costs one command | `python3 -m unittest tests.test_web_themes` | `Ran 17 tests`, then `OK` - the option set, the ten palette blocks of seven tokens, the favicon links and files, and the attribute-only write are measured in process |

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
| hover and press rendering | pointer states of the launch button, the picker, the role summary and the theme select are painted by the browser | blocked (BLK-WEB-RENDER) |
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
  the Branch field, the role section and its count, the disabled role control and
  its reason, the reflow scan at a 320 px viewport, the focus rule and the two
  assets are asserted by `tests/test_web_launch.py`; the run page's role table by
  `tests/test_orchestration_choices.py` (line 458); and the option set, the ten
  blocks, the declared pairs of each block and the `dataset`-only write by
  `tests/test_web_themes.py`. The two commands and their tallies are section 1's
  and section 2's last rows.
- A judgement, not a check: whether the form reads well, whether five pickers in
  one view is the right density, and whether the reasons are placed where an
  operator meets them. No test asserts taste, and this page states none.
- Not claimed: that a browser painted any of it, that a theme was seen, or that
  any accessibility criterion holds of the rendered result. Those subjects are
  section 3's, and they stay blocked.

## 5. One finding, stated once and not repaired here

*Update at v2.8.0:* the visual refresh gave `p#launch-result` `role="status"`, which makes it a live region, so the finding below no longer holds of the served markup; the text is kept as the record of v2.7.2.

**The launch answer has no live region.** `p#launch-result` is a plain paragraph
that the script writes on a failed launch (`app.js` line 335 reads the node,
line 345 writes `The launch could not act: ` into it, and line 347 asks
`announce()` to say the same reply), and the console's one live region is
`#live`, which the script
resolves at `22:  var live = document.getElementById("live");` and which the
served markup carries on the three polling routes alone -
`367:REFRESH_ROUTES = ("/", "/runs/{id}", "/questions")` omits `/launch`. So the
sentence a failed launch writes is visible text that no assistive technology is
asked to announce, while the same script announces model and provider answers
through `announce()`.

This record does not repair it: the change belongs to the owner of
`orchestration/web/`, and section 20.3 of the authority is where its evidence
class would move. It is recorded here because a design record that noticed it and
stayed silent would be the worse record.
