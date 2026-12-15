"""Import locally and legally acquired indexed masks using an explicit CSV pairing."""
import argparse
import csv
import json
import shutil
from pathlib import Path
import numpy as np
from PIL import Image
from scripts.prepare_labels import convert
from training.labels import CLASSES
from training.provenance import sha256_file

def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("pairs", "mapping", "out", "source", "version", "license"):
        p.add_argument("--"+name, required=True)
    p.add_argument("--accept-research-terms", action="store_true", required=True)
    a = p.parse_args()
    out = Path(a.out)
    mapping = json.loads(Path(a.mapping).read_text())
    if not mapping or any(not 0 <= int(k) <= 65535 or v not in (*CLASSES, "ignore") for k,v in mapping.items()):
        raise ValueError("Invalid explicit source taxonomy mapping")
    rows = list(csv.DictReader(Path(a.pairs).open()))
    if not rows:
        raise ValueError("No actual image/mask pairs")
    out.mkdir(parents=True, exist_ok=False)
    manifest, seen, groups = [], set(), {}
    for row in rows:
        split, group = row["split"], row["group"]
        if split not in ("train","val","test") or not group:
            raise ValueError("Each row needs official split and acquisition group")
        if group in groups and groups[group] != split:
            raise ValueError("Acquisition group crosses split boundaries")
        groups[group] = split
        im, mask = Path(row["image"]), Path(row["mask"])
        digest = sha256_file(im)
        if digest in seen:
            raise ValueError("Duplicate image content")
        seen.add(digest)
        raw = np.asarray(Image.open(mask))
        with Image.open(im) as rgb:
            if raw.ndim != 2 or raw.dtype.kind not in "ui" or raw.shape != (rgb.height, rgb.width):
                raise ValueError(f"Expected aligned indexed mask: {mask}")
        if not set(map(int, np.unique(raw))).issubset(set(map(int,mapping))):
            raise ValueError(f"Unmapped source IDs in {mask}; explicitly ignore unknown classes")
        for d in ("images","masks"):
            (out/split/d).mkdir(parents=True, exist_ok=True)
        name = digest
        ext = im.suffix.lower()
        if ext not in (".jpg",".jpeg",".png"):
            raise ValueError("Unsupported image format")
        shutil.copyfile(im, out/split/"images"/(name+ext))
        Image.fromarray(convert(raw,mapping)).save(out/split/"masks"/(name+".png"))
        manifest.append({"split":split,"group":group,"image":im.name,"mask":mask.name,
                         "image_sha256":digest,"mask_sha256":sha256_file(mask)})
    (out/"source.json").write_text(json.dumps({"source":a.source,"version":a.version,
         "license":a.license,"mapping":mapping,"pairs":manifest},indent=2))
if __name__ == "__main__":
    main()
