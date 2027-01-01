# HERMES — Autonomous Last-Mile Delivery Robot

A simulation-first research platform for pedestrian-oriented delivery robotics using semantic segmentation, RGB-D/LiDAR perception, sensor fusion and ROS 2 navigation.

**Scope:** noncommercial academic research, supervised closed-course simulation only. This is not a certified or physically validated robot. **Build success is not navigation success.** See the [validation matrix](docs/roadmap.md) and [observed results](experiments/results/README.md).

[![ROS and Python validation](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/workflows/ci.yml/badge.svg)](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/workflows/ci.yml)
[![Headless Gazebo](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/workflows/simulation.yml/badge.svg)](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/workflows/simulation.yml)

## Architecture

```mermaid
flowchart TD
    RGB[RGB-D camera] --> SEG[Semantic segmentation]
    RGB --> DET[Detection and tracking]
    SEG --> PROJ[Aligned depth projection]
    PROJ --> GRID[Rolling / persistent semantic grid]
    LIDAR[LiDAR] --> SLAM[SLAM or AMCL]
    ENC[Odometry and IMU] --> EKF[EKF]
    GPS[GNSS] --> EKF
    GRID --> COST[Optional semantic costmap plugin]
    LIDAR --> COST
    SLAM --> NAV[Nav2 planner and controller]
    COST --> NAV
    NAV --> SMOOTH[Velocity smoother]
    SMOOTH --> COLL[Collision Monitor]
    COLL --> GATE[Independent software velocity gate]
    GATE --> ROBOT[Simulated differential drive]
```

The GNSS fusion configuration is opt-in and requires calibrated heading and TF ownership; it is not enabled in the default simulation. A semantic mask does not establish physical clearance or permission to cross a road.

## Start here: Ubuntu 24.04 / ROS 2 Jazzy / Gazebo Harmonic

