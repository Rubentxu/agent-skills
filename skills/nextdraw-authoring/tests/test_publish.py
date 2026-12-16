"""Publicación de marcos editables. Todas las salidas van a directorios temporales."""
import json
import os
from pathlib import Path
import shutil
import tempfile
import unittest
import xml.etree.ElementTree as ET

from test_nextdraw import ROOT, invoke, route, router


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(path, data):
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


def scene(align="right"):
    return dict(type="excalidraw", version=2, appState=dict(viewBackgroundColor="#010203"), elements=[
        dict(id="texto", type="text", frameId="f", x=0, y=30, width=130, height=30, seed=2,
             fontFamily=9, fontSize=24, textAlign=align, lineHeight=1.25, strokeColor="#ffffff", text="Hola"),
        dict(id="f", type="frame", x=0, y=0, width=300, height=180, name="Marco", seed=1)
    ])


class Navigation(unittest.TestCase):
    def test_components_and_publish_require_capabilities_and_preserve_host(self):
        caps = [*router.WASM, "wasm.exportSvg", "wasm.reviewGeometry", "client.pen"]
        self.assertEqual(route("deck", layout="components", available=caps)["decision"], "plan-layout")
        self.assertEqual(route("deck", layout="components", available=[])["decision"], "draft-only")
        self.assertEqual(route("deck", target="file", layout="components", available=caps)["decision"],
                         "inspect-original")
        self.assertEqual(route("deck", target="live", layout="components", available=caps)["decision"],
                         "missing-live-operation")
        self.assertEqual(route("export", target="file", available=caps)["decision"], "inspect-frames")
        with self.assertRaises(ValueError):
            route("diagram", layout="components", available=[])

    def test_reject_incompatible_options_before_opening_runtime(self):
        invoke("publish", "a.json", "--dest", "new", "--regions", "b.json", ok=False)
        invoke("extract", "a.nextdraw", "--out", "b.nextdraw", ok=False)
        invoke("scene", "a.nextdraw", "--pdf", ok=False)
        invoke("publish", "a.nextdraw", "--dest", "new", "--out", "b.nextdraw", ok=False)


@unittest.skipUnless(os.environ.get("NEXTDRAW_DIR"), "Requiere el motor NextDraw")
class Publish(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def test_extract_and_native_publish(self):
        source = ROOT / "examples/relato.nextdraw"
        original = source.read_bytes()
        dest = self.root / "solo.nextdraw"
        doc = invoke("extract", source, "--frame", "periodo", "--out", dest)
        self.assertTrue(doc["reopened"])
        items = read(dest)["elements"]
        self.assertTrue(all(e["id"] == "periodo" or e["frameId"] == "periodo" for e in items))
        frame = next(e for e in items if e["id"] == "periodo")
        self.assertEqual((frame["x"], frame["y"]), (0, 0))
        batch = self.root / "lote"
        invoke("publish", source, "--dest", batch)
        self.assertEqual(read(batch/"slides/02.nextdraw"), read(dest))
        self.assertEqual(original, source.read_bytes())

    def test_preserve_dark_paper_and_correct_free_line_once_in_view_only(self):
        for align, x in [("left", 0), ("center", 65), ("right", 130)]:
            out = self.root/align
            src = write(self.root/"sample.nextdraw", scene(align))
            result = invoke("publish", src, "--dest", out)
            view = ET.parse(out/"slides/01.svg").getroot()
            self.assertEqual(view[0].get("fill"), "#010203")
            self.assertEqual(read(out/"deck.nextdraw")["elements"][0]["textAlign"], align)
            if "0.21.0" in result["build"]:
                text = next(e for e in view if e.get("data-id") == "texto")
                self.assertEqual(float(text.get("x")), x)
                self.assertAlmostEqual(float(text.get("y")), 52.08)

    def test_new_output_only_and_no_incomplete_bundle(self):
        src = write(self.root/"sample.nextdraw", scene())
        out = self.root/"lote"
        for settings in [dict(body=[0, 0, 32, 32]), dict(bold=["ausente"]), dict(ommitGroups=["g"]),
                         dict(body=None), dict(unexpected=True)]:
            config = write(self.root/"regions.json", {"f": settings})
            invoke("publish", src, "--dest", out, "--regions", config, ok=False)
            self.assertFalse(out.exists())
        out.mkdir()
        original = write(out/"personal.json", {"keep": True})
        invoke("publish", src, "--dest", out, ok=False)
        self.assertEqual(read(original), {"keep": True})

    def test_background_on_top_is_not_filtered(self):
        src = scene()
        src["elements"].append(dict(id="top", type="rectangle", x=0, y=0, width=300, height=180,
                                    frameId="f", seed=3))
        result = invoke("publish", write(self.root/"sample.nextdraw", src), "--dest", self.root/"salida",
                        "--regions", write(self.root/"regions.json", {"f": {"backgroundId": "top"}}), ok=False)
        self.assertIn("detrás", result["error"])

    def test_layout_figures_and_republish_from_editable(self):
        out = self.root/"uno"
        result = invoke("publish", "examples/presentacion.json", "--dest", out)
        self.assertEqual((result["frames"], result["figures"], result["arrows"]), (4, 3, 2))
        self.assertFalse((out/"figures/01.nextdraw").exists())
        figure = read(out/"figures/02.nextdraw")["elements"]
        self.assertFalse(any("heading" in group for e in figure for group in e["groupIds"]))
        edges = [e for e in figure if e["type"] == "arrow"]
        self.assertEqual(len(edges), 2)
        self.assertTrue(all(e[key]["mode"] == "orbit" for e in edges for key in ["startBinding", "endBinding"]))
        second = self.root/"dos"
        invoke("publish", out/"deck.nextdraw", "--regions", out/"regions.json", "--dest", second)
        self.assertEqual(read(out/"deck.nextdraw"), read(second/"deck.nextdraw"))
        for path in out.glob("*/*.svg"):
            self.assertEqual(path.read_bytes(), (second/path.relative_to(out)).read_bytes())
        self.assertIn('font-weight="700"', (out/"slides/02.svg").read_text())

    @unittest.skipUnless(all(shutil.which(x) for x in ["inkscape", "pdfunite", "fc-list", "fc-match"]),
                         "Requiere Inkscape, Fontconfig y pdfunite")
    def test_reuse_by_frame_rechecks_view_bytes_renderer_and_fonts(self):
        src = self.root/"input.nextdraw"
        a, b = scene(), scene()
        for e in b["elements"]:
            e["id"] += "2"
            e["x"] += 400
            if "frameId" in e:
                e["frameId"] += "2"
        a["elements"] += b["elements"]
        out = self.root/"primera"
        invoke("publish", write(src, a), "--dest", out, "--png", "--pdf")
        a["elements"][0]["text"] = "Adiós"
        (out/"slides/02.png").write_bytes(b"bad")
        again = self.root/"segunda"
        result = invoke("publish", write(src, a), "--dest", again, "--previous", out, "--png", "--pdf")
        self.assertEqual(result["reused"], 1)
        self.assertEqual(read(again/"manifest.json")["slides"][1]["slides"]["reused"], ["pdf"])
        self.assertTrue((again/"presentation.pdf").read_bytes().startswith(b"%PDF-"))
        self.assertEqual((again/"slides/02.png").read_bytes()[:4], b"\x89PNG")
        prior = read(again/"manifest.json")
        for field in ("renderer", "fontSignature"):
            write(again/"manifest.json", {**prior, field: "otra"})
            result = invoke("publish", src, "--dest", self.root/field, "--previous", again, "--png")
            self.assertEqual(result["reused"], 0)
