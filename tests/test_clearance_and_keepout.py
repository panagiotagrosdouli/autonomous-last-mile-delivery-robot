import math
import numpy as np
import pytest
import yaml
from scripts import ground_truth_trial as gt
from scripts.sidewalk_keepout import keepout, OFFSET

def test_gap_between_rectangles():
    a=gt.rect(0,0,0,1,1);assert gt.gap(a,gt.rect(3,0,0,1,1))==pytest.approx(1)
    assert gt.gap(a,gt.rect(1.5,0,.3,1,1))==0
    assert gt.gap(a,gt.rect(3,3,0,1,1))==pytest.approx(math.sqrt(2))

def test_world_obstacles_exclude_walkable_surfaces():
    names=set(gt.boxes('ros2_ws/src/hermes_robot/worlds/urban.sdf'))
    assert names=={'wall','barrier','bench'}

def test_keepout_marks_curb_and_known_obstacles():
    g=keepout();cell=lambda x,y:g[int((y+10)/.05),int((x+15)/.05)]
    assert cell(0,2)==0 and cell(5,2)==100 and cell(0,4)==100
    assert cell(0,.5-OFFSET+.1)==0 and cell(0,.5-OFFSET-.1)==100

def test_analysis_detects_fall_and_rejects_wrong_body(tmp_path):
    import json
    t=np.linspace(0,5,50);world='ros2_ws/src/hermes_robot/worlds/urban.sdf'
    row=lambda z,x0=0.:[[a,x0+a*.2,2.,0.,z(a)] for a in t]
    body={'odom':[[a,a*.2,0.,0.] for a in t],'est':[[a,a*.2+.1,2.,0.] for a in t]}
    f=tmp_path/'g.json';f.write_text(json.dumps({'gt':row(lambda a:.36),**body}));r=gt.analyse(f,world)
    assert not r['left_sidewalk'] and r['est_ate_rmse_m']==pytest.approx(.1) and r['odom_ate_rmse_m']<1e-9
    f.write_text(json.dumps({'gt':row(lambda a:.36-.12*(a>3)),**body}));assert gt.analyse(f,world)['left_sidewalk']
    f.write_text(json.dumps({'gt':row(lambda a:.36,x0=1.),**body}))
    with pytest.raises(ValueError):gt.analyse(f,world)

BASE={**{n:{n:{'ros__parameters':{'plugins':(['static_layer'] if n[0]=='g' else [])+['obstacle_layer','inflation_layer'],'inflation_layer':{}}}} for n in('local_costmap','global_costmap')},
 'collision_monitor':{'ros__parameters':{'FootprintApproach':{'footprint_topic':'/x'}}}}
def config(tmp_path,monkeypatch,*args):
    from scripts import nav2_config
    (tmp_path/'b.yaml').write_text(yaml.safe_dump(BASE))
    monkeypatch.setattr('sys.argv',['x','--base',str(tmp_path/'b.yaml'),'--out',str(tmp_path/'o.yaml'),*args]);nav2_config.main()
    return yaml.safe_load((tmp_path/'o.yaml').read_text())
def test_planning_disc_covers_gate_but_monitor_keeps_body(tmp_path,monkeypatch):
    c=config(tmp_path,monkeypatch,'--gate-consistent','--sidewalk-keepout')
    for n in('local_costmap','global_costmap'):
        p=c[n][n]['ros__parameters'];assert p['robot_radius']>.65 and 'footprint' not in p
        assert p['plugins'].index('sidewalk_layer')<p['plugins'].index('obstacle_layer')
    a=c['collision_monitor']['ros__parameters']['FootprintApproach'];assert 'footprint_topic' not in a and '0.41' in a['points']
def test_default_configuration_is_unchanged(tmp_path,monkeypatch):
    c=config(tmp_path,monkeypatch);p=c['local_costmap']['local_costmap']['ros__parameters']
    assert 'footprint' in p and 'robot_radius' not in p and 'sidewalk_layer' not in p['plugins']
