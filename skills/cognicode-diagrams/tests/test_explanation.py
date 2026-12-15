"""Tests for the guided explanation page (CGH-286/288): generated from the
ledger and the derived views, with readings labelled as readings and C1
UNKNOWN unless the ledger corroborates external elements.
"""
import json
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL / "scripts"))
import explanation


class ExplanationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.ws = Path(self.tmp.name) / "ws"
        (self.ws / "evidence").mkdir(parents=True)
        (self.ws / "workspace.json").write_text(json.dumps(
            {"schema_version": 1,
             "repository": {"name": "ProyectoDemo", "path": "/code"},
             "workspace": str(self.ws)}), encoding="utf-8")
        self.out = self.ws / "navigation" / "explicacion.html"
        self.escribir_ledger()
        self.escribir_vista_containers()

    def tearDown(self):
        self.tmp.cleanup()

    # -- fixture -------------------------------------------------------------

    def escribir_ledger(self, claims=None):
        if claims is None:
            claims = [
                {"claim_id": "C-1", "kind": "entity", "symbol_id": "App::Api"},
                {"claim_id": "C-2", "kind": "entity", "symbol_id": "App::Store"},
                {"claim_id": "C-3", "kind": "entity", "symbol_id": "App::Worker"},
                {"claim_id": "R-1", "kind": "relation", "from_symbol": "App::Api",
                 "to_symbol": "App::Store", "attributes": {"kind": "calls"}},
                {"claim_id": "R-2", "kind": "relation", "from_symbol": "App::Api",
                 "to_symbol": "App::Worker", "attributes": {"kind": "calls"}},
            ]
        (self.ws / "evidence" / "claims.json").write_text(
            json.dumps({"schema_version": 2, "claims": claims}), encoding="utf-8")
        (self.ws / "evidence" / "queries.json").write_text(
            json.dumps({"schema_version": 2, "queries": []}), encoding="utf-8")

    def escribir_vista_containers(self, boundary_gaps=None, holes=None):
        views = self.ws / "lenses" / "c4" / "views"
        views.mkdir(parents=True, exist_ok=True)
        vista = {
            "schema_version": 1, "view": "containers", "question": "C2",
            "label": "Contenedores",
            "elements": [
                {"id": "App::Api", "kind": "container", "label": "App::Api",
                 "claim_ids": ["C-1"]},
                {"id": "App::Store", "kind": "container", "label": "App::Store",
                 "claim_ids": ["C-2"]},
                {"id": "App::Worker", "kind": "container", "label": "App::Worker",
                 "claim_ids": ["C-3"]},
            ],
            "relations": [],
            "boundary_gaps": boundary_gaps if boundary_gaps is not None else [
                {"id": "App::Store", "label": "App::Store", "claim_ids": ["C-2"]}],
            "holes": holes if holes is not None else [
                {"claim_id": "C-9", "reason": "la afirmacion no esta en el ledger"}],
            "counts": {"elements": 3, "relations": 0, "holes": 1},
            "status": "partial",
        }
        (views / "containers.json").write_text(
            json.dumps(vista, ensure_ascii=False), encoding="utf-8")

    def escribir_notas(self, notas):
        path = self.ws / "evidence" / "explanation-notes.json"
        path.write_text(json.dumps(notas, ensure_ascii=False), encoding="utf-8")
        return path

    def generar(self, **extra):
        return explanation.generate(self.ws, self.out, **extra)

    def pagina(self):
        return self.out.read_text(encoding="utf-8")

    # -- C1: UNKNOWN by default, candidates as readings ----------------------

    def test_sin_notas_el_c1_es_unknown_y_no_hay_candidatos(self):
        result = self.generar()
        self.assertEqual(result["status"], "EXPLANATION_GENERATED")
        page = self.pagina()
        self.assertIn("UNKNOWN: no hay actores ni sistemas externos demostrados", page)
        self.assertNotIn("Candidato (lectura", page)
        self.assertEqual(result["c1_candidates"], 0)

    def test_con_notas_los_candidatos_son_lecturas_no_corroboradas(self):
        self.escribir_notas({
            "c1_candidates": [
                "Operador que lanza el proceso y lee la configuracion",
                {"label": "Cliente del servidor local", "basis": "acepta conexiones"}],
        })
        self.generar()
        page = self.pagina()
        self.assertIn("Operador que lanza el proceso", page)
        self.assertIn("Cliente del servidor local", page)
        self.assertIn("NO están corroborados", page)
        self.assertIn("Lectura: Operador que lanza", page)
        # The formal C1 stays UNKNOWN: candidates never corroborate.
        self.assertIn("UNKNOWN: no hay actores ni sistemas externos demostrados", page)

    # -- containers: corroborated existence, reading roles -------------------

    def test_sin_notas_el_papel_es_guion_y_la_existencia_cita_claims(self):
        self.generar()
        page = self.pagina()
        self.assertIn("App::Api", page)
        self.assertIn("C-1", page)
        self.assertIn("<td>—</td>", page)

    def test_con_notas_el_papel_se_muestra_como_lectura(self):
        self.escribir_notas({"roles": {"App::Api": "recibe peticiones y delega"}})
        self.generar()
        page = self.pagina()
        self.assertIn("Lectura: recibe peticiones y delega", page)
        self.assertIn("Papel (lectura, no hecho corroborado)", page)

    # -- chains ----------------------------------------------------------------

    def test_sin_notas_las_cadenas_vienen_del_ledger_en_orden(self):
        self.generar()
        page = self.pagina()
        self.assertIn("App::Api calls App::Store", page)
        self.assertIn("R-1", page)
        self.assertLess(page.index("R-1"), page.index("R-2"))

    def test_con_notas_las_cadenas_usen_los_pasos_declarados(self):
        self.escribir_notas({"chains": [{"label": "Flujo principal", "steps": [
            {"from": "App::Worker", "to": "App::Store", "claim_id": "R-9"}]}]})
        self.generar()
        page = self.pagina()
        self.assertIn("Flujo principal", page)
        self.assertIn("App::Worker → App::Store", page)
        self.assertIn("R-9", page)
        self.assertNotIn("R-1", page.split("Flujo principal")[1].split("</table>")[0])

    # -- unknowns: holes and boundary gaps -------------------------------------

    def test_lo_no_sabido_reune_huecos_y_fronteras(self):
        self.generar()
        page = self.pagina()
        self.assertIn("Lo que no se sabe", page)
        self.assertIn("C-9", page)
        self.assertIn("App::Store", page)
        self.assertIn("Contenedores sin relaciones", page)

    def test_las_notas_declaran_desconocidos(self):
        self.escribir_notas({
            "unknown_boundaries": ["App::Worker sin frontera cosechada"],
            "unknowns": ["protocolo del almacen desconocido"]})
        self.generar()
        page = self.pagina()
        self.assertIn("App::Worker sin frontera cosechada", page)
        self.assertIn("protocolo del almacen desconocido", page)

    # -- escaping, language, self-containment ----------------------------------

    def test_una_etiqueta_hostil_se_escapa(self):
        hostile = "<script>alert(1)</script>"
        self.escribir_vista_containers(
            boundary_gaps=[{"id": "App::Store", "label": hostile,
                            "claim_ids": ["C-2"]}],
            holes=[])
        element = {"id": "App::Api", "kind": "container", "label": hostile,
                   "short_label": hostile, "claim_ids": ["C-1"]}
        views = self.ws / "lenses" / "c4" / "views" / "containers.json"
        vista = json.loads(views.read_text(encoding="utf-8"))
        vista["elements"][0] = element
        views.write_text(json.dumps(vista, ensure_ascii=False), encoding="utf-8")
        self.generar()
        page = self.pagina()
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", page)
        self.assertNotIn("<script>alert", page)

    def test_lang_en_traduce_la_interfaz(self):
        self.generar(lang="en")
        page = self.pagina()
        self.assertIn("Guided explanation page", page)
        self.assertIn("UNKNOWN: no external actors", page)
        self.assertNotIn("Página de explicación guiada", page)

    def test_la_pagina_es_autocontenida_y_traza_artefactos(self):
        self.generar()
        page = self.pagina()
        self.assertNotIn("<script", page)
        self.assertNotIn("http://", page)
        self.assertNotIn("https://", page)
        self.assertIn("ProyectoDemo", page)
        self.assertIn("evidence/claims.json", page)
        self.assertIn("lenses/c4/views/containers.json", page)

    def test_roles_como_objetos_se_muestran_como_lectura(self):
        symbol = "App::Api"
        self.escribir_notas({"roles": {symbol: {"name": "N", "claim_id": "C-1",
                                                "role": "Papel potente"}}})
        self.generar()
        self.assertIn("Papel potente", self.pagina())

    def test_pending_note_aparece_en_desconocidos(self):
        self.escribir_notas({"pending_note": {"text": "60.034 pendientes (Q-26)"}})
        self.generar()
        self.assertIn("60.034 pendientes (Q-26)", self.pagina())

    # -- project sections (PROYECTO) and diagrams (CGH-289) --------------------

    def test_project_sections_render_with_marker_and_citation(self):
        self.escribir_notas({"project_sections": [{
            "title": "Propósito",
            "source": {"file": "README.md", "section": "Modules"},
            "paragraphs": ["Una plataforma de ejemplo.",
                           "<script>alert(2)</script>"],
            "bullets": ["Nunca ejecuta en el controlador"]}]})
        result = self.generar()
        page = self.pagina()
        self.assertEqual(result["project_sections"], 1)
        self.assertIn("Lo que el proyecto declara", page)
        self.assertIn("PROYECTO", page)
        self.assertIn("Propósito", page)
        self.assertIn("Una plataforma de ejemplo.", page)
        self.assertIn("Nunca ejecuta en el controlador", page)
        self.assertIn("Fuente del proyecto: README.md §Modules", page)
        self.assertIn("&lt;script&gt;alert(2)&lt;/script&gt;", page)
        self.assertNotIn("<script>alert(2)", page)
        # After the lens guide, before the containers table.
        self.assertLess(page.index("Fuente del proyecto"),
                        page.index("Contenedores demostrados"))
        self.generar(lang="en")
        page_en = self.pagina()
        self.assertIn("What the project declares", page_en)
        self.assertIn(">PROJECT<", page_en)
        self.assertIn("Project source: README.md §Modules", page_en)

    def test_project_section_without_source_file_is_skipped(self):
        self.escribir_notas({"project_sections": [
            {"title": "Sin cita", "paragraphs": ["texto sin fuente"]},
            {"title": "Con cita", "source": {"file": "docs/guia.md"},
             "paragraphs": ["texto citado"]}]})
        result = self.generar()
        page = self.pagina()
        self.assertEqual(result["project_sections"], 1)
        self.assertNotIn("texto sin fuente", page)
        self.assertIn("texto citado", page)
        self.assertIn("Fuente del proyecto: docs/guia.md</small>", page)

    def test_diagrams_render_svg_and_strip_scripts(self):
        svg = ('<svg viewBox="0 0 10 10"><rect width="10" height="10"/>'
               '<script>alert(1)</script>'
               '<SCRIPT src="x.js"></SCRIPT></svg>')
        self.escribir_notas({"diagrams": [{"title": "Contexto C1", "svg": svg}]})
        result = self.generar()
        page = self.pagina()
        self.assertEqual(result["diagrams"], 1)
        self.assertIn("Contexto C1", page)
        self.assertIn('<svg viewBox="0 0 10 10">', page)
        self.assertNotIn("<script", page.lower())
        self.assertNotIn("alert(1)", page)

    def test_diagram_without_title_or_svg_is_ignored(self):
        self.escribir_notas({"diagrams": [
            {"svg": "<svg></svg>"},
            {"title": "Sin svg"},
            {"title": "Válido", "svg": "<svg><rect/></svg>"}]})
        result = self.generar()
        self.assertEqual(result["diagrams"], 1)
        self.assertIn("Válido", self.pagina())

    def test_sin_ledger_la_generacion_se_bloquea(self):
        (self.ws / "evidence" / "claims.json").unlink()
        code = explanation.main(["--workspace", str(self.ws),
                                 "--out", str(self.out)])
        self.assertEqual(code, 2)
        self.assertFalse(self.out.exists())


if __name__ == "__main__":
    unittest.main()
