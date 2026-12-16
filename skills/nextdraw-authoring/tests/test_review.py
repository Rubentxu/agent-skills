"""Revisión barata por defecto, sin descartar cruces ni editar el original."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

from test_nextdraw import ROOT, invoke


class Review(unittest.TestCase):
    def js(self, body):
        script = """
import assert from 'node:assert/strict';
import {inspect} from './scripts/inspect.mjs';
const obj = (kind,id,x,y,width,height,frame='f') =>
  ({id,kind,frame,bounds:{x,y,width,height,angle:0}});
const frame = obj('frame','f',200,-10,400,200,null);
const bg = obj('rectangle','bg',200,-10,400,200);
const box = obj('rectangle','box',210,10,170,80);
const dot = obj('ellipse','dot',215,20,20,20);
const arrow = obj('arrow','edge',220,60,90,20);
const elements = [frame,bg,box,dot,arrow];
const overlap = (subject,related) => ({kind:'overlap',subject,related});
const edge = {kind:'edgeThroughNode',subject:'edge',related:'box',at:[220.52,60]};
const findings = [overlap('bg','box'),overlap('dot','bg'),overlap('box','dot'),edge];
const scope = {backgrounds:['bg'],contained:[['dot','box']]};
const read = decorations => inspect(elements,null,{findings,capped:false},{decorations}).geometry;
"""
        subprocess.run(["node","--input-type=module","-e",script+body],
                       check=True, cwd=ROOT, timeout=10)

    def test_declared_roles_only_and_explicit_scope(self):
        self.js("""
const all = read(undefined);
assert.equal(all.actionable,4);
assert.deepEqual(all.sample,findings.slice(0,3));
assert.deepEqual(all.focus,{review:'edgeThroughNode',ids:['edge','box'],count:1,
  frame:'f',local:[20.52,70]});
const g = read(scope);
assert.equal(g.count,4);
assert.equal(g.actionable,1);
assert.deepEqual(g.actionableSample,[edge]);
assert.deepEqual(g.decorations,{backgrounds:2,contained:1});
assert.deepEqual(g.sample,all.sample);
dot.bounds.x = 205;
assert.equal(read(scope).actionable,2); // sale del contenedor
box.bounds.angle = 0.1;
assert.equal(read(scope).actionable,3);
""")

    def test_invalid_declarations_and_non_overlaps(self):
        self.js("""
for(const bad of [{},null,[],{frames:[]},{backgrounds:null},{backgrounds:['box']},
 {backgrounds:['missing']},{contained:[['dot','box'],['dot','box']]},
 {contained:[['dot','unknown']]},{contained:[['dot','dot']]},{contained:[['edge','box']]}])
  assert.throws(()=>read(bad));
dot.frame='other';
assert.throws(()=>read(scope));
assert.equal(read({backgrounds:['bg']}).actionable,3);
bg.bounds.width = 399;
assert.throws(()=>read({backgrounds:['bg']}));
""")

    def test_missing_review_and_capped_results(self):
        self.js("""
assert.throws(()=>inspect(elements,null,undefined,{decorations:scope}),/reviewGeometry/);
const g=inspect(elements,null,{findings,capped:true},{decorations:scope}).geometry;
assert.equal(g.capped,true);
assert.equal(g.focus.count,1);
const result=inspect(elements,'{"elements":[]}',null,{'inspect-id':['box']});
assert.equal(result.layout[0].frame,'f');
""")

    def test_reject_ambiguous_destinations(self):
        for args in [('--frame','sistema'),('--max-width','32'),('--ink-in','build'),
                     ('--inspect-id','one','--inspect-id','two','--ink-in','card')]:
            self.assertIn('error',invoke('scene','examples/entrega.nextdraw',*args,ok=False))

    @unittest.skipUnless(os.environ.get("NEXTDRAW_DIR"), "Requiere el motor de prueba")
    def test_review_file_and_preview_do_not_change_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            scene=root/'example.nextdraw'
            def rect(id,x,y,w,h,**props):
                return dict(type='rectangle',id=id,x=x,y=y,width=w,height=h,frameId='f',**props)
            data=[rect('bg',0,0,500,200),rect('card',10,20,400,140),rect('mark',25,30,20,30),
                  dict(type='frame',id='f',name='Marco',x=0,y=0,width=500,height=200)]
            for i,element in enumerate(data):
                element['seed']=i+1
            source=json.dumps(dict(type='excalidraw',version=2,elements=data))
            scene.write_text(source)
            roles=root/'roles.json'
            roles.write_text('{"backgrounds":["bg"],"contained":[["mark","card"]]}')
            args=['scene',scene,'--decorations',roles,'--frame','f','--max-width','250']
            out=root/'cut.svg'
            literal=root/'raw.svg'
            r=invoke(*args,'--preview',out,'--svg',literal)
            self.assertEqual(r['geometry']['intentional'],3)
            self.assertEqual(r['geometry']['actionable'],0)
            self.assertIn('width="250"',out.read_text())
            self.assertNotIn('data-id="f"',out.read_text())
            self.assertIn('data-id="f"',literal.read_text())
            self.assertEqual(scene.read_text(),source)
            roles.write_text('{"backgrounds":["card"]}')
            bad=root/'bad.svg'
            self.assertIn('error',invoke(*args,'--preview',bad,ok=False))
            self.assertFalse(bad.exists())
