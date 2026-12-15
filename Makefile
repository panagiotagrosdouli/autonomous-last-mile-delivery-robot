SHELL := /bin/bash
.PHONY: build test sim teleop mapping rviz perception reference-map navigation fusion
build:
	source /opt/ros/jazzy/setup.bash && cd ros2_ws && colcon build --symlink-install
test:
	.venv/bin/python -m pytest -q tests
	.venv/bin/python scripts/validate_structure.py
sim:
	source /opt/ros/jazzy/setup.bash && source ros2_ws/install/setup.bash && ros2 launch hermes_robot simulation.launch.py
teleop:
	source /opt/ros/jazzy/setup.bash && source ros2_ws/install/setup.bash && ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args -r cmd_vel:=/cmd_vel_requested
mapping:
	source /opt/ros/jazzy/setup.bash && source ros2_ws/install/setup.bash && ros2 launch hermes_robot mapping.launch.py
rviz:
	source /opt/ros/jazzy/setup.bash && source ros2_ws/install/setup.bash && ros2 launch hermes_robot visualization.launch.py
perception:
	bash scripts/run_perception.sh
reference-map:
	.venv/bin/python -m scripts.world_map --out /tmp/urban
	.venv/bin/python -m scripts.nav2_config --simulation-initial-pose --out /tmp/hermes_nav2.yaml
navigation:
	source /opt/ros/jazzy/setup.bash && source ros2_ws/install/setup.bash && ros2 launch hermes_robot navigation.launch.py map:=/tmp/urban.yaml params_file:=/tmp/hermes_nav2.yaml
fusion:
	source /opt/ros/jazzy/setup.bash && source ros2_ws/install/setup.bash && ros2 launch hermes_robot fusion.launch.py

.PHONY: demo-mapping
# Optional CHECKPOINT=/absolute/path.pt; no physical drivers.
demo-mapping:
	bash scripts/demo_mapping.sh "$(CHECKPOINT)"
