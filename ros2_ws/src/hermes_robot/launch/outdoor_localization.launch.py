"""Explicit outdoor localization, not for simultaneous SLAM/AMCL or default Gazebo odom TF."""
from pathlib import Path
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

def generate_launch_description():
    root=Path(get_package_share_directory('hermes_robot'))
    cfg=LaunchConfiguration('params_file')
    cond=IfCondition(LaunchConfiguration('validated_heading_and_frames'))
    return LaunchDescription([
        DeclareLaunchArgument('validated_heading_and_frames',default_value='false'),
        DeclareLaunchArgument('params_file',default_value=str(root/'config/gnss.yaml')),
        Node(package='robot_localization',executable='ekf_node',name='ekf_local',parameters=[cfg],remappings=[('odometry/filtered','/odometry/local')],condition=cond),
        Node(package='robot_localization',executable='ekf_node',name='ekf_global',parameters=[cfg],remappings=[('odometry/filtered','/odometry/global')],condition=cond),
        Node(package='robot_localization',executable='navsat_transform_node',name='navsat_transform',parameters=[cfg],remappings=[('imu/data','/imu/heading'),('gps/fix','/gps/fix'),('odometry/filtered','/odometry/global'),('odometry/gps','/odometry/gps')],condition=cond)])
