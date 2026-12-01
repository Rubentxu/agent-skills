import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from flow_cycle import summarize

def episode(i, status="resolved", duration=100):
    return dict(id=i,rootKey="shared-build",category="resource",taskIds=["A","B"],
                status=status,resolutionMs=duration,evidenceRefs=["host:"+i])

def report(rows):
    return summarize(dict(schemaVersion=1,kind="flow-cycle-observations",cycleRef="host:run",episodes=rows))

class FlowCycleTests(unittest.TestCase):
    def test_groups_and_counts_observed_episodes_not_waiters(self):
        r=report([episode("one"),episode("two"),episode("three","open",None)])
        self.assertEqual(r["metrics"],{"resolvedBlockers":2,"unresolvedBlockers":1,
                                       "recurringBlockerRoots":1,"blockerResolutionMs":200})
        self.assertEqual(r["recurringRoots"][0]["taskIds"],["A","B"])
        self.assertFalse(r["runtimeVerified"])
        self.assertFalse(r["authorized"])
    def test_unknown_durations_not_fabricated_and_duplicate_rejected(self):
        self.assertNotIn("blockerResolutionMs",report([episode("one",duration=None)])["metrics"])
        self.assertEqual(report([])["status"],"NOT_OBSERVED")
        with self.assertRaises(ValueError):report([episode("one"),episode("one")])
        with self.assertRaises(ValueError):report([episode("one","open",1)])
