import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from advisory_metrics import aggregate


def run(id, cohort="advisory", **kwargs):
    return dict(runId=id, cohort=cohort, sourceRef="synthetic", status="observed", **kwargs)


class MetricsTests(unittest.TestCase):
    def test_paired_delta_and_missing(self):
        data = {"schemaVersion": 1, "runs": [
            run("a", "baseline", pairId="p", metrics={"elapsedMs": 20}),
            run("b", pairId="p", metrics={"elapsedMs": 15, "calls": 0}),
            run("c", pairId="unpaired", metrics={"elapsedMs": 100}),
        ]}
        out = aggregate(data)
        self.assertEqual(out["completePairs"], 1)
        self.assertEqual(out["incompletePairs"], 1)
        self.assertEqual(out["pairedDeltaAdvisoryMinusBaseline"]["elapsedMs"],
                         {"observed": 1, "median": -5})
        self.assertEqual(out["cohorts"]["advisory"]["metrics"]["calls"],
                         {"observed": 1, "median": 0})
        self.assertIsNone(out["cohorts"]["baseline"]["metrics"]["tokens"]["median"])

    def test_invalid_observations(self):
        for rows in ([run("a"), run("a")],
                     [run("a", metrics={"tokens": True})],
                     [run("a", metrics={"tokens": -1})],
                     [run("a", metrics={"findings": 2, "confirmed": 2, "dismissed": 1})],
                     [run("a", metrics={"confirmed": 1, "actedOn": 2})],
                     [run("a", pairId="p"), run("b", pairId="p")]):
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                aggregate({"schemaVersion": 1, "runs": rows})

    def test_empty_is_unknown(self):
        out = aggregate({"schemaVersion": 1, "runs": []})
        self.assertEqual(out["cohorts"]["advisory"]["metrics"]["elapsedMs"],
                         {"observed": 0, "median": None})
        self.assertEqual(out["completePairs"], 0)


if __name__ == "__main__":
    unittest.main()
