from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from pilot_summary import summarize


def row(ref, v, d, **changes):
    return {"runRef": ref, "evidenceRef": "receipt:" + ref, "comparableKey": "same", "guaranteeDigest": "a" * 64,
            "pressure": "HEALTHY", "validationMs": v, "deliveryMs": d, "delivered": True,
            "requiredSatisfied": True, "escapedDefects": None, **changes}


def packet(a, b):
    return {"schemaVersion": 1, "validationBudgetMs": 100, "deliveryBudgetMs": 200,
            "guaranteeDigest": "a" * 64, "baseline": a, "candidate": b}


class PilotTests(unittest.TestCase):
    def test_comparable_delta_and_pressure(self):
        r = summarize(packet([row("a", 100, 200)], [row("b", 50, 100), row("c", 250, 300, pressure="SATURATED")]))
        self.assertEqual(r["comparisons"][0]["observedMedianDeliveryDeltaMs"], -100)
        self.assertEqual(r["cohorts"]["candidate"]["resourceAffected"], 1)
        self.assertEqual(r["cohorts"]["candidate"]["withinBudget"], 1)
        self.assertTrue(r["comparisons"][0]["sampleLimitation"])
        self.assertEqual(r["cohorts"]["candidate"]["unknownEscapes"], 2)

    def test_failure_not_speed_success(self):
        r = summarize(packet([row("a", 100, 200)], [row("b", 1, 2, requiredSatisfied=False)]))
        self.assertEqual(r["status"], "INSUFFICIENT_COMPARABLE_OBSERVATIONS")
        self.assertEqual(r["cohorts"]["candidate"]["deliveredWithGuarantees"], 0)

    def test_changed_guarantee_or_duplicate_rejected(self):
        for b in (row("a", 50, 100), row("b", 50, 100, guaranteeDigest="b" * 64)):
            with self.assertRaises(ValueError):
                summarize(packet([row("a", 100, 200)], [b]))


if __name__ == '__main__':
    unittest.main()
