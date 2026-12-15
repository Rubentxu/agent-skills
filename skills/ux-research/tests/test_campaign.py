"""Contracts for the campaign. No live device, downloads or browser in this suite."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import campaign
from affordances import route
import ux_host
import ux_lab
import ux_results
import ux_target


def read(path):
    return json.loads(path.read_text())


def package(path, revision="a" * 40, *, corrupt=False, extra=None, dirty=False):
    files = {"index.html": b"<canvas></canvas>", ux_target.WASM: b"wasm", **(extra or {})}
    data = dict(name="nextdraw", commit=revision, dirty=dirty, files=[
        dict(path=name, bytes=len(value), sha256=sha256(value).hexdigest())
        for name, value in files.items()])
    with ZipFile(path, "w") as archive:
        archive.writestr(ux_target.MANIFEST, json.dumps(data))
        archive.writestr(".env", b"excluded")
        for name, value in files.items():
            archive.writestr(name, b"wrong" if corrupt else value)
    return path


def frame(folder, index, **values):
    folder.mkdir(exist_ok=True, parents=True)
    name = f"frame-{index:03d}.png"
    body = str(index).encode()
    (folder / name).write_bytes(body)
    return dict(file=name, sha256=sha256(body).hexdigest(), **values)


def fake_run(cmd, env, log=None):
    """Populate the evidence contract with synthetic observations only."""
    path = Path(env["UX_RUN_DIR"])
    mode = cmd[2]
    folder = path / "run"
    code = 0
    if mode in ("smoke", "compare"):
        path.mkdir()
        results = []
        for n, provider in enumerate(["playwright", "dexter"] if mode == "compare" else ["playwright"], 1):
            sub = folder / f"{n}-{provider}"
            action = "gesture" if n == 2 else "click"
            results.append(dict(provider=provider, status="MATCHED", initial=frame(sub, 0),
                                events=[frame(sub, 1, action=action, samples=4)]))
        (path / "client.log").write_text(json.dumps(dict(source="fixture", assisted=True, results=results)))
    elif mode == "proof":
        result = dict(mode=mode, source="agent", assisted=True, status="MATCHED",
                      frames=[frame(folder, i) for i in range(5)], reload_delta=2,
                      changed_pixels=1054, during_interaction={})
        ux_lab.write_json(folder / "report.json", result)
    elif mode in ("vision", "dexter"):
        demo = cmd[3] == "combined"
        job = read(ROOT / "examples/lab-combined.json") if demo else read(cmd[-1])
        code = 0 if demo else 1
        result = dict(mode=mode, source="fixture" if demo else "agent", assisted=demo,
                      job_sha256=sha256(json.dumps(job, sort_keys=True).encode()).hexdigest(),
                      status="MATCHED" if demo else "UNVERIFIED", reason="end", during_interaction={},
                      initial=frame(folder, 0), dexter=dict(status="NEGOTIATED"),
                      events=[frame(folder, 1, action="type"),
                              frame(folder, 2, action="gesture" if mode == "dexter" else "click", samples=4)])
        ux_lab.write_json(folder / "report.json", result)
    if path.exists():
        (path / "exit-code.txt").write_text(str(code))
    return code


class CampaignTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        source = package(self.root / "source with space.zip")
        self.opts = dict(source=str(source), prepare=False, steps=14, cpu=False)
        self.host = dict(rootless_cgroups="true v2", gpu="test")
        self.out = self.root / "result"
        self.out.mkdir()
        gpu = patch.object(ux_host, "gpu", return_value="4000, 7")
        self.addCleanup(gpu.stop)
        self.gpu = gpu.start()

    def test_progressive_discovery_and_evidence_precedence(self):
        self.assertIn("Prepara y prueba NextDraw en segundo plano", (ROOT / "SKILL.md").read_text().split("---")[1])
        for change, lens in [({}, "campaign"), (dict(stage="attempted"), "campaign-review"),
                             (dict(surface="static"), "verify"), (dict(surface="recording"), "sessions"),
                             (dict(surface="unavailable"), "surface"), (dict(stage="checked"), "report"),
                             (dict(budget="exhausted"), "report")]:
            result = route(dict(schema_version=1, intent="campaign", **change))
            self.assertTrue(result["advisory"])
            self.assertEqual([link["id"] for link in result["_links"]], [lens])
        self.assertEqual(list(campaign.CASES), list("ABCDEF"))
        for goal in campaign.CASES.values():
            ux_lab.task_config(dict(task=goal, expect=None))
        ux_lab.task_config(read(ROOT / "examples/lab-combined.json"))

    def test_detect_project_and_refuse_ambiguous_neighbours(self):
        cwd = self.root / "agent-skills/skills/ux-research"
        cwd.mkdir(parents=True)
        for name in ("NextDraw", "nextdraw"):
            p = self.root / name
            (p / "scripts").mkdir(parents=True)
            (p / "package.json").write_text('{"name":"nextdraw"}')
            (p / "scripts/distribute.mjs").touch()
            if name == "NextDraw":
                self.assertEqual(ux_target.discover(cwd), p)
        with self.assertRaises(ValueError):
            ux_target.discover(cwd)
        self.assertEqual(ux_target.discover(p / "scripts"), p)

    def test_only_closed_manifest_and_no_source_tree_writes(self):
        dest = self.root / "dist"
        source = Path(self.opts["source"])
        info = ux_target.verified_site(source, dest, "a" * 40)
        self.assertFalse((dest / ".env").exists())
        self.assertEqual(info, ux_target.verified_site(dest, self.root / "copy"))
        (dest / "index.html").unlink()
        (dest / "index.html").symlink_to(source)
        with self.assertRaises(ValueError):
            ux_target.verified_site(dest, self.root / "symlink")
        for i, bad in enumerate([dict(corrupt=True), dict(extra={"../outside": b"x"}),
                                 dict(dirty=True), dict(revision="b" * 40)]):
            with self.assertRaises(ValueError):
                ux_target.verified_site(package(source, **bad), self.root / str(i), "a" * 40)
        self.assertFalse((self.root / "outside").exists())

    def exercise(self, run=fake_run):
        with patch.object(campaign, "invoke_lab", side_effect=run) as calls:
            result = campaign.Campaign(self.out, self.opts, self.host).run()
        return result, [item.args[0][2] for item in calls.call_args_list], read(self.out / "metrics.json")

    def test_full_workflow_is_review_not_an_automatic_ux_verdict(self):
        self.opts.update(prepare=True)
        rc, calls, data = self.exercise()
        self.assertEqual((rc, data["state"]), (0, "REVIEW"))
        self.assertEqual(calls[:8], ["prepare", "smoke", "planner", "vision", "gpu", "prepare-dexter",
                                    "compare", "dexter"])
        self.assertEqual(calls[8:], ["vision"] + ["dexter"] * 6 + ["proof"])
        self.assertEqual(read(self.out / "A-vision.json"), read(self.out / "A-dexter.json"))
        self.assertIsNone(read(self.out / "A-dexter.json")["expect"])
        self.assertEqual(len(data["review"]), 7)
        self.assertEqual(len(list(self.out.glob("*.md"))), 8)
        self.assertFalse(list(self.out.glob("ux-site-*")))
        self.assertEqual(read(self.out / "findings.json")["findings"], [])
        self.assertEqual(read(self.out / "status.json")["state"], "REVIEW")

    def test_cpu_offline_never_touches_gpu_or_installs(self):
        self.opts.update(cpu=True)
        self.host.update(gpu=None)
        rc, calls, data = self.exercise()
        self.assertEqual((rc, calls), (0, ["smoke"] + ["vision"] * 7 + ["proof"]))
        self.gpu.assert_not_called()
        self.assertEqual(len(data["review"]), 6)

    def test_busy_gpu_keeps_cpu_and_marks_gap(self):
        def busy(cmd, env, log):
            if cmd[2] == "compare":
                return 75
            return fake_run(cmd, env, log)
        rc, calls, data = self.exercise(busy)
        self.assertEqual((rc, data["state"]), (1, "PARTIAL"))
        self.assertNotIn("dexter", calls)
        self.assertEqual(calls.count("vision"), 7)
        self.assertIn("pointer", data["gaps"])
        self.assertIn("A-dexter", data["gaps"])

    def test_results_require_typed_text_actual_gestures_and_intact_frames(self):
        path = self.out / "test"
        fake_run(["bash", "lab", "dexter", "combined"], env=dict(UX_RUN_DIR=path))
        job = read(ROOT / "examples/lab-combined.json")
        report = path / "run/report.json"
        data = read(report)
        def state():
            return ux_results.read_result(path, "dexter", 0, job)["state"]
        self.assertEqual(state(), "PASS")
        for event, key, wrong in [(1, "samples", 0), (0, "action", "wait")]:
            altered = read(report)
            altered["events"][event][key] = wrong
            ux_lab.write_json(report, altered)
            self.assertEqual(state(), "FAIL")
            ux_lab.write_json(report, data)
        (path / "run/frame-001.png").write_bytes(b"changed")
        self.assertEqual(state(), "ERROR")

    def test_missing_host_or_fake_success_does_not_pass(self):
        self.host.update(rootless_cgroups=None)
        rc, calls, data = self.exercise()
        self.assertEqual((rc, calls, data["state"]), (1, [], "BLOCKED"))
        self.host.update(rootless_cgroups="true v2")
        rc, calls, data = self.exercise(lambda *args: 0)
        self.assertEqual((rc, calls, data["state"]), (1, ["smoke"], "BLOCKED"))
        self.assertEqual(data["runs"][-1]["state"], "ERROR")

    def test_lab_exit_status_and_cancellation(self):
        with (self.root / "log").open("w") as log:
            self.assertEqual(campaign.invoke_lab([sys.executable, "-c", "raise SystemExit(75)"],
                                                 os.environ, log), 75)
        with patch.object(subprocess, "Popen") as popen, patch.object(os, "killpg") as terminate:
            child = popen.return_value.__enter__.return_value
            child.wait.side_effect = [KeyboardInterrupt, 143]
            child.poll.return_value = None
            with self.assertRaises(KeyboardInterrupt):
                campaign.invoke_lab(["bash", "lab.sh"], {}, None)
            terminate.assert_called_once_with(child.pid, campaign.signal.SIGTERM)
            child.wait.assert_called_with(timeout=70)
            child.kill.assert_not_called()

    def test_systemd_queue_uses_absolute_paths_and_reports_dispatch_failure(self):
        args = argparse.Namespace(**dict(self.opts, source=Path(self.opts["source"])), background=True)
        with patch.dict(os.environ, XDG_STATE_HOME=str(self.root)), patch("builtins.print") as announce, \
                patch.object(subprocess, "run") as run:
            self.assertEqual(campaign.launch(args), 0)
            out = announce.call_args.args[0]
            cmd = run.call_args.args[0]
            self.assertIn("--unit=" + out.name, cmd)
            self.assertEqual(cmd[-2:], ["_worker", out])
            self.assertEqual(read(out / "status.json")["state"], "QUEUED")
            self.assertEqual(out.stat().st_mode & 0o077, 0)
            run.side_effect = OSError("no user session")
            with self.assertRaises(OSError):
                campaign.launch(args)
            self.assertEqual(read(announce.call_args.args[0] / "status.json")["state"], "BLOCKED")
