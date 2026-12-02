#!/usr/bin/env python3
"""Pure, HATEOAS-style multi-harness Backlog.md assignment projection.

Reads an explicit complete task-list + task-view snapshot with scope observations;
never accesses the CLI, mutates tasks, reserves work or launches workers.
"""
from __future__ import annotations

from collections import deque
import hashlib
import json
from pathlib import Path
import sys
from typing import Any

from multi_agent import _resources, archived_dependency_delivered, conflict_with_active, contract_digest, scope_conflict, task_candidate, task_state


class InvalidPlan(ValueError):
    pass


def _graph(tasks: list[dict[str, Any]]) -> tuple[dict[str, list[str]], dict[str, int], list[list[str]]]:
    ids = {task["id"] for task in tasks}
    next_tasks = {task["id"]: [] for task in tasks}
    indegree = {task["id"]: 0 for task in tasks}
    dependencies = {task["id"]: task.get("dependencies") or [] for task in tasks}
    for task in tasks:
        tid = task["id"]
        if not isinstance(dependencies[tid], list) or any(not isinstance(d, str) for d in dependencies[tid]):
            raise InvalidPlan("Malformed dependency list")
        for dep in dependencies[tid]:
            if dep in ids:
                if tid not in next_tasks[dep]:
                    next_tasks[dep].append(tid)
                    indegree[tid] += 1
            # External/archived IDs: isReady authoritative; do not assume missing
            # from visible list means unresolved or completed.
    queue = deque(i for i, n in indegree.items() if n == 0)
    topo = []
    while queue:
        item = queue.popleft()
        topo.append(item)
        for nxt in next_tasks[item]:
            indegree[nxt] -= 1
            if indegree[nxt] == 0:
                queue.append(nxt)
    if len(topo) != len(tasks):
        # Iterative Kosaraju SCC on residual nodes: O(V+E), no Python recursion.
        residual = {i for i, value in indegree.items() if value > 0}
        reverse = {i: [] for i in residual}
        for i in residual:
            for nxt in next_tasks[i]:
                if nxt in residual:
                    reverse[nxt].append(i)
        visited = set()
        finished = []
        for start in residual:
            if start in visited:
                continue
            visited.add(start)
            stack = [(start, iter(next_tasks[start]))]
            while stack:
                vertex, edges = stack[-1]
                try:
                    nxt = next(edges)
                except StopIteration:
                    finished.append(vertex)
                    stack.pop()
                    continue
                if nxt in residual and nxt not in visited:
                    visited.add(nxt)
                    stack.append((nxt, iter(next_tasks[nxt])))
        visited.clear()
        components = []
        for start in reversed(finished):
            if start in visited:
                continue
            component = []
            todo = [start]
            visited.add(start)
            while todo:
                item = todo.pop()
                component.append(item)
                for prv in reverse[item]:
                    if prv not in visited:
                        visited.add(prv)
                        todo.append(prv)
            if len(component) > 1 or start in next_tasks[start]:
                components.append(sorted(component))
        depth = {i: 0 for i in topo}
        for i in reversed(topo):
            depth[i] = 1 + max((depth[n] for n in next_tasks[i] if n in depth), default=0)
        return next_tasks, depth, sorted(components)

    depth = {i: 0 for i in topo}
    for i in reversed(topo):
        depth[i] = 1 + max((depth[n] for n in next_tasks[i]), default=0)
    return next_tasks, depth, []


def _workflow_hint(task: dict[str, Any]) -> dict[str, Any]:
    """Project explicit task labels; never infer authority or technical risk."""
    labels = task.get("labels", [])
    if not isinstance(labels, list) or any(not isinstance(label, str) for label in labels):
        raise InvalidPlan("Invalid task labels")
    values = {label.split(":", 1)[1] for label in labels if label.startswith("workflow:")}
    if not values:
        return {}
    known = {"fast", "standard", "critical", "research", "release", "recovery"}
    if len(values) == 1 and values <= known:
        return {"workflowHint": {"profile": next(iter(values)), "source": "task-label", "authorized": False}}
    return {"workflowHint": {"profile": None, "source": "conflicting-or-unknown-label", "authorized": False}}


