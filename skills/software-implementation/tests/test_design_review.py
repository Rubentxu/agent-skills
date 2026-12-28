import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from design_review import function_checks
from design_signals import advisory, compare, guard_scan, inspect


class ProviderTest(unittest.TestCase):
    @patch("design_signals.run_json")
    def test_guard_partial_and_scope(self, run):
        row = dict(file_path="a.rs", rule_id="my-rule", line=3, provenance="Ungrounded")
        report = dict(analyzer_version="0.27.5", source_digest="x", pack_digest="y",
                      profile="sample", coverage={}, summary={"unsupported": 1},
                      unsupported=["other"], observations=[row, dict(row, file_path="b.rs")])
        run.return_value = dict(data=report, exit=3)
        scan = guard_scan("/guard", "existing.json", {"my-rule": "mixed-units"}, ["a.rs"])
        self.assertEqual(scan["exit"], 3)
        self.assertEqual([x["signal"] for x in scan["observations"]], ["mixed-units"])
        self.assertEqual(scan["unsupported"], ["other"])
        old = dict(guard=scan, findings=[])
        new = dict(guard=dict(scan, pack_digest="other"), findings=[dict(source="guard", signal="mixed-units")])
        self.assertEqual(compare(old, new), dict(guard_context="not-comparable", new_candidates=[]))

    @patch("design_signals.run_json")
    def test_wrong_file_is_not_evidence(self, run):
        run.return_value = dict(data={"result": dict(schema_version="cognicode.goal.inspect/v1", file="wrong")})
        self.assertIn("error", advisory(inspect, "a", "/tool"))

    def test_symbol_evidence_stays_separate(self):
        plan = dict(functions=[dict(path="a", name="decode", count=1)])
        for rows, status in (([], "REVIEW"), ([dict(name="decode")], "OBSERVED")):
            data = dict(cognicode={"a": dict(state="unknown", functions=rows)})
            self.assertEqual(function_checks(plan, data)[0]["status"], status)
        self.assertEqual(function_checks(plan, dict(cognicode={}))[0]["status"], "NOT_RUN")

    def test_shift_is_not_new(self):
        row = dict(source="local", path="a", signal="repeated-work", line=5)
        self.assertFalse(compare(dict(guard={}, findings=[row]),
                                 dict(guard={}, findings=[dict(row, line=26)]))["new_candidates"])


class ReviewTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.repo = self.root / "repo"
        self.repo.mkdir()
        self.file = self.repo / "a.test.ts"
        self.file.write_text("readFileSync(path)")
        for cmd in ("init -q", "add .", "-c user.name=test -c user.email=test@example.org commit -qm base"):
            subprocess.run(["git", *cmd.split()], cwd=self.repo, check=True)
        self.session = ROOT / "examples/fast-path.json"
        self.before = self.root / "before"
        self.plan = self.root / "plan"
        self.intent = self.root / "intent"
        self.intent.write_text(json.dumps(dict(scope=[self.file.name], why="avoid source coupling",
            test="real invocation", checks=[dict(path=self.file.name, literal="readFileSync", count=0)])))

    def cli(self, *args, error=False):
        proc = subprocess.run([sys.executable, "-B", ROOT / "scripts/design_review.py", *args],
                              cwd=self.repo, text=True, capture_output=True)
        if error:
            self.assertNotEqual(proc.returncode, 0)
            return
        self.assertEqual(proc.returncode, 0, proc.stderr)
        return json.loads(proc.stdout)

    def test_roundtrip(self):
        data = self.cli("before", self.session, self.file.name, "--cognicode", "/missing/provider")
        self.assertEqual(data["session"]["signals"], ["source-text-test"])
        self.assertIn("error", data["providers"]["cognicode"][self.file.name])
        self.assertEqual(data["providers"]["guard"]["state"], "NOT_RUN")
        self.before.write_text(json.dumps(data))
        self.plan.write_text(json.dumps(self.cli("decide", self.before, self.intent)))
        self.file.write_text("readFileSync(other)")
        self.assertEqual(self.cli("after", self.plan)["failed"], [0])
        self.file.write_text("invoke()")
        self.assertEqual(self.cli("after", self.plan)["status"], "MATCH")
        (self.repo / "other").touch()
        self.assertEqual(self.cli("after", self.plan)["outside"], ["other"])
        self.cli("decide", self.before, self.intent, error=True)
        subprocess.run(["git", "-c", "user.name=test", "-c", "user.email=test@example.org",
                        "commit", "-qam", "another"], cwd=self.repo, check=True)
        self.assertEqual(self.cli("after", self.plan)["status"], "STALE")

    def test_scope_and_authority(self):
        self.cli("before", self.session, "../intent", error=True)
        session = self.root / "session"
        session.write_text(json.dumps(dict(json.loads(self.session.read_text()), authority="unknown")))
        self.cli("before", session, self.file.name, error=True)
