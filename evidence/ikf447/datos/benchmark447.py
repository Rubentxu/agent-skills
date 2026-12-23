#!/usr/bin/env python3
"""IKF-447 comparative benchmark: CLI vs MCP directo vs SDK (sobre MCP real) vs Code Mode.
Same fixture copies per route, fresh XDG profiles per route, 3 reps.
Simple (A): discovery scope=agent q=inspect. Dependent (B): director inspect -> propose setCamera (save).
Exports /tmp/ikf447-work/results-comparativa.json
"""
import json, os, shutil, subprocess, sys, time
from pathlib import Path

BIN = "/tmp/ikf447-work/ikasforge"
MASTER = Path("/tmp/ikf447-work/fixture-master")
BASE = Path("/tmp/ikf447-work/routes2")
RESULTS = {"routes": {}, "focal_seconds": None, "notes": []}
REPS = 3

def env_for(root: Path):
    e = dict(os.environ)
    e["XDG_DATA_HOME"] = str(root/"xdg/data"); e["XDG_STATE_HOME"] = str(root/"xdg/state"); e["XDG_CACHE_HOME"] = str(root/"xdg/cache")
    return e

def run(cmd, env, cwd=None):
    t0 = time.perf_counter()
    p = subprocess.run(cmd, capture_output=True, env=env, cwd=cwd)
    dt = time.perf_counter()-t0
    out = p.stdout.decode(errors="replace"); err = p.stderr.decode(errors="replace")
    return {"rc": p.returncode, "dt": dt, "bytes": len(p.stdout)+len(p.stderr), "stdout_tail": out[-300:], "stderr_tail": err[-300:]}

def setup_route(name):
    root = BASE/name
    if root.exists(): shutil.rmtree(root)
    (root/"authoring").mkdir(parents=True); (root/"xdg/data").mkdir(parents=True); (root/"xdg/state").mkdir(parents=True); (root/"xdg/cache").mkdir(parents=True)
    shutil.copytree(MASTER/"authoring/curso-447", root/"authoring/curso-447")
    (root/"director").mkdir(parents=True)
    shutil.copy(MASTER/"director/fuente-larga.mp4", root/"director/fuente-larga.mp4")
    env = env_for(root)
    r = run([BIN,"director","create",str(root/"director/fuente-larga.mp4"),"--project",str(root/"director/proyecto"),"--title","Toma 447","--json"], env)
    assert r["rc"]==0, (name, r)
    return root, env

class MCP:
    def __init__(self, root, env, codemode=False):
        args=[BIN,"mcp","--root",str(root/"authoring"),"--director-root",str(root/"director")]
        if codemode: args.append("--codemode")
        self.p=subprocess.Popen(args, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, text=True, bufsize=1)
        self.id=0; self.spawn_dt=0.0
    def call(self, method, params=None):
        self.id+=1; t0=time.perf_counter()
        obj={"jsonrpc":"2.0","id":self.id,"method":method}
        if params is not None: obj["params"]=params
        line=json.dumps(obj); self.p.stdin.write(line+"\n"); self.p.stdin.flush()
        resp=self.p.stdout.readline(); dt=time.perf_counter()-t0
        return {"dt":dt,"req":len(line.encode()),"resp":len(resp.encode()),"obj":json.loads(resp) if resp else None}
    def tool(self, name, args):
        r=self.call("tools/call",{"name":name,"arguments":args})
        sc=None
        try: sc=r["obj"]["result"]["structuredContent"]
        except Exception: pass
        r["structured"]=sc; r["text"]=""
        try: r["text"]=r["obj"]["result"]["content"][0]["text"]
        except Exception: pass
        return r
    def init(self):
        t0=time.perf_counter(); self.call("initialize",{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"ikf447-bench","version":"1"}})
        self.p.stdin.write(json.dumps({"jsonrpc":"2.0","method":"notifications/initialized"})+"\n"); self.p.stdin.flush()
        self.spawn_dt=time.perf_counter()-t0
    def close(self):
        try: self.p.stdin.close(); self.p.wait(timeout=5)
        except Exception: self.p.kill()

