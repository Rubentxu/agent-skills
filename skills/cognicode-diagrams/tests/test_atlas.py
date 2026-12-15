import importlib.util
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL / "scripts"))
import atlas
import evidence_contract as contract
import render_markmap
import workspace


def repo_setup(tmp):
    home = tmp / 'home'; home.mkdir()
    repo = tmp / 'repo'; repo.mkdir()
    subprocess.run(['git','init','-q',str(repo)], check=True, capture_output=True)
    workspace.init(repo, home=home)
    workspace.init_lens(repo, 'c4', home=home)
    w = Path(workspace.inspect(repo, home=home)['workspace'])
    s = w/'lenses'/'c4'/'sources'/'workspace.dsl'; s.write_text('workspace "sample" "sample" { model {} views {} }')
    r = w/'lenses'/'c4'/'renders'/'context.svg'; r.write_text('<svg xmlns="http://www.w3.org/2000/svg"></svg>')
    return home, repo, w, s, r


class AtlasTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.home, self.repo, self.w, self.s, self.r = repo_setup(Path(self.tmp.name))

    def tearDown(self):
        self.tmp.cleanup()

    def test_build_navigation_markdown_links_to_real_assets(self):
        result=atlas.build(self.repo, home=self.home)
        self.assertEqual(result['status'], 'ATLAS_SOURCE_READY')
        content=Path(result['markdown']).read_text()
        self.assertIn('![context](../lenses/c4/renders/context.svg)',content)
        self.assertIn('[workspace.dsl](../lenses/c4/sources/workspace.dsl)',content)
        self.assertNotIn(str(self.repo),content)
        self.assertTrue(Path(result['markdown']).is_relative_to(self.w))
        self.assertEqual(atlas.check(self.repo, home=self.home)['status'],'CURRENT')

    def test_idempotent_and_stale_after_image_change(self):
        result=atlas.build(self.repo, home=self.home)
        m=Path(result['markdown']); old=m.stat().st_mtime_ns
        atlas.build(self.repo, home=self.home)
        self.assertEqual(m.stat().st_mtime_ns,old)
        self.r.write_text('<svg changed="true"/>')
        self.assertEqual(atlas.check(self.repo,home=self.home)['status'],'STALE')
        atlas.build(self.repo,home=self.home)
        self.assertEqual(atlas.check(self.repo,home=self.home)['status'],'CURRENT')

    def test_added_file_stale_and_rebuild(self):
        atlas.build(self.repo,home=self.home)
        (self.r.parent/'other.png').write_bytes(b'png')
        self.assertEqual(atlas.check(self.repo,home=self.home)['status'],'STALE')
        self.assertEqual(atlas.build(self.repo,home=self.home)['artifacts'],3)

    def test_bad_links_never_created(self):
        (self.r.parent/'escape.svg').symlink_to(self.repo/'.git'/'HEAD')
        with self.assertRaises(atlas.AtlasError):
            atlas.build(self.repo, home=self.home)
        self.assertFalse((self.w/'navigation'/'atlas.md').exists())

    def test_does_not_replace_user_authored_navigation(self):
        nav=self.w/'navigation';nav.mkdir()
        (nav/'atlas.md').write_text('my own notes')
        with self.assertRaises(atlas.AtlasError):
            atlas.build(self.repo,home=self.home)
        self.assertEqual((nav/'atlas.md').read_text(),'my own notes')

    def test_no_assets_failure(self):
        self.s.unlink();self.r.unlink()
        with self.assertRaises(atlas.AtlasError):
            atlas.build(self.repo,home=self.home)

    def test_no_projector_url_without_explicit_discovery(self):
        src=atlas.build(self.repo,home=self.home)['markdown']
        self.assertNotIn('127.0.0.1', Path(src).read_text())

    def test_url_only_for_verified_projector(self):
        with patch.object(atlas, 'discover_viewers', return_value={'c4':['[likec4 local](http://127.0.0.1:5173/)']}):
            result=atlas.build(self.repo,home=self.home,inspect_viewers=True)
        self.assertEqual(result['viewer_links'],1)
        self.assertIn('http://127.0.0.1:5173/',Path(result['markdown']).read_text())

    def test_garbage_filename_escaped_and_url_encoded(self):
        strange=self.r.parent/'bad(name)[x].svg'
        strange.write_text('<svg/>')
        result=atlas.build(self.repo,home=self.home)
        body=Path(result['markdown']).read_text()
        self.assertIn('bad%28name%29%5Bx%5D.svg',body)
        self.assertNotIn('bad(name)[x].svg',body)

    def test_report_is_not_cognicode_graph(self):
        r=atlas.build(self.repo,home=self.home)
        data=json.loads(Path(r['manifest']).read_text())
        self.assertEqual(data['semantic_certification'],'not_claimed')
        self.assertEqual(data['generator'],'cognicode-diagrams-atlas')


    def test_sync_creates_navigable_knowledge_without_any_diagram(self):
        self.s.unlink()
        self.r.unlink()
        (self.w / "evidence" / "claims.json").write_text(json.dumps([
            {"id": "C-1", "kind": "entity", "status": "OBSERVED_CODE",
             "symbol_id": "A::handler", "query_ids": ["Q-1"]}]))
        (self.w / "evidence" / "queries.json").write_text(json.dumps([{"id": "Q-1"}]))
        result = atlas.build(self.repo, home=self.home)
        self.assertEqual(result["claims"], 1)
        content = Path(result["markdown"]).read_text()
        self.assertIn("A::handler", content)
        self.assertIn("claims.json", content)
        self.assertEqual(atlas.check(self.repo, home=self.home)["status"], "CURRENT")

    def test_new_claim_or_view_invalidates_atlas_and_rebuilds(self):
        atlas.build(self.repo, home=self.home)
        c = self.w / "evidence" / "claims.json"
        c.write_text(json.dumps([{"id": "C-2", "kind": "relation", "status": "observed",
                                  "from_symbol": "A::run", "to_symbol": "B::save",
                                  "relation_source": "reference_link"}]))
        self.assertEqual(atlas.check(self.repo, home=self.home)["status"], "STALE")
        atlas.build(self.repo, home=self.home)
        report = self.w / "lenses" / "c4" / "reports" / "context.atlas.json"
        c.write_text(json.dumps([{"id": "C-2", "kind": "entity", "status": "observed",
                                  "symbol_id": "A::run", "query_ids": ["Q-2"]}]))
        (self.w / "evidence" / "queries.json").write_text(json.dumps([
            {"id": "Q-2", "mode": "structured", "status": "ok", "symbol_ids": ["A::run"]}]))
        report.write_text(json.dumps({
            "schema_version": 1, "label": "Contexto",
            "claim_ids": ["C-2"],
            "assets": ["lenses/c4/sources/workspace.dsl", "lenses/c4/renders/context.svg"]}))
        self.assertEqual(atlas.check(self.repo, home=self.home)["status"], "STALE")
        result = atlas.build(self.repo, home=self.home)
        self.assertIn("A::run", Path(result["markdown"]).read_text())
        self.assertIn("context.svg", Path(result["markdown"]).read_text())
        self.assertEqual(result["linked_views"], 1)

    def test_view_claim_and_asset_must_be_real_and_local(self):
        # CGH-260.07: una vista invalida ya no bloquea el atlas; se reporta
        # con su vista y su claim, y nunca llega a enlazarse.
        (self.w / "evidence" / "claims.json").write_text(json.dumps([
            {"id": "C-3", "kind": "entity", "status": "observed", "symbol_id": "A"}]))
        report = self.w / "lenses" / "c4" / "reports" / "x.atlas.json"
        report.write_text(json.dumps({"schema_version": 1, "label": "X",
                                      "claim_ids": ["invented"],
                                      "assets": ["lenses/c4/renders/context.svg"]}))
        result = atlas.build(self.repo, home=self.home)
        self.assertEqual(result["linked_views"], 0)
        self.assertEqual(len(result["view_errors"]), 1)
        self.assertTrue(result["view_errors"][0]["view"].endswith("x.atlas.json"))
        self.assertIn("invented", result["view_errors"][0]["error"])
        report.write_text(json.dumps({"schema_version": 1, "label": "X",
                                      "claim_ids": ["C-3"], "assets": ["../../secret"]}))
        result = atlas.build(self.repo, home=self.home)
        self.assertEqual(len(result["view_errors"]), 1)
        self.assertNotIn("secret", Path(result["markdown"]).read_text())

    def test_evidence_symlink_and_unknown_query_rejected(self):
        p = self.w / "evidence" / "claims.json"
        p.symlink_to(self.repo / ".git" / "HEAD")
        with self.assertRaises(atlas.KnowledgeError):
            atlas.build(self.repo, home=self.home)
        p.unlink()
        p.write_text(json.dumps([{"id": "C-4", "kind": "entity", "status": "observed",
                                  "symbol_id": "A", "query_ids": ["Q-404"]}]))
        (self.w / "evidence" / "queries.json").write_text("[]")
        with self.assertRaises(atlas.KnowledgeError):
            atlas.build(self.repo, home=self.home)


    def test_semantic_categories_have_traceable_provenance(self):
        (self.w / "evidence" / "queries.json").write_text(json.dumps([{"id": "Q-1"}]))
        (self.w / "evidence" / "claims.json").write_text(json.dumps([
            {"id": "C-A", "kind": "entity", "status": "OBSERVED_CODE",
             "category": "surface", "symbol_id": "Grpc::serve", "coverage": "partial",
             "query_ids": ["Q-1"], "plane": "static"},
            {"id": "C-B", "kind": "relation", "status": "OBSERVED_CODE", "category": "external",
             "from_symbol": "Client::send", "to_symbol": "Server::accept",
             "query_ids": ["Q-1"], "coverage": "unknown",
             "attributes": {"technology": "gRPC"}}]))
        output = atlas.build(self.repo, home=self.home)
        content = Path(output["markdown"]).read_text()
        self.assertIn("Superficies", content)
        self.assertIn("Sistemas externos", content)
        self.assertIn("Q-1", content)
        self.assertIn("cobertura:partial", content)
        self.assertIn("gRPC", content)

    def test_intention_separate_and_cannot_justify_implemented_diagram(self):
        c = self.w / "evidence" / "claims.json"
        c.write_text(json.dumps([{"id": "I-1", "kind": "entity", "category": "intent",
                                  "provenance": "CURATED_INTENT", "curator": "usuario",
                                  "symbol_id": "Objetivo declarado", "plane": "intent"}]))
        result = atlas.build(self.repo, home=self.home)
        self.assertIn("NO demuestra implementacion", Path(result["markdown"]).read_text())
        view = self.w / "lenses" / "c4" / "reports" / "bad.atlas.json"
        view.write_text(json.dumps({"schema_version": 1, "label": "Falso",
                                    "claim_ids": ["I-1"], "assets": ["lenses/c4/renders/context.svg"]}))
        result = atlas.build(self.repo, home=self.home)
        self.assertEqual(len(result["view_errors"]), 1)
        self.assertIn("I-1", result["view_errors"][0]["error"])
        self.assertNotIn("Falso", Path(result["markdown"]).read_text())

    def test_code_doc_without_cognicode_ledger_is_not_certified(self):
        (self.w / "evidence" / "claims.json").write_text(json.dumps([
            {"id": "I-DOC", "kind": "entity", "category": "intent",
             "provenance": "CODE_DOC", "plane": "intent",
             "symbol_id": "Service KDoc", "query_ids": ["Q-77"]}]))
        r = atlas.build(self.repo, home=self.home)
        content = Path(r["markdown"]).read_text()
        self.assertIn("UNKNOWN  sin query", content)
        self.assertIn("NO demuestra implementacion", content)

    def test_doc_intent_requires_separate_explicit_mode(self):
        (self.w / "evidence" / "claims.json").write_text(json.dumps([
            {"id": "I-2", "kind": "entity", "category": "intent",
             "status": "DOC_INTENT", "symbol_id": "documentacion externa"}]))
        with self.assertRaises(atlas.KnowledgeError):
            atlas.build(self.repo, home=self.home)

    def test_una_observacion_sin_corroborar_no_se_declara_desconocida(self):
        # It was observed; nothing corroborates it. Publishing it as
        # "unknown" would deny what happened, and publishing it as plain
        # OBSERVED_CODE would overstate it. Both facts go out together.
        (self.w / "evidence" / "claims.json").write_text(json.dumps([
            {"id": "C-LEGACY", "kind": "entity", "symbol_id": "Legacy::entry",
             "status": "OBSERVED_CODE"}]))
        out = atlas.build(self.repo, home=self.home)
        content = Path(out["markdown"]).read_text()
        self.assertIn("OBSERVED CODE  sin corroborar", content)
        self.assertNotIn("UNKNOWN  sin corroborar", content)

    def test_sync_is_idempotent_with_unchanged_claim_ledger(self):
        (self.w / "evidence" / "claims.json").write_text(json.dumps([
            {"id": "C-5", "kind": "entity", "status": "observed", "symbol_id": "A"}]))
        result = atlas.build(self.repo, home=self.home)
        md = Path(result["markdown"])
        before = md.stat().st_mtime_ns
        atlas.build(self.repo, home=self.home)
        self.assertEqual(md.stat().st_mtime_ns, before)


    def test_unverified_claim_is_reported_and_not_linked_as_implementation(self):
        ledger = self.w / "evidence/claims.json"
        queries = self.w / "evidence/queries.json"
        view = self.w / "lenses/c4/reports/invalid.atlas.json"
        ledger.write_text(json.dumps([{"id": "X", "kind": "entity",
                                       "status": "INFERRED", "symbol_id": "No::code"}]))
        view.write_text(json.dumps({"schema_version": 1, "label": "Wrong",
                                    "claim_ids": ["X"], "assets": ["lenses/c4/renders/context.svg"]}))
        result = atlas.build(self.repo, home=self.home)
        self.assertEqual(result["linked_views"], 0)
        self.assertEqual(len(result["view_errors"]), 1)
        self.assertIn("corroborated", result["view_errors"][0]["error"])
        self.assertIn("X", result["view_errors"][0]["error"])
        ledger.write_text(json.dumps([{"id": "X", "kind": "entity",
                                       "status": "OBSERVED_CODE", "symbol_id": "No::code",
                                       "query_ids": ["Q-X"]}]))
        queries.write_text(json.dumps([{"id": "Q-X", "mode": "structured", "status": "failed",
                                       "symbol_ids": ["No::code"]}]))
        result = atlas.build(self.repo, home=self.home)
        self.assertEqual(len(result["view_errors"]), 1)
        self.assertIn("corroborated", result["view_errors"][0]["error"])
        queries.write_text(json.dumps([{"id": "Q-X", "mode": "structured", "status": "ok",
                                       "symbol_ids": ["No::code"], "source": "cognicode"}]))
        result = atlas.build(self.repo, home=self.home)
        self.assertEqual(result["view_errors"], [])
        self.assertEqual(result["linked_views"], 1)

    def test_sync_sincroniza_el_resto_cuando_una_vista_falla(self):
        # CGH-260.07 AC2: la vista rota se reporta con vista y claim; la
        # buena se enlaza y el atlas se publica igualmente.
        (self.w / "evidence" / "claims.json").write_text(json.dumps([
            {"id": "C-1", "kind": "entity", "status": "OBSERVED_CODE",
             "symbol_id": "A::run", "query_ids": ["Q-1"]}]))
        (self.w / "evidence" / "queries.json").write_text(json.dumps([
            {"id": "Q-1", "mode": "structured", "status": "ok", "source": "cognicode",
             "symbol_ids": ["A::run"]}]))
        reports = self.w / "lenses" / "c4" / "reports"
        (reports / "good.atlas.json").write_text(json.dumps({
            "schema_version": 1, "label": "Buena", "claim_ids": ["C-1"],
            "assets": ["lenses/c4/renders/context.svg"]}))
        (reports / "bad.atlas.json").write_text(json.dumps({
            "schema_version": 1, "label": "Rota", "claim_ids": ["C-404"],
            "assets": ["lenses/c4/renders/context.svg"]}))
        result = atlas.build(self.repo, home=self.home)
        self.assertEqual(result["linked_views"], 1)
        self.assertEqual(len(result["view_errors"]), 1)
        self.assertTrue(result["view_errors"][0]["view"].endswith("bad.atlas.json"))
        self.assertIn("C-404", result["view_errors"][0]["error"])
        content = Path(result["markdown"]).read_text()
        self.assertIn("Buena", content)
        self.assertIn("Vistas no enlazadas", content)
        self.assertEqual(atlas.check(self.repo, home=self.home)["status"], "CURRENT")

    def test_una_referencia_localizada_se_enlaza_sin_ser_arista(self):
        # CGH-260.07 AC1: la misma seleccion conserva la reference_link
        # para los huecos de c4_view y el atlas la enlaza como referencia,
        # sin promoverla a arista (gate de veredicto, no gate de grafo).
        (self.w / "evidence" / "queries.json").write_text(json.dumps({
            "schema_version": contract.CONTRACT_VERSION, "queries": [
                {"query_id": "Q-1", "mode": "structured", "status": "ok",
                 "source": "cognicode", "observation_plane": "static",
                 "symbol_ids": ["A::run", "B::save"],
                 "reference_hits": [{"index": 0, "path": "src/main.rs", "line": 7}]}]}))
        (self.w / "evidence" / "claims.json").write_text(json.dumps({
            "schema_version": contract.CONTRACT_VERSION, "claims": [
                {"claim_id": "R-1", "kind": "relation", "provenance": "OBSERVED_CODE",
                 "plane": "static", "coverage": "partial",
                 "relation_source": "reference_link",
                 "from_symbol": "A::run", "to_symbol": "B::save",
                 "reference": {"query_id": "Q-1", "index": 0, "path": "src/main.rs", "line": 7},
                 "query_ids": ["Q-1"]}]}))
        (self.w / "lenses" / "c4" / "reports" / "refs.atlas.json").write_text(json.dumps({
            "schema_version": 1, "label": "Referencias", "claim_ids": ["R-1"],
            "assets": ["lenses/c4/sources/workspace.dsl"]}))
        result = atlas.build(self.repo, home=self.home)
        self.assertEqual(result["view_errors"], [])
        self.assertEqual(result["linked_views"], 1)
        self.assertIn("referencia", Path(result["markdown"]).read_text())

    def test_el_encabezado_conserva_la_identidad_tecnica_del_simbolo(self):
        # CGH-260.09 AC3 + CGH-282: el sanitizador generico convierte '_'
        # en espacios y el encabezado deja de nombrar al simbolo real.
        # CGH-282 mueve la identidad completa a un hijo `id:` y el titulo
        # pasa a la etiqueta corta derivada (name@path:line incluido).
        (self.w / "evidence" / "claims.json").write_text(json.dumps([
            {"id": "C-9", "kind": "entity", "status": "OBSERVED_CODE",
             "symbol_id": "clap_command@crates/cli/src/goals_clap.rs:22",
             "query_ids": ["Q-9"]}]))
        (self.w / "evidence" / "queries.json").write_text(json.dumps([
            {"id": "Q-9", "mode": "structured", "status": "ok", "source": "cognicode",
             "symbol_ids": ["clap_command@crates/cli/src/goals_clap.rs:22"]}]))
        result = atlas.build(self.repo, home=self.home)
        content = Path(result["markdown"]).read_text()
        self.assertIn("#### cli/src/goals_clap.rs · clap_command", content)
        self.assertNotIn("#### clap_command@crates/cli/src/goals_clap.rs:22", content)
        self.assertIn("- id: clap_command@crates/cli/src/goals_clap.rs:22", content)

    def test_router_supports_atlas_from_claims_before_diagrams(self):
        import affordances
        result = affordances.affordances({"intent": "atlas", "workspace": "ready",
               "atlas_assets": "absent", "atlas_claims_ready": True, "atlas_source": "absent"})
        self.assertEqual(result["recommended"], "build-atlas")

    def test_atlas_discovers_derived_inputs_once_per_sync(self):
        import knowledge_atlas
        with patch.object(knowledge_atlas, "inputs", wraps=knowledge_atlas.inputs) as discovered:
            atlas.build(self.repo, home=self.home)
        self.assertEqual(discovered.call_count, 1)

    def test_html_render_requires_current_atlas(self):
        with self.assertRaises(render_markmap.RenderError):
            render_markmap.render(self.repo,home=self.home)

    def test_generated_atlas_has_world_readable_static_mode(self):
        r = atlas.build(self.repo, home=self.home)
        self.assertEqual(Path(r["markdown"]).stat().st_mode & 0o777, 0o644)
        self.assertEqual(Path(r["manifest"]).stat().st_mode & 0o777, 0o644)

    def test_html_render_native_fake_markmap_and_no_network(self):
        atlas.build(self.repo,home=self.home)
        fake=subprocess.CompletedProcess(args=['markmap'],returncode=0,stdout='',stderr='')
        seen=[]
        def run(cmd):
            seen.append(list(cmd))
            Path(cmd[-1]).write_text('<html><script>hi</script></html>')
            return fake
        with patch.object(render_markmap.shutil,'which',return_value='/usr/bin/markmap'),patch.object(render_markmap,'_run',side_effect=run):
            r=render_markmap.render(self.repo,home=self.home,engine='native')
        # CGH-273: current @markmap/cli rejects --offline; native writes offline HTML by default.
        self.assertEqual(len(seen),1)
        self.assertNotIn('--offline',seen[0])
        self.assertEqual(r['status'],'RENDERED_NOT_VISUALLY_REVIEWED')
        self.assertTrue(Path(r['html']).read_text().startswith('<!-- cognicode-diagrams markmap -->'))
        self.assertEqual(Path(r['html']).stat().st_mode & 0o777, 0o644)

    def test_html_failure_preserves_existing(self):
        atlas.build(self.repo,home=self.home)
        with patch.object(render_markmap.shutil,'which',return_value='/usr/bin/markmap'),patch.object(render_markmap,'_run',return_value=subprocess.CompletedProcess(['markmap'],1,'','failed')):
            with self.assertRaises(render_markmap.RenderError):
                render_markmap.render(self.repo,home=self.home,engine='native')
        self.assertFalse((self.w/'navigation'/'atlas.html').exists())

    def test_container_does_not_mount_repo_and_default_network_off(self):
        atlas.build(self.repo,home=self.home)
        def run(cmd):
            self.assertIn('--network',cmd)
            self.assertEqual(cmd[cmd.index('--network')+1],'none')
            self.assertIn(f'{self.w}:/data:ro,z',cmd)
            self.assertIn('--userns=keep-id', cmd)
            self.assertNotIn(str(self.repo), ' '.join(cmd))
            fname=cmd[-1].split('/')[-1]
            (self.w/'navigation'/fname).write_text('<html><script>hi</script></html>')
            return subprocess.CompletedProcess(cmd,0,'','')
        with patch.object(render_markmap.shutil,'which',return_value='/usr/bin/podman'),patch.object(render_markmap,'_run',side_effect=run):
            r=render_markmap.render(self.repo,home=self.home,engine='podman')
        self.assertEqual(r['status'],'RENDERED_NOT_VISUALLY_REVIEWED')

    def test_render_rejects_ungenerated_html(self):
        atlas.build(self.repo,home=self.home)
        (self.w/'navigation'/'atlas.html').write_text('existing user data')
        with self.assertRaises(render_markmap.RenderError):
            render_markmap.render(self.repo,home=self.home,engine='native')

    LONG_A = ("/home/labs/proj/worker/process/src/main/kotlin/io/jenkins/fabric/"
              "worker/process/WorkerMain.kt:trustAnchorFrom:736")
    LONG_B = ("/home/labs/proj/adapters/tls/src/main/kotlin/io/jenkins/fabric/"
              "adapters/tls/TrustAnchor.kt:pemFile:90")

    def test_cgh282_symbol_heading_is_short_and_identity_travels_as_child(self):
        (self.w / "evidence" / "claims.json").write_text(json.dumps([
            {"id": "C-282", "kind": "entity", "status": "OBSERVED_CODE",
             "symbol_id": self.LONG_A, "query_ids": ["Q-282"]}]))
        (self.w / "evidence" / "queries.json").write_text(json.dumps([
            {"id": "Q-282", "mode": "structured", "status": "ok", "source": "cognicode",
             "symbol_ids": [self.LONG_A]}]))
        result = atlas.build(self.repo, home=self.home)
        content = Path(result["markdown"]).read_text()
        self.assertIn("#### worker/process/WorkerMain.kt · trustAnchorFrom", content)
        for line in content.splitlines():
            if line.startswith("####"):
                self.assertNotIn("/home/labs/proj", line)
        self.assertIn("- id: " + self.LONG_A, content)
        self.assertEqual(atlas.check(self.repo, home=self.home)["status"], "CURRENT")

    def test_cgh282_relation_destination_is_short_with_full_identity_child(self):
        (self.w / "evidence" / "queries.json").write_text(json.dumps([{"id": "Q-1"}]))
        (self.w / "evidence" / "claims.json").write_text(json.dumps([
            {"id": "R-282", "kind": "relation", "status": "OBSERVED_CODE",
             "from_symbol": self.LONG_A, "to_symbol": self.LONG_B,
             "query_ids": ["Q-1"]}]))
        result = atlas.build(self.repo, home=self.home)
        content = Path(result["markdown"]).read_text()
        self.assertIn("#### worker/process/WorkerMain.kt · trustAnchorFrom", content)
        claim_line = next(l for l in content.splitlines() if "R-282" in l)
        self.assertIn("→ adapters/tls/TrustAnchor.kt · pemFile", claim_line)
        self.assertNotIn("/home/labs/proj", claim_line)
        self.assertIn("  - destino: " + self.LONG_B, content)

    def test_cgh282_location_path_derives_label_for_plain_symbol(self):
        (self.w / "evidence" / "queries.json").write_text(json.dumps([
            {"id": "Q-1", "mode": "structured", "status": "ok", "source": "cognicode",
             "symbol_ids": ["TrustAnchor"],
             "symbol_locations": {"TrustAnchor": {
                 "path": "adapters/tls/src/TrustAnchor.kt", "line": 90}}}]))
        (self.w / "evidence" / "claims.json").write_text(json.dumps([
            {"id": "C-LOC", "kind": "entity", "status": "OBSERVED_CODE",
             "symbol_id": "TrustAnchor", "query_ids": ["Q-1"]}]))
        result = atlas.build(self.repo, home=self.home)
        content = Path(result["markdown"]).read_text()
        # Plain short ids keep their name; no invented tail without evidence
        # longer than the id itself.
        self.assertIn("#### TrustAnchor", content)

    def test_cgh282_colliding_short_headings_widen_the_tail(self):
        a = "/alpha/x/y/File.kt:main:1"
        b = "/beta/x/y/File.kt:main:2"
        (self.w / "evidence" / "claims.json").write_text(json.dumps([
            {"id": "C-A", "kind": "entity", "status": "OBSERVED_CODE",
             "symbol_id": a, "query_ids": ["Q-1"]},
            {"id": "C-B", "kind": "entity", "status": "OBSERVED_CODE",
             "symbol_id": b, "query_ids": ["Q-1"]}]))
        (self.w / "evidence" / "queries.json").write_text(json.dumps([{"id": "Q-1"}]))
        result = atlas.build(self.repo, home=self.home)
        content = Path(result["markdown"]).read_text()
        headings = [l for l in content.splitlines() if l.startswith("####")]
        self.assertEqual(len(headings), 2)
        self.assertEqual(len(set(headings)), 2)
        self.assertIn("#### x/y/File.kt · main", headings)
        self.assertIn("#### beta/x/y/File.kt · main", headings)
        self.assertIn("- id: " + a, content)
        self.assertIn("- id: " + b, content)

    def test_cgh282_atlas_opens_with_markmap_fold_frontmatter(self):
        result = atlas.build(self.repo, home=self.home)
        content = Path(result["markdown"]).read_text()
        self.assertTrue(content.startswith(
            "---\nmarkmap:\n  foldLevel: 3\n---\n" + atlas.MARKER), content[:120])
        # An atlas written by the previous generator (marker first, no
        # frontmatter) is still owned and rebuilds to CURRENT.
        md = Path(result["markdown"])
        md.write_text(atlas.MARKER + "\nold body\n")
        atlas.build(self.repo, home=self.home)
        self.assertEqual(atlas.check(self.repo, home=self.home)["status"], "CURRENT")
        self.assertTrue(md.read_text().startswith("---\nmarkmap:"))


