"""Thread-safe, bounded, read-only telemetry cache. No ROS dependency."""
import math
import threading
import time
from collections import deque

STREAMS = ('rgb', 'overlay', 'odom', 'battery', 'mission', 'scan', 'latency', 'map')


class Telemetry:
    def __init__(self, clock=time.monotonic, stale_after=2.0):
        if not math.isfinite(stale_after) or stale_after <= 0:
            raise ValueError('Invalid freshness limit')
        self.clock = clock
        self.stale_after = stale_after
        self.lock = threading.Lock()
        self.data = {}
        self.arrivals = {name: deque(maxlen=256) for name in STREAMS}
        self.frames = {}

    def update(self, name, value=None, frame=None):
        if name not in STREAMS:
            raise ValueError('Unknown stream')
        if frame is not None and (name not in ('rgb', 'overlay', 'map') or not isinstance(frame, bytes) or len(frame) > 2_000_000):
            raise ValueError('Invalid frame')
        with self.lock:
            now = self.clock()
            self.data[name] = value
            self.arrivals[name].append(now)
            if frame is not None:
                self.frames[name] = frame

    def snapshot(self):
        with self.lock:
            now = self.clock()
            result = {}
            for name, arrivals in self.arrivals.items():
                age = now - arrivals[-1] if arrivals else None
                fresh = age is not None and 0 <= age <= self.stale_after
                recent = [t for t in arrivals if 0 <= now - t <= 5.0]
                hz = (len(recent)-1)/(recent[-1]-recent[0]) if fresh and len(recent)>1 and recent[-1]>recent[0] else None
                result[name] = {'status': 'live' if fresh else 'stale' if arrivals else 'unavailable',
                                'age_s': age, 'wall_hz': hz,
                                'value': self.data.get(name) if fresh else None}
            return {'streams': result, 'freshness_limit_wall_s': self.stale_after,
                    'scope': 'simulation research; read-only; battery may be synthetic'}

    def frame(self, name):
        with self.lock:
            arrivals = self.arrivals.get(name)
            if not arrivals or not 0 <= self.clock()-arrivals[-1] <= self.stale_after:
                return None
            return self.frames.get(name)
