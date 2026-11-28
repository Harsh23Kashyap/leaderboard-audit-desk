import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.data import read_judgments, read_run


class SourceTests(unittest.TestCase):
    def test_repetitions_remain_observations_and_conflicts_are_not_collapsed(self):
        with TemporaryDirectory() as folder:
            path=Path(folder)/'qrels';path.write_text('q 0 a 0\nq 0 a 3\nq 0 a 3\nq 0 b 1\n')
            values, meta=read_judgments(path)
            self.assertEqual(values[('q','a')],[0,3,3])
            self.assertEqual(meta['conflicting_pairs'],1)
            self.assertEqual(meta['extra_records'],2)
            with self.assertRaises(ValueError):read_judgments(path,unique=True)

    def test_identical_canonical_repeats_are_allowed_but_bad_grades_fail(self):
        with TemporaryDirectory() as folder:
            path=Path(folder)/'qrels';path.write_text('q 0 a 2\nq 0 a 2\n')
            self.assertEqual(read_judgments(path,unique=True)[1]['conflicting_pairs'],0)
            for value in ['nan','4','-1','.5','text']:
                path.write_text('q 0 a '+value+'\n')
                with self.assertRaises(ValueError):read_judgments(path)

    def test_declared_order_normalizes_zero_or_one_based_ranks(self):
        with TemporaryDirectory() as folder:
            path=Path(folder)/'run'
            for first in [0,1]:
                path.write_text(f'q Q0 b {first+1} 5 tag\nq Q0 a {first} 4 tag\n')
                ranked, meta=read_run(path,['q'])
                self.assertEqual(ranked['q'],['a','b'])
                self.assertEqual(meta['q']['score_order_reversals'],1)
                self.assertEqual(meta['q']['rank_start'],first)

    def test_missing_topic_duplicate_rank_document_and_gaps_fail(self):
        invalid=['q Q0 a 1 2 t\nq Q0 b 1 1 t\n',
                 'q Q0 a 1 2 t\nq Q0 a 2 1 t\n',
                 'q Q0 a 1 2 t\nq Q0 b 3 1 t\n']
        with TemporaryDirectory() as folder:
            path=Path(folder)/'run'
            for body in invalid:
                path.write_text(body)
                with self.assertRaises(ValueError):read_run(path,['q'])
            path.write_text('q Q0 a 1 2 t\n')
            with self.assertRaises(ValueError):read_run(path,['other'])


if __name__=='__main__':unittest.main()
