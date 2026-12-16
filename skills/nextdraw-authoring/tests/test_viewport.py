"""Recortes de una sola vista, miniaturas y ajuste acotado de la línea base."""
from pathlib import Path
import json
import os
import shutil
import struct
import subprocess
import tempfile
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SETUP = """
import assert from 'node:assert/strict';
import {viewport} from './scripts/viewport.mjs';
import {preview} from './scripts/preview.mjs';
import {png} from './scripts/png.mjs';
const a = {id:'a',kind:'frame',bounds:{x:-70,y:50,width:320,height:180,angle:0}};
const b = {...a,id:'b'};
const scene = [a,b,{id:'x&y',frame:'a'},{id:'z',frame:'b'}];
const svg = '<svg width="8000" height="4000" viewBox="-180 -100 8000 4000">' +
  '<rect width="8000" height="4000" fill="#ffffff"/><rect data-id="a"/><text>Marco a</text>' +
  '<path data-id="x&amp;y"/><text data-id="x&amp;y"><tspan>Propio</tspan></text>' +
  '<text data-id="z">Ajeno</text><text data-id="libre">Libre</text></svg>';
"""


def run(code):
    subprocess.run(['node', '--input-type=module', '-e', SETUP+code], cwd=ROOT, timeout=10, check=True)


class Viewport(unittest.TestCase):
    def test_isolate_members_even_with_overlapping_frames(self):
        run("""
const one = viewport(svg,scene,{frame:'a',maxWidth:'160'});
assert(one.includes('width="160" height="90" viewBox="-70 50 320 180"'));
assert(one.includes('<path data-id="x&amp;y"/>'));
assert(one.includes('<tspan>Propio</tspan>'));
assert.doesNotMatch(one, /Ajeno|Libre|Marco a|data-id="a"/);
assert(viewport(svg,scene,{frame:'b',maxWidth:800}).includes('width="320" height="180"'));
assert.equal(viewport(svg,scene),svg);
assert(svg.includes('Ajeno'));
""")

    def test_thumbnail_keeps_coordinates_and_raster_limits(self):
        run("""
const mini = viewport(svg,scene,{maxWidth:'400'});
assert(mini.includes('width="400" height="200" viewBox="-180 -100 8000 4000"'));
assert(mini.includes('Ajeno'));
assert(mini.includes('Propio'));
assert.throws(() => png(viewport(svg,scene,{maxWidth:6500})), /megapíxeles/);
for (const maxWidth of ['0','-1','1.2','1e3','8193','',null])
  assert.throws(() => viewport(svg,scene,{maxWidth}), /entero/);
assert.throws(() => viewport(svg,scene,{maxWidth:1}), /píxel/);
""")

    def test_no_silent_fallback_to_full_board(self):
        run("""
for (const frame of ['','ausente','x&y']) assert.throws(() => viewport(svg,scene,{frame}), /marco/);
assert.throws(() => viewport(svg,[a],{frame:'a'}), /vacío/);
assert.throws(() => viewport(svg,[...scene,{id:'falta',frame:'a'}],{frame:'a'}), /aislar/);
assert.throws(() => viewport(svg.replace('<path','<image'),scene,{frame:'b'}), /estática/);
assert.throws(() => viewport(svg.replace('<path data-id="x&amp;y"/>','<g><path data-id="z"/></g>'),
  scene,{frame:'b'}), /anidados/);
a.bounds.angle=.5;
assert.throws(() => viewport(svg,scene,{frame:'a'}), /rotación/);
""")

    def test_baseline_only_for_matching_unbound_single_line(self):
        run(r"""
const t = {kind:'text',id:'t',bounds:{x:10,y:15,width:100,height:30,angle:0},label:{text:'Texto'}};
const s = '<text data-id="t" x="10" y="15" font-size="25" text-anchor="start" direction="ltr" ' +
  'font-family="Liberation Sans, sans-serif">Texto</text>';
const stats = {};
const view = preview(s,[t],stats);
assert.equal(stats.freeBaselines,1);
assert(view.includes(' y="38"'));
for (const other of [view,s+s,s.replace('15','18'),s.replace('ltr','rtl'),
                     s.replace('10','12'),s.replace('Liberation Sans','Otra')]) {
  assert.equal(preview(other,[t],stats),other);
  assert.equal(stats.freeBaselines,0);
}
assert.equal(preview(s,[t,{kind:'rectangle',bindings:{boundText:'t'}}]),s);
assert.equal(preview(s,[{...t,label:{text:'Uno\nDos'}}]),s);
t.bounds.angle=.2;
assert.equal(preview(s,[t]),s);
t.bounds.angle=0; t.bounds.height=60;
assert.equal(preview(s,[t]),s);
""")

    @unittest.skipUnless(os.environ.get('NEXTDRAW_DIR') and shutil.which('inkscape'), 'Requiere NextDraw e Inkscape')
    def test_cli_selected_frame_and_literal_svg(self):
        with tempfile.TemporaryDirectory() as tmp:
            raw, view, png = [Path(tmp)/name for name in ('raw.svg','one.svg','one.png')]
            args = ['node','scripts/nextdraw.mjs','scene','examples/relato.nextdraw','--frame','periodo',
                    '--max-width','640','--svg',str(raw),'--preview',str(view),'--preview-png',str(png)]
            result = subprocess.run(args,cwd=ROOT,capture_output=True,timeout=25)
            self.assertEqual(result.returncode,0,result.stderr)
            frame = ET.parse(view).getroot()
            self.assertEqual(frame.get('viewBox'),'1360 0 1280 720')
            self.assertEqual(struct.unpack_from('>II',png.read_bytes(),16),(640,360))
            self.assertIn('ritmo-numero',raw.read_text())
            self.assertNotIn('ritmo-numero',view.read_text())
            self.assertIn('periodo-numero',view.read_text())
            stats = json.loads(result.stdout)['previewAdjustments']
            self.assertEqual(stats['freeBaselines'],len(frame.findall('{*}text')))
