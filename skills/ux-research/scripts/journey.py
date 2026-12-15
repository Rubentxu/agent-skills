#!/usr/bin/env python3
"""Summarize one minimized event stream. No automatic defect or completion verdict."""
import argparse
import json
from pathlib import Path
import re
import sys

TOKEN = re.compile(r"[a-zA-Z0-9_-]{1,48}")
ACTIONS = {"open", "close", "click", "key", "drag", "scroll", "type", "other"}


def summarize(data):
    fields = {"schema_version", "source", "assisted", "events"}
    if (not isinstance(data, dict) or set(data) != fields
            or type(data["schema_version"]) is not int or data["schema_version"] != 1
            or data["source"] not in ("human", "agent", "fixture", "unknown")
            or type(data["assisted"]) is not bool):
        raise ValueError("Expected one labeled journey, schema_version 1")
    events = data["events"]
    if not isinstance(events, list) or not events:
        raise ValueError("Expected at least one event")
    seen = set()
    signals = []
    last_ms = None
    previous = None
    for index, event in enumerate(events):
        keys = {"id", "action", "target", "before", "after"}
        if (not isinstance(event, dict) or set(event) not in (keys, keys | {"ms"})
                or not all(isinstance(event[k], str) and TOKEN.fullmatch(event[k]) for k in keys)
                or event["action"] not in ACTIONS or event["id"] in seen):
            raise ValueError(f"Invalid event at index {index}")
        seen.add(event["id"])
        if "ms" in event:
            now = event["ms"]
            if type(now) is not int or now < 0 or (last_ms is not None and now < last_ms):
                raise ValueError("Expected non-decreasing relative milliseconds")
            last_ms = now
        if previous and previous["after"] == event["before"]:
            pair = [previous["id"], event["id"]]
            if (previous["before"] == event["after"] and event["before"] != event["after"]):
                signals.append(dict(kind="return-to-state", evidence=pair))
            if (previous["action"] == event["action"] == "click"
                    and previous["target"] == event["target"]
                    and previous["before"] == event["before"] == event["after"]):
                signals.append(dict(kind="repeated-click-same-state", evidence=pair))
        previous = event
    elapsed = None
    if len(events) > 1 and "ms" in events[0] and "ms" in events[-1]:
        elapsed = events[-1]["ms"] - events[0]["ms"]
    return dict(schema_version=1, source=data["source"], assisted=data["assisted"],
                actions=len(events), observed_span_ms=elapsed,
                candidates=signals, advisory=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="JSON file or - for stdin")
    arg = parser.parse_args()
    try:
        raw = sys.stdin.read() if arg.input == "-" else Path(arg.input).read_text(encoding="utf-8")
        print(json.dumps(summarize(json.loads(raw)), ensure_ascii=False, indent=2))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
