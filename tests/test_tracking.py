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
