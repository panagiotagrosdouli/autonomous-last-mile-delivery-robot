from pathlib import Path
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, DeclareLaunchArgument, OpaqueFunction
from launch.substitutions import LaunchConfiguration, PythonExpression
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node

def _launch_nodes(context):
    root=Path(get_package_share_directory('hermes_robot'))
    gz=Path(get_package_share_directory('ros_gz_sim'))
    profile=LaunchConfiguration('rgbd_profile').perform(context)
    if profile not in ('standard','ci_lowres'):
        raise ValueError('Unknown RGB-D simulation profile')
    urdf=root/'urdf'/('hermes_ci_rgbd.urdf' if profile=='ci_lowres' else 'hermes.urdf')
    name=LaunchConfiguration('world').perform(context)
    if name not in ('urban','urban_textured'):
        raise ValueError('Unknown simulation world')
    world=str(root/'worlds'/f'{name}.sdf')
    return [
        IncludeLaunchDescription(PythonLaunchDescriptionSource(str(gz/'launch/gz_sim.launch.py')),
                                 launch_arguments={'gz_args': PythonExpression(["'-r -s --headless-rendering " + world + "' if '", LaunchConfiguration('headless'), "' == 'true' else '-r " + world + "'"])}.items()),
        Node(package='robot_state_publisher', executable='robot_state_publisher',
             parameters=[{'robot_description': urdf.read_text(),'use_sim_time':True}]),
        # Spawn into the world selected above.  Keeping this in sync is important
        # for the textured-world experiments and for any future validated world.
        Node(package='ros_gz_sim', executable='create',arguments=['-world',name,'-name','hermes','-file',str(urdf),'-y','2','-z','.38'],output='screen'),
        Node(package='ros_gz_bridge',executable='parameter_bridge',parameters=[{'config_file':str(root/'config/bridge.yaml')}],output='screen'),
        Node(package='hermes_robot',executable='safety',output='screen')]


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument('headless',default_value='false'),
        DeclareLaunchArgument('rgbd_profile',default_value='standard'),
        DeclareLaunchArgument('world',default_value='urban'),
        OpaqueFunction(function=_launch_nodes),
    ])
