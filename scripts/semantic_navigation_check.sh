#!/usr/bin/env bash
# Experimental end-to-end semantic navigation, only inside an isolated Gazebo simulation.
set -eo pipefail
MODE="${1:-goal}"
if [[ "$MODE" != goal && "$MODE" != mission ]]; then echo 'Expected goal or mission'; exit 2; fi
if [[ "$MODE" = mission && ( -z "${HERMES_CHECKPOINT:-}" || ! -s "$HERMES_CHECKPOINT" ) ]]; then
  echo 'Mission mode requires a nonempty local trained HERMES_CHECKPOINT'; exit 2
fi
source /opt/ros/jazzy/setup.bash
source ros2_ws/install/setup.bash
export LIBGL_ALWAYS_SOFTWARE=1 QT_QPA_PLATFORM=offscreen OMP_NUM_THREADS=2 ROS_DOMAIN_ID=74 PYTHONUNBUFFERED=1
export PYTHONPATH="$PWD:$PYTHONPATH"
export ROS_LOCALHOST_ONLY=1
mkdir -p results
OUT=results
MAP=/tmp/urban
PARAMS=/tmp/semantic_nav2.yaml
if [[ "$MODE" = mission ]]; then
  OUT=$(mktemp -d "$PWD/results/semantic-mission.XXXXXX")
  MAP="$OUT/reference"
  PARAMS="$OUT/semantic_nav2.yaml"
fi
printf 'mode=%s\ncommit=%s\n' "$MODE" "$(git rev-parse HEAD)" > "$OUT/trial_scope.txt"
echo "Trial results: $OUT"
RGBD_PROFILE=${HERMES_RGBD_PROFILE:-ci_lowres}
case "$RGBD_PROFILE" in
  standard) BASE_H=192; BASE_W=320 ;;
  ci_lowres) BASE_H=128; BASE_W=192 ;;
  *) echo 'Invalid RGB-D profile'; exit 2 ;;
esac
printf 'rgbd_profile=%s baseline_height=%s baseline_width=%s\n' "$RGBD_PROFILE" "$BASE_H" "$BASE_W" > "$OUT/rgbd_profile.txt"
CHECKPOINT_ARGS=()
if [[ -n "${HERMES_CHECKPOINT:-}" ]]; then
  test -s "$HERMES_CHECKPOINT"
  sha256sum "$HERMES_CHECKPOINT" | cut -d ' ' -f1 > "$OUT/checkpoint_sha256.txt"
  CHECKPOINT_ARGS=(-p "checkpoint:=$HERMES_CHECKPOINT")
else
  .venv/bin/python -u -c 'from transformers import SegformerForSemanticSegmentation; SegformerForSemanticSegmentation.from_pretrained("nvidia/segformer-b0-finetuned-cityscapes-512-1024")'
fi
export HF_HUB_OFFLINE=1
python3 -m scripts.world_map --out "$MAP"
python3 -m scripts.nav2_config --simulation-initial-pose --semantic-plugin --out "$PARAMS"
# Record the exact plugin configuration, including its unchanged freshness gate.
if [[ "$MODE" = goal ]]; then cp "$PARAMS" "$OUT/semantic_nav2.yaml"; fi
ros2 launch hermes_robot simulation.launch.py headless:=true rgbd_profile:="$RGBD_PROFILE" >"$OUT/gazebo.log" 2>&1 &
SIM=$!
SEG=""; PROJECT=""; GRID=""; NAV=""; MISSION=""
cleanup(){ rc=$?; for pid in "$MISSION" "$NAV" "$GRID" "$PROJECT" "$SEG" "$SIM"; do if [ -n "$pid" ]; then kill -INT "$pid" 2>/dev/null || true; fi; done; if [ "$rc" -ne 0 ]; then for name in mission nav2 grid projection segmentation gazebo; do echo "=== $name ==="; tail -n 40 "$OUT/$name.log" 2>/dev/null || true; done; fi; }
trap cleanup EXIT
check(){ timeout 180 ros2 topic echo "$1" "$2" --once --qos-reliability best_effort >/dev/null; }
check /clock rosgraph_msgs/msg/Clock
check /scan sensor_msgs/msg/LaserScan
check /camera/image sensor_msgs/msg/Image
.venv/bin/python -u -c 'from hermes_robot.segmentation import main;main()' --ros-args -p use_sim_time:=true -p max_image_age_s:=2.0 -p baseline_height:="$BASE_H" -p baseline_width:="$BASE_W" "${CHECKPOINT_ARGS[@]}" >"$OUT/segmentation.log" 2>&1 &
SEG=$!
ros2 run hermes_robot semantic_points --ros-args -p use_sim_time:=true >"$OUT/projection.log" 2>&1 &
PROJECT=$!
ros2 run hermes_robot semantic_grid --ros-args -p use_sim_time:=true >"$OUT/grid.log" 2>&1 &
GRID=$!
check /perception/mask sensor_msgs/msg/Image
check /perception/obstacles sensor_msgs/msg/PointCloud2
check /perception/semantic_grid nav_msgs/msg/OccupancyGrid
ros2 topic info /perception/semantic_grid --verbose >"$OUT/semantic_grid_publishers.txt"
ros2 launch hermes_robot navigation.launch.py map:="$MAP.yaml" params_file:="$PARAMS" >"$OUT/nav2.log" 2>&1 &
NAV=$!
active=false
for i in $(seq 1 45); do
  if timeout 4 ros2 lifecycle get /bt_navigator 2>/dev/null | grep -q '^active'; then active=true; break; fi
  sleep 2
done
if [ "$active" != true ]; then echo "Nav2 failed to activate"; exit 1; fi
ros2 topic info /cmd_vel --verbose >"$OUT/cmd_vel_publishers.txt"
ros2 topic info /cmd_vel_requested --verbose >"$OUT/requested_publishers.txt"
grep -q 'Publisher count: 1' "$OUT/cmd_vel_publishers.txt"
grep -q 'Node name: safety' "$OUT/cmd_vel_publishers.txt"
grep -q 'Publisher count: 1' "$OUT/requested_publishers.txt"
grep -q 'Node name: collision_monitor' "$OUT/requested_publishers.txt"
ros2 topic info /perception/semantic_grid --verbose >"$OUT/semantic_grid_connected.txt"
# Measure the stream after Nav2 starts; do not extend the existing freshness gate.
python3 -m scripts.semantic_grid_preflight --seconds 12 --out "$OUT/grid_preflight.json"
if [[ "$MODE" = mission ]]; then
  ros2 launch hermes_robot mission_demo.launch.py >"$OUT/mission.log" 2>&1 &
  MISSION=$!
  python3 -m scripts.delivery_mission_trial --simulation-only --out "$OUT/delivery_mission.json"
  python3 -m scripts.semantic_grid_preflight --seconds 12 --out "$OUT/grid_postflight.json"
  echo 'Mission and boundary stream checks passed; inspect evidence before claiming acceptance.'
else
  python3 -m scripts.navigation_trial --simulation-only --mode semantic --goal-x "${HERMES_GOAL_X:-2}" --goal-y "${HERMES_GOAL_Y:-2}" --out "$OUT/navigation_trial.json"
fi
