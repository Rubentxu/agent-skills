#!/usr/bin/env python3
"""One bounded local validation slice, driven by the existing Budget Governor.
No merge, upload, publish, task mutation, daemon or automatic retry.
"""
from __future__ import annotations

import argparse
import copy
import json
import os
from pathlib import Path
import shutil

from execution_preflight import probe, require
from local_gate import digest, now_ms, run, validate_spec, write_state


def boot_id():
    return Path("/proc/sys/kernel/random/boot_id").read_text().strip()


def execute(packet, directory, approved_digest, *, advisor=None, pressure_reader=None):
    """The caller owns policy, exact command authorization, reservations and evidence.

    Local adapter is deliberately serial; external CI continues to use native
    handles. Receipts describe execution, not authenticated acceptance.
    """
    if advisor is None:
        from budget_governor import evaluate as advisor
    require(digest(packet) == approved_digest, "approved execution digest mismatch")
    require(isinstance(packet, dict) and set(packet) == {"governor", "root", "clock", "commands", "prerequisites",
                "preflightBudgetMs", "cleanupMs", "resourceThresholds"}, "invalid execution packet")
    payload = copy.deepcopy(packet["governor"])
    policy, plan, obs = (payload[k] for k in ("policy", "plan", "observation"))
    advisor(payload)  # validate all supplied observations before effects
    clock = packet["clock"]
    require(isinstance(clock, dict) and set(clock) == {"bootId", "startedMs"} and clock["bootId"] == boot_id(),
            "clock is from another boot; reconcile existing session")
    start = clock["startedMs"]
    require(type(start) is int and 0 <= start <= now_ms() and now_ms() - start >= obs["elapsedMs"],
            "invalid or reset objective clock")
    require(not any(o["status"] in {"RUNNING", "UNKNOWN", "CANCEL_REQUESTED"} for o in obs["checks"]),
            "reconcile existing operations before local execution")
    root = Path(packet["root"]).resolve(strict=True)
    commands = packet["commands"]
    pending = {o["id"] for o in obs["checks"] if o["status"] == "PENDING"}
    eligible = {c["id"] for c in plan["checks"] if c["class"] == "REQUIRED" or
                (c["class"] in {"ASSURANCE", "ADVISORY"} and
                 int(c["minProfile"][1]) <= int(policy["profile"][1]))}
    require(isinstance(commands, dict) and pending & eligible <= set(commands) <= {c["id"] for c in plan["checks"]},
            "commands must cover eligible pending checks")
    commands = {cid: spec for cid, spec in commands.items() if cid in pending & eligible}
    for spec in commands.values():
        validate_spec(root, spec, require_cwd=False)
    cleanup = packet["cleanupMs"]
    require(type(cleanup) is int and 100 <= cleanup <= 5000, "invalid cleanup reserve")
    budget = packet["preflightBudgetMs"]
    require(type(budget) is int and 0 < budget <= 60000, "bounded preflight required")
    thresholds = packet["resourceThresholds"]
    if thresholds is not None:
        require(isinstance(thresholds, dict) and set(thresholds) == {"busy", "saturated", "criticalMiB"},
                "invalid resource thresholds")
        if pressure_reader is None:
            from resource_snapshot import snapshot, classify
            def pressure_reader():
                sample = snapshot()
                return classify(sample, thresholds["busy"], thresholds["saturated"],
                                thresholds["criticalMiB"]), sample
    directory = Path(directory).resolve()
    require(not directory.is_relative_to(root), "session directory must be outside project")
    directory.mkdir(mode=0o700, parents=False, exist_ok=False)
    checkpoint = directory / "state.json"
    rows = {o["id"]: o for o in obs["checks"]}
    ordered_ids = sorted(commands)
    refs = {cid: "check-" + str(i) for i, cid in enumerate(ordered_ids)}
    receipts = {}
    original_resource_ref = obs["resourceRef"]
    def elapsed():
        obs["elapsedMs"] = now_ms() - start
    def save(decision=None):
        write_state(checkpoint, {"executionDigest": approved_digest, "clock": clock, "observation": obs,
                                "receipts": receipts, "decision": decision, "authorized": False})
    def observe_pressure():
        if pressure_reader is not None:
            measured = pressure_reader()
            sample = None
            if isinstance(measured, tuple):
                measured, sample = measured
            require(measured in {"HEALTHY", "BUSY", "SATURATED", "CRITICAL", "UNKNOWN"}, "invalid pressure")
            # Never weaken a host-observed pressure classification with a local sample.
            order = {"UNKNOWN": -1, "HEALTHY": 0, "BUSY": 1, "SATURATED": 2, "CRITICAL": 3}
            if measured == "UNKNOWN":
                if obs["pressure"] == "HEALTHY":
                    obs["pressure"] = "UNKNOWN"
            elif order[measured] > order[obs["pressure"]]:
                obs["pressure"] = measured
            resource_path = directory / "resource.json"
            write_state(resource_path, {"hostRef": original_resource_ref, "observedMs": now_ms(),
                                        "measured": measured, "effective": obs["pressure"], "sample": sample})
            obs["resourceRef"] = str(resource_path)
    def decision_now():
        elapsed()
        return advisor(payload)
    save()
    cutoff = start + min(policy["validationBudgetMs"], policy["deliveryBudgetMs"] -
                         max(policy["deliveryReserveMs"], obs["deliveryRemainingMs"] or 0))
    preflight_deadline = min(cutoff, now_ms() + budget)
    global_result = probe(root, packet["prerequisites"], preflight_deadline)
    checks = {}
    for cid in ordered_ids:
        if cid not in pending:
            continue
        spec = commands[cid]
        cwd, report = validate_spec(root, spec, require_cwd=False)
        result = probe(root, spec["prerequisites"], preflight_deadline)
        executable = spec["argv"][0]
        if "/" in executable:
            path = Path(executable) if Path(executable).is_absolute() else cwd / executable
            found = path.is_file() and os.access(path, os.X_OK)
        else:
            # Relative PATH entries are resolved in the child's cwd.
            path_env = os.pathsep.join(str(cwd / p) if not Path(p).is_absolute() else p
                                       for p in os.environ.get("PATH", "").split(os.pathsep))
            found = shutil.which(executable, path=path_env) is not None
        if not cwd.is_dir() or not rows[cid]["cancelSafe"] or not found or (report is not None and report.exists()):
            result["status"] = "BLOCKED"
        checks[cid] = result
    write_state(directory / "preflight.json", {"global": global_result, "checks": checks})
    # Host readiness is an independent condition; local probes cannot make an
    # unverified external dependency or admission observation READY.
    if obs["preflight"] == "READY":
        obs["preflight"] = global_result["status"]
    obs["preflightRef"] = str(directory / "preflight.json")
    for cid, result in checks.items():
        if result["status"] != "READY":
            rows[cid].update(status="BLOCKED", evidenceRef=obs["preflightRef"], resourceReady=False)
    observe_pressure()
    while True:
        decision = decision_now()
        save(decision)
        if decision["action"] != "RUN_CHECK":
            if decision["action"] == "RECONCILE_DESTINATION":
                for cid in decision["deferCandidates"]:
                    if rows[cid]["status"] == "PENDING":
                        rows[cid].update(status="DEFERRED", evidenceRef=str(checkpoint))
                save(decision)
            return {"decision": decision, "receipts": receipts, "observation": obs,
                    "checkpoint": str(checkpoint), "authorized": False, "runtimeVerified": False}
        cid, = decision["checkIds"]
        require(cid in pending and rows[cid]["status"] == "PENDING", "invalid launch decision")
        spec = commands[cid]
        limit = min(cutoff, now_ms() + decision["validationRemainingMs"])
        operation = directory / refs[cid]
        rows[cid].update(status="RUNNING", operationRef=str(operation / "receipt.json"), cancelSafe=True)
        save(decision)
        launched = now_ms()
        estimate = rows[cid]["remainingMs"]
        next_sample = launched + 1000
        def tick(pid, stop_at):
            nonlocal next_sample
            now = now_ms()
            if now < next_sample:
                return None
            next_sample = now + 1000
            observe_pressure()
            # A local command has no reliable percent-complete. Once the
            # estimate is exceeded use the actual remaining hard cap, not zero.
            spent = now - launched
            rows[cid]["remainingMs"] = (max(0, estimate - spent) if estimate is not None and spent < estimate
                                         else max(0, stop_at - now + cleanup))
            verdict = decision_now()
            if verdict["action"] in {"CANCEL_CHECKS", "REQUEST_DECISION", "RECONCILE_OPERATION"}:
                return "CANCEL"
            return None
        result = run(root, spec, operation, limit, cleanup, on_tick=tick)
        receipts[cid] = str(operation / "receipt.json")
        rows[cid].update(status=result["status"], evidenceRef=receipts[cid], remainingMs=0,
                         operationRef=receipts[cid] if result["status"] == "UNKNOWN" else None)
        save()
        # Never relaunch a cancelled, failed or blocked check in this slice.
        pending.remove(cid)
        if result["status"] == "CANCELLED" and (policy["overrun"] == "ask" or result["reason"] == "operator signal"):
            decision = decision_now()
            if decision["action"] not in {"TRIAGE_FAILURE", "RECONCILE_OPERATION"}:
                decision = {**decision, "action": "REQUEST_DECISION",
                            "reason": "validation interrupted; operator decision required", "checkIds": []}
            save(decision)
            return {"decision": decision, "receipts": receipts, "observation": obs,
                    "checkpoint": str(checkpoint), "authorized": False, "runtimeVerified": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("clock")
    for name in ("digest", "run"):
        p = sub.add_parser(name)
        p.add_argument("packet", type=Path)
        if name == "run":
            p.add_argument("directory", type=Path)
            p.add_argument("--approved-digest", required=True)
    args = parser.parse_args()
    if args.action == "clock":
        print(json.dumps({"bootId": boot_id(), "startedMs": now_ms()}))
        return
    require(args.packet.stat().st_size <= 1024 * 1024, "packet too large")
    packet = json.loads(args.packet.read_text())
    if args.action == "digest":
        print(digest(packet))
    else:
        print(json.dumps(execute(packet, args.directory, args.approved_digest), sort_keys=True))


if __name__ == "__main__":
    main()
