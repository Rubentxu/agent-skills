import json
import runpy
import tempfile
import unittest
from pathlib import Path

api = runpy.run_path(str(Path(__file__).parents[1] / "scripts/check_review.py"))
digest = api["digest"]


class ReviewTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / "trace").write_bytes(b"observed")
        self.contract = b'{"required":["ui"],"expected":{"ui":"saved"}}'
        self.row = dict(id="ui", status="PASS", observed="saved", file="trace",
                        sha256=digest(b"observed"), valid_accepted=True,
                        defect_rejected=True, improvement_accepted=True)
        self.report = dict(contract=digest(self.contract), candidate="revision",
                           author="A", reviewer="B", results=[self.row])

    def check(self):
        api["check"](self.contract, json.dumps(self.report).encode(), self.root, "revision")

    def test_complete(self):
        self.check()

    def test_unresolved(self):
        for state in ("NOT_RUN", "INVALID", "FAIL", "INCONCLUSIVE", "REVIEW_REQUIRED", "SKIP"):
            self.row["status"] = state
            with self.subTest(state=state), self.assertRaises(ValueError):
                self.check()

    def test_bad_rows(self):
        for key, value in (("id", "other"), ("valid_accepted", False),
                           ("defect_rejected", 1), ("improvement_accepted", False),
                           ("observed", " "), ("sha256", "stale"), ("file", "../outside")):
            before = self.row[key]
            self.row[key] = value
            with self.subTest(key=key), self.assertRaises((ValueError, OSError)):
                self.check()
            self.row[key] = before

    def test_wrong_scope(self):
        for key, value in (("contract", "changed"), ("reviewer", "A"),
                           ("candidate", "old"), ("results", []),
                           ("results", [self.row, self.row])):
            before = self.report[key]
            self.report[key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.check()
            self.report[key] = before

    def test_duplicate_keys(self):
        with self.assertRaises(ValueError):
            api["check"](self.contract, b'{"results":[],"results":[]}', self.root, "revision")

    def test_tampering(self):
        (self.root / "trace").write_bytes(b"modified")
        with self.assertRaises(ValueError):
            self.check()

    def test_unbound_expectation(self):
        self.contract = b'{"required":["ui"],"expected":{}}'
        self.report["contract"] = digest(self.contract)
        with self.assertRaises(ValueError):
            self.check()
