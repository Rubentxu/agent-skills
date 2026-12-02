from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from fabric_budget import watch


class FabricTests(unittest.TestCase):
    def scenario(self, mode):
        clock = [1000]
        packet = {"governor": {"policy": {"validationBudgetMs": 3000, "deliveryBudgetMs": 4000, "deliveryReserveMs": 500},
                   "observation": {"elapsedMs": 0, "deliveryRemainingMs": 200,
                                   "checks": [{"id": "c", "status": "RUNNING", "remainingMs": 200,
                                               "operationRef": "fabric:r1", "cancelSafe": True}]}},
                  "checkId": "c", "runId": "r1", "authorityRef": "test", "exclusiveRunControl": True,
                  "clock": {"startedMs": 1000}, "cleanupMs": 300, "runDeadlineMs": 4000}
        calls, states = [], []
        def rpc(method, req, deadline):
            calls.append(method)
            if method == "CancelRun":
                self.assertEqual(states[-1]["action"], "CANCEL_REQUESTED")
                if mode == "lost-reply":
                    raise TimeoutError()
                return {"acceptedRunId": "r1"}
            phase = {"running": {}}
            if mode == "lost-run":
                phase = {"lost": {}}
            elif mode == "terminal" and calls.count("GetRun") == 3:
                phase = {"terminal": {"outcome": {"interrupted": {}}}}
            return {"run": {"runId": "r1", "state": phase}}
        def wait(seconds):
            clock[0] += max(1, int(seconds * 1000))
        result = watch(packet, rpc, lambda _: {"action": "CANCEL_CHECKS", "checkIds": ["c"]},
                       states.append, clock=lambda: clock[0], wait=wait)
        return result, calls, states

    def test_acceptance_is_not_terminal(self):
        r, calls, states = self.scenario("terminal")
        self.assertEqual(r["action"], "TERMINAL_OBSERVED")
        self.assertEqual(calls.count("CancelRun"), 1)
        self.assertEqual(states[1]["action"], "CANCEL_ACCEPTED")
        self.assertTrue(r["keepReservation"])

    def test_lost_reply_is_uncertain(self):
        r, calls, _ = self.scenario("lost-reply")
        self.assertEqual(r["action"], "RECONCILE_OPERATION")
        self.assertTrue(r["cancelRequested"])
        self.assertFalse(r["cancelAccepted"])
        self.assertEqual(calls.count("CancelRun"), 1)

    def test_lost_run_never_claimed_terminal(self):
        r, calls, _ = self.scenario("lost-run")
        self.assertEqual(r["action"], "RECONCILE_OPERATION")
        self.assertNotIn("CancelRun", calls)

    def test_accepted_without_terminal_preserves_reservation(self):
        r, calls, _ = self.scenario("never-terminal")
        self.assertEqual(r["action"], "RECONCILE_OPERATION")
        self.assertTrue(r["cancelAccepted"])
        self.assertTrue(r["keepReservation"])
        self.assertEqual(calls.count("CancelRun"), 1)


if __name__ == '__main__':
    unittest.main()
