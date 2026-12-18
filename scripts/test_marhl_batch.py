import json
from pathlib import Path
import unittest

import numpy as np

from check_marhl_batch import verify_prefix


class MarhlBatchTest(unittest.TestCase):
    def test_four_restarts_preserve_each_saved_observation(self):
        root = Path(__file__).resolve().parents[1] / "docs/evidence"
        old = json.loads((root / "marhl-46-20261218.json").read_bytes())
        new = json.loads((root / "marhl-four-20261218.json").read_bytes())
        assignments = json.loads((root / "marhl-27-assignments-20261218.json").read_bytes())
        jobs = assignments["runs"]["50326940887"]["job_ids"]
        update = new["update"]
        self.assertEqual(update["previous_collection"], old["collection_sha256"])
        self.assertEqual(update["preserved_arrays"], old["unique_tasks"]["verified"])
        self.assertEqual(set(jobs), set(update["new_outputs"]))
        self.assertEqual(update["outcomes"], {"completed": 4})
        for index, row in update["new_outputs"].items():
            prior = old["update"]["new_outputs"][index]
            self.assertEqual(row["job"], jobs[index])
            self.assertEqual(row["previous_job"], prior["job"])
            self.assertEqual(row["prefix"], prior["samples"])
            self.assertEqual(row["samples"], 221001)
            for key in ("branch", "label"):
                self.assertEqual(row[key], prior[key])
        self.assertEqual(new["agreeing_histories"], old["agreeing_histories"] + 4)
        self.assertEqual(new["checked_comparisons"], old["checked_comparisons"] + 24)
        self.assertEqual(set(new["passing_cases"]),
                         set(old["passing_cases"]) | set(old["trial_context"]["cases"]))
        for name, details in old["passing_details"].items():
            self.assertEqual(new["passing_details"][name], details)

    def test_opposite_pr_interventions(self):
        root = Path(__file__).resolve().parents[1] / "docs/evidence"
        new = json.loads((root / "marhl-four-20261218.json").read_bytes())
        for direction, path_length, effect in (("down", 1, -0.01995744), ("up", 6, 0.00000922)):
            name = "CaM__down--Pr__" + direction
            case = new["passing_details"][name]
            self.assertEqual(new["cases"][name]["verified"], 144)
            self.assertTrue(case["primary_matches_original"] and case["refined_matches_original"])
            self.assertEqual(len(case["trial_path"]), path_length)
            scores = case["first_trial"]["scores"]
            self.assertEqual(set(scores), {"taylor128", "taylor192", "mpmath128", "mpmath192"})
            for results in scores.values():
                calcium = results["Ca_cyt"]
                raw = calcium["matlab"]
                self.assertEqual(raw["cue_mean"] <= 2 * raw["pre_mean"] / 3, direction == "down")
                self.assertAlmostEqual(calcium["history_effect_without_breaker"]["value"], 0.15627526)
                residual = calcium["history_effect_with_breaker"]
                self.assertAlmostEqual(residual["value"], effect, places=8)
                self.assertGreater(abs(residual["value"]), residual["resolution"])
                self.assertEqual(calcium["category"], "history_effect_reduced_by_half")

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
