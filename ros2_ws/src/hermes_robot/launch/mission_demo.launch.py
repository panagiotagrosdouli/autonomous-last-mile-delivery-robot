from launch import LaunchDescription
from launch_ros.actions import Node
def generate_launch_description():
    return LaunchDescription([
        Node(package='hermes_robot',executable='sim_battery',parameters=[{'use_sim_time':True}]),
        Node(package='hermes_robot',executable='mission_supervisor',parameters=[{'simulation_only':True,'use_sim_time':True}])])
