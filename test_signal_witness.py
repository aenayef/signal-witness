import json
import unittest
from fractions import Fraction
from demo import evaluate, half_update, incremental_mean
from signal_witness import check_equal_weight


class TestTransfer(unittest.TestCase):
    def test_original_blind_spot(self):
        for xs in [[0.], [0., 9.], [9., 0.], [10., 19.]]:
            self.assertEqual(half_update(xs), incremental_mean(xs))

    def test_designed_counterexamples(self):
        result = list(evaluate())
        self.assertEqual(len(result), 4)
        for item, expected in zip(result, [{2.25, 4.5}, {3.}, {13., 13.75, 15.25}, {14.}]):
            rows = item['results']
            self.assertEqual(len({tuple(r['order']) for r in rows}), 6)
            self.assertEqual({r['observed'] for r in rows}, expected)
            status = 'mismatch' if item['algorithm']=='half_update' else 'pass'
            self.assertEqual({r['status'] for r in rows}, {status})
        json.dumps(result, allow_nan=False)

    def test_fixed_wrong_answer_is_order_invariant(self):
        rows = check_equal_weight(lambda xs: 0., [10., 13., 19.], 14)
        self.assertTrue(all(r['status'] == 'mismatch' for r in rows))

    def test_finite_tolerance(self):
        for offset, status in [(9e-10, 'pass'), (1.1e-9, 'mismatch')]:
            rows = check_equal_weight(lambda xs: 1/3 + offset, [0, 0, 1], Fraction(1, 3))
            self.assertEqual({r['status'] for r in rows}, {status})

    def test_copies(self):
        xs = [[0.], [1.], [2.]]
        def writes(rows):
            rows[0].clear()
            return 1.
        report = check_equal_weight(writes, xs, 1)
        self.assertEqual(xs, [[0.], [1.], [2.]])
        self.assertTrue(all(all(r['inputs']) for r in report))

    def test_faulty_execution_is_separate(self):
        rows = check_equal_weight(lambda xs: 1/0, [1, 2, 3], 2)
        self.assertEqual({r['status'] for r in rows}, {'error'})

    def test_invalid_outputs(self):
        for value in (True, float('nan'), float('inf'), [], None):
            rows = check_equal_weight(lambda xs: value, [1, 2, 3], 2)
            self.assertEqual({r['status'] for r in rows}, {'invalid'})
            json.dumps(rows, allow_nan=False)

    def test_bad_settings(self):
        for tol in (-1, float('nan'), float('inf')):
            with self.assertRaises(ValueError):
                check_equal_weight(sum, [1, 2, 3], 6, atol=tol)
        with self.assertRaises(ValueError):
            check_equal_weight(sum, [1, 2], 3)


if __name__ == "__main__":
    unittest.main()
