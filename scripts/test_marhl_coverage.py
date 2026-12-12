import json
from pathlib import Path
import unittest

from marhl_coverage import by_case, counts


class MarhlTest(unittest.TestCase):
    def test_shared_and_incomplete(self):
        rows = {"a": [{"status": "completed"}]*4,
                "b": [{"status": "checkpointed"}, {"status": "pending"}]*2}
        cases = {"first": {"required_potential_branches": ["a"]},
                 "second": {"required_potential_branches": ["b", "a"]}}
        result, uses = by_case(cases, rows)
        self.assertEqual(uses, {1: 1, 2: 1})
        self.assertEqual(result["first"]["verified"], 4)
        self.assertEqual(result["second"], dict(required=8, verified=4, checkpointed=2, pending=2))

    def test_bad_history_list(self):
        for ids in (["a", "a"], ["b"], []):
            with self.assertRaises(ValueError):
                by_case({"first": {"required_potential_branches": ids}}, {"a": []})
        with self.assertRaises(ValueError):
            counts([{"status": "verification_error"}])

    def test_published_audit(self):
        root = Path(__file__).resolve().parents[1] / "docs/evidence"
        data = json.loads((root / "marhl-case-coverage-20261212.json").read_bytes())
        original = json.loads((root / "marhl-seventeen-20261212.json").read_bytes())
        for key in ("collection_sha256", "audit_sha256", "selected_cases_passed"):
            self.assertEqual(data[key], original[key])
        self.assertEqual(data["checked_comparisons"], original["pairwise_comparisons"])
        self.assertEqual(data["agreeing_histories"]*6, data["checked_comparisons"])
        uses = data["histories_by_number_of_cases"]
        self.assertEqual(sum(uses.values()), 379)
        self.assertEqual(data["untreated_control"]["verified"], 4)
        self.assertEqual(data["unique_tasks"]["verified"], original["complete_arrays"])
        self.assertEqual(len(data["cases"]), 12)
        self.assertEqual(sum(c["required"] for c in data["cases"].values()),
                         4 * sum(int(n)*count for n, count in uses.items()))
        for record in [*data["cases"].values(), data["unique_tasks"]]:
            self.assertEqual(record["required"], sum(record[k] for k in
                                                     ("verified", "checkpointed", "pending")))
