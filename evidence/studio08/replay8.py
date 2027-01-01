"""Supervisor dry run. Test envelopes isolate the effect of each observation."""
import sys
from collections import Counter
from pathlib import Path

import pilot8

skills = Path(__file__).resolve().parents[2] / "skills"
for folder in ("evolution-review/scripts", "delegated-task-loop/tests", "backlog-agile-workflow/tests"):
    sys.path.insert(0, str(skills / folder))
from check_review import compare_scope
from test_handoff_v2 import fixture, result, digest, project_acceptance
from test_board_crud import state, board


def replay(row, channel="native-studio", verdict=None):
    brief = fixture()
    repo = brief["repositories"][0]["id"]
    target = brief["deliveryTarget"]
    target["consumerJourney"][0]["surface"] = "native-studio"
    pin = brief["taskDigest"]
    target["integration"] = dict(repository=repo, contractDigest=pin)
    worker = result(brief)
    revision = "3a99883eeb9689b5cfd5daf55d6c742bf05c1337"
    checks = {k: brief[k] for k in ("schemaVersion", "project", "runId", "attemptId", "taskId")}
    checks.update(kind="acceptance-check-observations", briefRevision=brief["briefRevision"],
                  briefDigest=digest(brief), resultDigest=digest(worker), reviewerRef="pilot:studio",
                  targetEvidence=dict(status="PASS", evidenceRefs=["pilot:controlled-target"]),
                  integration=dict(contractDigest=pin, candidateCommit=worker["revisions"][0]["headSha"],
                                   targetCommit=revision, generation=1),
                  checkResults=[dict(id="test", repository=repo, revision=revision,
                                     status="PASS", evidenceRefs=["pilot:controlled-check"]),
                                dict(id="audit", repository=repo, revision=revision, surface=channel, **row)])
    if verdict is not None:
        checks["globalVerdict"] = verdict
    assessment = project_acceptance(brief, worker, checks)
    # Assume even the checkboxes are complete to isolate the technical guard.
    request = state(deliveryAssessment=assessment)
    request["task"].update(id=brief["taskId"], acceptanceCriteriaCount=1, acceptanceCriteriaCompleted=1)
    return assessment["status"], board.plan(request)["decision"]


def main(repo, criteria, matrix):
    scope = compare_scope(*pilot8.read_scope(repo, criteria))
    counts = Counter(item["status"] for item in scope.values())
    print(counts)
    if counts != {"MATCH": 105, "MISSING": 28}:
        raise ValueError("Reassess the proposed and effective scopes")
    ui = pilot8.gui(matrix)
    d04 = pilot8.closures(repo)["d04"]
    good = ui["UI-S09"]
    cases = [
        ("UI-S09", replay(good), ("CANDIDATE_READY", "PROPOSE_ONLY")),
        ("UI-C02", replay(ui["UI-C02"]), ("FAIL", "BLOCKED")),
        ("web substitution", replay(good, "web"), ("NOT_RUN", "INSPECT_MORE")),
        ("D04 verdict on green checks", replay(good, verdict=d04["globalVerdict"]), ("NOT_RUN", "INSPECT_MORE")),
    ]
    for name, actual, expected in cases:
        print(name, *actual)
        if actual != expected:
            raise ValueError((name, actual, expected))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
