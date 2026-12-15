"""Isolated ROS runtime checks with no /clock publisher and no actuators."""
import time

import pytest

rclpy = pytest.importorskip("rclpy", reason="ROS Jazzy runtime required")
from rclpy.executors import SingleThreadedExecutor
from rclpy.node import Node
from geometry_msgs.msg import Twist
from sensor_msgs.msg import LaserScan
from std_msgs.msg import Bool
from hermes_robot.safety import Safety
from hermes_robot.mission_supervisor import Supervisor
from hermes_robot.mission_policy import State


@pytest.fixture
def executor():
    rclpy.init(args=["--ros-args", "-p", "use_sim_time:=true",
                     "-p", "simulation_only:=true"])
    ex = SingleThreadedExecutor()
    nodes = []

    def add(node):
        nodes.append(node)
        ex.add_node(node)
        return node

    try:
        yield ex, add
    finally:
        ex.shutdown()
        for node in reversed(nodes):
            node.destroy_node()
        rclpy.shutdown()


def spin_until(ex, condition, timeout=3.0):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        ex.spin_once(timeout_sec=0.05)
        if condition():
            return
    pytest.fail("condition not reached before wall-time deadline")


def test_safety_watchdog_runs_without_sim_clock(executor):
    ex, add = executor
    safety = add(Safety())
    probe = add(Node("watchdog_test_probe"))
    commands = []
    probe.create_subscription(Twist, "/cmd_vel",
                              lambda msg: commands.append(msg.linear.x), 10)
    assert safety.get_clock().now().nanoseconds == 0
    spin_until(ex, lambda: safety.pub.get_subscription_count() > 0)

    cmd = Twist()
    cmd.linear.x = 0.1
    scan = LaserScan()
    scan.range_min = 0.1
    scan.range_max = 10.0
    scan.ranges = [3.0] * 20
    # Feed the callbacks directly to isolate the timer from sensor discovery.
    safety.scan(scan)
    safety.cmd(cmd)
    spin_until(ex, lambda: any(v > 0.05 for v in commands))
    spin_until(ex, lambda: commands[-1] == 0.0)
    assert safety.get_clock().now().nanoseconds == 0


def test_supervisor_deadline_runs_without_sim_clock(executor):
    ex, add = executor
    supervisor = add(Supervisor())
    assert supervisor.get_clock().now().nanoseconds == 0
    # Inject a pending goal state; no Nav2 action is sent.
    supervisor.state = State.DELIVERING
    supervisor.pending = True
    supervisor.battery = 0.8
    supervisor.battery_stamp = time.monotonic()
    supervisor.goal_deadline = time.monotonic() - 0.01
    spin_until(ex, lambda: supervisor.state == State.STOPPED)
    assert supervisor.stopped
    assert supervisor.get_clock().now().nanoseconds == 0


def test_external_estop_latches_supervisor(executor):
    _, add = executor
    supervisor = add(Supervisor())
    supervisor.state = State.WAIT_HANDOFF
    supervisor.read_stop(Bool(data=True))
    assert supervisor.stopped
    assert supervisor.state == State.STOPPED
    supervisor.read_stop(Bool(data=False))
    assert supervisor.stopped
