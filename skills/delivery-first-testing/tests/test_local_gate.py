import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from execution_preflight import probe
from local_gate import now_ms, run
from adaptive_local import boot_id, execute, digest


def command(code, *, timeout=2000, oracle=None):
    return {"argv": [sys.executable, "-c", code], "cwd": ".", "timeoutMs": timeout,
            "oracle": oracle or {"kind": "exit-code"}, "prerequisites": {}}


class LocalGateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.root = self.base / "project"
        self.root.mkdir()

    def launch(self, spec):
        return run(self.root, spec, self.base / "run", now_ms() + 2500, 200)

    def test_deadline_cancels_owned_process(self):
        result = self.launch(command("import time; time.sleep(20)", timeout=450))
        self.assertEqual(result["status"], "CANCELLED")
        self.assertLess(result["elapsedMs"], 1500)
        self.assertFalse(result["runtimeVerified"])
        self.assertEqual(json.loads((self.base / "run/receipt.json").read_text())["status"], "CANCELLED")

    def test_empty_report_not_pass(self):
        oracle = {"kind": "junit", "path": "test.xml", "minExecuted": 1}
        r = self.launch(command("open('test.xml','w').write('<testsuite/>')", oracle=oracle))
        self.assertEqual(r["status"], "BLOCKED")

    def test_nonzero_not_optional_green(self):
        self.assertEqual(self.launch(command("raise SystemExit(4)"))["status"], "FAIL")

    def test_declared_prerequisites_no_secret_values(self):
        result = probe(self.root, {"env": ["TOKEN", "MISSING"],
                                  "files": [{"path": "lock", "kind": "file"}]},
                       now_ms() + 1000, environ={"TOKEN": "secret-value"})
        self.assertEqual(result["status"], "BLOCKED")
        self.assertNotIn("secret-value", json.dumps(result))

    def test_real_slice_keeps_required_receipt_after_optional_timeout(self):
        # Use the actual governor from the installed skill, not a second scheduler.
        from budget_governor import evaluate
        profile = {"approvalRef": "test", "scopeDigest": "scope", "profile": "V2",
                   "destination": "release", "validationBudgetMs": 2200,
                   "deliveryBudgetMs": 3000, "deliveryReserveMs": 500,
                   "overrun": "deliver", "optimization": "suggest", "fallbackDestinations": []}
        checks = [{"id": "smoke", "class": "REQUIRED", "covers": ["consumer"], "minProfile": "V1", "priority": 2},
                  {"id": "review", "class": "ASSURANCE", "covers": [], "minProfile": "V2", "priority": 1}]
        observed = [{"id": c["id"], "status": "PENDING", "remainingMs": 500, "estimateRef": "test",
                     "evidenceRef": None, "operationRef": None, "cancelSafe": True, "resourceReady": True}
                    for c in checks]
        packet = {"governor": {"schemaVersion": 1, "policy": profile,
                    "plan": {"scopeDigest": "scope", "planDigest": "plan", "project": "p", "gateRef": "gate",
                             "requiredGuarantees": ["consumer"], "mandatoryCheckIds": ["smoke"], "checks": checks},
                    "observation": {"scopeDigest": "scope", "planDigest": "plan", "elapsedMs": 0,
                                    "preflight": "READY", "preflightRef": "host", "pressure": "HEALTHY",
                                    "resourceRef": "host", "deliveryRemainingMs": 400, "deliveryResourceReady": True,
                                    "checks": observed}},
                  "root": str(self.root), "clock": {"bootId": boot_id(), "startedMs": now_ms()},
                  "commands": {"smoke": command("print('ok')"),
                               "review": command("import time; time.sleep(20)", timeout=450)},
                  "prerequisites": {}, "preflightBudgetMs": 100, "cleanupMs": 200,
                  "resourceThresholds": None}
        result = execute(packet, self.base / "slice", digest(packet), advisor=evaluate)
        self.assertEqual(result["decision"]["action"], "RECONCILE_DESTINATION")
        self.assertEqual([x["status"] for x in result["observation"]["checks"]], ["PASS", "CANCELLED"])
        self.assertFalse(result["authorized"])
        self.assertEqual(len(result["receipts"]), 2)


if __name__ == "__main__":
    unittest.main()
