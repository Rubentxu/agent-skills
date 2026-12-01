import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from pilot import manifest, workflow_manifest, flow_manifest, flow_observation, FLOW_CONTROLS
from evaluate_runs import compare,template
class PilotTests(unittest.TestCase):
    def test_planned_runs_not_observed(self):
        p=manifest();r=compare(p,template(p))
        self.assertEqual(r["status"],"not-evaluated")
        self.assertEqual(r["plannedCases"],3)
        self.assertEqual(r["plannedRuns"],48)
        self.assertEqual(r["unrecordedRuns"],48)
        self.assertEqual(r["observedRuns"],0)
        self.assertIn("delegated-task-loop-before",r["aggregate"])
    def test_rotated_variant_order(self):
        p=manifest()
        orders=[x["order"] for x in p["pairs"] if x["case"]==p["cases"][0]["id"]]
        self.assertEqual({x[0] for x in orders},set(p["variants"]))
    def test_missing_pair_is_reported(self):
        p=manifest();r=compare(p,template(p))
        self.assertEqual(len(r["excluded"]),36)

    def test_workflow_comparison_pins_and_balances_order_without_fake_runs(self):
        before, after = "a"*40, "b"*40
        p=workflow_manifest(before,after,4)
        self.assertEqual(p["candidate"],"workflow-after@"+after)
        self.assertEqual(len(p["pairs"]),12)
        self.assertEqual(sum(r["order"][0]==p["candidate"] for r in p["pairs"]),6)
        result=compare(p,template(p))
        self.assertEqual(result["plannedRuns"],24)
        self.assertEqual(result["observedRuns"],0)
        self.assertEqual(result["status"],"not-evaluated")
        for args in ((before,before,2),("main",after,2),(before,after,3)):
            with self.assertRaises(ValueError):workflow_manifest(*args)


    def test_native_flow_plan_and_receipt_do_not_invent_trials(self):
        workload=dict(schemaVersion=1,kind="flow-pilot-workload",id="case",objective="deliver",
                      homeRepository="p/home",homeRevision="a"*40,productRevisions={"p/code":"b"*40},
                      tasks=[{"id":tid,"contractDigest":"sha256:"+"c"*64} for tid in ("A","R")],
                      finalTaskIds=["R"],scenarioRefs={k:"host:"+k for k in FLOW_CONTROLS[:-1]},
                      oracleRef="host:oracle",oracleDigest="d"*64)
        p=flow_manifest(workload,"e"*40,"f"*40,2)
        self.assertEqual(compare(p,template(p))["observedRuns"],0)
        self.assertEqual(len(p["pairs"]),2)
        host=dict(schemaVersion=1,kind="delegation-host-observations",host="native",version="v",
                  sessionRef="host:session",cases=[])
        trial=dict(case="case",pair="r1",variant=p["candidate"],runId="run",
                   workloadDigest=p["cases"][0]["workloadDigest"],environmentDigest="9"*64,
                   status="not-run",metrics={},acceptance="unknown",reviewerRef=None,evidenceRefs=[])
        receipt=dict(schemaVersion=1,kind="flow-pilot-receipt",receiptRef="host:receipt",
                     trial=trial,hostObservations=host,controls={},taskResults={})
        self.assertEqual(flow_observation(p,workload,receipt)["status"],"NOT_RUN")
        trial.update(status="completed",metrics={"acceptedTasks":2},acceptance="pass",
                     reviewerRef="host:review",evidenceRefs=["host:receipt"])
        with self.assertRaises(ValueError):flow_observation(p,workload,receipt)
        host["cases"]=[{"id":k,"status":"PASS","evidenceRefs":["host:"+k]} for k in
                       ("fresh-context","nonblocking-launch","native-notification","isolated-writer")]
        ok=lambda:{"status":"PASS","evidenceRefs":["host:primary"]}
        receipt["controls"]={k:ok() for k in FLOW_CONTROLS}
        receipt["taskResults"]={k:ok() for k in ("A","R")}
        result=flow_observation(p,workload,receipt)
        self.assertFalse(result["runtimeVerified"])
        receipt["controls"]["shared-resource-exclusion"]={"status":"NOT_RUN","evidenceRefs":[]}
        with self.assertRaises(ValueError):flow_observation(p,workload,receipt)
