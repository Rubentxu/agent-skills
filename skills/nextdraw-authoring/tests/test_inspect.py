"""Comprobar el resumen local sin ocultar ni reinterpretar el informe original."""
import os
from pathlib import Path
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
INIT = """
import assert from 'node:assert/strict';
import {inspect} from './scripts/inspect.mjs';
const rect = (id, x=0, angle=0) => ({id,kind:'rectangle',bounds:{x,y:0,width:80,height:40,angle}});
"""


class Inspect(unittest.TestCase):
    def run_js(self, code):
        subprocess.run(["node", "--input-type=module", "-e", INIT + code],
                       check=True, cwd=ROOT, timeout=15)

    def test_scoped_pairs_and_contacts_preserve_raw(self):
        self.run_js("""
const elements = [rect('a'),rect('b',80),rect('c',79.99999),rect('d',80,0.5),rect('e',5)];
const findings = ['b','c','d','e'].map(subject => ({subject, related:'a',kind:'overlap'}));
findings.push({subject:'e',related:'a',kind:'crossing'});
const review = {capped:true, findings, unsupported:2};
const result = inspect(elements, null, review, {'allow-overlap':['["a","e"]','["e","a"]']});
assert.equal(result.layout, undefined);
assert.deepEqual(result.geometry, {count:5,capped:true,sample:findings.slice(0,3),
  contacts:1, intentional:1, actionable:3, actionableSample:[findings[1],findings[2],findings[4]],
  unsupported:2});
assert.equal(inspect(elements, null, review, {}).geometry.actionable,4);
for (const ids of ['[]','bad','["a","a"]','["a",42]','["a","none"]'])
  assert.throws(() => inspect(elements,null,review,{'allow-overlap':[ids]}), /allow-overlap/);
assert.throws(() => inspect(elements,null,null,{'allow-overlap':['["a","b"]']}), /reviewGeometry/);
assert.throws(() => inspect([rect('a'),rect('a')],null,review,{}), /repetidos/);
""")

    def test_box_fit_needs_reciprocal_binding_and_rectangles(self):
        self.run_js("""
const owner = {...rect('card'),bindings:{boundText:'t'}};
const text = {...rect('t',-1),kind:'text',locked:true};
const data = JSON.stringify({elements:[{id:'t',type:'text',containerId:'card',text:'Hola'}]});
const row = () => inspect([owner,text],data,undefined,{inspect:true}).layout[1];
assert.equal(row().locked,true);
assert.equal(row().originalLines,null);
assert.equal(row().boxFit,'outside');
text.bounds.x = 0;
assert.equal(row().boxFit,'inside');
owner.kind = 'diamond';
assert.equal(row().boxFit,null);
owner.kind = 'rectangle';
owner.bindings.boundText = 'other';
assert.equal(row().boxFit,null);
""")

    @unittest.skipUnless(os.environ.get("NEXTDRAW_DIR"), "Requiere NEXTDRAW_DIR de confianza")
    def test_real_wrapped_lines_after_reopening(self):
        self.run_js(r"""
import {readFileSync as read} from 'node:fs';
import {join} from 'node:path';
import {pathToFileURL} from 'node:url';
const pkg = join(process.env.NEXTDRAW_DIR, 'pkg');
const wasm = await import(pathToFileURL(join(pkg, 'nextdraw_wasm.js')).href);
wasm.initSync({module:read(join(pkg, 'nextdraw_wasm_bg.wasm'))});
const work = new wasm.Session(), opened = new wasm.Session();
work.compose(read('examples/flujo.json','utf8'));
work.setText("cambio__label","Un texto de prueba mucho más largo\ncon salto manual");
const data = work.toJson();
assert.deepEqual(JSON.parse(opened.loadJsonWithReport(data)).outcomes, []);
const {elements} = JSON.parse(opened.semanticSnapshot());
const {layout} = inspect(elements,data,undefined,{inspect:true});
const row = layout.find(e => e.id === 'cambio__label');
assert.equal(row.owner, 'cambio');
assert.equal(row.originalLines,2);
assert(row.lines > row.originalLines);
assert(row.fontSize > 0 && row.fontFamily > 0);
assert.equal(row.boxFit,'inside');
assert.equal(layout.find(e=>e.id==='pruebas__label').boxFit,null);
work.free(); opened.free();
""")
