from pathlib import Path
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, PythonExpression
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node

def generate_launch_description():
    root=Path(get_package_share_directory('hermes_robot'))
    gz=Path(get_package_share_directory('ros_gz_sim'))
    urdf=root/'urdf/hermes.urdf'
    return LaunchDescription([
        DeclareLaunchArgument('headless',default_value='false'),
        IncludeLaunchDescription(PythonLaunchDescriptionSource(str(gz/'launch/gz_sim.launch.py')),
                                 launch_arguments={'gz_args': PythonExpression(["'-r -s --headless-rendering " + str(root/'worlds/urban.sdf') + "' if '", LaunchConfiguration('headless'), "' == 'true' else '-r " + str(root/'worlds/urban.sdf') + "'"])}.items()),
        Node(package='robot_state_publisher', executable='robot_state_publisher',
             parameters=[{'robot_description': urdf.read_text(),'use_sim_time':True}]),
        Node(package='ros_gz_sim', executable='create',arguments=['-world','urban','-name','hermes','-file',str(urdf),'-y','2','-z','.38'],output='screen'),
        Node(package='ros_gz_bridge',executable='parameter_bridge',parameters=[{'config_file':str(root/'config/bridge.yaml')}],output='screen'),
        Node(package='hermes_robot',executable='safety',output='screen')])
