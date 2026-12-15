"""Index extracted, legally obtained validation archives without relabeling by guess."""
import argparse
import csv
import json
from pathlib import Path
from training.labels import CITYSCAPES, CLASSES

CONDITIONS = ("fog", "night", "rain", "snow")
def pair_rows(root, domain, idd_suffix=None):
    root = Path(root).resolve()
    rows = []
    def add(image, mask, group):
        if not mask.is_file():
            raise FileNotFoundError(f"Missing official mask: {mask}")
        rows.append(dict(image=str(image), mask=str(mask), split="val", group=group))
    if domain in ("cityscapes", "idd"):
        if domain == "idd" and (not idd_suffix or not idd_suffix.endswith(".png") or "/" in idd_suffix or "\\" in idd_suffix):
            raise ValueError("Specify the IDD indexed mask suffix from your official converter")
        suffix = "_gtFine_labelTrainIds.png" if domain == "cityscapes" else idd_suffix
        for image in sorted((root/"leftImg8bit"/"val").rglob("*_leftImg8bit.png")):
            rel = image.relative_to(root/"leftImg8bit"/"val")
            mask = root/"gtFine"/"val"/rel.parent/(image.name.removesuffix("_leftImg8bit.png")+suffix)
            add(image, mask, rel.parent.as_posix())
    elif domain == "acdc":
        for weather in CONDITIONS:
            folder = root/"rgb_anon"/weather/"val"
            images = sorted(folder.rglob("*_rgb_anon.png"))
            if not images:
                raise ValueError(f"No official validation images for {weather}")
            for image in images:
                rel = image.relative_to(folder)
                mask = root/"gt"/weather/"val"/rel.parent/(image.name.removesuffix("_rgb_anon.png")+"_gt_labelTrainIds.png")
                add(image, mask, weather+"/"+rel.parent.as_posix())
    elif domain == "mapillary":
        for image in sorted((root/"validation"/"images").glob("*")):
            if image.suffix.lower() not in (".jpg", ".jpeg", ".png"):
                continue
            add(image, root/"validation"/"labels"/(image.stem+".png"), image.stem)
    else:
        raise ValueError(f"Unknown domain {domain}")
    if not rows:
        raise ValueError(f"No official validation pairs: {domain}")
    if len({r["mask"] for r in rows}) != len(rows):
        raise ValueError("Duplicate label path")
    return rows

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--domain", choices=("cityscapes","acdc","mapillary","idd"), required=True)
    p.add_argument("--root", required=True)
    p.add_argument("--out", required=True, help="New directory for pairing CSV and, where supported, mapping JSON")
    p.add_argument("--idd-mask-suffix")
    a = p.parse_args()
    rows = pair_rows(a.root, a.domain, a.idd_mask_suffix)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=False)
    with (out/"pairs.csv").open("w", newline="") as fp:
        w = csv.DictWriter(fp, fieldnames=("image","mask","split","group"))
        w.writeheader()
        w.writerows(rows)
    if a.domain in ("cityscapes","acdc"):
        mapping = {str(k):CLASSES[v] for k,v in CITYSCAPES.items()} | {"255":"ignore"}
        (out/"mapping.json").write_text(json.dumps(mapping,indent=2))
    print(json.dumps({"domain":a.domain,"indexed_pairs":len(rows),"split":"official val","mapping_requires_review":a.domain in ("mapillary","idd"),"note":"Local file count only; no claim of official split completeness or evaluation."},indent=2))

if __name__ == "__main__":
    main()
