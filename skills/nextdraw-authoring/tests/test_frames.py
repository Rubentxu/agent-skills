"""Marcos editables, recortes y ensamblaje sin mutar el documento original."""
import os
from pathlib import Path
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
SETUP = """
import assert from 'node:assert/strict';
import {readFileSync as read} from 'node:fs';
import {extractFrame,assembleFrames} from './scripts/frames.mjs';
function slide(id='a',width=320,height=180) {
  const x = -400, y = 500;
  const box = {type:'rectangle',x,y,width,height,frameId:id};
  return {type:'excalidraw', version:2, appState:{}, files:{}, elements:[
    {...box,id:id+'-bg',index:'a0'},
    {...box,id:id+'-title',height:25,groupIds:[id+'-heading']},
    {...box,id:id+'-left',x:x+40,y:y+60,width:50,height:35,groupIds:[id+'-objects'],
      boundElements:[{type:'arrow',id:id+'-arrow'}]},
    {...box,id:id+'-right',x:x+180,y:y+60,width:50,height:35,groupIds:[id+'-objects'],
      boundElements:[{type:'arrow',id:id+'-arrow'}]},
    {...box,id:id+'-arrow',type:'arrow',x:x+175,y:y+75,width:80,height:0,
      points:[[0,0],[-80,0]],startBinding:{elementId:id+'-right'},endBinding:{elementId:id+'-left'}},
    {id,type:'frame',name:'Ejemplo',x,y,width,height}
  ]};
}
const opts = {body:[20,40,290,130],backgroundId:'a-bg',omitGroups:['a-heading']};
"""


def run(code):
    subprocess.run(['node', '--input-type=module', '-e', SETUP+code], cwd=ROOT, timeout=10, check=True)


class Frames(unittest.TestCase):
    def test_extract_body_in_frame_coordinates(self):
        run("""
const doc = slide(), original = structuredClone(doc);
doc.elements.push(...slide('b').elements); // Mismo origen. La pertenencia la determina frameId.
const cropped = extractFrame(doc,'a',opts);
assert.deepEqual(cropped.elements.map(e=>e.id),['a-bg','a-left','a-right','a-arrow','a']);
const [bg,box,,arrow,frame] = cropped.elements;
for (const e of [bg,frame]) assert.deepEqual([e.x,e.y,e.width,e.height],[0,0,270,90]);
assert.equal(frame.name,'Ejemplo');
assert.deepEqual([box.x,box.y,arrow.x,arrow.y],[20,20,155,35]);
assert.deepEqual(box.groupIds,['a-objects']);
assert.deepEqual(arrow.points,[[0,0],[-80,0]]);
assert.equal(arrow.endBinding.elementId,box.id);
arrow.points[1][0]=-10; box.groupIds.push('otra'); cropped.appState.extra=true;
doc.elements.splice(original.elements.length);
assert.deepEqual(doc,original);
""")

    def test_assemble_local_order_and_variable_sizes(self):
        run("""
const slides=[slide(),slide('b',420,260),slide('c')], original=structuredClone(slides);
const master=assembleFrames(slides,{columns:2,gap:12});
assert.deepEqual(master.elements.filter(e=>e.type==='frame').map(e=>[e.id,e.x,e.y]),
  [['a',0,0],['b',332,0],['c',0,272]]);
assert(master.elements.every(e=>!('index' in e)));
for (const [i,id] of ['a','b','c'].entries()) {
  const local=extractFrame(slides[i],id);
  delete local.elements[0].index;
  assert.deepEqual(extractFrame(master,id),local);
}
master.elements[4].startBinding.elementId='otro';
assert.deepEqual(slides,original);
""")

    def test_reject_lossy_crops_or_dangling_links(self):
        run("""
const doc=slide();
for (const body of [[-1,0,200,100],[0,0,0,90],[1,1,2],['0',1,20,30],[50,40,290,130]])
  assert.throws(()=>extractFrame(doc,'a',{...opts,body}),/body|recorte/);
assert.throws(()=>extractFrame(doc,'a',{...opts,backgroundId:'a-left'}),/fondo/);
assert.throws(()=>extractFrame(doc,'a',{omitGroups:['x']}),/Grupo/);
assert.throws(()=>extractFrame(doc,'a',{omitGroups:['a-objects']}),/a-arrow.*a-right/);
assert.throws(()=>extractFrame(doc,'a-left'),/marco/);
for (const field of [{containerId:'otro'},{boundElements:[{id:'otro'}]},{endBinding:{elementId:'otro'}}]) {
  const copy=slide();
  Object.assign(copy.elements[2],field);
  assert.throws(()=>extractFrame(copy,'a'),/a-left.*otro/);
  assert.throws(()=>assembleFrames([copy]),/a-left.*otro/);
}
doc.elements[4].points[1][0]=-175;
assert.throws(()=>extractFrame(doc,'a',opts),/a-arrow/);
doc.elements[1].groupIds.push('a-objects');
assert.throws(()=>extractFrame(doc,'a',opts),/grupo/);
""")

    def test_reject_collisions_and_non_static_resources(self):
        run("""
for (const opts of [{columns:0},{columns:1.5},{gap:-1},{gap:NaN}])
  assert.throws(()=>assembleFrames([slide()],opts),/columns/);
const a=slide(),b=slide('b');
b.elements[0].id='a-bg';
assert.throws(()=>assembleFrames([a,b]),/ID repetido/);
b.elements[0].id='b-bg';
b.elements[2].groupIds=['a-objects'];
assert.throws(()=>assembleFrames([a,b]),/Grupo repetido/);
assert.throws(()=>assembleFrames([a,{...slide('b'),appState:{viewBackgroundColor:'#fff'}}]),/incompatibles/);
assert.throws(()=>assembleFrames([{...a,elements:[...a.elements,...b.elements]}]),/solo marco/);
for (const extra of [{files:{foto:{}}},{animation:{}},{appState:{nextdrawTimeline:[]}}])
  assert.throws(()=>extractFrame({...a,...extra},'a'),/Metadatos/);
for (const extra of [{type:'image'},{fileId:'foto'},{link:'#otro'},{isDeleted:true}]) {
  const doc=slide();
  Object.assign(doc.elements[2],extra);
  assert.throws(()=>assembleFrames([doc]),/estática/);
}
""")

    @unittest.skipUnless(os.environ.get('NEXTDRAW_DIR'), 'Requiere NextDraw')
    def test_real_deck_and_example_round_trip(self):
        run("""
import {runtime} from './scripts/runtime.mjs';
const {Session}=await runtime('deck',{});
function open(doc) {
  const session=new Session();
  assert.deepEqual(JSON.parse(session.loadJsonWithReport(JSON.stringify(doc))).outcomes,[]);
  return session;
}
const sample=open(JSON.parse(read('examples/relato.nextdraw')));
const deck=new Session();
deck.deck(read('examples/decision.json','utf8'));
const snapshot = s => JSON.parse(s.semanticSnapshot()).elements;
for (const scene of [sample,deck]) {
  const doc=JSON.parse(scene.toJson());
  const frames=doc.elements.filter(e=>e.type==='frame').map(e=>extractFrame(doc,e.id));
  assert(frames.length>1);
  const joined=open(assembleFrames(frames,{gap:80}));
  const reopened=open(JSON.parse(joined.toJson()));
  assert.deepEqual(snapshot(joined),snapshot(scene));
  assert.deepEqual(snapshot(reopened),snapshot(scene));
  scene.free(); joined.free(); reopened.free();
}
""")
