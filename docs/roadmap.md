# Implementation and validation status
| Module | Source status | Verified evidence |
|---|---|---|
| ROS Python package and C++ costmap | implemented | build passed at merge commit 7ffbf3c |
| Python tests / XML / URDF / YAML | implemented | 99 tests passed, 5 skipped for unavailable optional ROS/Torch runtimes; contact-instrumentation validation passed (run 53192967712) |
| Pretrained segmentation baseline | implemented | 10-image pilot and matched WalkScapes 32-image baseline (21.86% union mIoU, 29.14% supported-class mIoU) |
| Training pipeline | implemented | synthetic end-to-end smoke passed |
| Gazebo sensors, headless integration | implemented | stationary headless workflow passed (9 topics); Gazebo contact sensor and `/contacts` bridge are now implemented, runtime observation pending |
| LiDAR, IMU, RGB-D, simulated GNSS, TF | configuration | stationary topic smoke and 0.36255 m controlled motion observed |
| SLAM, EKF, Nav2, mission, mock ros2_control | launch/config/action, mission supervisor | SLAM/EKF runtime and observed map export passed (run 49517875684); one geometry-only Nav2 goal succeeded (run 49516063072); strict command-chain geometry goal passed (run 49516606367); semantic integration passed after bounded TF synchronization fallback (run 53188401720); delivery/return mission workflow passed (run 53182922141) |
| SegFormer, DeepLabV3/V3+, LR-ASPP, PIDNet-S | adapters, PIDNet external | tiny three-model training and PIDNet synthetic execution passed; larger 128/32/32 three-model experiment passed; PIDNet real-image training passed; 24.15% supported-class mIoU, 0% person IoU |
| Dataset acquisition/conversion/audit/capture | implemented | pilot dataset download passed; robot annotations absent |
| Detection, tracking, overlay, traversability | implemented | pretrained RGB-D overlay runtime passed; real-image replay and trained checkpoint loaded but first matched RGB replay mask missing; retry configured |
| Rolling/persistent semantic obstacle map and C++ layer | implemented | initial plugin build and rolling semantic grid topic passed; semantic navigation passed in run 53188401720; contact-instrumented repeat and persistent-map validation pending |
| Traffic signal RGB heuristic | advisory only | no real accuracy validation |
| Outdoor dual EKF + GNSS | opt-in template | unvalidated heading and hardware |
| Software gate, battery gate, kinematics | implemented | controlled simulation motion and seven safety checks passed |
| ONNX/TensorRT benchmarks | scripts | PIDNet ONNX numerical verification passed on CPU; target edge hardware pending |
| Hardware sizing, motor firmware, serial telemetry | provisional bench reference | not physically tested |
| Real model fine-tuning and independent evaluation | WalkScapes 128/32/32 training and matched baseline completed; full-data repeated-seed workflow configured for automatic run; results pending; final independent robot-domain data pending; gated full sidewalk dataset needs authorization |
| Physical construction, board-specific actuator interface, actual calibration, safety certification | not completed | hardware unavailable |
 
No public-road or unsupervised operation. A green build does not prove robot performance. Review Actions and experiments/results before citing any result.
