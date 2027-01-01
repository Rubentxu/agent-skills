#!/usr/bin/env python3
"""Project authenticated v1 verification receipts into a governor observation.
No new proof system, execution, or authority. Host confirms primary evidence.
"""
from __future__ import annotations

import copy
import json
import sys

from budget_governor import evaluate, mapping, require, text
from verification_plan import digest, receipts


def project(packet):
    mapping(packet, "verificationPlan observations governor commands confirmed")
    source, observations = packet["verificationPlan"], packet["observations"]
    assessment = receipts(source, observations)
    payload = copy.deepcopy(packet["governor"])
    evaluate(payload)
    plan, obs = payload["plan"], payload["observation"]
    require(source["repository"] == plan["project"], "repository identity mismatch")
    if "destination" in source:
        require(source["destination"] == payload["policy"]["destination"], "different destination")
    checks = {c["id"]: c for c in source["checks"]}
    target = {c["id"]: c for c in plan["checks"]}
    rows = {r["id"]: r for r in obs["checks"]}
    original = {r["id"]: r for r in observations["receipts"]}
    require(isinstance(packet["commands"], dict), "command inventory required")
    verified = packet["confirmed"]
    require(isinstance(verified, list) and len(verified) <= 64, "bounded confirmations required")
    eligible = {}
    for c in verified:
        mapping(c, "id runnerRef verificationRef scopeDigest planDigest checkDigest commandDigest treeDigest environmentDigest")
        cid = text(c["id"])
        require(cid not in eligible and cid in checks and cid in target and cid in original,
                "unknown or duplicate confirmation")
        text(c["verificationRef"])
        old, new = checks[cid], target[cid]
        if original[cid]["treeDigest"] != observations["treeDigest"]:
            require(cid not in plan["mandatoryCheckIds"], "mandatory target needs current tree evidence")
        spec = packet["commands"].get(cid)
        require(isinstance(spec, dict) and spec.get("argv") == old["argv"] and spec.get("cwd") == old["cwd"],
                "different instrument")
        require(set(old["covers"]) == set(new["covers"]), "different guarantee coverage")
        require(not (old["mandatory"] or old["independent"] or old.get("globalGate")) or new["class"] == "REQUIRED",
                "required or independent instrument downgraded")
        require(c["scopeDigest"] == plan["scopeDigest"] and c["planDigest"] == plan["planDigest"]
                and c["checkDigest"] == digest(old) and c["commandDigest"] == digest(spec)
                and c["runnerRef"] == original[cid]["runnerRef"]
                and c["treeDigest"] == observations["treeDigest"]
                and c["environmentDigest"] == observations["environmentDigest"], "stale confirmation")
        require(assessment["checks"][cid] == "REUSABLE_CANDIDATE", "receipt is not reusable")
        eligible[cid] = c
    failures = [{"id": r["id"], "runnerRef": r["runnerRef"], "outcome": r["outcome"]}
                for r in original.values() if r["outcome"] in {"FAIL", "BLOCKED"}]
    result = {"governor": payload, "reuseCandidates": assessment["reuseCandidates"],
              "reused": [], "sourceFailures": failures, "authorized": False, "runtimeVerified": False}
    if failures:
        result["action"] = "TRIAGE_SOURCE"
        return result
    # Never overwrite an observed failure, blocked or live operation. A
    # dependency newly added to the target must also have evidence before reuse.
    remaining = set(eligible)
    while remaining:
        ready = sorted(cid for cid in remaining if rows[cid]["status"] == "PENDING"
                       and all(rows[d]["status"] == "PASS" for d in target[cid].get("dependsOn", [])))
        if not ready:
            break
        for cid in ready:
            c = eligible[cid]
            rows[cid].update(status="PASS", remainingMs=0, evidenceRef=c["verificationRef"], operationRef=None)
            result["reused"].append({"id": cid, "runnerRef": c["runnerRef"], "verificationRef": c["verificationRef"]})
            remaining.remove(cid)
    result["unapplied"] = sorted(remaining)
    result["action"] = "RECONCILE_OBSERVATION"
    result["decision"] = evaluate(payload)
    return result


def main():
    try:
        raw = sys.stdin.buffer.read(1024 * 1024 + 1)
        require(len(raw) <= 1024 * 1024, "input too large")
        print(json.dumps(project(json.loads(raw)), sort_keys=True))
    except (ValueError, KeyError, TypeError) as exc:
        print(str(exc), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
