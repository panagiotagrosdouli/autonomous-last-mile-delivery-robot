"""Frozen-checkpoint cross-domain comparison; never substitute missing data."""
import argparse
import csv
import hashlib
import json
import subprocess
import sys
from pathlib import Path

from training.labels import CLASSES
from training.provenance import sha256_file, split_identity

DOMAINS = json.loads((Path(__file__).resolve().parents[1] / "datasets/six_domains.json").read_text())
COMMON = ("road", "sidewalk", "person")

def common_scores(report):
    """Fixed-class mean, preserving all other labels as false-positive sources."""
    cm = report["confusion"]
    if len(cm) != len(CLASSES) or any(len(row) != len(CLASSES) for row in cm):
        raise ValueError("Invalid confusion matrix")
    result = {}
    for name in COMMON:
        i = CLASSES.index(name)
        tp = cm[i][i]
        actual = sum(cm[i])
        predicted = sum(row[i] for row in cm)
        union = actual + predicted - tp
        result[name] = {"iou": tp / union if actual else None,
                        "recall": tp / actual if actual else None,
                        "support_pixels": actual}
    values = [row["iou"] for row in result.values()]
    return result, sum(values)/len(values) if all(v is not None for v in values) else None

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", required=True, help="Contains one processed directory per domain")
    p.add_argument("--checkpoint", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--pilot", action="store_true", help="WalkScapes only; never called six-domain evidence")
    p.add_argument("--pilot-bdd", action="store_true", help="WalkScapes and BDD100K only; not full six-domain evidence")
    a = p.parse_args()
    if a.pilot and a.pilot_bdd:
        p.error("Choose one pilot scope")
    root, out = Path(a.root), Path(a.out)
    out.mkdir(parents=True, exist_ok=False)
    names = ["walkscapes"] if a.pilot else (["walkscapes", "bdd100k"] if a.pilot_bdd else list(DOMAINS))
    # Verify all expected domains before running any full comparison.
    seen = set()
    for split in ("train", "val"):
        seen.update(sha256_file(im) for im in (root/"walkscapes"/split/"images").iterdir()
                    if im.suffix.lower() in (".png", ".jpg", ".jpeg"))
        split_identity(root/"walkscapes", split)
    for name in names:
        spec = DOMAINS[name]
        domain = root/name
        manifest = domain/"source.json"
        if not manifest.is_file():
            raise ValueError(f"{name}: missing source.json; acquisition and taxonomy provenance required")
        metadata = json.loads(manifest.read_text())
        if not metadata.get("mapping"):
            raise ValueError(f"{name}: explicit label mapping required")
        split_identity(domain, spec["split"])
        for im in (domain/spec["split"]/"images").iterdir():
            if im.suffix.lower() not in (".png", ".jpg", ".jpeg"):
                continue
            digest = sha256_file(im)
            if digest in seen:
                raise ValueError(f"Exact duplicate image across training/evaluation splits: {name}/{im.name}")
            seen.add(digest)
    rows = []
    ck_hash = sha256_file(a.checkpoint)
    for name in names:
        spec = DOMAINS[name]
        domain = root/name
        cmd = [sys.executable, "-m", "evaluation.evaluate", "--data", str(domain),
               "--split", spec["split"], "--checkpoint", a.checkpoint]
        report = json.loads(subprocess.check_output(cmd, text=True))
        train = report["training_provenance"]
        for split in ("train", "val"):
            if train.get(split, {}).get("sha256") != split_identity(root/"walkscapes", split)["sha256"]:
                raise ValueError("Checkpoint was not trained/selected on the supplied WalkScapes splits")
        if report["checkpoint_sha256"] != ck_hash:
            raise ValueError("Checkpoint changed during experiment")
        by_class, common = common_scores(report)
        row = {"dataset": name, "split": spec["split"], "images": report["images"],
               "common_miou": common, **{c+"_iou": by_class[c]["iou"] for c in COMMON},
               "person_recall": by_class["person"]["recall"],
               "latency_p50_ms": report["inference_ms_p50"]}
        rows.append(row)
        report.update({"domain": name, "common_classes": by_class, "common_miou": common,
                       "source": spec, "source_manifest_sha256": sha256_file(domain/"source.json")})
        (out/(name+".json")).write_text(json.dumps(report, indent=2, allow_nan=False))
    with (out/"comparison.csv").open("w", newline="") as fp:
        w = csv.DictWriter(fp, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    summary = {"scope": "walkscapes_only_pilot" if a.pilot else ("walkscapes_bdd100k_pilot" if a.pilot_bdd else "six_domain_evaluation"),
               "checkpoint_sha256": ck_hash, "domains": rows,
               "note": "External validation sets are not official hidden test results. Exact hash checks do not exclude near duplicates. Common mIoU is null if any required class lacks support."}
    (out/"summary.json").write_text(json.dumps(summary, indent=2, allow_nan=False))
    print(json.dumps(summary, indent=2, allow_nan=False))

if __name__ == "__main__":
    main()
