# Local read-only HERMES dashboard

From the repository root, in the same isolated ROS domain as your running Gazebo simulation:

```bash
source /opt/ros/jazzy/setup.bash
source ros2_ws/install/setup.bash
python3 -m scripts.dashboard --simulation-only
```

Open http://127.0.0.1:8765 in a local browser. Requires the ROS Python environment, cv_bridge, OpenCV and NumPy. Use a dedicated simulation domain and do not connect physical drivers. The explicit simulation flag is an operator acknowledgement, not automatic detection of the environment.

The dashboard subscribes to camera, overlay, semantic grid, odometry, battery, mission state, LiDAR and inference latency. It does not publish ROS messages or issue services/actions. No remote hosting, commands, recording or fabricated telemetry. HTTP binds to loopback only; do not expose via tunnels or proxies. The 2-second freshness threshold is based on receipt wall time, not source timestamps or safety certification. Displayed rates reflect received/processed messages rather than guaranteed sensor FPS; battery can be synthetic. Map is a semantic grid visualization, not a clearance map.

`python -m pytest -q tests/test_dashboard_state.py tests/test_dashboard_http.py` tests the cache and actual loopback HTTP service without ROS. Live ROS/Gazebo validation remains pending. With an active simulation, verify all expected topics, actual images and overlay, then stop publishers and verify data become unavailable/stale. Check that the dashboard creates no command publishers.
