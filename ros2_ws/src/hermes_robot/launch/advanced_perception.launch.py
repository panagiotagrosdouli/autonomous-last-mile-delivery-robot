from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([DeclareLaunchArgument('detection',default_value='false'),
        Node(package='hermes_robot',executable='traversability'),
        Node(package='hermes_robot',executable='overlay'),
        Node(package='hermes_robot',executable='semantic_grid',parameters=[{'use_sim_time':True}]),
        Node(package='hermes_robot',executable='track_range',parameters=[{'use_sim_time':True}],condition=IfCondition(LaunchConfiguration('detection'))),
        Node(package='hermes_robot',executable='traffic_state',parameters=[{'use_sim_time':True}],condition=IfCondition(LaunchConfiguration('detection'))),
        Node(package='hermes_robot',executable='detection',condition=IfCondition(LaunchConfiguration('detection')))])
