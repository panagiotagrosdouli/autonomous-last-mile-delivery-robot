# Trained semantic delivery-and-return integration

Use only in isolated Gazebo simulation with a local authorized trained checkpoint. Build ROS Jazzy and prepare the ROS-compatible .venv as described in the existing runbook. Do not start another process in ROS domain 74.

```bash
HERMES_CHECKPOINT=/absolute/private/checkpoint.pt bash scripts/semantic_navigation_check.sh mission
```

The existing default single-goal mode is retained. Mission mode requires a nonempty local checkpoint and uses the existing fixed delivery/home goals, RGB-D projection, semantic grid, Nav2 plugin, strict command publisher checks, mission supervisor and delivery trial. Each mission creates a separate results directory with source commit, checkpoint SHA-256, reference map, actual Nav2 parameters, logs, boundary semantic freshness checks and measured mission report. The checkpoint itself is not copied into results. Do not upload private weights or images.

The preflight and postflight are boundary observations, not proof of uninterrupted semantic processing. Review the existing costmap freshness gate, mission odometry evidence and logs. Incorporate and validate the stronger semantic stream and mission odometry checks from PRs #6 and #8 before final scientific acceptance. The reference map is generated from simulator geometry, not an observed SLAM map. No collision count or independent physical safety evidence is produced. Checkpoint provenance and real-image evaluation must be established separately. Passing this trial does not by itself establish robust navigation, generalization, or physical readiness.

Local validation: bash syntax and three early argument/checkpoint rejection cases. Live ROS/Gazebo and trained-checkpoint execution remain pending.
