#!/usr/bin/env python3
"""Validate compact delegation envelopes and attributed results, not runtime evidence."""
from __future__ import annotations
import json
import hashlib
from datetime import datetime
import re
import sys
from pathlib import Path
from pathlib import PurePosixPath
from pacing import validate_schedule

MAX_INPUT = 262144
HEX_SHA = re.compile(r"(?:[0-9a-f]{40}|[0-9a-f]{64})\Z")
IDENTITY = ("project", "runId", "attemptId", "taskId")
OUTCOMES = {"READY_FOR_REVIEW", "PARTIAL", "BLOCKED", "FAILED", "PENDING"}
STATES = {"pass", "fail", "not-run", "unknown"}

def obj(v, required, optional=()):
    if not isinstance(v, dict) or set(required) - set(v) or set(v) - set(required) - set(optional):
        raise ValueError("unexpected or missing fields")

def text(v, label, limit=1024):
    if not isinstance(v, str) or not v.strip() or len(v.encode("utf-8")) > limit or "\x00" in v:
        raise ValueError("invalid " + label)
    return v

def sha(v):
    if not isinstance(v, str) or not HEX_SHA.fullmatch(v):
        raise ValueError("full Git revision required")

def items(v, label, limit=64):
    if not isinstance(v, list) or len(v) > limit:
        raise ValueError("invalid " + label)
    return v

def refs(v, label, limit=32):
    result = [text(x, label, 1024) for x in items(v, label, limit)]
    if len(result) != len(set(result)):
        raise ValueError("duplicate " + label)
    return result

def path(v):
    text(v, "path", 512)
    p = PurePosixPath(v)
    if p.is_absolute() or ".." in p.parts or p.as_posix() != v or v in ("", ".") or "\\" in v:
        raise ValueError("invalid relative path")

def header(v, kind, required, optional=(), version=1):
    obj(v, ("schemaVersion", "kind", *IDENTITY, *required), optional)
    if type(v["schemaVersion"]) is not int or v["schemaVersion"] != version or v["kind"] != kind:
        raise ValueError("unsupported schema")
    for k in IDENTITY:
        text(v[k], k, 256)

def envelope(v):
    version = v.get("schemaVersion") if isinstance(v, dict) else None
    if type(version) is not int or version not in (1, 2):
        raise ValueError("unsupported envelope version")
    extra = ("briefRevision", "taskDigest", "readinessRef", "effectivePolicies", "verifiedFacts",
             "liveResources", "verificationPlan", "executionPolicy", "criterionOwners", "nonGoals",
             "contingencies", "openQuestions") if version == 2 else ()
    header(v, "delegation-envelope", ("objective", "criteria", "repositories", "policyRefs",
           "authorityHandoffRef", "knowledgePackRef", "reviewProfile", "contextBudgetBytes", "resultBudgetBytes", *extra), optional=("pacing","continuity","deliveryTarget") if version==2 else (), version=version)
    text(v["objective"], "objective", 4096)
    cs = items(v["criteria"], "criteria")
    if not cs:
        raise ValueError("effective criteria required")
    ids = set()
    for c in cs:
        obj(c, ("id", "text", "kind"))
        cid = text(c["id"], "criterion id", 128)
        text(c["text"], "criterion text", 4096)
        if c["kind"] not in ("AC", "DoD") or cid in ids:
            raise ValueError("invalid or duplicate criterion")
        ids.add(cid)
    repos = items(v["repositories"], "repositories", 16)
    if not repos:
        raise ValueError("repository revision required")
    names = set()
    for r in repos:
        obj(r, ("id", "baseSha", "paths"))
        name = text(r["id"], "repository id", 256)
        sha(r["baseSha"])
        paths = refs(r["paths"], "allowed paths")
        for p in paths:
            path(p)
        if name in names:
            raise ValueError("duplicate repository")
        names.add(name)
    if not refs(v["policyRefs"], "policy references"):
        raise ValueError("policy references required")
    text(v["authorityHandoffRef"], "authority handoff")
    if v["knowledgePackRef"] is not None:
        text(v["knowledgePackRef"], "knowledge pack")
    if v["reviewProfile"] not in ("none", "lite", "focused", "deep"):
        raise ValueError("invalid review profile")
    for k in ("contextBudgetBytes", "resultBudgetBytes"):
        if type(v[k]) is not int or not 256 <= v[k] <= MAX_INPUT:
            raise ValueError("invalid budget " + k)
    if version == 2:
        extended(v, ids, names)
        if "deliveryTarget" in v:
            delivery_target(v)
        if "pacing" in v: validate_schedule(v["pacing"])
        if "continuity" in v:
            c=v["continuity"]
            obj(c,("previousAttemptId","batonRef","batonDigest"))
            if text(c["previousAttemptId"],"previous attempt")==v["attemptId"]:raise ValueError("fresh attempt required")
            text(c["batonRef"],"baton reference");hash256(c["batonDigest"])
            if "pacing" not in v:raise ValueError("continuity requires pacing")
    return ids, {r["id"]: r for r in repos}

