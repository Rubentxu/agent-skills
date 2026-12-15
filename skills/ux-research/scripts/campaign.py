#!/usr/bin/env python3
"""Run the optional NextDraw campaign from any directory. No model dependencies on host."""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time

import ux_host
from ux_lab import write_json
import ux_results
import ux_target

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "lab/lab.sh"
FINAL = ("REVIEW", "PARTIAL", "BLOCKED", "CANCELLED")
CASES = json.loads((ROOT / "examples/nextdraw-cases.json").read_text(encoding="utf-8"))


def progress(out, state, phase, **extra):
    write_json(out / "status.json", dict(state=state, phase=phase, unit=out.name, **extra))


def invoke_lab(cmd, env, log):
    # Let the shell's EXIT trap collect evidence and remove its pod before we finish.
    with subprocess.Popen(cmd, env=env, stdout=log, stderr=subprocess.STDOUT,
                          start_new_session=True) as child:
        try:
            return child.wait()
        except KeyboardInterrupt:
            if child.poll() is None:
                try:
                    os.killpg(child.pid, signal.SIGTERM)
                    child.wait(timeout=70)
                except ProcessLookupError:
                    pass
                except subprocess.TimeoutExpired:
                    child.kill()
            raise


class Campaign:
    def __init__(self, out, options, host):
        self.out, self.options, self.host = out, options, host
        self.samples = ux_host.Samples(bool(host["gpu"]))
        self.site = None
        self.data = dict(schema_version=1, host=host, options=options, runs=[], target=None,
                         model=os.getenv("UX_MODEL", "qwen3-vl:4b"))

    def step(self, name, scope, mode, action=None, *, skip=None, job=None):
        row = dict(id=name, scope=scope, mode=mode)
        self.data["runs"].append(row)
        if skip:
            row.update(state="BLOCKED", reason=skip)
            return False
        progress(self.out, "RUNNING", name)
        self.samples.phase = name
        start = time.monotonic()
        path = self.out / name
        with (self.out / (name + ".log")).open("w") as log:
            try:
                if action:
                    action(log)
                    row["state"] = "PASS"
                else:
                    cmd = ["bash", LAB, mode]
                    if scope == "nextdraw":
                        cmd += ["site", self.site]
                        if job:
                            task = self.out / (name + ".json")
                            write_json(task, job)
                            cmd.append(task)
                    elif job:
                        cmd.append("combined")
                    env = dict(os.environ, UX_RUN_DIR=str(path), UX_WAIT_GPU="1",
                               UX_LAB_STEPS=str(self.options["steps"]))
                    code = invoke_lab(cmd, env, log)
                    row["exit"] = code
                    if scope == "setup":
                        row["state"] = "PASS" if code == 0 else "ERROR"
                    else:
                        row.update(ux_results.read_result(path, mode, code, job))
            except (OSError, ValueError, TypeError, KeyError, subprocess.SubprocessError,
                    ux_target.BadZipFile) as exc:
                print(exc, file=log)
                row.update(state="ERROR", reason=type(exc).__name__)
            finally:
                row["seconds"] = round(time.monotonic() - start, 2)
                row.setdefault("state", "CANCELLED")
        return row["state"] in ("PASS", "REVIEW")

    def execute(self, tmp):
        opts = self.options
        if self.host["rootless_cgroups"] != "true v2":
            self.step("host", "setup", "podman", skip="need_rootless_cgroups_v2")
            return

        def target(log):
            self.site, self.data["target"] = ux_target.prepare(Path(opts["source"]), tmp, log, opts["prepare"])

        if not self.step("target", "setup", "nextdraw", target):
            return
        if opts["prepare"] and not self.step("worker", "setup", "prepare"):
            return
        if not self.step("playwright", "demo", "smoke"):
            return
        planner = not opts["prepare"] or self.step("planner", "setup", "planner")
        demo = json.loads((ROOT / "examples/lab-combined.json").read_text())
        vision = self.step("qwen", "demo", "vision", job=demo, skip=None if planner else "planner")
        hybrid = False
        if not opts["cpu"]:
            gpu = self.step("gpu", "setup", "gpu", skip=None if self.host["gpu"] else "nvidia_unavailable")
            if gpu and opts["prepare"]:
                gpu = self.step("weights", "setup", "prepare-dexter")
            pointer = self.step("pointer", "demo", "compare", skip=None if gpu else "gpu_setup")
            hybrid = self.step("hybrid", "demo", "dexter", job=demo,
                               skip=None if pointer and planner else "pointer_or_planner")
        # Give each planner the same first task, independent histories and no reference solution.
        # A failed task with valid interaction evidence can still yield useful first-use data.
        def exercised(name):
            return any(row["id"] == name and row.get("exercised") for row in self.data["runs"])
        modes = {"vision": vision or exercised("qwen")}
        if not opts["cpu"]:
            modes["dexter"] = hybrid or exercised("hybrid")
        for key, goal in CASES.items():
            task = dict(task=goal, expect=None)
            if key == "A":
                selected = modes.copy()
            else:
                mode = "dexter" if modes.get("dexter") and (hybrid or not modes["vision"]) else "vision"
                selected = {mode: modes[mode]}
            for mode, ready in selected.items():
                self.step(key + "-" + mode, "nextdraw", mode, job=task, skip=None if ready else "no_control")
                row = self.data["runs"][-1]
                if row["state"] in ("BLOCKED", "ERROR"):
                    modes[mode] = False
        self.step("control", "nextdraw", "proof")

    def run(self):
        self.samples.sample()
        self.samples.thread.start()
        state = "BLOCKED"
        try:
            with tempfile.TemporaryDirectory(prefix="ux-site-", dir=self.out) as temp:
                self.execute(Path(temp))
            rows = self.data["runs"]
            if any(r["scope"] == "nextdraw" and r["state"] in ("PASS", "REVIEW", "INCONCLUSIVE") for r in rows):
                state = "REVIEW" if all(r["state"] in ("PASS", "REVIEW") for r in rows) else "PARTIAL"
        except KeyboardInterrupt:
            state = "CANCELLED"
        finally:
            self.data.update(state=state, resources=self.samples.finish())
            write_json(self.out / "samples.json", self.samples.rows)
            ux_results.render(self.out, self.data)
            progress(self.out, state, "finished", review=self.data["review"], gaps=self.data["gaps"])
        return 0 if state == "REVIEW" else 1


