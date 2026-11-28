import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.study import read_score_means


class ReleasedScoreReaderTests(unittest.TestCase):
    def test_only_exact_repeated_headers_are_skipped(self):
        with TemporaryDirectory() as folder:
            path=Path(folder)/'scores.csv'
            path.write_text('runid,topic,compatibility\na,q1,.2\na,average,.2\nrunid,topic,compatibility\na,q2,.4\n')
            values,counts=read_score_means(path,'compatibility')
            self.assertAlmostEqual(values['a'],.3)
            self.assertEqual(counts['a'],2)
            path.write_text('runid,topic,compatibility\na,q1,not-a-number\n')
            with self.assertRaises(ValueError):read_score_means(path,'compatibility')


if __name__=='__main__':unittest.main()
