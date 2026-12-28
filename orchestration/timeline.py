"""The timeline of one run: what ran, when, and what ran together (`R-OG-86`).

Built only from what the store recorded: the start and end of each attempt of a step and the
start and end of each delegation (`delegations.ended`, recorded when the result arrives). Nothing is
simulated: an event with no recorded time is left out, and a delegation recorded before the end
was kept ends where its step's attempt ended. Times are seconds from the run's first recorded
instant, so the page, the poll and the tests all read one clock.

A *group* is a set of delegations of one step whose intervals overlap: they ran **in parallel** and
are drawn side by side with a join point; a delegation alone in its group ran **serially** after the
group before it. Delegations are recorded to the second, so two delegations recorded in the same
second read as parallel: that is the resolution of the record, and the page says so.
"""

from datetime import datetime, timezone

#: The five statuses the replay draws; the page never uses a colour alone for any of them.
STATUSES = ("running", "passed", "failed", "omitted", "uncertain")
#: A zero-length interval is lit for this long (the record's own resolution is one second).
MINIMUM_SECONDS = 1.0

ATTEMPT_STATUS = {"running": "running", "passed": "passed", "failed": "failed", "uncertain": "uncertain",
                  "stopped": "failed"}
DELEGATION_STATUS = {"answered": "passed", "failed": "failed", "never answered": "uncertain"}


def parse(stamp):
    """A stored ISO instant as an aware datetime, or ``None``."""

    if not stamp:
        return None
    try:
        value = datetime.fromisoformat(str(stamp).replace("Z", "+00:00"))
    except ValueError:
        return None
    return value if value.tzinfo else value.replace(tzinfo=timezone.utc)


def _seconds(stamp, origin):
    moment = parse(stamp)
    return None if moment is None else (moment - origin).total_seconds()


def groups_of(events):
    """Partition ``events`` (dicts with ``start`` and ``end``) into overlapping groups, in time order.

    Returns a list of lists. Within a group every event gets a ``lane`` (its side-by-side column).
    """

    ordered = sorted(events, key=lambda event: (event["start"], event["end"]))
    clusters, reach = [], None
    for event in ordered:
        end = max(event["end"], event["start"] + MINIMUM_SECONDS)
        if clusters and reach is not None and event["start"] < reach:
            clusters[-1].append(event)
            reach = max(reach, end)
        else:
            clusters.append([event])
            reach = end
    for cluster in clusters:
        lanes = []
        for event in cluster:
            for index, lane_end in enumerate(lanes):
                if event["start"] >= lane_end:
                    event["lane"] = index
                    lanes[index] = max(event["end"], event["start"] + MINIMUM_SECONDS)
                    break
            else:
                event["lane"] = len(lanes)
                lanes.append(max(event["end"], event["start"] + MINIMUM_SECONDS))
    return clusters


def build(store, run_id, records, now=None):
    """The timeline of ``run_id``: its steps in order, each with its attempts and delegations."""

    steps = list(store.steps(run_id))
    stamps = []
    attempts_by_step = {}
    for step in steps:
        rows = [dict(row) for row in store.history(run_id, step["name"])]
        attempts_by_step[step["name"]] = rows
        for row in rows:
            stamps += [parse(row.get("started")), parse(row.get("finished"))]
    for record in records:
        stamps += [parse(record.get("started")), parse(record.get("ended"))]
    known = [stamp for stamp in stamps if stamp is not None]
    if not known:
        return {"run": run_id, "origin": None, "duration": 0.0, "steps": [], "boundaries": [],
                "resolution": MINIMUM_SECONDS, "empty": True}
    origin = min(known)
    horizon = (now if now is not None else max(known))
    horizon = parse(horizon) if not isinstance(horizon, datetime) else horizon
    latest = max(known)
    out = []
    boundaries = {0.0}
    for step in steps:
        name = step["name"]
        attempts = []
        for number, row in enumerate(attempts_by_step[name], 1):
            start = _seconds(row.get("started"), origin)
            if start is None:
                continue
            end = _seconds(row.get("finished"), origin)
            status = ATTEMPT_STATUS.get(row["status"], "uncertain")
            if end is None:
                end = max(0.0, (max(horizon, latest) - origin).total_seconds()) if status == "running" else start
            attempts.append({"id": f"{name}#{number}", "kind": "attempt", "label": f"attempt {number}",
                             "attempt": row["id"], "status": status, "start": start, "end": max(end, start)})
        delegation_events = []
        for index, record in enumerate(records):
            if record.get("phase") != name:
                continue
            start = _seconds(record.get("started"), origin)
            if start is None:
                continue
            end = _seconds(record.get("ended"), origin)
            if end is None:
                covering = [a["end"] for a in attempts if a["start"] <= start <= a["end"]]
                end = covering[0] if covering else start
            delegation_events.append({
                "id": f"{name}/d{index}", "kind": "delegation", "label": record.get("display") or record["target"],
                "role": record["target"], "delegator": record.get("delegator"),
                "status": DELEGATION_STATUS.get(record.get("outcome"), "uncertain"),
                "start": start, "end": max(end, start), "lane": 0})
        groups = groups_of(delegation_events)
        for group in groups:
            for event in group:
                event["group"] = groups.index(group)
                event["parallel"] = len(group) > 1
        status = step["status"]
        if attempts:
            word = ATTEMPT_STATUS.get(status, attempts[-1]["status"]) if status != "pending" else attempts[-1]["status"]
        else:
            word = "omitted"
        starts = [a["start"] for a in attempts] + [e["start"] for e in delegation_events]
        ends = [a["end"] for a in attempts] + [e["end"] for e in delegation_events]
        out.append({
            "name": name, "status": word, "start": min(starts) if starts else None,
            "end": max(ends) if ends else None, "attempts": attempts, "events": delegation_events,
            "groups": [{"index": index, "size": len(group), "parallel": len(group) > 1,
                        "start": min(e["start"] for e in group), "end": max(e["end"] for e in group)}
                       for index, group in enumerate(groups)],
            "roles": sorted({e["role"] for e in delegation_events}),
        })
        for item in attempts + delegation_events:
            boundaries.update((round(item["start"], 3), round(item["end"], 3)))
    duration = max(boundaries)
    return {"run": run_id, "origin": origin.isoformat(timespec="seconds"), "duration": duration,
            "steps": out, "boundaries": sorted(boundaries), "resolution": MINIMUM_SECONDS, "empty": False}


def lit(item, moment):
    """Whether ``item`` is lit at ``moment`` seconds: from its start up to its end (at least a second)."""

    end = max(item["end"], item["start"] + MINIMUM_SECONDS)
    return item["start"] <= moment < end


def frame_at(timeline, moment):
    """What the replay shows at ``moment``: the step, the lit steps, the lit delegations, their roles.

    The same rule the page's script applies, so a test reads the expected frame from the served
    data without a browser.
    """

    lit_steps, lit_events = [], []
    for step in timeline["steps"]:
        if any(lit(attempt, moment) for attempt in step["attempts"]):
            lit_steps.append(step["name"])
        lit_events += [event["id"] for event in step["events"] if lit(event, moment)]
    roles = sorted({event["role"] for step in timeline["steps"] for event in step["events"]
                    if event["id"] in lit_events})
    return {"time": moment, "steps": lit_steps, "events": lit_events, "roles": roles,
            "phase": lit_steps[-1] if lit_steps else None}
