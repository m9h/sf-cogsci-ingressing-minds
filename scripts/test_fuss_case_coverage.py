"""Check that the shared-control update preserves all outstanding work."""
from collections import Counter
from hashlib import sha256
import json
import unittest

from fuss_case_coverage import ROOT, evidence, rank, verified_log


class CaseCoverageTest(unittest.TestCase):
    def test_shared_jobs_are_selected_once(self):
        cases = {"a": ({"shared", "one"}, {"shared", "one", "later"}),
                 "b": ({"shared", "two"}, {"shared", "two", "later"})}
        log = {b: {"missing": ["scipy", "scipy_refined"]}
               for b in ("shared", "one", "two", "later")}
        log["two"]["missing"] = []
        pending = {"shared": [1, 2], "one": [3, 4], "later": [5, 6]}
        result, target, _, jobs = rank(cases, {"shared", "later"}, log, pending)
        self.assertEqual((target, jobs), ("b", [1, 2, 5, 6]))
        self.assertEqual(result["a"]["all_trials"]["unsubmitted"], [1, 2, 3, 4, 5, 6])
        pending["later"] = [1, 6]
        with self.assertRaises(ValueError):
            rank(cases, {"shared", "later"}, log, pending)

    def test_all_pending_jobs_and_case_membership(self):
        report = evidence("fuss-control-coverage")
        receipt = evidence("fuss-control-submission")
        raw = (ROOT / "fuss-control-coverage-20261212.json").read_bytes()
        self.assertEqual(sha256(raw).hexdigest(), receipt["coverage_sha256"])
        self.assertEqual(report["job_indices"], json.loads(receipt["request"]["inputs"]["job_indices"]))
        self.assertEqual(len(report["cases"]), 18)
        usage = Counter()
        for row in report["cases"].values():
            first, full = row["first"], row["all_trials"]
            self.assertEqual((first["required"], full["required"]), (36, 340))
            self.assertTrue(set(first["unsubmitted"]) <= set(full["unsubmitted"]))
            self.assertEqual(len(set(full["unsubmitted"])), len(full["unsubmitted"]))
            usage.update(full["unsubmitted"])
        self.assertEqual(Counter(usage.values()), {1: 1687, 18: 18})
        chosen = report["cases"][report["first_trial"]]["first"]
        self.assertEqual(chosen["missing"], len(chosen["unsubmitted"]))
        expected = {i for i, count in usage.items() if count == 18} | set(chosen["unsubmitted"])
        self.assertEqual(sorted(expected), report["job_indices"])
        self.assertEqual(len(usage.keys()-expected), receipt["unassigned_after_submission"])

    def test_proposed_pairs_have_two_native_traces(self):
        log, source = verified_log()
        report = evidence("fuss-control-coverage")
        self.assertEqual(source["collection_sha256"], report["collection_sha256"])
        new = []
        for bid, item in report["target_histories"].items():
            self.assertEqual(item["verified"], sorted(log[bid]["traces"]))
            if item["job_indices"]:
                self.assertEqual(log[bid]["missing"], ["scipy", "scipy_refined"])
                new.extend(item["job_indices"])
            else:
                self.assertFalse(log[bid]["missing"])
        self.assertEqual(sorted(new), report["job_indices"])
        self.assertEqual(len(new), 20)
