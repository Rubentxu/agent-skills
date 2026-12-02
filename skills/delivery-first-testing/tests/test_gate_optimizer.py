import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from gate_optimizer import analyze


def packet(runs, mode="suggest"):
    return {"schemaVersion": 1, "project": "p", "gateRef": "gate", "profile": "V2",
            "destination": "release", "budgetMs": 1000, "mode": mode,
            "comparableKey": "same", "runs": runs}


def sample(ref, pressure="HEALTHY", checks=None):
    return {"runRef": ref, "comparableKey": "same", "pressure": pressure, "elapsedMs": 2000,
            "complete": True, "checks": checks or [], "latePrerequisiteRefs": []}


def check(cid):
    return {"id": cid, "status": "PASS", "optional": True, "elapsedMs": 100,
            "evidenceRef": "receipt:" + cid, "fingerprint": "same-complete-proof",
            "setupFingerprint": None}


class OptimizerTests(unittest.TestCase):
    def test_isolated_pressure_does_not_create_debt(self):
        r = analyze(packet([sample("one", "SATURATED")], "auto-optional"))
        self.assertIsNone(r["proposal"])
        self.assertEqual(len(r["resourcePressureRuns"]), 1)

    def test_comparable_overrun_opt_in(self):
        r = analyze(packet([sample("one"), sample("two")], "suggest"))
        self.assertFalse(r["proposal"]["creationCandidate"])
        self.assertFalse(r["proposal"]["blocking"])
        self.assertIsNone(r["p95Ms"])

    def test_duplicate_cost_not_wall_time_or_permission(self):
        p = packet([sample("one", checks=[check("a"), check("b")])], "auto-optional")
        r = analyze(p)
        self.assertEqual(r["opportunities"][0]["duplicateExecutionMs"], 100)
        self.assertTrue(r["proposal"]["requiresHostCorroboration"])
        self.assertFalse(r["authorized"])
        p["mode"] = "disabled"
        self.assertIsNone(analyze(p)["proposal"])


if __name__ == "__main__":
    unittest.main()
