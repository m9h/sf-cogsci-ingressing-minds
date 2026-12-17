import json
from pathlib import Path
import unittest

import numpy as np

from check_marhl_restart import check_values
from marhl_coverage import LABELS


class MarhlRestartTest(unittest.TestCase):
    def test_prefix_must_be_bitwise_preserved(self):
        grid, names = np.arange(3), list("ABCDE")
        values = np.arange(15, dtype=float).reshape(3, 5)
        prefix = values[:2].copy()
        traces = {label: values.copy() for label in LABELS}
        self.assertEqual(check_values(prefix, values, traces, grid, names)["checked_values"], 90)
        changed = prefix.copy()
        changed[0, 0] = -0.
        with self.assertRaisesRegex(ValueError, "Saved sample"):
            check_values(changed, values, traces, grid, names)
        traces["taylor128"][2, 0] += 1.
        with self.assertRaisesRegex(ValueError, "Pointwise"):
            check_values(prefix, values, traces, grid, names)

    def test_recovered_third_case(self):
        root = Path(__file__).resolve().parents[1] / "docs/evidence"
        old = json.loads((root / "marhl-continuations-20261216.json").read_bytes())
        new = json.loads((root / "marhl-direct-20261217.json").read_bytes())
        self.assertEqual(old["audit_sha256"], new["previous_audit_sha256"])
        self.assertEqual(old["collection_sha256"], new["job_bindings"]["original_collection"])
        self.assertEqual(set(new["accepted_outputs"]), {"1379"})
        result = new["accepted_outputs"]["1379"]
        check = new["independent_comparison"]
        self.assertEqual(result["prefix_verified"], check["prefix_samples"])
        self.assertEqual(check["added_samples"] + check["prefix_samples"], check["samples"])
        self.assertEqual(check["checked_values"], 6 * 5 * check["samples"])
        self.assertEqual(check["max_scaled_error"], 0.)
        self.assertEqual(new["unique_tasks"]["verified"], old["unique_tasks"]["verified"] + 1)
        self.assertEqual(new["checked_comparisons"], old["checked_comparisons"] + 6)
        self.assertEqual(new["selected_cases_passed"], 3)
        self.assertEqual(new["historical_discrepancies"], 0)
        key = "CaER__down--CaM__down"
        self.assertEqual(set(new["passing_cases"]) - set(old["passing_cases"]), {key})
        self.assertEqual(list(new["passing_details"][key]["trial_path"]), ["first"])
        self.assertNotIn(check["branch_id"], new["passing_details"][key]["first_trial"]["branches"].values())
