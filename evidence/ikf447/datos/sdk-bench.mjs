// IKF-447 SDK route bench: IkfAgentClient (SDK generado) con invokeFn sobre MCP real por stdio.
// Uso: node sdk-bench.mjs <routeRoot> <bin>
import { spawn } from 'node:child_process';
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const { IkfAgentClient } = require('/tmp/ikf447-work/sdk-dist/agent.js');
const [root, BIN] = process.argv.slice(2);
const env = { ...process.env, XDG_DATA_HOME:`${root}/xdg/data`, XDG_STATE_HOME:`${root}/xdg/state`, XDG_CACHE_HOME:`${root}/xdg/cache` };
const proc = spawn(BIN, ['mcp','--root',`${root}/authoring`,'--director-root',`${root}/director`], { env });
let buf = ''; const waiters = new Map(); let seq = 0;
proc.stdout.on('data', d => { buf += d.toString(); let i; while ((i = buf.indexOf('\n')) >= 0) { const line = buf.slice(0,i); buf = buf.slice(i+1); if (!line.trim()) continue; const msg = JSON.parse(line); const w = waiters.get(msg.id); if (w) { waiters.delete(msg.id); w(msg); } } });
function rpc(method, params) { const id = ++seq; const line = JSON.stringify({jsonrpc:'2.0',id,method,params}); const t0 = performance.now(); return new Promise(res => { waiters.set(id, m => res({msg:m, ms:performance.now()-t0, reqBytes:Buffer.byteLength(line), respBytes:Buffer.byteLength(JSON.stringify(m))})); proc.stdin.write(line+'\n'); }); }
await rpc('initialize', {protocolVersion:'2024-11-05', capabilities:{}, clientInfo:{name:'ikf447-sdk',version:'1'}});
proc.stdin.write(JSON.stringify({jsonrpc:'2.0',method:'notifications/initialized'})+'\n');
const TOOL = { 'discovery.read':'discover', 'director.inspect':'director_inspect', 'director.propose':'director_propose' };
let lastWire = null;
async function invoke(op, input) {
  const r = await rpc('tools/call', {name: TOOL[op], arguments: input});
  const sc = r.msg?.result?.structuredContent ?? null;
  lastWire = {op, ms:r.ms, reqBytes:r.reqBytes, respBytes:r.respBytes, boundaryBytes: Buffer.byteLength(JSON.stringify(input))+Buffer.byteLength(JSON.stringify(sc??''))};
  if (!sc && r.msg?.result?.content) { const t = r.msg.result.content[0]?.text||''; throw new Error(`sin structuredContent en ${op}: ${t.slice(0,200)}`); }
  return sc;
}
const client = new IkfAgentClient(invoke);
const out = { simple:[], dependent:[] };
for (let i=0;i<3;i++) { const t0=performance.now(); const v = await client.discoveryRead({scope:'agent', q:'inspect'}); out.simple.push({rep:i+1, kind:i===0?'cold':'warm', seconds:+((performance.now()-t0)/1000).toFixed(4), calls:1, retries:0, human_interventions:0, boundaryBytes:lastWire.boundaryBytes, wireBytes:lastWire.reqBytes+lastWire.respBytes, nOps:Array.isArray(v?.semanticOperations)?v.semanticOperations.length:(Array.isArray(v?.operations)?v.operations.length:null)}); }
for (let i=0;i<3;i++) {
  const t0=performance.now(); let b=0;
  const insp = await client.directorInspect({project_id:'take-fuente-larga'}); b+=lastWire.boundaryBytes; const wire1=lastWire.reqBytes+lastWire.respBytes;
  const sha = insp?.revisionSha;
  const prop = await client.directorPropose({project_id:'take-fuente-larga', expect_sha:sha, save:true, operations:[{op:'setCamera', shotId:'shot-fuente-larga', camera:{rect:{x:160,y:90,w:320,h:180}, marginPx:32, enterFrames:12, exitFrames:12}}]}); b+=lastWire.boundaryBytes;
  out.dependent.push({rep:i+1, kind:i===0?'cold':'warm', seconds:+((performance.now()-t0)/1000).toFixed(4), calls:2, retries:0, human_interventions:0, boundaryBytes:b, wireBytes:wire1+lastWire.reqBytes+lastWire.respBytes, revisionSha:sha, proposal: prop?.proposalId ?? prop?.preview?.proposalId ?? null, saved: prop?.saved ?? null});
}
proc.stdin.end(); proc.kill();
console.log(JSON.stringify(out));
