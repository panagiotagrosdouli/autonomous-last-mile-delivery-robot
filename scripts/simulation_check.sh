#!/usr/bin/env bash
# Stationary headless simulation integration test; no public-road or hardware commands.
set -eo pipefail
source /opt/ros/jazzy/setup.bash
source ros2_ws/install/setup.bash
export LIBGL_ALWAYS_SOFTWARE=1
export QT_QPA_PLATFORM=offscreen
mkdir -p results
ros2 launch hermes_robot simulation.launch.py headless:=true >results/gazebo.log 2>&1 &
SIM=$!
cleanup(){ kill -INT "$SIM" 2>/dev/null || true; }
trap cleanup EXIT
for topic in /clock /scan /odom /camera/image /camera/depth_image /camera/camera_info /imu/data /gps/fix /cmd_vel; do
  echo "Checking $topic"
  timeout 90 ros2 topic echo --once --qos-reliability best_effort "$topic" >/dev/null
done
ros2 topic list >results/topics.txt
ros2 topic info /cmd_vel --verbose >results/cmd_vel_publishers.txt
echo "Stationary topic checks completed"
