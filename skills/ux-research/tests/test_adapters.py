"""Fast contracts. UX_BROWSER_TESTS=1 adds local Chromium and loopback fixtures."""
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from threading import Thread
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import adapters
import ux_browser
import ux_compare
import ux_dexter
import ux_holo

EXAMPLE = ROOT / "examples/compare.json"


def cli(*args, stdin="", code=0):
    command = [sys.executable, "-B", str(ROOT / "scripts/adapters.py"), *args]
    if os.environ.get("UX_CHROMIUM"):
        command.extend(["--chromium", os.environ["UX_CHROMIUM"]])
    res = subprocess.run(command, input=stdin, text=True, capture_output=True, timeout=40)
    if res.returncode != code:
        raise AssertionError((res.returncode, res.stderr, res.stdout))
    return [json.loads(line) for line in res.stdout.splitlines()]


class Contracts(unittest.TestCase):
    def test_explicit_target_and_action_validation(self):
        self.assertEqual(ux_browser.local_origin("http://127.0.0.1:8000/x"), "http://127.0.0.1:8000")
        for url in ("file:///demo.html", "https://example.com", "http://127.0.0.1:0/",
                    "http://127.0.0.1:8000@elsewhere", "http://127.0.0.1:90000/"):
            with self.assertRaises(ValueError):
                ux_browser.local_origin(url)
        for action in ({"action": "click", "x": True, "y": 2}, {"action": "click", "x": 1280, "y": 3},
                       {"action": "key", "key": "Alt+F4"}, {"action": "wait", "ms": 3001},
                       {"action": "type", "text": "a\nb"}, {"action": "stop", "script": "..."}):
            with self.assertRaises(ValueError):
                ux_browser.validate(action)

    def test_drag_releases_on_error(self):
        page = Mock()
        page.mouse.move.side_effect = [None, RuntimeError()]
        with self.assertRaises(RuntimeError):
            ux_browser.perform(page, dict(action="drag", x=1, y=2, to_x=3, to_y=4))
        page.mouse.up.assert_called_once()

    def test_holo_coordinates_and_empty_proposal(self):
        self.assertEqual(ux_holo.pixels(dict(action="drag", x=500, y=500, to_x=1000, to_y=1000)),
                         dict(action="drag", x=640, y=400, to_x=1279, to_y=799))
        with self.assertRaises(ValueError):
            ux_holo.pixels(dict(action="click", x=1001, y=0))
        choice = dict(finish_reason="length", message=dict(content="{}"))
        with patch.object(ux_holo, "request", return_value={"choices": [choice]}):
            with self.assertRaises(ValueError):
                ux_holo.propose(8000, "model", "goal", b"png", [])

    def test_dexter_rejects_stale_session(self):
        with self.assertRaises(ValueError):
            ux_dexter.exchange(Mock(), Mock(), Mock(return_value=Mock(session_id="previous")),
                               Mock(session_id="current", request=True))

    def test_reject_invalid_scenario_before_launch(self):
        data = json.loads(EXAMPLE.read_text())
        ux_compare.scenario(data)
        data["steps"][0]["expect"]["rgb"] = [True, 1, 2]
        with self.assertRaises(ValueError):
            ux_compare.scenario(data)
        self.assertEqual(cli("compare", "--scenario", EXAMPLE, "--demo", "--rounds", "0",
                             code=2)[0]["status"], "ERROR")

    def test_model_claim_does_not_match_and_preexisting_is_inconclusive(self):
        steps = ux_compare.scenario(json.loads(EXAMPLE.read_text()))
        for observed, status in (([False, False], "UNMET"), ([True], "INCONCLUSIVE")):
            item = {}
            with patch.object(ux_compare, "capture", return_value=(b"png", {})), \
                    patch.object(ux_compare, "matches", side_effect=observed), \
                    patch.object(ux_compare, "run_action", return_value={"action": "stop"}):
                ux_compare.run_steps(Mock(), Mock(rounds=1), "holo", "model", steps, item, None)
            self.assertEqual(item["status"], status)
            self.assertEqual(item["checks_met"], 0)

    def test_absence_does_not_call_fallback_or_expose_raw_detail(self):
        args = Mock(rounds=1, url=None, settle_ms=0)
        data = json.loads(EXAMPLE.read_text())
        probe = Mock(side_effect=RuntimeError("private text"))
        with patch.object(ux_compare, "surface") as surface:
            out = ux_compare.compare(Mock(), args, [("dexter", "model")], data, probe, adapters.reason)
        surface.assert_not_called()
        self.assertEqual(out["results"][0]["status"], "NOT_RUN")
        self.assertEqual(out["results"][0]["reason"], "RuntimeError")

    def test_probe_without_models_does_not_contact_services(self):
        with patch.object(adapters, "chromium", side_effect=ModuleNotFoundError(name="playwright")), \
                patch.object(ux_holo, "probe") as holo, patch.object(ux_dexter, "probe") as dexter:
            out = adapters.inspect_installation(Mock(), [("playwright", None)])
        self.assertEqual(out["browser"]["reason"], "missing:playwright")
        holo.assert_not_called()
        dexter.assert_not_called()


class LocalHolo(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, body):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(json.dumps(body).encode())

    def do_GET(self):
        self.reply({"data": [{"id": ux_holo.MODEL}]})

    def do_POST(self):
        data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.server.requests.append((self.path, data))
        action = {"next": {"action": "click", "x": 131, "y": 225}}
        choice = dict(finish_reason="stop", message=dict(content=json.dumps(action)))
        self.reply({"choices": [choice]})


