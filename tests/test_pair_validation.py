from pathlib import Path
import numpy as np
import pytest
from PIL import Image
from training.pair_validation import image_mask_pairs, read_aligned_pair


def pair(tmp_path, labels):
    image = tmp_path / "image.jpg"
    mask = tmp_path / "mask.png"
    Image.new("RGB", (4, 3)).save(image)
    labels.save(mask)
    return image, mask


def test_native_geometry_rejected(tmp_path):
    with pytest.raises(ValueError, match="dimensions"):
        read_aligned_pair(*pair(tmp_path, Image.new("L", (2, 2))))


def test_invalid_native_id_rejected(tmp_path):
    labels = np.zeros((3, 4), dtype=np.uint8)
    labels[0, 0] = 99
    with pytest.raises(ValueError, match="IDs"):
        read_aligned_pair(*pair(tmp_path, Image.fromarray(labels)))


def test_rgb_mask_rejected(tmp_path):
    with pytest.raises(ValueError, match="IDs"):
        read_aligned_pair(*pair(tmp_path, Image.new("RGB", (4, 3))))


def test_palette_ids_preserved(tmp_path):
    labels = np.array([[0, 1, 2, 255]] * 3, dtype=np.uint8)
    indexed = Image.fromarray(labels).convert("P")
    indexed.putpalette([255, 0, 0] * 256)
    rgb, mask = read_aligned_pair(*pair(tmp_path, indexed))
    assert rgb.size == (4, 3)
    np.testing.assert_array_equal(np.asarray(mask), labels)


def test_duplicate_stems_and_missing_masks(tmp_path):
    images = tmp_path / "images"
    masks = tmp_path / "masks"
    images.mkdir()
    masks.mkdir()
    (images / "a.jpg").touch()
    with pytest.raises(ValueError, match="Missing"):
        image_mask_pairs(tmp_path)
    (masks / "a.png").touch()
    assert len(image_mask_pairs(tmp_path)) == 1
    (images / "a.png").touch()
    with pytest.raises(ValueError, match="Duplicate"):
        image_mask_pairs(tmp_path)
