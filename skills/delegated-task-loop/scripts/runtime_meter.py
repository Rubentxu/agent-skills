#!/usr/bin/env python3
"""Project existing telemetry and host observations; no collection, storage or decisions."""
from __future__ import annotations

import json
import math
import sys

from evaluate_runs import number, string

MAX_BYTES = 1048576
UNITS = {"contextTokens": "tokens", "contextWindowTokens": "tokens", "wallElapsedMs": "ms",
         "budgetRemainingMs": "ms", "costUsd": "USD", "operation": "state", "evidence": "state",
         "toolOutputBytes": "bytes"}
USAGE_FIELDS = ("input_tokens", "output_tokens", "cache_read_input_tokens", "cache_creation_input_tokens")


def optional_number(value, name):
    return None if value is None else number(value, name)


def provenance(record, now):
    if record is None:
        return {"sourceRef": None, "observedAtEpochMs": None, "ageMs": None}
    if not isinstance(record, dict) or set(record) - {"value", "sourceRef", "observedAtEpochMs", "basis"}:
        raise ValueError("invalid observed source")
    source = string(record.get("sourceRef"), "source reference")
    observed = optional_number(record.get("observedAtEpochMs"), "observation time")
    if observed is not None and now is not None and observed > now:
        raise ValueError("observation is newer than the supplied clock")
    result = {"sourceRef": source, "observedAtEpochMs": observed,
              "ageMs": now - observed if now is not None and observed is not None else None}
    if "basis" in record:
        result["basis"] = string(record["basis"], "measurement basis", 128)
    return result


def worker_projection(record, now):
    out = {**provenance(record, now), "status": "UNKNOWN", "tokenUnit": "tokens", "durationUnit": "ms",
           "observedUsage": {key: None for key in USAGE_FIELDS}, "totalTokens": None,
           "usageMessages": {}, "assistantMessageIds": None,
           "completedToolUnionMs": None, "openToolCalls": None}
    if record is None or record.get("value") is None:
        return out
    value = record["value"]
    if not isinstance(value, dict) or value.get("kind") != "worker-metrics" or type(value.get("schemaVersion")) is not int or value["schemaVersion"] != 1:
        raise ValueError("expected worker-metrics v1 output")
    status = value.get("status")
    if status not in ("OBSERVED", "PARTIAL", "UNSUPPORTED_OR_EMPTY"):
        raise ValueError("invalid worker telemetry status")
    out["status"] = status
    if status == "UNSUPPORTED_OR_EMPTY":
        return out
    usage, coverage = value.get("observedUsage"), value.get("usageMessages")
    if not isinstance(usage, dict) or not isinstance(coverage, dict):
        raise ValueError("invalid worker usage output")
    out["assistantMessageIds"] = optional_number(value.get("assistantMessageIds"), "message count")
    out["observedUsage"] = {key: optional_number(usage.get(key), key) for key in USAGE_FIELDS}
    out["usageMessages"] = {key: number(coverage[key], "usage coverage") for key in USAGE_FIELDS if key in coverage}
    out["completedToolUnionMs"] = optional_number(value.get("completedToolUnionMs"), "tool union")
    out["openToolCalls"] = optional_number(value.get("openToolCalls"), "open tools")
    # These are provider-specific counters, not a normalized total or current context size.
    return out


