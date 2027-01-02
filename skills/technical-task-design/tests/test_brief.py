import json
import sys
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from brief import project


class Projection(unittest.TestCase):
    def setUp(self):
        self.d = json.loads((ROOT / "examples/plan.json").read_text(encoding="utf-8"))

    def preview(self):
        return project(self.d, "hodei-preview")

    def test_roundtrip_content(self):
        md = project(self.d)
        draft = self.preview()
        self.assertTrue(draft["previewOnly"])
        self.assertEqual(self.d["questions"], draft["openQuestions"])
        fields = draft["fields"]
        self.assertEqual(set(fields), {"title","description","acceptanceCriteria","definitionOfDoneAdd","references"})
        for group in ("anchors","steps","required","design","questions"):
            for item in self.d[group]:
                self.assertIn(item, fields["description"])
                self.assertIn(item, md)
        for c in self.d["criteria"]:
            self.assertIn(c["expect"], md)
            self.assertIn(c["reject"], fields["description"])
            self.assertIn(c["proof"], fields["description"])
            self.assertTrue(any(c["expect"] in a for a in fields["acceptanceCriteria"]))

    def test_duplicate(self):
        self.d["criteria"][1]["id"] = " ac1 "
        self.assertRaises(ValueError,self.preview)

    def test_missing_proof(self):
        self.d["criteria"][0]["proof"] = " "
        self.assertRaises(ValueError,self.preview)

    def test_dropped_field(self):
        self.d["dependencies"] = ["X"]
        self.assertRaises(ValueError,self.preview)

    def test_long_body_preserved_in_markdown(self):
        self.d["design"].append("x"*10001)
        self.assertIn("x"*10001, project(self.d))
        self.assertRaises(ValueError,self.preview)

    def test_multiline(self):
        self.d["criteria"][0]["expect"] += "\nsegundo"
        self.assertRaises(ValueError,self.preview)

    def test_missing_anchor(self):
        self.d["anchors"] = []
        self.assertRaises(ValueError,self.preview)

    def test_empty_questions(self):
        self.d["questions"] = []
        self.assertEqual(self.preview()["openQuestions"], [])
