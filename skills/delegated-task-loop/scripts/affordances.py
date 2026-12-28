#!/usr/bin/env python3
"""Pure navigation over explicitly observed state; never invokes host or providers."""
from __future__ import annotations
import json
import re
import sys
from pathlib import Path

BACKLOG = "backlog-agile-workflow"
KNOWLEDGE = "software-knowledge"
GOLDFISH = "goldfish-review"
TESTING = "delivery-first-testing"
RETROSPECTIVE = "retrospective-cycle-audit"
PHASES = {"discover", "ready", "running", "verify", "review", "accept", "learn", "release", "interrupted", "stopped"}
CAPS = {"fresh", "background", "notify", "progress", "steer", "cancel", "resume", "reviewReadOnly", "explorationReadOnly"}
SIGNALS = {"normal", "repeated-failure", "stalled", "continuation-loop", "budget-exhausted", "context-pressure", "scope-drift", "question", "result", "pending", "silence", "resource-drift","relay-assess","relay-checkpoint","relay-deadline"}

def continuation_status(observation):
    """Classify a declared continuation owner, not a permission or host capability."""
    fields = {"controller", "nativeGoal", "nativeCompatible", "competingContinuation", "evidenceRef"}
    if not isinstance(observation, dict) or set(observation) != fields:
        raise ValueError("invalid continuation observation")
    controller = observation["controller"]
    native = observation["nativeGoal"]
    other = observation["competingContinuation"]
    compatible = observation["nativeCompatible"]
    ref = observation["evidenceRef"]
    if controller not in ("native-goal", "delegated", "supervised", "cooperative"):
        raise ValueError("invalid continuation controller")
    if native not in ("active", "inactive", "unknown") or other not in ("active", "inactive", "unknown"):
        raise ValueError("invalid continuation state")
    if compatible is not None and type(compatible) is not bool:
        raise ValueError("invalid native goal compatibility")
    if not isinstance(ref, str) or not ref.strip() or len(ref) > 1024:
        raise ValueError("continuation evidence required")
    if other == "active" or (native == "active" and controller != "native-goal"):
        return "CONFLICT"
    if controller == "native-goal" and (native == "inactive" or compatible is False):
        return "CONFLICT"
    if native == "unknown" or other == "unknown" or (controller == "native-goal" and compatible is None):
        return "UNKNOWN"
    return "RESOLVED"


