/* The console's only script: one same-origin poll, one toggle, one live region.
 *
 * Three rules this file keeps, because they are what the accessibility contract
 * asserts rather than what it hopes:
 *
 * - the poll runs **only** while the `Auto-refresh` toggle is pressed, and the
 *   toggle's own `aria-pressed` is the single source of that state (`R-OG-4.5`);
 * - a tick never touches the live region. Only a *state change* - a run's word,
 *   a step's status, the open-question count - writes one sentence there, so a
 *   screen reader is not made to read the clock once a second (`4.1.3`);
 * - a refresh moves no focus, touches no scroll position and replaces no
 *   selection: it writes text into existing nodes and never rebuilds a subtree.
 *
 * The "updated" timestamp sits outside the live region on purpose.
 */

(function () {
  "use strict";

  /* The one time formatter of every page (`R-OG-27.2`). The server stores UTC and
   * sends each time as `data-utc`; the browser shows it in the viewer's own zone,
   * as `YYYY-MM-DD HH:MM:SS` with the zone's offset. A value that does not parse is
   * shown as it is stored, never as a date-engine error marker. Durations are computed from the
   * stored instants, so a change of zone or of daylight saving never moves them
   * (`R-OG-27.3`). */
  function pad(value) {
    return (value < 10 ? "0" : "") + value;
  }

  function formatTime(value) {
    var date = value instanceof Date ? value : new Date(String(value));
    if (isNaN(date.getTime())) {
      return String(value);
    }
    var minutes = -date.getTimezoneOffset();
    var sign = minutes >= 0 ? "+" : "-";
    minutes = Math.abs(minutes);
    return date.getFullYear() + "-" + pad(date.getMonth() + 1) + "-" + pad(date.getDate()) +
      " " + pad(date.getHours()) + ":" + pad(date.getMinutes()) + ":" + pad(date.getSeconds()) +
      " " + sign + pad(Math.floor(minutes / 60)) + ":" + pad(minutes % 60);
  }

  function formatDuration(start, end) {
    var first = Date.parse(String(start));
    var last = Date.parse(String(end));
    if (isNaN(first) || isNaN(last)) {
      return "not recorded";
    }
    var seconds = Math.max(0, Math.round((last - first) / 1000));
    var hours = Math.floor(seconds / 3600);
    var minutes = Math.floor((seconds % 3600) / 60);
    var rest = seconds % 60;
    if (hours > 0) {
      return hours + " h " + pad(minutes) + " min " + pad(rest) + " s";
    }
    if (minutes > 0) {
      return minutes + " min " + pad(rest) + " s";
    }
    return rest + " s";
  }

  /* Every `[data-utc]` time of a page reads in the viewer's zone (`R-OG-27.1`). */
  function renderTimes(root) {
    var nodes = root.querySelectorAll ? root.querySelectorAll("[data-utc]") : [];
    Array.prototype.forEach.call(nodes, function (node) {
      var stored = node.getAttribute("data-utc");
      text(node, formatTime(stored));
    });
  }

  if (typeof window !== "undefined") {
    window.acpTime = { formatTime: formatTime, formatDuration: formatDuration };
  }

  var POLL_MS = 1000;
  var toggle = document.getElementById("auto-refresh");
  var live = document.getElementById("live");
  var updated = document.getElementById("updated");
  var states = Object.create(null);
  var timer = null;

  function text(node, value) {
    if (node && node.textContent !== value) {
      node.textContent = value;
    }
  }

  function clock() {
    text(updated, "Updated " + formatTime(new Date()));
  }

  /* One sentence per change, and nothing per tick (`4.1.3`, `2.2.2`). */
  function announce(changes) {
    if (!live || changes.length === 0) {
      return;
    }
    text(live, changes.join(" "));
  }

  /* Every `[data-state-for]` cell carries one state word; a different word is a
   * change, and writing it is a text replacement rather than a rebuild. */
  function applyStates(rows, label) {
    var changes = [];
    rows.forEach(function (row) {
      var key = label + ":" + row.key;
      var cell = document.querySelector('[data-state-for="' + row.key + '"]');
      if (cell) {
        text(cell, row.state);
        cell.setAttribute("data-status", row.state);
      }
      if (states[key] !== undefined && states[key] !== row.state) {
        changes.push(label + " " + row.key + " is now " + row.state + ".");
      }
      states[key] = row.state;
    });
    return changes;
  }

  /* One element with a class and text. Text always enters through `textContent`,
   * so a provider label, a question or an agent name stays text (`SEC-ESC`). */
  function element(tag, className, value) {
    var node = document.createElement(tag);
    if (className) {
      node.className = className;
    }
    if (value !== undefined) {
      node.textContent = value;
    }
    return node;
  }

  /* A stored instant in a cell: a `<time data-utc>` the viewer's zone formats, or
   * the words `not recorded` when the value is absent (`R-OG-27.1`). */
  function patchTime(cell, stored) {
    var existing = cell.querySelector("time");
    if (!stored) {
      if (existing || cell.textContent !== "not recorded") {
        cell.textContent = "not recorded";
      }
      return;
    }
    if (!existing) {
      existing = document.createElement("time");
      cell.textContent = "";
      cell.appendChild(existing);
    }
    if (existing.getAttribute("data-utc") !== String(stored)) {
      existing.setAttribute("data-utc", String(stored));
    }
  }

  /* Every cell of a row is a `[data-field]` and its value is one function of the
   * row's JSON: the same words the server rendered, so a patch and a reload agree
   * (`R-OG-41.3`). A field absent from these tables is a field the poll leaves
   * stale, which `tests/test_web_refresh.py` forbids. */
  var RUN_FIELDS = {
    request: function (run) { return run.request; },
    agent: function (run) { return run.agent; },
    kind: function (run) { return run.kind; },
    state: function (run) { return run.state; },
    step: function (run) { return run.step; },
    /* `blocker` is plain text unless the run has open questions, whose link `patchRunExtras`
     * writes; `action` is the `Mark failed` button, also written by `patchRunExtras`. */
    blocker: function (run) { return run.questions ? null : run.blocker; },
    action: function () { return null; },
    /* `R-OG-54.3`: the server writes the duration in hours, minutes and seconds. */
    duration: function (run) { return run.duration_text; },
    created: function (run) { return run.created; }
  };
  var RUN_LABELS = {
    state: "State", request: "Request", step: "Step", agent: "Agent", blocker: "Blocked by",
    created: "Created", duration: "Duration"
  };
  var STEP_FIELDS = {
    current: function (step) { return step.current ? "(current)" : ""; },
    status: function (step) { return step.status; },
    attempts: function (step) {
      return String(step.attempt_count || 0) + " (" +
        (step.current_attempt !== null && step.current_attempt !== undefined
          ? step.current_attempt : "-") + ")";
    },
    duration: function (step) { return step.duration_text; },
    started: function (step) { return { time: step.started }; },
    finished: function (step) { return { time: step.finished }; },
    choice: function (step) { return step.choice_text || "not recorded"; }
  };
  var TASK_FIELDS = {
    task: function (task) { return task.task; },
    status: function (task) { return task.status; },
    agent: function (task) { return task.agent; },
    worktree: function (task) { return task.worktree; },
    message: function (task) { return task.message; }
  };
  var TASK_LABELS = {
    task: "Task", status: "Status", agent: "Agent", worktree: "Worktree",
    message: "Message"
  };

  /* Write each field of one row into its cell. Only `textContent` and the one
   * `data-utc` attribute are written, so focus, selection and scroll stay. */
  function patchRow(row, fields, data) {
    Object.keys(fields).forEach(function (name) {
      var cell = row.querySelector('[data-field="' + name + '"]');
      if (!cell) {
        return;
      }
      var value = fields[name](data);
      if (value === null) {
        return;
      }
      if (typeof value === "object") {
        patchTime(cell, value.time);
      } else {
        text(cell, value);
        if (name === "status" || name === "state") {
          cell.setAttribute("data-status", value);
        }
      }
    });
  }

  /* The child of ``parent`` whose attribute equals ``key``. Compared in script, so
   * a key with a quote or a bracket can never break a selector. */
  function keyed(parent, tag, attribute, key) {
    var found = null;
    Array.prototype.forEach.call(parent.children, function (child) {
      if (found === null && child.tagName.toLowerCase() === tag &&
          child.getAttribute(attribute) === key) {
        found = child;
      }
    });
    return found;
  }

  /* Keep the rows of a table body in the payload's order: a row that exists is
   * patched, a new one is inserted at its place, and the placeholder row goes. */
  function reconcileRows(body, keyName, items, keyOf, build, fields) {
    var empty = body.querySelector("tr[data-empty]");
    if (empty && items.length) {
      body.removeChild(empty);
    }
    items.forEach(function (item, index) {
      var key = keyOf(item);
      var row = keyed(body, "tr", keyName, key);
      if (!row) {
        row = build(item, key);
        row.setAttribute(keyName, key);
      }
      var rows = body.querySelectorAll("tr[" + keyName + "]");
      if (rows[index] !== row) {
        body.insertBefore(row, rows[index] || null);
      }
      patchRow(row, fields, item);
    });
  }

  function fieldCells(row, names) {
    names.forEach(function (name) {
      var cell = document.createElement("td");
      cell.setAttribute("data-field", name);
      row.appendChild(cell);
    });
    return row;
  }

  function buildRunRow(run) {
    var row = document.createElement("tr");
    fieldCells(row, ["state"]);
    var first = document.createElement("td");
    first.className = "id";
    first.setAttribute("data-label", "Run");
    var link = element("a", "", run.id);
    link.setAttribute("href", "/runs/" + encodeURIComponent(run.id));
    first.appendChild(link);
    first.appendChild(document.createTextNode(" "));
    var kind = element("span", "unit");
    kind.setAttribute("data-field", "kind");
    first.appendChild(kind);
    row.appendChild(first);
    fieldCells(row, ["request", "step", "agent", "blocker", "created", "duration", "action"]);
    Object.keys(RUN_LABELS).forEach(function (name) {
      var cell = row.querySelector('[data-field="' + name + '"]');
      cell.setAttribute("data-label", RUN_LABELS[name]);
      if (name === "duration") {
        cell.className = "num";
      }
    });
    row.querySelector('[data-field="action"]').className = "act";
    row.querySelector('[data-field="state"]').setAttribute("data-state-for", run.id);
    return row;
  }

  /* `R-OG-54.1`: a run that waits shows the number of its open questions as a link to
   * them on the Questions page, and never a question. `R-OG-57.1`: a run that is not
   * finished carries `Mark failed`, built here as the server builds it. */
  function patchRunExtras(row, run) {
    var cell = row.querySelector('[data-field="blocker"]');
    if (cell) {
      if (run.questions) {
        var link = cell.querySelector("a");
        if (!link) {
          cell.textContent = "";
          link = element("a", "", run.blocker);
          link.setAttribute("data-journey", "open-questions");
          cell.appendChild(link);
        }
        link.setAttribute("href", "/questions#run-" + encodeURIComponent(run.id));
        text(link, run.blocker);
      } else {
        text(cell, run.blocker);
      }
    }
    if (run.waiting) {
      row.setAttribute("data-waiting", "");
    } else {
      row.removeAttribute("data-waiting");
    }
    var action = row.querySelector('[data-field="action"]');
    if (action) {
      var button = action.querySelector("button");
      var markable = run.state !== "completed" && run.state !== "failed";
      if (markable && !button) {
        button = element("button", "action", "Mark failed");
        button.setAttribute("type", "button");
        button.setAttribute("data-action", "fail");
        button.setAttribute("data-run", run.id);
        action.appendChild(button);
      } else if (!markable && button) {
        action.removeChild(button);
      }
    }
  }

  function buildStepRow(step, key) {
    var row = document.createElement("tr");
    var first = document.createElement("td");
    var link = element("a", "", step.name);
    link.setAttribute("href", "/runs/" + key.split("/")[0] + "/steps/" +
      encodeURIComponent(step.name));
    first.appendChild(link);
    first.appendChild(document.createTextNode(" "));
    var marker = element("span", "current");
    marker.setAttribute("data-field", "current");
    first.appendChild(marker);
    row.appendChild(first);
    fieldCells(row, ["status", "attempts", "duration", "started", "finished", "choice"]);
    row.querySelector('[data-field="status"]').setAttribute("data-state-for", key);
    row.querySelector('[data-field="choice"]').setAttribute("data-choice-for", key);
    return row;
  }

  function buildTaskRow() {
    return fieldCells(document.createElement("tr"), Object.keys(TASK_FIELDS));
  }

  /* The tasks of a run appear when the plan declares them: the container the page
   * serves empty gets its heading and table the first time a task arrives. */
  function patchTasks(tasks, explanation) {
    var box = document.querySelector("[data-tasks]");
    if (!box || !tasks) {
      return;
    }
    /* `R-OG-81.4`: the serial versus parallel explanation the server computed. */
    if (explanation) {
      var note = box.querySelector('[data-field="tasks-explanation"]');
      if (!note) {
        note = element("p", "", "");
        note.setAttribute("data-field", "tasks-explanation");
        var heading = box.querySelector("h2");
        if (heading && heading.nextSibling) {
          box.insertBefore(note, heading.nextSibling);
        } else {
          box.appendChild(note);
        }
      }
      text(note, explanation);
    }
    var body = box.querySelector("tbody");
    if (!body) {
      if (!tasks.length) {
        return;
      }
      box.appendChild(element("h2", "", "Tasks"));
      var note = element("p", "", "The list is read-only.");
      box.appendChild(note);
      var table = document.createElement("table");
      var head = document.createElement("tr");
      Object.keys(TASK_LABELS).forEach(function (name) {
        var th = element("th", "", TASK_LABELS[name]);
        th.setAttribute("scope", "col");
        head.appendChild(th);
      });
      var thead = document.createElement("thead");
      thead.appendChild(head);
      table.appendChild(thead);
      body = document.createElement("tbody");
      table.appendChild(body);
      box.appendChild(table);
    }
    reconcileRows(body, "data-task-row", tasks,
      function (task) { return task.task; }, buildTaskRow, TASK_FIELDS);
  }

  /* `R-OG-55`, `R-OG-56`: the Questions page holds forms the person may be typing in, so
   * the poll never rebuilds one. It compares the page's own signature (the open questions
   * and the pending answers, as the server wrote them) with the register's and, when the
   * two differ, shows the notice the server served hidden, with a link to reload. */
  function questionsSignature(payload) {
    var open = (payload.entries || []).map(function (entry) {
      return entry.run_id + "/" + entry.attempt_id + "/" + entry.ordinal;
    }).join(",");
    var pending = (payload.pending || []).map(function (item) { return item.ref; }).join(",");
    return open + "|" + pending;
  }

  function patchQuestions(box, payload) {
    if (!box || !payload) {
      return [];
    }
    if (questionsSignature(payload) === (box.getAttribute("data-signature") || "")) {
      return [];
    }
    /* No reload here: a poll moves neither focus nor scroll. The page says it changed and
     * offers the reload to the person (`R-OG-41.2`). */
    var notice = document.querySelector("[data-questions-changed]");
    if (notice) {
      notice.hidden = false;
    }
    return ["The questions changed; reload the page to see them."];
  }

  /* `R-OG-54.1`: a run's page shows one line with the number of its open questions. */
  function patchQuestionsLine(count, run) {
    var slot = document.querySelector("[data-questions-line]");
    if (!slot) {
      return;
    }
    if (!count) {
      slot.hidden = true;
      slot.textContent = "";
      return;
    }
    var words = count + " open question" + (count === 1 ? "" : "s");
    var link = slot.querySelector("a");
    if (!link) {
      link = element("a", "", words);
      link.setAttribute("data-journey", "open-questions");
      slot.appendChild(link);
    }
    link.setAttribute("href", "/questions#run-" + encodeURIComponent(run));
    text(link, words);
    slot.hidden = false;
  }

  /* The count beside "Questions" in the navigation follows the register (`R-OG-47.3`). */
  function patchBadge(count) {
    var link = document.querySelector('nav a[href="/questions"]');
    if (!link) {
      return;
    }
    var badge = link.querySelector("[data-open-questions-badge]");
    if (!count) {
      if (badge) {
        link.removeChild(badge);
      }
      return;
    }
    if (!badge) {
      badge = element("span", "badge");
      badge.setAttribute("data-open-questions-badge", "");
      badge.appendChild(document.createTextNode(""));
      badge.appendChild(element("span", "sr", " waiting"));
      link.appendChild(document.createTextNode(" "));
      link.appendChild(badge);
    }
    if (badge.firstChild.nodeValue !== String(count)) {
      badge.firstChild.nodeValue = String(count);
    }
  }

  function patchQuestionCount(count) {
    patchBadge(count);
    var slot = document.querySelector("[data-open-questions]");
    var changes = [];
    if (slot) {
      var previous = slot.textContent;
      text(slot, String(count));
      if (previous !== slot.textContent) {
        changes.push("Open questions: " + slot.textContent + ".");
      }
    }
    return changes;
  }

  function endpoint() {
    var path = window.location.pathname;
    if (path === "/") {
      return { url: "/api/runs", shape: "runs" };
    }
    if (path === "/questions") {
      return { url: "/api/hub/questions", shape: "questions" };
    }
    if (path === "/providers") {
      return { url: "", shape: "providers" };
    }
    var matched = path.match(/^\/runs\/([^/]+)$/);
    if (matched) {
      return { url: "/api/runs/" + matched[1], shape: "run", run: matched[1] };
    }
    return null;
  }

  function getJson(url) {
    return window.fetch(url, { headers: { Accept: "application/json" }, cache: "no-store" })
      .then(function (response) {
        if (!response.ok) {
          throw new Error("status " + response.status);
        }
        return response.json();
      });
  }

  /* A poll that fails keeps the last values and says so, with the time of the last
   * one that worked (`R-OG-41.2`): the page never blanks a value it could not read. */
  var lastGood = null;

  function pad2(value) {
    return (value < 10 ? "0" : "") + value;
  }

  function retrying() {
    var when = lastGood
      ? pad2(lastGood.getHours()) + ":" + pad2(lastGood.getMinutes()) : "none yet";
    text(updated, "Last update " + when + ", retrying");
  }

  function succeeded() {
    lastGood = new Date();
    clock();
    renderTimes(document);
  }

  function applyRuns(payload) {
    patchOverview(payload.overview);
    patchMap(payload.map);
    var body = document.querySelector("tbody[data-runs]");
    if (body) {
      reconcileRows(body, "data-run-row", payload.runs,
        function (run) { return run.id; }, buildRunRow, RUN_FIELDS);
      payload.runs.forEach(function (run) {
        var row = keyed(body, "tr", "data-run-row", run.id);
        if (row) {
          patchRunExtras(row, run); patchSortValues(row, run);
        }
      });
      sortRuns(); applyFilter();
    }
    return applyStates(payload.runs.map(function (run) {
      return { key: run.id, state: run.state };
    }), "run");
  }

  /* The slot of the first failed step: the link is rebuilt only when the failed step
   * changes, and the slot is hidden when no step failed. Text enters as text. */
  function patchFailedStep(steps, run) {
    var slot = document.querySelector("[data-failed-step]");
    if (!slot) {
      return;
    }
    var failed = null;
    steps.forEach(function (step) {
      if (failed === null && step.status === "failed") {
        failed = step;
      }
    });
    if (failed === null) {
      slot.hidden = true;
      slot.textContent = "";
      return;
    }
    var href = "/runs/" + encodeURIComponent(run) + "/steps/" + encodeURIComponent(failed.name);
    var link = slot.querySelector("a");
    if (!link || link.getAttribute("href") !== href) {
      slot.textContent = "";
      link = element("a", "", "Step " + failed.name + " failed: read why");
      link.setAttribute("data-journey", "open-failed");
      link.setAttribute("href", href);
      slot.appendChild(link);
    }
    slot.hidden = false;
  }

  /* `R-OG-50.4`: the waiting line shows the time the run resumes, and hides when it does not wait. */
  function patchResume(when) {
    var slot = document.querySelector("[data-resume-line]");
    if (!slot) {
      return;
    }
    if (!when) {
      slot.hidden = true;
      return;
    }
    var stamp = slot.querySelector("time");
    if (!stamp) {
      slot.textContent = "Waiting for the usage limit to reset; the run resumes by itself at ";
      stamp = document.createElement("time");
      slot.appendChild(stamp);
      slot.appendChild(document.createTextNode(". A stop request ends the wait."));
    }
    if (stamp.getAttribute("data-utc") !== String(when)) {
      stamp.setAttribute("data-utc", String(when));
      text(stamp, formatTime(when));
    }
    slot.hidden = false;
  }

  function applyRun(payload, run) {
    var steps = document.querySelector("tbody[data-steps]");
    if (steps) {
      reconcileRows(steps, "data-step-row", payload.steps,
        function (step) { return run + "/" + step.name; }, buildStepRow, STEP_FIELDS);
    }
    patchFailedStep(payload.steps, run);
    var phase = document.querySelector('p > [data-field="phase"]');
    text(phase, payload.run.phase);
    var branch = document.querySelector("[data-branch-for]");
    if (branch && payload.run.branch) {
      text(branch, payload.run.branch);
    }
    patchResume(payload.resume_at);
    patchTasks(payload.tasks, payload.tasks_explanation);
    patchQuestionsLine(payload.open_questions || 0, run);
    var changes = applyStates(payload.steps.map(function (step) {
      return { key: run + "/" + step.name, state: step.status };
    }), "step");
    return changes.concat(applyStates([{ key: run, state: payload.state }], "run"));
  }

  function refresh() {
    var target = endpoint();
    if (!target) {
      return;
    }
    if (target.shape === "providers") {
      /* `R-OG-52.5`: a tick inside the 30 seconds does nothing and does not touch
       * the "Updated" stamp, so the stamp is the time of the last real reading. */
      if (Date.now() - lastUsageRead < USAGE_GAP_MS) {
        return;
      }
      primeUsage();
      return;
    }
    getJson(target.url)
      .then(function (payload) {
        var changes = [];
        if (target.shape === "runs") {
          changes = applyRuns(payload);
          /* The navigation badge follows the register; no question is listed here. */
          return getJson("/api/hub/questions").then(function (hub) {
            return changes.concat(patchQuestionCount(hub.count));
          });
        } else if (target.shape === "run") {
          changes = applyRun(payload, target.run);
        } else {
          changes = patchQuestions(document.querySelector("[data-questions]"), payload)
            .concat(patchQuestionCount(payload.count));
        }
        return changes;
      })
      .then(function (changes) {
        succeeded();
        announce(changes);
      })
      .catch(function () {
        retrying();
      });
  }

  function start() {
    if (timer === null) {
      timer = window.setInterval(refresh, POLL_MS);
    }
  }

  function stop() {
    if (timer !== null) {
      window.clearInterval(timer);
      timer = null;
    }
  }


  /* ---- The Runs page: figures, filter, search and the Agent Activity Map ------------ */

  var lastMap = null;
  var STATE_GROUPS = {
    all: null,
    active: ["running", "stop requested"],
    completed: ["completed"],
    failed: ["failed", "needs inspection", "delivery failed"],
    waiting: "attribute"
  };

  /* The figures of the strip are the store's own counts; the poll writes them as text. */
  function patchOverview(overview) {
    if (!overview) {
      return;
    }
    ["active", "completed", "failed", "waiting"].forEach(function (name) {
      text(document.querySelector('[data-overview="' + name + '"]'), String(overview[name]));
    });
    text(document.querySelector('[data-overview="average"]'),
      overview.average_text === null || overview.average_text === undefined
        ? "none completed" : overview.average_text);
    var cell = document.querySelector("[data-overview-first]");
    if (!cell) {
      return;
    }
    var link = cell.querySelector("a");
    var first = overview.first;
    if (first && link && link.getAttribute("href") === "/runs/" + encodeURIComponent(first.id)) {
      text(cell.querySelector(".unit"), first.reason);
      return;
    }
    while (cell.firstChild) {
      cell.removeChild(cell.firstChild);
    }
    if (first) {
      link = element("a", "", first.id);
      link.setAttribute("data-journey", "open-run");
      link.setAttribute("data-needs-first", "");
      link.setAttribute("href", "/runs/" + encodeURIComponent(first.id));
      cell.appendChild(link);
      cell.appendChild(document.createTextNode(" "));
      cell.appendChild(element("span", "unit", first.reason));
    } else {
      var none = element("span", "unit", "nothing waits for you");
      none.setAttribute("data-needs-first", "");
      cell.appendChild(none);
    }
  }

  /* The filter keeps a row when it holds the typed words and its state is in the chosen group. */
  function applyFilter() {
    var input = document.getElementById("runs-filter");
    var select = document.getElementById("runs-state");
    var body = document.querySelector("tbody[data-runs]");
    if (!input || !body) {
      return;
    }
    var needle = input.value.toLowerCase().split(/\s+/).join(" ").trim();
    var group = select ? STATE_GROUPS[select.value] : null;
    var shown = 0;
    var rows = body.querySelectorAll("tr[data-run-row]");
    Array.prototype.forEach.call(rows, function (row) {
      var cell = row.querySelector('[data-field="state"]');
      var haystack = row.textContent.toLowerCase().split(/\s+/).join(" ");
      /* `waiting` is the overview's own count: a run with an open question or a waiting
       * state, which the row carries as `data-waiting` (`R-OG-54.3`). */
      var inGroup = !group ||
        (group === "attribute" ? row.hasAttribute("data-waiting")
          : cell && group.indexOf(cell.getAttribute("data-status")) !== -1);
      var keep = (!needle || haystack.indexOf(needle) !== -1) && inGroup;
      if (keep) {
        row.removeAttribute("data-row-hidden");
        shown += 1;
      } else {
        row.setAttribute("data-row-hidden", "");
      }
    });
    var note = document.querySelector("[data-filter-empty]");
    if (note) {
      note.hidden = shown !== 0 || rows.length === 0;
    }
    Array.prototype.forEach.call(document.querySelectorAll("[data-filter-state]"), function (figure) {
      figure.setAttribute("aria-pressed",
        select && select.value === figure.getAttribute("data-filter-state") ? "true" : "false");
    });
  }

  function svgNode(parent, tag, attributes) {
    var node = document.createElementNS(parent.namespaceURI, tag);
    Object.keys(attributes || {}).forEach(function (name) {
      node.setAttribute(name, String(attributes[name]));
    });
    return node;
  }

  function shapeNode(parent, state, cx, cy) {
    var shape;
    if (state === "running") {
      shape = svgNode(parent, "circle", { cx: cx, cy: cy, r: 5 });
    } else if (state === "passed") {
      shape = svgNode(parent, "rect", { x: cx - 5, y: cy - 5, width: 10, height: 10 });
    } else if (state === "failed") {
      shape = svgNode(parent, "polygon", {
        points: cx + "," + (cy - 6) + " " + (cx + 6) + "," + (cy + 5) + " " + (cx - 6) + "," + (cy + 5)
      });
    } else if (state === "waiting") {
      shape = svgNode(parent, "polygon", {
        points: cx + "," + (cy - 6) + " " + (cx + 6) + "," + cy + " " + cx + "," + (cy + 6) +
          " " + (cx - 6) + "," + cy
      });
    } else {
      shape = svgNode(parent, "circle", { cx: cx, cy: cy, r: 4.5 });
    }
    shape.setAttribute("class", "shape");
    return shape;
  }

  function nodeSummary(node) {
    return node.state + " \u00b7 " + node.runs.length + " run" + (node.runs.length === 1 ? "" : "s");
  }

  function link(href, label) {
    var anchor = element("a", "", label);
    anchor.setAttribute("href", href);
    return anchor;
  }

  /* The inspection of a node: its runs, steps, errors and the link of each transcript. */
  function buildDetail(node) {
    var list = document.createElement("dl");
    var add = function (name, content) {
      list.appendChild(element("dt", "", name));
      var value = document.createElement("dd");
      value.appendChild(content);
      list.appendChild(value);
    };
    add("State", document.createTextNode(node.state));
    var runs = document.createElement("span");
    node.runs.forEach(function (run) {
      runs.appendChild(link("/runs/" + encodeURIComponent(run), run));
      runs.appendChild(document.createTextNode(" "));
    });
    add("Runs", node.runs.length ? runs : document.createTextNode("none"));
    var steps = document.createElement("ul");
    node.steps.forEach(function (step) {
      var item = document.createElement("li");
      item.appendChild(link("/runs/" + encodeURIComponent(step.run) + "/steps/" +
        encodeURIComponent(step.step), step.run + " " + step.step));
      item.appendChild(document.createTextNode(" " + step.status));
      steps.appendChild(item);
    });
    add("Steps", steps);
    var errors = document.createElement("ul");
    node.errors.forEach(function (error) {
      var item = document.createElement("li");
      item.appendChild(link("/runs/" + encodeURIComponent(error.run) + "/steps/" +
        encodeURIComponent(error.step), error.run + " " + error.step));
      item.appendChild(document.createTextNode(": " + error.text));
      errors.appendChild(item);
    });
    if (!node.errors.length) {
      errors.appendChild(element("li", "", "none recorded"));
    }
    add("Errors", errors);
    return list;
  }

  function fillNode(group, node) {
    var cy = node.y + Math.floor(node.h / 2);
    group.setAttribute("data-status", node.state);
    group.setAttribute("aria-label", node.kind + " " + node.label + ", " + nodeSummary(node));
    var box = group.querySelector("rect.box");
    if (!box) {
      box = svgNode(group, "rect", { "class": "box", rx: 6 });
      group.appendChild(box);
    }
    box.setAttribute("x", node.x);
    box.setAttribute("y", node.y);
    box.setAttribute("width", node.w);
    box.setAttribute("height", node.h);
    var shape = group.querySelector(".shape");
    if (shape) {
      group.removeChild(shape);
    }
    group.appendChild(shapeNode(group, node.state, node.x + 18, cy));
    var labels = group.querySelectorAll("text");
    var name = labels[0] || group.appendChild(svgNode(group, "text", {}));
    var state = labels[1] || group.appendChild(svgNode(group, "text", { "class": "state" }));
    name.setAttribute("x", node.x + 34);
    name.setAttribute("y", cy - 2);
    state.setAttribute("x", node.x + 34);
    state.setAttribute("y", cy + 13);
    text(name, node.label);
    text(state, nodeSummary(node));
  }

  function nodeGroup(svg, node) {
    var found = null;
    Array.prototype.forEach.call(svg.querySelectorAll("g.map-node"), function (group) {
      if (found === null && group.getAttribute("data-node") === node.id) {
        found = group;
      }
    });
    if (!found) {
      found = svgNode(svg, "g", { "class": "map-node", role: "button", tabindex: 0,
        "aria-pressed": "false", "data-node": node.id });
      svg.appendChild(found);
    }
    return found;
  }

  /* The map follows the store: nodes are kept by id and patched, a node that is gone is
   * removed, lines are redrawn, and the open inspection is rebuilt from the same data. */
  function patchMap(map) {
    var box = document.querySelector("[data-map]");
    if (!box || !map) {
      return;
    }
    lastMap = map;
    var svg = box.querySelector("[data-map-svg]");
    var empty = box.querySelector("[data-map-empty]");
    if (empty) {
      empty.hidden = map.nodes.length > 0;
    }
    if (svg) {
      svg.hidden = map.nodes.length === 0;
      svg.setAttribute("viewBox", "0 0 " + map.width + " " + map.height);
      Array.prototype.forEach.call(svg.querySelectorAll("text.map-col, path.map-link"), function (old) {
        svg.removeChild(old);
      });
      var first = svg.firstChild;
      map.columns.forEach(function (column) {
        var title = svgNode(svg, "text", { "class": "map-col", x: column.x, y: 14 });
        title.textContent = column.title + (column.more ? " (+" + column.more + " more)" : "");
        svg.insertBefore(title, first);
      });
      map.links.forEach(function (edge) {
        var path = svgNode(svg, "path", { "class": "map-link", d: edge.d,
          "data-status": edge.state, "data-from": edge.from, "data-to": edge.to });
        svg.insertBefore(path, first);
      });
      var wanted = {};
      map.nodes.forEach(function (node) {
        wanted[node.id] = true;
        fillNode(nodeGroup(svg, node), node);
      });
      Array.prototype.forEach.call(svg.querySelectorAll("g.map-node"), function (group) {
        if (!wanted[group.getAttribute("data-node")]) {
          svg.removeChild(group);
        }
      });
    }
    var items = box.querySelector("[data-map-list]");
    if (items) {
      while (items.firstChild) {
        items.removeChild(items.firstChild);
      }
      map.nodes.forEach(function (node) {
        var item = document.createElement("li");
        item.setAttribute("data-node-item", node.id);
        var chip = element("span", "chip", node.kind + " " + node.label);
        chip.setAttribute("data-status", { waiting: "waiting for you", passed: "completed" }[node.state] || node.state);
        item.appendChild(chip);
        item.appendChild(buildDetail(node));
        items.appendChild(item);
      });
    }
    showInspection(box);
  }

  /* The open node's panel, rebuilt from the latest map; closed when its node is gone. */
  function showInspection(box) {
    var panel = box.querySelector("[data-inspect]");
    var selected = box.getAttribute("data-selected");
    var node = null;
    if (selected && lastMap) {
      lastMap.nodes.forEach(function (item) {
        if (item.id === selected) {
          node = item;
        }
      });
    }
    Array.prototype.forEach.call(box.querySelectorAll("g.map-node"), function (group) {
      group.setAttribute("aria-pressed", node && group.getAttribute("data-node") === node.id ? "true" : "false");
    });
    if (!panel) {
      return;
    }
    while (panel.firstChild) {
      panel.removeChild(panel.firstChild);
    }
    if (!node) {
      panel.hidden = true;
      return;
    }
    panel.appendChild(element("h3", "", node.kind + " " + node.label));
    panel.appendChild(buildDetail(node));
    panel.hidden = false;
  }

  function chooseNode(group) {
    var box = document.querySelector("[data-map]");
    var id = group.getAttribute("data-node");
    box.setAttribute("data-selected", box.getAttribute("data-selected") === id ? "" : id);
    if (lastMap) {
      showInspection(box);
      announce([box.getAttribute("data-selected")
        ? "Inspecting " + id + "." : "Inspection of " + id + " closed."]);
      return;
    }
    getJson("/api/runs").then(function (payload) {
      patchMap(payload.map);
    }).catch(function () {
      announce(["The map could not be read; try again."]);
    });
  }

  document.addEventListener("click", function (event) {
    var group = event.target.closest ? event.target.closest("g.map-node") : null;
    if (group) {
      chooseNode(group);
    }
  });
  document.addEventListener("keydown", function (event) {
    var group = event.target.closest ? event.target.closest("g.map-node") : null;
    if (group && (event.key === "Enter" || event.key === " ")) {
      event.preventDefault();
      chooseNode(group);
    }
  });

  /* The search of the navigation: on the Runs page it is the filter; elsewhere it opens the
   * Runs page already filtered. */
  var finder = document.getElementById("find");
  var runsFilter = document.getElementById("runs-filter");
  var runsState = document.getElementById("runs-state");
  if (runsFilter) {
    runsFilter.addEventListener("input", function () {
      if (finder) {
        finder.value = runsFilter.value;
      }
      applyFilter();
    });
    if (finder && runsFilter.value) {
      finder.value = runsFilter.value;
    }
  }
  if (runsState) {
    runsState.addEventListener("change", applyFilter);
  }
  if (finder) {
    finder.addEventListener("input", function () {
      if (runsFilter) {
        runsFilter.value = finder.value;
        applyFilter();
      }
    });
    finder.addEventListener("keydown", function (event) {
      if (event.key === "Enter" && !runsFilter) {
        event.preventDefault();
        window.location.assign("/?q=" + encodeURIComponent(finder.value));
      }
    });
  }
  applyFilter();

  /* One confirmation, one action. The dialog opens on Cancel - the safe choice -
   * and closing it returns focus to the button that opened it (`R-OG-8.1`). */
  var dialog = document.getElementById("confirm");
  var pending = null;
  var trigger = null;

  function openConfirm(button) {
    if (!dialog) {
      /* `R-OG-22.2`: a control whose dialog is missing says so on the page and
       * never fails silently. The page carries the dialog (`dialog_block`), so
       * this is the sentence a broken page owes the person who clicked. */
      announce(["This page cannot act: its confirmation dialog is missing."]);
      return;
    }
    trigger = button;
    var from = button.getAttribute("data-name-from");
    var fromField = from ? document.getElementById(from) : null;
    if (from && (!fromField || !fromField.value.trim())) {
      announce(["Type the name of the model to download first."]);
      return;
    }
    pending = {
      run: button.getAttribute("data-run"),
      verb: button.getAttribute("data-action"),
      step: button.getAttribute("data-step"),
      scope: button.getAttribute("data-scope"),
      name: fromField ? fromField.value.trim() : button.getAttribute("data-name"),
      size: button.getAttribute("data-size"),
      attempt: button.getAttribute("data-attempt"),
      ordinal: button.getAttribute("data-ordinal"),
      refs: button.getAttribute("data-refs"),
      mode: button.value
    };
    var copy = document.getElementById("confirm-copy");
    offerUpdate(button);
    if (pending.verb === "test" && button.getAttribute("data-client")) {
      text(copy, "Test provider " + pending.name + "?" + (button.getAttribute("data-command")
        ? " An update installs the latest version of its client on this machine." : ""));
    } else if (pending.verb === "fail") {
      /* `R-OG-57.1`: the confirmation names the run. */
      text(copy, "Confirm marking run " + pending.run + " as failed? Its open questions are " +
        "withdrawn; retry stays possible.");
    } else if (pending.verb === "answer") {
      text(copy, "Confirm saving your answer to Q" + pending.ordinal + " of run " +
        pending.run + "?");
    } else if (pending.verb === "unanswer") {
      text(copy, "Confirm removing your answer to Q" + pending.ordinal + " of run " +
        pending.run + "?");
    } else if (pending.scope === "consult") {
      /* `R-OG-59.1`: the confirmation repeats what leaves this machine and for whom. */
      text(copy, "Confirm sending this to " + (consultPlan ? consultPlan.provider + " through " +
        consultPlan.agent : "the agent") + "? " + (consultPlan ? consultPlan.summary : ""));
    } else if (pending.scope === "bugfix") {
      text(copy, "Confirm the launch of one bug-fix run with the pending answers?");
    } else if (pending.scope === "launch") {
      text(copy, "Confirm the launch of one run?");
    } else if (pending.scope === "providers") {
      text(copy, "Confirm reading the usage of every provider?");
    } else if (pending.verb === "mode") {
      text(copy, "Confirm the authentication mode " + pending.mode +
        " for provider " + pending.name + "?");
    } else if (pending.scope === "model" && pending.verb === "uninstall") {
      /* `R-OG-60.3`: the destructive action says what it destroys. */
      text(copy, "Confirm uninstall of model " + pending.name +
        "? This deletes the model from this machine.");
    } else if (pending.scope && pending.name) {
      /* The confirmation names the model and, for a download, its gigabytes
       * (`R-OG-13.3`). Nothing acts without it. */
      text(copy, "Confirm " + pending.verb + " for " +
        (pending.scope === "model" ? "model " : "provider ") + pending.name +
        (pending.size ? " (" + pending.size + ")" : "") + "?");
    } else {
      text(copy, "Confirm " + pending.verb + " for run " + pending.run + "?");
    }
    dialog.showModal();
    var cancel = document.getElementById("confirm-cancel");
    if (cancel) {
      cancel.focus();
    }
  }

  /* `R-OG-79.2`: "Test" names the client, its path and the exact command, and offers
   * `Test only` beside `Update and test`; a client with no command only tests. Every other
   * confirmation has the dialog's two buttons. */
  function offerUpdate(button) {
    var accept = document.getElementById("confirm-accept");
    var alternative = document.getElementById("confirm-alt");
    var detail = document.getElementById("confirm-detail");
    accept.hidden = false;
    accept.removeAttribute("data-verb");
    text(accept, "Confirm");
    if (!alternative || !detail) {
      return;
    }
    alternative.hidden = detail.hidden = true;
    var client = button.getAttribute("data-client");
    if (button.getAttribute("data-action") !== "test" || !client) {
      return;
    }
    var command = button.getAttribute("data-command");
    var rows = [["Client", client], ["Path", button.getAttribute("data-path")],
      command ? ["Command", command] : ["Update", button.getAttribute("data-note")]];
    detail.textContent = "";
    rows.forEach(function (row) {
      detail.appendChild(element("dt", "", row[0]));
      detail.appendChild(element("dd", "", row[1]));
    });
    alternative.hidden = detail.hidden = false;
    if (command) {
      text(accept, "Update and test");
      accept.setAttribute("data-verb", "update");
    } else {
      accept.hidden = true;
    }
  }

  function closeConfirm() {
    if (dialog) {
      dialog.close();
    }
    if (trigger) {
      trigger.focus();
    }
  }

  /* `R-OG-39.3`: a usage window is a label, its percentage in text, a horizontal
   * `<meter>` and its reset. `<meter>` carries its value as attributes, so the
   * page needs no inline style (`SEC-39f`). A value outside 0..100 draws no bar. */
  function windowNode(win) {
    var line = element("p", "usage");
    line.setAttribute("data-window", win.name);
    var percent = win.percent;
    var inRange = typeof percent === "number" && percent >= 0 && percent <= 100;
    if (win.exhausted) {
      line.className = "usage exhausted";
      line.setAttribute("data-level", "critical");
      line.textContent = win.name + " exhausted, refused " + (win.refused || "-") + ".";
      return line;
    }
    if (!inRange) {
      line.className = "usage out-of-range";
      line.textContent = win.name + ": " + percent +
        "% used. Outside 0 to 100, so no gauge is drawn.";
    } else {
      /* `R-OG-58.2`: the same levels and words the server writes. */
      var level = percent >= 95 ? "critical" : (percent >= 80 ? "high" : "ok");
      var word = percent >= 100 ? "exhausted"
        : (percent >= 95 ? "almost exhausted" : (percent >= 80 ? "high usage" : ""));
      line.setAttribute("data-level", level);
      line.appendChild(document.createTextNode(win.name + ": " + percent + "% used"));
      line.appendChild(document.createTextNode(" "));
      var bar = element("meter", "usage-meter", percent + "%");
      bar.setAttribute("data-level", level);
      bar.setAttribute("role", "meter");
      bar.setAttribute("min", "0");
      bar.setAttribute("max", "100");
      bar.setAttribute("value", String(percent));
      line.appendChild(bar);
      if (word) {
        line.appendChild(document.createTextNode(" "));
        line.appendChild(element("strong", "usage-level", word));
      }
    }
    if (win.reset_at) {
      line.appendChild(document.createTextNode(" Resets "));
      var when = document.createElement("time");
      when.setAttribute("data-utc", win.reset_at);
      line.appendChild(when);
      line.appendChild(document.createTextNode("."));
    } else if (win.reset) {
      line.appendChild(document.createTextNode(
        " Resets " + win.reset + ", as the CLI wrote it."));
    }
    return line;
  }

  /* A reading that states a window redraws that one card's usage container. A read
   * that states nothing leaves the card as it was: a failed read never blanks a
   * measured value (`R-OG-20.5`'s rule, applied here). */
  function renderPlan(slug, reading) {
    var plan = document.querySelector('[data-plan-for="' + slug + '"]');
    if (plan && reading) {
      text(plan, "Plan: " + (reading.plan || "not reported") + ". Pay-as-you-go: " +
        (reading.payg || "not reported") + ".");
    }
  }

  /* `R-OG-78.4`: what "Test" answered - the count and the list under "Details of the report",
   * or one `Error: ` line with the source and reason, the old list left as it was. */
  function renderModels(slug, reply) {
    var slot = document.querySelector('[data-count-for="' + slug + '"]');
    if (reply.code !== "ok") {
      var why = " Error: " + String(reply.reason || reply.error || reply.code).replace(/\.+$/, "") +
        "." + (reply.read_at ? " The list of " + formatTime(reply.read_at) + " is kept." : "");
      text(slot, why);
      announce([slug + ":" + why]);
      return;
    }
    var note = ["openrouter", "qwen", "kimi"].indexOf(slug) === -1
      ? "" : " No agent of this console uses this list.";
    text(slot, " " + reply.count + " models detected." + note);
    announce([reply.count + " models detected."]);
    var box = document.querySelector('[data-usage-windows="' + slug + '"]');
    if (!box) {
      return;
    }
    var details = box.querySelector("details.usage-notes");
    if (!details) {
      details = element("details", "usage-notes");
      details.appendChild(element("summary", "", "Details of the report"));
      box.appendChild(details);
    }
    var list = details.querySelector("[data-models-list]");
    if (list) {
      details.removeChild(list);
    }
    list = element("div", "model-report");
    list.setAttribute("data-models-list", "");
    var source = element("p", "", "Models from " + reply.source + ", read ");
    var stamp = document.createElement("time");
    stamp.setAttribute("data-utc", reply.read_at);
    source.appendChild(stamp);
    source.appendChild(document.createTextNode("."));
    list.appendChild(source);
    var items = element("ul");
    reply.models.forEach(function (model) {
      items.appendChild(element("li", "", model +
        (reply.recommended.indexOf(model) === -1 ? "" : " (recommended)")));
    });
    list.appendChild(items);
    details.appendChild(list);
    renderTimes(box);
  }

  function renderUsage(slug, reading) {
    renderPlan(slug, reading);
    var box = document.querySelector('[data-usage-windows="' + slug + '"]');
    if (!box || !reading || !(reading.windows || []).length) {
      return;
    }
    /* `R-OG-52.6`: the bars first; the version, the source and the notices the CLI
     * printed are collapsed in one block after them, as the served card draws it. */
    var nodes = reading.windows.map(windowNode);
    var details = element("details", "usage-notes");
    details.appendChild(element("summary", "", "Details of the report"));
    details.appendChild(element("p", "cli-version",
      "CLI version " + (reading.cli_version || "not reported") + "."));
    var source = element("p", "usage-source", "Read from " + reading.source + " at ");
    var stamp = document.createElement("time");
    stamp.setAttribute("data-utc", reading.read_at || "");
    source.appendChild(stamp);
    source.appendChild(document.createTextNode("."));
    details.appendChild(source);
    (reading.notices || []).forEach(function (notice) {
      details.appendChild(element("p", "usage-notice", notice));
    });
    nodes.push(details);
    var listed = box.querySelector("[data-models-list]");
    if (listed) {
      details.appendChild(listed);
    }
    var open = box.querySelector("details.usage-notes");
    if (open && open.open) {
      details.open = true;
    }
    while (box.firstChild) {
      box.removeChild(box.firstChild);
    }
    nodes.forEach(function (node) { box.appendChild(node); });
    renderTimes(box);
  }

  /* `R-OG-39.1`: the one "Read usage" of the page asks each provider once, with
   * the confirmation the click carried (`R-OG-17.1`). */
  function readAllUsage() {
    var state = document.querySelector("[data-usage-all]");
    var cards = document.querySelectorAll("article[data-provider]");
    var done = 0;
    text(state, " Reading " + cards.length + " providers.");
    Array.prototype.forEach.call(cards, function (card) {
      var slug = card.getAttribute("data-provider");
      window.fetch("/api/providers/" + encodeURIComponent(slug) + "/usage", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ confirm: true })
      })
        .then(function (response) { return response.json(); })
        .then(function (reply) { renderUsage(slug, reply.reading); })
        .catch(function () { /* the card keeps its reading */ })
        .then(function () {
          done += 1;
          text(state, done === cards.length
            ? " Read " + cards.length + " providers."
            : " Reading " + cards.length + " providers.");
          announce(["Usage read for " + done + " of " + cards.length + " providers."]);
        });
    });
  }

  function reportProvider(reply) {
    if (pending.verb === "update") {
      if (reply.code === "ok") {
        window.location.reload();
        return;
      }
      var line = document.querySelector('[data-count-for="' + pending.name + '"]');
      var why = " " + String(reply.error || reply.code);
      if (line) {
        text(line, why);
      }
      announce([pending.name + ":" + why]);
      return;
    }
    if (pending.verb === "test") {
      renderModels(pending.name, reply);
      return;
    }
    if (reply.code === "ok" && reply.mode) {
      var modeSlot = document.querySelector('[data-mode-for="' + pending.name + '"]');
      if (modeSlot) {
        text(modeSlot, " Authentication set to " + reply.mode + ".");
      }
      announce(["Provider " + pending.name + " now uses " + reply.mode + "."]);
      return;
    }
    if (reply.code === "ok" && reply.selected) {
      var chosen = document.querySelector('[data-selected-for="' + reply.selected + '"]');
      if (chosen) {
        text(chosen, " Selected for this console.");
      }
      announce(["Provider " + reply.selected + " is selected for this console."]);
      return;
    }
    if (reply.code === "ok" && reply.reading) {
      announce([pending.name + " usage read: " +
        (reply.reading.windows || []).length + " windows."]);
      return;
    }
    announce(["The provider action answered " + reply.code + "."]);
  }

  /* A model action runs on after its reply: the page is read again until none is busy. */
  if (document.querySelector("[data-model-busy]")) {
    window.setTimeout(function () { window.location.reload(); }, 5000);
  }

  function reportModel(reply) {
    var slot = document.getElementById("model-result");
    if (reply.code === "ok" && reply.record) {
      /* `R-OG-35.3`: the list is read again after each action. The page is loaded
       * again from the console, so the table shows what the action left. */
      window.location.reload();
      return;
    }
    if (slot) {
      text(slot, "The action could not act: " +
        String(reply.error || reply.code).replace(/\.+$/, "") + ".");
    }
    announce(["The model action answered " + reply.code + "."]);
  }

  /* `R-OG-20.2`, `R-OG-62.2`: the pair of each step. With `Same model for all steps` on (the
   * default) the one pair of the form goes to every step; off, each step's own control is read.
   * The launch and the summary both read this, so the summary names what the run records. An
   * empty value is "not recorded", which the console accepts. */
  function sameForAll() {
    var box = document.getElementById("apply-to-all");
    return !box || box.checked;
  }

  function stepChoices() {
    var choices = {};
    var agent = document.getElementById("agent-all");
    var model = document.getElementById("model-all");
    var selectors = document.querySelectorAll("[data-choice][data-step]");
    Array.prototype.forEach.call(selectors, function (control) {
      var step = control.getAttribute("data-step");
      var kind = control.getAttribute("data-choice");
      if (!choices[step]) {
        choices[step] = {};
      }
      choices[step][kind] = sameForAll() && agent
        ? (kind === "agent" ? agent.value : (model ? model.value : ""))
        : control.value;
    });
    return choices;
  }

  /* `R-OG-20.6`: the closed section posts nothing unless a person filled a role
   * in. A role counts as set when its model field carries a value; a row whose
   * agent moved but whose model is empty still posts its agent, so a choice of
   * agent alone is never dropped. */
  function roleChoices() {
    var controls = document.querySelectorAll("[data-role][data-role-part]");
    var roles = {};
    Array.prototype.forEach.call(controls, function (control) {
      var role = control.getAttribute("data-role");
      var part = control.getAttribute("data-role-part");
      if (!roles[role]) {
        roles[role] = {};
      }
      roles[role][part] = control.value;
    });
    Array.prototype.forEach.call(Object.keys(roles), function (role) {
      if (!roles[role].model) {
        delete roles[role];
      }
    });
    return roles;
  }

  function updateRoleCount() {
    var slot = document.querySelector("[data-role-count]");
    if (!slot) {
      return;
    }
    text(slot, String(Object.keys(roleChoices()).length));
  }

  Array.prototype.forEach.call(
    document.querySelectorAll("[data-role][data-role-part]"),
    function (control) {
      control.addEventListener("input", updateRoleCount);
      control.addEventListener("change", updateRoleCount);
    }
  );

  /* `F24`: a value written by a script fires no `change`, so the step's list, its
   * reading time and its Refresh are kept here, on the agent just written - a
   * model chosen afterwards would otherwise come from the previous agent's
   * catalogue, and the launch would refuse it by name (`R-OG-20.5`). */
  function reloadCatalogue(control) {
    var step = control.getAttribute("data-catalogue");
    if (!step) {
      return;
    }
    retargetCatalogue(step, control.value);
    loadCatalogue(step, control.value);
  }

  /* `R-OG-62.2`: `Same model for all steps` off reveals the per-step selectors, each showing the
   * pair it starts from; on again hides them and drops their values. */
  function toggleSameModel() {
    var box = document.getElementById("apply-to-all");
    var picker = document.getElementById("step-picker");
    var agent = document.getElementById("agent-all");
    var model = document.getElementById("model-all");
    if (!box || !picker) {
      return;
    }
    var same = box.checked;
    picker.hidden = same;
    picker.disabled = same;
    Array.prototype.forEach.call(picker.querySelectorAll("[data-choice]"), function (control) {
      if (control.getAttribute("data-choice") === "agent") {
        control.value = same || !agent ? control.options[0].value : agent.value;
        if (!same) {
          reloadCatalogue(control);
        }
      } else {
        control.value = same || !model ? "" : model.value;
      }
    });
    updateLaunchSummary();
  }

  var sameBox = document.getElementById("apply-to-all");
  if (sameBox) {
    sameBox.addEventListener("change", toggleSameModel);
  }

  function reportLaunch(reply) {
    var slot = document.getElementById("launch-result");
    if (reply.code === "ok" && reply.run) {
      if (slot) {
        text(slot, "Launched run " + reply.run + ".");
      }
      /* `R-OG-20.1`: the window that launched the run follows it. */
      window.location.assign("/runs/" + encodeURIComponent(reply.run));
      return;
    }
    if (slot) {
      text(slot, "The launch could not act: " + (reply.error || reply.code) + ".");
    }
    announce(["The launch answered " + reply.code + "."]);
  }

  /* `R-OG-48.4`: the summary above the launch control says what the form will send. */
  function updateLaunchSummary() {
    var box = document.querySelector("[data-launch-summary]");
    if (!box) {
      return;
    }
    var value = function (id) {
      var field = document.getElementById(id);
      return field ? field.value : "";
    };
    var set = function (key, words) {
      text(box.querySelector('[data-summary="' + key + '"]'), words);
    };
    var typed = value("launch-request").trim();
    set("summary-source", typed
      ? "your typed request (" + typed.length + " characters)"
      : "the spec file spec/" + value("launch-spec"));
    set("summary-phase", value("launch-phase") || "dev");
    var project = document.getElementById("launch-project");
    set("summary-project", project && project.value
      ? project.options[project.selectedIndex].text : "the console's own checkout");
    var deliver = document.getElementById("launch-deliver");
    set("summary-deliver", deliver && !deliver.checked
      ? "none: the run stops before it merges" : "merge and release at the end");
    var parallel = document.getElementById("launch-max-parallel");
    set("summary-parallel", parallel && parallel.value ? parallel.value : "20");
    var branch = document.getElementById("launch-branch");
    set("summary-branch", branch && branch.value.trim()
      ? branch.value.trim() : "task/<id>, derived by the console from the request");
    set("summary-choices", stepsSummary());
    warnAllowance(box);
  }

  /* `R-OG-62.3`: the pair of each step, grouped when equal; a model the agent picks itself says
   * so with the agent's name. Same words as the server's `steps_summary`. */
  var NUMBER_WORDS = { 1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six" };

  function stepsSummary() {
    var choices = stepChoices();
    var order = [];
    var groups = {};
    Object.keys(choices).forEach(function (step) {
      var pair = choices[step];
      var key = JSON.stringify([pair.agent || "", pair.model || ""]);
      if (!groups[key]) {
        groups[key] = { pair: pair, steps: [] };
        order.push(key);
      }
      groups[key].steps.push(step);
    });
    var words = function (pair) {
      return (pair.agent || "the agent") + " \u00b7 " +
        (pair.model ? pair.model : "model chosen by " + (pair.agent || "the agent"));
    };
    if (order.length === 1) {
      var only = groups[order[0]];
      return "all " + (NUMBER_WORDS[only.steps.length] || String(only.steps.length)) +
        " steps: " + words(only.pair);
    }
    return order.map(function (key) {
      return groups[key].steps.join(", ") + ": " + words(groups[key].pair);
    }).join("; ");
  }

  /* `R-OG-60.1`: warn when a chosen agent has no allowance left, from the reading the page was
   * served with (`data-usage-full`); nothing is measured here. */
  function warnAllowance(box) {
    var note = box.querySelector("[data-allowance-warning]");
    if (!note) {
      return;
    }
    var full = (box.getAttribute("data-allowance-full") || "")
      .split(",").filter(Boolean);
    var choices = stepChoices();
    var used = {};
    Object.keys(choices).forEach(function (step) { used[choices[step].agent] = true; });
    var hit = full.filter(function (agent) { return used[agent]; });
    note.hidden = hit.length === 0;
    text(note, hit.length
      ? "Warning: " + hit.join(", ") + " has no allowance left in its current window."
      : "");
  }

  if (document.querySelector("[data-launch-summary]")) {
    updateLaunchSummary();
    document.addEventListener("input", updateLaunchSummary);
    document.addEventListener("change", updateLaunchSummary);
  }

  function launchFlow() {
    var spec = document.getElementById("launch-spec");
    var phase = document.getElementById("launch-phase");
    var branch = document.getElementById("launch-branch");
    var typed = document.getElementById("launch-request");
    var deliver = document.getElementById("launch-deliver");
    var project = document.getElementById("launch-project");
    var parallel = document.getElementById("launch-max-parallel");
    window.fetch("/api/flows", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        spec: spec ? spec.value : "",
        request: typed ? typed.value : "",
        /* `R-OG-29`: unchecked is the only way to send `deliver: false`. */
        deliver: deliver ? deliver.checked : true,
        project: project ? project.value : "",
        max_parallel: parallel ? parallel.value : "",
        phase: phase ? phase.value : "dev",
        /* `R-OG-21.1`: the Branch field and `--branch` are one path. */
        branch: branch ? branch.value : "",
        choices: stepChoices(),
        roles: roleChoices(),
        confirm: true
      })
    })
      .then(function (response) { return response.json(); })
      .then(reportLaunch)
      .catch(function () {
        announce(["The launch could not be sent."]);
      });
  }

  function applyAction() {
    if (!pending) {
      return;
    }
    if (pending.scope === "consult") {
      sendConsultation();
      return;
    }
    if (pending.scope === "bugfix") {
      launchBugfix();
      return;
    }
    if (pending.scope === "launch") {
      launchFlow();
      return;
    }
    if (pending.scope === "model") {
      window.fetch("/api/ollama/models/" + encodeURIComponent(pending.name) + "/action", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ verb: pending.verb, confirm: true })
      })
        .then(function (response) { return response.json(); })
        .then(reportModel)
        .catch(function () {
          announce(["The action could not be sent."]);
        });
      return;
    }
    if (pending.scope === "catalogue") {
      /* `R-OG-20.5`: one agent's catalogue, measured by the service on this
       * explicit Refresh. The typed model is never cleared and no focus moves. */
      window.fetch("/api/catalogue/" + encodeURIComponent(pending.name) + "/action", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ verb: "refresh", confirm: true })
      })
        .then(function (response) { return response.json(); })
        .then(function (reply) {
          var payload = reply.catalogue || {};
          fillCatalogue(pending.step, payload);
          announce([pending.name + " catalogue: " +
            (payload.models || []).length + " models."]);
        })
        .catch(function () {
          announce(["The catalogue could not be read."]);
        });
      return;
    }
    if (pending.scope === "providers") {
      readAllUsage();
      return;
    }
    if (pending.scope === "provider") {
      var suffix = pending.verb === "usage" ? "/usage" : "/action";
      var body = pending.verb === "usage"
        ? { confirm: true }
        : { verb: pending.verb, confirm: true };
      if (pending.verb === "mode") {
        body.mode = pending.mode;
      }
      window.fetch("/api/providers/" + encodeURIComponent(pending.name) + suffix, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body)
      })
        .then(function (response) { return response.json(); })
        .then(reportProvider)
        .catch(function () {
          announce(["The action could not be sent."]);
        });
      return;
    }
    var body = { verb: pending.verb, confirm: true };
    if (pending.step) {
      body.step = pending.step;
    }
    if (pending.verb === "answer" || pending.verb === "unanswer") {
      body.attempt = parseInt(pending.attempt, 10);
      body.ordinal = parseInt(pending.ordinal, 10);
    }
    if (pending.verb === "answer") {
      /* `R-OG-56.1`: a chosen option, a text, or both, read from the question's own form. */
      var section = trigger ? trigger.closest("section.question") : null;
      var picked = section ? section.querySelector('input[type="radio"]:checked') : null;
      var area = section ? section.querySelector("[data-answer-text]") : null;
      body.choice = picked ? parseInt(picked.value, 10) : null;
      body.text = area ? area.value : "";
    }
    var verb = pending.verb;
    var run = pending.run;
    window.fetch("/api/runs/" + run + "/control", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body)
    })
      .then(function (response) { return response.json(); })
      .then(function (reply) {
        if (reply.code === "ok") {
          reportAction(verb + " on run " + run + ": ok.");
          /* `R-OG-20.5`: the counts, the list and the buttons follow without a manual reload. */
          if (verb === "answer" || verb === "unanswer") {
            window.location.reload();
          } else {
            refresh();
          }
          return;
        }
        reportAction(verb + " on run " + run + " refused: " +
          (reply.reason || reply.code) + (reply.reason ? "" : "."));
      })
      .catch(function () {
        reportAction("The action could not be sent.");
      });
  }

  /* One sentence, in the live region and in the page's own status line when it has one. */
  function reportAction(message) {
    announce([message]);
    var slot = document.querySelector("[data-action-status]");
    if (slot) {
      text(slot, message);
    }
  }

  /* `R-OG-56.3`: the pending answers become one bug-fix run; a refusal is shown with its reason
   * and the answers stay pending. */
  function launchBugfix() {
    var refs = (pending.refs || "").split(",").filter(function (ref) { return ref !== ""; });
    window.fetch("/api/flows", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ bugfix: true, refs: refs, confirm: true })
    })
      .then(function (response) { return response.json(); })
      .then(function (reply) {
        if (reply.code === "ok" && reply.run) {
          reportAction("Bug-fix run " + reply.run + " launched.");
          window.location.assign("/runs/" + encodeURIComponent(reply.run));
          return;
        }
        reportAction("The bug-fix run was not launched: " + (reply.reason || reply.code));
      })
      .catch(function () {
        reportAction("The bug-fix run could not be sent.");
      });
  }

  if (dialog) {
    dialog.addEventListener("close", function () {
      if (trigger) {
        trigger.focus();
      }
    });
  }
  Array.prototype.forEach.call(document.querySelectorAll("button.action"), function (button) {
    if (button.closest("tbody[data-runs]")) {
      return;  /* the rows of the Runs list are rebuilt by the poll: one delegated handler */
    }
    button.addEventListener("click", function () { openConfirm(button); });
  });
  var runsBody = document.querySelector("tbody[data-runs]");
  if (runsBody) {
    runsBody.addEventListener("click", function (event) {
      var button = event.target.closest ? event.target.closest("button.action") : null;
      if (button && runsBody.contains(button)) {
        openConfirm(button);
      }
    });
  }
  /* `R-OG-54.3`: each state figure of the overview filters the list. */
  ["filter-active", "filter-completed", "filter-failed", "filter-waiting"].forEach(function (id) {
    var figure = document.getElementById(id);
    if (!figure) {
      return;
    }
    figure.addEventListener("click", function () {
      var select = document.getElementById("runs-state");
      if (!select) {
        return;
      }
      var key = figure.getAttribute("data-filter-state");
      select.value = select.value === key ? "all" : key;
      applyFilter();
    });
  });
  /* `R-OG-12.2`/`22.1`: the authentication mode is a `<select>` that acts, so it
   * asks for the same one confirmation on change and never on click - opening the
   * list moves no dialog, and a choice a person did not make sends nothing. */
  Array.prototype.forEach.call(document.querySelectorAll("select.action"), function (select) {
    select.addEventListener("change", function () {
      if (select.value === select.getAttribute("data-mode")) {
        return;
      }
      openConfirm(select);
    });
  });
  /* `R-OG-17.1`, `S1-50`: the first two sources of a gauge run on **each load of
   * this page**, once per provider, with no click and no timer. The request is the
   * same-origin POST the read is served on, admitted without a confirmation
   * because a load spends nothing: the service limits it to the CLI's status
   * command and the data the CLI keeps here, and the credentialed source still
   * waits for the one confirmed "Read usage". The page renders the reading it
   * already stored; this fills the slot with what the read answered. */
  var USAGE_GAP_MS = 30000;
  var lastUsageRead = 0;

  /* `R-OG-52.5`: the same read serves the load and the Auto-refresh. It is gated here
   * at 30 seconds and again by the service, so two reads closer than that start one
   * probe. A read in which **no** provider answered says
   * "retrying" and leaves every reading in place (`R-OG-20.5`). */
  function primeUsage() {
    lastUsageRead = Date.now();
    var cards = document.querySelectorAll("article[data-provider]");
    var answered = 0;
    var reads = Array.prototype.map.call(cards, function (card) {
      var slug = card.getAttribute("data-provider");
      var slot = document.querySelector('[data-usage-for="' + slug + '"]');
      return window.fetch("/api/providers/" + encodeURIComponent(slug) + "/usage", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ sources: "auto" })
      })
        .then(function (response) { return response.json(); })
        .then(function (reply) {
          answered += 1;
          if (!slot) {
            return;
          }
          if (reply.code === "ok" && reply.reading && reply.reading.windows.length) {
            renderUsage(slug, reply.reading);
            text(slot, "Read at " + formatTime(reply.reading.read_at) + " from " +
              reply.reading.source + (reply.spawned === false ? " (stored reading)." : "."));
            return;
          }
          if (reply.code === "ok" && reply.spawned === false) {
            text(slot, "Read at this load's interval: the stored reading stands.");
            return;
          }
          text(slot, reply.error ? String(reply.error)
            : "No percentage was read: the CLI gave none and no file held one.");
        })
        .catch(function () {
          if (slot) {
            text(slot, "The host-side write service is unavailable: nothing was read.");
          }
        });
    });
    Promise.all(reads).then(function () {
      if (reads.length && answered === 0) {
        retrying();
        return;
      }
      succeeded();
    });
  }

  /* `R-OG-20.5`: the model field is a combo box fed by the chosen agent's own
   * catalogue. Changing the agent reloads the list from that agent's sidecar.
   * `R-OG-67.2`: choosing an agent also fills its model field with that agent's
   * provider's default, on Launch's single pair, every per-step picker and
   * Consult's picker alike - a deliberate change from this field's earlier
   * "never overwrite a typed value" stance, which R-OG-67.2 supersedes: the
   * default is meant to track the chosen agent on every change, not just the
   * page's first render. */
  function fillCatalogue(step, payload) {
    var slot = document.querySelector('[data-catalogue-for="' + step + '"]');
    if (slot) {
      text(slot, payload.read_at && payload.measured
        ? "Read from " + payload.source + " at " + payload.read_at + "."
        : (payload.reason || ""));
    }
    var field = document.querySelector('[data-catalogue-model="' + step + '"]');
    if (field) {
      fillModels(field, payload);
    }
  }

  /* The model drop-down of one field, rebuilt for the agent just chosen: the catalogue
   * and the provider's default. A role's list starts on "the step's model". */
  function fillModels(field, payload) {
    var models = (payload.models || []).slice();
    var chosen = payload.default || "";
    if (chosen && models.indexOf(chosen) === -1) {
      models.push(chosen);
    }
    var role = field.getAttribute("data-role");
    while (field.firstChild) {
      field.removeChild(field.firstChild);
    }
    var verdicts = payload.verdicts || {};
    /* `R-OG-75.4`: a model judged "Discussions only" is disabled in run pickers only. */
    var runPicker = field.id !== "consult-model";
    function barred(model) {
      return runPicker && verdicts[model] === "Discussions only";
    }
    function add(value, words) {
      var option = document.createElement("option");
      option.value = value;
      option.textContent = words;
      if (verdicts[value]) {
        option.setAttribute("data-verdict", verdicts[value]);
        option.textContent = words + " \u2014 " + verdicts[value];
        option.disabled = barred(value);
      }
      field.appendChild(option);
    }
    if (role) {
      add("", "the step's model");
    } else if (!models.length) {
      add("", "chosen by the agent");
    }
    var recommended = payload.recommended || [];
    models.forEach(function (model) {
      add(model, recommended.indexOf(model) === -1 ? model : model + " (recommended)");
    });
    if (!role && barred(chosen)) {
      chosen = models.filter(function (model) { return !barred(model); })[0] || "";
    }
    field.value = role ? "" : chosen;
    warnModel(field);
  }

  /* `R-OG-75.3`: the warning of "tools only" shows under the field. */
  function warnModel(field) {
    var line = field.id && document.querySelector('[data-warning-for="' + field.id + '"]');
    if (!line) {
      return;
    }
    var option = field.options[field.selectedIndex];
    var verdict = option ? option.getAttribute("data-verdict") : null;
    text(line, verdict && verdict.indexOf("tools only") === 0 ? verdict : "");
  }

  /* `R-OG-80.6`: Launch refreshes a list older than 24 hours, one POST per agent, without a
   * confirmation; the chosen models stay and one sentence says what happened. */
  var staleAsked = {};

  function refreshStale(kind) {
    var notice = document.querySelector("[data-stale-notice]");
    if (!notice || !kind || staleAsked[kind]) {
      return;
    }
    staleAsked[kind] = true;
    var route = "/api/catalogue/" + encodeURIComponent(kind);
    window.fetch(route + "/action", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ verb: "refresh", confirm: true })
    })
      .then(function (response) { return response.json(); })
      .then(function (reply) {
        return reply.catalogue ? reply.catalogue.reason : (reply.error || reply.code);
      })
      .catch(function () { return "The request could not be sent"; })
      .then(function (error) {
        return window.fetch(route, { headers: { Accept: "application/json" }, cache: "no-store" })
          .then(function (response) { return response.json(); })
          .then(function (payload) {
            showRefreshed(kind, payload);
            var sentence = document.createElement("span");
            sentence.textContent = "The model list of " + kind + (error
              ? " is older than 24 hours and could not be refreshed: " +
                String(error).replace(/\.$/, "") + ". It shows the list of " +
                payload.read_at + ". "
              : " was older than 24 hours and was refreshed. ");
            notice.appendChild(sentence);
          });
      })
      .catch(function () { /* the page keeps the lists it has */ });
  }

  /* Every field showing ``kind`` takes the new list and keeps the model already chosen. */
  function showRefreshed(kind, payload) {
    Array.prototype.forEach.call(document.querySelectorAll("select[data-catalogue]"),
      function (select) {
        var step = select.getAttribute("data-catalogue");
        var field = document.querySelector('[data-catalogue-model="' + step + '"]');
        if (select.value !== kind || !field) {
          return;
        }
        var chosen = field.value;
        fillCatalogue(step, payload);
        if (chosen && !Array.prototype.some.call(field.options, function (option) {
          return option.value === chosen;
        })) {
          var option = document.createElement("option");
          option.value = chosen;
          option.textContent = chosen;
          field.appendChild(option);
        }
        field.value = chosen;
      });
  }

  function loadCatalogue(step, kind) {
    if (!step || !kind) {
      return;
    }
    window.fetch("/api/catalogue/" + encodeURIComponent(kind), {
      headers: { Accept: "application/json" }, cache: "no-store"
    })
      .then(function (response) { return response.json(); })
      .then(function (payload) {
        fillCatalogue(step, payload || {});
        if (payload && payload.stale) {
          refreshStale(kind);
        }
      })
      .catch(function () { /* the field keeps what it had */ });
  }

  /* `F21`: the Refresh of a step measures the agent that step shows, not the
   * first agent of the form. The served markup names the step's agent, and this
   * keeps the button in step with the picker when the agent changes, so the
   * click's `data-name` and its route are that step's own. */
  function retargetCatalogue(step, kind) {
    if (!step || !kind) {
      return;
    }
    var button = document.querySelector(
      'button[data-scope="catalogue"][data-step="' + step + '"]'
    );
    if (!button) {
      return;
    }
    button.setAttribute("data-name", kind);
    button.setAttribute("data-route", "/api/catalogue/" + kind + "/action");
  }

  Array.prototype.forEach.call(document.querySelectorAll("select[data-catalogue]"),
    function (select) {
      select.addEventListener("change", function () {
        var step = select.getAttribute("data-catalogue");
        retargetCatalogue(step, select.value);
        loadCatalogue(step, select.value);
      });
    });

  Array.prototype.forEach.call(document.querySelectorAll("select[data-catalogue-model]"),
    function (field) {
      field.addEventListener("change", function () { warnModel(field); });
    });

  var staleNotice = document.querySelector("[data-stale]");
  if (staleNotice) {
    staleNotice.getAttribute("data-stale").split(" ").forEach(refreshStale);
  }

  if (document.querySelector("article[data-provider]")) {
    primeUsage();
  }

  var accept = document.getElementById("confirm-accept");
  if (accept) {
    accept.addEventListener("click", function () {
      pending.verb = accept.getAttribute("data-verb") || pending.verb;
      applyAction();
      closeConfirm();
    });
  }
  var alternativeButton = document.getElementById("confirm-alt");
  if (alternativeButton) {
    alternativeButton.addEventListener("click", function () {
      applyAction();
      closeConfirm();
    });
  }
  /* An update runs on after its reply: the page is read again until it has ended. */
  if (document.querySelector("[data-update-busy]")) {
    window.setTimeout(function () { window.location.reload(); }, 5000);
  }
  var cancelButton = document.getElementById("confirm-cancel");
  if (cancelButton) {
    cancelButton.addEventListener("click", closeConfirm);
  }

  /* A transcript page follows its own step (`R-OG-19.3`): the same projection
   * the console prints is polled, and only the records that arrived are added.
   * Text is written with textContent through `speechNode`, so a mask in the
   * record stays a mask and a planted tag stays text. */
  var transcript = document.getElementById("transcript");

  function speechNode(text, stamp) {
    var line = document.createElement("p");
    line.className = "rt-speech";
    if (stamp) {
      var when = document.createElement("span");
      when.className = "rt-time";
      when.textContent = stamp;
      line.appendChild(when);
      line.appendChild(document.createTextNode(" "));
    }
    var speaker = document.createElement("span");
    speaker.className = "rt-speaker";
    speaker.textContent = "Transcript";
    line.appendChild(speaker);
    line.appendChild(document.createTextNode(" " + text));
    return line;
  }

  function followTranscript() {
    var target = transcript.getAttribute("data-transcript-for") || "";
    var parts = target.split("/");
    if (parts.length !== 2) {
      return;
    }
    var count = parseInt(transcript.getAttribute("data-transcript-count") || "0", 10);
    var url = "/api/runs/" + encodeURIComponent(parts[0]) + "/transcript?step=" +
      encodeURIComponent(parts[1]);
    window.fetch(url, { headers: { Accept: "application/json" }, cache: "no-store" })
      .then(function (response) { return response.ok ? response.json() : null; })
      .then(function (payload) {
        if (!payload || typeof payload.text !== "string") {
          return;
        }
        var lines = payload.text.split("\n").filter(function (line) {
          return line.trim() !== "" && line.indexOf("/") !== -1;
        });
        /* The console's rendering is the source: one appended record is one new
         * tail line, and the header is never a record. */
        var tail = lines.slice(1);
        if (tail.length <= count) {
          return;
        }
        var added = tail.slice(count);
        added.forEach(function (line) { transcript.appendChild(speechNode(line, "")); });
        transcript.setAttribute("data-transcript-count", String(tail.length));
        announce(["The transcript has " + tail.length + " records."]);
      })
      .catch(function () {
        /* A failed poll is left to the next tick. */
      });
  }

  if (transcript) {
    window.setInterval(followTranscript, POLL_MS);
  }

  /* `R-OG-18.1`/`18.2`: eleven choices, the choice remembered, and a cleared
   * storage following the system again. The value is written to `dataset` and
   * nowhere else - no inline style, no inline script (`R-OG-18.3`). */
  var THEME_KEY = "acpgen-theme";
  var theme = document.getElementById("theme");

  function storedTheme() {
    try {
      return window.localStorage.getItem(THEME_KEY) || "system";
    } catch (error) {
      return "system";
    }
  }

  function applyTheme(value) {
    if (value === "system") {
      delete document.documentElement.dataset.theme;
    } else {
      document.documentElement.dataset.theme = value;
    }
  }

  /* `?theme=<id>` is a one-shot override for a screenshot or a link: it applies
   * for this load only, is never stored, and only an id the picker offers counts. */
  function offeredTheme() {
    var wanted = new URLSearchParams(window.location.search).get("theme");
    if (!wanted || wanted === "system") {
      return null;
    }
    var found = Array.prototype.some.call(theme.options, function (option) {
      return option.value === wanted;
    });
    return found ? wanted : null;
  }

  if (theme) {
    theme.value = offeredTheme() || storedTheme();
    applyTheme(theme.value);
    theme.addEventListener("change", function () {
      applyTheme(theme.value);
      try {
        if (theme.value === "system") {
          window.localStorage.removeItem(THEME_KEY);
        } else {
          window.localStorage.setItem(THEME_KEY, theme.value);
        }
      } catch (error) {
        /* Private mode: the choice holds for this page and is not remembered. */
      }
    });
  }

  if (toggle) {
    toggle.addEventListener("click", function () {
      var pressed = toggle.getAttribute("aria-pressed") === "true";
      toggle.setAttribute("aria-pressed", pressed ? "false" : "true");
      if (pressed) {
        stop();
      } else {
        start();
        refresh();
      }
    });
    if (toggle.getAttribute("aria-pressed") === "true") {
      start();
      refresh();
    }
  }

  renderTimes(document);

  document.addEventListener("visibilitychange", function () {
    if (document.hidden) {
      stop();
    } else if (toggle && toggle.getAttribute("aria-pressed") === "true") {
      start();
    }
  });
  /* `R-OG-65`: the Runs list is sorted by `created`, newest first, until a column is chosen.
   * The choice stays through the filters and the poll: every poll writes the payload's order
   * and `sortRuns` puts the chosen one back. A row with no value comes last in both directions.
   * `data-sort` is the sort value of each cell, as the server wrote it (`R-OG-65.2`), so a
   * polled row sorts by the same values as a served one. */
  var runSort = { key: "created", dir: "descending" };
  var NUMERIC_SORT = { state: true, duration: true };

  function patchSortValues(row, run) {
    var keys = run.sort || {};
    Object.keys(keys).forEach(function (name) {
      var cell = name === "run" ? row.querySelector("td.id")
        : row.querySelector('[data-field="' + name + '"]');
      if (cell && cell.getAttribute("data-sort") !== keys[name]) {
        cell.setAttribute("data-sort", keys[name]);
      }
    });
  }

  function sortValue(row, key) {
    var cell = key === "run" ? row.querySelector("td.id")
      : row.querySelector('[data-field="' + key + '"]');
    return cell ? (cell.getAttribute("data-sort") || "") : "";
  }

  function compareRuns(a, b) {
    var key = runSort.key;
    var sign = runSort.dir === "ascending" ? 1 : -1;
    var left = sortValue(a, key);
    var right = sortValue(b, key);
    if (left === "" || right === "") {
      if (left !== right) {
        return left === "" ? 1 : -1;
      }
    } else if (NUMERIC_SORT[key]) {
      var diff = parseFloat(left) - parseFloat(right);
      if (diff !== 0) {
        return sign * diff;
      }
    } else if (left !== right) {
      return sign * (left < right ? -1 : 1);
    }
    /* A tie keeps the default order: newest created first, then by id. */
    var created = sortValue(a, "created");
    var other = sortValue(b, "created");
    if (created !== other) {
      return created < other ? 1 : -1;
    }
    var one = sortValue(a, "run");
    var two = sortValue(b, "run");
    return one === two ? 0 : (one < two ? 1 : -1);
  }

  function sortRuns() {
    var body = document.querySelector("tbody[data-runs]");
    if (!body) {
      return;
    }
    var rows = Array.prototype.slice.call(body.querySelectorAll("tr[data-run-row]"));
    var wanted = rows.slice().sort(compareRuns);
    var changed = wanted.some(function (row, index) { return row !== rows[index]; });
    if (changed) {
      wanted.forEach(function (row) { body.appendChild(row); });
    }
    Array.prototype.forEach.call(document.querySelectorAll("th[data-sort-key]"), function (head) {
      var here = head.getAttribute("data-sort-key") === runSort.key;
      var mark = head.querySelector(".dir");
      var word = head.querySelector("[data-sort-word]");
      if (here) {
        head.setAttribute("aria-sort", runSort.dir);
      } else {
        head.removeAttribute("aria-sort");
      }
      if (mark) {
        mark.textContent = here ? (runSort.dir === "ascending" ? "\u25b2" : "\u25bc") : "";
      }
      if (word) {
        word.textContent = here ? runSort.dir : "";
      }
    });
    var picker = document.getElementById("runs-sort");
    if (picker && picker.value !== runSort.key + ":" + runSort.dir) {
      picker.value = runSort.key + ":" + runSort.dir;
    }
  }

  function chooseSort(key, dir) {
    if (!dir) {
      dir = runSort.key === key && runSort.dir === "ascending" ? "descending" : "ascending";
    }
    runSort = { key: key, dir: dir };
    sortRuns();
  }

  ["sort-state", "sort-run", "sort-request", "sort-step", "sort-agent", "sort-blocker",
    "sort-created", "sort-duration"].forEach(function (id) {
    var button = document.getElementById(id);
    if (button) {
      button.addEventListener("click", function () {
        chooseSort(id.slice(5), null);
      });
    }
  });
  var runsSort = document.getElementById("runs-sort");
  if (runsSort) {
    runsSort.addEventListener("change", function () {
      var parts = runsSort.value.split(":");
      chooseSort(parts[0], parts[1]);
    });
  }

  /* `R-OG-59`: the consultation form. "List what will be sent" sends nothing; Send appears
   * only for a list that was read, asks the shared confirmation, and carries the list's digest. */
  var consultPlan = null;

  function consultRequest(verb) {
    var pages = [];
    var files = [];
    var value = function (id) {
      var node = document.getElementById(id);
      return node ? node.value : "";
    };
    Array.prototype.forEach.call(document.querySelectorAll("[data-consult-page]"), function (box) {
      if (box.checked) { pages.push(box.getAttribute("data-consult-page")); }
    });
    value("consult-files").split("\n").forEach(function (line) {
      if (line.trim()) { files.push(line.trim()); }
    });
    var commands = document.getElementById("consult-commands");
    return {
      verb: verb, agent: value("consult-agent"), model: value("consult-model"),
      question: value("consult-question"), pages: pages, files: files,
      allow_commands: commands ? commands.checked : false
    };
  }

  function consultResult(sentences) {
    var node = document.getElementById("consult-result");
    if (node) { text(node, sentences.join(" ")); }
  }

  function showConsultPlan(reply) {
    var listing = document.getElementById("consult-listing");
    var send = document.getElementById("consult-send");
    if (!reply.plan) {
      consultPlan = null;
      if (send) { send.hidden = true; }
      consultResult([reply.reason || "The list could not be made."]);
      return;
    }
    consultPlan = reply.plan;
    if (listing) {
      listing.textContent = "";
      listing.appendChild(element("p", "", consultPlan.summary));
      var list = element("ul", "");
      consultPlan.items.forEach(function (item) {
        list.appendChild(element("li", "", item.kind + ": " + item.name +
          (item.detail ? " (" + item.detail + ")" : "")));
      });
      listing.appendChild(list);
      listing.hidden = false;
    }
    if (send) { send.hidden = false; send.setAttribute("data-digest", consultPlan.digest); }
    consultResult(["Read the list, then Send."]);
  }

  function post(route, body) {
    return window.fetch(route, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body)
    }).then(function (response) { return response.json(); });
  }

  function sendConsultation() {
    if (!consultPlan) { return; }
    var body = consultRequest("send");
    body.digest = consultPlan.digest;
    body.confirm = true;
    post("/api/consult", body).then(function (reply) {
      if (reply.consultation) {
        window.location.assign("/consult/" + encodeURIComponent(reply.consultation));
        return;
      }
      consultResult([reply.reason || "The consultation was refused."]);
    }).catch(function () { consultResult(["The consultation could not be sent."]); });
  }

  var consultPlanButton = document.getElementById("consult-plan");
  if (consultPlanButton) {
    consultPlanButton.addEventListener("click", function () {
      post("/api/consult", consultRequest("plan")).then(showConsultPlan)
        .catch(function () { consultResult(["The list could not be made."]); });
    });
    /* A changed form is a changed list: Send waits for a new one. */
    ["consult-agent", "consult-model", "consult-question", "consult-files", "consult-commands"].forEach(function (id) {
      var node = document.getElementById(id);
      if (node) {
        node.addEventListener("input", function () {
          consultPlan = null;
          var send = document.getElementById("consult-send");
          if (send) { send.hidden = true; }
        });
      }
    });
  }

  /* `R-OG-71.1`: adding a target git project from the Launch page. "List this path" sends
   * nothing but the path and writes nothing; "Add this project" appears only for a path that
   * was echoed, and carries the echo's own digest so a path that changed since is refused. */
  var projectEcho = null;

  function projectResult(sentence) {
    var node = document.getElementById("project-result");
    if (node) { text(node, sentence); }
  }

  function showProjectPreview(reply) {
    var listing = document.getElementById("project-listing");
    var add = document.getElementById("project-add");
    if (!reply.preview) {
      projectEcho = null;
      if (add) { add.hidden = true; }
      projectResult(reply.error || "The path could not be listed.");
      return;
    }
    projectEcho = reply.preview;
    if (listing) {
      text(listing, "This resolves to: " + projectEcho.path);
      listing.hidden = false;
    }
    if (add) { add.hidden = false; add.setAttribute("data-digest", projectEcho.digest); }
    projectResult("Read the resolved path, then Add this project.");
  }

  function addProject() {
    if (!projectEcho) { return; }
    var pathField = document.getElementById("project-path");
    post("/api/projects", {
      verb: "add", path: pathField ? pathField.value : "",
      digest: projectEcho.digest, confirm: true
    }).then(function (reply) {
      if (reply.project) {
        projectEcho = null;
        var add = document.getElementById("project-add");
        if (add) { add.hidden = true; }
        var listing = document.getElementById("project-listing");
        if (listing) { listing.hidden = true; }
        var select = document.getElementById("launch-project");
        if (select && !select.querySelector('option[value="' + reply.project + '"]')) {
          var option = element("option", "", reply.project);
          option.setAttribute("value", reply.project);
          select.appendChild(option);
        }
        if (select) { select.value = reply.project; }
        if (pathField) { pathField.value = ""; }
        projectResult("Added: " + reply.project);
        return;
      }
      projectResult(reply.error || "The project was refused.");
    }).catch(function () { projectResult("The project could not be added."); });
  }

  var projectPreviewButton = document.getElementById("project-preview");
  if (projectPreviewButton) {
    projectPreviewButton.addEventListener("click", function () {
      var pathField = document.getElementById("project-path");
      post("/api/projects", { verb: "preview", path: pathField ? pathField.value : "" })
        .then(showProjectPreview)
        .catch(function () { projectResult("The path could not be listed."); });
    });
    var projectAddButton = document.getElementById("project-add");
    if (projectAddButton) { projectAddButton.addEventListener("click", addProject); }
    /* A changed path is a changed echo: Add waits for a new one. */
    var projectPathField = document.getElementById("project-path");
    if (projectPathField) {
      projectPathField.addEventListener("input", function () {
        projectEcho = null;
        if (projectAddButton) { projectAddButton.hidden = true; }
      });
    }
  }

  Array.prototype.forEach.call(document.querySelectorAll("button.consult[data-ordinal]"), function (button) {
    button.addEventListener("click", function () {
      var item = button.closest("li.finding");
      var area = item ? item.querySelector("[data-finding-text]") : null;
      var body = {
        verb: "finding", consultation: button.getAttribute("data-consultation"),
        ordinal: parseInt(button.getAttribute("data-ordinal"), 10), confirm: true
      };
      if (button.getAttribute("data-state")) { body.state = button.getAttribute("data-state"); }
      if (area) { body.text = area.value; }
      post("/api/consult", body).then(function (reply) {
        var note = document.querySelector("[data-action-status]");
        if (reply.reason) {
          if (note) { text(note, reply.reason); }
          return;
        }
        if (body.state && item) {
          item.setAttribute("data-state", body.state);
          var label = item.querySelector("[data-finding-state]");
          if (label) { text(label, body.state === "kept" ? "kept" : "dropped"); }
        }
        if (note) { text(note, "Saved."); }
      }).catch(function () {
        var note = document.querySelector("[data-action-status]");
        if (note) { text(note, "The finding could not be saved."); }
      });
    });
  });

  /* `R-OG-63.3`: the map and its list are filtered together by phase and by role. */
  var mapPhase = document.getElementById("map-phase");
  var mapRole = document.getElementById("map-role");
  /* `R-OG-69.2`/`R-OG-69.3`: the 3D view's own playback cutoff, by phase index along the existing
   * time axis. `null` means no run is chosen to replay, so nothing is held back by it. Composes
   * with the phase/role filter above rather than replacing it - the 3D view only, never the 2D
   * map or list (`R-OG-69.7`). */
  var phaseOrder = [];
  var playbackLimit = null;
  /* Set by the 3D view: a filter or a playback step changes what it draws. */
  var redrawScene = null;
  function phaseIndexOf(name) {
    var at = phaseOrder.indexOf(name);
    return at === -1 ? Infinity : at;
  }
  function applyMapFilter() {
    var phase = mapPhase ? mapPhase.value : "";
    var role = mapRole ? mapRole.value : "";
    var total = 0;
    var shown = 0;
    Array.prototype.forEach.call(document.querySelectorAll("tr.link[data-link]"), function (row) {
      total += 1;
      var keep = (!phase || row.getAttribute("data-phase") === phase) &&
        (!role || row.getAttribute("data-from") === role || row.getAttribute("data-to") === role);
      shown += keep ? 1 : 0;
      if (keep) { row.removeAttribute("hidden"); } else { row.setAttribute("hidden", ""); }
    });
    Array.prototype.forEach.call(document.querySelectorAll("g.link[data-link]"), function (node) {
      var keep = (!phase || node.getAttribute("data-phase") === phase) &&
        (!role || node.getAttribute("data-from") === role || node.getAttribute("data-to") === role);
      if (keep) { node.removeAttribute("hidden"); } else { node.setAttribute("hidden", ""); }
    });
    Array.prototype.forEach.call(document.querySelectorAll("g.link3[data-link]"), function (node) {
      var keep = (!phase || node.getAttribute("data-phase") === phase) &&
        (!role || node.getAttribute("data-from") === role || node.getAttribute("data-to") === role) &&
        (playbackLimit === null || phaseIndexOf(node.getAttribute("data-phase")) <= playbackLimit);
      if (keep) { node.removeAttribute("hidden"); } else { node.setAttribute("hidden", ""); }
    });
    /* A node of the 3D view stays only while one of its links does. */
    var kept = {};
    Array.prototype.forEach.call(document.querySelectorAll("g.link3[data-link]"), function (link) {
      if (!link.hasAttribute("hidden")) {
        kept[link.getAttribute("data-from") + "|" + link.getAttribute("data-phase")] = true;
        kept[link.getAttribute("data-to") + "|" + link.getAttribute("data-phase")] = true;
      }
    });
    Array.prototype.forEach.call(document.querySelectorAll("g.n3"), function (node) {
      if (kept[node.getAttribute("data-node")]) { node.removeAttribute("hidden"); }
      else { node.setAttribute("hidden", ""); }
    });
    var count = document.getElementById("map-count");
    if (count) { text(count, shown + " of " + total + " links shown."); }
    if (redrawScene) { redrawScene(); }
  }
  /* `R-OG-64.2`: choosing a run lays its records over the declared flow; choosing none is the declared flow. */
  var mapRun = document.getElementById("map-run");
  if (mapRun) {
    mapRun.addEventListener("change", function () {
      window.location.assign(mapRun.value ? "/map?run=" + encodeURIComponent(mapRun.value) : "/map");
    });
  }
  [mapPhase, mapRole].forEach(function (select) {
    if (select) { select.addEventListener("change", applyMapFilter); }
  });

  /* `R-OG-63.4`, `R-OG-76`: the 3D view. The page carries the coordinates of every node and link
   * as data (the same ones the 2D map draws); this code only projects them: phases run left to
   * right over a floor, roles run from the back to the front, and the height is the model. Depth is
   * told by size, opacity and a blend toward the paper colour. 2D stays the default, there is no
   * library and no inline style, and nothing moves by itself: a turn is asked for, eased over a
   * quarter of a second unless `prefers-reduced-motion` asks for none. */
  var scene = document.getElementById("map-3d-svg");
  if (scene) {
    var narrowScreen = window.matchMedia && window.matchMedia("(max-width: 40rem)").matches;
    var SPACE = { phase: narrowScreen ? 56 : 120, role: narrowScreen ? 88 : 62, model: 110, lift: 46 };
    var HOME = { yaw: narrowScreen ? -0.22 : -0.36, pitch: narrowScreen ? 0.9 : 0.62, zoom: 1 };
    var CHUNKS = 6;
    var SAMPLES = 4;
    var camera = { yaw: HOME.yaw, pitch: HOME.pitch, zoom: HOME.zoom };
    var sceneNodes = Array.prototype.slice.call(scene.querySelectorAll("g.n3"));
    var sceneLinks = Array.prototype.slice.call(scene.querySelectorAll("g.link3"));
    var reducedMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

    /* `R-OG-69`: playback of a chosen run along the phase axis. `prefers-reduced-motion` governs
     * camera motion only (`moveCamera`, below), exactly as it already does for a turn - playback
     * itself is an instant show/hide per phase, with no tween of its own to skip. */
    var playback = document.getElementById("map-3d-playback");
    if (playback) {
      phaseOrder = (playback.getAttribute("data-phases") || "").split(",").filter(function (name) {
        return name !== "";
      });
      var scrub = document.getElementById("map-3d-scrub");
      var stepBack = document.getElementById("map-3d-step-back");
      var stepForward = document.getElementById("map-3d-step-forward");
      var playButton = document.getElementById("map-3d-play");
      var phaseLabel = document.getElementById("map-3d-phase-label");
      var playTimer = null;

      var stopPlay = function () {
        if (playTimer) { window.clearInterval(playTimer); playTimer = null; }
        if (playButton) { playButton.textContent = "Play"; playButton.setAttribute("aria-pressed", "false"); }
      };

      var setPhase = function (index) {
        index = Math.max(0, Math.min(phaseOrder.length - 1, index));
        playbackLimit = index;
        if (scrub) { scrub.value = String(index); }
        if (phaseLabel) { text(phaseLabel, phaseOrder[index] || ""); }
        applyMapFilter();
        if (index === phaseOrder.length - 1) { stopPlay(); }
      };

      var startPlay = function () {
        if (playTimer || phaseOrder.length < 2) { return; }
        if (playbackLimit === null || playbackLimit >= phaseOrder.length - 1) { setPhase(0); }
        if (playButton) { playButton.textContent = "Pause"; playButton.setAttribute("aria-pressed", "true"); }
        playTimer = window.setInterval(function () { setPhase(playbackLimit + 1); }, 900);
      };

      if (scrub) {
        scrub.addEventListener("input", function () { stopPlay(); setPhase(parseInt(scrub.value, 10)); });
      }
      if (stepBack) {
        stepBack.addEventListener("click", function () { stopPlay(); setPhase(playbackLimit - 1); });
      }
      if (stepForward) {
        stepForward.addEventListener("click", function () { stopPlay(); setPhase(playbackLimit + 1); });
      }
      if (playButton) {
        playButton.addEventListener("click", function () {
          if (playTimer) { stopPlay(); } else { startPlay(); }
        });
      }
      /* Starts at the last phase: everything declared or recorded is shown until scrubbed back. */
      setPhase(phaseOrder.length - 1);
    }

    var num = function (node, name) { return parseFloat(node.getAttribute(name)); };
    var unique = function (values) {
      return values.filter(function (value, at) { return values.indexOf(value) === at; });
    };
    var clamp = function (value, low, high) { return Math.max(low, Math.min(high, value)); };
    var fixed = function (value) { return value.toFixed(1); };
    var shape = function (parent, name, attributes) {
      return parent.appendChild(svgNode(parent, name, attributes));
    };

    /* The extent of the scene in the units of the data: phases, roles and model levels. */
    var spanOf = function (name) {
      var values = sceneNodes.map(function (node) { return num(node, name); });
      return { low: Math.min.apply(null, values), high: Math.max.apply(null, values) };
    };
    var phaseSpan = spanOf("data-x");
    var roleSpan = spanOf("data-y");
    var modelSpan = spanOf("data-z");
    var world = function (phase, role, height) {
      return [phase * SPACE.phase, -height, -role * SPACE.role];
    };
    var heightOf = function (model) { return SPACE.lift + (model - modelSpan.low) * SPACE.model; };
    var radius = Math.max(
      (phaseSpan.high - phaseSpan.low) * SPACE.phase,
      (roleSpan.high - roleSpan.low) * SPACE.role, 1) / 2 + 60;

    /* Turn about the vertical, then tip toward the viewer, then divide by the distance. */
    var project = function (x, y, z) {
      var cosYaw = Math.cos(camera.yaw);
      var sinYaw = Math.sin(camera.yaw);
      var rx = x * cosYaw + z * sinYaw;
      var rz = -x * sinYaw + z * cosYaw;
      var cosPitch = Math.cos(camera.pitch);
      var sinPitch = Math.sin(camera.pitch);
      var ry = y * cosPitch - rz * sinPitch;
      var depth = y * sinPitch + rz * cosPitch;
      var scale = 2.4 * radius / (2.4 * radius + depth);
      return { x: rx * scale, y: ry * scale, z: depth, s: scale };
    };

    /* Six depth bands: the far ones are blended toward the paper colour by the stylesheet. */
    var fogOf = function (depth) { return clamp((depth / radius + 1) / 2, 0, 1); };
    var band = function (fog) { return "d" + Math.min(5, Math.floor(fog * 6)); };

    var floorLayer = shape(scene, "g", { "class": "floor3", "aria-hidden": "true" });
    var itemLayer = shape(scene, "g", { "class": "items3" });
    var labelLayer = shape(scene, "g", { "class": "labels3", "aria-hidden": "true" });

    var roleNames = unique(sceneNodes.map(function (node) { return node.getAttribute("data-role"); }));
    var phaseNames = unique(sceneNodes.map(function (node) { return node.getAttribute("data-phase"); }));
    var axisLabel = function (name, cssClass) {
      var label = shape(labelLayer, "text", { "class": cssClass });
      text(label, name);
      return label;
    };
    var roleAxis = roleNames.map(function (name) {
      var at = sceneNodes.filter(function (node) { return node.getAttribute("data-role") === name; })[0];
      return { name: name, at: num(at, "data-y"), label: axisLabel(name, "axis3 role3") };
    });
    var phaseAxis = phaseNames.map(function (name) {
      var at = sceneNodes.filter(function (node) { return node.getAttribute("data-phase") === name; })[0];
      return { name: name, at: num(at, "data-x"), label: axisLabel(name, "axis3 phase3") };
    });

    var balls = sceneNodes.map(function (node) {
      var label = node.querySelector("text");
      labelLayer.appendChild(label);
      var lit = node.querySelector("circle");
      node.textContent = "";
      var ball = {
        node: node, label: label,
        hit: shape(node, "circle", { "class": "hit3" }),
        ball: node.appendChild(lit),
        fog: shape(node, "circle", { "class": "fog3" }),
        shadow: shape(floorLayer, "ellipse", { "class": "shadow3" }),
        drop: shape(floorLayer, "line", { "class": "drop3" })
      };
      itemLayer.appendChild(node);
      return ball;
    });

    var arcs = sceneLinks.map(function (link) {
      var source = link.querySelector("path");
      var dash = source.getAttribute("stroke-dasharray") || "";
      link.removeChild(source);
      var kind = link.getAttribute("class").replace("link3 ", "");
      var chunks = [];
      for (var i = 0; i < CHUNKS; i += 1) {
        var path = shape(itemLayer, "path", { "class": "arc3 " + kind });
        if (dash) { path.setAttribute("stroke-dasharray", dash); }
        chunks.push(path);
      }
      var end = shape(link, "path", { "class": "end3" });
      itemLayer.appendChild(link);
      return { link: link, chunks: chunks, end: end, kind: link.getAttribute("data-kind") };
    });

    var floorShapes = { plate: shape(floorLayer, "path", { "class": "plate3" }), lines: [] };
    var floorLine = function (cssClass) {
      var line = shape(floorLayer, "path", { "class": cssClass });
      floorShapes.lines.push(line);
      return line;
    };
    roleAxis.forEach(function (axis) { axis.line = floorLine("rail3"); });
    phaseAxis.forEach(function (axis) { axis.line = floorLine("rail3 cross3"); });
    floorLayer.insertBefore(floorShapes.plate, floorLayer.firstChild);
    floorShapes.lines.forEach(function (line) { floorLayer.insertBefore(line, floorShapes.plate.nextSibling); });

    var edges = {
      left: phaseSpan.low - 0.45, right: phaseSpan.high + 0.45,
      back: roleSpan.low - 0.6, front: roleSpan.high + 0.6
    };

    /* The arch of one link: a quadratic Bezier in space, lifted by its reach and its lane. */
    var curveOf = function (link) {
      var a = world(num(link, "data-x1"), num(link, "data-y1"), heightOf(num(link, "data-z1")));
      var b = world(num(link, "data-x2"), num(link, "data-y2"), heightOf(num(link, "data-z2")));
      var lane = Math.round(num(link, "data-bulge") / 0.18) - 1;
      var reach = Math.abs(num(link, "data-y2") - num(link, "data-y1"));
      var side = ((lane % 5) - 2) * 0.2 * SPACE.phase;
      var control = [(a[0] + b[0]) / 2 + side,
        (a[1] + b[1]) / 2 - (70 + reach * 26 + (lane % 3) * 34), (a[2] + b[2]) / 2];
      return function (t) {
        var u = 1 - t;
        return [0, 1, 2].map(function (i) {
          return u * u * a[i] + 2 * u * t * control[i] + t * t * b[i];
        });
      };
    };
    arcs.forEach(function (arc) {
      var curve = curveOf(arc.link);
      arc.points = [];
      for (var i = 0; i <= CHUNKS * SAMPLES; i += 1) { arc.points.push(curve(i / (CHUNKS * SAMPLES))); }
    });

    var size = function () {
      var width = scene.clientWidth || scene.getBoundingClientRect().width || 920;
      var height = scene.clientHeight || scene.getBoundingClientRect().height || 600;
      scene.setAttribute("viewBox", "0 0 " + Math.round(width) + " " + Math.round(height));
      return { width: width, height: height, narrow: width < 560 };
    };

    /* Fits everything drawn into the frame; the zoom then multiplies that fit. */
    var fitOf = function (frame) {
      var box = { l: Infinity, r: -Infinity, t: Infinity, b: -Infinity };
      var take = function (point) {
        var p = project(point[0], point[1], point[2]);
        box.l = Math.min(box.l, p.x); box.r = Math.max(box.r, p.x);
        box.t = Math.min(box.t, p.y); box.b = Math.max(box.b, p.y);
      };
      [edges.left, edges.right].forEach(function (x) {
        [edges.back, edges.front].forEach(function (y) { take(world(x, y, 0)); });
      });
      arcs.forEach(function (arc) { arc.points.forEach(take); });
      var pad = frame.narrow ? { l: 86, r: 16, t: 14, b: 58 } : { l: 124, r: 30, t: 24, b: 40 };
      var k = Math.min((frame.width - pad.l - pad.r) / Math.max(1, box.r - box.l),
        (frame.height - pad.t - pad.b) / Math.max(1, box.b - box.t));
      var cx = pad.l + (frame.width - pad.l - pad.r) / 2;
      var cy = pad.t + (frame.height - pad.t - pad.b) / 2;
      var zoom = k * camera.zoom;
      return function (point) {
        var p = project(point[0], point[1], point[2]);
        return { x: cx + (p.x - (box.l + box.r) / 2) * zoom, y: cy + (p.y - (box.t + box.b) / 2) * zoom,
          z: p.z, s: p.s };
      };
    };

    var pathOf = function (points) {
      return points.map(function (p, i) { return (i ? "L" : "M") + fixed(p.x) + " " + fixed(p.y); }).join(" ");
    };

    /* The end marks of the 2D map, turned along the arc where it meets its node. */
    var endMark = function (kind, at, from, back, scale) {
      var dx = at.x - from.x;
      var dy = at.y - from.y;
      var length = Math.sqrt(dx * dx + dy * dy) || 1;
      var ux = dx / length;
      var uy = dy / length;
      var spot = function (along, across) {
        var x = at.x - ux * (back + along * scale) - uy * across * scale;
        var y = at.y - uy * (back + along * scale) + ux * across * scale;
        return fixed(x) + " " + fixed(y);
      };
      if (kind === "consults") {
        var r = 4 * scale;
        var x = at.x - ux * (back + r);
        var y = at.y - uy * (back + r);
        return "M" + fixed(x - r) + " " + fixed(y) + "a" + fixed(r) + " " + fixed(r) + " 0 1 0 " +
          fixed(2 * r) + " 0a" + fixed(r) + " " + fixed(r) + " 0 1 0 " + fixed(-2 * r) + " 0";
      }
      if (kind === "approves") {
        return "M" + spot(10, -5) + "L" + spot(4, 0) + "M" + spot(4, 0) + "L" + spot(1, -9);
      }
      if (kind === "rejects back") {
        return "M" + spot(0, -4) + "L" + spot(8, 4) + "M" + spot(0, 4) + "L" + spot(8, -4);
      }
      return "M" + spot(9, -4.5) + "L" + spot(0, 0) + "L" + spot(9, 4.5) + "Z";
    };

    /* The phase playback stands at, when it holds something back. */
    var replayed = function () {
      return playbackLimit === null || playbackLimit >= phaseOrder.length - 1 ? "" : phaseOrder[playbackLimit];
    };

    var overlaps = function (a, b) { return a.l < b.r && b.l < a.r && a.t < b.b && b.t < a.b; };
    var lastDraw = null;

    /* Labels are never faded; of two that would overlap one is hidden, except the focused one. */
    var layoutLabels = function () {
      if (!lastDraw) { return; }
      var frame = lastDraw.frame;
      var placed = [];
      var put = function (label, x, y, anchor, force) {
        label.removeAttribute("hidden");
        var width = (label.getComputedTextLength ? label.getComputedTextLength() : 0) ||
          label.textContent.length * 7;
        var left = anchor === "end" ? x - width : anchor === "middle" ? x - width / 2 : x;
        left = clamp(left, 4, Math.max(4, frame.width - width - 4));
        var base = clamp(y, 14, frame.height - 5);
        var box = { l: left - 2, r: left + width + 2, t: base - 12, b: base + 4 };
        if (!force && placed.some(function (other) { return overlaps(box, other); })) {
          label.setAttribute("hidden", "");
          return false;
        }
        placed.push(box);
        label.setAttribute("x", fixed(left));
        label.setAttribute("y", fixed(base));
        return true;
      };
      var named = {};
      balls.forEach(function (item) {
        item.label.setAttribute("hidden", "");
        var active = item.node === document.activeElement || item.hover;
        if (active && !item.node.hasAttribute("hidden")) {
          put(item.label, item.at.x, item.at.y - item.r - 6, "middle", true);
          item.label.textContent = item.node.getAttribute("data-role") + ", " +
            item.node.getAttribute("data-phase");
          put(item.label, item.at.x, item.at.y - item.r - 6, "middle", true);
        } else {
          item.label.textContent = item.node.getAttribute("data-role");
        }
      });
      /* The phase names run along the edge of the floor that is lower on screen. */
      var phaseSide = lastDraw.map(world(0, edges.front, 0)).y >= lastDraw.map(world(0, edges.back, 0)).y
        ? edges.front : edges.back;
      var current = replayed();
      var phaseSpots = phaseAxis.map(function (axis) {
        return { axis: axis, p: lastDraw.map(world(axis.at, phaseSide, 0)) };
      }).sort(function (a, b) {
        return (b.axis.name === current) - (a.axis.name === current) || a.p.z - b.p.z;
      });
      phaseSpots.forEach(function (spot) {
        spot.axis.label.setAttribute("data-current", spot.axis.name === current ? "true" : "false");
        /* A second line where the first is taken keeps more names on a narrow frame. */
        if (!put(spot.axis.label, spot.p.x, spot.p.y + 15, "middle") &&
            !put(spot.axis.label, spot.p.x, spot.p.y + 31, "middle")) {
          put(spot.axis.label, spot.p.x, spot.p.y + 47, "middle");
        }
      });
      roleAxis.map(function (axis) {
        var a = lastDraw.map(world(edges.left, axis.at, 0));
        var b = lastDraw.map(world(edges.right, axis.at, 0));
        return { axis: axis, p: a.x <= b.x ? a : b };
      }).sort(function (a, b) { return a.p.z - b.p.z; }).forEach(function (spot) {
        named[spot.axis.name] = put(spot.axis.label, spot.p.x - 6, spot.p.y + 4, "end");
      });
      /* A role whose rail name found no room is named beside one of its spheres. */
      balls.slice().sort(function (a, b) { return a.at.z - b.at.z; }).forEach(function (item) {
        var role = item.node.getAttribute("data-role");
        if (!named[role] && !item.node.hasAttribute("hidden") && item.label.hasAttribute("hidden")) {
          named[role] = put(item.label, item.at.x + item.r + 4, item.at.y + 4, "start");
        }
      });
    };

    var drawScene = function () {
      var frame = size();
      var map = fitOf(frame);
      var ordered = [];
      lastDraw = { frame: frame, map: map };

      var corners = [[edges.left, edges.back], [edges.right, edges.back],
        [edges.right, edges.front], [edges.left, edges.front]].map(function (c) {
          return map(world(c[0], c[1], 0));
        });
      floorShapes.plate.setAttribute("d", pathOf(corners) + "Z");
      roleAxis.forEach(function (axis) {
        axis.line.setAttribute("d", pathOf([map(world(edges.left, axis.at, 0)),
          map(world(edges.right, axis.at, 0))]));
      });
      var current = replayed();
      phaseAxis.forEach(function (axis) {
        axis.line.setAttribute("d", pathOf([map(world(axis.at, edges.back, 0)),
          map(world(axis.at, edges.front, 0))]));
        axis.line.setAttribute("data-current", axis.name === current ? "true" : "false");
      });

      var small = frame.narrow ? 0.7 : 1;
      balls.forEach(function (item) {
        var node = item.node;
        var phase = num(node, "data-x");
        var role = num(node, "data-y");
        var p = map(world(phase, role, heightOf(num(node, "data-z"))));
        var floor = map(world(phase, role, 0));
        var fog = fogOf(p.z);
        var r = clamp(9 * Math.pow(p.s, 2.2) * small * Math.sqrt(camera.zoom), 4.5, 18);
        item.at = p;
        item.r = r;
        [item.ball, item.fog].forEach(function (circle) {
          circle.setAttribute("cx", fixed(p.x));
          circle.setAttribute("cy", fixed(p.y));
          circle.setAttribute("r", fixed(r));
        });
        item.hit.setAttribute("cx", fixed(p.x));
        item.hit.setAttribute("cy", fixed(p.y));
        item.hit.setAttribute("r", fixed(Math.max(12, r)));
        item.ball.setAttribute("opacity", (1 - 0.25 * fog).toFixed(2));
        item.fog.setAttribute("opacity", (0.62 * fog).toFixed(2));
        item.shadow.setAttribute("cx", fixed(floor.x));
        item.shadow.setAttribute("cy", fixed(floor.y));
        item.shadow.setAttribute("rx", fixed(r * 1.1));
        item.shadow.setAttribute("ry", fixed(r * 0.45));
        item.shadow.setAttribute("opacity", (0.3 - 0.2 * fog).toFixed(2));
        item.drop.setAttribute("x1", fixed(p.x));
        item.drop.setAttribute("y1", fixed(p.y));
        item.drop.setAttribute("x2", fixed(floor.x));
        item.drop.setAttribute("y2", fixed(floor.y));
        item.drop.setAttribute("opacity", (0.8 - 0.55 * fog).toFixed(2));
        [item.shadow, item.drop].forEach(function (mark) {
          mark.toggleAttribute("hidden", node.hasAttribute("hidden"));
        });
        ordered.push({ node: node, z: p.z - 1 });
      });

      arcs.forEach(function (arc) {
        var link = arc.link;
        var hidden = link.hasAttribute("hidden");
        var used = link.classList.contains("used");
        var points = arc.points.map(map);
        var run = 0;
        arc.chunks.forEach(function (path, index) {
          var part = points.slice(index * SAMPLES, (index + 1) * SAMPLES + 1);
          var middle = part[SAMPLES / 2];
          var fog = fogOf(middle.z);
          path.setAttribute("d", pathOf(part));
          path.setAttribute("class", "arc3 " + link.getAttribute("class").replace("link3 ", "") + " " + band(fog));
          path.setAttribute("stroke-width", fixed(2.4 * (1.35 - 0.6 * fog) * (used ? 1.6 : 1) * small));
          path.setAttribute("opacity", ((link.classList.contains("unused") ? 0.45 : 0.95) * (1 - 0.3 * fog)).toFixed(2));
          path.setAttribute("stroke-dashoffset", fixed(run));
          path.toggleAttribute("hidden", hidden);
          for (var i = 1; i < part.length; i += 1) {
            run += Math.sqrt(Math.pow(part[i].x - part[i - 1].x, 2) + Math.pow(part[i].y - part[i - 1].y, 2));
          }
          ordered.push({ node: path, z: middle.z });
        });
        var last = points.length - 1;
        var tip = points[last];
        var fog = fogOf(tip.z);
        var toRole = clamp(9 * Math.pow(tip.s, 2.2) * small, 4.5, 18);
        arc.end.setAttribute("d", endMark(arc.kind, tip, points[last - 3], toRole, (1.25 - 0.5 * fog) * small));
        arc.end.setAttribute("class", "end3 " + (arc.kind === "approves" || arc.kind === "rejects back" ? "open3 " : "") + band(fog));
        var mid = points[Math.floor(last / 2)];
        var ring = link.querySelector(".ring3");
        if (ring) { ring.setAttribute("cx", fixed(mid.x)); ring.setAttribute("cy", fixed(mid.y)); }
        var box = link.querySelector(".box3");
        if (box) { box.setAttribute("x", fixed(mid.x - 6)); box.setAttribute("y", fixed(mid.y - 6)); }
        ordered.push({ node: link, z: tip.z - 0.5 });
      });
      /* Far to near, so a near thing is drawn over a far one; moving a node would drop its focus. */
      var focused = document.activeElement;
      ordered.sort(function (left, right) { return right.z - left.z; });
      ordered.forEach(function (item) { itemLayer.appendChild(item.node); });
      if (focused && itemLayer.contains(focused) && document.activeElement !== focused) {
        focused.focus({ preventScroll: true });
      }
      layoutLabels();
    };

    var tween = null;
    var moveCamera = function (target) {
      if (tween) { window.cancelAnimationFrame(tween); tween = null; }
      if (reducedMotion || !window.requestAnimationFrame) {
        camera = { yaw: target.yaw, pitch: target.pitch, zoom: target.zoom };
        drawScene();
        return;
      }
      var from = { yaw: camera.yaw, pitch: camera.pitch, zoom: camera.zoom };
      var started = null;
      var step = function (now) {
        if (started === null) { started = now; }
        var t = Math.min(1, (now - started) / 250);
        var eased = t * (2 - t);
        camera.yaw = from.yaw + (target.yaw - from.yaw) * eased;
        camera.pitch = from.pitch + (target.pitch - from.pitch) * eased;
        camera.zoom = from.zoom + (target.zoom - from.zoom) * eased;
        drawScene();
        tween = t < 1 ? window.requestAnimationFrame(step) : null;
      };
      tween = window.requestAnimationFrame(step);
    };

    var nudge = function (change) {
      moveCamera({
        yaw: camera.yaw + (change.yaw || 0),
        pitch: clamp(camera.pitch + (change.pitch || 0), 0.08, 1.45),
        zoom: clamp(camera.zoom * (change.zoom || 1), 0.5, 4)
      });
    };

    var show3d = function (on) {
      var flat = document.getElementById("map-2d");
      if (flat) { flat.hidden = on; }
      /* `scene` is an <svg>: Chrome does not reflect the `hidden` IDL property onto an SVG
       * element's attribute, so a plain property assignment here would silently never hide or
       * show it. `toggleAttribute` acts on the attribute directly and works on both. */
      scene.toggleAttribute("hidden", !on);
      Array.prototype.forEach.call(document.querySelectorAll("[data-map3d]:not([data-map3d=view])"),
        function (button) { button.hidden = !on; });
      var card = scene.closest(".card-map");
      if (card) { card.setAttribute("data-view", on ? "3d" : "2d"); }
      redrawScene = on ? drawScene : null;
      var button3 = document.getElementById("view-3d");
      var button2 = document.getElementById("view-2d");
      if (button3) { button3.setAttribute("aria-pressed", on ? "true" : "false"); }
      if (button2) { button2.setAttribute("aria-pressed", on ? "false" : "true"); }
      if (on) { applyMapFilter(); }
    };

    var bind = function (id, action) {
      var button = document.getElementById(id);
      if (button) { button.addEventListener("click", action); }
    };
    bind("view-3d", function () { show3d(true); });
    bind("view-2d", function () { show3d(false); });
    bind("turn-left", function () { nudge({ yaw: -0.4 }); });
    bind("turn-right", function () { nudge({ yaw: 0.4 }); });
    bind("tilt-up", function () { nudge({ pitch: -0.25 }); });
    bind("tilt-down", function () { nudge({ pitch: 0.25 }); });
    bind("zoom-in", function () { nudge({ zoom: 1.25 }); });
    bind("zoom-out", function () { nudge({ zoom: 0.8 }); });
    bind("view-back", function () { nudge({ yaw: Math.PI }); });
    bind("view-reset", function () { moveCamera(HOME); });

    /* A node opens what the 2D map says of it: the links of that role in that phase, in words. */
    var describeNode = function (node) {
      var role = node.getAttribute("data-role");
      var phase = node.getAttribute("data-phase");
      var detail = document.getElementById("node-detail");
      if (!detail) { return; }
      detail.textContent = "";
      detail.appendChild(element("p", "", role + " in " + phase + ":"));
      var list = element("ul", "");
      Array.prototype.forEach.call(document.querySelectorAll("tr.link[data-link]"), function (row) {
        var matches = row.getAttribute("data-phase") === phase &&
          (row.getAttribute("data-from") === role || row.getAttribute("data-to") === role);
        if (matches) {
          row.setAttribute("data-focus", "true");
          var cells = row.children;
          var item = element("li", "", cells[1].textContent + " " + cells[2].textContent + " " +
            cells[3].textContent + " (declared in " + cells[4].textContent + ")");
          /* `R-OG-77.1`: the detail says why in the row's own words and links its evidence. */
          var why = row.querySelector("[data-why]");
          if (why) { item.appendChild(element("span", "", " " + why.textContent)); }
          var evidence = row.querySelector("[data-evidence]");
          if (evidence) { item.appendChild(element("span", "", " ")); item.appendChild(evidence.cloneNode(true)); }
          list.appendChild(item);
        } else {
          row.removeAttribute("data-focus");
        }
      });
      detail.appendChild(list);
      detail.hidden = false;
    };
    /* `R-OG-76.4`: drag to turn (a tap stays a tap), pinch or a focused or Ctrl wheel to zoom,
     * and the keyboard. A vertical swipe is left to the page (`touch-action: pan-y`). */
    var pointers = {};
    var drag = null;
    var dragged = false;
    var spread = function () {
      var ids = Object.keys(pointers);
      return Math.hypot(pointers[ids[0]].x - pointers[ids[1]].x, pointers[ids[0]].y - pointers[ids[1]].y);
    };
    var turnBy = function (yaw, pitch, zoom) {
      if (tween) { window.cancelAnimationFrame(tween); tween = null; }
      camera.yaw += yaw;
      camera.pitch = clamp(camera.pitch + pitch, 0.08, 1.45);
      camera.zoom = clamp(camera.zoom * zoom, 0.5, 4);
      drawScene();
    };
    scene.addEventListener("pointerdown", function (event) {
      if (event.button !== 0) { return; }
      pointers[event.pointerId] = { x: event.clientX, y: event.clientY };
      var count = Object.keys(pointers).length;
      drag = count === 1
        ? { x: event.clientX, y: event.clientY, turning: false }
        : { pinch: spread() };
      dragged = count > 1;
    });
    scene.addEventListener("pointermove", function (event) {
      var last = pointers[event.pointerId];
      if (!last || !drag) { return; }
      var dx = event.clientX - last.x;
      var dy = event.clientY - last.y;
      if (drag.pinch !== undefined) {
        last.x = event.clientX;
        last.y = event.clientY;
        var now = spread();
        if (drag.pinch > 0 && now > 0) { turnBy(0, 0, now / drag.pinch); drag.pinch = now; }
        return;
      }
      if (!drag.turning) {
        if (Math.hypot(event.clientX - drag.x, event.clientY - drag.y) < 6) { return; }
        drag.turning = true;
        dragged = true;
        scene.setPointerCapture(event.pointerId);
      }
      last.x = event.clientX;
      last.y = event.clientY;
      turnBy(-dx * 0.008, event.pointerType === "touch" ? 0 : dy * 0.006, 1);
    });
    var release = function (event) {
      delete pointers[event.pointerId];
      drag = null;
    };
    scene.addEventListener("pointerup", release);
    scene.addEventListener("pointercancel", release);
    scene.addEventListener("wheel", function (event) {
      if (!event.ctrlKey && !scene.contains(document.activeElement)) { return; }
      event.preventDefault();
      turnBy(0, 0, Math.exp(-clamp(event.deltaY, -100, 100) * 0.002));
    }, { passive: false });
    scene.addEventListener("keydown", function (event) {
      var moves = {
        ArrowLeft: { yaw: -0.2 }, ArrowRight: { yaw: 0.2 }, ArrowUp: { pitch: 0.12 },
        ArrowDown: { pitch: -0.12 }, "+": { zoom: 1.25 }, "=": { zoom: 1.25 }, "-": { zoom: 0.8 }
      };
      if (event.ctrlKey || event.metaKey || event.altKey) { return; }
      if (moves[event.key]) {
        nudge(moves[event.key]);
      } else if (event.key === "0") {
        moveCamera(HOME);
      } else if (event.key === "Escape") {
        var detail = document.getElementById("node-detail");
        if (detail) { detail.hidden = true; }
        Array.prototype.forEach.call(document.querySelectorAll("tr.link[data-focus]"),
          function (row) { row.removeAttribute("data-focus"); });
        scene.focus({ preventScroll: true });
        layoutLabels();
      } else {
        return;
      }
      event.preventDefault();
    });
    scene.addEventListener("focusin", layoutLabels);
    scene.addEventListener("focusout", function () { window.setTimeout(layoutLabels, 0); });
    balls.forEach(function (item) {
      item.node.addEventListener("pointerenter", function () { item.hover = true; layoutLabels(); });
      item.node.addEventListener("pointerleave", function () { item.hover = false; layoutLabels(); });
    });
    window.addEventListener("resize", function () { if (redrawScene) { drawScene(); } });

    /* The detail opens under the graphic, so a tap does not push the graphic away. */
    var detailBox = document.getElementById("node-detail");
    if (detailBox) { scene.parentNode.insertBefore(detailBox, scene.nextSibling); }

    /* `/map#3d` opens the 3D view directly; any other address keeps the 2D map. */
    if (window.location.hash === "#3d") { show3d(true); }
    sceneNodes.forEach(function (node) {
      node.addEventListener("click", function () { if (!dragged) { describeNode(node); } });
      node.addEventListener("keydown", function (event) {
        if (event.key === "Enter" || event.key === " ") {
          event.preventDefault();
          describeNode(node);
        }
      });
    });
  }
}());
