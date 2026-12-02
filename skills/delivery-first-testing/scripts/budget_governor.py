#!/usr/bin/env python3
"""Pure delivery budget advisor. Observations must be authenticated by the host.
No commands, clocks, cancellation, publication or task mutations are performed.
"""
from __future__ import annotations

import json
import sys

PROFILES = {"V0": (2, 5), "V1": (5, 10), "V2": (10, 15),
            "V3": (20, 30), "V4": (45, 60)}
DESTINATIONS = {"development", "merge", "integration", "rc", "release", "audit"}
CLASSES = {"REQUIRED", "ASSURANCE", "ADVISORY", "CAMPAIGN"}
STATUSES = {"PENDING", "RUNNING", "PASS", "FAIL", "BLOCKED", "CANCELLED",
            "DEFERRED", "CANCEL_REQUESTED", "UNKNOWN"}
PRESSURES = {"HEALTHY", "BUSY", "SATURATED", "CRITICAL", "UNKNOWN"}
ACTIVE = {"RUNNING", "CANCEL_REQUESTED", "UNKNOWN"}
MAX_INPUT = 1024 * 1024


def require(condition, message):
    if not condition:
        raise ValueError(message)


def mapping(value, keys):
    require(isinstance(value, dict) and set(value) == set(keys.split()),
            "unexpected/missing fields")
    return value


def text(value):
    require(isinstance(value, str) and bool(value.strip()), "nonempty reference required")
    return value


def number(value, nullable=False):
    if nullable and value is None:
        return None
    require(type(value) is int and value >= 0, "nonnegative integer required")
    return value


def flag(value):
    require(type(value) is bool, "boolean required")
    return value


def enum(value, choices):
    require(isinstance(value, str) and value in choices, "invalid enum")
    return value


def names(value):
    require(isinstance(value, list), "list required")
    result = [text(x) for x in value]
    require(len(set(result)) == len(result), "duplicate identifier")
    return set(result)


