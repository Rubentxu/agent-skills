"""Incidencias de autoría. CLI de la skill con y sin motor local."""
import json
import os
from pathlib import Path
import tempfile
import unittest

from test_nextdraw import ROOT, invoke, route, router, setup


class OfflineFeedback(unittest.TestCase):
    def test_precision_selects_scene_and_preserves_target(self):
        caps = [*router.WASM, 'wasm.compose', 'wasm.composePreview', 'wasm.documentRevision',
                'compose_diagram', 'cli.compose', 'wasm.connectElements']
        def plan(target):
            return route(layout='free', target=target, available=caps, anchor=True)
        self.assertEqual(plan('new')['decision'], 'plan-scene')
        self.assertEqual(plan('new')['_links'][0]['id'], 'precision')
        self.assertEqual(plan('file')['decision'], 'inspect-original')
        self.assertEqual(plan('live')['decision'], 'missing-live-operation')
        self.assertEqual(route(layout='free', available=['cli.compose'])['decision'], 'draft-only')

    def test_labels_checked_before_loading_any_runtime(self):
        with tempfile.TemporaryDirectory() as tmp:
            spec = json.loads((ROOT / 'examples/flujo.json').read_text())
            spec['connections'][1]['label'] = '🌱' * 201
            path = Path(tmp)/'long.json'
            path.write_text(json.dumps(spec))
            error = invoke('compose',path,'--runtime',tmp,ok=False)['error']
            self.assertRegex(error, r'connections\[1\].*acepta.*201.*200')

    def test_incomplete_engine_names_missing_methods(self):
        with tempfile.TemporaryDirectory() as tmp:
            pkg = Path(tmp)/'pkg'
            pkg.mkdir()
            (pkg/'nextdraw_wasm.js').write_text("""
export function initSync() {}
export function build_id(){return 'fixture-incompleto'}
export class Session { constructor() {throw Error('No debe instanciarse')} }
""")
            (pkg/'nextdraw_wasm_bg.wasm').write_bytes(b'')
            result = invoke('compose','examples/flujo.json','--runtime',tmp,ok=False)
            self.assertRegex(result['error'], 'fixture-incompleto.*wasm.composePreview.*setup')
            self.assertNotIn('session[name]',result['error'])

    def test_setup_detects_unverified_files_without_import(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            (directory/'pkg').mkdir()
            item = directory/next(iter(setup.FILES))
            item.write_text("throw Error('No debe ejecutarse')")
            self.assertIn('SHA-256',invoke('setup','--runtime',tmp,ok=False)['error'])
            self.assertFalse((directory/'client').exists())
            env = dict(os.environ, HOME=tmp)
            env.pop('NEXTDRAW_DIR',None)
            self.assertIn('setup', invoke('probe',env=env,ok=False)['error'])
            self.assertFalse((directory/'.nextdraw-authoring-0.21.0').exists())

    def test_modes_reject_irrelevant_options(self):
        for args in [('edit','examples/relato.nextdraw'), ('scene','doc','--changes','ops'),
                     ('deck','spec','--connect','ops'), ('scene','doc','--orbit'),
                     ('setup','--out','doc.nextdraw'),('probe','--inspect')]:
            self.assertIn('error',invoke(*args,ok=False))


@unittest.skipUnless(os.environ.get("NEXTDRAW_DIR"), "Requiere NEXTDRAW_DIR de confianza")
class FeedbackWithEngine(unittest.TestCase):
    def test_exact_boxes_then_links_and_one_title_change(self):
        with tempfile.TemporaryDirectory() as d:
            base, new = Path(d)/'base.nextdraw', Path(d)/'new.nextdraw'
            report = invoke('scene','examples/entrega.nextdraw','--connect','examples/enlaces.json',
                            '--orbit','--out',base,'--inspect-id','titulo')
            self.assertEqual(report['geometry']['count'],0)
            self.assertEqual(report['kinds']['arrow'],4)
            self.assertEqual([e['id'] for e in report['layout']],['titulo'])
            before = base.read_bytes()
            def index(data):
                return {e['id']:e for e in json.loads(data)['elements']}
            elements = index(before)
            self.assertEqual({e['fontSize'] for e in elements.values() if e['type']=='text'},
                             {16,18,20,21,23,32,54})
            for link in json.loads((ROOT/'examples/enlaces.json').read_text()):
                arrow = elements[link['id']]
                self.assertEqual(arrow['frameId'],'sistema')
                for end, key in [('startBinding','sourceId'),('endBinding','targetId')]:
                    self.assertEqual(arrow[end]['elementId'],link[key])
                    self.assertEqual(arrow[end]['mode'],'orbit')
            self.assertEqual(elements['unit']['width'],340)
            answer = invoke('edit',base,'--changes','examples/cambios.json','--out',new)
            self.assertEqual(answer['edit'],dict(changed=['titulo'],indirect=[]))
            self.assertEqual(base.read_bytes(),before)
            result = index(new.read_bytes())
            self.assertEqual(result.pop('titulo')['text'],'Una entrega verificable')
            elements.pop('titulo')
            self.assertEqual(elements,result)
            self.assertIn('repetido',invoke('scene',base,'--connect','examples/enlaces.json',ok=False)['error'])

    def test_one_line_optical_preview_and_edited_copy(self):
        with tempfile.TemporaryDirectory() as d:
            base, raw, view, ops = [Path(d)/f for f in ('base.nextdraw','raw.svg','view.svg','ops.json')]
            result = invoke('compose','examples/flujo.json','--orbit','--out',base,'--svg',raw,
                            '--preview',view,'--inspect-id','cambio')
            self.assertEqual([e['id'] for e in result['layout']],['cambio','cambio__label'])
            self.assertRegex(raw.read_text(),r'data-id="cambio__label" [^>]+y="32"')
            self.assertRegex(view.read_text(),r'data-id="cambio__label" [^>]+y="47"')
            ops.write_text('[{"id":"cambio__label","text":"Inicio"},{"id":"fallos","move":[0,24]}]')
            reply = invoke('edit',base,'--changes',ops)
            self.assertEqual(reply['files'],[])
            self.assertEqual(reply['edit']['changed'],['cambio__label','fallos'])
            self.assertIn('rechaza',[e['id'] for e in reply['edit']['indirect']])

    def test_rejection_never_writes_a_partial_document(self):
        with tempfile.TemporaryDirectory() as d:
            target = Path(d)/'invalid.nextdraw'
            links = json.loads((ROOT/'examples/enlaces.json').read_text())
            links[2]['targetId'] = 'missing'
            src = Path(d)/'links.json'
            src.write_text(json.dumps(links))
            msg=invoke('scene','examples/entrega.nextdraw','--connect',src,'--out',target,ok=False)['error']
            self.assertRegex(msg, r'connect\[2\].*unit.*missing')
            self.assertFalse(target.exists())
            msg=invoke('compose','examples/flujo.json','--orbit','--resize','["entrega",20,0,120,80]',
                       '--allow-overlap','["cambio","entrega"]','--out',target,ok=False)['error']
            self.assertRegex(msg, r'connections\[0\].*ejecuta.*cambio.*entrega.*solape')
            self.assertFalse(target.exists())
