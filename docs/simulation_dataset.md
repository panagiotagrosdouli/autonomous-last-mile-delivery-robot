# Gazebo-generated multimodal sensor dataset
The capture script starts a fresh headless Hermes simulation in a dedicated local ROS domain, waits for actual sensor messages, records RGB, depth, camera calibration, scan, IMU, GNSS, odometry and TF in SQLite3 rosbag2 using simulated time, and runs the existing controlled movement and software safety trial. It does not record velocity commands. It checks every required sensor has multiple records, a positive recorded time span, no timestamp regressions, and that the observed motion checks pass. It exports bag metadata, sensor rates, file SHA-256 hashes and the raw simulator bag as a short-retention GitHub Actions artifact. ROS clock timestamps do not establish physical sensor synchronization accuracy. The dataset has no manually annotated masks and is not physical data. Use WalkScapes for real-image semantic training and the separate Hunter UGV audit for real physical sensor logs.

To run locally on ROS 2 Jazzy with the workspace built:
```bash
bash scripts/record_gazebo_dataset.sh results/gazebo_dataset
```
This runs isolated simulation motion only, not real motor drivers. To replay a captured sensor stream use the restricted sensor-only replay tool in a separate domain. Runtime status: workflow configured, not yet verified. No sensor counts or generated bag are claimed until it passes.
