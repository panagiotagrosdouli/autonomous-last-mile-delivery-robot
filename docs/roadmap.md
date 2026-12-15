# Implementation status
- Initial source: ROS package, URDF, Gazebo world, bridge, velocity gate, SLAM/Nav2 launch, EKF configuration, mission action.
- Initial AI source: training/evaluation/inference and semantic depth projection.
- Pending: ROS integration test, sensor calibration, Nav2 footprint/tuning, custom costmap layer, real dataset annotation, PIDNet/DeepLab comparison, tracking, traffic signal state, GNSS, embedded profiling, firmware and physical construction.
- No physical robot or GPU was available for validation; no achieved metrics reported.
- Safety: supervised closed course only, no autonomous public-road crossing.
