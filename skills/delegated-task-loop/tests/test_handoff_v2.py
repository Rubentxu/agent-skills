import copy
import json
import sys
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from delegation_contract import validate,digest,assess_acceptance,project_acceptance

def fixture():
    e=json.loads((ROOT/"examples/envelope.json").read_text())
    repo=e["repositories"][0]["id"]
    ids=[c["id"] for c in e["criteria"]]
    e.update(schemaVersion=2,briefRevision=1,taskDigest="sha256:"+"a"*64,readinessRef="ready:1",
             effectivePolicies=[dict(id="P1",rule="No publish",sourceRef=e["policyRefs"][0],sourceDigest="a"*64)],
             verifiedFacts=[],liveResources=dict(status="reconciled",observedAt="2026-11-19T12:00:00Z",evidenceRef="inventory:1",resources=[]),
             verificationPlan=dict(ref="plan:1",digest="a"*64,workerChecks=[dict(id="test",repository=repo,argv=["test","target"],cwd=".",covers=[ids[0]])],
                                   supervisorChecks=[dict(id="audit",repository=repo,argv=["git","status"],cwd=".",covers=ids[1:])]),
             criterionOwners={ids[0]:"worker",**{x:"supervisor" for x in ids[1:]}},nonGoals=["full suite"],openQuestions=[],
             contingencies=dict(anchorMissing="ask-supervisor",newRisk="request-plan-amendment",backgroundWork="report-pending",ambiguity="ask-supervisor",stopWhen="worker criteria pass"),
             executionPolicy=dict(modelProfile="balanced",explorationBudgetMinutes=15,outputMode="compact",publication="forbidden",administrativeWork="delegated"))
    e["deliveryTarget"] = dict(scope="product-capability", targetRef="repo:target", authorityRef="task:contract", consumerJourney=[dict(id="public", statement="Use public entrypoint", checkId="audit")])
    return e
def result(e):
    r=json.loads((ROOT/"examples/result.json").read_text())
    r.update(schemaVersion=2,briefRevision=e["briefRevision"],briefDigest=digest(e),pendingOperations=[],contradictedFacts=[])
    for c in r["criteria"]:
        if e["criterionOwners"][c["id"]]=="supervisor": c.update(status="not-run",evidenceRefs=[])
    return r
def delta(e,changes):
    return {k:e[k] for k in ("schemaVersion","project","runId","attemptId","taskId")}|dict(kind="handoff-amendment",baseRevision=e["briefRevision"],baseDigest=digest(e),newRevision=e["briefRevision"]+1,reason="observed change",changes=changes)
class HandoffTests(unittest.TestCase):
    def test_worker_not_responsible_for_supervisor_criterion(self):
        e=fixture();self.assertEqual(validate("result",e,result(e))["status"],"STRUCTURE_VALID")
    def test_missing_context_and_coverage(self):
        e=fixture()
        for v in (e|{"openQuestions":["Which contract?"]},e|{"effectivePolicies":[]},e|{"verificationPlan":e["verificationPlan"]|{"workerChecks":[]}}):
            with self.assertRaises(ValueError):validate("envelope",v)
    def test_pending(self):
        e=fixture();r=result(e)|dict(outcome="PENDING",pendingOperations=["operation:1"],remaining=["waiting"])
        validate("result",e,r)
        with self.assertRaises(ValueError):validate("result",e,r|{"pendingOperations":[]})
    def test_delta_version_and_no_publish(self):
        e=fixture();d=delta(e,{"knowledgePackRef":"pack:new"})
        updated=validate("amendment",e,d)["envelope"];self.assertEqual(updated["briefRevision"],2)
        with self.assertRaises(ValueError):validate("result",updated,result(e))
        with self.assertRaises(ValueError):validate("amendment",updated,d)
        with self.assertRaises(ValueError):validate("amendment",e,delta(e,{"executionPolicy":e["executionPolicy"]|{"publication":"explicit-authority"}}))
    def test_receipt(self):
        e=fixture()
        r={k:e[k] for k in ("schemaVersion","project","runId","attemptId","taskId")}|dict(kind="handoff-receipt",briefRevision=1,briefDigest=digest(e),status="NEEDS_CONTEXT",firstAction=None,questions=["Which anchor?"])
        validate("receipt",e,r)
        with self.assertRaises(ValueError):validate("receipt",e,r|{"questions":[]})
    def test_duplicate_live_operation(self):
        e=fixture()
        item=dict(id="r1",kind="job",operationKey="op1",originAttempt="prev",state="running",identityRef="native:1",evidenceRef="obs:1",verifiedAt="2026-11-19T12:00:00Z",effects=["build"],adoption="observe-only",resultRef="test:1")
        e["liveResources"]["resources"]=[item,item|{"id":"r2"}]
        with self.assertRaises(ValueError):validate("envelope",e)

