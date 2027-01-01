import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from test_handoff_v2 import fixture
from delegation_contract import digest
from pacing import schedule
from relay import compile_baton,validate_successor
def sample():
    e=fixture();e["pacing"]=schedule("default",1000,1000)
    c={k:e[k] for k in ("schemaVersion","project","runId","attemptId","taskId","briefRevision")}
    c.update(kind="delegation-checkpoint",briefDigest=digest(e),completedCriteria=["AC-1"],pendingCriteria=["DOD-1"],stateRef="state",resourceRefs=[],nextAction="finish")
    o=dict(checkpoint=c,reason="time-budget",checkpointRef="ckpt",snapshots=[dict(repository=e["repositories"][0]["id"],baseSha=e["repositories"][0]["baseSha"],headSha="b"*40,treeDigest="c"*64,recoveryRef="worktree")],evidence=[],experiments=[],resources=e["liveResources"],stopRef="stop",observedAt=4600,decisionRef="decision")
    return e,o
def journal(e,b,n):
    return dict(kind="delegated-loop-journal",runId=e["runId"],version=7,active=dict(state="reserved",taskId=e["taskId"],attemptId=n["attemptId"],
        schedule=n["pacing"],batonRef="baton",checkpointRef=b["checkpointRef"],resourceStatus="clear",resourceInventoryRef="inventory",
        attemptHistory=[dict(attemptId=e["attemptId"],stopObservationRef=b["stopRef"],batonRef="baton")]))
