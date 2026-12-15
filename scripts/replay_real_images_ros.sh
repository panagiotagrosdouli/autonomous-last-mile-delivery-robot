#!/usr/bin/env bash
# No Gazebo, navigation or motor-control process in this isolated domain.
set -eo pipefail
source /opt/ros/jazzy/setup.bash
source ros2_ws/install/setup.bash
export ROS_DOMAIN_ID=75 ROS_LOCALHOST_ONLY=1 OMP_NUM_THREADS=2 PYTHONUNBUFFERED=1
export PYTHONPATH="$PWD:$PYTHONPATH"
DATA="${1:?Processed real-image dataset root required}"
CK="${2:?Local trained checkpoint required}"
test -s "$CK"
mkdir -p results
.venv/bin/python -u -c 'from hermes_robot.segmentation import main;main()' --ros-args -p "checkpoint:=$CK" -p use_sim_time:=false -p confidence_threshold:=0.5 -p max_image_age_s:=5.0 >results/replay_model.log 2>&1 &
SEG=$!
cleanup(){ rc=$?; kill -INT "$SEG" 2>/dev/null || true; if [ "$rc" -ne 0 ]; then tail -n 60 results/replay_model.log || true; fi; }
trap cleanup EXIT
.venv/bin/python -m scripts.replay_real_images_ros --data "$DATA" --out results/real_rgb_ros_replay.json --timeout 90
