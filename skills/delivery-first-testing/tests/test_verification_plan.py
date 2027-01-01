import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from verification_plan import compile_plan, receipts, digest, replan, flow_observation

def candidate(i,covers,stage="worker",mandatory=False,cost=10,independent=False):
    return dict(id=i,argv=["test",i],cwd=".",covers=covers,stage=stage,mandatory=mandatory,independent=independent,costMs=cost,sourceRef="observed:harness")
def fixture():
    return dict(schemaVersion=1,kind="verification-plan-input",taskId="T1",repository="repo",baseRevision="a"*40,scope="bounded",impactRef="observed:diff",selector="manual",budgetMs=100,guarantees=[dict(id=x,statement=x,stage="acceptance") for x in ("AC1","AC2")],candidates=[candidate("both",["AC1","AC2"]),candidate("slow",["AC1"],cost=100),candidate("critical",["AC2"],mandatory=True)])
class PlanTests(unittest.TestCase):
    def test_select_and_mandatory(self):
        p=compile_plan(fixture())
        self.assertEqual(p["status"],"PLANNED")
        self.assertEqual({x["id"] for x in p["checks"]},{"both","critical"})
        self.assertFalse(p["authorized"])
    def test_unknown_and_uncovered(self):
        f=fixture()
        self.assertEqual(compile_plan(f|{"scope":"unknown"})["status"],"NEEDS_REFINEMENT")
        self.assertEqual(compile_plan(f|{"candidates":[]})["uncovered"],["AC1","AC2"])
    def test_no_deferring_acceptance(self):
        f=fixture()
        f["candidates"]=[candidate("late",["AC1"],stage="integration")]
        with self.assertRaises(ValueError): compile_plan(f)
    def test_budget_not_waiver(self):
        p=compile_plan(fixture()|{"budgetMs":1})
        self.assertTrue(p["overBudget"])
        self.assertEqual(len(p["checks"]),2)
    def test_receipts(self):
        p=compile_plan(fixture())
        o=dict(schemaVersion=1,kind="verification-observations",planDigest=digest(p),treeDigest="a"*64,environmentDigest="b"*64,receipts=[])
        for c in p["checks"]:
            o["receipts"].append(dict(id=c["id"],treeDigest="a"*64,environmentDigest="b"*64,outcome="PASS",runnerRef="run:1",executed=1,failed=0,skipped=0,role="worker"))
        self.assertEqual(receipts(p,o)["status"],"EVIDENCE_CANDIDATES")
        o["receipts"][0]["executed"]=0
        self.assertEqual(receipts(p,o)["status"],"NEEDS_EVIDENCE")
        o["receipts"][0]["executed"]=1
        o["treeDigest"]="c"*64
        self.assertEqual(receipts(p,o)["status"],"NEEDS_EVIDENCE")
    def test_flow_observation_keeps_failed_checks_and_unknown_costs(self):
        p=compile_plan(fixture())
        o=dict(schemaVersion=1,kind="verification-observations",planDigest=digest(p),treeDigest="a"*64,
               environmentDigest="b"*64,receipts=[])
        context=dict(taskId="T1",generation=2,contractDigest="sha256:"+"c"*64,evidenceRef="host:assessment")
        result=flow_observation(dict(plan=p,observations=o,flowContext=context))
        self.assertEqual(result["observation"]["kind"],"remaining-verification")
        self.assertEqual(set(result["observation"]["remainingChecks"]),{"both","critical"})
        self.assertFalse(result["authorized"])
        for c in p["checks"]:
            o["receipts"].append(dict(id=c["id"],treeDigest="a"*64,environmentDigest="b"*64,
                outcome="PASS",runnerRef="run:1",executed=1,failed=0,skipped=0,role="worker"))
        self.assertEqual(flow_observation(dict(plan=p,observations=o,flowContext=context))["observation"]["kind"],"ready-to-close")
        o["receipts"][0].update(outcome="FAIL",failed=1)
        result=flow_observation(dict(plan=p,observations=o,flowContext=context))
        self.assertEqual(result["observation"]["kind"],"stalled")
        self.assertEqual(len(result["failures"]),1)
        with self.assertRaises(ValueError):
            flow_observation(dict(plan=p,observations=o,flowContext=context|{"taskId":"other"}))

    def test_independent_not_satisfied_by_worker(self):
        f=fixture()
        f["candidates"].append(candidate("oracle",["AC1"],stage="supervisor",independent=True))
        p=compile_plan(f)
        o=dict(schemaVersion=1,kind="verification-observations",planDigest=digest(p),treeDigest="a"*64,environmentDigest="b"*64,receipts=[dict(id="oracle",treeDigest="a"*64,environmentDigest="b"*64,outcome="PASS",runnerRef="run:1",executed=1,failed=0,skipped=0,role="worker")])
        self.assertEqual(receipts(p,o)["checks"]["oracle"],"RECHECK")

    def test_explicit_global_gate(self):
        f=fixture();f['scope']='global'
        self.assertEqual(compile_plan(f)['status'],'NEEDS_REFINEMENT')
        f['candidates'][0].update(globalGate=True,mandatory=True)
        self.assertEqual(compile_plan(f)['status'],'PLANNED')

    def test_evidence_relay_scoped_and_mandatory_not_waived(self):
        p=compile_plan(fixture())
        o=dict(schemaVersion=1,kind="verification-observations",planDigest=digest(p),treeDigest="c"*64,environmentDigest="b"*64,receipts=[],scopeProofs=[])
        for c in p["checks"]:
            o["receipts"].append(dict(id=c["id"],treeDigest="a"*64,environmentDigest="b"*64,outcome="PASS",runnerRef="run:1",executed=1,failed=0,skipped=0,role="worker"))
            o["scopeProofs"].append(dict(id=c["id"],checkDigest=digest(c),fromTreeDigest="a"*64,toTreeDigest="c"*64,previousDependencyDigest="d"*64,currentDependencyDigest="d"*64,complete=True,proofRef="impact:observed"))
        res=receipts(p,o)
        self.assertEqual(res["checks"]["both"],"REUSABLE_CANDIDATE")
        self.assertEqual(res["checks"]["critical"],"RECHECK")
        self.assertEqual([x["id"] for x in res["remainingChecks"]],["critical"])
        o["scopeProofs"][0]["complete"]=False
        self.assertEqual(receipts(p,o)["status"],"NEEDS_EVIDENCE")
        self.assertFalse(receipts(p,o)["authorized"])

    def test_replan_prefers_existing_current_evidence(self):
        f=fixture()
        p=compile_plan(f)
        o=dict(schemaVersion=1,kind="verification-observations",planDigest=digest(p),treeDigest="a"*64,environmentDigest="b"*64,receipts=[])
        for c in p["checks"]:
            o["receipts"].append(dict(id=c["id"],treeDigest="a"*64,environmentDigest="b"*64,outcome="PASS",runnerRef="run:1",executed=1,failed=0,skipped=0,role="worker"))
        f["candidates"].append(candidate("cheaper",["AC1","AC2"],cost=1))
        self.assertIn("cheaper",{c["id"] for c in compile_plan(f)["checks"]})
        r=replan(dict(input=f,previousPlan=p,observations=o))
        self.assertEqual({c["id"] for c in r["plan"]["checks"]},{"both","critical"})
        self.assertEqual(r["assessment"]["remainingChecks"],[])
        self.assertFalse(r["authorized"])
        f["guarantees"]=[g | {"statement":"changed guarantee"} if g["id"]=="AC1" else g for g in f["guarantees"]]
        r=replan(dict(input=f,previousPlan=p,observations=o))
        self.assertIn("cheaper",{c["id"] for c in r["assessment"]["remainingChecks"]})

    def test_replan_never_carries_old_tree_or_hides_failure(self):
        f=fixture(); p=compile_plan(f)
        o=dict(schemaVersion=1,kind="verification-observations",planDigest=digest(p),treeDigest="c"*64,environmentDigest="b"*64,receipts=[
            dict(id="both",treeDigest="a"*64,environmentDigest="b"*64,outcome="PASS",runnerRef="run:1",executed=1,failed=0,skipped=0,role="worker"),
            dict(id="critical",treeDigest="c"*64,environmentDigest="b"*64,outcome="FAIL",runnerRef="run:2",executed=1,failed=1,skipped=0,role="worker")])
        r=replan(dict(input=f,previousPlan=p,observations=o))
        self.assertEqual(r["observations"]["receipts"],[])
        self.assertEqual(r["unresolvedFailures"][0]["id"],"critical")
        self.assertEqual(r["assessment"]["status"],"NEEDS_EVIDENCE")
        with self.assertRaises(ValueError):
            replan(dict(input=f|{"taskId":"other"},previousPlan=p,observations=o))

    def test_replan_carries_only_bounded_scope_proven_receipts(self):
        inp=fixture(); old=compile_plan(inp)
        before="1"*64; after="2"*64; dep="3"*64
        obs=dict(schemaVersion=1,kind="verification-observations",
                 planDigest=digest(old),treeDigest=after,environmentDigest="4"*64,
                 receipts=[],scopeProofs=[])
        for c in old["checks"]:
            obs["receipts"].append(dict(id=c["id"],treeDigest=before,
                environmentDigest=obs["environmentDigest"],outcome="PASS",runnerRef="run:old",
                executed=1,failed=0,skipped=0,role="worker"))
            obs["scopeProofs"].append(dict(id=c["id"],checkDigest=digest(c),
                fromTreeDigest=before,toTreeDigest=after,previousDependencyDigest=dep,
                currentDependencyDigest=dep,complete=True,proofRef="host:impact"))
        new=inp|{"baseRevision":"b"*40,"budgetMs":200}
        result=replan(dict(input=new,previousPlan=old,observations=obs))
        self.assertEqual([r["id"] for r in result["observations"]["receipts"]],["both"])
        self.assertEqual(result["observations"]["receipts"][0]["treeDigest"],before)
        self.assertEqual(result["assessment"]["checks"]["critical"],"NOT_RUN")
        self.assertEqual(result["assessment"]["checks"]["both"],"REUSABLE_CANDIDATE")
        for update in ({"complete":False},{"currentDependencyDigest":"5"*64},{"checkDigest":"6"*64}):
            changed=obs|{"scopeProofs":[p|update for p in obs["scopeProofs"]]}
            r=replan(dict(input=new,previousPlan=old,observations=changed))
            self.assertEqual(r["observations"]["receipts"],[])
        r=replan(dict(input=new|{"scope":"docs"},previousPlan=old,observations=obs))
        self.assertEqual(r["observations"]["receipts"],[])

    def test_duplicate_invalid_scope_proof_rejected(self):
        p=compile_plan(fixture())
        proof=dict(id="both",checkDigest=digest(p["checks"][0]),fromTreeDigest="1"*64,
                   toTreeDigest="2"*64,previousDependencyDigest="3"*64,
                   currentDependencyDigest="4"*64,complete=False,proofRef="host:impact")
        obs=dict(schemaVersion=1,kind="verification-observations",planDigest=digest(p),
                 treeDigest="2"*64,environmentDigest="5"*64,receipts=[],scopeProofs=[proof,proof])
        with self.assertRaises(ValueError):receipts(p,obs)

    def test_prune_subsumed_checks_only_when_optional(self):
        f = fixture()
        f["candidates"] = [candidate("small", ["AC1"], cost=1),
                           candidate("broad", ["AC1", "AC2"], cost=30)]
        p = compile_plan(f | {"budgetMs": 30})
        self.assertEqual([c["id"] for c in p["checks"]], ["broad"])
        self.assertFalse(p["overBudget"])
        self.assertEqual(p["excluded"][0]["id"], "small")
        small = f["candidates"][0]
        for flags in (dict(mandatory=True), dict(independent=True, stage="supervisor")):
            f["candidates"][0] = small | flags
            self.assertEqual({c["id"] for c in compile_plan(f)["checks"]}, {"small", "broad"})

    def test_pruning_respects_stage_and_global_gate(self):
        f = fixture()
        f["candidates"] = [candidate("early", ["AC1"], cost=1),
                           candidate("late", ["AC1", "AC2"], stage="supervisor", cost=30)]
        self.assertEqual([c["id"] for c in compile_plan(f)["checks"]], ["early", "late"])
        f["scope"] = "global"
        f["candidates"][0].update(globalGate=True, mandatory=True)
        f["candidates"][1].update(stage="worker")
        p = compile_plan(f)
        self.assertEqual(p["status"], "PLANNED")
        self.assertEqual([c["id"] for c in p["checks"]], ["early", "late"])

    def test_replan_preserves_only_same_destination(self):
        f = fixture() | {"destination": "merge"}
        p = compile_plan(f)
        obs = dict(schemaVersion=1, kind="verification-observations", planDigest=digest(p),
                   treeDigest="a"*64, environmentDigest="b"*64, receipts=[
                       dict(id=c["id"], treeDigest="a"*64, environmentDigest="b"*64, outcome="PASS",
                            runnerRef="ci:" + c["id"], executed=1, failed=0, skipped=0, role="worker")
                       for c in p["checks"]])
        def pending(current):
            result = replan(dict(input=current, previousPlan=p, observations=obs))
            return {c["id"] for c in result["assessment"]["remainingChecks"]}
        self.assertEqual(pending(f | {"budgetMs": 1}), set())
        for current in (f | {"destination": "release"}, fixture()):
            self.assertEqual(pending(current), {"both", "critical"})
        self.assertNotIn("destination", compile_plan(fixture()))
        with self.assertRaises(ValueError):
            compile_plan(f | {"destination": ""})

    def test_replan_retains_pass_when_broader_check_blocks(self):
        f = fixture()
        f["candidates"] = [candidate("A", ["AC1"])]
        old = compile_plan(f | {"guarantees": f["guarantees"][:1]})
        passed = dict(id="A", treeDigest="a"*64, environmentDigest="b"*64, outcome="PASS",
                      runnerRef="ci:A", executed=1, failed=0, skipped=0, role="worker")
        obs = dict(schemaVersion=1, kind="verification-observations", planDigest=digest(old),
                   treeDigest="a"*64, environmentDigest="b"*64, receipts=[passed])
        f["candidates"].append(candidate("B", ["AC1", "AC2"]))
        first = replan(dict(input=f, previousPlan=old, observations=obs))
        self.assertEqual(first["observations"]["receipts"], [passed])
        self.assertEqual([c["id"] for c in first["assessment"]["remainingChecks"]], ["B"])
        first["observations"]["receipts"].append(
            passed | dict(id="B", outcome="BLOCKED", executed=0, runnerRef="ci:B"))
        second = replan(dict(input=f, previousPlan=first["plan"], observations=first["observations"]))
        self.assertTrue(second["requiresFailureTriage"])
        self.assertEqual(second["observations"]["receipts"], [passed])
        self.assertEqual([c["id"] for c in second["assessment"]["remainingChecks"]], ["B"])
