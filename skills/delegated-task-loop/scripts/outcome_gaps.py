"""Explain pending integrated v2 checks locally. Never accept, execute or retry."""
import json
import sys
from pathlib import Path

from delegation_contract import project_acceptance


def explain(envelope, result, checks):
    report = project_acceptance(envelope, result, checks)
    observed = {row["id"]: row for row in checks["checkResults"]}
    pending = []
    for stage in ("workerChecks", "supervisorChecks"):
        for check in envelope["verificationPlan"][stage]:
            row = observed.get(check["id"])
            if row is None or row["status"] != "PASS":
                pending.append(dict(id=check["id"], stage=stage, covers=check["covers"],
                                    status=row["status"] if row else "NOT_RUN",
                                    missing=row is None))
    surfaces = {step["id"]: step.get("surface")
                for step in envelope["deliveryTarget"]["consumerJourney"]}
    journey = []
    for step in report["pendingJourney"]:
        row = report["journey"][step]
        journey.append(dict(id=step, expectedSurface=surfaces[step],
                            observedSurface=row.get("surface"), status=row["status"]))
    return dict(task=envelope["taskId"], targetCommit=report["targetCommit"],
                source=report["sourceChecksDigest"], worker=result["outcome"],
                target=report["targetEvidence"]["status"], globalVerdict=report["globalVerdict"],
                assessment=report["status"], pendingCriteria=report["pendingCriteria"],
                pendingChecks=pending, pendingJourney=journey,
                runtimeVerified=False, authorized=False)


def read(path):
    with Path(path).open("rb") as stream:
        data = stream.read(262145)
    if len(data) > 262144:
        raise ValueError("input too large")
    return json.loads(data)


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit("usage: outcome_gaps.py envelope.json result.json checks.json")
    try:
        summary = explain(*(read(path) for path in sys.argv[1:]))
    except (ValueError, KeyError, TypeError, OSError, AttributeError, RecursionError):
        sys.exit("Invalid or incompatible v2 evidence. Check original receipts locally.")
    print(json.dumps(summary, indent=2))