if __name__ == '__main__':
    unittest.main()

# Cross-lens atlas flow is independent from C4 lens and CogniCode runtime.
import affordances

class AtlasRoutingTests(unittest.TestCase):
    def test_uninitialized_workspace_gates_atlas(self):
        r = affordances.affordances({'intent':'atlas','workspace':'unknown'})
        self.assertEqual(r['recommended'], 'inspect-workspace')

    def test_missing_assets_blocks(self):
        r=affordances.affordances({'intent':'atlas','workspace':'ready','atlas_assets':'absent'})
        self.assertEqual(r['status'],'BLOCKED')

    def test_atlas_does_not_need_lens_or_mcp(self):
        r=affordances.affordances({'intent':'atlas','workspace':'ready','atlas_assets':'present','atlas_source':'absent'})
        self.assertEqual(r['recommended'],'build-atlas')

    def test_stale_atlas_rebuilt(self):
        r=affordances.affordances({'intent':'atlas','workspace':'ready','atlas_source':'stale'})
        self.assertEqual(r['recommended'],'build-atlas')

    def test_render_without_markmap_does_not_claim_done(self):
        r=affordances.affordances({'intent':'atlas','workspace':'ready','atlas_source':'ready','markmap':'missing'})
        self.assertEqual(r['status'],'PARTIAL')

    def test_html_rendered_needs_visual_review(self):
        r=affordances.affordances({'intent':'atlas','workspace':'ready','atlas_source':'ready','atlas_html':'rendered'})
        self.assertEqual(r['recommended'],'open-atlas')

    def test_review_verified_only_as_visual(self):
        r=affordances.affordances({'intent':'atlas','workspace':'ready','atlas_source':'ready','atlas_html':'rendered','visual_review':'passed'})
        self.assertEqual(r['status'],'VERIFIED')
        self.assertEqual(r['recommended'],'finish')


