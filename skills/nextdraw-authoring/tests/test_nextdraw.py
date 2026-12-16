"""Pruebas locales. Las del motor se activan sólo con una distribución explícita."""
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import affordances as router
import prepare_runtime as setup
sys.path.pop(0)


def route(intent="diagram", **facts):
    return router.route(dict(schema_version=1, intent=intent, **facts))


def invoke(*args, ok=True, env=None):
    run = subprocess.run(["node", "scripts/nextdraw.mjs", *args], cwd=ROOT, env=env,
                         text=True, capture_output=True, timeout=20)
    if ok != (run.returncode == 0):
        raise AssertionError((run.stdout, run.stderr))
    return json.loads(run.stdout if ok else run.stderr)


class Navigation(unittest.TestCase):
    def test_links_are_local_and_small(self):
        for intent in router.INTENTS:
            reply = route(intent, available=[])
            self.assertTrue(reply['advisory'])
            if intent != "catalog":
                self.assertLessEqual(len(reply['_links']), 2)
            for link in reply['_links']:
                self.assertTrue((ROOT / link['href']).is_file())
                self.assertEqual('read-lens', link['rel'])

    def test_observed_absent_differs_from_unknown(self):
        self.assertEqual(route()['decision'], 'discover')
        self.assertEqual(route(available=[])['decision'], 'draft-only')
        self.assertEqual(route(available=['cli.compose'])['decision'], 'plan-cli')

    def test_no_anchor_no_mcp_compose_or_implicit_switch(self):
        caps = ['compose_diagram', 'cli.compose', 'c4.context']
        self.assertEqual(route(target='live', available=caps)['decision'], 'missing-live-operation')
        self.assertEqual(route(target='live', available=caps, anchor=True)['decision'], 'plan-anchored')
        self.assertEqual(route(target='live', available=['c4.context'], anchor=True)['decision'],
                         'missing-live-operation')

    def test_deck_or_free_frames(self):
        caps = list(router.WASM) + ['wasm.deck', 'wasm.documentRevision']
        self.assertEqual(route('deck', available=caps)['decision'], 'plan-scene')
        caps.append('wasm.deckPreview')
        self.assertEqual(route('deck', available=caps)['decision'], 'plan-deck')
        self.assertEqual(route('deck', available=caps, layout="free")['decision'], 'plan-scene')
        self.assertEqual(route('deck', available=caps, target="file")['decision'], 'inspect-original')

    def test_constructor_needs_resource_and_operation(self):
        caps = ['nextdraw://constructors/index']
        self.assertEqual(route('component', available=caps)['decision'], 'design-piece')
        self.assertEqual(route('component', available=caps+['invoke_constructor'])['decision'],
                         'inspect-constructor')

    def test_follow_up_observations(self):
        for state, decision in [('previewed','check-permission-and-revision'), ('stale','inspect-again'),
                                ('refused','diagnose-refusal'), ('produced','verify-result'),
                                ('verified','finish'), ('blocked','report-limit')]:
            self.assertEqual(route(stage=state, available=['cli.compose'])['decision'], decision)

    def test_handoff_only_if_present(self):
        self.assertEqual(len(route(need='architecture')['_links']), 1)
        links = route(need='architecture', available_skills=['cognicode-diagrams','ux-research'])['_links']
        self.assertEqual(links[-1], dict(rel='consider-skill', id='cognicode-diagrams'))

    def test_bad_observations(self):
        for payload in [None, {}, dict(schema_version=True, intent='edit'),
                        dict(schema_version=1,intent='draw',available='ui.canvas'),
                        dict(schema_version=1,intent='diagram',anchor='false'),
                        dict(schema_version=1,intent='run'), dict(schema_version=1,intent='deck',cmd='x')]:
            with self.assertRaises(ValueError):
                router.route(payload)


