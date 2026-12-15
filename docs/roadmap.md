# Implementation and validation status
| Module | Source status | Verified evidence |
|---|---|---|
| ROS Python package and C++ costmap | implemented | build passed at commit 715d523 |
| Python tests / XML / URDF / YAML | implemented | 14 tests passed at first CI run; rerun latest |
| Pretrained segmentation baseline | implemented | 10 real labeled images, mIoU 37.24%, exploratory only |
| Training pipeline | implemented | synthetic end-to-end smoke passed |
| Gazebo sensors, headless integration | implemented | stationary headless workflow passed (9 topics) |
| LiDAR, IMU, RGB-D, simulated GNSS, TF | configuration | stationary topic smoke passed; motion pending |
| SLAM, EKF, Nav2, mission, mock ros2_control | launch/config/action | runtime pending |
| SegFormer, DeepLabV3/V3+, LR-ASPP, PIDNet-S | adapters, PIDNet external | tiny 3-model real-image training passed; full comparison pending |
| Dataset acquisition/conversion/audit/capture | implemented | pilot dataset download passed; robot annotations absent |
| Detection, tracking, overlay, traversability | implemented | runtime pending |
| Rolling/persistent semantic obstacle map and C++ layer | implemented | initial plugin build passed; latest runtime pending |
| Traffic signal RGB heuristic | advisory only | no real accuracy validation |
| Outdoor dual EKF + GNSS | opt-in template | unvalidated heading and hardware |
| Software gate, battery gate, kinematics | implemented | pure tests passed previously |
| ONNX/TensorRT benchmarks | scripts | actual edge device test pending |
| Hardware sizing, motor firmware, serial telemetry | provisional bench reference | not physically tested |
| Real model fine-tuning and independent evaluation | tiny public pilot passed; gated full dataset requires approved HF_TOKEN; thesis experiment pending |
| Physical construction, board-specific actuator interface, actual calibration, safety certification | not completed | hardware unavailable |
 
No public-road or unsupervised operation. A green build does not prove robot performance. Review Actions and experiments/results before citing any result.