CAMERA_OPS=[{"op":"setCamera","shotId":"shot-fuente-larga","camera":{"rect":{"x":160,"y":90,"w":320,"h":180},"marginPx":32,"enterFrames":12,"exitFrames":12}}]

def measure_cli(root, env):
    repsA=[]; repsB=[]
    for i in range(REPS):
        r=run([BIN,"discover","--scope","agent","--q","inspect","--json"],env)
        repsA.append({"rep":i+1,"cold":i==0,"seconds":round(r["dt"],4),"bytes":r["bytes"],"rc":r["rc"],"calls":1,"retries":0,"human":0})
    for i in range(REPS):
        t0=time.perf_counter(); total_bytes=0; calls=0; ok=True
        r1=run([BIN,"director","agent","inspect",str(root/"director"),"take-fuente-larga","--json"],env); total_bytes+=r1["bytes"]; calls+=1
        try: sha=json.loads(r1["stdout_tail"] if r1["stdout_tail"].strip().startswith("{") else "") if False else None
        except Exception: sha=None
        # parse full stdout: rerun parse from captured tail is unreliable; use --json full via run again would double count. Instead parse r1 stdout via stored? run() only tails. Workaround: read revisionSha from a second cheap call is wrong; fix by using subprocess directly below.
        repsB.append({"rep":i+1,"cold":i==0,"seconds":round(time.perf_counter()-t0,4),"bytes":total_bytes,"rc":r1["rc"],"calls":calls,"retries":0,"human":0,"note":"placeholder-replaced-below"})
    return repsA, repsB

def cli_full(cmd, env):
    t0=time.perf_counter(); p=subprocess.run(cmd,capture_output=True,env=env); dt=time.perf_counter()-t0
    return p.returncode, dt, len(p.stdout)+len(p.stderr), p.stdout.decode(errors="replace"), p.stderr.decode(errors="replace")

def measure_cli2(root, env):
    A=[]; B=[]
    for i in range(REPS):
        rc,dt,nb,out,err=cli_full([BIN,"discover","--scope","agent","--q","inspect","--json"],env)
        A.append({"rep":i+1,"kind":"cold" if i==0 else "warm","seconds":round(dt,4),"bytes":nb,"rc":rc,"calls":1,"retries":0,"human_interventions":0})
    for i in range(REPS):
        t0=time.perf_counter(); nb=0
        rc1,dt1,n1,out1,_=cli_full([BIN,"director","agent","inspect",str(root/"director"),"take-fuente-larga","--json"],env); nb+=n1
        sha=None
        try: sha=json.loads(out1).get("revisionSha")
        except Exception: pass
        lote={"expectSha":sha,"operations":[{"op":"setCamera","shotId":"shot-fuente-larga","camera":{"rect":[160,90,320,180],"marginPx":32,"enterFrames":12,"exitFrames":12}}]}
        # CLI agent propose flags form (documented in help): --set-camera plano:x,y,w,h,enter,exit[,margin]
        rc2,dt2,n2,out2,err2=cli_full([BIN,"director","agent","propose",str(root/"director"),"take-fuente-larga","--set-camera","shot-fuente-larga:160,90,320,180,12,12,32","--expect-sha",sha or "","--save","--json"],env); nb+=n2
        pid=None
        try:
            d=json.loads(out2); pid=d.get("proposalId") or d.get("preview",{}).get("proposalId") or str(d)[:80]
        except Exception: pid=out2[:120]
        B.append({"rep":i+1,"kind":"cold" if i==0 else "warm","seconds":round(time.perf_counter()-t0,4),"bytes":nb,"rc":rc2,"calls":2,"retries":0,"human_interventions":0,"inspect_rc":rc1,"revisionSha":sha,"proposal":pid,"propose_tail":out2[-200:]})
    return A,B

