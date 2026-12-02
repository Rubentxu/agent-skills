import importlib.util
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("resource_snapshot", ROOT / "scripts/resource_snapshot.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class ResourceTests(unittest.TestCase):
    def test_missing_and_cgroup_ancestor_limit(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            proc, cg = p / "proc", p / "cg"
            (proc / "self").mkdir(parents=True)
            cg.mkdir()
            (proc / "meminfo").write_text("MemAvailable: 8192 kB\n")
            self.assertIsNone(module.snapshot(proc, cg)["effectiveMemAvailableBytes"])
            (cg / "cgroup.controllers").touch()
            child = cg / "work"
            child.mkdir()
            (proc / "self/cgroup").write_text("0::/work\n")
            (cg / "memory.max").write_text("4194304")
            (cg / "memory.current").write_text("3145728")
            (cg / "cpu.max").write_text("100000 100000")
            (child / "memory.max").write_text("max")
            (child / "memory.current").write_text("1048576")
            (child / "cpu.max").write_text("max 100000")
            s = module.snapshot(proc, cg)
            self.assertEqual(s["effectiveMemAvailableBytes"], 1048576)
            self.assertEqual(s["visibleCpuQuota"], 1.0)
            self.assertEqual(module.classify(s, 10, 30, 2), "CRITICAL")
            self.assertEqual(module.classify(s, 10, 30, 0), "UNKNOWN")
            self.assertIsNone(module.snapshot(proc, cg, str(p))["cgroup"])

    def test_pressure_not_cpu_utilization(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "cpu.pressure"
            p.write_text("some avg10=40.00 avg60=2.00 avg300=0.00 total=123\n")
            self.assertEqual(module.pressure(p)["some"]["avg10"], 40)
            s = {"effectiveMemAvailableBytes": None, "hostPressure": {"cpu": module.pressure(p)},
                 "cgroup": None}
            self.assertEqual(module.classify(s, 10, 30, 0), "SATURATED")
            with self.assertRaises(ValueError):
                module.classify(s, 40, 20, 0)


if __name__ == "__main__":
    unittest.main()
