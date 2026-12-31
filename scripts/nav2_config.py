"""Generate experimental Nav2 configuration from the installed Jazzy defaults.
Review generated YAML and validate the command chain in simulation before use."""
import argparse
from pathlib import Path
import yaml

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--base',default='/opt/ros/jazzy/share/nav2_bringup/params/nav2_params.yaml')
    p.add_argument('--out',required=True); p.add_argument('--semantic',action='store_true'); p.add_argument('--semantic-plugin',action='store_true'); p.add_argument('--simulation-initial-pose',action='store_true')
    p.add_argument('--gate-consistent',action='store_true',help='Plan with the 0.65 m clearance the final safety gate enforces')
    p.add_argument('--sidewalk-keepout',action='store_true',help='Treat the area beyond the sidewalk edge as lethal; needs scripts.sidewalk_keepout'); a=p.parse_args()
    if a.sidewalk_keepout and not a.gate_consistent: raise ValueError('--sidewalk-keepout is defined for the --gate-consistent radius')
    if a.semantic and a.semantic_plugin: raise ValueError('Choose one semantic mode')
    config=yaml.safe_load(Path(a.base).read_text())
    for name in ('local_costmap','global_costmap'):
        params=config[name][name]['ros__parameters']
        params.pop('robot_radius',None)
        params['footprint']='[[0.36, 0.31], [0.36, -0.31], [-0.36, -0.31], [-0.36, 0.31]]'
        params['footprint_padding']=0.05
        if a.gate_consistent:
            # The gate halts every motion, turning included, when any LiDAR return is under 0.65 m.
            # Plan for that disc plus 0.03 m, or the planner leads the robot into a permanent stop.
            params.pop('footprint');params.pop('footprint_padding');params['robot_radius']=0.68
            if 'inflation_layer' in params:params['inflation_layer'].update({'inflation_radius':1.1,'cost_scaling_factor':3.0})
        layer=params.setdefault('obstacle_layer',{})
        # Explicit geometry layer in both costmaps; retain the static/inflation layers.
        plugins=params['plugins']
        if 'voxel_layer' in plugins: plugins[plugins.index('voxel_layer')]='obstacle_layer'
        if 'obstacle_layer' not in plugins:
            plugins.insert(plugins.index('inflation_layer') if 'inflation_layer' in plugins else len(plugins),'obstacle_layer')
        layer.update({'plugin':'nav2_costmap_2d::ObstacleLayer','enabled':True,'observation_sources':'scan',
            'scan':{'topic':'/scan','data_type':'LaserScan','clearing':True,'marking':True,'obstacle_max_range':5.0,'raytrace_max_range':6.0}})
        if a.semantic and name=='local_costmap':
            layer['observation_sources']='scan semantic'
            layer['semantic']={'topic':'/perception/obstacles','data_type':'PointCloud2','marking':True,'clearing':False,
                'min_obstacle_height':0.0,'max_obstacle_height':1.5,'obstacle_max_range':4.0,'raytrace_max_range':5.0,'observation_persistence':0.0}
        if a.semantic_plugin and name=='local_costmap':
            plugins.insert(plugins.index('inflation_layer') if 'inflation_layer' in plugins else len(plugins),'semantic_grid_layer')
            params['semantic_grid_layer']={'plugin':'hermes_semantic_costmap::SemanticLayer','enabled':True,'topic':'/perception/semantic_grid','timeout':.5}
            params['global_frame']='odom'
        if a.sidewalk_keepout:
            # StaticLayer overwrites the master grid, so it must precede the obstacle layer.
            plugins.insert(plugins.index('static_layer')+1 if 'static_layer' in plugins else 0,'sidewalk_layer')
            params['sidewalk_layer']={'plugin':'nav2_costmap_2d::StaticLayer','enabled':True,'map_topic':'/sidewalk_keepout','map_subscribe_transient_local':True}
    # Match the Hermes TF tree and the independent final velocity gate.
    if 'amcl' in config:
        amcl=config['amcl']['ros__parameters']
        amcl.update({'base_frame_id':'base_link','odom_frame_id':'odom','global_frame_id':'map','scan_topic':'/scan'})
        if a.simulation_initial_pose:
            amcl.update({'set_initial_pose':True,'initial_pose':{'x':0.0,'y':2.0,'z':0.0,'yaw':0.0}})
    if 'collision_monitor' in config:
        config['collision_monitor']['ros__parameters'].update({'base_frame_id':'base_link','odom_frame_id':'odom','cmd_vel_out_topic':'/cmd_vel_requested'})
        if a.gate_consistent:
            # Keep monitoring the physical body. Otherwise the monitor would read the enlarged
            # planning disc from the costmap and stop the robot where the gate still allows motion.
            approach=config['collision_monitor']['ros__parameters']['FootprintApproach']
            approach.pop('footprint_topic',None)
            approach['points']='[[0.41, 0.36], [0.41, -0.36], [-0.41, -0.36], [-0.41, 0.36]]'
    if 'velocity_smoother' in config:
        config['velocity_smoother']['ros__parameters'].update({'max_velocity':[.25,0.,.5],'min_velocity':[0.,0.,-.5],'max_accel':[.5,0.,1.],'max_decel':[-.5,0.,-1.]})
    if 'controller_server' in config:
        controller=config['controller_server']['ros__parameters']
        controller.update({'controller_frequency':20.,'costmap_update_timeout':1.})
        controller['progress_checker'].update({'required_movement_radius':.12,'movement_time_allowance':25.})
        # Keep MPPI on the standard Jazzy defaults, with a CPU-friendly, low-speed envelope.
        follow=controller.get('FollowPath',{})
        if 'MPPIController' in follow.get('plugin',''):
            follow.update({'vx_max':.25,'vx_min':0.,'vy_max':0.,'wz_max':.5,'batch_size':600,'visualize':False,'ax_max':.5,'ax_min':-.5,'az_max':1.})
            follow['CostCritic']['consider_footprint']=not a.gate_consistent
    for node in ('controller_server','behavior_server','velocity_smoother','collision_monitor'):
        if node in config: config[node]['ros__parameters']['enable_stamped_cmd_vel']=False
    dest=Path(a.out); dest.parent.mkdir(parents=True,exist_ok=True); dest.write_text(yaml.safe_dump(config,sort_keys=False))
if __name__=='__main__': main()
