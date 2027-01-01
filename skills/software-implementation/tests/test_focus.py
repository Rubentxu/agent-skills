import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from focus import window


class FocusTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(tmp.name)
        self.file = Path("a.rs")
        self.file.write_text("// header\nfn foo() {\n  detail();\n}\nfn bar() {}\n")
        self.binary = Path.cwd() / "tool"
        self.binary.touch()
        self.session = Path("session")
        mock = patch("design_signals.run_json")
        self.run = mock.start()
        self.addCleanup(mock.stop)
        self.symbols = [dict(kind="function", name=name, line=line)
                        for name, line in [("foo", 2), ("bar", 5)]]
        self.run.return_value = {"data": dict(state="unknown", result=dict(
            schema_version="cognicode.goal.inspect/v1", file="a.rs", symbols=self.symbols))}

    def query(self, name="foo", **kwargs):
        return window(self.file, name, self.binary, session=self.session, **kwargs)

    def test_overlap_cross_symbol_and_continuation(self):
        first = self.query(lines=2)
        self.assertIn("state=unknown cache=miss window=2-3 next=2", first)
        self.assertIn("3\t  detail();", first)
        self.assertEqual(self.query(offset=1).splitlines()[1:], ["4\t}", "5\tfn bar() {}"])
        self.assertIn("already-seen", self.query("bar"))
        self.assertIn("past-eof", self.query(offset=4))
        self.run.assert_called_once()
        self.assertNotIn("detail", next(self.session.iterdir()).read_text())
        self.assertEqual(self.session.stat().st_mode & 0o077, 0)

    def test_uncommitted_source_producer_and_workspace(self):
        self.query()
        self.file.write_text("changed\nfn foo() {}\n")
        self.assertIn("2\tfn foo()", self.query())
        self.binary.write_text("new binary")
        self.assertIn("cache=miss", self.query())
        self.file = self.file.absolute()
        self.session = self.session.absolute()
        self.run.return_value["data"]["result"]["file"] = str(self.file)
        os.chdir("..")
        self.assertIn("cache=miss", self.query())
        self.assertEqual(self.run.call_count, 4)

    def test_ambiguous_absent_and_stale(self):
        self.symbols.append(dict(kind="function", name="foo", line=4))
        self.assertIn("limit=ambiguous", self.query())
        self.assertIn("limit=absent", self.query("missing"))
        self.file.write_text("header\nfn foobar() {}\n")
        self.symbols.pop()
        self.assertIn("limit=stale-anchor", self.query())
        self.file.write_text("header\n")
        self.assertIn("limit=stale-anchor", self.query())

    def test_failure_does_not_poison_session(self):
        self.run.side_effect = subprocess.TimeoutExpired("inspect", 30)
        self.assertIn("inspect-failed", self.query())
        self.run.side_effect = None
        self.assertIn("cache=miss", self.query())

    def test_changed_during_inspection(self):
        def change(*args):
            self.file.write_text("new")
            return self.run.return_value
        self.run.side_effect = change
        self.assertIn("source-changed", self.query())
        self.assertFalse(list(self.session.iterdir()))

    def test_long_lines_and_untrusted_text(self):
        self.file.write_text("header\nfn foo() {\x1b" + "x" * 10000)
        result = self.query()
        self.assertIn("[cut]", result)
        self.assertNotIn("\x1b", result)
        self.assertLess(len(result), 500)

    def test_unsafe_inputs(self):
        self.session.mkdir(mode=0o700)
        self.session.chmod(0o755)
        with self.assertRaises(ValueError):
            self.query()
        with self.assertRaises(ValueError):
            window(self.file, "foo", Path("tool"))
        with self.assertRaises(ValueError):
            window(Path(__file__), "foo", self.binary)
        self.run.assert_not_called()

    def test_failed_state_does_not_emit_source(self):
        self.run.return_value["data"]["state"] = "failed"
        result = self.query()
        self.assertIn("state=failed", result)
        self.assertIn("limit=", result)
        self.assertNotIn("detail", result)

    def test_cli_partial_replay(self):
        self.binary.write_text(
            "#!/bin/sh\necho '{\"state\":\"unknown\",\"result\":{"
            "\"schema_version\":\"cognicode.goal.inspect/v1\",\"file\":\"a.rs\","
            "\"symbols\":[{\"kind\":\"function\",\"name\":\"foo\",\"line\":2}]}}'\n")
        self.binary.chmod(0o700)
        def cli(*args):
            return subprocess.check_output([
                sys.executable, "-B", ROOT / "scripts/focus.py", "--file", self.file,
                "--cognicode", self.binary, "--symbol", "foo", *args], text=True)
        args = ["--session", self.session]
        self.assertIn("detail", cli(*args))
        self.assertIn("already-seen", cli(*args))
        self.assertEqual(cli("--offset", "1", "--lines", "1").splitlines()[1:], ["3\t  detail();"])
        self.assertEqual(cli("--offset", "-1", "--lines", "1").splitlines()[1:], ["1\t// header"])

    def test_negative_offset_intersects_and_resumes(self):
        before = self.query(offset=-4, lines=3)
        self.assertIn("limit=before-start", before)
        self.assertEqual(len(before.splitlines()), 1)
        clipped = self.query(offset=-4, lines=4)
        self.assertIn("window=1-1 next=0", clipped)
        self.assertEqual(clipped.splitlines()[1:], ["1\t// header"])
        self.assertIn("window=2-3 next=2", self.query(offset=0, lines=2))
        prior = self.query("bar", offset=-3, lines=2)
        self.assertIn("window=2-3 next=-1 already-seen", prior)
        self.assertEqual(self.query("bar", offset=-1, lines=1).splitlines()[1:], ["4\t}"])
        self.run.assert_called_once()
