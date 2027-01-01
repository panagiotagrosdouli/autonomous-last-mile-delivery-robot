#!/usr/bin/env bash
# Experimental end-to-end semantic navigation, only inside an isolated Gazebo simulation.
set -eo pipefail
source /opt/ros/jazzy/setup.bash
source ros2_ws/install/setup.bash
export LIBGL_ALWAYS_SOFTWARE=1 QT_QPA_PLATFORM=offscreen OMP_NUM_THREADS="${OMP_NUM_THREADS:-2}" ROS_DOMAIN_ID=74 PYTHONUNBUFFERED=1
export PYTHONPATH="$PWD:$PYTHONPATH"
export ROS_LOCALHOST_ONLY=1
mkdir -p results
RGBD_PROFILE=${HERMES_RGBD_PROFILE:-ci_lowres}
WORLD="${HERMES_WORLD:-urban}"
case "$RGBD_PROFILE" in
  standard) BASE_H=192; BASE_W=320 ;;
  ci_lowres) BASE_H=128; BASE_W=192 ;;
  *) echo 'Invalid RGB-D profile'; exit 2 ;;
esac
printf 'rgbd_profile=%s baseline_height=%s baseline_width=%s\n' "$RGBD_PROFILE" "$BASE_H" "$BASE_W" > results/rgbd_profile.txt
CHECKPOINT_ARGS=()
if [[ -n "${HERMES_CHECKPOINT:-}" ]]; then
  test -s "$HERMES_CHECKPOINT"
  sha256sum "$HERMES_CHECKPOINT" > results/checkpoint_sha256.txt
  CHECKPOINT_ARGS=(-p "checkpoint:=$HERMES_CHECKPOINT")
else
  .venv/bin/python -u -c 'from transformers import SegformerForSemanticSegmentation; SegformerForSemanticSegmentation.from_pretrained("nvidia/segformer-b0-finetuned-cityscapes-512-1024")'
fi
export HF_HUB_OFFLINE=1
python3 -m scripts.world_map --out /tmp/urban
python3 -m scripts.nav2_config --simulation-initial-pose ${HERMES_NAV_ARGS:-} --semantic-plugin --out /tmp/semantic_nav2.yaml
# Record the exact plugin configuration, including its unchanged freshness gate.
cp /tmp/semantic_nav2.yaml results/semantic_nav2.yaml
ros2 launch hermes_robot simulation.launch.py headless:=true world:="$WORLD" rgbd_profile:="$RGBD_PROFILE" >results/gazebo.log 2>&1 &
SIM=$!
SEG=""; PROJECT=""; GRID=""; NAV=""
cleanup(){ rc=$?; if [ -n "${KEEP:-}" ]; then kill -INT "$KEEP" 2>/dev/null || true; fi; if [ -n "${GT:-}" ]; then kill -TERM "$GT" 2>/dev/null || true; wait "$GT" 2>/dev/null || true; kill -INT "$GTB" 2>/dev/null || true; fi; for pid in "$NAV" "$GRID" "$PROJECT" "$SEG" "$SIM"; do if [ -n "$pid" ]; then kill -INT "$pid" 2>/dev/null || true; fi; done; if [ "$rc" -ne 0 ]; then for name in nav2 grid projection segmentation gazebo; do echo "=== $name ==="; tail -n 40 "results/$name.log" 2>/dev/null || true; done; fi; }
trap cleanup EXIT
if [ "${HERMES_GROUND_TRUTH:-0}" = 1 ]; then
  # Simulator truth, only for scoring. Never fed to localization or control.
  ros2 run ros_gz_bridge parameter_bridge "/world/$WORLD/dynamic_pose/info@tf2_msgs/msg/TFMessage[gz.msgs.Pose_V" --ros-args -r "/world/$WORLD/dynamic_pose/info:=/ground_truth" >results/gt_bridge.log 2>&1 &
  GTB=$!
  python3 -m scripts.ground_truth_trial --world "ros2_ws/src/hermes_robot/worlds/$WORLD.sdf" --out results/ground_truth.json >results/gt.log 2>&1 &
  GT=$!
fi
check(){ timeout 180 ros2 topic echo "$1" "$2" --once --qos-reliability best_effort >/dev/null; }
check /clock rosgraph_msgs/msg/Clock
check /scan sensor_msgs/msg/LaserScan
check /camera/image sensor_msgs/msg/Image
.venv/bin/python -u -c 'from hermes_robot.segmentation import main;main()' --ros-args -p use_sim_time:=true -p max_image_age_s:=2.0 -p baseline_height:="$BASE_H" -p baseline_width:="$BASE_W" "${CHECKPOINT_ARGS[@]}" >results/segmentation.log 2>&1 &
SEG=$!
ros2 run hermes_robot semantic_points --ros-args -p use_sim_time:=true >results/projection.log 2>&1 &
PROJECT=$!
ros2 run hermes_robot semantic_grid --ros-args -p use_sim_time:=true >results/grid.log 2>&1 &
GRID=$!
check /perception/mask sensor_msgs/msg/Image
check /perception/obstacles sensor_msgs/msg/PointCloud2
check /perception/semantic_grid nav_msgs/msg/OccupancyGrid
ros2 topic info /perception/semantic_grid --verbose >results/semantic_grid_publishers.txt
grep -q 'Publisher count: 1' results/semantic_grid_publishers.txt
grep -q 'Node name: semantic_grid' results/semantic_grid_publishers.txt
if [[ "${HERMES_NAV_ARGS:-}" == *--sidewalk-keepout* ]]; then
  python3 -m scripts.sidewalk_keepout --simulation-only >results/keepout.log 2>&1 &
  KEEP=$!
fi
ros2 launch hermes_robot navigation.launch.py map:=/tmp/urban.yaml params_file:=/tmp/semantic_nav2.yaml >results/nav2.log 2>&1 &
NAV=$!
active=false
for i in $(seq 1 45); do
  if timeout 4 ros2 lifecycle get /bt_navigator 2>/dev/null | grep -q '^active'; then active=true; break; fi
  sleep 2
done
if [ "$active" != true ]; then echo "Nav2 failed to activate"; exit 1; fi
ros2 topic info /cmd_vel --verbose >results/cmd_vel_publishers.txt
ros2 topic info /cmd_vel_requested --verbose >results/requested_publishers.txt
grep -q 'Publisher count: 1' results/cmd_vel_publishers.txt
grep -q 'Node name: safety' results/cmd_vel_publishers.txt
grep -q 'Publisher count: 1' results/requested_publishers.txt
grep -q 'Node name: collision_monitor' results/requested_publishers.txt
ros2 topic info /perception/semantic_grid --verbose >results/semantic_grid_connected.txt
# Measure the stream after Nav2 starts; do not extend the existing freshness gate.
python3 -m scripts.semantic_grid_preflight --seconds 12 --out results/grid_preflight.json
python3 -m scripts.navigation_trial --simulation-only --mode semantic --goal-x "${HERMES_GOAL_X:-2}" --goal-y "${HERMES_GOAL_Y:-2}" --out results/navigation_trial.json
