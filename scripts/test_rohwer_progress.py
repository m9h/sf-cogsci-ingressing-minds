import json
import unittest

from rohwer_progress import EVIDENCE, reconcile, totals


class RohwerProgressTest(unittest.TestCase):
    def test_restart_uses_the_latest_untreated_control_archive(self):
        before = json.loads((EVIDENCE / "rohwer-continuations-20261216.json").read_bytes())
        restart = json.loads((EVIDENCE / "rohwer-untreated-restart-20261218.json").read_bytes())
        parent = before["partitions"][str(restart["partition"])]
        self.assertEqual(restart["case_count"], before["common_to_cases"])
        self.assertEqual(restart["all_histories"], before["after"]["histories"])
        self.assertEqual(restart["parent_run"], parent["run_id"])
        self.assertEqual(restart["parent_job"], parent["job_id"])
        self.assertEqual(restart["input_archive"], parent["artifact_id"])
        self.assertEqual(restart["input_archive_sha256"], parent["archive_sha256"])
        self.assertEqual(restart["first_history"], parent["control"]["history"])
        self.assertEqual(parent["control"]["status"], "not_started")
        self.assertTrue(restart["restored"])
        self.assertFalse(restart["new_results_included"] or restart["case_recovery_claimed"]
                         or restart["full_model_coverage_claimed"])
        current = parent["current"]
        self.assertEqual(restart["verified_prior_trajectories"], current["arrays"])
        self.assertEqual(restart["remaining_trajectories"] + current["arrays"], current["histories"] * 4)
        self.assertEqual(restart["terminal_histories_preserved"], current["terminal"])
        self.assertEqual(restart["unfinished_histories"] + current["terminal"], current["histories"])

    def setUp(self):
        self.prior = {"a": dict(status="interrupted", complete_diagnostic=False, verified_arrays=1),
                      "b": dict(status="confirmed", complete_diagnostic=True, verified_arrays=4)}
        self.rows = [dict(record_id=bid, **self.prior["b"]) for bid in self.prior]

    def test_replacement_counts_each_history_once(self):
        changes = reconcile(self.prior, self.rows, set(self.prior))
        self.assertEqual(totals(self.prior | changes),
                         dict(histories=2, arrays=8, terminal=2, states={"confirmed": 2}))

    def test_changed_parent_or_incomplete_evidence(self):
        a, b = self.rows
        for rows in ([a], [a, b, a], [a, a], [a, dict(b, status="mismatch")],
                     [dict(a, verified_arrays=3), b], [dict(a, complete_diagnostic=False), b],
                     [dict(a, status="interrupted", verified_arrays=0, complete_diagnostic=False), b]):
            with self.assertRaises(ValueError):
                reconcile(self.prior, rows, set(self.prior))

    def test_published_history_counts(self):
        prior = json.loads((EVIDENCE / "rohwer-combined-coverage-20261212.json").read_bytes())
        current = json.loads((EVIDENCE / "rohwer-shared-results-20261216.json").read_bytes())
        self.assertEqual(current["prior_index_sha256"], prior["summary"]["index_sha256"])
        self.assertEqual(current["before"]["states"], prior["summary"]["states"])
        for metric in ("histories", "arrays", "terminal"):
            delta = sum(row["current"][metric] - row["prior"][metric]
                        for row in current["partitions"].values())
            self.assertEqual(current["before"][metric]+delta, current["after"][metric])
        for bid, history in prior["common"].items():
            part = current["partitions"][str(history["partition"])]
            control = part["control"]
            self.assertEqual(control["history"], bid)
            self.assertEqual(control["position"] <= control["attempted_histories"],
                             control["status"] != "not_started")
        self.assertFalse(current["case_replay_performed"] or current["whole_model_pass_claimed"])

    def test_all_six_continuations(self):
        report = json.loads((EVIDENCE / "rohwer-continuations-20261216.json").read_bytes())
        shared = json.loads((EVIDENCE / "rohwer-shared-results-20261216.json").read_bytes())
        parts = report["partitions"]
        self.assertEqual(set(parts), {"20", "64", "129", "271", "359", "362"})
        for i in shared["partitions"]:
            self.assertEqual(parts[i], shared["partitions"][i])
        for field in ("arrays", "terminal", "histories"):
            self.assertEqual(report["after"][field] - report["before"][field],
                             sum(p["current"][field] - p["prior"][field] for p in parts.values()))
        mismatch, = parts["64"]["new_mismatches"].values()
        failed, = [v for v in mismatch.values() if not v["passed"]]
        self.assertEqual(failed["worst_observable"], "EIICBP")
        self.assertAlmostEqual(failed["max_scaled_error"], 1.077579722466666)
