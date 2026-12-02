#!/usr/bin/env python3
"""Run one explicitly authorized local, interruptible check; never publish or certify."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import time
import xml.etree.ElementTree as ET

from execution_preflight import contained, require


def now_ms():
    return time.monotonic_ns() // 1_000_000


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                     ensure_ascii=False, allow_nan=False).encode()).hexdigest()


def write_state(path, value):
    temp = path.with_suffix(".tmp")
    with temp.open("w", encoding="utf-8") as stream:
        json.dump(value, stream, sort_keys=True)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temp, path)


def group_alive(pid):
    try:
        os.killpg(pid, 0)
        return True
    except ProcessLookupError:
        return False
    except PermissionError:
        return True


def stop_group(process, deadline_ms):
    """Only a group created by this invocation. Detached descendants unsupported."""
    for sig, until in ((signal.SIGTERM, min(deadline_ms, now_ms() + 200)),
                       (signal.SIGKILL, deadline_ms)):
        try:
            os.killpg(process.pid, sig)
        except ProcessLookupError:
            pass
        while now_ms() < until:
            process.poll()
            if not group_alive(process.pid):
                return True
            time.sleep(min(0.02, max(0, until - now_ms()) / 1000))
    process.poll()
    return not group_alive(process.pid)


def junit(path, minimum):
    """One fresh nonempty report; no DTD and no silent skipped tests."""
    if not path.is_file() or path.stat().st_size > 8 * 1024 * 1024:
        return None
    data = path.read_bytes()
    if b"<!DOCTYPE" in data.upper() or b"<!ENTITY" in data.upper():
        return None
    try:
        root = ET.fromstring(data)
    except ET.ParseError:
        return None
    if root.tag not in {"testsuite", "testsuites"}:
        return None
    cases = list(root.iter("testcase"))
    failed = sum(c.find("failure") is not None or c.find("error") is not None for c in cases)
    skipped = sum(c.find("skipped") is not None for c in cases)
    return {"executed": len(cases) - skipped, "failed": failed, "skipped": skipped,
            "sufficient": len(cases) - skipped >= minimum and not failed and not skipped}


def validate_spec(root, spec, *, require_cwd=True):
    require(isinstance(spec, dict) and set(spec) == {"argv", "cwd", "timeoutMs", "oracle", "prerequisites"},
            "invalid local check")
    argv = spec["argv"]
    require(isinstance(argv, list) and 0 < len(argv) <= 256 and
            all(isinstance(a, str) and a and "\0" not in a for a in argv), "invalid argv")
    cwd = contained(root, spec["cwd"])
    if require_cwd:
        require(cwd.is_dir(), "working directory missing")
    timeout = spec["timeoutMs"]
    require(type(timeout) is int and timeout > 0, "positive timeout required")
    oracle = spec["oracle"]
    require(isinstance(oracle, dict) and oracle.get("kind") in {"exit-code", "junit"}, "invalid oracle")
    if oracle["kind"] == "exit-code":
        require(set(oracle) == {"kind"}, "invalid exit-code oracle")
        report = None
    else:
        require(set(oracle) == {"kind", "path", "minExecuted"} and type(oracle["minExecuted"]) is int
                and oracle["minExecuted"] > 0, "invalid report oracle")
        report = contained(root, oracle["path"])
    return cwd, report


def run(root, spec, directory, deadline_ms, cleanup_ms, *, on_tick=None):
    """Host must authorize argv/inputs and confirm no daemonizing/external effects.

    deadline_ms is absolute monotonic time including cleanup. Return observed
    process/report outcome, never authenticate a product guarantee.
    """
    require(os.name == "posix", "POSIX process groups required")
    require(type(cleanup_ms) is int and 100 <= cleanup_ms <= 5000, "invalid cleanup reserve")
    root = Path(root).resolve(strict=True)
    cwd, report = validate_spec(root, spec)
    directory = Path(directory).resolve()
    require(not directory.is_relative_to(root), "receipts must be outside project")
    directory.mkdir(mode=0o700, parents=False, exist_ok=False)
    state = directory / "receipt.json"
    started = now_ms()
    stop_at = min(deadline_ms, started + spec["timeoutMs"]) - cleanup_ms
    receipt = {"specDigest": digest(spec), "startedMs": started, "status": "LAUNCHING",
               "pid": None, "returncode": None, "report": None, "runtimeVerified": False}
    def finish(status, reason):
        receipt.update(status=status, reason=reason, elapsedMs=now_ms() - started)
        write_state(state, receipt)
        return receipt
    if stop_at <= started:
        return finish("BLOCKED", "insufficient time including cleanup")
    if report is not None and report.exists():
        return finish("BLOCKED", "report already exists; require fresh report path")
    process = None
    interrupt = [False]
    def interrupted(*_):
        interrupt[0] = True
    handlers = {sig: signal.signal(sig, interrupted) for sig in (signal.SIGTERM, signal.SIGINT)}
    try:
        write_state(state, receipt)
        try:
            with (directory / "output.log").open("xb") as output:
                process = subprocess.Popen(spec["argv"], cwd=cwd, stdin=subprocess.DEVNULL,
                                           stdout=output, stderr=subprocess.STDOUT, start_new_session=True)
        except OSError:
            return finish("BLOCKED", "process could not start")
        receipt.update(status="RUNNING", pid=process.pid)
        write_state(state, receipt)
        reason = None
        while True:
            rc = process.poll()
            if rc is not None:
                break
            if interrupt[0] or now_ms() >= stop_at:
                reason = "operator signal" if interrupt[0] else "validation deadline"
                break
            if on_tick is not None and on_tick(process.pid, stop_at) == "CANCEL":
                reason = "budget or resource decision"
                break
            try:
                process.wait(timeout=min(0.1, max(0, stop_at - now_ms()) / 1000))
            except subprocess.TimeoutExpired:
                pass
        if reason is not None or group_alive(process.pid):
            if not stop_group(process, min(deadline_ms, stop_at + cleanup_ms)):
                return finish("UNKNOWN", "process group not confirmed terminal; retain reservation")
            receipt["returncode"] = process.poll()
            if report is not None:
                receipt["report"] = junit(contained(root, spec["oracle"]["path"]), spec["oracle"]["minExecuted"])
                if receipt["report"] and receipt["report"]["failed"]:
                    return finish("FAIL", "failure observed before cancellation")
            return finish("CANCELLED" if reason else "BLOCKED", reason or "lingering process group")
        receipt["returncode"] = process.returncode
        if report is not None:
            receipt["report"] = junit(contained(root, spec["oracle"]["path"]), spec["oracle"]["minExecuted"])
        if process.returncode != 0 or (receipt["report"] and receipt["report"]["failed"]):
            return finish("FAIL", "nonzero exit or reported failure")
        if report is not None and not (receipt["report"] and receipt["report"]["sufficient"]):
            return finish("BLOCKED", "missing, empty, skipped or invalid test report")
        return finish("PASS", "declared local oracle satisfied")
    finally:
        if process is not None and group_alive(process.pid):
            # Never silently leave an owned group running on an exceptional path.
            clean = stop_group(process, min(deadline_ms, now_ms() + cleanup_ms))
            if receipt["status"] in {"RUNNING", "LAUNCHING"}:
                finish("BLOCKED" if clean else "UNKNOWN", "exceptional termination")
        for sig, handler in handlers.items():
            signal.signal(sig, handler)
