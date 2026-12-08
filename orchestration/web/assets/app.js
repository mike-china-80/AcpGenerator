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
    var stamp = new Date().toISOString().slice(11, 19);
    text(updated, "Updated " + stamp + " UTC");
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
            return { key: run.id, state: run.phase };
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

  document.addEventListener("visibilitychange", function () {
    if (document.hidden) {
      stop();
    } else if (toggle && toggle.getAttribute("aria-pressed") === "true") {
      start();
    }
  });
}());
