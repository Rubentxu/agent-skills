#!/usr/bin/env python3
"""Budgeted adoption of a Fabric v1 run through an existing authenticated client."""
from __future__ import annotations

import argparse
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import time

from pipelinek_budget import digest, now, require

SERVICE = "pipelinek.fabric.control.v1.FabricControl/"


def watch(packet, rpc, evaluate, checkpoint, *, clock=now, wait=time.sleep):
    """No start/reexecution, no release, no inferred fencing from the Fabric API."""
    payload = copy.deepcopy(packet["governor"])
    evaluate(payload)
    obs, policy = payload["observation"], payload["policy"]
    cid, rid = packet["checkId"], packet["runId"]
    require(isinstance(rid, str) and 0 < len(rid) <= 256, "invalid run identity")
    require(packet.get("exclusiveRunControl") is True and isinstance(packet.get("authorityRef"), str)
            and packet["authorityRef"].strip(), "host must verify exclusive whole-run authority")
    active = [r for r in obs["checks"] if r["status"] in {"RUNNING", "CANCEL_REQUESTED", "UNKNOWN"}]
    require(len(active) == 1 and active[0]["id"] == cid and active[0]["status"] == "RUNNING"
            and active[0]["operationRef"] == "fabric:" + rid and active[0]["cancelSafe"] is True,
            "adopt exactly one owned cancellable native run")
    row = active[0]
    start = packet["clock"]["startedMs"]
    require(type(start) is int and 0 <= start <= clock() and clock() - start >= obs["elapsedMs"], "invalid clock")
    reserve, native_deadline, delivery = packet["cleanupMs"], packet["runDeadlineMs"], obs["deliveryRemainingMs"]
    require(type(reserve) is int and 100 <= reserve <= 30000 and type(native_deadline) is int
            and type(delivery) is int and delivery >= 0, "bounded native and cleanup deadlines required")
    deadline = min(native_deadline, start + policy["validationBudgetMs"],
                   start + policy["deliveryBudgetMs"] - max(policy["deliveryReserveMs"], delivery))
    initial, estimate = clock(), row["remainingMs"]
    sent = False
    accepted = False
    def record(action, state=None, decision=None):
        value = {"action": action, "runId": rid, "checkId": cid, "operationRef": row["operationRef"],
                 "native": state, "decision": decision, "cancelRequested": sent, "cancelAccepted": accepted,
                 "elapsedMs": clock() - start, "keepReservation": True, "authorized": False, "runtimeVerified": False}
        checkpoint(value)
        return value
    try:
        while clock() < deadline:
            reply = rpc("GetRun", {"runId": rid}, min(deadline, clock() + 2000))
            run = reply.get("run")
            require(isinstance(run, dict) and run.get("runId") == rid and "refused" not in reply,
                    "unknown, refused or mismatched run")
            state = run.get("state")
            require(isinstance(state, dict) and len(state) == 1, "unrecognized run state")
            phase, = state
            if phase == "terminal":
                terminal = state[phase]
                outcome = terminal.get("outcome")
                require(isinstance(outcome, dict) and len(outcome) == 1 and
                        next(iter(outcome)) in {"success", "unstable", "failure", "interrupted"}, "unknown terminal")
                return record("TERMINAL_OBSERVED", {"phase": phase, "outcome": next(iter(outcome))})
            if phase in {"lost", "waiting"}:
                return record("RECONCILE_OPERATION", {"phase": phase})
            require(phase in {"queued", "starting", "running", "awaitingCapacity"}, "unknown state")
            obs["elapsedMs"] = clock() - start
            spent = clock() - initial
            row["remainingMs"] = max(0, estimate - spent) if estimate is not None and spent < estimate else max(0, deadline - clock())
            decision = evaluate(payload)
            cut = clock() >= deadline - reserve or (decision["action"] == "CANCEL_CHECKS" and cid in decision["checkIds"])
            if not sent and cut:
                sent = True
                record("CANCEL_REQUESTED", {"phase": phase}, decision)
                answer = rpc("CancelRun", {"runId": rid, "reason": "Authorized validation budget"}, deadline)
                require(answer.get("acceptedRunId") == rid and "rejected" not in answer, "cancel not accepted")
                accepted = True
                record("CANCEL_ACCEPTED", {"phase": phase}, decision)
                # Accepted is not terminal. Observe the same run, never send a second cancel.
            elif not sent and decision["action"] != "OBSERVE_ACTIVE":
                return record("HANDOFF_REQUIRED", {"phase": phase}, decision)
            wake = deadline if sent else deadline - reserve
            wait(max(0, min(1000, wake - clock())) / 1000)
        return record("RECONCILE_OPERATION")
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError):
        return record("RECONCILE_OPERATION")


def grpcurl_client(packet):
    """Optional existing grpcurl + pinned descriptor; mandatory verified mTLS."""
    transport = packet["transport"]
    require(set(transport) == {"executable", "endpoint", "descriptor", "descriptorSha256", "ca", "cert", "key"},
            "invalid mTLS transport")
    paths = {k: Path(transport[k]).resolve(strict=True) for k in ("executable", "descriptor", "ca", "cert", "key")}
    require(all(p.is_file() for p in paths.values()), "native client, descriptor and mTLS files required")
    require(hashlib.sha256(paths["descriptor"].read_bytes()).hexdigest() == transport["descriptorSha256"], "descriptor changed")
    endpoint = transport["endpoint"]
    require(isinstance(endpoint, str) and endpoint and not endpoint.startswith("-") and not any(c.isspace() for c in endpoint), "invalid endpoint")
    def rpc(method, request, deadline):
        require(method in {"GetRun", "CancelRun"}, "unexpected operation")
        seconds = (deadline - now()) / 1000
        require(seconds > 0, "native deadline")
        proc = subprocess.run([str(paths["executable"]), "-max-time", str(seconds), "-protoset", str(paths["descriptor"]),
                               "-cacert", str(paths["ca"]), "-cert", str(paths["cert"]), "-key", str(paths["key"]),
                               "-d", "@", endpoint, SERVICE + method], input=json.dumps(request).encode(),
                              capture_output=True, timeout=seconds, check=True)
        require(len(proc.stdout) <= 1024 * 1024, "native response too large")
        return json.loads(proc.stdout)
    return rpc


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packet", type=Path)
    parser.add_argument("checkpoint", type=Path)
    parser.add_argument("--governor", type=Path, required=True)
    parser.add_argument("--approved-digest", required=True)
    args = parser.parse_args()
    require(args.packet.stat().st_size <= 1024 * 1024, "packet too large")
    packet = json.loads(args.packet.read_text())
    require(digest(packet) == args.approved_digest, "approved packet changed")
    require(packet["clock"]["bootId"] == Path("/proc/sys/kernel/random/boot_id").read_text().strip(), "clock boot changed")
    args.checkpoint.mkdir(mode=0o700, exist_ok=False)
    def checkpoint(value):
        path = args.checkpoint / "state.json"
        tmp = path.with_suffix(".tmp")
        with tmp.open("w") as stream:
            json.dump(value, stream, sort_keys=True)
            stream.flush()
            import os
            os.fsync(stream.fileno())
        tmp.replace(path)
    spec = importlib.util.spec_from_file_location("budget_governor", args.governor)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    print(json.dumps(watch(packet, grpcurl_client(packet), module.evaluate, checkpoint)))


if __name__ == "__main__":
    main()
