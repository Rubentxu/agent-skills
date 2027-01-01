import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from evidence_delta import project
from verification_plan import digest


def packet():
    tree, env = "a" * 64, "b" * 64
    source_check = {"id": "smoke", "argv": ["test"], "cwd": ".", "covers": ["consumer"],
                    "mandatory": True, "independent": False, "stage": "worker"}
    source = {"kind": "verification-plan", "status": "PLANNED", "repository": "p",
              "scope": "bounded", "checks": [source_check]}
    receipt = {"id": "smoke", "treeDigest": tree, "environmentDigest": env, "outcome": "PASS",
               "runnerRef": "run1", "executed": 1, "failed": 0, "skipped": 0, "role": "worker"}
    obs = {"schemaVersion": 1, "kind": "verification-observations", "planDigest": digest(source),
           "treeDigest": tree, "environmentDigest": env, "receipts": [receipt]}
    spec = {"argv": ["test"], "cwd": ".", "oracle": {"kind": "exit-code"}}
    governor = {"schemaVersion": 1, "policy": {"approvalRef": "operator", "scopeDigest": "scope",
                 "profile": "V1", "destination": "release", "validationBudgetMs": 5000,
                 "deliveryBudgetMs": 10000, "deliveryReserveMs": 2000, "overrun": "deliver",
                 "optimization": "suggest", "fallbackDestinations": []},
                "plan": {"scopeDigest": "scope", "planDigest": "plan", "project": "p", "gateRef": "gate",
                         "requiredGuarantees": ["consumer"], "mandatoryCheckIds": ["smoke"],
                         "checks": [{"id": "smoke", "class": "REQUIRED", "covers": ["consumer"],
                                     "minProfile": "V1", "priority": 1}]},
                "observation": {"scopeDigest": "scope", "planDigest": "plan", "elapsedMs": 100,
                                "preflight": "READY", "preflightRef": "preflight", "pressure": "HEALTHY",
                                "resourceRef": "host", "deliveryRemainingMs": 1000, "deliveryResourceReady": True,
                                "checks": [{"id": "smoke", "status": "PENDING", "remainingMs": 200,
                                            "estimateRef": "history", "evidenceRef": None, "operationRef": None,
                                            "cancelSafe": True, "resourceReady": True}]}}
    return {"verificationPlan": source, "observations": obs, "governor": governor, "commands": {"smoke": spec},
            "confirmed": [{"id": "smoke", "runnerRef": "run1", "verificationRef": "host-proof",
                           "scopeDigest": "scope", "planDigest": "plan", "checkDigest": digest(source_check),
                           "commandDigest": digest(spec), "treeDigest": tree, "environmentDigest": env}]}


class EvidenceTests(unittest.TestCase):
    def test_confirmed_receipt_avoids_rerun(self):
        r = project(packet())
        self.assertEqual(r["decision"]["action"], "RECONCILE_DESTINATION")
        self.assertEqual(r["reused"][0]["runnerRef"], "run1")
        self.assertFalse(r["authorized"])

    def test_unconfirmed_or_stale_is_not_pass(self):
        p = packet()
        p["confirmed"] = []
        self.assertEqual(project(p)["decision"]["action"], "RUN_CHECK")
        p = packet()
        p["observations"]["receipts"][0]["treeDigest"] = "c" * 64
        with self.assertRaises(ValueError):
            project(p)

    def test_destination_matches_governor(self):
        p = packet()
        source = p["verificationPlan"]
        source["destination"] = "release"
        p["observations"]["planDigest"] = digest(source)
        self.assertEqual(len(project(p)["reused"]), 1)
        p["governor"]["policy"]["destination"] = "merge"
        with self.assertRaisesRegex(ValueError, "different destination"):
            project(p)

    def test_scope_proof_cannot_waive_new_mandatory_target(self):
        p = packet()
        source, obs = p["verificationPlan"], p["observations"]
        check = source["checks"][0]
        check["mandatory"] = False
        obs["planDigest"] = digest(source)
        p["confirmed"][0]["checkDigest"] = digest(check)
        obs["receipts"][0]["treeDigest"] = "c"*64
        obs["scopeProofs"] = [dict(id="smoke", checkDigest=digest(check),
            fromTreeDigest="c"*64, toTreeDigest=obs["treeDigest"], complete=True,
            previousDependencyDigest="d"*64, currentDependencyDigest="d"*64,
            proofRef="host:impact")]
        with self.assertRaisesRegex(ValueError, "mandatory target"):
            project(p)
        p["governor"]["plan"]["mandatoryCheckIds"] = []
        self.assertEqual(len(project(p)["reused"]), 1)

    def test_original_failure_requires_triage(self):
        p = packet()
        p["confirmed"] = []
        p["observations"]["receipts"][0]["outcome"] = "FAIL"
        self.assertEqual(project(p)["action"], "TRIAGE_SOURCE")


if __name__ == "__main__":
    unittest.main()
