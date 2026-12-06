import copy
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from supervision import project, flow_frontier
from affordances import route

I = {"runId": "r1", "attemptId": "a1", "taskId": "T1", "handle": "native1"}

def event(seq, kind, **kw):
    return {"seq": seq, "kind": kind, "identity": I, "ref": "event:" + str(seq), **kw}

def call(events=(), previous=None, acknowledged=()):
    return project({"schemaVersion": 1, "kind": "supervision-input", "identity": I,
                    "previous": previous, "events": list(events), "acknowledged": list(acknowledged)})

class SupervisionTests(unittest.TestCase):
    def test_routine_does_not_wake(self):
        r = call([event(i, "routine") for i in range(1, 65)])
        self.assertFalse(r["wakeRecommended"])
        self.assertEqual(r["signal"], "normal")
        self.assertLess(len(json.dumps(r["projection"])), 700)

    def test_repeat_coalesces(self):
        r = call([event(1, "error", fingerprint="f"), event(2, "error", fingerprint="f"),
                  event(3, "error", fingerprint="f")])
        self.assertEqual(r["newAlerts"], ["repeated-failure"])
        self.assertEqual(r["projection"]["pending"]["repeated-failure"]["seq"], 2)
        r = call([event(4, "error", fingerprint="f")], r["projection"])
        self.assertFalse(r["wakeRecommended"])
        self.assertEqual(r["signal"], "repeated-failure")
        self.assertEqual(r["projection"]["pending"]["repeated-failure"]["lastSeq"], 4)
        with self.assertRaises(ValueError):
            call([], r["projection"], [{"signal": "repeated-failure", "seq": 2}])

    def test_continuation_loop_detected_and_coalesced(self):
        r = call([event(1, "continuation-blocked", fingerprint="goal:blocked")])
        self.assertFalse(r["wakeRecommended"])
        e = event(2, "continuation-blocked", fingerprint="goal:blocked")
        r = call([e], r["projection"])
        self.assertEqual(r["signal"], "continuation-loop")
        self.assertEqual(r["newAlerts"], ["continuation-loop"])
        self.assertFalse(r["authorized"])
        retry = call([e], r["projection"])
        self.assertEqual(retry["processed"], 0)
        self.assertFalse(retry["wakeRecommended"])
        later = call([event(i, "continuation-blocked", fingerprint="goal:blocked")
                      for i in range(3, 10)], retry["projection"])
        self.assertFalse(later["wakeRecommended"])
        self.assertEqual(later["projection"]["continuation"]["count"], 2)
        self.assertEqual(later["projection"]["pending"]["continuation-loop"]["lastSeq"], 9)

    def test_continuation_progress_or_changed_blocker_resets(self):
        r = call([event(1, "continuation-blocked", fingerprint="A"),
                  event(2, "progress"),
                  event(3, "continuation-blocked", fingerprint="A"),
                  event(4, "continuation-blocked", fingerprint="B")])
        self.assertEqual(r["signal"], "normal")
        self.assertEqual(r["projection"]["continuation"]["count"], 1)
        self.assertEqual(call([event(5, "continuation-blocked", fingerprint="B")],
                              r["projection"])["signal"], "continuation-loop")

    def test_continuation_is_not_generic_error_or_healthy_wait(self):
        r = call([event(1, "continuation-blocked", fingerprint="A"),
                  event(2, "error", fingerprint="A"),
                  event(3, "operation-running"),
                  event(4, "pending")])
        self.assertEqual(r["signal"], "pending")
        self.assertEqual(r["projection"]["continuation"]["count"], 1)
        self.assertEqual(r["projection"]["failureCount"], 1)

    def test_continuation_router_yields_without_new_writer_or_cancel(self):
        state = json.loads((ROOT / "examples/ready.json").read_text()) | {
            "phase": "running", "ownership": "active", "signal": "continuation-loop",
            "goalMode": "drain-backlog", "capabilities": {"cancel": True, "steer": True, "fresh": True}}
        nav = route(state)
        self.assertEqual(nav["decision"], "CHECKPOINT")
        rels = {x["rel"] for x in nav["_links"]}
        self.assertIn("reconcile-continuation-authority", rels)
        self.assertIn("yield-or-await-authorized-intervention", rels)
        self.assertFalse(rels & {"interrupt-if-authorized", "steer", "delegate-after-preflight"})
        self.assertFalse(nav["authorized"])
        self.assertNotIn("replan-after-reconciliation",
                         {x["rel"] for x in route(state | {"budgetRemaining": 0})["_links"]})

    def test_continuation_authority_blocks_competing_launch(self):
        from affordances import continuation_status
        observation = {"controller": "delegated", "nativeGoal": "active",
                       "nativeCompatible": True, "competingContinuation": "inactive",
                       "evidenceRef": "host:observed"}
        state = json.loads((ROOT / "examples/ready.json").read_text())
        self.assertEqual(continuation_status(observation), "CONFLICT")
        for phase in ("ready", "interrupted"):
            nav = route(state | {"phase": phase, "ownership": "terminated" if phase == "interrupted" else "clear",
                                "continuationAuthority": observation})
            self.assertEqual(nav["decision"], "RECONCILE")
            self.assertIn("reconcile-continuation-authority", {x["rel"] for x in nav["_links"]})
            self.assertFalse(nav["authorized"])
        self.assertEqual(continuation_status(observation | {"nativeGoal": "unknown"}), "UNKNOWN")
        self.assertEqual(continuation_status(observation | {"nativeGoal": "inactive"}), "RESOLVED")
        self.assertEqual(continuation_status(observation | {"controller": "native-goal"}), "RESOLVED")
        self.assertEqual(continuation_status(observation | {"controller": "native-goal",
                                                           "nativeCompatible": False}), "CONFLICT")
        self.assertEqual(continuation_status(observation | {"nativeGoal": "inactive",
                                                           "competingContinuation": "active"}), "CONFLICT")
        with self.assertRaises(ValueError):
            continuation_status(observation | {"evidenceRef": ""})

    def test_ack_exposes_other_pending(self):
        s = call([event(1, "question"), event(2, "budget-exhausted")])["projection"]
        r = call([], s, [{"signal": "budget-exhausted", "seq": 2}])
        self.assertEqual(r["signal"], "question")
        self.assertTrue(r["wakeRecommended"])

    def test_fresh_hypothesis_resets(self):
        r = call([event(1, "error", fingerprint="f"), event(2, "new-hypothesis"),
                  event(3, "error", fingerprint="f")])
        self.assertEqual(r["signal"], "normal")

    def test_replay_and_gaps(self):
        e = event(1, "question")
        s = call([e])["projection"]
        self.assertEqual(call([e], s)["processed"], 0)
        with self.assertRaises(ValueError):
            call([event(1, "result")], s)
        with self.assertRaises(ValueError):
            call([event(3, "routine")], s)

    def test_foreign_attempt_rejected(self):
        e = event(1, "routine")
        e["identity"] = I | {"attemptId": "other"}
        with self.assertRaises(ValueError):
            call([e])

    def test_ack_is_versioned(self):
        s = call([event(1, "question")])["projection"]
        with self.assertRaises(ValueError):
            call([], s, [{"signal": "question", "seq": 2}])
        self.assertEqual(call([], s, [{"signal": "question", "seq": 1}])["signal"], "normal")
        r = call([event(2, "question")], s, [{"signal": "question", "seq": 1}])
        self.assertTrue(r["wakeRecommended"])

    def test_active_time_not_wall_clock(self):
        r = call([event(1, "active-without-progress", activeSeconds=1800, operation="healthy"),
                  event(2, "active-without-progress", activeSeconds=1800, operation="unknown")])
        self.assertFalse(r["wakeRecommended"])
        r = call([event(3, "active-without-progress", activeSeconds=1200, operation="none")], r["projection"])
        self.assertEqual(r["signal"], "stalled")

    def test_result_not_stop_authority(self):
        r = call([event(1, "terminal")])
        self.assertEqual(r["signal"], "result")
        self.assertFalse(r["runtimeVerified"])
        self.assertFalse(r["authorized"])

    def test_priority_and_router_budget(self):
        r = call([event(1, "question"), event(2, "budget-exhausted")])
        self.assertEqual(r["signal"], "budget-exhausted")
        s = json.loads((ROOT / "examples/ready.json").read_text()) | {
            "phase": "running", "ownership": "active", "signal": r["signal"], "capabilities": {"cancel": True}}
        nav = route(s)
        self.assertEqual(nav["decision"], "CHECKPOINT")
        self.assertIn("interrupt-if-authorized", {a["rel"] for a in nav["_links"]})
        self.assertNotIn("delegate-after-preflight", {a["rel"] for a in nav["_links"]})

    def test_goal_frontier_routes_only_scoped_changes_and_never_completes(self):
        def proposal(remaining=("A","B"), actions=None, digest="b"*64):
            return {"kind":"multi-agent-proposal-v1","status":"PROPOSAL_ONLY",
                    "flow":{"authority":"PROPOSAL_ONLY","authorityRevision":"a"*40,
                            "goalDigest":"c"*64,"frontierDigest":digest,
                            "goalTaskIds":["A","B"],"remaining":list(remaining),
                            "deferredFinalTasks":[],
                            "actions":actions if actions is not None else [
                                {"taskId":"A","action":"ADOPT_OPERATION","authority":"PROPOSAL_ONLY"},
                                {"taskId":"B","action":"IMPLEMENT","authority":"PROPOSAL_ONLY"}]}}
        req={"schemaVersion":1,"kind":"flow-frontier-input","snapshotRevision":"a"*40,
             "proposal":proposal(),"proposalRef":"host:plan","previousHandled":None}
        first=flow_frontier(req)
        self.assertEqual(first["decision"],"ROUTE_ACTIONS")
        self.assertEqual([x["taskId"] for x in first["actions"]],["A","B"])
        self.assertFalse(first["authorized"])
        handled={"goalDigest":first["goalDigest"],"frontierDigest":first["frontierDigest"],"checkpointRef":"host:reconciled"}
        self.assertEqual(flow_frontier(req|{"previousHandled":handled})["actions"],[])
        completed=flow_frontier(req|{"previousHandled":handled,"proposal":proposal((),[],digest="d"*64)})
        self.assertEqual(completed["decision"],"RECONCILE_GOAL")
        self.assertFalse(completed["authorized"])
        with self.assertRaises(ValueError):
            flow_frontier(req|{"snapshotRevision":"e"*40})
        with self.assertRaises(ValueError):
            flow_frontier(req|{"proposal":proposal(("outside",),[])})

    def test_goal_wait_and_deferred_guard(self):
        flow={"authority":"PROPOSAL_ONLY","authorityRevision":"a"*40,"goalDigest":"b"*64,
              "frontierDigest":"c"*64,"goalTaskIds":["A"],"remaining":["A"],
              "deferredFinalTasks":["A"],"actions":[{"taskId":"A","action":"AWAIT_CONDITION",
                                                    "authority":"PROPOSAL_ONLY"}]}
        req={"schemaVersion":1,"kind":"flow-frontier-input","snapshotRevision":"a"*40,
             "proposal":{"kind":"multi-agent-proposal-v1","status":"PROPOSAL_ONLY","flow":flow},
             "proposalRef":"host:plan","previousHandled":None}
        self.assertEqual(flow_frontier(req)["decision"],"AWAIT_OBSERVED_CONDITIONS")
        flow["actions"][0].update(action="INVESTIGATE_BLOCKER",reason="CYCLIC_DEPENDENCY_REGION")
        self.assertEqual(flow_frontier(req)["decision"],"ROUTE_ACTIONS")
        flow["actions"][0]["action"]="IMPLEMENT"
        with self.assertRaises(ValueError):
            flow_frontier(req)

    def test_cli_example(self):
        p = subprocess.run([sys.executable, str(ROOT / "scripts/supervision.py")],
                           input=(ROOT / "examples/supervision.json").read_text(), text=True, capture_output=True)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(json.loads(p.stdout)["signal"], "normal")

if __name__ == "__main__":
    unittest.main()