Install ROS 2 Jazzy following the [official instructions](https://docs.ros.org/en/jazzy/Installation/Ubuntu-Install-Debs.html), then:

```bash
git clone https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot.git
cd autonomous-last-mile-delivery-robot
bash scripts/bootstrap.sh
make sim
```

In separate terminals from the project root:
```bash
make teleop          # supervised simulation, never alongside Nav2
make perception      # after the simulator is publishing RGB/depth
make mapping         # SLAM Toolbox
make rviz            # GUI on a machine with a display
```
For simulation navigation, stop teleop and SLAM first, generate a reference simulation map and parameters, then:
```bash
make reference-map
make navigation
```
The simulation initial pose is (0, 2, 0). Confirm the command graph and lifecycle states before sending goals. Real deployments require a separately reviewed map and localization settings.

## AI research

The academic data pipeline supports Cityscapes, explicitly mapped indexed labels, the gated Sidewalk Semantic dataset, custom ROS camera capture, and the public anonymized [WalkScapes dataset](docs/walkscapes.md). Public research data are not republished here.

```bash
source .venv/bin/activate
python -m scripts.download_walkscapes --out datasets/processed/walkscapes --train 128 --val 32 --test 32 --accept-research-terms
python -m scripts.audit_dataset --data datasets/processed/walkscapes
python -m training.train --data datasets/processed/walkscapes --model segformer --height 192 --width 320 --epochs 8 --out models/hermes.pt
python -m evaluation.evaluate --data datasets/processed/walkscapes --checkpoint models/hermes.pt
```

Review the dataset license before using the flag. WalkScapes is CC BY-NC 4.0; it does not separately label every Hermes class (e.g. traffic lights and curbs). The [full benchmark protocol](docs/reproducibility.md) includes SegFormer, LR-ASPP, DeepLabV3+ and PIDNet-S, matched resolution and multiple seeds. Use a target GPU for full training and hardware timing. PIDNet uses pinned upstream code and simplified main-head training.

## Verified evidence

| Check | Evidence |
|---|---|
| ROS Python and C++ packages | [Build passed](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/49513040931) |
| Gazebo stationary sensor/control topics | [9 topic checks passed](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/49513593219) |
| SLAM / EKF and map export | [Observed grid and seven safety checks passed](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/49517875684) |
| Controlled movement and software safety | [0.36255 m, seven checks passed; map export failed](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/49516458355) |
| Pretrained segmentation | [37.24% exploratory mIoU on 10 labeled images](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/49513480849) |
| Tiny real-image model training | [Three models completed 6/2/2 image pilot](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/49514275872) |
| PIDNet / ONNX numerical equivalence | [Synthetic test passed](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/49516256986) |
| Matched WalkScapes baseline | [21.86% mIoU / 29.14% supported-class mIoU, 32 images](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/49517031846) |
| Larger WalkScapes experiment | [Three-model real-image training passed](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/49515491727) |
| Geometry-only Nav2 | [One goal succeeded: 1.867 m](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/49516063072); [strict command-chain trial passed](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/49516606367) |
| Navigation and perception | Inspect current [Actions](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions); initial failures are documented. Do not generalize a single successful mission to semantic or physical navigation. |

See the [matched model comparison](experiments/results/walkscapes_comparison.md) and [results](experiments/results/README.md) for limitations, exact sources and recorded failures.

## Repository layout

| Directory | Purpose |
|---|---|
| ros2_ws/src/hermes_robot | URDF, Gazebo world, ROS nodes, mapping, localization and launch files |
| ros2_ws/src/hermes_semantic_costmap | Custom C++ Nav2 marking-only semantic layer |
| training / evaluation | Models, fine-tuning, metrics, export and benchmarking |
| scripts / datasets | Reproducible acquisition, conversion, audit, calibration and runtime tests |
| hardware | Conceptual CAD, BOM, engineering sizing and bench firmware |
| experiments | Verified metrics, trial templates and evidence |
| docs | Technical documentation and research report |

## Documentation
- [Architecture and ROS topic ownership](docs/architecture.md) · [Runbook](docs/runbook.md) · [Validation](docs/validation.md)
- [Advanced perception](docs/advanced_perception.md) · [Semantic costmap](docs/semantic_costmap.md) · [Data capture and persistent mapping](docs/data_collection_and_mapping.md)
- [Model benchmarking](docs/reproducibility.md) · [Research report](docs/research_report.md) · [Bibliography](docs/bibliography.md)
- [Mission supervisor](docs/mission.md) · [Conceptual CAD](hardware/cad/README.md) · [Hardware requirements](hardware/requirements.md) · [Safety limitations](docs/roadmap.md)

## Safety and ethics
No autonomous operation in public spaces, no real motor activation, no pedestrian crossing authorization. Independent physical E-stop, selected motor drivers, validated braking, electrical design, calibration and supervised hardware testing remain required. Do not upload personal data or restricted dataset images/weights. All scientific claims must link to the corresponding observed results.

## Extended validation
- [Repeated-seed full dataset workflow](.github/workflows/walkscapes-multiseed.yml) — manually dispatchable, three seeds on the full author splits by default.
- [Trained-checkpoint ROS integration](.github/workflows/trained-model-ros.yml) — local weights retained only in runner; no redistribution.
- [Delivery/return mission integration](docs/mission.md) — full simulation mission workflow.
- [Local provenance and map tests](experiments/results/local_provenance_map_tests.json) — seven pure Python tests verified. These do not replace runtime integration.

### Real data through ROS 2
[Verified pretrained RGB-D integration](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/49516458128) passed. [Real-data ROS replay and complementary dataset acquisition](docs/real_data_ros.md) explains the new timestamp-matched scoring workflow using actual labeled photographs. The fine-tuned replay is not yet a verified result. Physical sensor streams are not fabricated.

### Recorded physical-robot data
[Official Málaga Hunter UGV recording](https://doi.org/10.5281/zenodo.15301791) is now supported by a checksum-verified acquisition and actual ROS 2 bag audit workflow. See [recorded robot datasets](docs/recorded_robot_datasets.md). [Verified run](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/49521799720) read 207345 real sensor records; see [full audit](experiments/results/hunter_ugv_real_sensor_audit.json). No conventional RGB or decoded point clouds in this bag.

[Gazebo multimodal rosbag dataset capture](docs/simulation_dataset.md): isolated simulator-generated RGB-D, LiDAR, IMU, GNSS and odometry recording, distinct from physical data and labeled WalkScapes photographs.

[Pedestrian-focused model improvement](docs/pedestrian_improvement.md): validation-only controlled recipe comparison with training-only class balance and rare-image sampling. New accuracy claims require completed runs.

## Thesis research protocol (Greek)
[Ερευνητικό πρωτόκολλο και βιβλιογραφία](docs/research_protocol_el.md) follows the requested thesis sections; includes observed results, explicit gaps, GPU validation and real-image visual evaluation. SegFormer-B2 support is experimental until verified.

[Acceptance matrix](docs/acceptance_matrix.md): observed evidence and remaining gates mapped to the extended thesis scope. No completed physical robot or final model accuracy claim.

## Six-domain thesis extension
[Six real datasets, cross-domain protocol and repeated Gazebo trials (Greek)](docs/six_dataset_thesis_el.md). The full comparison requires all six licensed datasets; the automatic real-image run is a WalkScapes pilot only. New simulator results must be verified from Actions artifacts before citing.

## Distortion fix, new models and textured world (1 Jan 2027)
[Results and figures (Greek)](docs/keep_aspect_2027_01_01_el.md): keeping the photos' aspect ratio raises test mIoU from 60.7% to 72.0% (LR-ASPP, 3 seeds) and from 67.8% to 74.4% (DeepLabV3+, 1 seed). These replace the models of 31 December.

## Full-split training and repeated simulation (31 Dec 2026)
[Results, causes of earlier navigation failures and reproduction (Greek)](docs/full_experiment_2026_12_31_el.md): full WalkScapes splits with repeated seeds, and 59 frozen-code Gazebo trials scored against simulator ground truth. Simulation only; road is still often predicted as sidewalk.

## Active thesis scope: simulation only

See [simulation-only requirements and acceptance](docs/simulation_only_scope.md). Physical construction and procurement are optional future work, not thesis acceptance criteria.
