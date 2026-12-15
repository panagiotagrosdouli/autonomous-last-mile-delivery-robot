from launch import LaunchDescription
from launch_ros.actions import Node
def generate_launch_description():
    return LaunchDescription([
        Node(package='hermes_robot',executable='semantic_grid',name='static_grid',parameters=[{'use_sim_time':True,'frame':'map','input_topic':'/perception/static_points','output_topic':'/perception/static_grid'}]),
        Node(package='hermes_robot',executable='persistent_map',parameters=[{'use_sim_time':True}])])
