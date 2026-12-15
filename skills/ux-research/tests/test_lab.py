"""Client tests. UX_LAB_TESTS=1 adds real loopback sockets with simulated predictions."""
from functools import partial
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from test_adapters import dexter_stub, serving
from journey import summarize
import ux_browser
import ux_lab
import ux_ollama


def job(name="demo"):
    return ux_lab.task_config(json.loads((ROOT / "examples" / f"lab-{name}.json").read_text()))


def report():
    return dict(source="fixture", assisted=True)


class Controller(unittest.TestCase):
    def test_explicit_goal_without_oracle(self):
        self.assertIsNone(job("nextdraw")["expect"])
        self.assertTrue(ux_lab.task_config(dict(job(), assisted=True))["assisted"])
        for bad in (dict(job(), url="https://example.org"), dict(job(), assisted=1),
                    dict(job(), expect={"pixel": [1280, 0], "rgb": [1, 0, 0]}),
                    dict(job(), task=""), dict(task="missing condition")):
            with self.assertRaises(ValueError):
                ux_lab.task_config(bad)

    def test_closed_action_set_per_executor(self):
        _, dexter = ux_ollama.instructions("dexter")
        _, vision = ux_ollama.instructions("vision")
        click = dict(action="click", value="", x=500, y=250, to_x=0, to_y=0, dy=0)
        self.assertEqual(ux_ollama.decode(click, vision), dict(action="click", x=640, y=200))
        for bad, schema in [(dict(click, x=1001), vision), (click, dexter),
                            (dict(action="gesture", value=""), dexter),
                            (dict(action="key", value="Alt+F4"), dexter),
                            (dict(action="open", value="anything"), dexter),
                            (dict(action="stop", value="", extra=True), dexter)]:
            with self.assertRaises(ValueError):
                ux_ollama.decode(bad, schema)

    def test_model_stop_and_complete_are_not_verdicts(self):
        page = Mock(url="about:blank")
        page.screenshot.return_value = b"unchanged"
        stop = Mock(return_value={"action": "stop"})
        with tempfile.TemporaryDirectory() as tmp, patch.object(ux_lab, "matches") as check:
            out = Path(tmp)
            def run(planner, task=None, steps=8):
                return ux_lab.journey(page, task or job(), "dexter", out, steps=steps,
                                      planner=planner, report=report())
            check.return_value = True
            self.assertEqual(run(stop)["status"], "INCONCLUSIVE")
            stop.assert_not_called()
            check.return_value = False
            self.assertEqual(run(stop)["status"], "UNMET")
            self.assertEqual(run(stop, job("nextdraw"))["status"], "UNVERIFIED")
            with patch.object(ux_lab.ux_dexter, "gesture", return_value=dict(action="gesture", signal="complete")):
                cmd = Mock(return_value=dict(action="gesture", goal="Click Move"))
                self.assertEqual(run(cmd, steps=1)["reason"], "step_limit")
                self.assertEqual(run(cmd)["reason"], "unchanged_3")
            self.assertEqual(run(Mock(return_value=dict(action="click", x=123, y=77)))["status"], "ERROR")
            page.mouse.click.assert_not_called()
            page.url = "http://127.0.0.1:8080/"
            self.assertEqual(run(stop)["status"], "ERROR")

    def test_redacted_trace_and_no_silent_fallback(self):
        page = Mock(url="about:blank")
        page.screenshot.return_value = b"pixels"
        planner = Mock(side_effect=[dict(action="type", text="private-value"), RuntimeError("private-error")])
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            result = ux_lab.journey(page, job("nextdraw"), "vision", out, planner=planner, report=report())
            self.assertEqual(result["status"], "ERROR")
            page.keyboard.insert_text.assert_called_once_with("private-value")
            for p in out.glob("*.json"):
                self.assertNotIn("private-", p.read_text())
            trace = summarize(json.loads((out / "trace.json").read_text()))
            self.assertEqual((trace["source"], trace["actions"]), ("fixture", 1))

    def test_existing_output_rejected_before_launch(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(ux_lab.web, "chromium") as launch:
            args = ["ux_lab.py", "vision", "--model", "test", "--job", "-", "--demo", "--out", tmp]
            with patch.object(sys, "argv", args), patch("sys.stdout", new=io.StringIO()):
                self.assertEqual(ux_lab.main(), 2)
            launch.assert_not_called()


class LocalPlanner(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        self.server.requests.append((self.path, json.loads(self.rfile.read(int(self.headers["Content-Length"])))))
        cmd = self.server.commands.pop(0)
        body = json.dumps(dict(done=True, message=dict(content=json.dumps(cmd)))).encode()
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


@unittest.skipUnless(os.environ.get("UX_LAB_TESTS") == "1", "opt-in planner and protocol")
class Protocol(unittest.TestCase):
    def test_planner_keyboard_and_dexter_on_one_page(self):
        from websockets.sync.server import serve
        from PIL import Image

        frames = []
        with tempfile.TemporaryDirectory() as tmp, ThreadingHTTPServer(("127.0.0.1", 0), LocalPlanner) as http, \
                serve(dexter_stub(frames), "127.0.0.1", 0) as dex, serving(http), serving(dex):
            http.requests = []
            http.commands = [dict(action="type", value="synthetic-input"),
                             dict(action="gesture", value="Click Mover círculo.")]
            planner = partial(ux_ollama.plan, model="test", port=http.server_port)
            port = dex.socket.getsockname()[1]
            self.assertEqual(ux_lab.ux_dexter.probe(port)["status"], "NEGOTIATED")

            def perform(page):
                return ux_lab.journey(page, job(), "dexter", Path(tmp), planner=planner,
                                      dexter_port=port, report=report())

            if os.environ.get("UX_BROWSER_TESTS") == "1":
                with ux_browser.chromium(os.environ.get("UX_CHROMIUM")) as browser, \
                        ux_browser.surface(browser, None) as page:
                    result = perform(page)
            else:
                page = Mock(url="about:blank")
                def screenshot(type, **kwargs):
                    buf = io.BytesIO()
                    img = Image.new("RGB", (1280, 800), "white")
                    if page.mouse.up.called:
                        img.putpixel((648, 380), (0, 121, 99))
                    img.save(buf, type)
                    return buf.getvalue()
                page.screenshot.side_effect = screenshot
                result = perform(page)
                page.keyboard.insert_text.assert_called_once_with("synthetic-input")
                page.mouse.move.assert_any_call(168, 180)

            self.assertEqual(result["status"], "MATCHED", result)
            self.assertEqual(frames[0], "Click Mover círculo.")
            self.assertEqual(len(http.requests), 2)
            self.assertEqual(len(list(Path(tmp).glob("*.png"))), 3)
            for path, data in http.requests:
                self.assertEqual(path, "/api/chat")
                content = data["messages"][1]["content"]
                self.assertNotIn("648", content)
                self.assertNotIn("expect", content)
                self.assertNotIn("synthetic-input", content)
                self.assertTrue(data["messages"][1]["images"][0].startswith("iVBOR"))


@unittest.skipUnless(os.environ.get("UX_BROWSER_TESTS") == "1", "opt-in Chromium integration")
class CombinedDemo(unittest.TestCase):
    def test_code_and_pointer_share_one_page(self):
        with tempfile.TemporaryDirectory() as temp, ux_browser.chromium(os.getenv("UX_CHROMIUM")) as browser, \
                ux_browser.surface(browser, None) as page:
            field = page.get_by_label("Código de prueba").bounding_box()
            planner = Mock(side_effect=[
                dict(action="click", x=int(field["x"]) + 10, y=int(field["y"]) + 10),
                dict(action="type", text="UX"), dict(action="click", x=168, y=180)])
            result = ux_lab.journey(page, job("combined"), "vision", Path(temp), planner=planner, report=report())
            self.assertEqual(result["status"], "MATCHED", result)
            self.assertEqual(len(result["events"]), 3)


@unittest.skipUnless(os.environ.get("UX_LAB_TESTS") == "1", "opt-in image check")
class CanvasCheck(unittest.TestCase):
    def test_reversible_region_and_independent_reload(self):
        from PIL import Image, ImageDraw
        import ux_proof

        def png(draw):
            out = io.BytesIO()
            image = Image.new("RGB", (1280, 800), "white")
            if draw:
                ImageDraw.Draw(image).rectangle((510, 330, 770, 470), outline="navy", width=3)
            image.save(out, format="PNG")
            return out.getvalue()

        page = Mock()
        initial, drawn = png(False), png(True)
        with tempfile.TemporaryDirectory() as temp:
            page.screenshot.side_effect = [initial, drawn, initial, drawn, initial]
            result = ux_proof.check(page, Path(temp))
            self.assertEqual(result["status"], "MATCHED")
            self.assertGreater(result["reload_delta"], 0)
            page.screenshot.side_effect = [initial, drawn, drawn, drawn, drawn]
            self.assertEqual(ux_proof.check(page, Path(temp))["status"], "INCONCLUSIVE")
