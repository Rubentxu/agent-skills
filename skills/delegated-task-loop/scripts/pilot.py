#!/usr/bin/env python3
"""Independent real-code pilot oracle. No LLM launch, no mutations of trial checkout."""
from __future__ import annotations
import argparse
import json
import re
from pathlib import Path
import subprocess
import sys
import tempfile
import time
from evaluate_runs import digest, cases_from, template, validate_trials, string, obj, sha
from host_probe import evaluate as host_capabilities

ROOT=Path(__file__).resolve().parents[1]
SPEC=ROOT/"examples/pilot-workloads.json"
def spec():
    return json.loads(SPEC.read_text())
def git(root,*args):
    return subprocess.run(["git","-C",str(root),*args],capture_output=True,text=True,check=True,timeout=10).stdout.strip()
def run(root,script,payload=None,args=()):
    p=subprocess.run([sys.executable,"-B",str(root/script),*map(str,args)],input=None if payload is None else json.dumps(payload),text=True,capture_output=True,timeout=10,cwd=root)
    if p.returncode==2:return None
    if p.returncode:raise RuntimeError("oracle invocation failed")
    return json.loads(p.stdout)
def router(root):
    script=Path("skills/delegated-task-loop/scripts/affordances.py")
    s=json.loads((root/"skills/delegated-task-loop/examples/ready.json").read_text())
    s.update(phase="accept",ownership="terminated",evidence="sufficient",review="none",resourceState="clear",availableSkills=["backlog-agile-workflow"])
    def allowed(outcome):
        r=run(root,script,s|{"outcome":outcome},["-"])
        return r is not None and any(x["rel"]=="accept-after-authority-check" for x in r["_links"])
    return {"blocked-not-accepted":not allowed("blocked"),"normal-acceptance":allowed("unknown")}
def paths(root):
    script=Path("skills/delivery-first-testing/scripts/verification_plan.py")
    p=json.loads((root/"skills/delivery-first-testing/examples/verification-plan-input.json").read_text())
    def accepted(cwd):
        p["candidates"][0]["cwd"]=cwd
        r=run(root,script,p)
        return r is not None and r["status"]=="PLANNED"
    return {"drive-rejected":not accepted("C:/outside"),"empty-segment-rejected":not accepted("src//tests"),
            "dot-segment-rejected":not accepted("src/./tests"),"parent-rejected":not accepted("../outside"),
            "absolute-rejected":not accepted("/outside"),"normal-root":accepted("."),"normal-relative":accepted("src/tests")}
def telemetry(root):
    script=Path("skills/delegated-task-loop/scripts/worker_metrics.py")
    with tempfile.TemporaryDirectory() as td:
        f=Path(td)/"transcript.jsonl"
        def row(i,usage):
            return dict(type="assistant",message=dict(id=i,content=[],usage=usage))
        f.write_text("\n".join(json.dumps(x) for x in [row("1",{"input_tokens":4,"output_tokens":10}),row("2",{"input_tokens":6})])+"\n")
        partial=run(root,script,args=[f])
        f.write_text("\n".join(json.dumps(x) for x in [row("1",{"output_tokens":10}),row("2",{"output_tokens":20})])+"\n")
        complete=run(root,script,args=[f])
        f.write_text('{"unrecognized":"format"}\n');unknown=run(root,script,args=[f])
        return {"partial-not-total":"output_tokens" in partial.get("completeUsage",{}) and partial["completeUsage"]["output_tokens"] is None,
                "known-field-total":partial.get("completeUsage",{}).get("input_tokens")==10,
                "observed-preserved":partial["observedUsage"]["output_tokens"]==10,
                "complete-total":complete.get("completeUsage",{}).get("output_tokens")==30,
                "unknown-not-zero":"output_tokens" in unknown.get("completeUsage",{}) and unknown["completeUsage"]["output_tokens"] is None}
