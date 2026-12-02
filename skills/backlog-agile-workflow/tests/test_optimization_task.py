import json
from pathlib import Path
import subprocess
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from optimization_task import LABEL, apply, digest


def packet():
    return {"proposal": {"mode": "suggest", "blocking": False, "userSelectable": True,
                         "label": LABEL, "dedupeKey": ["p", "gate", "V1", "release"],
                         "title": "Adjust gate", "targetMs": 5000, "acceptance": ["Preserve guarantees"]},
            "authorityRef": "test", "exclusiveWriterRef": "lease", "evidenceRef": "receipt",
            "corroborated": True, "historicalReview": "clear", "userSelected": True,
            "board": {"statuses": ["To Do", "Done"], "defaultStatus": "To Do", "terminalStatus": "Done",
                      "config": {"autoCommit": False, "remoteOperations": False,
                                 "bypassGitHooks": False, "onStatusChange": False}}}


class TaskTests(unittest.TestCase):
    def scenario(self, mode):
        p = packet()
        if mode == "suggest":
            p["userSelected"] = False
        tag = "delivery:optimization:" + digest(p["proposal"]["dedupeKey"])
        task = {"id": "TASK-1", "status": "To Do", "archived": False, "labels": [LABEL, tag],
                "dependencies": [], "assignees": []}
        rows = [task] if mode == "existing" else []
        calls, states = [], []
        def cli(argv):
            calls.append(argv)
            if argv[:2] == ["task", "list"]:
                return json.dumps({"kind": "task-list", "schemaVersion": 1, "tasks": rows})
            if argv[:2] == ["task", "view"]:
                return json.dumps({"kind": "task-view", "schemaVersion": 1, "task": task})
            self.assertEqual(argv[:2], ["task", "create"])
            self.assertEqual(states[-1]["status"], "CREATE_REQUESTED")
            self.assertEqual(argv[-4:], ["--labels", LABEL + "," + tag, "-a", ""])
            rows.append(task)
            if mode == "lost":
                raise subprocess.TimeoutExpired("backlog", 1)
            return "created"
        def planner(op):
            self.assertEqual(op["operation"], "create")
            return {"decision": "AUTHORIZED_ACTION", "suggestedArgv": ["backlog", "task", "create", "Adjust gate"]}
        return apply(p, cli, lambda: None, states.append, planner), calls

    def test_suggest_no_cli_effect(self):
        result, calls = self.scenario("suggest")
        self.assertEqual(result["status"], "SUGGEST_ONLY")
        self.assertEqual(calls, [])

    def test_create_and_verify_no_dispatch(self):
        result, calls = self.scenario("create")
        self.assertEqual(result["status"], "CREATED")
        self.assertFalse(result["dispatchAuthorized"])
        self.assertEqual(sum(c[:2] == ["task", "create"] for c in calls), 1)

    def test_existing_is_reused(self):
        result, calls = self.scenario("existing")
        self.assertEqual(result["status"], "EXISTS")
        self.assertNotIn(["task", "create"], [c[:2] for c in calls])

    def test_lost_mutation_not_retried(self):
        result, calls = self.scenario("lost")
        self.assertEqual(result["status"], "RECONCILE_WRITE")
        self.assertEqual(sum(c[:2] == ["task", "create"] for c in calls), 1)


if __name__ == '__main__':
    unittest.main()
