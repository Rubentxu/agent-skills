"""Inspección de tinta de una sola capa sin exponer texto ni medir el lienzo entero."""
from pathlib import Path
import json
import os
import shutil
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
CAN_RENDER = bool(shutil.which('inkscape') and shutil.which('python3') and
                  subprocess.run(['python3', '-I', '-c', 'from PIL import Image'],
                                 capture_output=True, timeout=10).returncode == 0)
SETUP = """
import assert from 'node:assert/strict';
import {measureInk} from './scripts/ink.mjs';
const box = {id:'card',kind:'rectangle',frame:'slide',bounds:{x:-20,y:10,width:160,height:80,angle:0}};
const text = {id:'a&b',kind:'text',frame:'slide',bounds:{x:0,y:40,width:90,height:30,angle:0}};
const frame = {id:'slide',kind:'frame',bounds:{x:-30,y:-20,width:200,height:160,angle:0}};
const scene = [text,box,frame];
const svg = body => '<svg width="6400" height="4800" xmlns="http://www.w3.org/2000/svg">'+body+'</svg>';
const row = (y, body='ABC') => '<text data-id="a&amp;b" x="0" y="'+y+'" font-size="24">'+body+'</text>';
const ink = (body, target=box) => measureInk(svg(body),scene,text.id,target.id);
"""


def run(code):
    subprocess.run(['node', '--input-type=module', '-e', SETUP+code], cwd=ROOT, timeout=45, check=True)


class Ink(unittest.TestCase):
    def test_refuse_unsupported_and_unknown_when_missing(self):
        run("""
assert.equal(ink('').fit, 'unknown');
assert.equal(ink(row(40).replace('a&amp;b','other')).reason,'missing-text');
assert.throws(() => ink('<image href="https://invalid.invalid/"/>'), /estática/);
assert.throws(() => ink(row(40,'<tspan>x</tspan>')), /plana/);
assert.throws(() => ink(row(40).replace('x="0"', 'transform="rotate(10)" x="0"')), /sin giro/);
assert.throws(() => ink('',{id:'missing'}), /rectángulo/);
assert.throws(() => ink('',text), /rectángulo/);
text.frame='elsewhere';
assert.throws(() => ink('',box), /marco/);
assert.throws(() => ink('',frame), /marco/);
text.frame=box.frame; box.bounds.angle=0.1;
assert.throws(() => ink('',box), /giro/);
""")

    @unittest.skipUnless(CAN_RENDER, 'Requiere Inkscape y Pillow en python3 -I')
    def test_ink_of_all_lines_at_scale_one_excludes_foreign_pixels(self):
        run("""
const other = '<rect width="6400" height="4800" fill="#222222"/><text data-id="other">M</text>';
const a = ink(other+row(40));
assert.equal(a.source,'preview-svg/inkscape');
assert.equal(a.fit,'inside');
assert.equal(a.selectionFit,'outside');
assert(!JSON.stringify(a).includes('ABC'));
assert.deepEqual(a, ink(row(40)));
assert(a.bounds.y < 40 && a.margins.top > 0);
const b = ink(row(40)+row(102));
assert.equal(b.lines,2);
assert.equal(b.fit,'outside');
assert(b.margins.bottom < 0 && b.bounds.height > a.bounds.height);
assert.equal(ink(row(40)+row(102),frame).fit,'inside');
""")

    @unittest.skipUnless(CAN_RENDER, 'Requiere Inkscape y Pillow en python3 -I')
    def test_transparent_and_truncated_are_not_inside(self):
        run("""
assert.equal(ink(row(40).replace('x="0"','x="0" fill="none"')).reason,'no-ink');
const wide = ink(row(40, '█'.repeat(50)));
assert.equal(wide.fit,'unknown');
assert.equal(wide.reason,'sample-edge');
assert.equal(wide.bounds,undefined);
""")

    @unittest.skipUnless(CAN_RENDER and os.environ.get('NEXTDRAW_DIR'), 'Requiere motor, Inkscape y Pillow')
    def test_native_free_text_and_explicit_rectangle(self):
        cli = ['node', 'scripts/nextdraw.mjs', 'scene', 'examples/entrega.nextdraw',
               '--inspect-id', 'build-titulo', '--ink-in', 'build']
        proc = subprocess.run(cli, cwd=ROOT, capture_output=True, timeout=30, check=True)
        self.assertNotIn(b'Artefacto', proc.stdout + proc.stderr)
        reply = json.loads(proc.stdout)
        self.assertIsNone(reply['layout'][0]['boxFit'])
        self.assertEqual(reply['files'], [])
        self.assertEqual(reply['ink']['fit'], 'inside')
        self.assertGreater(reply['ink']['bounds']['width'], 0)
        self.assertGreater(reply['ink']['bounds']['height'], 0)
