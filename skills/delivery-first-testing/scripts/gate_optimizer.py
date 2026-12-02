#!/usr/bin/env python3
"""Optional portfolio advice from existing receipts; no tests, edits or task mutations."""
from __future__ import annotations

import json
import math
import sys

from budget_governor import enum, mapping, names, number, require, text, PROFILES, DESTINATIONS, PRESSURES


def analyze(packet):
    mapping(packet, "schemaVersion project gateRef profile destination budgetMs mode comparableKey runs")
    require(type(packet["schemaVersion"]) is int and packet["schemaVersion"] == 1, "invalid schema")
    project, gate, key = (text(packet[k]) for k in ("project", "gateRef", "comparableKey"))
    profile = enum(packet["profile"], PROFILES)
    destination = enum(packet["destination"], DESTINATIONS)
    mode = enum(packet["mode"], {"disabled", "suggest", "auto-optional", "campaign"})
    budget = number(packet["budgetMs"])
    require(budget > 0, "positive budget required")
    runs = packet["runs"]
    require(isinstance(runs, list) and len(runs) <= 100, "bounded historical inventory required")
    seen, comparable, pressure_runs, opportunities = set(), [], [], []
    for r in runs:
        mapping(r, "runRef comparableKey pressure elapsedMs complete checks latePrerequisiteRefs")
        ref = text(r["runRef"])
        require(ref not in seen, "duplicate run")
        seen.add(ref)
        text(r["comparableKey"])
        pressure = enum(r["pressure"], PRESSURES)
        elapsed = number(r["elapsedMs"])
        require(type(r["complete"]) is bool, "complete must be boolean")
        late = names(r["latePrerequisiteRefs"])
        rows = r["checks"]
        require(isinstance(rows, list) and len(rows) <= 256, "invalid check inventory")
        ids, equivalent, setups = set(), {}, {}
        eligible, cut = 0, 0
        for c in rows:
            mapping(c, "id status optional elapsedMs evidenceRef fingerprint setupFingerprint")
            cid = text(c["id"])
            require(cid not in ids, "duplicate execution id")
            ids.add(cid)
            status = enum(c["status"], {"PASS", "FAIL", "BLOCKED", "CANCELLED", "DEFERRED", "NOT_RUN"})
            require(type(c["optional"]) is bool, "optional flag required")
            duration = number(c["elapsedMs"], nullable=True)
            text(c["evidenceRef"])
            if c["optional"]:
                eligible += 1
                cut += status in {"CANCELLED", "DEFERRED"}
            # Fingerprints must already include exact inputs, oracle, role,
            # coverage, environment, dependencies and effect scope. Not names.
            if c["fingerprint"] is not None:
                text(c["fingerprint"])
                if status == "PASS" and duration is not None:
                    equivalent.setdefault(c["fingerprint"], []).append(c)
            if c["setupFingerprint"] is not None:
                text(c["setupFingerprint"])
                if status == "PASS":
                    setups.setdefault(c["setupFingerprint"], []).append(c)
        if r["comparableKey"] != key:
            continue
        if pressure != "HEALTHY":
            pressure_runs.append({"runRef": ref, "pressure": pressure, "elapsedMs": elapsed})
        if r["complete"] and pressure == "HEALTHY":
            comparable.append(elapsed)
        if mode == "disabled":
            continue
        for group in equivalent.values():
            if len(group) > 1:
                costs = [c["elapsedMs"] for c in group]
                opportunities.append({"kind": "REUSE_EQUIVALENT_EXECUTION", "runRef": ref,
                    "checkIds": sorted(c["id"] for c in group), "evidenceRefs": [c["evidenceRef"] for c in group],
                    "duplicateExecutionMs": sum(costs) - max(costs), "requiresProof": True})
        for group in setups.values():
            if len(group) > 1 and len({c["fingerprint"] for c in group}) > 1:
                opportunities.append({"kind": "COMPOSE_SETUP", "runRef": ref,
                    "checkIds": sorted(c["id"] for c in group), "requiresProof": True})
        if late:
            opportunities.append({"kind": "MOVE_PREREQUISITES_EARLIER", "runRef": ref,
                                  "evidenceRefs": sorted(late), "requiresProof": True})
        if eligible and cut >= 2 and cut * 10 >= eligible * 3 and pressure == "HEALTHY":
            opportunities.append({"kind": "REVIEW_OPTIONAL_PORTFOLIO", "runRef": ref,
                                  "cut": cut, "eligible": eligible, "requiresProof": True})
    durations = sorted(comparable)
    p95 = durations[math.ceil(len(durations) * .95) - 1] if len(durations) >= 5 else None
    repeated = sum(d > budget + budget // 4 for d in durations) >= 2
    if mode != "disabled" and repeated:
        opportunities.append({"kind": "REVIEW_INTRINSIC_OVERRUN", "comparableSamples": len(durations),
                              "p95Ms": p95, "targetMs": budget, "requiresProof": True})
    material = bool(opportunities)
    # No automatic task on an isolated resource-pressure episode. An explicit
    # opt-in creation policy still needs host corroboration, not JSON authority.
    proposal = None
    if mode != "disabled" and material:
        proposal = {"dedupeKey": [project, gate, profile, destination], "mode": mode,
                    "label": "delivery:optional-optimization", "blocking": False,
                    "userSelectable": True, "creationCandidate": mode in {"auto-optional", "campaign"},
                    "title": f"Adjust {gate} to {profile} validation budget",
                    "targetMs": budget,
                    "acceptance": ["Preserve required guarantees and independence",
                                   "Measure comparable before/after delivery cost and escaped defects",
                                   "Reuse or compose before adding permanent tests"],
                    "requiresHostCorroboration": True}
    return {"schemaVersion": 1, "comparableSamples": len(durations), "p95Ms": p95,
            "resourcePressureRuns": pressure_runs, "opportunities": opportunities,
            "proposal": proposal, "authorized": False, "runtimeVerified": False}


def main():
    try:
        raw = sys.stdin.buffer.read(1024 * 1024 + 1)
        require(len(raw) <= 1024 * 1024, "input too large")
        print(json.dumps(analyze(json.loads(raw)), sort_keys=True))
    except (ValueError, KeyError, TypeError) as exc:
        print(str(exc), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
