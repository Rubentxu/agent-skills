#!/usr/bin/env python3
"""Bounded adoption of an existing PipelineK service/2 run; never starts runs."""
from __future__ import annotations

import argparse
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import socket
import stat
import struct
import time

SCHEMA = "pipelinek.service/2"
MAX_LINE = 64 * 1024


def require(ok, message):
    if not ok:
        raise ValueError(message)


def now():
    return time.monotonic_ns() // 1_000_000


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                     ensure_ascii=False, allow_nan=False).encode()).hexdigest()


class Service:
    def __init__(self, path, peer_uid, token):
        self.path = Path(path)
        require(self.path.is_absolute() and not self.path.is_symlink(), "absolute socket required")
        require(type(peer_uid) is int and peer_uid >= 0, "expected peer UID required")
        require(isinstance(token, str) and 0 < len(token) <= 512, "service credential missing or invalid")
        self.peer_uid, self.token = peer_uid, token
        self.identity = self.socket_identity()

    def socket_identity(self):
        info = self.path.lstat()
        require(stat.S_ISSOCK(info.st_mode), "not a service socket")
        return info.st_dev, info.st_ino

    def ask(self, op, deadline, **args):
        require(self.socket_identity() == self.identity, "service endpoint replaced")
        request = json.dumps({"schema": SCHEMA, "op": op, "auth": self.token, **args}).encode() + b"\n"
        require(len(request) <= MAX_LINE, "request too large")
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as conn:
            def remaining():
                seconds = (deadline - now()) / 1000
                if seconds <= 0:
                    raise TimeoutError("service deadline")
                conn.settimeout(seconds)
            remaining()
            conn.connect(str(self.path))
            require(hasattr(socket, "SO_PEERCRED"), "Linux peer credentials required")
            _, uid, _ = struct.unpack("3i", conn.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, 12))
            require(uid == self.peer_uid and self.socket_identity() == self.identity, "service identity changed")
            remaining()
            conn.sendall(request)
            data = bytearray()
            while b"\n" not in data:
                remaining()
                chunk = conn.recv(min(4096, MAX_LINE + 1 - len(data)))
                if not chunk:
                    raise ValueError("incomplete service response")
                data.extend(chunk)
                require(len(data) <= MAX_LINE, "oversized service response")
        reply = json.loads(data.split(b"\n", 1)[0])
        require(isinstance(reply, dict) and reply.get("schema") == SCHEMA, "incompatible service protocol")
        require(reply.get("kind") == "answer" and isinstance(reply.get("result"), dict),
                "service refused or returned unreadable answer")
        return reply["result"]


