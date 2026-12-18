import json
from pathlib import Path
import unittest

import numpy as np

from check_marhl_batch import verify_prefix


class MarhlBatchTest(unittest.TestCase):
    def test_followup_excludes_existing_results(self):
        root = Path(__file__).resolve().parents[1] / "docs/evidence"
        data = json.loads((root / "marhl-46-20261218.json").read_bytes())
        next_jobs = json.loads((root / "marhl-27-assignments-20261218.json").read_bytes())
        self.assertEqual(next_jobs["original_collection"], data["collection_sha256"])
        self.assertFalse(next_jobs["scientific_results_included"] or next_jobs["model_pass_claimed"])
        tasks = [i for row in next_jobs["runs"].values() for i in row["indices"]]
        self.assertEqual(len(tasks), len(set(tasks)))
        self.assertEqual(len(tasks), next_jobs["assigned"])
        self.assertEqual(next_jobs["unchanged"] + len(tasks), data["unique_tasks"]["required"])
        prior = data["update"]["new_outputs"]
        self.assertEqual(set(tasks) & set(map(int, prior)),
                         {int(i) for i, v in prior.items() if v["status"] == "checkpointed"})
        self.assertEqual(next_jobs["shared_requests"], len(tasks) - 4)
        self.assertEqual(next_jobs["unassigned"] + next_jobs["new_trajectories"],
                         data["unique_tasks"]["pending"])

    def test_rejects_changed_prefix_and_truncation(self):
        a = np.arange(15, dtype=np.float64).reshape(3, 5)
        self.assertEqual(verify_prefix(a[:2], a), 2)
        altered = a.copy()
        altered[0, 0] = -0.0
        for b in [altered, a[:1], a.astype(np.float32), a[:, :-1]]:
            with self.assertRaises(ValueError):
                verify_prefix(a[:2], b)

    def test_preservation_and_accounting(self):
        root = Path(__file__).resolve().parents[1] / "docs/evidence"
        old = json.loads((root / "marhl-direct-20261217.json").read_bytes())
        new = json.loads((root / "marhl-46-20261218.json").read_bytes())
        update = new["update"]
        rows = update["new_outputs"]
        self.assertEqual(update["previous_collection"], old["collection_sha256"])
        self.assertEqual(update["preserved_arrays"], old["unique_tasks"]["verified"])
        self.assertEqual(len(rows), 46)
        self.assertEqual(len({v["job"] for v in rows.values()}), len(rows))
        self.assertEqual(len({v["archive"] for v in rows.values()}), len(rows))
        self.assertEqual(sum("prefix" in v for v in rows.values()), 10)
        self.assertEqual(sum(v.get("prefix", 0) for v in rows.values()), update["preserved_samples"])
        self.assertEqual(new["unique_tasks"]["verified"], update["preserved_arrays"] +
                         sum(v["status"] == "completed" for v in rows.values()))
        self.assertEqual(new["unique_tasks"]["pending"], old["unique_tasks"]["pending"] - 36)
        self.assertEqual(new["unique_tasks"]["checkpointed"], old["unique_tasks"]["checkpointed"] - 10 + 4)
        self.assertEqual(new["checked_comparisons"], 6*new["agreeing_histories"])
        self.assertEqual(new["historical_discrepancies"], 0)
        self.assertEqual(new["passing_details"], old["passing_details"])

    def test_conditionally_required_controls(self):
        path = Path(__file__).resolve().parents[1] / "docs/evidence/marhl-46-20261218.json"
        report = json.loads(path.read_bytes())
        cases = report["trial_context"]["cases"]
        self.assertEqual(set(cases), {"CaM__down--Pr__up", "CaM__down--Pr__down"})
        for name, case in cases.items():
            self.assertFalse(case["passed"])
            controls = case["controls"]
            self.assertEqual(report["cases"][name]["checkpointed"], len(controls))
            for row in controls:
                task = report["update"]["new_outputs"][str(row["task"])]
                self.assertEqual(task["status"], "checkpointed")
                self.assertEqual(task["label"], "mpmath192")
            for search in case["searches"].values():
                trials = {row["trial"] for row in controls}
                self.assertEqual(trials.intersection(search["trials"]), set(search["unresolved"]))
                self.assertEqual(search["complete"], name.endswith("Pr__down"))
