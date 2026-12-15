from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
def generate_launch_description():
    return LaunchDescription([DeclareLaunchArgument('checkpoint',default_value=''),
        Node(package='hermes_robot',executable='segmentation',parameters=[{'checkpoint':LaunchConfiguration('checkpoint'),'use_sim_time':True}]),
        Node(package='hermes_robot',executable='semantic_points',parameters=[{'use_sim_time':True}])])
