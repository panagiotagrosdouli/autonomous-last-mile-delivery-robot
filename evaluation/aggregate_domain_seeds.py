"""Aggregate complete frozen-checkpoint six-domain runs across independent training seeds."""
import argparse
import json
import statistics
from pathlib import Path

from evaluation.six_domains import COMMON, DOMAINS, common_scores
from training.labels import CLASSES


def _digest(value):
    return isinstance(value, str) and len(value) == 64 and all(
        c in "0123456789abcdef" for c in value
    )


def _stats(values):
    return {
        "values": values,
        "mean": statistics.mean(values) if all(v is not None for v in values) else None,
        "sample_sd": statistics.stdev(values) if all(v is not None for v in values) else None,
    }


def aggregate(runs, expected_seeds=(42, 43, 44)):
    """Input: list of (summary, domain reports). Reject partial or unmatched evidence."""
    expected_seeds = tuple(sorted(expected_seeds))
    if (len(expected_seeds) < 2 or len(set(expected_seeds)) != len(expected_seeds)
            or any(type(s) is not int for s in expected_seeds)):
        raise ValueError("Need distinct integer seeds")
    if len(runs) != len(expected_seeds):
        raise ValueError("Wrong number of seed runs")
    by_seed = {}
    identities = {}
    checkpoint_hashes = set()
    reference_training = None
    for summary, reports in runs:
        if summary.get("scope") != "six_domain_evaluation" or set(reports) != set(DOMAINS):
            raise ValueError("Only complete six-domain runs are accepted")
        rows = summary.get("domains", [])
        if len(rows) != len(DOMAINS) or {r.get("dataset") for r in rows} != set(DOMAINS):
            raise ValueError("Incomplete summary")
        ck = summary.get("checkpoint_sha256")
        if not _digest(ck) or ck in checkpoint_hashes:
            raise ValueError("Missing or repeated checkpoint hash")
        checkpoint_hashes.add(ck)
        seed = reports["walkscapes"].get("seed")
        if type(seed) is not int or seed not in expected_seeds or seed in by_seed:
            raise ValueError("Unexpected or duplicate seed")
        by_seed[seed] = {}
        for domain, spec in DOMAINS.items():
            r = reports[domain]
            if (r.get("domain") != domain or r.get("evaluation_split") != spec["split"]
                    or r.get("checkpoint_sha256") != ck or r.get("seed") != seed):
                raise ValueError(f"{domain}: wrong domain, split, checkpoint or seed")
            training = r.get("training_provenance", {})
            config = training.get("config", {})
            if config.get("seed") != seed or not r.get("model"):
                raise ValueError("Missing model or seed provenance")
            for split in ("train", "val"):
                identity = training.get(split, {})
                if not _digest(identity.get("sha256")) or not identity.get("images"):
                    raise ValueError(f"Missing {split} identity")
            comparison = (r["model"], r.get("input_size"), training["train"],
                          training["val"], {k: v for k, v in config.items() if k != "seed"})
            if not isinstance(comparison[1], list) or len(comparison[1]) != 2 or any(
                    type(v) is not int or v <= 0 for v in comparison[1]):
                raise ValueError("Missing or invalid input size")
            if reference_training is None:
                reference_training = comparison
            elif comparison != reference_training:
                raise ValueError("Training configuration or model differs")
            cm = r.get("confusion", [])
            if (len(cm) != len(CLASSES) or any(len(row) != len(CLASSES) for row in cm)
                    or any(type(v) is not int or v < 0 for row in cm for v in row)
                    or not sum(map(sum, cm))):
                raise ValueError("Invalid confusion matrix")
            support = dict(zip(CLASSES, map(sum, cm)))
            if r.get("gt_support_pixels") != support:
                raise ValueError("Ground-truth support mismatch")
            data_hash = r.get("evaluation_content_sha256")
            source_hash = r.get("source_manifest_sha256")
            images = r.get("images")
            if not _digest(data_hash) or not _digest(source_hash) or type(images) is not int or images <= 0:
                raise ValueError("Missing evaluation provenance")
            identity = (data_hash, source_hash, images, support)
            if domain in identities and identities[domain] != identity:
                raise ValueError(f"{domain}: evaluation data differ across seeds")
            identities[domain] = identity
            per_class, miou = common_scores(r)
            if r.get("common_classes") != per_class or r.get("common_miou") != miou:
                raise ValueError(f"{domain}: reported common metrics do not match confusion")
            by_seed[seed][domain] = {
                "common_miou": miou,
                **{c + "_iou": per_class[c]["iou"] for c in COMMON},
                "person_recall": per_class["person"]["recall"],
            }
    output = {}
    for domain, (data_hash, source_hash, images, support) in identities.items():
        keys = by_seed[expected_seeds[0]][domain]
        output[domain] = {
            "split": DOMAINS[domain]["split"],
            "evaluation_content_sha256": data_hash,
            "source_manifest_sha256": source_hash,
            "images": images,
            "gt_support_pixels": support,
            "metrics": {k: _stats([by_seed[s][domain][k] for s in expected_seeds]) for k in keys},
        }
    return {
        "scope": "six_domain_multiseed_evaluation",
        "model": reference_training[0],
        "input_size": reference_training[1],
        "seeds": list(expected_seeds),
        "checkpoints": {str(reports["walkscapes"]["seed"]): summary["checkpoint_sha256"]
                        for summary, reports in runs},
        "domains": output,
        "note": "Sample SD across training seeds; not a confidence interval. Missing class metrics remain null. External validation sets are not hidden tests.",
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("runs", nargs="+", type=Path, help="Directories emitted by evaluation.six_domains")
    p.add_argument("--seeds", nargs="+", type=int, default=[42, 43, 44])
    p.add_argument("--out", required=True, type=Path)
    a = p.parse_args()
    runs = [(json.loads((d / "summary.json").read_text()),
             {n: json.loads((d / (n + ".json")).read_text()) for n in DOMAINS}) for d in a.runs]
    result = aggregate(runs, a.seeds)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    with a.out.open("x") as fp:
        json.dump(result, fp, indent=2, allow_nan=False)
        fp.write("\n")


if __name__ == "__main__":
    main()
