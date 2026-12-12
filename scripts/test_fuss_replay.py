"""Regression tests for the two kinds of reuse considered in the Fuss report."""

import gzip
import json
import unittest

from check_fuss_log import ROOT, apply_additions, check
from inspect_fuss_pairs import unchanged_rows

class CollectionTest(unittest.TestCase):
    def setUp(self):
        self.old = [{"branch_id": "a", "traces": {"copasi": "first"}},
                    {"branch_id": "b", "traces": {}}]

    def test_identical_only(self):
        data = {"a": {"copasi": "first"}, "b": {"scipy": "second"}}
        self.assertEqual(unchanged_rows(self.old, data, data), {"a": self.old[0]})

    def test_missing_or_replaced_result(self):
        for traces in ({}, {"copasi": "replaced"}):
            with self.assertRaises(ValueError):
                unchanged_rows(self.old, {"a": traces}, {"a", "b"})

    def test_inventory(self):
        with self.assertRaises(ValueError):
            unchanged_rows(self.old[:1]*2, {}, {"a", "b"})

    def test_changed_history_requires_replay(self):
        data = {"a": {"copasi": "first", "scipy": "third"}, "b": {}}
        self.assertEqual(unchanged_rows(self.old, data, data), {"b": self.old[1]})

    def test_verified_update(self):
        raw = gzip.decompress((ROOT / "fuss-pairs-20261212.jsonl.gz").read_bytes())
        update = gzip.decompress((ROOT / "fuss-pairs-additions-20261212.jsonl.gz").read_bytes())
        verified = apply_additions(raw, update)
        summary = json.loads((ROOT / "fuss-pairs-current-20261212.json").read_bytes())
        self.assertEqual(check(summary, verified), (1309, 3268))
        with self.assertRaises(ValueError):
            apply_additions(verified, update)
        with self.assertRaises(ValueError):
            apply_additions(raw, update+update)
        with self.assertRaises(ValueError):
            check(summary, raw)

    def test_extend_existing_history(self):
        previous = {"branch_id": "a", "traces": {"copasi": "c", "copasi_refined": "r"},
                    "comparisons": {"copasi_vs_copasi_refined": {"passed": True}}}
        raw = json.dumps(previous).encode()
        updated = {**previous, "traces": {**previous["traces"], "scipy": "s"}}
        payload = json.dumps(updated).encode()
        self.assertEqual(apply_additions(raw, payload), payload)
        for bad in (previous, {**updated, "comparisons": {}},
                    {**updated, "traces": {**updated["traces"], "copasi": "changed"}},
                    {**updated, "branch_id": "unknown"}):
            with self.assertRaises(ValueError):
                apply_additions(raw, json.dumps(bad).encode())

    def test_interval_order(self):
        from fuss_shared_intervals import common
        from struct import pack
        path = pack(">III", 1, 2, 3)
        self.assertEqual(common(path, pack(">III", 1, 4, 3)), 1)
        self.assertEqual(common(path, path[:8]), 2)
        self.assertEqual(common(path, b""), 0)


if __name__ == "__main__":
    unittest.main()
