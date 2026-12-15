"""Validation-only confidence sweep using the ROS segmentation preprocessing.
Run with the training environment plus OpenCV. Never reads test images.
This is offline calibration, not ROS runtime or navigation evidence.
"""
import argparse
import json
from pathlib import Path
import numpy as np
from evaluation.replay_metrics import accumulate, summarize

THRESHOLDS = (0., .2, .3, .4, .5, .6)

def sweep_frame(target, prediction, confidence, matrices, n):
    if target.shape != prediction.shape or target.shape != confidence.shape:
        raise ValueError("Unaligned arrays")
    if not np.isfinite(confidence).all() or np.any((confidence < 0) | (confidence > 1)):
        raise ValueError("Invalid confidence")
    for threshold, matrix in zip(THRESHOLDS, matrices):
        matrix += accumulate(target, np.where(confidence < threshold, 255, prediction), n)

def main():
    import cv2
    import torch
    from PIL import Image
    from training.labels import CLASSES
    from training.model import build
    from training.provenance import split_identity, sha256_file
    p = argparse.ArgumentParser()
    p.add_argument("--data", required=True)
    p.add_argument("--checkpoint", required=True)
    p.add_argument("--out", required=True)
    a = p.parse_args()
    identity = split_identity(a.data, "val")
    ck = torch.load(a.checkpoint, map_location="cpu", weights_only=True)
    if tuple(ck["classes"]) != CLASSES:
        raise ValueError("Taxonomy mismatch")
    provenance = ck.get("provenance", {})
    if identity["sha256"] == provenance.get("train", {}).get("sha256"):
        raise ValueError("Validation equals training split")
    if identity["sha256"] != provenance.get("val", {}).get("sha256"):
        raise ValueError("Checkpoint validation provenance mismatch")
    net = build(ck["model"])
    net.load_state_dict(ck["state_dict"])
    net.eval()
    size = tuple(ck["input_size"])
    n = len(CLASSES)
    matrices = [np.zeros((n, n+1), dtype=np.int64) for _ in THRESHOLDS]
    root = Path(a.data) / "val"
    with torch.inference_mode():
        for path in sorted((root / "images").iterdir()):
            if path.suffix.lower() not in (".png", ".jpg", ".jpeg"):
                continue
            rgb = np.asarray(Image.open(path).convert("RGB"))
            target = np.asarray(Image.open(root / "masks" / (path.stem + ".png")))
            x = cv2.resize(rgb, tuple(reversed(size))).astype(np.float32)/255.
            x = (x-np.array([.485,.456,.406],np.float32))/np.array([.229,.224,.225],np.float32)
            logits = net(torch.from_numpy(x.transpose(2,0,1)).unsqueeze(0))
            conf, pred = torch.nn.functional.interpolate(logits, rgb.shape[:2], mode="bilinear", align_corners=False).softmax(1).max(1)
            sweep_frame(target, pred[0].numpy(), conf[0].numpy(), matrices, n)
    report = {"split": "val", "identity": identity, "checkpoint_sha256": sha256_file(a.checkpoint),
              "results": [{"threshold": t, **summarize(m, CLASSES)} for t,m in zip(THRESHOLDS, matrices)],
              "note": "Diagnostic only; no automatic deployment or test-set selection."}
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2, allow_nan=False))
if __name__ == "__main__":
    main()
