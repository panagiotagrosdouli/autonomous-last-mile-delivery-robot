"""Download real BDD100K validation pairs from a licensed public redistribution.

Use the original indexed trainId masks, not color masks. Research only.
The revision is resolved once and recorded; no images or weights are uploaded.
"""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import random
import shutil
import numpy as np
from PIL import Image
from huggingface_hub import HfApi, hf_hub_download
from training.labels import CITYSCAPES, CLASSES, IGNORE
from training.provenance import sha256_file

REPO = "liqijia/BDD100K-Semantic-Segmentation"
SHARD = "data/images/valid/shard_000"
LICENSE = "BDD100K data license, noncommercial research only; original copyright Regents of the University of California 2018"
EXPECTED = ("road","sidewalk","building","wall","fence","pole","traffic light","traffic sign","vegetation","terrain","sky","person","rider","car","truck","bus","train","motorcycle","bicycle")

def safe_name(name):
    if not name or PurePosixPath(name).name != name or name in (".",".."):
        raise ValueError(f"Unsafe metadata path: {name}")
    return name

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", required=True)
    p.add_argument("--count", type=int, default=64)
    p.add_argument("--revision", default="main")
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--accept-research-terms", action="store_true", required=True)
    a = p.parse_args()
    if not 1 <= a.count <= 1000:
        p.error("count must be 1..1000")
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=False)
    rev = HfApi().dataset_info(REPO, revision=a.revision).sha
    if not rev:
        raise RuntimeError("Unable to resolve exact source revision")
    def fetch(path):
        return Path(hf_hub_download(REPO, path, repo_type="dataset", revision=rev))
    card = fetch("README.md")
    if "BDD100K" not in card.read_text() or "non-commercial" not in card.read_text().lower():
        raise ValueError("Source license notice changed; review before proceeding")
    labels = json.loads(fetch("id2label.json").read_text())
    for i, label in enumerate(EXPECTED):
        if str(labels[str(i)]).lower().replace("_"," ") != label:
            raise ValueError(f"Unexpected taxonomy for trainId {i}: {labels[str(i)]}")
    metadata = fetch(SHARD+"/metadata.jsonl")
    rows = [json.loads(line) for line in metadata.read_text().splitlines() if line.strip()]
    if len(rows) != 1000 or len({r["file_name"] for r in rows}) != 1000:
        raise ValueError("Expected complete 1000-image validation shard")
    rows.sort(key=lambda r:r["file_name"])
    random.Random(a.seed).shuffle(rows)
    for sub in ("images","masks"):
        (out/"val"/sub).mkdir(parents=True)
    lut = np.full(256, IGNORE, np.uint8)
    for src,dst in CITYSCAPES.items():
        lut[src] = dst
    manifest = []
    for row in rows[:a.count]:
        image_name, mask_name = safe_name(row["file_name"]), safe_name(row["mask_file_name"])
        stem = Path(image_name).stem
        if not image_name.endswith(".jpg") or mask_name != stem+"_train_id.png":
            raise ValueError(f"Unexpected image/mask pair: {row}")
        image, mask = fetch(SHARD+"/"+image_name), fetch(SHARD+"/"+mask_name)
        with Image.open(image) as rgb, Image.open(mask) as label:
            raw = np.asarray(label)
            if raw.ndim != 2 or raw.shape != (rgb.height,rgb.width) or not np.isin(raw,list(range(19))+[255]).all():
                raise ValueError(f"Invalid trainId mask: {mask_name}")
            shutil.copyfile(image,out/"val/images"/image_name)
            Image.fromarray(lut[raw]).save(out/"val/masks"/(stem+".png"))
        manifest.append({"image":image_name,"mask":mask_name,"split":"val",
                         "image_sha256":sha256_file(image),"mask_sha256":sha256_file(mask)})
    shutil.copyfile(card,out/"SOURCE_README.md")
    (out/"source.json").write_text(json.dumps({"source":"https://huggingface.co/datasets/"+REPO,
        "official_source":"https://bdd-data.berkeley.edu/","revision":rev,"license":LICENSE,
        "license_notice_sha256":sha256_file(card),"metadata_sha256":sha256_file(metadata),
        "mapping":{str(k):CLASSES[v] for k,v in CITYSCAPES.items()} | {"255":"ignore"},
        "selection_seed":a.seed,"split":"official validation","available_pairs":len(rows),
        "pairs":manifest,"note":"Unofficial licensed redistribution; no raw files redistributed by HERMES."},indent=2))
    print(f"Acquired {len(manifest)} actual BDD100K validation pairs at {rev}")

if __name__ == "__main__":
    main()
