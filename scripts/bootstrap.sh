#!/usr/bin/env bash
# Ubuntu 24.04 with the official ROS 2 Jazzy repository already configured.
set -eo pipefail
cd "$(dirname "$0")/.."
if [ ! -f /opt/ros/jazzy/setup.bash ]; then echo "Install ROS 2 Jazzy first from the official docs."; exit 1; fi
bash scripts/install_ros_deps.sh
source /opt/ros/jazzy/setup.bash
rosdep install --from-paths ros2_ws/src --ignore-src -r -y
(cd ros2_ws && colcon build --symlink-install)
python3 -m venv --system-site-packages .venv
.venv/bin/pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
.venv/bin/pip install 'numpy<2' pillow 'transformers>=4.46,<5' pytest pyyaml matplotlib
.venv/bin/python -m pytest -q tests
.venv/bin/python scripts/validate_structure.py
echo "Build and pure tests complete; run make sim to validate on your machine."
