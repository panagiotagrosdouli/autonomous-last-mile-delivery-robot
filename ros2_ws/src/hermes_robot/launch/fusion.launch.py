from pathlib import Path
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node
def generate_launch_description():
    cfg=Path(get_package_share_directory('hermes_robot'))/'config/ekf.yaml'
    return LaunchDescription([Node(package='robot_localization',executable='ekf_node',name='ekf_filter_node',parameters=[str(cfg),{'use_sim_time':True}])])
