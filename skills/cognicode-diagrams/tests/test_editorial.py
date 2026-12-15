"""Focused tests for the optional editorial projector: no additional test harness."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL / "scripts"))
import atlas
import editorial
import workspace


class EditorialTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.repo = root / "repo"
        self.repo.mkdir()
        self.home = root / "home"
        self.home.mkdir()
        workspace.init(self.repo, home=self.home)
        workspace.init_lens(self.repo, "c4", home=self.home)
        self.w = Path(workspace.inspect(self.repo, home=self.home)["workspace"])
        self.source = self.w / "lenses/c4/sources/context.mmd"
        self.source.write_text("flowchart LR\nA-->B\n", encoding="utf-8")
        self.report = self.w / "lenses/c4/reports/context.atlas.json"
        self.report.write_text(json.dumps({
            "schema_version": 1, "plane": "implementation", "label": "Arquitectura C4",
            "claim_ids": ["C-1", "C-2", "R-1"],
            "assets": ["lenses/c4/sources/context.mmd"]
        }), encoding="utf-8")
        self.claims = self.w / "evidence/claims.json"
        self.queries = self.w / "evidence/queries.json"
        self.queries.write_text(json.dumps([{
            "query_id": "Q-1", "mode": "structured", "status": "ok",
            "observation_plane": "static", "symbol_ids": ["App::Api", "App::Store"],
            "relation_ids": ["rel-1"]
        }]), encoding="utf-8")
        self.claims.write_text(json.dumps([
            {"claim_id": "C-1", "kind": "entity", "provenance": "OBSERVED_CODE",
             "symbol_id": "App::Api", "category": "surface", "coverage": "complete",
             "query_ids": ["Q-1"], "plane": "static"},
            {"claim_id": "C-2", "kind": "entity", "provenance": "OBSERVED_CODE",
             "symbol_id": "App::Store", "category": "store", "coverage": "partial",
             "query_ids": ["Q-1"], "plane": "static"},
            {"claim_id": "R-1", "kind": "relation", "provenance": "OBSERVED_CODE",
             "from_symbol": "App::Api", "to_symbol": "App::Store",
             "relation_source": "graph_edge", "relation_id": "rel-1", "attributes": {"kind": "calls"},
             "coverage": "partial", "plane": "static", "query_ids": ["Q-1"]}
        ]), encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def test_title_lines_break_at_separators_not_mid_word(self):
        # CGH-274: long path-like labels wrap after '/' or '·', never mid-word.
        label = "workersession/WorkerChannel.kt · decodeTrustAnchor"
        lines = editorial.title_lines(label)
        self.assertGreater(len(lines), 1)
        for line in lines:
            self.assertLessEqual(len(line), 47)
        self.assertIn("decodeTrustAnchor", lines[-1])
        joined = " ".join(lines)
        self.assertIn("WorkerChannel.kt", joined)

    def test_no_relations_table_when_view_has_no_edges(self):
        # CGH-274: a view without demonstrated relations omits the table.
        report = json.loads(self.report.read_text(encoding="utf-8"))
        report["claim_ids"] = ["C-1", "C-2"]
        self.report.write_text(json.dumps(report), encoding="utf-8")
        out = editorial.render(self.repo, "context", home=self.home)
        html = Path(out["html"]).read_text(encoding="utf-8")
        self.assertNotIn("Relaciones demostradas en la vista", html)
        self.assertIn("Evidencia de componentes", html)

    def test_renders_html_svg_and_is_integrated_in_existing_atlas(self):
        out = editorial.render(self.repo, "context", home=self.home)
        self.assertEqual(out["coverage"], "PARTIAL / UNKNOWN COVERAGE")
        html = Path(out["html"]).read_text(encoding="utf-8")
        svg = Path(out["svg"]).read_text(encoding="utf-8")
        self.assertIn('data-claim-id="R-1"', html)
        self.assertIn('data-query-ids="Q-1"', svg)
        self.assertIn('data-plane="static"', svg)
        self.assertIn('http-equiv="Content-Security-Policy"', html)
        self.assertNotIn("<script", html)
        self.assertIn("App::Api", html)
        self.assertIn("Evidencia de componentes", html)
        self.assertIn("<td>Q-1</td>", html)
        self.assertEqual(editorial.render(self.repo, "context", home=self.home), out)
        report = json.loads(self.report.read_text(encoding="utf-8"))
        report["assets"] += [
            "lenses/c4/renders/context.editorial.svg",
            "lenses/c4/renders/context.editorial.html"]
        self.report.write_text(json.dumps(report), encoding="utf-8")
        result = atlas.build(self.repo, home=self.home)
        nav = Path(result["markdown"]).read_text(encoding="utf-8")
        self.assertIn("context.editorial.html", nav)
        self.assertIn("context.editorial.svg", nav)
        self.assertNotIn("![context.editorial.html]", nav)
        self.assertEqual(atlas.check(self.repo, home=self.home)["status"], "CURRENT")

    def _long_id_fixture(self, with_locations=True):
        long_a = ("/home/rdcabrera/Proyectos/labs/pipeline-kotlin/pipelinek/"
                  "pipeline-application/src/main/kotlin/dev/rubentxu/pipeline/v2/"
                  "application/Main.kt:main:113")
        long_b = ("/home/rdcabrera/Proyectos/labs/pipelinek-fabric/worker/process/"
                  "src/main/kotlin/io/jenkins/pipelinek/fabric/worker/process/"
                  "WorkerMain.kt:main:118")
        self.assertGreater(len(long_a), 94)
        locations = {}
        if with_locations:
            locations = {
                long_a: {"path": "pipelinek/pipeline-application/src/main/kotlin/"
                                 "dev/rubentxu/pipeline/v2/application/Main.kt", "line": 114},
                long_b: {"path": "worker/process/src/main/kotlin/io/jenkins/"
                                 "pipelinek/fabric/worker/process/WorkerMain.kt", "line": 119},
            }
        self.queries.write_text(json.dumps([{
            "query_id": "Q-1", "mode": "structured", "status": "ok",
            "observation_plane": "static", "symbol_ids": [long_a, long_b],
            "symbol_locations": locations,
        }]), encoding="utf-8")
        self.claims.write_text(json.dumps([
            {"claim_id": "C-1", "kind": "entity", "provenance": "OBSERVED_CODE",
             "symbol_id": long_a, "category": "surface", "coverage": "complete",
             "query_ids": ["Q-1"], "plane": "static"},
            {"claim_id": "C-2", "kind": "entity", "provenance": "OBSERVED_CODE",
             "symbol_id": long_b, "category": "surface", "coverage": "partial",
             "query_ids": ["Q-1"], "plane": "static"},
        ]), encoding="utf-8")
        report = json.loads(self.report.read_text(encoding="utf-8"))
        report["claim_ids"] = ["C-1", "C-2"]
        self.report.write_text(json.dumps(report), encoding="utf-8")
        return long_a, long_b

    def test_long_symbol_id_gets_short_visible_label_from_location(self):
        long_a, long_b = self._long_id_fixture(with_locations=True)
        out = editorial.render(self.repo, "context", home=self.home)
        svg = Path(out["svg"]).read_text(encoding="utf-8")
        html = Path(out["html"]).read_text(encoding="utf-8")
        self.assertIn("v2/application/Main.kt · main", svg)
        self.assertIn("process/WorkerMain.kt · main", svg)
        # El id tecnico completo permanece en tooltip y tabla.
        self.assertIn(long_a, html)
        self.assertIn(long_b, html)

    def test_long_symbol_id_without_location_derives_label_from_id(self):
        # CGH-281: no symbol_locations recorded, but the id itself has the
        # path:name:line form, so the short label derives from its own tail.
        long_a, long_b = self._long_id_fixture(with_locations=False)
        out = editorial.render(self.repo, "context", home=self.home)
        svg = Path(out["svg"]).read_text(encoding="utf-8")
        html = Path(out["html"]).read_text(encoding="utf-8")
        self.assertIn("v2/application/Main.kt · main", svg)
        self.assertIn("worker/process/WorkerMain.kt · main", svg)
        self.assertIn(long_a, html)
        self.assertIn(long_b, html)

    def test_overlong_symbol_without_any_derivation_still_fails_closed(self):
        # A separator-free overlong token has no honest short label.
        blob = "VeryLongSymbolName" * 6
        self.assertGreater(len(blob), 94)
        self.queries.write_text(json.dumps([{
            "query_id": "Q-1", "mode": "structured", "status": "ok",
            "observation_plane": "static", "symbol_ids": [blob, "App::Store"],
        }]), encoding="utf-8")
        self.claims.write_text(json.dumps([
            {"claim_id": "C-1", "kind": "entity", "provenance": "OBSERVED_CODE",
             "symbol_id": blob, "category": "surface", "coverage": "complete",
             "query_ids": ["Q-1"], "plane": "static"},
            {"claim_id": "C-2", "kind": "entity", "provenance": "OBSERVED_CODE",
             "symbol_id": "App::Store", "category": "store", "coverage": "partial",
             "query_ids": ["Q-1"], "plane": "static"},
        ]), encoding="utf-8")
        report = json.loads(self.report.read_text(encoding="utf-8"))
        report["claim_ids"] = ["C-1", "C-2"]
        self.report.write_text(json.dumps(report), encoding="utf-8")
        with self.assertRaisesRegex(editorial.EditorialError, "symbol label too long"):
            editorial.render(self.repo, "context", home=self.home)

    def test_relations_table_shows_short_labels_with_full_identity_in_title(self):
        # CGH-281 AC1: Origen/Destino cells show the box short labels while
        # the full symbol_id stays reachable in the title attribute.
        long_a, long_b = self._long_id_fixture(with_locations=True)
        queries = json.loads(self.queries.read_text(encoding="utf-8"))
        queries[0]["relation_ids"] = ["rel-1"]
        self.queries.write_text(json.dumps(queries), encoding="utf-8")
        claims = json.loads(self.claims.read_text(encoding="utf-8"))
        claims.append(
            {"claim_id": "R-1", "kind": "relation", "provenance": "OBSERVED_CODE",
             "from_symbol": long_a, "to_symbol": long_b,
             "relation_source": "graph_edge", "relation_id": "rel-1",
             "attributes": {"kind": "calls"}, "coverage": "complete",
             "plane": "static", "query_ids": ["Q-1"]})
        self.claims.write_text(json.dumps(claims), encoding="utf-8")
        report = json.loads(self.report.read_text(encoding="utf-8"))
        report["claim_ids"] = ["C-1", "C-2", "R-1"]
        self.report.write_text(json.dumps(report), encoding="utf-8")
        out = editorial.render(self.repo, "context", home=self.home)
        html = Path(out["html"]).read_text(encoding="utf-8")
        self.assertIn(f'<span title="{long_a}">v2/application/Main.kt · main</span>', html)
        self.assertIn(f'<span title="{long_b}">worker/process/WorkerMain.kt · main</span>', html)
        self.assertLess(len("v2/application/Main.kt · main"), len(long_a))

    def test_canvas_hugs_content_with_margin(self):
        # CGH-281 AC2 as amended by CGH-285: 2 nodes + 1 edge -> width ends
        # one margin past the widest drawn content. For this short title the
        # widest content is now the fixed meta hint extent
        # (56 + ceil(71 * 12 * 0.60) + 56 = 624), wider than the single rail
        # (472 + 56); without edges it stays at that same fitted header
        # extent instead of the old fixed 940px page.
        out = editorial.render(self.repo, "context", home=self.home)
        svg = Path(out["svg"]).read_text(encoding="utf-8")
        html = Path(out["html"]).read_text(encoding="utf-8")
        self.assertIn('viewBox="0 0 624 386"', svg)
        self.assertIn('width="624" height="386"', svg)
        self.assertIn("min-width:624px", html)
        self.assertNotIn("940", svg)
        report = json.loads(self.report.read_text(encoding="utf-8"))
        report["claim_ids"] = ["C-1", "C-2"]
        self.report.write_text(json.dumps(report), encoding="utf-8")
        out = editorial.render(self.repo, "context", home=self.home)
        svg = Path(out["svg"]).read_text(encoding="utf-8")
        self.assertIn('viewBox="0 0 624 386"', svg)

    def test_canvas_includes_title_wider_than_boxes(self):
        # CGH-285 AC1/AC3: the NextDraw serve-chain title (44 chars at the
        # 600 23px headline size) is wider than the fitted boxes canvas, so
        # the width must reserve its estimated extent plus the NODE_X margin
        # on both sides instead of clipping the last word.
        report = json.loads(self.report.read_text(encoding="utf-8"))
        report["label"] = "NextDraw serve: cadena main -> serve_forever"
        self.report.write_text(json.dumps(report), encoding="utf-8")
        out = editorial.render(self.repo, "context", home=self.home)
        svg = Path(out["svg"]).read_text(encoding="utf-8")
        self.assertIn("NextDraw serve: cadena main -&gt; serve_forever", svg)
        import math
        import re
        width = int(re.search(r'viewBox="0 0 (\d+) ', svg).group(1))
        title_extent = editorial.NODE_X + math.ceil(len(report["label"]) * 23 * 0.65) + editorial.NODE_X
        self.assertEqual(width, title_extent)
        self.assertGreater(width, 528)

    def test_canvas_hugs_small_view_without_fixed_page_width(self):
        # CGH-285 AC2: a short title keeps the fitted canvas (header extent
        # or boxes/rails, whichever is wider); the old fixed 940px page
        # does not return.
        out = editorial.render(self.repo, "context", home=self.home)
        svg = Path(out["svg"]).read_text(encoding="utf-8")
        import re
        width = int(re.search(r'viewBox="0 0 (\d+) ', svg).group(1))
        self.assertLess(width, 940)
        self.assertNotIn('width="940"', svg)

    def test_query_id_alone_does_not_prove_a_structural_edge(self):
        claims = json.loads(self.claims.read_text(encoding="utf-8"))
        claims[-1]["relation_id"] = "invented-edge"
        self.claims.write_text(json.dumps(claims), encoding="utf-8")
        with self.assertRaisesRegex(editorial.EditorialError, "edge not corroborated"):
            editorial.render(self.repo, "context", home=self.home)
        self.assertFalse((self.w / "lenses/c4/renders/context.editorial.svg").exists())

    def test_query_id_alone_does_not_prove_a_symbol(self):
        claims = json.loads(self.claims.read_text(encoding="utf-8"))
        claims[0]["symbol_id"] = "Invented::Symbol"
        self.claims.write_text(json.dumps(claims), encoding="utf-8")
        with self.assertRaisesRegex(editorial.EditorialError, "entity symbol not corroborated"):
            editorial.render(self.repo, "context", home=self.home)

    def test_reference_link_cannot_be_forged_into_graph_edge(self):
        claims = json.loads(self.claims.read_text(encoding="utf-8"))
        claims[-1]["relation_source"] = "reference_link"
        self.claims.write_text(json.dumps(claims), encoding="utf-8")
        with self.assertRaisesRegex(editorial.EditorialError, "reference_link"):
            editorial.render(self.repo, "context", home=self.home)

    def test_missing_query_blocks_render(self):
        self.queries.write_text("[]", encoding="utf-8")
        with self.assertRaisesRegex(editorial.EditorialError, "unsubstantiated"):
            editorial.render(self.repo, "context", home=self.home)

    def test_incomplete_edge_endpoint_blocks_render(self):
        claims = json.loads(self.claims.read_text(encoding="utf-8"))
        claims[-1]["to_symbol"] = "Missing"
        self.claims.write_text(json.dumps(claims), encoding="utf-8")
        queries = json.loads(self.queries.read_text(encoding="utf-8"))
        queries[0]["symbol_ids"].append("Missing")
        self.queries.write_text(json.dumps(queries), encoding="utf-8")
        with self.assertRaisesRegex(editorial.EditorialError, "endpoint"):
            editorial.render(self.repo, "context", home=self.home)

    def test_unsafe_editorial_html_not_indexed_or_served(self):
        target = self.w / "lenses/c4/renders/malicious.editorial.html"
        target.write_text("<script>alert(1)</script>", encoding="utf-8")
        with self.assertRaisesRegex(atlas.AtlasError, "contrato de seguridad"):
            atlas.build(self.repo, home=self.home)

    def test_unowned_output_not_overwritten(self):
        target = self.w / "lenses/c4/renders/context.editorial.svg"
        target.write_text("not ours", encoding="utf-8")
        with self.assertRaisesRegex(editorial.EditorialError, "non-editorial"):
            editorial.render(self.repo, "context", home=self.home)
        self.assertEqual(target.read_text(encoding="utf-8"), "not ours")

    def test_escape_hostile_symbol_and_title(self):
        claims = json.loads(self.claims.read_text(encoding="utf-8"))
        claims[0]["symbol_id"] = "Api<unsafe>"
        claims[-1]["from_symbol"] = "Api<unsafe>"
        self.claims.write_text(json.dumps(claims), encoding="utf-8")
        queries = json.loads(self.queries.read_text(encoding="utf-8"))
        queries[0]["symbol_ids"].append("Api<unsafe>")
        self.queries.write_text(json.dumps(queries), encoding="utf-8")
        html = Path(editorial.render(self.repo, "context", home=self.home)["html"]).read_text(encoding="utf-8")
        self.assertIn("Api&lt;unsafe&gt;", html)
        self.assertNotIn("<unsafe>", html)

    def test_custom_profile_applies_to_html_and_svg(self):
        folder = self.home / ".cognicode-diagrams/profiles"
        folder.mkdir(parents=True, exist_ok=True)
        folder.joinpath("dark.json").write_text(json.dumps({
            "paper": "#111827", "surface": "#1f2937", "ink": "#ffffff",
            "stroke": "#e5e7eb", "muted": "#cbd5e1", "connector": "#94a3b8"
        }), encoding="utf-8")
        out = editorial.render(self.repo, "context", home=self.home, profile="dark")
        self.assertEqual(out["profile"], "dark")
        self.assertIn("#111827", Path(out["html"]).read_text(encoding="utf-8"))
        self.assertIn("#1f2937", Path(out["svg"]).read_text(encoding="utf-8"))

    def test_unreadable_profile_fails_without_output(self):
        folder = self.home / ".cognicode-diagrams/profiles"
        folder.mkdir(parents=True, exist_ok=True)
        folder.joinpath("bad.json").write_text(json.dumps({
            "paper": "#ffffff", "surface": "#ffffff", "ink": "#ffffff",
            "stroke": "#ffffff", "muted": "#ffffff", "connector": "#ffffff"
        }), encoding="utf-8")
        with self.assertRaisesRegex(editorial.EditorialError, "contrast"):
            editorial.render(self.repo, "context", home=self.home, profile="bad")
        self.assertFalse((self.w / "lenses/c4/renders/context.editorial.html").exists())

    def test_check_only_preflight_does_not_write(self):
        readiness = editorial.inspect(self.repo, "context", home=self.home,
                                      pattern="traceability", focus="App::Api")
        self.assertEqual(readiness["status"], "EDITORIAL_INPUT_READY")
        self.assertEqual(readiness["source"], "cognicode-derived-ledger")
        self.assertFalse((self.w / "lenses/c4/renders/context.editorial.html").exists())

    def test_dependency_pattern_exposes_only_local_evidenced_counts(self):
        report = editorial.render(self.repo, "context", home=self.home,
                                  pattern="dependencies", focus="App::Api", link=True)
        svg = Path(report["svg"]).read_text(encoding="utf-8")
        self.assertIn("IN 0 / OUT 1 (vista)", svg)
        self.assertIn('data-in-degree="1"', svg)
        self.assertIn('data-focus="true"', svg)
        self.assertIn('class="node focal"', svg)
        data = json.loads(self.report.read_text(encoding="utf-8"))
        self.assertIn("lenses/c4/renders/context.editorial.html", data["assets"])
        self.assertIn("lenses/c4/renders/context.editorial.svg", data["assets"])
        self.assertFalse(editorial.render(self.repo, "context", home=self.home,
                                         pattern="dependencies", focus="App::Api",
                                         link=True)["atlas_linked"])

    def test_linked_view_recovers_deleted_managed_html_only(self):
        first = editorial.render(self.repo, "context", home=self.home, link=True)
        Path(first["html"]).unlink()
        readiness = editorial.inspect(self.repo, "context", home=self.home)
        self.assertEqual(readiness["status"], "EDITORIAL_INPUT_READY")
        recovered = editorial.render(self.repo, "context", home=self.home, link=True)
        self.assertTrue(Path(recovered["html"]).is_file())
        self.source.unlink()
        with self.assertRaisesRegex(editorial.EditorialError, "missing view asset"):
            editorial.render(self.repo, "context", home=self.home, link=True)

    def test_traceability_visibly_cites_claim_without_inventing_nodes(self):
        rendered = editorial.render(self.repo, "context", home=self.home,
                                    pattern="traceability")
        svg = Path(rendered["svg"]).read_text(encoding="utf-8")
        self.assertIn("claim C-1", svg)
        self.assertEqual(svg.count('data-kind="component"'), 2)
        self.assertEqual(svg.count('data-claim-id="R-1"'), 1)

    def test_unknown_focus_or_presentation_pattern_fails_closed(self):
        with self.assertRaisesRegex(editorial.EditorialError, "focus"):
            editorial.inspect(self.repo, "context", home=self.home,
                              focus="Invented::Code")
        with self.assertRaisesRegex(editorial.EditorialError, "pattern"):
            editorial.inspect(self.repo, "context", home=self.home, pattern="animation")
        self.assertFalse((self.w / "lenses/c4/renders/context.editorial.svg").exists())

    def test_derived_inputs_only_and_no_output_for_invalid_view(self):
        report = json.loads(self.report.read_text(encoding="utf-8"))
        report["assets"] = ["../../repo/README.md"]
        self.report.write_text(json.dumps(report), encoding="utf-8")
        with self.assertRaisesRegex(editorial.EditorialError, "invalid view asset"):
            editorial.render(self.repo, "context", home=self.home)
        self.assertFalse((self.w / "lenses/c4/renders/context.editorial.html").exists())


if __name__ == "__main__":
    unittest.main()
