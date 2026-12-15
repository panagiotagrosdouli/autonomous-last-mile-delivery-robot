#!/usr/bin/env bash
# Run in a sourced terminal while simulation is running; does not command motion.
set -euo pipefail
for topic in /clock /scan /odom /camera/image /camera/depth_image /camera/camera_info /imu/data /cmd_vel; do
  echo "Checking $topic"
  timeout 25 ros2 topic echo --once --qos-reliability best_effort "$topic" >/dev/null
done
ros2 topic info /cmd_vel --verbose
echo "Check /cmd_vel has only the safety publisher. Sensor messages received; no navigation test performed."
