import hashlib
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from instruction_audit import audit, resolve, plan, compare, capture, profile, verify_alignment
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

    def test_target_specific_discovery(self):
        data = inventory()
        data["files"][0]["targetDiscovery"] = {"src/x.py": "shadowed"}
        targets = resolve(data)["targets"]
        self.assertEqual(targets[0]["shadowed"], ["AGENTS.md"])
        self.assertEqual(len(targets[1]["applicable"]), 1)

    def test_capture_is_explicit(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "AGENTS.md").write_text("Mandatory rule", encoding="utf-8")
            (root / "secret.txt").write_text("not an instruction", encoding="utf-8")
            data = inventory()
            data["kind"] = "instruction-capture"
            data["files"] = [{"path": "AGENTS.md", "scope": ".", "discovery": "unknown"}]
            out = capture(data, root)
            self.assertEqual(out["files"][0]["text"], "Mandatory rule")
            data["files"][0]["path"] = "secret.txt"
            with self.assertRaises(ValueError):
                capture(data, root)
            (root / "CLAUDE.md").symlink_to(root / "secret.txt")
            data["files"][0]["path"] = "CLAUDE.md"
            with self.assertRaises(ValueError):
                capture(data, root)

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

    def test_profile_preserves_adequate_architecture(self):
        data = {"schemaVersion": 1, "kind": "instruction-profile", "project": "demo",
                "signals": {"multipleRepositories": False, "distinctLocalPolicies": False,
                            "crossCuttingDomains": True, "regulatedObligations": False,
                            "existingArchitectureAdequate": True}}
        result = profile(data)
        self.assertEqual(result["profile"], "domain-driven")
        self.assertTrue(result["preserveExisting"])

    def test_alignment_mapping_and_discovery(self):
        before = inventory()
        after = inventory()
        after["revision"] = "new"
        rule = {"id": "p", "source": "AGENTS.md", "sourceDigest": before["files"][0]["digest"],
                "scope": ".", "rule": "Preserve secrets"}
        final = dict(rule, id="renamed")
        proposal = {"schemaVersion": 1, "kind": "instruction-plan", "project": "demo",
                    "revision": "rev", "policies": [rule],
                    "dispositions": [{"id": "p", "action": "KEEP", "target": "AGENTS.md",
                                      "semanticChange": False, "authorityApproved": False,
                                      "evidence": "unchanged"}]}
        data = {"schemaVersion": 1, "kind": "instruction-alignment", "project": "demo",
                "beforeInventory": before, "afterInventory": after, "plan": proposal,
                "afterPolicies": [final], "mapping": {"p": ["renamed"]}}
        result = verify_alignment(data)
        self.assertEqual(result["status"], "STRUCTURE_MATCHED")
        self.assertFalse(result["editAuthorized"])
        after["files"][0]["targetDiscovery"] = {"src/x.py": "shadowed"}
        self.assertTrue(any(x["code"] == "DISCOVERY_LOST" for x in verify_alignment(data)["issues"]))
        final["sourceDigest"] = "a" * 64
        self.assertTrue(any(x["code"] == "SOURCE_UNRESOLVED" for x in verify_alignment(data)["issues"]))
        data["mapping"] = {"p": []}
        self.assertTrue(any(x["code"] == "POLICY_LOST" for x in verify_alignment(data)["issues"]))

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