def run_projection(record, now):
    out = {**provenance(record, now), "tokenUnit": "tokens", "durationUnit": "ms", "usageBasis": None,
           "observedTotalTokens": None, "completeTotalTokens": None,
           "observedOutputTokens": None, "completeOutputTokens": None,
           "inventoryComplete": None, "elapsedMs": None, "wallByCategoryMs": {}}
    if record is None or record.get("value") is None:
        return out
    value = record["value"]
    if not isinstance(value, dict) or value.get("kind") != "role-cost-assessment" or type(value.get("schemaVersion")) is not int or value["schemaVersion"] != 1:
        raise ValueError("expected role-cost-assessment v1 output")
    if type(value.get("inventoryComplete")) is not bool:
        raise ValueError("invalid role inventory completeness")
    out["inventoryComplete"] = value["inventoryComplete"]
    out["usageBasis"] = string(value.get("usageBasis"), "usage basis")
    across, metrics = value.get("observedAcrossSessions"), value.get("metrics")
    if not isinstance(across, dict) or not isinstance(metrics, dict):
        raise ValueError("invalid role aggregation output")
    for key, label in (("totalTokens", "TotalTokens"), ("outputTokens", "OutputTokens")):
        summary = across.get(key)
        if not isinstance(summary, dict):
            raise ValueError("missing role usage summary")
        observed = optional_number(summary.get("observed"), "observed tokens")
        complete = optional_number(summary.get("complete"), "complete tokens")
        if complete is not None and complete != observed:
            raise ValueError("inconsistent complete token total")
        out["observed" + label] = observed
        out["complete" + label] = complete if value["inventoryComplete"] else None
    reported = optional_number(metrics.get("totalTokens"), "reported total")
    if reported != out["completeTotalTokens"]:
        raise ValueError("inconsistent role inventory total")
    out["elapsedMs"] = optional_number(metrics.get("elapsedMs"), "run wall time")
    out["wallByCategoryMs"] = {key: number(metrics[key], key) for key in
                               ("activeWallMs", "verificationWallMs", "queueWallMs", "coordinationWallMs")
                               if key in metrics}
    # Already aggregated sessions/roles are never added to the worker or to each other again.
    # Wall categories may overlap across concurrent sessions; elapsedMs is the measured run clock.
    return out


def observation(name, record, now):
    out = {**provenance(record, now), "value": None, "unit": UNITS[name]}
    value = record.get("value") if record is not None else None
    if name == "toolOutputBytes":
        if out.get("basis", "observed-utf8") != "observed-utf8":
            raise ValueError("expected observed UTF-8 bytes")
        if value is not None:
            out.update(basis="observed-utf8", coverage="partial")
    if value is None:
        return out
    if name in ("operation", "evidence"):
        allowed = {"healthy", "waiting", "none", "unknown"} if name == "operation" else {"sufficient", "insufficient", "unknown"}
        if not isinstance(value, dict) or set(value) != {"state", "ref"} or value["state"] not in allowed:
            raise ValueError("invalid state observation")
        ref = value["ref"]
        if ref is not None:
            string(ref, "observation reference")
        if value["state"] in {"healthy", "waiting", "sufficient", "insufficient"} and ref is None:
            raise ValueError("state requires primary observation reference")
        out["value"] = dict(value)
    elif name == "costUsd":
        if type(value) not in (int, float) or not math.isfinite(value) or not 0 <= value < 2**53:
            raise ValueError("invalid observed cost")
        if record.get("basis") not in ("reported", "estimated"):
            raise ValueError("cost requires reported or estimated basis")
        out["value"] = value
    else:
        out["value"] = number(value, name)
    return out


def project(value):
    allowed = {"schemaVersion", "kind", "nowEpochMs", "workerMetrics", "roleCost", "observations"}
    if not isinstance(value, dict) or set(value) - allowed or type(value.get("schemaVersion")) is not int or value["schemaVersion"] != 1 or value.get("kind") != "runtime-meter-input":
        raise ValueError("expected runtime-meter-input v1")
    now = optional_number(value.get("nowEpochMs"), "host clock")
    observations = value.get("observations", {})
    if not isinstance(observations, dict) or set(observations) - set(UNITS):
        raise ValueError("unknown host measurement")
    return {"schemaVersion": 1, "kind": "runtime-meter", "nowEpochMs": now,
            "worker": worker_projection(value.get("workerMetrics"), now),
            "run": run_projection(value.get("roleCost"), now),
            "observations": {name: observation(name, observations.get(name), now) for name in UNITS
                             if name != "toolOutputBytes" or name in observations},
            "authorized": False, "runtimeVerified": False}


def main():
    try:
        raw = sys.stdin.buffer.read(MAX_BYTES + 1)
        if len(raw) > MAX_BYTES:
            raise ValueError("input too large")
        print(json.dumps(project(json.loads(raw)), sort_keys=True, ensure_ascii=False))
        return 0
    except (ValueError, KeyError, TypeError, OSError):
        print("runtime meter unavailable; reconcile observed inputs", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
