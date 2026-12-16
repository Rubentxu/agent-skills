"""Contrato offline de la maqueta. La integración con WASM se prueba en publish."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import layout
sys.path.pop(0)
EXAMPLE = ROOT / "examples" / "presentacion.json"


class Entry(unittest.TestCase):
    def test_bad_input_never_emits_a_partial_scene(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "in.json"
            for data, error in [(b'{"slides":[],"slides":[]}', "repetido"),
                                (b' ' * (2**21 + 1), "2 MiB"),
                                (EXAMPLE.read_bytes(), ("--font-dir", "Pillow"))]:
                src.write_bytes(data)
                result = subprocess.run([sys.executable, "-I", "scripts/layout.py", src, "--font-dir", tmp],
                                        cwd=ROOT, text=True, capture_output=True, timeout=10)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, "")
                self.assertTrue(any(term in result.stderr for term in
                                    (error if isinstance(error, tuple) else (error,))), result.stderr)
                self.assertEqual(src.read_bytes(), data)


class Layout(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            cls.fonts = layout.load_fonts(None)
        except ValueError as exc:
            raise unittest.SkipTest(str(exc)) from exc

    def test_example_stability_and_bindings(self):
        spec = json.loads(EXAMPLE.read_text(encoding="utf-8"))
        deck = layout.compile_deck(spec)
        self.assertEqual(deck["warnings"], [])
        self.assertEqual(deck, layout.compile_deck(spec))
        spec["slides"].reverse()
        self.assertEqual(deck["slides"][::-1], layout.compile_deck(spec)["slides"])
        self.assertEqual(len(deck["slides"][1]["connections"]), 2)
        for slide in deck["slides"]:
            self.check_scene(slide)

    def check_scene(self, slide):
        elements = slide["scene"]["elements"]
        index = {e["id"]: e for e in elements}
        self.assertEqual(len(index), len(elements))
        frame = slide["id"] + "__frame"
        for key in (frame, slide["backgroundId"]):
            self.assertEqual([index[key][k] for k in ("x", "y", "width", "height")], [0, 0, 1600, 900])
        left, top, right, bottom = slide["body"]
        texts = set()
        for item in elements:
            if item["type"] == "frame":
                continue
            self.assertEqual(item["frameId"], frame)
            if item["type"] == "text":
                texts.add(item["id"])
                self.assertNotIn("\n", item["text"])
                self.assertNotIn("fontWeight", item)
                self.assertEqual((item["fontFamily"], item["textAlign"], item["verticalAlign"]), (9, "left", "top"))
                for font in self.fonts[:1 + (item["id"] in slide["bold"])]:
                    self.assertLessEqual(font.getlength(item["text"]) * item["fontSize"] / 200, item["width"])
            if item["id"] == slide["backgroundId"] or set(slide["omitGroups"]).intersection(item["groupIds"]):
                continue
            self.assertTrue(left <= item["x"] < item["x"] + item["width"] <= right)
            self.assertTrue(top <= item["y"] < item["y"] + item["height"] <= bottom)
        self.assertTrue(set(slide["bold"]) <= texts)
        for connection in slide["connections"]:
            self.assertNotIn(connection["id"], index)
            for field in ("sourceId", "targetId"):
                self.assertEqual(index[connection[field]]["type"], "rectangle")

    def test_dense_layout_breaks_and_margin(self):
        cards = [dict(id="s" + str(i), title="Acción", body="Año\nDía") for i in range(9)]
        spec = dict(id="flujo", kind="cards", title="Proceso", margin=140, background="white", cards=cards)
        slide = layout.compile_deck({"slides": [spec]})["slides"][0]
        self.check_scene(slide)
        items = slide["scene"]["elements"]
        self.assertEqual(items[0]["backgroundColor"], "#FFFFFF")
        self.assertEqual([e["x"] for e in items if e["id"] == "flujo__card-s0"], [140])
        self.assertEqual([e["text"] for e in items if "card-s0.body" in e["id"]], ["Año", "Día"])

    def test_errors_identify_the_field_and_space(self):
        base = dict(id="a", kind="cover", title="Prueba")
        one = dict(base, kind="cards", cards=[dict(id="x", title="Una"), dict(id="y", title="Dos")])
        for slides, diagnostic in [
            ([base, base], "repite el ID"),
            ([dict(base, margin=True)], "a.margin"),
            ([dict(base, extra=True)], "desconocidos"),
            ([dict(base, title="W" * 100)], r"a.title mide [\d.]+ px de ancho, disponibles"),
            ([dict(one, cards=[dict(id="x", title="A", body="B\n" * 12)])], "a.card-x.body requiere .*alto"),
            ([dict(one, connections=[["x", "y"], ["x", "y"]])], "repite la conexión"),
            ([dict(one, connections=[["x", "z"]])], r"a.connections\[0\]"),
            ([dict(one, cards=one["cards"] * 2)], "repite el ID x"),
            ([dict(base, kind="table", headers=["A", "B"], rows=[["x"]])], "a.rows-0")
        ]:
            with self.subTest(diagnostic=diagnostic), self.assertRaisesRegex(ValueError, diagnostic):
                layout.compile_deck({"slides": slides})
