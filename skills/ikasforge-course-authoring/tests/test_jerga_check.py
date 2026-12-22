"""Pruebas de la comprobación «jerga no presentada» (IKF-404), sin red."""
from __future__ import annotations

import importlib.util
import json
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "jerga_check.py"
spec = importlib.util.spec_from_file_location("jerga_check", SCRIPT)
jerga = importlib.util.module_from_spec(spec)
spec.loader.exec_module(jerga)

FIXTURE = (
    Path(__file__).resolve().parents[1]
    / "examples" / "glosario-fixture-ikf404.json"
)

GLOSARIO = [
    {"termino": "SSE", "alias": ["Server-Sent Events"]},
    {"termino": "API", "alias": ["interfaz de programación"]},
    {"termino": "JWT", "alias": []},
    {"termino": "CLI", "alias": ["Command Line Interface"]},
]


def pieza(segmentos, prerrequisitos=(), capitulo="Lección X", glosario=GLOSARIO):
    return {
        "titulo": "pieza de prueba",
        "glosario": glosario,
        "lecciones": [{
            "capitulo": capitulo,
            "prerrequisitos": list(prerrequisitos),
            "segmentos": [
                {"id": i, "texto": t, "codigo_literal": c}
                for i, t, c in segmentos
            ],
        }],
    }


def estados(informe, indice=0):
    return {t["termino"]: t for t in informe["lecciones"][indice]["terminos"]}


class JergaNoPresentadaTests(unittest.TestCase):
    def test_aviso_con_campos_y_definicion_posterior_no_lo_retira(self):
        informe = jerga.analizar_pieza(pieza([
            ("S1", "La pieza usa SSE para empujar eventos.", ""),
            ("S2", "Definimos SSE: son los Server-Sent Events del servidor.", ""),
        ]))
        self.assertEqual(len(informe["avisos"]), 1)
        aviso = informe["avisos"][0]
        self.assertEqual(aviso["termino"], "SSE")
        self.assertEqual(aviso["capitulo"], "Lección X")
        self.assertEqual(aviso["segmento"], "S1")
        self.assertIn("antes de su primera mención", aviso["sugerencia"])
        sse = estados(informe)["SSE"]
        self.assertEqual(sse["estado"], "SIN_DEFINIR")
        self.assertEqual(sse["definicion_posterior"], "S2")

    def test_definicion_anterior_no_avisa(self):
        informe = jerga.analizar_pieza(pieza([
            ("S1", "La API es la interfaz de programación del servidor.", ""),
            ("S2", "Cada llamada a la API devuelve el estado.", ""),
        ]))
        self.assertEqual(informe["avisos"], [])
        self.assertEqual(estados(informe)["API"]["estado"], "DEFINIDO_EN_PIEZA")

    def test_prerrequisito_declarado_no_avisa_y_es_asumido(self):
        informe = jerga.analizar_pieza(
            pieza([("S1", "El JWT caduca y la lección lo da por declarado.", "")],
                  prerrequisitos=["JWT"]))
        self.assertEqual(informe["avisos"], [])
        self.assertEqual(estados(informe)["JWT"]["estado"], "ASUMIDO")

    def test_coincidencia_en_codigo_literal_no_avisa(self):
        informe = jerga.analizar_pieza(pieza([
            ("S1", "El cliente abre la conexión y espera.",
             "const s = new SSE('x'); // Server-Sent Events"),
        ]))
        self.assertEqual(informe["avisos"], [])
        self.assertIn("SSE", informe["lecciones"][0]["sin_mencion_en_prosa"])

    def test_misma_frase_ejemplo_fijado_no_avisa(self):
        informe = jerga.analizar_pieza(pieza([
            ("S1", "Todo se maneja desde la CLI (Command Line Interface, "
                   "la interfaz de línea de comandos), es decir, desde la terminal.", ""),
        ]))
        self.assertEqual(informe["avisos"], [])
        self.assertEqual(estados(informe)["CLI"]["estado"], "DEFINIDO_EN_PIEZA")

    def test_siguiente_leccion_arranca_sin_supuestos(self):
        informe = jerga.analizar_pieza({
            "titulo": "dos lecciones",
            "glosario": GLOSARIO,
            "lecciones": [
                {"capitulo": "Lección 1", "prerrequisitos": [], "segmentos": [
                    {"id": "A1", "texto": "La API es la interfaz de programación.", "codigo_literal": ""}]},
                {"capitulo": "Lección 2", "prerrequisitos": [], "segmentos": [
                    {"id": "B1", "texto": "El cliente abre la API.", "codigo_literal": ""}]},
            ],
        })
        self.assertEqual([a["termino"] for a in informe["avisos"]], ["API"])
        self.assertEqual(informe["avisos"][0]["segmento"], "B1")

    def test_alias_definido_cubre_la_sigla(self):
        informe = jerga.analizar_pieza(pieza([
            ("S1", "Server-Sent Events es el canal de eventos del servidor.", ""),
            ("S2", "El SSE llega sin sondeo.", ""),
        ]))
        self.assertEqual(informe["avisos"], [])
        self.assertEqual(estados(informe)["SSE"]["estado"], "DEFINIDO_EN_PIEZA")

    def test_fixture_ikf404(self):
        informe = jerga.analizar_pieza(json.loads(FIXTURE.read_text(encoding="utf-8")))
        self.assertEqual(
            [(a["termino"], a["segmento"]) for a in informe["avisos"]],
            [("SSE", "L1-S1"), ("API", "L2-S1"), ("CLI", "L2-S2")],
        )
        l1 = estados(informe, 0)
        self.assertEqual(l1["SSE"]["estado"], "SIN_DEFINIR")
        self.assertEqual(l1["SSE"]["definicion_posterior"], "L1-S3")
        self.assertEqual(l1["API"]["estado"], "DEFINIDO_EN_PIEZA")
        self.assertEqual(l1["CLI"]["estado"], "DEFINIDO_EN_PIEZA")
        self.assertEqual(l1["JWT"]["estado"], "ASUMIDO")
        self.assertIn("WS", informe["lecciones"][0]["sin_mencion_en_prosa"])


if __name__ == "__main__":
    unittest.main()
