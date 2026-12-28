import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from affordances import route

def state(**kw):
    s = json.loads((ROOT / "examples/ready.json").read_text())
    return s | kw

def rels(result):
    return {v["rel"] for v in result["_links"]}

class RouterTests(unittest.TestCase):
    def test_prevention_follows_implementer_without_new_dispatch(self):
        for prepared in ("unknown", "prepared"):
            s = self.minimal_state(preflight=prepared)
            old = route(s)
            new = route(s | {"availableSkills": s["availableSkills"] + ["software-implementation"]})
            guidance = new["_links"][0].pop("implementationGuidance")
            self.assertEqual(guidance["when"], "before-code-edit")
            self.assertEqual(guidance["purpose"], "preventive-review")
            self.assertEqual(new, old)
            blocked = route(s | {"availableSkills": s["availableSkills"] + ["software-implementation"],
                                 "resourceState": "unknown"})
            self.assertTrue(all("implementationGuidance" not in a for a in blocked["_links"]))


    def minimal_state(self, **changes):
        return state(workflowProfile="fast", preflightRef="existing:handoff",
                     taskReadiness={"state": "sufficient", "taskId": "EXAMPLE-1",
                                    "taskDigest": "sha256:" + "a" * 64,
                                    "authorityCurrent": True, "materialUncertainty": False,
                                    "evidenceRef": "backlog:readiness"}) | changes

    def test_sufficient_anchors_use_one_implementer_without_preparer(self):
        s = self.minimal_state(capabilities={"fresh": True, "explorationReadOnly": True})
        r = route(s)
        self.assertEqual(r["decision"], "PREPARE_MINIMAL")
        self.assertEqual(rels(r), {"prepare-and-implement"})
        self.assertFalse(r["authorized"])
        action = r["_links"][0]
        self.assertEqual(action["handoffRef"], s["preflightRef"])
        self.assertIn("beforeWrite", action)
        for guidance in ("brief", "guided"):
            guided = route(s | {"guidanceMode": guidance, "workflowProfile": "critical"})
            self.assertEqual(guided["decision"], "PREPARE_MINIMAL")
            self.assertEqual(guided["_links"][0]["guidanceMode"], guidance)
        self.assertEqual(rels(route(s | {"preflight": "prepared"})), {"delegate-after-preflight"})

    def test_minimal_route_never_treats_unknown_or_contradiction_as_clear(self):
        s = self.minimal_state()
        for key in ("taskDigest", "authorityCurrent", "materialUncertainty", "evidenceRef", "taskId"):
            observation = dict(s["taskReadiness"])
            observation.pop(key)
            self.assertEqual(route(s | {"taskReadiness": observation})["decision"], "PREPARE")
            self.assertNotIn("delegate-after-preflight", rels(route(s | {"taskReadiness": observation, "preflight": "prepared"})))
        for value in (False, None):
            observation = s["taskReadiness"] | {"authorityCurrent": value}
            self.assertEqual(route(s | {"taskReadiness": observation})["decision"], "PREPARE")
        for value in ("unknown", "needs-refinement"):
            observation = s["taskReadiness"] | {"state": value}
            self.assertNotIn("prepare-and-implement", rels(route(s | {"taskReadiness": observation})))
        for signal in ("scope-drift", "resource-drift", "budget-exhausted"):
            self.assertNotIn("prepare-and-implement", rels(route(s | {"signal": signal})))
        s.pop("preflightRef")
        self.assertEqual(route(s)["decision"], "PREPARE")

    def test_refinement_and_security_gates_override_minimal_route(self):
        s = self.minimal_state(capabilities={"fresh": True, "explorationReadOnly": True})
        uncertain = s["taskReadiness"] | {"materialUncertainty": True}
        self.assertEqual(route(s | {"taskReadiness": uncertain})["decision"], "DELEGATE_PREPARATION")
        self.assertEqual(route(s | {"preflight": "needs-refinement"})["decision"], "DELEGATE_PREPARATION")
        for change in ({"capabilities": {}}, {"resourceState": "unknown"}, {"resourceState": "live"},
                       {"ownership": "active"}, {"ownership": "unknown"}, {"budgetRemaining": 0},
                       {"availableSkills": []}):
            self.assertNotIn("prepare-and-implement", rels(route(s | change)))
        for change in ({"review": "required"}, {"review": "not-run"}, {"evidence": "unknown"}):
            result = route(s | {"phase": "accept", "ownership": "terminated", "evidence": "sufficient"} | change)
            self.assertNotIn("accept-after-authority-check", rels(result))
        with self.assertRaises(ValueError):
            route(s | {"taskReadiness": s["taskReadiness"] | {"taskId": "OTHER-1"}})
        with self.assertRaises(ValueError):
            route(s | {"taskReadiness": s["taskReadiness"] | {"authorityCurrent": "yes"}})
        with self.assertRaises(ValueError):
            route(s | {"guidanceMode": "skip-validation"})

    def test_ready_composition(self):
        r = route(state())
        self.assertEqual(rels(r), {"verify-task-anchors", "prepare-handoff", "prepare-context", "recover-verified-facts", "validate-versioned-handoff"})
        self.assertFalse(r["authorized"])
        self.assertNotIn("delegate-after-preflight",rels(r))
        launched=route(state(preflight="prepared",preflightRef="private:brief"))
        self.assertEqual(rels(launched),{"delegate-after-preflight"})
        self.assertLessEqual(len(r["lenses"]), 2)

    def test_testing_provider_and_pending(self):
        r=route(state(availableSkills=state()["availableSkills"]+["delivery-first-testing"]))
        self.assertIn("prepare-verification-plan",rels(r))
        r=route(state(phase="running",ownership="active",signal="pending"))
        self.assertEqual(r["decision"],"WAIT_PENDING")
        self.assertNotIn("delegate-after-preflight",rels(r))

    def test_unreconciled_resources_or_preflight_never_launch_or_accept(self):
        r=route(state(preflight="prepared",preflightRef="brief",resourceState="unknown"))
        self.assertNotIn("delegate-after-preflight",rels(r))
        s=state(phase="accept",ownership="terminated",evidence="sufficient",resourceState="live")
        self.assertNotIn("accept-after-authority-check",rels(route(s)))
        r=route(state(phase="interrupted",ownership="terminated",resourceState="live",capabilities={"resume":True}))
        self.assertNotIn("resume-after-revalidation",rels(r))
        with self.assertRaises(ValueError):route(state(preflight="prepared"))

    def test_fail_closed_no_fresh(self):
        r = route(state(capabilities={}))
        self.assertEqual(r["decision"], "NOT_RUN")
        self.assertNotIn("delegate-after-preflight", rels(r))

    def test_no_board_no_selection(self):
        r = route(state(availableSkills=[]))
        self.assertEqual(r["decision"], "DEGRADED")
        self.assertEqual(rels(r), set())

    def test_active_or_unknown_writer(self):
        for ownership in ("active", "unknown", "terminated"):
            self.assertEqual(rels(route(state(ownership=ownership))), {"reconcile-ownership"})

    def test_relay_never_resumes_or_launches_before_readiness(self):
        s=state(phase="interrupted",ownership="terminated",relayRequired=True,resourceState="clear",capabilities={"resume":True,"fresh":True})
        self.assertEqual(route(s)["decision"],"PREPARE_RELAY")
        self.assertNotIn("resume-after-revalidation",rels(route(s)))
        ready=s|{"relayReady":True,"preflight":"prepared","preflightRef":"brief:2"}
        self.assertIn("delegate-successor",rels(route(ready)))
        self.assertNotIn("delegate-successor",rels(route(ready|{"resourceState":"live"})))
        self.assertNotIn("delegate-successor",rels(route(ready|{"capabilities":{"resume":True}})))
    def test_deadline_no_launch(self):
        r=route(state(phase="running",ownership="active",signal="relay-deadline"))
        self.assertEqual(r["decision"],"RECONCILE_RELAY")
        self.assertNotIn("delegate-successor",rels(r))
    def test_budget(self):
        self.assertEqual(route(state(budgetRemaining=0))["decision"], "STOP")

    def test_sync_degradation(self):
        r = route(state(phase="running", ownership="active", capabilities={"fresh": True}))
        self.assertEqual(rels(r), {"await-native-result"})
        self.assertTrue(r["limitations"])

    def test_intervention_only_if_capable(self):
        s = state(phase="running", ownership="active", signal="repeated-failure")
        self.assertNotIn("steer", rels(route(s)))
        self.assertIn("recover-flow", rels(route(s)))
        self.assertIn("steer", rels(route(s | {"capabilities": {"steer": True}})))

    def test_recovery_never_duplicate(self):
        s = state(phase="interrupted", ownership="unknown", capabilities={"fresh": True, "resume": True})
        self.assertEqual(rels(route(s)), {"reconcile-ownership"})
        r = route(s | {"ownership": "terminated"})
        self.assertIn("resume-after-revalidation", rels(r))
        self.assertNotIn("replace-after-revalidation", rels(r))

    def test_accept_requires_evidence_review_ownership(self):
        s = state(phase="accept", ownership="terminated", evidence="sufficient", review="none")
        self.assertIn("accept-after-authority-check", rels(route(s)))
        for change in ({"evidence": "unknown"}, {"review": "required"}, {"review": "not-run"}, {"ownership": "active"}, {"availableSkills": []}):
            self.assertNotIn("accept-after-authority-check", rels(route(s | change)))

    def test_missing_goldfish_is_not_pass(self):
        r = route(state(phase="review", review="required", ownership="terminated", availableSkills=["backlog-agile-workflow"]))
        self.assertEqual(r["decision"], "REVIEW_PENDING")
        self.assertNotIn("request-independent-review", rels(r))

    def test_goldfish_requires_proven_read_only(self):
        s = state(phase="review", review="required", ownership="terminated")
        self.assertNotIn("request-independent-review", rels(route(s)))
        self.assertIn("request-independent-review", rels(route(s | {"capabilities": {"fresh": True, "reviewReadOnly": True}})))

    def test_task_driven_delegation_preserves_preflight_and_acceptance(self):
        caps = {"fresh": True, "explorationReadOnly": True, "reviewReadOnly": True}
        s = state(workflowProfile="standard", capabilities=caps)
        r = route(s)
        self.assertEqual(r["decision"], "DELEGATE_PREPARATION")
        self.assertEqual(rels(r), {"delegate-technical-preparation"})
        self.assertNotIn("delegate-technical-preparation", rels(route(s | {"resourceState": "unknown"})))
        self.assertNotIn("delegate-technical-preparation", rels(route(s | {"ownership": "active"})))
        self.assertEqual(rels(route(s | {"preflight": "prepared", "preflightRef": "brief"})), {"delegate-after-preflight"})
        v = s | {"phase": "verify", "ownership": "terminated", "evidence": "unknown"}
        self.assertIn("delegate-technical-verification", rels(route(v)))
        self.assertNotIn("accept-after-authority-check", rels(route(v | {"phase": "accept"})))
        self.assertNotIn("delegate-technical-verification", rels(route(v | {"capabilities": {"fresh": True}})))
        self.assertIn("accept-after-authority-check", rels(route(v | {"phase": "accept", "evidence": "sufficient", "review": "none"})))
        with self.assertRaises(ValueError): route(s | {"workflowProfile": "invented"})

    def test_goal_replans_without_releasing_pending_writer(self):
        r = route(state(taskId=None, goalMode="drain-backlog"))
        self.assertIn("plan-goal", rels(r))
        self.assertNotIn("select-task", rels(r))
        s = state(phase="running", ownership="active", signal="pending", goalMode="drain-backlog")
        r = route(s)
        self.assertEqual(r["decision"], "WAIT_PENDING")
        self.assertIn("replan-independent", rels(r))
        self.assertNotIn("delegate-after-preflight", rels(r))
        self.assertFalse(r["authorized"])
        self.assertNotIn("replan-independent", rels(route(s | {"budgetRemaining": 0})))

    def test_flow_resolver_requires_observed_read_only_capability(self):
        s = state(phase="running", ownership="active", signal="stalled", goalMode="unblock",
                  blockerRef="observed:failure", capabilities={"fresh": True, "explorationReadOnly": True})
        self.assertIn("prepare-flow-resolver", rels(route(s)))
        s = s | {"resolverRequestRef": "validated:request"}
        r = route(s)
        self.assertIn("delegate-flow-resolver", rels(r))
        self.assertNotIn("delegate-after-preflight", rels(r))
        for change in ({"capabilities": {"fresh": True}}, {"ownership": "unknown"}, {"budgetRemaining": 0}):
            self.assertNotIn("delegate-flow-resolver", rels(route(s | change)))

    def test_retrospective_is_optional_and_observation_scoped(self):
        s = state(phase="learn", outcome="accepted", goalMode="drain-backlog",
                  cycleObservationRef="host:cycle",
                  availableSkills=state()["availableSkills"]+["retrospective-cycle-audit"])
        self.assertIn("audit-flow-cycle", rels(route(s)))
        self.assertNotIn("audit-flow-cycle", rels(route(s|{"outcome":"blocked"})))
        self.assertNotIn("audit-flow-cycle", rels(route(s|{"availableSkills":[]})))

    def test_strict_inputs(self):
        for change in ({"capabilities": {"fresh": "yes"}}, {"phase": []}, {"budgetRemaining": True}, {"taskId": None, "phase": "running"}, {"schemaVersion": True}, {"extra": 1}):
            with self.assertRaises(ValueError):
                route(state(**change))

    def test_cli(self):
        p = subprocess.run([sys.executable, str(ROOT / "scripts/affordances.py"), "-"], input=json.dumps(state()), text=True, capture_output=True)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(json.loads(p.stdout)["kind"], "delegated-loop-affordances")
        p = subprocess.run([sys.executable, str(ROOT / "scripts/affordances.py"), "-"], input="{}", text=True, capture_output=True)
        self.assertEqual(p.returncode, 2)

if __name__ == "__main__":
    unittest.main()
