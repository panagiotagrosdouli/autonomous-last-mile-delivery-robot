#!/usr/bin/env bash
# CPU-only simulation perception integration; no motion commands.
set -eo pipefail
source /opt/ros/jazzy/setup.bash
source ros2_ws/install/setup.bash
export LIBGL_ALWAYS_SOFTWARE=1 QT_QPA_PLATFORM=offscreen OMP_NUM_THREADS=2 ROS_DOMAIN_ID=72 PYTHONUNBUFFERED=1
export PYTHONPATH="$PWD:$PYTHONPATH"
mkdir -p results
# A local checkpoint is optional. Never upload restricted learned weights.
CHECKPOINT="${1:-}"
args=(--ros-args -p use_sim_time:=true -p max_image_age_s:=5.0)
if [ -n "$CHECKPOINT" ]; then
  test -s "$CHECKPOINT"
  args+=(-p "checkpoint:=$CHECKPOINT")
  .venv/bin/python -u -c 'from cv_bridge import CvBridge; import rclpy,torch; from training.model import build; import sys; ck=torch.load(sys.argv[1],map_location="cpu",weights_only=True); net=build(ck["model"]); net.load_state_dict(ck["state_dict"]); print("Local checkpoint and ROS imports ready")' "$CHECKPOINT"
else
  .venv/bin/python -u -c 'from transformers import SegformerForSemanticSegmentation; from cv_bridge import CvBridge; import rclpy; SegformerForSemanticSegmentation.from_pretrained("nvidia/segformer-b0-finetuned-cityscapes-512-1024"); print("Model and ROS imports ready")'
fi
export HF_HUB_OFFLINE=1
ros2 launch hermes_robot simulation.launch.py headless:=true >results/gazebo.log 2>&1 &
SIM=$!
SEG=""; PROJECT=""; ADV=""
cleanup(){ rc=$?; for pid in "$SEG" "$PROJECT" "$ADV" "$SIM"; do if [ -n "$pid" ]; then kill -INT "$pid" 2>/dev/null || true; fi; done; if [ "$rc" -ne 0 ]; then for name in segmentation projection advanced gazebo; do echo "=== $name ==="; tail -n 50 "results/$name.log" 2>/dev/null || true; done; fi; }
trap cleanup EXIT
check(){ local topic="$1" type="$2"; echo "Checking $topic ($type)"; timeout 180 ros2 topic echo "$topic" "$type" --once --qos-reliability best_effort >/dev/null; }
check /clock rosgraph_msgs/msg/Clock
check /camera/image sensor_msgs/msg/Image
check /camera/depth_image sensor_msgs/msg/Image
check /camera/camera_info sensor_msgs/msg/CameraInfo
for entry in '/camera/image sensor_msgs/msg/Image' '/camera/depth_image sensor_msgs/msg/Image' '/camera/camera_info sensor_msgs/msg/CameraInfo'; do
  read -r topic type <<<"$entry"
  timeout 30 ros2 topic echo "$topic" "$type" --once --qos-reliability best_effort --field header >>results/sensor_headers.txt
done
.venv/bin/python -u -c 'from hermes_robot.segmentation import main;main()' "${args[@]}" >results/segmentation.log 2>&1 &
SEG=$!
ros2 run hermes_robot semantic_points --ros-args -p use_sim_time:=true >results/projection.log 2>&1 &
PROJECT=$!
ros2 launch hermes_robot advanced_perception.launch.py >results/advanced.log 2>&1 &
ADV=$!
check /perception/mask sensor_msgs/msg/Image
check /perception/confidence sensor_msgs/msg/Image
check /perception/latency std_msgs/msg/String
check /perception/overlay sensor_msgs/msg/Image
check /perception/obstacles sensor_msgs/msg/PointCloud2
check /perception/semantic_grid nav_msgs/msg/OccupancyGrid
timeout 90 ros2 topic echo /perception/latency std_msgs/msg/String --once >results/latency.txt
echo "Perception topic smoke check complete; no accuracy or navigation claim."