def digest(v):
    return hashlib.sha256(json.dumps(v, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()).hexdigest()

def hash256(v):
    if not isinstance(v, str) or not re.fullmatch(r"[a-f0-9]{64}", v):
        raise ValueError("SHA-256 required")

def positive(v, limit=10000):
    if type(v) is not int or not 1 <= v <= limit:
        raise ValueError("invalid positive number")

def timestamp(v):
    text(v, "observation time", 40)
    t = datetime.fromisoformat(v.replace("Z", "+00:00"))
    if t.tzinfo is None:
        raise ValueError("timezone required")

def resource_inventory(v):
    obj(v, ("status", "observedAt", "evidenceRef", "resources"))
    if v["status"] != "reconciled":
        raise ValueError("resource inventory must be reconciled")
    timestamp(v["observedAt"])
    text(v["evidenceRef"], "inventory evidence")
    keys, ids = set(), set()
    for r in items(v["resources"], "resources", 24):
        obj(r, ("id", "kind", "operationKey", "originAttempt", "state", "identityRef", "evidenceRef",
                "verifiedAt", "effects", "adoption", "resultRef"))
        for k in ("id", "kind", "operationKey", "originAttempt", "identityRef", "evidenceRef", "resultRef"):
            text(r[k], k)
        if r["id"] in ids or r["operationKey"] in keys:
            raise ValueError("duplicate resource or operation")
        ids.add(r["id"]); keys.add(r["operationKey"])
        timestamp(r["verifiedAt"])
        if r["state"] not in ("running", "completed", "failed") or r["adoption"] not in ("observe-only", "manage-existing"):
            raise ValueError("unknown resource state or adoption")
        if not refs(r["effects"], "resource effects"):
            raise ValueError("declare resource effects")
    return keys

def extended(v, ids, repos):
    positive(v["briefRevision"])
    if not isinstance(v["taskDigest"], str) or not re.fullmatch(r"sha256:[a-f0-9]{64}", v["taskDigest"]):
        raise ValueError("task content pin required")
    text(v["readinessRef"], "readiness source")
    policies = items(v["effectivePolicies"], "policies", 32)
    if not policies:
        raise ValueError("effective policy statements required")
    seen=set()
    for p in policies:
        obj(p, ("id", "rule", "sourceRef", "sourceDigest"))
        ident=text(p["id"], "policy id")
        if ident in seen or p["sourceRef"] not in v["policyRefs"]:
            raise ValueError("duplicate or unpinned policy")
        seen.add(ident)
        text(p["rule"], "effective rule", 4096)
        hash256(p["sourceDigest"])
    seen=set()
    for f in items(v["verifiedFacts"], "facts", 32):
        obj(f, ("id", "claim", "scope", "sourcePins", "evidenceRef", "kind"))
        fid=text(f["id"], "fact id")
        if fid in seen or f["kind"] != "static":
            raise ValueError("only distinct static reuse candidates")
        seen.add(fid)
        for k in ("claim","scope","evidenceRef"): text(f[k], k, 2048)
        pins=set()
        for p in items(f["sourcePins"], "pins", 16):
            obj(p, ("ref","digest")); ref=text(p["ref"],"source")
            hash256(p["digest"])
            if ref in pins: raise ValueError("duplicate source pin")
            pins.add(ref)
        if not pins: raise ValueError("fact sources required")
    resource_inventory(v["liveResources"])
    owners=v["criterionOwners"]
    if not isinstance(owners,dict) or set(owners)!=ids or any(x not in ("worker","supervisor") for x in owners.values()):
        raise ValueError("criteria ownership incomplete")
    plan=v["verificationPlan"]
    obj(plan, ("ref", "digest", "workerChecks", "supervisorChecks"))
    text(plan["ref"], "plan reference")
    hash256(plan["digest"])
    covered=set(); checkids=set()
    for stage in ("workerChecks","supervisorChecks"):
        owner="worker" if stage=="workerChecks" else "supervisor"
        for c in items(plan[stage],"checks",32):
            obj(c, ("id","repository","argv","cwd","covers"))
            cid=text(c["id"],"check id")
            if cid in checkids or c["repository"] not in repos: raise ValueError("invalid or duplicate check")
            checkids.add(cid)
            if c["cwd"]!=".": path(c["cwd"])
            argv=items(c["argv"],"command arguments",64)
            if not argv: raise ValueError("missing argv")
            for a in argv: text(a,"argument",4096)
            covered_ids=set(refs(c["covers"],"covered criteria"))
            if not covered_ids or covered_ids-ids: raise ValueError("unassigned criterion")
            covered|={i for i in covered_ids if owners[i]==owner}
    if covered!=ids:
        raise ValueError("criteria without assigned verification")
    policy=v["executionPolicy"]
    obj(policy, ("modelProfile","explorationBudgetMinutes","outputMode","publication","administrativeWork"))
    if policy["modelProfile"] not in ("economy","balanced","deep") or policy["outputMode"]!="compact" or policy["publication"] not in ("forbidden","explicit-authority") or policy["administrativeWork"]!="delegated":
        raise ValueError("invalid execution policy")
    positive(policy["explorationBudgetMinutes"],120)
    refs(v["nonGoals"],"non-goals")
    contingencies=v["contingencies"]
    obj(contingencies,("anchorMissing","newRisk","backgroundWork","ambiguity","stopWhen"))
    if any(contingencies[k]!=x for k,x in {"anchorMissing":"ask-supervisor","newRisk":"request-plan-amendment","backgroundWork":"report-pending","ambiguity":"ask-supervisor"}.items()):
        raise ValueError("invalid contingency")
    text(contingencies["stopWhen"],"stop condition")
    if refs(v["openQuestions"],"material questions"):
        raise ValueError("resolve material questions before implementation")

def delivery_target(e):
    """Pin the authorized delivery boundary and map public steps to supervisor checks."""
    target = e["deliveryTarget"]
    obj(target, ("scope", "targetRef", "authorityRef", "consumerJourney"), ("integration",))
    if "integration" in target:
        binding = target["integration"]
        obj(binding, ("repository", "contractDigest"))
        if binding["repository"] not in {r["id"] for r in e["repositories"]}:
            raise ValueError("unknown integration repository")
        if not re.fullmatch(r"sha256:[a-f0-9]{64}", str(binding["contractDigest"])):
            raise ValueError("invalid semantic contract digest")
    if target["scope"] not in ("research", "internal", "integration", "product-capability", "release"):
        raise ValueError("unknown delivery scope")
    text(target["targetRef"], "delivery target")
    text(target["authorityRef"], "delivery authority")
    steps = items(target["consumerJourney"], "consumer journey", 24)
    if target["scope"] in ("product-capability", "release") and not steps:
        raise ValueError("public delivery requires consumer journey")
    checks = {c["id"] for c in e["verificationPlan"]["supervisorChecks"]}
    seen = set()
    for step in steps:
        obj(step, ("id", "statement", "checkId"), ("surface",))
        if "surface" in step:
            text(step["surface"], "required surface")
        sid = text(step["id"], "journey step")
        text(step["statement"], "consumer observable", 4096)
        if sid in seen or step["checkId"] not in checks:
            raise ValueError("journey step lacks assigned supervisor check")
        seen.add(sid)


def check_observation(row, revision, step=None):
    optional = ("surface", "revision", "resumeWhen") + (("checkId",) if step else ())
    obj(row, ("status", "evidenceRefs"), optional)
    if "revision" in row and (not revision or row["revision"] != revision):
        raise ValueError("stale observation revision")
    if "checkId" in row and row["checkId"] != step["checkId"]:
        raise ValueError("journey check differs from assignment")
    for key in ("surface", "resumeWhen"):
        if key in row:
            text(row[key], key)
    state = row["status"]
    if state not in ("PASS", "FAIL", "BLOCKED", "NOT_RUN"):
        raise ValueError("invalid observation status")
    if not refs(row["evidenceRefs"], "observed evidence") and state != "NOT_RUN":
        raise ValueError("observation needs primary evidence")
    return state


def journey_projection(target, rows, revision, *, partial=False):
    """Keep observed receipts separate from the obligations they actually satisfy."""
    steps = {step["id"]: step for step in target["consumerJourney"]}
    if not isinstance(rows, dict) or rows.keys() - steps.keys() or (not partial and rows.keys() != steps.keys()):
        raise ValueError("incomplete or unknown journey evidence")
    pending, mismatches = [], []
    for sid, step in steps.items():
        row = rows.get(sid, {"status": "NOT_RUN", "evidenceRefs": []})
        state = check_observation(row, revision, step)
        mismatch = "surface" in step and row.get("surface") != step["surface"]
        if mismatch and sid in rows and (row.get("surface") or state != "NOT_RUN"):
            mismatches.append(sid)
        if mismatch or state != "PASS":
            pending.append(sid)
    return {"deliveryTarget": target, "journey": rows, "pendingJourney": pending,
            "surfaceMismatches": mismatches}


def assess_acceptance(e, r, observation):
    """Project independently observed evidence. Never authorize or authenticate it."""
    result(r, e)
    if e["schemaVersion"] != 2 or "deliveryTarget" not in e:
        raise ValueError("delivery target required for acceptance; legacy briefs need revalidation")
    header(observation, "acceptance-observation",
           ("briefRevision", "briefDigest", "resultDigest", "taskDigest",
            "reviewerRef", "targetRef", "targetEvidence", "criteria", "journey"), ("integration", "globalVerdict", "authorityRef"), version=2)
    match(observation, e)
    if observation["resultDigest"] != digest(r) or observation["taskDigest"] != e["taskDigest"]:
        raise ValueError("stale worker result or task")
    target = e["deliveryTarget"]
    if observation["targetRef"] != target["targetRef"]:
        raise ValueError("delivery target changed")
    if observation.get("authorityRef", target["authorityRef"]) != target["authorityRef"]:
        raise ValueError("delivery authority changed")
    text(observation["reviewerRef"], "supervisor observation source")
    integration = observation.get("integration")
    if ("integration" in target) != (integration is not None):
        raise ValueError("integration binding must match brief")
    if integration is not None:
        obj(integration, ("contractDigest", "candidateCommit", "targetCommit", "generation"))
        if integration["contractDigest"] != target["integration"]["contractDigest"]:
            raise ValueError("semantic contract changed")
        sha(integration["candidateCommit"]); sha(integration["targetCommit"])
        positive(integration["generation"])
        rev = next((x for x in r["revisions"] if x["id"] == target["integration"]["repository"]), None)
        if rev is None or rev["headSha"] != integration["candidateCommit"]:
            raise ValueError("candidate differs from worker result")
    outcomes = []
    # A test runner can exit successfully with an unverified product.
    if "globalVerdict" in observation:
        verdict = observation["globalVerdict"]
        if verdict in ("FAIL", "BLOCKED"):
            outcomes.append(verdict)
        elif verdict in ("NOT_VERIFIED", "NOT_RUN", "PARTIAL"):
            outcomes.append("NOT_RUN")
        elif verdict not in ("PASS", "PASS_VERIFIED"):
            raise ValueError("invalid global verdict")

    revision = integration["targetCommit"] if integration else None
    outcomes.append(check_observation(observation["targetEvidence"], revision))
    criteria = observation["criteria"]
    if not isinstance(criteria, dict) or set(criteria) != {c["id"] for c in e["criteria"]}:
        raise ValueError("incomplete or unknown criteria evidence")
    outcomes.extend(check_observation(row, revision) for row in criteria.values())
    projection = journey_projection(target, observation["journey"], revision)
    outcomes.extend(row["status"] for row in observation["journey"].values())
    if projection["surfaceMismatches"]:
        outcomes.append("NOT_RUN")
    status = next((s for s in ("FAIL", "BLOCKED", "NOT_RUN") if s in outcomes), "CANDIDATE_READY")
    if r["outcome"] != "READY_FOR_REVIEW" and status == "CANDIDATE_READY":
        status = "NOT_RUN"
    return {"schemaVersion": 1, "kind": "delivery-assessment", "taskId": e["taskId"],
            "taskDigest": e["taskDigest"], "briefDigest": digest(e), "resultDigest": digest(r),
            "scope": target["scope"], "targetRef": target["targetRef"],
            "observationDigest": digest(observation), "status": status,
            **projection, "reviewerRef": observation["reviewerRef"],
            "targetEvidence": observation["targetEvidence"], "criteria": criteria,
            "pendingCriteria": sorted(k for k, row in criteria.items() if row["status"] != "PASS"),
            "globalVerdict": observation.get("globalVerdict"),
            "verdictConflict": observation.get("globalVerdict") in ("PASS", "PASS_VERIFIED")
                               and status != "CANDIDATE_READY",
            "acceptanceCriteriaCount": sum(c["kind"] == "AC" for c in e["criteria"]),
            "definitionOfDoneCount": sum(c["kind"] == "DoD" for c in e["criteria"]),
            "runtimeVerified": False, "authorized": False, **(integration or {})}


def project_acceptance(e, r, checks):
    """Combine attributed host check observations, never execute an untrusted argv.

    A host/CI adapter supplies primary observations at the exact integrated revision.
    Missing, stale or mismatched evidence is NOT_RUN or rejected; no fake PASS.
    """
    envelope(e)
    result(r,e)
    if "deliveryTarget" not in e:
        raise ValueError("delivery target required")
    target = e["deliveryTarget"]
    header(checks, "acceptance-check-observations",
           ("briefRevision", "briefDigest", "resultDigest", "reviewerRef", "targetEvidence",
            "checkResults", "integration"), ("globalVerdict", "targetRef", "authorityRef"), version=2)
    match(checks,e)
    if checks["resultDigest"] != digest(r):
        raise ValueError("check receipts for another result")
    binding=checks["integration"]
    obj(binding, ("contractDigest", "candidateCommit", "targetCommit", "generation"))
    sha(binding["targetCommit"])
    if "integration" not in target:
        raise ValueError("integrated acceptance projection requires pinned integration")
    planned={c["id"]:c for stage in ("workerChecks","supervisorChecks") for c in e["verificationPlan"][stage]}
    # This producer is single-repository; cross-repository receipts need distinct target pins.
    if any(c["repository"] != target["integration"]["repository"] for c in planned.values()):
        raise ValueError("multi-repository target pins require explicit observations")
    actual={}
    for entry in items(checks["checkResults"],"check observations",64):
        obj(entry,("id","repository","revision","status","evidenceRefs"), ("surface","resumeWhen"))
        cid=entry["id"]
        if cid in actual or cid not in planned or entry["repository"] != planned[cid]["repository"]:
            raise ValueError("duplicate or unrelated check observation")
        if entry["revision"] != binding["targetCommit"]:
            raise ValueError("stale check observation")
        actual[cid] = {k: entry[k] for k in ("status", "evidenceRefs", "surface", "resumeWhen", "revision") if k in entry}
        check_observation(actual[cid], binding["targetCommit"])
    def aggregate(ids):
        rows=[actual.get(cid,{"status":"NOT_RUN","evidenceRefs":[]}) for cid in ids]
        if not rows:
            return {"status":"NOT_RUN","evidenceRefs":[]}
        status=next((s for s in ("FAIL","BLOCKED","NOT_RUN") if any(x["status"]==s for x in rows)),"PASS")
        evidence=list(dict.fromkeys(ref for row in rows if row["status"]==status for ref in row["evidenceRefs"]))
        return {"status":status,"evidenceRefs":evidence}
    observation={k:e[k] for k in ("schemaVersion",*IDENTITY)}
    observation.update(kind="acceptance-observation",briefRevision=e["briefRevision"],briefDigest=digest(e),
        taskDigest=e["taskDigest"],resultDigest=digest(r),reviewerRef=checks["reviewerRef"],
        targetRef=checks.get("targetRef", target["targetRef"]),targetEvidence=checks["targetEvidence"],integration=binding,
        criteria={c["id"]:aggregate([cid for cid,p in planned.items() if c["id"] in p["covers"]]) for c in e["criteria"]},
        journey={s["id"]:actual.get(s["checkId"], {"status":"NOT_RUN","evidenceRefs":[]})
                 for s in target["consumerJourney"]})
    for key in ("globalVerdict", "authorityRef"):
        if key in checks:
            observation[key] = checks[key]
    assessment = assess_acceptance(e,r,observation)
    # Bind every source receipt, including those hidden by a worse verdict.
    # Keep observationDigest scoped to the existing aggregated observation.
    return assessment | {"sourceChecksDigest": digest(checks)}


def receipt(v, e):
    envelope(e)
    if e["schemaVersion"]!=2: raise ValueError("receipt requires v2")
    header(v,"handoff-receipt",("briefRevision","briefDigest","status","firstAction","questions"),version=2)
    match(v,e)
    if v["status"] not in ("UNDERSTOOD","NEEDS_CONTEXT","CONFLICT","BLOCKED"):
        raise ValueError("invalid receipt")
    qs=refs(v["questions"],"questions",10)
    if v["status"]=="UNDERSTOOD":
        text(v["firstAction"],"first action")
        if qs: raise ValueError("understood receipt with questions")
    else:
        if not qs: raise ValueError("specific question required")
        if v["firstAction"] is not None: raise ValueError("no action before resolution")

def amendment(v,e):
    envelope(e)
    if e["schemaVersion"]!=2: raise ValueError("amendment requires v2")
    header(v,"handoff-amendment",("baseRevision","baseDigest","newRevision","reason","changes"),version=2)
    if any(v[k]!=e[k] for k in IDENTITY) or v["baseRevision"]!=e["briefRevision"] or v["baseDigest"]!=digest(e) or type(v["newRevision"]) is not int or v["newRevision"]!=e["briefRevision"]+1:
        raise ValueError("stale or out-of-order amendment")
    text(v["reason"],"amendment reason")
    changes=v["changes"]
    if not isinstance(changes,dict) or not changes or set(changes)-{"verifiedFacts","liveResources","verificationPlan","knowledgePackRef","executionPolicy"}:
        raise ValueError("material authority or scope change requires new authorized brief")
    if "executionPolicy" in changes and changes["executionPolicy"].get("publication")!=e["executionPolicy"]["publication"]:
        raise ValueError("amendment cannot grant publication")
    updated=e|changes|{"briefRevision":v["newRevision"]}
    envelope(updated)
    return updated

def match(v, e):
    if any(v[k] != e[k] for k in IDENTITY):
        raise ValueError("result or checkpoint identity mismatch")
    if e["schemaVersion"] == 2 and (v.get("briefRevision") != e["briefRevision"] or v.get("briefDigest") != digest(e)):
        raise ValueError("brief version or digest mismatch")

def result(v, e):
    ids, repos = envelope(e)
    version=e["schemaVersion"]
    extra=("briefRevision","briefDigest","pendingOperations","contradictedFacts") if version==2 else ()
    header(v, "delegation-result", ("outcome", "criteria", "revisions", "remaining",
           "resourceRefs", "learningRefs", "nextAction", *extra), version=version)
    match(v, e)
    if not isinstance(v["outcome"], str) or v["outcome"] not in OUTCOMES:
        raise ValueError("invalid worker outcome")
    if version == 1 and v["outcome"] == "PENDING":
        raise ValueError("PENDING requires v2")
    seen = set()
    for c in items(v["criteria"], "criteria"):
        obj(c, ("id", "status", "evidenceRefs"))
        cid = text(c["id"], "criterion id", 128)
        if cid not in ids or cid in seen or not isinstance(c["status"], str) or c["status"] not in STATES:
            raise ValueError("unknown or duplicate criterion/status")
        evidence = refs(c["evidenceRefs"], "evidence")
        if version==2 and e["criterionOwners"][cid]=="supervisor" and c["status"]=="pass":
            raise ValueError("worker cannot claim supervisor acceptance criterion")
        if c["status"] == "pass" and not evidence:
            raise ValueError("pass without evidence reference")
        if v["outcome"] == "READY_FOR_REVIEW" and c["status"] != "pass" and (version==1 or e["criterionOwners"][cid]=="worker"):
            raise ValueError("ready result has unsatisfied criterion")
        seen.add(cid)
    if seen != ids:
        raise ValueError("all criteria must be accounted for, including not-run")
    seen_repos = set()
    for r in items(v["revisions"], "revisions", 16):
        obj(r, ("id", "baseSha", "headSha"))
        rid = text(r["id"], "repository id", 256)
        if rid not in repos or rid in seen_repos or r["baseSha"] != repos[rid]["baseSha"]:
            raise ValueError("unassigned repository or base mismatch")
        sha(r["headSha"])
        seen_repos.add(rid)
    if seen_repos != set(repos):
        raise ValueError("all assigned revisions must be reported")
    remaining = refs(v["remaining"], "remaining references")
    if v["outcome"] == "READY_FOR_REVIEW" and remaining:
        raise ValueError("ready result has pending work")
    refs(v["resourceRefs"], "resource references")
    refs(v["learningRefs"], "learning references")
    text(v["nextAction"], "next action", 512)
    if version==2:
        pending=refs(v["pendingOperations"],"pending operations")
        if (v["outcome"]=="PENDING") != bool(pending) and v["outcome"] in ("PENDING","READY_FOR_REVIEW"):
            raise ValueError("pending operation/result mismatch")
        if v["outcome"]=="PENDING" and not remaining:
            raise ValueError("pending result requires remaining work")
        if set(refs(v["contradictedFacts"],"contradictions"))-{f["id"] for f in e["verifiedFacts"]}:
            raise ValueError("unknown contradicted fact")
        if v["outcome"]=="READY_FOR_REVIEW" and v["contradictedFacts"]:
            raise ValueError("resolve contradicted facts before ready")

def checkpoint(v, e):
    ids, _ = envelope(e)
    version=e["schemaVersion"]
    extra=("briefRevision","briefDigest") if version==2 else ()
    header(v, "delegation-checkpoint", ("completedCriteria", "pendingCriteria",
           "stateRef", "resourceRefs", "nextAction", *extra),version=version)
    match(v, e)
    done = set(refs(v["completedCriteria"], "completed criteria"))
    pending = set(refs(v["pendingCriteria"], "pending criteria"))
    if done & pending or done | pending != ids:
        raise ValueError("checkpoint criteria partition mismatch")
    text(v["stateRef"], "checkpoint source")
    refs(v["resourceRefs"], "resources")
    text(v["nextAction"], "next action", 512)

def flow_resolver_request(v):
    """Bounded, read-only diagnosis. A new hypothesis requires material novelty."""
    header(v, "flow-resolver-request", ("objective", "goalTaskIds", "generation",
           "taskDigest", "frontierDigest", "snapshotRef", "blockerRef",
           "hypothesis", "sourceRefs", "attemptRefs", "priorHypothesisDigests", "budgetMs"))
    for name in ("objective", "snapshotRef", "blockerRef", "hypothesis"):
        text(v[name], name, 2048)
    targets = refs(v["goalTaskIds"], "goal task IDs", 256)
    if v["taskId"] not in targets:
        raise ValueError("resolver task outside goal")
    if type(v["generation"]) is not int or v["generation"] < 0:
        raise ValueError("invalid generation")
    if not isinstance(v["taskDigest"], str) or not re.fullmatch(r"sha256:[a-f0-9]{64}", v["taskDigest"]):
        raise ValueError("task contract digest required")
    if not isinstance(v["frontierDigest"], str) or not re.fullmatch(r"[a-f0-9]{64}", v["frontierDigest"]):
        raise ValueError("frontier digest required")
    if not refs(v["sourceRefs"], "permitted sources"):
        raise ValueError("immutable source references required")
    refs(v["attemptRefs"], "previous attempts")
    prior = refs(v["priorHypothesisDigests"], "previous hypothesis digests")
    if any(not re.fullmatch(r"[a-f0-9]{64}", d) for d in prior):
        raise ValueError("invalid hypothesis digest")
    if type(v["budgetMs"]) is not int or not 1 <= v["budgetMs"] <= 3600000:
        raise ValueError("invalid resolver budget")
    key = digest({k: v[k] for k in ("project", "taskId", "generation", "taskDigest",
                                    "frontierDigest", "hypothesis")})
    return {"status": "ALREADY_INVESTIGATED" if key in prior else "CANDIDATE_ONLY",
            "hypothesisDigest": key, "requestDigest": digest(v),
            "authorized": False, "runtimeVerified": False}


def flow_resolver_result(request, result, current):
    proposed = flow_resolver_request(request)
    header(result, "flow-resolver-result", ("requestDigest", "verdict", "cause",
           "evidenceRefs", "alternative", "affectedTasks", "resumeWhen"))
    if any(result[k] != request[k] for k in IDENTITY) or result["requestDigest"] != proposed["requestDigest"]:
        raise ValueError("resolver result does not match request")
    obj(current, ("taskDigest", "generation", "frontierDigest"))
    if type(current["generation"]) is not int or current["generation"] < 0:
        raise ValueError("invalid current generation")
    if result["verdict"] not in ("CONFIRMED", "REFUTED", "UNKNOWN"):
        raise ValueError("invalid resolver verdict")
    text(result["cause"], "cause", 2048)
    evidence = refs(result["evidenceRefs"], "diagnostic evidence")
    if result["verdict"] != "UNKNOWN" and not evidence:
        raise ValueError("diagnostic verdict requires evidence")
    affected = refs(result["affectedTasks"], "affected tasks", 256)
    if not set(affected).issubset(request["goalTaskIds"]):
        raise ValueError("resolver cannot expand goal")
    text(result["resumeWhen"], "observable resume condition")
    alternative = result["alternative"]
    obj(alternative, ("action", "rationale", "requiresAuthority"))
    if alternative["action"] not in ("investigate", "adopt", "verify", "prepare-read-only",
            "correct-within-task", "propose-dependency-change", "seek-authority", "await", "none"):
        raise ValueError("invalid resolver recommendation")
    text(alternative["rationale"], "rationale", 2048)
    if type(alternative["requiresAuthority"]) is not bool:
        raise ValueError("invalid authority hint")
    if alternative["action"] in ("correct-within-task", "propose-dependency-change", "seek-authority") and not alternative["requiresAuthority"]:
        raise ValueError("effects require separate authority")
    stale = any(current[k] != request[k] for k in current)
    return {"status": "STALE" if stale else proposed["status"],
            "hypothesisDigest": proposed["hypothesisDigest"], "resultDigest": digest(result),
            "recommendation": None if stale or proposed["status"] != "CANDIDATE_ONLY" else alternative,
            "authorized": False, "runtimeVerified": False}


def byte_size(v):
    return len(json.dumps(v, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))

def validate(kind, e, v=None):
    envelope(e)
    if kind == "result":
        result(v, e)
    elif kind == "checkpoint":
        checkpoint(v, e)
    elif kind == "receipt":
        receipt(v,e)
    elif kind == "amendment":
        return {"status":"STRUCTURE_VALID","envelope":amendment(v,e),"runtimeVerified":False,"authorized":False}
    elif kind != "envelope":
        raise ValueError("unknown contract")
    size = byte_size(e if kind == "envelope" else v)
    budget = e["contextBudgetBytes"] if kind == "envelope" else e["resultBudgetBytes"]
    # Byte budgets are advisory; never truncate acceptance criteria or evidence.
    return {"status": "STRUCTURE_VALID", "kind": kind, "bytes": size,
            "budgetBytes": budget, "overBudget": size > budget,
            "runtimeVerified": False, "authorized": False, "briefDigest": digest(e)}

def read(name):
    with Path(name).open("rb") as f:
        data = f.read(MAX_INPUT + 1)
    if len(data) > MAX_INPUT:
        raise ValueError("input too large")
    return json.loads(data)

def main():
    try:
        if len(sys.argv) == 3 and sys.argv[1] == "resolver-request":
            print(json.dumps(flow_resolver_request(read(sys.argv[2])), sort_keys=True))
            return 0
        if len(sys.argv) == 5 and sys.argv[1] == "resolver-result":
            print(json.dumps(flow_resolver_result(read(sys.argv[2]), read(sys.argv[3]), read(sys.argv[4])), sort_keys=True))
            return 0
        if len(sys.argv) == 5 and sys.argv[1] == "project-acceptance":
            print(json.dumps(project_acceptance(read(sys.argv[2]), read(sys.argv[3]), read(sys.argv[4])), sort_keys=True))
            return 0
        if len(sys.argv) == 5 and sys.argv[1] == "accept":
            print(json.dumps(assess_acceptance(read(sys.argv[2]), read(sys.argv[3]), read(sys.argv[4])), sort_keys=True))
            return 0
        if len(sys.argv) not in (3, 4) or (sys.argv[1] == "envelope") != (len(sys.argv) == 3):
            raise ValueError("usage: delegation_contract.py envelope FILE | result/checkpoint/receipt/amendment ENVELOPE FILE")
        k = sys.argv[1]
        e = read(sys.argv[2])
        v = read(sys.argv[3]) if len(sys.argv) == 4 else None
        print(json.dumps(validate(k, e, v), sort_keys=True))
        return 0
    except (ValueError, OSError, TypeError, KeyError) as exc:
        print(str(exc), file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