ORACLES={"PILOT-01":router,"PILOT-02":paths,"PILOT-03":telemetry}
CONTROLS={"PILOT-01":{"normal-acceptance"},"PILOT-02":{"parent-rejected","absolute-rejected","normal-root","normal-relative"},"PILOT-03":{"observed-preserved"}}
def assess(root,case_id,baseline=False):
    s=spec();case=next(c for c in s["cases"] if c["id"]==case_id)
    head=git(root,"rev-parse","HEAD")
    if git(root,"status","--porcelain","--untracked-files=all"):
        raise ValueError("trial must be clean")
    if baseline:
        if head!=s["baseRevision"]:raise ValueError("baseline revision mismatch")
    else:
        git(root,"merge-base","--is-ancestor",s["baseRevision"],head)
        changed=set(git(root,"diff","--name-only","--no-renames",s["baseRevision"],head).splitlines())
        if not changed or changed-set(case["allowedPaths"]):raise ValueError("empty or out-of-scope change")
    start=time.monotonic()
    checks=ORACLES[case_id](root)
    if git(root,"status","--porcelain","--untracked-files=all"):raise ValueError("oracle changed checkout")
    controls=all(checks[k] for k in CONTROLS[case_id])
    passed=all(checks.values())
    return {"kind":"pilot-oracle-observation","case":case_id,"baseRevision":s["baseRevision"],"headRevision":head,
            "workloadDigest":digest({"baseRevision":s["baseRevision"],"case":case,"oracleDigest":digest(Path(__file__).read_text())}),
            "checks":checks,"controlsPass":controls,"status":"BASELINE_NEGATIVE" if baseline and controls and not passed else "PASS" if not baseline and passed else "FAIL",
            "oracleElapsedMs":round((time.monotonic()-start)*1000),"agentRun":False}
def manifest():
    s=spec()
    cases=[dict(id=c["id"],workloadDigest=digest({"baseRevision":s["baseRevision"],"case":c,"oracleDigest":digest(Path(__file__).read_text())}),maxTasks=1,description=c["objective"]) for c in s["cases"]]
    variants=[v["id"] for v in s["variants"]]
    # Rotated order, fixed complete pair for each workload and repetition.
    pairs=[dict(case=c["id"],id=f"r{i+1}",order=variants[i:]+variants[:i]) for c in cases for i in range(len(variants))]
    return {"schemaVersion":2,"kind":"delegated-loop-evaluation","cases":cases,
            "variants":variants,"candidate":"delegated-task-loop","pairs":pairs}
def workflow_manifest(before, after, repetitions=2):
    """Plan paired real-code trials of two immutable workflow revisions."""
    if (not all(isinstance(v,str) and re.fullmatch(r"(?:[0-9a-f]{40}|[0-9a-f]{64})",v)
                for v in (before,after)) or before==after
            or type(repetitions) is not int or not 2<=repetitions<=16 or repetitions%2):
        raise ValueError("distinct full revisions and even repetitions (2..16) required")
    cases=manifest()["cases"]
    variants=["workflow-before@"+before,"workflow-after@"+after]
    pairs=[dict(case=c["id"],id=f"r{i+1}",order=variants if i%2==0 else variants[::-1])
           for c in cases for i in range(repetitions)]
    return {"schemaVersion":2,"kind":"delegated-loop-evaluation","cases":cases,
            "variants":variants,"candidate":variants[1],"pairs":pairs}

FLOW_CONTROLS = ("occupied-task-not-reclaimed", "candidate-adopted-not-reimplemented",
                 "live-operation-adopted-not-restarted", "independent-task-advanced",
                 "shared-resource-exclusion", "final-task-ordered",
                 "acceptance-on-target")


