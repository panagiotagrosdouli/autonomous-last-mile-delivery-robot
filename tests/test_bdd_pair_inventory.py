import unittest
from scripts.download_bdd100k_pilot import validation_pairs, IMAGE_PREFIX, MASK_PREFIX

class PairTests(unittest.TestCase):
    def test_exact_validation_pairs(self):
        paths=[IMAGE_PREFIX+"shard_000/a.jpg",MASK_PREFIX+"shard_000/a_train_id.png",
               "data/images_10k/10k/train/a.jpg","data/seg_maps/color_labels/val/shard_000/a_train_color.png"]
        self.assertEqual(validation_pairs(paths,expected=1)[0]["id"],"a")
    def test_missing_and_mismatched_labels(self):
        with self.assertRaises(ValueError):
            validation_pairs([IMAGE_PREFIX+"a.jpg",MASK_PREFIX+"b_train_id.png"],expected=1)
    def test_duplicate_ids(self):
        with self.assertRaises(ValueError):
            validation_pairs([IMAGE_PREFIX+"shard_000/a.jpg",IMAGE_PREFIX+"shard_001/a.jpg",MASK_PREFIX+"a_train_id.png"],expected=1)
    def test_traversal(self):
        with self.assertRaises(ValueError):
            validation_pairs([IMAGE_PREFIX+"../a.jpg",MASK_PREFIX+"a_train_id.png"],expected=1)
