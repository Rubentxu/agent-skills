#!/usr/bin/env python3
"""Opt-in E2E canary for an installed, real Backlog.md CLI and local bare Git.

Creates a disposable Home Repo. Never mutates the caller's repo or uses
credentials/network. CI calls this after installing backlog.md.
"""
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from multi_agent import contract_digest, task_state
from multi_agent_scheduler import schedule

CLIENT = Path(__file__).with_name("multi_agent_cli.py")


def run(argv, cwd=None, okay=False):
    proc = subprocess.run(argv, cwd=cwd, capture_output=True, text=True, timeout=180)
    if not okay and proc.returncode:
        raise RuntimeError(f"{argv[0]} failed ({proc.returncode}): {proc.stderr[-1800:]}\n{proc.stdout[-1800:]}")
    return proc


def utc(dt):
    return dt.isoformat(timespec="seconds").replace("+00:00", "Z")


def main():
    backlog = shutil.which("backlog")
    if not backlog:
        print("SKIP: Backlog.md CLI is not installed")
        return
    with tempfile.TemporaryDirectory(prefix="backlog-coordination-live-") as temp:
        root = Path(temp)
        remote = root / "authority.git"
        home = root / "home"
        run(["git", "init", "--bare", "--initial-branch=main", str(remote)])
        run(["git", "init", "--initial-branch=main", str(home)])
        run(["git", "config", "user.name", "Coordination Canary"], home)
        run(["git", "config", "user.email", "canary@example.invalid"], home)
        run([backlog, "init", "Multiagent Canary", "--defaults", "--no-git"], home)
        run([backlog, "task", "create", "A safe test task", "-d", "Observe a live operation without duplicating effects", "--ac", "Show coordination"], home)
        run([backlog, "task", "create", "Independent task", "--ac", "Preserve resource fencing"], home)
        data = json.loads(run([backlog, "task", "list", "--json"], home).stdout)
        assert data["kind"] == "task-list" and len(data["tasks"]) == 2
        ids = {row["title"]: row["id"] for row in data["tasks"]}
        tid, other_tid = ids["A safe test task"], ids["Independent task"]
        run(["git", "add", "."], home)
        run(["git", "commit", "-m", "initialize disposable home backlog"], home)
        run(["git", "remote", "add", "origin", str(remote)], home)
        run(["git", "push", "origin", "main"], home)
        now = datetime.now(timezone.utc)
        at = utc(now)
        lease = utc(now + timedelta(minutes=30))

        def command(action, actor, eid, extra, expect_success=True, task_id=tid):
            args = [sys.executable, str(CLIENT), action, "--remote", str(remote),
                    "--ref", "main", "--backlog", backlog, "--at", at,
                    "--actor", actor, "--task", task_id, "--event-id", eid] + extra
            result = run(args, okay=True)
            if expect_success and result.returncode:
                raise AssertionError(f"{action} unexpectedly failed: {result.stderr}\n{result.stdout}")
            if not expect_success and not result.returncode:
                raise AssertionError(f"{action} unexpectedly succeeded: {result.stdout}")
            return json.loads(result.stdout or result.stderr)

        # Compare both modes on the exact same disposable authority.
        # No latency threshold: two tasks and a local remote are not a scale benchmark.
        optimized = ["--shallow-authority", "--read-jobs", "2", "--measure"]
        original_tip = run(["git", "--git-dir", str(remote), "rev-parse", "main"]).stdout.strip()
        snapshot = command("snapshot", "observer", "snapshot", [])
        assert snapshot["authorityRevision"] == original_tip and len(snapshot["details"]) == 2
        baseline = command("triage", "observer", "read-base", ["--measure"])
        accelerated = command("triage", "observer", "read-opt", optimized)
        base_timing = baseline.pop("timing")
        opt_timing = accelerated.pop("timing")
        assert baseline == accelerated and baseline["total"] == 2, (baseline, accelerated)
        assert run(["git", "--git-dir", str(remote), "rev-parse", "main"]).stdout.strip() == original_tip
        first = command("claim", "agent-a", "evt-1", ["--harness", "codex", "--claim-id", "claim-1",
                 "--lease-until", lease, "--resource", "repo://canary/src",
                 "--working-status", "In Progress"])
        assert first["result"] == "CONFIRMED", first
        command("claim", "agent-b", "evt-2", ["--harness", "claude", "--claim-id", "claim-2",
                "--lease-until", lease, "--resource", "repo://canary/src"], False)
        denied = command("claim", "agent-b", "evt-conflict-other", ["--harness", "claude",
                         "--claim-id", "claim-other", "--lease-until", lease,
                         "--resource", "repo://canary/src"] + optimized, False, task_id=other_tid)
        assert denied["result"] == "REFUSED" and "Resource scopes conflict" in denied["reason"], denied
        # Replan an actual live operation on authoritative snapshots. The local
        # process is a canary, not a native LLM worker or benchmark.
        command("acquire-scopes", "agent-a", "live-operation-reserve",
                ["--claim-id", "claim-1", "--generation", "1",
                 "--resource", "test://canary/live", "--evidence-ref", "canary:preflight"])
        def flow_packet(observation=None, previous=None):
            snapshot = command("snapshot", "observer", "flow-snapshot", [])
            packet = dict(snapshot, kind="multi-agent-plan-v1",
                          goal={"mode":"drain-backlog", "taskIds":[tid,other_tid],
                                "terminalStatuses":["Done"]},
                          resources={tid:["repo://canary/src"],other_tid:["repo://canary/other"]},
                          agents=[{"id":"free-worker","capacity":1,"skills":[]}])
            if observation is not None:
                packet["flowObservations"] = {tid:observation}
            if previous is not None:
                packet["previousFrontierDigest"] = previous
            return packet

        with subprocess.Popen([sys.executable, "-c", "import sys; sys.stdin.buffer.read(); print('complete')"],
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE) as operation:
            try:
                assert operation.poll() is None
                packet = flow_packet()
                observed = packet["details"][tid]
                state = task_state(observed)
                assert state["generation"] == 1 and "test://canary/live" in state["temporaryScopes"]
                ref = "local-process:" + str(operation.pid)
                packet["flowObservations"] = {tid:{
                    "kind":"operation-pending","generation":state["generation"],
                    "contractDigest":contract_digest(observed),"evidenceRef":ref,
                    "operationRef":ref,"resumeWhen":"process exits"}}
                projection = schedule(packet)
                assert [a["taskId"] for a in projection["assignments"]] == [other_tid], projection
                assert next(a for a in projection["flow"]["actions"] if a["taskId"]==tid)["action"] == "ADOPT_OPERATION"
                prior = projection["flow"]["frontierDigest"]
                unchanged = schedule(flow_packet(packet["flowObservations"][tid], prior))
                assert unchanged["flow"]["frontierChanged"] is False
                output, _ = operation.communicate(b"finish", timeout=10)
                assert operation.returncode == 0 and b"complete" in output
            finally:
                if operation.poll() is None:
                    operation.kill()
                    operation.communicate(timeout=10)
        command("release-scopes", "agent-a", "live-operation-clear",
                ["--claim-id", "claim-1", "--generation", "1",
                 "--resource", "test://canary/live", "--resources-clear",
                 "--evidence-ref", "canary:observed-process-exit"])
        next_projection = schedule(flow_packet(previous=prior))
        assert next_projection["flow"]["frontierChanged"] is True
        assert [a["taskId"] for a in next_projection["assignments"]] == [other_tid]
        # A second writer can own independent code while the build resource is serialized.
        independent = command("claim", "agent-b", "phase-claim", ["--harness", "claude",
                              "--claim-id", "claim-other", "--lease-until", lease,
                              "--resource", "repo://canary/other"], task_id=other_tid)
        assert independent["result"] == "CONFIRMED"
        def phase(action, actor, eid, claim_id, task_id, extra=(), success=True):
            return command(action, actor, eid, ["--claim-id", claim_id, "--generation", "1",
                           "--resource", "test://canary/build", "--evidence-ref", "canary:operation"] + list(extra),
                           success, task_id=task_id)
        phase("acquire-scopes", "agent-a", "phase-a", "claim-1", tid)
        blocked = phase("acquire-scopes", "agent-b", "phase-b-denied", "claim-other", other_tid, success=False)
        assert "Resource scopes conflict" in blocked["reason"]
        phase("release-scopes", "agent-a", "phase-a-no-clear", "claim-1", tid, success=False)
        phase("release-scopes", "agent-a", "phase-a-clear", "claim-1", tid, ["--resources-clear"])
        phase("acquire-scopes", "agent-b", "phase-b", "claim-other", other_tid)
        phase("release-scopes", "agent-b", "phase-b-clear", "claim-other", other_tid, ["--resources-clear"])
        command("release", "agent-b", "phase-other-release", ["--claim-id", "claim-other",
                "--generation", "1", "--resources-clear", "--evidence-ref", "stop-verified"], task_id=other_tid)
        command("verify", "agent-a", "evt-3", ["--claim-id", "claim-1", "--generation", "1"])
        command("yield-request", "supervisor", "evt-4", ["--reason", "quota_exhausted", "--generation", "1"])
        command("verify", "agent-a", "evt-5", ["--claim-id", "claim-1", "--generation", "1"], False)
        command("yield-ack", "agent-a", "evt-6", ["--claim-id", "claim-1", "--generation", "1",
                                                      "--request-id", "evt-4"])
        command("checkpoint", "agent-a", "evt-7", ["--claim-id", "claim-1", "--generation", "1",
                                                     "--evidence-ref", "git:checkpoint"])
        command("release", "agent-a", "evt-8", ["--claim-id", "claim-1", "--generation", "1",
                                                  "--resources-clear", "--evidence-ref", "stop-verified",
                                                  ])
        second = command("claim", "agent-b", "evt-9", ["--harness", "claude", "--claim-id", "claim-2",
                 "--lease-until", lease, "--resource", "repo://canary/src"] + optimized)
        assert second["result"] == "CONFIRMED" and second["generation"] == 2, second
        # Real archive behavior depends on the installed Backlog version.
        # Test both the native read and the claim path; no missing ID is presumed done.
        archive_home = root / "archive-home"
        run(["git", "clone", "--quiet", str(remote), str(archive_home)])
        run(["git", "config", "user.name", "Coordination Canary"], archive_home)
        run(["git", "config", "user.email", "canary@example.invalid"], archive_home)
        run([backlog, "task", "create", "Completed prerequisite", "--ac", "Prove archive readiness"], archive_home)
        data = json.loads(run([backlog, "task", "list", "--json"], archive_home).stdout)
        parent = next(t["id"] for t in data["tasks"] if t["title"]=="Completed prerequisite")
        run([backlog, "task", "create", "Dependent after archive", "--ac", "Consume prerequisite", "--dep", parent], archive_home)
        data = json.loads(run([backlog, "task", "list", "--json"], archive_home).stdout)
        child = next(t["id"] for t in data["tasks"] if t["title"]=="Dependent after archive")
        run([backlog, "task", "edit", parent, "--check-ac", "1", "--status", "Done"], archive_home)
        run([backlog, "task", "archive", parent], archive_home)
        run(["git", "add", "."], archive_home)
        run(["git", "commit", "-m", "archive disposable prerequisite"], archive_home)
        run(["git", "push", "origin", "main"], archive_home)
        archived_snapshot = command("snapshot", "observer", "archive-snapshot", [])
        parent_view = archived_snapshot["dependencyViews"].get(parent) or archived_snapshot["details"].get(parent)
        child_view = archived_snapshot["details"][child]
        flags = ["--harness", "test", "--claim-id", "archive-claim", "--lease-until", lease,
                 "--resource", "repo://canary/archive-consumer", "--dependency-terminal-status", "Done"]
        archive_status = "NOT_RUN_NATIVE_VIEW_OR_READINESS"
        if parent_view and parent_view.get("archived") is True and child_view.get("isReady") is True:
            result = command("claim", "archive-worker", "archive-claim", flags, task_id=child)
            assert result["result"] == "CONFIRMED"
            archive_status = "PASS"
        else:
            command("claim", "archive-worker", "archive-claim", flags, False, task_id=child)
        print(json.dumps({"status": "PASS", "taskId": tid, "generation": 2,
                          "liveOperationReplan": "PASS", "archivedDependencyCanary": archive_status,
                          "baseLifecycleEvents": 9, "temporaryScopeExclusion": True, "authority": str(remote),
                          "optimizedReadEquivalence": True,
                          "optimizedCrossTaskConflictRefused": True,
                          "optimizedClaimConfirmed": True,
                          "measurementScope": "local-disposable-bare-authority-two-tasks",
                          "triageTimings": {"baseline": base_timing, "optimized": opt_timing},
                          "optimizedClaimTiming": second["timing"]}, indent=2))


if __name__ == "__main__":
    main()
