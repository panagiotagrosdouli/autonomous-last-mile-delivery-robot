"""Equivalent compact RGB-D point selection for uint8 semantic masks."""
import numpy as np


def _lut(ids):
    result = np.zeros(256, dtype=bool)
    result[list(ids)] = True
    result.flags.writeable = False
    return result


OBSTACLES = _lut((0, 2, 3, 4, 5, 6, 7, 8, 9, 10, 255))
STATIC = _lut((0, 5, 6, 9, 10))


def selection_masks(labels, z):
    if labels.dtype != np.uint8 or labels.ndim != 2 or labels.shape != z.shape:
        raise ValueError('Expected aligned uint8 mask and depth plane')
    valid = np.isfinite(z) & (z > .15) & (z < 8)
    return OBSTACLES[labels] & valid, STATIC[labels] & valid


def xyz_points(valid, z, fx, fy, cx, cy):
    v, u = np.nonzero(valid)
    v, u = v[::4], u[::4]
    zz = z[v, u]
    return np.column_stack(((u-cx)*zz/fx, (v-cy)*zz/fy, zz)).astype('<f4')
