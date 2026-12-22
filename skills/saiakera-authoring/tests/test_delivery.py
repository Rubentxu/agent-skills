"""Opt-in local checks for the guidance. Use a trusted Saiakera executable."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
import wave


@unittest.skipUnless(os.environ.get("SAIAKERA_BIN"), "set SAIAKERA_BIN to the local executable")
class DeliveryExamples(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.work = Path(temp.name)
        self.binary = str(Path(os.environ["SAIAKERA_BIN"]).resolve(strict=True))

    def call(self, *args, media=True, success=True):
        env = os.environ.copy()
        if not media:
            env["PATH"] = str(self.work / "no-tools")
        result = subprocess.run(
            [self.binary, *args], cwd=self.work, env=env, capture_output=True,
            text=True, timeout=120, check=False,
        )
        self.assertEqual(result.returncode == 0, success, result.stderr)
        return json.loads(result.stdout if success else result.stderr)

    def film(self):
        if not os.environ.get("SAIAKERA_EXAMPLES"):
            self.skipTest("set SAIAKERA_EXAMPLES to the matching examples directory")
        return (Path(os.environ["SAIAKERA_EXAMPLES"]) / "film-relojes.json").resolve(strict=True)

    def test_decision_before_describing(self):
        route = self.call("capabilities", "--route", "put a person in the shot")
        self.assertTrue(route["decision_required"])
        self.assertEqual(route["next_action"], "ask-decision")

    @unittest.skipUnless(os.environ.get("SAIAKERA_TEST_MCP") == "1", "enable MCP explicitly")
    def test_scoped_discovery_matches_cli(self):
        shutil.copyfile(self.film(), self.work / "film.json")
        messages = [
            {"id": 1, "method": "initialize", "params": {
                "protocolVersion": "2024-11-05", "capabilities": {},
                "clientInfo": {"name": "delivery-review", "version": "0.1"},
            }},
            {"method": "notifications/initialized"},
            {"id": 2, "method": "tools/list", "params": {}},
            {"id": 3, "method": "tools/call", "params": {
                "name": "saiakera_discover", "arguments": {"describe": "compare"},
            }},
        ]
        lines = "".join(json.dumps({"jsonrpc": "2.0", **msg}) + "\n" for msg in messages)
        run = subprocess.run(
            [self.binary, "mcp", "--root", self.work, "--film", "film.json"],
            input=lines, cwd=self.work, text=True, capture_output=True, timeout=30, check=True,
        )
        replies = {item["id"]: item["result"] for item in map(json.loads, run.stdout.splitlines()) if "id" in item}
        self.assertIn("saiakera_discover", {tool["name"] for tool in replies[2]["tools"]})
        self.assertFalse(replies[3]["isError"])
        result = replies[3]["structuredContent"]
        cli = self.call("capabilities", "--describe", "compare")
        for field in ("name", "recipe_id", "inputs", "effects", "limits", "outputs"):
            self.assertEqual(result[field], cli[field], field)

    def test_native_sound_without_media_providers(self):
        self.call("sound", self.film(), "cuts.wav", media=False)
        with wave.open(str(self.work / "cuts.wav")) as track:
            self.assertEqual((track.getframerate(), track.getnchannels()), (48000, 2))
            self.assertEqual(track.getnframes(), 240000)
            self.assertFalse(any(track.readframes(120000)))
            self.assertTrue(any(track.readframes(960)))

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "local media tools required")
    def test_correct_external_text_without_reencoding(self):
        film = self.film()
        self.call("guide", film, "guide.mp4")
        cues = [
            {"id": "cue-001", "start": 0, "end": 60, "text": "Primer plano."},
            {"id": "cue-002", "start": 60, "end": 90, "text": "Corte."},
            {"id": "cue-003", "start": 90, "end": 120, "text": "Sigue la ación."},
        ]
        data = {"schema": "saiakera.narration-cues.v1", "film": "puerto-relojes", "cues": cues}
        (self.work / "cues.json").write_text(json.dumps(data), encoding="utf-8")
        mix = self.call("narration", "mix", film, "cues.json", "-", "guide.mp4", "marks.mp4", "--guide-only")
        self.assertEqual(mix["mode"], "guide_only")
        movie = self.work / "marks.mp4"
        digest = hashlib.sha256(movie.read_bytes()).digest()
        original = self.work / "marks.vtt"
        old = original.read_text(encoding="utf-8")
        self.assertIn("Sigue la ación.", old)
        fix = self.work / "fix.json"
        dest = self.work / "es.vtt"
        args = ["narration", "correct", movie, original, fix, dest]
        fix.write_text('{"cue-003":"Sigue la acción."}', encoding="utf-8")
        rejection = self.call(*args, media=False, success=False)
        self.assertEqual(rejection["error"]["code"], "invalid_correction")
        self.assertFalse(dest.exists())
        fix.write_text('{"schema":"saiakera.narration-corrections.v1","corrections":[{"id":"cue-003","text":"Sigue la acción."}]}', encoding="utf-8")
        report = self.call(*args, media=False)
        self.assertTrue(report["timings_preserved"])
        self.assertTrue(report["muxed_mp4"]["unchanged"])
        self.assertEqual(report["corrected_ids"], ["cue-003"])
        self.assertEqual(original.read_text(encoding="utf-8"), old)
        self.assertEqual(dest.read_text(encoding="utf-8"), old.replace("Sigue la ación.", "Sigue la acción."))
        self.assertEqual(hashlib.sha256(movie.read_bytes()).digest(), digest)


if __name__ == "__main__":
    unittest.main()
