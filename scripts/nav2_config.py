"""Generate experimental Nav2 configuration from the installed Jazzy defaults.
Review generated YAML and validate the command chain in simulation before use."""
import argparse
from pathlib import Path
import yaml

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--base',default='/opt/ros/jazzy/share/nav2_bringup/params/nav2_params.yaml')
    p.add_argument('--out',required=True); p.add_argument('--semantic',action='store_true'); p.add_argument('--semantic-plugin',action='store_true'); a=p.parse_args()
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
    for node in ('controller_server','behavior_server','velocity_smoother','collision_monitor'):
        if node in config: config[node]['ros__parameters']['enable_stamped_cmd_vel']=False
    dest=Path(a.out); dest.parent.mkdir(parents=True,exist_ok=True); dest.write_text(yaml.safe_dump(config,sort_keys=False))
if __name__=='__main__': main()