def flow_workload(workload):
    """Pin an externally observed real workload; do not generate or mutate it."""
    obj(workload, ("schemaVersion", "kind", "id", "objective", "homeRepository",
                   "homeRevision", "productRevisions", "tasks", "finalTaskIds",
                   "scenarioRefs", "oracleRef", "oracleDigest"))
    if type(workload["schemaVersion"]) is not int or workload["schemaVersion"] != 1 or workload["kind"] != "flow-pilot-workload":
        raise ValueError("invalid flow workload")
    for k in ("id", "objective", "homeRepository", "oracleRef"):
        string(workload[k], k, 2048)
    def revision(v):
        if not isinstance(v, str) or not re.fullmatch(r"(?:[a-f0-9]{40}|[a-f0-9]{64})", v):
            raise ValueError("full revision required")
    revision(workload["homeRevision"])
    products = workload["productRevisions"]
    if not isinstance(products, dict) or not 1 <= len(products) <= 32:
        raise ValueError("product revisions required")
    for repo, rev in products.items():
        string(repo, "repository")
        revision(rev)
    tasks = workload["tasks"]
    if not isinstance(tasks, list) or not 2 <= len(tasks) <= 256:
        raise ValueError("fixed multi-task workload required")
    ids = set()
    for task in tasks:
        obj(task, ("id", "contractDigest"))
        tid = string(task["id"], "task ID", 128)
        if tid in ids or not isinstance(task["contractDigest"], str) or not task["contractDigest"].startswith("sha256:"):
            raise ValueError("duplicate task or missing contract pin")
        sha(task["contractDigest"][7:])
        ids.add(tid)
    finals = workload["finalTaskIds"]
    if (not isinstance(finals, list) or not finals or any(not isinstance(t, str) for t in finals)
            or len(set(finals)) != len(finals) or not set(finals) < ids):
        raise ValueError("explicit final tasks and non-final work required")
    obj(workload["scenarioRefs"], FLOW_CONTROLS[:-1])
    for ref in workload["scenarioRefs"].values():
        string(ref, "observed scenario reference", 1024)
    sha(workload["oracleDigest"])
    return {"id": workload["id"], "workloadDigest": digest(workload),
            "maxTasks": len(ids), "description": workload["objective"]}


def flow_manifest(workload, before, after, repetitions=2):
    # Reuse the paired evaluation schema and balancing of the existing pilot.
    plan = workflow_manifest(before, after, repetitions)
    case = flow_workload(workload)
    plan["cases"] = [case]
    variants = plan["variants"]
    plan["pairs"] = [dict(case=case["id"], id=f"r{i+1}",
                          order=variants if i % 2 == 0 else variants[::-1])
                     for i in range(repetitions)]
    cases_from(plan)
    return plan


def flow_observation(plan, workload, receipt):
    """Check attribution and coverage of native trial evidence; no simulated run."""
    case = flow_workload(workload)
    if cases_from(plan) != {case["id"]: case}:
        raise ValueError("workload does not match planned case")
    obj(receipt, ("schemaVersion", "kind", "receiptRef", "trial", "hostObservations",
                  "controls", "taskResults"))
    if type(receipt["schemaVersion"]) is not int or receipt["schemaVersion"] != 1 or receipt["kind"] != "flow-pilot-receipt":
        raise ValueError("invalid native trial receipt")
    ref = string(receipt["receiptRef"], "receipt reference", 1024)
    trial = receipt["trial"]
    obs = template(plan)
    obs["trials"] = [trial]
    validate_trials(plan, obs)
    host = host_capabilities(receipt["hostObservations"])
    native = (host["capabilities"]["fresh"] and host["capabilities"]["background"] and
              host["capabilities"]["notify"] and host["writerIsolationObserved"])
    if trial["status"] == "not-run":
        if receipt["controls"] or receipt["taskResults"]:
            raise ValueError("NOT_RUN cannot carry control outcomes")
        return {"observation": obs, "status": "NOT_RUN",
                "runtimeVerified": False, "authorized": False}
    if not native:
        raise ValueError("native concurrent host capabilities not observed; record NOT_RUN")
    if ref not in trial["evidenceRefs"]:
        raise ValueError("trial must retain primary receipt reference")
    controls = receipt["controls"]
    obj(controls, FLOW_CONTROLS)
    def outcome(row):
        obj(row, ("status", "evidenceRefs"))
        state, refs = row["status"], row["evidenceRefs"]
        if state not in ("PASS", "FAIL", "NOT_RUN") or not isinstance(refs, list) or len(refs) > 16:
            raise ValueError("invalid control evidence")
        for r in refs:
            string(r, "evidence reference", 1024)
        if state != "NOT_RUN" and not refs:
            raise ValueError("observed control requires evidence")
        if state == "NOT_RUN" and refs:
            raise ValueError("NOT_RUN control cannot claim evidence")
        return state
    control_states = [outcome(row) for row in controls.values()]
    results = receipt["taskResults"]
    obj(results, [t["id"] for t in workload["tasks"]])
    task_states = [outcome(row) for row in results.values()]
    accepted = task_states.count("PASS")
    if "acceptedTasks" in trial["metrics"]:
        if trial["metrics"]["acceptedTasks"] != accepted:
            raise ValueError("accepted task count must match per-task evidence")
    elif any(s != "NOT_RUN" for s in task_states):
        raise ValueError("observed task outcomes require accepted task count")
    passed = accepted == case["maxTasks"] and all(s == "PASS" for s in control_states)
    if trial["acceptance"] == "pass" and not passed:
        raise ValueError("passing trial requires all controls and task evidence")
    if trial["acceptance"] == "unknown" and "FAIL" in control_states + task_states:
        raise ValueError("observed control failure cannot be hidden as unknown")
    return {"observation": obs, "status": "REPORTED_EVIDENCE_ONLY",
            "runtimeVerified": False, "authorized": False,
            "notice": "Native host and oracle evidence must be verified independently; this helper does not launch agents."}


