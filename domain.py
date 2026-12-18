"""Agents for retrospective analysis of simulated dock availability."""
from evidence import verify

TITLE = "DockPulse"


def events():
    # Times are minutes from the beginning of a 30-minute observation window.
    return [(0, "available"), (5, "unavailable"), (5, "unavailable"),
            (12, "available"), (18, "unknown"), (23, "available")]


def summarize(records, end=30):
    unique = {}
    for minute, status in records:
        if minute < 0 or minute >= end or status not in ("available", "unavailable", "unknown"):
            raise ValueError("Invalid event")
        if minute in unique and unique[minute] != status:
            raise ValueError("Conflicting events at the same time")
        unique[minute] = status
    times = sorted(unique)
    totals = {"available": 0, "unavailable": 0, "unknown": times[0] if times else end}
    for i, start in enumerate(times):
        stop = times[i + 1] if i + 1 < len(times) else end
        totals[unique[start]] += stop - start
    return {"minutes": totals, "duplicates_removed": len(records) - len(unique)}


def collect(data, tools, scenario):
    data["events"] = tools.call("get_recorded_dock_events", events)
    data["evidence"] = {"LOG-30": {"type": "simulated event log", "window_minutes": 30}}
    if scenario == "missing":
        del data["evidence"]["LOG-30"]


def analyze(data, tools, scenario):
    data["summary"] = tools.call("calculate_observed_durations", summarize, data.pop("events"))


def correlate(data, tools, scenario):
    minutes = data["summary"]["minutes"]
    data["findings"] = []
    if minutes["unavailable"]:
        data["findings"].append({"description": "Recorded unavailability",
                                 "minutes": minutes["unavailable"], "evidence_ids": ["LOG-30"]})
    if minutes["unknown"]:
        data["findings"].append({"description": "Unobserved interval",
                                 "minutes": minutes["unknown"], "evidence_ids": ["LOG-30"]})
    data["notes"] = tools.call("get_interpretation_notes", lambda: [
        "Unknown intervals are excluded from availability calculations.",
        "Event logs alone cannot establish a root cause."])


STEPS = [("log_collector", collect), ("reliability_analyst", analyze),
         ("correlation_agent", correlate), ("report_verifier", verify)]

