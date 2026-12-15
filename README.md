# Hermes — Autonomous Last-Mile Delivery Robot

ROS 2 research prototype for sidewalk delivery: RGB-D perception, semantic segmentation, localization, mapping and navigation.

**Status:** initial implementation, not runtime-validated. Simulation only until supervised hardware validation. No real-world performance claims.

## Quick start (Ubuntu 24.04 / ROS 2 Jazzy / Gazebo Harmonic)
Install ROS 2 Jazzy from https://docs.ros.org/en/jazzy/Installation/Ubuntu-Install-Debs.html, then:
```bash
git clone https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot.git
cd autonomous-last-mile-delivery-robot
bash scripts/install_ros_deps.sh
source /opt/ros/jazzy/setup.bash
cd ros2_ws
rosdep install --from-paths src --ignore-src -r -y
colcon build --symlink-install
source install/setup.bash
ros2 launch hermes_robot simulation.launch.py
```
In a separate sourced terminal, use `ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args -r cmd_vel:=/cmd_vel_requested`. The safety node stops on missing or invalid forward scan, stale commands, or E-stop. To reset the software stop, publish Bool false to /estop; this is not a hardware safety system.

For mapping: `ros2 launch hermes_robot mapping.launch.py`. For navigation after saving a map, first generate reviewed Hermes parameters from the repository root using `python3 -m scripts.nav2_config --out /tmp/hermes_nav2.yaml`, then run `ros2 launch hermes_robot navigation.launch.py map:=/absolute/path/map.yaml params_file:=/tmp/hermes_nav2.yaml`. See docs/architecture.md for TF and topic conventions, docs/experiments.md for the research protocol and docs/roadmap.md for limitations.

## AI
Create an environment with system site packages (for ROS Python integration) using the Ubuntu system Python:
```bash
python3 -m venv --system-site-packages .venv
source .venv/bin/activate
pip install -r requirements-ai.txt
python -m training.train --data datasets/processed --model segformer --epochs 50
python -m evaluation.evaluate --data datasets/processed --checkpoint models/checkpoint.pt
```
See datasets/README.md for the required masks and dataset mapping. Cityscapes pretrained inference is supported as a baseline but cannot detect crosswalks as a distinct class. Do not assume a model has learned a class without annotated examples.

## Research objectives
Compare pretrained and fine-tuned semantic segmentation, then geometry-only vs semantic-aware navigation in controlled trials. Record per-class IoU, mIoU, Dice, recall, throughput, latency, collisions, interventions and navigation completion.

To run perception, activate the AI environment before building ROS packages (or launch using the same interpreter), add the repository root to PYTHONPATH, and run `ros2 launch hermes_robot perception.launch.py checkpoint:=/absolute/path/models/checkpoint.pt` (omit checkpoint for Cityscapes baseline). ROS executables may use system Python; verify interpreter and dependencies. Semantic point cloud output is experimental; it is not automatically enabled in Nav2.

## Additional tools
- [Advanced perception and models](docs/advanced_perception.md)
- [Hardware design](hardware/requirements.md) and [bench firmware](hardware/firmware/README.md)
- [Calibration and edge deployment](docs/deployment.md)
- [Validation matrix](docs/roadmap.md) and [test procedure](docs/runbook.md)
- [Experiment templates](experiments/README.md)

Unit tests: `python -m pytest tests`. No runtime-validation results are claimed until CI and simulation logs are available.

- [Mock ros2_control and simulated GNSS](docs/control_and_gnss.md)
- [CI and validation gates](docs/validation.md)

## Recent implementation and verified results
- [Baseline experiment and metrics](experiments/results/README.md)
- [Pilot fine-tuning](docs/pilot_training.md)
- [Headless simulation](docs/simulation.md)
- [Capture, traffic and persistent semantic mapping](docs/data_collection_and_mapping.md)
- [Custom C++ semantic layer](docs/semantic_costmap.md)
- [Outdoor GNSS and hardware bench](docs/outdoor_and_hardware.md)
- [Thesis outline](docs/thesis_outline.md)

[Latest validation matrix](docs/roadmap.md) · [GitHub Actions](../../actions). The initial ROS build and AI smoke test passed; physical integration remains unverified.

### Verified pilot outcomes (not final research metrics)
- ROS 2: 2 packages compiled, including C++ costmap plugin.
- Gazebo headless: nine stationary sensor/control topics verified.
- Pretrained model: 37.24% exploratory mIoU on ten labeled sidewalk images.
- Tiny model comparison: SegFormer, LR-ASPP and DeepLabV3+ trained and evaluated successfully on 6/2/2 images; not statistically meaningful.
- [Navigation integration trial](docs/navigation_trials.md) and [ROS perception runtime](docs/perception_runtime.md) have separate workflows; inspect actual logs before claiming success.
- Full Sidewalk Semantic Dataset needs authorized access and HF_TOKEN secret; see [pilot training](docs/pilot_training.md).

For a real-data pedestrian-view research dataset and reproducible comparison, see [WalkScapes](docs/walkscapes.md) and [full research protocol](docs/reproducibility.md). 

### Additional integration and physical design
- [Parametric conceptual CAD and hardware BOM](hardware/cad/README.md)
- [Simulation delivery/return supervisor](docs/mission.md)
- [Reproducible full model benchmark](docs/reproducibility.md)
- [Verified PIDNet / ONNX smoke results](experiments/results/README.md)
- [Current validation matrix](docs/roadmap.md)