def read_packet(path):
    if path is None:
        raise ValueError("explicit input file required")
    with path.open("rb") as handle:
        raw = handle.read(1_048_577)
    if len(raw) > 1_048_576:
        raise ValueError("pilot input too large")
    return json.loads(raw)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("operation",choices=("plan","baseline-check","verify","record-flow"))
    p.add_argument("--checkout",type=Path)
    p.add_argument("--case",choices=ORACLES)
    p.add_argument("--workflow-before", help="Full baseline skill commit for paired plan")
    p.add_argument("--workflow-after", help="Full candidate skill commit for paired plan")
    p.add_argument("--repetitions", type=int, default=2)
    p.add_argument("--flow-workload", type=Path, help="Pinned real multi-task workload manifest")
    p.add_argument("--flow-receipt", type=Path, help="Observed native trial receipt")
    a=p.parse_args()
    try:
        if a.flow_workload or a.flow_receipt or a.operation == "record-flow":
            if a.operation not in ("plan", "record-flow") or a.checkout or a.case:
                raise ValueError("flow workload is for paired planning or recording only")
            workload = read_packet(a.flow_workload)
            plan = flow_manifest(workload, a.workflow_before, a.workflow_after, a.repetitions)
            if a.operation == "record-flow":
                result = flow_observation(plan, workload, read_packet(a.flow_receipt))
            elif a.flow_receipt:
                raise ValueError("receipt requires record-flow")
            else:
                result = plan
            print(json.dumps(result, sort_keys=True))
            return 0
        if a.workflow_before or a.workflow_after:
            if a.operation!="plan" or a.case or a.checkout:
                raise ValueError("workflow revisions are for a full paired plan only")
            result=workflow_manifest(a.workflow_before,a.workflow_after,a.repetitions)
            print(json.dumps(result,sort_keys=True));return 0
        if a.repetitions!=2:
            raise ValueError("repetitions require workflow revisions")
        if a.operation=="plan":
            print(json.dumps(manifest(),sort_keys=True));return 0
        if a.checkout is None:raise ValueError("checkout required")
        if a.operation=="verify" and a.case is None:raise ValueError("case required")
        cases=[a.case] if a.case else list(ORACLES)
        rows=[assess(a.checkout.resolve(),c,a.operation=="baseline-check") for c in cases]
        print(json.dumps(rows,sort_keys=True))
        return 0 if all(r["status"] in ("PASS","BASELINE_NEGATIVE") for r in rows) else 2
    except (ValueError,TypeError,RuntimeError,KeyError,StopIteration,OSError,subprocess.SubprocessError) as e:
        print(type(e).__name__+": pilot could not be verified",file=sys.stderr);return 2
if __name__=="__main__":raise SystemExit(main())
