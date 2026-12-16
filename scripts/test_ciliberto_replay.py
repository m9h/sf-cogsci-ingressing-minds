"""Coverage and integrity checks for the full Ciliberto selection."""
import unittest

from replay_ciliberto import EVIDENCE, LABELS, PAIRS, check, read


class ReplayTest(unittest.TestCase):
    def test_selected_scores(self):
        from check_ciliberto_results import check_results
        self.assertEqual(check_results(), (72, 74, 1770))

    def test_all_partitions_once(self):
        union = read(EVIDENCE/'ciliberto-256-union-20261216.json')
        parts = union['partitions']
        self.assertEqual(sorted(p['index'] for p in parts), list(range(256)))
        self.assertEqual(len({p['artifact_id'] for p in parts}), 256)
        self.assertEqual(sum(p['confirmed'] for p in parts), 6858)
        self.assertEqual(union['passing_comparisons'] + union['failed_comparisons'], 6859 * 6)
        self.assertEqual(union['verified_trajectories'], 6859 * 4)
        previous = read(EVIDENCE/'ciliberto-112-union-20261212.json')
        self.assertTrue(all(item in parts for item in previous['partitions']))
        hashes = {p['index']:p['audit_sha256'] for p in parts}
        seen = set()
        for batch, count in [('expanded', 134), ('last', 51)]:
            result = read(EVIDENCE/f'ciliberto-{batch}-20261216.json')
            self.assertEqual(len(result['results']), count)
            for row in result['results']:
                self.assertNotIn(row['partition'], seen)
                seen.add(row['partition'])
                self.assertEqual(hashes[row['partition']], row['payload_sha256']['partition-audit.json'])

    def test_early_reaudit(self):
        raw = read(EVIDENCE/'ciliberto-early-reaudit-20261216.json')
        replay = read(EVIDENCE/'ciliberto-replay-20261216.json')
        self.assertEqual(raw['case_scores_sha256'], replay['case_scores_sha256'])
        self.assertEqual(raw['source_revision'], replay['revision'])
        self.assertEqual(raw['original_arrays_rechecked'], 4*raw['original_histories_rechecked'])
        self.assertEqual(raw['original_histories_rechecked'], 475)
        self.assertEqual(raw['original_confirmed'] + raw['original_mismatches'], 475)
        self.assertEqual(raw['original_mismatches'], 3)
        self.assertTrue(raw['early_replay_windows_and_statuses_identical'])
        self.assertFalse(raw['raw_reaudit_includes_later_controls'])
        self.assertEqual(raw['numerical_errors'], [])

    def test_partition_237(self):
        d = read(EVIDENCE/'ciliberto-237-windows-20261216.json')
        union = read(EVIDENCE/'ciliberto-256-union-20261216.json')
        failed, = union['mismatches']
        self.assertEqual(d['record_id'], failed['record_id'])
        self.assertEqual(set(d['window_mean_comparisons']), PAIRS)
        self.assertEqual(sum(r['checked'] for r in d['window_mean_comparisons'].values()), 1560)
        self.assertTrue(all(r['failed']==0 and r['max_scaled_error']<=1
                            for r in d['window_mean_comparisons'].values()))
        self.assertEqual(failed['failed_pairs'], {k:v for k,v in d['grid_comparisons'].items()
                                               if not v['passed']})
        row = dict(record_id=d['record_id'], status='mismatch', traces=dict.fromkeys(LABELS),
                   windows=dict.fromkeys(LABELS), comparisons=d['grid_comparisons'])
        check(row, d['record_id'])
        for bad in (dict(row, status='confirmed'), dict(row, windows={}), dict(row, comparisons={})):
            with self.assertRaises(ValueError):
                check(bad, d['record_id'])
