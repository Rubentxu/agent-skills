import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from pilot import manifest, workflow_manifest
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
