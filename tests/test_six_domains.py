import unittest
from evaluation.six_domains import common_scores
from training.labels import CLASSES

class SixDomainTests(unittest.TestCase):
    def test_fixed_class_mean_counts_other_false_positives(self):
        n = len(CLASSES)
        cm = [[0]*n for _ in range(n)]
        cm[0][0] = cm[1][1] = cm[2][2] = 4
        cm[3][0] = 4
        per, mean = common_scores({"confusion": cm})
        self.assertEqual(per["road"]["iou"], .5)
        self.assertAlmostEqual(mean, 2.5/3)
    def test_missing_class_not_silently_removed(self):
        n = len(CLASSES)
        cm = [[0]*n for _ in range(n)]
        cm[0][0] = 1
        self.assertIsNone(common_scores({"confusion": cm})[1])

if __name__ == "__main__":
    unittest.main()
