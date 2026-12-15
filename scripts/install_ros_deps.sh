#!/usr/bin/env bash
set -euo pipefail
sudo apt update
sudo apt install -y ros-jazzy-desktop ros-dev-tools ros-jazzy-ros-gz ros-jazzy-navigation2 ros-jazzy-nav2-bringup ros-jazzy-slam-toolbox ros-jazzy-robot-localization ros-jazzy-teleop-twist-keyboard ros-jazzy-cv-bridge ros-jazzy-xacro ros-jazzy-tf2-ros ros-jazzy-ros2-control ros-jazzy-ros2-controllers python3-venv python3-numpy python3-opencv
if [ ! -f /etc/ros/rosdep/sources.list.d/20-default.list ]; then sudo rosdep init; fi
rosdep update
