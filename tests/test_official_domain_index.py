import tempfile
import unittest
from pathlib import Path
from scripts.index_official_domains import pair_rows, CONDITIONS

class IndexTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
    def touch(self, rel):
        p = self.root/rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.touch()
    def test_cityscapes_pair(self):
        self.touch("leftImg8bit/val/city/frame_leftImg8bit.png")
        self.touch("gtFine/val/city/frame_gtFine_labelTrainIds.png")
        self.assertEqual(len(pair_rows(self.root,"cityscapes")),1)
    def test_acdc_conditions(self):
        for weather in CONDITIONS:
            self.touch(f"rgb_anon/{weather}/val/seq/frame_rgb_anon.png")
            self.touch(f"gt/{weather}/val/seq/frame_gt_labelTrainIds.png")
        self.assertEqual(len(pair_rows(self.root,"acdc")),4)
    def test_mapillary_requires_mask(self):
        self.touch("validation/images/abc.jpg")
        with self.assertRaises(FileNotFoundError):
            pair_rows(self.root,"mapillary")
    def test_idd_requires_explicit_suffix(self):
        self.touch("leftImg8bit/val/seq/a_leftImg8bit.png")
        with self.assertRaises(ValueError):
            pair_rows(self.root,"idd")
        self.touch("gtFine/val/seq/a_gtFine_labelids.png")
        self.assertEqual(len(pair_rows(self.root,"idd","_gtFine_labelids.png")),1)
if __name__ == "__main__":
    unittest.main()