def validate(s):
    if not isinstance(s, dict) or type(s.get("schemaVersion")) is not int or s["schemaVersion"] != 1 or s.get("kind") != "delegated-loop-state":
        raise ValueError("expected delegated-loop-state v1")
    required = {"schemaVersion", "kind", "phase", "availableSkills", "capabilities", "budgetRemaining", "taskId", "signal", "ownership", "evidence", "review", "outcome"}
    optional={"preflight","preflightRef","resourceState","relayRequired","relayReady","workflowProfile","goalMode","blockerRef","resolverRequestRef","cycleObservationRef","taskReadiness","guidanceMode","continuationAuthority"}
    for k in ("relayRequired","relayReady"):
        if k in s and type(s[k]) is not bool:raise ValueError("invalid relay flag")
    if required-set(s) or set(s)-required-optional:
        raise ValueError("missing or unexpected state fields")
    if "workflowProfile" in s and s["workflowProfile"] not in ("fast","standard","critical","research","release","recovery"):
        raise ValueError("invalid workflow profile")
    if "guidanceMode" in s and s["guidanceMode"] not in ("brief", "guided"):
        raise ValueError("invalid guidance mode")
    readiness = s.get("taskReadiness")
    if "taskReadiness" in s:
        fields = {"state", "taskId", "taskDigest", "authorityCurrent", "materialUncertainty", "evidenceRef"}
        if not isinstance(readiness, dict) or set(readiness) - fields or readiness.get("state") not in (
            "unknown", "sufficient", "needs-refinement"
        ):
            raise ValueError("invalid task readiness observation")
        for key in ("authorityCurrent", "materialUncertainty"):
            if key in readiness and readiness[key] is not None and type(readiness[key]) is not bool:
                raise ValueError("invalid readiness flag")
        if "taskId" in readiness and readiness["taskId"] != s.get("taskId"):
            raise ValueError("readiness belongs to another task")
        if "taskDigest" in readiness and (
            not isinstance(readiness["taskDigest"], str)
            or not re.fullmatch(r"sha256:[0-9a-f]{64}", readiness["taskDigest"])
        ):
            raise ValueError("invalid readiness task digest")
        if "evidenceRef" in readiness and (
            not isinstance(readiness["evidenceRef"], str)
            or not readiness["evidenceRef"].strip() or len(readiness["evidenceRef"]) > 1024
        ):
            raise ValueError("invalid readiness evidence reference")
    if "continuationAuthority" in s:
        continuation_status(s["continuationAuthority"])
    if "goalMode" in s and s["goalMode"] not in ("task", "milestone", "drain-backlog", "unblock", "release", "continuous"):
        raise ValueError("invalid goal mode")
    if "blockerRef" in s and (not isinstance(s["blockerRef"], str) or not s["blockerRef"].strip() or len(s["blockerRef"]) > 1024):
        raise ValueError("invalid observed blocker reference")
    if "resolverRequestRef" in s and (not isinstance(s["resolverRequestRef"], str) or not s["resolverRequestRef"].strip() or len(s["resolverRequestRef"]) > 1024):
        raise ValueError("invalid validated resolver request reference")
    if "cycleObservationRef" in s and (not isinstance(s["cycleObservationRef"], str) or not s["cycleObservationRef"].strip() or len(s["cycleObservationRef"]) > 1024):
        raise ValueError("invalid retrospective observation reference")
    preflight=s.get("preflight","unknown")
    resources=s.get("resourceState","unknown")
    if preflight not in ("unknown","needs-refinement","prepared") or resources not in ("unknown","clear","live","adoptable"):
        raise ValueError("invalid preparation or resource state")
    if (preflight=="prepared" or "preflightRef" in s) and (not isinstance(s.get("preflightRef"),str) or not s["preflightRef"].strip() or len(s["preflightRef"])>1024):
        raise ValueError("prepared handoff requires reference")
    for name, allowed in (
        ("phase", PHASES), ("signal", SIGNALS),
        ("ownership", {"unknown", "clear", "active", "terminated"}),
        ("evidence", {"unknown", "sufficient", "insufficient"}),
        ("review", {"none", "required", "resolved", "not-run"}),
        ("outcome", {"unknown", "accepted", "blocked"}),
    ):
        if not isinstance(s[name], str) or s[name] not in allowed:
            raise ValueError("invalid " + name)
    if not isinstance(s["availableSkills"], list) or any(not isinstance(x, str) or not x for x in s["availableSkills"]):
        raise ValueError("invalid availableSkills")
    caps = s["capabilities"]
    if not isinstance(caps, dict) or set(caps) - CAPS or any(type(v) is not bool for v in caps.values()):
        raise ValueError("invalid capabilities")
    if type(s["budgetRemaining"]) is not int or s["budgetRemaining"] < 0:
        raise ValueError("invalid budgetRemaining")
    if s["taskId"] is not None and (not isinstance(s["taskId"], str) or not s["taskId"].strip() or len(s["taskId"]) > 128):
        raise ValueError("invalid taskId")
    if s["phase"] in {"running", "verify", "review", "accept", "learn", "interrupted"} and not s["taskId"]:
        raise ValueError("taskId required")

