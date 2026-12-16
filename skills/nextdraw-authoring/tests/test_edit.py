"""Ediciones en sesiones WASM privadas, sin guardar archivos ni instalar paquetes."""
import os
from pathlib import Path
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
INIT = """
import assert from 'node:assert/strict';
import {readFileSync as read} from 'node:fs';
import {join} from 'node:path';
import {pathToFileURL} from 'node:url';
import {edit} from './scripts/edit.mjs';
const pkg = join(process.env.NEXTDRAW_DIR, 'pkg');
const wasm = await import(pathToFileURL(join(pkg, 'nextdraw_wasm.js')).href);
wasm.initSync({module:read(join(pkg, 'nextdraw_wasm_bg.wasm'))});
const s = new wasm.Session();
const load = raw => assert.deepEqual(JSON.parse(s.loadJsonWithReport(raw)).outcomes, []);
const doc = () => JSON.parse(s.toJson());
const item = id => doc().elements.find(e => e.id === id);
const reopen = () => {
  const scene = doc();
  load(s.toJson());
  assert.deepEqual(doc(), scene);
};
load('{"type":"excalidraw","version":2,"elements":[]}');
"""


@unittest.skipUnless(os.environ.get("NEXTDRAW_DIR"), "Requiere NEXTDRAW_DIR de confianza")
class Edit(unittest.TestCase):
    def run_js(self, code):
        subprocess.run(["node", "--input-type=module", "-e", INIT + code],
                       check=True, cwd=ROOT, timeout=20)

    def test_text_move_and_unknown_fields(self):
        self.run_js("""
const base = {type:'excalidraw', version:2, future:{keep:true}, elements:[
  {id:'titulo',type:'text',x:10,y:20,width:90,height:25,seed:1,text:'Antes'},
  {id:'caja',type:'rectangle',x:30,y:50,width:90,height:25,seed:2,extra:{keep:1}},
  {id:'otro',type:'futureWidget',x:90,y:90,width:12,height:12,seed:3}
]};
load(JSON.stringify(base));
const other = item('otro');
const result = edit(s, [{id:'titulo',text:'Después'}, {id:'caja',move:[-3,1.5]}]);
assert.deepEqual(result, {changed:['titulo','caja'],indirect:[]});
reopen();
assert.equal(item('titulo').text,'Después');
assert.equal(item('caja').x,27);
assert.equal(item('caja').y,51.5);
assert.deepEqual(item('caja').extra,{keep:1});
assert.deepEqual(doc().future,{keep:true});
assert.deepEqual(item('otro'),other);
assert.throws(() => edit(s,[{id:'otro',move:[1,0]}]));
assert.deepEqual(edit(s,[{id:'caja',move:[0,0]}]),{changed:[],indirect:[]});
""")

    def test_invalid_batch_never_starts(self):
        self.run_js("""
load(read('examples/relato.nextdraw','utf8'));
const base = doc();
base.elements.find(e => e.id === 'ritmo-numero').locked = true;
load(JSON.stringify(base));
const previous = s.toJson(), first = {id:'ritmo-titulo',text:'Nuevo'};
for (const invalid of [null, [], [first,first], [first,{id:'no-existe',text:'X'}],
    [first,{id:'ritmo-numero',text:'X'}], [first,{id:'ritmo',move:[5,0]}],
    [first,{id:'ritmo',text:'X'}], [{...first,move:[0,1]}], [{...first,text:7}],
    [{id:first.id,move:[NaN,0]}], [{id:first.id,move:[0]}], [{id:first.id,x:3}]]) {
  assert.throws(() => edit(s,invalid));
  assert.equal(s.toJson(),previous);
}
assert.throws(() => edit(s,[{id:'ritmo-titulo',move:[-3000,0]}]), /vínculos/);
load(read('examples/faro.nextdraw','utf8'));
assert.throws(() => edit(s,[{id:'noche',move:[5,0]}]), /grupos/);
""")

    def test_bound_label_and_rerouted_arrow(self):
        self.run_js("""
s.compose(read('examples/flujo.json','utf8'));
const base = doc();
const arrow = item('ejecuta');
const effects = result => Object.fromEntries(result.indirect.map(e => [e.id,e.fields]));
const body = 'Esta etiqueta ocupa varias líneas y obliga a crecer al contenedor';
const text = edit(s,[{id:'cambio__label',text:body}]);
assert.deepEqual(text.changed,['cambio__label']);
assert.ok(effects(text).cambio.includes('height'));
assert.ok(effects(text).ejecuta.includes('semantic.bounds'));
reopen();
assert.equal(s.textOf('cambio__label'),body);
assert.equal(item('cambio__label').containerId,'cambio');
load(JSON.stringify(base));
const move = edit(s,[{id:'cambio',move:[20,10]}]);
assert.ok(effects(move).cambio__label.includes('x'));
assert.ok(effects(move).ejecuta.includes('semantic.bounds'));
reopen();
assert.deepEqual(item('ejecuta'),arrow);
assert.throws(() => edit(s,[{id:'ejecuta',move:[2,1]}]));
assert.throws(() => edit(s,[{id:'cambio__label',move:[2,1]}]));
base.elements.find(e => e.id === 'cambio').locked = true;
load(JSON.stringify(base));
assert.throws(() => edit(s,[{id:'cambio__label',text:'X'}]), /bloqueado/);
""")
