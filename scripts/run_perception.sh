#!/usr/bin/env bash
# Run from a simulation-only ROS domain. Optional absolute checkpoint argument.
set -eo pipefail
cd "$(dirname "$0")/.."
source /opt/ros/jazzy/setup.bash
source ros2_ws/install/setup.bash
export PYTHONPATH="$PWD:$PYTHONPATH" PYTHONUNBUFFERED=1
CHECKPOINT="${1:-}"
SEG=""; PROJECT=""; ADV=""
cleanup(){ for pid in "$SEG" "$PROJECT" "$ADV"; do if [ -n "$pid" ]; then kill -INT "$pid" 2>/dev/null || true; fi; done; }
trap cleanup EXIT
args=(--ros-args -p use_sim_time:=true)
if [ -n "$CHECKPOINT" ]; then args+=(-p "checkpoint:=$CHECKPOINT"); fi
.venv/bin/python -u -c 'from hermes_robot.segmentation import main;main()' "${args[@]}" &
SEG=$!
ros2 run hermes_robot semantic_points --ros-args -p use_sim_time:=true &
PROJECT=$!
# advanced_perception.launch.py owns the single semantic_grid instance (as well
# as the optional overlay/traversability nodes).  Do not start another grid here:
# two publishers make freshness and costmap ownership ambiguous.
ros2 launch hermes_robot advanced_perception.launch.py &
ADV=$!
wait -n "$SEG" "$PROJECT" "$ADV"
