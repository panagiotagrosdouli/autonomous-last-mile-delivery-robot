"""Shared native-resolution validation for indexed segmentation masks."""
from pathlib import Path
import numpy as np
from PIL import Image
from .labels import CLASSES, IGNORE


def image_mask_pairs(root):
    root = Path(root)
    images = sorted(p for p in (root / "images").glob("*")
                    if p.is_file() and p.suffix.lower() in (".png", ".jpg", ".jpeg"))
    if not images:
        raise ValueError(f"No images in {root}")
    if len({p.stem for p in images}) != len(images):
        raise ValueError(f"Duplicate image stems in {root}")
    pairs = [(p, root / "masks" / f"{p.stem}.png") for p in images]
    if any(not m.is_file() for _, m in pairs):
        raise ValueError(f"Missing masks in {root}")
    return pairs


def read_aligned_pair(image, mask, n_classes=len(CLASSES)):
    """Return detached PIL images after checking the original pixel geometry."""
    with Image.open(image) as source, Image.open(mask) as labels:
        if source.size != labels.size:
            raise ValueError(f"Native image/mask dimensions differ: {image}, {mask}")
        rgb = source.convert("RGB")
        ids = np.asarray(labels)
        if (ids.ndim != 2 or not np.issubdtype(ids.dtype, np.integer)
                or not np.isin(ids, list(range(n_classes)) + [IGNORE]).all()):
            raise ValueError(f"Invalid native mask IDs: {mask}")
        # Preserve palette indices; conversion to RGB or luminance changes labels.
        indexed = Image.fromarray(ids.astype(np.uint8))
    return rgb, indexed