class RelayTests(unittest.TestCase):
    def test_unverified_completion_reopens(self):
        e,o=sample();b=compile_baton(e,o)
        self.assertEqual(b["pendingCriteria"],["AC-1","DOD-1"])
        o["evidence"]=[dict(criterionId="AC-1",evidenceRefs=["check:1"],validationRef="supervisor:1")]
        b=compile_baton(e,o);self.assertEqual(b["pendingCriteria"],["DOD-1"])
    def test_successor_rejects_reset_and_criteria_changes(self):
        e,o=sample();b=compile_baton(e,o)
        n=e|dict(attemptId="next",pacing=schedule("default",1000,4600),continuity=dict(previousAttemptId=e["attemptId"],batonRef="baton",batonDigest=digest(b)))
        j=journal(e,b,n)
        self.assertTrue(validate_successor(e,b,n,o,j)["freshRequired"])
        with self.assertRaises(ValueError):validate_successor(e,b,n|{"pacing":schedule("default",4600,4600)},o,j)
        with self.assertRaises(ValueError):validate_successor(e,b,n|{"objective":"different"},o,j)
        with self.assertRaises(ValueError):validate_successor(e,b|{"nextAction":"different"},n,o,j)
        with self.assertRaises(ValueError):validate_successor(e,b,n,o,j|{"runId":"other"})
        with self.assertRaises(ValueError):validate_successor(e,b,n|{"verificationPlan":n["verificationPlan"]|{"digest":"f"*64}},o,j)
    def test_supervisor_only_does_not_spawn(self):
        e,o=sample();o["evidence"]=[dict(criterionId="AC-1",evidenceRefs=["check:1"],validationRef="supervisor:1")]
        b=compile_baton(e,o);self.assertEqual(b["nextRole"],"supervisor")
        n=e|dict(attemptId="next",pacing=schedule("default",1000,4600),continuity=dict(previousAttemptId=e["attemptId"],batonRef="baton",batonDigest=digest(b)))
        with self.assertRaises(ValueError):validate_successor(e,b,n,o,journal(e,b,n))
    def test_snapshot_mismatch(self):
        e,o=sample();o["snapshots"][0]["baseSha"]="f"*40
        with self.assertRaises(ValueError):compile_baton(e,o)

    def test_journey_survives_rotation_and_cannot_be_weakened(self):
        e,o=sample()
        e["deliveryTarget"]["consumerJourney"][0]["surface"]="native"
        o["checkpoint"]["briefDigest"]=digest(e)
        b=compile_baton(e,o)
        n=e|dict(attemptId="next",pacing=schedule("default",1000,4600),continuity=dict(previousAttemptId=e["attemptId"],batonRef="baton",batonDigest=digest(b)))
        j=journal(e,b,n)
        fresh=validate_successor(e,b,n,o,j)["freshEyes"]
        self.assertEqual(fresh["pendingJourney"],["public"])
        self.assertEqual(fresh["deliveryTargetDigest"],digest(e["deliveryTarget"]))
        self.assertNotIn("deliveryTarget",fresh)
        self.assertNotIn("journey",fresh)
        target=e["deliveryTarget"]
        for change in ({"authorityHandoffRef":"other"}, {"reviewProfile":"deep" if e["reviewProfile"]!="deep" else "lite"},
                       {"deliveryTarget":target|{"authorityRef":"other"}},
                       {"deliveryTarget":target|{"scope":"internal","consumerJourney":[]}},
                       {"deliveryTarget":target|{"consumerJourney":[target["consumerJourney"][0]|{"surface":"web"}]}}):
            with self.assertRaises(ValueError):validate_successor(e,b,n|change,o,j)
        del n["deliveryTarget"]
        with self.assertRaises(ValueError):validate_successor(e,b,n,o,j)

    def test_existing_baton_reconstructs_steps_from_pinned_brief(self):
        e,o=sample()
        b=compile_baton(e,o)
        for key in ("deliveryTarget","pendingJourney","journey","surfaceMismatches"):
            del b[key]
        n=e|dict(attemptId="next",pacing=schedule("default",1000,4600),continuity=dict(previousAttemptId=e["attemptId"],batonRef="baton",batonDigest=digest(b)))
        self.assertEqual(validate_successor(e,b,n,o,journal(e,b,n))["freshEyes"]["pendingJourney"],["public"])

    def test_journey_remains_supervisor_work_after_all_criteria_pass(self):
        e,o=sample()
        e["deliveryTarget"]["consumerJourney"][0]["surface"]="native"
        o["checkpoint"].update(briefDigest=digest(e),completedCriteria=["AC-1","DOD-1"],pendingCriteria=[])
        o["evidence"]=[dict(criterionId=cid,evidenceRefs=["proof:"+cid],validationRef="supervisor") for cid in o["checkpoint"]["completedCriteria"]]
        row=dict(status="PASS",surface="web",evidenceRefs=["web:run"],resumeWhen="native reservation released")
        o["journey"]={"public":row}
        b=compile_baton(e,o)
        self.assertEqual(b["nextRole"],"supervisor")
        self.assertEqual(b["pendingCriteria"],[])
        self.assertEqual(b["pendingJourney"],["public"])
        self.assertEqual(b["surfaceMismatches"],["public"])
        self.assertEqual(b["journey"],o["journey"])
        for bad in ({"other":row}, {"public":row|{"checkId":"test"}}, {"public":row|{"evidenceRefs":[]}}):
            with self.assertRaises(ValueError):compile_baton(e,o|{"journey":bad})
        with self.assertRaisesRegex(ValueError,"verify completed delivery"):
            compile_baton(e,o|{"journey":{"public":row|{"surface":"native"}}})

    def test_journey_revision_matches_snapshot_and_no_target_stays_legacy(self):
        e,o=sample()
        snapshot=o["snapshots"][0]
        e["deliveryTarget"]["integration"]=dict(repository=snapshot["repository"],contractDigest="sha256:"+"a"*64)
        o["checkpoint"]["briefDigest"]=digest(e)
        row=dict(status="PASS",revision=snapshot["headSha"],evidenceRefs=["run:1"])
        b=compile_baton(e,o|{"journey":{"public":row}})
        self.assertEqual(b["pendingJourney"],[])
        with self.assertRaisesRegex(ValueError,"stale observation"):
            compile_baton(e,o|{"journey":{"public":row|{"revision":"d"*40}}})
        del e["deliveryTarget"]
        o["checkpoint"]["briefDigest"]=digest(e)
        self.assertNotIn("journey",compile_baton(e,o))
        with self.assertRaises(ValueError):compile_baton(e,o|{"journey":{"public":row}})
