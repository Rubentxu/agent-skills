"""Pruebas del PNG local. El lector de pruebas solo usa la biblioteca estándar."""
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess
import tempfile
import unittest
import zlib

ROOT = Path(__file__).resolve().parents[1]
NODE = shutil.which('node')
INKSCAPE = shutil.which('inkscape')
MODULE = """
import {png} from './scripts/png.mjs';
import {readFileSync} from 'node:fs';
try {
  const result = png(readFileSync(0,'utf8'));
  if (!Buffer.isBuffer(result)) throw Error('Se esperaba un Buffer');
  process.stdout.write(result);
} catch (error) {
  console.error(error.message);
  process.exitCode = 1;
}
"""
OPEN = '<svg xmlns="http://www.w3.org/2000/svg" width="160" height="48">'


def render(svg, missing=False):
    env = dict(os.environ, PATH='') if missing else None
    return subprocess.run([NODE, '--input-type=module', '-e', MODULE], cwd=ROOT, env=env,
                          input=svg.encode(), capture_output=True, timeout=20)


def scanlines(data):
    pos, chunks = 8, []
    while pos < len(data):
        size, kind = struct.unpack_from('>I4s', data, pos)
        if kind == b'IDAT':
            chunks.append(data[pos + 8:pos + 8 + size])
        pos += size + 12
    return zlib.decompress(b''.join(chunks))


class Png(unittest.TestCase):
    def test_backend_optional(self):
        result = render(OPEN + '</svg>', missing=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, b'')
        self.assertIn('Inkscape', result.stderr.decode())
        self.assertIn('--preview vista.svg', result.stderr.decode())

    def test_rejects_non_static_content_and_unbounded_size_before_backend(self):
        cases = [
            '<!DOCTYPE svg>' + OPEN + '</svg>',
            '<?xml-stylesheet href="file:///ignored"?>' + OPEN + '</svg>',
            '<svg width="8193" height="1"/>',
            '<svg width="4096" height="4096"/>',
            '<svg width="1" height="1" width="1"/>',
            '<svg width="1" height="1" viewBox="0 0 1e99 1"/>',
            OPEN + '<g>' * 32 + '</g>' * 32 + '</svg>',
            OPEN + ' ' * (4 * 1024 * 1024) + '</svg>',
        ]
        for body in ('<image href="https://invalid.invalid/a"/>', '<script/>',
                     '<use href="file:///ignored"/>', '<rect style="fill:red"/>',
                     '<rect fill="url(example)"/>', '<path fill="u&#114;l(example)"/>',
                     '<svg width="1" height="1"/>', '<text onload="ignored"/>'):
            cases.append(OPEN + body + '</svg>')
        for svg in cases:
            with self.subTest(svg=svg[:100]):
                result = render(svg, missing=True)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, b'')
                self.assertNotIn('Inkscape', result.stderr.decode())
                self.assertIn('vista', result.stderr.decode().lower())

    @unittest.skipUnless(INKSCAPE, 'Requiere Inkscape 1.x')
    def test_transparency_and_text(self):
        blank = render(OPEN + '</svg>')
        label = render(OPEN + '<text x="8" y="33" font-size="24">¡Sí! &amp; No</text></svg>')
        for result in (blank, label):
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout[:8], b'\x89PNG\r\n\x1a\n')
            self.assertEqual(struct.unpack_from('>IIBB', result.stdout, 16), (160, 48, 8, 6))
            # Primer píxel de la primera fila, tras el byte de filtro. Alfa transparente.
            self.assertEqual(scanlines(result.stdout)[4], 0)
        self.assertNotEqual(scanlines(blank.stdout), scanlines(label.stdout))

    @unittest.skipUnless(INKSCAPE and os.environ.get('NEXTDRAW_DIR'), 'Requiere Inkscape y NEXTDRAW_DIR')
    def test_wasm_preview_and_receipt(self):
        with tempfile.TemporaryDirectory() as tmp:
            image = Path(tmp) / 'flujo.png'
            args = [NODE, 'scripts/nextdraw.mjs', 'compose', 'examples/flujo.json',
                    '--orbit', '--preview-png', str(image)]
            result = subprocess.run(args, cwd=ROOT, capture_output=True, timeout=25)
            self.assertEqual(result.returncode, 0, result.stderr)
            data = image.read_bytes()
            self.assertEqual(data[:8], b'\x89PNG\r\n\x1a\n')
            self.assertEqual(json.loads(result.stdout)['files'][0]['sha256'], sha256(data).hexdigest())
            self.assertNotEqual(subprocess.run(args, cwd=ROOT, capture_output=True, timeout=25).returncode, 0)
            self.assertEqual(image.read_bytes(), data)
