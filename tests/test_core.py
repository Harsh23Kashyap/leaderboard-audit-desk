import sys
from pathlib import Path
import unittest
import numpy as np
import pytrec_eval
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.core import budget_count, select_keys, ReplayOracle, repair, ideal_dcg, ndcg, score_error


class AuditTests(unittest.TestCase):
    def test_exact_integer_budget(self):
        self.assertEqual(budget_count(5, 20), 1)
        self.assertEqual(budget_count(5, 21), 2)
        self.assertEqual(budget_count(0, 21), 0)
        with self.assertRaises(ValueError): budget_count(7, 20)

    def test_selection_has_no_human_input_and_changes_with_exposure(self):
        docs = ['a','b','c']
        left = select_keys('q', docs, [2,1,3], np.array([0,.8,0]), 20, 'proposed')
        right = select_keys('q', docs, [2,1,3], np.array([0,.8,0]), 20, 'disagreement')
        self.assertEqual(left, [1]); self.assertEqual(right, [2])
        first = repair([0,0,0], ReplayOracle(np.array([3,0,2]), 1), left)
        changed = repair([0,0,0], ReplayOracle(np.array([0,3,0]), 1), left)
        self.assertEqual(select_keys('q', docs, [2,1,3], np.array([0,.8,0]), 20, 'proposed'), left)
        self.assertNotEqual(first.tolist(), changed.tolist())

    def test_nonselected_grades_unchanged_and_oracle_enforces_budget(self):
        oracle = ReplayOracle(np.array([3,0,1]), 1)
        self.assertEqual(repair([0,2,2], oracle, [0]).tolist(), [3,2,2])
        with self.assertRaises(ValueError): oracle.reveal([1])
        with self.assertRaises(ValueError): ReplayOracle(np.array([1]), 1).reveal([0,0])
        with self.assertRaises(ValueError): ReplayOracle(np.array([1]), 1).reveal([2])

    def test_random_and_ties_are_reproducible(self):
        docs = [f'd{i}' for i in range(100)]
        for method in ['random','proposed','disagreement','exposure']:
            a = select_keys('q', docs, [0]*100, np.zeros(100), 5, method, 2)
            b = select_keys('q', docs, [0]*100, np.zeros(100), 5, method, 2)
            self.assertEqual(a,b); self.assertEqual(len(a),5)
        self.assertNotEqual(select_keys('q', docs, [0]*100, np.zeros(100), 5, 'random', 1),
                            select_keys('q', docs, [0]*100, np.zeros(100), 5, 'random', 2))

    def test_linear_gain_and_updated_denominator(self):
        self.assertAlmostEqual(ideal_dcg([3,1]), 3+1/np.log2(3))
        self.assertAlmostEqual(ndcg([3,1], [1,0]), (1+3/np.log2(3))/(3+1/np.log2(3)))
        self.assertIsNone(ndcg([0,0], [0,1]))
        self.assertAlmostEqual(ndcg([3], [-1,0]), 1/np.log2(3))
        self.assertNotEqual(ideal_dcg([3,1]), ideal_dcg([0,1]))

    def test_metric_against_independent_established_evaluator(self):
        rng = np.random.default_rng(1729)
        for _ in range(50):
            grades = rng.integers(0,4,25); grades[0] = 3
            order = rng.permutation(30)[:20]
            qrels = {'q':{str(i):int(g) for i,g in enumerate(grades)}}
            run = {'q':{str(i):float(100-j) for j,i in enumerate(order)}}
            actual = pytrec_eval.RelevanceEvaluator(qrels, {'ndcg_cut_10'}).evaluate(run)['q']['ndcg_cut_10']
            indices = [int(i) if i < 25 else -1 for i in order]
            self.assertAlmostEqual(ndcg(grades, indices), actual, places=12)

    def test_score_error_is_system_mean_not_mean_cell_error(self):
        self.assertEqual(score_error([[0,1],[1,0]], [[.5,.5],[.5,.5]], [0,1]), 0)
        self.assertIsNone(score_error([[None]], [[.5]], [0]))


if __name__ == '__main__': unittest.main()
