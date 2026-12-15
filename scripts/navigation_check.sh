#!/usr/bin/env bash
# Runs only on a fresh isolated Gazebo simulation. Never source physical robot drivers.
set -eo pipefail
source /opt/ros/jazzy/setup.bash
source ros2_ws/install/setup.bash
export LIBGL_ALWAYS_SOFTWARE=1 QT_QPA_PLATFORM=offscreen
export ROS_DOMAIN_ID=71 ROS_LOCALHOST_ONLY=1
MODE="${1:-geometry}"
if [[ "$MODE" != geometry && "$MODE" != cancel && "$MODE" != mission ]]; then echo 'Expected geometry, cancel or mission'; exit 2; fi
OUT="${HERMES_RESULTS:-results}"
mkdir -p "$OUT"
python3 -m scripts.world_map --out /tmp/urban
python3 -m scripts.nav2_config --simulation-initial-pose --out /tmp/hermes_nav2.yaml
ros2 launch hermes_robot simulation.launch.py headless:=true "seed:=${HERMES_SEED:-42}" >"$OUT"/gazebo.log 2>&1 &
SIM=$!
NAV=""; MISSION=""
cleanup(){ rc=$?; if [ -n "$MISSION" ]; then kill -INT "$MISSION" 2>/dev/null || true; fi; if [ "$rc" -ne 0 ]; then tail -n 100 "$OUT/mission.log" 2>/dev/null || true; tail -n 80 "$OUT"/nav2.log 2>/dev/null || true; tail -n 30 "$OUT"/gazebo.log 2>/dev/null || true; fi; if [ -n "$NAV" ]; then kill -INT "$NAV" 2>/dev/null || true; fi; kill -INT "$SIM" 2>/dev/null || true; }
trap cleanup EXIT
for topic in /clock /scan /odom; do timeout 90 ros2 topic echo --once --qos-reliability best_effort "$topic" >/dev/null; done
ros2 launch hermes_robot navigation.launch.py map:=/tmp/urban.yaml params_file:=/tmp/hermes_nav2.yaml >"$OUT"/nav2.log 2>&1 &
NAV=$!
active=false
for i in $(seq 1 45); do
  if timeout 4 ros2 lifecycle get /bt_navigator 2>/dev/null | grep -q '^active'; then active=true; break; fi
  sleep 2
done
if [ "$active" != true ]; then echo 'Nav2 failed to activate'; exit 1; fi
ros2 topic info /cmd_vel --verbose >"$OUT"/cmd_vel_publishers.txt
ros2 topic info /cmd_vel_requested --verbose >"$OUT"/requested_publishers.txt
# Fail on an unexpected publisher that could bypass the final software gate.
grep -q 'Publisher count: 1' "$OUT"/cmd_vel_publishers.txt
grep -q 'Node name: safety' "$OUT"/cmd_vel_publishers.txt
# All Nav2 outputs must pass the collision monitor, then independent safety gate.
grep -q 'Publisher count: 1' "$OUT"/requested_publishers.txt
grep -q 'Node name: collision_monitor' "$OUT"/requested_publishers.txt
ros2 topic info /cmd_vel_nav --verbose >"$OUT"/nav_publishers.txt
ros2 topic info /cmd_vel_smoothed --verbose >"$OUT"/smoother_publishers.txt
python3 -m scripts.trial_checks | tee "$OUT"/command_graph.json
if [ "$MODE" != geometry ]; then
  ros2 launch hermes_robot mission_demo.launch.py >"$OUT"/mission.log 2>&1 &
  MISSION=$!
  extra=()
  if [[ "${HERMES_OPERATOR:-0}" == 1 ]]; then extra+=(--operator); fi
  if [ "$MODE" = cancel ]; then extra+=(--cancel-active); fi
  python3 -m scripts.delivery_mission_trial --simulation-only "${extra[@]}" --out "$OUT/delivery_$MODE.json"
else
  python3 -m scripts.navigation_trial --simulation-only --goal-x "${HERMES_GOAL_X:-2}" --goal-y "${HERMES_GOAL_Y:-2}" --out "$OUT"/navigation_trial.json
fi