def watch(packet, service, evaluate, checkpoint, *, clock=now, wait=time.sleep):
    """Host verifies authority and exclusive control of this whole run (no concurrent resume).

    A service/2 cancel is run-scoped, not a fencing-token CAS. Never use it
    for a mixed pipeline or one whose ownership can change concurrently.
    """
    require(isinstance(packet, dict) and set(packet) == {"governor", "checkId", "runId", "ownerId",
            "attempt", "fencingToken", "productVersion", "clock", "cleanupMs", "runDeadlineMs",
            "authorityRef", "exclusiveRunControl", "socket", "peerUid"}, "invalid watch packet")
    for key in ("checkId", "runId", "ownerId", "productVersion", "authorityRef"):
        require(isinstance(packet[key], str) and 0 < len(packet[key]) <= 256, "invalid run identity")
    require(packet["exclusiveRunControl"] is True, "exclusive run control required")
    for key in ("attempt", "fencingToken", "cleanupMs", "runDeadlineMs"):
        require(type(packet[key]) is int and packet[key] >= 0, "invalid run number")
    cleanup = packet["cleanupMs"]
    require(100 <= cleanup <= 30000, "bounded cleanup reserve required")
    payload = copy.deepcopy(packet["governor"])
    evaluate(payload)
    obs, policy = payload["observation"], payload["policy"]
    cid, run_id = packet["checkId"], packet["runId"]
    active = [r for r in obs["checks"] if r["status"] in {"RUNNING", "CANCEL_REQUESTED", "UNKNOWN"}]
    require(len(active) == 1 and active[0]["id"] == cid and active[0]["status"] == "RUNNING"
            and active[0]["operationRef"] == "pipelinek:" + run_id and active[0]["cancelSafe"] is True,
            "adopt exactly one owned cancellable native run")
    row = active[0]
    start = packet["clock"]["startedMs"]
    require(type(start) is int and 0 <= start <= clock() and clock() - start >= obs["elapsedMs"],
            "invalid objective clock")
    remaining_delivery = obs["deliveryRemainingMs"]
    require(type(remaining_delivery) is int, "delivery estimate required")
    deadline = min(packet["runDeadlineMs"], start + policy["validationBudgetMs"],
                   start + policy["deliveryBudgetMs"] - max(policy["deliveryReserveMs"], remaining_delivery))
    cut_at = deadline - cleanup
    initial = clock()
    estimate = row["remainingMs"]
    cancel_requested = False
    def record(action, native=None, decision=None):
        # Never grant PASS, release reservations or publish from a wire result.
        result = {"action": action, "runId": run_id, "checkId": cid,
                  "operationRef": row["operationRef"], "native": native, "decision": decision,
                  "elapsedMs": clock() - start, "keepReservation": True, "cancelRequested": cancel_requested,
                  "authorized": False, "runtimeVerified": False}
        checkpoint(result)
        return result
    def inspect(until):
        state = service.ask("run.state", until, runId=run_id)
        if state.get("state") == "terminal":
            require(state.get("attempt") == packet["attempt"] and type(state.get("at")) is int
                    and state.get("outcome") in {"succeeded", "failed", "unstable", "aborted", "cancelled", "other"},
                    "invalid or foreign terminal")
            return {k: state[k] for k in ("state", "attempt", "at", "outcome")}
        holder = state.get("leaseHolder", {})
        require(state.get("state") == "running" and state.get("attempt") == packet["attempt"]
                and state.get("fencingToken") == packet["fencingToken"] and isinstance(holder, dict)
                and holder.get("ownerId") == packet["ownerId"]
                and holder.get("fencingToken") == packet["fencingToken"] and holder.get("alive") is True,
                "run ownership or state changed")
        return {"state": "running", "attempt": state["attempt"], "fencingToken": state["fencingToken"]}
    try:
        if clock() >= deadline:
            return record("RECONCILE_OPERATION")
        version = service.ask("version", min(deadline, clock() + 1000))
        require(version.get("productVersion") == packet["productVersion"], "product version changed")
        while clock() < deadline:
            state = inspect(min(deadline, clock() + 1000))
            if state["state"] == "terminal":
                return record("TERMINAL_OBSERVED", state)
            obs["elapsedMs"] = clock() - start
            spent = clock() - initial
            row["remainingMs"] = (max(0, estimate - spent) if estimate is not None and spent < estimate
                                  else max(0, deadline - clock()))
            decision = evaluate(payload)
            cut = clock() >= cut_at or (decision["action"] == "CANCEL_CHECKS" and cid in decision["checkIds"])
            if cut:
                # Persist intent before the mutation. A lost reply is uncertainty,
                # not permission to repeat the cancel or relaunch the check.
                cancel_requested = True
                record("CANCEL_REQUESTED", state, decision)
                reply = service.ask("run.cancel", deadline, runId=run_id, reason="Authorized validation budget")
                require(reply.get("runId") == run_id and reply.get("outcome") in {"cancelled", "already-cancelled"}
                        and type(reply.get("terminalAtMs")) is int, "invalid cancel receipt")
                terminal = inspect(deadline)
                require(terminal["state"] == "terminal" and terminal["outcome"] == "cancelled"
                        and terminal["at"] == reply["terminalAtMs"], "cancellation not confirmed by durable state")
                return record("TERMINAL_OBSERVED", terminal, decision)
            if decision["action"] != "OBSERVE_ACTIVE":
                return record("HANDOFF_REQUIRED", state, decision)
            wait(max(0, min(500, cut_at - clock())) / 1000)
        return record("RECONCILE_OPERATION")
    except (OSError, ValueError, KeyError, TypeError):
        # No raw service error/credential enters the receipt.
        return record("RECONCILE_OPERATION")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packet", type=Path)
    parser.add_argument("checkpoint", type=Path)
    parser.add_argument("--governor", type=Path, required=True)
    parser.add_argument("--approved-digest", required=True)
    parser.add_argument("--credential-env", required=True)
    args = parser.parse_args()
    require(args.packet.stat().st_size <= 1024 * 1024, "packet too large")
    packet = json.loads(args.packet.read_text())
    require(digest(packet) == args.approved_digest, "approved packet changed")
    require(packet["clock"]["bootId"] == Path("/proc/sys/kernel/random/boot_id").read_text().strip(), "clock boot changed")
    require(not args.checkpoint.exists(), "existing checkpoint requires reconciliation")
    args.checkpoint.mkdir(mode=0o700)
    path = args.checkpoint / "state.json"
    def checkpoint(result):
        temp = path.with_suffix(".tmp")
        with temp.open("w") as stream:
            json.dump(result, stream, sort_keys=True)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp, path)
    spec = importlib.util.spec_from_file_location("budget_governor", args.governor)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    service = Service(packet["socket"], packet["peerUid"], os.environ.get(args.credential_env))
    print(json.dumps(watch(packet, service, module.evaluate, checkpoint), sort_keys=True))


if __name__ == "__main__":
    main()
