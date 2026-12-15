from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from pathlib import Path
def generate_launch_description():
    root=Path(get_package_share_directory('slam_toolbox'))
    cfg=Path(get_package_share_directory('hermes_robot'))/'config/slam.yaml'
    return LaunchDescription([IncludeLaunchDescription(PythonLaunchDescriptionSource(str(root/'launch/online_async_launch.py')),launch_arguments={'use_sim_time':'true','slam_params_file':str(cfg)}.items())])
