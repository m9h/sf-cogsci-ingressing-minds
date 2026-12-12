"""Check both stimulation directions, drift and unresolved numerical labels."""
import unittest

from model_coverage import retention


class RetentionTests(unittest.TestCase):
    def score(self, train, relax, direction, *, baseline=1, control=1, release=1, resolved=True):
        return retention(dict(means=dict(train=train, relax=relax, baseline=baseline,
                                         train_control=control, relax_control=release),
                              response_direction=direction, training_effect_resolved=resolved))

    def test_half_of_increase(self):
        self.assertIs(self.score(3, 2, 1), True)
        self.assertIs(self.score(3, 1.99, 1), False)

    def test_half_of_decrease(self):
        self.assertIs(self.score(0.5, 0.75, -1), True)
        self.assertIs(self.score(0.5, 0.76, -1), False)

    def test_drifting_control(self):
        self.assertIs(self.score(3, 2, 1, release=2), False)
        self.assertIs(self.score(3, 3, 0, control=2), False)

    def test_unresolved_is_distinct_from_negative(self):
        self.assertIsNone(self.score(0, 0, 0, baseline=0, control=0, release=0, resolved=False))
        self.assertIsNone(self.score(1.000001, 1, 0, resolved=False))
        self.assertIs(self.score(1.01, 1, 0), False)

    def test_inconsistent_saved_labels_rejected(self):
        with self.assertRaises(AssertionError):
            self.score(3, 2, -1)
        with self.assertRaises(AssertionError):
            self.score(1, 1, 0, resolved=True)


if __name__ == '__main__':
    unittest.main()
