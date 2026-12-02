import importlib.util
import json
from pathlib import Path
import sys
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / 'scripts'
sys.path.insert(0, str(SCRIPTS))
from multi_agent_scheduler import schedule


def row(tid, deps=None, ready=True, priority='medium', **other):
    return {'id': tid, 'title': tid, 'archived': False, 'isReady': ready,
            'status': 'To Do', 'priority': priority, 'assignees': [],
            'dependencies': deps or [], **other}


def plan(tasks, resources, agents=None, details=None):
    return {'kind': 'multi-agent-plan-v1',
            'taskList': {'kind': 'task-list', 'schemaVersion': 1, 'tasks': tasks},
            'details': details or {t['id']: {**t, 'comments': []} for t in tasks},
            'resources': resources,
            'agents': agents if agents is not None else [
                {'id': 'worker-a', 'capacity': 1, 'skills': ['python']},
                {'id': 'worker-b', 'capacity': 1, 'skills': ['rust']}]
           }


class SchedulerTests(unittest.TestCase):
    def test_optional_optimization_requires_explicit_selection(self):
        items = [row("A"), row("OPT", labels=["delivery:optional-optimization"])]
        packet = plan(items, {"A": ["repo://p/a"], "OPT": ["repo://p/opt"]})
        packet["goal"] = {"mode": "drain-backlog", "taskIds": ["A", "OPT"],
                          "terminalStatuses": ["Done"]}
        result = schedule(packet)
        self.assertEqual([x["taskId"] for x in result["assignments"]], ["A"])
        self.assertEqual(result["flow"]["remaining"], ["A"])
        self.assertIn("OPTIONAL_OPTIMIZATION_NOT_SELECTED",
                      [x["reason"] for x in result["skipped"]])
        packet["selectedOptionalTaskIds"] = ["OPT"]
        self.assertEqual({x["taskId"] for x in schedule(packet)["assignments"]}, {"A", "OPT"})

    def test_independent_work_allocated(self):
        a,b,c=row('A'),row('B'),row('C',['A','B'],ready=False)
        result=schedule(plan([a,b,c],{'A':['repo://project/a'],'B':['repo://project/b']}))
        self.assertEqual(result['status'],'PROPOSAL_ONLY')
        self.assertEqual({x['taskId'] for x in result['assignments']},{'A','B'})
        self.assertEqual({x['reason'] for x in result['skipped']},{'NOT_READY'})

    def test_conflicts_and_missing_scopes_fail_closed(self):
        items=[row('A'),row('B'),row('C')]
        result=schedule(plan(items,{'A':['repo://p/src'], 'B':['repo://p/src/b.py']}))
        self.assertEqual(len(result['assignments']),1)
        self.assertEqual({x['reason'] for x in result['skipped']},{'BATCH_CONFLICT','EFFECT_SCOPES_UNKNOWN'})

    def test_high_priority_and_skill_constraints(self):
        items=[row('A',priority='low',requiredSkills=['python']),
               row('B',priority='high',requiredSkills=['rust'])]
        result=schedule(plan(items,{'A':['repo://p/a'], 'B':['repo://p/b']}))
        self.assertEqual([(x['taskId'],x['agentId']) for x in result['assignments']],
                         [('B','worker-b'),('A','worker-a')])

    def test_workflow_hint_is_only_a_projection(self):
        for labels, expected in ((["workflow:critical"], "critical"),
                                 (["workflow:fast", "workflow:critical"], None),
                                 (["workflow:unknown"], None)):
            packet = plan([row("A", labels=labels)], {"A":["repo://p/a"]})
            assignment = schedule(packet)["assignments"][0]
            self.assertEqual(assignment["workflowHint"]["profile"], expected)
            self.assertFalse(assignment["workflowHint"]["authorized"])
        packet = plan([row("A", ready=False, labels=["workflow:fast"])], {"A":["repo://p/a"]})
        self.assertEqual(schedule(packet)["assignments"], [])

    def test_custom_claimable_column(self):
        task=row("A",status="Pendiente")
        packet=plan([task],{"A":["repo://p/a"]})
        self.assertEqual(schedule(packet)["assignments"], [])
        packet["claimableStatuses"]=["Pendiente"]
        self.assertEqual(len(schedule(packet)["assignments"]),1)

    def test_dependency_cycle_detected(self):
        a,b=row('A',['B'],ready=False),row('B',['A'],ready=False)
        result=schedule(plan([a,b],{}))
        self.assertEqual(result['status'],'INVALID_DEPENDENCY_GRAPH')
        self.assertTrue(result['cycles'])

    def test_incomplete_view_rejected(self):
        with self.assertRaises(ValueError):
            schedule(plan([row('A')],{'A':['repo://p/a']},details={'B':{}}))

    def test_pending_candidate_not_delegated_again(self):
        from multi_agent import PREFIX
        pin="sha256:"+"1"*64
        claim=dict(v=1,type="CLAIM",id="c",actor="worker",generation=1,at="2026-11-22T11:00:00Z",
                   claimId="c",harness="codex",resources=["repo://p/a"],leaseUntil="2026-11-22T11:30:00Z",contractDigest=pin,
                   deliveryIntent=dict(repository="p",targetRef="refs/heads/main",targetRemote="origin",scope="integration",authorityRef="policy:approved"))
        candidate=dict(repository="p",baseCommit="a"*40,candidateCommit="b"*40,candidateRef="refs/heads/feature",
                       targetRef="refs/heads/main",contractDigest=pin,scope="integration")
        deliver=dict(v=1,type="DELIVER",id="d",actor="worker",generation=1,at=claim["at"],claimId="c",
                     resourcesClear=True,evidenceRef="checkpoint",candidate=candidate)
        a,b,c=row("A",status="Done"),row("B",["A"]),row("C")
        details={t["id"]:{**t,"comments":[]} for t in (a,b,c)}
        details["A"]["comments"]=[{"body":PREFIX+json.dumps(x)} for x in (claim,deliver)]
        result=schedule(plan([a,b,c],{"B":["repo://p/b"],"C":["repo://other/c"]},details=details))
        self.assertEqual([x["taskId"] for x in result["assignments"]],["C"])
        self.assertEqual(result["integrationCandidates"][0]["taskId"],"A")
        self.assertIn("DEPENDENCY_DELIVERY_PENDING",[x["reason"] for x in result["skipped"]])