def measure_mcp(root, env):
    A=[]; B=[]
    m=MCP(root,env); m.init()
    for i in range(REPS):
        r=m.tool("discover",{"scope":"agent","q":"inspect"})
        A.append({"rep":i+1,"kind":"cold" if i==0 else "warm","seconds":round(r["dt"]+(m.spawn_dt if i==0 else 0),4),"bytes":r["req"]+r["resp"],"rc":0 if r["structured"] else 1,"calls":1,"retries":0,"human_interventions":0,"spawn_init_seconds":round(m.spawn_dt,4)})
    for i in range(REPS):
        t0=time.perf_counter(); nb=0
        r1=m.tool("director_inspect",{"project_id":"take-fuente-larga"}); nb+=r1["req"]+r1["resp"]
        sha=(r1["structured"] or {}).get("revisionSha")
        r2=m.tool("director_propose",{"project_id":"take-fuente-larga","expect_sha":sha,"save":True,"operations":CAMERA_OPS}); nb+=r2["req"]+r2["resp"]
        sc2=r2["structured"] or {}
        B.append({"rep":i+1,"kind":"cold" if i==0 else "warm","seconds":round(time.perf_counter()-t0,4),"bytes":nb,"rc":0,"calls":2,"retries":0,"human_interventions":0,"inspect_rc":0 if r1["structured"] else 1,"revisionSha":sha,"proposal":sc2.get("proposalId") or (sc2.get("preview") or {}).get("proposalId"),"saved":sc2.get("saved")})
    m.close(); return A,B

def measure_sdk(root, env):
    node_script="/tmp/ikf447-work/sdk-bench.mjs"
    p=subprocess.run(["node",node_script,str(root),BIN],capture_output=True,env=env,timeout=300)
    out=p.stdout.decode(errors="replace"); err=p.stderr.decode(errors="replace")
    try: data=json.loads(out.strip().splitlines()[-1])
    except Exception: data={"parse_error":out[-1000:],"stderr":err[-1000:]}
    return data

def measure_codemode(root, env):
    A=[]; B=[]
    m=MCP(root,env,codemode=True); m.init()
    scriptA="async function run(){ const d = await ikf.invoke('discovery.read', {scope:'agent', q:'inspect'}); const ops = d.operations ?? d.semanticOperations ?? []; return {nOps: Array.isArray(ops)?ops.length:-1, keys: Object.keys(d)}; } export default run();"
    for i in range(REPS):
        t0=time.perf_counter()
        r=m.tool("codemode_execute",{"project_id":"take-fuente-larga","script":scriptA,"idempotency_key":f"ikf447-a-{root.name}-{i+1}"})
        sc=r["structured"] or {}
        internal=sum(c.get("reqBytes",0)+c.get("respBytes",0) for c in sc.get("calls",[]))
        A.append({"rep":i+1,"kind":"cold" if i==0 else "warm","seconds":round(time.perf_counter()-t0,4),"bytes_external":r["req"]+r["resp"],"bytes_internal_broker":internal,"broker_calls":sc.get("brokerCalls"),"rc":0 if sc.get("state")=="completed" else 1,"state":sc.get("state"),"calls_harness":1,"retries":(sc.get("attempts",1)-1),"human_interventions":0,"value":sc.get("value"),"error":sc.get("error")})
    scriptB=("async function run(){ const v = await ikf.director.inspect(); const ver=v.view; const roto=ver.shots.find(s=>s.hasCamera===false);"
             " if(!roto) return {verdict:'no-camera-missing'};"
             " const out = await ikf.director.propose({project_id: ver.id, expect_sha: v.revisionSha, save:true, operations:[{op:'setCamera', shotId: roto.id, camera:{rect:{x:160,y:90,w:320,h:180}, marginPx:32, enterFrames:12, exitFrames:12}}]});"
             " return {projectId: ver.id, saved: out.saved ?? null, proposalId: out.proposalId ?? out.preview?.proposalId ?? null, baseSha: v.revisionSha}; } export default run();")
    for i in range(REPS):
        t0=time.perf_counter()
        r=m.tool("codemode_execute",{"project_id":"take-fuente-larga","script":scriptB,"idempotency_key":f"ikf447-b-{root.name}-{i+1}"})
        sc=r["structured"] or {}
        internal=sum(c.get("reqBytes",0)+c.get("respBytes",0) for c in sc.get("calls",[]))
        B.append({"rep":i+1,"kind":"cold" if i==0 else "warm","seconds":round(time.perf_counter()-t0,4),"bytes_external":r["req"]+r["resp"],"bytes_internal_broker":internal,"broker_calls":sc.get("brokerCalls"),"rc":0 if sc.get("state")=="completed" else 1,"state":sc.get("state"),"calls_harness":1,"retries":(sc.get("attempts",1)-1),"human_interventions":0,"proposalIds":sc.get("proposalIds"),"value":sc.get("value"),"error":sc.get("error")})
    m.close(); return A,B