def _goal(payload, ids):
    """Explicit scope; never expand permission to upstream or unrelated tasks."""
    goal = payload.get("goal")
    if goal is None:
        return None
    if not isinstance(goal, dict) or set(goal) - {"mode", "taskIds", "terminalStatuses", "unlockFirst", "finalTaskIds", "readyWaitLimitMs"}:
        raise InvalidPlan("Invalid flow goal")
    if goal.get("mode") not in {"task", "milestone", "drain-backlog", "unblock", "release", "continuous"}:
        raise InvalidPlan("Invalid goal mode")
    targets, terminal = goal.get("taskIds"), goal.get("terminalStatuses")
    if (not isinstance(targets, list) or not targets or
            any(not isinstance(t, str) or t not in ids for t in targets) or len(set(targets)) != len(targets)):
        raise InvalidPlan("Goal requires explicit unique task IDs in the snapshot")
    if (not isinstance(terminal, list) or not terminal or
            any(not isinstance(t, str) or not t.strip() for t in terminal)):
        raise InvalidPlan("Goal requires observed terminal statuses")
    finals = goal.get("finalTaskIds", [])
    if (not isinstance(finals, list) or any(not isinstance(t, str) or t not in targets for t in finals)
            or len(set(finals)) != len(finals)):
        raise InvalidPlan("Final tasks must be unique members of the goal")
    limit = goal.get("readyWaitLimitMs")
    if limit is not None and (type(limit) is not int or limit <= 0):
        raise InvalidPlan("Invalid observed ready-wait threshold")
    if type(goal.get("unlockFirst", False)) is not bool:
        raise InvalidPlan("Invalid unlockFirst")
    return goal


def _impact(tasks, edges, depth, targets):
    """Unique reachable target count (bitsets avoid diamond double counting).
    Cyclic residuals are excluded from estimates, not treated as satisfied.
    """
    bits = {tid: 1 << i for i, tid in enumerate(sorted(targets))}
    reached = {}
    for tid in sorted(depth, key=lambda t: depth[t]):
        mask = bits.get(tid, 0)
        for child in edges[tid]:
            mask |= reached.get(child, 0)
        reached[tid] = mask
    return {t["id"]: (reached.get(t["id"], 0) & ~bits.get(t["id"], 0)).bit_count()
            for t in tasks}


def _finished(task, state, terminal):
    return (state["phase"] in {"AVAILABLE", "COMPLETED"} and
            str(task.get("status")).casefold().strip() in terminal)


def _outstanding(goal, tasks, states):
    targets = set(goal["taskIds"])
    terminal = {s.casefold().strip() for s in goal["terminalStatuses"]}
    return {t["id"] for t in tasks if t["id"] in targets and
            not _finished(t, states[t["id"]], terminal)}


def _deferred(goal, outstanding):
    finals = set(goal.get("finalTaskIds", []))
    return outstanding & finals if outstanding - finals else set()


def _dependency_roots(actions, depth):
    """Propagate observed dependency waiters, without enumerating paths.
    External or out-of-goal dependencies terminate traversal, not authority.
    """
    by_id = {a["taskId"]: a for a in actions}
    waits_on = {tid: set(a["dependencies"]) for tid, a in by_id.items() if a.get("dependencies")}
    bits = {tid: 1 << i for i, tid in enumerate(sorted(waits_on))}
    affected = {}
    for tid in sorted(waits_on, key=lambda t: depth.get(t, 0)):
        mask = bits[tid] | affected.get(tid, 0)
        for dep in waits_on[tid]:
            affected[dep] = affected.get(dep, 0) | mask
    roots = []
    for dep, mask in affected.items():
        if dep in waits_on:
            continue
        action = by_id.get(dep)
        roots.append({"dependencyId": dep, "blockedTargetCount": mask.bit_count(),
                      "action": action["action"] if action else "RECONCILE_DEPENDENCY",
                      "reason": action["reason"] if action else "OUTSIDE_GOAL_OR_UNOBSERVED",
                      "authority": "PROPOSAL_ONLY"})
    return sorted(roots, key=lambda r: (-r["blockedTargetCount"], r["dependencyId"]))


