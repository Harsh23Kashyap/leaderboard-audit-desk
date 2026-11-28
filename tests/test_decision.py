import sys
from pathlib import Path
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.study import decision, paired_bootstrap


class DecisionTests(unittest.TestCase):
    def test_target_needs_both_effect_and_interval(self):
        self.assertEqual(decision(.1,.085,{'upper_95':-.001},True),'met')
        self.assertEqual(decision(.1,.095,{'upper_95':-.001},True),'missed')
        self.assertEqual(decision(.1,.085,{'upper_95':.001},True),'missed')
        self.assertEqual(decision(.1,.085,{'upper_95':-.001},False),'inconclusive')
        self.assertEqual(decision(.0001,0,{'upper_95':-.001},True),'uninformative')
        self.assertEqual(decision(.1,None,None,True),'inconclusive')

    def test_bootstrap_retains_topic_system_vectors(self):
        human=[[.5,.5] for _ in range(25)]
        left=[[.7,.7] for _ in range(25)]
        right=[[.6,.6] for _ in range(25)]
        result=paired_bootstrap(left,right,human,list(range(25)),[0,1],samples=30)
        self.assertAlmostEqual(result['lower_95'],-.1)
        self.assertAlmostEqual(result['upper_95'],-.1)
        self.assertEqual(result['draws'],30)
        self.assertIsNone(paired_bootstrap(left,right,human,list(range(10)),[0,1]))


class ArtifactCompletenessTests(unittest.TestCase):
    def test_truncated_bootstrap_cannot_claim_complete_recount(self):
        from src.validate_results import require_complete_bootstrap
        with self.assertRaises(AssertionError):
            require_complete_bootstrap({'draws':1000,'seed':2718,'differences':[0]})
        require_complete_bootstrap({'draws':1000,'seed':2718,'differences':[0]*1000})


if __name__=='__main__':unittest.main()
