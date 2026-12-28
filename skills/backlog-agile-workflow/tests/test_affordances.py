import importlib.util
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("backlog_agile_router", ROOT / "scripts/affordances.py")
router = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = router
spec.loader.exec_module(router)


def state(intent="triage", mode="read", task=None, config=None, **kwargs):
    d = {"intent": intent, "cli": "available", "project": "initialized", "basis": "observed",
         "mode": mode, "task": task if task is not None else {"id": "TASK-7", "isReady": True,
                                                       "archived": False},
         "config": config if config is not None else {"autoCommit": False, "remoteOperations": False,
                                                      "bypassGitHooks": False, "onStatusChange": False}}
    d.update(kwargs)
    return d


class RouterTests(unittest.TestCase):
    def test_prevention_is_implementation_guidance_only(self):
        for intent, available, expected in (("execute", ["software-implementation"], True),
                                             ("execute", [], False), ("verify", ["software-implementation"], False)):
            result = router.affordances(state(intent=intent, available_skills=available))
            hints = [x for x in result["_links"] if x.get("skill_id") == "software-implementation"]
            self.assertEqual(len(hints), int(expected))
            if hints:
                self.assertIn("preventiva", hints[0]["why"])


    def test_existing_home_backlog_never_falls_back_to_code_board(self):
        r=router.affordances(state(intent="execute",home_backlog="present",authority_location="legacy",
                                   available_skills=["software-knowledge"]))
        self.assertEqual(r["decision"],"DISCOVER")
        self.assertEqual(r["suggested_reads"],[])
        self.assertEqual(r["_links"][0]["rel"],"reuse-home-backlog")
        self.assertTrue(any(x.get("skill_id")=="software-knowledge" for x in r["_links"]))
        r=router.affordances(state(intent="execute",home_backlog="present",authority_location="home-repo"))
        self.assertEqual(r["decision"],"READY")
        self.assertEqual(r["execution_root"],"selected-backlog-authority")

    def test_stalled_work_routes_directly_to_recovery(self):
        o = router.affordances(state(intent="stalled-work", mode="read"))
        self.assertEqual(o["decision"], "READY")
        self.assertEqual(o["lenses"], ["flow-recovery"])
        self.assertIn("recover-delivery", [x["rel"] for x in o["_links"]])
        self.assertIn(["backlog", "task", "view", "TASK-7", "--json"], o["suggested_reads"])

    def test_stalled_work_does_not_require_cli_or_create_gate(self):
        o = router.affordances(state(intent="stalled-work", cli="missing",
                                     project="absent", task={}, mode="propose"))
        self.assertEqual(o["lenses"], ["flow-recovery"])
        self.assertEqual(o["decision"], "PROPOSE_ONLY")
        self.assertFalse(any(x["rel"] == "inspect-cli" for x in o["_links"]))

    def test_stalled_work_never_claims_automatic_write(self):
        o = router.affordances(state(intent="stalled-work", mode="apply", config={}))
        self.assertEqual(o["decision"], "PROPOSE_ONLY")
        self.assertFalse(any(x["rel"] == "propose-cli-write" for x in o["_links"]))

    def test_catalog_includes_planned_but_does_not_load_it(self):
        o = router.affordances({"intent": "catalog"})
        self.assertIn({"id": "sprint-forecast", "status": "planned"}, o["available"])
        self.assertEqual(o["_links"], [])

    def test_missing_cli_does_not_offer_install_command(self):
        o = router.affordances(state(cli="missing"))
        self.assertEqual(o["decision"], "DISCOVER")
        self.assertEqual(o["_links"][0]["rel"], "inspect-cli")
        self.assertNotIn("npx backlog ", json.dumps(o))

    def test_absent_project_never_initializes(self):
        o = router.affordances(state(project="absent", intent="capture", mode="apply"))
        self.assertEqual(o["decision"], "DISCOVER")
        self.assertFalse(any(l["rel"] == "propose-cli-write" for l in o["_links"]))

    def test_unobserved_requires_inspection(self):
        o = router.affordances(state(basis="unknown"))
        self.assertEqual(o["decision"], "INSPECT_MORE")

    def test_stale_does_not_reuse_context(self):
        o = router.affordances(state(basis="stale"))
        self.assertEqual(o["_links"][0]["rel"], "refresh-basis")

    def test_triage_is_read_only_and_loads_only_one_lens(self):
        o = router.affordances(state())
        self.assertEqual(o["decision"], "READY")
        self.assertEqual(o["lenses"], ["triage"])
        self.assertEqual(o["suggested_reads"][1], ["backlog", "task", "list", "--json"])

    def test_triage_requires_ready_when_candidate_known(self):
        o = router.affordances(state(task={"id": "TASK-2", "isReady": False}))
        self.assertEqual(o["decision"], "INSPECT_MORE")

    def test_execute_missing_readiness_metadata_is_not_a_gate(self):
        o = router.affordances(state(intent="execute", task={"id": "TASK-2"}))
        self.assertEqual(o["decision"], "READY")

    def test_execute_known_dependency_requires_real_inspection(self):
        o = router.affordances(state(intent="execute", task={"id": "TASK-2", "isReady": False}))
        self.assertEqual(o["decision"], "INSPECT_MORE")
        self.assertEqual(o["_links"][-1]["rel"], "inspect-dependencies")

    def test_execute_uses_exact_safe_task_id_without_shell(self):
        o = router.affordances(state(intent="execute"))
        self.assertEqual(o["suggested_reads"][-1], ["backlog", "task", "view", "TASK-7", "--json"])

    def test_malicious_task_id_rejected(self):
        with self.assertRaises(ValueError):
            router.affordances(state(intent="execute", task={"id": "TASK-1; rm -rf /", "isReady": True}))

    def test_archived_task_cannot_be_edited(self):
        o = router.affordances(state(intent="execute", mode="apply", task={"id": "TASK-3", "isReady": True, "archived": True}))
        self.assertEqual(o["decision"], "BLOCKED")

    def test_close_incomplete_ac_is_blocked(self):
        o = router.affordances(state(intent="close", mode="apply", task={"id": "TASK-7", "archived": False,
            "acceptanceCriteriaCount": 3, "acceptanceCriteriaCompleted": 2,
            "definitionOfDoneCount": 2, "definitionOfDoneCompleted": 2}))
        self.assertEqual(o["decision"], "BLOCKED")
        self.assertIn("complete-checklist", [x["rel"] for x in o["_links"]])

    def test_close_unknown_dod_requires_inspection(self):
        o = router.affordances(state(intent="close", mode="apply", task={"id": "TASK-7", "archived": False,
            "acceptanceCriteriaCount": 3, "acceptanceCriteriaCompleted": 3}))
        self.assertEqual(o["decision"], "INSPECT_MORE")

    def test_ready_close_does_not_execute(self):
        o = router.affordances(state(intent="close", mode="apply", task={"id": "TASK-7", "archived": False,
            "acceptanceCriteriaCount": 2, "acceptanceCriteriaCompleted": 2,
            "definitionOfDoneCount": 2, "definitionOfDoneCompleted": 2}))
        self.assertEqual(o["decision"], "PROPOSE_ONLY")
        self.assertIn("assess-delivery", [x["rel"] for x in o["_links"]])
        self.assertEqual(o["status"], "NAVIGATION_ONLY")

    def test_proposal_never_changes_task(self):
        o = router.affordances(state(intent="capture", mode="propose"))
        self.assertEqual(o["decision"], "PROPOSE_ONLY")

    def test_auto_commit_requires_side_effect_acknowledgement(self):
        config={"autoCommit": True, "remoteOperations": False, "bypassGitHooks": False, "onStatusChange": False}
        o=router.affordances(state(intent="execute", mode="apply", config=config))
        self.assertEqual(o["decision"], "BLOCKED")
        self.assertIn("autoCommit", o["warnings"][0])
        config2=router.affordances(state(intent="execute", mode="apply", config=config, effects_acknowledged=True))
        self.assertEqual(config2["decision"], "AUTHORIZED_ACTION")

    def test_callbacks_must_be_acknowledged(self):
        c={"autoCommit": False, "remoteOperations": False, "bypassGitHooks": False, "onStatusChange": True}
        self.assertEqual(router.affordances(state(intent="close", mode="apply", config=c, task={"id": "TASK-7",
            "acceptanceCriteriaCount": 0,"acceptanceCriteriaCompleted": 0,
            "definitionOfDoneCount": 0,"definitionOfDoneCompleted": 0}))['decision'], "BLOCKED")

    def test_unknown_config_fails_closed_on_write(self):
        o = router.affordances(state(intent="capture", mode="apply", config={}))
        self.assertEqual(o["decision"], "INSPECT_MORE")
        self.assertIn("inspect-configuration", [l['rel'] for l in o['_links']])

    def test_read_only_permitted_with_unknown_config(self):
        self.assertEqual(router.affordances(state(intent="capture", mode="read", config={}))['decision'], "READY")

    def test_available_skill_delegation_only(self):
        self.assertNotIn("delegate-skill", [l['rel'] for l in router.affordances(state(intent="verify"))['_links']])
        o=router.affordances(state(intent="verify",available_skills=["delivery-first-testing"]))
        self.assertEqual([l['skill_id'] for l in o['_links'] if l['rel']=="delegate-skill"], ["delivery-first-testing"])

    def test_document_code_runs_offline_without_backlog_or_install(self):
        o = router.affordances({"intent": "document-code", "basis": "observed",
                                "cli": "missing", "project": "absent", "mode": "read"})
        self.assertEqual(o["decision"], "READY")
        self.assertEqual(o["lenses"], ["code-documentation"])
        self.assertEqual(o["suggested_reads"], [])
        self.assertTrue(any(x["rel"] == "review-code-docs" for x in o["_links"]))
        self.assertFalse(any(x["rel"] == "inspect-cli" for x in o["_links"]))

    def test_document_code_never_authorizes_mutations(self):
        for mode, decision in [("read", "READY"), ("propose", "PROPOSE_ONLY"),
                               ("apply", "KEEP_AS_IS")]:
            with self.subTest(mode=mode):
                o = router.affordances(state(intent="document-code", mode=mode))
                self.assertEqual(o["decision"], decision)
                self.assertFalse(any(x["rel"] == "propose-cli-write" for x in o["_links"]))

    def test_document_code_specialist_only_if_available(self):
        base = state(intent="document-code", cli="missing", project="absent", task={})
        o = router.affordances(base)
        self.assertNotIn("delegate-skill", [x["rel"] for x in o["_links"]])
        base["available_skills"] = ["code-quality-evidence-review"]
        o = router.affordances(base)
        self.assertEqual([x["skill_id"] for x in o["_links"] if x["rel"] == "delegate-skill"],
                         ["code-quality-evidence-review"])

    def test_unknown_skill_never_emits_delegate(self):
        o=router.affordances(state(intent="execute",available_skills=["absent-tool"]))
        self.assertNotIn("delegate-skill", [l['rel'] for l in o['_links']])

    def test_no_leaked_state_between_turns(self):
        base=state(intent="capture")
        first=router.affordances(base)
        router.affordances(state(intent="execute",mode="apply"))
        self.assertEqual(first,router.affordances(base))

    def test_all_ready_lenses_exist_and_contained(self):
        for x in router._registry("lens-registry.json", "lenses"):
            if x['status'] == 'ready':
                path=(ROOT/x['playbook']).resolve()
                self.assertTrue(path.is_file())
                self.assertTrue(path.is_relative_to(ROOT.resolve()))

    def test_all_session_examples_parse(self):
        for name in ("triage.json", "close-blocked.json", "config-risk.json", "uninitialized.json", "stalled-work.json"):
            with self.subTest(name=name):
                o=router.affordances(json.loads((ROOT/"examples"/name).read_text()))
                self.assertEqual(o['status'], 'NAVIGATION_ONLY')

    def test_inputs_fail_closed_on_types(self):
        for bad in ({'mode':'write'}, {'task': {'archived': 1}}, {'config': {'autoCommit': 'yes'}},
                    {'available_skills': ['x','x']}, {'extra_field': 'unused'}):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                router.affordances({**state(), **bad})


if __name__ == '__main__':
    unittest.main()