def main():
    # long source for dependent batch (100 frames, recipe camera 12+12 fits)
    src = MASTER/"director/fuente-larga.mp4"
    if not src.exists():
        subprocess.run(["ffmpeg","-y","-v","error","-f","lavfi","-i","testsrc=size=640x360:rate=10:duration=10","-c:v","libx264","-pix_fmt","yuv420p",str(src)],check=True)
    focal={}
    # focal timing on CLI route after setup
    root_cli, env_cli = setup_route("cli")
    focal_cmds={
      "discover_agent": [BIN,"discover","--scope","agent","--json"],
      "author_validate": [BIN,"author","validate","curso-447","--dir",str(root_cli/"authoring"),"--json"],
      "preflight_no_probe": [BIN,"preflight",str(root_cli/"authoring/curso-447"),"--json","--no-probe"],
      "director_inspect": [BIN,"director","inspect",str(root_cli/"director/proyecto"),"--json"],
      "notebook_run": [BIN,"notebook","run","--cell","x = 41","--cell","print(x + 1)","--json"],
      "jerga_fixture": ["python3","/tmp/wt-ikf447/skills/ikasforge-course-authoring/scripts/jerga_check.py","/tmp/wt-ikf447/skills/ikasforge-course-authoring/examples/glosario-fixture-ikf404.json"],
    }
    total=0.0
    for k,cmd in focal_cmds.items():
        # author propose focal: needs index sha; measured separately below
        rc,dt,nb,out,err=cli_full(cmd,env_cli); focal[k]={"seconds":round(dt,4),"rc":rc,"bytes":nb}; total+=dt
    # propose (no write) focal
    idx=root_cli/"authoring/curso-447/modules/modulo-1.yaml"
    import hashlib
    sha=hashlib.sha256(idx.read_bytes()).hexdigest()
    cmd=[BIN,"author","propose","curso-447","practica2","--dir",str(root_cli/"authoring"),"--expect-sha",sha,"--body-file","/tmp/ikf447-work/practica-body.md","--title","Practica 2","--json"]
    rc,dt,nb,out,err=cli_full(cmd,env_cli); focal["author_propose"]={"seconds":round(dt,4),"rc":rc,"bytes":nb}; total+=dt
    RESULTS["focal_seconds"]=round(total,3); RESULTS["focal"]=focal
    A,B=measure_cli2(root_cli,env_cli); RESULTS["routes"]["cli"]={"simple":A,"dependent":B}
    root_mcp, env_mcp = setup_route("mcp"); A,B=measure_mcp(root_mcp,env_mcp); RESULTS["routes"]["mcp_directo"]={"simple":A,"dependent":B}
    root_sdk, env_sdk = setup_route("sdk"); RESULTS["routes"]["sdk_sobre_mcp"]={"measured_by_node":measure_sdk(root_sdk,env_sdk)}
    root_cm, env_cm = setup_route("codemode"); A,B=measure_codemode(root_cm,env_cm); RESULTS["routes"]["codemode"]={"simple":A,"dependent":B}
    RESULTS["tokens"]="NOT_RUN: el harness de esta sesion no expone tokens por llamada (ni MCP/CLI/SDK/CodeMode los devuelven en su respuesta)"
    Path("/tmp/ikf447-work/results-comparativa.json").write_text(json.dumps(RESULTS,ensure_ascii=False,indent=2))
    print(json.dumps(RESULTS,ensure_ascii=False,indent=2)[:12000])

if __name__=="__main__": main()
