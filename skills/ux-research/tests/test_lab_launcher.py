"""Run the real Bash entry points with local stand-ins, never a container engine."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "lab"


@unittest.skipUnless(shutil.which("bash") and os.name == "posix", "requires Bash")
class Launcher(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.log = self.root / "calls"
        self.site = self.root / "static site"
        self.site.mkdir()
        (self.site / "index.html").write_text("demo")
        self.job = self.root / "my task.json"
        self.job.write_text('{"task":"Try","expect":null}')
        self.env = dict(PATH=f'{self.root}:{os.environ["PATH"]}', HOME=str(self.root),
                        XDG_STATE_HOME=str(self.root), LOG=str(self.log))
        # Stub every service CLI, including on machines with real models.
        for tool, body in {
            "id": "echo 1000",
            "systemd-run": 'printf "%s\\n" "$@" > "$LOG"',
            "nvidia-smi": 'echo "${SAMPLE:-11420, 10}"',
            "sleep": "exit 0",
            "podman": """echo "$*" >>"$LOG"
case "$1" in
  info) echo true;;
  pod) if [[ $2 = create ]]; then echo our-pod; fi;;
  create|run) echo our-container;;
  wait) echo "${STATUS:-0}";;
esac""",
        }.items():
            stub = self.root / tool
            stub.write_text("#!/usr/bin/env bash\n" + body + "\n")
            stub.chmod(0o700)

    def invoke(self, *args, code=0, **env):
        self.log.write_text("")
        proc = subprocess.run(["bash", LAB / "lab.sh", *args], cwd=self.root, env={**self.env, **env},
                              text=True, capture_output=True, timeout=12)
        self.assertEqual(proc.returncode, code, proc.stderr)
        return self.log.read_text()

    def test_build_context_and_devbox_match_lab(self):
        worker = (LAB / "Worker.Containerfile").read_text()
        self.assertNotIn("Rubentxu/agent-skills", worker)
        for line in worker.splitlines():
            if line.startswith("COPY "):
                for path in line.split()[1:-1]:
                    self.assertTrue(list(ROOT.glob(path)), path)
        manifest = json.loads((LAB / "devbox.json").read_text())
        for name, script in manifest["shell"]["scripts"].items():
            self.assertEqual(script, "bash lab.sh " + name)
        for name in ("prepare", "prepare-dexter"):
            self.assertIn("--ignorefile", self.invoke(name))
        self.assertIn("ollama pull test:v1", self.invoke("planner", UX_MODEL="test:v1"))
        self.assertIn("nvidia.com/gpu=0", self.invoke("gpu"))

    def test_cpu_uses_isolated_network_and_no_gpu(self):
        calls = self.invoke("vision", "site", self.site, self.job, STATUS="1", code=1)
        for required in ("--network=none --share=net", "--unsetenv=DISPLAY", "--unsetenv=WAYLAND_DISPLAY",
                         "--pull=never", "OLLAMA_NO_CLOUD=1", "--site", "pod rm -f our-pod"):
            self.assertIn(required, calls)
        for forbidden in ("--device", "--privileged", "--demo", "pull ", "--network=host", "DISPLAY=:"):
            self.assertNotIn(forbidden, calls)
        rc, = (self.root / "ux-research/runs").glob("*/exit-code.txt")
        self.assertEqual(rc.read_text().strip(), "1")
        self.assertEqual(rc.parent.stat().st_mode & 0o077, 0)

    def test_background_preserves_paths_and_does_not_run_inline(self):
        for name, mode in (("background", "dexter"), ("background-vision", "vision")):
            lines = self.invoke(name, "site", self.site, self.job, UX_MODEL="test:v1").splitlines()
            self.assertEqual(lines[-4:], [mode, "site", str(self.site), str(self.job)])
            self.assertIn("--setenv=UX_MODEL=test:v1", lines)
            self.assertNotIn("pod create", " ".join(lines))

    def test_no_fallback_to_fixture_for_bad_site(self):
        self.assertEqual(self.invoke("vision", code=2), "")
        self.assertEqual(self.invoke("smoke", "site", self.root, self.job, code=2), "")
        (self.site / "link").symlink_to(self.job)
        self.assertEqual(self.invoke("dexter", "site", self.site, self.job, code=2), "")

    def test_deterministic_comparison_has_no_planner(self):
        self.assertIn("--demo", self.invoke("smoke"))
        calls = self.invoke("compare", "site", self.site, self.job)
        self.assertIn("--url http://127.0.0.1:8080/", calls)
        self.assertIn("--providers playwright dexter", calls)
        self.assertNotIn("ollama", calls)

    def test_gpu_wait_and_invalid_telemetry(self):
        self.assertNotIn("pod create", self.invoke("dexter", "demo", UX_WAIT_GPU="1", SAMPLE="N/A", code=2))
        ready = self.invoke("dexter", "demo", UX_WAIT_GPU="1", DEXTER_GPU="1")
        self.assertIn("--device nvidia.com/gpu=1", ready)
        self.assertIn("ux_lab.py dexter", ready)

    def test_campaign_privacy_and_budget(self):
        out = self.root / "private run"
        calls = self.invoke("dexter", "combined", UX_RUN_DIR=str(out), UX_LAB_STEPS="14")
        self.assertIn("--steps 14", calls)
        self.assertIn("lab-combined.json", calls)
        self.assertEqual((out / "exit-code.txt").read_text().strip(), "0")
        self.invoke("dexter", "demo", UX_RUN_DIR=str(out), code=1)
        self.assertEqual((out / "exit-code.txt").read_text().strip(), "0")
        calls = self.invoke("proof", "site", self.site)
        self.assertIn("ux_proof.py", calls)
        self.assertNotIn("ollama", calls)
        self.assertNotIn("job.json", calls)
        self.assertNotIn("pod create", self.invoke("compare", UX_WAIT_GPU="1", SAMPLE="N/A", code=2))
