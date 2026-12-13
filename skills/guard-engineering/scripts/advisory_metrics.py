"""Aggregate explicitly attributed observations; no network, repo reads or gates."""
import argparse
import json
import statistics
from pathlib import Path

METRICS = (
    "elapsedMs", "advisoryMs", "tokens", "contextBytes", "calls", "reused",
    "findings", "confirmed", "dismissed", "actedOn",
)
COHORTS = ("baseline", "advisory")
STATES = ("observed", "partial", "not-run", "unknown")


def summarize(values):
    return {"observed": len(values),
            "median": statistics.median(values) if values else None}


def aggregate(data):
    if not isinstance(data, dict) or type(data.get("schemaVersion")) is not int or data["schemaVersion"] != 1 or not isinstance(data.get("runs"), list):
        raise ValueError("Expected schemaVersion 1 and runs array")
    seen, pairs = set(), {}
    cohorts = {key: [] for key in COHORTS}
    for run in data["runs"]:
        if not isinstance(run, dict):
            raise ValueError("Each run must be an object")
        for key in ("runId", "sourceRef"):
            if not isinstance(run.get(key), str) or not run[key].strip():
                raise ValueError(f"Missing {key}")
        if run["runId"] in seen:
            raise ValueError("Duplicate runId")
        seen.add(run["runId"])
        cohort, status = run.get("cohort"), run.get("status")
        if cohort not in COHORTS or status not in STATES:
            raise ValueError("Unknown cohort or status")
        metrics = run.get("metrics", {})
        if not isinstance(metrics, dict) or set(metrics) - set(METRICS):
            raise ValueError("Unknown metric")
        for value in metrics.values():
            if value is not None and (type(value) is not int or value < 0):
                raise ValueError("Metrics must be nonnegative integers or null")
        f, c, d, a = (metrics.get(k) for k in ("findings", "confirmed", "dismissed", "actedOn"))
        if ((f is not None and any(x is not None and x > f for x in (c, d, a)))
                or (f is not None and c is not None and d is not None and c + d > f)
                or (c is not None and a is not None and a > c)):
            raise ValueError("Inconsistent finding counts")
        cohorts[cohort].append(run)
        pair = run.get("pairId")
        if pair is not None:
            if not isinstance(pair, str) or not pair.strip():
                raise ValueError("Invalid pairId")
            group = pairs.setdefault(pair, {})
            if cohort in group:
                raise ValueError("Duplicate cohort within pair")
            group[cohort] = run
    result = {}
    for cohort, runs in cohorts.items():
        result[cohort] = {
            "runs": len(runs),
            "states": {s: sum(r["status"] == s for r in runs) for s in STATES},
            "metrics": {k: summarize([r.get("metrics", {})[k] for r in runs
                                       if r.get("metrics", {}).get(k) is not None])
                        for k in METRICS},
        }
    complete = [p for p in pairs.values() if all(c in p for c in COHORTS)]
    deltas = {}
    for key in METRICS:
        values = []
        for pair in complete:
            a = pair["advisory"].get("metrics", {}).get(key)
            b = pair["baseline"].get("metrics", {}).get(key)
            if a is not None and b is not None:
                values.append(a - b)
        deltas[key] = summarize(values)
    return {"schemaVersion": 1, "kind": "advisory-observation-summary",
            "cohorts": result, "completePairs": len(complete),
            "incompletePairs": len(pairs) - len(complete),
            "pairedDeltaAdvisoryMinusBaseline": deltas,
            "interpretation": "Observational; no causal or acceptance verdict."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    try:
        data = json.loads(args.input.read_text(encoding="utf-8"))
        print(json.dumps(aggregate(data), indent=2))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
