# Wall-time watchdog regression (simulation only)

The safety gate and delivery supervisor evaluate sensor/command freshness and goal deadlines with monotonic time. Their timers now use a steady ROS clock instead of the simulation clock, so callbacks remain scheduled if /clock stops. ROS timestamps for navigation goals still use simulation time. A true E-stop immediately sends a zero Twist from the gate and latches the mission supervisor; the supervisor does not automatically rearm. Existing gate reset semantics are unchanged.

Run after building the ROS Jazzy workspace, with no simulator, motor interface, or other ROS nodes in the test domain:

```bash
source /opt/ros/jazzy/setup.bash
source ros2_ws/install/setup.bash
python3 -m pytest -q tests/ros/test_watchdog_clock.py
```

The tests deliberately leave ROS time at zero, exercise the actual executor, and check command timeout, goal deadline and E-stop latch. They do not measure physical braking or certify safety. Ordinary non-ROS unit CI skips this ROS-specific module; the ROS build job explicitly runs it. Runtime validation is pending CI.
