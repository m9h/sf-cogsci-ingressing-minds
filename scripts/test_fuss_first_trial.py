"""Cross-check labels and edge cases from the saved first-trial evidence."""
import json
import unittest
from pathlib import Path

from check_fuss_log import LABELS, ROOT


class FirstTrialTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((ROOT / 'fuss-first-trial-20261215.json').read_bytes())

    def test_controlled_classifications(self):
        data = self.data
        self.assertEqual(set(data['scores']), set(LABELS))
        self.assertEqual(data['controlled_disagreements'], [])
        for label in LABELS:
            self.assertEqual(data['classifications'][label], data['classifications']['copasi'])
            scores = data['scores'][label]
            self.assertEqual(set(scores), {'srca', 'srcc', 'PTP', 'Cbp'})
            for response, score in scores.items():
                expected = ('history_effect_reduced_by_half' if response == 'PTP'
                            else 'no_resolved_history_effect_at_rechallenge')
                self.assertEqual(score['category'], expected)
                self.assertEqual(data['classifications'][label][response]['category'], expected)
            before = scores['PTP']['history_effect_without_breaker']
            after = scores['PTP']['history_effect_with_breaker']
            self.assertGreater(before['value'], before['resolution'])
            self.assertAlmostEqual(before['value'], 0.27900497, places=8)
            self.assertLess(abs(after['value']), after['resolution'])

    def test_zero_equality_branch(self):
        decisions = {}
        for label in LABELS:
            raw = self.data['scores'][label]['Cbp']['matlab']
            self.assertEqual(raw['last_code'], 1)
            self.assertTrue(raw['eligible'])
            self.assertEqual(raw['pre_mean'], raw['cue_mean'])
            self.assertLess(abs(raw['cue_mean']), 1e-300)
            decisions[label] = 2 if raw['cue_mean'] <= raw['pre_mean']/1.5 else 0
            self.assertEqual(decisions[label], raw['break_direction'])
        self.assertEqual([decisions[label] for label in LABELS], [2, 2, 2, 0])

    def test_continuation(self):
        for a, b in (LABELS[::2], LABELS[1::2]):
            expected = {r for label in (a, b) for r, score in self.data['scores'][label].items()
                        if score['matlab']['eligible'] and not score['matlab']['break_direction']}
            self.assertEqual(set(self.data['remaining_responses'][a+'_vs_'+b]), expected)
        self.assertEqual(len(self.data['remaining_responses']), 2)
