#!/usr/bin/env python3
"""Opt-in local Backlog.md mutation adapter for gate_optimizer proposals."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import time

LABEL = "delivery:optional-optimization"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                     ensure_ascii=False, allow_nan=False).encode()).hexdigest()


def apply(packet, cli, guard, checkpoint, planner):
    """Host holds the existing exclusive board-write authority; no new lock/ledger."""
    proposal = packet["proposal"]
    if proposal is None or proposal.get("mode") == "disabled":
        return {"status": "NO_PROPOSAL", "blocking": False}
    require(proposal.get("mode") in {"suggest", "auto-optional", "campaign"}
            and proposal.get("blocking") is False and proposal.get("userSelectable") is True
            and proposal.get("label") == LABEL, "invalid optional proposal")
    key = proposal.get("dedupeKey")
    require(isinstance(key, list) and len(key) == 4 and
            all(isinstance(s, str) and 0 < len(s) <= 256 for s in key), "invalid dedupe key")
    tag = "delivery:optimization:" + digest(key)
    selected = packet.get("userSelected") is True
    automatic = (proposal["mode"] in {"auto-optional", "campaign"}
                 and proposal.get("creationCandidate") is True and packet.get("autoCreationApproved") is True)
    if not (selected or automatic):
        return {"status": "SUGGEST_ONLY", "dedupeLabel": tag, "blocking": False}
    for k in ("authorityRef", "exclusiveWriterRef", "evidenceRef"):
        require(isinstance(packet.get(k), str) and 0 < len(packet[k]) <= 256, "missing authority or evidence")
    require(packet.get("corroborated") is True and packet.get("historicalReview") == "clear",
            "confirm comparable signal and review archived/draft identities")
    board = packet["board"]
    require(isinstance(board, dict) and set(board) == {"statuses", "defaultStatus", "terminalStatus", "config"},
            "observed board configuration required")
    require(board["defaultStatus"] != board["terminalStatus"] and board["config"] == {
            "autoCommit": False, "remoteOperations": False, "bypassGitHooks": False, "onStatusChange": False},
            "automatic local path requires no Git or callback side effects")
    budget = proposal.get("targetMs")
    require(type(budget) is int and budget > 0, "invalid target budget")
    def result(status, **extra):
        value = {"status": status, "dedupeLabel": tag, "blocking": False, "dispatchAuthorized": False, **extra}
        checkpoint(value)
        return value
    def list_matches():
        response = json.loads(cli(["task", "list", "--labels", tag, "--json"]))
        rows = response.get("tasks")
        require(response.get("kind") == "task-list" and response.get("schemaVersion") == 1
                and isinstance(rows, list) and response.get("nextSkip") is None
                and response.get("total", len(rows)) == len(rows), "incomplete task-list")
        require(all(isinstance(t, dict) and tag in t.get("labels", []) and LABEL in t.get("labels", [])
                    for t in rows), "unexpected label filter result")
        return rows
    def view(tid):
        require(isinstance(tid, str) and tid and not tid.startswith("-"), "invalid task identity")
        response = json.loads(cli(["task", "view", tid, "--json"]))
        task = response.get("task")
        require(response.get("kind") == "task-view" and response.get("schemaVersion") == 1
                and isinstance(task, dict) and task.get("id") == tid and tag in task.get("labels", [])
                and LABEL in task.get("labels", []), "task-view mismatch")
        return task
    mutation = False
    try:
        guard()
        rows = list_matches()
        if len(rows) > 1:
            return result("DUPLICATE_CONFLICT", taskIds=[r.get("id") for r in rows])
        if rows:
            task = view(rows[0]["id"])
            if task.get("archived") is not False or task.get("status") == board["terminalStatus"]:
                return result("HISTORY_REVIEW", taskId=task["id"])
            # Never append to an active writer's task. Returning the ID allows
            # the owner to adopt the evidence via the existing notes workflow.
            return result("EXISTS", taskId=task["id"], evidenceRef=packet["evidenceRef"])
        title = proposal.get("title")
        require(isinstance(title, str) and 0 < len(title) <= 200 and not title.startswith("-"), "invalid title")
        operation = {**board, "kind": "board-operation", "schemaVersion": 1, "operation": "create",
                     "duplicateReview": "clear", "authorized": True,
                     "newTask": {"title": title, "status": board["defaultStatus"],
                                 "description": f"Optional gate optimization; target {budget} ms. Evidence: {packet['evidenceRef']}. Not a release dependency.",
                                 "acceptanceCriteria": proposal["acceptance"]}}
        planned = planner(operation)
        argv = planned.get("suggestedArgv")
        require(planned.get("decision") == "AUTHORIZED_ACTION" and isinstance(argv, list)
                and argv[:3] == ["backlog", "task", "create"], "board planner did not allow create")
        guard()
        result("CREATE_REQUESTED", evidenceRef=packet["evidenceRef"])
        mutation = True
        cli(argv[1:] + ["--labels", LABEL + "," + tag, "-a", ""])
        rows = list_matches()
        require(len(rows) == 1, "creation result not unique")
        task = view(rows[0]["id"])
        require(task.get("archived") is False and task.get("status") == board["defaultStatus"]
                and task.get("dependencies") == [] and task.get("assignees") == [], "unexpected new task state")
        return result("CREATED", taskId=task["id"], evidenceRef=packet["evidenceRef"])
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError):
        return result("RECONCILE_WRITE" if mutation else "INSPECT_MORE")


def main():
    from board_crud import plan
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packet", type=Path)
    parser.add_argument("checkpoint", type=Path)
    parser.add_argument("--approved-digest", required=True)
    args = parser.parse_args()
    require(args.packet.stat().st_size <= 262144, "packet too large")
    packet = json.loads(args.packet.read_text())
    require(digest(packet) == args.approved_digest, "approved packet changed")
    root = Path(packet["root"]).resolve(strict=True)
    config = (root / packet["configPath"]).resolve(strict=True)
    require(config.is_relative_to(root) and config.is_file(), "configuration path not in authority checkout")
    executable = Path(packet["backlogExecutable"]).resolve(strict=True)
    require(executable.is_file(), "native CLI required")
    limit = packet["budgetMs"]
    require(type(limit) is int and 0 < limit <= 30000, "bounded optional write budget required")
    deadline = time.monotonic() + limit / 1000
    def cli(argv):
        remaining = deadline - time.monotonic()
        require(remaining > 0, "optional write budget exhausted")
        response = subprocess.run([str(executable), *argv], cwd=root, stdin=subprocess.DEVNULL,
                                  capture_output=True, timeout=remaining, check=True)
        require(len(response.stdout) <= 1024 * 1024, "oversized native output")
        return response.stdout.decode()
    def guard():
        require(hashlib.sha256(config.read_bytes()).hexdigest() == packet["configDigest"], "configuration changed")
    require(not args.checkpoint.resolve().is_relative_to(root), "private checkpoint outside checkout required")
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
    print(json.dumps(apply(packet, cli, guard, checkpoint, plan)))


if __name__ == "__main__":
    main()
