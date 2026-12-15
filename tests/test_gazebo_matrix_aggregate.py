import json
import tempfile
import unittest
from pathlib import Path
from evaluation.aggregate_gazebo_matrix import aggregate

class MatrixTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
    def write(self,mode,goal,success=True,digest="a"*64):
        p=self.root/f"thesis-{mode}-goal-{goal}"
        p.mkdir()
        (p/"trial_config.txt").write_text(f"mode={mode} goal_x={goal} goal_y=2\n")
        (p/"navigation_trial.json").write_text(json.dumps({
            "mode":mode,"success":success,"action_status":"4" if success else "Navigation timed out",
            "distance_m":1.0,"duration_wall_s":10.0,"min_lidar_range_m":1.9,"collision_count":None}))
        if mode=="semantic":
            (p/"checkpoint_sha256.txt").write_text(digest+"  /tmp/hermes.pt\n")
    def test_missing_is_unknown(self):
        result=aggregate(self.root)
        self.assertFalse(result["complete"])
        self.assertIsNone(result["groups"]["geometry"]["observed_success_fraction"])
        self.assertIsNone(result["trials"][0]["success"])
    def test_failures_and_checkpoint_identity(self):
        for mode in ("geometry","semantic"):
            for goal in (1,2,3):
                self.write(mode,goal,success=goal!=2)
        result=aggregate(self.root)
        self.assertTrue(result["complete"])
        self.assertTrue(result["same_semantic_checkpoint"])
        self.assertEqual(result["groups"]["semantic"]["successes"],2)
        self.assertEqual(result["groups"]["semantic"]["observed_failures"],1)
    def test_different_checkpoint_and_invalid_config(self):
        for goal in (1,2,3):
            self.write("semantic",goal,digest=("b" if goal==2 else "a")*64)
        self.assertFalse(aggregate(self.root)["same_semantic_checkpoint"])
        (self.root/"thesis-semantic-goal-1"/"trial_config.txt").write_text("mode=semantic goal_x=9 goal_y=2")
        result=aggregate(self.root)
        self.assertEqual(result["trials"][3]["status"],"invalid_report")
        self.assertIsNone(result["trials"][3]["success"])

if __name__=="__main__":
    unittest.main()