@contextmanager
def serving(server):
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield server
    finally:
        server.shutdown()
        thread.join(timeout=3)


@unittest.skipUnless(os.environ.get("UX_BROWSER_TESTS") == "1", "opt-in Chromium integration")
class Browser(unittest.TestCase):
    def test_live_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "evidence"
            cmd = ["live", "--demo", "--out", path]
            events = cli(*cmd, stdin='{"action":"click","x":168,"y":180}\n{"action":"stop"}\n')
            self.assertNotEqual(events[0]["sha256"], events[1]["sha256"])
            self.assertEqual(events[-1]["verdict"], "UNVERIFIED")
            self.assertEqual(len(list(path.glob("*.png"))), 2)
            self.assertEqual(cli(*cmd, code=2)[0]["reason"], "FileExistsError")

    def test_local_app_and_text_check(self):
        class LocalApp(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def do_GET(self):
                self.send_response(200)
                self.send_header("Content-Type", "text/html;charset=utf-8")
                self.end_headers()
                self.wfile.write((ROOT / "examples/demo.html").read_bytes())

        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "scenario.json"
            data = json.loads(EXAMPLE.read_text())
            data["steps"][0]["expect"] = {"text": "En destino"}
            path.write_text(json.dumps(data))
            with ThreadingHTTPServer(("127.0.0.1", 0), LocalApp) as http, serving(http):
                url = f"http://127.0.0.1:{http.server_port}/"
                out, = cli("compare", "--url", url, "--scenario", path)
            self.assertEqual(out["results"][0]["status"], "MATCHED")
            self.assertNotIn(url, json.dumps(out))

    def test_holo_with_real_http_and_chromium(self):
        with ThreadingHTTPServer(("127.0.0.1", 0), LocalHolo) as http, serving(http):
            http.requests = []
            report, = cli("compare", "--demo", "--scenario", EXAMPLE, "--providers",
                          "playwright", "holo", "--holo-port", str(http.server_port),
                          "--holo-model", ux_holo.MODEL, "--holo-model", "absent", code=1)
        first, second, missing = report["results"]
        self.assertEqual([x["status"] for x in (first, second, missing)],
                         ["MATCHED", "MATCHED", "NOT_RUN"])
        self.assertEqual(first["initial"], second["initial"])
        (path, data), = http.requests
        self.assertEqual(path, "/v1/chat/completions")
        self.assertNotIn("reference", json.dumps(data["messages"]))
        self.assertNotIn("expect", json.dumps(data["messages"]))
        self.assertTrue(data["messages"][1]["content"][1]["image_url"]["url"].startswith("data:image/png"))
        self.assertEqual(data["response_format"]["type"], "json_schema")


def dexter_stub(frames):
    """Reply with a fixed click. Exercise the official codec, never download weights."""
    import vla_protocol as v

    def handler(ws):
        def send(message):
            ws.send(v.encode(message))

        for raw in ws:
            msg = v.decode(raw)
            kind = v.MessageType
            if isinstance(msg, v.ConfigMessage):
                send(v.ServerConfigMessage(30, v.ImageSchedule(3, 1, 1, True),
                                           v.PlayNumbers(.5, 0, .5, 1),
                                           v.CombineRule(v.CombineRuleName.PLAY_STEPS, {}),
                                           model=ux_dexter.MODEL))
            elif isinstance(msg, v.ViewMessage):
                send(v.ViewSetMessage(msg.wanted))
            elif isinstance(msg, v.WarmupMessage):
                send(v.SignalMessage(kind.WARMUP_DONE))
            elif isinstance(msg, v.SessionMessage):
                reply = kind.SESSION_READY if msg.type == kind.SESSION_BEGIN else kind.SESSION_ENDED
                send(v.SessionMessage(reply, msg.session_id))
            elif isinstance(msg, v.InstructionMessage):
                frames.append(msg.text)
            elif isinstance(msg, v.ObsMessage):
                frames.append((msg.frame_id, msg.state[2], msg.jpeg[:2]))
                if msg.request:
                    rows = tuple((168 / 1280, 180 / 800, down, 0., 0.) for down in (0., 1., 0.))
                    send(v.ActionsMessage(msg.session_id, rows, 1, 0, 1., v.StepStatus.COMPLETE))
                send(v.ObsAckMessage(msg.session_id, msg.frame_id))

    return handler


@unittest.skipUnless(os.environ.get("UX_DEXTER_TESTS") == "1", "opt-in Dexter protocol")
class Dexter(unittest.TestCase):
    def test_wire_and_chromium(self):
        from websockets.sync.server import serve
        frames = []

        with serve(dexter_stub(frames), "127.0.0.1", 0) as server, serving(server):
            port = server.socket.getsockname()[1]
            report, = cli("compare", "--demo", "--scenario", EXAMPLE, "--providers", "dexter",
                          "--dexter-port", str(port))
        self.assertEqual(report["results"][0]["status"], "MATCHED")
        self.assertEqual(frames[0], json.loads(EXAMPLE.read_text())["steps"][0]["goal"])
        self.assertEqual(frames[1:], [(0, 0, b"\xff\xd8"), (1, 0, b"\xff\xd8"), (2, 1, b"\xff\xd8")])
