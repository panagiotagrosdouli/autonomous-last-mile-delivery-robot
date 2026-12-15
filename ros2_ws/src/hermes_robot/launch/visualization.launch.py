from pathlib import Path
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

def generate_launch_description():
    root=Path(get_package_share_directory('nav2_bringup'))
    return LaunchDescription([
        DeclareLaunchArgument('config',default_value=str(root/'rviz/nav2_default_view.rviz')),
        Node(package='rviz2',executable='rviz2',arguments=['-d',LaunchConfiguration('config')],parameters=[{'use_sim_time':True}])])