def worker(out):
    def interrupted(*_):
        raise KeyboardInterrupt
    signal.signal(signal.SIGTERM, interrupted)
    if (out / "status.json").exists() and json.loads((out / "status.json").read_text())["state"] != "QUEUED":
        raise ValueError("El trabajo ya se ha iniciado")
    options = json.loads((out / "options.json").read_text())
    progress(out, "RUNNING", "doctor")
    try:
        return Campaign(out, options, ux_host.doctor(options["cpu"])).run()
    except Exception as exc:
        progress(out, "BLOCKED", "worker", reason=type(exc).__name__)
        raise


def launch(args):
    source = (args.source or ux_target.discover(Path.cwd())).resolve(strict=True)
    state = Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local/state").resolve()
    parent = state / "ux-research/campaigns"
    if source.is_dir() and parent.is_relative_to(source):
        raise ValueError("Elige XDG_STATE_HOME fuera del proyecto")
    parent.mkdir(parents=True, exist_ok=True)
    prefix = datetime.now(timezone.utc).strftime("ux-%Y%m%dT%H%M%SZ-")
    out = Path(tempfile.mkdtemp(prefix=prefix, dir=parent))
    write_json(out / "options.json", dict(source=str(source), prepare=args.prepare, cpu=args.cpu, steps=args.steps))
    print(out, flush=True)
    if not args.background:
        return worker(out)
    progress(out, "QUEUED", "systemd")
    # Keep the caller's toolchain. Do not copy arbitrary secrets into the service.
    keys = ("PATH", "UX_MODEL", "DEXTER_GPU", "MIN_FREE_MIB", "MAX_GPU_PERCENT",
            "XDG_STATE_HOME", "WASM_OPT", "WASM_BINDGEN", "CARGO_HOME", "RUSTUP_HOME")
    env = [f"--setenv={key}={os.environ[key]}" for key in keys if key in os.environ]
    try:
        subprocess.run(["systemd-run", "--user", "--collect", "--unit=" + out.name,
                        "--property=Nice=10", "--property=CPUWeight=20", "--property=IOWeight=20",
                        "--property=TimeoutStopSec=90s", *env, sys.executable, Path(__file__).resolve(),
                        "_worker", out], check=True)
    except (OSError, subprocess.SubprocessError):
        progress(out, "BLOCKED", "systemd", reason="dispatch_failed")
        raise
    return 0


def status(out, wait):
    while True:
        state = json.loads((out / "status.json").read_text())
        if not wait or state["state"] in FINAL:
            print(json.dumps(state))
            return int(state["state"] in FINAL and state["state"] != "REVIEW")
        time.sleep(5)
        # Re-read after the unit disappears to avoid racing its final atomic write.
        if ux_host.query("systemctl", "--user", "is-active", out.name) is None:
            current = json.loads((out / "status.json").read_text())
            if current["state"] not in FINAL:
                print(json.dumps(dict(state="UNKNOWN", phase=current["phase"], unit=out.name)))
                return 2


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="command", required=True)
    doctor = subs.add_parser("doctor", help="inspect local capabilities without installing")
    doctor.add_argument("--cpu", action="store_true")
    run = subs.add_parser("run", help="run a campaign against a trusted local NextDraw build")
    run.add_argument("--source", type=Path, help="checkout, distribution ZIP or extracted package")
    run.add_argument("--prepare", action="store_true", help="allow isolated builds, images and weights")
    run.add_argument("--cpu", action="store_true", help="omit GPU and Dexter")
    run.add_argument("--background", action="store_true", help="one transient user unit")
    run.add_argument("--steps", type=int, default=14, choices=range(1, 21))
    for cmd in ("status", "wait", "_worker"):
        subs.add_parser(cmd).add_argument("out", type=Path)
    args = parser.parse_args()
    try:
        if args.command == "doctor":
            print(json.dumps(ux_host.doctor(args.cpu), indent=2, ensure_ascii=False))
            return 0
        if args.command == "run":
            return launch(args)
        if args.command == "_worker":
            return worker(args.out)
        return status(args.out, args.command == "wait")
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    sys.exit(main())
