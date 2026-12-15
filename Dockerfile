FROM ros:jazzy-ros-base
SHELL ["/bin/bash", "-o", "pipefail", "-c"]
WORKDIR /hermes
COPY ros2_ws/src ros2_ws/src
RUN apt-get update && apt-get install -y --no-install-recommends python3-colcon-common-extensions python3-rosdep python3-pytest python3-pil python3-numpy python3-yaml libgl1-mesa-dri libegl1 && \
    source /opt/ros/jazzy/setup.bash && (test -f /etc/ros/rosdep/sources.list.d/20-default.list || rosdep init) && \
    rosdep update && rosdep install --from-paths ros2_ws/src --ignore-src -y && \
    (cd ros2_ws && colcon build) && rm -rf /var/lib/apt/lists/*
COPY training training
COPY evaluation evaluation
COPY scripts scripts
COPY tests tests
COPY experiments/results/validation18 experiments/results/validation18
COPY experiments/results/full_cpu experiments/results/full_cpu
COPY hardware hardware
COPY datasets/*.json datasets/
ENV ROS_LOCALHOST_ONLY=1
CMD ["bash","-c","source ros2_ws/install/setup.bash && python3 -m pytest -q tests && python3 scripts/validate_structure.py"]