class DeliveryTests(unittest.TestCase):
    def observation(self, e, r):
        good = dict(status="PASS", evidenceRefs=["observation:checked"])
        return {k:e[k] for k in ("schemaVersion","project","runId","attemptId","taskId")} | dict(
            kind="acceptance-observation", briefRevision=e["briefRevision"], briefDigest=digest(e),
            taskDigest=e["taskDigest"], resultDigest=digest(r), reviewerRef="supervisor:review",
            targetRef=e["deliveryTarget"]["targetRef"], targetEvidence=good,
            criteria={c["id"]:good for c in e["criteria"]}, journey={"public":good})
    def test_public_journey_is_assigned_to_supervisor(self):
        e=fixture()
        for steps in ([], [dict(id="public",statement="consumer",checkId="test")]):
            with self.assertRaises(ValueError):
                validate("envelope", e | {"deliveryTarget":e["deliveryTarget"] | {"consumerJourney":steps}})
    def test_acceptance_checks_all_observations(self):
        e=fixture();r=result(e);o=self.observation(e,r)
        a=assess_acceptance(e,r,o)
        self.assertEqual(a["status"],"CANDIDATE_READY")
        self.assertFalse(a["authorized"]);self.assertFalse(a["runtimeVerified"])
        self.assertEqual(assess_acceptance(e,r,o | {"journey":{"public":{"status":"FAIL","evidenceRefs":["http:400"]}}})["status"],"FAIL")
        self.assertEqual(assess_acceptance(e,r,o | {"journey":{"public":{"status":"NOT_RUN","evidenceRefs":[]}}})["status"],"NOT_RUN")
        for change in ({"criteria":{}},{"journey":{}},{"resultDigest":"a"*64},{"targetRef":"other"}):
            with self.assertRaises(ValueError):assess_acceptance(e,r,o|change)
    def test_cannot_amend_delivery_scope_silently(self):
        e=fixture()
        with self.assertRaises(ValueError):
            validate("amendment",e,delta(e,{"deliveryTarget":e["deliveryTarget"]|{"scope":"internal","consumerJourney":[]}}))

    def integrated(self, e):
        repo=e["repositories"][0]["id"]
        pin="sha256:"+"c"*64
        e["deliveryTarget"]["integration"]={"repository":repo,"contractDigest":pin}
        r=result(e)
        target="d"*40
        good=dict(status="PASS",evidenceRefs=["ci:observation"])
        checks={k:e[k] for k in ("schemaVersion","project","runId","attemptId","taskId")} | dict(
            kind="acceptance-check-observations",briefRevision=e["briefRevision"],briefDigest=digest(e),resultDigest=digest(r),
            reviewerRef="supervisor:review",targetEvidence=good,
            integration=dict(contractDigest=pin,candidateCommit=r["revisions"][0]["headSha"],targetCommit=target,generation=2),
            checkResults=[dict(id=c["id"],repository=repo,revision=target,**good)
                          for stage in ("workerChecks","supervisorChecks") for c in e["verificationPlan"][stage]])
        return r, checks

    def test_project_acceptance_pins_integrated_observations(self):
        e = fixture()
        r, checks = self.integrated(e)
        target = checks["integration"]["targetCommit"]
        pin = e["deliveryTarget"]["integration"]["contractDigest"]
        assessment=project_acceptance(e,r,checks)
        self.assertEqual(assessment["status"],"CANDIDATE_READY")
        self.assertEqual(assessment["targetCommit"],target)
        self.assertEqual(assessment["contractDigest"],pin)
        self.assertEqual(project_acceptance(e,r,checks|{"checkResults":[]})["status"],"NOT_RUN")
        checks["checkResults"][0]["revision"]="e"*40
        with self.assertRaises(ValueError):project_acceptance(e,r,checks)

    def test_direct_and_projected_observations_need_the_requested_surface(self):
        e = fixture()
        e["deliveryTarget"]["consumerJourney"][0]["surface"] = "native"
        r, checks = self.integrated(e)
        direct = self.observation(e, r) | {"integration": checks["integration"]}
        direct["journey"]["public"] = direct["journey"]["public"].copy()
        for surface, expected in ((None, "NOT_RUN"), ("web", "NOT_RUN"), ("native", "CANDIDATE_READY")):
            with self.subTest(surface=surface):
                if surface:
                    direct["journey"]["public"]["surface"] = surface
                    checks["checkResults"][1]["surface"] = surface
                self.assertEqual(assess_acceptance(e, r, direct)["status"], expected)
                self.assertEqual(project_acceptance(e, r, checks)["status"], expected)

    def test_product_verdict_cannot_be_overridden_by_green_runner_or_hide_failure(self):
        e = fixture()
        r, checks = self.integrated(e)
        for verdict, expected in (("NOT_VERIFIED", "NOT_RUN"), ("PARTIAL", "NOT_RUN"),
                                  ("BLOCKED", "BLOCKED"), ("FAIL", "FAIL"), ("PASS_VERIFIED", "CANDIDATE_READY")):
            value = project_acceptance(e, r, checks | {"globalVerdict": verdict})
            self.assertEqual(value["status"], expected)
        checks["checkResults"][1]["status"] = "FAIL"
        self.assertEqual(project_acceptance(e, r, checks | {"globalVerdict":"PASS"})["status"], "FAIL")

    def test_conflicting_target_or_unknown_verdict_rejected(self):
        e = fixture()
        r, checks = self.integrated(e)
        for override in ({"targetRef":"unrelated"}, {"globalVerdict":"exit=0"},
                         {"targetEvidence":checks["targetEvidence"] | {"revision":"e"*40}}):
            with self.assertRaises(ValueError):
                project_acceptance(e, r, checks | override)

    def test_channel_receipts_and_resume_conditions_survive_partial_delivery(self):
        e=fixture()
        steps=e["deliveryTarget"]["consumerJourney"]
        steps[0]["surface"]="native"
        steps.append(dict(id="web",statement="Web entry",checkId="browser",surface="web"))
        plan=e["verificationPlan"]["supervisorChecks"]
        plan.append(plan[0]|{"id":"browser"})
        r,checks=self.integrated(e)
        checks["globalVerdict"]="PASS"
        checks["checkResults"][1].update(status="BLOCKED",resumeWhen="reservation released",evidenceRefs=["claim:ui"])
        checks["checkResults"][2].update(surface="web",evidenceRefs=["web:result"])
        a=project_acceptance(e,r,checks)
        self.assertEqual(a["status"],"BLOCKED")
        self.assertTrue(a["verdictConflict"])
        self.assertEqual(a["pendingCriteria"],["DOD-1"])
        self.assertEqual(a["pendingJourney"],["public"])
        self.assertEqual(a["journey"]["public"]["resumeWhen"],"reservation released")
        self.assertEqual(a["journey"]["web"]["evidenceRefs"],["web:result"])
        self.assertEqual(a["journey"]["web"]["revision"],checks["integration"]["targetCommit"])
        self.assertEqual(a["sourceChecksDigest"],digest(checks))
        self.assertEqual(a["deliveryTarget"],e["deliveryTarget"])
        checks["checkResults"][1].update(status="PASS",surface="web")
        a=project_acceptance(e,r,checks)
        self.assertEqual(a["surfaceMismatches"],["public"])
        self.assertEqual(a["status"],"NOT_RUN")
        self.assertEqual(a["pendingJourney"],["public"])
        self.assertEqual(a["pendingCriteria"],[])
        checks["checkResults"][1].update(surface="native")
        self.assertFalse(project_acceptance(e,r,checks)["verdictConflict"])

    def test_explicit_authority_and_step_check_must_match(self):
        e=fixture()
        r,checks=self.integrated(e)
        o=self.observation(e,r)|{"integration":checks["integration"]}
        with self.assertRaises(ValueError):project_acceptance(e,r,checks|{"authorityRef":"other"})
        with self.assertRaises(ValueError):assess_acceptance(e,r,o|{"authorityRef":"other"})
        with self.assertRaises(ValueError):assess_acceptance(e,r,o|{"journey":{"public":o["journey"]["public"]|{"checkId":"test"}}})

    def test_source_digest_preserves_receipts_hidden_by_failed_aggregate(self):
        e=fixture()
        plan=e["verificationPlan"]["workerChecks"]
        plan.append(plan[0]|{"id":"second"})
        r,checks=self.integrated(e)
        checks["checkResults"][1].update(status="FAIL",evidenceRefs=["run:failed"])
        first=project_acceptance(e,r,checks)
        self.assertEqual(first["sourceChecksDigest"],digest(checks))
        self.assertNotIn("checkResults",first)
        checks["checkResults"][0]["evidenceRefs"]=["run:changed"]
        second=project_acceptance(e,r,checks)
        self.assertEqual(second["status"],"FAIL")
        self.assertEqual(first["observationDigest"],second["observationDigest"])
        self.assertNotEqual(first["sourceChecksDigest"],second["sourceChecksDigest"])
        self.assertEqual(second["sourceChecksDigest"],digest(checks))
