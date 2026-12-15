#!/usr/bin/env bash
# Independent isolated ROS/Gazebo test of motion, watchdog, SLAM and EKF.
set -eo pipefail
source /opt/ros/jazzy/setup.bash
source ros2_ws/install/setup.bash
export LIBGL_ALWAYS_SOFTWARE=1 QT_QPA_PLATFORM=offscreen ROS_DOMAIN_ID=73
mkdir -p results
ros2 launch hermes_robot simulation.launch.py headless:=true >results/gazebo.log 2>&1 &
SIM=$!
SLAM=""; EKF=""
cleanup(){ rc=$?; if [ "$rc" -ne 0 ]; then for name in slam ekf gazebo; do echo "=== $name ==="; tail -n 40 "results/$name.log" 2>/dev/null || true; done; fi; for pid in "$SLAM" "$EKF" "$SIM"; do if [ -n "$pid" ]; then kill -INT "$pid" 2>/dev/null || true; fi; done; }
trap cleanup EXIT
for topic in /clock /scan /odom; do timeout 90 ros2 topic echo --once --qos-reliability best_effort "$topic" >/dev/null; done
ros2 launch hermes_robot mapping.launch.py >results/slam.log 2>&1 &
SLAM=$!
ros2 launch hermes_robot fusion.launch.py >results/ekf.log 2>&1 &
EKF=$!
timeout 90 ros2 topic echo /map nav_msgs/msg/OccupancyGrid --once --qos-durability transient_local >/dev/null
timeout 90 ros2 topic echo /odometry/filtered nav_msgs/msg/Odometry --once >/dev/null
python3 -m scripts.motion_safety_trial --simulation-only --out results/motion_safety.json
ros2 topic info /map --verbose >results/map_publishers.txt
# Export the actual published map with bounded discovery and transient-local QoS.
python3 -m scripts.save_observed_map --out results/slam_map --timeout 45
test -s results/slam_map.pgm && test -s results/slam_map.yaml
echo "SLAM map saved; EKF topic and safety motion checked."
