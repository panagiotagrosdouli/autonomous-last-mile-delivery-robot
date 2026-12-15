import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'ros2_ws/src/hermes_robot'))
from hermes_robot.tracking_core import Tracker,iou
def test_iou():
    assert iou([0,0,10,10],[0,0,10,10])==1
    assert iou([0,0,10,10],[10,10,20,20])==0
def test_id():
    t=Tracker(max_age=1)
    d={'box':[0,0,10,10],'label':'person','score':.9}
    first=t.update([d])[0]['track_id']
    assert t.update([d])[0]['track_id']==first
    t.update([]); t.update([])
    assert t.update([d])[0]['track_id']!=first


def test_axial_range():
    import numpy as np
    from hermes_robot.ranging import RangeHistory
    r = RangeHistory()
    obj = [dict(track_id=1, box=[0,0,20,20])]
    image = np.ones((20,20))
    assert r.update(obj,100000000,3*image)[0]['closing_mps'] is None
    row = r.update(obj,350000000,2.5*image)[0]
    assert row['closing_mps']==2 and row['axial_ttc_s']==1.25
    assert r.update(obj,400000000,image*np.nan)[0]['axial_m'] is None
    assert r.update(obj,450000000,image)[0]['closing_mps'] is None


def test_crossing():
    from hermes_robot.traffic_core import crossing_step
    args = dict(simulation=True, signal='green', clear=True, fresh=True, stationary=True)
    state = 'approach'
    for result in ('stop','observe','await_authorization','await_authorization'):
        state = crossing_step(state, **args)
        assert state == result
    args['authorized'] = True
    assert crossing_step(state, **args) == 'proceed'
    for key in ('simulation','clear','fresh','authorized','signal'):
        assert crossing_step('proceed', **{**args,key:False})=='abort'
