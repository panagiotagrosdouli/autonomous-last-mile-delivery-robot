from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, GroupAction
from launch.substitutions import LaunchConfiguration
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import SetRemap
from pathlib import Path

def generate_launch_description():
    nav=Path(get_package_share_directory('nav2_bringup'))
    return LaunchDescription([DeclareLaunchArgument('map'),
        DeclareLaunchArgument('params_file',description='Hermes-generated Nav2 parameters with explicit collision monitor output'),
        GroupAction([SetRemap(src='/cmd_vel',dst='/cmd_vel_nav'),
          IncludeLaunchDescription(PythonLaunchDescriptionSource(str(nav/'launch/bringup_launch.py')),
            launch_arguments={'map':LaunchConfiguration('map'),'params_file':LaunchConfiguration('params_file'),
            'use_sim_time':'true','use_composition':'False'}.items())])])
