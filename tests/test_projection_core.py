import sys
from pathlib import Path
import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'ros2_ws/src/hermes_robot'))
from hermes_robot.projection_core import selection_masks, xyz_points


@pytest.mark.parametrize('shape', [(16,16), (128,192), (480,640)])
def test_exact_masks_and_xyz(shape):
    rng = np.random.default_rng(42)
    labels = rng.integers(0, 256, size=shape, dtype=np.uint8)
    z = rng.uniform(-1, 10, shape).astype(np.float32)
    z.flat[:5] = [np.nan, np.inf, -.1, .15, 8.]
    labels.flat[:256] = np.arange(256, dtype=np.uint8)
    old = [np.isin(labels, ids) & np.isfinite(z) & (z>.15) & (z<8)
           for ids in ([0,2,3,4,5,6,7,8,9,10,255], [0,5,6,9,10])]
    for mask, expected in zip(selection_masks(labels,z), old):
        np.testing.assert_array_equal(mask, expected)
        v,u=np.nonzero(expected); v,u=v[::4],u[::4]; zz=z[v,u]
        points=np.column_stack(((u-50.)*zz/100.,(v-30.)*zz/101.,zz)).astype('<f4')
        assert xyz_points(mask,z,100.,101.,50.,30.).tobytes() == points.tobytes()


def test_empty_observation():
    z=np.zeros((4,4),dtype=np.float32)
    masks=selection_masks(np.full((4,4),255,dtype=np.uint8),z)
    assert all(xyz_points(m,z,10.,10.,0.,0.).shape==(0,3) for m in masks)


def test_invalid_layout():
    with pytest.raises(ValueError):
        selection_masks(np.zeros((2,2),dtype=np.int16),np.ones((2,2)))
    with pytest.raises(ValueError):
        selection_masks(np.zeros((2,2),dtype=np.uint8),np.ones((2,3)))
