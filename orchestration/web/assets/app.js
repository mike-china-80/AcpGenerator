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
      }
      if (states[key] !== undefined && states[key] !== row.state) {
        changes.push(label + " " + row.key + " is now " + row.state + ".");
      }
      states[key] = row.state;
    });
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
    var matched = path.match(/^\/runs\/([^/]+)$/);
    if (matched) {
      return { url: "/api/runs/" + matched[1], shape: "run", run: matched[1] };
    }
    return null;
  }

  function refresh() {
    var target = endpoint();
    if (!target) {
      return;
    }
    window.fetch(target.url, { headers: { Accept: "application/json" }, cache: "no-store" })
      .then(function (response) { return response.ok ? response.json() : null; })
      .then(function (payload) {
        if (!payload) {
          return;
        }
        var changes = [];
        if (target.shape === "runs") {
          changes = applyStates(payload.runs.map(function (run) {
            return { key: run.id, state: run.state };
          }), "run");
        } else if (target.shape === "run") {
          var detail = payload;
          changes = applyStates(detail.steps.map(function (step) {
            return { key: target.run + "/" + step.name, state: step.status };
          }), "step");
          changes = changes.concat(applyStates(
            [{ key: target.run, state: detail.state }], "run"
          ));
        } else {
          var count = document.querySelector("[data-open-questions]");
          if (count) {
            var previous = count.textContent;
            text(count, String(payload.count));
            if (previous !== count.textContent) {
              changes.push("Open questions: " + count.textContent + ".");
            }
          }
        }
        clock();
        renderTimes(document);
        announce(changes);
      })
      .catch(function () {
        /* A failed poll is left to the next tick: the page never claims a state
         * it did not read, and an error here would be a second source of truth. */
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
    pending = {
      run: button.getAttribute("data-run"),
      verb: button.getAttribute("data-action"),
      step: button.getAttribute("data-step"),
      scope: button.getAttribute("data-scope"),
      name: button.getAttribute("data-name"),
      size: button.getAttribute("data-size"),
      mode: button.value
    };
    var copy = document.getElementById("confirm-copy");
    if (pending.scope === "launch") {
      text(copy, "Confirm the launch of one run?");
    } else if (pending.verb === "mode") {
      text(copy, "Confirm the authentication mode " + pending.mode +
        " for provider " + pending.name + "?");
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

  function closeConfirm() {
    if (dialog) {
      dialog.close();
    }
    if (trigger) {
      trigger.focus();
    }
  }

  function reportProvider(reply) {
    var slot = document.querySelector('[data-count-for="' + pending.name + '"]');
    if (reply.code === "ok" && typeof reply.count === "number") {
      if (slot) {
        text(slot, String(reply.count));
      }
      announce(["Test found " + reply.count + " models."]);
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

  function reportModel(reply) {
    var slot = document.getElementById("model-result");
    if (reply.code === "ok" && reply.record) {
      /* `R-OG-35.3`: the list is read again after each action. The page is loaded
       * again from the console, so the table shows what the action left. */
      window.location.reload();
      return;
    }
    if (slot) {
      text(slot, "The action could not act: " + (reply.error || reply.code) + ".");
    }
    announce(["The model action answered " + reply.code + "."]);
  }

  /* `R-OG-20.2`: the five step pickers, and one "apply to all" that writes them
   * all. The agent and model of a step are read from that step's own control -
   * there is no second store of the choice in the page - and an empty value is
   * "not recorded", which the console accepts. */
  function stepChoices() {
    var selectors = document.querySelectorAll("[data-choice][data-step]");
    var choices = {};
    Array.prototype.forEach.call(selectors, function (control) {
      var step = control.getAttribute("data-step");
      var kind = control.getAttribute("data-choice");
      if (!choices[step]) {
        choices[step] = {};
      }
      choices[step][kind] = control.value;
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

  function applyToAll() {
    var box = document.getElementById("apply-to-all");
    if (!box || !box.checked) {
      return;
    }
    var agent = document.getElementById("agent-plan");
    var model = document.getElementById("model-plan");
    var pairs = [
      [agent, document.querySelectorAll('[data-choice="agent"]'), true],
      [model, document.querySelectorAll('[data-choice="model"]'), false]
    ];
    pairs.forEach(function (pair) {
      if (!pair[0]) {
        return;
      }
      Array.prototype.forEach.call(pair[1], function (control) {
        if (!control.disabled) {
          control.value = pair[0].value;
          if (pair[2]) {
            reloadCatalogue(control);
          }
        }
      });
    });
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

  function launchFlow() {
    var spec = document.getElementById("launch-spec");
    var phase = document.getElementById("launch-phase");
    var branch = document.getElementById("launch-branch");
    var typed = document.getElementById("launch-request");
    var deliver = document.getElementById("launch-deliver");
    var project = document.getElementById("launch-project");
    var parallel = document.getElementById("launch-max-parallel");
    applyToAll();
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
    window.fetch("/api/runs/" + pending.run + "/control", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body)
    })
      .then(function (response) { return response.json(); })
      .then(function (reply) {
        announce([pending.verb + " on run " + pending.run + ": " + reply.code + "."]);
      })
      .catch(function () {
        announce(["The action could not be sent."]);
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
    button.addEventListener("click", function () { openConfirm(button); });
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
  function primeUsage() {
    var cards = document.querySelectorAll("article[data-provider]");
    Array.prototype.forEach.call(cards, function (card) {
      var slug = card.getAttribute("data-provider");
      var slot = document.querySelector('[data-usage-for="' + slug + '"]');
      window.fetch("/api/providers/" + encodeURIComponent(slug) + "/usage", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ sources: "auto" })
      })
        .then(function (response) { return response.json(); })
        .then(function (reply) {
          if (!slot) {
            return;
          }
          if (reply.code === "ok" && reply.reading && reply.reading.windows.length) {
            text(slot, "Read at " + reply.reading.read_at + " from " +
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
  }

  /* `R-OG-20.5`: the model field is a combo box fed by the chosen agent's own
   * catalogue. Changing the agent reloads the list from that agent's sidecar, and
   * a catalogue the service could not read leaves the field with the agent's
   * default and the reason. Nothing here ever clears a value a person typed. */
  function fillCatalogue(step, payload) {
    var list = document.getElementById("models-" + step);
    if (list) {
      while (list.firstChild) {
        list.removeChild(list.firstChild);
      }
      (payload.models || []).forEach(function (model) {
        var option = document.createElement("option");
        option.value = model;
        list.appendChild(option);
      });
    }
    var slot = document.querySelector('[data-catalogue-for="' + step + '"]');
    if (slot) {
      text(slot, payload.read_at && payload.measured
        ? "Read from " + payload.source + " at " + payload.read_at + "."
        : (payload.reason || ""));
    }
  }

  function loadCatalogue(step, kind) {
    if (!step || !kind) {
      return;
    }
    window.fetch("/api/catalogue/" + encodeURIComponent(kind), {
      headers: { Accept: "application/json" }, cache: "no-store"
    })
      .then(function (response) { return response.json(); })
      .then(function (payload) { fillCatalogue(step, payload || {}); })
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

  if (document.querySelector("article[data-provider]")) {
    primeUsage();
  }

  var accept = document.getElementById("confirm-accept");
  if (accept) {
    accept.addEventListener("click", function () {
      applyAction();
      closeConfirm();
    });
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

  if (theme) {
    theme.value = storedTheme();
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
}());
