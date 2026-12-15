# HERMES — simulation-only thesis scope

The owner selected simulation instead of physical construction. Required deliverable: a reproducible ROS 2 Jazzy / Gazebo Harmonic / Nav2 research system with actual executed simulation experiments, real annotated image datasets, model comparison, mission delivery/return and scientific reporting. Physical procurement, fabrication, electrical commissioning, on-device tests and a physical mission are explicitly out of scope. Existing CAD/BOM remain optional design references, not acceptance gates. No physical safety claim.

## Observed blocker and next experiment
Run [49526180220](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/49526180220) failed before sending a semantic navigation goal. 14 samples, p95 source age 0.5587 simulated seconds, fresh fraction 85.71% versus required 90%, cutoff 0.5 s. Nav2 log confirms intermittent stale costmap. See [archived evidence](../experiments/results/semantic_preflight_failure_49526180220.json). No goal success or failure measurement is available from this attempt.

An opt-in CI RGB-D profile reduces native Gazebo image dimensions from 640×480 to 320×240, and baseline network input from 192×320 to 128×192. Original camera FOV, dynamics, geometry, sensor update rates, safety and 0.5 s freshness limit are unchanged. Standard launch profile remains default. Semantic standalone diagnostic uses ci_lowres; custom checkpoint input size remains as saved by training. Actual quality, latency and navigation effect require new execution. Changing resolution can change model accuracy, so do not claim matched comparisons between profiles.

For the six-cell matched geometry/semantic matrix, use the standard profile in both arms (explicitly set HERMES_RGBD_PROFILE=standard for semantic). Record run/commit/checkpoint, camera profile, actual goal outcome, missing reports and collision instrumentation. A full delivery/return trial, scenario coverage, repeated seeds and six-domain evaluation remain acceptance items.

## Simulation acceptance
- Build ROS packages and run automated tests.
- Observe Gazebo clock, LiDAR, RGB-D, IMU, odometry and safety command chain.
- Verify navigation geometry and semantic with matched conditions, actual contacts or unknown collision counts.
- Complete delivery, handoff and return plus cancellation/fault scenarios.
- Archive real image segmentation metrics with independent evaluation and exact dataset provenance.
- Report failure causes, reproducible commands, logs and limitations.
