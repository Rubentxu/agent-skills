import unittest
import test_handoff_v2 as base
from outcome_gaps import explain


class GapTests(unittest.TestCase):
    def setUp(self):
        self.e = base.fixture()
        self.e["deliveryTarget"]["consumerJourney"][0]["surface"] = "native"
        self.r, self.c = base.DeliveryTests().integrated(self.e)
        self.rows = self.c["checkResults"]
        self.rows[-1]["surface"] = "native"

    def report(self):
        return explain(self.e, self.r, self.c)

    def test_candidate_is_not_approval(self):
        report = self.report()
        self.assertEqual(report["assessment"], "CANDIDATE_READY")
        self.assertFalse(report["authorized"] or report["runtimeVerified"])
        self.assertNotIn("ci:observation", str(report))

    def test_missing(self):
        self.rows.clear()
        report = self.report()
        self.assertEqual(len(report["pendingChecks"]), 2)
        self.assertTrue(all(x["missing"] for x in report["pendingChecks"]))
        self.assertEqual(report["assessment"], "NOT_RUN")

    def test_wrong_surface(self):
        self.rows[-1]["surface"] = "web"
        gap = self.report()["pendingJourney"][0]
        self.assertEqual((gap["expectedSurface"], gap["observedSurface"]), ("native", "web"))

    def test_stale(self):
        self.rows[0]["revision"] = "e"*40
        with self.assertRaises(ValueError):
            self.report()

    def test_conflicting_product_verdict(self):
        self.c["globalVerdict"] = "FAIL"
        self.assertEqual(self.report()["assessment"], "FAIL")

    def test_destination(self):
        self.c["targetEvidence"] = dict(status="BLOCKED", evidenceRefs=["ci:target"])
        self.assertEqual(self.report()["target"], "BLOCKED")
        self.assertEqual(self.report()["pendingChecks"], [])

    def test_mixed(self):
        self.rows[0]["status"] = "BLOCKED"
        self.rows[1]["status"] = "FAIL"
        self.assertEqual([x["status"] for x in self.report()["pendingChecks"]], ["BLOCKED", "FAIL"])
