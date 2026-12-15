import unittest
import numpy as np
from evaluation.calibrate_ros_confidence import THRESHOLDS, sweep_frame

class ConfidenceSweepTests(unittest.TestCase):
    def matrices(self):
        return [np.zeros((2,3), dtype=np.int64) for _ in THRESHOLDS]

    def test_abstention_counts_as_missed_target(self):
        matrices = self.matrices()
        sweep_frame(np.array([0,1,255]), np.array([0,1,0]),
                    np.array([.9,.35,.1]), matrices, 2)
        self.assertEqual(matrices[0].tolist(), [[1,0,0],[0,1,0]])
        self.assertEqual(matrices[3].tolist(), [[1,0,0],[0,0,1]])
        self.assertTrue(all(m.sum() == 2 for m in matrices))

    def test_threshold_equality_retained(self):
        matrices = self.matrices()
        sweep_frame(np.array([1]), np.array([1]), np.array([.5]), matrices, 2)
        self.assertEqual(matrices[4][1,1], 1)
        self.assertEqual(matrices[5][1,2], 1)

    def test_invalid_confidence(self):
        for value in (float("nan"), -1., 1.1):
            with self.assertRaises(ValueError):
                sweep_frame(np.array([0]), np.array([0]), np.array([value]), self.matrices(), 2)

    def test_shape_mismatch(self):
        with self.assertRaises(ValueError):
            sweep_frame(np.array([0,1]), np.array([0]), np.array([.5]), self.matrices(), 2)

if __name__ == "__main__":
    unittest.main()
