"""Focused contract cases for the pure adaptive advisor."""
import copy
import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("budget_governor", ROOT / "scripts/budget_governor.py")
governor = importlib.util.module_from_spec(spec)
spec.loader.exec_module(governor)


class BudgetGovernorTests(unittest.TestCase):
    def setUp(self):
        self.payload = json.loads((ROOT / "examples/adaptive-delivery.json").read_text())

    def check(self, i=0):
        return self.payload["observation"]["checks"][i]

    def observe(self, **kw):
        self.payload["observation"].update(kw)

    def test_partial_delivery_reserves_distribution(self):
        r = governor.evaluate(self.payload)
        self.assertEqual(r["action"], "RECONCILE_DESTINATION")
        self.assertEqual(r["deferCandidates"], ["review"])
        self.assertEqual(r["validationRemainingMs"], 120000)
        self.assertFalse(r["authorized"])
        self.assertFalse(r["optimization"]["blocking"])

    def test_missing_required_cannot_publish(self):
        self.check().update(status="PENDING", remainingMs=300000, evidenceRef=None)
        r = governor.evaluate(self.payload)
        self.assertEqual(r["action"], "OFFER_FALLBACK")
        self.assertEqual(r["missingGuarantees"], ["consumer"])

    def test_optional_cancellation_waits_for_terminal(self):
        self.check(1).update(status="RUNNING", operationRef="run1")
        self.assertEqual(governor.evaluate(self.payload)["action"], "CANCEL_CHECKS")
        self.check(1).update(status="CANCEL_REQUESTED")
        self.assertEqual(governor.evaluate(self.payload)["action"], "RECONCILE_OPERATION")
        self.check(1).update(status="CANCELLED", evidenceRef="terminal1")
        self.assertEqual(governor.evaluate(self.payload)["action"], "RECONCILE_DESTINATION")

    def test_optional_failure_not_waived(self):
        self.check(1).update(status="FAIL", evidenceRef="red")
        self.assertEqual(governor.evaluate(self.payload)["action"], "TRIAGE_FAILURE")

    def test_unready_or_unknown_cost(self):
        self.observe(preflight="BLOCKED")
        self.assertEqual(governor.evaluate(self.payload)["action"], "OFFER_FALLBACK")
        self.observe(preflight="READY", deliveryRemainingMs=None)
        self.assertEqual(governor.evaluate(self.payload)["action"], "REQUEST_DECISION")

    def test_profile_and_approval_policy(self):
        self.observe(pressure="HEALTHY", elapsedMs=0)
        self.payload["policy"]["profile"] = "V1"
        self.assertEqual(governor.evaluate(self.payload)["action"], "RECONCILE_DESTINATION")
        self.payload["policy"]["profile"] = "V2"
        self.assertEqual(governor.evaluate(self.payload)["checkIds"], ["review"])
        self.payload["policy"]["overrun"] = "ask"
        self.observe(elapsedMs=550000)
        self.assertEqual(governor.evaluate(self.payload)["action"], "REQUEST_DECISION")

    def test_mandatory_and_stale_fail_closed(self):
        bad = copy.deepcopy(self.payload)
        bad["plan"]["checks"][0]["class"] = "ASSURANCE"
        with self.assertRaises(ValueError):
            governor.evaluate(bad)
        self.observe(planDigest="other")
        with self.assertRaises(ValueError):
            governor.evaluate(self.payload)

    def test_unknown_operation_and_hard_limit(self):
        self.check().update(status="UNKNOWN", operationRef="run2")
        self.assertEqual(governor.evaluate(self.payload)["action"], "RECONCILE_OPERATION")
        self.check().update(status="RUNNING", cancelSafe=True)
        self.observe(elapsedMs=600000)
        self.assertEqual(governor.evaluate(self.payload)["action"], "CANCEL_CHECKS")

    def test_admission_requires_observed_capacity(self):
        self.check().update(status="PENDING", remainingMs=1000, evidenceRef=None,
                            resourceReady=None)
        self.observe(pressure="HEALTHY", elapsedMs=0)
        self.assertEqual(governor.evaluate(self.payload)["action"], "OFFER_FALLBACK")
        self.check()["resourceReady"] = True
        self.assertEqual(governor.evaluate(self.payload)["checkIds"], ["smoke"])

    def test_required_dependency_is_not_optional(self):
        self.payload["plan"]["checks"][0]["dependsOn"] = ["review"]
        with self.assertRaises(ValueError):
            governor.evaluate(self.payload)

    def test_no_automatic_optimization_if_disabled(self):
        self.payload["policy"]["optimization"] = "disabled"
        self.assertIsNone(governor.evaluate(self.payload)["optimization"])


if __name__ == "__main__":
    unittest.main()
