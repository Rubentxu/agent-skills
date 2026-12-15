"""Offline contracts. No host, model or browser required."""
import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]


def local(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def example(name):
    return json.loads((ROOT / "examples" / (name + ".json")).read_text(encoding="utf-8"))


route = local("affordances").route
summarize = local("journey").summarize


class Discovery(unittest.TestCase):
    def test_requested_prompt_is_in_discovery_metadata(self):
        prompt = "Aprende a utilizar NextDraw, crea una animación y dime qué mejorarías de su experiencia de usuario"
        header = (ROOT / "SKILL.md").read_text(encoding="utf-8").split("---", 2)[1]
        self.assertIn(prompt, header)
        self.assertIn("name: ux-research", header)

    def test_local_catalog_has_no_dangling_links(self):
        out = route(dict(schema_version=1, intent="catalog"))
        self.assertTrue(out["advisory"])
        self.assertEqual({link["href"] for link in out["_links"]},
                         {p.relative_to(ROOT).as_posix() for p in (ROOT / "references/lenses").glob("*.md")})

    def test_first_use_does_not_leak_the_walkthrough(self):
        state = example("first-use")
        for stage, lens in (("first", "journey"), ("attempted", "canvas"), ("checked", "report")):
            out = route(dict(state, stage=stage))
            self.assertEqual([x["id"] for x in out["_links"]], [lens])
            self.assertNotIn("nextdraw", json.dumps(out).lower())

    def test_adapters_are_optional_and_do_not_leak_into_first_use(self):
        state = dict(schema_version=1, intent="adapters")
        self.assertEqual(route(state)["_links"][0]["id"], "adapters")
        self.assertEqual(route(dict(state, budget="exhausted"))["decision"], "checkpoint")
        self.assertNotIn("adapters", json.dumps(route(example("first-use"))))

    def test_explicit_background_is_advisory_and_yields_to_evidence(self):
        state = dict(schema_version=1, intent="background")
        for change, lens in [({}, "background"), (dict(surface="recording"), "sessions"),
                             (dict(surface="static"), "verify"), (dict(surface="unavailable"), "surface"),
                             (dict(surface="interactive", stage="attempted", medium="canvas"), "canvas"),
                             (dict(stage="checked"), "report"), (dict(budget="exhausted"), "report")]:
            result = route(dict(state, **change))
            self.assertTrue(result["advisory"])
            self.assertEqual([link["id"] for link in result["_links"]], [lens])
        self.assertNotIn("background", json.dumps(route(example("first-use"))))

    def test_missing_surface_is_not_a_live_pass(self):
        for surface, decision in (("unknown", "discover"), ("unavailable", "interaction-not-run"),
                                  ("recording", "review-evidence"), ("static", "static-only")):
            self.assertEqual(route(dict(example("first-use"), surface=surface))["decision"], decision)

    def test_session_and_general_checks(self):
        state = example("first-use")
        self.assertEqual(route(dict(state, intent="sessions"))["_links"][0]["id"], "sessions")
        self.assertEqual(route(dict(state, medium="general", stage="attempted"))["_links"][0]["id"], "verify")

    def test_handoff_requires_explicit_intent_relevance_and_availability(self):
        state = dict(schema_version=1, intent="handoff", need="planning")
        self.assertEqual(len(route(state)["_links"]), 1)
        available = ["cognicode", "backlog-agile-workflow"]
        out = route(dict(state, available_skills=available))
        self.assertEqual([x["id"] for x in out["_links"]], ["handoff", "backlog-agile-workflow"])
        self.assertEqual(len(route(dict(example("first-use"), available_skills=available))["_links"]), 1)

    def test_exhausted_does_not_suggest_providers(self):
        out = route(dict(schema_version=1, intent="handoff", need="implementation",
                         available_skills=["software-implementation"], budget="exhausted"))
        self.assertEqual(out["decision"], "checkpoint")
        self.assertEqual([x["id"] for x in out["_links"]], ["report"])

    def test_unknown_fields_and_invalid_capabilities_fail(self):
        for change in (dict(schema_version=True), dict(intent="invented"), dict(stage="approved"),
                       dict(extra="send"), dict(available_skills="cognicode"),
                       dict(available_skills=["a", "a"]), dict(need="planning"),
                       dict(intent="handoff", need="unknown")):
            with self.subTest(change=change), self.assertRaises(ValueError):
                route(dict(example("first-use"), **change))

    def test_cli_stdin_and_invalid_input(self):
        for tool, name in (("affordances", "first-use"), ("journey", "observations")):
            cmd = [sys.executable, str(ROOT / "scripts" / (tool + ".py")), "-"]
            result = subprocess.run(cmd, input=json.dumps(example(name)), text=True,
                                    capture_output=True, check=True)
            self.assertTrue(json.loads(result.stdout)["advisory"])
            bad = subprocess.run(cmd, input="{}", text=True, capture_output=True)
            self.assertNotEqual(bad.returncode, 0)
            self.assertNotIn("Traceback", bad.stderr)


class Observations(unittest.TestCase):
    def setUp(self):
        self.data = example("observations")
        self.events = self.data["events"]

    def test_candidates_are_not_verdicts(self):
        before = copy.deepcopy(self.data)
        out = summarize(self.data)
        self.assertEqual(before, self.data)
        self.assertEqual(out["observed_span_ms"], 4200)
        self.assertEqual(out["actions"], 5)
        self.assertEqual(out["candidates"], [
            dict(kind="return-to-state", evidence=["E1", "E2"]),
            dict(kind="repeated-click-same-state", evidence=["E3", "E4"])])
        self.assertNotIn("success", out)
        self.assertNotIn("defects", out)

    def test_distinct_origins_preserved(self):
        for source in ("human", "agent", "fixture", "unknown"):
            out = summarize(dict(self.data, source=source, assisted=True))
            self.assertTrue(out["assisted"])
            self.assertEqual(out["source"], source)

    def test_no_invented_times(self):
        del self.events[-1]["ms"]
        self.assertIsNone(summarize(self.data)["observed_span_ms"])
        self.assertIsNone(summarize(dict(self.data, events=self.events[:1]))["observed_span_ms"])

    def test_discontinuous_states_and_different_targets(self):
        self.events[1]["before"] = "elsewhere"
        self.events[3]["target"] = "stop"
        self.assertFalse(summarize(self.data)["candidates"])

    def test_reject_raw_text_and_malformed_events(self):
        for patch in (dict(raw_text="discard"), dict(ms=True), dict(ms=-1), dict(action="submit"),
                      dict(target="private content"), dict(id="E1"), dict(ms=1)):
            data = copy.deepcopy(self.data)
            data["events"][3].update(patch)
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                summarize(data)

    def test_bad_labels_or_empty_trace(self):
        for change in (dict(source="generated-human"), dict(assisted=1), dict(events=[]),
                       dict(schema_version=True), dict(url="redacted")):
            with self.subTest(change=change), self.assertRaises(ValueError):
                summarize(dict(self.data, **change))


if __name__ == "__main__":
    unittest.main()
