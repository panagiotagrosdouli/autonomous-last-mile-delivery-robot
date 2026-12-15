"""Synthetic microbenchmark of mask selection only, not ROS or inference."""
import argparse
import json
import statistics
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'ros2_ws/src/hermes_robot'))
from hermes_robot.projection_core import selection_masks


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--repetitions', type=int, default=200)
    args = parser.parse_args()
    if args.repetitions < 1:
        raise ValueError('Positive repetitions required')
    rng = np.random.default_rng(42)
    for shape in ((128, 192), (480, 640)):
        labels = rng.choice(np.array([*range(13), 255], dtype=np.uint8), shape)
        z = rng.uniform(0, 10, shape).astype(np.float32)

        def old():
            return [np.isin(labels, ids) & np.isfinite(z) & (z > .15) & (z < 8)
                    for ids in ([0,2,3,4,5,6,7,8,9,10,255], [0,5,6,9,10])]

        def new():
            return selection_masks(labels, z)

        for actual, expected in zip(new(), old()):
            np.testing.assert_array_equal(actual, expected)
        for f in (old, new):
            for _ in range(20):
                f()
        times = [[], []]
        for _ in range(args.repetitions):
            for i, f in enumerate((old, new)):
                t = time.perf_counter_ns()
                f()
                times[i].append((time.perf_counter_ns() - t) / 1e6)
        a, b = map(statistics.median, times)
        print(json.dumps({'shape': shape, 'old_median_ms': a, 'new_median_ms': b,
                          'speedup': a / b, 'repetitions': args.repetitions,
                          'numpy': np.__version__, 'scope': 'synthetic selection only'}))


if __name__ == '__main__':
    main()
