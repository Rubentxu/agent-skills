import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from delegation_contract import flow_resolver_request, flow_resolver_result

def request():
    return dict(schemaVersion=1, kind="flow-resolver-request", project="p", runId="r",
                attemptId="a", taskId="T1", objective="deliver", goalTaskIds=["T1","T2"],
                generation=1, taskDigest="sha256:"+"a"*64, frontierDigest="b"*64,
                snapshotRef="git:sha", blockerRef="failure:1", hypothesis="Missing artifact",
                sourceRefs=["git:sha"], attemptRefs=["run:1"], priorHypothesisDigests=[], budgetMs=1000)

class ResolverTests(unittest.TestCase):
    def test_result_is_bound_and_advisory(self):
        req = request()
        proposed = flow_resolver_request(req)
        current = {k:req[k] for k in ("generation","taskDigest","frontierDigest")}
        result = {k:req[k] for k in ("project","runId","attemptId","taskId","schemaVersion")}
        result.update(kind="flow-resolver-result", requestDigest=proposed["requestDigest"],
                      verdict="CONFIRMED", cause="artifact unavailable", evidenceRefs=["observed:registry"],
                      alternative={"action":"seek-authority","rationale":"use candidate","requiresAuthority":True},
                      affectedTasks=["T2"], resumeWhen="artifact available")
        self.assertEqual(flow_resolver_result(req,result,current)["status"],"CANDIDATE_ONLY")
        self.assertFalse(flow_resolver_result(req,result,current)["authorized"])
        self.assertIsNone(flow_resolver_result(req,result,current|{"generation":2})["recommendation"])
        with self.assertRaises(ValueError):
            flow_resolver_result(req,result|{"affectedTasks":["outside"]},current)
        with self.assertRaises(ValueError):
            flow_resolver_result(req,result|{"evidenceRefs":[]},current)
        req["priorHypothesisDigests"]=[proposed["hypothesisDigest"]]
        self.assertEqual(flow_resolver_request(req)["status"],"ALREADY_INVESTIGATED")
        req["frontierDigest"]="c"*64
        self.assertEqual(flow_resolver_request(req)["status"],"CANDIDATE_ONLY")
