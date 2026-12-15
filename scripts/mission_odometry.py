"""Odometry evidence for a controlled simulation trial, independent of ROS."""
import math


class OdometryEvidence:
    def __init__(self, max_gap=0.5, dwell=0.5, linear_limit=0.05, angular_limit=0.05):
        self.max_gap = max_gap
        self.dwell = dwell
        self.linear_limit = linear_limit
        self.angular_limit = angular_limit
        self.pose = None
        self.stamp = None
        self.arrival = None
        self.travel = 0.0
        self.quiet_since = None
        self.quiet_samples = 0
        self.invalid = 0
        self.gaps = 0
        self.samples = 0

    def observe(self, stamp, now, pose, linear, angular):
        if (stamp <= 0 or not all(math.isfinite(v) for v in (now, *pose, linear, angular))
                or (self.stamp is not None and stamp <= self.stamp)
                or (self.arrival is not None and now <= self.arrival)):
            self.invalid += 1
            self.quiet_since = None
            self.quiet_samples = 0
            return False
        gap = self.arrival is not None and now - self.arrival > self.max_gap
        if gap:
            self.gaps += 1
            self.quiet_since = None
            self.quiet_samples = 0
        if self.pose is not None and not gap:
            self.travel += math.dist(pose, self.pose)
        self.pose = tuple(pose)
        self.stamp = stamp
        self.arrival = now
        self.samples += 1
        if abs(linear) < self.linear_limit and abs(angular) < self.angular_limit:
            if self.quiet_since is None:
                self.quiet_since = now
            self.quiet_samples += 1
        else:
            self.quiet_since = None
            self.quiet_samples = 0
        return True

    def fresh(self, now):
        return self.arrival is not None and 0 <= now - self.arrival <= self.max_gap

    def stationary(self, now):
        return (self.fresh(now) and self.quiet_since is not None
                and self.quiet_samples >= 2
                and self.arrival - self.quiet_since >= self.dwell)
