import copy
import unittest

from evaluation.aggregate_domain_seeds import aggregate
from evaluation.six_domains import DOMAINS, common_scores
from training.labels import CLASSES


def make_run(seed, missing=False):
    ck = f"{seed:064x}"
    reports = {}
    for i, (domain, spec) in enumerate(DOMAINS.items()):
        n = len(CLASSES)
        cm = [[0] * n for _ in range(n)]
        for label in ("road", "sidewalk", "person"):
            j = CLASSES.index(label)
            cm[j][j] = 4
        if missing:
            j = CLASSES.index("person")
            cm[j][j] = 0
        r = {
            "domain": domain, "evaluation_split": spec["split"],
            "checkpoint_sha256": ck, "seed": seed, "model": "lraspp",
            "input_size": [192, 320], "images": 2,
            "training_provenance": {
                "train": {"sha256": "a" * 64, "images": 10},
                "val": {"sha256": "b" * 64, "images": 3},
                "config": {"seed": seed, "epochs": 20},
            },
            "evaluation_content_sha256": f"{i:064x}",
            "source_manifest_sha256": "c" * 64,
            "confusion": cm, "gt_support_pixels": dict(zip(CLASSES, map(sum, cm))),
        }
        r["common_classes"], r["common_miou"] = common_scores(r)
        reports[domain] = r
    return ({"scope": "six_domain_evaluation", "checkpoint_sha256": ck,
             "domains": [{"dataset": n} for n in DOMAINS]}, reports)


class DomainSeedTests(unittest.TestCase):
    def setUp(self):
        self.runs = [make_run(s) for s in (44, 42, 43)]

    def test_complete_ordered(self):
        result = aggregate(self.runs)
        self.assertEqual(result["seeds"], [42, 43, 44])
        self.assertEqual(set(result["domains"]), set(DOMAINS))
        self.assertEqual(result["domains"]["idd"]["metrics"]["common_miou"],
                         {"values": [1., 1., 1.], "mean": 1., "sample_sd": 0.})

    def test_missing_support_stays_null(self):
        result = aggregate([make_run(s, missing=True) for s in (42, 43, 44)])
        self.assertIsNone(result["domains"]["idd"]["metrics"]["common_miou"]["mean"])
        self.assertIsNone(result["domains"]["idd"]["metrics"]["person_recall"]["sample_sd"])

    def test_reject_incomplete_or_duplicate(self):
        with self.assertRaises(ValueError):
            aggregate(self.runs[:2])
        with self.assertRaises(ValueError):
            aggregate([self.runs[0], self.runs[1], self.runs[1]])
        bad = copy.deepcopy(self.runs)
        del bad[0][1]["idd"]
        with self.assertRaises(ValueError):
            aggregate(bad)

    def test_reject_mismatched_data_or_training(self):
        for field, value in [("evaluation_content_sha256", "d" * 64),
                             ("source_manifest_sha256", "d" * 64),
                             ("input_size", [256, 512])]:
            bad = copy.deepcopy(self.runs)
            bad[0][1]["idd"][field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                aggregate(bad)

    def test_reject_mismatched_metric(self):
        bad = copy.deepcopy(self.runs)
        bad[0][1]["idd"]["common_miou"] = .9
        with self.assertRaises(ValueError):
            aggregate(bad)

    def test_reject_pilot_and_wrong_checkpoint(self):
        bad = copy.deepcopy(self.runs)
        bad[0][0]["scope"] = "walkscapes_bdd100k_pilot"
        with self.assertRaises(ValueError):
            aggregate(bad)
        bad = copy.deepcopy(self.runs)
        bad[0][1]["idd"]["checkpoint_sha256"] = "f" * 64
        with self.assertRaises(ValueError):
            aggregate(bad)


if __name__ == "__main__":
    unittest.main()
