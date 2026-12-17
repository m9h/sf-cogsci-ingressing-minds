import json
from pathlib import Path
import unittest

from marhl_coverage import LABELS, by_case, counts


class MarhlTest(unittest.TestCase):
    def test_two_followups(self):
        root = Path(__file__).resolve().parents[1] / "docs/evidence"
        before = json.loads((root / "marhl-coverage-20261216.json").read_bytes())
        after = json.loads((root / "marhl-continuations-20261216.json").read_bytes())
        chain = after["continuations"]
        self.assertEqual(chain["prior"], before["collection_sha256"])
        self.assertEqual(chain["other_tasks"] + len(chain["jobs"]), 1520)
        self.assertEqual(after["unique_tasks"]["verified"], before["unique_tasks"]["verified"]+1)
        self.assertEqual(after["checked_comparisons"], 6*after["agreeing_histories"])
        self.assertEqual(after["selected_cases_passed"], len(after["passing_details"]))
        self.assertEqual(after["passing_cases"], ["CaM__down--CaER__down", "CaM__down--CaPr__down"])
        for detail in after["passing_details"].values():
            self.assertTrue(detail["primary_matches_original"] and detail["refined_matches_original"])
            self.assertEqual(len(detail["trial_path"]), 6)
        success, failure = (chain["jobs"][key] for key in ("835", "1379"))
        self.assertTrue(success["verified"] and success["parent_archive_verified"])
        self.assertEqual(failure["execution_status"], "restore_failed")
        self.assertFalse(failure["verified"] or failure["parent_archive_verified"])
        self.assertTrue(failure["parent_payload_verified_separately"])

    def test_restore_failure_is_neither_a_checkpoint_nor_a_result(self):
        failed = dict(status="preparation_failed", complete_array_verified=False,
                      checkpoint=None, execution_status="restore_failed", job_conclusion="failure",
                      extracted_file_sha256={"execution.json": "a"*64})
        self.assertEqual(counts([failed]), dict(required=1, verified=0, pending=0,
                                                checkpointed=0, preparation_failed=1))
        for changed in (dict(complete_array_verified=True), dict(checkpoint={}),
                        dict(execution_status="running"), dict(job_conclusion="success"),
                        dict(extracted_file_sha256={"evidence/trajectory.npz": "b"*64})):
            with self.assertRaises(ValueError):
                counts([failed | changed])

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

    def test_restarted_histories_preserve_parents(self):
        root = Path(__file__).resolve().parents[1] / "docs/evidence"
        old = json.loads((root / "marhl-seventeen-20261212.json").read_bytes())
        new = json.loads((root / "marhl-eighteen-20261212.json").read_bytes())
        binding = json.loads((root / "marhl-recovery-binding-20261212.json").read_bytes())
        self.assertEqual(new["selection_sha256"], binding["updated_selection_sha256"])
        self.assertEqual(new["payload_verification"]["previous_collection_sha256"], old["collection_sha256"])
        self.assertEqual(new["prior_complete_preserved"], old["complete_arrays"])
        parents = new["payload_verification"]["pending_parents"]
        self.assertEqual(set(parents), {"683", "1379"})
        states = new["unique_tasks"]
        self.assertEqual(states["verified"], old["complete_arrays"]+len(new["additional_complete"]))
        self.assertEqual(states["pending"], new["missing_without_prior_checkpoint"]+len(parents))
        self.assertEqual(new["agreeing_histories"]*6, new["checked_comparisons"])

    def test_replayed_cases_and_first_trial(self):
        root = Path(__file__).resolve().parents[1] / "docs/evidence"
        old = json.loads((root / "marhl-eighteen-20261212.json").read_bytes())
        new = json.loads((root / "marhl-coverage-20261216.json").read_bytes())
        proof = json.loads((root / "marhl-archives-20261216.json").read_bytes())
        self.assertEqual(proof["previous_sha256"], old["collection_sha256"])
        for field in ("collection_sha256", "audit_sha256"):
            self.assertEqual(proof[field], new[field])
        self.assertEqual(proof["cases_passed"], new["selected_cases_passed"])
        self.assertEqual(proof["prior_verified_arrays"], old["unique_tasks"]["verified"])
        self.assertEqual(proof["verified_arrays"], new["unique_tasks"]["verified"])
        self.assertEqual(new["checked_comparisons"], proof["complete_branches"]*6)
        self.assertFalse(proof["validation_errors"] or new["historical_discrepancies"])
        for row in [*new["cases"].values(), new["unique_tasks"]]:
            self.assertEqual(row["required"], sum(v for k, v in row.items() if k != "required"))
        self.assertEqual(new["passing_cases"], ["CaM__down--CaPr__down"])
        case = new["passing_details"][new["passing_cases"][0]]
        self.assertTrue(case["primary_matches_original"] and case["refined_matches_original"])
        self.assertEqual(len(case["trial_path"]), 6)
        self.assertEqual(set(case["first_trial"]["scores"]), set(LABELS))
        for scores in case["first_trial"]["scores"].values():
            score = scores["Ca_cyt"]
            cues = score["cue_effects"]
            before = cues["history"]["value"] - cues["none"]["value"]
            after = cues["history_breaker"]["value"] - cues["breaker"]["value"]
            self.assertAlmostEqual(before, score["history_effect_without_breaker"]["value"])
            self.assertAlmostEqual(after, score["history_effect_with_breaker"]["value"])
            self.assertEqual(round(100*(1-abs(after/before)), 1), 99.9)
            self.assertGreater(after, score["history_effect_with_breaker"]["resolution"])
            self.assertEqual(score["category"], "history_effect_reduced_by_half")
            raw = score["matlab"]
            self.assertGreater(raw["cue_mean"], raw["pre_mean"]/1.5)
            self.assertEqual((raw["last_code"], raw["break_direction"]), (1, 0))
