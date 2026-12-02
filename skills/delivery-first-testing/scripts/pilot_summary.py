#!/usr/bin/env python3
"""Opt-in descriptive comparison of existing delivery receipts, never a gate."""
from __future__ import annotations

import json
import math
from statistics import median
import sys


def require(ok, message):
    if not ok:
        raise ValueError(message)


def summarize(packet):
    require(packet.get("schemaVersion") == 1, "invalid pilot schema")
    budget, total = packet["validationBudgetMs"], packet["deliveryBudgetMs"]
    require(type(budget) is int and type(total) is int and 0 < budget <= total, "invalid budgets")
    guarantee = packet["guaranteeDigest"]
    require(isinstance(guarantee, str) and len(guarantee) == 64 and
            all(c in "0123456789abcdef" for c in guarantee), "guarantee digest required")
    seen, groups, cohorts = set(), {}, {}
    def stats(values):
        values = sorted(values)
        return {"samples": len(values), "medianMs": median(values) if values else None,
                "p95Ms": values[math.ceil(.95 * len(values)) - 1] if len(values) >= 5 else None}
    for cohort in ("baseline", "candidate"):
        rows = packet[cohort]
        require(isinstance(rows, list) and len(rows) <= 1000, "bounded receipt inventory required")
        summary = {"attempts": len(rows), "deliveredWithGuarantees": 0, "withinBudget": 0,
                   "resourceAffected": 0, "unknownEscapes": 0, "observedEscapes": 0}
        cohorts[cohort] = summary
        for row in rows:
            require(set(row) == {"runRef", "evidenceRef", "comparableKey", "guaranteeDigest", "pressure",
                    "validationMs", "deliveryMs", "delivered", "requiredSatisfied", "escapedDefects"}, "invalid receipt")
            for k in ("runRef", "evidenceRef", "comparableKey"):
                require(isinstance(row[k], str) and row[k].strip(), "missing observation reference")
            require(row["runRef"] not in seen and row["guaranteeDigest"] == guarantee, "duplicate or different guarantee set")
            seen.add(row["runRef"])
            v, d, e = (row[k] for k in ("validationMs", "deliveryMs", "escapedDefects"))
            require(type(v) is int and type(d) is int and 0 <= v <= d and
                    (e is None or type(e) is int and e >= 0), "invalid observed cost")
            require(type(row["delivered"]) is bool and type(row["requiredSatisfied"]) is bool, "invalid outcome")
            require(row["pressure"] in {"HEALTHY", "BUSY", "SATURATED", "CRITICAL", "UNKNOWN"}, "invalid pressure")
            good = row["delivered"] and row["requiredSatisfied"]
            summary["deliveredWithGuarantees"] += good
            summary["withinBudget"] += good and v <= budget and d <= total
            summary["resourceAffected"] += row["pressure"] != "HEALTHY"
            summary["unknownEscapes"] += e is None
            summary["observedEscapes"] += e or 0
            # Compare speed only in like-for-like healthy successful runs;
            # failures and contention remain visible in the cohort totals.
            if good and row["pressure"] == "HEALTHY":
                groups.setdefault(row["comparableKey"], {"baseline": [], "candidate": []})[cohort].append(row)
    comparisons = []
    for key, group in sorted(groups.items()):
        a, b = group["baseline"], group["candidate"]
        av, bv = stats([r["validationMs"] for r in a]), stats([r["validationMs"] for r in b])
        ad, bd = stats([r["deliveryMs"] for r in a]), stats([r["deliveryMs"] for r in b])
        comparisons.append({"comparableKey": key, "baselineValidation": av, "candidateValidation": bv,
                            "baselineDelivery": ad, "candidateDelivery": bd,
                            "observedMedianDeliveryDeltaMs": bd["medianMs"] - ad["medianMs"] if a and b else None,
                            "sampleLimitation": min(len(a), len(b)) < 5})
    return {"schemaVersion": 1, "cohorts": cohorts, "comparisons": comparisons,
            "status": "DESCRIPTIVE_ONLY" if any(c["observedMedianDeliveryDeltaMs"] is not None for c in comparisons)
                      else "INSUFFICIENT_COMPARABLE_OBSERVATIONS", "blocking": False,
            "authorized": False, "runtimeVerified": False}


def main():
    raw = sys.stdin.buffer.read(1024 * 1024 + 1)
    require(len(raw) <= 1024 * 1024, "input too large")
    print(json.dumps(summarize(json.loads(raw)), sort_keys=True))


if __name__ == "__main__":
    main()
