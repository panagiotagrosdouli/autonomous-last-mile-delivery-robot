# Mission action acknowledgement diagnosis

Observed evidence: run [49532797003](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/49532797003) stopped during outbound navigation. The controller received the goal but BT Navigator logged a timeout waiting for the FollowPath action acknowledgement, followed by goal failure. The log does not establish a unique root cause.

The opt-in `--bt-ack-timeout-ms` configuration is bounded to 1–3000 ms and requires the explicit simulation initial-pose flag. The mission workflow tests a 2000 ms acknowledgement budget, while ordinary invocations retain the installed value. This setting changes the action acknowledgement budget only, not the semantic costmap freshness (0.5 s), controller costmap timeout, collision monitoring, velocity limits, or mission watchdog. Compare the experimental run against the original failure rather than assuming improvement. The chosen value is experimental, not a safety certification.

References: [Nav2 Jazzy BT Navigator parameters](https://docs.nav2.org/jazzy/configuration_and_development/configuration_guide/core_servers/configuring_bt_navigator/), [FollowPath](https://docs.nav2.org/jazzy/configuration_and_development/configuration_guide/core_servers/bt_plugins/actions/FollowPath/).

Mission supervisor logs now distinguish action acceptance, result status/error details, battery policy, cancellation and timeout. The first stop reason is retained; start/handoff no longer report success if dispatch synchronously fails. No automatic retry or rearm is added.

Reproduce in isolated Gazebo only:

```bash
HERMES_BT_ACK_TIMEOUT_MS=2000 bash scripts/navigation_check.sh mission
```

The generated Nav2 YAML and trial setting are archived with results. Local pure-Python configuration helper checks passed (8 tests); ROS build and actual mission outcome remain pending. The separate repeated semantic-navigation failures in run 49532796907 require optimization of perception freshness, not relaxation of its acceptance threshold.