def route(s):
    validate(s)
    skills, caps = set(s["availableSkills"]), s["capabilities"]
    phase, ownership, signal = s["phase"], s["ownership"], s["signal"]
    prepared=s.get("preflight","unknown")
    resources=s.get("resourceState","unknown")
    profile = s.get("workflowProfile")
    readiness = s.get("taskReadiness", {})
    needs_refinement = (prepared == "needs-refinement" or readiness.get("state") == "needs-refinement"
                        or readiness.get("materialUncertainty") is True)
    minimal_ready = (readiness.get("state") == "sufficient" and readiness.get("authorityCurrent") is True
                     and readiness.get("materialUncertainty") is False
                     and readiness.get("taskId") == s["taskId"] and bool(readiness.get("taskDigest"))
                     and bool(readiness.get("evidenceRef")) and bool(s.get("preflightRef")))
    goal_mode = s.get("goalMode")
    links, lenses, limits = [], [], []
    decision = "READY"

    def link(rel, **kwargs):
        if rel in {"prepare-and-implement", "delegate-after-preflight"} and "software-implementation" in skills:
            kwargs["implementationGuidance"] = {"skill": "software-implementation",
                                                "when": "before-code-edit",
                                                "purpose": "preventive-review"}
        links.append({"rel": rel, **kwargs})

    def provider(rel, skill, operation):
        if skill in skills:
            link(rel, skill=skill, operation=operation)
        else:
            limits.append(skill + ": unavailable")

    def native(rel, cap):
        if caps.get(cap, False):
            link(rel, capability=cap)

    def reconcile():
        nonlocal decision
        decision = "RECONCILE"
        lenses.append("references/recovery.md")
        link("reconcile-ownership")

    authority = (continuation_status(s["continuationAuthority"])
                 if "continuationAuthority" in s else None)
    if phase == "stopped":
        decision = "STOP"
    elif phase in {"ready", "interrupted"} and authority in {"CONFLICT", "UNKNOWN"}:
        decision = "RECONCILE"
        lenses.append("references/host-capabilities.md")
        link("reconcile-continuation-authority", status=authority)
        link("reconcile-ownership")
        link("reconcile-live-resources")
        limits.append("continuation authority not resolved; no automatic launch or resume")
    elif phase == "discover":
        lenses.append("references/host-capabilities.md")
        link("discover-host")
        provider("locate-home", KNOWLEDGE, "locate-home")
        provider("discover-board", BACKLOG, "discover")
        if ownership != "clear":
            link("reconcile-ownership")
        if not caps.get("fresh"):
            limits.append("fresh subagent not confirmed")
    elif phase == "ready":
        if ownership != "clear":
            reconcile()
        elif s["budgetRemaining"] == 0:
            decision = "STOP"
        elif not caps.get("fresh"):
            decision = "NOT_RUN"
            limits.append("fresh subagent not confirmed")
        elif BACKLOG not in skills:
            decision = "DEGRADED"
            limits.append("Backlog authority unavailable")
        elif not s["taskId"]:
            if goal_mode:
                provider("plan-goal", BACKLOG, "schedule-work")
            else:
                provider("select-task", BACKLOG, "ready_candidates")
        elif resources!="clear":
            decision="RECONCILE"
            lenses.append("references/resource-adoption.md")
            link("reconcile-live-resources")
        elif (prepared=="prepared" and not needs_refinement and
              ("taskReadiness" not in s or minimal_ready) and signal == "normal"):
            lenses.append("references/handoff-engineering.md")
            native("delegate-after-preflight", "fresh")
        elif minimal_ready and not needs_refinement and signal == "normal":
            decision = "PREPARE_MINIMAL"
            lenses.append("references/task-driven-workflow.md")
            link("prepare-and-implement", capability="fresh", handoffRef=s["preflightRef"],
                 readinessRef=readiness["evidenceRef"], taskDigest=readiness["taskDigest"],
                 guidanceMode=s.get("guidanceMode", "brief"),
                 beforeWrite="validate-current-authority-handoff-and-owned-resources")
        elif caps.get("explorationReadOnly") and (needs_refinement or (profile and "taskReadiness" not in s)):
            decision="DELEGATE_PREPARATION"
            lenses.append("references/task-driven-workflow.md")
            link("delegate-technical-preparation", capability="fresh", requires=["explorationReadOnly"],
                 **({"profile": profile} if profile else {}))
        else:
            decision="NEEDS_REFINEMENT" if needs_refinement else "PREPARE"
            lenses.extend(["references/handoff-engineering.md", "references/skill-composition.md"])
            provider("verify-task-anchors", BACKLOG, "technical_readiness")
            provider("prepare-handoff", BACKLOG, "context_handoff")
            provider("prepare-verification-plan", TESTING, "verification_plan")
            provider("prepare-context", KNOWLEDGE, "context-pack")
            provider("recover-verified-facts", KNOWLEDGE, "verified_facts")
            link("validate-versioned-handoff")
    elif phase == "running":
        if ownership != "active":
            reconcile()
        else:
            lenses.append("references/supervision.md")
            if signal in ("relay-assess","relay-checkpoint","relay-deadline"):
                decision={"relay-assess":"ASSESS_RELAY","relay-checkpoint":"PREPARE_RELAY","relay-deadline":"RECONCILE_RELAY"}[signal]
                lenses.append("references/endurance-relay.md")
                link("assess-remaining-work")
                if signal!="relay-assess":
                    link("checkpoint")
                    link("reconcile-relay")
                native("steer", "steer")
            elif signal == "continuation-loop":
                decision = "CHECKPOINT"
                lenses.append("references/event-supervision.md")
                link("checkpoint")
                link("reconcile-continuation-authority")
                link("reconcile-live-resources")
                if goal_mode and s["budgetRemaining"] > 0:
                    provider("replan-after-reconciliation", BACKLOG, "schedule-work")
                link("yield-or-await-authorized-intervention")
            elif signal in {"repeated-failure", "stalled"}:
                decision = "INTERVENE"
                provider("recover-flow", BACKLOG, "stalled-work")
                if goal_mode and s["budgetRemaining"] > 0:
                    provider("replan-independent", BACKLOG, "schedule-work")
                    if BACKLOG in skills and s.get("blockerRef") and caps.get("fresh") and caps.get("explorationReadOnly"):
                        if s.get("resolverRequestRef"):
                            link("delegate-flow-resolver", capability="fresh", requires=["explorationReadOnly"],
                                 blockerRef=s["blockerRef"], requestRef=s["resolverRequestRef"], mode="read-only")
                        else:
                            link("prepare-flow-resolver", blockerRef=s["blockerRef"])
                native("steer", "steer")
            elif signal == "scope-drift":
                decision = "INTERVENE"
                link("revalidate-scope")
                native("steer", "steer")
            elif signal == "question":
                decision = "INTERVENE"
                provider("recover-context", KNOWLEDGE, "context-pack")
                link("answer-question")
                native("steer", "steer")
            elif signal == "budget-exhausted":
                decision = "CHECKPOINT"
                link("checkpoint")
                link("stop-or-reconcile")
                native("steer", "steer")
            elif signal == "context-pressure":
                decision = "CHECKPOINT"
                link("checkpoint")
                provider("recover-context", KNOWLEDGE, "context-pack")
                native("steer", "steer")
            elif signal == "pending":
                decision = "WAIT_PENDING"
                link("reconcile-live-resources")
                link("await-existing-operation")
                if goal_mode and s["budgetRemaining"] > 0:
                    provider("replan-independent", BACKLOG, "schedule-work")
            elif signal in {"silence","resource-drift"}:
                decision = "RECONCILE"
                link("observe-liveness")
                link("reconcile-live-resources")
                native("steer", "steer")
            elif signal == "result":
                link("reconcile-result")
                if goal_mode and s["budgetRemaining"] > 0:
                    provider("replan-after-reconciliation", BACKLOG, "schedule-work")
            else:
                if caps.get("progress"):
                    native("observe-events", "progress")
                elif caps.get("background") and caps.get("notify"):
                    native("await-notification", "notify")
                else:
                    link("await-native-result")
                    limits.append("live progress not confirmed")
            if signal in ("relay-deadline","budget-exhausted","scope-drift","silence","resource-drift","repeated-failure","stalled"):
                native("interrupt-if-authorized", "cancel")
    elif phase == "interrupted":
        lenses.append("references/recovery.md")
        if ownership != "terminated":
            decision = "RECONCILE"
            link("reconcile-ownership")
        elif s["budgetRemaining"] == 0:
            decision = "STOP"
            link("preserve-checkpoint")
        elif resources not in ("clear","adoptable"):
            decision="RECONCILE"
            link("adopt-live-resources-before-resume")
        else:
            link("revalidate-checkpoint")
            link("adopt-live-resources-before-resume")
            if s.get("relayRequired"):
                if not s.get("relayReady") or prepared!="prepared":
                    decision="PREPARE_RELAY"
                    link("compile-baton")
                    link("validate-fresh-successor")
                elif caps.get("fresh"):
                    decision="RELAY_READY"
                    native("delegate-successor", "fresh")
                else:
                    decision="NOT_RUN"
                    limits.append("fresh successor unavailable; preserve checkpoint")
            elif caps.get("resume"):
                native("resume-after-revalidation", "resume")
            elif caps.get("fresh"):
                native("replace-after-revalidation", "fresh")
            else:
                decision = "NOT_RUN"
    elif phase in {"verify", "review", "accept"}:
        if ownership not in {"clear", "terminated"}:
            reconcile()
        elif resources!="clear":
            decision="RECONCILE"
            lenses.append("references/resource-adoption.md")
            link("reconcile-live-resources")
        else:
            lenses.append("references/proportional-verification.md")
            if s["evidence"] != "sufficient" or (phase == "verify" and not profile):
                if profile and caps.get("fresh") and caps.get("reviewReadOnly") and BACKLOG in skills:
                    link("delegate-technical-verification", capability="fresh", requires=["reviewReadOnly"], profile=profile)
                else:
                    provider("verify-evidence", BACKLOG, "verify")
                if s["evidence"] != "sufficient":
                    decision = "NEEDS_EVIDENCE"
            if s["review"] in {"required", "not-run"}:
                if GOLDFISH in skills and caps.get("fresh") and caps.get("reviewReadOnly"):
                    provider("request-independent-review", GOLDFISH, "review")
                else:
                    limits.append("independent review not available")
                decision = "REVIEW_PENDING"
            elif phase == "accept" and s["evidence"] == "sufficient":
                if BACKLOG in skills:
                    provider("accept-after-authority-check", BACKLOG, "close")
                else:
                    decision = "DEGRADED"
                    limits.append("Backlog authority unavailable")
            elif phase != "accept" and s["evidence"] == "sufficient":
                link("revalidate-for-acceptance")
    elif phase == "learn":
        if s["outcome"] != "accepted":
            link("reconcile-result")
        else:
            provider("reconcile-learning", KNOWLEDGE, "checkpoint")
            if goal_mode and s.get("cycleObservationRef") and RETROSPECTIVE in skills:
                link("audit-flow-cycle", skill=RETROSPECTIVE, operation="flow-cycle",
                     observationRef=s["cycleObservationRef"])
            link("checkpoint-supervisor")
    elif phase == "release":
        if ownership not in {"clear", "terminated"}:
            reconcile()
        elif resources!="clear":
            decision="RECONCILE"
            lenses.append("references/resource-adoption.md")
            link("reconcile-live-resources")
        else:
            link("release-owned-resources")
            link("checkpoint-supervisor")
    return {"schemaVersion": 1, "kind": "delegated-loop-affordances", "decision": decision,
            "lenses": lenses[:2], "_links": links, "limitations": limits, "authorized": False}

def main():
    try:
        if len(sys.argv) != 2:
            raise ValueError("usage: affordances.py FILE|-")
        raw = sys.stdin.read(65537) if sys.argv[1] == "-" else Path(sys.argv[1]).read_bytes()
        if len(raw) > 65536:
            raise ValueError("state too large")
        print(json.dumps(route(json.loads(raw)), ensure_ascii=False, sort_keys=True))
        return 0
    except (OSError, ValueError, TypeError, UnicodeError) as exc:
        print(str(exc), file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
