"""Pure timestamp and RGB-D geometry checks for the ROS perception pipeline."""
import math
import numpy as np


def fresh(stamp_ns, now_ns, max_age_s):
    return (stamp_ns > 0 and now_ns >= stamp_ns and math.isfinite(max_age_s)
            and max_age_s > 0 and now_ns - stamp_ns <= max_age_s * 1e9)


def pair_stamp(mask_ns, depth_ns, max_skew_s=.035):
    if min(mask_ns, depth_ns) <= 0 or not math.isfinite(max_skew_s) or max_skew_s < 0:
        raise ValueError('Invalid RGB-D timestamps')
    if abs(mask_ns - depth_ns) > max_skew_s * 1e9:
        raise ValueError('RGB-D skew exceeds bound')
    return min(mask_ns, depth_ns)


def project(labels, depth_m, intrinsics, classes, stride=4):
    labels, z = np.asarray(labels), np.asarray(depth_m)
    fx, fy, cx, cy = intrinsics
    if labels.ndim != 2 or z.shape != labels.shape or stride < 1:
        raise ValueError('Invalid RGB-D geometry')
    if not np.isfinite(intrinsics).all() or min(fx, fy) <= 0:
        raise ValueError('Invalid camera intrinsics')
    valid = np.isin(labels, classes) & np.isfinite(z) & (z > .15) & (z < 8.)
    v, u = np.nonzero(valid)
    v, u = v[::stride], u[::stride]
    zz = z[v, u]
    return np.column_stack(((u-cx)*zz/fx, (v-cy)*zz/fy, zz)).astype('<f4')