OBSERVATION_ACTIONS = {
    "operation-pending": "ADOPT_OPERATION",
    "external-wait": "AWAIT_CONDITION",
    "authority-required": "ESCALATE",
    "artifact-unavailable": "INVESTIGATE_BLOCKER",
    "alternative-available": "RECONCILE_ALTERNATIVE",
    "remaining-verification": "VERIFY_REMAINING",
    "evidence-stale": "VERIFY_REMAINING",
    "ready-to-close": "RECONCILE_ACCEPTANCE",
    "stalled": "INVESTIGATE_BLOCKER",
    "yield-needed": "REQUEST_YIELD",
}


def _observations(payload, targets, states, details):
    rows = payload.get("flowObservations", {})
    if not isinstance(rows, dict) or set(rows) - targets:
        raise InvalidPlan("Flow observations must refer to scoped tasks")
    result = {}
    for tid, row in rows.items():
        required = {"kind", "generation", "contractDigest", "evidenceRef", "resumeWhen"}
        optional = {"operationRef", "remainingChecks", "remainingCostMs"}
        if not isinstance(row, dict) or required - set(row) or set(row) - required - optional:
            raise InvalidPlan("Malformed flow observation")
        if (row["kind"] not in OBSERVATION_ACTIONS or type(row["generation"]) is not int or
                row["generation"] < 0 or any(not isinstance(row[k], str) or not row[k].strip()
                    or len(row[k]) > 1024 for k in ("evidenceRef", "resumeWhen"))):
            raise InvalidPlan("Invalid flow observation identity")
        if "operationRef" in row and (not isinstance(row["operationRef"], str) or not row["operationRef"].strip()
                                     or len(row["operationRef"]) > 1024):
            raise InvalidPlan("Invalid operation reference")
        if row["kind"] == "operation-pending" and "operationRef" not in row:
            raise InvalidPlan("Pending operation requires native reference")
        checks = row.get("remainingChecks", [])
        if (not isinstance(checks, list) or len(checks) > 256 or
                any(not isinstance(c, str) or not c.strip() or len(c) > 128 for c in checks)):
            raise InvalidPlan("Invalid remaining check references")
        cost = row.get("remainingCostMs")
        if cost is not None and (type(cost) is not int or cost < 0):
            raise InvalidPlan("Invalid observed cost")
        pin = row["contractDigest"]
        if not isinstance(pin, str) or len(pin) != 71 or not pin.startswith("sha256:") or any(c not in "0123456789abcdef" for c in pin[7:]):
            raise InvalidPlan("Invalid observation contract digest")
        try:
            current_pin = contract_digest(details[tid])
        except ValueError:
            current_pin = None
        current = row["generation"] == states[tid]["generation"] and pin == current_pin
        result[tid] = (row if current else
                       {"kind": "stale-observation", "generation": states[tid]["generation"]})
    return result


def _execution_hints(payload, targets, states, details):
    """Optional observed costs and waiting ages, never invented estimates."""
    rows = payload.get("executionHints", {})
    if not isinstance(rows, dict) or set(rows) - targets:
        raise InvalidPlan("Execution hints must refer to scoped tasks")
    valid = {}
    for tid, row in rows.items():
        required = {"generation", "contractDigest", "evidenceRef"}
        optional = {"readyWaitMs", "remainingCostMs"}
        if not isinstance(row, dict) or required - set(row) or set(row) - required - optional:
            raise InvalidPlan("Invalid execution hint")
        if type(row["generation"]) is not int or row["generation"] < 0:
            raise InvalidPlan("Invalid hint generation")
        pin = row["contractDigest"]
        if not isinstance(pin, str) or len(pin) != 71 or not pin.startswith("sha256:") or any(c not in "0123456789abcdef" for c in pin[7:]):
            raise InvalidPlan("Invalid hint contract")
        ref = row["evidenceRef"]
        if not isinstance(ref, str) or not ref.strip() or len(ref) > 1024:
            raise InvalidPlan("Execution hint needs observation")
        for key in optional:
            n = row.get(key)
            if n is not None and (type(n) is not int or n < 0 or n > 2**53-1):
                raise InvalidPlan("Invalid measured execution hint")
        try:
            current = contract_digest(details[tid])
        except ValueError:
            current = None
        if row["generation"] == states[tid]["generation"] and pin == current:
            valid[tid] = row
    return valid


