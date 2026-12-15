"""Advisory axial range estimates on registered, rectified RGB-D only."""
import numpy as np


class RangeHistory:
    def __init__(self):
        self.previous = {}
        self.last = 0

    def update(self, tracks, stamp, depth):
        if stamp <= self.last or depth.ndim != 2:
            raise ValueError('Invalid depth frame or time')
        current = {}
        dt = (stamp-self.last)*1e-9
        self.last = stamp
        h, w = depth.shape
        output = []
        for obj in tracks:
            x, y, right, bottom = obj['box']
            tid = obj['track_id']
            row = dict(obj, axial_m=None, closing_mps=None, axial_ttc_s=None)
            output.append(row)
            if not (0 <= x < right <= w and 0 <= y < bottom <= h):
                continue
            dx, dy = (right-x)/4, (bottom-y)/4
            roi = depth[int(y+dy):int(bottom-dy), int(x+dx):int(right-dx)]
            valid = roi[np.isfinite(roi) & (roi > .15) & (roi < 8)]
            if valid.size < max(9, roi.size*.6):
                continue
            z = float(np.median(valid))
            row['axial_m'] = current[tid] = z
            if tid in self.previous and .02 <= dt <= .5:
                rate = (self.previous[tid]-z)/dt
                row['closing_mps'] = rate
                if rate > .05:
                    row['axial_ttc_s'] = z/rate
        self.previous = current
        return output
