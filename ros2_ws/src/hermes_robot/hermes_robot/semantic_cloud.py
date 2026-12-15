"""Validate the compact XYZ contract before mapping a PointCloud2."""
import numpy as np


def decode_xyz(msg):
    """Return finite XYZ rows, or raise on an unsupported/malformed layout.

    Empty clouds are valid observations, not missing data. No arbitrary
    PointCloud2 fields, row padding or endian conversion are assumed.
    """
    if msg.height != 1 or msg.width < 0 or msg.point_step != 12 or msg.is_bigendian:
        raise ValueError("Unsupported XYZ layout")
    fields = sorted((f.name, f.offset, f.datatype, f.count) for f in msg.fields)
    if fields != [("x", 0, 7, 1), ("y", 4, 7, 1), ("z", 8, 7, 1)]:
        raise ValueError("Expected three FLOAT32 XYZ fields")
    if msg.row_step != 12 * msg.width or len(msg.data) != msg.row_step:
        raise ValueError("Invalid XYZ byte count")
    xyz = np.frombuffer(bytes(msg.data), dtype="<f4").reshape(-1, 3)
    return xyz[np.isfinite(xyz).all(axis=1)]


def obstacle_indices(xyz, rotation, translation, resolution, width):
    """Transform points and return grid origin and bounded cell indices."""
    q = np.asarray(rotation, dtype=float)
    t = np.asarray(translation, dtype=float)
    if not np.isfinite(q).all() or not np.isfinite(t).all():
        raise ValueError("Nonfinite transform")
    if not np.isclose(np.linalg.norm(q), 1.0, atol=1e-3, rtol=0):
        raise ValueError("Invalid transform quaternion")
    if not np.isfinite(resolution) or resolution <= 0 or width < 1:
        raise ValueError("Invalid grid dimensions")
    v = q[:3]
    uv = np.cross(v, xyz)
    pts = xyz + 2 * (q[3] * uv + np.cross(v, uv)) + t
    origin = t[:2] - width * resolution / 2
    cells = (pts[:, :2] - origin) / resolution
    good = (np.isfinite(cells).all(axis=1) & (cells >= 0).all(axis=1)
            & (cells < width).all(axis=1) & (pts[:, 2] > -.2) & (pts[:, 2] < 2))
    return origin, np.floor(cells[good]).astype(int)
