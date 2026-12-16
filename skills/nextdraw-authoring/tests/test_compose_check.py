"""Contrato estático de compose y pruebas opcionales contra el motor real."""
import os
from pathlib import Path
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
HEADER = """
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {join} from 'node:path';
import {pathToFileURL} from 'node:url';
import {preflight, checkComposition, explainCompose} from './scripts/compose-check.mjs';
const spec = JSON.parse(readFileSync('examples/flujo.json', 'utf8'));
const node = spec.nodes[0], edge = spec.connections[0];
"""


def run_node(source):
    subprocess.run(['node', '--input-type=module', '-e', HEADER + source],
                   cwd=ROOT, timeout=15, check=True)


class ComposeChecks(unittest.TestCase):
    def test_unicode_counts_scalars_after_trimming(self):
        run_node(r"""
for (const item of [node, edge]) {
  item.label = '\u0085' + '🎨'.repeat(200) + '\u00A0';
  assert.deepEqual(preflight(spec), []);
  item.label = '\uFEFF' + '🎨'.repeat(200);
  assert.throws(() => preflight(spec), /201 .*200/);
  item.label = 'e\u0301'.repeat(100) + 'x';
  assert.throws(() => preflight(spec), /201 .*200/);
  item.label = '\uD800';
  assert.throws(() => preflight(spec), /Unicode/);
  item.label = ' ';
  assert.match(preflight(spec)[0], /en blanco/);
  delete item.label;
}
""")

    def test_style_and_placement_messages(self):
        run_node(r"""
for (const [patch, message] of [
  [{kind:'text'}, /kind.*rectangle.*ellipse.*diamond/],
  [{width:150}, /width.*--resize/],
  [{style:{height:150}}, /style.*height.*--resize/],
  [{style:{fontSize:12}}, /fontSize.*strokeColor/],
  [{style:{roughness:256}}, /roughness.*255/],
  [{style:{fillStyle:'none'}}, /fillStyle.*cross-hatch/],
  [{style:{strokeStyle:'dots'}}, /strokeStyle.*dotted/],
  [{anchorId:'base'}, /anchorKey.*anchorId/]
]) {
  const copy = structuredClone(spec);
  Object.assign(copy.nodes[0],patch);
  assert.throws(() => preflight(copy), message);
}
node.label = '**entrega**';
assert.match(preflight(spec)[0],/Markdown/);
node.label = 'entrega';
node.style = {roughness:255, opacity:110, strokeWidth:-1};
assert.equal(preflight(spec).length,3);
edge.style = {};
assert.throws(() => preflight(spec), /connections\[0\].*ejecuta.*inkOfSource/);
delete edge.style;
edge.targetKey = 'ausente';
assert.throws(() => preflight(spec), /targetKey.*ausente/);
""")

    def test_both_endpoints_and_labels_are_reported(self):
        run_node(r"""
const answer = {nodes:spec.nodes, arrows:spec.connections.map(e=>e.id)};
const ids = new Map(spec.nodes.map(n => [n.key,n.id]));
const elements = [
  ...spec.nodes.map(n=>({id:n.id,kind:n.kind,label:{text:n.label}})),
  ...spec.connections.map(e=>({id:e.id,kind:'arrow',label:{text:e.label},
    bindings:{start:ids.get(e.sourceKey),end:ids.get(e.targetKey)}}))
];
assert.deepEqual(checkComposition(spec,answer,elements),[]);
const arrow = elements.find(e=>e.id===edge.id);
arrow.bindings = {start:null,end:'entrega'};
arrow.label.text = 'otro';
assert.throws(() => checkComposition(spec,answer,elements),
  /ejecuta.*Probar.*otro.*start.*sourceKey.*cambio.*null.*end.*targetKey.*pruebas.*entrega/);
""")

    def test_failure_isolation_only_uses_bounded_previews(self):
        run_node(r"""
let calls=0;
const session={composePreview(request){
  calls++;
  if (JSON.parse(request).connections.length>=93) throw Error('rejected: geometry');
  return '{}';
}};
spec.connections = Array.from({length:128}, (_,i)=>({...edge,id:'e'+i}));
const before = JSON.stringify(spec);
assert.match(explainCompose(Error('revision_mismatch: expected 1'),spec,session).message,/revision_mismatch/);
assert.equal(calls,0);
const e=explainCompose(Error('rejected: geometry'),spec,session);
assert.match(e.message,/rejected.*connections\[92\].*e92.*cambio.*pruebas/);
assert.ok(calls>0 && calls<=8);
assert.equal(JSON.stringify(spec), before);
""")

    @unittest.skipUnless(os.environ.get("NEXTDRAW_DIR"), "Requiere NEXTDRAW_DIR de confianza")
    def test_engine_label_boundaries_and_ambiguous_binding(self):
        run_node(r"""
const pkg = name => join(process.env.NEXTDRAW_DIR,'pkg',name);
const wasm = await import(pathToFileURL(pkg('nextdraw_wasm.js')).href);
wasm.initSync({module:readFileSync(pkg('nextdraw_wasm_bg.wasm'))});
const s = new wasm.Session();
try {
  const revision = s.documentRevision();
  for (const item of [node, edge]) {
    const saved = item.label;
    item.label = '\u0085' + '💡'.repeat(200) + '\t';
    assert.deepEqual(preflight(spec), []);
    s.composePreview(JSON.stringify(spec));
    item.label = '💡'.repeat(201);
    assert.throws(() => preflight(spec), /máximo 200/);
    assert.throws(() => s.composePreview(JSON.stringify(spec)), /200/);
    item.label = saved;
  }
  assert.equal(s.documentRevision(), revision);
  delete edge.sourceKey;
  edge.sourceId=node.id;
  assert.throws(() => s.composePreview(JSON.stringify(spec)), err => {
    assert.match(explainCompose(err,spec,s).message,/connections\[0\].*sourceKey.*cambio/);
    return true;
  });
  delete edge.sourceId;
  edge.sourceKey=node.key;
  const target = spec.nodes[1];
  delete target.anchorKey;
  target.x=node.x; target.y=node.y;
  const answer=JSON.parse(s.compose(JSON.stringify(spec)));
  const elements=JSON.parse(s.semanticSnapshot()).elements;
  assert.throws(() => checkComposition(spec,answer,elements),
    /connections\[0\].*ejecuta.*start.*cambio.*120,80.*pruebas.*Posible solape/);
} finally { s.free(); }
""")


if __name__ == '__main__':
    unittest.main()
