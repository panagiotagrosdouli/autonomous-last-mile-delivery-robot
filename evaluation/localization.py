"""Planar errors for synchronized poses already expressed in one metric frame."""
import argparse
import json
import numpy as np


def errors(rows):
    a = np.asarray(rows, dtype=float)
    if a.ndim != 2 or a.shape[1] != 7 or len(a) < 2 or not np.isfinite(a).all():
        raise ValueError('Expected finite t,x,y,yaw,gt_x,gt_y,gt_yaw')
    if np.any(np.diff(a[:, 0]) <= 0):
        raise ValueError('Non-monotonic sample times')

    def relative(p):
        dx, dy = np.diff(p[:, :2], axis=0).T
        c, s = np.cos(p[:-1, 2]), np.sin(p[:-1, 2])
        return np.column_stack((c*dx+s*dy, -s*dx+c*dy))

    def rms(x):
        return float(np.sqrt(np.mean(np.square(x))))

    def wrap(x):
        return np.arctan2(np.sin(x), np.cos(x))

    est, truth = a[:, 1:4], a[:, 4:]
    delta = est - truth
    return dict(samples=len(a), duration_s=float(a[-1, 0]-a[0, 0]),
                ate_rmse_m=rms(np.linalg.norm(delta[:, :2], axis=1)),
                yaw_rmse_rad=rms(wrap(delta[:, 2])),
                step_rpe_rmse_m=rms(np.linalg.norm(relative(est)-relative(truth), axis=1)),
                step_yaw_rmse_rad=rms(wrap(np.diff(delta[:, 2]))),
                drift_m=float(np.linalg.norm(delta[-1, :2]-delta[0, :2])))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('csv', help='Header followed by t,x,y,yaw,gt_x,gt_y,gt_yaw in s,m,rad')
    print(json.dumps(errors(np.loadtxt(parser.parse_args().csv, delimiter=',', skiprows=1)),
                     indent=2, allow_nan=False))