class FlowGoalTests(unittest.TestCase):
    def goal(self, tasks, targets=None, **options):
        packet = plan(tasks, {t["id"]: ["repo://p/" + t["id"]] for t in tasks})
        packet["goal"] = {"mode": "drain-backlog", "taskIds": targets or [t["id"] for t in tasks],
                          "terminalStatuses": ["Done"], **options}
        return packet

    def test_transitive_diamond_and_scope(self):
        items = [row("A"), row("B"), row("C", ["A"], ready=False),
                 row("D", ["A"], ready=False), row("E", ["C", "D"], ready=False),
                 row("F", ["B"], ready=False), row("G", priority="critical")]
        packet = self.goal(items, ["A", "B", "C", "D", "E", "F"])
        packet["agents"] = [{"id": "w", "capacity": 1, "skills": []}]
        result = schedule(packet)
        self.assertEqual([a["taskId"] for a in result["assignments"]], ["A"])
        actions = {a["taskId"]: a for a in result["flow"]["actions"]}
        self.assertEqual(actions["A"]["unlockImpact"], 3)
        self.assertEqual(actions["B"]["unlockImpact"], 1)
        self.assertNotIn("G", actions)
        self.assertEqual(result["flow"]["frontierDigest"], schedule(packet)["flow"]["frontierDigest"])

    def test_local_cycle_does_not_dispatch_residual(self):
        items = [row("A", ["B"], ready=False), row("B", ["A"], ready=False),
                 row("C", ["B"], ready=True), row("D")]
        result = schedule(self.goal(items))
        self.assertEqual([a["taskId"] for a in result["assignments"]], ["D"])
        self.assertEqual(result["cycles"], [["A", "B"]])
        self.assertEqual({a["taskId"] for a in result["flow"]["actions"]
                          if a["reason"] == "CYCLIC_DEPENDENCY_REGION"}, {"A", "B", "C"})

    def test_done_and_external_dependency_never_claimed(self):
        items = [row("A", status="Done"), row("B", ["missing"]), row("C")]
        result = schedule(self.goal(items))
        self.assertEqual([a["taskId"] for a in result["assignments"]], ["C"])
        self.assertEqual(result["flow"]["remaining"], ["B", "C"])
        self.assertEqual(next(a for a in result["flow"]["actions"] if a["taskId"] == "B")["action"],
                         "INVESTIGATE_BLOCKER")

    def test_wait_and_remaining_verification_are_not_new_writers(self):
        packet = self.goal([row("A"), row("B"), row("C")])
        from multi_agent import contract_digest
        for detail in packet["details"].values():
            detail.update(description="Deliver", acceptanceCriteria=["observable"], definitionOfDone=[])
        pin_a = contract_digest(packet["details"]["A"])
        pin_b = contract_digest(packet["details"]["B"])
        packet["flowObservations"] = {
            "A": {"kind": "operation-pending", "generation": 0, "contractDigest": pin_a, "evidenceRef": "run:1",
                  "operationRef": "native:1", "resumeWhen": "run finishes"},
            "B": {"kind": "remaining-verification", "generation": 0, "contractDigest": pin_b, "evidenceRef": "plan:1",
                  "remainingChecks": ["ac2"], "resumeWhen": "ac2 observed", "remainingCostMs": 1000}}
        result = schedule(packet)
        self.assertEqual([a["taskId"] for a in result["assignments"]], ["C"])
        actions = {a["taskId"]: a for a in result["flow"]["actions"]}
        self.assertEqual(actions["A"]["action"], "ADOPT_OPERATION")
        self.assertEqual(actions["B"]["action"], "VERIFY_REMAINING")
        self.assertEqual(actions["B"]["observation"]["remainingChecks"], ["ac2"])
        packet["previousFrontierDigest"] = result["flow"]["frontierDigest"]
        self.assertFalse(schedule(packet)["flow"]["frontierChanged"])
        packet["details"]["B"]["acceptanceCriteria"] = ["changed"]
        self.assertTrue(schedule(packet)["flow"]["frontierChanged"])
        self.assertEqual(next(a for a in schedule(packet)["flow"]["actions"] if a["taskId"] == "B")["reason"],
                         "STALE_OBSERVATION")
        packet["flowObservations"]["A"]["generation"] = 1
        self.assertEqual(next(a for a in schedule(packet)["flow"]["actions"] if a["taskId"] == "A")["reason"],
                         "STALE_OBSERVATION")

    def test_observation_cannot_expand_goal_or_authorize_writes(self):
        packet = self.goal([row("A"), row("B")], ["A"])
        packet["flowObservations"] = {"B": {"kind": "ready-to-close", "generation": 0,
                                         "evidenceRef": "proof", "resumeWhen": "accept"}}
        with self.assertRaises(ValueError):
            schedule(packet)

    def test_root_blocker_deduplicates_diamond_and_ignores_finished_parent(self):
        items = [row("A"), row("B", ["A"], ready=False),
                 row("C", ["A"], ready=False), row("D", ["B", "C", "E"], ready=False),
                 row("E", status="Done")]
        result = schedule(self.goal(items))
        self.assertEqual(result["flow"]["rootBlockers"], [
            {"dependencyId": "A", "blockedTargetCount": 3, "action": "IMPLEMENT",
             "reason": "CLAIM_CANDIDATE", "authority": "PROPOSAL_ONLY"}])
        self.assertNotIn("E", [r["dependencyId"] for r in result["flow"]["dependencyBlockers"]])

    def test_final_task_is_deferred_without_mutating_dependencies(self):
        items = [row("A"), row("R", priority="critical")]
        packet = self.goal(items, finalTaskIds=["R"])
        result = schedule(packet)
        self.assertEqual([a["taskId"] for a in result["assignments"]], ["A"])
        self.assertEqual(result["flow"]["deferredFinalTasks"], ["R"])
        self.assertEqual(next(a for a in result["flow"]["actions"] if a["taskId"] == "R")["reason"],
                         "GOAL_FINALIZATION_ORDER")
        packet["taskList"]["tasks"][0]["status"] = "Done"
        packet["details"]["A"]["status"] = "Done"
        self.assertEqual([a["taskId"] for a in schedule(packet)["assignments"]], ["R"])
        self.assertEqual(items[1]["dependencies"], [])

    def test_outside_goal_root_does_not_expand_scope(self):
        items = [row("A"), row("B", ["A"], ready=False), row("C", ["B"], ready=False)]
        result = schedule(self.goal(items, ["B", "C"]))
        self.assertEqual(result["assignments"], [])
        self.assertEqual(result["flow"]["rootBlockers"][0]["dependencyId"], "A")
        self.assertEqual(result["flow"]["rootBlockers"][0]["blockedTargetCount"], 2)
        self.assertEqual(result["flow"]["rootBlockers"][0]["action"], "RECONCILE_DEPENDENCY")

    def test_archived_dependency_requires_observed_terminal_view(self):
        packet = self.goal([row("A", ["OLD"])])
        self.assertEqual(schedule(packet)["assignments"], [])
        packet["dependencyViews"] = {"OLD": {**row("OLD", status="Done", archived=True), "comments": []}}
        self.assertEqual([a["taskId"] for a in schedule(packet)["assignments"]], ["A"])
        packet["dependencyViews"]["OLD"]["status"] = "In Progress"
        self.assertEqual(schedule(packet)["assignments"], [])
        packet["dependencyViews"]["OLD"]["status"] = "Done"
        packet["dependencyViews"]["OLD"]["assignees"] = ["other"]
        self.assertEqual(schedule(packet)["assignments"], [])

    def test_observed_age_prevents_starvation_within_product_priority(self):
        from multi_agent import contract_digest
        packet = self.goal([row("A"), row("B"), row("C", ["A"], ready=False)],
                           readyWaitLimitMs=1000)
        packet["agents"] = [{"id":"w","capacity":1,"skills":[]}]
        for detail in packet["details"].values():
            detail.update(description="Deliver", acceptanceCriteria=["observable"], definitionOfDone=[])
        packet["executionHints"] = {"B":{"generation":0, "contractDigest":contract_digest(packet["details"]["B"]),
                                             "evidenceRef":"host:age", "readyWaitMs":1500}}
        self.assertEqual(schedule(packet)["assignments"][0]["taskId"],"B")
        packet["taskList"]["tasks"][0]["priority"]="high"
        self.assertEqual(schedule(packet)["assignments"][0]["taskId"],"A")
        packet["taskList"]["tasks"][0]["priority"]="medium"
        packet["executionHints"]["B"]["generation"]=1
        self.assertEqual(schedule(packet)["assignments"][0]["taskId"],"A")

    def test_observed_remaining_cost_breaks_equal_rank(self):
        from multi_agent import contract_digest
        packet = self.goal([row("A"), row("B")])
        packet["agents"] = [{"id":"w","capacity":1,"skills":[]}]
        for detail in packet["details"].values():
            detail.update(description="Deliver", acceptanceCriteria=["observable"], definitionOfDone=[])
        packet["executionHints"] = {tid:{"generation":0,"contractDigest":contract_digest(packet["details"][tid]),
                                          "evidenceRef":"host:measurement","remainingCostMs":cost}
                                    for tid,cost in (("A",1000),("B",10))}
        self.assertEqual(schedule(packet)["assignments"][0]["taskId"],"B")

    def test_frontier_detects_contract_and_resource_changes_not_heartbeats(self):
        from multi_agent import PREFIX
        packet = self.goal([row("A"), row("B")])
        task = packet["details"]["A"]
        task.update(description="Deliver", acceptanceCriteria=["observable"], definitionOfDone=[])
        def append(kind, ident, **fields):
            event = dict(v=1,type=kind,id=ident,actor="worker",generation=1,
                         at="2026-11-22T11:00:00Z",claimId="c",**fields)
            task["comments"].append({"body": PREFIX+json.dumps(event)})
        append("CLAIM","c",harness="codex",resources=["repo://p/A"],leaseUntil="2026-11-22T11:30:00Z")
        first = schedule(packet)["flow"]
        append("HEARTBEAT","h",leaseUntil="2026-11-22T11:40:00Z")
        packet["authorityRevision"]="a"*40
        self.assertEqual(schedule(packet)["flow"]["frontierDigest"],first["frontierDigest"])
        append("ACQUIRE_SCOPES","s",resources=["test://p/build"],evidenceRef="host:resource")
        second = schedule(packet)["flow"]
        self.assertNotEqual(second["frontierDigest"],first["frontierDigest"])
        self.assertEqual(second["goalDigest"],first["goalDigest"])
        self.assertEqual(second["authorityRevision"],"a"*40)
        task["description"]="Changed requirement"
        self.assertNotEqual(schedule(packet)["flow"]["frontierDigest"],second["frontierDigest"])

    def test_preserve_specialist(self):
        packet = self.goal([row("A"), row("B", requiredSkills=["rust"])])
        packet["agents"] = [{"id": "a", "capacity": 1, "skills": ["rust"]},
                            {"id": "z", "capacity": 1, "skills": []}]
        self.assertEqual([(a["taskId"], a["agentId"]) for a in schedule(packet)["assignments"]],
                         [("A", "z"), ("B", "a")])


if __name__ == '__main__': unittest.main()
