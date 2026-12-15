#!/usr/bin/env bash
# Interactive mapping demonstration, simulation ONLY; teleoperation is a separate explicit action.
set -eo pipefail
cd "$(dirname "$0")/.."
source /opt/ros/jazzy/setup.bash
source ros2_ws/install/setup.bash
export ROS_DOMAIN_ID=78 ROS_LOCALHOST_ONLY=1 PYTHONPATH="$PWD:$PYTHONPATH"
CHECKPOINT="${1:-}"
HEADLESS="${HEADLESS:-false}"
OUT="results/demo-$(date +%Y%m%d-%H%M%S)"
mkdir -p "$OUT"
if [ -n "$CHECKPOINT" ]; then CHECKPOINT="$(realpath "$CHECKPOINT")"; test -s "$CHECKPOINT"; fi
test -x .venv/bin/python
pids=()
cleanup(){ for pid in "${pids[@]}"; do kill -INT "$pid" 2>/dev/null || true; done; }
trap cleanup EXIT
ros2 launch hermes_robot simulation.launch.py headless:="$HEADLESS" >"$OUT/gazebo.log" 2>&1 & pids+=("$!")
for spec in '/clock rosgraph_msgs/msg/Clock' '/scan sensor_msgs/msg/LaserScan' '/camera/image sensor_msgs/msg/Image'; do
  read -r topic type <<<"$spec"
  timeout 90 ros2 topic echo "$topic" "$type" --once --qos-reliability best_effort >/dev/null
done
ros2 launch hermes_robot mapping.launch.py >"$OUT/slam.log" 2>&1 & pids+=("$!")
ros2 launch hermes_robot fusion.launch.py >"$OUT/ekf.log" 2>&1 & pids+=("$!")
bash scripts/run_perception.sh "$CHECKPOINT" >"$OUT/perception.log" 2>&1 & pids+=("$!")
if [ "$HEADLESS" = false ]; then ros2 launch hermes_robot visualization.launch.py >"$OUT/rviz.log" 2>&1 & pids+=("$!"); fi
timeout 180 ros2 topic echo /perception/mask sensor_msgs/msg/Image --once --qos-reliability best_effort >/dev/null
echo "Demo ready. Logs: $OUT"
echo "Use a separate terminal with ROS_DOMAIN_ID=78 ROS_LOCALHOST_ONLY=1 and make teleop."
echo "Do not launch AMCL/Nav2 concurrently with live SLAM."
python3 -m scripts.monitor_perception --seconds 60 --out "$OUT/performance.json"
python3 -m scripts.save_observed_map --out "$OUT/slam_map" --timeout 45
echo "Map and measured performance saved; Ctrl-C to stop."
wait -n "${pids[@]}"
