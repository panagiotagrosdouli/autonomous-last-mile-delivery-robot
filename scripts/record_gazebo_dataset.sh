#!/usr/bin/env bash
# Capture actual ROS messages emitted by the simulator. No physical drivers.
set -eo pipefail
cd "$(dirname "$0")/.."
source /opt/ros/jazzy/setup.bash
source ros2_ws/install/setup.bash
export ROS_DOMAIN_ID=77 ROS_LOCALHOST_ONLY=1 LIBGL_ALWAYS_SOFTWARE=1 QT_QPA_PLATFORM=offscreen
OUT="${1:-results/gazebo_dataset}"
mkdir -p "$OUT"
OUT="$(realpath "$OUT")"
if [ -e "$OUT/bag" ]; then echo 'Refusing to overwrite an existing dataset'; exit 2; fi
ros2 launch hermes_robot simulation.launch.py headless:=true >"$OUT/gazebo.log" 2>&1 &
SIM=$!
REC=""
stop_recording(){ if [ -n "$REC" ]; then kill -INT "$REC" 2>/dev/null || true; wait "$REC" || true; REC=""; fi; }
cleanup(){ stop_recording; kill -INT "$SIM" 2>/dev/null || true; }
trap cleanup EXIT
check(){ timeout 90 ros2 topic echo "$1" "$2" --once --qos-reliability best_effort >/dev/null; }
check /clock rosgraph_msgs/msg/Clock
check /camera/image sensor_msgs/msg/Image
check /camera/depth_image sensor_msgs/msg/Image
check /camera/camera_info sensor_msgs/msg/CameraInfo
check /scan sensor_msgs/msg/LaserScan
check /odom nav_msgs/msg/Odometry
check /imu/data sensor_msgs/msg/Imu
check /gps/fix sensor_msgs/msg/NavSatFix
# Record only explicitly listed sensors and transforms, never velocity commands.
ros2 bag record -s sqlite3 --use-sim-time -o "$OUT/bag" --topics /camera/image /camera/depth_image /camera/camera_info /scan /odom /imu/data /gps/fix /tf /tf_static >"$OUT/record.log" 2>&1 &
REC=$!
sleep 5
kill -0 "$REC"
python3 -m scripts.motion_safety_trial --simulation-only --out "$OUT/motion.json"
sleep 2
stop_recording
test -s "$OUT/bag/metadata.yaml"
ros2 bag info "$OUT/bag" >"$OUT/bag_info.txt"
python3 -m scripts.audit_rosbag --bag "$OUT/bag" --storage sqlite3 --out "$OUT/sensor_audit.json"
python3 -m scripts.validate_gazebo_recording --root "$OUT"
