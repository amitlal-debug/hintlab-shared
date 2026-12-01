import math,unittest
from semantic_scout import describe_scores
class ScoutScoreTests(unittest.TestCase):
 def test_clean_winner_is_not_relabelled_as_vulnerable_confidence(self):
  s=describe_scores([.9,.4,.3],['clean','reentrancy','timestamp_dependency'],600)
  self.assertEqual(s['top_prototypes'][0]['label'],'clean');self.assertAlmostEqual(s['relative_margin'],-.5)
  self.assertTrue(s['encoder_truncated']);self.assertEqual(s['score_kind'],'raw_cosine_not_probability');self.assertNotIn('prediction',s)
 def test_invalid_scores_fail_explicitly(self):
  with self.assertRaises(ValueError):describe_scores([math.nan,.2],['clean','other'],5)
  with self.assertRaises(ValueError):describe_scores([.2],['other'],5)
if __name__=='__main__':unittest.main()