def _execution_rank(goal, priority, impact, depth, order, hint):
    wait = hint.get("readyWaitMs")
    cost = hint.get("remainingCostMs")
    limit = goal.get("readyWaitLimitMs")
    aged = limit is not None and wait is not None and wait >= limit
    # Preserve the product-priority boundary unless unlockFirst is explicit.
    # An aged candidate competes before new impact within that boundary.
    age_rank = (not aged, -(wait or 0) if aged else 0)
    primary = (*age_rank, -impact, priority) if goal.get("unlockFirst") else (priority, *age_rank, -impact)
    return (*primary, -depth, cost is None, cost or 0, order)


def _flow(goal, tasks, states, depth, impact, cycles, assignments, skipped, integration, observations, delivered_external, details, authority_revision):
    def stable_digest(value):
        return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()).hexdigest()

    def material_task(tid):
        task, state = details[tid], states[tid]
        try:
            pin = contract_digest(task)
        except ValueError:
            # Compact/legacy task-view is not a full contract proof. Still
            # detect edits to the fields that were actually observed.
            pin = "partial:" + stable_digest({k: task.get(k) for k in (
                "title", "description", "dependencies", "acceptanceCriteria", "definitionOfDone",
                "references", "documentation")})
        return {"contract": pin, "status": task.get("status"), "isReady": task.get("isReady"),
                "archived": task.get("archived"), "assignees": task.get("assignees"),
                **{k: state.get(k) for k in ("phase", "generation", "claimId", "owner",
                    "resources", "temporaryScopes", "lastProgressAt", "checkpointRef",
                    "requestId", "requestStatus", "candidate", "completion")}}

    """Advisory action frontier. No claims, executions or inferred permissions."""
    targets = set(goal["taskIds"])
    by_id = {t["id"]: t for t in tasks}
    active = _outstanding(goal, tasks, states)
    deferred = _deferred(goal, active)
    terminal = {s.casefold().strip() for s in goal["terminalStatuses"]}
    pending = {r["taskId"]: r for r in integration}
    assigned = {r["taskId"]: r for r in assignments}
    reasons = {r["taskId"]: r for r in skipped}
    actions = []
    for tid in sorted(active):
        state = states[tid]
        row = reasons.get(tid, {})
        reason = row.get("reason", "UNKNOWN")
        extra = {}
        if tid not in depth:
            action, reason = "INVESTIGATE_BLOCKER", "CYCLIC_DEPENDENCY_REGION"
        elif tid in deferred:
            action, reason = "AWAIT_CONDITION", "GOAL_FINALIZATION_ORDER"
            extra = {"resumeWhen": "All non-final goal tasks are delivered",
                     "owner": state["owner"], "generation": state["generation"]}
            if tid in pending:
                extra["candidate"] = pending[tid]["candidate"]
            if tid in observations:
                extra["observation"] = observations[tid]
        elif tid in pending:
            action, reason = "RECONCILE_INTEGRATION", "EXISTING_DELIVERY_CANDIDATE"
            extra = {"candidate": pending[tid]["candidate"], "generation": state["generation"]}
        elif tid in assigned:
            action, reason = "IMPLEMENT", "CLAIM_CANDIDATE"
            extra = {"assignment": assigned[tid]}
        elif state["phase"] == "QUARANTINED":
            action, reason = "RECONCILE_OWNERSHIP", "QUARANTINED"
        elif tid in observations:
            observation = observations[tid]
            action = OBSERVATION_ACTIONS.get(observation["kind"], "INVESTIGATE_BLOCKER")
            if action == "REQUEST_YIELD" and state["phase"] != "ACTIVE":
                action = "RECONCILE_OWNERSHIP"
            reason = observation["kind"].upper().replace("-", "_")
            extra = {"observation": observation, "owner": state["owner"]}
        elif state["phase"] in {"ACTIVE", "YIELD_REQUESTED"}:
            action, reason = "OBSERVE_OWNER", state["phase"]
            extra = {"owner": state["owner"], "generation": state["generation"]}
        elif reason in {"ASSIGNED_WITHOUT_COORDINATION", "UNMANAGED_ACTIVE_OR_TERMINAL"}:
            action = "RECONCILE_OWNERSHIP"
        elif reason in {"RESOURCE_BUSY", "BATCH_CONFLICT", "NO_ELIGIBLE_AGENT", "PRIORITIZE_INTEGRATION"}:
            action = "AWAIT_CONDITION"
            extra = {k: row[k] for k in ("conflictsWith",) if k in row}
            extra["resumeWhen"] = {
                "RESOURCE_BUSY": "Conflicting resources verified clear",
                "BATCH_CONFLICT": "Compatible assignment or confirmed release",
                "NO_ELIGIBLE_AGENT": "Eligible worker capacity observed",
                "PRIORITIZE_INTEGRATION": "Integration backlog reconciled",
            }[reason]
        elif reason in {"NOT_READY", "DEPENDENCY_DELIVERY_PENDING"}:
            action = "INVESTIGATE_BLOCKER"
            dependencies = row.get("dependencies", by_id[tid].get("dependencies") or [])
            # Native isReady stays authoritative for dispatch. These filters
            # only improve diagnosis, never override a failed claim.
            if reason == "NOT_READY":
                dependencies = [d for d in dependencies if d not in by_id or
                                not _finished(by_id[d], states[d], terminal)]
                dependencies = [d for d in dependencies if d not in delivered_external]
                if not dependencies:
                    reason = "READINESS_UNKNOWN"
            extra = {"dependencies": dependencies,
                     "outsideGoal": [d for d in dependencies if d not in targets],
                     "unknownDependencies": [d for d in dependencies if d not in by_id]}
        else:
            action = "INVESTIGATE_BLOCKER"
        actions.append({"taskId": tid, "action": action, "reason": reason,
                        "unlockImpact": impact[tid], "depth": depth.get(tid),
                        "authority": "PROPOSAL_ONLY", **extra})
    order = {"RECONCILE_INTEGRATION": 0, "RECONCILE_ACCEPTANCE": 0, "ADOPT_OPERATION": 0,
             "VERIFY_REMAINING": 1, "RECONCILE_ALTERNATIVE": 1, "RECONCILE_OWNERSHIP": 1,
             "IMPLEMENT": 2, "REQUEST_YIELD": 1, "INVESTIGATE_BLOCKER": 3, "ESCALATE": 3,
             "OBSERVE_OWNER": 4, "AWAIT_CONDITION": 5}
    priority = {"critical": 0, "high": 1, "medium": 2, "low": 3}
    def action_key(r):
        product = priority.get(str(by_id[r["taskId"]].get("priority")).lower(), 2)
        rank = (-r["unlockImpact"], product) if goal.get("unlockFirst") else (product, -r["unlockImpact"])
        cost = r.get("observation", {}).get("remainingCostMs")
        return (order[r["action"]], *rank, -(r["depth"] or 0),
                cost is None, cost or 0, r["taskId"])
    actions.sort(key=action_key)
    # Group direct dependency references. Transitive impact is an upper bound,
    # not a promise that all descendants are immediately runnable.
    dependency_waiters = {}
    for action in actions:
        for dep in action.get("dependencies", []):
            dependency_waiters.setdefault(dep, set()).add(action["taskId"])
    blockers = [{"dependencyId": dep, "directWaiters": sorted(waiters),
                 "unlockImpact": impact.get(dep), "inGoal": dep in targets,
                 "inSnapshot": dep in by_id}
                for dep, waiters in sorted(dependency_waiters.items())]
    # Fingerprint of the material frontier, not a proof of snapshot freshness.
    relevant = targets | {d for tid in targets for d in (by_id[tid].get("dependencies") or []) if d in states}
    material = {"goal": goal, "actions": actions, "cycles": cycles,
                "taskFacts": {tid: material_task(tid) for tid in sorted(relevant)},
                "deliveredExternal": sorted(delivered_external)}
    fingerprint = stable_digest(material)
    return {"mode": goal["mode"], "goalTaskIds": sorted(targets),
            "goalDigest": stable_digest(goal), "authorityRevision": authority_revision,
            "remaining": sorted(active), "actions": actions,
            "dependencyBlockers": blockers, "rootBlockers": _dependency_roots(actions, depth),
            "deferredFinalTasks": sorted(deferred), "frontierDigest": fingerprint, "authority": "PROPOSAL_ONLY",
            "notice": "Revalidate authority, effects and evidence. A wait or ownership observation is not permission to release."}


