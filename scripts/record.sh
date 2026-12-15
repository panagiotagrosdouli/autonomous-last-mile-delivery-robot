#!/usr/bin/env bash
set -euo pipefail
ros2 bag record /camera/image /camera/depth_image /camera/camera_info /scan /imu/data /odom /tf /tf_static /cmd_vel /cmd_vel_requested /perception/mask /perception/obstacles /estop
