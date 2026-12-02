import hashlib
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from instruction_audit import audit, resolve, plan, compare
from affordances import affordances


def entry(name, text, scope=".", discovery="applicable"):
    return {"path": name, "text": text, "scope": scope, "discovery": discovery,
            "digest": hashlib.sha256(text.encode()).hexdigest()}


def inventory():
    return {"schemaVersion": 1, "kind": "instruction-inventory", "project": "demo",
            "revision": "rev", "coverage": "partial", "pathsComplete": False,
            "files": [entry("AGENTS.md", "- Preserve secrets\n[missing](other.md)"),
                      entry("src/AGENTS.md", "- Preserve secrets", "src"),
                      entry("src/AGENTS.override.md", "Rule", "src", "unknown")],
            "targets": ["src/x.py", "src2/y.py"], "knownPaths": []}


class InstructionAuditTests(unittest.TestCase):
    def test_partial_and_duplicates(self):
        findings = audit(inventory())["findings"]
        self.assertTrue(any(f["smell"] == "IA-07" and f["status"] == "UNKNOWN" for f in findings))
        self.assertTrue(any(f["smell"] == "IA-03" for f in findings))

    def test_scoped_resolution(self):
        targets = resolve(inventory())["targets"]
        self.assertEqual(len(targets[0]["applicable"]), 2)
        self.assertEqual(targets[0]["unresolved"], ["src/AGENTS.override.md"])
        self.assertEqual(len(targets[1]["applicable"]), 1)

    def test_wrong_digest(self):
        data = inventory()
        data["files"][0]["text"] += "changed"
        with self.assertRaises(ValueError):
            audit(data)

    def test_policy_conservation(self):
        rule = {"id": "p", "source": "AGENTS.md", "sourceDigest": "a" * 64,
                "scope": ".", "rule": "Preserve secrets"}
        data = {"schemaVersion": 1, "kind": "instruction-plan", "project": "demo",
                "revision": "rev", "policies": [rule], "dispositions": []}
        self.assertEqual(plan(data)["missing"], ["p"])
        data["dispositions"] = [{"id": "p", "action": "REMOVE", "target": "none",
                                  "semanticChange": True, "authorityApproved": False,
                                  "evidence": "candidate"}]
        self.assertEqual(plan(data)["pendingAuthority"], ["p"])
        diff = compare({"schemaVersion": 1, "kind": "instruction-comparison",
                        "project": "demo", "before": [rule], "after": []})
        self.assertEqual(diff["changes"][0]["changes"], ["POLICY_REMOVED"])

    def test_router_no_corpus(self):
        state = {"intent": "align-agents", "project": "demo", "basis": "observed",
                 "corpus": "absent", "read_authorized": True, "input_ready": True,
                 "mode": "apply"}
        out = affordances(state)
        self.assertEqual(out["decision"], "PROPOSE_ONLY")
        self.assertTrue(any(x.get("operation", {}).get("command") == "plan" for x in out["_links"]))
        state["read_authorized"] = False
        self.assertEqual(affordances(state)["decision"], "INSPECT_MORE")


if __name__ == "__main__":
    unittest.main()