class Offline(unittest.TestCase):
    def test_verified_download_is_exclusive_and_all_hashes_precede_writes(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp) / 'runtime'
            files = {'pkg/a':sha256(b'a').hexdigest(), 'client/b':sha256(b'b').hexdigest()}
            with patch.object(setup, 'FILES', files):
                with self.assertRaises(ValueError):
                    setup.prepare(directory, lambda path: b'a')
                self.assertFalse(directory.exists())
                setup.prepare(directory, lambda path: path[-1].encode())
                self.assertEqual((directory / 'client/b').read_bytes(), b'b')
                with self.assertRaises(FileExistsError):
                    setup.prepare(directory, lambda path: self.fail('unexpected download'))

    def test_no_runtime_never_fabricates_success(self):
        env = dict(os.environ, NEXTDRAW_DIR='')
        self.assertIn('NEXTDRAW_DIR', invoke('probe', ok=False, env=env)['error'])

    def test_destination_checks_precede_any_import(self):
        with tempfile.TemporaryDirectory() as tmp:
            original = Path(tmp) / 'base.nextdraw'
            original.write_text('intacto')
            invoke('scene', original, '--out', original, ok=False)
            self.assertEqual(original.read_text(), 'intacto')
            invoke('deck', original, '--base', original, ok=False)
            invoke('deck', original, '--svg', 'one.svg', '--preview', 'one.svg', ok=False)

    def test_preview_centers_only_displaced_text(self):
        code = """
import {preview} from './scripts/preview.mjs';
import assert from 'node:assert/strict';
const elements=[{id:'one',kind:'text',bounds:{angle:0,x:20,width:50}}];
const raw='<text data-id="one" x="20" text-anchor="middle" fill="transparent">A</text>';
const result=preview(raw,elements);
assert.match(result,/x="45"/);
assert.match(result,/fill="none"/);
assert.equal(preview(result,elements),result);
assert.equal(preview(raw,[]),raw.replace('transparent','none'));
"""
        subprocess.run(['node','--input-type=module','-e',code],check=True,cwd=ROOT,timeout=10)

    def test_scene_templates_and_frame_membership(self):
        for name in ('faro', 'relato'):
            scene = json.loads((ROOT / 'examples' / (name+'.nextdraw')).read_text(encoding='utf-8'))
            self.assertEqual((scene['type'],scene['version']), ('excalidraw',2))
            elements = scene['elements']
            self.assertEqual(len({e['id'] for e in elements}),len(elements))
            frames = {e['id']:e for e in elements if e['type']=='frame'}
            if name == 'relato':
                self.assertEqual(len(frames),2)
                for e in elements:
                    if e['type']=='frame':
                        continue
                    frame = frames[e['frameId']]
                    for pos, size in [('x','width'), ('y','height')]:
                        self.assertGreaterEqual(e[pos],frame[pos])
                        self.assertLessEqual(e[pos]+e[size],frame[pos]+frame[size])


@unittest.skipUnless(os.environ.get("NEXTDRAW_DIR"), "Requiere NEXTDRAW_DIR de confianza")
class WithNextDraw(unittest.TestCase):
    def test_probe_routes_to_native_deck(self):
        result = router.route(dict(invoke('probe'), intent='deck'))
        self.assertEqual(result['decision'], 'plan-deck')

    def test_roundtrip(self):
        for mode, name, kind, expected in [('scene','faro.nextdraw','ellipse',9),
                                           ('scene','relato.nextdraw','frame',2),
                                           ('deck','decision.json','frame',3),
                                           ('compose','flujo.json','arrow',3)]:
            with self.subTest(name=name), tempfile.TemporaryDirectory() as tmp:
                doc, svg, view = [Path(tmp)/i for i in ('art.nextdraw','raw.svg','view.svg')]
                args = ['--orbit'] if mode=='compose' else []
                source = ROOT / 'examples'/name
                before = source.read_bytes()
                report = invoke(mode,source,*args,'--out',doc,'--svg',svg,'--preview',view)
                self.assertEqual(report['kinds'][kind],expected)
                self.assertEqual(invoke('scene',doc)['kinds'], report['kinds'])
                self.assertTrue(report['reopened'])
                self.assertEqual(before,source.read_bytes())
                for output in report['files']:
                    self.assertEqual(sha256(Path(output['path']).read_bytes()).hexdigest(),output['sha256'])
                for path in (svg,view):
                    self.assertTrue(ET.parse(path).getroot().tag.endswith('svg'))
                if mode=='compose':
                    self.assertEqual(report['geometry']['count'],0)
                    self.assertNotEqual(view.read_bytes(),svg.read_bytes())
                    for e in json.loads(doc.read_text())['elements']:
                        if e['type']=='arrow':
                            for key in ('startBinding','endBinding'):
                                self.assertEqual(e[key]['mode'],'orbit')

    def test_resize_only_nodes_from_this_composition(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)/'wide.nextdraw'
            invoke('compose','examples/flujo.json','--resize','["pruebas",255,0,180,100]',
                   '--orbit','--out',out)
            node = next(e for e in json.loads(out.read_text())['elements'] if e['id']=='pruebas')
            self.assertEqual(node['width'],180)
            invoke('compose','examples/flujo.json','--resize','["other",0,0,40,40]',ok=False)

    def test_refused_deck_produces_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            src, dst = Path(tmp)/'bad.json', Path(tmp)/'out.nextdraw'
            src.write_text('{"slides":[],"resources":[]}')
            self.assertIn('error', invoke('deck',src,'--out',dst,ok=False))
            self.assertFalse(dst.exists())

    def test_extend_a_copy_with_existing_target(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)/'base.nextdraw'
            spec = Path(tmp)/'extension.json'
            out = Path(tmp)/'new.nextdraw'
            invoke('compose','examples/flujo.json','--out',base)
            before = base.read_bytes()
            spec.write_text(json.dumps(dict(operationId='extra',nodes=[
                dict(key='fin',id='n5',seed=15,kind='ellipse',anchorId='entrega',relation='right')
            ],connections=[dict(id='a4',seed=24,sourceId='entrega',targetKey='fin')])))
            report=invoke('compose',spec,'--base',base,'--out',out)
            self.assertEqual(report['kinds']['arrow'],4)
            self.assertEqual(before,base.read_bytes())
