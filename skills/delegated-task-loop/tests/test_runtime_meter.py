import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from role_cost import aggregate
from runtime_meter import project
from worker_metrics import scan


def source(value, ref="host:observation", at=1000, **extra):
    return {"value": value, "sourceRef": ref, "observedAtEpochMs": at, **extra}


def meter(**extra):
    return {"schemaVersion": 1, "kind": "runtime-meter-input", "nowEpochMs": 1500, **extra}


class RuntimeMeterTests(unittest.TestCase):
    def test_consumes_worker_output_without_turning_cached_usage_into_total_or_context(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "worker.jsonl"
            row = {"type": "assistant", "timestamp": "2026-12-04T10:00:00Z",
                   "message": {"id": "m1", "usage": {"input_tokens": 100, "output_tokens": 7,
                   "cache_read_input_tokens": 20, "cache_creation_input_tokens": 5},
                   "content": [{"type": "text", "text": "PRIVATE-TRANSCRIPT"}]}}
            path.write_text(json.dumps(row) + "\n" + json.dumps(row) + "\n")
            observed = scan(path)["metrics"]
            result = project(meter(workerMetrics=source(observed)))
        self.assertEqual(result["worker"]["observedUsage"]["input_tokens"], 100)
        self.assertEqual(result["worker"]["observedUsage"]["cache_read_input_tokens"], 20)
        self.assertEqual(result["worker"]["assistantMessageIds"], 1)
        self.assertIsNone(result["worker"]["totalTokens"])
        self.assertIsNone(result["observations"]["contextTokens"]["value"])
        self.assertEqual(result["worker"]["ageMs"], 500)
        self.assertNotIn("PRIVATE-TRANSCRIPT", json.dumps(result))

    def role_output(self, complete=True):
        return aggregate({"schemaVersion": 1, "kind": "role-cost-input", "runId": "r",
                          "usageBasis": "host:normalized-v1", "inventoryRef": "host:sessions",
                          "inventoryComplete": complete, "elapsedMs": 100,
                          "sessions": [{"id": "a", "role": "implementer"},
                                       {"id": "b", "role": "reviewer"}],
                          "observations": [{"id": sid, "usageBasis": "host:normalized-v1",
                                            "totalTokens": 100, "outputTokens": 20,
                                            "evidenceRef": "host:usage"} for sid in ("a", "b")],
                          "timing": {"windowStartMs": 1000, "windowEndMs": 1100,
                                     "inventoryComplete": True, "evidenceRef": "host:clock",
                                     "intervals": [{"sessionId": sid, "clock": "verification",
                                                    "startMs": start, "endMs": stop,
                                                    "evidenceRef": "host:interval"}
                                                   for sid, start, stop in (("a", 1000, 1080),
                                                                            ("b", 1020, 1100))]}})

    def test_consumes_aggregated_roles_once_and_keeps_union_wall_time(self):
        raw = self.role_output()
        result = project(meter(roleCost=source(raw, "host:role-assessment")))
        run = result["run"]
        self.assertEqual(run["completeTotalTokens"], 200)
        self.assertEqual(run["observedTotalTokens"], 200)
        self.assertEqual(run["elapsedMs"], 100)
        self.assertEqual(run["wallByCategoryMs"]["verificationWallMs"], 100)
        self.assertEqual(raw["timing"]["observedSessionMs"]["verification"], 160)
        # Role summaries and the worker are not additional costs to add to these run totals.
        self.assertNotIn("roles", run)
        self.assertFalse(result["authorized"])
        partial = project(meter(roleCost=source(self.role_output(False))))["run"]
        self.assertEqual(partial["observedTotalTokens"], 200)
        self.assertIsNone(partial["completeTotalTokens"])
        self.assertIsNone(partial["completeOutputTokens"])
        self.assertEqual(partial["wallByCategoryMs"], {})

    def test_unknown_stays_unknown_with_units_and_provenance(self):
        result = project(meter())
        for value in result["observations"].values():
            self.assertIsNone(value["value"])
            self.assertIsNone(value["ageMs"])
            self.assertIsNone(value["sourceRef"])
        self.assertEqual(result["observations"]["budgetRemainingMs"]["unit"], "ms")
        self.assertIsNone(result["run"]["completeTotalTokens"])
        unsupported = {"kind": "worker-metrics", "schemaVersion": 1,
                       "status": "UNSUPPORTED_OR_EMPTY", "openToolCalls": 0}
        self.assertIsNone(project(meter(workerMetrics=source(unsupported)))["worker"]["openToolCalls"])

    def test_current_host_observations_preserve_age_zero_and_cost_basis(self):
        result = project(meter(observations={
            "contextTokens": source(6400, "native:context", 1400),
            "budgetRemainingMs": source(0, "governor:budget", 1500),
            "wallElapsedMs": source(None, "host:clock", None),
            "costUsd": source(1.25, "provider:usage", 1200, basis="reported"),
            "operation": source({"state": "healthy", "ref": "host:operation"}),
            "evidence": source({"state": "insufficient", "ref": "receipt:pending"})}))
        observations = result["observations"]
        self.assertEqual(observations["contextTokens"]["value"], 6400)
        self.assertEqual(observations["contextTokens"]["ageMs"], 100)
        self.assertEqual(observations["budgetRemainingMs"]["value"], 0)
        self.assertIsNone(observations["wallElapsedMs"]["ageMs"])
        self.assertEqual(observations["costUsd"]["basis"], "reported")
        self.assertEqual(observations["evidence"]["value"]["state"], "insufficient")
        self.assertNotIn("decision", result)

    def test_optional_tool_bytes_are_partial_and_independent_of_tokens(self):
        baseline = project(meter())
        self.assertNotIn("toolOutputBytes", baseline["observations"])
        for count in (0, len("áé".encode("utf-8"))):
            result = project(meter(observations={"toolOutputBytes": source(count, "host:tools")}))
            self.assertEqual(result["observations"].pop("toolOutputBytes"),
                             {**source(count, "host:tools"), "ageMs": 500, "unit": "bytes",
                              "basis": "observed-utf8", "coverage": "partial"})
            self.assertEqual(result, baseline)
        unknown = project(meter(observations={"toolOutputBytes": source(None)}))
        self.assertIsNone(unknown["observations"]["toolOutputBytes"]["value"])

    def test_invalid_tool_bytes(self):
        for record in (source(True), source(-1), source(0.5), {"value": 2},
                       source(2, basis="tokens"), source(2, basis="complete"),
                       source(2, coverage="complete"), source(2, at=1501)):
            with self.subTest(record=record), self.assertRaises(ValueError):
                project(meter(observations={"toolOutputBytes": record}))

    def test_rejects_misattributed_malformed_or_future_observations(self):
        bad = [source(True), source(-1), source(5, at=1501), {"value": 5},
               source(5, ref=""), source(5, at=True)]
        for record in bad:
            with self.subTest(record=record), self.assertRaises(ValueError):
                project(meter(observations={"contextTokens": record}))
        for value in (float("nan"), float("inf"), -1, True):
            with self.assertRaises(ValueError):
                project(meter(observations={"costUsd": source(value, basis="reported")}))
        with self.assertRaises(ValueError):
            project(meter(observations={"costUsd": source(1.25)}))
        with self.assertRaises(ValueError):
            project(meter(observations={"evidence": source({"state": "sufficient", "ref": None})}))
        raw = self.role_output()
        raw["metrics"]["totalTokens"] = 400
        with self.assertRaises(ValueError):
            project(meter(roleCost=source(raw)))

    def test_example_cli_and_errors_do_not_echo_inputs(self):
        example = ROOT / "examples/runtime-meter.json"
        cmd = [sys.executable, str(ROOT / "scripts/runtime_meter.py")]
        result = subprocess.run(cmd, input=example.read_text(), text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        out = json.loads(result.stdout)
        self.assertEqual(out["kind"], "runtime-meter")
        self.assertEqual(out["run"]["completeTotalTokens"], 180)
        self.assertEqual(out["run"]["elapsedMs"], 120)
        self.assertIsNone(out["observations"]["contextTokens"]["value"])
        result = subprocess.run(cmd, input='{"SECRET-CONTENT": true}', text=True, capture_output=True)
        self.assertEqual(result.returncode, 2)
        self.assertNotIn("SECRET-CONTENT", result.stderr + result.stdout)


if __name__ == "__main__":
    unittest.main()
