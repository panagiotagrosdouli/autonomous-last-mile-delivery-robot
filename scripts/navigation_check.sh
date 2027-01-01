#!/usr/bin/env bash
# Runs only on a fresh isolated Gazebo simulation. Never source physical robot drivers.
set -eo pipefail
source /opt/ros/jazzy/setup.bash
source ros2_ws/install/setup.bash
export LIBGL_ALWAYS_SOFTWARE=1 QT_QPA_PLATFORM=offscreen
export ROS_DOMAIN_ID=71
MODE="${1:-geometry}"
if [[ "$MODE" != geometry && "$MODE" != mission ]]; then echo 'Expected geometry or mission'; exit 2; fi
WORLD="${HERMES_WORLD:-urban}"
mkdir -p results
python3 -m scripts.world_map --out /tmp/urban
python3 -m scripts.nav2_config --simulation-initial-pose ${HERMES_NAV_ARGS:-} --out /tmp/hermes_nav2.yaml
ros2 launch hermes_robot simulation.launch.py headless:=true world:="$WORLD" >results/gazebo.log 2>&1 &
SIM=$!
NAV=""; MISSION=""
cleanup(){ rc=$?; if [ -n "${KEEP:-}" ]; then kill -INT "$KEEP" 2>/dev/null || true; fi; if [ -n "${GT:-}" ]; then kill -TERM "$GT" 2>/dev/null || true; wait "$GT" 2>/dev/null || true; kill -INT "$GTB" 2>/dev/null || true; fi; if [ -n "$MISSION" ]; then kill -INT "$MISSION" 2>/dev/null || true; fi; if [ "$rc" -ne 0 ]; then tail -n 100 results/mission.log 2>/dev/null || true; tail -n 80 results/nav2.log 2>/dev/null || true; tail -n 30 results/gazebo.log 2>/dev/null || true; fi; if [ -n "$NAV" ]; then kill -INT "$NAV" 2>/dev/null || true; fi; kill -INT "$SIM" 2>/dev/null || true; }
trap cleanup EXIT
if [ "${HERMES_GROUND_TRUTH:-0}" = 1 ]; then
  # Simulator truth, only for scoring. Never fed to localization or control.
  ros2 run ros_gz_bridge parameter_bridge "/world/$WORLD/dynamic_pose/info@tf2_msgs/msg/TFMessage[gz.msgs.Pose_V" --ros-args -r "/world/$WORLD/dynamic_pose/info:=/ground_truth" >results/gt_bridge.log 2>&1 &
  GTB=$!
  python3 -m scripts.ground_truth_trial --world "ros2_ws/src/hermes_robot/worlds/$WORLD.sdf" --out results/ground_truth.json >results/gt.log 2>&1 &
  GT=$!
fi
for topic in /clock /scan /odom; do timeout 90 ros2 topic echo --once --qos-reliability best_effort "$topic" >/dev/null; done
if [[ "${HERMES_NAV_ARGS:-}" == *--sidewalk-keepout* ]]; then
  python3 -m scripts.sidewalk_keepout --simulation-only >results/keepout.log 2>&1 &
  KEEP=$!
fi
ros2 launch hermes_robot navigation.launch.py map:=/tmp/urban.yaml params_file:=/tmp/hermes_nav2.yaml >results/nav2.log 2>&1 &
NAV=$!
active=false
for i in $(seq 1 45); do
  if timeout 4 ros2 lifecycle get /bt_navigator 2>/dev/null | grep -q '^active'; then active=true; break; fi
  sleep 2
done
if [ "$active" != true ]; then echo 'Nav2 failed to activate'; exit 1; fi
ros2 topic info /cmd_vel --verbose >results/cmd_vel_publishers.txt
ros2 topic info /cmd_vel_requested --verbose >results/requested_publishers.txt
# Fail on an unexpected publisher that could bypass the final software gate.
grep -q 'Publisher count: 1' results/cmd_vel_publishers.txt
grep -q 'Node name: safety' results/cmd_vel_publishers.txt
# All Nav2 outputs must pass the collision monitor, then independent safety gate.
grep -q 'Publisher count: 1' results/requested_publishers.txt
grep -q 'Node name: collision_monitor' results/requested_publishers.txt
ros2 topic info /cmd_vel_nav --verbose >results/nav_publishers.txt
ros2 topic info /cmd_vel_smoothed --verbose >results/smoother_publishers.txt
if [ "$MODE" = mission ]; then
  ros2 launch hermes_robot mission_demo.launch.py >results/mission.log 2>&1 &
  MISSION=$!
  python3 -m scripts.delivery_mission_trial --simulation-only --scenario "${HERMES_SCENARIO:-full}" --out results/delivery_mission.json
else
  python3 -m scripts.navigation_trial --simulation-only --goal-x "${HERMES_GOAL_X:-2}" --goal-y "${HERMES_GOAL_Y:-2}" --out results/navigation_trial.json
fi