def evaluate(payload):
    """Return one advisory next action and an optional optimization proposal."""
    mapping(payload, "schemaVersion policy plan observation")
    require(type(payload["schemaVersion"]) is int and payload["schemaVersion"] == 1,
            "unsupported schema")
    p = mapping(payload["policy"], "approvalRef scopeDigest profile destination "
                "validationBudgetMs deliveryBudgetMs deliveryReserveMs overrun "
                "optimization fallbackDestinations")
    plan = mapping(payload["plan"], "scopeDigest planDigest project gateRef "
                   "requiredGuarantees mandatoryCheckIds checks")
    obs = mapping(payload["observation"], "scopeDigest planDigest elapsedMs "
                  "preflight preflightRef pressure resourceRef deliveryRemainingMs "
                  "deliveryResourceReady checks")
    for value in (p["approvalRef"], p["scopeDigest"], plan["planDigest"],
                  plan["project"], plan["gateRef"], obs["preflightRef"], obs["resourceRef"]):
        text(value)
    require(p["scopeDigest"] == plan["scopeDigest"] == obs["scopeDigest"]
            and plan["planDigest"] == obs["planDigest"], "stale or different scope/plan")
    profile = enum(p["profile"], PROFILES)
    destination = enum(p["destination"], DESTINATIONS)
    validation = number(p["validationBudgetMs"])
    total = number(p["deliveryBudgetMs"])
    reserve = number(p["deliveryReserveMs"])
    require(0 < validation <= total and 0 <= reserve < total,
            "invalid budget")
    overrun = enum(p["overrun"], {"deliver", "ask"})
    optimization = enum(p["optimization"], {"disabled", "suggest", "auto-optional", "campaign"})
    fallback = names(p["fallbackDestinations"])
    require(fallback <= DESTINATIONS - {destination}, "invalid fallback")
    elapsed = number(obs["elapsedMs"])
    preflight = enum(obs["preflight"], {"READY", "BLOCKED", "UNKNOWN"})
    pressure = enum(obs["pressure"], PRESSURES)
    delivery = number(obs["deliveryRemainingMs"], nullable=True)
    delivery_resource = flag(obs["deliveryResourceReady"])
    required = names(plan["requiredGuarantees"])
    mandatory = names(plan["mandatoryCheckIds"])
    require(bool(required), "explicit destination guarantees required")

    checks = {}
    dependencies = {}
    require(isinstance(plan["checks"], list), "checks required")
    for c in plan["checks"]:
        require(isinstance(c, dict), "check object required")
        mapping({k: v for k, v in c.items() if k != "dependsOn"}, "id class covers minProfile priority")
        cid = text(c["id"])
        require(cid not in checks, "duplicate check")
        category = enum(c["class"], CLASSES)
        covers = names(c["covers"])
        enum(c["minProfile"], PROFILES)
        number(c["priority"])
        checks[cid] = (c, category, covers)
        dependencies[cid] = names(c.get("dependsOn", []))
    required_ids = {cid for cid, (_, category, _) in checks.items() if category == "REQUIRED"}
    require(mandatory <= required_ids, "mandatory check cannot be optional")
    require(all(ds <= set(checks) for ds in dependencies.values()), "unknown dependency")
    require(all(dependencies[cid] <= required_ids for cid in required_ids),
            "required check cannot depend on optional work")
    # Kahn traversal detects cycles without deep recursion.
    from graphlib import TopologicalSorter, CycleError
    try:
        tuple(TopologicalSorter(dependencies).static_order())
    except CycleError as exc:
        raise ValueError("cyclic check dependencies") from exc
    planned = set().union(*(checks[cid][2] for cid in required_ids))
    require(required <= planned, "required guarantees need required instruments")

    observed = {}
    require(isinstance(obs["checks"], list), "check observations required")
    for o in obs["checks"]:
        mapping(o, "id status remainingMs estimateRef evidenceRef operationRef cancelSafe resourceReady")
        cid = text(o["id"])
        require(cid in checks and cid not in observed, "unknown or duplicate observation")
        status = enum(o["status"], STATUSES)
        estimate = number(o["remainingMs"], nullable=True)
        flag(o["cancelSafe"])
        if o["resourceReady"] is not None:
            flag(o["resourceReady"])
        if estimate is not None:
            text(o["estimateRef"])
        if status in {"PASS", "FAIL", "BLOCKED", "CANCELLED", "DEFERRED"}:
            text(o["evidenceRef"])
        if status in ACTIVE:
            text(o["operationRef"])
        observed[cid] = o
    require(set(observed) == set(checks), "incomplete observations")
    def prerequisites_ready(cid):
        return all(observed[d]["status"] == "PASS" for d in dependencies[cid])
    require(all(prerequisites_ready(cid) for cid, o in observed.items()
                if o["status"] in {"PASS", "RUNNING"}), "unmet check prerequisites")

    pending_required = sorted(cid for cid in required_ids if observed[cid]["status"] != "PASS")
    passed_coverage = set().union(*(checks[cid][2] for cid in required_ids - set(pending_required)))
    missing = sorted(required - passed_coverage)
    active = sorted(cid for cid, o in observed.items() if o["status"] in ACTIVE)
    uncertain = [cid for cid in active if observed[cid]["status"] != "RUNNING"]
    failed = sorted(cid for cid, o in observed.items() if o["status"] == "FAIL")
    eligible_optional = {
        cid for cid, (c, category, _) in checks.items()
        if category in {"ASSURANCE", "ADVISORY"}
        and int(c["minProfile"][1]) <= int(profile[1])
    } - required_ids
    optional_pending = sorted(cid for cid in eligible_optional
                              if observed[cid]["status"] == "PENDING")
    optional_unfinished = sorted(cid for cid in eligible_optional
                                 if observed[cid]["status"] != "PASS")
    # Reserve cannot be borrowed by validation. Forecasts include cleanup; the
    # conservative serial bound never assumes unobserved parallel capacity.
    remaining = max(0, min(validation - elapsed, total - elapsed - max(reserve, delivery or 0)))
    total_remaining = max(0, total - elapsed)
    def cost(ids):
        values = [observed[cid]["remainingMs"] for cid in ids]
        return None if any(v is None for v in values) else sum(values)

    required_cost = cost(pending_required)
    optional_cost = cost(optional_pending)
    full_cost = cost(set(pending_required) | set(optional_pending) | set(active))
    active_required_cost = cost(set(pending_required) | set(active))
    budget_risk = full_cost is not None and full_cost > remaining
    cutoff = remaining == 0 or budget_risk or pressure in {"SATURATED", "CRITICAL"}
    optimization_candidate = (
        elapsed > validation + validation // 4
        or (full_cost is not None and full_cost > remaining + max(1000, validation // 4))
        or (bool(eligible_optional) and len(optional_unfinished) * 10 >= len(eligible_optional) * 3
            and (len(optional_unfinished) >= 2 or (optional_cost or 0) >= validation // 4
                 or elapsed >= validation))
    )

    def result(action, reason, ids=(), skipped=()):
        # Resource contention is an attenuant, not permission to extend time.
        proposal = None
        if (optimization != "disabled" and optimization_candidate
                and (cutoff or action in {"RECONCILE_DESTINATION", "REQUEST_DECISION", "OFFER_FALLBACK"})):
            proposal = {"mode": optimization, "blocking": False,
                        "dedupeKey": [plan["project"], plan["gateRef"], profile, destination],
                        "cause": ("RESOURCE_PRESSURE" if pressure in {"BUSY", "SATURATED", "CRITICAL"}
                                  else "BUDGET_OR_COVERAGE"),
                        "reevaluateAfterComparableRun": pressure in {"BUSY", "SATURATED", "CRITICAL"},
                        "userSelectable": True}
        return {"schemaVersion": 1, "action": action, "reason": reason,
                "checkIds": list(ids), "deferCandidates": sorted(set(skipped)),
                "pendingRequired": pending_required, "missingGuarantees": missing,
                "activeChecks": active, "failedChecks": failed,
                "validationRemainingMs": remaining, "deliveryRemainingMs": total_remaining,
                "requiredForecastMs": required_cost, "optionalForecastMs": optional_cost,
                "budgetRisk": budget_risk, "pressure": pressure,
                "resourceAdvice": {"HEALTHY": "NORMAL", "BUSY": "REDUCE_CONCURRENCY",
                                   "SATURATED": "PRESERVE_DELIVERY_CAPACITY",
                                   "CRITICAL": "DO_NOT_ADMIT_HEAVY_WORK",
                                   "UNKNOWN": "VERIFY_CAPACITY"}[pressure],
                "fallbackDestinations": sorted(fallback), "optimization": proposal,
                "scopeDigest": plan["scopeDigest"], "planDigest": plan["planDigest"],
                "authorized": False, "runtimeVerified": False}

    def unavailable(reason):
        return result("OFFER_FALLBACK" if fallback and overrun == "deliver" else
                      "REQUEST_DECISION", reason)

    if failed:
        return result("TRIAGE_FAILURE", "Observed failure must be reconciled, even if optional", failed)
    if uncertain:
        return result("RECONCILE_OPERATION", "Unknown or cancelling effects retain reservations", uncertain)
    if active:
        optional_active = [cid for cid in active if cid not in required_ids]
        # Prefer finishing a cheap active check over cancelling it because of a
        # different expensive optional check that has not even started.
        must_cut = (remaining == 0 or pressure in {"SATURATED", "CRITICAL"}
                    or active_required_cost is None or active_required_cost > remaining
                    or preflight != "READY" or delivery is None
                    or any(cid not in eligible_optional for cid in optional_active))
        if overrun == "ask" and must_cut and remaining > 0:
            return result("REQUEST_DECISION", "Forecast exceeds authorization; do not launch more")
        if must_cut and optional_active:
            safe = [cid for cid in optional_active if observed[cid]["cancelSafe"]]
            if safe:
                return result("CANCEL_CHECKS", "Cut optional work; confirm native terminal before delivery", safe)
            return result("RECONCILE_OPERATION", "Optional operation cannot be safely interrupted", optional_active)
        if remaining == 0 or pressure == "CRITICAL":
            safe = [cid for cid in active if observed[cid]["cancelSafe"]]
            if safe:
                return result("CANCEL_CHECKS", "Hard limit or resource protection; required evidence remains pending", safe)
            return result("RECONCILE_OPERATION", "Unsafe to cancel; do not launch overlapping effects", active)
        if preflight != "READY" or required_cost is None or required_cost > remaining or delivery is None:
            return result("REQUEST_DECISION", "Required active forecast is infeasible or unknown")
        return result("OBSERVE_ACTIVE", "Adopt existing operation; no duplicate launch", active)
    if preflight != "READY":
        return unavailable("Preflight is blocked or unknown")
    if delivery is None:
        return result("REQUEST_DECISION", "Delivery forecast unknown; reserve or bounded probe needs approval")
    if pending_required:
        if any(observed[cid]["status"] != "PENDING" for cid in pending_required):
            return unavailable("Required check was not completed; replan or resolve original result")
        if required_cost is None or required_cost > remaining or remaining == 0:
            return unavailable("Required validation does not fit; cannot silently downgrade guarantees")
        if pressure == "CRITICAL":
            return unavailable("Resource pressure prevents admitting required work")
        runnable = [cid for cid in pending_required if prerequisites_ready(cid)
                    and observed[cid]["resourceReady"] is True]
        if not runnable:
            return unavailable("Required resources or prerequisites not ready")
        cid = min(runnable, key=lambda x: (observed[x]["remainingMs"], -checks[x][0]["priority"], x))
        return result("RUN_CHECK", "Required work fits conservative forecast", [cid])
    if not delivery_resource or delivery > total_remaining:
        return unavailable("Destination resources or total delivery budget insufficient")
    if overrun == "ask" and cutoff and optional_unfinished:
        return result("REQUEST_DECISION", "Optional validation exceeds selected budget or resources")
    if remaining > 0 and pressure not in {"SATURATED", "CRITICAL"}:
        fitting = [cid for cid in optional_pending if observed[cid]["remainingMs"] is not None
                   and observed[cid]["remainingMs"] <= remaining
                   and observed[cid]["resourceReady"] is True and prerequisites_ready(cid)]
        if fitting:
            cid = min(fitting, key=lambda x: (-checks[x][0]["priority"], observed[x]["remainingMs"], x))
            return result("RUN_CHECK", "Highest priority optional check fits remaining budget", [cid])
    if overrun == "ask" and optional_pending:
        return result("REQUEST_DECISION", "Optional checks have unknown or excessive cost")
    return result("RECONCILE_DESTINATION", "Required evidence observed; host rechecks authority and exact candidate",
                  skipped=[cid for cid, o in observed.items()
                           if cid not in required_ids and o["status"] != "PASS"])


def main():
    try:
        raw = sys.stdin.buffer.read(MAX_INPUT + 1)
        require(len(raw) <= MAX_INPUT, "input too large")
        print(json.dumps(evaluate(json.loads(raw)), ensure_ascii=False, sort_keys=True))
    except (ValueError, KeyError, TypeError, OSError) as exc:
        print(str(exc), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
