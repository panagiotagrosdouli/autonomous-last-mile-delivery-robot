#!/usr/bin/env bash
# CPU-only simulation perception integration check. No movement commands.
set -eo pipefail
source /opt/ros/jazzy/setup.bash
source ros2_ws/install/setup.bash
export LIBGL_ALWAYS_SOFTWARE=1 QT_QPA_PLATFORM=offscreen OMP_NUM_THREADS=2 ROS_DOMAIN_ID=72
export PYTHONPATH="$PWD:$PYTHONPATH"
mkdir -p results
ros2 launch hermes_robot simulation.launch.py headless:=true >results/gazebo.log 2>&1 &
SIM=$!
SEG=""; PROJECT=""; ADV=""
cleanup(){ for pid in "$SEG" "$PROJECT" "$ADV" "$SIM"; do if [ -n "$pid" ]; then kill -INT "$pid" 2>/dev/null || true; fi; done; }
trap cleanup EXIT
for topic in /clock /camera/image /camera/depth_image /camera/camera_info; do timeout 90 ros2 topic echo --once --qos-reliability best_effort "$topic" >/dev/null; done
.venv/bin/python -c 'from hermes_robot.segmentation import main;main()' --ros-args -p use_sim_time:=true -p max_image_age_s:=5.0 >results/segmentation.log 2>&1 &
SEG=$!
ros2 run hermes_robot semantic_points --ros-args -p use_sim_time:=true >results/projection.log 2>&1 &
PROJECT=$!
ros2 launch hermes_robot advanced_perception.launch.py >results/advanced.log 2>&1 &
ADV=$!
for topic in /perception/mask /perception/confidence /perception/latency /perception/overlay /perception/obstacles /perception/semantic_grid; do
  echo "Checking $topic"
  timeout 180 ros2 topic echo --once --qos-reliability best_effort "$topic" >/dev/null
done
timeout 90 ros2 topic echo --once /perception/latency >results/latency.txt
echo "Perception topic smoke check complete; no accuracy or navigation claim."
