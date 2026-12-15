"""Generate experimental Nav2 configuration from the installed Jazzy defaults.
Review generated YAML and validate the command chain in simulation before use."""
import argparse
from pathlib import Path
import yaml

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--base',default='/opt/ros/jazzy/share/nav2_bringup/params/nav2_params.yaml')
    p.add_argument('--out',required=True); p.add_argument('--semantic',action='store_true'); p.add_argument('--semantic-plugin',action='store_true'); p.add_argument('--simulation-initial-pose',action='store_true')
    p.add_argument('--bt-ack-timeout-ms',type=int,default=None,help='Experimental simulation-only BT action acknowledgement timeout in milliseconds')
    a=p.parse_args()
    if a.bt_ack_timeout_ms is not None and (not a.simulation_initial_pose or not 1 <= a.bt_ack_timeout_ms <= 5000):
        p.error('--bt-ack-timeout-ms requires --simulation-initial-pose and a value in 1..5000')
    if a.semantic and a.semantic_plugin: raise ValueError('Choose one semantic mode')
    config=yaml.safe_load(Path(a.base).read_text())
    for name in ('local_costmap','global_costmap'):
        params=config[name][name]['ros__parameters']
        params.pop('robot_radius',None)
        params['footprint']='[[0.36, 0.31], [0.36, -0.31], [-0.36, -0.31], [-0.36, 0.31]]'
        params['footprint_padding']=0.05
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
    if a.bt_ack_timeout_ms is not None:
        config['bt_navigator']['ros__parameters']['default_server_timeout']=a.bt_ack_timeout_ms
    # Match the Hermes TF tree and the independent final velocity gate.
    if 'amcl' in config:
        amcl=config['amcl']['ros__parameters']
        amcl.update({'base_frame_id':'base_link','odom_frame_id':'odom','global_frame_id':'map','scan_topic':'/scan'})
        if a.simulation_initial_pose:
            amcl.update({'set_initial_pose':True,'initial_pose':{'x':0.0,'y':2.0,'z':0.0,'yaw':0.0}})
    if 'collision_monitor' in config:
        config['collision_monitor']['ros__parameters'].update({'base_frame_id':'base_link','odom_frame_id':'odom','cmd_vel_out_topic':'/cmd_vel_requested'})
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
            follow['CostCritic']['consider_footprint']=True
    for node in ('controller_server','behavior_server','velocity_smoother','collision_monitor'):
        if node in config: config[node]['ros__parameters']['enable_stamped_cmd_vel']=False
    dest=Path(a.out); dest.parent.mkdir(parents=True,exist_ok=True); dest.write_text(yaml.safe_dump(config,sort_keys=False))
if __name__=='__main__': main()