def schedule(payload: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(payload, dict) or payload.get("kind") != "multi-agent-plan-v1":
        raise InvalidPlan("Expected multi-agent-plan-v1")
    source = payload.get("taskList")
    if not isinstance(source, dict) or source.get("kind") != "task-list" or source.get("schemaVersion") != 1:
        raise InvalidPlan("Unsupported Backlog task-list envelope")
    if source.get("nextSkip") is not None:
        raise InvalidPlan("A paginated board cannot be used for global scheduling")
    tasks = source.get("tasks")
    details = payload.get("details")
    resources = payload.get("resources")
    agents = payload.get("agents")
    claimable_statuses = payload.get("claimableStatuses")
    if claimable_statuses is not None:
        # Validate even if no tasks are currently ready.
        task_candidate({"archived": False, "isReady": True, "status": "__validation__",
                        "assignees": []}, {"phase": "AVAILABLE"}, claimable_statuses)
    if (not isinstance(tasks, list) or not isinstance(details, dict) or not isinstance(resources, dict)
            or not isinstance(agents, list) or len(tasks) > 20000 or len(agents) > 100):
        raise InvalidPlan("Malformed or oversized snapshot")
    ids = [t.get("id") for t in tasks if isinstance(t, dict)]
    if len(ids) != len(tasks) or len(set(ids)) != len(ids) or any(not isinstance(i, str) for i in ids):
        raise InvalidPlan("Invalid or duplicate task IDs")
    if set(details) != set(ids):
        raise InvalidPlan("All task views are required to check coordination ownership")
    for t in tasks:
        detail = details[t["id"]]
        if not isinstance(detail, dict) or detail.get("id") != t["id"]:
            raise InvalidPlan("Task view mismatch")
        for field in ("status", "isReady", "archived", "assignees"):
            if t.get(field) != detail.get(field):
                raise InvalidPlan("Task snapshot changed: " + field)
        if "dependencies" in detail and (t.get("dependencies") or []) != (detail.get("dependencies") or []):
            raise InvalidPlan("Task snapshot changed: dependencies")
    # Optional gate maintenance is never implied by a bulk goal. The host
    # supplies explicit user-selected IDs; this remains a proposal, not a claim.
    optional_ids = set()
    for task in tasks:
        tid = task["id"]
        labels = details[tid].get("labels", [])
        summary_labels = task.get("labels", [])
        if (not isinstance(labels, list) or not isinstance(summary_labels, list)
                or any(not isinstance(v, str) for v in labels + summary_labels)):
            raise InvalidPlan("Invalid task labels")
        if "delivery:optional-optimization" in labels + summary_labels:
            optional_ids.add(tid)
    selected_optional = payload.get("selectedOptionalTaskIds", [])
    if (not isinstance(selected_optional, list)
            or any(not isinstance(t, str) or t not in optional_ids for t in selected_optional)
            or len(set(selected_optional)) != len(selected_optional)):
        raise InvalidPlan("Invalid optional optimization selection")
    excluded_optional = optional_ids - set(selected_optional)
    goal = _goal(payload, set(ids))
    if goal and excluded_optional.intersection(goal["taskIds"]):
        goal = {**goal, "taskIds": [t for t in goal["taskIds"] if t not in excluded_optional]}
        if "finalTaskIds" in goal:
            goal["finalTaskIds"] = [t for t in goal["finalTaskIds"] if t not in excluded_optional]
    dependency_views = payload.get("dependencyViews", {})
    missing = {d for t in tasks for d in (t.get("dependencies") or []) if d not in details}
    if not isinstance(dependency_views, dict) or set(dependency_views) - missing:
        raise InvalidPlan("Unexpected external dependency views")
    delivered_external = set()
    for dep, view in dependency_views.items():
        if not isinstance(view, dict) or view.get("id") != dep:
            raise InvalidPlan("External dependency identity mismatch")
        if goal and archived_dependency_delivered(view, goal["terminalStatuses"]):
            delivered_external.add(dep)
    next_tasks, depth, cycles = _graph(tasks)
    if cycles and goal is None:
        return {"kind": "multi-agent-proposal-v1", "status": "INVALID_DEPENDENCY_GRAPH",
                "cycles": cycles, "assignments": [], "_links": [
                {"rel": "inspect-dependencies", "href": "references/lenses/dependency-management.md"}]}
    for a in agents:
        if (not isinstance(a, dict) or not isinstance(a.get("id"), str) or
                not isinstance(a.get("skills"), list) or
                not all(isinstance(x, str) for x in a["skills"]) or
                type(a.get("capacity")) is not int or not 0 <= a["capacity"] <= 8):
            raise InvalidPlan("Invalid worker capacity/capabilities")
    if len({a["id"] for a in agents}) != len(agents):
        raise InvalidPlan("Duplicate agent identity")
    candidates = []
    skipped = []
    integration = []
    states = {tid: task_state(details[tid]) for tid in ids}
    targets = set(goal["taskIds"]) if goal else set(ids)
    outstanding = _outstanding(goal, tasks, states) if goal else set()
    observations = _observations(payload, targets, states, details) if goal else {}
    hints = _execution_hints(payload, targets, states, details) if goal else {}
    if not goal and ("flowObservations" in payload or "executionHints" in payload):
        raise InvalidPlan("Flow observations require a scoped goal")
    impact = _impact(tasks, next_tasks, depth, outstanding) if goal else {}
    deferred = _deferred(goal, outstanding) if goal else set()
    for task in tasks:
        state = states[task["id"]]
        if state["phase"] == "AWAITING_INTEGRATION":
            integration.append({"taskId": task["id"], "candidate": state["candidate"],
                                "generation": state["generation"], "action": "ADOPT_OR_RECONCILE"})
    pending = len(integration)
    max_pending = payload.get("maxPendingIntegrations")
    if max_pending is not None and (type(max_pending) is not int or max_pending < 1):
        raise InvalidPlan("Invalid integration WIP limit")
    busy_repositories = {row["candidate"]["repository"] for row in integration}
    # Repository hints are explicit; never infer effect scopes from names.
    repositories = payload.get("repositories", {})
    if not isinstance(repositories, dict):
        raise InvalidPlan("Invalid repository hints")
    for rank, task in enumerate(tasks):
        tid = task["id"]
        state = states[tid]
        if tid in excluded_optional:
            skipped.append({"taskId": tid, "reason": "OPTIONAL_OPTIMIZATION_NOT_SELECTED"})
            continue
        if goal and (tid not in outstanding or tid not in depth):
            skipped.append({"taskId": tid, "reason": "OUTSIDE_GOAL_OR_TERMINAL" if tid not in outstanding else "CYCLIC_DEPENDENCY_REGION"})
            continue
        if tid in deferred:
            skipped.append({"taskId": tid, "reason": "GOAL_FINALIZATION_ORDER"})
            continue
        if goal and tid in observations:
            skipped.append({"taskId": tid, "reason": "OBSERVATION_REQUIRES_RECONCILIATION"})
            continue
        eligible = task_candidate(task, state, claimable_statuses)
        if eligible != "CANDIDATE":
            skipped.append({"taskId": tid, "reason": eligible})
            continue
        blocked_deps = [dep for dep in task.get("dependencies", [])
                        if dep not in delivered_external and (dep not in states or (states[dep]["candidate"] and states[dep]["phase"] != "COMPLETED"))]
        if blocked_deps:
            skipped.append({"taskId": tid, "reason": "DEPENDENCY_DELIVERY_PENDING", "dependencies": blocked_deps})
            continue
        if max_pending is not None and pending >= max_pending and repositories.get(tid) in busy_repositories:
            skipped.append({"taskId": tid, "reason": "PRIORITIZE_INTEGRATION"})
            continue
        if tid not in resources or resources[tid] is None:
            skipped.append({"taskId": tid, "reason": "EFFECT_SCOPES_UNKNOWN"})
            continue
        scopes = _resources(resources[tid])
        if not scopes:
            skipped.append({"taskId": tid, "reason": "EXCLUSIVE_SCOPE_REQUIRED"})
            continue
        conflicts = conflict_with_active(scopes, list(details.values()), tid)
        if conflicts:
            skipped.append({"taskId": tid, "reason": "RESOURCE_BUSY", "conflictsWith": conflicts})
            continue
        needs = task.get("requiredSkills", [])
        if not isinstance(needs, list) or not all(isinstance(x, str) for x in needs):
            raise InvalidPlan("Invalid skill requirement")
        priority = task.get("priority")
        # Existing product priority dominates optimization; when absent use CLI order.
        priority_index = {"critical": 0, "high": 1, "medium": 2, "low": 3}.get(str(priority).lower(), 2)
        rank_key = (_execution_rank(goal, priority_index, impact[tid], depth[tid], rank, hints.get(tid, {}))
                    if goal else (priority_index, -len(next_tasks[tid]), -depth[tid], rank))
        candidates.append((rank_key, tid, scopes, set(needs)))
    candidates.sort()
    occupied = []
    assignments = []
    remaining = {a["id"]: a["capacity"] for a in agents}
    for _, tid, scopes, needs in candidates:
        if any(scope_conflict(a, b) for a in scopes for b in occupied):
            skipped.append({"taskId": tid, "reason": "BATCH_CONFLICT"})
            continue
        matches = [a for a in agents if remaining[a["id"]] and needs.issubset(a["skills"])]
        if not matches:
            skipped.append({"taskId": tid, "reason": "NO_ELIGIBLE_AGENT"})
            continue
        # Stable best-fit: prefer most free capacity, then agent ID.
        chosen = min(matches, key=lambda a: (len(set(a["skills"]) - needs) if goal else 0,
                                             -remaining[a["id"]], a["id"]))
        remaining[chosen["id"]] -= 1
        occupied.extend(scopes)
        assignments.append({"taskId": tid, "agentId": chosen["id"], "resources": scopes,
                            "authority": "PROPOSAL_ONLY", **_workflow_hint(details[tid])})
        if tid in hints:
            # Expose the reason, not the ticking time, in the material frontier.
            limit = goal.get("readyWaitLimitMs")
            wait = hints[tid].get("readyWaitMs")
            assignments[-1]["executionHint"] = {
                "aged": limit is not None and wait is not None and wait >= limit,
                "remainingCostMs": hints[tid].get("remainingCostMs"),
                "evidenceRef": hints[tid]["evidenceRef"]}
    authority_revision = payload.get("authorityRevision")
    if authority_revision is not None and (not isinstance(authority_revision, str)
            or len(authority_revision) not in (40, 64)
            or any(c not in "0123456789abcdef" for c in authority_revision)):
        raise InvalidPlan("Invalid observed authority revision")
    flow = {"flow": _flow(goal, tasks, states, depth, impact, cycles, assignments, skipped, integration, observations, delivered_external, details, authority_revision),
            "cycles": cycles} if goal else {}
    previous = payload.get("previousFrontierDigest")
    if previous is not None:
        if not goal or not isinstance(previous, str) or len(previous) != 64 or any(c not in "0123456789abcdef" for c in previous):
            raise InvalidPlan("Invalid previous frontier digest")
        flow["flow"]["frontierChanged"] = previous != flow["flow"]["frontierDigest"]
    return {"kind": "multi-agent-proposal-v1", "status": "PROPOSAL_ONLY",
            **flow, "assignments": assignments, "skipped": skipped, "integrationCandidates": integration, "pendingIntegrations": pending, "_links": [
                {"rel": "claim", "href": "references/lenses/multi-agent-coordination.md"},
                {"rel": "recover", "href": "references/lenses/stalled-work-recovery.md"}],
            "notice": "Recheck all claims and scopes atomically on authority branch before execution."}


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("Usage: multi_agent_scheduler.py <complete-snapshot.json>")
    p = Path(sys.argv[1])
    if not p.is_file() or p.is_symlink() or p.stat().st_size > 8_388_608:
        raise ValueError("Missing or unsafe snapshot")
    print(json.dumps(schedule(json.loads(p.read_text())), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
