#!/usr/bin/env python3
"""Aggregate observed blocker episodes without claiming causality or storing another ledger."""
from __future__ import annotations

import json
import sys
from collections import defaultdict

MAX_BYTES = 262144
KINDS = {"technical", "ownership", "resource", "integration", "artifact",
         "evidence", "authority", "external", "unknown", "scope", "repeated-failure"}


def text(value, label):
    if not isinstance(value, str) or not value.strip() or len(value.encode()) > 1024 or any(ord(c) < 32 for c in value):
        raise ValueError("invalid " + label)
    return value


def inventory(value, label, limit):
    if not isinstance(value, list) or not value or len(value) > limit:
        raise ValueError("invalid " + label)
    entries = [text(x, label) for x in value]
    if len(set(entries)) != len(entries):
        raise ValueError("duplicate " + label)
    return entries


def summarize(payload):
    if (not isinstance(payload, dict) or set(payload) != {"schemaVersion", "kind", "cycleRef", "episodes"}
            or type(payload["schemaVersion"]) is not int or payload["schemaVersion"] != 1
            or payload["kind"] != "flow-cycle-observations"):
        raise ValueError("invalid cycle observation")
    cycle = text(payload["cycleRef"], "cycle reference")
    rows = payload["episodes"]
    if not isinstance(rows, list) or len(rows) > 1024:
        raise ValueError("invalid episodes")
    seen = set()
    grouped = defaultdict(list)
    for row in rows:
        if not isinstance(row, dict) or set(row) != {"id", "rootKey", "category", "taskIds", "status",
                                                     "resolutionMs", "evidenceRefs"}:
            raise ValueError("invalid blocker episode")
        eid = text(row["id"], "episode id")
        root = text(row["rootKey"], "root key")
        if eid in seen or row["category"] not in KINDS or row["status"] not in ("resolved", "open"):
            raise ValueError("duplicate episode or invalid classification")
        seen.add(eid)
        inventory(row["taskIds"], "affected tasks", 256)
        inventory(row["evidenceRefs"], "primary evidence", 32)
        duration = row["resolutionMs"]
        if duration is not None and (type(duration) is not int or not 0 <= duration <= 2**53-1):
            raise ValueError("invalid duration")
        if row["status"] == "open" and duration is not None:
            raise ValueError("open episodes cannot have a resolution duration")
        grouped[(row["category"], root)].append(row)
    groups = []
    for (category, root), episodes in sorted(grouped.items()):
        groups.append({"category":category,"rootKey":root,"episodes":len(episodes),
                       "taskIds":sorted({tid for e in episodes for tid in e["taskIds"]}),
                       "episodeIds":sorted(e["id"] for e in episodes),
                       "evidenceRefs":sorted({ref for e in episodes for ref in e["evidenceRefs"]})})
    recurring = sorted((g for g in groups if g["episodes"] > 1),
                       key=lambda g: (-g["episodes"],g["category"],g["rootKey"]))
    resolved = [r for r in rows if r["status"] == "resolved"]
    measured = [r["resolutionMs"] for r in resolved if r["resolutionMs"] is not None]
    metrics = {"resolvedBlockers":len(resolved),"unresolvedBlockers":len(rows)-len(resolved),
               "recurringBlockerRoots":len(recurring)}
    if resolved and len(measured) == len(resolved):
        metrics["blockerResolutionMs"] = sum(measured)
    return {"schemaVersion":1,"kind":"flow-cycle-summary","cycleRef":cycle,
            "status":"OBSERVATIONS_ONLY" if rows else "NOT_OBSERVED",
            "metrics":metrics,"measuredResolutionEpisodes":len(measured),
            "recurringRoots":recurring,"groups":groups,"authorized":False,
            "runtimeVerified":False,
            "notice":"Root grouping is a review candidate, not proven causality; summed durations can overlap."}


def main():
    try:
        raw = sys.stdin.buffer.read(MAX_BYTES + 1)
        if len(raw) > MAX_BYTES:
            raise ValueError("input too large")
        print(json.dumps(summarize(json.loads(raw)), sort_keys=True))
        return 0
    except (ValueError, KeyError, TypeError, OSError) as exc:
        print(str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
