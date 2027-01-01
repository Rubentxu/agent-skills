#!/usr/bin/env python3
"""Compile observed guarantee coverage into a proportional plan; never execute commands."""
from __future__ import annotations
import hashlib
import json
import re
import sys

MAX = 262144

def obj(v, keys):
    if not isinstance(v, dict) or set(v) != set(keys):
        raise ValueError("unexpected or missing fields")
def txt(v, n=1024):
    if not isinstance(v, str) or not v.strip() or len(v.encode()) > n or any(ord(c)<32 for c in v):
        raise ValueError("invalid string")
    return v
def digest(v):
    return hashlib.sha256(json.dumps(v, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode()).hexdigest()
def sha(v):
    if not isinstance(v,str) or not re.fullmatch(r"[0-9a-f]{64}",v):
        raise ValueError("full SHA-256 required")
def rev(v):
    if not isinstance(v,str) or not re.fullmatch(r"(?:[0-9a-f]{40}|[0-9a-f]{64})",v):
        raise ValueError("full Git revision required")
def rows(v, limit=64):
    if not isinstance(v,list) or len(v)>limit:
        raise ValueError("invalid inventory")
    return v
def names(v):
    a=[txt(x) for x in rows(v)]
    if len(a)!=len(set(a)):
        raise ValueError("duplicate identifier")
    return set(a)
def integer(v, maxv=10**9):
    if type(v) is not int or not 0<=v<=maxv:
        raise ValueError("invalid number")
    return v

def compile_plan(v, *, preferred=()):
    destination = {}
    if isinstance(v, dict) and "destination" in v:
        destination["destination"] = txt(v["destination"])
    obj(v, ("schemaVersion","kind","taskId","repository","baseRevision","scope","impactRef","selector",
            "budgetMs","guarantees","candidates",*destination))
    if type(v["schemaVersion"]) is not int or v["schemaVersion"]!=1 or v["kind"]!="verification-plan-input":
        raise ValueError("invalid plan input")
    for k in ("taskId","repository","impactRef"):
        txt(v[k])
    rev(v["baseRevision"])
    if v["scope"] not in ("docs","bounded","global","unknown") or v["selector"] not in ("verified","manual","unverified"):
        raise ValueError("invalid impact or selector")
    budget=integer(v["budgetMs"])
    guarantees={}
    for g in rows(v["guarantees"]):
        obj(g, ("id","statement","stage"))
        gid=txt(g["id"])
        if gid in guarantees or g["stage"] not in ("acceptance","integration"):
            raise ValueError("invalid guarantee")
        txt(g["statement"])
        guarantees[gid]=g
    if not guarantees:
        raise ValueError("guarantees required")
    candidates={}
    commands=set()
    for c in rows(v["candidates"]):
        if not isinstance(c,dict):raise ValueError("invalid candidate")
        global_gate=c.get("globalGate",False)
        c=c.copy();c.pop("globalGate",None)
        obj(c, ("id","argv","cwd","covers","stage","mandatory","independent","costMs","sourceRef"))
        if type(global_gate) is not bool or (global_gate and (c["mandatory"] is not True or c["stage"]=="integration")):
            raise ValueError("global gate must be explicit mandatory acceptance check")
        if global_gate:c["globalGate"]=True
        cid=txt(c["id"])
        if cid in candidates:
            raise ValueError("duplicate test")
        argv=rows(c["argv"])
        if not argv:
            raise ValueError("empty command")
        for a in argv:
            txt(a,4096)
        cwd=txt(c["cwd"])
        if cwd.startswith("/") or "\\" in cwd or ".." in cwd.split("/"):
            raise ValueError("cwd must be relative")
        key=(cwd,tuple(argv),c["stage"])
        if key in commands:
            raise ValueError("duplicate invocation; combine guarantees")
        commands.add(key)
        covers=names(c["covers"])
        if not covers or covers-set(guarantees):
            raise ValueError("unmapped coverage")
        if c["stage"] not in ("worker","supervisor","integration") or type(c["mandatory"]) is not bool or type(c["independent"]) is not bool:
            raise ValueError("invalid stage/flags")
        if c["independent"] and c["stage"]!="supervisor":
            raise ValueError("independent check belongs to supervisor")
        if c["stage"]=="integration" and any(guarantees[x]["stage"]=="acceptance" for x in covers):
            raise ValueError("cannot defer an acceptance guarantee")
        if c["costMs"] is not None:
            integer(c["costMs"])
        txt(c["sourceRef"])
        candidates[cid]=c
    selected=set()
    uncovered=set(guarantees)
    for cid,c in candidates.items():
        if c["mandatory"] or c["independent"]:
            selected.add(cid)
            uncovered-=set(c["covers"])
    # Reuse preferences are supplied only by replan after matching original
    # observations, unchanged check definitions and covered guarantees.
    preferred = set(preferred) & set(candidates)
    for cid in sorted(preferred):
        if uncovered.intersection(candidates[cid]["covers"]):
            selected.add(cid)
            uncovered -= set(candidates[cid]["covers"])
    while uncovered:
        options=[c for cid,c in candidates.items() if cid not in selected and uncovered.intersection(c["covers"])]
        if not options:
            break
        # Unknown costs are not zero; prefer known cost, otherwise maximize coverage.
        def rank(c):
            gain=len(uncovered.intersection(c["covers"]))
            cost=c["costMs"]
            return (cost is None, -(gain/max(1,cost)) if cost is not None else -gain, c["id"])
        c=min(options,key=rank)
        selected.add(c["id"])
        uncovered-=set(c["covers"])
    # A later, broader invocation may subsume an earlier greedy choice.
    # Remove one at a time so overlapping alternatives never leave a gap.
    optional = [candidates[k] for k in selected - preferred
                if not (candidates[k]["mandatory"] or candidates[k]["independent"])]
    def discard_order(c):
        return (c["costMs"] is None, c["costMs"] or 0, c["id"])
    for c in sorted(optional, key=discard_order, reverse=True):
        covered = {g for k in selected if k != c["id"] and candidates[k]["stage"] == c["stage"]
                   for g in candidates[k]["covers"]}
        if set(c["covers"]) <= covered:
            selected.remove(c["id"])
    ordered=sorted((candidates[x] for x in selected),key=lambda c: (("worker","supervisor","integration").index(c["stage"]),c["costMs"] is None,c["costMs"] or 0,c["id"]))
    blocking=[]
    if v["scope"]=="unknown" or v["selector"]=="unverified" or (v["scope"]=="global" and not any(c.get("globalGate") for c in ordered)):
        blocking.append("RESOLVE_IMPACT_OR_CONFIRM_REQUIRED_GLOBAL_GATE")
    if uncovered:
        blocking.append("UNCOVERED_GUARANTEES")
    costs=[c["costMs"] for c in ordered if c["stage"]!="integration"]
    known=sum(x for x in costs if x is not None)
    return {**destination,"schemaVersion":1,"kind":"verification-plan","taskId":v["taskId"],"repository":v["repository"],
            "baseRevision":v["baseRevision"],"inputDigest":digest(v),"scope":v["scope"],
            "status":"NEEDS_REFINEMENT" if blocking else "PLANNED","blocking":blocking,
            "guarantees":list(guarantees.values()),"checks":ordered,
            "excluded":[{"id":c,"reason":"coverage-already-planned"} for c in sorted(set(candidates)-selected)],
            "uncovered":sorted(uncovered),"knownAcceptanceCostMs":known,"unknownCostChecks":sum(x is None for x in costs),
            "overBudget":known>budget,"budgetMs":budget,"authorized":False,"runtimeVerified":False}

def receipts(plan, observations):
    if not isinstance(plan,dict) or plan.get("kind")!="verification-plan" or plan.get("status")!="PLANNED":
        raise ValueError("requires planned verification")
    proofs=observations.get("scopeProofs",[])
    obj(observations, ("schemaVersion","kind","planDigest","treeDigest","environmentDigest","receipts",*(("scopeProofs",) if "scopeProofs" in observations else ())))
    if type(observations["schemaVersion"]) is not int or observations["schemaVersion"]!=1 or observations["kind"]!="verification-observations" or observations["planDigest"]!=digest(plan):
        raise ValueError("plan mismatch")
    sha(observations["treeDigest"]);sha(observations["environmentDigest"])
    checks={c["id"]:c for c in plan["checks"]}
    scoped={}
    proof_ids=set()
    for p in rows(proofs):
        obj(p,("id","checkDigest","fromTreeDigest","toTreeDigest","previousDependencyDigest","currentDependencyDigest","complete","proofRef"))
        cid=txt(p["id"])
        if cid not in checks or cid in proof_ids:raise ValueError("unknown or duplicate scope proof")
        proof_ids.add(cid)
        for k in ("checkDigest","fromTreeDigest","toTreeDigest","previousDependencyDigest","currentDependencyDigest"):sha(p[k])
        if type(p["complete"]) is not bool:raise ValueError("invalid proof completeness")
        txt(p["proofRef"])
        c=checks[cid]
        # Scope evidence cannot waive global, mandatory or independent checks after tree change.
        if (plan.get("scope")=="bounded" and p["checkDigest"]==digest(c) and p["toTreeDigest"]==observations["treeDigest"]
            and p["previousDependencyDigest"]==p["currentDependencyDigest"] and p["complete"] and not(c["mandatory"] or c["independent"] or c.get("globalGate"))):
            scoped[cid]=p["fromTreeDigest"]
    seen={}
    for r in rows(observations["receipts"]):
        obj(r,("id","treeDigest","environmentDigest","outcome","runnerRef","executed","failed","skipped","role"))
        cid=txt(r["id"])
        if cid not in checks or cid in seen:
            raise ValueError("unknown or repeated check")
        sha(r["treeDigest"]);sha(r["environmentDigest"])
        txt(r["runnerRef"])
        for k in ("executed","failed","skipped"):
            integer(r[k])
        if r["failed"]>r["executed"] or r["outcome"] not in ("PASS","FAIL","BLOCKED","NOT_RUN") or r["role"] not in ("worker","supervisor","ci"):
            raise ValueError("invalid outcome")
        current=(r["treeDigest"]==observations["treeDigest"] or scoped.get(cid)==r["treeDigest"]) and r["environmentDigest"]==observations["environmentDigest"]
        good=(current and r["outcome"]=="PASS" and r["executed"]>0 and r["failed"]==0 and r["skipped"]==0
              and (not checks[cid]["independent"] or r["role"]=="supervisor"))
        seen[cid]="REUSABLE_CANDIDATE" if good else "RECHECK"
    required=[c["id"] for c in checks.values() if c["stage"]!="integration"]
    return {"kind":"verification-evidence-assessment","schemaVersion":1,
            "status":"EVIDENCE_CANDIDATES" if all(seen.get(k)=="REUSABLE_CANDIDATE" for k in required) else "NEEDS_EVIDENCE",
            "checks":{k:seen.get(k,"NOT_RUN") for k in checks},
            "planDigest":digest(plan),
            "remainingChecks":[c for c in plan["checks"] if seen.get(c["id"])!="REUSABLE_CANDIDATE"],
            "reuseCandidates":[{"id":r["id"],"runnerRef":r["runnerRef"],"scopeProofRequired":r["treeDigest"]!=observations["treeDigest"]} for r in observations["receipts"] if seen.get(r["id"])=="REUSABLE_CANDIDATE"],
            "authorized":False,"runtimeVerified":False}

def replan(payload):
    """Reuse current or explicitly scope-proven evidence without minting a verdict.

    Original receipts keep their actual execution tree. Scope proofs may be
    carried only between bounded plans for identical checks and guarantees.
    Mandatory, global and independent checks cannot cross trees.
    """
    obj(payload, ("input", "previousPlan", "observations"))
    v, old, obs = payload["input"], payload["previousPlan"], payload["observations"]
    draft = compile_plan(v)
    if not isinstance(old, dict) or old.get("taskId") != draft["taskId"] or old.get("repository") != draft["repository"]:
        raise ValueError("replan task or repository mismatch")
    assessment = receipts(old, obs)
    old_checks = {c["id"]: c for c in old["checks"]}
    old_guarantees = {g["id"]: g for g in old["guarantees"]}
    new_guarantees = {g["id"]: g for g in draft["guarantees"]}
    new_candidates = {c["id"]: {k: value for k,value in c.items() if k != "globalGate" or value} for c in v["candidates"]}
    proofs = {p["id"]: p for p in obs.get("scopeProofs",[])}
    reusable = {}
    failures = []
    for r in obs["receipts"]:
        cid = r["id"]
        if r["outcome"] in ("FAIL", "BLOCKED"):
            failures.append({"id": cid, "outcome": r["outcome"], "runnerRef": r["runnerRef"]})
        old_check = old_checks[cid]
        if (assessment["checks"][cid] == "REUSABLE_CANDIDATE"
                and old.get("destination") == draft.get("destination")
                and new_candidates.get(cid) == old_check
                and all(old_guarantees[g] == new_guarantees.get(g) for g in old_check["covers"])
                and (r["treeDigest"] == obs["treeDigest"]
                     or (old["scope"] == draft["scope"] == "bounded" and cid in proofs))):
            reusable[cid] = r
    plan = compile_plan(v, preferred=reusable)
    rebound = {"schemaVersion": 1, "kind": "verification-observations",
               "planDigest": digest(plan), "treeDigest": obs["treeDigest"],
               "environmentDigest": obs["environmentDigest"],
               "receipts": [reusable[c["id"]] for c in plan["checks"] if c["id"] in reusable]}
    carried = [proofs[r["id"]] for r in rebound["receipts"]
               if r["treeDigest"] != obs["treeDigest"]]
    if carried:
        rebound["scopeProofs"] = carried
    result = receipts(plan, rebound) if plan["status"] == "PLANNED" else None
    return {"schemaVersion": 1, "kind": "verification-replan",
            "plan": plan, "observations": rebound, "assessment": result,
            "requiresFailureTriage": bool(failures),
            "unresolvedFailures": failures, "authorized": False, "runtimeVerified": False}

def flow_observation(payload):
    """Produce a compact advisory observation for the existing flow scheduler."""
    obj(payload, ("plan", "observations", "flowContext"))
    plan, observations, context = payload["plan"], payload["observations"], payload["flowContext"]
    obj(context, ("taskId", "generation", "contractDigest", "evidenceRef"))
    if context["taskId"] != plan.get("taskId"):
        raise ValueError("flow task differs from verification plan")
    integer(context["generation"])
    pin = context["contractDigest"]
    if not isinstance(pin, str) or not pin.startswith("sha256:"):
        raise ValueError("task contract pin required")
    sha(pin[7:])
    txt(context["evidenceRef"])
    assessment = receipts(plan, observations)
    pending = assessment["remainingChecks"]
    failures = [r for r in observations["receipts"] if r["outcome"] in ("FAIL", "BLOCKED")]
    costs = [c["costMs"] for c in pending]
    kind = "stalled" if failures else "remaining-verification" if pending else "ready-to-close"
    condition = ("Triage original failed or blocked checks" if failures else
                 "Observe remaining checks on the target" if pending else
                 "Reconcile all evidence and acceptance on the target")
    return {"taskId": context["taskId"],
            "observation": {"kind": kind, "generation": context["generation"],
                "contractDigest": pin, "evidenceRef": context["evidenceRef"], "resumeWhen": condition,
                "remainingChecks": [c["id"] for c in pending],
                "remainingCostMs": None if any(c is None for c in costs) else sum(costs)},
            "planDigest": assessment["planDigest"], "treeDigest": observations["treeDigest"],
            "environmentDigest": observations["environmentDigest"],
            "failures": [{"id": r["id"], "runnerRef": r["runnerRef"], "outcome": r["outcome"]} for r in failures],
            "authorized": False, "runtimeVerified": False}


def main():
    try:
        raw=sys.stdin.buffer.read(MAX+1)
        if len(raw)>MAX: raise ValueError("input too large")
        v=json.loads(raw)
        if isinstance(v,dict) and set(v)=={"plan","observations","flowContext"}:
            result=flow_observation(v)
        elif isinstance(v,dict) and set(v)=={"input","previousPlan","observations"}:
            result=replan(v)
        elif isinstance(v,dict) and set(v)=={"plan","observations"}:
            result=receipts(v["plan"],v["observations"])
        else:
            result=compile_plan(v)
        print(json.dumps(result,ensure_ascii=False,sort_keys=True))
        return 0
    except (ValueError,TypeError,KeyError,OSError) as e:
        print(str(e),file=sys.stderr)
        return 2
if __name__=="__main__":
    raise SystemExit(main())