def vista_derivada(view="lectura", question="C3"):
    """Una vista derivada en la forma que el proyector publica."""
    return {
        "schema_version": 1,
        "generator": "cognicode-diagrams-c4-view",
        "lens": "c4",
        "view": view,
        "question": question,
        "label": "Vista de prueba",
        "elements": [], "relations": [], "holes": [],
        "status": "complete",
    }


class ViewDigestTests(unittest.TestCase):
    """Las vistas derivadas son artefactos del atlas, como sources y renders.

    El atlas lista lo que existe para que quien navega sepa que esas
    vistas existen y son las que son: su suma entra en el manifiesto, y
    una vista que cambia despues del sync deja el atlas desactualizado,
    igual que un render que cambia.
    """

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.home, self.repo, self.w, self.s, self.r = repo_setup(Path(self.tmp.name))
        self.views = self.w / "lenses" / "c4" / "views"
        self.views.mkdir(exist_ok=True)
        self.v = self.views / "lectura.json"
        self.v.write_text(json.dumps(vista_derivada()), encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def test_una_vista_derivada_se_digiere_como_artefacto_del_atlas(self):
        result = atlas.build(self.repo, home=self.home)
        self.assertEqual(result["status"], "ATLAS_SOURCE_READY")
        # La vista cuenta en el inventario, junto a sources y renders.
        self.assertEqual(result["artifacts"], 3)
        content = Path(result["markdown"]).read_text()
        self.assertIn("lectura.json", content)
        manifest = json.loads(
            (self.w / "navigation" / "atlas.manifest.json").read_text(encoding="utf-8"))
        relativa = "lenses/c4/views/lectura.json"
        self.assertIn(relativa, manifest["artifacts"]["c4"],
                      "la suma de la vista entra en el manifiesto")
        self.assertEqual(manifest["artifacts"]["c4"][relativa],
                         hashlib.sha256(self.v.read_bytes()).hexdigest())
        self.assertEqual(atlas.check(self.repo, home=self.home)["status"], "CURRENT")

    def test_una_vista_manipulada_tras_el_sync_deja_el_atlas_desactualizado(self):
        atlas.build(self.repo, home=self.home)
        self.assertEqual(atlas.check(self.repo, home=self.home)["status"], "CURRENT")
        manipulada = vista_derivada()
        manipulada["status"] = "partial"
        manipulada["holes"] = [{"claim_id": "C-9", "reason": "inventado despues"}]
        self.v.write_text(json.dumps(manipulada), encoding="utf-8")
        self.assertEqual(atlas.check(self.repo, home=self.home)["status"], "STALE")
        atlas.build(self.repo, home=self.home)
        self.assertEqual(atlas.check(self.repo, home=self.home)["status"], "CURRENT")

    def test_un_json_que_no_declara_el_contrato_de_vista_no_es_del_atlas(self):
        # Un json cualquiera en views/ no es material de esta skill: se
        # salta, igual que un html que no es editorial.
        (self.views / "ajeno.json").write_text(json.dumps({"otra": "cosa"}), encoding="utf-8")
        result = atlas.build(self.repo, home=self.home)
        self.assertEqual(result["artifacts"], 3)
        manifest = json.loads(
            (self.w / "navigation" / "atlas.manifest.json").read_text(encoding="utf-8"))
        self.assertNotIn("lenses/c4/views/ajeno.json", manifest["artifacts"]["c4"])

    def test_una_vista_enlazada_no_se_digiere(self):
        (self.views / "enlazada.json").symlink_to(self.repo / ".git" / "HEAD")
        with self.assertRaises(atlas.AtlasError):
            atlas.build(self.repo, home=self.home)


class ViewQuestionIndexTests(unittest.TestCase):
    """Las preguntas guiadas son las vistas que el material declara.

    Quien llega al atlas puede preguntarse que se puede preguntar: el
    indice de vistas responde con la pregunta y la etiqueta de cada
    vista derivada, sin abrir los ficheros. Un json ajeno no entra en
    el indice; una vista derivada sin pregunta se digiere pero no se
    indexa, porque una pregunta que no declara su letra no guia a
    nadie.
    """

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.home, self.repo, self.w, self.s, self.r = repo_setup(Path(self.tmp.name))
        self.views = self.w / "lenses" / "c4" / "views"
        self.views.mkdir(exist_ok=True)

    def tearDown(self):
        self.tmp.cleanup()

    def escribir(self, nombre, datos):
        path = self.views / nombre
        path.write_text(json.dumps(datos), encoding="utf-8")
        return path

    def test_el_indice_de_vistas_declara_pregunta_y_etiqueta(self):
        self.escribir("lectura.json", vista_derivada(view="lectura", question="C3"))
        self.escribir(
            "frontera.json",
            vista_derivada(view="frontera", question="C1"),
        )
        result = atlas.build(self.repo, home=self.home)
        self.assertEqual(result["status"], "ATLAS_SOURCE_READY")
        manifest = json.loads(
            (self.w / "navigation" / "atlas.manifest.json").read_text(encoding="utf-8"))
        indice = manifest["views_index"]["c4"]
        self.assertEqual(indice["lenses/c4/views/lectura.json"]["question"], "C3")
        self.assertEqual(
            indice["lenses/c4/views/frontera.json"]["label"], "Vista de prueba"
        )
        # La vista sigue contando como artefacto con su suma: el indice
        # anade la pregunta, no sustituye la suma.
        self.assertIn(
            hashlib.sha256(self.views.joinpath("lectura.json").read_bytes()).hexdigest(),
            manifest["artifacts"]["c4"].values(),
        )
        self.assertEqual(atlas.check(self.repo, home=self.home)["status"], "CURRENT")

    def test_el_markdown_guia_por_pregunta(self):
        self.escribir("lectura.json", vista_derivada(view="lectura", question="C3"))
        result = atlas.build(self.repo, home=self.home)
        content = Path(result["markdown"]).read_text()
        self.assertIn("C3", content)
        self.assertIn("lectura.json", content)

    def test_un_json_ajeno_no_entra_en_el_indice(self):
        (self.views / "ajeno.json").write_text(
            json.dumps({"otra": "cosa"}), encoding="utf-8"
        )
        result = atlas.build(self.repo, home=self.home)
        self.assertEqual(result["artifacts"], 2)
        manifest = json.loads(
            (self.w / "navigation" / "atlas.manifest.json").read_text(encoding="utf-8"))
        indice = manifest["views_index"]["c4"]
        self.assertEqual(indice, {}, "un ajeno no declara pregunta ninguna")

    def test_una_vista_sin_pregunta_se_digiere_pero_no_se_indexa(self):
        sin_pregunta = vista_derivada()
        del sin_pregunta["question"]
        self.escribir("muda.json", sin_pregunta)
        result = atlas.build(self.repo, home=self.home)
        self.assertEqual(result["artifacts"], 3)
        manifest = json.loads(
            (self.w / "navigation" / "atlas.manifest.json").read_text(encoding="utf-8"))
        self.assertNotIn(
            "lenses/c4/views/muda.json", manifest["views_index"]["c4"]
        )
