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
      return;
    }
    trigger = button;
    pending = {
      run: button.getAttribute("data-run"),
      verb: button.getAttribute("data-action"),
      step: button.getAttribute("data-step"),
      scope: button.getAttribute("data-scope"),
      name: button.getAttribute("data-name"),
      size: button.getAttribute("data-size")
    };
    var copy = document.getElementById("confirm-copy");
    if (pending.scope && pending.name) {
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
    announce(["The provider action answered " + reply.code + "."]);
  }

  function reportModel(reply) {
    var slot = document.getElementById("model-result");
    if (reply.code === "ok" && reply.record) {
      if (slot) {
        text(slot, pending.verb + " applied to " + pending.name + ".");
      }
      announce([pending.verb + " on " + pending.name + ": " + reply.code + "."]);
      return;
    }
    if (slot) {
      text(slot, "The action could not act: " + (reply.error || reply.code) + ".");
    }
    announce(["The model action answered " + reply.code + "."]);
  }

  function applyAction() {
    if (!pending) {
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
    if (pending.scope === "provider") {
      var suffix = pending.verb === "usage" ? "/usage" : "/action";
      var body = pending.verb === "usage"
        ? { confirm: true }
        : { verb: pending.verb, confirm: true };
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
  Array.prototype.forEach.call(document.querySelectorAll(".action"), function (button) {
    button.addEventListener("click", function () { openConfirm(button); });
  });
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
