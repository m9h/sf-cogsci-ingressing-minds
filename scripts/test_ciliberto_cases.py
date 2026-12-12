import json
import unittest

import numpy as np

from ciliberto_cases import EVIDENCE, compare_means, coverage, difference


class CilibertoTest(unittest.TestCase):
    def test_events_and_threshold(self):
        a = np.zeros((5, 2))
        b = np.array([[1, 1], [2, 2], [0, 2], [0, 1], [3, 0]])
        metric = difference(a, b, np.arange(5), {"atol": 1, "rtol": 0})
        self.assertEqual(metric, dict(failing_samples=3, failing_observations=4, first_failure=1.,
                                      last_failure=4., disjoint_runs=2))

    def test_mean_agreement_cannot_rule_out_pointwise_disagreement(self):
        samples = np.array([-2., 2.])
        self.assertEqual(difference(samples[:, None], np.zeros((2, 1)), np.arange(2),
                                    {"atol": 1, "rtol": 0})["failing_samples"], 2)
        left = {k: {s: {"mean": float(samples.mean())} for s in range(20)} for k in range(13)}
        right = {k: {s: {"mean": 0.} for s in range(20)} for k in range(13)}
        self.assertEqual(compare_means(left, right, {"atol": 1, "rtol": 0})["failed"], 0)
        right[10].pop(0)
        with self.assertRaises(ValueError):
            compare_means(left, right, {"atol": 1, "rtol": 0})

    def test_conditional_history_counted_once(self):
        case = {"potential_trials": {k: {"branches": {"cue": "x"}} for k in ("a", "b")}}
        states = {"x": "mismatch", "base": "confirmed"}
        cases, affected = coverage({"case": case}, "base", states)
        self.assertEqual(cases["case"]["required"], 2)
        self.assertEqual(len(affected["x"]), 2)
        with self.assertRaises(ValueError):
            coverage({"case": case}, "base", dict(states, unused="confirmed"))

    def test_retained_evidence(self):
        def report(name):
            return json.loads((EVIDENCE/f"ciliberto-{name}.json").read_bytes())
        data = report("case-map-20261212")
        early = report("first-complete-20261121")
        later = report("112-union-20261212")
        self.assertEqual(len(data["cases"]), 74)
        self.assertEqual(sum(data["summary"].values()), 7334)
        self.assertEqual(data["summary"]["confirmed"],
                         215 + early["branch_status_counts"]["confirmed"] + later["confirmed_later_branches"])
        self.assertEqual(data["summary"]["mismatch"], 3)
        failures = {b["record_id"]: b for b in early["branches"] if b["status"] == "mismatch"}
        self.assertEqual(failures.keys(), data["disputes"].keys())
        self.assertEqual(failures.keys(), data["affected"].keys())
        for bid, row in data["disputes"].items():
            self.assertEqual(len(row["traces"]), 4)
            self.assertEqual(set(row["failures"]), set(failures[bid]["failed_comparisons"]))
            self.assertEqual(len(row["window_mean_comparisons"]), 6)
            for pair in row["window_mean_comparisons"].values():
                self.assertEqual((pair["checked"], pair["failed"]), (260, 0))
                self.assertLessEqual(pair["max_scaled_error"], 1)
