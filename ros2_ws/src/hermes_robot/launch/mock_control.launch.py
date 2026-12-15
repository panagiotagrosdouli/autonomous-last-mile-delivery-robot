"""Hardware-free ros2_control bench. Never launch simultaneously with Gazebo."""
from pathlib import Path
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    root=Path(get_package_share_directory('hermes_robot'))
    desc=(root/'urdf/hermes.urdf').read_text()
    joints=''.join(f'<joint name="{n}_joint"><command_interface name="velocity"/><state_interface name="position"><param name="initial_value">0</param></state_interface><state_interface name="velocity"/></joint>' for n in ('left','right'))
    desc=desc.replace('</robot>','<ros2_control name="HermesMock" type="system"><hardware><plugin>mock_components/GenericSystem</plugin></hardware>'+joints+'</ros2_control></robot>')
    return LaunchDescription([
        Node(package='robot_state_publisher',executable='robot_state_publisher',parameters=[{'robot_description':desc}]),
        Node(package='controller_manager',executable='ros2_control_node',parameters=[str(root/'config/controllers.yaml')],remappings=[('~/robot_description','/robot_description')],output='screen'),
        Node(package='controller_manager',executable='spawner',arguments=['joint_state_broadcaster','--controller-manager-timeout','30']),
        Node(package='controller_manager',executable='spawner',arguments=['drive_controller','--controller-manager-timeout','30'])])
